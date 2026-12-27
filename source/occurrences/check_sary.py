"""Check country placements, archive layers, figure links and chemistry transcription guards."""
import csv,hashlib
from collections import Counter

def verify(data,rows,table,manifest,original):
    import sary as a,sary_studies as m,turgai,veld,forge
    csv.field_size_limit(max(csv.field_size_limit(),16000000))
    t={}
    for k in m.NAMES:
        name='Vugg-Sary-'+k+'.csv'
        assert hashlib.sha256((a.ROOT/name).read_bytes()).hexdigest()==manifest['audits'][name]
        t[k]=table(name)
    assert data['sary']==m.public(t)
    mapped={r['site']:r for r in t['sites']if r['action']=='map'}
    assert len(mapped)==15 and set(mapped)=={k for k in rows if k.startswith('KQS-')}
    for k,r in mapped.items():
        assert rows[k][:2]==[float(r['lon']),float(r['lat'])] and r['commodity']
    assert len(t['sites'])==24 and [bool(v['lat'])for v in t['boundaries']]==[False,True,False]
    import baksan,kalba
    assert len(t['facilities'])==168 and {r['facility']:r['site']for r in t['facilities']if r['site']}=={**kalba.PLACEMENTS,**a.PLACEMENTS,**turgai.PLACEMENTS,**{k:v for k,v in {**veld.PLACEMENTS,**forge.PLACEMENTS,**baksan.PLACEMENTS}.items()if k.startswith('KAZ')}}
    assert 'KAZ0161'not in a.PLACEMENTS and a.PLACEMENTS['KAZ0095']=='KQS-10'
    assert len(t['pits'])==15 and [r['pit']for r in t['pits']if not r['before']]==['Zhartas']
    assert Counter(r['period'][:4]for r in t['dumps'])=={'2026':29,'2030':27}
    assert len(t['members'])==672 and len(t['pairs'])==182 and len(t['ore'])==14
    p={r['id']:r for r in t['prospects']}
    assert len(p)==764 and {k for k,r in p.items()if r['inside']=='no'}=={'W-159','W-226','W-275'}
    assert {k for k,r in p.items()if float(r['field_delta_m'])>100}=={'T-101','T-103'}
    for key in ('field_lat','field_lon'):assert p['T-101'][key]==p['T-103'][key]
    c={(v['area'],v['reference']):v['relation']for v in t['contacts']}
    assert len(c)==17 and c['D-1','KQS-7']=='outside'
    for k in ['KQS-10','CS-7']:assert c['D-2',k]==c['A-5',k]=='inside' and c['A-4',k]=='outside'
    assert len(t['growth'])==14 and Counter(r['deposit']for r in t['thermal'])=={'Kachar':9,'Sokolov':1,'':2}
    assert [r['sample']for r in t['thermal']if not r['deposit']]==['68','27']
    assert [int(r['analysis'])for r in t['analyses'][22:]]==list(range(21,50))
    cells={(r['analysis'],r['field']):r for r in t['cells']}
    assert len(cells)==603 and cells['43','concentration']['state']=='printed plus'
    assert cells['41','SO4']['state']=='footnote only' and cells['45','water']['unit']=='% sample'
    assert cells['46','Sr']['state']=='N.d.' and cells['28','F']['token']=='4000'
    assert len(t['analyses'])==51 and cells['15','volume']['unit']=='cm³'
    assert sum(int(cells['15',k]['token']) for k in 'Na K Ca Mg Cl SO4'.split())==40230
    assert cells['12a','Na']['token']=='92.8' and cells['15a','Eh']['unit']=='mV'
    assert cells['20','B']['state']=='N.d.' and cells['19','NO2']['token']=='2.4'
    assert cells['8','Th']['token']=='480-510' and cells['11','Th']['token']=='80-150'
    if original:
        fresh=m.datasets({k:m.strings(v)for k,v in a.sites().items()},True)
        for k in t:assert fresh[k]==t[k],k
    print('Checked Kazakhstan locations, archive maps, pit groups, Turgai and ore fluids')
