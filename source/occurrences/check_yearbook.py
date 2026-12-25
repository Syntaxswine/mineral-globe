"""Cross-read the published map, unlocated inventory, and fluid table."""
from collections import Counter,defaultdict
from pathlib import Path
import csv, hashlib, sys

def verify(data,rows,table):
    import yearbook as y
    world={r['code']:r for r in data['world']}
    assert len(world)==250 and world['XK']['reference']=='Natural Earth supplemental unit'
    assert all(v['reference']=='country-list' for k,v in world.items() if k!='XK')
    raw=table('Vugg-Yearbook.csv')
    book=data['yearbook']
    assert len(raw)==len(book['rows'])==len({r['entry'] for r in raw})==7964
    src={r['file']:r for r in table('Vugg-regional-sources.csv')}
    ids=defaultdict(set);placed=defaultdict(set);n=Counter()
    for line,v in zip(raw,book['rows'],strict=True):
        assert [line[k] for k in book['keys']]==list(map(str,v))
        assert line['source']==book['source']==y.doi and line['sha256']==src[y.source]['sha256']
        code=line['code'];fid=line['facility']
        assert code in world and line['entry'].startswith('FAC_'+fid+'_')
        n[code]+=1
        ids[code].add(fid)
        if line['site']:
            assert data['regional'][line['site']]['gl']['facility']==fid
            assert code=='GL'
            placed[code].add(fid)
    assert sum(map(len,ids.values()))==6380 and len(ids)==163
    assert dict(placed)=={'GL':{'GRL0001','GRL0003'}}
    assert not any(k in rows for k in set().union(*ids.values()))
    bylabel={r['source_label']:code for code,r in world.items() if r['source_label']}
    exceptions={r['id']:r for r in table('Vugg-point-review.csv')}
    assert {key:r['point_code'] for key,r in exceptions.items()}==data['pointChanges']
    spatial=Counter()
    for key,r in rows.items():
        code=bylabel.get(r[3],'')
        if key in exceptions:
            d=exceptions[key]
            assert d['source_country']==r[3] and d['source_code']==code and r[:2]==[float(d['longitude']),float(d['latitude'])]
            assert d['point_code']!=code or not code
            code=d['point_code']
        assert not code or code in world
        spatial[code]+=1
    assert spatial['']==data['pointUnassigned']==1187
    for code,d in world.items():
        assert (d['point_records'],d['yearbook_rows'],d['yearbook_ids'],d['placed_ids'],d['unplaced_ids'])==(
            spatial[code],n[code],len(ids[code]),len(placed[code]),len(ids[code]-placed[code]))
    assert spatial['GL']==6 and spatial['PR']==511
    assert n['LV']==33 and world['LV']['public_records']==spatial['LV']==0
    assert sum(not (d['public_records'] or d['point_records'] or d['yearbook_ids']) for d in world.values())==69
    sites=table('Vugg-Greenland.csv')
    assert {r['site'] for r in sites}=={'GL-1','GL-2','GL-3'}
    for r in sites:
        t=rows[r['site']]
        assert r['sha256']==src[r['file']]['sha256'] and t[:5]==[float(r['longitude']),float(r['latitude']),r['name'],'Greenland',r['commodity']]
    ions=table('Vugg-Ivigtut.csv')
    assert [{k:str(v) for k,v in d.items()} for d in data['ivigtut']]==ions
    assert Counter(r['host'] for r in ions)==dict(quartz=4,cryolite=6,fluorite=5,siderite=2)
    assert ions[11]['F']=='69 981' and ions[11]['Cl']=='92 147' and ions[16]['SO4']=='<14'
    assert ions[1]['F']=='522 663' and ions[12]['charge_ratio']=='0.4'
    for i,r in enumerate(ions,1):
        assert int(r['row'])==i
        digest=hashlib.sha256('|'.join(r[k] for k in y.ivigtut.fields).encode()).hexdigest()
        assert digest==r['fingerprint']
    if '--sources' in sys.argv:
        # Read the input in source order, irrespective of derived row order.
        raw_by_line={int(d['record']):d for d in raw}
        with open(y.source,encoding='utf-8-sig',newline='') as f:
            for i,r in enumerate(csv.DictReader(f),2):
                if r['Feature Type']=='Mines and Quarries':
                    d=raw_by_line.pop(i)
                    assert all(r[key]==d[k] for k,key in y.fields.items())
                else:assert i not in raw_by_line
        assert not raw_by_line
        coverage,changes,review=y.spatial(list(rows.values()),list(world.values()))
        assert coverage==spatial and changes==data['pointChanges']
        assert {d['id']:{k:str(v) for k,v in d.items()} for d in review}==exceptions
        import subprocess
        def page(file,j):
            return ' '.join(subprocess.check_output(['pdftotext','-f',str(j),'-l',str(j),'-layout','-enc','UTF-8',str(y.folder/file),'-'],
                             stderr=subprocess.DEVNULL).decode().split())
        assert '63,01067 N / 50,32063 W' in page('geus18.pdf',80)
        assert '66°33’N' in page('white.pdf',42) and '52°10’W' in page('white.pdf',42)
        assert "61°14'N, 48°10'W" in page('iv91.pdf',6)
        assert "61 °12'N, 48°11 'W" in page('iv99.pdf',9)
        with Path('../../Vugg-inclusion-chemistry.csv').open(encoding='utf-8-sig',newline='') as f:
            analytes=[r for r in csv.DictReader(f) if r['source']=='Kohler07']
        assert len(analytes)==132
        for a in analytes:
            d=ions[int(a['locator'].split()[-1])-1]
            assert a['reported_text']==d[a['analyte']] and a['sample']==d['sample'] and not a['numeric_value']
        assert not any(r['source']=='Kohler07' for r in table('Vugg-broth-checks.csv'))
    print('Reconciled 6,380 facility IDs, 1,979 position exceptions, Greenland survey references and 17 grouped fluid rows.')
