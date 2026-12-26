"""Render one clean picture per part for the web page of the sorter (boxes and part list).

    blender -b --factory-startup -P ml/render/previews.py                  # all parts of classes.csv
    blender -b --factory-startup -P ml/render/previews.py -- 2780 3673     # just these
    options after --:  --out folder  --size 400  --samples 128

Writes code/parts/<id>.webp, square, only the part on plain white with a soft shadow. main.py serves them as /part/<id>.
Nothing here looks like the machine on purpose: these pictures are for people, not for the training (that is scene.py).
Needs ml/data/meshes from ldraw_mesh.py.
"""
import argparse, csv, json, math, os, sys, tempfile
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

ROOT = Path(__file__).resolve().parents[1]
MESHES = ROOT / "data" / "meshes"

# Parts that are no class of our model but known to Brickognize (box choice on the page): picture name -> LDraw file
EXTRA = {"32062": "32062", "4265c": "4265c", "6538c": "59443", "3024": "3024", "4073": "4073", "44302": "44302",
         "98138": "98138"}

ap = argparse.ArgumentParser()
ap.add_argument("ids", nargs="*")
ap.add_argument("--out", default=str(ROOT.parent / "code" / "parts"))
ap.add_argument("--size", type=int, default=400)
ap.add_argument("--samples", type=int, default=128)
args = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])

# LDraw colours of the few parts with fixed second colours; 16 = the part's own colour
FIXED = {0: "2b2f33", 7: "8a928d", 8: "545955", 15: "f4f4f4", 71: "a0a5a9", 72: "6c6e68", 494: "c9a34a", 383: "c0c0c0"}
BLACK = "2b2f33"        # real black (05131d) hides every edge on a small picture
WHITE = "c6caca"        # real white (f4f4f4) disappears on the white background
YAW, PITCH = math.radians(-32), math.radians(33)      # camera from the front left, above


def srgb(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "CYCLES"
prefs = bpy.context.preferences.addons["cycles"].preferences
prefs.compute_device_type = "OPTIX"
prefs.refresh_devices()
for d in prefs.devices:
    d.use = d.type == "OPTIX"
sc.cycles.device = "GPU"
sc.cycles.samples = args.samples
sc.cycles.use_denoising = True
sc.render.film_transparent = True
sc.render.resolution_x = sc.render.resolution_y = args.size
sc.render.image_settings.file_format = "PNG"
sc.render.image_settings.color_mode = "RGBA"
sc.view_settings.view_transform = "Standard"

world = bpy.data.worlds.new("studio"); sc.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (1, 1, 1, 1)
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.45

cd = bpy.data.cameras.new("cam")
cd.type = "ORTHO"
cam = bpy.data.objects.new("cam", cd)
sc.collection.objects.link(cam)
sc.camera = cam
VIEW = Vector((math.sin(YAW) * math.cos(PITCH), -math.cos(YAW) * math.cos(PITCH), math.sin(PITCH)))
cam.location = VIEW * 200
cam.rotation_euler = VIEW.to_track_quat("Z", "Y").to_euler()
cd.clip_end = 1000

for pos, size, power in (((-45, -35, 70), 45, 42000), ((60, -50, 35), 50, 16000), ((20, 70, 55), 40, 30000)):
    ld = bpy.data.lights.new("softbox", "AREA")
    ld.size, ld.energy = size, power
    o = bpy.data.objects.new("softbox", ld)
    sc.collection.objects.link(o)
    o.location = pos
    o.rotation_euler = Vector(pos).to_track_quat("Z", "Y").to_euler()

bpy.ops.mesh.primitive_plane_add(size=600)
floor = bpy.context.object
floor.is_shadow_catcher = True

palette = json.load(open(ROOT / "parts" / "colors.json", encoding="utf-8"))


def material(rgb):
    m = bpy.data.materials.new("ABS")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*srgb(rgb), 1)
    b.inputs["Roughness"].default_value = 0.28
    bevel = nt.nodes.new("ShaderNodeBevel")         # rounds the edges in the shading, so they catch light
    bevel.samples = 8
    bevel.inputs["Radius"].default_value = 0.18
    nt.links.new(bevel.outputs["Normal"], b.inputs["Normal"])
    return m


def main_colour(ld):
    """The most common solid colour of the part."""
    solid = [c for c in palette.get(ld, []) if not c["trans"]]
    rgb = max(solid, key=lambda c: c["share"])["rgb"] if solid else "A0A5A9"
    parts = [int(rgb[i:i + 2], 16) for i in (0, 2, 4)]
    return BLACK if max(parts) < 0x30 else WHITE if min(parts) > 0xe0 else rgb


TEMP = Path(tempfile.gettempdir()) / f"lego_preview_{os.getpid()}.png"


def picture():
    """Render and return the pixels as (size, size, 4), straight alpha, as shown on a screen."""
    sc.render.filepath = str(TEMP)
    bpy.ops.render.render(write_still=True)
    img = bpy.data.images.load(str(TEMP), check_existing=False)
    a = np.array(img.pixels[:], np.float32).reshape(args.size, args.size, 4)
    bpy.data.images.remove(img)
    TEMP.unlink()
    return a


def on_white(file):
    """Part and shadow in two pictures, so the shadow can fade to pure white before the edge of the picture."""
    floor.hide_render = False
    both = picture()[..., 3]
    floor.hide_render = True
    a = picture()
    part = a[..., 3]
    shadow = np.clip((both - part) / np.maximum(1 - part, 1e-3), 0, 1)
    edge = np.minimum(np.arange(args.size), np.arange(args.size)[::-1]) / (args.size * 0.16)
    fade = np.clip(np.minimum.outer(edge, edge), 0, 1)
    shadow = np.clip((shadow - 0.08) * 0.8, 0, 1) * fade * fade * (3 - 2 * fade)
    a[..., :3] = a[..., :3] * part[..., None] + ((1 - part) * (1 - shadow))[..., None]
    a[..., 3] = 1
    img = bpy.data.images.new("preview", args.size, args.size)
    img.pixels.foreach_set(a.ravel())
    img.file_format = "WEBP"
    img.save(filepath=str(file), quality=88)
    bpy.data.images.remove(img)

def render(part, ld):
    z = np.load(MESHES / f"{ld}.npz")
    V, F, C = z["V"].astype(float), z["F"], z["C"]
    size = np.ptp(V, 0)
    if size[2] > 1.25 * max(size[0], size[1]):      # standing: lay it down
        V = V @ np.array([[0, 0, -1], [0, 1, 0], [1, 0, 0]], float)
        size = np.ptp(V, 0)
    if size[1] > 1.05 * size[0]:                    # the long side across the picture
        V = V @ np.array([[0, 1, 0], [-1, 0, 0], [0, 0, 1]], float)
    V -= (V.min(0) + V.max(0)) / 2
    V[:, 2] -= V[:, 2].min()

    me = bpy.data.meshes.new(ld)
    me.from_pydata(V.tolist(), [], F.tolist())
    codes = sorted(set(C.tolist()))
    mats = [material(FIXED.get(c, "a0a5a9") if c != 16 else main_colour(ld)) for c in codes]
    for m in mats:
        me.materials.append(m)
    me.polygons.foreach_set("material_index", [codes.index(c) for c in C.tolist()])
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.set_sharp_from_angle(angle=math.radians(35))
    o = bpy.data.objects.new(ld, me)
    sc.collection.objects.link(o)

    # fill the picture, with a little room for the shadow
    r = np.array(cam.rotation_euler.to_matrix())
    p = V @ r[:, :2]
    lo, hi = p.min(0), p.max(0)
    cd.ortho_scale = float(max(hi - lo)) * 1.2
    mid = r[:, :2] @ ((lo + hi) / 2)
    cam.location = VIEW * 200 + Vector(mid)

    on_white(Path(args.out).resolve() / f"{part}.webp")
    bpy.data.objects.remove(o)
    bpy.data.meshes.remove(me)
    for m in mats:
        bpy.data.materials.remove(m)
    if codes != [16]:
        print("COLOURS", part, codes)


Path(args.out).mkdir(parents=True, exist_ok=True)
rows = [(r["id"], r["ldraw"]) for r in csv.DictReader(open(ROOT / "parts" / "classes.csv", encoding="utf-8"))]
for part, ld in rows + list(EXTRA.items()):
    if not args.ids or part in args.ids:
        render(part, ld)
print("PREVIEWS DONE")
