# Electronics and software design (v2)

This is the current version and matches the models in [cad/](../../cad/README.md). "Feeder" is now called "separator".

Status: 2026-12-17. Camera, flap servo, recognition and separator 1 work on the bench, see
[SETUP.md](SETUP.md). Everything else here is still a design.

One **Raspberry Pi 3B** runs the whole machine: camera, recognition, four stepper motors, the flap
servo and the Hall sensor. **No ESP32 is needed.**
Parts and costs are in the [parts list](../../stueckliste.md).

Contents: [Wiring](#1-wiring) · [Power](#2-power) · [Cables](#3-cables-in-the-stack) ·
[Software](#4-software) · [Build order](#5-build-and-test-order) · [Open points](#6-open-points)

## 1. Wiring

![Wiring diagram](wiring_v2.svg)

### Pin table

"GPIO" is the number used in software, "Pin" is the position on the 40-pin header.

| Device | Signal | GPIO | Pin |
|---|---|---|---|
| Separator 1 (lower on the bench) | IN1 / IN2 / IN3 / IN4 | 17 / 27 / 22 / 10 | 11 / 13 / 15 / 19 |
| Separator 2 (on top of separator 1) | IN1 / IN2 / IN3 / IN4 | 9 / 11 / 13 / 19 | 21 / 23 / 33 / 35 |
| Feeder (replaces separator 3) | IN1 / IN2 / IN3 / IN4 | 23 / 24 / 25 / 12 | 16 / 18 / 22 / 32 |
| Chute | IN1 / IN2 / IN3 / IN4 | 16 / 20 / 21 / 26 | 36 / 38 / 40 / 37 |
| Flap servo | signal (orange) | 18 | 12 |
| Hall sensor | OUT | 4 | 7 |
| Hall sensor | pull-up supply, 3.3 V | – | 1 |
| Signal ground | GND | – | 6 (or 9, 14, 20, 25, 30, 34, 39) |

On the bench since 2026-12-18: separator 1 is the lower disc, separator 2 the upper one. The drawing above and the stack below still
show the older plan with separator 1 on top.

That is 18 GPIOs. GPIO 2, 3, 5, 6, 7, 8, 14 and 15 stay free (0 and 1 are reserved).

Why these pins:

- All outputs are on GPIO 9–27. These are pulled **low** at power-up, so the motors stay off
  until the program starts. GPIO 0–8 are pulled high, which suits the Hall sensor.
- GPIO 18 has hardware PWM, so the servo pulse does not jitter when the Pi is busy.
- GPIO 14 is left empty because the serial console would send data on it.
- SPI (9, 10, 11) and I2S audio (18–21) must stay disabled, since their pins are used here.

### Notes per part

**Stepper drivers.** Use one ULN2003 board per 28BYJ-48. The motor plugs into the white socket.
Leave the supply jumper on the board in place. The ULN2003 accepts the Pi's 3.3 V signals directly.

**Servo.** Orange = signal, red = 5 V, brown = GND. Place the 1000 µF capacitor close to it.

**IR light.** The two IR LED boards are screwed to the camera board and get 3.3 V through those screws,
so the current comes from the Pi through the CSI ribbon. There is no MOSFET, no GPIO and no extra cable.

- Cover the light sensor on each LED board so that the LEDs stay on. Software cannot switch them.
- **Measure before continuous use:** the maker lists 0.6–6.6 W for camera plus LEDs. The upper end would be
  about 2 A at 3.3 V, which is too much for the Pi and the ribbon. Watch for camera dropouts, a hot ribbon or Pi,
  and `vcgencmd get_throttled`. If it is too much, use only one LED board or power the boards separately.

**Hall sensor (A3144).** With the printed side facing you and the legs down, the order is usually
VCC, GND, OUT. Check this against the data sheet of your part.

- VCC goes to **5 V**, as the A3144 needs at least 4.5 V.
- The 10 kΩ pull-up goes from OUT to **3.3 V, never 5 V**. The sensor only pulls OUT low, so the
  GPIO never sees more than 3.3 V.
- OUT goes low when the magnet is near, but only for one magnet pole. Test which side
  triggers it **before** gluing in the magnet.

## 2. Power

Everything runs from one 5 V / 4 A supply, split at a small distribution board.

| Load | Current (estimate) |
|---|---|
| Raspberry Pi 3B with camera | 0.8–1.2 A |
| 3 separator motors | 0.6 A |
| Chute motor | 0.2 A |
| IR LEDs (through the Pi) | not measured |
| Servo, short peak | 0.7 A |
| **Everything at once** | **about 2.3–2.7 A plus IR LEDs** |

In normal operation the separators, chute and servo take turns, so the real load is lower.

- Give the Pi its **own pair of wires** from the distribution board (0.75 mm², as short as possible) to
  its Micro-USB socket. That plug is reachable in the current design.
- Never take motor or servo current from the Pi's 5 V pins.
- All grounds meet at the distribution board. Without a common ground the signals do not work.
- Connect or disconnect motors only with the power off.

## 3. Cables in the stack

The Pi hangs under the camera module lid, in the middle of the stack:

```text
Separator 1  (top)      motor inside, driver outside   ▲ 4 signals + 5 V + GND
Separator 2             motor inside, driver outside   ▲ 4 signals + 5 V + GND
Separator 3  (bottom)   motor inside, driver outside   ▲ 4 signals + 5 V + GND
──────────────────────────────────────────────────────────────────────────────
Camera module           Pi, camera with IR LEDs, servo
──────────────────────────────────────────────────────────────────────────────
Sorter       (bottom)   chute motor, driver, Hall sensor   ▼ 4 signals + OUT + 3.3 V
```

### Where the parts sit in the CAD model

| Part | Place | Fixing |
|---|---|---|
| Separator and feeder drivers (3×) | `Driver_Holder` outside on each separator housing at 26°, next to the 45° pillar, above the cable opening; the feeder board sits on two ribs on the feeder side wall, next to the motor cable opening | Board: 4× M2×6, holder (separators only): 2× M3×8 from inside |
| Chute driver | Flat on 4 standoffs in the ring of the sorter housing at 168°, top of the standoffs at z 8 | 4× M2×6 |
| Raspberry Pi 3B | Flat under the camera module lid, components up | 4 standoffs, M2.5 |
| Camera with IR LEDs | Clipped into `Flap_Holder`, resting on the LED housings | No screws |
| Flap servo (MG90) | Servo plate of `Flap_Holder` | Servo screws |
| Hall sensor | Pocket in `Motor_Plate`, legs through the slot | – |
| Magnet 6 × 2 mm | Pocket in the disc of `Hub` | – |
| Distribution board, 5 V input | **Not in the model yet**, see [open points](#6-open-points) | – |

### Cable routes

All cables between the modules form one straight bundle on the outside at 224.5°, right beside the column of drivers (239.5°) and
above the notch to the Pi header. CAD changes for this were made on 2026-12-19 and 2026-12-20, nothing is printed or tested with real cables yet.

- **Separators:** the motor plug passes through the 16.4 × 8 mm opening to the driver outside. Tie the motor cable to the floor
  spoke at the edge notches (r 40 and r 60) and pull any spare length outside, never under the cone. Cables from the upper
  separators pass each driver through the hook on the side of `Driver_Holder`.
- **Into the camera module:** through the open notch in the top rim at 224.5° (26 × 5 mm), over the lid and from above onto the pins.
  Tie the bundle to the tab in front of the header. Lay the cables in before the lowest separator goes on.
- **Pi power (W7):** flat across the lid to the Micro-USB side, tied at the two slot pairs.
- **Sorter:** down the outside at 213°, through the pocket between two boxes (12.8 mm wide) and the small opening at the bottom
  (11 mm wide, 12.5 mm high at the tip), then 45° along the ring to the driver at 168°. Keep all cables in the ring flat, because the
  chute turns above them. Do not put a cable tie around the wall posts, the chute passes them with 2.6 mm clearance.
- **5 V input:** cannot come in at table level, as neighbouring boxes are only 0.8 mm apart. It has to come from above the boxes.

| Cable | From → to | Wires |
|---|---|---|
| W1, W2, W3 | Pi → each separator driver | 4 signals |
| W4 | Pi → chute driver | 4 signals |
| W5 | Pi → Hall sensor | OUT, 3.3 V |
| W6 | Pi → servo | 1 signal |
| W7 | Distribution → Pi Micro-USB | 5 V, GND (0.75 mm²) |
| W8 | Distribution → separator drivers, one after the other | 5 V, GND (0.5 mm²) |
| W9 | Distribution → servo | 5 V, GND (0.5 mm²) |
| W10 | Distribution → chute driver and Hall sensor | 5 V, GND (0.5 mm²) |
| W11 | Distribution → Pi GND pin 6 | GND (signal reference) |
| W12 | Pi → camera | 15 cm CSI ribbon, already planned |

Signal wires can be thin (0.14 mm²). Put a plug in every cable that crosses from one module to the next, so the
stack can still be taken apart, and label both ends (W1, W2, …).

The lid is open above the Pi header, so straight Dupont plugs fit (14 mm long, about 14.5 mm left for the bend). Plug them in before the lowest separator goes on,
as it covers the opening (see [cad/README.md](../../cad/README.md#raspberry-pi)).

## 4. Software

One Python program on Raspberry Pi OS Lite (64-bit), started by systemd.

### Libraries

| Job | Library | Why |
|---|---|---|
| Stepper pins, Hall sensor | `python3-lgpio` | Packaged for current Raspberry Pi OS |
| Servo | Kernel PWM through `/sys/class/pwm` | Pulse made in hardware, no extra package |
| Camera | `python3-picamera2` | Official camera library |
| Finding the part in the image | `python3-opencv` | Compare with a picture of the empty flap |
| Recognition | `python3-requests` | Brickognize web API |

`pigpio` is often recommended for this, but its background service is no longer packaged for
Raspberry Pi OS "Trixie". This design does not need it.

### Pi settings

Add to `/boot/firmware/config.txt`:

```ini
dtparam=audio=off            # analogue audio uses the same PWM hardware
dtoverlay=pwm,pin=18,func=2  # servo signal on GPIO 18
```

In `raspi-config`, turn off SPI and the serial port including its login console.
If the camera is not found automatically, also set `camera_auto_detect=0` and `dtoverlay=ov5647`.

### Files

This is the plan for the whole machine. The running version in [code/](../) already covers the flap,
recognition, one separator and automatic mode.

```text
code/
  config.py      pins, speeds, flap angles, thresholds
  motion.py      one thread that steps all four motors
  flap.py        servo
  vision.py      camera, "is there a part?", crop
  recognize.py   Brickognize call
  plan.py        which part goes into which box, log file
  main.py        the sequence below
  test_hw.py     tries each motor, servo, camera and sensor on its own
  safe_off.sh    sets all outputs low after a crash
```

### Sequence

```mermaid
stateDiagram-v2
    [*] --> Home
    Home --> Feed: chute at home, flap level, empty photo taken
    Feed --> Settle: something on the flap
    Feed --> Paused: no part for 60 s
    Paused --> Feed: user refills and continues
    Settle --> Recognise: image is still, photo taken
    Recognise --> Aim: box chosen
    Aim --> Drop: chute in position
    Drop --> Feed: flap empty
    Drop --> Drop: part stuck, tip again (max. 3)
    Drop --> Paused: still stuck
```

1. **Home:** flap level, turn the chute until the Hall sensor triggers, photograph the empty flap.
2. **Feed:** all three separators turn. Each one turns twice as fast as the one above, which spreads the parts out.
   The camera compares small images with the empty flap, about 10 times per second.
3. **Settle:** stop the separators, turn the bottom one back by about 10° so that no part hangs over the edge, wait until two images match, take the full photo. If it shows
   more than one part, send everything to the rest box.
4. **Recognise:** send the cropped photo to Brickognize and look up the box.
5. **Aim:** turn the chute.
6. **Drop:** check that no second part has arrived meanwhile (if so: rest box). Tip the flap 50°, wait, level it, and check
   that it is empty. Then write the log line.

Only one step runs at a time. The separators never run while the chute or flap moves.

### Stepper motors

One thread steps every active motor when its next step is due. At 4 rpm that is one half-step every
3.7 ms. If Linux is late now and then, the motor just runs slightly slower. It must never try
to catch up with fast steps, because then it would lose steps.

```python
import time
import lgpio

# IN1..IN4 as bits 0..3, half-step sequence
SEQ = (0b0001, 0b0011, 0b0010, 0b0110, 0b0100, 0b1100, 0b1000, 0b1001)

class Stepper:
    def __init__(self, chip, pins, direction=1):
        self.chip, self.leader, self.direction = chip, pins[0], direction
        self.phase = 0
        self.interval = None        # seconds per half-step, None = stopped
        self.due = 0.0
        lgpio.group_claim_output(chip, pins, [0, 0, 0, 0])

    def step(self):
        self.phase = (self.phase + self.direction) % 8
        lgpio.group_write(self.chip, self.leader, SEQ[self.phase])
        self.due = time.monotonic() + self.interval   # from now, so no catching up

    def off(self):
        self.interval = None
        lgpio.group_write(self.chip, self.leader, 0)  # no current, motor stays cool
```

Start speeds to try: separators 1 / 2 / 4 rpm from top to bottom, chute 10 rpm with a short ramp.
With the 14-pocket feeder and two separators the software uses 1.14 / 1.6 / 7 rpm since 2026-12-22 (`SPIN_RPM` in `separator.py`).

Why not 4 / 5 / 6: the gap between parts grows with the speed ratio, so 1 : 4 stretches it 4 times and 4 : 6 only
1.5 times. From seeing a part to standing still takes about 0.5 s (estimate). The rim moves 18 mm in that time at
4 rpm and 27 mm at 6 rpm, and parts closer together than that land on the flap as a pair.

### Chute position

- The Hall sensor marks the window of the **rest box (slot 0)**. Slots 1–7 follow in 45° steps. With 16 equal boxes (since 2026-12-26) two share each window, 18° apart, see `share()` in `boxes.py`.
- Nominally one turn is 4096 half-steps, so 512 per box. Many 28BYJ-48 really have about **4076**,
  which would add up to almost 2° of error per turn. The program therefore measures the steps between two
  Hall signals at start-up and uses `slot * steps_per_turn / 8`.
- The chute takes the **shorter way** (since 2026-12-20). After turning backwards it goes 5° too far and then forwards again, which
  removes the gear play. It checks its position when passing the magnet, at the latest after 8 moves.
- `HOME_OFFSET` in `config.py` corrects the gap between the sensor signal and the exact middle of the window.
- If no Hall signal arrives within 1.2 turns, stop and report an error.

### Flap servo

The servo gets a 50 Hz signal with a pulse of about 1.0–2.0 ms. `FLAT_US` and `TILT_US` are found by testing:
start at 1500 µs and move in small steps, with the horn not yet screwed on. Move to 50° (60° hits the camera lens) over about 0.3 s
so that parts slide instead of jump. The horn sits horizontally, see
[cad/README.md](../../cad/README.md#klappe).

### Recognition

```python
import requests

URL = "https://api.brickognize.com/predict/parts/"

def recognize(jpg: bytes):
    """Return (part_id, name, score) or None if unsure or offline."""
    for _ in range(2):
        try:
            r = requests.post(URL, timeout=10,
                              files={"query_image": ("part.jpg", jpg, "image/jpeg")})
            r.raise_for_status()
            items = r.json()["items"]
            if items and items[0]["score"] >= 0.6:      # threshold: tune with real parts
                return items[0]["id"], items[0]["name"], items[0]["score"]
            return None
        except requests.RequestException:
            continue
    return None
```

`None` means rest box, so a lost connection never stops the machine or mixes up a box.

The API needs no key in its public description, but that description currently marks **all** its
prediction addresses as "deprecated" without naming a successor. Everything about the API
therefore stays in `recognize.py`. Check <https://api.brickognize.com/docs> before building.

Use fixed exposure and white balance, otherwise the comparison with the empty flap drifts.
Colours cannot be recognised under IR light, so sort by shape only. Focus the lens to about 38 mm, the distance
from the lens to the flap floor.

### Sorting plan and log

1. **Survey:** the first 150 or so parts are recognised and logged, and all go to the rest box.
2. **Plan:** the 7 most frequent parts get slots 1–7, saved in `plan.json`.
3. **Sort:** everything else goes to the rest box (slot 0).
4. **Next pass:** tip the rest box back in, empty the others. The next 7 come from the log.

One log line per part in `log.csv`: `time, pass, part_id, name, score, slot, photo`.

### If something goes wrong

| Problem | Reaction |
|---|---|
| No internet or low score | Rest box |
| Two parts on the flap | Rest box |
| Part stuck on the flap | Tip up to 3 times, then pause |
| No new part for 60 s | Motors off, pause |
| Hall sensor silent | Motors off, error |
| Program crashes | systemd runs `safe_off.sh`, then restarts the program, which homes again |
| Program hangs | systemd notices the missing sign of life, then as above |

`safe_off.sh` matters because a pin can keep its last state after a crash, and a motor that stays powered gets hot:

```sh
#!/bin/sh
pinctrl set 9,10,11,12,13,16,17,19,20,21,22,23,24,25,26,27 op dl
```

The matching service settings are `Restart=on-failure`, `WatchdogSec=30` and `ExecStopPost=` with the path to
this script. `main.py` must report to systemd regularly, also while it waits for the internet.

## 5. Build and test order

Build it on the table first, before anything goes into the housing.

1. **Power only:** measure 5 V at every plug. Check for shorts between 5 V and GND.
2. **Pi alone:** Wi-Fi, camera picture, settings from above.
3. **One separator motor:** turns smoothly in the right direction. If it only buzzes, check the IN1–IN4 order.
4. **IR light and servo:** LEDs stay on with the light sensors covered, current and heat measured, servo without twitching.
5. **Hall sensor:** measure OUT **before** connecting it to the Pi: 3.3 V without the magnet, near 0 V with it.
6. **Chute:** home, then visit all 8 slots for 10 rounds. It must still point at the middle of the window.
7. **All together while the camera runs:** no under-voltage warning (`vcgencmd get_throttled` shows `0x0`).
8. **Recognition:** 20 known parts by hand on the flap, then set the score threshold.
9. **Install in the stack** and run the first 20 parts under supervision.

If step 7 shows jerky motors, move `motion.py` into its own process first. An ESP32 for the
motors would only be the last fallback; the rest of the program would stay the same.

## 6. Open points

- **Cable routes:** planned in CAD with openings and tie points (2026-12-19), not tested with real cables. Lengths are open.
- **Driver mounts:** designed on 2026-12-16 (one outside on each separator, one in the sorter ring), not printed yet.
  The hole spacing of 30.5 × 27 mm was measured from photos. Check it on a real board before printing all three.
- **Space at the Pi header:** a full row of straight plugs fits in CAD, but the bend of about 21 wires has not been tested.
- **IR LEDs:** current draw and heat in continuous use are not measured.
- **Distribution board and 5 V socket:** no mount in the model yet. The sorter ring does not work, because the supply cable cannot get
  past the boxes. Proposal: a small holder outside on the camera module at about 190–215°. Needs the sizes of the board and socket.
- **Motor directions, servo pulses, score threshold:** can only be set on the real machine. Separator 1 needs the reversed
  step order (`DIRECTION = -1` in `separator.py`).
- **Power:** on 2026-12-17 the Pi briefly reported undervoltage with one motor on its 5 V pin. Build the 5 V distribution
  before adding more motors.
