"""Export a trained run to ONNX for the Pi, at one or more input sizes.

    ml/.venv/Scripts/python ml/train/export_onnx.py --run pilot --sizes 384,320,256

Writes ml/runs/<run>/model_<size>.onnx (float32) and model_<size>_int8.onnx (dynamic int8 weights, smaller and
usually faster on the Pi's Cortex-A53). Checks that the float ONNX gives the same answer as PyTorch.
"""
import argparse, json
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn
from torchvision import models

ROOT = Path(__file__).resolve().parents[1]
ap = argparse.ArgumentParser()
ap.add_argument("--run", required=True)
ap.add_argument("--sizes", default="384")
a = ap.parse_args()
run = ROOT / "runs" / a.run
classes = json.load(open(run / "classes.json"))

# labels.json for the Pi: per output the part number (as Brickognize/BrickLink would say it) and its name
import csv
info = {r["ldraw"]: r for r in csv.DictReader(open(ROOT / "parts" / "classes.csv", encoding="utf-8"))}
labels = [{"ldraw": c, "id": info[c]["id"] if c in info else c,
           "name": info[c]["name"] if c in info else "Other part (not a class, rest box)"} for c in classes]
json.dump(labels, open(run / "labels.json", "w", encoding="utf-8"), indent=0, ensure_ascii=False)
model = models.mobilenet_v3_large()
model.classifier[3] = nn.Linear(model.classifier[3].in_features, len(classes))
model.load_state_dict(torch.load(run / "model.pt", map_location="cpu"))
model.eval()

for s in (int(x) for x in a.sizes.split(",")):
    x = torch.randn(1, 3, s, s)
    out = run / f"model_{s}.onnx"
    torch.onnx.export(model, x, str(out), input_names=["image"], output_names=["logits"], opset_version=17,
                      dynamo=False)
    import onnxruntime as ort
    ref = model(x).detach().numpy()
    got = ort.InferenceSession(str(out), providers=["CPUExecutionProvider"]).run(None, {"image": x.numpy()})[0]
    print(out.name, f"{out.stat().st_size / 1e6:.1f} MB", "max diff", float(np.abs(ref - got).max()))
    try:
        from onnxruntime.quantization import QuantType, quantize_dynamic
        q = run / f"model_{s}_int8.onnx"
        quantize_dynamic(str(out), str(q), weight_type=QuantType.QUInt8)
        print(q.name, f"{q.stat().st_size / 1e6:.1f} MB")
    except Exception as e:
        print("int8 failed:", e)
