"""Eruu district, 2020–25 Mongolian accessions and independent mineral evidence."""
from pathlib import Path
from functools import lru_cache
from collections import Counter,defaultdict
from decimal import Decimal as Dec
from shapely.geometry import Point,Polygon
from lxml.html import fromstring
import json,re
from sary import ROOT,tab,sha,pack
import anas as a

D=Path(__file__).resolve().parent/'eruu62'
FUND=[tag+str(y)for tag in ('ng','tz','map','misc')for y in range(23 if tag=='misc'else 20,25 if tag=='misc'else 26)]
TITLE=dict(ng='Exploration',tz='Feasibility',map='State-funded work',misc='Other reports')
BAY=['MV-%06d'%i for i in (16947,22128,17607,8888,21585)]
def b(f):return (D/f).read_bytes()
def url(f):return b(f+'.url').decode().strip()
def j(f):return json.loads(b(f+'.json'))
def seq(v):return ' | '.join(dict.fromkeys(map(str,v)))
@lru_cache(None)
def pages(f):
    import pypdfium2 as pdf
    results=[]
    with pdf.PdfDocument(str(D/(f+'.pdf')))as doc:
        for pg in doc:
            t=pg.get_textpage()
            results.append(' '.join(t.get_text_bounded().split()))
            t.close()
            pg.close()
    return results
def cite(f,n,where):
    return dict(file=f+'.pdf',pdf=n,locator=where,passage_sha256=sha(pages(f)[n-1].encode()),source=url(f+'.pdf')+'#page='+str(n))

def tokens(text):
    """Sort by position. Never upgrade an X exploration number to an M licence."""
    hits=[]
    for m in re.finditer(r'(?<![\w/])([МMXХ])(?:V|В|B)[ –—-]*([0-9]{8}|[0-9]{3,6})(?!\w)',text):
        code=('MV-'if m[1]in 'МM'else 'XV-')+m[2].zfill(6)
        hits.append((m.start(),code,m[0],'Literal'if m[0]==code else 'Normalized'))
    for m in re.finditer(r'(?:(?<![\w/-])|(?<=зөвшөөрөл-))([0-9]{3,6})\s*([AАХX])(?!\w)',text):
        hits.append((m.start(),('MV-'if m[2]in 'AА'else 'XV-')+m[1].zfill(6),m[0],'Suffix'))
    for _,key,t,form in sorted(hits):yield key,t,form

TERMS={'Coal':'нүүрс','Iron':'төмр','Gold':r'\bалт(?:ны|-|,)','Fluorite':r'\bжонш','Limestone':'шохойн чулуу',
       'Copper':'зэсийн|зэс-|зэс,','Tungsten':r'\b(?:гянтболд|вольфрам)','Silver':'мөнгөний','Zinc':'цайрын','Molybdenum':'молибден',
       'Sand':'элсний|элс,|элс хайрга','Gravel':'хайрг','Construction stone':'барилгын чулуу','Clay':'шавр','Tin':'цагаан тугалг',
       'Placer':'шороон','Uranium':'ураны','Gem':'эрдэнийн чулуу','Granite':'боржин','Salt':'давсны','Gypsum':'гөлтгөн',
       'Phosphate':'фосфорит','Underground':r'\bдалд\b','Open':'\\bил\\b','Industry':'үйлдвэр','Veins':r'\bсудалд?\b','Hydrogeology':'гидрогео'}
def tags(p):return [k for k,v in TERMS.items()if re.search(v,p,re.I)]
def items():
    for f in FUND:
        kind=TITLE[f[:-2]]
        for n,p in enumerate(pages(f),1):
            matches=list(re.finditer(r'(?<!\S)([0-9]{1,3}) ([1-9][0-9]{3,4})(?=\s)',p))
            for i,hit in enumerate(matches):
                part=p[hit.start():matches[i+1].start()if i+1<len(matches)else None].strip()
                key=hit[2]
                dates=re.findall(r'20\d\d-\d\d-\d\d',part)
                year='20'+f[-2:]
                # The archive also has a differently headed copy of the 2021 exploration list.
                note=('Exploration list repeated under feasibility heading'if f=='tz21'else
                      'Conflicting fund number in another list'if key in ('11140','11150')else
                      'Printed row 53 absent before this row'if f=='tz22'and hit[1]=='54'else '')
                evidence={
                  '10454':'North Bayanbulag lignite · exploration years include 1939 and 1951–52. Request early logs and the survey grid.',
                  '10887':'Khajuu Ulaan fluorite · bodies 2, 3, 5 and 7a. Compare 1984–88 drilling with the 2020–22 review.',
                  '11000':'Zuun Tsagaan Del fluorite · extraction and reserve movements, 1977–2024. Distinct from Chuluut Tsagaan Del.',
                  '11093':'Zaamar placers · work from 1988 and 2022–23. Exploration code only.',
                  '10491':'1986–90 research into copper and molybdenum ore and concentrate processing. No evidence for a trapped fluid.',
                  '9078':'Bayanmod · Dalny sector, vein 17, 2009–10 and 2018. No link established to Lidernaya or Bukuka.',
                  '9336':'Yamaat · underground fluorite project, vein 1. Capacity is a design figure.',
                  '9835':'Northeastern central body · III, IV and V. Work in 2015 and 2021.',
                  '10016':'Northeastern central body · surface and underground. Design 3.5 million t/yr, two mining licences.',
                  '11157':'West and southwest of the central area · 2021–23 work. Check the western boundaries.',
                  '11132':'Combined operation · design 6.5 million t/yr. Do not assign to one licence.',
                  '10953':'Tsagaan Shoroot fluorite. Original boundary invalid, no position assigned.'}
                note=evidence.get(key,note)
                pairs=list(dict.fromkeys(tokens(part)))
                row=dict(id=f+'-'+key,year=year,kind=kind,serial=hit[1],fund=key,date=dates[-1]if dates else '',
                    district=' '.join(part[hit.end()-hit.start():].split()[:5])if f.startswith(('tz','ng'))else '',
                    keywords=seq(tags(part)),historical=''if key=='10026'else seq(re.findall(r'\b19[0-8]\d\b',part)),
                    printed=seq(tok for _,tok,_ in pairs),codes=seq(k for k,_,_ in pairs),note=note,
                    row_sha256=sha(part.encode()),**cite(f,n,'Fund '+key+' · row '+hit[1]))
                yield row,part,pairs

def here(name,text):
    # Recognize inflected district names at word starts, not inside another district name.
    name=a.norm(name)
    if len(name)<3:return False
    return any(a.norm(s).startswith(name)for s in re.split(r'[^\w-]+',text))
def matches(c,p):
    hits=[]
    txt=a.norm(p)
    for l,k in [('Province','aimag'),('District','soum')]:
        if here(c[k],p):hits.append(l)
    if a.norm(c['aimag'])==a.norm(c['soum'])and txt.count(a.norm(c['aimag']))<2 and 'District'in hits:hits.remove('District')
    holder=a.org(c['holder_mn'])
    if len(holder)>=4 and holder in txt:hits.append('Holder')
    for part in c['native'].split('|'):
        if len(a.norm(part))>=5 and a.norm(part)in txt:
            hits.append('Area name')
            break
    return hits
def compare(key,pub,part,codes,ref):
    for i,(k,token,form)in enumerate(codes,1):
        c=ref.get(k)
        hits=matches(c,part)if c else []
        term=a.witness(part)
        if term and not re.search('ашигла|олборл',term,re.I):
            check=re.search(r'\b(?:ашигла|олборл)\w*',part,re.I)
            term=check[0]if check else ''
        need='Holder'in hits or 'Area name'in hits
        if not c:verdict='No March code'
        elif k.startswith('XV-'):verdict='Exploration only'
        elif pub!='Feasibility':verdict='Archive lead'
        elif not term:verdict='Check project type'
        elif c['valid']!='yes':verdict='Invalid geometry'
        elif c['consistent']!='yes'or not c['control']:verdict='Check boundaries'
        elif not {'District','Province'}.issubset(hits)or not need:verdict='Check identity'
        elif form=='Suffix'and len(hits)<4:verdict='Check suffix'
        elif c['site']:verdict='Mapped earlier'
        else:verdict='Feasibility link'
        yield dict(id=key+'-'+str(i),entry=key,code=k,token=token,form=form,agreement=seq(hits),term=term,
                   kind=pub,decision=verdict)

def survey():
    g,=[v['g']for v in a.polygons('')if v['CODE']==BAY[0]]
    coords=list(g.exterior.coords)[:-1]
    assert len(coords)==35 and coords[1]==coords[27] and len(set(coords))==34 and not g.is_valid
    ring=coords[1:28]
    boundary=coords[:2]+coords[28:]
    hole=Polygon(ring)
    ground=Polygon(boundary,[ring])
    assert ground.is_valid and hole.is_valid and ground.intersection(hole).area==0
    assert round(a.ha(hole),2)==11.63 and abs(a.ha(ground)-649.01)<.11
    assert abs(a.ha(g)-a.ha(ground))<.0001
    observed=[]
    for f in ('p6853','p344'):
        points=[]
        for n in (2,3):
            t=pages(f)[n-1]
            for m in re.finditer(r'107\s+(\d+)\s+([0-9.]+)\s+49\s+(\d+)\s+([0-9.]+)',t):
                ix=len(points)
                lon,lat=coords[ix]
                dx=(lon-107)*3600-int(m[1])*60-float(m[2])
                dy=(lat-49)*3600-int(m[3])*60-float(m[4])
                assert max(abs(dx),abs(dy))<=.005
                points.append(dict(id=f+'-'+str(ix+1),code=BAY[0],row=ix+1,role='Junction'if ix in (1,27)else
                    'Exclusion'if 1<ix<27 else 'Exterior',dms=m[0],lon=lon,lat=lat,dx_sec=round(dx,7),dy_sec=round(dy,7),
                    **cite(f,n,'Licence table · vertex '+str(ix+1))))
        assert len(points)==35
        observed.extend(points)
    assert [v['dms']for v in observed[:35]]==[v['dms']for v in observed[35:]]
    assert '11.63' in pages('p5041')[3] and '649.01' in pages('p5041')[3]
    return observed,ground

@lru_cache(None)
def selection():
    ref={r['id']:r for r in tab('Anas-licences')}
    archive,checks=[],[]
    selected=defaultdict(list)
    for r,part,toks in items():
        archive.append(r)
        kind=r['kind']if r['year']!='2021'or r['kind']!='Feasibility'else 'Repeated list'
        for v in compare(r['id'],kind,part,toks,ref):
            checks.append(v)
            if v['decision']=='Feasibility link':selected[v['code']].append(r['id'])
    corners,g=survey()
    assert any(v['entry']=='tz22-10016'and v['code']==BAY[0]for v in checks)
    selected[BAY[0]].append('tz22-10016')
    sites=[]
    for k,entries in sorted(selected.items()):
        c=ref[k]
        assert not c['site']
        x,y=float(c['lon']),float(c['lat'])
        if k==BAY[0]:
            pt=g.centroid if g.contains(g.centroid)else g.representative_point()
            x,y=pt.x,pt.y
            assert a.lookup()(pt)['unit']==c['unit']
        sites.append(dict(id=k,site='MNF-'+k[3:],name=c['name'],native=c['native'],holder=c['holder'],commodity=c['commodity'],
            province=c['province'],district=c['district'],control=c['control'],lon=x,lat=y,area_ha=c['area_ha'],
            decision='Survey exclusion'if k==BAY[0]else 'Feasibility reference',entries=seq(entries),file=c['file'],
            locator=c['locator']+' · '+entries[0],source=c['source']))
    return archive,checks,corners,sites
def register(put,links,table):
    for r in selection()[-1]:
        key='anas61/'+r['file']
        links[key]=a.url(r['file'])
        put(r['site'],'MNF',r['lon'],r['lat'],'Mongolia',r['province'],r['name'],r['decision'],r['commodity'],'',
            'Mongolia · project and licence check',r['source'],r['commodity'],file=key,locator=r['locator'],
            locality=r['district'],position='Licence area reference only. No pit coordinate. Check the filing date and project scope.')

def planning(archive):
    # Reference-only NIRD index. Keep just an audit trail to the original record.
    by=defaultdict(list)
    for r in archive:
        if r['file']!='tz21.pdf':by[r['fund']].append(r['id'])
    for k in ('index','archive'):
        for v in tab('Paro-'+k):
            by[v['fund']].append('Paro/'+k+'/'+v['fund'])
    seen=[]
    for file in ('d0','d1'):
        for f in j(file)['features']:
            r=f['properties']
            assert r['GEO_NOTE']=='approx: nomenclature cell center'
            oid=r['OBJECTID']
            seen.append(oid)
            funds=re.findall(r'\b\d{4,5}\b',r['REPORT_NO'])
            candidates=[v for n in funds for v in by[n]]
            k=r['NO']
            note={'260':'Northern central body · III and IV · check also 261',
                  '261':'Northern central body · III and IV · check also 260',
                  '289':'Northern central body · V. Do not assume eastern V.',
                  '363':'Modot group · Bayan Mod. No sampled vein identifier.',
                  '364':'Modot group · Gidrostvor. No sampled vein identifier.',
                  '365':'Bayanmod. No sampled vein identifier.'}.get(k,'')
            yield dict(id='D'+str(oid),number=k,mineral=r['MIN_CODE'].strip(),sheet=r['NOMENCL'].strip(),
               funds=seq(funds),entries=seq(candidates),codes=seq(code for code,t,form in tokens(r['LICENSE'])),
               precision='Map sheet centre only',note=note,file=file+'.json',locator='Deposits_2026 · OBJECTID '+str(oid),
               record_sha256=sha(json.dumps(f,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()),
               source=j('dmeta')['url']+'/0/query?objectIds='+str(oid)+'&outFields=*&returnGeometry=false&f=pjson')
    assert sorted(seen)==sorted(j('dids')['objectIds']) and len(set(seen))==1075

IMPACT={8016:'Joint surface and underground project',8975:'Northeastern ore body · open pit',
    8978:'Northeastern ore body · underground',9712:'Joint surface and underground project',
    9096:'Eastern ore body V · underground',8317:'Ulaanbulag',7305:'Tumurtiin Ovoo · bundled filing'}
def filings():
    reports={r['id']:r for r in tab('Anas-reports')}
    for k,n in IMPACT.items():
        f='r'+str(k)+'.html'
        key='E'+str(k)
        rows=fromstring(b(f).decode()).xpath('//tr')
        v={i:' '.join(rows[i].text_content().split())for i in (2,4,8,11)}
        codes=seq(code for code,t,form in tokens(v[11]))
        yield dict(id=key,company=v[2].split('нэр')[-1].strip(),approved=v[4].split()[-1],scope=n,codes=codes,
            label=v[11].split('дугаар')[-1].strip(),file=f,locator='EIC '+str(k)+' · fields 2, 4, 8 and 11',
            fields_sha256=sha('\n'.join(v.values()).encode()),source=reports[key]['source'])

def history():
    for i,(date,delta,after,note)in enumerate([
        ('2011-11-10','935.65','935.65','Original grant at Khandgait'),
        ('2014-09-12','-275.01','660.64','Partial transfer to Bold Tumur Eruu Gol'),
        ('2022-09-09','-11.63','649.01','Returned area overlapping a special protection zone for water bodies')],1):
        yield dict(id='A'+str(i),code=BAY[0],date=date,change_ha=delta,remaining_ha=after,note=note,
            **cite('p5041',4,'Chapter I · opening paragraph · event '+str(i)))
def production():
    for f,n,date,rows in [
        ('p9211',3,'2022-10-20','2832.6 2030.57 71.7|2568.03 1854.28 72.2|992.34 661.09 66.6'),
        ('p7779',2,'2024-10-25','7116.01 3076.319 43.2|6405.47 2757.283 90.8|3037.188 1196.388 39'),
        ('p5041',4,'2025-10-23','5612.6 3217.5 57.3|5066.0 2993.8 59.1|2460.3 790.1 32.1'),
        ('p2290',3,'2023 YTD · cutoff unspecified','13445.065 6679.845 49.7|12397.277 6013.954 48.5|4296.370 2510.393 58.4'),
        ('p4525',2,'2024-10-20','106352.567 5562.312 11914.881|92944.177 4954.411 97898.589|55151.568 2553.212 57704.780|54957.691 2669.246 57626.937|46492.432 2021.393 48513.825')]:
        joint=f in ('p2290','p4525')
        additive=f=='p4525'
        for i,t in enumerate(rows.split('|'),1):
            x,y,z=t.split()
            estimate=Dec(x)+Dec(y)if additive else round(100*Dec(y)/Dec(x),3)
            warning=('Different cutoff dates. Large discrepancy in printed cumulative column.'if additive and i==1 else
                'Cumulative column ends four days later.'if additive else
                'Check percentage against plan and actual.'if abs(estimate-Dec(z))>Dec('.5')else '')
            yield dict(id='P'+f[1:]+'-'+str(i),company='Bold Tumur Eruu Gol'if joint else 'Infinity Space',
               scope='Bayangol joint · MV-008888 and MV-017607'if joint else 'Khandgait · MV-016947 project',
               date=date,measure=['Total rock','Overburden','Ore mined','Ore processed','Product'][i-1],
               unit=('М.М3'if i<3 else 'М.ТН')if additive else ('thousand m³'if i<3 else 'thousand t'),
               initial='2007–2023'if additive else 'Annual plan',base=x,actual=y,
               field='2007 to 2024-10-24'if additive else 'Printed %',printed=z,
               test='Base + actual'if additive else '100 × actual / plan',calculated=str(estimate),note=warning,
               **cite(f,n,('Table 1.1'if f=='p5041'else 'Table 1')+' · row '+str(i)))
def trail():
    for i,(key,f,n,where,note)in enumerate([
        ('MNG0026','p369',4,'§1.1','Ulaanbulag gold spans Mandal in Selenge and Bornuur in Töv. A point in Töv does not exclude Selenge.'),
        ('MNG0026','p369',5,'Permit table','15285A corresponds to MV-015285. Fund 10058 names both districts and the mining licence.'),
        ('MNG0034','p7637',2,'General information','Tumurtiin Ovoo is 13 km north of Baruun-Urt in Sükhbaatar soum. Town reference only.'),
        ('MNG0034','p3652',3,'Project description','Zinc operation. Use the project location with the separate boundaries on the following page.'),
        ('MNG0034','p3652',4,'Tables 1 and 2','38.78 ha MV-000723 matches fund 10330. The 634.06 ha MV-020759 is construction stone in the cadastre.'),
        ('MNG0044','p3920',2,'§1','Chuluut Tsagaan Del · open pit from 1982. Shutdown in the 1990s and restart in 2000. Three fluorite licences, no unique placement.'),
        ('MNG0029','p726',4,'Capacity and mine life','37.9 million tonnes ore in 2008–19 for the combined Bold Tumur Eruu Gol operation. Do not apportion to a single licence.'),
        ('MV-016947','p6853',2,'Project and operator','2023 Khandgait open pit. Operator registration 5467268.'),
        ('MV-016947','p344',2,'Project and operator','2025 Bayangol northeastern body, surface and underground. Same registration.'),
        ('MV-016947','p7779',2,'Chapter I','The 2024 account stops its area history at 660.64 ha. See the 2025 retrospective for the 2022 exclusion.')],1):
        yield dict(id='T'+str(i),key=key,note=note,**cite(f,n,where))
def geometry():
    ref={r['id']:r for r in tab('Anas-licences')}
    db={r['CODE']:r['g']for r in a.polygons('')if r['CODE']in BAY+['MV-015285','MV-000723']}
    for k in BAY:
        g=survey()[1]if k==BAY[0]else db[k]
        c=ref[k]
        yield dict(id=k,kind='Licence',site=c['site']or'MNF-016947',area=round(a.ha(g),3),
            shape=json.dumps(g.__geo_interface__['coordinates'],separators=(',',':')),file=c['file'],locator=c['locator'],source=c['source'])
    for r in a.polygons('adm'):
        if r['TYPE']!=3:continue
        g=db['MV-015285'].intersection(r['g'])
        if not g.area:continue
        yield dict(id='U'+str(r['ID']),kind=r['NAME'],site='MCA-015285',area=round(a.ha(g),3),shape='',
            file=r['file'],locator='AdminUnit · FID '+str(r['FID']),source=a.url(r['file']))
    dms=re.findall(r"""113°\s*19'\s*([\d.]+)" 46°\s*47'\s*([\d.]+)" """,pages('p3652')[3].split('Хүснэгт.2')[0])
    assert len(dms)==4
    for i,((x,y),(lon,lat))in enumerate(zip(dms,db['MV-000723'].exterior.coords),1):
        assert abs((lon-113)*3600-19*60-float(x))<=.005 and abs((lat-46)*3600-47*60-float(y))<=.005
        yield dict(id='Z'+str(i),kind='Zinc · vertex '+str(i),site='MCA-000723',area='',shape='',
            file='p3652.pdf',locator='Table 1 · 113°19′'+x+'″ E, 46°47′'+y+'″ N',source=url('p3652.pdf')+'#page=4')

def sources():
    files={'ngs.html':'National Geological Survey · Geological Central Archive · download list',
           'mod.html':'National University of Mongolia · journal entry 6504',
           'mod.pdf':'Schmidt, Kempe & Dandar (2003) · Geological Issues 6, pp. 16–36 · scanned article'}
    for f in FUND:files[f+'.pdf']='Geological Central Archive · '+TITLE[f[:-2]]+' · 20'+f[-2:]
    for k,n in IMPACT.items():files['r'+str(k)+'.html']='EIC · assessment · '+n
    for f in ['dmeta','deposits','dids','d0','d1']:
        files[f+'.json']='National Institute of Regional Development · Deposits_2026 · for planning and reference purposes only'
    for i in [6853,344,5041,7779,9211,2290,4525,726,369,7637,3652,3920]:
        files['p'+str(i)+'.pdf']='Mongolia EIC · environmental management plan or performance report · '+str(i)
    for f,note in files.items():
        yield dict(file=f,path='eruu62/'+f,bytes=len(b(f)),sha256=sha(b(f)),accessed=b(f+'.time').decode().strip(),
            note=note,source=url(f))
    for r in tab('Anas-sources'):
        if re.fullmatch(r'lic\d+\.json|adm-0\.json',r['file']):yield r
    for k in ('Anas-licences','Anas-reports','Paro-index','Paro-archive','Yearbook'):
        p=ROOT/('Vugg-'+k+'.csv')
        yield dict(file=p.name,path='../../'+p.name,bytes=p.stat().st_size,sha256=sha(p.read_bytes()),
            accessed='',note='Related register',source=p.name)
NAMES='sites archive checks planning filings history corners geometry production trail inclusions compositions gases growth formation sources'.split()
def datasets():
    import modoto as m
    from kalba import stringify
    archive,checks,corners,sites=selection()
    return {k:stringify(rows)for k,rows in dict(sites=sites,archive=archive,checks=checks,planning=planning(archive),
        filings=filings(),history=history(),corners=corners,geometry=geometry(),production=production(),trail=trail(),
        inclusions=m.inclusions(),compositions=m.compositions(),gases=m.gases(),growth=m.growth(),formation=m.formation(),
        sources=sources()).items()}
def compact(d):
    return {k:[{c:x for c,x in r.items()if x and not c.endswith('sha256')}for r in rows]
        for k,rows in d.items()if k!='sources'}
def build(table):
    d=datasets()
    assert list(d)==NAMES
    for k,v in d.items():table('Vugg-Eruu-'+k+'.csv',v)
    return compact(d)
