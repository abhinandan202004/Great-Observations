import pytest

from infrawatch_core.uptime import probe_address_ok, probe_url_problem, status_ok


@pytest.mark.parametrize(
    ("expected", "code", "ok"),
    [
        ("2xx", 200, True),
        ("2xx", 204, True),
        ("2xx", 301, False),
        ("3xx", 302, True),
        ("204", 204, True),
        ("204", 200, False),
        ("2xx", 500, False),
    ],
)
def test_an_answer_is_up_when_its_status_is_expected(expected: str, code: int, ok: bool) -> None:
    assert status_ok(expected, code) is ok


@pytest.mark.parametrize(
    "url",
    [
        "http://api:8000/health",  # an internal service is the point
        "http://10.0.0.5/health",
        "http://127.0.0.1:8080/",
        "https://example.com/status",
    ],
)
def test_internal_and_public_hosts_may_be_probed(url: str) -> None:
    assert probe_url_problem(url) is None


@pytest.mark.parametrize(
    "url",
    [
        "http://169.254.169.254/latest/meta-data",
        "http://[fe80::1]/",
        "http://[fd00:ec2::254]/",
        "http://[::ffff:169.254.169.254]/",
        "ftp://example.com/",
        "https://user:pw@example.com/",
        "http:///nohost",
    ],
)
def test_metadata_addresses_and_odd_urls_are_refused(url: str) -> None:
    assert probe_url_problem(url) is not None


def test_resolved_addresses_are_judged_the_same_way() -> None:
    assert probe_address_ok("172.18.0.4")
    assert not probe_address_ok("169.254.169.254")
    assert not probe_address_ok("fe80::1%eth0")
