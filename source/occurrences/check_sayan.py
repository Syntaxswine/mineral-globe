"""Check published geography, chart marks and chemistry against separate readings."""
from collections import Counter
from pathlib import Path
from hashlib import sha256

ROOT = Path(__file__).resolve().parents[2]


def verify(data, rows, table, manifest, original):
    def compare(name, values):
        f = "Vugg-"+name+".csv"
        assert sha256((ROOT/f).read_bytes()).hexdigest() == manifest["audits"][f]
        assert table(f) == [{k:"" if v is None else str(v) for k,v in r.items()} for r in values]
    sites = data["island36"]
    study = data["sayan"]
    compare("Island-workings",sites)
    assert [t["site"] for t in sites]==["TKS-1","TKS-2","TKS-3","TKS-4","TFA-1","TFA-2"]
    assert [t["outside_m"] for t in sites]==[0,0,0,257,0,0]
    assert [t["island_id"] for t in sites]==[257727,257728,257729,11628,22206,87600]
    for i,t in enumerate(sites):
        k = t["site"]
        r = rows[k]
        assert r[:4]==[t["longitude"],t["latitude"],t["name"],"Tokelau" if i<4 else "French Southern Territories"]
        assert " / ".join(filter(None,r[4:6]))==t["material"]
        assert data["regional"][k]["coast36"]==i and data["pointChanges"][k]==""
    assert rows["10304328"][:3]==[100.63298,51.94777,"Zun-Kholbin"]
    assert [r["distance_km"] for r in study["pairs"]]==[46.08,35.86,13.37]
    compare("Sayan-positions",study["pairs"])
    bars = study["bars"]
    compare("Sayan-bars",bars)
    assert len(bars)==23 and len({t["mineral"] for t in bars})==19
    assert {t["mineral"] for t in bars if t["stage"]=="Pre-ore"}=={
        "Globular pyrite","Pyrrhotite","Arsenopyrite","Chalcopyrite","Sphalerite"}
    assert {t["mineral"] for t in bars if t["left_pt"]>440}=={
        "Native bismuth","Hessite","Vikingite","Tetradymite"}
    r = study["readings"]
    compare("Sayan-fluids",r)
    assert [t["sample"][-2:] for t in r]=="22 22 20 22 20 22 21 20 20 22 20 20 20 20 22".split()
    assert [t["homogenization_C"] for t in r]==[340,325,307,305,275,268,248,240,235,225,208,207,185,182,168]
    assert [t["eutectic_C"] for t in r]==[-37,-37,-37,-38,-38,-37,-38,-38,None,-38,-37,-37,-37,-37,-37]
    assert [t["ice_C"] for t in r]==[-5,-3.8,-1.4,-3.6,-3.5,-1.3,-6,-.6,-3.4,-3.4,-.5,-2.8,-1.5,-3.5,-1.5]
    assert [t["NaCl_eq_wt_pct"] for t in r]==[7.9,6.2,2.4,5.9,5.7,2.2,9.2,1.1,5.6,5.6,.9,4.7,2.6,5.7,2.6]
    assert [t["calculated_kbar"] for t in r]==[.57,.71,.87,.95]+[None]*11
    k = study["groups"]
    compare("Sayan-Kultuma",k)
    assert Counter(t["sample"] for t in k)=={"Od-5-101":4,"Km-2-235":3,"Od-2-50.5":3,"Km-2-195":2,"Km-3-414":2}
    assert [t["column"] for t in k if t["prose_bar"]]==[5,8,11,13]
    assert [t["column"] for t in k if t["gas"]=="-"]==[7,9]
    assert [t["column"] for t in k if t["solid"]!="-"]==[3,7,9,12,14]
    assert k[12]["Th_C"]=="245–270" and "245–260" in k[12]["note"]
    if original:
        import island_histories as h, sayan
        sources = {a["file"]:a for a in table("Vugg-regional-sources.csv")}
        for f,url in h.URLS.items():
            a=sources["field36/"+f]
            assert a["input_or_query"]==url and a["sha256"]==h.digest(f)
        assert sites==h.extract() and study==sayan.register(lambda *a: None)
        # Cross-check visually read Table 3 columns with the individual text boxes.
        import pypdfium2 as pdf
        with pdf.PdfDocument(h.DIR/"kul36.pdf") as doc:
            sheet=doc[37]
            text=sheet.get_textpage()
            centers=[127,175,223,271,315,359,403,448,491,546,616,678,729,781]
            for pos,t in zip(centers,k,strict=True):
                type_text=text.get_text_bounded(pos-20,437,pos+20,449)
                assert t["type"]+", "+("pr" if t["origin"]=="Primary" else "ps") in type_text,type_text
    print("Verified 6 island references, 3 coordinate comparisons, 15 inclusions, 23 bars and 14 Raman groups.")
