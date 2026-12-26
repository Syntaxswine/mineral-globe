"""Seac Pai Van and North Malé. Reported workings with *area* symbols only."""
from pathlib import Path
import math
import pyogrio
import shapely
from pyproj import Transformer
from shapely.geometry import Point, Polygon, MultiPoint

BASE = Path('gaps-shore')
CREDIT = 'Geomatics Department of Ministry of Infrastructure, Housing and Urban Development'
URLS = {
    'Islands.rar': 'https://readme.onemap.mv/Datashare/Islands.rar',
    'Reefs.rar': 'https://readme.onemap.mv/Datashare/Reefs.rar',
    'old.pdf': 'https://images.bo.dsaj.gov.mo/bo/i/84/15/bo-i-15-84.pdf',
    'gaz.pdf': 'https://images.bo.dsaj.gov.mo/bo/ii/2012/01/despstop-58-2011.pdf',
    'plan.pdf': 'https://www.gcs.gov.mo/files/news/20100803/CA01a.pdf',
    'case.pdf': 'https://www.court.gov.mo/sentence/pt-c720a46cc5c07a04.pdf',
    'mp.html': 'https://epsg.io/8433',
    'circle.html': 'https://mapcarta.com/zt/N2392926761',
    'coral.html': 'https://www.coraltraits.org/locations/175',
    'coralref.html': 'https://www.coraltraits.org/observations/118838',
    'clark95.html': 'https://www.coraltraits.org/resources/214',
    'fish.pdf': 'https://mrc.gov.mv/assets/Uploads/An-analysis-of-fish-community-responses-to-coral-mining-in-the-Maldives.pdf',
    'art.pdf': 'https://mrc.gov.mv/assets/Uploads/An-evaluation-of-artificial-reef-structures-as-tools-for-marine-habitat-rehabilitation-in-the-Maldives.pdf',
    'faoc.html': 'https://www.fao.org/4/x5623e/x5623e0o.htm',
    'license.pdf': 'https://readme.onemap.mv/pdf/Data%20Usage%20License.pdf',
}
# Manual transcription of MP pairs, Despacho 58/2011, printed pp. 45–46.
# C labels include curve centres. Never join these rows as a polygon.
GRID = """C35 22200.8 11136.2
C36 22200.8 11091.6
C40 22011.8 10959.2
C42 22630.6 10777.5
1 22203.2 11152.1
2 22216.8 11137.9
3 22216.8 11091.6
4 22200.8 11075.6
5 22134.4 11075.6
6 22017.6 10953.7
7 22003.9 10958.5
8 22002.9 10968.4
9 22003.1 10975.9
10 22004.2 10985.9
11 22007.0 10999.2
12 22010.9 11010.7
13 22011.7 11012.4
14 22028.4 11052.3
15 22032.3 11060.9
16 22070.7 11144.6
17 22071.6 11146.3
18 22073.5 11148.9
19 22075.6 11151.1
20 22077.8 11152.8
21 22079.9 11154.1
22 22082.1 11155.1
23 22084.2 11155.7
24 22087.1 11156.3
25 22091.4 11156.3
26 22154.2 11154.1"""
LOTS = dict(A1=14514, A2=1844, B1=735, B2=1006, B3=1733, C=12719, D=4840)
# Table 1, p. 368, read the printed signs in both columns. This is the
# status of each reef flat at survey, not of its adjacent slope.
SURVEY = """A + Hulule airport W
B + Malé anchorage NW
C + Villingili W
D - Kurumba NW
E + Malé NW
F + Malé anchorage SE
G + Education I W
H + Education I E
I - N ring W Gulhi
J - S ring W Gulhi
K + S ring NE Giraavaru
L + N ring NE Giraavaru
M - S ring WSW Dhiggiri
N - N ring WSW Dhiggiri
O - Reef rim S Muli
P - Inner rim S Muli
Q - N ring SW Bandidhoo
R - S ring SW Bandidhoo
S - N ring NE Himandhoo
T - S ring NE Himandhoo
U - N ring NE Fesdu
V + S ring E Kuda Bandos
W + S ring W Bandos"""
SECTORS = {
    'A': ('LD0890', 'RF0574', -1, 0, 'Hulhulé airport · western reef flat'),
    'C': ('LD0268', 'RF0560', -1, 0, 'Villingili · western reef flat'),
    'E': ('LD0442', 'RF0766', -1, 1, 'Malé · northwestern reef flat'),
}
HELD = {
    'BF': 'The anchorage lacks a surveyed outline here. Keep separate from E.',
    'GH': 'Education Island remains unidentified. Opposite sides could share a reef.',
    'KL': 'The island is known. The paper does not number the ring reef to its northeast.',
    'VW': 'A direction from an island does not establish which ring reef was visited.',
}
def macao():
    rows = []
    tr = Transformer.from_crs(8433, 4326, always_xy=True)
    to_grid = Transformer.from_crs(4326, 8433, always_xy=True)
    assert 'Macao 1920' in tr.description and tr.accuracy == 1
    for line in GRID.splitlines():
        key, x, y = line.split()
        a, b = tr.transform(float(x), float(y))
        rows.append(dict(label=key, M_m=float(x), P_m=float(y), used=int(key in ('2','5','26')),
                         calculated_lon=round(a,7), calculated_lat=round(b,7),
                         source=URLS['gaz.pdf']+'#page=11'))
    tri = Polygon([(r['M_m'],r['P_m']) for r in rows if r['used']])
    c = tri.centroid
    x,y = [round(v,4) for v in tr.transform(c.x,c.y)]
    assert tri.contains(Point(to_grid.transform(x,y)))
    assert sum(LOTS[k] for k in ('A1','B1','B2','C','D')) == 33814
    return rows, dict(lots=LOTS, M=round(c.x,3), P=round(c.y,3), lon=x, lat=y,
                      triangle=[r['label'] for r in rows if r['used']])

utm = Transformer.from_crs(4326,32643,always_xy=True).transform
geo = Transformer.from_crs(32643,4326,always_xy=True).transform

def shapes(stem, keys):
    """OneMap ZIP files with .rar names. Read only the requested polygon IDs.
    Use the main exterior for multipart islands. Small detached rings and
    interior rings have no role in the directional marker calculation.
    """
    island = stem == 'island'
    archive = (BASE/('Islands.rar' if island else 'Reefs.rar')).resolve().as_posix()
    field = 'islandName' if island else 'name'
    info,_,geoms,cols = pyogrio.raw.read('/vsizip/{'+archive+'}',columns=['FCODE',field])
    epsg = 3857 if island else 32643
    assert info['crs']=='EPSG:'+str(epsg) and len(geoms)==(1560 if island else 2573)
    conv = Transformer.from_crs(epsg,32643,always_xy=True)
    found = {}
    for wkb,values in zip(geoms,zip(*cols)):
        r = dict(zip(info['fields'],values))
        key = r['FCODE']
        if key not in keys:
            continue
        g = shapely.from_wkb(wkb)
        assert key not in found and g.is_valid
        parts = shapely.get_parts(g)
        assert len(parts)==(6 if key=='LD0890' else 1)
        poly = max(parts,key=lambda p:p.area)
        assert not poly.interiors
        found[key] = (r[field] or '',Polygon(list(conv.itransform(poly.exterior.coords))))
    assert set(found)==set(keys)
    return found

def sector(land,reef,dx,dy):
    """Select a display anchor from a 0.001-degree grid, never a station fix."""
    c = land.centroid
    assert reef.contains(c)
    bounds = reef.bounds
    lo = geo(*bounds[:2])
    hi = geo(*bounds[2:])
    accepted = []
    for x in range(math.floor(lo[0]*1000),math.ceil(hi[0]*1000)+1):
        for y in range(math.floor(lo[1]*1000),math.ceil(hi[1]*1000)+1):
            p = Point(utm(x/1000,y/1000))
            if (not land.intersects(p) and reef.contains(p) and
                (p.x-c.x)*dx+(p.y-c.y)*dy >= math.cos(math.pi/8)*math.hypot(dx,dy)*p.distance(c)):
                accepted.append(p)
    centre = MultiPoint(accepted).centroid
    return min(accepted,key=centre.distance),len(accepted)

def maldives():
    shores = shapes('island',{'LD0890','LD0268','LD0442','LD0150'})
    reefs = shapes('Reef',{'RF0560','RF0568','RF0766','RF0837','RF0574'})
    records = []
    for line in SURVEY.splitlines():
        code,sign,where = line.split(' ',2)
        record = dict(station=code, locality=where, mined=sign=='+',
                      decision='Comparison only' if sign=='-' else 'Unplaced',
                      reason=next((v for k,v in HELD.items() if code in k),''),
                      site='', island='', reef='', choices='', lon='', lat='',
                      source=URLS['fish.pdf']+'#page=2')
        if code in SECTORS:
            land,ref,dx,dy,_ = SECTORS[code]
            point,n = sector(shores[land][1],reefs[ref][1],dx,dy)
            x,y = [round(v,3) for v in geo(point.x,point.y)]
            record.update(decision='Area only',reason='Side of fringing reef. Survey position unknown.',
                          site='MVR-'+code,island=land,reef=ref,choices=n,lon=x,lat=y)
        records.append(record)

    # Independent geographic evidence. Do not alias Galu Falhu to any survey letter.
    place = Point(utm(73.498778,4.205432))
    area = reefs['RF0568'][1]
    male = reefs['RF0766'][1]
    x,y = [round(v,3) for v in geo(place.x,place.y)]
    assert area.contains(place) and area.contains(Point(utm(x,y)))
    assert area.centroid.x < male.centroid.x and area.centroid.y > male.centroid.y
    assert area.centroid.x > shores['LD0150'][1].centroid.x
    assert reefs['RF0837'][1].contains(shores['LD0150'][1].centroid)
    check = dict(lon=x,lat=y,ref='RF0568',label=reefs['RF0568'][0],
                 shore_gap=round(area.distance(male),1), point_gap=round(place.distance(male),1),
                 inset=round(area.exterior.distance(place),1),
                 west_gap=round(area.distance(reefs['RF0837'][1]),1))
    def outline(k,n,p):
        # Simplified for the overview only. All tests above use full-resolution geometry.
        return dict(id=k,name=n,xy=[[round(a),round(b)] for a,b,*_ in p.simplify(16).exterior.coords])
    map_data = [outline(k,*v) for k,v in sorted({**reefs,**shores}.items())]
    return records,check,map_data

def register(put,links,table):
    for file,url in URLS.items():
        links[(BASE/file).as_posix()] = url
    grid,mo = macao()
    stations,check,plan = maldives()
    table('Vugg-Littoral-grid.csv',grid)
    table('Vugg-Littoral-stations.csv',stations)
    points = []
    def area(key,lon,lat,region,place,name,commodity,method,paper,page,locator,position,notes,aliases):
        link = URLS[paper]+'#page='+str(page)
        put(key,key[:3],lon,lat,region,place,name,'Past Producer',commodity,'',method,link,commodity,
            aliases=aliases,file=(BASE/paper).as_posix(),locator=locator,position=position,references=notes)
        points.append(dict(site=key,name=name,region=region,material=commodity,lon=lon,lat=lat,
                           position=position,evidence=notes,locator=locator,source=link))
    area('MOQ-22603',mo['lon'],mo['lat'],'Macao','Coloane','Empimac · Seac Pai Van quarry complex',
         'Stone, Crushed stone','Quarry and aggregate works','old.pdf',5,
         'Despacho 93/84 · pp. 723–725, especially p. 724 right column',
         'Area symbol inside A1 on plan 715/1989. The concession includes industrial uses. The adjoining extraction licence has no recovered outline.',
         'Registry 22603 · 58/2011 pp. 37, 45–46. No rock species or extraction rate inferred.',
         'Macau · Pedreira Empimac · 石排灣石礦場 · 路環')
    labels = {v['id']:v['name'] for v in plan}
    for r in stations:
        if r['site']:
            code = r['station']
            name,reef = r['island'],r['reef']
            area(r['site'],r['lon'],r['lat'],'Maldives','North Malé Atoll',SECTORS[code][4],
                 'Coral rock','Reef flat extraction','fish.pdf',2,
                 'Dawson Shepherd et al. (1992) · Table 1 p. 368 · '+code+' (+)',
                 'Approximate sector on modern outlines. Historical sampling and extraction coordinates unknown.',
                 name+' / '+reef+' · '+CREDIT+'. No operating date or tonnage.',
                 labels[name]+' · '+labels[reef]+' · '+r['locality'])
    area('MVR-Galu',check['lon'],check['lat'],'Maldives','North Malé Atoll','Galu Falhu · coral and sand',
         'Coral rock, Sand','Reef flat extraction','art.pdf',5,
         'Clark & Edwards (1999) · p. 9, Materials and methods',
         'Rounded research locality. The registry calls the reef Athamana. Identity provisional. The footprint of mining is unknown.',
         'Location 175 · observation 118838. RF0568 · '+CREDIT+'. The 4 ha figure is the rehabilitation experiment.',
         'Galhu Falhu · Athamana (candidate)')
    table('Vugg-Littoral-sites.csv',points)
    return dict(sites=points,grid=grid,mo=mo,stations=stations,check=check,outlines=plan,urls=URLS,credit=CREDIT)
