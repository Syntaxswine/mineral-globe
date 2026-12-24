"""Natural Resources Canada map 900A. The central register uses the 2025 edition only."""
from collections import Counter,defaultdict
from pathlib import Path
import json
import math
import zipfile
import pyogrio
from pyproj import Transformer,Geod
import shapely as sh
from inventory_inputs import INPUTS

PROVINCES = dict(zip('AB BC MB NB NFL NS NU NWT ON QC SK YK'.split(),
    'Alberta|British Columbia|Manitoba|New Brunswick|Newfoundland and Labrador|Nova Scotia|Nunavut|Northwest Territories|Ontario|Quebec|Saskatchewan|Yukon'.split('|')))

def read(file):
    with zipfile.ZipFile(file) as arc:
        if file=='can900.zip':part='900A.gdb'
        else:part,=[p for p in arc.namelist() if p.lower().endswith('producingmines.shp')]
    uri='/vsizip/'+Path(file).resolve().as_posix()+'/'+part
    meta,_,geom,cols=pyogrio.raw.read(uri,layer='ProducingMines' if file=='can900.zip' else None)
    tr=Transformer.from_crs(meta['crs'],4326,always_xy=True)
    for i,(p,values) in enumerate(zip(geom,zip(*cols)),1):
        a=dict(zip(meta['fields'],values))
        x,y=tr.transform(*sh.from_wkb(p).coords[0])
        yield i,a,x,y,part

def register(put,table):
    info=json.loads(Path('can900.json').read_bytes())['result']
    assert info['license_title']=='Open Government Licence - Canada'
    links={v['url'] for v in info['resources']}
    assert INPUTS['can900.zip'] in links and INPUTS['can2025.zip'].rsplit('/',1)[0]+'/' in links
    active={}
    raw={}
    geod=Geod(ellps='GRS80')
    for i,a,x,y,_ in read('can900.zip'):
        assert i==a['count'] and math.dist((x,y),(a['longitude'],a['latitude']))<0.000001
        raw[i]=a
        if a['facilities_code_en_spelt'] in ('Concentrator','Plant'):continue
        active[i]=a
    assert len(raw)==183 and len(active)==176
    def code(i):return f'CAN-2025-{i:03d}'
    history=defaultdict(list)
    audit=[]
    for year in range(2018,2026):
        file=f'can{year}.zip'
        series=[]
        for i,a,x,y,part in read(file):
            name=(a.get('NAME_E') or a.get('OPERATIO_E') or a['OPERATION_']).strip()
            area=a.get('PROVINCE_E') or PROVINCES[a['PROVINCE']]
            method=a.get('FAC_DESC_E') or a['FACILITY_E']
            goods=a.get('PRD_DESC_E') or a.get('COM_DESC_E') or a['COMMODITY_']
            lon,lat=map(float,(a['LONGITUDE'],a['LATITUDE']))
            if year==2025:
                b=raw[i]
                assert (name,area,lon,lat,goods.strip(),a['OWNER_E'].strip())==(
                    b['operation_name_en'].strip(),b['province_en'],b['longitude'],b['latitude'],
                    b['product_en_spelt'].strip(),b['operator_owners_en'].strip())
                full=b['facilities_code_en_spelt']
                assert method==full or (i==111 and method==full[:-1])
                method=full
            err=math.dist((lon,lat),(x,y))
            row=dict(year=year,input=file,layer=part,feature=i,name=name,province=area,locality=a['CITY_E'],
                owner=a['OWNER_E'],method=method,products=goods,longitude=lon,latitude=lat,
                geometry_lon=round(x,8),geometry_lat=round(y,8),gap_deg=round(err,8),
                site_id='',link='',offset_m='',source_url=INPUTS[file])
            audit.append(row)
            if year==2025 and i not in active:
                row['link']='processing only'
                continue
            if err>0.001:
                row['link']='coordinate conflict'
                continue
            if method in ('(C.)','(Plant)','Concentrator','Plant'):
                row['link']='processing only'
                continue
            matches=[]
            for k,t in active.items():
                if name.casefold()!=t['operation_name_en'].strip().casefold() or area!=t['province_en']:continue
                distance=geod.inv(lon,lat,t['longitude'],t['latitude'])[2]
                if distance<=1000:matches.append((k,distance))
            if year==2025:matches=[(i,0)]
            if len(matches)!=1:
                row['link']='ambiguous' if matches else 'no close name match'
                continue
            k,distance=matches[0]
            series.append((k,distance,row))
        frequencies=Counter(k for k,_,_ in series)
        for k,distance,row in series:
            if frequencies[k]!=1:
                row['link']='multiple rows in edition'
                continue
            row.update(site_id=code(k),link='mapped' if year==2025 else 'comparison',offset_m=round(distance,2))
            history[k].append([year,row['feature'],row['products'],row['method'],row['offset_m']])
    assert len(audit)==1601 and history.keys()==active.keys()
    table('Vugg-Canada-900A.csv',audit)
    for i,a in active.items():
        goods=a['product_en_spelt'].strip()
        put(code(i),'CAN',float(a['longitude']),float(a['latitude']),'Canada',a['province_en'],
            a['operation_name_en'].strip(),'Producer',goods,'',a['facilities_code_en_spelt'],INPUTS['can900.zip'],goods,
            file='can900.zip',sourceRow=i,locator='NRCan 900A · 75th edition · ProducingMines · count '+str(i),
            locality=a['city_en'],canHistory=history[i],canGroup=a['operation_group_en'],
            screen='2025 geodatabase, geometry and shapefile agree',dated='2025 edition')
