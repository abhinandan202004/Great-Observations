"""Uptime checks: which URLs may be probed, and whether an answer counts as up.

Checks are added by Admins and are meant to watch internal services too, so private addresses
are allowed. Only link-local addresses, where cloud metadata services answer, are refused.
"""

import ipaddress
import re
from urllib.parse import urlsplit

EXPECTED = re.compile(r"^([23]xx|[1-5]\d\d)$")
METADATA = ipaddress.ip_address("fd00:ec2::254")  # AWS's IPv6 metadata address


def status_ok(expected: str, code: int) -> bool:
    """``2xx`` or ``3xx`` match the class; anything else is one exact code."""
    if expected.endswith("xx"):
        return code // 100 == int(expected[0])
    return code == int(expected)


def probe_address_ok(address: str) -> bool:
    found = ipaddress.ip_address(address.split("%")[0])  # an IPv6 zone does not change the host
    if isinstance(found, ipaddress.IPv6Address) and found.ipv4_mapped:
        found = found.ipv4_mapped
    return not found.is_link_local and found != METADATA


def probe_url_problem(url: str) -> str | None:
    """Why the URL may not be probed, or None."""
    parts = urlsplit(url)
    if parts.scheme not in {"http", "https"} or not parts.hostname:
        return "A check URL starts with http:// or https:// and names a host."
    if parts.username or parts.password:
        return "A check URL must not contain a user name or password."
    try:
        literal = probe_address_ok(parts.hostname)
    except ValueError:  # a name: the worker checks what it resolves to before each probe
        return None
    return None if literal else "A check may not probe link-local or cloud metadata addresses."
