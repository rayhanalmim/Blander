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
export function actor(look = "wexby", own) {   // own: a name for a second figure with the same look, so the two do not share parts
  const g = new THREE.Group(); g.actorLook = look; let last = "";
  g.set = (pose, o = {}) => { const f = { ...LOOKS[look].face, ...o.face }; for (const k of ["lid", "slant", "angle", "brow"]) if (f[k] !== undefined) f[k] = f.fine ? Math.round(f[k] * 50) / 50 : Math.round(f[k] * 20) / 20; if (f.look) f.look = f.look.map(x => Math.round(x * 50) / 50);
    const H = { ...LOOKS[look], own, pose: { ...pose, hands: pose.hands.map(h => ({ ...h, curl: roundCurl(h.curl) })) }, face: f, tie: o.tie, vq: o.vq ?? 1 }, key = JSON.stringify([H.pose, f, H.tie, H.vq]); if (key === last && g.body.head.parent === g.body) return g.body; last = key;
    if (g.body) { g.body.children.forEach(c => { if (c.isMesh) c.geometry.dispose(); }); g.remove(g.body); } g.body = hero(H); g.add(g.body); if (o.hold) { const h = g.body.hands[o.hand ?? 0]; o.hold.position.copy(h.grip); o.hold.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(V().crossVectors(h.x, h.d), h.x, h.d)); g.body.add(o.hold); } g.updateMatrixWorld(true); return g.body; };
  return g;
}
// the hammer: handle goes along +y, it hits along +z. A blacksmith's hammer, worn by a thousand years of work
export function hammer() { const g = new THREE.Group(), wood = toon("#c98a4b", { rim: .4 }), steel = toon("#7f8bb3", { rim: 1 }), bright = toon("#e4e9f7", { rim: 1 }), red = toon("#ee2f3c", { rim: .5 });
  const block = (w, h, d, b, z) => { const s = new THREE.Shape(), x = w / 2, y = h / 2; s.moveTo(-x + b, -y); s.lineTo(x - b, -y); s.lineTo(x, -y + b); s.lineTo(x, y - b); s.lineTo(x - b, y); s.lineTo(-x + b, y); s.lineTo(-x, y - b); s.lineTo(-x, -y + b); const e = new THREE.ExtrudeGeometry(s, { depth: d, bevelEnabled: true, bevelSize: b * .5, bevelThickness: b * .6, bevelSegments: 1 }); e.translate(0, .30, z); return e; };
  add(g, skinOf([bone(V(0, -.105, 0), V(0, .10, 0), .0175, .0155, .01), bone(V(0, .10, 0), V(0, .335, 0), .0145, .0165, .01), bone(V(0, -.108, 0), V(0, -.100, 0), .021, .021, .008)], .0042), wood, 3);
  for (const y of [-.062, -.030, .002, .034, .066]) add(g, new THREE.TorusGeometry(.0165, .0062, 8, 22).rotateX(Math.PI / 2).rotateZ(.22).translate(0, y, 0), red, 2);
  add(g, block(.062, .070, .070, .012, -.035), steel, 3.4); add(g, block(.078, .086, .034, .014, .046), steel, 3.4); add(g, block(.066, .074, .006, .012, .092), bright, 2.4); add(g, block(.072, .080, .026, .014, -.074), steel, 3.4); add(g, new THREE.CylinderGeometry(.012, .012, .012, 6).translate(0, .345, 0), bright, 2); g.tip = V(0, .30, .106); return g; }
