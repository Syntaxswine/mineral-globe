"""Independent checks on published decisions and source comparison on request."""
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]

def verify(data,rows,table,manifest,original):
    def get(k):
        name="Vugg-"+k+".csv"
        assert sha256((ROOT/name).read_bytes()).hexdigest()==manifest["audits"][name]
        return table(name)
    def strings(r):
        return {k:"" if v is None else str(v) for k,v in r.items()}
    feats=get("Lombardy-features")
    sites=get("Lombardy-quarries")
    assert len(feats)==len({t["objectid"] for t in feats})==5737
    assert len(sites)==len({t["cava"] for t in sites})==3317
    assert Counter(t["decision"] for t in sites)=={"Working theme":3074,"Archived working only":160,"No working theme":83}
    assert sum(bool(s["caution"]) for s in sites)==168
    assert sum(int(f["noding_changes_area"]) for f in feats)==9
    assert sum(int(s["lake_rows"]) for s in sites)==31
    assert len([s for s in sites if int(s["lake_rows"])])==26
    assert sum(t["layer"]=="7" and float(t["second_encoding_delta_m"])<.1 for t in feats)==31
    groups=defaultdict(list)
    shared=defaultdict(set)
    for f in feats:
        groups[f["cava"]].append(f)
        shared[f["geometry_sha256"]].add(f["cava"])
    assert len(shared)==4074 and sum(len(v)>1 for v in shared.values())==41
    assert {s["site"] for s in sites if s["site"]}=={k for k in rows if k.startswith("LOM-")}
    for s in sites:
        parts=groups[s["cava"]]
        assert len(parts)==int(s["polygons"])
        assert {r["site"] for r in parts}=={s["site"]}
        assert set(s["equal_geometry_cava"].split())==set().union(*(shared[f["geometry_sha256"]] for f in parts))-{s["cava"]}
        chosen=[r for r in parts if r["chosen"]=="1"]
        if not s["site"]:
            assert not chosen and {x["theme"][:3] for x in parts}<={"ATE","AUT"}
            continue
        anchor,=chosen
        assert anchor["objectid"]==s["objectid"] and anchor["theme"][:3] in {"ATT","CES","PUB","FAL","ULT","REC","LAG"}
        k=s["site"]
        assert rows[k][:2]==[float(s["longitude"]),float(s["latitude"])]
        assert rows[k][3:5]==["Italy",s["search"]]
        meta=data["regional"][k]
        assert meta["file"]==anchor["file"] and meta["url"]==anchor["url"] and meta["raw"]==s["material"]
        flags=meta["lom"]
        assert flags[:4]==[s[x] for x in ("status","start_class","caution","equal_geometry_cava")]
        assert len(flags[6])==len(parts)
        for a,r in zip(flags[6],parts):
            assert a[:5]==[int(r["layer"]),int(r["objectid"]),r["theme"].split(" ")[0],round(float(r["area_m2"]),1),r["archive_utc"]]
            assert a[5].startswith("M") and a[5].endswith("Z")
    municipal=get("Lombardy-municipal")
    assert len(municipal)==3234 and all(r["hits"]=="1" and float(r["covered_pct"])==100 for r in municipal)
    assert sum("|" in r["municipalities"] for r in municipal)==551
    assert {r["site"]:r["name"] for r in municipal if r["world"]=="CH"}=={
        "LOM-1097":"Saltrio","LOM-1598":"Saltrio","LOM-1522":"Madesimo"}
    assert [r["site"] for r in municipal if r["region"]!="3"]==["LOM-4071"]
    for r in municipal:
        k=r["site"]
        assert r["world"]==data["pointChanges"].get(k,"IT")
        assert data["regional"][k]["place35"]==[r[f] for f in ("name","municipalities","edge_m","world")]
    c=get("Cocos-controls")
    w=get("Cocos-reserves")
    assert len(c)==6 and max(float(r["omitted_residual_m"]) for r in c)==7.4
    assert len(w)==3 and len({(v["longitude"],v["latitude"])for v in w})==2 and len({v["photo"]for v in w})==1
    assert [k for k in rows if k.startswith("CKI-")]==["CKI-9"]
    assert rows["CKI-9"][:2]==[96.8886,-12.1092] and data["pointChanges"]["CKI-9"]==""
    assert rows["CKI-9"][3:5]==["Cocos (Keeling) Islands","Sand"]
    study=data["gorno"]
    for k in ("values","stages","bands"):
        assert get("Gorno-"+k)==[strings(r) for r in study[k]]
    a=study["values"]
    assert len(a)==len({r["sign"] for r in a})==111 and len({r["block"] for r in a})==41
    assert Counter(r["host"]for r in a)=={"Sphalerite":65,"Fluorite":46}
    assert [r["row"]for r in a if not r["table_A1"]]==[89,90,91]
    assert len(study["stages"])==8 and len(study["bands"])==9
    if original:
        import openpyxl, cocos, lombardy, gorno, istat
        assert list(map(strings,istat.compare(sites,data["pointChanges"])))==municipal
        assert study==gorno.rows()
        wb=openpyxl.load_workbook("shore35/mmc1.xlsx",data_only=True)
        ws=wb["Table A3"]
        for i,r in enumerate(a,7):
            assert i==r["row"]
            header=next(j for j in range(i,6,-1) if ws["A"+str(j)].value)
            assert header==r["block"]
            assert [v.value for v in ws[header][:4]]==[r[k]for k in ("sample","area","chip","fia")]
            assert [v.value for v in ws[i][4:17]]==[r["host"][:2]]+[r[k]for k in
                ("domain","inclusion","sign","freeze_C","te_C","hh_C","ice_C","salinity","th_C","size_um","deltaV","shape")]
            x=-r["ice_C"]
            assert round(x*(1.78+x*(-.0442+.000557*x)),9)==r["binary_test"]
        wb.close()
        west,controls,info=cocos.review()
        assert list(map(strings,west))==w and list(map(strings,controls))==c
        assert info==data["regional"]["CKI-9"]["cki"]
        source=table("Vugg-regional-sources.csv")
        files={r["file"]:r for r in source if r["file"].startswith("shore35/")}
        assert len(files)==58
        for k,v in files.items():
            assert sha256(Path(k).read_bytes()).hexdigest()==v["sha256"]
        features,quarries,plans=lombardy.compile_rows()
        assert list(map(strings,features))==feats and list(map(strings,quarries))==sites
        assert all(data["regional"][k]["lom"][4:]==plan for k,plan in plans.items())
    print("Checked Lombardy quarry IDs and plans, Turtle Beach controls and Gorno inclusion cells.")
