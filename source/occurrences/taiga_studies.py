"""Cross-checks for all nine GCMT conflicts. Case evidence, not new surveys of their locations."""
from taiga import read,url,fp,clean,pack,sha,ROOT,tab,D,lru_cache,Counter,defaultdict,re
from sary_studies import strings
NAMES='sites cases aliases permits hits local evidence growth fluids sources'.split()
TERMS=["шахт","карьер","рудник","разрез","месторождени","Букук","вольфрам","прииск","горно-обогатитель","рудоуправлен","россып"]
from lxml.html import fromstring
def pages():
 for i,total in enumerate([8,8,6,6,85,1,1,1,4,1,1]):
  for number in range(1,total+1):
   yield i,number,('rpn'+str(6+i) if number==1 and i<2 else 'reg/'+str(i)+'-'+str(number))+'.html'
def rows():
 for i,p,f in pages():
  d=fromstring(read(f).decode())
  for n,x in enumerate(d.xpath('//*[@class="sectionRegistry__resultTableRow"]'),1):
   v=[clean(y.text_content())for y in x if y.tag=='div']
   yield i,p,f,n,v

def digest(t):return sha(t.encode())
@lru_cache(None)
def page(f,p):
    import pypdfium2 as pdf
    with pdf.PdfDocument(read(f))as doc:
        pg=doc[p-1]
        txt=pg.get_textpage()
        s=clean(txt.get_text_bounded())
        txt.close();pg.close()
    return s
def registry():
    result,queries,hits={},{},[]
    for i,p,f,n,v in rows():
        uid='RU-'+digest(pack(v))[:14]
        if uid in result:assert result[uid]==v
        result[uid]=v
        queries.setdefault(uid,[])
        if i not in queries[uid]:queries[uid].append(i)
        hits.append(dict(record=uid,term=TERMS[i],page=p,ordinal=n,file=f,url=url(f),sha256=fp(f)))
    first={r['record']:r for r in reversed(hits)}
    records=[]
    for k,(head,title,agency)in result.items():
        h=first[k]
        records.append(dict(record=k,header=head,title=title,authority=agency,terms=' | '.join(TERMS[i]for i in queries[k]),
            locator=h['term']+' · p. '+str(h['page'])+' · row '+str(h['ordinal']),url=h['url'],row_sha256=digest(pack([head,title,agency]))))
    return records,hits
US={251:'4609271',5721:'1519467',5035:'2200803',6230:'1202428',5517:'3603047',7123:'3609401',5549:'4407270',7243:'4407355',5600:'4608159',7254:'3608745',5722:'4608955',6126:'4609207'}
def aliases(events):
    import msha
    from pyproj import Geod
    g=Geod(ellps='WGS84')
    ops={r['MINE_ID']:r for _,r in msha.data('msmines.zip')if r['MINE_ID']in US.values()}
    ms={r['id']:r for r in tab('MSHA')if r['id']in US.values()}
    file='gaps26/msmines.zip'
    fingerprint=sha((D.parent/file).read_bytes())
    norm=lambda s:re.sub('[^a-z0-9]','',s.lower().split('[')[0])
    for i,k in US.items():
        e=events[i]
        m=ms[k]
        op=ops[k]['CURRENT_OPERATOR_NAME']
        controller=ops[k]['CURRENT_CONTROLLER_NAME']if i==5600 else ''
        assert norm(e['owner'])==norm(controller or op),(i,e['owner'],op)
        assert norm(e['name'].split('(')[0])==norm(m['name'])
        dist=g.inv(*[float(r[f])for r in(e,m)for f in ('lon','lat')])[2]
        yield dict(id='US-'+str(i),project=e['project'],ordinal=i,reported_name=e['name'],reported_owner=e['owner'],
            lon=e['lon'],lat=e['lat'],mine_id=k,site='MSH-'+k if m['decision']=='mapped' else '',
            name=m['name'],operator=op,controller=controller,state=m['state'],district=m['district'],msha_lon=m['lon'],msha_lat=m['lat'],
            distance_m=round(dist,2),decision=m['decision'],match='Name and '+('controller'if controller else 'operator'),
            scope='Identity lead only. Position differs.' if dist>100 else 'Portable. Keep off map.' if not m['decision']=='mapped' else 'Existing MSHA reference. No additional marker.',
            locator='Mines.txt line '+m['row'],file=file,url=msha.INPUTS[file],sha256=fingerprint)
def cases(sites,aliases):
    for r in tab('Forge-projects'):
        if r['decision']!='Competing positions':continue
        code=r['project']
        g=[s for s in sites if s['project']==code]
        a=[s for s in aliases if s['project']==code]
        assert len(g)+len(a)==2
        yield dict(project=code,country=r['country'],name=r['name'],
            outcome=g[0]['classification'] if g else 'Two MSHA candidates',
            links=' | '.join(x['site']for x in g)or ' | '.join(x['id']for x in a),
            limit='Separate feature positions only. No parent marker.'if g else 'Keep MSHA decisions. Two IDs alone do not establish two independent pits.')
def local(events):
    # West Ujimqin Banner. Exclude contact and official assignment columns.
    cn='bai3.html'
    keys={1:2089,2:533,3:2227,4:810,5:171}
    for n,tr in enumerate(fromstring(read(cn).decode()).xpath('//tr')[3:],1):
        ordinal,name,status,ore,method,cap=[clean(y.text_content())for y in tr.xpath('td')[:6]]
        assert int(ordinal)==n
        e=events.get(keys.get(n),{})
        if e:assert float(cap)==float(e['capacity'])*100 and e['mine_type']=={'地下':'Underground','露天':'Surface'}[method]
        yield dict(id='CN-'+str(n),country='China',place='West Ujimqin Banner',name=name,status=status,
            commodity=ore,method=method,capacity=cap,unit='10,000 t/y design',area_ha='',license='',cadastral='',
            project=e.get('project',''),feature=keys.get(n,''),tracker_status=e.get('status',''),
            note={1:'Exact local name.',2:'Phase II. Match by phase, method and scale.',3:'Name and scale. Local producing vs tracker mothballed.',
              4:'Haizhou surface operation.',5:'Name and scale. Under construction vs tracker proposal.'}.get(n,'Unlocated in this pass.'),
            locator='Safety responsibility register · row '+ordinal,file=cn,url=url(cn),sha256=fp(cn))
    f='ecokomi.pdf'
    for p in (173,174):
        for item,t in re.findall(r'(229[3-9]|230[0-5]) Республика Коми (.*?)(?=\d{4} Республика Коми |$)',page(f,p)):
            district,name=t.split(' ',2)[1:]
            title=name.split(' (')[0].replace('\x02','-')
            area=re.findall(r'\b(\d+[.,]?\d*) га',t)
            licenses=re.findall(r'СЫК \d{5} ТЭ',t)
            cad=re.findall(r'11:[\d:]+',t)
            yield dict(id='RU-'+item,country='Russia',place='Komi · '+district,name=title,status='Legacy inventory',
                commodity='Coal' if re.search(r'\bугол[ья]|\bугл',t,re.I) else '',method='',capacity='',unit='',area_ha=area[0] if len(area)==1 else '',
                license=' | '.join(licenses),cadastral=' | '.join(cad),project='M3324'if item=='2301'else '',feature=6871 if item=='2301'else '',
                tracker_status=events[6871]['status'] if item=='2301'else '',note='Block 2 (Ayach-Yaga). Keep separate.' if item=='2303'else 'Legacy object. Includes infrastructure and waste. Area is as listed.',
                locator=f'PDF {p} · entry {item}',file=f,url=url(f)+'#page='+str(p),sha256=fp(f))
# Anchors are checked against normalized source text. The reading and its limits remain editorial.
DOC='redina.pdf'
PROOFS=[
('M3324','vork.html',0,'MO-18-11-2022-8','Воркута, пгт. Северный|Воркутауголь|Шахта Северная','Waste disposal sites at Severny, Vorkuta. Closure date unresolved by this notice.'),
('M3324','cheg.html',0,'MO-27-12-2021-12','Хабаровский край|Чегдомын|Ургалуголь|шахты «Северная»','Flood protection proposal near Chegdomyn. It does not establish actual flooding.'),
('M3324','vol1.pdf',27,'Subsoil licenses','ХАБ 12578 ТЭ|ХАБ 02645 ТЭ|ХАБ 12579 ТЭ','Urgal, Northwest Urgal and Northern Urgal. Three subsoil rights in the project context.'),
('M3324','vol1.pdf',39,'§3.1','севернее пос. Чегдомын|река Ургал','Development site north of Chegdomyn. The structure is not a surveyed mine center.'),
('M3324','ecokomi.pdf',174,'2301 and 2303','СЫК 00258 ТЭ|СЫК 00213 ТЭ|Блок № 2|11:16:0301001:105','Canceled rights and four land references listed at Vorkuta. Keep Block 2 separate.'),
('M0173','bai.pdf',8,'Capacity revision','1300 万吨|二期工程（井工矿）|800 万吨/年','2021 revision to 8 Mt/y underground. 13 Mt/y combined.'),
('M0173','bai.pdf',19,'Table 1-2','一期工程（露天矿）|********','Surface boundary masked.'),
('M0173','bai.pdf',20,'Table 1-3','二期工程（井工矿）|******','Underground boundary masked.'),
('M0173','bai3.html',0,'Safety register 2 and 4','内蒙古白音华四号露天矿二期工程（井工矿）|内蒙古白音华海州露天煤矿有限公司露天矿','Producing lignite, underground 800 and open pit 500 in ten thousand tonnes per year.'),
('M1188','qip.pdf',48,'License renewal','C1000002011081110118112|4.20Mt/a|1.20Mt/a|原苏亥图井田','2021 renewal combines two mines. East, formerly Suhaitu, has design capacity 1.20 Mt/y.'),
('M1188','qip.pdf',49,'East layout','西区）工业场地内布置主斜井','The east main incline is on the western industrial site.'),
('M1188','qip.pdf',58,'§5.3.1 west','300 万|2008 年 8 月','Earlier license scale 3 Mt/y. Production in 2008 differs from the tracker start.'),
('Bukuka','red19.pdf',5,'2019 paper · p. 94','висмутином|Buk\x1a4','Association IV records Buk-4 in quartz with bismuthinite, pyrite and wolframite. IV is not a crosswalk to sample 3/56.'),
('Bukuka','red19.pdf',7,'2019 paper · inclusion table','Buk\x1a4|340–350|205–245','Three rows under Buk-4. Neither the analytical group nor the temperature identifies a working.'),
('Bukuka','zab.html',0,'Р-1908 · inventory 2','Поддержка сайта не осуществляется','Legacy unit list still returns an unsupported shell. No inference about surviving field books.'),
('Bukuka','delo.html',0,'Current finding aids','Описи дел','Archive index. Next seek the field register with pit, vein and specimen identifiers.'),
('Fluorite',DOC,8,'Methods','Linkam|LabRAM HR800|532','Linkam THMSG 600 thermometry. Raman gas and solid phases, Horiba LabRAM HR800, 532 nm.'),
('Fluorite',DOC,77,'Liquid Raman','два вероятных состава','Two probable aqueous sulfate mixtures in VLS. Alternatives, not two independent analyses.'),
('Fluorite',DOC,80,'Generation I','вероятное присутствие во флюиде CaCl2|Вторичные включения VL-типа генерации I','CaCl₂ is inferred from eutectics. Prose says secondary I where table 10 says pseudosecondary.'),
('Fluorite',DOC,81,'Primary VL','295-350|8,6-9,7','The parenthesized warmer interval belongs to some primary inclusions. Subgroup size unavailable.'),
('Fluorite',DOC,84,'§4.2 Arshan','-10…-8|11,7-14','Secondary VL ice melting −10 to −8 °C. Calculated salinity. First fluorite group lacks usable data.'),
('Fluorite',DOC,88,'§4.4 Ulan-Ude','-19 до -15|-12…-10,5|слишком малы','Both VL types share Th. Pseudosecondary Te −19 to −15 and Tm −12 to −10.5 °C. Small secondary gas undetermined. Separate gas-rich secondary inclusions contain low-density CO₂.')]
def evidence():
    for i,(key,f,p,locator,anchor,reading)in enumerate(PROOFS,1):
        txt=page(f,p) if p else clean(fromstring(read(f).decode()).text_content())
        assert all(a in txt for a in anchor.split('|')),(key,f,p)
        yield dict(id='E'+str(i),project=key,reading=reading,locator=(f'PDF {p} · 'if p else '')+locator,
            file=f,url=url(f)+(f'#page={p}'if p else ''),anchor=anchor.replace('\x1a','-'),
            text_sha256=digest(txt),sha256=fp(f))
MN='Mushugai Khuduk'
GROWTH=[
(MN,26,'Apatite','Phosphosiderite','Replacement','фосфосидерит и монацит замещают апатит','Hydrothermal alteration. Thesis cites Nikolenko et al. 2018.'),
(MN,26,'Apatite','Monazite','Replacement','фосфосидерит и монацит замещают апатит','Same source sentence. No order between the two replacement phases.'),
(MN,26,'Magnetite','Goethite','Replacement','гетит замещает магнетит','Hydrothermal alteration. Secondary citation of Nikolenko et al. 2018.'),
(MN,56,'Quartz–fluorite rocks','Fluorite–apatite–celestine rocks','Interpreted series','от кварц-флюоритовых пород через','Rock series, not mineral order within an assemblage.'),
(MN,56,'Fluorite–apatite–celestine rocks','Fluorite–calcite rocks','Interpreted series','до флюорит-кальцитовых пород','Geochemical evolution. Do not rank by homogenization temperature.'),
('Arshan',34,'Fluorite I in calcite matrix','Vein and pocket fluorite','Tentative','вероятно, сформировался позже','Author explicitly qualifies this relative timing.'),
('Arshan',64,'Fluorite II','Fluorite III','Interpreted series','от флюоритов второй группы к флюоритам третьей','Hydrothermal veins and lenses. Declining REE and Sr.'),
('Ulan-Ude',44,'Fluorite I','Fluorite II','Named generations','первой (ранней) генерации|второй (поздней) генерации','Late association with bastnäsite, monazite and phlogopite does not order these phases.'),
('Yuzhnoe',87,'High-temperature fluorite in carbonate matrix','Later low-temperature fluorite-bearing rocks','Fluid interpretation','В дальнейшем формирование флюоритсодержащих пород','Author interpretation of inclusion populations. No continuity of individual fluids demonstrated.')]
def growth():
    for i,(place,p,a,b,kind,anchor,note)in enumerate(GROWTH,1):
        txt=page(DOC,p)
        assert all(t in txt for t in anchor.split('|'))
        yield dict(id='RG'+str(i),place=place,earlier=a,later=b,relation=kind,note=note,anchor=anchor,
            locator=f'PDF {p} · printed {p-1}',url=url(DOC)+f'#page={p}',text_sha256=digest(txt),sha256=fp(DOC))
# 15 count headings, 14 result blocks. Keep all Te/Tm in original minus-degree convention.
Q,A,C='Quartz–fluorite','Fluorite–apatite–celestine','Fluorite–calcite'
FLUIDS=[
(Q,'CF','п','10','500-530','nd','nd','nd','nd','CO₂','Ankerite, calcite, bastnäsite, celestine, thenardite, magnetite, amphibole','Only some reach complete homogenization. PDF 80 describes decrepitation.'),
(Q,'VL','вт','12','280-290','nd','4-10','6,5-13,9','CO₂+H₂O','H₂O','',''),
(A,'VLS','п','7','390-470','nd','nd','nd','CO₂±H₂','CO₂+H₂O','Calcite, parisite, strontianite, anhydrite, celestine, chloride, magnetite, amphibole','Magnetite and amphibole may be trapped solids.'),
(A,'VL','пв','8','420-430','47,4-49','1,3-1,5','2,2-2,6','CO₂±CH₄±N₂±H₂','CaCl₂+H₂O','','Table pseudosecondary vs secondary I in prose. CaCl₂ probable from Te. PDF 80.'),
(A,'VL','вт','5','230-250','nd','1,4-2,2','2,4-3,6','CO₂±H₂','H₂O','','Secondary II in prose, PDF 80–81.'),
(C,'VLS','п','6','530-550','nd','nd','nd','CO₂','SO₄²⁻+CO₂+H₂O or SO₄²⁻+CO₃²⁻+H₂O','Calcite, siderite, syngenite, phosphosiderite, chloride, magnetite, amphibole','Probable Raman alternatives, PDF 77. Some solids may be accidental.'),
(C,'VL','п','10','245-275 (295-350)','23-24','3,5-3,8 (6,4-5,5)','5,7-6,2 (8,6-9,7)','CO₂+H₂O','NaCl-KCl+H₂O','','Parentheses identify a subset, n unknown. Keep printed Tm order. Salts inferred, PDF 81.'),
(C,'VL','вт','12','185-220','10,4-11','2,4-3','4-5','nd','KCl+H₂O','','KCl interpretation from Te, PDF 81.'),
('Arshan','CF','п','12','420-560','','','nd','CO₂±N₂±H₂','','Na-Ca-Sr sulfates, Na-Sr carbonates','PDF 84 excludes group I from reliable characterization.'),
('Arshan','VL','вт','14','90-150','','','11.7-14','CO₂','','','PDF 84 reports ice Tm −10 to −8 °C.'),
('Yuzhnoe','VLS','п','10','360-470','','','nd','CO₂±H₂','','Na-Sr sulfates, Na-Ca carbonates, chlorides',''),
('Yuzhnoe','VL','вт','15','110-165','','','nd','CO₂','','',''),
('Ulan-Ude','CF','п','9','440-520','','','nd','CO₂','','Ca-Na-REE carbonates, Na-Sr sulfates, chlorides','Use table 11 and PDF 88. Fig. 32 caption and embedded label differ.'),
('Ulan-Ude','VL','пв + вт','7 + 11','135-250','','','14.5-16','CO₂±N₂±H₂','','','Shared table cells. PDF 88 assigns Th to both but discusses salinity and gas mixture for pseudosecondary VL. No separate secondary salinity.')]
def fluids():
    for i,(unit,kind,gen,count,th,te,tm,salt,gas,liq,solids,note)in enumerate(FLUIDS,1):
        p,num,col=(83,10,str(i))if i<=8 else (89,11,str(i-8) if i<14 else '6-7')
        txt=page(DOC,p)
        s=txt.replace(' ','')
        assert all(x.replace(' ','')in s for x in (th,te,tm,salt)if x and x!='nd')
        assert all(f'{kind},{g}({n})' in s for g,n in zip(gen.split(' + '),count.split(' + ')))
        yield dict(id=f'R{num}-{col}',place=MN if i<=8 else unit,country='Mongolia' if i<=8 else 'Russia',
            rock=unit if i<=8 else '',host='Fluorite',kind=kind,generation={'п':'primary','вт':'secondary','пв':'pseudosecondary','пв + вт':'pseudosecondary + secondary'}[gen],
            printed=gen,n=count,Th_C=th,Te_minus_C=te,Tm_minus_C=tm,salinity_wt_pct_NaCl_eq=salt,gas=gas,liquid=liq,solids=solids,
            note=note,method='Microthermometry and Raman · PDF 8',locator=f'Table {num} · data column {col} · PDF {p} · printed {p-1}',
            url=url(DOC)+f'#page={p}',text_sha256=digest(txt),sha256=fp(DOC))
def sources():
    names={f for _,f,*_ in PROOFS}|{f for _,_,f in pages()}
    for f in sorted(names):
        yield dict(file=f,bytes=len(read(f)),sha256=fp(f),retrieved_utc=read(f+'.time').decode(),url=url(f))
def datasets(sites):
    events={int(r['ordinal']):r for r in tab('Forge-events') if r['layer']=='GCMT'}
    a=list(aliases(events))
    records,hits=registry()
    extra=dict(cases=cases(sites,a),aliases=a,permits=records,hits=hits,local=local(events),
               evidence=evidence(),growth=growth(),fluids=fluids(),sources=sources())
    return dict(sites=sites,**{k:strings(v)for k,v in extra.items()})
def public(data):
    return {k:[{f:v for f,v in r.items()if v and not f.endswith('sha256')and f not in ('file','positions')}
            for r in rows]for k,rows in data.items()if k not in ('hits','sources')}
def build(table):
    d=datasets(tab('Taiga-sites'))
    for k in NAMES[1:]:table('Vugg-Taiga-'+k+'.csv',d[k])
    return public(d)
