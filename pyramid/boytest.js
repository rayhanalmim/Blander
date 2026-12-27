import { V, go, sh, C4, king, TW, INN, YAY } from "./kit.js";
const T = [["stand", { mouth_corner_puller: .6 }], ["talk", { ...INN, ...TW(1.23) }], ["happy", { ...YAY, mouth_open: .3 }], ["sad", { ...INN }]];   // the boy: four faces
export const SHOTS = T.map(([p, m], i) => sh(i, i + 1, 22, (c, t, u) => { const s = C4(t, { star: "boy", key: 1.6 }); king(s, .1, .4, -.1, p, { k: 1.3, mask: 0, mood: m }); go(c, 0, V(.35, 1.12, 3.1), V(.1, .92, .4), V(.35, 1.12, 3.1), V(.1, .92, .4)); return s; }));
