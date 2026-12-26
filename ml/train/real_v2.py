"""Test crops from photos of camera module v2 whose parts are known, for train.py --real.

    ml/.venv/Scripts/python ml/train/real_v2.py        # ml/data/real_v2: photos/, labels.csv (photo,part), empty.jpg

The part is found as on the Pi: what differs from the photo of the empty flap. A sheet to check goes to _crops.jpg.
"""
import csv, json, sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / "code"))
import recognize_local as R

R.PX_PER_MM = json.load(open(ROOT / "scene" / "camera_v2.json"))["px_per_mm"]
R.FLAP = (355, 200, 910, 860)            # floor of the flap in the picture of module v2
D = ROOT / "data" / "real_v2"
empty = Image.open(D / "empty.jpg").convert("RGB")
index, tiles = [], []
(D / "crops").mkdir(exist_ok=True)
for r in csv.DictReader(open(D / "labels.csv")):
    img = Image.open(D / "photos" / r["photo"]).convert("RGB")
    found = R.find_part(img, empty)
    if found is None:
        print("no part found:", r); continue
    half = R.CROP_MM * R.PX_PER_MM / 2
    cx, cy = found[:2]
    crop = img.crop([round(v) for v in (cx - half, cy - half, cx + half, cy + half)]).resize((R.SIZE, R.SIZE), Image.LANCZOS)
    name = f"crops/{Path(r['photo']).stem}.png"
    crop.save(D / name)
    index.append({"file": name, "label": r["part"], "center": [cx, cy]})
    t = crop.resize((192, 192)); ImageDraw.Draw(t).text((4, 4), r["part"], fill=(255, 0, 0)); tiles.append(t)
json.dump(index, open(D / "index.json", "w"), indent=0)
s = Image.new("RGB", (7 * 192, 192 * ((len(tiles) + 6) // 7)))
for i, t in enumerate(tiles):
    s.paste(t, ((i % 7) * 192, (i // 7) * 192))
s.save(D / "_crops.jpg")
print(len(index), "crops")
