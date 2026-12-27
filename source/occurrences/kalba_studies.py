"""Transcriptions from the printed Russian editions. Do not expand grouped observations into spots."""
from kalba import cite,page,OLD,file,sha,pack
from collections import Counter
import re
K='naumov.pdf'
A='ashaly.pdf'
Z='z2.pdf'
B='284359.pdf'
S='219351.pdf'
def workings():
    # p. 250 of the CPR retains the Soviet exploration periods as separate columns.
    for i,(site,f,p,locator,year,body,evidence)in enumerate([
       (1,OLD,80,'p. 224 §1.5.1','1985','Orebodies 1 and 3','The report dates regular production to 1985 and describes open-pit extraction from these bodies.'),
       (1,OLD,71,'p. 215 · type A','2011 report','Orebody 4','Stratiform gold-bearing sulphides mined by open pit. No individual pit outline in the licence table.'),
       (1,OLD,71,'p. 215 · exploration','1980–83','Oxide ore','Oxide discovery followed by limited core drilling in 1984–87.'),
       (1,S,81,'2025 impact report · timing','2025 proposal','Existing mining allotment','A proposed 25-year period depends on approvals. The filing gives a lower elevation of −500 m.'),
       (2,OLD,99,'p. 243 §2.1.1','1968','Zherek','Discovery. Oxide investigation reported complete by 1978, followed by AltaiZoloto work.'),
       (2,OLD,106,'p. 250 · below Table 2.2','1976–85','Levels +265 and +245','Development in the oxidized zone at 20 and 40 m. A deeper shaft tested primary ore. The report questions access.'),
       (2,OLD,106,'p. 250 §2.3.2','2009 visit','Zherek','The consultants saw no mining or further exploration at their visit. Compare the 2024 account before assigning continuous production.'),
       (2,Z,5,'§1 · initial information','2003–08','Oxidized gold ore','Mining described as active in this period and declining by 2013. No claim of activity every day or year.'),
       (2,Z,5,'§1 · initial information','2013','Allotment 37Д-ТПИ','8 February 2013. Compare contract 203 of 27 July 1998. The years of separate documents do not establish a boundary change date.'),
       (2,Z,5,'§1 · initial information','2023','Zherek','Mining reported to have resumed. Check annual returns before assigning output.'),
       (3,OLD,127,'p. 271 · history','1902','Balazhal','Workings down to the water table.'),
       (3,OLD,127,'p. 271 · history','1931–53','Balazhal','Reported gold recovery of 2.265 t brought the cumulative total to 2.7 t. Do not add those figures.'),
       (3,OLD,127,'p. 271 §3.2.2.2','2011 report','Vein field','About 40 veins in a quartz stockwork. A vein count is not a count of mines.'),
       (3,OLD,128,'p. 272 §3.4.1','1991','Soviet feasibility study','The report describes an earlier assessment. Locate the original and its economic assumptions.'),
       (3,B,9,'Below Table 3','Plan','Proposed production','2,593.7 thousand tonnes of balance ore and 595.4 thousand tonnes outside that category. The published 3,189.1 thousand tonnes is a projection.'),
       (4,'219260.pdf',9,'Subsoil boundary','Plan','Primary ore','The project identifies primary ore for development. An exploration core does not demonstrate operating status.'),
       (20738,'170127.pdf',9,'Above Table 1.1','Plan','Koksu · east and west','A stream divides the two pit fields. The western field has three blocks. The submitted boundary and stated area conflict.'),
       (20765,'169957.pdf',41,'Land description','Plan','Aksai','Parcel 06-095-033-015 covers 1,730.4 ha. The plan separately discusses 1,417.51 ha. Do not equate the plotted area with one pit.'),
       (23651,'208090.pdf',13,'Table 1.2','2025 plan','Stepok','Four corners of the subsoil area, stated 5.518 km². Compare the broader coordinates in Table 1.1 on the preceding page.'),
       (24373,'220644.pdf',14,'Deposit centre','2025 plan','Tellur','This deposit centre lies inside the outline of 24373. The plan attached to 25569 contradicts the coordinate list in that hearing.'),
       ],1):
        yield dict(id='W'+str(i),outline='B'+str(site),year=year,body=body,note=evidence,**cite(f,p,locator))
def development():
    data=[
    ('Trenching','m³','970','Not Done',''),
    ('Exploration shafts','m','169.5','122.8',''),
    ('Cross-cuts +265, +245','m','1,471.4','2382.0',''),
    ('Strike drives','m','1,513.9','',''),
    ('Total horizontal development','m','2,985.3','2382.0',''),
    ('Core drilling','m','22,018.5','3846.3','3134'),
    ('Trench samples','count','3,591','5200',''),
    ('Core samples','count','7,659','850','2257'),
    ('Grab samples','count','3,263','930',''),
    ('Composite samples','count','142','45',''),
    ('Spectral analyses Au','count','14,513','6980',''),
    ('Spectral analyses · 12–17 elements','count','14,513','6980',''),
    ('AAS','count','','','2257'),
    ('Fire assay Au','count','6,458','3350','125'),
    ('Fire assay Ag','count','308','Composite Only',''),
    ('As chemical analysis','count','142','45',''),
    ('Geotechnical tests','count','32','15','21'),
    ('Metallurgical samples','count','2','1','3'),
    ('Water sampling and analysis','count','','10','5'),
    ('Internal control','count','379','1048','1461'),
    ('External control','count','373','949','948')]
    for i,(what,unit,*values)in enumerate(data,1):
        for c,(v,year)in enumerate(zip(values,['1976–78','1979–85','2005–08']),1):
            if v:assert v in page(OLD,106),v
            yield dict(id=f'D{i}-{c}',field=what,unit=unit,period=year,printed=v,
              numeric=v.replace(',','')if v and v[0].isdigit()else '',
              note=('Water sampling counts only. No fluid-inclusion chemistry.'if i==19 else 'Reported totals can overlap component rows.'if i in (3,4,5)else '')+
                   (' Empty printed cell. No zero imputed.'if not v else ''),
              **cite(OLD,106,f'CPR · p. 250 Table 2.2 · row {i}, period column {c}'))
def isotopes():
    rows=[('Suzdal','Su-30','–0.9','Quartz and stibnite in carbonaceous shale'),
          ('Suzdal','Su-149','0.7','Breccia with stibnite cement and native antimony'),
          ('Suzdal','Su-161','0.2','Silicified breccia with stibnite'),
          ('Bakyrchik','Бк-6','–0.7','Quartz and stibnite veinlet'),
          ('Dalny I','Вк-4','–3.8','Quartz and stibnite with sparse pyrite and arsenopyrite'),
          ('Zhanan','Zn-11/1','2.5','Massive stibnite with antimony oxides'),
          ('Zherek','Je-70','0.2','Quartz and stibnite with antimony oxides in altered plagiogranite')]
    txt=page(K,13).split('Таблица 3.')[1].split('Примечание')[0]
    for i,(where,label,value,rock)in enumerate(rows,1):
        assert txt.split(label+' ')[1].split(' '+str(i+1)+' ')[0].rstrip().endswith(value)
        yield dict(id='S'+str(i),place=where,sample=label,rock=rock,phase='Stibnite',delta34S_permil=value.replace('–','-'),
                   note='Mineral sulfur isotope value. The paper names analysts in the table footnote. No fluid aliquot linked.',
                   **cite(K,13,f'Kovalev et al. · p. 1490 Table 3 · row {i}'))
def order():
    for i,(where,earlier,later,mode,f,p,at)in enumerate([
     ('Suzdal','Pyrite and arsenopyrite association','Gold and multiple sulfides','Reported succession',K,12,'p. 1489 · sericite dating paragraph'),
     ('Suzdal','Gold and multiple sulfides','Stibnite association','Reported succession',K,12,'p. 1489 · sericite dating paragraph'),
     ('Suzdal','Sulfidized clasts','Stibnite cement with native antimony','Cementation',K,13,'p. 1490 Table 3 · Su-149'),
     ('Regional antimony textures','Early sulfides and gold','Superimposed stibnite mineralization','Corrosion and replacement',K,10,'p. 1487 opening paragraph'),
     ('Regional antimony textures','Cubic pyrite','Gold, stibnite and berthierite on crystals','Surface deposition',K,11,'p. 1488 Fig. 5A'),
     ('Regional antimony textures','Pyrrhotite','Enclosure in stibnite','Relict',K,11,'p. 1488 Fig. 5В'),
     ('Regional antimony textures','Pyrrhotite and arsenopyrite crystals','Berthierite matrix','Enclosure',K,11,'p. 1488 Fig. 5Г'),
     ('Regional antimony textures','High-fineness gold','Breithauptite on gold','Surface deposition',K,11,'p. 1488 Fig. 5Д'),
     ('Regional antimony textures','High-fineness gold','Prismatic stibnite','Overgrowth',K,11,'p. 1488 Fig. 5Е'),
     ('Regional antimony textures','High-fineness gold','Ullmannite aggregate','Overgrowth',K,11,'p. 1488 Fig. 5Ж–З'),
     ('Balazhal','Beresite alteration and disseminated veinlet ore','Main quartz vein development','Three-stage model',B,27,'p. 27 · citing Bespaev et al. 1996'),
     ('Balazhal','Main quartz vein development','Late quartz veins and quartz with carbonate','Three-stage model',B,27,'p. 27 · citing Bespaev et al. 1996'),
     ('Southern Ashaly','Sedimentary Py-Iа and Py-Iб','Metamorphic Py-Iв','Authors’ stage model',A,17,'p. 73 · stages I–II'),
     ('Southern Ashaly','Porous aggregate Py-Iв','Euhedral Py-IIа and Py-IIб','Overgrowth',A,17,'p. 73 · stage II'),
     ('Southern Ashaly','Porous aggregate Py-Iв','Acicular arsenopyrite Apy-I','Overgrowth',A,17,'p. 73 · stage II'),
     ('Southern Ashaly','Disseminated gold and sulfides','Low-sulfide gold quartz veins','Authors’ stage model',A,17,'p. 73 · stage II to V'),
     ('Southern Ashaly','Ore veins and intrusions','Reactivated faults with quartz-carbonate veinlets','Crosscutting',A,17,'pp. 73–74 · stage VI and Fig. 11f'),
    ],1):
        yield dict(id='G'+str(i),place=where,earlier=earlier,later=later,mode=mode,note=(
          'The figure caption concerns multiple deposits. No allocation to a specific shaft, sample or fluid group.'if where.startswith('Regional')else
          'Stages are a published interpretation. The mining plan cites a prior work.'if f==B else
          'Cyrillic generation suffixes retained. Stages V and VI have different age interpretations.'if f==A else
          'Relative association. Sericite dates cannot date each fluid inclusion.'),
          **cite(f,p,at))
def histograms():
    # Coordinates in PDF points, measured from the top left. The bar fill, not its stroke.
    import pdfplumber
    with pdfplumber.open(file(K))as doc:
        bars=[v for v in doc.pages[11].rects if v['fill'] and abs(v['width']-5.837)<.05
              and round(v['bottom'],2)in (232.60,427.75)]
    assert len(bars)==38
    for i,v in enumerate(sorted(bars,key=lambda z:(round(z['bottom']),z['x0'])),1):
        a=v['bottom']<300
        x=v['x0']
        left,width,scale=(143.89,12.288,5.79)if a else (143.82,17.458,24.64)
        col=int((x+v['width']/2-left)/width)
        slot=round((x-left-col*width)/5.83)
        where='Suzdal' if a else ['Dalny I','Zherek','Zhanan'][slot]
        stage='Gold and multiple sulfides'if a and v['non_stroking_color'][0]<.5 else 'Stibnite'
        n=round(v['height']/scale)
        assert abs(n-v['height']/scale)<.21
        panel='А'if a else 'Б'
        yield dict(id='H'+str(i),place=where,stage=stage,panel=panel,bin_c=160+10*col,estimated_count=n,
             x_pt=round(x,3),top_pt=round(v['top'],3),height_pt=round(v['height'],3),pt_per_count=scale,
             note='Quartz inclusions · apparent frequency read from a 10 °C bin. No individual temperature or salinity assigned.',
             **cite(K,12,'Kovalev et al. · p. 1489 Fig. 6'+panel+' · filled bar'))
def inclusions():
    text=page(A,9)
    cells=iter(text[text.index('77 300–260'):].split('Примечания:')[0].split())
    i=0
    for depth,n in [('77',2),('97',1),('105,7',2),('124',2),('137,5',2),('145,9',2),('158,8',2)]:
        assert next(cells)==depth
        for j in range(n):
            i+=1
            group=[next(cells)for _ in range(4)]
            assert group.count('–')==1 and '–'in group[1:3]
            method='Ice'if group[2]=='–'else 'CO₂ hydrate'
            for col,(field,v)in enumerate(zip(['Homogenization','Ice melting','CO₂ hydrate melting','Salinity'],group),2):
                z=[]if v=='–'else [float(x)for x in re.split('[–…]',v.replace(',','.'))]
                yield dict(id=f'T{i}-{col}',line=i,depth_m=depth.replace(',','.'),method=method,field=field,
                  unit='wt% NaCl equivalent'if col==5 else '°C',printed=v,low=min(z)if z else '',high=max(z)if z else '',
                  note='Hole 263 · quartz II–III · L2. '+('Printed dash. No value imputed.'if not z else
                    'Shared depth. No pairing of endpoints between columns or allocation to individual inclusions.'),
                  **cite(A,9,f'Greku et al. · p. 65 Table 1 · data line {i} column {col}'))
    assert next(cells,None)is None
def assays():
    for i,(pop,field,v,unit,method,p,at,note)in enumerate([
     ('Across FI types','CO₂','Dominant','','Raman',8,'gas phase','No molar fraction inferred by subtraction.'),
     ('Across FI types','N₂','≤21.8','mol%','Raman',8,'gas phase','Reported maximum. No evidence the maxima coexist.'),
     ('Across FI types','CH₄','≤3.2','mol%','Raman',8,'gas phase','Gas composition only. No dissolved concentration inferred.'),
     ('L1','Gas phase','20–80','vol%','Petrography',8,'types','Secondary mixed capture.'),
     ('L1','Salinity','4.9 → 3.9','wt% NaCl equivalent','Microthermometry',8,'mixed capture','Range as printed. The inclusions decrepitated during heating.'),
     ('L1','CO₂ density','0.5–0.87','g/cm³','Reported density',8,'mixed capture','No individual determinations.'),
     ('L2','Gas phase','10–20','vol%','Petrography',8,'aqueous inclusions','Primary and pseudosecondary inclusions.'),
     ('L2','Eutectic','−25 to −20','°C','Microthermometry',8,'eutectic','Only a few larger inclusions, 15–20 μm. See next page for interpretation.'),
     ('L2','Salt systems','NaCl–H₂O or NaCl–KCl–H₂O','','Interpretation',9,'opening paragraph','Inferred from eutectic temperatures. No quantified K or chloride.'),
     ('L2','Homogenization','338 → 126','°C','Microthermometry',8,'two-phase inclusions','Table 1 reaches 146 °C, not 126 °C.'),
     ('L2 · hydrate','Melting','9.4 → 4.1','°C','Microthermometry',9,'hydrate','Table 1 includes 10.0 °C at 124 m.'),
     ('L2 · hydrate','Salinity','9.1 → 1.4','wt% NaCl equivalent','Microthermometry',9,'hydrate','Table 1 spans 0.3–10.5 for these lines.'),
     ('L2 · ice','Melting','−4 to −0.4','°C','Microthermometry',9,'ice','Table 1 spans −4.4 to −0.1 °C.'),
     ('L2 · ice','Salinity','6.5 → 0.2','wt% NaCl equivalent','Microthermometry',9,'ice','Table 1 includes 6.7 at 145.9 m.'),
     ('L2','Homogenization','338 → 147','°C','Authors’ synthesis',9,'summary','Compare p. 64 and Table 1. No harmonization.'),
     ('L2','Salinity','10.5 → 0.3','wt% NaCl equivalent','Authors’ synthesis',9,'summary','Table 1 includes 0.2 at 158.8 m.'),
     ],1):
        yield dict(id='A'+str(i),population=pop,field=field,value=v,unit=unit,method=method,
          note=note,**cite(A,p,f'Greku et al. · p. {56+p} · '+at))

def archive():
    for i,(place,f,p,at,fact,next_step)in enumerate([
      ('Suzdal',K,12,'p. 1489 · paragraph below Fig. 6',
       'Estimated formation pressures 2.0–0.3 kbar for gold and multiple sulfides, 1.40–0.06 kbar for later antimony mineralization.',
       'Estimates by assemblage. Do not pair either endpoint with a temperature bin.'),
      ('Suzdal',K,12,'p. 1489 · Ar/Ar sericite',
       'Pyrite–arsenopyrite 281.9 ± 3.3 Ma, gold and multiple sulfides 248.1 ± 3.4 Ma, antimony 241.9 ± 2.7 Ma.',
       'Sericite ages constrain associations. Check the 248.3 reading in the conclusions.'),
      ('Suzdal',K,13,'p. 1490 · conclusion 3',
       'The authors distinguish 418–300 °C and 280–200 °C. Fig. 6A includes lower bins in both series.',
       'Obtain the analytical list before trimming tails or assigning the later low temperatures to a different population.'),
      ('Zherek',K,13,'pp. 1489–90 · paragraph across page turn',
       'Sericite in altered plagiogranite 286.7 ± 3.4 Ma and two disseminated ores 287.9 ± 2.8 and 282.5 ± 2.7 Ma.',
       'These constrain early mineralization. The stibnite histogram has no individual age tags.'),
      ('Southern Ashaly',A,4,'p. 60 · methods','Linkam THMSG-600, cryometry and thermometry.',
       'Seek the heating runs and calibration records, especially for the lowest homogenization temperature.'),
      ('Southern Ashaly',A,5,'p. 61 · methods','Ramanor U-1000 with 532 nm excitation.',
       'Seek spectra linked to inclusion types and depths. The gas maxima span different types.'),
      ('Southern Ashaly',A,8,'p. 64 Fig. 5','Sample 263-145. Compare the type L caption in panel c with the photo and text.',
       'Do not infer 145.9 m from the sample suffix. Verify with the core log.'),
      ('Southern Ashaly',A,17,'p. 73 Fig. 10 and stage V','The diagram compares L2 homogenization in quartz and hydrocarbon formation. Stage V is assigned about 284–276 Ma.',
       'Use Table 1 for quartz. Do not pool the two plotted series or attach ages to individual analyses.'),
      ('Southern Ashaly',A,17,'p. 73 · stage VI','Later hydrothermal event around 260–254 Ma.',
       'Keep later veinlets separate from the ore-stage inclusion evidence.'),
      ('Zherek','z1.pdf',11,'Impact report Table 1','Nine corners agree with the accompanying plan and the hearing.',
       'Both files arrive together. Seek the 1998 agreement and 2013 survey separately.'),
      ('Zherek',OLD,106,'CPR p. 250 · Table 2.2','1976–78, 1979–85 and 2005–08 exploration totals, with apparent gaps.',
       'Retrospective account. Trace original level plans, water sample logs and the 1978 oxide report.'),
      ('Balazhal',OLD,128,'CPR p. 272 §3.4.1','A 1991 feasibility study is mentioned.',
       'Find the Soviet calculation and original survey before backdating the later boundary.'),
      ('Koksu','170127.pdf',9,'Table 1.1','Eight points recur in the notice.',
       'Trace the land allotment annex. Verify 5,909 ha before attaching KAZ0198.'),
      ('Stepok','208090.pdf',13,'Table 1.2','The subsoil area matches Stepok and four Tellur notice lists exactly.',
       'The project table supports Stepok here. Verify why the lists recur in the other notices.'),
      ('Tellur','220644.pdf',14,'Notice 25569 · centre','The Tellur centre agrees spatially with notice 24373.',
       'Compare notice 25571 whose attachment 220627 is byte-identical. Neither is an independent survey.'),
    ],1):
        yield dict(id='R'+str(i),place=place,note=fact,followup=next_step,**cite(f,p,at))
