import { cleanup, render, screen, waitFor } from "@testing-library/react";
import { afterEach, expect, it, vi } from "vitest";
import { reason, type ServiceFlag, ServiceFlags } from "./service-flags";

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

const now = Date.parse("2026-12-24T12:00:00Z");
const flag = (service: string, of: ServiceFlag["reason"], last_seen: string | null) => ({
  service,
  team: "Payments Platform",
  reason: of,
  last_seen,
  flagged_at: "2026-12-24T12:00:00Z",
});
const stub = (flags: unknown[]) => {
  const fetch = vi.fn(async () => Response.json(flags));
  vi.stubGlobal("fetch", fetch);
  return fetch;
};

it("says how long ago, or that there never was one", () => {
  expect(reason(flag("a", "change", "2026-11-13T12:00:00Z"), now)).toBe("no change event for 41 days");
  expect(reason(flag("a", "telemetry", "2026-12-24T10:59:00Z"), now)).toBe("no telemetry for 1 hour");
  expect(reason(flag("a", "runbook", null), now)).toBe("no approved runbook on record");
});

it("counts quiet services once each, with their team and every reason", async () => {
  stub([flag("checkout", "change", null), flag("checkout", "runbook", null), flag("search", "runbook", null)]);
  render(<ServiceFlags />);

  expect(await screen.findByText("2 services have gone quiet")).toBeDefined();
  expect(screen.getByText("checkout").closest("li")?.textContent).toBe(
    "checkout (Payments Platform): no change event on record; no approved runbook on record",
  );
});

it("shows one service's own flags, and nothing when it has none", async () => {
  const fetch = stub([flag("checkout", "change", null)]);
  const { rerender, container } = render(<ServiceFlags service="checkout" />);
  expect((await screen.findByRole("listitem")).textContent).toBe("no change event on record");

  rerender(<ServiceFlags service="search" />);
  await waitFor(() => expect(fetch).toHaveBeenCalled());
  expect(container.innerHTML).toBe("");
});
