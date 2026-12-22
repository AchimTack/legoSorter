// Feeder discs to compare. pockets: [width, depth at the back plate, share, depth at the front]
const all = (n, w, d, f = d) => Array(n).fill([w, d, 1, f]);
const alt = (n, a, b) => Array.from({ length: n }, (_, i) => i % 2 ? b : a);
export const V = {
  v2: {},                                                  // the disc in the CAD on 2026-12-22: 12 slots 18.2 x 9.4 and 2 long ones
  "14x18": { pockets: all(14, 18.2, 9.4) },                // the long pockets are not needed for parts up to 24 mm
  "14x18 f5": { pockets: all(14, 18.2, 9.4, 5) },          // floor falls towards the back plate: holds one part, shallow in front for a second one
  "14x18 f3": { pockets: all(14, 18.2, 9.4, 3) },
  "14x18 b6 f10": { pockets: all(14, 18.2, 6, 10) },       // the other way round: floor falls towards the hopper
  "14x18 shallow": { pockets: all(14, 18.2, 7) },
  "12x25 f5": { pockets: all(12, 25, 9.4, 5) },
  "18x18 f5": { pockets: all(18, 18.2, 9.4, 5) },
  "14 mix f5": { pockets: alt(14, [18.2, 9.4, 1, 5], [25, 9.4, 1.3, 5]) },
  "14x18 f5 stir4": { pockets: all(14, 18.2, 9.4, 5), ridges: [[45, 12, 61], [135, 12, 61], [225, 12, 61], [315, 12, 61]] },
};
for (const k in V) V[k].name = k;
