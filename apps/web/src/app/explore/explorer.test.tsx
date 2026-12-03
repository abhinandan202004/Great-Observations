import {
  cleanup,
  fireEvent,
  render,
  screen,
  within,
} from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";

const replace = vi.fn();
let search = "";
vi.mock("next/navigation", () => ({
  useSearchParams: () => new URLSearchParams(search),
  useRouter: () => ({ replace }),
  usePathname: () => "/explore",
}));
const drawn = vi.fn();
vi.mock("@/app/chart", () => ({
  SeriesChart: (props: { lines: { name: string; color: string }[] }) => {
    drawn(props.lines.map((line) => [line.name, line.color]));
    return null;
  },
}));

import { Explorer } from "./explorer";

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
  replace.mockClear();
  drawn.mockClear();
});

const series = (host: string, values: number[]) => ({
  labels: { "host.name": host },
  points: values.map((value, i) => ({
    time: `2026-12-03T11:0${i}:00Z`,
    value,
  })),
});

function stubApi() {
  const fetch = vi.fn(async (url: string) => {
    const path = url.split("?")[0];
    if (path === "/api/services") return Response.json(["demo-host"]);
    if (path === "/api/services/demo-host/metrics")
      return Response.json(["cpu_percent"]);
    if (path === "/api/query/labels")
      return Response.json({ "host.name": ["web-1", "web-2"] });
    if (path === "/api/query/metrics")
      return Response.json([
        series("web-1", [10, 30, 20]),
        series("web-2", [50, 40]),
      ]);
    return new Response("not found", { status: 404 });
  });
  vi.stubGlobal("fetch", fetch);
  return fetch;
}

describe("Explorer", () => {
  it("charts a linked query per host, in fixed colours, and lists each series' values", async () => {
    search = `q=${encodeURIComponent('{"s":"demo-host","m":"cpu_percent","g":"host.name"}')}&from=now-6h`;
    const fetch = stubApi();
    render(<Explorer />);

    const table = await screen.findByRole("table", {
      name: "Values over the range",
    });
    const row = within(table).getByRole("row", { name: /cpu_percent web-1/ });
    expect(
      within(row)
        .getAllByRole("cell")
        .map((cell) => cell.textContent),
    ).toEqual(["20.0%", "10.0%", "30.0%"]);
    expect(drawn).toHaveBeenLastCalledWith([
      ["cpu_percent web-1", "--series-1"],
      ["cpu_percent web-2", "--series-2"],
    ]);
    const asked = fetch.mock.calls
      .map(([url]) => url)
      .find((url) => url.startsWith("/api/query/metrics"))!;
    const query = new URL(asked, "http://web").searchParams;
    expect(query.get("group_by")).toBe("host.name");
    expect(Date.parse(query.get("to")!) - Date.parse(query.get("from")!)).toBe(
      6 * 3_600_000,
    );

    // Hiding a series keeps the other's colour.
    fireEvent.click(
      screen.getByRole("checkbox", { name: "cpu_percent web-1" }),
    );
    expect(drawn).toHaveBeenLastCalledWith([
      ["cpu_percent web-2", "--series-2"],
    ]);
  });

  it("writes an edited query into the URL", async () => {
    search = `q=${encodeURIComponent('{"s":"demo-host","m":"cpu_percent"}')}`;
    stubApi();
    render(<Explorer />);
    await screen.findByRole("table", { name: "Values over the range" });

    fireEvent.change(screen.getByRole("combobox", { name: "Aggregate" }), {
      target: { value: "max" },
    });
    const url = new URL(replace.mock.lastCall![0], "http://web");
    expect(url.pathname).toBe("/explore");
    expect(JSON.parse(url.searchParams.get("q")!)).toEqual({
      s: "demo-host",
      m: "cpu_percent",
      a: "max",
    });
  });

  it("starts with one query to fill in", async () => {
    search = "";
    stubApi();
    render(<Explorer />);
    expect(
      await screen.findByText("Choose a metric to chart it."),
    ).toBeDefined();
    expect(screen.getByRole("group", { name: "Query 1" })).toBeDefined();
  });
});
