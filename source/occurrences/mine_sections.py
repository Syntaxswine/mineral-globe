"""Read with arctic.py. The Soviet scans are transcribed from page images.
An evidence row identifies a mention, not a new mine. Keep coeval and uncertain
interpretations separate from observed replacement and crosscutting.
"""
from arctic_sites import D, openings, page, url
from lxml import etree
from pathlib import Path
from pyproj import Geod
import csv

papers={
    'oz.pdf':'Ozerov · 1946 · Journal of Mining Institute 19, 80–103 · printed page = PDF + 79',
    'green.pdf':'GreenRoc · Greenland consultation draft · figures 2, 4 and 5 · old and proposed workings',
    'j2013.pdf':'GEUS 2013/11 · historical mines, Table 2 and Fig. 11',
    'noble.pdf':'Erfurt & Lind · GGU 1990/7, p. 8 · Lillian adit and Josva mine',
    'graphite.pdf':'Bondam · GGU 1992/6, pp. 17–18 · Amitsoq deposit and 1915 plan',
    'mima.pdf':'Rosa et al. · MiMa 2023/1 · Appendix 1 · Greenland deposit references',
    'iv.pdf':'Pauly & Bailey · 1999, pp. 46–47 · review of Ivigtut inclusion measurements',
    'slg.pdf':'Eigler et al. (2026) · Ore Geology Reviews 189, 107117 · South Lakes Glacier',
    'ars.xml':'Redina et al. (2021) · Minerals 11, 1183 · publisher XML · CC BY 4.0',
    'ars2.pdf':'Redina et al. (2021) · Minerals 11, 1183 · publisher PDF v2 · CC BY 4.0',
}

def evidence(file,n):
    if file in papers:
        return url(file)+'#page='+str(n)
    import kukulbey
    return kukulbey.url(file,n)

def scan(n):
    return evidence('oz.pdf',n-79)

def workings():
    rows=[]
    def add(kind,labels,p,locator,context,limit):
        for label in labels.split():
            rows.append(dict(mention=len(rows)+1,kind=kind,number=label,printed_page=p,
                locator=locator,context=context,limit=limit,source=scan(p)))
    add('Drift','40',88,'Fig. 3','Machekha vein. Quartz–sericite rock within first-generation quartz.','Number belongs to a drift.')
    add('Drift','73',89,'Text above Fig. 4','Machekha vein. Repeated opening.','The same number appears with vein 3 on p. 90. Identity unresolved.')
    add('Adit','7 4',90,'Fault 1','Both adits expose Fault 1.','Reappear with drift 67 in the discussion of Fault 5, p. 91.')
    add('Drift','67',90,'Fault 1','Along vein 3 at intersecting faults.','The offset concerns a vein, not a shaft depth.')
    add('Borehole','9',90,'Fault 1','Targeted vein 7 but encountered a crushed zone instead.','Do not infer a vein intercept.')
    add('Adit','7 59',90,'Fault 2','Fault 2 reported in both adits.','Adit 7 also appears under Fault 1.')
    add('Trench','131',90,'Fault 2','Surface evidence for Fault 2.','Excavation reference only.')
    add('Trench','162 162а 162б 162г 162д 162е 162ж 162з 162к',90,'Fault 2, western extension',
        'Trench series along more than 400 m of the western slope.',
        'Suffixes as printed. The author lacked the logs and examined dumps. No intervening numbers supplied.')
    add('Quarry','2',90,'Fault 3','Kompressornaya vein.','No production figure.')
    add('Adit','17',90,'Fault 3','Fault 3 observed underground.','Distinct from borehole 17.')
    add('Test pit','1',90,'Fault 3','Machekha vein.','Shurf. No equivalence assumed with a surface cut of the same number.')
    add('Drift','73 77',90,'Fault 3','Along vein 3.','Compare the reference to drift 73 on p. 89. No merge.')
    add('Adit','14',91,'Fault 4','Exposes deformation associated with veins 13 and 14.','The following crushed quartz refers to vein 13 on the scan.')
    add('Borehole','17',91,'Paragraph before stockworks','Two possible faults north of the collar and adit 59.','Distinct from adit 17.')
    add('Pit','18',92,'Fig. 5 and opening paragraph','Surface cut over adit 18. Stockwork with low-angle and steep veins.',
        'Second eastern sector, p. 95. The stockwork reaches 50 m across and about 100 m long. No surveyed pit polygon.')
    add('Pit','19',92,'Opening paragraph','Neighbouring stockwork in the same sector.','Do not transfer pit 18 dimensions or specimen 3/56.')
    add('Adit','18',92,'Above Fig. 5','Beneath pit 18. Steep quartz veins at 15–20 m below surface.',
        'Collapse prevented face inspection. The author cites Levitsky p. 151 for the change in dip.')
    add('Borehole','6 7 8',92,'Fig. 5 labels','Boreholes labelled in the pit 18 section.','6 and 7 share a label. No plan coordinates.')
    add('Vein','18',94,'§4, northern sector','Listed with the northern veins.','Different sector from the eastern pits. No adit or pit assignment.')
    return rows

def sectors():
    items=[
      ('West',93,'Western slope. Steep veins dominate.','Low-angle quartz with large tabular wolframite. Some western tips contain only fluorite.'),
      ('South',93,'Beyond Machekha, bounded by Fault 3.','Up to five quartz generations. Bismuthinite and molybdenite are described as nearly absent.'),
      ('Central',94,'Summit. Veins 1, 2, 3, 4 and 6, plus the greisen field.','Low-angle veins list quartz, wolframite, bismuthinite and pyrite together. More than one possible source for Buk-4.'),
      ('North',94,'North slope. Includes vein 18.','Low-angle veins also include quartz, wolframite, bismuthinite and pyrite. This is a sector list.'),
      ('First eastern',95,'Vein 7 and neighbouring veins.','Vein 7 adds bismuthinite and molybdenite to the quartz, pyrite and wolframite assemblage.'),
      ('Second eastern',95,'Northeast of the first eastern sector. Pits 18 and 19.','Granodiorite beside sedimentary rocks. The 50 by roughly 100 m estimate refers to the stockwork of pit 18.'),
      ('Pegmatite',96,'Around 2 km northeast of the mine settlement.','Quartz–feldspar veins also list pyrite, wolframite and bismuthinite. No bulk production inferred.'),
      ('Lake',96,'Around 3 km northeast of Mount Bukuka.','Repeated opening and banding. Three quartz generations for Ozernaya here, five varieties discussed on p. 100.')]
    return [dict(sector=i,name=name,description=text,observation=obs,printed_page=p,source=scan(p))
            for i,(name,p,text,obs) in enumerate(items,1)]

def growth():
    rows=[]
    def event(area,scope,claim,kind,limit,f,n,locator):
        rows.append(dict(event=len(rows)+1,area=area,scope=scope,claim=claim,kind=kind,limit=limit,
                         file=f,page=n,locator=locator,source=evidence(f,n)))
    def ore(sector,claim,kind,limit,p,locator):
        event('Bukuka',sector,claim,kind,limit,'oz.pdf',p-79,'p. '+str(p)+' · '+locator)
    ore('Field','Fault 1 displaces the earlier low-angle veins.','Offset','The ore-free breccia is part of the argument for post-ore movement.',90,'Fault 1')
    ore('South','Fractured early quartz is replaced by later white quartz and chalcedony.','Replacement','The two later materials have no relative order here.',93,'§4.2')
    ore('North','Quartz and ore fragments are cemented by later low-temperature quartz.','Cementation','Description of steep veins. No specific vein or specimen is isolated.',94,'§4.4')
    ore('Second eastern','Molybdenite is placed early. Bismuth follows molybdenum and precedes most scheelite and wolframite.','Interpretation',
        'The author refers to bismuth. The generation and species are not specified. The estimated temperature intervals are not inclusion measurements.',95,'§4.6, last two paragraphs')
    ore('Second eastern','Main tungsten deposition overlaps sulphides and partly overlaps molybdenite.','Interpretation',
        'Read across the page break. Overlap qualifies the preceding sequence.',96,'Opening lines continued from p. 95')
    ore('Pegmatite','Quartz and feldspar bands alternate.','Texture','No universal order assigned to the bands.',96,'§4.7')
    ore('Banded veins','Fractures in first- and second-generation quartz later filled with wolframite and sulphides.','Fracture filling',
        'Machekha and Neznannaya are discussed together. No mutual order between the fillings.',97,'§5.4')
    event('Bukuka','Veins at Bukuka and Belukha','First-generation bismuthinite occupies gaps among mica and molybdenite during greisen alteration.',
        'Association','No correlation to pit 18 or modern sample numbers.','ontoev64.pdf',2,'p. 135 · first generation')
    event('Bukuka','Veins at Bukuka and Belukha','Second-generation bismuthinite is placed with or just after tabular wolframite, before most vein quartz and sulphides.',
        'Interpretation','Different mineral generation and spatial scope from the stockwork. No reversal of either account.','ontoev64.pdf',3,'p. 136 · below Fig. 1')

    for n,where,scope,claim,kind,limit in [
        (6,'§4.2','Marble and ore','Sphalerite veinlets crosscut the marble foliation.','Crosscutting','After onset of foliation. This does not require all deformation to have ended.'),
        (6,'§4.2','Stage I','The main mineralization was affected by D1.','Interpretation','Do not equate the ore event with the later remobilization.'),
        (6,'§4.2','Stage II','The text places this event after D1.','Conflict','Fig. 5 caption places it during D1. Neither statement resolves the other.'),
        (7,'Fig. 5 caption','Stage II','The caption places formation during D1, with later D2 effects.','Conflict','Compare §4.2 and the retrograde interpretation on pp. 15–16.'),
        (15,'Right column, last paragraph','Stage II','Stage II minerals occur within remobilized galena.','Interpretation','The authors allow formation during or after remobilization and favour retrograde conditions.'),
        (16,'Fig. 12D–E and discussion','Stage II','The authors favour retrograde fluids before D2 fracturing.','Interpretation','This narrows the setting without providing a direct date for the stage.'),
        (6,'§4.2','Stage III','Galena and chalcopyrite fill fractures during D2 after I and II.','Fracture filling','Remobilized material. Do not infer new metal input.'),
        (7,'Fig. 5 caption','Stage IV','Later supergene alteration.','Interpretation','The caption groups these minerals. No internal order imposed.'),
        (9,'Fig. 7D, reflected light','561732A','A pyrite-2 rim overgrows an inclusion-rich pyrite-1 core.','Overgrowth','Mineral texture only. No fluid analysis assigned.'),
        (9,'Fig. 7F, reflected light','561730B','Galena and sphalerite occupy junctions between annealed pyrite-2 grains.','Texture','This does not establish a sequence between the two fillings.')]:
        event('South Lakes Glacier',scope,claim,kind,limit,'slg.pdf',n,where)
    for p,area,scope,claim,kind,limit in [
        (9,'Arshan','Fluorite 1 and 2','The first group probably predates the vein groups.','Interpretation','Possible coexistence with bastnäsite. Based on rare earth patterns.'),
        (9,'Arshan','Fluorite 2 and 3','The authors suggest group 2 precedes group 3.','Interpretation','Fractionation argument. No physical contact is required by that argument.'),
        (9,'Yuzhnoe','Fluorite 1 and 2','The authors infer group 1 before group 2.','Interpretation','Analogy with Arshan. Only group 2 is tied to the fluid populations.'),
        (9,'Ulan-Ude','Fluorite','One generation proposed.','Interpretation','Later inclusion trails need no separate host generation.')]:
        event(area,scope,claim,kind,limit,'ars2.pdf',p,'§5.1')
    return rows

def flat(el):
    return ' '.join(''.join(el.itertext()).split())

def mineral_study():
    # Publisher XML preserves merged table cells obscured by duplicate text layers in the PDF.
    root=etree.fromstring((D/'ars.xml').read_bytes(),parser=etree.XMLParser(no_network=True,resolve_entities=False))
    assert flat(root.find('.//article-id[@pub-id-type="doi"]'))=='10.3390/min11111183'
    t1,t2=root.findall('.//table-wrap')
    sites=['Arshan','Yuzhnoe','Ulan-Ude']
    assert 'med—average value' in flat(t1)
    # Table 1 characterizes fluorite. These are not concentrations in trapped fluids.
    r=t1.findall('.//tr')
    assert [flat(v) for v in r[0][1:]]==sites and [v.get('colspan')for v in r[0][1:]]==['9','6','3']
    assert [flat(v)for v in r[2][1:]]==['med','min','max']*6
    solid=[]
    for i,row in enumerate(r[3:],1):
        key=flat(row[0])
        assert len(row)==19
        unit='ratio' if key in ('La/Yb','Eu*','Y*') else 'ppm'
        for j,(area,gp) in enumerate([(0,1),(0,2),(0,3),(1,1),(1,2),(2,'')]):
            c=3*j+1
            avg,low,high=map(flat,row[c:c+3])
            solid.append(dict(area=sites[area],group=gp,parameter=key,unit=unit,med=avg,minimum=low,maximum=high,
                data_row=i,data_columns=f'{c}–{c+2}',basis='Host fluorite, LA-ICP-MS. med means average. Dash below detection.',
                source=evidence('ars2.pdf',5)))
    # One record per reporting span. The last spans two type headings.
    rows=t2.findall('.//tr')
    assert [v.get('colspan')for v in rows[0][1:]]==['2','2','3']
    assert [flat(v)for v in rows[0][1:]]==sites
    assert [flat(v)for v in rows[1][1:]]==['CF, pr (12)','VL, s (14)','VLS, pr (10)','VL, s (15)',
                                          'CF, pr (9)','VL, ps (7)','VL, s (11)']
    assert all(len(r)==7 and r[-1].get('colspan')=='2' for r in rows[2:])
    spans=[
        ('Primary CF','12','2 and 3','a, b',6,'50–67','50–90% daughter solids. Sulfate and carbonate Raman bands.','Pooled host groups. The text gives narrower limits.'),
        ('Secondary VL','14','2 and 3','f, g',6,'11.7–13.9','Ice melting −10 to −8 °C. The text allows minor N₂.','Table and figure frame this as fluorite, but the paragraph mentions cracks across quartz. Host unresolved.'),
        ('Primary VLS','10','2','e',8,'43–56','60–80% daughter solids. Sulfates and carbonates identified with Raman.','Chloride inferred optically. No chloride Raman spectrum.'),
        ('Secondary VL','15','2','h',8,'','Recrystallized rims. Gas occupies about 40% by volume.','No salinity given. Dilution is an interpretation.'),
        ('Primary CF','9','single','c, d',8,'52–62','Up to 80% daughter solids. Carbonates and sulfates identified with Raman.','Chloride inferred optically. The prose upper salinity differs.'),
        ('Pseudosecondary and secondary VL','7 + 11','single','i',8,'14.5–16','Eutectic −19 to −15 °C for the pseudosecondary subset suggests KCl–NaCl.','Both groups share the last four cells. The eutectic inference is narrower. Panel i labels secondary VL.')]
    fluid=[]
    for j,(kind,count,group,panel,n,sal,texture,limit) in enumerate(spans,1):
        th,wt,gas,phases=[flat(r[j]) for r in rows[2:]]
        fluid.append(dict(key='FI-'+str(j),area=sites[(j-1)//2],heading=j if j<6 else '6–7',
            timing=kind,count=count,group=group,Th_C=th,wt_pct_NaCl_eq=wt,gas=gas,daughters=phases,
            prose_wt=sal,texture=texture,limit=limit,figure3=panel,table=evidence('ars2.pdf',7),
            text=evidence('ars2.pdf',n),method=evidence('ars2.pdf',4)))
    return solid,fluid

def offsets():
    positions=openings()
    geod=Geod(ellps='WGS84')
    a,b,c,d,e,f=[(v['longitude'],v['latitude']) for v in positions]
    # Historical coordinates are copied from the immutable review snapshot.
    with Path('../../Vugg-Greenland-review.csv').open(encoding='utf-8-sig')as stream:
        refs={r['id']:r for r in csv.DictReader(stream)}
    from check_greenland import angle
    def ref(n):
        r=refs[n]
        return tuple(angle(r[c+'_as_printed'])for c in ('longitude','latitude'))
    out=[]
    for start,p,end,q,note in [
        ('B',b,'GR-01',ref('GR-01'),'Historic deposit reference'),
        ('B',b,'GR-05',ref('GR-05'),'2023 deposit reference'),
        ('A',a,'D',d,'Old marks across plans. Do not force a one-to-one match.'),
        ('A',a,'E',e,'Both old Fig. 5 symbols lie close to A.'),
        ('A',a,'F',f,'Proposed entrance kept separate.'),
        ('A',a,'C',c,'End marks, not a footprint length.'),
        ('GL-10',(-48.11808,60.8766),'GL-11',(-48.12324,60.86928),'Mine locality references. The 1990 paper measures from the main vein.')]:
        az,_,dist=geod.inv(*p,*q)
        out.append(dict(start=start,finish=end,from_lon=p[0],from_lat=p[1],to_lon=q[0],to_lat=q[1],
            metres=round(dist,1),bearing_deg=round(az%360,1),note=note))
    return out

def build():
    solid,fluids=mineral_study()
    return dict(openings=openings(),offsets=offsets(),working_mentions=workings(),sectors=sectors(),
                events=growth(),fluorite=solid,inclusions=fluids)
