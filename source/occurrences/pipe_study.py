"""Rebuild diamond evidence and comparisons beside the public mine payload."""
import csv, hashlib, json, re
from collections import Counter
from lxml.html import fromstring
from pyproj import Transformer
from shapely.geometry import Polygon, Point, MultiPoint
from cabinet import safe,serialized
from pipe_sites import D,root,url,ref,pages,table,kar,PLACE,passports,screen,g

def sources():
    files={'prio.html':'PRIO DIADATA · download page',
           'code.pdf':'Gilmore, Gleditsch, Lujala & Rød · DIADATA codebook · §§4.10–4.27, Appendix E',
           'dia.zip':'PRIO · DIADATA and ERRATA · original XLS and ESRI layers',
           'ass0.pdf':'Micon · ALROSA summary independent expert report · December 2018 · Table 1.1, PDF pp. 17–19, 26',
           'ass2.pdf':'Micon · ALROSA assessment · 17 September 2013 · PDF pp. 4–5, 11–14',
           'buks.html':'Vernadsky State Geological Museum RAS · Букук query',
           'rupal4.pdf':'I. S. Sharygin · Novosibirsk 2014 candidate dissertation · pp. 41–42, 91, 94–97',
           'ru1.pdf':'Golovin et al. 2018 · Chemical Geology · 10.1016/j.chemgeo.2018.02.016 · accepted manuscript',
           'ru2.pdf':'Sokolova & Vorob’ev 2011 · New Data on Minerals 46 · p. 167',
           'ru3.pdf':'Golovin et al. 2003 · Doklady Earth Sciences 388(1) · pp. 93–96',
           'kar0.pdf':'JDS · Karowe underground feasibility study 2019 · Table 10-2',
           'kar1.pdf':'Lucara · Karowe 2023 feasibility study, issued 2024 · §§4.1–4.2 and Table 10-2',
           'kar2.pdf':'Lucara · annual information form 2024 · PDF pp. 22, 24',
           'mu19.pdf':'Murowa · 2019 sustainable development report · PDF p. 6',
           'koip2.pdf':'Sierra Leone National Minerals Agency · Koidu Limited · PDF p. 1',
           'tzsurvey.pdf':'IPIS · Northwest Tanzania · 2018 field survey · pp. 6, 21, 32',
           'tzdata.pdf':'IPIS · survey data dictionary',
           'ip2.html':'IPIS · data access notice',
           'hdx.json':'HDX · IPIS Tanzania resource pointers'}
    for n in range(1,18):files[f'r{n}.html']=f'Vernadsky State Geological Museum RAS · алмаз query · page {n}'
    for f in sorted(D.glob('rf*.html')):files[f.name]='Rosgeolfond data · individual passport '+f.stem[2:]
    out=[]
    for f,credit in files.items():
        raw=(D/f).read_bytes()
        out.append(dict(file=f,credit=credit,bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
                        utc=(D/(f+'.time')).read_text().strip(),url=url(f)))
    return out

def cards(cat):
    out=[]
    for f in sorted(D.glob('rf*.html')):
        k=int(f.stem[2:])
        doc=' '.join(fromstring(f.read_text(encoding='utf8')).text_content().split())
        m=re.search(r'координаты: \(([\d.]+) ([\d.]+)\) \(прибл. \+- 60 минут\)',doc)
        y,x=map(float,m.groups())
        assert 'номер БД: '+str(k)+' ' in doc
        state=re.search(r'состояние паспорта: (\w+)',doc)[1]
        edition=re.search(r'год создания паспорта: (\d+)',doc)[1]
        if k==258:
            name='Букука';code='А-19/А-94'
            assert 'вольфрам' in doc and '2019' not in doc and '1981' in doc
        else:
            r=cat[k]
            assert (y,x,edition,url(f.name))==(r['latitude'],r['longitude'],r['edition'],r['source'])
            name=r['name'];code=r['passport']
        assert all(t in doc for t in code.split('/'))
        out.append(dict(id=k,name=name,passport=code,edition=edition,status=state,
            catalogue={'действующий':'Current','замененный':'Superseded'}[state],
            latitude=y,longitude=x,warning_arcmin=60,file=f.name,source=url(f.name)))
    return out

def study(cat):
    af={r['site']:r for r in table('Kafubu-africa')}
    book=table('Yearbook')
    s1={int(r['row']):r for r in table('Reef-samples')}
    links=[];distances=[]
    def point(r):
        return float(r['longitude']),float(r['latitude'])
    matrix=[
     ('BWA0013','AFR-BWA009',9,'kar2',22,'Lucara Botswana holds ML 2008/6L. See also p. 24 for the Boteti name change. The older facility point falls outside the listed boundary.'),
     ('ZWE0043','AFR-ZWE056',10,'mu19',6,'Murowa Diamonds changed to RZM Murowa in 2019. Mine, commodity and Zvishavane agree. Keep both commodity entries together.'),
     ('SLE0004','AFR-SLE007',12,'koip2',1,'Koidu Limited belongs to OCTEA. The paired kimberlite pipes agree at project level. No individual pipe identified.')]
    for key,old,n,f,p,reason in matrix:
        entries=[t for t in book if t['facility']==key]
        a=af[old];t=entries[0]
        assert a['country']==t['country'] and 'Diamond'in a['commodity'] and all('Diamond'in e['commodity'] for e in entries)
        links.append(dict(facility=key,site=PLACE[key],candidate=old,old_name=a['name'],old_operator=a['company'],
            old_place=a['loc'],feature_object=a['ids'],name=t['name'],operator=t['operator'],place=t['place'],
            entries=' | '.join(z['entry'] for z in entries),scope=reason,report=ref(f,p),survey=a['source'],yearbook=t['source']))
    for k,site in [(9,'KDM-1'),(10,'AFR-ZWE056'),(12,'AFR-SLE007'),(19,'RFD-8542')]:
        t=s1[k]
        xy=kar if k==9 else point(cat[8542]) if k==19 else (float(af[site]['lon']),float(af[site]['lat']))
        distances.append(dict(site=site,longitude=xy[0],latitude=xy[1],sample=t['sample'],s1=k,
            sample_longitude=point(t)[0],sample_latitude=point(t)[1],separation_m=round(g.inv(*xy,*point(t))[2],1),
            source=t['source']))
    ru=[]
    for i,options in enumerate(['44056','8540','','10689 10693','10848','10848 30856 13730 13728 13732',
                                '8541 16779','8539 52988','42940','8542 39025 38706','',''],76):
        key=f'RUS{i:04}'
        rows=[r for r in book if r['facility']==key]
        t=rows[0]
        assert all(not r['site'] for r in rows)
        scope=('Severalmaz appears at Lomonosov. Two pipes, no unique assignment.' if i==79 else
              'Name or division lead. The 2018 operator differs. Check the year-specific operator and asset scope.' if options else
              'Outside the named pipe comparisons. Check the underlying licence.')
        ru.append(dict(facility=key,name=t['name'],operator=t['operator'],entries=' | '.join(z['entry']for z in rows),
            leads=' | '.join('RFD-'+v for v in options.split()),scope=scope,report=ref('ass0',8),yearbook=t['source']))
    def collars(f,n):
        for line,l in enumerate(pages(f)[n-1].splitlines(),1):
            if re.match(r'\s*(REP_|GT0)\w+\s+34\d{4}\s+',l):
                q=l.split()
                yield dict(hole=q[0],line=line,printed_N=int(q[1]),printed_E=int(q[2]),flag=' '.join(q[7:]))
    earlier=list(collars('kar0',134))
    current=list(collars('kar1',131))
    assert len(earlier)==len(current)==15
    tr=Transformer.from_crs(4326,32735,always_xy=True)
    vertices=[]
    for l in pages('kar1')[78].splitlines():
        if not re.match(r'\s*[ABCD]\s+25\s+',l):continue
        k,*values=l.split()
        a,b,c,d,e,h=map(float,values)
        x=a+b/60+c/3600;y=-d-e/60-h/3600
        east,north=tr.transform(x,y)
        vertices.append(dict(vertex=k,dms=' '.join(values),longitude=x,latitude=y,east=east,north=north,source=ref('kar1',79)))
    assert len(vertices)==4
    poly=Polygon([(r['east'],r['north'])for r in vertices])
    assert abs(poly.area/10000-1523.0634)<6
    for a,t in zip(earlier,current,strict=True):
        assert all(a[k]==t[k]for k in ('hole','printed_N','printed_E','flag'))
        pt=Point(t['printed_N'],t['printed_E'])
        assert poly.contains(pt)
        t.update(earlier_line=a['line'],earlier=ref('kar0',134),source=ref('kar1',131))
    def area(rows):
        return MultiPoint([(r['printed_N'],r['printed_E'])for r in rows]).convex_hull
    hull=area(current);subset=area([r for r in current if not r['flag']])
    old=af['AFR-BWA009']
    tests=[('Published DMS',kar,ref('kar1',75)),('Published UTM',tr.transform(341590,7621640,direction='INVERSE'),ref('kar1',75)),
           ('AK6-S',point(s1[9]),s1[9]['source']),('AFR-BWA009',(float(old['lon']),float(old['lat'])),old['source'])]
    positions=[]
    for name,xy,source in tests:
        pt=Point(tr.transform(*xy))
        positions.append(dict(reference=name,longitude=xy[0],latitude=xy[1],east=round(pt.x,2),north=round(pt.y,2),
            inside=poly.contains(pt),licence_edge_m=round(poly.boundary.distance(pt),1),
            in_all=hull.contains(pt),in_unflagged=subset.contains(pt),hull_gap_m=round(hull.distance(pt),1),
            dms_distance_m=round(g.inv(*kar,*xy)[2],1),gas_distance_m=round(g.inv(*point(s1[9]),*xy)[2],1),
            source=source))
    return dict(links=links,distances=distances,comparison=ru,vertices=vertices,collars=current,positions=positions)

def lab():
    ms=pages('ru1')
    lines=[l.split()for l in ms[41].splitlines()if len(l.split())>=24]
    units,head,*samples=lines
    assert 'UV-1/03 (12 analyses)' in ' '.join(ms[9].split()) and '50 wt%' in ms[41]
    melt=[]
    for i,row in enumerate(samples,1):
        label=row[0]
        assert label==['UV-67/03','UV-01/03'][i-1]
        for j,(a,u,v)in enumerate(zip(head[2:],units,row[1:],strict=True),1):
            melt.append(dict(sample=label,methods_label=['UV-67/03','UV-1/03'][i-1],analyses=[6,12][i-1],
                row=i,column=j,analyte=a,reported=v,unit=u,method='LA-ICP-MS · cluster averages',
                basis='Relative only · 50 wt% assumed total · secondary melt inclusions in xenolith olivine',
                locator='Table 3 · accepted manuscript, PDF p. 42',source=ref('ru1',42)))
    phase=[]
    material=[['Groundmass phlogopite','Phlogopite inclusion','Tetraferriphlogopite core','Tetraferriphlogopite margin',
               'Tetraferriphlogopite grain','Tetraferriphlogopite grain','Host olivine','Humite–clinohumite','Humite–clinohumite','Diopside'],
              ['Calcite','Calcite','Calcite','Magnesite–siderite series','Dolomite',
               'Na–Ca carbonate · shortite uncertain, possible calcite overlap','Aphthitalite','Mg phosphate']]
    paper=pages('ru3')
    for n,b in enumerate(paper[2].split('Table ')[1:3],1):
        before=b.split('Note:')[0]
        counts=[int(t) for t in re.findall(r'\d+\s*\((\d+)\)',before)]
        assert len(counts)==len(material[n-1])
        for i,l in enumerate(before.split('Component')[1].splitlines()[1:],1):
            if not l.strip():continue
            a,*cells=l.split()
            for j,(v,h,num)in enumerate(zip(cells,material[n-1],counts,strict=True),1):
                kind={'n.d.':'Not detected','n.a.':'Not analysed',"''":'Ditto mark'}.get(v,'Reported')
                phase.append(dict(table=n,row=i,column=j,phase=h,analyses=num,field=a,printed=v,
                    status=kind,value=float(v) if kind=='Reported' else None,unit='wt%',method='Camebax microprobe',
                    context='Comparison' if n==1 and j in (1,2,7) else 'Melt inclusion solid',
                    locator='Golovin et al. 2003 · p. 95 · Table '+str(n),source=ref('ru3',3)))
    assert len(melt)==48 and len(phase)==258
    thesis=pages('rupal4')
    assert all(word in thesis[94] for word in ['1285','1388','1080','-56,8','-56,6'])
    assert '–57.0 to –57.5' in paper[0] and 'no phase changes' in ms[12]
    opx='Orthopyroxene · deformed peridotite'
    kim='Olivine · unaltered kimberlite'
    xeno='Olivine · sheared peridotite'
    fluid=[]
    def add(host,method,event,a,b,unit,scope,n,loc):
        f='rupal4' if host==opx else 'ru3' if host==kim else 'ru1'
        fluid.append(dict(locality='Udachnaya-East',host=host,kind='Secondary fluid' if host==opx else 'Secondary melt',
            method=method,observation=event,value=a,upper=b,unit=unit,scope=scope,file=f+'.pdf',
            locator=loc,source=ref(f,n)))
    add(opx,'Optical','Inclusion size',None,20,'µm','Upper bound. No individual sample ID.',91,'§5.2 · see Fig. 5.40 on p. 94')
    add(opx,'Optical','Fluid volume',70,None,'vol%','Approximate fraction of the cavity. No concentration inferred.',91,'§5.2')
    add(opx,'Cooling','Crystal appears',-80,None,'°C','Approximate. A laboratory event inside the fluid bubble.',96,'Fig. 5.41b · text p. 95')
    add(opx,'Rewarming','Crystal disappears',-56.8,None,'°C','The −55 °C frame shows the state afterwards. The text compares −56.6 °C for CO₂.',96,'Fig. 5.41 caption · text p. 95')
    for val in (1285,1388):
        add(opx,'Raman','Bubble · CO₂',val,None,'cm⁻¹','Both bands identify molecular CO₂. No mole fraction reported.',97,'Fig. 5.42b')
    add(opx,'Raman','H₂O bands absent',None,None,'','No detection limit given. Dissolved water remains unquantified.',95,'§5.2 · final paragraph')
    add(opx,'Raman','Daughter carbonate',1080,None,'cm⁻¹','Natrite or gregoryite in the discussion. The figure label alone cannot discriminate.',97,'Fig. 5.42a and p. 95')
    add(opx,'Raman','Other daughters silent',None,None,'','Chlorides proposed. No direct chloride identification from these spectra.',95,'§5.2')
    add(kim,'Cryometry','Reported CO₂ transition',-57.5,-57.0,'°C','Authors infer low-density CO₂ in the melt-inclusion bubble.',1,'p. 93 · right column')
    add(kim,'Heating','Complete homogenization',700,800,'°C','Laboratory behaviour of olivine-hosted melt inclusions.',1,'p. 93 · right column')
    add(xeno,'Cooling','No transition down to',-195,None,'°C','No observed change in the melt inclusions. Different rock and study.',13,'§5.2 · see methods PDF p. 10')
    add(xeno,'Raman','No free volatile detected',None,None,'','Shrinkage bubbles. This cannot rule out chemically bound volatiles.',13,'§5.2')
    add(xeno,'Heating','Extensive melting begins',500,560,'°C','Daughter assemblage.',13,'§5.2 · Fig. 7')
    add(xeno,'Heating','Decrepitation',650,850,'°C','Rupture, no equivalence to complete homogenization.',13,'§5.2 · Fig. 7')
    growth=[]
    for host,a,b,kind,note,f,n,loc in [
     (opx,'Host orthopyroxene','Secondary fluid inclusions','Secondary','Relative to the host only. No inclusion-by-inclusion age.','rupal4',94,'Fig. 5.40 · §5.2'),
     (opx,'CO₂-rich bubble','Carbonate daughter','Association','Same secondary inclusion setting. No crystallization order assigned.','rupal4',97,'Fig. 5.42'),
     (kim,'Olivine I and II hosts','Secondary melt trails','Fractures','Inclusions occupy microfractures in both generations. No tie to the orthopyroxene population.','ru3',1,'p. 93 · left column'),
     (kim,'Tetraferriphlogopite core','Margin of same crystal','Zoning','Table 1 columns 3 and 4 only. Columns 5 and 6 are separate grains.','ru3',3,'p. 95 · Table 1 note'),
     (kim,'Halite','Djerfisherite','Association','Lower left micrograph marked (c). Caption calls the photos (a, b). Timing open.','ru3',2,'p. 94 · Fig. 1 lower left'),
     ('Metakimberlite','Olivine phenocryst','Lizardite and dolomite','Replacement','The aggregate replaces olivine. Its components have no stated relative order.','ru2',3,'p. 167 · Fig. 1'),
     ('Metakimberlite','Pyrrhotite','Titanomagnetite','Association','Intergrowth in the altered phenocryst.','ru2',3,'p. 167 · Fig. 1'),
     ('Metakimberlite','Pentlandite','Calcite and phlogopite','Association','BSE image. No order inferred from proximity.','ru2',3,'p. 167 · Fig. 2'),
     ('Metakimberlite','Mg-bearing hibbingite','Calcite','Association','Enclosure alone does not establish timing.','ru2',3,'p. 167 · Fig. 3')]:
        growth.append(dict(host=host,first=a,second=b,basis=kind,ordered=kind!='Association',scope=note,locator=loc,source=ref(f,n)))
    return dict(fluid=fluid,growth=growth,melt=melt,phases=phase)

def build():
    c=passports()
    a=screen(c)
    groups=[]
    for country in sorted({r['country']for r in a}):
        group=[r for r in a if r['country']==country]
        counts=Counter(t['decision']for t in group)
        groups.append(dict(country=country,records=len(group),mapped=counts['Historical reference'],
            status_review=counts['Production code'],position_review=counts['Indirect or unknown position'],
            other_review=sum(v for k,v in counts.items() if k not in ('Historical reference','Production code','Indirect or unknown position'))))
    text=' '.join(pages('tzsurvey')[31].split())
    assert all(k in text for k in ('Nyambula','Maganzo','4 different artisanal sites'))
    gaps=[dict(country='Tanzania',region='Shinyanga',district=t,count=n,kind=kind,scope='2018 area only · no individual coordinates recovered',
               locator='IPIS §3.3.2 · first paragraph',source=ref('tzsurvey',32))for t,n,kind in
              [('Near Nyambula, Kahama Urban',1,'Mechanised small-scale diamond'),('Around Maganzo',4,'Artisanal diamond')]]
    return dict(sources=sources(),screen=a,countries=groups,passports=list(c.values()),cards=cards(c),gaps=gaps,**study(c),**lab())

if __name__=='__main__':
    sheets=build()
    for name,rows in sheets.items():
        with (root/f'Vugg-Pipes-{name}.csv').open('w',encoding='utf-8-sig',newline='')as fp:
            w=csv.writer(fp)
            w.writerow(list(rows[0]))
            for row in rows:
                assert list(rows[0])==list(row)
                w.writerow([safe(v)for v in row.values()])
        print(name,len(rows))
    (root/'Vugg-Pipes.json').write_bytes(serialized(sheets).encode())
