"""Independent checks of the public evidence links and the original survey files."""
from collections import Counter,defaultdict
import json
import math
from pathlib import Path
import subprocess
import tempfile
import zipfile

BASE=Path(__file__).resolve().parent

def verify_public(table,rows,data):
    leads=table('Vugg-Spain-leads.csv')
    assert len(leads)==len(data['cvc']['reviews'])==15
    stations=table('Vugg-CVC-workings.csv')
    assert Counter(r['decision'] for r in stations)=={'mapped':1434,'existing metres':265,'check municipality':192,
                                                      'indication':164,'sheet conflict':21}
    assert Counter(r['state'] for r in stations if r['decision']=='mapped')=={'EA':126,'EI':21,'EB':1287}
    assert sum(r['decision']=='mapped' and float(r['distance_m'])<=250 for r in stations)==235
    for s in stations:
        key=s['site_id']
        assert (s['decision']=='mapped')==(key in rows)==(key in data['regional'])
        if key in rows:
            assert rows[key][:2]==[float(s['longitude']),float(s['latitude'])]
            v=data['regional'][key]
            assert v['raw']==s['materials'] and v['url']==s['url'] and v['area']
            assert v['cvcPoint']==[int(s['easting']),int(s['northing']),s['sheet'],s['state'],s['nearest_working'],float(s['distance_m'])]
            assert s['town_check']==s['sheet_check']=='1' and not s['bdmin_same_metres']
    assert sum(a['station_decision']=='mapped' for a in leads)==10
    for a in leads:
        key=a['site_id']
        assert key not in rows and a['action']=='hold'
        assert a=={k:str(v) for k,v in data['cvc']['reviews'][key].items()}
        s=stations[int(a['station'])-1]
        assert s['source_line']==a['station_line'] and s['url']==a['annex_url']
        d=math.dist([int(a['original_e']),int(a['original_n'])],[int(s['easting']),int(s['northing'])])
        assert round(d,1)==float(a['distance_m'])>0
    canada=table('Vugg-Canada-900A.csv')
    assert Counter(a['link'] for a in canada)=={'mapped':176,'comparison':812,'processing only':75,
        'ambiguous':12,'multiple rows in edition':14,'no close name match':474,'coordinate conflict':38}
    linked=defaultdict(list)
    for a in canada:
        key=a['site_id']
        if not key:continue
        assert float(a['gap_deg'])<=0.001 and float(a['offset_m'])<=1000
        assert rows[key][2].casefold()==a['name'].casefold() and rows[key][9]==a['province']
        if a['year']=='2025':
            assert rows[key][:2]==[float(a['longitude']),float(a['latitude'])]
            assert rows[key][4]==a['products'].strip() and rows[key][8]==a['method']
        linked[key].append([int(a['year']),int(a['feature']),a['products'],a['method'],float(a['offset_m'])])
    assert len(linked)==176
    for k,years in linked.items():
        assert len({r[0] for r in years})==len(years)
        assert years==data['regional'][k]['canHistory'] and years[-1][0]==2025
        assert not data['regional'][k].get('history') and k not in data['details']
    print('Checked all 15 leads, 2,076 station decisions and 1,601 Canadian edition rows against the public map.')

def verify_sources(table,areas,sheets):
    import pyogrio
    import pyproj
    import shapely as sh
    from pypdf import PdfReader
    main=subprocess.check_output(['pdftotext','-layout','-enc','UTF-8',str(BASE/'cvc-main.pdf'),'-']).decode().split('\f')
    for a in table('Vugg-Spain-leads.csv'):
        assert a['report_line'] in ' '.join(main[int(a['main_page'])-1].split())
    for file,page in [('sid168052.pdf',191),('sid168053.pdf',204)]:
        assert PdfReader(BASE/file).pages[page-1].images
    controls={'0101001':(728600,4760000),'0101002':(727225,4759300),'0101003':(726900,4559350),
              '0101004':(728450,4749500),'0612001':(628450,4447500),'0612002':(627450,4443150),
              '0612003':(627700,4435850),'0612004':(628200,4435200),'0612005':(628050,4434900),
              '0612006':(728700,4433900),'0612007':(629400,4433200)}
    towns={k[-5:]:v for k,v in areas.items() if len(k)==11}
    with tempfile.TemporaryDirectory(dir='.') as temp,zipfile.ZipFile(BASE/'penr2009.zip') as arc:
        path=Path(temp,'PENR2009.gsb').absolute()
        path.write_bytes(arc.read(path.name))
        datum=pyproj.Transformer.from_pipeline('+proj=hgridshift +grids=./'+path.relative_to(Path.cwd()).as_posix())
        grid={z:pyproj.Transformer.from_crs(4230,23000+z,always_xy=True) for z in (29,30)}
        for s in table('Vugg-workings.csv'):
            key=s['site_id'][3:]
            if s['source']!='ES' or key not in controls:continue
            a=json.loads(s['source_fields_json'])
            pair=grid[29 if key.startswith('0101') else 30].transform(*datum.transform(a['X'],a['Y'],direction='INVERSE'))
            assert tuple(map(round,pair))==controls.pop(key)
        assert not controls
        for s in table('Vugg-CVC-workings.csv'):
            if s['decision']!='mapped':continue
            pt=sh.Point(datum.transform(*grid[30].transform(float(s['easting']),float(s['northing']),direction='INVERSE')))
            assert abs(pt.x-float(s['longitude']))<1e-8 and abs(pt.y-float(s['latitude']))<1e-8
            assert towns[s['located_at'][-5:]].contains(pt)
            assert any(g.contains(pt) for g in sheets[int(s['sheet'])])
        del datum
    groups=defaultdict(list)
    for r in table('Vugg-Canada-900A.csv'):groups[r['input']].append(r)
    for file,group in groups.items():
        uri='/vsizip/'+(BASE/file).as_posix()+'/'+group[0]['layer']
        meta,_,geom,cols=pyogrio.raw.read(uri)
        assert len(group)==len(geom)
        fields=dict(zip(meta['fields'],cols))
        for j,a in enumerate(group):
            assert int(a['feature'])==j+1
            for key,opts in [('name','NAME_E OPERATIO_E OPERATION_'),('products','PRD_DESC_E COM_DESC_E COMMODITY_'),
                             ('owner','OWNER_E'),('method','FAC_DESC_E FACILITY_E'),('locality','CITY_E')]:
                field=next(k for k in opts.split() if k in fields)
                actual=str(fields[field][j] or '').strip()
                assert a[key].strip()==actual or (file=='can2025.zip' and j==110 and key=='method' and actual+'r'==a[key])
            assert (float(a['longitude']),float(a['latitude']))==(fields['LONGITUDE'][j],fields['LATITUDE'][j])
    print('Verified CVC report lines and map positions, 11 control pairs and eight Canadian shapefiles.')
