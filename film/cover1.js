// Second YouTube picture of film 1 (16:9), to try against the first one: fear, the rock, and the number 1,000. The words are put on by tools/words.py.
import { V } from "../toon/kit.js"; import { pic, FEAR, UP, OPEN } from "./short1.js";
export const SHOTS = [
  pic(.5, V(32, 36, 146), V(-50, 76, -54), 47, [-.46, .10, 1.36], .12, [.02, -.12, .05], UP, OPEN, { ...FEAR, look: [.05, .03] }, 16 / 9),
];
