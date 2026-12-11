import { cleanup, fireEvent, render, screen, within } from "@testing-library/react";
import { afterEach, expect, it, vi } from "vitest";

vi.mock("next/navigation", () => ({ useParams: () => ({ id: "4bf92f3577b34da6a3ce929d0e0e4736" }) }));

import { TraceView } from "./trace";

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

const at = (ms: number) => new Date(Date.UTC(2026, 11, 11, 12) + ms).toISOString();
const span = (id: string, parent: string | null, service: string, name: string, start: number,
  duration: number, status = "unset") => ({
  span_id: id, parent_span_id: parent, service, name, kind: "server", start: at(start),
  duration_ms: duration, status, status_message: status === "error" ? "payment declined" : null,
  attrs: { "http.route": "/pay" }, events: [],
});
const trace = (logs: unknown) => ({
  trace_id: "4bf92f3577b34da6a3ce929d0e0e4736",
  spans: [
    span("c", "b", "payments", "POST /pay", 10, 40, "error"),
    span("a", null, "checkout", "POST /checkout", 0, 100, "error"),
    span("b", "a", "checkout", "POST /pay", 10, 50, "error"),
  ],
  logs,
});
const stub = (body: unknown) =>
  vi.stubGlobal("fetch", vi.fn(async () => Response.json(body)));

it("draws the spans as a tree on one timeline, errors in words, and opens a span", async () => {
  stub(trace([]));
  render(<TraceView />);

  expect(await screen.findByRole("heading", { level: 1, name: "POST /checkout" })).toBeDefined();
  const rows = within(screen.getByRole("table")).getAllByRole("row").filter((r) => !r.hidden);
  const names = rows.slice(1).map((r) => r.querySelector("th")?.textContent);
  expect(names).toEqual(["POST /checkout", "POST /pay", "POST /pay"]);
  expect(rows[3].querySelector("th")!.getAttribute("style")).toContain("--depth: 2");
  expect(rows[2].querySelector<HTMLElement>(".span-bar")!.style.getPropertyValue("--offset")).toBe("10");
  expect(within(rows[3]).getByText("Error")).toBeDefined();
  expect(screen.getByText("3, 3 with errors")).toBeDefined();
  expect(screen.getByText("No log lines name this trace.")).toBeDefined();

  const open = within(rows[3]).getByRole("button", { name: "POST /pay" });
  fireEvent.click(open);
  const detail = document.getElementById(open.getAttribute("aria-controls")!)!;
  expect(detail.hidden).toBe(false);
  expect(within(detail).getByText("payment declined")).toBeDefined();
  expect(within(detail).getByText("/pay")).toBeDefined();
});

it("says so when the role may not read the trace's logs", async () => {
  stub(trace(null));
  render(<TraceView />);
  expect(await screen.findByText("Your role cannot read logs.")).toBeDefined();
});
