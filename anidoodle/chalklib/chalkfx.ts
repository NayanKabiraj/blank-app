// CHALK FX · reusable devices that keep the eye moving on a chalkboard film (retention): drifting chalk dust, accent bursts, step dots, underline swipes,
// pop-in labels and a zoom "punch". All are pure functions of the frame (k.t / k.f). Used from inside k.scoped(i, ...) blocks.
import { COL, W, type K } from "./chalk";
type Pt = [number, number];
const h1 = (a: number, b = 0) => { let h = (a * 374761393 + b * 668265263) | 0; h = (h ^ (h >>> 13)) * 1274126177; return ((h ^ (h >>> 16)) >>> 0) / 4294967295; };
const c01 = (x: number) => Math.max(0, Math.min(1, x));

/** Faint chalk specks drifting up the board: the background is never quite still. Call once per frame, first. */
export const chalkDust = (k: K, n = 16) => {
  for (let i = 0; i < n; i++) {
    const sp = 14 + h1(i, 2) * 26, x = (h1(i, 1) * W + Math.sin(k.t * 0.6 + i) * 30 + W) % W, y = 1900 - ((h1(i, 3) * 1900 + k.t * sp) % 1800);
    k.dot(x, y, { c: COL.chalk, r: 2 + h1(i, 4) * 3, op: 0.1 + 0.12 * h1(i, 5), p: 1, seed: 400 + i });
  }
};
/** A burst of short chalk rays around (x, y): p 0..1 grows and fades. Use to accent a keyword the instant it is spoken. */
export const burst = (k: K, x: number, y: number, p: number, c = COL.yellow, r = 80, rays = 9) => {
  if (p <= 0 || p >= 1) return;
  const a = Math.sin(p * Math.PI), r0 = r * (0.6 + 0.5 * p);
  for (let i = 0; i < rays; i++) { const t = (i / rays) * Math.PI * 2 + 0.3; k.line([[x + Math.cos(t) * r0, y + Math.sin(t) * r0], [x + Math.cos(t) * (r0 + 34 * a), y + Math.sin(t) * (r0 + 34 * a)]], { c, w: 6, p: 1, op: 0.9 * a, seed: 430 + i }); }
};
/** n small dots along the bottom of the art zone; the first `i + 1` are filled: shows where the viewer is in the story. */
export const stepDots = (k: K, i: number, n: number, y = 1500, c = COL.yellow) => {
  const x0 = 540 - ((n - 1) * 46) / 2;
  for (let j = 0; j < n; j++) { if (j <= i) k.dot(x0 + j * 46, y, { c, r: 11, p: 1, seed: 450 + j }); else k.ellipse(x0 + j * 46, y, 11, 11, { c: COL.chalk, w: 4, p: 1, op: 0.5, seed: 470 + j }); }
};
/** A wobbly chalk underline that swipes in from x0 to x1. */
export const underline = (k: K, x0: number, x1: number, y: number, c = COL.yellow, p = 1, seed = 480) => k.line([[x0, y], [(x0 + x1) / 2, y + 7], [x1, y - 3]], { c, w: 7, p, seed });
/** A label that pops in: grows past its size and settles (p 0..1). English or Hindi through k.L as usual. */
export const popText = (k: K, s: string, x: number, y: number, o: { cap?: number; c?: string; p: number; seed?: number }) => {
  if (o.p <= 0) return;
  const g = o.p < 0.4 ? 1 + 0.35 * Math.sin((o.p / 0.4) * Math.PI) * (1 - o.p) : 1, c = k.ctx;
  c.save(); c.translate(x, y); c.scale(g, g); c.translate(-x, -y);
  k.text(s, x, y, { cap: o.cap ?? 60, c: o.c ?? COL.yellow, p: Math.min(1, o.p * 2.2), align: "center", seed: o.seed ?? 490 });
  c.restore();
};
/** Zoom the board by `amount` (0.08 = 8 %) around (cx, cy) with a smooth in-out between seconds a and b (absolute), then run fn. A slow camera move that re-frames the picture. */
export const punch = (k: K, a: number, b: number, cx: number, cy: number, amount: number, fn: () => void) => {
  const u = c01((k.t - a) / Math.max(0.05, b - a)), s = 1 + amount * Math.sin(u * Math.PI), c = k.ctx;
  c.save(); c.translate(cx, cy); c.scale(s, s); c.translate(-cx, -cy); fn(); c.restore();
};
/** A soft coloured chalk wash behind a scene's picture (side-of-the-chalk scumble in a blob), so scenes differ in colour and depth. */
export const wash = (k: K, cx: number, cy: number, rx: number, ry: number, c: string, p = 1, seed = 500) => {
  const pts: Pt[] = Array.from({ length: 20 }, (_, i) => { const a = (i / 20) * Math.PI * 2, wob = 1 + 0.08 * Math.sin(i * 2.3 + seed); return [cx + Math.cos(a) * rx * wob, cy + Math.sin(a) * ry * wob] as Pt; });
  k.scumble(pts, { c, alpha: 0.16, gap: 15, w: 14, p, seed });
};
