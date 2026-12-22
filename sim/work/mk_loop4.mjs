import fs from "fs"; import { V } from "../variants.mjs"; const o = [], c = V["C 18x7.6+1"];
for (const s of [1, 2]) for (const [t, d, k] of [["C every 28", c, { dropEvery: 28 }], ["C every 22", c, { dropEvery: 22 }], ["C up 1.6 every 36", c, { upper: 1.6 }], ["C up 1.6 every 28", c, { upper: 1.6, dropEvery: 28 }], ["v2 every 28", V.v2, { dropEvery: 28 }]]) o.push({ tag: t, disc: d, grams: 40, seed: s, seconds: 900, wall: 1700, control: k });
fs.writeFileSync("work/l4.json", JSON.stringify(o));
