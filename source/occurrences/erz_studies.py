"""Survey drawings and source-level comparisons. Never infer a mine from a plan or map symbol."""
import base64,csv,functools
from erz import (D,fp,url,b,j,clean,layer,bavaria,sh,np,hashlib,defaultdict,Counter,
                  FILES,NR_FILES,PLACE,BY,SN,NR,BB,BKG)
from pathlib import Path

ART=['Abbau','Aufgelassen','Halde','Verfüllung','Wasser','Betriebsgelände','']
PLANS={'haupt':'Main','rahmen':'Framework','abschluss':'Closure'}
KOR='Datenquelle: KOR250 (WMS), (c) BGR, Hannover, 2020'
NAMES='workings surfaces land plans historic sheets links fluorite quartz growth pages sources'.split()

def tab(key):
    with (D.parents[2]/('Vugg-'+key+'.csv')).open(encoding='utf-8-sig',newline='')as f:
        return list(csv.DictReader(f))

def digest(g):
    return hashlib.sha256(sh.to_wkb(g,byte_order=1,output_dimension=2)).hexdigest()

def draw(g,centre,span):
    if g is None:return ''
    # Each ring uses unsigned XY byte pairs. 255 separates rings. Max coordinate 250.
    g=sh.simplify(g,span/480,preserve_topology=True)
    def ring(r):
        p=np.rint((sh.get_coordinates(r)[:-1]-centre)*[250/span,-250/span]+125)
        assert p.min()>=0 and p.max()<=250
        return p.astype('uint8').tobytes()
    return base64.b64encode(bytes([255]).join(ring(r)for r in [g.exterior,*g.interiors])).decode()

def survey(rows):
    parts=defaultdict(list)
    outlines={p['bis_id']:(n,g)for n,g,p in bavaria('gwfl_umriss')}
    for n,g,p in bavaria('gwfl'):
        parts[p['bis_id']].append((n,g,p))
    assert len(outlines)==12162
    overview=[];land=[];art={}
    for r in rows:
        if r['state']!='BY':continue
        ref=r['source_id'];key=r['key']
        point=sh.Point(float(r['east']),float(r['north']))
        fid,border=outlines.pop(ref,('',None))
        polygons=parts.pop(ref,[])
        shapes=[g for n,g,p in polygons]
        water=[g for n,g,p in polygons if p['art']=='Wasser']
        assert all(g.is_valid for g in shapes)
        xmin,ymin,xmax,ymax=sh.total_bounds([point,border,*shapes])
        span=max(xmax-xmin,ymax-ymin,1)
        centre=np.array([(xmax+xmin)/2,(ymax+ymin)/2])
        pt=np.rint((np.array(point.coords[0])-centre)*[250/span,-250/span]+125).astype(int).tolist()
        wet=round(sh.union_all(water).area/10000,6)
        summary=dict(key=key,site=r['site'],bis_id=ref,year=r['year'],outline_fid=fid,
            outline_area_ha=round(border.area/10000,6)if border is not None else '',
            point_to_outline_m=round(point.distance(border),3)if border is not None else '',
            outline_sha256=digest(border)if border is not None else '',parts=len(shapes),
            water_parts=len(water),water_union_ha=wet if polygons else '',
            water_covers_point=int(any(g.covers(point)for g in water))if polygons else '',
            file='by.zip',credit=BY)
        overview.append(summary)
        patch=[]
        for n,g,p in polygons:
            assert p['beginn']==r['year']
            kind=clean(p['art']);area=round(g.area/10000,6)
            land.append(dict(key=key,site=r['site'],fid=n,bis_id=ref,art=kind,beginn=p['beginn'],
                area_ha=area,point_distance_m=round(point.distance(g),3),point_covered=int(g.covers(point)),
                shape_sha256=digest(g),file='by.zip',credit=BY))
            patch.append([n,ART.index(kind),area,draw(g,centre,span)])
        art[key]=[fid,*pt,round(float(span),3),draw(border,centre,span),wet,summary['water_covers_point'],patch]
    assert not parts and not outlines and len(land)==30642
    return overview,land,art

def brandenburg(rows):
    points={r['key']:sh.Point(float(r['east']),float(r['north']))for r in rows if r['state']=='BB'}
    bynumber=defaultdict(list)
    for r in rows:
        if r['state']=='BB'and r['local_number']:bynumber[r['local_number']].append(r['key'])
    plans=[];past=[]
    for suffix,label in PLANS.items():
        file='bbbgbp'+suffix+'.xml'
        for _,g,p in layer(D/file):
            number=clean(p['bts_nr']);ids=bynumber[number]
            for k in ids or ['']:
                plans.append(dict(plan=p['gml_id'],name=clean(p['name']),kind=label,number=number,
                    candidates=len(ids),candidate=k,area_ha=round(g.area/10000,5),valid=int(g.is_valid),
                    point_relation=('inside'if g.contains(points[k])else 'boundary'if g.covers(points[k])else 'outside')if k and g.is_valid else '',
                    distance_m=round(g.distance(points[k]),2)if k and g.is_valid else '',
                    shape_sha256=digest(g),file=file,url=url(file),credit=BB))
    file='bbaltbergbaugebiete.xml'
    tree=sh.STRtree(list(points.values()));keys=list(points)
    for _,g,p in layer(D/file):
        hits=sorted(keys[i]for i in tree.query(g,predicate='contains'))if g.is_valid else []
        past.append(dict(area=p['gml_id'],number=clean(p['altbergbau_id']),name=clean(p['name']),
            product=clean(p['bodenschatz']),period=clean(p['betriebszeit']),special=clean(p['besonderheit']),
            area_ha=round(g.area/10000,5),valid=int(g.is_valid),interior_references=' | '.join(hits),
            shape_sha256=digest(g),file=file,url=url(file),credit=BB))
    return plans,past

def sheets():
    ids=set();buckets=defaultdict(list)
    for i in range(0,5000,1000):
        file=f'de{i}.json'
        for f in j(file[:-5])['features']:
            p=f['attributes'];oid=p['OBJECTID']
            assert oid not in ids
            ids.add(oid)
            kind={'Abbaustelle':'Single','Schwerpunkt mehrerer Abbaustellen':'Cluster'}[p['Typ_Abbaustelle']]
            buckets[file,p['BlattNR'],p['Erscheinungsjahr'],kind].append(oid)
    assert ids==set(j('koid')['objectIds'])and len(ids)==j('korn')['count']==4301
    for (file,sheet,year,kind),members in sorted(buckets.items()):
        yield dict(file=file,sheet=sheet,edition=year,kind=kind,symbols=len(members),
                   object_ids=' '.join(map(str,members)),credit=KOR,url=url(file))

def links():
    reasons={
     'DEU0096':'Wiesa-Thonberg and Am Hasenberg 4 in the company account align with Kamenz-Wiesa / Hasenberg. Light-firing kaolin.',
     'DEU0097':'Exact quarry name and kaolin. The company places red-firing Cunnersdorf next to Wiesa-Thonberg.',
     'DEU0091':'Standort Meissen and a state do not select an extraction point. Retain all commodity lines.',
     'DEU0153':'USGS places Kemmlitz in Bavaria. Saxon kaolin evidence cannot silently replace the state.',
     'DEU0290':'Gambach and Hohenbocka are combined. No single working selected.'}
    for r in tab('Yearbook'):
        k=r['facility']
        if k not in reasons:continue
        assert r['site']==PLACE.get(k,'')
        yield dict(entry=r['entry'],facility=k,name=r['name'],commodity=r['commodity'],place=r['place'],
            operator=r['operator'],site=r['site'],record=r['record'],note=reasons[k]+(
              ' USGS also says Westerwald. State operator Stephan Schmidt Meißen GmbH differs from USGS group name Stephan Schmidt KG. Locality match only.'if r['site']else ''),
            yearbook=r['source'],yearbook_sha256=r['sha256'],url=url('kaolin.html')if r['site']else r['source'])


@functools.lru_cache(None)
def page(f,n):
    import pypdfium2 as pdf
    with pdf.PdfDocument(str(D/(f+'.pdf')))as doc:
        p=doc[n-1];t=p.get_textpage()
        s=clean(t.get_text_bounded())
        t.close();p.close()
    assert s
    return hashlib.sha256(s.encode()).hexdigest()

def cite(f,n,at):
    name=f+'.pdf'
    return dict(locator=at,file=name,page=n,url=url(name)+'#page='+str(n),page_text_sha256=page(f,n))

def pages():
    for f,ids in [('red',[1,26,34,64,*range(76,90),91]),('sm',[1,168,169,170,171,174])]:
        for n in ids:yield cite(f,n,'PDF '+str(n))

def fluorite():
    # Table 10 prints positive magnitudes under negative headings. Encode both signs here.
    mn='Mushugai Khudag';ar='Arshan';yu='Yuzhnoe';uu='Ulan-Ude'
    a='Quartz–fluorite';b='Fluorite–apatite–celestine';c='Fluorite–calcite'
    a1='Groups II–III pooled in study. Group I lacks reliable fluid data. PDF 84.'
    a2='Group II studied. Group I lacks usable inclusions. PDF 86–87.'
    p='Primary';s='Secondary';ps='Pseudosecondary'
    values=[
      (mn,a,'CF',p,10,'500–530','','','','','CO₂','Ankerite, calcite, bastnäsite, celestine, thenardite, magnetite, amphibole','CO₂ in the liquid row. Gas undetermined.'),
      (mn,a,'VL',s,12,'280–290','','−4…−10','6.5–13.9','CO₂ + H₂O','H₂O','',''),
      (mn,b,'VLS',p,7,'390–470','','','','CO₂ ± H₂','CO₂ + H₂O','Calcite, parisite, strontianite, anhydrite, celestine, chloride, magnetite, amphibole','Magnetite and amphibole may be trapped solids. PDF 80.'),
      (mn,b,'VL',ps,8,'420–430','−47.4…−49','−1.3…−1.5','2.2–2.6','CO₂ ± CH₄ ± N₂ ± H₂','CaCl₂ + H₂O','','Table пв. Prose calls generation I secondary. CaCl₂ inferred from eutectic. PDF 77, 80.'),
      (mn,b,'VL',s,5,'230–250','','−1.4…−2.2','2.4–3.6','CO₂ ± H₂','H₂O','','Generation II in prose. PDF 80–81.'),
      (mn,c,'VLS',p,6,'530–550','','','','CO₂','SO₄²⁻ + CO₂ + H₂O or SO₄²⁻ + CO₃²⁻ + H₂O','Calcite, siderite, syngenite, phosphosiderite, chloride, magnetite, amphibole','Alternative liquids. Magnetite and amphibole possibly entrained. PDF 77, 81.'),
      (mn,c,'VL',p,10,'245–275 (295–350)','−23…−24','−3.5…−3.8 (−6.4…−5.5)','5.7–6.2 (8.6–9.7)','CO₂ + H₂O','NaCl + KCl + H₂O','','Parentheses are a hotter subset with no separate n. Salt system inferred. PDF 81.'),
      (mn,c,'VL',s,12,'185–220','−10.4…−11','−2.4…−3','4–5','','KCl + H₂O','','KCl inferred. PDF 81.'),
      (ar,'','CF',p,12,'420–560','','','','CO₂ ± N₂ ± H₂','','Na-Ca-Sr sulfates and Na-Sr carbonates',a1),
      (ar,'','VL',s,14,'90–150','','−10…−8','11.7–14','CO₂','','',a1+' Ice from prose.'),
      (yu,'','VLS',p,10,'360–470','','','','CO₂ ± H₂','Water and liquid CO₂, possible carbonate or bicarbonate (prose)','Na-Sr sulfates, Na-Ca carbonates and chlorides',a2),
      (yu,'','VL',s,15,'110–165','','','','CO₂','','',a2),
      (uu,'','CF',p,9,'440–520','','','','CO₂','','Ca-Na-REE carbonates, Na-Sr sulfates and chlorides','See also Fig. 32.'),
      (uu,'','VL',ps,7,'135–250','−19…−15','−12…−10.5','14.5–16','CO₂ ± N₂ ± H₂','','','Shared Th with secondary. Gas and salinity assigned from prose. Probable KCl–NaCl from eutectic. PDF 88.'),
      (uu,'','VL',s,11,'135–250','','','','','','','Shared Th only. Gas in small secondary VL unresolved. Separate gas-rich secondary VL contain low-density CO₂. No salinity assigned. PDF 88.')]
    for i,(loc,rock,kind,stage,n,th,te,ice,sal,gas,liq,sol,note)in enumerate(values):
        t,col,at,code=(10,i+1,83,'MN')if i<8 else (11,i-7,89,'RU')
        yield dict(id=f'F{t}-{col}',code=code,place=loc,rock=rock,host='Fluorite',kind=kind,stage=stage,
            n=n,Th_C=th,shared_Th='U-VL'if i>=13 else '',Te_C=te,Tm_C=ice,wt_pct_NaCl_eq=sal,
            gas=gas,liquid=liq,solids=sol,note=note,**cite('red',at,f'Redina 2024 · p. {at-1} · Table {t} · data column {col}'))

def quartz():
    for v,k,sample,unit,kind,th,ice,ss,salt,acid in [
        ('S',5,'ПШ-6','Peri-pocket',3,323,'−2.7',37,39,71),
        ('S',6,'ПШ-6','Peri-pocket',4,'276–370','−2.6','48–63','34–37','93–130'),
        ('S',9,'ПШ-6','Peri-pocket',4,'238–315','−2.6','33–92','32–38','65–230'),
        ('L',1,'ПЛС-АП-1','Aplite',4,'220–248','−3.3','50–55',46,'97–108'),
        ('L',2,'ПЛС-15/1','Quartz–feldspar',4,'212–242','−2','40–73','26–27','147–163'),
        ('L',4,'Л-2-5','Quartz–feldspar',4,'263–267','−2.6…−3.9','71–73',40,'161–168'),
        ('L',5,'Л-2-5','Quartz–feldspar',4,'238–256','−2.7…−5.2','35–57','50–84','69–133'),
        ('L',6,'Л-1-6','Quartz–feldspar',4,'228–348','−3.9…−4.3','68–75','55–64','153–175'),
        ('L',8,'ПЛС-16','Peri-pocket',4,'205–210','−4',75,50,164),
        ('L',9,'ПЛС-16','Peri-pocket',4,'233–245','−3…−4','75–83','38–50','167–194')]:
        n=169 if v=='S'else 170
        yield dict(id=v+str(k),code='TJ',place='Shakhdarinskaya'if v=='S'else 'Leskhozovskaya',
            host='Quartz',sample=sample,unit=unit,kind=kind,Th_C=th,ice_C=ice,sassolite_dissolution_C=ss,
            NaCl_eq_g_kg=salt,H3BO3_g_kg=acid,note={'S9':'PDF 174 summarizes 71–230. Table reaches 65.',
            'L5':'PDF 168 summarizes 97–175. Table reaches 69.'}.get(v+str(k),''),
            **cite('sm',n,f'Smirnov 2015 · p. {n-1} · Table 2.6 · vein row {k}'))

def growth():
    for i,(n,place,early,late,scope,note)in enumerate([
        (26,'Mushugai Khudag','Apatite','Phosphosiderite','Hydrothermal replacement','Magnetite–apatite rocks. Redina cites Nikolenko et al. 2018.'),
        (26,'Mushugai Khudag','Apatite','Monazite','Hydrothermal replacement','No relative order between replacement phases. Nikolenko et al. 2018 via Redina.'),
        (26,'Mushugai Khudag','Magnetite','Goethite','Hydrothermal replacement','Magnetite–apatite rocks. Nikolenko et al. 2018 via Redina.'),
        (34,'Arshan','Disseminated fluorite I','Vein and pocket fluorite','Tentative sequence','Fig. 7a–b and 8a–b discussion. The author explicitly qualifies the later timing.'),
        (64,'Arshan','Vein and lens fluorite II','Vein and lens fluorite III','Hydrothermal succession','REE and Sr decline. No assignment of the pooled fluid table to either group alone.'),
        (81,'Mushugai Khudag','Late magmatic fluorite-bearing rocks','Hydrothermal fluorites','Author synthesis','No order inferred between the two hydrothermal lithologies.'),
        (84,'Arshan','Vein and lens fluorite','Low-temperature fluid overprint','Secondary inclusions','Fluid event. No new crystal implied.'),
        (87,'Yuzhnoe','Disseminated fluorite','Later low-temperature fluid stage','Author interpretation','Depositional interpretation differs from a measured Th range.'),
        (91,'Regional synthesis','Late magmatic fluorite','Hydrothermal fluorite','Author synthesis','General model across occurrences. No extra population or location.')],1):
        yield dict(id='G'+str(i),place=place,early=early,late=late,scope=scope,note=note,
            **cite('red',n,f'Redina 2024 · p. {n-1}'))

def sources():
    files=FILES+NR_FILES+['bbaltbergbaugebiete.xml','bbel.pdf','kaolin.html','guide.json','grot.html','sm.pdf','red.pdf',
        'kor.json','kor0.json','koritem.json','korwms.xml','koid.json','korn.json']
    files.extend(f'bbbgbp{k}.xml'for k in PLANS)
    files.extend(f'de{i}.json'for i in range(0,5000,1000))
    for f in sorted(files):
        who=BY if f=='by.zip'else BKG if f in ('deadmin.zip','bkgterms.pdf','vgsource.pdf')else (
           SN if f.startswith('sn')else BB if f.startswith('bb')else NR if f in NR_FILES+['nr.xml']else
           KOR if f.startswith(('kor','de','koid'))else 'See source')
        yield dict(file=f,url=url(f),accessed_utc=b(f+'.time').decode(),bytes=len(b(f)),sha256=fp(f),credit=who)

def datasets():
    rows=tab('Erz-workings')
    surfaces,land,art=survey(rows)
    plans,historic=brandenburg(rows)
    d=dict(workings=rows,surfaces=surfaces,land=land,plans=plans,historic=historic,sheets=list(sheets()),
           links=list(links()),fluorite=list(fluorite()),quartz=list(quartz()),growth=list(growth()),
           pages=list(pages()),sources=list(sources()))
    return d,art

def compact(d,art):
    keep='key name place source_type source_status product english year operator local_number area_ha hold file source_id observation'.split()
    omit={'shape_sha256','page_text_sha256','credit','yearbook_sha256','object_ids'}
    out={k:[{c:str(v)for c,v in r.items()if v!=''and c not in omit}for r in rr]
          for k,rr in d.items()if k not in ('surfaces','land','pages','sources','workings')}
    return dict(**out,art=art,fields=keep,workings=[[r[c]for c in keep]for r in d['workings']],
                urls={r['file']:r['url']for r in d['sources']},types=ART)

def build(table):
    d,art=datasets()
    assert list(d)==NAMES
    for k in NAMES[1:]:table('Vugg-Erz-'+k+'.csv',d[k])
    return compact(d,art)
