"""Move lines of the own model out of logs/parts.csv and logs/answers.csv into parts_local.csv and answers_local.csv.

For the runs before the sorter wrote them apart (2026-12-22 evening). Which photos the own model recognised comes from
logs/sorter.log* ("Recognised <photo> in ... s (own model)"); photos from --since on that are not found there are only
listed, not moved. Run on the Pi with the sorter stopped:
    python3 split_logs.py --since 20261222_193615
Keeps a copy of both files as *.bak.
"""
import argparse
import csv
import re
import shutil
from pathlib import Path

LOGS = Path.home() / "camera_module" / "logs"
OWN = re.compile(r"Recognised (\S+\.jpg) in [\d.]+ s \(own model\)")
OTHER = re.compile(r"Recognised (\S+\.jpg) in [\d.]+ s: ")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--since", required=True, help="first photo name (YYYYMMDD_HHMMSS) that may be the own model")
    args = ap.parse_args()
    own, other = set(), set()
    for f in LOGS.glob("sorter.log*"):
        text = f.read_text(encoding="utf-8", errors="replace")
        own.update(OWN.findall(text))
        other.update(OTHER.findall(text))
    print(f"sorter.log: {len(own)} photos by the own model, {len(other)} by Brickognize")

    for name in ("parts", "answers"):
        src, dst = LOGS / f"{name}.csv", LOGS / f"{name}_local.csv"
        if not src.exists():
            continue
        with src.open(newline="", encoding="utf-8", errors="replace") as f:
            rows = list(csv.reader(line.replace("\0", "") for line in f))
        head, body = rows[0], rows[1:]
        at = head.index("photo")
        keep, move, unsure = [head], [], []
        for row in body:
            photo = row[at] if len(row) > at else ""
            if photo in own:
                move.append(row)
            else:
                keep.append(row)
                if photo >= args.since and photo not in other:
                    unsure.append(photo)
        if not move:
            print(f"{src.name}: nothing to move")
            continue
        shutil.copy2(src, src.with_suffix(".csv.bak"))
        new = not dst.exists()
        with dst.open("a", newline="", encoding="utf-8") as f:
            out = csv.writer(f)
            if new:
                out.writerow(head)
            out.writerows(move)
        with src.open("w", newline="", encoding="utf-8") as f:
            csv.writer(f).writerows(keep)
        print(f"{src.name}: moved {len(move)} lines to {dst.name}, kept {len(keep) - 1}"
              + (f"; {len(unsure)} after --since not found in sorter.log, left in place: {unsure[:5]}" if unsure else ""))


if __name__ == "__main__":
    main()
