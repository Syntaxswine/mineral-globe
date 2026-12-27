"""Kazakhstan hearing index. Meeting geography is never a mine coordinate."""
from collections import Counter,defaultdict
from urllib.parse import urljoin,parse_qs,urlparse
from turgai import *
import vasilkov
from sary import tab
from sary_studies import strings
QUERIES=['national.html']+['program'+str(i)+'.html' for i in range(8)]
FILES='smith.pdf smith.xlsx vas.pdf solid.pdf 327702.pdf 228771.pdf 234318.pdf 234319.pdf 228759.pdf 224070.pdf 301134.rar 201678.rar 327708.pdf 285517.pdf 285057.pdf 285058.pdf 257595.pdf'.split()
EXTRA=[26450,26451,26797,27165,32888,36511,25210,22637,23660,26667,34598]
REPEATS={32202:29095,32203:29096,32205:29097,33885:29099,29590:29589,28126:31573,
    **dict.fromkeys((24028,24030,24621,25189,25190,35485),24027)}
REVIEW={
    17729:'Sand namesake. Province check failed.',
    25745:'Dolinnoye · malformed 577 field.',
    27732:'Dolinnoye · malformed 577 field.',
    28215:'Shared position with other projects. Seek the Elevatornoye plan.',
    19587:'Influence area only.',
    17226:'Impact and site points differ. Check the allotment.',
    23778:'Sarbai · check the two first-corner variants.',
    23789:'Sarbai · repeats 23778.',
    37586:'Rejected crossing ring. Use explicit plan centre.',
    33023:'First vertex only. Review 60 seconds at 11.'}
def index(sites):
    records={};links=defaultdict(list)
    for d in sites:
        if d['hearing']:links[int(d['hearing'])].append(d['site'])
    for k,v in REPEATS.items():
        x=degrees(parse(v)[0])
        assert x==degrees(parse(k)[0])[:len(x)]
        links[k].extend(links[v])
    for f in QUERIES:
        root=fromstring(read(f))
        for i,a in enumerate(root.xpath('//a[contains(@href,"hearingId")]'),1):
            k=int(a.get('href').split('=')[-1])
            def field(q):return norm(a.getparent().xpath(q)[0].text_content())
            title=field('h6')
            assert not re.search(r'@|http|\d{10}|zoom|код доступа|^[=+@\-]',title,re.I)
            if k in records:
                assert records[k]['title']==title
                records[k]['index_rows']+=' | '+f+':'+str(i)
                continue
            reg=field('p[@class="text-muted"][last()]')
            venue=field('div/p')
            # Store only regional tokens, no meeting address or applicant details.
            match=re.search(r'(?:[А-ЯЁӘІҢҒҮҰҚӨҺа-яёәіңғүұқөһ-]+ (?:область|облысы)|[Оо]бласть [А-ЯӘІҢҒҮҰҚӨҺ][а-яәіңғүұқөһ]+)',venue)
            region=match.group(0) if match else ''
            if region.lower().startswith(('по ','в ','қазақстан ')):region=''
            day=re.search(r'\d\d\.\d\d\.\d{4}',field('div/span[1]'))
            number=re.search(r'регистрации:\s*([0-9]+)',reg)
            published=re.search(r'\d\d\.\d\d\.\d{4}',reg)
            records[k]=dict(hearing=k,registration=number[1]if number else '',published=published[0] if published else '',
                hearing_date=day[0] if day else '',status=field('span'),venue_region=region,title=title,
                index_rows=f+':'+str(i),url=urljoin(url(f),a.get('href')))
    freq=Counter(d['title'] for d in records.values())
    for k,r in sorted(records.items()):
        f=str(k)+'.html'
        note=REVIEW.get(k,'')
        if k in REPEATS:note='Same first '+str(len(parse(REPEATS[k])[0]))+' pairs as '+str(REPEATS[k])+'. No extra marker.'
        state='linked' if links[k] else 'hold' if note else 'index only'
        scanned=path(f).is_file()
        if scanned:
            t=raw(k)
            angles=len(re.findall(ANGLE,t))
            files=fromstring(read(f)).xpath('//a[contains(@href,"LoadFile/")]')
            if state=='index only':state='detail scanned'
        yield dict(**r,identical_titles=freq[r['title']],review=state,sites=' | '.join(links[k]),
            note=note,detail_file=f if scanned else '',angle_hits=angles if scanned else '',
            attachment_links=len(files) if scanned else '',detail_sha256=fingerprint(f) if scanned else '')
def archive(inputs):
    for f in sorted(inputs):
        yield dict(file=f,bytes=path(f).stat().st_size,sha256=fingerprint(f),
            retrieved_utc=read(f+'.time').decode().strip(),url=url(f))
def specimens():
    import openpyxl
    pairs={9:'SKN.8–11 · pyroxene · Fig.18 diopside',23:'SKN.12 · garnet · Fig.18 andradite'}
    f='smith.xlsx';work=openpyxl.load_workbook(path(f),read_only=True,data_only=True)
    desc,probe,laser,_,solution=[list(s.values) for s in work.worksheets[:5]]
    work.close()
    assert all(r[0]=='#25' for r in probe[197:207]) and not any('#25' in str(r[0])for r in desc[3:])
    for i,(label,place,n,e,_,rock,*rest) in enumerate(desc[3:31],4):
        site='KTG-'+str(['Kachar','Sarbai','Sokolov'].index(place)+1)
        t=page('smith.pdf',6).replace('’',"'").replace('”','"')
        assert ' '.join((label,place,n,e)) in t,(i,label)
        num=int(label[1:])if label.startswith('#')else 47 if '#47' in label else 0
        def refs(rows,keys):
            return ', '.join(str(j)for j,r in enumerate(rows,1) if str(r[0]).lower() in keys)
        sol={label.lower()}
        if num:sol.add('ms '+str(num))
        if num==47:sol.add('sr3 (47)')
        if label.startswith('Sok'):sol.add('sok '+label[-1])
        yield dict(id='SM-'+str(i),site=site,sample=label,deposit=place,host=rock,north=n,east=e,
            locator='Sample descriptions A%d:F%d'%(i,i),probe_rows=refs(probe,{'#'+str(num)}),
            laser_rows=refs(laser,{'turgai '+str(num)}),solution_rows=refs(solution,sol),
            candidate=pairs.get(num,''),link_basis='Deposit and number only. Physical split unproven.' if num in pairs else '',
            workbook='https://doi.org/10.17033/DATA.00000316',sha256=fingerprint(f),
            url=url('smith.pdf')+'#page=6',text_sha256=sha(t.encode()))

def receipts():
    selected=[
        (1,'228771.pdf',2,'Kachar pit · operator diagram','Context only'),
        (1,'228759.pdf',43,'53.384448 62.936097','Monitoring record. No sample assignment.'),
        (2,'327702.pdf',2,'Sarbai and South Sarbai · operator diagram','Separate workings'),
        (2,'224070.pdf',14,'53,040994 , 63,06671','Repeated industrial reference'),
        (3,'327702.pdf',2,'Sokolov · operator diagram','Open pit'),
        (3,'301134-1.pdf',34,'1276 53,04099 63,06671','Hold KAZ0139. Same coordinates for underground ATU-1 and surface emissions, near Sarbai.'),
        (4,'234318.pdf',2,'Kurzhunkul · operator diagram','Pit context only'),
        (4,'234319.pdf',13,'53.390034/62.895 259','Reject. Near Kachar.'),
        (5,'327708.pdf',86,'Table 18','Separate mining allotment, 18 vertices'),
        (6,'285517.pdf',11,'53° 27\' 34.35"','Operating complex'),
        (7,'285057.pdf',29,'11 52 6 60 61 18 26','Malformed vertex. No polygon.'),
        (7,'285058.pdf',3,'52°19','General coordinate outside the printed corner range'),
        (7,'solid.pdf',16,'Komar','Solidcore · Varvara feed source, pp.30–31')]
    for i,f,n,ref,note in selected:
        t=page(f,n)
        if ref[0].isdigit()or ref=='Komar':assert ref in t,(f,ref)
        source=f.split('-')[0]+'.rar' if '-' in f else f
        yield dict(site='KTG-'+str(i),file=source,member=f if source!=f else '',pdf=n,locator=ref,
            note=note,url=url(source)+(''if source!=f else '#page='+str(n)),
            sha256=fingerprint(f),text_sha256=sha(t.encode()))
def variants():
    x=parse(23778)[0]
    assert all(degrees(x)==degrees(parse(k)[0])for k in (23789,26450,26451))
    for seconds,member,n in [('53','201678-3.pdf',7),('33','201678-2.pdf',12)]:
        y=[(x[0][0],('62','59',seconds)),*x[1:]]
        if n==12:
            assert all('62o59’33”' in page(member,j) for j in (12,127))
            assert '105,33' in page(member,12)
        else:assert '62 59 53,00' in page(member,n)
        v=degrees(y)
        yield dict(id='SB-'+seconds,site='KTG-2',first_E='62°59′'+seconds+'″',file='201678.rar',
            member=member,pdf=n,reported_km2='105.33',computed_km2=test(v),printed=pack(y),
            geometry=sh.to_geojson(sh.Polygon(v)),url=url('201678.rar'),sha256=fingerprint(member),
            text_sha256=sha(page(member,n).encode()),note='Impact assessment and notices 23778, 23789, 26450, 26451.' if n==7 else 'Mine plan repeats on p.127.')
def members():
    for name,seq in [('201678',2),('201678',3),('301134',1)]:
        member,size,code,digest=json.loads(read(name+'-members.json'))[seq-1]
        assert fingerprint(code+'.pdf')==digest and path(code+'.pdf').stat().st_size==size
        yield dict(file=name+'.rar',ordinal=seq,member=member,local=code+'.pdf',bytes=size,sha256=digest,url=url(name+'.rar'))
def conflicts(data):
    for k,site,why in [(33023,7,'Vertex 11 = 60 seconds. No normalization.'),(37586,5,'Crossing edges. Do not reorder.')]:
        x,s,idx=parse(k)
        if k==37586:assert not test(degrees(x))
        yield dict(site='KTG-'+str(site),file=str(k)+'.html',locator='Normalized textarea offset '+str(idx),
            raw=pack(x),distance_m='',reason=why,url=url(str(k)+'.html'))
    for i,f,coord,ref,note in [(4,'234319.pdf',(62.895259,53.390034),'p.13','Contradicts industrial coordinates in 27165 and 26797.'),
        (7,'285057.pdf',(61+25/60,52+19/60),'p.29 · 52°19′ 61°25′','General pair outside allotment corner range.')]:
        r=data['sites'][i-1]
        yield dict(site=r['site'],file=f,locator=ref,raw=pack(coord),
            distance_m=geod(coord,(float(r['lon']),float(r['lat']))),reason=note,url=url(f)+'#page='+ref.split('.')[1].split()[0])
def growth(samples):
    for i,(earlier,later,note) in enumerate([
        ('Quartz I · pre-ore','Quartz II · ore','Tourmaline and pyrite veins precede the gold stage.'),
        ('Quartz–gold–arsenopyrite association','Quartz–gold–bismuth association','Authors describe superposition. Both include grey and white quartz.'),
        ('Quartz II · ore','Quartz III · post-ore','Barren quartz–fluorite, fluorite–carbonate and quartz–calcite veins cut gold bodies. No ordering within this suite.')],1):
        yield dict(id=f'VG-{i}',earlier=earlier,later=later,note=note,**vasilkov.evidence(4,'Geology · quartz generations and ore assemblages'))
    t=page('smith.pdf',6)
    for r in samples:
        match=re.search(re.escape(r['sample']+' '+r['deposit'])+r' .{0,43}?([Mm]agnetite(?:-apatite)?(?: skarn)? replacing (limestone|clast in andesite breccia))',t)
        if not match:continue
        yield dict(id='G-'+r['id'],earlier=match[2].capitalize(),later=match[1].split(' replacing')[0],
            note='Replacement texture. Co-listed minerals are unordered.',site=r['site'],pdf=6,
            locator='Table 2 p.302 · '+r['sample'],file='smith.pdf',url=r['url'],sha256=fingerprint('smith.pdf'),
            text_sha256=sha(t.encode()))
BASE=['sites','boundaries']
NAMES=BASE+'plans specimens receipts members variants conflicts growth thermal elements gas raman sources'.split()
def datasets(data):
    plans=list(index(data['sites']))
    samples=list(specimens())
    files=set(QUERIES+FILES+[str(k)+'.html'for k in EXTRA])
    files.update(r['detail_file']for r in plans if r['detail_file'])
    assert all(r['file'] in files for r in data['sites'])
    extra=dict(plans=plans,specimens=samples,receipts=receipts(),members=members(),variants=variants(),
        conflicts=conflicts(data),growth=growth(samples),thermal=vasilkov.thermal(),elements=vasilkov.icp(),
        gas=vasilkov.gas(),raman=vasilkov.raman(),sources=archive(files))
    return {**data,**{k:strings(v)for k,v in extra.items()}}
def public(data):
    return {k:[{f:v for f,v in r.items() if f not in ('sha256','text_sha256','detail_sha256','printed','dms')} for r in group]
        for k,group in data.items() if k not in ('sources','members')}
def build(table):
    d=datasets({k:tab('Turgai-'+k)for k in BASE})
    for k in NAMES[2:]:table('Vugg-Turgai-'+k+'.csv',d[k])
    return public(d)
