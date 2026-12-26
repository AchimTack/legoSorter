# CAD v2 – Feedback eingearbeitet (2026-12-16)

Aktueller Stand mit den Änderungen aus dem Feedback. Der Stand davor liegt nur lokal in `cad_backup/`.

## Änderungen gegenüber `cad_backup/`

| Teil | Neu | Warum |
|---|---|---|
| Name | `feeder` heißt jetzt `separator` | „Feeder“ bleibt frei für eine spätere Zuführung |
| Separator `Housing` | Einlassfenster rechts 1,8 mm breiter | Die Fensterkante stand ca. 1,4 mm vor der Trichterwand, Teile konnten hängen bleiben |
| Separator `Housing` | 8 Rauten 18 × 24 mm statt Löcher Ø10 (zwischenzeitlich 38 Schlitze), keine Öffnung nach dem Einlass (141–200°) | Weniger, größere Öffnungen, druckt ohne Stützen |
| Separator `Deflector` | Gebogen, oben gerade auf z 57,5 (2,5 mm Luft zum Modul darüber) | Schiebt Teile nach außen, gestapelte Teile rutschen nicht darüber |
| `Camera_Housing` | 10 Spitzbogen-Fenster (31,5 mm breit, z 18–84) statt geschlossener Wand, Lüftungsschlitze entfallen | IR-LEDs, und der Klappenhalter schirmt die Klappe ab. 120 statt 154 cm³ (−34 cm³) |
| `Flap_Holder` | Kamera wird ohne Schrauben eingeklipst und sitzt auf den LED-Gehäusen, Deckplatte an Kamera und Kabel ausgespart, äußere Schrauben auf x 77. Auflagen für LED-Streifen entfallen | Licht kommt von den IR-LEDs am Kameramodul |
| `Lid`, `Gap_Cover` | Keine Kameradome mehr, Kabelschlitz bei x 42,9, Fenster für den Kühlkörper (Deckel 19 × 34 mm, Blende 14,5 × 15 mm), äußere Halterschrauben auf x 77. Deckel über der GPIO-Leiste offen, zwei neue Speichen | Platz für die LED-Platinen, GPIO-Pins von oben erreichbar |
| `Motor_Plate` | Gleitring r 24,4–27,5, 0,3 mm Luft zur Nabe | Begrenzt das Kippen der Schütte auf ca. 1 mm am Auslauf (Luft dort 1,46 mm) |
| `Sorter_Housing`, Boxen | Senkrechter Schwalbenschwanz statt Haken | Die Haken waren dünn und wurden quer zu den Schichten belastet |
| Separator `Driver_Holder` | Neuer Halter für die ULN2003-Platine außen am Gehäuse, 2 Schraublöcher, Kabelöffnung 16,4 statt 14 mm breit | Platz für die Treiber, Motorstecker passt durch |
| `Sorter_Housing` | Zwei Stege mit 4 Domen im Ringraum | Platz für den Treiber der Schütte |
| Boxen | Innen 34°-Schräge, außen Radius 10 mm am Boden | Teile lassen sich mit den Fingern herausstreichen |

Unverändert sind `Flap`, `Chute` und `Hub`; schon gedruckte Teile davon passen weiter.
Boxen und Sortiergehäuse gehören zusammen: alte Boxen passen nicht an das neue Gehäuse.

Bewusst noch nicht geändert (erst testen): V-förmiger Kanal, zweiter Abweiser, geteilte Boxen mit Rinne in der Schütte.
Restlicht kommt weiterhin durch das Fenster unter dem untersten Trichter.

Überblick über die Maschine: [../README.md](../README.md). Die aktuellen Modelle tragen
keine Versionsnummer, ältere Stände liegen nur lokal in `cad_backup/archiv/`.

## Dateien

| Modul | Modell | Druckdateien (`.3mf`) | Stand |
|---|---|---|---|
| Separator (Vereinzeler) | `separator/separator.sc` | `separator_housing`, `_cone`, `_deflector`, `_funnel`, `_driver_holder` (je 3×) | Umbau gegen Hängenbleiben (2026-12-19), noch nicht gedruckt, siehe [Umbau](#umbau-gegen-hängenbleiben-2026-12-19). Stand davor: lokal in `archiv/separator_vor_umbau_2026-12-19/`, ohne Stege: `archiv/separator_ohne_stege/` |
| Camera Module v1 (archiviert) | lokal in `archiv/camera_module_v1_2026-12-20/` | – | Am 2026-12-20 durch v2 ersetzt |
| Camera Module (Kameramodul v2, geschlossener Schacht) | `camera_module/camera_module.sc` (aus `camera_module_build.py`) | `_housing` (um 45° drehen), `_flap_holder`, `_servo_bracket`, `_flap`, `_lid` (zwei Schraubenlöcher versetzt) | Neu (2026-12-20), noch nicht gedruckt, in `integration.sc` verlinkt, siehe [v2](#camera-module-v2-geschlossener-schacht) |
| Sorter (Sortiermodul) | `sorter/sorter.sc` (aus `sorter_build.py`) | `_housing`, `_chute`, `_hub`, `_motor_plate`, `_box` (7×), `_rest_box` | v2 (2026-12-16), noch nicht gedruckt |
| Feeder (Zuführung, 0,3 l Vorrat) | `feeder/feeder.sc` (aus `feeder_build.py`) | `feeder_housing`, `feeder_disc`, `feeder_drop_chute` | Fassung v2, seit 2026-12-23 auf der Maschine. Scheibe am 2026-12-23 geändert (glatt, Taschen 9,5 mm tief, 2 doppelt breit), diese Fassung ist noch nicht gedruckt. In `integration.sc` den Link aktualisieren, siehe [Feeder](#feeder-zuführung-mit-schräger-scheibe) |
| Feeder v1 (archiviert) | lokal in `archiv/feeder_v1_2026-12-22/` | – | Am 2026-12-22 durch v2 ersetzt |
| Feeder v2 mit 12 + 2 Taschen (archiviert) | lokal in `archiv/feeder_v2_12plus2_taschen_2026-12-22/` | – | Nie gedruckt, am 2026-12-22 durch die Scheibe mit 13 + 1 Taschen ersetzt. Gehäuse und Einsatz sind gleich |
| Gesamtmaschine | `00 integration/integration.sc` | – | alle Module gestapelt, Separator-Links auf Umbau 2026-12-19 |

**Links:** `separator.sc`, `camera_module.sc`, `feeder.sc` und `sorter.sc` sind eigenständig und enthalten keine
Links. Nur `integration.sc` verlinkt die Module, jedes einzeln und über relative Pfade. Die
Moduldateien daher nicht verschieben oder umbenennen.

### Namen

Dateien, Körper und Features heißen in den Modellen englisch, die Texte hier bleiben deutsch:

| Modul | Körper im Modell |
|---|---|
| Separator | `Housing` (Gehäuse), `Cone` (Kegel), `Deflector` (Abweiser), `Funnel` (Trichter), `Driver_Holder` (Treiberhalter), `Motor_28BYJ48` |
| Camera Module | `Camera_Housing` (Gehäuse), `Lid` (Deckel), `Flap` (Klappe), `Flap_Holder` (Klappenhalter), `Gap_Cover` (Blende über dem Deckel) |
| Sorter | `Sorter_Housing` (Gehäuse), `Chute` (Schütte), `Hub` (Nabe), `Motor_Plate` (Motorplatte), `Motor_Shaft` (Motorwelle), `Box`, `Rest_Box` (Restbox) |
| Feeder | `Feeder_Housing` (Gehäuse mit Vorratswanne und Fallschacht), `Feeder_Disc` (Scheibe), `Drop_Chute` (Einsatz im Fallschacht), `Motor_28BYJ48`, `Driver_ULN2003` (Platzhalter) |

Die Modelle im Archiv behalten ihre alten deutschen Namen.

## Gesamtmaschine

Vorschau `integration.png`. Von unten: Sortiermodul (z 0),
Kameramodul (z 109), Vereinzeler 1–2 (z 206, 266), der Feeder (z 326). Höhe 456 mm (nach dem Aktualisieren des Feeder-Links), ohne Feeder 330 mm inkl. Zapfen.
Fünf direkt verlinkte Komponenten: `Sorter`, `Camera_Module`, `Separator_1`, `Separator_2`, `Feeder`.
Stand 2026-12-20 ohne dritten Separator: 39 Körper mit dem überarbeiteten Feeder, keine Überschneidung in der ganzen Maschine.
Nach Änderungen an einem Modul nur in `integration.sc` die Links aktualisieren und speichern.
Ein fehlerhaftes Merkmal in der Moduldatei kann das Aktualisieren blockieren; dann zuerst dort beheben.
Stand 2026-12-20 mit Kameramodul v2: keine Überschneidung zwischen ihm und Sortiermodul, Separatoren und Trichtern (Trichter 0,2 mm Luft).
Stand davor: lokal in `archiv/integration_vor_camera_v2_2026-12-20.sc`.
Stand 2026-12-19: keine Überschneidungen zwischen den Modulen, auch mit der flacheren 39°-Fangrampe (Trichter zum Klappenhalter 1,9 mm).
Die Parameter `H_Sorter`, `H_Camera` und `H_Separator` setzen die Höhe aller Module über dem Sortiermodul.
Geprüft: keine Überschneidung zwischen den 42 Körpern (inkl. Platzhalter für Kamera und Treiber, 2026-12-16). Der Kühlkörper der Kamera endet 4 mm unter dem untersten Separator.

### Gleitpunkte (PTFE, 2026-12-20)

Selbstklebende Mausfüße (Korechain, 120 Stück, Ø 6 mm) an den Stellen, wo gedruckte Teile aufeinander reiben. Noch nicht gedruckt
und nicht getestet. Im Modell heißen sie `Glide_Pad_1`–`3` (schwarz, Kaufteil, **nicht drucken**).

| Modul | Stelle | Neu drucken | Stand |
|---|---|---|---|
| Sorter | Unterseite der Nabe, r 26, laufen auf dem vorhandenen Gleitring der Motorplatte (0,1 mm Luft). Flansch der Nabe dafür Ø 60 statt 52 mm | `sorter_hub.3mf` | im Modell |
| Feeder | Rückseite der Scheibe, laufen auf der Rückwand (0,05 mm Luft) | `feeder_disc.3mf` | im Modell |
| Separator | Drei runde Auflagen Ø 9 im Gehäuse statt der Klötzchen 6 × 5 mm, r 79, bei 90°/210°/330°. Der Kegel liegt auf den Punkten, Höhe unverändert (z 13) | `separator_housing.3mf` (je Separator) | im Modell |

- **Dicke nachmessen:** Gerechnet ist mit 0,6 mm inklusive Kleber. Das Produktbild nennt 0,6 mm, aber unter „Diameter“.
  Parameter `PAD_T` in `sorter_build.py` und `feeder_build.py`, `pad_t` in `separator.sc`. Taschen Ø 6,3 mm (`PAD_FIT`).
- **Kleben:** Tasche entfetten, Punkt fest andrücken. Er muss rundum über den Rand der Tasche vorstehen.
- `integration.sc`: Links auf Sorter, Feeder und Separator noch nicht aktualisiert.

### Kabellinie zum Pi (2026-12-20)

Die Treiber der Separatoren sitzen übereinander bei 239,5°. Der Treiber des Feeders sitzt wieder an dessen Seitenwand (49° weiter), sein Kabel muss oben zur Linie herübergeführt werden. Links daneben läuft der Kabelstrang senkrecht bei **224,5°** durch die Haken
der Treiberhalter und direkt in die Kerbe `GPIO_Cable_Notch` im Kameramodul (vorher 239°, Parameter `CABLE_A` in `camera_module_build.py`).
An den Separatoren und am Sortiermodul ändert sich nichts. Neu drucken: `feeder_housing.3mf`, `camera_module_housing.3mf`.
Geprüft in einer Kopie der ganzen Maschine: keine Überschneidung, ein gerader Strang Ø 5 mm passt knapp durch die Haken. Nicht mit echten Kabeln getestet.
In `integration.sc` die Links auf Feeder und Kameramodul noch aktualisieren. Stand davor: lokal in `archiv/vor_kabellinie_2026-12-20/`.

### Stapelzapfen

Säulen Ø10 bei r = 92 mm. Oben sitzen Zapfen Ø5 × 4 mm (Fase 0,6),
unten Bohrungen Ø5,4 × 5 mm.

## Separator (Vereinzeler)

### Umbau gegen Hängenbleiben (2026-12-19)

Im Modell geprüft, **noch nicht gedruckt und nicht mit Teilen getestet**. Alle fünf Teile neu drucken: Gehäuse und
Abweiser passen nur zusammen, der Trichter hat ein neues Schraubloch. Außen, Zapfen und Stapelhöhe sind unverändert.

- **Abweiser:** gebogen statt gerade. Seine Fläche steht 13–27° schräg zum Radius und schiebt Teile nach außen (vorher
  leicht nach innen). Er reicht nur noch bis r 55 nach innen
  (Parameter `defl_r_in`, vorher bis über die Kegelspitze) und als Zunge (bis r 88) durch das Auswurffenster, so
  steht dort keine Gehäusekante mehr vor. Nur noch eine Schraube M3×8 von außen, bei 112,3°, z 32. Gegen
  Verdrehen hilft die Zunge im Fenster (0,4 mm Luft).
- **Auswurffenster:** Oberkante z 48 statt 35, oben abgeschrägt (gerade Brücke 27 statt 40 mm). Unterkante jetzt überall
  gerade auf z 14 (vorher rechts bis z 25,7 ansteigend). Dafür ist die Fangrampe flacher: 39° statt 48°. Stand davor:
  lokal in `archiv/separator_vor_flacher_rampe_2026-12-19/`.
- **Kegel:** 20 Stege, 1,4 statt 1 mm hoch, ab r 58 statt 70. Parameter `rib_h`, `rib_r_in`, `rib_n`. Luft zum Abweiser
  0,75 mm. `top_r` wirkt wieder. Die Motor-Aussparung (Decke Ø 42 auf z 27) braucht weiter Stütze oder Brücke.
- **Rauten:** 18 × 24 mm, z 31,5–55,5, bei 209°, 243/261/279/297° und 329/347/5°. Parameter `win_w`, `win_h`, `win_z`.
  Kleine Teile passen hindurch, die Unterkante liegt aber 16 mm über dem Kegelrand. 2026-12-19 um 2 mm tiefer gesetzt, oben bleiben 4,5 mm Rand (vorher 2,5).
- **Motor:** um 120° gedreht, das Kabel geht über den Bodensteg bei 30° direkt zum Treiber.
- **Montage:** Treiberhalter außen anschrauben, Motor, Kegel. Dann den Abweiser ca. 2,6 mm nach innen versetzt und 1 mm
  angehoben einsetzen, nach außen schieben, anschrauben. Zum Schluss den Trichter.
- **Druck:** Abweiser kopfüber auf der geraden Oberkante, Rest wie bisher. Die 3MF-Dateien liegen schon richtig.

### Trichter

Der Trichter liegt außen am
Gehäuse zwischen 76° und 142,3° (innen r 88,3, 0,7 mm Luft zur Wand). Vorschau (alter Kegel): `archiv/separator_ohne_stege/separator.png`.

- **Außenwand:** zwei gerade, senkrechte Flächen statt der Rundung (Knick bei 109°,
  Abstand 120 mm zur Achse, Wand 2 mm). Innen bleibt mindestens r 118 frei, also 30 mm Tiefe für größere Teile.
  2026-12-19 um 10 mm verbreitert (Parameter `funnel_extra`, 0 = alte Breite), noch nicht gedruckt. Stand davor: lokal
  in `archiv/separator_vor_breitem_trichter_2026-12-19/`.
- **Rutschflächen:** dieselben zwei Ebenen wie vorher. Die Fangrampe unter dem Auswurf
  hat 39° (bis 2026-12-19 48°) und führt entlang der Wand; die Abgaberampe hat 38° und kippt die Teile nach
  innen in den Einlass des Moduls darunter. Beide Böden sind 2 mm dick.
- **Zunge** (r 87,8…88,3, 120°–138,5°) verlängert die Abgaberampe bis 0,2 mm an die Wand.
  Sie ragt nicht mehr ins Fenster, damit der Trichter senkrecht eingesetzt werden kann.
- **Stapeln:** Die Oberkante liegt parallel zur Unterseite des Trichters darüber, mit
  rund 1,15 mm Luft, und ist auf z 60 begrenzt. Der Trichter ragt also nicht
  über den Gehäuserand hinaus. Geprüft ohne Kollision mit Gehäuse, Kegel, Abweiser und
  Trichter oben/unten sowie im Kameramodul (Abstand zum Klappenhalter 1,9 mm).
- **Befestigung:** zwei radiale M3×10 Senkkopf (ISO 10642, aus dem Sortiment), **von innen
  nach außen**, Mutter außen. Beide gehen durch das **eigene** Gehäuse:
  - links bei 72,4°, z 45;
  - rechts bei 145,9°, z 46 (bis 2026-12-19 z 20, dort störte der Kopf die Teile).
  Je eine flache Lasche (3 mm, links 12 × 12 mm, rechts bis z 52 hochgezogen) an den Stirnwänden liegt mit 0,2 mm Luft außen
  am Gehäuse, Loch Ø3,4. Im Gehäuse sitzt eine 90°-Senkung Ø6, sodass der Kopf innen
  bündig ist. Beide Köpfe liegen rund 30 mm über dem Kegelrand.
- **Montage (von unten nach oben):** Gehäuse aufsetzen, den Trichter senkrecht von oben
  über das Gehäuse schieben, beide Schrauben von innen setzen, Muttern außen. Dann das
  nächste Modul. Der senkrechte Weg ist kollisionsfrei geprüft.
- **Druck:** auf der Unterseite der Fangrampe (≈ 29 cm² Auflage), ohne Stützen. Alle nach
  unten zeigenden Flächen stehen mindestens 33° über der Waagerechten (Unterseite
  Abgaberampe 33,4°, vorher 38°; übrige ab 39°); Bambu setzt erst unter 30°
  Stützen. `separator_funnel.3mf` ist schon so gelegt.

### Treiberhalter (`Driver_Holder`)

Hält die ULN2003-Platine außen am Gehäuse, bei 26° neben der Säule 45°, über der Kabelöffnung (30°)
(versetzt 2026-12-19, vorher 270°; noch nicht gedruckt). Vorschau (alte Position, Schrauben noch unten): `separator_driver_holder.png` (grün durchsichtig = Platzhalter
`Driver_ULN2003` mit Platz für die Stecker, **nicht drucken**).

- **Platine:** 35 × 32 mm, Lochabstand 30,5 × 27 mm, **aus Fotos gemessen**. Befestigt mit 4× M2×6 in Kernlöcher
  Ø1,8. Die Platinenlöcher haben ca. Ø3, die M2-Schrauben gleichen also etwa ±1 mm Lochabstand aus.
- **Am Gehäuse:** 2× M3×8 Senkkopf von innen durch das Gehäuse (z 48, über den Teilen, 90°-Senkung), schneidet in Kernloch Ø2,5 im Halter.
  Vor dem Kegel einbauen.
- **Kabel:** Motorstecker durch die Öffnung (16,4 × 8 mm) nach außen. Kabel mit Kabelbinder an den Rauten sichern.
- **Kabelführung** (2026-12-19, noch nicht gedruckt): Haken `Cable_Guide` seitlich am Halter, auf der von der Säule abgewandten
  Seite, z 22–34. Kabel der oberen Separatoren durch den 4 mm breiten Spalt einlegen, sie laufen dort am Treiber vorbei nach unten.
- **Motorkabel am Boden:** Der Steg bei 30° hat Randkerben bei r 40 und r 60 (4,5 mm breit, 1,5 mm tief). Je ein Kabelbinder um
  den Steg hält das Kabel fest, Kopf seitlich legen. Überschüssiges Kabel nach außen ziehen, nicht unter den Kegel.
- **Geprüft:** keine Überschneidung, auch nicht im Stapel. Platz für Stecker 21 mm über der Platine.
- **Druck:** aufrecht wie im Modell, ohne Stützen. `separator_driver_holder.3mf` 2× drucken (je Separator). Der Feeder braucht keinen Halter.

## Feeder (Zuführung mit schräger Scheibe)

Modul für oben auf den obersten Separator, seit 2026-12-22 in dieser Fassung (v2). **Im Modell geprüft und mit virtuellen Teilen
simuliert (MuJoCo), noch nicht gedruckt und nicht mit echten Teilen getestet.** Vorschau: `feeder/feeder.png`. Der Vorgänger v1 mit 8 Taschen liegt lokal in
`archiv/feeder_v1_2026-12-22/`, samt Beschreibung. Maße oben in `feeder/feeder_build.py` ändern, dann (die `.3mf` danach neu exportieren, mit `lay_on_print_faces`; vorher in derselben Sitzung `body.print_face` setzen, SolidCraft speichert die Auflagefläche nicht mit, sonst liegt die Scheibe 50° schräg):
`python feeder_build.py && solidcraft-cli run feeder_build.json --save feeder.sc`

**Zuerst ohne Zahnräder:** der Motor sitzt wie bei v1 direkt hinter der Scheibe. Die Variante mit Zahnradstufe 14 : 40 liegt nur lokal in
`archiv/feeder_v2_mit_zahnraedern_2026-12-22/` und kommt wieder infrage, falls der Motor bei vollem Vorrat Schritte verliert.

| Problem | Lösung |
|---|---|
| Teile fallen heraus | Wanne vorn bis z 85, die obere Füllmarke liegt auf z 67. Oben steht der Rand 16,5 mm vor der Scheibe |
| Scheibe schwer einzusetzen | Rand der Wanne niedriger, siehe [Rand der Wanne](#rand-der-wanne-2026-12-22) |
| Vorrat zu klein | 0,3 l bis zur oberen Marke statt 95 cm³, gleiche Grundfläche. Untere Marke: 0,2 l |
| Klumpen | 14 statt 8 Taschen. Die Einlaufkante des Fensters ist 45° schräg: gestapelte Teile verlieren nacheinander den Halt. Mehr Winkel je Tasche, siehe Software |
| Springen | Zickzack aus zwei gegenläufigen 40°-Rampen statt rund 9 cm freiem Fall |

- **Teilegröße:** kleine Technic-Teile bis ca. 24 × 17 mm (Pin 3L, Achse 3, Balken 3, Zahnrad 16). Für längere Teile ist die Scheibe nicht gemacht. Grenzen der übrigen Module: Objektiv/Rampe 14,5 mm, Trichter 30 mm,
  Auslauf der Schütte 38 mm, Klappe 41 mm. Lange Teile nimmt die Scheibe in der Simulation deutlich seltener mit als kleine.
- **Scheibe (2026-12-23):** Die alte lief mit zu viel Reibung. Jetzt ist sie vorn glatt (die zwei Rippen sind weg) und alle Taschen sind tiefer:
  11 Schlitze 18,2 × 9,5 mm, 2 doppelt breite (rund 39 mm am Rand, 9,5 tief) und eine tiefe 20 × 15 mm für das 16er-Zahnrad. Weiterhin 14 Taschen, die Stege dazwischen
  sind alle gleich breit (11 bis 12 mm am Rand). Nur `feeder_disc.3mf` neu drucken. Im Modell geprüft, nicht simuliert und nicht mit Teilen getestet.
  Parameter `SLOT`, `DEEP`, `WIDE`. Stand davor: lokal in `archiv/feeder_v2_13plus1_mit_rippen_2026-12-23/`.
- **Taschen der Scheibe davor:** 13 Schlitze 18,2 × 7,6 mm und eine tiefe 20 × 14 mm. Die Zahlen gelten nur für sie, mit Rippen.
  Simuliert (`sim/`, nur lokal) mit 40 g kleinen Technic-Teilen (Anteile aus dem Protokoll des Sortierers und aus LEGO-Sets):

  | Scheibe, obere Separator-Scheibe | mehrere Teile zugleich in der Kamera | einzelne Teile je Stunde |
  |---|---|---|
  | 12 + 2 Taschen (archiviert), 1,2 U/min | 12 ± 2 % | 372 |
  | **13 + 1 Taschen, 1,2 U/min** | 6 ± 2 % | 347 |
  | **13 + 1 Taschen, 1,6 U/min** | 4 ± 2 % (nur 97 Landungen) | 405 |

- **Offen, zuerst prüfen: Klemmen 8 mm dicke Teile?** Eine frühere Simulation (MuJoCo) warnte davor bei Schlitzen unter 9,4 mm. In den neuen Läufen kamen
  35 von 36 dicken Teilen heraus und nichts klemmte, der längere Klemmtest wurde aber abgebrochen. Die Schlitze sind seit 2026-12-23 mit 9,5 mm tiefer als diese Grenze. Falls trotzdem etwas klemmt: `SLOT` in `feeder_build.py` vergrößern.
- **Füllmenge und Motor (ca. 34 mNm), simuliert:** 60 Teile 10 mNm im Mittel, 110 Teile (ca. 0,2 l) 17, meist unter 23. 170 Teile (ca. 0,3 l) 27, zeitweise 38,
  also über dem, was der Motor schafft. Deshalb mit der unteren Marke anfangen.

#### Rand der Wanne (2026-12-22)

Vorher war die Wanne rundum bis z 130 geschlossen, die seitlichen Ecken ragten 104 mm vor die Scheibenmitte. Jetzt endet sie vorn waagerecht auf z 85 (`HOP_Z`) und
folgt oben der Scheibe mit 22 mm über der Rückwand (`RIM`). Der Fallschacht fällt hinten schräg von z 130 auf rund 97 an der Rückwand ab (`TOWER`), oben war dort nur Leerraum. Stand davor: lokal in `archiv/feeder_v2_hoher_rand_2026-12-22/`.

| | vorher | jetzt |
|---|---|---|
| Seitenwand vor der Scheibenmitte | 104 mm | 34 mm |
| Gehäuse | 245 cm³ | 204 cm³ |
| Rand über der 0,3-l- / 0,2-l-Marke | 63 / 73 mm | 18 / 28 mm |

- **Einsetzen:** Scheibe von schräg oben gerade auf die Welle schieben, am Rand in zwei Taschen greifen (die Rippen zum Halten gibt es seit 2026-12-23 nicht mehr). Rundum bleiben 0,8 mm Luft, der gerade Weg ist im Modell auf 44 mm frei.
- **Simuliert (Rapier):** 464 mal rollte ein Teil von oben die Scheibe hinunter (15 und 30 g Vorrat), keins fiel heraus. Beim Einfüllen aus 65 mm über dem Rand
  sprangen einzelne Teile hinaus (0 bei 40 g, 3 von rund 1330 bei 120 g, mehr bei 200 g, das liegt aber schon über dem Rand). Deshalb langsam und dicht über dem Vorrat einfüllen.
- **Fallschacht, simuliert:** 177 einzelne Teile fielen durch das Fenster, keins über die Wand. Im hinteren Drittel blieben sie meist unter z 80, sehr sprungfreudige kamen in einem früheren, gröberen Lauf bis z 94.
- **Nur `feeder_housing.3mf` ist neu**, Scheibe und Einsatz passen unverändert. Springen im Betrieb doch Teile hinaus: `HOP_Z` auf 95 setzen (Seitenwand dann 50 mm).

**Einsatz kürzer (2026-12-23):** Die Wange endet unten 20 mm höher (`SKIRT_GAP` 23 statt 3, weiter parallel zum Kegel). Der Einsatz ragt noch 22 statt 42 mm unter das Modul, 23 cm³.
Rampen, Schutzwand und Schrauben sind gleich, nur `feeder_drop_chute.3mf` neu drucken. Im Modell geprüft, nicht simuliert: Zwischen Wange und Kegel sind jetzt 23 mm offen,
deshalb darauf achten, ob mehr Teile seitlich wegspringen. Stand davor: lokal in `archiv/feeder_v2_langer_einsatz_2026-12-23/`. Der nächste Absatz beschreibt ihn.

**Einsatz (Drop_Chute), lange Wange:** 24 statt 41 cm³. Untere Rampe endet bei x 53 / z −2, Wange unter den Rutschflächen. Unten folgt sie seit
2026-12-22 dem Kegel des Separators mit 3 mm Abstand (1,6 mm über den Stegen, `SKIRT_GAP`), fast so tief wie der Abweiser, damit weniger Teile seitlich wegspringen.
Simuliert, sprungfreudige Teile: 12 von 647 sprangen direkt hinaus statt 16 von 659. Selten bleibt ein Teil, das am Abweiser vorbeikommt, in der zweiten Runde
außen hinter der Wange liegen (3 von 747, bei sprungfreudigen 2 von 647, vorher 0). Beim ersten Test darauf achten.
Die Schutzwand vor dem Motor reicht bis 0,6 mm unter die Rückwand (`GUARD_GAP`), damit kein Teil zum Motor springt: bei stärkerem Abprall kamen Teile
in der Simulation bis z 68, die Wand endete vorher bei z 57.

| Simulation, zwei Teile fallen gleichzeitig | Paare unter 10 mm auf dem Kegel | ganzer Strom unter 10 mm bei 36 / 48 / 60° je Tasche |
|---|---|---|
| langer Einsatz (vorher) | 18 % | 20 / 14 / 11 % |
| **kurz, glatte Rampen (gebaut)** | 11 % | 22 / 16 / 12 % |
| kurz, obere Rampe als Dach 15° | 11 % | 22 / 16 / 12 % |
| kurz, dazu untere Rampe W-förmig 35° | 9 % | 21 / 15 / 13 % |

Dach- und W-Formen trennen Paare nicht messbar besser (je rund 140 Paare, Unterschied im Rahmen des Zufalls) und machen den ganzen Strom nicht gleichmäßiger:
was sie auseinanderziehen, landet neben den Teilen der nächsten Tasche. Deshalb glatte Rampen ohne Mulden. Gegen Klumpen hilft vor allem mehr Winkel je Tasche.

Untere Rampe zur Seite geneigt, damit die Teile nacheinander auf den Kegel rutschen (simuliert, je rund 170 Paare, 48° je Tasche):

| Untere Rampe | ganzer Strom unter 10 mm | Paare unter 10 mm | verklemmt |
|---|---|---|---|
| **gerade (gebaut)** | 15,7 ± 0,4 % | 11 % | 0 |
| zur Seite geneigt, offen | 14,9 ± 0,4 % | 13 % | 0 |
| geneigt, tiefer, Auslauf 42 mm | 15,1 ± 0,3 % | 15 % | 0 |
| geneigt, Auslauf 26 mm (kleinerer Lauf, 96 Paare) | 13,5 % | 24 % | 8 Teile |

Zwei Teile verlassen jede dieser Rampen nur rund 0,07 bis 0,1 s nacheinander. Der Kegelrand läuft bei 1,2 U/min rund 11 mm/s, also etwa 1 mm in dieser Zeit.
Für 10 mm Abstand wäre rund 1 s Verzögerung nötig, das schafft keine Rutsche.

Beide Rampen gegenläufig zur Seite geneigt (obere fällt von der Wange weg, untere zurück zur Wange), je 704 Teile, 48° je Tasche:

| Neigung oben / unten | ganzer Strom unter 10 mm | aus dem Auswurffenster gesprungen |
|---|---|---|
| **0 / 0° (gebaut)** | 15,4 ± 0,2 % | 3 |
| 8 / 8° | 15,3 ± 0,1 % | 2 |
| 14 / 0° | 14,7 ± 0,2 % | 2 |
| 20 / 20° | 14,9 ± 0,2 % | 5 |
| 26 / 26° | 14,3 ± 0,2 % | 7 |

Höchstens rund 1 Prozentpunkt besser, deshalb nicht gebaut.

- **Druck** ohne Stützen, alle drei `.3mf` liegen richtig: Gehäuse 175,2 × 175,2 × 130 mm (nicht drehen, nur schmaler Brim), Scheibe 148 × 148 × 5 mm
  mit der Rückseite aufs Bett, Einsatz auf der Seitenwange.
- **Kaufteile:** 2× M3×8 Senkkopf + Mutter (Motor), 2× M3×8 Senkkopf (Einsatz), 4× M2×6 (Treiber), 3 PTFE-Gleitpunkte (Dicke 0,6 mm nachmessen, `PAD_T`).
- **Montage:** Motor von unten schräg hinter die Rückwand schieben, Schrauben von der Wanne aus, Muttern hinten. Kabel durch die Öffnung nach außen.
  Gleitpunkte in die Scheibe kleben, Scheibe auf die Motorwelle stecken. Einsatz von unten einschieben, zwei Schrauben von außen.
- **Treiber:** außen an der Seitenwand neben der Kabelöffnung auf zwei Stegen, 4× M2×6 in Kernlöcher Ø 1,8. Parameter `DRV_X`, `DRV_Z`.
- **Pins:** IN1–IN4 an Pin 16/18/22/32 (GPIO 23/24/25/12), wie bei v1.
- **Stapeln:** Bohrungen für die Zapfen des Separators bei 45°, 225° und 315°. Höhe 130 mm, ganze Maschine ca. 456 mm.
- **Blockade:** Der Motor merkt sie nicht. Die Software dreht deshalb spätestens nach 180° um 45° zurück und schnell wieder vor (`SHAKE_...`).
- **Aufsetzen:** Der Einsatz ragt 22 mm nach unten heraus (bis 2026-12-23: 42 mm), 1,2 mm Luft zum Gehäuse des Separators. Gerade von oben aufsetzen, nicht darauf abstellen.
- **Software:** seit 2026-12-22 in `code/separator.py` und auf dem Pi eingestellt: `POCKETS = 14` und `UPPER_RPM = 1.6` (seit 2026-12-25 im Repo 1.3), `DROP_EVERY` bleibt 36. Mit der alten Scheibe (8 Taschen) kommen damit weniger Teile, dann `POCKETS = 8` (rechnerisch
  16 Taschen je Minute statt 12, solange die obere Scheibe dreht). Drehrichtung und `SHAKE_...` bleiben wie bei v1.
- **Geprüft im Modell:** keine Überschneidung im Modul und mit dem Separator darunter, Einbauwege von Einsatz und Motor frei, keine Lücke in der Wanne,
  schichtweise nichts frei schwebend.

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
(siehe [ELECTRONICS_v2.md](../code/docs/ELECTRONICS_v2.md)). Strom über Micro-USB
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

**Kabelführung am Deckel** (2026-12-19, noch nicht gedruckt): Die Kabel der Separatoren und des Sorters kommen außen bei 224,5° an (v1: 239°).

- **Kerbe** `GPIO_Cable_Notch` oben im Gehäuserand bei 224,5° (v1: 239°), 26 × 5 mm, oben offen: Kabel samt Stecker einlegen, dann den
  untersten Separator aufsetzen. Die ältere Kerbe bei 124° liegt auf der anderen Seite und bleibt frei.
- **Lasche** `GPIO_Tie_Tab` am Deckelring vor der GPIO-Leiste, zwei Schlitze 2 × 4,5 mm für einen Kabelbinder als Zugentlastung.
- **Pi-Strom:** zwei Schlitzpaare bei lokal x 27 (y −32 und y 20). Das Kabel läuft flach über den Deckel zur Micro-USB-Seite
  und kreuzt dabei das Kameraband. Platz bis zum Separator: 5 mm.

### Gehäusefenster

Zehn Fenster zwischen den Säulen (3 + 3 + 2 + 2), Stege dazwischen ca. 7,5 mm breit, Wand 2 mm
(2026-12-16). Spitzen 45°, druckt ohne Stützen. Parameter: `win_w`, `win_sill`, `win_top`.
Geschlossen bleiben das untere Band (z 0–18, die Schütte ragt bis z 16 herein), das obere Band mit der
Deckelauflage und die Wand beidseits der Trichteröffnung. Geprüft: keine Überschneidung im Kameramodul.

### Drucklage Gehäuse

`camera_module_housing.3mf` liegt in Modelllage und ist so 182,8 × 190,3 mm groß, also zu groß
fürs Bett. Im Slicer um **45°** drehen (Ausbuchtung in einer Bettecke), dann sind es
175,2 × 175,2 mm.

## Camera Module v2 (geschlossener Schacht)

Kopie des Kameramoduls vom 2026-12-20, **noch nicht gedruckt und nicht getestet**. Das alte Modul (v1) liegt unverändert lokal in `archiv/camera_module_v1_2026-12-20/`. Vorschau:
`camera_module/camera_module.png`, Schacht: `camera_module_shaft.png` (grün = Kamera, gelb = LED, **nicht drucken**).
Maße oben in `camera_module_build.py` ändern, dann im selben Ordner (die `.3mf` danach neu exportieren, mit `lay_on_print_faces`):
`python camera_module_build.py && solidcraft-cli run camera_module_build.json --save camera_module.sc`

| | v1 | v2 |
|---|---|---|
| Höhe | 105 mm | **97 mm** (`H`) |
| Schacht | ragt bis r 93,5 durch eine offene Wand | ganz im Gehäuse, Wand geschlossen bis auf den Einlass |
| Licht | IR-LEDs an der Kamera | zwei weiße 3-mm-LEDs im Halter, 45° nach oben (indirekt) |
| Klappe | 52 mm lang | **48,8 mm** lang (bis 2026-12-23: 41,3), Achse und Servo bei x 46,5 / z 31 |
| Objektiv bis Klappenboden | ca. 38 mm | **39,4 mm** (bis 2026-12-23: 32,8, dann 36,4), **neu scharfstellen** |
| `Gap_Cover` | nötig | entfällt, die Gehäusewand schließt den Schlitz |

- **Längere Klappe, mehr Abstand** (2026-12-23, nicht gedruckt): Achse 7,5 mm nach innen und 3 mm tiefer. Die Innenwand des Halters springt unter den LEDs
  mit 45° um 6,9 mm nach innen, so bleibt der Platz für den Pi unverändert. Neu zu drucken sind nur `camera_module_flap.3mf` und
  `camera_module_flap_holder.3mf`; Deckel, Gehäuse und Servoträger passen weiter. Halter und Klappe gehören zusammen, nicht mit den alten Teilen mischen.
  Geprüft im Modell: keine Überschneidung mit altem Gehäuse und Deckel, Halter zum Pi-Raum wie vorher (0,36 mm zu 3 mm Zugabe für die SD-Karte).
  Luft beim Kippen:

  | Kippung | Schüttenrand (vorher) | Objektiv (vorher) |
  |---|---|---|
  | 50° | 1,3 mm (1,8) | 2,9 mm (5,7) |
  | 55° | 0,7 mm (1,3) | 1,4 mm (4,5) |
  | 60° | 0,2 mm (1,1) | 0,1 mm (3,6) |

  **Bei 50° aufhören**, die Kippstellung neu einstellen. Grenzen für noch mehr: unten der Schüttenrand (z 16, r 48–50), oben das Objektiv, außen die Gehäusewand.
  Stand davor: lokal in `archiv/camera_module_vor_langer_klappe_2026-12-23/`.
- **Drucken:** Gehäuse, Klappenhalter, Servoträger, Klappe, alle ohne Stützen. Der Deckel `Lid` ist der aus v1 (`camera_module_lid_source.step`), nur die zwei inneren Halterlöcher sitzen
  jetzt bei x 37,2 / y ±19,2 statt 41,25 / ±15. Ein vorhandener Deckel passt weiter, wenn dort zwei Löcher Ø3,4 gebohrt und oben angesenkt werden. Die alten zwei Löcher dann
  nicht benutzen, dahinter liegt die Kameraplatine.
- **Einlass:** Die Unterkante folgt dem Trichterauslauf und liegt 0,5 mm über dessen Unterkante, so deckt der Trichter den Spalt ab. Seit 2026-12-23 (nicht gedruckt)
  ohne Schrägen oben: Links waren über dem Trichterboden nur 5 mm frei, jetzt 9,5 mm. Der Einlass bleibt kleiner als am Separator (37 statt 41 mm breit, oben 4 mm niedriger): links steht die Schachtwand, oben der Deckel. Das gedruckte Gehäuse geht weiter. Der
  obere Teil der 60°-Rampe sitzt als Keil am Gehäuse, der untere am Halter.
- **Halter:** Außenwand folgt der Klappenkante mit 0,4 mm Luft und reicht bis zum Klappenboden, so springen keine Teile nach außen.
  4× M3×8 (außen nicht mehr M3×10).
- **Servoträger** (`Servo_Bracket`, 22 × 63 × 4 mm): abnehmbar, damit Servo, Horn und Klappe als fertige Einheit eingebaut werden:
  1. Servo von außen in den Träger stecken und anschrauben, auf Mittelstellung fahren.
  2. Horn an die Klappe schrauben, beides auf die Welle stecken, Hornschraube durch das Ø4,5-Loch in der Klappe anziehen.
  3. Einheit von unten in den Halter schieben, bis der Träger oben anstößt, dann 4× M3×10 Senkkopf von außen.
  4. Gegenlager: M3x10 Senkkopf auf der anderen Seite von außen in den Dom drehen, bis der Kopf bündig sitzt.
  Der Halter muss dafür aus dem Gehäuse heraus sein. Geprüft mit Platzhaltern für Servo und Horn (32 mm lang, waagerecht).
- **Gegenlager** (2026-12-22, nicht gedruckt, Schnitt: `camera_module_pivot.png`): Die Klappe hing bisher nur an der Servowelle, bei 0,4 mm Luft zum
  Halter. Jetzt hält gegenüber eine M3x10-Senkkopfschraube, die fest im Halter sitzt (Dom, Kernloch Ø2,5). Ihre Spitze ragt 2,2 mm in ein
  Loch Ø3,4 der Klappe, darum dreht sich nur die Klappe und die Schraube kann sich nicht lösen. Geprüft im Modell bei 0–80°: rundum 0,25 mm Luft zur
  Schraube, zum Halter wie vorher mindestens 0,4 mm. Klemmt die Klappe, das Loch mit 3,5 mm aufbohren, höchstens 2,7 mm tief. Zum Ausbau zuerst
  diese Schraube lösen. Neu: `camera_module_flap.3mf` und `camera_module_flap_holder.3mf`. Maße `PIV_*` im Skript.
  Stand davor: lokal in `archiv/camera_module_vor_klappenlager_2026-12-22/`. In `integration.sc` den Link aktualisieren.
- **Lage 2026-12-20 bis 2026-12-23:** Klappe, Servo und Halterunterkante 3 mm tiefer, Kamera 3 mm weiter innen (Objektiv bei x 57,5), Mulde 1,5 mm mit nach innen.
- **Kamera 3 mm höher** (2026-12-23 abends, nicht gedruckt, `CAM_UP`): **Halter und Deckel zusammen neu drucken** (`_flap_holder`, `_lid`), danach neu scharfstellen und `FLAP`/Weißabgleich prüfen.
  Objektiv bis Klappenboden jetzt 39,4 mm, Engstelle Objektiv/Rampe 16 statt 14,5 mm. Die Platine taucht 0,4 mm in eine Tasche im Deckel (Unterseite, Vorschau `camera_module_lid.png`).
  Der Kabelschlitz liegt jetzt neben der Platine (x 35,5–41,2), der Stempel auf der Servoseite neben den Lötpunkten des Lichtsensors. Alten Deckel nicht mit neuem Halter mischen.
  Die LEDs sind mit hochgewandert (z 65), sonst sähe die Kamera sie. Rechnerisch 0,9 mm Luft zur SD-Karte des Pi. Stand davor: lokal in `archiv/camera_module_vor_hoher_kamera_2026-12-23/`.
- **Klappenhalter an die echte Kamera angepasst** (2026-12-23, nicht gedruckt, Vorschau `camera_module_flap_holder.png`):
  In den gedruckten Halter passte die Kamera nicht: Das schwarze Gehäuse des IR-Filters steht 4,5 mm über die Platine hinaus, Lichtsensor, Stecker und Kabelanschluss
  stießen auf den Auflagerand. Kameramaße aus Fotos, ca. ±1 mm (`Camera` im Modell zeigt sie).
  - **Auflage:** Die Platine (25 × 30 mm) liegt nur mit den Längskanten auf 45°-Schrägen und zentriert sich. Ecken, Filtergehäuse (1,5 mm Luft) und Kabelanschluss sind frei.
    Das rot-schwarze Kabel beim Einsetzen durch die Kerbe auf der Servoseite nach unten schieben, nicht vor das Objektiv.
  - **Einlass:** Oberkante außen 2 statt 7 mm dick (`LIP`), nach innen 45° dicker, damit Teile abgleiten. Schraubenblöcke innen angefast.
    Engste Stelle bleibt Objektiv/Rampe.
  - **Druck:** kopfüber wie bisher, die große freie Decke unter der Platine entfällt, keine Stützen.
  - Stand davor: lokal in `archiv/camera_module_vor_echter_kamera_2026-12-23/`. In `integration.sc` den Link aktualisieren.
- **Kamera halten:** Vier Stempel am Deckel drücken auf die Ecken der Platine, je mit einem 0,8 mm schmalen Grat (0,2 mm Übermaß), der sich beim Anschrauben anpasst.
  Bei abgenommenem Deckel liegt die Kamera lose. Platinendicke 1,6 mm ist angenommen (`PCB_T`): wackelt sie, dünnes Schaumklebeband auf die Stempel.
- **LEDs** (seit 2026-12-22 zwei, nicht gedruckt): PATIKIL 3 mm, vorverdrahtet, 3–6 V, 20 mA, in der inneren Wand links und rechts neben dem Objektiv
  (y ±15,5, z 65), 45° nach oben und 45° nach außen zur Seitenwand gedreht. Sie beleuchten die Seitenwände über dem Bildfeld, auf die Klappe fällt nur gestreutes Licht. Der Austritt liegt über
  der Objektivspitze (z 64), die Kamera sieht die LEDs nicht direkt. Von hinten unten einschieben (Bohrung Ø3,4, hinten Ø7,6 für die zwei Schrumpfschläuche, nach vorn kegelig; die Spitze endet 0,25 mm hinter der Wandfläche, `LED_IN`)
  und mit einem Tropfen Heißkleber sichern. Beide parallel an **5 V und GND**, nicht an einen GPIO-Pin. Die Schläuche (4,8 × 2,3 mm, 19 mm lang) übereinander
  drehen, hinten laufen die beiden LEDs aufeinander zu. Halter hell drucken, sonst schluckt der Schacht das Licht. Grobe Lichtrechnung (weißer Schacht):
  40–65 % mehr Licht auf der Klappe als ohne die Drehung nach außen, gleich gleichmäßig. Maße `LED_*` im Skript.
- **Mulde in der Klappe** (Vorschau `camera_module_flap.png`): flache Mitte unter dem Objektiv, Schrägen seitlich 28°, außen 22°, innen nur 10° (bis 2026-12-23: 8°),
  damit die Teile beim Kippen herausrutschen. Maße `DISH_*` im Skript. Grobe Simulation (Kugel mit Reibung, ohne Kippen und Verhaken):
  44–68 % statt 18–21 % der Teile bleiben näher als 8 mm an der Mitte liegen. Mit echten Teilen nicht getestet.
- **Klappe:** höchstens 50° kippen, siehe Tabelle oben.
- **Software:** Der Bildausschnitt `FLAP` in `code/recognize.py` passt nicht mehr, danach „Calibrate white“.
- **Geprüft im Modell:** keine Überschneidung mit Sorter, Schütte, Separator und Trichter; Halter lässt sich mit dem Deckel von oben einsetzen
  (0,4 mm Luft); schichtweise keine frei schwebenden Stellen. Engste Stelle für Teile: 14,5 mm zwischen Objektiv und Rampe (v1 ca. 11).
- **Restlicht:** von unten am Klappenrand (1,6 mm je Seite).
- **Höhe weiter senken:** Grenze ist der Schwenkbereich der Klappe unter dem Objektiv. Ginge nur mit geändertem Deckel.

## Sorter (Sortiermodul)

Vorschau `sorter.png`, Schnitt `sorter_section.png`.
H 109 mm (v01: 172 mm, v02: 127 mm), mit Boxen Ø 340 mm (Ø 357 über die Griffe, Restbox ragt bis r 234). Das Kameramodul sitzt mit seinen drei
Bohrungen auf den Zapfen der Säulen (78,5°/168,5°/258,5°, r 92); zusammengesetzt sind beide nur in `integration.sc`.

- **Gehäuse:** Mantel r 85,6…87,6 mit 8 Spitzbogen-Fenstern zwischen den Säulen, innen ein
  Turm für den Motor. Im Ringraum (z 3…ca. 18 außen, innen bis ca. 25) ist Platz für Elektronik. Kabel
  gehen durch die 5 kleinen Öffnungen unten zwischen den Boxen.
- **Treiber der Schütte:** ULN2003-Platine flach im Ringraum bei 168,5° (seit 2026-12-19, vorher 348,5°) auf 4 Domen (Oberkante z 8), 4× M2×6 in Kernlöcher Ø1,8.
  Platzhalter `Driver_ULN2003` bis z 31. Am neuen Platz in 6 Stellungen der Schütte geprüft, mindestens 7 mm Luft. Kabel flach halten.
- **Kabel vom Pi** (2026-12-19, noch nicht gedruckt): außen am Steg bei 213,5° herunter, durch die Tasche zwischen zwei Boxen
  (12,8 mm breit) und die Öffnung unten in den Ring, dann 45° weiter zum Treiber. Kabelbinder: Schlitzpaar im Steg (z 70–74,5)
  und zwei Ösen `Tie_Ring` im Ring. Um den Steg selbst keinen Kabelbinder legen, innen läuft die Schütte mit 2,6 mm Luft vorbei.
- **Schütte:** gerade Rutschfläche 34°, Öffnung oben r 48, Auslauf 38 mm breit bei r 83
  (2,6 mm radiale Luft zum Mantel). Die Wände
  laufen zum Auslauf hin zusammen. Sie ragt 16 mm ins Kameramodul.
  Der Auslauf liegt auf z 28 (v02: z 40).
  Der Parameter `phi_S` dreht sie im Modell.
- **Nabe:** Doppel-D-Bohrung für die Motorwelle, 3× M3×10 Senkkopf von oben durch die Rutsche. Unten drei [Gleitpunkte](#gleitpunkte-ptfe-2026-12-20).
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

### Doppelte Boxen: schmale Schütte und Papierboxen (2026-12-25)

14 statt 7 Sortierboxen: An jedem Fenster außer dem der Restbox stehen zwei halbe Boxen aus Karton. Vorschau:
`sorter/paper_boxes/paper_boxes.png`. **Im Modell geprüft, noch nicht gebaut und nicht mit Teilen getestet.** Gehäuse, Nabe, Motorplatte und die
gedruckte Restbox bleiben. **Achtung:** Seit 2026-12-26 steuert die Software fest 16 gleiche Boxen an (Restbox und Box 1 teilen sich ein Fenster, siehe
`code/boxes.py`), die Umschaltung auf 14 gibt es nicht mehr. Die Boxnummern und die Restbox in diesem Abschnitt beschreiben noch den Stand mit 14.

- **Schütte:** `sorter_chute_narrow.3mf`, Auslauf 19 statt 38 mm breit, sonst wie die breite (gleiche Schrauben, gleiche Höhe). Drei Schrauben lösen, tauschen.
  Neu erzeugen: `python sorter_build.py narrow`, Maß `OUTLET`. Teile, die in beiden Richtungen breiter als ca. 17 mm sind, können darin stecken bleiben.
- **Schneller drucken:** `sorter_chute_narrow_fast.3mf` statt `sorter_chute_narrow.3mf`: Wand 0,8 statt 2 mm, Boden 2 mm und hinter den Schrauben 1,3 statt 2,4 mm.
  Innenform (bis auf den 0,4–1,1 mm tieferen Boden), Auflage auf der Nabe und Schrauben sind gleich. Bambu Studio, A1 mini, 0,4er Düse, PLA Basic: Profil „0.28mm Extra Draft“, Wandgenerator **Arachne**,
  ohne Stützen, 51 min und 34 g (vorher 1 h 23 min und 58 g mit „0.20mm Standard“). Zeiten vom Slicer, noch nicht gedruckt.
  Neu erzeugen: `python sorter_build.py narrow fast`, Maße `WALL`, `FLOOR`, `FRONT`.
- **Vorlage:** in `sorter/paper_boxes/`, je `.lbrn2` (LightBurn), `.pdf`, `.svg` und `.dxf`, 1:1. `sheet_350x350` hat 4 Boxen für ein Bett von 35 × 35 cm
  (14 Boxen = 3 volle Blätter und 2 Boxen vom vierten), `box` eine einzelne (158 × 163 mm) zum Testen. **Alle 14 sind gleich**, die Nummer von Hand daraufschreiben.
- **Ebenen:** `FOLD` (blau) ist ein schwacher Vor-Cut für die Knicke und läuft zuerst, `CUT` (rot) schneidet durch.
  In LightBurn stehen nur **ungetestete Startwerte**: FOLD 25 %, 50 mm/s (3000 mm/min), CUT 85 %, 10 mm/s (600 mm/min). Der Vor-Cut soll etwa halb durch den Karton gehen.
- **Karton:** 1,5 mm dick. Anderer Karton: `--thickness`. Ohne Vor-Cut: `--perforate`. Anderes Bett: `--sheet BREITExHÖHE`.
  Zuerst eine Box schneiden und einpassen. Karton brennt leicht: Absaugung und Air Assist an, nicht allein lassen.
- **Falten:** von der angeritzten Seite weg, sie liegt außen und die Rille öffnet sich. Drei Wände hochklappen, die zwei Laschen innen an die Seitenwände kleben.
- **Aufstellen:** Die Box ist zum Gehäuse hin offen, das Gehäuse ist die vierte Wand. Bis ans Gehäuse schieben, die Bodenzunge passt zwischen Schwalbenschwanz und Säule.
  Box 1 und 2 stehen am Fenster der alten Box 1, im Drehsinn der Schütte zuerst Box 1. Zum Leeren nach außen ziehen und die offene Seite dabei anheben, sonst fallen Teile heraus.
- **Geprüft im Modell** (gefaltet, 1,5 mm, Wände außerhalb der Knicklinie): keine Überschneidung mit Gehäuse, Restbox, Nachbarn und schmaler Schütte. Die Schütte zeigt 9° neben die
  Fenstermitte (halbes `PAIR` in `code/boxes.py`). Die Position der Restbox genau einstellen. Einzelne Teile können auf dem Schwalbenschwanz (z 10) liegen bleiben.
- **Inhalt:** rechnerisch rund 100 ml bis knapp unter die Fensterschwelle.

### Gehäuse mit niedrigen Öffnungen für die Papierboxen (2026-12-26)

`sorter/sorter_housing_low.3mf`, Vorschau `sorter/sorter_housing_low.png`. Ersetzt nur das Gehäuse, alle anderen Teile passen weiter. **Im Modell geprüft, noch nicht
gedruckt und nicht mit Teilen getestet.** Anlass: Kleine Teile springen auf der Rutsche und fliegen über die Boxen hinaus.

- **Öffnungen:** oben auf z 52 begrenzt statt spitz bis z 91,5, also rund 24 mm über dem Auslauf der Schütte. An der Restbox z 56 und 39 statt 56 mm breit.
- **Steg:** 3 mm breit in der Mitte jedes Fensters, so hat jede Papierbox ihre eigene Öffnung. **Nur mit der schmalen Schütte** benutzen, der breite Auslauf stünde vor dem Steg.
- **Material:** 168 statt 161 cm³. Über den Öffnungen ist die Wand 1,2 statt 2 mm dick (z 58 bis 105), sonst wären es 186 cm³.
- **Grenze:** Teile, die flach und schnell nach außen springen, kommen weiterhin durch. Hält das zu viele nicht auf: `LOW_TOP` kleiner, aber größere Teile brauchen die Höhe.
- **Druck:** wie das alte Gehäuse, ohne Stützen, im Slicer um 56,5° drehen. Oben an den Öffnungen kurze Brücken (ca. 14 mm, Restbox 19 mm).
- **Geprüft:** keine Überschneidung im Modul, schmale Schütte in 15°-Schritten rundum frei. Außen bis auf die Öffnungen unverändert.
- **Neu erzeugen:** `python sorter_build.py low`, Maße `LOW_TOP`, `LOW_REST`, `POST`.

## Verschraubung statt Kleben

Alle Fügungen sind lösbar mit M3-Senkkopfschrauben.
Den Klappenhalter halten 4× M3×8 (siehe dort). Am Vereinzeler halten zwei M3×10 mit Mutter den
Trichter (siehe dort), und eine M3×8 hält den Abweiser von außen durch die Wand
(Kernloch Ø2,5 statt der Zapfen). Die Abweiser-Schraube liegt hinter dem Trichter:
Den Abweiser also vor dem Trichter montieren.

## Archiv

Ältere Stände liegen nur lokal in `cad_backup/` und werden nicht committet.
