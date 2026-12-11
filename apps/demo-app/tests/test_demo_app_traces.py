from infrawatch_demo_app.telemetry import Checkout, new_ids, resource_spans, trace_spans

MS = 1_000_000


def checkout(ok: bool = True, pay_ms: int = 40) -> Checkout:
    return Checkout(0, 2 * MS, (2 + pay_ms) * MS, (3 + pay_ms) * MS, ok, *new_ids())


def test_a_checkout_is_four_spans_across_two_services_in_one_chain() -> None:
    c = checkout()
    spans = trace_spans(c)
    root, client = spans["checkout"]
    server, query = spans["payments"]

    assert [s["name"] for s in (root, client, server, query)] == [
        "POST /checkout",
        "POST /pay",
        "POST /pay",
        "SELECT cards",
    ]
    assert {s["traceId"] for s in (root, client, server, query)} == {c.trace_id}
    assert root["spanId"] == c.span_id and root["parentSpanId"] == ""
    assert client["parentSpanId"] == root["spanId"]
    assert server["parentSpanId"] == client["spanId"]
    assert query["parentSpanId"] == server["spanId"]
    assert (root["kind"], client["kind"], server["kind"], query["kind"]) == (2, 3, 2, 3)
    assert {"key": "db.system", "value": {"stringValue": "postgresql"}} in query["attributes"]
    assert all(s["status"] == {} for s in (root, client, server, query))


def test_a_failed_or_slow_payment_shows_in_the_spans() -> None:
    root, client = trace_spans(checkout(ok=False))["checkout"]
    server, query = trace_spans(checkout(ok=False))["payments"]
    assert (
        root["status"]
        == client["status"]
        == server["status"]
        == {
            "code": 2,
            "message": "payment-gateway returned an error",
        }
    )
    assert query["status"] == {}  # the card lookup itself worked

    server, query = trace_spans(checkout(pay_ms=840))["payments"]
    took = int(server["endTimeUnixNano"]) - int(server["startTimeUnixNano"])
    looked_up = int(query["endTimeUnixNano"]) - int(query["startTimeUnixNano"])
    assert took == 840 * MS and looked_up == 15 * MS  # the slowness is the payment's own


def test_queued_spans_export_as_one_resource_per_service() -> None:
    spans = trace_spans(checkout())
    queued = [(service, one) for service, found in spans.items() for one in found]
    exported = resource_spans(queued)["resourceSpans"]
    assert [r["resource"]["attributes"][0]["value"]["stringValue"] for r in exported] == [
        "checkout",
        "payments",
    ]
    assert [len(r["scopeSpans"][0]["spans"]) for r in exported] == [2, 2]
