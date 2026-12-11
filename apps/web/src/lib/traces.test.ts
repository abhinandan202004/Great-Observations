import { describe, expect, it } from "vitest";
import { next, sortRows } from "./sort";
import { ms, type Span, waterfall } from "./traces";

const span = (id: string, parent: string | null, startMs: number, duration: number): Span => ({
  span_id: id,
  parent_span_id: parent,
  service: "checkout",
  name: id,
  kind: "server",
  start: new Date(Date.UTC(2026, 11, 11, 12) + startMs).toISOString(),
  duration_ms: duration,
  status: "unset",
  status_message: null,
  attrs: {},
  events: [],
});

describe("waterfall", () => {
  it("orders spans as a tree, children by start, with bars as shares of the trace", () => {
    const placed = waterfall([
      span("query", "server", 20, 10),
      span("root", null, 0, 100),
      span("late", "root", 60, 40),
      span("client", "root", 10, 50),
      span("server", "client", 15, 40),
    ]);
    expect(placed.map((s) => [s.span_id, s.depth])).toEqual([
      ["root", 0],
      ["client", 1],
      ["server", 2],
      ["query", 3],
      ["late", 1],
    ]);
    const late = placed.at(-1)!;
    expect([late.offset, late.width]).toEqual([60, 40]);
  });

  it("draws a span whose parent never arrived as a root", () => {
    expect(waterfall([span("orphan", "missing", 0, 5)])[0].depth).toBe(0);
    expect(waterfall([])).toEqual([]);
  });

  it("writes durations people can read", () => {
    expect([ms(2.345), ms(42.6), ms(1234), ms(12_500)]).toEqual([
      "2.3 ms",
      "43 ms",
      "1,234 ms",
      "12.5 s",
    ]);
  });
});

describe("sort", () => {
  it("sorts numbers by size and text naturally, both ways", () => {
    const rows = [{ n: 10, t: "b2" }, { n: 9, t: "b10" }, { n: 30, t: "a" }];
    expect(sortRows(rows, (r) => r.n, true).map((r) => r.n)).toEqual([9, 10, 30]);
    expect(sortRows(rows, (r) => r.t, false).map((r) => r.t)).toEqual(["b10", "b2", "a"]);
    expect(next({ key: "n", ascending: true }, "n")).toEqual({ key: "n", ascending: false });
    expect(next({ key: "n", ascending: false }, "t")).toEqual({ key: "t", ascending: true });
  });
});
