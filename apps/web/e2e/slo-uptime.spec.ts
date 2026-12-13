import { expect, test } from "@playwright/test";
import { signedIn } from "./stack";

// O7 in a browser: an Admin adds an uptime check in the dialog, sees its first probe come back
// up, and deletes it after confirming.
test("an Admin adds an uptime check, sees it up, and deletes it", async ({ browser }) => {
  const name = `e2e check ${Date.now()}`;
  const admin = await signedIn(browser, "admin");
  await admin.goto("/uptime");

  await admin.getByRole("button", { name: "New check" }).click();
  const form = admin.getByRole("form", { name: "New uptime check" });
  await form.getByRole("textbox", { name: "Name" }).fill(name);
  await form.getByRole("combobox", { name: "Service" }).selectOption("demo-host");
  await form.getByRole("textbox", { name: "URL" }).fill("http://api:8000/health");
  await form.getByRole("radio", { name: "30 s" }).check();
  await form.getByRole("button", { name: "Create check" }).click();
  await expect(admin.getByText(`Created ${name}; its first probe runs within seconds.`)).toBeVisible();

  const row = admin.getByRole("row", { name: new RegExp(name) });
  // The list refreshes itself every 30 s. Reloading instead can cut a session refresh short and
  // sign the browser out.
  await expect(row.getByText(/^Up, 200 in [\d.]+ ms/)).toBeVisible({ timeout: 45_000 });
  await admin.screenshot({ path: test.info().outputPath("uptime.png"), fullPage: true });

  await row.getByRole("button", { name: `Delete ${name}` }).click();
  await admin.getByRole("dialog", { name: `Delete ${name}?` }).getByRole("button", { name: "Delete" }).click();
  await expect(admin.getByText(`Deleted ${name}.`)).toBeVisible();
  await expect(row).toHaveCount(0);
});

// The seeded SLO's page: its figures in words, the budget meter and both charts.
test("anyone signed in reads an SLO's budget and its charts", async ({ browser }) => {
  const viewer = await signedIn(browser, "viewer");
  await viewer.goto("/slos");
  const row = viewer.getByRole("row", { name: /Checkout availability/ });
  await expect(row.getByRole("meter", { name: "Error budget left for Checkout availability" })).toBeVisible();
  await row.getByRole("link", { name: "Checkout availability" }).click();

  await expect(viewer.getByRole("heading", { level: 1, name: "Checkout availability" })).toBeVisible();
  await expect(viewer.getByText("99% of all requests succeed, over 28 days.")).toBeVisible();
  await expect(viewer.getByRole("meter", { name: "Error budget left for Checkout availability" })).toBeVisible();
  await expect(viewer.getByRole("heading", { name: "Error budget left" })).toBeVisible();
  await expect(viewer.getByRole("img", { name: /^Area chart of the error budget left/ })).toBeVisible();
  await expect(viewer.getByRole("img", { name: /^Line chart of the share of failed events/ })).toBeVisible();
  await viewer.waitForTimeout(1500); // the theme's entrance animation, so the picture is whole
  await viewer.screenshot({ path: test.info().outputPath("slo.png"), fullPage: true });
});
