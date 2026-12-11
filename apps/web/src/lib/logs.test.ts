import { describe, expect, it } from "vitest";
import {
  appendOlder,
  cursor,
  filterQuery,
  type LogLine,
  MAX_SHOWN,
  mergeTail,
  toggleFilter,
} from "./logs";

const line = (id: string): LogLine => ({
  id,
  time: "2026-12-11T12:00:00Z",
  service: "checkout",
  level: "info",
  message: id,
  correlation_id: null,
});

describe("logs", () => {
  it("names a line by its time and id", () => {
    expect(cursor(line("a"))).toBe("2026-12-11T12:00:00Z,a");
  });

  it("sends every filter in the URL, and the range", () => {
    const params = new URLSearchParams("service=a&service=b&level=error&match=k=v&q=boom&tail=1");
    const query = filterQuery(params, "S", "U");
    expect(query.getAll("service")).toEqual(["a", "b"]);
    expect(query.get("match")).toBe("k=v");
    expect(query.get("q")).toBe("boom");
    expect(query.get("until")).toBe("U");
    expect(query.has("tail")).toBe(false);
    expect(filterQuery(params, "S").has("until")).toBe(false);
  });

  it("toggles a facet value, and keeps one value per attribute", () => {
    expect(toggleFilter("service", ["a"], "b")).toEqual(["a", "b"]);
    expect(toggleFilter("service", ["a", "b"], "a")).toEqual(["b"]);
    expect(toggleFilter("match", ["k=v", "x=1"], "k=w")).toEqual(["x=1", "k=w"]);
    expect(toggleFilter("match", ["k=v"], "k=v")).toEqual([]);
  });

  it("puts newer lines on top without repeats, and keeps at most the newest MAX_SHOWN", () => {
    expect(mergeTail([line("b"), line("a")], [line("c"), line("b")]).map((l) => l.id)).toEqual([
      "c",
      "b",
      "a",
    ]);
    const many = Array.from({ length: MAX_SHOWN }, (_, i) => line(String(i)));
    const merged = mergeTail(many, [line("new")]);
    expect(merged).toHaveLength(MAX_SHOWN);
    expect(merged[0].id).toBe("new");
  });

  it("adds an older page below without repeats", () => {
    expect(appendOlder([line("b")], [line("b"), line("a")]).map((l) => l.id)).toEqual(["b", "a"]);
  });
});
