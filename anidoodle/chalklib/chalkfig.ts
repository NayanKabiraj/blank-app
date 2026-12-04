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
