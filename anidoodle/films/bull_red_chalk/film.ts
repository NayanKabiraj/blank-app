// DO BULLS REALLY HATE THE COLOUR RED? · plain anidoodle CHALKBOARD look. EN + HI. Seven scenes + the library's closing-line outro.
// Retention devices (chalkfx.ts): drifting chalk dust, accent bursts on the key word, pop-in labels, step dots, slow zoom punches, coloured washes behind each picture.
// LOOK: chalkboard
import timing from "./timing.json";
import { chalkFilm, COL, type K } from "../../chalklib/chalk";
import { chalkBull, chalkCape } from "../../chalklib/chalkfig";
import { chalkDust, burst, stepDots, underline, popText, punch, wash } from "../../chalklib/chalkfx";

const T = timing as any;
const RED = "#ff7a7a", DULL = "#c9c27a";
const N = 7;

export const film = chalkFilm(T, (k: K) => {
  const f = (i: number, a: number, b: number) => { const [s, e] = k.scene(i), d = e - s; return k.p(i, a * d, b * d); };
  const at = (i: number, frac: number) => { const [s, e] = k.scene(i); return s + (e - s) * frac; };
  const bull = (x: number, y: number, dir: 1 | -1, p: number, lean = 0, steam = false) => chalkBull(k, x, y, dir, p, lean, steam);
  const cape = (x: number, y: number, w: number, h: number, c: string, p: number, amp: number, seed = 30) => chalkCape(k, x, y, w, h, c, p, amp, seed);
  const ground = (i: number, y = 1360) => k.line([[70, y], [540, y + 8], [1010, y - 4]], { c: COL.chalk, w: 6, op: 0.55, p: f(i, 0, 0.12), seed: 600 + i });
  chalkDust(k);

  k.scoped(0, () => {                                                    // 1 · the myth: a big red cape against an angry bull (slow zoom in)
    punch(k, at(0, 0), at(0, 1), 540, 800, 0.07, () => {
      wash(k, 270, 780, 300, 330, RED, f(0, 0.05, 0.4), 601);
      k.text(k.L("red = angry?", "लाल = ग़ुस्सा?"), 540, 200, { cap: 84, c: COL.yellow, p: f(0, 0, 0.22), align: "center", seed: 1 });
      underline(k, 140, 940, 262, COL.yellow, f(0, 0.2, 0.4), 2);
      cape(100, 560, 340, 400, RED, f(0, 0.08, 0.4), 46); ground(0);
      bull(780, 1150, -1, f(0, 0.12, 0.55), f(0, 0.55, 0.9), true);
    });
    burst(k, 540, 200, f(0, 0.28, 0.5), COL.yellow, 100);
  });
  k.scoped(1, () => {                                                    // 2 · the plan: three cards with icons, each pops in
    const rows: [string, string, string][] = [["what it sees", "वह क्या देखता है", COL.blue], ["the flag test", "झंडे का परीक्षण", COL.yellow], ["the real cause", "असली वजह", RED]];
    rows.forEach(([en, hi, c], n) => { const y = 470 + n * 300, p = f(1, 0.06 + n * 0.2, 0.2 + n * 0.2);
      wash(k, 540, y + 85, 450, 110, c, p, 610 + n);
      k.rect(110, y, 860, 170, { c, w: 8, p, seed: 40 + n });
      if (n === 0) { k.ellipse(220, y + 85, 60, 36, { c: COL.chalk, w: 6, p, seed: 45 }); k.dot(220, y + 85, { c, r: 13, p, seed: 46 }); }
      if (n === 1) { k.line([[190, y + 30], [190, y + 140]], { c: COL.chalk, w: 6, p, seed: 47 }); k.line([[190, y + 36], [260, y + 50], [190, y + 80]], { c, w: 7, p, seed: 48 }); }
      if (n === 2) { k.arrow([170, y + 85], [270, y + 85], { c, w: 8, p, seed: 49 }); }
      popText(k, k.L(en, hi), 640, y + 62, { cap: 46, c, p: f(1, 0.1 + n * 0.2, 0.3 + n * 0.2), seed: 50 + n }); });
    stepDots(k, 0, 3, 1480);
  });
  k.scoped(2, () => {                                                    // 3 · what a bull sees: the same cape, bright for you, dull for the bull
    punch(k, at(2, 0.3), at(2, 0.9), 540, 760, 0.06, () => {
      popText(k, k.L("same cape", "वही कपड़ा"), 540, 190, { cap: 80, c: COL.chalk, p: f(2, 0, 0.2), seed: 60 });
      wash(k, 260, 700, 220, 260, RED, f(2, 0.1, 0.4), 620); wash(k, 800, 700, 220, 260, DULL, f(2, 0.3, 0.6), 621);
      cape(110, 480, 300, 380, RED, f(2, 0.15, 0.4), 8, 61); cape(640, 480, 300, 380, DULL, f(2, 0.35, 0.6), 8, 71);
      k.text(k.L("you", "आप"), 260, 1060, { cap: 64, c: RED, p: f(2, 0.4, 0.6), align: "center", seed: 62 });
      k.text(k.L("the bull", "बैल"), 790, 1060, { cap: 64, c: DULL, p: f(2, 0.55, 0.75), align: "center", seed: 63 });
      for (const [x, col, s0] of [[260, COL.blue, 0.6], [790, DULL, 0.72]] as [number, string, number][]) { k.ellipse(x, 1230, 90, 52, { c: COL.chalk, w: 7, p: f(2, s0, s0 + 0.2), seed: 64 }); k.dot(x, 1230, { c: col, r: 20, p: f(2, s0 + 0.08, s0 + 0.2), seed: 65 }); }
    });
    burst(k, 790, 1230, f(2, 0.78, 0.95), DULL, 80); stepDots(k, 0, 3, 1480);
  });
  k.scoped(3, () => {                                                    // 4 · the flag test: still flags are ignored, moving flags get charged
    const moving = f(3, 0.45, 1) > 0.02;
    k.text(moving ? k.L("moving!", "हिलते!") : k.L("still", "स्थिर"), 540, 190, { cap: 84, c: moving ? COL.yellow : COL.blue, p: f(3, 0, 0.2), align: "center", seed: 80 });
    wash(k, 540, 600, 440, 200, moving ? COL.yellow : COL.blue, f(3, 0.05, 0.3), 630);
    [[120, RED], [400, COL.blue], [680, COL.chalk]].forEach(([x, c], i) => cape(x as number, 460, 220, 220, c as string, f(3, 0.08 + i * 0.1, 0.32 + i * 0.1), moving ? 38 : 0, 81 + i * 6));
    ground(3, 1420); bull(moving ? 800 - f(3, 0.5, 1) * 230 : 780, 1230, -1, f(3, 0.1, 0.4), moving ? 1 : 0);
    if (!moving) popText(k, "z z z", 700, 1020, { cap: 56, c: COL.blue, p: f(3, 0.25, 0.4), seed: 90 }); else burst(k, 540, 590, f(3, 0.46, 0.62), COL.yellow, 120);
    stepDots(k, 1, 3, 1490);
  });
  k.scoped(4, () => {                                                    // 5 · it is the movement: the swinging cape, the charge (zoom on the charge)
    punch(k, at(4, 0.35), at(4, 1), 700, 1150, 0.1, () => {
      popText(k, k.L("movement", "हरकत"), 540, 190, { cap: 90, c: COL.yellow, p: f(4, 0, 0.2), seed: 100 });
      wash(k, 300, 700, 260, 330, RED, f(4, 0.08, 0.35), 640);
      cape(100, 500, 320, 380, RED, f(4, 0.08, 0.35), 64, 101);
      k.arrow([430, 470], [620, 540], { c: COL.yellow, w: 9, p: f(4, 0.3, 0.5), seed: 110 }); k.arrow([620, 580], [430, 660], { c: COL.yellow, w: 9, p: f(4, 0.4, 0.6), seed: 111 });
      ground(4, 1420); bull(780 - f(4, 0.4, 1) * 90, 1230, -1, f(4, 0.1, 0.4), f(4, 0.3, 0.5) > 0 ? 1 : 0, true);
    });
    if (f(4, 0.3, 1) > 0) popText(k, "!", 760, 900, { cap: 130, c: COL.yellow, p: f(4, 0.3, 0.45), seed: 112 });
    stepDots(k, 2, 3, 1490);
  });
  k.scoped(5, () => {                                                    // 6 · any colour swung the same way gets the same charge: the cape changes colour
    const cols = [RED, COL.blue, COL.yellow], i = Math.min(2, Math.floor(f(5, 0.05, 0.95) * 3));
    popText(k, k.L("any colour", "कोई भी रंग"), 540, 190, { cap: 86, c: COL.yellow, p: f(5, 0, 0.2), seed: 120 });
    wash(k, 300, 700, 260, 330, cols[i], f(5, 0.05, 0.25), 650 + i);
    cape(100, 500, 320, 380, cols[i], f(5, 0.05, 0.25), 60, 121 + i * 5);
    ground(5, 1420); bull(780, 1230, -1, f(5, 0.08, 0.35), 1, true);
    cols.forEach((c, j) => { k.ellipse(330 + j * 210, 1500, 44, 44, { c, w: 7, p: f(5, 0.1 + j * 0.1, 0.3 + j * 0.1), seed: 130 + j }); if (j === i) k.ellipse(330 + j * 210, 1500, 62, 62, { c: COL.chalk, w: 5, p: 1, seed: 140 }); });
    burst(k, 330 + i * 210, 1500, ((f(5, 0.05, 0.95) * 3) % 1) * 2 < 1 ? ((f(5, 0.05, 0.95) * 3) % 1) * 2 : 0, cols[i], 60, 7);
  });
  k.scoped(6, () => {                                                    // 7 · your reply: the bull shrugs, a speech bubble asks the viewer
    popText(k, k.L("what will you say?", "आप क्या कहेंगे?"), 540, 190, { cap: 70, c: COL.chalk, p: f(6, 0, 0.25), seed: 150 });
    wash(k, 700, 640, 300, 190, COL.yellow, f(6, 0.15, 0.4), 660);
    ground(6, 1420); bull(400, 1230, 1, f(6, 0.05, 0.4), 0);
    k.ellipse(700, 640, 270, 160, { c: COL.chalk, w: 9, p: f(6, 0.2, 0.45), seed: 151 }); k.line([[560, 760], [490, 900]], { c: COL.chalk, w: 8, p: f(6, 0.35, 0.5), seed: 152 });
    popText(k, "?", 700, 700, { cap: 170, c: COL.yellow, p: f(6, 0.4, 0.65), seed: 153 });
    burst(k, 700, 640, f(6, 0.45, 0.7), COL.yellow, 200, 12);
  });
}, "bull_red_chalk");
