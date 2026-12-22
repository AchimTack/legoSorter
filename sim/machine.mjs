// Closed-loop physics model of the machine: feeder -> chute -> upper spreader -> lower spreader -> flap. Runs in node and in the browser (Rapier).
// The static shapes are the CAD meshes, the control follows code/auto.py and separator.py.
// Units mm, g, s. Frame: the lower separator, z 0 = its underside; parts leave the feeder towards 165 degrees.
import RAPIER from "./lib/rapier.mjs";
import { PARTS, axleHull, mix, rngOf } from "./parts.mjs";
import { CURRENT, cone, pieces } from "./disc.mjs";
import { C as C0, centre, E, N, TILTQ, U, Y, Zof, cross, dot, mesh, qmul, statics } from "./machine-geometry.mjs";
const { PI, cos, sin, hypot, atan2, abs, max, min, round } = Math, DEG = PI / 180, RPM = 2 * PI / 60;
const Q = q => ({ x: q[0], y: q[1], z: q[2], w: q[3] }), P = p => ({ x: p[0], y: p[1], z: p[2] });
export { C0 as C, N, U, Zof };

export const CONTROL = { upper: 1.2, lower: 7, dropEvery: 36, catchAfter: 6, catchRpm: 1.8, backOff: 10, shakeAfter: 90, shakeLatest: 180, shakeBack: 45, shakeRpm: 3,
  stall: 30, unjam: 30, unjamRpm: 5, unjamPause: 2,
  see: .25,           // s from the first touch of the flap until the motors stand (picture + evaluation)
  standstill: 3.4 };  // s mean standstill per landing, measured on the machine 2026-12-20/21
export const PHYS = { mu: .1, e: .5, dt: .002, coarse: .004, iterations: 4, freq: 60, torque: 34 };   // friction (calibrated on the real run of 2026-12-21 21:00, new spreaders + v1 feeder; low because the motors shake the prints), restitution, step while parts fall / while only the pile moves, solver iterations, contact stiffness (Hz), motor limit (mNm)

export class Machine {
  static async init() { await RAPIER.init(); }
  constructor({ meshes, disc = {}, grams = 200, seed = 0, control = {}, phys = {}, kinds = null, extra = .35, record = 0 }) {
    this.disc = { ...CURRENT, ...disc }; this.c = { ...CONTROL, ...control }; this.p = { ...PHYS, ...phys }; this.seed = seed; this.rnd = rngOf(seed); const C = this.C = centre(this.disc);
    this.kinds = kinds || mix(grams, this.rnd, extra); this.n = this.kinds.length; this.record = record; this.frames = []; this.nextFrame = 0;
    const w = this.w = new RAPIER.World({ x: 0, y: 0, z: -9810 }), I = w.integrationParameters, p = this.p;
    I.lengthUnit = p.unit || 10; I.dt = p.dt; I.numSolverIterations = p.iterations; I.contact_natural_frequency = p.freq; if (p.pgs) I.numInternalPgsIterations = p.pgs;
    const F = RAPIER.TriMeshFlags, PRINT = 0x00010002, PART = 0x00020003;       // groups: printed parts touch only LEGO, LEGO touches both
    const mat = (d, g) => d.setFriction(g == PART && p.muPart != null ? p.muPart : p.mu).setRestitution(p.e).setCollisionGroups(g);
    for (const [, v, i] of statics(meshes)) w.createCollider(mat(RAPIER.ColliderDesc.trimesh(v, i, p.flags ?? (F.FIX_INTERNAL_EDGES | F.ORIENTED)), PRINT));
    const motor = RAPIER.ColliderDesc.cylinder(9.5, 14), mq = qmul(TILTQ, [Math.SQRT1_2, 0, 0, Math.SQRT1_2]);
    w.createCollider(mat(motor, PRINT).setTranslation(...[0, 1, 2].map(k => C[k] - 8 * U[k] - 13.5 * N[k])).setRotation(Q(mq)));
    this.rotor = [["feeder", C, TILTQ, pieces(this.disc)], ["upper", [0, 0, Zof.upper], [0, 0, 0, 1], cone()], ["lower", [0, 0, 0], [0, 0, 0, 1], cone()]].map(([name, pos, q0, hulls]) => {
      const b = w.createRigidBody(RAPIER.RigidBodyDesc.kinematicPositionBased().setTranslation(...pos).setRotation(Q(q0)));
      const cs = p.meshCone && name != "feeder" ? [w.createCollider(mat((({ v, i }) => RAPIER.ColliderDesc.trimesh(v, i, F.FIX_INTERNAL_EDGES | F.ORIENTED))(mesh(meshes.separator.Cone)), PRINT), b)] : hulls.map(h => w.createCollider(mat(RAPIER.ColliderDesc.convexHull(new Float32Array(h.flat())), PRINT), b));
      return { name, b, cs, q0, pos, axis: name == "feeder" ? N : [0, 0, 1], a: 0, om: 0, torque: 0, tq: [], slip: 0 };
    });
    this.body = this.kinds.map((k, i) => {
      const [, mass, , shapes] = PARTS[k], b = w.createRigidBody(RAPIER.RigidBodyDesc.dynamic().setTranslation(1000 + 60 * (i % 30), 60 * (i / 30 | 0), 0).setCanSleep(false).setCcdEnabled(!!p.ccd));
      const vol = s => s[0] == "cyl" ? PI * s[1][0] ** 2 * s[1][1] : s[0] == "axle" ? 17 * s[1][0] : s[1][0] * s[1][1] * s[1][2], tot = shapes.reduce((q, s) => q + vol(s), 0);
      for (const s of shapes) { const [t, z, pos, ax] = s;
        const d = t == "cyl" ? RAPIER.ColliderDesc.cylinder(z[1] / 2, z[0]) : t == "axle" ? RAPIER.ColliderDesc.convexHull(new Float32Array(axleHull(z[0]))) : RAPIER.ColliderDesc.cuboid(z[0] / 2, z[1] / 2, z[2] / 2);
        if (t == "cyl" && ax != 1) d.setRotation(ax == 0 ? { x: 0, y: 0, z: -Math.SQRT1_2, w: Math.SQRT1_2 } : { x: Math.SQRT1_2, y: 0, z: 0, w: Math.SQRT1_2 });
        w.createCollider(mat(d, PART).setTranslation(...pos).setMass(mass * vol(s) / tot), b); }
      b.setEnabled(false); return b;
    });
    // 0 stored, 1 hopper, 2 fell through the window, 3 on the upper cone, 4 left it, 5 on the lower cone, 6 left it, 7 at the flap, 8 done, 9 lost
    this.stage = new Uint8Array(this.n); this.when = this.kinds.map(() => Array(10).fill(null)); this.lost = []; this.landings = []; this.jams = []; this.drops = [];
    this.t = 0; this.t0 = 0; this.virtual = 0; this.mode = "fill"; this.vmax = 0; this.torqueTick = 0; this.x = new Float64Array(3 * this.n); this.goal = null;
    this.tick = .008; this.falling = true; this.reset();
  }
  reset() { Object.assign(this, { last: 0, unj: -99, ahead: 0, shake: 0, got: false, turning: 0, sub: null }); }
  put(i, p, v = 0) { const b = this.body[i], r = this.rnd, q = [r() - .5, r() - .5, r() - .5, r() - .5], l = hypot(...q); b.setEnabled(true); b.setTranslation(P(p), true); b.setRotation(Q(q.map(a => a / l)), true); b.setLinvel({ x: 0, y: 0, z: v }, true); b.setAngvel({ x: 0, y: 0, z: 0 }, true); }
  store(i, s) { this.body[i].setEnabled(false); this.mark(i, s); }
  mark(i, s) { this.stage[i] = s; this.when[i][s] = this.t; }
  *filling() {      // pour the parts into the hopper, 80 per second
    const spots = this.disc.spots || [[-38, -24], [-38, 24], [6, -24], [6, 24]]; let k = 0;
    while (k < this.n) { for (const [a, b] of spots) if (k < this.n) { this.put(k, [0, 1, 2].map(j => a * E[j] + b * Y[j] + (j == 2 ? Zof.feeder + 150 : 0)), -900); this.stage[k++] = 1; } for (let j = 0; j < 6; j++) { this.advance(); yield; } }
    for (let j = 0; j < 130; j++) { this.advance(); yield; }
    const z = []; for (let i = 0; i < this.n; i++) if (this.stage[i] == 1) z.push(this.x[3 * i + 2] - Zof.feeder); z.sort((a, b) => a - b);
    this.level = z[z.length * .98 | 0]; this.t0 = this.last = this.t; this.mode = "run";
  }
  fill() { for (const _ of this.filling()); }
  spin(f, u, l) { const r = this.rotor; r[0].om = -f * RPM; r[1].om = u * RPM; r[2].om = l * RPM; }
  advance() {       // one tick of 8 ms
    const lim = this.p.torque, dt = this.dt = this.falling ? this.p.dt : max(this.p.dt, this.p.coarse), n = round(this.tick / dt); this.w.integrationParameters.dt = dt;
    for (let k = 0; k < n; k++) {
      for (const r of this.rotor) { if (r.torque > lim) { r.slip += abs(r.om) * dt; continue; } r.a += r.om * dt; r.b.setNextKinematicRotation(Q(qmul(r.q0, [0, 0, sin(r.a / 2), cos(r.a / 2)]))); }
      this.w.step();
    }
    this.t += this.tick; if (++this.torqueTick % 4 == 0) this.measure(); this.watch();
  }
  measure() {       // load on the motors: contact forces, friction taken at its limit against the sliding direction
    for (const r of this.rotor) { let T = 0; if (r.om) for (const c of r.cs) this.w.contactPairsWith(c, o => this.w.contactPair(c, o, (m, flip) => {
        const nn = m.normal(), s = flip ? 1 : -1, n = [nn.x * s, nn.y * s, nn.z * s];      // force on the rotor points out of the LEGO part
        for (let i = 0; i < m.numSolverContacts(); i++) { const f = m.contactImpulse(i) / this.dt; if (!(f > 0)) continue; const q = m.solverContactPoint(i); if (!q) continue;
          const a = [q.x - r.pos[0], q.y - r.pos[1], q.z - r.pos[2]], vd = cross(r.axis, a).map(v => v * Math.sign(r.om)), vn = dot(vd, n), t = vd.map((v, k) => v - vn * n[k]);
          T += -dot(cross(a, n), r.axis) * Math.sign(r.om) * f + this.p.mu * f * hypot(...t); } }));
      r.torque = r.torque > this.p.torque ? r.torque * .5 : max(0, T) * 1e-6; if (r.om && this.mode != "fill") r.tq.push(r.torque); }
  }
  watch() {
    const { t, stage: s, x, C } = this, low = this.p.exitZ ?? -48; this.falling = this.mode == "fill";
    for (let i = 0; i < this.n; i++) { if (!s[i] || s[i] > 7) continue;
      const q = this.body[i].translation(); if (s[i] > 1 && !this.falling && hypot(q.x - x[3 * i], q.y - x[3 * i + 1], q.z - x[3 * i + 2]) > .15 * this.tick * 1000) this.falling = true;
      const a = x[3 * i] = q.x, b = x[3 * i + 1] = q.y, c = x[3 * i + 2] = q.z, r = hypot(a, b), az = atan2(b, a) / DEG, out = r > 89 && az > 66 && az < 146, h = 40.62 - (max(r, 15) - 15) * .364 + 9;
      if (s[i] == 1) { const d = [a - C[0], b - C[1], c - C[2]]; if (dot(d, N) < -6 && dot(d, U) > 20) { this.mark(i, 2); this.drops.push([t - this.t0, i, this.rotor[0].a]); } }
      if (s[i] == 2 && r < 88 && c < Zof.upper + h) this.mark(i, 3);
      if (s[i] == 3 && out) this.mark(i, 4);
      if (s[i] == 4 && r < 87 && c < h) this.mark(i, 5);
      if (s[i] == 5 && out) this.mark(i, 6);
      if (s[i] >= 2 && s[i] < 7 && c < low && r < 100) this.mark(i, 7);
      if (s[i] < 7 && (((r > 95) && !(az > 60 && az < 150)) || r > 124 || c < -110)) { this.lost.push({ t: +(t - this.t0).toFixed(2), kind: this.kinds[i], stage: s[i], az: round(az), z: round(c), r: round(r), p: this.path?.[i] }); this.store(i, 9); }
    }
    if (this.record && t >= this.nextFrame) { this.nextFrame = t + this.record; this.snap(); }
  }
  snap() {          // only what moved since it was last written; everything every 4 s
    const full = this.frames.length % 160 == 0, id = [], d = [], L = this.written ||= new Float32Array(7 * this.n).fill(1e9);
    for (let i = 0; i < this.n; i++) { const s = this.stage[i], k = 7 * i; if (!s || s > 7) { if (L[k] != 1e9) { L[k] = 1e9; id.push(i | 0x8000); d.push(0, 0, 0, 0, 0, 0); } continue; }
      const q = this.body[i].rotation(), g = q.w < 0 ? -1 : 1, v = [this.x[3 * i], this.x[3 * i + 1], this.x[3 * i + 2], q.x * g, q.y * g, q.z * g, q.w * g];
      if (!full && hypot(v[0] - L[k], v[1] - L[k + 1], v[2] - L[k + 2]) < .4 && abs(v[3] * L[k + 3] + v[4] * L[k + 4] + v[5] * L[k + 5] + v[6] * L[k + 6]) > .9995) continue;
      L.set(v, k); id.push(i); d.push(round(v[0] * 50), round(v[1] * 50), round(v[2] * 50), round(v[3] * 30000), round(v[4] * 30000), round(v[5] * 30000)); }
    this.frames.push([this.t - this.t0, this.clock, ...this.rotor.map(r => r.a), this.landings.length, id, d]);
  }
  recording(result) {       // {head, data}: JSON for the viewer, data = Float32 frame table [t, clock, 3 angles, landings, count], Uint16 ids, Int16 poses
    const F = this.frames, m = F.reduce((s, f) => s + f[6].length, 0), tab = new Float32Array(7 * F.length), ids = new Uint16Array(m), pos = new Int16Array(6 * m); let k = 0;
    F.forEach((f, i) => { tab.set([...f.slice(0, 6), f[6].length], 7 * i); ids.set(f[6], k); pos.set(f[7], 6 * k); k += f[6].length; });
    return { head: { frames: F.length, poses: m, kinds: this.kinds, disc: this.disc, control: this.c, level: this.level, result }, parts: [tab, ids, pos] };
  }
  get clock() { return this.t - this.t0 + this.virtual; }
  get delivered() { return this.landings.reduce((s, a) => s + a.kinds.length, 0); }
  feederRpm(up) { return this.c.freeRpm ? this.c.freeRpm : up * 360 / this.disc.pockets.length / this.c.dropEvery; }
  shaking() { const c = this.c, f = this.shake > c.shakeBack ? -c.shakeRpm : c.shakeRpm; this.shake -= c.shakeRpm * 6 * this.tick; return f; }
  ideal() {         // test feeder without a pile: c.ideal = chance of two parts in a pocket (0 = always one), [a, b]: a = empty, b = two
    const [p0, p2] = this.c.ideal, pitch = 2 * PI / this.disc.pockets.length, k = Math.floor(-this.rotor[0].a / pitch); if (k <= (this.kPocket ?? 0)) return; this.kPocket = k;
    const u = this.rnd(), n = u < p0 ? 0 : u < p0 + p2 ? 2 : 1; for (let j = 0; j < n; j++) { const i = this.stage.indexOf(0); if (i < 0) return; const y = 2.6 + (n == 2 ? (j - .5) * 22 : 0) + (this.rnd() - .5) * 8; this.put(i, [0, 1, 2].map(q => this.C[q] + 65 * U[q] + y * Y[q] - 11 * N[q])); this.mark(i, 2); this.drops.push([this.t - this.t0, i, this.rotor[0].a]); }
  }
  control() { if (this.c.firstSpreader) return this.firstSpreader(); if (this.c.ideal) this.ideal(); return this.controlled(); }
  firstSpreader() { // test: feeder and upper spreader turn without a stop; how far is each part from its neighbours once it lies on the upper cone?
    const c = this.c, up = c.upper; let f = this.feederRpm(up); if (this.ahead >= c.shakeLatest) { this.shake = 2 * c.shakeBack; this.ahead = 0; } if (this.shake > 0) f = this.shaking(); else this.ahead += f * 6 * this.tick;
    this.spin(f, up, 0); this.advance(); this.turning += this.tick; this.settled ||= new Set(); this.gaps ||= [];
    const w = this.rotor[1].om, on = []; for (let i = 0; i < this.n; i++) { if (this.stage[i] == 3) { const v = this.body[i].linvel(), ok = hypot(v.x + w * this.x[3 * i + 1], v.y - w * this.x[3 * i]) < 10; this.ride ||= {}; this.ride[i] = ok ? (this.ride[i] || 0) + 1 : 0; on.push(i); } else if (this.stage[i] > 3 && this.stage[i] < 8) { if (!this.settled.has(i)) this.skipped = (this.skipped || 0) + 1; this.store(i, 8); } }
    for (const i of on) { if (this.settled.has(i)) continue; const v = this.body[i].linvel(), x = this.x[3 * i], y = this.x[3 * i + 1], since = this.t - this.when[i][3], slow = hypot(v.x + w * y, v.y - w * x, v.z) < 12; this.calm ||= {}; this.calm[i] = slow ? (this.calm[i] || 0) + 1 : 0;
      if (this.calm[i] < 25 && since < 4) continue; if (this.calm[i] < 25) (this.held ||= new Set()).add(i); this.settled.add(i); let g = 60, gr = 60; const A = this.body[i];
      for (const j of on) if (j != i) {      // g = to any part, gr = only to parts that ride along
        const B = this.body[j]; for (let a = 0; a < A.numColliders(); a++) for (let b = 0; b < B.numColliders(); b++) { const q = A.collider(a).contactCollider(B.collider(b), 60); if (q) { const e = max(0, q.distance); g = min(g, e); if (this.ride[j] >= 12) gr = min(gr, e); } } }
      this.gaps.push([+(this.t - this.t0).toFixed(2), this.kinds[i], +g.toFixed(1), round(hypot(x, y)), +((atan2(y, x) - this.rotor[1].a) / DEG).toFixed(1), on.length, +gr.toFixed(1)]); }
  }
  controlled() {    // one tick of the run, like auto.py and separator.py
    const c = this.c, now = this.t, seven = () => { for (const s of this.stage) if (s == 7) return true; return false; }, S = this.sub;
    if (this.c.feederOnly) { let f = this.feederRpm(c.upper); if (this.ahead >= c.shakeLatest) { this.shake = 2 * c.shakeBack; this.ahead = 0; } if (this.shake > 0) f = this.shaking(); else this.ahead += f * 6 * this.tick;
      this.spin(f, 0, 0); this.advance(); this.turning += this.tick; for (let i = 0; i < this.n; i++) if (this.stage[i] == 2) { this.pocketOf ||= []; this.pocketOf.push(this.rotor[0].a); this.store(i, 8); } return; }
    if (!S) {
      const since = now - max(this.last, this.unj);
      if (this.got && since > c.stall) { this.unj = now; this.jams.push(+(now - this.t0).toFixed(1)); this.sub = { k: "unjam", t: now }; return this.controlled(); }
      const up = this.got && since > c.catchAfter ? c.catchRpm : c.upper; let f = this.feederRpm(up);
      if (this.ahead >= c.shakeLatest) { this.shake = 2 * c.shakeBack; this.ahead = 0; }
      if (this.shake > 0) f = this.shaking(); else this.ahead += f * 6 * this.tick;
      this.spin(f, up, c.lower); this.advance(); this.turning += this.tick;
      if (seven()) this.sub = { k: "see", t: this.t };
    } else if (S.k == "see") {        // the discs still turn until the camera has seen the part
      this.advance(); this.turning += this.tick;
      if (this.t - S.t >= c.see) { if (this.ahead >= c.shakeAfter && this.shake <= 0) { this.shake = 2 * c.shakeBack; this.ahead = 0; } this.sub = { k: "look", t: this.t }; this.mode = "look"; }
    } else if (S.k == "look") {       // everything stands, the lower disc backs off, a due shake runs meanwhile
      const dt = this.t - S.t; if (this.shake <= 0 && this.c.freeRpm) this.ahead += this.c.freeRpm * 6 * this.tick; this.spin(this.shake > 0 ? this.shaking() : this.c.freeRpm || 0, 0, dt < c.backOff / (c.lower * 6) ? -c.lower : 0); this.advance();
      if (dt >= (c.freeRpm ? c.standstill : .9) && (this.shake <= 0 || dt >= c.standstill)) {       // the rest of the standstill is only counted, nothing moves
        const on = []; for (let i = 0; i < this.n; i++) if (this.stage[i] == 7) on.push(i); const t7 = min(...on.map(i => this.when[i][7]));
        this.virtual += max(0, c.standstill - (this.t - S.t));
        this.landings.push({ turned: +(this.turning - (this.turnedLast || 0)).toFixed(2), t: +(this.t - this.t0).toFixed(2), clock: +this.clock.toFixed(2), kinds: on.map(i => this.kinds[i]), apart: on.map(i => +(this.when[i][7] - t7).toFixed(2)), hist: on.map(i => this.when[i].slice(2, 8).map(v => v == null ? null : +(v - this.t0).toFixed(2))) });
        this.turnedLast = this.turning; for (const i of on) this.store(i, 8); this.last = this.t; this.got = true; this.unj = -99; this.sub = null; this.mode = "run";
      }
    } else { const dt = this.t - S.t, b = dt < c.unjam / (c.unjamRpm * 6) ? -c.unjamRpm : 0; this.spin(0, b, b); this.advance(); this.turning += this.tick; if (seven()) this.sub = { k: "see", t: this.t }; else if (dt >= c.unjamPause) this.sub = null; }
  }
  get over() { if (this.c.ideal && this.stage.includes(0)) return false; if (this.got && this.t - this.last > 90) return true; for (const s of this.stage) if (s >= 1 && s <= 7) return false; return true; }
  run(seconds, wall = 1e9) { const w0 = Date.now(), a0 = this.a0 = this.rotor[0].a, end = this.t + seconds; while (this.t < end && !this.over && Date.now() - w0 < wall * 1000) this.control(); return this.result((Date.now() - w0) / 1000, abs(this.rotor[0].a - a0) / 2 / PI); }
  result(wall, turns) {
    const L = this.landings, T = this.clock, multi = L.filter(a => a.kinds.length > 1).length, first = L.length ? L[0].clock : 0, s = this.stage, cnt = f => s.reduce((a, v) => a + f(v), 0), pc = (a, q) => a.length ? +[...a].sort((x, y) => x - y)[min(a.length - 1, a.length * q | 0)].toFixed(1) : 0;
    const rest = []; for (let i = 0; i < this.n; i++) if (s[i] >= 2 && s[i] < 7) { const [a, b, z] = this.x.slice(3 * i, 3 * i + 3); rest.push({ kind: this.kinds[i], stage: s[i], r: round(hypot(a, b)), az: round(atan2(b, a) / DEG), z: round(z), dwell: round(this.t - this.when[i][s[i]]) }); }
    return { gaps: this.gaps, skipped: this.skipped || 0, held: this.held?.size || 0, pockets: this.disc.pockets.length, disc: this.disc.name, seed: this.seed, parts: this.n, level: round(this.level), clock: round(T), sim: round(this.t - this.t0), a0: this.a0, wall: round(wall), landings: L.length, delivered: this.delivered, singles: L.length - multi, multi, multiShare: +(multi / max(L.length, 1)).toFixed(3),
      singlesPerHour: round(3600 * max(0, L.length - multi - (L.length && L[0].kinds.length == 1)) / max(T - first, 1)), first: round(first), dropped: cnt(v => v >= 2), hopper: cnt(v => v == 1), turns: +turns.toFixed(2),
      torque: this.rotor.map(r => [pc(r.tq, .5), pc(r.tq, .95), +(r.slip / DEG).toFixed(0)]), jams: this.jams, lost: this.lost, rest, L, drops: this.drops.map(([t, i, a]) => [+t.toFixed(2), this.kinds[i], +a.toFixed(3)]), turning: round(this.turning) };
  }
}
