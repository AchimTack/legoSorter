#!/bin/bash
# Switch the sorter on the Pi to the own model (instead of Brickognize). Run on the Pi after copying
# auto.py, boxes.py, recognize_local.py and model/ into ~/camera_module:
#     bash ~/camera_module/install_local.sh
# Back to Brickognize:  rm ~/camera_module/model/ACTIVE && systemctl --user restart legosorter
set -e
cd ~/camera_module

# onnxruntime into pylib/, not into the system Python: the sorter's numpy and OpenCV stay untouched.
# pip comes from the venv of the benchmark (~/mlbench), same Python version as the system one.
if [ ! -d pylib/onnxruntime ]; then
    [ -x ~/mlbench/env/bin/pip ] || python3 -m venv ~/mlbench/env
    ~/mlbench/env/bin/pip install -q --target pylib --no-deps \
        onnxruntime flatbuffers protobuf coloredlogs humanfriendly sympy mpmath packaging
fi

# check with the sorter's own Python before switching
python3 - <<'EOF'
import sys, time
sys.path.append("pylib")
import cv2, numpy, onnxruntime
import recognize_local as rl
s, labels = rl.load()
x = numpy.zeros((1, 3, 384, 384), numpy.float32)
s.run(None, {"image": x})
t = time.time(); s.run(None, {"image": x})
print(f"OK: numpy {numpy.__version__}, OpenCV {cv2.__version__}, onnxruntime {onnxruntime.__version__}, "
      f"{len(labels)} classes, {time.time() - t:.2f} s per part")
EOF

touch model/ACTIVE
systemctl --user restart legosorter
sleep 3
systemctl --user --no-pager status legosorter | head -n 5
echo "The sorter now uses the own model. Messages: tail -f ~/camera_module/logs/sorter.log"
