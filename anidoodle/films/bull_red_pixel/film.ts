// DO BULLS REALLY HATE THE COLOUR RED? · pixel look (chalklib/pixel.ts: 108x192 grid at 10x). EN + HI. Seven scenes + the library's closing-line outro.
// LOOK: pixel
import timing from "./timing.json";
import { chalkFilm, type K } from "../../chalklib/chalk";
import { pixelKit, pixLabel, bullSprite, capeFlag, eyeIcon, bubble, hash, PIXPAL } from "../../chalklib/pixel";

const T = timing as any;
const C = { sky: "#2b3f7a", sky2: "#3b5aa8", grass: "#3f8a4a", grass2: "#2f6a3a", red: "#d9283b", blue: "#3b82f6", yellow: "#ffd23f", dull: "#8a8a50", white: "#f4f0e6" };

export const film = chalkFilm(T, (k: K) => {
  const P = pixelKit(k), f = (i: number, a: number, b: number) => { const [s, e] = k.scene(i), d = e - s; return k.p(i, a * d, b * d); };
  const fr = k.f, two = P.two;
  P.rect(0, 0, 108, 192, C.sky); for (let y = 0; y < 100; y += 2) for (let x = (y / 2) % 2; x < 108; x += 2) if (hash(x, y) > 0.84) P.rect(x, y, 1, 1, C.sky2);
  P.rect(0, 118, 108, 74, C.grass); P.rect(0, 118, 108, 2, C.grass2); for (let i = 0; i < 40; i++) P.rect(hash(i, 1) * 108, 122 + hash(i, 2) * 60, 1, 2, C.grass2);

  k.scoped(0, () => {                                                    // 1 · the myth: a red cape, an angry bull
    capeFlag(P, 16, 74, 26, 30, C.red, fr, 5); bullSprite(P, 92, 96, -1, fr, f(0, 0.5, 0.9), true);
    pixLabel(k, P, k.L("RED = ANGRY?", "लाल = ग़ुस्सा?"), 54, 14, C.yellow, 2, f(0, 0.05, 0.3));
  });
  k.scoped(1, () => {                                                    // 2 · the plan: sees, test, cause
    const tiles: [string, string, string][] = [["SEES", "देखता", C.blue], ["TEST", "परीक्षण", C.yellow], ["CAUSE", "वजह", C.red]];
    tiles.forEach(([en, hi, c], i) => { const x = 8 + i * 32, p = f(1, 0.1 + i * 0.22, 0.28 + i * 0.22); if (p <= 0) return; P.rect(x, 60, 28, 40, "#12183a"); P.rect(x, 60, 28, 2, c); P.rect(x, 98, 28, 2, c); pixLabel(k, P, k.L(en, hi), x + 14, 104, c, 1, p);
      if (i === 0) eyeIcon(P, x + 7, 74); if (i === 1) capeFlag(P, x + 9, 70, 12, 10, C.red, fr, 3); if (i === 2) { P.rect(x + 6, 82, 14, 3, c); P.rect(x + 18, 78, 3, 11, c); } });
    bullSprite(P, 36, 128, 1, fr);
  });
  k.scoped(2, () => {                                                    // 3 · what a bull sees: you see bright red, a bull sees a dull colour
    P.rect(4, 40, 48, 70, "#12183a"); P.rect(56, 40, 48, 70, "#12183a"); capeFlag(P, 12, 56, 30, 32, C.red, fr, 3); capeFlag(P, 64, 56, 30, 32, C.dull, fr, 3);
    eyeIcon(P, 22, 22); eyeIcon(P, 74, 22, "#c8c8a8"); pixLabel(k, P, k.L("YOU", "आप"), 28, 114, C.red, 2, f(2, 0.1, 0.3)); pixLabel(k, P, k.L("BULL", "बैल"), 80, 114, C.dull, 2, f(2, 0.3, 0.5));
    pixLabel(k, P, k.L("SAME CAPE", "वही कपड़ा"), 54, 130, C.white, 2, f(2, 0.55, 0.8));
  });
  k.scoped(3, () => {                                                    // 4 · the flag test: still flags are ignored, moving flags get charged
    const moving = f(3, 0.45, 1) > 0.02;
    [[10, C.red], [34, C.blue], [58, C.white]].forEach(([x, c], i) => capeFlag(P, x as number, 70, 18, 20, c as string, fr, moving ? 6 : 0));
    const bx = moving ? 100 - f(3, 0.5, 1) * 70 : 90; bullSprite(P, bx, 100, -1, fr, moving ? 1 : 0);
    if (!moving) pixLabel(k, P, k.L("ZZZ", "झपकी"), 80, 90, C.white, 2, 1);
    pixLabel(k, P, moving ? k.L("MOVING!", "हिलते!") : k.L("STILL", "स्थिर"), 54, 16, moving ? C.yellow : C.blue, 3, f(3, 0.05, 0.3));
  });
  k.scoped(4, () => {                                                    // 5 · it is the movement: a cape swings, the bull charges
    const sw = f(4, 0.1, 0.9), x = 20 + Math.round(Math.sin(sw * 9) * 6);
    capeFlag(P, x, 66, 24, 34, C.red, fr, 8); bullSprite(P, 96 - f(4, 0.4, 1) * 14, 100, -1, fr, f(4, 0.3, 0.5) > 0 ? 1 : 0, true);
    if (f(4, 0.3, 1) > 0 && Math.floor(fr / 6) % 2) P.text("!", 78, 70, C.yellow, 4);
    pixLabel(k, P, k.L("MOVEMENT", "हरकत"), 54, 14, C.yellow, 3, f(4, 0.05, 0.3));
  });
  k.scoped(5, () => {                                                    // 6 · any colour swung the same way gets the same charge
    const cols = [C.red, C.blue, C.yellow], i = Math.min(2, Math.floor(f(5, 0, 1) * 3));
    capeFlag(P, 20, 66, 26, 32, cols[i], fr, 7); bullSprite(P, 94, 100, -1, fr, 1);
    cols.forEach((c, j) => { P.rect(30 + j * 16, 150, 12, 12, c); if (j === i) P.rect(30 + j * 16 - 1, 149, 14, 1, C.white); });
    pixLabel(k, P, k.L("ANY COLOUR", "कोई भी रंग"), 54, 14, C.yellow, 2, f(5, 0.05, 0.3));
  });
  k.scoped(6, () => {                                                    // 7 · your reply: a speech bubble with a question
    bullSprite(P, 20, 100, 1, fr); bubble(P, 56, 56, 40, 30); pixLabel(k, P, k.L("?", "?"), 76, 62, "#120f1c", 4, f(6, 0.2, 0.4));
    pixLabel(k, P, k.L("WHAT WILL", "आप क्या"), 54, 10, C.white, 2, f(6, 0.05, 0.3)); pixLabel(k, P, k.L("YOU SAY?", "कहेंगे?"), 54, 24, C.white, 2, f(6, 0.15, 0.4));
  });
}, "bull_red_pixel", { look: "custom" });
