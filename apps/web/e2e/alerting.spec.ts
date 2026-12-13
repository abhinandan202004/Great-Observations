import { expect, test } from "@playwright/test";
import { signedIn } from "./stack";

// O6b in a browser: an Admin makes a rule in the editor dialog, edits it and deletes it after
// confirming; then an SRE silences a service for an hour and ends it.
test("an Admin makes, edits and deletes a rule; a silence is made and ended", async ({
  browser,
}) => {
  const name = `e2e rule ${Date.now()}`;
  const admin = await signedIn(browser, "admin");
  await admin.goto("/admin/alert-rules");

  await admin.getByRole("button", { name: "New rule" }).click();
  const form = admin.getByRole("form", { name: "New alert rule" });
  await form.getByRole("textbox", { name: "Name" }).fill(name);
  await form.getByRole("combobox", { name: "Service" }).selectOption("demo-host");
  await form.getByRole("combobox", { name: "Metric" }).fill("cpu_percent");
  await form.getByRole("spinbutton", { name: "Threshold" }).fill("99");
  await form.getByRole("radio", { name: "P4" }).check();
  await form.getByRole("checkbox", { name: "Enabled" }).uncheck(); // never fires during the test
  await form.getByRole("button", { name: "Create rule" }).click();
  await expect(admin.getByText(`Created ${name}.`)).toBeVisible();
  const row = admin.getByRole("row", { name: new RegExp(name) });
  await expect(row.getByText("above 99 for 60 s")).toBeVisible();

  await row.getByRole("button", { name: `Edit ${name}` }).click();
  const edit = admin.getByRole("form", { name: `Edit ${name}` });
  await edit.getByRole("spinbutton", { name: "Threshold" }).fill("98");
  await edit.getByRole("button", { name: "Save changes" }).click();
  await expect(row.getByText("above 98 for 60 s")).toBeVisible();

  await row.getByRole("button", { name: `Delete ${name}` }).click();
  await admin.getByRole("dialog", { name: `Delete ${name}?` }).getByRole("button", { name: "Delete" }).click();
  await expect(admin.getByText(`Deleted ${name}.`)).toBeVisible();
  await expect(row).toHaveCount(0);

  const reason = `e2e maintenance ${Date.now()}`;
  const sre = await signedIn(browser, "sre");
  await sre.goto("/silences");
  await sre.getByLabel("Service", { exact: true }).selectOption("demo-host");
  await sre.getByRole("radio", { name: "1 h" }).check();
  await sre.getByLabel("Reason", { exact: true }).fill(reason);
  await sre.getByRole("button", { name: "Silence", exact: true }).click();
  await expect(sre.getByText("Silenced demo-host for 1 h.")).toBeVisible();
  const silence = sre.getByRole("row", { name: new RegExp(reason) });
  await expect(silence.getByText(/Active, \d+ min left/)).toBeVisible();
  await sre.screenshot({ path: test.info().outputPath("silences.png"), fullPage: true });

  await silence.getByRole("button", { name: "End the silence on demo-host now" }).click();
  await expect(silence.getByText(/^Ended /)).toBeVisible();
});
