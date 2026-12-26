"""Re-read field geometries, links and laboratory cells independently of the browser."""
import csv,hashlib,json
from collections import Counter
def verify(data,rows,table,manifest,original):
    import adria as a,adria_studies as m
    from shapely.geometry import shape,Point
    from pyproj import Transformer
    csv.field_size_limit(max(csv.field_size_limit(),16000000))
    t={}
    for k in m.NAMES:
        name='Vugg-Adria-'+k+'.csv'
        assert hashlib.sha256((a.ROOT/name).read_bytes()).hexdigest()==manifest['audits'][name]
        t[k]=table(name)
    assert data['adria']==m.public(t,data['pointChanges'])
    sites={q['site']:q for q in t['sites']}
    assert len(sites)==738
    mapped={i for i,v in sites.items()if v['action']=='map'}
    assert len(mapped)==673 and mapped=={k for k in rows if k.startswith('HRE-')}
    assert Counter(v['register']for v in t['limits'])=={'IP':93,'TEP':27,'TIP':107}
    assert sum(int(r['mapped'])for r in t['districts'])==673
    assert sum(int(r['held'])for r in t['districts'])==65
    assert len(t['overlaps'])==72 and sum(r['scope']=='both mapped'for r in t['overlaps'])==51
    assert len(t['areas'])==len(sites)
    project=Transformer.from_crs(4326,3765,always_xy=True)
    polygons={}
    for r in t['areas']:
        s=sites[r['site']]
        g=shape(json.loads(r['geometry']))
        polygons[s['site']]=g
        assert g.is_valid and abs(g.area-10000*float(s['polygon_ha']))<.006
        px,py=float(s['x']),float(s['y'])
        point=Point(project.transform(float(s['lon']),float(s['lat'])))
        assert g.contains(point) and point.distance(Point(px,py))<.02
        assert s['feature']==r['feature'] and s['raw'] and len(s['inspire'].split(' | '))==len(s['raw'].split(' | '))
        if s['site']in mapped:
            assert s['reason']=='' and s['vertex_check']=='same'and s['main']!='Morska sol'
            assert s['dgu_county']and s['dgu_municipality']
            assert abs(g.area/1e4-float(s['reported_ha']))<=max(.01,.02*float(s['reported_ha']))
            v=data['regional'][s['site']]
            assert v['name']==s['name']and v['country']=='Croatia'and v['primary']==s['product']
        else:assert s['reason']
    for r in t['overlaps']:
        assert abs(polygons[r['first']].intersection(polygons[r['second']]).area-10000*float(r['shared_ha']))<.006
    assert len(t['facilities'])==32 and {v['facility']:v['site']for v in t['facilities']if v['site']}==a.PLACEMENTS
    contacts=[v for v in t['facilities']if v['lat']]
    assert len(contacts)==7
    for v in contacts:
        point=Point(project.transform(float(v['lon']),float(v['lat'])))
        assert [i for i,g in polygons.items()if g.contains(point)]==([v['site']]if v['site']else[])
    assert len(t['fluids'])==39 and len(t['unitcheck'])==149 and len(t['growth'])==14 and len(t['thermal'])==8
    assert [v['id']for v in t['fluids']if v['sample']=='DZ 3/II']==['Z02','Z05']
    assert len(t['analytes'])==429
    assert Counter(v['state']for v in t['analytes'])=={'numeric':378,'blank':47,'upper bound':4}
    cells={(r['id'],r['ion_print']):r['raw']for r in t['analytes']}
    assert cells['Z02','Na+']=='8281'and cells['Z05','Na+']=='11963'
    assert cells['A25','I-']=='<0,1' and cells['Z12','Mg2+']=='<2000'
    for r in t['unitcheck']:
        assert r['left']==cells[r['id'],r['ion']]
        assert r['mass_division_fits']=='1' and r['meq_to_mol_fits']=='0'
        assert abs(float(r['left'])/float(r['divisor'])-float(r['right']))<=float(r['allowance'])
    if original:
        for r in t['sources']:
            assert a.sha(r['file'])==r['sha256']and a.url(r['file'])==r['url']
        fresh=m.datasets({k:m.clean(v)for k,v in a.assemble(refresh=True).items()})
        for k in t:assert t[k]==fresh[k],k
    print('Croatia · 738 fields, 72 overlap pairs, 227 non-field entries, 32 facilities. Ljubija · 429 cells and 149 unit checks.')
