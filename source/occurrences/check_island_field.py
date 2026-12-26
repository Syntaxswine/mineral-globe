"""Independent checks on the island field book, satellite fit and supplement."""
from collections import Counter,defaultdict
from decimal import Decimal
from fractions import Fraction
import hashlib
from itertools import combinations
from pathlib import Path
import re

ROOT=Path(__file__).resolve().parents[2]

def verify(data,rows,table,manifest):
    d=data['shore']
    registry={q['file']:q for q in table('Vugg-regional-sources.csv')}
    assert {k:len(v) for k,v in d.items()}==dict(cores=28,controls=59,walls=4,sections=6,readings=89,means=30)
    for k,records in d.items():
        fn='Vugg-Shore-'+k+'.csv'
        assert manifest['audits'][fn]==hashlib.sha256((ROOT/fn).read_bytes()).hexdigest()
        assert table(fn)==[{n:str(x) for n,x in r.items()} for r in records]
        for q in records:
            if k=='walls':
                assert q['layer_sha256']==registry['bmstrata.geojson']['sha256']
                assert q['reading'].startswith('Manual')
            elif k=='controls':
                assert q['scene_sha256']==registry[q['file']]['sha256']
            elif q['file']:
                rec=registry[q['file']]
                assert q['file_sha256']==rec['sha256']
                assert q['url']==rec['input_or_query']+'#page='+str(q['page'])
            else:assert k=='sections' and q['url'].startswith('https://repository.si.edu/')
    refs=defaultdict(list)
    for q in d['cores']+d['walls']:
        if q['site']:refs[q['site']].append([q['lon'],q['lat']])
        else:assert q['kind']=='Proposed'
    plotted={k:[r[:2]] for k,r in rows.items() if k.startswith(('KYQ-','BMQ-'))}
    for i,x,y in data['extra']:
        site=data['rows'][i][7]
        if site in plotted:plotted[site].append([x,y])
    assert plotted==refs and len(plotted)==14 and sum(map(len,plotted.values()))==24
    assert set(plotted).isdisjoint(data['pointChanges'])
    for key in refs:
        assert data['regional'][key]['shore']==key
        assert rows[key][4]==('Limestone' if key.startswith('BM') else '')
    assert Counter(r['kind'] for r in d['cores'])=={'Active':11,'Completed':6,'Not active':3,'Proposed':8}
    assert max(r['fit_shift_m'] for r in d['cores'])==12.1
    assert [v['object_id'] for v in d['walls']]==[448,448,387,452]
    for r in d['walls']:
        numbers=list(map(Decimal,re.findall(r'\d+(?:\.\d+)?',r['dms'])))
        y,m,s,x,n,t=numbers
        assert (r['lon'],r['lat'])==(round(float(-x-n/60-t/3600),6),round(float(y+m/60+s/3600),6))
    raw=d['readings']
    means=d['means']
    assert len({a['id'] for a in raw})==89 and sum(q['star'] for q in raw)==46
    assert sum(r['n'] for r in means)==69 and sum(r['star'] for r in means)==18
    assert [r['id'] for r in means if not r['n_matches']]==['15','19']
    for r in means:
        assert r['paper_sha256']==registry['pr22.pdf']['sha256']
        prefix=re.match(r'\d+',r['id'])[0]
        candidates=[v for v in raw if re.fullmatch(prefix+'[a-z]?_[A-Z]',v['id'])]
        assert ' '.join(v['id'] for v in candidates)==r['pool']
        ok=[]
        for group in combinations(candidates,r['n']):
            if all(abs(sum(Fraction(v[f]) for v in group)/r['n']-Fraction(r[f]))<=Fraction(1,100)
                   for f in ('o18','h2','water_uL_g')):
                ok.append(' + '.join(v['id'] for v in group))
        assert len(ok)==r['n_matches']<=1 and ' | '.join(ok)==r['content_matches']==r['isotope_matches']
        assert bool(r['star'])==all(not r[f] for f in ('Ta','Tb','Tc'))
    assert means[11]['oxygen_only']=='15_A + 15b_B + 15b_C + 15c_A + 15c_B'
    assert means[11]['hydrogen_content']=='15_A + 15b_A + 15b_B + 15c_A + 15c_B'
    assert means[15]['alternate']=='19_A + 19_B + 20_A'
    trio=[v for v in raw if v['id'] in ('19_A','19_B','20_A')]
    assert len(trio)==3 and {v['depth_mm'] for v in trio}=={'1010.50'}
    assert sum(Decimal(v['water_uL_g']) for v in trio)/3==Decimal('1.14')
    assert sum(Decimal(v['water_uL_g']) for v in trio[:2])/2==Decimal(means[15]['water_uL_g'])==Decimal('.59')
    print('Island field book · 24 positions, 51 fit points, 89 isotope rows and 30 means checked')

def sources(table):
    import island_field as s
    import numpy as np
    from pyproj import Transformer
    import check_island_cases
    check_island_cases.check(Path('.'))
    rebuilt=s.build()
    for name,values in rebuilt.items():
        assert table('Vugg-Shore-'+name+'.csv')==[{k:str(x) for k,x in r.items()} for r in values]
    # Reconstruct the affine maps from the public control table alone.
    fits={}
    for f in s.SCENES:
        pts=[v for v in table('Vugg-Shore-controls.csv') if v['file']==f and v['retained']=='1']
        X=np.array([[int(q['x']),int(q['y']),1] for q in pts])
        Y=np.array([[int(q['col']),int(q['row'])] for q in pts])
        fit=np.linalg.solve(X.T@X,X.T@Y)
        assert max(abs(np.linalg.norm(X@fit-Y,axis=1)*10-np.array([float(q['residual_m']) for q in pts])))<=.00501
        fits[f]=fit
    wgs=Transformer.from_crs(4326,32617,always_xy=True)
    for v in rebuilt['cores']:
        p=[v['x'],v['y'],1]
        x,y=p@fits['kyjune.rgb']
        assert np.linalg.norm(wgs.transform(v['lon'],v['lat'])-np.array([461115+10*x,2144025-10*y]))<.81
        assert abs(np.linalg.norm(p@fits['kysept.rgb']-[x,y])*10-v['fit_shift_m'])<.05001
    print('Replayed two image fits and archived sections. Four Smithsonian exposures require manual source review.')
