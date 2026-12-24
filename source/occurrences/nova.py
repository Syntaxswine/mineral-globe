"""Nova Scotia DP ME 2 and DP ME 10. Retain point multiplicity, separate openings."""
from collections import Counter,defaultdict
import math
from pathlib import Path
import zipfile
import pyogrio
import shapely as sh
from pyproj import Transformer
from workings import ELEMENTS

openings = []

def read(t,tail):
    f = Path('nsdp0'+t+'.zip')
    with zipfile.ZipFile(f) as z:
        path, = [i for i in z.namelist() if i.endswith(tail)]
    meta,_,geom,cols = pyogrio.raw.read('/vsizip/'+f.resolve().as_posix()+'/'+path)
    if geom is not None:assert meta['crs']=='EPSG:2961'
    for i,row in enumerate(zip(*cols),1):
        a = dict(zip(meta['fields'],row))
        yield a,i,sh.from_wkb(geom[i-1]) if geom is not None else None

def register(put,border,table):
    tr = Transformer.from_crs(2961,4326,always_xy=True)
    def point(a,p):
        fields = {k.lower():v for k,v in a.items()}
        xy = fields['e_u83z20_m'],fields['n_u83z20_m']
        assert (p.x,p.y)==xy
        ll = float(a['Lon_WM84dd']),float(a['Lat_WM84dd'])
        assert math.dist(tr.transform(*xy),ll)<0.000011 and border.distance(sh.Point(ll))<=0.05
        return ll
    labels = dict(ELEMENTS,F='Fluorine',Sr='Strontium')
    def expand(raw,lookup):
        return ', '.join(lookup.get(s.strip(),s.strip()) for s in raw.split(',') if s.strip())
    groups = defaultdict(list)
    rows = []
    for a,i,p in read('02','d002nsmo.shp'):
        if a['Status'] not in ('Producer','Past Producer'):continue
        code = 'NSM-'+a['Occ_num']
        x,y = point(a,p)
        assert a['hotlink'].endswith('='+a['Occ_num'])
        fields = 'Occ_num Name Status County Min_prim Min_list Comm_prim Comm_list hotlink'.split()
        common = {k:a[k] for k in fields}
        if groups[code]:assert groups[code][0][0]==common
        groups[code].append((common,x,y,int(a['Coorid']),i))
        rows.append(dict(site_id=code,input='nsdp002.zip',feature=i,**common,**{k:a[k] for k in
                         'geo_id geo_num Coorid E_u83z20_m N_u83z20_m Lat_WM84dd Lon_WM84dd version extrct_dt'.split()}))
    assert i==3254 and len(groups)==186 and len(rows)==356
    assert Counter(v[0][0]['Status'] for v in groups.values())=={'Producer':5,'Past Producer':181}
    table('Vugg-Nova-Scotia.csv',rows)
    for code,group in groups.items():
        a,x,y,_,i = group[0]
        put(code,'NSM',x,y,'Canada','Nova Scotia',a['Name'],a['Status'],expand(a['Comm_list'],labels),
            '','',a['hotlink'],a['Comm_list'],file='nsdp002.zip',sourceRow=i,
            locator='DP ME 2 v13 · d002nsmo · Occ_num '+a['Occ_num'],locality=a['County'] or '',
            nsPoints=[[x,y,c] for _,x,y,c,_ in group],nsMinerals=a['Min_list'] or '',
            dated='8 May 2025 extract',position='Published WGS84 fields · NAD83(CSRS) / UTM 20N check')
    # The opening register has a different codebook, e.g. C = coal, F = fluorite.
    lookup = {a['Commodity_'].upper():a['Commodity'].title() for a,_,_ in read('10','AMO_Commodity_Control.dbf')}
    assert lookup['F']=='Fluorite' and lookup['C']=='Coal'
    rows = []
    openings.clear()
    for a,i,p in read('10','d010nssh.shp'):
        x,y = point(a,p)
        key = a['ShaftID']
        assert a['hotlink']=='https://gesner.novascotia.ca/amosearch/singlereport.aspx?ShaftID='+key
        raw = a['Comm_list'] or ''
        goods = ', '.join(lookup[k.strip().upper()] for k in raw.split(',') if k.strip())
        openings.append([key,x,y,a['S_Location'],a['County'],a['Opening_ty'],goods,raw,a['xy_sources'],int(a['quality'])])
        fields = 'ShaftID S_Location County Opening_ty Commodity Comm_list xy_sources quality geo_id geo_num E_U83Z20_M N_U83Z20_M Lat_WM84dd Lon_WM84dd hotlink versn extrct_dt'
        rows.append(dict(site_id='NSO-'+key.upper(),input='nsdp010.zip',feature=i,labels=goods,
                         **{k:a[k] for k in fields.split()}))
    assert len(rows)==len({r['site_id'] for r in rows})==8619
    table('Vugg-Nova-openings.csv',rows)
