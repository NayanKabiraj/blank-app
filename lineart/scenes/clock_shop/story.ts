// "The Clockmaker Who Stopped One Clock": Ines keeps forty clocks and one tall clock she never winds. A 9:16 line-art short built on the line-art-animation library.
// Timing comes from the narration (?cues=...), so the picture follows the voice. Rig and gait: lineart/lib (the same figure rig as Ash Lane, a new place, props and action).
import { el, pen, shape, blot, paint, limb, shoe, place, inkDefs, run, f, pt, joint, PEN, PAPER, type Vec } from '../../lib/ink.ts';
import { gait } from '../../lib/gait.ts';
import { spring, ease, clamp, lerp, smooth, seeded } from '../../lib/motion.ts';
import { palette, applyPalette, rgb, mix, toRGB } from '../../lib/daynight.ts';

const q = new URLSearchParams(location.search);
const num = (k: string, d: number[]) => (q.get(k) ? q.get(k)!.split(',').map(Number) : d);
const C = num('cues', [0.7, 4.0, 7.2, 10.5, 13.6, 17.0, 20.4, 23.6, 27.0]);
const D = num('durs', [3.0, 2.8, 3.0, 2.6, 3.0, 3.0, 3.0, 3.0, 4.0]);
const TOTAL = num('total', [34.5])[0];

const W = 300, H = 533, GROUND = 420, SCALE = 2.0;
const svg = el('svg', { viewBox: `0 0 ${W} ${H}`, role: 'img', 'aria-label': 'A clockmaker, forty clocks and one that stands still' });
const { defs, filter } = inkDefs(svg, 's');
document.querySelector('#stage')!.appendChild(svg);
applyPalette(svg, palette(0.6));

// --- the shop: wall, floor, a gradient that turns stormy when the door blows open
const skyG = el('linearGradient', { id: 'sky', x1: 0, y1: 0, x2: 0, y2: 1 }, defs);
const s0 = el('stop', { offset: 0 }, skyG), s1 = el('stop', { offset: 1 }, skyG);
const glow = el('radialGradient', { id: 'glow' }, defs);
el('stop', { offset: 0, 'stop-color': '#ffd27a', 'stop-opacity': 0.8 }, glow); el('stop', { offset: 1, 'stop-color': '#ffb347', 'stop-opacity': 0 }, glow);
el('rect', { x: 0, y: 0, width: W, height: H, fill: 'url(#sky)' }, svg);
const scene = el('g', { filter }, svg);
const rng = seeded(9);

// floor planks
pen(scene, 1.1).setAttribute('d', `M0 ${GROUND} L${W} ${GROUND}`);
pen(scene, 0.6).setAttribute('d', Array.from({ length: 8 }, (_, i) => `M0 ${GROUND + 16 + i * 14} L${W} ${GROUND + 16 + i * 14}`).join(' '));
pen(scene, 0.5).setAttribute('d', Array.from({ length: 30 }, (_, i) => { const y = GROUND + 4 + (i % 7) * 14, x = (i * 53.7) % W; return `M${f(x)} ${y} l0 12`; }).join(' '));

// wall clocks: three columns, three rows, each with its own speed; some have pendulums
type WallClock = { x: number; y: number; min: SVGPathElement; hr: SVGPathElement; pend?: { rod: SVGPathElement; bob: SVGCircleElement }; rate: number; wound: number };
const wallClocks: WallClock[] = [];
const COLS = [112, 162, 212], ROWS = [215, 285, 355];
for (const [ri, y] of ROWS.entries()) {
  pen(scene, 0.8).setAttribute('d', `M92 ${y + 26} L232 ${y + 26}`);
  for (const [ci, x] of COLS.entries()) {
    shape(scene, 0.9).setAttribute('d', `M${x - 15} ${y} a15 15 0 1 0 30 0 a15 15 0 1 0 -30 0Z`);
    pen(scene, 0.5).setAttribute('d', Array.from({ length: 12 }, (_, i) => { const a = (i / 12) * Math.PI * 2; return `M${f(x + Math.cos(a) * 12)} ${f(y + Math.sin(a) * 12)} L${f(x + Math.cos(a) * 14)} ${f(y + Math.sin(a) * 14)}`; }).join(' '));
    const min = pen(scene, 0.8), hr = pen(scene, 1.1);
    let pend: WallClock['pend'];
    if ((ri + ci) % 2 === 0) pend = { rod: pen(scene, 0.7), bob: el('circle', { r: 3.2, fill: '#c9a24a', stroke: 'currentColor', 'stroke-width': 0.7 }, scene) };
    wallClocks.push({ x, y, min, hr, pend, rate: 0.9 + rng(0, 0.6), wound: 0 });
  }
}

// the tall clock by the left wall: stopped at ten past four
const TX = 40, TY = 200;
shape(scene, 1.2).setAttribute('d', `M${TX - 22} ${GROUND} L${TX - 22} ${TY + 20} Q${TX - 22} ${TY - 14} ${TX} ${TY - 14} Q${TX + 22} ${TY - 14} ${TX + 22} ${TY + 20} L${TX + 22} ${GROUND}Z`);
shape(scene, 0.9).setAttribute('d', `M${TX - 15} ${TY + 4} a15 15 0 1 0 30 0 a15 15 0 1 0 -30 0Z`);
const tallHr = pen(scene, 1.2), tallMin = pen(scene, 0.9);
pen(scene, 0.8).setAttribute('d', `M${TX - 14} ${TY + 46} L${TX + 14} ${TY + 46} L${TX + 14} ${TY + 160} L${TX - 14} ${TY + 160}Z`);
const tallRod = pen(scene, 0.9), tallBob = el('circle', { r: 7, fill: '#c9a24a', stroke: 'currentColor', 'stroke-width': 0.9 }, scene);
const tallGlass = el('circle', { cx: TX, cy: TY + 4, r: 15, fill: '#ffffff', opacity: 0 }, scene);

// the door on the right and the storm outside it
const DX = 258;
const outside = el('rect', { x: DX, y: 150, width: 42, height: GROUND - 150, fill: '#2b3350', opacity: 0 }, scene);
const rain = pen(scene, 0.5); rain.setAttribute('opacity', '0');
const leaf = shape(scene, 1.1);
pen(scene, 1.2).setAttribute('d', `M${DX} ${GROUND} L${DX} 150 L${W} 150`);
const flash = el('rect', { x: 0, y: 0, width: W, height: H, fill: '#ffffff', opacity: 0 }, svg);
const bell = pen(scene, 0.8);

// the stranger and the pocket watch
const guest = el('g', {}, scene);
const gLegs = pen(guest, 1.6), gCoat = shape(guest, 1.1), gHead = el('circle', { r: 6.4, fill: PAPER, stroke: 'currentColor', 'stroke-width': 1.1 }, guest), gHat = blot(guest), gArm = pen(guest, 1.4);
const watchG = el('g', {}, guest);
const watchFace = el('circle', { r: 6, fill: '#fffbe9', stroke: 'currentColor', 'stroke-width': 0.8 }, watchG), watchHands = pen(watchG, 0.7);

// warm light when the last clock starts
const warm = el('circle', { cx: TX, cy: TY + 60, r: 90, fill: 'url(#glow)', opacity: 0 }, scene);

// --- Ines (the same figure rig as Tomas in Ash Lane)
const fig = el('g', {}, scene);
const farArm = limb(fig, 3.6), legs = [limb(fig, 4.2), limb(fig, 4.2)], shoes = [blot(fig), blot(fig)];
const coat = shape(fig), coatSeam = pen(fig, PEN * 0.6);
const scarfTail = paint(fig, '#b3412d', PEN * 0.8);
const head = el('ellipse', { rx: 3.6, ry: 4.6, fill: PAPER, stroke: 'currentColor', 'stroke-width': PEN }, fig);
const hat = blot(fig);
const scarf = paint(fig, '#b3412d', PEN * 0.8);
const nearArm = limb(fig, 3.6);
const walk = gait({ kind: 'walk' });
const SPEED = walk.speed * SCALE;
const armSwing = [spring(60, 9), spring(60, 9)];
const tail = spring(30, 4);

// --- the timeline (everything keys off the narration cues)
const win = (t: number, a: number, b: number, c: number, d: number) => (t < b ? ease((t - a) / (b - a)) : t < c ? 1 : 1 - ease((t - c) / (d - c)));
const STOPS = [112, 162, 212];
const NEAR_TALL = 118, NEAR_DOOR = 150, ENTER_X = -40;
type Seg = { ta: number; tb: number; x0: number; x1: number };
const SEGS: Seg[] = [
  { ta: 0.0, tb: C[1] - 0.2, x0: ENTER_X, x1: STOPS[0] },
  { ta: C[1] + 0.9, tb: C[1] + 1.5, x0: STOPS[0], x1: STOPS[1] },
  { ta: C[1] + 1.9, tb: C[2] - 0.6, x0: STOPS[1], x1: STOPS[2] },
  { ta: C[2] - 0.5, tb: C[2] + 1.6, x0: STOPS[2], x1: NEAR_TALL },
  { ta: C[5] + 1.0, tb: C[5] + 1.8, x0: NEAR_TALL, x1: NEAR_DOOR },
  { ta: C[8] - 0.2, tb: C[8] + 1.2, x0: NEAR_DOOR, x1: NEAR_TALL },
];
function where(t: number): { x: number; v: number; dir: 1 | -1 } {
  let x = SEGS[0].x0, v = 0, dir: 1 | -1 = 1;
  for (const s of SEGS) {
    if (t >= s.tb) { x = s.x1; dir = s.x1 >= s.x0 ? 1 : -1; continue; }
    if (t >= s.ta) {
      const T = s.tb - s.ta, u = t - s.ta, r = Math.min(0.35, T / 3), Dx = s.x1 - s.x0, vm = Dx / (T - r);
      const p = u < r ? (u * u) / (2 * r) : u < T - r ? r / 2 + (u - r) : T - r - ((T - u) ** 2) / (2 * r);
      v = Math.abs(vm) * Math.min(1, u / r, (T - u) / r); x = s.x0 + vm * p; dir = Dx >= 0 ? 1 : -1; break;
    }
    x = s.x0; break;
  }
  if (t >= C[2] + 1.6 && t < C[5] + 1.0) dir = -1;
  if (t >= C[5] + 1.0 && t < C[8] - 0.2) dir = 1;
  if (t >= C[8] + 1.2) dir = -1;
  return { x, v, dir };
}
let phase = 0;
const winding = (t: number): number => Math.max(win(t, C[1] + 0.1, C[1] + 0.5, C[1] + 0.9, C[1] + 1.2), win(t, C[1] + 1.5, C[1] + 1.9, C[1] + 2.2, C[1] + 2.5), win(t, C[2] - 0.9, C[2] - 0.6, C[2] - 0.2, C[2] + 0.1));
const dusting = (t: number): number => win(t, C[4] + 0.2, C[4] + 0.7, C[4] + 2.2, C[4] + 2.7);
const cranking = (t: number): number => win(t, C[8] + 1.1, C[8] + 1.5, C[8] + 3.2, C[8] + 3.8);
const doorOpen = (t: number): number => smooth(C[5] - 0.1, C[5] + 0.4, t);
const guestIn = (t: number): number => smooth(C[6] + 0.1, C[6] + 2.2, t);
const started = (t: number): number => smooth(C[8] + 1.5, C[8] + 1.9, t);

run((t, dt) => {
  // light: warm shop, stormy while the door is open, warm again when the last clock starts
  const storm = doorOpen(t) * (1 - started(t));
  s0.setAttribute('stop-color', rgb(mix(toRGB('#f6ecd9'), toRGB('#aeb7c8'), storm))); s1.setAttribute('stop-color', rgb(mix(toRGB('#ecdcbc'), toRGB('#8f98ab'), storm)));
  flash.setAttribute('opacity', f(t > C[5] + 0.05 && t < C[5] + 0.4 ? 0.75 * Math.max(0, Math.sin((t - C[5] - 0.05) * 30)) : 0));
  warm.setAttribute('opacity', f(0.85 * started(t) * (0.9 + 0.1 * Math.sin(t * 5))));

  // wall clocks tick; the one she is winding spins its hands
  const near = winding(t), wx = where(t).x;
  wallClocks.forEach((c, i) => {
    const spin = Math.abs(c.x - wx) < 30 && near > 0.1 ? 14 : 1;
    c.wound += dt * spin * c.rate;
    const am = c.wound * 6.0 + i, ah = c.wound * 0.5 + i * 0.7;
    c.min.setAttribute('d', `M${c.x} ${c.y} L${f(c.x + 10 * Math.sin(am))} ${f(c.y - 10 * Math.cos(am))}`); c.hr.setAttribute('d', `M${c.x} ${c.y} L${f(c.x + 6.5 * Math.sin(ah))} ${f(c.y - 6.5 * Math.cos(ah))}`);
    if (c.pend) { const a = 0.32 * Math.sin(t * (2.6 + c.rate * 0.4) + i), len = 14; c.pend.rod.setAttribute('d', `M${c.x} ${c.y + 15} L${f(c.x + len * Math.sin(a))} ${f(c.y + 15 + len * Math.cos(a))}`); c.pend.bob.setAttribute('cx', f(c.x + len * Math.sin(a))); c.pend.bob.setAttribute('cy', f(c.y + 15 + len * Math.cos(a))); }
  });

  // the tall clock: stopped at ten past four until the end, then ticking
  const run1 = started(t), hands = run1 > 0.5 ? (t - C[8] - 1.5) : 0;
  const aH = (125 + hands * 0.5) * Math.PI / 180, aM = (60 + hands * 6) * Math.PI / 180;
  tallHr.setAttribute('d', `M${TX} ${TY + 4} L${f(TX + 7 * Math.sin(aH))} ${f(TY + 4 - 7 * Math.cos(aH))}`); tallMin.setAttribute('d', `M${TX} ${TY + 4} L${f(TX + 11 * Math.sin(aM))} ${f(TY + 4 - 11 * Math.cos(aM))}`);
  const sa = 0.34 * Math.sin((t - C[8] - 1.5) * 3.2) * run1, bx = TX + 90 * Math.sin(sa) * 0.5;
  tallRod.setAttribute('d', `M${TX} ${TY + 50} L${f(bx)} ${TY + 140}`); tallBob.setAttribute('cx', f(bx)); tallBob.setAttribute('cy', f(TY + 140));
  tallGlass.setAttribute('opacity', f(0.6 * dusting(t) * (0.5 + 0.5 * Math.sin(t * 9))));

  // the door blows open, the rain slants in
  const o = doorOpen(t), ang = o * 1.15, lx = DX + 42 - 42 * Math.cos(ang), ly = 12 * Math.sin(ang);
  leaf.setAttribute('d', `M${DX + 42} 152 L${f(lx)} ${f(152 - ly)} L${f(lx)} ${f(GROUND + ly * 0.6)} L${DX + 42} ${GROUND}Z`);
  outside.setAttribute('opacity', f(o)); rain.setAttribute('opacity', f(o * 0.8 * (1 - started(t))));
  rain.setAttribute('d', Array.from({ length: 16 }, (_, i) => { const x = DX + 4 + ((i * 37 + t * 140) % 40), y = 156 + ((i * 53 + t * 260) % 250); return `M${f(x)} ${f(y)} l-3 9`; }).join(' '));
  bell.setAttribute('d', `M${DX + 30} 150 q3 6 ${f(Math.sin(t * 16) * o * 3)} 10`);

  // the stranger walks in from the door and holds up the watch
  const gi = guestIn(t), gx = lerp(DX + 20, 205, gi), gb = Math.abs(Math.sin(t * 9)) * 1.2 * (gi < 0.98 && gi > 0.02 ? 1 : 0);
  guest.setAttribute('opacity', gi > 0.01 ? '1' : '0'); guest.setAttribute('transform', `translate(${f(gx)} ${f(GROUND - gb)}) scale(1.5)`);
  gLegs.setAttribute('d', 'M-4 -16 L-5 0 M4 -16 L5 0'); gCoat.setAttribute('d', 'M-9 -16 L-7 -50 Q0 -56 7 -50 L9 -16Z'); gHead.setAttribute('cy', '-60'); gHead.setAttribute('cx', '0');
  gHat.setAttribute('d', 'M-8 -64 L8 -64 L5 -72 Q0 -75 -5 -72Z');
  const up = smooth(C[6] + 1.6, C[6] + 2.4, t) * (1 - smooth(C[8] - 0.4, C[8] + 0.2, t));
  gArm.setAttribute('d', `M-5 -48 Q${f(-12 - 6 * up)} ${f(-38 - 16 * up)} ${f(-14 - 4 * up)} ${f(-42 - 18 * up)}`);
  watchG.setAttribute('transform', `translate(${f(-14 - 4 * up)} ${f(-46 - 18 * up)}) scale(${f(1 + 1.4 * up)})`);
  const wh = (125 * Math.PI) / 180, wm = (60 * Math.PI) / 180;
  watchHands.setAttribute('d', `M0 0 L${f(3 * Math.sin(wh))} ${f(-3 * Math.cos(wh))} M0 0 L${f(4.6 * Math.sin(wm))} ${f(-4.6 * Math.cos(wm))}`);

  // Ines: where she is and how she stands
  const w = where(t);
  const go = w.v / SPEED;
  phase += (dt / walk.period) * go;
  const dir = w.dir;
  place(fig, w.x, GROUND, dir, SCALE);
  const p = walk.pose(phase, clamp(go, 0, 1));
  const b = p.bob;
  p.feet.forEach((fo, i) => { legs[i].draw([p.hip, fo.knee, fo.ankle], [0.3, 0.8]); shoe(shoes[i], fo.ankle, fo.pitch); });
  fig.insertBefore(legs[p.front].g, coat); fig.insertBefore(shoes[p.front], coat);

  const kF = p.feet[p.front].knee, aF = p.feet[p.front].ankle;
  const sh: Vec = [41, 41 + b], hemY = 92;
  const fx = Math.max(kF[0] + 2.4, 46.4);
  coat.setAttribute('d', `M${f(sh[0] - 6)} ${f(sh[1] + 1)} Q${f(sh[0] - 1)} ${f(sh[1] - 2.4)} ${f(sh[0] + 5)} ${f(sh[1] + 1)} L${f(fx - 0.6)} ${f(70 + b)} Q${f(fx)} ${f(82 + b * 0.5)} ${f(Math.max(fx, aF[0] - 4))} ${hemY} L${f(30.6)} ${hemY + 1} L${f(33.2)} ${f(70 + b)}Z`);
  coatSeam.setAttribute('d', `M${f(sh[0] + 2.6)} ${f(sh[1] + 4)} L${f(sh[0] + 3.8)} ${f(66 + b)}`);
  coat.setAttribute('fill', PAPER);
  const hc: Vec = [42.6, 31.6 + b];
  head.setAttribute('cx', f(hc[0])); head.setAttribute('cy', f(hc[1]));
  hat.setAttribute('d', `M${f(hc[0] - 3)} ${f(hc[1] - 5.2)} a3.2 3.2 0 1 0 6.4 0 a3.2 3.2 0 1 0 -6.4 0Z`);
  scarf.setAttribute('d', `M${f(hc[0] - 4.6)} ${f(hc[1] + 4.6)} Q${f(hc[0])} ${f(hc[1] + 8.4)} ${f(hc[0] + 4)} ${f(hc[1] + 4.8)} L${f(hc[0] + 4.4)} ${f(hc[1] + 7.6)} Q${f(hc[0])} ${f(hc[1] + 11)} ${f(hc[0] - 4.8)} ${f(hc[1] + 7.4)}Z`);
  const flow = tail.step(-6 - walk.speed * 0.08 * clamp(go, 0, 1) - Math.sin(t * 0.8) * 1.2 + Math.sin(t * 9) * 0.6, dt);
  scarfTail.setAttribute('d', `M${f(hc[0] - 3.6)} ${f(hc[1] + 6)} Q${f(hc[0] - 6 + flow * 0.4)} ${f(hc[1] + 9)} ${f(hc[0] - 4 + flow)} ${f(hc[1] + 16 + flow * 0.2)} L${f(hc[0] - 1 + flow * 0.9)} ${f(hc[1] + 16.6 + flow * 0.2)} Q${f(hc[0] - 3 + flow * 0.3)} ${f(hc[1] + 10)} ${f(hc[0] - 0.8)} ${f(hc[1] + 7.4)}Z`);
  const sc = '#b3412d'; scarf.setAttribute('fill', sc); scarfTail.setAttribute('fill', sc);


  // arms: far arm swings; near arm winds the clocks, dusts the glass, cranks the tall clock
  const legSwing = (p.feet[0].ankle[0] - 40) / (walk.stride / 2);
  const farA = armSwing[0].step(-legSwing * 16 * clamp(go, 0, 1), dt) * Math.PI / 180;
  const nearA = armSwing[1].step(legSwing * 14 * clamp(go, 0, 1), dt) * Math.PI / 180;
  const shF: Vec = [sh[0] - 1, sh[1] + 2], shN: Vec = [sh[0] + 1.6, sh[1] + 2.4];
  const elbF: Vec = [shF[0] + 17 * Math.sin(farA), shF[1] + 17 * Math.cos(farA)];
  farArm.draw([shF, elbF, [elbF[0] + 16 * Math.sin(farA + 0.25), elbF[1] + 16 * Math.cos(farA + 0.25)]], [0.2, 0.5]);
  const elbN0: Vec = [shN[0] + 17 * Math.sin(nearA), shN[1] + 17 * Math.cos(nearA)];
  const hand0: Vec = [elbN0[0] + 16 * Math.sin(nearA + 0.1), elbN0[1] + 16 * Math.cos(nearA + 0.1)];
  const toFig = (tx: number, ty: number): Vec => [40 + (tx - w.x) / SCALE * dir, 120 + (ty - GROUND) / SCALE];
  const reach = winding(t), dust = dusting(t), crank = cranking(t);
  const nearClock = wallClocks.reduce((best, c) => (Math.abs(c.x - w.x) < Math.abs(best.x - w.x) ? c : best), wallClocks[0]);
  let hand: Vec = hand0;
  hand = [lerp(hand[0], toFig(nearClock.x, 238)[0], reach), lerp(hand[1], toFig(nearClock.x, 238)[1], reach)];
  const dustT = toFig(TX + 6 * Math.sin(t * 7), TY + 6 + 6 * Math.cos(t * 5));
  hand = [lerp(hand[0], dustT[0], dust), lerp(hand[1], dustT[1], dust)];
  const crankT = toFig(TX + 4 * Math.sin(t * 8), TY + 70 + 4 * Math.cos(t * 8));
  hand = [lerp(hand[0], crankT[0], crank), lerp(hand[1], crankT[1], crank)];
  const elb = joint(shN, hand, 17, 16, 1);
  nearArm.draw([shN, elb, hand], [0.2, 0.4]);
});
