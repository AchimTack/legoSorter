# Erzeugt die Laser-Vorlage fuer die halben Boxen aus Karton, 1,5 mm (2 je Fenster, dazu die schmale Schuette).
# Die Box ist ein einfaches Tortenstueck und spiegelsymmetrisch: alle 14 sind gleich.
#   python paper_boxes_build.py                    -> box.*: eine Box auf A4 quer
#   python paper_boxes_build.py --sheet 350x350    -> sheet_350x350.*: so viele Boxen wie moeglich auf einem Blatt
#   python paper_boxes_build.py --thickness 1.0    -> anderer Karton; --perforate: Faltlinien perforiert statt angeritzt
# Je .lbrn2 (LightBurn), .pdf, .svg und .dxf. Ebenen: FOLD (blau) schwacher Vor-Cut fuer die Knicke, CUT (rot) schneiden. Alles in mm, 1:1.
import argparse
from math import *
from pathlib import Path

HERE = Path(__file__).resolve().parent
W = radians(11.25)      # halber Winkel einer halben Box
AIR = .7                # Luft je Seite bis zur Grenze zum Nachbarn
FRONT = 96.             # hier beginnen die Seitenwaende, knapp vor den Saeulen (bis 95,2). Vorn ist die Box offen, das Gehaeuse ist die Wand
TONGUE, TONGUE_W = 88.4, 10.3   # Bodenzunge bis ans Gehaeuse (r 87,6), halbe Breite: passt zwischen Schwalbenschwanz und Saeule
OUT = 200.              # Aussenkante
H = 45.                 # Hoehe wie die gedruckte Box
TAB = 12.               # Klebelaschen
ON, OFF = 5., 1.5       # Perforation: mm geschnitten, mm stehen gelassen
# LightBurn: Nummer der Ebene (Farbe), Leistung in %, Tempo in mm/s. Nur Startwerte fuer ca. 20 W Diode und 1,5 mm Karton, am Reststueck testen!
LASER = {"FOLD": (1, 25, 50), "CUT": (2, 85, 10)}


def add(p, d, s): return (p[0] + d[0] * s, p[1] + d[1] * s)
def unit(a, b):
    n = hypot(b[0] - a[0], b[1] - a[1]); return ((b[0] - a[0]) / n, (b[1] - a[1]) / n)


def outline(t):
    """Boden in der Achse der Box, x nach aussen: vorn links, aussen links, aussen rechts, vorn rechts.
    Beim Falten oeffnet sich die Aussenseite, die Waende stehen deshalb um die Dicke t ausserhalb der Faltlinie."""
    y = lambda x: x * tan(W) - (t + AIR) / cos(W)
    return [(FRONT, -y(FRONT)), (OUT, -y(OUT)), (OUT, y(OUT)), (FRONT, y(FRONT))]


def net(t):
    """Abwicklung: Flaechen (geschlossen) und Faltlinien."""
    A, B, C, D = outline(t)
    faces = {"floor": [A, B, C, D, (FRONT, TONGUE_W), (TONGUE, TONGUE_W), (TONGUE, -TONGUE_W), (FRONT, -TONGUE_W)]}
    folds = [(A, B), (C, D)]

    def panel(p, q):
        """Koordinaten einer Seitenwand: s entlang p -> q, h nach oben (in der Abwicklung nach aussen)."""
        d = unit(p, q); n = (d[1], -d[0]); return lambda s, h: add(add(p, d, s), n, h)

    length = lambda p, q: hypot(q[0] - p[0], q[1] - p[1])
    for name, p, q in (("left", A, B), ("right", C, D)):
        at, n = panel(p, q), length(p, q); faces[name] = [at(0, 0), at(n, 0), at(n, H), at(0, H)]
    # Aussenwand: um die Dicke schmaler, damit die Laschen innen an den Seitenwaenden Platz haben
    at, n, e = panel(B, C), length(B, C), t + .3
    faces["outer"] = [at(e, 0), at(n - e, 0), at(n - e, H), at(e, H)]; folds.append((at(e, 0), at(n - e, 0)))
    for i, (s, sign) in enumerate(((e, -1), (n - e, 1))):
        a, b = t + .5, H; faces[f"tab_{i}"] = [at(s, a), at(s + sign * TAB, a + TAB), at(s + sign * TAB, b - TAB / 2), at(s, b)]; folds.append((at(s, a), at(s, b)))
    return faces, folds


def cuts(faces, folds):
    """Alle Kanten, die keine Faltlinie sind, zu Linienzuegen verbunden."""
    key = lambda p: (round(p[0], 3), round(p[1], 3))
    def on(p, f):
        d = unit(*f); v = (p[0] - f[0][0], p[1] - f[0][1]); s = v[0] * d[0] + v[1] * d[1]
        return abs(v[0] * d[1] - v[1] * d[0]) < 1e-6 and -1e-6 < s < hypot(f[1][0] - f[0][0], f[1][1] - f[0][1]) + 1e-6
    edges = []
    for pts in faces.values():
        for a, b in zip(pts, pts[1:] + pts[:1]):
            inside = sorted((f for f in folds if all(abs((q[0] - a[0]) * unit(a, b)[1] - (q[1] - a[1]) * unit(a, b)[0]) < 1e-6 for q in f)
                             and any(on(q, (a, b)) for q in f)))
            if not inside: edges.append((a, b)); continue
            d = unit(a, b); n = hypot(b[0] - a[0], b[1] - a[1]); pos = lambda q: (q[0] - a[0]) * d[0] + (q[1] - a[1]) * d[1]
            s = 0.0         # was neben der Faltlinie von der Kante uebrig bleibt, wird geschnitten
            for lo, hi in sorted(sorted(map(pos, f)) for f in inside):
                if lo - s > 1e-6: edges.append((add(a, d, s), add(a, d, lo)))
                s = max(s, hi)
            if n - s > 1e-6: edges.append((add(a, d, s), b))
    paths = []
    while edges:
        path = list(edges.pop())
        grown = True
        while grown:
            grown = False
            for i, (a, b) in enumerate(edges):
                for x, y in ((a, b), (b, a)):
                    if key(x) == key(path[-1]): path.append(y); grown = True
                    elif key(x) == key(path[0]): path.insert(0, y); grown = True
                    if grown: break
                if grown: edges.pop(i); break
        paths.append(path)
    return paths


def dashes(f, on=ON, off=OFF):
    """Perforation: on mm geschnitten, off mm stehen gelassen, an beiden Enden bleibt Papier stehen."""
    n = hypot(f[1][0] - f[0][0], f[1][1] - f[0][1]); k = max(1, floor((n - off) / (on + off))); rest = (n - k * (on + off) + off) / 2
    d = unit(*f); return [[add(f[0], d, rest + i * (on + off)), add(f[0], d, rest + i * (on + off) + on)] for i in range(k)]


def box(t, score):
    faces, folds = net(t)
    return {"CUT": cuts(faces, folds), "FOLD": [list(f) for f in folds] if score else [d for f in folds for d in dashes(f)]}


def moved(layers, dx, dy, turn=False):
    m = (lambda p: (-p[1] + dx, p[0] + dy)) if turn else (lambda p: (p[0] + dx, p[1] + dy))
    return {k: [[m(p) for p in line] for line in v] for k, v in layers.items()}


def bounds(layers):
    pts = [p for v in layers.values() for line in v for p in line]
    return min(p[0] for p in pts), min(p[1] for p in pts), max(p[0] for p in pts), max(p[1] for p in pts)


COLOURS = {"CUT": ("#ff0000", 1), "FOLD": ("#0000ff", 5)}


def write(name, layers, w, h, folder):
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w:g}mm" height="{h:g}mm" viewBox="0 0 {w:g} {h:g}">']
    dxf = ["0", "SECTION", "2", "HEADER", "9", "$ACADVER", "1", "AC1009", "9", "$INSUNITS", "70", "4", "0", "ENDSEC",
           "0", "SECTION", "2", "TABLES", "0", "TABLE", "2", "LAYER", "70", str(len(COLOURS))]
    for k, (_, n) in COLOURS.items(): dxf += ["0", "LAYER", "2", k, "70", "0", "62", str(n), "6", "CONTINUOUS"]
    dxf += ["0", "ENDTAB", "0", "ENDSEC", "0", "SECTION", "2", "ENTITIES"]
    for k in ("FOLD", "CUT"):        # Reihenfolge der Bearbeitung: zuletzt ausschneiden
        svg.append(f'<g id="{k}" fill="none" stroke="{COLOURS[k][0]}" stroke-width="0.1">')
        for line in layers[k]:
            closed = hypot(line[0][0] - line[-1][0], line[0][1] - line[-1][1]) < 1e-3
            pts = line[:-1] if closed else line
            svg.append('<path d="M' + " L".join(f"{x:.3f},{h - y:.3f}" for x, y in pts) + ("Z" if closed else "") + '"/>')
            dxf += ["0", "POLYLINE", "8", k, "66", "1", "70", "1" if closed else "0"]
            for x, y in pts: dxf += ["0", "VERTEX", "8", k, "10", f"{x:.4f}", "20", f"{y:.4f}"]
            dxf += ["0", "SEQEND", "8", k]
        svg.append("</g>")
    (folder / f"{name}.svg").write_text("\n".join(svg + ["</svg>"]) + "\n", encoding="utf-8")
    (folder / f"{name}.dxf").write_text("\n".join(dxf + ["0", "ENDSEC", "0", "EOF"]) + "\n", encoding="ascii")


def write_pdf(name, layers, w, h, folder):
    """Ein Blatt als PDF mit Haarlinien in den Farben der Ebenen, 1:1."""
    k = 72 / 25.4; ops = ["1 J 1 j", f"{.025 * k:.4f} w"]
    for layer in ("FOLD", "CUT"):
        c = COLOURS[layer][0]; ops.append(" ".join(f"{int(c[i:i + 2], 16) / 255:g}" for i in (1, 3, 5)) + " RG")
        for line in layers[layer]:
            closed = hypot(line[0][0] - line[-1][0], line[0][1] - line[-1][1]) < 1e-3
            pts = [f"{x * k:.4f} {y * k:.4f}" for x, y in (line[:-1] if closed else line)]
            ops.append(f"{pts[0]} m " + " ".join(p + " l" for p in pts[1:]) + (" s" if closed else " S"))
    ops = "\n".join(ops)
    objects = ["<< /Type /Catalog /Pages 2 0 R /ViewerPreferences << /PrintScaling /None >> >>", "<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
               f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {w * k:.4f} {h * k:.4f}] /Resources << >> /Contents 4 0 R >>",
               f"<< /Length {len(ops)} >>\nstream\n{ops}\nendstream"]
    out, at = "%PDF-1.6\n", []
    for i, o in enumerate(objects, 1): at.append(len(out)); out += f"{i} 0 obj\n{o}\nendobj\n"
    out += f"xref\n0 {len(at) + 1}\n0000000000 65535 f \n" + "".join(f"{p:010} 00000 n \n" for p in at) \
        + f"trailer\n<< /Size {len(at) + 1} /Root 1 0 R >>\nstartxref\n{len(out)}\n%%EOF\n"
    (folder / f"{name}.pdf").write_bytes(out.encode("ascii"))


def write_lbrn(name, layers, folder):
    """LightBurn-Projekt. FOLD laeuft vor CUT, damit der Karton beim Anritzen noch festliegt."""
    out = ['<?xml version="1.0" encoding="UTF-8"?>', '<LightBurnProject AppVersion="1.0.06" FormatVersion="1" MaterialHeight="0" MirrorX="False" MirrorY="False">']
    for order, (k, (i, power, speed)) in enumerate(LASER.items()):
        values = dict(index=i, name=k, maxPower=power, maxPower2=power, speed=speed, priority=order)
        out.append('<CutSetting type="Cut">' + "".join(f'<{a} Value="{b}"/>' for a, b in values.items()) + "</CutSetting>")
    for k in LASER:
        for line in layers[k]:
            closed = hypot(line[0][0] - line[-1][0], line[0][1] - line[-1][1]) < 1e-3; pts = line[:-1] if closed else line; n = len(pts)
            out.append(f'<Shape Type="Path" CutIndex="{LASER[k][0]}"><XForm>1 0 0 1 0 0</XForm><VertList>' + "".join(f"V{x:.3f} {y:.3f}c0x1c1x1" for x, y in pts)
                       + "</VertList><PrimList>" + "".join(f"L{a} {(a + 1) % n}" for a in range(n if closed else n - 1)) + "</PrimList></Shape>")
    (folder / f"{name}.lbrn2").write_text("\n".join(out + ["</LightBurnProject>"]) + "\n", encoding="utf-8")


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--thickness", type=float, default=1.5, help="Kartondicke in mm")
    a.add_argument("--sheet", help="Blatt in mm, zum Beispiel 700x500. Ohne: eine Box auf A4")
    a.add_argument("--perforate", action="store_true", help="Faltlinien perforiert statt durchgezogen (Vor-Cut)")
    a.add_argument("--out", type=Path, default=HERE)
    a = a.parse_args(); a.out.mkdir(exist_ok=True)
    one = box(a.thickness, not a.perforate)
    x0, y0, x1, y1 = bounds(one); bw, bh = x1 - x0 + 4, y1 - y0 + 4            # 4 mm Abstand
    w, h = map(float, a.sheet.split("x")) if a.sheet else (297., 210.)
    fit = lambda p, q: (int((w - 6) // p), int((h - 6) // q))                  # 5 mm Rand
    turn = prod(fit(bh, bw)) > prod(fit(bw, bh)); cw, ch = (bh, bw) if turn else (bw, bh); nx, ny = fit(cw, ch)
    if not nx * ny: raise SystemExit(f"Eine Box braucht {bw + 6:.0f} x {bh + 6:.0f} mm")
    n = min(14, nx * ny) if a.sheet else 1; all_ = {k: [] for k in COLOURS}
    cols, rows = min(n, nx), ceil(n / nx)
    t = moved(one, 0, 0, turn); b = bounds(t)
    for j in range(n):
        px, py = (w - cols * cw + 4) / 2 + j % nx * cw, (h - rows * ch + 4) / 2 + j // nx * ch
        for k, v in moved(t, px - b[0], py - b[1]).items(): all_[k] += v
    name = f"sheet_{w:g}x{h:g}" if a.sheet else "box"
    write(name, all_, w, h, a.out); write_pdf(name, all_, w, h, a.out); write_lbrn(name, all_, a.out)
    print(f"Box {bw - 4:.0f} x {bh - 4:.0f} mm, {n} je Blatt {w:g} x {h:g}, {ceil(14 / n)}x schneiden")


if __name__ == "__main__":
    main()
