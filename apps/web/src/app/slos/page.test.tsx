import { cleanup, fireEvent, render, screen, within } from "@testing-library/react";
import { afterEach, beforeAll, expect, it, vi } from "vitest";
import SlosPage from "./page";

// jsdom has <dialog> without its modal methods: open it, and close it with its return value.
beforeAll(() => {
  HTMLDialogElement.prototype.showModal ??= function (this: HTMLDialogElement) {
    this.open = true;
  };
  HTMLDialogElement.prototype.close ??= function (this: HTMLDialogElement, value?: string) {
    if (value !== undefined) this.returnValue = value;
    this.open = false;
    this.dispatchEvent(new Event("close"));
  };
});

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

const availability = {
  id: "s1",
  name: "Checkout availability",
  service: "checkout",
  kind: "availability",
  operation: null,
  latency_ms: null,
  check_id: null,
  check: null,
  target: 99,
  window_days: 28,
  alert: true,
  severity: "P2",
  rule_id: "r1",
  objective: "99% of all requests succeed, over 28 days",
  events: 61120,
  attainment: 99.141,
  budget_left: 14.1,
  burn_1h: 0.55,
  state: "Healthy",
};
const spent = {
  ...availability,
  id: "s2",
  name: "Checkout latency",
  attainment: 98.5,
  budget_left: -50,
  burn_1h: 3.2,
  state: "Budget spent",
};
const empty = { ...availability, id: "s3", name: "New one", events: 0, attainment: null };

it("shows each SLO's promise, budget and state in words, with a labelled meter", async () => {
  answer({ "GET /slos": [availability, spent, empty], "GET /services": [], "GET /uptime-checks": [] });
  render(<SlosPage />);

  const row = await screen.findByRole("row", { name: /Checkout availability/ });
  const cells = within(row);
  expect(cells.getByText("99% of all requests succeed, over 28 days")).toBeDefined();
  expect(cells.getByText("99.141%")).toBeDefined();
  expect(cells.getByText("0.55×")).toBeDefined();
  expect(cells.getByText("Healthy")).toBeDefined();
  const meter = cells.getByRole("meter", { name: "Error budget left for Checkout availability" });
  expect(meter.getAttribute("value")).toBe("14.1");

  const overspent = within(screen.getByRole("row", { name: /Checkout latency/ }));
  expect(overspent.getByText(/Overspent by 50%/)).toBeDefined();
  expect(overspent.getByText("Budget spent")).toBeDefined();
  expect(overspent.getByRole("meter").getAttribute("value")).toBe("0");
  expect(within(screen.getByRole("row", { name: /New one/ })).getByText("No events yet")).toBeDefined();
});

it("asks only for the fields its kind uses, and sends the whole SLO", async () => {
  const sent = answer({
    "GET /slos": [],
    "GET /services": ["checkout"],
    "GET /uptime-checks": [
      { id: "c1", name: "demo-app health", service: "checkout" },
      { id: "c2", name: "api health", service: "demo-host" },
    ],
    "POST /slos": { ...availability, name: "Up" },
  });
  render(<SlosPage />);
  expect(await screen.findByText("No SLOs yet.")).toBeDefined();
  fireEvent.click(screen.getByRole("button", { name: "New SLO" }));

  const form = await screen.findByRole("form", { name: "New SLO" });
  const ask = within(form);
  await ask.findByRole("option", { name: "checkout" });
  fireEvent.change(ask.getByRole("textbox", { name: "Name" }), { target: { value: "Up" } });
  fireEvent.change(ask.getByRole("combobox", { name: "Service" }), {
    target: { value: "checkout" },
  });
  expect(ask.getByRole("combobox", { name: /Operation/ })).toBeDefined();
  expect(ask.queryByRole("spinbutton", { name: "Answered within (ms)" })).toBeNull();

  fireEvent.click(ask.getByRole("radio", { name: "Latency" }));
  expect(ask.getByRole("spinbutton", { name: "Answered within (ms)" })).toBeDefined();

  fireEvent.click(ask.getByRole("radio", { name: "Uptime" }));
  expect(ask.queryByRole("combobox", { name: /Operation/ })).toBeNull();
  const check = ask.getByRole("combobox", { name: "Uptime check" });
  // Only the chosen service's checks are offered.
  expect(within(check).queryByRole("option", { name: "api health" })).toBeNull();
  fireEvent.change(check, { target: { value: "c1" } });
  fireEvent.change(ask.getByRole("spinbutton", { name: "Target (% good)" }), {
    target: { value: "99.9" },
  });
  fireEvent.click(ask.getByRole("radio", { name: "7 days" }));
  fireEvent.submit(form);

  expect(await screen.findByText(/Created Up; its counts fill in/)).toBeDefined();
  const post = sent.find((line) => line.startsWith("POST /slos "))!;
  expect(JSON.parse(post.slice("POST /slos ".length))).toEqual({
    name: "Up",
    service: "checkout",
    kind: "uptime",
    operation: null,
    latency_ms: null,
    check_id: "c1",
    target: 99.9,
    window_days: 7,
    alert: true,
    severity: "P2",
  });
});

/** Answer by method and path; record each request so the test can check what was sent. */
function answer(byRequest: Record<string, unknown>) {
  const sent: string[] = [];
  vi.stubGlobal(
    "fetch",
    vi.fn((url: string, init?: RequestInit) => {
      const key = `${init?.method ?? "GET"} ${url.replace("/api", "")}`;
      sent.push(`${key} ${init?.body ?? ""}`.trim());
      const body = byRequest[key];
      return Promise.resolve(
        body === undefined
          ? new Response(JSON.stringify({ detail: "Not here" }), { status: 404 })
          : new Response(body === null ? null : JSON.stringify(body), {
              status: body === null ? 204 : 200,
            }),
      );
    }),
  );
  return sent;
}

