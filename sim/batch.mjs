// node batch.mjs jobs.json out.json [processes]   Runs many simulations next to each other; each job: {tag, seconds, wall, save, grams, seed, disc, control, phys, meshes: {feeder: path}}
import fs from "fs"; import { spawn } from "child_process"; import { fileURLToPath } from "url"; import os from "os";
const [, , jf, of, np] = process.argv;
if (jf == "--one") {
  const { Machine } = await import("./machine.mjs"), { readMeshes, save } = await import("./io.mjs"), j = JSON.parse(fs.readFileSync(0)); await Machine.init();
  const meshes = readMeshes(j.meshes); if (j.noCamera) delete meshes.camera_module; const m = new Machine({ ...j, meshes, record: j.save ? .024 : 0 }); if (j.control?.ideal) { m.level = 0; m.mode = 'run'; } else m.fill(); const r = m.run(j.seconds, j.wall || 1e9); if (j.save) save(j.save, m.recording(r)); process.stdout.write(JSON.stringify({ tag: j.tag, ...r }));
} else {
  try { os.setPriority(os.constants.priority.PRIORITY_BELOW_NORMAL); } catch {}
  const jobs = JSON.parse(fs.readFileSync(jf)), out = []; let k = 0; const one = () => { if (k >= jobs.length) return; const j = jobs[k++], p = spawn(process.execPath, [fileURLToPath(import.meta.url), "--one"], { stdio: ["pipe", "pipe", "inherit"] }); let s = ""; p.stdout.on("data", d => s += d); p.stdin.end(JSON.stringify(j));
    p.on("close", c => { try { out.push(JSON.parse(s)); } catch { console.log("FAILED", j.tag, j.seed, c, s.slice(0, 200)); } fs.writeFileSync(of, JSON.stringify(out)); one(); }); };
  for (let i = 0; i < (+np || 6); i++) one();
}
