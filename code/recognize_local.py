"""Recognise the part on the flap with our own model on the Pi, instead of asking Brickognize.

Same answer as recognize.recognize(): (part_id, name, score, frame) or None. Not used by the sorter yet; for now a
test on photos:

    ~/mlbench/env/bin/python recognize_local.py photos/                    # every photo of a folder
    ~/mlbench/env/bin/python recognize_local.py photos/20261222_*.jpg      # some photos
    ~/mlbench/env/bin/python recognize_local.py --empty empty.jpg a.jpg    # with a photo of the empty flap

Needs onnxruntime, numpy and Pillow, and model/model.onnx with model/labels.json next to this file
(made by ml/train/export_onnx.py). If logs/parts.csv knows a photo, Brickognize's answer is shown beside ours.

How a picture becomes an answer (the same steps as in training, ml/train/train.py):
1. Find the part: what differs from the empty flap (a photo of it, the median of many photos, or a heavily
   blurred copy of the picture itself), inside the flap area.
2. Cut a square of 32 x 32 mm around its centre at the camera's scale (PX_PER_MM), scale it to 384 x 384,
   grey everything outside the round 32 mm disc.
3. Run the model; the class "other" (system bricks and rare parts) and low scores mean the rest box.
"""
import argparse, csv, glob, io, json, os, sys, time
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

HERE = Path(__file__).resolve().parent
FLAP = (400, 60, 930, 740)       # as in recognize.py: left, top, right, bottom of the flap in the 1296 x 972 picture
PX_PER_MM = float(os.environ.get("PX_PER_MM", 15.0))   # camera module v1 about 15, v2 about 17 (ml/scene/camera_guess.json)
CROP_MM, SIZE = 32, 384
MEAN = np.array([0.485, 0.456, 0.406], np.float32)
STD = np.array([0.229, 0.224, 0.225], np.float32)
MIN_SCORE = 0.6                  # below this: rest box (to be calibrated on real photos)
DIFF = 45                        # brightness difference that counts as "part"
MIN_PIXELS = 400

_yy, _xx = np.mgrid[:SIZE, :SIZE]
DISC = ((_xx - (SIZE - 1) / 2) ** 2 + (_yy - (SIZE - 1) / 2) ** 2) <= (SIZE / 2) ** 2

_session, _labels = None, None


def load(model_dir=HERE / "model"):
    global _session, _labels
    if _session is None:
        # onnxruntime lives in pylib/ (pip install --target), so the sorter's system Python and its numpy stay as
        # they are; appended, so the system numpy and OpenCV come first
        if (HERE / "pylib").exists() and str(HERE / "pylib") not in sys.path:
            sys.path.append(str(HERE / "pylib"))
        import onnxruntime as ort
        o = ort.SessionOptions()
        o.intra_op_num_threads = 2      # faster than 4 on the Pi 3B (measured)
        _session = ort.InferenceSession(str(model_dir / "model.onnx"), o, providers=["CPUExecutionProvider"])
        _labels = json.load(open(model_dir / "labels.json", encoding="utf-8"))
    return _session, _labels


def available():
    """True if the model is on the Pi."""
    return (HERE / "model" / "model.onnx").exists() and (HERE / "model" / "labels.json").exists()


def active(settings=None):
    """True if the sorter should use this instead of Brickognize. Chosen on the page (settings["recognizer"]);
    without a choice there, model/ACTIVE decides (made by ml/pi/install_local.sh)."""
    if not available():
        return False
    choice = (settings or {}).get("recognizer")
    return choice == "local" if choice else (HERE / "model" / "ACTIVE").exists()


def find_part_view(view, empty_view):
    """Like find_part, but with the sorter's own pictures: auto.view() of this picture and of the empty flap
    (grey, half size, flap area only). Uses OpenCV, which the sorter has anyway."""
    import cv2
    mask = (cv2.absdiff(view, empty_view) > DIFF).astype(np.uint8)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    n, _, stats, _ = cv2.connectedComponentsWithStats(mask)
    if n < 2:
        return None
    k = 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))
    if stats[k, cv2.CC_STAT_AREA] * 4 < MIN_PIXELS:
        return None
    x, y, w, h = (int(v) * 2 for v in stats[k, :4])           # back to full size, relative to FLAP
    frame = (x, y, x + w, y + h)
    return FLAP[0] + x + w / 2, FLAP[1] + y + h / 2, frame


def find_part(img, empty=None):
    """(cx, cy, frame) of the largest thing on the flap in picture pixels, or None. frame is relative to FLAP."""
    a = np.asarray(img, np.int16)
    if empty is None:                    # no empty flap: compare with a heavily blurred copy of the picture
        small = img.resize((img.width // 4, img.height // 4))
        empty = small.filter(ImageFilter.GaussianBlur(12)).resize(img.size)
    bg = np.asarray(empty, np.int16)
    diff = np.abs(a - bg).max(2)
    l, t, r, b = FLAP
    mask = np.zeros(diff.shape, bool)
    mask[t:b, l:r] = diff[t:b, l:r] > DIFF
    # opening without scipy: drop pixels with too few neighbours
    m = mask.astype(np.uint8)
    n = sum(np.roll(np.roll(m, dy, 0), dx, 1) for dy in (-2, 0, 2) for dx in (-2, 0, 2))
    mask &= n >= 6
    ys, xs = np.nonzero(mask)
    if len(xs) < MIN_PIXELS:
        return None
    # the largest blob, roughly: keep pixels near the densest point
    cy0, cx0 = np.median(ys), np.median(xs)
    keep = (np.abs(ys - cy0) < 30 * PX_PER_MM / 2) & (np.abs(xs - cx0) < 30 * PX_PER_MM / 2)
    ys, xs = ys[keep], xs[keep]
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    return (x0 + x1) / 2, (y0 + y1) / 2, (int(x0 - l), int(y0 - t), int(x1 - l), int(y1 - t))


def prepare(img, cx, cy):
    half = CROP_MM * PX_PER_MM / 2
    crop = img.crop((round(cx - half), round(cy - half), round(cx + half), round(cy + half)))
    a = np.asarray(crop.resize((SIZE, SIZE), Image.LANCZOS)).copy()
    a[~DISC] = 128
    x = (a.astype(np.float32) / 255 - MEAN) / STD
    return x.transpose(2, 0, 1)[None].astype(np.float32), a


def recognize(jpg, top=None, empty=None, view=None):
    """Return (part_id, name, score, frame) of the best match, or None if no part is found on the flap.

    top: a list that gets (part_id, score) of the first three answers.
    empty: a PIL picture of the empty flap, or - in the sorter - its auto.view() picture together with view, the
    auto.view() picture of this photo."""
    img = Image.open(io.BytesIO(jpg)).convert("RGB") if isinstance(jpg, (bytes, bytearray)) else jpg
    if view is not None and isinstance(empty, np.ndarray):
        found = find_part_view(view, empty)
    else:
        found = find_part(img, empty)
    if found is None:
        return None
    cx, cy, frame = found
    session, labels = load()
    x, _ = prepare(img, cx, cy)
    logits = session.run(None, {"image": x})[0][0]
    p = np.exp(logits - logits.max()); p /= p.sum()
    order = np.argsort(-p)
    if top is not None:
        top.extend((labels[i]["id"], float(p[i])) for i in order[:3])
    best = labels[order[0]]
    return best["id"], best["name"], float(p[order[0]]), frame


def describe(result):
    if result is None:
        return "No part found on the flap."
    part, name, score, _ = result
    if part == "other":
        return f"Not one of our classes (system or rare part), {score:.0%}"
    sure = "" if score >= MIN_SCORE else "Unsure, maybe "
    return f"{sure}{name} ({part}), {score:.0%}"


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("photos", nargs="+", help="photos or folders")
    ap.add_argument("--empty", help="photo of the empty flap")
    ap.add_argument("--save", help="folder for the 384 px crops the model saw")
    a = ap.parse_args()
    files = []
    for p in a.photos:
        files += sorted(glob.glob(os.path.join(p, "*.jpg"))) if os.path.isdir(p) else sorted(glob.glob(p))
    empty = Image.open(a.empty).convert("RGB") if a.empty else None
    if empty is None and len(files) >= 10:      # many photos: their median is a good empty flap
        pics = [np.asarray(Image.open(f).convert("RGB")) for f in files[:: max(1, len(files) // 40)]]
        empty = Image.fromarray(np.median(np.stack(pics), 0).astype(np.uint8))
    brickognize = {}
    log = HERE / "logs" / "parts.csv"
    if log.exists():
        for r in csv.DictReader(open(log, encoding="utf-8")):
            brickognize[r.get("photo", "")] = (r.get("id", ""), r.get("score", ""))
    if a.save:
        os.makedirs(a.save, exist_ok=True)
    load()
    same = known = 0
    for f in files:
        t0 = time.time()
        img = Image.open(f).convert("RGB")
        top = []
        result = recognize(img, top, empty)
        ms = (time.time() - t0) * 1000
        bk = brickognize.get(os.path.basename(f))
        extra = ""
        if bk and bk[0]:
            known += 1
            same += bool(result and result[0] == bk[0])
            extra = f"   Brickognize: {bk[0]}"
        print(f"{os.path.basename(f)}  {describe(result)}   [{', '.join(f'{i} {s:.0%}' for i, s in top)}]  {ms:.0f} ms{extra}",
              flush=True)
        if a.save and result:
            found = find_part(img, empty)
            Image.fromarray(prepare(img, found[0], found[1])[1]).save(os.path.join(a.save, os.path.basename(f)))
    if known:
        print(f"\nSame answer as Brickognize: {same} of {known} ({same / known:.0%})")
