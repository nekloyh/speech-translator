import { expect, test } from "@playwright/test";
import path from "path";

const FIXTURE = path.resolve(__dirname, "../../pipeline/tests/fixtures/hello.wav");

test("text fixture → transcript Hello + translation Hola + audio element", async ({ page }) => {
  await page.goto("/");
  await page.waitForLoadState("domcontentloaded");

  await expect(page.getByRole("tab", { name: "Text" })).toHaveAttribute("aria-selected", "true");

  await page.locator('[aria-label="source language"]').selectOption("en");
  await page.locator('[aria-label="target language"]').selectOption("es");
  await page.getByLabel("Text to translate").fill("Hello");
  await page.locator('button[type="submit"]').click();

  await expect(
    page.locator("section").filter({ hasText: "Transcript" }).getByText("Hello", { exact: true }),
  ).toBeVisible({ timeout: 15_000 });
  await expect(
    page.locator("section").filter({ hasText: "Translation" }).getByText("Hola", { exact: true }),
  ).toBeVisible();

  const audio = page.locator("audio");
  await expect(audio).toBeVisible();
  const src = await audio.getAttribute("src");
  expect(src).toMatch(/\/api\/v1\/audio\/.+/);
});

test("input mode switch clears stale text and audio state", async ({ page }) => {
  await page.goto("/");
  await page.waitForLoadState("domcontentloaded");

  await page.getByLabel("Text to translate").fill("stale text");
  await page.getByRole("tab", { name: "Audio" }).click();
  await page.locator('input[type="file"]').setInputFiles(FIXTURE);
  await expect(page.getByText("Selected: hello.wav")).toBeVisible();

  await page.getByRole("tab", { name: "Text" }).click();
  await expect(page.getByLabel("Text to translate")).toHaveValue("");

  await page.getByRole("tab", { name: "Audio" }).click();
  await expect(page.getByText("Selected: hello.wav")).toHaveCount(0);
});

test("upload fixture → transcript Hello + translation Hola + audio element", async ({ page }) => {
  await page.goto("/");
  await page.waitForLoadState("domcontentloaded");

  await page.getByRole("tab", { name: "Audio" }).click();

  // Select source language
  await page.locator('[aria-label="source language"]').selectOption("en");

  // Select target language
  await page.locator('[aria-label="target language"]').selectOption("es");

  // Upload fixture WAV
  await page.locator('input[type="file"]').setInputFiles(FIXTURE);

  // Submit
  await page.locator('button[type="submit"]').click();

  // Wait for transcript "Hello" and translation "Hola" (from fixture allow-list)
  await expect(
    page.locator("section").filter({ hasText: "Transcript" }).getByText("Hello", { exact: true }),
  ).toBeVisible({ timeout: 15_000 });
  await expect(
    page.locator("section").filter({ hasText: "Translation" }).getByText("Hola", { exact: true }),
  ).toBeVisible();

  // Audio element exists with a src pointing to the audio endpoint
  const audio = page.locator("audio");
  await expect(audio).toBeVisible();
  const src = await audio.getAttribute("src");
  expect(src).toMatch(/\/api\/v1\/audio\/.+/);
});
