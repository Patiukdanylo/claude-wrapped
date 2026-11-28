// Builds the report page into one self-contained file: wrapped/assets/report.html.
// Python fills __DATA__ and __SHARE__ at run time; the dev server fills them with demo (or your real) data.
import { execFileSync } from "node:child_process";
import { mkdtempSync, readFileSync, renameSync } from "node:fs";
import { tmpdir } from "node:os";
import { join, resolve } from "node:path";
import { defineConfig } from "vite";
import { svelte } from "@sveltejs/vite-plugin-svelte";
import { viteSingleFile } from "vite-plugin-singlefile";

const ROOT = resolve(import.meta.dirname, "..");
const OUT = join(ROOT, "wrapped", "assets");
const CSP = "default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; font-src data:; img-src data: blob:";

/** Dev only: run the Python side once and take its data and share card out of the page it writes. */
function devData() {
  let cache;
  return {
    name: "wrapped-dev-data",
    apply: "serve",
    transformIndexHtml(page) {
      if (!cache) {
        const out = join(mkdtempSync(join(tmpdir(), "wrapped-")), "r.html");
        const args = ["-m", "wrapped", "--no-open", "--out", out, ...(process.env.WRAPPED_REAL ? [] : ["--demo"])];
        execFileSync("python3", args, { cwd: ROOT, stdio: "ignore" });
        const html = readFileSync(out, "utf8");
        const grab = id => html.match(new RegExp(`<script id="${id}"[^>]*>([\\s\\S]*?)</script>`))[1];
        cache = { data: grab("data"), share: grab("sharecard") };
      }
      return page.replace("__DATA__", () => cache.data).replace("__SHARE__", () => cache.share);
    },
  };
}

/** Build only: lock the page down. Nothing may load from or talk to the network. */
const csp = {
  name: "wrapped-csp",
  apply: "build",
  transformIndexHtml: page => page.replace("<meta charset=\"utf-8\">",
    `<meta charset="utf-8">\n<meta http-equiv="Content-Security-Policy" content="${CSP}">`),
  closeBundle() { renameSync(join(OUT, "index.html"), join(OUT, "report.html")); },
};

export default defineConfig({
  plugins: [svelte({ compilerOptions: { warningFilter: w => w.code !== "state_referenced_locally" } }),  // report data never changes
    viteSingleFile(), devData(), csp],
  build: { outDir: OUT, emptyOutDir: false, assetsInlineLimit: () => true, copyPublicDir: false },
});
