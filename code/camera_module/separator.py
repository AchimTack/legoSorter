"""Separator motor (28BYJ-48 with ULN2003 driver), stepped directly by the Pi.

Try it on its own, speed in rpm, positive = towards the outlet, negative = backwards:
    python3 separator.py 1
"""
import sys
import threading
import time

import lgpio

PINS = (17, 27, 22, 10)     # separator 1: IN1..IN4 = header pins 11, 13, 15, 19
STEPS_PER_REV = 4096        # half-steps, nominal
MAX_RPM = 10
DIRECTION = -1              # makes positive rpm turn towards the outlet, found on the real machine

# IN1..IN4 as bits 0..3, half-step sequence
SEQ = (0b0001, 0b0011, 0b0010, 0b0110, 0b0100, 0b1100, 0b1000, 0b1001)


class Separator:
    def __init__(self, pins=PINS):
        self.chip = lgpio.gpiochip_open(0)
        self.leader = pins[0]
        lgpio.group_claim_output(self.chip, list(pins), [0, 0, 0, 0])
        self.rpm = 0
        self._changed = threading.Condition()
        self._closing = False
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()

    def run(self, rpm):
        """Turn until told otherwise. 0 stops and switches the coils off."""
        with self._changed:
            self.rpm = max(-MAX_RPM, min(MAX_RPM, rpm))
            if self.rpm == 0:   # here, not in the thread, so the current is off on return
                lgpio.group_write(self.chip, self.leader, 0)
            self._changed.notify()

    def stop(self):
        self.run(0)

    def _run(self):
        phase = 0
        while True:
            with self._changed:
                while self.rpm == 0 and not self._closing:
                    self._changed.wait()
                if self._closing:
                    return
                phase = (phase + (DIRECTION if self.rpm > 0 else -DIRECTION)) % 8
                lgpio.group_write(self.chip, self.leader, SEQ[phase])
                # Wait from now on, so a late step is never followed by fast ones.
                self._changed.wait(60 / (abs(self.rpm) * STEPS_PER_REV))

    def close(self):
        self.stop()
        with self._changed:
            self._closing = True
            self._changed.notify()
        self._thread.join()
        lgpio.gpiochip_close(self.chip)


if __name__ == "__main__":
    motor = Separator()
    motor.run(float(sys.argv[1]) if len(sys.argv) > 1 else 1)
    print(f"Turning at {motor.rpm} rpm. Ctrl+C to stop.")
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        pass
    finally:
        motor.close()
