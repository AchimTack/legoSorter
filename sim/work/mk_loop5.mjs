// confirmation: more seeds, v2 at the same speed, higher friction, and a jam test with thick parts only
import fs from "fs"; import { V } from "../variants.mjs"; const o = [], c = V["C 18x7.6+1"], tight = { ...c, name: "C 0.4 tighter", pockets: c.pockets.map((p, i) => i ? [18.2, 7.2, 1, 7.2] : p) }, f = { upper: 1.6 };
const L = (tag, disc, seed, control = {}, phys = {}) => o.push({ tag, disc, grams: 40, seed, seconds: 900, wall: 1700, control, phys });
for (const s of [3, 4, 5, 6]) L("C up 1.6 every 36", c, s, f);
for (const s of [1, 2]) { L("v2 up 1.6 every 36", V.v2, s, f); L("C up 1.6 friction .2", c, s, f, { mu: .2 }); L("v2 up 1.2 friction .2", V.v2, s, {}, { mu: .2 }); }
const T = ["bush", "connector 2L", "angle 3L", "cross 3L", "cross block", "gear 8", "gear 12", "gear 16", "beam 2", "beam 3", "elbow 90", "cross 2 pins"], kinds = [...T, ...T, ...T, ...T];
for (const s of [11, 12]) for (const [t, d] of [["thick C", c], ["thick C 0.4 tighter", tight]]) for (const mu of [.1, .2]) o.push({ tag: `${t} mu ${mu}`, disc: d, kinds, seed: s, seconds: 400, wall: 500, phys: { mu }, control: { feederOnly: true, dropEvery: 18 } });
fs.writeFileSync("work/l5.json", JSON.stringify(o));
