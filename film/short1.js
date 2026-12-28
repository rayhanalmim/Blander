// Tall picture (9:16) for the first Short of film 1: the rock is one second away. The words are put on by tools/words.py.
//   node cine/dump.js ../film/short1 OUT 1      then cine/film.py OUT PICS 1080 1920 72 0/1 -
import * as O from "./open.js"; import { V } from "../toon/kit.js"; import { tieUp } from "../toon/rig.js";
const px = V(1, 0, 0);
export const FEAR = { lid: 1.0, ew: .138, eh: .225, pu: .62, brow: .36, worry: .8, slant: 0, wide: 1.4, mouth: "scream" };
// The whole rock over the island, and he is close to us. eye: where we stand, tilt: how far we look up, at: where his head is in the picture (x, y from -1 to 1, metres away)
export const pic = (a, eye, to, fov, at, turn, head, r, l, face, wide = 9 / 16) => ({ a, b: a + 1, cam: q => O.SHOTS[0].cam(q), draw(c, t) { const s = O.SHOTS[0].draw(c, .9);
  c.fov = fov; c.position.copy(eye); c.up.set(0, 1, 0); c.lookAt(to); c.updateProjectionMatrix(); c.updateMatrixWorld(); const T = Math.tan(fov * Math.PI / 360), p = V(at[0] * T * wide * at[2], at[1] * T * at[2], -at[2]).applyMatrix4(c.matrixWorld);
  s.act.visible = true; s.act.position.set(p.x, p.y - 1.5, p.z); s.act.rotation.y = Math.atan2(eye.x - p.x, eye.z - p.z) + turn; s.act.set({ ...O.HOLD, head, hands: [r, l] }, { tie: tieUp(.4), hold: s.ham, face }); s.post = { ...s.post, zoom: 0 }; return s; } });
export const UP = { at: V(-.36, 1.45, .22), pole: V(-1, -.6, -.2), dir: V(-.10, .95, .30), palm: px, curl: 1 };
export const OPEN = { at: V(.40, 1.28, .30), pole: V(1, -.7, -.2), dir: V(.25, .9, .3), palm: V(-.1, .1, 1), curl: .12 };
export const SHOTS = [
  pic(.5, V(32, 36, 146), V(5, 71, -40), 58, [.0, -.25, 1.92], 0, [.02, 0, .05], UP, OPEN, { ...FEAR, look: [0, .03] }),
];
