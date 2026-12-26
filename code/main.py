"""The sorter: runs the machine and its web page (page.html) with the sorting run, setup and test buttons.

    python3 main.py      then open http://legosorter.local:8000

No login: anyone in the home network can open the page. Stop it with Ctrl+C.
Log of the last hour: logs/sorter.log next to this file and http://legosorter.local:8000/log
"""
import io
import json
import logging
import os
import re
import subprocess
import sys
import threading
import time
from collections import deque
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlsplit

import cv2
import numpy as np
from picamera2 import Picamera2
from picamera2.encoders import JpegEncoder
from picamera2.outputs import FileOutput

import recognize_local
from auto import Auto
from boxes import REST, Catalog, choose, count, share
from chute import Aborted, Chute, ChuteError
from flap import Flap
from hourlog import HourHandler, recent
from recognize import FLAP, busy, describe, recognize
from separator import SPIN_RPM, Separators
from sorter_test import STEPS_PER_REV

HERE = Path(__file__).resolve().parent
SETTINGS = HERE / "flap.json"
PHOTOS = HERE / "photos"
PARTS = HERE / "parts"      # one clean picture per part for the page, made by ml/render/previews.py
KEEP_PHOTOS = 1000      # older ones are deleted when a new one is saved, except the pictures of known parts
LOGS = HERE / "logs"
PORT = 8000
log = logging.getLogger("web")


def setup_logging():
    LOGS.mkdir(exist_ok=True)
    form = logging.Formatter("%(asctime)s %(levelname)-7s %(name)-5s %(message)s")
    for old in LOGS.glob("sorter.log.*"):       # left over from the earlier, size-limited log
        old.unlink()
    handlers = [HourHandler(LOGS / "sorter.log")]
    if sys.stderr.isatty():     # started by hand. As a service it would fill the journal, which keeps more than an hour.
        handlers.append(logging.StreamHandler())
    for h in handlers:
        h.setFormatter(form)
    logging.basicConfig(level=logging.DEBUG, handlers=handlers)
    for noisy in ("picamera2", "urllib3", "PIL"):
        logging.getLogger(noisy).setLevel(logging.WARNING)


class Power(threading.Thread):
    """Log every change of the power state, so a problem can be matched with what the machine did then."""

    def __init__(self):
        super().__init__(daemon=True)
        self.text = ""          # "" = no problem

    @staticmethod
    def read():
        try:
            out = subprocess.run(["vcgencmd", "get_throttled"], capture_output=True, text=True, timeout=5).stdout
            bits = int(out.strip().partition("=")[2], 16)
        except (OSError, ValueError, subprocess.SubprocessError):
            return "state unknown"
        if bits & 0x1:
            return "undervoltage right now"
        return "undervoltage since the Pi was switched on" if bits & 0x10000 else ""

    def run(self):
        last = None
        while True:
            self.text = self.read()
            if self.text != last:
                log.log(logging.WARNING if self.text else logging.INFO, "Power: %s", self.text or "ok")
                last = self.text
            time.sleep(5)


def log_tail(lines=1000):
    file = LOGS / "sorter.log"
    text = recent(file.read_text(encoding="utf-8", errors="replace")) if file.exists() else ""
    return "\n".join(text.splitlines()[-lines:]) or "Nothing logged in the last hour."


class Frames(io.BufferedIOBase):
    """Keeps the newest JPEG from the encoder."""

    def __init__(self):
        self.jpg = None
        self.arrived = 0.0      # when the newest picture came in
        self.new = threading.Condition()

    def writable(self):
        return True

    def write(self, data):
        with self.new:
            self.jpg, self.arrived = bytes(data), time.monotonic()
            self.new.notify_all()
        return len(data)

    def next(self, timeout=5):
        with self.new:
            if not self.new.wait(timeout):
                raise TimeoutError(f"No camera picture for {timeout} s")
            return self.jpg


class Exposure:
    """Holds the exposure while a part is on the flap. Otherwise a dark part or the open flap makes the whole picture brighter,
    and the empty flap looks different for a while. In between, the camera follows the daylight by itself."""

    def __init__(self, camera):
        self.camera, self.frozen = camera, False
        self.recent = deque(maxlen=5)       # (exposure time, gain) of the last pictures
        camera.pre_callback = self._note

    def _note(self, request):
        data = request.get_metadata()
        if not self.frozen:
            self.recent.append((data["ExposureTime"], data["AnalogueGain"]))

    def freeze(self):
        """Go back to the values of about 0.5 s ago, from before the part came into the picture."""
        if not self.frozen and self.recent:
            self.frozen = True
            shutter, gain = self.recent[0]
            self.camera.set_controls({"AeEnable": False, "ExposureTime": shutter, "AnalogueGain": gain})

    def release(self):
        if self.frozen:
            self.camera.set_controls({"AeEnable": True})
            self.recent.clear()
            self.frozen = False


def small(jpg):
    """Half the size and stronger compression, for a weak Wi-Fi."""
    img = cv2.imdecode(np.frombuffer(jpg, np.uint8), cv2.IMREAD_REDUCED_COLOR_2)
    return cv2.imencode(".jpg", img, [cv2.IMWRITE_JPEG_QUALITY, 60])[1].tobytes()


def thumbnail(name):
    """The flap area of a saved photo, small enough for the list. None if there is no such photo."""
    file = PHOTOS / name
    if not re.fullmatch(r"\d{8}_\d{6}\.jpg", name) or not file.exists():
        return None
    img = cv2.imdecode(np.frombuffer(file.read_bytes(), np.uint8), cv2.IMREAD_REDUCED_COLOR_2)
    left, top, right, bottom = (v // 2 for v in FLAP)
    return cv2.imencode(".jpg", img[top:bottom, left:right], [cv2.IMWRITE_JPEG_QUALITY, 70])[1].tobytes()


def part_picture(part):
    """The rendered picture of a part, or None if there is none."""
    file = PARTS / f"{part}.webp"
    return file.read_bytes() if re.fullmatch(r"\w+", part) and file.exists() else None


def save_photo(jpg, auto, settings):
    PHOTOS.mkdir(exist_ok=True)
    file = PHOTOS / time.strftime("%Y%m%d_%H%M%S.jpg")
    file.write_bytes(jpg)
    try:
        shown = {p["photo"] for p in [*auto.catalog.list(), *(settings.get("boxes") or []), *(settings.get("boxes_double") or [])] if p}      # the page needs these
        for old in sorted(PHOTOS.glob("[0-9]*_[0-9]*.jpg"))[:-KEEP_PHOTOS]:         # the name is the time
            if old.name not in shown:
                old.unlink(missing_ok=True)
    except OSError as e:        # tidying up must not stop the sorting
        log.warning("Could not delete old photos: %s", e)
    return file


SWING_SECONDS = 0.15    # flap move of a drop, each way. Was 0.3; the MG90S needs about 0.1 s for these 58 degrees


def drop(flap, motor, settings, seconds, restart=None):
    """Tilt, wait, go back to flat.

    restart: called when the flap starts going back, to start the discs. The next part needs 0.7 s or more
    from there to the flap (run of 2026-12-21 21:00, 174 parts), the flap is flat after about 0.25 s."""
    motor.wait("flap moves")   # nothing may fall while the flap is open; the feeder stops with the upper disc
    flap.move(settings["tilt"], SWING_SECONDS)
    try:
        time.sleep(seconds)
        if restart:
            restart()
    finally:
        flap.move(settings["flat"], SWING_SECONDS)


def save_settings(settings):
    """Write a new file first, so pulling the plug can never leave half a file that stops the next start."""
    temp = SETTINGS.with_suffix(".tmp")
    with temp.open("w") as f:
        f.write(json.dumps(settings))
        f.flush()
        os.fsync(f.fileno())
    temp.replace(SETTINGS)


def box_name(number):
    return "the rest box" if number == REST else f"box {number}"


def chute_command(arg, motor, chute, settings, auto):
    """The chute buttons of the page."""
    auto.stop()
    motor.stop("chute moves")
    what, _, value = arg.partition("/")
    if what == "home":
        chute.home()
        return f"Start position found, {chute.rev} steps per turn."
    if what == "here":
        if not chute.set_here():
            return "This position now counts as the rest box, until the next restart."
        settings["chute_offset"] = round(chute.offset, 1)
        save_settings(settings)
        return f"Saved: the rest box is {chute.offset:.0f} degrees after the magnet."
    if what == "go" and value.isdecimal() and int(value) <= count(auto.double):
        if not chute.mode:
            chute.home()
        chute.go(share(int(value), auto.double))
        return f"Chute points to {box_name(int(value))}."
    if what == "jog" and abs(int(value)) <= 90:
        chute.jog(round(int(value) / 360 * STEPS_PER_REV))
        return f"Chute turned by {value} degrees."
    return None


def command(path, flap, motor, chute, frames, settings, auto):
    """Run one button press and return the text for the page."""
    name, _, arg = path.strip("/").partition("/")
    if name == "chute":
        return chute_command(arg, motor, chute, settings, auto)
    if name == "boxes":
        if auto.on.is_set():
            raise ValueError("Stop the run first")
        boxes = auto.catalog.plan(unquote(arg), auto.boxes)
        if boxes != auto.boxes:
            settings["boxes_double" if auto.double else "boxes"] = boxes
            save_settings(settings)
            auto.stale = bool(auto.history)
            log.info("Boxes: %s", [b and b["id"] for b in boxes])
        return "Boxes saved."
    if name == "layout" and arg in ("single", "double"):    # which chute and boxes are on the machine
        if auto.on.is_set():
            raise ValueError("Stop the run first")
        double = arg == "double"
        if double != auto.double:
            settings["double"] = double
            save_settings(settings)
            auto.stale = bool(auto.history)     # the box numbers mean something else now
            log.info("Layout: %d part boxes", count(double))
        return f"{count(double)} part boxes. Fit the {'narrow' if double else 'wide'} chute and the matching boxes before the next run."
    if name == "recognizer" and arg in ("local", "brickognize"):     # works during a run too, from the next part
        if arg == "local" and not recognize_local.available():
            raise ValueError("No own model on the Pi (model/model.onnx), see ml/pi/install_local.sh")
        settings["recognizer"] = arg
        save_settings(settings)
        log.info("Recognition: %s", arg)
        return "Recognition: own model." if arg == "local" else "Recognition: Brickognize."
    if name == "turn":
        auto.stop()             # otherwise automatic mode would change the speed again
        disc, _, rpm = arg.partition("/")
        if disc not in SPIN_RPM:
            return None
        motor.run({disc: float(rpm)}, "button")
        label = "Feeder" if disc == "feeder" else f"{disc.capitalize()} disc"
        return f"{label} at {motor.rpm[disc]:g} rpm." if motor.rpm[disc] else f"{label} stopped."
    if name == "spin":
        auto.stop()
        motor.run(SPIN_RPM, "button")
        return ", ".join(f"{disc} at {rpm:g} rpm" for disc, rpm in SPIN_RPM.items()).capitalize() + "."
    if name == "stop":
        auto.stop()
        motor.stop("button")
        return "Everything stopped."
    if name == "auto" and arg in ("on", "resume"):
        if not {"flat", "tilt"} <= settings.keys():
            return "Save flat and tilted first."
        if flap.us != settings["flat"]:
            flap.move(settings["flat"])
        auto.start(new=arg == "on")
        return "Run started."
    if name == "auto" and arg == "off":
        auto.stop()
        return "Run stopped."
    if name in ("by", "centre", "go"):
        motor.stop("flap moves")
    if name == "by":
        flap.move(flap.us + int(arg))
    elif name == "centre":
        flap.move(1500)
    elif name == "off":
        auto.stop()             # otherwise the next part would switch the servo on again
        flap.off()
        return "Servo off, run stopped."
    elif name == "save" and arg in ("flat", "tilt"):
        settings[arg] = flap.us
        save_settings(settings)
        return f"Saved {arg} = {flap.us} us."
    elif name == "go" and arg in ("flat", "tilt"):
        if arg not in settings:
            return f"No position saved for {arg} yet."
        flap.move(settings[arg])
    elif name == "drop":
        if not {"flat", "tilt"} <= settings.keys():
            return "Save flat and tilted first."
        motor.stop("flap moves")
        drop(flap, motor, settings, 0.7)
    elif name == "photo":
        return f"Saved photos/{save_photo(frames.next(), auto, settings).name}"
    else:
        return None
    return f"Servo at {flap.us} us."


def calibrate_white(camera, frames, settings):
    """Fix the colour gains so the white flap is neutral grey, and save them."""
    from PIL import Image
    red, blue = camera.capture_metadata()["ColourGains"]
    px = np.asarray(Image.open(io.BytesIO(frames.next())).convert("RGB").crop(FLAP)).reshape(-1, 3).astype(float)
    r, g, b = np.percentile(px, 60, axis=0)     # the bright, white part of the flap
    gains = [round(min(max(red * g / max(r, 1), 0.5), 8), 3), round(min(max(blue * g / max(b, 1), 0.5), 8), 3)]
    camera.set_controls({"AwbEnable": False, "ColourGains": tuple(gains)})
    settings["gains"] = gains
    save_settings(settings)
    log.info("White calibrated: flap was R%.0f G%.0f B%.0f, gains %s -> %s", r, g, b, (red, blue), gains)
    return f"White calibrated, colour gains {gains[0]} / {gains[1]}. Press again to refine."


def photograph_empty(frames, auto, flap, settings, lock):
    """Take the photo of the empty flap that the own model compares with, in its own thread. The flap counts as empty when
    the program starts and after "Calibrate white". If something clearly lies there, try again until it is gone."""
    from PIL import Image
    auto.empty_jpg = None

    def work():
        told = False
        while auto.empty_jpg is None:
            time.sleep(4)               # exposure and colours settle first
            try:
                with lock:              # not while the flap moves
                    if auto.on.is_set() or flap.us != settings.get("flat", 1500):
                        continue        # a run takes its own
                    jpg = frames.next()
                    if recognize_local.find_part(Image.open(io.BytesIO(jpg)).convert("RGB")) is None:
                        auto.empty_jpg = jpg
                        log.info("Photo of the empty flap taken")
                    elif not told:
                        told = True
                        log.warning("Something lies on the flap, no photo of the empty flap yet")
            except Exception:
                log.exception("No photo of the empty flap")
    threading.Thread(target=work, daemon=True).start()


def make_handler(flap, motor, chute, frames, settings, auto, lock, camera, power):
    class Handler(BaseHTTPRequestHandler):
        def reply(self, code, text, kind="text/plain"):
            body = text.encode()
            self.send_response(code)
            self.send_header("Content-Type", f"{kind}; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def reply_jpg(self, jpg, cache, kind="image/jpeg"):
            self.send_response(200)
            self.send_header("Content-Type", kind)
            self.send_header("Content-Length", str(len(jpg)))
            self.send_header("Cache-Control", cache)
            self.end_headers()
            try:
                self.wfile.write(jpg)
            except ConnectionError:
                pass

        def do_GET(self):
            if self.path == "/log":
                self.reply(200, log_tail())
            elif self.path == "/":
                self.reply(200, (HERE / "page.html").read_text(encoding="utf-8"), "text/html")
            elif self.path == "/parts":
                self.reply(200, json.dumps(auto.catalog.list()), "application/json")
            elif self.path.startswith("/photo/"):
                jpg = thumbnail(self.path.removeprefix("/photo/"))
                if jpg:
                    self.reply_jpg(jpg, "max-age=31536000, immutable")
                else:
                    self.reply(404, "Not found")
            elif self.path.startswith("/part/"):
                picture = part_picture(self.path.removeprefix("/part/"))
                if picture:
                    self.reply_jpg(picture, "max-age=86400", "image/webp")
                else:
                    self.reply(404, "Not found")
            elif self.path.startswith("/frame"):
                if busy.is_set():       # leave the Wi-Fi to the recognition, the page asks again
                    self.reply(503, "Recognising")
                    return
                # Full size only with automatic mode off, for focusing the lens.
                jpg = small(frames.next()) if auto.on.is_set() else frames.next()
                self.reply_jpg(jpg, "no-store")
            elif urlsplit(self.path).path == "/status":
                query = parse_qs(urlsplit(self.path).query)
                have = query.get("have", ["0"])[0]
                state = auto.status(query.get("run", [""])[0], int(have) if have.isdecimal() else 0)
                self.reply(200, json.dumps({
                    **state, "power": power.text,
                    "flap": {"us": flap.us, "on": flap.on, "flat": settings.get("flat"), "tilt": settings.get("tilt")}}), "application/json")
            elif self.path == "/stream":
                self.send_response(200)
                self.send_header("Content-Type", "multipart/x-mixed-replace; boundary=frame")
                self.end_headers()
                try:
                    while True:
                        jpg = frames.next()
                        self.wfile.write(b"--frame\r\nContent-Type: image/jpeg\r\nContent-Length: "
                                         + str(len(jpg)).encode() + b"\r\n\r\n" + jpg + b"\r\n")
                except (ConnectionError, TimeoutError):
                    pass        # browser closed, or the camera stopped
            else:
                self.reply(404, "Not found")

        def do_POST(self):
            log.info("Button %s", self.path)
            try:
                if self.path == "/white":
                    text = calibrate_white(camera, frames, settings)
                    photograph_empty(frames, auto, flap, settings, lock)    # the colours are different now
                elif self.path == "/awb":
                    camera.set_controls({"AwbEnable": True})
                    settings.pop("gains", None)
                    save_settings(settings)
                    photograph_empty(frames, auto, flap, settings, lock)
                    text = "Automatic white balance on."
                elif self.path == "/recognise":   # without the lock, so Servo off works meanwhile
                    photo = save_photo(frames.next(), auto, settings)
                    jpg = photo.read_bytes()
                    if recognize_local.active(settings):
                        result = recognize_local.recognize(jpg, empty=auto.empty_jpg)
                        said = "Own model: " + recognize_local.describe(result)
                    else:
                        result = recognize(jpg)
                        said = "Brickognize: " + describe(result)
                    box, why = choose(result, auto.boxes)
                    text = f"{said.rstrip('.')}. Would go to {box_name(box)}: {why}."
                    with lock:
                        if not auto.on.is_set():    # in a run the flap belongs to the run
                            command("/drop", flap, motor, chute, frames, settings, auto)
                else:
                    if self.path in ("/stop", "/auto/off", "/off"):
                        chute.abort()       # at once, the lock may be held by a move of up to 25 s
                        motor.stop("button")
                    with lock:
                        try:
                            text = command(self.path, flap, motor, chute, frames, settings, auto)
                        finally:
                            chute.allow()
            except (Aborted, ChuteError, ValueError) as e:
                log.warning("Button %s: %s", self.path, e)
                self.reply(409, str(e))
                return
            except Exception as e:
                log.exception("Button %s failed", self.path)
                self.reply(500, f"Error: {e}")
                return
            log.info("-> %s", text or "Not found")
            self.reply(200 if text else 404, text or "Not found")

        def log_message(self, *args):
            pass

    return Handler


def main():
    setup_logging()
    settings = json.loads(SETTINGS.read_text()) if SETTINGS.exists() else {}
    # The servo cannot report its position, so it is assumed to be flat. No movement at the start.
    flap = Flap(start_us=settings.get("flat", 1500))
    motor, chute, frames = Separators(), Chute(settings.get("chute_offset", 0)), Frames()
    # The NoIR camera has no IR filter: its own tuning file gets the colours much closer.
    camera = Picamera2(tuning=Picamera2.load_tuning_file("ov5647_noir.json"))
    # 1296 x 972 is the OV5647 mode that still uses the whole sensor.
    camera.configure(camera.create_video_configuration(
        main={"size": (1296, 972)}, raw={"size": (1296, 972)}, controls={"FrameRate": 10}))
    exposure = Exposure(camera)
    camera.start_recording(JpegEncoder(), FileOutput(frames))
    if "gains" in settings:     # saved by Calibrate white
        camera.set_controls({"AwbEnable": False, "ColourGains": tuple(settings["gains"])})
    lock = threading.Lock()     # one button press or automatic drop at a time
    auto = Auto(flap, motor, chute, settings, frames, lock, lambda seconds, restart=None: drop(flap, motor, settings, seconds, restart),
                lambda jpg: save_photo(jpg, auto, settings),
                Catalog(), exposure)
    photograph_empty(frames, auto, flap, settings, lock)
    power = Power()
    server = ThreadingHTTPServer(("", PORT), make_handler(flap, motor, chute, frames, settings, auto, lock, camera, power))
    server.daemon_threads = True
    power.start()
    log.info("Automatic speeds in rpm: %s", SPIN_RPM)
    log.info("Started, flap settings %s. Open http://legosorter.local:%s", settings, PORT)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        chute.abort()
        with lock:              # let a running drop finish, then allow no other
            auto.stop()
        motor.close()
        chute.close()
        flap.off()
        camera.stop_recording()
        log.info("Stopped")


if __name__ == "__main__":
    main()
