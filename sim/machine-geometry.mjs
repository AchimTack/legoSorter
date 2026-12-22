// Frame, transforms and static CAD shapes, used by the physics and by the viewer. Units mm; the frame is that of the lower separator.
import { AZ, CX, CZ, TILT } from "./disc.mjs";
const { PI, cos, sin, hypot, atan2, abs } = Math, DEG = PI / 180, RPM = 2 * PI / 60;
export const Zof = { camera: -97, lower: 0, upper: 60, feeder: 120 }, CAMERA_TURN = 146.5;
export const E = [cos(AZ * DEG), sin(AZ * DEG), 0], Y = [-sin(AZ * DEG), cos(AZ * DEG), 0], ct = cos(TILT * DEG), st = sin(TILT * DEG);
export const U = [ct * E[0], ct * E[1], st], N = [-st * E[0], -st * E[1], ct], centre = d => [(d.CX ?? CX) * E[0], (d.CX ?? CX) * E[1], (d.CZ ?? CZ) + Zof.feeder], C = centre({});
export const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
export function quatOf(x, y, z) {   // from three column axes
  const t = x[0] + y[1] + z[2]; let q;
  if (t > 0) { const s = .5 / Math.sqrt(t + 1); q = [(y[2] - z[1]) * s, (z[0] - x[2]) * s, (x[1] - y[0]) * s, .25 / s]; }
  else if (x[0] > y[1] && x[0] > z[2]) { const s = 2 * Math.sqrt(1 + x[0] - y[1] - z[2]); q = [.25 * s, (y[0] + x[1]) / s, (z[0] + x[2]) / s, (y[2] - z[1]) / s]; }
  else if (y[1] > z[2]) { const s = 2 * Math.sqrt(1 + y[1] - x[0] - z[2]); q = [(y[0] + x[1]) / s, .25 * s, (z[1] + y[2]) / s, (z[0] - x[2]) / s]; }
  else { const s = 2 * Math.sqrt(1 + z[2] - x[0] - y[1]); q = [(z[0] + x[2]) / s, (z[1] + y[2]) / s, .25 * s, (x[1] - y[0]) / s]; }
  return q;
}
export const qmul = (a, b) => [a[3] * b[0] + a[0] * b[3] + a[1] * b[2] - a[2] * b[1], a[3] * b[1] - a[0] * b[2] + a[1] * b[3] + a[2] * b[0], a[3] * b[2] + a[0] * b[1] - a[1] * b[0] + a[2] * b[3], a[3] * b[3] - a[0] * b[0] - a[1] * b[1] - a[2] * b[2]];
export const TILTQ = quatOf(U, Y, N);

const b64 = (s, T) => { const b = typeof Buffer !== "undefined" ? Uint8Array.from(Buffer.from(s, "base64")) : Uint8Array.from(atob(s), c => c.charCodeAt(0)); return new T(b.buffer); };
export function mesh(m, z = 0, turn = 0) { const v = b64(m.v, Float32Array).slice(), i = b64(m.i, Uint32Array), c = cos(turn * DEG), s = sin(turn * DEG); for (let k = 0; k < v.length; k += 3) { const x = v[k], y = v[k + 1]; v[k] = x * c - y * s; v[k + 1] = x * s + y * c; v[k + 2] += z; } return { v, i }; }
export function statics(meshes) {     // [name, vertices, triangles] of everything that stands still
  const o = [], add = (n, m) => o.push([n, m.v, m.i]);
  add("feederHousing", mesh(meshes.feeder.Feeder_Housing, Zof.feeder)); add("dropChute", mesh(meshes.feeder.Drop_Chute, Zof.feeder));
  for (const s of ["upper", "lower"]) for (const b of ["Housing", "Funnel", "Deflector"]) add(s + b, mesh(meshes.separator[b], Zof[s]));
  if (meshes.camera_module) for (const b of ["Camera_Housing", "Flap", "Flap_Holder", "Camera", "Lid"]) add(b, mesh(meshes.camera_module[b], Zof.camera, CAMERA_TURN));
  return o;
}

