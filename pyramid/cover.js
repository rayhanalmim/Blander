// The picture on YouTube of film 4: he holds a stone as big as a house over his head, the pyramid stands behind him, and Yesterday opens its mouth.
//   how to draw it: pyramid/README.md, "The cover"
import { V, look, man, sp, sh, WOW, snake, stone, LIFT, label, great, lamp } from "./kit.js";
const YELL = { ...WOW, lid: 1.0, ew: .138, eh: .225, pu: .55, brow: .37, worry: 1, slant: 0, mouth: "scream", wide: 1.35, look: [.05, .02] };
const WORD = (s, c, T, x, y, z, k = "wd") => { label(s, k, g => { g.save(); g.translate(x, y); g.rotate(-.04); g.textAlign = "center"; g.lineJoin = "round"; g.font = `700 ${z}px Fredoka`;
  g.strokeStyle = g.fillStyle = "#1a0a04"; g.lineWidth = z * .22; g.strokeText(T, 9, 12); g.strokeStyle = "#ffffff"; g.lineWidth = z * .142; g.strokeText(T, 0, 0); g.strokeStyle = "#17142b"; g.lineWidth = z * .078; g.strokeText(T, 0, 0);
  const q = g.createLinearGradient(0, -.73 * z, 0, 5); q.addColorStop(0, "#fff06a"); q.addColorStop(.5, "#ffd21f"); q.addColorStop(1, "#ff9d00"); g.fillStyle = q; g.fillText(T, 0, 0); g.restore(); })(c); return s; };
const X = -92, Z = 62, FOV = 46, EYE = V(X, 1.22, Z + 2.5), AIM = V(X, 1.70, Z);   // everybody stands far in front, so that the whole triangle is seen against the sky
const T = Math.tan(FOV * Math.PI / 360), F = AIM.clone().sub(EYE).normalize(), R = V(1, 0, 0), U = R.clone().cross(F);
const at = (x, y, d) => EYE.clone().addScaledVector(F, d).addScaledVector(R, x * d * T * 16 / 9).addScaledVector(U, y * d * T);   // a place in the picture: x, y from -1 to 1, d metres away
export const SHOTS = [
  sh(.5, 1.5, FOV, (c, t) => { const s = sp("giza", t, { tod: "pic", v: { k: 1, hut: 0 }, key: 1.7 }), w = X + .02;
    man(s, t, { at: V(w, 0, Z), ry: .10, ...LIFT(1.80, .42, .02), head: [.02, .06, 0], face: YELL, feel: { to: V(1, .22, .25), k: 1 }, side: 1 }); stone(s, V(w - .04, 1.575 + .54, Z - .04), .54, .16, 3);
    const h = at(-.66, .44, 9.0), k = .70; great(s, h.x, h.y - 13.1 * k, h.z, .42, { chair: false, s: k, nod: 5, turn_: 4 });
    lamp(s, at(-1.3, .9, 6.5), h, 2.5, [1, .86, .62], 900); lamp(s, at(-.1, .9, 12), h, 2, [.45, .70, 1], 900);
    const n = at(.665, -.13, 5.9); snake(s, [n, V(n.x + 1.5, n.y + .7, n.z - 2), V(n.x + 3.6, n.y + .9, n.z - 5), V(n.x + 5.0, 1.4, n.z - 10), V(X + 5, 1.2, n.z - 16), V(X - 6, 1.3, n.z - 19), V(X - 13, 1.3, n.z - 25), V(X - 9, 1.4, n.z - 35), V(X + 8, 1.6, n.z - 47), V(X + 20, 1.8, n.z - 70)], .92, { hood: 1, taper: false, lid: .82, op: .9, fangs: 1, look: V(X + .2, 1.25, Z + 3) });
    look(c, EYE, AIM); WORD(s, c, "5,000", 345, 672, 192, "wa"); return WORD(s, c, "YEARS!", 372, 850, 192, "wb"); }),
];
