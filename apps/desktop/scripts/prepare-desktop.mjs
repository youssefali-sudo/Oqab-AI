import { copyFile, mkdir, readFile, writeFile } from "node:fs/promises";
import { execSync } from "node:child_process";
import { dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const repoRoot = resolve(here, "../../..");
const output = resolve(here, "../dist");

await mkdir(output, { recursive: true });
for (const [source, target] of [
  ["index.html", "index.html"],
  ["styles.css", "styles.css"],
  ["public/oqab-logo.webp", "oqab-logo.webp"],
  ["oqab-theme.css", "oqab-theme.css"],
  ["manifest.webmanifest", "manifest.webmanifest"],
  ["sw.js", "sw.js"],
  ["public/oqab-mark.svg", "oqab-mark.svg"],
]) {
  await copyFile(resolve(repoRoot, source), resolve(output, target));
}

const pagePath = resolve(output, "index.html");
const page = await readFile(pagePath, "utf8");
const configured = page.replace(
  "</head>",
  '<script>window.OQAB_API_BASE_URL = "https://oqab-ai-open.vercel.app";</script></head>',
);
await writeFile(pagePath, configured, "utf8");
execSync(`npx tauri icon "${resolve(repoRoot, "public/oqab-logo.webp")}" --output "${resolve(here, "../src-tauri/icons")}" --fit contain`, { cwd: resolve(here, ".."), stdio: "inherit" });
console.log("Prepared Oqab desktop web assets and native icons.");
