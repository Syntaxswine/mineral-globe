"""La Lucette: three independent tables. No row join by similar-looking sample IDs."""
import re
import subprocess
from functools import lru_cache
from decimal import Decimal as D
import pdfplumber
from ign import BASE, LUC, SAL, digest, source

THESIS='pochon.pdf'
PAPER='luc-file.pdf'
@lru_cache(None)
def pages(name):
    b=subprocess.check_output(['pdftotext','-layout','-enc','UTF-8',str(BASE/name),'-'])
    return b.decode().split('\f')
def text(name,num):
    return pages(name)[num-1] if name.endswith('.pdf') else (BASE/name).read_text('utf8')
def ref(name,num):
    return dict(source=source(name)+(f'#page={num}' if num else ''),pdf_page=num or '',
                page_sha256=digest(' '.join(text(name,num).split()).encode()))
def cells(v):return digest('\t'.join(v).encode())

def raman():
    # Read the 15 column centres on the rendered landscape page, in PDF points.
    with pdfplumber.open(BASE/THESIS,pages=[176]) as doc:
        words=doc.pages[0].extract_words()
    rows=[q for q in words if re.fullmatch(r'L[18]-[0-9.b]+',q['text'])]
    assert len(rows)==17
    fields='sample Tm_CO2_C Tm_ice_C Tm_clathrate_C Th_CO2_C Th_column_C volatile_CO2 volatile_N2 volatile_CH4 bulk_H2O bulk_CO2 bulk_N2 bulk_CH4 bulk_NaCl density_g_cm3'.split()
    out=[]
    for i,q in enumerate(rows,1):
        v=['']*len(fields)
        for w in words:
            if abs(w['top']-q['top'])>3:continue
            x=(w['x0']+w['x1'])/2
            j=round((x-81)/48.7)
            assert 0<=j<len(v) and v[j]=='' and abs(x-81-48.7*j)<9,(w,j)
            v[j]=w['text']
        assert q['text']==v[0] and all(v[6:])
        flag='decrepitation' if '*' in v[5] else 'not observed' if v[5]=='n.o.' else 'homogenization' if v[5] else 'blank'
        check=sum(D(x) for x in v[6:9]) if 'n.d.' not in v[6:9] else ''
        out.append(dict(site=LUC,table='4.2',row=i,host='Quartz · generation unresolved',vein='Georges',
            family='Lc-w' if i<=5 else 'Lw-c' if i<=12 else 'Lc',composition_unit='mol %',**dict(zip(fields,v)),
            thermal_event=flag,volatile_numeric_sum=str(check),cells_sha256=cells(v),**ref(THESIS,176)))
    return out

def summary():
    lines=[' '.join(s.split()) for s in text(PAPER,68).splitlines() if s.strip()]
    out=[]
    i=lines.index('Fluid inclusion types Tm H2O Tm Cl Th CO2 Th')+1
    fields='Tm_ice Tm_clathrate Th_CO2 Th'.split()
    for n in range(1,11):
        phase,*v=lines[i].split()
        tag,*counts=lines[i+1].split()
        assert tag=='n' and len(v)==len(counts)==4
        i+=2
        host='Stibnite' if n==10 else 'Scheelite' if phase.startswith('Sch') else phase.split('-')[0]
        method='USGS infrared' if n==10 else 'Linkam THMS 600'
        stage='secondary' if n in [8,9] else '4' if n==10 else '3' if n>=4 else '1'
        conflict='§6.1 assigns Th and n to the opposite host' if n in (1,3) else ''
        out.append(dict(site=LUC,table=1,row=n,phase=phase,host=host,stage=stage,method=method,
            **{f+'_C':val for f,val in zip(fields,v)},**{f+'_n':val for f,val in zip(fields,counts)},
            caution=conflict,cells_sha256=cells([phase,*v,tag,*counts]),**ref(PAPER,68)))
    return out

def salinity(tm):
    # Negative ice-melting temperature, not a clathrate transition. BGS §5.9.3.
    x=-D(tm)
    assert 0<x<21
    return D('1.78')*x-D('0.0442')*x**2+D('0.000557')*x**3

def bulk():
    out=[]
    for s in text(PAPER,70).splitlines():
        if not s.strip().startswith(('L5-','L8C-')):continue
        v=s.split()
        assert len(v)==13 and v[1]=='Stage'
        sample,_,stage,phase,fill,ice,cl,co2th,th,h,c,salt,rho=v
        est=salinity(ice)
        out.append(dict(site=LUC,table=2,row=len(out)+1,sample=sample,stage=stage,phase=phase,
            fill=fill,Tm_ice_C=ice,Tm_clathrate_C=cl,Th_CO2_C=co2th,Th_C=th,
            Th_basis='borrowed from two-phase family' if sample.startswith('L5-') else 'table value',
            bulk_header='mol %',H2O=h,CO2=c,pair_sum=str(D(h)+D(c)),density_g_cm3=rho,
            salinity_wt_pct_NaCl=salt,ice_replay=str(est),rounded_match=round(est,1)==D(salt),
            formula=source('bodnar.pdf')+'#page=97',cells_sha256=cells(v),**ref(PAPER,70)))
    assert len(out)==5
    return out

def studies():
    # Keep the two collections separate. Stage numbering differs across papers.
    s=[]
    def note(key,file,p,locator,category,subject,reading,limit):
        s.append(dict(site=key,kind=category,subject=subject,evidence=reading,limit=limit,
                      locator=locator,**ref(file,p)))
    def thesis(p,part,k,t,e,l):note(LUC,THESIS,p,'Pochon 2017 · '+part,k,t,e,l)
    def ore(p,part,k,t,e,l):note(LUC,PAPER,p,'Cheval-Garabédian et al. 2023 · '+part,k,t,e,l)
    thesis(165,'p. 154','Samples','Georges vein','Pochon credits Fanny Gouazou with the fluid work on BRGM collection material. Ten samples are reported for this vein.','No underground access. Do not assign samples to the surface polygon.')
    thesis(168,'pp. 156–157','Host','Quartz generations','Two sections selected. Multiple quartz generations contain carbonic fluids. Some trails may be secondary.','Individual rows have no certified quartz generation. Figure 4.2 leaves scheelite outside the sequence.')
    thesis(167,'Fig. 4.1c','Growth','Q1 → siderite veinlet','A veinlet associated with second-generation quartz cuts Q1.','No order within the veinlet assemblage.')
    thesis(167,'Fig. 4.1e','Growth','Arsenopyrite → gold fill','Gold fills voids and fractures in arsenopyrite.','Scope limited to this texture.')
    thesis(167,'Fig. 4.1g','Growth','Q3 cavities → stibnite','Stibnite fills cavities in third-generation quartz.','Do not translate this stage number to the 2023 scheme.')
    thesis(175,'Table 4.1','Fluid','Three-phase group','26 inclusions, 10 volatile analyses. Summary CO₂ range 79.9–99.7 mol%.','Table 4.2 gives 79.5 for L8-3.7. The table subset cannot be used to silently correct the range.')
    thesis(170,'p. 159','Fluid','CO₂ range conflict','The text gives 96–99.7 mol% with one exception at 79.9.','Rows include 92.2, 93 and 79.5. No renormalization.')
    ore(12,'§3.1','Samples','Paris collections','Study material came from Paris 6 University and the École des Mines museum.','Similar labels such as L8 and L8C do not link the two collections.')
    ore(16,'§4.2 · Fig. 5','Growth','Scheelite + Qz1 → later apatite','The authors infer joint growth of scheelite and Qz1. Apatite cuts and cements scheelite.','Only the scheelite to apatite relation is directly ordered by this texture.')
    ore(17,'§4.4 · Figs. 5–6','Growth','Qz2 → Qz3','Qz3 surrounds or cuts Qz2. A darker Qz3A core is distinguished from Qz3B.','The early arsenic–iron stage has no inclusion measurements here.')
    ore(18,'§4.5 · Fig. 7A','Growth','Qz3 → Qz4','Qz4 forms an epitaxial overgrowth.','Qz4 versus stibnite timing remains unclear.')
    ore(18,'§4.5 · Fig. 7B','Growth','Scheelite → stibnite fill','Stibnite fills fractures in scheelite and corrodes Qz3 boundaries.','This does not date every stibnite grain.')
    ore(13,'§3 · apparatus','Method','Two instruments','Transmitted light with a Linkam THMS 600 for quartz and scheelite. USGS stage with infrared microscopy for stibnite.','The stibnite ice measurements used cycling, described on PDF 14.')
    ore(15,'§3 · calibration','Method','Ice salinity','The authors applied Bodnar (1993) to aqueous and aqueous-carbonic fluids.','They warn that gas hydrate formation can bias inferred salinity high.')
    ore(20,'§6.1','Conflict','Two-phase Th assignments','The text gives Qz1 305 °C (n=5) and scheelite 312 °C (n=6).','Table 1 assigns these values and counts the other way around. Keep both readings.')
    ore(22,'§6.2','Conflict','Qz3B salinity','The prose caps salinity at 5 wt% NaCl equivalent.','L8C-3 in Table 2 is 6.5. No forced agreement.')
    ore(22,'§6.3','Fluid','Primary stibnite inclusions','Tubular primary aqueous inclusions. Ice melting −3.3 to −0.3 °C (11 measurements).','The final homogenization subset is smaller.')
    ore(23,'§6.3–6.4','Fluid','Stibnite and secondary scheelite','Stibnite Th 190–200 °C (n=2), salinity 0.5–5.4 wt% NaCl equivalent, reported mean 3.6.','Later aqueous inclusions follow cracks through scheelite and quartz. Keep them separate.')
    note(LUC,'comment.pdf',2,'Gloaguen et al. 2024 · opening critique','Reassessment','Pressure and depth','The comment questions conflicting depth estimates and their effect on fluid-pressure interpretation.','Do not turn Th into a trapping temperature without a pressure model.')
    note(LUC,'comment.pdf',4,'Gloaguen et al. 2024 · conclusion','Reassessment','Spatial scope','The critique questions extrapolation from poorly located museum material.','No absolute age assigned to these fluid rows.')
    def sal(p,phase,t,e,l):note(SAL,'salsigne.pdf',p,'Benchekroun & Moine 1995 · '+phase,'Fluid',t,e,l)
    sal(35,'I · p. 24','Early quartz-hosted fluids','H₂O–CO₂–NaCl in healed microfractures. The water-rich type spans 0.6 < X(H₂O) < 0.9.','Schistes X ore only. Pseudosecondary and secondary. The assumed 450 °C is mineral-based.')
    sal(35,'II · p. 24','Quartz and sulfides → Bi–Au fractures','The authors associate crosscutting fractures with an aqueous fluid at 5 wt% NaCl and gold deposition around 250 °C.','Deposit-scale study. No row tied to this surface extent. Deposition estimate, not a measured Th.')
    sal(36,'III · p. 25','Very late calcium-bearing fluids','Sealed cracks contain H₂O–NaCl–CaCl₂ of moderate to high salinity.','No numeric composition given. Timing relative to regional extension is interpretive.')
    note('IGN-356894803','fournel.html',0,'Musée des Mines d’Argent · Histoire','Ore','Fournel','Galena ore with quartz and barite gangue.','Deposit association only. No paragenetic order inferred.')
    note('IGN-2479452107','sfc2.pdf',9,'Antea · p. 9, Fig. 1','Quarry','Fond Canonville','The renewal file names Les Sablières de Fond Canonville and describes extraction of pozzolan and sand and gravel production.','Name and commune match. Permit extent and present activity are separate questions.')
    note('IGN-1500026030','pm-site.pdf',4,'SEC · characteristics','Candidate','Carrière du Fauteuil','The renewal file describes rhyolite and rhyolitic tuff. The requested area is 13.4843 ha.','IGN maps about 13.35 ha. Area similarity is insufficient to transfer the name or rock type.')
    note('IGN-1500026030','pm.pdf',62,'PPE · p. 62','Candidate','Saint-Pierre','The assessment singles out Fauteuil on this island. It reports 22,000 tonnes extracted in 2014 and stock use without extraction in 2013.','Unnamed polygon. No annual series assigned.')
    for key in ['IGN-1500029664','IGN-2102079271']:
        note(key,'pm.pdf',62,'PPE · pp. 62–63','Candidate','Miquelon','The assessment discusses Ruisseau Creux and impending closure, then summarizes only one quarry in real operation across the territory.','Two IGN zones on Miquelon. Neither assigned the operating name or a closure year.')
    return s

def export(table):
    package={}
    for tag,rows in [('Raman',raman()),('thermal',summary()),('bulk',bulk()),('studies',studies())]:
        table('Vugg-IGN-'+tag+'.csv',rows)
        package[tag]=rows
    return package
