"""Publish the frozen 15 km register, its report addresses and summary. --write regenerates."""
import csv,io,json,hashlib,sys
from pathlib import Path
from collections import Counter
here=Path(__file__).resolve().parent
root=here.parents[2]
def load(file):return json.loads((here/file).read_bytes())
def read(n):
    with (root/('Vugg-Overprint-'+n+'.csv')).open(encoding='utf8',newline='')as f:return list(csv.DictReader(f))
def write(name,b):
    if '--write'in sys.argv:name.write_bytes(b)
    else:assert name.read_bytes()==b,name
if '--write' not in sys.argv:
    receipts={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(root.glob('Vugg-Overprint-*.csv'))}
    assert len(receipts)==10 and receipts==json.loads((root/'provenance.json').read_bytes())['overprint_audits']
fits=load('screen.json')
districts=load('districts.json')
assert len(fits)==54 and len(districts)==36
def area(v):return v['box'].split(':',1)[1]
guides={area(fits[d['id']-1]):d for d in districts}
assert len(guides)==36 and set(guides)==set(map(area,fits))
assert all(d['url'].startswith('https://')for d in districts)
def table(name,records):
    f=io.StringIO()
    w=csv.DictWriter(f,fieldnames=list(records[0]),lineterminator='\n')
    w.writeheader()
    w.writerows(records)
    write(root/('Vugg-Overprint-'+name+'.csv'),f.getvalue().encode())
proofs=read('Alaska')
norway=read('Iveland')
assert len(proofs)==51 and len(norway)==13
paths={t['med_code']:t for t in proofs}
source=read('records')
contexts=read('context')
assert len(source)==len(contexts)==2851
ids={}
for t,v in zip(source,contexts):
    key=t['candidate'],t['source'],t['code']
    assert key not in ids
    assert all(t[k]==v[k]for k in ('candidate','source','code','original_row'))
    ids[key]=t,v
for row in norway:
    if row['med_code']:
        r=ids[row['candidate'],'MED',row['med_code']][0]
        assert r['original_row']==row['med_row'] and r['evidence']==row['med_status']
trials=read('trials')
assert len(trials)==4
for trial in trials:
    v=next(case for case in fits if case['tag']==trial['candidate'])
    change=v['trial']
    r=ids[v['tag'],'MED',trial['med_code']][0]
    assert change['code']==r['code'] and (r['evidence']=='unlisted')==change['add']
    assert int(trial['trial_positions'])==change['n']==v['n']+(1 if change['add']else -1)
    assert trial['trial']==change['state']=='band'
for code,a in paths.items():
    t=ids[a['candidate'],'MED',code][0]
    assert t['original_row']==a['med_row']and t['evidence']==a['med_status']
    assert float(a['offset_m'])<50
assert Counter(t['source']for t in fits)=={'MED':49,'MRDS':4,'VMS':1}
assert [sum(v['matched']>0 for v in fits),sum(v['matched'] for v in fits)]==[15,34]
assert [sum(v['relaxed']>0 for v in fits),sum(v['relaxed']for v in fits)]==[23,118]
assert sum(v['refit']in ('line','band')for v in fits)==39
assert len([v for v in fits if v['lost']])==16
assert sum(len(v['raw'])for v in fits)==7 and sum(bool(v['raw'])for v in fits)==6
assert sum(v['rawEdges']for v in fits)==20
assert len(set((r['source'],r['code'])for r in source))==2004
assert len(set(i for v in fits for i in v['ids']))==575
assert sum(v['n']for v in fits)==720
# Independently enumerate all full-list matches in the original-list trial.
import math
def project(v,r):
    phi=math.radians(v['lat'])
    k=math.radians(float(r['latitude']))
    a=math.radians(float(r['longitude'])-v['lon'])
    x=math.cos(k)*math.sin(a)
    y=math.cos(phi)*math.sin(k)-math.sin(phi)*math.cos(k)*math.cos(a)
    z=math.sin(phi)*math.sin(k)+math.cos(phi)*math.cos(k)*math.cos(a)
    d=math.hypot(x,y)
    s=6371.0088*math.atan2(d,z)/d if d else 0
    return x*s,y*s
full={(r['candidate'],r['listed_code'],r['unlisted_code']):r for r in read('original')}
pairs=read('pairs')
summary=[]
for v in fits:
    name=v['tag']
    d=guides[area(v)]
    same=[a['tag']for a in fits if a!=v and a['ids']==v['ids']]
    records=[(r,c) for (tag,s,k),(r,c) in ids.items() if tag==name]
    positive=[r for r,c in records if r['evidence']=='listed']
    assert {int(r['position'])for r in positive}==set(v['ids'])
    for r,c in records:
        if r['evidence']!='listed'or '|'not in r['strict_mapped_list']:continue
        for u,b in records:
            if u['evidence']!='unlisted'or u['strict_mapped_list']!=r['strict_mapped_list']or b['remaining_sha256']!=c['remaining_sha256']:continue
            km=math.dist(project(v,r),project(v,u))
            if km<=5:
                archived=full.pop((name,r['code'],u['code']))
                assert abs(float(archived['km'])-km)<.001 and archived['remaining_sha256']==c['remaining_sha256']
    for mode,k in [('original',len(v['raw'])),('exact',v['matched']),('relaxed',v['relaxed'])]:
        found=[p for p in pairs if p['candidate']==name and p['match']==mode]
        assert len(found)==k
        points=set()
        for p in found:
            for field in ('listed','unlisted'):
                t=ids[name,v['source'],p[field+'_code']][0]
                assert t['evidence']==field and t['position']not in points
                points.add(t['position'])
    line={k:v[k]for k in ['tag','source','box','mineral','name','lon','lat','type','n','total','span','width','bearing','families','repeat','tested','richer','refit','movable','narrow','matched','relaxed','rawEdges','faultN']}
    line.update(original_pairs=len(v['raw']),failed_families='|'.join(map(str,v['lost'])),same_support='|'.join(same),
        region=d['place'],reading=d['reading'],next_test=d['ask'],locator=d['ref'],url=d['url'],
        open='https://syntaxswine.github.io/mineral-globe/#mineral-layers/overprint/'+name)
    summary.append(line)
assert not full
table('cases',summary)
pack=dict(edition=json.loads((root/'provenance.json').read_bytes())['payload_sha256']['network.gz'],
          guides=guides,iveland=norway,alaska={code:[a['ardf_id'],a['pdf_page'],a['ore_field'],a['interpretation'],a['source']]for code,a in paths.items()})
write(here/'fieldnotes.json',(json.dumps(pack,ensure_ascii=False,separators=(',',':'))+'\n').encode())
print('Checked 54 candidates, 36 windows, 20 original edges, seven disjoint within-case pairs, 51 USGS readings, 13 Norwegian references and four sensitivity tests.')

# Reconstruct the bipartite graphs from public CSVs. Certify each maximum with
# a vertex cover of the same size, independently of the JS matching traversal.
def verify_rematch():
    from collections import defaultdict
    from math import radians, sin, cos, asin, sqrt, atan2, dist
    def project(center, point):
        x,y=map(radians,center)
        a,b=map(radians,point)
        d=a-x
        arc=2*asin(sqrt(sin((b-y)/2)**2+cos(y)*cos(b)*sin(d/2)**2))
        az=atan2(sin(d)*cos(b),cos(y)*sin(b)-sin(y)*cos(b)*cos(d))
        return 6371.0088*arc*sin(az),6371.0088*arc*cos(az)
    def certificate(edges,pairs):
        left,right=zip(*pairs)if pairs else ((),())
        assert len(set(left))==len(set(right))==len(pairs)
        assert pairs<=edges and not set(left)&set(right)
        # Alternating paths from every unmatched left-side vertex.
        a={i for i,j in edges}-set(left)
        b=set()
        while True:
            prev=len(a)
            b.update(j for i,j in edges if i in a)
            a.update(i for i,j in pairs if j in b)
            if len(a)==prev:break
        cover=({i for i,j in edges}-a)|b
        assert len(cover)==len(pairs)and all(i in cover or j in cover for i,j in edges)
    cases={r['tag']:(float(r['lon']),float(r['lat'])) for r in read('cases')}
    ctx={(r['candidate'],r['code']):r['remaining_sha256'] for r in read('context')}
    by=defaultdict(dict)
    for r in read('records'):
        tag,c=r['candidate'],r['code']
        xy=project(cases[tag],(float(r['longitude']),float(r['latitude'])))
        terms=set(filter(None,r['strict_mapped_list'].split('|')))
        by[tag][c]=(r['position'],r['evidence'],terms,xy,ctx[tag,c])
    audit=read('rematch')
    assert len(audit)==162 and sum(map(len,by.values()))==2851
    for rule in ('original','exact','relaxed'):
        graphs={};used=defaultdict(set);possible=defaultdict(set)
        for t in audit:
            if t['rule']!=rule:continue
            tag=t['candidate'];v=by[tag];edges={}
            for i,(p,flag,x,point,h)in v.items():
                if flag!='listed':continue
                for j,(q,role,y,other,g)in v.items():
                    if role!='unlisted' or dist(point,other)>5:continue
                    n=len(x&y)
                    if n<2 or 3*n<2*len(x|y):continue
                    if rule!='relaxed' and x!=y:continue
                    if rule=='original' and g!=h:continue
                    edges[i+'/'+j]=(p,q)
                    for pos in (p,q):possible[pos].add(tag)
            assert len(edges)==int(t['eligible_edges'])
            picks={}
            for name in ('selected','retained','rematched','exclusive'):
                pairs={edges[k]for k in t[name+'_ids'].split('|')if k}
                assert len(pairs)==int(t[name])
                picks[name]=pairs
            for p,q in picks['selected']:
                for pos in (p,q):used[pos].add(tag)
            graphs[tag]=(set(edges.values()),picks)
        assert graphs.keys()==cases.keys()
        for tag,(edges,picks) in graphs.items():
            def keep(pairs,users):
                return {(i,j)for i,j in pairs if (users[i]|users[j])<={tag}}
            assert keep(picks['selected'],used)==picks['retained']
            certificate(edges,picks['selected'])
            certificate(keep(edges,used),picks['rematched'])
            certificate(keep(edges,possible),picks['exclusive'])
    print('Verified 486 maximum matchings against equal-size covers and 162 fixed exclusions.')
if '--write'not in sys.argv:verify_rematch()
