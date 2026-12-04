// DO BULLS REALLY HATE THE COLOUR RED? · plain anidoodle CHALKBOARD look (the engine's own chalk toolkit). EN + HI. Seven scenes + the library's closing-line outro.
// LOOK: chalkboard
import timing from "./timing.json";
import { chalkFilm, COL, type K } from "../../chalklib/chalk";
import { chalkBull, chalkCape } from "../../chalklib/chalkfig";

const T = timing as any;
type Pt = [number, number];
const RED = "#ff7a7a", DULL = "#c9c27a";

export const film = chalkFilm(T, (k: K) => {
  const f = (i: number, a: number, b: number) => { const [s, e] = k.scene(i), d = e - s; return k.p(i, a * d, b * d); };
  const bull = (x: number, y: number, dir: 1 | -1, p: number, lean = 0, steam = false) => chalkBull(k, x, y, dir, p, lean, steam);
  const cape = (x: number, y: number, w: number, h: number, c: string, p: number, amp: number, seed = 30) => chalkCape(k, x, y, w, h, c, p, amp, seed);

  k.scoped(0, () => {                                                    // 1 · the myth: a red cape, an angry bull
    k.text(k.L("red = angry?", "लाल = ग़ुस्सा?"), 540, 190, { cap: 78, c: COL.yellow, p: f(0, 0, 0.25), align: "center", seed: 1 });
    cape(150, 560, 300, 330, RED, f(0, 0.1, 0.4), 40);
    bull(740, 1050, -1, f(0, 0.15, 0.6), f(0, 0.5, 0.9), true);
  });
  k.scoped(1, () => {                                                    // 2 · the plan: three chalk cards
    const items: [string, string, string][] = [["1  what it sees", "1  वह क्या देखता है", COL.blue], ["2  the flag test", "2  झंडे का परीक्षण", COL.yellow], ["3  the real cause", "3  असली वजह", RED]];
    items.forEach(([en, hi, c], n) => { const y = 520 + n * 270;
      k.rect(130, y, 820, 170, { c, w: 7, p: f(1, 0.1 + n * 0.22, 0.28 + n * 0.22), seed: 40 + n });
      k.text(k.L(en, hi), 540, y + 62, { cap: 52, c, p: f(1, 0.15 + n * 0.22, 0.36 + n * 0.22), align: "center", seed: 50 + n }); });
  });
  k.scoped(2, () => {                                                    // 3 · what a bull sees: the same cape, bright red for you, a dull colour for the bull
    k.text(k.L("same cape", "वही कपड़ा"), 540, 170, { cap: 74, c: COL.chalk, p: f(2, 0, 0.2), align: "center", seed: 60 });
    cape(110, 480, 300, 380, RED, f(2, 0.15, 0.4), 8, 61); cape(610, 480, 300, 380, DULL, f(2, 0.35, 0.6), 8, 71);
    k.text(k.L("you", "आप"), 260, 1130, { cap: 60, c: RED, p: f(2, 0.4, 0.6), align: "center", seed: 62 });
    k.text(k.L("the bull", "बैल"), 760, 1130, { cap: 60, c: DULL, p: f(2, 0.55, 0.75), align: "center", seed: 63 });
    k.ellipse(260, 1280, 80, 46, { c: COL.chalk, w: 6, p: f(2, 0.6, 0.8), seed: 64 }); k.dot(260, 1280, { c: COL.blue, r: 16, p: f(2, 0.65, 0.8), seed: 65 });
    k.ellipse(760, 1280, 80, 46, { c: COL.chalk, w: 6, p: f(2, 0.7, 0.85), seed: 66 }); k.dot(760, 1280, { c: DULL, r: 16, p: f(2, 0.75, 0.9), seed: 67 });
  });
  k.scoped(3, () => {                                                    // 4 · the flag test: still flags are ignored, moving flags get charged
    const moving = f(3, 0.45, 1) > 0.02;
    k.text(moving ? k.L("moving!", "हिलते!") : k.L("still", "स्थिर"), 540, 170, { cap: 74, c: moving ? COL.yellow : COL.blue, p: f(3, 0, 0.2), align: "center", seed: 80 });
    [[140, RED], [400, COL.blue], [660, COL.chalk]].forEach(([x, c], i) => cape(x as number, 520, 190, 190, c as string, f(3, 0.1 + i * 0.1, 0.35 + i * 0.1), moving ? 34 : 0, 81 + i * 6));
    bull(moving ? 800 - f(3, 0.5, 1) * 420 : 760, 1250, -1, f(3, 0.1, 0.4), moving ? 1 : 0);
    if (!moving) k.text("z z z", 700, 1010, { cap: 50, c: COL.blue, p: f(3, 0.3, 0.45), align: "center", seed: 90 });
  });
  k.scoped(4, () => {                                                    // 5 · it is the movement: the swinging cape, the charge
    k.text(k.L("movement", "हरकत"), 540, 170, { cap: 80, c: COL.yellow, p: f(4, 0, 0.2), align: "center", seed: 100 });
    cape(130, 520, 300, 340, RED, f(4, 0.1, 0.35), 60, 101);
    k.arrow([430, 470], [600, 540], { c: COL.yellow, w: 8, p: f(4, 0.3, 0.5), seed: 110 }); k.arrow([600, 560], [430, 630], { c: COL.yellow, w: 8, p: f(4, 0.4, 0.6), seed: 111 });
    bull(760 - f(4, 0.4, 1) * 100, 1250, -1, f(4, 0.1, 0.4), f(4, 0.3, 0.5) > 0 ? 1 : 0, true);
    if (f(4, 0.3, 1) > 0) k.text("!", 760, 900, { cap: 110, c: COL.yellow, p: 1, align: "center", seed: 112 });
  });
  k.scoped(5, () => {                                                    // 6 · any colour swung the same way gets the same charge
    k.text(k.L("any colour", "कोई भी रंग"), 540, 170, { cap: 76, c: COL.yellow, p: f(5, 0, 0.2), align: "center", seed: 120 });
    const cols = [RED, COL.blue, COL.yellow], i = Math.min(2, Math.floor(f(5, 0.05, 0.95) * 3));
    cape(130, 520, 300, 340, cols[i], f(5, 0.05, 0.25), 55, 121);
    bull(760, 1250, -1, f(5, 0.1, 0.4), 1, true);
    cols.forEach((c, j) => { k.ellipse(300 + j * 240, 1420, 46, 46, { c, w: 7, p: f(5, 0.1 + j * 0.1, 0.3 + j * 0.1), seed: 130 + j }); if (j === i) k.ellipse(300 + j * 240, 1420, 62, 62, { c: COL.chalk, w: 5, p: 1, seed: 140 }); });
  });
  k.scoped(6, () => {                                                    // 7 · your reply
    k.text(k.L("what will you say?", "आप क्या कहेंगे?"), 540, 170, { cap: 62, c: COL.chalk, p: f(6, 0, 0.25), align: "center", seed: 150 });
    bull(300, 1250, 1, f(6, 0.05, 0.4), 0);
    k.ellipse(700, 640, 250, 150, { c: COL.chalk, w: 8, p: f(6, 0.2, 0.45), seed: 151 }); k.line([[560, 750], [500, 880]], { c: COL.chalk, w: 7, p: f(6, 0.35, 0.5), seed: 152 });
    k.text("?", 700, 680, { cap: 150, c: COL.yellow, p: f(6, 0.4, 0.65), align: "center", seed: 153 });
  });
}, "bull_red_chalk");
