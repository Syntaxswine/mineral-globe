"""Reconcile release rows and independently reconstruct the evidence fields."""
import hashlib
import json
import sys
import zipfile
from collections import Counter
from pathlib import Path

def stringify(row):
    return {k:str(v) for k,v in row.items()}

def verify(data,rows,table):
    sources={r['file']:r for r in table('Vugg-regional-sources.csv')}
    survey=table('Vugg-NE-Asia.csv')
    studies=table('Vugg-NE-Asia-studies.csv')
    gaz=table('Vugg-gazetteer.csv')
    coverage=table('Vugg-gazetteer-coverage.csv')
    fluids=table('Vugg-Wunugetushan.csv')
    assert len(studies)==27 and data['neaStudies']==studies
    assert len(survey)==len({t['entry'] for t in survey})==1765
    assert sum(t['angle_check']=='review' for t in survey)==16
    assert sum(int(t['summary_text_chars'])>int(t['summary_xls_chars']) for t in survey)==1673
    assert {t['entry'] for t in survey if 'unconfirmed' in t['decision']}=={
        'L13','L150','L567','L902','L1521','L1643','L1647'}
    pts={t['site']:t for t in survey+gaz if t['site']}
    assert len(pts)==369 and set(pts)=={k for k in rows if k.startswith(('NEA-','GAZ-'))}
    for k,t in pts.items():
        v=data['regional'][k]
        assert rows[k][2]==t['name']
        assert rows[k][:2]==[round(float(t[q]),6) for q in ('longitude','latitude')]
        assert stringify(v['nea' if k.startswith('NEA-') else 'gaz'])==t
        if k.startswith('NEA-'):assert t['angle_check']=='agree'
    assert Counter(r['code'] for r in survey if r['site'])=={'JP':159,'CN':8,'MN':46,'KR':6,'RU':107}
    assert Counter(r['entry'][0] for r in survey if r['site'])=={'L':281,'P':45}
    assert len(gaz)==57 and len(coverage)==len({t['code'] for t in coverage})==73
    assert sum(int(t['features']) for t in coverage)==151261
    assert {t['id'] for t in gaz if t['site']}=={k[4:] for k in pts if k.startswith('GAZ-')}
    assert len({t['country'] for t in gaz if t['site']})==14
    for q in coverage:
        group=[r for r in gaz if r['country']==q['code']]
        assert int(q['hits'])==len(group)==int(q['plotted'])+int(q['held'])
        assert int(q['plotted'])==sum(bool(t['site']) for t in group)
        assert sources['literature/nea/gn-'+q['code']+'.zip']['sha256']==q['archive_sha256']
    assert [stringify(t) for t in data['wunu']]==fluids
    assert len(fluids)==220 and len({t['sample'] for t in fluids})==43
    assert [t['table_row'] for t in fluids]==list(map(str,range(3,223)))
    assert [(r['table_row'],r['first_identical_row']) for r in fluids if r['first_identical_row']]==[('26','25'),('123','121')]
    assert Counter((t['stage'].split()[0],t['type']) for t in fluids)=={
        ('early','C'):6,('early','L'):21,('late','L'):15,('late','V'):43,('late','S'):50,
        ('Cu','V'):26,('Cu','L'):50,('Cu','S'):9}
    assert all(t['site']=='NEA-979' and t['host']=='Quartz' for t in fluids)
    if '--sources' not in sys.argv:return
    root=Path('literature/nea')
    for f,d in sources.items():
        if f.startswith('literature/nea/'):
            assert hashlib.sha256(Path(f).read_bytes()).hexdigest()==d['sha256']
    # Decode physical cells with a different XML reader. The two-column
    # span moves from melting in the heading to salinity on data rows.
    from lxml import etree
    with zipfile.ZipFile(root/'wu1.docx') as z:
        doc=etree.fromstring(z.read('word/document.xml'))
    ns={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
    tr=doc.xpath('//w:tbl/w:tr',namespaces=ns)
    assert len(tr)==225
    for t in fluids:
        line=tr[int(t['table_row'])-1]
        nodes=line.xpath('./w:tc',namespaces=ns)
        assert len(nodes)==8
        vals=[''.join(c.xpath('.//w:t/text()',namespaces=ns)).strip() for c in nodes]
        assert vals==[t[k] for k in ('sample','stage','type','size_um','Tm_ice_C','Tm_s_or_clathrate_C','wt_pct_NaCl_eq','Th_C')]
        assert hashlib.sha256('\t'.join(vals).encode()).hexdigest()==t['cells_sha256']
    for cc in coverage:
        code=cc['code']
        with zipfile.ZipFile(root/('gn-'+code+'.zip')) as z:
            raw=z.read(code+'.txt').decode().splitlines()
        assert len(raw)==int(cc['features'])
        for t in gaz:
            if t['country']!=code:continue
            s=raw[int(t['line'])-1]
            f=s.split('\t')
            assert [f[0],f[1],f[4],f[5],f[8],f[18]]==[t[k] for k in ('id','name','latitude','longitude','country','modified')]
            assert hashlib.sha256(s.encode()).hexdigest()==t['line_sha256']
    for prefix,stem in [('L','lode_deposits'),('P','placer_districts')]:
        lines=(root/(stem+'.txt')).read_bytes().split(b'\r\r\n')
        for t in survey:
            if not t['entry'].startswith(prefix):continue
            b=lines[int(t['line'])-1]
            assert hashlib.sha256(b).hexdigest()==t['sha256']
            if t['hit_field']:
                col=b.decode('cp1252').split('\t')[int(t['hit_field'])-1]
                assert col[int(t['field_offset']):].startswith(t['hit_term'])
    import nea
    out={}
    nea.register(lambda *a,**kw:None,lambda name,values:out.update({name:[stringify(v) for v in values]}))
    for name,values in out.items():assert table(name)==values,name
    pages=nea.documents('lode_references.pdf')
    assert 'Bukukinsky deposit' in pages[9] and '146-148' in pages[9]
    filing=nea.documents('wucn.pdf')
    assert 'C1000002008093210000700' in filing[157] and '目前矿山露天开采' in filing[236]
    print('Verified 1,765 Northeast Asia decisions, 73 gazetteers and 220 physical inclusion rows.')
