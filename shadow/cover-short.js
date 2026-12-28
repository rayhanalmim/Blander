// The tall picture (9:16) for the Short of film 3: the same monster, triangle and sign as on the cover of the film, one above the other. Words: tools/words.py.
//   places in KING: x, y from -1 to 1 of a WIDE picture, so in a tall one only x from -.31 to .31 is seen
import { V, look, man, sp, sh, run } from "./kit.js"; import { RED, YELL, tieR, KING } from "./cover.js";
const X = .34, L = KING.lights.map(([a, b, w, c, r]) => [[a[0] * X, a[1] + .09, a[2]], [b[0] < -.3 && b[0] > -.5 ? 0 : b[0] * X, b[1] + .09, b[2]], w, c, r]);
const TALL = { ...KING, tri: { ...KING.tri, at: [0, .02, 13.6], h: 6.6 }, sign: { ...KING.sign, at: [0, .80, 8.2], s: .86, turn: .03, w: 260 }, ship: { ...KING.ship, at: [.20, .02, 11.2] }, head: [0, .25, 10.5], s: .062, claws: [[[-.47, -.02, 6.4], [.62, -.72, -.30], [-.25, -.45, .85], .040, 1], [[.47, .02, 6.4], [-.62, -.72, -.35], [.3, -.45, .85], .040, -1]],
  lights: [[[.30, .10, 9.6], [.20, .02, 11.2], 45, [1, .80, .55], .4], ...L.slice(1, 7), [[-.16, .1, 3.3], [.0, -.25, 1.9], 50, [.22, .78, 1], .7], [[.42, .25, 2.9], [.0, -.3, 1.9], 80, [1, .30, .10], .6], [[-.05, .2, .7], [.0, -.3, 1.9], 10, [1, .86, .74], .5]] };
export const SHOTS = [
  sh(.5, 1.5, 58, (c, t) => { const s = sp("hall", t, { ...RED, king: [TALL] }), r = run(1.15); man(s, t, { at: V(.08, 0, 6.8), ry: -.06, p: r, lean: .24, head: [-.30, .02, .06], face: YELL, band: 0, tie: tieR(t) }); look(c, V(.07, 1.20, 8.66), V(.08, 1.94, 6.8)); return s; }),
];
