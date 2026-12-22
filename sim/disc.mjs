// The parametric feeder disc as convex pieces. Frame of the disc: x up the slope, y across, z = away from the back plate. CURRENT is the archived v2 disc (12 + 2 pockets); the disc now in cad/feeder is "C 18x7.6+1" in variants.mjs
const { cos, sin, asin, PI } = Math, rad = d => d * PI / 180;
export const TILT = 50, AZ = 165, CX = 5, CZ = 62.9;
export const CURRENT = { name: "v2", R: 74, T: 5, back: .5, flare: 1, chamfer: .8, ridges: [[90, 12, 61], [270, 12, 61]], ridgeH: 3.5,
  pockets: [[44, 11, 1.95], ...Array(6).fill([18.2, 9.4, 1]), [44, 11, 1.95], ...Array(6).fill([18.2, 9.4, 1])] };   // [width, depth, share of the circle, depth at the front face (default: the same)], first one at angle 0
export function angles(d) { const tot = d.pockets.reduce((s, p) => s + p[2], 0); let a = -d.pockets[0][2] / 2; return d.pockets.map(p => { const q = rad((a + p[2] / 2) / tot * 360); a += p[2]; return q; }); }
// Free-form discs: d.form = name, d.pockets only sets their number. Each opening is a polygon [x radial, y sideways] at its pitch angle; the disc is cut into
// thin sectors, every sector keeps the solid stretches between the openings. Behind half the thickness the openings are 0.9 mm larger all round, so parts fall through.
export const FORMS = {      // o = how much larger, h = half the pitch in rad. The disc turns towards -y, so the wall at +y carries the part. The window starts at r 54
  porthole: o => [oval(65.4, 9.1 + o, 4.7 + o)],
  saw: (o, k, h) => { const p = [], n = 7; for (let i = 0; i <= n; i++) { const a = -h * .92 + (h * 1.72) * i / n, r = 74.01 - (9 + o) * i / n; p.push([r * cos(a), r * sin(a)]); } const e = h * .8 + o / 74; p.push([65 * cos(e), 65 * sin(e)], [80 * cos(e), 80 * sin(e)], [80 * cos(h * .92), -80 * sin(h * .92)]); return [p]; },
  turbine: o => { const w = 4.5 + o, c = Math.SQRT1_2, q = (l, m) => [57 + l * c + m * c, -l * c + m * c + 6]; return [[q(-o, -w), q(34, -w), q(34, w), q(-o, w)]]; },
  wave: (o, k, h) => { const p = []; for (let i = 0; i <= 10; i++) { const a = h * .96 * (i / 5 - 1), r = 74 - (8.6 + o) * (1 + cos(PI * a / h)) / 2; p.push([r * cos(a), r * sin(a)]); } p.push([82 * cos(h * .96), 82 * sin(h * .96)], [82 * cos(h * .96), -82 * sin(h * .96)]); return [p]; },
  zipper: (o, k) => [k % 2 ? oval(60.2, 9.1 + o, 4.7 + o) : [[66.4 - o, -9.1 - o], [80, -9.1 - o], [80, 9.1 + o], [66.4 - o, 9.1 + o]]],
};
const oval = (r, w, h) => { const p = [], l = w - h; for (const s of [1, -1]) for (let i = 0; i <= 4; i++) { const a = (i / 4 - .5) * PI; p.push([r + s * h * sin(a), s * (l + h * cos(a))]); } return p; };
function freeform(d) {
  const { R, back: n0 } = d, n1 = n0 + d.T, n = d.pockets.length, h = PI / n, r0 = 48, out = [], hub = [], T = 2 * PI;
  for (const [z0, z1, o] of [[n0, n0 + d.T / 2, .9], [n0 + d.T / 2, n1, 0]]) {
    const E = [], A = [], add = a => A.push(((a % T) + T) % T);
    for (let k = 0; k < n; k++) for (const g of FORMS[d.form](o, k, h)) { const c = cos(2 * h * k), s = sin(2 * h * k), q = g.map(([x, y]) => [x * c - y * s, x * s + y * c]);
      q.forEach((a, i) => { const b = q[(i + 1) % q.length]; E.push([a, b]); add(Math.atan2(a[1], a[0]));
        const dx = b[0] - a[0], dy = b[1] - a[1], aa = dx * dx + dy * dy, bb = a[0] * dx + a[1] * dy, cc = a[0] ** 2 + a[1] ** 2 - R * R, D = bb * bb - aa * cc; if (D > 0) for (const sg of [-1, 1]) { const t = (-bb + sg * Math.sqrt(D)) / aa; if (t > 0 && t < 1) add(Math.atan2(a[1] + t * dy, a[0] + t * dx)); } }); }
    A.sort((a, b) => a - b); const B = [], first = A[0]; A.push(first + T); for (let i = 0; i + 1 < A.length; i++) { const w = A[i + 1] - A[i]; if (w < 1e-4) continue; const m = Math.ceil(w / .09); for (let j = 0; j < m; j++) B.push([A[i] + w * j / m, A[i] + w * (j + 1) / m]); }
    const cuts = (th, mid) => { const c = cos(th), s = sin(th), cm = cos(mid), sm = sin(mid), x = []; for (const [a, b] of E) { const dx = b[0] - a[0], dy = b[1] - a[1], dm = cm * dy - sm * dx, tm = (a[0] * dy - a[1] * dx) / dm, um = (a[0] * sm - a[1] * cm) / dm; if (!(um >= 0 && um < 1 && tm > 0)) continue; x.push([tm, (a[0] * dy - a[1] * dx) / (c * dy - s * dx)]); } return x.sort((p, q) => p[0] - q[0]).map(p => Math.min(R, p[1])); };
    for (const [a, b] of B) { const mid = (a + b) / 2, ca = [r0, ...cuts(a, mid), R], cb = [r0, ...cuts(b, mid), R]; if (ca.length % 2) throw Error("open outline " + d.form);
      for (let i = 0; i < ca.length; i += 2) if (Math.max(ca[i + 1] - ca[i], cb[i + 1] - cb[i]) > .3) { const p = []; for (const z of [z0, z1]) p.push([ca[i] * cos(a), ca[i] * sin(a), z], [ca[i + 1] * cos(a), ca[i + 1] * sin(a), z], [cb[i + 1] * cos(b), cb[i + 1] * sin(b), z], [cb[i] * cos(b), cb[i] * sin(b), z]); out.push(p); } }
  }
  for (const z of [n0, n1]) for (let i = 0; i < 40; i++) hub.push([48.8 * cos(i * PI / 20), 48.8 * sin(i * PI / 20), z]); out.push(hub);
  return out;
}
const ridges = (d, n1) => d.ridges.map(([a, r1, r2]) => { const p = [], c = cos(rad(a)), s = sin(rad(a)); for (const x of [r1, r2]) for (const [y, z] of [[-4, -.5], [4, -.5], [-1, d.ridgeH], [1, d.ridgeH]]) p.push([x * c - y * s, x * s + y * c, n1 + z]); return p; });
export function pieces(d) {
  if (d.form) return [...freeform(d), ...ridges(d, d.back + d.T)];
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
