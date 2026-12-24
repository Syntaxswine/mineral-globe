"""Recheck the two added ledgers against the shipped globe and the source snapshots."""
import csv
import json
import math
from collections import Counter, defaultdict
from pathlib import Path
import tempfile
import zipfile

from inventory_inputs import INPUTS

BASE = Path(__file__).resolve().parent

def verify_public(table,rows,data):
    stations = table('Vugg-Spain-UTM.csv')
    with (BASE/'stations.csv').open(encoding='utf8',newline='') as fp:
        printed = {r['site_id']:r for r in csv.DictReader(fp)}
    assert len(printed)==len(stations)==len(data['utm'])==49
    decisions = {r['site_id']:r for r in data['spain']}
    for s in stations:
        site = s['site_id']
        a = decisions[site]
        assert printed.pop(site).items()<=s.items()
        assert {k:str(v) for k,v in data['utm'][site].items()}==s
        assert s['bdmin_url']==a['source_url'] and s['bdmin_material']==a['substance']
        assert s['report_url']==INPUTS[s['report']+'.pdf']+'#page='+s['page']
        assert (a['longitude'],a['latitude'])==(float(s['published_lon']),float(s['published_lat']))
        same = (s['easting'],s['northing'])==(s['reconstructed_e'],s['reconstructed_n'])
        assert same==(s['pair_match']=='yes')==(site in rows)==(a['decision']=='reprojected')
        assert float(s['inverse_residual_m'])<.1 and float(s['etrs89_control_m'])>230
        if same:
            assert s['printed_checks']=='111' and a['plus6']=='111'
            assert rows[site][:2]==[float(s['printed_lon']),float(s['printed_lat'])]
            assert 15<float(s['distance_from_plus6_m'])<18
        else:
            assert (int(s['e_delta_m']),int(s['n_delta_m']))=={
                'ES-0414004':(-29620,10),'ES-0495006':(0,-4)}[site]
    sa = table('Vugg-South-Australia.csv')
    assert len(sa)==len({r['feature'] for r in sa})==5548
    assert Counter(r['decision'] for r in sa)=={'mapped':5411,'linked':16,'outside screen':10,'excluded status':111}
    reg = {k:v for k,v in data['regional'].items() if v['source']=='SA'}
    first = {r['site_id']:r for r in sa if r['decision']=='mapped'}
    assert set(first)==set(reg)=={k for k in rows if k.startswith('SA-')}
    assert Counter(a['layer'] for a in first.values())=={'Mine':2243,'Quarry':1975,'Pit / cut':813,'Diggings':380}
    grouped = defaultdict(list)
    for a in sa:
        k = a['site_id']
        assert k=='SA-'+a['mineral_deposit_no']
        assert (k in reg)==(a['decision'] in ('mapped','linked'))
        if k in reg:
            grouped[k].append(a)
            assert a['feature'] in reg[k]['locator']
            assert rows[k][:9]==[float(a['map_lon']),float(a['map_lat']),a['deposit_name'],'Australia',
                a['deposit_commodities'],'',a['status_type_value'],k,a['layer']]
    for k,r in first.items():
        v = reg[k]
        assert v['saRows']==len(grouped[k])
        assert v['saGrid']==[int(r['zone']),float(r['easting']),float(r['northing'])]
        assert v['raw']==r['deposit_commodity_codes'] and v['url']==r['url']
        assert v['saProd']==r['db_production'] and (v['references'] or '')==r['main_reference']
        assert k not in data['details'] and not v.get('history') and not v.get('fields')
        for attr,key in [('saOre','ore_lithology'),('saHost','host_lithology'),('saMajor','major_commodity_code'),('saGeochem','geochem_association')]:
            assert v[attr]==' | '.join(dict.fromkeys(p[key] for p in grouped[k] if p[key]))
    print('Reconciled 49 UTM records and 5,548 SARIG features to the public release.')

def penalba(station):
    """Lleida PDF p.153, station dot centres in pixels from the top left of this crop.
    pdftoppm -f 153 -l 153 -singlefile -scale-to 6900 -x 2770 -y 2270 -W 1080 -H 780 -png lleida.pdf crop
    """
    import numpy as np
    from pyproj import Transformer
    # Station, crop x and y, printed X and Y, inferred zone. Table pp.160–161.
    controls = [
        (130,565,186,255425,4604400,31),
        (134,247,263,746600,4601700,30),
        (138,278,282,747325,4601150,30),
        (150,281,327,747500,4600275,30),
        (154,654,351,257900,4599925,31),
        (162,202,415,745250,4597800,30),
        (167,467,478,251650,4595900,31),
        (179,672,658,258000,4590350,31),
        (189, 76,770,742600,4587200,30)]
    east = Transformer.from_crs(23030,23031,always_xy=True)
    grid = np.array([east.transform(x,y) if z==30 else (x,y) for _,_,_,x,y,z in controls])
    px = np.array([[i,j,1] for _,i,j,*_ in controls])
    def fit(mask):
        return np.linalg.lstsq(px[mask],grid[mask],rcond=None)[0]
    pred = [386,502,1] @ fit(slice(None))  # Station 172 excluded from every fit
    residuals = [np.linalg.norm(px[i] @ fit(np.arange(len(px))!=i) - grid[i]) for i in range(len(px))]
    rmse = np.sqrt(np.mean(np.square(residuals)))
    est = math.dist(pred,(int(station['reconstructed_e']),int(station['reconstructed_n'])))
    printed = math.dist(pred,(int(station['easting']),int(station['northing'])))
    assert station['pair_match']=='no' and (round(est),round(printed),round(rmse))==(195,29815,620)
    print('Peñalba station 172, map fit in ED50 / 31N:',pred.round(), 'held-out RMS (m)',round(rmse))

def verify_sources(table,areas,sheets):
    import pyogrio
    import pyproj
    import shapely as sh
    from pypdf import PdfReader
    # Check the projection and datum operations in separate steps.
    from30 = pyproj.Transformer.from_crs(4230,23030,always_xy=True)
    from31 = pyproj.Transformer.from_crs(23031,4230,always_xy=True)
    reports = {doc:PdfReader(BASE/(doc+'.pdf')) for doc in ('lleida','huesca','tortosa')}
    pages, image_only = {},set()
    review = {r['site_id']:r for r in table('Vugg-Spain-review.csv')}
    penalba(next(r for r in table('Vugg-Spain-UTM.csv') if r['site_id']=='ES-0414004'))
    with tempfile.TemporaryDirectory(dir='.') as temp,zipfile.ZipFile(BASE/'penr2009.zip') as archive:
        path = Path(temp,'PENR2009.gsb').absolute()
        path.write_bytes(archive.read('PENR2009.gsb'))
        datum = pyproj.Transformer.from_pipeline('+proj=hgridshift +grids=./'+path.relative_to(Path.cwd()).as_posix())
        for r in table('Vugg-Spain-UTM.csv'):
            site = r['site_id']
            a = review[site]
            pdf = r['report'],int(r['page'])
            if pdf not in pages:
                pages[pdf] = ''.join(reports[pdf[0]].pages[pdf[1]-1].extract_text().split())
            if r['easting']+r['northing'] not in pages[pdf]:
                image_only.add(site)
            xy = float(a['longitude']),float(a['latitude'])
            pair = from30.transform(*datum.transform(*xy,direction='INVERSE',errcheck=True))
            assert tuple(map(round,pair))==(int(r['reconstructed_e']),int(r['reconstructed_n']))
            expected = datum.transform(*from31.transform(int(r['easting']),int(r['northing'])),errcheck=True)
            assert math.dist(expected,(float(r['printed_lon']),float(r['printed_lat'])))<1e-8
            pt = sh.Point(*expected)
            mask = [pt.within(areas[a[k]]) for k in ('province_code','town_code')]
            mask.append(any(pt.within(poly) for poly in sheets[int(a['sheet'])]))
            assert ''.join(str(int(b)) for b in mask)==r['printed_checks']
        del datum
    print('49 station projections verified. Pairs requiring visual lookup in this PDF reader:',sorted(image_only))
    # Match the complete WFS properties including variants and duplicate rows, independent of feature order.
    def features(name):return json.loads((BASE/name).read_bytes())['features']
    def key(f):return (tuple(f['geometry']['coordinates']),tuple(sorted(f['properties'].items())))
    full = features('sarig-all.json')
    assert len(full)==8865
    remaining = Counter(key(f) for f in full if f['properties']['operation_type'] in {'UG','DG','PC','OQ'})
    assert sum(remaining.values())==5548
    _,_,geom,cols = pyogrio.raw.read('/vsizip/'+(BASE/'ne-admin1.zip').as_posix(),columns=['iso_3166_2'])
    border = sh.from_wkb(geom[list(cols[0]).index('AU-SA')])
    extracts,seen = {},set()
    for r in table('Vugg-South-Australia.csv'):
        name = r['input']
        if name not in extracts:extracts[name]=features(name)
        f = extracts[name][int(r['data_row'])-1]
        assert f['id']==r['feature']
        remaining[key(f)]-=1
        assert all((' '.join(str(v).split()) if v is not None else '')==r[k] for k,v in f['properties'].items() if k in r)
        assert tuple(f['geometry']['coordinates'])==(float(r['map_lon']),float(r['map_lat']))
        gap = border.distance(sh.Point(*f['geometry']['coordinates']))
        assert abs(gap-float(r['gap_deg']))<1e-6
        k = r['mineral_deposit_no']
        excluded = r['status_type_value'] in ('','Exploration','Not worked','Unknown','Recreation')
        assert r['decision']==('excluded status' if excluded else 'outside screen' if gap>.05 else 'linked' if k in seen else 'mapped')
        seen.add(k)
    assert not any(remaining.values()) and len(seen)==5532
    for file,text in [('sa-olympic.html','Olympic Dam'),('sa-portneill.html','Port Neill No.1')]:
        content = (BASE/file).read_bytes()
        assert text.encode() in content and b'GDA2020' in content
    print('All 5,548 WFS features match the combined 8,865-feature MinDep layer with multiplicities.')
