// Film 5: tools for every shot. All places are written in metres of Blender (x right, y away from the sea, z up); Wexby is 50 m tall there: K metres are one Wexby unit.
import * as K4 from "../pyramid/kit.js"; import { V, THREE } from "../pyramid/kit.js"; export * from "../pyramid/kit.js"; import { GZ } from "./ground.js";
export const K = 28.57, m = (x, y, z) => V(x / K, z / K, -y / K);   // a point in metres
export const gz = (x, y) => { const u = Math.max(0, Math.min(GZ.nx - 1.001, (x - GZ.x0) / GZ.s)), v = Math.max(0, Math.min(GZ.ny - 1.001, (y - GZ.y0) / GZ.s)), i = Math.floor(u), j = Math.floor(v), f = u - i, g = v - j, z = (a, b) => GZ.z[b * GZ.nx + a] / 100; return (z(i, j) * (1 - f) + z(i + 1, j) * f) * (1 - g) + (z(i, j + 1) * (1 - f) + z(i + 1, j + 1) * f) * g; };
export const deg = a => a * Math.PI / 180;
export const TOD = { now: "day" };
export const troy = (t, o = {}, v = {}) => K4.sp("troy", t, { ...o, v });   // v: how the world is built (city, horse, grass, ships), o: what changes in every picture
// Wexby. x, y in metres, dir: 0 he looks to the sea (-y), 90 to +x ...; foot: height of his feet (null: on the ground)
export const giant = (s, t, x, y, dir = 0, o = {}) => K4.man(s, t, { ...o, at: m(x, y, o.z ?? gz(x, y) - .25), ry: deg(dir) });
export const cam = (c, u, a, b, a2, b2, roll) => K4.go(c, u, m(...a), m(...b), a2 && m(...a2), b2 && m(...b2), roll);
export const folk = (s, id, pose, x, y, rz = 0, o = {}) => (s.post.folk ??= []).push([id, Array.isArray(pose) ? pose : [pose], x, y, o.z ?? null, rz, o]);
export const crowd = (s, L, pose) => { (s.post.crowd ??= []).push(...L); if (pose) s.post.crowdpose = pose; };
export const fx = (s, o) => { s.post.fx = { ...(s.post.fx ?? {}), ...o }; };
export const sea = (s, o = {}) => { s.post.sea = o; };
export const at5 = v => [v.x * K, -v.z * K, v.y * K];   // js point back to metres
// people that stand on something of him: [who, pose, step, what they carry, x, y, turned, look for the ground from this height]
export const army = (s, L) => { (s.post.army ??= []).push(...L); };
export const LIE = { ...K4.pose() };
export const rnd = i => { const x = Math.sin(i * 127.1 + 11.7) * 43758.5453; return x - Math.floor(x); };
