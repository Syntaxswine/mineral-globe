"""Reconcile four surveys. Publish aggregate check results and the CC BY Victoria rows."""
import csv, gzip, hashlib, json, re, subprocess, zipfile
from pathlib import Path
from html.parser import HTMLParser
import xml.etree.ElementTree as et
from collections import Counter, defaultdict

out=Path('../..')
def read(name):
    with (out/name).open(encoding='utf-8-sig',newline='') as f:yield from csv.DictReader(f)
def sha(data):return hashlib.sha256(data).hexdigest()
register={r['file']:r for r in read('Vugg-regional-sources.csv')}
def checked(path):
    raw=Path(path).read_bytes()
    assert sha(raw)==register[path]['sha256']
    return raw
app=json.loads(gzip.decompress(Path('mines.gz').read_bytes()))
data=app['regional']
mines={v[7]:v for v in app['rows']}
sites={r['site_id']:r for r in read('Vugg-regional-mines.csv')}
export={r['id']:r for r in read('Vugg-mines.csv') if r['source'] in ('BC','ON','NODD','VIC')}
seen=set()
def check(key,name,status,x,y,primary,secondary,path):
    assert key not in seen
    seen.add(key)
    d=data[key]
    r=sites[key]
    m=export[key]
    assert (d['name'],d['status'],d['lon'],d['lat'],d['primary'],d['secondary'],d['file'])==(name,status,x,y,primary,secondary,path),key
    assert mines[key][:8]==[x,y,name,d['country'],primary,secondary,status,key]
    for row,n,s in [(m,'name','status_or_evidence'),(r,'site_name','status')]:
        assert (row[n],row[s],float(row['longitude']),float(row['latitude']))==(name,status,x,y)
    assert r['commodity_codes_or_names']==d['raw'] and r['input']==path
    assert (m['primary_commodity'] or m['regional_listed_commodities'],m['secondary_or_facility_products'])==(primary,secondary)
    return d

def bc():
    with zipfile.ZipFile('minfilepc.zip') as z:
        assert sha(z.read('MinFile-pc.accdb'))==sha(checked('minfile-bc.accdb'))
    subprocess.run(['node','bc_check.cjs'],check=True)
    b=json.loads(checked('bc-input.json'))
    lookup=lambda t,k,v:{r[k]:r[v] for r in b[t]}
    labels=lookup('E02','STATUS_ID','STATUS_D')
    codes=lookup('E19','COMMOD_ID','COMMOD_D')
    precious=lookup('E19','COMMOD_ID','PRECIOUS_IND')
    mineral=lookup('E20B','MINERL_ID','MINERL_D')
    role=lookup('E20A','MINCLA_ID','MINCLA_D')
    location=lookup('E01','MINFILE_ID','MINFILNO')
    byid={r['MINFILE_ID']:r for r in b['E01']}
    groups=defaultdict(list)
    for t in ('R08','R19','R20','R18A','R18B'):
        for r in b[t]:groups[t,r['MINFILE_ID']].append(r)
    history=Counter()
    fieldcount=0
    for row in b['R02']:
        status=labels[row['STATUS_ID']]
        if status not in ('Producer','Past Producer'):continue
        i=row['MINFILE_ID']
        k='BC-'+location[i]
        s=byid[i]
        def angle(a):
            v=[s['N83_'+a+p] for p in ('DEG','MIN','SEC')]
            return round((3600*v[0]+60*v[1]+v[2])/3600,6)*(-1 if s['N83_'+a+'HEM'] in ('S','W') else 1)
        ordered=lambda t:sorted(groups[t,i],key=lambda a:a['RANK'] or 0)
        names=[r['NAME'] for r in ordered('R08')]
        commodities=', '.join(codes[r['COMMOD_ID']] for r in ordered('R19'))
        d=check(k,names[0],status,angle('LON'),angle('LAT'),commodities,'','minfile-bc.accdb')
        assert d['aliases']==', '.join(names[1:]) and d['raw']==commodities
        fields=[[role[r['MINCLA_ID']],mineral[r['MINERL_ID']],str(r['R20_ID'])] for r in ordered('R20')
                if r['MINERL_ID'] and r['MINCLA_ID'] in (21,22,23)]
        assert d['fields']==fields,k
        for category in ('Significant','Associated','Alteration'):
            assert export[k][category.lower()]==', '.join(x[1] for x in fields if x[0]==category)
        fieldcount+=len(fields)
        lines=[]
        for a in groups['R18A',i]:
            for m in ('Mined','Milled'):
                if a[m.upper()] is not None:lines.append((a['YEAR'],m,'Material',a[m.upper()],'t','R18A',a['R18A_ID']))
        for a in groups['R18B',i]:
            if a['QUANTITY'] is None:continue
            c=a['COMMOD_ID']
            lines.append((a['YEAR'],'Recovered',codes[c],a['QUANTITY'],'g' if precious[c]=='Y' else 'kg','R18B',a['R18B_ID']))
        assert Counter(lines)==Counter(map(tuple,d['history']))
        history.update((k,*map(str,line)) for line in lines)
    assert history==Counter(tuple(r[t] for t in 'site_id year measure material value unit table row_id'.split()) for r in read('Vugg-BC-production.csv'))
    return fieldcount,sum(history.values())

class Description(HTMLParser):
    def __init__(self,s):
        super().__init__()
        self.chunks=[]
        self.feed(s)
    def handle_data(self,x):
        if x.strip():self.chunks.append(x)
    def handle_starttag(self,t,a):
        if t=='a':self.link=dict(a)['href']

def ontario():
    tiles=set()
    for j in range(3):
        for link in et.fromstring(checked(f'ont{j}.kml')).iterfind('.//{*}NetworkLink'):
            path='ontario/'+str(j)+'_'+link.findtext('.//{*}href').split('/')[-1]
            assert path not in tiles
            tiles.add(path)
            with zipfile.ZipFile(path) as z:
                checked(path)
                for p in et.fromstring(z.read('doc.kml')).iterfind('.//{*}Placemark'):
                    x,y,*_=map(float,p.findtext('.//{*}coordinates').split(',')[:2])
                    desc=Description(p.findtext('{*}description'))
                    text=''.join(desc.chunks)
                    status,name,first,last=re.split(r'(?:Name|Primary Commodity|Secondary Commodity)\s*:\s*',text)
                    code=desc.link.split('mineral-inventory=')[-1]
                    assert last.endswith(code)
                    values=[s.strip() for s in (name,status,first,last[:-len(code)])]
                    d=check('ON-'+code,*values[:2],x,y,*values[2:],path)
                    assert d['url']==desc.link and d['raw']==' | '.join(v for v in values[2:] if v)
    assert tiles=={k for k in register if k.startswith('ontario/')}
    return len(tiles)

def nordic():
    other=0
    count=0
    for path in register:
        if not re.fullmatch(r'nodd-[0-9]+\.json',path):continue
        for f in json.loads(checked(path))['features']:
            a=f['attributes']
            key='NODD-'+a['ID_NAT']
            assert key not in seen
            seen.add(key)
            d=data[key]
            r=sites[key]
            m=export[key]
            # The second field is spelled OTHER_COMMODITES in the original survey.
            goods=', '.join(filter(None,(a['MAIN_COMMODITIES'],a['OTHER_COMMODITES'])))
            other+=bool(a['OTHER_COMMODITES'])
            count+=1
            assert r['commodity_codes_or_names']==d['raw']==goods and path==r['input']
            assert mines[key][:3]==[a['LONGITUDE'],a['LATITUDE'],a['NAME']]
            assert mines[key][6]==r['status']==m['status_or_evidence']==a['STATUS']
            assert m['name']==r['site_name']==a['NAME']
            assert d['mined']==a['MINED_MT']
            for col,role in [('ORE_MINERALS','Ore'),('ALTERATION_MINERALS','Alteration')]:
                assert [v[1] for v in d['fields'] if v[0]==role]==[t.strip() for t in (a[col] or '').split(',') if t.strip()]
    assert (count,other)==(1230,310)
    return other

def vic():
    n=prod=fields=0
    table=[]
    cols='siteid mine_name mine_type pri_comm sec_comm prod_comm prod prod_units min_ass ref_ids plottype locn_meth locn_acc'.split()
    for path in register:
        if not path.startswith('vic-minsite'):continue
        for f in json.loads(checked(path))['features']:
            n+=1
            r=f['properties']
            if r['mine_type']!='Production Centre':continue
            k='VIC-'+str(r['siteid'])
            split=lambda col:[s.strip() for s in r[col].split(';') if s.strip()]
            d=check(k,r['mine_name'].strip(),r['mine_type'],*f['geometry']['coordinates'],
                    ', '.join(split('pri_comm')),', '.join(split('sec_comm')),path)
            assert [v[1] for v in d['fields']]==split('min_ass')
            fields+=len(d['fields'])
            assert d['production']==[r[t].strip() for t in ['prod_comm','prod','prod_units']]
            prod+=bool(d['production'][0])
            table.append([k,path,f['id'],*f['geometry']['coordinates'],*[r[c] for c in cols],d['url']])
    assert n==18794
    with (out/'Vugg-Victoria.csv').open('w',encoding='utf-8-sig',newline='') as fp:
        w=csv.writer(fp)
        w.writerow(['site_id','input','feature','longitude','latitude',*cols,'source_query'])
        w.writerows(table)
    return fields,prod

nfields,nhistory=bc()
ntiles=ontario()
others=nordic()
vf,vp=vic()
assert seen==set(export)=={k for k,v in data.items() if v['source'] in ('BC','ON','NODD','VIC')}
with (out/'Vugg-regional-check.csv').open('w',encoding='utf-8-sig',newline='') as fp:
    w=csv.writer(fp)
    w.writerow(['source','checked_sites','other_checks','locators_in_Vugg_regional_sources','source_url'])
    for s,notes,path,files in [
        ('BC',f'{nfields} mineral fields and {nhistory} production entries','minfile-bc.accdb','minfile-bc.accdb and bc-input.json'),
        ('ON',f'{ntiles} KMZ tiles from three producer indexes','ont0.kml','ont0.kml through ont2.kml and ontario/*.kmz'),
        ('NODD',f'{others} with secondary commodities. Includes both commodity columns','nodd-3.json','nodd-*.json'),
        ('VIC',f'{vf} MIN_ASS terms and {vp} populated PROD_COMM fields','vic-data.json','vic-minsite*.geojson')]:
        count=sum(data[k]['source']==s for k in seen)
        print(s,count,notes)
        w.writerow([s,count,notes,files,register[path]['input_or_query']])
