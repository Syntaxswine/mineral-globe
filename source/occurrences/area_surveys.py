"""Pitcairn, Norfolk Island and regional surveys. Island outline checks, no OSM joins."""
from pathlib import Path
import numpy as np
from pyproj import Geod, Transformer
import pyogrio
import shapely as sh
from survey_frontiers import page,url,digest,point,geo,metres,xy
from inventory_inputs import INPUTS

# Pixel centres on Poppler -scale-to 1220 (Fig 2.2) and 1340 (UN annexe).
LANDMARKS=[
 ('Northern projection',348,185,625,494),
 ('West point',164,316,455,647),
 ('Leeward inlet',300,359,581,690),
 ('Southern spur',455,480,746,798),
 ('SE indentation',549,395,838,718),
 ('St Paul’s Point',637,428,922,740),
 ('Bounty Bay head',536,308,814,637)]
def pitcairn():
    a=np.array([row[1:3] for row in LANDMARKS],dtype=float)
    b=np.array([row[3:] for row in LANDMARKS],dtype=float)
    # Direct similarity. Preserve aspect ratio and north-arrow rotation.
    def fit(indices,targets):
        def z(t):return t[:,0]+1j*t[:,1]
        src=z(a[indices]);dst=z(b[indices])
        k=np.vdot(src-src.mean(),dst-dst.mean())/np.vdot(src-src.mean(),src-src.mean())
        p=(z(targets)-src.mean())*k+dst.mean()
        return np.stack([p.real,p.imag],axis=1)
    geod=Geod(ellps='WGS84')
    base=(-130.1,-25-4/60)
    scale=metres(base,(-130-8/60,base[1]))/460
    def ll(pos,m=scale):
        east=(pos[0]-762)*m
        north=(601-pos[1])*m
        return geod.fwd(*base,np.degrees(np.arctan2(east,north)),np.hypot(east,north))[:2]
    t=np.array([[404,451],[528,419],[294,349],[516,289]])
    all_i=np.arange(len(a))
    sol=fit(all_i,t)
    controls=[]
    for j,(name,*coords) in enumerate(LANDMARKS):
        partial=np.delete(all_i,j)
        controls.append(dict(name=name,points=coords,residual_m=metres(ll(fit(all_i,a)[j]),ll(b[j])),
             held_out_m=metres(ll(fit(partial,a)[j]),ll(b[j])),
             quarry_shift_m=metres(ll(fit(partial,t)[0]),ll(sol[0]))))
    refs=[dict(leader=list(map(int,t[j])),transfer=list(map(float,np.round(p,2))),ll=ll(p),
           bar=ll(p,1000/124),change_m=metres(ll(p),ll(p,1000/124))) for j,p in enumerate(sol)]
    return controls,refs
MOHELI=[(921907,212,170),(921870,338,171),(921808,464,213),(921889,608,274),
        (921913,725,346),(921790,184,347)]
def moheli():
    gaz=geo('KM')
    fwd=Transformer.from_crs(4326,32738,always_xy=True)
    back=Transformer.from_crs(32738,4326,always_xy=True)
    scale=np.array([5000/184,-5000/184])
    origins=np.array([fwd.transform(*point(gaz[str(i)])) for i,x,y in MOHELI])-scale*np.array([r[1:] for r in MOHELI])
    origin=np.median(origins,axis=0)
    def locate(u,v):return back.transform(*(origin+scale*[u,v]))
    controls=[dict(geonames=i,name=gaz[str(i)][1],pixel=[x,y],residual_m=metres(point(gaz[str(i)]),locate(x,y)),
               omit_shift_m=round(np.linalg.norm(np.median(np.delete(origins,j,0),axis=0)-origin)))
              for j,(i,x,y) in enumerate(MOHELI)]
    return controls,locate

COUNTRY=dict(PN='Pitcairn',NF='Norfolk Island',KM='Comoros',KW='Kuwait')
NF=['https://www.mindat.org/loc-335757.html','https://www.nirc.gov.au/files/assets/public/v/1/economic-development/documents/boral_cascade_reports_for_nirc_june2019__1_.pdf','https://www.nirc.gov.au/files/assets/public/v/1/corporate-and-finance/documents/docume_1.pdf']
def kuwait(x,y):
    # PDF 96, pdftoppm -scale-to 1530. Interpolate between opposite tick pairs.
    t=(y-326)/746;u=(x-35)/825
    return 47+(x-209-9*t)/(386+6*t),30-(y-367+7*u)/(453+u)

def register(put,table):
    rows=[]
    _,_,geom,attr=pyogrio.raw.read('/vsizip/'+Path('ne-units.zip').resolve().as_posix(),columns=['ISO_A2_EH'])
    land={k:sh.union_all(sh.from_wkb(geom[attr[0]==k])) for k in COUNTRY}
    def add(i,cc,area,name,product,f,pg,loc,raw,pt,pos,evidence,status='',dated='',more=''):
        k=f'ARE-{i}'
        ref=url(f)+f'#page={pg}' if pg else NF[0]
        digits={'KW':2,'NF':5}.get(cc,3)
        x,y=(round(t,digits) for t in pt) if status else ('','')
        kind='Quarry district' if cc=='KW' else 'Quarry area'
        dist=''
        if status:
            dist=round(land[cc].distance(sh.Point(x,y)),6)
            assert dist<.015,(k,x,y,dist)
            put(k,'ARE',x,y,COUNTRY[cc],area,name,status,product,'',kind,ref,product,file='gaps26/'+f,
                locator=loc,position=pos,dated=dated,references=evidence,areaSurvey=True)
        rows.append(dict(key=k,code=cc,area=area,name=name,material=product,decision='mapped' if status else 'held',
            status=status,dated=dated,locator=loc,raw=raw,lon=x,lat=y,outside_deg=dist,position=pos,evidence=evidence,
            url=ref,file='gaps26/'+f,sha256=digest(f),also=more))
    pc,refs=pitcairn()
    for j,(name,material,why) in enumerate([
       ('Tautama','Basalt','Adze quarry about one hectare. Nearby shelter is separate. Prose and map disagree on coast directions. Used the figure leader, not an offshore label.'),
       ('Down Rope','Volcanic glass','Source and use alone do not establish the working. Coast direction conflicts with the figure.'),
       ('Jinser Valley','Scoria','Material source only. No independent working identified.'),
       ('Red Hole','Scoria','Material source only. No independent working identified.')]):
        add([1,11,12,13][j],'PN','Pitcairn Island',name,material,'pnh.pdf',10,
            'Molle & Hermann, ch. 2, Fig. 2.2 after Weisler, pp. 76–79',str(refs[j]['leader']),refs[j]['ll'],
            'Seven coastal controls to UN map 3312 Rev. 1. Allow hundreds of metres.',why,
            '' if j else 'Archaeological quarry','Pre-European occupation',url('pnUN.pdf')+'#page=13')
    nf=(167+58/60+24/3600,-29-1/60-21/3600)
    add(2,'NF','Cascade','Cascade Cliff quarry','Olivine basalt','NF.zip',0,
        'Mindat 335757 · Boral 2019 pp. 11–12, 49 · Youngs Road 2022 pp. 22–24',
        '167°58′24″E 29°01′21″S',nf,
        f'Mindat site reference, {metres(nf,point(geo("NF")["2172160"]))} m from GeoNames Cascade 2172160. Only the place control is archived.',
        'Indexed text only for council reports (download refused). Former workings by pier. Keep 1999 stabilisation and proposed 13,500 tonnes on part of former site (portion 5a1, lot 116 §9) separate from output.',
        'Former quarry','2019 / 2022',' | '.join(NF[1:]))
    kc,locate=moheli()
    for j,(name,material,pix,vol,loc,why,status) in enumerate([
       ('Aéroport','Aggregate',(707,320),'300000–600000','169, 194–195, photos 27, 30','Traditional extraction, stopped at visit.','Idle at visit'),
       ('Komoju Côtier','Road stone',(788,375),'30000–40000','170, 191–192','Komodjou, former road quarry. Basaltic scoria context.','Former quarry'),
       ('Domoni–Hoani','Basalt',(202,186),'250000','192–193 §5.3.2, photo 22','Boulders collected and crushed.','Boulder collection'),
       ('Rivière Msoutroni','Pebbles',None,'60000','143, 170, 193–194','Documented harvesting over a river reach of about 2 km. No discrete marker.',''),
       ('Amont Djioiezi','Aggregate',(739,368),'250000','196','Djoiezi candidate ruled out on heritage grounds.',''),
       ('Amont Bangoma','Aggregate',(618,403),'250000','197','Boingoma candidate, agricultural protection.','')]):
        add([3,4,5,14,15,16][j],'KM','Mohéli',name,material,'kmport.pdf',62,
            f'PICMC, PDF 61 table 13 row {j+1}, PDF 62 Fig. 2, PDF {loc}',str(pix or 'reach'),
            locate(*pix) if pix else None,'North up, 5 km scale and six GeoNames towns. Kilometre scale only.',
            f'{why} {vol} m³ is potential, not yield.',status,'March 2023 report',url('KM.zip'))
    for j,(name,material,pix) in enumerate([
       ('Northwest gravel district','Gravel',(365,473)),('South of bay','Natural sand',(471,707)),
       ('Maqwa area','Natural sand',(593,784)),('Western calcareous sand area','Calcareous sand',(475,785)),
       ('Southern calcareous sand area','Calcareous sand',(621,911))]):
        add(j+6,'KW','Kuwait',name,material,'kw99.pdf',96,
            'Al-Hasawi (1999) vol. 2, Fig. 10.1 (KISRX 23724), PDF 96 · table 10.2 p. 400',str(pix),
            kuwait(*pix),'Representative hatch interior on graticule. Several kilometres uncertainty.',
            'Selected zone, no individual pit identity or operating dates. Table counts are national only.',
            'Mapped district','Published 1999')
    table('Vugg-Area-surveys.csv',rows)
    return dict(sites=rows,pt=pc,refs=refs,km=kc,airport_m=metres(locate(707,320),point(geo('KM')['7668244'])),
                maqwa_m=metres(kuwait(593,784),point(geo('KW')['285776'])))
