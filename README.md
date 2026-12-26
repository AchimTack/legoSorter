# legoSorter

**Version 0.2** · Bastelprojekt: eine LEGO-Sortiermaschine. Nicht dafür gedacht, produktiv zu werden.

Ziel ist eine einfache, robuste Maschine aus gestapelten, 3D-gedruckten Modulen
(Bauraum Bambu A1 mini, 180 × 180 × 180 mm). Sortiert werden vor allem kleine Technic-Teile.

![Gesamtmaschine](cad/00%20integration/integration.png)

## Aufbau

Die Module stapeln sich von oben nach unten:

1. **Feeder** (Zuführung, v2): Eine um 50° geneigte Scheibe mit 14 Taschen hebt einzelne Teile
   aus einer Vorratswanne (0,3 l) in einen Fallschacht, zwei Rampen bremsen den Fall.
2. **Separator** (Vereinzeler, 2 Stück gestapelt): Drehende Kegel mit Stegen und ein gebogener Abweiser
   trennen die Teile voneinander. Die obere Scheibe dreht schneller als die untere.
   Antrieb: je ein 28BYJ-48, der ULN2003-Treiber sitzt außen am Gehäuse.
3. **Camera Module** (Kameramodul v2, geschlossener Schacht): Das Teil fällt auf eine Klappe und wird
   fotografiert (Raspberry Pi CSI-Kamera, zwei weiße 3-mm-LEDs als indirektes Licht). Danach kippt ein MG90-Servo die Klappe.
4. **Sorter** (Sortiermodul): Eine drehende Schütte (28BYJ-48 direkt auf der Achse, Hallsensor
   fürs Homing) leitet das Teil in eine von 8 Boxen (je 45°: 7 Sortierboxen und eine tiefere Restbox),
   die mit Schwalbenschwänzen rundum am Gehäuse eingehängt sind. Alternativ 14 halbe Boxen aus gelasertem Karton mit einer
   schmalen Schütte, siehe [cad/README.md](cad/README.md#doppelte-boxen-schmale-schütte-und-papierboxen-2026-12-25).

**Elektronik:** Ein Raspberry Pi 3B steuert alles: Kamera, Bilderkennung über die
[Brickognize](https://brickognize.com/)-API, die Stepper, den Servo und den Hallsensor. Kein ESP32.
Verkabelung und Softwareplan: [code/docs/ELECTRONICS_v2.md](code/docs/ELECTRONICS_v2.md).

**Sortierlogik:** Auf der Weboberfläche des Pi wählt man bis zu 7 Teile aus (14 mit schmaler Schütte), die je eine eigene Box bekommen,
alles andere landet in der Restbox. Jedes erkannte Teil wird geloggt.

**Maße:** ca. 330 mm hoch ohne Feeder, ca. 456 mm mit Feeder; Ø 340 mm mit Boxen.

## Stand v0.2 (2026-12-20)

- **Erster echter Sortierlauf hat funktioniert:** Feeder, zwei Separatoren, Kamera, Klappe und Schütte laufen
  zusammen am Pi. Bester Messlauf: 22 Teile in 233 s, ein Doppelteil.
- **Vereinzelung** ist noch die Schwachstelle: Mit den alten Scheiben landeten 8 von 31 Mal mehrere Teile gleichzeitig.
  Gegenmittel (Drehzahlen, Zurückdrehen) laufen auf dem Pi; ein Umbau des Separators ist konstruiert.
- **Neu in CAD, noch nicht gedruckt:** Separator-Umbau gegen Hängenbleiben, Kameramodul v2, Feeder v2 (2026-12-22),
  PTFE-Gleitpunkte (Mausfüße) an Nabe, Feeder-Scheibe und Separator, gerade Kabellinie zum Pi.
- **Offen:** eigene 5-V-Versorgung (der Pi meldet zeitweise Unterspannung), schwaches WLAN des Pi,
  Feeder-Link in `integration.sc` aktualisieren, schnellerer Zyklus noch nicht mit Teilen getestet.

## Ordner

| Pfad | Inhalt |
|---|---|
| [cad/](cad/README.md) | SolidCraft-Modelle (`.sc`), Build-Skripte (`*_build.py`), Exporte (`.step`, `.3mf`), Vorschaubilder; Details zu Konstruktion, Druck und Montage |
| [code/docs/ELECTRONICS_v2.md](code/docs/ELECTRONICS_v2.md) | Elektronik- und Softwareplan mit [Schaltplan](code/docs/wiring_v2.svg) |
| [code/](code/) | Software auf dem Pi: Weboberfläche mit Automatikmodus, Erkennung, Boxwahl, Log; Einrichtung und Verkabelung in [code/docs/SETUP.md](code/docs/SETUP.md) |
| [web/](web/) | Interaktive Erklärseite mit 3D-Modell |
| [reference/](reference/) | Referenzfotos |
| [stueckliste.md](stueckliste.md) | Material, Schrauben und Kosten |
| [druckliste.html](druckliste.html) | Druckreihenfolge zum Abhaken (im Browser öffnen) |

Ältere Stände (`cad_backup/`, `archiv/`) liegen nur lokal und werden nicht committet.
