"""Cross-check the island map, geographic leads and GEUS observations."""
from collections import Counter
import hashlib, json, re
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
NAMES=['Faroes','Faroes-OSM','Faroes-sites','Faroes-depths','Faroes-tests','Faroes-growth','Lopra-fluids','Lopra-figure']
def csvrows(rows):
    return [{k:str(v) for k,v in r.items()} for r in rows]

def verify(data,rows,table,manifest):
    fo=data['faroes']
    for name in NAMES:
        file='Vugg-'+name+'.csv'
        assert hashlib.sha256((ROOT/file).read_bytes()).hexdigest()==manifest['audits'][file]
    areas,community,surface,cores,tests,growth,fluids,marks=[table('Vugg-'+k+'.csv') for k in NAMES]
    assert csvrows(data['osm']['faroes'])==community
    for k,entries in zip(['surface','cores','tests','growth','fluids','symbols'],[surface,cores,tests,growth,fluids,marks]):
        assert csvrows(fo[k])==entries
    geo=(ROOT/'Vugg-Faroes.geojson').read_bytes()
    assert hashlib.sha256(geo).hexdigest()==manifest['audits']['Vugg-Faroes.geojson']
    features=json.loads(geo)['features']
    assert len(features)==31
    for f,p in zip(features,areas,strict=True):
        assert p['site']==f['id'] and csvrows([f['properties']])==[p]
        assert data['regional'][f['id']]['foShape']==f['geometry']['coordinates']
    assert len(areas)==len({p['site'] for p in areas})==31 and len({p['island'] for p in areas})==9
    assert len([k for k in rows if k.startswith('FOQ-')])==31
    for p in areas:
        key=p['site']
        assert csvrows([data['regional'][key]['fo']])==[p]
        assert rows[key][:2]==[float(p['lon']),float(p['lat'])]
        assert rows[key][3:6]==['Faroe Islands','','']
        assert (key in data['pointChanges'])==(p['coarse']=='miss')
        assert int(p['cells'])>0 and float(p['low_m'])<=float(p['median_m'])<=float(p['high_m'])
    assert sum(p['coarse']=='miss' for p in areas)==11
    shown={r['id'] for r in data['osm']['records'] if r['extract']=='FO'}
    assert len(shown)==26 and shown=={r['osm'] for r in community}
    assert len([r for r in community if r['coarse']=='miss'])==9
    assert sum(bool(r['overlap']) for r in community)==18
    assert sum(bool(r['overlap']) and r['coarse']=='miss' for r in community)==8
    assert all((not r['overlap'] or r['overlap'] in rows) and 0<=float(r['osm_pct'])<=100 and 0<=float(r['agency_pct'])<=100 for r in community)
    for r in surface+cores:
        assert not re.search(r'\b(Emp|Man|Onl|Sca|Nea|Sco|Abo|Sid) \(\?\)',r['codes'])
    assert len(surface)==348 and len({r['profile'] for r in surface})==27
    assert len({r['line_sha256'] for r in surface+cores})==390
    assert sum(bool(r['quarry']) for r in surface)==14
    assert sum(bool(r['fractures']) for r in surface)==150
    assert all(r['row'] in {a['row'] for a in surface if a['quarry']} and r['site'] in rows for r in tests)
    assert {r['label'] for r in tests if r['site']=='FOQ-117'}=={'Depil','Norðdepil'}
    assert {r['row'] for r in cores if not r['vesicles']}=={'156.34','156.38'}
    assert cores[4]['vesicles']=='(no data)'
    for part,base in [(cores[:18],3543),(cores[18:],600)]:
        assert int(part[0]['base_m'])==base and int(part[-1]['top_m'])==0
        assert all(a['top_m']==b['base_m'] for a,b in zip(part,part[1:]))
    assert len(growth)==6 and len(fluids)==12 and len(marks)==20
    assert Counter(r['box'] for r in marks)=={'A':12,'B':8}
    assert round(sum(float(r['NaCl_eq_wt_pct']) for r in marks)/20,2)==.71
    assert fluids[2]['value']=='0.167–1.49' and fluids[8]['value']=='101–186'
    print('Faroes · 31 land areas, 26 independent outlines, 390 appendix rows and 20 figure marks.')

def sources(table):
    import faroes as fo
    import pyogrio, shapely as sh
    from pypdf import PdfReader
    import subprocess as sp
    areas,tests=fo.areas()
    sites,cores=fo.appendices()
    layer=json.loads((ROOT/'Vugg-OSM-quarries.geojson').read_bytes())
    osm={f['properties']['id']:f for f in layer['features'] if f['properties']['extract']=='FO'}
    misses={r['osm']:'' for r in table('Vugg-Faroes-OSM.csv') if r['coarse']=='miss'}
    links=fo.community_review(osm,misses)
    for name,results in zip(NAMES,[areas,links,sites,cores,tests,fo.growth(),fo.fluid_summary(),fo.figure()]):
        assert csvrows(results)==table('Vugg-'+name+'.csv'),name
    assert json.loads(json.dumps(fo.outlines(areas)))==json.loads((ROOT/'Vugg-Faroes.geojson').read_bytes())
    # Use independent GDAL SQL selection and the rounded native points.
    path='/vsizip/'+Path('fo-land.zip').resolve().as_posix()+'/lendiskort.gdb'
    m,_,geom,attr=pyogrio.raw.read(path,sql="SELECT feature_id FROM bruksoki WHERE area_type='Grotbrot'")
    polys=dict(zip(attr[0],sh.from_wkb(geom)))
    assert len(polys)==31
    assert all(polys[p['feature_id']].contains(sh.Point(p['x'],p['y'])) for p in areas)
    # Independently recover circles from filled paths in untransformed page coordinates.
    raw=PdfReader(fo.BULLETIN).pages[119].get_contents().get_data().decode('latin1').splitlines()
    fill=[i for i,r in enumerate(raw) if r=='f' and raw[i-1].endswith(' c')][:20]
    assert len(fill)==20
    for i,p in zip(fill,fo.figure()):
        right,y=map(float,raw[i-5].split()[:2])
        left=float(raw[i-3].split()[-3])
        assert abs((left+right)/2-.9994812*p['x_pt'])<.012 and abs(y-1.0005188*p['y_up_pt'])<.012
    def page(i,book=fo.BULLETIN):
        return ' '.join(sp.check_output(['pdftotext','-raw','-f',str(i),'-l',str(i),book,'-'],stderr=sp.DEVNULL).decode().split())
    assert '381253.83' in page(7,'fo-well.pdf') and '439996.84' in page(7,'fo-well.pdf')
    for i,terms in [(120,['0.167 to 1.49','0.62','108°C','141°C']),(121,['0.33 to 1.16','101°C to 186°C']),
        (131,['order of deposition','thomsonite-laumontite']),(153,['Norðdepil and Depil','Ce–He–Na–Th.'])]:
        for term in terms:assert term in page(i),term
    print('Rebuilt Faroese terrain and overlap tests. Independently checked all Figure 2 fills.')
