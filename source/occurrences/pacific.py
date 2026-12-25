"""Evidence from Pacific project reports. Draw conclusions at marker or register-row scale."""
import csv
import math
from pathlib import Path
from inventory_inputs import INPUTS

# pdftoppm -scale-to N -f PAGE -l PAGE -png -singlefile INPUT.pdf OUT
# Full-page pixel coordinates measured from top left. X east, Y down. End pixels
# read at centre of runway width. 1 km bars (1360..1680 and 1747..2117).
# NCRG east end obscured by text. No invented second ground control.
MAPS = {
    'CK': ('Cook Islands','Rarotonga','prif.pdf',39,'§3.1.2, pp. 24–25, Fig. 3',2700,235439,'NCRG',(861,393),None,320),
    'NU': ('Niue','Alofi airport area','prif.pdf',136,'§3.7.2, p. 122, Fig. 56',3210,237873,'NIUE',(699,1357),(1509,1652),370),
    'TO': ('Tonga','Tongatapu','pac-final.pdf',18,'Fig. 3 and sample descriptions, PDF 18–20',2900,239206,'NFTF',(667,1342),(1176,1690),None)
}
# (record, area, marker, x, y, radius in pixels). One report for both Q3 circles.
MARKS = [
    (1,'CK','Site 1',949,897,20), (2,'CK','Site 2',874,1008,20),
    (3,'NU','Tafalalo',517,1135,18), (4,'NU','Quarry',862,1319,18),
    (5,'TO','Q1',439,1910,50), (6,'TO','Q3 west',836,850,51), (6,'TO','Q3 east',939,804,51)
]

def key(i):
    return 'PAC-'+str(i)

def coordinates():
    from pyproj import Geod
    geod=Geod(ellps='WGS84')
    with open('pac-runways.csv',encoding='utf-8-sig',newline='') as fp:
        controls={int(r['id']):(line,r) for line,r in enumerate(csv.DictReader(fp),2) if int(r['id']) in {m[6] for m in MAPS.values()}}
    result=[]
    for i,iso,mark,x,y,radius in MARKS:
        country,_,file,page,loc,size,code,airport,a,b,bar=MAPS[iso]
        line,r=controls[code]
        assert r['airport_ident']==airport and r['closed']=='0'
        west,east=[tuple(float(r[side+'_'+axis+'itude_deg']) for axis in ('long','lat')) for side in ('le','he')]
        az,_,span=geod.inv(*west,*east)
        length=int(r['length_ft'])*.3048
        angle=math.radians(az)
        unit=complex(math.sin(angle),math.cos(angle))
        pixel=lambda p: complex(p[0],-p[1])
        # Local east + i*north in metres relative to le. Direction is true north.
        offset=pixel((x,y))-pixel(a)
        rate=unit*span/(pixel(b)-pixel(a)) if b else 1000/bar
        pos=rate*offset
        lon,lat,_=geod.fwd(*west,math.degrees(math.atan2(pos.real,pos.imag)),abs(pos))
        # Change calibration, never choose whichever variant looks closest to a mine.
        if b:
            alt=offset*(1000/bar if bar else length/abs(pixel(b)-pixel(a)))
        else:
            alt=offset*1000/bar+unit*(span-length)
        result.append(dict(site=key(i),country=country,marker=mark,source=file,pdf_page=page,locator=loc,
            render_long_px=size,x=x,y=y,radius_px=radius,airport=airport,runway_id=code,csv_line=line,
            west_px=str(a),east_px=str(b or ''),km_bar_px=bar or '',west_lon=west[0],west_lat=west[1],
            east_lon=east[0],east_lat=east[1],listed_m=round(length,1),endpoints_m=round(span,1),
            method='W endpoint + north + scale bar' if not b else 'two endpoints, similarity',
            m_per_px=round(abs(rate),5),rotation_deg=round(math.degrees(math.atan2(rate.imag,rate.real)),3),
            alternate_shift_m=round(abs(alt-pos)),symbol_radius_m=round(radius*abs(rate)),
            lon=round(lon,3),lat=round(lat,3)))
    return result

# Independent site observations, including unplaced records and later accounts.
# No spatial joins from names or village centroids.
def at(file,page):
    return INPUTS[file]+'#page='+str(page)

def journal():
    out=[]
    def add(code,name,label,source,page,where,note,site='',review=''):
        out.append(dict(ref='P%02d'%(len(out)+1),code=code,name=name,edition=label,
            locator=where,observation=note,decision=review,site=site,file=source,
            pdf_page=page,url=at(source,page)))
    def regional(code,name,page,where,note,site='',review=''):
        add(code,name,'Rogers et al. 2024 · issued Feb 2025','prif.pdf',page,where,note,site,review)
    for n in (1,2):
        regional('CK','Rarotonga · Quarry site '+str(n),39,'pp. 24–25, Fig. 3',
            'Hard rock. The two sites may share a permit. Neither basalt nor scoria is confirmed here.',
            key(n),'Compare LINZ 52260 with permit outlines. Exclude the separate waste facility.')
    regional('CK','Vaitiare · Aitutaki',38,'p. 24, §3.1.2',
        'Small basalt quarry. The neighbouring resource, crusher and Table 3 Site 2 need independent identification.',
        review='Recover Tawake & Maoate (2009) survey positions.')
    for n,name in [(3,'Tafalalo Quarry'),(4,'Airport quarry · unnamed marker')]:
        regional('NU',name,136,'p. 122, Fig. 56',
            'The text groups two limestone sites. Only the western marker carries the Tafalalo name.',
            key(n),'Check LINZ 52186 and operating boundaries. Roadside borrow pits excluded.')
    for i,name,note,action in [
        (5,'Ahononou · Q1','Abandoned at inspection. Limestone from here supplied runway works. The face is described as about 30 m inland.','Quarry circle only. Separate processing site excluded.'),
        (0,'Malapo · Q2','Active commercial quarry. Samples include processed and raw materials.','The outline identifies processing. Keep it off the map until the extraction boundary is known.'),
        (6,'Malapo · Q3','Disused limestone workings, reportedly used for runway works. Two circles share one sample-site code.','Keep both positions on one record. No separate owners inferred.')]:
        add('TO',name,'AECOM · 3 Dec 2015','pac-final.pdf',18,'Fig. 3, photos and text PDF 18–20',note,key(i) if i else '',action)
    for i,name,note in [
        (1,'Ahononou · Fua’amotu','300 m³/day'),
        (2,'Royco Amalgamated · Tokomololo','50 m³/day'),
        (3,'Nishi · Pili and ‘Utulau','150 m³/day for the operator row. Two places.'),
        (4,'Lida · Pelehake','capacity unknown'),
        (5,'Ca’Bella Pacific · Tongatapu','capacity unknown'),
        (7,'Cabella · Tokomololo','capacity unknown'),
        (8,'Kelesi · Pelehake','capacity unknown'),
        (9,'Malapo · Pelehake','100 m³/day'),
        (10,'First Choice · Pelehake','capacity unknown')]:
        add('TO',name,'ADB · May 2020','pac-adb.pdf',35,'§5.2.1.3, Table 7',
            'Domestic supplier · '+note+' · capacity is not output.',
            key(5) if i==1 else '', 'Same quarry name, airport and location description as Q1.' if i==1 else
            'Compare PRIF Table 36, limestone row '+str(i)+(' and row 6. Do not double the capacity.' if i==3 else '. Check permit and pit identity.'))
    for letter,name,note in [
        ('A','Runway quarry near Holonga','Old runway source. Abandoned limestone pits, revegetated.'),
        ('B','Neiafu town pit','Abandoned. No sample collected here.'),
        ('C','Southeast of Neiafu','Active. Crusher and diggers observed.'),
        ('D','Utulei–Pangai','Active. Otumohemohe Enterprises. Processing in Neiafu.')]:
        add('TO',name,'AECOM · 22 Nov 2013','pac-vav.pdf',15,'Vava’u, Fig. 2 site '+letter+', PDF 15–17',note,
            review='Relative map only. Compare 2021 photographs before assigning an operator across editions.')
    for i,name,locality in [
        (1,'‘Ahononou','Fua’amotu, Tongatapu'),(2,'Royco','Tokomololo, Tongatapu'),(3,'Pili / Nishi','Pili, Tongatapu'),
        (4,'Lida','Pelehake, Tongatapu'),(5,'Ca’Bella Pacific','Tongatapu'),(6,'Nishi','‘Utulau, Tongatapu'),
        (7,'Cabella','Tokomololo, Tongatapu'),(8,'Kelesi','Pelehake, Tongatapu'),(9,'Malopo','Pelehake, Tongatapu'),
        (10,'First Choice','Pelehake, Tongatapu'),(11,'Petani','‘Eua'),(12,'Holonga','Vava’u'),
        (13,'Neiafu','Vava’u'),(14,'Neiafu outskirts','Vava’u'),(15,'Otumohemohe Enterprises','Vava’u')]:
        status='active' if i<=11 else 'unknown' if i==12 else 'inactive' if i==13 else 'active as of 2013'
        regional('TO',name+' · '+locality,190,'p. 176, Table 36, limestone row '+str(i),
            'Limestone · listed '+status+'.',key(5) if i==1 else '',
            {1:'Later supplier account. No reopening date established.',3:'Compare ADB Table 7 with row 6.',
             6:'Compare ADB Table 7 with row 3.',9:'ADB has Malapo. Check spelling and permit.',
             5:'Keep separate from Cabella.',7:'Keep separate from Ca’Bella Pacific.'}.get(i,
             'Verify pit boundaries and licence identifiers.'))
    for name,page,note in [('‘Ahononou',20,'Permits reported and material favoured for chip sealing.'),
            ('Petani · ‘Eua',20,'Chip seal source. Quarry west of airport described under ‘Eua.'),
            ('MOI · Vava’u',21,'Near Neiafu.'),('Guttenbeil · Vava’u',21,'Vaihoi.'),('Veisiale · Vava’u',21,'Kameli.'),
            ('MOI · Ha’apai',21,'Foa.')]:
        add('TO',name,'Tonga roads · July 2021 draft','pac-tong.pdf',page,'§3.4, PDF 20–21',note,
            key(5) if name=='‘Ahononou' else '', 'Name and runway history match Q1.' if name=='‘Ahononou' else 'Verify against cadastral survey.')
    for name,note in [('Saleimoa','Apia Concrete Products quarry. Basalt extraction and on-site crushing.'),
                      ('Alafua','Reported operating in 2015 and listed as closed in Table 1.')]:
        add('WS',name,'Samoa aviation · April 2017','pac-apw.pdf',29,'Fig. 7 and Table 1, PDF 29–30',note,
            review='Island-scale schematic. No reliable pit position.')
    for name,note in [('Saleimoa','Two licensees listed, Ott and ACP.'),('Faleolo','Downer listed near Mulifauna Wharf.'),
                      ('Lauli’i','CHEC reported. The place name alone does not distinguish sites.')]:
        regional('WS',name,165,'§3.10.2, pp. 150–151',note,review='Recover PUMA consent and parcel.')
    add('WS','Lauli’i · proposed site','Samoa Ports · Aug 2022','pac-sam.pdf',21,'Figs. 3.2–3.3 and Table 4.2',
        'Proposed development and lease evidence. No extraction inferred from the lease.',review='Compare final boundary with later works.')
    for name,page,note in [('Lauli’i Mountain',27,'No extraction reported in 2024. Crushing and storage continued.'),
                           ('Lauli’i Primary School',27,'Extraction reported during the period. Separate from Mountain.'),
                           ('Olo',15,'Development consent referenced. No production quantity.')]:
        add('WS',name,'Samoa Ports · March 2025','pac-port.pdf',page,'Monitoring report, PDF '+str(page),note,
            review='Seek quarry boundaries. No village, school or crusher location substituted.')
    import upolu
    upolu.review(add,out)
    return out

def stages():
    rows=[
        ('1','Late magmatic','Apatite','Vein and wall-rock assemblage. The authors associate apatite with magmatism.'),
        ('2','Potassic','Orthoclase','Coarse orthoclase-bearing assemblage commonly replaces early stage 1 alteration.'),
        ('3','Propylitic','Quartz','Locally overprints stage 2 or lies outside it. Quartz can contain either fluid assemblage.'),
        ('4','Phyllic','Sphalerite, adularia, calcite','Overprints stages 1–3. Main gold event. Authors place gold-rich tellurides before silver-rich ones.'),
        ('5','Supergene or post-mineralization','','Late event in the authors’ scheme. No Table 5 population assigned.'),
        ('?','Unassigned','Fluorite','No established paragenetic position. This group is outside the sequence.')]
    return [dict(site='PAC-7',stage=s,event=title,table_hosts=hosts,interpretation=obs,
                 locator='pp. 135, 145–147 (Figs. 11–12), 149, 151 (Table 5)',file='pac-tu.pdf',
                 url=at('pac-tu.pdf',15 if s=='?' else 11)) for s,title,hosts,obs in rows]

def inclusions():
    import hashlib,subprocess,re
    raw=subprocess.check_output(['pdftotext','-layout','-enc','UTF-8','-f','17','-l','17','pac-tu.pdf','-']).decode('utf8')
    rows=[]
    # Fixed columns, visually checked against the rendered page. Blank group
    # headings inherit only sample, mineral, vein and stage. Never fill a data cell.
    bounds=[0,17,36,52,61,75,95,117,137,200]
    for line in raw.splitlines():
        if 'Notes:' in line:break
        if not rows and not line.startswith('99TV-Ap-a '):continue
        if not line.strip():continue
        sample,host,vein,stage,kind,te,tm,salt,th=[line[a:b].strip() for a,b in zip(bounds,bounds[1:])]
        n=len(rows)+1
        if sample:
            assert re.fullmatch(r'(99|00)TV-\S+',sample) and host and vein and stage in ('1','2','3','4','?')
            group=(sample,host,vein,stage,n)
        else:
            assert not (host or vein or stage)
        sample,host,vein,stage,start=group
        notes=[]
        if not kind:
            assert n==27 and th=='361–382 (3)'
            notes.append('Type and origin omitted. Keep this temperature separate.')
        if kind.endswith('5'):notes.append('Note 5 · hematite or possible chalcopyrite.')
        if kind.endswith('6'):notes.append('Note 6 · reported liquid hydrocarbon.')
        if kind.endswith('?'):notes.append('Secondary origin uncertain.')
        if th=='498>499 (3)':notes.append('Ambiguous printed inequality. No numeric interval assigned.')
        if sample=='00TV-12F':notes.append('Fig. 14B names the Tuvatu lode for 00TV12F. Table 5 assigns H-lode. Check sample identity.')
        if sample=='99TV-Ap-a':notes.append('Fig. 14A shows type 3 in 99TVAp-a. Table 5 lists type 3 under Ap-b. Do not transfer values.')
        if stage=='?':notes.append('Fluorite stage unknown.')
        rows.append(dict(site='PAC-7',row=n,group_row=start,sample=sample,host=host,vein=vein,stage=stage,
            type_origin=kind,Te_C=te,Tm_C=tm,salinity_wt_pct_NaCl_equiv=salt,Th_C=th,
            flags=' '.join(notes),method='USGS gas-flow stage · microthermometry',
            locator='p. 151, Table 5, data line '+str(n),file='pac-tu.pdf',url=at('pac-tu.pdf',17),
            line_sha256=hashlib.sha256(line.rstrip().encode()).hexdigest()))
    assert len(rows)==62
    return rows

def register(put,table):
    from pyproj import Transformer
    points,books,timeline,fluids=coordinates(),journal(),stages(),inclusions()
    for number,(name,rock,status) in enumerate([
            ('Rarotonga · Quarry site 1','Hard rock','Reported quarry'),
            ('Rarotonga · Quarry site 2','Hard rock','Reported quarry'),
            ('Tafalalo Quarry','Limestone','Reported quarry'),
            ('Niue airport · unnamed quarry','Limestone','Reported quarry'),
            ('Ahononou Quarry · Q1','Limestone','Abandoned in 2015 report · listed active later'),
            ('Malapo · old quarries Q3','Limestone','Disused in 2015 report')],1):
        site=key(number)
        ms=[p for p in points if p['site']==site]
        p=ms[0]
        iso=next(code for n,code,*_ in MARKS if n==number)
        country,region,file,page,loc,*_=MAPS[iso]
        position={'CK':'One runway end and a 1 km bar. The far end is obscured.',
                  'NU':'Two runway ends checked against the 1 km bar.',
                  'TO':'Runway fit to broad circles. Several hundred metres of uncertainty possible.'}[iso]
        put(site,'PAC',p['lon'],p['lat'],country,region,name,status,rock,'','Quarry',at(file,page),rock,
            locator=loc,file=file,position='Approximate figure marker · '+position+' No surveyed boundary.',
            pac=ms)
    # Property reference only. The report also gives the centre rounded to 0.01°.
    lon,lat=Transformer.from_crs(32760,4326,always_xy=True).transform(561599,8041671)
    assert (round(lon,2),round(lat,2))==(177.58,-17.71)
    put('PAC-7','PAC',round(lon,6),round(lat,6),'Fiji','Viti Levu','Tuvatu gold mine',
        'Production from June 2023 per 2024 report','Gold','Silver','Underground',at('pac-f24.pdf',18),'Gold, Silver',
        locator='Holden, Mosher & Witte (2024), §4.1 p. 10 · production PDF 15 · USGS FJI0004',
        file='pac-f24.pdf',position='Property centre · WGS 84 zone 60K, 561599 E, 8041671 N (southern hemisphere). No portal or sample location implied.',
        fj=dict(facility='FJI0004',timeline=timeline,fluids=fluids,production=at('pac-f24.pdf',15)))
    table('Vugg-Pacific-locations.csv',points)
    table('Vugg-Pacific-register.csv',books)
    table('Vugg-Tuvatu-inclusions.csv',fluids)
    table('Vugg-Tuvatu-stages.csv',timeline)
    # Require a unique map-unit match for every reference, including Q3 east.
    import yearbook
    targets=[dict(code=k,source_label=v[0]) for k,v in MAPS.items()]+[dict(code='FJ',source_label='Fiji')]
    check=[[p['lon'],p['lat'],p['marker'],p['country'],'','','',p['site']] for p in points]
    check.append([round(lon,6),round(lat,6),'Tuvatu','Fiji','','','','PAC-7'])
    hits,changed,_=yearbook.spatial(check,targets)
    assert not changed and hits=={'CK':2,'NU':2,'TO':3,'FJ':1}
    import upolu
    upolu.register(put,table)
    return books
