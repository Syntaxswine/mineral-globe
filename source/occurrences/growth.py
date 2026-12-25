"""Reviewed local paragenesis. Each call is a claim, not a rule to extend to other sites."""
from pathlib import Path
import re,json,hashlib,xml.etree.ElementTree as et
from collections import Counter,defaultdict
from pypdf import PdfReader
import fieldwork,kukulbey,ivigtut

def build(index,sites,raw,terms,registry,ref,pul,audits,write,sha):
    rocks=defaultdict(list)
    for code,cid,mid,t in json.loads(Path('bc-geology.json').read_bytes()):
        if t:rocks[code].append((cid,mid,[' '.join(p.split()) for p in re.split(r'[\r\n]+',t) if p.strip()]))
    growth=defaultdict(list)
    rows=[];studyrows=[];sources={};inputs={}
    pdf={'Zingg25':'literature/grimsel/gnos25.pdf','Machow25':'literature/machow25.pdf','Gerstenegg':'literature/swiss85.pdf','Taymet-Cu':'literature/tay22.pdf','Rosia':'literature/enargite.pdf','tsumeb':'literature/tsumeb.pdf','Sims-Erebus':'literature/erebus22.pdf'}
    pdf['Ivigtut99']=ivigtut.pdf.as_posix()
    east={s[2]:kukulbey.red for s in kukulbey.sites}
    east['Ontoev64']=kukulbey.on
    pdf.update({k:(kukulbey.base/v).as_posix() for k,v in east.items()})
    def locality(src,code,study='',scope=''):
        nonlocal i,r,paper,limit,material
        i=index[src,code];r=sites[i];paper=study;limit=scope
        material={terms[k][0]for k in raw[i]}
        path='minfile-bc.accdb' if src=='BC' else pdf.get(study,'literature/'+study+'.xml')
        if path not in inputs:inputs[path]=sha(path)
        if study in pdf:
            if study=='Ivigtut99':
                assert inputs[path]==registry[study]['files'][0]['sha256']
                sources[study]=ivigtut.pages()
                return
            if study in east:
                assert inputs[path]==registry[study]['files'][0]['sha256']
                sources[study]={j:kukulbey.passage(east[study],j) for j in ([3,4] if study=='Ontoev64' else [5,7,8])}
                return
            if study=='Sims-Erebus':
                d=PdfReader(path)
                sources[study]={5:' '.join(d.pages[4].extract_text().split())}
                return
            assert inputs[path] in {f['sha256'] for f in registry['Taymet-textures' if study=='Taymet-Cu' else study]['files']}
            d=PdfReader(path)
            sources[study]={j:' '.join(d.pages[j-1].extract_text().split()) for j in ([16] if study=='Zingg25' else [38,77,105] if study=='Gerstenegg' else [4,5,6,9,14,15,16,17,23] if study=='Rosia' else [7] if study=='Taymet-Cu' else [2])}
            return
        if src!='BC' and study not in sources:
            sources[study]={}
            for sec in et.parse(path).getroot().iter('sec'):
                if not sec.get('id'):continue
                for j,p in enumerate(sec.findall('p'),1):
                    sources[study][sec.get('id').split('-')[0],j]=' '.join(''.join(p.itertext()).split())
    i=r=paper=limit=material=None
    def edge(a,b,kind,loc,context,early='',late='',extra='',model=''):
        assert a!=b and {a,b}<=material,(r,a,b)
        src,code=r[4:6]
        if src=='BC':
            ((cid,mid,ps),)=rocks[code]
            path='minfile-bc.accdb';url=ref(r);p=ps[loc-1]
            pin=f'Capsule geology ¶{loc} · C08_ID {cid} · MINFILE_ID {mid}'
        elif paper=='Ivigtut99':
            path=pdf[paper];url=ivigtut.paper+'#page='+str(loc);p=sources[paper][loc]
            pin=f'Pauly & Bailey (1999) · p. {loc-1} · PDF p. {loc}'
        elif paper in east:
            path=pdf[paper];url=kukulbey.url(east[paper],loc);p=sources[paper][loc]
            credit,offset=('Ontoev (1964)',133) if paper=='Ontoev64' else ('Redina et al. (2019)',89)
            pin=f'{credit} · p. {loc+offset} · PDF p. {loc}'
        elif paper=='Sims-Erebus':
            path=pdf[paper];url=fieldwork.erebus;p=sources[paper][loc]
            pin='Sims et al. · p. 239 · Fig. 2 · BSE and Ca maps'
        elif paper=='Taymet-Cu':
            path=pdf[paper];url=registry['Taymet-textures']['url'];p=sources[paper][loc]
            pin='Lesnov et al. (2025) · p. 84 · PDF p. 7'
        elif paper in pdf:
            path=pdf[paper];url=registry[paper]['url'];p=sources[paper][loc]
            pin='Table 5 p. 16' if paper=='Zingg25' else f'Mineralogy p. {loc}' if paper=='Machow25' else f'ETH thesis p. {loc-11} · PDF p. {loc} · Gerstenegg' if paper=='Gerstenegg' else f'ETH manuscript p. {loc}' if paper=='Rosia' else 'Abstract p. 79 · PDF p. 2'
        else:
            path='literature/'+paper+'.xml';url=registry[paper]['url']
            section,j=loc
            p=sources[paper]['sec'+section.replace('.','dot'),j]
            pin=f'§{section} ¶{j}'
        if extra:pin+=' · '+extra
        order='unordered' if kind in ['Shared stage','Rim contact','Mixed order','Enclosed grain','Conflicting descriptions'] else 'tentative' if kind in ('Tentative','Typical sequence','Overlapping stages') else 'earlier to later'
        ident=f'{src}/{code}/{len(growth[i])+1:02}'
        digest=hashlib.sha256(p.encode()).hexdigest()
        if paper in east:
            stems=dict(quartz='кварц',beryl='берилл',topaz='топаз',bismuthinite='висмутин',wolframite='вольфрамит',
                       sphalerite='сфалерит',pyrite='пирит',chalcopyrite='халькопирит',galena='галенит',molybdenite='молибденит')
            assert all(stems[k] in p.lower() for k in (a,b)),(a,b,loc)
        elif paper=='Taymet-Cu':
            stems=dict(native_copper='мед',quartz='кварц',datolite='датолит',calcite='кальцит',
                       feldspar='полевого',cuprite='куприт',chrysocolla='хризоколл',malachite='малахит')
            assert all(stems[k] in p.lower() for k in (a,b))
        else:assert len(p)>30 and (a.replace('native_','') in p.lower() or b.replace('native_','') in p.lower())
        generation=dict(id=ident,a=a,b=b,kind=kind,order=order,context=context,early=early,late=late,
                        pin=pin,url=url,model=model,study=paper,limit=limit)
        growth[i].append(generation)
        rows.append([ident,src,code,r[2],r[3],ref(r),a,early,b,late,order,kind,model,context,pin,url,path,inputs[path],digest,paper,limit])
    def bc(code,*args):locality('BC','BC-'+code,*args)
    locality('MED','62220','geosciences8120444',
             'Table 3 identifies host stages. Secondary inclusions postdate host growth. Check §§4.5 and 5 before interpreting a growth fluid.')
    edge('quartz','sphalerite','Stage order',('4.1',1),'Sphalerite belongs to the hydrothermal assemblage superimposed on retrograde skarn. Quartz recurs.','Retrograde','Hydrothermal ore','Fig. 4 · §4.5 ¶3–4')
    edge('quartz','sphalerite','Shared stage',('4.1',1),'The hydrothermal specimen contains both minerals. Their internal order is unresolved.','Syn-ore','Hydrothermal ore','Fig. 6b · §4.5 ¶4')
    edge('galena','pyrite','Shared stage',('4.1',1),'Open-space hydrothermal assemblage. No order assigned within the specimen.','Hydrothermal ore','Hydrothermal ore','Fig. 6c')
    edge('galena','sphalerite','Shared stage',('4.1',1),'Both appear in the reflected-light image of hydrothermal mineralization.','Hydrothermal ore','Hydrothermal ore','Fig. 6e')
    edge('quartz','calcite','Stage order',('4.5',5),'The authors separate ore-stage quartz from post-ore calcite. Other quartz and carbonate generations occur.','Syn-ore','Post-ore','¶4 · Table 3 · Fig. 6d')
    for ore in ['sphalerite','galena']:
        edge(ore,'calcite','Stage order',('4.5',5),'Bladed calcite belongs to the post-ore stage. This concerns that generation only.','Hydrothermal ore','Post-ore','§4.1 ¶1 · Figs. 4, 6d')
    locality('MRDS','10055807','min12010024',
             'Table 3 describes scheelite inclusions. Fractures complicate primary versus later trapping (§4.2 ¶1, 8). No assignment to a replacement front.')
    edge('wolframite','scheelite','Replacement',('4.1',2),'Scheelite invades cracks and cleavage surfaces in wolframite. Replacement ranges from partial to complete.','Relict','Replacement','Figs. 2a–c, 3')
    locality('MED','34713','geosciences12060236',
             'Quartz analyses in Tables S1 and S3. No beryl fluid assigned. §5.2 ¶3 offers alternative timings relative to scheelite.')
    edge('quartz','beryl','Overgrowth',('4.1',1),'In the selected cavity specimen, emerald grew on the quartz surface along the c-axis. Scope is the sampled vein.','Substrate','Emerald','Document S4 · Fig. 2A')
    locality('Paper','ZKN002','min14020176',
             'ZKN002 · primary quartz summaries. Table 2 groups measurements by vein type. Salinity is NaCl equivalent. Table 4 isotope comparisons share a sample prefix only.')
    for vein,peers in [('a',['chalcopyrite','galena','sphalerite']),('b',['galena','sphalerite']),('c',['calcite','galena'])]:
        for peer in peers:
            edge('quartz',peer,'Shared stage',('4',1 if vein=='a' else 2),
                 'Same North Pulang vein class. Fig. 4 groups assemblages by vein type. No relative age inferred from the letters or physical contact assigned to a specific chip.',
                 'Vein '+vein,'Vein '+vein,'Figs. 2–4 · Tables 1–2 · §5 ¶1')
    locality('Paper','Erebus','Sims-Erebus',
             'Magmatic melt inclusions in phonolitic feldspar. Do not treat these as aqueous fluids or use the simulator K endmember as an analysis.')
    for a in ['apatite','magnetite']:
        edge(a,'feldspar','Enclosed grain',5,'The grain lies within anorthoclase. Inclusions occur along growth zones. Enclosure alone does not establish which mineral began growing first.',
             'Included grain','Anorthoclase host','pp. 238–240 · magmatic')
    locality('Paper','Pohled-W','min14060610',
             'Table 1 records Po samples by host and inclusion class. No analysis is assigned to an individual contact or a particular calcite subgeneration.')
    for b in ['wolframite','scheelite','arsenopyrite','pyrite']:
        edge('molybdenite',b,'Overgrowth',('4.1.1',7),'The authors describe growth on molybdenite. Sulfide overgrowths are exceptional in this vein.','Early streaks','Overgrowth','Fig. 9c–d')
    for b in ['scheelite','pyrite','calcite']:
        edge('wolframite',b,'Replacement',('4.1.1',1),'Scheelite is the dominant replacement product. Pyrite and calcite also replace parts of the earlier laths.','Earlier laths','Replacement','Fig. 3a–b')
    edge('quartz','calcite','Stage order',('6',1),'The dominant gangue changes from quartz to calcite through the vein history.','Early gangue','Late fill','§4.1.2 ¶13')
    edge('scheelite','calcite','Stage order',('6',2),'Early scheelite and late calcite mark opposite ends of the reported cooling history.','Early','Late','§5.3 · Table 1')
    locality('Paper','Corrida','min11020144',
        'Only quartz hosts the reported fluids. Table 6 totals 58 measurements versus 55 inclusions in §4.2. Quartz types overlap in temperature. No thermal group is identified for the Raman inclusion.')
    edge('sphalerite','acanthite','Fracture fill',('4.1',5),'Acanthite grows around sphalerite and enters its fractures.',extra='Fig. 4e–f')
    edge('sphalerite','naumannite','Fracture fill',('4.1',5),'Naumannite grows around and penetrates sphalerite along fractures.',extra='Fig. 4e–f')
    edge('chalcopyrite','sphalerite','Enclosed grain',('4.1',5),'Fine chalcopyrite occurs inside some sphalerite. No order assigned.',extra='Fig. 3c')
    edge('galena','acanthite','Overgrowth',('4.1',6),'Fig. 3a identifies acanthite growth on galena. Fig. 3b also shows enclosed tablets. Direction limited to the coating.',extra='Fig. 3a caption, compare 3b')
    edge('clausthalite','naumannite','Shared stage',('4.1',6),'The authors pair these selenides in grey quartz. Their relative order is open.')
    edge('quartz','feldspar','Shared stage',('5',2),'Light quartz occurs with adularia in the earliest aggregate type. No order within that aggregate.','Type 1','Adularia',extra='Fig. 2a–b and §4.1 ¶2')
    edge('quartz','galena','Shared stage',('5',2),'Galena predominates in the second quartz assemblage. The type sequence follows the authors’ model.','Type 2','Type 2 assemblage',extra='Fig. 2c–d')
    for k in ('clausthalite','naumannite'):
        edge(k,'quartz','Enclosed grain',('4.1',6),k.capitalize()+' is dispersed in grey quartz. The Type 3 assignment follows the grey quartz description in §5 ¶2.','', 'Type 3',extra='§4.1 ¶7 and §5 ¶2')
    edge('anglesite','acanthite','Shared stage',('5',1),'These occur together in the third association. Acanthite is also reported in the first association. No universal order.','Association 3','Association 3')
    locality('Paper','Taymet','Taymet-Cu',
        'Same deposit and 700 kg specimen context. Separate fragments. Bulk copper gas cannot date the grains or characterize the pore fluids. Late hydrothermal versus surface oxidation remains open.')
    for k,name in [('quartz','Quartz'),('datolite','Datolite'),('calcite','Calcite'),('feldspar','K-feldspar')]:
        edge(k,'native_copper','Enclosed grain',7,name+' occurs as solid inclusions in the copper. No crystallization order assigned.',extra='Conclusion 2')
    for k in ('chrysocolla','malachite'):
        edge('calcite',k,'Fracture fill',7,k.capitalize()+' fills cleavage cracks in calcite. A deformation twin control is less certain.',extra='Left column before conclusions · Fig. 5d')
    edge('cuprite','chrysocolla','Replacement',7,'The authors identify chrysocolla replacing cuprite locally.',extra='Left column before conclusions · Fig. 5c')
    edge('cuprite','malachite','Tentative',7,'Rare veinlets and cuprite-lined pores suggest earlier cuprite. Malachite is discussed together with chrysocolla.',extra='Left column before conclusions')
    locality('Paper','Bytiz-19','min12121539',
             'Table 1 names quartz generations. Mixed P/PS classifications are preserved. Q-3 cuts Q-2 and both cut Q-1. Q-4 occurs in Q-1 cavities and at dolomite veinlet margins. No relative age is assigned within substage 5.')
    edge('arsenopyrite','quartz','Shared stage',('5.2.1',1),'The earliest vein includes arsenopyrite and the first quartz.','Early vein','Q-1','§2 ¶7')
    for q in ['Q-2','Q-3']:
        edge('arsenopyrite','quartz','Stage order',('5.1',2),'Arsenopyrite and Q-1 occur in the first substage. Q-2 and Q-3 occur in the next. Q-3 cuts Q-2.','Early vein',q,'§4.2 ¶1 · §5.2.1 ¶1 · Figs. 4, 26')
    edge('quartz','dolomite','Crosscut',('4.2',1),'Dolomite-bearing veinlets transect the earliest quartz.','Q-1','Veinlet','Fig. 4')
    edge('dolomite','quartz','Shared stage',('4.2',1),'Q-4 occurs at dolomite veinlet margins and in Q-1 cavities. The authors place Q-4 and dolomite–ankerite in substage 5. The margin position alone gives no growth order.','Veinlet · substage 5','Q-4','Fig. 4F · §5.1 ¶2 · Fig. 26')
    carbonates={'siderite':'Substage 4','dolomite':'Dolomite–ankerite series · substage 5','calcite':'Substage 6'}
    for a,b in [('siderite','dolomite'),('dolomite','calcite')]:
        edge(a,b,'Stage order',('5.1',1),'The middle interval refers to the dolomite–ankerite series. Dolomite is the atlas lookup key for this series. No endmember is assigned.',carbonates[a],carbonates[b],'Fig. 26')
    locality('MED','144055','min14111166','Table 1 records quartz in Stages II and III. Earlier VMS rows without a matched host sample are excluded.')
    for sulfide in ('pyrite','chalcopyrite','sphalerite'):
        edge(sulfide,'quartz','Stage order',('3.2',2),'The layered VMS assemblage predates the epithermal quartz veins. The sulfide can recur.','Stage I','Stage II','¶1–3 · Fig. 4')
    for b in ('chalcopyrite','sphalerite'):
        edge('quartz',b,'Crosscut',('3.2',3),'Later quartz-bearing sulfide veins cut Stage II veins.','Stage II','Stage III','Fig. 4e–g')
        edge('pyrite',b,'Replacement',('3.2',4),'Sulfides invade fractures and cavities in Stage III pyrite.','Py3','Stage III','Fig. 4h')
        edge('quartz',b,'Shared stage',('3.2',3),'Members of the cutting veins. Their internal order is unresolved.','Stage III','Stage III','¶4 · Fig. 4')
    locality('MED','6469','min14050485','Six Rb–Sr samples from ore-bearing quartz veins (§4, Table 1). The sample table does not number individual quartz stages.')
    for b in ['sphalerite','galena']:
        edge('pyrite',b,'Stage order',('3',5),'Early pyrite predates the main ore assemblage. Pyrite also occurs during both later stages.','I · pre-ore','II · main','Fig. 3')
        edge('quartz',b,'Shared stage',('3',5),'The main ore assemblage includes quartz and both lead and zinc sulfides.','II · main','II · main','Fig. 3')
        edge(b,'calcite','Stage order',('3',5),'Calcite characterizes the late assemblage, which also carries renewed sulfides.','II · main','III · late','Fig. 3')
    locality('MED','2387','min13121537','Host summaries in Table 5 do not resolve individual early or late retrograde calcite generations.')
    for a in ('diopside','wollastonite'):
        edge(a,'vesuvianite','Replacement',('4.4',7),'The brown Mg-rich vesuvianite variety replaces earlier skarn minerals.','Skarn','Brown vesuvianite','Fig. 11a')
    edge('sphalerite','arsenopyrite','Tentative',('4.4',8),'The text describes arsenopyrite growing on a sphalerite–chalcopyrite assemblage. The caption places arsenopyrite inside chalcopyrite. An isolated sphalerite contact is unresolved.','Mixed assemblage','Reported overgrowth','Fig. 12d and caption')
    edge('chalcopyrite','arsenopyrite','Conflicting descriptions',('4.4',8),'The text describes arsenopyrite growing on the sphalerite–chalcopyrite assemblage. The caption places arsenopyrite inside chalcopyrite. The two descriptions do not establish a unique sequence.','Mixed assemblage','Arsenopyrite grain','Fig. 12d and caption')
    for b in ('molybdenite','calcite'):
        edge('scheelite',b,'Stage order',('4.4',4),'The late prograde scheelite assemblage precedes the early retrograde mineralization.','Late prograde','Early retrograde','¶6–8')
    edge('molybdenite','calcite','Stage order',('4.4',8),'Main molybdenite deposition predates the late retrograde calcite assemblage. Earlier calcite also occurs.','Main · early retrograde','Late retrograde','¶9–10')
    locality('MED','68257','Rosia',
        'Table 3 identifies the hosts. Check Figs. 1–4 for timing. Later trails in porphyry quartz cannot represent its original growth fluid. No individual assay is tied to the pictured vug.')
    for k in ('pyrite','enargite'):
        edge('quartz',k,'Crosscut',4,'A high-sulfidation vein offsets an earlier purple quartz vein. The cutting vein contains pyrite and enargite.','Porphyry quartz','Epithermal vein','Fig. 1b')
    for k in ('quartz','enargite'):
        edge('pyrite',k,'Overgrowth',4,'In the photographed cavity, both quartz and enargite grew on pyrite. The caption does not number the generations.','Vug substrate','Vug overgrowth','Fig. 1e')
    edge('quartz','pyrite','Stage order',23,'The text places Quartz-1 before sulfide precipitation in the high-sulfidation veins. The diagram identifies the first pyrite interval.','Quartz-1','Pyrite-1','Figs. 2, 3a · p. 9 Fig. 4a–c · p. 6')
    edge('pyrite','quartz','Stage order',9,'Fig. 4a timing bars only. A second quartz generation follows the first pyrite stage. The authors distinguish the two quartz hosts in Table 3.','Pyrite-1','Quartz-2','Fig. 4a,d')
    edge('quartz','pyrite','Shared stage',9,'Fig. 4a timing bars only. The intervals of the second quartz and pyrite generations overlap. This alone does not establish a shared fluid.','Quartz-2','Pyrite-2','Fig. 4a,d–e')
    edge('pyrite','enargite','Shared stage',9,'The enargite interval overlaps zoned pyrite. Some enargite occurs inside pyrite and some grows freely in cavities.','Pyrite-2','Enargite','Fig. 4a,e–g · §5.2')
    edge('enargite','pyrite','Stage order',9,'Fig. 4a timing bars only. The late opaque pyrite rim follows the enargite interval. No inclusion readings assigned to that rim.','Enargite','Pyrite-3','Fig. 4a · p. 6 · Fig. 3')
    locality('MED','2428','tsumeb',
        'Page 78 reports no thermal measurement for cerussite and notes possible leakage. No generation assigned. Isotope estimates are separate.')
    for a in ('smithsonite','cerussite'):
        for b in ('azurite','malachite'):
            edge(a,b,'Stage order',2,'Generalized carbonate sequence cited from Keller. Some analyzed cerussite specimens depart from this order.','Generally early','Generally later','Keller 1984 as cited by Gilg et al.','General sequence')
    for b in ('azurite','malachite'):
        edge('cerussite',b,'Mixed order',2,'In the analyzed material, cerussite can also grow on or alongside the copper carbonates. The authors do not separate those cases by specimen.','Exceptions','Copper carbonate','Carbonate discussion','Specimen exceptions')
    bc('093A  001','Boss-D','Table XII δD is a locality and host lead only. The molybdenite separates cannot be assigned to a specific pulse here.')
    edge('epidote','molybdenite','Stage order',6,'An early epidote–chlorite assemblage predates ore. Hydrothermal biotite separates at least two molybdenite pulses.','Pre-ore','Ore interval','¶5, 7')
    edge('epidote','molybdenite','Shared stage',6,'A second epidote–chlorite stage overlaps mineralization. No individual molybdenite pulse is specified.','Syn-ore','Ore interval','¶5, 7')
    bc('094E  026')
    edge('chalcopyrite','chalcocite','Coating',11,'In the oxidized A vein, chalcocite forms a thick coating on chalcopyrite.','Substrate','Thick coat')
    for a,t in [('chalcocite','Thick coat'),('chalcopyrite','Substrate')]:
        edge(a,'covellite','Coating',11,'A thin covellite film covers both minerals in the oxidized A vein.','%s'%t,'Thin film')
    bc('082KNW212')
    for a in ['pyrite','sphalerite']:
        edge('quartz',a,'Crosscut',8,'Massive sulfide veins transect the earlier quartz veins.','Vein','Massive vein')
        for b in ['galena','tetrahedrite']:
            edge(a,b,'Replacement',8,'Polished sections show galena and silver-bearing tetrahedrite cutting and replacing earlier grains.','Early grains','Replacement')
    bc('082FNW028')
    edge('sphalerite','siderite','Cement',7,'Yellow siderite cements fragments of brecciated sphalerite.','Breccia','Cement')
    for b in ['pyrite','galena']:
        edge('sphalerite',b,'Crosscut',7,'Pyrite veinlets with minor galena cut the massive ore. No order assigned relative to the cement.','Massive ore','Veinlets')
    bc('082FSW257')
    edge('galena','cerussite','Replacement',4,'Veinlets show irregular replacement contacts in the oxidized zone.')
    for b in ['chalcocite','covellite']:edge('tetrahedrite',b,'Replacement',4,'Both copper sulfides locally consume nearly all of the tetrahedrite. No order assigned between them.')
    bc('082FNW172')
    edge('galena','cerussite','Replacement',2,'Surface alteration consumes galena.')
    bc('082FSW018')
    edge('galena','anglesite','Coating',4,'Thin anglesite films enclose galena nodules within earthy limonite.')
    bc('092L  013')
    edge('quartz','calcite','Replacement',3,'Localized replacement of quartz by calcite.')
    bc('092B  017')
    edge('calcite','dolomite','Replacement',3,'Thin sections show partial dolomitization of the carbonate cement.','Cement','Partial replacement')
    bc('092B  080')
    edge('magnetite','pyrite','Stage order',5,'Lower Bluebell gangue sequence. Specularite occurs earlier in the reported series.')
    edge('pyrite','chalcopyrite','Replacement',5,'Chalcopyrite replaces the preceding gangue assemblage in the massive ore at Lower Bluebell.')
    bc('093N  194')
    edge('native_copper','cuprite','Coating',23,'Cuprite covers native copper surfaces.')
    bc('082FSW111')
    edge('arsenopyrite','magnetite','Rim contact',7,'Magnetite adjoins grains or wraps around them. A rim alone leaves growth versus reaction unresolved.','Core','Rim')
    bc('093B  012')
    for a in ['pyrite','chalcopyrite']:
        edge(a,'chalcocite','Replacement',7,'Gibraltar district description of secondary enrichment by coating and replacement.','Sulfide','Enrichment')
    bc('093M  001')
    for b in ['pyrite','quartz']:
        edge('chalcopyrite',b,'Stage order',6,'Western orebody only. A later alteration assemblage overprints biotite-bearing ore and also contains chalcopyrite.','Early potassic','Overprint')
    bc('104B  034')
    edge('chalcopyrite','pyrite','Crosscut',24,'2016 discovery zone. Later narrow pyrite veins cut pyrrhotite veins with minor chalcopyrite.','Early veins','Narrow veins')
    bc('092L  046')
    for a in ['chalcopyrite','pyrite']:
        for b in ['calcite','sphalerite']:
            edge(a,b,'Crosscut',5,'East side only. Calcite–sphalerite veins cut a massive sulfide assemblage containing pyrite and chalcopyrite.','Massive ore','Later veins')
    bc('094E  050')
    edge('quartz','calcite','Typical sequence',6,'Calcite commonly fills earlier quartz veins and breccia matrix. Quartz and calcite can also mix within a single stage.','Earlier veins','Common late fill')
    edge('pyrite','sphalerite','Tentative',9,'Some corroded grains suggest replacement. The survey expresses uncertainty.')
    bc('082FSW135')
    edge('pyrite','sphalerite','Tentative',9,'Sphalerite in coarse pyrite may be a replacement. Interpretation is tentative.')
    bc('092O  023')
    edge('calcite','cinnabar','Tentative',3,'The survey proposes deposition after widespread calcite veining. Relative age remains uncertain.')
    bc('092HNW007')
    def lad(a,b,kind,note,x,y,model='Shearer 1982'):
        edge(a,b,kind,11,note,x,y,model=model)
    lad('magnetite','arsenopyrite','Stage order','Earliest magnetite may be unrelated to ore. This sequence permits some overlapping deposition.','1','2','Kayira 1975')
    lad('arsenopyrite','pyrite','Overlapping stages','Kayira lists arsenopyrite before pyrite. Deposition of arsenopyrite, pyrite and pyrrhotite partly overlaps.','2','3','Kayira 1975')
    lad('sphalerite','chalcopyrite','Stage order','Late steps in the earlier reconstruction.','6','7','Kayira 1975')
    lad('magnetite','arsenopyrite','Stage order','Early magnetite may be unrelated to mineralization. A minor second generation is reported.','1','2')
    lad('arsenopyrite','pyrite','Stage order','In this reconstruction gold accompanies both stages.','2','3')
    lad('pyrite','magnetite','Stage order','Minor magnetite recurs after the pyrite-bearing stage.','3','4 · minor')
    lad('magnetite','chalcopyrite','Stage order','Traces of chalcopyrite and gold close this reconstruction.','4 · minor','5 · traces')
    locality('Paper','Ulug-Sair','min12060712',
        'Tables 3–4 refer to quartz. Vein IDs can cover many inclusions. Bulk chemistry cannot be assigned to a particular inclusion or to adjacent ore minerals.')
    for b in ('chalcopyrite','pyrite','galena'):
        edge('quartz',b,'Shared stage',('4.1',6),'Early ore veins carry these minerals together. Only chalcopyrite is specifically described in pockets in the quartz.','I','I','Fig. 5')
    edge('native_gold','pyrite','Shared stage',('4.1',7),'Intergrown gold and pyrite. The later overgrowing alloy is electrum and is kept separate.','I','I','Fig. 6')
    for a in ('pyrite','chalcopyrite'):
        edge(a,'hessite','Stage order',('4.1',6),'The authors place the sulfide assemblage before the telluride-bearing veins. Earlier sulfides can recur.','I','II','§4.1 ¶1,9 · Fig. 3')
    edge('quartz','hessite','Stage order',('4.1',1),'Quartz of early ore veins predates hessite in the telluride substage. Quartz also recurs in that substage.','I','II','¶6,9 · Fig. 3')
    for b in ('acanthite','hessite'):
        edge('quartz',b,'Shared stage',('4.2',9),'Veins 40 and 41 only. Mineralization and inclusions were described together. The order within these veins is unclear.','II','II','Fig. 9')
    edge('quartz','native_gold','Shared stage',('4.1',9),'Gold occurs with quartz in second-substage veins. Its relationship to individual inclusions is unknown.','II','II','Fig. 7')
    edge('hessite','chalcocite','Enclosed grain',('4.1',11),'Micron-scale hessite occurs inside chalcocite. The geometry alone cannot rule out later exsolution.','II','II','Fig. 7')
    edge('naumannite','bornite','Enclosed grain',('4.1',15),'Fine intergrowths with tiemannite occur inside bornite. No independent age established.','II','II','Fig. 7')
    edge('native_gold','hematite','Stage order',('4.1',1),'The model places the chlorite–hematite–quartz assemblage after the productive substages.','II','Post-ore','¶9 · Fig. 3')

    locality('Paper','Svetlinsk','min10010037',
        'Only the matching Q generation is linked. Tables 3–4 contain separate gas and elemental analyses. The trapping age of each inclusion is unclassified.')
    for gen,where in [('Q1a','marble'),('Q1b','metaterrigenic rocks')]:
        edge('quartz','pyrite','Shared stage',('2',7),'Early quartz in '+where+' belongs to the disseminated stage. Pyrite recurs later.',gen,'Disseminated','Fig. 4')
        edge('quartz','scheelite','Stage order',('2',7),'The early quartz in '+where+' predates the scheelite-bearing vein stage.',gen,'Vein stage','Fig. 4d')
    edge('pyrite','scheelite','Crosscut',('2',7),'The scheelite-bearing veins cut disseminated pyrite in the photographed exposure.','Disseminated','Vein stage','Fig. 4d')
    for b in ('pyrite','scheelite'):
        edge('quartz',b,'Shared stage',('2',7),'Associated in the second-stage veins. No internal order assigned.','Q2','Vein stage','Fig. 4d')
    edge('quartz','native_gold','Crosscut',('2',8),'Fractures in pre-existing vein quartz received the productive gold–telluride assemblage. Gold also occurs earlier.','Q2','Main ore','¶7 · Fig. 4')
    edge('quartz','native_gold','Shared stage',('2',7),'The authors assign milky Q3 to the productive stage, which contains several separate pulses.','Q3','Main ore','¶8 · Fig. 4')
    edge('scheelite','quartz','Stage order',('2',7),'Second-stage scheelite precedes the productive milky quartz generation.','Vein stage','Q3')
    edge('native_gold','quartz','Stage order',('2',7),'Late clear quartz follows the ore sequence. Q3 chemistry is inapplicable here.','Main ore','Q4')

    locality('Paper','Prokop','min14010086',
        'Only Table 1 sample and rock matches at Prokop Stock. Table 5 gases and Table 6 leachates are separate measurements. KR-11 has poor charge balance. Later inclusions can postdate the host.')
    for mineral,samples in [('molybdenite','KNM-1, KR-8 and KR-11'),('fluorite','KR-8 and KR-12'),('cassiterite','KR-10'),('wolframite','KNM-1, KR-8, KR-10 and KR-12')]:
        edge('quartz',mineral,'Shared stage',('4.1',2),'The greisen assemblage includes both in '+samples+'. Grain order is unresolved.','Greisen','Greisen','Table 1 · Fig. 2')
    for a,b in [('molybdenite','quartz'),('cassiterite','quartz'),('wolframite','fluorite'),('quartz','fluorite'),('fluorite','quartz')]:
        edge(a,b,'Crosscut',('4.1',2),'Hydrothermal veins cut mineralized greisen at Prokop. The relationship applies to rock generations, not a photographed contact between the two grains.','Greisen','Hydrothermal vein','Table 1 · Fig. 2')
    edge('quartz','fluorite','Shared stage',('4.1',2),'KR-12 has distinct greisen and vein entries. These minerals share the vein entry.','Hydrothermal vein','Hydrothermal vein','Table 1 · KR-12')

    locality('Paper','Dobroe','min13010011',
        'Ore body 5 only. Table 2 combines primary and pseudosecondary gas analyses without quartz generation per row. Table 3 separates bulk samples. No assignment to a specific gold pulse.')
    for a in ('pyrite','arsenopyrite'):
        for b in ('chalcopyrite','galena'):
            edge(a,b,'Stage order',('2',9),'Two sulfide associations are distinguished. Order within each group is unresolved.','Early sulfides','Late sulfides','Fig. 3')
    edge('arsenopyrite','native_gold','Shared stage',('2',10),'Early gold intergrows with arsenopyrite and also occurs inside it. The same pairing recurs later.','Early sulfides','Early gold','Fig. 3a–c')
    edge('arsenopyrite','native_gold','Stage order',('2',10),'The later gold-bearing assemblage rims arsenopyrite at its boundary with quartz.','Early sulfides','Late gold','Fig. 3e')
    edge('quartz','native_gold','Rim contact',('2',10),'Late gold occurs at the quartz boundary. The quartz generation involved is unspecified.','Boundary','Late gold','Fig. 3e')
    for b in ('galena','native_bismuth'):
        edge('native_gold',b,'Shared stage',('2',10),'A late aggregate at the quartz–arsenopyrite contact. Its constituents have no assigned internal order.','Late gold','Late sulfides','Fig. 3e–f')

    locality('Paper','Pervomaiskoe','min9100572',
        'Quartz hosts both groups of individual inclusions. Table 5 gives group statistics only. §9(5) contradicts §7 for Mo. Neither vein grade implies an age.')
    edge('quartz','molybdenite','Shared stage',('5',1),'Both grades contain quartz and molybdenite. Separately, dry molybdenite veinlets intersect quartz veinlets in Fig. 5F. This geometry does not date the two grades.','Stockwork','Stockwork','§5 ¶2 · Fig. 5A–F')
    edge('molybdenite','fluorite','Shared stage',('5',1),'BSE panel e shows fluorite accompanying molybdenite and aikinite.','Stockwork','Stockwork','Fig. 6e')
    edge('molybdenite','beryl','Shared stage',('5',4),'Beryl touches molybdenite in panel d. Grain contact alone cannot establish order.','Stockwork','Stockwork','Fig. 6d')
    edge('wulfenite','molybdenite','Enclosed grain',('5',4),'Wulfenite within a layered molybdenite aggregate. Timing relative to the enclosing layers is unknown.','Stockwork','Stockwork','Fig. 6b')
    edge('chalcopyrite','pyrite','Enclosed grain',('5',4),'The BSE image shows small chalcopyrite inclusions within pyrite. The mechanism is unresolved.','Stockwork','Stockwork','Fig. 6f')
    edge('quartz','albite','Shared stage',('5',3),'Albite is a minor vein mineral. The authors give no individual age order.','Stockwork','Stockwork','Table 3')
    locality('Paper','Konduyak','min15030278',
        'Bulk GC–MS separates only. A matching drill interval does not date trapping. Table 1 labels one interval 510/88.7 while Figs. 6–7 use 510/88.5.')
    for b in ('pyrite','arsenopyrite'):
        edge('quartz',b,'Shared stage',('2',4),'Sulfides occur as small disseminations and veinlets in the quartz bodies. Internal timing is unresolved.','Ore veins','Ore veins','Fig. 2')
    locality('Paper','Shulu-S1','min12040410',
        'Tables 3 and 4 measure halite inclusions. The neighboring anhydrite was not analyzed in those tables. No link to individual Table 2 temperatures.')
    edge('halite','anhydrite','Shared stage',('3.1',1),'Columnar anhydrite occurs in transparent halite beds. Both minerals also occur in the thin clastic interbeds. The sequence within a bed remains unresolved.','S1 beds','S1 beds','Fig. 3 · §3.1 ¶2')
    locality('Paper','Hadamengou','min16010099',
        'Table 2 groups quartz samples by stage. Bulk release mixes inclusions. Aqueous extracts were diluted and cannot supply original brine concentrations.')
    edge('quartz','pyrite','Shared stage',('3.4',2),'Sparse cubic pyrite occurs in milky quartz veins.','Stage I','Stage I','Fig. 3g · Fig. 4a')
    edge('quartz','molybdenite','Stage order',('3.4',3),'Molybdenite-bearing veins occur along the centers or edges of veins from the first stage. The stage sequence supplies the order.','Stage I','Stage II','§3.4 ¶1–2 · Fig. 3g')
    for b in ('molybdenite','pyrite'):
        edge('quartz',b,'Shared stage',('3.4',3),'Fine sulfides occur in the second quartz veins. Timing within that interval is unresolved.','Stage II','Stage II','Fig. 3g')
    for b in ('pyrite','chalcopyrite','galena','sphalerite','native_gold'):
        edge('quartz',b,'Shared stage',('3.4',4),'The main gold stage contains smoky quartz and polymetallic sulfide aggregates. No individual contact is assigned.','Stage III','Stage III','Figs. 3h–i, 4c–d')
    edge('molybdenite','native_gold','Stage order',('3.4',4),'Molybdenite marks Stage II. The main gold assemblage follows. Scarce earlier gold is possible.','Stage II','Stage III','§3.4 ¶2–3')
    for a in ('quartz','pyrite','native_gold'):
        edge(a,'calcite','Stage order',('3.4',5),'Late carbonate veins cut or enclose earlier mineralized bodies. Calcite dominates the carbonate fraction. Timing applies to veins, without assuming individual grain contacts.','Stage III','Stage IV','§3.4 ¶4 · Fig. 3i')
    edge('quartz','calcite','Shared stage',('3.4',5),'Terminal veins contain quartz and carbonate. No quartz fluid data for this fourth stage in Table 2.','Stage IV','Stage IV','Fig. 3i')
    locality('Paper','Koka','min9040201',
        'Table 2 reports quartz extracts. Use ion columns only. Gas fractions require reconciliation with their printed units. The analyses cannot resolve individual grains.')
    for b in ('pyrite','chalcopyrite','galena','sphalerite','native_gold'):
        edge('quartz',b,'Shared stage',('3',5),'The first veins carry sulfides and gold. Gold between quartz and pyrite provides no internal growth order.','Stage I','Stage I','Fig. 3a–g')
    for a in ('galena','sphalerite','native_gold'):
        edge(a,'quartz','Stage order',('3',5),'The authors distinguish the first gold-bearing assemblage from the following sulfide-poor milky veins.','Stage I','Stage II','Fig. 3a–h')
    for b in ('chalcopyrite','pyrite'):
        edge('quartz',b,'Shared stage',('3',5),'Small amounts of sulfides recur in the milky quartz veins.','Stage II','Stage II','Fig. 3h')
    locality('Paper','Blagodatnoye','min11101090',
        'Table 2 Raman measurements and supplementary volatile peak areas are separate. Neither depth nor an inclusion type establishes the host generation. No assignment to a specific pulse.')
    edge('quartz','pyrite','Shared stage',('2',4),'Early pyrite accompanies quartz in the barren schists. Both minerals recur.','Pre-ore','Pre-ore')
    edge('pyrite','native_gold','Stage order',('2',5),'The pyrite of the barren stage predates gold-bearing mineralization. Ore-stage pyrite recurs.','Pre-ore','Ore','§2 ¶4')
    for a in ('quartz','arsenopyrite','pyrite'):
        edge(a,'native_gold','Shared stage',('2',5),'Quartz veins host the ore assemblage. Native gold intergrows with sulfides. Their internal growth order remains open.','Ore','Ore')
    for b in ('galena','sphalerite','chalcopyrite'):
        edge('native_gold',b,'Stage order',('2',5),'Early gold recrystallized in the waning base-metal assemblage. This order concerns the original gold generation.','Early gold','Waning ore')
    edge('quartz','fluorite','Shared stage',('2',6),'Some late quartz–carbonate veinlets carry fluorite.','Post-ore','Post-ore')
    edge('native_gold','fluorite','Stage order',('2',6),'Fluorite-bearing post-ore veinlets follow the gold-bearing interval.','Ore','Post-ore','§2 ¶5')
    locality('Paper','Machow','Machow25',
        'Mine-level comparison only. The 20 inclusion rows on the intergrown samples in Text-fig. 13 are held separately. No salt or gas result assigned to strontianite or native sulfur.')
    edge('strontianite','celestine','Stage order',2,'The authors describe older strontianite in the lower intergrown part of the pale-blue wedges. This order applies only to that habit.','Older intergrowth component','Pale-blue wedges','also Text-fig. 13')
    edge('native_sulfur','celestine','Enclosed grain',2,'Prismatic celestine encloses native sulfur. The occurrence alone leaves the relative growth order unresolved.','Enclosed sulfur','Prismatic','also Text-fig. 14')
    locality('Paper','Gerstenegg','Gerstenegg',
        'Quartz trail chronology is local to each chip. A trail can cut an older crystal. These measurements cannot date or establish the fluid of fluorite or adularia.')
    edge('quartz','fluorite','Overgrowth',105,'Pink fluorite sits on euhedral quartz in the fissure.','Euhedral quartz','Pink fluorite','also p. 27')
    for b in ('quartz','epidote','albite'):
        edge('feldspar',b,'Shared stage',105,'Lower eastern fissure. Adularia intergrows with small quartz, epidote and albite. No order within this group.','Adularia','Lower fissure','Fig. 4.2B for quartz')
    edge('titanite','apatite','Shared stage',38,'Both recrystallize in the altered lower fissure. No order given.','Lower fissure','Lower fissure')
    edge('quartz','calcite','Stage order',77,'General vein sequence. Quartz and adularia precede calcite. No individual trail identified.','Quartz and adularia','Calcite','Table 3.1')
    edge('calcite','fluorite','Stage order',77,'Calcite precedes fluorite in the vein summary. The table does not distinguish fluorite colours.','Calcite','Fluorite','Table 3.1')
    locality('Paper','Zingg25','Zingg25',
        'Table 5 groups minerals with a quartz fluid population. Entries give no internal order and no direct fluid measurements in companion minerals.')
    for zone,partners in [('Z1','epidote albite apatite'),('Z2a','albite apatite'),('Z2b','albite apatite titanite'),
                          ('Z3a','rutile siderite'),('Z3b1','rutile siderite'),('Z3b2','rutile siderite')]:
        for mineral in partners.split():
            edge('quartz',mineral,'Shared stage',16,'Minerals listed together for '+zone+'. The host of the measured inclusions is quartz.',zone,zone,zone)
    locality('Paper','Savda','min9060351',
        'General quarry sequence from §4.2.7. Table 5 separates calcite generations. Fluid trapping time remains unresolved. The other cavities need not show every phase.')
    for mineral in ('heulandite','stilbite'):
        edge('calcite',mineral,'Stage order',('4.2.7',1),'Early twins precede the first small zeolites.','Cal I','Zeolites I')
        edge(mineral,'chalcedony','Overgrowth',('4.2.7',1),'A silica coating covers the first zeolites.','Zeolites I','Cha')
    edge('chalcedony','calcite','Stage order',('4.2.7',1),'A second calcite generation follows the silica coating.','Cha','Cal II','also §4.1 ¶4')
    for mineral in ('heulandite','stilbite'):
        edge('calcite',mineral,'Stage order',('4.2.7',1),'Larger second-generation zeolites end the burial stage.','Cal II','Zeolites II')
        edge(mineral,'calcite','Stage order',('4.2.7',1),'Late hydrothermal calcite follows the second zeolites.','Zeolites II','Cal III','also §5.7 ¶5')
    edge('calcite','powellite','Shared stage',('4.2.7',1),'Both late minerals belong to stage III. Internal order left open.','Cal III','Stage III')
    for mineral,phase in [('calcite','Cal III'),('powellite','Stage III')]:
        edge(mineral,'apophyllite','Stage order',('4.2.7',1),'Apophyllite closes the general sequence. Individual specimens can have multiple apophyllite generations (Table 2, JAL-16B).',phase,'Apo')
    for _,key,study,*_ in kukulbey.sites:
        locality('Paper',key,study,'Same sample block only. Ranges summarize groups. Host growth timing unresolved. No assignment to a numbered pit.')
        for (_,src,sample,num,roman,rock),other in zip(kukulbey.blocks,
                ('wolframite','beryl','galena','bismuthinite','topaz','molybdenite','pyrite')):
            if src!=study:continue
            note=' Prose uses '+roman+' on p. 94.' if study=='Bukuka19' and num in ('1','2') else ''
            edge('quartz',other,'Shared stage',7,sample+' • '+rock+'. Internal order open.'+note,
                 sample,sample,'Table notes • association '+num)
        if study!='Anton19':
            early,late=('beryl','Buk-1') if study=='Bukuka19' else ('topaz','Bel-1–2')
            edge(early,'quartz','Tentative',8,'Authors suggest that wolframite-bearing quartz veins followed the greisens. This district model cannot time an individual fluid.',
                 'Greisen','Vein quartz','Discussion • right column')
    locality('Paper','Bukuka','Ontoev64','Pooled Bukuka and Belukha textures. No linkage to pit 18, Fig. 2 samples or 2019 inclusion groups.')
    for b in ('quartz','pyrite','sphalerite','chalcopyrite'):
        edge('bismuthinite',b,'Stage order',3,'Prismatic bismuthinite II predates the bulk of the cementing quartz and sulfides. Earlier occurrences remain possible.',
             'Bismuthinite II','Main cement','Final paragraph')
    locality('Paper','Belukha-East','Ontoev64','Proposed sequence especially evident in lower Belukha levels. No specimen match to modern fluids.')
    for a,b in [('quartz','sphalerite'),('sphalerite','pyrite'),('pyrite','bismuthinite'),('bismuthinite','chalcopyrite')]:
        edge(a,b,'Tentative',4,'Proposed late sequence after quartz and wolframite. Pyrrhotite intervenes between pyrite and bismuthinite III.',
             'Bismuthinite III' if a=='bismuthinite' else a.title(),'Bismuthinite III' if b=='bismuthinite' else b.title(),
             'First paragraph below Fig. 2')
    locality('Paper','Ivigtut','Ivigtut99','No match between these textures and the separate crush-leach samples. Siderite and quartz recur.')
    edge('siderite','quartz','Overgrowth',31,'Quartz grows over cleavage fragments in the siderite–quartz unit.',
         'Cleavage fragments','Overgrowth','Fig. 17 and paragraph before Breccias')
    for sulfide in ('sphalerite','chalcopyrite','galena','pyrite'):
        edge('siderite',sulfide,'Shared stage',31,'Associated in the siderite–quartz unit. Relative timing within the unit is unresolved.',
             'Siderite–quartz','Siderite–quartz','Paragraph before Breccias')
    edge('fluorite','topaz','Shared stage',5,'Fluorite accompanies topaz in the fluorite–topaz unit. No internal order assigned.',
         'Stage 2','Stage 2','Abstract, second stage')
    for mineral in ('fluorite','topaz'):
        edge('siderite',mineral,'Stage order',5,'The authors place the siderite network of the first stage before the second-stage fluorite–topaz unit.',
             'Stage 1 network','Stage 2','Abstract, stages 1–2')
    write('Vugg-paragenesis.csv','claim site_source record_id site country record_url mineral_a generation_a mineral_b generation_b order evidence model observation locator citation input input_sha256 passage_sha256 linked_study chemistry_limit',rows)
    for site,claims in growth.items():
        study=claims[0]['study']
        if not study:continue
        src,code=sites[site][4:6]
        for v in audits:
            if v[:2]!=[src,code] or v[6]!=study:continue
            host=v[5]
            related=[e for e in claims if e['study']==study and host in (e['a'],e['b'])]
            if not related:continue
            stage=''
            vein=''
            if study in east:
                related=[e for e in related if e['kind']=='Shared stage' and e['early']==v[9]]
                assert len(related)==1
            elif study=='Zingg25':
                stage=v[9].split(' · ')[0]
                related=[e for e in related if e['early']==stage]
                assert related and host=='quartz'
            elif study=='Machow25':
                # MG-14 is explicitly the sulfur-bearing crystal. Intergrowths are outside this index.
                if not v[9].startswith('MG-14 · '):continue
                related=[e for e in related if e['a']=='native_sulfur']
            elif study=='min9060351':
                stage=v[9].split(' · ')[1]
                related=[e for e in related if (e['early'] if e['a']==host else e['late'])==stage]
                assert related
            elif study in ('min16010099','min9040201'):
                stage=v[9].split(' · ')[1]
                related=[e for e in related if (e['early'] if e['a']==host else e['late'])==stage]
                assert related and host=='quartz'
            elif study in ('min10010037','min12060712','min14010086'):
                sample,stage,*_=v[9].split(' · ')
                if study=='min10010037':stage=stage.split()[0]
                related=[e for e in related if (e['early'] if e['a']==host else e['late'])==stage]
                if study=='min12060712':
                    # A vein-specific association takes precedence over the general substage.
                    related=[e for e in related if 'Fig. 9' not in e['pin'] or sample=='US-40 / US-41']
                elif study=='min14010086' and stage=='Greisen' and host=='quartz':
                    related=[e for e in related if e['kind']!='Shared stage' or sample in e['context']]
                assert related,(study,v[9],stage)
            elif study=='min14020176':
                vein=pul[v[8]]['vein']
                related=[e for e in related if e['early']=='Vein '+vein]
                assert related
            elif study in ('min11020144','min14111166') or (study=='min12121539' and host=='quartz'):
                stage=v[9].split(' · ')[1]
                related=[e for e in related if (e['early'] if e['a']==host else e['late'])==stage]
                assert related
            elif study=='geosciences8120444':
                stage={'Retrograde · Qtz':'Retrograde','Hydrothermal · Syn-ore Qtz':'Syn-ore','Hydrothermal · Post-ore Cc':'Post-ore'}[v[9]]
                related=[e for e in related if (e['early'] if e['a']==host else e['late'])==stage]
                assert related and v[10] in ('primary','secondary')
            elif study=='Rosia':
                _,page,analysis=v[8].split(' · ')
                page=int(page.split()[-1])
                # Four clipped row numbers print as ##. Match the analysis IDs and host directly.
                number=r'\b'+analysis if analysis.isdigit() else '##'
                if not analysis.isdigit():assert page==17 and analysis in v[9]
                stage=next(name for last,name in [(52,'Pyrite-1'),(63,'Pyrite-2'),(84,'Enargite'),(88,'Porphyry quartz'),(92,'Quartz-1'),(99,'Quartz-2')] if int(analysis)<=last) if analysis.isdigit() else 'Quartz-2'
                rawhost='PQ' if stage=='Porphyry quartz' else stage.replace('-',r'\s*-\s*')
                assert re.search(number+r' '+re.escape(v[9].replace(' · ',' '))+r' '+rawhost+r'\b',sources[study][page]),v[8:10]
                related=[e for e in related if (e['early'] if e['a']==host else e['late'])==stage]
                assert related
            for e in related:
                e.setdefault('chemistry',[]).append([host,v[8],v[10],stage])
            studyrows.append([' | '.join(e['id'] for e in related),stage or 'unresolved',related[0]['limit'],*v[:13],*v[14:21],vein])
    write('Vugg-growth-chemistry.csv','claims host_stage limits site_source record_id site country site_url host study study_locality locator sample classification method study_url analyte_fields in_broth_checks required_proxies measured_labels matching_readings missing_labels qualifications vein_type',studyrows)
    return growth,dict(sites=len(growth),claims=len(rows),pairs=len({tuple(sorted((e['a'],e['b']))) for es in growth.values() for e in es}),kinds=Counter(v[11] for v in rows),study_rows=len(studyrows),staged=sum(v[1]!='unresolved' for v in studyrows)),inputs
