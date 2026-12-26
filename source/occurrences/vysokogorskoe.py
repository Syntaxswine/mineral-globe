"""Sokolova et al. (2023), Vysokogorskoe. Preserve raw Table 2 sample labels."""

from hashlib import sha256
import pdfplumber
from latvian_balance import URL, base

sample_ids = ["2/ВС", "3/ВС", "3а/ВС"]
# Visual transcription. The PDF prints spaces between groups of thousands in Fe.
# Table 1 concerns melts and is NEVER used to impute a Table 2 sample.
grid = """Cl 11.70 119.78 326.42
SO4 11.88 0.40 <0.4
HCO3 19.88 9.64 37.12
F <0.2 <0.2 <0.4
Na 10.75 19.76 49.86
K 15.93 79.36 269.73
Ca 0.64 1.29 2.89
Mg 0.26 7.57 8.68
B 1263 1304 1274
Li 52 27 47
Rb 4.6 326 922
Cs 0.2 10.8 20.3
Sr 0.2 27 578.1
Ba 1.3 1807 3621
As 3 21.5 53
Sb 9 19.4 42.1
Ge 0.3 1.7 3.9
Cu 0.9 6 16
Zn 34.6 68.3 170
Pb н.п.о. 31.1 89.4
Ag н.п.о. 0.1 0.9
Bi н.п.о. 0.9 0.9
Mo 7 6.4 9.6
W 0.4 9.6 6.3
Sn 1.5 225 429
Hg 0.2 0.5 0.6
Tl н.п.о. 5.6 15
Co н.п.о. 5.3 8.2
Ni н.п.о. 3.4 10.4
Cr н.п.о. 19.7 8.4
V н.п.о. 50.6 87.1
U н.п.о. 0.4 1.6
Mn 0.9 302 622
Fe 41.5 10177 24238
Th н.п.о. 5 15.3"""

events = [
    (
        4,
        "left · early explosive breccia",
        "Clast",
        "Greisenised granite porphyry",
        "Incorporation in breccia",
        "The Phase I attribution of the clasts is tentative.",
    ),
    (
        4,
        "left · Fig. 3 discussion",
        "Replacement",
        "Breccia cement and some clasts",
        "Quartz and tourmaline",
        "Cement was more extensively replaced. No internal order of the two minerals.",
    ),
    (
        4,
        "left · injection dikes",
        "Intrusion",
        "Breccia-filled fractures",
        "Phase II granodiorite porphyry",
        "Injection occurred late in early breccia formation. Events can overlap.",
    ),
    (
        4,
        "left · industrial ore",
        "Interpretation",
        "Crystallisation of the Phase II intrusion",
        "Main economic tin mineralisation",
        "The cited 61 ± 4 Ma K–Ar date belongs to the intrusive rocks.",
    ),
    (
        4,
        "left · ore texture",
        "Replacement",
        "Breccia fragments",
        "Quartz and cassiterite",
        "No relative order within the mineral pair.",
    ),
    (
        4,
        "bottom left to top right",
        "Relative age",
        "Tin mineralisation",
        "Later dikes including dacite porphyry",
        "The younger explosive breccias are linked to the dacite porphyry.",
    ),
    (
        17,
        "left · concentrated brines",
        "Reinterpretation",
        "Earlier work assigned a primary magmatic origin",
        "Trapping relative to melt remains unresolved",
        "The authors question homogeneous trapping. See also abstract p. 700.",
    ),
    (
        19,
        "top left · separate fluids",
        "Alternatives",
        "Type 1 inclusions",
        "Type 4 inclusions",
        "Sequential fluids and spatially separate coexisting fluids remain possible. No direction established.",
    ),
]


def build(write):
    path = base / "review/tin.pdf"
    url = URL["review/tin.pdf"]
    doi = "10.31857/S0016777023070079"
    sha = sha256(path.read_bytes()).hexdigest()
    assert sha == "ad98888891af582759f2e6a6fea5c136afb58a93d43927260e9d60aa75da3bdf"
    with pdfplumber.open(path) as doc:
        page = doc.pages[13]
        assert (page.width, page.height) == (581, 808)
        words = [w for w in page.extract_words() if w["x0"] < 282 and 102 < w["top"] < 680]
        assert doi in doc.pages[0].extract_text()
        assert "3б/ВС" in doc.pages[3].extract_text()
        assert "3б/ВС-I" in doc.pages[10].extract_text()

    # Group within the printed left half only. Keep subscripts on their parent line.
    def across(y):
        return [
            "".join(w["text"] for w in words if lo <= w["x0"] < hi and -2 < w["top"] - y < 6)
            for lo, hi in [(40, 111), (112, 166), (166, 222), (222, 282)]
        ]

    assert across(106)[1:] == sample_ids
    labels = [
        w
        for w in words
        if 41 < w["x0"] < 48 and 139 < w["top"] < 674 and w["text"] not in ["Микроэлементы,"]
    ]
    rows = []
    cells = []
    for i, (w, line) in enumerate(zip(labels, grid.splitlines(), strict=True), 1):
        name, *values = line.split()
        observed = across(w["top"])
        assert observed == [name.replace("HCO", "НСО"), *values], (i, observed, line)
        unit = ("g" if i <= 8 else "mg") + "/kg H₂O"
        method = (
            "Calculated from anion deficit"
            if name == "HCO3"
            else "Liquid chromatography"
            if name in ("Cl", "SO4", "F")
            else "ICP-MS"
        )
        rows.append([name, unit, method, values])
        for j, (s, v) in enumerate(zip(sample_ids, values, strict=True), 1):
            qualifier = (
                "below detection"
                if v == "н.п.о."
                else "upper bound"
                if v.startswith("<")
                else "calculated"
                if name == "HCO3"
                else "reported"
            )
            cells.append(
                dict(
                    sample=s,
                    column_after_label=j,
                    host="Quartz",
                    fraction="Bulk inclusion extract",
                    table_row=i,
                    analyte=name,
                    raw=v,
                    qualifier=qualifier,
                    unit=unit,
                    method=method,
                    pdf_top_pt=round(w["top"], 2),
                    identity=["Phase II", "Tentative Phase I", "Unresolved suffix"][j - 1],
                    table=url + "#page=14",
                    methods=url + "#page=7",
                    identity_check=url + "#page=4",
                    doi=doi,
                    sha256=sha,
                )
            )
    growth = [
        dict(
            page=p + 699,
            locator=loc,
            basis=kind,
            subject=a,
            related=b,
            qualification=note,
            source=url + f"#page={p}",
            doi=doi,
            sha256=sha,
        )
        for p, loc, kind, a, b, note in events
    ]
    write("Vugg-Vysokogorskoe-cells.csv", cells)
    write("Vugg-Vysokogorskoe-growth.csv", growth)
    return dict(samples=sample_ids, rows=rows, growth=growth, url=url, doi=doi)
