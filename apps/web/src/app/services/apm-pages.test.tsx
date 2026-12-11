import { cleanup, fireEvent, render, screen, waitFor, within } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";

let search = "";
vi.mock("next/navigation", () => ({
  useSearchParams: () => new URLSearchParams(search),
  useRouter: () => ({ replace: vi.fn(), push: vi.fn() }),
  usePathname: () => "/services",
  useParams: () => ({ service: "payments" }),
}));
vi.mock("@/app/chart", () => ({
  SeriesChart: (props: { label: string }) => <p>{props.label}</p>,
}));
vi.mock("@/app/apm-charts", () => ({
  LatencyHeatmap: (props: { label: string }) => <p>{props.label}</p>,
  ServiceGraph: (props: { label: string }) => <p>{props.label}</p>,
}));

import { ServiceMapView } from "../service-map/service-map";
import { ServiceView } from "./[service]/service";
import { ServicesView } from "./services";

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

const figures = (name: string, rate: number, errors: number, apdex: number) => ({
  name,
  requests: rate * 60,
  rate,
  error_percent: errors,
  p50_ms: 20,
  p95_ms: 58.4,
  p99_ms: 60.5,
  apdex,
});

function stubApi(answers: Record<string, unknown>) {
  const sent: URL[] = [];
  vi.stubGlobal(
    "fetch",
    vi.fn(async (url: string) => {
      const asked = new URL(url.replace("/api", ""), "http://web");
      sent.push(asked);
      return Response.json(answers[asked.pathname] ?? []);
    }),
  );
  return sent;
}

describe("APM pages", () => {
  it("lists services with Apdex in words, linked, and sorts by errors", async () => {
    search = "from=now-1h";
    stubApi({
      "/apm/services": [figures("checkout", 4, 1.16, 1), figures("payments", 2, 12, 0.62)],
    });
    render(<ServicesView />);

    const link = await screen.findByRole("link", { name: "payments" });
    expect(link.getAttribute("href")).toBe("/services/payments?from=now-1h");
    expect(screen.getByText("1.00 excellent")).toBeDefined();
    expect(screen.getByText("0.62 poor")).toBeDefined();
    fireEvent.click(screen.getByRole("button", { name: "Errors" }));
    fireEvent.click(screen.getByRole("button", { name: "Errors" }));
    const first = within(screen.getAllByRole("row")[1]).getByRole("rowheader");
    expect(first.textContent).toBe("payments");
    expect(within(screen.getAllByRole("row")[1]).getByText("12%").dataset.level).toBe("error");
  });

  it("shows one service's figures, operations, bands, and the traces slower than its p95", async () => {
    search = "";
    const sent = stubApi({
      "/apm/services/payments": {
        service: figures("payments", 3.89, 1.16, 1),
        operations: [figures("POST /pay", 3.89, 1.16, 1)],
        step_seconds: 60,
        rate: [],
        errors: [],
        p95: [],
        bands: [1, 2, 5, 10, 20, 50, 100],
        heatmap: [
          { time: "2026-12-11T12:00:00Z", band: 6, count: 200 },
          { time: "2026-12-11T12:01:00Z", band: 6, count: 30 },
          { time: "2026-12-11T12:01:00Z", band: 7, count: 2 },
        ],
      },
      "/traces": [
        {
          trace_id: "a".repeat(32),
          start: "2026-12-11T12:00:00Z",
          duration_ms: 840,
          spans: 4,
          errors: true,
          service: "checkout",
          operation: "POST /checkout",
          services: ["checkout", "payments"],
        },
      ],
    });
    render(<ServiceView />);

    expect(await screen.findByRole("heading", { level: 1, name: "payments" })).toBeDefined();
    expect(screen.getByText("Apdex, excellent", { exact: false })).toBeDefined();
    expect(screen.getByRole("rowheader", { name: "POST /pay" })).toBeDefined();
    const bands = screen.getByRole("table", { name: "Requests per duration band" });
    expect(within(bands).getAllByRole("row").slice(1).map((r) => r.textContent)).toEqual([
      "50 to 100 ms230",
      "over 100 ms2",
    ]);
    const slow = await screen.findByRole("link", { name: "POST /checkout, 840 ms, with errors" });
    expect(slow.getAttribute("href")).toBe(`/traces/${"a".repeat(32)}`);
    await waitFor(() => expect(sent.some((u) => u.pathname === "/traces")).toBe(true));
    const asked = sent.find((u) => u.pathname === "/traces")!.searchParams;
    expect([asked.get("service"), asked.get("min_ms")]).toEqual(["payments", "58.4"]);
  });

  it("lists every call of the map as a table, errors in words", async () => {
    search = "";
    stubApi({
      "/apm/map": {
        nodes: [
          { name: "checkout", kind: "service", rate: 4, error_percent: 6 },
          { name: "payments", kind: "service", rate: 4, error_percent: 6 },
          { name: "postgresql", kind: "database", rate: 4, error_percent: 0 },
        ],
        edges: [
          { source: "checkout", target: "payments", rate: 3.9, error_percent: 6 },
          { source: "payments", target: "postgresql", rate: 3.9, error_percent: 0 },
        ],
      },
    });
    render(<ServiceMapView />);

    const table = await screen.findByRole("table", { name: "Calls between services and databases" });
    const rows = within(table).getAllByRole("row").slice(1);
    expect(rows.map((r) => r.textContent)).toEqual([
      "checkoutpayments3.90/s6%, failing",
      "paymentspostgresql3.90/s0%, healthy",
    ]);
    expect(within(rows[0]).getByRole("link", { name: "payments" }).getAttribute("href")).toBe(
      "/services/payments",
    );
    expect(within(rows[1]).queryByRole("link", { name: "postgresql" })).toBeNull();
    expect(screen.getByText(/^Map of 3 services and databases/)).toBeDefined();
  });
});
