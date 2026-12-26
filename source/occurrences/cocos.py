"""Turtle Beach. Tie the sector to the report's own coastal survey.
Image origin at top left. Figures are not reproduced in the release.
"""
from pathlib import Path
from hashlib import sha256
import numpy as np
from pyproj import Transformer, Geod
import pypdfium2 as pdf

REPORT="https://www.wa.gov.au/system/files/2022-08/Cocos-Keeling-Islands-Coastal-Vulnerability-Assessment-Vol-I.pdf"
# (asset, crop x, crop y, longitude, latitude). Black asset dots, not callout ends.
# Figure 57, PDF 111, PDFium 5 px/pt, subtract (410,890).
MARKS=[
    ("Cemetery",197,316,96.88853,-12.1081),
    ("Refuse station",370,471,96.890136,-12.1096),
    ("Turtle trap",335,480,96.889829,-12.1096),
    ("Desalination",295,690,96.889431,-12.1116),
    ("Wastewater",696,807,96.893199,-12.1127),
    ("Power station",788,899,96.894051,-12.1135),
]

def review():
    path=Path("shore35/west.pdf")
    assert sha256(path.read_bytes()).hexdigest()=="1a32d797752694e734ddf5ccfcd19f20182cf234e4e7a9c39f445c9e89ae7e6c"
    doc=pdf.PdfDocument(path)
    def page(n):
        p=doc[n-1]
        return " ".join(p.get_textpage().get_text_bounded().split())
    assert "regularly extracted from MU9-North" in page(280)
    assert "Figure 170:" in page(281) and "Figure 57:" in page(111)
    survey=page(297)
    for _,x,y,lo,la in MARKS:
        assert f"{la} {lo}" in survey
    # Check all three West Island references in the printed register.
    ref="615/615_2018-07-04%2016-42-19.png"
    west=[]
    for n in (299,300):
        text=page(n)
        assert text.count("sand quarry West Island")==text.count(ref)==(2 if n==299 else 1)
        for lo,la,label in [(96.824245,-12.183657,"Environment"),(96.82379,-12.1844,"Economic")][:2 if n==299 else 1]:
            assert f"{la} {lo}" in text and label+" sand quarry" in text
            west.append(dict(page=n,category=label,longitude=lo,latitude=la,photo=ref,action="Repeated row" if n==300 else "Hold",url=REPORT+f"#page={n}"))
    distance=round(Geod(ellps="WGS84").inv(96.824245,-12.183657,96.82379,-12.1844)[2],1)
    grid=Transformer.from_crs(4326,32747,always_xy=True)
    back=Transformer.from_crs(32747,4326,always_xy=True)
    a=np.array([complex(x,-y) for _,x,y,lo,la in MARKS])
    b=np.array([complex(*grid.transform(lo,la)) for _,x,y,lo,la in MARKS])
    def fit(indices,z):
        src=a[indices]; dst=b[indices]
        gain=np.vdot(src-src.mean(),dst-dst.mean())/np.vdot(src-src.mean(),src-src.mean())
        return (z-src.mean())*gain+dst.mean()
    # Figure 170 in PDFium 3 px/pt, subtract (630,340). Transfer the approximate
    # centre of MU9-North using the track fork, then test the southern beach end.
    def transfer(x,y,xx,yy):
        return complex(xx,-yy)+complex(180-x,y-155)*(50/127)/(600/590)
    target=transfer(355,291,276,485)
    other=transfer(335,985,260,760)
    all_i=np.arange(len(a))
    estimate=fit(all_i,target)
    shift=round(abs(fit(all_i,other)-estimate),1)
    controls=[]
    for j,(asset,x,y,lo,la) in enumerate(MARKS):
        ix=np.delete(all_i,j)
        controls.append(dict(asset=asset,x=x,y=y,longitude=lo,latitude=la,
            residual_m=round(abs(fit(all_i,a[j])-b[j]),1),
            omitted_residual_m=round(abs(fit(ix,a[j])-b[j]),1),
            marker_shift_m=round(abs(fit(ix,target)-estimate),1),
            alternate_anchor_shift_m=shift,source=REPORT+"#page=297"))
    lon,lat=back.transform(estimate.real,estimate.imag)
    return west,controls,dict(url=REPORT,distance=distance,shift=shift,
        residual=max(x["omitted_residual_m"] for x in controls),lon=round(lon,4),lat=round(lat,4))

def register(put,links,table):
    west,controls,m=review()
    table("Vugg-Cocos-controls.csv",controls)
    table("Vugg-Cocos-reserves.csv",west)
    links["shore35/west.pdf"]=REPORT
    put("CKI-9","CKI",m["lon"],m["lat"],"Cocos (Keeling) Islands","Home Island",
        "Turtle Beach · north sector","Regular extraction reported in 2021","Sand","","Beach extraction",
        REPORT+"#page=280","Sand",file="shore35/west.pdf",locator="CVA · pp. 260–261 · Fig. 170 · MU9-North",cki=m)
