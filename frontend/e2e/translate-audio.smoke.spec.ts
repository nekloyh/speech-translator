import { expect, test } from "@playwright/test";
import path from "path";

const FIXTURE = path.resolve(__dirname, "../../pipeline/tests/fixtures/hello.wav");

test("upload fixture → transcript Hello + translation Hola + audio element", async ({ page }) => {
  await page.goto("/");
  await page.waitForLoadState("domcontentloaded");

  // Select source language
  await page.locator('[aria-label="source language"]').selectOption("en");

  // Select target language
  await page.locator('[aria-label="target language"]').selectOption("es");

  // Upload fixture WAV
  await page.locator('input[type="file"]').setInputFiles(FIXTURE);

  // Submit
  await page.locator('button[type="submit"]').click();

  // Wait for transcript "Hello" and translation "Hola" (from fixture allow-list)
  await expect(page.getByText("Hello")).toBeVisible({ timeout: 15_000 });
  await expect(page.getByText("Hola")).toBeVisible();

  // Audio element exists with a src pointing to the audio endpoint
  const audio = page.locator("audio");
  await expect(audio).toBeVisible();
  const src = await audio.getAttribute("src");
  expect(src).toMatch(/\/api\/v1\/audio\/.+/);
});
