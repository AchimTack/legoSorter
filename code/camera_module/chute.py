"""The turning chute of the sorter module (28BYJ-48 with ULN2003 driver) and its Hall sensor (A3144).

Position 0 is where the sensor sees the magnet. The rest box is offset degrees further, set once from the page.
It takes the shorter way. After a move backwards it ends with a short piece forwards, so the play of the gear is always on the
same side. Each time it passes the magnet it checks its position, and corrects it when going forwards. If it has not passed the
magnet for CHECK_EVERY moves, it takes the way past it. Without a working sensor the position can be set by hand, then it
never crosses position 0, so that a small error per turn does not add up.

Only one thread may move it at a time. abort() may be called from any thread.
"""
import logging
import threading
import time

import lgpio

from sorter_test import HALL, PINS, SEQ, STEPS_PER_REV

RPM = 14                    # full speed. On 2026-12-20, 24 moves each at 10, 12, 14 and 16 lost no steps (empty chute). Go back if it does
START_RPM = 4               # speed at the start and end of a move
RAMP = 150                  # steps from one to the other, 13 degrees
SAME = 5                    # so many equal readings count as a change of the sensor
TOLERANCE = 80              # steps (7 degrees) the magnet may be off before it counts as lost steps
PLAY = 57                   # steps (5 degrees) it goes too far when turning backwards, then forwards again. Estimate
CHECK_EVERY = 8             # moves without passing the magnet until it makes a detour to it
log = logging.getLogger("chute")


class ChuteError(Exception):
    pass


class Aborted(Exception):
    pass


class Chute:
    def __init__(self, offset=0):
        self.offset = offset        # degrees from the magnet to the middle of the rest box
        self.chip = lgpio.gpiochip_open(0)
        lgpio.gpio_claim_input(self.chip, HALL, lgpio.SET_PULL_UP)
        lgpio.group_claim_output(self.chip, list(PINS), [0, 0, 0, 0])
        self._abort = threading.Event()
        self.mode = ""              # "" = position unknown, "sensor" or "hand"
        self.pos = 0                # steps forwards from position 0
        self.rev = STEPS_PER_REV    # steps per turn, measured when homing
        self.width = 0              # steps during which the sensor sees the magnet
        self.target = None          # share of a turn it was last sent to
        self.unchecked = 0          # moves since it last passed the magnet
        self.moving = False
        self._phase = 0
        self._done = 0              # steps since the start of this move
        self._due = 0.0
        self._magnet, self._count = self.read(), 0

    def read(self):
        """True while the magnet is at the sensor."""
        return lgpio.gpio_read(self.chip, HALL) == 0

    def status(self):
        return {"mode": self.mode, "angle": round(self.pos / self.rev * 360 - self._shift()) % 360, "offset": round(self.offset), "moving": self.moving,
                "magnet": self.read()}

    def _shift(self):
        """By hand, position 0 is the rest box itself."""
        return self.offset if self.mode == "sensor" else 0

    def _goal(self, share):
        return round((share + self._shift() / 360) * self.rev)

    def abort(self):
        self._abort.set()

    def allow(self):
        """Permit moves again after abort()."""
        self._abort.clear()

    def _step(self, direction, left=RAMP):
        """One step, left = steps still to go. Returns "on" or "off" when the magnet appeared or went away."""
        if self._abort.is_set():
            raise Aborted("Chute stopped")
        # Count from the real time of the last step, so a late step is never followed by fast ones.
        time.sleep(max(0, self._due - time.monotonic()))
        rpm = START_RPM + (RPM - START_RPM) * max(0, min(self._done, left, RAMP)) / RAMP
        self._phase = (self._phase + direction) % 8
        lgpio.group_write(self.chip, PINS[0], SEQ[self._phase])
        self._due = time.monotonic() + 60 / (rpm * STEPS_PER_REV)
        self._done += 1
        self.pos += direction
        now = self.read()
        self._count = self._count + 1 if now != self._magnet else 0
        if self._count < SAME:
            return ""
        self._magnet, self._count = now, 0
        return "on" if now else "off"

    def _coils(self, work):
        """Run a movement, then switch the coils off so the motor stays cool."""
        self.moving, self._done = True, 0
        try:
            time.sleep(0.05)
            work()
            time.sleep(0.1)         # hold it until it stands still
        finally:
            lgpio.group_write(self.chip, PINS[0], 0)
            self.moving = False

    def _until(self, edge, limit):
        start = self.pos
        while self.pos - start < limit:
            if self._step(1) == edge:
                return self.pos
        self.mode = ""
        stuck = "always" if self._magnet else "never"
        raise ChuteError(f"The chute is blocked or the Hall sensor does not work: it {stuck} sees the magnet during a full turn")

    def home(self):
        """Find the magnet and measure one turn. Takes up to about 15 s."""
        def work():
            self.mode, self.target = "", None
            self._magnet, self._count = self.read(), 0
            limit = round(STEPS_PER_REV * 1.2)
            if self._magnet:        # start outside, so the whole window is seen
                self._until("off", limit)
            first = self._until("on", limit)
            width = self._until("off", limit) - first
            rev = self._until("on", limit) - first
            if not 0.95 * STEPS_PER_REV < rev < 1.05 * STEPS_PER_REV:
                raise ChuteError(f"One turn measured as {rev} steps instead of about {STEPS_PER_REV}, the chute may be stuck")
            self.rev, self.width = rev, width
            self.pos = -(width // 2)
            self.mode, self.unchecked = "sensor", 0
            log.info("Homed: %d steps per turn, magnet seen for %d steps", rev, width)
            self._travel(self._goal(0))
            self.target = 0
        self._coils(work)

    def set_here(self):
        """Use the present position as the rest box. Returns True if the sensor knows it, then it can be kept for good."""
        if self.mode == "sensor":
            self.offset = (self.pos / self.rev * 360 + 180) % 360 - 180
            self.target = 0
            log.info("Rest box is %.1f degrees after the magnet", self.offset)
            return True
        self.pos, self.rev, self.mode, self.target = 0, STEPS_PER_REV, "hand", 0
        log.info("Position set by hand")
        return False

    def jog(self, steps):
        """Turn by hand from the page. The position stays known."""
        def work():
            self.target = None
            for left in range(abs(steps), 0, -1):
                self._step(1 if steps > 0 else -1, left)
        self._coils(work)

    def go(self, share):
        """Turn to a share of a full turn from the rest box, for example 0.5 for the box opposite."""
        if not self.mode:
            raise ChuteError("Chute position unknown, home it first")
        if self.target == share:
            return
        def work():
            self.target = None
            self._travel(self._goal(share))
            self.target = share
        t0 = time.monotonic()
        try:
            self._coils(work)
        except ChuteError as e:     # lost steps: find the magnet again and go on
            log.warning("%s Looking for the position again.", e)
            self.home()
            self._coils(work)
        log.info("Chute at %.0f degrees after %.1f s", share * 360, time.monotonic() - t0)

    def _travel(self, goal):
        if self.mode == "hand":
            while self.pos != goal:
                self._step(1 if goal > self.pos else -1, abs(goal - self.pos))
            return
        self.pos %= self.rev
        goal %= self.rev
        self.unchecked += 1
        back = (self.pos - goal) % self.rev
        forward = self.rev - back
        use_back = back + 2 * PLAY < forward
        if self.unchecked > CHECK_EVERY:        # only one of the two ways passes the magnet
            use_back = goal > self.pos
        if back and use_back:
            self._backward(self.pos - back - PLAY)
            self._done = 0                      # turn round slowly
            time.sleep(0.05)
        self._forward(goal)

    def _forward(self, goal):
        self.pos %= self.rev
        if goal < self.pos:
            goal += self.rev
        edge = self.rev - self.width // 2       # where the magnet should appear
        # After a short move back it may still be at the magnet, then there is no edge to see.
        expected = self.pos < edge < goal and (edge - self.pos > TOLERANCE or not self._magnet)
        while self.pos < goal or expected:
            if self._step(1, goal - self.pos) == "on":
                if abs(self.pos - edge) > TOLERANCE:
                    self._lost(f"magnet seen {self.pos - edge:+d} steps from where it should be")
                self.pos, expected, self.unchecked = edge, False, 0
            elif expected and self.pos > edge + TOLERANCE:
                self._lost("magnet not seen where it should be")
        self.pos %= self.rev

    def _backward(self, goal):
        """Turn back to goal, which may be below 0. Only checks the magnet: the play of the gear shifts it in this direction."""
        edge = self.width // 2                  # the other end of the magnet
        expected = self.pos > edge + TOLERANCE and goal < edge - TOLERANCE
        while self.pos > goal:
            if self._step(-1, self.pos - goal) == "on":
                if abs(self.pos - edge) > TOLERANCE:
                    self._lost(f"magnet seen {self.pos - edge:+d} steps from where it should be, turning back")
                expected, self.unchecked = False, 0
            elif expected and self.pos < edge - TOLERANCE:
                self._lost("magnet not seen where it should be, turning back")

    def _lost(self, why):
        self.mode = ""
        raise ChuteError(f"Chute lost its position, {why}. Is it blocked? Is the power supply too weak?")

    def close(self):
        self.abort()
        lgpio.group_write(self.chip, PINS[0], 0)
        lgpio.gpiochip_close(self.chip)
