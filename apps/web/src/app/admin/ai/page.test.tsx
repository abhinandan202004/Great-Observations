import { cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, expect, it, vi } from "vitest";
import AiSettingsPage from "./page";

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

const settings = {
  mode: "shadow",
  target_top3: 0.7,
  target_scored: 20,
  live_allowed: false,
  providers: [
    { provider: "rules", model: null, predictions: 31, failed: 0, scored: 20, top1: 11, top3: 15 },
    { provider: "claude", model: "claude-opus-5-5", predictions: 4, failed: 1, scored: 0, top1: 0, top3: 0 },
  ],
};

/** GET answers `settings`; PUT answers `put`, or refuses with `refuse` as the API would. */
function answer(put: object | null, refuse?: string) {
  vi.stubGlobal(
    "fetch",
    vi.fn((_url: string, init?: RequestInit) =>
      Promise.resolve(
        init?.method !== "PUT"
          ? new Response(JSON.stringify(settings))
          : refuse
            ? new Response(JSON.stringify({ detail: refuse }), { status: 409 })
            : new Response(JSON.stringify(put)),
      ),
    ),
  );
}

it("shows each provider's accuracy, the gate and how far the current one has got", async () => {
  answer(null);
  render(<AiSettingsPage />);

  const rules = (await screen.findByRole("rowheader", { name: "rules" })).closest("tr")!;
  expect(rules.textContent).toContain("11 of 20 (55%)");
  expect(rules.textContent).toContain("15 of 20 (75%)");
  expect(screen.getByRole("rowheader", { name: "claude" }).closest("tr")!.textContent).toContain(
    "none scored yet",
  );
  expect(screen.getByText(/top three for 70% of at least 20 scored incidents\. rules so far: 15 of 20/)).toBeDefined();
  expect((screen.getByRole("checkbox") as HTMLInputElement).checked).toBe(false);
});

it("switches suggestions on for everyone", async () => {
  answer({ ...settings, mode: "live" });
  render(<AiSettingsPage />);

  fireEvent.click(await screen.findByRole("checkbox"));

  await waitFor(() => expect((screen.getByRole("checkbox") as HTMLInputElement).checked).toBe(true));
  expect(screen.getByRole("status").textContent).toBe(
    "Suggestions now show to everyone who sees incident detail.",
  );
});

it("says why live mode was refused and stays in shadow", async () => {
  answer(null, "Live mode needs 70% top-3 accuracy over 20 scored incidents; so far 0 of 0");
  render(<AiSettingsPage />);

  fireEvent.click(await screen.findByRole("checkbox"));

  await waitFor(() => expect(screen.getByRole("status").textContent).toMatch(/^Live mode needs/));
  expect((screen.getByRole("checkbox") as HTMLInputElement).checked).toBe(false);
});
