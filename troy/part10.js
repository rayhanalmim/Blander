// Film 5, part 10 (448.4 to 498.3 s): one white fingertip, and the thing Kevin saw
import * as Q from "./kit.js"; import { L5, SM, SLY, SORRY } from "./part3.js"; import { TW, tower, kids } from "./part4.js"; import { D_, steed8, king8, QZ } from "./part8.js"; import { lane, ROWS, holder, LEAN, HX9, HY9, HOLD } from "./part9.js"; import { talk } from "./part6.js"; const { K, troy, giant, cam, folk, crowd, fx, sea, sh, pose, gz, move, hp, list, army, rnd, V, lerp, clamp, seg, ease, shake } = Q;
export const TIPV = Q.lp(HX9, HY9, 128, [-72.9, -61.8, 31.9]);   // the end of the highest finger of his right hand when he holds the tower (looked up in the shape)
export const stoned = (s, t, o = {}) => { const a = holder(s, t, { tie: Q.tie4(446.2), ...o }), h = hp(a, TIPV); fx(s, { stone: 90, tie: 90, tip: [h[0], h[1], h[2], 1.75], inv: 1, ...(o.fx ?? {}) }); return [a, h]; };
const both = s => { tower(s, LEAN); };
// Medusa has run to his feet, before the wall; Cassandra waits there
export const MX = -66, MY = -108, MZ = () => gz(MX, MY), CXX = -63.6, CYY = -108.6;
export const med10 = (s, t, o = {}) => folk(s, "medusa", o.pose ?? "calm", o.x ?? MX, o.y ?? MY, o.rz ?? 40, { more: { bf: 0 }, face: o.face ?? {}, look: o.look ?? [0, 0], pose: { so: o.so ?? {}, wind: o.wind ?? [0, .10] } });
export const cass10 = (s, o = {}) => folk(s, "cass", o.pose ?? "calm", CXX, CYY, o.rz ?? -50, { face: o.face ?? {}, look: o.look ?? [0, 0] });
const CL = { eyes_closed: 1 };
const E10 = (t, o = {}, v = {}) => D_(t, o, v), duo = (t, c, u, star, e, m = {}, k = {}) => { const s = E10(t, { star }); med10(s, t, { ...m, face: { ...CL, ...(m.face ?? {}) } }); cass10(s, k); e(s, MZ()); return s; };
const SN = (t, c, u, so, m = {}) => duo(t, c, u, "medusa", (s, z) => cam(c, u, [MX + 1.6, MY - 4.1, z + 1.9], [MX + .05, MY, z + 1.70], [MX + 1.45, MY - 3.8, z + 1.9], [MX + .05, MY, z + 1.70]), { so, rz: 14, ...m });
export const PART10 = [
  sh(448.37, 451.95, 16, (c, t, u) => { const s = E10(t, { star: "king" }, { stalls: 0 }); steed8(s); king8(s, "wide", { rz: -30, face: L5(t, 448.4, 451.6, SM), look: [-.1, .3] }); army(s, lane(ROWS("mirror", 0), [1.0, -63.6], [2.9, -60])); cam(c, u, [1.0, -63.6, 4.4], [2.9, -60, 4.38], [1.4, -62.9, 4.4], [2.9, -60, 4.42]); return s; }),
  sh(451.95, 454.3, 32, (c, t, u) => { const s = E10(t); tower(s, LEAN); stoned(s, t); kids(s, LEAN, { rz: -50, pose: "stand", face: SORRY }); cam(c, u, [-44, -30, 40], [-76, -66, 34], [-46, -33, 41], [-76, -66, 34]); return s; }),
  sh(454.3, 456.4, 20, (c, t, u) => { const s = E10(t, { star: "general" }, { stalls: 0 }), k = t > 455.6; folk(s, "general", k ? "bow" : "shield", -8, -64.5, -60, { z: QZ, face: SORRY, look: [0, k ? -.3 : .2] }); army(s, lane(ROWS("mirror", 0), [-12.6, -67.6], [-8, -64.5], 1.2)); if (!k) army(s, [["sol", "mirror", 0, "mirror", -9.8, -63.0, -70, 0, QZ]]); cam(c, u, [-12.6, -67.6, 4.4], [-7.6, -64.3, 4.1], [-12.0, -67.2, 4.4], [-7.6, -64.3, 4.1]); return s; }),
  sh(456.4, 460.75, 34, (c, t, u) => { const s = E10(t, { nokey: 1, star: "none" }, { stalls: 0 }), n = Math.floor(84 * ease(t, 457.4, 460.2) ** 1.5); const A = ROWS("mirror", 0), B = ROWS("stand", 0, "none"); army(s, A.map((q, i) => (i * 37) % 84 < n ? B.find(b => b[4] === q[4]) ?? q : q)); list(s, "shields", A.filter((q, i) => (i * 37) % 84 < n).map(q => [q[4] - .7, q[5] - .4, QZ + .04, q[6]])); steed8(s); cam(c, u, [-6.6, -73.4, 6.4], [.5, -60, 3.6], [-7.6, -74.6, 8.6], [.5, -60, 3.4]); return s; }),
  sh(460.75, 463.05, 16, (c, t, u) => { const s = E10(t, { star: "king" }, { stalls: 0 }); steed8(s); king8(s, "shout", { rz: -10, face: L5(t, 460.86, 462.8, { eyebrows_left_down: .9, eyebrows_right_down: .9 }) }); army(s, ROWS("stand", 0, "none")); cam(c, u, [2.0, -64.0, 4.5], [2.9, -60, 4.35], [2.2, -63.4, 4.5], [2.9, -60, 4.38]); return s; }),
  // she runs out of the gate, along the wall
  sh(463.05, 466.7, 30, (c, t, u) => { const s = E10(t, { star: "medusa" }, { gate: 1 }), k = (t - 463.05) * 5.2, x = -2 - k * .9, y = -102 - k * .30; med10(s, t, { x, y, rz: -72, pose: ["run", ((t * 1.7) % 1 * 8 | 0) / 8], face: CL, wind: [0, .5] }); tower(s, LEAN); stoned(s, t); cam(c, u, [x + 5, y - 11, 4.4], [x - 3, y + 1, 4.4], [x + 5, y - 10.5, 4.4], [x - 5, y + 1, 5.6]); return s; }),
  sh(466.7, 469.75, 22, (c, t, u) => duo(t, c, u, "cass", (s, z) => cam(c, u, [MX + .2, MY - 5.0, z + 1.6], [MX + 1.3, MY - .2, z + 1.35], [MX + .4, MY - 4.5, z + 1.6], [MX + 1.3, MY - .2, z + 1.38]), { face: L5(t, 468.88, 469.6, SORRY), pose: "scared" }, { face: L5(t, 466.81, 468.6) })),
  sh(469.75, 473.1, 16, (c, t, u) => duo(t, c, u, "cass", (s, z) => cam(c, u, [CXX - 1.5, CYY - 3.4, z + 1.6], [CXX, CYY, z + 1.42], [CXX - 1.2, CYY - 2.9, z + 1.6], [CXX, CYY, z + 1.46]), {}, { rz: -20, face: L5(t, 469.8, 472.8, SORRY), look: [t < 471 ? 0 : -.3, t < 471 ? 0 : .3] })),
  sh(473.1, 475.65, 12, (c, t, u) => SN(t, c, u, { K: talk(t) })),
  sh(475.65, 478.0, 13, (c, t, u) => SN(t, c, u, { L: t < 477 ? talk(t) : 0 }, { face: t > 477.2 ? { ...L5(t, 477.21, 477.6), eyebrows_left_up: .8, eyebrows_right_up: .8 } : {} })),
  sh(478.0, 479.3, 14, (c, t, u) => duo(t, c, u, "medusa", (s, z) => cam(c, u, [MX + .6, MY - 3.4, z + 1.55], [MX, MY, z + 1.5], [MX + .5, MY - 3.1, z + 1.55], [MX, MY, z + 1.52]), { rz: 10, face: { ...L5(t, 478.13, 479), eyebrows_left_up: 1 } })),
  sh(479.3, 483.2, 12, (c, t, u) => SN(t, c, u, { K: t < 481 ? 0 : .4 }, {})),
  // the white fingertip
  sh(483.2, 486.0, 28, (c, t, u) => { const s = E10(t); tower(s, LEAN); const [a, h] = stoned(s, t); cam(c, u, [h[0] + 20, h[1] - 23, h[2] + 1], [h[0] - 1, h[1], h[2] - 5], [h[0] + 9, h[1] - 11, h[2] + 1.5], [h[0], h[1], h[2] - .8]); return s; }),
  sh(486.0, 489.3, 34, (c, t, u) => { const s = E10(t); tower(s, LEAN); stoned(s, t); kids(s, LEAN, { rz: -50, pose: "stand" }); cam(c, u, [-26, -122, 12], [-76, -68, 26], [-30, -118, 11], [-77, -68, 28]); return s; }),
  sh(489.3, 492.0, 13, (c, t, u) => duo(t, c, u, "medusa", (s, z) => cam(c, u, [MX + .9, MY - 3.6, z + 1.55], [MX, MY, z + 1.5], [MX + .6, MY - 3.0, z + 1.55], [MX, MY, z + 1.52]), { rz: 10, face: { eyebrows_left_inner_up: u, eyebrows_right_inner_up: u, mouth_open: .15 * u }, look: [0, .2 * u] })),
  // what she never did: the stones behind her
  sh(492.0, 495.0, 32, (c, t, u) => { const s = D_(t, { nokey: 1 }); cam(c, u, [0, 40, 60], [-168, 318, 50], [-10, 70, 62], [-168, 318, 52]); return s; }),
  sh(495.0, 498.29, 30, (c, t, u) => duo(t, c, u, "medusa", (s, z) => { tower(s, LEAN); stoned(s, t); cam(c, u, [MX + 6, MY - 9, z + 1.1], [MX - 3.4, MY + 8, z + 7.5], [MX + 7, MY - 10.5, z + 1.1], [MX - 3.4, MY + 8, z + 9]); }, { rz: 150 }, { rz: 170 })),
];
