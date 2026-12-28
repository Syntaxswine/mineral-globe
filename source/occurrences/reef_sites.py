"""Fiji · locate the 1968–69 Udu cut from the collar plan, independently of CTMS."""
from pathlib import Path
import math,re,subprocess
from functools import lru_cache
from shapely.geometry import Polygon,Point
from pyproj import Transformer
import numpy as np

D=Path('portal75')
def url(f):
    return (D/(f+'.url')).read_text(encoding='utf8').strip()
def ref(f,n):
    return url(f+'.pdf')+'#page='+str(n)
@lru_cache(None)
def pages(f):
    return subprocess.check_output(['pdftotext','-layout',str(D/(f+'.pdf')),'-']).decode().replace('\r','').split('\f')

# Separately reviewed operation references. See Vugg-Reef-links.csv.
PLACE={'FJI0007':'IPP-FJI006','LSO0007':'AFR-LSO006','LSO0008':'AFR-LSO007','LSO0010':'AFR-LSO005'}

# Coordinates in the crop specified below. These readings represent map symbols.
# pdftoppm -scale-to 2240 -f 5 -l 5 -singlefile -x 145 -y 490 -W 1310 -H 842 -png portal75/udu2.pdf map
points={'GPDDHG1':(437,416),'GPDDHG2':(251,449),'GPDDHG3':(325,524),'GPDDHG4':(274,509),
 'MUPDDH05':(605,423),'MUPDDH07':(987,248),'MUPDDH08':(920,158),
 'UDH024':(334,590),'UDH028':(456,409),'UDH030':(598,313),'UDH031':(621,383),
 'UDH032':(805,421),'UDH033':(800,343),'UDH035':(651,299),'UDH037':(896,140),'UDH038':(944,189),'UDH040':(401,513),
 'UDH048':(1036,168),'UDH049':(994,155),'UDH050':(77,318),'UDH055':(678,247),'UDH056':(537,366),'UDH057':(500,593),'UDH062':(844,292)}
ring=[(233,274),(260,282),(291,301),(305,316),(339,333),(364,324),(393,344),(383,399),(370,478),(357,528),(295,597),(285,607),(260,605),(227,702),(189,701),(222,618),(192,575),(168,553),(160,570),(108,564),(95,536),(98,504),(116,490),(122,474),(158,447),(169,421),(198,397),(229,378),(213,343),(211,313),(218,292),(233,274)]

tr=Transformer.from_crs(32760,4326,always_xy=True)
def fit(x,y):
    c,d=np.polyfit(x,y,1)
    return lambda v:v*c+d

def survey():
    paper=pages('udu2')
    assert 'UTM-' in paper[12] and 'Zone 60 south' in paper[12]
    controls=[];xs=[];ys=[]
    for table,n in enumerate([5,6,7,9],1):
        for ix,line in enumerate(paper[n-1].splitlines(),1):
            if not re.match(r'\s*(?:GPDDHG|UDH|MUPDDH)\d+\s+\d{6,7}\b',line):continue
            k,a,b,*_=line.split()
            e,north=map(float,[b,a]if table<=2 else [a,b])
            # Tables 3–4 print the 6 digit value under Northing. Preserve both headings.
            assert 810000<e<820000 and 8200000<north<8220000
            u,v=points.get(k,(None,None))
            role=('Fit' if table<=2 else 'Check only')if k in points else 'No isolated point used'
            if u is not None:
                xs.append(complex(u,-v));ys.append(complex(e,north))
            controls.append(dict(collar=k,table=table,line=ix,printed_northing=a,printed_easting=b,
                swapped=table>2,easting=e,northing=north,x=u,y=v,use=role,
                residual_m=None,omit_m=None,source=ref('udu2',n)))
    assert len(xs)==len(points)==24
    a=np.array(xs[:17]);b=np.array(ys[:17])
    f=fit(a,b)
    def project(t):
        return Polygon([(z.real,z.imag) for z in (t(complex(x,-y))for x,y in ring)])
    poly=project(f)
    assert poly.is_valid and poly.contains(poly.centroid)
    lon,lat=tr.transform(*poly.centroid.coords[0])
    vertices=[]
    for j,((x,y),(east,north))in enumerate(zip(ring,poly.exterior.coords,strict=True),1):
        vertices.append(dict(vertex=j,x=x,y=y,easting=round(east,3),northing=round(north,3),source=ref('udu2',5)))
    for i,c in enumerate(t for t in controls if t['x']is not None):
        assert (i<17)==(c['use']=='Fit')
        c['residual_m']=round(float(abs(f(xs[i])-ys[i])),3)
        if i<17:
            g=fit(np.delete(a,i),np.delete(b,i))
            c['omit_m']=round(poly.centroid.distance(project(g).centroid),3)
    pos=Point(tr.transform(179+58/60,-16-10/60,direction='INVERSE'))
    data=dict(site='FJP-1',longitude=round(lon,6),latitude=round(lat,6),
        centroid_e=round(poly.centroid.x,3),centroid_n=round(poly.centroid.y,3),
        scale_m_px=round(float(abs(f(1)-f(0))),7),bar_px=151,
        area_m2=round(poly.area),catalogue_edge_m=round(poly.distance(pos),1),
        catalogue_centre_m=round(poly.centroid.distance(pos),1),source=ref('udu2',5))
    return data,controls,vertices

def register(put,links):
    f='udu2.pdf'
    data,_,_=survey()
    links[(D/f).as_posix()]=url(f)
    put('FJP-1','FJP',data['longitude'],data['latitude'],'Fiji','Vanua Levu','Udu copper mine · Undu, Nukundamu',
        'Historical open pit · 1968–69','Copper, Zinc','Gold, Silver','Open pit',ref('udu2',5),'Copper, Zinc, Gold, Silver',
        file=(D/f).as_posix(),locator='Conto Resources · PDF p. 5 · Fig. 4 and Banno production paragraph',
        position='Approximate centre of the traced pit outline. Gold and silver are concentrate assays. Zinc is reported in ore. The type locality describes spoil.')
