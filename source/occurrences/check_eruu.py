"""Audit Mongolia additions independently of the map builder."""
from collections import Counter
from decimal import Decimal as Dec
from pathlib import Path
import re,json

def verify(data,rows,table,manifest,original):
    import eruu as e
    d={}
    for k in e.NAMES:
        name='Vugg-Eruu-'+k+'.csv'
        assert e.sha((e.ROOT/name).read_bytes())==manifest['audits'][name]
        d[k]=table(name)
        if k!='sources':
            assert len(d[k])==len(set(r['id']for r in d[k]))
            assert all(re.fullmatch('[A-Za-z0-9-]+',r['id'])for r in d[k])
    assert list(map(len,d.values()))==[178,1925,1444,1075,7,3,70,11,17,10,11,32,6,12,8,60]
    assert data['eruu']==e.compact(d)
    ar={r['id']:r for r in d['archive']}
    assert len({v['fund']for v in ar.values()})==1790
    assert all('ng21-'+r['fund']in ar and r['note']for r in ar.values()if r['file']=='tz21.pdf')
    assert sum(r['file']=='tz21.pdf'for r in ar.values())==133
    assert not any(v['file']=='tz22.pdf'and v['serial']=='53'for v in ar.values())
    assert {k for k,v in ar.items()if 'Veins'in v['keywords']}=={'ng20-9078','tz20-9336'}
    assert ar['ng20-9078']['codes']=='XV-012304'and 'Underground'not in ar['ng20-9078']['keywords']
    assert ar['tz20-9318']['codes']=='MV-021404 | MV-021405'
    assert ar['ng22-9835']['codes']=='XV-016948 | MV-016947'
    assert ar['tz22-10016']['codes']=='MV-016947 | MV-022128'
    mine={r['id']:r for r in data['anas']['licences']}
    mapped={r['id']:r for r in d['sites']}
    assert set(r['site']for r in mapped.values())=={s for s in rows if s.startswith('MNF-')}
    accepted=set()
    for r in d['checks']:
        v=ar[r['entry']]
        assert r['token']in v['printed'].split(' | ')
        if r['decision']!='Feasibility link':continue
        k=r['code']
        assert k.startswith('MV-')and v['kind']=='Feasibility'and v['file']!='tz21.pdf'
        h=set(r['agreement'].split(' | '))
        assert {'Province','District'}<=h and h&{'Holder','Area name'}
        assert r['form']!='Suffix'or len(h)==4
        assert mine[k]['valid']==mine[k]['consistent']=='yes'and not mine[k].get('site')
        assert re.search('ашигла|олборл',r['term'],re.I)
        assert r['entry']in mapped[k]['entries'].split(' | ')
        accepted.add(k)
    assert accepted==set(mapped)-{'MV-016947'}
    assert sum(bool(r['entries'])for r in d['planning'])==330
    assert all(r['precision']=='Map sheet centre only'and 'site'not in r for r in d['planning'])
    points=d['corners']
    assert [v['dms']for v in points[:35]]==[v['dms']for v in points[35:]]
    assert max(abs(float(v[c]))for v in points for c in ('dx_sec','dy_sec'))<=.005
    g={v['id']:v for v in d['geometry']}
    from shapely.geometry import Polygon
    shell,hole=json.loads(g['MV-016947']['shape'])
    poly=Polygon(shell,[hole])
    assert poly.is_valid and len(hole)==27 and len(shell)==10
    assert round(e.a.ha(Polygon(hole)),2)==11.63
    assert [g[k]['area']for k in ('U4140','U4322')]==['636.361','568.834']
    balance=0
    for r in d['history']:
        balance+=Dec(r['change_ha'])
        assert balance==Dec(r['remaining_ha'])
    assert balance==Dec('649.01')
    prod={r['id']:r for r in d['production']}
    assert prod['P7779-2']['printed']=='90.8'and prod['P7779-2']['calculated']=='43.046'
    assert prod['P4525-1']['calculated']=='111914.879'and prod['P4525-1']['printed']=='11914.881'
    assert Dec(prod['P5041-3']['actual'])*1000==790100
    t={v['id']:v for v in d['inclusions']}
    assert sum(int(r['th_n'])for r in t.values())==79
    assert (t['I4']['th_n'],t['I4']['host'],t['I4']['th_mean_c'])==('1','Quartz','465')
    assert Counter(v['sample']for v in d['compositions'])=={v['sample']:4 for v in t.values()}
    assert d['gases'][4]['gas']=='Unmeasured'
    assert d['growth'][10]['kind']=='Unconfirmed'
    if not original:return
    for r in d['sources']:
        p=Path(r['path'])
        assert str(p.stat().st_size)==r['bytes']and e.sha(p.read_bytes())==r['sha256'],p
    fresh=e.datasets()
    for k in d:assert d[k]==fresh[k],k
    for r in e.a.polygons(''):
        k=r['CODE']
        if k not in mapped:continue
        m=mapped[k]
        p=e.Point(float(m['lon']),float(m['lat']))
        assert (poly if k=='MV-016947'else r['g']).contains(p)
        assert r['MIN_EN'].strip()==m['commodity']
    for r in prod.values():
        p=e.pages(r['file'][:-4])[int(r['pdf'])-1].replace(' ','').replace(',','.')
        assert ''.join(r[k]for k in ('base','actual','printed'))in p,r['id']
    print('Eruu: 1,925 entries, 178 references, 70 corners, 17 output rows and 79 homogenization measurements')
