// CHALKBOARD · shared helpers for every CuriousLoop anidoodle film (owner request, 3 Dec 2026).
// Engine and chalk style: github.com/alexgreensh/anidoodle (Apache-2.0), pinned in anidoodle/ENGINE_PIN. A film is ONE pure function of the frame
// number: `chalkFilm(timing, (k) => { ... })`. `timing.json` is written by the pipeline from the real narration (shorts/anidoodle/build.py), so the picture follows the voice.
//
// Layout (design units 1080 x 1920, y down): the ART ZONE is x 70..1010, y 110..1540. The bottom 380 px belong to the burned-in captions - keep art out of them.
// Every mark: `k.line / k.ellipse / k.rect / k.arrow / k.scumble / k.text / k.dot ...` with a progress `p` (0..1) from `k.p(scene, fromSec, toSec)` = seconds INTO that scene.
import { Gfx, rng, type Ctx, type Env, type Medium, type P } from "../core";
import type { Film } from "../film";
import { letter } from "../drafting";

export type Timing = { fps: number; total: number; lang: "en" | "hi"; scenes: { start: number; end: number; text: string; outro?: boolean }[] };
export const W = 1080, H = 1920;
export const COL = { chalk: "#f4f0e6", yellow: "#f6e6a4", blue: "#a9d3e8", pink: "#f3a6bd", green: "#b9dfb0", orange: "#f2c08a", skin: "#d9b48f" };
const CHALK_M: Medium = { nib: 2.1, taper: 0.55, pressure: 0.95, retrace: true, wobble: 1.4, rough: 1.2 };
const clamp01 = (x: number) => Math.max(0, Math.min(1, x));
const ease = (x: number) => { x = clamp01(x); return x * x * (3 - 2 * x); };

export type MarkOpts = { c?: string; w?: number; p?: number; op?: number; seed?: number };
export type TextOpts = { cap?: number; c?: string; p?: number; align?: "left" | "center"; seed?: number };

export class K {
  readonly lang: "en" | "hi";
  readonly t: number;                       // seconds into the film
  opMul = 1;                                // set by scoped(): fades a finished scene's marks out
  constructor(public g: Gfx, public ctx: Ctx, public f: number, public timing: Timing) { this.lang = timing.lang; this.t = f / timing.fps; }
  L = (en: string, hi: string) => (this.lang === "hi" ? hi : en);
  /** [start, end] seconds of narration scene i (0-based). */
  scene = (i: number): [number, number] => { const s = this.timing.scenes[Math.min(i, this.timing.scenes.length - 1)]; return [s.start, s.end]; };
  /** progress 0..1 of a mark that is drawn between `a` and `b` seconds INTO scene i. */
  p = (i: number, a: number, b: number) => clamp01((this.t - (this.scene(i)[0] + a)) / Math.max(0.05, b - a));
  /** progress between two absolute times (seconds). */
  pa = (a: number, b: number) => clamp01((this.t - a) / Math.max(0.05, b - a));
  /** 0 before scene i, 1 from its start (a hard switch for things that appear with a scene). */
  on = (i: number) => (this.t >= this.scene(i)[0] ? 1 : 0);
  /** true while scene i is being spoken. */
  during = (i: number) => this.t >= this.scene(i)[0] && this.t < this.scene(i)[1];
  ease = ease;
  rng = rng;
  /** Draw the marks of scene i only while it is on the board: they are rubbed out (faded) over 0.35 s after the scene ends. Everything outside scoped() stays on the board. */
  scoped(i: number, fn: () => void) {
    const [a, b] = this.scene(i);
    if (this.t < a - 0.02 || this.t > b + 0.4) return;
    this.opMul = 1 - ease((this.t - b) / 0.35);
    try { fn(); } finally { this.opMul = 1; }
  }

  private chalkWrap(draw: (dust: boolean) => void, dust = 0.2) {
    this.g.group("plain", () => draw(true), { blur: 3.2, alpha: dust });
    this.g.group("plain", () => draw(false), { textures: ["pencilTooth", "risoSpeck"] });
  }
  /** A chalk polyline (smoothed, with dust), drawn on as p goes 0 -> 1. */
  line(pts: P[], o: MarkOpts = {}) {
    const { c = COL.chalk, w = 7, p = 1, op = 0.92, seed = 1 } = o;
    if (p <= 0) return;
    this.chalkWrap((dust) => this.g.pen(pts, { w: dust ? w * 2.6 : w, color: c, seed, wobble: 1, boil: 0, opacity: op * this.opMul, retrace: !dust, taper: 1, progress: p }));
  }
  ellipse(cx: number, cy: number, rx: number, ry: number, o: MarkOpts & { rot?: number } = {}) {
    const n = 28, rot = o.rot ?? 0;
    const pts: P[] = Array.from({ length: n + 1 }, (_, i) => { const a = (i / n) * Math.PI * 2, x = Math.cos(a) * rx, y = Math.sin(a) * ry; return [cx + x * Math.cos(rot) - y * Math.sin(rot), cy + x * Math.sin(rot) + y * Math.cos(rot)] as P; });
    this.line(pts, o);
  }
  rect(x: number, y: number, w: number, h: number, o: MarkOpts = {}) { this.line([[x, y], [x + w, y + 1], [x + w, y + h], [x, y + h - 1], [x, y]], o); }
  arrow(a: P, b: P, o: MarkOpts = {}) {
    const dx = b[0] - a[0], dy = b[1] - a[1], L = Math.hypot(dx, dy) || 1, ux = dx / L, uy = dy / L, p = o.p ?? 1;
    this.line([a, [(a[0] + b[0]) / 2 + uy * 10, (a[1] + b[1]) / 2 - ux * 10], b], { ...o, p: Math.min(1, p * 1.25) });
    if (p > 0.8) { const q = clamp01((p - 0.8) / 0.2); for (const s of [-1, 1]) this.line([b, [b[0] - ux * 34 + -uy * 20 * s, b[1] - uy * 34 + ux * 20 * s]], { ...o, p: q, seed: (o.seed ?? 1) + 5 + s }); }
  }
  /** Side-of-the-chalk fill: horizontal drags clipped to a polygon, laid from top to bottom as p goes 0 -> 1. */
  scumble(poly: P[], o: { c?: string; alpha?: number; gap?: number; w?: number; p?: number; angle?: number; seed?: number } = {}) {
    const { c = COL.chalk, alpha = 0.35, gap = 13, w = 8, p = 1, angle = 0, seed = 3 } = o;
    if (p <= 0) return;
    const xs = poly.map((q) => q[0]), ys = poly.map((q) => q[1]), x0 = Math.min(...xs), x1 = Math.max(...xs), y0 = Math.min(...ys), y1 = Math.max(...ys), r = rng(seed);
    this.g.group("plain", () => {
      const ctx = this.g.cur; ctx.save(); ctx.beginPath(); poly.forEach(([x, y], i) => (i ? ctx.lineTo(x, y) : ctx.moveTo(x, y))); ctx.closePath(); ctx.clip();
      ctx.lineCap = "round"; ctx.strokeStyle = c; ctx.lineWidth = w;
      const rows = Math.ceil((y1 - y0 + 60) / gap), upto = rows * p;
      for (let i = 0; i < rows; i++) {
        if (i > upto) break;
        ctx.globalAlpha = alpha * this.opMul * (0.85 + r() * 0.3); const y = y0 - 30 + i * gap, sk = Math.tan(angle) * (y1 - y0);
        ctx.beginPath(); ctx.moveTo(x0 - 20 - sk / 2 + r() * 10, y + r() * 3); ctx.lineTo(x1 + 20 + sk / 2 - r() * 10, y + sk + r() * 3); ctx.stroke();
      }
      ctx.restore(); this.g.touch(x0 - 20, y0 - 30, x1 + 20, y1 + 30);
    }, { textures: ["pencilTooth"] });
  }
  /** A chalk dot / small filled mark. */
  dot(x: number, y: number, o: MarkOpts & { r?: number } = {}) {
    const { c = COL.chalk, p = 1, op = 0.9, seed = 1, r = 9 } = o;
    if (p <= 0) return;
    this.chalkWrap((dust) => this.g.pen([[x - r * 0.4, y], [x + r * 0.4, y + 1]], { w: dust ? r * 3 : r * 1.7, color: c, seed, wobble: 0.5, boil: 0, opacity: op * this.opMul * clamp01(p * 3), retrace: false, taper: 0 }));
  }
  /** Lettering. English uses the engine's chalk letters; Hindi (Devanagari) is set in Noto Sans Devanagari with the same chalk dust. `s` = k.L(en, hi). */
  text(s: string, x: number, y: number, o: TextOpts = {}) {
    const { cap = 44, c = COL.chalk, p = 1, align = "left", seed = 1 } = o;
    if (p <= 0 || !s) return;
    if (this.lang === "en") {
      this.chalkWrap((dust) => { if (!dust) letter(this.g, s.toUpperCase(), x, y, { cap, color: c, seed, align, progress: p, opacity: 0.95 * this.opMul }); }, 0);
      this.g.group("plain", () => letter(this.g, s.toUpperCase(), x, y, { cap, color: c, seed, align, progress: p, opacity: 0.35 * this.opMul }), { blur: 2.6 });
      return;
    }
    const draw = (dust: boolean) => {
      const ctx = this.g.cur, px = cap * 1.55; ctx.save();
      ctx.font = `600 ${px}px "Noto Sans Devanagari", "Noto Sans", sans-serif`; ctx.textBaseline = "alphabetic";
      const wd = ctx.measureText(s).width, x0 = align === "center" ? x - wd / 2 : x;
      ctx.beginPath(); ctx.rect(x0 - 20, y - px * 1.3, wd * p + 40 * (p >= 1 ? 1 : 0) + 4, px * 2.2); ctx.clip();
      ctx.fillStyle = c; ctx.globalAlpha = (dust ? 0.3 : 0.94) * this.opMul; if (dust) ctx.filter = "blur(2.5px)";
      ctx.fillText(s, x0, y + cap * 0.95); ctx.restore(); this.g.touch(x0 - 20, y - px, x0 + wd + 20, y + px);
    };
    this.g.group("plain", () => draw(true), { blur: 0 });
    this.g.group("plain", () => draw(false), { textures: ["pencilTooth", "risoSpeck"] });
  }
  /** A chalk heart (outlined), centred. */
  heart(cx: number, cy: number, s: number, o: MarkOpts = {}) {
    const pts: P[] = Array.from({ length: 41 }, (_, i) => { const a = (i / 40) * Math.PI * 2, x = 16 * Math.sin(a) ** 3, y = -(13 * Math.cos(a) - 5 * Math.cos(2 * a) - 2 * Math.cos(3 * a) - Math.cos(4 * a)); return [cx + x * s, cy + y * s] as P; });
    this.line(pts, { c: COL.pink, ...o });
  }
  /** A chalk sun: circle + rays. */
  sun(cx: number, cy: number, r: number, o: MarkOpts = {}) {
    const p = o.p ?? 1;
    this.ellipse(cx, cy, r, r, { c: COL.yellow, ...o, p: Math.min(1, p * 1.6) });
    for (let i = 0; i < 12; i++) { const a = (i / 12) * Math.PI * 2; this.line([[cx + Math.cos(a) * r * 1.35, cy + Math.sin(a) * r * 1.35], [cx + Math.cos(a) * r * 1.8, cy + Math.sin(a) * r * 1.8]], { c: COL.yellow, ...o, p: clamp01(p * 2 - 0.6), seed: (o.seed ?? 1) + i }); }
  }
  /** A smoothed curve through the points (alias of line; the pen smooths). */
  curve(pts: P[], o: MarkOpts = {}) { this.line(pts, o); }
}

const wipeGhosts = (g: Gfx, f: number, fps: number) => {
  const wipe = 1 - clamp01(f / (0.9 * fps)), r = rng(5);
  g.group("plain", () => {
    for (let i = 0; i < 14; i++) {
      const cx = 100 + r() * 880, cy = 120 + r() * 1650, rr = 120 + r() * 220, a0 = r() * 6, pts: P[] = [];
      for (let q = 0; q <= 12; q++) { const a = a0 + (q / 12) * 2.2; pts.push([cx + Math.cos(a) * rr, cy + Math.sin(a) * rr * 0.5]); }
      g.pen(pts, { w: 46, color: COL.chalk, seed: 200 + i, wobble: 0.6, boil: 0, opacity: 0.05 + 0.05 * wipe, retrace: false });
    }
  }, { blur: 10 });
};

const outro = (k: K, i: number) => {
  const c = COL;
  k.text(k.L("Thanks for watching!", "देखने के लिए धन्यवाद!"), 540, 420, { cap: 64, c: c.chalk, p: k.p(i, 0.1, 1.2), align: "center", seed: 61 });
  k.line([[160, 520], [540, 530], [920, 518]], { c: c.yellow, w: 6, p: k.p(i, 1.2, 1.6), seed: 62 });
  k.heart(260, 800, 9, { w: 7, p: k.p(i, 1.6, 2.3), seed: 63 });
  k.text(k.L("LIKE", "लाइक"), 260, 960, { cap: 40, c: c.pink, p: k.p(i, 2.0, 2.6), align: "center", seed: 64 });
  k.arrow([520, 760], [650, 700], { c: c.blue, w: 8, p: k.p(i, 2.4, 3.0), seed: 65 });
  k.text(k.L("SHARE", "शेयर"), 560, 960, { cap: 40, c: c.blue, p: k.p(i, 2.8, 3.4), align: "center", seed: 66 });
  k.rect(740, 740, 250, 110, { c: c.yellow, w: 7, p: k.p(i, 3.2, 3.8), seed: 67 });
  k.text(k.L("SUBSCRIBE", "सब्सक्राइब"), 865, 960, { cap: 34, c: c.yellow, p: k.p(i, 3.6, 4.2), align: "center", seed: 68 });
};

/** Build the Film. `draw` is called once per frame with the toolkit `k`; the last timing scene flagged `outro` is drawn by the library. */
export type FilmOpts = { look?: "chalk" | "custom" };
/** look "chalk" (default): the slate board is painted for you. look "custom": the board is NOT painted - the film paints its own world (paper, pixel grid, brush strokes ...) with k.g / k.ctx;
 *  the closing-line outro is still the library's board. Library looks to reuse: stick.ts (stickman cast), pixel.ts (pixel grid + font), paint.ts (brush-stroke painting). */
export const chalkFilm = (timing: Timing, draw: (k: K) => void, title = "chalk", opts: FilmOpts = {}): Film => {
  const N = Math.ceil(timing.total * timing.fps);
  const frameFn = (ctx: Ctx, f: number, env: Env) => {
    const g = new Gfx(ctx, env, 0, CHALK_M);
    ctx.setTransform(env.scale, 0, 0, env.scale, 0, 0);
    const k = new K(g, ctx, f, timing);
    const oi = timing.scenes.findIndex((s) => s.outro);
    const isOutro = oi >= 0 && k.t >= timing.scenes[oi].start;
    if (opts.look !== "custom" || isOutro) {
      const gr = ctx.createRadialGradient(540, 900, 80, 540, 900, 1300);
      gr.addColorStop(0, "#35493f"); gr.addColorStop(0.62, "#27352f"); gr.addColorStop(1, "#1b2622");
      ctx.fillStyle = gr; ctx.fillRect(0, 0, W, H);
      g.paper("coldpress", 0.3);
      wipeGhosts(g, f, timing.fps);
    }
    if (isOutro) { outro(k, oi); return; }
    draw(k);
  };
  return { meta: { title, W, H, fps: timing.fps, bpm: 120, durationFrames: N }, assets: { images: {} }, shots: [{ id: "board", start: 0, end: N, draw: (ctx, local, env) => frameFn(ctx, local, env) }] };
};
