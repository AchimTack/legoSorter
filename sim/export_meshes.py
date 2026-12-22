"""Export the CAD modules as meshes for the simulation: meshes/<module>.json, one entry per body.

    python export_meshes.py [feeder] [separator] [camera_module]
Works on copies, the .sc files are only read. Needs SolidCraft (solidcraft-cli).
"""
import base64, json, os, shutil, subprocess, sys, tempfile
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
CLI = os.environ.get("SOLIDCRAFT_CLI", r"C:\Program Files\SolidCraft\solidcraft-cli.exe")
SKIP = ("Glide_Pad", "Driver_", "Motor_", "LED", "Servo")


def read_obj(path):
    verts, parts, cur = [], {}, None
    for line in open(path, encoding="utf8"):
        if line.startswith("v "):
            verts.append([float(x) for x in line.split()[1:4]])
        elif line.startswith("o "):
            cur = parts.setdefault(line[2:].strip(), [])
        elif line.startswith("f "):
            i = [int(p.split("/")[0]) - 1 for p in line.split()[1:]]
            cur += [(i[0], i[k], i[k + 1]) for k in range(1, len(i) - 1)]
    verts = np.array(verts)
    return {n: verts[np.array(t)] for n, t in parts.items()}


def export(module, source=None, out=None):
    with tempfile.TemporaryDirectory() as tmp:
        sc, obj = os.path.join(tmp, "m.sc"), os.path.join(tmp, "m.obj")
        shutil.copy(source or os.path.join(HERE, "../cad", module, module + ".sc"), sc)
        subprocess.run([CLI, "run", "--in", sc, "--out", obj, "--chord", "0.15", "--flat-faces", "compact",
                        "--curved-faces", "chord", "--quiet"], check=True)
        parts = {n: t.astype("f4") for n, t in read_obj(obj).items() if not n.startswith(SKIP)}
    res = {}
    for n, t in parts.items():
        t = t[np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1) > 1e-4]
        v, i = np.unique(np.round(t.reshape(-1, 3), 3), axis=0, return_inverse=True)
        b = lambda a, k: base64.b64encode(a.astype(k).tobytes()).decode()
        res[n] = dict(v=b(v, "<f4"), i=b(i.reshape(-1), "<u4"))
    json.dump(res, open(out or os.path.join(HERE, "meshes", module + ".json"), "w"))
    print(module, {n: len(t) for n, t in parts.items()})


if __name__ == "__main__":
    for m in sys.argv[1:] or ("feeder", "separator", "camera_module"):
        export(m)
