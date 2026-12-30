"""A reproducible directory, literature and chemistry audit for the Veld registers."""
from veld import *
from sary import tab
from sary_studies import strings

NAMES=BASE+'facilities extracts ranges growth sources'.split()
def facilities(data):
    groups=defaultdict(list)
    for r in tab('Yearbook'):
        if r['code']=='ZA':groups[r['facility']].append(r)
    index={r['id']:r for r in data['operations']}
    for fid,group in groups.items():
        i=int(fid[-4:])
        def values(k):return ' | '.join(dict.fromkeys(r[k]for r in group if r[k]))
        leads=[district(q) for q in CANDIDATES.get(i,[])]
        assert all(k in index for k in leads)
        import forge,kafubu,wit
        site=PLACEMENTS.get(fid,forge.PLACEMENTS.get(fid,kafubu.PLACE.get(fid,wit.PLACE.get(fid,''))))
        assert {r['site']for r in group}=={site}
        if site.startswith('AFR-'):
            note='USGS Africa operation reference. See Kafubu links for the independent comparison. South African survey leads remain separate.'
        elif site.startswith('GIO-'):
            note='Global Energy Monitor iron reference. Check the project and status in the global register.'
        elif site.startswith('SZU-'):
            note='USGS mined reef projection. The location represents the operation only. Check the ReefMap facility row for product and footprint limits.'
        elif site:
            assert leads==[site] and index[site]['decision']=='Map'
            note=REVIEWED[i]+'. Compare name, company or district at operation scale.'
            if i in (172,173):note+=' Province conflict. D1 and survey put this in Gauteng. USGS retains Limpopo.'
        elif len(leads)>1:note='Several survey names, sections or shafts. No single representative selected.'
        elif i in (23,252):note='Nkomati name collision. Check commodity and owner independently.'
        elif leads:note='Screening lead only. Verify scope, identity and survey position before linking.'
        else:note='No accepted crosswalk. District and town references are insufficient.'
        yield dict(facility=fid,site=site,name=values('name'),company=values('operator'),place=values('place'),
            division=values('division'),commodity=values('commodity'),entries=values('entry'),count=len(group),
            candidates=' | '.join(leads),note=note,url=values('source'))

@lru_cache(None)
def page(f,n):
    import pypdfium2 as pdf
    with pdf.PdfDocument(str(D/f))as p:
        pg=p[n-1];txt=pg.get_textpage()
        text=clean(txt.get_text_bounded())
        txt.close();pg.close()
    return text
def proof(k,n,locator,needle):
    f=k+'.pdf';t=page(f,n)
    assert needle in t,(k,n,needle)
    return dict(file=f,pdf=n,locator=locator,sha256=fp(f),text_sha256=sha(t.encode()),url=url(f)+'#page='+str(n))
def extracts():
    # Two side-by-side components on each line. Detached subscripts checked on the page.
    components='CO₂ CH₄ Hydrocarbons Cl⁻ SO₄²⁻ HCO₃⁻ Na Ca Mg Li B Al Sc Cr Mn Co Ni Cu Ga Ge As Br Rb Sr Y Zr Mo Ag Cd Sb Cs Ba Hg Tl Pb Bi Th U Mineralization'.split()
    table=page('safo.pdf',24).split('Sample 20/02 (“pebble”)')[-1].split('Note:')[0]
    numbers=re.findall(r'(?<!\S)(?:[0-9]+(?:\.[0-9]+)?|–)(?=\s|$)',table)
    assert len(numbers)==78
    for i,c in enumerate(components):
        j=i*4 if i<9 else i*4+2 if i<19 else (i-19)*4+2 if i<28 else (i-28+9)*4
        for col,s in enumerate(['4/02','20/02']):
            x=numbers[j+col]
            method='Extract · ICP-MS' if 6<=i<38 else 'Bulk charge · method not split by analyte'
            if i==2:c='Saturated hydrocarbons'
            if i==38:method='Reported mineralization'
            yield dict(id=f'W{col+1}-{i+1}',sample=s,quartz='Vein' if not col else 'Pebble-shaped',component=c,
                reported=x,value=x if x!='–' else '',unit='g/kg water' if i<9 else 'mg/kg water' if i<38 else 'g/L',
                method=method,decision='Conflict · Black or Vaal' if col else 'Kimberley footwall · East Rand',
                **proof('safo',24,'p.438 Table 2 · '+('left' if i<19 else 'right')+' · '+s+' · '+c,'Yu.V. Vasyuta'))
def ranges():
    def obs(code,group,topic,lo,hi,unit,method,note,ev,n=''):
        return dict(id=code,group=group,parameter=topic,low=lo,high=hi,unit=unit,method=method,n=n,note=note,**ev)
    for i,(host,n,nums)in enumerate([('Vein',65,'399–263 2030–160 8.6–4.8 0.16–0.04 7.5–1.0'),
        ('Cement',78,'294–145 1550–1450 18.1–2.6 n.a. 25.8–20.6'),
        ('Pebble-shaped',98,'314–149 1780–1470 13.5–2.4 2.45–1.19 45.9–15.3')],1):
        for j,(pair,topic,unit)in enumerate(zip(nums.split(),['Temperature','Pressure','Salinity','CO₂/CH₄','Ptotal/PH₂O'],
                ['°C','bar','wt% NaCl equiv','ratio','ratio']),1):
            lo,hi=pair.split('–')[::-1]if pair!='n.a.' else ('','')
            note='Group count only. No pairing with Table 2.'
            if not lo:note='n.a. · not analyzed'
            if (i,j)==(1,1):note='Table maximum 399. p.438 gives 349 for type 1 homogenization and the pressure interval. Preserve both.'
            yield obs(f'WT-{i}-{j}','Witwatersrand · '+host+' quartz',topic,lo,hi,unit,'Individual inclusions · group summary · pp.436–7',note,
                proof('safo',23,'p.437 Table 1 · '+host+' · '+topic,nums),n)
    for i,(key,lo,hi,phrase)in enumerate([
        ('Cl','56.4','136.0','56.4 to 136.0'),('K','3.6','31.4','3.6 to 31.4'),
        ('Ca','1.6','44.4','1.6 to 44.4'),('Fe','1.2','257','1.2 to 257'),('Br','76','704','76 to 70 4'),
        ('Rb','<40','714','<40 to 714'),('Sr','<40','455','<40 to 455'),
        ('Ice melting','-31.4','-3.6','-31.4 to -3.6'),('Hydrohalite melting','-47.0','-21.7','-47.0 to -21.7'),
        ('Homogenization','64.4','160.0','64.4 to 160.0')],1):
        note='Hold units · reported Cl/Br cannot follow from these ppm ranges.' if i<8 else 'Thermal population. No element-level joins.'
        if i==5:note+=' Upper digits split across lines as 70 and 4.'
        yield obs('OG-'+str(i),'Ongeluk · cavity quartz',key,lo,hi,'ppm'if i<8 else '°C',
            'Tsukuba PIXE · 20–30 µm' if i<8 else 'Microthermometry',note,
            proof('pix',1,'JpGU 2010 SCG090-06 · '+key,phrase))
    for i,(n,host,lo,hi,measure,note,phrase)in enumerate([
        (7,'Bobbejaankop granite · III',43,52,'halite','Supersaturated','43 and 52'),
        (7,'Lease granite · III',44,51,'halite','Supersaturated','44 and 51'),
        (7,'Both granites · secondary I',170,220,'Th','Usual range. Later fractures.','170°C and 220°C'),
        (7,'Fluorite · primary II',262,318,'Th','Near-critical behaviour reported.','262°C to 318°C'),
        (8,'Fluorite · primary II','','≤8.5','ice','Ceiling only. Recrystallization and leakage risk.','never exceeded 8.5'),
        (8,'Vug quartz · inner I and II',211,248,'Th','Filling interval','248°C at'),
        (8,'Vug quartz · milky',198,224,'Th','Overlaps the inner zone','198° — 224°C'),
        (8,'Vug quartz · outer',178,206,'Th','Pressure changes possible','178° — 206°C'),
        (9,'Calcite · II',102,134,'Th','Filling interval','102° and 134°C'),
        (9,'Calcite · II','1.9','5.0','ice','Freezing stage','1.9 and 5.0'),
        (9,'Quartz with cassiterite · IV',371,438,'Th','Tentatively primary. Carbonic.','371° and 438°C'),
        (9,'Quartz with cassiterite · IV','7.4','12.3','ice','Potentially high bias from CO₂. See also abstract p.59.','7.4 and 12.3')],1):
        yield obs('ZP-'+str(i),'Zaaiplaats · '+host,'Homogenization'if measure=='Th'else 'Salinity',lo,hi,
            {'Th':'°C','ice':'wt% NaCl equiv','halite':'wt% NaCl'}[measure],
            {'Th':'Heating stage','ice':'Freezing stage','halite':'Daughter dissolution · NaCl–water curve'}[measure],note,
            proof('zaai',n,'p.'+str(n+58)+' · '+host,phrase))
def growth():
    for i,(code,host,fr,relation,to,detail,k,n,loc,key)in enumerate([
        (602,'Sheba','Porous pyrite I','overgrown by','Massive pyrite II','Core and rim in Fig. 3 on PDF 8.','bar',9,'Stage 2','overgrown on the pyrite Type 1'),
        (602,'Sheba','Pyrrhotite and arsenopyrite','fractures filled by','Chalcopyrite','Fracture fillings only. Chalcopyrite also occurs inside pyrite.','bar',7,'Stage 1','fracture-filling veinlet'),
        (604,'Fairview','Pyrite I','rimmed by','Pyrite II','Zoned core with pyrrhotite inclusions.','bar',15,'Figs. 11–12','surrounded by pyrite Type 2 rim'),
        (604,'Fairview','Pyrrhotite','possibly replaced by','Chalcopyrite','Author hypothesis. Repeated fluid cycles also possible.','bar',14,'Fairview textures','replacement of the pyrrhotite'),
        (604,'Fairview','Pyrite II and arsenopyrite II','aligned along','Later quartz vein','125487 · association only. Do not order the two sulfides or infer their age against the vein.','bar',19,'Fig. 15B','sample 125487'),
        (606,'New Consort','Stage 1 · porous pyrrhotite and arsenopyrite I','before stage 2','Disseminated arsenopyrite II','Stages from the authors. Minerals within stages unordered.','bar',21,'Stages 1–2','dominant sulphide being arsenopyrite Type 2'),
        (606,'New Consort','Stage 2 · arsenopyrite II','before stage 3','Free gold II in silicates','Gold I occurs earlier. Do not assign all gold to stage 3.','bar',21,'Stages 2–3','Stage 3: Gold Type 2'),
        (509,'Vergenoeg','Late REE minerals','overgrown by','Fluorite','Cavities or pseudomorphs. Only some fluorite.','ve',5,'§4.2.1','overgrowing late-stage REE'),
        (509,'Vergenoeg','Early fluorite','overprinted from','Microfracture','Metspar plug. Overprint, possibly replacement.','ve',5,'Fig. 2a','overprinting of early fluorite'),
        (509,'Vergenoeg','Fayalite','replaced by','Serpentine, pyrosmalite-(Fe) and Fe oxyhydroxides','No sequence inferred within replacement suite.','ve',6,'Fig. 4 discussion','replaced by serpentine'),
        (509,'Vergenoeg','Apatite aggregates','cut by','Pyrosmalite-(Fe) veinlets','Secondary veinlets, not all apatite.','ve',6,'Fig. 4 discussion','cut by veinlets of secondary'),
        (509,'Vergenoeg','Parisite','cut by','Pyrosmalite-(Fe) veinlet','Lower right in Fig. 4. Fragments displaced.','ve',6,'Fig. 4 discussion','cut by a pyrosmalite-(Fe) veinlet'),
        (509,'Vergenoeg','Magnetite I','replaced by','Fe oxyhydroxides','Magnetite–fluorite unit.','ve',7,'Replacement texture','magnetite I is replaced'),
        (0,'Zaaiplaats','Tin mineralization','before','Late saline fluid in secondary fractures','Authors’ interpretation of type I inclusions.','zaai',7,'p.65','post-dating the epigenetic tin'),
        (0,'Zaaiplaats','Inclusion formation in fluorite','before','Fluorite recrystallization','Necking and coalescence complicate pressure correction.','zaai',8,'p.66 · Fig. 2G–H','recrystallization followed'),
        (0,'Ongeluk','Primary quartz inclusions','contrasted with','Secondary inclusions','Higher versus lower modeled salinity. Randomly distributed inclusions are a separate class. No joins to 2010 values.','onge',1,'JpGU 2016 BPT05-P08','secondary (relatively low-salinity)')],1):
        yield dict(id=f'VGSA-{i}',site=district(code)if code else '',name=host,first=fr,relation=relation,second=to,
            scope='Association'if i in(5,16)else 'Hypothesis'if i==4 else 'Order',note=detail,**proof(k,n,loc,key))

def archive():
    files=('adm.geojson adm1.geojson adm1.json za.json cad.json farmcount.json dmpr.html dmpr.xlsx cole.html cole.json cole.zip cole_alt.xlsx '
           'kaz.html kz2.xlsx bar.pdf pan.pdf ve.pdf safo.pdf zaai.pdf pix.pdf onge.pdf saito.html saito.json case.html '
           'cgsmin.json minptcount.json cgs.pdf').split()
    files.extend(f'p{i}.html'for i in range(9))
    for group in ['farm','parcels','minpt']:
        files.extend(p.relative_to(D).as_posix()for p in sorted((D/group).glob('*.json')))
    for f in files:
        yield dict(file=f,bytes=(D/f).stat().st_size,sha256=fp(f),retrieved_utc=read(f+'.time').decode(),url=url(f))
def datasets(data):
    extra=dict(facilities=facilities(data),extracts=extracts(),ranges=ranges(),growth=growth(),sources=archive())
    return {**data,**{k:strings(v)for k,v in extra.items()}}
def public(data):
    return {k:[{f:v for f,v in r.items()if f not in ('sha256','text_sha256','geometry','kk','source_name') and
                not (k=='directory' and f=='url')}for r in rows]for k,rows in data.items()if k!='sources'}
def build(table):
    d=datasets({k:tab('Veld-'+k)for k in BASE})
    for k in NAMES[len(BASE):]:table('Vugg-Veld-'+k+'.csv',d[k])
    return public(d)
