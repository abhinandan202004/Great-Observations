import { cleanup, fireEvent, render, screen, within } from "@testing-library/react";
import { afterEach, expect, it, vi } from "vitest";
import ServiceNowPage from "./page";

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

const working = {
  instance: "https://dev1.service-now.com",
  enabled: true,
  checked_at: "2026-12-29T10:00:00Z",
  last_error: null,
  synced: 3,
  waiting: 1,
  issues: [],
};
const failing = {
  incident_id: "i1",
  number: 12,
  title: "Checkout payments fail",
  status: "raised",
  record_number: null,
  record_url: null,
  sync: "failing",
  last_error: "HTTP 503: down",
  next_attempt_at: "2026-12-29T10:05:00Z",
};
const ended = {
  ...failing,
  incident_id: "i2",
  number: 13,
  status: "resolved",
  record_number: "INC0010002",
  record_url: "https://dev1.service-now.com/incident.do?sys_id=a",
  sync: "ended_there",
  last_error: null,
};

/** Answer by method and path; record each request so the test can check what was sent. */
function answer(byRequest: Record<string, unknown>) {
  const sent: string[] = [];
  vi.stubGlobal(
    "fetch",
    vi.fn((url: string, init?: RequestInit) => {
      const key = `${init?.method ?? "GET"} ${url.replace("/api", "")}`;
      sent.push(`${key} ${init?.body ?? ""}`.trim());
      return Promise.resolve(new Response(JSON.stringify(byRequest[key])));
    }),
  );
  return sent;
}

it("cannot be turned on until an instance is set up, and says how", async () => {
  answer({
    "GET /servicenow": { ...working, instance: null, enabled: false, checked_at: null },
  });
  render(<ServiceNowPage />);

  const toggle = await screen.findByRole<HTMLInputElement>("checkbox");
  expect(toggle.disabled).toBe(true);
  expect(screen.getByText(/No instance is set up/)).toBeDefined();
  expect(screen.getByText("Nothing is failing or out of step.")).toBeDefined();
});

it("turns on, naming the instance incidents are sent to", async () => {
  const sent = answer({
    "GET /servicenow": { ...working, enabled: false },
    "PUT /servicenow": working,
  });
  render(<ServiceNowPage />);

  const toggle = await screen.findByRole<HTMLInputElement>("checkbox");
  expect(screen.getByText("https://dev1.service-now.com")).toBeDefined();
  fireEvent.click(toggle);
  expect(await screen.findByText(/^On\. Incidents raised from now on/)).toBeDefined();
  expect(toggle.checked).toBe(true);
  expect(sent).toContain('PUT /servicenow {"enabled":true}');
});

it("shows what is failing with a retry, and what ServiceNow closed too early", async () => {
  const stuck = { ...working, last_error: "HTTP 503: down", issues: [ended, failing] };
  const sent = answer({ "GET /servicenow": stuck, "POST /servicenow/i1/retry": stuck });
  render(<ServiceNowPage />);

  expect(await screen.findByText("Failing, retrying: HTTP 503: down")).toBeDefined();
  const early = screen.getByRole("row", { name: /#13/ });
  expect(within(early).getByText("Closed or cancelled there, still resolved here")).toBeDefined();
  expect(within(early).getByRole("link", { name: "INC0010002" })).toBeDefined();
  expect(within(early).queryByRole("button")).toBeNull();

  fireEvent.click(screen.getByRole("button", { name: "Retry #12 now" }));
  expect(await screen.findByText("#12 is sent again on the next pass.")).toBeDefined();
  expect(sent).toContain("POST /servicenow/i1/retry {}");
});
