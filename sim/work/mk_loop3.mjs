import fs from "fs"; import { V } from "../variants.mjs"; const o = [], c = V["C 18x7.6+1"];
o.push({ tag: "v2 200 g", disc: V.v2, grams: 200, seed: 0, seconds: 900, wall: 2100, save: "v2_200g" }, { tag: "C 200 g", disc: c, grams: 200, seed: 0, seconds: 900, wall: 2100, save: "new_disc_C_200g" });
for (const s of [1, 2, 3, 4]) for (const [t, d] of [["v2 40 g", V.v2], ["C 40 g", c]]) o.push({ tag: t, disc: d, grams: 40, seed: s, seconds: 900, wall: 2000, save: s == 1 ? (t[0] == "v" ? "v2_40g" : "new_disc_C_40g") : undefined });
fs.writeFileSync("work/l3.json", JSON.stringify(o));
