"""Wiring test for the sorter module: chute motor (28BYJ-48 with ULN2003 driver) and Hall sensor (A3144).

Does not touch the pins of the discs or the flap, so the web page can keep running. Keep fingers out of the chute.

    python3 sorter_test.py hall      show the sensor for 30 s, hold the magnet to it by hand
    python3 sorter_test.py turn      one slow turn each way, shows where the magnet was seen
"""
import sys
import time

import lgpio

PINS = (16, 20, 21, 26)     # IN1..IN4 as GPIO numbers, header pins 36, 38, 40, 37
HALL = 4                    # header pin 7
STEPS_PER_REV = 4096        # half-steps, nominal
RPM = 4
# IN1..IN4 as bits 0..3, half-step sequence
SEQ = (0b0001, 0b0011, 0b0010, 0b0110, 0b0100, 0b1100, 0b1000, 0b1001)


def magnet(chip):
    """The sensor pulls the pin low when the right side of the magnet is near."""
    return lgpio.gpio_read(chip, HALL) == 0


def watch(chip, seconds=30):
    print("Hold the magnet to the sensor, try both sides. Ctrl+C to stop.")
    end, last = time.monotonic() + seconds, None
    while time.monotonic() < end:
        now = magnet(chip)
        if now != last:
            print("MAGNET" if now else "no magnet", flush=True)
            last = now
        time.sleep(0.02)


def turn(chip, direction, steps=STEPS_PER_REV):
    """One turn, or fewer steps. Returns the steps at which the magnet appeared."""
    seen, last = [], magnet(chip)
    for step in range(steps):
        lgpio.group_write(chip, PINS[0], SEQ[step * direction % 8])
        time.sleep(60 / (RPM * STEPS_PER_REV))
        now = magnet(chip)
        if now and not last:
            seen.append(step)
        last = now
    return seen


def main():
    mode = sys.argv[1] if len(sys.argv) == 2 else ""
    if mode not in ("hall", "turn"):
        sys.exit("Use: python3 sorter_test.py hall|turn")
    chip = lgpio.gpiochip_open(0)
    try:
        # The Pi's own pull-up replaces the 10 kOhm resistor to 3.3 V.
        lgpio.gpio_claim_input(chip, HALL, lgpio.SET_PULL_UP)
        if mode == "hall":
            watch(chip)
            return
        lgpio.group_claim_output(chip, list(PINS), [0, 0, 0, 0])
        try:
            for direction, name in ((1, "Forwards"), (-1, "Backwards")):
                print(f"{name}, about {60 / RPM:.0f} s ...", flush=True)
                seen = turn(chip, direction)
                print(f"  magnet seen at step {', '.join(map(str, seen))}" if seen else "  magnet not seen")
        finally:
            lgpio.group_write(chip, PINS[0], 0)     # no current, motor stays cool
    except KeyboardInterrupt:
        pass
    finally:
        lgpio.gpiochip_close(chip)


if __name__ == "__main__":
    main()
