// Film 5, part 7 (286.6 to 347.4 s): she tells him the plan of the king, by a small fire
import * as Q from "./kit.js"; import { L5 } from "./part3.js"; import { SX, SY, SD, HAND, N6, sitN, steed, med, talk, at6, face6, RZ } from "./part6.js"; const { K, troy, giant, cam, folk, crowd, fx, sea, sh, pose, HARD, WOW, SMILE, KIND, SAD, gz, move, hp, list, army, V, lerp, clamp, seg, ease, says, mir, shake, FL, hin } = Q;
const FX_ = SX + 25, FY = SY - 24, fire = s => move(s, "fire", { at: [FX_, FY, gz(FX_, FY)], s: 3.4 });
const S7 = (t, o = {}) => { const s = N6(t, o); fire(s); return s; };
const her = (t, c, u, e, o = {}) => { const s = S7(t, { star: "medusa", key: 2.0, keyc: [1, .74, .50] }), a = sitN(s, t), at = steed(s, a); med(s, at, { t, ...o }); e(at); return s; };
const he = (t, c, u, o, m = {}) => { const s = S7(t), a = sitN(s, t, o), at = steed(s, a); med(s, at, { t, ...m }); face6(c, u); return s; };
const SORROW = { eyebrows_left_inner_up: 1, eyebrows_right_inner_up: 1, mouth_corner_depressor: .4 };
const HD = [-168, 318];   // the hill that is a hand
export const PART7 = [
  sh(286.6, 289.2, 40, (c, t, u) => { const s = S7(t), a = sitN(s, t, { face: { ...KIND, lid: .95 } }), at = steed(s, a); med(s, at, { t, face: L5(t, 286.6, 289) }); cam(c, u, [SX + 46, SY - 52, 9], [SX + 5, SY - 4, 18.5], [SX + 42, SY - 49, 9.5], [SX + 5, SY - 4, 19]); return s; }),
  sh(289.2, 292.0, 15, (c, t, u) => her(t, c, u, at => cam(c, u, at6(at, 4.6, 1.0, 1.55), at6(at, 0, 0, 1.45), at6(at, 3.9, .8, 1.55), at6(at, 0, 0, 1.5)), { face: { ...L5(t, 289.2, 292), ...SORROW }, look: [.2, -.2] })),
  sh(292.0, 294.7, 24, (c, t, u) => he(t, c, u, { head: [.18, -.1, .04], face: { ...WOW, lid: lerp(.9, 1.05, u), mouth: "flat" } }, { face: L5(t, 292, 294.5) })),
  sh(294.7, 298.6, 14, (c, t, u) => her(t, c, u, at => cam(c, u, at6(at, 4.2, -1.4, 1.5), at6(at, 0, 0, 1.48), at6(at, 3.6, -1.2, 1.5), at6(at, 0, 0, 1.52)), { face: { ...L5(t, 294.88, 298.4), ...SORROW }, look: [-.2, -.1] })),
  sh(298.6, 300.6, 24, (c, t, u) => he(t, c, u, { head: [.20, -.1, .08], face: { ...SAD, lid: .92, mouth: says(t, 298.72, 300.3, "flat") } })),
  sh(300.6, 302.3, 11, (c, t, u) => her(t, c, u, at => cam(c, u, at6(at, 3.9, .3, 1.5), at6(at, 0, 0, 1.55), at6(at, 3.5, .3, 1.5), at6(at, 0, 0, 1.55)), { face: { ...L5(t, 300.81, 301.4), ...SORROW }, look: [.1, -.3] })),
  // the hill
  sh(302.3, 304.3, 30, (c, t, u) => { const s = S7(t), k = ease(t, 302.4, 303.8), a = sitN(s, t, { tie: Q.tie4(t, {}, -1), head: [lerp(.18, -.06, k), lerp(-.1, .9, k), 0], face: { ...WOW, lid: .95, mouth: "flat" } }), at = steed(s, a); med(s, at, { t }); cam(c, u, [SX + 34, SY - 24, 24], [SX + 1, SY, 26]); return s; }),
  sh(304.3, 306.4, 34, (c, t, u) => { const s = N6(t, { nokey: 1, ev: .25 }); cam(c, u, [-60, 30, 60], [HD[0], HD[1], 48], [-66, 44, 62], [HD[0], HD[1], 50]); return s; }),
  sh(306.4, 308.6, 28, (c, t, u) => { const s = N6(t, { nokey: 1, ev: .35 }); cam(c, u, [-92, 108, 74], [HD[0], HD[1], 56], [-104, 140, 80], [HD[0], HD[1], 58]); return s; }),
  sh(308.6, 311.2, 14, (c, t, u) => her(t, c, u, at => cam(c, u, at6(at, 4.4, 1.2, 1.5), at6(at, 0, 0, 1.45), at6(at, 4.0, 1.0, 1.5), at6(at, 0, 0, 1.5)), { face: { ...L5(t, 308.74, 311), ...SORROW }, look: [.3, 0], rz: 14 })),
  sh(311.2, 313.45, 40, (c, t, u) => { const s = N6(t, { nokey: 1, ev: .3 }); cam(c, u, [40, -250, 90], [-40, 300, 44], [10, -240, 96], [-60, 300, 46]); return s; }),
  sh(313.45, 315.95, 24, (c, t, u) => he(t, c, u, { head: [.22, -.12, .08], face: { ...KIND, lid: .92, mouth: says(t, 313.57, 315.7, "flat") } })),
  sh(315.95, 320.35, 12, (c, t, u) => her(t, c, u, at => cam(c, u, at6(at, 4.6, .5, 1.45), at6(at, 0, 0, 1.45), at6(at, 3.4, .4, 1.5), at6(at, 0, 0, 1.53)), { face: { ...L5(t, 316.05, 319.9), ...SORROW }, look: [0, -.35], bf: 1 })),
  // the letters on the belly
  sh(320.35, 322.9, 30, (c, t, u) => { const s = S7(t), a = sitN(s, t, { tie: Q.tie4(t, {}, -1), head: [.34, -.08, .16], face: { ...WOW, lid: lerp(.9, .75, u), mouth: "flat", look: [0, -.06] } }), at = steed(s, a); med(s, at, { t }); cam(c, u, [SX + 38, SY - 16, 13], [SX + 7, SY - 8, 21], [SX + 35, SY - 16, 13], [SX + 7, SY - 8, 21.4]); return s; }),
  sh(322.9, 325.65, 24, (c, t, u) => { const s = S7(t, { star: "none" }), a = sitN(s, t), at = steed(s, a), P_ = (...q) => hin(at, RZ, q); move(s, "lamp", { at: P_(-7, 4.5, 2.0), to: P_(-.8, 0, 3.8), e: 560, s: 1.6, col: [1, .74, .48] }); med(s, at, { t }); cam(c, u, P_(-10, 2.6, 3.4), P_(-.8, .2, 4.4), P_(-7.2, -.6, 3.2), P_(-.8, -.05, 4.2)); return s; }),
  sh(325.65, 327.4, 22, (c, t, u) => he(t, c, u, { head: [.26, -.1, 0], face: { ...HARD, lid: .85, mouth: says(t, 325.83, 327.1, "flat") }, feel: { up: .6 } })),
  sh(327.4, 329.4, 9, (c, t, u) => her(t, c, u, at => cam(c, u, at6(at, 4.4, .6, 1.8), at6(at, .1, .05, 1.76)), { so: { L: t < 328.2 ? talk(t) : 0, R: t > 328.27 ? talk(t) : 0 } })),
  sh(329.4, 331.15, 40, (c, t, u) => { const s = S7(t), a = sitN(s, t, { head: [.1, -.1, 0], face: KIND }), at = steed(s, a); med(s, at, { t, so: { R: talk(t) } }); cam(c, u, [FX_ + 9, FY - 20, 3], [SX + 8, SY - 6, 15], [FX_ + 6, FY - 20, 3], [SX + 8, SY - 6, 16]); return s; }),
  sh(331.15, 332.45, 34, (c, t, u) => { const s = S7(t), a = sitN(s, t, { head: [.02, .7, 0], face: { ...SAD, lid: .9 } }), at = steed(s, a); med(s, at, { t }); sea(s); cam(c, u, [SX - 22, SY + 34, 32], [SX + 22, SY - 80, 14]); return s; }),
  sh(332.45, 335.2, 24, (c, t, u) => he(t, c, u, { head: [.22, -.1, .06], face: { ...KIND, worry: .4, mouth: says(t, 332.53, 334.9, "flat") } })),
  sh(335.2, 338.4, 32, (c, t, u) => { const s = S7(t), k = ease(t, 335.4, 336.4), a = sitN(s, t, { lean: .16 * k, head: [.26, -.06, 0], face: { ...HARD, lid: .85, mouth: says(t, 335.47, 338.4, "smile") } }), at = steed(s, a); med(s, at, { t, look: [0, .4] }); cam(c, u, [SX + 32, SY - 34, 26], [SX + 4, SY - 5, 25], [SX + 28, SY - 32, 26], [SX + 4, SY - 5, 25.4]); return s; }),
  sh(338.4, 340.7, 12, (c, t, u) => her(t, c, u, at => cam(c, u, at6(at, 3.9, .3, 1.5), at6(at, 0, 0, 1.52)), { face: { eyebrows_left_inner_up: lerp(1, .5, u), eyebrows_right_inner_up: lerp(1, .5, u), mouth_corner_puller: .3 * u, mouth_open: .08 }, look: [0, .3] })),
  sh(340.7, 342.6, 20, (c, t, u) => he(t, c, u, { head: [.22, -.1, -.08], face: { ...SMILE, lid: .85, mouth: says(t, 340.7, 342.4, "smile") } })),
  sh(342.6, 345.02, 9, (c, t, u) => her(t, c, u, at => cam(c, u, at6(at, 4.6, -.4, 2.0), at6(at, .1, 0, 1.78)), { so: { K: talk(t) } })),
  sh(345.02, 347.35, 10, (c, t, u) => { const s = her(t, c, u, at => cam(c, u, at6(at, 4.6, .9, 1.8), at6(at, .1, 0, 1.75), at6(at, 5.4, 1.1, 1.8), at6(at, .1, 0, 1.7)), { so: { R: t < 346.9 ? talk(t) : 0 }, face: { mouth_corner_puller: .6 } }); s.post.black = seg(t, 346.8, 347.3); return s; }),
];
