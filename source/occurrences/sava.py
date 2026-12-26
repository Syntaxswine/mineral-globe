"""Slovenia. Distinguish the registry's three namespaces and two cadastral histories."""
import csv,hashlib,json,re
from collections import Counter,defaultdict
from pathlib import Path
from functools import lru_cache
from lxml.html import fromstring
from lxml import etree
from pyproj import Transformer
from shapely.geometry import Point,Polygon,shape
from shapely.ops import unary_union
from shapely.strtree import STRtree

D=Path(__file__).resolve().parent/'sava42'
ROOT=D.parents[2]
def read(file):return (D/file).read_bytes()
def url(file):return read(file+'.url').decode('utf8')
def sha(file):return hashlib.sha256(read(file)).hexdigest()
def fingerprint(vals):return hashlib.sha256('|'.join(map(str,vals)).encode('utf8')).hexdigest()
def f(k):return json.loads(read(k+'.json'))
def doc(k):return fromstring(read(k+'.html').decode('utf8'))
def flat(s):return ' '.join(s.split())
def dt(x):return flat(x.text_content())
def tab(name):
    with (ROOT/name).open(encoding='utf-8-sig',newline='')as fp:return list(csv.DictReader(fp))
def area_key(s):
    q=s.lower().replace('mestna občina ','').split(' - ')[0].strip()
    if q=='kanal ob soči':q='kanal'
    return re.sub(r'[-\s]','',q)
def listing(tag,n):
    for i in range(1,n+1):
        file=tag+(str(i)if i>1 else '')
        raw=doc(file)
        links=raw.xpath('//a[contains(@href,"Podrobnosti")]')
        for j,a in enumerate(links,1):
            ref=a.get('href')
            key=int(ref.split('/')[-1])
            t=[dt(b)for b in a.xpath('./div/div')]
            yield key,t,file+'.html',j,'https://ms.geo-zs.si'+ref

def profile(stem):
    d=doc(stem)
    labels=defaultdict(list)
    for e in d.xpath('//*[@id="OsnovniPodatki"]//dt'):
        label=dt(e).rstrip(':')
        v=e.getnext()
        assert v.tag=='dd'
        labels[label].append(dt(v))
    return d,{k:' | '.join(s)for k,s in labels.items()}

import shapely
from urllib.parse import urljoin
PROJ=Transformer.from_crs(3794,4326,always_xy=True)
PREFIX={'p2':'SIR','p6':'SIR','p15':'SIR','h0':'SIM','h1':'SIC','a0':'SIQ'}
CATEGORIES={'p2':'concession layer','p6':'expired layer','p15':'other rights layer','h0':'metal register','h1':'coal register','a0':'pit survey'}
COUNT={'p2':123,'p6':246,'p15':79,'h0':215,'h1':66,'a0':4038,'h2':28,'h3':41,
    'p4':123,'p8':171,'p17':40,'p3':22,'p7':43,'p16':1,'p11':325,'p12':44,'p13':211}
SHAPES={'h2':'h0','h3':'h1','p4':'p2','p8':'p6','p17':'p15','p3':'p2','p7':'p6','p16':'p15'}
def layers(k,epsg):
    for extra in (['','1500','3000']if k=='a0'else ['']):
        file=k+'_'+str(epsg)+extra
        data=f(file)
        assert not data.get('exceededTransferLimit') or k=='a0' and extra!='3000'
        if epsg==3794:assert data['spatialReference']['wkid']==3794
        for x in data['features']:yield x,file+'.json'

def layer(k):
    idset=f(k+'i')
    field=idset['objectIdFieldName']
    assert field==f(k)['objectIdField']
    native=list(layers(k,3794))
    to_wgs={x['properties'][field]:x for x,_ in layers(k,4326)}
    assert len(native)==len(to_wgs)==len(idset['objectIds'])==COUNT[k]
    assert sorted(idset['objectIds'])==sorted(to_wgs)==sorted(a['attributes'][field]for a,_ in native)
    for x,file in native:
        a=x['attributes']
        n=a[field]
        r=to_wgs[n]
        assert r['properties']==a
        yield n,a,x['geometry'],shape(r['geometry']),file

def boundaries():
    z=f('obc')
    assert 'numberMatched="212"' in read('obc.xml').decode()
    assert z['numberMatched']==z['numberReturned']==len(z['features'])==212
    assert z['crs']['properties']['name'].endswith('3794')
    assert b'SI.GURS.RPE:OBCINE' in read('gurs.xml')
    g=[shape(x['geometry'])for x in z['features']]
    assert all(q.is_valid for q in g)
    tree=STRtree(g)
    props=[x['properties'] for x in z['features']]
    names={area_key(p['NAZIV']):j for j,p in enumerate(props)}
    assert len(names)==212
    def compare(p,label):
        if p.x==p.y==0:return '','','','zero grid'
        ix=tree.query(p,predicate='within')
        nested=[props[i]for i in ix]
        raw=[names[area_key(n)]for n in label.split(',')]
        diff=min(g[u].distance(p)for u in raw)
        flag='inside' if set(ix)&set(raw) else 'different municipality' if nested else 'outside municipal union'
        return ' | '.join(t['NAZIV']for t in nested),' '.join(t['EID_OBCINA']for t in nested),round(diff,1),flag
    return compare

def point_register():
    search={}
    for tag,count,prefix in [('find',9,'SIR'),('met',5,'SIM'),('coal',2,'SIC'),('mines',81,'SIQ')]:
        for i,values,file,row,link in listing(tag,count):
            code=prefix+'-'+str(i)
            assert code not in search
            search[code]=values,file,row,link
    assert len(search)==4767
    compare=boundaries()
    out={}
    past={n:a for n,a,g,w,_ in layer('p11')}
    for k,prefix in PREFIX.items():
        for oid,a,g,w,file in layer(k):
            if k in ('p6','p15'):assert past.pop(oid)==a
            n=a.get('ID_NAHA_KONCES',a.get('id_naha'))
            code=prefix+'-'+str(n)
            v,list_file,ordinal,link=search.pop(code)
            assert v[0]==flat(a.get('IME',a.get('ime_nahajalisca',a.get('nahajalisc'))))
            concession=''
            if prefix=='SIR':
                name,_,town,box=v
                concession='yes' if box else 'blank'
                assert bool(box)==bool(a['koncesija'])or n==37
            else:name,town=v
            x,y=a['E'],a['N']
            p=Point(x,y)
            assert p.distance(Point(g['x'],g['y']))<.0001
            lon,lat=PROJ.transform(x,y)
            assert Point(lon,lat).distance(w)<2e-9
            district,eid,offset,screen=compare(p,town)
            out[code]=dict(site=code,id=n,name=name,register=CATEGORIES[k],municipality=town,
                screened=district,eid=eid,distance_m=offset,position_check=screen,concession_mark=concession,
                e=x,n=y,lon=round(lon,8),lat=round(lat,8),legacy_Y=a.get('Y',''),legacy_X=a.get('X',''),
                layer=k,oid=oid,point_file=file,listing=list_file,list_row=ordinal,url=link)
    assert not(past or search)
    return out

def polygons(reg):
    pp={}
    lines=[]
    historic={}
    for k in ['p12','p13']:
        historic[k]={j:a for j,a,g,w,file in layer(k)}
    for k,source in SHAPES.items():
        for oid,a,g,w,file in layer(k):
            if k in ('p8','p17','p7','p16'):
                assert historic['p13'if k in ('p8','p17')else'p12'].pop(oid)==a
            n=a.get('ID_NAHA_KONCES',a.get('ID_NAHA'))
            code=PREFIX[source]+'-'+str(n)
            site=reg[code]
            assert site['layer']==source
            ring_area=0
            for r in g['rings']:
                poly=Polygon(r)
                ring_area+=poly.area*(-1 if poly.exterior.is_ccw else 1)
            mask=shapely.transform(w,lambda x,y:PROJ.transform(x,y,direction='INVERSE'),interleaved=False)
            assert w.is_valid and mask.is_valid
            assert max(abs(mask.area-a['Shape__Area']),abs(mask.area-ring_area))<.03
            p=Point(site['e'],site['n'])
            kind='decision' if k in ('p3','p7','p16')else 'historical area' if k.startswith('h')else 'site area'
            rid=k+'-'+str(oid)
            pp[rid]=mask
            lines.append(dict(id=rid,site=code,category=kind,name=a.get('IME',a.get('Ime')),type=a.get('TIP',a.get('PP','')),
                layer=k,oid=oid,parts=len(shapely.get_parts(mask)),area_m2=a['Shape__Area'],check_area_m2=round(mask.area,4),
                point_relation='inside' if mask.contains(p)else 'boundary' if mask.touches(p)else 'outside',
                edge_m=round(p.distance(mask.boundary),2),file=file,url=url(file),sha256=sha(file)))
    assert not any(historic.values())
    return lines,pp


STATES={'opuščen':'abandoned','zaprt':'closed','aktiven':'active at source','saniran':'rehabilitated','samosaniran':'self-restored',
    'zaraščen':'overgrown','izkoriščen':'worked out','občasno aktiven':'intermittent at source','neraziskan':'unexamined',
    'raziskan':'investigated','v raziskavi':'under study','potencialen':'potential'}
ORE=dict(zip('galenit boksit halkopirit sfalerit pirit siderit antimonit psilomelan cinabarit hematit piroluzit magnetit limonit malahit kuprit realgar'.split(),
    'galena bauxite chalcopyrite sphalerite pyrite siderite stibnite psilomelane cinnabar hematite pyrolusite magnetite limonite malachite cuprite realgar'.split()))
ORE.update({'uranova smola':'pitchblende','samorodno zlato':'native gold','samorodno živo srebro':'native mercury','torijevi minerali':'thorium minerals',
    'rjavi premog':'brown coal','lignit':'lignite','antracit':'anthracite','črni premog':'hard coal'})
PIT={'apnenec - okrasni arhitektonski':'limestone - decorative architectural','flišni peščenjak - okrasni arhitektonski':'flysch sandstone - decorative architectural','dolomit, tehnični kamen - apnenec, kalcit in sekundarne surovine':'dolomite, crushed limestone, calcite and secondary material','tehnični kamen':'crushed stone','naravni kamen':'natural stone','prod in pesek':'gravel and sand',
    'prod':'gravel','pesek':'sand','ni podatka':'','kremenov pesek':'quartz sand','dolomitiziran apnenec':'dolomitized limestone',
    'roženec':'chert','lapor':'marl','flišni peščenjak':'flysch sandstone','fliš':'flysch','filitni skrilavec':'phyllitic slate',
    'apnenec za industrijske namene':'industrial limestone','apnenec za industrijske namene in tehnični kamen':'industrial limestone and crushed stone',
    'apnenec':'limestone','dolomit':'dolomite','apnenec in dolomit':'limestone and dolomite','andezitni tuf':'andesitic tuff',
    'tonalit':'tonalite','opekarska glina':'brick clay','keratofir':'keratophyre','okrasni arhitektonski':'decorative architectural'}
def documents(r,d):
    for h in d.xpath('//*[contains(@class,"vrstica-naslov")]'):
        head=dt(h)
        for j,z in enumerate(h.getparent()[2:],1):
            values=[dt(a)for a in z.xpath('.//div[not(div)]')]
            links=z.xpath('.//a/@href') or ([z.get('href')]if z.get('href')else [])
            href=urljoin(r['url'],links[0])if links else ''
            def event(kind,ref,day='',until='',note='',yr='',digest=values,num=0):
                return dict(site=r['site'],category=kind,row=j,item=num,reference=ref,date=day,end=until,
                    detail=note,edition=yr,digest=fingerprint(digest),link=href,source=r['url'])
            if head.startswith('Signatura'):
                assert len(values)%2==0
                for k in range(0,len(values),2):
                    sign,title=values[k:k+2]
                    y=re.search(r'\b(?:18|19|20)\d{2}\b',title)
                    yield event('report',sign,y[0] if y else '',digest=[sign,title],num=k//2+1)
            elif head.startswith('Year Concessionaire'):
                y,no,day,duration,end,basis,_=values
                yield event('contract',no,day,end,' · '.join(x for x in (duration,basis) if x),y)
            elif head.startswith('Type of permit'):
                kind,no,day=values[:3]
                yield event('permit',no,day,note=kind)
            elif head.startswith('Official Gazette'):
                yield event('gazette',values[0],note=values[1])
            elif not head.startswith(('Year Identification','Reference year')):raise ValueError(head)
def expand(points,areas,partial=False):
    rows=[]
    docs=[]
    coincident=defaultdict(list)
    for key,r in points.items():
        if r['e'] or r['n']:coincident[r['e'],r['n']].append(key)
    outside={a['site']:a['category']for a in areas if a['category']!='decision' and a['point_relation']=='outside'}
    for key,r in points.items():
        reg=key[:3]
        tag=('p'if reg=='SIR'else'n')+str(r['id'])
        if partial and not (D/(tag+'.html')).exists():continue
        d,v=profile(tag)
        assert dt(d.xpath('//h2')[0])==r['name']
        assert url(tag+'.html')==r['url']
        docs.extend(documents(r,d))
        get=lambda k:v.get(k,'')
        state=get('Stanje')
        kind=get('Tip nahajališča')or get('Mining right to')
        method=get('Način odkopavanja')
        start=get('Začetek obratovanja')
        end=get('Konec obratovanja')
        flag=[]
        shared=[t for t in coincident[r['e'],r['n']]if t!=key]
        if shared:flag.append('shared grid')
        if r['position_check']!='inside':flag.append(r['position_check'])
        if key in outside:flag.append('outside '+outside[key])
        if reg=='SIR':
            raw=get('Mineral resource') or get('Mineral resources')
            parts=[dt(a)for a in d.xpath('//dl[1]/dd/ul/li')]or [raw]
            product=' / '.join(dict.fromkeys(re.split(r' \((?: \d|Quantity of)',x)[0]for x in parts))
            if kind!='exploitation':flag.append(kind or 'missing right')
            if re.search(r'geothermal|oil and|sea salt|\bgas\b',product):flag.append('outside solid workings scope')
            if not product:flag.append('no resource')
            label='Exploitation area'
        elif reg=='SIQ':
            raw=get('Min. sur. po ZRud-1')
            product=' - '.join(PIT.get(k,k)for k in raw.split(' - ',1))
            label='Underground working' if kind=='podzemni kop'else 'Surface working'
            if kind not in ('površinski kop','podzemni kop'):flag.append('no specific working')
            if state not in ('opuščen','aktiven','saniran','samosaniran','zaraščen','izkoriščen','občasno aktiven'):flag.append('uncertain working status')
        else:
            raw=get('Glavni rudni mineral in kovina')or get('Vrsta premoga')
            product=ORE.get(raw.split(' ,')[0],raw)
            label={'jamsko':'Underground','površinsko':'Surface'}.get(method,'Historical')+(' coal mine'if reg=='SIC'else ' ore working')
            if state in ('neraziskan','v raziskavi','raziskan'):flag.append('unconfirmed by register status')
            if not (any(t not in ('','0') for t in [start,end]) or method and state in ('opuščen','saniran','zaprt','aktiven')):flag.append('no firm working evidence')
        maps=d.xpath('//a[contains(@href,"/Dokumenti/Karta")]/@href')
        photos=list(dict.fromkeys(d.xpath('//a[contains(@href,"Slika/")]/@href')))
        rows.append(dict(**r,shared=' '.join(shared),plan=urljoin(r['url'],maps[0])if maps else '',photos=len(photos),kind=kind,state=state,status=STATES.get(state,state) if reg!='SIR'else r['register'],working=label,
            method=method,start=start,end=end,survey=get('Datum terena'),material=raw,product=product,other=get('Stranski rudni mineral in kovina'),
            rock=get('Kamnina'),age=get('Starost')or get('Geološka starost po OGK'),sheet=get('Karta DTK'),sample=get('Vzorec'),
            complexometry=get('Kompleksometrija'),petrography=get('Petrografska analiza'),excavated=get('Odkopanega'),
            maximum=get('Maks. proizvodnja'),peak_year=get('Leto maks. proizvodnje'),area=get('Surface area of the site'),
            drawing=get('Polygon drawing'),floor=get('Pit bottom'),ceiling=get('Quantity of the mineral resource that may be exploited (CC)'),
            action=' / '.join(flag)or 'map',detail_file=tag+'.html',sha256=sha(tag+'.html')))
    return rows,docs


def normalized(t):return re.sub(r'[\s\-–(),.]','',t.casefold().replace('mestna občina ',''))
def bulletin(rows,docs):
    import pdfplumber
    years={x["site"] for x in docs if x["edition"]=="2024"}
    names=defaultdict(list)
    for r in rows:
        if r['site'].startswith('SIR'):names[normalized(r['name'])].append(r)
    file='year.pdf'
    out=[]
    with pdfplumber.open(D/file,pages=list(range(16,22)))as z:
        carry=['']*5
        for pg in z.pages:
            data=pg.extract_table()
            assert len(data)==[25,27,26,30,28,25][pg.page_number-16]
            for j,values in enumerate(data[1:],1):
                for i,v in enumerate(values):
                    if v is not None:carry[i]=flat(v)
                product,deposit,area,town,operator=carry
                key=f'{pg.page_number}.{j}'
                candidates=names[normalized(area)]
                reg=[r['site'] for r in candidates]
                linked=[s for s in reg if s in years]
                method='unique area name'if len(reg)==1 else '2024 contract'
                if len(linked)>1:
                    assert set(linked)=={'SIR-246','SIR-259'}
                    method='operator history'
                    matches=[]
                    for site in linked:
                        d=doc('p'+site[4:])
                        for h in d.xpath('//*[contains(@class,"vrstica-naslov")]'):
                            if dt(h).startswith('Year Identification'):
                                for z in h.getparent()[2:]:
                                    x=[dt(a)for a in z.xpath('.//div[not(div)]')]
                                    if int(x[0])<=2024 and normalized(x[3])[:7]==normalized(operator)[:7]:
                                        matches.append(site)
                                        break
                    linked=matches
                assert len(linked)==1,(key,reg,linked)
                out.append(dict(row=key,resource=product,deposit=deposit,area=area,town=town,
                    inherited=','.join(str(i+1)for i,v in enumerate(values)if v is None),
                    site=linked[0],method=method,candidates=' '.join(reg),raw_sha256=fingerprint(values),
                    file=file,url=url(file)+'#page='+str(pg.page_number)))
    assert len(out)==155
    return out

MATCHES="""3 178 |16.4 16.10|Both resource groups, municipality and Montana. Tuff wording differs.
5 343 88|16.14|Extension and parent share the deposit name.
6 616 653 96 219 338 434|16.15|Extension 4 in the bulletin, further extensions under the same name.
16 91|16.9|Ravno and Kremen agree. Quartzite in USGS versus quartz sand.
18 90 662|16.12|Exact Jersovec II and chert, but check IIb and dates.
20 189|17.15|Exact operation, municipality and industrial limestone.
21 183|17.9|Cezlak II, municipality and Mineral. Keep the local cizlakite description.
22 161|16.23|Accent variant. Same municipality, Mineral and named deposit.
23 102|17.3|Lesno Brdo with Mineral. Vrhnika is one of two listed municipalities.
24 30 95|17.24|Črni Kal versus combined Črni Kal–Črnotiče.
25 129|18.9|Solkan, Alpacem, Nova Gorica and limestone.
26 467 636 86|17.25|Vrbovo and successor rights require an edition-specific boundary.
27 125|17.19|Zidani Most and APNENEC, but USGS says Zagorje ob Savi versus Laško.
28 156 659 604|16.5 17.17 18.10|Exact Stahovica in three rows, Calcit, municipality and both products. Do not extend to Grohat or Stahovica 2.
29 169|16.11 20.4|Rečica and Gratex. Sand entry lacks direct commodity support.
30 355 303|16.16 16.19|The 2024 extension is distinct from the original Okroglica II.
31 134|20.8|Stranice, Zreče and VOC. The right lists both carbonate rocks.
32 133 666|18.2|Exact Liboje and VOC, both carbonate rocks. Separate Liboje 2.
33 45 657 623||Lipica I and I/2 remain separate.
34 628 527 46|17.4 17.5|North and extension both listed for Lipica II.
35 600 47|16.22|Doline versus Doline–repen.
36 639 48|17.1|Kopriva versus Kopriva 2.
37 649 171||Mali Medvejk and a numbered successor.
38 618 654 391 2 323|18.1|Several Laže areas, including II and III.
39 85|18.3|Žerjav, operator, municipality and limestone. No link to ore samples.
40 20 668|18.6|Podgora and successor, latter point fails municipal check.
41 68|18.7|USGS place names Predstruge. KPL, Dobrepolje and limestone agree.
42 66|20.6|USGS place names Sadinja vas. KPL, Ljubljana and dolomite agree.
43 638 16|18.8|Rozdrto in name, Razdrto in place. Numbered successor.
44 57|16.6|Kuštanovci I, Murexin and sand. Puconci is one listed municipality.
45 333|16.7|Large Tertiary basin right. Need Drtija pit coordinates.
46 176 350|16.17 16.18|Both base and extension in 2024 table.
47 25 326|16.20 16.21|Deposit and extension both in 2024 table.
48 11|16.24|Exact Hotavlje, municipality, Marmor Hotavlje and limestone.
49 617 49|17.2|Exact Lesično 2, Marmor, municipality and limestone.
50 364|17.6|Šumet, Solčava and limestone.
51 182|17.7|Cezlak I, municipality, operator and tonalite.
52 633 27|17.8|Tonalite and granodiorite span two rights.
53 634|18.25|Brinjeva gora, Ecobeton, municipality and dolomite.
54 228|17.10|USGS slate versus gneiss in the right.
55 226|17.11|Kotnik, municipality and operator. USGS stone unspecified.
56 321|17.12|USGS slate versus gneiss in the right.
57 386|17.13|Operator lead at Obrovnik, different name and lithology.
58 602|17.14|Sand and sandstone grouped under one ID, only sandstone in right.
60 126|17.16 17.21|Retje–Plesko, Holcim and both commodities. Hrastnik one municipality.
61 569|17.20|Anhovo, municipality, Alpacem and both commodities in right.
62 575 655 137 312|17.22|Several Andraž rights and mixed resources.
63 162|17.23|Črna, Kamnik, Calcit and limestone.
64 31|17.26|Shortened name, compare Kubed with Griža pri Rižani."""
PLACEMENTS={"SVN0003":"SIR-178",
    "SVN0020":"SIR-189",
    "SVN0021":"SIR-183",
    "SVN0022":"SIR-161",
    "SVN0023":"SIR-102",
    "SVN0025":"SIR-129",
    "SVN0028":"SIR-156",
    "SVN0031":"SIR-134",
    "SVN0032":"SIR-133",
    "SVN0039":"SIR-85",
    "SVN0041":"SIR-68",
    "SVN0042":"SIR-66",
    "SVN0044":"SIR-57",
    "SVN0048":"SIR-11",
    "SVN0049":"SIR-617",
    "SVN0050":"SIR-364",
    "SVN0051":"SIR-182",
    "SVN0053":"SIR-634",
    "SVN0055":"SIR-226",
    "SVN0060":"SIR-126",
    "SVN0061":"SIR-569",
    "SVN0063":"SIR-162"}

def facilities(rows,b,yearbook):
    import unicodedata
    def fold(t):
        return normalized(unicodedata.normalize('NFD',normalized(t)).encode('ascii','ignore').decode())
    areas={t['row']:t['site']for t in b}
    lookup={r['site']:r for r in rows}
    grouped=defaultdict(list)
    for r in yearbook:
        if r['code']=='SI':grouped[r['facility']].append(r)
    assert len(grouped)==49 and sum(map(len,grouped.values()))==63
    out=[]
    for line in MATCHES.splitlines():
        candidates,keys,reason=line.split('|')
        number,*others=candidates.split()
        fid='SVN'+number.zfill(4)
        sites=['SIR-'+s for s in others]
        f=grouped.pop(fid)
        rec=f[0]
        assert set(areas[t]for t in keys.split())<=set(sites)
        first=lookup[sites[0]]
        d=doc(first['detail_file'][:-5])
        ops=[dt(z.xpath('.//div[not(div)]')[3]) for h in d.xpath('//*[contains(@class,"vrstica-naslov")]')
            if dt(h).startswith('Year Identification')for z in h.getparent()[2:]]
        op=any(fold(n)[:6]==fold(rec['operator'])[:6]for n in ops)
        town=fold(rec['division']) in [fold(t)for t in first['municipality'].split(',')]
        link=PLACEMENTS.get(fid,'')
        if link:
            assert op and town and keys and link==sites[0] and first['action']=='map',(fid,town,op,keys,link,first['action'])
        out.append(dict(facility=fid,name=rec['name'],place=rec['place'],entries=' '.join(r['entry']for r in f),
            material=' / '.join(' · '.join(filter(None,(r['commodity'],r['form'],r['descriptor'])))for r in f),
            bulletin=keys,candidates=' '.join(sites),first_operator_prefix=int(op),first_district=int(town),site=link,reason=reason,
            source=rec['source'],as_of=rec['currentness'],sha256=rec['sha256']))
    assert not grouped
    return out

def assemble():
    p=point_register()
    a,pp=polygons(p)
    r,d=expand(p,a)
    b=bulletin(r,d)
    return {'sites':r,'documents':d,'areas':a,'bulletin':b,'facilities':facilities(r,b,tab('Vugg-Yearbook.csv'))},pp

def register(put,links,table):
    data,_=assemble()
    for name,rows in data.items():table('Vugg-Sava-'+name+'.csv',rows)
    for r in data['sites']:
        code=r['site']
        if r['action']!='map':continue
        file=r['point_file']
        links['sava42/'+file]=url(file)
        put(code,code[:3],r['lon'],r['lat'],'Slovenia',r['municipality'],r['name'],r['status'],r['product'],'',r['working'],
            r['url'],r['material'],file='sava42/'+file,locator=f"GeoZS {r['layer']} · OID {r['oid']} · ID {r['id']}",
            position='D96/TM reference point. '+('Exploitation right only. May be expired. No production implied.' if code.startswith('SIR')
            else 'Historical catalogue point, not a shaft or sample.' if not code.startswith('SIQ') else 'Pit survey. Status at source only.'))
    print('Slovenia',Counter(t['site'][:3]for t in data['sites']if t['action']=='map'))
