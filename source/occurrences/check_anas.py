"""Rejoin reports and test selection, source geometry, ranges and plotting calibration."""
from collections import Counter,defaultdict
from pathlib import Path
import re

def verify(data,rows,table,manifest,original):
    import anas as a
    d={}
    for k in a.NAMES:
        name='Vugg-Anas-'+k+'.csv'
        assert a.sha((a.ROOT/name).read_bytes())==manifest['audits'][name]
        d[k]=table(name)
        if k!='sources':
            assert len(d[k])==len(set(r['id']for r in d[k]))
            assert all(re.fullmatch('[A-Za-z0-9-]+',r['id'])for r in d[k])
    assert data['anas']==a.compact(d)
    assert list(map(len,d.values()))==[3178,2097,1870,3403,657,19,10,3,111,14,50,11,10,57]
    ref={r['id']:r for r in d['licences']}
    assert Counter(r['decision']for r in ref.values())=={
        'Exploration':1261,'Invalid boundary':2,'Licence only':971,'Check report':191,'EIA project':752,'Feasibility reference':1}
    assert {k for k,r in ref.items()if r['valid']=='no'}=={'MV-016947','MV-022854','XV-022087'}
    accepted=defaultdict(set)
    reports={v['id']:v for v in d['reports']}
    for r in d['pairs']:
        v=reports[r['report']]
        assert r['token']in v['tokens'].split(' | ')and r['code']in v['codes'].split(' | ')
        if r['decision']=='Project reference':
            assert r['witness'] and r['code']in ref and r['form']in ('Literal','Typography')
            assert len(set(r['agreement'].split(' | ')))>=2
            assert (r['form']=='Literal')==(r['code']==r['token'])
            accepted[r['code']].add(r['report'])
    assert len(accepted)==753 and len(set().union(*accepted.values()))==855
    assert {k for k,v in accepted.items()if 'E9931'in v}=={'MV-014532','MV-021634'}
    assert set(accepted)-{'MV-016947'}=={k for k,r in ref.items()if r['decision']=='EIA project'}
    assert {r['site']for r in ref.values()if r['site']}=={k for k in rows if k.startswith('MCA-')}
    for k,r in ref.items():
        assert bool(r['site'])==((k in accepted and r['valid']=='yes')or k=='MV-017121')
        if not r['site']:continue
        assert k.startswith('MV-')and r['valid']=='yes'and r['consistent']=='yes'and r['control']
        assert abs(float(r['measured_ha'])/float(r['area_ha'])-1)<.005
        v=rows[r['site']]
        assert v[:4]==[float(r['lon']),float(r['lat']),r['name'],'Mongolia']
        assert data['regional'][r['site']]['locator']==r['locator']
        if k in accepted:assert set(r['references'].split(' | '))==accepted[k]
    assert Counter(r['span']for r in d['timeline'])=={'Both periods':3041,'2024 only':225,'2025 only':137}
    assert {k for k in ref}=={v['id']for v in d['timeline']if v['mar12_fid']}
    assert len({v['code']for v in d['land']})==336 and len({v['polygon']for v in d['land']})==348
    assert len({v['code']for v in d['land']if ref[v['code']]['site']})==188
    for r in d['land']:
        assert float(r['intersection_m2'])>=1 and r['code'].startswith('MV-')
        assert 0<=float(r['licence_pct'])<=100 and 0<=float(r['footprint_pct'])<=100
    placed={r['facility']:r['site']for r in table('Vugg-Yearbook.csv')if r['code']=='MN'}
    assert placed=={r['id']:r['site']for r in d['facilities']}
    assert {k:v for k,v in placed.items()if v.startswith('MCA-')}==a.PLACE
    assert len([k for k,v in placed.items()if not v])==8
    assert all(v['shared_ha']=='17.7266'and v['of_way_pct']=='83.508'for v in d['quarry'])
    assert [v['bulagt_m']for v in d['labs']if v['lab']=='220962']==['392958.6','9481.8','8212.9']
    assert Counter(v['sample']for v in d['labs'])=={r['id']:3 for r in table('Vugg-Paro-samples.csv')}
    assert sum(bool(v['inside'])for v in d['labs'])==21
    for v in d['marks']:
        assert abs((float(v['x'])-122)*60/1193-float(v['approx_wt']))<=.051
        assert abs((898-float(v['y']))*600/844-float(v['approx_th_c']))<=.51
        assert int(v['centre_pixels'])>=65
    assert [v['id']for v in d['marks']if v['oval']=='C'and v['phase']=='V']==['PV10']
    assert [r['id']for r in d['fluids']if not r['salinity_min']]==['KI','KII','KIII','KCI','KCII']
    assert [(v['th_max'],v['td_max'])for v in d['fluids']if v['td_max']]==[('362','500'),('432','500')]
    assert d['isotopes'][4]['value']=='-1.4'
    if not original:return
    for v in d['sources']:
        p=Path(v['path'])
        assert str(p.stat().st_size)==v['bytes']and a.sha(p.read_bytes())==v['sha256'],p
    assert list(a.parse('MV-000011 МV-014799 MV–85000014 14532А 15266Х XMV-017121 MV-0012345'))==[
        ('MV-000011','Literal','MV-000011'),('MV-014799','Typography','МV-014799'),
        ('MV-85000014','Typography','MV–85000014'),('MV-014532','Suffix lead','14532А')]
    fresh=a.datasets()
    for k in d:assert d[k]==fresh[k],k
    for key,r in a.screen()[3][-1].items():
        v=ref[key]
        if v['site']:
            point=a.Point(float(v['lon']),float(v['lat']))
            assert r['g'].contains(point)and str(r['FID'])==v['fid']and r['MIN_EN'].strip()==v['commodity']
    # Recover the column order directly from the PDF text, including the negative pyrite value.
    text=a.pages('bay')[18].split('Table 2.')[-1].replace('−','-')
    for r in d['isotopes']:
        text=text.split(r['sample'],1)[1]
        assert r['value']in text[:72]
    assert all(v in a.pages('bor')[13]for v in ('317 to 362','237 to 305','3 to 6 wt%','3.6 to 5.4'))
    print('Anas: 3,403 codes, 2,097 EIC listings, 753 references, 111 sample positions, 50 graphic marks')
