"""The feeder disc and both separator discs (28BYJ-48 with ULN2003 driver), stepped directly by the Pi.

Parts go from the feeder to the upper disc to the lower disc to the flap.

Try them on their own, speed in rpm, positive = towards the outlet, negative = backwards:
    python3 separator.py feeder 1
    python3 separator.py upper 1
    python3 separator.py lower 4
    python3 separator.py all
"""
import logging
import sys
import threading
import time

import lgpio

# IN1..IN4 as GPIO numbers
PINS = {
    "feeder": (23, 24, 25, 12), # header pins 16, 18, 22, 32
    "upper": (9, 11, 13, 19),   # header pins 21, 23, 33, 35
    "lower": (17, 27, 22, 10),  # header pins 11, 13, 15, 19
}
# Makes positive rpm turn towards the outlet. Upper and lower are confirmed on the real machine.
# The feeder must turn clockwise, seen from the hopper. With 1 it turned the other way (2026-12-20).
DIRECTION = {"feeder": -1, "upper": -1, "lower": -1}

# Speeds for separating. The rim (r 85 mm) moves 8.9 mm/s per rpm.
# Parts that touch on the upper disc are pulled apart on the lower one: gap = (ratio - 1) x part length.
# The gap must be longer than the way the lower disc still turns after a part was seen, about 0.5 s (estimate).
# Worst case, two 8 mm parts (1 x 1) at 1.2 : 7 rpm: gap 39 mm, way 31 mm. At 1 : 5 it was 32 mm and 22 mm,
# with 3 of 19 landings having two parts (2026-12-20).
# The feeder has 8 pockets. At 0.5 rpm and 15 degrees back every 90 it brought about 3 parts per minute of turning (2026-12-20).
# It also goes on while the other discs wait for the flap, but by one pocket at most: two pockets must never be emptied onto the
# same spot of the upper disc. 0 = run without the feeder.
SPIN_RPM = {"feeder": 0.9, "upper": 1.2, "lower": 7}
BACK_OFF = 10               # degrees the lower disc turns back after a part was seen, pulls the next one away from the edge
# Against jams the feeder turns back now and then and quickly forwards again, so it loses only about 5 s and no pocket.
# If possible it does this while the other discs wait anyway. The Pi cannot notice a blocked motor, so it does this always.
SHAKE_AFTER = 90            # degrees forwards, from then on it uses the next wait
SHAKE_LATEST = 180          # degrees forwards, then it does not wait any longer
SHAKE_BACK = 45             # degrees back. 15 was not enough, pins stuck end-first in a pocket were carried up as a bundle
SHAKE_RPM = 3
FEED_ON = 45                # degrees the feeder goes on while the other discs wait, one pocket

STEPS_PER_REV = 4096        # half-steps, nominal
MAX_RPM = 10
# IN1..IN4 as bits 0..3, half-step sequence
SEQ = (0b0001, 0b0011, 0b0010, 0b0110, 0b0100, 0b1100, 0b1000, 0b1001)
log = logging.getLogger("discs")


def steps(degrees):
    return round(degrees / 360 * STEPS_PER_REV)


class Disc:
    def __init__(self, name):
        self.name, self.leader, self.direction = name, PINS[name][0], DIRECTION[name]
        self.rpm = 0
        self.left = None        # steps until it stops by itself, None = turns on
        self.ahead = 0          # feeder: steps forwards since it last turned back
        self.back = 0           # feeder: steps it still has to turn back
        self.again = 0          # feeder: steps it then still has to turn quickly forwards
        self.phase = 0
        self.due = 0.0          # when the next step is due
        self.steps = 0          # since the last change of speed
        self.since = 0.0        # time of the last change of speed
        self.late = 0.0         # longest delay of a step since then, seconds

    def measured(self, now):
        """Speed from the steps really sent. It cannot see a motor that is blocked or unplugged."""
        seconds = now - self.since
        return self.steps * 60 / STEPS_PER_REV / seconds if self.rpm and seconds > 0 else 0

    def describe(self, now):
        return (f"{self.name} {self.rpm:g} rpm (measured {self.measured(now):.2f}, "
                f"{self.steps} steps, latest step {self.late * 1000:.0f} ms late)")


class Separators:
    """One thread steps all discs, so one call starts or stops them together."""

    def __init__(self):
        self.chip = lgpio.gpiochip_open(0)
        self.discs = {name: Disc(name) for name in PINS}
        for pins in PINS.values():
            lgpio.group_claim_output(self.chip, list(pins), [0, 0, 0, 0])
        self.error = ""
        self._changed = threading.Condition()
        self._closing = False
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()

    @property
    def rpm(self):
        return {name: disc.rpm for name, disc in self.discs.items()}

    def run(self, speeds, reason=""):
        """speeds: {"feeder": rpm, "upper": rpm, "lower": rpm}. A disc that is not named keeps its speed, 0 switches its coils off."""
        before, after = [], []
        with self._changed:
            now = time.monotonic()
            for name, rpm in speeds.items():
                disc, rpm = self.discs[name], max(-MAX_RPM, min(MAX_RPM, rpm))
                disc.left = None
                if rpm == disc.rpm:
                    continue
                if disc.rpm:
                    before.append(f"{disc.describe(now)} for {now - disc.since:.1f} s")
                disc.rpm = rpm
                disc.due = disc.since = now
                disc.steps, disc.late = 0, 0.0
                if rpm == 0:    # here, not in the thread, so the current is off on return
                    lgpio.group_write(self.chip, disc.leader, 0)
                after.append(f"{name} {rpm:g} rpm")
            if any(speeds.values()):
                self.error = ""
            self._changed.notify()
        if after:               # after the lock, so writing the log never delays a stop
            log.info("Set %s%s%s", ", ".join(after), f" [{reason}]" if reason else "",
                     f". Before: {'; '.join(before)}" if before else "")

    def stop(self, reason=""):
        """Stop all discs. All coils are off when this returns."""
        self.run(dict.fromkeys(self.discs, 0), reason)

    def wait(self, reason=""):
        """Stop the upper and lower disc. The feeder goes on by one pocket at most and uses the time to turn back."""
        with self._changed:
            self.run({"upper": 0, "lower": 0}, reason)
            feeder = self.discs["feeder"]
            if feeder.rpm > 0:
                feeder.left = steps(FEED_ON)
                if feeder.ahead >= steps(SHAKE_AFTER):
                    self._shake(feeder)

    def back_off(self):
        """Turn the lower disc back a little. Returns at once, the disc stops by itself."""
        with self._changed:
            self.run({"lower": -SPIN_RPM["lower"]}, "back off")
            self.discs["lower"].left = steps(BACK_OFF)

    def status(self):
        with self._changed:
            now = time.monotonic()
            return {"error": self.error, **{name: {"rpm": disc.rpm, "measured": round(disc.measured(now), 2)}
                                            for name, disc in self.discs.items()}}

    def _run(self):
        while True:
            try:
                with self._changed:
                    if self._closing:
                        return
                    turning = [disc for disc in self.discs.values() if disc.rpm]
                    if not turning:
                        self._changed.wait()
                        continue
                    for disc in turning:
                        self._step(disc)
                    self._changed.wait(max(0, min(disc.due for disc in turning) - time.monotonic()))
            except Exception as e:
                log.exception("Stepping failed, all discs are stopped")
                with self._changed:
                    self.error = str(e)
                    for disc in self.discs.values():
                        disc.rpm = 0
                        try:
                            lgpio.group_write(self.chip, disc.leader, 0)
                        except Exception:
                            log.exception("Could not switch off the %s disc", disc.name)

    def _step(self, disc):
        now = time.monotonic()
        if now < disc.due:
            return
        disc.late = max(disc.late, now - disc.due)
        rpm, shaking = self._speed(disc)
        disc.phase = (disc.phase + (disc.direction if rpm > 0 else -disc.direction)) % 8
        lgpio.group_write(self.chip, disc.leader, SEQ[disc.phase])
        disc.steps += 1
        # Count from now on, so a late step is never followed by fast ones.
        disc.due = now + 60 / (abs(rpm) * STEPS_PER_REV)
        if disc.left is not None and not shaking:
            disc.left -= 1
            if disc.left <= 0:
                disc.rpm, disc.left = 0, None
                lgpio.group_write(self.chip, disc.leader, 0)

    @staticmethod
    def _shake(disc):
        disc.ahead, disc.back, disc.again = 0, steps(SHAKE_BACK), steps(SHAKE_BACK)

    def _speed(self, disc):
        """Speed for the next step, and whether it belongs to turning back. disc.rpm stays the speed that was asked for."""
        if disc.name != "feeder" or disc.rpm < 0:
            return disc.rpm, False
        if disc.back:
            disc.back -= 1
            return -SHAKE_RPM, True
        if disc.again:
            disc.again -= 1
            return SHAKE_RPM, True
        disc.ahead += 1
        if disc.ahead >= steps(SHAKE_LATEST):
            self._shake(disc)
        return disc.rpm, False

    def close(self):
        self.stop("program ends")
        with self._changed:
            self._closing = True
            self._changed.notify()
        self._thread.join()
        lgpio.gpiochip_close(self.chip)


if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "all"
    if which not in (*PINS, "all"):
        sys.exit("Use: python3 separator.py feeder|upper|lower|all [rpm]")
    names = PINS if which == "all" else [which]
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    motors = Separators()
    motors.run({name: float(sys.argv[2]) if len(sys.argv) > 2 else SPIN_RPM[name] for name in names})
    print("Ctrl+C to stop.")
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        pass
    finally:
        motors.close()
