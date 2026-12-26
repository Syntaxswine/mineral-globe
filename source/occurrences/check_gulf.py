"""Audit island locations and the scope and content of the Cameroon laboratory data."""
from collections import Counter
from pathlib import Path
import hashlib

ROOT=Path(__file__).resolve().parents[2]

def strings(rows):
    return [{k:str(v) for k,v in row.items()} for row in rows]

def verify(data,rows,table,manifest):
    d=data['gulf']
    sources={t['file']:t for t in table('Vugg-regional-sources.csv')}
    counts=dict(markers=9,controls=28,stations=13,concessions=26,evidence=27,phases=7,helium=4,raman=4,thermal=97)
    assert d.keys()==counts.keys()
    for k,n in counts.items():
        f='Vugg-Gulf-'+k+'.csv'
        assert hashlib.sha256((ROOT/f).read_bytes()).hexdigest()==manifest['audits'][f]
        assert len(d[k])==n and table(f)==strings(d[k])
        for r in d[k]:
            s=sources[r['file']]
            assert r['url']==s['input_or_query']+('#page='+str(r['page']) if r['page'] else '')
            assert r['file_sha256']==s['sha256'] and len(r['text_sha256'])==64
    codes={t['site'] for t in d['markers']}
    assert codes=={k for k in rows if k.startswith(('INEA-','BKO-'))}
    assert codes.intersection(data['pointChanges'])=={'INEA-1','BKO-1'}
    world={t['code']:t for t in data['world']}
    for code,label,mapped,empty in [('ST',6,5,2),('GQ',2,1,0)]:
        assert [world[code][k] for k in ('public_records','point_records','no_commodity')]==[label,mapped,empty]
    extra=[(data['rows'][i][7],x,y) for i,x,y in data['extra'] if data['rows'][i][7] in codes]
    assert extra==[('INEA-2',6.71071,0.34083)]
    for k in codes:
        r=next(t for t in d['markers'] if t['site']==k)
        assert data['regional'][k]['gulf']==k
        assert rows[k][:5]==[r['lon'],r['lat'],r['name'],world['ST' if k.startswith('INEA') else 'GQ']['name'],r['material']]
        assert rows[k][8]=='Quarry'
    assert {k for k in codes if not rows[k][4]}=={'INEA-1','INEA-2'}
    assert [t['station'] for t in d['stations'] if t['use'] in codes]==['Cacahual-2','Sector 1']
    assert sum(t['choice']=='fit' for t in d['controls'])==24
    assert max(t['refit_m'] or 0 for t in d['controls'])==165
    assert [t['offset_m'] for t in d['markers']]==['',213,247,46,112,66,105,'',180]
    assert [r['number'] for r in d['concessions']]==sorted(list(range(1,25))+[2,4])
    assert [r['number'] for r in d['concessions'] if r['label']=='KM. 34']==[7,8,24]
    assert [r['host'] for r in d['raman']]==['Diopside','Enstatite','Enstatite','Orthopyroxene']
    assert [r['other_cm1'] for r in d['raman']]==['','3458.9','675 1046','1201.9']
    assert not any('slide' in r or 'site' in r for k in ('raman','helium','phases') for r in d[k])
    q=d['thermal']
    assert Counter(r['table'] for r in q)=={12:52,13:45}
    assert len({(r['slide'],r['host'],r['zone'],r['number']) for r in q})==97
    assert sum(float(r['Th_CO2_C'])>31 for r in q)==7
    assert sum(r['host_basis']=='uncertain continuation' for r in q)==3
    assert sum(r['density_cell_g_cm3'] not in ('','-') for r in q)==28
    assert [(r['slide'],r['number']) for r in q if not r['rich']]==[('NY-I8',3),('NY-I8',4)]
    print('Gulf of Guinea · 8 records, 9 positions, 24 concession numbers, 97 thermal rows and four illustrated spectra checked')

def sources(table):
    import gulf
    for k,v in gulf.build().items():assert strings(v)==table('Vugg-Gulf-'+k+'.csv')
    # Extract phase transitions again independently of slide and mineral blocks.
    import re
    seen=[]
    for n in (101,102,103):
        for line in gulf.read(gulf.CM)[1][n].splitlines():
            m=re.search(r' +(-[56]\d(?:,\d+)?) +(-?\d+(?:,\d+)?)\b',line)
            if m:seen.append((n,*[v.replace(',','.') for v in m.groups()]))
    assert seen==[(int(r['page']),r['Tm_CO2_C'],r['Th_CO2_C']) for r in table('Vugg-Gulf-thermal.csv')]
