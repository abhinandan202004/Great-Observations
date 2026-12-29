import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import { afterEach, beforeAll, expect, it, vi } from "vitest";
import { RunbookPanel } from "./runbook";

// jsdom has <dialog> without its modal methods.
beforeAll(() => {
  HTMLDialogElement.prototype.showModal ??= function (this: HTMLDialogElement) {
    this.open = true;
  };
});
afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

const version = {
  version: 1,
  author: "Demo Developer",
  created_at: "2026-11-24T10:00:00Z",
  timeline: "09:00 detected",
  root_cause_category: "code_or_deploy",
  root_cause: "A bad deploy",
  contributing_factors: "No canary",
  remediation: "Rolled back",
  workaround: "None",
  none_similar: "Searched 90 days",
  similar_incidents: [],
  review: null,
};

function answer(runbook: object) {
  const body = { categories: [], suggested_timeline: "10:00 UTC  Raised by Support", may_close: false, pending_version: null, versions: [], ...runbook };
  vi.stubGlobal(
    "fetch",
    vi.fn((url: string) =>
      Promise.resolve(new Response(JSON.stringify(url.endsWith("/runbook") ? body : []))),
    ),
  );
}

it("offers the form at Resolved, starting from the suggested timeline", async () => {
  answer({});
  render(<RunbookPanel incidentId="abc" status="resolved" version={0} />);

  const timeline = (await screen.findByLabelText(/^Timeline/)) as HTMLTextAreaElement;
  expect(timeline.value).toBe("10:00 UTC  Raised by Support");
  expect(screen.getByRole("button", { name: "Submit for review" })).toBeDefined();
});

it("puts the closest matches first among the similar-incident picks, with their score", async () => {
  const body = { categories: [], suggested_timeline: "", may_close: false, pending_version: null, versions: [] };
  const other = { id: "o1", number: 3, title: "Slow search", service: "search" };
  const close = { id: "p1", number: 12, title: "Payment provider timeouts", status: "closed", score: 0.91, category: "configuration" };
  const reply = (url: string) =>
    url.endsWith("/runbook") ? body
      : url.endsWith("/similar") ? { ready: true, incidents: [close] }
        : [other, { ...other, id: "p1", number: 12, title: "Payment provider timeouts" }];
  vi.stubGlobal("fetch", vi.fn((url: string) => Promise.resolve(new Response(JSON.stringify(reply(url))))));
  render(<RunbookPanel incidentId="abc" status="resolved" version={0} />);

  const pick = await screen.findByRole("checkbox", { name: "#12 Payment provider timeouts" });
  expect(pick.getAttribute("aria-describedby")).toBeTruthy();
  expect(document.getElementById(pick.getAttribute("aria-describedby")!)?.textContent).toBe(
    "91% match, root cause: Configuration",
  );
  const boxes = screen.getAllByRole("checkbox");
  expect(boxes.map((b) => (b as HTMLInputElement).value)).toEqual(["p1", "o1"]); // no duplicate
});

it("offers review, not the form, while a version waits", async () => {
  answer({ pending_version: 1, versions: [version] });
  render(<RunbookPanel incidentId="abc" status="resolved" version={0} />);

  expect(await screen.findByRole("button", { name: "Approve version 1" })).toBeDefined();
  expect(screen.queryByRole("button", { name: "Submit for review" })).toBeNull();
  expect(screen.getByText("Waiting for review")).toBeDefined();
});

it("says the caller may close once approved", async () => {
  const approved = { ...version, review: { decision: "approved", reviewer: "Demo Incident Commander", reviewed_at: "2026-11-24T10:05:00Z", comment: "" } };
  answer({ may_close: true, versions: [approved] });
  render(<RunbookPanel incidentId="abc" status="resolved" version={0} />);

  expect(await screen.findByText(/the caller can now close the incident/)).toBeDefined();
  expect(screen.queryByRole("button", { name: /Approve|Submit/ })).toBeNull();
});

it.each([
  ["keep", "My own finding"],
  ["replace", "A bad deploy"],
])("fills the form from an AI draft, and on %s treats written text as chosen", async (choice, cause) => {
  const runbook = { categories: [], suggested_timeline: "10:00 raised", may_close: false, pending_version: null, versions: [] };
  const output = { timeline: "10:00 raised, 10:20 fixed", root_cause_category: "code_or_deploy", root_cause: "A bad deploy", contributing_factors: "", remediation: "Rolled back", workaround: "" };
  const draft = { state: "ready", id: "d1", provider: "rules", model: null, output, error: null };
  const sent: string[] = [];
  vi.stubGlobal("fetch", vi.fn((url: string, init?: RequestInit) => {
    if (init?.method === "POST") sent.push(url);
    const body = url.endsWith("/drafts/runbook") ? draft : url.endsWith("/runbook") ? runbook : [];
    return Promise.resolve(new Response(JSON.stringify(body)));
  }));
  render(<RunbookPanel incidentId="abc" status="resolved" version={0} />);
  const value = (label: RegExp) => (screen.getByLabelText(label) as HTMLTextAreaElement).value;

  fireEvent.change(await screen.findByLabelText(/^Root cause \*/), { target: { value: "My own finding" } });
  fireEvent.click(screen.getByRole("button", { name: "Draft with AI" }));
  expect(await screen.findByText(/^AI-generated by the offline rule-based provider/)).toBeDefined();
  const dialog = document.querySelector("dialog")!;
  expect(dialog.open).toBe(true);
  dialog.returnValue = choice;
  dialog.open = false;
  fireEvent(dialog, new Event("close"));

  expect(value(/^Root cause \*/)).toBe(cause);
  expect(value(/^Root cause category/)).toBe("code_or_deploy");
  expect(value(/^Timeline/)).toBe("10:00 raised, 10:20 fixed"); // the suggestion was not their words
  expect(value(/^Remediation/)).toBe("Rolled back");
  expect(sent).toEqual(["/api/incidents/abc/drafts/runbook"]); // drafted, never submitted
});
