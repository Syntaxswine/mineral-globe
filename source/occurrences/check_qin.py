"""Verify the two USGS distribution formats, facility choices and analytical units."""
from collections import Counter,defaultdict
from pathlib import Path
import hashlib,json,re

def replay():
    import qin as q,zipfile,subprocess,tempfile,pyogrio.raw as io,shapely as sh
    b=q.b
    for k,part in [('CHN','Exploration'),('INDOPAC','Development'),('INDOPAC','Exploration')]:
        layer=k+'_Mineral_'+part
        with zipfile.ZipFile(b.D/b.archive_file(k,'LayerPackages.zip'))as z:
            member,=[n for n in z.namelist()if n.endswith('/'+layer+'.lpkx')]
            raw=z.read(member)
        with tempfile.TemporaryDirectory(dir=b.D)as tmp:
            d=Path(tmp)
            f=d/'layer.7z'
            f.write_bytes(raw)
            subprocess.run(['tar','-xf',str(f),'-C',str(d),'p20'],check=True)
            gp,=(d/'p20').glob('*.gdb')
            meta,ids,geo,values=io.read(gp,layer=layer,return_fids=True)
        rows=list(q.raw(k,part))
        assert len(rows)==len(ids)
        issues=Counter()
        for (_,oid,r),fid,pt,v in zip(rows,ids,geo,zip(*values)):
            vals={key:(str(x).strip() if x is not None and str(x)!='nan'else '')for key,x in zip(meta['fields'],v)}
            if fid!=oid:issues['fid']+=1
            for key in set(r)|set(vals):
                if r.get(key)!=vals.get(key):issues[key]+=1
            p=sh.from_wkb(pt)
            if not (abs(p.x-float(r['Longitude']))<1e-6 and abs(p.y-float(r['Latitude']))<1e-6):issues['xy']+=1
        assert not issues,(layer,issues)

def ratio_screens(cells,checks):
    # Derive the tolerance from the exponent in the printed field, even for trailing zeros.
    from decimal import Decimal as D
    v=defaultdict(dict)
    for r in cells:v[r['analysis']][r['field']]=r['printed']
    weights={'Na':D('22.98976928'),'Li':D('6.94'),'K':D('39.0983')}
    for c in checks:
        a,b=c['field'].split('/')
        raw=v[c['analysis']]
        assert c['printed']==raw[c['field']]
        for tol in (5,10,15):
            if c['printed']=='-'or raw[a].startswith('<')or raw[b].startswith('<'):
                result='No comparison'
            else:
                p=D(c['printed'])
                q=D(raw[a])/D(raw[b])
                def fits(z):return abs(p-z)<=D(10)**p.as_tuple().exponent/2+z*tol/100
                if b=='Rb':result='Mass fits'if fits(q)else 'Outside'
                else:
                    i=int(fits(q))+2*int(fits(q*weights[b]/weights[a]))
                    result=['Neither','Mass only','Molar only','Both'][i]
            assert result==c['test'+str(tol)],(c['id'],tol)

def verify(data,rows,table,manifest,original):
    import qin as q
    d={}
    for key in q.NAMES:
        name='Vugg-Qin-'+key+'.csv'
        assert hashlib.sha256((q.ROOT/name).read_bytes()).hexdigest()==manifest['audits'][name]
        d[key]=table(name)
    assert data['qin']==q.compact(d)
    assert [len(v)for v in d.values()]==[1555,600,659,349,391,5,22,61,1220,183,14,8,12,13,23]
    sources={r['file']:r for r in d['sources']}
    for k,v in d.items():
        if k=='sources':continue
        assert len(v)==len({r['id']for r in v})and all(re.fullmatch('[A-Za-z0-9-]+',r['id'])for r in v)
        for r in v:
            if 'pdf'in r:
                assert r['source']==sources[r['file']]['source']+'#page='+r['pdf']
                assert re.fullmatch('[0-9a-f]{64}',r['passage_sha256'])
    p=d['projects']
    assert Counter(r['decision']for r in p)=={'Map project':195,'Check country':7,'Other category':141,'Hydrocarbons':174,'Exploration file':1037,'Tailings facility':1}
    for r in p+d['evidence']:
        fields=json.loads(r['references']).values()if 'references'in r else (r['ref1'],r['ref2'])
        for v in fields:
            if v.startswith('Source field withheld'):assert re.search('SHA256 [a-f0-9]{64}$',v)
            else:assert q.reference(v)==v
    project={r['site']:r for r in p if r['site']}
    assert len(project)==195 and len({r['iso']for r in project.values()})==14
    pair={q.ref(i)for i in q.MULTI}
    assert set(project)|pair=={k for k in rows if k.startswith('QIN-')}
    for k,r in project.items():
        assert rows[k][:2]==[float(r['lon']),float(r['lat'])]and rows[k][3]==r['country']
        assert r['iso']==r['point_iso']and r['commodity']==', '.join(filter(None,[r['minerals'],r['form']]))
    originals={r['entry']:r for r in table('Vugg-Baksan-features.csv')if r['inventory']=='CHN'}
    pos=d['positions']
    assert len(originals)==811 and len({r['uid']for r in pos})==573
    assert sorted(e for r in pos for e in r['entries'].split(' | '))==sorted(originals)
    extras=[(data['rows'][i][7],x,y)for i,x,y in data['extra']if data['rows'][i][7]in pair]
    assert len(extras)==6
    for r in pos:
        key=r['site']
        pt=[float(r[k])for k in ('lon','lat')]
        for e in r['entries'].split(' | '):
            assert pt==[float(originals[e][k])for k in ('lon','lat')]
        if key in pair:
            assert r['common']and r['accuracy']=='E'
            if r['ordinal']=='1':assert rows[key][:2]==pt
            else:assert (key,*pt)in extras
        else:assert not r['common']
    assert {r['id']for r in d['boundaries']}=={r['id']for r in pos}|{r['id']for r in project.values()if r['iso']=='CN'}
    f=d['facilities']
    assert Counter(r['decision']for r in f)=={'Provisional reference':58,'Existing reference':1,'No screen hit':164,'Review leads':119,'Hold for conflict':7}
    assert sum(bool(r['same_code'])for r in f)==88
    year={r['entry']:r for r in table('Vugg-Yearbook.csv')if r['code']=='CN'}
    assert sorted(year)==sorted(r['entry']for r in d['evidence'])
    assert sorted(year)==sorted(e.replace('-','_')for r in f for e in r['entries'].split())
    for r in f:
        for k in r['entries'].split():
            old=year[k.replace('-','_')]
            assert (old['facility'],old['site'])==(r['id'],r['site'])
    assert sum(int(r['tonnes'])for r in d['output'])==199700
    assert sum(int(r['images'])for r in d['galleries'])==370
    assert sum(r['ordered']=='yes'for r in d['growth'])==21
    v=defaultdict(dict)
    for c in d['cells']:
        v[c['analysis']][c['field']]=c['value']
        assert c['printed']==(c['value']or ('<'+c['limit']if c['limit']else '-'))
    assert len(v)==61 and all(len(r)==20 for r in v.values())
    assert Counter(c['flag']for c in d['cells']if c['role']=='Element')=={'Reported':501,'Below limit':475}
    checks=d['checks']
    ratio_screens(d['cells'],checks)
    assert Counter(c['test10']for c in checks)=={'Both':13,'Molar only':69,'Mass only':25,'No comparison':30,'Outside':9,'Mass fits':37}
    assert sum(all(c['test'+str(i)]=='Mass only' for i in (5,10,15))for c in checks)==23
    for c in checks:
        a,b=c['field'].split('/')
        nums=v[c['analysis']]
        if not nums[a]or not nums[b]:
            assert not c['computed']and not c['mass_ratio']
            continue
        weights={'Li':6.94,'Na':22.98976928,'K':39.0983}
        expected=float(nums[a])/float(nums[b])
        assert abs(float(c['mass_ratio'])-expected)<.000001
        if b!='Rb':expected*=weights[b]/weights[a]
        assert abs(float(c['computed'])-expected)<.000001
    assert sum(int(r['N'])for r in d['thermal']if r['N'].isdigit())==364
    assert sum(int(r['outside'])for r in d['limits'])==23
    for r in d['limits']:
        g=[a for a in d['analyses']if all(a[k]==r[k]for k in ('host','generation','deposit'))]
        assert len(g)==int(r['lines'])
        assert [a['id']for a in g if not float(r['thermal_low'])<=float(a['salinity'])<=float(r['thermal_high'])]==r['affected'].split()
    if original:
        replay()
        assert q.datasets()==d
    print('Checked 1,555 project records, 600 GIS positions, 391 reporting entries, 22 growth observations and 1,220 laser table cells.')
