"""Export the camera module from the CAD as STL files for scene.py. Run again after every change of the holder, flap or lid.

    ml/.venv/Scripts/python ml/render/export_scene.py                 # to ml/data/scene
    ml/.venv/Scripts/python ml/render/export_scene.py --out <folder>

Works on a copy, camera_module.sc is only read. Needs SolidCraft (solidcraft-cli). The LEDs are not part of the meshes:
their position (LED_*) is written in scene.py and must be changed there too.
"""
import argparse, json, os, shutil, subprocess, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CLI = os.environ.get("SOLIDCRAFT_CLI", r"C:\Program Files\SolidCraft\solidcraft-cli.exe")
BODIES = {"flap": "Flap", "flap_holder": "Flap_Holder", "housing": "Camera_Housing", "lid": "Lid", "camera": "Camera"}

ap = argparse.ArgumentParser()
ap.add_argument("--out", default=str(ROOT / "data" / "scene"))
out = Path(ap.parse_args().out).resolve()
out.mkdir(parents=True, exist_ok=True)
with tempfile.TemporaryDirectory() as tmp:
    sc, script = Path(tmp) / "m.sc", Path(tmp) / "export.json"
    shutil.copy(ROOT.parent / "cad" / "camera_module" / "camera_module.sc", sc)
    script.write_text(json.dumps({"commands": [
        {"command": "file.export_stl", "params": {"path": str(Path(tmp) / f"{f}.stl"), "bodies": [b]}}
        for f, b in BODIES.items()]}))
    subprocess.run([CLI, "run", str(script), "--in", str(sc), "--quiet"], check=True)
    for f in BODIES:                                  # only when all four worked
        shutil.copy(Path(tmp) / f"{f}.stl", out / f"{f}.stl")
        print(f"{f}.stl", ((out / f"{f}.stl").stat().st_size - 84) // 50, "triangles")
