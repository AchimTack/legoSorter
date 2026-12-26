# Eigene Teileerkennung (Ersatz für Brickognize)

Stand 2026-12-22: Klassenliste und Blender-Szene stehen, Probelauf mit 10 Klassen trainiert (Renderings 97 %,
echte v1-Fotos 50 %). **Noch kein voller Datensatz.**

Ziel: ein Klassifikator, der auf dem Pi 3B lokal läuft und `recognize.recognize()` ersetzt, mit gleicher Rückgabe
`(part_id, name, score, frame)`. Trainiert wird nur auf synthetischen Bildern aus der nachgebauten Kameraszene.
Die echten Fotos vom Pi dienen zum Abgleich und zum Testen.

## 1. Befund aus den Pi-Daten

Am 2026-12-22 vom Pi geholt, liegt in `ml/data/pi/` (nicht im Repo): 1171 Fotos mit 1296 × 972 Pixeln und
`parts.csv` mit 856 Zeilen.

- **Log:** 38 verschiedene Teilenummern. Häufig sind 2780 (314×), 6558 (128×), 43093 (80×), 32054, 15100 und 3749.
  110 Zeilen sind „several parts at once“, 19 nicht erkannt. Die Labels stammen von Brickognize und sind **nicht geprüft**.
  Stichproben zeigen Fotos mit zwei Teilen, die trotzdem als ein Teil geloggt sind.
- **Die Fotos stammen von Kameramodul v1.** v2 ist noch nicht gedruckt. Dort sitzt das Objektiv etwa 5 mm näher am
  Klappenboden, und die Beleuchtung soll besser werden. Die Fotos taugen deshalb für die Objektivdaten, aber **nicht** als
  Vorbild für Licht und Schatten.
- **Objektiv, rückgerechnet ohne Schachbrett** (`ml/scene/camera_guess.json`):
  - Methode: 231 Fotos schwarzer 2780-Pins (Länge 15,8 mm) an verschiedenen Bildstellen. Modell: Fischauge mit
    gleichabständiger Projektion, r = f · θ.
  - Ergebnis: **f ≈ 720 px** (660–800), also etwa 2,0 mm. In der Pin-Ebene etwa **15 px/mm** in der Bildmitte, zum Rand
    hin weniger.
  - Kontrolle am Medianbild der leeren Klappe: Die Bodenbreite 37,6 mm sollte 508 px ergeben, gemessen sind ~500 px.
    Die Wandoberkanten sollten ~665 px auseinander liegen, gemessen ~655 px.
  - Für v2 (Objektiv 5 mm näher) ergibt das etwa 17 px/mm.
  - Eine Messung mit Schachbrett kann später folgen, ist aber nicht nötig, um anzufangen.
- **Bildqualität:**
  - Die Fotos sind Einzelbilder aus dem MJPEG-Videostrom, nur **~35 KB** pro Bild. Kanten sind deutlich verwaschen.
  - Der Fokus ist leicht weich, die Unschärfe liegt bei etwa 2–3 px.
  - Der Weißabgleich schwankt (einzelne Bilder stark orange), typisch für NoIR.
  - Auf der Klappe sieht man die senkrechten 3D-Druck-Rillen, oben ein helles Lichtband und harte Schatten (v1: IR-LEDs an der Kamera).
- **Reibrippen erkennbar? Nur teilweise:**
  - Blauer 6558: bei passender Lage als schwache helle Längslinien sichtbar.
  - Tan 32556 (ohne Rippen): Schaft klar glatt, die Schlitze gut zu sehen.
  - Schwarzer 2780: Rippen **nicht** zu sehen. Nur Bund und Schlitz sind erkennbar, Schwarz verschluckt alles.
  - Grauer 3673: keine Rippen, aber das Bild ist so weich, dass ich das nicht sicher von „nicht sichtbar“ trennen kann.
  - Folge: Die Paare mit/ohne Reibung sind mit der heutigen Bildqualität **an der Form allein nicht sicher** zu trennen.
    In der Praxis trägt die Farbe die Information (LEGO-Konvention: schwarz/blau = Reibung, grau/tan = ohne).
- **Pi-Software bleibt vorerst unverändert** (Entscheidung 2026-12-22). Das Modell muss deshalb mit den heutigen
  Videoframes (~35 KB, JPEG) zurechtkommen, also mit starker JPEG-Augmentierung trainiert werden.

## 2. Klassen

**Nur Technic.** Steine, Platten, Fliesen und andere System-Teile bekommen keine Klasse. Sie werden als
„anderes Teil“ gerendert und landen in der Restbox (Abschnitt 5).

Die Liste entsteht automatisch, nicht aus dem Gedächtnis:

1. **Rebrickable-Daten** (frei, CSV): `parts`, `part_categories`, `inventory_parts`, `inventories`, `sets`.
   Daraus zählen, in wie vielen Sets jedes Teil vorkommt. Nur Kategorien, deren Name mit „Technic“ beginnt.
   Die Webseiten von Rebrickable blocken automatische Abrufe, die CSVs auf `cdn.rebrickable.com` sind direkt erreichbar.
2. **LDraw-Bibliothek** (`complete.zip`): Zu jedem Teil die Geometrie suchen, auch für die Renderings.
   Die Rebrickable-Nummer ist meist gleich dem LDraw-Dateinamen, sonst wird ein Buchstabe ergänzt oder entfernt.
3. **Größe aus der LDraw-Geometrie:** Begrenzungsquader messen. Die Grenze steht unten bei „Ergebnis“.
4. **Die 100 häufigsten** davon werden Klassen, ergänzt um alles, was im Pi-Log vorkommt.

Jede Teilenummer ist eine eigene Klasse, auch bei fast gleichen Teilen. Ausnahme: Rebrickable führt manche Teile als
reine Formvarianten („mould“, z. B. 32062 unter 3704). Die zählen unter einer Nummer. Mögliche Verwechslungen (gleiche
Kategorie, alle Maße innerhalb 1 mm) stehen in der Spalte `confusable_with` und werden im Test einzeln ausgewertet.

**Ergebnis** (`ml/parts/build_classes.py`, Stand 2026-12-22): [`parts/classes.csv`](parts/classes.csv) mit
**101 Klassen**, das sind die 100 häufigsten plus 49283 aus dem Pi-Log. [`parts/others.csv`](parts/others.csv) mit
571 Teilen für „anderes Teil“. [`parts/colors.json`](parts/colors.json) enthält die Farbanteile je Teil.

- Gezählt werden Sets ab 2000. Vorn liegen 2780 (3526 Sets), 3704, 3700, 43093 und 4274, hinten 4019 (87 Sets).
- **Größengrenze:** längste Seite ≤ 25,3 mm, dünnste ≤ 10 mm. Das ist etwas mehr als die Feeder-Auslegung
  (24 × 8 mm), weil 32016 (25,0 × 9,4 × 9,1 mm) laut Log 13-mal durchgelaufen ist.
- **Brickognize-Nummern:** Brickognize liefert BrickLink-Nummern, Rebrickable nutzt teils andere. Zugeordnet:
  4265c → 32123a, 6538c → 59443, 4073 → 6141.
- **Ohne LDraw-Datei** sind nur große oder seltene Technic-Teile (z. B. 4369 Kolben). Sie fehlen in beiden Listen.
- Ob alle 101 wirklich durch den Feeder passen, ist nur gerechnet. Flache 3 × 3-Teile (2723, 32056, 60484) sind
  Kandidaten zum Streichen, wenn sie hängen bleiben.

**Farbe wird genutzt** (Entscheidung 2026-12-22). Die Klassen bleiben farbunabhängig, aber jedes Teil wird mit seiner
echten Farbverteilung aus den Rebrickable-Inventaren gerendert, dazu etwa 20 % Zufallsfarben. So lernt das Modell die
LEGO-Konvention (schwarz/blau = mit Reibung, grau/tan = ohne), bleibt aber bei seltenen Farben brauchbar.
Unter IR-Licht und mit dem NoIR-Farbstich sind die Farben verfälscht. Die Farbaugmentierung bildet das nach.

## 3. Szene

- **Renderer:** Blender 4.x headless (`blender -b -P …`) mit Cycles auf der A3000 (OptiX).
  Teile kommen über den LDraw-Importer (ImportLDraw-Addon) mit Logo auf den Noppen.
  Physik über Blenders Rigid Body. BlenderProc wäre eine Alternative, bringt aber eine zweite Abstraktionsschicht ohne Nutzen.
- **Geometrie aus dem CAD von Kameramodul v2:** Klappe (`Flap`) mit Mulde, Klappenhalter (`Flap_Holder`) mit Innenwand,
  Rampe und Schutzwand. Dazu Objektivlage (`LENS_X`, `LENS_Z`) und die zwei LEDs (`LED_Y`, `LED_Z`, `LED_TILT`, `LED_IN`), alles aus
  `camera_module_build.py`. Export als STL in lokalen Koordinaten über SolidCraft, nach `ml/scene/`.
- **Kamera:** Blender-Kamera als Fischauge (Cycles „Fisheye Equidistant“) mit den Werten aus
  `ml/scene/camera_guess.json`. Die Eintrittspupille liegt etwa 12 mm über der Objektivspitze. Brennweite und
  Pupillenlage werden beim Rendern leicht gestreut (f ± 8 %, Lage ± 2 mm), damit eine falsche Schätzung nicht ins
  Modell einbrennt.
- **Teile fallen lassen:** Ein Teil (selten zwei) startet über der Rampe mit zufälliger Lage und Drehung und fällt auf
  die Klappe. Das Bild entsteht, wenn alles ruht. So entstehen die echten Ruhelagen (Pins liegen meist flach,
  Zahnräder auf der Seite) und die Schräglage in der Mulde von selbst.
- **Material, Licht, Kamera zufällig variiert (Domain Randomization):**
  - Klappe weiß bis cremefarben, mit Druckrillen als Normal-Map.
  - Licht: die zwei LEDs aus v2 als kleine Spots mit schwankender Helligkeit, dazu wechselndes Umgebungslicht
    durch die Gehäusefenster. Da das Licht in v2 besser werden soll, wird es **breit gestreut** statt an die
    v1-Fotos angepasst: von hart mit Schatten bis weich und gleichmäßig.
  - Kunststoff von matt bis glänzend, leichte Kratzer.
  - Fokus und Unschärfe 1–3 px, Rauschen, Farbstich wie NoIR, Weißabgleich-Fehler.
  - JPEG-Qualität 25–95, weil der Pi weiter die stark komprimierten Videoframes speichert.
  - Abgleich: Ein Leerbild-Rendering wird nur grob mit den v1-Fotos verglichen (Maßstab, Verzeichnung). Der eigentliche
    Abgleich folgt mit den ersten v2-Fotos.
- **Menge:** etwa 1000 Bilder pro Klasse, also 100 000. Bei ~0,4 s pro Bild (Cycles, 64 Samples, Denoiser,
  512 × 512 um die Klappe) sind das etwa 11 h, also eine Nacht. Zuerst ein Probelauf mit 10 Klassen × 200 Bildern.

## 4. Ausschnitt und Modell

- **Ausschnitt mit festem Maßstab:** Bild entzerren, das Teil per Differenz zum Leerbild finden (wie in `auto.py`).
  Um die Mitte ein festes Quadrat von 32 × 32 mm ausschneiden und auf 384 × 384 skalieren, das sind 12 px/mm,
  knapp unter den echten 15 (v1) bzw. 17 (v2). Die Größe des Teils bleibt so Information, es wird nie auf
  Bildfüllung gezoomt.
- **Augmentierung:** Drehung um die Bildmitte (beliebig), Helligkeit, Kontrast, Farbstich, Unschärfe, JPEG.
  **Kein Spiegeln**, weil es spiegelbildliche Teile gibt.
- **Modell:** MobileNetV3-Large oder EfficientNet-Lite0, vortrainiert auf ImageNet, feinjustiert auf 384 px.
  Training mit PyTorch und AMP auf der A3000, Batch 32–64, passt in 6 GB. Etwa 30 Epochen, ein paar Stunden.
- **Pi 3B:** Export nach ONNX, Inferenz mit `onnxruntime` (aarch64, Pi OS 64 bit). Bei 384 px geschätzt 0,3–0,6 s
  pro Teil. Das ist bei ~10 s Zyklus unkritisch. Falls nötig int8-Quantisierung. Modelldatei ~10–20 MB,
  wird per `scp` kopiert und nicht committet.

## 5. Restbox (unsichere Erkennung)

- Die Wahrscheinlichkeiten werden über Temperature Scaling auf echten Fotos kalibriert. Unter einer Schwelle geht das
  Teil in die Restbox. Die Schwelle wird so gewählt, dass auf dem echten Testset z. B. < 1 % falsch einsortiert wird.
- Zusätzlich eine Klasse **„anderes Teil“**: gerendert aus zufälligen anderen LDraw-Teilen, die in den Feeder passen.
  Das sind **alle System-Teile** (Steine, Platten, Fliesen, Schrägen, z. B. 3024, 4073, 3005) und seltene Technic-Teile,
  die keine eigene Klasse haben. So lernt das Modell, dass nicht jedes Teil eines der 101 ist. Diese Klasse geht
  immer in die Restbox.
- Mehrere Teile auf der Klappe: Die bestehende Pixelzählung aus `auto.py` bleibt. Zusätzlich gibt es Renderings mit zwei
  Teilen, die als „mehrere“ gelabelt sind.

## 6. Test mit echten Fotos

- Die 856 Pi-Fotos (v1) und später Fotos von v2 bekommen geprüfte Labels: eine kleine Seite zeigt jedes Foto
  mit dem Brickognize-Vorschlag, ich bestätige oder korrigiere. Ziel: mindestens 20 echte Fotos je Klasse für die
  häufigen Teile, gezielt auch für alle Verwechslungspaare.
- Kennzahlen: Trefferquote gesamt, je Klasse und je Verwechslungspaar, Anteil Restbox, Fehlsortierungen.
  Vergleich mit Brickognize auf denselben Fotos.
- Echte Fotos werden **nicht** zum Training benutzt, solange es nicht nötig ist. Erst wenn die Lücke zu groß bleibt,
  ein kurzes Feintuning mit einem Teil davon, dann aber mit getrenntem Testset.

## 7. Ordner

`ml/` und nicht `model/`: „Modell“ heißt im Repo schon CAD (`cad/`, LDraw-Modelle).

| Pfad | Inhalt | im Repo |
|---|---|---|
| `ml/PLAN.md` | dieser Plan | ja |
| `ml/parts/` | `build_classes.py`, `classes.csv`, `others.csv`, `colors.json` | ja |
| `ml/scene/` | Export der Klappengeometrie, Kamerakalibrierung | ja (klein) |
| `ml/render/` | Blender-Skripte: Szene, Fallsimulation, Randomisierung | ja |
| `ml/train/` | Ausschnitt, Datensatz, Training, Export | ja |
| `ml/eval/` | Labelseite, Auswertung gegen echte Fotos | ja |
| `ml/data/` | Pi-Fotos, Renderings, LDraw-Bibliothek | nein (`.gitignore`) |
| `ml/runs/` | Checkpoints, Logs, ONNX | nein (`.gitignore`) |
| `code/recognize_local.py` | Inferenz auf dem Pi, gleiche Schnittstelle wie `recognize.py` | ja |

## 8. Reihenfolge

1. ✅ Daten vom Pi holen, Bildqualität prüfen, Objektiv rückrechnen.
2. ✅ Klassenliste aus Rebrickable-CSVs und LDraw-Bibliothek (beide in `ml/data/`): `parts/classes.csv`,
   `parts/others.csv`, `parts/colors.json`.
3. ✅ Klappengeometrie von v2 aus SolidCraft als STL exportiert (`ml/data/scene/`: Klappe, Halter, Gehäuse, Deckel).
4. ✅ Blender-Szene (`ml/render/scene.py`, Blender 5.2, Cycles/OptiX):
   - LDraw-Teile über einen eigenen Konverter (`ml/render/ldraw_mesh.py`, 672 Teile nach `ml/data/meshes/`).
     Ein LDraw-Add-on für Blender 5.2 gibt es nicht.
   - Fischauge über Blenders Polynom-Typ (r = f · θ), weil der Equidistant-Typ die Ecken abschneidet.
   - Licht (CAD-Stand 2026-12-22, 13:48): **zwei** weiße 3-mm-LEDs in der inneren Wand bei y ±15,5, Austritt z 62,
     45° nach oben. Sie beleuchten Decke und Wände, die Klappe bekommt nur Streulicht.
     Typ: PATIKIL 3 mm, 3–6 V, vorverdrahtet, **kaltweiß, klares Gehäuse**. Daher Lichtfarbe kaltweiß
     (etwa 6000–7500 K) und ein enger Strahl, 18–45° gestreut (Datenblatt fehlt, 20–30° ist für klare 3-mm-LEDs üblich).
     Leuchtfleck ≤ 1,5 mm Radius, beide LEDs ±15 % unterschiedlich hell. Ergebnis: weiches, gleichmäßiges Licht,
     Bildmedian der leeren Klappe etwa 120–140 von 255.
     Die LEDs hängen fest an 5 V und lassen sich nicht per Software dimmen. Wird die Helligkeit an der Hardware
     geändert (Vorwiderstand), den Faktor `power` in `scene.py` an die ersten v2-Fotos anpassen.
   - Teile fallen per Rigid Body auf die Klappe und bleiben in echten Ruhelagen liegen. ~16 s pro Bild in voller Größe.
   - Ein Render und ein v1-Foto, beide auf gleiche mm zugeschnitten, zeigen den Pin gleich groß.
   - Stapelbetrieb: `--jobs` rendert viele Bilder in einem Blender-Start (`ml/render/make_jobs.py` schreibt die
     Jobliste), nur ein Quadrat von 640 px um das Teil, 32 Samples. Etwa 3,3 s pro Bild mit zwei Prozessen.
   - Noch offen: Leerbild und Licht mit den ersten v2-Fotos abgleichen.
5. ✅ Probelauf: 10 Klassen × 200 Bilder, kurzes Training, Test auf echten Fotos dieser 10 Klassen.
   - **Ergebnis (2026-12-22, `ml/runs/pilot/report.txt`):** Renderings 97 % richtig, echte v1-Fotos nur 50 %
     (je nach Epoche 50–67 %). Ab Score 0,7 werden 24 % einsortiert, davon 88 % richtig, der Rest geht in die Restbox.
   - Gut: 32184 15/15, 15100 20/21, 32556 6/7, 43093 80 %, 6558 75 %.
   - Schlecht: schwarzer Pin 2780 nur 25 %, meist als 15100 (129-mal) oder 3673 (36-mal), mit niedrigem Score.
   - Ursachen: harte Schatten und helle Lichtstreifen der einen v1-LED (Renderings haben das weiche v2-Licht),
     schwarze Ränder in echten Ausschnitten am Bildrand, ungeprüfte Labels (einige „2780“ sind blau, also falsch).
   - Nächste Schritte: zuschaltbares hartes Zusatzlicht im Rendering, schwarze Ränder als Augmentierung, runde
     Maske gegen graue Ecken nach der Drehung, schnelleres Rendern; echte Labels prüfen.
   - Klassen: 2780, 3673, 6558, 32556, 43093, 3749, 32054, 15100, 3713, 32184 (drei Reibung/ohne-Paare dabei).
   - Echte Testbilder: `ml/train/real_testset.py` schneidet 568 v1-Fotos aus (Teil per Differenz zum Leerbild
     desselben Laufs, 32 × 32 mm). Labels sind ungeprüft von Brickognize; 2780 und 6558 stellen 2/3 davon.
   - Training: `ml/train/train.py`, MobileNetV3-Large, Bildfehler (Rauschen, Unschärfe, Farbstich, JPEG 25–95)
     werden beim Training zufällig zugefügt, die Renderings bleiben sauber.
   - **Pi 3B gemessen (2026-12-22, `ml/pi/bench_onnx.py`, MobileNetV3-Large, onnxruntime, Pi OS 64 bit):**

     | Eingang | 2 Threads | 4 Threads | Speicher |
     |---|---|---|---|
     | 256 px | 0,34 s | 0,51 s | 130 MB |
     | 320 px | 0,52 s | 0,75 s | 152 MB |
     | 384 px | **0,72 s** | 1,05 s | 177 MB |

     int8 ist auf dem A53 **langsamer** (0,6–1,2 s), also float32 nehmen. 2 Threads sind schneller als 4.
     384 px mit 0,7 s pro Teil passt gut in den ~10-s-Zyklus und in 1 GB RAM. Entscheidung: 384 px bleibt.
6. Volle Runde (seit 2026-12-22, nach der LED-Änderung verkleinert, siehe unten; **Training mit echten Daten erst nach v2-Fotos bewerten**):
   - Rendern: 101 Klassen × 600 Bilder + 3000 „anderes Teil“ (alle 571 Teile aus `others.csv`), 63 600 Bilder.
     16 Samples, Maßstab 0,75 (12,75 px/mm, so viel wie das Modell nutzt), ein Bild pro Fall. Lässt sich mit
     `--n 1000` erweitern, ohne Bilder zu wiederholen.
   - Rendern ist ~4× schneller als im Probelauf: 90 % der Zeit ist Path Tracing, sie wächst mit den Pixeln.
     Mehrere Bilder pro Fall bringen kaum etwas (Physik nur 0,1 s).
   - Physik kollidiert mit groben, unsichtbaren Kopien von Klappe und Halter (3000/4000 statt 20 000/76 000
     Dreiecke). Mit den feinen STLs zitterten flache Teile (2723) bis zu 30 s pro Fall.
   - Drei Blender-Prozesse parallel: 0,8 s pro Bild, ~14 h für den ganzen Satz. Fortschritt:
     `ml/render/progress.py ml/data/render/full --watch`.
   - **Neue LED-Richtung (2026-12-22 abends):** Die LEDs sind jetzt zusätzlich 45° zur Seitenwand gedreht (`LED_YAW`), Halter,
     Deckel und Klappe sind geändert. Der Satz `full` wurde deshalb bei 21 287 Bildern (~200 pro Klasse) gestoppt und bleibt
     als Grundstock. Neu: `ml/data/render/v2_led45` mit 100 Bildern pro Klasse + 500 „anderes Teil“, eigene Seeds
     (`make_jobs.py --first 5000`). STLs nach CAD-Änderungen: `ml/render/export_scene.py`, LED-Werte in `scene.py` von Hand.
     Vergleich von 12 gleichen Fällen: Licht ähnlich, meist etwas heller, dazu der Lagerkegel der Klappe im Bild.
     Training mit beiden Sätzen, Validierung nur auf dem neuen:
     `train.py --renders ml/data/render/v2_led45 --extra ml/data/render/full --real ml/data/real_v1 --run ...`.
     Mit `--per_class 25/50` lässt sich prüfen, ob mehr Bilder noch helfen; danach nur für verwechselte Teile nachrendern.
   - Runde Maske (32 mm) auf Renderings und echten Ausschnitten statt grauer Ecken nach der Drehung.
   - Offen bis v2-Fotos: hartes Zusatzlicht, schwarze Ränder als Augmentierung, Kalibrierung der Restbox-Schwelle.
   - **Häufigkeit und Schwierigkeit getrennt behandeln** (Entscheidung 2026-12-22):
     1. Gleich viele Renderings pro Klasse. Mehr Bilder für häufige Teile würden die Häufigkeit ins Modell backen
        und seltene Doppelgänger (z. B. 3673 ohne Reibung) auf das häufige Teil (2780) ziehen.
     2. Nach dem Training die Verwechslungen pro Klasse auf den Renderings auswerten. Für die schwierigsten Klassen
        (erwartet: Pin-Familien, Achs-Pins, Verbinder) nachrendern, z. B. 1200 statt 600 Bilder:
        `make_jobs.py --parts ... --n 1200` ergänzt nur die fehlenden Bilder.
     3. Häufigkeit erst bei der Entscheidung auf dem Pi: Score × Häufigkeit, neu normiert (Prior). Häufigkeit aus
        `sets` in `classes.csv`, später aus dem eigenen Sortier-Log. Kleine Tabelle, ohne neues Training änderbar;
        fließt auch in die Restbox-Schwelle ein.
   - **Zwischenmodell `hour1` (2026-12-22):** 1 h Training auf 5 456 Renderings (~53 pro Klasse), 102 Klassen.
     Renderings 92 %, echte v1-Fotos 48 % (10 Klassen). Unklare Teile landen meist in „anderes Teil“ statt im
     falschen Fach. Ab Score 0,7: 15 % einsortiert, davon 87 % richtig.
7. Auf den Pi bringen: `code/recognize_local.py` (gleiche Antwort wie `recognize.py`, Test auf Fotos,
   noch nicht im Sortierer), Modell in `code/model/` (nicht im Repo). Danach Umschalter
   Brickognize/lokal, Vergleichslauf.

Python lokal: 3.14 in `ml/.venv` (Pillow, NumPy, SciPy, PyTorch 2.11 mit CUDA 12.8).
Blender bringt sein eigenes Python mit.

## Neustart mit Kameramodul v2 (2026-12-24)

- Szene auf das Modul vom 2026-12-24 umgestellt (Achse 46,5/31, Kamera und LEDs 3 mm höher) und an echten Fotos
  ausgemessen: `ml/scene/camera_v2.json` (f 646 px, Pupille z 70,1, Klappe bei 1550 µs 6° nach außen geneigt,
  15,3 px/mm). Kanten im Render und im Foto liegen etwa 5 px auseinander.
- Licht am Foto der leeren Klappe angepasst: zwei LEDs (kaltweiß, Kegel 85–150°) und leicht leuchtende Wände (Licht durch das weiße Gehäuse, 25–55 % des Lichts auf der Klappe), kein Raumlicht durch Spalten. Ränder im Foto rosa und heller (Linsenkorrektur des Pi): in `train.py` als
  Farbverlauf nachgebildet. Farbstiche dort enger, weil die Kamera jetzt auf Weiß kalibriert ist.
- 3704 wird abwechselnd glatt und mit Kerben (32062) gerendert.
- Bilder: nur `ml/data/render/v3_real`, 200 pro Klasse + 300 „anderes Teil“. Ältere Renders werden nicht mehr benutzt.
- Test: `ml/data/real_v2` (13 Fotos, Teile von Hand bestimmt), Ausschnitte mit `ml/train/real_v2.py`. Zu wenige für
  eine Trefferquote, sie zeigen nur grobe Fehler.
- Training: `train.py --renders ml/data/render/v3_real --real ml/data/real_v2 --run v3_real --epochs 10`.
- Auf dem Pi braucht das neue Modell `PX_PER_MM` 15,3 statt 15,0 in `recognize_local.py`; `FLAP` ist dort noch v1.
## Entscheidungen (2026-12-22)

1. Farbe wird als Hinweis genutzt: echte Farbverteilung plus etwa 20 % Zufall.
2. Die Pi-Software bleibt, wie sie ist.
3. Kein Schachbrett: Die Kamera wird aus den Fotos rückgerechnet (best guess).
4. Nur Technic-Teile bekommen Klassen. System-Teile werden nicht erkannt und gehen in die Restbox.
5. Mit Kameramodul v2 wird die Beleuchtung besser. Licht deshalb breit streuen, nicht an v1 anpassen.

### Erweiterung auf 150 Teile (2026-12-24, nachts)

- `v3_real` (101 Teile): 97,3 % auf Renderbildern, 12 von 13 echten Fotos. Fehler: 75535 als 62462 (ohne/mit Schlitz), Foto zeigt keinen Schlitz, Label ungeprüft.
- 49 neue Teile, Liste `ROBOT` in `ml/parts/build_classes.py`: klein, aus SPIKE Prime, EV3 und FLL, sonst wahrscheinlich in FLL-/WRO-Robotern.
- Dicker als die 9,5-mm-Schlitze der Scheibe: 3941 (11,2 mm) und 4716 (10,2 mm), passen nur in die tiefe Tasche. Nicht mit Teilen getestet.
- Bilder: `ml/data/render/v4_150` = `v3_real` (Hardlinks) + 49 x 200 neue. 14 Bilder aus other entfernt, weil die Teile jetzt Klassen sind oder ihnen gleichen. Lauf `v4_150`.
- Ergebnis `v4_150` (2026-12-25, 05:11): 96,8 % auf zurückgehaltenen Renderbildern (neue Teile 96,5 %, alte 96,9 %), 12 von 13 echten Fotos, keines davon zeigt ein neues Teil. Ab Score 0,6 (`MIN_SCORE`): 95 % der Renderbilder sortiert, davon 99,3 % richtig; Fotos 12 sortiert, alle richtig, der Fehler (75535) hat nur 0,33.
- Verwechslungen: 2387/2389 (Spiegelbilder, 17 von 37 falsch), 7229/32523, 43857/60483, 6541/73230, 3700/32000/32064a/3004, 32556/32556a. Außer bei 2387/2389 ist das Merkmal oft nicht zu sehen (Balken auf der Seite, Loch verdeckt).
- Nur `model_384.onnx` installieren: `model_384_int8.onnx` hat auf den Fotos 10 von 13 und viel niedrigere Scores.
- `recognize_local.py` mit ganzen Fotos auf dem PC: mit 15,0 und altem `FLAP` ebenfalls 12 von 13. Auf dem Pi noch nicht getestet.
