"""Review the held Baltic accounts in the complete point file against reserve polygons.
Keep the first screen reproducible and never infer historical production from a polygon.
"""

import json
from collections import defaultdict
from decimal import Decimal
import pyproj, shapely as sh
from latvian_balance import base, materials, names, norm, fieldname, pack, URL

tr = pyproj.Transformer.from_crs(4326, 3059, always_xy=True)


def compact(label):
    return fieldname(label).replace(" ", "")


def evidence():
    for i in range(3):
        assert (
            json.loads((base / f"review/meta{i}.json").read_bytes())["result"]["license_title"] == "CC0 1.0"
        )
    layers = defaultdict(list)
    for k, n in [("krajumi", 6742), ("pases_krajumu_sadalijumi", 2796)]:
        source = "review/" + k + ".json"
        v = json.loads((base / source).read_bytes())
        assert v["numberMatched"] == len(v["features"]) == len({f["id"] for f in v["features"]}) == n
        assert v["crs"]["properties"]["name"].endswith("::4326")
        for f in v["features"]:
            p = f["properties"]
            assert str(p["id"]) == f["id"].split(".")[-1]
            p["layer"] = k
            p["fid"] = f["id"]
            p["shape"] = sh.transform(
                sh.from_geojson(json.dumps(f["geometry"])), tr.transform, interleaved=False
            )
            layers[p["numurs"]].append(p)
    return layers


def active(r):
    for j, z in enumerate(r["parts"][6]):
        if Decimal(z) < 0:
            code = materials(r)[j // 2]
            yield code, "AN"[j % 2]


def covers(p, code, grade):
    want = {"M": ["Dūņas", "Dziedniecības dūņas"], "B": ["Smilšmāls", "Mālsmilts"]}.get(code, [names[code]])
    return bool(set(want) & set((p["izrakteni"] or "").split(", "))) and grade in (
        p.get("kategorija") or p.get("kategorijas") or ""
    ).split(", ")


def point_fit(row, f):
    a = " " + norm(row["address"]) + " "
    return (
        len(f["parish"]) == 1
        and " " + norm(f["district"][0]) + " " in a
        and (" " + norm(f["parish"][0]) + " " in a or (" pagast" not in a and " pilsēt" not in a))
    )


def nums(fields):
    return sorted(g["properties"]["numurs"] for g in fields)


def operator_keys():
    # Two historic labels differ from the register entry. Check the actual documents
    # tying the operator, dates, commodity and grade to the candidate area.
    m = {}
    for layer in ("limitu", "licencu"):
        src = base.parent / ("lv-" + layer + "_apjomi.json")
        for feature in json.loads(src.read_bytes())["features"]:
            p = feature["properties"]
            if p["id"] not in (188574, 188575, 867319):
                continue
            p.update(
                fid=feature["id"],
                layer=layer,
                shape=sh.transform(
                    sh.from_geojson(json.dumps(feature["geometry"])), tr.transform, interleaved=False
                ),
            )
            m[p["id"]] = p
    assert set(m) == {188574, 188575, 867319}
    return m


def review(reports):
    import latvian_balance as lv

    layers = evidence()
    keyed = operator_keys()
    decisions = []
    record = {}
    summary = {}
    shapes = {}
    year = None
    for r in reports:
        key = f"{r['year']}-{r['p']}-{r['i']}"
        if year != r["year"]:
            year = r["year"]
            allfields, old = lv.lookup(year, complete=True)
            byname = defaultdict(list)
            for fields in allfields.values():
                for f in fields:
                    byname[compact(f["properties"]["nosaukums"])].append(f)
        label = r["match"].replace(" ", "")
        aliases = {
            "bālebērziņi": "bālebērziņi2",
            "īsiņi2006g": "īsiņi2006gads",
            "maziekangariii": "maziekangari2",
            "deviņziedakalns": "deviņziedukalns",
        }
        query = aliases.get(label, label)
        ff = byname.get(query, [])
        local = [f for f in ff if point_fit(r, f)]
        candidates = []
        mismatches = []
        first = r["out"]
        if first == "good":
            if len(local) > 1:
                record[key] = [first, nums(ff), nums(local), "multiple reference points"]
            continue
        a = list(active(r))
        for f in local:
            n = f["properties"]["numurs"]
            pt = sh.Point(*tr.transform(*f["geometry"]["coordinates"]))
            full = []
            paper = []
            ids = []
            for code, grade in a:
                groups = [
                    p
                    for p in layers[n]
                    if covers(p, code, grade)
                    and p["shape"].is_valid
                    and p["shape"].geom_type in ("Polygon", "MultiPolygon")
                    and not p["shape"].is_empty
                    and p["shape"].intersection(f["unit"]).area > 1
                ]
                regs = [p for p in groups if p["layer"] == "krajumi"]
                inside = [p for p in regs if pt.within(p["shape"])]
                passes = [
                    p
                    for p in groups
                    if p["layer"] != "krajumi"
                    and p["sakuma_datums"]
                    and p["beigu_datums"]
                    and p["sakuma_datums"][:4] <= str(year) <= p["beigu_datums"][:4]
                    and any(
                        p["shape"].intersection(g["shape"]).intersection(f["unit"]).area > 1 for g in regs
                    )
                ]
                full.append(bool(inside))
                paper.append(bool(passes))
                ids.extend(regs + passes)
                if not regs:
                    mismatches.append(names[code] + " " + grade + " lacks an eligible reserve area")
                elif not inside and not passes:
                    mismatches.append(
                        names[code] + " " + grade + " outside with no overlapping passport for year"
                    )
            # Special disambiguation of the two same-name, same-subdivision points.
            gneiss = (
                n == "B21"
                and all(paper)
                and any(
                    (p.get("adresats_nosaukums") or "").startswith('SIA "GNEISS"')
                    and "41703002581" in p["adresats_nosaukums"]
                    for p in ids
                )
            )
            if gneiss:
                assert "8/63p" in " ".join(r["parts"][2]) and "Gneiss" in " ".join(r["parts"][2])
            path = ""
            if a and len(local) == 1 and f["properties"]["ieraksta_veids"].strip() in ("A", "AP"):
                if all(paper):
                    path = "passport"
                elif all(full):
                    path = "reserve"
            if gneiss:
                path = "licence"
            company = " ".join(r["parts"][2])
            if n == "B809":
                assert "Latvijas autoceļu uzturētājs" in company and "1/14" in company
                assert all(paper) and any(
                    "LAU Infra Grupa" in (p.get("adresats_nosaukums") or "") for p in ids
                )
                path = "renamed"
            if n == "B2109":
                assert (
                    "2.iecirknis" in r["address"]
                    and "SANDRS" in company
                    and "2009.12.18" in company
                    and "CS09ZD0164" in company
                )
                p = keyed[867319]
                assert (
                    p["numurs"] == n
                    and "SANDRS" in p["adresats_nosaukums"]
                    and p["sakuma_datums"] == "2009.12.18"
                )
                assert len(local) == 1 and all(covers(p, *pair) for pair in a)
                (q,) = [z for z in layers[n] if z["id"] == 397052]
                (invalid,) = [z for z in layers[n] if z["id"] == 332249]
                assert not invalid["shape"].is_valid and q["shape"].is_valid and p["shape"].is_valid
                assert q["sakuma_datums"][:4] <= str(year) <= q["beigu_datums"][:4] and all(
                    covers(q, *pair) for pair in a
                )
                assert q["shape"].intersection(p["shape"]).intersection(f["unit"]).area > 1
                ids.extend([p, q])
                path = "sector"
            if n == "B482":
                assert "Latvijas valsts meži" in company and "2018.06.17" in company and len(local) == 1
                for pair in a:
                    (q,) = [q for q in (keyed[188574], keyed[188575]) if covers(q, *pair)]
                    assert (
                        q["numurs"] == n
                        and "Latvijas valsts meži" in q["adresats_nosaukums"]
                        and q["beigu_datums"] == "2018.06.17"
                    )
                    ids.append(q)
                path = "limit"
            candidates.append((n, f, path, ids))
        choice = [q for q in candidates if q[2]]
        matched = choice[0] if len(choice) == 1 else None
        n, f, path, ids = matched or ("", None, "", [])
        reason = (
            "zero debit"
            if not a
            else "no matching point name"
            if not ff
            else "jurisdiction"
            if not local
            else "multiple reference points"
            if len(local) > 1
            else "reserve or passport test"
        )
        if not path and reason == "reserve or passport test":
            reason = " + ".join(mismatches) or "incomplete joint coverage or record type"
        decision = dict(
            account=key,
            initial=first,
            printed_key=r["match"],
            search_key=query,
            field_ids=pack(nums(ff)),
            same_unit=pack(nums(local)),
            requirements=pack(names[c] + " " + g for c, g in a),
            decision=path or reason,
            deposit=n,
        )
        decisions.append(decision)
        record[key] = [first, nums(ff), nums(local), path or reason]
        if not n:
            continue
        hits = sorted({p["fid"] for p in ids})
        r["second"] = (n, f, path, hits)
        for p in ids:
            shape = p["shape"]
            pt = sh.Point(*tr.transform(*f["geometry"]["coordinates"]))
            summary[p["fid"]] = dict(
                feature=p["fid"],
                deposit=n,
                name=p["nosaukums"],
                materials=p["izrakteni"],
                grade=p.get("kategorija") or p.get("kategorijas"),
                start=p.get("sakuma_datums", ""),
                end=p.get("beigu_datums", ""),
                passport_id=p.get("pase_id", ""),
                flag=p.get("ir_derigs"),
                relation="inside" if pt.within(shape) else "boundary" if pt.touches(shape) else "outside",
                distance_m=round(shape.distance(pt), 2),
                source=URL["review/" + p["layer"] + ".json"]
                if p["layer"] not in ("limitu", "licencu")
                else "https://geoserver.lvgmc.lv/geoserver/ZDz/ows?service=WFS&version=2.0.0&request=GetFeature&typeNames=ZDz:geoserver_"
                + p["layer"]
                + "_apjomi&outputFormat=application/json&srsName=EPSG:4326",
            )
            shapes[p["fid"]] = p
        decision["features"] = pack(hits)
        decision["unit_id"] = f["atvk"][0]
    for q in decisions:
        q.setdefault("features", "")
        q.setdefault("unit_id", "")
    return decisions, [summary[k] for k in sorted(summary)], record, shapes


def plans(shapes):
    """Draw simplified outlines in an isotropic frame. Metric tests use original rings."""
    fields = {
        f["properties"]["numurs"]: f for f in json.loads((base / "fields.json").read_bytes())["features"]
    }
    bycode = defaultdict(dict)
    for fid, p in shapes.items():
        bycode[p["numurs"]][fid] = p
    result = {}
    for code, items in sorted(bycode.items()):

        def xy(k):
            return tr.transform(*fields[k]["geometry"]["coordinates"])

        points = {k: xy(k) for k in ([code, "B1865"] if code == "B21" else [code])}
        bounds = sh.total_bounds(
            [p["shape"] for p in items.values()] + [sh.Point(*z) for z in points.values()]
        )
        west, south, east, north = bounds
        scale = max((east - west) / 282, (north - south) / 140)

        def loc(x, y):
            return [
                round(160 + (x - (east + west) / 2) / scale, 1),
                round(82 - (y - (south + north) / 2) / scale, 1),
            ]

        ink = {}
        lines = {}
        for key, p in items.items():
            tag = p["layer"].split("_")[0]
            body = ""
            for shape in sh.get_parts(p["shape"].simplify(scale * 0.22, preserve_topology=True)):
                for ring in sh.get_rings(shape):
                    body += "M" + "L".join(" ".join(map(str, loc(x, y))) for x, y in ring.coords) + "Z"
            lines.setdefault(body, len(lines))
            ink[key] = [
                tag,
                lines[body],
                round(p["shape"].distance(sh.Point(*points[code])), 1),
                p.get("sakuma_datums", ""),
                p.get("beigu_datums", ""),
            ]
        step = max(x * 10**j for x in (1, 2, 5) for j in range(-2, 6) if x * 10**j / scale <= 93)
        result[code] = dict(
            paths=list(lines),
            points={k: loc(*z) for k, z in points.items()},
            keys=ink,
            bar=[round(step / scale, 1), step],
        )
    return result
