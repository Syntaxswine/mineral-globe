"""GEMDATA audit and independent Baryjavato fluid evidence. Run from source/occurrences."""
import csv,io,math,re,sys,zipfile
from itertools import combinations
from pathlib import Path
from disc import root,ref,sha
from lampang import pack
d=Path('atlas36/bary57')
read=lambda name:ref('Bary-'+name)
norm=lambda s:' '.join(s.split())
def put(name,b):
    p=root/('Vugg-Bary'+name)
    if '--write' in sys.argv:p.write_bytes(b)
    assert p.read_bytes()==b,p
def table(name,rows):
    f=io.StringIO()
    w=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
    w.writeheader();w.writerows(rows)
    put('-'+name+'.csv',f.getvalue().encode())

files={
 'ranor.pdf':('strata56','1720c8257a73126d126442ea121cd4c2b46d54fa470b7b5dd8ad40a5d28c5d4b',[1,5,7,10,11,12,13,14,22,23,24,25,29,30,32,33,34,35,36,37,51,53,54,55]),
 'chan.pdf':('bary57','39d309d1a322df80f5706c51c1926af606465a82f92dd30654c87e9e45e876df',[1,*range(20,38),76,77,*range(81,106)]),
 'moine.pdf':('bary57','8ce5edd75cd432728b8a6e0abc21269858b5b6b47eef1c975a60163ecaeb93e2',[1,2,4,5,6,10]),
 'irondro.pdf':('bary57','38ec52c418797d62944953ddacddac58f18ec5ec3944a8639dae70c02f2df945',list(range(82,92))),
 'MG.zip':('strata56','bcfa8a9f13f9f1f35a5202e0c4d3e72942ba8857a793c95dc21c22d3146f332e',[])}
def audit():
    import fitz
    sources,pages,docs=[],[],{}
    for name,(folder,digest,numbers) in files.items():
        f=d.parent/folder/name
        b=f.read_bytes()
        assert sha(b)==digest,name
        sources.append(dict(key=name,url=f.with_suffix(f.suffix+'.url').read_text().strip(),bytes=len(b),sha256=digest))
        if not numbers:continue
        m=docs[name[:-4]]=fitz.open(f)
        for n in numbers:
            p=m[n-1]
            pages.append(dict(key=name+'-'+str(n),source=name,page=n,text_sha256=sha(norm(p.get_text()).encode()),
                gray72_sha256=sha(p.get_pixmap(colorspace=fitz.csGRAY,alpha=False).samples)))
    table('sources',sources)
    table('pages',pages)
    return docs
def check_region(docs,name,page,x,y,r=12):
    import fitz
    p=docs[name][page-1]
    return sha(p.get_pixmap(matrix=fitz.Matrix(3,3),colorspace=fitz.csGRAY,
                           clip=fitz.Rect(x-r,y-r,x+r,y+r)).samples)
def district(docs):
    # Anchor the old and redrafted plans separately. Never transform mine marks to lat/lon.
    vec=docs['irondro'][83].get_drawings()
    def center(index):
        r=vec[index]['rect']
        return round((r.x0+r.x1)/2,2),round((r.y0+r.y1)/2,2)
    scale=round(vec[72]['rect'].width,3)
    assert scale==44.498
    # Plate 2 in 2020. Morarano is a raster star on the old map, so retain the label conflict.
    mines=[]
    for key,name,mark,evidence,pages,note in [
     ('A2','Ambodibonary',36,'Visited 2018','28 30 31 32','No work seen on the 2018 visit. The 2003 text also uses Ambodibonara. Its section shows MGBe and describes blasting. The exact A2 face remains unlocated.'),
     ('B1','Ambodibakoly',32,'Literature','21 24 25 26 27 34','Work reported but no visit by Pardieu. Chan Peng places the mine about 600 m SW of its village, along nearly 300 m of hillside. The 2003 and 2020 stars disagree. B1 cannot be tied to Akly2.'),
     ('MAC','Ambatomaneno',40,'Visited 2019','28 29','The first of three veins was worked. Collapse and water interrupted mining during the earlier mission. The 2019 visit found 18 miners working an open pit with a bulldozer and hand tools.'),
     ('MA','Mangabe',None,'Section only','28 29 30','Ambatomaneno II, reported about 50 m north of Ambatomaneno. Work was halted during the earlier visit. The MABe section is separate from the MAC5 lens.'),
     ('AV','Ambodivandrika',30,'Visited 2019','21','No visit by Chan Peng. In 2019 miners used hand tools in weathered mica-rich rock. Phenakite associated, alexandrite reported.'),
     ('VO','Vonga',38,'Visited 2018','','No activity seen on the visit. Longer term operating status unknown.'),
     ('AN','Ankazomanitra',34,'Visited 2019','','Prospecting west of two southern pits. Production unconfirmed.'),
     ('SA','Sanapatrana',22,'Visited 2019','28','Mining reported during the earlier mission, hampered by collapse. Dormant open pit by the later visit. More than seven tonnes since 1984 is reported history without a production ledger.'),
     ('SU','Mine of Suzannah',24,'Inherited mark','','Black star labelled in the 2020 map. No assignment of a particular section or operating status.'),
     ('MO','Morarano',None,'Disputed label','21 22 24','The large star next to this name in 2020 is no. 1 in 2003. The original key names Ambodibakoly for no. 1 and Morarano for no. 4, about 2 km south in the text.'),
     ('AK','Ankeba',None,'Plan only','21 23','Also called Antsalohy. Reported working during the mission, about 1.5 km west of Ambodibakoly. No assignment to an unlabelled star in 2020.'),
     ('CO','Kianjavato',53,'Visited 2018','','Corundum symbol east of the village. Distinct from the emerald samples and the GeoNames settlement reference.')]:
        x,y=center(mark) if mark else ('','')
        mines.append(dict(key=key,country='MG',name=name,commodity='Corundum'if key=='CO'else'Emerald',basis=evidence,
              doc2020='84' if key not in ('AK','MA') else '',drawing=mark or '',x_pt=x,y_pt=y,chan_pages=pages,note=note,
              region_sha256=check_region(docs,'irondro',84,x,y) if mark else ''))
    table('mines',mines)
    # 2003 Fig II-2, rotated to upright (0 degrees in the underlying PDF).
    old=docs['chan'][21]
    old.set_rotation(0)
    stars=[]
    for n,key,x,y in [(1,'B1',260,267),(2,'AV',235,264),(3,'AK',247,271),(4,'MO',266,284)]:
        stars.append(dict(key=key,number=n,x_pt=x,y_pt=y,page=22,section='B-1 p. 5, Fig. II-2 p. 6',
            region_sha256=check_region(docs,'chan',22,x,y)))
    table('stars',stars)
    geo=[s.split('\t')for s in zipfile.ZipFile(d.parent/'strata56/MG.zip').read('MG.txt').decode().splitlines()]
    controls=[]
    for name,i in [('Manakana',20),('Kianjavato',18),('Irondro',16),('Morafeno',58)]:
        v,=[v for v in geo if v[2]==name and v[7]=='PPL' and v[11]=='23209'and abs(float(v[4])+21.366)<.14 and abs(float(v[5])-47.87)<.2]
        x,y=center(i)
        controls.append(dict(key=v[0],name=name,lat=v[4],lon=v[5],district=v[11],drawing=i,x_pt=x,y_pt=y,row_sha256=sha('\t'.join(v).encode())))
    table('controls',controls)
def compare(controls):
    out=[]
    for a,b in combinations(controls,2):
        y,x,v,u=[math.radians(float(t[k]))for t in (a,b)for k in ('lat','lon')]
        great=12742.0176*math.asin(math.sqrt(math.sin((y-v)/2)**2+math.cos(y)*math.cos(v)*math.sin((x-u)/2)**2))
        dist=math.hypot(float(a['x_pt'])-float(b['x_pt']),float(a['y_pt'])-float(b['y_pt']))/44.498
        out.append(dict(key=a['key']+'-'+b['key'],village1=a['name'],village2=b['name'],scale_pt_per_km=44.498,
                        page_km=f'{dist:.2f}',globe_km=f'{great:.2f}',ratio=f'{great/dist:.2f}'))
    return out
def quarry(docs):
    marks=[]
    for key,x,y,material in [
        ('A21',354,232,'Upper right lens on plan'),('A22',296,278,'Middle lens on plan'),
        ('A23',193,346,'Lower left lens on plan'),('A24',297,410,'Country rock by gallery'),
        ('B11',270,590,'Lower lens near base'),('B12',257,568,'Lower lens by gallery'),
        ('B13',259,467,'Lower lens near its top'),('B14',187,174,'Separate high lens')]:
        n=29 if key.startswith('A') else 30
        marks.append(dict(key=key,quarry=key[:2],material=material,page=n,view='Plan'if n==29 else'Face elevation',
            x_pt=x,y_pt=y,region_sha256=check_region(docs,'ranor',n,x,y,20)))
    table('samples',marks)
    spectra=[]
    for j,(n,slide,minute,material,context,issue) in enumerate([
      (13,'A23a','15 19:05','Brown phlogopite / biotite','Country gneiss','A23 is a lens mark. The slide suffix and gneiss description leave the sampled contact uncertain.'),
      (16,'A24','16 09:34','Brown phlogopite / biotite','Ambodibonary schist','A24 is the country rock in the sampling list. The quarry agrees, the lithology conflicts.'),
      (19,'B13','16 09:40','Green phlogopite / biotite','Ambodibakoly schist and gneiss','The appendix and printed slide agree on B. The petrography describes mostly brown mica here.'),
      (14,'A23a','15 19:09','Blue-green tremolite / ferroactinolite','Ambodibakoly schist in the appendix, gneiss also in the caption','The spectrum reads A23a, while the list points to B. Both amphiboles occur in gneiss. Keep the link disputed.'),
      (15,'A24','15 19:11','Green ferroactinolite / tremolite','Ambodibonary schist','A24 is the country rock in the sampling list. Both amphiboles occur in gneiss.'),
      (17,'B12','16 09:36','Calcite','Ambodibakoly schist','Quarry and reported rock type agree.'),
      (10,'A21a','16 09:58','Calcite','Ambodibonary schist','Logarithmic spectrum. Keep the a suffix. No element concentrations recovered.')]):
        npage=33+j//2
        spectra.append(dict(key='F'+str(n),panel=j+1,slide=slide,sample_prefix=slide[:3],local_stamp='1993-11-'+minute,
            mineral=material,listed=context,limit=issue,page=npage,
            panel_sha256=check_region(docs,'ranor',npage,276,[188,606,184,583,174,563,190][j],247)))
    table('spectra',spectra)
def optical():
    rows=[]
    for j,(family,mag,note) in enumerate([
      ('I',25,'Negative crystal, two liquids and gas. Linear neighbours have uncertain timing.'),
      ('',25,'Negative crystal and solid with either two liquids or liquid and gas.'),
      ('I / III',25,'Single visible fluid phase, liquid or gas. Isolated I and a cluster labelled primary III.'),
      ('III',25,'Several phases and small bubbles. Liquid and gas alternatives remain open.'),
      ('II / III',25,'Flat cavities, multiple possible two- and three-phase fills.'),
      ('III',65,'Solids restrict a bubble in a multiphase cavity.'),
      ('III',65,'Rounded outline, grouped with f and h.'),('III',65,'Rounded outline, grouped with f and g.'),
      ('IV',25,'Aligned tubes and a healed feature with opaque minerals.'),
      ('IV',65,'Some cavities contain solid aggregates.'),
      ('V',65,'Curved arrays with varied phases.'),('V',10,'Healed fractures.'),('V',10,'Healed fractures.'),
      ('',65,'Flat multiphase cavities with dendritic features.'),('',65,'Fine veil around fractures.')]):
        rows.append(dict(key=chr(j+97),host='Emerald',scope='Cario pair, permit only',family=family,magnification=mag,
            timing={'I':'Primary','II':'Primary','V':'Secondary','':'Unassigned'}.get(family,'Primary or pseudosecondary possible'),
            detail=note,page=53+j//6,position=['top','middle','bottom'][j%6//2]+(' right'if j%2 else' left')))
    return rows
def growth():
    return [dict(key='G'+str(j+1),place=k,source=f+'.pdf',page=n,locator=loc,earlier=a,later=b,basis=c,limit=e)
       for j,(k,f,n,loc,a,b,c,e)in enumerate([
        ('A2','ranor',10,'II.1.2','Biotite','Chloritic alteration','Alteration of mica in Ambodibonary schist.','No dated relation to emerald. At B the same author describes less chloritisation and also says chlorite is absent.'),
        ('A2','ranor',10,'II.1.2','Plagioclase','Sericitisation','Altered feldspar in the same schist.','Order relative to alteration of the mica is unknown.'),
        ('District','ranor',10,'II.1.1','Gneiss or schist','Crosscutting quartzite','Crosscutting geometry and wall-rock alteration at contacts.','A rock relation. Relative order of mineralisation and cutting remains unresolved.'),
        ('MO','chan',24,'Morarano','Metabasite','Pegmatite veinlet','The veinlet cuts the metabasite.','Miners report good emerald nearby. Proximity alone gives no emerald age.'),
        ('A2','chan',30,'Ambodibonara','First foliation','Second folding and shearing','Refolded fabric in the MG section area.','A deformation sequence, independent of the 1993 sampling marks.'),
        ('District','moine',5,'§3.2','Hornblende','Phlogopite replacement','The authors distinguish replacement from interstitial growth.','Only the replacement textures constrain this order.'),
        ('District','moine',5,'§3.2','Cummingtonite-bearing rock','Talc schist','The authors interpret a rock transformation.','No unique sample or date.'),
        ('Permit','ranor',25,'III.3 & Appendix VI k–m','Emerald host','Secondary trails','Type V follows fractures through existing emerald.','Only permit provenance. Types III and IV remain ambiguous.')])]
def profiles(docs):
    t=norm(docs['irondro'][88].get_text())
    rows=[]
    tokens=t.rsplit('Min.–Max. Average Median ',1)[1].split(' a Three')[0].replace('Total alkalis','Total_alkalis').split()
    while tokens:
        name=tokens.pop(0)
        unit='ratio' if '/'in name else 'ppm'
        if tokens[0]=='(wt.%)'or tokens[0]=='(wt.%)b':tokens.pop(0);unit='wt%'
        row=dict(key=name.replace('/','-').replace('_','-'),analyte=name.replace('_',' '),unit=unit,page=89)
        for k in ('AV','MAC'):
            lo,hi=tokens.pop(0).split('–')
            mean,median=tokens.pop(0),tokens.pop(0)
            assert all(float(lo)<=float(x)<=float(hi)for x in (mean,median))
            for label,z in zip(['min','max','mean','median'],[lo,hi,mean,median]):row[k+'_'+label]=z
        row['separation']='AV higher'if float(row['AV_min'])>float(row['MAC_max']) else 'MAC higher'if float(row['MAC_min'])>float(row['AV_max']) else 'Overlap'
        rows.append(row)
    assert len(rows)==18
    table('profiles',rows)
def thermal(docs):
    # Read the troublesome min/max headings verbatim. Never treat them as paired measurements.
    t=lambda n:norm(docs['chan'][n-1].get_text())
    v=t(96).split('ThCO2max ')[1].split(' Tableau V-2')[0].replace(',','.').split()
    assert len(v)==20
    bounds=[]
    for i in range(0,len(v),5):
        label,a,b,c,e=v[i:i+5]
        assert float(a)>float(b) and float(c)<float(e)
        bounds.append(dict(key='MBe'if label=='Mbe'else label,printed=label,TfCO2min=a,TfCO2max=b,
             ThCO2min=c,ThCO2max=e,ordered_low=b,ordered_high=a,page=96))
    table('bounds',bounds)
    raw=t(97).split('ThCO2(°C) ')[1].split(' Tableau V-3')[0].replace(',','.').split()
    model=t(97).split('(%CH4) ')[1].split(' Tableau V-4')[0].replace(',','.').split()
    pairs=[]
    def pair(k,family,page,loc,f,h,z):
        pairs.append(dict(key='T'+str(len(pairs)+1),fluid=k,phase=family,page=page,locator=loc,
            TfCO2_C=f,ThCO2_C=h,CH4_percent_estimate=z if z!='incohérent'else '',
            interpretation='Incompatible with binary diagram'if z=='incohérent'else 'Diagram estimate only'))
    for sample,n in [('MABe',3),('MGBe',3),('Mbe',2)]:
        assert raw.pop(0)==model.pop(0)==sample
        for i in range(n):
            f,h=raw[:2]
            assert [f,h]==model[:2]
            pair(('MBe' if sample=='Mbe'else sample)+'-P','Carbonic',97,'V-3 and V-4 · '+sample+' row '+str(i+1),f,h,model[2])
            del raw[:2],model[:3]
    assert not raw and not model
    assert '-57.6; -57.5; -57.4°C et ThCO2 = 24.1; 20.2; 20.5°C' in t(89) and '6; 8; 7 %'in t(89)
    for i,(f,h,z) in enumerate(zip(['-57.6','-57.5','-57.4'],['24.1','20.2','20.5'],['6','8','7'])):
        pair('MAC5-LC','Mixed',89,'V-4-2-1 · pair '+str(i+1),f,h,z)
    assert all(s in t(94)for s in ['-57.3°C','21.1°C','4.2 %'])
    pair('MAC5-C','Carbonic',94,'V-4-2-2 · outlier','-57.3','21.1','4.2')
    table('pairs',pairs)
    for page,needles in {
        81:['MS1, MAC5, MBe','MABe, MGBe','Akly2'],85:['7 - 10 % eq NaCl','180 à 420°C'],
        90:['4.5 à 6% éq NaCl','0.02 à 0.44'],91:['311 et 350°C'],95:['0 et 7.3% NaCl','100 à 350°C'],
        99:['9.5 à 13.8°C'],101:['0 à 4.4 %eq NaCl','+77 à +311°C','aucune mesure'],
        102:["5%eq NaCl",'100 à 370°C'],104:['6,3 à 8,8%','0 à 4,4','0 à 7,3']}.items():
        assert all(s in t(page)for s in needles),(page,needles)
def fluids(bounds):
    rocks=[dict(key=k,place=s,rock=r,section=f,detail=x) for k,s,r,f,x in [
      ('MS1','','Gneiss',0,'Morafeno region only. No working assigned.'),
      ('MAC5','MAC','Smoky quartz lens',29,'Fig. II-6 and p. 12 distinguish the lens from the nearby MAC Be mark.'),
      ('MABe','MA','Beryl phlogopitite',30,'Fig. II-7 labels MA Be. Page 13 connects MABe to Mangabe.'),
      ('MBe','','Beryl phlogopitite',0,'Morafeno region only. No petrographic study per p. 65. Keep MBe apart from MABe.'),
      ('MGBe','A2','Hornblende and beryl phlogopitite',32,'Fig. II-9 labels MGBe at Ambodibonara. Compare the 1993 Ambodibonary name only.'),
      ('Akly2','B1','Hornblende and beryl phlogopitite',26,'Fig. II-4 and p. 18 identify the section despite the Ambatobakoly spelling. The 1993 B1 face is unlinked.')]]
    # Table V-5. Name-level district links above cannot transport fluid data to earlier slides.
    rows=[]
    def add(k,host,phase,n,loc,note,pressure='',primary=False):
        rows.append(dict(key=k,sample=k.split('-')[0],host=host,phase=phase,
          timing='Primary'if primary else'Pseudosecondary',page=n,locator=loc,limit=note,P_kbar_if_500C=pressure))
    for b in bounds:
        k=b['key']
        P,S={'MBe':('1.7–2','≈2'),'MABe':('1.8–2','≈1.5'),'MGBe':('1.4–2','1.6–2'),'Akly2':('2–2.4','2.5–3')}[k]
        add(k+'-P','Beryl','Carbonic',96,'V-2 · '+b['printed'],'The printed melting columns run backwards. The unusual low values in V-3 sit outside these bounds.' if k!='Akly2'else'The melting columns run backwards. This is a distinct range from the later trails.',P,True)
        add(k+'-S','Beryl','Carbonic',99,'V-4-3-2',
            'This sample has its own lower CO₂ homogenisation range.'if k=='Akly2'else
            'Three exceptional pairs are discussed as a group. Possible nitrogen or measurement drift remains unconfirmed.'if k=='MABe'else
            'The common 20–28 °C interval describes most observations across samples. No individual range assigned.',S)
    add('MS1-C','Quartz','Carbonic',85,'V-4-1','CO₂ melting near −56.6 °C. The authors infer nearly pure CO₂.','1.5–1.9')
    add('MS1-L','Quartz','Aqueous',85,'V-4-1','The summary and prose disagree. Possible KCl. No reconciliation or averaging.')
    add('MAC5-LC','Quartz','Mixed',90,'V-4-2-1','Clathrate-based estimate. Some melting values exceed the pure CO₂ reference. Frequent decrepitation complicates total homogenisation.')
    add('MAC5-C','Quartz','Carbonic',94,'V-4-2-2','Near-pure CO₂ inferred for most. One anomalous pair modelled separately.','2.5–2.8')
    add('MAC5-L','Quartz','Aqueous',95,'V-4-2-3','Most cavities show one phase. Only a few two-phase inclusions could be measured.')
    add('MGBe-L','Beryl','Aqueous',101,'V-4-3-3','Only this beryl sample yielded aqueous observations. Small cavities lost clarity on cooling. The published salinity is preserved as reported.')
    add('Akly2-L','Quartz','Aqueous',101,'V-4-4','Single phase. No thermal measurements. Salinity unknown.')
    add('MABe-L','Quartz','Aqueous',102,'V-4-4','The author explicitly reports no low-temperature measurements. The suggested salinity is an analogy.')
    data=[]
    def row(k,n,loc,what,a,b='',unit='°C',basis='Observed'):
        data.append(dict(key='R'+str(len(data)+1),fluid=k,page=n,locator=loc,quantity=what,first=a,last=b,unit=unit,basis=basis))
    for b in bounds:
        k=b['key']+'-P'
        row(k,96,'V-2','CO₂ melting',b['ordered_low'],b['ordered_high'])
        row(k,96,'V-2','CO₂ homogenisation',b['ThCO2min'],b['ThCO2max'])
    for k,n,loc,values in [
      ('Akly2-S',99,'V-4-3-2',[('CO₂ homogenisation',9.5,13.8)]),
      ('MABe-S',99,'V-4-3-2 · three exceptions',[('CO₂ melting',-57.3,-57.2),('CO₂ homogenisation',27.1,28)]),
      ('MS1-C',85,'V-4-1',[('CO₂ melting', '≈−56.6 ± 0.2'),('CO₂ homogenisation',24,30)]),
      ('MS1-L',85,'V-4-1',[('Eutectic',-23,-19),('Final ice melting',-5.3,-3.5),('Homogenisation',180,420)]),
      ('MAC5-LC',89,'V-4-2-1',[('CO₂ melting, main',-57.2,-55.2)]),
      ('MAC5-LC',90,'V-4-2-1',[('Clathrate melting',7,7.6),('CO₂ homogenisation',15.1,31)]),
      ('MAC5-LC',91,'V-4-2-1',[('Total homogenisation ±10 °C',311,350)]),
      ('MAC5-C',93,'V-4-2-2',[('CO₂ melting, main',-56.9,-56.1)]),
      ('MAC5-C',94,'V-4-2-2',[('CO₂ homogenisation',4.6,23.2)]),
      ('MAC5-L',95,'V-4-2-3',[('Eutectic','≈−21'),('Ice melting',-4.6,0),('Total homogenisation',100,350)]),
      ('MGBe-L',101,'V-4-3-3',[('Eutectic','≈−20.8'),('Ice melting',-1.6,-0.4),('Total homogenisation',77,311)]),
      ('MABe-L',102,'V-4-4',[('Homogenisation',100,370)])]:
        for item in values:row(k,n,loc,*item)
    for k,n,loc,a,b in [('MS1-L',85,'V-4-1',7,10),('MS1-L',104,'V-5',6.3,8.8),('MAC5-LC',90,'V-4-2-1',4.5,6),
                       ('MAC5-L',95,'V-4-2-3',0,7.3),('MGBe-L',101,'V-4-3-3',0,4.4),('MABe-L',102,'V-4-4','≈5','')]:
        row(k,n,loc,'Salinity',a,b,'wt% NaCl eq','Analogy' if k=='MABe-L'else'Author estimate')
    row('MAC5-LC',90,'V-4-2-1','XCO₂',0.02,0.44,'mole fraction','Calculated')
    row('MAC5-LC',104,'V-5 prose','XCO₂',0.01,0.45,'mole fraction','Summary')
    return rocks,rows,data
def aliases():
    """Pardieu identifies two names. These are two source rows, not two surveyed mines."""
    from pyproj import Geod
    rows=[]
    for r in ref('Kian-sites'):
        if r['key']not in ('MA015GEM','MA021GEM'):continue
        assert r['place_note']=='populated place'and r['disc_p']==r['pro_p']=='1'
        rows.append(dict(key=r['key'],name=r['name'].split(': ')[-1].split(' - ')[-1],row=r['row'],
            group=r['group'],lat=r['lat'],lon=r['lon'],position=r['place_note'],discovery=r['discovery'],
            production=r['production'],precision='Disputed',source='irondro.pdf',page=82,working='B1'))
    assert [v['name']for v in rows]==['Ankadilalana','Ambodibakoly']
    metres=Geod(ellps='WGS84').inv(*(float(v[k])for v in rows for k in ('lon','lat')))[2]
    for v in rows:v['pair_km']=f'{metres/1000:.2f}'
    assert rows[0]['pair_km']=='216.19'
    return rows
def build(original):
    if original:
        docs=audit()
        district(docs)
        quarry(docs)
        assert 'Ankadilalana mine (known today as Ambodibakoly)'in norm(docs['irondro'][81].get_text())
        profiles(docs)
        thermal(docs)
    table('aliases',aliases())
    keys='aliases sources pages mines stars controls samples spectra profiles bounds pairs'.split()
    out={k:read(k)for k in keys}
    for k,v in zip(['rocks','fluids','readings','checks','growth','optical'],
      [*fluids(out['bounds']),compare(out['controls']),growth(),optical()]):
        table(k,v)
        out[k]=read(k)
    for k,v in out.items():
        assert len(v)==len({t['key']for t in v}),k
    assert len(out['mines'])==12 and len(out['spectra'])==7 and len({t['sample_prefix']for t in out['spectra']})==5
    assert len(out['pairs'])==12 and len(out['fluids'])==16 and len(out['checks'])==6
    for v in out.values():
        for t in v:
            for field in list(t):
                if field.endswith('_sha256'):del t[field]
    put('.json',(pack(out)+'\n').encode())
    print({k:len(v)for k,v in out.items()})
def second():
    """Replay table rows in Poppler's layout order rather than PyMuPDF's stream order."""
    import subprocess
    def page(name,n):
        b=subprocess.check_output(['pdftotext','-q','-layout','-f',str(n),'-l',str(n),'-enc','UTF-8',str(d/name),'-'])
        return [norm(line)for line in b.decode().splitlines()if line.strip()]
    bounds=page('chan.pdf',96)
    for v in read('bounds'):
        line=' '.join(v[k]for k in ['printed','TfCO2min','TfCO2max','ThCO2min','ThCO2max']).replace('.',',')
        assert bounds.count(line)==1,line
    pairs=page('chan.pdf',97)
    for v in read('pairs')[:8]:
        line=(v['TfCO2_C']+' '+v['ThCO2_C']).replace('.',',')
        if v['locator'].endswith('row 1'):line=v['fluid'][:-2].replace('MBe','Mbe')+' '+line
        assert pairs.count(line)==1 and pairs.count(line+' '+(v['CH4_percent_estimate']or'incohérent'))==1,line
    elements=page('irondro.pdf',89)
    for v in read('profiles'):
        line=v['analyte']+(' (wt.%)' if v['unit']=='wt%'else '')+('b' if v['key']=='Total-alkalis'else '')
        for k in ['AV','MAC']:
            line+=' '+v[k+'_min']+'–'+v[k+'_max']+' '+v[k+'_mean']+' '+v[k+'_median']
        assert elements.count(line)==1,line
    print('Poppler verified V-2, V-3, V-4 and Table I')
def verify(data,rows,manifest,original):
    build(original)
    assert manifest['bary_audits']=={f.name:sha(f.read_bytes())for f in root.glob('Vugg-Bary*')if f.suffix in ('.csv','.json')}
if __name__=='__main__':
    assert '--write'not in sys.argv or '--sources'in sys.argv
    build('--sources'in sys.argv)
    if '--second'in sys.argv:second()
