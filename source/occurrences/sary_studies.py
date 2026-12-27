"""Compare the Soviet and post-Soviet map compilation, later assessments and project filings."""
from sary import *
from pyproj import Geod
import math
GEOD=Geod(ellps='WGS84')
SHEETS=[('W',1,'KZ_prospectsCu'),('T',2,'TZ_Cu-deposits'),('N',4,'CS-NCS_deps-occurrences'),
    ('U',4,'CS-KU_Cu-occurrences'),('Z',4,'CS-ZA_other-min-locs'),('D',4,'CS-NCS_ore-outlines'),
    ('A',4,'CS-ZA_ore-outlines'),('TS','teniz','TZssCuPros'),('CS','chu','CS_Deposits_Prospects_AreasPrognosticResourceEstimate')]
def distance(x,y,a,b):return GEOD.inv(float(x),float(y),float(a),float(b))[2]
def layers():
    for label,k,s in SHEETS:
        if k=='chu':
            a,ids,g,vs=io.raw.read(gdb(),layer=s,return_fids=True);member=s
        else:
            member=next(n for n in archive(k).namelist()if n.endswith('/'+s+'.shp'))
            a,ids,g,vs=io.raw.read(base(k)+member,encoding='CP1251' if k!='teniz'else None,return_fids=True)
        yield label,k,s,member,a,ids,sh.from_wkb(g),[dict(zip(a['fields'],row))for row in zip(*vs)]


def plain(d):
    return {k:(''if v is None or isinstance(v,float) and math.isnan(v)else v.item()if isinstance(v,np.generic)else v)for k,v in d.items()}
def manifest():
    # Keep map copies visible. Repeated shapefiles need not be independent observations.
    for k in range(1,5):
        with archive(k)as z:
            for v in z.infolist():
                if not v.filename.lower().endswith(('.shp','.prj','.dbf','.shx','.mxd','.jpg','.tif')):continue
                yield dict(file=str(k)+'.zip',member=v.filename,bytes=v.file_size,crc32=f'{v.CRC:08x}',sha256=sha(z.read(v)))
def survey():
    country=sh.union_all(sh.from_wkb(io.raw.read(D/'adm.geojson')[2]))
    regions=[];points=[];areas=[]
    for key,k,s,member,a,ids,g,rows in layers():
        f=str(k)+'.zip';old=key not in ('CS','TS')
        source=CRS(a['crs'])
        if old:
            # ESRI custom label for N and D. Verify the numerical projection before using the EPSG definition.
            test=Transformer.from_crs(source,source.geodetic_crs,always_xy=True)
            test2=Transformer.from_crs(28412,4284,always_xy=True)
            assert np.max(np.abs(np.subtract(test.transform(12345000,5170000),test2.transform(12345000,5170000))))<1e-8
            assert abs(source.ellipsoid.semi_major_metre-6378245)<.001
        raw=Transformer.from_crs(28412,4284,always_xy=True) if old else Transformer.from_crs(source,4326,always_xy=True)
        tx=Transformer.from_crs(28412 if old else source,4326,always_xy=True)
        assert sh.is_valid(g).all() and len(ids)==len(rows)
        ll=sh.transform(g,tx.transform,interleaved=False)
        regions.append(dict(layer=key,member=member,records=len(g),input_crs=a['crs'],output_crs='EPSG:4326',
            operation=tx.get_last_used_operation().definition if old else tx.definition,file=f,sha256=fingerprint(f),url=url(f)))
        for order,(fid,p,q,r)in enumerate(zip(ids,g,ll,map(plain,rows),strict=True),1):
            baseinfo=dict(id=key+'-'+str(order),layer=key,fid=int(fid),row=order)
            if key in ['A','D']:
                areas.append(dict(**baseinfo,name=r['Title'],raw=pack(r),geometry=sh.to_geojson(q)))
                continue
            x,y=raw.transform(p.x,p.y)
            lx,ly=(r['LONGITUDE'],r['LATITUDE']) if old else (r['Longitude'],r['Latitude'])
            nm=r.get('NAME',r.get('Name',''))
            typ=r.get('TYPE')or r.get('TDEF')or r.get('SiteStatus')or {'T':'Copper deposit or occurrence','U':'Copper occurrence','Z':'Other mineral locality'}.get(key,'')
            mat=r.get('MINERALS',r.get('Comm_major','Cu'if key in ('U','T')or'cupriferous'in typ else''))
            extra=r.get('MINERALS0',r.get('Comm_minor',''))
            points.append(dict(**baseinfo,name=nm,alias=r.get('SYNONYM',r.get('Name_other','')).strip(),kind=typ,material=mat,
                secondary=extra,source_x=p.x,source_y=p.y,field_lon=lx,field_lat=ly,native_lon=x,native_lat=y,lon=q.x,lat=q.y,
                field_delta_m=round(distance(lx,ly,x,y),3),wgs_delta_m=round(distance(lx,ly,q.x,q.y),3),
                inside='yes'if country.contains(q)else'no',raw=pack(r)))
    return dict(layers=regions,prospects=points,ore=areas)

def pairs(points):
    def key(x):return re.sub('[^0-9a-z]','',x.lower())
    for left,right in [('TS','T'),('CS','N')]:
        for r in points:
            if r['layer']!=left:continue
            matches=[]
            for v in points:
                if v['layer']!=right:continue
                def gap(a,b):return distance(r['lon'],r['lat'],v[a],v[b])
                matches.append((gap('lon','lat'),gap('field_lon','field_lat'),v))
            near=min(matches,key=lambda x:x[0])
            attrs=min(matches,key=lambda x:x[1])
            def equal(v):return bool(key(v['name'])) and key(v['name'])in (key(r['name']),key(r['alias']))
            byname=[v['id']for _,_,v in matches if equal(v)]
            yield dict(later=r['id'],name=r['name'],nearest=near[2]['id'],nearest_name=near[2]['name'],
                distance_m=round(near[0],2),field_nearest=attrs[2]['id'],field_gap_m=round(attrs[1],2),
                same_label='yes'if equal(near[2])else'no',label_hits=' '.join(byname))
def cached(refresh=False):
    p=D/'vectors.json'
    if refresh or not p.exists():p.write_bytes(pack(survey()).encode())
    return json.loads(p.read_bytes())


PITS=['Kipshakpay','Maly Kipshakpay','Akchi-Spassky','Sredny Spassky','Maly Spassky','Kresto','Annensky','Zlatoust-Belovsky','Zhartas','Nikolsky','Promezhutochny','Bolnichny','Taskora','Zapadny','Taskuduk']
def tips():
    # DOC stream contains one contiguous UTF-16LE table. Store offsets in bytes of the decompressed member.
    with archive('236153')as z:
        member,=z.namelist()
        data=z.read(member)
    key='Географические координаты отвалов'
    start=data.index(key.encode('utf-16le'))
    end=data.index(b'\x0c\x00',start)
    t=data[start:end].decode('utf-16le')
    raw=read('27518.html').decode()
    from lxml.html import fromstring
    body=next(v for v in fromstring(raw).xpath('//text()')if 'Кипшапкай' in v and 'Жартас' in v)
    listed=re.findall(r'карьер\s+«?([^»]+)»',body)
    assert len(listed)==len(PITS)
    group={re.sub(r'\W','',s.replace('Кипшапкай','Кипшакпай').replace('Акчий','Акчи')):(s,name)
        for s,name in zip(listed,PITS)}
    def dms(v):
        return deg(*re.fullmatch(r'(\d+)°(\d+)´(\d+,\d+)´+',v).groups())
    offset=start;found=[]
    for line in t.split('\x07\x07'):
        ix=offset;offset+=len(line.encode('utf-16le'))+4
        if line.endswith(' гг.'):period=line[:9]
        if line.startswith('Карьер «'):
            title=line[8:-1]
            listed_name,name=group[re.sub(r'\W','',title)]
        if not line[:1].isdigit() or '\x07'not in line:continue
        code,kind,sub,mode,lat,lon=line.split('\x07')
        assert sub=='001' and len(code)==4
        found.append(dict(id=period[:4]+'-'+code,pit=name,printed=title,period=period,source_id=code,material=kind,
            operation=mode,dms_lat=lat,dms_lon=lon,lat=dms(lat),lon=dms(lon),member=member,member_sha256=sha(data),byte=ix,
            table=3,file='236153.zip',url=url('236153.zip')))
    assert len(found)==t.count('°')//2
    pits=[]
    for printed,name in zip(listed,PITS):
        rows=[r for r in found if r['pit']==name]
        def ids(k):return ' '.join(r['source_id']for r in rows if r['period'].startswith(k))
        pits.append(dict(pit=name,listed=printed,table_name=rows[0]['printed']if rows else'',before=ids('2026'),after=ids('2030'),
            note='Dump references only'if rows else'Listed in agenda, no named group in Table 3',url=url('27518.html')))
    return pits,found

def features(data,polys):
    # Stage all spatial comparisons as leads, including disagreements.
    tr=Transformer.from_crs(4326,32642,always_xy=True)
    def utm(shape):return sh.transform(shape,tr.transform,interleaved=False)
    for k,i,h in [('D-1',7,1),('D-2',10,7),('A-4',10,7),('D-4',6,5),('D-3',None,2),('D-6',None,3),
                     ('D-7',None,4),('D-8',None,6),('D-9',None,8),('A-2',None,8),('A-5',10,7),('A-1',None,8)]:
        poly=utm(polys[k])
        for a,r in [('assessment',next(v for v in data['prospects']if v['id']=='CS-'+str(h))),('filing',data['sites'][i-1]if i else None)]:
            if not r:continue
            refid=r.get('site')or r['id']
            if a=='assessment':assert refid=='CS-'+str(h)
            p=utm(sh.Point(float(r['lon']),float(r['lat'])))
            yield dict(area=k,reference=refid,relation='inside'if p.within(poly)else'outside',
                edge_m=round(poly.boundary.distance(p)),scope='Group reference only'if refid=='KQS-6'else'Compare ore extent only')
def tests(data):
    led={r['site']:r for r in data['sites']}
    pp={r['id']:r for r in data['prospects']}
    other={r['site_id']:r for r in tab('facilities')}
    for sid,candidates in {7:['CS-1'],10:['CS-7'],6:['CS-5'],11:['NEU-229'],12:['NEU-132'],13:['NEU-131','NEU-173'],
            14:['NEU-172'],20:['W-1','W-227'],22:['W-228']}.items():
        r=led['KQS-'+str(sid)]
        for k in candidates:
            v=pp.get(k)or other[k]
            x,y=(v['lon'],v['lat'])if k in pp else (v['longitude'],v['latitude'])
            yield dict(site=r['site'],name=r['name'],candidate=k,label=v['name'],lat=y,lon=x,
                gap_m=round(distance(r['lon'],r['lat'],x,y)),decision='No coordinate transfer')
def facilities(data):
    book=defaultdict(list)
    for r in tab('Yearbook'):
        if r['code']=='KZ':book[r['facility']].append(r)
    extra={68:'W-226 W-230',72:'W-225 KQS-23',73:'W-1 W-227',83:'W-379',260:'W-379',287:'W-94 W-373 W-375',
        55:'KQS-5',64:'KQS-1',65:'KQS-1',66:'KQS-2',76:'KQS-4',161:'KQS-10',278:'CS-1 KQS-21',95:'CS-7',94:'CS-5'}
    flags={68:'The similarly named archive point is outside the boundary screen. The second name lacks the Vesenne qualifier.',
      161:'Manganese at Zhomart. Do not inherit the copper operation or its coordinates.',
      287:'Several Benkala variants, including two of different rank. Resolve the active license.',
      83:'Legacy occurrence only. Confirm working and host before linking both USGS IDs.',
      260:'A zinc listing cannot be placed on a similarly named copper occurrence alone.',
      76:'The coordinate is for a concentrator.'}
    for f,group in book.items():
        import turgai,veld,forge,baksan,kalba
        i=int(f[-3:]);site=PLACEMENTS.get(f,turgai.PLACEMENTS.get(f,veld.PLACEMENTS.get(f,forge.PLACEMENTS.get(f,baksan.PLACEMENTS.get(f,kalba.PLACEMENTS.get(f,''))))))
        def distinct(k):return ' | '.join(dict.fromkeys(v[k]for v in group if v[k]))
        note=flags.get(i,'Processing facilities excluded.'if i in (55,64,65,66)else'No reviewed placement in this release.')
        if site.startswith('GIO-'):note='See the Global Energy Monitor iron register for an operation-level position and accuracy flag.'
        elif site.startswith('NEU-'):note='USGS 2007 position shared with another named operation. Compare Kazzinc, area and different commodity lists in the Eurasia review.'
        elif site.startswith('KML-'):note='See the Kazakhstan mining license ledger for both languages and area checks.'
        elif site.startswith('KBA-'):note='See Kalba plans for area comparisons and location limits.'
        elif site.startswith('KTG-'):note='See Turgai register for scope, coordinate checks and limitations.'
        elif site:note=next(v['note']for v in data['sites']if v['site']==site)
        yield dict(facility=f,name=distinct('name'),place=distinct('place'),operator=distinct('operator'),entries=distinct('entry'),
            commodities=' | '.join(r['commodity']+' · '+r['status']for r in group),site=site,candidates=extra.get(i,''),
            note=note,url=group[0]['source'])


def growth():
    yield dict(id='JJ-4',scope='Western Tien Shan',subject='Earliest quartz core',relation='earlier than',
        target='Outer amethyst zone',note='Table 6, 7 and 11. Do not order the intervening samples by row number.',
        offset='',**ref('jj.pdf',168))
    glass='glasgow.pdf'
    for i,(n,scope,a,link,b,anchor,note)in enumerate([
        (20,'Turgai','Limestone or volcanic host','replaced by','Skarn and much of the magnetite','bulk of the magnetite','Major ore phase.'),
        (21,'Turgai','Calc-silicate minerals','intergrown with and cut by','Magnetite','thin veins','Multiple magnetite generations. See preceding page and Fig. 10b.'),
        (21,'Sarbai and Sokolov','Skarn containing epidote and pyroxene','enclosed as fragments by','Magnetite breccia matrix','clasts of skarnified','Clast before matrix.'),
        (21,'Kachar','Massive ore','cut by','Coarse veins','cross cut the massive','Authors infer repeated magnetite and pyroxene formation.'),
        (21,'Turgai','Skarn alteration','overprinted by','Sulphide-rich alteration','overprinted by a distinct','Sulphides also occur in calcite veins.'),
        (21,'Turgai','Magnetite','overgrown by','Pyrite','pyrite occurs overgrowing','Reflected light, Fig. 12a–b.'),
        (21,'Turgai','Magnetite','replaced by','Hematite','typically replacing magnetite','Separate from the sulphide assemblage, Fig. 12c–d.'),
        (22,'Turgai','Other sulphides','cut by','Galena veinlets','veinlets that cross','Also galena in late calcite, Fig. 11c.'),
        (23,'Turgai','Ore and earlier alteration','cut by','Coarse veins with variable calcite and feldspars','cross cut all other','Metal-poor post-ore phase. Do not date every calcite this way.'),
        (29,'Sarbai','Mineralization','cut by','Granite porphyry dyke','clearly cross-cuts','Zircon dates the dyke, not mineral growth.')
    ],1):
        s=page(glass,n)
        yield dict(id=f'TG-{i}',scope=scope,subject=a,relation=link,target=b,note=note,offset=s.index(anchor),**ref(glass,n))
    for i,(a,rel,b,scope,note)in enumerate([
       ('Early dark violet fluorite','early vs late','Late green fluorite','Aurakhmat','Analyses 28 and 30. No placement of violet 29 between them.'),
       ('Sphalerite','before','Galena','Amelia mine','Analyses 42–43. Order in the note for 43.'),
       ('Galena','before','Stage 3 calcite','Amelia mine','Analyses 43–44. Order in the note for 44.')
    ],1):
        yield dict(id=f'JJ-{i}',scope=scope,subject=a,relation=rel,target=b,note=note,offset='',**ref('jj.pdf',169))

def thermal():
    # Table 7, visual transcription with blanks retained. No substitution from prose.
    cells=[(16,'Calcite',-19,'',21.7,137),(16,'Calcite',-21,'',23,117),(16,'Calcite',-17,'',20.2,130),
        (16,'Calcite',-20,'',22.4,142),(16,'Calcite',-25,'',23.2,301),(68,'Calcite',-20,'',22.4,385),
        (27,'Pyroxene','',276,36.4,296),(9,'Pyroxene','',400,47.4,600),(9,'Pyroxene',-70,420,49.7,600),
        (9,'Pyroxene','','',50.6,600),(9,'Pyroxene','',415,49.1,598),(23,'Garnet','',240,34.1,280)]
    scope={9:('Kachar','Diopside','Fig. 18a–c','The caption and §6.6 switch b/c. Primary-looking groups and secondary trails in one sample.'),
        23:('Sokolov','Andradite','Fig. 18d–g','In growth zones. No row-to-crystal join.'),
        16:('Kachar','Calcite','Fig. 18h','The paper allows mixed trapping in calcite.'),
        27:('','','Table 6, PDF 70','Same number under Kachar for isotope analysis only. No direct locality in Table 7.'),
        68:('','','Fig. 16d–e','Sarbai titanite uses this number. The inclusion text names only Kachar and Sokolov. Locality open.')}
    a=page('glasgow.pdf',72)
    for i,(sample,host,ice,solid,salt,th) in enumerate(cells,1):
        loc,m,locator,note=scope[sample]
        if loc:assert 'sample '+str(sample)+', '+loc in page('glasgow.pdf',61)
        if th>=300 and host=='Calcite':note+=' Outside the narrow late group suggested by the narrative. Stage unresolved.'
        if ice==-70:note+=' Check ice identification and sign at −70°C.'
        if i==10:note+=' No solid homogenisation value printed.'
        assert ' '.join(str(v)for v in [ice,solid,salt,th]if v!='')in a
        yield dict(id='SKN.'+str(i),row=i,sample=sample,host=host,phase='Lw+V'if host=='Calcite'else'Lw+Sh+V',
            ice_C=ice,solid_C=solid,wt_pct_NaCl_eq=salt,Th_LV_C=th,deposit=loc,mineral=m,link=locator,note=note,**ref('glasgow.pdf',72))


# Roedder (1972), Table 6, complete mineral-deposit section. Text tokens reproduce
# distinctions even where the scanned OCR loses superscripts or column boundaries.
JJ="""Quartz|Pacific Far East, USSR · Hg–Sb · sample 1|1300 380 nd nd 660 nd - 1510 3850 -
Quartz|Pacific Far East, USSR · Hg–Sb · sample 2|140 40 nd nd 40 nd - 320 540 -
Quartz with cinnabar|Central Asia · Hg–Sb|1310-1320 90-120 - - 580-620 - - 1470-1510 3470-3540 -
Calcite|Gonchak · Iceland spar 1|8200 nd 42000 - 83600 - - 2100 135900 -
Calcite|Gonchak · Iceland spar 2|830 nd 70400 - 158800 - - nd 230000 -
Calcite|Nidym · Iceland spar 3|12500 - 13900 - 47700 - - nd 74000 -
Calcite|Iceland spar · locality omitted · 1–50|15427 6333 57209 nd 65890 15600 - 120290 290995 -
Fluorite|Aurakhmat · early dark violet|21000 23000 4000 - 53000 nd - - 106200 -
Fluorite|Aurakhmat · violet|25000 3000 3000 3000 49000 nd - 5100 89500 -
Fluorite|Aurakhmat · late green|7300 1400 7300 - 4000 nd - 32000 53900 -
Sphalerite|Tri-State · Oklahoma · ER61-1|57100 2700 18000 2400 124600 <3300 30 - 208130 +3.5
Sphalerite|Santander · USNM C-437|48000 2400 13000 <1300 91000 <19000 500 - 175000 +1.4
Sphalerite|Ani Ugo · USNM 18557|25000 4600 15000 2100 63600 <6400 100 - 116800 +0.5
Sphalerite|Rico · USNM R552a|7200 6500 10400 3600 17600 <18000 <360 - 63660 -4.6
Sphalerite|Cartagena · USNM 18309c–d|71600 3100 17000 2800 129600 <3000 <80 - 227000 +0.9
Quartz|Oatman · H-1|470 110 60 <100 630 630 - - 2000 -5.2
Calcite|Chihuahua · F-1|120 30 <1100 280 <140 670 <3 - 2300 -
Fluorite|Cave-in-Rock · yellow|45200 2400 6000 2100 84000 3400 - - 143100 +3.2
Fluorite|Cave-in-Rock · early purple|41000 3200 4400 6100 78000 5900 - - 138600 +2.3
Quartz|Cave-in-Rock|17300 4300 8400 2800 47000 12900 - - 92700 -0.2
Galena|Cave-in-Rock|55400 3100 20600 4000 115000 fn37 - - >198100 +1.8
Sphalerite|Amelia mine|53400 2500 20400 2200 120000 1000 40 - 199540 +4.0
Galena|Amelia mine · later than sphalerite|39000 3200 18500 3400 83000 nd 100 - +147200 +2.7
Calcite|Amelia mine · stage 3|16800 600 1600 1200 21400 3600 40 - 45200 -0.1
Barite|Kopet-Dag · Arpaklen · sample 3|17900 1000 6300 - 42900 4300 - 1900 83200 -
Barite and calcite|Upper Racha · Lesora section · Chorda · sample 22|2400 200 14600 - 18400 17200 - 24500 76300 -
Barite with galena|Upper Racha · upper Gvalvana section · Chorda · sample 25|6800 500 5700 - 13400 11000 - 4000 45900 -
Barite|Okureshi · vein 11 centre|9900 30 38200 - 88200 33600 - nd 173700 -
Barite polymetallic ore|Okureshi · vein 12 margin|8200 100 42500 - 88800 35800 - 29800 210200 -"""
SOURCES=[
  (22,'Maslova 1963','20–22','Reported cation excess. Row 21 averages repeated analyses.'),
  (23,'Fedorchuk 1963','23','Attributed to Maslova. Possible overlap with 21–22.'),
  (26,'Khitarov et al. 1958','24–28','Recalculated, corrected for dissolution during leach. Row 26 water estimated.'),
  (27,'Skropyshev 1957','29','No host dissolution correction, uncertain fluid volume.'),
  (30,'Grushkin and Prikhid’ko 1952 / Grushkin 1958','30–33','Calcium corrected. Concentrations recalculated with water determined separately.'),
  (37,'Roedder et al. 1963','','Upper limits retained. Check sample-specific methods in original work.'),
  (44,'Hall and Friedman 1963','34–37','D/H scaled from plots. Calcium correction noted. Sulfate in 41 undetermined.'),
  (49,'Uchameyshvili 1965','38','Secondary inclusions reported below 20%. Sr in footnote. Water is percent of sample released at 1200°C.')]
# Remaining sections of the same printed table. Preserve lettered analyses.
EARLY="""1|Quartz|Bächistock · Switzerland|20000 7000 3000 - 16000 5000 - - 71000 -
2|Quartz|Aarmassif|25000 15000 3000 - 15000 7000 - - 100000 -
3|Granite|Rönne · Bornholm, Denmark|44500 18800 tr - 30100 75600 - - 169000 -
4|Granite|Vang · Bornholm, Denmark|30900 42300 5900 - 110700 13800 - - 203600 -
5|Granite|St. Breward · Cornwall|26600 17900 3400 - 22800 55500 - - 126200 -
6|Granite|Princeton · Devon (spelling as printed)|21400 13800 2500 - 50700 11000 - - 99400 -
7|Quartz|Western Tien Shan · earliest core · sample 1|66300 tr 13700 - 101000 5300 nd 18900 199170 -
8|Quartz|Western Tien Shan · honeycomb · sample 2|56500 4350 10100 300 107000 17400 nd - 186900 -
9|Quartz|Western Tien Shan · honeycomb · sample 3|48800 1050 12640 tr 84000 1050 nd 24400 171070 -
10|Quartz|Western Tien Shan · smoky · sample 4|23900 180 19700 - 41300 280 nd 50000 127560 -
11|Quartz|Western Tien Shan · outer amethyst · sample 5|2750 tr 1850 30 2100 820 nd 3150 11390 -
12|Quartz|Volodar-Volynia · pegmatite|23300 1150 310 - 36140 - - 265 61200 -
12a|Quartz|Volynia · seven-ton crystal · sample III|92.8 - 81.0 2.7 17.7 75.0 - 244 513 -
13|Halite|Goderich · Salina beds, Ontario|69100 3300 13700 1660 110000 44800 - - 242600 -
14|Halite|Cleveland · Salina beds, Ohio|88200 4700 16400 2050 145000 38100 - - 294500 -
15|Gypsum|Cianciana · Girgenti, Sicily|11980 680 1140 920 18830 6680 - - 40230 -
15a|Halite|Donbass · recrystallized salt|60500 9700 1040 13000 142000 1100 36 1370 230000 -
16|Brine|Niland · southern California · 5232 ft|51000 25000 40000 730(?) 185000 56 520 - 309877 -
17|Basalt|Nagahama · Hamada, Japan|511 54.7 92.0 14.0 869 167 - - 1842 fn14
18|Basalt|Imari · Saga, Japan|30.2 29.0 126 .0 10.1 4.2 - - 280 -
19|Basalt|Imazu · Hukuoka, Japan|115 53.8 15.5 5.1 170 66 - - 433 -
20|Dacite|Tisen quarry · near Vinogradov · sample 2|3.00 - 32.00 8.51 5.31 13.16 nd 122.00 184 -"""
PRE=[
 (1,'Königsberger and Müller 1906a','1','Alpine vein. Free CO₂ excluded from the solute sum.'),
 (2,'Königsberger and Müller 1906b','2','Alpine vein. K includes Li. Free CO₂ excluded from the solute sum.'),
 (6,'Faber 1941','3','Granite leach. Water measured separately. Alkalis assigned by equivalence after suspected feldspar contamination.'),
 (11,'Polykovskii 1962a','4','Water estimated optically. Dashes may also mean undetected. Some inclusions contain salt crystals.'),
 (12,'Maslova 1961','5','Reported inclusion volume 100 mm³.'),
 (12.5,'Prikazchikov et al. 1964','6','Na represents Na + K. Compiled number assumes a misprint and pre-dilution denominator (8 mL to 40 mL).'),
 (14,'Kramer 1965','7–9','Unpublished. Blank-corrected. Na and Cl calculated assuming seawater composition. Row 13 averages four analyses.'),
 (15,'Sjögren 1893','10','One 3 cm³ inclusion in transparent gypsum. H₂S released, amount unknown. Near-neutral pH. Total is not NaCl equivalent.'),
 (15.5,'Petrichenko and Shaydetskaya 1968','11','Recalculated from g/L at density 1.231. Large inclusions. pH by three methods. Mn, Fe, Ti, La and Al semiquantitative.'),
 (16,'White 1965a,b','12','Comparison only. Deep well, 270–370°C. Evaporated salt total. Trace suite in note 12 excluded from this transcription.'),
 (17,'Sugawara et al. 1944','13–15','Residue on evaporation. Footnote gives analytical sum 1792 ppm and a relative isotope observation.'),
 (18,'Iwasaki et al. 1956','16–17','Residue on evaporation. Footnote gives analytical sum 202 ppm.'),
 (19,'Kokubu et al. 1957','18','Large vesicle water.'),
 (20,'Zolotukhin 1959','19','Intrusive dacite cavity. Sodium stands for Na + K.')]
def historical():
    from decimal import Decimal
    cells=[];analyses=[]
    for row in EARLY.splitlines()+[f'{n}|{v}' for n,v in enumerate(JJ.splitlines(),21)]:
        label,host,loc,ts=row.split('|')
        i=int(label.rstrip('a'))+(.5 if label.endswith('a')else 0)
        _,source,fn,note=next(q for q in PRE+SOURCES if i<=q[0])
        tokens=dict(zip('Na K Ca Mg Cl SO4 B HCO3 concentration D/H'.split(),ts.split(),strict=True))
        foot={}
        def add(n,**fields):
            for k,v in fields.items():
                assert k not in tokens
                tokens[k]=v;foot[k]='fn. '+str(n)
        if i==1:add(1,free_CO2='95000',CO3='18000',Li='2000')
        if i==2:add(2,free_CO2='50000',CO3='35000')
        if 7<=i<=11:
            add(4,Fe3=['-','-','-','-','tr'][i-7],F=['-','2900','-','5050','tr'][i-7],
                HSiO3=['12600','-','2630','8720','tr'][i-7],pH=['6.64','6.35','6.70','7.3','6.99'][i-7])
            th={8:'480-510',10:'330-460',11:'80-150'}
            if i in th:tokens['Th']=th[i]
        if i==12:add(5,volume='100')
        if i==12.5:add(6,SiO2='tr',pH='6.9',Sr='0.18',Ba='0.3',Li='0.5',Rb='0.01')
        if i in (13,14):add(i-5,F='58'if i==13 else'63')
        if i==15:add(10,volume='3')
        if i==15.5:add(11,Li='45',Rb='2',pH='4.95-6.2',Eh='-10 to -130',mean_Eh='-70',Mn='0.005',Fe='0.005',Ti='0.008',La='0.005',Al='0.01')
        if i==17:add(15,NO3='4.4',NO2='0.69',SiO3='24.6',NH3='0.13',Al='5.4',Fe='2.18',pH='8.1')
        if i==18:add(17,NO3='0.033',NO2='0.005',NH4='0.63',Fe='0.67',Al='<0.6',pH='7.0')
        if i==19:add(18,NO3='0.48',NO2='2.4',SiO3='1.4',P='0.01',F='0.8',NH4='0.1',Al='0.05',Fe='2.2',pH='5.8')
        if i==20:add(19,pH='7.0')
        if i in (21,22):add(20,pH='6-6.5')
        if i==22:add(22,volume='35')
        if i in (24,25):add(25,pH='5-5.5')
        if i in (24,25,26):add(i+2,volume=['89','63','7'][i-24])
        if i==27:add(29,SiO2='7346',Al='2900')
        if i in (28,29):add(i+4,F='4000'if i==28 else'1400')
        if i>=45:add(38,Sr=['8900','nd','4600','3800','5000'][i-45],water=['0.19','0.28','0.15','0.11','0.16'][i-45])
        units={'D/H':'as printed','water':'% sample','volume':'cm³'if i==15 else'mm³','pH':'pH','Th':'°C','Eh':'mV','mean_Eh':'mV'}
        total=Decimal(0)
        for field,tok in tokens.items():
            if tok=='nd':kind='N.d.'
            elif tok=='tr':kind='trace'
            elif tok=='-':kind='dash'
            elif tok.startswith('fn'):kind='footnote only'
            elif tok.endswith('(?)'):kind='questioned'
            elif tok.startswith('<'):kind='upper limit'
            elif tok.startswith('>'):kind='lower bound'
            elif tok.startswith('+')and field=='concentration':kind='printed plus'
            elif '-' in tok[1:]:kind='range'
            else:
                kind='numeric'
                if field not in units and field not in ('free_CO2','concentration'):total+=Decimal(tok)
            unit=units.get(field,'ppm of total inclusion fluid'if i!=16 else'ppm of brine')
            cells.append(dict(analysis=label,field=field,token=tok,state=kind,unit=unit,locator=foot.get(field,'Table 6')))
        conc=tokens['concentration']
        scope='Ore deposit' if i>=21 else 'Vesicle or cavity' if i>=17 else 'Well comparison' if i==16 else 'Salt and gypsum' if i>=13 else 'Granite leach' if 3<=i<=6 else 'Quartz'
        analyses.append(dict(analysis=label,scope=scope,host=host,locality=loc,citation=source,footnotes=fn,note=note,printed=conc,
            known_sum=total,difference=Decimal(conc)-total if conc.isdigit()and i!=23 else'',**ref('jj.pdf',168 if i<=18 else 169 if i<=44 else 170)))
    return dict(analyses=analyses,cells=cells)

BASE=['sites','boundaries']
NAMES=BASE+'layers prospects ore members pairs facilities pits dumps contacts comparisons growth thermal analyses cells sources'.split()
def strings(v):
    return [{k:''if x is None else str(x)for k,x in r.items()}for r in v]
def sources():
    for p in sorted(D.glob('*.url')):
        f=p.name[:-4]
        yield dict(file=f,bytes=(D/f).stat().st_size,sha256=fingerprint(f),retrieved_utc=read(f+'.time').decode().strip(),url=url(f))
def datasets(data,refresh=False):
    maps=cached(refresh)
    d={**data,**maps}
    pits,t=tips()
    extra=dict(**maps,members=manifest(),pairs=pairs(d['prospects']),facilities=facilities(d),pits=pits,dumps=t,
        contacts=features(d,{r['id']:sh.from_geojson(r['geometry'])for r in d['ore']}),comparisons=tests(d),
        growth=growth(),thermal=thermal(),**historical(),sources=sources())
    return {**data,**{k:strings(v)for k,v in extra.items()}}
def public(d):
    skip={'raw','sha256','text_sha256','member_sha256','input_crs','page_sha256'}
    return {k:[{f:v for f,v in r.items()if f not in skip}for r in rows]for k,rows in d.items()if k not in ('members','sources')}
def build(table):
    csv.field_size_limit(max(csv.field_size_limit(),16000000))
    data=datasets({k:tab('Sary-'+k)for k in BASE})
    for k in NAMES[2:]:table('Vugg-Sary-'+k+'.csv',data[k])
    return public(data)
