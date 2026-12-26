"""Slovak registers, reports and Štiavnica evidence. Review-only joins, except the named Rožňava match."""
from tatry import *
from decimal import Decimal

def j(k):return json.loads(read(k+'.json'))
def loc(file):return dict(file=file,url=url(file),sha256=sha(file))
def bbox(t):return json.dumps(t,ensure_ascii=False,separators=(',',':'))

# Native PDF coordinates in points down from the top. Cut columns on the published vertical rules.
GRIDS=[
 ('3',10,[49,93.2,151.9,210.6,269.3,328,392.2,445.4,504.1,546],121.1,247.9),
 ('4',11,[49,99.2,175.3,226.4,257.5,305.6,353.6,401.6,449.6,497.6,546],117.9,357.9),
 ('5',12,[49,102.9,153.7,205.4,243.2,281,318.8,356.6,394.4,432.3,470.1,507.9,546],115.8,593.8),
 ('6',13,[49,122.7,173.3,226.5,279.7,332.9,386.1,439.3,492.5,546],113.3,724),
 ('6',14,[49,122.7,173.3,226.5,279.7,332.9,386.1,439.3,492.5,546],102.4,683),
 ('7',17,[49,84,118.4,152.9,187.3,221.7,256.1,291],142.1,508.1),
 ('8',17,[304,381.4,445.6,472.6,509.1,546],138.3,318.5)]
def extract(page,xs,top,end):
    from bisect import bisect_right
    parts=defaultdict(list)
    for ch in page.chars:
        y=(ch['top']+ch['bottom'])/2
        x=(ch['x0']+ch['x1'])/2
        if not top<y<end or not xs[0]<x<xs[-1]:continue
        parts[round(y,1)].append((x,ch['text']))
    last=0;items=[]
    for y,chars in sorted(parts.items()):
        if y-last>3:items.append((y,[]))
        items[-1][1].extend(chars);last=y
    out=[]
    for y,chars in items:
        bins=[[] for _ in xs[1:]]
        for x,t in sorted(chars):bins[bisect_right(xs,x)-1].append(t)
        cells=[clean(''.join(a))for a in bins]
        if any(cells):out.append((y,cells))
    return out
def extracts():
    import pdfplumber
    with pdfplumber.open(D/'melt.pdf')as pdf:
        for t,n,x,a,b in GRIDS:
            yield t,n,extract(pdf.pages[n-1],x,a,b)

def science():
    data=defaultdict(list)
    ids=defaultdict(list)
    for t,p,rows in extracts():
        group=material=''
        for i,(y,r) in enumerate(rows,1):
            row=dict(table=t,pdf=p,page=117+p,line=i,y_pt=y,raw=bbox(r),**loc('melt.pdf'))
            label=f'{t}-{p}.{i}'
            if t in '346':
                if not r[0]:
                    group=clean(''.join(r)).split()[0]
                    assert group in 'Terezia Bieber Spitaler Viliam Rozalia'.split()
                    continue
                if t=='3':
                    a,h,e='', 'Quartz',''
                    group='Štiavnica–Hodruša granodiorite' if i<=5 else 'Klotilda dike rhyolite'
                    _,th,te,ice,halite,sal,pr,d,n=r
                    flag='primary'if '*'in n else 'secondary'
                else:
                    if t=='4':group=r[0]
                    a,h,n,th,te,ice,sal,pr,d=r[-9:]
                    a,e=a.rsplit(' (',1);e=e.rstrip(')')
                    flag='unmixing evidence' if '*'in h else ''
                    halite=''
                item=dict(id=label,vein_or_rock=group,sample=a,host=h.rstrip('*'),elevation_m=e,n=n.rstrip('*'),
                    flag=flag,T1_C=th,T2_C=te,T3_C=ice,T4_C=halite,wt_pct_NaCl_eq=sal,P=pr,
                    pressure_unit='kbar'if t=='3'else'bar',density_g_cm3=d,**row)
                data['thermal'].append(item)
                if a:ids[fold(a)].append((a,label,group,item['host'],e))
            if t=='5':
                a,h,v=r[:3]
                if h!='"':material=h
                if v!='"':group=v
                assert group and material
                matches=ids[fold(a)]
                total=sum(Decimal(c)for c in r[8:])
                data['leaches'].append(dict(id=label,sample=a,host=material,vein=group,
                    gas_sum_pct=str(total),gas_minus_100=str(total-100),**row))
                ids[fold(a)].append((a,label,group,material,''))
                for idx,(name,raw)in enumerate(zip('Na K F Cl SO4 H2O CO2 CH4 N2'.split(),r[3:]),4):
                    analyte(data,row,label,a,material,group,'column '+str(idx),name,raw,
                        'mol/kg H2O'if idx<=8 else'mol %','bulk extract · method unspecified for this ion'if idx<6 else
                        'anion chromatography'if idx<=8 else'gas chromatography')
            if t=='7':
                for idx,(a,raw) in enumerate(zip('Bi-8/89 Bi-17/89 Bi-37/89 Bi-16/89 Te-II-3 Hd-104/85'.split(),r[1:]),2):
                    analyte(data,row,'7-col'+str(idx),a,'','','column '+str(idx),r[0],raw,
                        'ppm (heading) / g/kg H2O (p.133) · unresolved','ICP-MS · water extract')
            if t=='8':
                if not r[2]:continue
                if r[0]:group='Rhyolite of the Vyhne dome'if i==1 else r[0]
                h=r[1]+(' glass' if i==4 else '')
                for name,raw in zip(['N2','CO2'],r[-2:]):
                    analyte(data,row,label,'',h,group,name+' column',name,raw,'g/kg H2O','gas chromatography',r[2])
    for sample in [*data['leaches'],*{x['id']:x for x in data['analytes'] if x['table']=='7'}.values()]:
        for a,other,v,h,e in ids[fold(sample['sample'])]:
            if sample['id']==other:continue
            data['labels'].append(dict(source=sample['id'],sample=sample['sample'],other_id=other,other_sample=a,
                spelling='exact'if a==sample['sample']else'punctuation only',other_group=v,other_host=h,elevation_m=e,
                comparison=('host differs'if h!=sample['host']else 'group differs'if v!=sample['vein']else'compatible labels')
                if sample['table']=='5'else 'host unspecified in Table 7',action='review only'))
    return data

def analyte(data,row,label,a,h,v,col,name,value,unit,method,n=''):
    state='numeric'if value!='–'else 'below detection'if row['table']=='7'else'dash'
    if state=='numeric':Decimal(value)
    data['analytes'].append(dict(id=label,sample=a,host=h,vein=v,n=n,column=col,analyte=name,reading=value,
        state=state,unit=unit,method=method,**row))

def pages():
    import pdfplumber
    for edition,first in [(2025,58),(2024,62)]:
        with pdfplumber.open(D/f'hbu{edition%100}.pdf')as doc:
            for page in doc.pages[first-1:first+29]:
                for i,t in enumerate(page.find_tables(),1):
                    grid=t.extract(x_tolerance=1.2,y_tolerance=2)
                    if len(grid)<2 or len(grid[0])<5:continue
                    yield dict(year=edition,pdf=page.page_number,table=i,
                        grid=grid,boxes=[[[round(x,2)for x in box]if box else None for box in r.cells]for r in t.rows])
                page.close()
def growth():
    # 1991 authors' district chronology, preserving the ambiguous relative age inside IV.
    from pypdfium2 import PdfDocument
    steps=[
        ('before I','wall rock alteration','I · hematite + quartz (1)','p.293 right, stage I','Regional alteration precedes ore deposition.'),
        ('I','hematite + quartz (1)','rhodonite + rhodochrosite + quartz (2)','p.293 right, stage I','Mn silicate and carbonate within 2 described as practically simultaneous.'),
        ('II','galena + chalcopyrite + sphalerite (3)','quartz + rhodochrosite (4)','p.293 right, stage II','Fine intergrowths in 4. No internal order.'),
        ('III','fragments of I and II','breccia cement with III assemblages (5, 6)','p.293 right, stage III','Rhodonite, adularia, carbonate and quartz in 5. Sulfides in 6. No relative order assigned here.'),
        ('IV','Au–Ag–Cu–Bi-bearing group (7)','galena + sphalerite + chalcopyrite group (8)','p.293 right, stage IV and Fig. 3','Nominal diagram order. Authors explicitly allow 7 after 8.'),
        ('IV','main sulfide deposition in 8','Ag-bearing tetrahedrite late in 8','p.293 right, stage IV','Minor addition during final part of 8.'),
        ('IV','main assemblage (8)','hematite + quartz (9)','p.293 right, end of stage IV','Second hematite–quartz generation.'),
        ('IV to V','hematite + quartz (9)','quartz + barite (10)','pp.293–294, stage V and correlation to Koděra','Authors place 9 in IV and 10 in V.'),
        ('V','quartz + barite (10)','carbonate + sulphosalts (11)','p.293 last lines to p.294 top left','Electrum and silver minerals reported in 11.')]
    with PdfDocument(str(D/'early.pdf')) as pdf:
        hashes={i:digest(pdf[i-1].render(scale=1).to_pil().convert('RGB').tobytes())for i in [3,4]}
    for i,(stage,early,late,locator,note) in enumerate(steps,1):
        yield dict(id=f'SK91-{i}',stage=stage,earlier=early,later=late,status='order disputed' if i==5 else'authors’ interpretation',
            note=note,locator=locator,pdf='3–4'if i>=8 else'3',rgb_sha256='|'.join(hashes[n]for n in ([3,4]if i>=8 else[3])),**loc('early.pdf'))
def registers():
    for k in ['bb','dpba','dpko','lnbb','lnko','lnsn','chbb','chba','chko']:
        heading=''
        for i,tr in enumerate(doc(k).xpath('//table//tr')[1:],2):
            cells=[clean(a.text_content()) for a in tr.xpath('td|th')]
            code=area=''
            if k=='lnbb':
                if not cells[1]:
                    assert i in (2,83)
                    heading=cells[0];continue
                name=cells[0];material=heading
            elif k.startswith('ln'):name,area,material=cells[:3]
            elif k in ('bb','chbb'):
                if len(cells)==1:
                    assert k=='chbb'and i==235 # organisation continuation
                    continue
                code,name,_,material=cells[:4];area=cells[-1]
            else:name,code,material=cells[:3]
            yield dict(id=f'{k.upper()}.{i}',book='CHLÚ'if k.startswith('ch')else'LNN'if k.startswith('ln')else'DP',
                row=i,number=code,name=name,district=area,material=material,row_sha256=key(bbox(cells)),**loc(k+'.html'))

def production():
    branch=['BA','BB','BB','BB','BB','KE','KE','BA','BA','BA','BB','KE','BA','BB','KE','BA','BB/KE','BA/KE','BB','BA/KE','BA','BB','KE']
    labels={10:'Ore',16:'Building stone',17:'Sand and gravel',18:'Brick raw material',19:'Limestone and cement feed',
            20:'Special limestone',21:'High-grade limestone',22:'Other raw materials'}
    skipped=[]
    for t in j('grids'):
        year,p,table=t['year'],t['pdf'],t['table']
        ref=p-(4 if year==2024 else 0)
        ore=ref==62 and table==1
        if ref<65 and not ore:continue
        app=10 if ore else next(a for n,a in [(71,16),(76,17),(79,18),(81,19),(83,20),(84,21),(87,22)]if ref<=n)
        zone='SK' if ore else branch[ref-65]
        if '/'in zone:zone=zone.split('/')[table-1]
        start=2 if ore else 1
        heading={71:'Dobývací priestor',73:'Ložisko nevyhradeného nerastu'}.get(p,'')if year==2024 else''
        years=list(map(str,range(year-4,year+1)))
        for i,r in enumerate(t['grid'],1):
            name=clean(r[0])
            if 'kt)'in clean(r[start]):
                heading=name;continue
            if not name:
                years=list(map(clean,r[start:start+5]))
                assert years==(['2020','2021','2022','2023','224']if year==2024 and p==87 else list(map(str,range(year-4,year+1))))
                continue
            if fold(name).startswith('spolu'):continue
            assert heading and len(r)==(7 if ore else 12)
            cells=[clean(c)for c in r[start:start+5]]
            raw=bbox(cells)
            review=''
            if name.startswith('Nová Ves pri Dunaji - BAU-RENT'):
                assert cells[0].startswith('r.o.) ')
                cells[0]=cells[0][6:];review='Clipped name spills into first output cell. Checked printed value.'
                cells=[c.replace('5, 95','5,95')for c in cells]
            elif name.startswith('Čierna Voda II - Štrkopiesky'):
                assert cells[0]in ('. -','- .')
                cells[0]='-';review='Clipped name punctuation. Printed dash.'
            unit='ct'if name=='Červenica' and 'opál'in r[-1]else'kt'
            if unit=='ct':
                assert all(s.endswith('ct')for s in cells)
                cells=[s[:-2].strip()for s in cells]
            converted=[str(Decimal(c.replace(' ','').replace(',','.')))if re.fullmatch(r'\d[\d ]*(?:[,.]\d+)?',c)else''for c in cells]
            yield dict(id=f'SK{year}.{p}.{table}.{i}',edition=year,appendix=app,branch=zone,pdf=p,table=table,row=i,
                heading=heading,name=name,category=labels[app],detail=clean(r[1]if ore else r[-1]),
                years='|'.join(years),raw=raw,review=review,unit=unit,reported=bbox(cells),numeric=bbox(converted),
                boxes_pt=bbox(t['boxes'][i-1][start:start+5]),site='SKG-85750'if ore and 'Mária Baňa'in name else'',
                **loc(f'hbu{year%100}.pdf'))
def compare(out):
    groups=defaultdict(lambda:defaultdict(list))
    for r in out:
        groups[r['appendix'],r['branch'],fold(r['heading']),fold(r['name'])][r['edition']].append(r)
    for d in groups.values():
        if len(d[2025])!=1 or len(d[2024])!=1:continue
        a,b=d[2024][0],d[2025][0]
        assert a['unit']==b['unit']
        prior=json.loads(a['numeric'])[1:]
        current=json.loads(b['numeric'])[:-1]
        flags=[('same'if Decimal(u)==Decimal(v)else'changed')if u and v else'one numeric'if u or v else'neither numeric' for u,v in zip(prior,current)]
        if a['years'].endswith('|224'):flags[-1]='year unclear'
        yield dict(prior=a['id'],current=b['id'],name=b['name'],unit=b['unit'],**{f'year_{2021+i}':v for i,v in enumerate(flags)})

def facilities(data,reg,out):
    hits=defaultdict(set)
    for r in reg+out:
        hits[fold(r['name'])].add(r['id'])
    grouped=defaultdict(list)
    for r in tab('Vugg-Yearbook.csv'):
        if r['facility'].startswith('SVK'):grouped[r['facility']].append(r)
    for f,rows in grouped.items():
        r=rows[0];site=PLACEMENTS.get(f,'')
        label=re.sub(r'^(Mine|Quarry) in | (Mine|Quarry)$','',r['name'].strip())
        place=r['place'].split(',')[0]
        found=sorted(hits[fold(label)]|hits[fold(place)])
        words={fold(label),fold(place)}-{''}
        near=[a['site']for a in data['names']if words & {fold(a[k])for k in ['name','cadastre','town']}]
        note='Matching place or name is a search lead. No verified point for this facility.'
        if site:
            note=('Baňa Mária in Rožňava. DP 139/D, Rožňava III, and HBÚ 2025 App. 10 p.62 name the polymetallic operation. '
                  'Gemer-ORR in the report, Gremer-ORR in USGS. Silver is a USGS label only. No silver yield inferred.')
            found=['DPKO.114','SK2024.66.1.3','SK2025.62.1.3']
        if f=='SVK0026':
            note=('SLOVMAG and the Lubeník magnesite operation agree with the ministry assessment. '
                  'The name point is at the main shaft parcel edge, separate from the proposed Ladislav adit parcel. No entrance assigned.')
        if f=='SVK0086':
            note='DP 157/D and App. 10 support the Ochtiná I tungsten–molybdenum operation. Magnesite at Ochtiná is separate. Position unresolved.'
            found=sorted(set(found+['DPKO.101','SK2024.66.1.4','SK2025.62.1.4']))
        if f=='SVK0047':note='Gypsum in Novoveská Huta. Exclude the similarly named Rožňava ore mine.'
        if f=='SVK0023':note='Do not transfer the Baňa Fortuna point in Poproč to Gemerská Hôrka.'
        yield dict(facility=f,entries='|'.join(x['entry']for x in rows),name=r['name'],place=r['place'],
            commodity=' | '.join(dict.fromkeys(x['commodity']for x in rows)),operator=r['operator'],
            labels='|'.join(found),gazetteer='|'.join(near),site=site,reason=note)
BASE=['names','permits','parcels']
NAMES=BASE+'registers output editions facilities thermal leaches analytes labels growth ladislav sources'.split()
def strings(rows):
    return [{k:str(v)for k,v in r.items()} for r in rows]
def datasets(data):
    reg=list(registers());out=list(production())
    sources=[]
    import tatry_ladislav
    for file in sorted([*D.glob('*.url'),*D.glob('followup/*.url')]):
        name=file.relative_to(D).as_posix()[:-4]
        sources.append(dict(file=name,bytes=(D/name).stat().st_size,sha256=sha(name),retrieved_utc=read(name+'.time').decode().strip(),url=url(name)))
    extra=dict(registers=reg,output=out,editions=compare(out),facilities=facilities(data,reg,out),
        **science(),growth=growth(),ladislav=tatry_ladislav.rows(),sources=sources)
    return {**data,**{k:strings(v) for k,v in extra.items()}}
def public(d,changes):
    out={k:[{x:y for x,y in r.items()if x not in ('raw','boxes_pt','sha256','row_sha256','member_sha256','geometry','rgb_sha256')} for r in d[k]] for k in NAMES if k!='sources'}
    for r in out['names']+out['permits']:
        if r['action']=='map':r['world']=changes.get(r['site'],'SK')
    return out
def build(changes,table):
    csv.field_size_limit(max(csv.field_size_limit(),16000000))
    data=datasets({k:tab('Vugg-Tatry-'+k+'.csv')for k in BASE})
    for k in NAMES[len(BASE):]:table('Vugg-Tatry-'+k+'.csv',data[k])
    return public(data,changes)
