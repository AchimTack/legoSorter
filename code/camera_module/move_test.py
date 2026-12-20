"""Short movement test: lower disc, upper disc, feeder, flap and sorter chute move one after the other, then everything is switched off.

Level the flap first and keep fingers out of the chute. The web page must be stopped:
    systemctl --user stop legosorter
    python3 move_test.py
"""
import json
import signal
import sys
import time
from pathlib import Path

import lgpio

import sorter_test
from flap import Flap
from separator import Separators

DISC_RPM = 4                # all discs, faster than the upper one and the feeder run normally, so it is easy to see
DISC_SECONDS = 4
CHUTE_STEPS = sorter_test.STEPS_PER_REV // 4    # a quarter turn and back


def move_disc(name):
    discs = Separators()
    try:
        discs.run({name: DISC_RPM})
        time.sleep(DISC_SECONDS)
        status = discs.status()
        if status["error"]:
            raise RuntimeError(status["error"])
        print(f"  {status[name]['measured']} rpm sent", flush=True)
    finally:
        discs.close()


def move_flap():
    settings = json.loads((Path(__file__).parent / "flap.json").read_text())
    flap = Flap(start_us=settings["flat"])      # assumed to be level, as in camera_test.py
    try:
        flap.move(settings["tilt"])
        time.sleep(0.7)
        flap.move(settings["flat"])
        time.sleep(0.5)                         # let it arrive before the signal goes off
    finally:
        flap.off()


def move_chute():
    chip = lgpio.gpiochip_open(0)
    try:
        lgpio.gpio_claim_input(chip, sorter_test.HALL, lgpio.SET_PULL_UP)
        lgpio.group_claim_output(chip, list(sorter_test.PINS), [0, 0, 0, 0])
        try:
            for direction in (1, -1):
                sorter_test.turn(chip, direction, CHUTE_STEPS)
        finally:
            lgpio.group_write(chip, sorter_test.PINS[0], 0)
    finally:
        lgpio.gpiochip_close(chip)


def stop(*_):
    raise KeyboardInterrupt


def main():
    # Also switch everything off on kill or a lost SSH connection.
    signal.signal(signal.SIGTERM, stop)
    signal.signal(signal.SIGHUP, stop)
    failed = []
    try:
        for name, move in (("Lower disc", lambda: move_disc("lower")), ("Upper disc", lambda: move_disc("upper")), ("Feeder", lambda: move_disc("feeder")),
                           ("Flap", move_flap), ("Sorter", move_chute)):
            print(f"{name} ...", flush=True)
            try:
                move()
            except Exception as e:              # still test the others
                print(f"  failed: {e}", flush=True)
                failed.append(name)
    except KeyboardInterrupt:
        sys.exit("Stopped.")
    if failed:
        sys.exit(f"Failed: {', '.join(failed)}")
    print("Done, everything is off.")


if __name__ == "__main__":
    main()
