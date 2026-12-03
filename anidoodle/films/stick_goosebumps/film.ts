// GOOSEBUMPS · reference film for the STICKMAN look (EN + HI): paper + the code-drawn stick cast from chalklib/stick.ts (no image generator).
// Seven narration scenes (+ the closing-line outro, drawn by the library) matching the goosebumps plan. look: custom (the film paints its own paper).
// LOOK: stickman-ink
import timing from "./timing.json";
import { chalkFilm, type K } from "../../chalklib/chalk";
import { POSES, mixPose, paperBg, stickFigure, pen, circle, title, snowflake, musicNote, check, spiral, groundLine, INK, RED, BLUE, BROWN, YEL, GREEN } from "../../chalklib/stick";

const T = timing as any;
type Pt = [number, number];

export const film = chalkFilm(T, (k: K) => {
  paperBg(k);
  // fraction-of-scene progress: f(i, a, b) = 0..1 between a and b (0..1) of scene i's length
  const f = (i: number, a: number, b: number) => { const [s, e] = k.scene(i), d = e - s; return k.p(i, a * d, b * d); };
  const sh = Math.sin(k.t * 40) * 5;
  title(k, k.L("Goosebumps", "रोंगटे"), 540, 170, 96, INK, k.p(0, 0.2, 1.4), 1);

  k.scoped(0, () => {                                                    // 1 · hook: cold, then a song gives chills
    const cold = f(0, 0, 0.55) < 1;
    stickFigure(k, 540, 1200, 1.9, cold ? POSES.hug : mixPose(POSES.hug, POSES.heart, f(0, 0.55, 0.7)), { shake: cold ? sh : 0, seed: 1 });
    groundLine(k, 1580, f(0, 0, 0.1));
    snowflake(k, 190, 700 + Math.sin(k.t * 3) * 20, 60, 70, f(0, 0.1, 0.2)); snowflake(k, 880, 860 + Math.sin(k.t * 3 + 2) * 20, 48, 75, f(0, 0.15, 0.25));
    musicNote(k, 840, 760 + Math.sin(k.t * 5) * 10, 90, f(0, 0.55, 0.7));
    title(k, k.L("why the bumps?", "ये उभार क्यों?"), 540, 1700, 66, RED, f(0, 0.4, 0.8), 2);
  });
  k.scoped(1, () => {                                                    // 2 · the plan: the figure points at three things to come
    stickFigure(k, 300, 1300, 1.3, POSES.point, { seed: 3 });
    groundLine(k, 1580, f(1, 0, 0.1), 901);
    const items: [string, string, Pt][] = [["muscles", "मांसपेशियाँ", [740, 640]], ["lost fur", "खोए रोए", [740, 940]], ["music", "संगीत", [740, 1240]]];
    items.forEach(([en, hi, [x, y]], n) => {
      circle(k, x, y, 175, 85, 7, 10 + n, [RED, BROWN, "#8b5cf6"][n], f(1, 0.15 + n * 0.25, 0.3 + n * 0.25));
      title(k, k.L(en, hi), x, y + 18, 46, [RED, BROWN, "#8b5cf6"][n], f(1, 0.2 + n * 0.25, 0.4 + n * 0.25), 20 + n);
    });
  });
  k.scoped(2, () => {                                                    // 3 · the tiny muscle: an arm with hairs, and a magnifier on one follicle
    pen(k, [[70, 620], [1010, 620]], 9, 100, INK, f(2, 0, 0.1)); pen(k, [[70, 800], [1010, 800]], 9, 101, INK, f(2, 0.05, 0.12)); pen(k, [[70, 620], [30, 710], [70, 800]], 9, 102, INK, f(2, 0, 0.1));
    const up = f(2, 0.45, 0.65);
    for (let i = 0; i < 17; i++) { const bx = 130 + i * 52, kk = Math.max(0, Math.min(1, up * 1.2 - (i % 5) * 0.05)), psi = (1 - kk) * 78 * Math.PI / 180; pen(k, [[bx, 620], [bx + Math.sin(psi) * 62, 620 - Math.cos(psi) * 62]], 4.6, 110 + i, INK, f(2, 0.1, 0.2)); }
    circle(k, 440, 1210, 290, 290, 8, 122, INK, f(2, 0.15, 0.3));
    const psi = (1 - f(2, 0.4, 0.62)) * 66 * Math.PI / 180, rx = 440, ry = 1290, pulse = k.during(2) && f(2, 0.4, 0.62) > 0 && f(2, 0.4, 0.62) < 1 && Math.floor(k.f / 3) % 2 ? 4 : 0;
    pen(k, Array.from({ length: 13 }, (_, i) => [300 + i * 20, ry - Math.sin((i / 12) * Math.PI) * 18] as Pt), 6, 123, "#c47446", f(2, 0.25, 0.35));
    pen(k, [[rx, ry], [rx + Math.sin(psi) * 230, ry - Math.cos(psi) * 230]], 9, 124, INK, f(2, 0.25, 0.35));
    pen(k, [[270 + (1 - f(2, 0.35, 0.6)) * 40, ry + 120], [rx, ry + 6]], 12 + pulse, 125, RED, f(2, 0.3, 0.4));
    title(k, k.L("tiny muscle", "छोटी मांसपेशी"), 440, 1555, 56, RED, f(2, 0.4, 0.55), 6);
    stickFigure(k, 910, 1470, 0.55, POSES.point, { seed: 3 });
  });
  k.scoped(3, () => {                                                    // 4 · the fur trick: fur stands up, warm air is trapped, he looks bigger
    const up = f(3, 0.15, 0.4);
    stickFigure(k, 540, 1180, 1.9 + 0.15 * up, mixPose(POSES.club, POSES.rawr, f(3, 0.15, 0.4)), { fur: 1, up, seed: 5 });
    groundLine(k, 1600, f(3, 0, 0.1));
    for (let i = 0; i < 9; i++) { const a = i * 0.7 + k.t * 1.6, r = 280 + 24 * Math.sin(k.t * 3 + i); spiral(k, 540 + Math.cos(a) * r, 900 + Math.sin(a) * r * 0.75, k.t, "#f59e0b", 200 + i, f(3, 0.3 + i * 0.04, 0.5 + i * 0.04)); }
    title(k, k.L("warm air trapped", "गर्म हवा क़ैद"), 540, 1700, 64, "#d97706", f(3, 0.35, 0.7), 11);
  });
  k.scoped(4, () => {                                                    // 5 · humans kept the muscles, lost the fur
    stickFigure(k, 540, 1180, 1.9, POSES.shrug, { fur: 1 - f(4, 0.05, 0.5), up: 1, seed: 7 });
    groundLine(k, 1580, f(4, 0, 0.1));
    title(k, k.L("no fur now", "अब रोए नहीं"), 540, 380, 84, INK, f(4, 0.05, 0.3), 13);
    title(k, k.L("leftover reflex", "बचा हुआ रिफ़्लेक्स"), 540, 1700, 66, RED, f(4, 0.55, 0.9), 14);
  });
  k.scoped(5, () => {                                                    // 6 · the triggers: cold, fear, a favourite song
    const a = f(5, 0, 1), pose = a < 0.34 ? POSES.hug : a < 0.67 ? mixPose(POSES.hug, POSES.rawr, 0.0) : POSES.heart;
    stickFigure(k, 540, 1200, 1.9, a < 0.34 ? POSES.hug : a < 0.67 ? { ...POSES.idle, eyes: "wide", mouth: "open", brow: "up", a: [-60, -40, 60, 40] } : POSES.heart, { shake: a < 0.67 ? sh : 0, seed: 9 });
    groundLine(k, 1580, f(5, 0, 0.1));
    snowflake(k, 190, 760 + Math.sin(k.t * 3) * 18, 58, 70, f(5, 0.05, 0.2));
    title(k, k.L("fear", "डर"), 880, 780, 74, RED, f(5, 0.34, 0.5), 15);
    musicNote(k, 880, 1000 + Math.sin(k.t * 5) * 10, 90, f(5, 0.67, 0.8));
    void pose;
  });
  k.scoped(6, () => {                                                    // 7 · your turn
    stickFigure(k, 540, 1200, 1.9, POSES.point, { seed: 11 });
    groundLine(k, 1580, f(6, 0, 0.1));
    title(k, k.L("cold, fear or music?", "ठंड, डर या संगीत?"), 540, 400, 52, INK, f(6, 0.1, 0.5), 16);
    check(k, 330, 1660, 1, f(6, 0.6, 0.85));
  });
}, "stick_goosebumps", { look: "custom" });
