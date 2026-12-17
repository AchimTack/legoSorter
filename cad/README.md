# CAD v2 – Feedback eingearbeitet (2026-12-16)

Aktueller Stand mit den Änderungen aus dem Feedback. Der Stand davor liegt nur lokal in `cad_backup/`.

## Änderungen gegenüber `cad_backup/`

| Teil | Neu | Warum |
|---|---|---|
| Name | `feeder` heißt jetzt `separator` | „Feeder“ bleibt frei für eine spätere Zuführung |
| Separator `Housing` | Einlassfenster rechts 1,8 mm breiter | Die Fensterkante stand ca. 1,4 mm vor der Trichterwand, Teile konnten hängen bleiben |
| Separator `Housing` | 38 Schlitze 3 mm breit statt Löcher Ø10, keine Schlitze nach dem Einlass (141–200°) | Kleine Teile passen nicht mehr durch, druckt ohne Überhang |
| Separator `Deflector` | 17 statt 13 mm hoch (2,1 mm Luft zum Modul darüber) | Gestapelte Teile rutschen schlechter darüber |
| `Camera_Housing` | 10 Spitzbogen-Fenster (31,5 mm breit, z 18–84) statt geschlossener Wand, Lüftungsschlitze entfallen | IR-LEDs, und der Klappenhalter schirmt die Klappe ab. 120 statt 154 cm³ (−34 cm³) |
| `Flap_Holder` | Kamera wird ohne Schrauben eingeklipst und sitzt auf den LED-Gehäusen, Deckplatte an Kamera und Kabel ausgespart, äußere Schrauben auf x 77. Auflagen für LED-Streifen entfallen | Licht kommt von den IR-LEDs am Kameramodul |
| `Lid`, `Gap_Cover` | Keine Kameradome mehr, Kabelschlitz bei x 42,9, Fenster für den Kühlkörper (Deckel 19 × 34 mm, Blende 14,5 × 15 mm), äußere Halterschrauben auf x 77. Deckel über der GPIO-Leiste offen, zwei neue Speichen | Platz für die LED-Platinen, GPIO-Pins von oben erreichbar |
| `Motor_Plate` | Gleitring r 24,4–27,5, 0,3 mm Luft zur Nabe | Begrenzt das Kippen der Schütte auf ca. 1 mm am Auslauf (Luft dort 1,46 mm) |
| `Sorter_Housing`, Boxen | Senkrechter Schwalbenschwanz statt Haken | Die Haken waren dünn und wurden quer zu den Schichten belastet |
| Separator `Driver_Holder` | Neuer Halter für die ULN2003-Platine außen am Gehäuse, 2 Schraublöcher, Kabelöffnung 16,4 statt 14 mm breit | Platz für die Treiber, Motorstecker passt durch |
| `Sorter_Housing` | Zwei Stege mit 4 Domen im Ringraum | Platz für den Treiber der Schütte |
| Boxen | Innen 34°-Schräge, außen Radius 10 mm am Boden | Teile lassen sich mit den Fingern herausstreichen |

Unverändert sind `Cone`, `Funnel`, `Flap`, `Chute` und `Hub`; schon gedruckte Teile davon passen weiter.
Boxen und Sortiergehäuse gehören zusammen: alte Boxen passen nicht an das neue Gehäuse.

Bewusst noch nicht geändert (erst testen): V-förmiger Kanal, zweiter Abweiser, geteilte Boxen mit Rinne in der Schütte.
Restlicht kommt weiterhin durch das Fenster unter dem untersten Trichter.

Überblick über die Maschine: [../README.md](../README.md). Die aktuellen Modelle tragen
keine Versionsnummer, ältere Stände liegen nur lokal in `cad_backup/archiv/`.

## Dateien

| Modul | Modell | Druckdateien (`.3mf`) | Stand |
|---|---|---|---|
| Separator (Vereinzeler) | `separator/separator.sc` | `separator` (ganze Baugruppe inkl. Motor, in Modelllage), einzeln und druckfertig: `_housing`, `_cone`, `_deflector`, `_funnel`, `_driver_holder` (je 3×) | Stifte bei 45°/225°/315°, **ohne** Kegel-Facetten; Trichter neu (2026-12-14) |
| Camera Module (Kameramodul) | `camera_module/camera_module.sc` | `_housing` (noch drehen, s. u.), `_lid`, `_flap_holder`, `_flap`, `_gap_cover` | Klappe kippt **zur Mitte**, Achse bei x 54 (2026-12-15) |
| Sorter (Sortiermodul) | `sorter/sorter.sc` (aus `sorter_build.py`) | `_housing`, `_chute`, `_hub`, `_motor_plate`, `_box` (7×), `_rest_box` | v2 (2026-12-16), noch nicht gedruckt |
| Gesamtmaschine | `00 integration/integration.sc` | – | alle Module gestapelt (2026-12-16) |

**Links:** `separator.sc`, `camera_module.sc` und `sorter.sc` sind eigenständig und enthalten keine
Links. Nur `integration.sc` verlinkt die Module, jedes einzeln und über relative Pfade. Die
Moduldateien daher nicht verschieben oder umbenennen.

### Namen

Dateien, Körper und Features heißen in den Modellen englisch, die Texte hier bleiben deutsch:

| Modul | Körper im Modell |
|---|---|
| Separator | `Housing` (Gehäuse), `Cone` (Kegel), `Deflector` (Abweiser), `Funnel` (Trichter), `Driver_Holder` (Treiberhalter), `Motor_28BYJ48` |
| Camera Module | `Camera_Housing` (Gehäuse), `Lid` (Deckel), `Flap` (Klappe), `Flap_Holder` (Klappenhalter), `Gap_Cover` (Blende über dem Deckel) |
| Sorter | `Sorter_Housing` (Gehäuse), `Chute` (Schütte), `Hub` (Nabe), `Motor_Plate` (Motorplatte), `Motor_Shaft` (Motorwelle), `Box`, `Rest_Box` (Restbox) |

Die Modelle im Archiv behalten ihre alten deutschen Namen.

## Gesamtmaschine

Vorschau `integration.png`. Von unten: Sortiermodul (z 0),
Kameramodul (z 109), Vereinzeler 1–3 (z 214, 274, 334). Höhe 398 mm inkl. Zapfen (vorher 416).
Fünf direkt verlinkte Komponenten: `Sorter`, `Camera_Module`, `Separator_1`, `Separator_2`, `Separator_3`.
Nach Änderungen an einem Modul nur in `integration.sc` die Links aktualisieren und speichern.
Die Parameter `H_Sorter`, `H_Camera` und `H_Separator` setzen die Höhe aller Module über dem Sortiermodul.
Geprüft: keine Überschneidung zwischen den 42 Körpern (inkl. Platzhalter für Kamera und Treiber, 2026-12-16). Der Kühlkörper der Kamera endet 4 mm unter dem untersten Separator.

### Stapelzapfen

Säulen Ø10 bei r = 92 mm. Oben sitzen Zapfen Ø5 × 4 mm (Fase 0,6),
unten Bohrungen Ø5,4 × 5 mm.

## Separator (Vereinzeler)

### Trichter

Der Trichter liegt außen am
Gehäuse zwischen 76° und 142,3° (innen r 88,3, 0,7 mm Luft zur Wand). Vorschau: `separator.png`.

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
  Stützen. `separator_funnel.3mf` ist schon so gelegt.

### Treiberhalter (`Driver_Holder`)

Hält die ULN2003-Platine außen am Gehäuse, gegenüber vom Trichter, direkt über der Kabelöffnung
(2026-12-16, noch nicht gedruckt). Vorschau: `separator_driver_holder.png` (grün durchsichtig = Platzhalter
`Driver_ULN2003` mit Platz für die Stecker, **nicht drucken**).

- **Platine:** 35 × 32 mm, Lochabstand 30,5 × 27 mm, **aus Fotos gemessen**. Befestigt mit 4× M2×6 in Kernlöcher
  Ø1,8. Die Platinenlöcher haben ca. Ø3, die M2-Schrauben gleichen also etwa ±1 mm Lochabstand aus.
- **Am Gehäuse:** 2× M3×8 Senkkopf von innen durch das Gehäuse (z 24, 90°-Senkung), schneidet in Kernloch Ø2,5 im Halter.
  Vor dem Kegel einbauen.
- **Kabel:** Motorstecker durch die Öffnung (16,4 × 8 mm) nach außen. Kabel mit Kabelbinder an den Schlitzen sichern.
- **Geprüft:** keine Überschneidung, auch nicht im Stapel. Platz für Stecker 21 mm über der Platine.
- **Druck:** aufrecht wie im Modell, ohne Stützen. `separator_driver_holder.3mf` 3× drucken.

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
**50°** (3,8 mm Luft zum Objektiv). Bei 55° sind es 1,0 mm, bei 60° stößt die Klappe an. Bei 60° stünde die äußere Klappenkante bei z 69,7, mit einem Spalt zur Innenwand von rechnerisch ca. 18 mm.
Ob Teile bei 50° sicher rutschen, ist noch zu testen.

### Kamera mit IR-LEDs

NoIR-Kamera OV5647 mit zwei angeschraubten IR-LED-Platinen (Bauart Waveshare RPi Camera (F) +
Infrared LED Board (B), 850 nm). Vorschau: `camera_module_ir_camera.png` (Kamera grün). Im Modell steht
dafür der Platzhalter `Camera_IR`, **nicht drucken**.

| Maß | Wert im Modell | Quelle |
|---|---|---|
| Kameraplatine | 30 × 25 mm | gemessen |
| Gesamtbreite mit LEDs | 80 mm, LED-Mitten ±30 mm | Breite gemessen, Mitten aus Fotos |
| LED-Vorderkante bis Rückseite LED-Platine (`led_h`) | 14,5 mm | vom Nutzer bestätigt (ca.), passt zu den Fotos |
| LED-Gehäuse | Ø 19 mm | aus Fotos |
| Objektivspitze bis Rückseite | 27 mm, Ø 22 mm | Höhe gemessen |
| Kühlkörper | 5 mm hinter der Rückseite, 10 × 11 mm | Höhe gemessen, Fläche geschätzt |

Die Kamera wird **ohne Schrauben** in den Klappenhalter geklipst (2026-12-16):

- **Sitz:** Die Vorderkanten der LED-Gehäuse liegen in 45°-Kegeln (Ø 21 auf Ø 16 mm) und zentrieren sich selbst.
  Parameter `led_h` an das gemessene Maß anpassen, der Sitz (`cam_seat`) wandert mit. Geprüft mit 10 und 14,5 mm.
- **Clips:** je Seite ein Federarm (8 × 14 × 1,6 mm) mit Haken, der 0,7 mm über den Rand der LED-Platine greift.
- **Einbau:** Kamera mit angeschraubten LED-Platinen von oben in den Halter drücken, bis beide Clips einrasten. Kabel durch
  den Schlitz im Deckel fädeln, dann den Halter an den Deckel schrauben. Zum Ausbau die Arme nach außen biegen.
- **Deckel:** Die Dome für die Kamera entfallen. Fenster 19 × 34 mm für Kühlkörper und Schraubenköpfe, 1 mm Luft über
  den LED-Platinen. Der Kühlkörper endet bei z 101.
- **Taschen im Halter:** Wand 1,6 mm, Boden 45° schräg zur Klappe hin. Teile rutschen
  zurück, und die Schräge lenkt Licht nach innen. Weißes Filament oder weißes Papier auf der Schräge hilft.
- **Lichtsensoren** auf den LED-Platinen und auf der Kameraplatine lichtdicht abkleben. Die LEDs schalten sonst bei
  Raumlicht ab, und der vermutlich vorhandene motorische IR-Filter bleibt vor dem Sensor.
- **Abstand:** Objektivspitze bis Klappenboden ca. 38 mm. Objektiv darauf scharfstellen.

### Klappenhalter

Ein einziges Teil, offener
Schacht ohne doppelte Wände (Vorschau: `camera_module_flap_holder.png`). Aufgabe: das
fallende Teil sicher auf der Klappe halten, damit es fotografiert werden kann, und es beim
Kippen nur nach innen freigeben.

- **Deckplatte** 5 mm, U-förmig um die Kamera (offen zur Trichterseite), liegt flach
  unter dem Deckel.
- **Zwei Seitenwände** (y ±21,6…23,6, 1,6 mm Luft zur Klappe), je eine durchgehende Platte
  von der Innenwand bis in die Ausbuchtung. Die obere Außenkante folgt der Trichterkontur
  und läuft gerade bis zur Deckplatte durch. Oben sind sie für die LED-Taschen geöffnet (x 50,7–71,7).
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
- **Befestigung:** 4× M3-Senkkopf (innen M3×8, außen M3×10 durch die Blende) von oben durch den Deckel, direkt in Kernlöcher Ø2,5
  der Deckplatte (5 mm). Die Mutternester sind entfallen: Mit der Mutter oben im Halter
  klemmte die Schraube nur den Deckel, und der Halter hing lose.
- **Geprüft:** Klappe bei 0–90° Kippung ohne Kollision mit Halter, Kamera-Gehäuse und Deckel (mit der
  Kamera nur bis 55°). Halter ohne Kollision mit Deckel, Kamera-Gehäuse
  (0,4 mm) und Trichter (1,9 mm).
- **Druck:** Halter kopfüber, Deckplatte aufs Bett; Klappe aufrecht auf dem flachen
  Boden (z 30), Scheibe steht mit ihrer geraden Kante mit auf dem Bett. Beide ohne Stützen.
  `camera_module_flap_holder.3mf` und `camera_module_flap.3mf` sind schon so gelegt.

### Blende (`Gap_Cover`)

Schließt den 5 mm hohen Schlitz zwischen Deckel (z 100) und Boden des untersten Separators
(z 105) im offenen Fenster, damit keine Teile auf den Deckel springen (2026-12-16).

- **Form:** L-Profil, Fuß 2 mm flach auf dem Deckel, Steg r 83,2–85,2, 4,6 mm hoch,
  56 mm breit. Der Steg greift je 4 mm hinter die Gehäusewand.
- **Befestigung:** mit den zwei äußeren Schrauben des Klappenhalters, dort **M3×10 statt M3×8**.
- **Geprüft:** keine Überschneidung; 0,4 mm Luft zu Separator und Gehäuse, 3,1 mm zum Trichter.
- **Druck:** auf dem Fuß, ohne Stützen. `camera_module_gap_cover.3mf` ist schon so gelegt.

### Raspberry Pi

Der Pi 3B liegt flach unter dem Deckel hinter dem
Servo, Bauteile nach oben, die lange Kante in Kabelrichtung. Er hängt an 4 Domen
(Ø6 × 23 mm, Bohrung Ø2,2 für M2,5) am Deckel. Über dem Pi ist der Deckel
geschlossen, nur über der GPIO-Leiste ist er offen (siehe unten). Die Kamera ist um 90° gedreht, ihre Buchse zeigt zum Pi. Das CSI-Kabel
(14 cm, ca. 11 cm gebraucht) geht durch den Schlitz an der Kamera, liegt flach auf
dem Deckel und fällt durch den zweiten Schlitz senkrecht in die CAMERA-Buchse,
ohne Knick am Ende. Beide Schlitze liegen auf lokal y 0 (x 42,9 und x −24,3), das Kabel
läuft also schnurgerade. Platine lokal x −64,3…20,7, y −44,5…11,5: SD-Seite zur Klappe,
HDMI-Kante auf der +y-Seite, GPIO auf der −y-Seite (korrigiert 2026-12-15, vorher war der
Pi spiegelverkehrt angenommen). `camera_module_lid.3mf` liegt mit der Oberseite
auf dem Bett. Die USB/LAN-Seite
liegt 3 mm vor der Gehäusewand (0,9 mm Luft zur Deckelauflage beim Einsetzen),
USB ist also nicht steckbar:
Treiber, Servo und Hallsensor hängen direkt an den GPIOs, ein ESP32 ist nicht nötig
(siehe [ELECTRONICS_v2.md](../code/ELECTRONICS_v2.md)). Strom über Micro-USB
(Stecker zeigt zur Seite und ist frei) oder 5 V über GPIO. Gerade Dupont-Stecker passen
jetzt an die GPIO-Leiste.

**GPIO-Öffnung im Deckel** (2026-12-16, noch nicht gedruckt): 51,6 mm breit, lokal x −37,6…14, von y −26 bis zum
Deckelring. Alle 40 Pins sind von oben erreichbar. Die Speiche vor der Leiste ist entfallen, dafür stützen zwei
Speichen (8 mm) links und rechts die Pi-Dome. Kabelbündel dort mit Kabelbinder sichern.

- **Platz:** Ein 14 mm langer Dupont-Stecker endet rechnerisch bei z 90,5. Bis zum Boden des Separators (z 105)
  bleiben ca. 14,5 mm für den Kabelbogen. Geprüft mit Platzhaltern für Platine und volle Steckerleiste (bis z 104,9).
- **Kabelweg:** durch die Gehäusefenster, an der GPIO-Kante des Pi hoch und von oben auf die Pins.
- **Reihenfolge:** Kabel stecken, bevor der unterste Separator aufgesetzt wird, er verdeckt die Öffnung.
- Parameter: `gpio_x0`, `gpio_x1`, `gpio_y1`, `gpio_spoke_w`.

### Gehäusefenster

Zehn Fenster zwischen den Säulen (3 + 3 + 2 + 2), Stege dazwischen ca. 7,5 mm breit, Wand 2 mm
(2026-12-16). Spitzen 45°, druckt ohne Stützen. Parameter: `win_w`, `win_sill`, `win_top`.
Geschlossen bleiben das untere Band (z 0–18, die Schütte ragt bis z 16 herein), das obere Band mit der
Deckelauflage und die Wand beidseits der Trichteröffnung. Geprüft: keine Überschneidung im Kameramodul.

### Drucklage Gehäuse

`camera_module_housing.3mf` liegt in Modelllage und ist so 182,8 × 190,3 mm groß, also zu groß
fürs Bett. Im Slicer um **45°** drehen (Ausbuchtung in einer Bettecke), dann sind es
175,2 × 175,2 mm.

## Sorter (Sortiermodul)

Vorschau `sorter.png`, Schnitt `sorter_section.png`.
H 109 mm (v01: 172 mm, v02: 127 mm), mit Boxen Ø 340 mm (Ø 357 über die Griffe, Restbox ragt bis r 234). Das Kameramodul sitzt mit seinen drei
Bohrungen auf den Zapfen der Säulen (78,5°/168,5°/258,5°, r 92); zusammengesetzt sind beide nur in `integration.sc`.

- **Gehäuse:** Mantel r 85,6…87,6 mit 8 Spitzbogen-Fenstern zwischen den Säulen, innen ein
  Turm für den Motor. Im Ringraum (z 3…ca. 18 außen, innen bis ca. 25) ist Platz für Elektronik. Kabel
  gehen durch die 5 kleinen Öffnungen unten zwischen den Boxen.
- **Treiber der Schütte:** ULN2003-Platine flach im Ringraum auf 4 Domen (Oberkante z 8), 4× M2×6 in Kernlöcher Ø1,8.
  Platzhalter `Driver_ULN2003` bis z 31, in 15°-Schritten rundum ohne Kollision mit der Schütte. Kabel flach halten.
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
- **Boxen:** 45 mm hoch, Einlaufkante aber nur bei ca. z 19 (v02: ca. z 31), sie stauen also früher zurück; 7 gleiche (ca. 0,21 l, bis r 170) und 1 Restbox (ca. 0,46 l, bis r 225), von oben auf
  einen Schwalbenschwanz gesteckt (10 mm hoch, 0,35 mm Spiel): ca. 11 mm anheben und herausnehmen.
  Die Boxen stehen auf dem Tisch, der Schwalbenschwanz hält sie nur am Platz. Alle passen an jeden Platz. Die Restbox sitzt im
  Modell am Fenster der Home-Position.
- **Montage:** Motor an Platte, Platte auf Turm, Nabe an Schütte schrauben, beides zusammen
  von oben auf die Welle stecken, Kameramodul aufsetzen.
- **Geprüft (CAD):** keine Überschneidung im Stapel; Schütte in 15°-Schritten rundum frei
  (Gehäuse: radial 2,6 mm, über der Auslaufschwelle 1,46 mm; Klappenhalter 8,0 mm); Klappe bei 0–90° Kippung mindestens 3,6 mm
  über der Schütte.
- **Druck:** alles ohne Stützen, die 3MF-Dateien liegen schon richtig, nur `sorter_housing.3mf` im Slicer um **56,5°** drehen. Das Gehäuse ist dann
  175,4 × 175,4 × 113 mm groß: nur ein schmaler Brim passt (max. ca. 1,5 mm). Box 7× und Restbox 1× drucken.
  Die Schütte liegt auf der Unterseite der Rutschfläche.
- **Maße ändern:** `cad/sorter/sorter_build.py` erzeugt das ganze Modell neu.

## Verschraubung statt Kleben

Alle Fügungen sind lösbar mit M3-Senkkopfschrauben.
Den Klappenhalter halten 4× M3×8 (siehe dort). Am Vereinzeler halten zwei M3×10 mit Mutter den
Trichter (siehe dort), und zwei M3×8 halten den Abweiser von außen durch die Wand
(Kernloch Ø2,5 statt der Zapfen). Die Abweiser-Schrauben liegen hinter dem Trichter:
Den Abweiser also vor dem Trichter montieren.

## Archiv

Ältere Stände liegen nur lokal in `cad_backup/` und werden nicht committet.
