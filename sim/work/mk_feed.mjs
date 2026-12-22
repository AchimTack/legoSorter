import fs from "fs"; import { V } from "../variants.mjs"; const [, , out, names, grams, seeds, sec, wall, mu, every = 36] = process.argv, o = [];
for (const s of Array(+seeds).keys()) for (const v of names == "all" ? Object.keys(V) : names.split(",")) o.push({ tag: v, disc: V[v], grams: +grams, seed: s, seconds: +sec, wall: +wall, phys: { mu: +mu }, control: { feederOnly: true, dropEvery: +every } });
fs.writeFileSync(out, JSON.stringify(o));
