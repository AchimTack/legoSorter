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
| Feeder (Zuführung, Versuch) | `feeder/feeder.sc` (aus `feeder_build.py`) | `feeder_housing`, `feeder_disc`, `feeder_drop_chute` | Druckfertig überarbeitet (2026-12-20), noch nicht gedruckt, in `integration.sc` verlinkt (dort noch mit dem kurzen Einsatz `Drop_Chute`, Link aktualisieren), siehe [Feeder](#feeder-zuführung-mit-schräger-scheibe) |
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
Kameramodul (z 109), Vereinzeler 1–2 (z 206, 266), testweise der Feeder (z 326). Höhe 451 mm (nach dem Aktualisieren des Feeder-Links), ohne Feeder 330 mm inkl. Zapfen.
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
| Feeder | Rückseite der Scheibe, r 28, laufen auf der Rückwand (0,05 mm Luft). Ring r 24,5–31,5 statt r 26–29 | `feeder_disc.3mf` | im Modell |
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

Modul für oben auf den obersten Separator. Am 2026-12-20 druckfertig überarbeitet, **noch nicht gedruckt und nicht mit Teilen
getestet**. Vorschau: `feeder/feeder.png` (grün durchsichtig = Platzhalter `Driver_ULN2003`, **nicht drucken**). Erster Entwurf:
lokal in `archiv/feeder_erster_entwurf_2026-12-20/`. Maße oben in `feeder/feeder_build.py` ändern, dann (die `.3mf` danach neu
exportieren, mit `lay_on_print_faces`):
`python feeder_build.py && solidcraft-cli run feeder_build.json --save feeder.sc`

- **Prinzip:** Teile liegen in der Wanne vor einer um 50° geneigten Scheibe (Ø 140 mm, 5 mm dick). 8 Taschen
  (26 mm breit, 8,8 mm tief) nehmen Teile mit nach oben, der Rest soll zurückrutschen. Oben fällt das Teil durch das Fenster
  in der Rückwand in den Fallschacht und bei 165° auf den Kegel des Separators darunter, hinter dessen Abweiser.
- **Teilegröße:** Ausgelegt für Technic-Kleinteile bis 24 mm Länge und 8 mm Dicke (Pins, Achsen 2–3, Zahnräder 12/16, Winkel,
  1×1-Platten). Sie rutschen flach auf der Wanne an die Scheibe und passen so hochkant in den schmalen Schlitz am Rand.
  Längere oder dickere Teile (z. B. Achse 4, Stein 2×2) bleiben in der Wanne, vorher aussortieren.
- **Vereinzelung** (2026-12-20): Der Schlitz ist nur einen Pin tief, auch nach vorn: eine zweite Lage soll abrollen. Rechnerisch passen je
  Schlitz 1 Pin, 1 Achse oder 1 Zahnrad hinein (vorher bis zu 15 kurze Pins), aber bis zu 5 Teile 1×1 und 2 kleine Verbinder.
  Nur gerechnet, nicht getestet. Parameter `POCKET_W`, `POCKET_D`, `DISC_T`. Scheibe davor (28 × 18 mm, 8,6 mm dick): lokal
  `archiv/feeder_disc_tiefe_taschen_2026-12-20.3mf`, beide passen ins selbe Gehäuse.
- **Vorrat:** rund 95 cm³ bis zur Vorderkante.
- **Rand** (2026-12-20): 8 mm höher, rund um die Scheibe 14,4 statt 6,4 mm über ihrer Vorderseite, seitlich an der Wanne bis z 76 statt 68,
  damit gestapelte Teile nicht herausfallen. Die Vorderkante ist unverändert. Neu drucken: `feeder_housing.3mf`. Parameter `RIM`, `HOP_TOP`.
  Link in `integration.sc` noch aktualisieren.
  Stand davor: lokal in `archiv/feeder_vor_hoeherem_rand_2026-12-20/`.
- **Stapeln:** Bohrungen für die Zapfen des Separators bei 45°, 225° und 315°. Höhe 125 mm, ganze Maschine ca. 451 mm.

### Gegen Verklemmen

| Risiko | Lösung |
|---|---|
| Teil hängt halb im Fenster, die Tasche schert es an der Fensterkante ab | Fenster 58 mm (hinten) bis 66 mm (vorn) breit, Kanten 45° schräg: sie heben das Teil aus der Tasche, statt es einzuklemmen |
| Teil klemmt am Wannenrand über dem Fenster | Der Rand ist dort weg, das Fenster ist oben offen. Die Randenden sind innen angeschrägt |
| Teil verkantet in der Tasche | Tasche wird nach hinten je Seite 1 mm weiter, vorn 0,8 mm Fase |
| 32 mm lange Teile verkeilen sich quer im Fallschacht (vorher 31 mm, parallele Wände) | Innenwand entfallen. Der Einsatz `Drop_Chute` hat mindestens 40 mm Durchgang |
| Scheibe taumelt auf der Welle, Teile geraten in den Randspalt | Ring r 24,5–31,5 mit drei [Gleitpunkten](#gleitpunkte-ptfe-2026-12-20) hinten an der Scheibe hält 0,6 mm Abstand zur Rückwand |
| Vorstehende Nabe hält Teile fest | Keine Nabe mehr, Scheibe vorn eben. Nur die Motorwelle steht 1,9 mm vor |
| Motorkabel hängt auf den drehenden Kegel darunter | Öffnung in der Seitenwand, das Kabel geht direkt nach außen zum Treiber. Keine Kabelbinder-Schlitze mehr: Kabel straff nach außen ziehen |

Was bleibt: Zwischen Scheibe und Wanne sind 0,8 mm Luft, dünnere Teile (Folien, Gummis) können hineingeraten. Der Motor merkt
eine Blockade nicht. Die Software dreht deshalb spätestens nach 180° um 45° zurück und schnell wieder vor (`SHAKE_BACK` in `code/camera_module/separator.py`).

### Einsatz im Fallschacht (`Drop_Chute`)

Ohne Einsatz fallen die Teile rund 14 cm frei auf den drehenden Kegel und springen (2026-12-20, nicht getestet).

- **Prinzip wie beim Trichter:** Eine 40°-Rampe (Trichter 38–39°) fängt die Teile unter dem Fenster nach ca. 9 cm und lenkt sie
  nach innen. Eine Schutzwand stoppt sie vor dem Motor, dann rutschen sie auf dem Kegel wieder nach außen.
- **Durchgang:** Rampe bis Schutzwand 40 mm, Breite 54 mm, bis zum Motor 41 mm (Trichter innen rund 30 mm tief).
  Rampenkante bis Kegel 34 mm.
- **Schürze im Separator** (2026-12-20): Auswurf- und Einlassfenster des Separators liegen beide auf derselben Seite des Schachts.
  Die Wand auf dieser Seite reicht jetzt 14–32 mm in den Separator hinein, die Schutzwand 8–15 mm. So sollen springende Teile nicht
  mehr direkt in die Fenster gelangen. Die Seite, zu der der Kegel die Teile wegdreht, bleibt offen. Nur im Modell geprüft.
- **Luft unter der Schürze:** 13 mm über dem Kegel, gut 11 mm über den Stegen. Teile, die am Abweiser vorbei eine zweite Runde
  drehen, sollen liegend (bis 8 mm) darunter durchpassen. Flache Sprünge gehen deshalb weiter durch. Parameter `SKIRT_GAP`.
- **Aufsetzen:** Der Einsatz steht unten 32 mm aus dem Feeder heraus. Feeder gerade von oben aufsetzen (1,2 mm Luft zum Gehäuse)
  und nicht auf dem Einsatz abstellen.
- **Einbau:** nach dem Motor von unten einschieben, 2× M3×8 Senkkopf von außen durch die Seitenwände (x 68, z 15).
  Das Motorkabel läuft über die Schutzwand. Für den Motor wieder herausnehmen.
- **Dämpfen:** Auf die Rampe passt ein Streifen Filz oder Moosgummi, 1–2 mm.
- **Drehrichtung:** von der Wanne aus gesehen im Uhrzeigersinn. Dann fallen die Teile auf der vom Abweiser abgewandten Seite.
- **Offen:** Das unbenutzte Einlassfenster des obersten Separators (ca. 120–141°, z 28–55) ist durch die Schürze abgeschirmt, aber
  nicht verschlossen. Beim ersten Test beobachten.
- **Druck:** kopfüber (die `.3mf` liegt schon richtig), ohne Stützen, mit Brim, 76 × 79 × 61 mm. Er steht nur auf schmalen Kanten
  (357 mm²). Parameter `RAMP_X`, `RAMP_A`, `GUARD_X`, `CHEEK_Y`. Vorher, ohne Schürze: lokal `archiv/feeder_drop_chute_kurz_2026-12-20/`.

### Motor und Treiber

- **Motor:** 28BYJ-48 hinter der Scheibe, 2× M3×8 Senkkopf von vorn durch die Rückwand, Muttern hinten. Einbauen, bevor die
  Scheibe steckt und das Modul aufgesetzt wird:
  1. Gehäuse auf die Seite legen, Motorstecker durch die Öffnung in der Seitenwand nach außen fädeln.
  2. Motor von unten gerade auf die Rückwand schieben (seit die Schachtwand fehlt, ohne Kippen).
  3. Schrauben von vorn durchstecken, Muttern durch den offenen Schacht ansetzen und mit einer Spitzzange halten, von vorn festziehen.
  4. Prüfen, dass die Schraubenköpfe nicht vorstehen (0,6 mm Luft zur Scheibe), dann die Scheibe aufstecken und den Einsatz `Drop_Chute` einschieben.
- **Treiber** (2026-12-20, nicht gedruckt): außen an der Seitenwand neben der Kabelöffnung, auf zwei einfachen Stegen mit Schraublöchern wie im ersten druckfertigen Stand.
  Die Platine wird von außen direkt angeschraubt, 4× M2×6 in Kernlöcher Ø1,8. Kein eigener Halter. Mitte x 42, z 28: so passt der Schraubendreher
  auch unten gerade über den Ring. Parameter `DRV_X`, `DRV_Z`. Verworfen: Wandstück auf dem Ring (`archiv/feeder_treiber_aussen_2026-12-20/`) und Standardhalter auf
  gewölbtem Polster (`archiv/feeder_standardhalter_2026-12-20/`), beide lokal.
- **Kabel:** Motorstecker durch die Öffnung 9 × 17,5 mm in der Seitenwand direkt zum Treiber. Überschüssiges Kabel außen lassen, es darf nicht auf den Kegel hängen.
- **Pins:** IN1–IN4 an Pin 16/18/22/32 (GPIO 23/24/25/12), vorher für den entfallenen dritten Separator vorgesehen.

### Druck und Prüfung

- **Druck ohne Stützen**, alle drei `.3mf` liegen richtig. Gehäuse aufrecht, 175,2 × 175,2 × 120 mm, nur ein schmaler Brim passt.
  Scheibe mit der ebenen Vorderseite aufs Bett. Stützen im Slicer ausschalten.
- **Flachste Fläche:** Unterseite der Wanne, 40° über der Waagerechten (Trichter: 33–39°). Ein Kiel unter der Wanne sorgt dafür,
  dass nichts in der Luft beginnt. Sonst nur kleine Brücken bis 5,4 mm (Zapfenbohrungen).
- **Geprüft im Modell:** schichtweise (0,2 mm) keine frei schwebenden Stellen, Netze geschlossen, keine Überschneidung im Modul
  und mit dem Separator darunter.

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
| Licht | IR-LEDs an der Kamera | eine weiße 3-mm-LED im Halter |
| Klappe | 52 mm lang | 41,3 mm lang, außen kürzer, Achse und Servo 3 mm tiefer (z 34) |
| Objektiv bis Klappenboden | ca. 38 mm | ca. 33 mm, **neu scharfstellen** |
| `Gap_Cover` | nötig | entfällt, die Gehäusewand schließt den Schlitz |

- **Drucken:** Gehäuse, Klappenhalter, Servoträger, Klappe, alle ohne Stützen. Der Deckel `Lid` ist der aus v1 (`camera_module_lid_source.step`), nur die zwei inneren Halterlöcher sitzen
  jetzt bei x 37,2 / y ±19,2 statt 41,25 / ±15. Ein vorhandener Deckel passt weiter, wenn dort zwei Löcher Ø3,4 gebohrt und oben angesenkt werden. Die alten zwei Löcher dann
  nicht benutzen, dahinter liegt die Kameraplatine.
- **Einlass:** Die Unterkante folgt dem Trichterauslauf und liegt 0,5 mm über dessen Unterkante, so deckt der Trichter den Spalt ab. Der
  obere Teil der 60°-Rampe sitzt als Keil am Gehäuse, der untere am Halter.
- **Halter:** Außenwand folgt der Klappenkante mit 0,4 mm Luft und reicht bis zum Klappenboden, so springen keine Teile nach außen.
  4× M3×8 (außen nicht mehr M3×10).
- **Servoträger** (`Servo_Bracket`, 22 × 63 × 4 mm): abnehmbar, damit Servo, Horn und Klappe als fertige Einheit eingebaut werden:
  1. Servo von außen in den Träger stecken und anschrauben, auf Mittelstellung fahren.
  2. Horn an die Klappe schrauben, beides auf die Welle stecken, Hornschraube durch das Ø4,5-Loch in der Klappe anziehen.
  3. Einheit von unten in den Halter schieben, bis der Träger oben anstößt, dann 4× M3×10 Senkkopf von außen.
  Der Halter muss dafür aus dem Gehäuse heraus sein. Geprüft mit Platzhaltern für Servo und Horn (32 mm lang, waagerecht).
- **Lage seit 2026-12-20:** Klappe, Servo und Halterunterkante 3 mm tiefer, Kamera 3 mm weiter innen (Objektiv bei x 57,5), Mulde 1,5 mm mit nach innen.
- **Kamera:** ohne IR-Platinen. Sie liegt auf den Ecken der Platine (25 × 30 mm) und rastet in zwei Federarme, keine Schrauben.
- **LED:** eine PATIKIL 3 mm, vorverdrahtet, 3–6 V, 20 mA, mittig in der inneren Wand (z 56), waagerecht nach außen. Mehrere wären zu hell und
  verschlechtern die Erkennung. Von hinten einschieben (Bohrung Ø3,2, hinten Ø6,6 für den Schrumpfschlauch) und mit einem Tropfen Heißkleber
  sichern. Die Spitze liegt 2,5 mm hinter der Wandfläche, damit die Kamera nicht direkt hineinsieht. An **5 V und GND**, nicht an einen
  GPIO-Pin. Durchmesser hinten geschätzt, vor dem Kleben prüfen.
- **Mulde in der Klappe** (Vorschau `camera_module_flap.png`): flache Mitte unter dem Objektiv, Schrägen seitlich 28°, außen 22°, innen nur 8°,
  damit die Teile beim Kippen herausrutschen. Maße `DISH_*` im Skript. Grobe Simulation (Kugel mit Reibung, ohne Kippen und Verhaken):
  44–68 % statt 18–21 % der Teile bleiben näher als 8 mm an der Mitte liegen. Mit echten Teilen nicht getestet.
- **Klappe:** stößt bis 80° nicht mehr ans Objektiv. Nach unten begrenzt die Schütte: 1,8–2,5 mm Luft bei 50°, 1,3 mm bei 55°, 1,1 mm bei 60°
  (in 8 Stellungen der Schütte). Nicht weiter als 55° kippen.
- **Software:** Der Bildausschnitt `FLAP` in `code/camera_module/recognize.py` passt nicht mehr, danach „Calibrate white“.
- **Geprüft im Modell:** keine Überschneidung mit Sorter, Schütte, Separator und Trichter; Halter lässt sich mit dem Deckel von oben einsetzen
  (0,4 mm Luft); schichtweise keine frei schwebenden Stellen. Engste Stelle für Teile: 14,5 mm zwischen Objektiv und Rampe (v1 ca. 11).
- **Restlicht:** von unten am Klappenrand (1,6 mm je Seite) und durch die Schlitze der Federarme.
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

## Verschraubung statt Kleben

Alle Fügungen sind lösbar mit M3-Senkkopfschrauben.
Den Klappenhalter halten 4× M3×8 (siehe dort). Am Vereinzeler halten zwei M3×10 mit Mutter den
Trichter (siehe dort), und eine M3×8 hält den Abweiser von außen durch die Wand
(Kernloch Ø2,5 statt der Zapfen). Die Abweiser-Schraube liegt hinter dem Trichter:
Den Abweiser also vor dem Trichter montieren.

## Archiv

Ältere Stände liegen nur lokal in `cad_backup/` und werden nicht committet.
