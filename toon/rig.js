// Movement: poses are plain numbers, so any two poses can be mixed. The body is grown again for every new pose.
import * as THREE from "three";
import { V, toon, add, skinOf, bone, egg } from "./kit.js";
import { hero } from "./hero.js";
import { LOOKS } from "./looks.js";
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), lerp = (a, b, t) => a + (b - a) * t;
export const E = { io: t => t < .5 ? 4 * t ** 3 : 1 - (-2 * t + 2) ** 3 / 2, o: t => 1 - (1 - t) ** 3, i: t => t ** 3, l: t => t, s: t => t * t * (3 - 2 * t), back: t => 1 + 2.7 * (t - 1) ** 3 + 1.7 * (t - 1) ** 2 };
export const seg = (t, a, b, e = "s") => E[e](clamp((t - a) / (b - a)));
export function blend(a, b, k) {
  if (a === undefined) return b; if (b === undefined) return a; if (typeof a === "number" && typeof b === "number") return lerp(a, b, k); if (a?.isVector3) return a.clone().lerp(b, k);
  if (Array.isArray(a) && Array.isArray(b)) return a.map((x, i) => blend(x, b[i], k)); if (a && typeof a === "object") { const o = {}; for (const n of new Set([...Object.keys(a), ...Object.keys(b)])) o[n] = blend(a[n], b[n], k); return o; } return k < .5 ? a : b;
}
// keys: [[time, pose, ease], ...]
export function poseAt(keys, t) { if (t <= keys[0][0]) return keys[0][1]; for (let i = 1; i < keys.length; i++) if (t <= keys[i][0]) return blend(keys[i - 1][1], keys[i][1], seg(t, keys[i - 1][0], keys[i][0], keys[i][2] ?? "s")); return keys[keys.length - 1][1]; }
// the tie points to the rock: up, beside his face, always alive
export const tieUp = (t, a = 1) => [[0, .290, .100], [.030, .262, .165], [.115, .290, .225], [.215, .385, .200], [.262, .520, .150], [.272, .660, .120], [.262, .800, .115], [.285, .930, .120]].map(([x, y, z], i) => { const w = a * .030 * Math.max(0, i - 2) / 3; return [x + w * Math.sin(t * 7 - i * 1.1), y, z + w * Math.cos(t * 5.3 - i * .9)]; });
const roundCurl = c => Array.isArray(c) ? c.map(x => Math.round(x * 8) / 8) : Math.round(c * 8) / 8;
export function actor(look = "wexby") {
  const g = new THREE.Group(); let last = "";
  g.set = (pose, o = {}) => { const f = { ...LOOKS[look].face, ...o.face }; for (const k of ["lid", "slant", "angle", "brow"]) if (f[k] !== undefined) f[k] = Math.round(f[k] * 20) / 20; if (f.look) f.look = f.look.map(x => Math.round(x * 50) / 50);
    const H = { ...LOOKS[look], pose: { ...pose, hands: pose.hands.map(h => ({ ...h, curl: roundCurl(h.curl) })) }, face: f, tie: o.tie, vq: o.vq ?? 1 }, key = JSON.stringify([H.pose, f, H.tie, H.vq]); if (key === last) return g.body; last = key;
    if (g.body) { g.body.children.forEach(c => { if (c.isMesh) c.geometry.dispose(); }); g.remove(g.body); } g.body = hero(H); g.add(g.body); if (o.hold) { const h = g.body.hands[o.hand ?? 0]; o.hold.position.copy(h.grip); o.hold.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(V().crossVectors(h.x, h.d), h.x, h.d)); g.body.add(o.hold); } g.updateMatrixWorld(true); return g.body; };
  return g;
}
// the small hammer: handle goes along +y, it hits along +z
export function hammer() { const g = new THREE.Group(), wood = toon("#c98a4b", { rim: .4 }), steel = toon("#aeb6cf", { rim: .8 }); add(g, skinOf([bone(V(0, -.055, 0), V(0, .165, 0), .0125, .0098, .01)], .0032), wood, 3); add(g, skinOf([bone(V(0, .170, -.018), V(0, .170, .040), .0165, .0165, .006), bone(V(0, .170, .044), V(0, .170, .052), .0215, .0215, .005), bone(V(0, .170, -.02), V(0, .163, -.066), .015, .004, .006)], .0030), steel, 3); g.tip = V(0, .170, .066); return g; }
