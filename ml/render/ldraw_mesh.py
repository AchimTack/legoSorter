"""Turn LDraw parts into triangle meshes, in millimetres, Z up, for Blender.

    ml/.venv/Scripts/python ml/render/ldraw_mesh.py            # all parts of classes.csv and others.csv
    ml/.venv/Scripts/python ml/render/ldraw_mesh.py 2780 3673  # just these

Writes ml/data/meshes/<ldraw>.npz with V (n,3 float32 mm), F (m,3 int32) and C (m int16, LDraw colour code per
triangle; 16 = the part's own colour). Winding follows LDraw BFC where the files declare it, so normals point out.
Edge lines (type 2 and 5) are left out. 1 LDU = 0.4 mm; LDraw has -Y up, here (x, z, -y): a turn, not a mirror.
"""
import csv, sys
from functools import lru_cache
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
LD = ROOT / "data" / "ldraw" / "ldraw"
OUT = ROOT / "data" / "meshes"
SEARCH = [LD / "parts", LD / "p", LD / "parts" / "s", LD / "p" / "48"]
TO_BLENDER = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float) * 0.4

_index = {}
for d in SEARCH:
    for f in d.rglob("*.dat"):
        _index.setdefault(f.relative_to(d).as_posix().lower(), f)


def find(name):
    n = name.strip().replace("\\", "/").lower()
    return _index.get(n) or _index.get("s/" + n)


@lru_cache(maxsize=None)
def load(name):
    """(tris (k,3,3) float, colours (k) int) of one file in its own coordinates, wound counter-clockwise."""
    f = find(name)
    if f is None:
        return np.zeros((0, 3, 3)), np.zeros(0, int)
    tris, cols = [], []
    ccw, certified, invert_next = True, False, False
    for line in f.read_text(encoding="utf-8", errors="replace").splitlines():
        t = line.split()
        if not t:
            continue
        if t[0] == "0":
            w = [x.upper() for x in t[1:]]
            if w[:1] == ["BFC"]:
                if "CERTIFY" in w:
                    certified = True
                if "CW" in w:
                    ccw = False
                if "CCW" in w:
                    ccw = True
                if "INVERTNEXT" in w:
                    invert_next = True
            continue
        if t[0] == "1" and len(t) >= 15:
            c = int(t[1]); v = list(map(float, t[2:14]))
            M = np.array([[v[3], v[4], v[5]], [v[6], v[7], v[8]], [v[9], v[10], v[11]]])
            sub, sc = load(" ".join(t[14:]))
            if len(sub):
                s = sub @ M.T + v[0:3]
                if (np.linalg.det(M) < 0) != invert_next:
                    s = s[:, ::-1]
                tris.append(s)
                cols.append(np.where(sc == 16, c, sc))
            invert_next = False
        elif t[0] in ("3", "4"):
            c = int(t[1]); k = int(t[0])
            p = np.array(list(map(float, t[2:2 + 3 * k]))).reshape(k, 3)
            if not ccw:
                p = p[::-1]
            tris.append(p[None, :3])
            cols.append([c])
            if k == 4:
                tris.append(p[None, [0, 2, 3]])
                cols.append([c])
    if not tris:
        return np.zeros((0, 3, 3)), np.zeros(0, int)
    return np.concatenate(tris), np.concatenate(cols).astype(int)


def convert(ld):
    tris, cols = load(f"{ld}.dat")
    if not len(tris):
        return None
    pts = tris.reshape(-1, 3) @ TO_BLENDER.T
    key = np.round(pts, 4)
    V, inv = np.unique(key, axis=0, return_inverse=True)
    F = inv.reshape(-1, 3)
    ok = (F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])
    np.savez_compressed(OUT / f"{ld}.npz", V=V.astype(np.float32), F=F[ok].astype(np.int32),
                        C=np.clip(cols[ok], -1, 32767).astype(np.int16))
    return len(V), int(ok.sum())


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    ids = sys.argv[1:]
    if not ids:
        for name in ("classes.csv", "others.csv"):
            ids += [r["ldraw"] for r in csv.DictReader(open(ROOT / "parts" / name, encoding="utf-8"))]
    bad = []
    for i, ld in enumerate(ids):
        if convert(ld) is None:
            bad.append(ld)
    print(f"{len(ids) - len(bad)} meshes written to {OUT}, failed: {bad}")
