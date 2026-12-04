// BRUSH-STROKE PAINTING · library for look "custom" films (Van Gogh-style impasto): a picture is thousands of short oriented strokes, layer on layer.
// A Layer = a region test + a palette + a flow-field angle. paint(k, layers) lays the strokes; colours re-pick every 3 frames so the paint "boils".
import type { K } from "./chalk";
import { W, H } from "./chalk";
export const hash = (a: number, b = 0) => { let h = (a * 374761393 + b * 668265263) | 0; h = (h ^ (h >>> 13)) * 1274126177; return ((h ^ (h >>> 16)) >>> 0) / 4294967295; };
export type Pt = [number, number];
export const dSeg = (x: number, y: number, a: Pt, b: Pt) => { const vx = b[0] - a[0], vy = b[1] - a[1], l = vx * vx + vy * vy || 1; const u = Math.max(0, Math.min(1, ((x - a[0]) * vx + (y - a[1]) * vy) / l)); return Math.hypot(x - (a[0] + vx * u), y - (a[1] + vy * u)); };
export const PAL = {
  sky: ["#0f2a6b", "#1c3f94", "#2f63c4", "#4d86d6", "#8fb6e8", "#f2d35b"], warm: ["#e8892b", "#f2b13d", "#f6d55c", "#c4561f", "#fff0a0"], skin: ["#e9a77a", "#f2c096", "#d98a5c", "#c47446", "#f6d2b2"],
  fur: ["#7a4a1e", "#a8692c", "#c98b46", "#4e2f14", "#e2ae6a"], green: ["#1f5a3a", "#2f7d4f", "#6fae5a", "#14402a"], blue: ["#16307a", "#2a58b8", "#6a9be0", "#0c1d52"],
};
export type Layer = { test: (x: number, y: number) => boolean; pal: string[]; ang: (x: number, y: number) => number; len: number; w: number; sp: number; seed: number; box: [number, number, number, number] };
export const FULL: [number, number, number, number] = [-30, -30, W + 30, H + 30];
/** a swirling flow field around (cx, cy), turning slowly with time t */
export const swirl = (cx: number, cy: number, t: number, kk = 1) => (x: number, y: number) => Math.atan2(y - cy, x - cx) + Math.PI / 2 + Math.sin(Math.hypot(x - cx, y - cy) / 70 - t * 1.4) * 0.6 * kk;
export const skyLayer = (t: number, cx = 540, cy = 560, pal = PAL.sky): Layer => ({ test: () => true, pal, ang: swirl(cx, cy, t), len: 46, w: 12, sp: 26, seed: 1, box: FULL });
export const paint = (k: K, layers: Layer[]) => {
  const ctx = k.ctx, q = Math.floor(k.f / 3);
  ctx.lineCap = "round";
  for (const L of layers) {
    const [x0, y0, x1, y1] = L.box;
    for (let gy = y0; gy < y1; gy += L.sp) for (let gx = x0; gx < x1; gx += L.sp) {
      const i = Math.round(gx / L.sp), j = Math.round(gy / L.sp), x = gx + (hash(i, j + L.seed) - 0.5) * L.sp, y = gy + (hash(j, i + L.seed) - 0.5) * L.sp;
      if (!L.test(x, y)) continue;
      const a = L.ang(x, y) + (hash(i + 7, j) - 0.5) * 0.5, ln = L.len * (0.7 + hash(i, j + 3) * 0.7), pick = Math.floor(hash(i + q * 0.37, j - q * 0.21 + L.seed) * L.pal.length) % L.pal.length;
      ctx.strokeStyle = L.pal[pick]; ctx.lineWidth = L.w * (0.8 + hash(j, i) * 0.5);
      ctx.beginPath(); ctx.moveTo(x - Math.cos(a) * ln / 2, y - Math.sin(a) * ln / 2); ctx.lineTo(x + Math.cos(a) * ln / 2, y + Math.sin(a) * ln / 2); ctx.stroke();
    }
  }
};

// ---- added 4 Dec 2026 (green flash film): painted text, sun disc, sea, sky glow
/** Bold outlined caption for painted films. English: Arial Black; Hindi: Noto Sans Devanagari. alpha 0..1 fades it in. */
export const paintText = (k: K, s: string, x: number, y: number, size: number, color: string, alpha = 1) => {
  if (alpha <= 0 || !s) return;
  const c = k.ctx; let px = size; const fam = (n: number) => `900 ${n}px ${k.lang === "hi" ? '"Noto Sans Devanagari"' : '"Arial Black"'}, Impact, sans-serif`;
  c.font = fam(px); const mw = c.measureText(s).width; if (mw > 960) { px *= 960 / mw; c.font = fam(px); }
  c.save(); c.globalAlpha = alpha * k.opMul; c.textAlign = "center"; c.textBaseline = "middle"; c.lineJoin = "round"; c.lineWidth = px * 0.16; c.strokeStyle = "#1a1233"; c.strokeText(s, x, y); c.fillStyle = color; c.fillText(s, x, y); c.restore();
};
/** A glowing painted sun: halo strokes around a disc of warm strokes. */
export const sunLayers = (cx: number, cy: number, r: number, t: number, pal = PAL.warm): Layer[] => [
  { test: (x, y) => Math.hypot(x - cx, y - cy) < r * 1.9 && Math.hypot(x - cx, y - cy) >= r, pal: ["#f6d55c", "#f2b13d", "#fff0a0"], ang: swirl(cx, cy, t * 1.2, 0.4), len: 34, w: 9, sp: 15, seed: 62, box: [cx - r * 2, cy - r * 2, cx + r * 2, cy + r * 2] },
  { test: (x, y) => Math.hypot(x - cx, y - cy) < r, pal, ang: swirl(cx, cy, t, 0.3), len: 26, w: 10, sp: 11, seed: 63, box: [cx - r, cy - r, cx + r, cy + r] },
];
/** The sea below a horizon line y0: horizontal strokes that ripple with time. */
export const seaLayer = (y0: number, t: number, pal = PAL.blue): Layer => ({ test: (_x, y) => y > y0, pal, ang: (x, y) => Math.sin(x / 80 + y / 40 + t * 2) * 0.12, len: 60, w: 12, sp: 20, seed: 64, box: [-30, y0 - 10, W + 30, H + 30] });
/** Clip a layer list so strokes above `y` are not painted (a horizon). */
export const below = (L: Layer, y: number): Layer => ({ ...L, test: (x, yy) => yy > y && L.test(x, yy) });
