"""Check the NSW join independently from the frozen public WFS responses."""
from collections import Counter,defaultdict
import hashlib
import json
import math
from pathlib import Path
import xml.etree.ElementTree as ET
from zipfile import ZipFile
from urllib.parse import parse_qs,urlparse

ROOT=Path(__file__).resolve().parents[2]
def verify(data,rows,table,manifest):
    for name in ('Vugg-NSW.csv','Vugg-NSW-commodities.csv','Vugg-Broken-Hill.csv','NSW-survey.zip'):
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==manifest['audits'][name]
    src={r['file']:r for r in table('Vugg-regional-sources.csv')}
    entries=table('Vugg-NSW.csv')
    tiers=table('Vugg-NSW-commodities.csv')
    with ZipFile(ROOT/'NSW-survey.zip') as z:
        note=z.read('SOURCES.txt').decode()
        assert 'CC BY 4.0' in note
        def read(name):
            b=z.read(name)
            assert src[name]['sha256']==hashlib.sha256(b).hexdigest() and len(b)==int(src[name]['bytes'])
            assert src[name]['input_or_query'] in note and src[name]['sha256'] in note
            return b
        def layer(k):
            raw=json.loads(read('gs-'+k+'.json'))
            n=int(ET.fromstring(read('gs-'+k+'-hits.xml')).attrib['numberMatched'])
            assert len(raw['features'])==raw['numberReturned']==raw['numberMatched']==n
            assert len({r['id'] for r in raw['features']})==n
            assert raw['crs']['properties']['name'].endswith('::4283')
            return raw['features']
        mines,occ,commodities=[layer(k) for k in ('mine','occ','com')]
    assert [len(mines),len(occ),len(commodities)]==[13811,30710,33846]
    assert len(entries)==len(mines)==len({r['site'] for r in entries})
    assert Counter(a['decision'] for a in entries)=={
        'mapped':9177,'status outside working set':4463,'proposal or prospect in name':98,
        'historical area total':22,'check extraction versus facility':49,'project name only':2}
    # Check by literal resource URI, never by name, serial suffix or proximity.
    refs={m['properties']['specification_uri'] for m in mines}
    index={o['properties']['mine_uri']:i for i,o in enumerate(occ) if o['properties'].get('mine_uri')}
    assert len(index)==13808 and [k.rsplit('/',1)[1] for k in index.keys()-refs]==['180522']
    available={i+1 for i,c in enumerate(commodities) if c['properties'].get('mine_uri') in refs}
    assert len(tiers)==len(available)==16096
    labels=defaultdict(list)
    def target(url):
        return parse_qs(urlparse(url).query)['resourceID'][0]
    for d in tiers:
        i=int(d['commodity_row'])
        available.remove(i)
        c=commodities[i-1]
        a=c['properties']
        assert a['mine_uri']==d['mine_uri'] and d['site']=='NSW-'+a['mine_uri'].rsplit('/',1)[1]
        assert occ[index[d['mine_uri']]]['properties']['specification_uri']==d['occurrence_uri']==a['mineralOccurrence_uri']
        assert a['commodityRank']==d['rank'] and (a['commodity'] or '')==d['label']
        assert c['id']==target(d['url']) and c['id'].split('.')[-1]==d['code']
        labels[d['site']].append([int(d['rank']),d['code'],d['label']])
    assert not available
    def xy(f):
        return f['geometry']['coordinates'] if f['geometry'] else []
    def check_fields(r,tag,f):
        for field,s in [('name','name'),('method','observationMethod'),('accuracy','positionalAccuracy'),('source','source')]:
            assert r[tag+'_'+field]==(f['properties'].get(s) or '')
        assert [float(r[tag+'_'+x]) for x in ('lon','lat') if r[tag+'_'+x]]==xy(f)
        assert target(r[tag+'_url'])==f['id']
    included=set()
    for r in entries:
        k=r['site']
        f=mines[int(r['mine_row'])-1]
        a=f['properties']
        assert k=='NSW-'+f['id'].split('.')[-1]
        assert r['status']==(a.get('status') or '') and r['mine_uri']==a['specification_uri']
        check_fields(r,'mine',f)
        j=index.get(r['mine_uri'])
        if j is not None:
            o=occ[j]
            assert r['occ_mine_uri']==r['mine_uri'] and int(r['occ_row'])==j+1
            assert r['summary']==(o['properties'].get('commodity') or '')
            check_fields(r,'occ',o)
        else:
            assert not any(r[x] for x in ('occ_url','occ_row','occ_mine_uri','summary','rank_labels'))
        if r['decision']!='mapped':
            assert k not in rows and not r['basis'] and not r['latitude'] and not r['longitude']
            continue
        included.add(k)
        m=rows[k]
        info=data['regional'][k]['nsw']
        assert info['products']==sorted(labels[k])
        assert m[3]=='Australia' and m[6]==a['status']
        assert a['status'] in ('closed','care and maintenance','operating continuously','operating intermittently')
        assert m[4]==', '.join(dict.fromkeys(t[2].capitalize() for t in info['products'] if t[2]))
        point=xy(f)
        assert info['basis']==r['basis']==('mine' if point else 'occ')
        if not point:
            assert j is not None and o['properties']['mineName']==a['name']==o['properties']['name']
            point=xy(o)
        assert [float(r['longitude']),float(r['latitude'])]==m[:2] and all(math.isclose(u,v,abs_tol=.00003) for u,v in zip(m,point))
        if r['difference_m']:
            assert j is not None and xy(o)!=xy(f) and info['distance']==int(r['difference_m'])
        assert info['map']==r['map_interior'] and ' | '.join(info['notes'])==r['flags']
    assert {k for k in rows if k.startswith('NSW-')}==included
    assert sum(r['basis']=='occ' for r in entries)==143
    assert sum(bool(r['difference_m']) for r in entries)==6
    assert not rows['NSW-181037'][4] and 'NSW-180522' not in rows
    assert rows['NSW-181600'][4]=='Zinc, Lead, Silver'
    assert 'NSW-219914' not in rows and 'NSW-140052' not in rows
    event=table('Vugg-Broken-Hill.csv')
    assert [{k:str(v) for k,v in a.items()} for a in data['brokenHill']]==event
    assert len(event)==20 and all(t['record']=='NSW-181600' for t in event)
    assert event[13]['value']=='>300' and event[14]['value']=='>25'
    print('NSW survey archive · 13,811 mine decisions, 16,096 ranked links, 143 occurrence references and 20 late vein notes verified.')
