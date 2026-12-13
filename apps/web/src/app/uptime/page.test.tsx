import { cleanup, fireEvent, render, screen, waitFor, within } from "@testing-library/react";
import { afterEach, beforeAll, expect, it, vi } from "vitest";
import UptimePage from "./page";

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

const up = {
  id: "u1",
  name: "api health",
  service: "demo-host",
  url: "http://api:8000/health",
  expected_status: "2xx",
  body_contains: null,
  interval_seconds: 60,
  timeout_seconds: 10,
  enabled: true,
  last_checked_at: "2026-12-12T09:00:00Z",
  last_up: true,
  last_status: 200,
  last_ms: 7,
  last_error: null,
  uptime_24h: 99.931,
  uptime_7d: null,
};
const down = {
  ...up,
  id: "u2",
  name: "shop",
  url: "https://shop.example.com/",
  last_up: false,
  last_status: 503,
  last_error: "HTTP 503, expected 2xx",
};
const fresh = { ...up, id: "u3", name: "new one", last_checked_at: null, last_up: null };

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

it("says in words whether each check is up, with its uptime and a link to its response time", async () => {
  answer({ "GET /uptime-checks": [up, down, fresh], "GET /services": ["demo-host"] });
  render(<UptimePage />);

  const healthy = await screen.findByRole("row", { name: /api health/ });
  expect(within(healthy).getByText("Up, 200 in 7 ms")).toBeDefined();
  expect(within(healthy).getByText("99.931%")).toBeDefined();
  expect(within(healthy).getByText("No data yet")).toBeDefined();
  const link = within(healthy).getByRole("link", { name: "Response time of api health" });
  const query = JSON.parse(new URL(link.getAttribute("href")!, "http://web").searchParams.get("q")!);
  expect(query).toEqual({ s: "demo-host", m: "uptime_response_ms", f: "check.name=api health" });

  const failing = screen.getByRole("row", { name: /shop/ });
  expect(within(failing).getByText("Down: HTTP 503, expected 2xx")).toBeDefined();
  expect(screen.getByText("Not checked yet")).toBeDefined();
});

it("creates a check from the dialog, sending the whole check", async () => {
  const sent = answer({
    "GET /uptime-checks": [],
    "GET /services": ["checkout", "demo-host"],
    "POST /uptime-checks": { ...up, name: "shop" },
  });
  render(<UptimePage />);
  expect(await screen.findByText("No uptime checks yet.")).toBeDefined();
  fireEvent.click(screen.getByRole("button", { name: "New check" }));

  const form = await screen.findByRole("form", { name: "New uptime check" });
  const ask = within(form);
  await ask.findByRole("option", { name: "checkout" });
  fireEvent.change(ask.getByRole("textbox", { name: "Name" }), { target: { value: " shop " } });
  fireEvent.change(ask.getByRole("combobox", { name: "Service" }), {
    target: { value: "checkout" },
  });
  fireEvent.change(ask.getByRole("textbox", { name: "URL" }), {
    target: { value: "https://shop.example.com/" },
  });
  fireEvent.change(ask.getByRole("textbox", { name: "Expected status" }), {
    target: { value: "3XX" },
  });
  fireEvent.click(ask.getByRole("radio", { name: "5 min" }));
  fireEvent.submit(form);

  expect(await screen.findByText(/Created shop; its first probe runs/)).toBeDefined();
  const post = sent.find((line) => line.startsWith("POST /uptime-checks "))!;
  expect(JSON.parse(post.slice("POST /uptime-checks ".length))).toEqual({
    name: "shop",
    service: "checkout",
    url: "https://shop.example.com/",
    expected_status: "3xx",
    body_contains: null,
    interval_seconds: 300,
    timeout_seconds: 10,
    enabled: true,
  });
  await waitFor(() => expect(screen.queryByRole("form", { name: "New uptime check" })).toBeNull());
});

it("deletes a check only once confirmed, and shows the API's refusal", async () => {
  const sent = answer({ "GET /uptime-checks": [up], "GET /services": [] });
  render(<UptimePage />);
  fireEvent.click(await screen.findByRole("button", { name: "Delete api health" }));
  const dialog = screen.getByRole("heading", { name: "Delete api health?" })
    .parentElement as HTMLDialogElement;

  dialog.close("cancel");
  expect(sent.some((line) => line.startsWith("DELETE"))).toBe(false);

  dialog.showModal();
  dialog.close("delete"); // the stub answers 404, as the API does for a refusal
  expect(await screen.findByText("Error: Not here")).toBeDefined();
  expect(sent).toContain("DELETE /uptime-checks/u1");
});
