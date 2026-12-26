"""Ask Brickognize which part is in a photo.

    python3 recognize.py photos/20261217_210305.jpg

The photo is sent to api.brickognize.com. Their API marks this address as deprecated without naming
a successor, so everything about it stays in this file.
"""
import io
import logging
import sys
import threading
import time

import numpy as np
import requests
from PIL import Image

URL = "https://api.brickognize.com/predict/parts/"
FLAP = (355, 200, 910, 860) # left, top, right, bottom of the flap in the 1296 x 972 picture, camera module v2 (v1: 400, 60, 930, 740)
busy = threading.Event()    # set during a request: the live picture pauses, so the request gets the whole Wi-Fi
MIN_INTERVAL = 3            # seconds from one request to the next. The service is free, so never ask faster than this
LONGEST_PAUSE = 600         # seconds, the most that Retry-After is followed
MIN_SCORE = 0.6             # below this the answer counts as unsure, to be tuned with real parts

# What Brickognize sees in an empty flap with reflections (14 of 14 photos on 2026-12-18). Both are larger than the flap.
EMPTY_FLAP = {"42509": "Glass for Window 1 x 6 x 6", "4186": "Baseplate 48 x 48"}


class Pause(Exception):
    """Brickognize asked for a pause (429 or 503). No request is sent until it is over."""


_one = threading.Lock()     # one request at a time, also when a button of the page is pressed during a run
_next = 0.0                 # no request before this time
sent = 0                    # requests since the program started


def _pause(answer):
    """Seconds to leave Brickognize alone after this answer, 0 if it did not ask for it."""
    if answer.status_code not in (429, 503):
        return 0
    wait = answer.headers.get("Retry-After", "")
    return min(LONGEST_PAUSE, max(60, int(wait))) if wait.isdecimal() else 60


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


def recognize(jpg, top=None):
    """Return (part_id, name, score, frame) of the best match, or None if there is none.

    frame is (left, top, right, bottom) of the part in the flap area, or None. With several parts it holds only one.
    top: a list that gets (part_id, score) of the first three answers, also when the flap counts as empty."""
    global _next, sent
    picture = prepare(jpg)
    with _one:
        wait = _next - time.monotonic()
        if wait > MIN_INTERVAL:
            raise Pause(f"Brickognize asked for a pause, {wait:.0f} s left")
        time.sleep(max(0, wait))
        _next, sent = time.monotonic() + MIN_INTERVAL, sent + 1
        busy.set()
        try:
            r = requests.post(URL, timeout=10, files={"query_image": ("part.jpg", picture, "image/jpeg")})
        finally:
            busy.clear()
        pause = _pause(r)
        if pause:
            _next = time.monotonic() + pause
            raise Pause(f"Brickognize answered {r.status_code}, pausing {pause} s")
    r.raise_for_status()
    answer = r.json()
    items = answer["items"]
    if top is not None:
        top.extend((item["id"], item["score"]) for item in items[:3])
    if not items:
        return None
    if items[0]["id"] in EMPTY_FLAP:
        logging.getLogger("auto").info("%s (%.0f%%) means the flap is empty", items[0]["name"], items[0]["score"] * 100)
        return None
    found = answer.get("bounding_box") or {}
    frame = tuple(found[k] for k in ("left", "upper", "right", "lower")) if found.get("image_width") else None
    return items[0]["id"], items[0]["name"], items[0]["score"], frame


def describe(result):
    if result is None:
        return "No part recognised."
    part, name, score, _ = result
    sure = "" if score >= MIN_SCORE else "Unsure, maybe "
    return f"{sure}{name} ({part}), {score:.0%}"


if __name__ == "__main__":
    with open(sys.argv[1], "rb") as f:
        print(describe(recognize(f.read())))
