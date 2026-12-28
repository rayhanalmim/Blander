// The Short of film 3 (9:16, under 20 s): the opening, then "why is it called Area 51". The shots of the film with the camera moved a little, so that they fit a tall picture.
import { SHOTS as ALL } from "./scenes.js"; import * as THREE from "three";
const V = (x, y, z) => new THREE.Vector3(x, y, z);
const TALL = { 9.9: c => { c.lookAt(V(1.7, 1.35, 5)); }, 203.45: c => { c.fov = 31; c.lookAt(V(-.35, 1.36, .10)); }, 204.5: c => { c.fov = 21; } };
const START = t => 1 + (t - .5) * 1.35 / 1.85;   // the black start with closed eyes is left out: a Short must show something at once
export const SHOTS = ALL.map(s => s.a === 0 ? { ...s, draw: (c, t) => s.draw(c, START(t)) } : TALL[s.a] ? { ...s, draw(c, t) { const r = s.draw(c, t); TALL[s.a](c); c.updateProjectionMatrix(); c.updateMatrixWorld(); return r; } } : s);
