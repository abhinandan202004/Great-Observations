import { cleanup, fireEvent, render, screen, waitFor, within } from "@testing-library/react";
import { afterEach, expect, it, vi } from "vitest";

const replace = vi.fn();
const push = vi.fn();
let search = "";
vi.mock("next/navigation", () => ({
  useParams: () => ({ id: "d1" }),
  useSearchParams: () => new URLSearchParams(search),
  useRouter: () => ({ replace, push }),
  usePathname: () => "/dashboards/d1",
}));
vi.mock("@/app/chart", () => ({
  SeriesChart: (props: { label: string }) => <p>{props.label}</p>,
}));

import { DashboardView } from "./dashboard";

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
  replace.mockClear();
  push.mockClear();
});

const cpu = { s: "demo-host", m: "cpu_percent", f: "host.name=$host" };
const stored = {
  id: "d1",
  title: "Hosts",
  owner: "Dev",
  can_edit: true,
  updated_at: "2026-12-04T10:00:00Z",
  panels: [
    { title: "CPU now", kind: "gauge", max: 100, queries: [cpu] },
    { title: "CPU latest", kind: "stat", queries: [cpu] },
    { title: "CPU over time", kind: "line", queries: [cpu] },
  ],
};
const series = [
  {
    labels: {},
    points: [
      { time: "2026-12-04T10:00:00Z", value: 40 },
      { time: "2026-12-04T10:01:00Z", value: 42.5 },
    ],
  },
];

function stubApi() {
  const sent: string[] = [];
  vi.stubGlobal(
    "fetch",
    vi.fn(async (url: string, init?: RequestInit) => {
      const path = url.replace("/api", "");
      sent.push(`${init?.method ?? "GET"} ${path} ${init?.body ?? ""}`.trim());
      const bare = path.split("?")[0];
      if (bare === "/dashboards/d1" && init?.method === "PUT")
        return Response.json({ ...stored, ...JSON.parse(String(init.body)) });
      if (bare === "/dashboards/d1") return Response.json(stored);
      if (bare === "/services") return Response.json(["demo-host", "checkout"]);
      if (bare === "/hosts") {
        await new Promise((done) => setTimeout(done, 50)); // the host list answers last
        return Response.json([{ name: "web-1" }, { name: "web-2" }]);
      }
      if (bare === "/query/metrics") return Response.json(series);
      if (bare === "/query/labels") return Response.json({});
      if (bare.endsWith("/metrics")) return Response.json(["cpu_percent"]);
      return new Response("not found", { status: 404 });
    }),
  );
  return sent;
}

it("draws each panel as its kind, for the host chosen in the URL", async () => {
  search = "var-host=web-2&from=now-6h";
  const sent = stubApi();
  render(<DashboardView />);

  expect(await screen.findByRole("heading", { level: 1, name: "Hosts" })).toBeDefined();
  expect(screen.getByRole("combobox", { name: "Host" })).toHaveProperty("value", "web-2");
  const gauge = (await screen.findByRole("heading", { name: "CPU now" })).closest("article")!;
  expect(await within(gauge).findByRole("meter", { name: "cpu_percent, of 100" })).toHaveProperty(
    "value",
    42.5,
  );
  expect(within(gauge).getByText("42.5%")).toBeDefined();
  const stat = screen.getByRole("heading", { name: "CPU latest" }).closest("article")!;
  expect(within(stat).getByText("42.5%")).toBeDefined();
  expect(await screen.findByText("Line chart of cpu_percent.")).toBeDefined();

  const asked = sent.find((line) => line.includes("/query/metrics"))!;
  expect(new URL(asked.split(" ")[1], "http://web").searchParams.get("match")).toBe(
    "host.name=web-2",
  );
});

it("reorders panels while editing, announces the move, and saves the new order", async () => {
  search = "";
  const sent = stubApi();
  render(<DashboardView />);
  fireEvent.click(await screen.findByRole("button", { name: "Edit" }));
  // With no host in the URL, the first host is used from the very first query.
  const matches = sent
    .filter((line) => line.includes("/query/metrics"))
    .map((line) => new URL(line.split(" ")[1], "http://web").searchParams.get("match"));
  expect(matches.length).toBeGreaterThan(0);
  expect(new Set(matches)).toEqual(new Set(["host.name=web-1"]));

  const down = screen.getByRole("button", { name: "Move down CPU now" });
  fireEvent.click(down);
  expect(screen.getByRole("status").textContent).toBe("CPU now moved to position 2 of 3.");
  // The panel keeps its nodes as it moves, so the pressed button still belongs to it.
  expect(down.getAttribute("aria-label")).toBe("Move down CPU now");
  const legends = screen.getAllByText(/^Panel \d: /).map((l) => l.textContent);
  expect(legends).toEqual(["Panel 1: CPU latest", "Panel 2: CPU now", "Panel 3: CPU over time"]);

  fireEvent.submit(screen.getByRole("form", { name: "Edit dashboard" }));
  await waitFor(() => expect(sent.some((line) => line.startsWith("PUT /dashboards/d1"))).toBe(true));
  const saved = JSON.parse(sent.find((line) => line.startsWith("PUT"))!.slice("PUT /dashboards/d1 ".length));
  expect(saved.panels.map((p: { title: string }) => p.title)).toEqual([
    "CPU latest",
    "CPU now",
    "CPU over time",
  ]);
  expect(saved.panels[1]).toEqual({ title: "CPU now", kind: "gauge", max: 100, queries: [cpu] });
  expect(await screen.findByText("Saved.")).toBeDefined();
});
