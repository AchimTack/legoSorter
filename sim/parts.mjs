// Small LEGO Technic parts as compound shapes. Masses are approximate catalogue values (g), sizes in mm.
// Shares: how often the machine sorted each LEGO number on 2026-12-21 (logs/parts.csv on the Pi); only Technic parts, no plates or bricks. Shapes are simplified.
// Only parts that pass the machine easily: at most 24 mm long and 17.4 mm wide. Narrowest places: 14.5 mm between lens and ramp, funnels 30 mm deep, intake window 41 mm.
// name: [count in the log, mass, colour, [shapes], pieces of it in LEGO sets (Brick Architect parts guide, 2026-12-22)]; shape = [type, sizes, position, axis]
const X = 0, Y = 1, Z = 2;
const cyl = (r, l, p = [0, 0, 0], ax = X) => ["cyl", [r, l], p, ax];
const box = (a, b, c, p = [0, 0, 0]) => ["box", [a, b, c], p, Z];
const axle = (l, p = [0, 0, 0]) => ["axle", [l], p, X];        // hull of the cross profile: 4.8 mm over the ribs, 1.8 mm wide
export const PARTS = {
  "pin 2L":       [214, 0.17, 0x2b2b2e, [cyl(2.4, 16), cyl(2.85, 1.8)]],   // 2780 3673
  "pin 3/4":      [5, 0.13, 0x8a8d8f, [cyl(2.4, 12), cyl(2.85, 1.8, [2, 0, 0])], 3985],   // 32002
  "pin 3L":       [83, 0.27, 0x1f5fbf, [cyl(2.4, 24), cyl(2.85, 1.8, [-4, 0, 0])]],   // 6558 32556
  "pin 3L stop":  [9, 0.35, 0xc4281b, [cyl(2.4, 16, [-4, 0, 0]), cyl(2.85, 1.8, [-4, 0, 0]), cyl(3.7, 8, [8, 0, 0])], 11307],   // 32054
  "pin + hole":   [7, 0.33, 0x3b3d3f, [cyl(2.4, 8, [-6, 0, 0]), cyl(2.85, 1.8, [-2.9, 0, 0]), cyl(3.7, 8, [2, 0, 0], Y)], 3997],   // 15100
  "axle pin":     [70, 0.18, 0x2f7fd0, [cyl(2.4, 8, [-4, 0, 0]), cyl(2.85, 1.8), axle(8, [4, 0, 0])]],   // 43093 3749
  "axle pin 3L":  [4, 0.28, 0x2f7fd0, [cyl(2.4, 16, [-4, 0, 0]), cyl(2.85, 1.8, [4, 0, 0]), axle(8, [8, 0, 0])], 9034],   // 11214 18651
  "axle 2L":      [6, 0.23, 0xc4281b, [axle(16)], 24817],   // 32062
  "axle 3L":      [8, 0.35, 0x9ba19d, [axle(24)], 14847],   // 4519
  "bush":         [25, 0.2, 0xa3a2a4, [cyl(3.7, 2.2, [-2.9, 0, 0]), cyl(3.0, 8), cyl(3.7, 2.2, [2.9, 0, 0])], 15070],   // 3713 49283
  "half bush":    [13, 0.1, 0xf2cd37, [cyl(3.7, 4)], 16767],   // 4265c
  "connector 2L": [2, 0.45, 0x6c6e68, [cyl(3.7, 16)], 16696],   // 6538c
  "angle #1":     [8, 0.4, 0x6c6e68, [cyl(3.7, 8, [-4, 0, 0], Y), cyl(3.7, 9, [3.5, 0, 0])], 6887],   // 32013
  "angle 3L":     [4, 0.6, 0x3b3d3f, [cyl(3.7, 16, [-4, 0, 0]), cyl(3.7, 8, [4, 0, 0], Y), cyl(3.7, 6, [7, 0, 0])], 7256],   // 32016 32034
  "cross 3L":     [24, 0.75, 0x9ba19d, [cyl(3.7, 7.8, [-8, 0, 0], Y), cyl(3.7, 7.8, [0, 0, 0], Z), cyl(3.7, 7.8, [8, 0, 0], Y), box(16, 5, 5)], 8790],   // 32184 42003
  "thin beam 2":  [2, 0.16, 0x237841, [box(8, 7.4, 3.9), cyl(3.7, 3.9, [-4, 0, 0], Z), cyl(3.7, 3.9, [4, 0, 0], Z)], 6195],   // 41677
  "thin beam 3":  [2, 0.24, 0x237841, [box(16, 7.4, 3.9), cyl(3.7, 3.9, [-8, 0, 0], Z), cyl(3.7, 3.9, [8, 0, 0], Z)], 5674],   // 6632
  "gear 12":      [5, 0.4, 0xd9bb7b, [cyl(6.6, 4.5, [0, 0, 0], Z), cyl(4, 7.6, [0, 0, 0], Z)], 4545, 3],   // 32270 6589
  "gear 16":      [1, 0.7, 0x6c6e68, [cyl(8.6, 4.2, [0, 0, 0], Z), cyl(4, 7.8, [0, 0, 0], Z)], 1811, 3],   // 94925
  "beam 3":       [1, 0.48, 0x237841, [box(16, 7.4, 7.8), cyl(3.9, 7.4, [-8, 0, 0], Y), cyl(3.9, 7.4, [8, 0, 0], Y)], 6494],   // 32523
  "half pin":     [0, 0.08, 0x6c6e68, [cyl(2.4, 4, [2, 0, 0]), cyl(3.1, 4, [-2, 0, 0])], 24398],   // 4274 89678
  "gear 8":       [0, 0.25, 0x6c6e68, [cyl(4.6, 8, [0, 0, 0], Z)], 2466, 3],   // 10928
  "beam 2":       [0, 0.32, 0xc4281b, [box(8, 7.4, 7.8), cyl(3.9, 7.4, [-4, 0, 0], Y), cyl(3.9, 7.4, [4, 0, 0], Y)], 6953],   // 43857 60483
  "spacer":       [0, 0.20, 0xd9bb7b, [cyl(3.9, 7.8)], 5934],   // 18654
  "cross block":  [0, 0.45, 0x3b3d3f, [cyl(3.7, 8, [-4, 0, 0], Z), cyl(3.7, 8, [4, 0, 0], Y), box(8, 5, 5)], 9072],   // 6536
  "axle + conn.": [0, 0.40, 0x6c6e68, [axle(8, [-4, 0, 0]), cyl(3.7, 8, [4, 0, 0], Y)], 4604],   // 42135
  "pin hub":      [0, 0.35, 0x9ba19d, [cyl(3.7, 8, [-4, 0, 0], Y), axle(8, [4, 0, 0])], 2248],   // 22961
  "elbow 90":     [0, 0.60, 0x6c6e68, [cyl(3.7, 8, [0, 0, 0], Z), cyl(3.7, 8, [7, 0, 0]), cyl(3.7, 8, [0, 7, 0], Y)], 5161],   // 32014 32015 32192
  "cross 2 pins": [0, 0.60, 0x3b3d3f, [cyl(3.7, 7.8, [-4, 0, 0], Y), cyl(3.7, 15.8, [4, 0, 0], Z), box(8, 5, 5)], 1847],   // 32291
};
export function rngOf(seed) { let a = (seed * 7919 + 12345) >>> 0; return () => { a = (a + 0x6D2B79F5) >>> 0; let t = a; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
const cat = p => (p[4] || 0) * (p[5] || 1);      // p[5]: extra weight, 3 for gears because the user wants more of them
export function shares(extra) {        // share of each part: the log, blended with "extra" (0..1) of the catalogue numbers
  const a = Object.values(PARTS), l = a.reduce((s, p) => s + p[0], 0), c = a.reduce((s, p) => s + cat(p), 0); return a.map(p => (1 - extra) * p[0] / l + extra * cat(p) / c);
}
export function mix(grams, rnd, extra = .35) {      // random parts with the shares above until the mass is reached
  const names = Object.keys(PARTS), w = shares(extra), out = []; let m = 0;
  while (m < grams) { let u = rnd(), i = 0; while ((u -= w[i]) > 0 && i < w.length - 1) i++; out.push(names[i]); m += PARTS[names[i]][1]; }
  return out;
}
export const axleHull = l => { const p = []; for (const x of [-l / 2, l / 2]) for (const a of [1, -1]) for (const b of [1, -1]) p.push(x, a * 2.4, b * .9, x, a * .9, b * 2.4); return p; };
