// The picture on YouTube of film 4: he holds a stone as big as a house over his head, the pyramid stands behind him, and Yesterday opens its mouth.
//   how to draw it: pyramid/README.md, "The cover"
import { V, look, man, sp, sh, WOW, snake, stone, LIFT, label, great, lamp } from "./kit.js";
const YELL = { ...WOW, lid: 1.0, ew: .138, eh: .225, pu: .55, brow: .37, worry: 1, slant: 0, mouth: "scream", wide: 1.35, look: [.05, .02] };
const WORD = (s, c, T, x, y, z, k = "wd") => { label(s, k, g => { g.save(); g.translate(x, y); g.rotate(-.04); g.textAlign = "center"; g.lineJoin = "round"; g.font = `700 ${z}px Fredoka`;
  g.strokeStyle = g.fillStyle = "#1a0a04"; g.lineWidth = z * .22; g.strokeText(T, 9, 12); g.strokeStyle = "#ffffff"; g.lineWidth = z * .142; g.strokeText(T, 0, 0); g.strokeStyle = "#17142b"; g.lineWidth = z * .078; g.strokeText(T, 0, 0);
  const q = g.createLinearGradient(0, -.73 * z, 0, 5); q.addColorStop(0, "#fff06a"); q.addColorStop(.5, "#ffd21f"); q.addColorStop(1, "#ff9d00"); g.fillStyle = q; g.fillText(T, 0, 0); g.restore(); })(c); return s; };
const X = 0, Z = 62, FOV = 46, EYE = V(X, 1.22, Z + 2.5), AIM = V(X, 1.70, Z);   // everybody stands far in front, so that the whole triangle is seen against the sky
const T = Math.tan(FOV * Math.PI / 360), F = AIM.clone().sub(EYE).normalize(), R = V(1, 0, 0), U = R.clone().cross(F);
const at = (x, y, d) => EYE.clone().addScaledVector(F, d).addScaledVector(R, x * d * T * 16 / 9).addScaledVector(U, y * d * T);   // a place in the picture: x, y from -1 to 1, d metres away
// the snake lies on the sand in two rings, one on top of the other; its neck comes out of the upper one
const COIL = n => { const L = [], cx = n.x + .7, cz = n.z - 4.7; for (let a = 48; a <= 545; a += 24) { const k = Math.min(1, Math.max(0, (a - 290) / 130)), m = k * k * (3 - 2 * k), r = 2.15 + 1.0 * m, h = a * Math.PI / 180; L.push(V(cx + r * Math.sin(h), 2.62 - 1.68 * m, cz + r * Math.cos(h))); } return L; };
const WARM = [1, .74, .42], ICE = [.30, .66, 1];
export const SHOTS = [
  sh(.5, 1.5, FOV, (c, t) => { const w = X - .02, st = V(w - .02, 2.115 + .56, Z + .26), s = sp("pic", t, { key: 1.7 });
    s.post.pic = [{ stone: [st.x, -st.z, st.y, .56, 14], rot: 2.2, pieces: [[-.30, .52, 2.7, .05], [.26, .60, 2.9, .07], [.36, .36, 3.4, .05], [-.38, .20, 3.0, .035], [.30, .12, 2.4, .022], [-.93, .86, 1.5, .10], [.93, .80, 1.6, .12], [.52, .88, 3.6, .10], [-.33, .84, 4.2, .09], [.42, -.62, 1.5, .045], [.20, .30, 2.2, .018], [-.24, .36, 2.3, .02], [.98, .30, 2.2, .06], [.78, .58, 5, .13], [-.44, -.02, 3.2, .04]],
      lights: [[[-1.2, .9, 6], [-.66, .4, 9], 2.5, WARM, 700], [[-.2, 1.0, 13], [-.66, .5, 9], 2, ICE, 900], [[.2, 1.0, 4], [.62, .0, 6], 1.2, WARM, 260], [[1.3, .6, 9], [.66, .1, 6], 1.5, ICE, 900], [[.75, .3, 3.2], [.05, .1, 2.5], .5, WARM, 26], [[-.7, .4, 3.4], [-.05, .1, 2.5], .5, ICE, 26], [[0, -.6, 2.3], [0, .7, 2.5], .5, [1, .55, .15], 4]] }];
    man(s, t, { at: V(w, 0, Z + .30), ry: .10, ...LIFT(1.80, .42, .02), head: [.02, .06, 0], face: YELL, feel: { to: V(1, .22, .25), k: 1 }, side: 1 });
    const h = at(-.66, .44, 9.0), k = .70; great(s, h.x, h.y - 13.1 * k, h.z, .42, { chair: false, s: k, nod: 5, turn_: 4 });
    const n = at(.655, .02, 5.6), q = (x, y, z) => V(n.x + x, n.y + y, n.z + z); snake(s, [n, q(.45, .50, -1.3), ...COIL(n), V(n.x - 5.0, .90, n.z - 8.0), V(n.x - 8.0, .88, n.z - 6.4), V(n.x - 11, .80, n.z - 7.6), V(n.x - 14, .70, n.z - 6.4), V(n.x - 18, .60, n.z - 8)], .90, { hood: 1.2, taper: false, lid: .86, op: 1.1, k: .3, fangs: 1, look: V(X + .3, 1.35, Z + 3.4) });
    s.post.dust = [[n.x, -n.z + 1, 2.2, .10], [n.x - 4, -n.z + 8, 5, .08], [h.x, -h.z - 1, 3, .12]];
    look(c, EYE, AIM); WORD(s, c, "5,000", 345, 672, 192, "wa"); return WORD(s, c, "YEARS!", 372, 850, 192, "wb"); }),
];
