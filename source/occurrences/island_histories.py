"""NIWA field reports and TAAF histories. One coarse marker per named area.
The six markers are geographic references. None denotes a measured pit coordinate.
"""
from pathlib import Path
from hashlib import sha256
import json
import zipfile

import pypdfium2 as pdf
import shapely as sh
from shapely.ops import nearest_points
from pyproj import Geod

DIR = Path("field36")
URLS = {
    "atafu36.pdf": "https://www.tokelau.org.nz/site/tokelau/files/ClimateChange/2006-Atafu-Final.pdf",
    "fakaofo36.pdf": "https://www.tokelau.org.nz/site/tokelau/files/ClimateChange/2006-Fakaofo-Final.pdf",
    "nukunonu36.pdf": "https://www.tokelau.org.nz/site/tokelau/files/ClimateChange/2006-Nukunonu-Final.pdf",
    "survey36.pdf": "https://www.tokelau.org.nz/site/tokelau/CONSERVATION%20SURVEY%20OF%20TOKELAU.pdf",
    "linz36.pdf": "https://www.linz.govt.nz/sites/default/files/cust/prni-rna20171015_tokelau_risk_assessment_report_v1_0.pdf",
    "taaf36.pdf": "https://taaf.fr/content/uploads/2019/09/LIVRET-EPARSES-2016web.pdf",
    "nova0.json": "https://services.arcgis.com/v01gqwM5QqNysAAi/ArcGIS/rest/services/Global_Islands/FeatureServer/0/query?where=1%3D1&geometry=42.65,-17.12,42.81,-17&geometryType=esriGeometryEnvelope&inSR=4326&spatialRel=esriSpatialRelIntersects&outFields=*&outSR=4326&f=geojson",
    "lys1.json": "https://services.arcgis.com/v01gqwM5QqNysAAi/ArcGIS/rest/services/Global_Islands/FeatureServer/1/query?where=1%3D1&geometry=47.335,-11.54,47.4,-11.47&geometryType=esriGeometryEnvelope&inSR=4326&spatialRel=esriSpatialRelIntersects&outFields=*&outSR=4326&f=geojson",
    "tk1.json": "https://services.arcgis.com/v01gqwM5QqNysAAi/ArcGIS/rest/services/Global_Islands/FeatureServer/1/query?where=1%3D1&geometry=-172.63,-9.5,-171,-8.5&geometryType=esriGeometryEnvelope&inSR=4326&spatialRel=esriSpatialRelIntersects&outFields=*&outSR=4326&f=geojson",
    "tk0.json": "https://services.arcgis.com/v01gqwM5QqNysAAi/ArcGIS/rest/services/Global_Islands/FeatureServer/0/query?where=1%3D1&geometry=-172.63,-9.5,-171,-8.5&geometryType=esriGeometryEnvelope&inSR=4326&spatialRel=esriSpatialRelIntersects&outFields=*&outSR=4326&f=geojson",
    "zun36.pdf": "https://mdpi-res.com/d_attachment/minerals/minerals-12-00395/article_deploy/minerals-12-00395.pdf",
    "kul36.pdf": "https://mdpi-res.com/d_attachment/minerals/minerals-12-00012/article_deploy/minerals-12-00012.pdf",
    "gold36.html": "https://gold-z.ru/zun-holba",
    "asia36.pdf": "https://www.geokniga.org/bookfiles/geokniga-metallogeniyazolotavgeodinamikecentralnoyazii.pdf"
}


def page(file, n):
    return URLS[file] + f"#page={n}"


def read(file, *pages):
    with pdf.PdfDocument(DIR/file) as doc:
        return [" ".join(doc[n-1].get_textpage().get_text_bounded().split()) for n in pages]


def digest(file):
    return sha256((DIR/file).read_bytes()).hexdigest()


def verify():
    for f in ("atafu", "fakaofo", "nukunonu"):
        assert "July 2005" in read(f+"36.pdf", 10)[0]
    a, b = read("atafu36.pdf", 22, 23)
    assert "observed at a number of locations" in a and "west coastline" in b
    f = read("fakaofo36.pdf", 25)[0]
    assert "gabion construction of Fale" in f and "lagoon side of Fenuafala" in f
    n, m = read("nukunonu36.pdf", 25, 51)
    assert "past sand and coral rubble removal" in n and "Te Kama to Te Puka" in n
    assert "no evidence of small scale sand" in m
    l, a = read("linz36.pdf", 22, 23)
    assert "Fale being the main settlement" in l and "north-western corner" in a
    assert "Fenua fala 9 22.445" in read("survey36.pdf", 55)[0]
    ly, j, p, q = read("taaf36.pdf", 29, 30, 32, 33)
    assert "guano de l’île du Lys jusqu’en 1907" in ly
    assert "1972" in j and "1900 et 1968" in j and "phosphate" in p and "SOFIM" in q


def extract():
    verify()
    rows = []
    def site(key, area, name, period, products, evidence, limit, file, n, locator,
             gn, shape_file, obj, control, control_page, gps=None):
        code = "TK" if key.startswith("TKS") else "TF"
        with zipfile.ZipFile("literature/nea/gn-"+code+".zip") as z:
            entry, = [r.split("\t") for r in z.read(code+".txt").decode().splitlines()
                      if r.startswith(str(gn)+"\t")]
        assert entry[8] == code
        lat, lon = map(float, entry[4:6])
        item, = [o for o in json.loads((DIR/shape_file).read_bytes())["features"] if o["id"] == obj]
        g = sh.geometry.shape(item["geometry"])
        assert g.is_valid and g.geom_type == "Polygon"
        # A place label anchors the island or village. NN2 is a published
        # conservation-survey point on the village motu, closer to the sector.
        x, y = lon, lat
        if gps:
            assert gps in read("survey36.pdf", 55)[0]
            a, b, c, d = map(float, gps.replace(";", "").split()[-4:])
            x, y = round(-c-d/60, 5), round(-a-b/60, 5)
        pos = sh.Point(x, y)
        near = nearest_points(pos,g)[1]
        offset = round(Geod(ellps="WGS84").inv(x,y,near.x,near.y)[2])
        if gps:
            assert key == "TKS-4" and 250 < offset < 270
        else:
            assert g.contains(pos)
        attrs = item["properties"]
        rows.append(dict(site=key, country=code, area=area, name=name, period=period,
            material=products, evidence=evidence, limit=limit, longitude=x, latitude=y,
            anchor=gps or "GeoNames", gazetteer=gn, label=entry[1], gn_lon=lon, gn_lat=lat,
            control=control, control_page=control_page, island_file=shape_file,
            island_id=obj, island_name=attrs["NAME_wcmcI"].strip(), linework=attrs["Linework_S"],
            inside_island=bool(g.contains(pos)), outside_m=offset, locator=locator, file=file, url=page(file,n),
            sha256=digest(file), geometry_sha256=digest(shape_file), geometry_url=URLS[shape_file]))
    s = "Sand / Coral rubble"
    site("TKS-1", "Atafu", "Atafu village · ocean beaches", "Observed in 2005", s,
         "Surveyors saw small-scale extraction at several places on the ocean side.",
         "One village reference covers several beaches. Historical gabion supplies included the south and north ends.",
         "atafu36.pdf", 22, "HAM2005-119 · pp. 14–15 · Fig. 6", 7522183, "tk1.json", 257727,
         "Village on the northwest motu. See NIWA Fig. 5 for the western shore.", page("linz36.pdf",23))
    site("TKS-2", "Fakaofo", "Fenuafala · lagoon shore", "Observed in 2005", s,
         "The team saw extraction at multiple locations on the lagoon side of Fenuafala.",
         "Island reference. The survey does not locate each excavation or assign a quantity.",
         "fakaofo36.pdf", 25, "HAM2006-077 · p. 17 · Fig. 8", 4031109, "tk1.json", 257728,
         "Motu 4 on the survey map. Compare Fenua fala in Appendix 6.", page("survey36.pdf",42))
    site("TKS-3", "Fakaofo", "Fale · surrounding boulder tracts", "Reported by 1993", "Coral rubble",
         "NIWA cites McLean on local sources northwest of the conglomerate and southeast of the motu for gabions.",
         "Grouped around Fale. The separate Akau Loa supply is unplaced. Original 1993 report still needed.",
         "fakaofo36.pdf", 25, "HAM2006-077 · pp. 16–17 · McLean citation", 4031117, "tk1.json", 257729,
         "The polygon says Afua. Survey map 1 and the Fale gazetteer point agree on this island, distinct from 2 and 3.", page("survey36.pdf",42))
    site("TKS-4", "Nukunonu", "Nukunonu · village ocean front", "Past removal reported in 2005", s,
         "NIWA attributes increased exposure on the village frontage partly to earlier removal.",
         "The team saw no active removal on this walkover. A different gabion source at Te Kama–Te Puka is unplaced.",
         "nukunonu36.pdf", 25, "HAM2006-078 · pp. 17, 43 · Fig. 5", 7522181, "tk0.json", 11628,
         "NN2 is a locality control only. The coarse outline spans much of the atoll.", page("survey36.pdf",55),
         "NN2 Nukunonu 2 9 11.835; 171 51.142")
    site("TFA-1", "Îles Éparses", "Juan de Nova · interior deposits", "Historical · 20th century", "Phosphate / Guano",
         "Guano-derived phosphate accumulated in interior depressions. TAAF describes extraction and treatment.",
         "The account gives 1900–1968 for guano and 1972 for mining. The workers’ departure in 1975 is separate.",
         "taaf36.pdf", 30, "TAAF · pp. 30, 32–33", 1024028, "nova0.json", 22206,
         "Island reference. TAAF’s 17°03′ S, 42°43′ E is rounded to minutes.", page("taaf36.pdf",33))
    site("TFA-2", "Glorieuses", "Île du Lys · guano workings", "Caltaux account ends 1907", "Guano",
         "TAAF places Caltaux’s guano extraction on Île du Lys.",
         "The copra plantation was on Grande Glorieuse. No individual dig coordinates or later output assigned.",
         "taaf36.pdf", 29, "TAAF · pp. 28–29 · Caltaux", 1024034, "lys1.json", 87600,
         "Ile du Lise in the island layer. Compare the TAAF account and the GeoNames island label.", page("taaf36.pdf",27))
    return rows


def register(put, links, table):
    rows = extract()
    links.update({str(DIR/f).replace("\\","/"):url for f,url in URLS.items()})
    for i, row in enumerate(rows):
        src = row["site"].split("-")[0]
        tk = src == "TKS"
        a, _, b = row["material"].partition(" / ")
        put(row["site"], src, row["longitude"], row["latitude"],
            "Tokelau" if tk else "French Southern Territories", row["area"], row["name"],
            row["period"], a, b, "Coastal extraction" if tk else "Historical extraction",
            row["url"], row["material"], file="field36/"+row["file"], locator=row["locator"], coast36=i)
    table("Vugg-Island-workings.csv", rows)
    return rows
