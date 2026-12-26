"""Audit the Tutuila survey, withheld Wassu position and Bukuka water register."""
from collections import Counter
import hashlib
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def verify(data,rows,table,manifest):
    study=data['quarryField']
    for key,n in [('alignment',6),('profiles',1086),('district',252)]:
        fname='Vugg-Shore-'+key+'.csv'
        assert len(study[key])==n
        assert manifest['audits'][fname]==hashlib.sha256((ROOT/fname).read_bytes()).hexdigest()
        assert table(fname)==[{k:str(v) for k,v in row.items()} for row in study[key]]
    photo=study['alignment']
    arrow,platform=photo[4:]
    assert [p['feature'] for p in (arrow,platform)]==['arrow','platform']
    assert arrow['readout_difference_m']==69.1 and platform['station_fit_difference_m']==9.7
    assert max(p['roof_residual_m'] for p in photo[:4])<1
    assert rows['ASQ-1'][:5]==[-170.6921,-14.2879,'Faga’alu quarry','American Samoa','Rock aggregate']
    assert [round(platform[k],4) for k in ['approx_lon','approx_lat']]==rows['ASQ-1'][:2]
    assert data['regional']['ASQ-1']['shore']=='tutuila'
    labels={r['code']:r for r in data['world']}
    assert labels['AS']['public_records']==labels['AS']['point_records']==1
    assert labels['GM']['public_records']==labels['GM']['point_records']==17
    assert all('Wassu' not in r[2] for r in rows.values() if r[3]=='Gambia')
    # Derive the headline counts separately. The supplemental unit is outside the denominator.
    base = [r for code,r in labels.items() if code!='XK']
    lab,inside,books = [sum(bool(r[k]) for r in base) for k in ('public_records','point_records','yearbook_ids')]
    gaps = sum(not (r['public_records'] or r['point_records'] or r['yearbook_ids']) for r in base)
    priority = sum(not (r['public_records'] or r['yearbook_ids']) and (not r['point_records'] or r['code']=='MC') for r in base)
    readme = (ROOT/'README.md').read_text(encoding='utf8')
    assert f'Of {len(base)} countries and territories, **{lab}** have a public inventory label, **{inside}** have mapped interiors and **{books}** have 2024 yearbook listings' in readme
    assert f'**{gaps}** reference labels empty across all three views. **{priority}** remain' in readme
    assert f"**{len(rows):,} mine and quarry records**, of which **{manifest['non_US']:,}**" in readme
    sources={r['file']:r for r in table('Vugg-regional-sources.csv') if r['file'].startswith('fagaalu/')}
    assert len(sources)==9
    for p in study['profiles']+photo:
        src=sources[p['file']]
        assert src['sha256']==p['sha256'] and src['input_or_query']==p['url']
    for year in (2012,2022):
        for east in (533190.5,533210.5,533230.5):
            line=[p for p in study['profiles'] if p['year']==year and p['east_m']==east]
            assert [r['north_m'] for r in line]==[8420520.5-i for i in range(181)]
            south=line[-1]['height_m']
            assert all(abs(r['height_m']-south-r['above_south_m'])<.0011 for r in line)
            assert line[0]['above_south_m']>100 and line[-1]['above_south_m']==0
    water=study['district']
    assert Counter(r['status'] for r in water)=={'Value':211,'Not determined':40,'Unexpanded source flag':1}
    assert len({(r['sample'],r['field']) for r in water})==252
    assert Counter(r['unit'] for r in water)=={'pH':9,'mV':9,'mg/L':99,'µg/L':135}
    index={(r['sample'],r['field']):r['printed'] for r in water}
    assert index['БК-88-144','W']=='н.о.'
    for code,expected in [('БК-15-8',['2,59','671,6','99064','0,26']),('БК-02-12',['6,04','12,0','840,0','0,61'])]:
        assert [index[code,k] for k in ('pH','SO4','Fe','W')]==expected
    assert {q['sample'] for q in water}.isdisjoint({v['sample'] for v in data['lakes']})
    print('One Tutuila working with six profiles. Nine Bukuka district samples remain separate from the 2018 table.')


def sources(table):
    from pyproj import Geod
    import rasterio
    import quarry_checks as q
    from rasterio.windows import Window
    for r in table('Vugg-regional-sources.csv'):
        if r['file'].startswith('fagaalu/'):
            assert hashlib.sha256(Path(r['file']).read_bytes()).hexdigest()==r['sha256']
    geometry,cells=q.ground()
    for k,items in [('alignment',geometry),('profiles',cells),('district',q.chechel())]:
        assert table('Vugg-Shore-'+k+'.csv')==[{a:str(b) for a,b in t.items()} for t in items]
    # Independently sample by ground position, rather than array index.
    for year,name in [(2012,'faDEM12.tif'),(2022,'faDEM22.tif')]:
        with rasterio.open(q.ROOT/name) as dem:
            line=[r for r in cells if r['year']==year]
            native=dem.sample([(r['east_m'],r['north_m']) for r in line])
            for r,raw in zip(line,native):
                assert math.isclose(float(raw[0]),r['height_m'],abs_tol=.000501)
    with rasterio.open(q.ROOT/'fa12.tif') as image:
        for roof in geometry[:4]:
            x,y=roof['photo_col'],roof['photo_row']
            assert max(abs(v-w) for v,w in zip(image.xy(y,x),(roof['east_m'],roof['north_m'])))<.01
            assert image.read([1,2,3],window=Window(x-2,y-2,5,5)).mean()>112
    # The two visitor references are for the monuments, never for extraction.
    g=Geod(ellps='WGS84')
    for lon,lat,m in [(-14.87301,13.69166,519),(-14.873086,13.691716,514)]:
        az,_,dist=g.inv(lon,lat,-14-52/60-39/3600,13+41/60+24/3600)
        assert -112<az<-110 and round(dist)==m
    print('All 1,086 elevation cells replayed. Wassu bearings disagree with the description. Thesis cells still need page review.')
