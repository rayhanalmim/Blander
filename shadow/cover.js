// The cover of film 3: the guards kneel, he is afraid, and something huge stands on the wall behind him. No crown here: that is the secret of the film.
//   node cine/dump.js ../shadow/cover OUT 1 2      then shadow/film.py OUT PICS 1280 720 64 0/1 -
import { V, pose, H, mir, look, foot, man, shade, sp, sh, SCARED, WOW } from "./kit.js";
const CLAW = pose({ lean: .10, feet: [foot(-.24, .04, -.2), foot(.24, .04, .2)], r: { at: V(-.56, 1.66, .18), pole: V(-1, -.4, -.3), dir: V(-.25, 1, .2), palm: V(0, 0, 1), curl: .25 }, l: mir({ at: V(-.56, 1.66, .18), pole: V(-1, -.4, -.3), dir: V(-.25, 1, .2), palm: V(0, 0, 1), curl: .25 }) });
const wall = (s, t, o = {}) => shade(s, t, { at: V(o.x ?? 0, .05, 0), ry: 0, p: CLAW, head: [.12, 0, 0], wall: [[0, 18.2, 0], [1, 0, 0], [0, 0, 1]], light: [(o.x ?? 0) * .62, -2.75, .25], box: [-12, 10, -.5, 19], op: .97, soft: 4, crown: 0, wob: .05 });
const HALL = { guards: "kneel", lamp: .20, noshaft: 1, wash: .20, gap: 2.1, f: 0, star: "wexby", key: 1.5 };
export const SHOTS = [
  sh(.5, 1.5, 38, (c, t) => { const s = sp("hall", t, HALL); man(s, t, { at: V(1.0, 0, 7.2), ry: -.16, head: [-.02, -.10, .06], face: { ...SCARED, look: [-.10, .04] }, band: 0 }); wall(s, t, { x: -1.0 }); look(c, V(.0, 1.15, 10.2), V(-.05, 2.15, 0)); return s; }),
  sh(1.5, 2.5, 38, (c, t) => { const s = sp("hall", t, HALL); man(s, t, { at: V(0, 0, 6.4), ry: 0, head: [.02, 0, .05], face: { ...SCARED, look: [.12, .06] }, band: 0 }); wall(s, t); look(c, V(.0, .85, 10.0), V(0, 2.6, 0)); return s; }),
];
