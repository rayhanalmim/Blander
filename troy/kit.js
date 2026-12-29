// Film 5: tools for every shot. All places are written in metres of Blender (x right, y away from the sea, z up); Wexby is 50 m tall there: K metres are one Wexby unit.
import * as K4 from "../pyramid/kit.js"; import { V, THREE } from "../pyramid/kit.js"; export * from "../pyramid/kit.js"; import { GZ, GF } from "./ground.js"; import { LIPS24 } from "./lips.js";
export const K = 28.57, m = (x, y, z) => V(x / K, z / K, -y / K);   // a point in metres
const grid = (G, x, y) => { const u = Math.max(0, Math.min(G.nx - 1.001, (x - G.x0) / G.s)), v = Math.max(0, Math.min(G.ny - 1.001, (y - G.y0) / G.s)), i = Math.floor(u), j = Math.floor(v), f = u - i, g = v - j, z = (a, b) => G.z[b * G.nx + a] / 100; return (z(i, j) * (1 - f) + z(i + 1, j) * f) * (1 - g) + (z(i, j + 1) * (1 - f) + z(i + 1, j + 1) * f) * g; };
export const gz = (x, y) => grid(x > GF.x0 && x < -GF.x0 && y > GF.y0 && y < GF.y0 + (GF.ny - 1) * GF.s ? GF : GZ, x, y);   // the height of the ground
export const deg = a => a * Math.PI / 180;
export const TOD = { now: "day" };
export const troy = (t, o = {}, v = {}) => K4.sp("troy", t, { ...o, v: { ...v, tod: o.tod ?? "day" } });   // v: how the world is built (city, horse, grass, ships), o: what changes in every picture
K4.FILM.lips = LIPS24;
const under = (x, z) => gz(x * K, -z * K) / K - .25 / K;   // the ground under each of his feet
// Wexby. x, y in metres, dir: 0 he looks to the sea (-y), 90 to +x ...; foot: height of his feet (null: on the ground)
export const giant = (s, t, x, y, dir = 0, o = {}) => K4.man(s, t, { ground: o.z === undefined ? under : null, air: o.z !== undefined, ...o, at: m(x, y, o.z ?? gz(x, y) - .25), ry: deg(dir), ...(o.from ? { from: { at: m(o.from[0], o.from[1], gz(o.from[0], o.from[1]) - .25), ry: deg(o.from[2] ?? dir), p: o.from[3] } } : {}) });   // from: [x, y, dir] and k: he goes there with small steps
const up_ = (a, b) => { const d = Math.max(0, gz(a[0], a[1]) + .85 - a[2]); return [[a[0], a[1], a[2] + d], [b[0], b[1], b[2] + d]]; };   // the eye never sinks into the ground: then the whole look goes up
export const cam = (c, u, a, b, a2, b2, roll) => { const [p, q] = up_(a, b), [p2, q2] = up_(a2 ?? a, b2 ?? b); return K4.go(c, u, m(...p), m(...q), m(...p2), m(...q2), roll); };
export const folk = (s, id, pose, x, y, rz = 0, o = {}) => (s.post.folk ??= []).push([id, Array.isArray(pose) ? pose : [pose], x, y, o.z ?? null, rz, o]);
export const crowd = (s, L, pose, d = 0) => { const v = d * (pose === "run" ? 4.2 : 1.2); (s.post.crowd ??= []).push(...L.map(q => { const a = deg(q[2]); return [q[0] + Math.sin(a) * v, q[1] - Math.cos(a) * v, q[2], q[3]]; })); if (pose) s.post.crowdpose = pose; };   // d: seconds since they started to walk or run
const put_ = (s, k, o) => { s.post[k] = [...(s.post[k] ?? []), ...Object.entries(o)]; };   // only lists travel to Blender
export const fx = (s, o) => put_(s, "fx", o), sea = (s, o = {}) => put_(s, "sea", { on: 1, ...o }), move = (s, k, o) => { s.post["m_" + k] = Object.entries(o); };
export const at5 = v => [v.x * K, -v.z * K, v.y * K];   // js point back to metres
// people that stand on something of him: [who, pose, step, what they carry, x, y, turned, look for the ground from this height]
export const army = (s, L) => { (s.post.army ??= []).push(...L); };
export const LIE = { ...K4.pose() };
export const rnd = i => { const x = Math.sin(i * 127.1 + 11.7) * 43758.5453; return x - Math.floor(x); };
export const hp = (a, v, up = 0) => { a.updateMatrixWorld(true); const p = at5(a.localToWorld(v.clone())); p[2] += up; return p; };   // a point of his body space in metres
export const list = (s, k, L) => { (s.post[k] ??= []).push(...L); };
export const PALM = (x = -.22, y = 1.22, z = .46) => ({ at: V(x, y, z), pole: V(-1, -.9, -.2), dir: V(.10, .05, 1), palm: V(0, 1, 0), curl: .12 });   // an open hand, something stands on it (his right hand; mir() for the left)
const { pose: pose_, foot: foot_, lerp: lerp_, mir: mir_ } = K4;
export const KNEEL = pose_({ pelvis: V(0, .47, -.04), feet: [foot_(-.15, .24, -.12), foot_(.15, -.34, .10, .075, 1.05)] });   // one knee on the ground
export const DUCK = (k = 1) => pose_({ pelvis: V(0, lerp_(.86, .52, k), -.05 * k), feet: [foot_(-.17, .10, -.25), foot_(.17, -.04, .25)] });
export const PINCH = (x, y, z, d = V(.05, -.75, .65)) => ({ at: V(x, y, z), pole: V(-1, -.2, -.5), dir: d, palm: V(.9, .1, -.2), curl: [.35, .38, .55, .75] });   // two fingers hold something small
export const hin = (at, rz, p) => { const a = deg(rz), c = Math.cos(a), s = Math.sin(a); return [at[0] + p[0] * c - p[1] * s, at[1] + p[0] * s + p[1] * c, at[2] + p[2]]; };   // a point of the horse (its own metres) in the world, when it is only turned round
export const FL = { ...K4.FL, hands: [{ at: V(-.19, .375, .27), pole: V(-1, .1, -.4), dir: V(.10, -.55, 1), palm: V(0, -1, -.3), curl: .38 }, { at: V(.19, .365, .29), pole: V(1, .1, -.4), dir: V(-.10, -.55, 1), palm: V(0, -1, -.3), curl: .38 }] };   // he sits on the ground, the hands on the knees
export const POCKET = V(.126, 1.232, .116);   // the pocket on his chest: the general stands in it
export const inpocket = (s, h, rz) => move(s, "pocket", { at: [h[0], h[1], h[2] - 1.35], rz });   // the edge of the pocket, up to his belt
export const camz = (dz, c, u, ...q) => cam(c, u, ...q.map(p => Array.isArray(p) ? [p[0], p[1], p[2] + dz] : p));   // the same camera, higher
export const lp = (x, y, dir, p) => { const a = deg(dir), q = m(p[0] - x, p[1] - y, p[2] - (gz(x, y) - .25)), c = Math.cos(a), n = Math.sin(a); return V(q.x * c - q.z * n, q.y, q.x * n + q.z * c); };   // a point of the world (metres) in the body space of a giant who stands at x y and looks to dir
export const mixp = (a, b, k) => ({ ...b, pelvis: a.pelvis.clone().lerp(b.pelvis, k), feet: a.feet.map((f, i) => ({ ...b.feet[i], at: f.at.clone().lerp(b.feet[i].at, k), pitch: lerp_(f.pitch ?? 0, b.feet[i].pitch ?? 0, k) })) });   // from one stand to another
