// CHALK FIGURES · reusable chalk-drawn characters and props for chalkboard films (CLAUDE.md rule 29: the library grows with every video).
// Every figure is drawn with the chalk toolkit (k.line / k.ellipse / k.dot / k.scumble), so it looks like the rest of the board. Add new figures and props here
// (and list them in anidoodle/LIBRARY.md) whenever a film needs one that does not exist yet.
import { COL, type K } from "./chalk";
type Pt = [number, number];

/** A chalk bull at (x, y), facing left (dir -1) or right (1). p draws it on, lean 0..1 leans it into a charge (legs run, dust kicks up), steam puffs from the nose. */
export const chalkBull = (k: K, x: number, y: number, dir: 1 | -1, p: number, lean = 0, steam = false, c = COL.orange) => {
  const S = 1.5, X = (dx: number) => x + dir * dx * S, Y = (dy: number) => y + dy * S, t = k.t, run = lean > 0 ? Math.sin(t * 16) : 0;
  const body: Pt[] = Array.from({ length: 22 }, (_, i) => { const a = (i / 21) * Math.PI * 2; return [X(Math.cos(a) * 170), Y(Math.sin(a) * 92)] as Pt; });
  k.scumble(body, { c, alpha: 0.28, gap: 14, w: 12, p: Math.min(1, p * 1.2), seed: 11 });                                                              // shaded body
  k.ellipse(X(0), Y(0), 170 * S, 92 * S, { c, w: 9, p: Math.min(1, p * 1.5), seed: 11 });                                                              // body outline
  k.line([[X(-60), Y(-85)], [X(-10), Y(-125)], [X(60), Y(-95)]], { c, w: 9, p, seed: 19 });                                                            // shoulder hump
  const head: Pt[] = [[X(120), Y(-60)], [X(185 + lean * 15), Y(-72 + lean * 20)], [X(240 + lean * 15), Y(-32 + lean * 25)], [X(245 + lean * 15), Y(18)], [X(190), Y(28)], [X(130), Y(10)]];
  k.scumble(head, { c, alpha: 0.3, gap: 12, w: 10, p, seed: 21 }); k.line([...head, head[0]], { c, w: 9, p, seed: 12 });                              // head
  k.ellipse(X(238 + lean * 15), Y(2 + lean * 12), 28, 20, { c: COL.pink, w: 6, p, seed: 22 }); k.dot(X(232 + lean * 15), Y(2 + lean * 12), { c: COL.chalk, r: 5, p, seed: 23 }); // snout + nostril
  k.line([[X(148), Y(-72)], [X(128), Y(-135)], [X(178), Y(-114)]], { c: COL.chalk, w: 9, p, seed: 13 });                                                // horns
  k.line([[X(206), Y(-82)], [X(224), Y(-142)], [X(252), Y(-104)]], { c: COL.chalk, w: 9, p, seed: 14 });
  k.line([[X(130), Y(-55)], [X(100), Y(-75)], [X(108), Y(-40)]], { c, w: 7, p, seed: 24 });                                                              // ear
  k.ellipse(X(196), Y(-34), 13, 11, { c: COL.chalk, w: 5, p, seed: 25 }); k.dot(X(198), Y(-33), { c: "#1b2622", r: 6, p, seed: 15 }); k.line([[X(176), Y(-56)], [X(212), Y(-50)]], { c, w: 7, p, seed: 26 }); // eye + angry brow
  for (const [lx, ph] of [[-105, 0], [-50, 2], [60, 1], [110, 3]] as [number, number][]) {
    const sw = run * 24 * Math.sin(ph + t * 16), hy = 190 - (lean > 0 ? 14 * Math.abs(Math.sin(t * 16 + ph)) : 0);
    k.line([[X(lx), Y(80)], [X(lx + sw / S), Y(hy)]], { c, w: 11, p, seed: 20 + lx }); k.line([[X(lx - 16 + sw / S), Y(hy)], [X(lx + 14 + sw / S), Y(hy)]], { c: COL.chalk, w: 9, p, seed: 40 + lx });   // legs + hooves
  }
  k.line([[X(-168), Y(-20)], [X(-225), Y(25)], [X(-212), Y(95)]], { c, w: 8, p, seed: 16 }); k.dot(X(-212), Y(100), { c: COL.chalk, r: 13, p, seed: 27 });  // tail + tuft
  if (lean > 0.3) for (let i = 0; i < 4; i++) k.dot(X(-190 - i * 30 - (t * 220 % 60)), Y(190 - (i % 2) * 14), { c: COL.chalk, r: 7 - i, op: 0.4, p: 1, seed: 50 + i });          // kicked-up dust
  if (steam && Math.floor(t * 3) % 2) { k.line([[X(262), Y(-12)], [X(300), Y(-34)]], { c: COL.blue, w: 6, p: 1, seed: 17 }); k.line([[X(258), Y(14)], [X(305), Y(10)]], { c: COL.blue, w: 6, p: 1, seed: 18 }); }
};

/** A waving cape or flag on a pole: top-left at (x, y), size w x h, colour c, wave amplitude amp (0 = hangs still), p draws it on. */
export const chalkCape = (k: K, x: number, y: number, w: number, h: number, c: string, p: number, amp: number, seed = 30) => {
  const t = k.t;
  k.line([[x, y - 30], [x, y + h + 120]], { c: COL.chalk, w: 7, p, seed });
  const top: Pt[] = Array.from({ length: 9 }, (_, i) => [x + (w * i) / 8, y + Math.sin(t * 5 + i * 0.7) * amp * (i / 8)] as Pt), bot: Pt[] = top.map(([px, py]) => [px, py + h] as Pt);
  k.line(top, { c, w: 7, p, seed: seed + 1 }); k.line(bot, { c, w: 7, p, seed: seed + 2 }); k.line([top[8], bot[8]], { c, w: 7, p, seed: seed + 3 });
  k.scumble([...top, ...bot.slice().reverse()], { c, alpha: 0.5, gap: 12, p, seed: seed + 4 });
  for (let i = 2; i < 8; i += 2) k.line([top[i], [top[i][0] + Math.sin(t * 4 + i) * 6, top[i][1] + h]], { c: COL.chalk, w: 3, op: 0.4, p, seed: seed + 10 + i });   // folds
};

// ---- added 5 Dec 2026 (Mars sky film and baby memory film)
/** A chalk planet/disc with a shaded fill and an optional ring of light rays (sun). */
export const chalkPlanet = (k: K, cx: number, cy: number, r: number, c: string, p: number, o: { rays?: number; seed?: number } = {}) => {
  const pts: Pt[] = Array.from({ length: 24 }, (_, i) => { const a = (i / 24) * Math.PI * 2; return [cx + Math.cos(a) * r, cy + Math.sin(a) * r] as Pt; });
  k.scumble(pts, { c, alpha: 0.4, gap: 11, w: 11, p, seed: (o.seed ?? 70) });
  k.ellipse(cx, cy, r, r, { c, w: 8, p, seed: (o.seed ?? 70) + 1 });
  for (let i = 0; i < (o.rays ?? 0); i++) { const a = (i / (o.rays ?? 1)) * Math.PI * 2 + k.t * 0.3; k.line([[cx + Math.cos(a) * (r + 18), cy + Math.sin(a) * (r + 18)], [cx + Math.cos(a) * (r + 48), cy + Math.sin(a) * (r + 48)]], { c, w: 6, p, seed: (o.seed ?? 70) + 5 + i }); }
};
/** Drifting chalk particles inside a box (molecules, dust): n dots that swirl slowly. size = dot radius; deterministic in time. */
export const chalkParticles = (k: K, x: number, y: number, w: number, h: number, n: number, c: string, size = 6, p = 1, seed = 800) => {
  if (p <= 0) return;
  const hh = (a: number, b: number) => { let t = (a * 374761393 + b * 668265263) | 0; t = (t ^ (t >>> 13)) * 1274126177; return ((t ^ (t >>> 16)) >>> 0) / 4294967295; };
  for (let i = 0; i < Math.floor(n * p); i++) k.dot(x + ((hh(i, seed) * w + Math.sin(k.t * (0.5 + hh(i, 2)) + i) * 26 + w) % w), y + ((hh(i, seed + 1) * h + Math.cos(k.t * (0.4 + hh(i, 3)) + i) * 22 + h) % h), { c, r: size, op: 0.85, p: 1, seed: seed + i });
};
/** A chalk baby, centred at (x, y): big head, two eyes, tiny smile, a onesie body and stubby limbs. wave 0..1 waves one arm. */
export const chalkBaby = (k: K, x: number, y: number, s: number, p: number, c = COL.pink, wave = 0) => {
  k.ellipse(x, y - 120 * s, 105 * s, 100 * s, { c: COL.skin, w: 8, p, seed: 81 });                                        // head
  k.scumble(Array.from({ length: 20 }, (_, i) => { const a = (i / 20) * Math.PI * 2; return [x + Math.cos(a) * 100 * s, y - 120 * s + Math.sin(a) * 96 * s] as Pt; }), { c: COL.skin, alpha: 0.22, gap: 12, w: 10, p, seed: 82 });
  k.dot(x - 36 * s, y - 128 * s, { c: COL.chalk, r: 11 * s, p, seed: 83 }); k.dot(x + 36 * s, y - 128 * s, { c: COL.chalk, r: 11 * s, p, seed: 84 });
  k.line([[x - 24 * s, y - 88 * s], [x, y - 76 * s], [x + 24 * s, y - 88 * s]], { c: COL.chalk, w: 6, p, seed: 85 });     // smile
  k.line([[x - 8 * s, y - 214 * s], [x + 6 * s, y - 238 * s], [x + 20 * s, y - 214 * s]], { c: COL.skin, w: 6, p, seed: 86 }); // a curl of hair
  k.ellipse(x, y + 40 * s, 92 * s, 82 * s, { c, w: 8, p, seed: 87 });                                                     // onesie
  k.scumble(Array.from({ length: 20 }, (_, i) => { const a = (i / 20) * Math.PI * 2; return [x + Math.cos(a) * 88 * s, y + 40 * s + Math.sin(a) * 78 * s] as Pt; }), { c, alpha: 0.28, gap: 13, w: 12, p, seed: 88 });
  k.line([[x - 80 * s, y + 10 * s], [x - 130 * s, y + 70 * s]], { c: COL.skin, w: 9, p, seed: 89 });
  const wv = wave * Math.sin(k.t * 7) * 22 * s;
  k.line([[x + 80 * s, y + 10 * s], [x + 128 * s + wv, y - 60 * s - Math.abs(wv)]], { c: COL.skin, w: 9, p, seed: 90 });
  k.line([[x - 40 * s, y + 118 * s], [x - 50 * s, y + 170 * s]], { c: COL.skin, w: 9, p, seed: 91 }); k.line([[x + 40 * s, y + 118 * s], [x + 50 * s, y + 170 * s]], { c: COL.skin, w: 9, p, seed: 92 });
};
/** A chalk brain (two lobes with folds) with an optional highlighted hippocampus blob; glow 0..1 pulses the highlight. */
export const chalkBrain = (k: K, cx: number, cy: number, s: number, p: number, glow = 0, c = COL.pink) => {
  const lobe: Pt[] = Array.from({ length: 28 }, (_, i) => { const a = (i / 28) * Math.PI * 2, wob = 1 + 0.06 * Math.sin(i * 1.9); return [cx + Math.cos(a) * 190 * s * wob, cy + Math.sin(a) * 135 * s * wob] as Pt; });
  k.scumble(lobe, { c, alpha: 0.22, gap: 13, w: 12, p, seed: 95 });
  k.line([...lobe, lobe[0]], { c, w: 9, p, seed: 96 });
  for (const [a, b, d] of [[-120, -40, 0], [-60, 20, 1], [40, 100, 2], [-100, 80, 3]] as [number, number, number][]) k.line([[cx + a * s, cy + (d % 2 ? 30 : -50) * s], [cx + (a + b) / 2 * s, cy + (d % 2 ? -10 : 20) * s], [cx + b * s, cy + (d % 2 ? 40 : -20) * s]], { c, w: 6, op: 0.7, p, seed: 97 + d });
  k.line([[cx, cy - 130 * s], [cx + 10 * s, cy], [cx - 6 * s, cy + 130 * s]], { c: COL.chalk, w: 5, op: 0.6, p, seed: 101 });            // the divide between the halves
  const hip: Pt[] = Array.from({ length: 14 }, (_, i) => { const a = (i / 14) * Math.PI * 2; return [cx - 40 * s + Math.cos(a) * 62 * s, cy + 36 * s + Math.sin(a) * 26 * s] as Pt; });
  k.scumble(hip, { c: COL.yellow, alpha: 0.3 + 0.4 * glow, gap: 10, w: 10, p, seed: 102 }); k.line([...hip, hip[0]], { c: COL.yellow, w: 7, p, seed: 103 });
};
/** A chalk photo frame holding a tiny scene: a sun and a hill. fade 0..1 rubs the picture out (a memory fading). */
export const chalkPhoto = (k: K, x: number, y: number, w: number, h: number, p: number, fade = 0, c = COL.chalk) => {
  k.rect(x, y, w, h, { c, w: 8, p, seed: 110 });
  const op = Math.max(0, 1 - fade);
  if (op > 0.05) { k.dot(x + w * 0.72, y + h * 0.3, { c: COL.yellow, r: 16, op, p, seed: 111 }); k.line([[x + 10, y + h - 18], [x + w * 0.35, y + h * 0.55], [x + w * 0.62, y + h - 18]], { c: COL.green, w: 7, op, p, seed: 112 }); }
};
