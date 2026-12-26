"""Pointe de Matapu quarry, Futuna. Locating a *plan*, not a surveyed excavation."""
from pathlib import Path
from hashlib import sha256
from pyproj import Transformer, Geod
from shapely.geometry import Point, Polygon, shape
from zipfile import ZipFile
import numpy as np
import pypdfium2 as pdf
import json

BASE=Path('lagoon39')
INPUTS={
    "542.pdf": "https://www.wallis-et-futuna.gouv.fr/content/download/8444/55323/file/JOWF%20N%C2%B0%20542%20du%2031%20ao%C3%BBt%202020.pdf",
    "601.pdf": "https://www.wallis-et-futuna.gouv.fr/content/download/11497/73895/file/JOWF%20N%C2%B0%20601%20du%2028%20f%C3%A9vrier%202022.pdf",
    "637.pdf": "https://www.wallis-et-futuna.gouv.fr/content/download/12406/79311/file/JOWF%20N%C2%B0%20637%20du%2031%20octobre%202022.pdf",
    "684.pdf": "https://www.wallis-et-futuna.gouv.fr/contenu/telechargement/13792/113537/file/JOWF%20N%C2%B0%20684%20du%2030%20avril%202024.pdf",
    "rae.pdf": "https://www.wallis-et-futuna.gouv.fr/content/download/10688/69479/file/RAE%202020%20-%20VDEF%2027%2008%202021.pdf",
    "577.pdf": "https://www.wallis-et-futuna.gouv.fr/content/download/10596/68857/file/JOWF%20N%C2%B0%20577%20du%2015%20Juin%202021.pdf",
    "mapa.jpg": "https://data.geopf.fr/wms-r/wms?SERVICE=WMS&VERSION=1.3.0&REQUEST=GetMap&CRS=EPSG:4326&LAYERS=ORTHOIMAGERY.ORTHOPHOTOS&STYLES=&BBOX=-14.2500,-178.1610,-14.2430,-178.1530&WIDTH=1200&HEIGHT=1080&FORMAT=image/jpeg",
    "simpson.json": "https://pubs.usgs.gov/pubs-services/publication/70145309",
    "mauk.pdf": "https://segconferences.org/seg2016/Conference-Proceedings/files/pdf/Poster-Presentations/Abstracts/P037-Mauk.pdf",
    "lic.html": "https://www.gns.cri.nz/our-science/land-and-marine-geoscience/geology-of-new-zealand/geological-maps/using-our-geological-maps/"
}
INPUTS['wf.json']='https://media.githubusercontent.com/media/wmgeolab/geoBoundaries/main/releaseData/gbOpen/WLF/ADM0/geoBoundaries-WLF-ADM0.geojson'
INPUTS['WF.zip']='https://download.geonames.org/export/dump/WF.zip'
def path(k):
    if k=='wf.json':return Path('cores27/wf.json')
    if k=='WF.zip':return BASE/'WF.zip'
    return BASE/k
def digest(k):
    return sha256(path(k).read_bytes()).hexdigest()

# x, y from image object 1 (top half of lower plan), then IGN pixel centres.
# Object 2 continues immediately below row 390. Headlands and structures,
# not changing waterlines. Two small roof centres and the east retaining wall.
TIES=[
 ('west ledge tip',313,203,168,692),
 ('roof at west promontory',426,185,254,675),
 ('smaller roof',493,247,308,726),
 ('north side of west rock',513,13,325,534),
 ('northeast corner of west rock',565,21,366,541),
 ('notch east of western rock',544,111,352,612),
 ('rock at east end of bay',1015,158,715,649),
 ('outer right ledge tip',1272,274,937,746),
 ('wall bend',1148,263,837,742),
 ('wall end',1170,342,850,799),
 ('western roof below join',146,569,33,978),
 ('detached southeast rock tip',1317,423,981,858),
]
# Zone outlines read from nominal line centres. Coordinates are not surveyed.
LOWER=[
 [(908,273),(950,270),(1046,281),(1099,316),(1137,358),(1028,330),(961,311),(953,288)],
 [(757,298),(848,284),(844,344),(779,356)]
]
UPPER=[
 [(698,282),(763,278),(972,296),(1074,371),(1157,481),(1041,457),(797,370),(783,318)],
 [(310,335),(549,290),(539,450),(379,483)]
]
project=Transformer.from_crs(4326,32701,always_xy=True)
inverse=Transformer.from_crs(32701,4326,always_xy=True)

def transform(ties):
    p=np.array([[x,y,1] for label,x,y,i,j in ties])
    w=np.array([project.transform(-178.161+(i+.5)*.008/1200,-14.243-(j+.5)*.007/1080) for label,x,y,i,j in ties])
    a=np.linalg.lstsq(p,w,rcond=None)[0]
    return a,np.linalg.norm(p@a-w,axis=1)

def locate(table):
    d=pdf.PdfDocument(str(path('601.pdf')))
    page=d[14]
    assert [v.get_px_size() for v in page.get_objects(filter=[3])]==[(1494,674),(1494,391),(1494,391)]
    page.close();d.close()
    fit,err=transform(TIES)
    assert err.max()<12
    tests=[transform(TIES[:i]+TIES[i+1:])[0] for i in range(len(TIES))]
    ties=[]
    for i,(feature,x,y,a,b) in enumerate(TIES):
        ties.append(dict(feature=feature,plan_x=x,plan_y=y,IGN_x=a,IGN_y=b,
            residual_m=round(float(err[i]),2),omit_one_residual_m=round(float(np.linalg.norm(
                [x,y,1]@tests[i]-project.transform(-178.161+(a+.5)*.008/1200,-14.243-(b+.5)*.007/1080))),2)))
    table('Vugg-Matapu-controls.csv',ties)
    stats=dict(rms=round(float(np.mean(err**2)**.5),2),maximum=max(t['residual_m'] for t in ties),
               max_omit=max(t['omit_one_residual_m'] for t in ties))
    land=shape(json.loads(path('wf.json').read_bytes())['features'][0]['geometry'])
    zones=[]
    for n,(outline,up) in enumerate(zip(LOWER,UPPER),1):
        def area(a):
            return Polygon([[x,y,1]@a for x,y in outline])
        poly=area(fit)
        assert poly.is_valid and poly.contains(poly.centroid)
        lon,lat=inverse.transform(*poly.centroid.coords[0])
        x,y=round(lon,6),round(lat,6)
        assert land.contains(Point(x,y)) and poly.contains(Point(*project.transform(x,y)))
        zones.append(dict(zone='Matapu '+str(n),longitude=x,latitude=y,
            lower_pixels=json.dumps(outline),upper_pixels=json.dumps(up),
            lower_m2=round(poly.area),upper_m2=round(Polygon(up).area*(150/(978-396))**2),
            max_shift_m=round(max(poly.centroid.distance(area(a).centroid) for a in tests),2),
            role='approximate area reference' if n==1 else 'same quarry, separate zone',
            plan=INPUTS['601.pdf']+'#page=15',control=INPUTS['mapa.jpg']))
    table('Vugg-Matapu-zones.csv',zones)
    g=Geod(ellps='WGS84')
    with ZipFile(path('WF.zip')) as z:
        matches=[r.split('\t') for r in z.read('WF.txt').decode().splitlines() if r.split('\t')[1]=='Pointe Matapu']
    names=[]
    for row in matches:
        distance=g.inv(float(row[5]),float(row[4]),zones[0]['longitude'],zones[0]['latitude'])[2]
        names.append(dict(id=row[0],name=row[1],lon=row[5],lat=row[4],admin=row[10],metres=round(distance),
                          url='https://www.geonames.org/'+row[0]+'/'))
    names.sort(key=lambda t:t['metres'])
    assert [r['id'] for r in names]==['4034785','11880067']
    table('Vugg-Matapu-headlands.csv',names)
    return dict(stats=stats,zones=zones,names=names,ties=ties)

ADVERSE='https://www.autoritedelaconcurrence.fr/sites/default/files/integral_texts/2026-04/26d02_version_publique.pdf'
EVENTS=[
 ('2020-08-28','542',56,'2020-853 · p. 20923 · arts 1–4','6 000 m³','ETMF, Tavai, Pointe de Matapu. Basalt for Leava wharf. Site 5 ha, extraction area 1 ha, two years. The 6,000 m³ ceiling is not an output figure.'),
 ('2020-08-28','542',58,'2020-853 · p. 20925 · annex','Plan de situation','A coastal overview and contour plan show the site. North points right on the overview.'),
 ('2020 Q4','rae',12,'EU–territory annual report · p. 12','carrière ouverte à Sigave','ETMF flagged a possible concrete quality problem at the open Matapu quarry. Test report pending in this account.'),
 ('2021-05-19','577',25,'2021-570 · p. 21817 · inspection cited on 10 June','visite de l’exploitation le 19 mai 2021','The environment office inspected the operation. The order names ETMF as operator and cites non-compliance with 2020-853.'),
 ('2021-06-10','577',26,'2021-570 · p. 21818 · art. 1 continued','en dehors des zones','The order requires work outside the study limits to stop and gives three months to submit a revised application. No as-dug outline.'),
 ('2022-02-23','601',14,'2022-108 · p. 22690 · art. 1','nouvelle zone','Makapu in the title, Matapu in the recitals. This order changes the extraction zone within the original impact study perimeter.'),
 ('2022-02-23','601',15,'2022-108 · p. 22691 · two panels','22691','Matapu 1 and 2 are drawn on the same bend of RT1. The marked areas differ between plans. No proof of separate production.'),
 ('2022-10-26','637',14,'2022-880 · p. 23633 · art. 1','dix huit mois','Another 18 months from notification, including restoration. The title again says Makapu.'),
 ('2024-04-22','684',11,'2024-191 · p. 25209 · art. 1','douze mois','Another 12 months from notification, including restoration. No verified closure date or current status.'),
 ('2026-03-10','competition',35,'Autorité de la concurrence 26-D-02 · p. 35','quai de Leava','Independent review identifies the ETMF operation on Futuna for the Leava job. It does not identify a numbered zone.'),
]

def register(put,links,table):
    for key,url in INPUTS.items(): links[path(key).as_posix()]=url
    result=locate(table)
    events=[]
    for date,name,i,ref,term,summary in EVENTS:
        if name=='competition':
            file=Path('cores27/wallis26.pdf')
            url=ADVERSE
        else:
            file=path(name+'.pdf')
            url=INPUTS[name+'.pdf']
        d=pdf.PdfDocument(str(file))
        p=d[i-1]
        text=' '.join(p.get_textpage().get_text_bounded().split())
        assert term in text,(name,term)
        p.close();d.close()
        events.append(dict(date=date,locator=ref,evidence=summary,pdf_page=i,url=url+'#page='+str(i),
            file=file.as_posix(),sha256=sha256(file.read_bytes()).hexdigest(),page_text_sha256=sha256(text.encode()).hexdigest()))
    result['events']=events
    table('Vugg-Matapu-events.csv',events)
    z=result['zones'][0]
    put('WFM-853','WFM',z['longitude'],z['latitude'],'Wallis and Futuna','Tavai, Sigave, Futuna',
        'Pointe de Matapu (Makapu)','Historical working','Basalt','','Quarry',events[3]['url'],'basalte',
        file=events[3]['file'],locator=events[3]['locator'],project='ETMF · Eiffage · Leava wharf',
        position='Approximate centre of the eastern zone on the 2022 plan. The actual cut remains unlocated.')
    return result
