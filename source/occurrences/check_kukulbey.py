"""Verify public rows against the shipped payload and optionally re-read original inputs."""
from collections import Counter
import sys
import kukulbey as k

def verify(data,rows,table):
    work=table('Vugg-Kukulbey-mines.csv')
    assert {r['site'] for r in work}=={key for key in rows if key.startswith('KUK-')}=={'KUK-1','KUK-2','KUK-3'}
    for d in work:
        r=rows[d['site']]
        assert r[:5]==[float(d['longitude']),float(d['latitude']),d['name'],'Russia','Tungsten']
        assert r[6]=='Historical working' and 'kilometre scale' in d['position']
        assert data['regional'][d['site']]['kuk']['locator']==d['locator']
    trace=table('Vugg-Bukuka-trace.csv')
    assert len(trace)==len(data['trace'])==20
    assert [(r['item'],r['evidence']) for r in trace if 'column 11' in r['locator']]==[('3/56','IV • stockwork • pit 18')]
    groups=table('Vugg-Kukulbey.csv')
    assert [{key:str(value) for key,value in d.items()} for d in data['kuk']]==groups
    assert [int(r['table_row']) for r in groups]==list(range(1,24))
    assert Counter(r['host'] for r in groups)==dict(quartz=18,beryl=4,topaz=1)
    assert Counter(r['study'] for r in groups)==dict(Bukuka19=15,Belukha19=6,Anton19=2)
    assert [r['table_row'] for r in groups if r['Raman_gas'].endswith('±CH')]==['8']
    assert [(r['timing'],r['Th_C'],r['wt_pct_NaCl_eq']) for r in groups if r['sample']=='Buk-4']==[
        ('primary','340–350','9,2–10,5'),('primary','340–350','н.о.'),('pseudosecondary','205–245','5–6,5')]
    claims={r['claim']:r for r in table('Vugg-paragenesis.csv')}
    linked={(r['study'],r['locator']):r for r in table('Vugg-growth-chemistry.csv')}
    for r in groups:
        v=linked[r['study'],'p. 96 · table row '+r['table_row']]
        claim=claims[v['claims']]
        assert v['host_stage']=='unresolved' and claim['order']=='unordered'
        assert v['host']==r['host'] and v['sample']==claim['generation_a']==claim['generation_b']==r['sample']
        assert v['study']==claim['linked_study'] and v['in_broth_checks']=='0'
    world=table('Vugg-country-coverage.csv')
    assert len(world)==len({r['code'] for r in world})==250
    assert [{key:str(value) for key,value in d.items()} for d in data['world']]==world
    labels=Counter(r[3] for r in rows.values())
    assert labels.pop('')==labels.pop('Russia, Kazakhstan')==1
    assert {r['source_label']:int(r['public_records']) for r in world if r['source_label']}==labels
    assert {r['code'] for r in world if int(r['public_records'])==0}=={'VA','MC','TK','BV','IO','HM','WF','TF','GS'}
    assert sum(int(r['no_commodity']) for r in world)==sum(r[3] in labels and not (r[4] or r[5] or r[14]) for r in rows.values())
    for r in world:
        assert sum(int(v.split()[-1]) for v in r['by_inventory'].split(' · ') if v)==int(r['public_records'])
    if '--sources' in sys.argv:
        original=k.coverage(rows.values())
        assert [{f:r[f] for f in original[0]} for r in data['world']]==original
        assert data['world'][-1]['code']=='XK' and data['world'][-1]['public_records']==2
        assert k.fluids()==data['kuk'] and k.trace()==data['trace']
        for d in work:
            assert d['sha256']==k.sha('tungsten88.pdf') and d['map_sha256']==k.sha(k.red)
        assert 'карьер 18' in k.passage(k.on,4)
        assert '3/56' in k.passage(k.on,4)
        assert '56077' in k.passage('museum20.pdf',4)
    print('Verified 249 country-list entries plus XK, 3 working areas, 20 archive entries and 23 sample-block links.')
