# legoSorter

Bastelprojekt: eine LEGO-Sortiermaschine. Nicht dafür gedacht, produktiv zu werden.

Ziel ist eine einfache, robuste Maschine aus gestapelten, 3D-gedruckten Modulen
(Bauraum Bambu A1 mini, 180 × 180 × 180 mm).

![Gesamtmaschine](cad/integration/integration.png)

## Aufbau

Die Module stapeln sich von oben nach unten:

1. **Feeder** (Vereinzeler, 3 Stück gestapelt): Drehende Kegel trennen die Teile voneinander.
   Antrieb: 28BYJ-48 mit ULN2003 an einem ESP32.
2. **Camera Module** (Kameramodul): Das Teil fällt auf eine Klappe und wird fotografiert. Danach kippt
   ein MG90-Servo die Klappe. Kamera: Raspberry Pi NoIR (CSI, M12-Weitwinkelobjektiv)
   mit weißer LED-Beleuchtung.
3. **Sorter** (Sortiermodul): Ein drehender Trichter (28BYJ-48 direkt auf der Achse, Hallsensor
   fürs Homing) leitet das Teil in eine von 8 Boxen (je 45°: 7 Sortierboxen und eine tiefere Restbox),
   die rundum am Gehäuse eingehängt sind.

**Elektronik:** Ein Raspberry Pi 3B macht die Bilderkennung über die Brickognize-API.
Ein ESP32 steuert die Stepper und den Servo und hängt per UART (GPIO) am Pi.

**Sortierlogik:** Mehrere Durchgänge. Im ersten Durchgang werden ca. 150 Teile
erfasst, danach werden die 7 häufigsten Teile sortiert (Box 8 = Rest). Die weiteren Durchgänge
werden aus dem Log berechnet.

**Maße:** 398 mm hoch, Ø 340 mm mit Boxen (Restbox ragt weiter heraus).

## Stand (2026-12-15)

- CAD: alle Module konstruiert und im Stapel auf Kollisionen geprüft.
- Das Sortiermodul ist noch nicht gedruckt.
- Offen: Höhe des Kameraobjektivs messen (höchstens 20,7 mm über der Platine, siehe
  [Klappe](cad/README.md#klappe)).
- Firmware: bisher nur ein Testprogramm für den Vereinzeler-Motor. Kamera, Klappe, Schütte
  und Sortierlogik fehlen noch.

## Ordner

| Pfad | Inhalt |
|---|---|
| [cad/](cad/README.md) | SolidCraft-Modelle (`.sc`), Exporte (`.step`, `.3mf`), Vorschaubilder; Details zu Konstruktion, Druck und Montage |
| [cad/archiv/](cad/archiv/) | Ältere Modellstände |
| [code/](code/) | Firmware (Arduino/ESP32) |
| [reference/](reference/) | Referenzfotos |
| [stueckliste.md](stueckliste.md) | Material, Schrauben und Kosten |

## Firmware

`code/feeder_motor/feeder_motor.ino` lässt den Vereinzeler-Motor langsam
und endlos drehen (Bibliothek AccelStepper). Die Verkabelung steht im Dateikopf.
