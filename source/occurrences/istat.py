"""Compare every quarry interior marker with Istat 1 January 2026 detailed municipalities."""
from pathlib import Path
import csv
from hashlib import sha256
import pyogrio
from pyproj import Transformer
import shapely as sh

SOURCE="https://www.istat.it/storage/cartografia/confini_amministrativi/non_generalizzati/2026/Limiti01012026.zip"
HASH="a9075f8d839dcb2b409099703da7bdd37cc214f8967fa7372b32305875ad046f"
FILE="Com01012026/Com01012026_WGS84.shp"
def compare(sites,changes):
    src=Path("shore35/Limiti.zip")
    assert sha256(src.read_bytes()).hexdigest()==HASH
    meta,_,wkbs,values=pyogrio.raw.read('/vsizip/'+src.resolve().as_posix()+'/'+FILE,encoding="UTF-8",columns=['COD_REG','PRO_COM_T','COMUNE'])
    assert meta["crs"]=="EPSG:32632"
    fields=dict(zip(meta["fields"],values))
    polys=sh.from_wkb(wkbs)
    assert sum(fields["COD_REG"]==3)==1502
    tree=sh.STRtree(polys)
    forward=Transformer.from_crs(4326,32632,always_xy=True)
    from lombardy import geometries
    quarry=geometries()
    out=[]
    for s in sites:
        if not s["site"]:continue
        p=sh.Point(*forward.transform(float(s["longitude"]),float(s["latitude"])))
        hits=tree.query(p,predicate="within")
        code=name=distance=""
        if len(hits)==1:
            j=hits[0]
            code=fields["PRO_COM_T"][j]
            name=fields["COMUNE"][j]
            distance=round(sh.distance(p,polys[j].boundary),1)
        f=quarry[int(s["objectid"])][1]
        pieces=[]
        for j in tree.query(f,predicate="intersects"):
            area=f.intersection(polys[j]).area
            if area>.01:
                pieces.append((fields["PRO_COM_T"][j],fields["COMUNE"][j],area))
        out.append(dict(site=s["site"],objectid=s["objectid"],mapped_m2=round(f.area,2),
            municipalities=" | ".join(f"{k} {label} {a:.2f}" for k,label,a in sorted(pieces)),
            covered_pct=round(100*sum(a for _,_,a in pieces)/f.area,4),world=changes.get(s["site"],"IT"),hits=len(hits),
            region=int(fields["COD_REG"][hits[0]]) if name else "",municipality=code,name=name,edge_m=distance,layer=FILE,sha256=HASH,source=SOURCE))
    return out

if __name__=="__main__":
    from collections import Counter
    def get(file):
        with open("../../Vugg-"+file+".csv",encoding="utf-8-sig",newline="") as f:return list(csv.DictReader(f))
    rows=compare(get("Lombardy-quarries"),{r["id"]:r["point_code"] for r in get("point-review")})
    print(Counter(r["hits"] for r in rows),[(r["site"],r["name"],r["edge_m"])for r in rows if r["world"]!="IT" or r["region"]!=3][:20])
    with open("../../Vugg-Lombardy-municipal.csv","w",encoding="utf-8-sig",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
