"""Reconcile cadastre, independent queries, digitized temperatures and published cells."""
import csv,json,zlib
from collections import Counter,defaultdict
from decimal import Decimal
from pathlib import Path

def verify(data,rows,table,manifest,original):
    import nemunas as g
    d={}
    for k in g.NAMES:
        name='Vugg-Nemunas-'+k+'.csv'
        assert g.sha((g.ROOT/name).read_bytes())==manifest['audits'][name]
        d[k]=table(name)
    assert list(map(len,d.values()))==[2014,247,2014,10,10,7,3,35,6,9,13,11,288]
    assert data['nemunas']==g.compact(d)
    for k,v in d.items():
        if k!='sources':assert len(v)==len({r['id']for r in v})
    assert len({r['file']for r in d['sources']})==288
    areas={r['id']:r for r in d['areas']}
    assert len({r['top_id']for r in areas.values()})==2014
    assert Counter(v['review']for v in areas.values())=={'Worked':187,'Abandoned':562,'No pit code':17,'No return':21,'Quarry':1227}
    assert {r['site']for r in areas.values()if r['site']}=={k for k in rows if k.startswith(('LTQ-','LTP-'))}
    assert Counter(r['world_conflict']for r in areas.values()if r['world_conflict'])=={'LV':6,'BY':3}
    assert sum(bool(r['label'])for r in areas.values()if r['code']=='ek0')==81
    assert len({r['municipal']for r in areas.values()if r['site']})==55
    assert sum(not r['material']for r in areas.values()if r['site'])==1223
    assert {r['id']for r in areas.values()if r['code']=='ek0' and r['material']}=={'L624849','L625375','L634571','L635427'}
    assert len({r['older_id']for r in areas.values()if r['older']in ('kn','ku')})==688
    assert Counter(r['older']for r in areas.values()if r['permit']=='+' and r['site'])=={'kn':176,'ku':110}
    labels={r['id']:r for r in d['labels']}
    assert sum(bool(t['parent'])for t in labels.values())==212
    for r in areas.values():
        assert float(r['municipal_m'])>0 and float(r['edge_m'])>0
        assert abs(float(r['area_m2'])-float(r['dbf_m2']))<.72
        for k in r['label_ids'].split():
            assert labels[k]['parent']==r['id'] and labels[k]['name']==r['label']
        if not r['site']:
            assert r['code']=='ed0'and not r['material']and r['older']in ('','-')
            continue
        if r['code']=='ed0':assert r['older']in ('kn','ku')and r['material']=='Peat'
        assert rows[r['site']][:5]==[float(r['lon']),float(r['lat']),r['name'],'Lithuania',r['material']],r['id']
    for t in d['outlines']:
        rings=json.loads(t['paths'])
        assert rings and all(line[:2]==line[-2:]and len(line)%2==0 for line in rings)
        assert len(json.loads(t['labels']))==len(areas[t['id']]['label_ids'].split())
    yb={r['facility']:r for r in table('Vugg-Yearbook.csv')if r['country']=='Lithuania'}
    assert len(yb)==10
    for t in d['yearbook']:
        assert t['site']==yb[t['id']]['site']==g.PLACE.get(t['id'],'')
        assert all(k in areas for k in t['candidates'].split())
        if t['site']:assert areas[t['candidates']]['site']==t['site']
    assert sum(int(r['listings'])for r in d['peat'])==164
    assert sum(Decimal(r['area_ha'])for r in d['peat'])==Decimal('36445.31')
    assert sum(Decimal(r['ended_ha'])for r in d['peat'])==Decimal('593.03')
    assert sum(int(r['samples'])for r in d['inclusions'])==14
    counts=defaultdict(list)
    for r in d['bars']:
        counts[r['parent']].append(int(r['frequency']))
        assert round((int(r['base_px'])-int(r['top_px']))/float(r['px_per_count']))==int(r['frequency'])
    # Hand read separately from Figure 4, including the partially labelled right edge of a.
    assert counts=={'A':[3,1,4,13,4,1,1,4,6,1],'B':[4,9,14,19,17,10,29,24,6,4,3],'C':[6,4,10,7,14,12,22,17,6,6,1,2,2,2]}
    assert sum(int(r['frequency'])for r in d['bars']if r['position']!='Within')==50
    assert sum(bool(t[k])for t in d['water']for k in g.WATER_COLS)==67
    assert [r['SO4']for r in d['water']]==['1.292','0.652','0.603','0.121','0.61','0.125']
    for t in d['baltic']:
        series=sorted(map(lambda x:-float(x),t['Tm_ice_C'].split()))
        for x,y in zip(series,t['conditional_wt_NaCl_eq'].split(' to '),strict=True):
            assert abs(x*(1.78+x*(-.0442+.000557*x))-float(y))<=.0000051
    for r in d['museum']:
        if r['sum_wt']:
            assert sum(Decimal(r[k]or 0)for k in ('Bi2O3_wt','SO3_wt','calculated_H2O_wt'))==Decimal(r['sum_wt'])
    if not original:return
    for t in d['sources']:
        p=Path(t['path'])
        assert p.stat().st_size==int(t['bytes'])and g.digest(p)==t['sha256'],p
        if t['crc32']:
            crc=0
            with p.open('rb')as fp:
                while chunk:=fp.read(1024*1024):crc=zlib.crc32(chunk,crc)
            assert crc==int(t['crc32']),p
    # Separate direct point requests check the intersections with ambiguous group membership.
    single=0
    for area in areas.values():
        tokens=area['test'].split()
        if len(tokens)!=3:continue
        hits=g.j(tokens[-1])['features']
        assert sorted(str(v['attributes']['OBJECTID'])for v in hits)==sorted(area['older_id'].split())
        single+=1
    assert single==186
    assert d==g.datasets()
