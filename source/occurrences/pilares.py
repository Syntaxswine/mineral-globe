"""Ground checks and laboratory receipts for the two-survey edition."""
from pathlib import Path
from functools import lru_cache
from lxml.html import fromstring
import re
import numpy as np
import pyproj
import shapely as sh
from pyogrio.raw import read
import cananea as cn,maus as mv
from maus import D,sha
from kalba import stringify

def raw(file):return (D/file).read_bytes()
def url(file):return (D/(file+'.url')).read_text().strip()
def doc(file):return fromstring(raw(file).decode('utf-8'))
def plain(el):return ' '.join(el.text_content().split())
def trace(file,page):return url(file)+'#page='+str(page)
def rows(i,j):
    table=doc(f'ru{i}.html').xpath('//table')[j]
    return [t.xpath('th|td')for t in table.xpath('./tr|./thead/tr|./tbody/tr')]
def merge(t):
    result={}
    for n,row in enumerate(t,1):
        j=1
        for c in row:
            while (n,j)in result:j+=1
            for a in range(n,n+int(c.get('rowspan',1))):
                for b in range(j,j+int(c.get('colspan',1))):
                    assert (a,b)not in result
                    result[a,b]=plain(c)
            j+=int(c.get('colspan',1))
    return result

DOI={0:'10.31857/S001675252003005X',3:'10.31857/S0016777023070031',7:'10.31857/S0016777021020052'}
def tin():
    t=rows(0,1)
    for h,end,mine,method in [(2,7,'Deputatskoye','X-ray microanalysis / LA-ICP-MS'),
            (9,13,'Mole Granite','LA-ICP-MS'),(15,19,'Yankee Lode','RXF as printed')]:
        ref=plain(t[h-2][0])
        names=[v for v in t[h-1] if plain(v)]
        for i in range(h+1,end+1):
            assert len(t[i-1])==len(names)
            col=1
            for j,(label,c)in enumerate(zip(names,t[i-1],strict=True),1):
                assert label.get('colspan','1')==c.get('colspan','1')
                literal=plain(c)
                element,unit=plain(label).split(', ',1)
                units={'°C':'°C','мас. % эквивал.':'wt% NaCl eq','мас. %':'wt%','ppm':'ppm'}[unit]
                kind='Temperature'if element=='T'else 'Salinity' if element=='NaCl'else 'Element'
                normalized=literal.replace(' ','')
                status='Dash'if normalized=='–'else 'Range'if '–'in normalized else 'With ±'if '±'in normalized else 'Value'
                if status=='Value':float(normalized)
                yield dict(id=f'S{i}-{j}',group='S'+str(i),district=mine,quantity=kind,analyte=element,units=units,
                      printed=literal,form=status,value=normalized if status=='Value'else '',method=method,section=ref,
                      locator=f'Table 1 · HTML row {i} · cell {j} · header row {h}',grid_column=col,span=c.get('colspan','1'),
                      doi=DOI[0],source=url('ru0.html'))
                col+=int(c.get('colspan','1'))

def quartz():
    cells=merge(rows(3,4))
    timing={'П':'Primary','ПВ':'Pseudosecondary','В':'Secondary'}
    for i,family in [(4,2),(5,2),(8,3),(9,3),(10,3),(13,4),(14,4),(16,5),(18,6),(19,6)]:
        sample,kind,phase,n,th,te,ice,sal,solutes=(cells[i,j]for j in range(1,10))
        label=cells[{2:3,3:7,4:12,5:15,6:17}[family],1]
        assert label.endswith('('+str(family)+')')
        yield dict(id='A'+str(i),district='Ak-Sug',host='Quartz',group=family,assemblage=label,
                   sample=sample,timing=timing[kind],phase=phase,n=n,Th_C=th,Te_C=te,ice_C=ice,
                   wt_NaCl_eq=sal,components=solutes,method='Linkam TMS-600 / Raman study',
                   limit='Shared sample cell. No one-to-one split.' if i in (4,5)else
                   'Single phase L as printed. Check basis of homogenization range.'if i==19 else
                   'Components interpreted by the authors. No ion concentrations.',
                   locator=f'Table 4 · HTML row {i} · merged headers carried down',doi=DOI[3],source=url('ru3.html'))
def urals():
    cells=merge(rows(7,2))
    for k in range(2,9):
        place,host,ore,th,te,ice,sal=[cells[i,k]for i in range(1,8)]
        def num(t):
            m=re.search(r'\((\d+)\)$',t)
            return m[1] if m else ''
        yield dict(id='U'+str(k),district={'Сафьяновское':'Safyanovskoye','Гайское':'Gayskoye'}[place],
                host={'Барит':'Barite','Флюорит':'Fluorite','Кварц':'Quartz'}[host],
                setting=ore,Th_C=th,n_Th=num(th),Te_C=te,n_Te=num(te),ice_C=ice,n_ice=num(ice),
                wt_NaCl_eq=sal,n_sal=num(sal),method='Linkam THMSG-600',
                locator=f'Table 2 · column {k} including row labels · rows 1–7',doi=DOI[7],source=url('ru7.html'))

VEINS=[
 ('1a','Irregular quartz + K-feldspar','480–>500'),
 ('1b','Molybdenite + anhydrite ± quartz','380–470'),
 ('1c','Sphalerite + chalcopyrite + quartz ± anhydrite',''),
 ('1d','Chalcopyrite + anhydrite ± quartz','390–460'),
 ('1e','Biotite + K-feldspar ± chalcopyrite ± molybdenite',''),
 ('1f','Molybdenite + magnetite + quartz + K-feldspar',''),
 ('1g','Chalcopyrite + magnetite + quartz ± biotite','360–420'),
 ('1h','C quartz + biotite + molybdenite + pyrite and others','320–380'),
 ('2a','Quartz + sericite + pyrite ± chalcopyrite','350–410'),
 ('2b','Quartz + sericite + chalcopyrite + pyrite','330–390'),
 ('2c','Tourmaline + pyrite + quartz',''),
 ('3a','Galena + sphalerite + pyrite + chalcopyrite + quartz + carbonate','310–370'),
 ('4a','Pyrite + quartz',''),
 ('4b','Tetrahedrite / tennantite + pyrite + chalcopyrite + quartz','260–320'),
 ('5','Supergene mineralization','')]
def veins():
    for n,(code,name,temp)in enumerate(VEINS,1):
        yield dict(id='V'+code,district='La Caridad',position=n,vein=code,minerals=name,inclusion_C=temp,
         basis='Crosscutting chart · vein rows from lower to upper. Halo terms omitted.',
         locator='Figure 6.4 · printed p. 6-6 · '+code,source=trace('la22.pdf',53))

# Hand-read points on Figure 15.1, PDF 231. See the crop command in Vugg-Maus.md.
X=[49,145,242,339,435,533,629,726,823,920]
Y=[37,134,231,327,425,521,619,715,812,909]
GRID=[('New TSF label',501,867),('Western arm',447,790),('Eastern arm',567,782),('South embankment',509,888),
      ('TSF No. 3 label',783,296),('Inside ultimate pit line',301,196),('Between basins',396,535)]

def map_check():
    dx=np.arange(558000,577000,2000);dy=np.arange(3430000,3411000,-2000)
    gx=np.polyfit(X,dx,1);gy=np.polyfit(Y,dy,1)
    geog=pyproj.Transformer.from_crs(32612,4326,always_xy=True).transform
    def find(u,v):
        a,z=geog(u,v)
        return a,z,cn.land(*cn.GRID.transform(a,z)),mv.land(a,z)
    for i,(name,x,y)in enumerate(GRID,1):
        u,v=np.polyval(gx,x),np.polyval(gy,y)
        lon,lat,t,m=find(u,v)
        def trials(offset):
            return sum(find(u+a,v+b)[2:]==(t,m) for a in (-offset,0,offset)for b in (-offset,0,offset)if a or b)
        yield dict(id='P'+str(i),pick=name,x=x,y=y,easting_m=round(u),northing_m=round(v),lon=round(lon,6),lat=round(lat,6),
                  tang=t,maus=m,same_50m=trials(50),same_100m=trials(100),
                  max_grid_error_m=round(max(abs(np.polyval(gx,X)-dx).max(),abs(np.polyval(gy,Y)-dy).max()),2),
                  locator='Figure 15.1 · p. 15-2 · WGS84 UTM 12N',source=trace('bv25.pdf',231))

def identity():
    # Do not place the summit as a mine. The rows below test locality and operator evidence.
    meta,_,w,attrs=read(D/'referencia_g_p.shp',fids=[72350])
    summit={k:t[0]for k,t in zip(meta['fields'],attrs,strict=True)}
    assert (int(summit['id']),summit['nom_geo'],summit['term_gen'])==(327388799,'Pilares','Cerro')
    a,b=sh.from_wkb(w[0]).coords[0]
    assert 'westernmost flank' in plain(doc('NM.html'))
    assert 'Mexicana de Cobre' in cn.page('reg',26) and 'Roca Rodando' in cn.page('reg',29)
    entries={r['site']:r for r in cn.tab('Cananea-entries')if r['site']}
    geo={r['id']:r for r in cn.tab('Cananea-survey')}
    cross={
     'MEX0055':('M379618','Buenavista del Cobre','Cananea',63,'Directory and mine in both outlines. District bounds are regional only.'),
     'MEX0057':('M326222692','Mexicana de Cobre','La Caridad',75,'Both coordinates fit project bounds. Only the topographic point falls inside both footprints.'),
     'MEX0176':('M380220','Minera Roca Rodando','Hermosillo',0,'Pilares Wollastonita and Nico inside MV-31505. The summit is a geographic reference. No identity assigned to Nico.')}
    for entry in cn.tab('Yearbook'):
        f=entry['facility']
        if f not in cross:continue
        key,op,town,page,reason=cross[f]
        d=entries[mv.PLACE[f]]
        x,y=float(d['lon']),float(d['lat'])
        n=geo[key]
        assert entry['site']==d['site'] and op in entry['operator'] and town in entry['place']
        assert entry['commodity'] in d['material'].split(', ')
        bounds=''
        if f=='MEX0057':
            def within(lon,lat):
                return -109-38/60<=lon<=-109-37/60-47/3600 and 30+19/60<=lat<=30+20/60
            assert within(x,y) and within(float(n['lon']),float(n['lat']))
            bounds='30°19′–30°20′ N / 109°38′–109°37′47″ W'
        hill=f=='MEX0176'
        yield dict(entry=entry['entry'],facility=f,record=entry['record'],name=entry['name'],operator=entry['operator'],
                   commodity=entry['commodity'],location=entry['place'],site=d['site'],directory=d['name'],pdf_page=d['pages'],
                   longitude=x,latitude=y,mv=d['maus'],tw=d['footprint'],nearby=key,nearby_label=n['name'],
                   nearby_m=round(cn.separation(d,n),2),nearby_mv=mv.land(float(n['lon']),float(n['lat'])),
                   nearby_tw=n['footprint'],bounds=bounds,hill_id='327388799'if hill else '',hill_lon=a if hill else '',
                   hill_lat=b if hill else '',hill_m=round(cn.GEOD.inv(x,y,a,b)[2],2)if hill else '',
                   interpretation=reason,yearbook=entry['source'],printed=d['print_source'],
                   supporting=trace('SCC.pdf',page)if page else url('NM.html'),national_table=trace('myb.pdf',16 if hill else 11))

def sources():
    names={'world.gpkg':'Maus et al. · PANGAEA.942325 · v2 · CC BY-SA 4.0','country.csv':'Maus et al. · country totals',
    'pan.tsv':'PANGAEA · dataset metadata','bv25.pdf':'WSP · Buenavista del Cobre · 11 February 2025 · report mirror',
    'la22.pdf':'Golder · La Caridad · 22 February 2023 · report mirror','NM.html':'Irving and Hlava 1995 · 10.58799/NMMS-1995.179',
    'myb.pdf':'USGS · 2024 Mexico','SCC.pdf':'Southern Copper · Form 10-K 2025'}
    names.update({'ru%d.html'%k:v for k,v in DOI.items()})
    for ext in ['shp','shx','dbf','prj','cpg']:names['referencia_g_p.'+ext+'.block']=cn.CREDIT
    for key,title in names.items():
        info=cn.members().get(key.removesuffix('.block'))
        unpacked=''
        if info:
            unpacked=cn.decode(info,raw(key))
            assert unpacked==raw(key.removesuffix('.block'))
        yield dict(file=key,credit=title,source=url(key),bytes=len(raw(key)),sha256=sha(raw(key)),
                   retrieved_utc=raw(key+'.time').decode().strip(),content_range=raw(key+'.range').decode().strip()if info else '',
                   member_sha256=sha(unpacked)if info else '')

NAMES=('samples','thermal','urals','veins','plan','identity','sources')
def datasets():
    return {key:stringify(rows)for key,rows in zip(NAMES,
        (tin(),quartz(),urals(),veins(),map_check(),identity(),sources()),strict=True)}
def compact(d):
    return {k:v for k,v in d.items()if k!='sources'}
def build(table):
    d=datasets()
    for k,v in d.items():table('Vugg-Pilares-'+k+'.csv',v)
    return compact(d)
