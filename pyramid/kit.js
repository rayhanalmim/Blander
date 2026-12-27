// Film 4: tools for every shot. The places, the boy, Biscuit and the snake are made in Blender (pyramid/*.py). Here are Wexby, the camera, the words.
import * as K from "../shadow/kit.js"; import { V, THREE } from "../shadow/kit.js"; export * from "../shadow/kit.js";
export const man = (s, t, o = {}) => K.man(s, t, { ...o, band: 0 });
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
