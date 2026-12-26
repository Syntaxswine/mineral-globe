"""Check public rows against the embedded data and recompute from original inputs if available."""
from collections import Counter
from decimal import Decimal
import hashlib
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[2]

def verify(data,rows,table,manifest):
    d=data['christmas']
    def match(file,entries):
        assert manifest['audits'][file]==hashlib.sha256((ROOT/file).read_bytes()).hexdigest()
        assert table(file)==[{k:str(v) for k,v in r.items()} for r in entries],file
    for k,n in dict(tenures=26,sites=4,notes=23,comparisons=780,controls=9,growth=14,assay=20,identity=7).items():
        assert len(d[k])==n,k
        match('Vugg-Christmas-'+k+'.csv',d[k])
    assert Counter(r['status'] for r in d['tenures'])=={'LIVE':10,'PENDING':2,'Dead':14}
    assert [r['tenure'] for r in d['tenures'] if 'after stated end' in r['qualification']]==['ECI 70/2']
    phosphate='CX-S0005831'
    limestone='CX-S0018990'
    assert {k for k in rows if k.startswith('CX-')}=={phosphate,limestone}
    assert {r['site'] for r in d['sites'] if r['kind']=='Mine'}=={phosphate,limestone}
    assert [(t['code'],t['site'])for t in d['sites'] if t['kind']=='Other']==[('S0238302',''),('S0245039','')]
    for r in d['sites']:
        if r['site']:
            assert rows[r['site']][:5]==[r['lon'],r['lat'],r['title'],'Christmas Island',r['commodity']]
            assert r['earlier_extract']=='2026-12-21' and r['extract']=='2026-12-24'
    assert rows[limestone][4]=='Limestone' and rows[phosphate][4]=='Phosphate'
    assert data['pointChanges'][limestone]=='' and phosphate not in data['pointChanges']
    assert next(t for t in data['world'] if t['code']=='CX')['point_records']==3
    assert len({(k['record_a'],k['record_b'])for k in d['identity']})==7
    for t in d['identity']:
        for s in ['a','b']:
            assert rows[t['record_'+s]][:5]==[t[k+'_'+s]for k in ('x','y','name','country','commodity')]
    assert [t['distance_m'] for t in d['identity'] if phosphate in t.values() and 'GA-0-586' in t.values()]==[735.03]
    hold=[abs(r['residual_m'])for r in d['controls'] if r['role']=='holdout']
    assert len(hold)==3 and max(hold)<.6
    assert [round(r['pixel'])for r in d['controls'] if r['role']=='projected register point']==[728,451]
    ground={'TW-'+str(n):(t,p) for n,x,y,t,area,p,_ in data['foot']
            if 105.49<x<105.77 and -10.61<y<-10.36}
    assert {k:v[0]for k,v in ground.items()}==d['labels']
    assert Counter(d['labels'].values())=={'CX':14,'':12}
    assert {k:v[1]for k,v in ground.items() if v[1]}=={'TW-16786':[[phosphate,1]],'TW-16810':[[limestone,1]]}
    assert set(d['map'])==set(ground)|{r['tenure'] for r in d['tenures'] if r['tenure'].startswith('MCI')}
    q={(r['subject'],r['comparison']):r for r in d['comparisons']}
    assert len(q)==780 and q[limestone,'MCI 70/2']['gap_m']==14.65
    assert q[phosphate,'MCI 70/1A']['relation']=='inside'
    assert q['TW-16810','MCI 70/2']['share_pct']==37.35941
    assert q['TW-16786','MCI 70/1A']['share_pct']==96.63712
    assert q['TW-16794','MCI 70/1']['share_pct']==100 and q['TW-16794','MCI 70/1A']['gap_m']==74.22
    cells=[r['printed'] for r in d['assay']]
    assert sum(Decimal(v) for v in cells[:17] if v!='nd')==Decimal('101.05')
    assert cells[-3:]==['101.11','1.07','100.04'] and cells.count('nd')==2
    assert [r['sample']for r in d['growth'] if r['relation']=='Same event']==['RL3']
    assert [r['phase_b'] for r in d['growth'] if r['sample']=='Ce2']==['Crandallite','Apatite']
    match('Vugg-Kukulbey-prose.csv',data['kukProse'])
    match('Vugg-Kukulbey-panels.csv',data['kukPanels'])
    for i,(r,p) in enumerate(zip(data['kuk'],data['kukProse'],strict=True),1):
        assert i==r['table_row']==p['table_row']
        assert all(r[k]==p[k] for k in ('study','sample','host','timing','phase','pdf_sha256'))
        assert p['table_Th_C']==r['Th_C']
        assert not p['prose_Th_C'] or p['prose_Th_C']==r['Th_C'] or i==3
    assert data['kukProse'][2]['prose_Th_C']=='350–390' and data['kuk'][2]['Th_C']=='н.о.'
    images=data['kukPanels']
    assert [r['candidate_table_row']for r in images]==[6,7,7,1,10,11,13,14,18,20,21,22]
    assert [t['panel']for t in images if t['phase_caption_ru']!=t['phase_caption_en']]==['д']
    assert [(t['grid_row'],t['grid_column'])for t in images]==[(n//3+1,n%3+1)for n in range(12)]
    if '--sources' in sys.argv:
        import christmas as cx
        import kukulbey as k
        original=cx.build()
        cx.compare(rows.values(),data['foot'],lambda *_:None,original)
        assert original==d
        assert k.interpretation()==(data['kukProse'],images)
        assert '350–390' in k.passage(k.red,6) and '350–390' in k.passage(k.red,8)
        assert 'Lot 111' in cx.pdf('acker')[2][10] and '7776' in cx.pdf('acker')[2][11]
        # A second calculation uses the vertices in the raw service geometry directly.
        from shapely.geometry import Point,Polygon
        from pyproj import Transformer
        tr=Transformer.from_crs(4326,32748,always_xy=True)
        for item in cx.get('cx-tenements.json')['features']:
            rings=item['geometry']['rings']
            if item['attributes']['fmt_tenid']!='MCI 70/2':continue
            assert len(rings)==1
            boundary=Polygon([tr.transform(*a) for a in rings[0]])
            pt=Point(*tr.transform(*rows[limestone][:2]))
            assert not pt.within(boundary) and abs(pt.distance(boundary)-14.65)<.001
            break
        else:raise AssertionError('Missing MCI 70/2')
    print('Christmas Island · 2 mine markers and 780 comparisons. Kukulbey · 23 group comparisons and 12 panels.')
