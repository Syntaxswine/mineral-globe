"""Verify selected Tsumeb mine-water columns, never treat them as inclusions.
python tsumeb-water.py /path/to/REV079C14.pdf [--write]
"""
import argparse
import csv
import hashlib
import io
from collections import Counter, defaultdict
from pathlib import Path

import pdfplumber

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("pdf", type=Path)
parser.add_argument("--write", action="store_true")
args = parser.parse_args()
sha = hashlib.sha256(args.pdf.read_bytes()).hexdigest()
assert sha == "f27b4f35e1d2e2e93a42a997d4885b5f9c0d901840466ab337c64eba3d50a697"
url = "https://triage19.com/products/REV/REV079C14.pdf#page=38"
doi = "https://doi.org/10.2138/rmg.2014.79.14"
with pdfplumber.open(args.pdf) as book:
    page = book.pages[37]
    assert (page.width, page.height) == (432, 648)
    words = page.extract_words(x_tolerance=1)
assert [w["text"] for w in words if 103 < w["top"] < 105][:7] == ["pH", "Eh", "Cl", "SO", "Na", "Mg", "Ca"]
assert any(w["text"] == "4" and 107 < w["top"] < 108 for w in words)
# Centre points of the printed column headers, in PDF points. Missing pH/Eh
# entries are common. Never shift cells into a gap by splitting on spaces.
centres = [39.6,64.8,90,115.2,140.4,165.6,190.8]
lines = defaultdict(list)
for w in words:
    if w["top"] > 116:
        lines[round(w["top"], 1)].append(w)
buf = io.StringIO()
writer = csv.writer(buf, lineterminator="\n")
writer.writerow("water_group group_row pdf_top_pt pH Cl_mg_L SO4_mg_L Na_mg_L Ca_mg_L source_locator doi pdf sha256".split())
groups = Counter()
group = None
for y, words in sorted(lines.items()):
    if words[0]["text"][0].isalpha():
        group = " ".join(w["text"] for w in words)
        continue
    groups[group] += 1
    fields = [""] * len(centres)
    for w in words:
        x = (w["x0"] + w["x1"]) / 2
        if x > 203:
            continue
        i = min(range(len(centres)), key=lambda j: abs(x-centres[j]))
        assert abs(x-centres[i]) < 6 and not fields[i], (y, x, w["text"])
        fields[i] = w["text"]
    ph, _, cl, so4, na, _, ca = fields
    assert all(float(v) > 0 for v in (cl, so4, na, ca))
    writer.writerow([group, groups[group], y, ph, cl, so4, na, ca,
                     "Bowell (2014) p. 626 Appendix 2 (Marchant 1980 and Ingwersen 1990)", doi, url, sha])
assert len(groups) == 8 and sum(groups.values()) == 60
dest = Path(__file__).resolve().parents[2] / "Vugg-Tsumeb-water.csv"
if args.write:
    dest.write_bytes(buf.getvalue().encode())
else:
    assert dest.read_bytes() == buf.getvalue().encode()
print(dict(groups))
