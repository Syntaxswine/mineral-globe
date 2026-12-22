"""Victoria MINSITE (CC BY 4.0). Preserve production text and the independent mineral lists."""
import json
from pathlib import Path
from collections import Counter

dataset='https://discover.data.vic.gov.au/dataset/mines-and-mineral-occurrence-sites'
query='https://opendata.maps.vic.gov.au/geoserver/wfs?service=WFS&version=2.0.0&request=GetFeature&typeNames=open-data-platform%3Aminsite&outputFormat=application%2Fjson&srsName=EPSG%3A4326&count=20000&sortBy=siteid'
def register(put,links):
    links['vic-data.json']='https://discover.data.vic.gov.au/api/3/action/package_show?id=mines-and-mineral-occurrence-sites'
    ids=set()
    kinds=Counter()
    for start in range(0,18794,5000):
        suffix='-'+str(start) if start else ''
        path='vic-minsite'+suffix+'.geojson'
        links[path]=query+('&startIndex='+str(start) if start else '')
        page=json.loads(Path(path).read_bytes())
        assert page['totalFeatures']==18794
        for f in page['features']:
            r=f['properties']
            key=str(r['siteid'])
            assert key not in ids and r['site_type']=='MINE'
            ids.add(key)
            kinds[r['mine_type']]+=1
            if r['mine_type']!='Production Centre':continue
            x,y=f['geometry']['coordinates']
            assert 140<x<151 and -40<y<-33 and f['geometry']['type']=='Point'
            def clean(k):return r[k].strip()
            def labels(k):return ', '.join(t.strip() for t in r[k].split(';') if t.strip())
            loc='MINSITE · SITEID '+key+' · '+f['id']
            fields=[['Associated',t.strip(),key+' · MIN_ASS '+str(i)] for i,t in enumerate(r['min_ass'].split(';'),1) if t.strip()]
            url=query.split('&count=')[0]+'&CQL_FILTER=siteid%3D'+key
            put('VIC-'+key,'VIC',x,y,'Australia','Victoria',clean('mine_name'),r['mine_type'],
                labels('pri_comm'),labels('sec_comm'),labels('miningmeth'),url,
                ' | '.join(filter(None,[clean('pri_comm'),clean('sec_comm')])),file=path,locator=loc,
                locality=clean('field_name'),deposit=clean('dep_ty_sp'),rocks=clean('host_lith'),fields=fields,
                position=clean('locn_meth'),accuracy='' if r['locn_acc']==-999 else str(r['locn_acc']),
                references=clean('ref_ids'),production=[clean(k) for k in ('prod_comm','prod','prod_units')])
    assert len(ids)==18794 and kinds['Production Centre']==17116
    print('Victoria',kinds)
