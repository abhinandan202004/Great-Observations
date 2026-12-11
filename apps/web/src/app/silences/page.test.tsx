import { cleanup, fireEvent, render, screen, waitFor, within } from "@testing-library/react";
import { afterEach, expect, it, vi } from "vitest";
import SilencesPage from "./page";

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

const HOUR = 3_600_000;
const at = (offset: number) => new Date(Date.now() + offset).toISOString();
const maintenance = {
  id: "s1",
  service: "checkout",
  rule_id: null,
  rule: null,
  match: { "host.name": "web-1" },
  starts_at: at(-HOUR),
  ends_at: at(HOUR / 2),
  reason: "Database upgrade",
  created_by: "Dev One",
  created_at: at(-HOUR),
  muted: 2,
};
const ended = {
  ...maintenance,
  id: "s2",
  rule_id: "r1",
  rule: "Checkout errors",
  match: {},
  ends_at: at(-HOUR / 2),
  muted: 0,
};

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
          : new Response(JSON.stringify(body)),
      );
    }),
  );
  return sent;
}

it("lists what each silence covers and how long it has left, and ends one early", async () => {
  const sent = answer({
    "GET /silences": [maintenance, ended],
    "GET /services": ["checkout"],
    "GET /alert-rules": [],
    "POST /silences/s1/expire": { ...maintenance, ends_at: at(0) },
  });
  render(<SilencesPage />);

  const active = await screen.findByRole("row", { name: /every rule, host.name=web-1/ });
  expect(within(active).getByText(/Active, \d+ min left/)).toBeDefined();
  expect(within(active).getByText("2")).toBeDefined();
  const past = screen.getByRole("row", { name: /Checkout errors/ });
  expect(within(past).getByText(/^Ended /)).toBeDefined();
  expect(within(past).queryByRole("button")).toBeNull(); // an ended silence cannot end again

  fireEvent.click(within(active).getByRole("button", { name: "End the silence on checkout now" }));
  expect(await screen.findByText("Ended the silence on checkout.")).toBeDefined();
  expect(sent).toContain("POST /silences/s1/expire {}");
});

it("silences a service for the chosen hours, on one rule and label", async () => {
  const sent = answer({
    "GET /silences": [],
    "GET /services": ["checkout", "payments"],
    "GET /alert-rules": [
      { id: "r1", name: "Checkout errors", service: "checkout" },
      { id: "r2", name: "Payments slow", service: "payments" },
    ],
    "POST /silences": maintenance,
  });
  render(<SilencesPage />);
  expect(await screen.findByText("No silences in the last 7 days.")).toBeDefined();
  await screen.findByRole("option", { name: "checkout" });

  fireEvent.change(screen.getByLabelText("Service"), { target: { value: "checkout" } });
  const rule = screen.getByLabelText("Rule");
  // Only the chosen service's rules are offered.
  expect(within(rule).queryByRole("option", { name: "Payments slow" })).toBeNull();
  fireEvent.change(rule, { target: { value: "r1" } });
  fireEvent.change(screen.getByLabelText(/Only series with these labels/), {
    target: { value: "host.name=web-1" },
  });
  fireEvent.click(screen.getByRole("radio", { name: "4 h" }));
  fireEvent.change(screen.getByLabelText("Reason"), { target: { value: " Database upgrade " } });
  const before = Date.now();
  fireEvent.click(screen.getByRole("button", { name: "Silence" }));

  expect(await screen.findByText("Silenced checkout for 4 h.")).toBeDefined();
  const post = sent.find((line) => line.startsWith("POST /silences "))!;
  const body = JSON.parse(post.slice("POST /silences ".length));
  expect(body).toMatchObject({
    service: "checkout",
    rule_id: "r1",
    match: ["host.name=web-1"],
    reason: "Database upgrade",
  });
  const hours = (Date.parse(body.ends_at) - before) / HOUR;
  expect(hours).toBeGreaterThanOrEqual(3.99);
  expect(hours).toBeLessThanOrEqual(4.01);
  await waitFor(() => expect(sent.filter((line) => line === "GET /silences")).toHaveLength(2));
});
