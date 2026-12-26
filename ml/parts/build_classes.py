"""Build the class list: the most common small LEGO Technic parts that fit the feeder.

    ml/.venv/Scripts/python ml/parts/build_classes.py

Input (ml/data, not in the repo):
    rebrickable/*.csv.gz   free CSV downloads from cdn.rebrickable.com/media/downloads/
    ldraw/ldraw/           LDraw complete.zip, extracted
    pi/parts.csv           log from the Pi (parts seen so far)
Output (ml/parts):
    classes.csv   the classes: Technic, fits the feeder, most sets first
    others.csv    parts that fit the feeder but get no class (rendered as "other part", go to the rest box)
    colors.json   colour share per part from the set inventories, for rendering

A part fits when its LDraw bounding box is at most 25.3 mm long and its thinnest side at most 10 mm. The feeder is
designed for 24 x 8 mm (pockets 26 x 8.8 mm, see cad/README.md), but 32016 (25.0 x 9.4 x 9.1 mm) went through
13 times in the log. 1 LDU = 0.4 mm.
"""
import csv, gzip, json, re, sys
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
RB = ROOT / "data" / "rebrickable"
LD = ROOT / "data" / "ldraw" / "ldraw"
OUT = ROOT / "parts"

N_CLASSES = 100
# Added 2026-12-24 for FLL / WRO robots, also when not listed as Technic or a little over the size limit
ROBOT = """
3941 15535 4032a 85984 4185 18674 45590 98585 61254 56903 35185 65826 2393 80477 18948 3167 18946 5565 6641 69762
7229 32068 7244 15460 32494 6542a 87407 92906 6611 27938 72008 69778 2387 2389 4716 6587 3648a 2444 11458
2654 3023 3022 3004 3711a 3873 60176 98577 11272 69779
""".split()                                 # SPIKE Prime, EV3 and FLL sets first; last line: likely in a robot
MAX_LONG, MAX_THIN = 25.3, 10.0         # mm
# Brickognize answers with BrickLink numbers; where Rebrickable uses another one
BRICKLINK = {"4265c": "32123a", "6538c": "59443", "4073": "6141", "44302": "44302a"}
SINCE = 2000                            # count sets from this year on
TECHNIC_CATS = {8, 12, 25, 26, 40, 46, 51, 52, 53, 54, 55}   # Rebrickable categories named "Technic ..."
SKIP_NAME = re.compile(r"(?i)sticker|flexible|\bhose\b|string|cable|rubber band|minifig|\bpr\d|pattern|print")


def rb(name):
    with gzip.open(RB / f"{name}.csv.gz", "rt", encoding="utf-8") as f:
        yield from csv.DictReader(f)


# ---------- Rebrickable: parts, set counts, colours ----------
parts = {r["part_num"]: r for r in rb("parts")}
colors = {r["id"]: r for r in rb("colors")}
set_year = {r["set_num"]: int(r["year"]) for r in rb("sets")}
inv_set = {}                                    # newest inventory version per set
for r in rb("inventories"):
    s, v = r["set_num"], int(r["version"])
    if s not in inv_set or v > inv_set[s][1]:
        inv_set[s] = (r["id"], v)
inv_ok = {i: s for s, (i, _) in inv_set.items() if set_year.get(s, 0) >= SINCE}

# mould variants look the same in the photo: count them under their parent
mould = {}
for r in rb("part_relationships"):
    if r["rel_type"] == "M":
        mould[r["child_part_num"]] = r["parent_part_num"]
canon = lambda p: mould.get(p, p)

sets_of = defaultdict(set)
col_count = defaultdict(Counter)
for r in rb("inventory_parts"):
    s = inv_ok.get(r["inventory_id"])
    if s is None or r["is_spare"] == "True":
        continue
    p = canon(r["part_num"])
    sets_of[p].add(s)
    col_count[p][r["color_id"]] += int(r["quantity"])


# ---------- LDraw: geometry and size ----------
SEARCH = [LD / "parts", LD / "p", LD / "parts" / "s", LD / "p" / "48", LD / "p" / "8"]
_index = {}
for d in SEARCH:
    if d.exists():
        for f in d.rglob("*.dat"):
            rel = f.relative_to(d).as_posix().lower()
            _index.setdefault(rel, f)
            _index.setdefault(f.name.lower(), f)


def find(name):
    n = name.strip().replace("\\", "/").lower()
    return _index.get(n) or _index.get(n.split("/")[-1])


@lru_cache(maxsize=None)
def points(name):
    """All vertices of an LDraw file in its own coordinates (deduplicated, rounded)."""
    f = find(name)
    if f is None:
        return np.zeros((0, 3))
    pts = []
    for line in f.read_text(encoding="utf-8", errors="replace").splitlines():
        t = line.split()
        if not t:
            continue
        if t[0] == "1" and len(t) >= 15:
            v = list(map(float, t[2:14]))
            sub = points(" ".join(t[14:]))
            if len(sub):
                M = np.array([[v[3], v[4], v[5]], [v[6], v[7], v[8]], [v[9], v[10], v[11]]])
                pts.append(sub @ M.T + v[0:3])
        elif t[0] in ("3", "4"):
            k = int(t[0])
            pts.append(np.array(list(map(float, t[2:2 + 3 * k]))).reshape(k, 3))
    if not pts:
        return np.zeros((0, 3))
    a = np.unique(np.round(np.concatenate(pts), 2), axis=0)
    return a


def ldraw_name(p):
    """LDraw file for a Rebrickable part number, or None."""
    for cand in (p, p.split("-")[0], re.sub(r"[a-z]$", "", p), p + "a", p + "b", p + "c"):
        if (LD / "parts" / f"{cand}.dat").exists():
            return cand
    return None


def size_mm(ld):
    a = points(f"{ld}.dat")
    if len(a) < 4:
        return None
    # oriented box via PCA: a pin lying at an angle in the file still measures right
    c = a - a.mean(0)
    _, _, vt = np.linalg.svd(c, full_matrices=False)
    ext = np.sort(np.ptp(c @ vt.T, 0))[::-1] * 0.4
    box = np.sort(np.ptp(a, 0))[::-1] * 0.4
    return min((tuple(ext), tuple(box)), key=lambda e: e[0] * e[1] * e[2])


def fits(sz):
    return sz is not None and sz[0] <= MAX_LONG and sz[2] <= MAX_THIN


# ---------- candidates ----------
seen = Counter()
log = ROOT / "data" / "pi" / "parts.csv"
if log.exists():
    for r in csv.DictReader(open(log, encoding="utf-8")):
        if r["id"]:
            seen[canon(BRICKLINK.get(r["id"], r["id"]))] += 1

rows, robot, others, unmapped = [], [], [], []
for p, info in parts.items():
    if canon(p) != p or (SKIP_NAME.search(info["name"]) and p not in ROBOT):
        continue
    n = len(sets_of.get(p, ()))
    if n == 0 and p not in seen:
        continue
    technic = int(info["part_cat_id"]) in TECHNIC_CATS
    if not technic and n < 30 and p not in ROBOT:                  # only common non-Technic parts are worth rendering as "other"
        continue
    ld = ldraw_name(p)
    if ld is None:
        if technic:
            unmapped.append((n, p, info["name"]))
        continue
    sz = size_mm(ld)
    if not fits(sz) and p not in ROBOT:
        continue
    row = dict(id=p, ldraw=ld, name=info["name"], category=int(info["part_cat_id"]), sets=n, seen_on_pi=seen.get(p, 0),
               long_mm=round(sz[0], 1), mid_mm=round(sz[1], 1), thin_mm=round(sz[2], 1))
    (robot if p in ROBOT else rows if technic else others).append(row)

rows.sort(key=lambda r: (-r["sets"], r["id"]))
classes = rows[:N_CLASSES]
extra = [r for r in rows[N_CLASSES:] if r["seen_on_pi"] > 0]
classes += extra
assert not {r["id"] for r in robot} ^ set(ROBOT), "no LDraw file or no set for a part of ROBOT"
classes += sorted(robot, key=lambda r: ROBOT.index(r["id"]))
rest_technic = [r for r in rows if r not in classes]
others = sorted(others + rest_technic, key=lambda r: -r["sets"])

# confusable: same category, sizes within 1 mm on every side
for r in classes:
    sim = [q["id"] for q in classes if q is not r and q["category"] == r["category"]
           and all(abs(r[k] - q[k]) <= 1.0 for k in ("long_mm", "mid_mm", "thin_mm"))]
    r["confusable_with"] = " ".join(sim)

cat_name = {int(r["id"]): r["name"] for r in rb("part_categories")}
fields = ["id", "ldraw", "name", "category", "sets", "seen_on_pi", "long_mm", "mid_mm", "thin_mm", "confusable_with"]
with open(OUT / "classes.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fields); w.writeheader()
    for r in classes:
        w.writerow({**r, "category": cat_name[r["category"]]})
with open(OUT / "others.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fields[:-1]); w.writeheader()
    for r in others:
        w.writerow({**r, "category": cat_name[r["category"]]})

pal = {}
for r in classes + others:
    tot = sum(col_count[r["id"]].values()) or 1
    pal[r["id"]] = [{"color": colors[c]["name"], "rgb": colors[c]["rgb"], "trans": colors[c]["is_trans"] == "True",
                     "share": round(q / tot, 4)} for c, q in col_count[r["id"]].most_common(8)]
json.dump(pal, open(OUT / "colors.json", "w", encoding="utf-8"), indent=0)

print(f"classes {len(classes)} ({len(extra)} added from the Pi log), others {len(others)}")
print("Technic parts without LDraw file (most sets first):", sorted(unmapped, reverse=True)[:15])
missing = [p for p in seen if p not in {r['id'] for r in classes + others}]
print("Pi log ids in neither list:", missing)
