import { describe as group, expect, it } from "vitest";
import { type Draft, describe } from "./drafts";

const draft: Draft = {
  id: "d1",
  rule: "Checkout error rate high",
  kind: "threshold",
  service: "checkout",
  metric: "error_rate_percent",
  attrs: {},
  comparator: "above",
  threshold: 15,
  severity: "P2",
  breach_started_at: "2026-11-19T09:00:00Z",
  last_fired_at: "2026-11-19T09:01:00Z",
  fire_count: 1,
  snapshot: [{ time: "2026-11-19T09:01:00Z", value: 42 }],
};

group("describe", () => {
  it("states the breach, the latest value and how often it fired", () => {
    const text = describe(draft, draft.service);

    expect(text).toContain("error_rate_percent on checkout was above 15");
    expect(text).toContain("latest 42");
    expect(text).toContain('"Checkout error rate high" fired once');
    expect(describe({ ...draft, fire_count: 3 }, "checkout")).toContain("fired 3 times");
  });

  it("names the host when the series that fired came from one", () => {
    const onHost = { ...draft, attrs: { "host.name": "web-1" } };

    expect(describe(onHost, "checkout")).toContain("error_rate_percent on checkout (host web-1) was");
  });

  it("describes an anomaly by its usual range, not a threshold", () => {
    const anomaly = { ...draft, kind: "anomaly" as const, threshold: null };

    expect(describe(anomaly, "checkout")).toContain(
      "error_rate_percent on checkout rose well above its usual range from",
    );
    expect(describe({ ...anomaly, comparator: "either" }, "checkout")).toContain(
      "moved well outside its usual range",
    );
  });

  it("says a series stopped reporting, and counts log lines, rather than naming a range", () => {
    const host = {
      ...draft,
      kind: "absence" as const,
      metric: "cpu_percent",
      attrs: { "host.name": "web-1" },
      comparator: "either" as const,
      threshold: null,
    };
    expect(describe(host, "demo-host")).toMatch(
      /^cpu_percent on demo-host \(host web-1\) stopped reporting at /,
    );
    expect(describe(host, "demo-host")).not.toContain("usual range");

    const slo = { ...draft, kind: "slo" as const, metric: "error budget burn", threshold: null };
    expect(describe(slo, "checkout")).toMatch(
      /^checkout's error budget burned faster than allowed from .*, latest 42\.0× the limit\. /,
    );

    const log = { ...draft, kind: "log" as const, metric: "log lines", threshold: 0 };
    expect(describe(log, "checkout")).toMatch(
      /^checkout logged more than 0 matching lines in its window from .*, latest 42\. The alert/,
    );
  });
});
