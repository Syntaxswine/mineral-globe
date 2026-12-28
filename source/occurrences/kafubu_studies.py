"""Follow the USGS register across three vintages and distinguish host spectra from fluids."""
from collections import Counter,defaultdict
import math,hashlib,unicodedata,re,functools,xlrd,zipfile
from pathlib import Path
import facilities
from kafubu import D,BOOK,XML,DOI,fp,url,read,join,b,j,clean,PLACE,distance
NAMES='americas lines africa earlier links fluids growth archive populations sources'.split()
AFRICAN=facilities.african
EARLY='https://pubs.usgs.gov/of/2006/1135/'
CROSS={'Congo - Kinshasa':'Congo (Kinshasa)','Congo - Brazzaville':'Congo (Brazzaville)',
    'Equitorial Guinea':'Equatorial Guinea',"Cote D\'Ivoire":"Côte d'Ivoire"}

def norm(t):
    return re.sub('[^0-9a-z]','',unicodedata.normalize('NFKD',t).encode('ascii','ignore').decode().lower())
def key(t):
    return norm(re.sub(r'\b(the|at|mines?|open pit|pit|quarr(y|ies)|underground|operation|deposits?|complex)\b','',t,flags=re.I))
def number(v):
    try:return float(v)
    except (TypeError,ValueError):return None
def dms(t,axis):
    m=re.fullmatch(r"""(\d+)°\s*(\d+)'\s*(\d+)"\s*([NSEW])""",clean(t))
    if not m:return None
    d,h,s=map(int,m.groups()[:3]);side=m[4]
    if side not in axis or max(h,s)>=60:return None
    return (-1 if side in 'WS'else 1)*(d+h/60+s/3600)
def africa():
    file='Africa_GIS.gdb.zip'
    info={t['name']:t for t in j('af17')['files']}
    for name,p in [(file,Path(file)),('Africa_GIS_Metadata.xml',D/'afmeta.xml')]:
        assert hashlib.md5(p.read_bytes()).hexdigest()==info[name]['checksum']['value']
    groups=defaultdict(list)
    for fid,p,r in facilities.layer(file,'/Africa_GIS.gdb','AFR_Mineral_Facilities'):
        if r['FeatureTyp']=='Mines and Quarries':groups['AFR-'+r['FeatureUID']].append((fid,r))
    links={r['site_id']:r['map_status']for r in read('facilities')if r['site_id'].startswith('AFR-')}
    rows=[]
    for name,rr in groups.items():
        r=rr[0][1]
        if name not in links:
            assert all(q['LocOpStat']in ('Construction','Planned')for _,q in rr)
            continue
        assert all(q['Country']==r['Country']and q['LocConfid'] in ('A','E')for _,q in rr)
        def merge(k):return join(facilities.clean(q[k])for _,q in rr)
        rows.append(dict(ref=name,site=name if links[name]=='mapped'else '',country=r['Country'],name=merge('FeatureNam'),
            loc=merge('MemoLoc'),division=merge('ADM1'),company=merge('OperateNam'),status=merge('LocOpStat'),year=merge('DsgAttr06'),
            commodity=merge('DsgAttr02'),product=merge('DsgAttr03'),lon=float(r['Longitude']),lat=float(r['Latitude']),
            accuracy=join({'A':'Approximate','E':'Exact'}[t['LocConfid']]for _,t in rr),method=merge('LocSource1'),ids=join(str(i)for i,q in rr),
            map_status=links[name],source=AFRICAN))
    assert len(groups)==881 and len(rows)==880
    return rows

def earlier(rows):
    import yearbook
    byname=defaultdict(dict)
    for r in rows:
        for v in r['name'].split(' | '):
            byname[r['country'],key(v)][r['ref']]=r
    assert b('af06.xls')==Path('af06.xls').read_bytes()
    book=xlrd.open_workbook(file_contents=b('af06.xls')).sheet_by_name('Sheet1')
    assert book.nrows==1593
    data=[];points=[]
    for i in range(1,book.nrows):
        k,c,n,t,ns,ew,lat,lon,prod,method,operator,status,cap,units=book.row_values(i)
        if c in facilities.zone or clean(t).lower()not in ('mine','mines','quarry','quarries','offshore mine'):continue
        k=str(int(k));x=number(lon);y=number(lat);ld=dms(ns,'NS');od=dms(ew,'EW')
        region=CROSS.get(c,c)
        if x is None or y is None:check='Missing decimal pair'
        else:
            points.append([x,y,n,c,0,0,0,k])
            if ld is None or od is None:check='Incomplete DMS'if ns!='-'or ew!='-'else 'Decimal only'
            else:
                err=max(abs(ld-y),abs(od-x))
                check='Within 1 arcsecond'if err<1/3600 else 'Within 0.00501°'if err<=.00501 else 'Conflict'
        candidates=list(byname[region,key(n)].values())if len(key(n))>=4 else []
        comp=candidates[0]if len(candidates)==1 else None
        dx=dy=km=''
        flag=''
        if comp and x is not None and y is not None:
            dx=round(x-comp['lon'],7);dy=round(y-comp['lat'],7)
            km=round(distance(x,y,comp['lon'],comp['lat'])/1000,3)
            if abs(dx-1)<=.06 and abs(dy)<=.06:flag='Near +1° longitude'
            elif km>25:flag='Over 25 km'
            else:flag='Within 25 km'
        data.append(dict(position=k,record=i+1,country=c,name=clean(n),kind=clean(t),lat_dms=clean(ns),lon_dms=clean(ew),
            lat_decimal=lat,lon_decimal=lon,latitude_type=type(lat).__name__,longitude_type=type(lon).__name__,
            lat_conversion=''if ld is None else ld,lon_conversion=''if od is None else od,comparison=check,
            commodity=clean(prod),method=clean(method),company=clean(operator),status=clean(status),capacity=cap,units=clean(units),
            same_name=join(r['ref']for r in candidates),candidate=comp['ref']if comp else '',delta_lon=dx,delta_lat=dy,
            km=km,offset=flag,source=EARLY))
    world=read('country-coverage')
    changes=yearbook.spatial(points,world)[1]
    labels={r['source_label']:r['code'] for r in world if r['source_label']}
    for q in data:
        raw=q['country'];label=raw if raw in labels else CROSS.get(raw,raw)
        q['code']=labels.get(label,'')
        q['point_code']=changes.get(q['position'],q['code'])if q['comparison']!='Missing decimal pair'else ''
    assert len(data)==504 and len(points)==422
    return data

def links(rows):
    byid={r['ref']:r for r in rows}
    byname=defaultdict(set)
    for r in rows:
        for t in r['name'].split(' | '):byname[r['ref'][4:7],key(t)].add(r['ref'])
    countries={r['ref'][4:7]for r in rows}
    groups=defaultdict(list)
    for r in read('Yearbook'):
        if r['facility'][:3]in countries:groups[r['facility']].append(r)
    for code,rr in groups.items():
        r=rr[0];token=key(r['name'])
        ids=sorted(byname[code[:3],token])if len(token)>=3 else []
        if code=='ZMB0055':ids=[PLACE[code]]
        candidate=byid[ids[0]]if len(ids)==1 else None
        company=any(norm(g['operator'])==norm(t)and len(norm(t))>4 for g in rr for t in candidate['company'].split(' | '))if candidate else False
        products=set(candidate['commodity'].split(' | '))if candidate else set()
        overlap=sorted({t['commodity']for t in rr}&products)
        if code in PLACE:
            assert candidate and candidate['site']==PLACE[code]==r['site']and company
            assert overlap or code=='ZMB0055'and 'Emerald'in candidate['product']and any(t['form']=='Emerald' for t in rr)
            decision='Operation reference'
            note=('Kagem Mining Ltd., Ndola description and emerald product. Gao et al. 2023, Fig. 1 places Chama among three pits. Compare §2 on bulk sampling. Use the operation point only.'if code=='ZMB0055'else
              'Reviewed name and country, common operator and at least one shared commodity class. Applies to the operation, without assigning separate coordinates to each product.')
        elif code in ('BWA0013','ZWE0043','SLE0004'):
            from pipe_sites import PLACE as pipes
            assert r['site']==pipes[code]
            decision='Pipe study'
            note='See Vugg-Pipes-links.csv for name, operator and location evidence. Karowe uses the licence report. Koidu uses the project, with no individual pipe assignment.'
        elif code in ('LSO0007','LSO0008','LSO0010'):
            assert candidate and candidate['site']==r['site'] and overlap==['Diamond']
            decision='Manual comparison'
            note='See Vugg-Reef-links.csv. Matching mine, district and diamond. Company forms differ between editions.'
        elif r['site']:decision='Prior placement';note='Earlier placement retained. This screen supplies no replacement.'
        elif not ids:decision='No name candidate';note='Unplaced. Districts, spelling variants and alternate names can evade this comparison.'
        elif not candidate:decision='Multiple candidates';note='Name does not select one reference.'
        else:
            decision='Review only'
            note='Check the operator, product and specificity of the working name. Similar regional labels can recur.'
        yield dict(facility=code,code=r['code'],country=r['country'],name=r['name'],place=r['place'],
            commodity=join(t['commodity']for t in rr),company=join(t['operator']for t in rr),
            articles=join(t['entry']for t in rr),records=join(t['record']for t in rr),
            candidates=join(ids),same_operator=int(company)if candidate else '',common_commodity=join(overlap),
            decision=decision,site=r['site'],note=note,source=r['source'])

@functools.lru_cache(None)
def page_hash(file,num):
    import pypdfium2 as pdf
    with pdf.PdfDocument(str(D/file))as doc:
        p=doc[num-1]
        text=p.get_textpage()
        s=clean(text.get_text_bounded())
        text.close();p.close()
    if not s:
        assert file=='spectrum.pdf'
        return ''
    return hashlib.sha256(s.encode()).hexdigest()

def cite(file,num,at):
    return dict(file=file,page=num,locator=at,page_text_sha256=page_hash(file,num)if num else '',
        source=url(file)+(f'#page={num}'if num else ''))

def fluids():
    # Every line represents a phase interpretation or control. Repeated keys are not extra inclusions.
    data=[
      ('D','Host','Emerald','687','Matrix control.'),
      ('D','Fluid','CO₂','1284, 1388','The supplement identifies the sample only to Zambia.'),
      ('D','Fluid','CH₄','2915','No gas ratio from peak height.'),
      ('K1','Liquid','H₂O','3200–3500','Violet fluid 1 trace. Broad band, distinct from structural water.'),
      ('K1','Gas','CO₂','1281, 1382','Blue gas 1 trace. Lower CO₂ line shared in figure annotation.'),
      ('K1','Gas','N₂','2325','Blue gas 1 trace.'),
      ('K1','Gas','CH₄','2914','Blue gas 1 trace only.'),
      ('K2','Liquid','H₂O','3200–3500','Red fluid 2 trace. Broad band.'),
      ('K2','Liquid','CO₂','1378','Red fluid 2 trace.'),
      ('K2','Gas','CO₂','1281, 1384','Green gas 2 trace. Lower CO₂ line shared in figure annotation.'),
      ('K2','Gas','N₂','2325','Green gas 2 trace. No methane assignment on this trace.'),
      ('KM','Host','Emerald','400, 685, 1065','Host features also appear in the inclusion spectra.'),
      ('KM','Host','Channel H₂O','3595','Structural water in emerald. Exclude from liquid signals.'),
      ('KS','Solid','Dolomite','174, 296, 1095','Solid with liquid in a separate cavity. Arrow 1. No evidence it precipitated from that fluid.')]
    for i,(group,phase,value,shift,note)in enumerate(data,1):
        old=group=='D';solid=group=='KS'
        file='spectrum.pdf'if old else 'kg.pdf'
        yield dict(id='R'+str(i),panel=group,host='Emerald',area='Kafubu study'if old else 'Kagem attribution',
          sample='Unnumbered spectrum'if old else 'Figure label only. K1–30 lot, no stone number for this trace.',
          phase=phase,species=value,shift_cm_1=shift,method='Raman · 514 nm in study'if old else
          'Raman · 532 nm solid protocol'if solid else 'Raman · 457 nm two-phase protocol',
          note=note,**cite(file,1 if old else 7 if solid else 9,
          'Zwaan et al. 2005 · GIA Data Depository · labeled peaks'if old else
          'Gao et al. 2023 · §5.2 · Fig. 7a'if solid else 'Gao et al. 2023 · Fig. 9 and caption'))
    for i,(group,phase,value,note)in enumerate([
        ('P','Gas','CO₂ + CH₄','Isolated primary cavities with a large bubble. Same study as panel D. No extra sample counted.'),
        ('H','Liquid','H₂O','Inferred by the authors. No direct identification reported here.'),
        ('H','Gas','CO₂','Pseudosecondary cavities in healed fissures. Raman identification.'),
        ('H','Solid','Possible carbonate','Three-phase subset. Tentative optical assignment under crossed polarizers.')],1):
        yield dict(id='P'+str(i),panel=group,host='Emerald',area='Kafubu study',sample='Pooled description',
           phase=phase,species=value,shift_cm_1='',method=['Raman','Inference','Raman','Optical'][i-1],note=note,
           **cite('gia2.pdf',17,'Zwaan et al. 2005 · p. 132 · Figs. 19–20, 22 and discussion'))

def growth():
    for i,(file,n,at,location,first,second,mode,note)in enumerate([
      ('gia2.pdf',6,'p. 121 · Local Geology','Kafubu','Quartz–tourmaline veins','Quartz–feldspar pegmatites','Field sequence','Reported by two field authors. The observations establish relative timing only.'),
      ('gia2.pdf',6,'p. 121 · Local Geology','Kafubu','Cr-bearing metabasite','Emerald-bearing alteration','Metasomatic model','The authors relate most emerald to phlogopite reaction zones. Vein fluid is their proposed Be source.'),
      ('kwds.pdf',1,'Firestone row','Kafubu','Talc–magnetite schist','Tourmalinite alteration','Field terminology','Described as accompanying emerald mineralization. No order between tourmalinite and emerald.'),
      ('kwds.pdf',1,'Mpemba row','Kafubu','Pegmatite feldspar','Kaolin','Weathering','Local material name. Kaolin does not establish a specific clay species.'),
      ('gia2.pdf',20,'p. 135 · Fig. 29','Kagem area','Actinolite needles','Dravite','Tentative nucleation','The authors suggest growth at needle intersections. The image alone cannot require this order.'),
      ('gia2.pdf',21,'p. 136 · Fig. 31 and p. 134','Kafubu','Actinolite','Fluorapatite enclosure','Nested inclusion','Actinolite laths inside fluorapatite in an emerald. Bounds enclosure, not the full interval of host growth.'),
      ('gia2.pdf',21,'p. 136 · Fig. 31 and p. 134','Kafubu','Magnetite','Fluorapatite enclosure','Nested inclusion','Same backscattered electron image. No order inferred between the two internal phases.'),
      ('gia2.pdf',19,'p. 134 · Fig. 32 discussion','Kafubu','Magnetite','Hematite','Proposed pseudomorph','Raman identifies the two oxides. Martitization is an interpretation from the texture.'),
      ('gia2.pdf',21,'p. 136 · Fig. 33','Kafubu','Possible actinolite dissolution','Partial debris filling','Tentative cast','Only the cavity and filling are visible. The original mineral is uncertain.'),
      ('gia2.pdf',21,'p. 136 · Growth Features','Kafubu','Paler or darker core','Alternating bands and often a darker green rim','Zoning','One pattern in cuttable rough stones. Do not transfer it to the Raman samples.'),
      ('kg.pdf',7,'§5.2 · see also Fig. 8a','Kagem attribution','Graphite','Enclosure in actinolite','Nested inclusion','Gao et al. report graphite in actinolite needles. No assignment to a numbered fluid cavity.')
       ],1):
        yield dict(id='G'+str(i),area=location,earlier=first,later=second,mode=mode,note=note,**cite(file,n,at))

def archive():
    for key,name,file,n,at,title,note in [
      ('Z','Bukuka','kuka.pdf',121,'Klyucharyov and Volkova 2023 · printed p. 120','1912 exploration under Д. А. Зикс','The retrospective describes four veins, three shallow shafts (6–8 m) and up to 30 trenches or cuts. It supplies no pit numbers or link to the 2019 samples. Search the original exploration log.'),
      ('S','Bukuka','buk.html','','NedraDV · reserve review','Report 7858 and protocol 1344','The 1955 reserve estimate and 1956 approval identify a file to seek. The listing does not contain a sample register. Pit 18 remains unresolved.'),
      ('C','Kagem','kg.pdf',2,'Gao et al. 2023 · Fig. 1b and §2','Chama is one pit in the operation','The text distinguishes Chama from Libwente and Fibolele bulk sampling pits. Fig. 1 calls three pits operating. The body also spells the third name Fibolelem.'),
      ('M','Kagem','kg.pdf',5,'Gao et al. 2023 · §4','What the lab received','Thirty cut stones acquired via a trader. Five with oil and wax treatments. No specimen-to-pit key or treatment assignment to the two plotted pairs. 457 nm for two-phase inclusions, 532 nm for solids.'),
      ('A','Kafubu','gia2.pdf',14,'Zwaan et al. 2005 · printed p. 129','The earlier Raman work','Inclusions studied in 29 samples using 514 nm excitation at two labs. The data supplement gives one plot. It does not assign that trace to an instrument or pit.'),
      ('T','Kafubu','gia2.pdf',7,'Zwaan et al. 2005 · p. 122','360–390 °C and 400–450 MPa','Check Seifert et al. 2004, p. 32. The early estimate is from quartz in MA3a, ME3 and ME5. These are separate from the emerald Raman observations.'),
      ('V','Kagem','kg.pdf',3,'Gao et al. 2023 · §2','590–630 °C and 400–600 MPa','Geological synthesis citing earlier studies. The different temperature estimates are not paired thermometer readings from the plotted cavities. No single starting temperature adopted.'),
      ('F','Kagem','kg.pdf',9,'Gao et al. 2023 · PDF Fig. 9','Which figure has the spectra?','In the downloaded PDF the micrographs occupy Fig. 8 and the Raman traces are in Fig. 9. The publisher XML calls the trace figure 8. Use the pinned PDF locator.')]:
        yield dict(id=key,area=name,title=title,note=note,**cite(file,n,at))

SEIFERT='https://www.researchgate.net/publication/229008391_Emerald_mineralization_in_the_Kafubu_area_Zambia'
def populations():
    # Manual read of the full-text rendering. The abstract serves as a separate partial cross-check.
    import re
    assert re.search(rb'400-450 MPa and 360-390 degrees C',b('seifepa.html'))
    def obs(key,kind,system,what,lo,hi,unit,at,note,host='',samples='',method='Microthermometry'):
        return dict(id=key,kind=kind,system=system,measurement=what,low=lo,high=hi,unit=unit,
            host=host or 'Pooled or unspecified',sample=samples or 'No sample split',method=method,
            locator='Seifert et al. 2004 · pp. 31–32 · '+at,note=note,source=SEIFERT,
            evidence='Manual full-text reading · no local page image or checksum',accessed='2026-12-27')
    aq='Aqueous'
    mix='Aqueous–carbonic'
    for i,(low,high)in enumerate([(0,1),(5,8),(15,17),(23,25),(34,35)],1):
        yield obs('S'+str(i),'Salinity','Aqueous fraction · aqueous and aqueous–carbonic','Salinity band',low,high,
          'wt% NaCl equivalent','salinity paragraph · Fig. 23c, caption p. 34',
          'Five separate intervals. Fig. 23 pools hosts. No frequency or pairing with a temperature, mineral or individual cavity.',
          method='Phase equilibria · Bodnar, Diamond or Sterner et al. according to fluid type')
    yield obs('M1','Melting','Aqueous fraction','Common first melting',-57,-47,'°C','Fig. 23c discussion',
        'Interpreted as evidence for a water–NaCl–CaCl₂ system. No calcium concentration was reported here.')
    for i,(low,high)in enumerate([(350,370),(280,300),(210,230),(130,160)],1):
        yield obs('T'+str(i),'Homogenization',aq,'Th peak',low,high,'°C','Fig. 23b discussion',
           'Four modes interpreted as separate fluid pulses. No individual occurrence counts.')
    for i,(host,lo,hi) in enumerate([('Quartz',410,420),('Beryl',330,330)],1):
        yield obs('B'+str(i),'Homogenization',mix,'Highest reported total Th',lo,hi,'°C','Fig. 23a discussion',
            'Rare aqueous–carbonic inclusions in beryl have uncertain origin. Do not infer primary emerald fluid.',host)
    yield obs('B3','Homogenization',aq,'Main Th interval',220,230,'°C','Fig. 23b discussion',
       'Primary and pseudosecondary pooled. The source reports endpoints in descending order.','Beryl and tourmaline')
    for i,(host,hi)in enumerate([('Tourmaline',320),('Beryl',370)],4):
        yield obs('B'+str(i),'Homogenization',aq,'Scattered Th up to',hi,hi,'°C','Fig. 23b discussion',
          'Upper end only. No link to a particular stone.',host)
    for i,(what,low,high)in enumerate([('Common CO₂ phase Th',26,31),('Common CO₂ melting',-56.7,-56.6),
                                       ('Less frequent CO₂ melting',-57.6,-57.4)],1):
        yield obs('C'+str(i),'CO₂ transitions','CO₂ phase',what,low,high,'°C','CO₂ paragraph below Fig. 23c discussion',
         'Phase transition only. CO₂ homogenized both to liquid and to vapour.')
    for i,(system,what,low,high,note)in enumerate([
        (mix,'Maximum combined CO₂ ± CH₄ ± N₂',25,25,'Combined fraction of the fluid.'),
        (mix,'Later combined CO₂ ± CH₄ ± N₂',3,4,'Approximate later range. No elapsed time.'),
        ('Gas phase','Usual N₂ or CH₄ admixture',0,2,'Gas basis. Identity is ambiguous.'),
        ('Gas phase','N₂ alternative',10,10,'Alternative to A5 for KA-7. Never add the two.'),
        ('Gas phase','CH₄ alternative',3,3,'Alternative to A4 for KA-7. Never add the two.')],1):
        yield obs('A'+str(i),'Gas estimates',system,what,low,high,'mol%','CO₂ paragraph · before Fig. 24 discussion',note,
             samples='KA-7'if i>=4 else '',method='Microthermometric estimate · gas admixture after Thiery et al.')
    for i,(stage,host,sample,lo,hi,p,q,note)in enumerate([
        ('Early','Quartz','MA3a, ME3, ME5',360,390,400,450,'Minimum trapping conditions in several samples. Field observations cannot distinguish early from main.'),
        ('Main','','',None,None,200,400,'Approximate pressure for most quartz veins with tourmaline and beryl. No stage temperature assigned here.'),
        ('Late','','KA14',300,300,200,200,'Approximate constraints for type 3 quartz–tourmaline veins. Sample host left open.')],1):
        for suffix,name,left,right,unit in [('T','Temperature',lo,hi,'°C'),('P','Pressure',p,q,'MPa')]:
            if left is not None:
                yield obs('E'+str(i)+suffix,'Stage model',stage,name,left,right,unit,'Fig. 24 discussion',note,host,sample,
                    'Authors’ P–T interpretation of fluid inclusions')

def sources():
    files=['lac.json','lacdata.zip',XML,'facmet.xml','lac.pdf','af06.xls','af.html','af.pdf','afmeta.xml','af17.json',
           'kuka.pdf','buk.html','spectrum.pdf','kwds.pdf','mineral.html','gia2.pdf','kg.xml','kg.pdf','seifepa.html']
    for f in files:
        yield dict(file=f,accessed=b(f+'.time').decode(),url=url(f),bytes=len(b(f)),sha256=fp(f),
                   provider_md5='',computed_md5='',check='Archived response')
    for f in [BOOK,XML]:
        with zipfile.ZipFile(D/'lacdata.zip')as z:raw=z.read(f)
        r=next(q for q in j('lac')['files']if q['name']==f)
        md5=hashlib.md5(raw).hexdigest();ok=md5==r['checksum']['value']
        assert ok==(f==BOOK)
        if not ok:assert raw==b(XML)==b('facmet.xml')
        yield dict(file='lacdata.zip/'+f,accessed=b('lacdata.zip.time').decode(),url=r['url'],bytes=len(raw),
            sha256=hashlib.sha256(raw).hexdigest(),provider_md5=r['checksum']['value'],computed_md5=md5,
            check='CSV matched'if ok else 'Metadata MD5 differs. Current ZIP, file and FGDC responses identical.')
    for r in read('regional-sources'):
        if r['file'] in ('Africa_GIS.gdb.zip','2024MYBv3_Facilities_table.csv'):
            yield dict(file=r['file'],accessed='',url=r['input_or_query'],bytes=r['bytes'],sha256=r['sha256'],
                provider_md5='',computed_md5='',check='Vugg-regional-sources.csv')

def datasets():
    a=africa()
    return dict(americas=read('Kafubu-americas'),lines=read('Kafubu-lines'),africa=a,earlier=earlier(a),
      links=list(links(a)),fluids=list(fluids()),growth=list(growth()),archive=list(archive()),populations=list(populations()),sources=list(sources()))

def compact(d):
    return {k:[{c:str(v)for c,v in r.items()if v!='' and c not in ('page_text_sha256',)}for r in rr if k!='lines'or r['key']]
        for k,rr in d.items()if k!='sources'}
def build(table):
    d=datasets()
    assert list(d)==NAMES
    for k in NAMES[2:]:table('Vugg-Kafubu-'+k+'.csv',d[k])
    return compact(d)
