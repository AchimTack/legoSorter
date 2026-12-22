// Small LEGO Technic parts as compound shapes. Masses are approximate catalogue values (g), sizes in mm.
// Only parts that pass the machine easily: at most 24 mm long and 17.4 mm wide. Narrowest places: 14.5 mm between lens and ramp, funnels 30 mm deep, intake window 41 mm.
// name: [share of the mix, mass, colour, [shapes]]; shape = [type, sizes, position, axis]
const X = 0, Y = 1, Z = 2;
const cyl = (r, l, p = [0, 0, 0], ax = X) => ["cyl", [r, l], p, ax];
const box = (a, b, c, p = [0, 0, 0]) => ["box", [a, b, c], p, Z];
const axle = (l, p = [0, 0, 0]) => ["axle", [l], p, X];        // hull of the cross profile: 4.8 mm over the ribs, 1.8 mm wide
export const PARTS = {
  "pin 2L":       [24, .17, 0x2b2b2e, [cyl(2.4, 16), cyl(2.85, 1.8)]],
  "pin 3L":       [9, .27, 0x1f5fbf, [cyl(2.4, 24), cyl(2.85, 1.8, [-4, 0, 0])]],
  "axle pin":     [6, .18, 0x2f7fd0, [cyl(2.4, 8, [-4, 0, 0]), cyl(2.85, 1.8), axle(8, [4, 0, 0])]],
  "axle 2L":      [8, .23, 0xc4281b, [axle(16)]],
  "axle 3L":      [8, .35, 0x9ba19d, [axle(24)]],
  "bush":         [7, .20, 0xa3a2a4, [cyl(3.7, 2.2, [-2.9, 0, 0]), cyl(3.0, 8), cyl(3.7, 2.2, [2.9, 0, 0])]],
  "half bush":    [4, .10, 0xf2cd37, [cyl(3.7, 4)]],
  "connector 2L": [4, .45, 0x6c6e68, [cyl(3.7, 16)]],
  "angle conn.":  [4, .60, 0x3b3d3f, [cyl(3.7, 16, [-4, 0, 0]), cyl(3.7, 8, [4, 0, 0], Y), cyl(3.7, 6, [7, 0, 0])]],
  "cross block":  [4, .45, 0x3b3d3f, [cyl(3.7, 8, [-4, 0, 0], Z), cyl(3.7, 8, [4, 0, 0], Y), box(8, 5, 5)]],
  "gear 8":       [2, .25, 0x6c6e68, [cyl(4.6, 8, [0, 0, 0], Z)]],
  "gear 12":      [4, .40, 0xd9bb7b, [cyl(6.6, 4.5, [0, 0, 0], Z), cyl(4, 7.6, [0, 0, 0], Z)]],
  "gear 16":      [3, .70, 0x6c6e68, [cyl(8.6, 4.2, [0, 0, 0], Z), cyl(4, 7.8, [0, 0, 0], Z)]],
  "plate 1x1":    [7, .16, 0xf4f4f4, [box(7.8, 7.8, 3.2), cyl(2.4, 1.7, [0, 0, 2.4], Z)]],
  "beam 2":       [3, .32, 0xc4281b, [box(8, 7.4, 7.8), cyl(3.9, 7.4, [-4, 0, 0], Y), cyl(3.9, 7.4, [4, 0, 0], Y)]],
  "beam 3":       [4, .48, 0x237841, [box(16, 7.4, 7.8), cyl(3.9, 7.4, [-8, 0, 0], Y), cyl(3.9, 7.4, [8, 0, 0], Y)]],
};
export function rngOf(seed) { let a = (seed * 7919 + 12345) >>> 0; return () => { a = (a + 0x6D2B79F5) >>> 0; let t = a; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
export function mix(grams, rnd) {      // random parts with the shares above until the mass is reached
  const names = Object.keys(PARTS), sum = names.reduce((s, k) => s + PARTS[k][0], 0), out = []; let m = 0;
  while (m < grams) { let u = rnd() * sum, i = 0; while ((u -= PARTS[names[i]][0]) > 0) i++; out.push(names[i]); m += PARTS[names[i]][1]; }
  return out;
}
export const axleHull = l => { const p = []; for (const x of [-l / 2, l / 2]) for (const a of [1, -1]) for (const b of [1, -1]) p.push(x, a * 2.4, b * .9, x, a * .9, b * 2.4); return p; };
