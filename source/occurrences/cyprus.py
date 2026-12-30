"""Cyprus Department of Lands and Surveys. Topographic symbols, CC BY 4.0.
Retain source classes and blanks. Community names are point-in-polygon results.
"""
import json,math
from collections import Counter
from pathlib import Path
import shapely as sh
D=Path('troodos84')
TOP='https://data.gov.cy/el/dataset/theseis-metalleionlatomeion-topografikos-hartis'
EN='https://eservices.dls.moi.gov.cy/arcgis/rest/services/National/Topography_EN/MapServer'
GR=EN.replace('_EN','_GR')
FILES={
    "topo.json": "https://eservices.dls.moi.gov.cy/arcgis/rest/services/National/Topography_EN/MapServer/5?f=json",
    "t5.json": "https://eservices.dls.moi.gov.cy/arcgis/rest/services/National/Topography_EN/MapServer/5/query?where=1%3D1&outFields=*&returnGeometry=true&outSR=4326&f=json",
    "top.html": "https://data.gov.cy/el/dataset/theseis-metalleionlatomeion-topografikos-hartis",
    "toprest.html": "https://data.gov.cy/el/resource/theseis-metalleionlatomeion-esrirest",
    "coords.json": "https://eservices.dls.moi.gov.cy/arcgis/rest/services/National/Topography_EN/MapServer/5/query?where=1%3D1&outFields=*&returnGeometry=true&f=json",
    "top_ids.json": "https://eservices.dls.moi.gov.cy/arcgis/rest/services/National/Topography_EN/MapServer/5/query?where=1%3D1&returnIdsOnly=true&f=json",
    "gr5.json": "https://eservices.dls.moi.gov.cy/arcgis/rest/services/National/Topography_GR/MapServer/5?f=json",
    "gr6.json": "https://eservices.dls.moi.gov.cy/arcgis/rest/services/National/Topography_GR/MapServer/6?f=json",
    "topjson.html": "https://data.gov.cy/el/resource/theseis-metalleionlatomeion-json",
    "grpoints.json": "https://eservices.dls.moi.gov.cy/arcgis/rest/services/National/Topography_GR/MapServer/6/query?where=1%3D1&outFields=*&returnGeometry=true&outSR=4326&f=json",
    "elcoords.json": "https://eservices.dls.moi.gov.cy/arcgis/rest/services/National/Topography_GR/MapServer/6/query?where=1%3D1&outFields=*&returnGeometry=true&outSR=3857&f=json",
    "communes.geojson": "https://eservices.dls.moi.gov.cy/arcgis/rest/services/National/Topography_EN/MapServer/0/query?where=1%3D1&outFields=OBJECTID%2CVIL_CCD%2CVIL_NM_E%2CVIL_NM_G%2CDIST_CODE&returnGeometry=true&outSR=4326&f=geojson"
}
def get(f):return json.loads((D/f).read_bytes())
def features(k):return get(k+'.json')['features']
def point(t):
    g=t['geometry']
    return g['x'],g['y']
def communities():
    villages=get('communes.geojson')['features']
    assert len(villages)==len({p['properties']['VIL_CCD'] for p in villages})==613
    tree=sh.STRtree([sh.make_valid(sh.geometry.shape(t['geometry']))for t in villages])
    def locate(x,y):
        return [villages[i]['properties'] for i in tree.query(sh.Point(x,y),predicate='within')]
    return locate

def sites(locate):
    points=features('t5')
    assert points==features('grpoints')
    native=features('coords')
    assert native==features('elcoords')
    assert get('coords.json')['spatialReference']['latestWkid']==3857
    assert get('t5.json')['spatialReference']['wkid']==4326
    assert len(points)==len(set(point(t)for t in points))==97
    assert sorted(get('top_ids.json')['objectIds'])==list(range(1,98))
    assert Counter(t['attributes']['CLASS'] for t in points)=={1:22,2:75}
    assert len({t['attributes']['GLOBALID'] for t in points})==97
    assert get('gr5.json')['name']=='Κορυφές βουνών'
    for f,labels in [('gr6',['Μεταλλεία','Λατομεία']),('topo',['Mines','Quarries'])]:
        r=get(f+'.json')['drawingInfo']['renderer']['uniqueValueInfos']
        assert [(v['value'],v['label'])for v in r]==list(zip(['1','2'],labels))
    for i,(t,r) in enumerate(zip(points,native,strict=True),1):
        a=t['attributes']
        assert a==r['attributes'] and a['OBJECTID']==i
        lon,lat=point(t)
        x,y=point(r)
        assert abs(math.degrees(x/6378137)-lon)<1e-9
        assert abs(math.degrees(math.atan(math.sinh(y/6378137)))-lat)<1e-9
        [v]=locate(lon,lat)
        kind='Mine' if a['CLASS']==1 else 'Quarry'
        yield dict(id=i,uid=a['GLOBALID'],kind=kind,imagery=a['IMAGERY_SOURCE'],
                   x=x,y=y,lon=lon,lat=lat,municipality=v['VIL_CCD'],area=v['VIL_NM_E'],greek=v['VIL_NM_G'],
                   url=EN+f'/5/{i}',parallel=GR+f'/6/{i}')
def title(t):return f"{t['kind']} {t['id']} · {t['area'].title()}"
def register(put,links):
    for f,u in FILES.items():links[(D/f).as_posix()]=u
    for t in sites(communities()):
        i=t['id']
        put(f'CYD-{i}','CYD',t['lon'],t['lat'],'Cyprus',t['area'],title(t),'Mapped feature · activity unknown',
            '','',t['kind'],t['url'],'',file=(D/'t5.json').as_posix(),
            locator=f"DLS · English layer 5 / Greek layer 6 · object {i} · {t['uid']}",
            position='Topographic symbol. Number is the map ID. Community derived from DLS boundaries. No commodity or operating date in this layer.')
