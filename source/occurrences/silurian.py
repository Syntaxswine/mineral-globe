"""Lithuanian Silurian calcite. Compare the article's figures and prose independently."""

from pathlib import Path
from hashlib import sha256
import json
import numpy as np
import pypdfium2 as pdf
from latvian_balance import base, URL

DOI = "10.1016/j.geoen.2025.213704"
DIGEST = "210b8d350080c290d6ef30eada717d081ae753fa4abc409f502c9311821cec3e"
# Hand read from Fig. 4. Panel, first boundary, bin width, centres of outer bins,
# column through the tick marks, top tick value, colour, frequencies in order.
SCALES = [
    ("a", 50, 5, 105, 611, 72, 16, [255, 155, 198], [0, 3, 1, 4, 13, 4, 1, 1, 4, 6, 1]),
    ("b", 60, 10, 732, 1318, 693, 30, [152, 152, 251], [4, 9, 14, 19, 17, 10, 29, 24, 6, 4, 3]),
    ("c", 60, 10, 1456, 2110, 1422, 25, [214, 194, 12], [6, 4, 10, 7, 14, 12, 22, 17, 6, 6, 1, 2, 2, 2]),
]
GROUPS = [
    ("Inter- and intra-particle cement", 2, "5–30", "<5", "0.35", "23.18", "70–75"),
    ("Spar in vugs", 6, "5–35", "5–10", "0.71", "23.18", "90–100 and 120–140"),
    ("Veins", 6, "5–35", "5–20", "0.35", "21.47", "120–130"),
]
GROWTH = [
    (
        11,
        "§6.4 · Fig. 9d",
        "Substrate",
        "Echinoderm fragments",
        "Syntaxial calcite overgrowth",
        "Fossil grains provided growth surfaces.",
    ),
    (
        13,
        "Timing reconstruction · Fig. 18",
        "Interpretation",
        "Syntaxial cement",
        "Intra- and interparticle cement",
        "Relative timing inferred after initial lithification.",
    ),
    (
        13,
        "Timing reconstruction · Fig. 18",
        "Interpretation",
        "Pore cementation",
        "Dissolution and widening of fractures",
        "The proposed rifting connection is tentative.",
    ),
    (
        13,
        "Timing reconstruction · Fig. 18",
        "Interpretation",
        "Dissolution cavities",
        "Partial to complete calcite lining or fill",
        "Two thermal peaks may record different generations. The paper does not assign individual inclusions.",
    ),
    (
        11,
        "§6.4 · Fig. 9b",
        "Overgrowth sequence",
        "Isopachous scalenohedral spar",
        "Rhombohedral spar",
        "Two habits on vug and fracture walls. No salinity split by habit.",
    ),
    (
        10,
        "§6.1.4 · Fig. 10",
        "Replacement",
        "Micritic calcite",
        "Authigenic silica",
        "Micrite residues in the replacing crystals.",
    ),
    (
        11,
        "§6.4 · Figs. 9c and 10",
        "Replacement",
        "Pre-existing calcite",
        "Pyrite",
        "Stylolites, fractures and vug margins. No order between pyrite and quartz inferred.",
    ),
    (
        14,
        "Oil stains and burial reconstruction",
        "Interpretation",
        "Dolomitization",
        "Oil inflow",
        "Oil in dolomitized pores is indirect evidence. The suggested Triassic age is conditional.",
    ),
]


def build():
    path = base / "lt.pdf"
    assert sha256(path.read_bytes()).hexdigest() == DIGEST
    doc = pdf.PdfDocument(path)
    text = {
        p: doc[p - 1].get_textpage().get_text_bounded().replace("\r", "")
        for p in (3, 6, 9, 10, 11, 13, 14, 17)
    }
    assert DOI in doc[0].get_textpage().get_text_bounded()
    assert "LINKAM THMS600" in text[6] and "Bodnar (1993)" in text[6]
    assert "70–140" in text[9] and "23.18 wt%" in text[9] and "21.47 wt%" in text[9]
    assert "scalenohedral" in text[11] and "rhombohedral" in text[11]
    page = doc[2]
    (obj,) = [
        o
        for o in page.get_objects(filter=[pdf.raw.FPDF_PAGEOBJ_IMAGE])
        if tuple(o.get_px_size()) == (2154, 777)
    ]
    a = np.array(obj.get_bitmap().to_pil()).astype(int)
    bars = []
    groups = []
    for scale, group in zip(SCALES, GROUPS, strict=True):
        panel, start, step, left, right, x, top, rgb, counts = scale
        setting, n, size, vl, low, high, peaks = group
        ticks = np.flatnonzero(a[:448, x].mean(axis=1) < 220)
        marks = [float(v.mean()) for v in np.split(ticks, np.flatnonzero(np.diff(ticks) > 1) + 1)]
        assert len(marks) == dict(a=9, b=7, c=11)[panel]
        dy = (marks[-1] - marks[0]) / top
        assert max(abs(np.array(marks) - np.linspace(marks[0], marks[-1], len(marks)))) < 1.2
        for i, u in enumerate(np.linspace(left, right, len(counts)).round().astype(int)):
            values = []
            for threshold in (22, 30, 40):
                col = np.max(np.abs(a[:450, u - 5 : u + 6] - rgb), axis=2) < threshold
                height = float(np.median(col.sum(axis=0)))
                values.append(height / dy)
            count = counts[i]
            assert max(abs(k - count) for k in values) < 0.42, (panel, i, values, count)
            t = start + i * step
            bars.append(
                dict(
                    panel=panel,
                    low_C=t,
                    high_C=t + step,
                    frequency=count,
                    clear_of_text_range=t + step < 70 or t > 140,
                    centre_px=int(u),
                    axis_x=x,
                    zero_y=marks[-1],
                    top_y=marks[0],
                    top_tick=top,
                    estimated_frequency=round(values[1], 3),
                    source=URL["lt.pdf"] + "#page=3",
                )
            )
        groups.append(
            dict(
                panel=panel,
                host="Calcite",
                setting=setting,
                sections=n,
                size_um=size,
                vapour_liquid_pct=vl,
                salinity_min=low,
                salinity_max=high,
                unit="wt% · NaCl–H₂O model",
                reported_peaks_C=peaks,
                figure_sum=sum(counts),
                method=URL["lt.pdf"] + "#page=6",
                results=URL["lt.pdf"] + "#page=9",
            )
        )
    events = [
        dict(
            page=p,
            locator=loc,
            evidence=k,
            earlier=s,
            later=e,
            scope=c,
            source=URL["lt.pdf"] + "#page=" + str(p),
        )
        for p, loc, k, s, e, c in GROWTH
    ]
    assert sum(b["frequency"] for b in bars if b["clear_of_text_range"]) == 24
    return dict(
        source=URL["lt.pdf"],
        doi=DOI,
        sha256=DIGEST,
        page_text_sha256={str(p): sha256(t.encode()).hexdigest() for p, t in text.items()},
        groups=groups,
        bins=bars,
        growth=events,
    )


if __name__ == "__main__":
    from mine_surveys import table

    s = build()
    for k in ("groups", "bins", "growth"):
        table("Vugg-Baltic-" + k + ".csv", s[k])
    Path("../../Vugg-Baltic-study.json").write_text(
        json.dumps(s, ensure_ascii=False, indent=2) + "\n", encoding="utf8"
    )
    print("Checked three scales and 36 bins across three settings.")
