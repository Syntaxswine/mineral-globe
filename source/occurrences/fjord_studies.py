"""Boundary reconciliation, survey index and source-scale analytical evidence."""
import csv,json,hashlib,re,urllib.parse,functools
from collections import defaultdict,Counter
from pathlib import Path
from pyproj import Geod
import shapely as sh
from shapely.geometry import shape,Point
from shapely.ops import transform
from fjord import (CREDIT,HOME,PLACE,T,D,b,entry,features,fp,j,normstr,pages,records,url,workings)
ROOT=D.parents[2]
NAMES=('workings','permits','pages','links','catalogue','archive','growth','thermal','gas','bulk','sources')
def tab(name):
    with (ROOT/('Vugg-'+name+'.csv')).open(encoding='utf-8-sig',newline='')as f:return list(csv.DictReader(f))
def coords(x):
    if isinstance(x,dict):return [x['lon'],x['lat']]
    return [coords(a) for a in x]
def sketch(g,p):
    # Local offset in metres, relative to the registry point. Source vertices are in the CSV.
    def line(r):
        return [[round(x-p.x,1),round(p.y-y,1)]for x,y in r.coords]
    return [[line(z.exterior),*map(line,z.interiors)]for z in sh.get_parts(g.simplify(.4,preserve_topology=True))]
def permits(sites,queries):
    public={};locs=defaultdict(list)
    for file,a in pages('k(?:no|[0-9-]+)'):
        shapes=dict(features(a))
        for r,h,loc in entry(file,'permit',a,queries):
            no=int(r[0]);k=no,h
            x=shapes[h]
            g=Point(x['lon'],x['lat'])if x['type']=='point'else shape(dict(
               type={'polygon':'Polygon','multipolygon':'MultiPolygon'}[x['type']],coordinates=coords(x['points'])))
            assert g.is_valid and sites[no]['name']==r[1]
            if k in public:assert no==231 and public[k].equals(g)
            public[k]=g
            locs[k].append(loc)
    api={(f['properties']['Uttaksnummer'],f['properties']['Konsesjonsnummer'].replace('/','_')):f for f in records('npermit0')}
    assert len(public)==len(api)==1058
    assert api.keys()-public.keys()=={(661,'KB-361_14')}
    assert public.keys()-api.keys()=={(3680,'KB-302_14')}
    for i,h in sorted(api.keys()|public.keys()):
        key=i,h
        w=sites[i]
        f=api.get(key)
        x=shape(f['geometry'])if f else None
        g=public.get(key)
        note=''
        file='County map'
        if i in (661,5050) and h=='KB-361_14':
            portal=public[5050,h]
            if i==661:assert portal.hausdorff_distance(x)<8e-7
            else:assert portal.hausdorff_distance(x)>.007
            note='Shared permit number. County page labels 5050 but draws the 661 boundary. Use the two service features separately by working ID. The shared link cannot distinguish them.'
            file='National service';g=x
        elif not f:
            assert g.geom_type=='Point'
            note='Only a point on the county page. No polygon returned by the national concession service.'
        else:
            assert g.hausdorff_distance(x)<8e-7,(i,h)
            if not x.is_valid:note='The six-decimal service geometry fails topology. The county polygon passes at source precision.'
        if i==231:note='Akershus and Oslo list the same permit. The two shapes agree.'
        assert g.is_valid
        p=Point(*T.transform(w['lon'],w['lat']))
        m=transform(T.transform,g)
        polygon=g.geom_type!='Point'
        relation=('inside'if m.contains(p)else 'boundary'if m.covers(p)else 'outside')if polygon else 'no polygon'
        draw=sketch(m,p)if polygon else []
        yield dict(id='K'+str(f['id'])if f else 'Eidsnes',number=i,name=w['name'],permit=h.replace('_','/'),site=w['site'],
            feature=f['id']if f else '',rows=' | '.join(locs[key]),basis=file,relation=relation,
            edge_m=round(m.boundary.distance(p),1)if polygon else '',status=w['status'],
            lon=w['lon'],lat=w['lat'],vertices=sh.get_num_coordinates(g),wkt=sh.to_wkt(g,rounding_precision=-1),
            service_valid=x.is_valid if f else '',note=note,
            url=HOME+'data/konsesjoner/'+urllib.parse.quote(h),credit=CREDIT,plot=draw)

DECISIONS={
14:(37,'Stjernøy plus Sibelco Nordic and nepheline syenite. The Yearbook groups it under feldspar.'),
25:(617,'Trælen plus Skaland Graphite and graphite. Do not substitute the closed Skaland listing 111.'),
27:(275,'The Mo i Rana plant cannot be positioned at the extraction point.'),
28:(496,'Retain the previously matched Bjørnevatn site. DMF marks 496 not started and names a property company.'),
63:(275,'Ørtfjell is a Rana Gruber iron mine. A plural Storforshei entry cannot be narrowed to this one working.'),
36:(46,'Titania in Sokndal and Tellnes (Tellenes) ilmenite agree. Keep the conflicting Yearbook county wording. DMF reports other metal ores and does not independently verify nickel.'),
45:(198,'The Snekkevik quartz name agrees. Georg Tveit and Eramet differ. Seek a transfer or operating agreement.'),
49:(13,'Gusdal at Åheim has the right operator and olivine. The plural mines entry could cover additional sites.'),
51:(63,'Elkem Tana and quartz or quartzite in Tana identify Leirpollen. Separate from Mårnes 271 in another municipality.'),
52:(76,'Franzefoss places its Ballangen dolomite extraction at Hekkelstrand. The current municipality is Narvik.'),
55:(1,'Seljeli in Nordland and dolomite agree. SMA Mineral has different legal suffixes, AS and Oy. No corporate equality inferred.'),
56:(92,'Brønnøy Kalk explicitly places Akselberg in Velfjord. It describes calcite marble. Both inventory categories say limestone.'),
57:(120,'Franzefoss limestone at Hamar. The DMF status says no activity despite the Yearbook assumption.'),
58:(99,'Hole and Franzefoss in Innlandet. The company confirms its quarry at Hole in Vestre Toten.'),
59:(165,'Tromsdalen in Verdal and Verdalskalk limestone. Separate from the Hylla works.'),
61:(236,'Possible Visnes quarry group. Lyngstad and the abbreviated company name do not resolve both workings.'),
64:(5136,'Engebø and Sunnfjord plus the named rutile and garnet operator. DMF lists generic metal and industrial classes.')}
PROOF={36:'titania.html',52:'ball.html',56:'brhist.html',58:'hole.html'}
def links(sites):
    book=defaultdict(list)
    for r in tab('Yearbook'):
        if r['code']=='NO':book[r['facility']].append(r)
    for fid,a in sorted(book.items()):
        n=int(fid[3:]);no,note=DECISIONS[n];r=a[0];w=sites[no]
        assert {z['site']for z in a}=={PLACE.get(fid,'GIO-100000129357'if n==28 else '')}
        yield dict(facility=fid,name=r['name'],place=r['place'],operator=r['operator'],
          entries=' | '.join(z['entry']for z in a),commodity=' | '.join(z['commodity']+' · '+z['form']for z in a),
          site=r['site'],decision='Operation link'if fid in PLACE else 'Prior link'if r['site']else 'Held',
          number=no,working=w['name'],note=note,detail=w['url'],url=url(PROOF[n])if n in PROOF else r['source'],
          yearbook_sha256=r['sha256'],credit=CREDIT)

BOOK=('npermit1','bv5000','bv10000','bv15000')
def archive_index():
    numbers=set()
    for file in BOOK:
        doc=j(file)
        assert doc['numberMatched']==16850 and doc['numberReturned']==len(doc['features'])
        for f in doc['features']:
            p=f['properties'];number=p['Rapportnummer']
            assert number not in numbers
            numbers.add(number)
            yield dict(report=number,title=normstr(p['Rapporttittel']),municipalities=p['Kommunenummer']or '',
                counties=p['Fylkesnummer']or '',file=file+'.json',feature=f['id'],
                geometry=sh.to_wkt(shape(f['geometry']),rounding_precision=-1)if f['geometry']else '',
                credit=CREDIT)
    assert len(numbers)==16850

@functools.lru_cache(None)
def page(f,n):
    import pypdfium2 as pdf
    with pdf.PdfDocument(str(D/(f+'.pdf')))as doc:
        p=doc[n-1];t=p.get_textpage()
        s=normstr(t.get_text_bounded())
        t.close();p.close()
    return s
def cite(f,n,at):
    name=f+'.pdf'
    text=page(f,n)
    return dict(locator=at,file=name,page=n,url=url(name)+'#page='+str(n),
        page_text_sha256=hashlib.sha256(text.encode()).hexdigest()if text else '',sha256=fp(name))

AREAS=['Skalnoe','Polyarnoe','Dikoe']
def raman():
    s=page('ural',10)
    pieces=re.split(r'((?:КТ|ТК)-[^ ]+)',s)[1:]
    assert len(pieces)==40
    for i,(key,rest)in enumerate(zip(pieces[::2],pieces[1::2]),1):
        t=re.search(r'((?:(?:\d+(?:\.\d+)?|Сл\.|Н\.о\.) ){2}(?:\d+(?:\.\d+)?|Н\.о\.))',rest)
        co,ch,n=t[1].split()
        note=[]
        if i in (2,4):note.append('Same printed identifier in rows 2 and 4. Count rows, uniqueness unresolved.')
        if i==3:note.append('100.4 mol% as printed. No normalization.')
        if i in (2,4,9,10):note.append('Three printed zeros. No positive measured gas fraction here.')
        if i==8:note.append('Table assigns the nitrogen-only row to Skalnoe. Do not transfer it to Polyarnoe from the narrative.')
        if i==19:note.append('All three reported as not detected. No numerical zero assigned.')
        total=round(sum(float(k) for k in (co,ch,n)),3)if all(k[0].isdigit() for k in (co,ch,n))else ''
        yield dict(id='R'+str(i),area=AREAS[0 if i<=8 else 1 if i<=11 else 2],sample=key,
           rock=['Plagiogranite','Quartz metasomatite','Muscovite-biotite gneiss','Garnet-biotite-quartz metasomatite',
              'Biotite gneiss','Microcline leucogranite','Biotite-muscovite leucocratic gneiss granite'][
                 sum(i>n for n in (5,7,8,10,11,15))],host='Quartz',method='Individual gas Raman · Horiba Lab Ram HR 800 · 514 nm · p. 1335',
           unit='mol%',CO2=co,CH4=ch,N2=n,sum_mol_pct=total,note=' '.join(note),
           **cite('ural',10,f'Table 3 · p. 1341 · data row {i} · CO₂, CH₄, N₂'))
def bulk():
    s=page('ural',9)
    pat=r'((?:КТ|ТК)-\S+) '+r' '.join([r'(\d+(?:\.\d+)?|Следы)']*10)
    for i,match in enumerate(re.finditer(pat,s),1):
        key,co,w,h,n,ch,c,o,h2,ratio,methane=match.groups()
        note={7:'H₂O is 540 in the table and 550 in the paragraph below. Preserve both readings.',
              17:'Starred 800 °C extraction. The C, O, H columns sum to 120.00. Do not renormalize or merge with row 16.'}.get(i,'')
        yield dict(id='B'+str(i),area=AREAS[0 if i<=6 else 1 if i==7 or 12<=i<=18 else 2],sample=key,
            material='Quartz separate'if i<=11 else 'Whole rock',method='Gas chromatography',release_C=800 if i==17 else 600,
            CO2_mg_kg=co,H2O_mg_kg=w,H2_mg_kg=h,N2_mg_kg=n,CH4_mg_kg=ch,C_mol_pct=c,O_mol_pct=o,H_mol_pct=h2,
            CO2_over_CO2_H2O=ratio,CO2_over_CH4=methane,note=note,
            **cite('ural',9,f'Table 2 · p. 1340 · data row {i} · mg/kg, mol%, ratios'))
# Nonempty Th or salinity populations only. Dashes and ditto cells preserve the printed symbols.
THERMAL="""КТ-1/12 В 170–285 0.2–5.3
КТ-2/12 П — 6.5–18.6
КТ-2/12 В 96–180 3.4–9.2
КТ-4/12 П 133–323 4.8–7.8
КТ-4а/12 П,ПВ 122–168 4.5
КТ-4а/12 В blank 8.4–13.3
КТ-5/12 П,ПВ 150–298 0.4–2.6
КТ-7а/12 П 124–219 5.9–10.4
КТ-7а/12 В 180 2.1
КТ-7б/12 П blank 11.7
КТ-7б/12 В 155–260 12.9–13.9
КТ-8/12 В 184 2.6
КТ-9/12 В 140–250 6.0–16.9
КТ-10/12 В 146 13.4
КТ-11/12 П 139–262 1.7–5.1
КТ-14/12 П,ПВ 150–158 3.7
КТ-14/12 В 125–138 17.8–19.5
КТ-15/12 П 150–225 1.4–8.4
КТ-16/12 П 270–280 1.2
КТ-18/12 П 152–235 6.5–13.9
ТК-20/14 П,ПВ » 11.7–16.0
ТК-20/14 В 164–186 14.7–16.0"""
def thermal():
    s=page('ural',5)
    for i,r in enumerate(THERMAL.splitlines(),1):
        k,gen,th,salt=r.split()
        sample=re.split(r'(?:КТ|ТК)-',s.split(k)[1])[0]
        a=sample.split(' В ')[-1]if gen=='В' else sample.split(' В ')[0]
        assert salt in a and (th=='blank'or th in a.replace(' ','')),(i,a)
        yield dict(id='H'+str(i),area=AREAS[0 if i<=7 else 1 if i<=15 else 2],sample=k,host='Quartz',
            generation={'П':'Primary','П,ПВ':'Primary and pseudosecondary','В':'Secondary'}[gen],Th_C=th,wt_NaCl_eq=salt,
            note='Total homogenization is not a trapping temperature. No individual Raman assignment.',
            **cite('ural',5,f'Table 1 · p. 1336 · {k} · {gen} · total Th and salinity'))

GROWTH=[
(52,'Quartz','Native silver','Replacement','Sometimes in quartz. No universal order for every quartz generation.'),
(52,'Pyrite','Native silver','Replacement','Less frequent than in quartz. Plate I photo 1.'),
(52,'Older sulfides','Native silver','Replacement','Plate I photo 2. Group-level observation.'),
(52,'Native silver','Younger sulfides','Veins through silver','Plate II photos 3 and 4.'),
(52,'Native silver','Ni–Co arsenides','Veins and coatings','Plate II. Calcite also occurs in the veins.'),
(52,'Native silver','Pyrrhotite','Coating','On silver crystals or smaller portions.'),
(52,'Native silver','Chalcopyrite','Coating','Occasional. The same age as other coatings is not required.'),
(57,'Argentite I','Native silver','Replacement','Earlier sulfide generation. Remnants occur within silver.'),
(57,'Native silver','Argentite II','Replacement','Younger coatings. Preserve the historical phase name in both generations.'),
(63,'Native silver','Niccolite','Veinlets','The author infers order from small veins entering or crossing silver.'),
(72,'Pyrite','Calcite','Replacement','Occasional. Pyrite may span much of mineralization.'),
(72,'Pyrite','Argentite, unspecified','Replacement','No generation assigned in this sentence.'),
(72,'Marcasite','Native silver','Replacement','Kongens grube at 520 m. Graphic texture, Plate VI photos 11–12.')]
def growth():
    for i,(p,u,v,how,note)in enumerate(GROWTH,1):
        yield dict(id='G'+str(i),area='Kongens grube'if i==13 else 'Kongsberg district',site='',earlier=u,later=v,texture=how,note=note,
              **cite('neumann',p,'Neumann 1944 · NGU 162 · p. '+str(p-1)))
    yield dict(id='G14',area='Ringnes · Flesberg',site='DMF-356',earlier='Quartz veins',later='Silver-bearing calcite veins',
         texture='Tentative field interpretation',note='The 1996 account says the quartz veins appear older. Their transverse strike alone cannot determine age. No order assigned to the other listed minerals.',
         **cite('BV4688',2,'World Wide Minerals · 1996 report dated 6 Jan 1997 · last paragraph · © DMF'))
def archive(index,sites):
    m={r['report']:r for r in index}
    geod=Geod(ellps='WGS84')
    for key,n,i,at,note in [
     ('BV4688',2,356,'1996 account, heading and first paragraph','Names Ringnes, Flesberg and claim 18/1988. Pumped from −40 to −55 m. The team reported a previously unmapped stope. Strong name and district evidence despite the distant catalogue point. The company suffix differs.'),
     ('BV4688',5,356,'1995 account, heading and opening paragraph','Heading spells Rignes. Same claim 18/1988. Pumping began 11 June 1995. Over three months the water fell to about 40 m below the Klaus adit. Volume units as printed are suspect. No present water level.'),
     ('BVK4711',1,356,'Søndre Vinoren · profile · Bilag 181','May 1954. The lower sketch labels Ringnesgangen and Klaus stoll. A vein and a named level corroborate the district. No surveyed tie from this section to a modern portal.'),
     ('BVK4709',1,207,'Norske Løve · profile · Bilag 179','May 1954. Three numbered surface openings, a Klaus adit label and levels down to 400 m. A vertical section cannot locate each opening on a globe.'),
     ('BVK14465',1,207,'Søndre Vinoren · drawing 11.2','The 1:200 sheet distinguishes western, middle and eastern bands. The registry point cannot identify any particular opening.'),
     ('BVK4699',1,207,'Vinoren field · title and gridded plan','The catalogue describes the adit toward Norske Løve. Keep the archive position separate from the other mapped workings.')]:
        r=m[key];w=sites[i];p=sh.from_wkt(r['geometry'])
        distance=geod.inv(w['lon'],w['lat'],p.x,p.y)[2]
        yield dict(id=key+'-'+str(n),area='Flesberg',title=r['title'],site=w['site'],report=key,
            lon=p.x,lat=p.y,distance_m=round(distance),note=note,**cite(key,n,at),credit=CREDIT)
    for key,f,at,title,note in [
      ('FM','fmm','Fersman Museum · systematic collection 45305 · revision 123199','Mount Bukuka · specimen 1-45305','The museum describes flattened wolframite crystals to 7 cm with molybdenite rosettes to 1 cm on hornfels. Specimen 30 × 19 × 12 cm. Association only. No sequence, pit or fluid identity.'),
      ('EX','ark','Fersman Museum · case 15-2 · 1-45305','Display to catalogue','The display lists Mount Bukuka wolframite and links directly to the systematic record. These are two views of one object.'),
      ('DR','bukk','Mineral finds · wolframite · 45305','G. Morozov · 1947','The caption associates the same specimen number and mineral pair with G. Morozov and 1947. It does not specify collection versus accession date. The separate approximately 10 cm crystal has a question mark and no matching number.'),
      ('MA','mor','1947 chronology · specimen 45305','Repeated caption','Same caption tradition as the locality list. Do not count as a second sample or independent confirmation of the date.'),
      ('BK','bukt','NedraDV · geology · reserve history','Open workings and underground mining','The account dates open working to 1914 and underground mining to the 1930s. The 18 refers to years of reserves. Inventory 7858 and protocol 1344 remain leads for the plans.'),
      ('PL','bukt','NedraDV · 1988–90 exploration · inventory 16329','Separate placer survey','Khozev and the Sherlovogorskaya party surveyed nearby tungsten placers. No basis to transfer their positions to the stockwork.')]:
        name=f+'.html'
        yield dict(id=key,area='Bukuka',title=title,site='',report=key,lon='',lat='',distance_m='',note=note,
            locator=at,file=name,page='',url=url(name),page_text_sha256='',sha256=fp(name),credit='See source')
    for k,t in enumerate(tab('Bukuka-trace')):
        if t['item'] in ('3/56','Buk-4'):
            yield dict(id='P'+str(k),area='Bukuka',title=t['item'],site='',report=t['item'],lon='',lat='',distance_m='',
                note=t['evidence']+' '+t['limit'],locator=t['locator'],file=t['source'],page=t['pdf_page'],
                url=t['page_url'],page_text_sha256=t['page_text_sha256'],sha256=t['pdf_sha256'],credit='Vugg-Bukuka-trace.csv')

def sources(queries,archive_rows):
    files={q['file']for q in queries}|{r['file']for r in archive_rows if r['credit']!='Vugg-Bukuka-trace.csv'}
    files.update(PROOF.values())
    files.update(('nwfs.json','nmunicipal.zip','npermit0.json','dmflicense.html','ural.pdf','neumann.pdf'))
    files.update(f+'.json'for f in BOOK)
    for f in sorted(files):
        yield dict(file=f,url=url(f),accessed_utc=b(f+'.time').decode(),sha256=fp(f),bytes=len(b(f)),
            credit=CREDIT if 'dirmin.no/'in url(f) else '© Kartverket'if f=='nmunicipal.zip'else 'See publication')
    for r in archive_rows:
        if r['credit']=='Vugg-Bukuka-trace.csv':
            yield dict(file=r['file'],url=r['url'].split('#')[0],accessed_utc='',sha256=r['sha256'],bytes='',credit=r['credit'])

def datasets():
    q=[]
    sites=workings(q)
    catalogue=list(archive_index())
    archive_rows=list(archive(catalogue,sites))
    return dict(workings=list(sites.values()),permits=list(permits(sites,q)),pages=q,links=list(links(sites)),
       catalogue=catalogue,archive=archive_rows,growth=list(growth()),thermal=list(thermal()),gas=list(raman()),
       bulk=list(bulk()),sources=list(sources(q,archive_rows)))
def compact(d):
    omit={'sha256','page_text_sha256','credit','yearbook_sha256','wkt'}
    return {k:[{c:str(t)if c!='plot'else t for c,t in r.items()if t!=''and c not in omit}for r in rr]
        for k,rr in d.items()if k not in ('catalogue','pages','sources')}
def build(table):
    d=datasets()
    for k,rows in d.items():
        table('Vugg-Fjord-'+k+'.csv',[{c:v for c,v in r.items()if c!='plot'}for r in rows])
    return compact(d)
