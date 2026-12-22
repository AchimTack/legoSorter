// physics checks: rebound on a printed face, sliding friction, and the spreaders fed with single parts from above
import RAPIER from "./lib/rapier.mjs"; import fs from "fs"; import { save } from "./io.mjs"; import { Machine, Zof, U, N, C } from "./machine.mjs"; import { PARTS } from "./parts.mjs";
const meshes = Object.fromEntries(["feeder", "separator", "camera_module"].map(n => [n, JSON.parse(fs.readFileSync(new URL(`meshes/${n}.json`, import.meta.url)))]));
await Machine.init(); const ph = JSON.parse(process.argv[3] || "{}");
if (process.argv[2] == "bounce") for (const dt of [.004, .002, .001]) for (const freq of [30, 60, 120]) {
  const w = new RAPIER.World({ x: 0, y: 0, z: -9810 }); Object.assign(w.integrationParameters, {}); const I = w.integrationParameters; I.lengthUnit = 10; I.dt = dt; I.numSolverIterations = 4; I.contact_natural_frequency = freq;
  w.createCollider(RAPIER.ColliderDesc.trimesh(new Float32Array([-500, -500, 0, 500, -500, 0, 500, 500, 0, -500, 500, 0]), new Uint32Array([0, 1, 2, 0, 2, 3])).setRestitution(.5).setFriction(.38));
  const bs = [0, 1, 2, 3].map(i => { const b = w.createRigidBody(RAPIER.RigidBodyDesc.dynamic().setTranslation(i * 50, 0, 50 + i)); w.createCollider(RAPIER.ColliderDesc.ball(4).setRestitution(.5).setMass(.3).setFriction(.38), b); return b; });
  const top = [0, 0, 0, 0], hit = [0, 0, 0, 0], low = [99, 99, 99, 99]; for (let k = 0; k < .3 / dt; k++) { w.step(); bs.forEach((b, i) => { const z = b.translation().z, v = b.linvel().z; low[i] = Math.min(low[i], z - 4); if (hit[i] == 0 && v > 0) hit[i] = 1; if (hit[i]) top[i] = Math.max(top[i], z - 4); }); }
  console.log("dt", dt, "freq", freq, "restitution", top.map((h, i) => Math.sqrt(h / (46 + i)).toFixed(2)).join(" "), "deepest", low.map(v => v.toFixed(2)).join(" "));
} else {     // n single parts, one after the other, dropped where the feeder window is
  const kinds = []; const names = Object.keys(PARTS); for (let i = 0; i < 95; i++) kinds.push(names[i % names.length]);
  const m = new Machine({ meshes, kinds, phys: ph, seed: +process.argv[2], record: process.argv[4] ? .024 : 0 }); let k = 0; const w0 = Date.now(); m.mode = "run"; m.spin(0, 1.2, 7); let next = 0;
  while (Date.now() - w0 < 42000 && (k < m.n || m.stage.some(s => s > 0 && s < 7))) { if (m.t >= next && k < m.n) { next = m.t + 2.5; const y = 2.6 + (m.rnd() - .5) * 16; m.put(k, [0, 1, 2].map(j => C[j] + 66 * U[j] + y * [-Math.sin(165 * Math.PI / 180), Math.cos(165 * Math.PI / 180), 0][j] - 9 * N[j])); m.stage[k] = 1; k++; } m.advance(); m.stage.forEach((s, i) => { if (s == 7) m.store(i, 8); }); }
  const d = (a, b) => m.when.filter(w => w[b] != null && w[a] != null).map(w => w[b] - w[a]).sort((x, y) => x - y), q = a => a.length ? [0, .1, .5, .9, .999].map(p => a[a.length * p | 0].toFixed(1)).join("/") : "-";
  if (process.argv[4]) { m.level = 0; save(process.argv[4], m.recording(m.result(1, 0))); }
  const c = {}; m.stage.forEach(s => c[s] = (c[s] || 0) + 1);
  console.log(process.argv[2], JSON.stringify(ph), "in", k, "stages", JSON.stringify(c), "sim", m.t.toFixed(0), "x" + (m.t / (Date.now() - w0) * 1000).toFixed(1), "fall", q(d(2, 3)), "upper", q(d(3, 4)), "transfer", q(d(4, 5)), "lower", q(d(5, 6)), "to flap", q(d(6, 7)), "lost", JSON.stringify(m.lost), "slow", JSON.stringify(m.result(1, 0).rest.filter(r => r.dwell > 60)));
}
