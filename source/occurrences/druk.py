"""Bhutan DGM. Distinguish layer FID, id_no, surveyed-area centroid and lease."""
from pathlib import Path
import json, re
from hashlib import sha256
from lxml.html import fromstring
from pyproj import Transformer, Geod
from shapely.geometry import shape, Point

PLACEMENTS={'BTN0012':'BTM-28','BTN0020':'BTQ-30','BTN0021':'BTM-2'}

D=Path(__file__).parent/'druk41'
def read(file):return json.loads((D/file).read_bytes())
def url(file):return (D/(file+'.url')).read_text('utf8')
def sha(file):return sha256((D/file).read_bytes()).hexdigest()

FILES=['bt.json','dz.json','districts.json','district.json','dsids.json']+[k+n for k in 'mq' for n in (
    '.json','ids.json','raw.json','geo.json','i.json','m.html')]
G=Geod(ellps='WGS84')

def register(put,links,table):
    for file in FILES:links['druk41/'+file]=url(file)
    t=Transformer.from_crs(3857,4326,always_xy=True)
    bt=shape(read('bt.json')['features'][0]['geometry'])
    districts=[(r['properties'],shape(r['geometry']))for r in read('dz.json')['features']]
    assert len(districts)==20
    authority=[(r['properties'],shape(r['geometry']))for r in read('districts.json')['features']]
    assert all(s.is_valid for _,s in authority)
    assert sorted(d['fid']for d,_ in authority)==sorted(read('dsids.json')['objectIds'])==list(range(1,21))
    assert read('district.json')['name']=='Dzongkhag Area'
    spellings={'Thimpu':'Thimphu','Chukha':'Chhukha','Trashigang':'Tashigang','Trashiyangtse':'Tashi Yangtse'}
    rows=[]
    for k,prefix,n,day in [('m','BTM',29,'2025-06-19'),('q','BTQ',67,'2025-06-20')]:
        item,layer=read(k+'i.json'),read(k+'.json')
        assert layer['serviceItemId']==item['id'] and item['access']=='public'
        assert item['accessInformation']=='Mining Division' and item['url']+'/0?f=pjson'==url(k+'.json')
        metadata=' '.join(fromstring((D/(k+'m.html')).read_text('utf8')).text_content().split())
        assert 'publication Date: '+day in metadata and 'centroid of this polygon' in metadata
        features=read(k+'raw.json')
        assert features['spatialReference']['wkid']in (102100,3857)
        ids=sorted(read(k+'ids.json')['objectIds'])
        geo={r['id']:r for r in read(k+'geo.json')['features']}
        assert len(geo)==len(features['features'])==n and ids==list(range(1,n+1))
        assert not features.get('exceededTransferLimit')
        for fid,r in enumerate(features['features'],1):
            a=r['attributes']
            assert a['fid']==fid and geo[fid]['properties']==a
            x,y=a['longitude'],a['latitude']
            for actual in (t.transform(r['geometry']['x'],r['geometry']['y']),geo[fid]['geometry']['coordinates']):
                assert abs(actual[0]-x)<1e-7 and abs(actual[1]-y)<1e-7
            p=Point(x,y)
            assert bt.contains(p)
            district,=[d for d,g in districts if g.contains(p)]
            raw=a['name_of_mi']
            name=raw.strip()
            materials=[v for v in ['Limestone','Dolomite','Kalc Tufa','Quartzite','Iron','Talc','Coal','Marble','Gypsum','Granite','Stone'] if ' '+v+' ' in name]
            assert len(materials)<=1
            material=next(iter(materials),'')
            kind='Mine' if name.endswith(' Mine') else 'Quarry'
            code=prefix+'-'+str(fid)
            exact=[v for v in rows if (v['name'],v['lon'],v['lat'])==(name,x,y)]
            assert bool(exact)==(code=='BTQ-6')
            key=exact[0]['site'] if exact else code
            if exact:assert key=='BTM-5' and name=='Titi Limestone Mine'
            endpoint=item['url']+'/0/query?objectIds='+str(fid)+'&outFields=*&outSR=4326&f=pjson'
            local,=[u for u,s in authority if s.contains(p)]
            region=local['dzongkhag']
            alt=district['shapeName']
            match='same' if region==alt else 'spelling' if region==spellings.get(alt) else 'different district'
            rows.append(dict(record=code,site=key,layer=item['title'],publication=day,fid=fid,id_no=a['id_no'],
                raw=raw,name=name,material=material,kind=kind,lon=x,lat=y,
                mercator_x=r['geometry']['x'],mercator_y=r['geometry']['y'],
                district=region,district_fid=local['fid'],compare=match,district_screen=alt,polygon=district['shapeID'],action='same name and point' if exact else 'map',
                file=k+'raw.json',sha256=sha(k+'raw.json'),metadata=url(k+'m.html'),url=endpoint))
            if exact:continue
            put(key,prefix,x,y,'Bhutan',region+' · NSDI district screen',name,'Mapped · '+kind.lower(),
                material,'',kind,endpoint,material,file='druk41/'+k+'raw.json',
                locator=f'DGM · {day} · FID {fid} · id_no {a["id_no"]}',
                position='Centroid of the area defined by surveyed boundary pillars. No excavation boundary or current status supplied.')
    assert len(set(v['site']for v in rows))==95 and sum(not v['material']for v in rows)==4
    table('Vugg-Druk-centres.csv',rows)
    return rows
