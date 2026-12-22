// Feeder discs to compare. pockets: [width, depth at the back plate, share, depth at the front]
const all = (n, w, d, f = d) => Array(n).fill([w, d, 1, f]);
const alt = (n, a, b) => Array.from({ length: n }, (_, i) => i % 2 ? b : a);
const two = b => Array.from({ length: 14 }, (_, i) => i % 7 ? [18.2, 8.4, 1, 8.4] : b);
const one = a => Array.from({ length: 14 }, (_, i) => i ? a : [20, 14, 1.1, 14]);
const R4 = [45, 135, 225, 315].map(a => [a, 12, 61]);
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
  "14x18 f5 stir4": { pockets: all(14, 18.2, 9.4, 5), ridges: R4 },
  "14x18 f6 stir4": { pockets: all(14, 18.2, 9.4, 6), ridges: R4 },
  "14x18 f7 stir4": { pockets: all(14, 18.2, 9.4, 7), ridges: R4 },
  "14x18 sh stir4": { pockets: all(14, 18.2, 7), ridges: R4 },
  "14 mix f6 stir4": { pockets: alt(14, [18.2, 9.4, 1, 6], [25, 9.4, 1.3, 6]), ridges: R4 },
  "12x21 f6 stir4": { pockets: all(12, 21, 9.4, 6), ridges: R4 },
  "14x18 stir4": { pockets: all(14, 18.2, 9.4), ridges: R4 },
  "14x18 f8.4 stir4": { pockets: all(14, 18.2, 9.4, 8.4), ridges: R4 },
  "14x18 d8.4 stir4": { pockets: all(14, 18.2, 8.4), ridges: R4 },
  "14x16 stir4": { pockets: all(14, 16.6, 9.4), ridges: R4 },
  "14x16 d8.4 stir4": { pockets: all(14, 16.6, 8.4), ridges: R4 },
  "12+2 20x12": { pockets: two([20, 12, 1.1, 12]), ridges: R4 },   // two deeper pockets for the 16-tooth gear
  "12+2 20x14": { pockets: two([20, 14, 1.1, 14]), ridges: R4 },
  "12+2 20x16": { pockets: two([20, 16, 1.1, 16]), ridges: R4 },
  "13+1": { pockets: Array.from({ length: 14 }, (_, i) => i ? [18.2, 8.4, 1, 8.4] : [20, 14, 1.1, 14]), ridges: R4 },   // one deep pocket is enough for the 16-tooth gears
  // third round, part mix from the log: two ridges (less load on the motor), one deep pocket
  "A 18x8.4+1": { pockets: one([18.2, 8.4, 1, 8.4]) },
  "B 14x8.4+1": { pockets: one([14, 8.4, 1, 8.4]) },
  // chosen on 2026-12-22, now in cad/feeder
  "C 18x7.6+1": { pockets: one([18.2, 7.6, 1, 7.6]) },
  "D 18x8.4f7.2+1": { pockets: one([18.2, 8.4, 1, 7.2]) },
  "E 14 x 18x8.4": { pockets: all(14, 18.2, 8.4) },
  // unconventional ones, 2026-12-22: same housing, radius, thickness and ridges; see FORMS in disc.mjs
  porthole: { form: "porthole", pockets: all(14, 18.2, 9.4), ridges: [[90, 12, 56], [270, 12, 56]] },
  saw: { form: "saw", pockets: all(14, 18.2, 9) },
  turbine: { form: "turbine", pockets: all(12, 9, 24), ridges: [[90, 12, 50], [270, 12, 50]] },
  wave: { form: "wave", pockets: all(14, 18.2, 8.6) },
  zipper: { form: "zipper", pockets: all(14, 18.2, 7.6), ridges: [[90, 12, 52], [270, 12, 52]] },
};
for (const k in V) V[k].name = k;
