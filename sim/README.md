# Feeder simulation

Physics simulation (Rapier) of feeder, chute, both separators and the camera inlet with the real CAD meshes, small Technic parts and the control logic of `code/camera_module/auto.py`.

- **Watch runs:** `python -m http.server 8123` in this folder, then http://localhost:8123. Recordings are in `runs/`; "new disc C" is the disc now in `cad/feeder`, "v2" the archived one with 12 + 2 pockets.
- **Run:** `node batch.mjs jobs.json out.json 8` (jobs: see `work/mk_*.mjs`), then `node summary.mjs out.json` (landings at the camera) or `node feedstat.mjs out.json` (parts per pocket).
- **Parts:** `parts.mjs`. Shares: 65 % from the sorter log of 2026-12-21, 35 % from piece counts in LEGO sets (Brick Architect parts guide), gears x3.
- **Discs:** `variants.mjs`. After a CAD change run `export_meshes.py`; the disc itself is modelled in `disc.mjs`.
- **Calibration:** friction 0.10, matched to the real run of 2026-12-21 21:00 (13 % several at once in both; turning time per part 7.0 s simulated, 5.7 s real). Good for comparing discs, not for exact parts per hour.

Result 2026-12-22, 40 g, several parts at once / single parts per hour: old disc 1.2 rpm 12 % / 372, disc C 1.2 rpm 6 % / 347, disc C 1.6 rpm 4 % / 405 (97 landings).

Open: confirmation of the 1.6 rpm result with more runs and a jam test with thick parts in the 7.6 mm pockets (`work/mk_loop5.mjs`, stopped before it finished).
