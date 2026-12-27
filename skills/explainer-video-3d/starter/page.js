// Page: loads the timeline, builds the scene and titles, exposes renderAt(t).
// ?size=9x16  ?scale=0.5  ?sub=8  ?clean=1 (no text)  ?nocaptions=1 (titles only)  ?play=1 (watch it live, preview only)
import { makeEngine } from "./engine.js";
import { buildScene } from "./scene.js";
import { buildTitles } from "./titles.js";

const q = new URLSearchParams(location.search);
const film = await (await fetch("./film.json")).json();
const time = await (await fetch("./timeline.json")).json();
const size = q.get("size") || "9x16";
if (!film.sizes[size]) throw new Error(`no size "${size}" in film.json`);
const [W, H] = film.sizes[size];

const stage = document.getElementById("stage");
stage.style.cssText = `width:${W}px;height:${H}px`;
const engine = makeEngine({ W, H, scale: +(q.get("scale") || 1), sub: +(q.get("sub") || 8), fps: film.fps, framing: film.framing[size] });
stage.append(engine.canvas);

const update = await buildScene(engine, film, time);
const titles = q.has("clean") ? () => {} : buildTitles(stage, film, time, W, H, size, q.has("nocaptions") ? "none" : film.captions[size] || film.captions.all);
await document.fonts.ready;

window.renderAt = (t) => { engine.render(t, update); titles(t); };
window.renderAt(0);
window.ready = true;

if (q.has("play")) {
  const start = performance.now();   // the only clock in the project, and only for previewing
  const loop = () => { window.renderAt(((performance.now() - start) / 1000) % film.duration); requestAnimationFrame(loop); };
  loop();
}
