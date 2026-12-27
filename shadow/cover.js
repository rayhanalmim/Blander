// The cover of film 3: the guards kneel, he is afraid, and something huge stands on the wall behind him. No crown here: that is the secret of the film.
//   node cine/dump.js ../shadow/cover OUT 1 2      then shadow/film.py OUT PICS 1280 720 64 0/1 -
import { V, pose, H, mir, look, foot, man, shade, sp, sh, SCARED, WOW } from "./kit.js";
const CLAW = pose({ lean: .10, feet: [foot(-.24, .04, -.2), foot(.24, .04, .2)], r: { at: V(-.56, 1.66, .18), pole: V(-1, -.4, -.3), dir: V(-.25, 1, .2), palm: V(0, 0, 1), curl: .25 }, l: mir({ at: V(-.56, 1.66, .18), pole: V(-1, -.4, -.3), dir: V(-.25, 1, .2), palm: V(0, 0, 1), curl: .25 }) });
const wall = (s, t, o = {}) => shade(s, t, { at: V(o.x ?? 0, .05, 0), ry: 0, p: CLAW, head: [.12, 0, 0], wall: [[0, 18.2, 0], [1, 0, 0], [0, 0, 1]], light: [o.x ?? 0, -3.6, .25], box: [-9.5, 9.5, -.5, 15.5], op: .97, soft: 4, crown: 0, wob: .05 });
export const SHOTS = [
  sh(.5, 1.5, 34, (c, t) => { const s = sp("hall", t, { guards: "kneel", lamp: .55, f: 0, star: "wexby" }); man(s, t, { at: V(0, .17, 2.2), ry: .10, head: [.02, .18, .04], face: { ...SCARED, look: [.05, 0] }, band: 0, r: { at: V(-.24, .98, .30), pole: V(-1, -.5, -.2), dir: V(.3, .9, .3), palm: V(0, 0, 1), curl: .5 } }); wall(s, t); look(c, V(.15, 1.05, 8.2), V(0, 2.35, 0)); return s; }),
  sh(1.5, 2.5, 30, (c, t) => { const s = sp("hall", t, { guards: "kneel", lamp: .55, f: 0, star: "wexby" }); man(s, t, { at: V(1.5, .17, 4.6), ry: -.22, head: [.02, -.30, .05], face: { ...SCARED, look: [-.06, 0] }, band: 0 }); wall(s, t, { x: -1.2 }); look(c, V(.0, 1.35, 9.0), V(-.1, 2.3, 0)); return s; }),
];
