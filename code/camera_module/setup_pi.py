"""One-time setup on the Pi: installs the camera, motor and OpenCV libraries and enables servo PWM on GPIO 18.

    sudo python3 setup_pi.py
    sudo reboot
"""
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

CONFIG = Path("/boot/firmware/config.txt")
OVERLAY = "dtoverlay=pwm,pin=18,func=2"


def patch(text):
    """Analogue audio uses the same PWM hardware as the servo, so it must be off."""
    text = re.sub(r"(?m)^dtparam=audio=on[ \t]*$", "dtparam=audio=off", text)
    missing = [line for line in ("dtparam=audio=off", OVERLAY) if line not in text.splitlines()]
    if missing:
        text = text.rstrip("\n") + "\n\n[all]\n" + "\n".join(missing) + "\n"
    return text


def main():
    if os.geteuid() != 0:
        sys.exit("Please run: sudo python3 setup_pi.py")
    subprocess.run(["apt-get", "update"], check=True)
    subprocess.run(["apt-get", "install", "-y", "--no-install-recommends",
                    "python3-picamera2", "python3-lgpio", "python3-requests",
                    "python3-opencv"], check=True)
    old = CONFIG.read_text()
    new = patch(old)
    if new != old:
        backup = CONFIG.with_name("config.txt.bak")
        if not backup.exists():
            shutil.copy(CONFIG, backup)
        CONFIG.write_text(new)
    print("\nDone. Now run: sudo reboot")


if __name__ == "__main__":
    main()
