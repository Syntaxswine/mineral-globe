"""Audit map decisions, plot paths and separation of gas and matrix chemistry."""
from pathlib import Path
from collections import Counter
import json,hashlib
ROOT=Path(__file__).resolve().parents[2]

def verify(data,rows,table,manifest):
    for file in ('Vugg-Area-surveys.csv','Vugg-Urals.json'):
        assert hashlib.sha256((ROOT/file).read_bytes()).hexdigest()==manifest['audits'][file]
    a=data['areas']
    assert table('Vugg-Area-surveys.csv')==[{k:str(v) for k,v in r.items()} for r in a['sites']]
    assert len(a['sites'])==16 and len(a['pt'])==7 and len(a['km'])==6
    mapped={r['key']:r for r in a['sites'] if r['decision']=='mapped'}
    assert {k for k in rows if k.startswith('ARE-')}==set(mapped)=={f'ARE-{j}' for j in range(1,11)}
    assert Counter(r['code'] for r in mapped.values())==dict(KM=3,PN=1,NF=1,KW=5)
    for r in a['sites']:
        if r['status']:
            assert rows[r['key']][:5]==[r['lon'],r['lat'],r['name'],dict(PN='Pitcairn',KM='Comoros',KW='Kuwait',NF='Norfolk Island')[r['code']],r['material']]
            assert data['regional'][r['key']]['areaSurvey']
        else:assert r['lon']==r['lat']=='' and r['key'] not in rows
    assert {x['id'] for x in table('Vugg-point-review.csv') if x['id'] in mapped}=={'ARE-1','ARE-4'}
    u=json.loads((ROOT/'Vugg-Urals.json').read_bytes())
    assert Counter(r['id'][0] for r in u['marks'])==dict(Q=73,C=24)
    assert [r['id'] for r in u['marks'][73:] if r['en']['th']>227]==['C3','C4','C7','C8','C9']
    for lang in ('en','ru'):
        assert len({p for r in u['marks'] for p in r[lang]['paths']})==121
        for r in u['marks']:
            m=r[lang]
            x,y=m['centre']
            _,x0,y0=u['axes']['origin']['nik' if lang=='en' else 'nikru']
            assert abs(x-x0-(m['salt']-4)*159.423/6)<.001
            assert abs(y-y0-(m['th']-150)*105.179/150)<.001
    assert [r['cells']['CH4'] for r in u['gases']]==[['40.2','9.9'],['55.4','4.5']]
    for r in u['gases']:
        assert round(sum(float(v[0]) for v in r['cells'].values()),1)==r['total']
    cells=[v for col in u['matrix_ppm'].values() for v in col.values()]
    assert len(cells)==270 and sum(v.startswith('<') for v in cells)==18
    print('10 area references, 6 holds, 97 plot marks, 6 gas and 270 matrix cells verified.')

def sources(table):
    import area_surveys as a,urals
    row=a.register(lambda *p,**k:None,lambda *p:None)
    assert table('Vugg-Area-surveys.csv')==[{k:str(v) for k,v in r.items()} for r in row['sites']]
    assert 'Aggregate Quarries 45' in a.page('kw99.pdf',94) and 'Natural Sand Quarries 47' in a.page('kw99.pdf',94)
    assert 'Aéroport 1,5 2 300 000 600 000' in a.page('kmport.pdf',61)
    assert 'Tautama' in a.page('pnh.pdf',11)
    assert urals.study()==json.loads((ROOT/'Vugg-Urals.json').read_bytes())
    print('Rebuilt survey controls and repeated bilingual PDF extraction.')
