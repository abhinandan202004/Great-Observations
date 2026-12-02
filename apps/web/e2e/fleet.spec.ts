import { expect, test } from "@playwright/test";
import { composeCommand, signedIn } from "./stack";

// O2: the server health suite in a browser. The fleet lists every agent host with its health,
// a column sorts, a server opens to its detail, and a stopped server turns down on its own.
test("the fleet shows every server's health, and a stopped server goes down", async ({ browser }) => {
  const page = await signedIn(browser, "developer");
  await page.goto("/infrastructure");
  const table = page.getByRole("table", { name: /All servers/ });
  for (const name of ["demo-host-1", "demo-host-2", "demo-host-3"]) {
    await expect(table.getByRole("rowheader", { name })).toBeVisible();
  }
  await page.screenshot({ path: test.info().outputPath("fleet.png"), fullPage: true });

  await page.getByRole("button", { name: "CPU" }).click();
  await expect(page.getByRole("columnheader", { name: "CPU" })).toHaveAttribute("aria-sort", "ascending");

  await page.getByRole("link", { name: "demo-host-1" }).first().click();
  await page.waitForURL("/infrastructure/demo-host-1");
  await expect(page.getByRole("heading", { level: 1, name: "demo-host-1" })).toBeVisible();
  await expect(page.getByText("CPU cores")).toBeVisible();
  await expect(page.getByRole("img", { name: /^CPU, latest/ })).toBeVisible();
  await page.screenshot({ path: test.info().outputPath("host.png"), fullPage: true });

  composeCommand("stop", "agent-3");
  try {
    await page.goto("/infrastructure");
    // The page refreshes every 10 s; down is declared after 60 s without data.
    await expect(page.getByRole("row", { name: /demo-host-3/ }).getByText("Down")).toBeVisible({
      timeout: 100_000,
    });
  } finally {
    composeCommand("start", "agent-3");
  }
});
