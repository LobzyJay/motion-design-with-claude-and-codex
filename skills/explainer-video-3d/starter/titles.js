// Titles and subtitles as real text above the canvas, so they stay sharp and lay out again for every size.
import { clamp, easeOut, smooth } from "./engine.js";

export function buildTitles(stage, film, time, W, H, size, style) {
  const wide = W > H, unit = Math.min(W, H) / 1080;
  const el = (cls, css, html = "") => { const e = document.createElement("div"); e.className = cls; e.style.cssText = css; e.innerHTML = html; stage.append(e); return e; };

  // 9:16: title in the top third, subtitle above the phone buttons. 16:9: title in the left third. 1:1: top.
  const spot = { top: wide ? `top:${H * 0.3}px;left:${W * 0.05}px;right:${W * 0.55}px` : `top:${H * (H > W ? 0.13 : 0.07)}px`, centre: `top:${H * 0.42}px` };
  const titles = film.titles.map((d) => ({ d, e: el("title", `${spot[d.place || "top"]};font-size:${(wide ? 92 : 88) * unit}px`) }));
  const caption = makeCaption(el, time, W, H, unit, style, film.captions.top?.[size]);

  return (t) => {
    for (const { d, e } of titles) {
      const inK = easeOut(t, d.in, d.in + 0.45), outK = d.hold ? 0 : smooth(t, d.out - 0.22, d.out);
      const on = t >= d.in && (d.hold || t < d.out);
      e.style.opacity = on ? inK * (1 - outK) : 0;
      if (!on) continue;
      e.style.transform = `translateY(${((1 - inK) * 22 - outK * 14) * unit}px)`;
      let n = "";
      if (d.count) {                                  // counts up with the event, one step per hit
        const hits = time.events[d.event].filter((x) => t >= x).length, all = time.events[d.event].length;
        n = Math.round(d.count[0] + ((d.count[1] - d.count[0]) * hits) / all);
      }
      const html = d.text.replace("{n}", n) + (d.sub ? `<small>${d.sub}</small>` : "");
      if (e.dataset.html !== html) { e.innerHTML = html; e.dataset.html = html; }
    }
    caption(t);
  };
}

/** Three ways to show the spoken or sung words. All read the same word times. */
function makeCaption(el, time, W, H, unit, style, top) {
  const wide = W > H, set = (e, html) => { if (e.dataset.html !== html) { e.innerHTML = html; e.dataset.html = html; } };
  if (style === "none") return () => {};

  if (style === "subtitle") {                         // a dark box, about five words
    const sub = el("sub", `top:${H * (top ?? (H > W ? 0.74 : wide ? 0.87 : 0.88))}px;font-size:${(wide ? 44 : 46) * unit}px`);
    return (t) => {
      const s = time.subs.find((x) => t >= x.start && t < x.end);
      sub.style.opacity = s ? clamp((t - s.start) / 0.09 + 0.35) : 0;
      set(sub, s ? `<span>${s.text.replace(/\*(.+?)\*/g, "<b>$1</b>")}</span>` : "");
    };
  }

  const groups = [];                                  // lyrics: one group per line. word: up to three words
  for (const w of time.words) {
    const g = groups.at(-1), full = g && style === "word" && (g.words.length === 3 || /[.,?!:;]$/.test(g.words.at(-1).word));
    if (g && g.line === w.line && !full) g.words.push(w); else groups.push({ line: w.line, words: [w] });
  }
  groups.forEach((g, i) => {
    g.start = g.words[0].start - (style === "lyrics" ? 0.15 : 0.04);
    const end = g.words.at(-1).end + (style === "lyrics" ? 0.8 : 0.35), next = groups[i + 1];
    g.end = next ? Math.min(end, next.words[0].start - (style === "lyrics" ? 0.15 : 0.04)) : end;
  });
  const at = (t) => groups.findIndex((g) => t >= g.start && t < g.end);

  if (style === "lyrics") {                           // the whole line waits, each word lights as it is sung, the next line shows below
    const box = el("lyrics", `top:${H * (top ?? (H > W ? 0.68 : 0.74))}px;font-size:${(wide ? 64 : 62) * unit}px`);
    return (t) => {
      const i = at(t), g = groups[i], next = groups[i + 1];
      box.style.opacity = g ? smooth(t, g.start, g.start + 0.12) : 0;
      set(box, g ? `<p>${g.words.map((w) => `<i style="opacity:${(0.55 + 0.45 * smooth(t, w.start - 0.05, w.start + 0.1)).toFixed(3)}">${w.word}</i>`).join(" ")}</p>` + (next ? `<p class="next">${next.words.map((w) => w.word).join(" ")}</p>` : "") : "");
    };
  }
  if (style === "word") {                             // short, big, one beat at a time
    const box = el("words", `top:${H * (top ?? (H > W ? 0.66 : 0.72))}px;font-size:${(wide ? 96 : 104) * unit}px`);
    return (t) => {
      const g = groups[at(t)], k = g ? easeOut(t, g.start, g.start + 0.14) : 0;
      box.style.opacity = k; box.style.transform = `scale(${0.92 + 0.08 * k})`;
      set(box, g ? g.words.map((w) => w.word).join(" ") : "");
    };
  }
  throw new Error(`film.json captions: no style "${style}". Use subtitle, lyrics, word or none`);
}
