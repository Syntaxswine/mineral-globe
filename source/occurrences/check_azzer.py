"""Independent export checks for historical location tests and inclusion records."""
from collections import Counter,defaultdict
import hashlib
from pathlib import Path

def verify(data,rows,table,manifest,original):
    d={}
    for k in 'deposits trials surfaces reviews farms diamonds output gas leach ions inland thermal growth archive comparisons events sources'.split():
        name='Vugg-Azzer-'+k+'.csv'
        assert hashlib.sha256((Path(__file__).resolve().parents[2]/name).read_bytes()).hexdigest()==manifest['audits'][name]
        d[k]=table(name)
    assert [len(v)for v in d.values()]==[1084,3798,3798,504,39,37,7,15,51,30,10,5,11,10,50,21,25]
    out={k:[{c:x for c,x in r.items()if x and c!='passage_sha256'}for r in v]
         for k,v in d.items()if k not in ('sources','trials','surfaces')}
    old={r['position']:r for r in table('Vugg-Kafubu-earlier.csv')}
    assert [r['position']for r in d['reviews']]==list(old)
    nearby=[]
    for k,expected in [('trials',[69,9,28,44,0,12]),('surfaces',[72,10,32,43,1,13])]:
        packed=defaultdict(list)
        hits=set()
        for r in d[k]:
            p=r['position']
            shift=float(r['offset_deg'])
            assert shift==len(packed[p])/2-2
            assert abs(float(r['trial_lon'])-shift-float(old[p]['lon_decimal']))<1e-7
            assert float(r['lat'])==float(old[p]['lat_decimal'])
            counts=[int(r['within_'+str(i)+'km'])for i in [1,3,5,10]]
            assert counts==sorted(counts)
            assert bool(counts[-1])==bool(r['nearest'])==bool(r['distance_m'])
            if counts[1]:hits.add((p,shift))
            packed[p].append([r['nearest'],r['distance_m']])
        assert len(packed)==422 and all(len(v)==9 for v in packed.values())
        assert [sum((p,t)in hits for p,r in old.items()if r[field]==cond)
                for field,cond in [('comparison','Within 1 arcsecond'),('comparison','Decimal only'),
                                   ('offset','Near +1° longitude')]for t in [0,-1]]==expected
        out[k]=dict(packed)
        nearby.append(hits)
    assert data['azzer']==out
    leads=[old[r['position']]for r in d['reviews']if r['original']]
    assert len(leads)==19 and len({(r['lon_decimal'],r['lat_decimal'])for r in leads})==18
    assert sum(r['focus']=='Additional surface lead'for r in d['reviews'])==29
    farms={r['id']:r for r in d['farms']}
    assert [r['position']for r in d['reviews']if r['farm']]==['1073','1076','1084','1146']
    for r in d['reviews']:
        p=r['position']
        assert bool(r['near'])==all((p,0)not in h and(p,-1)in h for h in nearby)
        if r['farm']:
            f=farms[r['farm']]
            assert f['position']==p and float(f['west_m'])==float(f['survey_m'])==0<float(f['reported_m'])
    assert [r['position']for r in d['reviews']if r['focus']=='Commodity conflict']==['1173']
    assert sum(int(r['treated_kt'])for r in d['output'])==33813
    assert sum(int(r['recovered_ct'])for r in d['output'])==13743234
    assert all(int(r['CH4_mol_pct'])+int(r['N2_mol_pct'])==100 for r in d['gas'])
    assert Counter(r['stage']for r in d['gas'])=={'Ag–Hg':10,'Co–As':5}
    assert d['gas'][5]['mode']=='C'
    assert sum(bool(r['numeric'])for r in d['leach'])==43
    assert sum(bool(r['recalculated'])for r in d['leach'])==19
    assert [r['id']for r in d['leach']if r['comparison']=='Outside rounding']==['L1-12','L2-16']
    assert sum(int(x)for r in d['thermal']for x in r['N'].split(','))==118
    checks={r['id']:r for r in d['comparisons']}
    assert set(checks)=={r['position']for r in d['reviews']if r['original']or r['near']}
    assert checks['338']['west_to_ref_m']=='356217' and checks['338']['deposit_ref']=='T159-17'
    assert checks['1038']['west_to_ref_m']=='32533' and checks['1038']['nearest']=='AFR-ZAF081'
    assert checks['1173']['reference']=='AFR-ZAF095' and 'held' in checks['1173']['reference_status']
    assert checks['309']['nearest']=='AFR-GHA014' and checks['309']['reference']=='AFR-GHA008'
    assert Counter(r['operation']for r in d['events'])=={'Lefa':16,'Leeuwpan':5}
    if original:
        import azzer
        assert azzer.datasets()==d
        assert azzer.compact(d)==data['azzer']
