// WHY IS THE SKY BLUE ON EARTH BUT BUTTERSCOTCH ON MARS? · plain anidoodle CHALKBOARD look. EN + HI. Seven scenes + the library's closing-line outro.
// Scenes: two planets · the plan · Earth's air scatters blue · Mars' thin air · Mars' rusty dust · sunsets flip · your pick.
// LOOK: chalkboard
import timing from "./timing.json";
import { chalkFilm, COL, type K } from "../../chalklib/chalk";
import { chalkPlanet, chalkParticles } from "../../chalklib/chalkfig";
import { chalkDust, burst, stepDots, underline, popText, punch, wash } from "../../chalklib/chalkfx";

const T = timing as any;
type Pt = [number, number];
const BLUE = "#7fb8ff", RUST = "#e0a05a", RED = "#ff8a7a";

export const film = chalkFilm(T, (k: K) => {
  const f = (i: number, a: number, b: number) => { const [s, e] = k.scene(i), d = e - s; return k.p(i, a * d, b * d); };
  const at = (i: number, frac: number) => { const [s, e] = k.scene(i); return s + (e - s) * frac; };
  const sunRays = (x: number, y: number, p: number, seed = 20) => chalkPlanet(k, x, y, 70, COL.yellow, p, { rays: 10, seed });
  const box = (x: number, y: number, w: number, h: number, c: string, p: number, seed: number) => { wash(k, x + w / 2, y + h / 2, w * 0.6, h * 0.6, c, p, seed); k.rect(x, y, w, h, { c, w: 8, p, seed }); };
  chalkDust(k);

  k.scoped(0, () => {                                                    // 1 · two planets, two skies
    punch(k, at(0, 0), at(0, 1), 540, 900, 0.06, () => {
      k.text(k.L("blue vs butterscotch?", "नीला या बटरस्कॉच?"), 540, 190, { cap: 50, c: COL.yellow, p: f(0, 0, 0.22), align: "center", seed: 1 });
      underline(k, 90, 990, 252, COL.yellow, f(0, 0.2, 0.4), 2);
      wash(k, 290, 900, 260, 260, BLUE, f(0, 0.05, 0.4), 3); wash(k, 800, 900, 230, 230, RUST, f(0, 0.2, 0.5), 4);
      chalkPlanet(k, 290, 900, 200, BLUE, f(0, 0.08, 0.4), { seed: 30 }); chalkPlanet(k, 800, 900, 150, RUST, f(0, 0.2, 0.5), { seed: 40 });
      popText(k, k.L("Earth", "पृथ्वी"), 290, 1180, { cap: 62, c: BLUE, p: f(0, 0.45, 0.65), seed: 5 }); popText(k, k.L("Mars", "मंगल"), 800, 1180, { cap: 62, c: RUST, p: f(0, 0.55, 0.75), seed: 6 });
    });
    burst(k, 540, 190, f(0, 0.28, 0.5), COL.yellow, 110);
  });
  k.scoped(1, () => {                                                    // 2 · the plan
    const rows: [string, string, string][] = [["why Earth is blue", "पृथ्वी नीली क्यों", BLUE], ["what Mars has", "मंगल में क्या है", RUST], ["sunsets flip", "सूर्यास्त उलटे", RED]];
    rows.forEach(([en, hi, c], n) => { const y = 470 + n * 300, p = f(1, 0.06 + n * 0.2, 0.2 + n * 0.2);
      wash(k, 540, y + 85, 450, 110, c, p, 10 + n); k.rect(110, y, 860, 170, { c, w: 8, p, seed: 40 + n });
      if (n === 0) k.dot(220, y + 85, { c, r: 30, p, seed: 45 }); if (n === 1) { k.dot(200, y + 70, { c, r: 10, p, seed: 46 }); k.dot(240, y + 100, { c, r: 8, p, seed: 47 }); k.dot(215, y + 120, { c, r: 6, p, seed: 48 }); } if (n === 2) chalkPlanet(k, 220, y + 85, 30, COL.yellow, p, { seed: 49 });
      popText(k, k.L(en, hi), 650, y + 62, { cap: 46, c, p: f(1, 0.1 + n * 0.2, 0.3 + n * 0.2), seed: 50 + n }); });
    stepDots(k, 0, 3, 1480);
  });
  k.scoped(2, () => {                                                    // 3 · Earth: air molecules scatter short blue light in every direction
    punch(k, at(2, 0.2), at(2, 1), 640, 900, 0.07, () => {
      popText(k, k.L("air scatters blue", "हवा नीला बिखेरती है"), 540, 190, { cap: 64, c: BLUE, p: f(2, 0, 0.2), seed: 60 });
      sunRays(150, 600, f(2, 0.05, 0.3), 61);
      box(300, 480, 680, 700, BLUE, f(2, 0.1, 0.35), 62);
      k.arrow([230, 640], [420, 760], { c: COL.yellow, w: 9, p: f(2, 0.3, 0.5), seed: 63 });
      chalkParticles(k, 320, 500, 640, 660, 34, BLUE, 7, f(2, 0.3, 0.6), 810);
      for (let i = 0; i < 6; i++) { const a = i * 1.05 + k.t * 0.8, cx = 500 + (i % 3) * 190, cy = 700 + Math.floor(i / 3) * 260; k.line([[cx, cy], [cx + Math.cos(a) * 60, cy + Math.sin(a) * 60]], { c: BLUE, w: 6, op: 0.8, p: f(2, 0.5 + i * 0.05, 0.7 + i * 0.05), seed: 64 + i }); }
    });
    burst(k, 640, 830, f(2, 0.5, 0.7), BLUE, 120); stepDots(k, 0, 3, 1480);
  });
  k.scoped(3, () => {                                                    // 4 · Mars: thin air, almost nothing to scatter blue
    popText(k, k.L("thin air", "पतली हवा"), 540, 190, { cap: 78, c: RUST, p: f(3, 0, 0.2), seed: 70 });
    box(90, 460, 420, 640, BLUE, f(3, 0.08, 0.3), 71); box(570, 460, 420, 640, RUST, f(3, 0.2, 0.42), 72);
    chalkParticles(k, 100, 470, 400, 620, 28, BLUE, 7, f(3, 0.2, 0.5), 820); chalkParticles(k, 580, 470, 400, 620, 4, RUST, 8, f(3, 0.35, 0.6), 830);
    popText(k, k.L("packed", "भरी हवा"), 300, 1210, { cap: 54, c: BLUE, p: f(3, 0.5, 0.7), seed: 73 }); popText(k, k.L("nearly empty", "लगभग ख़ाली"), 780, 1210, { cap: 54, c: RUST, p: f(3, 0.62, 0.82), seed: 74 });
    stepDots(k, 1, 3, 1480);
  });
  k.scoped(4, () => {                                                    // 5 · Mars: rusty dust soaks up blue and scatters red
    punch(k, at(4, 0.3), at(4, 1), 640, 900, 0.08, () => {
      popText(k, k.L("rusty dust", "जंग जैसी धूल"), 540, 190, { cap: 80, c: RUST, p: f(4, 0, 0.2), seed: 80 });
      sunRays(150, 600, f(4, 0.05, 0.3), 81); box(300, 480, 680, 700, RUST, f(4, 0.1, 0.35), 82);
      chalkParticles(k, 320, 500, 640, 660, 22, RUST, 12, f(4, 0.25, 0.55), 840);
      k.arrow([230, 600], [480, 700], { c: BLUE, w: 9, p: f(4, 0.3, 0.5), seed: 83 }); k.line([[480, 680], [520, 720]], { c: BLUE, w: 9, p: f(4, 0.5, 0.6), seed: 84 }); k.line([[520, 680], [480, 720]], { c: BLUE, w: 9, p: f(4, 0.5, 0.6), seed: 85 });
      k.arrow([560, 800], [880, 700], { c: RED, w: 9, p: f(4, 0.5, 0.7), seed: 86 }); k.arrow([560, 860], [900, 960], { c: RED, w: 9, p: f(4, 0.55, 0.75), seed: 87 });
      popText(k, k.L("blue soaked up", "नीला सोखा"), 540, 1250, { cap: 48, c: BLUE, p: f(4, 0.6, 0.8), seed: 88 }); popText(k, k.L("red scattered", "लाल बिखरा"), 540, 1365, { cap: 48, c: RED, p: f(4, 0.7, 0.9), seed: 89 });
    });
    burst(k, 700, 830, f(4, 0.62, 0.8), RED, 130); stepDots(k, 2, 3, 1480);
  });
  k.scoped(5, () => {                                                    // 6 · sunsets flip: Earth red, Mars blue
    const sunY = 760 + 60 * f(5, 0.1, 0.9);
    punch(k, at(5, 0), at(5, 1), 540, 800, 0.06, () => {
      popText(k, k.L("sunsets flip", "सूर्यास्त उलटे"), 540, 190, { cap: 80, c: COL.yellow, p: f(5, 0, 0.2), seed: 90 });
      for (const [x, c, ec, lab, hi] of [[290, RED, COL.orange, "Earth", "पृथ्वी"], [800, BLUE, COL.chalk, "Mars", "मंगल"]] as [number, string, string, string, string][]) {
        wash(k, x, 800, 220, 230, c, f(5, 0.1, 0.4), 91 + x); chalkPlanet(k, x, sunY, 78, ec, f(5, 0.08, 0.35), { seed: 92 + x });
        if (c === BLUE) for (let i = 0; i < 6; i++) k.ellipse(x, sunY, 110 + i * 22, 110 + i * 22, { c: BLUE, w: 5, op: 0.5 - i * 0.07, p: f(5, 0.35, 0.6), seed: 100 + i });
        k.line([[x - 200, 960], [x + 200, 970]], { c: COL.chalk, w: 7, p: f(5, 0.05, 0.25), seed: 99 + x });
        popText(k, k.L(lab, hi), x, 1110, { cap: 58, c, p: f(5, 0.5, 0.7), seed: 101 + x });
      }
    });
    stepDots(k, 2, 3, 1480);
  });
  k.scoped(6, () => {                                                    // 7 · your pick
    popText(k, k.L("which would you watch?", "आप कौन सा देखेंगे?"), 540, 190, { cap: 46, c: COL.chalk, p: f(6, 0, 0.25), seed: 110 });
    wash(k, 540, 800, 360, 220, COL.yellow, f(6, 0.15, 0.4), 111);
    chalkPlanet(k, 290, 820, 120, BLUE, f(6, 0.1, 0.4), { seed: 112 }); chalkPlanet(k, 790, 820, 110, RUST, f(6, 0.2, 0.5), { seed: 113 });
    popText(k, "?", 540, 840, { cap: 200, c: COL.yellow, p: f(6, 0.4, 0.65), seed: 114 }); burst(k, 540, 820, f(6, 0.45, 0.7), COL.yellow, 200, 12);
  });
}, "mars_sky_chalk");
