"""Read the shipped records independently. --sources also rebuilds the PDF grids and deposits."""

from collections import Counter, defaultdict
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
import json, re

root = Path("../..")


def verify(data, rows, table, manifest, original):
    book = data["baltic"]
    for name in ["accounts", "cells", "totals", "deposits", "bins", "groups", "growth", "study"]:
        file = "Vugg-Baltic-" + name + (".json" if name == "study" else ".csv")
        assert manifest["audits"][file] == sha256((root / file).read_bytes()).hexdigest()
    entries = table("Vugg-Baltic-accounts.csv")
    accounts = {r["account"]: r for r in entries}
    assert len(entries) == len(accounts) == len(book["accounts"]) == 1450
    assert Counter(r["decision"] for r in entries) == {
        "good": 1294,
        "name": 84,
        "place": 23,
        "date or material": 45,
        "zero": 4,
    }
    assert Counter(r["year"] for r in entries) == {"2016": 483, "2017": 498, "2018": 469}
    annual = defaultdict(Decimal)
    lines = defaultdict(list)
    debit = defaultdict(set)
    cells = table("Vugg-Baltic-cells.csv")
    assert len(cells) == 4400 and len({(r["account"], r["line"]) for r in cells}) == 4400
    for row in cells:
        k = row["account"]
        r = accounts[k]
        seq = int(row["line"]) - 1
        assert row["page_and_table_row"] == r["page_and_table_row"] and row["as_printed"] == r["as_printed"]
        assert row["category"] == "AN"[seq % 2]
        code, *v = book["accounts"][k]["data"][seq]
        assert row["unit"] == book["units"][code]
        assert v == [row[s] for s in ("opening", "extraction", "loss_included", "other", "closing")]
        a, b, c, d, e = map(Decimal, v)
        assert a + b + d == e and c == 0 and b <= 0
        term = book["labels"][code]
        annual[row["year"], term] -= b
        if b:
            debit[k].add(term)
        lines[k].append(b)
    assert len(lines) == 1450
    assert sum(len(v) == 4 for v in lines.values()) == 750
    submitted = table("Vugg-Baltic-totals.csv")
    assert len(submitted) == len(book["totals"]) == 38
    gaps = {}
    for t, s in zip(submitted, book["totals"], strict=True):
        key = t["year"], t["material"]
        assert t == {k: str(v) for k, v in s.items()}
        assert annual[key] == Decimal(t["site_debits"])
        delta = annual[key] - Decimal(t["national_comparison"])
        assert delta == Decimal(t["difference"])
        if delta:
            gaps[key] = delta
    assert gaps == {("2017", "Limestone"): 30}
    assert (
        book["accounts"]["2017-25-3"]["data"][0][-1]
        == book["accounts"]["2018-25-3"]["data"][0][1]
        == "56560.82"
    )
    for k, r in accounts.items():
        t = book["accounts"][k]
        assert t["status"] == r["decision"] and t["label"] == r["as_printed"]
        assert t["note"] == r["caveat"] and t["no"] == r["printed_number"]
        assert r["page_and_table_row"] == " | ".join(str(p) + "/" + str(i) for p, i in t["loc"])
        assert r["materials"] == " | ".join(
            dict.fromkeys(book["labels"][c] for c, _, v, *rest in t["data"] if Decimal(v) < 0)
        )
        assert (not any(lines[k])) == (t["status"] == "zero")
        assert bool(r["site"]) == (t["status"] == "good")
        if r["site"]:
            assert r["site"] == "LVB-" + t["deposit"] and t["features"]
            assert k in data["regional"][r["site"]]["lvb"]
    dep = table("Vugg-Baltic-deposits.csv")
    assert len(dep) == len({r["site"] for r in dep}) == 555
    assert {k for k in rows if k.startswith("LVB-")} == {r["site"] for r in dep}
    assert len(book["nearby"]) == 13
    for r in dep:
        k = r["site"]
        v = data["regional"][k]
        assert v["lvb"] == r["accounts"].split(" | ")
        assert all(accounts[m]["site"] == k for m in v["lvb"])
        assert v["source"] == "LVB" and v["lvOther"] == r["yearbook_area"]
        assert v["primary"] == r["materials"] and v["locator"] == r["feature"] + " · " + r["deposit"]
        assert v["lon"] == float(r["longitude"]) and v["lat"] == float(r["latitude"])
        assert rows[k][2:4] == [r["registry"], "Latvia"]
        if v["lvOther"]:
            assert book["nearby"][v["lvOther"]] == k and v["lvOther"] in rows
    assert {k: v for k, v in data["pointChanges"].items() if k.startswith("LVB-")} == {"LVB-B2884": "EE"}
    lith = json.loads((root / "Vugg-Baltic-study.json").read_bytes())
    js = (
        (root / "index.html")
        .read_bytes()
        .split(b"const balticStudy=", 1)[1]
        .decode("utf8", errors="strict")
    )
    assert json.JSONDecoder().raw_decode(js)[0] == lith
    del js
    for name in ["groups", "bins", "growth"]:
        assert [{k: str(v) for k, v in t.items()} for t in lith[name]] == table(
            "Vugg-Baltic-" + name + ".csv"
        )
    assert len(lith["growth"]) == 8 and len(lith["bins"]) == 36
    for g, n, out in zip(lith["groups"], [38, 139, 111], [4, 7, 13], strict=True):
        a = [b for b in lith["bins"] if b["panel"] == g["panel"]]
        assert sum(b["frequency"] for b in a) == n == g["figure_sum"]
        assert sum(b["frequency"] for b in a if b["low_C"] > 140 or b["high_C"] < 70) == out
    if original:
        import latvian_balance as lv, silurian
        import pypdfium2 as pdf

        sources = {r["file"]: r for r in table("Vugg-regional-sources.csv")}
        for path, url in lv.URL.items():
            f = lv.base / path
            item = sources[f.as_posix()]
            assert item["input_or_query"] == url and sha256(f.read_bytes()).hexdigest() == item["sha256"]
        # A separate PDF engine checks the cited page(s) for each printed value.
        # Page membership alone cannot distinguish repeated numbers within a column.
        for year in lv.sections:
            d = pdf.PdfDocument(lv.base / f"{year}.pdf")
            texts = {
                i: re.sub(r"\s+", "", d[i - 1].get_textpage().get_text_bounded())
                for i in range(lv.sections[year][0], len(d) + 1)
            }
            for r in cells:
                if int(r["year"]) != year:
                    continue
                loc = book["accounts"][r["account"]]["loc"]
                for col in ["opening", "extraction", "loss_included", "other", "closing"]:
                    assert any(r[col] in texts[p] for p, _ in loc)
        lv.REPLAY = True

        def compare(name, records):
            assert [{k: str(v) for k, v in r.items()} for r in records] == table(name), name

        replay = lv.register(lambda *a, **kw: None, {}, compare)
        assert json.loads(json.dumps(replay)) == book
        assert silurian.build() == lith
    print(
        "Latvia · 1,450 accounts, 4,400 lines and 555 deposit positions. Lithuania · 36 bins and eight timing constraints."
    )
