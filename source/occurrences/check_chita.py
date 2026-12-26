"""Reconcile the Chita register, then independently reread the archive and table cells."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import re,html

ROOT=Path(__file__).resolve().parents[2]


def verify(data,rows,table,manifest,original):
    d=data['chita']
    def tab(k):return table('Vugg-Chita-'+k+'.csv')
    exports=[k for k in manifest['audits'] if k.startswith('Vugg-Chita-')]
    assert len(exports)==15
    for k in exports:assert sha256((ROOT/k).read_bytes()).hexdigest()==manifest['audits'][k],k
    for k,key in [('titles','titles'),('inventories','archive'),('documents','notes'),('chronology','events'),
                  ('chemistry','bulk'),('readings','fluid'),('distances','links'),('bearings','bearings'),('details','details')]:
        published=[{a:b for a,b in t.items() if not a.endswith('sha256')} for t in tab(k)]
        assert published==[{a:str(b) for a,b in t.items()} for t in d[key]],k
    assert sum(r['method'] not in ('physical summary','salinity summary') for r in d['bulk'])==108
    a=tab('passports')
    by_id={r['id']:r for r in a}
    assert len(a)==1606 and len(by_id)==len(d['rows'])==len({r['cells_sha256'] for r in a})==1600
    assert [(r['id'],r['cells_sha256']) for r in a[-6:]]==[(r['id'],r['cells_sha256']) for r in a[31:37]]
    counts=Counter(r['id']for r in a)
    for v in d['rows']:
        r=by_id[v[0]]
        assert v[:12]==[r[k] for k in 'id name year mineral additional district sheet local_ref federal_ref lat lon note_search'.split()]
        assert v[12:]==[int(r['page']),int(r['row']),counts[v[0]],int(r['at_xy']),int(r['same_ref']) if r['same_ref'] else '',bool(r['tungsten_file'])]
    assert Counter(r['id']for r in tab('tungsten'))==Counter({k:1+(k=='266') for k,r in by_id.items() if r['tungsten_file']})
    assert len(tab('tungsten'))==117 and len(d['details'])==20
    assert d['inside']==[[r['id'],r['footprint']] for r in tab('interiors')]
    assert len(d['inside'])==128 and len({v for _,v in d['inside']})==81
    assert len(tab('cases'))==1103 and sum(t['entries']for t in d['archive'])==10227
    assert Counter(r['status']for r in d['titles'])=={'related':14,'variant':2,'exclude':9}
    assert [(r['case'],r['dates'],r['leaves'])for r in d['titles'] if r['plan_title']]==[('2130','1915','1'),('2131','1913','1')]
    assert [r['metres']for r in d['links']]==[2803,6914,2866,1234,13744,101182,16494,4236,9785,0,1101,10899]
    assert len(d['events'])==31 and sum(r['category']=='growth' for r in d['events'])==15
    s=d['fluid'][:21]
    z=d['fluid'][21:]
    assert sum(r['n']for r in s)==227 and len(z)==24 and sum(r['n']for r in z)==170
    assert [r['sample']for r in s]=='486 486 486 724 444 268 268 394 394 394 396 396 701-2d 701-2d 204d 204d 467 467 724 364 303'.split()
    assert [r['host']for r in s]==['quartz']*18+['carbonate']*3
    assert [r['sample'] for r in z]==['36–01']*2+['1146др86']*2+['76']*16+['284']+['194 др']*3
    assert z[14]['ice_C']=='0.4' and z[20]['additional_eutectic_C']=='–31'
    assert s[13]['Th_C']=='403–400' and s[13]['solid_C']=='420–409'
    assert Counter(r['deposit'] for r in d['bulk'])==dict(Darasun=39,Teremkyn=39,Talatui=39)
    assert {r['id']for r in d['bulk'] if 'mean outside' in r['review']}=={'Q08L','Q09T','Q16D','Q23L','Q26L','Q34D','Q38D','Q39D'}
    assert {r['id']for r in d['bulk'] if 'inverted' in r['review']}=={'Q23L','Q32L'}
    assert {r['id']for r in d['bulk'] if 'single value' in r['review']}=={'Q33L','Q39T'}
    assert len(d['pages'])==134 and d['pages']=={r['file']:r['url'] for r in tab('sources')}
    if original:replay(rows,tab,d)
    print('Chita · 1,600 distinct passports, 25 title decisions, 45 thermal groups and 117 bulk fields checked.')


def replay(rows,tab,d):
    import chita as ch
    for r in tab('sources'):
        file=ch.D/r['file']
        assert file.stat().st_size==int(r['bytes']) and ch.sha(file.read_bytes())==r['sha256']
    def check(name,records):
        assert [{k:str(v) for k,v in x.items()} for x in records]==tab(name[11:-4]),name
    assert ch.make({k:rows[k]for k in ('KUK-1','KUK-2','KUK-3','10085928','NEU-509')},check)==d
    # Recount from the actual HTML anchors, independent of the DOM parser.
    for category in ('tungsten','passports'):
        ids=[]
        for file in dict.fromkeys(r['file']for r in tab(category)):
            a=re.findall(r'<a  href="kadastr_view_one\.php\?id=(\d+)"',(ch.D/file).read_text('utf8'))
            assert a[::2]==a[1::2]
            ids+=a[::2]
        assert ids==[r['id']for r in tab(category)]
    # PDFium reading order provides an independent check on the positional PDF parser.
    # The 2018 table lays out several samples by column, so we test every field within
    # each merged block, keeping the additional standalone eutectic in its own column.
    compact=lambda s:re.sub(r'\s+','',s)
    p=compact(ch.page('shakhtama.pdf',34))
    for r in d['fluid'][:21]:
        token=compact(''.join(str(r[k])for k in 'n Th_C eutectic_C ice_C solid_C hydrate_C CO2_melt_C CO2_hom_C NaCl_eq_wt_pct'.split()))
        assert token in p,(r['id'],token)
    p=compact(ch.page('dar.pdf',17)).split('36–01')[1]
    z=d['fluid'][21:]
    order='type n Th_C eutectic_C additional_eutectic_C ice_C NaCl_eq_wt_pct density_g_cm3 pressure_bar'.split()
    for begin,end in [(0,2),(2,4),(4,20),(20,21),(21,24)]:
        token=compact(''.join(str(r[k]) for k in order for r in z[begin:end]))
        assert token in p,(begin,token)
    q=compact(ch.page('dar2010.pdf',14)).replace('−','–')
    for i in range(0,len(d['bulk']),3):
        token=''.join(r[k].replace('e-','10–') for r in d['bulk'][i:i+3] for k in ['max_min','mean'])
        assert token in q,(i,token)
    print('Replayed the 134 snapshots and checked PDF text and search result order.')
