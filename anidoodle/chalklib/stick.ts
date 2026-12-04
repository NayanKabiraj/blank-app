// STICKMAN CAST · library for look "custom" films (owner direction, 3 Dec 2026: every video grows the library, no two videos look the same).
// A code-drawn stick figure: joint-angle POSES, expressions, optional fur ticks, plus small props (snowflake, music note, check, spiral).
// No image generator: every figure is vector code, so it is consistent, original and free of the AI label. Add NEW poses / props here when a story needs one.
// Use inside a film built with chalkFilm(timing, draw, id, { look: "custom" }): paint the paper yourself (`paperBg(k)`), then `stickFigure(k, ...)`.
import type { P } from "../core";
import { W, H, type K } from "./chalk";

const D = Math.PI / 180;
const dir = (deg: number): P => [Math.sin(deg * D), Math.cos(deg * D)];          // 0 = down, 90 = screen right, 180 = up
const lerp = (a: number, b: number, k: number) => a + (b - a) * k;
export const INK = "#1d1d1f", PAPER = "#fdfcf8", RED = "#ec4338", BLUE = "#3b82f6", YEL = "#f5b301", GREEN = "#16a34a", BROWN = "#a16207", PURPLE = "#8b5cf6";

export type Pose = { a: [number, number, number, number]; l: [number, number, number, number]; lean: number; tilt: number; eyes: "dots" | "closed" | "wide"; mouth: "flat" | "open" | "smile" | "shiver" | "o"; brow: "worried" | "flat" | "up" | "angry" };
/** a: [left upper arm, left forearm, right upper arm, right forearm] in degrees (0 down, 90 screen-right, 180 up). l: same for the legs. */
export const POSES: Record<string, Pose> = {
  idle: { a: [-14, -8, 14, 8], l: [-5, -2, 5, 2], lean: 0, tilt: 0, eyes: "dots", mouth: "flat", brow: "flat" },
  hug: { a: [-28, 100, 28, -100], l: [-3, 0, 3, 0], lean: 3, tilt: -4, eyes: "closed", mouth: "shiver", brow: "worried" },
  heart: { a: [-18, 118, 14, 8], l: [-5, -2, 5, 2], lean: -2, tilt: 8, eyes: "wide", mouth: "o", brow: "up" },
  point: { a: [-80, -84, 14, 8], l: [-5, -2, 5, 2], lean: -4, tilt: -6, eyes: "dots", mouth: "smile", brow: "up" },
  rawr: { a: [-150, -168, 150, 168], l: [-14, -8, 14, 8], lean: 0, tilt: 0, eyes: "wide", mouth: "open", brow: "angry" },
  club: { a: [-14, -8, 40, 150], l: [-8, -2, 8, 2], lean: 3, tilt: 0, eyes: "dots", mouth: "flat", brow: "angry" },
  shrug: { a: [-48, -78, 48, 78], l: [-5, -2, 5, 2], lean: 0, tilt: 10, eyes: "dots", mouth: "smile", brow: "up" },
};
export const mixPose = (A: Pose, B: Pose, k: number): Pose => ({ ...(k < 0.5 ? A : B), a: A.a.map((v, i) => lerp(v, B.a[i], k)) as Pose["a"], l: A.l.map((v, i) => lerp(v, B.l[i], k)) as Pose["l"], lean: lerp(A.lean, B.lean, k), tilt: lerp(A.tilt, B.tilt, k) });

/** Warm paper with a faint grid: the base of the stick look. Call first in every frame. */
export const paperBg = (k: K) => {
  const c = k.ctx; c.fillStyle = PAPER; c.fillRect(0, 0, W, H); k.g.paper("coldpress", 0.2);
  c.strokeStyle = "rgba(76,90,105,.05)"; c.lineWidth = 1.2;
  for (let x = 0; x <= W; x += 90) { c.beginPath(); c.moveTo(x, 0); c.lineTo(x, H); c.stroke(); }
  for (let y = 0; y <= H; y += 90) { c.beginPath(); c.moveTo(0, y); c.lineTo(W, y); c.stroke(); }
};
/** One hand-inked stroke. progress 0..1 draws it on. */
export const pen = (k: K, pts: P[], w = 6, seed = 1, color = INK, progress = 1, op = 0.95) => { if (progress > 0) k.g.group("plain", () => k.g.pen(pts, { w, color, seed, wobble: 0.9, boil: 0, taper: 0.3, opacity: op * k.opMul, retrace: false, progress })); };
export const circle = (k: K, cx: number, cy: number, rx: number, ry: number, w: number, seed: number, color = INK, progress = 1) => pen(k, Array.from({ length: 29 }, (_, i) => { const a = (i / 28) * Math.PI * 2 - Math.PI / 2; return [cx + Math.cos(a) * rx, cy + Math.sin(a) * ry] as P; }), w, seed, color, progress);
export const oval = (k: K, cx: number, cy: number, rx: number, ry: number, col = INK) => { const c = k.ctx; c.save(); c.globalAlpha = k.opMul; c.fillStyle = col; c.beginPath(); c.ellipse(cx, cy, rx, ry, 0, 0, Math.PI * 2); c.fill(); c.restore(); };
/** Bold hand lettering with a second offset pass (reads on paper). */
export const title = (k: K, s: string, x: number, y: number, cap: number, color: string, p: number, seed = 1) => k.text(s, x, y, { cap, c: color, p, align: "center", seed });

// ---- props
export const snowflake = (k: K, cx: number, cy: number, r: number, seed = 70, p = 1) => { for (let i = 0; i < 3; i++) { const a = i * 60 * D; pen(k, [[cx - Math.sin(a) * r, cy - Math.cos(a) * r], [cx + Math.sin(a) * r, cy + Math.cos(a) * r]], 5, seed + i, BLUE, p); } };
export const musicNote = (k: K, cx: number, cy: number, seed = 90, p = 1) => { pen(k, [[cx, cy], [cx, cy - 120], [cx + 70, cy - 138], [cx + 70, cy - 20]], 6, seed, PURPLE, p); circle(k, cx - 18, cy + 4, 26, 18, 6, seed + 1, PURPLE, p); circle(k, cx + 52, cy - 14, 26, 18, 6, seed + 2, PURPLE, p); };
export const check = (k: K, x: number, y: number, s = 1, p = 1) => pen(k, [[x, y], [x + 70 * s, y + 80 * s], [x + 230 * s, y - 60 * s]], 12, 220, GREEN, p);
export const spiral = (k: K, cx: number, cy: number, t: number, color = "#f59e0b", seed = 200, p = 1) => pen(k, Array.from({ length: 11 }, (_, j) => [cx + Math.cos(j * 0.8 + t * 4) * (6 + j * 2.4), cy + Math.sin(j * 0.8 + t * 4) * (6 + j * 2.4)] as P), 4, seed, color, p);
export const groundLine = (k: K, y: number, p = 1, seed = 900) => pen(k, [[90, y], [990, y]], 5, seed, INK, p, 0.7);

export type FigureOpts = { fur?: number; up?: number; shake?: number; seed?: number };
/** Draw a stickman with its hip at (x, y), scale s (1.9 ~ 870 px tall). `fur` 0..1 adds fur ticks; `up` 0..1 makes them stand. Returns the hands and head for props. */
export const stickFigure = (k: K, x: number, y: number, s: number, pose: Pose, o: FigureOpts = {}) => {
  const sd = o.seed ?? 1, hx = x + (o.shake ?? 0), lean = pose.lean * D, up: P = [Math.sin(lean), -Math.cos(lean)];
  const hip: P = [hx, y], neck: P = [hip[0] + up[0] * 150 * s, hip[1] + up[1] * 150 * s];
  const head: P = [neck[0] + up[0] * 56 * s, neck[1] + up[1] * 56 * s], sh: P = [neck[0] - up[0] * 16 * s, neck[1] - up[1] * 16 * s];
  const along = (a: P, b: P, w: number, kk: number) => {
    pen(k, [a, b], w, sd + kk);
    if (o.fur) {
      const L = Math.hypot(b[0] - a[0], b[1] - a[1]), ux = (b[0] - a[0]) / L, uy = (b[1] - a[1]) / L, n = Math.max(2, Math.floor(L / (24 * s)));
      for (let i = 1; i < n; i++) for (const side of [-1, 1]) {
        const px = a[0] + ux * L * (i / n), py = a[1] + uy * L * (i / n), phi = (1 - (o.up ?? 0)) * 1.15, len = 26 * s * o.fur * (0.8 + 0.4 * ((i * 7 + side * 3 + kk) % 5) / 5), nx = -uy * side, ny = ux * side;
        pen(k, [[px, py], [px + (nx * Math.cos(phi) + ux * Math.sin(phi)) * len, py + (ny * Math.cos(phi) + uy * Math.sin(phi)) * len]], 3.4, sd + kk * 20 + i + (side > 0 ? 50 : 0), BROWN, 1, 0.9);
      }
    }
  };
  const leg = (hipP: P, a1: number, a2: number, kk: number) => {
    const kn: P = [hipP[0] + dir(a1)[0] * 105 * s, hipP[1] + dir(a1)[1] * 105 * s], ft: P = [kn[0] + dir(a2)[0] * 100 * s, kn[1] + dir(a2)[1] * 100 * s];
    along(hipP, kn, 11, kk); along(kn, ft, 11, kk + 1); pen(k, [ft, [ft[0] + (kk % 2 ? 34 : -34) * s, ft[1]]], 11, sd + kk + 9);
  };
  leg(hip, pose.l[0], pose.l[1], 1); leg(hip, pose.l[2], pose.l[3], 3);
  along(hip, neck, 12, 5);
  const arm = (a1: number, a2: number, kk: number): P => {
    const el: P = [sh[0] + dir(a1)[0] * 88 * s, sh[1] + dir(a1)[1] * 88 * s], hd: P = [el[0] + dir(a2)[0] * 82 * s, el[1] + dir(a2)[1] * 82 * s];
    along(sh, el, 10.5, kk); along(el, hd, 10.5, kk + 1); oval(k, hd[0], hd[1], 11 * s, 8 * s); return hd;
  };
  const hl = arm(pose.a[0], pose.a[1], 7), hr = arm(pose.a[2], pose.a[3], 9);
  const tl = pose.tilt * D, hc = (px: number, py: number): P => { const dx = px - head[0], dy = py - head[1]; return [head[0] + dx * Math.cos(tl) - dy * Math.sin(tl), head[1] + dx * Math.sin(tl) + dy * Math.cos(tl)]; };
  circle(k, head[0], head[1], 58 * s, 58 * s, 9.5, sd + 11);
  if (o.fur) for (let i = 0; i < 9; i++) { const a = (-150 + i * 37.5) * D, r2 = (58 + 20 * o.fur) * s * (1 + 0.5 * (o.up ?? 0)); pen(k, [[head[0] + Math.cos(a) * 58 * s, head[1] + Math.sin(a) * 58 * s], [head[0] + Math.cos(a) * r2, head[1] + Math.sin(a) * r2]], 3.4, sd + 30 + i, BROWN, 1, 0.9); }
  const E = (dx: number) => hc(head[0] + dx * s, head[1] - 6 * s), eyeL = E(-20), eyeR = E(20);
  if (pose.eyes === "dots") { oval(k, eyeL[0], eyeL[1], 7 * s, 11 * s); oval(k, eyeR[0], eyeR[1], 7 * s, 11 * s); }
  else if (pose.eyes === "wide") { for (const e of [eyeL, eyeR]) { circle(k, e[0], e[1], 13 * s, 15 * s, 4, sd + 40 + e[0]); oval(k, e[0], e[1] + 1, 6 * s, 8 * s); } }
  else { pen(k, [[eyeL[0] - 12 * s, eyeL[1] - 8 * s], [eyeL[0] + 6 * s, eyeL[1]], [eyeL[0] - 12 * s, eyeL[1] + 8 * s]], 5, sd + 44); pen(k, [[eyeR[0] + 12 * s, eyeR[1] - 8 * s], [eyeR[0] - 6 * s, eyeR[1]], [eyeR[0] + 12 * s, eyeR[1] + 8 * s]], 5, sd + 45); }
  const bw = pose.brow, by = -30 * s;
  const bro = (side: number): P[] => { const inner = bw === "worried" ? -9 : bw === "angry" ? 9 : bw === "up" ? -4 : 0, outer = bw === "worried" ? 5 : bw === "angry" ? -5 : bw === "up" ? -9 : 0; return [hc(head[0] + side * 36 * s, head[1] + by + outer * s), hc(head[0] + side * 8 * s, head[1] + by + inner * s)]; };
  pen(k, bro(-1), 5, sd + 46); pen(k, bro(1), 5, sd + 47);
  const my = head[1] + 28 * s;
  if (pose.mouth === "flat") pen(k, [hc(head[0] - 18 * s, my), hc(head[0] + 18 * s, my)], 5, sd + 48);
  else if (pose.mouth === "smile") pen(k, Array.from({ length: 9 }, (_, i) => hc(head[0] - 24 * s + i * 6 * s, my - 4 * s + Math.sin((i / 8) * Math.PI) * 14 * s)), 5, sd + 48);
  else if (pose.mouth === "open") { circle(k, head[0], my + 4 * s, 24 * s, 20 * s, 5, sd + 48); oval(k, head[0], my + 10 * s, 18 * s, 11 * s, INK); }
  else if (pose.mouth === "o") circle(k, head[0], my + 4 * s, 12 * s, 14 * s, 5, sd + 48);
  else pen(k, Array.from({ length: 9 }, (_, i) => hc(head[0] - 24 * s + i * 6 * s, my + (i % 2 ? -5 : 5) * s)), 5, sd + 48);
  return { hl, hr, head, hip };
};

// ---- added 4 Dec 2026 (music chills film): listening poses and music/brain props
POSES.listen = { a: [-100, 154, 100, -154], l: [-4, -1, 4, 1], lean: 0, tilt: 6, eyes: "closed", mouth: "smile", brow: "up" };   // hands to the headphones
POSES.think = { a: [-14, -8, 100, 150], l: [-5, -2, 5, 2], lean: 2, tilt: -8, eyes: "dots", mouth: "flat", brow: "worried" };    // hand to the chin
export const headphones = (k: K, cx: number, cy: number, r: number, seed = 300, p = 1) => { pen(k, Array.from({ length: 17 }, (_, i) => { const a = Math.PI + (i / 16) * Math.PI; return [cx + Math.cos(a) * r * 1.22, cy + Math.sin(a) * r * 1.22] as P; }), 12, seed, "#334155", p); circle(k, cx - r * 1.22, cy + 6, 22, 36, 8, seed + 1, "#334155", p); circle(k, cx + r * 1.22, cy + 6, 22, 36, 8, seed + 2, "#334155", p); };
/** zig-zag shiver lines beside a body part */
export const shiver = (k: K, x: number, y: number, t: number, color = BLUE, n = 3, seed = 320) => { for (let i = 0; i < n; i++) pen(k, Array.from({ length: 7 }, (_, j) => [x + (j % 2 ? 9 : -9) + Math.sin(t * 30 + i) * 3, y + i * 34 + j * 9] as P), 4, seed + i, color); };
/** a line chart that draws on: pts in design units, progress 0..1 */
export const lineChart = (k: K, pts: P[], color: string, p: number, seed = 340) => pen(k, pts, 9, seed, color, p);
export const questionMark = (k: K, x: number, y: number, s = 1, color = INK, p = 1, seed = 360) => { pen(k, [[x - 50 * s, y - 60 * s], [x - 40 * s, y - 100 * s], [x, y - 115 * s], [x + 45 * s, y - 95 * s], [x + 45 * s, y - 50 * s], [x, y - 15 * s], [x, y + 20 * s]], 9, seed, color, p); pen(k, [[x, y + 55 * s], [x + 1, y + 58 * s]], 12, seed + 1, color, p); };
