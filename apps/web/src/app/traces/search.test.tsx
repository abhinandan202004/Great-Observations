import { cleanup, fireEvent, render, screen, waitFor, within } from "@testing-library/react";
import { afterEach, expect, it, vi } from "vitest";

const replace = vi.fn();
let search = "";
vi.mock("next/navigation", () => ({
  useSearchParams: () => new URLSearchParams(search),
  useRouter: () => ({ replace, push: vi.fn() }),
  usePathname: () => "/traces",
}));

import { TraceSearch } from "./search";

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
  replace.mockClear();
});

const summary = (id: string, duration: number, errors: boolean) => ({
  trace_id: id.padEnd(32, "0"),
  start: "2026-12-11T12:00:00Z",
  duration_ms: duration,
  spans: 4,
  errors,
  service: "checkout",
  operation: `POST /checkout ${id}`,
  services: ["checkout", "payments"],
});

it("searches with the URL's filters, links each trace, and sorts by duration", async () => {
  search = "service=checkout&min_ms=500&errors=1";
  const sent: URL[] = [];
  vi.stubGlobal(
    "fetch",
    vi.fn(async (url: string) => {
      const asked = new URL(url.replace("/api", ""), "http://web");
      sent.push(asked);
      if (asked.pathname === "/services") return Response.json(["checkout"]);
      return Response.json([summary("a", 900, true), summary("b", 1200.4, false)]);
    }),
  );
  render(<TraceSearch />);

  const link = await screen.findByRole("link", { name: "POST /checkout a" });
  expect(link.getAttribute("href")).toBe(`/traces/${"a".padEnd(32, "0")}`);
  const asked = sent.find((u) => u.pathname === "/traces")!.searchParams;
  expect([asked.get("service"), asked.get("min_ms"), asked.get("errors")]).toEqual([
    "checkout",
    "500",
    "true",
  ]);
  expect(asked.get("since")).toMatch(/Z$/);
  expect(screen.getAllByText("checkout (+1)")).toHaveLength(2);

  fireEvent.click(screen.getByRole("button", { name: "Duration" }));
  const first = () => within(screen.getAllByRole("row")[1]).getByRole("rowheader").textContent;
  expect(first()).toBe("POST /checkout a");
  fireEvent.click(screen.getByRole("button", { name: "Duration" }));
  expect(first()).toBe("POST /checkout b");
  expect(screen.getByRole("status").textContent).toBe("Sorted by Duration, descending.");
  expect(within(screen.getAllByRole("row")[1]).getByText("1,200 ms")).toBeDefined();
  expect(within(screen.getAllByRole("row")[2]).getByText("Error")).toBeDefined();

  fireEvent.change(screen.getByLabelText("Operation"), { target: { value: "POST /pay" } });
  fireEvent.click(screen.getByRole("button", { name: "Search" }));
  await waitFor(() => expect(replace).toHaveBeenCalled());
  const next = new URLSearchParams(String(replace.mock.lastCall?.[0]).split("?")[1]);
  expect(next.get("operation")).toBe("POST /pay");
  expect(next.get("service")).toBe("checkout");
});
