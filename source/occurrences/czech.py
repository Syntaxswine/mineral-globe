"""ČGS register B, separate DD observations, Svatoslav and a Diego Garcia letter."""
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
import json
import zipfile

from pyproj import Transformer
import pypdfium2 as pdf
import shapely as sh

DIR = Path("quarries37")
URLS = {
    "ionavy37.html": "https://navy-radio.org/commsta/diego-garcia.htm",
    "ioerosion37.html": "https://sites.google.com/site/thechagosarchipelagofacts/diego-garcia/erosion",
    "io37.pdf": "https://mdpi-res.com/d_attachment/remotesensing/remotesensing-04-03444/article_deploy/remotesensing-04-03444.pdf",
    "brit37.pdf": "https://drive.google.com/uc?id=1qW2GX8JK0UGNo-vppzbDwPb5Uj-Fql_y&export=download",
    "opencz37.html": "https://cgs.gov.cz/mapy-a-data/poskytovani-dat",
    "cd37.json": "https://mapy.geology.cz/arcgis/rest/services/Dulni_Dila/dulni_dila/MapServer/0?f=pjson",
    "ca37.json": "https://mapy.geology.cz/arcgis/rest/services/Suroviny/Surovinovy_informacni_system/MapServer/10?f=pjson",
    "cs37.json": "https://mapy.geology.cz/arcgis/rest/services/Suroviny/aplikace_suris/MapServer/6?f=pjson",
    "jg37.pdf": "https://www.jgeosci.org/content/jgeosci.220_burianek.pdf",
    "cdn37.json": "https://mapy.geology.cz/arcgis/rest/services/Dulni_Dila/dulni_dila/MapServer/0/query?where=1%3D1&returnIdsOnly=true&f=json",
    "can37.json": "https://mapy.geology.cz/arcgis/rest/services/Suroviny/Surovinovy_informacni_system/MapServer/10/query?where=1%3D1&returnIdsOnly=true&f=json",
    "csn37.json": "https://mapy.geology.cz/arcgis/rest/services/Suroviny/aplikace_suris/MapServer/6/query?where=1%3D1&returnIdsOnly=true&f=json"
}
SERVICES = {
    "cd": "https://mapy.geology.cz/arcgis/rest/services/Dulni_Dila/dulni_dila/MapServer/0",
    "ca": "https://mapy.geology.cz/arcgis/rest/services/Suroviny/Surovinovy_informacni_system/MapServer/10",
    "cs": "https://mapy.geology.cz/arcgis/rest/services/Suroviny/aplikace_suris/MapServer/6"
}
for key, n, size, sort, suffix in [
        ('ca', 2245, 1000, 'objectid', '&outSR=4326'),
        ('cs', 13674, 1000, 'OBJECTID', '&returnGeometry=false'),
        ('cd', 30966, 2000, 'objectid', '')]:
    for start in range(0, n, size):
        URLS[f'{key}37-{start}.json'] = (SERVICES[key] + '/query?where=1%3D1&outFields=*'
            f'&orderByFields={sort}&resultOffset={start}&resultRecordCount={size}{suffix}&f=json')


def read(f):
    return json.loads((DIR/f).read_bytes())


def digest(f):
    return sha256((DIR/f).read_bytes()).hexdigest()


def rows(p):
    oid = 'OBJECTID' if p == 'cs' else 'objectid'
    found = []
    for f in URLS:
        if not f.startswith(p+'37-'):
            continue
        d = read(f)
        if p != 'cs':
            assert d['spatialReference']['latestWkid'] == (5514 if p == 'cd' else 4326)
        for i, obj in enumerate(d['features'], 1):
            a = obj['attributes']
            found.append(a[oid])
            yield a, obj.get('geometry'), f, i
    assert found == sorted(set(read(p+'n37.json')['objectIds']))


NAMES = dict(x.split('=') for x in """Abraziva=Abrasives
Bentonit=Bentonite
Cementářské korekční sialitické suroviny=Cement corrective material
Cihlářská surovina=Brick material
Cín-wolframová ruda=Tin and tungsten ore
Diatomity=Diatomite
Dolomit=Dolomite
Fluorit-barytová surovina=Fluorite and barite
Grafit=Graphite
Jíly=Clay
Kaolin=Kaolin
Kámen pro hrubou a ušlechtilou kamenickou výrobu=Dimension stone
Křemenná surovina pro speciální skla=Silica for special glass
Křemenné suroviny=Quartz materials
Lignit=Lignite
Lithiová ruda=Lithium ore
Manganová ruda=Manganese ore
Minerální barviva=Mineral pigments
Měděná ruda=Copper ore
Náhrady živců=Feldspar substitutes
Oxihumolit=Oxihumolite
Polodrahokamy=Gem materials
Polymetalické rudy=Polymetallic ore
Pyrit=Pyrite
Písky sklářské a slévárenské=Glass and foundry sand
Radioaktivní suroviny=Radioactive raw materials
Slída=Mica
Stavební kámen=Construction stone
Stopové a vzácné prvky=Trace and rare elements
Sádrovec=Gypsum
Tavné horniny=Fusible rock
Technické zeminy=Industrial earths
Těžké minerály=Heavy minerals
Uhlí hnědé=Brown coal
Uhlí černé=Hard coal
Vápenec=Limestone
Wolframová ruda=Tungsten ore
Wollastonit=Wollastonite
Zemní plyn=Natural gas
Zlatonosná ruda=Gold ore
Štěrkopísky=Sand and gravel
Železné rudy=Iron ore
Živcové suroviny=Feldspar materials
Antimonová ruda=Antimony ore
Azbestová hornina=Asbestos rock
Bituminózní břidlice (jílovec)=Bituminous shale
Hliníkové suroviny=Aluminum materials
Magnezit=Magnesite
Niklová ruda=Nickel ore
Ropa=Oil
Rtuťnatá ruda=Mercury ore""".splitlines())
MODES = {'povrchová':'Surface', 'hlubinná':'Underground', 'z vody':'From water',
         'hlubinná i povrchová':'Underground and surface', 'postupně růz. způsoby':'Successive methods'}
TYPE = {'Vrt':'Borehole', 'Jáma':'Shaft', 'Štola':'Adit', 'Jiné':'Other', 'Šachtice':'Small shaft',
        'Komín':'Raise', 'Propad':'Collapse', 'Úpadnice':'Decline', 'Pinka':'Depression',
        'Dobývka':'Excavation', None:'Type missing'}


def query(p, field, value):
    return SERVICES[p]+f"/query?where={field}%3D{value}&outFields=*&returnGeometry=true&outSR=4326&f=pjson"


def polygon(geom):
    # Even/odd fill handles separate exteriors as well as holes, independently of winding.
    result = sh.Polygon()
    for ring in geom['rings']:
        result = result.symmetric_difference(sh.make_valid(sh.Polygon(ring)))
    assert result.is_valid and result.area > 0
    return result


def deposits(put, table):
    import czech_grid as grid
    cross = {}
    for a, _, f, i in rows('cs'):
        if a['SUBREGISTR_KOD'] == 'B - Výhradní ložisko':
            assert a['CISLO_GF'] not in cross
            cross[a['CISLO_GF']] = a, f, i
    groups = defaultdict(list)
    audit = []
    for a, geom, f, i in rows('ca'):
        b, file2, j = cross.pop(a['cislo_gf'])
        for k in a.keys()-{'objectid'}:
            assert a[k] == b[{'subregistr':'SUBREGISTR_KOD','nazev_loz':'NAZEV'}.get(k,k.upper())]
        status = a['tezba']
        skip = 'unmined' if status == 'dosud netěženo' else 'borehole' if status.endswith('z vrtu') else ''
        key = '' if skip else 'CZB-'+a['cis_loz']
        rec = dict(site=key, excluded=skip, **a, file=f, feature=i, check_file=file2, check_feature=j,
                   check_objectid=b['OBJECTID'], check_id_sur_loz=b['ID_SUR_LOZ'],
                   url=query('ca','objectid',a['objectid']))
        audit.append(rec)
        groups[a['cis_loz']].append((rec,grid.drawings()[a['cislo_gf']][1]))
    assert not cross and len(groups)==1523 and len(audit)==2245
    shapes, records = [], {}
    for number, parts in sorted(groups.items()):
        row = parts[0][0]
        assert all(len({r[k] for r,_ in parts})==1 for k in ('tezba','nazev_loz','surovina','nerost'))
        key = row['site']
        if not key:
            continue
        native = sh.union_all([g for r,g in parts])
        geom = grid.project(native)
        largest = max(sh.get_parts(geom), key=lambda x:x.area)
        point = largest.representative_point()
        x, y = round(point.x,7), round(point.y,7)
        assert geom.contains(sh.Point(x,y)) and 12 < x < 19 and 48 < y < 52
        shapes.append(native)
        tag, mode = row['tezba'].split(' ',1)
        status = {'dřívější':'Former', 'současná':'Current in register', 'občasná':'Occasional'}[tag]
        raw = row['surovina']
        goods = list(dict.fromkeys(NAMES[z.split('/')[0]] for z in raw.replace('expandit, perlit','expandit/perlit').split(', ')))
        assert set(goods)-{'Oil','Natural gas'}
        # The display sketch is generalized. Membership always uses the original geometry.
        simple = geom.simplify(0.000045)
        sketch = [[[round(x,5),round(y,5)] for x,y in ring.coords] for poly in sh.get_parts(simple)
                  if poly.geom_type=='Polygon' for ring in (poly.exterior,*poly.interiors)]
        assert sketch
        drawings = []
        for r, g in parts:
            r.update(marker_lon=x,marker_lat=y,marker_inside_drawing=g.contains(sh.Point(*grid.forward(x,y))))
            drawings.append([r['cislo_gf'],r['objectid'],r['signatury'],r['check_objectid']])
        records[number] = dict(rings=sketch, drawings=drawings, dd=[], status=row['tezba'], minerals=row['nerost'])
        put(key, 'CZB', x,y, 'Czech Republic','',row['nazev_loz'], status, goods[0], ', '.join(goods[1:]),
            MODES[mode], row['url'], raw, file='quarries37/'+row['file'], locator='ČGS · B '+number,
            position='Interior of largest deposit component', cz=number)
    assert len(records)==1012
    for r in audit:
        for k in ('marker_lon','marker_lat','marker_inside_drawing'):
            r.setdefault(k,'')
    table('Vugg-Czech-deposits.csv', audit)
    return records, shapes


def observations(records, shapes, table):
    tr = Transformer.from_crs(5514,4326,always_xy=True)
    obs, shown, positions = [], [], []
    for a, g, f, i in rows('cd'):
        why = 'missing geometry' if not g else 'missing coordinate field' if None in (a['y_sour'],a['x_sour']) else (
            'geometry differs from fields' if max(abs(g['x']+a['y_sour']),abs(g['y']+a['x_sour'])) > .01 else '')
        r = dict(key='CZO-'+str(a['id_dd']), withheld=why, **a, file=f, feature=i,
                 geom_x=g['x'] if g else '',geom_y=g['y'] if g else '', longitude='',latitude='', inside_B='')
        obs.append(r)
        if why:
            continue
        x,y = tr.transform(g['x'],g['y'])
        assert 12 < x < 19 and 48 < y < 52
        positions.append([g['x'],g['y']])
        r.update(longitude=round(x,7),latitude=round(y,7))
        shown.append(r)
    assert len(set(r['id_dd'] for r in obs))==30966 and len(shown)==30877
    numbers = list(records)
    matches = defaultdict(list)
    for i,j in sh.STRtree(shapes).query(sh.points(positions),predicate='within').T:
        matches[i].append(numbers[j])
        records[numbers[j]]['dd'].append(shown[i]['id_dd'])
    compact = []
    for i,r in enumerate(shown):
        ids = sorted(matches[i])
        r['inside_B'] = ' | '.join(ids)
        compact.append([r['id_dd'],r['longitude'],r['latitude'],r['nazev_dila'],r['kategorie_dila'],
                        r['druh_dila'],TYPE[r['druh_dila']],r['surovina'],NAMES.get(r['surovina']),
                        r['katastr_nazev'],r['okres_nazev'],r['objectid'],r['signatury'],r['ukonceni_provozu'],ids])
    table('Vugg-Czech-observations.csv', obs)
    return compact


def svatoslav(table):
    f = 'jg37.pdf'
    with pdf.PdfDocument(DIR/f) as doc:
        def page(n):
            return ' '.join(doc[n-1].get_textpage().get_text_bounded().split())
        t = page(17).split('Tm cla ')[-1].split(' Temperature parameters')[0]
        assert 'GB41/G MBG' in page(4) and 'GB41B and GB42N' in page(16)
        assert 'GB42E' in page(16) and '2917' in page(16) and '2.1–5.2' in page(17)
        assert 'partially replacing K-feldspar' in page(6) and 'crosscutting a tourmaline grain' in page(6)
    base = dict(doi='10.3190/jgeosci.220', file=f, sha256=digest(f))
    readings = []
    # Indentation and empty sample, rock and host cells checked against the typeset table.
    for i, (sample, host, origin, phase) in enumerate([
            ('GB42/P','Tourmaline','P, PS','L+V'), ('GB42/P','Quartz','P, PS','L+V'),
            ('GB42/P','Quartz','S','L, L+V'), ('GB42/N','Tourmaline','P, PS','L+V'),
            ('GB42/N','Quartz','P, PS','L+V'), ('GB41/G','Tourmaline','P, PS','L+V'),
            ('GB41/G','Quartz','P, PS','L+V'), ('GB41/G','Quartz','?','L+V')],1):
        rock = 'Pegmatite' if i<=3 else 'Tur nodule'
        prefix = ((sample+' '+rock+' ' if i in (1,4,6) else '') +
                  (host+' ' if i not in (3,8) else '')+origin+' '+phase+' ')
        assert t.startswith(prefix),t[:111]
        cells = t[len(prefix):].split(' ',5)
        th, tf, te, ice, cla = cells[:5]
        t = cells[5] if len(cells)>5 else ''
        dispute = ('GB42E in §4.4. Figure 10c supports the GB42/P label for pegmatite quartz.' if i<=3 else
                   'GB42N in §4.4. Table 1 and Fig. 10a–b support GB42/N.' if i<=5 else
                   'GB41B in §4.4. Table 1 assigns GB41/G to granite and GB41/N to a nodule. Identity unresolved.')
        readings.append(dict(row=i,sample=sample,rock=rock,host=host,origin=origin,phase=phase,
            Th_tot_C='' if i==8 else th, decrepitation_C='317' if i==8 else '',Tf_C=tf,Te_C=te,
            Tm_ice_C=ice,Tm_clathrate_C=cla,raw_th_cell=th,identity=dispute,method='Linkam THMSG 600 · p. 311',
            locator='Table 6 p. 325 · data row '+str(i),url=URLS[f]+'#page=17',**base))
    assert not t and th=='317(d)' and cla=='15,2'
    table('Vugg-Trebic-inclusions.csv',readings)
    evidence = []
    def note(kind,group,observation,limit,p,locator):
        evidence.append(dict(kind=kind,group=group,observation=observation,limit=limit,locator=locator,
                             url=URLS[f]+'#page='+str(p),**base))
    note('Direct gas detection','Clathrate-forming inclusions','Raman detected methane in vapor bubbles at approximately 2917 cm⁻¹.',
         'Only gas detected. The text gives no concentration or individual spectra tied to table rows. Methods on p. 312, 532 nm excitation.',16,'§4.4 · p. 324')
    note('Model','Pegmatite','ICE model gives 92.4–94.8 mol% H₂O, 2.1–5.2 mol% CH₄, 2.2–3.1 mol% NaCl and 4.1–5.0 wt% NaCl in the aqueous solution.',
         'Ranges from microthermometry. Endpoints need not coexist in one inclusion. No recipe assignment.',17,'§5.2 · p. 325')
    note('Interpretation','Nodules','Authors infer 0.2–8.3 wt% NaCl equivalent and suggest divalent-metal chlorides from initial melting.',
         'No direct Mg or Fe determination. The exceptional clathrate entry has uncertain origin.',17,'§5.2 · p. 325')
    note('Replacement','GB41 nodule','Tourmaline and quartz partially replace K-feldspar.',
         'Local textural order only. Relative order between the two replacements is open.',6,'Fig. 3b · p. 314')
    note('Crosscutting','GB42 pegmatite','A quartz–tourmaline vein with muscovite cuts pegmatite tourmaline.',
         'The caption does not assign the cut grain to a Table 6 population.',6,'Fig. 3d · p. 314')
    note('Authors’ sequence','Pluton','Muscovite–biotite granite → tourmaline-bearing granite → tourmaline pegmatites → nodules → leucocratic halos → quartz–tourmaline veins.',
         'An interpreted regional sequence. It supplies no order among coexisting minerals within each stage.',16,'§5.1 · p. 324')
    table('Vugg-Trebic-evidence.csv',evidence)
    return dict(readings=readings, evidence=evidence)


def diego(put,table):
    with zipfile.ZipFile('literature/nea/gn-IO.zip') as z:
        entry, = [r.split('\t') for r in z.read('IO.txt').decode().splitlines() if r.startswith('1282575\t')]
    assert entry[1]=='Diego Garcia' and entry[7:9]==['ATOL','IO']
    y,x = map(float, entry[4:6])
    f = 'brit37.pdf'
    assert digest(f)=='ac34dd3dd434bd9d3de4827dcfa9e58801dca093485b271563505619fa0c7b4a'
    r = dict(site='IOR-1',name='Diego Garcia · reef extraction',longitude=x,latitude=y,
        position='Atoll reference only · GeoNames 1282575 · may plot in the lagoon',
        observation='The British representative reports blasting and removal of reef material for roads on the coast northwest of the airstrip.',
        limit='The letter records erosion during a high tide and asks for further study. It supplies no pit survey, volume or causal test.',
        locator='BRITREP · 17 February 1972 · ¶¶1–3, 6',file=f,sha256=digest(f),
        url='https://drive.google.com/file/d/1qW2GX8JK0UGNo-vppzbDwPb5Uj-Fql_y/view',
        transcript=URLS['ioerosion37.html'],construction=URLS['ionavy37.html'],lagoon=URLS['io37.pdf'])
    put(r['site'],'IOR',x,y,'British Indian Ocean Territory','Chagos',r['name'],'By February 1972',
        'Reef material','','Blasting · road building',r['url'],'Reef material',
        file='quarries37/'+f,position=r['position'],locator=r['locator'])
    table('Vugg-Diego-Garcia.csv',[r])
    return r


def register(put,links,table):
    links.update({(DIR/f).as_posix():url for f,url in URLS.items()})
    records, shapes = deposits(put,table)
    return dict(deposits=records, dd=observations(records,shapes,table), services=SERVICES,
                trebic=svatoslav(table), diego=diego(put,table))


# Independent jurisdiction and mining-area checks. Do not infer operator identity.
CONTROLS = {
    "czstat37.json": "https://ags.cuzk.gov.cz/arcgis/rest/services/RUIAN/MapServer/19/query?where=1%3D1&outFields=*&outSR=5514&f=geojson",
    "czperm37.json": "https://ags.cuzk.gov.cz/arcgis/rest/services/RUIAN/MapServer/22/query?where=1%3D1&outFields=*&outSR=5514&f=geojson",
    "czcount37.json": "https://ags.cuzk.gov.cz/arcgis/rest/services/RUIAN/MapServer/22/query?where=1%3D1&returnIdsOnly=true&f=json"
}


def controls(native=True):
    import czech_grid as grid
    import shapely.ops
    import csv
    changes = {}
    with open('../../Vugg-point-review.csv',encoding='utf-8-sig') as f:
        for r in csv.DictReader(f):
            changes[r['id']]=r['point_code']
    def features(file):
        obj = read(file)
        assert obj['crs']['properties']['name']=='EPSG:5514'
        for feature in obj['features']:
            shape=sh.from_geojson(json.dumps(feature['geometry']))
            assert shape.is_valid
            yield feature['properties'], shape
    (state, country), = features('czstat37.json')
    assert state['nutslau']=='CZ'
    districts = sorted(features('czperm37.json'),key=lambda x:x[0]['cislo'])
    assert len(districts)==969 and {p['objectid'] for p,g in districts}==set(read('czcount37.json')['objectIds'])
    index = sh.STRtree([geom for p,geom in districts])
    sh.prepare(country)
    project = Transformer.from_crs(4326,5514,always_xy=True).transform
    areas, links, grouped, markers = [],[],defaultdict(list),{}
    for a,g,_,_ in rows('ca'):
        if a['tezba']!='dosud netěženo' and 'z vrtu' not in a['tezba']:
            grouped['CZB-'+a['cis_loz']].append(grid.drawings()[a['cislo_gf']][1] if native else polygon(g))
    reverse = defaultdict(list)
    for key,parts in sorted(grouped.items()):
        geom = sh.union_all(parts)
        display = grid.project(geom) if native else geom
        pos = max(sh.get_parts(display),key=lambda x:x.area).representative_point()
        x,y = round(pos.x,7), round(pos.y,7)
        point = sh.Point(*project(x,y))
        assert country.contains(point)
        body = geom if native else shapely.ops.transform(project,geom)
        assert body.is_valid
        inside = [districts[j][0]['cislo'] for j in sorted(index.query(point,predicate='within'))]
        matches = []
        for j in sorted(index.query(body,predicate='intersects')):
            p,g = districts[j]
            space=body.intersection(g).area
            if space < 1:continue
            number = p['cislo']
            reverse[number].append(key)
            matches.append([number,round(space,2),round(space*100/body.area,3),round(space*100/g.area,3)])
        edge = round(point.distance(country.boundary),1)
        markers[key]=[changes.get(key,'CZ'),edge,inside,matches]
        for number,space,f1,f2 in matches or [['','','','']]:
            links.append(dict(site=key,longitude=x,latitude=y,world=changes.get(key,'CZ'),country=state['nutslau'],
                inside_border_m=edge,inside_districts=' | '.join(inside),district=number,overlap_m2=space,
                deposit_pct=f1,district_pct=f2,deposit_m2=round(body.area,2)))
    for p,g in districts:
        assert p['odkaz'].startswith('https://gis.cbusbs.cz/sbspub/index.xhtml?dp=')
        areas.append(dict(number=p['cislo'],name=p['nazev'],mineral=p['nerost'],kod=p['kod'],
            objectid=p['objectid'],mapped_m2=round(g.area,2),deposits=' | '.join(reverse[p['cislo']]),url=p['odkaz']))
    return markers, areas, links


def augment(data,table):
    markers, areas, links = controls()
    table('Vugg-Czech-districts.csv',areas)
    table('Vugg-Czech-intersections.csv',links)
    table('Vugg-Czech-controls.csv',[dict(file=f,sha256=digest(f),bytes=(DIR/f).stat().st_size,url=url)
                                     for f,url in CONTROLS.items()])
    data['czech']['districts']={r['number']:r for r in areas}
    # Simplify a second copy of district boundaries for the small display only.
    tr = Transformer.from_crs(5514,4326,always_xy=True)
    from shapely.ops import transform
    for obj in read('czperm37.json')['features']:
        key = obj['properties']['cislo']
        poly = transform(tr.transform, sh.from_geojson(json.dumps(obj['geometry']))).simplify(.00004)
        data['czech']['districts'][key]['outline'] = [
            [[round(x,5),round(y,5)] for x,y in ring.coords] for p in sh.get_parts(poly)
            for ring in (p.exterior,*p.interiors)]
    for k,item in markers.items():
        data['czech']['deposits'][k[4:]]['comparison']=item


def next_districts(previous=None):
    """Compare areas without a CZB intersection to excluded B deposits. Keep every candidate."""
    import csv
    districts = {r['number']:r for r in (previous or controls(False)[1]) if not r['deposits']}
    project = Transformer.from_crs(4326,5514,always_xy=True).transform
    groups = defaultdict(list)
    for a,g,_,_ in rows('ca'):
        excluded = 'unmined' if a['tezba']=='dosud netěženo' else 'borehole' if a['tezba'].endswith('z vrtu') else ''
        if excluded:
            groups[(excluded,a['cis_loz'])].append(polygon(g))
    keys = sorted(groups)
    shapes = [sh.transform(sh.union_all(groups[k]),project,interleaved=False) for k in keys]
    tree = sh.STRtree(shapes)
    for obj in read('czperm37.json')['features']:
        n = obj['properties']['cislo']
        if n not in districts:
            continue
        geom = sh.from_geojson(json.dumps(obj['geometry']))
        hits = [(keys[i],geom.intersection(shapes[i]).area) for i in sorted(tree.query(geom,predicate='intersects'))]
        matches = [(k,s) for k,s in hits if s>=1]
        yield districts[n],matches


def district_notes():
    from collections import Counter
    items = list(next_districts())
    labels = {(): 'No B overlap', ('unmined',): 'Unmined only',
              ('borehole',): 'Borehole only', ('borehole','unmined'): 'Both exclusions'}
    counts = Counter()
    entries = []
    for d,hits in items:
        result = labels[tuple(sorted({k[0] for k,area in hits}))]
        counts[result] += 1
        cells = ', '.join(f'{n} ({kind}, {area:,.1f})' for (kind,n),area in hits)
        entries.append((result, d['number'], f"[{d['number']}]({d['url']}) | {d['name']} | {d['mineral']} | {result} | {cells or '—'}"))
    assert counts=={'No B overlap':54,'Unmined only':49,'Borehole only':64,'Both exclusions':28}
    return '\n'.join('| '+line+' |' for group,n,line in sorted(entries,key=lambda e:(e[0]!='No B overlap',e[0],e[1])))


if __name__=='__main__':
    print(district_notes())
