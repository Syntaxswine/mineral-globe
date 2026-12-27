"""Check Romanian source joins, growth, PDF drawing geometry and plotted chemistry."""
from collections import Counter
import csv,json,hashlib

def verify(data,rows,table,manifest,original):
    import carpath as a,carpath_studies as m
    csv.field_size_limit(max(csv.field_size_limit(),16000000))
    t={}
    for k in m.NAMES:
        name='Vugg-Carpath-'+k+'.csv'
        assert hashlib.sha256((a.ROOT/name).read_bytes()).hexdigest()==manifest['audits'][name]
        t[k]=table(name)
    assert data['carpath']==m.public(t)
    mapped={r['site']:r for r in t['sites']if r['action']=='map'}
    assert len(mapped)==325 and set(mapped)=={k for k in rows if k.startswith(('ROM-','ROX-'))}
    assert len(t['sites'])==len(t['areas'])==331
    assert Counter(v['reason']for v in t['sites'])=={'':325,'Gas':4,'Exploration':2}
    assert sum(r['review'].startswith('End')for r in mapped.values())==27
    assert sum(bool(r['energy_object'])for r in t['sites'])==20
    for k,r in mapped.items():
        assert r['municipality'] and r['county'] and rows[k][:2]==[float(r['lon']),float(r['lat'])]
    assert len(t['facilities'])==97 and {r['facility']:r['site']for r in t['facilities']if r['site']}==a.PLACEMENTS
    assert set(a.PLACEMENTS.values())<=set(mapped)
    assert len(t['stone'])==13 and [r['inside']for r in t['stone']if r['inside']]==['ROM-17690','ROM-2441','ROM-418','ROM-7681']
    assert len(t['overlaps'])==5 and len(t['events'])==8
    assert len(t['growth'])==16 and len(t['summaries'])==20
    assert [r['assemblage']for r in t['sequence']]==['BU_5','MTM_7','MTM_4','MTM_2','A2','MTM_1','MTM_8','']
    assert len(t['panels'])==12 and max(float(r['grid_residual_pt'])for r in t['panels'])<.05
    assert len(t['legend'])==166 and len(t['marks'])==967 and len(t['values'])==1934
    assert Counter(r['match']for r in t['marks'])=={'Unique legend style':712,'No matching style':130,'Shared thermal legend only':102,'Repeated label':12,'Ambiguous style':11}
    assert sum('Solid contamination' in r['flags']for r in t['marks'])==4
    assert sum(r['unit']=='ppm'for r in t['values'])==780
    assert Counter(r['qualifier']for r in t['values'])=={'lower bound':18,'axis disputed':37,'plot estimate':1879}
    assert Counter(r['id']for r in t['values'])=={r['id']:2 for r in t['marks']}
    assert not any(r['legend']for r in t['marks']if r['panel'].startswith('RM-')and r['panel']!='RM-T')
    assert [float(r['estimate'])for r in t['values']if r['id']=='RF-K-c442']==[17170,9391]
    if original:
        assert json.loads(m.pack(list(m.glyphs())))==m.j('glyphv')
        fresh=m.datasets({k:m.strings(v)for k,v in a.assemble(refresh=True).items()})
        for k in t:assert t[k]==fresh[k],k
    print('Romania · 325 mapped, 24 USGS references, 16 growth relations, 20 reported summaries, 967 poster marks.')
