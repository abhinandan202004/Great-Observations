import { describe, expect, it } from "vitest";
import {
  bytes,
  duration,
  type HostSummary,
  matches,
  reading,
  seriesName,
  sortHosts,
} from "./hosts";

const host = (
  name: string,
  status: HostSummary["status"],
  latest: HostSummary["latest"],
): HostSummary => ({
  name,
  status,
  reasons: [],
  last_seen: "2026-12-01T10:00:00Z",
  attrs: { "os.type": "linux", "host.ip": `10.0.0.${name.length}` },
  latest,
  sparklines: {},
});

const fleet = [
  host("web-10", "ok", { cpu_percent: 20 }),
  host("web-2", "critical", { cpu_percent: 97 }),
  host("db-1", "down", {}),
  host("web-1", "warning", { cpu_percent: 85 }),
];

describe("sortHosts", () => {
  it("sorts names the way people count, not character by character", () => {
    expect(sortHosts(fleet, "name", true).map((h) => h.name)).toEqual([
      "db-1",
      "web-1",
      "web-2",
      "web-10",
    ]);
  });

  it("sorts health by severity, down last when ascending", () => {
    expect(sortHosts(fleet, "status", true).map((h) => h.status)).toEqual([
      "ok",
      "warning",
      "critical",
      "down",
    ]);
    expect(sortHosts(fleet, "status", false)[0].status).toBe("down");
  });

  it("keeps hosts with no reading at the end in either direction", () => {
    expect(sortHosts(fleet, "cpu_percent", true).map((h) => h.name)).toEqual([
      "web-10",
      "web-1",
      "web-2",
      "db-1",
    ]);
    expect(sortHosts(fleet, "cpu_percent", false).map((h) => h.name)).toEqual([
      "web-2",
      "web-1",
      "web-10",
      "db-1",
    ]);
  });
});

describe("matches", () => {
  it("finds a host by name or any inventory value, ignoring case", () => {
    expect(matches(fleet[0], "WEB")).toBe(true);
    expect(matches(fleet[0], "linux")).toBe(true);
    expect(matches(fleet[0], "windows")).toBe(false);
    expect(matches(fleet[0], "  ")).toBe(true);
  });
});

describe("formatting", () => {
  it("reads each value in its metric's unit", () => {
    expect(reading("cpu_percent", 12.345)).toBe("12.3%");
    expect(reading("net_sent_bytes_per_s", 2048)).toBe("2.0 KB/s");
    expect(reading("uptime_seconds", 90061)).toBe("1 d 1 h");
    expect(reading("process_count", 42)).toBe("42");
    expect(reading("load1", 0.5)).toBe("0.50");
    expect(reading("cpu_percent", undefined)).toBe("–");
  });

  it("scales bytes and durations", () => {
    expect(bytes(512)).toBe("512 B");
    expect(bytes(5 * 1024 ** 3)).toBe("5.0 GB");
    expect(duration(59)).toBe("0 min");
    expect(duration(3720)).toBe("1 h 2 min");
  });

  it("names a series by its metric and own labels", () => {
    expect(
      seriesName({
        metric: "filesystem_used_percent",
        attrs: { mountpoint: "/data" },
      }),
    ).toBe("Filesystem used, /data");
    expect(seriesName({ metric: "custom_metric", attrs: {} })).toBe(
      "custom_metric",
    );
  });
});
