"""WoCQI sample evidence and Soviet archive cross-checks. No inferred portals."""
import csv, json, hashlib, math, re, subprocess
from collections import defaultdict, Counter
from pathlib import Path

import xlrd
import phosphate
from inventory_inputs import INPUTS

ROOT='literature/coal/'
MAIN='WoCQI_v1_1.xls'
ADD='WoCQI_ADD_v1.xls'
SHEETS=[(MAIN,'WoCQI-version 1'),(ADD,'POST-1990 related data'),(ADD,'PRE-1990')]
ALIASES={'DPR Korea':'Korea, North','Republic of Korea':'Korea, South','Slovak Republic':'Slovakia'}
COLUMNS='A B C D E F G H I J K L M N O P Q R S T U V W X Y AB AC AD AK AQ AU AV AW CR BZ CE CO CX CZ DK'.split()
KEYS=('country field field2 type process lithology thickness_m depth_m lon lat accuracy province district city town '
      'basin mine kind operator system series stage formation member rank job lab_id lab_date ash sulfur sulfate_s '
      'pyritic_s organic_s hg_ppm fe_pct as_ppm cu_ppm pb_ppm sb_ppm zn_ppm').split()
# Read source labels literally, including lab qualifiers. Missing and withheld are different.
def column(s):
    n=0
    for c in s:n=26*n+ord(c)-64
    return n-1

def sha(b):
    return hashlib.sha256(b).hexdigest()

def text(value):
    if isinstance(value,float) and value.is_integer():return str(int(value))
    return str(value).strip()

def rows():
    for k,(f,title) in enumerate(SHEETS):
        book=xlrd.open_workbook(ROOT+f)
        s=book.sheet_by_name(title)
        assert s.ncols==116 and s.nrows==[1582,265,176][k]
        assert s.cell_value(1,16)=='COAL MINE PER SUBMITTER' and 'Hg IN PPM' in s.cell_value(1,95)
        for i in range(2,s.nrows):
            raw=s.row_values(i)
            a={key:text(raw[column(col)]) for key,col in zip(KEYS,COLUMNS,strict=True)}
            if s.cell_type(i,29)==xlrd.XL_CELL_DATE:
                a['lab_date']=xlrd.xldate_as_datetime(raw[29],book.datemode).date().isoformat()
            code='MAP'[k]+str(i+1)  # Main, Addendum after 1990, Pre-1990
            a.update(key=code,file=ROOT+f,sheet=title,row=i+1,site='',paired='',decision='',
                     comment=raw[25].strip() if a['country'] in ('Ukraine','Norway','Antarctica') or a['mine'] in ('Sharda','Kal-e-Shur','Choremi') else '',
                     row_sha256=sha(json.dumps(raw,ensure_ascii=False,separators=(',',':')).encode()))
            yield a

def km(a,b):
    x,y,u,v=map(math.radians,map(float,[a['lon'],a['lat'],b['lon'],b['lat']]))
    return 12742*math.asin(math.sqrt(math.sin((y-v)/2)**2+math.cos(y)*math.cos(v)*math.sin((x-u)/2)**2))

def label(a):
    if a['country']=='Norway' and a['mine'] in ('Svea Nord','Mine No. 7, Longyearbyen'):
        return 'Svalbard and Jan Mayen'
    return ALIASES.get(a['country'],a['country'])

def screen(a):
    if a['mine']=='n.d.':
        if a['country']=='Antarctica':return 'Prince Charles Mountains outcrop. No mine.'
        return 'No submitted mine name'
    if a['mine'].startswith('Outcrop'):return 'Outcrop'
    if a['mine'] in {'Global Minerals','Nigerian Coal Corp.','National Steel','PNOC-TOMC','Panian?','6,13th'}:
        return 'Operator-like or ambiguous mine label'
    if a['country']=='Korea':return 'Country label does not distinguish the two Koreas'
    if a['mine']=='Kal-e-Shur':return 'Exploratory trench'
    if a['mine']=='Choremi':return 'Check power plant versus mine location'
    if a['mine']=='Nikitovka':return 'Four Hg mine byproduct samples span over 100 km'
    if a['mine'] in {'October Revolution','Artema'}:return 'Check northern Donbas position against original working plan'
    if a['country']=='Norway':return 'Shared Svalbard sample position. Compare separate NPI mine references.'
    if a['mine']=='Ellington':return 'Offshore points and inland spread require mine plan'
    if a['mine']=='Sharyngol':return 'Same name in two distant Mongolian fields'
    if a['accuracy'].startswith('>') or a['accuracy']=='center of basin':return 'Over 10 km or basin centre'
    if not phosphate.inside(label(a),float(a['lon']),float(a['lat'])):return 'Outside labelled map unit'
    return ''

def classify(samples):
    groups=defaultdict(list)
    for a in samples:
        a['decision']=screen(a)
        if a['decision']:continue
        key=(label(a),a['mine'],a['province'],a['basin'] if a['country']=='China' else '')
        groups[key].append(a)
    for group in groups.values():
        span=max(km(a,b) for a in group for b in group)
        if span>15:
            for a in group:a['decision']='Same label and context span over 15 km'
            continue
        yield group,span

def match(samples):
    # IDs alone repeat. The secondary workbook flags some results as available in the first.
    hits=defaultdict(list)
    for a in samples:
        if 'n.d.' not in (a['job'],a['lab_id'],a['field']):
            hits[tuple(a[k] for k in ('country','job','lab_id','field'))].append(a)
    for group in hits.values():
        if len(group)==2 and {a['key'][0] for a in group}=={'M','A'}:
            a,b=group
            a['paired'],b['paired']=b['key'],a['key']

def join(samples):
    match(samples)
    positions=Counter()
    groups=list(classify(samples))
    for batch,span in groups:
        a=batch[0]
        site='WQC-'+str({'M':0,'A':2000,'P':3000}[a['key'][0]]+a['row'])
        positions[a['lon'],a['lat']]+=1
        for b in batch:
            b.update(site=site,decision='Display sample group')
    return groups,positions

def archive():
    src=ROOT+'coal_pt.gen'
    lines=Path(src).read_text().splitlines()
    assert len(lines)==181 and lines[-1]=='END'
    with open(ROOT+'coal_pt.csv') as f:attributes=list(csv.reader(f))
    for i,(line,row) in enumerate(zip(lines[:-1],attributes,strict=True),1):
        no,x,y=line.split()
        assert row[2]==no==str(i)
        yield dict(ordinal=no,coalkey=row[-1],longitude=x,latitude=y,datum='Pulkovo 1942',
                   resolution='1 degree in metadata',file=src,source=INPUTS[src],
                   decision='Unlinked coal-quality location. Obtain general.dbf before testing mine identity.')

def ukrainian():
    # Printed spaces are cells. An em dash here denotes an empty cell, never a zero.
    lines=[
        ('Mykytivka','Quartz','79,9 9,0 47,9 8,3 36,8 7,0 —'),
        ('','Quartz','73,7 9,0 14,9 3,0 76,1 6,0 —'),
        ('Sloviansk','Quartz','— 62,9 26,4 9,45 — — 1,6'),
        ('','Quartz','— 70,35 15,6 7,8 — — 6,25'),
        ('','Fluorite','— 40,93 25,2 — 33,6 1,2 —'),
        ('','Fluorite','— 48,4 20,2 — 30,3 1,1 —'),
        ('Mykytivka','Quartz','85,80 1,64 12,15 —'),
        ('Sloviansk','Quartz','46,3% 38,9% 11,9% 0,1%'),
        ('','Calcite','54,0% 34,3% 10,3% —'),
        ('','Fluorite','50,01 10,34 21,09 —')]
    f=ROOT+'kharkiv.pdf'
    for n,(place,host,values) in enumerate(lines):
        if place:area=place
        t=1+(n>=6)
        keys='HCO3 Cl Ca Mg Na K SO4' if t==1 else 'CO2 CH4 N2 C2H6'
        for col,(key,v) in enumerate(zip(keys.split(),values.split(),strict=True),3):
            yield dict(key=f'UA{t}-{n+1 if t==1 else n-5}',pdf_page=71+t,table=t,row=n+1 if t==1 else n-5,
                       column=col,field_printed=place,field_context=area,host=host,
                       phase='solution' if t==1 else 'gas',component=key,printed='' if v=='—' else v,
                       unit=('table %' if t==1 else 'cell %' if '%' in v else 'not stated'),
                       file=f,source=INPUTS[f]+'#page='+str(71+t),sha256=sha(Path(f).read_bytes()))

def history():
    # Only a searchable caption for Fig. 69. No photographed section, duration or within-phase order.
    for i,phase in enumerate(['Arsenopyrite','Quartz and arsenopyrite','Coarse stibnite and carbonate',
                              'Stibnite with cinnabar in medium to coarse aggregates',
                              'Fine veinlets and felted aggregates with kaolin, stibnite and cinnabar'],1):
        yield dict(order=i,assemblage=phase,locality='Nikitovka, Donbas',locator='S. A. Yushko (1949), Fig. 69 caption',
                   basis='Caption transcription only. Sequence provisional pending scan. No sample crosswalk.',
                   url='https://djvu.online/file/FRdKr6H5wKQvS')

def svalbard(samples):
    with open('../../Vugg-Arctic.csv',encoding='utf-8-sig') as f:
        records={a['site']:a for a in csv.DictReader(f)}
    for a in samples:
        if a['country']!='Norway':continue
        ref='NPI-37' if a['mine']=='Mine No. 7, Longyearbyen' else 'NPI-92'
        b=records[ref]
        offset=km(a,dict(lon=b['longitude'],lat=b['latitude']))
        yield dict(sample=a['key'],mine=a['mine'],accuracy=a['accuracy'],source_lon=a['lon'],source_lat=a['lat'],
                   reference=ref,name=b['name'],npi_lon=b['longitude'],npi_lat=b['latitude'],
                   offset_km=round(offset,3),credit=b['credit'],url=b['url'],
                   decision='Compare names only. A mine marker is not a sample point.')

def register(put,table):
    samples=list(rows())
    groups,counts=join(samples)
    assert len(groups)==539 and len(samples)==2017
    for batch,span in groups:
        a=batch[0]
        area=', '.join(dict.fromkeys(a[k] for k in ['province','district','city','basin'] if a[k]!='n.d.'))
        method=', '.join(dict.fromkeys(z['kind'] for z in batch if z['kind']!='n.d.'))
        loc=a['sheet']+' · Q'+str(a['row'])+' · see sample register for all rows'
        put(a['site'],'WQC',float(a['lon']),float(a['lat']),label(a),area,a['mine'],'Historical sample group',
            'Coal','',method,INPUTS[a['file']],'Coal mine field',file=a['file'],locator=loc,
            position='First eligible sample location. Mine extent, portal and production unknown.',
            accuracy=a['accuracy'],references='USGS Open-File Report 2010–1196 · WoCQI and addendum',
            wqc=dict(keys=[z['key'] for z in batch],span=round(span,3),shared=counts[a['lon'],a['lat']]))
    fluids=list(ukrainian())
    growth=list(history())
    pairs=list(svalbard(samples))
    for name,items in [('Coal-samples',samples),('Coal-archive',list(archive())),('Coal-Svalbard',pairs),
                       ('Donbas-cells',fluids),('Donbas-growth',growth)]:table('Vugg-'+name+'.csv',items)
    # Full row hashes live in the CSV. Supply a compact positional matrix for the offline viewer.
    keys=[k for k in samples[0] if k!='row_sha256']
    return dict(keys=keys,values=[[a[k] for k in keys] for a in samples],fields=dict(zip(KEYS,COLUMNS)),
                urls={k:v for k,v in INPUTS.items() if k.startswith(ROOT)},fluids=fluids,growth=growth,svalbard=pairs)
