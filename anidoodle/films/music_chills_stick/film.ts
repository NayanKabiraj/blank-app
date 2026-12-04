// WHY DOES MUSIC GIVE YOU CHILLS? · stickman-ink look (chalklib/stick.ts). EN + HI. Seven scenes + the library's closing-line outro.
// LOOK: stickman-ink
import timing from "./timing.json";
import { chalkFilm, type K } from "../../chalklib/chalk";
import { POSES, mixPose, paperBg, stickFigure, pen, circle, title, musicNote, groundLine, headphones, shiver, lineChart, questionMark, INK, RED, BLUE, GREEN, PURPLE, YEL } from "../../chalklib/stick";

const T = timing as any;
type Pt = [number, number];

export const film = chalkFilm(T, (k: K) => {
  paperBg(k);
  const f = (i: number, a: number, b: number) => { const [s, e] = k.scene(i), d = e - s; return k.p(i, a * d, b * d); };
  const t = k.t, bob = Math.sin(t * 6) * 8;

  k.scoped(0, () => {                                                    // 1 · hook: a listener, notes in the air, the shiver at the best moment
    const peak = f(0, 0.55, 0.7);
    stickFigure(k, 540, 1200, 1.9, mixPose(POSES.listen, POSES.hug, peak), { shake: peak > 0.5 ? Math.sin(t * 40) * 4 : 0, seed: 21 });
    headphones(k, 540, 940, 110, 300, f(0, 0.05, 0.2)); groundLine(k, 1580, f(0, 0, 0.1));
    musicNote(k, 180, 700 + bob, 90, f(0, 0.1, 0.25)); musicNote(k, 860, 820 - bob, 95, f(0, 0.2, 0.35));
    if (peak > 0.4) { shiver(k, 320, 1020, t); shiver(k, 760, 1020, t + 1, BLUE, 3, 330); }
    title(k, k.L("music chills", "संगीत की सिहरन"), 540, 190, 96, RED, f(0, 0, 0.25), 1);
  });
  k.scoped(1, () => {                                                    // 2 · the plan: reward, guess, twist
    stickFigure(k, 300, 1300, 1.3, POSES.point, { seed: 22 }); groundLine(k, 1580, f(1, 0, 0.1), 901);
    [[k.L("the reward", "इनाम"), 640, RED], [k.L("the guess", "अंदाज़ा"), 940, BLUE], [k.L("the twist", "मोड़"), 1240, PURPLE]].forEach(([s, y, c], i) => {
      circle(k, 740, y as number, 175, 85, 7, 40 + i, c as string, f(1, 0.15 + i * 0.25, 0.3 + i * 0.25)); title(k, s as string, 740, (y as number) + 18, 46, c as string, f(1, 0.2 + i * 0.25, 0.4 + i * 0.25), 50 + i); });
  });
  k.scoped(2, () => {                                                    // 3 · dopamine rises twice: a chart with two humps
    pen(k, [[120, 1350], [120, 560]], 8, 60, INK, f(2, 0, 0.12)); pen(k, [[120, 1350], [980, 1350]], 8, 61, INK, f(2, 0.05, 0.17));
    const pts: Pt[] = Array.from({ length: 41 }, (_, i) => { const u = i / 40, x = 140 + u * 820; const y = 1300 - 120 * Math.exp(-((u - 0.3) ** 2) / 0.008) - 420 * Math.exp(-((u - 0.78) ** 2) / 0.006) - 30 * u; return [x, y] as Pt; });
    lineChart(k, pts, GREEN, f(2, 0.2, 0.85), 62);
    title(k, k.L("waiting", "इंतज़ार"), 390, 1450, 54, BLUE, f(2, 0.4, 0.55), 63); title(k, k.L("peak", "ऊँचा पल"), 780, 1450, 54, RED, f(2, 0.7, 0.85), 64);
    title(k, k.L("dopamine twice", "डोपामीन दो बार"), 540, 220, 84, INK, f(2, 0.02, 0.2), 65);
    stickFigure(k, 880, 560, 0.5, POSES.listen, { seed: 23 });
  });
  k.scoped(3, () => {                                                    // 4 · the brain guesses what comes next; a surprise makes it bigger
    stickFigure(k, 400, 1250, 1.6, POSES.think, { seed: 24 }); groundLine(k, 1580, f(3, 0, 0.1), 902);
    circle(k, 700, 640, 230, 150, 8, 70, INK, f(3, 0.1, 0.3)); pen(k, [[560, 780], [500, 900]], 6, 71, INK, f(3, 0.25, 0.32));
    questionMark(k, 700, 680, 1.0, BLUE, f(3, 0.3, 0.5)); musicNote(k, 690, 520, 91, f(3, 0.3, 0.45));
    title(k, k.L("surprise!", "चौंकाना!"), 740, 1160, 80, RED, f(3, 0.6, 0.8), 72);
    pen(k, [[600, 1310], [700, 1270], [800, 1310], [900, 1270]], 8, 73, RED, f(3, 0.65, 0.85));
    title(k, k.L("the guess", "अंदाज़ा"), 540, 190, 90, INK, f(3, 0, 0.15), 74);
  });
  k.scoped(4, () => {                                                    // 5 · when it hits: a key change and a breaking voice on a wave
    title(k, k.L("when it hits", "कब होता है"), 540, 220, 92, INK, f(4, 0, 0.15), 80);
    const w: Pt[] = Array.from({ length: 60 }, (_, i) => { const u = i / 59, x = 90 + u * 900; const amp = 60 + (u > 0.45 ? 120 : 0) + (u > 0.8 ? 40 : 0); return [x, 800 + Math.sin(u * 40) * amp] as Pt; });
    pen(k, w, 7, 81, PURPLE, f(4, 0.1, 0.6));
    pen(k, [[540, 600], [540, 460]], 8, 82, RED, f(4, 0.5, 0.65)); pen(k, [[500, 500], [540, 450], [580, 500]], 8, 83, RED, f(4, 0.55, 0.7));
    title(k, k.L("key change", "सुर बदला"), 540, 410, 56, RED, f(4, 0.55, 0.75), 84);
    pen(k, [[880, 1010], [905, 1060], [870, 1090], [900, 1140]], 8, 85, BLUE, f(4, 0.8, 0.95)); title(k, k.L("voice breaks", "आवाज़ टूटी"), 800, 1230, 52, BLUE, f(4, 0.8, 0.97), 86);
    stickFigure(k, 300, 1500, 0.95, mixPose(POSES.listen, POSES.hug, f(4, 0.5, 0.7)), { shake: f(4, 0.55, 1) > 0.1 ? Math.sin(t * 40) * 3 : 0, seed: 25 }); shiver(k, 235, 1330, t);
  });
  k.scoped(5, () => {                                                    // 6 · not everyone: one shivers, one doesn't
    stickFigure(k, 320, 1200, 1.5, mixPose(POSES.listen, POSES.hug, 1), { shake: Math.sin(t * 40) * 4, seed: 26 }); shiver(k, 160, 1010, t); shiver(k, 480, 1010, t + 1, BLUE, 3, 331);
    stickFigure(k, 780, 1200, 1.5, POSES.shrug, { seed: 27 }); groundLine(k, 1580, f(5, 0, 0.1), 903);
    title(k, k.L("often", "अक्सर"), 300, 560, 64, RED, f(5, 0.2, 0.4), 90); title(k, k.L("almost never", "लगभग कभी नहीं"), 770, 640, 46, INK, f(5, 0.5, 0.75), 91);
    title(k, k.L("not everyone", "सबको नहीं"), 540, 200, 92, INK, f(5, 0, 0.18), 92);
  });
  k.scoped(6, () => {                                                    // 7 · your song
    stickFigure(k, 540, 1200, 1.9, mixPose(POSES.point, POSES.listen, f(6, 0.4, 0.6)), { seed: 28 }); groundLine(k, 1580, f(6, 0, 0.1), 904);
    headphones(k, 540, 940, 110, 300, f(6, 0.4, 0.55)); musicNote(k, 200, 760 + bob, 90, f(6, 0.2, 0.4)); musicNote(k, 860, 700 - bob, 95, f(6, 0.3, 0.5)); questionMark(k, 880, 1000, 0.9, RED, f(6, 0.5, 0.7));
    title(k, k.L("your song?", "आपका गाना?"), 540, 220, 100, INK, f(6, 0, 0.25), 93);
  });
}, "music_chills_stick", { look: "custom" });
