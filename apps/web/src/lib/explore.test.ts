import { describe, expect, it } from "vitest";
import {
  blank,
  formatValue,
  queryPath,
  readQueries,
  seriesColor,
  seriesName,
  writeQuery,
} from "./explore";

const cpu = { ...blank("demo-host"), metric: "cpu_percent" };

describe("queries in the URL", () => {
  it("round-trip through their q parameters, leaving defaults out", () => {
    const grouped = {
      ...cpu,
      agg: "max" as const,
      groupBy: "host.name",
      filter: "os.type=linux",
    };
    const params = new URLSearchParams();
    params.append("q", writeQuery(cpu));
    params.append("q", writeQuery(grouped));
    expect(writeQuery(cpu)).toBe('{"s":"demo-host","m":"cpu_percent"}');
    expect(readQueries(params)).toEqual([cpu, grouped]);
  });

  it("skip a malformed query and cap how many are read", () => {
    const params = new URLSearchParams();
    params.append("q", "{not json");
    params.append("q", JSON.stringify({ s: "x", m: "y", a: "median", r: 1 }));
    for (let i = 0; i < 6; i++) params.append("q", writeQuery(cpu));
    const read = readQueries(params);
    expect(read).toHaveLength(4); // five read, the malformed one skipped
    expect(read[0]).toMatchObject({ agg: "avg", rate: true });
  });
});

it("asks the API for the query's aggregate, rate, group and filter", () => {
  const path = queryPath(
    {
      ...cpu,
      agg: "p95",
      rate: true,
      groupBy: "host.name",
      filter: "host.name=web 1",
    },
    "2026-12-03T11:00:00.000Z",
    "2026-12-03T12:00:00.000Z",
  );
  const query = new URL(path, "http://web").searchParams;
  expect(path.startsWith("/query/metrics?")).toBe(true);
  expect(Object.fromEntries(query)).toEqual({
    service: "demo-host",
    metric: "cpu_percent",
    from: "2026-12-03T11:00:00.000Z",
    to: "2026-12-03T12:00:00.000Z",
    agg: "p95",
    rate: "true",
    group_by: "host.name",
    match: "host.name=web 1",
  });
});

it("names and formats a series by its query", () => {
  expect(seriesName(cpu, { "host.name": "web-1" })).toBe("cpu_percent web-1");
  expect(seriesName({ ...cpu, agg: "p95" }, {})).toBe(
    "cpu_percent (95th percentile)",
  );
  expect(formatValue(cpu, 12.34)).toBe("12.3%");
  expect(formatValue({ ...cpu, metric: "uptime_seconds", rate: true }, 1)).toBe(
    "1/s",
  );
  expect(formatValue(cpu, undefined)).toBe("–");
});

it("gives the first eight series a fixed colour and draws none past them", () => {
  expect(seriesColor(0)).toBe("--series-1");
  expect(seriesColor(7)).toBe("--series-8");
  expect(seriesColor(8)).toBeNull();
});
