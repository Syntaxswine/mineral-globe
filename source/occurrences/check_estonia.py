"""Cross-check Estonian printed extraction and present-day area records."""
import csv,json,hashlib,subprocess,re
from collections import Counter,defaultdict
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT=Path(__file__).resolve().parents[2]
P=Path('literature/eesti')
def filename(k):
    return 'Vugg-Estonia-'+k+'.csv'
def table(name):
    with (ROOT/name).open(encoding='utf-8-sig',newline='')as f:return list(csv.DictReader(f))

def verify(data,rows,read,manifest):
    globe=(ROOT/'index.html').read_bytes()
    geometry=Path(__file__).with_name('estonia-areas.json').read_bytes().strip()
    assert b'const outlines=/*EGT_RINGS*/'+geometry in globe
    d=data['estonia']
    assert set(json.loads(geometry))=={a['id'] for a in d['permits']}
    def get(k):
        n=filename(k)
        assert hashlib.sha256((ROOT/n).read_bytes()).hexdigest()==manifest['audits'][n]
        return read(n)
    for k in ('permits','balances','plans','fluids','growth'):
        for x,y in zip(get(k),d[k],strict=True):
            assert x=={u:str(v)for u,v in y.items()},(k,x)
    assert len(d['permits'])==915 and len(d['balances'])==19
    assert len(d['plans'])==13 and len(d['fluids'])==11 and len(d['growth'])==9
    assert d['fluids'][-2]['unit']=='wt% CaCl₂ eq' and d['fluids'][-1]['unit']=='wt% NaCl eq'
    assert len(d['overlap'])==512
    for row,raw in zip(get('overlap'),d['overlap'],strict=True):assert list(row.values())==[*map(str,raw),d['plans'][0]['archive']]
    tt=get('totals')
    assert len(tt)==996 and sum(float(r['difference'])!=0 for r in tt)==129
    entries=get('extraction')
    assert len(entries)==len(d['ledger'])==19716
    visible=defaultdict(set)
    yrs=defaultdict(set)
    allclaims=Counter()
    billed=Counter()
    byid={r['id']:r for r in d['permits']}
    assert len(byid)==915 and sum(r['land']=='outside'for r in byid.values())==8
    for j,(line,v) in enumerate(zip(entries,d['ledger'],strict=True),1):
        assert j==int(line['row'])
        assert [line[k]for k in 'year name printed_permit register_id decision product use_code unit T R card area_ha page top_pt Rtop_pt'.split()]==list(map(str,v))
        assert d['codes'][v[6]]==line['category']
        assert d['balances'][v[0]-2006]['source']+'#page='+str(v[12])==line['source'] and line['page']==line['Rpage']
        for t in 'TR':
            z=line[t]
            if z=='0,0':assert d['balances'][v[0]-2006]['basis']
            allclaims[line['year'],line['category'],t]+=int((z or '0').replace(',',''))
        if v[4]!='Linked':continue
        a=byid[v[3]]
        assert int(a['loa_algus'][:4])<=v[0]<=int(a['end'][:4])
        assert v[1].lower().split()==a['maeeraldise_nimetus'].lower().split()
        assert a['permit'].lower().replace(' ','') in [x.lower().replace(' ','') for x in re.split('[()]',v[2])]
        if v[8] or v[9]:
            visible[v[3]].add(v[5])
            yrs[v[3]].add(v[0])
            billed[v[3]]+=1
    for r in tt:
        assert round(float(r['sum_of_entries'])*10)==allclaims[r['year'],r['category'],r['series']]
    assert sum(billed.values())==6523 and sum(map(len,yrs.values()))==4750
    assert len(visible)==610 and set(visible)=={k for k in rows if k.startswith('EGT-')}
    assert set(visible)=={k for k,a in byid.items() if a['mapped']=='yes'}
    for k,goods in visible.items():
        a=byid[k]
        assert rows[k][:5]==[a['lon'],a['lat'],a['maeeraldise_nimetus'],'Estonia',', '.join(sorted(goods))]
        assert a['entries']==billed[k] and a['years']==len(yrs[k])
    assert sum(not byid[k]['nonzero']for k in visible)==6
    assert {k for k in visible if data['pointChanges'].get(k)=='RU'}=={'EGT-15770','EGT-16308'}
    assert sum(data['pointChanges'].get(k)=='' for k in visible)==6
    print('Estonia · 610 mapped areas, 305 held, 19,716 report rows and 13 mine-plan inventories checked.')

def recheck(path,lines):
    # Independent of the TSV parser. Find every indented mining-area T row by
    # PDF text boxes, then read the debit against each exported T and R height.
    root=ET.fromstring(subprocess.check_output(['pdftotext','-bbox',str(path),'-']))
    bypage=defaultdict(list)
    for line in lines:bypage[int(line['page'])].append(line)
    for page,node in enumerate(root.findall('.//{*}page'),1):
        words=[(float(t.get('xMin')),float(t.get('yMin')),t.text or '') for t in node.findall('{*}word')]
        assert sum(s=='kaevan-' and 346<x<358 for x,y,s in words)==1
        ts=[y for x,y,s in words if s=='T' and 210<x<217]
        starts=[y for x,y,s in words if 35<x<36 and any(abs(y-q)<1 for q in ts)]
        assert len(starts)==len(bypage[page]),(path,page,starts)
        for r in bypage[page]:
            y=float(r['top_pt'])
            assert any(abs(t-y)<1 for t in starts)
            assert any(s==r['use_code'] and 170<x<182 and abs(v-y)<3 for x,v,s in words)
            for t in 'TR':
                q=float(r['top_pt' if t=='T'else 'Rtop_pt'])
                assert any(s==t and 210<x<217 and abs(v-q)<.25 for x,v,s in words)
                debit=''.join(s for x,v,s in sorted(words) if 342<x<398 and abs(v-q)<2)
                assert debit==r[t],(r,debit)

def sources(read):
    import estonia,estonia_shapes
    assert estonia_shapes.compact()==Path('estonia-areas.json').read_text(encoding='ascii')
    saved=[r for r in read('Vugg-regional-sources.csv') if r['file'].startswith('literature/eesti/')]
    assert len(saved)==46
    for r in saved:
        assert hashlib.sha256(Path(r['file']).read_bytes()).hexdigest()==r['sha256']
        assert estonia.INPUTS[r['file']]==r['input_or_query']
    ix,polys,grid=estonia.inventory()
    estonia.municipalities(ix,grid)
    for row in read(filename('permits')):
        a=ix[estonia.key(row['permit'])]
        assert all(row[k]==str(v)for k,v in a.items())
    for k,seq in zip(('plans','overlap','fluids','growth'),(*estonia.historical(ix,polys),*estonia.kalana(polys,grid))):
        assert read(filename(k))==[{u:str(v)for u,v in row.items()}for row in seq]
    entries=read(filename('extraction'))
    for year in range(2006,2025):
        recheck(P/estonia.book(year),[v for v in entries if int(v['year'])==year])
    print('Estonia · original EGT geometries and T/R debit cells checked against 19 PDFs.')

if __name__=='__main__':sources(table)
