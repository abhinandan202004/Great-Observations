import { cleanup, fireEvent, render, screen, waitFor, within } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";

const replace = vi.fn();
let search = "";
vi.mock("next/navigation", () => ({
  useSearchParams: () => new URLSearchParams(search),
  useRouter: () => ({ replace, push: vi.fn() }),
  usePathname: () => "/logs",
}));
vi.mock("@/app/chart", () => ({
  SeriesChart: (props: { label: string }) => <p>{props.label}</p>,
}));

import { LogsExplorer } from "./explorer";

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
  replace.mockClear();
});

const line = (id: string, time: string, extra = {}) => ({
  id,
  time,
  service: "checkout",
  level: "error",
  message: `checkout failed ${id}`,
  correlation_id: "abc123",
  attrs: { "host.name": "web-1" },
  trace_id: "4bf92f3577b34da6a3ce929d0e0e4736",
  span_id: "00f067aa0ba902b7",
  ...extra,
});
const facets = {
  sampled: 2,
  service: [{ value: "checkout", count: 2 }],
  level: [{ value: "error", count: 2 }],
  attrs: { "host.name": [{ value: "web-1", count: 2 }] },
};

/** Answers the page's requests; `/logs` answers come from `pages` in turn. */
function stubApi(pages: unknown[][]) {
  const sent: URL[] = [];
  vi.stubGlobal(
    "fetch",
    vi.fn(async (url: string) => {
      const asked = new URL(url.replace("/api", ""), "http://web");
      sent.push(asked);
      if (asked.pathname === "/logs/histogram") return Response.json([]);
      if (asked.pathname === "/logs/facets") return Response.json(facets);
      return Response.json(pages.shift() ?? []);
    }),
  );
  return sent;
}
/** The one-line message cells, top to bottom. */
const messages = () =>
  [...document.querySelectorAll("td.log-message")].map((cell) => cell.textContent);
const lastUrl = () => new URLSearchParams(String(replace.mock.lastCall?.[0]).split("?")[1]);

describe("LogsExplorer", () => {
  it("searches with the URL's filters, and opens a line to its attributes and trace", async () => {
    search = "service=checkout&level=error&match=host.name=web-1&q=failed";
    const sent = stubApi([[line("a", "2026-12-11T12:00:00Z")]]);
    render(<LogsExplorer />);

    const time = await screen.findByRole("button", { expanded: false });
    const asked = sent.find((u) => u.pathname === "/logs")!.searchParams;
    expect(asked.get("service")).toBe("checkout");
    expect(asked.get("level")).toBe("error");
    expect(asked.get("match")).toBe("host.name=web-1");
    expect(asked.get("q")).toBe("failed");
    expect(asked.get("since")).toMatch(/Z$/);
    expect(asked.get("until")).toMatch(/Z$/);
    expect(sent.find((u) => u.pathname === "/logs/facets")!.searchParams.get("q")).toBe("failed");

    fireEvent.click(time);
    expect(time.getAttribute("aria-expanded")).toBe("true");
    const detail = document.getElementById(time.getAttribute("aria-controls")!)!;
    expect(detail.hidden).toBe(false);
    expect(within(detail).getByText("host.name")).toBeDefined();
    expect(within(detail).getByText("web-1")).toBeDefined();
    fireEvent.click(within(detail).getByRole("button", { name: "Show this trace’s logs" }));
    expect(lastUrl().get("q")).toBe("4bf92f3577b34da6a3ce929d0e0e4736");
  });

  it("filters on a facet value, and removes a filter in use", async () => {
    search = "service=checkout";
    stubApi([[line("a", "2026-12-11T12:00:00Z")]]);
    render(<LogsExplorer />);

    const facet = await screen.findByRole("button", { name: /^web-1/ });
    expect(facet.getAttribute("aria-pressed")).toBe("false");
    fireEvent.click(facet);
    expect(lastUrl().getAll("match")).toEqual(["host.name=web-1"]);

    fireEvent.click(screen.getByRole("button", { name: "Remove Service: checkout" }));
    expect(lastUrl().has("service")).toBe(false);
  });

  it("loads the older page from the last line shown", async () => {
    search = "";
    const page = Array.from({ length: 200 }, (_, i) =>
      line(`l${i}`, new Date(Date.UTC(2026, 11, 11, 12, 0, 200 - i)).toISOString()),
    );
    const sent = stubApi([page, [line("older", "2026-12-11T11:00:00Z")]]);
    render(<LogsExplorer />);

    // Two hundred rows render slowly beside the rest of the suite.
    fireEvent.click(await screen.findByRole("button", { name: "Load older" }, { timeout: 5000 }));
    await waitFor(() => expect(messages()).toContain("checkout failed older"), { timeout: 5000 });
    const asked = sent.filter((u) => u.pathname === "/logs").at(-1)!.searchParams;
    expect(asked.get("before")).toBe(`${page[199].time},l199`);
    expect(screen.queryByRole("button", { name: "Load older" })).toBeNull();
  }, 15_000);

  it("tails: asks for lines after the newest one and puts them on top", async () => {
    search = "tail=1";
    const sent = stubApi([[line("a", "2026-12-11T12:00:00Z")], [line("b", "2026-12-11T12:00:05Z")]]);
    render(<LogsExplorer />);
    expect(screen.getByRole("button", { name: "Pause live tail" })).toBeDefined();

    await waitFor(() => expect(messages()).toEqual(["checkout failed a"]));
    await waitFor(() => expect(messages()).toHaveLength(2), { timeout: 3000 });
    const tail = sent.filter((u) => u.pathname === "/logs").at(-1)!.searchParams;
    expect(tail.get("after")).toBe("2026-12-11T12:00:00Z,a");
    expect(tail.has("until")).toBe(false);
    expect(messages()).toEqual(["checkout failed b", "checkout failed a"]);
    expect(screen.getByRole("status").textContent).toContain("1 new lines");
  });
});
