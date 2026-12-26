"""Check public records, native fields, alternative projections and plate readings."""
from collections import Counter
from pathlib import Path
from decimal import Decimal
from hashlib import sha256
import csv,json,re

OUT=Path('../..')
NC=Path('cores27')
def verify(data,rows,table,manifest):
    d=data['coasts']
    for name in ('NC-sites.csv','NC-titles.csv','NC-titles.geojson','Dzhida-extracts.csv','Dzhida-thermal.csv','Cagou-Dzhida-growth.csv','Titano.csv','Wallis-review.csv'):
        f='Vugg-'+name
        assert sha256((OUT/f).read_bytes()).hexdigest()==manifest['audits'][f],f
    nc=d['nc']
    points=table('Vugg-NC-sites.csv')
    titles=table('Vugg-NC-titles.csv')
    assert len(points)==len(nc['items'])==640
    assert len(titles)==len(nc['area'])==3343
    assert Counter(t['layer'] for t in titles)=={'C1':1854,'C2':1489}
    assert Counter(t['decision'] for t in points)=={'mapped':131,'context only':503,'check shoreline':3,'plant only':3}
    assert {t['id'] for t in points if t['decision']=='check shoreline'}=={'NCQ-65','NCQ-73','NCQ-81'}
    assert {t['id'] for t in titles if t['decision']=='pass'}=={k for k,_ in nc['paths']}
    assert len(nc['paths'])==3302
    assert sum(1 for t in points if t['end'] and t['end']<'2026-12-26')==15
    for t in points:
        k=t['id']
        assert nc['items'][k][0]==t['name'] and nc['items'][k][9]==t['decision']
        assert (k in rows)==(t['decision']=='mapped')
        assert t['titles']=='|'.join(nc['links'].get(k,[]))
        if k in rows:
            assert rows[k][:2]==[float(t['longitude']),float(t['latitude'])]
            assert rows[k][2]==t['name'].strip() and rows[k][3]=='New Caledonia'
            assert data['regional'][k]['nc']['facility']==t['facility']
    asserted={(k,q) for k,v in nc['links'].items() for q in v}
    assert asserted=={(k,q) for q,t in nc['area'].items() for k in t[7]}
    assert len(asserted)==699 and len(nc['links'])==542
    assert set(nc['edges'])=={'NCM-10','NCM-11','NCM-36'}
    assert len(set(k for v in nc['edges'].values() for k in v))==6
    assert not set(nc['edges']).intersection(nc['links'])
    assert nc['links']['NCM-26']==['C2-955']
    assert len([k for k in rows if k.startswith('SMR-')])==2 and 'SMR-B' not in rows
    assert d['titano']==table('Vugg-Titano.csv')
    for t in d['titano'][:2]:
        assert rows[t['id']][:4]==[float(t['lon']),float(t['lat']),t['name'],'San Marino']
    for key,tab in [('growth','Cagou-Dzhida-growth'),('dzhida','Dzhida-extracts'),('thermal','Dzhida-thermal')]:
        assert [{k:str(v) for k,v in t.items()} for t in d[key]]==table('Vugg-'+tab+'.csv')
    assert len(d['growth'])==10 and len(d['thermal'])==9 and len(d['dzhida'])==9
    assert [r['sample'] for r in d['dzhida'] if r['specimen']=='Khol‐25']==['39−1','40−1']
    print('Reviewed 640 points, 3,343 title records, ten growth observations and separate inclusion tables.')

def sources(table):
    import shapely as sh
    from pyproj import Transformer
    from pypdf import PdfReader
    import survey_coasts as sc
    src=[r for r in table('Vugg-regional-sources.csv') if r['file'].startswith('cores27/')]
    # The Matapu test also registers the earlier Wallis and Futuna boundary.
    assert len(src)==len({r['file'] for r in src})==39,len(src)
    assert any(r['file']=='cores27/wf.json' for r in src)
    for r in src:assert sha256(Path(r['file']).read_bytes()).hexdigest()==r['sha256']
    def read(f):return json.loads((NC/(f+'.json')).read_bytes())
    points=table('Vugg-NC-sites.csv')
    for layer in ('M0','Q0','M1','R0','C1','C2'):
        obj=read(layer+'org')
        feature={f['attributes'][obj['objectIdFieldName']]:f for f in obj['features']}
        assert set(feature)==set(read(layer+'ids')['objectIds'])
        if layer.startswith('C'):
            for t in table('Vugg-NC-titles.csv'):
                if t['layer']!=layer:continue
                r=feature[int(t['objectid'])]['attributes']
                assert (t['global_id'],t['kind'],t['title'],t['number'])==(r['GlobalID'],r['TypeGeorep'],r['TitreMinier'],r['Numeros'])
            continue
        for t in points:
            if t['layer']!=layer:continue
            raw=feature[int(t['oid'])]
            assert float(t['x'])==raw['geometry']['x'] and float(t['y'])==raw['geometry']['y']
            r=raw['attributes']
            assert r[{'M0':'SITE_MINIE','M1':'SITE','Q0':'site','R0':'nom_site'}[layer]]==t['name']
            if layer=='Q0':assert r['lithologie']==t['material'] and r['arrete_aut']==t['reference']
    # Reverse the join in the service's geographic edition. Never use the reduced screen sketch.
    geo=json.loads((OUT/'Vugg-NC-titles.geojson').read_bytes())
    codes=[o['properties']['id'] for o in geo['features']]
    g=sh.from_geojson([json.dumps(o['geometry']) for o in geo['features']])
    assert len(g)==3302 and all(sh.is_valid(g))
    tree=sh.STRtree(g)
    to_grid=Transformer.from_crs(4326,3163,always_xy=True)
    for t in points:
        point=sh.Point(float(t['longitude']),float(t['latitude']))
        x,y=to_grid.transform(point.x,point.y)
        assert abs(x-float(t['x']))<.002 and abs(y-float(t['y']))<.002
        edges=set(filter(None,t['boundary_review'].split('|')))
        hits={codes[i] for i in tree.query(point,predicate='within')}
        assert set(filter(None,t['titles'].split('|')))==hits-edges
        for key in edges:
            assert g[codes.index(key)].boundary.distance(point)<.000001
        assert not edges or len(hits)==1 and len(edges)==2
    # Annex 4 is indexed text only. Recheck the projection hypotheses, not the transcription.
    files={'wf.json':'015702f68d17a38520a586dc10db1e8775c05fd30065594666dd2e8cca8127c5',
           'wfattr.json':'774aa03e90a44b2a8d75bf71ecd482fb7b09c95f0e7fa98cc22107de55e0ed2e'}
    for f,h in files.items():assert sha256((NC/f).read_bytes()).hexdigest()==h
    assert read('wfattr')['boundaryID']=='WLF-ADM0-48161578'
    coast=sh.from_geojson(json.dumps(read('wf')['features'][0]['geometry']))
    land=sc.unit('WF')
    leads={r['brgm']:r for r in table('Vugg-Wallis-review.csv')}
    assert len(leads)==12 and {k for k,v in leads.items() if v['table_20_2010']}==set('88800 88801 88837 88842 93143 93144'.split())
    for epsg in (32701,8903):
        tr=Transformer.from_crs(epsg,4326,always_xy=True)
        for r in leads.values():
            p=sh.Point(tr.transform(float(r['x']),float(r['y'])))
            assert p.distance(sh.Point(float(r['trial_lon']),float(r['trial_lat'])))<.000001
            assert str(land.contains(p))==r['natural_earth_10m']
            assert str(coast.contains(p))==r['gbOpen_2021']=='True'
            assert r['decision'].startswith('held')
    assert sum(r['natural_earth_10m']=='True' for r in leads.values())==5
    assert sum((int(leads['88837'][k])-int(leads['88842'][k]))**2 for k in ('x','y'))==13
    guide=PdfReader(NC/'sm-walk.pdf')
    assert 'estrazione della pietra' in ' '.join(guide.pages[12].extract_text().split())
    assert 'Palazzo' in guide.pages[58].extract_text()
    site=(NC/'sm-356.html').read_text('utf8')
    for t in table('Vugg-Titano.csv')[:2]:
        assert any(all(t[v] in s for v in ('lat','lon','name')) for s in site.split('</tr>'))
    # Independent extraction, preserving both sample numbers where the specimen repeats.
    paper=PdfReader(NC/'dzhida.pdf')
    plain=lambda t:re.sub(r'[\s−‐–-]','',t)
    text=plain(paper.pages[21].extract_text())
    for t in table('Vugg-Dzhida-extracts.csv'):
        token=plain(''.join(t[k] for k in 'row sample specimen Fe Ca Mg Na K Ca_Na_printed'.split()))
        assert token in text,token
        ca,na,ratio=map(Decimal,[t['Ca'],t['Na'],t['Ca_Na_printed']])
        eq=(ca/Decimal('20.039'))/(na/Decimal('22.98976928'))
        assert abs(eq-Decimal(t['equivalents']))<Decimal('0.00000051')
        assert Decimal(t['eq_low'])<=ratio<=Decimal(t['eq_high'])
    thermal=plain(paper.pages[17].extract_text())
    for t in table('Vugg-Dzhida-thermal.csv'):
        for v in ('Th_C','ice_C','solid_C','NaCl_eq_wt_pct'):assert plain(t[v]) in thermal,(v,t[v])
    for t in table('Vugg-Cagou-Dzhida-growth.csv'):
        f='ncPaper.pdf' if t['deposit']=='Cagou' else 'dzhida.pdf'
        text=sc.page(f,int(t['page']))
        assert t['anchor'] in text and sha256(text.encode()).hexdigest()==t['text_sha256']
    print('Reversed the New Caledonian title join, checked San Marino and replayed Dzhida with a second PDF reader.')

if __name__=='__main__':
    from check_workings import table
    sources(table)
