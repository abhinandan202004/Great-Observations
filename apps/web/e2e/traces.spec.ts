import { expect, test } from "@playwright/test";
import { signedIn } from "./stack";

// O5 in a browser: from the services list into checkout, out to one of its slowest traces,
// whose waterfall spans both services and shows the checkout's log line; then the service map.
test("a service leads to its slowest trace, and the map lists who calls whom", async ({
  browser,
}) => {
  const page = await signedIn(browser, "developer");
  await page.goto("/services");

  await page.getByRole("link", { name: "checkout", exact: true }).click();
  await expect(page.getByRole("heading", { level: 1, name: "checkout" })).toBeVisible();
  await expect(page.getByRole("rowheader", { name: "POST /checkout" })).toBeVisible();
  await expect(page.getByRole("img", { name: /^Heatmap of checkout/ })).toBeVisible();

  const slowest = page.locator("section", { hasText: "Slowest traces" }).getByRole("link").first();
  await slowest.click();
  await expect(page.getByRole("heading", { level: 1, name: "POST /checkout" })).toBeVisible();
  const waterfall = page.locator("table.waterfall");
  for (const name of ["POST /checkout", "SELECT cards"]) {
    await expect(waterfall.getByRole("button", { name, exact: true })).toBeVisible();
  }
  await expect(waterfall.getByRole("cell", { name: "payments" }).first()).toBeVisible();
  // The log line is sent with the spans, but a retried delivery can land it moments later.
  await expect(async () => {
    await page.reload();
    await expect(page.locator("td.log-message").first()).toContainText("checkout", { timeout: 2000 });
  }).toPass({ timeout: 30_000 });
  await page.screenshot({ path: test.info().outputPath("trace.png"), fullPage: true });

  await page.goto("/service-map");
  const calls = page.getByRole("table", { name: "Calls between services and databases" });
  await expect(calls.getByRole("row", { name: /^checkout payments/ })).toBeVisible();
  await expect(calls.getByRole("row", { name: /^payments postgresql/ })).toBeVisible();
  await page.screenshot({ path: test.info().outputPath("service-map.png"), fullPage: true });
});
