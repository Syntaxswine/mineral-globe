"""Check all decisions and both MinEx indices. Audit the local South African field evidence.
Run with --write to refresh the rock and source tables. With --sources re-read the frozen PDFs.
"""
from collections import Counter,defaultdict
import csv,hashlib,io,re,subprocess,sys
from decimal import Decimal
from pathlib import Path
D=Path('portal78')
root=Path('../..')

def digest(data):
    return hashlib.sha256(data).hexdigest()

def pdf(f):
    return subprocess.check_output(['pdftotext','-q','-layout',str(D/f),'-']).decode().split('\f')

def table(file,rows=None):
    p=root/('Vugg-'+file+'.csv')
    if rows is not None:
        f=io.StringIO(newline='')
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
        if '--write' in sys.argv:p.write_bytes(f.getvalue().encode('utf-8-sig'))
        else:assert p.read_text(encoding='utf-8-sig')==f.getvalue(),file
    with p.open(encoding='utf-8-sig',newline='') as fp:return list(csv.DictReader(fp))

def url(f):
    return (D/(f+'.url')).read_text(encoding='utf8').strip()

# Ollila 1986. Table 1. Compare composition within each pair, without inferring a time direction.
oxides='Ta2O5 WO3 Nb2O5 SnO2 FeO Sb2O3 CuO SiO2 TiO2'.split()
def rock():
    pages=pdf('tin.pdf')
    evidence=[]
    for page,start,group in [(5,8,'Rooiberg'),(5,31,'Union'),(5,53,'Zaaiplaats · Bobbejaankop'),
                             (6,6,'Zaaiplaats · Lease'),(6,27,'Leeuwpoort'),(6,47,'Leeuwpoort')]:
        lines=pages[page-1].splitlines()
        samples=re.findall(r'(06377-\d+|16802)\s+Dark',lines[start-1])
        assert len(samples)==(3 if start==6 else 4)
        columns=[]
        for line in lines[start+2:start+12]:
            data=re.findall(r'\d+[.,]\d{2}',line)
            assert len(data)==2*(len(samples)+(start!=27)),(group,line)
            columns.append(data)
        for j,row in enumerate(zip(*columns,strict=True)):
            if j>=len(samples)*2:continue  # group averages are not separate observations
            subtotal=sum(Decimal(v) for v in row[:-1])
            reported=Decimal(row[-1].replace(',','.'))
            evidence.append(dict(group=group,sample=samples[j//2],zone=['dark','light'][j%2],
                **dict(zip(oxides,row[:-1],strict=True)),printed_total=row[-1],sum_oxides=str(subtotal),
                sum_minus_printed=str(subtotal-reported),page=page,pair_on_line=1+j//2,
                method='Microprobe · percent · two spots averaged',url=url('tin.pdf')+'#page='+str(page)))
    return evidence

def sources():
    checks=[
        ('tin.pdf',[4,5,6],'Ollila 1986 · measurement method and Table 1'),
        ('togo.pdf',[3],'USGS · Togo · Table 2 · extraction and plant'),
        ('field.pdf',[1],'Hahotoé mining versus Kpémé processing'),
        ('glen.pdf',[8,20,51],'Glenover pit, survey axes and block model Table 10'),
        ('kap.pdf',[1],'Kapoeta · regional setting only')]
    for f,ns,description in checks:
        p=pdf(f)
        for n in ns:
            yield dict(file=f,page=n,cue=description,source=url(f)+'#page='+str(n),
                 sha256=digest((D/f).read_bytes()),page_sha256=digest(' '.join(p[n-1].split()).encode()))

def geology(raw):
    refs=table('MinEx-checks',list(sources()) if raw else None)
    assert len(refs)==9
    data=table('MinEx-cassiterite',rock() if raw else None)
    assert len(data)==46 and len({t['sample']for t in data})==23
    for i in range(0,len(data),2):
        dark,light=data[i:i+2]
        assert dark['sample']==light['sample'] and (dark['zone'],light['zone'])==('dark','light')
    for t in data:
        assert sum(Decimal(t[k])for k in oxides)==Decimal(t['printed_total'].replace(',','.'))+Decimal(t['sum_minus_printed'])
    assert [(t['sample'],t['zone'],t['sum_minus_printed'])for t in data if abs(Decimal(t['sum_minus_printed']))>Decimal('.05')]==[
        ('06377-7','light','1.00'),('06377-158','dark','0.14'),('06377-158','light','0.09'),('06377-45','light','0.08')]
    series=defaultdict(list)
    for a,b in zip(data[::2],data[1::2]):
        series[a['group'].split(' ')[0]].append(Decimal(a['WO3'])-Decimal(b['WO3']))
    assert {k:sum(x>0 for x in v)for k,v in series.items()}=={'Rooiberg':2,'Union':0,'Zaaiplaats':7,'Leeuwpoort':6}
    return data

def independently_read(pdfname,source,decisions,group):
    # Layout text uses whitespace rather than glyph boxes. Four long CAR labels split between two lines.
    wanted={r['id']for r in decisions}
    seen=set()
    for i,page in enumerate(pdf(pdfname),1):
        lines=[' '.join(t.split())for t in page.splitlines() if t.strip()]
        index=0
        for j,line in enumerate(lines):
            key=line.split()[0]
            if key not in wanted:continue
            index+=1
            r=source[key]
            assert key not in seen and (r['page'],r['ordinal'])==(i,index),(key,i,index)
            seen.add(key)
            if group=='product' and r['country']=='Central African Republic':
                assert lines[j+1].startswith(r['country'])
                line+=' '+lines[j+1].removeprefix(r['country']).strip()
            assert line.startswith(key+' '+r['name'].split()[0]) and r['coords'] in line and r['primary'] in line
            assert r['status'].split()[0] in line
    assert seen==wanted

def verify(data,rows,manifest,raw):
    for k in ['minex','butte']:
        for file,h in manifest[k+'_audits'].items():
            assert digest((root/file).read_bytes())==h
    geology(raw)
    audit=table('MinEx-review')
    mapped={r['site']for r in audit if r['site']}
    assert len(audit)==len({r['id'] for r in audit})==1888
    assert {k for k in rows if k.startswith('MXA-')}==mapped and len(mapped)==922
    counts=Counter((t['code'],t['decision'])for t in audit)
    totals=table('MinEx-countries')
    assert len(totals)==46 and sum(int(t['mapped'])>0 for t in totals)==43
    for t in totals:
        assert [int(t[k]) for k in ('mapped','country_check','shared','no_mine_status')]==[
            counts[t['code'],k] for k in ['Map','Country check','Shared coordinate','No mine status']]
    assert len({tuple(rows[k][:2])for k in mapped})==922
    assert rows['MXA-38319'][2]=='SÉGALA'
    assert rows['MXA-61446'][3:5]==['South Sudan','Gold']
    assert 'MXA-104235' not in rows and 'MXA-1734' not in rows
    from pyproj import Geod,Proj
    grid=Proj(proj='tmerc',lon_0=27,ellps='WGS84')
    # East/north, origin at SW corner, unrotated. The report only explicitly assigns Lo27 to collars.
    centre=grid(16395+30*12/2,-2640930+30*13/2,inverse=True)
    for k,expected in [('MXA-101641',323),('PH-1144',91871)]:
        assert round(Geod(ellps='WGS84').inv(*centre,*rows[k][:2])[2])==expected
    if raw:
        import minex
        for n in table('regional-sources'):
            if n['file'].startswith('portal78/'):
                assert digest(Path(n['file']).read_bytes())==n['sha256']
        a,b=minex.process()
        primary={t['id']:t for t in a}
        independently_read('wb.pdf',primary,audit,'country')
        independently_read('product.pdf',b,audit,'product')
        for t in audit:
            k=t['id']
            u,v=primary[k],b[k]
            assert (u['decision'],u['iso'])==(t['decision'],t['code'])
            assert [int(t[x]) for x in ('country_pdf','country_row','product_pdf','product_row')]==[
                u['page'],u['ordinal'],v['page'],v['ordinal']]
            if not t['site']:continue
            rec=rows[t['site']]
            f=data['regional'][t['site']]
            assert rec[:4]==[float(u['lon']),float(u['lat']),u['name'],u['label']]
            assert rec[6]==u['status'] and f['raw']==u['primary']
            assert f['url']==url('wb.pdf')+'#page='+t['country_pdf']
            assert f['mx']==dict(start=u['startup'],stop=u['closure'],commodity=v['page'],row=v['ordinal'])
    print('Africa · checked 1,888 decisions, 922 mine references, 23 cassiterite pairs and the two Glenover distances.')

if __name__=='__main__':
    if '--write' in sys.argv:geology(True)
    else:
        from check_workings import verify_public
        verify_public('--sources' in sys.argv)
