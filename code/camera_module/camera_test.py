"""Bench test for the camera module: live picture, flap and separator buttons in the browser.

    python3 camera_test.py      then open http://legosorter.local:8000

No login: anyone in the home network can open the page. Stop it with Ctrl+C.
"""
import io
import json
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from picamera2 import Picamera2
from picamera2.encoders import JpegEncoder
from picamera2.outputs import FileOutput

from auto import Auto
from flap import Flap
from recognize import describe, recognize
from separator import Separator

HERE = Path(__file__).resolve().parent
SETTINGS = HERE / "flap.json"
PHOTOS = HERE / "photos"
PORT = 8000

PAGE = """<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width"><title>Camera module test</title>
<style>*{box-sizing:border-box}
body{font:15px system-ui,sans-serif;margin:0 auto;padding:16px;max-width:1100px;color:#222;
display:grid;grid-template-columns:minmax(0,1fr) 340px;gap:20px;align-items:start}
img{display:block;width:100%;aspect-ratio:4/3;max-height:calc(100vh - 32px);object-fit:contain;background:#222;border-radius:6px}
h2{font-size:13px;font-weight:600;color:#666;margin:14px 0 6px}
#s{margin:0;padding:8px 10px;min-height:56px;background:#f3f3f3;border-radius:6px;overflow-wrap:anywhere}
div{display:flex;flex-wrap:wrap;gap:6px}
button{font:inherit;flex:1 0 auto;padding:8px 10px;border:1px solid #ccc;border-radius:6px;background:#fff;cursor:pointer}
button:hover{background:#f3f3f3}
#auto[aria-pressed=true]{background:#1a7f37;border-color:#1a7f37;color:#fff}
#t{margin:6px 0 0;min-height:40px;overflow-wrap:anywhere}
@media(max-width:700px){body{grid-template-columns:minmax(0,1fr);gap:12px;padding:12px}img{max-height:40vh}}</style>
<img src="/stream" alt="Live camera picture">
<main><p id="s" role="status">Servo is off and assumed to be flat. It moves only when you press a button.</p>
<h2>Automatic mode</h2><div><button id="auto" aria-pressed="false">Turn on</button></div>
<p id="t" role="status">Off.</p>
<h2>Camera</h2><div><button data-a="photo">Take photo</button><button data-a="recognise">Recognise part</button></div>
<h2>Flap</h2><div><button data-a="go/flat">Go flat</button><button data-a="go/tilt">Go tilted</button>
<button data-a="drop">Drop (tilt, wait, flat)</button><button data-a="off">Servo off</button></div>
<h2>Adjust flap</h2><div><button data-a="by/-50">-50</button><button data-a="by/-10">-10</button>
<button data-a="by/10">+10</button><button data-a="by/50">+50</button>
<button data-a="centre">Centre (1500)</button>
<button data-a="save/flat">Save as flat</button><button data-a="save/tilt">Save as tilted</button></div>
<h2>Separator 1</h2><div><button data-a="turn/1">1 rpm</button><button data-a="turn/2">2 rpm</button>
<button data-a="turn/4">4 rpm</button><button data-a="turn/-1">Reverse, 1 rpm</button>
<button data-a="turn/0">Stop</button></div></main>
<script>const $=i=>document.getElementById(i);
async function send(a){const s=$("s");s.textContent="Working ...";
try{const r=await fetch("/"+a,{method:"POST"});s.textContent=await r.text()}
catch(e){s.textContent="No connection to the Pi"}}
async function poll(){try{const a=await(await fetch("/status")).json();
$("auto").setAttribute("aria-pressed",a.on);$("auto").textContent=a.on?"Turn off":"Turn on";
if($("t").textContent!==a.text)$("t").textContent=a.text}
catch(e){$("t").textContent="No connection to the Pi"}}
for(const b of document.querySelectorAll("[data-a]"))b.onclick=()=>send(b.dataset.a);
$("auto").onclick=async()=>{await send($("auto").getAttribute("aria-pressed")==="true"?"auto/off":"auto/on");poll()};
(async()=>{for(;;){await poll();await new Promise(r=>setTimeout(r,700))}})()</script></html>"""


class Frames(io.BufferedIOBase):
    """Keeps the newest JPEG from the encoder."""

    def __init__(self):
        self.jpg = None
        self.new = threading.Condition()

    def writable(self):
        return True

    def write(self, data):
        with self.new:
            self.jpg = bytes(data)
            self.new.notify_all()
        return len(data)

    def next(self):
        with self.new:
            if not self.new.wait(timeout=5):
                raise TimeoutError("No camera picture for 5 s")
            return self.jpg


def save_photo(jpg):
    PHOTOS.mkdir(exist_ok=True)
    file = PHOTOS / time.strftime("%Y%m%d_%H%M%S.jpg")
    file.write_bytes(jpg)
    return file


def drop(flap, motor, settings, seconds):
    """Tilt, wait, go back to flat."""
    motor.stop()                # never motor and servo at once, both hang on the Pi's 5 V
    flap.move(settings["tilt"])
    try:
        time.sleep(seconds)
    finally:
        flap.move(settings["flat"])


def command(path, flap, motor, frames, settings, auto):
    """Run one button press and return the text for the page."""
    name, _, arg = path.strip("/").partition("/")
    if name == "turn":
        auto.stop()             # otherwise automatic mode would change the speed again
        motor.run(float(arg))
        return f"Separator at {motor.rpm:g} rpm." if motor.rpm else "Separator stopped."
    if name == "auto" and arg == "on":
        if not {"flat", "tilt"} <= settings.keys():
            return "Save flat and tilted first."
        auto.start()
        return "Automatic mode is on."
    if name == "auto" and arg == "off":
        auto.stop()
        return "Automatic mode is off."
    if name in ("by", "centre", "go"):
        motor.stop()            # never motor and servo at once, both hang on the Pi's 5 V
    if name == "by":
        flap.move(flap.us + int(arg))
    elif name == "centre":
        flap.move(1500)
    elif name == "off":
        auto.stop()             # otherwise the next part would switch the servo on again
        flap.off()
        return "Servo off, automatic mode off."
    elif name == "save" and arg in ("flat", "tilt"):
        settings[arg] = flap.us
        SETTINGS.write_text(json.dumps(settings))
        return f"Saved {arg} = {flap.us} us."
    elif name == "go" and arg in ("flat", "tilt"):
        if arg not in settings:
            return f"No position saved for {arg} yet."
        flap.move(settings[arg])
    elif name == "drop":
        if not {"flat", "tilt"} <= settings.keys():
            return "Save flat and tilted first."
        drop(flap, motor, settings, 0.7)
    elif name == "photo":
        return f"Saved photos/{save_photo(frames.next()).name}"
    else:
        return None
    return f"Servo at {flap.us} us."


def make_handler(flap, motor, frames, settings, auto, lock):
    class Handler(BaseHTTPRequestHandler):
        def reply(self, code, text, kind="text/plain"):
            body = text.encode()
            self.send_response(code)
            self.send_header("Content-Type", f"{kind}; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            if self.path == "/":
                self.reply(200, PAGE, "text/html")
            elif self.path == "/status":
                self.reply(200, json.dumps(auto.status()), "application/json")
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
            try:
                if self.path == "/recognise":   # without the lock, so Servo off works meanwhile
                    text = describe(recognize(save_photo(frames.next()).read_bytes()))
                else:
                    with lock:
                        text = command(self.path, flap, motor, frames, settings, auto)
            except Exception as e:
                self.reply(500, f"Error: {e}")
                return
            self.reply(200 if text else 404, text or "Not found")

        def log_message(self, *args):
            pass

    return Handler


def main():
    settings = json.loads(SETTINGS.read_text()) if SETTINGS.exists() else {}
    # The servo cannot report its position, so it is assumed to be flat. No movement at the start.
    flap = Flap(start_us=settings.get("flat", 1500))
    motor, frames = Separator(), Frames()
    camera = Picamera2()
    # 1296 x 972 is the OV5647 mode that still uses the whole sensor.
    camera.configure(camera.create_video_configuration(
        main={"size": (1296, 972)}, raw={"size": (1296, 972)}, controls={"FrameRate": 10}))
    camera.start_recording(JpegEncoder(), FileOutput(frames))
    lock = threading.Lock()     # one button press or automatic drop at a time
    auto = Auto(flap, motor, settings, frames, lock, lambda seconds: drop(flap, motor, settings, seconds), save_photo)
    server = ThreadingHTTPServer(("", PORT), make_handler(flap, motor, frames, settings, auto, lock))
    server.daemon_threads = True
    print(f"Open http://legosorter.local:{PORT}  (Ctrl+C to stop)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        with lock:              # let a running drop finish, then allow no other
            auto.stop()
        motor.close()
        flap.off()
        camera.stop_recording()


if __name__ == "__main__":
    main()
