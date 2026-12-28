// The picture on YouTube of film 5: Medusa looks at you. Behind her giant Wexby, with the horse in his hand, turns to stone. Below them: Troy.
//   how to draw it: troy/README.md, "The cover"
import * as Q from "./kit.js"; const { troy, giant, cam, folk, fx, sh, WOW, gz, move, hp, V, mir, label } = Q;
const YELL = { ...WOW, lid: 1.0, ew: .138, eh: .225, pu: .55, brow: .37, worry: 1, slant: 0, mouth: "scream", wide: 1.35, look: [-.04, -.01] };
const WORD = (s, c, T, x, y, z, k = "wd") => { label(s, k, g => { g.save(); g.translate(x, y); g.rotate(-.04); g.textAlign = "center"; g.lineJoin = "round"; g.font = `700 ${z}px Fredoka`;
  g.strokeStyle = g.fillStyle = "#06040f"; g.lineWidth = z * .22; g.strokeText(T, 9, 12); g.strokeStyle = "#ffffff"; g.lineWidth = z * .142; g.strokeText(T, 0, 0); g.strokeStyle = "#17142b"; g.lineWidth = z * .078; g.strokeText(T, 0, 0);
  const q = g.createLinearGradient(0, -.73 * z, 0, 5); q.addColorStop(0, "#fff06a"); q.addColorStop(.5, "#ffd21f"); q.addColorStop(1, "#ff9d00"); g.fillStyle = q; g.fillText(T, 0, 0); g.restore(); })(c); return s; };
const FOV = 46, T = Math.tan(FOV * Math.PI / 360), EYE = [6, -232, 52], AIM = [6, -172, 41.4], L_ = Math.hypot(60, 10.6), FW = [0, 60 / L_, -10.6 / L_], UP = [0, 10.6 / L_, 60 / L_];
const at = (x, y, d) => [EYE[0] + x * d * T * 16 / 9, EYE[1] + d * (FW[1] + y * T * UP[1]), EYE[2] + d * (FW[2] + y * T * UP[2])];   // a place in the picture: x, y from -1 to 1, d metres away
const WARM = [1, .78, .52], ICE = [.42, .55, 1], GREEN = [.20, 1, .38];
export const SHOTS = [
  sh(.5, 1.5, FOV, (c, t) => { const s = troy(t, { tod: "pic", star: "wexby", key: 1.3, haze: .5, f: 0 }, { people: 0, lamps: 1 });
    const l = mir({ at: V(-.50, 1.20, .30), pole: V(-1, -.8, -.1), dir: V(.10, .02, 1), palm: V(0, 1, 0), curl: [.10, .10, .14, .20] }), a = giant(s, t, 15, -184, -8, { l, head: [-.02, -.10, .05], face: YELL, feel: { up: 1 }, side: 1 });
    const h = hp(a, l.at, 1.5); move(s, "horse", { at: h, s: 1.25, rz: -60, door: 1, lit: 1, col: [.45, 1, .60] }); fx(s, { stone: 33, glow: 4, tie: -10000 });
    const p = at(-.52, .30, .92); folk(s, "medusa", "calm", p[0], p[1], 8, { z: p[2] - 1.60, more: { bf: 0 }, face: {}, look: [0, 0], pose: { so: { L: .9, R: .8, K: 1 }, angry: 1, wind: [.05, .16] } });
    move(s, "pic", { sparks: 160, sun: [.66, .66, -.36, 2.6], lights: [[[.98, .75, 36], [.74, -.02, 47], 7, [1, .66, .36], 26000], [[.40, -.5, 60], [.70, 0, 48], 6, [.55, .35, 1], 20000], [[-.05, .5, .35], [-.52, .3, .92], .25, WARM, 4.2], [[-1.5, .7, 1.7], [-.52, .3, .92], .4, ICE, 16], [[.35, .8, 1.9], [-.52, .3, .92], .35, [.8, .35, 1], 12], [[-.5, -1.0, .6], [-.52, .3, .92], .25, GREEN, .5]] });
    cam(c, 0, EYE, AIM); WORD(s, c, "DON'T", 335, 715, 172, "wa"); return WORD(s, c, "LOOK!", 355, 872, 172, "wb"); }),
];
