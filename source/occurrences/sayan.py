"""Two separate Russian quartz studies. Preserve the disagreements within each paper."""
import ctypes
from pathlib import Path
import itertools
import re

import pypdfium2 as pdf
from pyproj import Geod

from island_histories import DIR, URLS, digest, page, read

Z = "zun36.pdf"
K = "kul36.pdf"


def positions():
    # The MRDS name is a candidate only. Never move the record or make a
    # new point using the lode compilation or the dissertation.
    line, = [s for s in Path("literature/nea/lode_deposits.txt").read_bytes().decode("latin1").splitlines()
             if s.startswith("N\t47\t13\tZun-Kholba\t")]
    fields = line.split("\t")
    assert fields[4:9:2] == ["52 08 N", "101 14 E", "Au"]
    assert "Зун-Холба 52.15 сш 101.04 вд" in read("asia36.pdf",156)[0]
    assert "1986" in (DIR/"gold36.html").read_text("utf8")
    assert "Mining of the deposit began in 1992" in read(Z,3)[0]
    pts = [("MRDS 10304328 · Zun-Kholbin",100.63298,51.94777,"https://mrdata.usgs.gov/mrds/show-mrds.php?dep_id=10304328"),
           ("OFR 03-220 · N-47-13",float(fields[7]),float(fields[5]),"https://pubs.usgs.gov/of/2003/of03-220/DATABASE/lode_deposits.txt"),
           ("Yakubchuk · p. 156",101.04,52.15,page("asia36.pdf",156))]
    earth = Geod(ellps="WGS84")
    return [dict(first=a,lon1=x,lat1=y,second=b,lon2=u,lat2=v,distance_km=round(earth.inv(x,y,u,v)[2]/1000,2),
                 first_url=url,second_url=other,decision="Hold identity and location. No samples placed.")
            for (a,x,y,url),(b,u,v,other) in itertools.combinations(pts,2)]


def fluids():
    p, t, q, pp = read(Z,5,21,22,25)
    assert "Linkam THMSG" in p and "1490 m level" in t and "only 15 inclusions" in t
    assert "168 to 280" in q and "388 °C" in pp
    data = t.split("P, kbar °C ")[1].split(" The studied")[0]
    rows = []
    for group, section in zip(("High","Low"),re.split("[A-Za-z]+‐Temperature FI ",data)[1:],strict=True):
        for line in re.split(r" (?=\d+ Zkhl)",section):
            i, sample, *values = line.replace("−","-").replace("‐","-").split()
            i = int(i)
            assert i == len(rows)+1
            te, ice, th, sal, pressure = ([None] if i == 9 else [])+list(map(float,values))+([None] if group=="Low" else [])
            assert -39 < te < -36 if te is not None else i == 9
            assert -7 < ice < 0 and 160 < th < 350
            rows.append(dict(number=i,sample=sample,mode=group,host="Grey quartz",level_m=1490,
                eutectic_C=te,ice_C=ice,homogenization_C=int(th),NaCl_eq_wt_pct=sal,
                calculated_kbar=pressure,method="Linkam THMSG-600 · cryometry and thermometry",
                locator=f"Damdinov et al. · Table 6 · {i}",url=page(Z,21),sha256=digest(Z)))
    assert len(rows)==15
    return rows


def bars():
    # Filled rectangles only. Stroked paths around the same bars would double count.
    labels = read(Z,14)[0].split("Deposition Sequence ")[1].split(" 5.3.")[0]
    names = re.findall(r"(?:Globular pyrite|Native bismuth|Native gold|\S+)",labels)
    assert len(names)==19 and names[8]=="Миллерит"
    with pdf.PdfDocument(DIR/Z) as doc:
        sheet = doc[13]
        boxes = []
        for obj in sheet.get_objects(filter=[pdf.raw.FPDF_PAGEOBJ_PATH]):
            x,y,r,u = obj.get_bounds()
            if not (24 < r-x < 270 and u-y>2 and 280<y<655):
                continue
            fill = ctypes.c_int()
            stroke = ctypes.c_int()
            assert pdf.raw.FPDFPath_GetDrawMode(obj,ctypes.byref(fill),ctypes.byref(stroke))
            if fill.value:
                boxes.append(tuple(round(v,2) for v in (x,y,r,u)))
    rows = []
    for x,y,r,u in sorted(boxes,key=lambda v:(-v[1],v[0])):
        i = round((647-(y+u)/2)/20)
        assert 0<=i<19 and abs(647-i*20-(y+u)/2)<7
        rows.append(dict(row=i+1,printed=names[i],mineral="Millerite" if i==8 else names[i],
            stage="Pre-ore" if x<270 else "Ore",left_pt=x,bottom_pt=y,right_pt=r,top_pt=u,
            locator="Table 2 · PDF points from lower left",url=page(Z,14),sha256=digest(Z)))
    assert len(rows)==23 and len({v["row"] for v in rows})==19
    return rows


def kultuma():
    a,b,c,d = read(K,37,38,39,40)
    assert "22–22.3" in a and "2000–2400 bar" in c and "1650 to 1700 bar" in c
    assert "1000–1200 bar" in c and "1060-1200 bar" in d and "245–260" in d
    # Header spans 4/3/3/2/2 verified on the rendered page and by column centres.
    samples = b.split("Sample ")[1].split(" Min. Ass.")[0].split()
    assert samples == ["Od-5-101","Km-2-235","Od-2-50.5","Km-2-195","Km-3-414"]
    spans = [0]*4+[1]*3+[2]*3+[3]*2+[4]*2
    stage = ["Retrograde skarn","Potassic · Kultuma","Potassic · Ochunogda","Propylitic","Propylitic"]
    cols = re.findall(r"(\w+), (pr|ps)",b.split("FI type ")[1].split(" Thom,")[0])
    temp = b.split("Thom, ◦C ")[1].split(" Pressure")[0].split()
    pbar = b.split("Pressure (bar) ")[1].split(" Gaseous")[0].split()
    solid = b.split("Solid phase ")[1].split(" Note:")[0].split()
    gases = ["CO2 + CH4 + N2","CO2","CH4 + N2","CO2","CO2","CO2","-","CO2","-",
             "CO2 ± N2 ± CH4","CO2 ± N2 ± CH4 ± C2H6","CO2 + CH4","CO2 ± N2","CO2 ± N2"]
    assert " ".join(gases) == b.split("Gaseous phase ")[1].split(" Solid phase")[0]
    pressures = {5:"2000–2400",8:"1650–1700",11:"1000–1200",13:"1060–1200"}
    comments = [
        "§4.10 reports gas at 20–30 vol%.",
        "§4.10 mentions methane and nitrogen near the VC description. Keep the table assignments. This is a low-temperature phase transition.",
        "The carbonate is probably calcite. Prose gas attribution is ambiguous between M and VC.",
        "A thin liquid rim disappears on heating.",
        "§4.11 also mentions minor nitrogen. CO₂ homogenizes at 31.3–31.6 °C. The table reports the higher aqueous transition.",
        "Shares cracks with M. Boiling is a proposed interpretation.",
        "Cubic crystal. Chloride is probable.",
        "CO₂ homogenizes at 24.8–25 °C, before complete homogenization.",
        "Single inclusion. Raman identifies titanite, likely foreign to the inclusion.",
        "Prose names nitrogen and methane. Table signs retained.",
        "§4.12 calls this VC. Table gives VLC. CO₂ homogenizes at 26.2–29.6 °C.",
        "Nahcolite is tentative.",
        "Prose gives 245–260 °C for complete homogenization and 23.9–26.2 °C for CO₂. The table extends to 270 °C.",
        "Prose reports traces of nitrogen. Chloride is tentative."]
    rows = []
    for i,(j,(typ,kind),th,p,g,s,note) in enumerate(zip(spans,cols,temp,pbar,gases,solid,comments,strict=True),1):
        if i in pressures:
            assert [float(x)*1000 for x in p.split("–")] == list(map(int,pressures[i].split("–")))
        else:
            assert p=="-"
        rows.append(dict(column=i,sample=samples[j],host="Quartz",assemblage=stage[j],type=typ,
            origin="Primary" if kind=="pr" else "Pseudosecondary",gas=g,solid=s,Th_C=th,
            printed_bar=p,prose_bar=pressures.get(i,""),note=note,
            method="Microthermometry and Raman · summary",locator=f"Redin et al. · Table 3 · data column {i}",
            url=page(K,38),context=page(K,37 if i in [2,3] else 40 if i>=12 else 39),sha256=digest(K)))
    return rows


def register(table):
    data = dict(pairs=positions(), readings=fluids(), bars=bars(), groups=kultuma())
    for key,name in zip(data,["positions","fluids","bars","Kultuma"],strict=True):
        table("Vugg-Sayan-"+name+".csv", data[key])
    return dict(data, operator=URLS["gold36.html"], mine=page(Z,5), prose=page(Z,13))
