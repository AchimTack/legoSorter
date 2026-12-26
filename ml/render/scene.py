"""Blender scene of camera module v2: drop LEGO parts on the flap and render what the Pi camera sees.

    blender -b --factory-startup -P ml/render/scene.py -- --out ml/data/test/x.png --part 2780 --seed 1
    blender -b --factory-startup -P ml/render/scene.py -- --out ml/data/test/empty.png        # empty flap, full picture
    blender -b --factory-startup -P ml/render/scene.py -- --jobs jobs.json                    # many pictures, one start

A jobs file is a JSON list of {"part", "seed", "out"}. With a part, only a square of --crop pixels around it is
rendered (the rest of the 1296 x 972 picture is not needed); the .json next to each PNG says where it lies.

Units: 1 Blender unit = 1 mm, seconds; gravity therefore 9810. Model coordinates as in cad/camera_module
(z 0 = top of the sorter); "local" is turned by THETA, +x towards the hopper outlet (see camera_module_build.py).
Geometry: STL files exported from camera_module.sc into ml/data/scene/. Parts: ml/data/meshes/<ldraw>.npz from
ldraw_mesh.py. Camera and flap tilt: ml/scene/camera_v2.json, measured on a real photo.
"""
import argparse, json, math, random, sys, time
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Euler, Matrix, Vector

ROOT = Path(__file__).resolve().parents[1]
SCENE = ROOT / "data" / "scene"
MESHES = ROOT / "data" / "meshes"

THETA = math.radians(-16.0)
# Two white 3 mm LEDs: in the inner wall at y +/-15.5, leaving the wall face (x 35.5) at z 65, tilted 45 deg upwards and
# (since 2026-12-22 evening) turned 45 deg to the side walls; the tip is LED_IN back along the bore. They light the walls
# above the picture, the flap only gets scattered light. Same names and values as in camera_module_build.py
LED_Y, LED_Z, LED_IN = 15.5, 65.0, 0.5
LED_TILT, LED_YAW = math.radians(45.0), math.radians(45.0)
LED_DIRS = [(math.cos(LED_TILT) * math.cos(LED_YAW), k * math.cos(LED_TILT) * math.sin(LED_YAW), math.sin(LED_TILT))
            for k in (1, -1)]
LEDS = [(35.5 - LED_IN * d[0], k * LED_Y - LED_IN * d[1], LED_Z - LED_IN * d[2]) for k, d in zip((1, -1), LED_DIRS)]
PIVOT = (46.5, 0.0, 31.0)                # camera_module_build.py: XP, ZP
FLAP_MID = (60.0, 0.0, 23.5)             # lowest part of the dish, flap tilted as in camera_v2.json
W, H = 1296, 972

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--out")
ap.add_argument("--part", help="LDraw file name without .dat; none renders the empty flap")
ap.add_argument("--jobs", help="JSON list of {part, seed, out}")
ap.add_argument("--color", help="#rrggbb; default: drawn from parts/colors.json")
ap.add_argument("--seed", type=int, default=0)
ap.add_argument("--samples", type=int, default=64)
ap.add_argument("--crop", type=int, default=640, help="square rendered around the part, camera pixels; 0 = whole picture")
ap.add_argument("--scale", type=float, default=1.0,
                help="render at this share of the camera resolution (render time goes with the pixels); "
                     "the model sees 12 px/mm, the v2 camera gives about 17, so 0.75 loses nothing")
ap.add_argument("--frames", type=int, default=90, help="simulated frames at 60 fps before the picture")
ap.add_argument("--random_colour", type=float, default=0.2, help="share of parts in a random colour")
ap.add_argument("--nominal", action="store_true", help="middle of every random range, to compare with a photo")
args = ap.parse_args(argv)


def L(x, y, z):
    c, s = math.cos(THETA), math.sin(THETA)
    return Vector((x * c - y * s, x * s + y * c, z))


def srgb(h):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


# ---------- empty scene, units, renderer ----------
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.unit_settings.system = "METRIC"
sc.unit_settings.scale_length = 0.001
sc.unit_settings.length_unit = "MILLIMETERS"
sc.render.engine = "CYCLES"
sc.cycles.device = "GPU"
prefs = bpy.context.preferences.addons["cycles"].preferences
prefs.compute_device_type = "OPTIX"
prefs.refresh_devices()
for d in prefs.devices:
    d.use = d.type == "OPTIX"
sc.cycles.samples = args.samples
sc.cycles.use_denoising = True
sc.render.use_persistent_data = True
sc.render.resolution_x, sc.render.resolution_y = W, H
sc.render.resolution_percentage = round(100 * args.scale)
args.scale = sc.render.resolution_percentage / 100
sc.render.image_settings.file_format = "PNG"
sc.view_settings.view_transform = "Standard"
sc.render.fps = 60


def principled(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    return m, m.node_tree.nodes["Principled BSDF"]


def set_bsdf(b, rgb, rough, sss=0.0):
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Subsurface Weight"].default_value = sss
    b.inputs["Subsurface Radius"].default_value = (0.6, 0.6, 0.6)
    b.inputs["Subsurface Scale"].default_value = 1.0


# ---------- module geometry and its materials ----------
pla, pla_b = principled("PLA")
flap_mat, flap_b = principled("PLA_flap")
nt = flap_mat.node_tree                   # printed lines on the flap: lines across the picture, as in the photos
tc = nt.nodes.new("ShaderNodeTexCoord")
mp = nt.nodes.new("ShaderNodeMapping")
wv = nt.nodes.new("ShaderNodeTexWave"); wv.wave_type = "BANDS"; wv.bands_direction = "X"
wv.inputs["Distortion"].default_value = 0.5
bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Distance"].default_value = 0.05
nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
nt.links.new(mp.outputs["Vector"], wv.inputs["Vector"])
nt.links.new(wv.outputs["Fac"], bp.inputs["Height"])
nt.links.new(bp.outputs["Normal"], flap_b.inputs["Normal"])
cam_cfg = json.load(open(ROOT / "scene" / "camera_v2.json"))
black, black_b = principled("Camera")
set_bsdf(black_b, (0.02, 0.02, 0.02), 0.5)
static = {}
for name, mat in (("flap", flap_mat), ("flap_holder", pla), ("housing", pla), ("lid", pla),
                  ("camera", black)):
    bpy.ops.wm.stl_import(filepath=str(SCENE / f"{name}.stl"))
    o = bpy.context.selected_objects[0]
    o.name = name
    o.data.materials.append(mat)
    static[name] = o
static["camera"].visible_camera = False      # the pupil lies inside the lens; it only takes light away
_turn = Matrix.Rotation(THETA, 4, "Z")
_tilt = (_turn @ Matrix.Translation(PIVOT) @ Matrix.Rotation(-math.radians(cam_cfg["flap_tilt_deg"]), 4, "Y")
         @ Matrix.Translation([-v for v in PIVOT]) @ _turn.inverted())
static["flap"].data.transform(_tilt @ static["flap"].matrix_world)     # into the mesh, so the collider follows
static["flap"].matrix_world = Matrix.Identity(4)

# ---------- camera: fisheye r = f * theta ----------
PIX = cam_cfg["pixel_pitch_mm"]
cd = bpy.data.cameras.new("pi")
cd.type = "PANO"
# Blender's own equidistant type clips the corners black; the polynomial type gives the same r = f * theta without it.
# Its polynomial maps the radius on the sensor (mm) to the angle, with a negative sign.
cd.panorama_type = "FISHEYE_LENS_POLYNOMIAL"
cd.fisheye_fov = math.pi
cd.fisheye_polynomial_k0 = cd.fisheye_polynomial_k2 = cd.fisheye_polynomial_k3 = cd.fisheye_polynomial_k4 = 0.0
cd.sensor_fit = "HORIZONTAL"
cd.sensor_width, cd.sensor_height = W * PIX, H * PIX
cd.clip_start = 0.5
cam = bpy.data.objects.new("pi", cd)
sc.collection.objects.link(cam)
sc.camera = cam
# looks down; picture up = local +x, picture right = local -y (as in the photos: servo disc on the right)
CAM_LEVEL = Euler((0, 0, THETA - math.pi / 2), "XYZ").to_matrix()


def aim(pitch, roll, yaw):
    """Small angles in degrees on top of looking straight down, as fitted in camera_v2.json."""
    r = (Matrix.Rotation(math.radians(pitch), 3, "X") @ Matrix.Rotation(math.radians(roll), 3, "Y")
         @ Matrix.Rotation(math.radians(yaw), 3, "Z"))
    cam.rotation_euler = (CAM_LEVEL @ r.transposed()).to_euler("XYZ")


# ---------- light: only the two LEDs ----------
leds = []
for i, (pos, led_dir) in enumerate(zip(LEDS, LED_DIRS)):
    d = L(*led_dir)                      # L only turns, so it works for directions too
    ld = bpy.data.lights.new(f"led{i + 1}", "SPOT")
    o = bpy.data.objects.new(f"led{i + 1}", ld)
    sc.collection.objects.link(o)
    o.location = L(*pos)
    o.rotation_euler = (-d).to_track_quat("Z", "Y").to_euler()
    leds.append(ld)
world = bpy.data.worlds.new("room"); sc.world = world
world.use_nodes = True
bg = world.node_tree.nodes["Background"]

# ---------- physics ----------
bpy.ops.rigidbody.world_add()
rbw = sc.rigidbody_world
rbw.substeps_per_frame = 20
rbw.solver_iterations = 20
sc.gravity = (0, 0, -9810)
rbw.point_cache.frame_start = 1
rbw.point_cache.frame_end = args.frames
# The STLs are fine (flap 20 000, holder 76 000 triangles). Colliding with them made flat parts (2723) jitter for
# up to 30 s per drop, so the physics uses invisible coarse copies; the render keeps the fine meshes.
COLLIDER_TRIS = {"flap": 3000, "flap_holder": 4000}
for name, tris in COLLIDER_TRIS.items():
    src = static[name]
    o = src.copy(); o.data = src.data.copy(); o.name = name + "_collider"
    sc.collection.objects.link(o)
    mod = o.modifiers.new("decimate", "DECIMATE")
    mod.ratio = min(1.0, tris / max(len(o.data.polygons), 1))
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.modifier_apply(modifier=mod.name)
    o.hide_render = True
    o.visible_camera = o.visible_shadow = o.visible_diffuse = o.visible_glossy = False
    o.visible_transmission = o.visible_volume_scatter = False
    bpy.ops.rigidbody.object_add(type="PASSIVE")
    o.rigid_body.collision_shape = "MESH"
    o.rigid_body.friction = 0.5
    o.rigid_body.restitution = 0.2
    o.rigid_body.collision_margin = 0.02

palette = json.load(open(ROOT / "parts" / "colors.json", encoding="utf-8"))
palette.setdefault("32062", palette["3704"])      # the notched axle 2, a variant of class 3704 (make_jobs.py)


class Middle:
    uniform = staticmethod(lambda a, b: (a + b) / 2)


def randomize(rng):
    """Everything that is not the part: plastic of the module, camera, LEDs."""
    if args.nominal:
        rng = Middle()
    tint = rng.uniform(0.82, 0.95)
    set_bsdf(pla_b, (tint, tint, tint * rng.uniform(0.94, 1.0)), rng.uniform(0.35, 0.6), rng.uniform(0.05, 0.3))
    set_bsdf(flap_b, (tint, tint, tint * rng.uniform(0.94, 1.0)), rng.uniform(0.35, 0.6), rng.uniform(0.05, 0.3))
    mp.inputs["Rotation"].default_value = (0, 0, -THETA + math.radians(rng.uniform(-3, 3)))   # lines along local y
    wv.inputs["Scale"].default_value = 1.0 / rng.uniform(0.4, 1.4)
    bp.inputs["Strength"].default_value = rng.uniform(0.02, 0.2)
    f_px = cam_cfg["f_px"] * rng.uniform(0.98, 1.02)          # measured; a little play for refitting the camera
    px, py, pz = (v + rng.uniform(-0.6, 0.6) for v in cam_cfg["pupil_local_mm"])
    aim(*(v + rng.uniform(-0.6, 0.6) for v in cam_cfg["pitch_roll_yaw_deg"]))
    cd.fisheye_polynomial_k1 = -1.0 / (f_px * PIX)
    cam.location = L(px, py, pz)
    # Two light sources, fitted to a photo of the empty flap (2026-12-24, brightness on the flap within about 6 %):
    # - the LEDs: PATIKIL 3 mm, 3-6 V, cold white. A wide beam fits best
    # - the white walls glow a little: light that comes through the casing. No room light through gaps, that fits badly
    # flap: brightness of the flap (linear, 1 = white); glow: share of it that comes from the walls
    flap, glow = rng.uniform(0.34, 0.58), rng.uniform(0.25, 0.55)
    spot = math.radians(rng.uniform(85, 150))
    power = 7.9e4 * flap * (1 - glow) / (1 - math.cos(spot / 2))
    pla_b.inputs["Emission Color"].default_value = (rng.uniform(0.88, 1), rng.uniform(0.9, 1), rng.uniform(0.9, 1), 1)
    pla_b.inputs["Emission Strength"].default_value = 0.58 * flap * glow
    tint_led = (rng.uniform(0.8, 0.9), rng.uniform(0.88, 0.95), 1.0)   # cold white, about 6000-7500 K
    for ld in leds:
        ld.spot_size = spot
        ld.spot_blend = rng.uniform(0.3, 1.0)
        ld.shadow_soft_size = rng.uniform(0.3, 1.2)    # 3 mm LED in a 3.2 mm bore: the source is at most 1.5 mm in radius
        ld.energy = power * rng.uniform(0.85, 1.15)    # two LEDs in parallel, a little different
        ld.color = tint_led
    bg.inputs["Strength"].default_value = 0.0                  # closed housing, see above
    bg.inputs["Color"].default_value = (rng.uniform(0.8, 1), rng.uniform(0.8, 1), rng.uniform(0.8, 1), 1)
    return {"f_px": f_px, "pupil_z": pz}


def add_part(ld_name, rng, color=None):
    z = np.load(MESHES / f"{ld_name}.npz")
    V, F = z["V"], z["F"]
    V = V - (V.min(0) + V.max(0)) / 2
    me = bpy.data.meshes.new(ld_name)
    me.from_pydata(V.tolist(), [], F.tolist())
    bm = bmesh.new(); bm.from_mesh(me)          # some LDraw files are not BFC certified: point every normal outwards
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    me.update()
    for p in me.polygons:
        p.use_smooth = True
    try:
        me.set_sharp_from_angle(angle=math.radians(35))
    except Exception:
        pass
    part = bpy.data.objects.new(ld_name, me)
    sc.collection.objects.link(part)
    m, b = principled("ABS")
    part.data.materials.append(m)
    # start above the dish, turned at random
    part.location = L(FLAP_MID[0] + rng.uniform(-8, 8), rng.uniform(-6, 6), FLAP_MID[2] + rng.uniform(12, 22))
    part.rotation_euler = (rng.uniform(0, 2 * math.pi), rng.uniform(0, 2 * math.pi), rng.uniform(0, 2 * math.pi))
    bpy.context.view_layer.objects.active = part
    bpy.ops.rigidbody.object_add(type="ACTIVE")
    rb = part.rigid_body
    rb.collision_shape = "CONVEX_HULL"
    rb.mass = 0.001
    rb.friction = 0.4
    rb.restitution = 0.3
    rb.collision_margin = 0.02
    rb.linear_damping = 0.1
    rb.angular_damping = 0.2
    return part


def colour_part(part, ld_name, rng, color=None):
    """The real colour mix of this part, sometimes a random one."""
    choices = [c for c in palette.get(ld_name, []) if not c["trans"]] or [{"rgb": "A0A5A9", "share": 1, "color": "LBG"}]
    if color:
        col, cname = color, "given"
    elif rng.random() < args.random_colour:
        col, cname = "%02x%02x%02x" % tuple(rng.randrange(256) for _ in range(3)), "random"
    else:
        pick = rng.choices(choices, weights=[c["share"] for c in choices])[0]
        col, cname = pick["rgb"], pick["color"]
    b = part.data.materials[0].node_tree.nodes["Principled BSDF"]
    set_bsdf(b, srgb(col), rng.uniform(0.15, 0.4), 0.05)
    return {"color": cname, "rgb": col}


def settle(part):
    """Run the physics until the part lies still (or args.frames). Returns the frames used."""
    bpy.ops.ptcache.free_bake_all()
    last, still = None, 0
    for fr in range(1, args.frames + 1):
        sc.frame_set(fr)
        p = part.matrix_world.translation.copy()
        q = part.matrix_world.to_quaternion()
        if last is not None and (p - last[0]).length < 0.005 and q.rotation_difference(last[1]).angle < 0.002:
            still += 1
            if still >= 8 and fr >= 25:
                return fr
        else:
            still = 0
        last = (p, q)
    return args.frames


def remove(part):
    me, mats = part.data, list(part.data.materials)
    bpy.data.objects.remove(part)
    bpy.data.meshes.remove(me)
    for m in mats:
        bpy.data.materials.remove(m)


def pixel(point, f_px):
    pc = cam.matrix_world.inverted() @ point
    rho = math.hypot(pc.x, pc.y); th = math.atan2(rho, -pc.z)
    r = f_px * th
    return W / 2 + r * pc.x / max(rho, 1e-9), H / 2 - r * pc.y / max(rho, 1e-9)


TIMES = {"setup": 0.0, "physics": 0.0, "render": 0.0, "pictures": 0}


def job(part_name, seed, outs, color=None):
    """One drop; one picture per entry of outs, each with new light, camera, plastic and part colour."""
    rng = random.Random(seed)
    t0 = time.time()
    part = add_part(part_name, rng) if part_name else None
    t1 = time.time()
    frames = settle(part) if part else 0
    t2 = time.time()
    TIMES["setup"] += t1 - t0; TIMES["physics"] += t2 - t1
    if t2 - t1 > 3:
        print(f"SLOW physics {t2 - t1:.1f} s, {frames} frames: {part_name}", flush=True)
    metas = []
    for k, out in enumerate(outs):
        sc.cycles.seed = (seed * 7 + k) % 2_000_000_000
        meta = {"part": part_name, "seed": seed, "view": k, "frames": frames, "t_physics": round(t2 - t1, 2),
                **randomize(rng)}
        bpy.context.view_layer.update()            # the camera has moved: matrix_world must follow before pixel()
        sc.render.use_border = False
        if part:
            meta.update(colour_part(part, part_name, rng, color))
            mw = part.matrix_world.copy()
            meta.update(location=list(mw.translation), rotation=[list(r) for r in mw.to_3x3()],
                        resting_z=mw.translation.z)
            x, y = pixel(mw.translation, meta["f_px"])
            meta["pixel"] = [x, y]
            if args.crop:
                h = args.crop // 2
                x0 = int(min(max(round(x) - h, 0), W - args.crop)); y0 = int(min(max(round(y) - h, 0), H - args.crop))
                sc.render.use_border = True
                sc.render.use_crop_to_border = True
                sc.render.border_min_x, sc.render.border_max_x = x0 / W, (x0 + args.crop) / W
                sc.render.border_min_y, sc.render.border_max_y = 1 - (y0 + args.crop) / H, 1 - y0 / H
                meta["crop_origin"] = [x0, y0]                       # camera pixels
                meta["scale"] = args.scale                           # the PNG has crop * scale pixels
                meta["pixel_in_crop"] = [(x - x0) * args.scale, (y - y0) * args.scale]   # PNG pixels
        sc.render.filepath = str(Path(out).resolve())
        Path(out).parent.mkdir(parents=True, exist_ok=True)
        t3 = time.time()
        bpy.ops.render.render(write_still=True)
        TIMES["render"] += time.time() - t3; TIMES["pictures"] += 1
        json.dump(meta, open(Path(out).with_suffix(".json"), "w"), indent=1)
        metas.append(meta)
    if part is not None:
        remove(part)
    sc.frame_set(1)
    return metas


def done(o):
    return Path(o).exists() and Path(o).with_suffix(".json").exists()


if args.jobs:
    jobs = json.load(open(args.jobs))
    t0 = time.time(); n = 0; last = dict(TIMES, wall=t0)
    for i, j in enumerate(jobs):
        outs = j.get("outs") or [j["out"]]
        if all(done(o) for o in outs):
            continue                              # resumable
        job(j.get("part"), j["seed"], outs, j.get("color"))
        n += 1
        if n % 10 == 0:                           # times of the last 10 drops, so a slowdown shows at once
            now = time.time()
            p = max(TIMES["pictures"] - last["pictures"], 1)
            print(f"PROGRESS {i + 1}/{len(jobs)} drops, {(now - last['wall']) / p:.2f} s per picture "
                  f"(physics {(TIMES['physics'] - last['physics']) / p:.2f}, "
                  f"render {(TIMES['render'] - last['render']) / p:.2f}), "
                  f"{len(bpy.data.objects)} objects, {len(bpy.data.meshes)} meshes", flush=True)
            last = dict(TIMES, wall=now)
    print("DONE", len(jobs))
else:
    if not args.part:
        args.crop = 0
    print("RENDERED", args.out, json.dumps(job(args.part, args.seed, [args.out], args.color)))
