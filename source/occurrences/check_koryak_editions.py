"""Compare editions outside the 27-order map sample. Run from source/occurrences.

--sources checks saved originals in atlas36/koryak41. No network access.
--write regenerates only the explanatory SVG. Never change a source outline.
"""
from itertools import permutations
import math
import sys

import pyproj
from shapely.geometry import Polygon

import koryak as k

# Archive name, SHA-256 and download location. PDF pages were read manually.
ORIGINALS = {
    "94.xlsx": ("5c008714996b90aaf72c92f1206a7b2c6caf2478ceb86b00587ab22aa83b982e",
                   "https://rosnedra.gov.ru/upload/iblock/705/dpy59ohgo2luwnzj233npg15tz99yahf.xlsx"),
    "94.pdf": ("77e4231f1094d528b59cc63bb0a3abe4e84cacbd18b959d2018a03b542eb19ff",
                   "https://rosnedra.gov.ru/upload/iblock/348/r0xh5nvcd2w14mwp2im393y6u799dlts.pdf"),
    "371.xlsx": ("20e7bfbfdc14044eca12ffb549d46f8a490d484419860b057d021d4d352f04ed",
                   "https://rosnedra.gov.ru/upload/iblock/d95/6cbk64g2270szl8c4or410qzdmcplqoc.xlsx"),
    "371.pdf": ("fb9125572b6f302a42ab6da068234e7b67d83893cdbf9cad9ca4ac7394149969",
                   "https://rosnedra.gov.ru/upload/iblock/f63/nyg134y80nj7567mnd52bzq9d1tulqfb.pdf"),
    "326.xlsx": ("90b1ea1cf1fda287dc0868c265785282e286757e0d8c8a98468c04dd2984992f",
                   "https://rosnedra.gov.ru/upload/iblock/9ab/5xtr2ns56gt38eha13hcip15gsqpmxf3.xlsx"),
    "418.xlsx": ("ecc6aa9a93c82842ebff39fd132c2044fb74322b3346ce9c508ebcc464ea6233",
                   "https://rosnedra.gov.ru/upload/iblock/b46/u19nwcwz3kfq1ybr8rv1vvr6vp8uwzzu.xlsx"),
    "454.xlsx": ("a2e9f58790b35585c2afc5e7e9dba31a67936ac4575bbd8a76b5ae4a2dc41459",
                   "https://rosnedra.gov.ru/upload/iblock/fb3/rlxbfzozvit4ribqug1bxmns5w5coxox.xlsx"),
    "466.xlsx": ("c760976e4d3f24ca7f7a7420cffb71046f14749e97cad339a5657e8dd09d80ba",
                   "https://rosnedra.gov.ru/upload/iblock/45e/0l7fjobhjkavm02vy1lzvl11vv7sk948.xlsx"),
    "326.pdf": ("9819ab8cf5586e628220f15e0a6a186296b7f5857a4ac8b38afde55b75e4c8bd",
                   "https://rosnedra.gov.ru/upload/iblock/2bd/l23of4g2dvvi7gfll2rjdbmbvvpm7xfq.pdf"),
    "418.pdf": ("b1e39f565a98edeabda40bf7ea4b2d6ae80e401b933eb717e5c4bf0af12e1ade",
                   "https://rosnedra.gov.ru/upload/iblock/68a/v0f6qtgsm6f8fs0wch9zbxn980f1be8n.pdf"),
    "454.pdf": ("1ba4495f691f1156b202eda827f24d5b6839ac96dd4c4a669e13adf2d4e7138c",
                   "https://rosnedra.gov.ru/upload/iblock/616/1rcl3e52tc7lelod1p5dwf2ve6tvu6z4.pdf"),
    "466.pdf": ("ef339f3a4eb468555257c5ca6381793d481b273d56584d26c0a77aafe86dd325",
                   "https://rosnedra.gov.ru/upload/iblock/59a/8pkxd2n3qdfxojuwjb0209an1efbt3b6.pdf"),
    "tara6.html": ("f17c5a08f66a5babee7b12ad5b2be82bcc9b53f7f55c3bd978f8cbaf63c1746a",
                   "https://reports.geologyscience.ru/reports_full_list.php?npage=12947"),
    "tara7.html": ("fa486cecc6cdf4dd573c1083ef0098dcf8b43b95069731f0ced923f341d8aa2b",
                   "https://reports.geologyscience.ru/reports_full_list.php?npage=19220"),
    "tara8.html": ("0ca1ab6283b935bf0c573956e5f158be4910ebb5b7f6331dba18d3383b52a1d6",
                   "https://reports.geologyscience.ru/reports_full_list.php?npage=23533"),
}

# key, first row, vertex count, source place name, reported km² in column D
EDITIONS = {
    "94": [("RN-326-49", 123, 5, "Воздвиженская", 4.23)],
    "371": [("RN-326-49", 12, 5, "Воздвиженская", 4.23)],
    "326": [("RN-326-42", 42, 6, "Белухинское", 4.99),
            ("RN-326-49", 49, 5, "Воздвиженская", 4.23),
            ("RN-326-56", 56, 16, "Тырганская", 87.34)],
    "418": [("RN-418-48", 48, 6, "Тарское", 8.49)],
    "454": [("RN-418-48", 105, 6, "Тарское", 8.49),
            ("RN-326-42", 153, 6, "Белухинское", 4.99)],
    "466": [("RN-326-56", 12, 16, "Тырганская", 87.65)],
}


def corners():
    vertices = k.read("vertices")
    entries = {e["key"]: e for e in k.read("entries")}
    positions = {}
    for order in ("326", "418"):
        for key, row, count, name, km2 in EDITIONS[order]:
            group = [r for r in vertices if r["key"] == key]
            assert [int(r["row"]) for r in group] == list(range(row, row + count))
            assert float(entries[key]["km2"]) == km2 and name in entries[key]["name"]
            positions[key] = [k.dms([None] * 5 + [r[c] for c in "FGHIJK"]) for r in group]
    return positions


def verify_originals(positions):
    import openpyxl
    for fname, (digest, url) in ORIGINALS.items():
        assert k.sha(k.raw(fname)) == digest, (fname, url)
    for order, groups in EDITIONS.items():
        book = openpyxl.load_workbook(k.cache / (order + ".xlsx"), read_only=True, data_only=True)
        try:
            for key, start, count, name, km2 in groups:
                rows = list(book["Лист1"].iter_rows(min_row=start, max_row=start + count - 1,
                                                   max_col=11, values_only=True))
                assert name in rows[0][2] and rows[0][3] == km2, (order, start)
                assert [int(r[4]) for r in rows] == list(range(1, count + 1))
                assert [k.dms(r) for r in rows] == positions[key], (order, start)
        finally:
            book.close()
    checks = [group for groups in EDITIONS.values() for group in groups]
    print(f"{len(ORIGINALS)} fingerprints, {len(checks)} workbook ranges "
          f"and {sum(row[2] for row in checks)} ordered vertices checked")


def compare(positions):
    gold = positions["RN-326-56"]
    sand = positions["RN-418-48"]
    assert gold[:6] == sand
    assert Polygon(gold).touches(Polygon(sand))
    geod = pyproj.CRS.from_epsg(7683).get_geod()

    def area(points):
        poly = Polygon(points)
        assert poly.is_valid
        return abs(geod.geometry_area_perimeter(poly)[0]) / 1e6

    # Enumerate simple rings from the five printed vertices, once per
    # cycle, ignoring cyclic shifts, reverse traversals and self-crossings.
    prospect = positions["RN-326-49"]
    values = {}
    for count in (3, 4, 5):
        for order in permutations(range(len(prospect)), count):
            if min(order) != order[0] or order[1] > order[-1]:
                continue
            points = [prospect[i] for i in order]
            if Polygon(points).is_valid:
                values[order] = area(points)
    assert len(values) == 16 and round(area(prospect), 5) == 5.40740
    assert all(round(a, 2) != 4.23 for a in values.values())
    nearest = min(values, key=lambda key: abs(values[key] - 4.23))
    assert nearest == (0, 1, 3, 4) and round(values[nearest], 5) == 4.43827
    print(f"Vozdvizhenskaya: {len(values)} simple rings, nearest {values[nearest]:.5f} km²")
    full, notch = area(gold), area(sand)
    assert round(full, 5) == 87.33738 and round(notch, 5) == 0.31514
    print(f"Printed gold ring {full:.5f}, six-corner ring {notch:.5f} km²")
    for left, right in [(1, 6), (1, 5), (2, 6)]:
        test = area(gold[:left] + gold[right - 1:])
        assert round(test, 2) == 87.65
        if (left, right) == (1, 6):
            assert abs(test - full - notch) < 1e-7
        print(f"Diagnostic only, connect {left} to {right} directly: {test:.5f} km²")
    return gold


def illustration(gold):
    # North up. Use the same standard parallel for both diagrams.
    def project(cx, cy, lon, lat, scale):
        return [(cx + (x - lon) * scale * math.cos(math.radians(54.4)),
                 cy - (y - lat) * scale) for x, y in gold]

    whole = project(244, 244, 85.792, 54.336, 2090)
    detail = project(734, 248, 85.766, 54.397, 28500)
    mint, amber, paper, muted = "#78ead0", "#ffbd65", "#edf7fc", "#a7c0d1"
    lines = ['<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="500" '
             'viewBox="0 0 1000 500" role="img" aria-labelledby="title desc">',
             '<title id="title">The repeated corners of Tyrganskaya and Tarskoe</title>',
             '<desc id="desc">The first six corners of the 16-point gold boundary enclose '
             'a small notch outside the gold polygon. A dashed chord from 1 to 6 closes '
             'that notch. The area then rounds to the amended 87.65 square kilometres. '
             'Neither edition authorizes the shortcut.</desc>',
             '<rect width="1000" height="500" fill="#091a29"/>',
             '<path d="M26 68H974 M26 419H974 M487 82V406" stroke="#30485a"/>',
             '<g font-family="Arial, sans-serif">']

    def label(x, y, txt, size, color, weight=400):
        lines.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" '
                     f'fill="{color}" font-weight="{weight}">{txt}</text>')

    def points(seq):
        return " ".join(f"{x:.2f},{y:.2f}" for x, y in seq)

    label(28, 44, "Tyrganskaya   /   printed boundary", 23, paper, 700)
    label(515, 44, "Northern notch   /   enlarged", 23, paper, 700)
    for i, plot in enumerate((whole, detail)):
        lines.append('<g>')
        if i:
            # Intersect the three incoming segments with the inset sides.
            def at_x(a, b, x):
                ax, ay = plot[a]
                bx, by = plot[b]
                return (x, ay + (by - ay) * (x - ax) / (bx - ax))

            shared = [at_x(0, 1, 511)] + plot[1:6]
            outline = shared + [at_x(5, 6, 973)]
            fill = outline + [(973, 405), (511, 405)]
            chord = at_x(0, 5, 511)
        else:
            shared, chord = plot[:6], plot[0]
            outline = fill = plot + plot[:1]
        lines.append(f'<polygon points="{points(fill)}" fill="#123e44"/>')
        lines.append(f'<polyline points="{points(outline)}" fill="none" stroke="{mint}" stroke-width="2.5"/>')
        lines.append(f'<polygon points="{points(shared + [chord])}" fill="#654623"/>')
        lines.append(f'<polyline points="{points(shared)}" fill="none" stroke="{amber}" stroke-width="3"/>')
        x, y = chord
        dx, dy = plot[5][0] - x, plot[5][1] - y
        count = round(math.hypot(dx, dy) / 10)
        dashes = " ".join(f"M{x + j*dx/count:.2f},{y + j*dy/count:.2f} "
                          f"l{dx/(2*count):.2f},{dy/(2*count):.2f}" for j in range(count))
        lines.append(f'<path d="{dashes}" stroke="{paper}" stroke-width="2"/>')
        for j, (x, y) in enumerate(plot):
            if i and not 1 <= j <= 5:
                continue
            color = amber if j < 6 else mint
            radius = 5 if i else 3
            lines.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{radius}" fill="{color}"/>')
        lines.append('</g>')
    x, y = whole[0]
    label(x - 21, y + 7, "1", 17, amber, 700)
    x, y = whole[5]
    lines.append(f'<rect x="{x-19:.2f}" y="{y-9:.2f}" width="39" height="39" stroke="{muted}" fill="none"/>')
    label(x + 29, y + 3, "2–6", 17, amber, 700)
    label(192, 254, "87.33738", 20, paper, 700)
    label(207, 277, "km²", 16, muted)
    for j, (dx, dy) in enumerate([(-23, 7), (-6, 24), (12, 5), (13, 3), (10, 1)], 1):
        x, y = detail[j]
        label(x + dx, y + dy, str(j + 1), 17, paper, 700)
    label(531, 282, "To 1", 15, muted)
    label(926, 257, "To 7", 15, muted)
    label(28, 449, "16 corners in both editions", 18, mint, 700)
    label(28, 476, "Declared area changed from 87.34 to 87.65 km².", 16, muted)
    label(515, 449, "Corners 1–6 close a 0.31514 km² ring", 18, amber, 700)
    label(515, 476, "The dashed line tests a shortcut in the gold outline.", 16, muted)
    lines.append('</g></svg>')
    return ("\n".join(lines) + "\n").encode("utf-8")


if __name__ == "__main__":
    data = corners()
    if "--sources" in sys.argv:
        verify_originals(data)
    k.emit("-boundary.svg", illustration(compare(data)))
