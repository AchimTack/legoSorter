# Stückliste / Materialliste – legoSorter

Stand: 2026-12-15 · Preise sind grobe Schätzungen (Deutschland, Endkundenpreise, inkl. MwSt.).
Spanne: **günstig** = AliExpress/Sammelpacks, **schnell** = Amazon/Reichelt/Berrybase.

Annahme: Jeder der 3 Vereinzeler hat einen eigenen 28BYJ-48; dazu einer für die Schütte → **4 Stepper**.

## 1. Elektronik

| # | Teil | Menge | Zweck | günstig € | schnell € |
|---|---|---|---|---|---|
| 1 | Raspberry Pi 3B | 1 | Bilderkennung (Brickognize-API) | 0 *(vorhanden?)* – 35 | 40 |
| 2 | microSD 32 GB (A1) | 1 | OS | 5 | 8 |
| 3 | Pi-Kamera NoIR, OV5647, CSI, M12-Halter | 1 | Kamera | 8 | 18 |
| 4 | M12-Weitwinkelobjektiv 2,5–2,8 mm | 1 | ~42 mm Arbeitsabstand | 4 | 10 |
| 5 | CSI-Flachbandkabel 15 cm (Ersatz) | 1 | Reserve | 1 | 3 |
| 6 | ESP32 DevKit (z. B. WROOM-32) | 1 | Stepper + Servo, UART zum Pi | 4 | 9 |
| 7 | 28BYJ-48 5 V + ULN2003-Treiber (Set) | 4 | 3× Vereinzeler, 1× Schütte | 8 *(5er-Pack)* | 15 |
| 8 | MG90S Metallgetriebe-Servo | 1 (+1 Reserve) | Klappe | 4 | 8 |
| 9 | Hallsensor A3144 (TO-92, einzeln, keine Modulplatine) + Magnet 6×2 mm | 1 | Homing Schütte | 2 | 5 |
| 10 | Weiße LED-Beleuchtung (LED-Ring o. Streifen 5 V) | 1 | Licht im Kameramodul | 3 | 8 |
| 11 | Netzteil 5 V / 4 A (Hohlstecker) | 1 | Pi + Stepper + Servo | 8 | 15 |
| 12 | Hohlstecker-Buchse, Verteiler/Lochraster, Elko 1000 µF | 1 | 5-V-Verteilung, Servo-Puffer | 3 | 6 |
| 13 | Dupont-/JST-Kabel, **gewinkelte** Stiftleisten, Litze, Schrumpfschlauch | – | Verkabelung (GPIO nur gewinkelt!) | 5 | 10 |
| | **Summe Elektronik** | | | **≈ 55–90** | **≈ 155** |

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
| | **Summe Mechanik** | | | **≈ 5–20** |

## Gesamt

| Bereich | günstig | schnell |
|---|---|---|
| Elektronik | 55 *(Pi vorhanden)* – 90 | 155 |
| 3D-Druck | 40 | 40 |
| Mechanik | 5 | 20 |
| **Summe** | **≈ 100–135 €** | **≈ 215 €** |

## Hinweise

- **Strombudget 5 V:** Pi 3B ~0,8 A, 4 Stepper ~0,25 A je (2 gleichzeitig realistisch), Servo-Spitzen ~0,7 A, LEDs ~0,2 A → 4 A reicht mit Reserve. Pi über GPIO-5 V nur mit dicker Zuleitung, sonst Unterspannungswarnung.
- **NoIR-Kamera:** IR-LED-Platinen weglassen bzw. LDRs abkleben; weißes Licht bestimmt die Farbe – ggf. Weißabgleich fix setzen.
- **Brickognize-API** ist kostenlos; laufende Kosten nur Strom.
- **Verschraubung statt Kleben (M3-Senkkopf):**
  - Kameramodul, Klappenhalter ↔ Deckel: 4× M3×8 Senkkopf von oben durch den Deckel, schneidet in Kernloch Ø2,5 der Halter-Deckplatte (keine Muttern).
  - Vereinzeler, Trichter ↔ Gehäuse: 2× M3×10 Senkkopf (ISO 10642) radial von innen durch die Senkung im Gehäuse und die Trichterlasche, je 1 Mutter M3 außen (×3 Vereinzeler = 6 Schrauben + 6 Muttern).
  - Vereinzeler, Abweiser ↔ Gehäuse: 2× M3×8 von außen gesenkt, schneidet in Kernloch Ø2,5 im Abweiser (×3).
  - Sortiermodul: 6× M3×10 (3 Motorplatte ↔ Turm, 3 Schütte ↔ Nabe), 2× M3×8 + 2 Muttern (Motor ↔ Platte).
