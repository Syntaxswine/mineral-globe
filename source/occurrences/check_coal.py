"""Reconcile the globe, coal sample fields, archived point geometry and Ukrainian tables."""
from collections import Counter,defaultdict
from pathlib import Path
import hashlib,json,struct,subprocess
from xml.etree import ElementTree as ET

ROOT=Path(__file__).resolve().parents[2]
def sha(b):
    return hashlib.sha256(b).hexdigest()

def verify(data,rows,table,manifest):
    d=data['coal']
    for k in ['Coal-samples','Coal-Svalbard','Coal-archive','Donbas-cells','Donbas-growth']:
        f='Vugg-'+k+'.csv'
        assert sha((ROOT/f).read_bytes())==manifest['audits'][f]
    s=table('Vugg-Coal-samples.csv')
    assert len(s)==len(d['values'])==2017
    assert all([r[k] for k in d['keys']]==[str(x) for x in vals] for r,vals in zip(s,d['values']))
    index={a['key']:a for a in s}
    grouped=defaultdict(list)
    assert len(index)==2017 and sum(a['mine']!='n.d.' for a in s)==1150
    assert sum(bool(a['paired']) for a in s)==310
    assert sum(bool(a['site'])for a in s)==1017
    for a in s:
        if a['site']:grouped[a['site']].append(a)
        if a['paired']:
            b=index[a['paired']]
            assert b['paired']==a['key'] and b['file']!=a['file']
            for k in ('job','lab_id','field','country'):assert a[k]==b[k]!='n.d.'
        if a['country'] in ('Norway','Antarctica') or a['mine']=='Nikitovka':assert not a['site']
    assert len(grouped)==539 and set(grouped)=={k for k in rows if k.startswith('WQC-')}
    assert len({rows[k][3] for k in grouped})==39
    shared=Counter(tuple(rows[k][:2]) for k in grouped)
    assert len(shared)==513
    for site,group in grouped.items():
        p=rows[site]
        v=data['regional'][site]['wqc']
        assert v['keys']==[a['key'] for a in group] and v['shared']==shared[tuple(p[:2])]
        assert p[:3]==[float(group[0]['lon']),float(group[0]['lat']),group[0]['mine']]
        assert p[4]=='Coal' and p[6]=='Historical sample group'
        assert all(a['mine']==p[2] and a['decision']=='Display sample group' for a in group)
    for key,f in [('svalbard','Coal-Svalbard'),('fluids','Donbas-cells'),('growth','Donbas-growth')]:
        assert [{k:str(v) for k,v in x.items()} for x in d[key]]==table('Vugg-'+f+'.csv')
    assert [index['M'+str(i)]['hg_ppm'] for i in range(1446,1450)]==['26','23','16','13']
    assert len(d['svalbard'])==28 and len(d['growth'])==5
    assert {r['offset_km']for r in d['svalbard']}=={37.403,9.085}
    for r in d['svalbard']:
        assert rows[r['reference']][:2]==[round(float(r[k]),6) for k in ('npi_lon','npi_lat')]
    assert len(d['fluids'])==58 and sum(bool(a['printed']) for a in d['fluids'])==41
    assert len(table('Vugg-Coal-archive.csv'))==180
    print('WoCQI · 539 sample groups, 155 linked pairs, 1,000 withheld rows. Donbas · 58 cells.')

def sources(table):
    import xlrd,phosphate
    base=Path('literature/coal')
    for a in table('Vugg-regional-sources.csv'):
        if a['file'].startswith('literature/coal/'):
            assert sha(Path(a['file']).read_bytes())==a['sha256']
    books={}
    numeric={'ash':36,'sulfur':42,'sulfate_s':46,'pyritic_s':47,'organic_s':48,'fe_pct':77,
             'as_ppm':82,'cu_ppm':92,'hg_ppm':95,'pb_ppm':101,'sb_ppm':103,'zn_ppm':114}
    expected=set()
    for a in table('Vugg-Coal-samples.csv'):
        f=a['file']
        if f not in books:books[f]=xlrd.open_workbook(f)
        book=books[f]
        s=book.sheet_by_name(a['sheet'])
        n=int(a['row'])-1
        expected.add((s.name,n))
        cells=s.row_values(n)
        assert sha(json.dumps(cells,ensure_ascii=False,separators=(',',':')).encode())==a['row_sha256']
        for key,j in dict(zip(list(a)[:25],range(25)),job=27,lab_id=28,lab_date=29,**numeric).items():
            v=s.cell_value(n,j)
            if j==29 and s.cell_type(n,j)==3:v=xlrd.xldate_as_datetime(v,book.datemode).date().isoformat()
            assert str(v).strip().removesuffix('.0')==a[key].removesuffix('.0') if isinstance(v,float) else str(v).strip()==a[key]
        if a['comment']:assert a['comment']==cells[25].strip()
        if a['site']:
            label={'DPR Korea':'Korea, North','Republic of Korea':'Korea, South','Slovak Republic':'Slovakia'}.get(a['country'],a['country'])
            assert phosphate.inside(label,*cells[8:10])
            assert cells[16].strip()!='n.d.' and not cells[10].startswith('>')
    assert expected=={(s.name,n) for b in books.values() for s in b.sheets() if s.ncols==116 for n in range(2,s.nrows)}
    shp=(base/'coal_pt.shp').read_bytes()
    assert len(shp)==100+180*28
    for i,r in enumerate(table('Vugg-Coal-archive.csv')):
        x,y=struct.unpack_from('<dd',shp,112+28*i)
        assert int(r['coalkey'])==i+1 and max(abs(x-float(r['longitude'])),abs(y-float(r['latitude'])))<5.1e-7
    for page,ys,xs in [(72,[267,309,330,372,394,415],[262,307,348,393,428,468,506]),(73,[123,144,165,186],[321,379,431,489])]:
        raw=subprocess.check_output(['pdftotext','-f',str(page),'-l',str(page),'-bbox',str(base/'kharkiv.pdf'),'-'])
        words=[(float(w.get('xMin')),float(w.get('yMin')),w.text) for w in ET.fromstring(raw).iter() if w.tag.endswith('word')]
        for r in table('Vugg-Donbas-cells.csv'):
            if int(r['pdf_page'])!=page:continue
            x,y=xs[int(r['column'])-3],ys[int(r['row'])-1]
            found=[s for u,v,s in words if abs(v-y)<4 and abs(u-x)<10]
            assert found==([r['printed']] if r['printed'] else []),(r,found)
            host={'Quartz':'кварц','Fluorite':'флюорит','Calcite':'кальцит'}[r['host']]
            assert any(s.lower()==host and abs(y-v)<5 for u,v,s in words)
    print('Checked all 2,017 workbook rows, 180 independent SHP records and 58 Ukrainian table positions.')
