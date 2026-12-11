import { describe, expect, it } from "vitest";
import { apdexWord, bandLabel, errorState, perSecond } from "./apm";

describe("apm", () => {
  it("names Apdex scores by their standard bands", () => {
    expect([1, 0.94, 0.9, 0.7, 0.5, 0.49].map(apdexWord)).toEqual([
      "excellent",
      "excellent",
      "good",
      "fair",
      "poor",
      "unacceptable",
    ]);
  });

  it("words an error rate as well as colouring it", () => {
    expect(errorState(0.5)).toEqual({ token: "--color-success", word: "healthy" });
    expect(errorState(1)).toEqual({ token: "--color-warn", word: "degraded" });
    expect(errorState(12)).toEqual({ token: "--color-error", word: "failing" });
  });

  it("names the heatmap's duration bands, open at both ends", () => {
    const bands = [1, 2, 5, 1000];
    expect([0, 1, 3, 4].map((b) => bandLabel(bands, b))).toEqual([
      "under 1 ms",
      "1 to 2 ms",
      "5 to 1,000 ms",
      "over 1,000 ms",
    ]);
  });

  it("writes request rates people can read", () => {
    expect([perSecond(3.893), perSecond(1234.5)]).toEqual(["3.89/s", "1,235/s"]);
  });
});
