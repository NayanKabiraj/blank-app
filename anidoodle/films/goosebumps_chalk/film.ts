// GOOSEBUMPS · reference film for the CuriousLoop chalkboard format (EN + HI). Seven narration scenes (+ the closing-line outro, drawn by the library):
//   1 hook (skin bumps)  2 intro (three cards)  3 tiny muscle (cross-section)  4 fur trick (furry animal)  5 humans lost the fur  6 triggers  7 your turn.
// One pure function of the frame; every mark has a progress p from k.p(scene, fromSec, toSec).
// LOOK: chalkboard
import timing from "./timing.json";
import { chalkFilm, COL, type K } from "../../chalklib/chalk";

const T = timing as any;
const bumpsPatch = (k: K, i: number, x: number, y: number, w: number, h: number, a: number) => {
  k.rect(x, y, w, h, { c: COL.skin, w: 8, p: k.p(i, a, a + 0.8), seed: 5 });
  const r = k.rng(7);
  for (let n = 0; n < 28; n++) { const px = x + 50 + r() * (w - 100), py = y + 40 + r() * (h - 80); k.dot(px, py, { c: COL.skin, r: 8 + r() * 5, p: k.p(i, a + 0.5 + n * 0.05, a + 0.9 + n * 0.05), seed: 10 + n }); }
};

export const film = chalkFilm(T, (k) => {
  // title stays on the board for the whole film
  k.text(k.L("Goosebumps", "रोंगटे"), 540, 150, { cap: 82, p: k.p(0, 0.2, 1.4), align: "center", seed: 1 });
  k.line([[150, 285], [540, 292], [930, 284]], { c: COL.yellow, w: 6, p: k.p(0, 1.3, 1.7), seed: 2 });
  k.line([[190, 306], [540, 312], [890, 305]], { c: COL.yellow, w: 5, p: k.p(0, 1.6, 2.0), seed: 3 });

  k.scoped(0, () => {                                                    // 1 · skin that sprouts bumps
    bumpsPatch(k, 0, 170, 480, 740, 520, 0.3);
    k.text(k.L("why the bumps?", "ये उभार क्यों?"), 540, 1180, { cap: 44, c: COL.blue, p: k.p(0, 1.4, 2.4), align: "center", seed: 4 });
    k.arrow([540, 1090], [540, 1020], { c: COL.blue, w: 7, p: k.p(0, 2.2, 2.7), seed: 5 });
  });
  k.scoped(1, () => {                                                    // 2 · the plan: three chalk cards
    const items: [string, string, string][] = [["1  tiny muscles", "1  छोटी मांसपेशियाँ", COL.blue], ["2  lost fur", "2  खोए रोएँ", COL.orange], ["3  the triggers", "3  कारण", COL.green]];
    items.forEach(([en, hi, c], n) => {
      const y = 560 + n * 260;
      k.rect(130, y, 820, 170, { c, w: 7, p: k.p(1, 0.2 + n * 0.9, 0.9 + n * 0.9), seed: 20 + n });
      k.text(k.L(en, hi), 540, y + 62, { cap: 54, c, p: k.p(1, 0.5 + n * 0.9, 1.3 + n * 0.9), align: "center", seed: 30 + n });
    });
  });
  k.scoped(2, () => {                                                    // 3 · the tiny muscle (cross-section of skin)
    const sy = 760, root: [number, number] = [620, 1230], tightP = k.p(2, 5.0, 6.2);
    const tip: [number, number] = [780 + (630 - 780) * tightP, 900 + (780 - 900) * tightP];
    k.line(Array.from({ length: 17 }, (_, i) => [90 + i * 56, sy + Math.sin(i * 1.3) * 5] as [number, number]), { w: 7, p: k.p(2, 0.2, 1.1), seed: 40 });
    k.scumble([[90, sy + 25], [990, sy + 25], [990, 1330], [90, 1330]], { c: COL.skin, alpha: 0.33, p: k.p(2, 0.7, 2.0), seed: 41 });
    k.line([root, [(root[0] + tip[0]) / 2 + 10, (root[1] + tip[1]) / 2], tip], { c: tightP > 0 ? COL.yellow : COL.chalk, w: 9, p: k.p(2, 1.6, 2.6), seed: 42 });
    k.ellipse(root[0], root[1] - 25, 62, 48, { c: COL.skin, w: 6, p: k.p(2, 2.4, 3.0), seed: 43 });
    const anchor: [number, number] = [300, 830 + 45 * tightP];
    k.line([anchor, [460, 1090 - 10 * tightP], [570, 1200]], { c: COL.pink, w: 24 - 8 * tightP, op: 0.85, p: k.p(2, 2.9, 3.8), seed: 44 });
    k.text(k.L("tiny muscle", "छोटी मांसपेशी"), 90, 650, { cap: 44, c: COL.pink, p: k.p(2, 3.6, 4.4), seed: 45 });
    k.line([[230, 700], [280, 790], [380, 1000]], { c: COL.pink, w: 5, p: k.p(2, 4.2, 4.8), seed: 46 });
    k.line([[560, sy - 3], [590, sy - 33], [620, sy - 43], [650, sy - 33], [680, sy - 3]], { w: 7, p: k.p(2, 6.0, 6.8), seed: 47 });
    k.text(k.L("tight = bump", "कसी मांसपेशी = उभार"), 540, 1440, { cap: 50, c: COL.yellow, p: k.p(2, 6.2, 7.4), align: "center", seed: 48 });
  });
  k.scoped(3, () => {                                                    // 4 · the fur trick: a furry animal, the coat stands up
    const stand = k.p(3, 2.0, 4.2);
    k.ellipse(500, 980, 250, 130, { w: 7, p: k.p(3, 0.2, 1.3), seed: 50 });
    k.ellipse(780, 930, 90, 78, { w: 7, p: k.p(3, 1.1, 1.8), seed: 51 });
    k.line([[360, 1090], [360, 1190]], { w: 12, p: k.p(3, 1.5, 2.0), seed: 52 }); k.line([[620, 1090], [620, 1190]], { w: 12, p: k.p(3, 1.7, 2.2), seed: 53 });
    const r = k.rng(54);
    for (let n = 0; n < 30; n++) { const a = (n / 30) * Math.PI * 2, ex = 500 + Math.cos(a) * 250, ey = 980 + Math.sin(a) * 130; if (ey > 1090) continue; const L = 8 + 56 * stand * (0.7 + 0.3 * r()); k.line([[ex, ey], [ex + Math.cos(a) * L, ey + Math.sin(a) * L]], { c: COL.yellow, w: 5, p: k.p(3, 2.0, 4.2), seed: 60 + n }); }
    k.text(k.L("fur stands up", "रोएँ खड़े"), 540, 720, { cap: 46, c: COL.yellow, p: k.p(3, 3.0, 4.0), align: "center", seed: 55 });
    k.text(k.L("traps warm air", "गरम हवा रुकती है"), 540, 1330, { cap: 44, c: COL.orange, p: k.p(3, 4.2, 5.2), align: "center", seed: 56 });
    k.text(k.L("looks bigger", "बड़ा दिखता है"), 540, 1440, { cap: 44, c: COL.blue, p: k.p(3, 5.0, 6.0), align: "center", seed: 57 });
  });
  k.scoped(4, () => {                                                    // 5 · humans kept the muscles, lost the fur
    k.rect(170, 720, 740, 260, { c: COL.skin, w: 8, p: k.p(4, 0.2, 1.2), seed: 70 });
    for (let n = 0; n < 7; n++) k.line([[250 + n * 100, 720], [262 + n * 100, 685]], { c: COL.chalk, w: 4, p: k.p(4, 1.0 + n * 0.1, 1.5 + n * 0.1), seed: 71 + n });
    k.text(k.L("few hairs left", "कम रोएँ बचे"), 540, 1080, { cap: 46, c: COL.chalk, p: k.p(4, 1.6, 2.6), align: "center", seed: 80 });
    k.text(k.L("muscles stay", "मांसपेशियाँ रहीं"), 540, 1200, { cap: 50, c: COL.pink, p: k.p(4, 2.8, 3.8), align: "center", seed: 81 });
    k.arrow([540, 1150], [540, 1000], { c: COL.pink, w: 7, p: k.p(4, 3.6, 4.2), seed: 82 });
  });
  k.scoped(5, () => {                                                    // 6 · the triggers: cold, fear, a song
    const cols: [string, string, number, string][] = [["cold", "ठंड", 210, COL.blue], ["fear", "डर", 540, COL.chalk], ["a song", "गाना", 870, COL.yellow]];
    cols.forEach(([en, hi, x, c], n) => {
      const a = 0.3 + n * 1.0;
      if (n === 0) for (let q = 0; q < 3; q++) { const ang = (q * Math.PI) / 3; k.line([[x - Math.cos(ang) * 70, 660 - Math.sin(ang) * 70], [x + Math.cos(ang) * 70, 660 + Math.sin(ang) * 70]], { c, w: 7, p: k.p(5, a, a + 0.8), seed: 90 + q }); }
      if (n === 1) { k.ellipse(x, 640, 60, 70, { c, w: 7, p: k.p(5, a, a + 0.8), seed: 93 }); k.dot(x - 22, 630, { c, r: 8, p: k.p(5, a + 0.6, a + 1), seed: 94 }); k.dot(x + 22, 630, { c, r: 8, p: k.p(5, a + 0.6, a + 1), seed: 95 }); }
      if (n === 2) { k.ellipse(x - 20, 700, 34, 26, { c, w: 7, p: k.p(5, a, a + 0.6), seed: 96 }); k.line([[x + 12, 700], [x + 12, 590], [x + 60, 620]], { c, w: 7, p: k.p(5, a + 0.4, a + 1.0), seed: 97 }); }
      k.text(k.L(en, hi), x, 830, { cap: 46, c, p: k.p(5, a + 0.6, a + 1.4), align: "center", seed: 100 + n });
      k.arrow([x, 880], [540, 1080], { c, w: 6, p: k.p(5, 3.6 + n * 0.25, 4.3 + n * 0.25), seed: 110 + n });
    });
    k.heart(540, 1200, 11, { w: 8, p: k.p(5, 4.4, 5.4), seed: 120 });
    k.text(k.L("fight-or-flight nerves", "लड़ो-या-भागो नसें"), 540, 1400, { cap: 42, c: COL.pink, p: k.p(5, 5.2, 6.4), align: "center", seed: 121 });
  });
  k.scoped(6, () => {                                                    // 7 · your turn
    bumpsPatch(k, 6, 220, 600, 640, 420, 0.2);
    k.text(k.L("what triggered it?", "वजह क्या थी?"), 540, 1180, { cap: 54, c: COL.blue, p: k.p(6, 1.0, 2.2), align: "center", seed: 130 });
    k.text(k.L("cold · fear · a song", "ठंड · डर · गाना"), 540, 1310, { cap: 44, c: COL.yellow, p: k.p(6, 2.2, 3.4), align: "center", seed: 131 });
  });
}, "goosebumps_chalk");
