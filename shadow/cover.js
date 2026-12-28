// The picture on YouTube of film 3: he runs, behind him his own shadow climbs out of the Bermuda Triangle as a monster with claws. No crown here: that is the secret of the film.
//   how to draw it: shadow/README.md, "The cover". The monster, the triangle and the sign: shadow/king6.py
import { V, pose, H, mir, look, foot, man, sp, sh, WOW, run, label } from "./kit.js";
const HALL = { guards: "kneel", lamp: .20, noshaft: 1, wash: .20, gap: 2.1, f: 0, star: "wexby", key: 1.5 };
export const YELL = { ...WOW, lid: 1.0, ew: .138, eh: .225, pu: .55, brow: .37, worry: 1, slant: 0, mouth: "scream", wide: 1.35, look: [-.03, .02] };
export const RED = { ...HALL, wash: .27, washc: [1, .035, .02], gap: 1.2, key: 2.1, lamp: .12 };
export const tieR = t => [[0, .290, .100], [.05, .25, .145], [.12, .25, .16], [.21, .30, .14], [.30, .37, .07], [.37, .47, .0], [.40, .60, -.06], [.41, .74, -.10]];
export const KING = { tri: { at: [-.36, -.02, 13.6], h: 4.9, k: 2.6, w: 1300 }, sign: { at: [.215, .66, 8.2], s: .92, turn: .05, glow: .30, w: 230 }, ship: { at: [-.03, -.10, 11.2], rot: [.10, -.38, .35], s: .064 }, head: [-.36, .16, 10.5], s: .064, rz: .22, rx: .42, ry: -.10, smoke: 1.0, claws: [[[-.90, .06, 4.6], [.55, -.62, -.50], [-.25, -.55, .8], .040, 1], [[.93, .72, 4.6], [-.45, -.55, -.62], [.3, -.6, .75], .040, -1]],
  lights: [[[.05, .10, 9.2], [-.045, -.12, 11.2], 150, [1, .80, .55], .5], [[-1.1, .9, 15], [-.36, .2, 10.5], 2600, [1, .16, .04], 2.5], [[.5, 1.3, 14.5], [-.36, .2, 10.5], 2600, [1, .16, .04], 2.5], [[-1.5, .7, 6.5], [-.80, .1, 4.4], 260, [1, .20, .05], 1.2], [[1.4, 1.2, 6.5], [.9, .5, 4.6], 260, [1, .20, .05], 1.2], [[-.36, .02, 8.0], [-.36, .16, 10.5], 90, [.25, .80, 1], 1.2], [[-.36, .16, 9.2], [-.80, .1, 4.4], 420, [.22, .78, 1], 1.0], [[-.25, .45, 3.3], [.42, .05, 1.9], 46, [.22, .78, 1], .7], [[1.25, .5, 2.9], [.45, .0, 1.9], 60, [1, .16, .04], .6]] };
export const WORD = (s, c, T, x, y, z) => { label(s, "wd", g => { g.save(); g.translate(x, y); g.rotate(-.05); g.textAlign = "center"; g.lineJoin = "round"; g.font = `700 ${z}px Fredoka`;
  g.strokeStyle = g.fillStyle = "#0a0204"; g.lineWidth = z * .22; g.strokeText(T, 9, 12); g.strokeStyle = "#ffffff"; g.lineWidth = z * .142; g.strokeText(T, 0, 0); g.strokeStyle = "#17142b"; g.lineWidth = z * .078; g.strokeText(T, 0, 0);
  const q = g.createLinearGradient(0, -.73 * z, 0, 5); q.addColorStop(0, "#fff06a"); q.addColorStop(.5, "#ffd21f"); q.addColorStop(1, "#ff9d00"); g.fillStyle = q; g.fillText(T, 0, 0); g.restore(); })(c); return s; };
export const SHOTS = [
  sh(.5, 1.5, 42, (c, t) => { const s = sp("hall", t, { ...RED, king: [KING] }), r = run(1.15); man(s, t, { at: V(.62, 0, 6.8), ry: -.10, p: r, lean: .30, head: [-.40, .02, .06], face: YELL, band: 0, tie: tieR(t) }); look(c, V(.07, 1.25, 8.45), V(.13, 1.60, 6.8)); return WORD(s, c, "RUN!", 455, 830, 262); }),
];
