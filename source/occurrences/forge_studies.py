"""USGS operation references, Odisha inspection evidence and Sweden inclusion analyses."""
from forge import *
from sary_studies import strings
from lxml.html import fromstring
import kiruna
NAMES=BASE+'facilities inspections analyses readings thermal growth review sources'.split()
RELATED={'IND0801':('8460 8986','Two ESL Nadidih projects. Need lease numbers.'),
         'IND0793':('8463 8537','Dhobil and Tatiburu distinguished. One has no working status.'),
         'IND0898':('8501','Operator mismatch. Check transfer history before joining.'),
         'AUS0204':('8059 8074','Solomon hub contains separate Kings and Queens Valley operations.')}
for id in ['BRA0170','BRA0171']:
    RELATED[id]=('8852','Tracker complex spans more than one facility.')
for id in ['KAZ0135','KAZ0136']:
    RELATED[id]=('8577','Keep separate pit references. Tracker groups Sokolovskoi and Sarbai.')
# Index serial numbers (not PDF names). Name, state, commodity, operator and block review.
INDIA="""4 4-1131 5-794 6-1164 7-1167 11-780 16-1076 19-774 20-775 21-1091 24-1124 25-1143 33-1188 34-797 35-765 40-799 42-926 43-1163 44-778 47-1092 51-1055 55-1124 57-1019 58-777 59-787 61-1126 69-783 72-776 75-1131 82-1039 89-928 90-773 92-786 93-767 94-1018 97-1076 98-764 100-781 101-782 102-772 104-1100
5 5-926 6-1124 7-1019 9-781 13-1131 14-1163 16-787 17-780 22-794 23-1055 27-1039 32-1076 34-798 35-928 39-778 40-772 41-1164 42-1167 44-783 50-765"""
def india():
    for line in INDIA.splitlines():
        y,*pairs=line.split()
        for p in pairs:
            n,i=p.split('-')
            yield 'o2'+y+'-'+n,'IND'+i.zfill(4)
import urllib.parse
def inspections():
 for f in ['o24','o25']:
  base=read(f+'.html.url').decode()
  for n,row in enumerate(fromstring(read(f+'.html').decode()).xpath('//tr')[1:],2):
   cells=row.xpath('./td')
   if len(cells)<7:continue
   links=[urllib.parse.urljoin(base,x.strip().replace(' ','%20'))for x in cells[4].xpath('.//a/@href')]
   fields=[' '.join(t.text_content().split())for t in cells]
   yield f,n,fields,links

# Visual transcription from p. 1. Keyed by index serial. No PDF text is available.
SCANS={'o24-91':('30ORI10020','05.11.2024'),'o24-95':('30ORI13072','11.12.2024'),
       'o24-96':('30ORI13073','12.12.2024'),'o24-98':('30ORI08127','08/01/2025'),
       'o25-1':('07ORI363001','22.05.2025'),'o25-3':('30ORI08114','13.08.2025')}
def date_value(text):
    import datetime
    for fmt in ('%d-%m-%Y','%d-%m-%y','%d-%b-%Y','%dth %B, %Y'):
        try:return datetime.datetime.strptime(text.replace('/','-').replace('.','-'),fmt).date().isoformat()
        except ValueError:pass
    raise ValueError(text)
def dated(key,report,t):
    if key in SCANS:
        assert not t
        return 1,SCANS[key][1],'Visual · general information'
    if not report:return None,'','Unlinked'
    import pypdfium2 as pdf
    # Limit to the inspection heading. Ignore execution, previous visits and approvals.
    pat=r'(?i)(?<!last )(date of inspec(?:ti|Ɵ)on|inspection date)\s*[: -]*(& officer accompany |& accompany officer )?(\d{1,2}[-./]\d{1,2}[-./](?:20)?\d{2}(?!\d)(?:\s*&\s*\d{2}/\d{2}/\d{4})?|\d{1,2}th [a-z]+, \d{4})'
    with pdf.PdfDocument(read(report))as doc:
        for i in range(min(len(doc),3)):
            pg=doc[i];txt=pg.get_textpage();p=clean(txt.get_text_bounded());txt.close();pg.close()
            found=re.search(pat,p)
            if found:return i+1,found[3],found[1]
    return None,'','Heading unresolved'
def visit():
    links=dict(india())
    for f,n,g,urls in inspections():
        if not g[0]:continue
        key=f+'-'+g[0]
        assert len(g)==9 and len(urls)<=1
        fac=links.get(key,'')
        report='report/'+f+'-'+str(n)+'.pdf'if urls else ''
        if report:assert url(report)==urls[0]
        t=kiruna.first(report)if report else ''
        if key=='o24-35':assert 'Tantra Raikela Bandhal (TRB)' in t and '30ORI13028' in t
        candidates=set(re.findall(r'\b\d\d[ -]*[A-Z]{3}[ -]*\d{5,6}\b',t))
        raw=next(iter(candidates))if len(candidates)==1 else ''
        pn,dates,field=dated(key,report,t)
        if key in SCANS:raw=SCANS[key][0]
        stated=date_value(g[4])
        reported=[date_value(v.strip())for v in dates.split('&')]if dates else []
        state=('Agrees'if stated in reported else 'Conflict')if dates else 'Unresolved'
        code=re.sub('[ -]','',raw)
        if not re.fullmatch(r'\d\dORI\d{5,6}',code):code=''
        note='Index only. Date has no report link.'if not report else 'First page read visually. Check the scan.'if not t else 'No unique regular Odisha code on page 1.'if not code else 'Page 1 code. Spaces and hyphens removed.'
        if state=='Conflict':note+=' Report and index dates disagree. Both retained.'
        if key in ('o24-49','o24-54'):note+=' One PDF covers two Mahagiri listings. See serials 49 and 54.'
        if key=='o24-35':note+=' Name field expands TRB to Tantra Raikela Bandhal.'
        if key=='o24-68':
            assert 'Name of the Mine Kalta Iron Mine' in t
            note+=' Index says Toda RF. The name field says Kalta Iron Mine. Check lease scope before any link.'
        if key in ('o24-95','o24-96'):note+=' Compare IND0801. Two Nadidih leases unresolved.'
        yield dict(inspection=key,serial=g[0],state=g[1],district=g[2],material=g[3],date=g[4],name=g[5],
            operator=g[6],facility=fac,printed=raw,code=code,note=note,
            index_day=stated,report_dates=dates,report_days=' | '.join(reported),date_page=pn,date_field=field,date_check=state,index=f+'.html',tr=n,
            index_url=url(f+'.html'),report=report,sha256=fp(report)if report else '',
            page_sha256=sha(t.encode())if t else '',url=url(report)if report else '')
def facilities(data,visits):
    lookup={r['site']:r for r in data['projects']if r['site']}
    events={(r['project'],r['ordinal']):r for r in data['events']}
    ids={r['facility']for r in tab('Yearbook')if r['group']=='Iron and steel'}
    by=defaultdict(list)
    for r in tab('Yearbook'):
        if r['facility'] in ids:by[r['facility']].append(r)
    assert set(PLACEMENTS)<=ids and set(RELATED)<=ids and {r['facility'] for r in visits if r['facility']}<=ids
    for k,rows in sorted(by.items()):
        r=rows[0];s=r['site'];new=PLACEMENTS.get(k,'')
        p=lookup.get(new,{})
        q=events.get((p.get('project'),p.get('chosen_row')),{})
        other,why=RELATED.get(k,('',''))
        if new:
            assert s==new and p['iso']==r['code']and p['facility']==k
            why='Named operation in same jurisdiction. Review aliases, operator and scale across editions.'
        if k=='IND0765':why='IBM 2024–25 serial 35 explicitly expands TRB. JSPL and Sundargarh agree.'
        if k in ('IND0771','IND1218'):why='Separate Kirandul Deposit 14 and 14 NMZ project names.'
        if k=='SWE0016':why='Kiruna operation. Check Kirrunavarra spelling. KR2 has its own hanging-wall locality.'
        yield dict(facility=k,name=r['name'],country=r['country'],operator=r['operator'],place=r['place'],
            entries=' | '.join(x['entry']for x in rows),site=s,project=p.get('project',''),tracker=p.get('name',''),
            owner=q.get('owner',''),division=p.get('division',''),other=' | '.join('P'+iron(x)[4:] for x in other.split()),
            inspections=' | '.join(v['inspection']for v in visits if v['facility']==k),
            decision='Operation reference'if new else 'Prior placement'if s else 'Unplaced',note=why,url=r['source'])
def archive():
    files='iron.html coal.html giomt.html gcmt.html giomt.js gcmt.js giomt.geojson gcmt.geojson terms.html download.js gbau.json australia.geojson wac.json wac-box.geojson india.pdf balda.pdf o24.html o25.html smith.pdf supp.xls'.split()
    files.extend(p.relative_to(D).as_posix()for p in sorted((D/'report').glob('*.pdf')))
    for f in files:
        yield dict(file=f,bytes=(D/f).stat().st_size,sha256=fp(f),retrieved_utc=read(f+'.time').decode(),url=url(f))
def datasets(data):
    visits=list(visit())
    extra=dict(facilities=facilities(data,visits),inspections=visits,analyses=kiruna.analyses(),readings=kiruna.readings(),
        thermal=kiruna.thermal(),growth=kiruna.growth(),review=kiruna.review(),sources=archive())
    return {**data,**{k:strings(v)for k,v in extra.items()}}
def public(data):
    return {k:[{f:v for f,v in r.items()if v and not f.endswith('sha256')and f not in ('link','file')}
            for r in rows]for k,rows in data.items()if k not in ('checks','sources')}
def build(table):
    d=datasets({k:tab('Forge-'+k)for k in BASE})
    for k in NAMES[len(BASE):]:table('Vugg-Forge-'+k+'.csv',d[k])
    return public(d)
