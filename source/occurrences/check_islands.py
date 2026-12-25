"""Compare survey decisions with the public payload and replay local inputs."""
from collections import Counter
import sys

def verify(data,rows,table):
    register=table('Vugg-islands.csv')
    fluids=table('Vugg-Manx-fluids.csv')
    growth=table('Vugg-Manx-growth.csv')
    sources={t['file']:t for t in table('Vugg-regional-sources.csv')}
    assert Counter(t['decision'] for t in register)=={'held':25,'plotted':48}
    assert len({t['record'] for t in register if t['record'].startswith('GIDIC-')})==13
    selected={t['site']:t for t in register if t['display']=='yes'}
    assert len(selected)==36
    assert Counter(t['code'] for t in selected.values())=={'IM':28,'GG':1,'JE':3,'GP':4}
    assert set(selected)=={k for k in rows if k.startswith('ISL-')}
    assert len(fluids)==26 and len(growth)==7
    assert len({t['id'] for t in fluids+growth})==33
    assert all(t['context'] in selected or not t['context'] for t in fluids+growth)
    assert all(t['file_sha256']==(sources['literature/islands/man13.pdf']['sha256']
        if t['author'].startswith('Hendry') else '') for t in fluids+growth)
    for t in register:
        source=sources[t['file']]
        assert source['sha256']==t['sha256'] and t['url'].split('#')[0]==source['input_or_query']
        if t['decision']=='held':
            assert not any(t[k] for k in ['site','longitude','latitude'])
            continue
        assert t['site'] in selected
    def norm(a):
        return [{k:str(v) for k,v in t.items()} for t in a]
    for key,t in selected.items():
        assert rows[key][:3]==[float(t['longitude']),float(t['latitude']),t['name']]
        v=data['regional'][key]
        assert v['source']=='ISL'
        assert norm(v['island'])==[s for s in register if s['record']==t['record']]
        assert v.get('manx',[])==[s for s in fluids+growth if s['context']==key]
    assert selected['ISL-34']['grid_or_pixel']=='SC 245682'
    assert all('243679' in t['population'] for t in growth if t['context']=='ISL-34')
    assert [(t['timing'],t['n_Th'],t['wt_pct_NaCl_eq']) for t in fluids if t['host']=='Sphalerite']==[
        ('Pseudosecondary','3','15.2–16.9'),('Secondary','22','13.4–24.2'),('Secondary','2','2.5')]
    assert [t['Th_C'] for t in fluids if t['id'] in ('MFI-09','MFI-10','MFI-24','MFI-25')]==[
        '294–445','325–467','318–445','271–467']
    assert all(t['wt_pct_NaCl_eq']=='<4.3' for t in fluids if t['carbonic_phase'])
    if '--sources' in sys.argv:
        import islands
        out={}
        islands.register(lambda *a,**kw:None,lambda name,rows:out.update({name:norm(rows)}))
        assert out=={'Vugg-islands.csv':register,'Vugg-Manx-fluids.csv':fluids,'Vugg-Manx-growth.csv':growth}
