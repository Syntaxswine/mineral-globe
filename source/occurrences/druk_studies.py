"""Reconcile lease schedules and output separately from surveyed Bhutan centroids.
No study in this module supplies an extraction coordinate or a simulator recipe.
"""
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal
from functools import lru_cache
from hashlib import sha256
import csv,re
from pathlib import Path
import pdfplumber
import pypdfium2 as pdf
from lxml.html import fromstring
from druk import D, FILES, G, url, sha

ROOT=D.parents[2]
def clean(s):return ' '.join((s or '').split())
def digest(s):return sha256(s.encode('utf8')).hexdigest()
@lru_cache(None)
def text(f,i):
    doc=pdf.PdfDocument(str(D/f))
    try:
        p=doc[i-1]
        t=p.get_textpage()
        s=clean(t.get_text_bounded())
        t.close()
        p.close()
        return s
    finally:doc.close()

@lru_cache(None)
def evidence(f,i):
    return dict(file=f,pdf_page=i,url=url(f)+f'#page={i}',sha256=sha(f),page_sha256=digest(text(f,i)))

def body(f):
    d=fromstring((D/f).read_text('utf8'))
    return clean(' '.join(d.xpath('//text()[not(ancestor::script or ancestor::style or ancestor::head)]')))

def tab(file):
    with (ROOT/file).open(encoding='utf-8-sig',newline='')as f:return list(csv.DictReader(f))
def amount(x):
    try:return Decimal(x.replace(',',''))
    except ArithmeticError:return None
def total(a):
    return sum((v if v is not None else Decimal(0))for v in a)
def date_ok(s):
    try:datetime.strptime(s,'%d-%b-%y')
    except ValueError:return False
    return True

def schedules():
    f='audit.pdf'
    pages=[195,196,197,198,199,200,229,230,231,232]
    with pdfplumber.open(D/f,pages=pages)as doc:
        grid={p.page_number:[[clean(v)for v in r]for r in p.extract_table()]for p in doc.pages}
    a=[]
    for p,g in grid.items():
        if p>=229:continue
        for j,r in enumerate(g,1):
            if not r[0].isdigit():
                if 'RRCO' in r[0]:scope=r[0].split(', ')[-1].rstrip(':')
                if 'Closed/Suspended' in r[0]:scope=r[0].rstrip(':')
                continue
            live=p<199
            if live:
                no,_,name,kind,place,district,area,start,end,quantity,remark=r
            else:
                no,_,name,place,district,area,start,end,remark=r
                quantity=kind=''
            issue=[]
            if not date_ok(start) or not date_ok(end):issue.append('invalid printed date')
            if 'not started' in remark.lower():issue.append('operation not started')
            if not area:issue.append('blank area')
            if live and amount(quantity) is None:issue.append('no numerical estimate')
            if name=='Lower Saureni Talc Mine':issue.append('repeated lease row')
            if name=='Thongtimo Stone Quarry':issue.append('same name and end, different starts')
            if name in ('Taksha Stone Quarry','Taksha Tsilli Stone Quarry'):issue.append('two Taksha points, no assignment')
            if 'Haurikhola' in name:issue.append('distinct limestone and stone references')
            key=('B' if live else 'C')+f'{p}-{j:02d}'
            a.append(dict(id=key,section=scope,serial=no,name=name,form=kind,locality=place,district=district,
                area=area,area_unit='acre' if live else 'ha',start=start,end=end,deposit_million_MT=quantity,
                remarks=remark,review=' | '.join(issue),table_row=j,row_sha256=digest('|'.join(r)),**evidence(f,p)))
    assert len(a)==119 and sum(r['id'][0]=='B' for r in a)==81
    assert len({r['row_sha256']for r in a})==119
    assert len({tuple(v[k]for k in ('name','locality','district','area','start','end'))for v in a})==118
    b=[]
    sums=[]
    for p in range(229,233):
        for j,r in enumerate(grid[p],1):
            quarry=p>=231
            sect='quarries' if quarry else 'talc' if p==230 or j>27 else 'quartzite' if j<14 else 'limestone and marble'
            if r[0]=='TOTAL':
                est,area=(r[8],r[7]) if quarry else r[4:6]
                subset=[z for z in b if z['section']==sect]
                for k,v in [('area_acres',area),('million_MT',est)]:
                    vals=[amount(x[k])for x in subset]
                    rec=total(vals)
                    sums.append(dict(section=sect,field=k,stated=v,rows=len(vals),numeric=sum(t is not None for t in vals),
                        sum_visible=str(rec),difference=str(rec-amount(v)),table_row=j,**evidence(f,p)))
                continue
            if (p==229 and j==1) or (p==231 and j<=2):continue
            if quarry:
                no,_,name,form,district,start,end,area,quantity=r
                mineral=nature=''
            else:
                no,mineral,_,name,quantity,area,nature=r
                form=district=start=end=''
            candidates=[z for z in a if z['name'].casefold()==name.casefold()]
            if quarry and len(candidates)>1:candidates=[v for v in candidates if v['start']==start]
            reason='name only'
            if not candidates:reason='no identical name'
            if len(candidates)>1:reason='more than one match'
            if len(candidates)==1:
                z=candidates[0]
                if quarry:
                    checks={'start':start==z['start'],'expiry':end==z['end'],'area':amount(area)==amount(z['area']),
                            'estimate':amount(quantity)==amount(z['deposit_million_MT'])}
                    bad=[k for k,ok in checks.items()if not ok]
                    reason='compare '+', '.join(bad)+' as printed' if bad else 'same name, date strings, area and estimate'
                elif z['area_unit']=='ha':reason='different area units'
                elif amount(z['area'])!=amount(area):reason='compare area'
                else:reason='name and area agree'
            b.append(dict(id=('VII' if quarry else 'VI')+f'-{p}-{j:02d}',section=sect,serial=no,name=name,mineral_cell=mineral,
                form=form,district=district,start=start,end=end,area_acres=area,million_MT=quantity,nature=nature,
                basis='deposit' if quarry else 'FMFS mineable reserve',other_rows=' '.join(x['id']for x in candidates),
                test=reason,table_row=j,row_sha256=digest('|'.join(r)),**evidence(f,p)))
    assert len(b)==92 and len(sums)==8
    return a,b,sums

# Candidate review is explicit. Shared tokens never assign a lease to a coordinate.
LEASE={
 '195-05':'M26','195-06':'M25','195-07':'M24','195-08':'Q62','195-09':'Q58',
 '195-11':'Q45','195-12':'Q42 Q44','195-13':'Q66','195-17':'Q63 Q64','195-18':'Q38',
 '195-20':'Q63 Q64','195-22':'Q50','196-01':'Q59','196-03':'Q57',
 '196-05':'M11','196-06':'M10','196-07':'M13','196-08':'M7','196-09':'Q21','196-11':'Q40',
 '196-14':'M20','196-15':'M2','196-16':'M4','196-18':'M5','196-20':'Q19','196-21':'M1',
 '196-22':'M23','196-23':'M22','196-24':'M19','196-25':'M21','196-26':'M3',
 '197-02':'Q3','197-03':'Q19','197-04':'Q4 Q5','197-06':'M16','197-07':'M15','197-09':'M28',
 '197-10':'M17','197-13':'Q31','197-16':'M8','197-17':'M9','197-24':'M27','197-25':'Q67',
 '198-04':'Q49','198-05':'Q46','198-06':'Q47','198-08':'Q20','198-09':'Q28',
 '198-12':'Q56','199-06':'Q37','200-05':'Q12'}
def compare(a,m):
    candidates=[]
    for r in a:
        if r['id'][1:] not in LEASE:continue
        names=LEASE[r['id'][1:]].split()
        for n in names:
            key='BT'+n[0]+'-'+n[1:]
            site=m[key]
            district=r['district'].split(', ')[-1]
            area={'Chukha':'Chhukha','Trashigang':'Tashigang','Wangdue':'Wangdue Phodrang'}.get(district,district)
            same=site['district']==area
            reason=('different product or class' if r['id'] in ('B196-09','B196-20','C199-06') else
                    'different district' if not same else
                    'multiple candidates' if len(names)>1 else
                    'exact label and district' if r['name']==site['name'] else 'name variant and district')
            candidates.append(dict(lease=r['id'],candidate=key,lease_name=r['name'],centre_name=site['name'],
                lease_district=district,centre_district=site['district'],test=reason,lease_page=r['url'],centre_url=site['url']))
    return candidates

# Use location and operator as well as the product and name. Only three decisions are placements.
REVIEW={
 12:('M28','B197-09','Same gypsum name, Pemagatshel and SMCL. The mine page adds Shumar Gewog.'),
 13:('M9','B197-17','Maure versus Mouri. Iron and Dagana agree. Operator continuity not checked.'),
 17:('M11','B196-05','Name, quartzite and district agree. The printed lease ends in August 2024. Later continuity unverified.'),
 18:('M23','B196-22','Tintalai, Tintale and Titaley. District and product agree. A second Lampathey lease gives Tintale as its site.'),
 19:('M7 M10 M11 M13','','Several quartzite mines in Chhukha. No name beyond the town reference.'),
 20:('Q30','','Dzongthong versus Dzongthung. SMCL, Bartsham and Trashigang agree. DGM supplies the stone label. Retain the yearbook quartzite term separately.'),
 21:('M2','B196-15','Same name, dolomite, district and SMCL. The operator specifies Nyoenpaling. Old lease area differs.'),
 22:('Q19','B196-20','Limestone mine and stone quarry appear separately in the audit. The Hourikhola point names stone.'),
 23:('M15','B197-07','Kangrezi versus Kangrizi. Same district and limestone. No current lease tie.'),
 24:('M16','B197-06','Marung Ri versus Marungri. District and limestone agree. No common identifier.'),
 25:('M4','B196-16','Penden limestone in Samtse. Need a lease map tying the surveyed area to the facility.'),
 26:('','B196-19','Uttare appears in the lease appendix. No matching DGM centre identified.'),
 27:('','B198-14','Homdhar is a historical lease. No mapped site identified.'),
 28:('','','The Tading locality does not identify a unique quarry.'),
 29:('','B197-12','An Ngangsing lease in Pemagatshel. No matching centre identified.'),
 30:('','B198-10','Tsangkhar lease only. No matching centre identified.'),
 31:('','B196-10','Sadu Madu lease in Chhukha. No matching DGM talc point.')}
def facilities():
    from druk import PLACEMENTS
    rows=[]
    for r in tab('Vugg-Yearbook.csv'):
        if r['country']!='Bhutan':continue
        fid=r['facility']
        refs,prev,reason=REVIEW[int(fid[-4:])]
        candidates=' '.join('BT'+k[0]+'-'+k[1:]for k in refs.split())
        # This register compares survey centres only. MAS has its own review.
        from paro import PLACE
        centre=PLACEMENTS.get(fid,'')
        assert (centre or PLACE.get(fid,''))==r['site']
        if centre:
            assert candidates==centre and 'SMCL' in r['operator']
        rows.append(dict(facility=fid,name=r['name'],district=r['division'],form=r['form'],
            candidates=candidates,lease=prev,site=centre,reason=reason,
            entry=r['entry'],record=r['record'],source=r['source'],sha256=r['sha256']))
    assert len(rows)==17
    return rows

def situations(centres,changes):
    from shapely.geometry import shape, Point
    from shapely.ops import transform
    from pyproj import Transformer
    from druk import read
    projects={z:Transformer.from_crs(4326,32600+z,always_xy=True).transform for z in (45,46)}
    bounds={x['properties']['fid']:shape(x['geometry']) for x in read('districts.json')['features']}
    coverage=[]
    for k,r in centres.items():
        p=Point(float(r['lon']),float(r['lat']))
        zone=45 if p.x<90 else 46
        project=projects[zone]
        b=transform(project,bounds[int(r['district_fid'])])
        pr=transform(project,p)
        assert b.contains(pr)
        distance=b.boundary.distance(pr)
        coverage.append(dict(site=k,district=r['district'],fid=r['district_fid'],utm_zone=zone,boundary_m=round(distance,1),
            comparison=r['district_screen'],result=r['compare'],world=changes.get(k,'BT'),survey=r['url']))
    pairs=[]
    for i,(k,r) in enumerate(centres.items()):
        for other,s in list(centres.items())[i+1:]:
            az,_,metres=G.inv(float(r['lon']),float(r['lat']),float(s['lon']),float(s['lat']))
            if metres<1000 or r['name']==s['name']:
                pairs.append(dict(first=k,second=other,name=r['name'],other=s['name'],metres=round(metres,1),
                    bearing=round(az%360,2),match='same label' if r['name']==s['name'] else 'under 1 km'))
    return coverage,pairs

def profiles(centres):
    # Profile years describe SMCL, not the beginning of mining at a site.
    data=[]
    for k,site,since,check in [('hab','BTM-14',2016,'Phuntshothang'),('tsho','BTM-18',2017,'Martsalla'),
            ('dzong','BTQ-30',2018,'Bartsham'),('khoth','BTM-28',2019,'Shumar'),('chuna','BTM-2',2020,'Nyoenpaling'),
            ('rish','BTM-17',2021,'Dewathang')]:
        f=k+'.html'
        s=body(f)
        assert check in s and str(since) in s and 'State Mining Corporation' in s
        def value(where):
            return re.search(r'[0-9][0-9,]*(?:\.[0-9]+)?',s.split(where,1)[1])[0]
        assert 'production capacity' in s
        caution={'rish':'Annual report 2020 describes an earlier suspended Reshore operation. The 2021 date is the operator profile year.',
            'chuna':'Historical lease and profile areas differ. No polygon continuity assumed.',
            'khoth':'Takeover authorization in 2018. Profile operation from 2019. Historical and later areas differ.',
            'tsho':'Page heading Tshophangma, text Tshopangma, 2025 annual report Tshogphama.',
            'dzong':'SMCL aggregate volumes can include crushing. Do not add output to inputs.'}.get(k,'')
        data.append(dict(site=site,name=centres[site]['name'],operator_year=since,gewog=check,
            geological_MT=value('Geological Reserve:'),mineable_MT=value('Mineable Reserve:'),
            capacity_MT_year=value('Average Annual Production:'),lease_acres=value('Total Leased Area:'),
            review=caution,url=url(f),file=f,sha256=sha(f),body_sha256=digest(s)))
    return data

# Printed quantities, where they are reported. Site attribution requires a named operation.
OUTPUT=[
 (16,17,'Coal','12,292.318','Habrang · five months','BTM-14'),
 (17,14,'Coal','40,729.77','Habrang','BTM-14'),
 (17,14,'Coal','12,892.38','Tshophangma','BTM-18'),
 (17,14,'Coal','53,622.15','Two mines combined'),
 (18,12,'Coal','80,253.154','Habrang and Tshophangma combined'),
 (18,12,'Aggregates','32,194.64','Crushing plants at Dzongthung and Dzungdi'),
 (19,13,'Gypsum','512,218','Khothakpa','BTM-28'),
 (19,14,'Coal','77,670','Continued from PDF 13'),
 (20,14,'Gypsum','392,872.02','Company'),
 (20,15,'Coal','92,781.80','Compare PDF 5, target of 92,625.58 fulfilled'),
 (20,15,'Boulders','75,101.10','Quarry and crushing plant'),
 (20,15,'Aggregates','55,379.15','Quarry and crushing plant'),
 (20,15,'Dolomite','307,315.15','From November. Crushed tonnes excluded'),
 (21,16,'Gypsum','364,421.58','Company'),
 (21,17,'Coal','100,139.82','Company'),
 (21,18,'Dolomite','1,778,371.33','Company'),
 (21,19,'Boulders','86,421.8','Company'),
 (21,19,'Aggregates','63,715.52','Company'),
 (22,15,'Gypsum','472417.94','Company'),
 (22,16,'Coal','115,359','Four mines combined'),
 (22,16,'Coal','25,321','Majuwa contribution. Mujuwa name unconfirmed'),
 (22,16,'Dolomite','2,673,935','Company'),
 (22,17,'Boulders','57,979.16','Dzongthung','BTQ-30'),
 (22,17,'Aggregates','41,237.37','Dzongthung','BTQ-30'),
 (23,13,'Gypsum','571,383.55','Company'),
 (23,14,'Coal','163,022.52','Four mines combined'),
 (23,14,'Coal','30,122.67','Majuwa contribution only'),
 (23,15,'Dolomite','3,099,703','Company'),
 (23,15,'Boulders','50,142.25','KPI achievement'),
 (23,15,'Aggregates','35,652.44','KPI achievement'),
 (24,12,'Gypsum','655,235.81','Company'),
 (24,12,'Coal','166,492','Company'),
 (24,13,'Dolomite','2.78','Company, rounded'),
 (24,13,'Boulders','50,117','Company'),
 (24,13,'Aggregates','35,677','Company'),
 (25,14,'Gypsum','631,304','Company'),
 (25,14,'Dolomite','3,176,675','Company'),
 (25,15,'Boulders','262,310.62','Company'),
 (25,15,'Aggregates','181,385.93','Company')]
def production():
    values=[]
    for n,(year,page,k,v,note,*site) in enumerate(OUTPUT,1):
        f=f'op{year}.pdf'
        s=text(f,page)
        visual=year in (18,22)
        if visual:assert not s
        else:assert v in s,(n,v)
        scope='part' if (year==17 and site or 'contribution' in note) else 'total'
        r=dict(id=f'P{n:02d}',year=2000+year,material=k,quantity=v,unit='million MT' if v=='2.78' else 'MT',
            scope=scope,site=site[0]if site else '',context=note,check='visual transcription' if visual else 'text and section',
            **evidence(f,page))
        if visual:r['page_sha256']=''
        values.append(r)
    assert sum(amount(r['quantity'])for r in values if r['year']==2017 and r['scope']=='part')==amount(values[3]['quantity'])
    assert '92,625.58' in text('op20.pdf',5) and '153,044' in text('op25.pdf',14)
    other=[]
    with pdfplumber.open(D/'smcl.pdf',pages=[21])as doc:
        data=doc.pages[0].extract_tables()[0][5:]
    for row in data:
        product,reserves,plan,target,actual,period,balance=[s for s in row if s]
        assert amount(reserves)-amount(actual)==amount(balance)
        lo,hi=map(int,period.split('-'))
        v=[r for r in values if lo<=r['year']<=hi and r['material']==product and r['scope']=='total']
        qty=total(amount(r['quantity'])for r in v)
        assert len(v) in (0,hi-lo+1)
        other.append(dict(material=product,reserves_MT=reserves,target_period=plan,target_to_2022_MT=target,actual_MT=actual,
            period=period,remaining_MT=balance,selected=' '.join(r['id']for r in v),sum_selected_MT=str(qty)if v else '',
            selected_minus_audit_MT=str(qty-amount(actual)) if v else '',**evidence('smcl.pdf',21)))
    assert 'separate document' in text('smcl.pdf',67)
    return values,other

def chart(outputs,balances):
    # Actual (orange) labels and target (blue) labels were read from the page image.
    result=[]
    for bal,(name,start,actual,target) in zip(balances,[
        ('Coal',2016,[12292,53622,80253,77670,92526,100140,115359],[41055,73606,89557,79353,83805,90021,206773]),
        ('Quartzite',2018,[28660,28148,75101,86422,57979],[190944,189540,367146,160056,147420]),
        ('Gypsum',2019,[512282,392872,364422,472418],[511250,481853,517599,436472]),
        ('Dolomite',2020,[307315,2085686,2673935],['',1267993,3005845])],strict=True):
        assert name==bal['material'] and sum(actual)==amount(bal['actual_MT'])
        for j,(value,aim) in enumerate(zip(actual,target,strict=True)):
            year=start+j
            basis='Boulders' if name=='Quartzite' else name
            match=[r for r in outputs if r['scope']=='total' and r['material']==basis and r['year']==year]
            v=match[0] if match else None
            gap=Decimal(value)-amount(v['quantity']) if v else ''
            note='Different product label. Boulders comparison only.' if name=='Quartzite' else ''
            if (name,year)==('Coal',2020):note='Compare production in PDF 15 with the different target on PDF 5.'
            if (name,year)==('Gypsum',2019):note='The audit gives 512,282. The operator gives 512,218.'
            if (name,year)==('Dolomite',2020):note='Outside the printed 2021–22 operation period but included in the sum.'
            if (name,year)==('Dolomite',2021):note='The audit figure equals the rounded sum of 2020 and 2021 operator figures. Cause unconfirmed.'
            result.append(dict(material=name,year=year,figure_MT=value,figure_target_MT=aim,compare=v['id'] if v else '',
                operator_MT=v['quantity'] if v else '',figure_minus_operator_MT=str(gap),review=note,locator='Fig. 3 · visual labels',
                **evidence('smcl.pdf',22)))
    assert 'November 2020' in text('smcl.pdf',22) and '1,778,371.33' in text('op21.pdf',6)
    return result

def archive():
    events=[]
    def event(key,spot,fact,limit,anchor):
        s=body(key)
        assert anchor in s,(key,anchor)
        events.append(dict(id=f'R{len(events)+1}',locator=spot,observation=fact,limit=limit,anchor=anchor,
            file=key,url=url(key),sha256=sha(key),body_sha256=digest(s)))
    event('f153.html','Р-153 · Scope','Industrial plan, annual technical reports and geological party reports.','The inventory description cannot identify a pit drawing.','Годовые технические отчеты')
    event('f153.html','Р-153 · History','23 February 1960. The Chita economic council decided to stop extraction at Bukuka.',
        'The decision does not establish a last shift.','23 февраля 1960')
    event('f153.html','Р-153 · History','June 1960. Liquidation of the mine.','Separate administrative event.','В июне 1960')
    event('i153.html','Р-153 / 1 · 1935–1955','Reports on operations and capital works.','No identification of sample 3/56 in the heading.','1935-1955')
    event('i153.html','Р-153 / 2 · 1942–1960','Production, planning and geological teams including Antonova Gora and Belukha.',
        'Coverage includes 1956. The heading does not identify the specimens.','1942-1960')
    event('i153.html','Catalogue footer','This service is no longer supported. The archive directs users to ГКУ ГАЗК.',
        'Zero online units cannot rule out physical holdings.','Поддержка сайта не осуществляется')
    for j,address in enumerate(['Р-153 / 1','Р-153 / 2','Р-1908 / 2']):
        f='GetUnitsCount'+str(j)+'.html'
        event(f,address+' · public counter','The catalogue reports zero online units.',
            'Check paper inventories. No negative claim about underlying documents.','Единиц хранения(0)')
        if j<2:
            f='Units'+str(j)+'.html'
            assert not fromstring((D/f).read_text('utf8')).xpath('//tr[td]')
            event(f,address+' · public listing','Column headings only.','No item number or drawing.','№ описи')
    event('buk.html','Bybin · regional encyclopedia','Approximately 50 t of tungsten during 1915–17. Ore extraction resumed in 1926.',
        'Material as described. No conversion to WO₃ or yearly split.','50 т вольфрама')
    event('buk.html','Bybin · concentrator','Gravity concentrator capacity of 65,000 tonnes of ore per year.',
        'Capacity does not establish output.','65 тыс. т руды')
    event('buk.html','Bybin · enterprise','The account dates mothballing to 1962.',
        'Different date and subject from the archive chronology. No evidence of two more production years.','1962 предприятие')
    return events

def populations():
    # Columns 11 and 15 change meaning with the fluid system. Two labels span split rows.
    with pdfplumber.open(D/'him.pdf',pages=[6])as doc:
        grid=doc.pages[0].extract_table()
    assert len(grid)==27 and 'aqueous-carbonic' in grid[26][0]
    items=[]
    for lo,hi,rock,credit in [(10,13,'Mylonites','Mukherjee et al. 2012'),(14,16,'Migmatite','Kumar et al. 2022'),
            (17,19,'Migmatite','Baig et al. 2022'),(21,25,'Metamorphic complex','Sachan et al. 2016 and Singh et al. 2020')]:
        for i in range(lo,hi+1):
            if i==22:continue
            t=grid[i]
            timing=clean(t[6])[::-1].replace(' ','')
            assert timing in ('Primary','Secondary','PrimaryPresumed')
            model=timing=='PrimaryPresumed'
            fluid='H₂O–CO₂' if model or i==25 else 'H₂O–NaCl' if i in (12,13,19) else 'CO₂'
            a,b,c,d,e,f,g,h=[clean(t[j])for j in (11,15,19,23,27,31,34,38)]
            items.append(dict(id=f'H{len(items)+1:02d}',locality='Hunza Valley' if lo==17 else 'Tangse Valley',
                unit=rock,mode='Presumed primary' if model else timing,system=fluid,
                classification='reconstruction' if model else 'population summary',inclusion_reference='-' if model else credit,
                first_column='Th CO₂' if fluid=='H₂O–CO₂' else 'Tm ice',first_C=a,Th_C=b,Vm_cm3_mol=c,
                density_g_cm3=d,salinity_wt_pct_NaCl=e,max_kbar=f,max_C=g,max_km=h,
                locator='p. 226 · Table 1 · body row '+str(len(items)+1),grid_index=i,
                row_sha256=digest('|'.join(map(clean,t))),**evidence('him.pdf',6)))
    assert len(items)==14 and [x['salinity_wt_pct_NaCl'] for x in items if '±' in x['salinity_wt_pct_NaCl']]==[
        '5.96 ±3.39','8.55 ±4.53','6.85 ±6.32']
    return items

def growth():
    # Interpretive edges between populations, never new point assays.
    rows=[]
    for p,spot,a,b,level,obs,limit,anchor in [
        (5,'Study criteria','Host growth under way','Cracks heal during growth','texture',
         'The authors classify 8–17 μm inclusions in those healed cracks as pseudosecondary.',
         'Diagnostic criterion. Cannot order adjacent host minerals.','залеченных в процессе роста'),
        (5,'Study criteria','Several host grains present','Younger fractures cross grains','texture',
         'Secondary inclusions occur along the fractures, with reported sizes of 10–25 μm.',
         'No assignment to a particular working.','секущим несколько зерен'),
        (6,'Bukuka · beryl · group 8','Beryl growth','Late secondary liquid–vapour population','author interpretation',
         'Th 140–190 °C and 4.2–7.9 wt% NaCl equivalent. The gas description includes methane.',
         'Reuse group 8. Do not use the secondary liquid as the initial fluid.','позднему гидротермальному этапу'),
        (8,'Kukulbey · discussion','Greisens','Wolframite-bearing quartz veins','proposed order',
         'The authors propose that the quartz veins followed greisen development.',
         'A regional interpretation. Does not order pyrite against wolframite.','Последующими за грейзенами'),
        (8,'Bukuka · Buk-1 · groups 1 and 2','290–310 °C · Fe and Na','220–250 °C · Na and K','author interpretation',
         'Cooling chloride fluid during development of quartz veins with wolframite and pyrite.',
         'Compare p. 95. Cations inferred from phase behaviour. No Fe concentration.','смену катионного состава'),
        (10,'Kukulbey · conclusions','Na dominant over K','K dominant over Na','regional synthesis',
         'The authors generalize a change in cation predominance across the study.',
         'This cannot supply a K/Na ratio or replace the specific Bukuka discussion on p. 97.','Более поздние растворы')]:
        assert anchor in text('trans.pdf',p).replace(chr(26)+' ','')
        rows.append(dict(id='K'+str(len(rows)+1),context=spot,earlier=a,later=b,basis=level,
            observation=obs,limit=limit,anchor=anchor,printed=89+p,**evidence('trans.pdf',p)))
    return rows

NAMES='centres leases annex totals links facilities map pairs profiles output balances chart archive fluids growth sources'.split()
def build(changes,table):
    sites=tab('Vugg-Druk-centres.csv')
    centres={r['site']:r for r in sites if r['action']=='map'}
    leases,annex,totals=schedules()
    links=compare(leases,centres)
    fac=facilities()
    geo,pairs=situations(centres,changes)
    op=profiles(centres)
    out,balances=production()
    groups=[sites,leases,annex,totals,links,fac,geo,pairs,op,out,balances,chart(out,balances),archive(),populations(),growth()]
    files=set(FILES)|{r['file']for rows in groups for r in rows if 'file'in r}|{'reports.html','cross.json','sm.html'}
    groups.append([dict(file=f,url=url(f),bytes=(D/f).stat().st_size,sha256=sha(f))for f in sorted(files)])
    view={}
    for name,rows in zip(NAMES,groups,strict=True):
        if name!='centres':table('Vugg-Druk-'+name+'.csv',rows)
        view[name]=[{k:v for k,v in r.items()if not k.endswith('sha256')}for r in rows]
    return view
