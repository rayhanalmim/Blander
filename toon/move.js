// How people move, for film 4 and every film after it: a real walk, a real run, feet on the ground, and a face that lives.
// Rules (tools/walkcheck.js tests them): a foot on the ground never slides, never goes into the ground, and the legs can always reach it.
import { V } from "./kit.js"; import { foot, STAND } from "../film/props.js";
const S_ = x => { x = Math.min(1, Math.max(0, x)); return x * x * (3 - 2 * x); }, mod = x => ((x % 1) + 1) % 1, TAU = Math.PI * 2, mixn = (a, b, k) => a + (b - a) * k, cl = (x, a, b) => Math.min(b, Math.max(a, x));
const H = .082, HEEL = -.075, BALL = .080;   // his ankle over the sole; heel and ball of the shoe, seen from the ankle
const over = (zp, pitch) => { const c = Math.cos(pitch), s = Math.sin(pitch); return { y: H * c + zp * s, z: -(-H * s + zp * c) }; };   // where the ankle is when the shoe turns round a point of its sole that stays on the ground
// one foot. p: 0 the heel touches .. D the toes leave .. 1. g: D part of the step on the ground, L metres for two steps, front: where the heel lands, off: how far the heel rises before the toes leave, hit: toes up when the heel lands, high: how high the foot swings, kick: the foot turns back in the swing (running)
function footAt(p, g) {
  const st = q => { const z0 = g.front - g.L * q, hit = -g.hit * (1 - S_(q / (g.D * .22))), up = g.off * S_((q - g.D * .50) / (g.D * .50)) ** 1.25;
    if (hit < -.0005) { const o = over(HEEL, hit); return { z: z0 + HEEL + o.z, y: o.y, pitch: hit, toe: 0 }; } const o = over(BALL, up); return { z: z0 + BALL + o.z, y: o.y, pitch: up, toe: up }; };
  if (p <= g.D) return st(p);
  const u = (p - g.D) / (1 - g.D), a = st(g.D), b = st(0), e = 1e-3, W = 1 - g.D, va = (a.z - st(g.D - e).z) / e * W, vb = (st(e).z - b.z) / e * W, h = (P, Q, m, n) => (2 * u ** 3 - 3 * u * u + 1) * P + (u ** 3 - 2 * u * u + u) * m + (3 * u * u - 2 * u ** 3) * Q + (u ** 3 - u * u) * n;   // the swing starts and ends as fast as the ground moves: no jerk
  const pitch = u < .30 ? mixn(a.pitch, a.pitch + g.kick, S_(u / .30)) : mixn(a.pitch + g.kick, b.pitch, S_((u - .30) / .62)); let y = mixn(a.y, b.y, S_(u)) + g.high * Math.sin(Math.PI * u ** g.early) ** 1.2;
  y = Math.max(y, .026 * Math.sin(Math.PI * u) ** .6 + Math.max(over(BALL, pitch).y, over(HEEL, pitch).y, over(.150, pitch).y - .07 * Math.sin(a.toe * (1 - S_(u / .35)))));   // the toes never touch on the way
  return { z: h(a.z, b.z, va, vb), y, pitch, toe: a.toe * (1 - S_(u / .35)) };
}
const LEG = .797;   // the longest leg that still looks soft in the knee
function body(ph, g, k) {   // both feet, and a pelvis that rises over the standing leg, goes to its side, and turns with the step
  const R = footAt(mod(ph), g), Lf = footAt(mod(ph + .5), g), c1 = Math.cos(TAU * ph), s1 = Math.sin(TAU * ph), sway = g.sway * Math.sin(TAU * (ph - g.D / 2 + .25)), feet = [R, Lf].map((f, i) => ({ at: V((i ? 1 : -1) * g.wide, f.y, f.z), yaw: (i ? 1 : -1) * .09, pitch: f.pitch, toe: f.toe, pole: V((i ? 1 : -1) * .10, .1, 1) }));
  let py = g.tall + g.bob * Math.cos(2 * TAU * (ph - g.top)); for (let j = 0; j < 2; j++) { const dz = feet[j].at.z, dx = feet[j].at.x - ((j ? 1 : -1) * .080 - sway); py = Math.min(py, feet[j].at.y + Math.sqrt(Math.max(.1, LEG * LEG - dz * dz - dx * dx)) + .02); }
  return { feet, pelvis: V(-sway, py, 0), hipTurn: g.hip * Math.cos(TAU * (ph - .02)), hipTilt: -g.tilt * Math.sin(TAU * (ph - g.D / 2 + .25)), c1, s1 };
}
// ---- the walk. x: metres on the way (js units), k: 1 a normal step, .6 small slow steps, 1.2 long ones
export const strideW = k => 1.12 * Math.max(.25, k) ** .62;
export function stepReal(x, k = 1, o = {}) {
  const L = strideW(k), a = cl(.25 + .75 * k, .3, 1.15), g = { L, D: .62, front: L * .62 * .47, off: .62 * a, hit: .34 * a, high: .050 * a, early: .8, kick: .14, wide: .078, sway: .020, tall: .872, bob: .013 * a, top: .31, hip: .11 * a, tilt: .030 * a, ...o.g }, ph = x / L + (o.ph ?? 0), b = body(ph, g, k), arm = Math.cos(TAU * (ph - .03)) * a;
  const h = s => { const q = -s * arm, f = Math.max(0, q), r = Math.max(0, -q); return { at: V(-s * (.272 - .035 * f), .848 + .085 * f + .012 * r, .075 + .215 * f - .185 * r), pole: V(-s * .45, 0, -1), dir: V(s * (.05 + .22 * f), -1, .22 + .75 * f - .10 * r), palm: V(s, 0, .12), curl: .62 }; };   // s 1: his right hand. It comes to the front when the left foot does
  return { ...STAND, pelvis: b.pelvis, hipTurn: b.hipTurn, hipTilt: b.hipTilt, turn: -.085 * arm, tilt: -.35 * b.hipTilt, lean: .035 + .02 * k, head: [-.012 + .012 * Math.cos(2 * TAU * ph), .045 * arm, -.5 * b.hipTilt], hands: [h(1), h(-1)], feet: b.feet };
}
// ---- the run: there is a moment when both feet are in the air
export const strideR = k => 2.55 * (k / 1.55) ** .6;
export function runReal(x, k = 1.55, o = {}) {
  const L = strideR(k), g = { L, D: .27, front: L * .27 * .40, off: .85, hit: .10, high: .205, early: .62, kick: .75, wide: .060, sway: .010, tall: .845, bob: -.034, top: .135, hip: .20, tilt: .045, ...o.g }, ph = x / L + (o.ph ?? 0), b = body(ph, g, k), arm = Math.cos(TAU * (ph - .06));
  const hh = e => { const q = e * arm, f = Math.max(0, q), r = Math.max(0, -q); return { at: V(e * (.235 - .055 * f + .03 * r), 1.00 + .20 * f - .03 * r, .16 + .20 * f - .25 * r), pole: V(e * .6, -.35, -1), dir: V(-e * (.15 + .25 * f), .25 + .55 * f - .30 * r, 1), palm: V(-e, 0, .1), curl: .95 }; };
  return { ...STAND, pelvis: b.pelvis, hipTurn: b.hipTurn, hipTilt: b.hipTilt, turn: -.17 * arm, tilt: 0, lean: .21, hands: [hh(-1), hh(1)], feet: b.feet, head: [-.13, .10 * arm, 0] };
}
// he comes to a stop: the last part of the way becomes his stand. x: where he is, X: where he stops
export function arrive(x, X, k, stand) {   // the last step ends with his right foot under him
  if (x >= X - 1e-4) return stand; const L = strideW(k), left = X - x, at_ = q => stepReal(q, k, { ph: .30 - X / L }), w = at_(x), z = at_(X).feet[0], s0 = stand.feet[0], q = S_(1 - left / (L * .32)), h = S_((L * .60 - left) / (L * .28)); if (h <= 0) return w;
  // the right foot goes to its last place while it is in the air (h), so it does not move any more when it stands. The left one swings to its place
  const R = { ...w.feet[0], at: w.feet[0].at.clone().addScaledVector(s0.at.clone().sub(z.at), h), yaw: w.feet[0].yaw + ((s0.yaw ?? 0) - z.yaw) * h }; if (q <= 0) return { ...w, feet: [R, w.feet[1]] };
  const v = (a, b) => a.clone().lerp(b, q), n = (a, b) => mixn(a ?? 0, b ?? 0, q), f = w.feet[1], s1 = stand.feet[1], e = s1.at.clone().add(V(0, 0, left));
  return { ...stand, pelvis: v(w.pelvis, stand.pelvis), hipTurn: n(w.hipTurn, stand.hipTurn), hipTilt: n(w.hipTilt, stand.hipTilt), turn: n(w.turn, stand.turn), tilt: n(w.tilt, stand.tilt), lean: n(w.lean, stand.lean), head: w.head.map((a, i) => n(a, stand.head[i])), hands: w.hands.map((h, i) => { const s = stand.hands[i]; return { at: v(h.at, s.at), pole: v(h.pole, s.pole), dir: v(h.dir, s.dir), palm: v(h.palm, s.palm), curl: Array.isArray(s.curl) ? s.curl : n(h.curl, s.curl) }; }), feet: [R, { ...s1, at: v(f.at, e).add(V(0, .035 * Math.sin(Math.PI * q), 0)), yaw: n(f.yaw, s1.yaw), pitch: n(f.pitch, s1.pitch), toe: n(f.toe, 0) }] };
}
// ---- small steps on the spot: he turns or moves to the side, and every foot is lifted and put down, it never glides. A, B: { at, ry }, k: 0..1, p: the pose of the body. A.p, B.p: the first and the last pose, when he also gets up or kneels
export function shift(A, B, k, p, high = .055) {
  const D = B.at.distanceTo(A.at), n = Math.max(1, Math.ceil(D / .42), Math.ceil(Math.abs(B.ry - A.ry) / .95)), at = A.at.clone().lerp(B.at, k), ry = mixn(A.ry, B.ry, k), out = Math.sin(B.ry + .3) * (B.at.x - A.at.x) + (B.ry - A.ry) > 0 ? 1 : 0;   // the foot on the side he goes to is the first
  const feet = p.feet.map((f0, i) => { const slot = k * n * 2 - (i === out ? 0 : 1), j = Math.max(0, Math.min(n, Math.floor(slot / 2))), fr = slot < 0 || j >= n ? 0 : cl(slot - 2 * j, 0, 1), u = Math.min(1, (j + S_(fr)) / n), y = mixn(A.ry, B.ry, u), fa = A.p?.feet[i], fb = B.p?.feet[i], f = fa && fb ? { ...f0, at: fa.at.clone().lerp(fb.at, u), yaw: mixn(fa.yaw ?? 0, fb.yaw ?? 0, u), pitch: mixn(fa.pitch ?? 0, fb.pitch ?? 0, u) } : f0, x = A.at.x + (B.at.x - A.at.x) * u + f.at.x * Math.cos(y) + f.at.z * Math.sin(y) - at.x, z = A.at.z + (B.at.z - A.at.z) * u - f.at.x * Math.sin(y) + f.at.z * Math.cos(y) - at.z;
    return { ...f, at: V(x * Math.cos(ry) - z * Math.sin(ry), f.at.y + high * Math.sin(Math.PI * fr), x * Math.sin(ry) + z * Math.cos(ry)), yaw: (f.yaw ?? 0) + y - ry }; });
  const b = .5 * Math.sin(Math.PI * 2 * k * n) * .03 * (k > 0 && k < 1 ? 1 : 0); return { at, ry, p: { ...p, feet, pelvis: p.pelvis.clone().add(V(b, -.012 * Math.sin(Math.PI * k), 0)) } };
}
export const way = (x, z, ry, w) => V(x + Math.sin(ry) * w, 0, z + Math.cos(ry) * w);   // where he is after w metres, always in the direction he looks
// ---- life: eyes that look around, lids that blink like ours, a head that follows the eyes. All from t and a number for the person, so every picture is the same each time. toon/life.py does the same for the people made in Blender
const hs = (i, s) => { const v = Math.sin(i * 127.1 + s * 311.7 + 17.3) * 43758.5453; return v - Math.floor(v); };
const target = (i, s) => hs(i, s) < .42 ? [0, 0] : [(hs(i, s + 1) * 2 - 1) * .95, (hs(i, s + 2) * 2 - 1) * .55 - .08];   // four times of ten he looks straight at the thing in front of him
const CELL = 1.35, when = (i, s) => (i + .12 + .70 * hs(i, s + 3)) * CELL;
export function eyesAt(t, s = 1, slow = .055) { let i = Math.floor(t / CELL); if (t < when(i, s)) i--; const a = target(i - 1, s), b = target(i, s), k = S_((t - when(i, s)) / slow), j = Math.floor(t * 2.3 + s); return [0, 1].map(n => mixn(a[n], b[n], k) + .05 * (hs(j, s + 5 + n) * 2 - 1)); }   // eyes jump, they do not swim; small jumps in between
const BC = 3.1, shut = d => d < 0 || d > .24 ? 1 : d < .075 ? 1 - S_(d / .075) : d < .11 ? 0 : S_((d - .11) / .13);   // fast down, slower up
export function lidAt(t, s = 1) { let k = 1; for (let i = Math.floor(t / BC) - 1; i <= Math.floor(t / BC); i++) { const a = (i + .1 + .8 * hs(i, s + 9)) * BC; k = Math.min(k, shut(t - a)); if (hs(i, s + 10) < .22) k = Math.min(k, shut(t - a - .30)); } return k; }
export const headAt = (t, s = 1) => { const e = [0, 1, 2].map(q => eyesAt(t - .10 - q * .12, s, .30)); return [0, 1].map(n => (e[0][n] + e[1][n] + e[2][n]) / 3); };   // the head comes a little later than the eyes
// what the mouth does. L: LIPS24 of the film, who: letters of the people that may speak
export function lipsAt(L, t, who) { for (const [w, a, o, r] of L) { if (who && !who.includes(w)) continue; const f = (t - a) * 24; if (f < 0 || f > o.length - 1) continue; const i = Math.floor(f), k = f - i, g = q => mixn(+q[i], +(q[i + 1] ?? 0), k) / 9; return [g(o), g(r)]; } return null; }
// ---- the feet and the ground. g(x, z): height of the ground in the space of the shot. Every foot stands on the ground under it, the hips follow the lower foot
export function ground(p, at, ry, g, s = 1) {
  const c = Math.cos(ry), n = Math.sin(ry), W = (x, z) => [at.x + (x * c + z * n) * s, at.z + (-x * n + z * c) * s], q = p.feet.map(f => { const h = d => { const [x, z] = W(f.at.x + d * Math.sin(f.yaw), f.at.z + d * Math.cos(f.yaw)); return (g(x, z) - at.y) / s; }, a = h(-.07), b = h(.13), hi = Math.max(h(0), (a * .13 + b * .07) / .20), sl = Math.atan2(b - a, .20); return { up: hi, sl: cl(sl, -.45, .45) }; }), lo = Math.min(q[0].up, q[1].up);
  return { ...p, pelvis: p.pelvis.clone().add(V(0, mixn(lo, (q[0].up + q[1].up) / 2, .25), 0)), feet: p.feet.map((f, i) => ({ ...f, at: f.at.clone().add(V(0, q[i].up, 0)), pitch: (f.pitch ?? 0) - q[i].sl })) };
}
