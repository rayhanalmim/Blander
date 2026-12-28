// The picture on YouTube of film 5: Medusa looks at you. Behind her giant Wexby, with the horse in his hand, turns to stone. Below them: Troy.
//   how to draw it: troy/README.md, "The cover"
import * as Q from "./kit.js"; const { troy, giant, cam, folk, fx, sh, WOW, gz, move, hp, V, mir, label } = Q;
const YELL = { ...WOW, lid: 1.0, ew: .138, eh: .225, pu: .55, brow: .37, worry: 1, slant: 0, mouth: "scream", wide: 1.35, look: [-.04, -.01] };
const WORD = (s, c, T, x, y, z, k = "wd") => { label(s, k, g => { g.save(); g.translate(x, y); g.rotate(-.04); g.textAlign = "center"; g.lineJoin = "round"; g.font = `700 ${z}px Fredoka`;
  g.strokeStyle = g.fillStyle = "#06040f"; g.lineWidth = z * .22; g.strokeText(T, 9, 12); g.strokeStyle = "#ffffff"; g.lineWidth = z * .142; g.strokeText(T, 0, 0); g.strokeStyle = "#17142b"; g.lineWidth = z * .078; g.strokeText(T, 0, 0);
  const q = g.createLinearGradient(0, -.73 * z, 0, 5); q.addColorStop(0, "#fff06a"); q.addColorStop(.5, "#ffd21f"); q.addColorStop(1, "#ff9d00"); g.fillStyle = q; g.fillText(T, 0, 0); g.restore(); })(c); return s; };
const G0 = gz(0, -140), FOV = 46, T = Math.tan(FOV * Math.PI / 360), EYE = [0, -197, G0 + 38], TILT = 3 * Math.PI / 180, FW = [0, Math.cos(TILT), Math.sin(TILT)], UP = [0, -Math.sin(TILT), Math.cos(TILT)], AIM = EYE.map((v, i) => v + FW[i] * 40);
const at = (x, y, d) => EYE.map((v, i) => v + d * (FW[i] + y * T * UP[i]) + (i ? 0 : x * d * T * 16 / 9));   // a place in the picture: x, y from -1 to 1, d metres away
const WARM = [1, .66, .34], FIRE = [1, .36, .12], ICE = [.42, .45, 1], GREEN = [.12, 1, .30];
export const SHOTS = [
  sh(.5, 1.5, FOV, (c, t) => { const s = troy(t, { tod: "pic", star: "wexby", key: .9, haze: .6, f: 0 }, { people: 0, lamps: 1 });
    const r = { at: V(-.44, 1.42, .30), pole: V(-1, -.7, -.2), dir: V(-.20, 1, .25), palm: V(.15, .1, 1), curl: .12 };
    giant(s, t, -4, -138, 6, { r, l: mir(r), lean: -.06, head: [.02, .12, -.04], face: { ...YELL, look: [.07, .02] }, feel: { to: V(1, .20, .25), k: 1 }, side: 1 }); fx(s, { stone: G0 + 32, glow: 4, tie: -10000 });
    const p = at(-.70, .30, 2.25); folk(s, "medusa", "calm", p[0], p[1], 14, { z: p[2] - 1.60, more: { bf: 0 }, face: { eyebrows_left_down: 1, eyebrows_right_down: 1, mouth_corner_depressor: .5, mouth_open: .12 }, look: [0, 2], pose: { so: { L: .9, R: .8, K: 1 }, angry: 1, wind: [.05, .16] } });
    const g = (x, y, r) => [x, y, gz(x, y) + 3, r];
    move(s, "pic", { fire: .24, sparks: 260, nospark: [[-.08, .22, .17, .40], [-.73, .36, .12, .25], [.45, .55, .14, .3]], beast: Object.entries({ head: [.50, .44, 7.5], rz: -57, rx: 24, s: 1, burn: 1 }), fires: [g(-38, -58, 15), g(-24, -72, 10), g(-58, -46, 13), g(17, -68, 11), g(31, -56, 16), g(9, -82, 6), g(48, -44, 14)], sun: [.62, .66, -.36, .9],
      lights: [[[-.2, 1.1, 5], [.46, .2, 8.6], 1.6, WARM, 820], [[1.35, .9, 11], [.5, .2, 8.6], 2, FIRE, 2000], [[.2, .9, 14], [.46, .4, 8.6], 2, ICE, 900], [[.5, -1.3, 7], [.5, 0, 8.6], 1.5, FIRE, 240], [[-.55, .75, .9], [-.70, .26, 2.25], .3, WARM, 17], [[-1.3, .7, 2.7], [-.70, .3, 2.25], .4, FIRE, 60], [[-.2, .8, 3], [-.70, .3, 2.25], .4, ICE, 40]] });
    cam(c, 0, EYE, AIM); WORD(s, c, "DON'T", 330, 690, 185, "wa"); return WORD(s, c, "LOOK!", 352, 862, 185, "wb"); }),
];
