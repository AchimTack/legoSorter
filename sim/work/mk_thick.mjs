// hopper with only the thick kinds, 4 of each: which does a disc leave behind?
import fs from "fs"; import { V } from "../variants.mjs"; const [, , out, names, seeds, sec, wall] = process.argv, o = [];
const T = ["bush", "connector 2L", "angle 3L", "cross 3L", "cross block", "gear 8", "gear 12", "gear 16", "beam 2", "beam 3", "elbow 90", "cross 2 pins"], kinds = []; for (let i = 0; i < 3; i++) kinds.push(...T);
for (const s of Array(+seeds).keys()) for (const v of names.split(",")) o.push({ tag: v, disc: V[v], kinds, seed: s, seconds: +sec, wall: +wall, phys: { mu: .1 }, control: { feederOnly: true, dropEvery: 18 } });
fs.writeFileSync(out, JSON.stringify(o));
