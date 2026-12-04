// CHALK FIGURES · reusable chalk-drawn characters and props for chalkboard films (CLAUDE.md rule 29: the library grows with every video).
// Every figure is drawn with the chalk toolkit (k.line / k.ellipse / k.dot / k.scumble), so it looks like the rest of the board. Add new figures and props here
// (and list them in anidoodle/LIBRARY.md) whenever a film needs one that does not exist yet.
import { COL, type K } from "./chalk";
type Pt = [number, number];

/** A chalk bull at (x, y), facing left (dir -1) or right (1). p draws it on, lean 0..1 leans it into a charge (legs run), steam puffs from the nose. */
export const chalkBull = (k: K, x: number, y: number, dir: 1 | -1, p: number, lean = 0, steam = false, c = COL.orange) => {
  const S = 1.35, X = (dx: number) => x + dir * dx * S, Y = (dy: number) => y + dy * S, t = k.t;
  k.ellipse(X(0), Y(0), 170 * S, 95 * S, { c, w: 8, p: Math.min(1, p * 1.5), seed: 11 });                                                                  // body
  k.line([[X(120), Y(-60)], [X(185 + lean * 15), Y(-70 + lean * 20)], [X(235 + lean * 15), Y(-30 + lean * 25)], [X(190), Y(20)], [X(130), Y(10)]], { c, w: 8, p, seed: 12 }); // head
  k.line([[X(150), Y(-72)], [X(135), Y(-130)], [X(175), Y(-112)]], { c: COL.chalk, w: 7, p, seed: 13 });                                                    // horns
  k.line([[X(205), Y(-80)], [X(220), Y(-135)], [X(245), Y(-100)]], { c: COL.chalk, w: 7, p, seed: 14 });
  k.dot(X(188), Y(-35), { c: COL.chalk, r: 9, p, seed: 15 });                                                                                                // eye
  for (const lx of [-95, -45, 55, 105]) k.line([[X(lx), Y(80)], [X(lx + (lean > 0 ? 18 * Math.sin(t * 14 + lx) : 0)), Y(190)]], { c, w: 9, p, seed: 20 + lx });
  k.line([[X(-168), Y(-20)], [X(-215), Y(30)], [X(-205), Y(90)]], { c, w: 7, p, seed: 16 });                                                                 // tail
  if (steam && Math.floor(t * 3) % 2) { k.line([[X(255), Y(-10)], [X(285), Y(-30)]], { c: COL.blue, w: 5, p: 1, seed: 17 }); k.line([[X(250), Y(15)], [X(290), Y(10)]], { c: COL.blue, w: 5, p: 1, seed: 18 }); }
};

/** A waving cape or flag on a pole: top-left at (x, y), size w x h, colour c, wave amplitude amp (0 = hangs still), p draws it on. */
export const chalkCape = (k: K, x: number, y: number, w: number, h: number, c: string, p: number, amp: number, seed = 30) => {
  const t = k.t;
  k.line([[x, y - 30], [x, y + h + 120]], { c: COL.chalk, w: 7, p, seed });
  const top: Pt[] = Array.from({ length: 9 }, (_, i) => [x + (w * i) / 8, y + Math.sin(t * 5 + i * 0.7) * amp * (i / 8)] as Pt), bot: Pt[] = top.map(([px, py]) => [px, py + h] as Pt);
  k.line(top, { c, w: 7, p, seed: seed + 1 }); k.line(bot, { c, w: 7, p, seed: seed + 2 }); k.line([top[8], bot[8]], { c, w: 7, p, seed: seed + 3 });
  k.scumble([...top, ...bot.slice().reverse()], { c, alpha: 0.45, gap: 13, p, seed: seed + 4 });
};
