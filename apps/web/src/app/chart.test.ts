import { describe, expect, it, vi } from "vitest";

// jsdom has no canvas; only the option builder is under test.
vi.mock("echarts/core", () => ({ use: vi.fn() }));

import { chartOption, type Plotted } from "./chart";

const inks = { ink: "#fff", muted: "#999", rule: "#444", paper: "#111" };
const line = (name: string, color: string): Plotted & { resolved: string } => ({
  name,
  color,
  resolved: `resolved ${color}`,
  points: [
    { time: "2026-11-17T10:00:00Z", value: 1.5 },
    { time: "2026-11-17T10:00:05Z", value: 2 },
  ],
});

describe("chartOption", () => {
  it("draws the samples as a line and every change event as a marker", () => {
    const option = chartOption(
      [line("cpu", "--color-accent")],
      [{ time: "2026-11-17T10:00:03Z", kind: "deploy", summary: "v2" }],
      inks,
    );

    const [only] = option.series;
    expect(only.data).toEqual([
      ["2026-11-17T10:00:00Z", 1.5],
      ["2026-11-17T10:00:05Z", 2],
    ]);
    expect(only.markLine.data).toEqual([
      { name: "deploy", xAxis: "2026-11-17T10:00:03Z" },
    ]);
    expect(only).not.toHaveProperty("endLabel");
  });

  it("gives each series its own colour and names two to four at the line's end", () => {
    const option = chartOption(
      [line("web-1", "--series-1"), line("web-2", "--series-2")],
      [],
      inks,
      "area",
    );

    expect(option.series.map((s) => s.itemStyle.color)).toEqual([
      "resolved --series-1",
      "resolved --series-2",
    ]);
    expect(
      option.series.every((s) => "areaStyle" in s && "endLabel" in s),
    ).toBe(true);
    expect(option.series[0].endLabel?.color).toBe("#fff");
  });

  it("draws bars with rounded tops and no end labels", () => {
    const [bar] = chartOption(
      [line("a", "--series-1"), line("b", "--series-2")],
      [],
      inks,
      "bar",
    ).series;
    expect(bar.type).toBe("bar");
    expect(bar.itemStyle.borderRadius).toEqual([4, 4, 0, 0]);
    expect(bar).not.toHaveProperty("endLabel");
  });
});
