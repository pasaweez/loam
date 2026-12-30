// Turns an HTML page into a GIF, for an animated diagram. Needs ffmpeg and playwright.
// Usage: node docs/showcase/animate.mjs docs/showcase/diagram.html docs/showcase/diagram.gif
// The page sets window.clip = { width, height, seconds } and draws the whole picture for second t in window.render(t).
import { execFileSync } from "node:child_process";
import { mkdtempSync, rmSync, statSync } from "node:fs";
import { tmpdir } from "node:os";
import { join, resolve } from "node:path";
import { pathToFileURL } from "node:url";
import { chromium } from "playwright";

const [source, out] = process.argv.slice(2);
if (!source || !out) throw new Error("Give the HTML page and the GIF, such as diagram.html diagram.gif");
const FPS = 20;
const PAGES = 4; // each frame stands alone, so 4 pages draw at the same time

const frames = mkdtempSync(join(tmpdir(), "readme-diagram-"));
const browser = await chromium.launch();
try {
  await Promise.all(
    Array.from({ length: PAGES }, async (_, first) => {
      const page = await browser.newPage();
      let broken;
      page.on("pageerror", (e) => (broken = e));
      await page.goto(pathToFileURL(resolve(source)).href + "#still"); // "#still": the page must not play by itself
      await page.evaluate(() => document.fonts.ready);
      const clip = await page.evaluate(() => window.clip);
      if (!clip) throw broken ?? new Error("The page does not set window.clip");
      await page.setViewportSize({ width: clip.width, height: clip.height });
      for (let i = first; i < clip.seconds * FPS; i += PAGES) {
        await page.evaluate((t) => window.render(t), i / FPS);
        if (broken) throw broken;
        await page.screenshot({ path: join(frames, String(i).padStart(5, "0") + ".png") });
      }
    }),
  );
  execFileSync("ffmpeg", ["-v", "error", "-y", "-framerate", String(FPS), "-i", join(frames, "%05d.png"), "-vf",
    "split[a][b];[a]palettegen=stats_mode=full[p];[b][p]paletteuse=dither=none:diff_mode=rectangle", out], { stdio: "inherit" });
} finally {
  await browser.close();
  rmSync(frames, { recursive: true });
}
console.log(out, statSync(out).size);
