"""Replay the Brunei research note, separately from the mapped mine inventory."""
import csv
from collections import Counter
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
import re

import pypdfium2 as pdf

ROOT = Path(__file__).resolve().parents[2]
BASE = Path(__file__).resolve().parent / "gaps-bn"


def rows(name):
    with (ROOT / name).open(encoding="utf-8-sig", newline="") as src:
        return list(csv.DictReader(src))


def page(name, p):
    with pdf.PdfDocument(str(BASE / name)) as doc:
        return doc[p-1].get_textpage().get_text_bounded()


def verify():
    inputs = rows("Vugg-Brunei-inputs.csv")
    assert {r["file"] for r in inputs} == {
        "1945.pdf", "ms.pdf", "heritage.html", "jogmec.pdf", "brooketon.pdf"}
    for row in inputs:
        content = (BASE / row["file"]).read_bytes()
        assert len(content) == int(row["bytes"]) and sha256(content).hexdigest() == row["sha256"], row
    # The position of the place name, piers and map symbols still requires a visual review.
    schedule = " ".join(page("ms.pdf", 3).split())
    listing = " ".join(re.sub("<[^>]*>", " ", (BASE / "heritage.html").read_text("utf8")).split())
    for text in (schedule, listing):
        assert "Lombong Arang Batu" in text and "62.205 ekar" in text
        assert "2.4km dari barat Pelabuhan Muara" in text.replace("2.4 km", "2.4km")
    assert "12 Tapak Lombong Arang Batu" in listing and "Daerah Brunei Muara 1888" in listing
    traffic = page("brooketon.pdf", 16)
    a, b = (int(s.replace(",", "")) for s in re.findall(r"([0-9]{3},[0-9]{3}) tons", traffic))
    assert b == 582412 and f"{a+b:,} tons" in page("brooketon.pdf", 17)
    assert "exclusive of coal consumed on the mines" in traffic
    text = {i: re.sub(r"\s+", "", page("jogmec.pdf", i)) for i in (29,166,167,168,170)}
    assert "65万トンを生産" in text[29] and "65万トンが輸出" in text[166]
    for phrase in ("Brooketon", "1.6km", "4.8m、7.2m、0.9m、1.2m、0.5m", "63°"):
        assert phrase in text[167], phrase
    for phrase in ("11.48%", "1.58%", "40.24%", "46.7%", "0.36%", "分析のベースは不明",
                   "BuangTawar", "Berambang", "1.5m、0.6m、0.48m"):
        assert phrase in text[168], phrase
    printed = page("jogmec.pdf", 170)
    # Select by the printed table boundaries, independent of the hand-entered rows.
    lines = [s.split() for s in printed.splitlines() if s.strip()]
    start = next(i for i, line in enumerate(lines) if line[0] == "Brooketon")
    end = next(i for i in range(start, len(lines)) if lines[i][0].startswith("図"))
    data = rows("Vugg-Brunei.csv")
    assert len(data) == end - start == 10
    counts = Counter()
    for n, (source, row) in enumerate(zip(lines[start:end], data), 1):
        _, _, _, field, zone, *rest = row.values()
        assert (row["pdf_page"], row["figure"], row["row"]) == ("170", "3.6-5", str(n))
        assert source[:-6] == field.split() + zone.split() and source[-6:] == rest[:6], n
        parts = source[-6:-2]
        if "n.a." in parts:
            assert not row["proximate_sum_pct"]
            flag = "incomplete"
        else:
            total = sum(map(Decimal, parts))
            assert total == Decimal(row["proximate_sum_pct"]), n
            flag = "closes" if total == 100 else "review"
        assert row["check"] == flag
        counts[flag] += 1
    assert counts == {"closes": 5, "incomplete": 2, "review": 3}
    print("Five source fingerprints, schedule, production distinction and 60 coal fields replayed.", counts)


if __name__ == "__main__":
    verify()
