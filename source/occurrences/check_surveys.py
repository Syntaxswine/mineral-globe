"""Independent checks for the released records. Called by check_workings.py."""
import csv
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path

from inventory_inputs import INPUTS
import check_leads
import check_overlaps
import check_nova_surveys
import check_stations

BASE = Path(__file__).resolve().parent
ROOT = BASE.parent.parent

def table(filename):
    with (ROOT/filename).open(encoding='utf-8-sig',newline='') as fp:
        return list(csv.DictReader(fp))

def verify_public(data,rows,manifest):
    for name in ('Vugg-France.csv','Vugg-Sweden.csv','Vugg-Sweden-sources.csv','Vugg-Spain-review.csv','Vugg-Spain-surveys.csv','Vugg-Castilla-Leon.csv','Vugg-Cantabrian.csv','Vugg-Spain-leads.csv','Vugg-Ayala.csv','Vugg-Spain-overlaps.csv','Vugg-Kukulbey-mines.csv','Vugg-Bukuka-trace.csv','Vugg-Kukulbey.csv','Vugg-country-coverage.csv','Vugg-Greenland.csv','Vugg-Latvia.csv','Vugg-IPIS-sites.csv','Vugg-IPIS-visits.csv','Vugg-ICPE.csv','Vugg-Mayotte.csv','Vugg-islands.csv','Vugg-NE-Asia.csv','Vugg-gazetteer.csv','Vugg-gazetteer-coverage.csv','Vugg-Wunugetushan.csv','Vugg-NE-Asia-studies.csv','Vugg-Manx-fluids.csv','Vugg-Manx-growth.csv','Vugg-phosphate.csv','Vugg-phosphate-studies.csv','Vugg-phosphate-links.csv','Vugg-Bukuka-catalogue.csv','Vugg-Latvia-areas.csv','Vugg-Yearbook.csv','Vugg-point-review.csv','Vugg-Ivigtut.csv','Vugg-Portugal.csv','Vugg-CVC-workings.csv','Vugg-Canada-900A.csv','Vugg-Nova-Scotia.csv','Vugg-Nova-openings.csv','Vugg-Spain-UTM.csv','Vugg-South-Australia.csv'):
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==manifest['audits'][name]
    reg = data['regional']
    review = table('Vugg-Spain-review.csv')
    assert len(review)==len(data['spain'])==len({r['site_id'] for r in review})==135
    assert Counter(r['decision'] for r in review)=={'restored':2,'reprojected':47,'UTM conflict':2,'sheet only':17,'conflict':53,'survey match':14}
    check_overlaps.verify_public(table,rows,data)
    check_leads.verify_public(table,rows,data)
    check_nova_surveys.verify_public(table,rows,data)
    check_stations.verify_public(table,rows,data)
    for a,b in zip(review,data['spain']):
        code = a['site_id']
        assert a=={k:str(v) for k,v in b.items()}
        assert (a['decision']=='restored')==(a['original']=='111')
        assert (a['decision'] in ('restored','reprojected','survey match'))==(code in rows)==(code in reg)
        assert (a['decision'] in ('reprojected','UTM conflict'))==(a['plus6']=='111')==bool(a['candidate_lon'])
        if a['candidate_lon']:
            assert abs(float(a['candidate_lon'])-float(a['longitude'])-6)<1e-10
        if a['decision']=='restored':
            assert rows[code][:2]==[float(a['longitude']),float(a['latitude'])]
        assert a['minus6']!='111' and a['reverse_sign']!='111'
    assert {a['site_id'] for a in table('Vugg-workings-review.csv')}=={
        a['site_id'] for a in review if a['decision'] not in ('restored','reprojected','survey match')}
    bibliography = table('Vugg-Sweden-sources.csv')
    refs = defaultdict(list)
    for a in bibliography:
        refs[a['site_id']].append([int(a['objectid']),a['ref_short'],a['reference'] or a['title'],a['year']])
    assert len(bibliography)==2012 and len(refs)==692
    ores = table('Vugg-Sweden.csv')
    assert len(ores)==707 and set(refs)<={r['site_id'] for r in ores}
    assert Counter(a['status'] for a in ores)=={'Historic':420,'Active mine':14,'Closed mine':273}
    assert sum(a['production_mt']=='' for a in ores)==9
    assert sum(float(a['production_mt'] or 0)>0 for a in ores)==697
    fields = 0
    for a in ores:
        code = a['site_id']
        v = reg[code]
        assert rows[code][2]==a['name_ore_area'] and rows[code][6]==a['status']
        assert rows[code][:2]==[float(a['longitude']),float(a['latitude'])]
        assert v['url']==a['record_url'] and v['years']==a['when_mined']
        assert v['oreProduction']==(float(a['production_mt']) if a['production_mt'] else None)
        assert v['waste']==(float(a['waste_rock_mt']) if a['waste_rock_mt'] else None)
        assert v['grades']=={k:float(t) for k,t in a.items() if k.endswith(('_pc','_ppm')) and t}
        fields += len(v['grades'])
        assert [[r[0]]+[t or '' for t in r[1:]] for r in v['sguRefs']]==refs[code]
        assert not v.get('history') and not v.get('fields')
    assert fields==1716
    france = table('Vugg-France.csv')
    assert len(france)==487 and Counter(a['decision'] for a in france)=={'mapped':485,'linked':1,'held':1}
    for a in france:
        code = a['site_id']
        if a['decision']=='held':
            assert code=='BFC-5901749' and code not in rows and code not in reg
            continue
        if a['decision']=='linked':
            assert code=='BRE-136' and a['data_row']=='184' and 'BRE-184' not in rows
        v = reg[code]
        assert rows[code][:3]==[float(a['longitude']),float(a['latitude']),a['name']]
        assert v['primary']==a['search_labels'] and v['raw']==a['materials']
        assert not v.get('history') and not v.get('fields') and v.get('oreProduction') is None
        raw = json.loads(a['source_fields_json'])
        if code.startswith('BFC-'):
            assert v['limits']==[' '.join((raw[k] or '').split()) for k in ('TMOY_2026','TMAX_2026','M3MOY_2026','M3MAX_2026')]
        else:
            assert v['products']==raw['PRODUITS']
    assert {a['site_id'] for a in ores+france if a.get('decision','mapped')=='mapped'}=={
        k for k,v in reg.items() if v['source'] in ('BRE','BFC','SGU')}
    print('Verified 135 Spanish decisions, 707 Swedish ore records, 1,716 content fields, 2,012 references and 487 French rows.')

def verify_sources():
    import sqlite3
    import zipfile
    import pyogrio
    import shapely as sh
    from pyproj import Transformer
    from spain_review import units
    sources = {r['file']:r for r in table('Vugg-regional-sources.csv')}
    def read(name):return json.loads((BASE/name).read_bytes())
    for name,url in INPUTS.items():
        data = (BASE/name).read_bytes()
        assert hashlib.sha256(data).hexdigest()==sources[name]['sha256']
        assert len(data)==int(sources[name]['bytes']) and url==sources[name]['input_or_query']
    with zipfile.ZipFile(BASE/'es-ign.zip') as z:
        areas = {code:g for k in ('3rd','4th') for code,_,g in units(z,k)}
    sheets = defaultdict(list)
    for i in range(2):
        for t in read(f'hojas{i}.json')['features']:
            sheets[t['attributes']['NUM']].append(sh.Polygon(t['geometry']['rings'][0]))
    for a in table('Vugg-Spain-review.csv'):
        src = read(a['input'])['features'][int(a['data_row'])-1]['attributes']
        assert 'ES-'+src['Codigo_roca']==a['site_id'] and src['Municipio']==a['town']
        x,y = src['X'],src['Y']
        assert (x,y)==(float(a['longitude']),float(a['latitude']))
        for op,z in [('original',x),('plus6',x+6),('minus6',x-6),('reverse_sign',-x)]:
            p = sh.Point(z,y)
            pv = p.within(areas[a['province_code']])
            town = str(int(p.within(areas[a['town_code']]))) if a['town_code'] else '?'
            grid = any(p.within(s) for s in sheets[int(a['sheet'])])
            assert a[op]==str(int(pv))+town+str(int(grid))
    check_overlaps.verify_sources(table)
    check_leads.verify_sources(table,areas,sheets)
    check_nova_surveys.verify_sources(table,areas,sheets)
    check_stations.verify_sources(table,areas,sheets)
    db = sqlite3.connect(':memory:')
    try:
        with zipfile.ZipFile(BASE/'sgu.zip') as z:
            db.deserialize(z.read('malmer_anrikningsverk.gpkg'))
        db.row_factory = sqlite3.Row
        sites = {r['code_ore_area']:r for r in db.execute('select * from malmer where when_mined is not null')}
        refs = {r['objectid']:r for r in db.execute('select * from referenser') if r['code'] in sites}
        assert len(sites)==707 and len(refs)==2012
        tr = Transformer.from_crs(3006,4326,always_xy=True)
        features = {t['properties']['code_ore_area']:t for t in read('sgu-data.json')['features']}
        for a in table('Vugg-Sweden.csv'):
            r = sites.pop(int(a['code_ore_area']))
            assert all(a[k]==('' if r[k] is None else str(r[k])) for k in r.keys() if k!='geom')
            f = features[r['code_ore_area']]
            pt = sh.Point(r['e_sweref'],r['n_sweref'])
            xy = tr.transform(pt.x,pt.y)
            assert all(abs(v-u)<2e-7 for v,u in zip(xy,f['geometry']['coordinates']))
            assert [round(v,8) for v in xy]==[float(a['longitude']),float(a['latitude'])]
            if a['scb_regso']:
                regions = read('regso-'+a['code_ore_area']+'.json')['features']
                assert [t['properties']['regsokod'] for t in regions if pt.within(sh.geometry.shape(t['geometry']))]==[a['scb_regso'].split()[0]]
        for a in table('Vugg-Sweden-sources.csv'):
            r = refs.pop(int(a['objectid']))
            assert all(a[k]==('' if r[k] is None else str(r[k])) for k in r.keys())
        assert not sites and not refs
    finally:
        db.close()
    meta,_,geom,values = pyogrio.raw.read('/vsizip/'+(BASE/'bourgogne.zip').as_posix()+'/N_CARRIERE_P_R27.shp')
    bf = [dict(zip(meta['fields'],r)) for r in zip(*values)]
    tr = Transformer.from_crs(2154,4326,always_xy=True)
    br = read('bretagne.geojson')['features']
    for a in table('Vugg-France.csv'):
        j = int(a['data_row'])-1
        raw = json.loads(a['source_fields_json'])
        if a['input']=='bourgogne.zip':
            assert all((None if bf[j][k] is None else str(bf[j][k]))==v for k,v in raw.items())
            p = sh.from_wkb(geom[j])
            point = tuple(round(t,8) for t in tr.transform(p.x,p.y))
        else:
            assert all(br[j]['properties'][k]==v for k,v in raw.items())
            point = raw['X'],raw['Y']
        assert point==(float(a['longitude']),float(a['latitude']))
    print(f'Verified {len(INPUTS)} additional source files, all 540 longitude tests, ore rows, references and quarry locations.')
