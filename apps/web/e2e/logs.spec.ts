import { expect, test } from "@playwright/test";
import { signedIn, sql } from "./stack";

// O4 in a browser: the demo app's lines show with their volume and facets, a facet filters,
// a line opens to its details, and live tail brings in a line written after the page loaded.
test("logs are filtered by facet, opened, and tailed", async ({ browser }) => {
  const page = await signedIn(browser, "developer");
  await page.goto("/logs?service=checkout");

  await expect(page.getByRole("heading", { level: 1, name: "Logs" })).toBeVisible();
  await expect(page.getByRole("img", { name: /^Bar chart of matching lines/ })).toBeVisible();
  const rows = page.locator("td.log-message");
  await expect(rows.first()).toBeVisible();

  const level = page.locator(".facets details", { hasText: "Level" });
  await level.getByRole("button", { name: /^info/ }).click();
  await expect(page).toHaveURL(/level=info/);
  await expect(page.locator('td[data-level="info"]').first()).toBeVisible();
  await expect(page.locator('td[data-level]:not([data-level="info"])')).toHaveCount(0);

  const open = page.locator("button.disclose").first();
  await open.click();
  await expect(open).toHaveAttribute("aria-expanded", "true");
  await expect(page.locator("tr.log-detail:not([hidden])").first()).toBeVisible();

  await page.getByRole("button", { name: "Live tail" }).click();
  await expect(page.getByRole("button", { name: "Pause live tail" })).toBeVisible();
  const message = `e2e tail ${Date.now()}`;
  sql(
    `INSERT INTO log_entries (id, time, service_id, level, message)
     SELECT gen_random_uuid(), now(), id, 'info', '${message}' FROM services WHERE name = 'checkout'`,
  );
  await expect(page.getByRole("cell", { name: message })).toBeVisible({ timeout: 10_000 });
  await page.screenshot({ path: test.info().outputPath("logs.png"), fullPage: true });
});
