"""Independently reconcile the open UK index and the North Pennine addendum."""
import hashlib,json,gzip,csv,re,subprocess,xml.etree.ElementTree as E
from collections import Counter,defaultdict
from pathlib import Path
from decimal import Decimal
OUT=Path('../..')
ARCH=Path('pits28')
def audit():
    with gzip.open(OUT/'Vugg-BritPits.csv.gz','rt',encoding='utf-8-sig',newline='') as f:
        yield from csv.DictReader(f)
def verify(data,rows,table,manifest):
    for f in ('BritPits.csv.gz','British-yearbook.csv','Pennine-fluids.csv','Pennine-growth.csv','Pennine-ratios.csv','Pennine-study.json'):
        filename='Vugg-'+f
        assert hashlib.sha256((OUT/filename).read_bytes()).hexdigest()==manifest['audits'][filename]
    mapped=set();stats=Counter();states=Counter();n=0
    book=data['british']['book']
    shore={r['ref']:r for r in table('Vugg-Fells-coast.csv') if r['extension']=='1'}
    assert len(shore)==2423 and all(not r['common'] and float(r['margin_m'])>15 and r['reprojected']==r['unit'] for r in shore.values())
    assert len(book)==449 and len([r for r in book.values()if r['site']])==245
    assert sum(r['status']=='Assumed active' and bool(r['site']) and r['bgs_status']!='Active' for r in book.values())==80
    for y in table('Vugg-British-yearbook.csv'):
        assert y=={k:str(v) for k,v in book[y['facility']].items()}
    for t in audit():
        stats[t['decision']]+=1
        ids=list(map(int,t['object_ids'].split('|')))
        n+=len(ids)
        key='BGP-'+t['bgs_reference']
        if not t['site']:
            assert key not in rows and not t['yearbook']
            continue
        assert key==t['site'] and key not in mapped
        mapped.add(key)
        assert (t['interior']=='GB' or t['bgs_reference'] in shore) and float(t['residual_m'])<15
        row=rows[key]
        assert row[:4]==[float(t['longitude']),float(t['latitude']),t['name'].strip(),'United Kingdom']
        s=t['status'];states[s]+=1
        assert data['regional'][key]==dict(source='BGP',bp=[s,int(t['easting']),int(t['northing']),ids,int(t['test_epsg']),float(t['residual_m']),t['name_clue'],t['yearbook']])
        if t['yearbook']:
            y=book[t['yearbook']]
            assert key==y['site'] and row[6]==y['bgs_status']
            assert '|'.join(x for x in (row[4],*row[5].split(', '))if x)==y['commodity']
        else:assert not (row[4] or row[5])
    assert sum(stats.values())==258700 and stats==data['british']['stats'] and n==264550
    assert states==data['british']['states']
    assert len(mapped)==143944 and mapped=={k for k in rows if k.startswith('BGP-')}
    assert data['regional']['BGP-3684']['bp'][3]==[3724,3725,3726]
    assert book['GBR0030']['site']=='BGP-837' and rows['BGP-5940'][2]=='Rogerley Quarry'
    doc=json.loads((OUT/'Vugg-Pennine-study.json').read_bytes())
    src=(OUT/'index.html').read_bytes().split(b'const pennineStudy=',1)[1].split(b';\n',1)[0]
    assert json.loads(src)==doc
    for k in ['samples','growth','ratios']:
        name='fluids' if k=='samples' else k
        assert [{a:str(b) for a,b in r.items()} for r in doc[k]]==table('Vugg-Pennine-'+name+'.csv')
    assert len(doc['growth'])==14 and len(doc['samples'])==29 and len(doc['ratios'])==47
    print('All 143,944 UK points and 449 yearbook decisions agree with public exports.')
def sources(table):
    files={r['file']:r for r in table('Vugg-regional-sources.csv') if r['file'].startswith('pits28/')}
    assert len(files)==146
    for f,r in files.items():
        assert hashlib.sha256(Path(f).read_bytes()).hexdigest()==r['sha256']
    raw={}
    for n in range(1,134):
        doc=json.loads((ARCH/f'uk{n:03}.json').read_bytes())
        for f in doc['features']:
            a=f['attributes']
            i=a['OBJECTID']
            assert i not in raw
            raw[i]=(a['BGS_REFERENCE'],a['PIT_NAME'],a['PIT_STATUS'],a['EASTING'],a['NORTHING'],f['geometry']['x'],f['geometry']['y'])
    assert len(raw)==264550 and set(raw)==set(json.loads((ARCH/'bid.json').read_bytes())['objectIds'])
    for ref in (2,3684):
        more=E.parse(ARCH/f'bgs{ref}.xml').getroot()
        assert len(more)==(3 if ref==3684 else 1)
        for x in more:
            assert tuple(map(str,raw[int(x.get('OBJECTID'))][:5]))==tuple(x.get(k) for k in ('BGS_REFERENCE','PIT_NAME','PIT_STATUS','EASTING','NORTHING'))
    from pyproj import Transformer
    import numpy as np
    coords=defaultdict(list)
    placed={}
    for t in audit():
        for i in t['object_ids'].split('|'):
            r=raw.pop(int(i))
            assert list(map(lambda v:str(v) if v is not None else '',r[:5]))==[t[k]for k in ('bgs_reference','name','status','easting','northing')]
            assert [round(v,6) for v in r[5:]]==[float(t['longitude']),float(t['latitude'])]
        if t['site']:
            coords[int(t['test_epsg'])].append((r[3],r[4],r[5],r[6]))
            if t['yearbook']:placed[t['yearbook']]=t
    assert not raw
    for crs,pairs in coords.items():
        e,n,lon,lat=np.asarray(pairs).T
        x,y=Transformer.from_crs(4326,crs,always_xy=True).transform(lon,lat)
        assert np.max(np.hypot(e-x,n-y))<15
    check_directory(placed,table)
    check_paper(table)
    print('Reversed the UK grid comparison, replayed BGS service IDs and checked 29 inclusion rows.')

def check_directory(placed,table):
    # Opposite direction from the importer. Encode a reported point as a printed grid cell.
    import unicodedata
    def compact(s):
        return re.sub('[^a-z0-9]','',unicodedata.normalize('NFKD',s).lower().replace('&','and'))
    words=defaultdict(list)
    xml=subprocess.check_output(['pdftotext','-bbox','-f','33','-l','157','literature/islands/dmq20.pdf','-'])
    for n,page in enumerate(E.fromstring(xml).findall('.//{*}page'),33):
        for w in page.findall('.//{*}word'):
            x,y=float(w.attrib['xMin']),float(w.attrib['yMin'])
            col=1 if x<220 else 2 if x<400 else 3
            words[n,col].append((round(y),x,w.text))
    year={r['facility']:r for r in table('Vugg-Yearbook.csv') if r['code']=='GB'}
    assert len(placed)==245
    for link in table('Vugg-British-yearbook.csv'):
        if not link['site']:continue
        key=link['facility']
        t=placed[key]
        x,y=int(t['easting']),int(t['northing'])
        if t['test_epsg']=='27700':
            alphabet='ABCDEFGHJKLMNOPQRSTUVWXYZ'
            a,b=x//100000,y//100000
            grid=alphabet[(19-b)//5*5+(a+10)//5]+alphabet[(19-b)%5*5+a%5]+f'{x%100000//100:03}{y%100000//100:03}'
        else:
            assert t['test_epsg']=='29903'
            grid=str(x)+str(y)
        listing=words[int(link['pdf_page']),int(link['column'])]
        text=compact(' '.join(w for _,_,w in sorted(listing)))
        pick=year[key]
        assert compact(t['name'])==compact(pick['name']) and grid.lower() in text,(key,grid)
        loc=compact(pick['place'].split(',')[0])
        stem=re.sub('(ltd|limited)$','',compact(pick['operator']))
        if stem=='fluorsidbritishfluorspar':stem='britishfluorspar'
        stem={'Hanson brand':'hanson','Holcim brand':'aggregateindustriesuk','Cemex group':'cemexukmaterials',
              'Breedon group':'breedon','Article The':'churchfieldstonecompany'}.get(link['operator_check'],stem)
        assert compact(t['name']) in text and grid.lower()+loc+stem in text,(key,grid,loc,stem)
def check_paper(table):
    t=table('Vugg-Pennine-fluids.csv')
    figures=table('Vugg-Pennine-growth.csv')
    values=table('Vugg-Pennine-ratios.csv')
    pdf=ARCH/'bouch.pdf'
    words=subprocess.check_output(['pdftotext','-layout',str(pdf),'-']).decode().split('\f')
    for g in figures:
        content=' '.join(words[int(g['caption'])-1].split())
        assert g['anchor'] in content and hashlib.sha256(content.encode()).hexdigest()==g['page_text_sha256']
    assert len(figures)==14 and len(t)==29
    # An independent reading of the plate, including merged fields, grouped by sample and host.
    groups=Counter((r['sample'],r['host'],r['Na_wt_pct'],r['Na_ppm'])for r in t)
    assert groups=={('NQ1040','Barite','5.0','50000'):11,('NQ1040','Fluorite','6.5','65000'):5,
                    ('NQ1011','Fluorite','6.0','60000'):3,('NQ1011','Quartz','6.0','60000'):2,('NQ1021','Quartz','7.75','75000'):8}
    assert t[18]['Fe']=='m.i' and t[18]['Zn']=='1130'
    assert [r['K'] for r in t[16:21]]==['7000','5700','7200','3500','3000']
    # PDFium returns the full row in reading order. Compare every printed token, without the Poppler positions.
    import pypdfium2 as pdfium
    with pdfium.PdfDocument(str(pdf)) as d:
        raw=d[21].get_textpage().get_text_bounded().splitlines()
    readings=[line.split() for line in raw if ' 000 ' in line]
    assert len(readings)==len(t)
    counts=Counter()
    for i,r in enumerate(t,1):
        line=readings[i-1]
        expected=[str(int(r['Na_ppm'])//1000),'000']+(['*'] if r['reaction_cell']=='True' else [])
        expected+=[r[k]for k in 'Li K Mg Mn Fe Cu Zn Sr Ba Pb Na_K'.split()]
        assert line[-len(expected):]==expected,i
        for k in 'Li K Mg Mn Fe Cu Zn Sr Ba Pb'.split():
            counts['measured' if r[k].isdigit() else r[k].rstrip('.')]+=1
        na=Decimal(r['Na_wt_pct'])*10000
        k=Decimal(r['K']);ratio=Decimal(r['Na_K'])
        assert abs(na-ratio*k)<=k*Decimal('.005')
        assert (abs(int(r['Na_ppm'])-ratio*k)>k*Decimal('.005'))==(i>=22)
    assert counts=={'measured':150,'m.i':82,'n.d':39,'n.a':19}
    audit={r['initial_field']:r['model_value']for r in table('Vugg-broth-audit.csv')if r['scenario']=='reactivated_fluorite_vein'}
    assert len(values)==47
    for v in values:
        source=t[int(v['row'])-1];key=v['element']
        assert source['host']=='Fluorite' and source[key]==v['reported'] and audit[key]==v['model']
        assert abs(float(v['observed_ratio'])*int(source['K'])-int(source[key]))<0.0005
        assert abs(float(v['model_ratio'])*int(audit['K'])-int(audit[key]))<0.00001
if __name__=='__main__':
    from check_workings import table
    sources(table)
