"""Australian Operating Mines Map 2025, © Commonwealth of Australia (Geoscience Australia) 2026, CC BY 4.0."""
import csv,json
from pathlib import Path

query='https://services.ga.gov.au/gis/rest/services/AustralianOperatingMines/MapServer/@/query?where=1%3D1&outFields=objectid,name,state,latitude,longitude,status,commodity_group,source&returnGeometry=true&outSR=4326&orderByFields=objectid&f=json'
layers=((0,'operating',347),(2,'care',136))
keys=query.split('outFields=')[1].split('&')[0].split(',')
def rows(links):
    for layer,tag,count in layers:
        stem='ga-'+tag
        url=query.replace('@',str(layer))
        links[stem+'.json']=url
        links[stem+'-meta.json']=url.split('/query')[0]+'?f=json'
        links[stem+'-count.json']=url.split('&outFields')[0]+'&returnCountOnly=true&f=json'
        page=json.loads(Path(stem+'.json').read_bytes())
        fs=page['features']
        assert not page.get('exceededTransferLimit') and page['spatialReference']['wkid']==4326
        assert len(fs)==len({v['attributes']['objectid'] for v in fs})==json.loads(Path(stem+'-count.json').read_bytes())['count']==count
        for f in fs:
            a=f['attributes']
            assert all(abs(a[k]-f['geometry'][g])<1e-7 for k,g in [('latitude','y'),('longitude','x')])
            oid=a['objectid']
            yield f'GA-{layer}-{oid}',layer,a,url.replace('1%3D1','objectid%3D'+str(oid)),stem+'.json'

def register(put,links):
    for code,layer,a,url,path in rows(links):
        group=a['commodity_group']
        put(code,'GA',a['longitude'],a['latitude'],'Australia',a['state'].strip(),a['name'],a['status'],
            group,'','',url,group,file=path,locator=f"GA layer {layer} · OBJECTID {a['objectid']}",
            dated='2025 map',references=a['source'])

def export(out,accepted):
    with (out/'Vugg-Australia.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['site_id','map_status','layer',*keys,'record_url','input'])
        for code,layer,a,url,path in rows({}):
            w.writerow([code,'mapped' if code in accepted else 'held · country check',layer,*(a[k] for k in keys),url,path])
