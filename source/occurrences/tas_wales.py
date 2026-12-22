"""Read saved public layers. Keep repeated Tasmanian source rows under one stable ID."""
import json,re
from datetime import date,timedelta
from pathlib import Path
from collections import defaultdict

tas='https://data.stategrowth.tas.gov.au/ags/rest/services/MRT/Mineral_Resources_Tasmania_OGC/MapServer/3'
wales='https://datamap.gov.wales/layers/geonode%3Anrw_metal_mines'
urls={'wales-source22.json':'https://datamap.gov.wales/geoserver/geonode/ows?service=WFS&version=1.0.0&request=GetFeature&typeName=geonode:nrw_metal_mines&outputFormat=application%2Fjson&srsName=EPSG:4326',
      'tas-source22.json':'https://data.stategrowth.tas.gov.au/ags/rest/services/MRT/Mineral_Resources_Tasmania_OGC/MapServer/3/query?where=1%3D1&outFields=GID,DEPOSIT_ID,DEPOSIT_NAME,REPORT_REFERENCES,DETAILS,ALIAS,PARENT_ID,TYPE,DEPOSIT_TYPE,COMMODITIES,LOCALITY,LOCATION_ACCURACY,LOCATION_METHOD,OPERATIONAL_STATUS,STATUS_DATE,DEPOSIT_SIZE,ORE_DESCRIPTION,GANGUE&outSR=4326&returnGeometry=true&f=json',
      'tas-count22.json':tas+'/query?where=1%3D1&returnCountOnly=true&f=json','tas-meta22.json':tas+'?f=pjson'}
def read(name):return json.loads(Path(name).read_bytes())
def register(put,links):
    links.update(urls)
    path='wales-source22.json'
    geo=read(path)
    assert geo['numberMatched']==len(geo['features'])==1470
    for f in geo['features']:
        if not f['geometry']['coordinates']:
            assert f['id']=='nrw_metal_mines.76' and not f['properties']['mineref'].strip()
            continue
        x,y=f['geometry']['coordinates']
        r={k:str(v or '').strip()for k,v in f['properties'].items()}
        code=r['mineref']
        # Preserve ambiguous abbreviations rather than expanding by guesswork.
        ore=r['ore']
        product=ore.title() if ore.upper() in ('BARYTES','GOLD','ARSENIC','ZINC','LEAD','COPPER','SILVER') else ore
        put('WLS-'+code,'WLS',x,y,'United Kingdom','Wales · '+r['county'],r['minename'],'Disused',product,'','',
            wales,ore,locator='mineref '+code+' · '+f['id']+' · NGR '+r['ngrletter']+' '+r['ngreast']+' '+r['ngrnorth'],
            file=path,aliases=r['minealias'],years=r['operated'],locality=r['district'],position='Site centre')
    path='tas-source22.json'
    layer=read(path)
    assert len(layer['features'])==read('tas-count22.json')['count']==8301 and not layer.get('exceededTransferLimit')
    grouped=defaultdict(list)
    for f in layer['features']:
        r=f['attributes']
        if r['OPERATIONAL_STATUS'] not in ('Fully Operating','Occasionally Operating','Abandoned','Non-operating'):continue
        if r['DEPOSIT_TYPE'] not in ('Mine or Prospect','Area of alluvial workings'):continue
        if re.search('prospect|occurrence',r['DEPOSIT_NAME'],re.I):continue
        grouped[r['DEPOSIT_ID']].append(f)
    for code,rows in grouped.items():
        r=rows[0]['attributes']
        g=rows[0]['geometry']
        assert all(f['geometry']==g and all(f['attributes'][k]==v for k,v in r.items() if k not in ('GID','TYPE')) for f in rows)
        locator='DEPOSIT_ID '+str(code)+' · GID '+', '.join(str(f['attributes']['GID']) for f in rows)
        gangue=[['Gangue',n.strip(),locator+' · GANGUE']for n in (r['GANGUE']or'').split(',') if n.strip()]
        d=r['STATUS_DATE']
        dt=(date(1970,1,1)+timedelta(days=d//86400000)).isoformat() if d is not None else ''
        goods=r['COMMODITIES']or''
        put('TAS-'+str(code),'TAS',round(g['x'],7),round(g['y'],7),'Australia','Tasmania',r['DEPOSIT_NAME'],
            r['OPERATIONAL_STATUS'],goods if goods!='Unknown' else '','','',r['DETAILS'],goods,
            locator=locator,file=path,locality=r['LOCALITY'],position=r['LOCATION_METHOD'],accuracy=r['LOCATION_ACCURACY'],
            aliases=r['ALIAS'],deposit=r['DEPOSIT_TYPE']+' · '+' / '.join(f['attributes']['TYPE'] for f in rows),
            fields=gangue,dated=dt,references=r['REPORT_REFERENCES'])
    assert len(grouped)==5651
