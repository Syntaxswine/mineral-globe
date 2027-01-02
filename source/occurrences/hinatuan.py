"""Philippine tenement and production audit. Run via suyoc.py.
Published tables and web data replay offline. Only --sources reads local originals.
"""
from pathlib import Path
from collections import Counter
import json,math,re
from disc import root,sha
from suyoc import table,read,norm,pack,put

d=Path('atlas36/h46')
old=Path('atlas36/ph45')
def meta(file):
    return json.loads((d/(file+'.json')).read_bytes())

# MPSA sequence, reported hectares, short holder label and named metals
# from the right-hand MPSA table of the January 2015 control map, top to bottom.
# Individual names omitted. Cr is chromite. No attempt to identify additional associated minerals.
register="""344 6207.62 Au Philex Gold
343 3809.55 Au,Cu Das-agan Mining
328 1680.81 Ni AAM-Phil Natural Resources
322 1352.39 Ni North Dinagat Mineral Resources
311 304.96 Au,Cu,Ag Individual holder
310 331.46 Au,Cu,Ag Individual holder
305 506.41 Ni SR Metals
299 2200.36 Au Philsaga Mining
291 757.12 Cr Krominco
284 6980.75 Ni,Co,Fe Kepha Mining Exploration
283 3188.26 Ni Century Peak
280 1481.66 Cu,Au Merrill Crowe
266 4862.71 Ni Taganito Mining
262 2538.79 Au Philsaga Mining
261 572.64 Ni,Co,Fe SR Metals
259 1012.02 Ni,Cu Adnama Mining Resources
253 211.50 Au,Ag,Cu Manila Mining
247 3248.00 Ni,Co Ludgoron Mining
246 773.77 Ni Hinatuan Mining
243 4547.76 Ni CTP Construction & Mining
242 2314.20 Cr,Ni Norweah Metals & Minerals
241 226.02 Cr,Ni Norweah Metals & Minerals
240 1225.19 Cr,Ni Norweah Metals & Minerals
233 4226.27 Cr,Ni East Coast Mineral Resources
232 248.99 Cr,Ni East Coast Mineral Resources
190 449.49 Au Phigold Metallic Ore
184 3288.77 Au,Cu,Ag Greenstone / Merrill Crowe
178 253.14 Au Individual holder
158 321.40 Ni,Co,Cr CTP Construction & Mining
149 2879.70 Au,Cu Philex Gold
148 2306.00 Au Philex Gold
134 7679.00 Au Minimax Mineral Exploration
109 1953.00 Au,precious,base Consolidated Ores Philippines
103 433.98 Ni Claver Mineral Development
84 1062.36 Limestone,Silica Pacific Cement Philippines
78 697.05 Cr,Ni East Coast Mineral Resources
72 25000.00 Ni,Co,Chrome,Fe Pacific Nickel Philippines
34 405.00 Au Individual holder
33 486.00 Au Individual holder
31 3696.00 Au,Cr Vista Buena Mining
28 570.00 Cr Minahang Bayan ng Albor
25 486.00 Cr Minahang Bayan ng Mamamayan ng San Jose
22 729.00 Cr E.L. Enterprises
18 3564.00 Ni CTP Construction & Mining
16 4799.00 Au Marcventures Mining & Development
15 4860.00 Au Carac-an Development
11 648.00 Cr Minahang Bayan ng mga Mamamayan ng Dinagat
10 1198.00 Cr Century Peak Mining
8 1134.00 Cr Naredico
7 4376.00 Ni Surigao Integrated / Platinum Group
4 1480.00 Au San Manuel Mining
3 1296.00 Cr Comet Mining
2 972.00 Cr Sinosteel Philippines HY"""
# Page transcription in printed order. Each pair below gives MMSS plus fractional digits
# for north latitude and east longitude. Taganito also has lettered corners.
raw={246:"""452922 431882
453802 431229
460057 430400
461215 430299
461800 425612
461407 424870
460943 424692
461114 423744
460956 423076
460232 422716
460179 420397
462333 420459
463850 420956
464672 420765
465273 415670
470451 415570
472085 414988
473805 414835
472554 420310
473121 421833
472841 422278
473171 423528
473779 423793
474900 424653
473941 425006
472220 424974
471377 425831
471421 431092
470875 432076
471509 433009
472031 434054
470732 434153
465762 434880
465979 440687
465837 440925
464569 440475
464823 435552
464575 434641
463495 433769
462480 433122
461397 432873
460644 431514
460046 431032
454869 431154
454317 431853
452664 432110
482028 425541
482700 425017
482797 424338
484202 424230
484368 425058
482731 430170""",
266:"""1 3000 4700
2 3300 4700
3 3300 4837
3a 3253 4845
3b 3251 4850
3c 3249 4900
4 3230 4900
5 3230 5047
5a 3223 5053
5b 3222 5107
5c 3215 5115
5d 3208 5130
6 3200 5130
7 3200 5100
8 3130 5100
9 3130 5130
10 3200 5130
10a 3200 5139
10b 3151 5144
10c 3149 5149
10d 3140 5152
10e 3140 5156
10f 3133 5200
11 3130 5200
12 3100 5200
13 3100 5230
13a 3044 5230
13b 3043 5227
13c 3042 5221
13d 3037 5218
13e 3035 5212
14 3030 5213
15 3030 5200
16 3000 5200
16a 3000 5240
16b 2955 5248
16c 2957 5257
17 2951 5300
18 2900 5300
19 2900 5130
20 3000 5130
21 3000 5030""",
210:"""1929936 4251065
1939105 4254458
1935744 4303716
1958471 4312128
1958463 4315763
2017991 4315808
2017964 4328111
2047887 4327150
2048817 4356718
2019539 4357656
2015938 4351853
2013010 4351946
2012885 4348004
2009469 4348114
2009365 4344828
2008160 4345366
1948361 4345321
1948653 4335461
1929125 4335416
1929311 4332773
1925663 4331490
1929023 4322232
1919885 4318839
1923215 4309581
1932384 4312974
1929023 4322232
1938191 4325626
1941551 4316368
1932383 4312974
1935744 4303716
1926575 4300323""",
264:"""1843018 4305196
1853035 4237399
1843859 4234028
1853874 4206231
1921402 4216344
1924741 4207078
2005819 4222170
2006317 4217371
2045161 4221489
2044142 4231296
2009300 4227602
2003943 4242467
1954767 4239095
1951429 4248361
2009781 4255105
2003103 4313637
2017883 4315480
2021386 4315480
2021386 4323608
2030001 4323608
2030000 4327366
2017882 4327783
2017883 4315480
2003103 4313637
1935576 4303522
1938914 4254256
1929738 4250884
1926400 4300150
1935576 4303522
1932236 4312788
1941412 4316159
1938074 4325425
1928898 4322053
1932236 4312788
1923060 4309416
1919722 4318682
1928898 4322053
1925558 4331319
1929029 4332595
1929029 4335238
1948558 4335237
1948558 4345097
2008087 4345096
2009292 4344555
2009403 4347840
2012820 4347722
2012953 4351664
2015880 4351564
2019494 4357359
2048770 4356351
2048664 4353222
2050640 4353222
2050641 4403082
2040877 4403083
2040877 4412943
2035736 4412944
2035059 4411297
2026040 4415076
2022298 4405969
2017801 4407853
2014572 4402207
2006116 4407137
2001234 4358598
1952777 4403528
1947895 4354989
1939439 4359919
1929706 4342821
1922220 4340585
1854691 4330470
1858031 4321204
1839679 4314461"""}

# Filename, USGS candidate, scope. Yearbook labels retained independently.
joins={
 'h23':(79,'Agreement','Official name, operator and island. Contains three references under every tested conversion. The barangay layer differs.'),
 'TMC':(33,'Agreement','Amendment and Claver operation. Commodity conflict with the GIS remains.'),
 'AMRI':(63,'Lead','Adnama and Claver agree. No confirmation of the Urbiztondo name here.'),
 'AMVI':(64,'Operation','Agata and Tubay agree. The agreement covers three municipalities.'),
 'CMC':(67,'Operation','Cagdianao operator and Dinagat. The similarly named Claver operation is separate.'),
 'CNC':(68,'Operation','Carrascal operator and municipality. No Bon-ot working identified.'),
 'CPC-NMP':(69,'Lead','Two Century Peak projects include Loreto. The generic name cannot distinguish them.'),
 'CPC-P2MP':(70,'Operation','Century Peak and Parcel II agree. The Rapid City alias needs another source.'),
 'CTPCMC-Adlay':(73,'Operation','Project and operator named together.'),
 'CTPCMC-Dahican':(74,'Operation','Project and operator named together.'),
 'GRC':(48,'Lead','Operator and Tubod agree. This sheet spans four municipalities.'),
 'LMC':(81,'Lead','Common operator and Libjo. The yearbook lists Lone, the bureau lists Osmeña and Plaridel.'),
 'MMDC':(84,'Lead','Cantilan is one of three municipalities.'),
 'MMPRC':(0,'Processing','Rosario processing record. No ore source assigned.'),
 'OVMPC':(144,'Lead','Oriental Vision and Tubajon are compatible. No Palhi working named.'),
 'PGMC':(78,'Lead','Claver operator. The survey name alone cannot identify a specific Cagdianao working.'),
 'PMC':(51,'Lead','Philsaga and both municipalities agree. The 2015 map also lists 299 in this area.'),
 'SPHYMC':(89,'Operation','H.Y. and Loreto agree. No chromium grade follows from nickel ore tonnage.'),
 'SRMI':(90,'Lead','SR Metals has multiple historical titles in Tubay.'),
 'THPAL':(28,'Processing','HPAL plant reports chromite output. It has a processing permit distinct from the mine agreement.')
}
def browse():
    results=[]
    for key in ('ph','ph2'):
        a=meta(key)
        assert a['from']==len(results)and a['total']==129
        for j,x in enumerate(a['results'],1):
            assert x['countries']==[{'code':'PH','name':'Philippines'}]
            results.append(dict(key=str(x['id']),file=key+'.json',row=j,ocid=x['open_contracting_id'],name=x['name'],
                     catalogued=x.get('date_signed')or '',resource=', '.join(x.get('resource')or []),category=' '.join(x['category'])))
    assert len(set(t['ocid']for t in results))==len(results)==129
    table('catalogue',results)

def evidence():
    import fitz
    direct=[]
    for y in (22,23):
        f='dir%d.pdf'%y
        doc=fitz.open(d/f)
        for page in (1,2):
            m=doc[page-1]
            t,=m.find_tables().tables
            for j,row in enumerate(t.extract(),1):
                fields=[norm(v or '')for v in row]
                if fields[9]not in ('MPSA','MPP'):continue
                number=str(int(fields[10].split('-')[0]))
                kind=fields[9]
                direct.append(dict(key=f'D{y}-{kind}-{number}',file=f,pdf=page,band=j,year=2000+y,
                             kind=kind,number=number,permit=fields[10],province=fields[1],town=fields[2],
                             output=fields[3],holder=fields[4],operator=fields[5],start=fields[11],end=fields[12],
                             area=fields[13],status=fields[15]or fields[16]))
    assert len(direct)==48
    table('editions',direct)
    facts=[]
    for f,(idx,verdict,note)in joins.items():
        doc=fitz.open(d/(f+'.pdf'))
        s=norm(doc[0].get_text())
        name=re.split(r' Mineral (?:Production Sharing Agreement|Processing Permit)',s)[0]
        assert len(name)<135
        close=lambda a,b:s.split(a)[1].split(b)[0].strip()
        permit=close('Tenement:',' Date ')
        kind=permit.split()[0].split('-')[0]
        number=str(int(re.search(r'\d+',permit)[0]))
        assert kind in ('MPSA','MPP')
        gross=s.split('Gross Output ')[1]
        none=gross.startswith('No production data')
        products=re.findall(r'([0-9][0-9.,]*) (Dry Metric Tons|Wet Metric Tons|kilograms|Dry Kilograms) of (.+?) (?:worth|\(estimated)',gross.split('Exports')[0])
        assert len(products)==(0 if none else {'THPAL':3,'MMPRC':2,'GRC':2}.get(f,1)),f
        assert len(permit)<80 and (number!='246'or f=='h23')
        if f=='OVMPC':assert '423,547.00 WMT' in gross
        facts.append(dict(key=f,year=2023,file=f+'.pdf',heading=name,number=number,kind=kind,permit=permit,
                     approval=close('Tenement:',' Date of Expiration:').removeprefix(permit).strip(),
                     end=close('Date of Expiration:',' Contract Area:'),location=close('Location:',' Mineral '),
                     products=' · '.join(' '.join(t)for t in products),facility='PHL%04d'%idx if idx else '',
                     scope=verdict,note=note))
    table('profiles',facts)


def decode(k):
    for i,line in enumerate(raw[k].splitlines(),1):
        lat,lon=line.split()[-2:]
        def z(num):
            assert int(num[:2])<60 and int(num[2:4])<60
            return int(num[:2])/60+float(num[2:4]+'.'+num[4:])/3600
        x,y=(125,9)if k in (246,266)else(123,10)
        page=6 if i<={246:14,266:24,210:31,264:22}[k] else 7
        ref=line.split()[0]if k==266 else str(i-46 if k==246 and i>46 else i)
        yield dict(number=k,pdf=page,ordinal=i,parcel=('II'if i>46 else 'I')if k==246 else 'Whole',
                   corner=ref,N_deg=y,N_mmss=lat,E_deg=x,E_mmss=lon,lon=x+z(lon),lat=y+z(lat))

def trials():
    from pyproj.transformer import TransformerGroup
    for epsg,ids in [(4326,['WGS84']),(4683,['PRS92']),(4253,['Luzon1','Luzon2'])]:
        available=TransformerGroup(epsg,32651,always_xy=True,allow_ballpark=False).transformers
        for key in ids:
            t,=[t for t in available if epsg!=4253 or 'Luzon 1911 to WGS 84 ('+key[-1]+')' in t.description]
            yield key,t

def georef():
    import fitz,numpy as np,shapely as sh
    doc=fitz.open(d/'map15.pdf')
    m=doc[0]
    drawings=m.get_drawings()
    words=m.get_text('words')
    lines=drawings[9770]['items']
    assert len(lines)==18 and drawings[9770]['color']==(1,0,1)
    xs=sorted(set(k[1].x for k in lines if k[1].x==k[-1].x))
    ys=sorted(set(k[1].y for k in lines if k[1].y==k[-1].y))
    def affine(ticks,values,axis):
        for t,z in zip(ticks[1:-1],values[1:-1]):
            label="%dº%02d'%s"%(int(z),round(z%1*60),axis)
            assert any(s==label and abs(((a+c if axis=='E'else b+e)/2)-t)<28 for a,b,c,e,s,*_ in words),label
        f=np.polyfit(ticks,values,1)
        assert np.max(np.abs(np.polyval(f,ticks)-values))<.00015
        return f
    fx=affine(xs,np.arange(125,126.6,.25),'E')
    fy=affine(ys,np.arange(10.5,7.9,-.25),'N')
    def number(v):return float(np.polyval(fx,v.x)),float(np.polyval(fy,v.y))
    selected={i:a for i,a in enumerate(drawings)if a['fill']==(1,0,0)and a['color']==(1,1,1)}
    labels=[(int(s),sh.Point((x+r)/2,(y+b)/2))for x,y,r,b,s,*_ in words if x<1895 and 398<y<3551 and s.isdigit()and len(s)<=3]
    outlines=[]
    for i,t in selected.items():
        seq=t['items']
        v=[]
        if len(seq)==1 and seq[0][0]=='re':
            a=seq[0][1];v=[a.tl,a.tr,a.br,a.bl]
        elif all(k[0]=='l'for k in seq)and all(k[-1]==b[1]for k,b in zip(seq,seq[1:])):
            v=[k[1]for k in seq]+([seq[-1][-1]]if seq[-1][-1]!=seq[0][1]else [])
        findings=Counter()
        reason='Compound path'
        if v:
            p=sh.Polygon(v)
            findings=Counter(k for k,b in labels if p.contains(b))
            reason=('Self-touching path'if not p.is_valid else 'No internal label'if not findings else
                    'Split or competing labels'if len(findings)!=1 or sum(findings.values())%9 else '')
        if i==5693:
            assert not reason or reason=='No internal label'
            findings=Counter({246:0});reason=''
        outlines.append((i,v,findings,reason))
    assert len(outlines)==78
    return outlines,number

def profiles():
    import numpy as np,pyproj,pyogrio,shapely as sh
    from shapely.geometry import Polygon,Point
    from datetime import datetime,timezone,timedelta
    G=pyproj.Transformer.from_crs(4326,32651,always_xy=True)
    inverse=pyproj.Transformer.from_crs(32651,4326,always_xy=True)
    geo=pyproj.Geod(ellps='WGS84')
    def geoha(shape):
        poly=sh.transform(shape,inverse.transform,interleaved=False)
        return abs(geo.geometry_area_perimeter(sh.orient_polygons(poly))[0])/1e4
    def xy(p):return [float(round(v,2))for v in p]
    info,_,gg,fields=pyogrio.raw.read(old/'PH_Adm4_BgySubMuns.shp.zip',columns=['adm4_psgc'])
    assert info['crs']=='EPSG:32651'
    def barangay(k):
        j,=np.where(fields[0]==int(k))[0]
        g=sh.from_wkb(gg[j])
        assert g.is_valid
        return g
    biga=barangay('0702251004');soriano=barangay('0702251016');tal=barangay('1606725012')
    sanjose=barangay('1606724040')
    tag=json.loads((old/'taganito.json').read_bytes())['features'][0]
    published=tag['geometry']['rings'][0]
    assert published[0]==published[-1]and len(published)==43
    tpoly=sh.make_valid(Polygon([G.transform(*p)for p in published]))
    assert len(tpoly.interiors)==1
    eight=timezone(timedelta(hours=8))
    local=[datetime.fromtimestamp(tag['attributes'][key]/1000,eight).date().isoformat()for key in ('DateApproved','DateExpiration')]
    assert local==['2008-07-28','2033-07-28']
    controls,number=georef()
    corners=[number(v) for i,path,hits,reason in controls if i in (5692,5693)for v in path]
    assert len(corners)==52
    printed={k:list(decode(k))for k in raw}
    for row,v in zip(printed[246],corners,strict=True):
        row.update(map_lon=round(v[0],9),map_lat=round(v[1],9),
                   map_residual_m=round(math.dist(G.transform(*v),G.transform(row['lon'],row['lat'])),3))
    assert max(t['map_residual_m'] for t in printed[246])<17
    # The order matters. Compare each pair individually, including repeated corners 6 and 10.
    for row,v in zip(printed[266],published[:-1],strict=True):
        row.update(map_lon=v[0],map_lat=v[1])
    for k in (210,264):
        for row in printed[k]:row.update(map_lon='',map_lat='')
    table('corners',sum(printed.values(),[]))
    samples={}
    for t in read('working'):
        if t['key'] in ('M621','M622'):samples[t['key']]=Point(*G.transform(float(t['lon']),float(t['lat'])))
    for t in read('neighbours'):
        if t['key']=='M621':samples[t['core']]=Point(*G.transform(float(t['lon']),float(t['lat'])))
    assert all(sanjose.contains(q) for k,q in samples.items()if k!='M622')
    rows=[];residuals=[];figures={}
    for key,t in trials():
        shapes={}
        for k,points in printed.items():
            vec=[t.transform(row['lon'],row['lat'],errcheck=True)for row in points]
            p=sh.MultiPolygon([Polygon(vec[:46]),Polygon(vec[46:])])if k==246 else Polygon(vec)
            lines=sh.make_valid(p)
            shape=sh.make_valid(p,method='structure')
            area=sh.union_all([q for q in sh.get_parts(lines)if q.geom_type in ('Polygon','MultiPolygon')])
            # 210 corners 25/29 differ by 0.001" latitude, leaving a tiny sliver.
            assert area.symmetric_difference(shape).area<.001 and shape.is_valid and abs(area.area-p.area)<.001
            if k!=210:assert area.equals(shape)
            shapes[k]=shape
        for k,p in shapes.items():
            r=dict(key=str(k)+'-'+key,number=k,model=key,op={'WGS84':'','PRS92':15708,'Luzon1':1161,'Luzon2':1162}[key],
                   grid_ha=round(p.area/1e4,4),geo_ha=round(geoha(p),4),components=len(sh.get_parts(p)),
                   overlap_ha='',biga_pct='',soriano_pct='',talavera_pct='',sanjose_pct='',M621='',COM='',ASI='',
                   M622='',mean_m='',max_m='',xor_ha='')
            def margin(pt):return round(p.boundary.distance(pt)*(1 if p.contains(pt)else -1),2)
            if k==266:
                e=[]
                for row,v in zip(printed[k],published[:-1],strict=True):
                    dist=math.dist(G.transform(*v),t.transform(row['lon'],row['lat']))
                    e.append(dist)
                    residuals.append(dict(model=key,ordinal=row['ordinal'],corner=row['corner'],residual_m=round(dist,6)))
                r.update(mean_m=round(sum(e)/len(e),5),max_m=round(max(e),5),xor_ha=round(p.symmetric_difference(tpoly).area/1e4,4),M622=margin(samples['M622']))
            if k==246:
                r.update(talavera_pct=round(100*p.intersection(tal).area/p.area,3),sanjose_pct=round(100*p.intersection(sanjose).area/p.area,3),
                         M621=margin(samples['M621']),COM=margin(samples['COM00541.00']),ASI=margin(samples['ASI-1275']))
                assert min(r['M621'],r['COM'],r['ASI'])>0
            if k in (210,264):
                r.update(overlap_ha=round(shapes[210].intersection(shapes[264]).area/1e4,4),
                         biga_pct=round(100*p.intersection(biga).area/p.area,3),
                         soriano_pct=round(100*p.intersection(soriano).area/p.area,3))
            rows.append(r)

        def rings(p):
            return [[xy(v)for v in ring.coords]for q in sh.get_parts(p)if q.geom_type=='Polygon'for ring in (q.exterior,*q.interiors)]
        for k,p in shapes.items():
            other=tal if k==246 else tpoly if k==266 else shapes[474-k]
            x,y,X,Y=(p.union(other)if k in (210,264)else p).bounds
            frame=sh.box(x-350,y-350,X+350,Y+350)
            background={}if k==266 else ({'San Jose':sanjose}if k==246 else {'Biga':biga,'Don Andres Soriano':soriano})
            figures[str(k)+'-'+key]=dict(rings=rings(p),against=rings(other.intersection(frame)),
                   back={s:rings(q.intersection(frame).simplify(12))for s,q in background.items()},
                   points={s:xy(q.coords[0])for s,q in samples.items()if (k==246 and s!='M622')or(k==266 and s=='M622')})
    table('operations',rows)
    table('residuals',residuals)
    put('-plans.json',(pack(figures)+'\n').encode())
    titles=[];paths=[]
    for index,line in enumerate(register.splitlines(),1):
        k,ha,what,who=line.split(' ',3)
        titles.append(dict(key=k,line=index,ha=ha,metals=what,holder=who))
    assert len(titles)==len({t['key'] for t in titles})==53
    table('titles',titles)
    for i,v,labels,why in controls:
        k=next(iter(labels)) if not why else ''
        if k: assert str(k) in {t['key']for t in titles},k
        record=dict(key=str(i),number=k,labels=' '.join(str(x)+'×'+str(y)for x,y in labels.items()),
                    reason=why or ('Parcel II · corner match'if i==5693 else 'Internal label'),site='',lon='',lat='',ha='')
        if k:
            poly=Polygon([number(t)for t in v])
            assert poly.is_valid
            point=poly.representative_point()
            assert point.within(poly)
            record.update(site='PHH-'+str(i),lon=round(point.x,7),lat=round(point.y,7),ha=round(abs(geo.geometry_area_perimeter(poly)[0])/1e4,3))
        paths.append(record)
    table('paths',paths)
    print('Sheet paths',Counter(r['reason']for r in paths),len({r['number'] for r in paths if r['site']}))

# Cached full text of Figueroa et al. was readable. Raw PDF unavailable in the local cache.
# No implied individual measurements, pooled analysis or interpolated ice temperatures.
def geology():
    s=norm((d/'acu.html').read_text('utf-8'))
    assert all(k in s for k in ('220 to 230','280 to 290','230 to 240','GW','10.1016/j.oregeorev.2022.104826'))
    assert meta('acumeta')['message']['DOI']=='10.1016/j.oregeorev.2022.104826'
    abstract=meta('gases')
    assert abstract['doi'].endswith(meta('saw')['message']['DOI'])
    text=' '.join(word for i,word in sorted((k,w)for w,ii in abstract['abstract_inverted_index'].items()for k in ii))
    assert 'CO 2 , CO, H 2 , NO, H 2 S, SO 2 , and CH 4' in text and 'less than 1 mole percent relative to H 2 O' in text
    table('gas',[dict(key='A79',paper='10.2113/gsecongeo.74.6.1420',scope='Antamok and Acupan',
                      detected='CO2 CO H2 NO H2S SO2 CH4',operator='<',combined=1,units='mol per 100 mol water',
                      locator='Abstract · gas analyses',limit='No individual gas amounts, host, vein or growth-stage assignment here.')])
    intervals=[
        ('I','Liquid-rich',220,230,'','',1.9,4.0,'Liquid','A–B'),
        ('I','Vapor-rich',230,480,'','','',8.7,'Liquid','A–B'),
        ('II','Liquid-rich',280,290,'','',2.1,4.3,'Liquid','C–D'),
        ('II','Vapor-rich',170,480,'','','',13.1,'Liquid and vapor','C–D'),
        ('III','Liquid-rich',230,240,280,290,1.1,6.0,'Two modes','E–F'),
        ('III','Vapor-rich',248,418,'','',4.7,5.9,'Unspecified','E–F')]
    table('balatoc',[dict(key='F'+str(n),stage=k,host={'I':'Gray quartz','II':'White quartz','III':'Clear quartz'}[k],
                        material='GW 4/7 cement' if k=='III' else '90 and 99 veins',
                        level='L-1875'if k=='III'else'L-2000',phase=kind,th_lo=lo,th_hi=hi,second_lo=u,second_hi=v,
                        th_unit='°C',report=note,salt_lo=a,salt_hi=b,salt_unit='wt% NaCl equivalent',
                        locator='§4.2 · Figure 9'+fig,verification='Web full text · group ranges only')
                for n,(k,kind,lo,hi,u,v,a,b,note,fig)in enumerate(intervals,1)])
    names='99Vn-py1 99Vn-py2 99Vn-py4 90Vn-py1 GW3/13-py1 GW6-py1 GW11-py1-1 GW11-py1-2 GW4/7-py1 GW4/7-py2-1 GW4/7-sp1-1 GW4/7-sp1-2 GW4/7-sp2'
    delta='1.092 1.048 1.245 1.479 0.80 1.24 1.46 1.51 -1.49 -1.50 -1.56 -1.49 -1.57'
    stages='I II II II III III IV IV V V V V V'
    table('sulfur',[dict(key='S'+str(n),sample=a,stage=c,mineral='Sphalerite'if '-sp'in a else 'Pyrite',
                         d34S_CDT_per_mil=b,locator='Table 1 · data row '+str(n),verification='Web full text · solid sulfide')
                     for n,(a,b,c) in enumerate(zip(names.split(),delta.split(),stages.split(),strict=True),1)])
    stages=[
      ('I','Veins','Pyrite','Marcasite','Replacement','§4.1 · Fig. 6E'),
      ('I–II','90 and 99','Gray quartz','White quartz','Wall to centre transition','Fig. 5A'),
      ('II–III','GW breccias','White quartz','Clear quartz','Gradational infill in several breccias','§4.1 · Stage II'),
      ('III','Breccia','Pyrite','Chalcopyrite','Included in a late sulfide','Fig. 7D'),
      ('III','GW 3/13','Breccia infill','Stibnite','Cross-cutting veinlets','§4.1 · Fig. 7F'),
      ('IV','Breccia','Bladed calcite','Quartz','Partial replacement. Quartz generation unspecified.','Fig. 7G'),
      ('IV','GW 11 and GW 4/7','','','Calcite. Contact with the preceding stages unresolved.','Fig. 5C–D'),
      ('V','GW 4/7 and GW 6','','','Gypsum with minor sulfides. Local contact order unresolved.','§4.1 · Fig. 5E')]
    table('events',[dict(key='B'+str(i),stage=k,area=area,earlier=a,later=b,texture=r,locator=loc,
                         verification='Web full text · figure referenced by authors')
                    for i,(k,area,a,b,r,loc)in enumerate(stages,1)])

def register_sources():
    import fitz
    from urllib.parse import urlsplit
    records=[];pages=[]
    targets={'map15':[1],'dir22':[1,2],'dir23':[1,2],'ecc':[2],'rc1109':[4],
             'rc85':[1,2,6,7],'rc92':[1,2,6],'rc104':[1,2,6,7],'mpsa':[1,2,6,7]}
    for f in joins:targets[f]=[1]
    for n in (98,85,92,104,1109):
        k='mpsa'if n==98 else 'rc'+str(n)
        item=meta('api'if n==98 else k)
        assert item['id']==n and item['file'][0]['byte_size']==(d/(k+'.pdf')).stat().st_size
        assert item['file'][0]['url']==(d/(k+'.pdf.url')).read_text().strip()
        assert item['open_contracting_id']==next(r['ocid'] for r in read('catalogue')if r['key']==str(n))
    for f,numbers in targets.items():
        doc=fitz.open(d/(f+'.pdf'))
        for n in numbers:
            text=norm(doc[n-1].get_text())
            pages.append(dict(file=f+'.pdf',pdf=n,method='text'if text else '72 dpi RGB',
                sha256=sha(text.encode() if text else doc[n-1].get_pixmap().samples)))
    table('hpages',pages)
    other='ph.json ph2.json api.json rc85.json rc92.json rc104.json rc1109.json new.html acu.html acumeta.json saw.json gases.json'.split()
    for name in [f+'.pdf'for f in targets]+other:
        b=(d/name).read_bytes()
        url=(d/(name+'.url')).read_text().strip()
        assert urlsplit(url).scheme=='https'
        records.append(dict(file=name,url=url,bytes=len(b),sha256=sha(b)))
    table('hsources',records)

def corroborate():
    import subprocess
    def extract(f,page):
        return subprocess.check_output(['pdftotext','-q','-layout','-f',str(page),'-l',str(page),'-enc','UTF-8',str(d/f),'-']).decode('utf-8')
    count=0
    for r in read('profiles'):
        t=norm(extract(r['file'],1))
        if not r['products']:assert 'No production data' in t
        for product in r['products'].split(' · ') if r['products']else []:
            n=product.split()[0]
            assert n in t,(r['key'],n)
            count+=1
    assert count==22
    print('Gross output numeric fields checked in Poppler',count)

def check(data,original,poppler):
    if original:
        profiles()
        geology()
        register_sources()
    out={k:read(k) for k in ('hsources hpages editions profiles titles paths corners residuals operations catalogue gas events balatoc sulfur').split()}
    out['plans']=json.loads((root/'Vugg-Suyoc-plans.json').read_bytes())
    assert len(out['plans'])==len(out['operations'])==16
    assert len(out['corners'])==196 and len(out['residuals'])==168
    assert len(out['paths'])==78 and sum(bool(r['site'])for r in out['paths'])==53
    assert Counter(t['model'] for t in out['residuals'])=={k:42 for k in ('WGS84','PRS92','Luzon1','Luzon2')}
    assert max(float(r['residual_m'])for r in out['residuals']if r['model']=='Luzon1')<.07
    assert len(out['editions'])==48 and len(out['profiles'])==20 and len(out['catalogue'])==129
    assert len(out['balatoc'])==6 and len(out['sulfur'])==13 and len(out['events'])==8
    assert len({(t['year'],t['kind'],t['number'])for t in out['editions']})==len(out['editions'])
    assert all(t['facility'] in {q['key']for q in read('yearbook')}for t in out['profiles']if t['facility'])
    for k in ('M621','M622'):
        assert next(r['site'] for r in read('working')if r['key']==k)
    lookup={r[7]:r[:2]for r in data['rows']if r[7]in ('COM00541.00','ASI-1275','IPP-PHL068')}
    assert len(lookup)==3
    for r in read('neighbours'):
        if r['key']=='M621':assert list(lookup[r['core']])==[float(r['lon']),float(r['lat'])]
    if poppler:corroborate()
    return out
