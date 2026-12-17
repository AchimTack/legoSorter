# legoSorter

Bastelprojekt: eine LEGO-Sortiermaschine. Nicht dafür gedacht, produktiv zu werden.

Ziel ist eine einfache, robuste Maschine aus gestapelten, 3D-gedruckten Modulen
(Bauraum Bambu A1 mini, 180 × 180 × 180 mm).

![Gesamtmaschine](cad/00%20integration/integration.png)

## Aufbau

Die Module stapeln sich von oben nach unten:

1. **Separator** (Vereinzeler, 3 Stück gestapelt): Drehende Kegel trennen die Teile voneinander.
   Antrieb: je ein 28BYJ-48, der ULN2003-Treiber sitzt außen am Gehäuse.
2. **Camera Module** (Kameramodul): Das Teil fällt auf eine Klappe und wird fotografiert. Danach kippt
   ein MG90-Servo die Klappe. Kamera: Raspberry Pi NoIR (CSI, M12-Weitwinkelobjektiv)
   mit zwei IR-LEDs als Licht.
3. **Sorter** (Sortiermodul): Ein drehender Trichter (28BYJ-48 direkt auf der Achse, Hallsensor
   fürs Homing) leitet das Teil in eine von 8 Boxen (je 45°: 7 Sortierboxen und eine tiefere Restbox),
   die rundum am Gehäuse eingehängt sind.

**Elektronik:** Ein Raspberry Pi 3B steuert alles: Kamera, Bilderkennung über die Brickognize-API,
die vier Stepper, den Servo und den Hallsensor. Ein ESP32 ist nicht nötig.
Verkabelung und Softwareplan: [code/ELECTRONICS_v2.md](code/ELECTRONICS_v2.md).

**Sortierlogik:** Mehrere Durchgänge. Im ersten Durchgang werden ca. 150 Teile
erfasst, danach werden die 7 häufigsten Teile sortiert (Box 8 = Rest). Die weiteren Durchgänge
werden aus dem Log berechnet.

**Maße:** 398 mm hoch, Ø 340 mm mit Boxen (Restbox ragt weiter heraus).

## Stand (2026-12-17)

- **Läuft auf dem Tisch:** Kamera, Klappe und ein Separator am Pi 3B. Im Automatikmodus dreht die Scheibe langsam,
  stoppt bei einem Teil, lässt es über Brickognize erkennen, wirft es ab und dreht weiter.
- **CAD:** alle Module konstruiert und im Stapel auf Kollisionen geprüft.
- **Fehlt noch:** Separator 2 und 3, Sortiermodul (Schütte, Hallsensor), Sortierlogik und Log.
- **Offen:** eigene 5-V-Versorgung. Am Pi gab es schon mit einem Motor kurz Unterspannung. Das WLAN des Pi ist schwach.

## Ordner

| Pfad | Inhalt |
|---|---|
| [cad/](cad/README.md) | SolidCraft-Modelle (`.sc`), Exporte (`.step`, `.3mf`), Vorschaubilder; Details zu Konstruktion, Druck und Montage |
| [code/ELECTRONICS_v2.md](code/ELECTRONICS_v2.md) | Elektronik- und Softwareplan mit [Schaltplan](code/wiring_v2.svg) |
| [code/camera_module/](code/camera_module/SETUP.md) | Software auf dem Pi: Testseite mit Automatikmodus, Einrichtung und Verkabelung |
| [web/](web/) | Interaktive Erklärseite mit 3D-Modell |
| [reference/](reference/) | Referenzfotos |
| [stueckliste.md](stueckliste.md) | Material, Schrauben und Kosten |
| [druckliste.html](druckliste.html) | Druckreihenfolge zum Abhaken (im Browser öffnen) |

Ältere Stände (`cad_backup/`, `archiv/`) liegen nur lokal und werden nicht committet.
