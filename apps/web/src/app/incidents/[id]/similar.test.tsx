import { cleanup, render, screen } from "@testing-library/react";
import { afterEach, expect, it, vi } from "vitest";
import { SimilarIncidents } from "./similar";

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

function answer(body: object) {
  vi.stubGlobal("fetch", vi.fn(() => Promise.resolve(new Response(JSON.stringify(body)))));
}

const past = {
  id: "p1",
  number: 12,
  title: "Payment provider timeouts",
  status: "closed",
  score: 0.914,
  category: "dependency_or_third_party",
};

it("lists matches closest first, the score and root cause in words", async () => {
  answer({ ready: true, incidents: [past, { ...past, id: "p2", number: 9, score: 0.7, category: null }] });
  render(<SimilarIncidents incidentId="abc" version={0} />);

  const link = await screen.findByRole("link", { name: "#12 Payment provider timeouts" });
  expect(link.getAttribute("href")).toBe("/incidents/p1");
  const items = screen.getAllByRole("listitem");
  expect(items[0].textContent).toContain("91% match, root cause: Dependency or third party, closed");
  expect(items[1].textContent).toContain("70% match, closed");
});

it("says it is still looking while the incident is not embedded yet", async () => {
  answer({ ready: false, incidents: [] });
  render(<SimilarIncidents incidentId="abc" version={0} />);

  expect(await screen.findByText("Finding similar incidents…")).toBeDefined();
  expect(screen.queryByRole("list")).toBeNull();
});

it("says so when nothing is similar", async () => {
  answer({ ready: true, incidents: [] });
  render(<SimilarIncidents incidentId="abc" version={0} />);

  expect(await screen.findByText("No similar past incidents yet.")).toBeDefined();
});
