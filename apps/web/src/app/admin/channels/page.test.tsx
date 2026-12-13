import { cleanup, fireEvent, render, screen, waitFor, within } from "@testing-library/react";
import { afterEach, expect, it, vi } from "vitest";
import ChannelsPage from "./page";

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

const prod = { id: "t1", name: "Prod" };
const payments = { id: "t2", name: "Payments" };
const slack = {
  id: "c1",
  team_id: "t1",
  team: "Prod",
  name: "#prod-alerts",
  kind: "slack",
  url: "https://hooks.slack.com/…WXYZ",
  enabled: true,
  min_severity: "P2",
  last_sent_at: null,
  last_error: "HTTP Error 404: Not Found",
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

it("lists channels masked, with their delivery, and names the teams nobody pages", async () => {
  const sent = answer({
    "GET /notification-channels": [slack],
    "GET /teams": [prod, payments],
    "POST /notification-channels/c1/test": slack,
  });
  render(<ChannelsPage />);

  const row = await screen.findByRole("row", { name: /#prod-alerts/ });
  expect(within(row).getByText("https://hooks.slack.com/…WXYZ")).toBeDefined();
  expect(within(row).getByText(/Failing, retrying: HTTP Error 404/)).toBeDefined();
  expect(await screen.findByText("Not paged: Payments.")).toBeDefined();

  fireEvent.click(screen.getByRole("button", { name: "Send a test to #prod-alerts" }));
  expect(await screen.findByText(/Test queued for #prod-alerts/)).toBeDefined();
  expect(sent).toContain("POST /notification-channels/c1/test {}");
});

it("adds a channel for the chosen team, and shows the API's refusal", async () => {
  const sent = answer({
    "GET /notification-channels": [],
    "GET /teams": [prod],
  });
  render(<ChannelsPage />);
  expect(await screen.findByText("No channels yet. Add one below.")).toBeDefined();
  await screen.findByRole("option", { name: "Prod" });

  fireEvent.change(screen.getByLabelText("Team"), { target: { value: "t1" } });
  fireEvent.change(screen.getByLabelText("Name"), { target: { value: "Prod on-call" } });
  fireEvent.change(screen.getByLabelText("Service"), { target: { value: "teams" } });
  expect(screen.getByText(/From a Teams workflow/)).toBeDefined();
  fireEvent.change(screen.getByLabelText("Webhook URL"), {
    target: { value: "https://example.com/hook" },
  });
  fireEvent.click(screen.getByRole("button", { name: "Add channel" }));

  await waitFor(() =>
    expect(sent).toContain(
      'POST /notification-channels {"team_id":"t1","name":"Prod on-call","kind":"teams","min_severity":"P2","url":"https://example.com/hook"}',
    ),
  );
  // The stub answers 404 with a detail, as the API does for a refusal.
  expect(await screen.findByText("Error: Not here")).toBeDefined();
});

it("changes what a channel pages for, from its row", async () => {
  const sent = answer({
    "GET /notification-channels": [slack],
    "GET /teams": [prod],
    "PATCH /notification-channels/c1": { ...slack, min_severity: "P1" },
  });
  render(<ChannelsPage />);
  const pagesFor = await screen.findByLabelText("Pages for, on #prod-alerts");
  expect((pagesFor as HTMLSelectElement).value).toBe("P2");

  fireEvent.change(pagesFor, { target: { value: "P1" } });
  expect(await screen.findByText("#prod-alerts now pages for P1 only.")).toBeDefined();
  expect(sent).toContain('PATCH /notification-channels/c1 {"min_severity":"P1"}');
});

it("shows a new webhook's signing secret once, until it is put away", async () => {
  const hook = {
    ...slack,
    id: "c2",
    name: "PagerDuty",
    kind: "webhook",
    url: "https://events.pagerduty.com/…ueue",
  };
  answer({
    "GET /notification-channels": [],
    "GET /teams": [prod],
    "POST /notification-channels": { ...hook, secret: "s3cret-value" },
  });
  const writeText = vi.fn(() => Promise.resolve());
  Object.defineProperty(navigator, "clipboard", { value: { writeText }, configurable: true });
  render(<ChannelsPage />);
  await screen.findByRole("option", { name: "Prod" });

  fireEvent.change(screen.getByLabelText("Team"), { target: { value: "t1" } });
  fireEvent.change(screen.getByLabelText("Name"), { target: { value: "PagerDuty" } });
  fireEvent.change(screen.getByLabelText("Service"), { target: { value: "webhook" } });
  expect(screen.getByText(/Any public https URL/)).toBeDefined();
  fireEvent.change(screen.getByLabelText("Webhook URL"), {
    target: { value: "https://events.pagerduty.com/v2/enqueue" },
  });
  fireEvent.click(screen.getByRole("button", { name: "Add channel" }));

  expect(
    await screen.findByRole("heading", { name: "Signing secret for PagerDuty" }),
  ).toBeDefined();
  expect(screen.getByText("s3cret-value")).toBeDefined();
  fireEvent.click(screen.getByRole("button", { name: "Copy secret" }));
  expect(await screen.findByText("Copied")).toBeDefined();
  expect(writeText).toHaveBeenCalledWith("s3cret-value");

  fireEvent.click(screen.getByRole("button", { name: "I have saved it" }));
  expect(screen.queryByText("s3cret-value")).toBeNull();
});
