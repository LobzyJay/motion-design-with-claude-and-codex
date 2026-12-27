# Film pipeline: three.js scene to video file

Tested on 27 December 2026: three.js r188 with WebGLRenderer, captured by puppeteer-core in headless Chrome (software rendering), 4 sub-frames per frame blended with FFmpeg into a 2-second 24 fps file. Two runs gave byte-identical frames.

---

## The scene exposes one function

The page builds the scene once and exposes `renderAt(t)`. A capture script calls it for each frame and takes a screenshot. Nothing animates on its own.

```html
<script type="importmap">{"imports":{"three":"./node_modules/three/build/three.module.js"}}</script>
<script type="module">
import * as THREE from "three";
const W = 1080, H = 1920;
const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(1);                 // capture at exact pixels, never the screen's ratio
renderer.setSize(W, H);
document.body.appendChild(renderer.domElement);
const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(35, W / H, 0.1, 5000);
// ... load assets/model.glb, apply materials by name, build lights and world ...

function renderAt(t) {                     // t in seconds; every value is a function of t
  // camera.position.copy(cameraPathAt(t)); sun.position.copy(sunAt(t)); water.uniforms.time.value = t;
  renderer.render(scene, camera);
}
window.renderAt = renderAt;
window.ready = true;                       // set only after every asset and font has loaded
</script>
```

ES modules don't load over `file://`. Serve the folder (`python3 -m http.server 8765`) and open `http://localhost:8765/`.

## WebGPU and TSL

For the newest look work, use `WebGPURenderer` from `three/webgpu` with TSL node materials. It falls back to WebGL 2 by itself. Call `await renderer.init()` before the first render. If headless Chrome gives a blank WebGPU canvas, capture in a normal (headed) Chrome window, or use WebGLRenderer for the capture.

---

## Capture script

```js
// node capture.mjs <url> <out_dir> <fps> <seconds> [subframes]
import puppeteer from "puppeteer-core";
import fs from "node:fs";
const [url, out, fpsArg, secArg, subArg] = process.argv.slice(2);
const fps = Number(fpsArg), seconds = Number(secArg), sub = Number(subArg || 1);
const shutter = 0.5;                                   // fraction of a frame the shutter is open
fs.mkdirSync(out, { recursive: true });
const browser = await puppeteer.launch({
  executablePath: process.env.CHROME,                  // path to Chrome or chrome-headless-shell
  args: ["--use-angle=swiftshader", "--enable-unsafe-swiftshader",
         ...(process.env.CHROME_ARGS || "").split(" ").filter(Boolean)],
});
const page = await browser.newPage();
await page.setViewport({ width: 1080, height: 1920, deviceScaleFactor: 1 });
await page.goto(url);
await page.waitForFunction("window.ready === true");
const canvas = await page.$("canvas");
let n = 0;
for (let f = 0; f < Math.round(fps * seconds); f++) {
  for (let s = 0; s < sub; s++) {
    const t = (f + (sub > 1 ? (s / sub) * shutter : 0)) / fps;
    await page.evaluate((t) => window.renderAt(t), t);
    await canvas.screenshot({ path: `${out}/${String(n++).padStart(6, "0")}.png` });
  }
}
await browser.close();
console.log(`captured ${n} images`);
```

- `npm i puppeteer-core three`. `CHROME` points at an installed Chrome. The SwiftShader flags give a software GPU on machines without one; drop them on a machine with a real GPU for speed.
- Inside a throwaway container that runs as root, Chrome also needs `CHROME_ARGS="--no-sandbox"`. Never on the user's own machine.
- To capture a single shot range, pass a start time and loop from it; keep frame numbers global so files line up with the timing table.

## Motion blur and depth of field from sub-frames

Render several sub-frames inside the shutter for each output frame and average them. Start with 8, test 16. The capture above writes `fps * sub` images; FFmpeg averages each group and keeps one frame per group:

```bash
SUB=8; FPS=24
ffmpeg -framerate $((FPS*SUB)) -i frames/%06d.png \
  -vf "tmix=frames=$SUB,select='eq(mod(n\,$SUB)\,$((SUB-1)))',setpts=N/$FPS/TB" \
  -r $FPS -c:v libx264 -pix_fmt yuv420p -crf 16 \
  -color_primaries bt709 -color_trc bt709 -colorspace bt709 shot.mp4
```

For depth of field the same way, jitter the camera position across a small disc around the focus point per sub-frame while keeping the focus point fixed; the average blurs what's off the focal plane.

## Joining without blur

```bash
ffmpeg -framerate 24 -i frames/%06d.png -c:v libx264 -pix_fmt yuv420p -crf 16 \
  -color_primaries bt709 -color_trc bt709 -colorspace bt709 shot.mp4
```

## Sizes

Build 9:16 and 16:9 from the same cameras, each with its own framing. Set the renderer size and the camera's aspect per output; recheck every composition, never crop one into the other.

## Where the wow comes from

- Light that moves and tells the time of day: a sun sweep, golden hour, a building lighting up at dusk.
- Life: water, trees in wind, people, cars, birds, haze.
- Glass and metal that catch light: reflections, glints, glow from rooms at night.
- Grade and lens: bloom, light haze, flare used sparingly, a filmic tone map.

## When it fails

| Symptom | Fix |
|---|---|
| Blank or black frames | Wait for `window.ready` after assets load; check the console; try WebGL instead of WebGPU headless |
| Frames differ between runs | Something reads the clock or an unseeded random; network assets loading late |
| Soft image | `setPixelRatio(1)` and the viewport at the output size; no CSS scaling of the canvas |
| Capture very slow | A real GPU without SwiftShader flags; fewer sub-frames for previews |
| Banding in skies | Render 16-bit where the pipeline allows; add fine noise in the grade |
