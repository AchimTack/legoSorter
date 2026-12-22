// node only: reads the meshes, writes recordings (gzip: 4 byte header length, header JSON, padding, data)
import fs from "fs"; import zlib from "zlib"; import { fileURLToPath } from "url";
export const here = p => fileURLToPath(new URL(p, import.meta.url));
export const readMeshes = (over = {}) => Object.fromEntries(["feeder", "separator", "camera_module"].map(n => [n, JSON.parse(fs.readFileSync(over[n] || here(`meshes/${n}.json`)))]));
export function save(name, rec) {
  let h = Buffer.from(JSON.stringify(rec.head)); h = Buffer.concat([h, Buffer.alloc((8 - (h.length + 4) % 8) % 8, 32)]); const n = Buffer.alloc(4); n.writeUInt32LE(h.length);
  fs.mkdirSync(here("runs"), { recursive: true }); fs.writeFileSync(here(`runs/${name}.run.gz`), zlib.gzipSync(Buffer.concat([n, h, ...rec.parts.map(a => Buffer.from(a.buffer))]), { level: 9 }));
  const l = fs.readdirSync(here("runs")).filter(f => f.endsWith(".run.gz")).map(f => f.slice(0, -7)).sort(); fs.writeFileSync(here("runs/index.json"), JSON.stringify(l));
}
