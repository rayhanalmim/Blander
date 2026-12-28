// The picture on YouTube of film 2: he sits in his cafe chair, the hiccup has just hit him, home is small behind him and every jump on the way was two times as wide.
//   node cine/dump.js ../hiccup/cover OUT 1      then hiccup/film.py OUT PICS 1920 1080 96 0/1 -
import { V, THREE, H, mir, SIT, look, T, WOW, wex, sp, thing, sh, label, D2, INK } from "./kit.js";
const FEAR = { ...WOW, lid: 1.0, ew: .138, eh: .225, pu: .62, brow: .36, worry: .8, slant: 0, wide: 1.4, mouth: "scream" }, GRAB = { at: V(.24, .47, -.02), pole: V(1, .1, -.6), dir: V(0, -1, .1), palm: V(-1, 0, 0), curl: .85 };
const FLY = { at: V(-.52, 1.04, .22), pole: V(-.6, -.8, -.3), dir: V(-.5, .8, .4), palm: V(.2, .1, 1), curl: .08 };
const rnd = s => () => (s = Math.imul(s ^ s >>> 15, 0x2c1b3c6d) + 0x9e3779b9 | 0, ((s ^ s >>> 13) >>> 0) / 4294967296);
const fly = (P, n = 26, r0 = .05, r1 = .016, seed = 4) => { const c = new THREE.CatmullRomCurve3(P.map(p => V(...p))), r = rnd(seed), L = []; for (let i = 0; i < n; i++) { const k = i / (n - 1), q = c.getPoint(k); L.push([q.x + (r() - .5) * .03 * k, q.y + (r() - .5) * .03 * k, q.z, (r0 + (r1 - r0) * k) * (.75 + .5 * r())]); } for (let i = 0; i < 14; i++) { const k = .35 + .65 * r(), q = c.getPoint(k); L.push([q.x + (r() - .5) * .22, q.y + (r() - .5) * .16, q.z + (r() - .5) * .1, .006 + .012 * r()]); } return L; };
const HOP = { earth: [-.66, -.62, .74], spin: [.12, -.20, .22], hops: [-.56, .09, .10, -.08, 4, 1.12, .036], st: .16, many: .55, bub: [1.22, .01], mist: .6 };
const HOLDS = { at: V(-.24, .47, -.02), pole: V(-1, .1, -.6), dir: V(0, -1, .1), palm: V(1, 0, 0), curl: .85 }, THROW = mir({ at: V(-.50, 1.00, .34), pole: V(-.6, -.8, -.3), dir: V(-.55, .6, .7), palm: V(.1, .2, 1), curl: .08 });
const him = (s, t, o = {}) => wex(s, t, { d: 1.3, b: 9, turn: -.16, tz: -.22, r: HOLDS, l: THROW, cupAt: [V(.74, .98, .50), [.9, 0, -.7]], head: [-.12, .02, .04], face: FEAR, ...o });
const SPILL = fly([[.0, .0, 0], [.02, .08, .0], [-.005, .17, .01], [.015, .25, .02], [-.03, .36, .03]], 40, .034, .010);
const px = (c, x, y, d) => { c.updateMatrixWorld(); c.updateProjectionMatrix(); const p = V(x, y, .5).unproject(c), o = c.position; return o.clone().addScaledVector(p.sub(o).normalize(), d); };   // a place in the picture (-1 to 1), d metres away
const loc = (a, p) => { a.updateMatrixWorld(true); return a.body.worldToLocal(p.clone()); };
function scene(c, t, cam, to, fov, o) { c.fov = fov; look(c, cam, to); const s = sp("cover", t, { ...HOP, ...o.post }); let a = him(s, t, o.me); const cup = px(c, ...o.cup), hand = px(c, ...o.hand); a = him(s, t, { ...o.me, cupAt: [loc(a, cup), o.tilt], l: { ...THROW, at: loc(a, hand) } }); s.post.splash = [SPILL.map(([x, y, z, r]) => [cup.x + x + o.off[0], cup.y + y + o.off[1], cup.z + z + o.off[2], r])]; return s; }
const TIE = [[0, .290, .100], [.05, .25, .145], [.12, .25, .16], [.21, .30, .14], [.30, .37, .07], [.37, .47, .0], [.40, .60, -.06], [.41, .74, -.10]];   // flies over his shoulder and up, never over his face
const WORD = (s, c) => { label(s, "hic", g => { g.save(); g.translate(372, 250); g.rotate(-.07); g.textAlign = "center"; g.lineJoin = "round"; g.font = "700 282px Fredoka"; const T = "HIC!";
  g.strokeStyle = g.fillStyle = "#07061a"; g.lineWidth = 62; g.strokeText(T, 9, 12); g.strokeStyle = "#ffffff"; g.lineWidth = 40; g.strokeText(T, 0, 0); g.strokeStyle = "#17142b"; g.lineWidth = 22; g.strokeText(T, 0, 0);
  const q = g.createLinearGradient(0, -205, 0, 5); q.addColorStop(0, "#fff06a"); q.addColorStop(.5, "#ffd21f"); q.addColorStop(1, "#ff9d00"); g.fillStyle = q; g.fillText(T, 0, 0); g.restore(); })(c); return s; };
export const SHOTS = [
  sh(.5, 1.5, 42, (c, t) => WORD(scene(c, t, V(-.46, 1.19, 1.68), V(-.16, 1.03, 0), 42, { me: { tx: .16, turn: -.80, tz: -.26, head: [-.24, .62, .04], tie: TIE }, cup: [.735, -.52, 1.48], tilt: [.35, .3, -.45], off: [.02, .05, 0], hand: [.52, -.42, 1.32] }), c)),
  sh(1.5, 2.5, 42, (c, t) => { const s = sp("cover", t, { ...HOP, earth: [0, 0, .85], hops: 0, nob: 0 }); wex(s, t, { at: V(-90, 0, 0) }); look(c, V(-.46, 1.19, 1.68), V(-.16, 1.03, 0)); return s; }),
];
