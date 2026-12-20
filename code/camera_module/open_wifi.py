"""Joins the strongest Wi-Fi without a password at boot, if no known network is in range.

    python3 open_wifi.py list             show what it sees, changes nothing
    sudo python3 open_wifi.py install     run at every boot
    sudo python3 open_wifi.py remove      undo the installation
    sudo systemd-run python3 ~/camera_module/open_wifi.py now     join now, even with a known network in range

The search ends with the first connection, so a short dropout at home never moves the Pi to a stranger's network.
The joined network is forgotten at the next boot.
"""
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

PROFILE = "open-wifi"
GRACE_S = 40        # time for the known network to connect first
PAUSE_S = 10        # between two searches
TARGET = Path("/usr/local/sbin/legosorter-open-wifi")     # only root can change it there
UNIT = Path("/etc/systemd/system/legosorter-open-wifi.service")
UNIT_TEXT = f"""[Unit]
Description=Join an open Wi-Fi if no known one is in range
After=NetworkManager.service
Wants=NetworkManager.service

[Service]
ExecStart=/usr/bin/python3 -u {TARGET}
Restart=on-failure
RestartSec=10

[Install]
WantedBy=multi-user.target
"""


def nmcli(*args):
    return subprocess.run(["nmcli", "-t", "-e", "no", *args], capture_output=True, text=True, timeout=90)


def parse(text):
    """Lines 'signal:security:name' -> [(signal, security, name)], strongest first, hidden networks left out."""
    rows = [line.split(":", 2) for line in text.splitlines()]
    return sorted(((int(r[0]), r[1], r[2]) for r in rows if len(r) == 3 and r[2]), reverse=True)


def scan():
    return parse(nmcli("-f", "SIGNAL,SECURITY,SSID", "device", "wifi", "list", "--rescan", "yes").stdout)


def open_names(networks):
    """A name that also exists with a password is left out."""
    secured = {name for _, security, name in networks if security not in ("", "--")}
    return list(dict.fromkeys(name for _, _, name in networks if name not in secured))


def known_names():
    names = set()
    for line in nmcli("-f", "TYPE,UUID,NAME", "connection", "show").stdout.splitlines():
        kind, uuid, name = line.split(":", 2)
        if kind == "802-11-wireless" and name != PROFILE:
            names.add(nmcli("-g", "802-11-wireless.ssid", "connection", "show", uuid).stdout.strip())
    return names


def connected():
    """Wi-Fi or LAN cable."""
    return any(line in ("wifi:connected", "ethernet:connected")
               for line in nmcli("-f", "TYPE,STATE", "device").stdout.splitlines())


def join(name):
    nmcli("connection", "delete", PROFILE)
    # "save no" keeps the profile in memory only. Known networks have priority 0 and win.
    added = nmcli("connection", "add", "save", "no", "type", "wifi", "ifname", "wlan0", "con-name", PROFILE,
                  "ssid", name, "connection.autoconnect-priority", "-10",
                  "802-11-wireless.powersave", "2")     # 2 = off, power save makes the Pi slow to answer
    result = added if added.returncode else nmcli("-w", "40", "connection", "up", PROFILE)
    if result.returncode == 0:
        print(f"Connected to {name!r}")
        return True
    print(f"Could not join {name!r}: {result.stderr.strip()}")
    nmcli("connection", "delete", PROFILE)
    return False


def search(now=False):
    if not now:
        time.sleep(GRACE_S)
    while now or not connected():
        networks = scan()
        # A known network in range: NetworkManager connects to it by itself.
        if now or not known_names() & {name for _, _, name in networks}:
            if any(join(name) for name in open_names(networks)):
                return
        if now:
            print("No open network joined")
            return
        time.sleep(PAUSE_S)
    print("Already connected, nothing to do")


def main():
    action = sys.argv[1] if len(sys.argv) > 1 else "boot"
    if action not in ("boot", "now", "list", "install", "remove"):
        sys.exit(__doc__)
    if action == "list":
        networks = scan()
        print("In range:", networks)
        print("Known:", sorted(known_names()), "connected:", connected())
        print("Open:", open_names(networks))
        return
    if os.geteuid() != 0:
        sys.exit("Please run it with sudo")
    if action == "install":
        shutil.copyfile(__file__, TARGET)
        TARGET.chmod(0o755)
        UNIT.write_text(UNIT_TEXT)
        subprocess.run(["systemctl", "daemon-reload"], check=True)
        subprocess.run(["systemctl", "enable", UNIT.name], check=True)
        print("Installed, active from the next boot")
    elif action == "remove":
        subprocess.run(["systemctl", "disable", "--now", UNIT.name])
        UNIT.unlink(missing_ok=True)
        TARGET.unlink(missing_ok=True)
        subprocess.run(["systemctl", "daemon-reload"], check=True)
        print("Removed")
    else:
        search(now=action == "now")


if __name__ == "__main__":
    main()
