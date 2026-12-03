import { describe, expect, it } from "vitest";
import { namedRange, readWindow, refreshMs, resolve } from "./timerange";

const NOW = Date.parse("2026-12-03T12:00:00Z");
const params = (query: string) => new URLSearchParams(query);

describe("resolve", () => {
  it("reads now, relative offsets and ISO times", () => {
    expect(resolve("now", NOW)?.toISOString()).toBe("2026-12-03T12:00:00.000Z");
    expect(resolve("now-15m", NOW)?.toISOString()).toBe(
      "2026-12-03T11:45:00.000Z",
    );
    expect(resolve("now-7d", NOW)?.toISOString()).toBe(
      "2026-11-26T12:00:00.000Z",
    );
    expect(resolve("2026-12-01T08:30:00Z", NOW)?.toISOString()).toBe(
      "2026-12-01T08:30:00.000Z",
    );
  });

  it("names nothing for text that is not a time", () => {
    for (const bad of [
      "",
      "5",
      "May",
      "now-",
      "now-5w",
      "now+5m",
      "yesterday",
    ]) {
      expect(resolve(bad, NOW)).toBeNull();
    }
  });
});

describe("readWindow", () => {
  it("defaults to the last hour, not refreshing", () => {
    expect(readWindow(params(""), NOW)).toEqual({
      from: "now-1h",
      to: "now",
      refresh: "off",
    });
  });

  it("keeps a valid window and refresh from the URL", () => {
    const window = readWindow(params("from=now-6h&to=now&refresh=30s"), NOW);
    expect(window).toEqual({ from: "now-6h", to: "now", refresh: "30s" });
    expect(namedRange(window)).toBe("now-6h");
  });

  it("treats an absolute window as a custom range", () => {
    const window = readWindow(
      params("from=2026-12-03T10:00:00Z&to=2026-12-03T11:00:00Z"),
      NOW,
    );
    expect(window.from).toBe("2026-12-03T10:00:00Z");
    expect(namedRange(window)).toBeNull();
  });

  it("falls back on a backwards or unreadable window and an unknown refresh", () => {
    expect(readWindow(params("from=now&to=now-1h"), NOW).from).toBe("now-1h");
    expect(readWindow(params("from=garbage"), NOW).from).toBe("now-1h");
    expect(readWindow(params("refresh=1s"), NOW).refresh).toBe("off");
  });
});

it("turns a refresh into milliseconds", () => {
  expect(refreshMs("5s")).toBe(5000);
  expect(refreshMs("1m")).toBe(60_000);
  expect(refreshMs("off")).toBeNull();
});
