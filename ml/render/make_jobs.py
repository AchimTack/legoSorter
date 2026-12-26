"""Write a jobs file for scene.py: n pictures per part.

    ml/.venv/Scripts/python ml/render/make_jobs.py --parts 2780,6558 --n 200 --out ml/data/render/pilot
    ml/.venv/Scripts/python ml/render/make_jobs.py --classes --n 1000 --views 3 --others 3000 --split 2 --out ml/data/render/full

Pictures go to <out>/<part>/<seed>_<view>.png; parts of the class "other" (parts/others.csv: system parts and rare
Technic parts) go to <out>/other/<part>_<seed>_<view>.png.
--views k renders k pictures of each drop (new light, camera and colour, same resting pose), so n/k drops per part.
Seeds differ per part, so two runs never repeat a picture. --split k writes k job files for k Blender processes.
"""
import argparse, csv, json, random, zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MESHES = ROOT / "data" / "meshes"
ap = argparse.ArgumentParser()
ap.add_argument("--parts")
ap.add_argument("--classes", action="store_true", help="every part of parts/classes.csv")
ap.add_argument("--others", type=int, default=0, help="pictures for the class 'other', spread over parts/others.csv")
ap.add_argument("--n", type=int, default=200, help="pictures per part")
ap.add_argument("--views", type=int, default=1)
ap.add_argument("--out", required=True)
ap.add_argument("--split", type=int, default=1)
ap.add_argument("--first", type=int, default=0, help="start the seeds here (below 10000): a second set, e.g. with new "
                "light, then has other drops than the first one")
a = ap.parse_args()
assert a.first + max(a.n, a.others) <= 10000, "seeds would run into those of another part"
parts = a.parts.split(",") if a.parts else []
if a.classes:
    parts += [r["ldraw"] for r in csv.DictReader(open(ROOT / "parts" / "classes.csv", encoding="utf-8"))]
missing = [p for p in parts if not (MESHES / f"{p}.npz").exists()]
if missing:
    print("no mesh, left out:", missing)
parts = [p for p in parts if p not in missing]
out = Path(a.out).resolve()


VARIANTS = {"3704": ["32062"]}      # other moulds of a class, in turn with it: the axle 2 mostly has notches


def seed_of(name, i):
    return zlib.crc32(name.encode()) % 100000 * 10000 + a.first + i


jobs = []
for i in range(-(-a.n // a.views)):                   # interleaved: a stopped run still has every part
    for p in parts:
        s = seed_of(p, i)
        mould = ([p] + VARIANTS.get(p, []))[i % (1 + len(VARIANTS.get(p, [])))]
        jobs.append({"part": mould, "seed": s, "outs": [str(out / p / f"{s}_{v}.png") for v in range(a.views)]})
if a.others:
    others = [r["ldraw"] for r in csv.DictReader(open(ROOT / "parts" / "others.csv", encoding="utf-8"))
              if (MESHES / f"{r['ldraw']}.npz").exists() and r["ldraw"] not in sum(VARIANTS.values(), [])]
    rng = random.Random(1)
    for i in range(-(-a.others // a.views)):          # every other part at least once, then at random
        p = others[i] if i < len(others) else rng.choice(others)
        s = seed_of("other" + p, i)
        jobs.append({"part": p, "seed": s, "outs": [str(out / "other" / f"{p}_{s}_{v}.png") for v in range(a.views)]})
    random.Random(2).shuffle(jobs)                    # mixed, so a stopped run still has a bit of everything
out.mkdir(parents=True, exist_ok=True)
for k in range(a.split):
    json.dump(jobs[k::a.split], open(out / f"jobs_{k}.json", "w"))
print(len(parts), "parts,", len(jobs), "drops,", sum(len(j["outs"]) for j in jobs), "pictures, in", a.split,
      "files in", out)
