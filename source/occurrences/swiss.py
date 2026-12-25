"""Swiss extraction registers. A feature is evidence, not a unique operation or a production claim."""
import hashlib
import json
from pathlib import Path
from collections import Counter, defaultdict
from xml.etree import ElementTree as ET
from zipfile import ZipFile
from inventory_inputs import INPUTS

CREDIT='Bundesamt für Landestopografie swisstopo · Georesources Switzerland Group'
THEMES=['Crushed rock','Gypsum','Industrial minerals','Sand and gravel','Energy','Dimension stone',
        'Salt','Metals','Cement raw materials','Brick raw materials','Hard rock aggregates']
HARD='HSt-LYR-PT_HSt-mining.geojson'
STUDY='https://doi.org/10.3390/min8090409'
PAPER='https://doi.org/10.3406/bulmi.1976.7027'
ENERGY={'Braunkohle':'Lignite','Kohle':'Coal','Anthrazit':'Anthracite','Schieferkohle':'Schieferkohle (coal)',
        'Torf':'Peat','Steinkohle':'Hard coal','Asphalt':'Asphalt','Ölsand':'Oil sand','Ölschiefer':'Oil shale'}
METHOD={'Tagebau':'open pit','Stollen':'drifts','Grube':'pit','Schacht':'shaft','Untertagebau':'underground mining',
        'Solebergbau':'brine mining','Steinbruch':'quarry','Schürfung':'prospection','Bohrlochbergbau':'borehole mining'}

def load(name):
    return json.loads(Path(name).read_bytes())

def sources():
    for i in [2,5,7]:
        assert 'Opendata BY: Open use. Must provide the source.' in Path(f'ch-lic{i}.xml').read_text('utf8')
    with ZipFile('ch-dim.zip') as z:
        assert INPUTS['ch-5_2056.json'].replace('https:', 'http:') in z.read('readme.txt').decode('latin1')
    for k in range(11):
        name='ch-hard.zip' if k==10 else next(f for f in INPUTS if f.startswith(f'ch-{k}_') and 'perimeter' not in f)
        date='legacy · undated'
        if k!=5:
            doc=load('ch-hard.json' if k==10 else f'ch-{k}.json')
            item,=doc['features']
            date=item['properties']['datetime'][:10]
            for f in [name]+([f'ch-{k}_abbauperimeter_2056.geojson'] if k in (8,9) else []):
                asset,=[v for v in item['assets'].values() if v['href']==INPUTS[f]]
                assert '1220'+hashlib.sha256(Path(f).read_bytes()).hexdigest()==asset['checksum:multihash']
        if k==10:
            with ZipFile(name) as z:doc=json.loads(z.read(HARD))
        else:doc=load(name)
        assert doc['crs']['properties']['name'].endswith('::2056')
        for i,r in enumerate(doc['features'],1):
            assert r['geometry']['type']=='Point'
            yield k,i,name,date,r['properties'],r['geometry']['coordinates']

def clean(x):
    return str(x) if x not in (None,'-') else ''

def screen(k,p,method,status):
    if k==7 and p['ObID']==515:
        assert p['ObName']=='Lengenbach' and not status and not method
        return 'specimen quarry'
    if k==6 and p['PcKind']:return 'salt works'
    if status=='planning phase':return 'planned'
    if method in ('Schürfung','prospection'):return 'prospection only'
    if k==4 and p['ErKind']=='Erdgas':return 'gas'
    if not method and not status:return 'no working evidence'
    return 'working'

def commodity(k,p,decision):
    if decision=='specimen quarry':return 'Mineral specimens'
    if k==4:return ENERGY[p['ErKind']]
    if k==2:return p['RsKind_EN']
    if k==7:return p['GrKind_EN']
    rock=clean(p.get('LtKinds_EN') or p.get('LtKinds'))
    return THEMES[k]+(' · '+rock if rock and rock!=THEMES[k] else '')

def points():
    import shapely as sh
    import pyogrio
    from pyproj import Transformer
    tr=Transformer.from_crs(2056,4326,always_xy=True)
    archive='ch-borders.zip'
    item,=[r for r in load('ch-borders.json')['features'] if r['id']=='swissboundaries3d_2026-01']
    asset,=[a for a in item['assets'].values() if a['href']==INPUTS[archive]]
    assert '1220'+hashlib.sha256(Path(archive).read_bytes()).hexdigest()==asset['checksum:multihash'].lower()
    meta,_,geom,cols=pyogrio.raw.read('/vsizip/'+Path(archive).resolve().as_posix(),layer='tlm_hoheitsgebiet',
        columns=['bfs_nummer','kantonsnummer','name','icc'])
    assert meta['crs']=='EPSG:2056' and list(meta['fields'])==['bfs_nummer','kantonsnummer','name','icc']
    areas=sh.from_wkb(geom)
    tree=sh.STRtree(areas)
    def municipality(e,n):
        ids=tree.query(sh.Point(e,n),predicate='within')
        if len(ids)==1 and cols[3][ids[0]]=='CH':
            return cols[2][ids[0]],int(cols[0][ids[0]]),int(cols[1][ids[0]])
        return '','',''
    for k,i,name,date,p,(e,n) in sources():
        x,y=tr.transform(e,n)
        place,bfs,canton=municipality(e,n)
        method=clean(p.get('EmKinds_EN',p.get('EmKinds')))
        status=clean(p.get('StKind_EN',p.get('StKind')))
        d=screen(k,p,method,status)
        if d in ('working','specimen quarry') and not place:d='boundary review'
        uid=f'CHQ-{k+1}{i:04}' if d in ('working','specimen quarry') else ''
        yield dict(site=uid,decision=d,theme=THEMES[k],file=name,member=HARD if k==10 else '',feature=i,
            item_date=date,name=p['ObName'],alt=clean(p.get('ObNameAlt')),ob=clean(p.get('ObID',p.get('ObID_RIS'))),
            ed=clean(p.get('EdID')),status=status,method=method,group=clean(p.get('GrKind_EN') or p.get('RsKind_EN')
            or p.get('ErKind') or p.get('LtKinds_EN') or p.get('LtKinds')),minerals=clean(p.get('RsMiKinds')),
            label=commodity(k,p,d) if uid else '',east=e,north=n,lon=round(x,7),lat=round(y,7),municipality=place,bfs=bfs,canton=canton,
            related='',coincident='',perimeter='',object_url=clean(p['purl']),source=INPUTS[name],credit=CREDIT)

def boundaries(rows):
    import shapely as sh
    for k in (8,9):
        name=f'ch-{k}_abbauperimeter_2056.geojson'
        z=load(name)
        assert z['crs']['properties']['name'].endswith('::2056')
        for i,r in enumerate(z['features'],1):
            p=r['properties']
            key=clean(p['ROHSTOFF_ABBAU_RIS_ID'])
            a=sh.geometry.shape(r['geometry'])
            assert a.is_valid
            candidates=[t for t in rows if key and t['ed']==key and t['theme']==THEMES[k]]
            match='unmatched ID' if key else 'no ID'
            distance=site=''
            if len(candidates)==1:
                t=candidates[0]
                pt=sh.Point(t['east'],t['north'])
                site=t['site']
                distance=round(a.distance(pt),2)
                match='inside' if a.covers(pt) else 'outside'
                t['perimeter']=f"{name} · feature {i} · {match} · {distance} m to polygon"
            elif candidates:match='multiple points'
            yield dict(file=name,feature=i,uuid=p['uuid'],year=p['revision_jahr'],ris_id=key,site=site,
                       test=match,distance_m=distance,area_m2=round(a.area,1),source=INPUTS[name],credit=CREDIT)

def relate(rows):
    ob=defaultdict(list)
    xy=defaultdict(list)
    for t in rows:
        if t['site']:
            if t['ob']:ob[t['ob']].append(t['site'])
            xy[round(t['east']),round(t['north'])].append(t['site'])
    for t in rows:
        if t['site']:
            t['related']=' '.join(i for i in ob[t['ob']] if i!=t['site'])
            t['coincident']=' '.join(i for i in xy[round(t['east']),round(t['north'])] if i!=t['site'])

def malta():
    """Local comparison only. No geometry, identifiers or licensed attributes exported."""
    import shapely as sh
    def fetch(i):
        doc=ET.parse(f'mt-{i}.gml').getroot()
        hits=ET.parse(f'mt-{i}-hits.xml').getroot()
        members=[a[0] for a in doc.findall('{*}member')]
        assert int(hits.get('numberMatched'))==len(members)==63
        return members
    assert 'Attribution-NonCommercial-NoDerivatives 4.0 International' in Path('mt-license.xml').read_text('utf8')
    mines,shapes=fetch(0),fetch(1)
    href='{http://www.w3.org/1999/xlink}href'
    ids=[f.findtext('.//{*}localId') for f in mines]
    refs=[f.find('{*}specification').get(href).split('#')[-1] for f in shapes]
    assert len(set(ids))==63 and set(ids)==set(refs)
    features=load('mt-1.json')['features']
    geoms={f['id']:sh.geometry.shape(f['geometry']) for f in features}
    assert len(geoms)==len(features)==63
    delta=[]
    for feature,key in zip(shapes,refs):
        assert feature.get('{http://www.opengis.net/gml/3.2}id')=='Feature_'+key
        rings=[]
        for ring in feature.findall('.//{*}posList'):
            values=list(map(float,ring.text.split()))
            assert len(values)%2==0
            rings.append(sh.Polygon(list(zip(values[1::2],values[::2]))))
        a=sh.MultiPolygon(rings)
        b=geoms['Feature_'+key]
        delta.append(a.hausdorff_distance(b))
    return dict(pairs=len(ids),valid=sum(g.is_valid for g in geoms.values()),max_delta=max(delta))

def observations():
    # Persée's text layer has OCR artefacts. Keep the unambiguous ranges and
    # qualitative observations. Do not emend corrupted temperature digits.
    from lxml import html
    for page,section,pop,field,lo,hi,unit,finding,limit,needle in [
        (84,'III opening','study','scope','','','','About 100 measurements on three quartz crystals.',
         'No allocation to a particular crystal, pocket or quarry face. Other hosts observed only.','trois cristaux de quartz'),
        (84,'III.1','1','aqueous salinity',5,22,'wt% NaCl equivalent','Aqueous phase alongside liquid and gaseous CO₂ and a solid.',
         'Equivalent salinity, not a dissolved NaCl analysis. The proposed sulfur solid is uncertain.','5 à 22 % poids'),
        (84,'III.1','1','CO₂ density','',0.82,'g/cm³','Upper value reported for CO₂.',
         'No lower bound. Bulk fluid density unknown.','0,82 g/cm3'),
        (84,'III.2','2','daughter or trapped solid','','','','Halite cube and less CO₂ than in type 1.',
         'No dissolution measurement here. Type transitions do not order growth.','cube de halite'),
        (84,'III.2 end','1 and 2','H₂S','','','presence','Both populations contain hydrogen sulfide.',
         'No concentration or analytical protocol given for H₂S.','contiennent du H2S'),
        (84,'III.3','3','salinity',6.5,9.5,'NaCl equivalent','Two fluid phases, an aqueous solution and gas bubble.',
         'The sentence omits the percent and mass basis. Do not silently supply a unit.','6,5 à 9,5 équivalent NaCl'),
        (84,'III.3','3','homogenization temperature',160,240,'°C','Range for type 3.',
         'No pressure correction. No pairing of temperature and salinity endpoints.','160 à 240'),
        (83,'Fig. 4a','1','growth relation','','','','A primary inclusion surrounds a dufrénoysite needle.',
         'Needle present at trapping. No deposit-wide ordering of the two minerals.','aiguille de dufrénoysite'),
        (83,'Fig. 4b','1','texture','','','','A separate example is pseudosecondary.',
         'Population number alone does not establish a primary fluid.','pseudo-secondaire'),
        (83,'Fig. 4d','1 → 3','overprint','','','','Where trails cross, an older type 1 cavity holds type 3 contents.',
         'Author infers modification during the type 3 event. No claim of an intervening type 2 event.','fut changé lors'),
    ]:
        name=f'ch-quartz{page}.html'
        d=html.fromstring(Path(name).read_bytes().decode())
        p,=[s for s in (' '.join(e.text_content().split()) for e in d.xpath('//p')) if needle in s]
        yield dict(locality='Lengenbach · Binn',context='CHQ-80149',host='Quartz',population=pop,field=field,
            low=lo,high=hi,unit=unit,observation=finding,limit=limit,method='Figure caption · petrography' if page==83
            else 'Fluid inclusion study · phase observations and thermal ranges · protocols incomplete',
            author='H. A. Stalder (1976)',page=page,locator=section,doi=PAPER,source=INPUTS[name],file=name,
            paragraph_sha256=hashlib.sha256(p.encode()).hexdigest())

def register(put,table):
    rows=list(points())
    relate(rows)
    areas=list(boundaries(rows))
    readings=list(observations())
    mt=malta()
    assert mt['valid']==63 and mt['max_delta']<1e-6
    assert sum(bool(t['site']) for t in rows)==1609
    assert Counter(t['test'] for t in areas)=={'inside':29,'unmatched ID':6,'no ID':1}
    for t in rows:
        if not t['site']:continue
        special=t['decision']=='specimen quarry'
        method=', '.join(METHOD.get(m,m) for m in t['method'].split(', '))
        status={'stillgelegt':'decommissioned','in Betrieb':'in operation'}.get(t['status'],t['status'])
        if status.startswith('stillgelegt '):status='decommissioned '+status[12:]
        if status.startswith('in Betrieb '):status='operated '+status[11:]
        if special:status,method='Documented by 2018','specimen extraction'
        meta={k:t[k] for k in ['theme','item_date','ob','ed','bfs','canton','east','north','related',
              'coincident','perimeter','object_url','minerals','status','method','group'] if t[k]!=''}
        put(t['site'],'CHQ',t['lon'],t['lat'],'Switzerland',t['municipality'],t['name'].strip(),
            status or 'Working · status unspecified',t['label'],'',method,INPUTS[t['file']],t['group'],
            file=t['file'],locator=(t['member'] or t['file'])+' · feature '+str(t['feature']),
            aliases=t['alt'],swiss=meta,position='LV95 · EPSG:2056 → WGS84 · survey reference point',
            references=CREDIT)
    table('Vugg-Swiss.csv',rows)
    table('Vugg-Swiss-perimeters.csv',areas)
    table('Vugg-Lengenbach.csv',readings)
    return dict(readings=readings,quarry=STUDY,geotope=INPUTS['ch-leng.pdf'],credit=CREDIT,
        layers=[[theme,sum(t['theme']==theme for t in rows),sum(t['theme']==theme and bool(t['site']) for t in rows)]
            for theme in THEMES],mt=mt,malta=INPUTS['mt-license.xml'])
