// The whole film: every chapter in one list
import * as O from "./open.js"; import * as A from "./a.js"; import * as B from "./b.js"; import * as C from "./c.js";
export const SHOTS = [...O.SHOTS.slice(0, -1), ...A.SHOTS, ...B.SHOTS, ...C.SHOTS];
