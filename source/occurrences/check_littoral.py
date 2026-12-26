"""Check map placement, decision boundaries, source replicas and direct assay receipts."""
import json
from collections import Counter
from decimal import Decimal
from hashlib import sha256
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]

def public(data,rows,table,manifest,original=False):
    shore = data['littoral']
    geo = {k:v for k,v in rows.items() if v[3] in ('Maldives','Macao')}
    assert set(geo)=={'MOQ-22603','MVR-A','MVR-C','MVR-E','MVR-Galu'}=={v['site'] for v in shore['sites']}
    world={r['code']:r for r in data['world']}
    assert world['MV']['by_inventory']=='MVR 4' and world['MV']['point_records']==3
    assert world['MO']['by_inventory']=='MOQ 1' and world['MO']['point_records']==1
    assert {k:v for k,v in data['pointChanges'].items() if k in geo}=={'MVR-Galu':''}
    for r in shore['sites']:
        k=r['site']
        assert geo[k][:5]==[r[f] for f in ('lon','lat','name','region','material')]
        assert geo[k][6]=='Past Producer' and k not in data['details']
        assert data['regional'][k]['source']==k[:3]
        assert data['regional'][k]['position']==r['position']
    assert len(shore['grid'])==30 and len(shore['outlines'])==9
    assert sum(r['used'] for r in shore['grid'])==3
    assert shore['mo']['triangle']==['2','5','26']
    assert geo['MOQ-22603'][:2]==[113.5605,22.131]
    st=shore['stations']
    assert ''.join(r['station'] for r in st)=='ABCDEFGHIJKLMNOPQRSTUVW'
    assert ''.join(r['station'] for r in st if r['mined'])=='ABCEFGHKLVW'
    assert Counter(r['decision'] for r in st)=={'Area only':3,'Unplaced':8,'Comparison only':12}
    assert [r['choices'] for r in st if r['site']]==[4,1,1]
    for r in st:
        if r['site']:
            assert r['mined'] and r['site']=='MVR-'+r['station']
            assert geo[r['site']][:2]==[r['lon'],r['lat']]
        else:
            assert all(r[f]=='' for f in ('island','reef','choices','lon','lat'))
    assert shore['check']['shore_gap']==2441.5 and shore['check']['inset']==130.7
    assert shore['check']['label']=='Athamana'
    study=json.loads((ROOT/'Vugg-Kola.json').read_bytes())
    html=(ROOT/'index.html').read_bytes().split(b'const northernStudy=',1)[1]
    assert json.JSONDecoder().raw_decode(html[:260000].decode('utf8',errors='ignore'))[0]==study
    for f in ['Vugg-Kola.json','Vugg-Littoral.md']:
        assert manifest['audits'][f]==sha256((ROOT/f).read_bytes()).hexdigest()
    for family,lists in [('Littoral',{k:shore[k] for k in ('sites','grid','stations')}),('Kola',study)]:
        for name,items in lists.items():
            filename='Vugg-'+family+'-'+name+'.csv'
            assert table(filename)==[{k:str(v) for k,v in r.items()} for r in items]
            assert manifest['audits'][filename]==sha256((ROOT/filename).read_bytes()).hexdigest()
    cells=study['cells']
    assert len(cells)==len({(r['sample'],r['field']) for r in cells})==190
    assert Counter(r['unit'] for r in cells)=={'mg/kg H2O':135,'g/kg H2O':55}
    assert sum(bool(r['journal_value']) for r in cells)==44
    assert len(study['checks'])==5 and len(study['growth'])==6
    assert [r['n'] for r in study['tuva']]==[46,55,50]
    assert study['tuva'][0]['Th_C']=='290–230' and study['tuva'][0]['text_Th_C']=='250–292'
    for c in study['checks']:
        values={r['field']:Decimal(r['printed'].replace(',','.')) for r in cells if r['sample']==c['sample']}
        assert len(values)==38
        ions=sum(values[k] for k in 'Na K Ca Mg Cl SO4 F HCO3'.split())
        assert ions==Decimal(c['ions']) and values['As']==1000*Decimal(c['arsenic_g_per_kg'])
        assert ions-values['Salinity']==Decimal(c['residual'])
        assert abs(Decimal(c['residual']))<=Decimal('0.05')
    if original:
        import littoral,kola
        recorded={v['file']:v for v in table('Vugg-regional-sources.csv')}
        for f,url in shore['urls'].items():
            r=recorded['gaps-shore/'+f]
            raw=(littoral.BASE/f).read_bytes()
            assert r['input_or_query']==url and r['sha256']==sha256(raw).hexdigest() and int(r['bytes'])==len(raw)
        assert shore==littoral.register(lambda *a,**kw:None,{},lambda *a:None)
        assert study==kola.receipts()
        assert '33 814' in kola.page('gaz.pdf',2) and '22 603' in kola.page('gaz.pdf',2)
        assert '73.498778' in (littoral.BASE/'coral.html').read_text(encoding='utf8')
        obs=(littoral.BASE/'coralref.html').read_text(encoding='utf8')
        assert '/resources/214' in obs and '/locations/175' in obs
        js=(Path(__file__).parent/'mine_records.js').read_text(encoding='utf8')
        for key,r in geo.items():
            if key.startswith('MVR-'):
                pair=','.join(str(round(n)) for n in littoral.utm(*r[:2]))
                assert key[4:]+':['+pair+']' in js
        print('Replayed 5 approximate areas, 23 station decisions, 30 survey entries, 190 assay cells and 3 thermal groups.')
