# Stückliste / Materialliste – legoSorter

Stand: 2026-12-16 · Preise sind grobe Schätzungen (Deutschland, Endkundenpreise, inkl. MwSt.).
Spanne: **günstig** = AliExpress/Sammelpacks, **schnell** = Amazon/Reichelt/Berrybase.

Annahme: Jeder der 3 Vereinzeler hat einen eigenen 28BYJ-48; dazu einer für die Schütte → **4 Stepper**.

## 1. Elektronik

| # | Teil | Menge | Zweck | günstig € | schnell € |
|---|---|---|---|---|---|
| 1 | Raspberry Pi 3B | 1 | Steuert alles: Kamera, Erkennung (Brickognize-API), Stepper, Servo, Hallsensor | 0 *(vorhanden?)* – 35 | 40 |
| 2 | microSD 32 GB (A1) | 1 | OS | 5 | 8 |
| 3 | Pi-Kamera NoIR, OV5647, CSI, mit 2 IR-LED-Platinen (Bauart Waveshare RPi Camera (F)) | 1 | Kamera + Licht | 0 *(vorhanden)* | 17 |
| 4 | M12-Weitwinkelobjektiv 2,5–2,8 mm | 1 | ~38 mm Abstand zum Klappenboden | 4 | 10 |
| 5 | CSI-Flachbandkabel 15 cm (Ersatz) | 1 | Reserve | 1 | 3 |
| 6 | *entfällt* (ESP32, der Pi steuert Stepper und Servo direkt) | – | – | – | – |
| 7 | 28BYJ-48 5 V + ULN2003-Treiber (Set) | 4 | 3× Vereinzeler, 1× Schütte | 8 *(5er-Pack)* | 15 |
| 8 | MG90S Metallgetriebe-Servo | 1 (+1 Reserve) | Klappe | 4 | 8 |
| 9 | Hallsensor A3144 (TO-92, einzeln, keine Modulplatine) + Magnet 6×2 mm | 1 | Homing Schütte | 2 | 5 |
| 10 | *entfällt* (Licht kommt von den IR-LEDs der Kamera, Pos. 3) | – | – | – | – |
| 11 | Netzteil 5 V / 4 A (Hohlstecker) | 1 | Pi + Stepper + Servo | 8 | 15 |
| 12 | Hohlstecker-Buchse, Verteiler/Lochraster, Elko 1000 µF | 1 | 5-V-Verteilung, Servo-Puffer | 3 | 6 |
| 13 | Dupont-/JST-Kabel, Stiftleisten, Litze, Schrumpfschlauch | – | Verkabelung (GPIO: gerade Stecker passen) | 5 | 10 |
| 13a | Micro-USB-Stecker mit offenen Kabelenden | 1 | Strom für den Pi vom 5-V-Verteiler | 1 | 3 |
| 13b | Widerstand 10 kΩ | 1 | Pull-up Hallsensor nach 3,3 V | 0 | 1 |
| | **Summe Elektronik** | | | **≈ 41–76** | **≈ 141** |

## 2. 3D-Druck (Bambu A1 mini, PLA/PETG)

| # | Teil | Menge | Filament ca. | € (≈ 20 €/kg) |
|---|---|---|---|---|
| 14 | Vereinzeler (Gehäuse + Kegel) | 3 | 3 × 150 g | 9 |
| 15 | Kameramodul (Gehäuse, Deckel, Klappenhalter, Klappe) | 1 | 200 g | 4 |
| 16 | Sortiermodul (Gehäuse, Schütte, Nabe, Motorplatte) | 1 | 355 g | 7 |
| 17 | Sortierbox (45°-Segment) 7×, Restbox 1× | 8 | 7 × 48 g + 78 g | 9 |
| | Fehldrucke / Prototypen (+40 %) | | ~550 g | 11 |
| | **Summe Druck** | | **≈ 2,0 kg → 2 Rollen** | **≈ 40** |

## 3. Mechanik / Kleinteile

| # | Teil | Menge | Zweck | € |
|---|---|---|---|---|
| 18 | M2,5-Schrauben (Pi-Dome) + **M3-Senkkopf-Sortiment** (ISO 10642, 4–25 mm, Muttern, Scheiben; vorhanden) | 1 | Alle Fügungen verschraubt, s. u. | 3 |
| 21 | Optional: Siebdruckplatte/MDF-Scheibe Ø360 als Fuß (Restbox steht ca. 55 mm über) | 1 | Standfläche Sortiermodul (Löcher Ø4,4 im Boden) | 10 |
| 22 | Optional: Filz/Moosgummi | 1 | Dämpft springende Teile | 3 |
| 23 | Optional: Karton 1,5 mm, 35 × 35 cm | 4 Blatt | 14 halbe Boxen, lasergeschnitten (`cad/sorter/paper_boxes`) | 5 |
| | **Summe Mechanik** | | | **≈ 5–20** |

## Gesamt

| Bereich | günstig | schnell |
|---|---|---|
| Elektronik | 41 *(Pi vorhanden)* – 76 | 141 |
| 3D-Druck | 40 | 40 |
| Mechanik | 5 | 20 |
| **Summe** | **≈ 86–121 €** | **≈ 201 €** |

## Hinweise

- **Strombudget 5 V:** Pi 3B ~0,8 A, 4 Stepper ~0,25 A je (2 gleichzeitig realistisch), Servo-Spitzen ~0,7 A, IR-LEDs laufen über den Pi (Strom noch messen) → 4 A reicht mit Reserve. Pi über GPIO-5 V nur mit dicker Zuleitung, sonst Unterspannungswarnung.
- **NoIR-Kamera mit IR-LEDs:** Lichtsensoren (LDR) abkleben, damit die LEDs dauerhaft leuchten. Sortieren nur nach Form, Farben sind unter IR nicht erkennbar.
- **Kamera:** wird in den Klappenhalter geklipst, keine Schrauben.
- **ULN2003-Platinen:** 16× M2×6 (je 4), dazu 6× M3×8 Senkkopf für die 3 Treiberhalter am Vereinzeler.
- **Brickognize-API** ist kostenlos; laufende Kosten nur Strom.
- **Verschraubung statt Kleben (M3-Senkkopf):**
  - Kameramodul, Klappenhalter ↔ Deckel: 2× M3×8 (innen) und 2× M3×10 (außen, durch die Blende `Gap_Cover`) Senkkopf von oben durch den Deckel, schneidet in Kernloch Ø2,5 der Halter-Deckplatte (keine Muttern).
  - Vereinzeler, Trichter ↔ Gehäuse: 2× M3×10 Senkkopf (ISO 10642) radial von innen durch die Senkung im Gehäuse und die Trichterlasche, je 1 Mutter M3 außen (×3 Vereinzeler = 6 Schrauben + 6 Muttern).
  - Vereinzeler, Abweiser ↔ Gehäuse: 2× M3×8 von außen gesenkt, schneidet in Kernloch Ø2,5 im Abweiser (×3).
  - Sortiermodul: 6× M3×10 (3 Motorplatte ↔ Turm, 3 Schütte ↔ Nabe), 2× M3×8 + 2 Muttern (Motor ↔ Platte).
