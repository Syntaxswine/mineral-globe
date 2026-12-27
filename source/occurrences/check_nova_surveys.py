"""Reconcile the public map with the frozen provincial features and Spanish surveys."""
from collections import Counter, defaultdict
import csv
import math
from pathlib import Path
import re
import subprocess
import tempfile
import zipfile
from inventory_inputs import INPUTS

BASE = Path(__file__).resolve().parent

def verify_public(table,rows,data):
    checked = table('Vugg-Spain-surveys.csv')
    assert len(checked)==len({a['site_id'] for a in checked})==86
    assert Counter(a['action'] for a in checked)=={'hold':72,'retain coordinates':5,'use station metres':9}
    assert len(data['survey86'])==27
    for a in checked:
        key = a['site_id']
        assert (a['action']!='hold')==(key in rows)==bool(a['accepted_ine'])
        if a['linkage']:
            assert all(a[k]==str(v) for k,v in data['survey86'][key].items())
    cards = table('Vugg-Castilla-Leon.csv')
    assert len(cards)==len(data['cyl'])==2460
    for a in cards:assert a=={k:str(v) for k,v in data['cyl'][a['site_id']].items()}
    links = defaultdict(list)
    stations = table('Vugg-Cantabrian.csv')
    assert [int(s['station']) for s in stations]==list(range(1,2077))
    for s in stations:
        if s['bdmin_same_metres']:
            for key in s['bdmin_same_metres'].split(' | '):
                links[key].append([s['station'],int(s['page']),s['url']])
    assert len(links)==290 and links==data['cvc']['links']
    for a in checked:
        if a['near_cvc']:
            key = a['site_id']
            assert key not in rows
            assert all(a[k]==str(v) for k,v in data['cvc']['leads'][key].items())
    locations = defaultdict(list)
    import qin
    qin_pairs={qin.ref(k)for k in qin.MULTI}
    for i,x,y in data['extra']:
        key = data['rows'][i][7]
        assert key in data['details'] or key in ('PAC-6','INEA-2','SKN-10','KYQ-1','KYQ-3','KYQ-4','KYQ-5','BMQ-1') or key.startswith('NSM-') or key in qin_pairs
        locations[key].append([x,y])
    features = defaultdict(list)
    for a in table('Vugg-Nova-Scotia.csv'):
        key = a['site_id']
        v = data['regional'][key]
        assert v['name']==a['Name'] and v['status']==a['Status'] and v['raw']==a['Comm_list']
        assert v['url']==a['hotlink'] and v['nsMinerals']==a['Min_list']
        features[key].append([float(a['Lon_WM84dd']),float(a['Lat_WM84dd']),int(a['Coorid'])])
    assert len(features)==186 and sum(map(len,features.values()))==356
    for key,pts in features.items():
        assert data['regional'][key]['nsPoints']==pts
        assert [rows[key][:2],*locations[key]]==[p[:2] for p in pts]
    openings = table('Vugg-Nova-openings.csv')
    assert len(openings)==len(data['openings'])==8619
    for a,p in zip(openings,data['openings']):
        assert a['site_id'] not in rows and a['site_id'] not in data['regional']
        assert [str(v) if v is not None else '' for v in p]==[a[k] for k in
            'ShaftID Lon_WM84dd Lat_WM84dd S_Location County Opening_ty labels Comm_list xy_sources quality'.split()]
    print('Verified 86 decisions, 2,460 card links, 356 producer positions and 8,619 separate openings in public HTML.')

def verify_sources(table,areas,sheets):
    import pyogrio
    import pyproj
    import shapely as sh
    for name,file,layer in [('Vugg-Nova-Scotia.csv','nsdp002.zip','d002nsmo.shp'),
                             ('Vugg-Nova-openings.csv','nsdp010.zip','d010nssh.shp')]:
        with zipfile.ZipFile(BASE/file) as z:
            part, = [p for p in z.namelist() if p.endswith(layer)]
        meta,_,geom,cols = pyogrio.raw.read('/vsizip/'+(BASE/file).as_posix()+'/'+part)
        info = dict(zip(meta['fields'],cols))
        wanted = {i for i in range(len(geom)) if 'Status' not in info or info['Status'][i] in ('Producer','Past Producer')}
        for a in table(name):
            i = int(a['feature'])-1
            wanted.remove(i)
            for k in a.keys()-{'site_id','input','feature','labels'}:
                v = info[k][i]
                assert a[k]==('' if v is None else str(v)),(name,i,k)
            assert a['site_id']==('NSM-'+a['Occ_num'] if 'Occ_num' in a else 'NSO-'+a['ShaftID'].upper())
        assert not wanted
    cards = table('Vugg-Castilla-Leon.csv')
    printed = {}
    for a in cards:
        path = a['input']
        if path not in printed:
            printed[path] = subprocess.check_output(['pdftotext','-layout','-enc','UTF-8',str(BASE/path),'-']).decode().split('\f')
        p = printed[path][int(a['page'])-1]
        assert a['url']==INPUTS[path]+'#page='+a['page']
        assert int(re.search(r'BDMIN\s+(\d+)',p)[1])==int(a['site_id'][3:])
        assert int(re.search(r'Nº Explotación\s+(\d+)',p)[1])==int(a['station'])
    towns = {k[-5:]:g for k,g in areas.items() if len(k)==11}
    with (BASE/'survey_stations.csv').open(encoding='utf8') as f:
        source = {a['site_id']:a for a in csv.DictReader(f)}
    with tempfile.TemporaryDirectory(dir='.') as temp,zipfile.ZipFile(BASE/'penr2009.zip') as arc:
        path = Path(temp,'PENR2009.gsb').absolute()
        path.write_bytes(arc.read(path.name))
        datum = pyproj.Transformer.from_pipeline('+proj=hgridshift +grids=./'+path.relative_to(Path.cwd()).as_posix())
        for a in table('Vugg-Spain-surveys.csv'):
            if not a['linkage']:continue
            assert all(a[k]==v for k,v in source.pop(a['site_id']).items())
            pair = int(a['easting']),int(a['northing'])
            if a['linkage']=='BDMIN code':
                p = printed[a['report']+'.pdf'][int(a['page'])-1]
                assert tuple(int(re.search(k+r'\s+([\d.]+)',p)[1].replace('.','')) for k in ('UTMX','UTMY'))==pair
                assert re.search(r'Huso\s+(\d+)',p)[1]==a['zone'] and 'ED 50' in p
            def grid(field):return pyproj.Transformer.from_crs(4230,23000+int(a[field]),always_xy=True)
            xy = float(a['longitude']),float(a['latitude'])
            inferred = grid('inverse_zone').transform(*datum.transform(*xy,direction='INVERSE',errcheck=True))
            assert tuple(map(round,inferred))==(int(a['recovered_e']),int(a['recovered_n']))
            ll = datum.transform(*grid('zone').transform(*pair,direction='INVERSE'),errcheck=True)
            assert math.dist(ll,(float(a['station_lon']),float(a['station_lat'])))<1e-8
            if a['accepted_ine']:
                point = sh.Point(*ll)
                assert point.within(towns[a['accepted_ine']])
                if a['linkage']!='BDMIN code':
                    assert any(point.within(g) for g in sheets[int(a['printed_sheet'])])
        pairs = defaultdict(list)
        project = pyproj.Transformer.from_crs(4230,23030,always_xy=True)
        import json
        for name in ('Vugg-workings.csv','Vugg-workings-review.csv'):
            for a in table(name):
                if a['source']!='ES':continue
                fields = json.loads(a['source_fields_json'])
                old = datum.transform(fields['X'],fields['Y'],direction='INVERSE')
                if all(map(math.isfinite,old)):
                    pairs[tuple(map(round,project.transform(*old)))].append(a['site_id'])
        pages = subprocess.check_output(['pdftotext','-layout','-enc','UTF-8',str(BASE/'cvc.pdf'),'-']).decode().split('\f')
        for a in table('Vugg-Cantabrian.csv'):
            pair = int(a['easting']),int(a['northing'])
            assert set(pairs[pair])==(set(a['bdmin_same_metres'].split(' | ')) if a['bdmin_same_metres'] else set())
            line = ' '.join(a[k] for k in ('station','material_line','sheet','easting','northing','state'))
            assert ' '.join(line.split()) in ' '.join(pages[int(a['page'])-1].split())
        del datum
    assert not source
    print('Checked both Nova Scotia feature selections, card IDs, all seven card pairs and 27 survey transformations.')
