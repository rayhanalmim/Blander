// Film 3: tools for every shot. The places and the other people are made in Blender (shadow/*.py); here are Wexby, his second body (the shadow), the camera, the words.
import { V, THREE, put, pose, H, mir, SIT, look, go, jolt, seg, lerp, clamp, D2, foot, extra, INK, PAPER, who, word, bump, num, sh as sh0, sp as sp0, label } from "../hiccup/kit.js";
import { walk, STEP, people, FL } from "../film/props.js"; import { actor } from "../toon/rig.js"; import { toon, add } from "../toon/kit.js";
export { V, THREE, put, pose, H, mir, SIT, FL, look, go, jolt, seg, lerp, clamp, D2, foot, extra, who, word, bump, num, walk, STEP, label };
export const sp = sp0, sh = sh0;
const loose = o => { o.traverse(m => m.frustumCulled = false); return o; };
// ---- the band on his left arm (Blender paints it)
const BAND = loose((() => { const g = new THREE.Group(); add(g, new THREE.CylinderGeometry(.070, .064, .085, 40), toon("#10181f"), 0); add(g, new THREE.CylinderGeometry(.0725, .0685, .040, 40), toon("#49e0ff"), 0); return g; })());
export const blink = t => { const a = (t * .37 + .3) % 1; return a > .955 ? .12 : 1; };
// Wexby. at, ry, pose p, face, head, tw (upper body), band 0/1, breathing by itself
export function man(s, t, o = {}) {
  const p = o.p ?? pose(), br = .006 * Math.sin(t * 2.1), q = { ...p, pelvis: p.pelvis.clone().add(V(0, br * .5, 0)), head: (o.head ?? p.head ?? [0, 0, 0]).map((v, i) => v + .012 * Math.sin(t * (1.3 + i * .4) + i)), lean: o.lean ?? p.lean ?? 0, turn: o.tw ?? p.turn ?? 0 };
  if (o.r) q.hands = [o.r, q.hands[1]]; if (o.l) q.hands = [q.hands[0], o.l];
  const f = { lid: .72, mouth: "flat", angle: -.02, ...o.face }; f.lid = f.lid * (o.noblink ? 1 : blink(t + (o.bs ?? 0))); if (f.lid < .2) f.lid -= 1.15 * (1 - f.lid / .2);   // nearly 0 means: really closed
 
  const a = put(s, o.id ?? "wexby", o.at ?? V(0, 0, 0), o.ry ?? 0, q, { t, face: f, wind: o.wind ?? .35, calm: o.calm, tie: o.tie, s: o.s }); a.rotation.set(o.rx ?? 0, o.ry ?? 0, o.rz ?? 0, "YXZ"); const H1 = q.hands[1], d = H1.dir.clone().normalize();
  if (o.id === undefined) { if (o.band === 0) BAND.visible = false; else { a.body.add(BAND); BAND.visible = true; const e = H1.at.clone().sub(a.body.elb[1]).normalize(); BAND.position.copy(H1.at).addScaledVector(e, -.030); BAND.quaternion.setFromUnitVectors(V(0, 1, 0), e); } } return a; }
// his second body: only its shadow is drawn. wall: [point, x axis, y axis] in Blender space, light: point, or ["dir", x, y, z], box: x0 x1 y0 y1 on the wall
people.shadow ??= actor("wexby", "shadow");
export function shade(s, t, o) { const a = man(s, t, { ...o, id: "shadow", noblink: 1 }); s.post.shade = { }; (s.post.shades ??= []).push({ id: a.uuid.slice(0, 8), wall: o.wall, light: o.light, box: o.box, crown: o.crown ?? 0, op: o.op ?? .93, soft: o.soft ?? 3, wob: o.wob ?? .012, lift: o.lift ?? 0, px: o.px ?? 1100, long: o.long }); return a; }
export const floorShade = (s, t, o) => shade(s, t, { wall: [[0, 0, .001 + (o.h ?? 0)], [1, 0, 0], [0, 1, 0]], ...o });
// running and walking. x: metres on the way
export const run = (x, k = 1.55) => { const ph = x / (STEP * 1.75), w = walk(ph, k), s = Math.sin(ph), hh = e => { const z = -e * s; return { at: V(e * .235, 1.04 + .10 * Math.max(0, z), .07 + .25 * z), pole: V(e * .7, -.5, -1), dir: V(-e * .25, .30 + .25 * z, 1), palm: V(-e, 0, .1), curl: 1 }; }; return { ...w, lean: .24, pelvis: w.pelvis.clone().add(V(0, .02 * Math.abs(Math.cos(ph)), 0)), hands: [hh(-1), hh(1)], head: [-.10, 0, 0] }; };
export const step = (x, k = 1) => walk(x / STEP, k);
export const UP2 = (y = 1.62, z = .16, x = .13) => { const r = { at: V(-x, y, z), pole: V(-1, .1, -.3), dir: V(.15, 1, .1), palm: V(.6, .55, -.1), curl: .25 }; return { r, l: mir(r) }; }, CUP = (y = 1.10, z = .36, x = .075) => { const r = { at: V(-x, y, z), pole: V(-1, -.9, -.2), dir: V(.35, .12, 1), palm: V(.35, 1, 0), curl: .35 }; return { r, l: mir(r) }; };   // both hands high; both hands like a bowl
export const mix = (a, b, k) => ({ ...a, at: a.at.clone().lerp(b.at, k), dir: a.dir.clone().lerp(b.dir, k), pole: a.pole.clone().lerp(b.pole, k), palm: a.palm.clone().lerp(b.palm, k), curl: Array.isArray(a.curl) || Array.isArray(b.curl) ? (k < .5 ? a.curl : b.curl) : lerp(a.curl, b.curl, k) }), DN = pose().hands;
export const SCARED = { worry: 1, lid: 1.05, angle: -.18, brow: .36, pu: .5, mouth: "wob" }, WOW = { worry: .45, lid: 1.08, angle: -.16, brow: .36, pu: .5, mouth: "oh" }, SAD = { worry: .85, lid: .70, angle: -.16, brow: .30, mouth: "sad" }, HARD = { lid: .58, slant: .12, angle: .12, mouth: "flat" }, SMILE = { lid: .74, slant: .06, angle: .04, mouth: "grin" }, KIND = { worry: .4, lid: .70, angle: -.06, mouth: "flat" };
export const says = (t, a, b, m = "flat") => t >= a && t <= b ? (Math.sin(t * 19) + .5 * Math.sin(t * 31) > -.1 ? "oh" : m) : m;   // his mouth while he speaks
// ---- words on the screen. POWER: the number of the band
export function power(s, c, t, n, t0, col = "#49e0ff") { const d = t - t0, k = d < 0 ? 0 : 1; label(s, "pow", (g, n, z, col, k) => { if (!k) return; g.fillStyle = "rgba(8,14,22,.72)"; g.strokeStyle = col; g.lineWidth = 5; g.beginPath(); g.roundRect(48, 44, 150 + 62 * String(n).length + 128, 118, 22); g.fill(); g.stroke(); D2.text(g, "POWER", 76, 121, 50, "#ffffff", { al: "left" }); D2.text(g, n, 262, 131, 84 * z, col, { al: "left" }); })(c, num(n), 1 + .22 * Math.round(8 * bump(d)) / 8, col, k); }
export const count = (t, a, b, from, to) => { const k = clamp((t - a) / (b - a)); return Math.round(Math.exp(lerp(Math.log(from), Math.log(to), k))); };
export const big = (s, c, txt, y, z, col, k, key = "bg", x = 800) => word(s, c, k > .02 ? txt : "", x, y, z, col, k, 0, key);
export const shake = (c, t, a) => { c.position.add(V(Math.sin(t * 37) + Math.sin(t * 23.3), Math.sin(t * 41 + 1) + Math.sin(t * 29), 0).multiplyScalar(a * .5)); };
export const ease = (t, a, b) => seg(t, a, b, "io");
// the endless shadow on the land: L metres long, W wide at its end. pose q: what the King does
export const king = (s, t, q, L, o = {}) => shade(s, t, { ...q, at: V(0, 0, 0), ry: Math.PI, wall: [[0, 0, 0], [1, 0, 0], [0, 0, 1]], light: ["dir", 0, 1, 0], box: [-1.15, 1.15, 0, 2.32], px: 1500, soft: o.soft ?? 2, op: o.op ?? .95, crown: o.crown ?? 1, wob: o.wob ?? .008, long: o.stand ? { stand: o.stand, s: o.s } : { at: o.at ?? [0, 0], L, W: o.W ?? 1 + L * .85, rz: o.rz ?? 0 } });
// the small sun. at and look in the space of the shots; k: 0 nearly out .. 1
export const lil = (s, at, k, o = {}) => { const l = o.look ?? V(0, 0, 1); s.post.sun = [at.x, -at.z, at.y, k, l.x, -l.z, l.y, o.lid ?? 1, o.mouth ?? "o", o.sad ?? 0, o.size ?? 1]; };
export const off = (p, ry, x, y, z) => V(p.x + x * Math.cos(ry) + z * Math.sin(ry), p.y + y, p.z - x * Math.sin(ry) + z * Math.cos(ry));   // a point that belongs to his body
export const LIPS = (t, a, b, o = {}) => ({ ...o, mouth_open: t > a && t < b ? .16 + .34 * Math.abs(Math.sin(t * 9.5)) * (.6 + .4 * Math.sin(t * 3.7)) : 0 });
import { tieUp } from "../toon/rig.js";
export const tieB = t => tieUp(t, .8).map(([x, y, z]) => [-x, y, z - .02]);   // the tie on the other side of his head, for pictures from his left
export const WALLR = X => [[X, 0, 0], [0, 1, 0], [0, 0, 1]];
