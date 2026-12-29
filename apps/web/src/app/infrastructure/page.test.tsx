import {
  cleanup,
  fireEvent,
  render,
  screen,
  within,
} from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import InfrastructurePage from "./page";

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

const host = (name: string, status: string, cpu?: number) => ({
  name,
  status,
  reasons: status === "down" ? ["No data for 90 s"] : [],
  last_seen: "2026-12-01T10:00:00Z",
  attrs: { "os.type": "linux" },
  latest: cpu === undefined ? {} : { cpu_percent: cpu, memory_percent: 40 },
  sparklines: {},
});

describe("InfrastructurePage", () => {
  it("shows each server's health in words, worst first, and sorts by a column", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn(async (url: string) =>
        Response.json(url.endsWith("/service-flags") ? [] : [
          host("web-1", "ok", 20),
          host("db-1", "down"),
          host("web-2", "critical", 97),
        ]),
      ),
    );

    render(<InfrastructurePage />);
    const table = await screen.findByRole("table", {
      name: /All servers: 3 of 3 shown/,
    });

    const rows = () => within(table).getAllByRole("row").slice(1);
    expect(
      rows().map((r) => within(r).getAllByRole("cell")[0].textContent),
    ).toEqual(["Down", "Critical", "Healthy"]);
    expect(
      screen.getAllByRole("link", { name: "db-1" })[0].closest("article")
        ?.textContent,
    ).toContain("No data for 90 s");

    const cpu = screen.getByRole("button", { name: "CPU" });
    fireEvent.click(cpu);
    expect(cpu.closest("th")?.getAttribute("aria-sort")).toBe("ascending");
    expect(
      screen
        .getByRole("columnheader", { name: "Health" })
        .hasAttribute("aria-sort"),
    ).toBe(false);
    expect(
      rows().map((r) => within(r).getByRole("rowheader").textContent),
    ).toEqual(["web-1", "web-2", "db-1"]);
    expect(screen.getByRole("status").textContent).toBe(
      "Sorted by CPU, ascending, 3 rows",
    );
  });

  it("filters by health and by text", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn(async (url: string) =>
        Response.json(url.endsWith("/service-flags") ? [] : [host("web-1", "ok", 20), host("db-1", "down")]),
      ),
    );

    render(<InfrastructurePage />);
    await screen.findByRole("table", { name: /2 of 2 shown/ });

    fireEvent.change(screen.getByRole("combobox", { name: "Health" }), {
      target: { value: "down" },
    });
    expect(screen.getByRole("table", { name: /1 of 2 shown/ })).toBeDefined();
    fireEvent.change(screen.getByRole("combobox", { name: "Health" }), {
      target: { value: "" },
    });
    fireEvent.change(screen.getByLabelText("Find a server"), {
      target: { value: "WEB" },
    });
    expect(screen.getAllByRole("link", { name: "web-1" })).toHaveLength(2);
    expect(screen.queryByRole("link", { name: "db-1" })).toBeNull();
  });
});
