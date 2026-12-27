"""Check public tables and embedded geometry. --sources also checks the 17 archived inputs."""
from pathlib import Path
import sys,json,csv,hashlib,zipfile,math,re
from collections import Counter
from decimal import Decimal

root=Path('../..')
manifest=json.loads((root/'provenance.json').read_bytes())
encoded=(root/'Vugg-Cabinet.json').read_bytes()
assert b'const cabinetData='+encoded.strip()+b';' in (root/'index.html').read_bytes()
assert set(manifest['cabinet_audits'])=={f.name for f in root.glob('Vugg-Cabinet*') if f.suffix in ('.json','.csv')}
for name,h in manifest['cabinet_audits'].items():
    assert hashlib.sha256((root/name).read_bytes()).hexdigest()==h,name
tables={}
for name,(cols,*data) in json.loads(encoded).items():
    with (root/f'Vugg-Cabinet-{name}.csv').open(encoding='utf-8-sig',newline='')as fp:
        it=csv.reader(fp)
        assert next(it)==cols
        for actual,row in zip(it,data,strict=True):
            for field,v in zip(actual,row,strict=True):
                if isinstance(v,str) and v.lstrip().startswith(('=','+','-','@')) and not re.fullmatch(r'[+-]\d+(?:\.\d+)?',v):
                    assert field.startswith("'")
                    field=field[1:]
                assert field==('' if v is None else str(v)),(name,field,v)
    tables[name]=[dict(zip(cols,r,strict=True))for r in data]
assert {k:len(v)for k,v in tables.items()}==dict(sources=17,sites=20,outlines=12,boundary=28,
    growth=7,newsletter=13,stations=29,raman=64,mixed=51,nitrogen=6,stolz=18,
    specimens=9462,places=5479,countries=251,excluded=3)
assert len(manifest['cabinet_audits'])==len(tables)+1
sites={s['site']:s for s in tables['sites']}
assert len(sites)==20 and Counter(r['file']for r in sites.values())=={'p.gml':11,'m.gml':6,'n49.pdf':3}
areas=Counter()
for t in tables['outlines']:
    ring=json.loads(t['east_north_m'])
    assert ring[0]==ring[-1] and len(ring)==t['vertices']
    x,y=ring[0]
    a=abs(sum((u-x)*(b-y)-(v-y)*(a-x) for (u,v),(a,b) in zip(ring,ring[1:])))/2
    assert math.isclose(a,t['area_m2'],abs_tol=.000006)
    areas[t['site']]+=a
assert len(areas)==11 and round(sum(areas.values()),5)==1953730.94427
assert round(sum(t['area_m2']for t in tables['outlines']),5)==1953730.94428
for site,a in areas.items():assert round(a/10000,6)==sites[site]['area_ha']
assert sum(r['contains_point']for r in tables['outlines'])==11
assert sum(r['vertices']for r in tables['outlines'])==298
assert sorted(r['site']for r in tables['outlines']if not r['contains_point'])==['LUX-110']
border=tables['boundary']
assert Counter((r['label'],r['world'],r['national'])for r in border)=={
    ('FR','LU',False):6,('LU','DE',True):6,('LU','LU',True):15,('LU','LU',False):1}
assert [(r['site'],r['border_m'])for r in border if r['label']=='LU'and not r['national']]==[('LUX-616',270.7)]
for r in border:
    assert bool(r['commune'])==r['national']
    if r['site'] in sites:
        assert all(r[k]==sites[r['site']][k]for k in ('latitude','longitude','name'))
places={p['key']:p for p in tables['places']}
rows={r['row']:r for r in tables['specimens']}
assert len(places)==len({p['locality']for p in places.values()})==5479
assert len(rows)==len({r['letter_row']for r in rows.values()})==9462
assert [(r['row'],r['ima'],r['letter_ima'])for r in rows.values() if r['conflict']]==[
    (3036,'2026-019','2026-029'),(7779,'2025-24-F','2025-024-F'),(9157,'2025-083','2025-083a')]
assert [p['key']for p in places.values()if p['review']]==[5048]
assert [rows[i]['accession']for i in (5048,5049)]==['FD040',21302]
assert rows[5048]['place']==rows[5049]['place']==5048 and 'Putscheid' in places[5048]['review']
news=tables['newsletter']
for t in news:
    if t['sheet_row']:
        r=rows[t['sheet_row']]
        assert r['name'].casefold()==t['name'].casefold() and not r['place'] and t['ima']==r['letter_ima']
    else:assert t['name']=='Sainzbarandaite'
assert [p['name']for p in news if p['hold']]==['Aluminomacfallite']
marks=[p for p in [*places.values(),*news] if not p['hold']]
assert len(marks)==1219 and len({(p['longitude'],p['latitude'])for p in marks})==892
for p in marks:
    assert abs(p['longitude'])<=180 and abs(p['latitude'])<=90 and p['code']
    assert p['inside']==p['code']or p.get('review')
with (root/'Vugg-country-coverage.csv').open(encoding='utf-8-sig',newline='')as fp:
    country={r['code']:int(r['public_records'])for r in csv.DictReader(fp)}
cc=tables['countries']
assert {r['code']:r['mine_records'] for r in cc if r['code']}==country
assert [sum(t[k]for t in cc)for k in ('references','descriptions','mapped','working_words','mapped_working')]==[9462,5479,1207,1905,546]
assert sum(bool(r['descriptions']and r['code'])for r in cc)==110
refs=Counter(places[r['place']]['code'] if r['place']else '' for r in rows.values())
for t in cc:
    pp=[p for p in places.values()if p['code']==t['code']]
    assert len(pp)==t['descriptions']==t['mapped']+t['unplaced'] and refs[t['code']]==t['references']
    assert sum(not p['hold']for p in pp)==t['mapped']
    assert sum(bool(p['working'])for p in pp)==t['working_words']
    assert sum(bool(p['working']and not p['hold'])for p in pp)==t['mapped_working']
gas=tables['raman']
assert sum(r['trials']for r in gas)==101
assert sum(r['Z_N2']!='nd'for r in gas)==43
assert [r['row']for r in gas]==list(range(1,33))*2
assert Counter(t['sample'] for t in tables['mixed'])==dict(QS17=6,QS19=5,QS20=2,QS21=11,QS23=3,QS24=20,QS25=3,QR12=1)
for r in tables['mixed']:
    xx=[r[k] for k in ['X_H2O_pct','X_NaCl_pct','X_CO2_pct','X_N2_pct']]
    if all(xx):assert float(sum(map(Decimal,xx))-100)==r['X_sum_minus_100'] and abs(r['X_sum_minus_100'])<=.2
    else:assert r['sample']=='QS21'and r['letter'] in 'jk' and r['X_sum_minus_100'] is None
assert all(sum(Decimal(t[k])for k in ('Z_CO2','Z_N2','Z_CH4'))==1 for t in tables['nitrogen'])
assert [r['row']for r in tables['stolz'] if r['homogenization_C'] is None]==[5,8,14]
assert [r['sample']for r in tables['stations'] if r['trial_lon']is None]==['QR3','QS26']
print('Checked public CSVs, browser data, footprints, border conflicts, catalogue coverage and fluid populations.')

def workbook(file):
    # Independent reading of cell XML, including rich-text strings and empty positions.
    from lxml import etree as et
    with zipfile.ZipFile(file)as z:
        strings=[''.join(t.text or '' for t in x.iter('{*}t')).replace('x005F_','')
                 for x in et.fromstring(z.read('xl/sharedStrings.xml'))]
        def sheet(n):
            xml=et.fromstring(z.read('xl/worksheets/sheet%d.xml'%n))
            assert not list(xml.iter('{*}f'))
            cells={}
            for cell in xml.iter('{*}c'):
                v=cell.findtext('{*}v')
                if v is None:continue
                cells[cell.get('r')]=strings[int(v)] if cell.get('t')=='s' else float(v)
            return cells
        a,b=sheet(1),sheet(2)
    def eq(sheet,address,value):
        assert sheet.get(address)==value,(address,sheet.get(address),value)
    for i,r in rows.items():
        v=list(r.values())[1:14]
        v[6]=places[r['place']]['locality']if r['place']else None
        for k,u in zip('ABCDEFGHIJKLM',v,strict=True):eq(a,k+str(i),u)
        for k,u in zip('ABCEFGHIJ',[v[0],r['letter_ima'],v[2],*v[7:]],strict=True):eq(b,k+str(r['letter_row']),u)

if '--sources'in sys.argv:
    import cabinet
    for src in tables['sources']:
        f=cabinet.D/src['file']
        assert hashlib.sha256(f.read_bytes()).hexdigest()==src['sha256']
    workbook(cabinet.D/'ct.xlsx')
    text=cabinet.pages('n49')[92]
    vals=re.findall(r'(-2[3-8])\s+(1\d\d|-)\s*$',text,re.M)
    assert vals==[(str(r['final_melting_C']),str(r['homogenization_C']or '-'))for r in tables['stolz']],vals
    assert '1881 to 1898' in cabinet.pages('eis')[70]
    assert cabinet.interpret("N5°60', E8°30'")[0]is None
    assert cabinet.interpret('N1° E2° N3° E4°')[0]is None
    assert cabinet.interpret("S29°00'01'', E28°51'43''")[0]==(28.8619444,-29.0002778)
    assert encoded==cabinet.serialized(cabinet.build()).encode()
    print('Rebuilt from 17 inputs. Matched 208,164 cells across two sheets and 18 thermal rows. Scans need visual review.')
