// Film 4: tools for every shot. The places, the boy, Biscuit and the snake are made in Blender (pyramid/*.py). Here are Wexby, the camera, the words.
import * as K from "../shadow/kit.js"; import { V, THREE } from "../shadow/kit.js"; export * from "../shadow/kit.js";
import { tieUp } from "../toon/rig.js";
// His tie always floats, and it shows what he feels. feel: { up: 0..1 scared, straight up; sad: 0..1 it sinks on his chest; to: V (body space) with k: 0..1 it points at a danger }. side: 1 or -1, on which side of his head it flies (never over his face)
const STR = [[0, .290, .100], [.030, .262, .165], [.140, .290, .200], [.245, .400, .140], [.282, .580, .080], [.284, .780, .045], [.280, .970, .025], [.280, 1.150, .015]], LOW = [[0, .290, .100], [.020, .262, .170], [.052, .228, .200], [.078, .172, .216], [.092, .112, .216], [.100, .050, .206], [.103, -.010, .192], [.104, -.070, .180]], NECK4 = [[0, .290, .100], [.030, .262, .165], [.115, .272, .225], [.200, .300, .235]];
const mixP = (a, b, k) => a.map((p, i) => p.map((v, j) => K.lerp(v, b[i][j], k)));
export function tie4(t, f = {}, side = 1) {
  const up = K.clamp(f.up ?? 0), sad = K.clamp(f.sad ?? 0), k = K.clamp(f.k ?? 0); let P = tieUp(t * lerpK(.62, 1.7, up), lerpK(.75, .45, Math.max(up, sad)));
  if (sad) P = mixP(P, LOW.map(([x, y, z], i) => [x + .006 * i / 7 * Math.sin(t * 1.3 - i * .5), y, z]), sad);
  if (up) P = mixP(P, STR.map(([x, y, z], i) => [x + .007 * i / 7 * Math.sin(t * 31 - i), y, z + .005 * i / 7 * Math.cos(t * 27 - i)]), up);
  if (k && f.to) { const d = f.to.clone().normalize(), Q = [...NECK4]; for (let i = 1; i < 5; i++) Q.push([.200 + d.x * side * .145 * i, .300 + d.y * .145 * i + .010 * Math.sin(t * 9 - i), .235 + d.z * .145 * i]); P = mixP(P, Q, k); }
  return side < 0 ? P.map(([x, y, z]) => [-x, y, z]) : P;
}
const lerpK = (a, b, k) => a + (b - a) * k;
export const man = (s, t, o = {}) => K.man(s, t, { ...o, tie: o.tie ?? tie4(t, o.feel, o.side ?? 1), band: 0 });
export const B = v => [v.x, -v.z, v.y];   // a point of a shot in the space of Blender
// a note. at: middle (in the space of the shot), n: the way its written side looks, up: the top of the letters
export const note = (s, at, n, txt = "", o = {}) => (s.post.notes ??= []).push({ at: B(at), n: B(n.clone().normalize()), up: B(o.up ?? V(0, 1, 0)), txt, w: o.w ?? .24, seed: o.seed ?? 0, bend: o.bend ?? .16 });
export const cat = (s, at, ry, o = {}) => (s.post.cats ??= []).push({ at: B(at), rz: ry * 180 / Math.PI, ...o });   // ry: like his ry, 0 looks to the camera (+z)
export const jar = (s, at, k = .6, size = 1) => (s.post.jars ??= []).push([B(at), k, size]);
export const snake = (s, path, r, o = {}) => (s.post.snakes ??= []).push({ path: path.map(B), r, ...o, ...(o.look ? { look: B(o.look) } : {}) });
export const stone = (s, at, h, ry = 0, seed = 1) => (s.post.stones ??= []).push([...B(at), h, ry * 180 / Math.PI, seed]);
export const hold = (y = 1.16, z = .34, x = .10) => { const r = { at: V(-x, y, z), pole: V(-1, -.7, -.1), dir: V(.45, .55, .55), palm: V(.5, .2, -.8), curl: .55 }; return { r, l: K.mir(r) }; };   // both hands at a paper in front of him
export const king = (s, x, z, ry, pose, o = {}) => { (s.post.cast ??= []).push(["boy", x, z, ry * 180 / Math.PI, pose, o.k ?? 0, o.mood ?? {}, o.y ?? 0]); s.post.mask = o.mask ?? 0; };
export const sp = (place, t, o = {}) => K.sp(place, t, { ...o, ...(o.v ? { v: Object.entries(o.v) } : {}) });   // v: what makes the place itself different (how much of the pyramid stands, city, gold)
// the great pharaoh in his robe on the throne. x, y, z: where his feet stand (js), ry: turn, o: turn_, nod (degrees), head, chair
export const great = (s, x, y, z, ry = 0, o = {}) => (s.post.great ??= []).push({ at: [x, -z, y], rz: ry * 180 / Math.PI, ...o });
