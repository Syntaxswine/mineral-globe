"""Gulf of Guinea. Place evidence, candidate names and laboratory populations
are separate. Rebuild from the pinned PDF bytes and GeoNames text, offline.
"""
import csv
from functools import lru_cache
import hashlib
import json
from pathlib import Path
import re
import subprocess
import zipfile

import numpy as np
from pyproj import Geod, Transformer
from inventory_inputs import INPUTS

OUT=Path('../..')
MAP='st22.pdf'
GN='st-gn.zip'
BK='gq19.pdf'
BN='gqb.pdf'
CM='cmnyos.pdf'
HE='stgas.pdf'
PIN={MAP:'3c4e6927bb19abf9',GN:'f59c10b6ae42cf7a',BK:'2872ed5e4b36bb4f',
     BN:'b0eafdd7ea0dfd6f','st25.pdf':'98647af62b221b94','stwb.pdf':'ff7374e968820b7f',
     'gqg.pdf':'98de3e7e52858cf3',HE:'cbb74bcd34ca93e4',CM:'bf4ca8fa76e63efd'}
sha=lambda b:hashlib.sha256(b).hexdigest()
clean=lambda s:' '.join(s.split())
geo=Geod(ellps='WGS84')
def distance(p,q):
    return geo.inv(*p,*q)[2]

@lru_cache(None)
def read(f):
    digest=sha(Path(f).read_bytes())
    assert digest.startswith(PIN[f]),f
    if f==GN:
        with zipfile.ZipFile(f) as z:
            return digest,{int(s.split('\t')[0]):s for s in z.read('ST.txt').decode().splitlines()}
    t=subprocess.check_output(['pdftotext','-layout','-enc','UTF-8',f,'-'],stderr=subprocess.DEVNULL)
    return digest,dict(enumerate(t.decode().split('\f')[:-1],1))

def src(f,n,*anchors):
    digest,pages=read(f)
    p=clean(pages[n])
    for a in anchors:assert a in p,(f,n,a)
    return dict(file=f,page=n if f!=GN else '',file_sha256=digest,text_sha256=sha(p.encode()),
                url=INPUTS[f]+('#page='+str(n) if f!=GN else ''))

# Figure 51. pdftoppm -f 128 -l 128 -scale-to 2539 -x 301 -y 313 -W 1220 -H 1590
# Pixel picks in the crop, from top left. Include rejected alternate toponyms.
PICKS=[
    (2411178,138,156),    (2410889,65,378),    (2411142,554,152),    (2410983,290,216),
    (11204288,679,180),    (13151777,715,233),    (13151860,715,233),    (2411212,411,290),
    (13151927,411,290),    (2410853,323,458),    (2410809,676,485),    (13151839,790,504),
    (2411263,685,526),    (12718724,536,550),    (2411250,476,583),    (2411221,211,627),
    (13151910,62,692),    (2410823,438,805),    (2411241,985,914),    (2410998,283,997),
    (13456958,70,1091),    (2410757,262,1094),    (2410912,907,1105),    (2410824,395,1198),
    (2411245,229,1434),    (13138586,604,1464),    (2411257,504,1523),    (2411313,685,1529),
]
def georeference():
    names=read(GN)[1]
    x=np.array([[u,v,1] for _,u,v in PICKS])
    y=np.array([[float(names[k].split('\t')[j]) for j in (5,4)] for k,u,v in PICKS])
    fit=lambda a:np.linalg.lstsq(x[a],y[a],rcond=None)[0]
    a=np.arange(len(x))
    for threshold in (2000,900,500,300,220):
        pred=x@fit(a)
        a=np.array([i for i in range(len(x)) if distance(pred[i],y[i])<threshold])
    assert {k for i,(k,u,v) in enumerate(PICKS) if i not in a}=={13151860,13151927,2410824,2410983}
    m=fit(a)
    controls=[]
    for i,(k,u,v) in enumerate(PICKS):
        residual=round(distance(x[i]@m,y[i]))
        loo=round(distance(x[i]@fit(a[a!=i]),y[i])) if i in a else ''
        controls.append(dict(geonameid=k,name=names[k].split('\t')[1],x=u,y=v,
            lon=y[i,0].item(),lat=y[i,1].item(),residual_m=residual,refit_m=loo,
            choice='fit' if i in a else 'large residual' if k==2410983 else 'alternative name match',
            reference='https://www.geonames.org/'+str(k)+'/',credit='GeoNames CC BY 4.0',
            map='st22.pdf p.128 Fig.51',**src(GN,k)))
    return controls,m

def stations():
    # Table 2 (2012 field references) and the Baney sectors, in publication order.
    samples=[
        ('Arcilla-1','Río San Nicolás','Sepiolitic clay','45 07.66 47 18.97'),
        ('Arcilla-2','Río San Nicolás','Sepiolitic clay','45 22.31 47 23.38'),
        ('Arcilla-3','Río San Nicolás','Sepiolitic clay','45 14.99 47 15.68'),
        ('Cacahual-2','El Cacahual','Silica sand','45 31.6 41 27.3'),
        ('Cacahual-3','El Cacahual','Silica sand','45 32.1 41 28.9'),
        ('Cacahual-4','El Cacahual','Silica sand','45 31.2 41 27.2'),
        ('Moka-1','Moka','Volcanic rock','23 32.7 39 33.6'),
        ('Moka-1a','Luba','Volcanic rock','23 35.9 39 31.9'),
        ('Aleña-1','Aleña','Saponitic clay','23 17.3 35 7.9'),
        ('Riaba','Riaba','Volcanic scoria','23 35.88 45 12.19')]
    out=[]
    for j,(label,loc,rock,dms) in enumerate(samples+[
            ('Sector '+str(i),'Baney','Basalt',v) for i,v in enumerate(
            ['41 09 54 09','41 04 54 20','41 08 54 21'],1)]):
        m,s,n,t=dms.split()
        source=src(BK,24,label,s,t) if j<10 else src(BN,7,'41′ '+s,'54′ '+t)
        out.append(dict(station=label,locality=loc,material=rock,
            north=f'3° {m}′ {s}″',east=f'8° {n}′ {t}″',
            lon=round(8+float(n)/60+float(t)/3600,7),lat=round(3+float(m)/60+float(s)/3600,7),
            locator='Table 2 · p. 47' if j<10 else 'p. 272 · sector order',
            use={3:'BKO-1',10:'BKO-2'}.get(j,'station only'),**source))
    return out

def markers(m,points):
    # Nearest eligible community label only AFTER fitting. No geometries or
    # attributes used as ground control or evidence of ownership.
    held={r['id'] for r in csv.DictReader((OUT/'Vugg-OSM-review.csv').open(encoding='utf-8-sig'))}
    objects=[t['properties'] for t in json.loads((OUT/'Vugg-OSM-quarries.geojson').read_bytes())['features']
             if t['properties']['extract'] in ('ST','GQ') and t['properties']['id'] not in held]
    out=[]
    def add(code,name,x,y,material,locator,scope,source,station=None):
        if station:lon,lat=station['lon'],station['lat']
        else:lon,lat=[round(float(v),5) for v in [x,y,1]@m]
        region='ST' if code.startswith('INEA') else 'GQ'
        d,k=min((distance((lon,lat),(p['lon'],p['lat'])),p['id']) for p in objects if p['extract']==region)
        out.append(dict(site=code,name=name,x=x,y=y,lon=lon,lat=lat,material=material,
            locator=locator,scope=scope,nearest_osm=k if d<750 else '',offset_m=round(d) if d<750 else '',**source))
    for i,name,x,y,role,scope in [
        (1,'Pedreira CHINESES',75,166,'NW','Original map label only. Operator and material unassigned.'),
        (2,'JAA Construções',820,661,'west','Two symbols under one label. The unnamed P-1 may be different.'),
        (2,'JAA Construções',853,675,'east','Second symbol retained. The number of distinct excavations is unknown.'),
        (3,'SOCOBRISE',1114,1040,'P-2','Existing quarry. Adjacent proposal excluded.'),
        (4,'CONSTEP',1060,1114,'P-3','Basalt for concrete and agglomerates.'),
        (5,'SERVIRUMA',1012,1503,'P-4','Basalt for washed sand, gravel and concrete.'),
        (6,'CONSTROMÉ',854,1118,'P-5','CONSTROME in prose, CONSTROMÉ in Table 26.')]:
        add('INEA-'+str(i),name,x,y,'Basalt' if i>2 else '','INEA Fig. 51 · '+role,scope,src(MAP,128,'Figure 51'))
    add('BKO-1','El Cacahual','','','Silica sand','Table 2 · Cacahual-2',
        'First listed sample in the old quarry area. See Figs. 26, 29–30 and 37.',src(BK,24,'Cacahual-2'),points[3])
    add('BKO-2','Baney','','','Basalt','p. 272 · first listed sector',
        'Three sectors reported. No operator or concession number assigned.',src(BN,7,'79 hectáreas'),points[10])
    return out

def concessions():
    names=['PATIO PÉREZ','BANEY DIA|BANEY NOCHE','SIPOPO I','SIPOPO II DÍA|SIPOPO II NOCHE',
           'FINCA CARLOTA','SAMPAKA','KM. 34','KM. 34','BANEY','SIPOPO','PUERTO K5','PATIO PEREZ',
           'BANEY','PATIO P. I','PATIO P. II','LUBA','SIPOPO','MOKA','REBOLA KM. 13','FINCA ALEGRE',
           'RIABA INASA','RIABA VIKATANA','TIMBABE','KM. 34']
    owners={1:'ALBARAKA S.',2:'ARAB CONTRACTORS',5:'BOUYGUESBATIMENT',8:'CAMIGESA',
            9:'CMEC',10:'HORIZON',11:'K5',12:'RAZEL',13:'SEGUIBAT',23:'SOMAGEC'}
    out=[]
    for i,group in enumerate(names,1):
        if i in owners:owner=owners[i]
        for name in group.split('|'):
            out.append(dict(number=i,operator=owner,label=name,locator='MMIE 2010 via Table 1 p. 18',
                scope='Concession only. No location or production inferred.',**src(BK,10,owner,name,'2010')))
    return out

def evidence(points):
    out=[]
    def add(area,locator,claim,caution,f,n,*anchors):
        out.append(dict(area=area,locator=locator,claim=claim,caution=caution,**src(f,n,*anchors)))
    def st(*args):add('São Tomé',*args)
    st('P-1','Unnamed basalt quarry, 5 km from alignment. Reported maximum 500–1,000 m³/month.',
       'Table 26 names JAA at 1 km. No material or capacity transfer to JAA.',MAP,128,'5 km','500-1000')
    st('Table 26','JAA at 1 km. All six entries show industrial permits at assessment.',
       'One JAA row, two symbols. No current permit inference.',MAP,129,'Table 26','JAA No Yes No 1 km')
    for i,name,d,q in [(2,'SOCOBRISE',6,'100'),(3,'CONSTEP',8,'180'),(4,'SERVIRUMA',15,'200'),
                       (5,'CONSTROME',10,'100-150'),(6,'SAMULIN',17,'8000')]:
        st(f'P-{i} · {name}',f'Basalt. {d} km from alignment. Reported maximum {q} m³/month.',
           'No measured output.'+(' No authenticated map symbol.' if i==6 else ''),
           MAP,129,f'P-{i} ({name})',q+' m3/month','Basaltic rock')
    st('Obô · P-6','SAMULIN in the park. A new area next to SOCOBRISE is discussed.',
       'No coordinates. Neither place assigned to the CHINESES symbol.',MAP,130,'Obô','next to the SOCOBRISE')
    st('Boa Entrada','STP Urbanos Construções project in Lobata.','Opening date unknown. No pin.',
       MAP,130,'Boa Entrada','no forecast')
    st('Tribunal de Contas · §§6–8','Samulin Xpress transfer from Mutamba, Lembá to Almas–Pinheira. Contract of 13 May 2025 lists 80,350 m² at Camavo–Pinheira.',
       'Seek the location sketch listed in §7(c) and geological report in §7(d).','st25.pdf',3,'Mutamba','Croqui','80 350','Camavo')
    st('Decision · IV','Court refused the requested visa on 4 September 2025.',
       'Decision on this instrument only. Operating status unresolved.','st25.pdf',6,'recusar o visto','4 de setembro')
    st('World Bank · §3.3.2','Five visits across two islands. Sands D, C and F from São Tomé, B from Príncipe.',
       'No operator key for those samples here. Príncipe still lacks a named location in this series.',
       'stwb.pdf',18,'cinco pedreiras','areia D','areia B')
    def bk(*args):add('Bioko',*args)
    bk('El Cacahual · Figs. 25–26','Silica sand pit and wall.','First printed sample is an area reference.',BK,16,'FIGURA 26','El Cacahual')
    bk('El Cacahual · pp. 36–37','Old single vertical face up to 3.5 m high.','Historical description only.',BK,19,'3,5 metros')
    bk('El Cacahual · Fig. 37','Sampling an abandoned face.','No closure date for the entire site.',BK,24,'abandonado')
    bk('Biaó–Belebú · Fig. 27','Aggregate quarry near Moka in the pass.','No tie to SEGUIBAT number 18.',BK,16,'FIGURA 27','áridos')
    bk('Luba–Moka · Fig. 32','Nine stations at nine outcrops.','Moka-1 and Moka-1a may be road exposures. Quarry pin withheld.',BK,21,'9 estaciones')
    bk('Riaba · Fig. 35','Volcanic sequence in a road cut.','Neither Riaba concession assigned.',BK,22,'FIGURA 35','carretera')
    ha=abs(geo.polygon_area_perimeter([r['lon'] for r in points[-3:]],[r['lat'] for r in points[-3:]])[0])/10000
    bk('Baney · p. 272',f'Three mapped sectors. A triangle through the points spans {ha:.2f} ha versus 79 ha stated.',
       'Sector points cannot reproduce a concession polygon. No licence link.',BN,7,'79 hectáreas')
    x,y=Transformer.from_crs(32632,4326,always_xy=True).transform(474971.638,408814.154)
    bk('Multiservicios Gabricar · Fig. 1',f'15.9 km from Malabo. X 474971.638, Y 408814.154, Z 239.000 m. Assuming WGS84 UTM 32N gives {y:.5f}° N, {x:.5f}° E.',
       'Datum and zone unconfirmed. Inset appears farther east by Baney. Candidate withheld. Seek surveyed plan.',
       'gqg.pdf',3,'474971.638','408814.154','239.000','15,9')
    def cm(*args):add('Cameroon',*args)
    cm('§II.2.3 · calibration','THMSGM 600 stage and synthetic standards.','See phase transitions separately.',CM,65,'THMSGM 600','-56.6')
    cm('§II.2.3 · methods','Density derived from Th. Method describes cooling to −120 °C and homogenization up to 31 °C.',
       'Compare −100 °C equipment limit on p. 80. Some Th values exceed 31 °C. Printed values retained.',CM,66,'-120','31°C','densités')
    cm('Raman · pp. 48–49','Typical acquisition 10 accumulations of 5 s. Argon and neon calibration.',
       'No per-panel acquisition settings inferred.',CM,67,'10 accumulations','5s')
    cm('Petrography · pl. 5F, 6B','Necked inclusions excluded from microthermometry.','Isolated negative crystals alone do not establish primary origin.',CM,96,'Necking down')
    cm('§III.2.3 · Raman','Five spectra reported from Barombi-Mbo and six from Nyos.',
       'Only four panels illustrated. No key to individual thermal rows.',CM,99,'cinq (5)','six (6)','NH2','nahcolite')
    cm('§III.2.4 · isochores','Pure CO₂ assumed for the equation of state.','Model assumption, no measured purity or salinity.',CM,103,'CO2 pur dans cette étude')
    st('Barfod et al. · methods','Mineral separates analysed at Woods Hole.','Gas released during crushing can include fluid and melt contributions.',HE,4,'samplesST72','melt inclu-')
    return out

def phases():
    out=[]
    def add(place,early,late,locator,relation,f,n,anchor):
        out.append(dict(place=place,early=early,late=late,locator=locator,relation=relation,**src(f,n,anchor)))
    for place,op,cp,sz,cs,plate in [('Nyos',70,70,'2–4','1–4','3'),('Barombi-Mbo',72,73,'5–9','2–4','4')]:
        add(place,'Orthopyroxene','Clinopyroxene','Pl. '+plate+('f' if op==70 else 'c'),
            f'Exsolution lamellae, {sz} µm. Host before lamellae.',CM,op,sz.replace('–','-')+' µm')
        add(place,'Clinopyroxene','Orthopyroxene + spinel','Pl. '+plate+('e' if op==70 else 'd, g'),
            f'Exsolution lamellae, {cs} µm. No relative order between the two products.',CM,cp,'spinelle')
    add('Aleña','Basaltic volcanic material','Bentonite','Fig. 39','Alteration with saponitic clay. Outcrop only.',BK,24,'bentonita')
    add('São Tomé · ST72','Olivine','Iddingsite','Appendix A2.4','Oxidation at grain margins. Helium separate is clinopyroxene.',HE,17,'oxidationto iddingsite')
    add('São Tomé · ST115','Olivine','Smectite','Appendix A2.6','Alteration on edges and cracks. Gas runs do not date this event.',HE,17,'alteredto smectite')
    return out

def helium():
    return [dict(sample=k,phase=h,run=r,mass_g=g,he4_cm3_STP_g=v,R_Ra=ratio,sigma1=s,
                 locator='Barfod et al. Table 1 · p. 29512 * M. Kurz, WHOI',scope='Mineral separate',**src(HE,5,k,v,ratio))
            for k,h,r,g,v,ratio,s in [
                ('ST72','cpx','','0.14','4.45E-09','5.88','0.17'),
                ('ST106','olv','','0.09','3.79E-09','7.14','0.28'),
                ('ST115','olv','A','0.15','1.34E-08','5.92','0.14'),
                ('ST115','olv','B','0.15','1.68E-08','5.91','0.09')]]

def raman():
    # The visual assignment of each label was checked against Fig. 33 and §III.2.3.
    return [dict(panel=k,place='Nyos' if k in 'AB' else 'Barombi-Mbo',host=h,
                 CO2_low_cm1=u,CO2_high_cm1=v,other_cm1=w,interpretation=note,locator='Fig. 33'+k+' · p. 81',
                 **src(CM,100,'Figure 33',u,v if k!='A' else '1388,3',*w.split()))
            for k,h,u,v,w,note in [
                ('A','Diopside','1265','1388.3','','CO₂. Peaks at 684 and 1012 labelled Cpx.'),
                ('B','Enstatite','1275','1387.5','3458.9','NH₂ ? on plot. Unknown carrier in text.'),
                ('C','Enstatite','1283.8','1386.9','675 1046','Nahcolite assigned by author. No dissolved Na concentration.'),
                ('D','Orthopyroxene','1286.0','1388.1','1201.9','1201.9 has no species label.')]]

# Slide, mineral, zone and number of rows in each printed block. Spaces in
# mineral names are significant. Do not infer size, density or phase blanks.
BLOCKS=[
    ('BR-I4','Opx 1','f',6),('BR-I4','Opx 2','a',4),
    ('BR-I7','Opx 3','g',4),('BR-I7','Opx 4','g',4),('BR-I7','Cpx 1','g',4),
    ('BR-I7','Opx 5','a',6),('BR-I7','Cpx 2','a',3),
    ('BR-I3','Opx 6','a',2),('BR-I3','Cpx 3','j',4),('BR-I3','Opx 7','n',5),
    ('BR-I3','Cpx 4','l',5),('BR-I3','Cpx 5','m',5),
    ('NY-I1','Opx','d',6),('NY-I1','Opx','b',3),('NY-I2','Opx','e',10),
    ('NY-I2','Opx','f',3),('NY-I5','Opx','a',5),('NY-I7','Opx','a',4),
    ('NY-I7','Opx','b',7),('NY-I8','Ol','b',4),('NY-I8','Ol','e',3)]

def thermal():
    dec=lambda v:v.replace(',','.')
    rows=[]
    for n in (101,102,103):
        for l in read(CM)[1][n].splitlines():
            if re.search(r' (?:Liquide|[Vv]apeur)\s*$',l):rows.append((n,clean(l)))
    out=[]
    for slide,host,zone,count in BLOCKS:
        for i in range(1,count+1):
            page,raw=rows[len(out)]
            uncertain=slide=='NY-I2' and zone=='f'
            prefix=[]
            if i==1:
                if not out or slide!=out[-1]['slide']:prefix.append(slide)
                if not uncertain:prefix.append(host)
                prefix.append(zone)
            start=' '.join(prefix+[str(i)])+' '
            assert raw.startswith(start),(start,raw)
            match=re.fullmatch(r'(?:(\d+[-₋] ?\d+) )?([A-Za-zéè]+(?: négatif)?) (-\d+(?:,\d+)?) (-?\d+(?:,\d+)?)(?: (-|\d+,\d+))?(?: (L|V|monophasée))? (Liquide|[Vv]apeur)',raw[len(start):])
            assert match,raw
            size,shape,tm,th,density,rich,mode=match.groups('')
            tab=12 if slide.startswith('BR') else 13
            out.append(dict(table=tab,slide=slide,host=host,zone=zone,number=i,
                host_basis='uncertain continuation' if uncertain else 'block header',
                size_cell_um=size,shape=shape,Tm_CO2_C=dec(tm),Th_CO2_C=dec(th),
                density_cell_g_cm3=dec(density),rich=rich,mode=mode,raw=raw,
                locator=f'Table {tab} · p. {page-19} · {slide} {host} {zone} #{i}',**src(CM,page,raw)))
    assert len(out)==len(rows)==97
    return out

def build():
    controls,m=georeference()
    samples=stations()
    return dict(markers=markers(m,samples),controls=controls,stations=samples,concessions=concessions(),
                evidence=evidence(samples),phases=phases(),helium=helium(),raman=raman(),thermal=thermal())

def register(put,table):
    d=build()
    for k,v in d.items():table('Vugg-Gulf-'+k+'.csv',v)
    for r in d['markers']:
        code=r['site']
        source=code.split('-')[0]
        pair={}
        if code=='INEA-2':
            if r['locator'].endswith('east'):continue
            pair['inea_pair']=[(q['lon'],q['lat']) for q in d['markers'] if q['site']==code]
        st=source=='INEA'
        status='Mapped quarry' if st else 'Old quarry face' if code=='BKO-1' else 'Field study'
        dated='INEA map in 2022 assessment' if st else '2012 field references' if code=='BKO-1' else '2022 study'
        position='Approximate · map symbols, allow hundreds of metres' if st else 'First listed field point · datum unstated'
        put(code,source,r['lon'],r['lat'],'Sao Tome and Principe' if st else 'Equatorial Guinea',
            'São Tomé' if st else 'Bioko',r['name'],status,r['material'],'','Quarry',r['url'],r['material'],
            locator=r['locator'],dated=dated,position=position,references=r['scope'],file=r['file'],gulf=code,**pair)
    return d
