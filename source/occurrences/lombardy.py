"""Regione Lombardia, Catasto cave. Keep an evidence row for every layer member.
One marker per CAVA with a working theme. Geometry calculations in UTM 32N.
"""
import json
from collections import Counter, defaultdict
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path

import shapely as sh
from pyproj import Transformer

ROOT = Path("shore35")
SERVICE = "https://www.cartografia.servizirl.it/arcgis4/rest/services/CATMC/Cave_Miniere_Read/MapServer"
REGISTER = "https://geodati.gov.it/geoportale/visualizzazione-metadati/scheda-metadati?metadataid=r_lombar:c3967615-07dc-4dc2-9048-e0756084234c"
CREDIT = "Regione Lombardia · Catasto cave · CC BY 4.0"
PROOF = "https://www.cartografia.servizirl.it/arcgis4/rest/services/CATMC/Cave_Miniere_Read/MapServer/7/query?where=1%3D1&outFields=OBJECTID%2CCAVA&returnGeometry=true&outSR=4326&orderByFields=OBJECTID&f=geojson"
COUNTS = [539,3952,361,18,95,17,222,31,11,0,3,488]
TOPICS = "ATT CES AUT ULT ATE FAL REC LAG PUB SOS XXX".split()
# Use the most direct working evidence, then the largest matching part.
ORDER = "ATT CES PUB ULT FAL LAG REC".split()
MATERIAL = dict(line.split("=") for line in """Sabbia e ghiaia=Sand and gravel
Calcare (anche dolomitico)=Limestone (including dolomitic)
Dolomia in roccia=Dolostone
Serpentina=Serpentina
Argilla=Clay
Pietrisco=Crushed stone
Terre coloranti=Earth pigments
Quarzo e quarzite=Quartz and quartzite
Granito=Granite
Porfido=Porphyry
Gesso=Gypsum
Marmo bianco=White marble
Marmo colorato=Coloured marble
Pietra ollare=Soapstone
Sabbie silicee=Silica sand
Ardesia in lastre=Slate slabs
Arenaria=Sandstone
Brecce e puddinghe=Breccia and conglomerate
Torba=Peat""".splitlines())

def sources():
    yield "reg.html", REGISTER
    yield "lombardy.json", SERVICE+"?f=json"
    yield "lakes4326.json", PROOF
    for i,n in enumerate(COUNTS):
        b = f"{SERVICE}/{i}"
        yield f"l{i}.json", b+"?f=json"
        q = b+"/query?where=1%3D1"
        yield f"n{i}.json", q+"&returnCountOnly=true&f=json"
        yield f"ids{i}.json", q+"&returnIdsOnly=true&f=json"
        for offset in range(0,max(1,n),1000):
            yield f"p{i}-{offset}.json", q+"&outFields=*&returnGeometry=true&orderByFields=OBJECTID&resultOffset="+str(offset)+"&resultRecordCount=1000&f=json"

def read(f):
    return json.loads((ROOT/f).read_bytes())

def geometries():
    reg=(ROOT/"reg.html").read_text("utf8")
    assert "creativecommons.org/licenses/by/4.0" in reg and SERVICE in reg
    titles=read("lombardy.json")["layers"]
    verify={f["properties"]["OBJECTID"]: f for f in read("lakes4326.json")["features"]}
    to_grid=Transformer.from_crs(4326,32632,always_xy=True)
    duplicates=defaultdict(list)
    objects={}
    for i,n in enumerate(COUNTS):
        layer=read(f"l{i}.json")
        assert layer["id"]==i and layer["name"]==titles[i]["name"]
        assert layer["geometryType"]=="esriGeometryPolygon"
        ids=sorted(read(f"ids{i}.json")["objectIds"] or [])
        assert len(ids)==len(set(ids))==read(f"n{i}.json")["count"]==n
        for off in range(0,max(n,1),1000):
            file=f"shore35/p{i}-{off}.json"
            page=json.loads(Path(file).read_bytes())
            assert page["spatialReference"]["wkid"]==32632
            assert [f["attributes"]["OBJECTID"] for f in page["features"]]==ids[off:off+1000]
            for idx,f in enumerate(page["features"],1):
                a=f["attributes"]
                oid=a["OBJECTID"]
                cava=int(a["CAVA"])
                assert cava==a["CAVA"] and oid not in objects
                t=(a["TEMA"] or "").split(" ")[0]
                assert i==11 or TOPICS[i]==t
                assert (i==11)==bool(a["STORICIZZATA"])
                rings=f["geometry"]["rings"]
                assert all(r[0]==r[-1] for r in rings)
                lines=sh.MultiLineString(rings)
                base=sh.build_area(lines)
                p=base if base.is_valid and abs(base.area-a['SHAPE.AREA'])<0.01 else sh.build_area(sh.unary_union(lines))
                assert not p.is_empty and p.is_valid and abs(p.area-a["SHAPE.AREA"])<0.01
                key=sha256(sh.normalize(p).wkb).hexdigest()
                duplicates[key].append(oid)
                distance=""
                if i==7:
                    other=verify.pop(oid)
                    assert other["properties"]["CAVA"]==cava
                    g=sh.transform(sh.geometry.shape(other["geometry"]),to_grid.transform,interleaved=False)
                    distance=round(sh.hausdorff_distance(p,g),4)
                    assert distance < 0.1
                archived=a["DATA_STORIC"]
                label=(datetime.fromtimestamp(archived/1000,timezone.utc).date().isoformat() if archived else "")
                r=dict(cava=cava,province=a["PROV"] or "",sigla=a["SIGLA"] or "",status=a["STATO"],
                    raw_material=a["MAT_ESTRATTO"] or "",sector=a["SETT_MERCEOLOGICO"] or "",
                    start_class=a["ANNO_INIZIO_ATTIVITA"] or "",layer=i,objectid=oid,theme=a["TEMA"] or "",
                    archive_utc=label,area_m2=a["SHAPE.AREA"],geometry_sha256=key,
                    noding_changes_area=int(abs(base.area-p.area)>1),second_encoding_delta_m=distance,
                    file=file,row=idx,url=f"{SERVICE}/{i}/query?objectIds={oid}&outFields=*&f=pjson")
                objects[oid]=(r,p,t)
    assert not verify
    for r,p,t in objects.values():
        r["equal_geometry_oids"]=" ".join(str(x) for x in duplicates[r["geometry_sha256"]] if x!=r["objectid"])
    return objects

def sketch(items,point):
    """North up. Simplification is only for the inset. Store metres per 100 pixels."""
    x,y,u,v=sh.total_bounds([p for _,p,_ in items])
    scale=min(296/(u-x),176/(v-y))
    def xy(a,b):
        return [round(160+(a-(x+u)/2)*scale,1),round(100-(b-(y+v)/2)*scale,1)]
    marks=[]
    for r,p,t in items:
        g=sh.simplify(p,0.55/scale,preserve_topology=True)
        path="".join("M"+" ".join(f"{a:g},{b:g}" for a,b in (xy(*pt) for pt in ring.coords[:-1]))+"Z"
                     for part in sh.get_parts(g) for ring in sh.get_rings(part))
        marks.append([r["layer"],r["objectid"],t,round(p.area,1),r["archive_utc"],path])
    return [xy(point.x,point.y),round(100/scale,1),marks]

def compile_rows():
    back=Transformer.from_crs(32632,4326,always_xy=True)
    grid=Transformer.from_crs(4326,32632,always_xy=True)
    groups=defaultdict(list)
    for item in geometries().values():
        groups[item[0]["cava"]].append(item)
    assert len(groups)==3317
    peers=defaultdict(set)
    for key,items in groups.items():
        for r,p,t in items:peers[r["geometry_sha256"]].add(key)
    features,sites,plans=[],[],{}
    for key,items in sorted(groups.items()):
        for field in ("sigla","province","status","raw_material","start_class"):
            assert len({r[field] for r,p,t in items})==1
        choices=[item for item in items if item[2] in ORDER]
        first=items[0][0]
        state=first["status"]
        material=first["raw_material"]
        plain=", ".join(MATERIAL[t] for t in material.split(" , ") if t not in ("","Altro"))
        history=bool(choices and all(r["layer"]==11 for r,p,t in choices))
        mismatch=any((r["layer"],state) in ((0,"Cessata"),(1,"Attiva")) for r,p,t in items)
        code=f"LOM-{key}" if choices else ""
        tag="No working theme" if not choices else "Archived working only" if history else "Working theme"
        why="Layer and status disagree" if mismatch else ""
        pick=lon=lat=""
        if choices:
            def rank(item):
                r,p,t=item
                return (r["layer"]==11,ORDER.index(t),-p.area,r["objectid"])
            row,geom,topic=min(choices,key=rank)
            pick=row["objectid"]
            pt=sh.point_on_surface(max(sh.get_parts(geom),key=lambda p:p.area))
            lon,lat=[round(c,6) for c in back.transform(pt.x,pt.y)]
            assert 8<lon<11.6 and 44.5<lat<46.8
            assert geom.contains(sh.Point(*grid.transform(lon,lat)))
            plans[code]=sketch(items,pt)
        for r,p,t in items:
            r.update(site=code,chosen=int(pick==r["objectid"]),decision=tag)
            features.append(r)
        shared=sorted(set().union(*(peers[r["geometry_sha256"]] for r,p,t in items))-{key})
        sites.append(dict(equal_geometry_cava=" ".join(map(str,shared)),cava=key,site=code,sigla=first["sigla"],province=first["province"],status=state,
            material=material,search=plain,start_class=first["start_class"],decision=tag,caution=why,
            polygons=len(items),lake_rows=sum(r["layer"]==7 for r,p,t in items),
            archived=sum(r["layer"]==11 for r,p,t in items),objectid=pick,longitude=lon,latitude=lat,
            credit=CREDIT))
    return features,sites,plans

def register(put,links,table):
    links.update(("shore35/"+k,v) for k,v in sources())
    features,sites,plans=compile_rows()
    table("Vugg-Lombardy-features.csv",features)
    table("Vugg-Lombardy-quarries.csv",sites)
    index={r["objectid"]:r for r in features}
    for s in sites:
        code=s["site"]
        if not code: continue
        r=index[s["objectid"]]
        short=s["sigla"] or "Quarry"
        status="Archived quarry" if r["layer"]==11 else "Quarry status disputed" if s["caution"] else (
            "Listed closed" if s["status"]=="Cessata" else "Listed active")
        put(code,"LOM",s["longitude"],s["latitude"],"Italy",
            ", ".join(filter(None,[s["province"].title(),"Lombardy"])),f"{short} · CAVA {s['cava']}",
            status,s["search"],"","",r["url"],s["material"],file=r["file"],
            locator=f"Regione Lombardia · Catasto cave · layer {r['layer']} · OBJECTID {r['objectid']}",
            lom=[s["status"],s["start_class"],s["caution"],s["equal_geometry_cava"],*plans[code]])
