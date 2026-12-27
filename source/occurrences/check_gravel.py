"""Source replay and checks independent of the published location selector."""
from collections import Counter,defaultdict
from pathlib import Path
from statistics import median
from decimal import Decimal as Dec

def verify(data,rows,table,manifest,original):
    import gravel as g
    d={}
    for k in g.NAMES:
        name='Vugg-Gravel-'+k+'.csv'
        assert g.sha((g.ROOT/name).read_bytes())==manifest['audits'][name]
        d[k]=table(name)
        if k in data['gravel']:assert len(d[k])==len({v['id']for v in d[k]})
    assert list(map(len,d.values()))==[1349,1473,8119,29,312,13,6,13,30]
    assert data['gravel']==g.compact(d)
    c={v['code']:v for v in d['curves']}
    assert {k for k in rows if k.startswith('JGR-')}=={r['site']for r in c.values()if r['site']}
    assert Counter(v['before']for v in c.values())=={'match':398,'conflict':281,'no hit':670}
    assert Counter(v['after']for v in c.values())=={'match':1187,'no hit':162}
    assert Counter(v['decision']for v in c.values())=={'Provisional':1187,'Shared outline':2,'Open line':1,'No district hit':159}
    assert Counter(v['issue'][:2]for v in d['members'])=={'Am':810,'No':129,'Sh':534}
    features=defaultdict(list)
    for i,v in enumerate(d['members'],1):
        assert int(v['fid'])==i-1 and int(v['ds_line'])==8422+i
        assert v['feature']=='fi_'+str(i)and v['curve']==c[v['code']]['curve']
        assert v['record'][-6:]==v['raw_date']
        features[v['code']].append(v['feature'])
    geom=defaultdict(list)
    for v in d['vertices']:
        k=v['code']
        assert int(v['vertex'])==1+len(geom[k])
        m=c[k]['mesh']
        dx=int(v['tokyo_x'])-((int(m[2:4])+100)*8+int(m[5]))*4500
        dy=int(v['tokyo_y'])-(int(m[:2])*8+int(m[4]))*3000
        assert dx==int(v['dx'])and dy==int(v['dy'])and 0<=dx<=45000 and 0<=dy<=30000
        geom[k].append((v['tokyo_x'],v['tokyo_y']))
    assert len({tuple(v)for v in geom.values()})==1348 and geom['1188']==geom['1212']
    assert sum(v['within']=='no'for v in c.values())==1335
    for k,r in c.items():
        assert len(geom[k])==int(r['vertices'])and features[k]==r['feature'].split(' | ')
        if not r['site']:
            assert not r['candidate_hit']
            continue
        assert r['site']=='JGR-'+k and r['candidate_hit'].split('/')[-1][:2]==r['pref']
        assert geom[k][0]==geom[k][-1]and r['model_a']
        a=rows[r['site']]
        assert a[:2]==[float(r['lon']),float(r['lat'])]and a[3:5]==['Japan','Gravel']
        assert 'Provisional'in a[6]and r['district']in a[2]
    for f,mid in [('original_a',79.8719),('model_a',.8044)]:
        ratios=[float(r[f])/int(r['ares'])for r in c.values()if r[f]and r['ares']]
        assert len(ratios)==1319 and round(median(ratios),4)==mid
    assert sum(q<.5 or q>2 for q in ratios)==492
    for v in d['positions']:
        assert (v['decision']=='Withheld')==(v['id']in g.REJECT)==(v['id']not in rows)
        if v['decision']=='Withheld':
            assert v['note']==g.REJECT[v['id']]
            if v['id']=='ASI-995':
                assert v['comparison']=='J12113' and v['separation_m']=='80345.0' and not v['directory']
            else:assert v['row_sha256']
    a={v['id']:v for v in d['takatori']}
    assert Counter(v['stage']for v in a.values()if v['kind']=='Crush leach')=={'1':84,'2':84,'3':56,'4':28}
    assert Counter(v['status']for v in a.values())=={'Reported':282,'Calculated':7,'Dash in table':23}
    assert a['M7-1-13']['value']=='403'and a['M15-1-13']['value']=='—'and a['M18-2-1']['value']=='-2.54'
    for v in a.values():
        if v['kind']=='Crush leach':assert v['units']=='µg/g quartz'
        if v['kind']=='Calculated':assert v['measure'].startswith('Initial')
        if v['stage']=='1'and v['measure']=='Cs':
            def ratio(j):return Dec(a[v['sample']+'-1-'+j]['value'])/Dec(v['value'])
            assert (round(ratio('4')),round(ratio('13')))!=(1700,713)
    f={r['id']:r for r in d['fluids']}
    assert f['H4']['material']=='Solid'and f['H2']['value']=='Undetected'
    assert f['B14-3']['value']=='Undetermined'and f['B15-3']['value']=='5–6.5'
    assert not any(r['site']for r in d['growth']+d['fluids']if r['locality']=='Bukuka')
    assert d['copies'][6]['text_sha256']==f['B13-1']['sha256']
    if not original:return
    for r in d['sources']:
        p=Path(r['path'])
        assert p.stat().st_size==int(r['bytes'])and g.sha(p.read_bytes())==r['sha256'],p
    assert d==g.datasets()
