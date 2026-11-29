import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import { afterEach, expect, it, vi } from "vitest";
import AlertRulesPage from "./page";

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

const errors = {
  id: "r1",
  name: "Checkout error rate high",
  service: "checkout",
  metric: "error_rate_percent",
  kind: "threshold",
  comparator: "above",
  threshold: 15,
  duration_seconds: 60,
  severity: "P2",
  enabled: true,
  auto: false,
};
const auto = {
  ...errors,
  id: "r2",
  name: "Auto anomaly: checkout request_rate_per_s",
  metric: "request_rate_per_s",
  kind: "anomaly",
  comparator: "either",
  threshold: null,
  duration_seconds: 0,
  severity: "P4",
  auto: true,
};
const proposal = {
  id: "p1",
  rule_id: "r1",
  rule: errors.name,
  current: 15,
  threshold: 9.5,
  basis: "median 2 above by 6 robust standard deviations of 1.25, from 400 samples",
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

it("shows threshold and anomaly rules, and switches automatic anomalies", async () => {
  const sent = answer({
    "GET /alert-rules": [errors, auto],
    "GET /threshold-proposals": [],
    "GET /alerting-settings": { auto_anomaly: false },
    "PUT /alerting-settings": { auto_anomaly: true },
  });
  render(<AlertRulesPage />);

  expect(await screen.findByText("above 15 for 60 s")).toBeDefined();
  expect(screen.getByText("outside its learned range")).toBeDefined();
  expect(screen.getByText("Auto")).toBeDefined();
  // Only threshold rules have a threshold to suggest.
  expect(screen.getAllByRole("button", { name: /Suggest a threshold/ })).toHaveLength(1);

  const toggle = screen.getByRole("checkbox", { name: /Watch every metric automatically/ });
  expect((toggle as HTMLInputElement).checked).toBe(false);
  fireEvent.click(toggle);

  expect(await screen.findByText("Every metric is now watched for anomalies.")).toBeDefined();
  expect((toggle as HTMLInputElement).checked).toBe(true);
  expect(sent).toContain('PUT /alerting-settings {"auto_anomaly":true}');
});

it("asks for a proposal, and applies it to the rule only when approved", async () => {
  const sent = answer({
    "GET /alert-rules": [errors],
    "GET /threshold-proposals": [],
    "GET /alerting-settings": { auto_anomaly: false },
    "POST /alert-rules/r1/proposals": proposal,
    "POST /threshold-proposals/p1/approve": { id: "p1" },
  });
  render(<AlertRulesPage />);

  fireEvent.click(
    await screen.findByRole("button", { name: "Suggest a threshold for Checkout error rate high" }),
  );
  expect(await screen.findByText(/It waits for approval below/)).toBeDefined();
  expect(screen.getByText("above 15 for 60 s")).toBeDefined(); // unchanged until approved

  fireEvent.click(screen.getByRole("button", { name: "Approve 9.5 for Checkout error rate high" }));

  expect(await screen.findByText("Checkout error rate high now fires at 9.5.")).toBeDefined();
  expect(screen.getByText("above 9.5 for 60 s")).toBeDefined();
  expect(screen.getByText("No threshold proposals are waiting.")).toBeDefined();
  expect(sent).toContain("POST /threshold-proposals/p1/approve {}");
});

it("says why when the API refuses", async () => {
  answer({ "GET /alert-rules": [errors], "GET /alerting-settings": { auto_anomaly: false } });
  render(<AlertRulesPage />);

  expect((await screen.findByRole("status")).textContent).toBe("Error: Not here");
});
