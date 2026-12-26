"""The turning chute of the sorter module (28BYJ-48 with ULN2003 driver) and its Hall sensor (A3144).

Position 0 is where the sensor sees the magnet. The rest box is offset degrees further, set once from the page.
It takes the shorter way. After a move backwards it ends with a short piece forwards, so the play of the gear is always on the
same side. Each time it passes the magnet it checks its position, and corrects it when going forwards. If it has not passed the
magnet for CHECK_EVERY moves, the next move that may take longer (check=True, while no part waits) takes the way past it;
after CHECK_LIMIT moves any move does. A move with check=True also gives way when interrupt() is called. Without a working sensor the position can be set by hand, then it
never crosses position 0, so that a small error per turn does not add up.

Only one thread may move it at a time. abort() may be called from any thread.
"""
import functools
import logging
import threading
import time

import lgpio

from sorter_test import HALL, PINS, SEQ, STEPS_PER_REV

RPM = 14                    # full speed. On 2026-12-20, 24 moves each at 10, 12, 14 and 16 lost no steps (empty chute). Go back if it does
START_RPM = 6               # speed at the start and end of a move. Was 4 (2026-12-21); go back if "lost its position" shows up
RAMP = 120                  # steps from one to the other, 11 degrees. Was 150. Both together: 45 degrees about 0.1 s faster
SAME = 5                    # so many equal readings count as a change of the sensor
TOLERANCE = 80              # steps (7 degrees) the magnet may be off before it counts as lost steps
PLAY = 57                   # steps (5 degrees) it goes too far when turning backwards, then forwards again. Estimate
CHECK_EVERY = 8             # moves without passing the magnet until a move with check=True makes a detour to it
CHECK_LIMIT = 30            # moves without passing the magnet until any move makes the detour
log = logging.getLogger("chute")


class ChuteError(Exception):
    pass


class Aborted(Exception):
    pass


class Interrupted(Aborted):
    """A move that may give way stopped early, because a part is waiting. The position is still known."""


class Chute:
    def __init__(self, offset=0):
        self.offset = offset        # degrees from the magnet to the middle of the rest box
        self.chip = lgpio.gpiochip_open(0)
        lgpio.gpio_claim_input(self.chip, HALL, lgpio.SET_PULL_UP)
        lgpio.group_claim_output(self.chip, list(PINS), [0, 0, 0, 0])
        self._abort = threading.Event()
        self._interrupt = threading.Event()
        self._yielding = False      # the present move gives way to interrupt()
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

    def interrupt(self):
        """Stop a move with check=True early, from any thread. Other moves go on. Undo with allow()."""
        self._interrupt.set()

    def allow(self):
        """Permit moves again after abort()."""
        self._abort.clear()
        self._interrupt.clear()

    def _step(self, direction, left=RAMP):
        """One step, left = steps still to go. Returns "on" or "off" when the magnet appeared or went away."""
        if self._abort.is_set():
            raise Aborted("Chute stopped")
        if direction > 0 and self._yielding and self._interrupt.is_set():   # never in the middle of a move back, the play would be wrong
            raise Interrupted("Chute gave way")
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

    def shift_rest(self, degrees):
        """Move the rest box, and all others with it, by a few degrees. Returns True if this can be kept for good, see set_here()."""
        if self.mode == "hand":     # there position 0 is the rest box itself
            self.pos -= round(degrees / 360 * self.rev)
        else:
            self.offset = (self.offset + degrees + 180) % 360 - 180
        self.target = None
        log.info("Rest box moved by %+d degrees", degrees)
        return self.mode == "sensor"

    def jog(self, steps):
        """Turn by hand from the page. The position stays known. Backwards it goes too far and returns, because of the play."""
        def turn(steps):
            self._done = 0
            for left in range(abs(steps), 0, -1):
                self._step(1 if steps > 0 else -1, left)
        def work():
            self.target = None
            if steps > 0:
                turn(steps)
            else:
                turn(steps - PLAY)
                time.sleep(0.05)
                turn(PLAY)
        self._coils(work)

    def go(self, share, check=False):
        """Turn to a share of a full turn from the rest box, for example 0.5 for the box opposite.

        check: no part waits for this move, so it may take the detour past the magnet and gives way to interrupt()."""
        if not self.mode:
            raise ChuteError("Chute position unknown, home it first")
        if self.target == share:
            return
        def work():
            self.target = None
            if check and self._interrupt.is_set():
                raise Interrupted("Chute gave way before it started")
            self._travel(self._goal(share), check)
            self.target = share
        t0 = time.monotonic()
        self._yielding = check
        try:
            self._coils(work)
        except Interrupted:
            log.info("Chute gave way after %.1f s, at %.0f degrees", time.monotonic() - t0, self.status()["angle"])
            raise
        except ChuteError as e:     # lost steps: find the magnet again and go on
            log.warning("%s Looking for the position again.", e)
            self.home()
            self._coils(work)
        finally:
            self._yielding = False
        log.info("Chute at %.0f degrees after %.1f s", share * 360, time.monotonic() - t0)

    @staticmethod
    @functools.lru_cache(maxsize=512)
    def _seconds(steps):
        """Time of one run of steps with the ramp at both ends, without the time Python needs per step."""
        return sum(60 / ((START_RPM + (RPM - START_RPM) * max(0, min(i, steps - i, RAMP)) / RAMP) * STEPS_PER_REV)
                   for i in range(steps))

    def estimate(self, share, start=None):
        """Seconds a move to share would take from start (a share too, default: where the chute is), as go() would do it.

        Leaves out the detour past the magnet. About 0.1 s less than measured on the Pi."""
        if not self.mode:
            return 0.0
        pos = self.pos if start is None else self._goal(start)
        goal = self._goal(share)
        if self.mode == "hand":
            return self._seconds(abs(goal - pos)) + 0.15 if goal != pos else 0.0
        back = (pos - goal) % self.rev
        forward = self.rev - back
        if not back:
            return 0.0
        if back + 2 * PLAY < forward:
            return self._seconds(back + PLAY) + 0.05 + self._seconds(PLAY) + 0.15
        return self._seconds(forward) + 0.15

    def _travel(self, goal, check=False):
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
        if self.unchecked > (CHECK_EVERY if check else CHECK_LIMIT):     # only one of the two ways passes the magnet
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
