import { test, expect } from "@playwright/test";
import path from "path";

test.describe("Upload Page", () => {
  test("should display the upload page", async ({ page }) => {
    await page.goto("/upload");
    await expect(page.getByRole("heading", { name: "Upload Documents" })).toBeVisible();
    await expect(page.getByText("Drop a file here")).toBeVisible();
  });

  test("should upload a text file and show success", async ({ page }) => {
    await page.goto("/upload");

    const filePath = path.resolve(__dirname, "fixtures/sample.txt");
    const fileInput = page.locator('input[type="file"]');
    await fileInput.setInputFiles(filePath);

    await expect(page.getByText("chunks created")).toBeVisible({ timeout: 30_000 });
    await expect(page.getByText("sample.txt")).toBeVisible();
  });
});
