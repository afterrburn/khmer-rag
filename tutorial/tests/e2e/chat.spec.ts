import { test, expect } from "@playwright/test";

test.describe("Chat Page", () => {
  test("should display the chat page", async ({ page }) => {
    await page.goto("/chat");
    await expect(page.getByRole("heading", { name: "Chat with Documents" })).toBeVisible();
    await expect(page.getByPlaceholder("Ask a question")).toBeVisible();
  });

  test("should send a query and receive a response", async ({ page }) => {
    await page.goto("/chat");

    const input = page.getByPlaceholder("Ask a question");
    await input.fill("កម្ពុជាមានរាជធានីអ្វី?");
    await page.getByRole("button", { name: "Send" }).click();

    // User message should appear
    await expect(page.getByText("កម្ពុជាមានរាជធានីអ្វី?")).toBeVisible();

    // Wait for assistant response (may take a while for embedding + LLM)
    await expect(page.locator(".chat-message.assistant .message-content").first()).toBeVisible({
      timeout: 60_000,
    });
  });
});
