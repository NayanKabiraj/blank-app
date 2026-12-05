// WHY CAN'T YOU REMEMBER BEING A BABY? · plain anidoodle CHALKBOARD look. EN + HI. Seven scenes + the library's closing-line outro.
// Scenes: a baby and a "?" · the plan · babies do form memories · maybe a retrieval problem · new brain cells · the timeline · your earliest memory.
// LOOK: chalkboard
import timing from "./timing.json";
import { chalkFilm, COL, type K } from "../../chalklib/chalk";
import { chalkBaby, chalkBrain, chalkPhoto } from "../../chalklib/chalkfig";
import { chalkDust, burst, stepDots, underline, popText, punch, wash } from "../../chalklib/chalkfx";

const T = timing as any;
type Pt = [number, number];

export const film = chalkFilm(T, (k: K) => {
  const f = (i: number, a: number, b: number) => { const [s, e] = k.scene(i), d = e - s; return k.p(i, a * d, b * d); };
  const at = (i: number, frac: number) => { const [s, e] = k.scene(i); return s + (e - s) * frac; };
  chalkDust(k);

  k.scoped(0, () => {                                                    // 1 · a baby, a question: can you remember this age?
    punch(k, at(0, 0), at(0, 1), 540, 900, 0.07, () => {
      k.text(k.L("remember age two?", "दो साल की याद?"), 540, 190, { cap: 66, c: COL.yellow, p: f(0, 0, 0.22), align: "center", seed: 1 });
      underline(k, 130, 950, 252, COL.yellow, f(0, 0.2, 0.4), 2);
      wash(k, 400, 900, 300, 360, COL.pink, f(0, 0.08, 0.4), 3);
      chalkBaby(k, 400, 940, 1.7, f(0, 0.08, 0.5), COL.pink, f(0, 0.5, 0.9));
      k.ellipse(780, 640, 200, 130, { c: COL.chalk, w: 8, p: f(0, 0.4, 0.65), seed: 4 }); k.line([[660, 740], [590, 820]], { c: COL.chalk, w: 7, p: f(0, 0.55, 0.7), seed: 5 });
      popText(k, "?", 780, 690, { cap: 170, c: COL.yellow, p: f(0, 0.55, 0.8), seed: 6 });
    });
    burst(k, 780, 640, f(0, 0.6, 0.85), COL.yellow, 190, 12);
  });
  k.scoped(1, () => {                                                    // 2 · the plan
    const rows: [string, string, string][] = [["what babies store", "बच्चे क्या सहेजते हैं", COL.yellow], ["a lost key?", "खोई चाबी?", COL.blue], ["new brain cells", "नई दिमाग़ी कोशिकाएँ", COL.pink]];
    rows.forEach(([en, hi, c], n) => { const y = 470 + n * 300, p = f(1, 0.06 + n * 0.2, 0.2 + n * 0.2);
      wash(k, 540, y + 85, 450, 110, c, p, 10 + n); k.rect(110, y, 860, 170, { c, w: 8, p, seed: 40 + n });
      if (n === 0) chalkPhoto(k, 160, y + 40, 100, 90, p, 0, c); if (n === 1) { k.ellipse(200, y + 85, 24, 24, { c, w: 7, p, seed: 46 }); k.line([[224, y + 85], [270, y + 85], [270, y + 105], [250, y + 105]], { c, w: 7, p, seed: 47 }); } if (n === 2) { k.dot(190, y + 70, { c, r: 12, p, seed: 48 }); k.dot(235, y + 100, { c, r: 9, p, seed: 49 }); }
      popText(k, k.L(en, hi), 660, y + 62, { cap: 44, c, p: f(1, 0.1 + n * 0.2, 0.3 + n * 0.2), seed: 50 + n }); });
    stepDots(k, 0, 3, 1480);
  });
  k.scoped(2, () => {                                                    // 3 · babies do form memories: the hippocampus lights up, photos appear inside
    punch(k, at(2, 0.2), at(2, 1), 540, 800, 0.07, () => {
      popText(k, k.L("babies do remember", "बच्चे याद रखते हैं"), 540, 190, { cap: 62, c: COL.yellow, p: f(2, 0, 0.2), seed: 60 });
      wash(k, 540, 760, 360, 240, COL.pink, f(2, 0.08, 0.3), 61);
      chalkBrain(k, 540, 760, 1.7, f(2, 0.1, 0.4), 0.5 + 0.5 * Math.sin(k.t * 4));
      chalkPhoto(k, 120, 1160, 230, 190, f(2, 0.45, 0.6), 0); chalkPhoto(k, 425, 1160, 230, 190, f(2, 0.55, 0.7), 0); chalkPhoto(k, 730, 1160, 230, 190, f(2, 0.65, 0.8), 0);
      popText(k, k.L("hippocampus", "हिप्पोकैम्पस"), 540, 1010, { cap: 44, c: COL.yellow, p: f(2, 0.4, 0.6), seed: 62 });
    });
    burst(k, 500, 800, f(2, 0.4, 0.6), COL.yellow, 120); stepDots(k, 0, 3, 1480);
  });
  k.scoped(3, () => {                                                    // 4 · maybe the memories are stored but hard to find (a locked drawer and a key)
    popText(k, k.L("stored, but lost?", "सहेजी, पर खोई?"), 540, 190, { cap: 64, c: COL.blue, p: f(3, 0, 0.2), seed: 70 });
    wash(k, 540, 760, 360, 260, COL.blue, f(3, 0.08, 0.3), 71);
    k.rect(240, 520, 600, 520, { c: COL.blue, w: 9, p: f(3, 0.08, 0.35), seed: 72 }); k.line([[240, 780], [840, 780]], { c: COL.blue, w: 7, p: f(3, 0.2, 0.4), seed: 73 });
    k.ellipse(540, 650, 28, 28, { c: COL.chalk, w: 7, p: f(3, 0.3, 0.45), seed: 74 }); k.ellipse(540, 910, 28, 28, { c: COL.chalk, w: 7, p: f(3, 0.35, 0.5), seed: 75 });
    chalkPhoto(k, 380, 570, 160, 120, f(3, 0.5, 0.65), 0.15); 
    const kx = 940 - 70 * Math.sin(k.t * 3), ky = 1230;                                     // the key wobbles, just out of reach
    k.ellipse(kx, ky, 34, 34, { c: COL.yellow, w: 8, p: f(3, 0.5, 0.7), seed: 76 }); k.line([[kx - 34, ky], [kx - 150, ky]], { c: COL.yellow, w: 8, p: f(3, 0.5, 0.7), seed: 77 }); k.line([[kx - 110, ky], [kx - 110, ky + 30]], { c: COL.yellow, w: 8, p: f(3, 0.55, 0.7), seed: 78 });
    popText(k, k.L("the key is missing", "चाबी कहीं खो गई"), 540, 1400, { cap: 50, c: COL.yellow, p: f(3, 0.6, 0.85), seed: 79 });
    stepDots(k, 1, 3, 1480);
  });
  k.scoped(4, () => {                                                    // 5 · new brain cells (in mice) may overwrite old memories: dots grow, photos fade
    punch(k, at(4, 0.3), at(4, 1), 540, 800, 0.07, () => {
      popText(k, k.L("new cells, in mice", "नई कोशिकाएँ, चूहों में"), 540, 190, { cap: 56, c: COL.pink, p: f(4, 0, 0.2), seed: 80 });
      wash(k, 540, 700, 360, 240, COL.pink, f(4, 0.08, 0.3), 81); chalkBrain(k, 540, 700, 1.7, f(4, 0.1, 0.4), 0.3);
      for (let i = 0; i < 16; i++) { const a = i * 2.4, r = 40 + (i * 23) % 150, p = f(4, 0.3 + i * 0.03, 0.45 + i * 0.03); k.dot(540 + Math.cos(a) * r * 1.1, 700 + Math.sin(a) * r * 0.7, { c: COL.green, r: 10, p, seed: 82 + i }); }
      const fade = f(4, 0.45, 1); chalkPhoto(k, 120, 1160, 230, 190, f(4, 0.1, 0.3), fade); chalkPhoto(k, 425, 1160, 230, 190, f(4, 0.1, 0.3), fade * 0.85); chalkPhoto(k, 730, 1160, 230, 190, f(4, 0.1, 0.3), fade * 0.7);
      popText(k, k.L("memories fade", "यादें मिटती हैं"), 540, 1430, { cap: 50, c: COL.chalk, p: f(4, 0.6, 0.85), seed: 83 });
    });
    burst(k, 540, 700, f(4, 0.35, 0.55), COL.green, 140); stepDots(k, 2, 3, 1490);
  });
  k.scoped(5, () => {                                                    // 6 · the timeline: age 0 to 5, memories start to stick after about three or four
    popText(k, k.L("early years", "शुरुआती साल"), 540, 190, { cap: 70, c: COL.yellow, p: f(5, 0, 0.2), seed: 90 });
    k.line([[100, 900], [980, 900]], { c: COL.chalk, w: 8, p: f(5, 0.05, 0.3), seed: 91 });
    for (let a = 0; a <= 5; a++) { const x = 130 + a * 170, p = f(5, 0.1 + a * 0.05, 0.25 + a * 0.05); k.line([[x, 880], [x, 920]], { c: COL.chalk, w: 6, p, seed: 92 + a }); k.text(String(a), x, 985, { cap: 40, c: COL.chalk, p, align: "center", seed: 98 + a }); }
    for (let i = 0; i < 12; i++) { const x = 130 + i * 70, sticky = i < 5 ? 0 : 1, p = f(5, 0.3 + i * 0.03, 0.4 + i * 0.03); k.dot(x, 780 - sticky * 30, { c: sticky ? COL.yellow : COL.chalk, r: sticky ? 16 : 8, op: sticky ? 0.95 : 0.35, p, seed: 100 + i }); }
    wash(k, 760, 780, 200, 100, COL.yellow, f(5, 0.5, 0.75), 110);
    popText(k, k.L("hardly sticks", "ठहरती नहीं"), 300, 1150, { cap: 50, c: COL.chalk, p: f(5, 0.55, 0.75), seed: 111 }); popText(k, k.L("starts to stick", "टिकने लगती हैं"), 690, 1260, { cap: 42, c: COL.yellow, p: f(5, 0.7, 0.9), seed: 112 });
    k.arrow([620, 1190], [660, 1010], { c: COL.yellow, w: 8, p: f(5, 0.75, 0.9), seed: 113 }); stepDots(k, 2, 3, 1480);
  });
  k.scoped(6, () => {                                                    // 7 · your earliest memory
    popText(k, k.L("your earliest memory?", "आपकी पहली याद?"), 540, 190, { cap: 52, c: COL.chalk, p: f(6, 0, 0.25), seed: 120 });
    wash(k, 540, 800, 300, 240, COL.yellow, f(6, 0.15, 0.4), 121);
    chalkPhoto(k, 340, 560, 400, 330, f(6, 0.1, 0.4), 0);
    popText(k, "?", 540, 900, { cap: 190, c: COL.yellow, p: f(6, 0.4, 0.65), seed: 122 });
    chalkBaby(k, 540, 1330, 0.85, f(6, 0.2, 0.5), COL.pink, f(6, 0.5, 1)); burst(k, 540, 720, f(6, 0.45, 0.7), COL.yellow, 220, 12);
  });
}, "baby_memory_chalk");
