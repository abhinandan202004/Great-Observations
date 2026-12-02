"""Host metrics (G1.1) and the host's inventory, for the fleet and per-server health views.

Whole-host readings carry no labels of their own (the API adds ``host.name``); per-mount and
per-interface readings are labelled with their ``mountpoint`` or ``interface``.
"""

import json
import os
import platform
import socket
import time
from datetime import UTC, datetime

import psutil

from infrawatch_agent import __version__
from infrawatch_agent.buffer import Sample

# Pseudo filesystems and container plumbing say nothing about the host's disks.
SKIP_FS = {"tmpfs", "devtmpfs", "overlay", "squashfs", "proc", "sysfs", "nsfs", "devfs"}


def host_name() -> str:
    return os.environ.get("AGENT_HOST_NAME") or socket.gethostname()


def inventory() -> dict[str, str]:
    """Resource attributes describing this host, named after OpenTelemetry's conventions."""
    addresses = [
        a.address
        for name, addrs in psutil.net_if_addrs().items()
        for a in addrs
        if a.family == socket.AF_INET and not a.address.startswith("127.")
    ]
    return {
        "host.name": host_name(),
        "host.arch": platform.machine(),
        "host.ip": ", ".join(addresses[:4]),
        "host.cpu.count": str(psutil.cpu_count() or 0),
        "host.memory.total_bytes": str(psutil.virtual_memory().total),
        "os.type": platform.system().lower(),
        "os.description": platform.platform(),
        "agent.version": __version__,
    }


def mountpoints() -> list[str]:
    """The root filesystem plus each real disk partition, once each."""
    found = {"/": True}
    for part in psutil.disk_partitions(all=False):
        # A container's single-file bind mounts (/etc/hosts, ...) are listed too: not disks.
        if part.fstype not in SKIP_FS and os.path.isdir(part.mountpoint):
            found.setdefault(part.mountpoint, True)
    return list(found)


class Collector:
    def __init__(self) -> None:
        psutil.cpu_percent()  # the first reading has no baseline and is always 0.0
        self.last_net = psutil.net_io_counters(pernic=True)
        self.last_net_at = time.monotonic()

    def collect(self) -> list[Sample]:
        now = datetime.now(UTC).isoformat()
        net = psutil.net_io_counters(pernic=True)
        net_at = time.monotonic()
        elapsed = max(net_at - self.last_net_at, 0.001)  # coarse clocks can return equal readings
        load1, load5, load15 = psutil.getloadavg()
        root = psutil.disk_usage("/")
        sent = {
            nic: (c.bytes_sent - self.last_net[nic].bytes_sent) / elapsed
            for nic, c in net.items()
            if nic in self.last_net
        }
        recv = {
            nic: (c.bytes_recv - self.last_net[nic].bytes_recv) / elapsed
            for nic, c in net.items()
            if nic in self.last_net
        }
        values = {
            "cpu_percent": psutil.cpu_percent(),
            "memory_percent": psutil.virtual_memory().percent,
            "swap_percent": psutil.swap_memory().percent,
            "disk_percent": root.percent,
            "net_sent_bytes_per_s": sum(v for nic, v in sent.items() if nic != "lo"),
            "net_recv_bytes_per_s": sum(v for nic, v in recv.items() if nic != "lo"),
            "load1": load1,
            "load5": load5,
            "load15": load15,
            "uptime_seconds": time.time() - psutil.boot_time(),
            "process_count": len(psutil.pids()),
        }
        self.last_net, self.last_net_at = net, net_at
        samples = [Sample(now, metric, float(value)) for metric, value in values.items()]
        for mount in mountpoints():
            try:
                used = psutil.disk_usage(mount).percent
            except OSError:  # unmounted since it was listed, or not readable
                continue
            samples.append(Sample(now, "filesystem_used_percent", used, label("mountpoint", mount)))
        for nic in sorted(sent):
            if nic != "lo":
                samples.append(
                    Sample(now, "interface_sent_bytes_per_s", sent[nic], label("interface", nic))
                )
                samples.append(
                    Sample(now, "interface_recv_bytes_per_s", recv[nic], label("interface", nic))
                )
        return samples


def label(key: str, value: str) -> str:
    return json.dumps({key: value})
