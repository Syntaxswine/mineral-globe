"""Check the browser edition, Arctic CSVs and optionally every indexed source.
Run python check_arctic.py --sources in source/occurrences.
"""
from pathlib import Path
import json,hashlib,csv,sys,math,re
from collections import Counter
from xml.etree import ElementTree as ET
from zipfile import ZipFile
root=Path('../..')
directory=Path('portal72')
def digest(f):return hashlib.sha256(f.read_bytes()).hexdigest()

def cells(book):
    # A second reading of the raw sheet, bypassing openpyxl.
    with ZipFile(book)as z:
        shared=[''.join(n.itertext())for n in ET.fromstring(z.read('xl/sharedStrings.xml'))]
        values={}
        for cell in ET.fromstring(z.read('xl/worksheets/sheet1.xml')).iterfind('.//{*}c'):
            v=cell.findtext('{*}v')
            if v is None:continue
            values[cell.attrib['r']]=shared[int(v)]if cell.get('t')=='s' else float(v)
        return values

def audit(t):
    import arctic
    for row in t['sources']:
        f=directory/row['file']
        assert digest(f)==row['sha256'] and f.stat().st_size==row['bytes']
        assert arctic.url(row['file'])==row['source']
    assert arctic.serialized(arctic.build()).encode()==(root/'Vugg-Arctic.json').read_bytes()
    a,b,c=[cells(directory/f's{i}.xlsx')for i in (1,2,3)]
    # Cover each thermal numeric cell once, plus the separate summaries.
    def number(col):
        k=0
        for x in col:k=k*26+ord(x)-64
        return k
    measures={name.split(' ')[0] if not name.startswith('Tsol')else 'Tsol_Halite':key
              for name,key in [('Th','Th'),('Tsol Halite','Tsol_Halite'),('Tmice','Tmice'),('Tfm','Tfm'),('Tmhh','Tmhh'),('Salinity','wt_pct')]}
    seen=set()
    for item in t['thermal']:
        start,n,last,end=re.fullmatch(r'([A-Z]+)(\d+):([A-Z]+)(\d+)',item['cells']).groups()
        assert n==end
        for addr,val in a.items():
            col,num=re.fullmatch(r'([A-Z]+)(\d+)',addr).groups()
            if n!=num or not number(start)<=number(col)<=number(last):continue
            field=a.get(col+'3','').split(' ')[0]
            key=measures.get('Tsol_Halite' if field=='Tsol'else field,'decrep')
            assert item[key]==val and addr not in seen,addr
            seen.add(addr)
    for d in t['excluded']:
        assert a[d['cell']]==d['value'] and d['cell']not in seen
        seen.add(d['cell'])
    assert set(k for k,v in a.items()if isinstance(v,float))=={k for k in seen if isinstance(a[k],float)}
    assert len(seen)==948
    chem={'S2':b,'S3':c}
    covered=set()
    for d in t['analyses']:
        sheet,col=d['table'],d['column']
        for j,field in enumerate(['file','wt_pct','Cl_label'],1):
            assert chem[sheet][col+str(j)]==d[field]
            covered.add((sheet,col+str(j)))
    for d in t['pairs']:
        sheet=d['source']
        for field,ref in [('relative_to_Na_1','normal_cell'),('reconstructed_mg_kg','result_cell')]:
            addr=d[ref]
            assert chem[sheet][addr]==d[field] and (sheet,addr)not in covered
            assert chem[sheet]['A'+re.search(r'\d+',addr)[0]]==d['isotope']
            covered.add((sheet,addr))
    assert len(covered)==2353
    assert all((s,k)in covered for s,grid in chem.items() for k,v in grid.items()if isinstance(v,float))
    print('Source check passed. All 948 thermal or excluded cells and 2,353 chemistry and file cells match sheet XML.')

def verify(original=False):
    raw=(root/'Vugg-Arctic.json').read_bytes().strip()
    t={}
    manifest=json.loads((root/'provenance.json').read_bytes())
    audits=manifest['arctic_audits']
    assert len(audits)==16
    assert all(digest(root/f)==h for f,h in audits.items())
    for tag,rows in json.loads(raw).items():
        t[tag]=[dict(zip(rows[0],v,strict=True))for v in rows[1:]]
        key='operations' if tag=='history' else tag
        with (root/f'Vugg-Arctic-{key}.csv').open(encoding='utf-8-sig',newline='')as f:
            assert list(csv.DictReader(f))==[{k:'' if v is None else str(v)for k,v in d.items()} for d in t[tag]],tag
    assert b'const arcticData='+raw+b';' in (root/'index.html').read_bytes()
    assert len(t['history'])==23 and len(t['sites'])==5 and len(t['controls'])==24
    assert {r['site']for r in t['history']if r['site']}=={'GL-'+str(i)for i in range(1,9)}
    with (root/'Vugg-point-review.csv').open(encoding='utf-8-sig',newline='')as f:
        foreign={r['id']:r for r in csv.DictReader(f)if r['point_code']=='GL'}
    assert set(foreign)=={r['mrds'] for r in t['related']} and len(foreign)==3
    for row in t['related']:
        p=foreign[row['mrds']]
        assert row['label']==p['source_country'] and float(p['longitude'])==row['longitude'] and float(p['latitude'])==row['latitude']
    assert Counter(r['area']for r in t['archive'])=={'Bukuka':10,'Allakh-Yun':3}
    assert max(r['target_shift_m']for r in t['controls'])==5.7
    assert [r['workbook']for r in t['counts']if r['difference']]==['Sample 3']
    assert sum(r['difference']for r in t['counts'])==-2
    assert [r['input_cell']for r in t['thermal']if 'Blank' in r['flag']]==['L7','L8','L9','L10','CB19']
    ice=[r['ice_test_only'] for r in t['thermal'] if r['ice_test_only'] is not None]
    assert len(ice)==4 and [round(x,1)for x in [min(ice),sum(ice)/4,max(ice)]]==[8.0,8.9,9.3]
    assert len(t['thermal'])==267 and len(t['excluded'])==17
    assert [r['candidate']for r in t['paper']if r['differs']]==['S2-L','S3-C','S3-G','S3-K']
    assert Counter(r['table']for r in t['analyses'])=={'S2':79,'S3':20}
    assert Counter(r['file']for r in t['analyses']if not r['run_sha256'])=={'NAL-7B.csv':10}
    assert len(t['runs'])==45 and sum(bool(r['columns'])for r in t['runs'])==33
    assert sum(r['columns']for r in t['runs'])==89
    assert sum(bool(r['flag'])for r in t['analyses'])==9
    for r in t['analyses']:
        assert math.isclose(r['Cl_label']*5.85,r['wt_pct'],abs_tol=1e-10)
    assert len(t['pairs'])==1028 and sum(r['reconstructed_mg_kg']==0 for r in t['pairs'])==214
    assert [r['normal_cell']for r in t['pairs'] if r['flag'].startswith('Numeric')]==['BX11']
    with (root/'Vugg-country-coverage.csv').open(encoding='utf-8-sig')as f:
        gl,=[r for r in csv.DictReader(f)if r['code']=='GL']
        assert gl['public_records']=='8' and gl['point_records']=='11'
    if original:audit(t)
    print('Arctic workbook, archive, five sites, survey controls and page payload verified.')

if __name__=='__main__':verify('--sources'in sys.argv)
