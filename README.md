# legoSorter

Bastelprojekt: eine LEGO-Sortiermaschine. Nicht dafür gedacht, produktiv zu werden.

Ziel ist eine einfache, robuste Maschine aus gestapelten, 3D-gedruckten Modulen
(Bauraum Bambu A1 mini, 180 × 180 × 180 mm).

## Aufbau

Die Module stapeln sich von oben nach unten:

1. **Vereinzeler** (3 Stück gestapelt): Drehende Kegel trennen die Teile voneinander.
   Antrieb: 28BYJ-48 mit ULN2003 an einem ESP32.
2. **Kameramodul**: Das Teil fällt auf eine Klappe und wird fotografiert. Danach kippt
   ein MG90-Servo die Klappe. Kamera: Raspberry Pi NoIR (CSI, M12-Weitwinkelobjektiv)
   mit weißer LED-Beleuchtung.
3. **Schüttenmodul** *(geplant)*: Eine drehende Schütte mit 28BYJ-48 und
   Hallsensor fürs Homing.
4. **Bucket-Ring** *(geplant)*: Ø320 × 100 mm, 7 kleine Behälter (je 40°) und
   1 Restbehälter (80°).

**Elektronik:** Ein Raspberry Pi 3B macht die Bilderkennung über die Brickognize-API.
Ein ESP32 steuert die Stepper und den Servo und hängt per USB-Seriell am Pi.

**Sortierlogik:** Mehrere Durchgänge. Im ersten Durchgang werden ca. 150 Teile
erfasst, danach werden die 7 häufigsten Teile sortiert. Die weiteren Durchgänge
werden aus dem Log berechnet.

## Ordner

| Ordner | Inhalt |
|---|---|
| `cad/` | SolidCraft-Modelle (`.sc`) plus Exporte (`.step`, `.3mf`, Vorschaubilder) |
| `code/` | Firmware (Arduino/ESP32) |
| `reference/` | Referenzmaterial und Prompts |

## CAD – aktueller Stand (2026-12-13)

Die aktuellen Modelle tragen keine Versionsnummer mehr. Ältere Stände liegen in
`cad/archiv/` (Kameramodul v01–v04, Vereinzeler v02–v05).

| Modul | Datei | Stand |
|---|---|---|
| Vereinzeler | `cad/vereinzeler/vereinzeler.*` | Stifte bei 45°/225°/315°, **ohne** Kegel-Facetten (= ehem. v05) |
| Kameramodul | `cad/kameramodul/kameramodul.*` | Klappe kippt **zur Mitte** (= ehem. v04) |

**Kameramodul – Klappe:** Die Klappe dreht um eine Querachse bei lokal x = 58, z = 37
(10 mm innerhalb der Klappenmitte) und kippt das Teil in Richtung Maschinenmitte, also zur
Drehachse der Schütte. Der MG90 sitzt seitlich (−y) an einer eigenen Servoplatte des
Klappenhalters, die mit zwei Rippen am Vorhang hängt und in den Deckel geklebt wird
(der Kamerasteg im Deckel ist dafür bis y −40 verbreitert). Der Vorhang hat auf dieser
Seite eine Aussparung R 17,5 für Horn und Hornsteg. Das innere Ende der Klappe ist ganz
offen, ohne Lippe. Davor hängt eine feste Innenwand des Klappenhalters (x 33,5–35,5,
ab z 35 bis zum Deckel). Sie hält springende Teile in der Klappe; beim Kippen sinkt das
Klappenende darunter weg, und das Teil rutscht hinaus. Beide Seitenwände sind 12 mm hoch. Die Fangwand
und die Servowand der Klappe sind entfallen, und die Prallrampe beginnt erst bei x 83.
Geprüft ist die Klappe bei 0–80° Kippung ohne Kollision. Empfohlen sind 50–60°: Dann
steht die äußere Klappenkante bei z ≈ 67, also etwa 7 mm unter dem Objektiv.

Das Kameramodul bindet den Vereinzeler live als Komponente `Vereinzeler` ein
(`../vereinzeler/vereinzeler.sc`). Änderungen am Vereinzeler kommen also auch im
Kameramodul an.

**Raspberry Pi im Kameramodul:** Der Pi 3B liegt flach unter dem Deckel hinter dem
Servo, Bauteile nach oben, die lange Kante in Kabelrichtung. Er hängt an 4 Domen
(Ø6 × 23 mm, Bohrung Ø2,2 für M2,5) am Deckel. Über dem Pi sind die Deckelfenster
geschlossen. Die Kamera ist um 90° gedreht, ihre Buchse zeigt zum Pi. Das CSI-Kabel
(14 cm, ca. 11 cm gebraucht) geht durch den Schlitz an der Kamera, liegt flach auf
dem Deckel und fällt durch den zweiten Schlitz senkrecht in die CAMERA-Buchse,
ohne Knick am Ende. Die SD-Seite zeigt zum Servo; dafür hat eine Halterrippe eine
Kerbe. Die USB/LAN-Seite liegt 1 mm vor der Gehäusewand, USB ist also nicht steckbar:
Der ESP32 hängt per UART an den GPIOs (TX/RX, beide 3,3 V). Strom über Micro-USB
(Stecker zeigt zur Seite und ist frei) oder 5 V über GPIO. An der GPIO-Leiste nur
gewinkelte Stecker oder angelötete Kabel: Gerade Dupont-Stecker stoßen an den Deckel.

**Drucklage Gehäuse:** Das Gehäuse muss auf dem Bett um −29° gedreht liegen (Ausbuchtung
in der freien Bettecke), dann ist es 175,2 × 175,2 mm groß. Das exportierte
`kameramodul.3mf` ist schon so gedreht (Stand v03 geprüft); in Modelllage wären es 195,6 mm.

**Stapeln:** Säulen Ø10 bei r = 92 mm. Oben sitzen Zapfen Ø5 × 4 mm (Fase 0,6),
unten Bohrungen Ø5,4 × 5 mm.

**Archiv:**
- `cad/archiv/vereinzeler/`: v02, v03, v04 (v04 = v03 + Facetten, ohne 225°-Stift, verworfen), v05 (Snapshot des aktuellen Stands)
- `cad/archiv/kameramodul/`: v01, v02, v03 (Ausbuchtung, Klappenhalter separat), v04 (Snapshot des aktuellen Stands)

## Firmware

`code/vereinzeler_motor/vereinzeler_motor.ino` lässt den Vereinzeler-Motor langsam
und endlos drehen (Bibliothek AccelStepper). Die Verkabelung steht im Dateikopf.
