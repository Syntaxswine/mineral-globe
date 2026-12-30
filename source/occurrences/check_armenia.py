"""Armenian SSR passports, later reissues and inclusion records.
Run from source/occurrences with --sources for the original evidence.
"""
from armenia import BASE,LIST,LANG,D,ROOT,EITI,PINS,sha,markers,catalogue,clean
from collections import Counter,defaultdict
from pathlib import Path
import csv,io,json,math,re,sys
from decimal import Decimal
PREFIX='Vugg-Armenia'
URL={
  'am.zip':'https://download.geonames.org/export/dump/AM.zip',
  "eiti.pdf": "https://eiti.org/sites/default/files/EITI_final%20report_2023-2024%20-%20ENG%20revised.pdf",
  "kapan.pdf": "https://minedocs.com/21/ShahumyanProject_TR_09302014.pdf",
  "kajaran.pdf": "https://www.zcmc.am/upload/iblock/249/k3hqk0g4qy3sznpy05p9nrz3qvuvv7s8/15_36414-Kajaran-NI-43_101Technical-Report-FINAL.pdf",
  "arar2.pdf": "https://arar.sci.am/Content/118168/file_0.pdf",
  "armbinder.pdf": "https://arar.sci.am/Content/379591/Binder1.pdf",
  "segyarra.pdf": "https://segconferences.org/seg2016/Conference-Proceedings/files/pdf/Poster-Presentations/Abstracts/P067-Yarra.pdf",
  "mdru.html": "https://www.mdru.ubc.ca/projects/structural-mineralogical-and-fluid-evolution-of-the-shahumyan-intermediate-sulphidation-vein-deposit-kapan-district-armenia/",
  "ubc.json": "https://api.datacite.org/dois/10.14288/1.0354449",
  "arm.csv": "https://data.opendata.am/dataset/7488883b-c648-4b54-a405-680821c13311/resource/3d984877-f0ac-492e-8986-f1c18593ae62/download/___",
  "arm.json": "https://data.opendata.am/api/3/action/package_show?id=natural-resources-of-the-republic-of-armenia"
}
# Key, cover name or section, preparation year, industrial status, PDF page
# of field 009, north degrees/minutes and east degrees/minutes as printed.
CARDS="""25 Tukhmanuk-central 2004 W 3 40 39 44 21
27 Sotk 2012 W 5 40 12 45 57
31 Meghradzor 1986 C 4 40 37 44 38
40 Shamlugh 1983 W 2 41 10 44 21
43 Karaberd-central 2012 P 7 40 50 44 31
45 Teghut 1991 R 2 41 07 44 51
49 Agarak 2007 W 2 38 55 15 51
52 Shahumyan-Au-Cu 1983 P 2 39 14 46 28
53 Lichkvaz-Tei 1987 R 2 39 00 46 07
57 Kajaran 2007 W 3 39 09 46 07
60 Shahumyan-polymetallic 2009 W 5 39 13 46 26
73 Dasht 1983 R 3 40 12 44 18
75 Jrvezh 1983 W 3 40 11 44 36
76 Parakar-basalt 1983 W 3 40 11 44 23
77 Apaga 1983 W 3 40 06 44 15
78 Hoktemberyan-clay 1984 S 3 40 11 44 03
79 Nalbandyan 1983 R 3 40 03 43 58
80 Parakar-clay 1983 N 3 40 10 44 21
81 Spitakasar 1983 W 3 40 11 43 46
82 Jrarat 1984 W 3 40 03 44 16
83 Arshaluys 1983 R 3 40 13 44 12
84 Echmiadzin 1984 S 3 40 03 44 14
1398 Echmiadzin-Zvartnots 1996 X 3 40 09 44 20
85 Merdzavan-basalt 1984 W 3 40 12 44 20
86 Lukashin 1984 W 3 40 14 44 03
88 Yervandakert 1985 W 3 40 08 43 47
89 Aragats 1985 W 3 40 14 44 12
90 Hoktemberyan-tuff 1984 S 3 40 06 43 53
91 Merdzaraksyan 1985 R 3 40 12 43 52
92 Aghavnatun 1984 W 3 40 15 44 15
93 Hoktemberyan-gravel 1984 W 3 40 05 43 57
94 Haykashen-Tsiatsan 1991 P 3 40 06 44 19
95 Parakar-gypsum 1991 W 3 40 10 44 24
96 Armavir 1997 W 3 40 03 44 03
97 Araks 1998 P 3 40 03 44 19
98 Baghramyan 1999 P 3 40 12 43 49
99 Yeghegnut 1999 W 3 40 05 44 08
100 Nahapet 2000 P 3 43 50 40 01
101 Koghbavan 2001 P 3 40 07 43 54
102 Merdzavan-SE 2003 P 3 40 10 44 25
103 Getap 2003 W 3 40 01 44 22
104 Vardakar 2003 W 3 44 53 ? 02
105 Merdzavan-S 2004 P 3 40 11 44 26
106 Hushakert 2005 P 3 40 04 43 46
107 Araz 2005 W 3 39 24 34 59
108 Shenik 2006 W 3 40 11 43 45
109 Koghbavan-I 2006 W 3 40 09 43 46
110 Yervandashat 2008 W 3 - - - -
111 Savkar 2008 W 3 - - - -
112 Margara 2008 W 3 40 025 44 12
113 Getap-west 2009 W 3 40 01 44 20
114 Karajur 2010 W 3 39 19 44 02
115 Lernagog 2010 W 3 - - - -"""
STATE=dict(X='Worked out',P='Preparation',C='Construction',W='Worked',R='Reserve',S='Conservation',N='Development not planned')
# Table 4.2.2 row order. Site references use the site/operator key in 4.2.1.
OPERATIONS="""9|Kajaran|Zangezur|Copper-molybdenum|wmt|21337568|14285532|57
15|Teghut|Teghut|Copper-molybdenum|t|4133797|7005580|45
13|Agarak|Agarak|Copper-molybdenum|t|4532500|3583000|49
4|Shamlugh|Akhtala|Copper|wmt|305151|323695|40
12|Lichkvaz|Lichkvaz|Copper and gold|dmt|174175|187363|53
7|Sotk|Geopromining|Gold|t|564242|352162|27
6|Shahumyan|Kapan|Gold-bearing|t|552602|647516|60
1|Meghradzor|Meghradzor|Gold-bearing|t|39465|35640|31
14|Karaberd|Assat|Gold-bearing|t|33947|4594|43
18|Arjut|Baktek|Gold-bearing|t|6|243|1229"""
def save(file,b):
    p=ROOT/file
    if '--write' in sys.argv:p.write_bytes(b)
    assert p.read_bytes()==b,file
def sheet(k,arr):
    buf=io.StringIO(newline='')
    w=csv.DictWriter(buf,fieldnames=list(arr[0]),lineterminator='\n')
    w.writeheader()
    w.writerows(arr)
    save(PREFIX+'-'+k+'.csv',buf.getvalue().encode('utf-8-sig'))
def read(k):
    with (ROOT/(PREFIX+'-'+k+'.csv')).open(encoding='utf-8-sig',newline='')as f:return list(csv.DictReader(f))
def addr(k,n):
    return URL[k+'.pdf']+'#page='+str(n)
def dist(x,y,u,v):
    r=math.radians
    a=math.sin(r(y-v)/2)**2+math.cos(r(y))*math.cos(r(v))*math.sin(r(x-u)/2)**2
    return round(12742.0176*math.asin(a**.5),3)

def source_tables():
    import shapely as sh,pyogrio as og
    en,ru,hy=map(markers,LANG)
    cat=catalogue()
    docs={**URL,**{k+'.html':BASE+'/'+l for k,l in LANG.items()},
          **{f'pas{i}.html':LIST+str(i)for i in range(1,95)}}
    assert len({v[:2]for v in en.values()})==1465
    names=Counter(x[2]for x in en.values())
    # No fuzzy matching. A shared name is retained as an explicit many-to-many lead.
    rows=[]
    for k,t in en.items():
        x,y,n,typ,lab=t
        assert t[:3]==ru[k][:3]==hy[k][:3]
        deposit=typ=='Category mine'
        assert deposit==ru[k][3].endswith('месторождение')
        matches=cat.get(n,[])
        status='Unique'if len(matches)==names[n]==1 else 'Repeated'if matches else 'Absent'
        fk=matches[0]if status=='Unique'else None
        rows.append(dict(id=k,lon=x,lat=y,title_sha256=sha(n.encode()),kind='Water' if 'water'in lab.lower() else 'Deposit' if deposit else 'Occurrence',
            map_class=lab,class_ru=ru[k][4],match=status,region=fk[3]if fk else '',page=fk[0]if fk else '',
            row=fk[1]if fk else '',document=fk[4]if fk else ''))
    sheet('map',rows)
    out=[]
    for n,t in cat.items():
        for i,j,category,region,url in t:
            out.append(dict(page=i,row=j,category=category,region=region,title_sha256=sha(n.encode()),map_title_hits=names[n],document=url))
    sheet('catalogue',sorted(out,key=lambda r:(r['page'],r['row'])))
    for l in CARDS.splitlines():
        k=int(l.split()[0])
        if k in (84,1398):
            # Two documents have the same Armenian title. Keep both visible
            # in the public index, and test the two positional leads below.
            i,j,typ,region,src=cat[en[k][2]][int(k==1398)]
            docs['ech1.pdf'if k==84 else 'ech2.pdf']=src
        else:
            [(i,j,typ,region,src)]=cat[en[k][2]]
            docs['tukh.pdf'if k==25 else f'p{k}.pdf']=src
    for k in FOLLOW.keys()|OTHER.keys():
        [(_,_,_,_,src)]=cat[en[k][2]]
        docs[f'p{k}.pdf']=src
    sheet('sources',[dict(file=k,sha256=sha((D/k).read_bytes()),bytes=(D/k).stat().st_size,url=u)for k,u in sorted(docs.items())])
    # Natural Earth is only a regional reference, never a decision about a frontier.
    _,_,geom,attr=og.raw.read('/vsizip/'+Path('../countries.zip').resolve().as_posix(),columns=['ADMIN'])
    [g]=[sh.from_wkb(z)for z,k in zip(geom,attr[0])if k=='Armenia']
    save(PREFIX+'-outline.json',(sh.to_geojson(g.simplify(.008))+'\n').encode())
def identity():
    rows=read('map')
    cat=read('catalogue')
    assert len(rows)==1465 and len(cat)==len({t['document']for t in cat})==1401
    assert Counter(t['match']for t in rows)=={'Unique':1329,'Repeated':28,'Absent':108}
    assert Counter(t['kind']for t in rows)=={'Deposit':855,'Occurrence':553,'Water':57}
    assert sum(t['map_title_hits']=='0'for t in cat)==44
    a=Counter(t['title_sha256']for t in rows)
    b=defaultdict(list)
    for x in cat:b[x['title_sha256']].append(x)
    for t in rows:
        n=t['title_sha256']
        if t['match']=='Unique':
            [z]=b[n]
            assert a[n]==1 and all(t[k]==z[k]for k in ('page','row','document','region'))
        else:assert (len(b[n])==a[n]==2 if t['match']=='Repeated'else not b[n]) and not t['document']
    return {int(t['id']):t for t in rows}

def production(data):
    out=[]
    for i,line in enumerate(OPERATIONS.splitlines(),1):
        n,site,company,ore,unit,a,b,k=line.split('|')
        p=57 if int(n)<5 else 58
        q=59 if i<=4 else 60
        out.append(dict(operation=int(n),deposit=site,operator_key=company,ore=ore,unit=unit,
                        extracted_2023=int(a),extracted_2024=int(b),row=i,map_id=int(k),
                        site_url=addr('eiti',p),extraction_url=addr('eiti',q)))
        if data:
            # Restrict both witnesses to one numbered row, across the two pages.
            t=data['eiti'][p]
            pair=data['eiti'][q]
            target=f'{int(a):,} {unit} {int(b):,} {unit}'
            assert re.search(r'\b'+n+r' [“"][^“"]{0,46}'+company+r'.{0,92}?'+site,t,re.I),(site,n)
            start=pair.index(target)
            assert pair[start-26:start].endswith(f'{i} {ore} ore ') or f'{i} {ore} ore 'in pair[start-46:start]
            assert company in pair[start+len(target):start+len(target)+34]
    sheet('extraction',out)
    return out

def reviews(mark,ops):
    out=[]
    sources={t['file']:t['url']for t in read('sources')}
    for l in CARDS.splitlines():
        k,name,year,state,page,yd,ym,xd,xm=l.split()
        k=int(k)
        r=mark[k]
        doc=sources['ech1.pdf'if k==84 else 'ech2.pdf'if k==1398 else 'tukh.pdf'if k==25 else f'p{k}.pdf']
        if k not in (84,1398):assert doc==r['document']
        x,y=float(r['lon']),float(r['lat'])
        fmt=' '.join([yd,ym,xd,xm])
        delta=dx=dy=''
        if '-' in fmt:check='Blank field'
        elif '?'in fmt or len(ym)!=2:check='Unclear field'
        else:
            u,v=int(xd)+int(xm)/60,int(yd)+int(ym)/60
            dx,dy=round((x-u)*3600),round((y-v)*3600)
            if not (43<u<47 and 38.7<v<41.5):check='Outside regional bounds'
            else:
                delta=dist(x,y,u,v)
                check='Within half minute'if max(abs(dx),abs(dy))<=30 else 'Coordinate disagreement'
        op=next((t['row'] for t in ops if t['map_id']==k),'')
        decision=check
        if k in (84,1398):decision='Repeated title · possible pairing'
        elif k==40:decision='Shamlugh · locality conflict'
        elif check=='Within half minute':
            decision='Mapped'if op or state=='W'else 'No worked status in this check'
        assert (decision=='Mapped')==(k in PINS),(k,decision)
        if k in PINS:
            assert PINS[k][2]==int(page)and PINS[k][3]==(op or int(year))
        out.append(dict(id=k,name=name.replace('-',' '),year=int(year),status=STATE[state],
            field_009_N_E=fmt,lat=r['lat'],lon=r['lon'],delta_N_sec=dy,delta_E_sec=dx,separation_km=delta,
            comparison=check,operator_row=op,decision=decision,site='HAY-'+str(k)if k in PINS else '',
            cover=doc+'#page=1',field=doc+'#page='+page))
    sheet('passports',out)
    return out

# Fig. 1 reproduced in both its own scan and the issue. Ordered by top row,
# then left to right within each scanline. Question marks are transcription flags.
LABELS=[
 '1/1? 154 210/1 173 241? 192 210 144 242 214 229 138 252 120 136,138 266 268 121 263 246 206 150 120 269 236 203 107 210/1 203 217 150 143 203 217 124?',
 '299 295 316/1 305? 316 298/1? 298 294 306 306 307/1? 284 296 295/2 303 295/1 316 315 300 307',
 '324 341 334/1? 337 347 321 327 353 334 334 320/2? 320/1? 322 347 347 337 324 320/1? 353 320/1? 341 331 350? 331? 350? 353 346 343 324 337/1 350/1? 331/1? 341 341 324 357?']
TICKS=[(209,1189,400),(294,1133,350),(298,1148,350)]
MINES=['Zod','Meghradzor','Tei']

def raster():
    import numpy as np,pypdfium2 as pdf
    def image(k,n):
        with pdf.PdfDocument(str(D/k))as book:
            page=book[n-1]
            return np.array(page.render(scale=2200/page.get_height(),grayscale=True).to_pil())
    a=image('arar2.pdf',4)
    assert a.shape==(2200,1344) and np.array_equal(a,image('armbinder.pdf',70))
    groups=[]
    # Only dark, persistent horizontal runs in the three bands above the axes.
    for y,line in enumerate(a[:1737]):
        if not any(lo<=y<=hi for lo,hi in [(80,509),(685,1004),(1180,1736)]):continue
        change=np.diff(np.r_[0,(line<144).astype('int8'),0])
        for x,v in zip(np.flatnonzero(change==1),np.flatnonzero(change==-1)):
            u=v-1
            if v-x<32 or x>=1290:continue
            for g in groups[::-1]:
                if y-g[-1][2]<4 and max(g[-1][0],x)<min(u,g[-1][1]):
                    g.append((x,u,y))
                    break
            else:groups.append([(x,u,y)])
    marks=[dict(x_left=min(x for x,u,y in g),x_right=max(u for x,u,y in g),y_top=g[0][2],y_bottom=g[-1][2])
           for g in groups if g[-1][2]>g[0][2]]
    sheet('pixels',marks)

def chart():
    out=[]
    px=read('pixels')
    assert len(px)==91
    for panel,(x0,x1,t0)in enumerate(TICKS):
        values=[r for r in px if (0 if int(r['y_top'])<650 else 1 if int(r['y_top'])<1080 else 2)==panel]
        def th(v):return 5*round((t0-(int(v)-x0)*(t0-150)/(x1-x0))/5)
        for j,(r,sample)in enumerate(zip(values,LABELS[panel].split(),strict=True),1):
            out.append(dict(mark='ABC'[panel]+str(j).zfill(2),deposit=MINES[panel],
                     sample_reading=sample,quality='Tentative label'if '?'in sample else 'Visual reading',
                     approx_low_C=th(r['x_right']),approx_high_C=th(r['x_left']),**r,
                     url=addr('arar2',4),issue=addr('armbinder',70)))
    assert len(out)==91
    sheet('intervals',out)
    return out

# Conditional interpretations only. Retain the full reported easting under
# each projection, including the literal UTM test. Do not alter source grid IDs.
GK8=('proj=pipeline step proj=unitconvert xy_in=deg xy_out=rad step proj=push v_3 '
     'step proj=cart ellps=WGS84 step inv proj=helmert x=25 y=-141 z=-78.5 '
     'rx=0 ry=-0.35 rz=-0.736 s=0 convention=coordinate_frame step inv proj=cart '
     'ellps=krass step proj=pop v_3 step proj=tmerc lat_0=0 lon_0=45 k=1 x_0=8500000 y_0=0 ellps=krass')
def grids(data,mark,cards):
    from pyproj import Transformer
    if data:
        t=data['kapan'][127].split('Table 26. UTM grids')[1]
        out=[]
        for i in re.finditer(r'\b(\w+) (WGS84_38N) ((?:[\d.]+ ){6}\d+)',t):
            z=dict(zip('east_min east_max north_min north_max rl_min rl_max count'.split(),i[3].split(),strict=True))
            out.append(dict(dataset=i[1],grid=i[2],**z,url=addr('kapan',127)))
        sheet('extents',out)
    grid=read('extents')
    assert [r['dataset'] for r in grid]==['SHA','UG','UGC','UGHC','UGHR','UGST']
    trials=[]
    for key in (52,60):
        [form]=[t for t in cards if t['id']==key]
        yd,ym,xd,xm=map(int,form['field_009_N_E'].split())
        x,y=[float(mark[key][k])for k in ('lon','lat')]
        for kind,tr in [('WGS84_38N',Transformer.from_crs(4326,32638,always_xy=True)),
                        ('GK8 scenario',Transformer.from_pipeline(GK8))]:
            for source,u,v in [('map',x,y),('passport',xd+xm/60,yd+ym/60)]:
                e,n=tr.transform(u,v)
                for b in grid:
                    w,s,r,h=(float(b[k])for k in ('east_min','north_min','east_max','north_max'))
                    sep=math.hypot(max(0,w-e,e-r),max(0,s-n,n-h))
                    trials.append(dict(id=key,coordinates=source,trial=kind,dataset=b['dataset'],
                        easting=round(e,2),northing=round(n,2),inside=int(sep==0),outside_m=round(sep,1)))
    assert not any(t['inside']for t in trials if t['trial']=='WGS84_38N')
    sheet('trials',trials)
    return dict(extents=grid,trials=trials)
def names(raw,mark):
    if raw:
        import zipfile
        rows=[t.split('\t') for t in zipfile.ZipFile(D/'am.zip').read('AM.txt').decode().splitlines()]
        g=[dict(id=v[0],label=v[1],lon=v[5],lat=v[4],code=v[7],date=v[-1],url='https://www.geonames.org/'+v[0])
           for v in rows if v[7]in ('MN','MNAU')or v[0]in ('616239','616995')]
        sheet('geonames',g)
    refs=read('geonames')
    assert Counter(t['code']for t in refs)=={'MN':162,'MNAU':1,'PPL':2}
    minerals=[(i,float(t['lon']),float(t['lat']))for i,t in mark.items()if t['kind']!='Water']
    leads=[]
    for g in refs:
        x,y=float(g['lon']),float(g['lat'])
        km,j=min((dist(x,y,u,v),k)for k,u,v in minerals)
        v=mark[40]
        leads.append(dict(**g,nearest_id=j,nearest_km=km,shamlugh_40_km=dist(x,y,float(v['lon']),float(v['lat']))))
    sheet('leads',leads)
    return leads

# Hand readings from the original narrative. Scope stays at the reported
# group level. Blank salinity and unknown sample codes are intentional.
FLUID="""Zod|3|Pre-ore quartz|360–380|Highest group, generally to vapour|360
Zod|3|Pre-ore quartz|330–340|To liquid|330
Zod|3|Pyrite and arsenopyrite stage · quartz|340–360|Two-phase inclusions|340
Zod|3|Pyrite and arsenopyrite stage · quartz|320–340|Three phases including liquid CO₂. Later trapping proposed.|320
Zod|5|Productive quartz|300–340|Polymetallic and Au–Te samples unresolved by Th. Liquid CO₂ noted around sample 192 on pp. 67–69.|192
Zod|5|Secondary trails in productive quartz|120–140|Typically two phases with a 15–20% bubble by volume. This volume is not a chemical concentration.|120
Zod|5|Stibnite veinlets · quartz and calcite|190–250|Two phases, to liquid|190
Zod|5|Stibnite veinlets · rare|270–280|Minor population|270
Zod|5|Barren vein quartz and calcite|130–190|Pooled host description|130
Meghradzor|7|Pre-ore quartz|330–360|Both vapour and liquid endpoints|330
Meghradzor|7|Polymetallic quartz|230–250|Most common interval. No liquid CO₂ observed here.|230
Meghradzor|7|Quartz with Au–Te|250–280|Narrative interval. The chart does not explicitly key each bar to a stage.|280
Meghradzor|7|Barren quartz and calcite veins|160–170|Quartz host|160
Tei|7|Grey pre-ore quartz|340–350|Vapour 60–80% of volume. To vapour.|340
Tei|8|Pyrite and chalcopyrite veins|290–320|Continued from p. 71, to liquid. Bubble 50–70%.|290
Tei|8|Galena and sphalerite · milky quartz|230–280|Two phases with about 50% bubble|230
Tei|8|Arsenopyrite association · quartz|190–220|Bubble 40–45%|220
Tei|8|Post-ore quartz in quartz and calcite veins|160–180|Bubble 20–25%|160"""
def populations(data):
    result=[]
    for row in FLUID.splitlines():
        name,p,host,th,description,key=row.split('|')
        if data:assert key in data['arar2'][int(p)],key
        result.append(dict(deposit=name,setting=host,Th_C=th,salinity_wt='',salinity_basis='Unreported here',
                           detail=description,pdf=int(p),url=addr('arar2',p)))
    def add(deposit,setting,th,sal,basis,note,**kw):
        k,p=('kajaran',44)if deposit=='Kajaran'else ('segyarra',1)
        if data:
            for token in kw['terms'].split('|'):assert token in data[k][p],token
        result.append(dict(deposit=deposit,setting=setting,Th_C=th,salinity_wt=sal,
            salinity_basis=basis,detail=note,pdf=p,url=addr(k,p)))
    add('Kajaran','Quartz and molybdenite · B1 brine','356 ± 8 to 422 ± 10','42.6–50.7','NaCl equivalent · halite dissolution',
        'Final homogenisation by halite dissolution. The vapour bubble vanished earlier at 278 ± 4 to 327 ± 5 °C.',terms='356±8|422±10|278±4|327±5|42.6|50.7')
    add('Kajaran','Quartz, molybdenite and chalcopyrite · aqueous-carbonic','398 ± 10 to 427 ± 8','3.3–5.2','NaCl equivalent · clathrate melting',
        'Bulk homogenisation to vapour. CO₂ melting −56.9 to −56.6 °C, final clathrate melting +7.3 to +8.3 °C. Separate CO₂ homogenisation not reliable.',terms='398±10|427±8|3.3 to 5.2|-56.9|- 56.6|7.3|8.3')
    add('Kajaran','Quartz and chalcopyrite · brine','361 ± 4 to 385 ± 3','43.4–45.9','NaCl equivalent · halite dissolution',
        'Main copper deposition. Final homogenisation by halite dissolution.',terms='361±4|385±3|43.4|45.9')
    add('Shahumyan','2a · base metals','150–270','4.8','NaCl · mean','Stage summary. No individual sample key in this abstract.',terms='270°|150°C|4.8')
    add('Shahumyan','2b · precious metals','130–150','13.31','NaCl · maximum','An upper bound cannot be compared directly with the 2a mean. Boiling is the authors’ interpretation.',terms='13.31|150°|130°C')
    add('Shahumyan','3 · late minerals','70–120','1.56','NaCl · reported low','The authors suggest dilution starting near 140 °C. No measured mixing fraction.',terms='1.56|140°C|120°|70°C')
    sheet('fluids',result)
    return result

def notes(data):
    rows=[]
    def add(k,n,loc,claim,limit,terms):
        if data:
            for q in terms.split('|'):assert q in data[k][n],(k,n,q)
        rows.append(dict(source=k,page=n,locator=loc,observation=claim,limit=limit,url=addr(k,n)))
    add('arar2',2,'p. 66','About 500 doubly polished plates. About a third contained suitable inclusions.','A plate can contain more than one population.','500')
    add('arar2',3,'p. 67','In Zod, pyrite fills or replaces along fractures in earlier magnetite. The pyrite–arsenopyrite association follows pre-ore quartz.','Bar lengths are group ranges. Counts vary from 2–3 to about 50 determinations.','катаклаза пиритом|2—3|50')
    add('arar2',5,'p. 69','Secondary inclusions occur in lines through quartz of productive assemblages.','The 120–140 °C range is a later signal in earlier quartz. Its chemistry and age are unresolved.','вторичных|120')
    add('arar2',7,'p. 71','Meghradzor sequence spans early quartz, quartz–pyrite, polymetallic, gold–tellurium and quartz–carbonate stages.','The reported Au–Te interval is hotter than the common polymetallic interval. Sorting Th would change the order.','250|полиметаллическая')
    add('kajaran',43,'§7 · method','Linkam THM-600 on a Leica DM LB microscope. Quartz textures examined by SEM cathodoluminescence.','Not a dissolved-element assay.','THM-600|Leica DM')
    add('kajaran',44,'Fig. 7-6 and text','Four quartz generations. Dark Q2 accompanies molybdenite and locally contains coexisting brine and aqueous-carbonic inclusions.','The authors interpret boiling. The published ranges do not form one measured pair.','Q2|boiling|brine')
    add('segyarra',1,'2016 conference abstract','Early pyrite and fine quartz precede stage 2. Tellurides occur in fractured sphalerite, pyrite, chalcopyrite and galena. Calcite, quartz and pyrite occur in stage 3.','Boiling is an interpretation. Host fractures support a local relative order, not a specimen-to-passport match.','fractured sphalerite|stage 3|tellurides')
    add('kapan',57,'§4.2','The reported Kapan position refers to the mining area.','Do not use it as a shaft coordinate.','39°12|24\'17')
    add('kapan',58,'§4.3','Reporting to the Armenian government uses Pulkovo 1942 Gauss Kruger zone 8.','An on-site transformation exists. Its coefficients are not inferred here.','Zone 8|WGS84')
    add('kapan',103,'§10.4.1','The survey control check reported a discrepancy with the old network.','Our transformation is only a trial.','discrepancy|Niva1')
    add('kapan',127,'Table 26','Six extents labelled WGS84_38N contain eight-million-metre eastings.','Bounding rectangles cannot locate individual collars or specimens.','8622376.80|WGS84_38N')
    sheet('evidence',rows)
    return rows

def compile_study(raw=False):
    data={}
    if raw:
        import pypdfium2 as pdf
        source_tables()
        raster()
        for k,pages in {'arar2':range(1,10),'kapan':[57,58,103,127],'kajaran':[43,44],'segyarra':[1],'eiti':range(57,61)}.items():
            with pdf.PdfDocument(str(D/(k+'.pdf')))as f:
                data[k]={i:clean(f[i-1].get_textpage().get_text_range())for i in pages}
        sheet('pages',[dict(file=k+'.pdf',pdf=n,page_text_sha256=sha(t.encode()),url=addr(k,n))
            for k,v in data.items()for n,t in v.items()])
    index=identity()
    ops=production(data)
    cards=reviews(index,ops)
    geo=names(raw,index)
    ref=grids(data,index,cards)
    if raw:outlines(index,geo,cards)
    hits=read('footprints')
    assert Counter((t['source'],t['footprint'][:2])for t in hits)=={
        ('RGF','MV'):20,('RGF','TW'):12,('GeoNames','MV'):2,('GeoNames','TW'):2,('Field009','MV'):1}
    ref.update(compare(index,cards,hits,raw),hits=hits)
    ref.update(cases(index,cards,ref['follow'],geo))
    marks=chart()
    fluids=populations(data)
    evidence=notes(data)
    # Keep the grouped readings and document locators outside pooled simulation data.
    obj=dict(cards=cards,ops=ops,marks=marks,fluids=fluids,evidence=evidence,geo=geo,**ref,
             map=[[k,float(t['lon']),float(t['lat']),t['kind'],t['map_class'],t['class_ru'],t['match'],t['region'],t['page'],t['row'],t['document']]for k,t in index.items()],
             outline=json.loads((ROOT/(PREFIX+'-outline.json')).read_bytes())['coordinates'])
    save(PREFIX+'.json',(json.dumps(obj,ensure_ascii=False,separators=(',',':'))+'\n').encode())
    print('Armenia ·',len(index),'references,',len(cards),'passports,',len(marks),'plotted ranges,',len(fluids),'population summaries')
    return obj

def verify(data,bykey,manifest,raw=False):
    obj=compile_study(raw)
    assets={f.name:sha(f.read_bytes())for f in ROOT.glob('Vugg-Armenia*')if f.suffix in ('.json','.csv')}
    assert assets==manifest['armenia_audits']
    assert {k for k in bykey if k.startswith('HAY-')}=={r['site']for r in obj['cards']if r['site']}
    assert sum(v[3]=='Armenia'for v in bykey.values())==35
    for t in obj['cards']:
        key=t['site']
        if not key:continue
        name,ore,_,_=PINS[t['id']]
        assert bykey[key][:5]==[float(t['lon']),float(t['lat']),name,'Armenia',ore]
        assert data['regional'][key]['url']==t['field']
    assert (ROOT/'index.html').read_bytes().count((ROOT/(PREFIX+'.json')).read_bytes().strip())==1

def outlines(mark,geo,cards):
    import numpy as np,pyogrio,shapely as sh,maus
    from pyproj import Transformer
    to_utm=Transformer.from_crs(4326,32638,always_xy=True).transform
    points=[('RGF',k,float(t['lon']),float(t['lat']))for k,t in mark.items()if t['kind']!='Water']
    points.extend(('GeoNames',t['id'],float(t['lon']),float(t['lat']))for t in geo if t['code']!='PPL')
    for t in cards:
        if t['separation_km']=='' or t['decision']=='Repeated title · possible pairing':continue
        a,b,c,e=map(int,t['field_009_N_E'].split())
        points.append(('Field009',t['id'],c+e/60,a+b/60))
    results=[]
    for prefix,path,epsg in [('MV',maus.D/'world.gpkg',4326),('TW','tmp/footprints.shp',6933)]:
        project=Transformer.from_crs(4326,epsg,always_xy=True)
        bbox=project.transform_bounds(42.9,38.2,47.4,42)
        meta,fids,wkb,_=pyogrio.raw.read(path,columns=[],return_fids=True,bbox=bbox)
        poly=sh.from_wkb(wkb)
        assert sh.is_valid(poly).all()
        metric=sh.transform(poly,Transformer.from_crs(epsg,32638,always_xy=True).transform,interleaved=False)
        tree=sh.STRtree(poly)
        for kind,key,x,y in points:
            pt=sh.Point(*project.transform(x,y))
            for j in tree.query(pt,predicate='within'):
                f=int(fids[j])+(prefix=='TW')
                if prefix=='TW' and poly[j].area<100:continue
                edge=metric[j].boundary.distance(sh.Point(*to_utm(x,y)))
                results.append(dict(source=kind,id=key,lon=x,lat=y,footprint=prefix+'-'+str(f),inside_edge_m=round(edge,2)))
    sheet('footprints',sorted(results,key=lambda r:(r['source'],int(r['id']),r['footprint'])))

# Five follow-ups selected after overlay. Keep these separate from the first
# pass and its denominator. The two Jrvezh files repeat the same dated form.
FOLLOW={
    428:(1983,2,'Jrvezh / Vardashen · passport 6','40 11 44 36'),
    450:(2007,2,'Aramus · Basalt',''),
    461:(2002,2,'Aramus · 2002 section','40 14 44 40'),
    468:(2008,3,'Aramus · Avag','40 14 44 40'),
    470:(2011,4,'Aramus · 2011 section','40 14 44 40')}
def compare(mark,cards,hits,raw):
    from pyproj import Transformer
    trans=Transformer.from_pipeline(GK8)
    follow=[]
    for k,(year,page,title,field)in FOLLOW.items():
        m=mark[k]
        [ref]=[z for z in hits if z['source']=='RGF' and z['id']==str(k)]
        follow.append(dict(id=k,title=title,year=year,field_009_N_E=field or 'Blank',footprint=ref['footprint'],
                   cover=m['document']+'#page=1',field=m['document']+'#page='+str(page)))
    sheet('followup',follow)
    [a]=[r for r in cards if r['id']==75]
    assert a['field_009_N_E']==follow[0]['field_009_N_E'] and a['year']==follow[0]['year']
    assert a['separation_km']==4.622 and follow[0]['cover']!=a['cover']
    assert all(abs(float(mark[428][k])-v)<1e-9 for k,v in [('lon',44.6),('lat',40+11/60)])
    assert {int(t['id'])for t in hits if t['footprint']=='MV-21010'}=={450,461,468,470}
    # Top-left origin. pdftoppm -png -scale-to 1250 -singlefile -f 2 -l 2 p468.pdf plan
    # Grid intersections (227,241), (536,243), (227,547). Modest scan skew.
    corners=[]
    url=mark[468]['document']+'#page=2'
    for i,(x,y)in enumerate([(143,236),(608,214),(810,342),(733,526),(122,294)],1):
        e=8471550+(x-227)*50/309
        n=4455900-(y-241-(x-227)*2/309)*50/306
        corners.append(dict(vertex=i,px=x,py=y,east=round(e,1),north=round(n,1),url=url))
    sheet('block',corners)
    if raw:
        import pyogrio as og,shapely as sh,maus
        outline=sh.transform(sh.from_wkb(og.raw.read(maus.D/'world.gpkg',columns=[],fids=[21010])[2][0]),trans.transform,interleaved=False)
        block=sh.Polygon([(r['east'],r['north'])for r in corners])
        assert outline.contains(block) and 3000<block.area<3200
        trial=[]
        for k in (450,461,468,470):
            e,n=trans.transform(float(mark[k]['lon']),float(mark[k]['lat']))
            trial.append(dict(id=k,east=round(e,1),north=round(n,1),to_block_m=round(block.distance(sh.Point(e,n)),1),
                block_m2=round(block.area),printed_m2=3180,inside_MV_m=round(outline.boundary.distance(block),1)))
        sheet('plan',trial)
        # Simplification applies only to the illustration.
        save(PREFIX+'-aramus.json',(sh.to_geojson(sh.set_precision(outline.simplify(7),1))+'\n').encode())
    trial=read('plan')
    assert [t['id']for t in sorted(trial,key=lambda z:float(z['to_block_m']))]==['461','468','470','450']
    return dict(follow=follow,block=corners,plan=trial,aramus=json.loads((ROOT/(PREFIX+'-aramus.json')).read_bytes()))
# Source card type changes coordinate and elevation field numbers.
OTHER={
    1496:(1995,4,'007','40 12 45 57','2000–2500','Sotk (Zod) · brown coal','§012 reports small-scale coal extraction in 1940. §009 gives 300 × 200 m. The diagram on p. 3 distinguishes symbols 1 and 3.'),
    36:(2008,3,'009','40 31 44 47','1850–1925','Hrazdan · iron','The cover describes preparation for development.'),
    876:(1995,3,'007','40 31 44 47','1960–2000','Gagarin · clay','The cover and §002 identify another material and locality name.'),
    1100:(1985,3,'007','39 09 46 07','1100–1500','Kajaran · granodiorite','A different rock at a lower reported elevation.'),
    120:(2010,4,'009','40 03 44 03','854–862','Tandzut · sand and gravel','The nearby village and direction in §012 give a way to test the two names.'),
    41:(1989,3,'009','41 01 44 19','1490–1680','Armanis · polymetallic','The cover records reserve status. GeoNames 11319437 is a separate location.'),
    407:(1985,2,'009','40 13 44 43','1600–1700','Kamaris · basalt','Worked on the cover. The map is inside MV-21011 but the printed longitude differs.')}
def cases(mark,cards,follow,geo):
    forms={r['id']:dict(id=r['id'],year=r['year'],title=r.get('name',r.get('title')),field=r['field'],
             cover=r['cover'],coords=r['field_009_N_E'],section='009',height='',note='')for r in cards+follow}
    for k,(year,p,section,coords,height,title,note)in OTHER.items():
        url=mark[k]['document']
        forms[k]=dict(id=k,year=year,title=title,field=url+'#page='+str(p),cover=url+'#page=1',
            coords=coords,section=section,height=height,note=note)
    for k,name,h in [(27,'Sotk · gold','2180–2550'),(57,'Kajaran · copper and molybdenum','1800–2400'),
                     (96,'Armavir · gravel and sand','840–870')]:
        forms[k].update(title=name,height=h)
    table=[]
    for a,b,reason in [
        (27,1496,'Sotk · two commodities and one printed coordinate. The older coal form also uses the name Zod. No specimen position follows from either name.'),
        (57,1100,'Kajaran · the same name and minute pair hide disjoint elevation ranges. Do not correct the copper marker to the granodiorite point.'),
        (36,876,'Hrazdan · both markers lie in MV-19831. The reports differ in material, elevation range and catalogue province. No common operation established.'),
        (96,120,'Armavir · similar aggregate, overlapping heights and one printed coordinate. Look for lease boundaries before counting separate workings.'),
        (75,428,'Jrvezh · same numbered form and acceptance signatures. RGF 428 fits the print. The scans provide a single documentary witness.')]:
        assert forms[a]['coords']==forms[b]['coords']
        km=dist(*[float(mark[k][j])for k in (a,b)for j in ('lon','lat')])
        table.append(dict(first=a,second=b,minutes=forms[a]['coords'],map_km=km,assessment=reason))
    [gold]=[r for r in geo if r['id']=='13157389']
    assert gold['nearest_id']==1496 and gold['nearest_km']==3.94
    assert dist(float(gold['lon']),float(gold['lat']),float(mark[27]['lon']),float(mark[27]['lat']))==3.962
    subset=[forms[k] for k in sorted(set(OTHER)|{t[q] for t in table for q in ('first','second')})]
    sheet('forms',subset)
    sheet('pairs',table)
    return dict(forms=subset,pairs=table)
if __name__=='__main__':compile_study('--sources'in sys.argv or '--write'in sys.argv)
