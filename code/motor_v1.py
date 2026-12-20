"""Turns only motor V1 (28BYJ-48 on a ULN2003) slowly. Needs nothing else from this repo.

    python3 motor_v1.py          1 rpm until Ctrl+C
    python3 motor_v1.py 0.5      slower
    python3 motor_v1.py -1       other direction
"""
import signal
import sys
import time

import lgpio

# IN1, IN2, IN3, IN4 = board pins 11, 13, 15, 19
PINS = [17, 27, 22, 10]
STEPS_PER_TURN = 4096  # half steps, including the gearbox
MAX_RPM = 10

# half-step sequence: one coil, two coils, next coil, ...
SEQUENCE = [
    (1, 0, 0, 0), (1, 1, 0, 0), (0, 1, 0, 0), (0, 1, 1, 0),
    (0, 0, 1, 0), (0, 0, 1, 1), (0, 0, 0, 1), (1, 0, 0, 1),
]


def stop(*_):
    raise KeyboardInterrupt


def main():
    try:
        rpm = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0
    except ValueError:
        sys.exit(__doc__)
    if not 0 < abs(rpm) <= MAX_RPM:
        sys.exit(f"rpm must be between -{MAX_RPM} and {MAX_RPM}, not 0")

    # also switch the coils off on kill or a lost SSH connection
    signal.signal(signal.SIGTERM, stop)
    signal.signal(signal.SIGHUP, stop)

    delay = 60 / (STEPS_PER_TURN * abs(rpm))
    direction = 1 if rpm > 0 else -1
    chip = lgpio.gpiochip_open(0)
    claimed = []
    try:
        for pin in PINS:
            lgpio.gpio_claim_output(chip, pin, 0)
            claimed.append(pin)
        print(f"V1 turns at {rpm} rpm, Ctrl+C stops it", flush=True)
        step = 0
        while True:
            for pin, level in zip(PINS, SEQUENCE[step % 8]):
                lgpio.gpio_write(chip, pin, level)
            step += direction
            time.sleep(delay)
    except KeyboardInterrupt:
        print("\nstopped")
    except lgpio.error as e:
        sys.exit(f"GPIO error: {e}\nIf it says busy: systemctl --user stop legosorter")
    finally:
        for pin in claimed:
            lgpio.gpio_write(chip, pin, 0)
        lgpio.gpiochip_close(chip)


if __name__ == "__main__":
    main()
