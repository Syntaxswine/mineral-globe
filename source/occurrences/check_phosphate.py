"""Check OF 02-156 A/B and the reference joins independently of the importer."""
import csv, io, math, re, sys, zipfile
from collections import Counter,defaultdict

def verify(data,rows,table):
    review=table('Vugg-phosphate.csv')
    studies=table('Vugg-phosphate-studies.csv')
    links=table('Vugg-phosphate-links.csv')
    source={r['file']:r['sha256'] for r in table('Vugg-regional-sources.csv')}
    assert len(studies)==12 and studies==data['phosphateStudies']
    for t in studies:
        assert all('PH-'+n in rows for n in t['deposits'].split())
        if t['file']:assert t['sha256']==source[t['file']]
        else:assert not t['sha256'] and t['verification']=='online text only'
    assert len(review)==1635
    assert len(links)==580 and links==[{k:str(v) for k,v in l.items()} for l in data['phLinks']]
    selected={r['site']:r for r in review if r['site']}
    assert len(selected)==229 and set(selected)=={k for k in rows if k.startswith('PH-')}
    assert sum(bool(d['evidence_column']) for d in review)==423
    assert Counter(d['evidence_column'] for d in selected.values())=={'M':218,'N':1,'O':10}
    assert sum(r['map_country']=='United States' for r in selected.values())==28
    assert len({r['map_country'] for r in selected.values()})==53
    assert sum(bool(r['same_point']) for r in selected.values())==15
    assert {k for k in selected if k in data['pointChanges']}=={'PH-1496','PH-1544'}
    for n,d in enumerate(review,1):
        assert int(d['deposit'])==n and int(d['sheet_row'])==n+(2 if n<=1404 else 7)
        assert [d['geology_sha256'],d['economics_sha256']]==[
            source['literature/phosphate/OF02-156'+t+'.xls'] for t in 'AB']
        key=d['site']
        assert bool(key)==(d['decision'] in {'Inventory point','Survey landmark'})
        if not key:
            assert not d['longitude'] and not d['latitude'] and 'PH-'+str(n) not in rows
            continue
        record=data['regional'][key]
        assert key=='PH-'+str(n) and rows[key][3]==d['map_country']
        assert record['sourceRow']==int(d['sheet_row']) and record['source']=='PH'
        assert {k:str(v) for k,v in record['phosphate'].items()}=={
            k:v for k,v in d.items() if v and not k.endswith('sha256')}
        pos=rows[key][:2]
        assert pos==[float(d['longitude']),float(d['latitude'])]
        if d['decision']=='Inventory point':
            assert pos==[float(d['source_lon']),float(d['source_lat'])]
        else:
            assert pos=={1544:[145.8096,15.284],1496:[-171.0826,-3.1437],1522:[140.51797,9.76292]}[n]
        assert set(d['same_point'].split())=={k for k in selected if k!=key and rows[k][:2]==pos}
    assert not review[136]['site'] and 'town' in review[136]['location_note']
    assert not review[1047]['site'] and review[1047]['cumulative']=='None'
    assert Counter(t['decision'] for t in links)=={'unmatched':112,'identifier only':464,'malformed or uncertain token':4}
    assert len({t['deposit'] for t in links if t['dep_id']})==337
    assert len({t['deposit'] for t in links if t['public_mrds']=='yes' and t['site']})==106
    assert sum(float(t['raw_km'] or 0)>100 for t in links)==17
    assert {t['dep_id']:t['raw_km'] for t in links if t['deposit']=='1090'}=={'10056350':'1539.26','10303987':'0.23'}
    for t in links:
        p=review[int(t['deposit'])-1]
        assert p['sheet_row']==t['workbook_row'] and p['site']==t['site']
        assert (t['public_mrds']=='yes')==(t['dep_id'] in rows)
        if t['raw_km']:
            x,y,a,b=map(math.radians,map(float,[p['source_lon'],p['source_lat'],t['longitude'],t['latitude']]))
            dot=math.sin(y)*math.sin(b)+math.cos(y)*math.cos(b)*math.cos(x-a)
            assert abs(6371*math.acos(max(-1,min(1,dot)))-float(t['raw_km']))<.00501
    if '--sources' in sys.argv: originals(review,links)
    print('Phosphate screen, 229 markers, 12 study notes and 580 legacy reference checks passed.')

def originals(review,links):
    import xlrd
    a,b=[xlrd.open_workbook('literature/phosphate/OF02-156'+t+'.xls').sheet_by_name('Sheet1') for t in 'AB']
    refs=defaultdict(list)
    for d in review:
        i=int(d['sheet_row'])-1
        assert a.row_values(i)[:6]==b.row_values(i)[:6]
        assert a.cell_value(i,0)==int(d['deposit'])
        for tab,fields in [(a,'G:deposit_type H:phosphorite N:minerals'),
                           (b,'B:country C:area D:district E:region F:name G:commodities I:source_lat J:source_lon K:location_note M:status N:annual O:cumulative P:method S:comments T:location_refs U:references V:masmils W:mrds')]:
            for pair in fields.split():
                col,k=pair.split(':')
                assert str(tab.cell_value(i,ord(col)-65))==d[k]
        for f,col in [('mrds_id',22),('mas_id',21)]:
            for t in re.findall('[^,; ]+',str(b.cell_value(i,col))):
                if f=='mas_id':
                    if not re.fullmatch(r'[0-9]+(\.0)?',t):continue
                    t=str(int(float(t)))
                refs[f,t].append(d['deposit'])
    expected=Counter()
    byline=defaultdict(list)
    for t in links:
        if t['dep_id']:byline[int(t['mrds_record'])].append(t)
    with zipfile.ZipFile('mrds.zip') as z:
        stream=io.TextIOWrapper(z.open('mrds.csv'),encoding='latin1',newline='')
        for i,m in enumerate(csv.DictReader(stream),2):
            for f in ['mrds_id','mas_id']:
                key=m[f]
                if f=='mas_id' and key.isdecimal():key=str(int(key))
                for n in refs.get((f,key),[]):expected[n,i,f]+=1
            for t in byline.pop(i,[]):
                assert all(t[k]==m[k] for k in ('dep_id','country','latitude','longitude','url'))
                assert t['identifier']==m[t['field']] and t['mrds_name']==m['site_name']
                assert t['listed']==m['commod1'] and t['status']==m['dev_stat']
    assert not byline
    assert expected==Counter((t['deposit'],int(t['mrds_record']),t['field']) for t in links if t['dep_id'])
