import { describe, expect, it } from "vitest";
import { body, fromStored, imported, type Panel, substitute, variablesOf } from "./dashboards";
import { blank } from "./explore";

const cpu = { ...blank("demo-host"), metric: "cpu_percent", filter: "host.name=$host" };
const requests = { ...blank("$service"), metric: "request_rate_per_s" };
const panels: Panel[] = [
  { title: "CPU", kind: "gauge", max: 100, queries: [cpu] },
  { title: "Requests", kind: "line", queries: [requests] },
];

describe("variables", () => {
  it("are found wherever a query names them", () => {
    expect(variablesOf(panels)).toEqual(["service", "host"]);
    expect(variablesOf([panels[0]])).toEqual(["host"]);
    expect(variablesOf([])).toEqual([]);
  });

  it("are replaced by their chosen values, and left as written when unset", () => {
    expect(substitute(cpu, { host: "web-1" }).filter).toBe("host.name=web-1");
    expect(substitute(requests, { service: "checkout" }).service).toBe("checkout");
    expect(substitute(requests, {}).service).toBe("$service");
  });
});

it("exports a dashboard that imports back unchanged", () => {
  const file = JSON.stringify(body("Hosts", panels));
  expect(JSON.parse(file).panels[0]).toEqual({
    title: "CPU",
    kind: "gauge",
    max: 100,
    queries: [{ s: "demo-host", m: "cpu_percent", f: "host.name=$host" }],
  });
  const back = imported(file);
  expect(
    fromStored({ ...back, id: "d1", owner: null, can_edit: false, updated_at: "" }).panels,
  ).toEqual(panels);
});

it("refuses a file that is not a dashboard", () => {
  expect(() => imported('{"name":"x"}')).toThrow("not an exported InfraWatch dashboard");
  expect(() => imported("[]")).toThrow("not an exported InfraWatch dashboard");
  expect(() => imported("{oops")).toThrow();
});
