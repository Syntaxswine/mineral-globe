"""Kukulbey district evidence. Run from source/occurrences. Poppler pdftotext -layout."""
import csv, hashlib, re, subprocess
from pathlib import Path
from functools import lru_cache
from inventory_inputs import INPUTS

base=Path('literature/kukulbey')
red='redina19.pdf'
on='ontoev64.pdf'
def url(file,page):
    return INPUTS[(base/file).as_posix()]+'#page='+str(page)
def sha(file):
    return hashlib.sha256((base/file).read_bytes()).hexdigest()
@lru_cache(None)
def pages(file):
    raw=subprocess.check_output(['pdftotext','-layout','-enc','UTF-8',str(base/file),'-'],stderr=subprocess.DEVNULL)
    return raw.decode().replace('\x1a','-').split('\f')[:-1]
def passage(file,j):
    return ' '.join(pages(file)[j-1].split())
def fingerprint(file,j):
    return hashlib.sha256(passage(file,j).encode()).hexdigest()

# Mine code, paper key, source register, Fig. 1 box, frame bounds (px), mining evidence p. 37.
sites=[
 ('KUK-1','Bukuka','Bukuka19','II',(297,402,371,456),'Bukuka','Bukuka • Букука',
  'Tungsten ore from quartz veins and stockworks. The review reports conflicting accounts of closure in 1959 and continued work.'),
 ('KUK-2','Belukha-East','Belukha19','I',(497,196,578,265),'Belukha','Belukhinsk • Белухинское',
  'Underground mining since the 1920s. The plant also treated ore from other mines. Plant throughput cannot be assigned to the mine.'),
 ('KUK-3','Antonovogora','Anton19','III',(482,846,533,894),'Antonovogora','Antonovogorsk • Antonova Gora • Антоновогорское',
  'Tungsten mining and beneficiation expanded in the 1930s–40s and declined in the 1970s.')]
def centre(box):
    a,b,c,d=box
    return round(116.5+((a+c)/2-127)*.5/591,2),round(51+20/60-((b+d)/2-162)*.5/942,2)

# Inclusive row ends for merged labels read visually in the p. 96 table. Do not
# split the two-sample cells or join on association numbers across the paper.
blocks=[
 (2,'Bukuka19','Buk-1','1','II','Quartz vein with wolframite and pyrite'),
 (8,'Bukuka19','Buk-2–1, Buk-2–2','2','I','Quartz–beryl–muscovite greisen with wolframite, pyrite and molybdenite'),
 (12,'Bukuka19','Buk-3–1, Buk-3–2','3','III','Quartz vein with pyrite, galena and wolframite'),
 (15,'Bukuka19','Buk-4','4','IV','Quartz vein with bismuthinite, pyrite and wolframite'),
 (20,'Belukha19','Bel-1–1, Bel-1–3','5','','Quartz–topaz–muscovite greisen with wolframite, pyrite and chalcopyrite'),
 (21,'Belukha19','Bel-1–2','6','','Quartz vein with wolframite, molybdenite, pyrite and chalcopyrite'),
 (23,'Anton19','AG-1','1','','Quartz vein with wolframite and pyrite')]
def fluids():
    assert sha(red).startswith('9f448afa66852cb5')
    entries=[]
    for line in pages(red)[6].splitlines():
        raw=' '.join(line.split())
        hit=re.search(r'/(p|ps|s), (q|be|to) (VL[CS]?) (.+)',raw.translate(str.maketrans('СН','CH')))
        if not hit:continue
        k,h,typ,vals=hit.groups()
        eu,ice,salt,th,co2,pressure,gas=vals.split()
        j=len(entries)+1
        _,study,sample,number,roman,rock=next(b for b in blocks if j<=b[0])
        code,_,_,_,_,name,*_=next(s for s in sites if s[2]==study)
        pp={'Bukuka19':94,'Belukha19':96,'Anton19':97}[study]
        note=' '.join(filter(None,[
            'Table and prose number the first two associations differently.' if j<=8 else '',
            'Shared sample cell. Individual specimen unresolved.' if ',' in sample else '',
            'CH printed without a subscript. Species unresolved.' if j==8 else '',
            'No pit number.' if j<=15 else '']))
        entries.append(dict(study=study,deposit=name,site_context=code,sample=sample,table_row=j,
            association_table=number,association_prose=roman,assemblage=rock,
            host=dict(q='quartz',be='beryl',to='topaz')[h],timing=dict(p='primary',ps='pseudosecondary',s='secondary')[k],
            phase=typ,Teu_minus_C=eu,Tice_minus_C=ice,wt_pct_NaCl_eq=salt,Th_C=th,Th_CO2_C=co2,
            pressure_bar_estimate=pressure,Raman_gas=gas,qualification=note,raw_line=raw,
            table_url=url(red,7),context_url=url(red,pp-89),context_page=pp,doi='10.18799/24131830/2019/9/2258',
            table_page_sha256=fingerprint(red,7),pdf_sha256=sha(red)))
    assert len(entries)==23 and entries[7]['Raman_gas']=='CO2±CH'
    return entries
# Re-read the original printed columns, figure labels and caption independently.
# Chemical systems inferred from eutectics are not concentrations or direct ion measurements.
def interpretation():
    notes=[
        (6,'right · veins II','Na, Fe','290–310','Gas includes methane and carbon dioxide, with rare nitrogen. Prose II corresponds to table association 1.'),
        (6,'right · veins II','Na, K','220–250','Carbon dioxide dominates, with methane. The cation change is an interpretation from eutectic temperatures.'),
        (6,'left · greisen I','Na, K','350–390','Text reports liquid homogenization. The table Th cell is undetermined. The greisen discussion on p. 97 also lists the higher interval.'),
        (6,'left · greisen I','','250–280','Editorial link to the pseudosecondary group by host, timing and interval. No separate cation assignment in this paragraph.'),
        (6,'left · beryl','Na dominant','240–320','Prose lists methane and carbon dioxide with rare nitrogen and hydrogen.'),
        (6,'left · beryl','','250–280','CO₂ to gas at 28–30 °C. Calculated CO₂ density 0.34–0.42 g/cm³. Total Th is a different measurement.'),
        (6,'left · beryl','','','Inclusions cracked during heating. The text tentatively suggests silicates and an unidentified dark phase. No usable Th.'),
        (6,'left · beryl','','140–190','The prose names methane as a minor gas. The table ends with CH and no subscript. Retain both readings.'),
        (6,'right · veins III','K, Na','285–325','Gas description includes carbon dioxide, methane and hydrogen sulfide, with rare nitrogen and hydrogen. No VL panel identified for this group.'),
        (6,'right · veins III','','295–310','CO₂ to gas at 14–27 °C. Calculated CO₂ density 0.15–0.27 g/cm³. The English caption calls this VL, the Russian caption and table VLC.'),
        (6,'right · veins III','','365–390','The figure labels NaCl/KCl beside a solid. The table gives 43.8–46.4 wt% NaCl equivalent. Neither establishes the Na to K ratio.'),
        (6,'right · veins III','K, Na','190–260','Methane and carbon dioxide. The text presents the eutectic endpoints in decreasing order.'),
        (6,'right · veins IV to p. 96 left','K, Na','340–350','CO₂ dominant, with methane and hydrogen sulfide and rare nitrogen and hydrogen. Text continues over the page break.'),
        (7,'left · veins IV','','','The authors describe a liquid CO₂ rim forming on cooling in some VL inclusions. The table distinguishes VLC. CO₂ Th −7 to −6 °C, calculated density about 0.08 g/cm³. No independent total Th given here.'),
        (7,'left · veins IV to right','K, Na','205–245','The authors infer the chlorides from similar eutectic temperatures. The ice interval and salinity continue in the next column.'),
        (7,'right · greisen to p. 97 left','Na, K','285–325','The prose qualifies H₂S as occasional. Table gives H₂S without a qualifier.'),
        (8,'left · greisen','','300–320','CO₂ to gas at 9–12 °C, calculated density 0.13–0.14 g/cm³. The prose describes liquid CO₂ forming on cooling in a subset of VL.'),
        (8,'left · greisen','','310–330','VLS with methane and carbon dioxide. The photograph also labels NaCl/KCl.'),
        (8,'left · greisen','Na, K, Fe','240–260','Eutectic range and cations are discussed for pseudosecondary quartz inclusions.'),
        (8,'left · topaz','','290–350','The prose says H₂S is rare. Table and panel use an unqualified plus sign.'),
        (8,'left · veins','','300–360','Carbon dioxide and methane in primary quartz inclusions. This is a vein group, distinct from greisen quartz.'),
        (8,'left · AG-1 to right','K, Na, Mg','220–285','The prose gives −9 to −8 °C for the eutectic where the table says undetermined. Only an inferred chloride system.'),
        (8,'right · AG-1','','240–260','The CO₂ homogenization and about 0.09 g/cm³ calculated density distinguish the carbonic group. The paragraph does not explicitly assign the VLC code.'),
    ]
    # Cyrillic panel letters, printed scale bars (not inclusion diameters) and annotations.
    panels=[
        (6,'а',20,'CO₂ gas + liquid',''),
        (7,'б',30,'CO₂+CH₄','Silicate phase?'),
        (7,'в',30,'CO₂+CH₄','Ore mineral?'),
        (1,'г',20,'CH₄+CO₂±N₂',''),
        (10,'д',15,'CO₂ gas + liquid',''),
        (11,'е',25,'CO₂+CH₄+H₂S±N₂','NaCl/KCl'),
        (13,'ж',20,'CO₂+CH₄+H₂S±N₂±H₂',''),
        (14,'з',20,'CO₂ gas + liquid',''),
        (18,'и',20,'CO₂+CH₄','NaCl/KCl'),
        (20,'к',15,'CO₂+CH₄+H₂S',''),
        (21,'л',30,'CO₂+CH₄',''),
        (22,'м',15,'CO₂±CH₄',''),
    ]
    readings=fluids()
    assert len(notes)==len(readings)
    prose=[]
    for v,(n,loc,ions,temp,text) in zip(readings,notes):
        end=7 if v['table_row'] in (13,15) else 8 if v['table_row']==16 else 0
        prose.append(dict(table_row=v['table_row'],study=v['study'],sample=v['sample'],host=v['host'],
            timing=v['timing'],phase=v['phase'],table_Th_C=v['Th_C'],prose_Th_C=temp,
            inferred_chloride_cations=ions,note=text,locator=f'p. {89+n} · {loc}',page_url=url(red,n),
            page_sha256=fingerprint(red,n),continued=url(red,end) if end else '',
            continued_sha256=fingerprint(red,end) if end else '',table_url=v['table_url'],pdf_sha256=v['pdf_sha256']))
    figures=[]
    for j,(row,letter,bar,gas,solid) in enumerate(panels):
        v=readings[row-1]
        assert v['timing']=='primary'
        figures.append(dict(panel=letter,grid_row=j//3+1,grid_column=j%3+1,scale_bar_um=bar,
            gas_label=gas,solid_label=solid,deposit=v['deposit'],host=v['host'],phase_table=v['phase'],
            phase_caption_ru=v['phase'],phase_caption_en='VL' if letter=='д' else v['phase'],
            candidate_table_row=row,scope='Group comparison only. No individual sample, measurement or pit assignment.',
            image=url(red,9),caption=url(red,10),caption_sha256=fingerprint(red,10),pdf_sha256=sha(red)))
    return prose,figures

def collect():
    import international as m
    from followup import record,reading
    for _,__,src,___,box,name,*_ in sites:
        m.study(src,name,'Russia','Redina, Mokrushnikov & Redin (2019) · Kukulbey · 10.18799/24131830/2019/9/2258',
                url(red,7),'p. 96, count data lines from 1. Sample context pp. 94, 96–97.',[(base/red).as_posix()],url(red,7).split('#')[0])
    m.study('Ontoev64','Bukuka and Belukha','Russia','D. O. Ontoev (1964) · Fersman Museum Transactions 15, 134–153',
            url(on,4),'pp. 135–137, Fig. 2 and text on bismuthinite generations',[(base/on).as_posix()],url(on,4).split('#')[0])
    for d in fluids():
        get=lambda k:'' if d[k]=='н.о.' else d[k]
        obs=f"{d['phase']} · {d['assemblage']} · Raman {d['Raman_gas']} · ± conditional"
        row=record(d['host'],d['study'],'p. 96 · table row '+str(d['table_row']),d['sample'],obs,
                   'Microthermometry + Raman',kind=d['timing'],level='summary',
                   th_text=get('Th_C'),salt_text=get('wt_pct_NaCl_eq'),flag=d['qualification'],
                   basis='p. 96 type and host column, table notes. Group ranges. Gas identities only.')
        reading(row,'Gas assemblage',d['Raman_gas'],'qualitative','gas phase',method='Raman',
                qual='qualitative mixture',detail='Gas phase composition column. ± qualified, no concentrations.')

def trace():
    # Visual transcription. The OCR corrupts several digits in Fig. 2.
    rows=[]
    def add(file,p,loc,tag,evidence,limit):
        rows.append(dict(source=file,pdf_page=p,locator=loc,item=tag,evidence=evidence,limit=limit,
                         page_url=url(file,p),page_text_sha256=fingerprint(file,p),pdf_sha256=sha(file)))
    add(on,2,'p. 135','Bukuka • pits 18 and 19','Stockworks. Bismuthinite in quartz stringers specifically at pit 18.',
        'Most bismuthinite is in veins. Presence alone cannot fingerprint a pit.')
    for i,(tag,setting) in enumerate([
        ('80/55','I • vein 7'),('97/55','I • vein 7'),('677/57','I • vein 7'),
        ('644/57','II • vein 53'),('11/55','III • vein 3'),('554/56','III • vein 3'),
        ('558/56','III • vein 3'),('728/57','III • vein 3'),('729/57','III • vein 3'),
        ('10/55','IV • stockwork • pit 1'),('3/56','IV • stockwork • pit 18'),
        ('672/57','V • vein 2'),('675/57','V • vein 2'),('720/57','VI • vein 63')],1):
        add(on,4,'p. 137 • Fig. 2 column '+str(i),tag,setting,
            'Solid bismuthinite spectrum. No fluid composition or modern sample crosswalk. Figure spans multiple workings.')
    add(on,11,'p. 144 • galena','Pit 18 and veins','Galena association includes second-generation quartz and sphalerite.',
        'The author discusses several settings together. Buk-3 contains galena but lacks a pit ID.')
    add('museum20.pdf',4,'p. 56 • Figs. 3–4','56077 • 1953','Bukuka label. Secondary phases cut altered bismuthinite.',
        'No pit or 2019 code on the illustrated label. No match established to 3/56.')
    add(red,5,'p. 94 • Bukuka','Buk-4','Quartz vein with bismuthinite, pyrite and wolframite. Compare table rows 13–15.',
        'Host is quartz. No vein number or pit. A stockwork stringer cannot be identified from this description.')
    add(red,4,'p. 93 • Fig. 1 II','Bukuka','Regional study area only.','No sample coordinates or working-level key.')
    add('review25.pdf',6,'p. 8 • Fig. 3a','Bukuka','Map after Ontoev (1974) and Gaivoronsky (1995) distinguishes vein and stockwork zones.',
        'No pit-to-sample key. Seek the original mine plan and 2019 field register.')
    return rows

def register(put,table):
    file='tungsten88.pdf'
    meta=[]
    for no,(code,key,study,box,bounds,name,aliases,history) in enumerate(sites,1):
        x,y=centre(bounds)
        pos='Redina et al. (2019) Fig. 1, box '+box+' centre • kilometre scale • no pit, portal or sampling coordinates'
        loc='Rabchevsky (1988) p. 37 • '+name+' • '+aliases
        item=dict(site=code,name=name,aliases=aliases,country='Russia',commodity='Tungsten',evidence=history,
                  locator=loc,url=url(file,43),sha256=sha(file),study=study,longitude=x,latitude=y,
                  position=pos,map_url=url(red,4),map_sha256=sha(red),pixel_bounds=str(bounds),
                  calibration='1280 px long edge. x 127–718 = 116°30′–117° E. y 162–1104 = 51°20′–50°50′ N.')
        meta.append(item)
        put(code,'KUK',x,y,'Russia','Eastern Transbaikalia',name,'Historical working','Tungsten','','',
            url(file,43),'Tungsten',file=(base/file).as_posix(),sourceRow=no,locator=loc,position=pos,
            fields=[['Ore','Wolframite','Redina et al. (2019) p. 96, association notes']],kuk=item)
    table('Vugg-Kukulbey-mines.csv',meta)
    table('Vugg-Bukuka-trace.csv',trace())
    table('Vugg-Kukulbey.csv',fluids())

# Only reconcile explicit labels. Territorial attribution follows the source,
# even if a coordinate could be assigned differently today.
aliases={'Bahamas, The':'BS','Bolivia':'BO','Burma':'MM','Congo (Brazzaville)':'CG',
 'Congo (Kinshasa)':'CD',"Cote D'Ivoire":'CI','Czech Republic':'CZ','Iran':'IR',
 'Korea, North':'KP','Korea, South':'KR','Laos':'LA','Macedonia':'MK','Moldova':'MD',
 'Russia':'RU','Swaziland':'SZ','Syria':'SY','Taiwan':'TW','Tanzania':'TZ',
 'Turkey':'TR','Venezuela':'VE','Vietnam':'VN'}
def coverage(rows):
    from collections import Counter,defaultdict
    with (base/'country-list.csv').open(encoding='utf-8-sig') as f:
        names={r['Name']:r['Code'] for r in csv.DictReader(f)}
    lookup={**names,**aliases,'Kosovo':'XK'}
    counts=defaultdict(Counter)
    labels={}
    for r in rows:
        key=r[7]
        if key.startswith(('BC-','ON-','NODD-')):continue
        if r[3] in ('','Russia, Kazakhstan'):continue
        iso=lookup[r[3]]
        assert labels.setdefault(iso,r[3])==r[3]
        source='MRDS' if key.isdigit() else 'WU' if key.startswith('COM') else key.split('-')[0]
        counts[iso][source]+=1
        if not (r[4] or r[5] or r[14]):counts[iso]['missing']+=1
    assert len(set(names.values()))==249 and set(counts)<=set(names.values())|{'XK'}
    world=[]
    for name,iso in sorted(names.items())+[('Kosovo','XK')]:
        buckets=counts[iso]
        missing=buckets.pop('missing',0)
        n=sum(buckets.values())
        world.append(dict(code=iso,name=name,source_label=labels.get(iso,''),public_records=n,
                          no_commodity=missing,by_inventory=' · '.join(f'{k} {v}' for k,v in buckets.most_common()),
                          gap='No rows' if not n else 'Single inventory' if len(buckets)==1 else 'Multiple inventories'))
    return world
