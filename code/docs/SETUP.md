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

### Upper disc (second separator, on top)

The first separator is now the **lower** disc. The new one sits above it and uses four more pins:

| Driver board | Driver cable | Extension cable | Pi pin |
|---|---|---|---|
| IN1 | green | green | 21 (GPIO 9) |
| IN2 | yellow | yellow | 23 (GPIO 11) |
| IN3 | blue | orange | 33 (GPIO 13) |
| IN4 | purple | blue | 35 (GPIO 19) |

With two motors, the drivers get 5 V from their own supply. Its GND must also be connected to a GND pin of the Pi.

- Pin 17 (inner row, 9th) carries 3.3 V and stays empty.
- Plug the motor into the white socket and leave the small jumper next to + and − in place.
- Plug or unplug the motor only with the power off.

### Feeder (inclined disc on top)

| Driver board | Pi pin |
|---|---|
| IN1 | 16 (GPIO 23) |
| IN2 | 18 (GPIO 24) |
| IN3 | 22 (GPIO 25) |
| IN4 | 32 (GPIO 12) |
| + and − | external 5 V supply, **not the Pi** |

All four are in the outer row: 8th, 9th, 11th and 16th from the SD card end. Pins 14, 20, 30 and 34 between them are GND.

### Before switching on

- **Leave the servo horn off** for now, unless it is already fitted.
- Count the pins again before switching on. 5 V on a signal pin can destroy the Pi.
- Leave the light sensors on the IR LED boards uncovered and work in a bright room. The LEDs then stay off, which
  keeps the load low for the first test.
- Feeding the servo and one motor from the Pi is only for this test. From the second separator on, they get 5 V from the distribution board
  (see [ELECTRONICS_v2.md](ELECTRONICS_v2.md)).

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
ssh lego@legosorter.local mkdir -p camera_module
scp code/*.* lego@legosorter.local:camera_module/
scp -r code/parts lego@legosorter.local:camera_module/
```

On the Pi the folder is called `camera_module`. `*.*` copies only the files directly in `code`, not `docs`.
Repeat the second command whenever the code changes. It keeps your saved flap positions.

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
python3 separator.py lower 1
```

The motor turns at 1 rpm until you press Ctrl+C. `python3 separator.py lower -1` turns the other way, `upper` selects the upper disc,
`feeder` the feeder,
and `python3 separator.py all` runs all three at the automatic speeds.
If it only buzzes, check the order of IN1 to IN4. If it says `No module named 'lgpio'`, run step 5 again.

### Sorter module: chute and Hall sensor

Chute driver IN1 to IN4 go to pins 36, 38, 40, 37, the Hall sensor's OUT to pin 7. 5 V and GND come from the external supply, never from
the Pi. No resistor is needed for this test, it uses the Pi's own pull-up.

```bash
python3 sorter_test.py hall
python3 sorter_test.py turn
```

`hall` shows for 30 s whether the magnet is seen. `turn` turns the chute slowly once each way. Stop the web page first, it uses the same pins.

## 9. Everything together

```bash
python3 main.py
```

Open <http://legosorter.local:8000> on the PC. The page has no login, so anyone in your home network can use it.

The program assumes the flap is level when it starts: at the saved flat position, or at 1500 µs if none is saved.
The servo stays off and still until you press a button. If you stopped the program with the flap tilted, level it by hand first
(the servo is limp then), otherwise it jumps on the first move.

1. Press -10 / +10 until the flap is level. **Save as flat**.
2. Use -50 / +50 to tilt towards the middle of the machine. If it goes the wrong way, use the other button.
   **Stop at 50°: at 60° the flap hits the lens.** Expect roughly 500 µs from flat. **Save as tilted**.
3. **Drop** tilts, waits and goes back. Try it with a few bricks.
4. **Upper disc / Lower disc**: start with 1 rpm, bricks should move to the outlet. If not, change the sign for that disc in `DIRECTION` in `separator.py`. The feeder works the same way: seen from
   the hopper it must turn clockwise. Any flap button stops the motor first,
   so both never pull power at once. Press a speed again to continue.
5. Turn the lens until a brick on the flap is sharp. **Take photo** saves to `~/camera_module/photos`.

6. **Recognise** saves a photo and shows the best match of the chosen recognition (own model, or the Brickognize website). Below 60 % it
   says "Unsure". Then the flap drops the part, except during a run. Only press it with the flap level and one part on it.

7. **Boxes**: press **Choose parts** and click up to 15 parts from the history of everything recognised so far. Each gets its own box, the
   rest goes to the rest box. The choice is kept after a restart. Box 1 is the next one after the rest box in the turning direction of the
   chute. Under **Setup and tests** the chute can be sent to each box to see which is which.
   - **16 equal boxes**, two at each of the 8 windows: the rest box and box 1 share a window, then comes a web, then boxes 2 and 3 and so on.
     The chute turns 18° within a window and 27° across a web (`PAIR` in `boxes.py`). It needs the narrow chute (`cad/sorter`). Send it to
     each box once before the first run: it has only about 2 degrees to spare on each side.
   - **Rest box not hit in the middle?** Correct it with **−2°** and **+2°** next to **Rest box**. All boxes move with it and it is saved at once.
     If it is far off, press **Find position**, turn with the degree buttons, then **This is the rest box**. Check it before the first run, otherwise parts can get stuck and block the chute.
8. **Sorting run**: empty the flap, then press **Start**. The chute first looks for its start position with the Hall sensor (up to about 15 s).
   Then the feeder turns at 0.93 rpm, the upper disc at 1.3 rpm and the lower one at 7 rpm (`SPIN_RPM` in `separator.py`). When something lands on the flap, the two discs stop, the feeder goes on by one pocket at most,
   and the lower one turns back by 10° (`BACK_OFF`), so the next part moves away from the edge.
   Brickognize names the part, the chute turns to its box and the flap opens for 0.5 s (1 s if the part did not slide off, `OPEN_SECONDS` in `auto.py`). The discs go on
   when the flap closes. If it does not look empty 0.7 s later (`EARLY_SECONDS`), they stop again. Meanwhile the chute turns to the box that most of the last parts went to.
   - The feeder turns back by 30° against jams and quickly forwards again, if possible while the discs wait, at the latest after 180° (`SHAKE_*`). A blocked motor is not noticed.
     To run without the feeder, set its speed in `SPIN_RPM` to 0.
   - Parts that are unsure (below 60 %) or not recognised go to the rest box. The colour is not checked.
   - Several parts at once go to the rest box ("several parts at once"). The software looks for something outside the frame that
     Brickognize draws around its part. Light parts next to another one can be missed. The limit is `EXTRA_PIXELS` in `auto.py`, the log
     shows the value for every part.
   - If the chute loses its position, it looks for the magnet again and goes on. If that fails, the run stops with a message. Look for a
     stuck part then. If it happens often, set `RPM` in `chute.py` back from 14 to 10.
   - If a part sticks, the flap opens up to 3 times. After that the run waits until you take the part away.
   - If nothing is recognised twice in a row, only the light has changed, and the picture counts as the new empty flap.
   - The run ends by itself after 5 minutes without a part. **Continue run** keeps the counters, **New run** sets them to zero.
   - **Stop** works at once, also while the chute turns. The disc, chute and **Servo off** buttons end the run too.
   - No answer from Brickognize: the run waits 5, 15, 60, 120 and 300 s between the tries, then it ends with a message.
   - Brickognize is a free service, so it is asked as little as possible: one request at a time, at least 3 s apart, none for a flap that
     looks empty, and none again while the same part lies there (`SAME_PIXELS`). If it asks for a pause, no request is sent until it is
     over. The log shows the number of requests at the end of each run.
   - The chute takes the shorter way. Parts that come often belong into boxes next to the rest box.
   - **Hall sensor does not work?** Turn the chute to the middle of the rest box with the degree buttons and press **This is the rest box**.
     It then turns back and forth. Without the sensor, do this again after every restart.
   - Normally every part sends one photo to Brickognize and saves it in `photos`. All sorted parts are listed in `logs/parts.csv`.

The page shows the current step, the chute, all boxes and every part with its photo. **Open log** (under Setup and tests) shows every start and
stop with its reason, and power problems.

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

From now on the page is there about a minute after power-on, and it comes back after a crash. A run never starts by itself.
**Level the flap by hand before power-on**, because the program assumes it is flat.

| What | Command on the Pi |
|---|---|
| Restart, needed after copying new code | `systemctl --user daemon-reload && systemctl --user restart legosorter`. Without `daemon-reload`, changes in `legosorter.service` are ignored |
| Stop, needed before running `flap.py`, `separator.py` or `main.py` by hand | `systemctl --user stop legosorter` |
| Show messages of the last hour | `cat ~/camera_module/logs/sorter.log`, or `/log` on the page. If the program does not start at all: `journalctl --user -u legosorter -e` |
| No longer start at boot | `systemctl --user disable --now legosorter` |

## 11. Away from home: open Wi-Fi

Once on the Pi, after copying the software:

```bash
sudo python3 ~/camera_module/open_wifi.py install
```

If no known network is in range 40 s after the start, the Pi joins the strongest Wi-Fi **without a password**. It keeps looking until it
has a connection, so the hotspot can also be switched on later. Set the hotspot to 2.4 GHz and security "None" / "Open".

- Try it at home with the hotspot on: `sudo systemd-run python3 ~/camera_module/open_wifi.py now`. This cuts the SSH connection.
  A reboot brings the Pi back to the home network.
- Show what it sees: `python3 ~/camera_module/open_wifi.py list`. Messages: `journalctl -u legosorter-open-wifi`.
- Put the phone right next to the Pi. If the log says "No answer", check the signal: `/usr/sbin/iw dev wlan0 link`.
  -60 dBm is good, -80 dBm is too weak. During a run, the live picture is smaller and pauses during recognition.
- Networks with a login page do not work.
- Anyone in an open network can use the sorter page and try to log in with SSH. Switch it off again with
  `sudo python3 ~/camera_module/open_wifi.py remove`.

## 12. Own recognition model (optional)

The Pi can recognise parts itself instead of asking Brickognize. The model (`model.onnx`, `labels.json`) goes into
`code/model/`; it is made by `ml/train/export_onnx.py` and is not in the repo. On the PC, after copying the software:

```powershell
scp -r code/model lego@legosorter.local:camera_module/
scp ml/pi/install_local.sh lego@legosorter.local:camera_module/
```

Then once on the Pi. This installs `onnxruntime` into `pylib/`, tests the model, switches to it and restarts the page:

```bash
bash ~/camera_module/install_local.sh
```

Under **Setup and tests**, **Recognition** switches between Brickognize and the own model, also during a run. Results of the own model go to
`logs/parts_local.csv` and `logs/answers_local.csv`.

## 13. Switch off

`sudo poweroff`. Wait until the green LED stops blinking before you unplug.
