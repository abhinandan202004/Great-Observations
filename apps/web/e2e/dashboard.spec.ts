import { expect, test } from "@playwright/test";
import { signedIn, sql } from "./stack";

// O3b in a browser: a prebuilt dashboard is ready within 2 s, a developer duplicates it, moves a
// panel, saves, and the new order survives a reload.
test("a dashboard is ready within 2 s, and an edited copy keeps its order", async ({ browser }) => {
  const page = await signedIn(browser, "developer");
  const copy = `Host overview copy`;
  sql(`DELETE FROM dashboards WHERE title = '${copy}'`);

  await page.goto("/dashboards");
  // The clock starts once the list is there: the budget is opening the dashboard, not the list.
  const open = page.getByRole("link", { name: "Host overview" });
  await open.waitFor();
  const started = Date.now();
  await open.click();
  await expect(page.getByRole("heading", { level: 1, name: "Host overview" })).toBeVisible();
  // Ready: every panel has drawn, with no panel still loading.
  await expect(page.getByRole("meter").first()).toBeVisible();
  await expect(page.getByRole("img", { name: /^Area chart of net_recv/ })).toBeVisible();
  await expect(page.getByText("Loading…")).toHaveCount(0);
  const ready = Date.now() - started;
  console.log(`Host overview ready in ${ready} ms`);
  expect(ready).toBeLessThan(2000);
  await page.screenshot({ path: test.info().outputPath("dashboard.png"), fullPage: true });

  await page.getByRole("button", { name: "Duplicate" }).click();
  await expect(page.getByRole("form", { name: "Edit dashboard" })).toBeVisible();
  await page.getByRole("button", { name: "Move down CPU", exact: true }).click();
  await expect(page.getByRole("status").filter({ hasText: "moved" })).toHaveText(
    "CPU moved to position 2 of 6.",
  );
  await page.getByRole("button", { name: "Save" }).click();
  await expect(page.getByText("Saved.")).toBeAttached();

  await page.reload();
  const titles = page.locator(".panel h2");
  await expect(titles.first()).toHaveText("Memory");
  await expect(titles.nth(1)).toHaveText("CPU");
  sql(`DELETE FROM dashboards WHERE title = '${copy}'`);
});
