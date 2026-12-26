"""Sorting run: turn the feeder and both discs until a part lands on the flap, stop them, recognise it, turn the chute, drop it, start again."""
import csv
import logging
import threading
import time
from collections import Counter
from pathlib import Path

import cv2
import numpy as np
import requests

import recognize as brickognize
import recognize_local
from boxes import DEFAULT, REST, choose, count, share, widen
from chute import Aborted, ChuteError
from recognize import FLAP, Pause, describe, recognize
from separator import CATCH_UP_AFTER, CATCH_UP_RPM, SPIN_RPM, feeder_rpm

# Measured on 2026-12-17: camera noise stays at 8 grey levels or less, a blue plate differs by about 125.
MIN_DIFF = 15       # grey levels a pixel must differ to count as changed
MIN_PIXELS = 100    # changed pixels (at half size) that count as a change, about 1.4 x 1.4 mm
# Several parts at once: what differs from the empty flap outside the frame Brickognize draws around its part.
# In the 34 photos of 2026-12-20 with a frame, one part left up to 1182 pixels (shadow), several parts 2060 or more.
# A light part next to the recognised one can be missed, beige hardly differs from the flap.
EXTRA_DIFF = 45     # grey levels
EXTRA_PIXELS = 1600 # connected pixels (at half size)
EXTRA_MARGIN = 18   # pixels (at half size) added around the frame, for the shadow
# Limit for "still the same picture" once nothing moves. In the photos of 2026-12-20 the same part or the empty flap differed by
# 80 to 147 pixels from one photo to the next, another part by 3500 or more. Saves a question to Brickognize each time.
SAME_PIXELS = 500   # about 3 x 3 mm
BOTTOM_EDGE = 12    # rows (at half size) left out at the bottom: the gap below the flap looks different when the chute turns
STILL_SECONDS = 0.5 # so long without a change = nothing moves. With 0.3, 2 of 22 parts still rolled in the photo (2026-12-20)
STILL_FRAMES = 4    # and at least so many pictures, in case the camera is slow
OPEN_SECONDS = 0.35 # how long the flap stays open. Was 0.5: in 175 parts (2026-12-21 21:00) not one needed a second try
EARLY_SECONDS = 0.7 # the discs start again when the flap starts closing. So long after it is closed the picture must show the empty flap, or they stop
LEAVE_SECONDS = 0.85    # so long after the flap closed the chute may move, the part must have left it. Was 0.4 with the slower
                        # drop (1.1 s); 0.85 keeps the same 1.5 s from the start of the tilt
OPEN_AGAIN = 1.0    # the same for the next tries, if the part did not slide off
RETRY_SECONDS = (5, 15, 60, 120, 300)   # pauses after failed requests in a row, then the run ends
FRAME_TIMEOUT = 1   # seconds without a camera picture until the discs stop, they must never turn unseen
log = logging.getLogger("auto")
BLOCKED = "A part is stuck on the flap. Take it away, then the run goes on."
IDLE_END = 60       # seconds without a part until the run ends by itself
FIRST_END = 180     # the same before the first part after a start. It takes up to about 2.5 minutes
                    # from the hopper to the flap: feeder half a turn, upper disc almost a whole one (calculated)
STALL_SECONDS = 30  # only after the first part of a run; discs turning so long without a part: maybe a jam, the discs stop and turn back a little (separator.unjam)
UNJAM_PAUSE = 2     # seconds until they go forwards again, the turn back takes 1 s
MAX_DROPS = 3       # tries to get a part off the flap
ANSWERS_LOG = Path(__file__).resolve().parent / "logs" / "answers.csv"   # first three answers of every request, kept for good
ANSWERS_LOCAL = ANSWERS_LOG.with_name("answers_local.csv")              # the same for the own model, kept apart
CLOSE_SECOND = 0.05 # second answer so close to the first gets a line in the log. Only noted, nothing decided with it yet
WAIT_HISTORY = 30   # last parts that decide where the chute waits for the next one
PLACES = 16         # waiting places to choose from: every box and halfway between two


def view(jpg):
    """The flap area as a small, smoothed grey picture, without the gap at its bottom edge."""
    grey = cv2.imdecode(np.frombuffer(jpg, np.uint8), cv2.IMREAD_REDUCED_GRAYSCALE_2)
    left, top, right, bottom = (v // 2 for v in FLAP)
    return cv2.GaussianBlur(grey[top:bottom - BOTTOM_EDGE, left:right], (5, 5), 0)


def changed_pixels(a, b):
    return np.count_nonzero(cv2.absdiff(a, b) > MIN_DIFF)


def changed(a, b):
    return changed_pixels(a, b) >= MIN_PIXELS


def same(a, b):
    """True if both pictures of a still flap show the same."""
    return changed_pixels(a, b) < SAME_PIXELS


def extra_pixels(img, empty, frame):
    """Size of the largest thing on the flap outside the frame of the recognised part."""
    mask = (cv2.absdiff(img, empty) > EXTRA_DIFF).astype(np.uint8)
    left, top, right, bottom = (int(v / 2) for v in frame)
    mask[max(0, top - EXTRA_MARGIN):bottom + EXTRA_MARGIN, max(0, left - EXTRA_MARGIN):right + EXTRA_MARGIN] = 0
    _, _, stats, _ = cv2.connectedComponentsWithStats(mask)
    return int(max(stats[1:, cv2.CC_STAT_AREA], default=0))


class Watcher:
    """Compares each picture with the last known one. No hardware in here."""

    def __init__(self, empty=None):
        self.empty = empty      # picture of the empty flap
        self.clear = False      # True once the flap is known to be empty
        self.known = None       # the picture that counts as "nothing new"
        self.start = None       # first picture of the current still period
        self.still = 0
        self.since = 0.0        # when that picture came in

    def accept(self, img):
        self.known = img.astype(np.float32)

    def feed(self, img, now):
        """Return settling, ready (first still picture), idle, moving or new (changed, and still again). now is in seconds."""
        if self.start is None or changed(img, self.start):
            self.start, self.still, self.since = img, 0, now
        else:
            self.still += 1
        done = self.still >= STILL_FRAMES and now - self.since >= STILL_SECONDS
        if self.known is None:
            if done:
                self.accept(img)
            return "ready" if done else "settling"
        if not changed(img, cv2.convertScaleAbs(self.known)):
            cv2.accumulateWeighted(img, self.known, 0.01)   # follow slow changes of the daylight
            return "idle"
        return "new" if done else "moving"


class Auto:
    """Runs the mode in its own thread. lock is the one that guards flap, chute and motor."""

    def __init__(self, flap, motor, chute, settings, frames, lock, drop, save, catalog, exposure):
        self.flap, self.motor, self.chute, self.settings, self.catalog = flap, motor, chute, settings, catalog
        self.frames, self.lock, self.drop, self.save, self.exposure = frames, lock, drop, save, exposure
        self.on = threading.Event()
        self.text = "Ready."
        self.empty_jpg = None   # newest photo of the empty flap, for the own model. Taken at the start of the program and in a run
        self.step = ""          # for the page: home, feed, look, recognise, aim, drop, blocked or ""
        self.error = ""
        self.stale = False      # the boxes were changed after this run, so it cannot go on
        self.history = []       # every sorted part of this run, newest last
        self.last_stop = None   # for the page: when and how fast a change in the picture stopped the discs
        self.seconds = 0.0      # duration of the run, without the pauses
        self.started = 0.0
        self.gaps, self.gap_seconds = 0, 0.0     # from one recognised part to the next, for the parts per minute
        self.sent = 0           # requests to Brickognize before this run
        self.run = str(time.time_ns())    # changes with every new run, so the page knows when its history is out of date
        self.ahead = None       # thread that turns the chute to the likely next box while the discs turn
        self.ahead_error = None
        self._reset()
        self._fresh()
        self.got_part = False   # no part since this start yet, so the run waits FIRST_END instead of IDLE_END
        threading.Thread(target=self._run, daemon=True).start()

    def say(self, step, text):
        if text != self.text:
            log.info("%s", text)        # only changes, so the log does not fill with repeats
        self.step, self.text = step, text

    def _reset(self, empty=None):
        self.watcher = Watcher(empty)

    def _fresh(self):
        self.drops = 0          # tries with what lies on the flap now
        self.pending = None     # dropped, but the flap has not been seen empty yet
        self.seen = 0.0         # when that part was recognised
        self.last_seen = None   # the same for the last counted part since this start
        self.last_part = time.monotonic()
        self.asked = None       # (picture, answer) of the part on the flap, so it is not asked for twice
        self.failed = 0         # requests without an answer in a row
        self.closed = 0.0       # when the flap closed after the last drop
        self.early = False      # the discs turn already, but the flap has not been seen empty yet
        self.unjammed = 0.0     # when the discs last turned back because no part came

    def start(self, new=True):
        """Start a new run, or go on with the last one. The flap must be empty."""
        if self.on.is_set():
            return
        new = new or self.stale
        if new:
            self.stale = False
            self.history, self.run, self.seconds, self.last_stop = [], str(time.time_ns()), 0.0, None
            self.gaps, self.gap_seconds = 0, 0.0
            self.sent = brickognize.sent
        log.info("New run" if new else "Run continues")
        self.started, self.error = time.monotonic(), ""
        self.say("home", "Starting. Keep the flap empty.")
        self._reset()
        self._fresh()
        self.got_part = False
        self.chute.allow()
        self.on.set()

    def stop(self, text="Stopped.", error=""):
        """Call with the lock held, then no drop can follow and the discs stay off."""
        if self.on.is_set():
            self.on.clear()
            self.motor.stop("run ends")
            if self.ahead:
                self.chute.abort()
                self.ahead.join()
                self.ahead = self.ahead_error = None
                self.chute.allow()
            self.exposure.release()
            self._count()
            self.seconds += time.monotonic() - self.started
            self.error = error
            self.say("", text)
            if error:
                log.error("%s", error)
            log.info("Run off after %.0f s: %s, %d requests to Brickognize", self.seconds, self.counts(), brickognize.sent - self.sent)

    @property
    def boxes(self):
        single = self.settings.get("boxes", DEFAULT)
        return self.settings.get("boxes_double") or widen(single) if self.double else single

    @property
    def double(self):
        """True with the narrow chute and two half boxes per window, chosen on the page."""
        return bool(self.settings.get("double"))

    def counts(self):
        """Parts per box in this run, the rest box first."""
        counts = [0] * (count(self.double) + 1)
        for part in () if self.stale else self.history:
            counts[part["bin"]] += 1
        return counts

    def per_minute(self):
        """Parts per minute from the first to the last recognised part, so without the lead-up and the wait at the end.

        After Continue run it is measured again from the first part, the pause and the new lead-up do not count. None if too short."""
        return None if self.stale or self.gap_seconds <= 20 else round(self.gaps / self.gap_seconds * 60, 1)

    def status(self, run="", have=0):
        """run and have: which run the page shows and how many of its parts it already has.

        Only the rest is sent, so the answer stays small in a long run and leaves the Wi-Fi to the recognition."""
        history = self.history
        first = have if run == self.run and have <= len(history) else 0
        on = self.on.is_set()
        return {"on": on, "step": self.step, "text": self.text, "error": self.error, "counts": self.counts(),
                "boxes": self.boxes, "double": self.double,
                "angles": [round(share(i, self.double) * 360) for i in range(count(self.double) + 1)], "stale": self.stale,
                "seconds": round(self.seconds + (time.monotonic() - self.started if on else 0)),
                "per_minute": self.per_minute(),
                "history": history[first:], "first": first, "run": self.run, "discs": self.motor.status(),
                "chute": self.chute.status(), "last_stop": self.last_stop,
                "recognizer": "local" if recognize_local.active(self.settings) else "brickognize",
                "local_ok": recognize_local.available()}

    def _is_flat(self):
        return self.flap.us == self.settings["flat"]

    def _count(self):
        """Put the dropped part on the list, once the flap is seen empty or the run ends."""
        part, self.pending = self.pending, None
        if part is None:
            return
        self.history = self.history + [part]
        self.got_part = True
        if self.last_seen is not None:
            self.gaps += 1
            self.gap_seconds += self.seen - self.last_seen
        self.last_seen = self.seen
        self.catalog.add(self.run, part)

    def _spin(self, catch_up=False):
        """Turn the feeder and both discs, unless the mode was switched off or the flap moved meanwhile.

        catch_up: no part for a while, the upper disc and the feeder go faster (back to normal when the discs stop for the next part)."""
        speeds = {**SPIN_RPM, "feeder": feeder_rpm(CATCH_UP_RPM), "upper": CATCH_UP_RPM} if catch_up else SPIN_RPM
        with self.lock:
            if self.on.is_set() and self._is_flat() and self.motor.rpm != speeds:
                self.motor.run(speeds, f"no part for {CATCH_UP_AFTER} s, catching up" if catch_up else "flap is clear")

    def _run(self):
        while True:
            self.on.wait()
            try:
                if not self.chute.mode:
                    self._halt("chute position unknown")
                    with self.lock:
                        self._chute_ready()
                    if not self.chute.mode:
                        self._home()
                self._step()
            except TimeoutError as e:       # no camera picture, frames.next() has waited already
                self._halt("no camera picture")
                self.say("blocked", f"{e}. Waiting for the camera.")
            except Aborted:                 # Stop was pressed, its button is about to switch the mode off
                time.sleep(0.05)
            except ChuteError as e:
                with self.lock:
                    self.stop("Stopped by an error.", str(e))
            except Exception as e:
                log.exception("Run stopped by an error")
                with self.lock:
                    self.stop("Stopped by an error.", str(e))

    def _home(self):
        with self.lock:
            if self.on.is_set():
                self.say("home", "Looking for the start position of the chute.")
                self.chute.home()

    def _waiting_place(self):
        """Where the chute waits for the next part: the place from which the move to the next box takes the least time on
        average, after the boxes of the last parts. It may lie between two boxes. The rest box until there are a few parts.

        Before 2026-12-21 it waited at the box most of the last parts went to: mostly the rest box, so the
        63 % chosen parts needed a move each (1.0 s of standstill per part on average)."""
        if len(self.history) < 5:
            return share(REST, self.double)
        counts = Counter(part["bin"] for part in self.history[-WAIT_HISTORY:])
        places = sorted({i / PLACES for i in range(PLACES)} | {share(box, self.double) for box in counts})

        parts = sum(counts.values())

        def cost(place):
            """Mean seconds per part, in steps of 0.05 s so that a tiny difference does not move the chute: then it stays."""
            mean = sum(n * self.chute.estimate(share(box, self.double), place) for box, n in counts.items()) / parts
            return round(mean / 0.05), place != self.chute.target
        return min(places, key=cost)

    def _chute_ahead(self):
        """Turn the chute to its waiting place in its own thread, so the flap is still watched and the discs can stop at once."""
        share = self._waiting_place()
        if self.ahead or not self.chute.mode or self.chute.target == share:
            return

        def work():
            try:
                time.sleep(max(0, self.closed + LEAVE_SECONDS - time.monotonic()))
                self.chute.go(share, check=True)
            except Aborted:         # also Interrupted: a part came first
                pass
            except Exception as e:
                self.ahead_error = e
        with self.lock:
            if self.on.is_set():
                self.ahead = threading.Thread(target=work, daemon=True)
                self.ahead.start()

    def _chute_ready(self, interrupt=False):
        """Wait until the chute has arrived. Call with the lock held, before anything else moves it.

        interrupt: a part waits, so a move to the likely box stops early, unless it is turning back."""
        if self.ahead:
            if interrupt:
                self.chute.interrupt()
            self.ahead.join()
            self.chute.allow()
            error, self.ahead, self.ahead_error = self.ahead_error, None, None
            if error:
                raise error

    def _halt(self, reason, part=False):
        """Stop the discs, but leave them alone if the mode is off and the buttons are in charge.

        part: something came, so the lower disc backs off and the feeder may turn back against jams. Both end by themselves.
        Return True if the upper or lower disc was turning towards the outlet."""
        with self.lock:
            turning = self.on.is_set() and any(self.motor.rpm[disc] > 0 for disc in ("upper", "lower"))
            if turning:
                if part:
                    self.motor.wait(reason)
                    self.motor.back_off()
                else:
                    self.motor.stop(reason)
            return turning

    def _unjam(self):
        """No part for a long time: stop and turn the upper and lower disc back a little. Return True if done."""
        with self.lock:
            if not (self.on.is_set() and self._is_flat()):
                return False
            self.unjammed = time.monotonic()
            log.info("No part for %d s, turning the discs back", STALL_SECONDS)
            self.motor.unjam(f"no part for {STALL_SECONDS} s")
            self.say("feed", "No part for a while, turning the discs back.")
            return True

    def _step(self):
        """Look at one picture. The discs turn only while the flap is known to be clear."""
        watcher = self.watcher
        jpg = self.frames.next(FRAME_TIMEOUT)
        arrived = self.frames.arrived
        if not self.on.is_set():
            return
        if not self._is_flat():
            self._halt("flap is not flat")
            self._reset()
            self.say("blocked", "Paused until the flap is flat.")
            return
        img = view(jpg)
        if self.early:      # before the watcher sees the picture, or it would take a stuck part for the empty flap
            if not changed(img, watcher.empty):     # it looks like the empty flap, no need to wait until it is still
                self.early = False
                watcher.accept(img)
                self._clear(watcher, img, jpg)
                return
            if time.monotonic() - self.closed < EARLY_SECONDS:
                return
            self.early = False
        state = watcher.feed(img, arrived)
        if state != "idle" and self._halt("change on the flap", part=True):
            ms = round((time.monotonic() - arrived) * 1000)
            self.exposure.freeze()
            self.last_stop = {"time": time.strftime("%H:%M:%S"), "ms": ms}
            # A false alarm (light, shadow) often has only a few more pixels than the limit.
            log.info("Discs stopped %d ms after the picture arrived, %d pixels changed (limit %d), state %s",
                     ms, changed_pixels(img, cv2.convertScaleAbs(watcher.known) if watcher.known is not None else watcher.empty), MIN_PIXELS, state)
        if state == "settling":
            self.say("look", "Checking that the flap is empty.")
        elif state == "ready":
            if watcher.empty is None or same(img, watcher.empty):
                self._clear(watcher, img, jpg)
            else:   # a part left over, or only the light changed: let recognition decide
                watcher.known = None    # so the next picture is "ready" again if this try fails
                self._handle(watcher, jpg, img)
        elif state == "moving":
            self.say("look", "Something moves, waiting until it lies still.")
        elif state == "new" and same(img, watcher.empty):    # the part was taken away, or it was only a shadow
            log.info("Flap is empty again")
            self.pending = None
            watcher.accept(img)
            self._clear(watcher, img, jpg)
        elif state == "new":
            self.drops = 0
            self._handle(watcher, jpg, img)
        elif watcher.clear:
            watcher.empty = cv2.convertScaleAbs(watcher.known)      # follow slow changes of the daylight
            limit = IDLE_END if self.got_part else FIRST_END
            if time.monotonic() - self.last_part > limit:
                with self.lock:
                    self.stop(f"Finished: no part for {limit} s.")
                return
            now = time.monotonic()
            if now - self.unjammed < UNJAM_PAUSE:
                return
            if self.got_part and now - max(self.last_part, self.unjammed) > STALL_SECONDS and self._unjam():
                return
            self.say("feed", "Waiting for the next part.")
            self._spin(catch_up=self.got_part and now - max(self.last_part, self.unjammed) > CATCH_UP_AFTER)

    def _clear(self, watcher, img, jpg):
        """The flap is empty: the last drop worked."""
        self._count()
        self.exposure.release()
        watcher.empty, watcher.clear, self.empty_jpg = img, True, jpg
        self.drops, self.last_part, self.asked = 0, time.monotonic(), None
        self._chute_ahead()

    def _wait_after_failure(self):
        """Wait longer after each failed request in a row, then give up. Stop ends the wait."""
        if self.failed >= len(RETRY_SECONDS):
            with self.lock:
                self.stop("Stopped by an error.", "Brickognize did not answer several times. Check the Wi-Fi and try again later.")
            return
        pause = RETRY_SECONDS[self.failed]
        self.failed += 1
        self.say("recognise", f"No answer from Brickognize, trying again in {pause} s. Check the Wi-Fi.")
        end = time.monotonic() + pause
        while self.on.is_set() and time.monotonic() < end:
            time.sleep(0.1)

    def _note_answer(self, photo, top, box, why, local=False):
        """Keep the first three answers of a request with the box chosen, for good: the hourly log is gone too soon.

        Shows later how often the second answer was close to the first and would have meant another box.
        Answers of the own model go to answers_local.csv, so answers.csv stays Brickognize only."""
        if top is None:
            return
        if len(top) > 1 and top[0][1] - top[1][1] < CLOSE_SECOND:
            log.info("Second answer close to the first: %s", ", ".join(f"{part} {score:.0%}" for part, score in top))
        path = ANSWERS_LOCAL if local else ANSWERS_LOG
        try:
            path.parent.mkdir(exist_ok=True)
            new = not path.exists()
            with path.open("a", newline="", encoding="utf-8") as f:
                out = csv.writer(f)
                if new:
                    out.writerow(["run", "time", "photo", "box", "why", "id1", "score1", "id2", "score2", "id3", "score3"])
                answers = [value for part, score in top for value in (part, round(score, 3))]
                out.writerow([self.run, time.strftime("%H:%M:%S"), photo.name, "" if box is None else box, why, *answers])
        except OSError:                 # a full card must not stop the run
            log.exception("Could not write %s", path.name)

    def _handle(self, watcher, jpg, img):
        if self.drops >= MAX_DROPS:
            log.warning("Still on the flap after %d tries", self.drops)
            self.drops, self.pending = 0, None
            watcher.accept(img)         # goes on when the picture changes
            watcher.clear = False
            self.say("blocked", BLOCKED)
            return
        top = None                      # first three answers of a new request, for logs/answers.csv
        if self.asked and same(img, self.asked[0]):
            _, photo, result, local = self.asked
            log.info("Same picture as before, not asking again%s: %s", " (own model)" if local else "",
                     (recognize_local.describe if local else describe)(result))
        else:
            local = recognize_local.active(self.settings)   # chosen on the page: own model or Brickognize
            self.say("recognise", "Recognising the part (own model)." if local else "Asking Brickognize which part this is.")
            photo = self.save(jpg)
            t0 = time.monotonic()
            try:
                top = []
                if local:
                    result = recognize_local.recognize(jpg, top, empty=self.empty_jpg)
                else:
                    result = recognize(jpg, top)
            except Exception as e:
                if isinstance(e, (requests.RequestException, Pause)):   # no internet or too slow: one line is enough
                    log.warning("No answer for %s after %.1f s: %s", photo.name, time.monotonic() - t0, e)
                else:
                    log.exception("Recognition of %s failed", photo.name)
                self._wait_after_failure()
                return
            self.asked, self.failed = (img, photo, result, local), 0
            log.info("Recognised %s in %.1f s%s: %s", photo.name, time.monotonic() - t0, " (own model)" if local else "",
                     (recognize_local.describe if local else describe)(result))
        if result is None and self.drops:
            # The flap was opened and still nothing is recognised, so only the light changed (sun, shadow).
            # Take this picture as the new empty flap, otherwise the discs would never start again.
            log.info("No part found, taking this picture as the new empty flap")
            self._note_answer(photo, top, None, "empty flap", local)
            if self.pending and not self.pending["id"]:
                self.pending = None     # it never was a part
            watcher.accept(img)
            self._clear(watcher, img, jpg)
            return
        seen = time.monotonic()
        box, why = choose(result, self.boxes)
        part, name, score, frame = result or ("", "Not recognised", 0, None)
        if frame and watcher.empty is not None:
            extra = extra_pixels(img, watcher.empty, frame)
            if extra >= EXTRA_PIXELS:
                box, why = REST, "several parts at once"
            log.info("%d pixels outside the frame of the part (limit %d)", extra, EXTRA_PIXELS)
        self._note_answer(photo, top, box, why, local)
        with self.lock:
            if not self.on.is_set() or not self._is_flat():
                return
            self.say("aim", f"{name}: turning the chute.")
            self._chute_ready(interrupt=True)
            self.chute.go(share(box, self.double))
            # Meanwhile a hand or a second part may be in the picture. Then look again.
            now = view(self.frames.next())
            if not same(now, img):
                log.info("Not dropped, the picture changed meanwhile by %d pixels (limit %d)", changed_pixels(now, img), SAME_PIXELS)
                return
            self.say("drop", f"{name}: dropping.")
            early = not self.drops and watcher.empty is not None
            restart = (lambda: self.on.is_set() and self.motor.run(SPIN_RPM, "flap closes")) if early else None
            self.drop(OPEN_AGAIN if self.drops else OPEN_SECONDS, restart)
            self.closed = time.monotonic()
            self.early = early and self.on.is_set()
        if self.pending and self.pending["id"] != part:
            self._count()               # the one before is gone, this is another part
        if not self.pending:            # not for another try with the same part
            self.seen = seen
        self.pending = {"time": time.strftime("%H:%M:%S"), "id": part, "name": name, "score": round(score, 3),
                        "bin": box, "why": why, "photo": photo.name, "local": local}
        self.drops += 1
        self._reset(watcher.empty)      # the discs start again when the flap looks like this
