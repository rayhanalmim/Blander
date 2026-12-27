// Three pictures of Vega for the screen on the wall (the mouth closed, half open, open): node cine/dump.js ../shadow/vega OUT 1 2 3
import { V, go, who, sp, sh } from "./kit.js";
export const SHOTS = [0, 1, 2].map(i => sh(i + .5, i + 1.5, 26, (c, t, u) => { const s = sp("vegaroom", t, { star: "vega" }); who(s, "vega", 0, 0, 0, "stand", 0, { mouth_open: [0, .22, .45][i], eyebrows_left_inner_up: .5, eyebrows_right_inner_up: .5 }); go(c, 0, V(.05, 1.55, 2.3), V(0, 1.52, 0), V(.05, 1.55, 2.3), V(0, 1.52, 0)); return s; }));
