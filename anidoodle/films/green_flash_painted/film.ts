// WHAT IS THE GREEN FLASH AT SUNSET? · painted look (Van Gogh-style brush strokes, chalklib/paint.ts). EN + HI. Seven scenes + the library's closing-line outro.
// LOOK: painted
import timing from "./timing.json";
import { chalkFilm, type K } from "../../chalklib/chalk";
import { paint, paintText, sunLayers, seaLayer, swirl, skyLayer, below, PAL, dSeg, type Layer } from "../../chalklib/paint";

const T = timing as any;
const HZ = 1080;                       // the horizon line (y)
const SUNSET = ["#2a1f6b", "#5b2f8a", "#c4561f", "#e8892b", "#f2b13d"];

export const film = chalkFilm(T, (k: K) => {
  const f = (i: number, a: number, b: number) => { const [s, e] = k.scene(i), d = e - s; return k.p(i, a * d, b * d); };
  const t = k.t, L: Layer[] = [];
  const sky = (pal = SUNSET): Layer => ({ ...skyLayer(t, 540, 760, pal), box: [-30, -30, 1110, HZ + 40], test: (_x, y) => y < HZ + 20 });
  const horizonScene = (sunY: number, r = 120, pal = SUNSET) => { L.push(sky(pal), ...sunLayers(540, sunY, r, t).map((l) => below(l, -9999)), seaLayer(HZ + 10, t, ["#16307a", "#2a58b8", "#6a9be0", "#c4561f", "#e8892b"])); };
  const mask = (): Layer => ({ test: (_x, y) => y > HZ + 6, pal: ["#16307a", "#2a58b8", "#0c1d52"], ang: () => 0.05, len: 60, w: 12, sp: 20, seed: 70, box: [-30, HZ, 1110, 1950] });

  k.scoped(0, () => {                                                    // 1 · the Sun sinks, a thin green rim at its top
    const sunY = 760 + 330 * f(0, 0.1, 0.9);
    L.push(sky(), ...sunLayers(540, sunY, 130, t), mask());
    paint(k, L);
    paintText(k, k.L("Green Sun?", "हरा सूरज?"), 540, 220, 120, "#b9f26b", f(0, 0, 0.15) + 0.0001);
  });
  k.scoped(1, () => {                                                    // 2 · the plan: three painted tags over a low sun
    L.push(sky(), ...sunLayers(540, 1010, 120, t), mask());
    paint(k, L);
    [[k.L("why green", "हरा क्यों"), 400], [k.L("one second", "एक सेकंड"), 560], [k.L("how to see", "कैसे देखें"), 720]].forEach(([s, y], i) => paintText(k, s as string, 540, y as number, 92, ["#b9f26b", "#fff0a0", "#ffffff"][i], f(1, 0.2 + i * 0.22, 0.4 + i * 0.22)));
  });
  k.scoped(2, () => {                                                    // 2 · air bends the colours: three rays leave the Sun, blue and green bend more
    L.push(sky(), ...sunLayers(860, 780, 80, t), mask());
    const air = f(2, 0.1, 0.4);
    L.push({ test: (x, y) => y > 760 && y < HZ + 10 && air > 0, pal: ["#c4561f", "#e8892b", "#f2b13d", "#8a4a2a"], ang: (x) => Math.sin(x / 70 + t) * 0.15, len: 56, w: 12, sp: 17, seed: 71, box: [-30, 760, 1110, HZ + 10] });
    const eye: [number, number] = [90, 930], rays: [string, number, number][] = [["#e8492b", 0.0, 0], ["#6fd16f", 0.5, 1], ["#4aa3ff", 1.0, 2]];
    for (const [col, bend] of rays.map(([c, b]) => [c, b] as [string, number])) { const pts: [number, number][] = Array.from({ length: 20 }, (_, i) => { const u = i / 19; return [860 - u * 770, 780 + u * 150 + Math.sin(u * Math.PI) * -(40 + bend * 110)] as [number, number]; });
      const prog = f(2, 0.35 + bend * 0.12, 0.7 + bend * 0.12), n = Math.floor(prog * 19); L.push({ test: (x, y) => { for (let i = 0; i < n; i++) if (dSeg(x, y, pts[i], pts[i + 1]) < 10) return true; return false; }, pal: [col, col + "cc", "#ffffff"], ang: () => 0.3, len: 20, w: 9, sp: 7, seed: 80 + Math.round(bend * 10), box: [60, 560, 900, 960] }); }
    paint(k, L);
    paintText(k, k.L("air bends light", "हवा मोड़ती है"), 540, 220, 100, "#fff0a0", f(2, 0.05, 0.2));
  });
  k.scoped(3, () => {                                                    // 3 · stacked coloured copies of the Sun; red sinks first
    const sink = f(3, 0.35, 0.95);
    L.push(sky());
    const cols: [string[], number][] = [[["#e8492b", "#ff6a4a"], 0], [["#6fd16f", "#9be86f"], 1], [["#4aa3ff", "#8cc6ff"], 2]];
    for (const [pal, i] of cols) { const y = 800 - i * 70 + 280 * sink * (1 - i * 0.28); L.push({ test: (x, yy) => Math.hypot(x - 540, yy - y) < 100 && yy < HZ + 6, pal, ang: swirl(540, y, t, 0.3), len: 24, w: 10, sp: 10, seed: 90 + i, box: [430, y - 110, 650, y + 110] }); }
    L.push(mask());
    paint(k, L);
    paintText(k, k.L("stacked copies", "रंगीन परतें"), 540, 220, 100, "#ffffff", f(3, 0.05, 0.2));
    paintText(k, k.L("red sinks first", "लाल सबसे पहले"), 540, 1500, 80, "#ff8a6a", f(3, 0.5, 0.75));
  });
  k.scoped(4, () => {                                                    // 4 · blue scatters away, green is the last rim, then a flash
    const sink = f(4, 0.1, 0.8), flash = f(4, 0.62, 0.72) * (1 - f(4, 0.78, 0.95));
    L.push(sky());
    const y = 880 + 140 * sink;
    L.push({ test: (x, yy) => Math.hypot(x - 540, yy - y) < 130 && yy < HZ + 6, pal: ["#e8892b", "#f2b13d", "#fff0a0"], ang: swirl(540, y, t, 0.3), len: 24, w: 10, sp: 10, seed: 95, box: [430, y - 110, 650, y + 110] });
    L.push({ test: (x, yy) => Math.hypot(x - 540, yy - (y - 118)) < 30 + 25 * flash && yy < HZ + 6, pal: ["#7dff8a", "#b9f26b", "#3fe07a"], ang: () => 0, len: 18, w: 9, sp: 6, seed: 96, box: [480, y - 150, 600, y - 30] });
    if (flash > 0) L.push({ test: (x, yy) => Math.hypot(x - 540, yy - (y - 88)) < 150 * flash && yy < HZ + 6, pal: ["#7dff8a", "#b9f26b", "#fff7a0"], ang: swirl(540, y - 88, t * 3, 0.4), len: 26, w: 9, sp: 9, seed: 97, box: [380, y - 240, 700, y + 70] });
    L.push(mask());
    paint(k, L);
    paintText(k, k.L("green is last", "हरा आख़िर में"), 540, 220, 100, "#b9f26b", f(4, 0.05, 0.2));
  });
  k.scoped(5, () => {                                                    // 5 · how to see it: a watcher on the shore, look only at the last sliver
    L.push(sky(), ...sunLayers(540, 1030, 90, t), mask());
    L.push({ test: (x, y) => Math.hypot(x - 230, y - 1280) < 40 || (Math.abs(x - 230) < 34 && y > 1300 && y < 1480), pal: ["#1a1233", "#2a2050"], ang: () => 1.4, len: 28, w: 11, sp: 10, seed: 98, box: [180, 1230, 290, 1500] });
    paint(k, L);
    paintText(k, k.L("flat clear horizon", "खुला साफ़ क्षितिज"), 540, 220, 88, "#ffffff", f(5, 0.05, 0.25));
    paintText(k, k.L("only the last sliver", "बस आख़िरी किनार"), 540, 1560, 84, "#fff0a0", f(5, 0.4, 0.7));
    paintText(k, k.L("never stare at the Sun", "सूरज को मत घूरिए"), 540, 1680, 70, "#ff8a6a", f(5, 0.6, 0.9));
  });
  k.scoped(6, () => {                                                    // 6 · your test: three coloured copies, which goes first?
    L.push(sky(SUNSET.slice().reverse()), mask());
    const cols = [["#e8492b", "#ff6a4a"], ["#6fd16f", "#9be86f"], ["#4aa3ff", "#8cc6ff"]];
    cols.forEach((pal, i) => { const x = 240 + i * 300, y = 860 + Math.sin(t * 3 + i) * 14; L.push({ test: (xx, yy) => Math.hypot(xx - x, yy - y) < 100, pal, ang: swirl(x, y, t, 0.3), len: 24, w: 10, sp: 10, seed: 100 + i, box: [x - 110, y - 110, x + 110, y + 110] }); });
    paint(k, L);
    paintText(k, k.L("which goes first?", "पहले कौन जाता है?"), 540, 400, 96, "#ffffff", f(6, 0.1, 0.3));
    paintText(k, "?", 540, 1150, 220, "#fff0a0", f(6, 0.4, 0.6));
  });
}, "green_flash_painted", { look: "custom" });
