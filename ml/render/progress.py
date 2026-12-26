"""Progress of a render run: pictures done, speed, time left, and the classes furthest behind.

    ml/.venv/Scripts/python ml/render/progress.py ml/data/render/full            # once
    ml/.venv/Scripts/python ml/render/progress.py ml/data/render/full --watch    # every 30 s, Ctrl+C to stop
"""
import argparse, json, os, sys, time
from datetime import datetime, timedelta
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("run")
ap.add_argument("--watch", action="store_true")
ap.add_argument("--every", type=int, default=30)
a = ap.parse_args()
run = Path(a.run)

# what should be there, from the job files
want, per_dir = 0, {}
for jf in sorted(run.glob("jobs_*.json")):
    for j in json.load(open(jf)):
        for o in j.get("outs") or [j["out"]]:
            want += 1
            d = Path(o).parent.name
            per_dir[d] = per_dir.get(d, 0) + 1


def bar(frac, width=40):
    n = int(frac * width)
    return "#" * n + "-" * (width - n)


def show():
    now = time.time()
    done, times, have = 0, [], {}
    for d in per_dir:
        n = 0
        if (run / d).exists():                           # a new run has not started every class yet
            for e in os.scandir(run / d):
                if e.name.endswith(".png"):
                    n += 1
                    times.append(e.stat().st_mtime)
        have[d] = n
        done += n
    times.sort()
    recent = [t for t in times if t > now - 600]          # speed over the last 10 minutes
    if len(recent) >= 2:
        rate = (len(recent) - 1) / max(recent[-1] - recent[0], 1)
    elif len(times) >= 2:
        rate = (len(times) - 1) / max(times[-1] - times[0], 1)
    else:
        rate = 0
    left = want - done
    lines = [f"Render run {run.name}   {datetime.now():%H:%M:%S}", "",
             f"[{bar(done / max(want, 1))}] {done:,} / {want:,} pictures  ({100 * done / max(want, 1):.1f} %)"]
    if rate:
        eta = datetime.now() + timedelta(seconds=left / rate)
        lines.append(f"speed {rate * 3600:,.0f} pictures/h ({1 / rate:.2f} s each, last 10 min)   "
                     f"left {timedelta(seconds=int(left / rate))}   done about {eta:%a %H:%M}")
    if times and now - times[-1] > 120:
        lines.append(f"!! no new picture for {int(now - times[-1])} s - is Blender still running?")
    lagging = sorted(per_dir, key=lambda d: have[d] / per_dir[d])[:5]
    lines.append("")
    lines.append(f"classes: {sum(1 for d in per_dir if have[d] >= per_dir[d])} of {len(per_dir)} complete; "
                 "furthest behind: " + ", ".join(f"{d} {have[d]}/{per_dir[d]}" for d in lagging))
    return "\n".join(lines)


if not a.watch:
    print(show())
    sys.exit()
try:
    while True:
        text = show()
        os.system("cls" if os.name == "nt" else "clear")
        print(text, flush=True)
        time.sleep(a.every)
except KeyboardInterrupt:
    pass
