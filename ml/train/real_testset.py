"""Cut the real Pi photos into test crops: the same 32 x 32 mm square around the part as for the renders.

    ml/.venv/Scripts/python ml/train/real_testset.py --parts 2780,3673,... --out ml/data/real_v1

Labels come from parts.csv, i.e. from Brickognize, and are NOT checked. Rows with several parts are left out.
The part is found as the largest blob that differs from the empty flap (median of many photos). The crop is
32 mm at the scale of camera module v1 (15 px/mm in the middle, ml/scene/camera_guess.json); crops are written
at 384 x 384. A sheet of all crops per part goes to <out>/_sheet_<part>.jpg for a quick look.
"""
import argparse, csv, json
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

ROOT = Path(__file__).resolve().parents[1]
PI = ROOT / "data" / "pi"
FLAP = (400, 60, 930, 740)                  # flap area in the 1296 x 972 picture (recognize.py)
CROP_MM, SIZE = 32, 384
BRICKLINK = {"4265c": "32123a", "6538c": "59443", "4073": "6141", "44302": "44302a", "32062": "3704"}

ap = argparse.ArgumentParser()
ap.add_argument("--parts", required=True)
ap.add_argument("--out", required=True)
ap.add_argument("--px_per_mm", type=float, default=json.load(open(ROOT / "scene" / "camera_guess.json"))["v1_scale_center_px_per_mm"])
a = ap.parse_args()
want = set(a.parts.split(","))
out = Path(a.out); out.mkdir(parents=True, exist_ok=True)

every = list(csv.DictReader(open(PI / "parts.csv", encoding="utf-8")))
rows = [r for r in every if r["why"] != "several parts at once"]
for r in rows:
    r["id"] = BRICKLINK.get(r["id"], r["id"])
rows = [r for r in rows if r["id"] in want and (PI / "photos" / r["photo"]).exists()]


def load(name):
    try:
        return np.asarray(Image.open(PI / "photos" / name).convert("RGB"), np.int16)
    except Exception:
        return None


def median_of(names):
    stack = [x for x in (load(n) for n in names) if x is not None]
    return np.median(np.stack(stack), 0) if len(stack) >= 5 else None


# empty flap: the light changes a lot between runs, so the median of the photos of the same run (the part lies
# somewhere else in each); all photos for runs that are too short
by_run = {}
for r in every:
    by_run.setdefault(r["run"], []).append(r["photo"])
bg_all = median_of(sorted(p.name for p in (PI / "photos").glob("*.jpg"))[::4][:250])
bg_run = {}

half = int(round(CROP_MM * a.px_per_mm / 2))
index, missed = [], 0
for r in rows:
    im = load(r["photo"])
    if im is None:
        missed += 1; continue
    if r["run"] not in bg_run:
        names = by_run[r["run"]]
        bg_run[r["run"]] = median_of(names[:: max(1, len(names) // 60)])
    bg = bg_run[r["run"]] if bg_run[r["run"]] is not None else bg_all
    diff = np.abs(im - bg).max(2)
    mask = np.zeros(diff.shape, bool)
    l, t, rr, b = FLAP
    mask[t:b, l:rr] = diff[t:b, l:rr] > 45
    mask = ndimage.binary_opening(mask, iterations=2)
    lab, n = ndimage.label(mask)
    if n == 0:
        missed += 1; continue
    sizes = ndimage.sum(mask, lab, range(1, n + 1))
    k = int(np.argmax(sizes)) + 1
    if sizes[k - 1] < 400:
        missed += 1; continue
    ys, xs = np.nonzero(lab == k)
    cx, cy = (xs.min() + xs.max()) / 2, (ys.min() + ys.max()) / 2
    x0, y0 = int(round(cx)) - half, int(round(cy)) - half
    crop = Image.fromarray(im.astype(np.uint8)).crop((x0, y0, x0 + 2 * half, y0 + 2 * half)).resize((SIZE, SIZE), Image.LANCZOS)
    d = out / r["id"]; d.mkdir(exist_ok=True)
    name = r["photo"].replace(".jpg", ".png")
    crop.save(d / name)
    index.append({"file": f"{r['id']}/{name}", "label": r["id"], "brickognize_score": float(r["score"] or 0), "center": [cx, cy]})

json.dump(index, open(out / "index.json", "w"), indent=0)
counts = {}
for e in index:
    counts[e["label"]] = counts.get(e["label"], 0) + 1
print(len(index), "crops,", missed, "photos without a part found;", counts)
for p in counts:                            # contact sheet per part
    fs = [e["file"] for e in index if e["label"] == p][:48]
    s = Image.new("RGB", (8 * 128, 128 * ((len(fs) + 7) // 8)))
    for i, f in enumerate(fs):
        s.paste(Image.open(out / f).resize((128, 128)), ((i % 8) * 128, (i // 8) * 128))
    s.save(out / f"_sheet_{p}.jpg", quality=85)
