"""Quarry records, linked works and independent native-grid and geographic exports."""
from collections import Counter,defaultdict
from functools import lru_cache
from pathlib import Path
from pyproj import Transformer,Geod
import csv,hashlib,json,math,re
D=Path(__file__).resolve().parent/'waikato52'
ROOT=D.parents[2]
MAP='https://gis.gns.cri.nz/server/rest/services/NZL_CriticalMinerals/NZL_AQA_Quarry_Database/MapServer'
TERMS='https://maps.gns.cri.nz/'
G=Geod(ellps='WGS84')
TO=Transformer.from_crs(2193,4326,always_xy=True)
TM=Transformer.from_crs(4326,2193,always_xy=True)
PLACE={'NZL0026':'IPP-NZL006','NZL0027':'IPP-NZL008','NZL0019':'IPP-NZL016','NZL0022':'IPP-NZL026'}
def raw(f):return (D/f).read_bytes()
def j(k):return json.loads(raw(k+'.json'))
def url(f):return raw(f+'.url').decode().strip()
def sha(b):return hashlib.sha256(b).hexdigest()
@lru_cache(None)
def fp(f):return sha(raw(f))
def tab(k):
    with (ROOT/('Vugg-'+k+'.csv')).open(encoding='utf-8-sig',newline='')as f:return list(csv.DictReader(f))
def dates(f):return raw(f+'.time').decode().strip()
def sources(files):
    return [dict(file=f,bytes=(D/f).stat().st_size,sha256=fp(f),retrieved_utc=dates(f),url=url(f))for f in sorted(set(files))]
def files():
    yield from ('mapterms.html','aqinfo.json','aqa.json','aqmeta.xml')
    for l in range(1,7):
        yield from (f'aq{l}.json',f'aqids{l}.json',f'aqdata{l}.json',f'native{l}-0.json')
        if l in (1,2,6):yield from (f'aqend{l}.json',f'native{l}-1600.json')
def features(l):
    key='OID'if l==5 else'OBJECTID'
    ids=j('aqids'+str(l))['objectIds']
    other=j(f'aqdata{l}')['features']+(j(f'aqend{l}')['features']if l in (1,2,6)else [])
    indexed={t['attributes'][key]:t for t in other}
    assert len(set(ids))==len(ids)==len(other)==len(indexed)
    for offset in range(0,len(ids),1600):
        file=f'native{l}-{offset}.json'
        a=j(file[:-5])
        assert a['spatialReference']['wkid']==2193
        for d in a['features']:
            v=d['attributes']
            oid=v[key];w=indexed.pop(oid)
            assert w['attributes']==v and oid in ids
            yield oid,v,d['geometry'],w['geometry'],file
    assert not indexed
WORDS={'Agg':'Aggregate','Lst':'Limestone','Sand':'Sand','Pum':'Pumice','Clay':'Clay','Rrap':'Riprap','Mst':'Mudstone','Sst':'Sandstone','Dim':'Dimension stone','Mn':'Manganese','Au':'Gold'}
def quarries():
    out=[]
    for l in (1,2,3,4,6):
        for oid,v,geom,world,file in features(l):
            east,north=geom['x'],geom['y']
            lon,lat=TO.transform(east,north)
            x,y=world['x'],world['y']
            cross=round(G.inv(lon,lat,x,y)[2],5)
            if l==6:
                name=v['Site_Name'];status='Name only'
                pe,pn=v['EAST_NZTM'],v['NORTH_NZTM']
                rawtext=v['Commodities']
                products=[a.strip()for a in rawtext.split(';')if a.strip()]
                substance=', '.join(WORDS.get(c,c)for c in products)
                kind='GERM'
                scope='Working name'if re.search(r'\b(?:quarr(?:y|ies)|pits?)\b',name,re.I)and 'tailings'not in name.lower()else 'Context only'
                if (east,north)==(142328,3754955):scope='Repeated remote position'
                elif (pe,pn)!=(east,north):scope='Attribute conflict'
                code='NZG'
            else:
                name=v['NAME']or''
                status=v['ACTIVITY']
                pe,pn=v['NZTM_EAST'],v['NZTM_NORTH']
                assert (pe,pn)==(east,north)
                rawtext=substance=v['COMMODITY_TYPE']or v['COMMODITY_GROUP']or''
                kind=v['CLASS']or''
                scope={1:'Quarry',2:'Quarry',3:'Ancillary only',4:'Satellite'}[l]
                code='NZA'
            # GERM here has no working class. Keep names with an unresolved shoreline conflict off the map.
            if l==6 and oid in (898,1545,2646,2911,4414):
                assert scope=='Working name'
                scope='Check shoreline'
            site=code+'-'+str(l)+'-'+str(oid) if scope in ('Quarry','Satellite','Working name')else ''
            if site:
                assert (165<lon<180 or -177<lon<-175) and -48<lat<-34 and cross<.02
            out.append(dict(ref=str(l)+'-'+str(oid),site=site,layer=l,objectid=oid,q_index=v.get('Q_INDEX',''),
                name=name,alternate=' | '.join(v[k]for k in ('Prior_Site_Name_1','Prior_Site_Name_2')if v.get(k)),
                decision=scope,activity=status,kind=kind,file_status=v.get('FILE_STATUS',''),commodity=substance,raw=rawtext,
                group=v.get('COMMODITY_GROUP',''),east=east,north=north,printed_e=pe,printed_n=pn,
                offset_m=round(math.hypot(east-pe,north-pn),3),lon=round(lon,7),lat=round(lat,7),check_m=cross,
                source=v.get('Literature_references')or v.get('NOTE')or'',file=file,sha256=fp(file),
                url=MAP+'/'+str(l)+'/query?objectIds='+str(oid)+'&outFields=*&f=pjson'))
    assert len(out)==7300
    assert len({r['site']for r in out if r['site']})==sum(bool(r['site'])for r in out)
    return out
def relations(a):
    lookup=defaultdict(list)
    for r in a:
        if r['q_index']!='':lookup[r['q_index']].append(r)
    edges=[]
    for oid,v,geom,world,file in features(5):
        path,=geom['paths']
        start,end=path[0],path[-1]
        assert start==[v['START_E'],v['START_N']] and end==[v['END_E'],v['END_N']]
        def match(n,p):
            return [r for r in lookup[n]if [r['east'],r['north']]==p]
        u=match(v['Q_INDEX'],start)
        b=match(v['PRIMARY_Q'],end)
        length=sum(math.dist(a,b) for a,b in zip(path,path[1:]))
        assert abs(length-v['Shape_Length'])<.01
        edges.append(dict(id='L'+str(oid),kind=v['CLASS'],child=v['Q_INDEX'],parent=v['PRIMARY_Q'],
            x1=start[0],y1=start[1],x2=end[0],y2=end[1],length_m=round(length,2),
            from_ref=u[0]['ref']if len(u)==1 else'',to_ref=b[0]['ref']if len(b)==1 else'',
            file=file,sha256=fp(file),url=MAP+'/5/query?objectIds='+str(oid)+'&outFields=*&f=pjson'))
    return edges
def register(put,links,table):
    a=quarries()
    table('Vugg-Waikato-quarries.csv',a)
    table('Vugg-Waikato-relations.csv',relations(a))
    for f in files():links['waikato52/'+f]=url(f)
    for r in a:
        if not r['site']:continue
        key=r['site'].split('-')[0]
        title=r['name']or ('Unnamed quarry · '+str(r['objectid']))
        tag='AQA quarry'if key=='NZA'else'GERM working name'
        note='GNS · layer '+str(r['layer'])+' · OBJECTID '+str(r['objectid'])
        put(r['site'],key,r['lon'],r['lat'],'New Zealand','',title,r['activity'],r['commodity'],'',
            tag,r['url'],r['raw'],file='waikato52/'+r['file'],locator=note,nzref=r['ref'])
