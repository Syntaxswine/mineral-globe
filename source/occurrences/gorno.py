"""Giorno et al. (2025), doi:10.1016/j.oregeorev.2025.106737.
Preserve block headers and unassigned phase data. No default recipe salt basis.
"""
from pathlib import Path
from collections import Counter
from hashlib import sha256
import openpyxl

BOOK="https://ars.els-cdn.com/content/image/1-s2.0-S0169136825002975-mmc1.xlsx"
PAPER="https://air.unimi.it/bitstream/2434/1175395/2/2025%20Giorno%20et%20al%20-%20Gorno-compressed.pdf"
METHODS="https://ars.els-cdn.com/content/image/1-s2.0-S0169136825002975-mmc2.pdf"
CHECK="https://publications.iodp.org/proceedings/376/102/376_102.html"
FILES={
 "mmc1.xlsx":(BOOK,"7c8b1b235c4066ce8db1496849ac6c48bb4bc6d830d495a12d55624a34696af7"),
 "mmc2.pdf":(METHODS,"8909ef68b25380a9e7d8ed340417e9c0f0f72ab30d6858130d0729a19572aeab"),
 "gorno.pdf":(PAPER,"35e937731fb3d7349b490cafe09c94a61398060607f6971c8bfa618bbe1da52a"),
}

def rows():
    for f,(_,h) in FILES.items():
        assert sha256((Path("shore35")/f).read_bytes()).hexdigest()==h
    wb=openpyxl.load_workbook("shore35/mmc1.xlsx",read_only=True,data_only=True)
    a1=list(wb["Table A1"].values)
    a3=list(wb["Table A3"].values)
    wb.close()
    assert a3[5][7:14]==("Sign","Tfreeze","Te","Tm,hh","Tm, ice","Salinity","Th")
    assert "primary (p)" in a3[119][0] and "Sp= sphalerite" in a3[120][0]
    assert not any(r[7] for r in a3[117:])
    samples={r[0]:(n,r) for n,r in enumerate(a1,1) if r[8]=="✓"}
    assert len(samples)==9
    values=[]
    for n,r in enumerate(a3[6:117],7):
        if r[0]:
            sample,area,chip,fia=r[:4]
            header=n
        else:
            assert not any(r[:4])
        phase,domain,num,sign,freeze,te,hh,ice,salt,th,size,dv,shape=r[4:17]
        assert sign.startswith(sample.split()[0].lower()) and sign.endswith("_"+str(num))
        assert domain in ("p","s","uc","isoc","pr")
        if sample=="AC37A (2)":
            assert 89<=n<=91 and sample not in samples
            match=coords=""
        else:
            match,src=samples[sample]
            assert src[1]==area
            coords=src[4]
        # A numerical comparison only. Never use this to choose an author's model.
        x=-ice
        trial=1.78*x-0.0442*x*x+0.000557*x**3
        values.append(dict(row=n,block=header,sample=sample,area=area,chip=chip,fia=fia,
            host={"Sp":"Sphalerite","Fl":"Fluorite"}[phase],domain=domain,inclusion=num,sign=sign,
            freeze_C=freeze,te_C=te,hh_C=hh,ice_C=ice,salinity=salt,th_C=th,size_um=size,
            deltaV=dv,shape=shape,table_A1=match,sampling_point=coords,
            binary_test=round(trial,9),same_to_1e_7=int(abs(trial-salt)<1e-7),source=BOOK))
    assert len({r["sign"] for r in values})==111 and len({r["block"] for r in values})==41
    assert sum(r["same_to_1e_7"] for r in values)==34
    assert sum(r["hh_C"] is not None for r in values)==12
    assert Counter(r["domain"] for r in values)==dict(p=14,pr=6,s=6,isoc=24,uc=61)
    bands=[]
    for name,peak,panel in [("CH₄",2915,"a"),("CH₄",3014,"c"),("H₂S",2581,"b"),("H₂S",2588,"b"),
                            ("Benzene",3067,"c"),("H₂",4157,"d"),("H₂",4163,"d"),("H₂O",3229,"a"),("H₂O",3448,"a")]:
        bands.append(dict(species=name,shift_cm_inverse=peak,panel="B1"+panel,
            note="Water phase differs between caption and main text" if name=="H₂O" else "Vapour spectrum",
            source=METHODS+"#page=12",compare=PAPER+"#page=15"))
    stages=[]
    for stage,claim,kind,page,locator in [
        (1,"Early Dol-1 precedes the carbonate rims.","District synthesis",16,"§5.1"),
        (2,"Dol-2 replacement and cavity fill precede silicification.","District synthesis",16,"§5.1"),
        (2,"Qtz-1 and Qtz-2 belong to the silicification interval. Local relative timing may vary.","District diagram",20,"Fig. 16b"),
        (3,"Sphalerite fills earlier dissolution cavities and breccia spaces.","District synthesis",16,"§5.1"),
        (3,"Galena overgrows or partly replaces pyrite framboids.","Texture",9,"Fig. 6g"),
        (4,"Most sulfide deposition has ended. Minor galena persists as fluorite, barite and calcite fill space.","District synthesis",16,"§5.1"),
        (4,"Dol-3 overgrows Dol-2 fragments and intergrows with fluorite. Intergrowth gives no order within the pair.","Local texture",16,"§5.1"),
        (4,"Fluorite and barite clasts at Paglio Pignolino and Ortighera record breakage after some crystal growth.","Local texture",16,"§5.1")]:
        stages.append(dict(stage=stage,claim=claim,kind=kind,locator=locator,source=PAPER+f"#page={page}"))
    return dict(values=values,bands=bands,stages=stages,paper=PAPER,methods=METHODS,book=BOOK,formula=CHECK)

def register(links,table):
    links.update(("shore35/"+k,url) for k,(url,_) in FILES.items())
    study=rows()
    for key in ("values","bands","stages"):
        table(f"Vugg-Gorno-{key}.csv",study[key])
    return study
