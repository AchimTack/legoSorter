import fs from "fs"; import { Machine } from "./machine.mjs";
const [g, T, ph] = [+process.argv[2], +process.argv[3], JSON.parse(process.argv[4] || "{}")];
const meshes = Object.fromEntries(["feeder", "separator", "camera_module"].map(n => [n, JSON.parse(fs.readFileSync(new URL(`meshes/${n}.json`, import.meta.url)))]));
await Machine.init(); let t = Date.now(); const m = new Machine({ meshes, grams: g, phys: ph, seed: +(process.argv[5] || 0) }); const b = Date.now() - t; t = Date.now(); m.fill(); const f = Date.now() - t, Tf = m.t; const lf = m.lost.length;
const r = m.run(T, 40);
console.log(JSON.stringify(ph), `build ${b} ms, parts ${m.n}, fill ${(f / 1000).toFixed(1)} s for ${Tf.toFixed(1)}, lost in fill ${lf}, run x${(r.sim / r.wall).toFixed(2)} real time (${r.sim} s)`, JSON.stringify({ ...r, L: r.L.map(a => a.kinds.length).join(""), drops: r.drops.length, rest: r.rest.length, lost: r.lost.slice(0, 6) }));
