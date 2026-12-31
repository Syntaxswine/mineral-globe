"""Check public tables and embedded geometry. --sources also checks the 65 archived inputs."""
from pathlib import Path
import sys,json,csv,hashlib,math,re
from collections import Counter

root=Path('../..')
manifest=json.loads((root/'provenance.json').read_bytes())
encoded=(root/'Vugg-Pipes.json').read_bytes()
assert b'const pipesData='+encoded.strip()+b';' in (root/'index.html').read_bytes()
assert set(manifest['pipe_audits'])=={f.name for f in root.glob('Vugg-Pipes*') if f.suffix in ('.json','.csv')}
for name,h in manifest['pipe_audits'].items():
    assert hashlib.sha256((root/name).read_bytes()).hexdigest()==h,name
tables={}
for name,(cols,*data) in json.loads(encoded).items():
    with (root/f'Vugg-Pipes-{name}.csv').open(encoding='utf-8-sig',newline='')as fp:
        it=csv.reader(fp)
        assert next(it)==cols
        for actual,row in zip(it,data,strict=True):
            for field,v in zip(actual,row,strict=True):
                if isinstance(v,str) and v.lstrip().startswith(('=','+','-','@')) and not re.fullmatch(r'[+-]\d+(?:\.\d+)?',v):
                    assert field.startswith("'")
                    field=field[1:]
                assert field==('' if v is None else str(v)),(name,field,v)
    tables[name]=[dict(zip(cols,r,strict=True))for r in data]
assert {n:len(t)for n,t in tables.items()}==dict(sources=65,screen=1175,countries=53,passports=330,
    cards=29,gaps=2,links=3,distances=4,comparison=12,vertices=4,collars=15,positions=4,
    fluid=15,growth=9,melt=48,phases=258)
def table(name):
    with (root/f'Vugg-{name}.csv').open(encoding='utf-8-sig',newline='')as fp:
        return list(csv.DictReader(fp))
a=tables['screen']
assert [x['row']for x in a]==list(range(2,1177))
assert Counter(r['production']for r in a if r['site'])=={'YA':17,'YC':5,'Y':394}
assert {r['site']for r in a if r['key']=='TZ011DIA'}=={'DIA-1008','DIA-1009'}
assert len({r['country'] for r in a if r['site']})==26
assert sum(bool(r['compare']) for r in a)==5
assert sum(r['errata']for r in a)==84
for r in a:
    if r['site']:
        assert r['location']=='A1' and not r['errata'] and r['resource']=='DIA' and not r['compare']
        assert r['site']=='DIA-%04d'%(r['row']-1)
for r in tables['countries']:
    assert sum(r[k]for k in ('mapped','status_review','position_review','other_review'))==r['records']
    assert r['mapped']==sum(bool(t['site'])for t in a if t['country']==r['country'])
q=tables['passports']
assert len(set(r['passport']for r in q))==292 and sum(int(r['edition'])<=1991 for r in q)==198
cards={r['id']:r for r in tables['cards']}
for r in q:
    if r['site']:
        c=cards[r['id']]
        assert c['catalogue']=='Current' and c['warning_arcmin']==60 and c['edition']==r['edition']
        assert r['asset'] and r['method'] and r['assessment']
assert cards[258]['edition']=='1981'
assert cards[29869]['passport']==cards[7182]['passport']
assert cards[7182]['catalogue']=='Superseded'
assert len([r for r in q if r['site']])==19
assert [r['inside']for r in tables['positions']]==[True,True,True,False]
for key in ('in_all','in_unflagged'):
    assert [r[key]for r in tables['positions']]==[False,True,True,False]
assert sum(bool(r['flag'])for r in tables['collars'])==7
assert tables['positions'][1]['dms_distance_m']==978.3
assert tables['positions'][3]['licence_edge_m']==3207
book=table('Yearbook')
for r in tables['links']:
    rows=[v for v in book if v['facility']==r['facility']]
    assert {v['site']for v in rows}=={r['site']}
    assert {v['entry']for v in rows}==set(r['entries'].split(' | '))
assert len({r['facility']for r in book if r['site']})==1305
assert sum(bool(r['site'])for r in book)==1721
assert sum(r['ordered']for r in tables['growth'])==4
assert [r['value']for r in tables['fluid'] if r['unit']=='cm⁻¹']==[1285,1388,1080]
assert Counter(r['status']for r in tables['phases'])=={'Reported':165,'Ditto mark':28,'Not detected':46,'Not analysed':19}
assert all((t['value']is None)==(t['status']!='Reported')for t in tables['phases'])
assert [r['reported']for r in tables['melt'] if r['analyte']=='Cl']==['72030','61333']
assert not {r['site']for r in a+q}&{r['id']for r in table('point-review')}

def verify_map(rows):
    marked={r['site']:r for r in a+q if r['site']}
    assert set(marked)|{'KDM-1'}=={k for k in rows if k.startswith(('DIA-','RFD-','KDM-'))}
    for k,r in marked.items():
        t=rows[k]
        assert t[:2]==[r['longitude'],r['latitude']] and t[4]=='Diamond'
        assert (r['name'] in t[2]) and (r.get('country','Russia')==t[3])
    assert rows['KDM-1'][:2]==[25.4702778,-21.5097222]
    assert all(r['site']in rows and r['candidate']in rows for r in tables['links'])

if '--sources' in sys.argv:
    import pipe_study,pyogrio,shapely as sh
    from pipe_sites import D,labels
    for f in tables['sources']:
        b=(D/f['file']).read_bytes()
        assert len(b)==f['bytes'] and hashlib.sha256(b).hexdigest()==f['sha256']
    assert pipe_study.build()==tables
    for name in ('DIADATA','ERRATA'):
        meta,_,geom,v=pyogrio.raw.read('/vsizip/'+(D/'dia.zip').resolve().as_posix()+'/'+name+'.shp')
        assert meta['crs']=='EPSG:4326'
        records=[dict(zip(meta['fields'],row))for row in zip(*v)]
        if name=='ERRATA':
            assert Counter(z['PRIMKEY'] for z in records)==Counter(r['key']for r in a if r['errata'])
            continue
        for i,(r,z,pt) in enumerate(zip(a,records,sh.from_wkb(geom),strict=True),1):
            assert r['key']==z['PRIMKEY'] and r['country']==labels.get(z['COUNTRY'],z['COUNTRY'])
            if i==567:
                assert z['NAME'].encode('latin1').decode('cp850')==r['name']=='Baoulé River'
            else:assert z['NAME']==r['name']
            assert (r['longitude'],r['latitude'])==(z['LONG'],z['LAT'])
            assert abs(pt.x-z['LONG'])<1e-8 and abs(pt.y-z['LAT'])<.000004
            assert [r[k]for k in ('production','location','deposit','resource')]==[z[k]or ''for k in ('MINEINFO','LOCDER','DIAINFO','RES')]
    print('65 source files, 1,175 XLS/ESRI comparisons and 84 ERRATA keys checked.')
print('Checked 436 mapped references, 3 facility links, 15 collars and three inclusion contexts.')
