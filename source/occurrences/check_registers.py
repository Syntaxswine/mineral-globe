"""Replay the MSHA decisions, annual lines, ministry editions and article tables."""
import hashlib,csv,gzip,json,zipfile,re
from collections import Counter,defaultdict
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
FILES=['Vugg-MSHA.csv','Vugg-MSHA-longitudes.csv','Vugg-MSHA-years.csv.gz','Vugg-Kyrgyzstan.csv','Vugg-Tien-Shan.json']
def verify(data,rows,table,manifest):
    for name in FILES:
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==manifest['audits'][name]
    ms=data['msha']
    sites=ms['records']
    assert len(sites)==len({r[0] for r in sites})==92173
    assert len(ms['reverse'])==19 and sum(t['inside_county'] and t['inside_land'] for t in ms['reverse'])==14
    assert table(FILES[1])==[{k:str(v) for k,v in a.items()} for a in ms['reverse']]
    assert len({r[0] for r in sites if r[16]})==34016
    assert sum(bool(r[21]) for r in sites)==4379 and sum(r[16] for r in sites)==659497
    assert sum(bool(r[19]) for r in sites)==32231
    visible={k for k in rows if k.startswith('MSH-')}
    assert len(visible)==30561
    assert {r[0] for r in sites if r[2]=='VI' and r[15]=='mapped'}=={'5500005','5500008','5500013'}
    fields='id row state county district name kind status since primary secondary sic other lon lat decision'.split()
    with (ROOT/FILES[0]).open(encoding='utf-8-sig') as src:
        for raw,a in zip(csv.DictReader(src),sites,strict=True):
            assert [raw[k] for k in fields]==list(map(str,a[:16]))
            assert list(map(int,[raw[k]for k in ('reports','hours','reported_years','mining_unit_years','coal_entered_years','positive_coal_years')]))==a[16:18]+[t.bit_count() for t in a[18:22]]
            key='MSH-'+a[0]
            assert (key in visible)==(a[15]=='mapped')
            if key in visible:
                assert rows[key][:3]==[float(a[13]),float(a[14]),a[5]] and rows[key][4:7]==[a[9],a[10],a[7]]
                assert raw['portable']=='N' and a[6] in ('Surface','Underground')
    assert 'NEU-258' not in rows and 'KTR-1' in rows
    d=data['tien']
    assert {k:v for k,v in d.items() if k!='rows'}==json.loads((ROOT/FILES[4]).read_bytes())
    assert d['location']['point']==rows['KTR-1'][:2]
    assert '10206904' in rows and rows['10206904'][2]=='Charmitan'
    assert Counter(r[0] for r in d['rows'])=={'26':1974,'25':6700,'all':6927,'cancel':5733,'issued':391}
    assert {(r[0],r[1]) for r in d['rows'] if not r[2] and r[10]=='licence missing' and not r[9] and not r[12]}=={('25',6602),('all',6606),('cancel',3410),('cancel',4252)}
    assert sum(r[0]=='26' and bool(r[9]) for r in d['rows'])==1662
    assert sum(r[0]=='26' and 'cancel' in r[12] for r in d['rows'])==8
    index={(r[0],r[1]):r for r in d['rows']}
    with (ROOT/FILES[3]).open(encoding='utf-8-sig',newline='') as src:
        rd=csv.reader(src);next(rd)
        for a,r in zip(rd,d['rows'],strict=True):
            assert a[:-1]==list(map(str,r[:-1])) and a[-1]==' | '.join(f'{k}/{v}' for k,v in r[-1].items())
            for edition,n in r[12].items():
                peer=index[edition,n]
                assert [peer[i]for i in (2,3,5)]==[r[i]for i in (2,3,5)] and peer[12][r[0]]==r[1]
    for k,rect in d['sheets'].items():
        b,c,n=k.split('-')
        i,j=divmod(int(n)-1,12)
        assert abs(rect[0]-((int(c)-1)*6-180+j/2))<1e-6 and abs(rect[3]-({'K':44,'J':40}[b]-i/3))<1e-6
    print('92,173 MSHA operations, 21,725 ministry rows, all sheet references and reciprocal comparisons checked.')

def source_lines(file):
    with zipfile.ZipFile(Path('gaps26')/file) as z:
        with z.open(z.namelist()[0]) as stream:
            keys=next(stream).decode('ascii').strip().split('|')
            for n,line in enumerate(stream,2):
                tokens=line.rstrip(b'\r\n').split(b'|')
                assert len(tokens)==len(keys)
                yield n,tokens

def sources(table):
    import msha,steppe
    # Independently recover the exact raw fields and annual keys before checking totals.
    registry=msha.register()
    assert {t['id']:t['decision'] for t in table(FILES[0])}=={k:v['decision'] for k,v in registry.items()}
    no=defaultdict(lambda:[0]*8)
    for n,t in source_lines('msmines.zip'):
        values=[t[j][1:-1].decode('cp1252') if t[j].startswith(b'"') else t[j].decode('cp1252')
                for j in (0,1,3,4,5,10,12,13,21,22,25,26,35,43,44)]
        r=registry[values[0]]
        assert n==r['row']
        assert values==[r[k] for k in 'id name kind status since state county district sic primary other secondary portable lon lat'.split()]
    keys=set()
    with gzip.open(ROOT/FILES[2],'rt') as src:
        rr=csv.reader(src);next(rr)
        for (n,a),r in zip(source_lines('msannual.zip'),rr,strict=True):
            val=[a[j].strip(b'"').decode('ascii') for j in (0,5,3,6,7)]
            k,y,u,h,c=val
            assert r==[k,str(n),y,u,h,c]
            keys.add((k,y,u))
            assert k in registry
            bucket=no[k]
            bucket[0]+=1;bucket[1]+=int(h)
            for j,condition in enumerate([True,u in ['01','03','04','06'] and int(h),c,int(c or 0)>0,
                                          u=='03' and int(h),u=='01' and int(h)],2):
                if condition:bucket[j]|=2**(int(y)-2000)
    assert len(keys)==659497
    stats,islands,counts=msha.annual(registry)
    assert stats==no
    for raw,actual in zip(table(FILES[0]),registry.values(),strict=True):
        assert all(raw[k]==str(v) for k,v in actual.items())
    d=steppe.register()
    assert {k:v for k,v in d.items() if k!='rows'}==json.loads((ROOT/FILES[4]).read_bytes())
    for r,a in zip(table(FILES[3]),d['rows'],strict=True):
        assert list(r.values())[:-1]==list(map(str,a[:-1]))
    alloy=d['study']['alloys']
    printout=steppe.page('charm.pdf',9)
    for row in zip(*(a['cells'] for a in alloy)):
        assert ' '.join(row) in printout,row
    assert len(d['study']['gas'])==12 and all(len(t['cells'])==9 for t in d['study']['gas'])
    print('Replayed permit sheets, gas measurements, solid assays, all mine rows and 659,497 annual returns.')
