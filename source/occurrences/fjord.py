"""© DMF · https://www.dirmin.no/ · NLOD. One record per Uttaksnummer.
Check every page against the separate national feature service. A registration
can describe an inactive or closed working. It cannot establish production.
"""
from pathlib import Path
from collections import defaultdict,Counter
import re,json,hashlib,urllib.parse
import pyogrio,shapely as sh
from shapely.geometry import shape,Point
from pyproj import Transformer
from lxml.html import fromstring

D=Path(__file__).resolve().parent/'ural54'
HOME='https://www.dirmin.no/'
CREDIT='© DMF · '+HOME+' · NLOD'
def b(f):return (D/f).read_bytes()
def j(f):return json.loads(b(f+'.json'))
def url(f):return b(f+'.url').decode()
def fp(f):return hashlib.sha256(b(f)).hexdigest()
def normstr(s):return ' '.join((s or '').split())
def html(f):return fromstring(b(f+'.html').decode())
def norm(x):return normstr(x.text_content())
def features(a):
    for t in a.xpath('//script[@data-drupal-selector="drupal-settings-json"]/text()'):
        for v in json.loads(t).get('leaflet',{}).values():
            for x in v['features']:
                link=fromstring(x['popup']['value']).get('href')
                yield urllib.parse.unquote(link.split('/')[-1]),x

def pages(pattern):
    for p in sorted(D.glob('*.html')):
        if re.fullmatch(pattern,p.stem):
            yield p.stem,html(p.stem)

# Matched at operation scale. The USGS commodity strings stay in the Yearbook.
PLACE={f'NOR{k:04}':f'DMF-{v}' for k,v in {
    14:37,25:617,36:46,51:63,52:76,55:1,56:92,57:120,58:99,59:165,64:5136}.items()}
TRANSLATE={'Andre industrimineraler':'Other industrial minerals','Andre metalliske malmer':'Other metallic ores',
'Blokkstein':'Block stone','Dolomitt':'Dolomite','Feltspat':'Feldspar','Grafitt':'Graphite','Gull':'Gold',
'Jern':'Iron','Kalkstein':'Limestone','Knust fjell (alle fraksjoner)':'Crushed rock','Kobber':'Copper',
'Kvarts/kvartsitt':'Quartz or quartzite','Leire':'Clay','Molybden':'Molybdenum','Murestein':'Wall stone',
'Nefelinsyenitt':'Nepheline syenite','Nikkel':'Nickel','Olivin':'Olivine','Sand/grus':'Sand and gravel',
'Sink':'Zinc','Skifer':'Slate or flagstone','Sølv':'Silver','Talk':'Talc'}
STATUS={'01':'Registered in operation','04':'No activity','06':'Not started','07':'Closed or discontinued','08':'Not applicable'}
def corporate(p):
    # Do not copy individual licence holders or sole proprietors into operator fields.
    s=p['Tiltakshaver'] or ''
    return s if re.search(r'\b(?:AS|ASA|ANS|DA|SA|IKS|KF|kommune|fylkeskommune)\b',s,re.I) else ''

def records(key):
    d=j(key)
    assert d['numberReturned']==d['numberMatched']==len(d['features'])
    assert len({t['id']for t in d['features']})==len(d['features'])
    return d['features']

T=Transformer.from_crs(4326,25833,always_xy=True)
def municipalities():
    geodb='/vsizip/'+(D/'nmunicipal.zip').resolve().as_posix()+'/Basisdata_0000_Norge_25833_Kommuner_FGDB.gdb'
    m,_,polys,v=pyogrio.raw.read(geodb,layer='kommune')
    assert m['crs']=='EPSG:25833' and len(polys)==357
    return dict(zip(v[list(m['fields']).index('kommunenummer')],sh.from_wkb(polys)))

def entry(key,kind,a,queries):
    tr=a.xpath('//main//tbody/tr')
    f=key+'.html'
    m=re.search(r'Markert (\d+) - (\d+) av (\d+)',norm(a.xpath('//main')[0]))
    start,end,total=map(int,m.groups()) if m else (1,1,1)
    assert end-start+1==len(tr)==len(list(features(a))),key
    queries.append(dict(file=f,kind=kind,start=start,end=end,total=total,rows=len(tr),url=url(f),sha256=fp(f),credit=CREDIT))
    for n,t in enumerate(tr,1):
        link=t.xpath('.//a/@href')[0]
        yield [norm(c)for c in t.xpath('td')],urllib.parse.unquote(link.split('/')[-1]),f'{key}:{n}'

def workings(queries):
    county={};details={};products=defaultdict(list)
    for kind,pattern in [('county','u[0-9-]+'),('product','ind|ore|rock[12]?|mass[0-9]+'),('detail','mine(?:1|37|5136|617|63|99|165|120|76|13|198|275|46|236|496|92|207|356|3719|118)')]:
        for key,a in pages(pattern):
            loc={int(k):(x['lon'],x['lat'])for k,x in features(a)}
            for r,h,where in entry(key,kind,a,queries):
                i=int(h)
                assert i==int(r[0])
                if kind=='county':
                    assert i not in county
                    county[i]=(r,loc[i],where)
                else:
                    assert (r,loc[i])==county[i][:2],where
                    if kind=='detail':details[i]=where
                    else:products[i].append(where)
    assert len(details)==20 and len(products)==2095 and len(county)==2301
    local=municipalities()
    sites={}
    for f in records('nwfs'):
        p=f['properties'];i=p['Uttaksnummer']
        assert i not in sites
        r,(lon,lat),where=county[i]
        assert r[1:3]==[normstr(p['Uttaksnavn']),p['Driftsstatus']],where
        assert all(abs(x-y)<5.01e-7 for x,y in zip(f['geometry']['coordinates'],(lon,lat),strict=True))
        assert bool(products[i])==bool(p['Produkt']) and r[6]==normstr(p['Kommunenavn']) and r[7]==normstr(p['Fylkesnavn']),where
        code=str(p['Kommunenummer']).zfill(4)
        pt=Point(*T.transform(lon,lat))
        polygon=local[code]
        assert polygon.contains(pt) and int(code[:2])==p['Fylkesnummer']
        product=', '.join(TRANSLATE[t.split(':')[1]]for t in p['Produkt'].split(','))if p['Produkt']else ''
        status=r[2][:2]
        name=r[1]
        operator=corporate(p)
        sites[i]=dict(number=i,site='DMF-'+str(i) if status in ('01','04','07')else '',name=name,
           status=r[2],reading=STATUS[status],product=p['Produkt']or '',english=product,product_text=r[3],
           company=operator,organization=(p['Organisasjonsnummer'] or '')if operator else '',
           municipality=r[6],code=code,county=r[7],lon=lon,lat=lat,boundary_m=round(polygon.boundary.distance(pt),1),
           feature=f['id'],api_lon=f['geometry']['coordinates'][0],api_lat=f['geometry']['coordinates'][1],
           county_row=where,product_rows=' | '.join(products[i]),detail_row=details.get(i,''),
           url=HOME+'data/uttak/'+str(i),credit=CREDIT+' · municipalities © Kartverket')
    assert set(sites)==set(county)
    return sites

def register(put,links,table):
    queries=[]
    sites=workings(queries)
    table('Vugg-Fjord-workings.csv',list(sites.values()))
    for f in [q['file']for q in queries]+['nwfs.json','nmunicipal.zip','dmflicense.html']:
        links['ural54/'+f]=url(f)
    for r in sites.values():
        if r['site']:
            put(r['site'],'DMF',r['lon'],r['lat'],'Norway',r['municipality']+' · '+r['county'],r['name'],
                r['reading'],r['english'],'','© DMF · Uttak',r['url'],r['product'],file='ural54/nwfs.json',
                locator='Uttaksnummer '+str(r['number'])+' · feature '+r['feature'])
