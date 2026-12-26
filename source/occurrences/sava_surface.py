"""GeoZS outlines and Tang & Werner land-use polygons. Run directly with --check."""
import csv,io,hashlib,sys
from math import hypot
import pdfplumber
import numpy as np
import pyogrio
from pyproj import Transformer
import shapely
from shapely.geometry import Polygon,Point
import sava as S

# Velenje_22.pdf sheet 1, lower-left D96/TM columns. Sheet 2 repeats the table.
MARKERS="""4a 504369.29 139530.15
5a 505989.14 139486.67
5b 506637.25 139485.56
5c 507114.12 139106.94
6 507118.11 138594.85
8 507933.98 138058.10
14a 509072.48 137676.37
15a 509066.66 137055.57
16a 508863.84 136554.65
17a 508065.80 136882.01
17b 507999.49 136698.96
19b 507572.02 136829.17
20b 507294.28 136673.67
21a 507132.97 136465.77
28 506652.55 136520.76
31 506032.46 136627.51
32 505618.55 136670.63
33 505617.76 136718.22
34 504715.53 136946.43
34a 503859.99 137379.50
34b 503973.83 137728.10
34c 503806.63 137830.66
34d 503860.94 138485.79"""
plan='p22plan.pdf'
def fit(g):
    with pdfplumber.open(S.D/plan)as doc:
        p=doc.pages[1]
        symbols=[((a['x0']+a['x1'])/2,(a['top']+a['bottom'])/2)for a in p.curves if a['non_stroking_color']==(1.,1.,0.)]
        labels={x['text']:(x['x0'],(x['top']+x['bottom'])/2)for x in p.extract_words()}
    rows=[v.split()for v in MARKERS.splitlines()]
    xy=np.array([(float(e),float(n))for name,e,n in rows])
    uv=np.array([min(symbols,key=lambda q:hypot(q[0]-labels[k][0],q[1]-labels[k][1]))for k,*_ in rows])
    assert len(set(map(tuple,uv)))==len(symbols)==23 and Polygon(xy).symmetric_difference(g).area<1.2
    design=np.c_[uv,np.ones(len(uv))]
    tr=np.linalg.lstsq(design,xy,rcond=None)[0]
    error=np.linalg.norm(design@tr-xy,axis=1)
    assert error.max()<1.5
    return tr,error

def surfaces():
    for r in S.tab('Vugg-footprint-sources.csv'):
        if r['file'].startswith('tmp/footprints.'):
            assert hashlib.sha256(S.Path(r['file']).read_bytes()).hexdigest()==r['sha256']
    meta,_,wkb,(ids,*_)=pyogrio.raw.read('tmp/footprints.shp',fids=[46679,46682,46683,46684])
    assert list(ids)==[46680,46683,46684,46685]
    togrid=Transformer.from_crs(6933,3794,always_xy=True)
    p=S.point_register()
    a,pp=S.polygons(p)
    rows=[]
    for num,body in zip(ids,wkb,strict=True):
        poly=shapely.transform(shapely.from_wkb(body),togrid.transform,interleaved=False)
        assert poly.is_valid
        if num==46684:v=poly
        for item in a:
            g=pp[item['id']]
            if not g.intersects(poly):continue
            s=p[item['site']]
            coverage=100*g.intersection(poly).area/poly.area
            distance=poly.distance(Point(s['e'],s['n']))
            rows.append(f"| TW-{num} | {item['id']} | {s['site']} · {s['name']} | {coverage:.3f}% | {distance:.2f} |")
    assert len(rows)==7
    g=pp['p4-433494']
    tr,error=fit(g)
    report=[]
    marks=[]
    # Manual visual checks on sheet 2. PDF points from top left, not parcel coordinates.
    for label,x,y in [('A · industrial structures',190.3,391.8),('B · basins',342.5,386.6),
            ('C · pale strip between lakes',397.8,323.1),('D · west lake',258.2,306.7),('E · east lake',509,328.4)]:
        q=Point(np.array([x,y,1])@tr)
        marks.append((label[0],q.x,q.y))
        offset=v.boundary.distance(q)
        assert offset>70
        report.append(f"| {label} | {x}, {y} | {q.x:.0f}, {q.y:.0f} | {'in' if v.contains(q)else 'out'} | {'in' if g.contains(q)else 'out'} | {offset:.0f} |")
    note=f"""## Velenje · an empty satellite outline?

![Overlay of the mining area and satellite outline with five photo checks](Vugg-Velenje.svg)

[GeoZS plan 22]({S.url(plan)}#page=2) · 2025 GURS orthophoto with 2026 cadastral municipalities. The point for the underground lignite right misses TW-46684. The full area intersects over half of it. A marker-only test misses that relationship. Compare every Slovenian satellite polygon with all 469 register polygons. Entries are positive intersections. Absence here can also mean a site has no available polygon.

| Satellite | Register shape | Right | Share of satellite area | Reference to polygon, m |
|---|---|---|---:|---:|
{chr(10).join(rows)}

Use the [Tang and Werner source inventory](Vugg-footprint-sources.csv), original equal-area EPSG:6933 vertices transformed to EPSG:3794, unsimplified outlines and area in that same projected plane. Zero distance denotes a point in or on the footprint. Rights from different years can overlap. Never sum these percentages.

**What lies under the outline?** The 23 markers on sheet 1 reproduce the D96/TM perimeter within 1.2 m² of symmetric difference. Fit a six-parameter affine transformation from the yellow marker centres on sheet 2 to the printed coordinates. The largest residual at the fitted controls is {error.max():.2f} m. This measures registration of the drawing, not field accuracy. The checks below are hand-selected points on the 2025 photograph. Compare with PDF points measured right and down from the top left. These five points do not define the land cover of an entire polygon.

| Photo check | PDF x, y | Grid E, N rounded | TW | Right | Nearest TW edge, m |
|---|---|---|---|---|---:|
{chr(10).join(report)}

The [regional transition study](https://crti.si/wp-content/uploads/2023/04/prehod_iz_premogovnistva.pdf#page=163), §8.3, Fig. 47 and §8.3.1, describes ash and stabilized material placed between the subsidence lakes to maintain an embankment. It supports that process in the district. The exact fill limits and dates inside this satellite outline remain unverified. The regional study was read online without a saved file. The plan shows mixed surface uses and does not justify an additional open pit or changing either Velenje record.

[Replay the overlay](source/occurrences/sava_surface.py) from the occurrences directory with `python sava_surface.py --check`. Keep the plan as `sava42/p22plan.pdf` and its URL sidecar. Plan SHA-256 `{S.sha(plan)}`. The simplified graphic is for orientation. It contains no aerial imagery.
"""
    return note,figure(v,g,p['SIR-22'],marks)


def figure(v,g,r,marks):
    def xy(x,y):return 40+(x-503400)*.15,84+(139800-y)*.15
    def path(geom,fill,line):
        commands=[]
        for poly in shapely.get_parts(geom.simplify(3)):
            for ring in [poly.exterior,*poly.interiors]:
                commands.append('M'+' '.join('%.2f,%.2f'%xy(x,y) for x,y in ring.coords)+'Z')
        return '<path fill-rule="evenodd" d="'+' '.join(commands)+'" fill="'+fill+'" stroke="'+line+'" stroke-width="2"/>'
    a=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 980 718" width="980" height="718" role="img">',
       '<title>Velenje · a right and a satellite outline</title>',
       '<rect width="980" height="718" fill="#132634"/><g font-family="Arial,sans-serif" fill="#e1efeb">',
       '<text x="35" y="41" font-size="26">Velenje · underground lignite</text>',
       '<text x="35" y="69" font-size="16">GeoZS 22   /   TW-46684   /   D96/TM</text>',
       '<text x="925" y="45" font-size="20">N ↑</text>']
    for i in range(6):
        x,_=xy(504000+i*1000,0)
        a.append(f'<path d="M{x} 85v547" stroke="#233b49"/>')
    for i in range(3):
        _,y=xy(0,137000+i*1000)
        a.append(f'<path d="M35 {y}h915" stroke="#233b49"/>')
    a.extend([path(g,'#1e4b55','#6ed3cd'),path(v,'#814735','#f2aa73'),path(g.intersection(v),'#a66c37','#f8d298')])
    x,y=xy(r['e'],r['n'])
    a.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="6" fill="#fff"/><text x="{x+12:.2f}" y="{y+5:.2f}" font-size="16">SIR-22</text>')
    for label,e,n in marks:
        x,y=xy(e,n)
        a.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="12" fill="#102536" stroke="#fff"/><text x="{x:.2f}" y="{y+5:.2f}" font-size="14" text-anchor="middle">{label}</text>')
    for i,(s,c)in enumerate([('Mining area','#6ed3cd'),('Satellite outline','#f2aa73'),('Intersection','#f8d298')]):
        x=35+183*i
        a.append(f'<rect x="{x}" y="661" width="15" height="15" fill="{c}"/><text x="{x+23}" y="675" font-size="17">{s}</text>')
    a.extend(['<path d="M780 640v8h150v-8" stroke="white" stroke-width="2" fill="none"/>',
              '<text x="855" y="674" text-anchor="middle" font-size="16">1 km</text>',
              '<text x="35" y="702" font-size="13">GeoZS / GURS · Tang &amp; Werner · Simplified outlines · Lettered circles are photo checks</text></g></svg>'])
    return '\n'.join(a)+'\n'

if __name__=='__main__':
    note,image=surfaces()
    file=S.ROOT/'Vugg-Sava.md'
    art=S.ROOT/'Vugg-Velenje.svg'
    if sys.argv[1:]==['--check']:
        assert file.read_text('utf8').endswith(note)
        assert art.read_text('utf8')==image
        print('Velenje · 23 plan markers, 5 visual checks, 7 intersections')
    elif sys.argv[1:]==['--write']:
        head=file.read_text('utf8').split('## Velenje · an empty')[0].rstrip()
        file.write_bytes((head+'\n\n'+note).encode())
        art.write_bytes(image.encode())
    else:raise SystemExit('Specify --check or --write')
