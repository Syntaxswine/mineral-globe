"""Orris & Chernoff (2002), OF 02-156. Local xls sheets, no network access.
Retain one review per numbered row including deposits that fail the mine screen.
"""
import csv, hashlib, json, re
from collections import Counter, defaultdict
from pathlib import Path
from functools import lru_cache

from inventory_inputs import INPUTS
import kukulbey

DIR='literature/phosphate/'
A=DIR+'OF02-156A.xls'
B=DIR+'OF02-156B.xls'
URL='https://pubs.usgs.gov/of/2002/0156/'
# Reviewed production figures / periods in N or O where M is empty or unknown.
ANNUAL={173,281,462,725,738}
CUMULATIVE={19,445,917,963,1002,1113,1117,1118,1212,1314,1317,1333,1339,1351,1356,1361,1496,1518,1543,1544}
ALIASES={'Burkina Faso (Upper Volta)':'Burkina Faso','Saudia Arabia':'Saudi Arabia',
         'Korea (South)':'Korea, South','Pacific Islands Trust Territory':'Northern Mariana Islands'}
# Places within the same named worked locality. None locates a mine portal.
LANDMARKS={
    # Cloud et al., Fig. 10, 160 dpi, crop x=420 y=0. Read NW bench by the
    # cliff, check 2011 geologic sheet independently at 133 dpi, x=2590 y=230.
    1544:(round(145+(49+(610-652)/(751-652))/60,4),round(15+(18-(292-192)/(296-192))/60,4),
          'Northern Saipan · approximate Bañadero bench, read from survey map'),
    # Gulbrandsen Fig. 1B at 115 dpi, full page. Locality 4, southern pit.
    1496:(round(-171-(6-(393-229)/(386-229))/60,4),round(-3-(8+(788-661)/(865-661))/60,4),
          'Enderbury · southern study pit, approximate survey map reference'),
    1522:(round(140+31/60+4.69/3600,5),round(9+45/60+46.50/3600,5),
          'Fais · estimated civil airfield position within the area described as mined')}
REVIEW={
    **dict.fromkeys([738,1317,1333,1339,1349,1350,1351,1361,1389,1390],'District, basin or province aggregate'),
    **dict.fromkeys([287,470,477,898,1048,1164,1294],'Cumulative field says None despite production label'),
    281:'Development and output both mentioned. Working unclear',
    1068:'Complex summary overlaps individual mine records',
    1177:'Failed exploitation in comments conflicts with status',
    1392:'Historical Yugoslavia label needs review',1393:'Historical Yugoslavia label needs review',
    1436:'Island position needs review',1492:'Island position needs review',1541:'Island position needs review'}
SOURCE='https://repository.geologyscience.ru/bitstream/handle/123456789/46909/Bees_06.pdf?isAllowed=y&sequence=1'
EBON='https://repository.si.edu/server/api/core/bitstreams/45d53cfd-b6d4-47b2-8198-27b3eb9ab33f/content'
@lru_cache(None)
def sha(name):
    return hashlib.sha256(Path(name).read_bytes()).hexdigest()

def readings():
    """Field observations and interpretations at their actual scale."""
    data=[]
    def cite(ids,area,locator,method,finding,limit,src,page='',other=''):
        local=not src.startswith('https:')
        f=DIR+src if local else ''
        url=INPUTS[f] if local else src
        data.append(dict(deposits=ids,scope=area,locator=locator,method=method,finding=finding,
                         limit=limit,url=url+('#page='+str(page) if page else ''),also=other,
                         verification='local source' if local else 'online text only',
                         file=f,sha256=sha(f) if f else ''))
    cite('1544','Saipan','Cloud et al. • PP 280-A p. 122, phosphate','Field geology and historical report',
         'Solution pits in limestone were worked on the Bañadero bench at 160–180 ft and at the foot of Magpi cliffs. The authors thought both depleted.',
         'The reported 88,000 metric tons applies to Saipan. Magpi has no separate point. The workbook latitude of 7° N misses Saipan.',
         'saipan.pdf',131)
    cite('1544','Saipan','PP 280-A Fig. 10 and USGS OF 2011-1234, northern sheet area','Map comparison',
         'Reference near the cliff foot on the northwest side of Bañadero. The later sheet shows this bench on land.',
         'Approximate area only. Neither map outlines individual pits. The generalized coastline cuts off this end of Saipan.',
         'saipan.pdf',137,INPUTS[DIR+'saipan11.pdf'])
    cite('1522','Fais','Beardsley • April 1999, airstrip passage','Field visit',
         'The airstrip was described within the phosphate excavation scar.',
         'Continuity of the exact landing strip alignment is unverified. The original inventory position plots offshore.',
         'fais-field.html')
    cite('1522','Fais','FSM Division of Civil Aviation • Fais, estimated Lat/Long','Airfield reference',
         '9°45′46.50″ N, 140°31′4.69″ E converted to decimal degrees.',
         'Approximate landmark within the reported working area. No claim of present mining or exact pit location.',
         'fais-fsm.html')
    cite('1518','Ebon','Hatheway • 1957, southern Marshall Islands, phosphate diggings','Field visit and oral history',
         'The author visited interior workings and estimated removal of over 50,000 tons of rock and soil.',
         'The compilation gives 31,000 t for 1940–42. Material, periods and units may differ. Keep the two reports separate.',
         EBON,7)
    cite('1496','Enderbury','Gulbrandsen • 1975, p. 410 Fig. 1B','Field map and textures',
         'Old excavations in the north and south expose carbonate replaced by phosphate, with phosphate also lining and filling cavities.',
         'Marker uses study locality 4. No specific shipment or dated excavation can be assigned to that pit. The simplified coastline misses the mapped pit.',
         'enderbury.pdf',36)
    cite('1496','Enderbury','Gulbrandsen • p. 413, locality 4','Pit sediment and phase interpretation',
         'Whitlockite dominates the sediment around guano. The author proposes eventual conversion to apatite. Variable solution chemistry could also change the proportions.',
         'Some apatite is in bone fragments. No definite order for brushite or monetite. This is solid material, with no inclusion chemistry.',
         'enderbury.pdf',39)
    data.append(dict(deposits='1070 1071 1075',scope='Kirovsk mine history',
                     locator='OF 02-156B • Sheet1 S1072, S1073 and S1077',method='Operator history in source comments',
                     finding='The register reports Kukisvumchorr and Yukspor combined into Kirovsk. Records 1070 and 1071 share an estimated location.',
                     limit='Keep the three records distinct. Output cannot be added across them.',
                     url=INPUTS[B],also='',verification='local source',file=B,sha256=sha(B)))
    gas='1069 1070 1071 1072 1073 1074 1075'
    def study(loc,method,note,caution,page=8):
        cite(gas,'Khibiny complex', 'Beeskow et al. • 2006, '+loc,method,note,caution,
             SOURCE,page,'https://doi.org/10.1016/j.lithos.2006.03.006')
    study('Fig. 2a and §4.2','Petrography',
          'Primary inclusions mark nepheline growth. Secondary planes cut them in healed fractures. Feldspar and eudialyte are also reported hosts.',
          'The study covers the intrusion. These observations are shared context for seven mine entries. Individual mine and sample links are unavailable.',5)
    study('§4.3, p. 8','Laser Raman • single phase',
          'Most single-phase inclusions show methane at 2911–2915 cm⁻¹. Minor ethane and propane peaks occur at 2954 and 2890 cm⁻¹ respectively.',
          'The lack of a hydrogen signal may reflect fluorescence. No concentrations or individual host assignments.')
    study('§4.3, p. 8','Laser Raman • two phases',
          'Broad liquid water band near 3400 cm⁻¹ and strong methane signals in bubbles.',
          'Gas from crushed rock and gas from boreholes are separate evidence. No individual sample key for these spectra.')
    study('§4.3, p. 8','Microthermometry • aqueous inclusions',
          'First ice melting about −70 to −40 °C, hydrohalite −38 to −17 °C and final ice −17 to −1.5 °C. The authors infer 5–20 wt% salt.',
          'Population ranges, with no per-inclusion pairing. Salt identity and NaCl-equivalent basis unspecified. No recipe inference.')
    return data

def column(row):
    n=int(row[0])
    if n in CUMULATIVE:return 'O'
    if n in ANNUAL:return 'N'
    flag=row[12].lower().strip()
    if '?' in flag and not (flag.endswith(', active?') or flag=='mined out (1999?)'):return ''
    if 'probable' in flag or 'prospect' in flag:return ''
    if re.match(r'^(active\b|past\b|producer|small |smll |very small|intermitt|many small|closed|exhausted|mined|mine not operating)',flag):return 'M'
    return ''

@lru_cache(None)
def units():
    import pyogrio, shapely as sh
    _,_,wkb,attr=pyogrio.raw.read('/vsizip/'+Path('ne-units.zip').resolve().as_posix(),columns=['ISO_A2_EH'])
    polygons=defaultdict(list)
    for k,g in zip(attr[0],sh.from_wkb(wkb)):
        polygons[k].append(g if g.is_valid else sh.make_valid(g))
    with open('literature/kukulbey/country-list.csv',encoding='utf-8-sig') as f:
        codes={r['Name']:r['Code'] for r in csv.DictReader(f)}|kukulbey.aliases
    return {name:polygons[code] for name,code in codes.items()}

def inside(country,x,y):
    import shapely as sh
    return any(sh.contains_xy(g,x,y) for g in units()[country])

def place(row,country):
    n=int(row[0])
    if not column(row):return 'No qualifying production evidence in M–O'
    if n in REVIEW:return REVIEW[n]
    if re.search('for (the )?town|population center|average of|centroid|administrative district',row[10],re.I):
        return 'Proxy locality or regional average'
    if not all(isinstance(t,float) for t in row[8:10]):return 'Missing numeric position'
    if n in LANDMARKS:return 'Survey landmark'
    if not inside(country,row[9],row[8]):return 'Outside generalized country interior'
    return 'Inventory point'

def register(put,table):
    import xlrd
    a,b=[xlrd.open_workbook(f).sheet_by_index(0) for f in [A,B]]
    assert a.nrows==b.nrows==1642 and a.ncols==18 and b.ncols==23
    assert b.row_values(0)[12:15]==['Production','Annual production','Cumulative production']
    assert sha(A).startswith('d985411e3d5abb9be272') and sha(B).startswith('4c797eb39bbf20fe0b5f2')
    assert b'phosphate mining scar' in Path(DIR+'fais-field.html').read_bytes()
    assert b"45'46.50" in Path(DIR+'fais-fsm.html').read_bytes()
    assert json.loads(Path(DIR+'bees06.json').read_bytes())['message']['DOI']=='10.1016/j.lithos.2006.03.006'
    records=[];placed=defaultdict(list)
    for i in range(2,b.nrows):
        row=b.row_values(i)
        rock=a.row_values(i)
        assert row[:6]==rock[:6]
        if i+1 in (1407,1408,1409,1410,1411):
            assert row[0]==('Guano/Guano-Related' if i==1410 else '')
            continue
        n=int(row[0])
        assert n==len(records)+1
        country=ALIASES.get(row[1],row[1])
        decision=place(row,country)
        code=f'PH-{n}' if decision in ('Inventory point','Survey landmark') else ''
        x,y,loc=LANDMARKS.get(n,(row[9],row[8],'Approximate deposit position from USGS. May cover multiple workings.'))
        note=dict(deposit=n,sheet_row=i+1,country=row[1],area=row[2],district=row[3],region=row[4],
                  name=row[5],commodities=row[6],source_lat=row[8],source_lon=row[9],location_note=row[10],
                  status=row[12],annual=row[13],cumulative=row[14],method=row[15],comments=row[18],
                  location_refs=row[19],references=row[20],masmils=row[21],mrds=row[22],deposit_type=rock[6],
                  phosphorite=rock[7],minerals=rock[13],evidence_column=column(row),decision=decision,
                  site=code,map_country=country if code else '',longitude=x if code else '',latitude=y if code else '',
                  placement=loc if code else '',same_point='',geology_sha256=sha(A),economics_sha256=sha(B))
        records.append(note)
        if code:placed[x,y].append(note)
    for (x,y),matches in placed.items():
        for note in matches:
            n=note['deposit'];code=note['site']
            note['same_point']=' '.join(t['site'] for t in matches if t!=note)
            commodity={934:'Fluorine',961:'Niobium',965:'Iron'}.get(n,
                'Phosphate' if note['commodities'].strip()=='P' or re.search('phosphate|apatite|P2O5',str(note['annual'])+' '+str(note['cumulative']),re.I) else '')
            name={1544:'Saipan · Bañadero area',1496:'Enderbury Island · study pit',1522:'Fais Island · workings area'}.get(n,note['name'] or note['region'])
            put(code,'PH',x,y,note['map_country'],note['area'],name,
                note['status'] if note['evidence_column']=='M' else 'Historical output reported',
                commodity,'',{'U':'Underground','S':'Surface'}.get(note['method'],''),URL,note['commodities'],
                file=B,sourceRow=note['sheet_row'],aliases=note['region']+' '+note['name'],
                position=note['placement'],locator=f"USGS OF 02-156 A/B · deposit {n} · Sheet1 row {note['sheet_row']}",
                phosphate={k:v for k,v in note.items() if v!='' and not k.endswith('sha256')})
    assert len(records)==1635 and sum(map(len,placed.values()))==229
    table('Vugg-phosphate.csv',records)
    table('Vugg-phosphate-studies.csv',readings())


def crosswalk(mapped,table):
    """Match supplier identifiers before interpreting position or mining status."""
    import io, zipfile, math
    idx=defaultdict(list)
    path=Path('../../Vugg-phosphate.csv')
    with path.open(encoding='utf-8-sig',newline='') as fp:
        for r in csv.DictReader(fp):
            for k,f in [('mrds','mrds_id'),('masmils','mas_id')]:
                for raw in re.split('[,; ]+',r[k].strip()):
                    if raw:idx[f,normal(f,raw)].append((r,raw))
    hits=defaultdict(list)
    with zipfile.ZipFile('mrds.zip') as z:
        f=io.TextIOWrapper(z.open('mrds.csv'),encoding='latin1',newline='')
        for i,r in enumerate(csv.DictReader(f),2):
            for key in ('mrds_id','mas_id'):
                if not r[key]:continue
                token=(key,normal(key,r[key]))
                if token in idx and token[1]:hits[token].append((i,r))
    links=[]
    for (key,t),refs in idx.items():
        for p,raw in refs:
            for line,r in hits[key,t] or [('',{})]:
                distance=''
                if line and p['source_lat'] and re.fullmatch(r'-?\d+(\.\d+)?',p['source_lat']):
                    a,b,x,y=map(math.radians,map(float,(p['source_lat'],p['source_lon'],r['latitude'],r['longitude'])))
                    h=math.sin((a-x)/2)**2+math.cos(a)*math.cos(x)*math.sin((b-y)/2)**2
                    distance=round(12742*math.asin(math.sqrt(min(1,h))),2)
                links.append(dict(deposit=p['deposit'],site=p['site'],workbook_row=p['sheet_row'],
                  workbook_name=p['name'] or p['region'],column='V' if key=='mas_id' else 'W',token=raw,
                  field=key,mrds_record=line,identifier=r.get(key,''),dep_id=r.get('dep_id',''),
                  mrds_name=r.get('site_name',''),country=r.get('country',''),status=r.get('dev_stat',''),
                  listed=r.get('commod1',''),latitude=r.get('latitude',''),longitude=r.get('longitude',''),
                  raw_km=distance,public_mrds='yes' if r.get('dep_id') in mapped else 'no',
                  decision='identifier only' if line else 'unmatched' if t else 'malformed or uncertain token',
                  url=r.get('url','')))
    table('Vugg-phosphate-links.csv',links)
    return links

def normal(field,t):
    # Excel stores some MAS numbers as floats, which can drop a leading zero.
    if field=='mas_id':
        return t.removesuffix('.0').lstrip('0') if re.fullmatch(r'\d+(\.0)?',t) else ''
    return t if re.fullmatch('[A-Z0-9]{6,8}',t) else ''
