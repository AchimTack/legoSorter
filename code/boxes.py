"""Which part goes into which box, and the list of all parts seen so far to choose from.

Brickognize alone decides which part it is. Box 0 is the rest box, boxes 1 to 15 follow in the turning direction of the
chute. Each of them takes one part number, in any colour.

All 16 boxes are equal and two stand at each of the 8 windows of the housing. Between the windows are webs, so the way to the
next box is longer there: rest box and box 1 share a window, then comes a web, then boxes 2 and 3 and so on.
"""
import csv
import logging
import threading
from pathlib import Path

from recognize import MIN_SCORE

COUNT = 15                  # boxes for parts, without the rest box
WINDOWS = 8                 # openings in the housing, 37 degrees wide with webs of 8 degrees between them (cad/sorter)
PAIR = 18                   # degrees between the two boxes of a window, to the next window it is 45 - 18 = 27
REST = 0
# Other numbers of the same part. The boxes use the numbers of Brickognize, the own model has others for some parts.
SAME = {
    "4459": "2780", "61332": "2780",        # other moulds of the standard pin
    "32123a": "4265c",                      # half bush, smooth
    "3704": "32062",                        # axle 2L, without and with notches
    "59443": "6538c", "6538a": "6538c",     # axle connector 2L, smooth and ridged
    "39888": "32556", "32556a": "32556",    # pin 3L without friction
}
PARTS_LOG = Path(__file__).resolve().parent / "logs" / "parts.csv"     # every sorted part, kept for good
PARTS_LOCAL = PARTS_LOG.with_name("parts_local.csv")                   # the same for the own model, kept apart
PIN = {"id": "2780", "name": "Technic, Pin with Short Friction Ridges", "photo": ""}
DEFAULT = [PIN if n == 8 else None for n in range(1, COUNT + 1)]     # the first plan: pins opposite the rest box
log = logging.getLogger("boxes")


def share(number):
    """Where the chute has to point for a box, as a share of a full turn from the rest box."""
    window, second = divmod(number, 2)
    return window / WINDOWS + second * PAIR / 360


def upgrade(settings):
    """Until 2026-12-26 there was a second layout with 7 boxes. Keep only the choice for 15. Returns True if something changed.

    Older choices have 7 boxes, or 14 when the rest box had a window of its own. There every part stays at its window."""
    changed = "double" in settings
    if changed:
        del settings["double"]
        settings["boxes"] = settings.pop("boxes_double", DEFAULT)
    old = settings.get("boxes", DEFAULT)
    if len(old) == 7:
        old = [box for part in old for box in (part, None)]
    if len(old) == 14:
        settings["boxes"] = [None, *old]    # box 1 is new, it stands beside the rest box
        changed = True
    return changed


def same(part):
    return SAME.get(part, part)


def choose(result, boxes):
    """result is the answer of recognize(). Return the box and the reason for the page."""
    if result is None:
        return REST, "not recognised"
    part, _, score, _ = result
    if score < MIN_SCORE:
        return REST, "unsure"
    for number, box in enumerate(boxes, 1):
        if box and box["id"] == same(part):
            return number, "chosen part"
    return REST, "other part"


class Catalog:
    """All parts recognised so far, over all runs. Comes from the parts log, so it survives a restart."""

    def __init__(self):
        self.lock = threading.Lock()
        self.parts = {}
        if PARTS_LOG.exists():
            with PARTS_LOG.open(newline="", encoding="utf-8", errors="replace") as f:
                for row in csv.DictReader(line.replace("\0", "") for line in f):
                    try:
                        self._add(row["id"], row["name"], float(row["score"]), row["photo"])
                    except (KeyError, TypeError, ValueError):   # a line cut off by a power failure
                        continue

    def _add(self, part, name, score, photo):
        if not part or part == "other" or score < MIN_SCORE:    # "other": the own model's rest-box class
            return
        known = self.parts.setdefault(same(part), {"id": same(part), "name": name, "count": 0, "score": 0, "photo": ""})
        known["count"] += 1
        if score > known["score"]:      # the surest photo shows the part best
            known.update(score=score, photo=photo)

    def add(self, run, entry):
        """Count a sorted part and write it to the log.

        Parts recognised by the own model go to parts_local.csv and are not counted: parts.csv stays Brickognize only,
        because the box choice and the real test photos of the model (ml/train/real_testset.py) rely on it."""
        entry = dict(entry)
        local = entry.pop("local", False)
        path = PARTS_LOCAL if local else PARTS_LOG
        if not local:
            with self.lock:
                self._add(entry["id"], entry["name"], entry["score"], entry["photo"])
        try:
            path.parent.mkdir(exist_ok=True)
            new = not path.exists()
            with path.open("a", newline="", encoding="utf-8") as f:
                out = csv.writer(f)
                if new:
                    out.writerow(["run", *entry])
                out.writerow([run, *entry.values()])
        except OSError:                 # a full card must not stop the run
            log.exception("Could not write %s", path.name)

    def list(self):
        """Most frequent first."""
        with self.lock:
            return sorted((dict(p) for p in self.parts.values()), key=lambda p: (-p["count"], p["name"]))

    def plan(self, text, old):
        """Turn "2780,,6558,,,," into the 15 boxes. Raises ValueError with a text for the page."""
        ids = [same(i) for i in text.split(",")]
        if len(ids) != COUNT:
            raise ValueError(f"Expected {COUNT} boxes, reload the page")
        used = [i for i in ids if i]
        if len(used) != len(set(used)):
            raise ValueError("A part can only have one box")
        known = {b["id"]: b for b in old if b} | {p["id"]: p for p in self.list()}
        if missing := [i for i in used if i not in known]:
            raise ValueError(f"Not in the history: {', '.join(missing)}")
        return [{key: known[i][key] for key in ("id", "name", "photo")} if i else None for i in ids]
