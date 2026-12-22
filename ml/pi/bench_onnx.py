"""Time the ONNX models on the Pi: how long one part takes, and how much memory it needs.

On the Pi, from the folder with the .onnx files (a venv of its own, the sorter's Python stays untouched):
    python3 -m venv env && env/bin/pip install onnxruntime numpy
    env/bin/python bench_onnx.py model_*.onnx
"""
import glob, resource, sys, time

import numpy as np
import onnxruntime as ort

files = sorted(f for a in sys.argv[1:] for f in glob.glob(a))
for f in files:
    for threads in (4, 2):
        o = ort.SessionOptions()
        o.intra_op_num_threads = threads
        o.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_ALL
        t0 = time.perf_counter()
        s = ort.InferenceSession(f, o, providers=["CPUExecutionProvider"])
        load = time.perf_counter() - t0
        shape = s.get_inputs()[0].shape
        x = np.random.rand(1, 3, shape[2], shape[3]).astype(np.float32)
        s.run(None, {"image": x})                     # warm up
        ts = []
        for _ in range(10):
            t0 = time.perf_counter(); s.run(None, {"image": x}); ts.append(time.perf_counter() - t0)
        rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024
        print(f"{f:28s} {threads} threads: {np.median(ts) * 1000:7.0f} ms per part (min {min(ts) * 1000:.0f}), "
              f"load {load:.1f} s, peak memory {rss:.0f} MB", flush=True)
