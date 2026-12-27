// Frames from the browser. Safe to stop and re-run: finished frames are kept.
// node capture.mjs stills <size> <t> [t...]              full-size stills to frames/stills
// node capture.mjs film   <size> [--workers 3] [--sub 8] [--scale 1] [--from 0] [--to END] [--clean | --nocaptions] [--fresh]
import puppeteer from "puppeteer-core";
import fs from "node:fs";
import http from "node:http";
import path from "node:path";

const [mode, size, ...rest] = process.argv.slice(2);
const opt = (n, d) => { const i = rest.indexOf("--" + n); return i < 0 ? d : rest[i + 1]; };
const has = (n) => rest.includes("--" + n);
const film = JSON.parse(fs.readFileSync("film.json"));
if (!["stills", "film"].includes(mode) || !film.sizes[size]) { console.error("usage: node capture.mjs stills|film", Object.keys(film.sizes).join("|")); process.exit(1); }
if (!fs.existsSync("timeline.json")) { console.error("no timeline.json: run `python3 audio.py draft` or `python3 audio.py voice` first"); process.exit(1); }
const chrome = process.env.CHROME || ["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "/usr/bin/google-chrome", "/usr/bin/chromium", "C:/Program Files/Google/Chrome/Application/chrome.exe"].find((p) => fs.existsSync(p));
if (!chrome) { console.error("Chrome not found: set CHROME to its path"); process.exit(1); }

const types = { ".html": "text/html", ".js": "text/javascript", ".json": "application/json", ".wasm": "application/wasm" };
const root = process.cwd();
const server = http.createServer((q, r) => {
  const f = path.join(root, decodeURIComponent(new URL(q.url, "http://x").pathname));
  if (!f.startsWith(root + path.sep) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); return r.end(); }
  r.writeHead(200, { "content-type": types[path.extname(f)] || "application/octet-stream" }); fs.createReadStream(f).pipe(r);
});
await new Promise((ok) => server.listen(0, "127.0.0.1", ok));

const [W, H] = film.sizes[size], scale = +opt("scale", 1), sub = +opt("sub", 8);
const software = process.env.SOFTWARE_GPU ? ["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] : [];
const browsers = [];

/** One browser per worker: Chrome stops drawing background tabs, so workers sharing a browser hang. */
async function open() {
  const browser = await puppeteer.launch({ executablePath: chrome, protocolTimeout: 600000, args: [...software, ...(process.env.CHROME_ARGS || "").split(" ").filter(Boolean)] });
  browsers.push(browser);
  const page = await browser.newPage();
  page.on("pageerror", (e) => console.error("PAGE ERROR", e.message));
  await page.setViewport({ width: W, height: H, deviceScaleFactor: scale });
  await page.goto(`http://127.0.0.1:${server.address().port}/index.html?size=${size}&scale=${scale}&sub=${sub}${has("clean") ? "&clean=1" : ""}${has("nocaptions") ? "&nocaptions=1" : ""}`);
  await page.waitForFunction("window.ready || window.failed", { timeout: 120000 });
  const failed = await page.evaluate("window.failed"); if (failed) throw new Error(failed);
  return page;
}
async function shot(page, t, file) {
  await page.evaluate((t) => window.renderAt(t), t);
  await page.screenshot({ path: file + ".part.jpg", type: "jpeg", quality: 97 });
  fs.renameSync(file + ".part.jpg", file);            // a frame only gets its name once it is complete
}

let bad = 0;
try {
  if (mode === "stills") {
    fs.mkdirSync("frames/stills", { recursive: true });
    const page = await open();
    for (const t of rest.filter((x, i) => !x.startsWith("--") && !(rest[i - 1] || "").startsWith("--"))) { await shot(page, +t, `frames/stills/${size}_${t}.jpg`); console.log(`frames/stills/${size}_${t}.jpg`); }
  } else {
    const dir = `frames/${size}${has("clean") ? "_clean" : has("nocaptions") ? "_nocaptions" : ""}`;
    if (has("fresh")) fs.rmSync(dir, { recursive: true, force: true });
    fs.mkdirSync(dir, { recursive: true });
    const from = Math.round(+opt("from", 0) * film.fps), to = Math.round(+opt("to", film.duration) * film.fps);
    const todo = []; for (let f = from; f < to; f++) if (!fs.existsSync(`${dir}/${String(f).padStart(5, "0")}.jpg`)) todo.push(f);
    const all = todo.length, t0 = Date.now(); let done = 0;
    console.log(`${size}: ${all} frames to render`);
    const n = Math.min(+opt("workers", 1), all);
    await Promise.all(Array.from({ length: n }, async () => {
      const page = await open();
      for (let f; (f = todo.shift()) !== undefined;) {
        await shot(page, f / film.fps, `${dir}/${String(f).padStart(5, "0")}.jpg`);
        if (++done % 24 === 0) console.log(`${size}: ${done}/${all}, ${(((Date.now() - t0) / done) * (all - done) / 60000).toFixed(1)} min left`);
      }
    }));
  }
} catch (e) { console.error("FAILED", e.message); bad = 1; }
await Promise.all(browsers.map((b) => b.close())); server.close(); process.exit(bad);
