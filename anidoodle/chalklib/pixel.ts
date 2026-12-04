// PIXEL GRID · library for look "custom" films: a 108 x 192 grid drawn at 10x (crisp), a 3 x 5 bitmap font, discs, lines and a stable hash for dither/stars.
// Use: const P = pixelKit(k); P.rect(...); P.text("HELLO", 54, 10, "#ffd23f", 3). Add new glyphs / sprites here when a film needs them.
import type { K } from "./chalk";
export const S = 10, GW = 108, GH = 192;
export const PIXPAL = { night: "#1b1f3b", night2: "#262b54", snow: "#e8f1ff", skin: "#f2b88c", skin2: "#c98860", red: "#d9483b", yellow: "#ffd23f", green: "#3fbf6f", blue: "#4aa3ff", ink: "#120f1c", warm: "#ffc861", ground: "#2e3566", white: "#ffffff" };
const GL: Record<string, string> = {
  A: "010101111101101", B: "110101110101110", C: "011100100100011", D: "110101101101110", E: "111100110100111", F: "111100110100100", G: "011100101101011",
  H: "101101111101101", I: "111010010010111", J: "001001001101010", K: "101101110101101", L: "100100100100111", M: "101111111101101", N: "110101101101101",
  O: "010101101101010", P: "110101110100100", Q: "010101101111011", R: "110101110101101", S: "011100010001110", T: "111010010010010", U: "101101101101111",
  V: "101101101101010", W: "101101111111101", X: "101101010101101", Y: "101101010010010", Z: "111001010100111", "?": "110001010000010", "!": "010010010000010",
  ":": "000010000010000", "=": "000111000111000", " ": "000000000000000",
};
export const hash = (a: number, b = 0) => { let h = (a * 374761393 + b * 668265263) | 0; h = (h ^ (h >>> 13)) * 1274126177; return ((h ^ (h >>> 16)) >>> 0) / 4294967295; };
export const pixelKit = (k: K) => {
  const ctx = k.ctx; ctx.imageSmoothingEnabled = false;
  const rect = (x: number, y: number, w: number, h: number, c: string) => { ctx.fillStyle = c; ctx.fillRect(Math.round(x) * S, Math.round(y) * S, w * S, h * S); };
  const disc = (cx: number, cy: number, r: number, c: string) => { for (let y = -r; y <= r; y++) for (let x = -r; x <= r; x++) if (x * x + y * y <= r * r + r * 0.6) rect(cx + x, cy + y, 1, 1, c); };
  const line = (x0: number, y0: number, x1: number, y1: number, c: string, th = 1) => { const n = Math.max(Math.abs(x1 - x0), Math.abs(y1 - y0), 1); for (let i = 0; i <= n; i++) rect(x0 + ((x1 - x0) * i) / n, y0 + ((y1 - y0) * i) / n, th, th, c); };
  /** Latin pixel text (A-Z ? ! : =). For Hindi use k.text (Devanagari) instead: the 3x5 font has no Devanagari. */
  const text = (s: string, cx: number, y: number, c: string, sc = 2, shadow = true) => {
    const w = s.length * 4 * sc - sc; let x = cx - Math.round(w / 2);
    for (const ch of s.toUpperCase()) { const gl = GL[ch] ?? GL[" "]; for (let i = 0; i < 15; i++) if (gl[i] === "1") { const gx = x + (i % 3) * sc, gy = y + Math.floor(i / 3) * sc; if (shadow) rect(gx + 1, gy + 1, sc, sc, PIXPAL.ink); rect(gx, gy, sc, sc, c); } x += 4 * sc; }
  };
  return { rect, disc, line, text, hash, two: Math.floor(k.f / 4) * 4 / k.timing.fps };   // `two`: time stepped "on twos" for chunky animation
};

// ---- added 4 Dec 2026 (bull and the red cape film): bilingual pixel label, bull sprite, cape/flag, eye, speech bubble
type Kit = ReturnType<typeof pixelKit>;
/** Label centred at grid x `cx`, row `y`: pass k.L("ENGLISH", "हिन्दी"). English is set in the pixel font, Hindi (Devanagari) via k.text. p 0..1 reveals it. */
export const pixLabel = (k: K, P: Kit, s: string, cx: number, y: number, color: string, sc = 2, p = 1) => {
  if (p <= 0) return;
  if (k.lang === "en") { if (p > 0.05) P.text(s.slice(0, Math.max(1, Math.ceil(s.length * p))).padEnd(s.length, " "), cx, y, color, sc); }
  else k.text(s, cx * S, y * S, { cap: sc * 30, c: color, p, align: "center", seed: 7 });
};
/** A pixel bull facing right (dir 1) or left (-1). `charge` 0..1 leans it forward; `steam` puffs from the nose. */
export const bullSprite = (P: Kit, x: number, y: number, dir: 1 | -1, f: number, charge = 0, steam = false) => {
  const X = (dx: number, w = 1) => (dir === 1 ? x + dx : x - dx - w + 1), run = charge > 0 ? Math.floor(f / 3) % 2 : 0;
  P.rect(X(0, 30), y, 30, 14, "#7a4a1e"); P.rect(X(0, 30), y, 30, 2, "#9c6430"); P.rect(X(2, 8), y + 3, 8, 6, "#5e3c1a");                // body, hump, patch
  P.rect(X(26, 14), y - 3 + (charge > 0.5 ? 2 : 0), 14, 12, "#7a4a1e"); P.rect(X(38, 3), y + 4, 3, 4, "#d9a0a0");                       // head, muzzle
  P.rect(X(30, 2), y - 7, 2, 4, "#f4f0e6"); P.rect(X(36, 2), y - 7, 2, 4, "#f4f0e6"); P.rect(X(33, 2), y - 1, 2, 2, "#120f1c");             // horns, eye
  for (const lx of [2, 7, 20, 25]) P.rect(X(lx + (run && lx > 10 ? 2 : 0), 3), y + 14, 3, 8 - (run && lx < 10 ? 2 : 0), "#5e3c1a");           // legs
  P.rect(X(-3, 3), y + 1, 3, 10, "#5e3c1a");                                                                                            // tail
  if (steam && Math.floor(f / 6) % 2) { P.rect(X(42, 2), y + 3, 2, 2, "#e8f1ff"); P.rect(X(45, 2), y + 1, 2, 2, "#e8f1ff"); }
};
/** A waving cape/flag on a pole: w x h grid cells, colour c, wave amplitude amp (0 = hanging still). */
export const capeFlag = (P: Kit, x: number, y: number, w: number, h: number, c: string, f: number, amp: number) => {
  P.rect(x, y - 2, 1, h + 14, "#c9a46a");
  for (let i = 0; i < w; i++) { const dy = Math.round(Math.sin(f / 5 + i * 0.6) * amp * (i / w)); P.rect(x + 1 + i, y + dy, 1, h, c); if (i % 3 === 0) P.rect(x + 1 + i, y + dy + h - 1, 1, 1, "#00000040"); }
};
export const eyeIcon = (P: Kit, x: number, y: number, tint = "#ffffff") => { P.rect(x, y + 2, 14, 6, tint); P.rect(x + 2, y, 10, 10, tint); P.rect(x + 5, y + 2, 4, 6, "#4aa3ff"); P.rect(x + 6, y + 3, 2, 3, "#120f1c"); };
export const bubble = (P: Kit, x: number, y: number, w: number, h: number) => { P.rect(x, y, w, h, "#f4f0e6"); P.rect(x + 2, y + h, 3, 2, "#f4f0e6"); P.rect(x + 1, y + h + 2, 2, 2, "#f4f0e6"); };
