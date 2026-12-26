"""A district coal working represented by an approximate heritage-area marker.

No survey geometry or addresses are shipped. The area is a candidate, even though
several independent sources put the working at the same road junction.
"""
import csv
import json
from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE = Path(__file__).resolve().parent / 'gaps-bn'
KEY = 'BNC-Brooketon'


def table(name):
    with (ROOT / ('Vugg-Brunei' + name + '.csv')).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def sources():
    return {r['file']: r for r in table('-sources') + table('-inputs')}


def verify_files():
    for name, row in sources().items():
        raw = (BASE / name).read_bytes()
        assert len(raw) == int(row['bytes']) and sha256(raw).hexdigest() == row['sha256'], name


def placement():
    import xml.etree.ElementTree as ET
    from shapely.geometry import LineString, Polygon, Point
    from pyproj import Transformer

    def fetch(name):
        payload = json.loads((BASE / (name + '.json')).read_bytes())
        assert not payload.get('exceededTransferLimit')
        if name != 'near2':
            assert payload['spatialReference']['latestWkid'] == 5247
        return payload['features']

    def reserve(name, number):
        f, = fetch(name)
        a = f['attributes']
        assert a['GR_NUM'] == number
        ring, = f['geometry']['rings']
        p = Polygon(ring)
        assert p.is_valid and p.area > 0 and ring[0] == ring[-1]
        assert abs(p.area - a['SHAPE.AREA']) < .001
        return a, p

    museum = 'JABATAN MUZIUM-MUZIUM'
    window = [f['attributes'] for f in fetch('near2')]
    assert len(window) == len({r['OBJECTID'] for r in window}) == 176
    assert {r['GR_NUM'] for r in window if r['DEPARTMENTS_NAME'] == museum} == {6057, 2066}
    candidate, a = reserve('parcel', 6057)
    plan, b = reserve('plan', 6057)
    other, c = reserve('other', 2066)
    assert candidate in window and other in window and not plan['PLAN_NUM'].strip()
    assert candidate['OBJECTID'] == plan['OBJECTID'] == 1983 and a.equals_exact(b, .0001)
    assert candidate['DEPARTMENTS_NAME'] == other['DEPARTMENTS_NAME'] == museum
    stipulated = 62.205 * 4046.8564224
    assert [r['GR_NUM'] for r in window if abs(r['SHAPE.AREA']-stipulated) < .04*stipulated] == [6057]
    # Measure to road linework, not to a centre, roadside or a putative adit.
    roads = fetch('nroads')
    def lines(name):
        return [LineString(path) for f in roads if f['attributes']['ROAD_NAME'] == name
                for path in f['geometry']['paths']]
    circle, = lines('PUSING KELILING MUARA')
    assert circle.is_ring
    for road in ('JALAN MUARA', 'LEBUH RAYA MUARA TUTONG'):
        assert any(circle.intersects(v) for v in lines(road))
    assert a.centroid.within(a) and a.centroid.x > circle.centroid.x and a.centroid.y > circle.centroid.y
    # Cross-check landmark in OpenStreetMap. No OSM feature is a mine observation.
    osm = ET.parse(BASE / 'muara.osm')
    pts = {v.get('id'): (float(v.get('lon')),float(v.get('lat'))) for v in osm.findall('node')}
    way = osm.find('way[@id="157482417"]')
    assert way.get('version') == '13' and way.find('tag[@k="junction"]').get('v') == 'roundabout'
    wgs = Transformer.from_crs(5247, 4326, always_xy=True).transform
    metric = Transformer.from_crs(4326, 5247, always_xy=True).transform
    check = Polygon([metric(*pts[n.get('ref')]) for n in way.findall('nd')])
    delta = check.centroid.distance(Polygon(circle).centroid)
    assert check.is_valid and delta < 3
    x, y = (round(z, 3) for z in wgs(a.centroid.x, a.centroid.y))
    ref = Point(*metric(x, y))
    assert ref.within(a)
    result = dict(site=KEY, candidate_GR=6057, other_GR=2066, window_features=len(window),
                  agency_matches=2, gazette_acres=62.205, gazette_m2=round(stipulated, 3),
                  candidate_m2=round(a.area, 3), other_m2=round(c.area, 3),
                  relative_pct=round(100*(a.area/stipulated-1), 4),
                  gap_m=round(a.distance(circle), 2), other_gap_m=round(c.distance(circle), 2),
                  junction_check_m=round(delta, 2),
                  farthest_vertex_m=round(max(ref.distance(Point(*v)) for v in a.exterior.coords), 1),
                  marker_lon=x, marker_lat=y, basis='Approximate area only · GR identity provisional')
    return result


def register(put, links):
    rows = sources()
    for f, r in rows.items():
        links['gaps-bn/' + f] = r['url']
    ref, = table('-area')
    x, y = float(ref['marker_lon']), float(ref['marker_lat'])
    assert (x, y) == (115.057, 5.036)
    put(KEY,'BNC',x,y,'Brunei Darussalam','Brunei-Muara','Brooketon Colliery','Past Producer',
        'Coal','','Historical coal workings',rows['str.pdf']['url']+'#page=1','Coal',
        aliases='Muara coal mine · Serai Pimping',file='gaps-bn/str.pdf',
        locator='Discover Muara · map and introduction, PDF 1',
        position='Approximate area north of Muara roundabout. Candidate GR 6057 centre, rounded to 0.001°. No portal identified.',
        references='G11_RSO 133 and G1_GDBD 5 · GR 6057 provisional. S 60 p. 2106. JOGMEC pp. 144–146.')
