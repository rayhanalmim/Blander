// Test: the five feelings of the tie. node cine/dump.js ../pyramid/ties OUT .5 1.5 2.5 3.5 4.5
import { V, sh, sp, go, man, SCARED, SAD, KIND, WOW, HARD } from "./kit.js";
const F = [[{}, KIND], [{ up: 1 }, SCARED], [{ sad: 1 }, SAD], [{ to: V(1, .15, .5), k: 1 }, HARD], [{}, WOW, -1]];
export const SHOTS = F.map(([feel, face, side], i) => sh(i, i + 1, 30, (c, t, u) => { const s = sp("hall", t, {}); man(s, t, { at: V(0, 0, 0), ry: i > 2 ? -.5 : 0, feel, side, face }); go(c, u, V(0, 1.5, 3.4), V(0, 1.35, 0), V(0, 1.5, 3.4), V(0, 1.35, 0)); return s; }));
