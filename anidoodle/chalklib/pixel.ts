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
