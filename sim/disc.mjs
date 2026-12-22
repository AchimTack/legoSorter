// The parametric feeder disc as convex pieces. Frame of the disc: x up the slope, y across, z = away from the back plate. Same numbers as cad/feeder/feeder_build.py
const { cos, sin, asin, PI } = Math, rad = d => d * PI / 180;
export const TILT = 50, AZ = 165, CX = 5, CZ = 62.9;
export const CURRENT = { name: "v2", R: 74, T: 5, back: .5, flare: 1, chamfer: .8, ridges: [[90, 12, 61], [270, 12, 61]], ridgeH: 3.5,
  pockets: [[44, 11, 1.95], ...Array(6).fill([18.2, 9.4, 1]), [44, 11, 1.95], ...Array(6).fill([18.2, 9.4, 1])] };   // [width, depth, share of the circle, depth at the front face (default: the same)], first one at angle 0
export function angles(d) { const tot = d.pockets.reduce((s, p) => s + p[2], 0); let a = -d.pockets[0][2] / 2; return d.pockets.map(p => { const q = rad((a + p[2] / 2) / tot * 360); a += p[2]; return q; }); }
export function pieces(d) {
  const { R, back: n0, flare: fl, chamfer: ch } = d, n1 = n0 + d.T, ps = d.pockets, an = angles(d), n = ps.length, r0 = 15, out = [];
  const rot = (x, y, a, z) => [x * cos(a) - y * sin(a), x * sin(a) + y * cos(a), z], zs = [n0, n1];
  for (let k = 0; k < n; k++) {
    const [w, dB, , dF = dB] = ps[k], [w2, eB, , eF = eB] = ps[(k + 1) % n], at = (b, f, z) => b + (f - b) * (z - n0) / d.T, a = an[k], b = an[(k + 1) % n] + (k == n - 1 ? 2 * PI : 0); let p = [];
    for (const z of zs) { const q = R - at(dB, dF, z); for (const [x, y] of [[r0, -4], [r0, 4], [q, w / 2 + fl], [q, -w / 2 - fl]]) p.push(rot(x, y, a, z)); }
    out.push(p); p = [];
    for (const [z, e] of [[n0, fl], [n1 - ch, 0], [n1, ch]]) {        // web between two pockets
      p.push(rot(R - at(dB, dF, z), w / 2 + e, a, z), rot(R - at(eB, eF, z), -w2 / 2 - e, b, z));
      const e0 = a + asin((w / 2 + e) / R), e1 = b - asin((w2 / 2 + e) / R);
      for (let i = 0; i < 7; i++) { const q = e0 + (e1 - e0) * i / 6; p.push([R * cos(q), R * sin(q), z]); }
    }
    out.push(p); p = [];
    for (const z of zs) p.push(rot(r0, 0, a, z), rot(r0, 0, b, z), rot(R - at(dB, dF, z), w / 2, a, z), rot(R - at(eB, eF, z), -w2 / 2, b, z));
    out.push(p);
  }
  const hub = []; for (const z of zs) for (let i = 0; i < 24; i++) hub.push(rot(18, 0, i * PI / 12, z)); out.push(hub);
  for (const [a, r1, r2] of d.ridges) { const p = []; for (const x of [r1, r2]) for (const [y, z] of [[-4, -.5], [4, -.5], [-1, d.ridgeH], [1, d.ridgeH]]) p.push(rot(x, y, rad(a), n1 + z)); out.push(p); }
  return out;
}
export function cone() {      // separator cone with its 20 ribs, checked against the CAD mesh (0.05 mm)
  const c = r => 40.62 - (Math.max(r, 15) - 15) * .364, body = [], out = [body];
  for (const [r, z] of [[15, 40.62], [85, c(85)], [85.4, 14.4], [85.4, 13]]) for (let i = 0; i < 120; i++) body.push([r * cos(i * PI / 60), r * sin(i * PI / 60), z]);
  for (let k = 0; k < 20; k++) { const a = rad(18 * k - 3), p = [];
    for (const [r, hs] of [[58, [-1, .3]], [59.5, [-1, 1.4]], [85.2, [-1, 1.4]]]) for (const h of hs) for (const s of h < 1 ? [-.85, .85] : [-.55, .55]) p.push([r * cos(a) - s * sin(a), r * sin(a) + s * cos(a), c(r) + h]);
    out.push(p); }
  return out;
}
