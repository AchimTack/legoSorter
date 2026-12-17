"""Ask Brickognize which part is in a photo.

    python3 recognize.py photos/20261217_210305.jpg

The photo is sent to api.brickognize.com. Their API marks this address as deprecated without naming
a successor, so everything about it stays in this file.
"""
import io
import sys

import numpy as np
import requests
from PIL import Image

URL = "https://api.brickognize.com/predict/parts/"
FLAP = (400, 60, 930, 740)  # left, top, right, bottom of the flap in the 1296 x 972 picture
MIN_SCORE = 0.6             # below this the answer counts as unsure, to be tuned with real parts


def prepare(jpg):
    """Crop to the flap and remove the pink cast of the NoIR camera, using the white flap as reference.

    No sharpening: it made no clear difference in a first comparison on 2026-12-17.
    """
    pixels = np.asarray(Image.open(io.BytesIO(jpg)).convert("RGB").crop(FLAP)).astype(np.float32)
    white = np.percentile(pixels.reshape(-1, 3), 60, axis=0)
    pixels = np.clip(pixels * (215 / np.maximum(white, 1)), 0, 255).astype(np.uint8)
    out = io.BytesIO()
    Image.fromarray(pixels).save(out, "JPEG", quality=92)
    return out.getvalue()


def recognize(jpg):
    """Return (part_id, name, score) of the best match, or None if there is none."""
    r = requests.post(URL, timeout=10, files={"query_image": ("part.jpg", prepare(jpg), "image/jpeg")})
    r.raise_for_status()
    items = r.json()["items"]
    if not items:
        return None
    return items[0]["id"], items[0]["name"], items[0]["score"]


def describe(result):
    if result is None:
        return "No part recognised."
    part, name, score = result
    sure = "" if score >= MIN_SCORE else "Unsure, maybe "
    return f"{sure}{name} ({part}), {score:.0%}"


if __name__ == "__main__":
    with open(sys.argv[1], "rb") as f:
        print(describe(recognize(f.read())))
