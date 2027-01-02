"""Uruguay DINAMIGE survey cards and geodes on two sides of the border.
Run from source/occurrences. --sources replays the dated downloads.
--write updates only this register, never the core, the recipes or Vugg.
"""
import csv, io, json, math, re, sys, unicodedata, zipfile
from collections import Counter, defaultdict
from statistics import median
from pathlib import Path

from disc import root, sha, ref

cache = Path('atlas36/artigas42')
files = 'index.html portal.html license.html GeoMinera.zip CanteraObraPublica.zip PedimentosOtorgados.zip borders.json dept.json paper.pdf geodes.docx phase1.pdf phase2.pdf 1746.pdf'
paper = 'https://doi.org/10.1007/s00126-024-01310-2'
gilg = 'https://doi.org/10.1007/s00126-014-0522-7'
bern = 'https://boris-portal.unibe.ch/bitstreams/a51173ff-9545-4ced-a523-337e2d28a29f/download'


def emit(ext, b):
    f = root / ('Vugg-Artigas' + ext)
    if '--write' in sys.argv:
        f.write_bytes(b)
    assert f.read_bytes() == b, f


def table(k, records):
    buf = io.StringIO()
    out = csv.DictWriter(buf, fieldnames=records[0], lineterminator='\n')
    out.writeheader()
    out.writerows(records)
    emit('-' + k + '.csv', buf.getvalue().encode('utf8'))


def read(k):
    return ref('Artigas-' + k)


def hashes():
    return {p.name: sha(p.read_bytes()) for p in sorted(root.glob('Vugg-Artigas*'))
            if p.suffix in ('.csv', '.json')}


def digest(values):
    return sha(json.dumps(values, separators=(',', ':'), ensure_ascii=False).encode('utf8'))


def tidy(s):
    return ' '.join(s.split())


def normal(s):
    return ''.join(c for c in unicodedata.normalize('NFKD', s.upper()) if not unicodedata.combining(c))


# Manual readings of GeologiaMi. A mine face, a gallery and a hole count different things.
def readings():
    out = {}
    for line in NOTES.strip().splitlines():
        code, ident, text = line.split(' ', 2)
        assert int(ident) not in out
        out[int(ident)] = (dict(E='Extraction described', W='Working described',
                                P='Exploration possible', I='Imagery only')[code], text)
    return out


NOTES = """
E 1 Old pits and spoil reworked under file 478/04. C478 is now C12B.
E 3 C11B covers 42 pits in soft basalt or mineralized debris. About 48,456 m² in total.
E 5 Galleries along faces. Some pits may be exploratory.
E 6 Hard rock, eight faces and 68 gallery mouths. Amethyst geodes and cutting material.
W 7 F56B–F58B. Hard and soft basalt alternate along the F57B faces.
E 8 Open working F59B in alternating hard and soft rock.
W 9 Faces across both basalt types total 607 m.
E 10 One face in altered basalt up to 7 m thick.
E 11 Open face and short galleries in fresh and altered basalt.
E 12 Soft-rock faces and pits, also hard-rock open workings. Inactivity noted.
W 14 F8B is described as a 723 m face, 6 m high.
E 15 Two open faces in altered basalt.
E 16 Soft-rock faces and pits for agate and amethyst.
E 17 Hard and soft rock on both sides of Totora and the right bank of Catalán Chico.
W 18 Hard-rock faces in flow 3, including F2B.
W 19 Soft basalt faces and pits, including F70B.
E 20 Hard basalt face F65B with short galleries.
W 21 Hard and soft basalt faces. Four galleries mentioned.
E 22 Open pits and faces, including F22B.
W 23 Multiple faces. Two positions recorded for F1.
W 24 C15B pit area estimated at 78,000 m².
W 25 F72B faces in flow 3.
E 26 Hard-rock face with one gallery mouth. Old abandoned underground working.
P 27 Exploratory face F11A, length 76 m.
W 28 Face F63B in fresh and altered basalt.
I 30 C24B mapped from imagery.
P 32 Numerous pits in stream debris. Exploration suspected for many.
W 38 F38B face and several individual pits.
E 39 Surface and underground workings, including F6B.
E 40 Face, pits and gallery. Inactive when described.
E 43 Four hard-rock faces, 36 gallery mouths and amethyst geodes up to 2.5 m.
E 44 Two hard-rock faces and 32 gallery mouths. Amethyst geodes and cutting material.
E 47 Soft-rock faces and pits for agate. The text questions the amethyst identification.
P 49 Ramp and pit. Possible older exploration.
E 51 Faces in soft basalt and pits in basalt or transported material.
E 54 Surface and underground extraction. F51B alone has 20 mouths.
E 55 Fresh basalt surface working F62B_2 and short galleries.
I 56 C23B pit zone defined from imagery.
E 58 Hard basalt faces with short galleries and pits in transported material.
E 61 Hard-rock face and gallery, soft-rock faces and pits.
P 78 Work on flow 4. The author questions whether the faces were exploratory.
E 90 Soft-rock pits for agate and amethyst.
W 98 Extraction area in the Mahoma granite.
W 114 Soft basalt face F69B, 428 m long.
W 120 Old workings on altered geode-bearing basalt.
W 123 Quarry on the southeast slope of Cerro Pan de Azúcar.
P 136 Exploratory faces and pits.
E 161 Posts extracted from grey granite.
E 163 Exploitation reported in migmatites east of Sierra Ballena.
E 295 Inactive hard-rock galleries, soft-rock face and pits.
E 298 Seven faces in soft rock up to 3 m thick.
E 299 Very old abandoned pits in soft basalt.
E 300 Several faces and pits in hard and soft basalt.
E 301 Eleven galleries and extraction of amethyst geodes weighing several tonnes.
E 302 Soft-rock faces and pits for agate and amethyst.
E 305 Four galleries, small and medium geodes, thin chalcedony rim, amethyst and late calcite.
E 308 Hard-rock surface workings and short galleries for agate and amethyst.
E 309 Soft-rock pits and faces for agate and amethyst.
E 358 Raffo quarry supplied road material for Route 1. Includes an asphalt plant.
W 378 Quarry fracture observations in Montevideo belt rocks.
E 381 Sand working at the former Arenera Central, dated 1953–1985.
W 387 Granite faces described near Joaquín Suárez.
E 448 Front-end loader extraction from bars.
E 665 Fine to very fine friable sand, mostly quartz.
W 816 Active face at time of survey. Photographs F29-40b to F29-40d.
"""

def archives():
    import fitz
    found, members, pages = [], [], []
    for name in files.split():
        raw = (cache / name).read_bytes()
        url = (cache / (name + '.url')).read_text('utf8').strip()
        assert url.startswith('https://')
        found.append(dict(file=name, url=url, bytes=len(raw), sha256=sha(raw)))
        if name.endswith(('.zip', '.docx')):
            with zipfile.ZipFile(cache / name) as z:
                for k in z.namelist():
                    if k.endswith(('.prj', '.dbf', '.shp', '.shx', '.cpg', 'word/document.xml')):
                        members.append(dict(file=name, member=k, bytes=len(z.read(k)), sha256=sha(z.read(k))))
    with fitz.open(cache / 'paper.pdf') as f:
        assert len(f) == 25
        for n, page in enumerate(f, 1):
            s = tidy(page.get_text().replace('-\n', ''))
            pages.append(dict(file='paper.pdf', page=n, printed=696+n, normalized_sha256=sha(s.encode('utf8'))))
    for file,nums in {'phase1.pdf':[156,157], 'phase2.pdf':[59,63,64], '1746.pdf':[2,3,34,60,94,96]}.items():
        with fitz.open(cache / file) as f:
            for n in nums:
                s=tidy(f[n-1].get_text().replace('-\n',''))
                if s and s!=str(n):
                    pages.append(dict(file=file,page=n,printed=n-33 if file=='phase1.pdf' else '',
                                      normalized_sha256=sha(s.encode('utf8'))))
    table('sources', found)
    table('members', members)
    table('pages', pages)


def angle(raw, axis):
    if not raw:
        return None
    s = raw.replace(',', '.').strip().lstrip('-')
    if re.fullmatch(r'\d+\.\d+', s):
        val = float(s)
    else:
        # Require explicit separators, do not guess compressed sexagesimal fields.
        m = re.fullmatch(r'(\d{2})[ °º]+(\d{1,2})[ ´\']+(\d{1,2}(?:\.\d+)?)[."¨´]*', s)
        if not m or float(m[2]) >= 60 or float(m[3]) >= 60:
            return None
        val = float(m[1]) + float(m[2])/60 + float(m[3])/3600
    return -val if 0 < val <= (180 if axis == 'x' else 90) else None


def survey():
    import pyogrio
    import pyproj
    import shapely as sh

    def layer(name):
        loc = (cache / name).resolve().as_posix()
        m, ids, wkb, cols = pyogrio.raw.read(('/vsizip/' if name.endswith('.zip') else '') + loc,
                                            return_fids=True)
        assert m['crs'] == 'EPSG:32721'
        return [(int(i), dict(zip(m['fields'], row)), geom)
                for i, row, geom in zip(ids, zip(*cols), sh.from_wkb(wkb))]

    depart = layer('dept.json')
    assert len(depart) == 21 and len(set(r['DEPTO'] for i,r,p in depart)) == 19
    for _, _, p in depart:
        assert p.is_valid
        sh.prepare(p)
    def unit(p):
        return ' / '.join(sorted(set(r['DEPTO'] for _, r, poly in depart if poly.covers(p))))

    tr = pyproj.Transformer.from_crs(32721, 4326, always_xy=True)
    rev = pyproj.Transformer.from_crs(4326, 32721, always_xy=True)
    geod = pyproj.Geod(ellps='WGS84')
    by = defaultdict(list)
    base = layer('GeoMinera.zip')
    assert len(base) == 973
    source = []
    for pos, (fid, r, p) in enumerate(base, 1):
        assert pos == fid + 1
        n = int(r['FichaNum'])
        by[n].append((pos,r,p))
        source.append(dict(key=f'UY-{n}', dbf_row=pos, locality=r['LocDes'], substance=r['Sustancia'],
                           padron=int(r['Padron']) if r['Padron'] is not None and math.isfinite(r['Padron']) else '',
                           note_sha256=sha((r['GeologiaMi'] or '').encode('utf8'))))
    table('rows', source)
    assert len(by) == 417
    rights, rejected, inventory = [], [], []
    for file in ['CanteraObraPublica.zip','PedimentosOtorgados.zip']:
        for fid, r, p in layer(file):
            v = dict(file=file, dbf_row=fid+1, object_id=r['OBJECTID'], case=r['EXPEDIENTE'],
                     topic=r['TEMAPRIMAR'], valid=int(p.is_valid))
            inventory.append(v)
            if p.is_valid:
                rights.append((v,p))
            else:
                rejected.append(v)
    assert len(rejected) == 4 and len(inventory) == 1369
    table('cadastre', inventory)
    tree = sh.STRtree([geom for r,geom in rights])
    contacts = []

    def overlap(key, basis, point):
        matched = []
        for j in sorted(tree.query(point,predicate='intersects')):
            r, poly = rights[j]
            contacts.append(dict(key=key, basis=basis, **r, edge_m=f'{poly.boundary.distance(point):.2f}'))
            matched.append(str(r['case']))
        return ', '.join(matched)

    spots, cards = {}, []
    notes = readings()
    assert set(notes) <= set(by)
    for n, group in sorted(by.items()):
        pos,r,p = group[0]
        key = f'UY-{n}'
        assert all(q == p and all(z[f] == r[f] for f in r if f not in ('Sustancia','Padron','LocDes'))
                   for _,z,q in group)
        def items(field):
            return ' · '.join(dict.fromkeys(z[field] for _,z,_ in group if z[field]))
        text_x, text_y = r['Long_WGS84'], r['Lat_WGS84']
        a,b = angle(text_x,'x'),angle(text_y,'y')
        typed = a is not None and b is not None
        written = sh.Point(*rev.transform(a,b)) if typed else None
        empty = p.x < -1e30 or p.y < -1e30
        x,y = ('','') if empty else tr.transform(p.x,p.y)
        here = '' if empty else unit(p)
        other = unit(written) if typed else ''
        gap = geod.inv(x,y,a,b)[2] if not empty and typed else None
        flags = []
        if empty:
            flags.append('Empty geometry')
        elif not here:
            flags.append('Outside department polygons')
        elif normal(here) != normal(r['Departamen']):
            flags.append('Department mismatch')
        if gap is not None and gap > 500:
            flags.append('Positions over 500 m apart')
        if text_x and text_y and not typed:
            flags.append('Ambiguous angle format')
        signal, note = notes.get(n,('No working assigned',''))
        if note:
            assert r['GeologiaMi']
        if not flags:
            spots[n] = p
        cards.append(dict(key=key, number=n, category=r['Categoria'], group=r['GrupoMiner'],
            genesis=r['ClaseGenet'], dept=r['Departamen'], place=items('LocDes'), sheet=r['Hoja50Mil'],
            minerals=items('Sustancia'), evidence=signal, note=note, rows=' '.join(str(t[0])for t in group),
            x_yacare=r['X_yacare'], y_yacare=r['Y_yacare'], easting=p.x, northing=p.y,
            lon='' if empty else f'{x:.8f}', lat='' if empty else f'{y:.8f}', polygon=here,
            raw_long=text_x, raw_lat=text_y, written_lon=a, written_lat=b, other_dept=other,
            gap_m='' if gap is None else f'{gap:.2f}', hold=' · '.join(flags),
            rights='' if not here else overlap(key,'Shape',p),
            alternate=overlap(key,'Written',written) if other else ''))
    table('cards',cards)
    legacy_grid(cards, source, rights)
    print('Cards',len(cards),'mapped',len(spots),'distinct positions',len(set(spots.values())),
          Counter(t['evidence'] for t in cards if not t['hold']))
    print('Held',Counter(t['hold'] for t in cards if t['hold']))
    sites, raw = [], []
    for k, (sample, flow, material, stages, e, n) in enumerate(samples(), 1):
        p = sh.Point(e,n)
        x,y = tr.transform(e,n)
        nearest = sorted((p.distance(q),i) for i,q in spots.items())
        key = f'LC-{k:02}'
        for rank,(distance,num) in enumerate(nearest[:2], 1):
            raw.append(dict(key=key, rank=rank, card=f'UY-{num}', grid_m=f'{distance:.2f}'))
        sites.append(dict(key=key,row=k+1,sample=sample,material=material,flow=flow,stages=stages,
            type='Minerals' if k<=8 else 'Cavity water' if k<=11 else 'Well',easting=e,northing=n,
            lon=f'{x:.8f}',lat=f'{y:.8f}',dept=unit(p),rights=overlap(key,'Table 1',p)))
    # Clip outlines only for diagrams. All intersections and edge tests above use the full polygons.
    outlines = {}
    for r in sites:
        if r['key'] in ('LC-09','LC-10','LC-11','LC-13','LC-14'):
            continue
        x,y = r['easting'],r['northing']
        box = sh.box(x-900,y-900,x+900,y+900)
        parts = []
        for j in sorted(tree.query(box,predicate='intersects')):
            v, poly = rights[j]
            for shape in sh.get_parts(poly.intersection(box)):
                if shape.geom_type=='Polygon':
                    paths = [[[round(a-x,2),round(b-y,2)] for a,b in line.coords]
                             for line in [shape.exterior,*shape.interiors]]
                    parts.append(dict(row=int(v['dbf_row']),file=v['file'],case=v['case'],paths=paths))
        outlines[r['key']] = parts
    emit('-detail.json',(json.dumps(outlines,separators=(',',':'))+'\n').encode())
    table('samples', sites)
    table('nearest',raw)
    table('overlaps',contacts)
    print('Sample positions', len(set((t['lon'],t['lat']) for t in sites)), 'cadastre links',len(contacts))

def legacy_grid(cards, source, rights):
    """Replay two named transformations without editing any survey field."""
    import fitz
    import pyproj as pp
    from pyproj.transformer import TransformerGroup
    import shapely as sh
    with fitz.open(cache/'phase2.pdf') as f:
        legend = tidy(f[58].get_text())
        for token in ('Hayford','Yacaré','55,8º W','10002288,299','500000','1,000'):
            assert token in legend,token
    proj=pp.Proj('+proj=tmerc +lat_0=0 +lon_0=-55.8 +k=1 +x_0=500000 +y_0=10002288.299 +ellps=intl +units=m')
    ops={int(t.to_json_dict()['id']['code']):t for t in TransformerGroup(4309,4326,always_xy=True).transformers
         if 'id' in t.to_json_dict()}
    tm=pp.Transformer.from_crs(4326,32721,always_xy=True)
    geod=pp.Geod(ellps='WGS84')

    def geographic(x,y,code):
        return ops[code].transform(*proj(x,y,inverse=True))

    def point(x,y):
        return sh.Point(*tm.transform(*geographic(x,y,5386)))

    cluster=[t for t in cards if t['dept']=='ARTIGAS' and t['hold'] and t['note']]
    offsets={}
    for t in cluster:
        a,b=geographic(t['x_yacare'],t['y_yacare'],1234)
        offsets[t['key']]=t['written_lon']-a
    checks=[]
    for t in cards:
        k=t['key']
        if not t['polygon']:
            continue
        u,v=t['x_yacare'],t['y_yacare']
        direct=point(u,v).distance(sh.Point(t['easting'],t['northing']))
        a,b=geographic(u,v,1234)
        x,y=t['written_lon'],t['written_lat']
        text=geod.inv(a,b,x,y)[2] if x and y else None
        delta=error=''
        if k in offsets:
            delta=round(median(h for key,h in offsets.items() if key!=k),4)
            error=f'{geod.inv(a,b,x-delta,y)[2]:.3f}'
        checks.append(dict(key=k,dept=t['dept'],map_error_5386_m=f'{direct:.5f}',
                           written_error_1234_m='' if text is None else f'{text:.3f}',
                           written_shape_gap_m=t['gap_m'],loo_west_deg=delta,residual_1234_m=error))
    assert len(checks)==412 and max(float(r['map_error_5386_m']) for r in checks)<.01
    members=[r for r in checks if r['loo_west_deg']]
    assert len(members)==9 and all(r['loo_west_deg']==.7867 and float(r['residual_1234_m'])<1.34 for r in members)
    baseline=[r for r in checks if r['dept']=='ARTIGAS' and r['key'] not in offsets and r['written_error_1234_m']]
    assert len(baseline)==52 and sum(float(r['written_error_1234_m'])<2 for r in baseline)==44
    table('grid',checks)

    # A separate request on the same padrón provides a topology check.
    with fitz.open(cache/'1746.pdf') as f:
        page=tidy(f[33].get_text())
        assert '494/11' in page and '1746' in page
        corners=re.findall(r'([A-F]) X = ([\d.]+) Y = ([\d.]+)',page)
        assert ''.join(r[0]for r in corners)=='ABCDEF'
    left,right=[next(g for r,g in rights if r['case']==code) for code in ('0800712011494','0800711992307')]
    convert=lambda s:int(s.replace('.',''))
    points=[point(convert(x),convert(y)) for _,x,y in corners]
    ring=sh.Polygon(points)
    assert ring.is_valid
    matches=left.intersection(ring).area/left.union(ring).area
    common=left.boundary.intersection(right.boundary).length
    assert .641<matches<.642 and 136.95<common<136.96 and left.touches(right)
    table('plan',[dict(corner=k,x=x,y=y,trial_east=f'{p.x:.2f}',trial_north=f'{p.y:.2f}',
                       distance_to_494_m=f'{left.boundary.distance(p):.2f}') for (k,x,y),p in zip(corners,points)])
    padrons={r['key'] for r in source if r['padron']==1746}
    parcel=[t for t in cards if t['key'] in padrons]
    assert len(parcel)==8 and all(t['dept']=='ARTIGAS' for t in parcel)
    def xy(poly):
        return [[round(a,2),round(b,2)] for a,b in poly.exterior.coords]
    out=dict(parcel=[t['key']for t in parcel],matched=round(matches,6),shared_m=round(common,3),
             request=xy(ring),current=xy(left),adjacent=xy(right))
    emit('-plan.json',(json.dumps(out,separators=(',',':'))+'\n').encode())


def samples():
    import fitz
    with fitz.open(cache/'paper.pdf') as f:
        s = tidy(f[6].get_text().replace('-\n','')).split('Coord UTM ')[-1]
    # Use the published order and keep repeats. Table 1 uses a dash variant in 11–2.
    rows = re.findall(r'UYFAR-(\S+) (.*?) (\d{6}) (\d{7})', s)
    assert len(rows) == 14
    for sample, detail, x, y in rows:
        if detail.startswith('Well'):
            yield 'UYFAR-'+sample, '', detail, '', int(x), int(y)
        else:
            flow, material, stages = re.fullmatch(r'(\d) (.+?) ([I, ]+)', detail).groups()
            yield 'UYFAR-'+sample, flow, material, stages, int(x), int(y)


def lab():
    from lxml import etree
    xml = zipfile.ZipFile(cache/'geodes.docx').read('word/document.xml')
    doc = etree.fromstring(xml)
    ns = {'w':doc.nsmap['w']}
    find = lambda p,path:p.xpath(path, namespaces=ns)
    def cell(c):
        return tidy(''.join(find(c,'.//w:t/text()')))
    tables = [[[cell(c) for c in find(row,'./w:tc')] for row in find(t,'./w:tr')]
              for t in find(doc,'//w:tbl')]
    assert [len(t) for t in tables] == [9,6,18,10,13,6,6,6]
    cells, populations = [], []
    for i,t in enumerate(tables,1):
        for j,row in enumerate(t[1:],2):
            assert len(row)==len(t[0])
            for col,(name,text) in enumerate(zip(t[0],row),1):
                cells.append(dict(table=i,row=j,col=col,heading=name,text=text))
            if i==1:
                if row[0]:
                    kind=row[0]
                    anchor=j
                def endpoints(s):
                    if not s:
                        return ('','')
                    parts = re.split(r'\s+to\s+|\s+[-–]\s+|(?<=\d)-(?=\d)',s)
                    assert len(parts)==2,parts
                    return [float(a.replace('–','-')) for a in parts]
                lo,hi=endpoints(row[4])
                low,high=endpoints(row[5])
                populations.append(dict(key='FI-'+str(j),row=j,kind=kind,type_row=anchor,host=row[1],
                    fluid=row[2],ice=row[3],salt=row[4],salt_min=lo,salt_max=hi,th=row[5],th_min=low,
                    th_max=high,retro=row[6],texture=row[7]))
    table('cells',cells)
    table('inclusions',populations)
    waters = []
    for j in range(1,6):
        sample = tables[5][j][0]
        assert sample.lower() == tables[6][j][0].lower() == tables[7][j][0].lower()
        key = {1:'LC-13',2:'LC-14',3:'LC-12',4:'LC-11',5:'LC-09'}[j]
        for i in [6,7,8]:
            row=tables[i-1][j]
            for col,(label,value) in enumerate(zip(tables[i-1][0],row),1):
                if col==1 or label=='Observations':
                    continue
                assert math.isfinite(float(value))
                units='‰' if i==6 else 'pH' if label=='pH' else 'mg/L'
                waters.append(dict(key=key,sample=row[0],source=tables[5][j][-1],table=i,row=j+1,col=col,
                                   label=label,value=value,units=units))
    assert len(waters)==120
    table('water',waters)


TRIZ = 'https://doi.org/10.1017/S0016756807003457'

# Independent manual readings from the university copy, pp. 864 & 871.
locations = """
Angico|53 16 07.0|29 06 21.0|15386
Bortoluzzi|53 18 45.9|27 19 06.7|15369
Celio|53 12 54.1|27 20 35.5|15288 15289
Elio Zanon|53 18 41.5|27 18 50.9|15343 15344
Mioto|53 19 05.3|27 25 13.1|15329
Salles|53 09 54.6|27 23 00.5|15253 15276 15279
Simonetti|53 20 11.7|27 17 52.0|15361
Testa|53 06 29.3|27 21 08.4|15308 15310 15311 15318 15319
"""

# The Table 1 footnote lettering in the extracted text appears inconsistent.
# Only the amethyst δD cells are used. No oxygen from the mineral or gypsum.
hydrogen = [(15276,'Salles',-51),(15279,'Salles',-55),(15386,'Angico',-59),
            (15829,'Coqueiro',-43),(15839,'Tarzan',-77),(15858,'Berardi',-53)]

# Textural relations kept local to each study. A second cycle is not an error.
order = [
    ('BR','I','Celadonite-rich rim','Chalcedony','864 · Stage I','Banded silica follows green clay.'),
    ('BR','I','Pyrite fragments','Chalcedony cement','864 · Stage I','Some pyrite also intergrows with chalcedony.'),
    ('BR','II','Chalcedony','Coarse quartz','865 · Stage II','The sequence can repeat without the first cycle’s Fe and S minerals.'),
    ('BR','III','Amethyst','First subhedral calcite','865 · Stage III','This is post-amethyst, distinct from rare carbonate near the base.'),
    ('BR','IV','Stage III calcite','Late calcite and gypsum','865 · Stage IV','The text does not order the two late phases relative to each other.'),
    ('UY','I–II','Chalcedony','Coarse colourless quartz','701–702 · Figs 2 and 4c–f','Gradational contact. Some cavities stop before stage II.'),
    ('UY','I–II','Early calcite','Quartz and amethyst','702 · Fig. 4d','One illustrated texture, not every geode.'),
    ('UY','II','Colourless quartz','Amethyst','701 · Stage II, Fig. 2f','Gradual within one crystal or a new crystal. Colourless endings also occur.'),
    ('UY','II–I','Stage II quartz','Renewed stage I bands','701–702 · Fig. 4e,f','Occasional alternation rather than irreversible succession.'),
    ('UY','III','Amethyst','Late calcite','702–703 · Fig. 5d','Check sample-specific stage lists. This contact is not asserted for all.'),
    ('UY','Late','Late calcite','Pyrite on fractures','702 · Stage III','An alternative setting is pyrite on stage II minerals.'),
    ('UY','Late','Earlier geode fill','Terminal fluorite','702 · Fig. 2h and text','Spherules identified by Raman. Other last minerals occur.'),
]


def studies():
    def dms(raw):
        d,m,s = map(float,raw.split())
        assert 0 <= m < 60 and 0 <= s < 60
        return f'{-(d+m/60+s/3600):.8f}'

    br = []
    for i,line in enumerate(locations.strip().splitlines(),1):
        name,w,s,ids = line.split('|')
        br.append(dict(key=f'BRG-{i}',name=name,west=w,south=s,lon=dms(w),lat=dms(s),samples=ids,
                       hold='Latitude outlier · recheck 29° S against mine plan' if name=='Angico' else '',
                       doi=gilg,locator='864 · Samples, coordinates',copy=bern+'#page=4'))
    table('brazil',br)
    iso = []
    for num,mine,dd in hydrogen:
        match = [v for v in br if str(num) in v['samples'].split()]
        assert not match or match[0]['name'] == mine
        iso.append(dict(key='H-'+str(num),sample=num,site=mine,code='BR' if match else 'UY',
                        location=match[0]['key'] if match else '',host='Amethyst',delta_D_permil_VSMOW=dd,
                        method='Crushing or thermal decrepitation, zinc reduction, Finnigan MAT 252',
                        scale='Extracted inclusion water, route and proportions unresolved per sample',
                        locator='864 methods, 870 hydrogen, 871 Table 1 · δD',doi=gilg,copy=bern+'#page=11'))
    table('hydrogen',iso)
    table('growth',[dict(key=f'AG-{i}',code=cc,stage=stage,earlier=first,later=last,locator=loc,
                         limit=limit,doi=gilg if cc=='BR' else paper)
                    for i,(cc,stage,first,last,loc,limit) in enumerate(order,1)])
    broth = next(t for t in ref('broths') if t['scenario']=='amethyst_geode')
    audit = next(t for t in ref('salinity-audit') if t['scenario']==broth['scenario'])
    assert audit['revision']==broth['revision'] and 'Ametista do Sul' in broth['authored_anchor']
    assert float(json.loads(broth['initial_model_fluid_json'])['salinity']) == float(audit['engine_per_mille'])
    start = float(broth['initial_T_C'])
    salt = float(audit['activity_proxy_wt_pct'])
    assert (start,salt)==(160,0.4)
    stages = [
        ('I','Rim · celadonite and chalcedony',None,None,'','No inclusion record. The starting fluid is untested.'),
        ('IIa','Quartz and amethyst',5.3,5.8,'40–80','Type 2a. Temperature is the wider stage estimate.'),
        ('IIb','Quartz and amethyst',4.7,5.2,'40–80','Type 2b. Rare early carbonate may sample the transition.'),
        ('III','First subhedral calcite',3.0,3.8,'<45','Type 3 also occurs on healed quartz fractures.'),
        ('IV','Late calcite, gypsum, rare barite',0.1,0.6,'<45','Type 4. The temperature limit applies to calcite and gypsum.'),
        ('Triz','Amethyst · two-phase study',0.9,2.6,'152–238','Temperature from the 2007 abstract. Salinity via Gilg et al. 2014, p. 862, a secondary report.')
    ]
    tests = []
    for stage,host,lo,hi,temp,remark in stages:
        primary = stage!='Triz'
        in_range = None
        if temp.startswith('<'):
            in_range = start < float(temp[1:])
        elif temp:
            low,high = map(float,temp.split('–'))
            in_range = low <= start <= high
        tests.append(dict(key=stage,host=host,salt_low=lo,salt_high=hi,temperature_C=temp,remark=remark,
                          scenario=broth['scenario'],revision=audit['revision'],model_C=start,proxy_wt_pct=salt,
                          salt_test='Unknown' if lo is None else 'Within' if lo<=salt<=hi else 'Outside',
                          temp_test='Unknown' if in_range is None else 'Within' if in_range else 'Outside',
                          locator='861 abstract, 869 after Fig. 8, Fig. 9' if primary else 'Abstract, Gilg 2014 introduction',
                          doi=gilg if primary else TRIZ,copy=bern+('#page=9' if primary else '#page=2')))
    table('stages',tests)


def comparisons(data):
    cards = read('cards')
    samples = read('samples')
    br = read('brazil')
    released = [r for r in cards if not r['hold']]
    marked = [r for r in cards if r['note'] and not r['hold']]
    assert len(marked)==56 and len(released)==346
    cluster = [r for r in cards if r['dept']=='ARTIGAS' and r['hold'] and r['note']]
    assert [int(r['number']) for r in cluster] == [295,298,299,300,301,302,305,308,309]
    assert all(r['polygon']=='ARTIGAS' and r['rights'] and not r['other_dept'] and
               not r['alternate'] and 75200<float(r['gap_m'])<75400 for r in cluster)
    assert len(set(r['rights'] for r in cluster)) == 9
    for t in cluster:
        assert any(x['topic'].startswith('CONCESION PARA EXPLOTAR') and x['key']==t['key']
                   for x in read('overlaps'))
    def near(t,r):
        return math.hypot(float(t['easting'])-float(r['easting']), float(t['northing'])-float(r['northing']))
    def shared(t,r,f):
        return ' / '.join(sorted((set(t['rights'].split(', ')) & set(r[f].split(', '))) - {''}))
    compare = []
    for t in samples:
        ordered = sorted(released+cluster, key=lambda v:(near(t,v),int(v['number'])))
        for rank,r in enumerate(ordered,1):
            same = shared(t,r,'rights')
            alt = shared(t,r,'alternate')
            if rank<=2 or same or alt:
                compare.append(dict(key=t['key'],candidate=r['key'],grid_m=f'{near(t,r):.2f}',rank=rank,
                                    status='Disputed' if r['hold'] else 'Mapped',shared=same,alternate=alt))
    table('compare',compare)
    assert [(r['candidate'],r['grid_m'],bool(r['shared'])) for r in compare if r['key']=='LC-07']==[
        ('UY-47','581.02',False),('UY-308','583.31',True)]
    assert any(t['key']=='LC-08' and t['candidate']=='UY-10' and t['alternate'] and not t['shared'] for t in compare)

    # All published core positions, including extra positions. Coarse buckets only
    # accelerate the 1 km screen. No basin, name or commodity is taken as identity.
    from disc import dist
    tiles = defaultdict(list)
    def put(row, x, y, index):
        if -60 < x < -50 and -37 < y < -25:
            tiles[math.floor(x*10),math.floor(y*10)].append((x,y,row[7],index,row[2]))
    for row in data['rows']:
        put(row,*row[:2],1)
    indexes = Counter()
    for i,x,y in data['extra']:
        indexes[i] += 1
        put(data['rows'][i],x,y,1+indexes[i])
    rows = []
    for r in released+[r for r in br if not r['hold']]:
        x,y = float(r['lon']),float(r['lat'])
        assert -59<x<-51 and -36<y<-26
        i,j = math.floor(x*10),math.floor(y*10)
        hits = []
        for u in range(i-1,i+2):
            for v in range(j-1,j+2):
                for a,b,k,idx,name in tiles[u,v]:
                    km=dist(x,y,a,b)
                    if km<=1:
                        hits.append((km,k,idx,name))
        for km,k,idx,name in sorted(hits) or [('','','','')]:
            rows.append(dict(key=r['key'],core=k,position=idx,km=km,name=name))
    table('core',rows)
    tally = []
    for cc,group in [('UY',cards),('BR',br)]:
        src = next(t for t in ref('country-coverage') if t['code']==cc)
        mapped = [t['key'] for t in group if not t['hold']]
        tally.append(dict(code=cc,inventory=src['public_records'],unplaced=src['unplaced_ids'],
            survey=len(group),mapped=len(mapped),held=len(group)-len(mapped),
            working=sum(t['evidence'] in ('Working described','Extraction described')for t in marked) if cc=='UY' else len(mapped),
            core_within_1km=len(set(t['key'] for t in rows if t['key'] in mapped and t['core']))))
    table('countries',tally)
    print(tally)


def build(data, original=False):
    if original:
        archives()
        survey()
        lab()
    studies()
    comparisons(data)
    d = {name:read(name) for name in
         'sources cards samples overlaps nearest compare core countries water inclusions brazil stages growth hydrogen'.split()}
    d['grid'] = [v for v in read('grid') if v['loo_west_deg']]
    d['plan'] = json.loads((root/'Vugg-Artigas-plan.json').read_bytes())
    assert len(d['grid']) == 9 and len(d['plan']['parcel']) == 8
    d['detail']=json.loads((root/'Vugg-Artigas-detail.json').read_bytes())
    assert len(d['detail'])==9 and len(read('rows'))==973
    read_rows=read('rows')
    for card in d['cards']:
        assert card['number'].isdigit()
        for i in card['rows'].split():
            assert read_rows[int(i)-1]['key']==card['key']
    assert len(d['water'])==120 and len(d['inclusions'])==8 and len(read('cells'))==544
    assert not any(row[7].startswith(('BRG-','LC-','UY-')) for row in data['rows'])
    assert sum(t['salt_test']=='Within' for t in d['stages'])==1
    assert all(t['temp_test']!='Within' or t['salt_test']!='Within' for t in d['stages'])
    for t in d['samples']:
        assert sum(r['key']==t['key'] for r in d['nearest'])==2
    emit('.json',(json.dumps(d,ensure_ascii=False,separators=(',',':'))+'\n').encode('utf8'))


def verify(data, records, manifest, original):
    build(data,original)
    assert hashes()==manifest['artigas_audits']
    assert all(t['core'] in records for t in read('core') if t['core'])


if __name__=='__main__':
    from disc import public_data
    build(public_data(),'--sources' in sys.argv)
