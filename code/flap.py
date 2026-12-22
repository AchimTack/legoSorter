"""Flap servo (MG90S) on GPIO 18, driven by the kernel's hardware PWM.

Needs "dtoverlay=pwm,pin=18,func=2" in config.txt (setup_pi.py adds it).

Centre the servo before screwing on the horn:
    python3 flap.py 1500
"""
import sys
import time
from pathlib import Path

PERIOD_US = 20_000          # 50 Hz
MIN_US, MAX_US = 900, 2100  # software limits, protect the servo and the flap


class Flap:
    def __init__(self, start_us=None, chip="/sys/class/pwm/pwmchip0"):
        """start_us: where the servo is assumed to be. Nothing moves until the first move()."""
        self.chip = Path(chip)
        self.pwm = self.chip / "pwm0"
        self.us = start_us  # None = unknown, then the first move is a jump
        self.on = False
        if not self.chip.exists():
            raise RuntimeError("No PWM found. Run 'sudo python3 setup_pi.py', then reboot.")
        if not self.pwm.exists():
            (self.chip / "export").write_text("0")
        # After the export, udev needs a moment to give the gpio group write access.
        for attempt in range(40):
            try:
                self._write("enable", 0)
                break
            except (PermissionError, FileNotFoundError):
                if attempt == 39:
                    raise
                time.sleep(0.05)
            except OSError:     # already off and no period set yet
                break
        self._write("period", PERIOD_US * 1000)

    def _write(self, name, value):
        (self.pwm / name).write_text(str(value))

    def _pulse(self, us):
        self._write("duty_cycle", us * 1000)
        if not self.on:
            self._write("enable", 1)
            self.on = True
        self.us = us

    def move(self, us, seconds=0.3):
        """Ramp to a pulse width in microseconds."""
        us = max(MIN_US, min(MAX_US, int(us)))
        if self.us is not None:
            start, steps = self.us, max(1, round(seconds / 0.02))
            for i in range(1, steps):
                self._pulse(round(start + (us - start) * i / steps))
                time.sleep(0.02)
        self._pulse(us)

    def off(self):
        """Stop the signal, the servo goes limp. Its position is assumed to stay."""
        self._write("enable", 0)
        self.on = False


if __name__ == "__main__":
    flap = Flap()
    flap.move(int(sys.argv[1]) if len(sys.argv) > 1 else 1500)
    print(f"Holding {flap.us} us. Ctrl+C to stop.")
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        pass
    finally:
        flap.off()
