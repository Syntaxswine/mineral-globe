"""Geological Survey Ireland, Quarry Directory 2014 (CC BY 4.0). No contact fields."""
import csv,json,math
from collections import defaultdict
from contextlib import nullcontext
from pathlib import Path
from pyproj import Transformer

query='https://gsi.geodata.gov.ie/server/rest/services/Minerals/IE_GSI_Quarry_Directory_2014_50K_IE26_ITM/MapServer/0/query?where=1%3D1&outFields=OBJECTID,ID,X_ITM,Y_ITM,QUARRY_NO,QUARRYNAME,SITECOUNTY,STATUS2012,PRODUCTSUM,YROUTPUT_T,PROCESSING,ROCK_TYPE,DIM_STONE&returnGeometry=false&outSR=4326&orderByFields=OBJECTID&f=json'
archive='gsi-2014.json'

def register(put,links,*,output=None):
    links[archive]=query
    page=json.loads(Path(archive).read_bytes())
    rows=[f['attributes'] for f in page['features']]
    assert not page.get('exceededTransferLimit')
    assert len(rows)==len({r['ID'] for r in rows})==len({r['OBJECTID'] for r in rows})==234
    groups=defaultdict(list)
    for r in sorted(rows,key=lambda a:a['OBJECTID']):
        groups[r['QUARRY_NO'],r['QUARRYNAME'],r['SITECOUNTY']].append(r)
    assert len(groups)==211
    tr=Transformer.from_crs(2157,4326,always_xy=True)
    with (nullcontext(output) if output is not None else
          Path('../../Vugg-Ireland.csv').open('w',encoding='utf-8-sig',newline='')) as f:
        w=csv.writer(f,lineterminator='\n')
        keys=query.split('outFields=')[1].split('&')[0].split(',')
        w.writerow(['site_id',*keys,'record_url'])
        for (num,name,county),g in groups.items():
            def itm(r):return r['X_ITM'],r['Y_ITM']
            a=g[0]
            assert all(math.dist(itm(r),itm(s))<2 for r in g for s in g)
            assert len({r['STATUS2012'] for r in g})==1
            lon,lat=tr.transform(*itm(a))
            assert -11<lon<-5 and 51<lat<56
            code='IEQ-'+str(min(int(r['ID']) for r in g))
            ids=','.join(str(r['OBJECTID']) for r in g)
            url=query.replace('1%3D1','OBJECTID%20IN%20%28'+ids+'%29')
            def labels(k):return ' | '.join(dict.fromkeys((r[k] or '').strip() for r in g if (r[k] or '').strip()))
            for r in g:w.writerow([code,*(r[k] for k in keys),url])
            put(code,'IEQ',lon,lat,'Ireland',county,name,'2012 · '+(labels('STATUS2012') or 'Status unknown'),
                labels('PRODUCTSUM'),'',labels('PROCESSING'),url,labels('PRODUCTSUM'),
                file=archive,locator='GSI 2014 · '+num+' · OBJECTID '+ids,rocks=labels('ROCK_TYPE'),
                position='Irish Transverse Mercator · OBJECTID '+str(a['OBJECTID']),
                quarry=[[r[k] for k in ('OBJECTID','ROCK_TYPE','PRODUCTSUM','DIM_STONE','YROUTPUT_T')] for r in g])
