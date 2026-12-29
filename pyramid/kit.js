// Film 4: tools for every shot. The places, the boy, Biscuit and the snake are made in Blender (pyramid/*.py). Here are Wexby, the camera, the words.
import * as K from "../shadow/kit.js"; import { V, THREE } from "../shadow/kit.js"; export * from "../shadow/kit.js";
import { tieUp } from "../toon/rig.js"; import { stepReal, runReal, arrive, eyesAt, lidAt, headAt, lipsAt, ground, shift, way } from "../toon/move.js"; import { LIPS24 } from "./lips.js"; export { arrive, ground, way };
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
// from film 4 on: a real walk and run (toon/move.js), feet that stay on the ground, eyes and head that live, a mouth that follows the letters of the voice
export const step = (x, k = 1) => stepReal(x, k), walk = (ph, k = 1) => stepReal(ph * .178, k), run = (x, k = 1.55) => runReal(x, k);
export const LIPS = (t, a, b, o = {}) => ({ ...o, mouth_open: t > a - .1 && t < b + .3 ? .52 * lipOpen(t) : 0 });
export const FILM = { lips: LIPS24, ground: null };   // film 5 puts its own things here
export const says = (t, a, b, m = "flat") => { if (t < a - .25 || t > b + .35) return m; const q = lipsAt(FILM.lips, t, "W"); if (!q) return m; const o = Math.round(q[0] * 9), r = Math.round(q[1] * 6) * 1.5 | 0; return o < 1 ? m : `say:${o}:${r}`; };
export const lipOpen = (t, who = "BMYACGKRLDSU") => (lipsAt(FILM.lips, t, who)?.[0] ?? 0);   // how far the mouth of the one who speaks now is open: 0..1
export const man = (s, t, o = {}) => {
  if (o.from) { const q = shift({ at: o.from.at ?? o.at ?? V(0, 0, 0), ry: o.from.ry ?? o.ry ?? 0, p: o.from.p }, { at: o.at ?? V(0, 0, 0), ry: o.ry ?? 0, p: o.to }, o.k ?? 1, o.p ?? K.pose()); o = { ...o, ...q, from: null }; }   // from: he turns or steps to this place with small steps, k: how far (0..1)
  const base = { lid: .72, ...o.face }, sd = o.seed ?? 3, live = o.live ?? (o.noblink ? 0 : 1), e = eyesAt(t, sd), h = headAt(t, sd), sp_ = lipsAt(FILM.lips, t, "W")?.[0] ?? 0, talk = String(base.mouth).startsWith("say:") ? sp_ : 0, lk = base.look ?? [0, 0], up = base.lid * (live ? lidAt(t + (o.bs ?? 0), sd) : 1);
  const gaze = o.gaze ?? [clampK(e[0] * live + lk[0] * 3), clampK(e[1] * live + lk[1] * 3)], w = .5 + .5 * Math.sin(t * 1.1 + 1), face = { ...base, fine: 1, gaze: gaze.map(x => Math.round(x * 12) / 12), lid: Math.max(0, up + (up > .3 ? .07 * gaze[1] : 0)), brow: (base.brow ?? .275) + live * (.012 * w + .030 * talk + .018 * Math.max(0, gaze[1])), angle: (base.angle ?? -.02) - live * .05 * talk };
  if (face.angle < 0 && base.slant === undefined) face.slant = (base.angle ?? -.02) * .7;
  const p0 = o.p ?? K.pose(), still = o.p === undefined, hd = (o.head ?? p0.head ?? [0, 0, 0]).slice(); hd[0] += live * (-.035 * h[1] + .045 * talk * Math.sin(t * 7.3)); hd[1] += live * .085 * h[0]; hd[2] = (hd[2] ?? 0) + live * .018 * Math.sin(t * .9 + 2);
  let p = { ...p0, lean: (p0.lean ?? 0) + live * .007 * Math.sin(t * 2.1), pelvis: still ? p0.pelvis.clone().add(V(.012 * Math.sin(t * .8 + 1), 0, 0)) : p0.pelvis }; const at = o.at ?? V(0, 0, 0), g = o.ground ?? FILM.ground; if (g && !o.air && !(o.rx || o.rz)) p = ground(p, at, o.ry ?? 0, g, o.s ?? 1);
  const a = K.man(s, t, { ...o, p, head: hd, face, noblink: 1, tie: o.tie ?? tie4(t, o.feel, o.side ?? 1), band: 0 });
  if (o.id === undefined) { a.updateMatrixWorld(true); (s.post.feet ??= []).push(...p.feet.map((f, i) => { const v = a.localToWorld(f.at.clone().add(V(0, -.082, 0))); return [v.x, v.y, v.z, o.air ? 1 : 0, (p0.feet[i]?.at.y ?? .082) - .082]; })); }   // for the test of the feet (tools/feet.py)
  return a; }; const clampK = x => Math.max(-1, Math.min(1, x));
export const B = v => [v.x, -v.z, v.y];   // a point of a shot in the space of Blender
// a note. at: middle (in the space of the shot), n: the way its written side looks, up: the top of the letters
export const note = (s, at, n, txt = "", o = {}) => (s.post.notes ??= []).push({ at: B(at), n: B(n.clone().normalize()), up: B(o.up ?? V(0, 1, 0)), txt, w: o.w ?? .24, seed: o.seed ?? 0, bend: o.bend ?? .16 });
export const cat = (s, at, ry, o = {}) => (s.post.cats ??= []).push({ at: B(at), rz: ry * 180 / Math.PI, ...o });   // ry: like his ry, 0 looks to the camera (+z)
export const jar = (s, at, k = .6, size = 1) => (s.post.jars ??= []).push([B(at), k, size]);
export const snake = (s, path, r, o = {}) => (s.post.snakes ??= []).push({ path: path.map(B), r, ...o, ...(o.look ? { look: B(o.look) } : {}) });
export const stone = (s, at, h, ry = 0, seed = 1, white = 0) => (s.post.stones ??= []).push([...B(at), h, ry * 180 / Math.PI, seed, white]);
export const hold = (y = 1.16, z = .34, x = .10) => { const r = { at: V(-x, y, z), pole: V(-1, -.7, -.1), dir: V(.45, .55, .55), palm: V(.5, .2, -.8), curl: .55 }; return { r, l: K.mir(r) }; };   // both hands at a paper in front of him
export const king = (s, x, z, ry, pose, o = {}) => { (s.post.cast ??= []).push(["boy", x, z, ry * 180 / Math.PI, pose, o.k ?? 0, o.mood ?? {}, o.y ?? 0]); s.post.mask = o.mask ?? 0; };
export const sp = (place, t, o = {}) => K.sp(place, t, { ...o, ...(o.v ? { v: Object.entries(o.v) } : {}) });   // v: what makes the place itself different (how much of the pyramid stands, city, gold)
// the great pharaoh in his robe on the throne. x, y, z: where his feet stand (js), ry: turn, o: turn_, nod (degrees), head, chair
export const great = (s, x, y, z, ry = 0, o = {}) => (s.post.great ??= []).push({ at: [x, -z, y], rz: ry * 180 / Math.PI, ...o });
// ---- short ways to say things
export const TODAY = { k: 1, now: 1 }, G = (t, o = {}, v = TODAY) => sp("giza", t, { tod: "morn", ...o, v }), C4 = (t, o = {}) => sp("clock", t, { sand: .10, key: 1.5, ...o }), HALL = (t, o = {}, v = {}) => sp("hall", t, { ...o, v });
const add_ = (s, k, x) => { (s.post[k] ??= []).push(x); };
export const herd = (s, L) => { (s.post.herd ??= []).push(...L.map(([id, ps, x, z, ry = 0, k = 0, size = 1]) => [id, ps, x, -z, ry, size, ((k % 1) + 1) % 1])); };   // people as copies: who, pose, place, turned in degrees (0: to us), step
export const eles = (s, L) => { s.post.eles = L.map(([x, z, ry = 0, up = 0, y = 0, k = 1]) => [x, -z, y, ry, k, up]); };
export const army = (s, x, z, ry, o = {}) => { s.post.army = { x0: x, y0: -z, rz: ry, ...o }; };
export const bus = (s, x, y, z, ry, old = 0) => { s.post.bus = { at: [x, -z, y], rz: ry, old }; };
export const foc = (s, at, f = 4) => { s.post.focus = B(at); s.post.f = f; };   // what the camera sees sharp
export const grain = (s, at, r = .006) => add_(s, "grains", [B(at), r]), glow = (s, at, r, col = [1, .62, .20], k = 1) => add_(s, "glows", [B(at), r, col, k]), flow = (s, path, o = {}) => add_(s, "flows", { path: path.map(B), ...o });
export const bread = (s, at, k = 1, size = 1) => add_(s, "breads", { at: B(at), k, s: size }), box = (s, at, ry = 0, open = 0, size = 1) => add_(s, "boxes", { at: B(at), rz: ry * 180 / Math.PI, open_: open, s: size });
export const coin = (s, at, size = .03, turn = 0) => add_(s, "coins", [...B(at), size, turn]), rain = (s, at, o = {}) => { s.post.rain = { at: B(at), ...o }; };
export const eyes = (s, at, r = .5, lid = 1) => add_(s, "eyes", [...B(at), r, lid]), hair = (s, a, b) => add_(s, "hairs", [B(a), B(b)]), top = (s, at, o = {}) => add_(s, "tops", { at: B(at), ...o }), lamp = (s, at, to, size, col, W) => add_(s, "lamps", [B(at), B(to), size, col, W]);
export const HOLE = [6.05, 1.75, -49.98], NP = [27, 10];   // the hole of the notes; the middle of the new pyramid (x, z)
// both hands carry something high over his head, or in front of him
export const LIFT = (y = 1.93, x = .40, z = .02) => { const r = { at: V(-x, y, z), pole: V(-1, .1, -.3), dir: V(.10, .55, .15), palm: V(.3, 1, 0), curl: .15 }; return { r, l: K.mir(r) }; }, HUG = (y = 1.08, z = .40, x = .26) => { const r = { at: V(-x, y, z), pole: V(-1, -.6, -.2), dir: V(.45, .15, 1), palm: V(1, 0, 0), curl: .35 }; return { r, l: K.mir(r) }; };
export const TINY = { at: V(-.12, 1.20, .36), pole: V(-1, -.8, -.1), dir: V(.35, .55, .8), palm: V(.6, 0, -.8), curl: [.35, .55, .95, 1] };   // something very small between two fingers
export const TW = (t, k = 1) => ({ mouth_open: k * .52 * lipOpen(t, "BM") });   // the boy (or somebody) speaks
export const INN = { eyebrows_left_inner_up: .8, eyebrows_right_inner_up: .8 }, YAY = { mouth_corner_puller: 1, eyebrows_left_up: .5, eyebrows_right_up: .5 };
export const boy = (s, x, z, ry, pose = "stand", o = {}) => king(s, x, z, ry, pose, o);
export const cap = (s, c, t, t0, txt, o = {}) => { const d = t - t0; K.word(s, c, d < 0 ? "" : txt, o.x ?? 800, o.y ?? 170, o.z ?? 120, o.col ?? "#ffd23f", d < 0 ? 0 : 1 + .30 * Math.exp(-d * 9), 0, o.key ?? "cap"); };   // a big word on the picture: DAY 1, 1,000 YEARS
