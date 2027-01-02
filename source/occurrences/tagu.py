"""Southern Myanmar and Cambodian survey evidence. No registry point is moved."""
from collections import Counter, defaultdict
from pathlib import Path
import re, csv, io, sys, math, json, zipfile
from disc import root, ref, sha
from lampang import pack
d=Path('atlas36/th49')
read=lambda k:ref('Tagu-'+k)
norm=lambda s:' '.join(s.split())

def put(s,raw):
    p=root/('Vugg-Tagu'+s)
    if '--write'in sys.argv:p.write_bytes(raw)
    assert p.read_bytes()==raw,p

def table(k,rows):
    out=io.StringIO()
    writer=csv.DictWriter(out,fieldnames=rows[0],lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    put('-'+k+'.csv',out.getvalue().encode())

def sources():
    import fitz
    files=[]
    pages=[]
    pdfs={'mm52':[1,3,58,91,103,*range(164,200)],'tag52':[5,6,14,15,16,17,18,19,21],'maas52':[1,4,11,12,13,14],'land51':list(range(1,12))}
    for key,numbers in pdfs.items():
        with fitz.open(d/(key+'.pdf')) as doc:
            assert not doc.is_repaired
            for n in numbers:
                raw=norm(doc[n-1].get_text()).encode()
                pages.append(dict(file=key+'.pdf',pdf=n,pymupdf=fitz.VersionBind,text_sha256=sha(raw)))
    for k in [*[k+'.pdf'for k in pdfs],'tn52.html','mmhdx52.json','mmadmin52.zip','../th48/th.zip']:
        raw=(d/k).read_bytes()
        files.append(dict(key=Path(k).name,url=(d/(k+'.url')).read_text('utf8').strip(),bytes=len(raw),sha256=sha(raw)))
    table('sources',files)
    table('pages',pages)
def edges(p):
    import numpy as np,cv2,fitz
    pm=p.get_pixmap(matrix=fitz.Matrix(2,2),colorspace=fitz.csGRAY)
    a=(np.frombuffer(pm.samples,np.uint8).reshape(pm.height,pm.width)<203).astype('uint8')
    def bands(a,frac):
        v=cv2.dilate(cv2.erode(a,np.ones((1,24),np.uint8)),np.ones((8,1),np.uint8)).mean(axis=1)
        t=np.where(v>frac)[0]
        return [float(round((t0.mean()-.5)/2,1))for t0 in np.split(t,np.where(np.diff(t)>1)[0]+1)if len(t0)]
    return bands(a,.24),bands(a.T,.24)
def extract(mm,grid):
    for n in range(164,200):
        p=mm[n-1]
        ys,xs=grid[str(n)]
        assert len(xs)==9
        w=[(x+3,(y+v)/2,t)for x,y,u,v,t,*_ in p.get_text('words')]
        for j,(y,h) in enumerate(zip(ys[1:],ys[2:]),1):
            row=[' '.join(t for x,v,t in w if l<=x<r and y<=v<h)for l,r in zip(xs,xs[1:])]
            yield f'{n}-{j}',row
def listings(rows):
    mineral=''
    for key,r in rows.items():
        if r[0]and r[0][0].isupper():
            mineral=' '.join(r).strip().title()
            continue
        if key in ('165-1','181-11'):continue
        split={
            '165-4':[['8','','Shan',"22°28'","96°34'"],['9','Mong Yai','Shan',"22°00’","98°05'"]],
            '194-4':[['276','Hermyingyi Mines','Thanin- tharyi',"14°15'","98°35'"],['277','Hnantazuk','Kayin','15°3L',"98°31'"]],
            '182-2':[['160','Khamaung Taung','Thanin- tharyi',"14°04'","98°14'"],['160','Myohaung','Thanin- tharyi',"14°10'","98°14'"]],
            '191-6':[['245','Kyein Chaung Mine','Thanin- tharyi',"11°58'","99°18'30\""],['245','Thandaung Mine','Thanin- tharyi',"11°57'30\"","99°19'30\""]]}
        for j,row in enumerate(split.get(key,[r[:5]])):
            yield key+('ab'[j]if key in split else ''),mineral,row
def fixes():
    # Change OCR glyphs only where the digits can be read on the printed page.
    return {
        '166-15':('',"98°39'"),'167-11':("20°51'",''),'174-12':("26°31'",''),
        '183-17':('',"98°01'"),'184-12':("20°51'",''),'187-11':('11°17′05″',''),
        '189-4':('11°17′05″',''),'189-5':('22°51′',''),'191-10':('11°51′30″',''),
        '192-2':('',"98°31'"),'194-4b':("15°31'",''),'195-1':("14°11'",''),
        '195-4':("14°31'",''),'199-4':("15°51'",'')}
def coord(s):
    if not s or '?'in s or '...'in s:return
    parts=list(map(int,re.findall(r'\d+',s)))
    if len(parts)not in (2,3)or max(parts[1:])>=60:return
    return sum(v/60**i for i,v in enumerate(parts))
def regions():
    import shapely as sh
    with zipfile.ZipFile(d/'mmadmin52.zip')as z:
        polys={s['properties']['adm1_name']:sh.from_geojson(json.dumps(s['geometry']))for s in json.loads(z.read('mmr_admin1.geojson'))['features']}
    for g in polys.values():sh.prepare(g)
    return lambda x,y:[k for k,g in polys.items()if g.covers(sh.Point(x,y))]
def screen(t,where,key):
    ref,name,province,N,E=t
    a,b=fixes().get(key,('',''))
    lat,lon=coord(a or N),coord(b or E)
    regions=where(lon,lat) if lat and lon else []
    reg=regions[0].split(' (')[0]if len(regions)==1 else ''
    old=re.sub(r'[\s\-\xad]','',province.lower()).replace('thanintharyi','tanintharyi').replace('bogo','bago')
    hold=''
    if not name:hold='Unnamed continuation'
    elif not(lat and lon):hold='Missing or uncertain coordinate'
    elif key in ('167-7','181-1','186-8','197-4'):hold='Degree or minute mark ambiguous'
    elif not reg:hold='Outside or ambiguous at ADM1'
    elif reg.lower()not in old:hold='Check division'
    return lat,lon,' / '.join(regions),hold

def assessed():
    # Each row is a reading of the grade and description cells, not a mine-status inference.
    notes="""164-6 quantity Production in 1916. Preserve 1.000 tons as printed until the separator is confirmed.
164-7 rate The prewar figure of 40 tons per month appears by the Karen deposit. Keep it apart from the reserve.
165-10 uncertain The 1908 figure of 1.000 tons has no clear category or decimal convention.
166-5 extraction Earlier antimony mining reported. No quantity.
167-4 quantity The account reports 160 t of barite extracted before the war. The year is unspecified.
167-17 association Beryl in the granite of a tin and tungsten mine. No beryl recovery established.
167-18 association Beryl in a wolfram mine. No beryllium production established.
168-8 association Native bismuth in ruby mine debris. No bismuth recovery established.
168-16 extraction Chromite concentrates from alluvium. Associated nickel and manganese are separate leads.
170-13 quantity Copper matte through 1940. The copper metal figure reads 68.510 tons. Check separator before normalization.
171-9 association Copper minerals in old gold workings. The extraction evidence is for gold.
172-4 association Covellite in a mine. The passage gives no copper production.
172-8 association The entry describes gold mining in the copper section. Compare 173-2.
172-14 quarry Quarry remains attributed to Letya & Co. The purpose of quarrying is open despite the fluorite veinlets.
173-2 extraction Gold mining between 1898 and 1902. Compare the copper entry at 172-8.
175-19 workings Legacy stream workings. Two unnamed lines follow with similar language.
175-20 workings Unnamed stream workings. Identity unresolved.
175-21 workings Unnamed stream workings. Identity unresolved.
177-5 extraction Earlier working of the river area. No specific pit identified.
181-3 quantity Already removed ore totals 7,000 tons with 47–61% Fe. No recovery percentage.
181-4 rate Iron ore workings include quarry, adit and shaft remains. Reported 1,300–1,500 tons per month. A named operation ended by 1930.
181-8 workings Prewar open pits attributed to Burma Corporation.
181-9 quantity Prewar recovery of 1,700 tons of ore grading 56–57% Fe.
181-10 exploration Test pit at Pangpet. Evidence of exploration only.
181-12 workings Old pits in hematite and limonite.
182-6 uncertain Historical extraction is conjectural. Do not interpret the 3,000 metric tons as output.
183-5 extraction Past pyrite mining for sulfur.
183-6 workings Workings in quartzite near copper carbonate. Product unclear.
183-8 workings Earlier silver and lead mines.
183-14 extraction The entry specifically reports working of galena.
183-16 workings A former lead mine with galena and cerussite.
184-1 workings Older silver workings along a fault.
184-3 workings A silver working in granite. Commodity association with galena.
184-6 workings Dump associated with an earlier working.
184-8 workings Workings in dolomitic rock. Compare the second Nam Un entry.
184-9 workings Old mine in quartzite. Sharing the Nam Un name does not settle identity.
184-10 workings Abandoned pits and a trench. Galena in calcite.
184-11 district Theingon and Ywahaung are separate mine names in an area account. No additional pins.
184-15 quantity The 1956 figure of 36 tons refers to ore, with no contained metal mass given.
185-3 workings Old workings near galena veins.
185-4 stock Hand-sorted ore near a pit, 20 tons. Treat as a stock observation.
185-7 workings Older workings with galena and barite.
185-8 workings Pit described as abandoned.
185-10 workings Earlier silver workings. Do not assign all associated metals as products.
185-14 processing Slag dump. Smelting evidence cannot establish the source mine.
185-16 workings Previous workings at a lead and zinc occurrence.
186-1 district Adits and trenches, slag and nearby Kat Maw lead mines. The entry may describe multiple places.
186-8 quantity Mining in 1890 and reopening in 1966. The production statement includes 2463 and 143 tons without a clear split.
186-9 workings Adits and rail infrastructure at old workings.
186-16 quantity Manganese extraction printed as 2.000 tons. Separator unresolved.
187-4 quantity The manganese account reports 5,700 tons extracted through 1956. A single assay cannot convert this into metal output.
188-4 quantity Extraction of 1,390 tons appears alongside a much larger reserve. Keep these categories separate.
190-6 exploration Prospecting pit with wolfram. Recovery unconfirmed.
190-8 workings Earlier wolfram workings.
190-10 extraction Modest rainy season output near Tuttwe. Approximate quantity only.
190-11 rate Monthly mixed tin and tungsten concentrate label without a legible number.
190-15 quantity The 246 tons of tin concentrates cover the entire 1938–1959 interval.
191-1 workings Alluvial tin working below pegmatite.
191-2 quantity The 1939 tin concentrate figure is attributed to Island Tin Syndicate.
191-4 workings Small tin workings.
191-6a shared Shared 1959 line with Thandaung. Wet season 1–1½ tons of tin concentrate, dry season about 1,500 pounds. Allocation unresolved.
191-6b shared See 191-6a. One shared seasonal report across two mine names. Do not duplicate the quantities.
191-7 quantity Alluvial workings. Visual check of the fraction on PDF 191 gives 8½ tons.
191-8 quantity The 31 tons of reported tin concentrate came from alluvium east of the veins. Year unspecified.
192-2 extraction Mining of cassiterite is explicit.
193-1 quantity The 1956 glyph reads ½ ton of wolfram concentrate on the page.
193-4 quantity Pits and adits. A separate dry season rate is 6–10 tons per month. The 1937 product wording leaves the tin basis open.
193-7 extraction Tin concentrate production. The occurrence of wolfram lodes does not establish recovery.
193-8 district Several small mines named in the area including Kombay and Kanbauk. No separate positions.
193-12 rate Three adits. Circa 1955 maximum about 30 t of wolfram concentrate, apparently per month.
196-5 workings Tin workings.
197-10 district Producing mines reported for the area. No count or individual positions.
199-3 workings Alluvial tin workings.
199-4 workings Small working in sedimentary rocks above granite."""
    out={}
    for line in notes.splitlines():
        k,kind,detail=line.split(' ',2)
        assert k not in out
        out[k]=(kind,detail)
    return out

def output(rows):
    # Commodity codes retain the source wording. Do not sum concentrates and elemental amounts.
    codes={'O':'ore','S':'Sn concentrate','W':'W / wolfram','T':'tin / Sn','C':'cassiterite','WC':'W concentrate',
           'M':'mixed concentrates','U':'concentrates, unspecified','B':'Sn concentrate with Bi','WF':'wolframite'}
    raw="""184-15 1956 O=36
190-9 1939 S=3.5
190-12 1950–1953 W=238
190-15 1938–1959 S=246
191-2 1939 S=86
191-7 1939 S=8.5
191-12 1939 W=69 S=72
192-1 1939 S=24 S=18.5 M=18.5
192-5 1939 S=39 W=159
192-7 1939 S=500 S=64
192-8 1939 S=150
192-11 1939 S=12
193-1 1956 WC=0.5
193-4 1937 T=98 WC=125
193-5 1937 W=27 S=9
193-9 1937 W=15 S=7
193-11 1937 W=15 S=7
194-2 1939 S=469
194-3 1939 S=571.41 S=222
194-4a 1917 U=1051
194-4a 1939 T=127 WC=345
194-4b 1937 W=12
194-5 1937 WC=99
194-6 1937 W=197 S=80
194-8 1937 T=55 W=33 M=18
194-10 1938 S=115.35 B=117.55 WC=212.62
194-10 1958 S=16.53 M=163.57
195-1 1937 S=17
195-2 1937 WC=34
195-3 1937 W=32 S=4
195-4 1937 W=78 C=1.5
195-6 1957 W=25 S=4
195-8 1937 C=510 W=25
195-9 1917 M=100
195-9 1937 C=70 W=323
195-10 1937 WF=74 S=38
195-11 1939 W=196 T=156
196-2 1937 W=69 S=5
196-3 1937 C=20 W=13
196-7 1937 WC=28
196-9 1937 C=29
196-12 1918 T=22
196-14 1937 C=10 W=9 M=23
197-1 1937 W=67 S=38
197-2 1937 C=16 W=11 M=13
197-3 1939 WC=285
197-3 1948 WC=58
197-3 1956 WC=56
199-7 1938 M=4646 T=1784 W=1494"""
    notes={'192-1':'Two Sn entries and a mixed figure. Repetition in print, do not sum.',
           '192-7':'Two operators in order of appearance. Attribution of second product follows context.',
           '194-3':'Two amounts printed with a plus sign.',
           '194-4a':'First site in a shared row, description column.',
           '194-4b':'Second site in a shared row, grade column.',
           '193-9':'Same quantities as Egani. Distinct lines pending identity review.',
           '193-11':'Same quantities as Dahchaung. Distinct lines pending identity review.',
           '199-7':'Mixed concentrate and metal figures may overlap. No addition.'}
    result=[]
    for line in raw.splitlines():
        k,year,*amounts=line.split()
        data=' '.join(rows[k.rstrip('ab')][6:]).replace(',','')
        assert year[:4]in data,(line,data)
        for i,part in enumerate(amounts,1):
            product,v=part.split('=')
            if (k,v)not in [('191-7','8.5'),('193-1','0.5'),('190-9','3.5'),('192-1','18.5'),('195-4','1.5')]:
                assert re.search(r'(?<![\d.])'+re.escape(v)+r'(?!\d)',data),(line,v,data)
            result.append(dict(key=f'{k}-{year[:4]}-{i}',atlas=k,period=year,sequence=i,product=codes[product],
                               tons_as_reported=v,review=notes.get(k,'')))
    assert len({t['key']for t in result})==len(result)
    table('production',result)
    return {t['atlas'] for t in result}

def atlas():
    import fitz
    with fitz.open(d/'mm52.pdf')as doc:
        grid={str(n):edges(doc[n-1])for n in range(164,200)}
        rows=dict(extract(doc,grid))
        assert '1978' in doc[198].get_text() and len(rows)==563
    products=output(rows)
    readings=assessed()
    places=regions()
    entries=[]
    for k,commodity,t in listings(rows):
        docid=k.rstrip('ab')
        raw=rows[docid]
        n,j=docid.split('-')
        label,name,state,N,E=t
        lat,lon,adm,hold=screen(t,places,k)
        text=' '.join(raw[6:])
        signal=re.findall(r'(?i)\b(?:produced|producer|produces|producing|production|workings?|worked|mining|mined|extract\w+|shafts?|adits?|tunnels?|dredg\w+|output|exploited)\b',text)
        case,review=readings.get(k,('',''))
        assert not signal or case or k in products,k
        code='Reported output'if k in products else 'Activity review'if case else ''
        entries.append(dict(key=k,pdf=n,printed=int(n)-16,band=j,top=grid[n][0][int(j)],reference=label,
            locality=name,division=state,heading=commodity,north=N,east=E,read_n=fixes().get(k,('',''))[0],
            read_e=fixes().get(k,('',''))[1],modern=adm,hold=hold,site=''if hold else 'TGB-'+k,
            lat=''if hold else f'{lat:.6f}',lon=''if hold else f'{lon:.6f}',activity=code,evidence=case,review=review,
            keywords=' '.join(dict.fromkeys(signal)),row_sha256=sha(pack(raw).encode())))
    table('atlas',entries)
    print(len(entries),Counter(t['hold'] for t in entries),Counter(t['activity'] for t in entries))


def khmer():
    """Read every numbered Ministry entry. Do not infer tenure identity from a coordinate transformation."""
    import fitz, shapely as sh, pyproj, statistics
    with fitz.open(d/'land51.pdf')as doc:
        pages=[norm(p.get_text())for p in doc]
    L=' '.join(pages)
    seq=list(re.finditer(r'(?<![\d/-])(\d{1,2})- *',L))
    parts=seq[:33]+seq[37:] # four internal numbers in item 33
    assert [int(m[1])for m in parts]==list(range(1,48))
    pnums=[2]*4+[3]*7+[4]*4+[5]*7+[6]*4+[7]*5+[8]*3+[9]*6+[10]*6+[11]
    plan="""1 71 Borkeo
2 192 Borkeo
3 33 Lomphat
4 191 Sen Chao
5 7 Samlot
6 8 Anlong Krapeu–Prekbey
7 9 Phnom Trop
8 309 Banlung
9 186 Phnom Dek
10 24 Koh Kgne
11 36 Phnom Ker
12 1 Phnom Chi
13a 29 Phnom Kos Keo
13b 28 Phnom Thmor
14 25 Pu Chu Leu
15 41 Antrong
16 43 Phnom Kouch
17 44 Phnom Rohav
18 212 Dak Dam
19 - Dak Dam · border
20 45 Mesam
21 275 O Tron
22 38 Banteay Ampil
23 35 Banteay Ampil
24a 37 Thalabariwat 1
24b 27 Thalabariwat 2
25 39 Memut
26 26 Talat
27 15 Phnom Loang
28 60 Trapeang Prasat / Anlong Veng
29a 16 Phnom Touk Meas West 1
29b 17 Phnom Touk Meas West 2
30 18 Phnom Totung
31 19 Bos Dambang
32 20 Phnom Touk Meas East
33a 21 Phnom Damrei
33b 32 Phnom Sor
33c 22 Phnom Bak
33d 23 Phnom Prasat Rognieng
34 - Ayesen
35 34 Svay Chreah
36 30 Kraing Skea
37 6 Mong Kantrop
38 31 Rumduol
39 5 Khvav · 39
40 4 Khvav · 40
41 3 Khvav · 41
42 13 Phnom Prak
43 14 Sam Rong
44 10 Phnom Takry
45 12 O Tatok
46 11 Phnom Kambot
47 61 Thalabariwat"""
    notes={
      4:'Same area name and operator. Shape differs.',
      8:'C and D give 15 9400. The implied north edge extends well beyond Cambodia. Verify the printed digits.',
      9:'Phnom Daek is a locality candidate. Also compare ODC 42. Neither establishes the boundary of the later USGS mine.',
      11:'B and C repeat exactly. Tracing the print would remove a corner. The ODC shape differs.',
      18:'Only an approximate locality symbol in the selected record.',
      19:'B and C use the Vietnam border instead of one numeric axis each. No boundary interpolated.',
      22:'The printed row order crosses the polygon. Perimeter E–F–J–I is a geometry hypothesis.',
      25:'DMS. Trace A–C–B–D to avoid a crossing. Tested as WGS 84 for comparison. Original datum unresolved.',
      31:'Two northings disagree. Compare the separate Kampot reconstruction and D-090.',
      34:'J and J-prime have the same coordinate. Check the eastern boundary before use.',
      41:'C prints 4 42 with raised 900. Test 442900 only as the continuation of B. See items 39 and 40 for local controls.'}
    a={t['key']:t for t in ref('Mekong-areas')}
    proj=pyproj.Transformer.from_crs(4326,32648,always_xy=True).transform
    results=[]
    corners=[]
    for line in plan.splitlines():
        key,odc,name=line.split(' ',2)
        i=int(key.rstrip('abcd'))
        n=pnums[i-1]
        b=L[parts[i-1].end():parts[i].start() if i<47 else None]
        party=b.split(':')[0].strip()
        assert len(party)<100 and '(Agreement' in b,key
        if i==13:b=b.split('B/ Phnom Thmor')[int(key[-1]=='b')]
        if i in (24,29):b=b.split('2nd AREA:')[int(key[-1]=='b')]
        if i==33:b=re.split(r'[1-4]- Phnom',b)[ord(key[-1])-96]
        product=next(v for ids,v in [
            (range(1,8),'Gemstones'),([10,12,25],'Gold'),([18,19],'Bauxite'),([26,28],'Coal'),
            ([27,29,30,31,32,33],'Limestone'),([34],'Quartz sand'),([35,36,38],'Granite for marble production'),
            ([37],'Rock'),([39,40,41,43],'Laterite'),([45,47],'Ilmenite'),(range(1,48),'Metallic minerals')]if i in ids)
        mode='Exploration and exploitation'if 8<=i<=26 or i in (28,42,44,45,46,47)else 'Quarry and use'if product=='Limestone'else 'Exploitation'
        def dms(s):return sum(int(t)/60**j for j,t in enumerate(re.findall(r'\d+',s)))
        raw=re.findall(r'\b([A-Z](?:1|’)?) (\d \d{4,5}) (\d{2} \d{4})\b',b)
        if i==19:raw+=[('B','Border','13 7800'),('C','7 5800','Border')]
        if i==25:raw=re.findall(r'([A-D]) (\d+o\d+’\d+”) (\d+o\d+’\d+”)',b)
        assert len(raw)>2 and len(raw)==len(set(t[0]for t in raw)),(key,raw)
        raw.sort()
        if i in (22,25,29,32):
            order={22:'EFJI',25:'ACBD',29:'ABJIHEFGKLMN',32:'ABCHIJ'}[i]
            raw.sort(key=lambda t:order.index(t[0]))
        if key=='33c':notes[33]='Phnom Bak versus Phnom Nak. The northern and southern limits differ.'
        elif i==33:notes.pop(33,None)
        target=a.get(odc)
        pts=[]
        for label,x,y in raw:
            if i==25:point=tuple(round(z) for z in proj(dms(x),dms(y)))
            elif 'Border'in (x,y):point=None
            elif i==41 and label=='C':
                assert x=='4 42900'
                point=(442900,1486750)
            else:point=(int(x.replace(' ',''))*10,int(y.replace(' ',''))*10)
            if point:pts.append(point)
            corners.append(dict(key=key+'-'+label,agreement=key,letter=label,printed_e=x,printed_n=y,
                                test_e=point[0]if point else '',test_n=point[1]if point else ''))
        drawn=len(pts)==len(raw) and len(pts)==len(set(pts)) and sh.Polygon(pts).is_valid
        info=dict(key=key,number=i,pdf=n,name=name,party=party,material=product,mode=mode,area=odc if target else '',
                  odc_cites_list=int(bool(target and int(odc)in [*range(1,46),60,61,71,192,275] and odc not in ('2','42'))),
                  order=' '.join(v[0]for v in raw),count=len(raw),ha=round(sh.Polygon(pts).area/1e4,2)if drawn else '',
                  west_east='',south_north='',max_error='',method='',review=notes.get(i,''),outline='')
        if not drawn:info['method']='Open or repeated coordinates'
        elif not target or not target['outline']:info['method']='No comparative outline'
        else:
            outline=json.loads(target['outline'])
            v=outline[0][0][:-1]
            if len(outline)!=1 or len(v)!=len(pts):info['method']='Different vertex counts'
            else:
                def solve(q):
                    delta=[(u-x,v-y)for (u,v),(x,y)in zip(q,pts)]
                    centre=tuple(statistics.median(col)for col in zip(*delta))
                    dist=[math.dist(t,centre)for t in delta]
                    return sum(dist),max(dist),centre
                _,error,(dx,dy)=min(solve(w[j:]+w[:j])for w in (v,v[::-1])for j in range(len(v)))
                info.update(west_east=dx,south_north=dy,max_error=round(error,1),method='Conditional fit'if i==41 else 'Exact after translation'if error==0 else 'Shape differs',
                    outline=pack([[x+dx,y+dy]for x,y in pts]))
        results.append(info)
    table('agreements',results)
    table('vertices',corners)
    print(len(results),len(corners),Counter(t['method']for t in results))

def locations():
    import fitz,pyproj,pyogrio,shapely as sh
    # Original image, not the resampled PDF page. Pixel origin at top left.
    with fitz.open(d/'tag52.pdf')as doc:
        pm=fitz.Pixmap(doc,250)
        assert (pm.width,pm.height)==(1528,2349) and '98◦59′54' in doc[20].get_text()
    where=regions()
    _,_,geom,cols=pyogrio.raw.read('/vsizip/'+(d/'../th48/th.zip').resolve().as_posix()+'/tha_admin_boundaries.gdb',
                                    layer='tha_admin1',columns=['adm1_name'])
    thai=[(k,sh.from_wkb(v))for k,v in zip(cols[0],geom)]
    for k,g in thai:sh.prepare(g)
    geod=pyproj.Geod(ellps='WGS84')
    lat,lon=12+14/60+5/3600,99-6/3600
    out=[]
    def add(key,label,src,locator,y,x,detail,px='',py=''):
        mm=where(x,y)
        th=[k for k,g in thai if g.covers(sh.Point(x,y))]
        assert len(mm)+len(th)==1
        out.append(dict(key=key,title=label,source=src,locator=locator,pixel_x=px,pixel_y=py,lat=f'{y:.7f}',lon=f'{x:.7f}',
            distance_m=round(geod.inv(lon,lat,x,y)[2]),country='Myanmar'if mm else 'Thailand',region=(mm+th)[0],
            site='TGA-'+key if px else '',detail=detail))
    for i,x,y,note in [(1,1230,1864,'Metasediments with silicification. Quartz veins cross the host, with later fault displacement.'),
            (2,531,1888,'Granite. Greisen alteration nearby. Reported elevation 360 m.'),
            (3,489,1844,'Granite. Greisen alteration nearby. Reported elevation 395 m.')]:
        r,g,b=pm.pixel(x,y)
        assert g>220 and max(r,b)<40
        add(str(i),'Tagu · adit '+str(i),'tag52.pdf','5 · Fig. 2B',12+14/60+15/3600*(2226-y)/(2226-1392),
            99-25/3600*(1465-x)/(1465-90),note,x,y)
    add('T3','Tagu · deposit reference','tag52.pdf','21 · Table 3',lat,lon,'12°14′05″ N, 98°59′54″ E. Reference for offsets, no attribution to a specific tunnel.')
    t=next(v for v in read('atlas')if v['key']=='192-5')
    add('UN','Tagu · index 257','mm52.pdf','192 · band 5',float(t['lat']),float(t['lon']),'Minute coordinates shared with the arsenic entry on PDF 166. Same printed reference, uncertain relationship to the newer adits.')
    for k,f in [('MAS','mas'),('MRDS','links')]:
        t=next(t for t in ref('Disc-'+f)if t['key']=='DM-5460700016')
        add(k,t['name'],'Vugg-Disc-'+f+'.csv',t.get('dep_id',t['key']),float(t['lat']),float(t['lon']),
            'Registry assigns Burma. The point falls in Thailand. Retain the source coordinate for review only.')
    assert [v['country']for v in out]==['Myanmar']*5+['Thailand']*2
    table('locations',out)

def districts():
    with zipfile.ZipFile(d/'mmadmin52.zip')as z:
        areas=[s['properties']['adm1_name']for s in json.loads(z.read('mmr_admin1.geojson'))['features']]
    out=[]
    for i,k in enumerate(areas,1):
        pool=[t for t in read('atlas')if t['modern']==k]
        mapped=[t for t in pool if t['site']]
        out.append(dict(key=f'M{i:02}',name=k,entries=len(mapped),headings=len({t['heading']for t in mapped}),
            amounts=sum(t['activity']=='Reported output'for t in mapped),
            other_reviews=sum(t['activity']=='Activity review'for t in mapped),hot=sum(t['heading']=='Hot Springs'for t in mapped),
            held=sum(bool(t['hold'])for t in pool)))
    table('regions',out)

def science(original):
    # Htun et al. Table 2. Pair endpoints by monotonicity only. No inferred joint sample distribution.
    fluids=[];checks=[]
    for k,host,kind,n,low,high,mode,a,b,s,z in [
        ('GA','Granite','Liquid-rich',89,230,370,280,-1.7,-7.1,2.9,10.6),
        ('GB','Granite','Vapor-rich',34,310,390,350,-4.2,-8.4,6.7,12.2),
        ('GC','Granite','Carbonic',61,270,405,330,9.1,7.1,1.8,5.6),
        ('MA','Metasediments','Liquid-rich',113,140,330,230,-.6,-5.8,1.1,8.9),
        ('TE','Thmei North','Early',0,300,415,None,None,None,2.2,8.3),
        ('TL','Thmei North','Late',0,185,233,None,None,None,3.39,6.45)]:
        co=k=='GC'
        src='tag52.pdf'if n else 'tn52.html'
        group=kind+(' · '+k[-1]if n else '')
        loc='PDF 18 · Table 2, '+host+' '+k[-1]+', PDF 18–19 for peak'if n else 'Table 3 · '+kind
        fluids.append(dict(key=k,source=src,locator=loc,quartz_in=host,population=group,n=n or '',temperature='Total Th'if n else 'Reported temperature',
            low_C=low,high_C=high,peak_C=mode,Tice_C=f'{a} to {b}'if n and not co else '',Tm_clath_C='7.1 to 9.1'if co else '',
            Tm_CO2_C='−59.5 to −56.8'if co else '',Th_CO2_C='28.3 to 31.1'if co else '',
            salt_min=s,salt_max=z,unit='wt% NaCl equivalent'if n else '% salt, basis unknown'))
        if not n:continue
        def salt(t):
            if co:return 15.52022-1.02342*t-.05286*t*t
            d=-t
            return 1.78*d-.0442*d*d+.000557*d**3
        for label,temp,published in [('low',a,s),('high',b,z)]:
            lo,hi=sorted([salt(temp+.05),salt(temp-.05)])
            checks.append(dict(key=k+'-'+label,population=k,phase='Clathrate'if co else 'Ice',melt_C=temp,printed=published,
                replay=round(salt(temp),5),delta=round(salt(temp)-published,5),rounded_low=round(lo,5),rounded_high=round(hi,5),
                match='Direct'if round(salt(temp),1)==published else 'Rounding possible'if lo<=published+.05 and hi>=published-.05 else 'Unexplained'))
    table('fluids',fluids)
    table('replay',checks)
    if original:
        import fitz
        from lxml import html
        with fitz.open(d/'tag52.pdf')as doc:
            t=norm(doc[17].get_text())
            for entry in ('230~370 −1.7~−7.1 N = 89 2.9~10.6','310~390 −4.2~−8.4 N = 34 6.7~12.2',
                '−59.5~−56.8 7.1~9.1 28.3~31.1 270~405 N = 61 1.8~5.6','140~330 −0.6~−5.8 N = 113 1.1~8.9'):
                assert entry in t,entry
        tn=html.fromstring((d/'tn52.html').read_text('utf8')).xpath('//table')
        assert 'Main QB stockwork, A, B ~300–415' in norm(tn[2].text_content())
        assert all(v in norm(tn[3].text_content())for v in ['Early 300–415 °C 2.2–8.3%','Late 185–233 °C 3.39–6.45%'])
    evidence=[
      ('14–15 · Fig. 10B,J','Replacement','Cassiterite','Wolframite','Observed oxide replacement.'),
      ('14–15 · Fig. 10B,I','Fracture fill','Wolframite','Chalcopyrite','The sulfide fills cracks in the oxide.'),
      ('15 · Fig. 10C,K,L','Replacement','Cassiterite','Sphalerite','Chalcopyrite blebs also present.'),
      ('15 · Fig. 10L','Replacement','Cassiterite','Chalcopyrite','Both sulfides can replace the same earlier oxide.'),
      ('15 · text below Fig. 10','Replacement','Wolframite','Sphalerite','The prose names both oxides. Panel captions focus on cassiterite.'),
      ('14–15 · Fig. 10H,I','Rim replacement','Chalcopyrite','Covellite','Restricted to grain edges.'),
      ('14 · pyrite description','Veinlets','Wolframite','Pyrite','Only the veinlets in massive oxide carry an order.'),
      ('14 · pyrite description','Intergrowth','Pyrite','Chalcopyrite, sphalerite, molybdenite','No internal order assigned.'),
      ('15 · text below Fig. 10','Inferred overlap','Sphalerite','Chalcopyrite','The authors infer contemporaneous growth from enclosed blebs.'),
      ('12 · Fig. 14a, caption on PDF 13','Crosscutting','Metasediments','Quartz veins','Adit 1 at Tagu, also called Kontapin.'),
      ('12 · Mineralization','Displacement','Quartz veins','Minor faults','Adit 1. Offsets constrain a later event.'),
      ('Table 2 · Early to Main','Proposed stages','Magnetite, rutile?','Chalcopyrite, molybdenite','Early association tentative. Main Cu in QB stockwork and Mo in B veins.'),
      ('Table 2 · Main to Late','Proposed stages','Main vein sets','Pyrite and further chalcopyrite','Late C, QCS and D veins. Some Cu repeats in QCS. No universal sulfide order.')]
    table('growth',[dict(key=f'G{i:02}',source='tag52.pdf'if i<10 else 'maas52.pdf'if i<12 else 'tn52.html',
        locator=loc,relation=rel,first=a,second=b,ordered=int(i not in (8,9)),note=note)
        for i,(loc,rel,a,b,note)in enumerate(evidence,1)])

def build(original=False):
    if original:
        sources()
        atlas()
        districts()
        locations()
        khmer()
    science(original)
    data={k:read(k)for k in 'sources atlas production regions locations agreements vertices fluids replay growth'.split()}
    for k,v in data.items():assert len({t['key']for t in v})==len(v),k
    a=data['atlas']
    assert len(a)==536 and len({v['heading']for v in a})==28
    assert Counter(v['hold']for v in a)=={'':428,'Check division':62,'Outside or ambiguous at ADM1':17,
        'Missing or uncertain coordinate':13,'Unnamed continuation':12,'Degree or minute mark ambiguous':4}
    assert all(bool(v['hold'])!=bool(v['site'])==bool(v['lat'])==bool(v['lon'])for v in a)
    assert {v['key']for v in a if v['activity']=='Reported output'}=={v['atlas']for v in data['production']}
    assert len(data['production'])==82 and len(data['regions'])==18
    assert [sum(int(t[k])for t in data['regions'])for k in ('entries','amounts','other_reviews','hot','held')]==[428,43,48,23,77]
    assert len(data['locations'])==7 and sum(bool(v['site'])for v in data['locations'])==3
    assert sum(int(v['n']or '0')for v in data['fluids'])==297 and len(data['fluids'])==6
    assert Counter(v['match']for v in data['replay'])=={'Direct':8} and len(data['growth'])==13
    assert {v['key']:(v['evidence'],v['review'])for v in a if v['review']}==assessed()
    assert Counter(t['activity']for t in a)=={'Reported output':44,'Activity review':68,'':424}
    q=data['agreements']
    assert len(q)==53 and len({t['number']for t in q})==47 and len(data['vertices'])==326
    assert Counter(v['method']for v in q)=={'Exact after translation':33,'Shape differs':10,'Different vertex counts':5,
        'Open or repeated coordinates':3,'No comparative outline':1,'Conditional fit':1}
    assert all((float(t['west_east']),float(t['south_north']),float(t['max_error']))==(-408,314,0)for t in q if t['key']in ('39','40','41'))
    assert len(data['sources'])==8 and len(read('pages'))==67
    put('.json',(pack(data)+'\n').encode())
    print('Tagu · Myanmar index, seven locations, Cambodia agreements, fluid endpoints and growth checks passed')

def poppler():
    """Second text reader. Keep OCR exceptions separate from matches in the printed page."""
    from lxml import etree
    import subprocess
    def text(key,mode,first,last):
        return subprocess.check_output(['pdftotext','-q',mode,'-f',str(first),'-l',str(last),'-enc','UTF-8',str(d/(key+'.pdf')),'-']).decode()
    def clean(s):return ''.join(t for t in s.lower()if t.isalnum())
    pdf=etree.fromstring(text('mm52','-bbox',164,199).encode())
    pages=[[(float(v.get('xMin')),(float(v.get('yMin'))+float(v.get('yMax')))/2,v.text)
        for v in page.iter('{*}word')]for page in pdf.iter('{*}page')]
    atlas=read('atlas')
    bykey={}
    for t in atlas:
        n=int(t['pdf'])
        top=float(t['top'])
        end=min([float(v['top'])for v in atlas if v['pdf']==t['pdf']and float(v['top'])>top]+[590])
        row=[(x,y,w)for x,y,w in pages[n-164]if top<=y<=end]
        value=' '.join(w for x,y,w in row)
        bykey[t['key']]=value
        for k in ('reference','locality','division','north','east'):
            test=value
            if t['key'].startswith('191-6'):
                if k=='locality':test=' '.join(w for x,y,w in row if 90<x<160)
                if k=='division':test=' '.join(w for x,y,w in row if 160<x<211)
            assert clean(t[k])in clean(test),(t['key'],k,test)
    special={'190-9-1939-1':'31/2','191-7-1939-1':'8/2','192-1-1939-2':'18/2','192-1-1939-3':'18‘/2',
             '193-1-1956-1':'!4','195-4-1937-2':'1 ‘A'}
    for t in read('production'):
        row=bykey[t['atlas']].replace(',','')
        assert t['period'][:4]in row
        if t['key']in special:assert special[t['key']]in row
        else:assert re.search(r'(?<![0-9.])'+re.escape(t['tons_as_reported'])+r'(?![0-9.])',row),t
    land=text('land51','-raw',1,11).split('\f')
    numbers={t['key']:int(t['pdf']) for t in read('agreements')}
    for t in read('agreements'):
        assert clean(t['party'])in clean(land[numbers[t['key']]-1])
    carry={'11':'BCDFGH','26':'IJKLUVWX','31':'ABCDEFGHIJ','34':'GHNOP','40':'ABCDEF'}
    for t in read('vertices'):
        k=t['agreement']
        number=numbers[k]+int(t['letter']in carry.get(k,''))
        value=(t['letter']+t['printed_e']+t['printed_n']).replace('Border','Viet Nam-Cambodia border')
        assert clean(value)in clean(land[number-1]),t
    tokens=re.sub(r'\s','',text('tag52','-raw',18,18))
    for seq in ('230~370−1.7~−7.1N=892.9~10.6','310~390−4.2~−8.4N=346.7~12.2',
                '−59.5~−56.87.1~9.128.3~31.1270~405N=611.8~5.6','140~330−0.6~−5.8N=1131.1~8.9'):
        assert seq in tokens,seq
    print('Poppler checked index fields, 76 numerical amounts, six OCR traces, 326 labels and Tagu Table 2.')

def verify(data,records,manifest,original):
    build(original)
    assert {p.name:sha(p.read_bytes())for p in root.glob('Vugg-Tagu*')if p.suffix in ('.csv','.json')}==manifest['tagu_audits']

if __name__=='__main__':
    assert '--write'not in sys.argv or '--sources'in sys.argv
    build('--sources'in sys.argv)
    if '--poppler'in sys.argv:poppler()
