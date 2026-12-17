"""Automatic mode: turn the disc until a part lands on the flap, stop, recognise it, drop it, start again."""
import threading
import time

import cv2
import numpy as np

from recognize import FLAP, MIN_SCORE, describe, recognize

# Measured on 2026-12-17: camera noise stays at 8 grey levels or less, a blue plate differs by about 125.
MIN_DIFF = 15       # grey levels a pixel must differ to count as changed
MIN_PIXELS = 100    # changed pixels (at half size) that count as a change, about 1.4 x 1.4 mm
STILL_FRAMES = 8    # so many pictures without a change = nothing moves, about 1 s
OPEN_SECONDS = 1.0
RETRY_SECONDS = 5   # pause after a failed request
SPIN_RPM = 1        # speed of the separator disc while waiting for a part
BLOCKED = "Disc stopped, the flap is not clear. Take the part away."


def view(jpg):
    """The flap area as a small, smoothed grey picture."""
    grey = cv2.imdecode(np.frombuffer(jpg, np.uint8), cv2.IMREAD_REDUCED_GRAYSCALE_2)
    left, top, right, bottom = (v // 2 for v in FLAP)
    return cv2.GaussianBlur(grey[top:bottom, left:right], (5, 5), 0)


def changed(a, b):
    return np.count_nonzero(cv2.absdiff(a, b) > MIN_DIFF) >= MIN_PIXELS


class Watcher:
    """Compares each picture with the last known one. No hardware in here."""

    def __init__(self, empty=None):
        self.empty = empty      # picture of the empty flap
        self.clear = False      # True once the flap is known to be empty
        self.known = None       # the picture that counts as "nothing new"
        self.start = None       # first picture of the current still period
        self.still = 0

    def accept(self, img):
        self.known = img.astype(np.float32)

    def feed(self, img):
        """Return settling, ready (first still picture), idle, moving or new (changed, and still again)."""
        if self.start is None or changed(img, self.start):
            self.start, self.still = img, 0
        else:
            self.still += 1
        done = self.still >= STILL_FRAMES
        if self.known is None:
            if done:
                self.accept(img)
            return "ready" if done else "settling"
        if not changed(img, cv2.convertScaleAbs(self.known)):
            cv2.accumulateWeighted(img, self.known, 0.02)   # follow slow changes of the daylight
            return "idle"
        return "new" if done else "moving"


class Auto:
    """Runs the mode in its own thread. lock is the one that guards flap and motor."""

    def __init__(self, flap, motor, settings, frames, lock, drop, save):
        self.flap, self.motor, self.settings, self.frames, self.lock = flap, motor, settings, frames, lock
        self.drop, self.save = drop, save
        self.on = threading.Event()
        self.text = ""
        self.last = ""          # result of the last part
        self._reset()
        threading.Thread(target=self._run, daemon=True).start()

    def _reset(self, empty=None):
        self.watcher = Watcher(empty)

    def start(self):
        if not self.on.is_set():
            self.last, self.text = "", "Starting. Keep the flap empty."
            self._reset()
            self.on.set()

    def stop(self):
        """Call with the lock held, then no drop can follow and the disc stays off."""
        if self.on.is_set():
            self.on.clear()
            self.motor.stop()

    def status(self):
        on = self.on.is_set()
        if not on:
            return {"on": on, "text": self.text if self.text.startswith("Stopped") else "Off."}
        return {"on": on, "text": f"{self.last} {self.text}".strip()}

    def _is_flat(self):
        return self.flap.us == self.settings["flat"]

    def _spin(self):
        """Turn the disc, unless the mode was switched off or the flap moved meanwhile."""
        with self.lock:
            if self.on.is_set() and self._is_flat() and self.motor.rpm != SPIN_RPM:
                self.motor.run(SPIN_RPM)

    def _run(self):
        while True:
            self.on.wait()
            try:
                self._step()
            except TimeoutError as e:       # no camera picture, frames.next() has waited already
                self._halt()
                self.text = f"{e}."
            except Exception as e:
                self._halt()
                self.text = f"Stopped by an error: {e}"
                self.on.clear()
                continue
            if not self.on.is_set():
                self.last = self.text = ""

    def _halt(self):
        """Stop the disc, but leave it alone if the mode is off and the buttons are in charge."""
        with self.lock:
            if self.on.is_set():
                self.motor.stop()

    def _step(self):
        """Look at one picture. The disc turns only while the flap is known to be clear."""
        watcher = self.watcher
        jpg = self.frames.next()
        if not self._is_flat():
            self._halt()
            self._reset()
            self.text = "Paused until the flap is flat."
            return
        img = view(jpg)
        state = watcher.feed(img)
        if state != "idle":
            self._halt()
        if state == "settling":
            self.text = "Checking the flap." if watcher.empty is not None else "Taking a picture of the empty flap."
        elif state == "ready":
            watcher.clear = watcher.empty is None or not changed(img, watcher.empty)
            if watcher.clear:
                watcher.empty = img
            else:
                self.text = BLOCKED
        elif state == "moving":
            self.text = "Something moves, waiting until it is still."
        elif state == "new" and not changed(img, watcher.empty):    # the part was taken away
            watcher.accept(img)
            watcher.clear = True
            self.last = ""
        elif state == "new":
            self._handle(watcher, jpg, img)
        elif watcher.clear:
            watcher.empty = cv2.convertScaleAbs(watcher.known)      # follow slow changes of the daylight
            self.text = "Disc turns, waiting for a part."
            self._spin()
        else:
            self.text = BLOCKED

    def _handle(self, watcher, jpg, img):
        self.last, self.text = "", "Recognising the part."
        self.save(jpg)
        try:
            result = recognize(jpg)
        except Exception as e:
            self.text = f"Recognition failed, trying again: {e}"
            time.sleep(RETRY_SECONDS)
            return
        if result is None or result[2] < MIN_SCORE:
            watcher.accept(img)
            watcher.clear = False
            self.last = describe(result).rstrip(".") + "."
            self.text = BLOCKED
            return
        with self.lock:
            # Meanwhile the mode may be off, the flap moved, or a hand or second part in the picture.
            if not self.on.is_set() or not self._is_flat() or changed(view(self.frames.next()), img):
                return
            self.text = "Dropping."
            self.drop(OPEN_SECONDS)
        self.last, self.text = f"Dropped: {describe(result)}.", ""
        self._reset(watcher.empty)  # the disc starts again when the flap looks like this
