"""Which part goes into which box, and the list of all parts seen so far to choose from.

Brickognize alone decides which part it is. Box 0 is the rest box, boxes 1 to 7 follow in the turning direction of the
chute. Each of them takes one part number, in any colour.
"""
import csv
import logging
import threading
from pathlib import Path

from recognize import MIN_SCORE

COUNT = 7
REST = 0
SAME = {"4459": "2780", "61332": "2780"}    # older moulds of the standard pin
PARTS_LOG = Path(__file__).resolve().parent / "logs" / "parts.csv"     # every sorted part, kept for good
PARTS_LOCAL = PARTS_LOG.with_name("parts_local.csv")                   # the same for the own model, kept apart
PIN = {"id": "2780", "name": "Technic, Pin with Short Friction Ridges", "photo": ""}
DEFAULT = [None, None, None, PIN, None, None, None]     # the first plan: pins opposite the rest box
log = logging.getLogger("boxes")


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
        """Turn "2780,,6558,,,," into the boxes. Raises ValueError with a text for the page."""
        ids = [same(i) for i in text.split(",")]
        if len(ids) != COUNT:
            raise ValueError(f"Expected {COUNT} boxes")
        used = [i for i in ids if i]
        if len(used) != len(set(used)):
            raise ValueError("A part can only have one box")
        known = {b["id"]: b for b in old if b} | {p["id"]: p for p in self.list()}
        if missing := [i for i in used if i not in known]:
            raise ValueError(f"Not in the history: {', '.join(missing)}")
        return [{key: known[i][key] for key in ("id", "name", "photo")} if i else None for i in ids]
