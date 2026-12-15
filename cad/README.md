# CAD – aktueller Stand (2026-12-15)

Überblick über die Maschine: [../README.md](../README.md). Die aktuellen Modelle tragen
keine Versionsnummer, ältere Stände liegen in [archiv/](archiv/).

## Dateien

| Modul | Modell | Druckdateien (`.3mf`) | Stand |
|---|---|---|---|
| Feeder (Vereinzeler) | `feeder/feeder.sc` | `feeder` (ganze Baugruppe inkl. Motor, in Modelllage), `feeder_funnel` | Stifte bei 45°/225°/315°, **ohne** Kegel-Facetten; Trichter neu (2026-12-14) |
| Camera Module (Kameramodul) | `camera_module/camera_module.sc` | `_housing` (noch drehen, s. u.), `_lid`, `_flap_holder`, `_flap` | Klappe kippt **zur Mitte**, Achse bei x 54 (2026-12-15) |
| Sorter (Sortiermodul) | `sorter/sorter.sc` (aus `sorter_build.py`) | `_housing`, `_chute`, `_hub`, `_motor_plate`, `_box` (7×), `_rest_box` | neu (2026-12-15), noch nicht gedruckt |
| Gesamtmaschine | `integration/integration.sc` | – | alle Module gestapelt (2026-12-15) |

**Links:** `feeder.sc`, `camera_module.sc` und `sorter.sc` sind eigenständig und enthalten keine
Links. Nur `integration.sc` verlinkt die Module, jedes einzeln und über relative Pfade. Die
Moduldateien daher nicht verschieben oder umbenennen.

### Namen

Dateien, Körper und Features heißen in den Modellen englisch, die Texte hier bleiben deutsch:

| Modul | Körper im Modell |
|---|---|
| Feeder | `Housing` (Gehäuse), `Cone` (Kegel), `Deflector` (Abweiser), `Funnel` (Trichter), `Motor_28BYJ48` |
| Camera Module | `Camera_Housing` (Gehäuse), `Lid` (Deckel), `Flap` (Klappe), `Flap_Holder` (Klappenhalter) |
| Sorter | `Sorter_Housing` (Gehäuse), `Chute` (Schütte), `Hub` (Nabe), `Motor_Plate` (Motorplatte), `Motor_Shaft` (Motorwelle), `Box`, `Rest_Box` (Restbox) |

Die Modelle im Archiv behalten ihre alten deutschen Namen.

## Gesamtmaschine

Vorschau `integration.png`. Von unten: Sortiermodul (z 0),
Kameramodul (z 109), Vereinzeler 1–3 (z 214, 274, 334). Höhe 398 mm inkl. Zapfen (vorher 416).
Fünf direkt verlinkte Komponenten: `Sorter`, `Camera_Module`, `Feeder_1`, `Feeder_2`, `Feeder_3`.
Nach Änderungen an einem Modul nur in `integration.sc` die Links aktualisieren und speichern.
Die Parameter `H_Sorter`, `H_Camera` und `H_Feeder` setzen die Höhe aller Module über dem Sortiermodul.
Geprüft: keine Überschneidung zwischen den 33 Körpern.

### Stapelzapfen

Säulen Ø10 bei r = 92 mm. Oben sitzen Zapfen Ø5 × 4 mm (Fase 0,6),
unten Bohrungen Ø5,4 × 5 mm.

## Feeder (Vereinzeler)

### Trichter

Der Trichter liegt außen am
Gehäuse zwischen 76° und 142,3° (innen r 88,3, 0,7 mm Luft zur Wand). Vorschau: `feeder.png`.

- **Außenwand:** zwei gerade, senkrechte Flächen statt der Rundung (Knick bei 109°,
  Abstand 110 mm zur Achse, Wand 2 mm). Innen bleibt mindestens r 108 frei.
- **Rutschflächen:** dieselben zwei Ebenen wie vorher. Die Fangrampe unter dem Auswurf
  hat 48° und führt entlang der Wand; die Abgaberampe hat 38° und kippt die Teile nach
  innen in den Einlass des Moduls darunter. Beide Böden sind 2 mm dick.
- **Zunge** (r 87,8…88,3, 120°–138,5°) verlängert die Abgaberampe bis 0,2 mm an die Wand.
  Sie ragt nicht mehr ins Fenster, damit der Trichter senkrecht eingesetzt werden kann.
- **Stapeln:** Die Oberkante liegt parallel zur Unterseite des Trichters darüber, mit
  1,0 mm Luft (senkrecht zur Rampe), und ist auf z 60 begrenzt. Der Trichter ragt also nicht
  über den Gehäuserand hinaus. Geprüft ohne Kollision mit Gehäuse, Kegel, Abweiser und
  Trichter oben/unten sowie im Kameramodul (Abstand zum Klappenhalter 1,9 mm).
- **Befestigung:** zwei radiale M3×10 Senkkopf (ISO 10642, aus dem Sortiment), **von innen
  nach außen**, Mutter außen. Beide gehen durch das **eigene** Gehäuse:
  - links bei 72,4°, z 45;
  - rechts bei 145,9°, z 20.
  Je eine flache Lasche (3 mm, 12 × 12 mm) an den Stirnwänden liegt mit 0,2 mm Luft außen
  am Gehäuse, Loch Ø3,4. Im Gehäuse sitzt eine 90°-Senkung Ø6, sodass der Kopf innen
  bündig ist und keine Teile hängen bleiben. Der rechte Kopf liegt 1,9 mm über dem Kegel.
- **Montage (von unten nach oben):** Gehäuse aufsetzen, den Trichter senkrecht von oben
  über das Gehäuse schieben, beide Schrauben von innen setzen, Muttern außen. Dann das
  nächste Modul. Der senkrechte Weg ist kollisionsfrei geprüft.
- **Druck:** auf der Unterseite der Fangrampe (≈ 25 cm² Auflage), ohne Stützen. Alle nach
  unten zeigenden Flächen stehen mindestens 38° über der Waagerechten (Unterseite
  Abgaberampe 38°, Stirnwand innen 42°, Laschen 42–45°); Bambu setzt erst unter 30°
  Stützen. `feeder_funnel.3mf` ist schon so gelegt.

## Camera Module (Kameramodul)

`camera_module.sc` enthält nur das Kameramodul. Das Zusammenspiel mit dem Vereinzeler
darüber (Trichter, Zapfen) in `integration.sc` prüfen.

### Klappe

Die Klappe dreht um eine Querachse bei lokal x = 54, z = 37
(10 mm innerhalb der Klappenmitte) und kippt das Teil in Richtung Maschinenmitte, also zur
Drehachse der Schütte. Das innere Ende der Klappe ist ganz offen, ohne Lippe. Beide
Seitenwände der Klappe sind 12 mm hoch und fallen außen auf die 4 mm niedrigere Außenwand ab (z 40), alle Wände 1,2 mm, der V-Boden 1,2 mm in der Mitte
(10,7 g statt 13,0 g). Auf der Servoseite sitzt eine **runde Abweiserscheibe** (R 17 um die
Drehachse, 3 mm, unten gerade bei z 30). Sie füllt den Horn-Freistich der Seitenwand mit
0,5 mm Luft und dreht mit, so bleibt zum Servo hin kein großes Loch. Das Servohorn wird
waagerecht an die Scheibe geschraubt (Löcher Ø1,5 bei x 43 und 65, ±11 mm um die Achse);
die Ruhelage des Servos also in der Software um 90° gegenüber dem alten senkrechten Horn
versetzen. Die Hornschraube erreicht man durch das Ø4,5-Loch in der Klappenwand.
Geprüft ist die Klappe bei 0–90° Kippung ohne Kollision mit dem Halter. Empfohlen sind
**60°**: Dann steht die äußere Klappenkante bei z 69,7, und der Spalt zur Innenwand, durch den
die Teile rutschen, ist rechnerisch ca. 18 mm. Das Klappenende bleibt über z 19,5 (vorher 15,8).
**Offen:** Die Kamera (M12-Objektiv 1,7 mm, ohne IR-LED-Platinen) ist nicht modelliert. Für 60° mit 3 mm
Luft darf das Objektiv höchstens 20,7 mm über die Platinenvorderseite ragen; sonst flacher kippen
oder die Kamera auf den Deckel setzen (6,6 mm höher).

### Klappenhalter

Ein einziges Teil, offener
Schacht ohne doppelte Wände (Vorschau: `camera_module_flap_holder.png`). Aufgabe: das
fallende Teil sicher auf der Klappe halten, damit es fotografiert werden kann, und es beim
Kippen nur nach innen freigeben.

- **Deckplatte** 5 mm, U-förmig um die Kamera (offen zur Trichterseite), liegt flach
  unter dem Deckel.
- **Zwei Seitenwände** (y ±21,6…23,6, 1,6 mm Luft zur Klappe), je eine durchgehende Platte
  von der Innenwand bis in die Ausbuchtung. Die obere Außenkante folgt der Trichterkontur
  und läuft jetzt gerade bis zur Deckplatte durch (die zwei Kerben vorne sind weg).
- **Innenwand** x 33,5–35,5, ab z 35 bis zum Deckel, unten mit einem **Dichtbogen**:
  Kreisbogen R 17,9 um die Klappenachse von 22° über der Waagerechten bis hinunter auf z 31,7. Die
  Klappe (äußerster Radius innen 17,5) streicht mit 0,4 mm daran vorbei, in
  Ruhelage steht die Wandkante nur 0,5 mm über dem Klappenboden (schräg gemessen max. 1,2 mm). Beim Kippen taucht das Klappenende unter
  dem Bogen weg und gibt die Teile frei. Oberseite 60° schräg, damit nichts liegen bleibt.
- **Außenschild:** Die Außenseite unter der Prallrampe war offen (z 44–62); dort konnten
  abprallende Teile in die Ausbuchtung springen. Jetzt geschlossen bis z 49 (unten innen leicht abgeschrägt): senkrechte
  Wand x 88,5–90,5 von der Prallrampe abwärts, ohne Lippe. Die Klappenkante (R 36,7)
  schwenkt mit ca. 0,4 mm Luft darunter durch.
- **Prallrampe** ab x 83 zwischen den Seitenwänden.
- **Servoplatte** (−y, 4 mm) mit MG90-Ausschnitt und zwei Rippen bis zur Seitenwand.
  Die −y-Seitenwand hat einen Freistich R 17,5 für Horn und Abweiserscheibe.
- **Befestigung:** 4× M3×8 Senkkopf von oben durch den Deckel, direkt in Kernlöcher Ø2,5
  der Deckplatte (5 mm). Die Mutternester sind entfallen: Mit der Mutter oben im Halter
  klemmte die Schraube nur den Deckel, und der Halter hing lose.
- **Geprüft:** Klappe bei 0–90° Kippung (15 Stellungen, kleinster Abstand 0,38 mm) ohne Kollision mit Halter,
  Kamera-Gehäuse, Deckel und Trichter. Halter ohne Kollision mit Deckel, Kamera-Gehäuse
  (0,4 mm) und Trichter (1,9 mm).
- **Druck:** Halter kopfüber, Deckplatte aufs Bett; Klappe aufrecht auf dem flachen
  Boden (z 30), Scheibe steht mit ihrer geraden Kante mit auf dem Bett. Beide ohne Stützen.
  `camera_module_flap_holder.3mf` und `camera_module_flap.3mf` sind schon so gelegt.

### Raspberry Pi

Der Pi 3B liegt flach unter dem Deckel hinter dem
Servo, Bauteile nach oben, die lange Kante in Kabelrichtung. Er hängt an 4 Domen
(Ø6 × 23 mm, Bohrung Ø2,2 für M2,5) am Deckel. Über dem Pi sind die Deckelfenster
geschlossen. Die Kamera ist um 90° gedreht, ihre Buchse zeigt zum Pi. Das CSI-Kabel
(14 cm, ca. 11 cm gebraucht) geht durch den Schlitz an der Kamera, liegt flach auf
dem Deckel und fällt durch den zweiten Schlitz senkrecht in die CAMERA-Buchse,
ohne Knick am Ende. Beide Schlitze liegen auf lokal y 0 (x 50 und x −24,3), das Kabel
läuft also schnurgerade. Platine lokal x −64,3…20,7, y −44,5…11,5: SD-Seite zur Klappe,
HDMI-Kante auf der +y-Seite, GPIO auf der −y-Seite (korrigiert 2026-12-15, vorher war der
Pi spiegelverkehrt angenommen). `camera_module_lid.3mf` liegt mit der Oberseite
auf dem Bett. Die USB/LAN-Seite
liegt 3 mm vor der Gehäusewand (0,9 mm Luft zur Deckelauflage beim Einsetzen),
USB ist also nicht steckbar:
Der ESP32 hängt per UART an den GPIOs (TX/RX, beide 3,3 V). Strom über Micro-USB
(Stecker zeigt zur Seite und ist frei) oder 5 V über GPIO. An der GPIO-Leiste nur
gewinkelte Stecker oder angelötete Kabel: Gerade Dupont-Stecker stoßen an den Deckel.

### Drucklage Gehäuse

`camera_module_housing.3mf` liegt in Modelllage und ist so 182,8 × 190,3 mm groß, also zu groß
fürs Bett. Im Slicer um **45°** drehen (Ausbuchtung in einer Bettecke), dann sind es
175,2 × 175,2 mm.

## Sorter (Sortiermodul)

Vorschau `sorter.png`, Schnitt `sorter_section.png`.
H 109 mm (v01: 172 mm, v02: 127 mm), mit Boxen Ø 340 mm (Ø 357 über die Griffe, Restbox ragt bis r 234). Das Kameramodul sitzt mit seinen drei
Bohrungen auf den Zapfen der Säulen (78,5°/168,5°/258,5°, r 92); zusammengesetzt sind beide nur in `integration.sc`.

- **Gehäuse:** Mantel r 85,6…87,6 mit 8 Spitzbogen-Fenstern zwischen den Säulen, innen ein
  Turm für den Motor. Im Ringraum (z 3…ca. 18 außen, innen bis ca. 25) ist Platz für ESP32 und ULN2003-Treiber. Kabel
  gehen durch die 5 kleinen Öffnungen unten zwischen den Boxen.
- **Schütte:** gerade Rutschfläche 34°, Öffnung oben r 48, Auslauf 38 mm breit bei r 83
  (2,6 mm radiale Luft zum Mantel). Die Wände
  laufen zum Auslauf hin zusammen. Sie ragt 16 mm ins Kameramodul.
  Der Auslauf liegt auf z 28 (v02: z 40).
  Der Parameter `phi_S` dreht sie im Modell.
- **Nabe:** Doppel-D-Bohrung für die Motorwelle, 3× M3×10 Senkkopf von oben durch die Rutsche.
- **Motorplatte:** 3× M3×10 in den Turm, Motor mit 2× M3×8 + Mutter von unten an der Platte.
- **Homing:** Magnet 6×2 in der Nabenscheibe (r 21, Tasche Ø6,2 × 2,2), A3144 in der Tasche der Motorplatte,
  Beinchen durch den Schlitz, 1 mm Luft. Bei Magnet über Sensor zeigt der Auslauf mittig auf ein
  Fenster. Jede Box weiter sind 512 Halbschritte (4096 pro Umdrehung).
- **Boxen:** 45 mm hoch, Einlaufkante aber nur bei ca. z 19 (v02: ca. z 31), sie stauen also früher zurück; 7 gleiche (ca. 0,22 l, bis r 170) und 1 Restbox (ca. 0,47 l, bis r 225), eingehängt auf
  Haken: 4 mm anheben und herausziehen. Alle passen an jeden Platz. Die Restbox sitzt im
  Modell am Fenster der Home-Position.
- **Montage:** Motor an Platte, Platte auf Turm, Nabe an Schütte schrauben, beides zusammen
  von oben auf die Welle stecken, Kameramodul aufsetzen.
- **Geprüft (CAD):** keine Überschneidung im Stapel; Schütte in 15°-Schritten rundum frei
  (Gehäuse: radial 2,6 mm, über der Auslaufschwelle 1,46 mm; Klappenhalter 8,0 mm); Klappe bei 0–90° Kippung mindestens 3,6 mm
  über der Schütte.
- **Druck:** alles ohne Stützen, die 3MF-Dateien liegen schon richtig. Das Gehäuse ist
  176,1 × 176,1 × 113 mm groß: nur ein schmaler Brim passt (max. ca. 1,5 mm). Box 7× und Restbox 1× drucken.
  Die Schütte liegt auf der Unterseite der Rutschfläche.
- **Maße ändern:** `cad/sorter/sorter_build.py` erzeugt das ganze Modell neu.

## Verschraubung statt Kleben

Alle Fügungen sind lösbar mit M3-Senkkopfschrauben.
Den Klappenhalter halten 4× M3×8 (siehe dort). Am Vereinzeler halten zwei M3×10 mit Mutter den
Trichter (siehe dort), und zwei M3×8 halten den Abweiser von außen durch die Wand
(Kernloch Ø2,5 statt der Zapfen). Die Abweiser-Schrauben liegen hinter dem Trichter:
Den Abweiser also vor dem Trichter montieren.

## Archiv

Die Archivmodelle sind Momentaufnahmen. Einige verlinken auf Dateien, die
es im Archiv nicht gibt (z. B. `vereinzeler.sc`): beim Öffnen die Links nicht aktualisieren.

| Ordner | Stände |
|---|---|
| `archiv/vereinzeler/` | v02, v03, v04 (v03 + Facetten, ohne 225°-Stift, verworfen), v05 (v03 + 225°-Stift, ohne Facetten), v06 (letzter Stand mit altem Trichter und einer Schraube) |
| `archiv/kameramodul/` | v01, v02, v03 (Ausbuchtung, Klappenhalter separat), v04 (Stand 2026-12-13), v05 (letzter Stand mit Mutternestern und offenem Klappenspalt; `.3mf` ist das alte Bambu-Projekt), v06 (Klappenachse x 58, passt zu Sortiermodul v02) |
| `archiv/sorter/` | v01 (172 mm hoch, Rutsche 38°), v02 (127 mm hoch, Auslauf z 40) |
