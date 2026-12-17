# Camera module: first integration

Goal: live camera picture, a moving flap and the first separator turning, with one Pi 3B, the CSI camera, one MG90S servo
and one 28BYJ-48 motor with its ULN2003 driver.

You need: the Pi's power supply (5 V, 2.5 A, Micro-USB), a microSD card (16 GB or more) with reader, and
3 male-to-female and 6 female-to-female jumper wires.

## 1. Prepare the SD card (PC)

1. Install the current [Raspberry Pi Imager](https://www.raspberrypi.com/software/), version 2 or newer.
2. Device: **Raspberry Pi 3**.
3. OS: **Raspberry Pi OS (other)**, then **Raspberry Pi OS Lite (64-bit)**.
4. Storage: your SD card. Everything on it will be erased.
5. Customisation:

   | Setting | Value |
   |---|---|
   | Hostname | `legosorter` |
   | Username | `lego` |
   | Password | choose one |
   | Wi-Fi | your network name and password. **It must be 2.4 GHz**, the Pi 3B has no 5 GHz |
   | SSH / remote access | on, with password |

6. Write, wait for the check to finish, then put the card into the Pi.

## 2. Wire it (Pi unplugged)

![Wiring](wiring.png)

| Servo wire | Pi pin | Position in the outer row, counted from the SD card end |
|---|---|---|
| Red, 5 V | 4 | 2nd |
| Brown, GND | 6 | 3rd |
| Orange, signal | 12 (GPIO 18) | 6th |

### Separator 1

![Wiring with the real wire colours](wiring_colors.png)

The picture shows all 40 pins and the wire colours used on the bench, including the servo jumpers. Count from the SD card end:
the motor wires sit in the middle of the header, not at the USB end.

| Driver board | Pi pin | Position, counted from the SD card end |
|---|---|---|
| + (5 V) | 2 | outer row, 1st |
| − (GND) | 9 | inner row, 5th |
| IN1 | 11 (GPIO 17) | inner row, 6th |
| IN2 | 13 (GPIO 27) | inner row, 7th |
| IN3 | 15 (GPIO 22) | inner row, 8th |
| IN4 | 19 (GPIO 10) | inner row, **10th** |

- Pin 17 (inner row, 9th) carries 3.3 V and stays empty.
- Plug the motor into the white socket and leave the small jumper next to + and − in place.
- Plug or unplug the motor only with the power off.

### Before switching on

- **Leave the servo horn off** for now, unless it is already fitted.
- Count the pins again before switching on. 5 V on a signal pin can destroy the Pi.
- Leave the light sensors on the IR LED boards uncovered and work in a bright room. The LEDs then stay off, which
  keeps the load low for the first test.
- Feeding the servo and one motor from the Pi is only for this test. From the second separator on, they get 5 V from the distribution board
  (see [ELECTRONICS_v2.md](../ELECTRONICS_v2.md)).

## 3. Connect with SSH (PC)

Plug in the Pi and wait about 5 minutes, the first start takes longer. Then in PowerShell:

```powershell
ssh lego@legosorter.local
```

Answer `yes` to the fingerprint question and type your password (nothing is shown while typing).

If the name is not found, look up the Pi's IP address in your router and use `ssh lego@<IP address>`.
If it never appears in the router, the Wi-Fi settings are usually wrong: write the card again, or use a LAN cable.

After writing the card again, SSH warns about a changed key. Remove the old one:

```powershell
ssh-keygen -R legosorter.local
```

## 4. Copy the software (PC)

In a second PowerShell window, in the `legoSorter` folder:

```powershell
scp -r code/camera_module lego@legosorter.local:
```

Use the same command again whenever the code changes. It keeps your saved flap positions.

## 5. Set up the Pi (SSH window)

```bash
cd ~/camera_module
sudo python3 setup_pi.py
sudo reboot
```

This installs the camera, motor and OpenCV libraries and turns on the servo signal on GPIO 18. Analogue audio is turned off, because it uses the
same hardware. The old settings are kept in `/boot/firmware/config.txt.bak`.

## 6. Test the camera

Connect again after about a minute:

```bash
rpicam-hello --list-cameras
```

It should list `ov5647`. If it says no cameras are available:

1. `sudo poweroff`, unplug, and reseat the ribbon at both ends.
2. Still nothing: run `sudo nano /boot/firmware/config.txt`, change `camera_auto_detect=1` to `camera_auto_detect=0`,
   add the line `dtoverlay=ov5647` at the end, save and reboot.

## 7. Centre the servo and fit the horn

```bash
cd ~/camera_module
python3 flap.py 1500
```

The servo turns to its centre and holds. While it holds, push the horn on **horizontally**, with the flap level, and screw it on.
Then press Ctrl+C.

If the horn is already fitted correctly, skip this step: the servo would jump to the centre.

## 8. Separator on its own

Keep the cone free and fingers away:

```bash
python3 separator.py 1
```

The motor turns at 1 rpm until you press Ctrl+C. `python3 separator.py -1` turns the other way.
If it only buzzes, check the order of IN1 to IN4. If it says `No module named 'lgpio'`, run step 5 again.

## 9. Everything together

```bash
python3 camera_test.py
```

Open <http://legosorter.local:8000> on the PC. The page has no login, so anyone in your home network can use it.

The program assumes the flap is level when it starts: at the saved flat position, or at 1500 µs if none is saved.
The servo stays off and still until you press a button. If you stopped the program with the flap tilted, level it by hand first
(the servo is limp then), otherwise it jumps on the first move.

1. Press -10 / +10 until the flap is level. **Save as flat**.
2. Use -50 / +50 to tilt towards the middle of the machine. If it goes the wrong way, use the other button.
   **Stop at 50°: at 60° the flap hits the lens.** Expect roughly 500 µs from flat. **Save as tilted**.
3. **Drop** tilts, waits and goes back. Try it with a few bricks.
4. **Separator 1**: start with 1 rpm, bricks should move to the outlet. If not, change the sign of `DIRECTION` in `separator.py`. Any flap button stops the motor first,
   so both never pull power at once. Press a speed again to continue.
5. Turn the lens until a brick on the flap is sharp. **Take photo** saves to `~/camera_module/photos`.

6. **Recognise part** saves a photo, sends the flap area to the Brickognize website and shows its best match. Below 60 % it says
   "Unsure". Only press it with the flap level and one part on it.

7. **Automatic mode**: empty the flap, then press **Turn on**. The first still picture counts as the empty flap, then the disc
   turns at 1 rpm (`SPIN_RPM` in `auto.py`). When something changes, the disc stops. The Pi waits about 1 s until nothing moves,
   asks Brickognize and opens the flap for 1 s. The disc turns again once the flap looks empty.
   - No match, or one below 60 %: the flap stays closed and the disc stopped until you take the part away or move it.
   - If the flap is not flat, the mode pauses. **Servo off** also turns the mode off.
   - If a part sticks to the flap after the drop, the disc stays stopped until you take it away.
   - The separator buttons, including **Stop**, turn automatic mode off.
   - Every part sends one photo to Brickognize and saves it in `photos`. Sudden shadows count as a change too, so keep the light steady.
   - The limits for "changed" and "still" are at the top of `auto.py`.

Colours look wrong (pink or purple), which is normal for a NoIR camera.

Check the power while the flap or motor moves, in a second SSH window:

```bash
vcgencmd get_throttled
```

`throttled=0x0` is good. Anything else usually means the supply is too weak or the Pi is too hot. If the Pi restarts when the
servo moves, give the servo its own 5 V supply and connect that supply's GND to Pi pin 6 as well.

Copy the photos and the saved positions to the PC:

```powershell
scp -r lego@legosorter.local:camera_module/photos lego@legosorter.local:camera_module/flap.json .
```

## 10. Start at boot

Stop a test program you started by hand (Ctrl+C), then once on the Pi:

```bash
loginctl enable-linger
systemctl --user enable --now ~/camera_module/legosorter.service
```

From now on the page is there about a minute after power-on, and it comes back after a crash. Automatic mode is always off at the start.
**Level the flap by hand before power-on**, because the program assumes it is flat.

| What | Command on the Pi |
|---|---|
| Restart, needed after copying new code | `systemctl --user restart legosorter` |
| Stop, needed before running `flap.py`, `separator.py` or `camera_test.py` by hand | `systemctl --user stop legosorter` |
| Show messages | `journalctl --user -u legosorter -e` |
| No longer start at boot | `systemctl --user disable --now legosorter` |

## 11. Switch off

`sudo poweroff`. Wait until the green LED stops blinking before you unplug.
