"""Tajikistan mine centres, conflicting catalogue points, rights and inclusion groups.
From source/occurrences run python jilau.py [--sources [--poppler] [--write]].
The two OpenStreetMap editions remain a separate ODbL database.
"""
import csv, io, json, re, sys, hashlib, datetime
from collections import Counter,defaultdict
from pathlib import Path
from disc import root, sha, ref, dist

d=Path('atlas36/tj47')
norm=lambda s:' '.join(s.split())
pack=lambda t:json.dumps(t,ensure_ascii=False,separators=(',',':'))
tj=next(t for t in ref('country-coverage')if t['code']=='TJ')
year=[r for r in ref('Yearbook')if r['code']=='TJ']
read=lambda k:ref('Jilau-'+k)
def put(t,raw):
    p=root/('Vugg-Jilau'+t)
    if '--write' in sys.argv:p.write_bytes(raw)
    assert p.read_bytes()==raw,p

def table(k,rows):
    f=io.StringIO()
    w=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
    put('-'+k+'.csv',f.getvalue().encode())

def hashes():
    return {p.name:sha(p.read_bytes())for p in sorted(root.glob('Vugg-Jilau*')) if p.suffix in ('.csv','.json')}

# English access labels paired with exact strings in the extraction lists.
sites={
23:[
 ('Дондушкан','Dondushkan','placer gold'),('Киштут-Зеврон','Kishtut-Zevron','coal'),
 ('Ехсу','Ekhsu','placer gold'),('Фон-Ягноб','Fon-Yagnob · west 6','coal'),
 ('Хиргодара','Khirgodara · Yokhsu','placer gold'),('Равот','Ravot · central Fon-Yagnob','coal'),
 ('Могиен','Mogiyen','coal'),('Хакими','Hakimi','coal')],
24:[
 ('Себи Копа','Sebi Kopa · Yakhsu','placer gold'),('Соуни','Souni · Yakhsu','placer gold'),
 ('Яхсу','Yakhsu tract','placer gold'),('Сафеддара','Safeddara · Yakhsu','placer gold'),
 ('Бомавло','Bomavlo · Yakhsu','placer gold'),('Шуроб','Shurob','coal'),
 ('Сариоб','Sariob','placer gold'),('Сайед','Sayed','coal'),('Мучкакиен','Muchkakiyen · Yakhsu','placer gold')],
26:[
 ('Олимп','Olympic','gold'),('Хирсхонаи Шимоли','Khirskhonai Shimoli','gold'),
 ('Сафеддара','Safeddara · Yokhsu','placer gold'),('Чорроха','Chorroha','antimony and gold'),
 ('Шишкати Калон','Shishkati Kalon','coal'),('Ходжа-Мумин','Khoja Mumin · spring 15','salt'),
 ('Камишкургон','Kamishkurgon','salt'),('Мирамшох','Miramshokh','gypsum'),('Хайр','Khayr','gypsum'),
 ('Джартеппа','Dzharteppa','gypsum'),('Шар-Шар','Shar-Shar · Shimoli','gypsum'),
 ('Сафеддара','Safeddara · blocks 30–32 c1','placer gold'),('Морон','Moron','gold'),('Чоре','Chore','gold')],
27:[
 ('Джилав','Jilau','gold'),('Тарор','Taror','gold'),('Сурхтеппа','Surkhteppa','lead and fluorite'),
 ('Такоби Маркази','Takobi Markazi','lead and fluorite'),('Зидди','Ziddi · west','coal'),
 ('Тахти','Takhti · west Fon-Yagnob','coal'),('Чашмасанг','Chashmasang','coal'),
 ('Чормагзак','Chormaghzak','gypsum'),('Дурахш','Durakhsh','quartz')]}
titles={'pros':'SRK Consulting China · Zeravshan · Appendix IIIA, Zijin Gold International prospectus (2025)',
 'e21':'Tajikistan EITI · 2019–21 report, extraction list',
 'e23':'Tajikistan EITI · 2022–23 report, extraction list',
 'tnu':'B. A. Alidodov (2014) · Mosrif–Taror fluid inclusions, Tajik National University',
 'pak':'Nabiev & Faysiev (2016) · Pakrut · doi:10.21440/2307-2091-2016-3-29-33'}
pages={'pros':[790,811,813,819,822,823,837,838,954,955,959],'e21':[23,24],'e23':[26,27],'tnu':[150,151,152,153,154],'pak':[1,3,4]}
def sources():
    import fitz
    src=[];out=[];text={}
    for k,idx in pages.items():
        f=d/(k+'.pdf')
        src.append(dict(key=k,file=f.name,title=titles[k],url=Path(str(f)+'.url').read_text(),bytes=f.stat().st_size,sha256=sha(f.read_bytes())))
        p=fitz.open(f)
        for n in idx:
            s=text[k,n]=norm(p[n-1].get_text())
            out.append(dict(source=k,pdf=n,characters=len(s),normalized_sha256=sha(s.encode())))
    for k in ['cole.json','tj.osm.pbf','tj.osm.pbf.md5','ws-TJ.osm.pbf']:
        old=k.startswith('ws-')
        f=Path(k)if old else d/k
        url=next(a['url']for a in ref('OSM-extracts')if a['file']==k)if old else Path(str(f)+'.url').read_text()
        title='Crossref · Cole et al. · metadata only'if k=='cole.json'else 'Geofabrik · © OpenStreetMap contributors · ODbL 1.0'
        src.append(dict(key=k,file=k,title=title,url=url,bytes=f.stat().st_size,sha256=sha(f.read_bytes())))
    a=json.loads((d/'cole.json').read_bytes())['message']['items'][0]
    assert a['DOI']=='10.1007/s001260050266'and 'Jilau'in a['title'][0]and a['author'][0]['family']=='Cole'
    src.append(dict(key='article',file='',title='Cole et al. (2000) · Mineralium Deposita 35, Table 1 p. 608 · manual from indexed text, check original layout',url='https://doi.org/'+a['DOI'],bytes='',sha256=''))
    src.append(dict(key='text',file='',title='Cole et al. · public text view, publisher PDF not archived',url='https://www.academia.edu/107507166/Geological_characteristics_tectonic_setting_and_preliminary_interpretations_of_the_Jilau_gold_quartz_vein_deposit_Tajikistan',bytes='',sha256=''))
    table('sources',src)
    table('pages',out)
    return text

numbers={'P26-1':('0000104','Olimpi'),'P26-2':('0000105','Hirshonai'),'P27-1':('0000117','Jilav'),'P27-2':('0000118','Taror')}
def extraction(text):
    out=[]
    for i,spec in sites.items():
        k='e21'if i<26 else 'e23'
        section=text[k,i].split('следующим компаниям:')[-1].split('Реестр лицензий')[0]
        items=re.split(r' - (?=ООО|ЗАО|КТ |ГКРП|ОАО)',section)[1:]
        assert len(items)==len(spec),(i,len(items))
        for j,((native,label,goods),item)in enumerate(zip(spec,items),1):
            key=f'P{i}-{j}'
            dates=re.findall(r'\d\d\.\d\d\.20\d\d',item)
            start,end=dates
            line=item[:item.rindex(end)+10]
            operator=re.match('.*?«.+?»',line)[0]
            assert native in line
            for term in {'placer gold':['россыпного золота'],'gold':['золота'],'antimony and gold':['сурьмы','золота'],
                         'coal':['угля'],'gypsum':['гипса'],'salt':['соли'],'quartz':['кварца'],'lead and fluorite':['свинца','флюорита']}[goods]:
                assert term in line
            issue=datetime.datetime.strptime(start,'%d.%m.%Y')
            try: assert datetime.datetime.strptime(end,'%d.%m.%Y')>issue
            except ValueError:
                assert end=='29.02.2027'
            permit,alias=numbers.get(key,('',''))
            if permit:
                assert permit in text['pros',811]and alias in text['pros',811]and 'Зарафшон'in operator
                for date in dates:assert datetime.datetime.strptime(date,'%d.%m.%Y').strftime('%d %B %Y')in text['pros',811]
            out.append(dict(key=key,source=k,pdf=i,printed=i-(1 if i<26 else 0),ordinal=j,original=native,name=label,
                operator=operator,product=goods,issued=start,expires=end,warning='Impossible calendar date in source' if end=='29.02.2027'else '',
                prospectus_number=permit,alias=alias,bullet_sha256=sha(line.encode())))
    table('rights',out)

def centres(text):
    s=text['pros',813].replace(' ','')
    coords=re.findall(r'([0-9]+)°([0-9]+)’([0-9]+)’’Eastand([0-9]+)°([0-9]+)’([0-9]+)’’North',s)
    assert len(coords)==2 and '13 km northwest from Jilau'in text['pros',790]
    out=[]
    for i,(name,way,f)in enumerate([('Jilau','W218495148','TJK0033'),('Taror','W717888129','TJK0034')]):
        a,b,c,e,g,h=map(int,coords[i])
        out.append(dict(key='TJA-'+str(i+1),name=name,facility=f,rights='P27-'+str(i+1),way=way,
          east=f'{a}°{b}′{c}″',north=f'{e}°{g}′{h}″',lon=round(a+b/60+c/3600,8),lat=round(e+g/60+h/3600,8),
          source='pros',pdf=813,locator='IIIA-43 §4.1 · approximate project centre'))
    table('centres',out)

def editions():
    import pyogrio,shapely as sh,community_quarries as cm,yearbook
    from pyproj import Geod
    assert hashlib.md5((d/'tj.osm.pbf').read_bytes()).hexdigest()==(d/'tj.osm.pbf.md5').read_text().split()[0]
    by={t['way']:t for t in read('centres')}
    old={};out=[];points=[]
    geod=Geod(ellps='WGS84')
    for file in [Path('ws-TJ.osm.pbf'),d/'tj.osm.pbf']:
        utc=cm.timestamp(file)
        prior=utc.startswith('2026')
        m,_,w,r=pyogrio.raw.read(file,layer='multipolygons',where="""landuse='quarry' OR other_tags LIKE '%"industrial"=>"mine"%'""")
        assert m['crs']=='EPSG:4326' and len(w)==(72 if prior else 75)
        seen=set()
        for poly,attrs in zip(sh.from_wkb(w),zip(*r)):
            t=dict(zip(m['fields'],attrs))
            k=('W'+t['osm_way_id']if t['osm_way_id']else 'R'+t['osm_id'])
            assert k not in seen and poly.is_valid and not poly.is_empty
            seen.add(k)
            tags=dict(re.findall(r'"([^"]+)"=>"([^"]*)"',t['other_tags'] or ''))
            assert t['landuse']=='quarry'or tags.get('industrial')=='mine'
            pt=poly.representative_point()
            assert poly.contains(pt)
            c=by.get(k)
            if c:
                assert poly.contains(sh.Point(float(c['lon']),float(c['lat'])))
                assert t['name']==c['name']+' Gold Mine'and tags['operator']=='JV Zeravshan LLC'
            geom=sha(poly.normalize().wkb)
            sqm=round(sum(abs(geod.geometry_area_perimeter(sh.orient_polygons(q))[0]) for q in poly.geoms))
            props=dict(kind=t['landuse'],name=t['name']or'',english=tags.get('name:en',''),resource=tags.get('resource',''),
                  operator=tags.get('operator',''),product=tags.get('product',''),industrial=tags.get('industrial',''),
                  status=' '.join(a+'='+tags[a] for a in ['disused','abandoned','quarry']if a in tags))
            if prior:old[k]=(geom,props)
            flag='Baseline'if prior else 'Added to selection'if k not in old else ' + '.join(
                [l for l,x,y in zip(['Outline','Tags'],old[k],(geom,props))if x!=y])or 'Stable'
            x,y=round(pt.x,7),round(pt.y,7)
            assert poly.contains(sh.Point(x,y))
            # The illustration is simplified. All predicates and geodesic areas use full resolution.
            rings=[[[[round(x,7),round(y,7)]for x,y in r.coords]for r in [a.exterior,*a.interiors]]
                   for a in sh.get_parts(poly.simplify(.000025,preserve_topology=True))]
            out.append(dict(key=k+'-'+utc[:4],object=k,file=file.name,utc=utc,change=flag,**props,square_m=sqm,
                      lon=x,lat=y,wkb_sha256=geom,sketch=pack(rings)))
            if not prior:points.append([x,y,k,'TJ','','','',k])
        assert set(by)<=seen and old.keys()<=seen
    for r in read('centres'):points.append([float(r['lon']),float(r['lat']),r['name'],'TJ','','','',r['key']])
    _,changes,held=yearbook.spatial(points,[dict(code='TJ',source_label='TJ')])
    print('country check',len(held),'held',Counter(t['change']for t in out))
    assert len(changes)==len(held)==9 and not changes.keys()&set(by)
    issues={q['id']:'Country check · '+(q['units'] or q['reason']) for q in held}
    for a in out:
        a['hold']='Earlier snapshot' if a['change']=='Baseline'else issues.get(a['object'],'').strip()
    table('osm',sorted(out,key=lambda t:t['key']))

def compare(data):
    raw={r[7]:r for r in data['rows']if r[3]=='Tajikistan'}
    seq=['10255568','10182194','NEU-655','NEU-656','COM01418.00']
    assert raw[seq[0]][:2]==raw[seq[1]][:2]
    out=[]
    for j,k in enumerate(seq):
        r=raw[k]
        for pos in [read('centres')[j%2]] if j<4 else read('centres'):
            out.append(dict(key=k.replace('.','-')+'-'+pos['name'],record=k,name=r[2],lon=r[0],lat=r[1],centre=pos['key'],
                km=dist(*r[:2],pos['lon'],pos['lat']),decision='Disputed position'if j<4 else 'Aggregate only'))
    table('conflicts',out)

# Positive-valued columns only. Minus signs and wrapped modes are unsafe in the text view.
groups="""1|28|325.9|578.1|411.1|11.2||
3a|42|250.5|399.4|324.4|8.8|2.0|0.85
3b|38|224.2|373.5|306.5|9.3|1.4|0.89
4a|55|305.0|448.9|380.0|14.4||
4b|18|317.9|414.6|373.2|13.9||
4c|15|299.5|426.6|381.7|15.1||
5|39|195.2|304.0|243.3||6.3|0.87
6|11|169.3|222.2|193.9||2.8|0.89
7|8|130.9|167.7|152.1||7.4|0.97"""
def science():
    caveats={
        '1':'Old deformed quartz. No salinity determined.',
        '5':'Usually primary in late quartz. Clathrate may inflate the estimate.',
        '6':'Late quartz and carbonate. Low eutectics suggest a more complex salt system.',
        '7':'Mostly secondary in quartz hosting 3a or 3b. Some isolated inclusions may be primary.'}
    out=[]
    for col,line in enumerate(groups.splitlines(),1):
        k,n,lo,hi,mean,cl,salt,rho=line.split('|')
        assert float(lo)<float(mean)<float(hi)
        out.append(dict(key='F'+k,source='article',page=608,table=1,population_column=col,type=k,n=n,
                        phase='Carbonic'if cl else 'Aqueous',Th_min_C=lo,Th_max_C=hi,Th_mean_C=mean,
                        clathrate_melt_mean_C=cl,salt_wt_pct_NaCl_equiv=salt,bulk_density_g_cm3=rho,
                        interpretation=caveats.get(k,'Minimum from clathrate melting. Other gases affect the result.'if salt else
                             'Carbonic. No salinity determined. Types 4b and 4c postdate 4a.'),
                        status='Indexed text transcription · check original layout'))
    assert sum(int(t['n']) for t in out)==254
    table('fluids',out)
    # Each line describes a population or assemblage. Ordering is only between stated stages.
    seq=[
      ('T1','Taror','tnu',151,'Fig. 1 в, г · 900×','Quartz · early metasomatites','Primary gas–water and gas-rich inclusions','Microscopy. Panels а and б belong to other localities. No gas fraction assigned.'),
      ('T2','Taror','tnu',152,'Fig. 2 а, б · 1500×','Quartz · type II','Two phases, aqueous liquid dominant','Microscopy. No paired concentration or homogenization value.'),
      ('T3','Taror','tnu',152,'Fig. 2 в, г · 1500×','Quartz · type II','Gas, aqueous solution, halite, sylvite, carbonate and ore mineral','Microscopy. Solid phases alone give no dissolved Na/K ratio. No named carbonate or ore species.'),
      ('D1','Mosrif–Taror district','tnu',150,'Opening description','Skarn and other host rocks','Later calcite–quartz–feldspar metasomatism','District-scale overprint. No within-assemblage order or pairing to the illustrated cavities.'),
      ('D2','Mosrif–Taror district','tnu',152,'Below Fig. 2 and p. 150 before Table 1','Mixed inclusions','At most 20 wt% vs usually at most 20–30 wt%','Two broad statements about dissolved salts. Neither supplies a Taror measurement or a NaCl-equivalent value.'),
      ('P1','Pakrut','pak',4,'Fig. 3 · stage I','Pre-ore','Quartz I, albite, hematite I, carbonate I, pyrite I','Generations from the chart. Bars may overlap.'),
      ('P2','Pakrut','pak',4,'Fig. 3 · stage II','Unproductive','Quartz II, pyrite II, arsenopyrite I','Follows I. The label describes the association.'),
      ('P3','Pakrut','pak',4,'Fig. 3 · stage III','Early productive','Quartz III, hematite II, dolomite I, calcite I, pyrite III, arsenopyrite II, gold, chalcopyrite I, galena I, sphalerite I','Follows II. Gold occurs in two stages.'),
      ('P4','Pakrut','pak',4,'Fig. 3 · stage IV','Late productive','Quartz IV, hematite III, gold, pyrite IV, chalcopyrite III, galena II, sphalerite II, barite, sulfosalts, stibnite, dolomite II, calcite II','Follows III. The chart jumps from chalcopyrite I to III. No generation inserted.'),
      ('P5','Pakrut','pak',3,'p. 31 · paragraph with 405–80 °C','Quartz, calcite, dolomite and barite pooled','Bicarbonate, sulfate, chloride, calcium and sodium','Homogenization and triple aqueous extraction. Authors infer 405–80 °C hypogene and 250–150 °C for gold. No host-specific ion amounts or individual Th.')]
    table('evidence',[dict(zip('key area source pdf locator host observation limit'.split(),r))for r in seq])

def coverage():
    by=defaultdict(list)
    for r in year:by[r['facility']].append(r)
    links={
        '0033':('Project centre','TJA-1','Zeravshan and Jilau align. Position is approximate and covers a project with three licences.'),
        '0034':('Project centre','TJA-2','Zeravshan and Taror align. The centre cannot locate an individual working or sample.'),
        '0047':('Licence lead','P24-5','Tilloi Tojik and Bomavlo match. No block coordinates.'),
        '0048':('Area only','P24-4 P26-3 P26-12','Safeddara appears under three operators. None matches Abdulaziz.'),
        '0054':('Deposit study','P5','Pakrut geology. No individual working linked.'),
        '0055':('Licence lead','P24-7','Takom Gold and Sariob align. No excavation identified.'),
        '0065':('Operator only','P27-3 P27-4','Two rights for the operator. Neither fixes the combine.'),
        '0074':('Different spring','P26-6','Spring 15 cannot place brine 18. Operators also differ.'),
        '0075':('Licence lead','P26-6','Aloka and Khoja Mumin align. The yearbook omits the spring number.'),
        '0076':('Area only','P26-6','Same salt deposit, different operator.'),
        '0101':('Area only','P26-7','Asht and similar salt deposit name. Operators differ.')}
    out=[]
    for k,rs in sorted(by.items()):
        r=rs[0]
        a,b,c=links.get(k[-4:],('Open','','No placement established in this review.'))
        assert not any(q['site']for q in rs)
        out.append(dict(key=k,name=r['name'],operator=r['operator'],place=r['place'],entry=' '.join(t['entry']for t in rs),
            products=' · '.join(dict.fromkeys(t['commodity']for t in rs)),assessment=a,targets=b,note=c))
    table('yearbook',out)

def earlier():
    """Read the archived USGS positions before interpreting the later mine centres."""
    import zipfile, pyogrio
    src={a['source']:a for a in ref('Disc-sources')}
    with zipfile.ZipFile('mrds.zip') as z:
        assert sha(Path('mrds.zip').read_bytes())==src['mrds.zip']['sha256']
        ids={b'10182194':(177557,'4630000015','Taror','Underground'),b'10255568':(249176,'4630000020','Jilau','Surface')}
        seen=set()
        for i,line in enumerate(z.open('mrds.csv'),1):
            if line[:8] not in ids:continue
            seq,mas,name,mode=ids[line[:8]]
            row=next(csv.reader([line.decode('utf8')]))
            assert seq==i and row[3:7]==[mas,name,'39.31499','68.65076'] and row[15]==mode
            assert 'MINING MAGAZINE, 2/95, P128' in row[36]
            seen.add(line[:8])
        assert seen==ids.keys()
    p=Path('nceu22.zip')
    assert sha(p.read_bytes())=='653b7da0d5f644cfd57a6d16e4fc4afc2df054da3313431b6824e9a00b6faa7f'
    m,_,_,fields=pyogrio.raw.read('/vsizip/'+p.resolve().as_posix(),read_geometry=False)
    neu={a['POSITION']:a for a in (dict(zip(m['fields'],values))for values in zip(*fields))}
    for k,name,x,y in [(655,'Dzhilau deposit',71.53,39.29),(656,'Taror deposit',68.65,39.32)]:
        t=neu[k]
        assert (t['FAC_NAME'],t['DDLONG'],t['DDLAT'],t['YEAR'])==(name,x,y,2007)
        assert t['NOTES'].startswith('Combined capacity') and t['CAPACITY']=='3,000'
    assert sha(Path('atlas36/eurd.pdf').read_bytes())==src['eurd.pdf']['sha256']
    report={t['key']:t for t in ref('Disc-report')}
    screen={t['key']:t for t in ref('Disc-screen')}
    coords=[]
    for n,r,offset in zip([21,23],read('centres'),[.9105,9.7663]):
        k='DU-135-'+str(n)
        assert report[k]['name']==r['name']
        t=screen[k]
        coords.extend([t['lon'],t['lat']])
        assert dist(*coords[-2:],r['lon'],r['lat'])==offset
    assert dist(*coords)==15.2235
    print('MRDS lines, 2007 shared capacity and two 2005 deposit references checked')

def poppler():
    import subprocess
    def extract(k,i):
        return re.sub(r'\s','',subprocess.check_output(['pdftotext','-q','-f',str(i),'-l',str(i),'-enc','UTF-8',str(d/(k+'.pdf')),'-']).decode())
    by=defaultdict(list)
    for t in read('rights'):by[t['source'],int(t['pdf'])].append(t)
    for (f,p),items in by.items():
        s=extract(f,p)
        for a in items:
            for k in ['original','operator','issued','expires']:
                v=a[k].replace(' ','')
                i=s.find(v)
                assert i>=0,(a['key'],k,v)
            # Check the operator and its own product locality and dates in the same bullet.
            m=s.index(a['operator'].replace(' ',''))
            n=s.index(a['issued'],m)
            assert a['original'].replace(' ','')in s[m:n]
            end=s.index(a['expires'],n)
            assert end-n<24
            s=s[end+10:]
    a=extract('pros',811)
    for permit,name in numbers.values():assert permit in a and name in a
    s=extract('pros',813).replace('’’','″').replace('’','′')
    for q in read('centres'):assert q['east']+'Eastand'+q['north']+'North'in s
    assert 'галит+сильвин'in extract('tnu',152)
    assert '405–80'in extract('pak',3)
    print('Poppler verified 40 bullets, licences, DMS pairs and inclusion anchors')

def build(data,original=False):
    if original:
        text=sources()
        earlier()
        extraction(text)
        centres(text)
        editions()
    compare(data)
    science()
    coverage()
    a={k:read(k) for k in 'sources centres conflicts rights osm yearbook fluids evidence'.split()}
    p,q=a['centres']
    gap=dist(p['lon'],p['lat'],q['lon'],q['lat'])
    assert gap==5.661 and float(q['lon'])>float(p['lon'])and float(q['lat'])<float(p['lat'])
    assert len(a['osm'])==147 and len(set(t['key']for t in a['osm']))==147
    assert Counter(t['kind'] for t in a['osm']if not t['hold'])=={'quarry':51,'industrial':15}
    assert Counter(t['change']for t in a['osm'])=={'Baseline':72,'Stable':67,'Outline + Tags':3,'Tags':1,'Outline':1,'Added to selection':3}
    assert len(a['yearbook'])==int(tj['unplaced_ids'])==59 and len(year)==74
    assert [r['key']for r in a['yearbook']if r['assessment']=='Project centre']==[p['facility'],q['facility']]
    assert len(a['rights'])==40 and [r['key']for r in a['rights']if r['warning']]==['P23-1','P23-2']
    assert {r['key']:r['prospectus_number']for r in a['rights']if r['prospectus_number']}=={k:t[0]for k,t in numbers.items()}
    assert len(a['fluids'])==9 and sum(bool(r['salt_wt_pct_NaCl_equiv'])for r in a['fluids'])==5
    assert len(read('pages'))==sum(map(len,pages.values()))
    a.update(country=tj,gap=gap)
    put('.json',(pack(a)+'\n').encode())
    print('Tajikistan · 2 centres, 4 disputed positions, 40 rights, 66 outline references, 9 inclusion groups')

def verify(data,records,manifest,original):
    build(data,original)
    assert hashes()==manifest['jilau_audits']
    assert all(t['record']in records for t in read('conflicts'))

if __name__=='__main__':
    from disc import public_data
    assert '--write'not in sys.argv or '--sources'in sys.argv
    build(public_data(),'--sources'in sys.argv)
    if '--poppler'in sys.argv:poppler()
