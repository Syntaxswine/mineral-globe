"""Aruba. Preserve individual map marks independently of the earlier survey."""
import csv
import hashlib
import json
import math
import zipfile
from pathlib import Path
from inventory_inputs import INPUTS

ROOT=Path('literature/aruba')
# Greenwich west and north edges, in arcseconds. Scan corners NW NE SE SW.
FRAMES={
    2:(70*3600+260,12*3600+2220,[(350,304),(5015,313),(5012,5050),(347,5041)]),
    3:(70*3600,12*3600+2220,[(372,315),(5087,298),(5101,5065),(386,5077)]),
    5:(70*3600,12*3600+1960,[(358,348),(5042,350),(5029,5077),(357,5080)]),
    8:(70*3600-260,12*3600+1700,[(406,327),(5108,330),(5099,5059),(412,5055)])}

def project(sheet,x,y):
    west,north,((a,b),(c,d),(e,f),(g,h))=FRAMES[sheet]
    # Invert bilinear interpolation of the neatline. No local control fit.
    u=v=.5
    for _ in range(8):
        u=(x-a-(g-a)*v)/((c-a)*(1-v)+(e-g)*v)
        v=(y-b-(d-b)*u)/((h-b)*(1-u)+(f-d)*u)
    assert 0<u<1 and 0<v<1
    return round((u*260-west)/3600,6),round((north-v*260)/3600,6)
CONTROLS=[
    (2,3211,1723,3577203,'Seroe Grandi'),(2,3010,2050,3577068,'Seroe Tres Kabees'),
    (2,3484,3238,3577287,'Alto Vista 71.3'),
    (3,618,4515,3577206,'Seroe Gerard'),(3,443,4801,3577139,'Seroe Plat 7'),
    (5,1083,1488,3577141,'Seroe Pita'),(5,2065,2807,3577066,'Urataka'),
    (5,1939,2252,3577234,'Seroe Compa'),(5,3823,4166,3577194,'Jamanota 12'),
    (5,2542,1410,3577100,'Santa Lucia 14'),
    (5,3405,3048,3577267,'Seroe Boonchi'),
    (8,3830,3865,12036177,'Vuur-toren'),(3,1532,4555,10280574,'Goudsmelterij')]


def controls():
    from statistics import median
    with zipfile.ZipFile('literature/nea/gn-AW.zip') as z:
        gn={int(r[0]):r for r in csv.reader(z.read('AW.txt').decode().splitlines(),delimiter='\t')}
    points=[]
    for sheet,x,y,key,label in CONTROLS:
        _,name,_,_,lat,lon,*_=gn[key]
        a,b=project(sheet,x,y)
        points.append(dict(sheet=sheet,x=x,y=y,label=label,geonames=key,reference=name,
                           lon=float(lon),lat=float(lat),grid_lon=a,grid_lat=b,
                           delta_lon=round(float(lon)-a,6),delta_lat=round(float(lat)-b,6),
                           role='Held out' if key in (12036177,10280574) else 'Hill',
                           url=f'https://www.geonames.org/{key}/'))
    def shift(skip=None):
        return [median(p[k] for p in points if p['role']=='Hill' and p!=skip)
                for k in ['delta_lon','delta_lat']]
    for p in points:
        dx,dy=shift(p)
        def metres(dx,dy):
            return round(math.hypot(108700*dx,110600*dy))
        p.update(raw_m=metres(p['delta_lon'],p['delta_lat']),
                 test_m=metres(p['delta_lon']-dx,p['delta_lat']-dy))
    return points,shift()

# Survey number comparisons are toponymic leads. Each locality label is a description.
MARKS=[
 (2,2334,1442,'Tibusji','gold','5'),
 (2,2335,1796,'South of Tibusji · north mark','gold',''),
 (2,2297,1911,'South of Tibusji · south mark','gold',''),
 (2,3192,1920,'Seroe Grandi','gold','19-21'),
 (2,3653,3454,'North of Labega','tools',''),
 (2,4386,4246,'Calabas','tools','34-35'),
 (3,607,4479,'Seroe Gerard','gold',''),
 (3,723,4788,'Seroe Cristal · north','shared','49-50'),
 (3,659,4841,'Seroe Cristal · west','shared','49-50'),
 (3,753,4881,'Seroe Cristal · south','shared','49-50'),
 (3,1370,4853,'Kadoesji · north','shared','63-66'),
 (3,1481,4862,'Kadoesji · east','shared','63-66'),
 (3,1330,4914,'Kadoesji · south','shared','63-66'),
 (5,502,1054,'Tamarijn','tools',''),
 (5,1460,1132,'West of Ajo','tools','84'),
 (5,2490,1313,'Santa Lucia','tools','87'),
 (5,1223,2406,'Santa Cruz','tools',''),
 (5,1911,2794,'Urataka','tools','81'),
 (5,3085,3028,'North of San Fuego','tools','136-137'),
 (5,3405,2996,'Seroe Boonchi','tools',''),
 (5,3521,4904,'West of Seroe Kawara','tools',''),
 (8,3340,3130,'Bank Jerôme','phosphate',''),
 (8,3760,3810,'Seroe Colorado','phosphate','157-158')]
CLASSES={'gold':('Gold','Goudmijn','One symbol with its own gold label'),
         'shared':('','Goudmijn','Three symbols share one gold label. Individual material uncertain.'),
         'tools':('','','Crossed tools only. Mining inferred by symbol comparison.'),
         'phosphate':('Phosphate','Phosphaat ontginning','Extraction label centre. Boundary and pit unknown.')}
CONTEXT={4:'Seroe Mosquita is nearby. The district clue cannot pick one of three veins.',
         23:'Geographic comparison only. The 1872 account describes intersecting veins, not phosphate extraction.'}

def marks(offset):
    import phosphate
    for i,(sheet,x,y,name,kind,lead) in enumerate(MARKS,1):
        a,b=project(sheet,x,y)
        lon,lat=round(a+offset[0],6),round(b+offset[1],6)
        file=f'literature/aruba/sheet{sheet}.jpg'
        primary,label,reading=CLASSES[kind]
        if i==22:label+=' Bank Jerôme'
        west,north,frame=FRAMES[sheet]
        yield dict(site=f'AWM-{i}',sheet=sheet,x=x,y=y,name=name,kind=kind,lettering=label,
                   commodity=primary,reading=reading,compare=lead,warning=CONTEXT.get(i,''),
                   grid_lon=a,grid_lat=b,shift_lon=offset[0],shift_lat=offset[1],
                   lon=lon,lat=lat,interior='yes' if phosphate.inside('Aruba',lon,lat) else 'no',
                   nw_ne_se_sw=json.dumps(frame),west_arcsec=west,north_arcsec=north,
                   file=file,url=INPUTS[file])

def sources():
    for key,assets in [('bna1872',['gold1872.jpg']),('bna1872book',['report1872.pdf','report1872.txt']),
                       ('w0',[f'sheet{i}.jpg' for i in range(9)])]:
        desc=json.loads((ROOT/(key+'.json')).read_bytes())
        meta={item['name']:item for item in desc['files']}
        for asset in assets:
            item=meta[url(asset).split('/')[-1]]
            raw=(ROOT/asset).read_bytes()
            assert len(raw)==int(item['size'])
            for digest in ('md5','sha1'):
                assert hashlib.new(digest,raw).hexdigest()==item[digest]

def build():
    sources()
    points,delta=controls()
    sites=list(marks(delta))
    lots=list(assays())
    assert len(lots)==35 and len(sites)==23
    return dict(marks=sites,controls=points,survey=list(survey()),lots=lots,shipments=list(shipments(lots)))

def register(put,table):
    data=build()
    for name,items in data.items():
        table('Vugg-Aruba-'+name+'.csv',items)
    for r in data['marks']:
        loc=f"Blad {r['sheet']} · pixel {r['x']}, {r['y']} from upper left"
        title=r['name']+' · '+{'gold':'Goudmijn','phosphate':'Phosphaat ontginning'}.get(r['kind'],'crossed tools')
        put(r['site'],'AWM',r['lon'],r['lat'],'Aruba','1912 · '+r['name'],title,'Historical map mark',
            r['commodity'],'','',r['url'],r['reading'],file=r['file'],locator=loc,
            position='Approximate historical reference. Shift estimated from 11 hills. Exact working unresolved.',
            references='Werbata–Jonckheer · Biblioteca Nacional Aruba · 1912',aw=r['site'])
    return data

# Separate the section's numbering from the list of districts on p. 19.
# Each line is PDF page, inclusive OCR line reference and one or more normalized headings.
# The letter describes the evidence *within this passage*, never current site status.
DISTRICTS={1:'West Point',19:'Mosquito',27:'North Church',31:'La Playa',34:'Calabasa',
           42:'Paradero',61:'Hooiberg',63:'Bushiribana',81:'Urataka',85:'Warawara',
           87:'Daimari',130:'Sombrero',136:'Cien Fuegos',148:'Yamanota',151:'La Fontaine',157:'Serro Colorado'}
READING={'c':'Excavation described','w':'Work reported','n':'No work reported by Taylor',
         'g':'Group account','u':'Work unresolved','b':'Branch only'}
INDEX="""19 1068 g Capriles|Von Long|Dicco|Comeyaya|Tabushi|Cigarro|Henriquez|Codicia|Klashi|Klashi Eman|Bazaine|Campesino|Carcalito 1|Carcalito 2|Carcalito 3
21 1197 c Huevo
22 1216 c Adicurari I
22 1233 c Adicurari II
22 1248 c Mosquito
23 1277 c Taylor (Mosquito II)
23 1307 c Shaffenburg (Mosquito III)
24 1338 c Bruin
24 1354 u Vanderbiest
24 1370 n De Vere
24 1381 c Pozo del Norte
25 1400 c Hubel
25 1420 c Casa Blanca
25 1449 n Tony (Casa Blanca II)
26 1469 u Pontoon
26 1483 u Delfina
26 1499 n Tankelander
27 1522 n Meme
27 1539 u King Cotton
27 1562 c Calabasa
28 1606 c North Calabasa
29 1644 n Bates|Lloyd|Anita|Lyon
29 1656 u Yanchi
29 1675 n Oduber
30 1700 n Paradero
30 1729 n South Paradero
30 1745 n Jupiter
31 1761 n Martin
31 1777 w Nuna
31 1794 u Henry
31 1801 n Matadero
32 1826 c Crystal
32 1854 w Rule (Crystal II)
32 1873 c Isola
33 1897 c Goldstein
33 1924 w Tropial
34 1948 n Bluemont
34 1965 c Barnashi
34 1980 c Shamy
34 1998 n John Eman
35 2019 u Hermita
35 2035 u Shiribana
35 2048 n Grant
35 2067 c Hernandez
36 2095 u West Hernandez
36 2111 c Kadushi
37 2167 c Bushiribana
38 2208 c North Bushiribana
38 2230 c Lampe
39 2252 n Sampson|No Name|Galgo|Maria|Tasmanian
39 2267 n Little Ikey
39 2277 c Serro Hacha
39 2298 n Matividiri
40 2328 c Matibin
40 2337 n Carribean
40 2351 u Gato
40 2366 u Peters
41 2381 u Tras Muralla
41 2399 c Corobodi
41 2422 c Urataka
42 2461 c Chaboruri
42 2483 b Werleman
43 2511 c Aijo
43 2531 u Warawara
43 2540 w Balashi Copper Mines
44 2563 c Santa Lucia
44 2584 c Evertsz
44 2604 c Jean Croes
45 2623 c Gravenhorst
45 2648 c Dochi
45 2669 c Jeromchi|Curacoa|Aruba|Bonaire
46 2695 c Andekuri
46 2708 c Banana|Periquito|Cota
46 2725 c Cudakari
47 2752 c Cudakari II
47 2760 c Cudakari III
47 2776 w Cudakari IV
48 2797 c La Vigila
48 2814 c Caliente 1|Caliente 2|Caliente 3|Caliente 4|Caliente 5
48 2829 u Coco
49 2854 n Cachapa I|Cachapa II|Cachapa III|Cachapa IV
49 2872 w Hormiga I|Hormiga II|Hormiga III|Hormiga IV|Hormiga V|Hormiga VI|Hormiga VII
49 2894 c Hormiga VIII
50 2920 w Pishot
50 2930 w Espanago|Bartol|Davidson
50 2947 u Nord Kap I
50 2967 n Nord Kap II
51 2982 c Nord Kap III
51 2998 c Sombrero
52 3060 c North Sombrero
53 3094 w Simon
53 3113 u Manasa
53 3134 c Picaron
54 3169 c Burro Muerto
54 3189 c Cien Fuegos
55 3219 w South Cien Fuegos
55 3237 n Pozo del Rey
55 3248 u Fort George
55 3275 c Serro Blanco
56 3321 u West Serro Blanco
56 3338 n Ricketts
57 3357 n Tucker
57 3368 c Mira La Mar
58 3411 u Schonberg|Serro Puerco|Espanol
58 3433 n Arikok II|Arikok III
58 3453 n Yamanota
59 3463 g Dos Playas I|Dos Playas II
59 3478 g Dwars|Paga Arina|La Fontaine|Prince
59 3489 g Serro Colorado I|Serro Colorado II"""
NOTES={
    5:'p. 21 · Taylor relays a depth of 62 ft at abandonment. The water problem on p. 20 concerns the group.',
    23:'The author discounts the scale of work without ruling it out.',
    32:'Heading visible on p. 27 but absent from OCR. Panning and shipped samples can coexist with an unworked vein.',
    34:'pp. 27–28 · Several cuts and shafts including a 45 ft shaft. Compare the separate 47 ft shaft to the north.',
    35:'p. 28 · Three open cuts and a 47 ft shaft. The distance to the parallel vein is given as about 60 ft.',
    47:'Heading visible on p. 31 but absent from OCR.',
    49:'p. 32 · Four small cuts on one vein. The next vein has two openings. Three later map symbols cannot apportion them.',
    50:'p. 32 · Two openings about 400 ft apart. Separate from Crystal in the report.',
    63:'pp. 36–37 · Quartz with visible gold, iron pyrites and copper carbonate. Two shafts, one flooded and one still being sunk. No mineral order stated.',
    64:'pp. 37–38 · Large cut partly flooded and collapsed. Taylor reports a 54 ft shaft. The later smelter ruins are a different feature.',
    65:'p. 38 · Shaft still being sunk at 32 ft. The 92 ft cut held debris.',
    66:'p. 38 · Water in a shaft at the intersection with Bushiribana. The crossing alone gives no relative mineral age.',
    79:'Taylor questions continuity with the working attributed to Rule.',
    81:'p. 42 · Up to ten cuts over 1,643 ft. A single map symbol cannot resolve them.',
    83:'p. 43 · Two cuts on the north branch. Taylor distinguishes the main vein.',
    86:'p. 43 · Worked copper deposits with carbonate and sulphide described. No quantified production.',
    87:'p. 44 · A 29 ft cut. The survey does not establish what the certificate means by Santa Lucia No. 4.',
    104:'p. 48 · Copper yield is reported secondhand. Taylor saw little copper amid collapsed openings.',
    130:'p. 51 · Four large cuts, two vertical shafts and other workings. The deepest point is 150 ft along dip, about 60 ft vertically.',
    134:'p. 53 · Three shafts, one 43 ft deep.',
    136:'p. 54 · Open cuts along 600 ft. The longest cited here is 236 ft.',
    144:'p. 57 · Four small cuts and a 20 ft shaft.',
    151:'p. 59 · A collapsed cut and an unsuccessful pan on I only.',
    152:'No separate excavation assigned to II in this joint description.'}

def url(name):
    return INPUTS[str(ROOT/name).replace(chr(92),'/')]

def survey():
    lines=(ROOT/'report1872.txt').read_text(encoding='utf8').splitlines()
    groups=[s.split(' ',3) for s in INDEX.splitlines()]
    number=0
    for i,(page,start,status,names) in enumerate(groups):
        start=int(start)
        end=int(groups[i+1][1])-1 if i+1<len(groups) else 3497
        block='\n'.join(lines[start-1:end])
        first=number+1
        labels=names.split('|')
        for name in labels:
            number+=1
            note=NOTES.get(number,'')
            if number==5 or number==151:status_here='c'
            else:status_here=status
            if number in (157,158):note='One shared flooded shaft at the crossing. No identification with the later phosphate workings.'
            if 92<=number<=95:note='pp. 45–46 · Copper workings. Each cut contained water or waste.'
            if 115<=number<=121:note='Taylor suspects earlier copper work. Only II is assigned the shipment of 20 bags here.'
            district=DISTRICTS[max(k for k in DISTRICTS if k<=number)]
            yield dict(number=number,name=name,district=district,page=int(page),
                       passage=str(first) if len(labels)==1 else f'{first}–{first+len(labels)-1}',
                       evidence=READING[status_here],note=note,ocr_lines=f'{start}–{end}',
                       ocr_sha256=hashlib.sha256(block.encode()).hexdigest(),
                       url=url('report1872.pdf')+'#page='+page)
    assert number==158

# Printed p. 70, PDF 72. Preserve blank weights separately from explicit zeros.
# The following name comparisons are research leads only.
LOTS="""A 10 - 11 - 84 Aijo
D 170 - 11 - 84 Aijo
E 10 - 5 - 147 Espanol
G 10 1 1 0 52 Goldstein
M 6 - 19 12 70 Maria
N 6 - 16 12 46 Nunas
O 20 - 3 6 115-122 Ormiga
R 10 - 3 6 142 Ricketts
S 30 2 6 0 130 Sombrero
SXX 2 6 10 - 130 Sombrero (selected ore)
T 160 - 8 - 20 Taylor
U 84 - 9 12 81 Urataka
W 10 - 11 - 83 Werleman
BM 10 - 8 - 135 Burrico Muerto
BN 6 - 19 12 65 North Bushirabana
BZ 10 2 12 12 64 Bushirabana
CB 10 2 2 12 27 Casa Blanco
CN 20 - 3 6 35 North Calabassa
JE 10 - 15 - 57 John Eman
KL 10 - 5 - 49 Serro Crystal
MD 10 - 3 6 48 Matadero
ML 160 1 19 12 144 Mira La Mar
MM 10 - 3 6 32 Meme
NK 10 - 3 6 127-129 Nord Kap
PA 20 - 3 6 42 Paradera
RU 10 - 16 12 50 Rule
SB 160 - 2 - 140 Serro Blanco
SFF 10 - 15 - 21 Shaffenburg
SH 10 - 6 12 145 Schonberg
SL 10 - 15 - 87 Santa Lucia
SL4 10 - 13 - - Santa Lucia No. 4
SV 10 - 16 12 132 Simon
TL 10 - 5 - 31 Tankelander
TR 10 1 19 12 79 Tras Muralla
WSB 80 - 5 - 141 West Serro Blanco"""
BAGS={'S,SXX':(130,52,3050,32),'A,D':(84,43,2525,10),'MM':(32,27,1537,10),
      'KL':(49,32,1852,10),'CN':(35,29,1636,20),'O':(116,49,2883,20),
      'M':(70,39,2264,6),'SFF':(21,23,1331,10),'CB':(27,25,1438,10),'TL':(31,27,1519,10),
      'PA':(42,30,1723,20),'N':(46,31,1791,6),'MD':(48,32,1820,10),'RU':(50,32,1871,10),
      'G':(52,33,1918,10),'JE':(57,35,2017,10),'BZ':(64,38,2200,10),'BN':(65,38,2228,6),
      'TR':(79,41,2397,10),'SL':(87,44,2582,10),'NK':(127,50,2965,10),
      'SV':(132,53,3111,10),'BM':(135,54,3183,10)}

def assays():
    for row,line in enumerate(LOTS.splitlines(),1):
        key,bags,oz,dwt,gr,no,name=line.split(' ',6)
        yield dict(row=row,lot=key,printed=name,bags=int(bags),gold_oz=oz.strip('-'),gold_dwt=dwt,
                   gold_gr=gr.strip('-'),selection='Selected ore' if key=='SXX' else 'Unspecified',
                   compare=no.strip('-'),credit='Fred. Claudet, London, June 1872',
                   locator=f'Printed p. 70 · PDF 72 · lot {key} · GOLD',
                   url=url('report1872.pdf')+'#page=72')

def shipments(lots):
    lines=(ROOT/'report1872.txt').read_text(encoding='utf8').splitlines()
    for keys,(number,page,line,bags) in BAGS.items():
        parts=[r['bags'] for r in lots if r['lot'] in keys.split(',')]
        token={'BZ':'ten','BN':'six'}.get(keys,str(bags))
        assert token+' bags' in ' '.join(' '.join(lines[line-1:line+1]).split())
        yield dict(lots=keys,number=number,page=page,ocr_start=line,reported=bags,
                   certificate=sum(parts),comparison=' + '.join(map(str,parts)),
                   reading={'S,SXX':'Counts agree across two different lots. Only SXX is explicitly selected.',
                            'A,D':'A alone matches. Taylor does not explain the additional 170 bags here.',
                            'O':'Count agrees but Ormiga lacks a vein number. Taylor specifies Hormiga II.',
                            'NK':'Count agrees but the laboratory gives no numeral. Taylor names Nord Kap I.',
                            'SL':'Count agrees for SL. The certificate lists a second Santa Lucia lot, SL4, separately.',
                            'CB':'Taylor names Swansea. The London certificate gives no custody chain from there.',
                            'MM':'The unworked prospect still supplied a shipment. A sample need not imply mining.'
                            }.get(keys,'Count agrees. Name and quantity alone do not prove custody.'),
                   url=url('report1872.pdf')+'#page='+str(page))
