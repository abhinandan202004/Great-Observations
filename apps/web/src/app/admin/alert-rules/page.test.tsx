import { cleanup, fireEvent, render, screen, waitFor, within } from "@testing-library/react";
import { afterEach, beforeAll, expect, it, vi } from "vitest";
import AlertRulesPage from "./page";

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
  log_levels: [],
  log_query: null,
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

it("asks the AI for a threshold, which waits for approval like any other", async () => {
  const answers: Record<string, unknown> = {
    "GET /alert-rules": [errors],
    "GET /threshold-proposals": [],
    "GET /alerting-settings": { auto_anomaly: false },
    "POST /alert-rules/r1/proposals/ai": { state: "pending" },
    "GET /alert-rules/r1/proposals/ai": { state: "ready", output: { threshold: 9.5 } },
  };
  answer(answers);
  render(<AlertRulesPage />);

  const button = await screen.findByRole("button", { name: "Suggest with AI for Checkout error rate high" });
  answers["GET /threshold-proposals"] = [proposal]; // the worker adds it
  fireEvent.click(button);

  expect(await screen.findByText(/^The AI proposed 9.5 .* waits for approval below/)).toBeDefined();
  expect(screen.getByRole("button", { name: "Approve 9.5 for Checkout error rate high" })).toBeDefined();
  expect(screen.getByText("above 15 for 60 s")).toBeDefined(); // unchanged until approved
});

it("says why when the API refuses", async () => {
  answer({ "GET /alert-rules": [errors], "GET /alerting-settings": { auto_anomaly: false } });
  render(<AlertRulesPage />);

  expect((await screen.findByRole("status")).textContent).toBe("Error: Not here");
});

const rulesPage = (extra: Record<string, unknown> = {}) =>
  answer({
    "GET /alert-rules": [errors],
    "GET /threshold-proposals": [],
    "GET /alerting-settings": { auto_anomaly: false },
    "GET /services": ["checkout", "payments"],
    ...extra,
  });

it("creates a log rule: only that kind's fields show, and the whole rule is sent", async () => {
  const created = {
    ...errors,
    id: "r9",
    name: "Payment errors",
    kind: "log",
    metric: "log lines",
    threshold: 3,
    duration_seconds: 300,
    log_levels: ["error"],
    log_query: "payment",
  };
  const sent = rulesPage({ "POST /alert-rules": created });
  sent.length = 0;
  render(<AlertRulesPage />);
  fireEvent.click(await screen.findByRole("button", { name: "New rule" }));

  const form = await screen.findByRole("form", { name: "New alert rule" });
  const ask = within(form);
  expect(ask.getByRole("combobox", { name: "Metric" })).toBeDefined(); // a threshold rule by default; the metric list makes it a combobox
  fireEvent.click(ask.getByRole("radio", { name: "Log lines" }));
  expect(ask.queryByRole("combobox", { name: "Metric" })).toBeNull();
  expect(ask.queryByRole("radio", { name: "Above" })).toBeNull();
  expect((ask.getByRole("checkbox", { name: "error" }) as HTMLInputElement).checked).toBe(true);

  fireEvent.change(ask.getByRole("textbox", { name: "Name" }), {
    target: { value: "Payment errors" },
  });
  fireEvent.change(ask.getByRole("combobox", { name: "Service" }), {
    target: { value: "checkout" },
  });
  fireEvent.change(ask.getByRole("textbox", { name: /Text to match/ }), {
    target: { value: "payment" },
  });
  fireEvent.change(ask.getByRole("spinbutton", { name: "Lines allowed in the window" }), {
    target: { value: "3" },
  });
  fireEvent.submit(form);

  expect(await screen.findByText("Created Payment errors.")).toBeDefined();
  const post = sent.find((line) => line.startsWith("POST /alert-rules "))!;
  expect(JSON.parse(post.slice("POST /alert-rules ".length))).toEqual({
    name: "Payment errors",
    service: "checkout",
    metric: "log lines",
    kind: "log",
    comparator: "either",
    threshold: 3,
    duration_seconds: 300,
    severity: "P3",
    enabled: true,
    log_levels: ["error"],
    log_query: "payment",
  });
  await waitFor(() => expect(screen.queryByRole("form", { name: "New alert rule" })).toBeNull());
});

it("edits a rule in place, and shows the API's refusal inside the dialog", async () => {
  const sent = rulesPage();
  render(<AlertRulesPage />);
  fireEvent.click(await screen.findByRole("button", { name: "Edit Checkout error rate high" }));

  const form = await screen.findByRole("form", { name: "Edit Checkout error rate high" });
  const ask = within(form);
  expect((ask.getByRole("spinbutton", { name: "Threshold" }) as HTMLInputElement).value).toBe("15");
  expect((ask.getByRole("radio", { name: "P2" }) as HTMLInputElement).checked).toBe(true);
  fireEvent.change(ask.getByRole("spinbutton", { name: "Threshold" }), {
    target: { value: "20" },
  });
  fireEvent.submit(form);

  // The stub answers 404 for the PUT: the error stays with the form, which stays open.
  expect(await ask.findByText("Error: Not here")).toBeDefined();
  const put = sent.find((line) => line.startsWith("PUT /alert-rules/r1 "))!;
  expect(JSON.parse(put.slice("PUT /alert-rules/r1 ".length))).toMatchObject({
    threshold: 20,
    duration_seconds: 60,
    comparator: "above",
  });
});

it("deletes a rule only after the confirmation says so", async () => {
  const sent = rulesPage({ "DELETE /alert-rules/r1": {} });
  render(<AlertRulesPage />);
  fireEvent.click(await screen.findByRole("button", { name: "Delete Checkout error rate high" }));
  const dialog = screen.getByRole("heading", { name: "Delete Checkout error rate high?" })
    .parentElement as HTMLDialogElement;

  dialog.close("cancel");
  expect(sent.some((line) => line.startsWith("DELETE"))).toBe(false);

  dialog.showModal();
  dialog.close("delete");
  expect(await screen.findByText("Deleted Checkout error rate high.")).toBeDefined();
  expect(sent).toContain("DELETE /alert-rules/r1");
});

it("words absence and log rules by what they wait for", async () => {
  rulesPage({
    "GET /alert-rules": [
      { ...errors, id: "a", kind: "absence", comparator: "either", threshold: null, duration_seconds: 300 },
      {
        ...errors,
        id: "l",
        kind: "log",
        threshold: 0,
        duration_seconds: 120,
        log_levels: ["error", "warning"],
        log_query: "timeout",
      },
    ],
  });
  render(<AlertRulesPage />);
  expect(await screen.findByText("no data for 5 min")).toBeDefined();
  expect(screen.getByText("more than 0 error or warning lines matching “timeout” in 2 min")).toBeDefined();
});
