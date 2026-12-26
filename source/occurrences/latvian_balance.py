"""Follow the Latvian extraction debit through the printed reserve account."""

from collections import Counter, defaultdict
from decimal import Decimal as D
from pathlib import Path
import json, re, hashlib

base = Path("baltic33")
sections = {
    2016: [27, 28, 29, 32, 33, 34, 35, 38, 45, 46, 47, 53, 70, 152, 153, 155, 179, 181],
    2017: [24, 25, 26, 28, 29, 30, 33, 38, 39, 40, 45, 61, 141, 142, 143, 145, 170, 172],
    2018: [24, 25, 26, 28, 29, 30, 31, 34, 39, 40, 41, 45, 60, 134, 135, 136, 138, 163],
}
codes = {2016: "1234568345678BDPMO", 2017: "1234683456789BDPMO", 2018: "12345683456789BDPM"}
names = dict(
    zip(
        "123456789BDPMO",
        [
            "Ģipšakmens",
            "Kaļķakmens",
            "Dolomīts",
            "Māls",
            "Kvarca smilts",
            "Smilts-grants",
            "Smilts",
            "Mixed",
            "Laukakmeņi",
            "Smilšmāls un mālsmilts",
            "Aleirīts",
            "Kūdra",
            "Dūņas",
            "Sapropelis",
        ],
    )
)


def table(y):
    path = Path("tmp/strand33") / f"{y}.json"
    if not path.is_file() or REPLAY:
        import pdfplumber

        rows = {}
        with pdfplumber.open(base / f"{y}.pdf") as f:
            for n in range(sections[y][0], {2016: 183, 2017: 173, 2018: 163}[y] + 1):
                p = f.pages[n - 1]
                rows[n] = p.extract_tables()
                p.close()
        raw = json.dumps(rows, ensure_ascii=False).encode()
        assert hashlib.sha256(raw).hexdigest() == CACHE[y]
        path.parent.mkdir(exist_ok=True, parents=True)
        path.write_bytes(raw)
    raw = path.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == CACHE[y]
    return {int(k): v for k, v in json.loads(raw).items()}


def extract(y):
    res = []
    summary = []
    item = None
    for p, tt in table(y).items():
        if p > {2016: 181, 2017: 172, 2018: 163}[y]:
            continue
        assert len(tt) <= 1
        for t in tt:
            assert t[0][0] == "Nr." and t[1][6] == "Ieguve"
            for i, r in enumerate(t[2:], 3):
                assert len(r) == 10
                a = (r[0] or "").strip()
                section = max(k for k in sections[y] if k <= p)
                c = codes[y][sections[y].index(section)]
                if a:
                    item = dict(
                        year=y, p=p, i=i, num=a, code=c, sec=section, loc=[], parts=[[] for _ in range(10)]
                    )
                    (summary if a.startswith("KOP") else res).append(item)
                else:
                    assert i == 3 and item and section == item["sec"], (y, p, i, r)
                item["loc"].append((p, i))
                for j, val in enumerate(r):
                    if val:
                        item["parts"][j].extend(val.splitlines())
    return res, summary


REPLAY = False
CACHE = {
    2016: "91cc32160cfb1dadb3929ec910ea65d9c2e73e54d87714d5cef6ec86f9956658",
    2017: "d448f6b7a72232b2852258ca9c566efe2cd4e0ed6962e69053af8ffd8ad8aa3d",
    2018: "586d7ad1abdf51b83bda3ce7b2ffb58e8c36ceeaf3140f7778588edcef95dd80",
}
URL = {
    "2018.zip": "https://data.gov.lv/dati/dataset/e3d606f2-6d38-444d-b767-119fdcc435fe/resource/80238615-abcb-4fbf-9350-6e420e993909/download/territorial_units_lv_1.2m_2018.01.01..zip",
    "2017.zip": "https://data.gov.lv/dati/dataset/e3d606f2-6d38-444d-b767-119fdcc435fe/resource/c3e482ea-3955-41ae-8607-a51a625602eb/download/territorial_units_lv_1.2m_2017.01.01..zip",
    "2016.zip": "https://data.gov.lv/dati/dataset/e3d606f2-6d38-444d-b767-119fdcc435fe/resource/1ce73ece-af45-4a56-aca3-36bca61b8840/download/territorial_units_lv_1.2m_2016.01.01..zip",
    "2016.pdf": "https://videscentrs.lvgmc.lv/files/Zemes_dziles/Buvmaterialu_izejvielu_kudras_sapropela_un_dziedniecibas_dunu_krajumu_bilances/2016/Bilance_2016.pdf",
    "2017.pdf": "https://videscentrs.lvgmc.lv/files/Zemes_dziles/Buvmaterialu_izejvielu_kudras_sapropela_un_dziedniecibas_dunu_krajumu_bilances/2017/Bilance_2017.pdf",
    "2018.pdf": "https://videscentrs.lvgmc.lv/files/Zemes_dziles/Buvmaterialu_izejvielu_kudras_sapropela_un_dziedniecibas_dunu_krajumu_bilances/2018/Derigo_izraktenu_krajumu_bilance_2018.pdf",
    "fields.json": "https://geoserver.lvgmc.lv/geoserver/ZDz/ows?service=WFS&version=2.0.0&request=GetFeature&typeNames=ZDz:geoserver_atradnes&outputFormat=application/json&srsName=EPSG:4326",
    "meta.json": "https://data.gov.lv/dati/api/3/action/package_show?id=dergo-izrakteu-atradnes",
    "lt.pdf": "https://epublications.vu.lt/object/elaba%3A225943018/225943018.pdf",
}

URL.update(
    {
        "review/rename.html": "https://www.sam.gov.lv/lv/jaunums/latvijas-autocelu-uzturetajs-klust-par-lau-infra-grupa-paplasinot-darbibu-infrastrukturas-sektora",
        "review/ogre.pdf": "https://www.ogresnovads.lv/lv/media/106229/download?attachment=",
        "review/jelgava.pdf": "https://www.jelgavasnovads.lv/lv/media/6461/download?attachment=",
        "review/vvd.html": "https://registri.vvd.gov.lv/izsniegtas-atlaujas-un-licences/zemes-dzilu-izmantosanas-licences/zemes-dzilu-izmantosanas-licences/?collapsed=false&p=388&s=1",
        "review/meta0.json": "https://data.gov.lv/dati/api/3/action/package_show?id=derigo-izraktenu-buvmaterialu-izejvielu-kudras-sapropela-un-dziedniecibas-dunu-krajumi",
        "review/meta1.json": "https://data.gov.lv/dati/api/3/action/package_show?id=derigo-izraktenu-iznemot-pazemes-udenu-atradnes-pases",
        "review/meta2.json": "https://data.gov.lv/dati/api/3/action/package_show?id=derigo-izraktenu-buvmaterialu-izejvielu-kudras-sapropela-un-dziedniecibas-dunu-atradnes",
        "review/krajumi.json": "https://geoserver.lvgmc.lv/geoserver/ZDz/ows?service=WFS&version=2.0.0&request=GetFeature&typeNames=ZDz:geoserver_krajumi&outputFormat=application/json&srsName=EPSG:4326",
        "review/pases_krajumu_sadalijumi.json": "https://geoserver.lvgmc.lv/geoserver/ZDz/ows?service=WFS&version=2.0.0&request=GetFeature&typeNames=ZDz:geoserver_pases_krajumu_sadalijumi&outputFormat=application/json&srsName=EPSG:4326",
        "review/tin.pdf": "https://journals.rcsi.science/0016-7770/article/download/231648/209624",
    }
)
import pyproj, shapely as sh, pyogrio, zipfile


def norm(s):
    return re.sub(r'[\s.,\-–‐“”"]+', " ", s.casefold()).strip()


def fieldname(s):
    return norm(re.sub(r"\b(purvs|purvi|iegula)\b", "", s.casefold().split("(")[0]))


def lookup(y, complete=False):
    path = (base / f"{y}.zip").resolve()
    with zipfile.ZipFile(path) as z:
        (layer,) = [s for s in z.namelist() if s.endswith(".shp")]
    meta, _, geom, cols = pyogrio.raw.read("/vsizip/" + path.as_posix() + "/" + layer)
    assert meta["crs"] == "EPSG:3059" and len(geom) == 587
    units = sh.from_wkb(geom)
    tr = pyproj.Transformer.from_crs(4326, 3059, always_xy=True)
    tree = sh.STRtree(units)
    areas = defaultdict(list)
    for kind in ["licencu", "limitu"]:
        for f in json.loads(Path("lv-" + kind + "_apjomi.json").read_bytes())["features"]:
            a = f["properties"]
            areas[a["numurs"]].append((kind, a))
    data = json.loads((base / "fields.json").read_bytes())
    features = data["features"]
    assert (
        len({f["properties"]["numurs"] for f in features})
        == len(features)
        == data["numberMatched"]
        == 10441
    )
    assert data["crs"]["properties"]["name"].endswith("::4326")
    assert json.loads((base / "meta.json").read_bytes())["result"]["license_title"] == "CC0 1.0"
    assert all(f["geometry"]["type"] == "Point" for f in features)
    named = defaultdict(list)
    for f in features:
        a = f["properties"]
        num = a["numurs"]
        if not complete and not areas[num]:
            continue
        lon, lat = f["geometry"]["coordinates"]
        pos = sh.Point(*tr.transform(lon, lat))
        hits = tree.query(pos, predicate="within")
        if complete and len(hits) == 1:
            f["unit"] = units[hits[0]]
        f["parish"] = [cols[1][k] for k in hits]
        f["district"] = [cols[4][k] for k in hits]
        f["atvk"] = [cols[0][k] for k in hits]
        named[fieldname(a["nosaukums"])].append(f)
    return named, areas


def materials(r):
    a = r["code"]
    if a != "8":
        return [a]
    if len(r["parts"][6]) == 4:
        assert [s for s in r["parts"][4] if "smilt" in s.lower()] == ["Smilts-grants", "Smilts"]
        return ["6", "7"]
    (c,) = [k for k in "67" if names[k] in r["parts"][4]]
    return [c]


def select(r, named, areas):
    x = r["parts"]
    address = " ".join(x[1])
    name = re.split(r"(?i)\b\S+ (?:novads|pagasts)\b|\(|\bJūrmala\b", address)[0].strip()
    key = fieldname(name)
    fs = named.get(key, [])
    r.update(label=name, match=key, address=address)
    s = " " + norm(address) + " "

    def check(f):
        if len(f["parish"]) != 1 or " " + norm(f["district"][0]) + " " not in s:
            return False
        return " " + norm(f["parish"][0]) + " " in s or (" pagast" not in s and " pilsēt" not in s)

    inside = [f for f in fs if check(f)]
    match = {}
    for f in inside:
        num = f["properties"]["numurs"]
        year = str(r["year"])
        lines = []
        for k, c in enumerate(materials(r)):
            if not any(map(D, x[6][2 * k : 2 * k + 2])):
                continue
            want = {"B": ["Smilšmāls", "Mālsmilts"], "M": ["Dūņas", "Dziedniecības dūņas"]}.get(
                c, [names[c]]
            )
            hits = [
                (kind, a)
                for kind, a in areas[num]
                if set(want).intersection(a["izrakteni"].split(", "))
                and a["sakuma_datums"]
                and a["beigu_datums"]
                and a["sakuma_datums"][:4] <= year <= a["beigu_datums"][:4]
            ]
            if hits:
                lines.extend(hits)
            else:
                break
        else:
            if lines:
                match[num] = (f, lines)
    r["fs"] = fs
    r["inside"] = inside
    r["hits"] = match
    if not any(map(D, x[6])):
        return "zero"
    if not fs:
        return "name"
    if not inside:
        return "place"
    if not match:
        return "date or material"
    if len(match) > 1:
        return "many"
    return "good"


def run():
    rr = []
    for y in sections:
        named, areas = lookup(y)
        for r in extract(y)[0]:
            r["out"] = select(r, named, areas)
            rr.append(r)
    return rr


# Section letters keep printed groups distinct from other commodities.
english = dict(
    zip(
        "12345679BDPMO",
        [
            "Gypsum",
            "Limestone",
            "Dolomite",
            "Clay",
            "Quartz sand",
            "Sand and gravel",
            "Sand",
            "Fieldstones",
            "Loam and sandy loam",
            "Silt",
            "Peat",
            "Therapeutic mud",
            "Sapropel",
        ],
    )
)
# Comparison tables pp. 184, 175, 166 in the respective reports, current-year column.
national = {
    2016: "101.82 457.35 1384.47 250.63 16.25 3104.06 2207.59 - 14.88 7.22 820.11 0.36 0.31",
    2017: "126.48 558.75 1950.32 250.17 11.98 3248.61 2872.13 2.06 12.58 0.78 997.58 0.46 0.01",
    2018: "145.49 626.13 1886.51 326.41 15.59 3313.36 3616.57 1.18 10.5 2.99 1483.4 0.47 0.00",
}
notes = {
    (2016, 127, 4): (
        4,
        "Reported 30.24 thousand m³ sand and gravel exceeds reserves. The account debits 26.88.",
    ),
    (2016, 181, 3): (
        4,
        "Trudiņka combines 2015 and 2016. Prose gives 0.004 and 0.001 thousand tonnes. The rounded row is 0.01. Do not infer a single-year yield.",
    ),
    (2017, 25, 3): (
        175,
        "Closing balance and 2018 opening support 588.75. The 2017 summary and 2018 comparison p. 166 give 558.75. Disagreement unresolved.",
    ),
    (2017, 45, 7): (3, "Includes earlier sand volumes of 0.001 thousand m³ for each of 2015 and 2016."),
    (2017, 70, 7): (
        4,
        "Additional 1.725 thousand m³ extraction was recorded under other changes. Keep it separate from the 0.65 debit.",
    ),
    (2017, 79, 6): (
        4,
        "The authors describe a separate 5.25 thousand m³ of sand recorded against an expired permit. The table aggregates more than one entry.",
    ),
    (2017, 90, 6): (
        4,
        "Unrecorded 2016 extraction of 2.501 and 7.318 thousand m³ appears in other changes.",
    ),
    (2016, 99, 5): (
        4,
        "See the 2017 introduction, p. 4. It reports a 0.746 thousand m³ overstatement for 2016.",
    ),
    (2017, 91, 5): (
        4,
        "The authors describe a correction to 2016 of 0.746 thousand m³. No backdating here.",
    ),
    (2017, 137, 4): (
        4,
        "The authors attribute 0.27 thousand m³ of other changes to extraction during 2016. The 2017 extraction column is zero.",
    ),
    (2018, 26, 6): (
        4,
        "The introduction combines 54.05 and 7.05 thousand m³ for one operator. The full deposit row covers a larger amount.",
    ),
    (2018, 84, 6): (
        4,
        "The authors exclude field I pending clarification of quantities. This entry does not settle its output.",
    ),
    (2018, 120, 5): (
        4,
        "Other changes include a 16.95 thousand m³ correction to the 2017 sand and gravel report. Do not join different survey sectors by name.",
    ),
}


def unit(c):
    return {"P": "kt · 40% moisture", "O": "kt · 60% moisture", "M": "kt · 90% moisture"}.get(
        c, "thousand m³"
    )


def link(y, p):
    return URL[f"{y}.pdf"] + f"#page={p}"


def pack(items):
    return " | ".join(map(str, items))


def register(put, links, write):
    import latvia

    relatives = {v[0]: "LV-" + str(k) for k, v in latvia.matches.items()}
    links.update({(base / k).as_posix(): v for k, v in URL.items()})
    reports = run()
    assert Counter(r["year"] for r in reports) == {2016: 483, 2017: 498, 2018: 469}
    assert Counter(r["out"] for r in reports) == {
        "good": 1294,
        "name": 84,
        "date or material": 45,
        "place": 23,
        "zero": 4,
    }
    import reserve_review

    reviews, features_used, second, shapes = reserve_review.review(reports)
    write("Vugg-Baltic-review.csv", reviews)
    write("Vugg-Baltic-areas.csv", features_used)
    plans = reserve_review.plans(shapes)
    ledger = []
    cells = []
    groups = defaultdict(list)
    totals = defaultdict(D)
    book = {}
    points = []
    annual = []
    for r in reports:
        y, p, i = r["year"], r["p"], r["i"]
        ref = f"{y}-{p}-{i}"
        part = r["parts"]
        if (y, p, i) == (2017, 156, 3):
            assert part[8] == ["-", "1059.39", "1053.60"]
            part[8] = ["-1059.39", "1053.60"]
        codes_here = materials(r)
        assert all(len(col) == 2 * len(codes_here) for col in part[5:])
        f = None
        code = ""
        features = []
        active = []
        position = ""
        if r["out"] == "good":
            ((code, (f, lines)),) = r["hits"].items()
            features = sorted({kind + ":" + str(a["id"]) for kind, a in lines})
            position = (
                "reported parish or equivalent"
                if "pagast" in r["address"] or f["parish"] == f["district"]
                else "municipality only"
            )
        if "second" in r:
            code, f, method, features = r["second"]
            position = (
                "reported parish or equivalent"
                if "pagast" in r["address"] or f["parish"] == f["district"]
                else "municipality only"
            )
        else:
            method = r["out"]
        data = []
        page_note, note = notes.get((y, p, i), (0, ""))
        ny = 2017 if (y, p, i) == (2016, 99, 5) else y
        loc = pack(str(a) + "/" + str(b) for a, b in r["loc"])
        fields = dict(
            account=ref,
            year=y,
            section_start=r["sec"],
            page_and_table_row=loc,
            printed_number=r["num"],
            as_printed=r["address"],
        )
        for j, v in enumerate(zip(*part[5:])):
            c = codes_here[j // 2]
            a, b, l, d, e = map(D, v)
            assert a + b + d == e and l == 0 and b <= 0
            if b < 0:
                active.append(c)
            totals[y, c] -= b
            data.append([c, *v])
            cells.append(
                dict(
                    **fields,
                    line=j + 1,
                    material=names[c],
                    category="AN"[j % 2],
                    unit=unit(c),
                    opening=v[0],
                    extraction=v[1],
                    loss_included=v[2],
                    other=v[3],
                    closing=v[4],
                    first_page=link(y, p),
                )
            )
        ledger.append(
            dict(
                **fields,
                decision=method,
                site="LVB-" + code if code else "",
                materials=pack(dict.fromkeys(english[k] for k in active)),
                base_key=r["match"],
                considered=pack(sorted(z["properties"]["numurs"] for z in r["fs"])),
                same_administration=pack(sorted(z["properties"]["numurs"] for z in r["inside"])),
                administrative_match=position,
                year_overlap_features=pack(features) if method == "good" else "",
                review_features=pack(features) if "second" in r else "",
                caveat=note,
                see_also=link(ny, page_note) if note else "",
                first_page=link(y, p),
            )
        )
        assert ref not in book
        book[ref] = dict(
            label=r["address"],
            loc=r["loc"],
            no=r["num"],
            data=data,
            deposit=code,
            status=method,
            basis=position,
            features=features,
            note=note,
            see=[ny, page_note] if note else [],
        )
        if code:
            groups[code].append((ref, r, f, active))
    for y in sections:
        for c, v in zip(english, national[y].split(), strict=True):
            if v == "-":
                continue
            n = totals[y, c]
            delta = n - D(v)
            assert delta == (30 if (y, c) == (2017, "2") else 0), (y, c, n, v)
            annual.append(
                dict(
                    year=y,
                    material=english[c],
                    unit=unit(c),
                    site_debits=str(n),
                    national_comparison=v,
                    difference=str(delta),
                    source=link(y, {2016: 184, 2017: 175, 2018: 166}[y]),
                )
            )
    assert len(groups) == 589
    for num, items in sorted(groups.items()):
        _, first, f, _ = items[0]
        lon, lat = f["geometry"]["coordinates"]
        desc = f["properties"]
        name = desc["nosaukums"].strip()
        key = "LVB-" + num
        years = sorted({r["year"] for _, r, _, _ in items})
        goods = sorted({c for _, _, _, active in items for c in active})
        labels = ", ".join(english[c] for c in goods)
        raw = ", ".join(names[c] for c in goods)
        relative = relatives.get(num, "")
        area = ", ".join(dict.fromkeys(f["parish"] + f["district"]))
        refs = [k for k, _, _, _ in items]
        points.append(
            dict(
                site=key,
                deposit=num,
                registry=name,
                feature=f["id"],
                kind=desc["ieraksta_veids"],
                group=desc["veids"],
                longitude=lon,
                latitude=lat,
                years=pack(years),
                accounts=pack(refs),
                materials=labels,
                yearbook_area=relative,
                boundary_checks=pack(
                    sorted({(str(r["year"]) + " " + ff["atvk"][0]) for _, r, ff, _ in items})
                ),
                source=URL["fields.json"],
            )
        )
        put(
            key,
            "LVB",
            lon,
            lat,
            "Latvia",
            area,
            name,
            "Reported extraction · " + ", ".join(map(str, years)),
            labels,
            "",
            "Deposit account",
            link(first["year"], first["p"]),
            raw,
            file=(base / "fields.json").as_posix(),
            locator=f["id"] + " · " + num,
            position="LVĢMC deposit reference point. Individual faces and operators unresolved.",
            lvb=refs,
            lvOther=relative,
        )
    for suffix, rows in [("accounts", ledger), ("cells", cells), ("deposits", points), ("totals", annual)]:
        write("Vugg-Baltic-" + suffix + ".csv", rows)
    return dict(
        reviews=second,
        plans=plans,
        sources={
            name: URL["review/" + name] for name in ("ogre.pdf", "jelgava.pdf", "vvd.html", "rename.html")
        },
        accounts=book,
        labels=english,
        units={k: unit(k) for k in english},
        reports={y: URL[f"{y}.pdf"] for y in sections},
        totals=annual,
        nearby={r["yearbook_area"]: r["site"] for r in points if r["yearbook_area"]},
    )
