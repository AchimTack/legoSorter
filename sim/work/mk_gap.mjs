import fs from "fs"; import { V } from "../variants.mjs"; const [, , out, grams, seeds, sec, wall, save] = process.argv, o = [];
const EVERY = { 'old 12+2': 60, 'new 13+1': 45, turbine: 42, zipper: 35, wave: 32, saw: 28.5, porthole: 28.5 };      // so that every disc delivers about 10.5 parts per minute (measured at 36)
const N = { "old 12+2": V.v2, "new 13+1": V["C 18x7.6+1"], porthole: V.porthole, saw: V.saw, turbine: V.turbine, wave: V.wave, zipper: V.zipper };
for (const s of seeds.split(",")) for (const t in N) o.push({ tag: t, disc: N[t], grams: +grams, seed: +s, seconds: +sec, wall: +wall, noCamera: true, control: { firstSpreader: true, upper: 1.6, dropEvery: EVERY[t] }, save: s == save ? "same_rate_" + t.replace(/\W+/g, "_") : undefined });
fs.writeFileSync(out, JSON.stringify(o));
