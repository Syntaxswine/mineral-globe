"""Seven tables at the host/stage scale and three independent location checks."""
import csv,hashlib,io,json,math,re,sys
from collections import Counter,defaultdict
from decimal import Decimal
from pathlib import Path
import pripyat as pp
from pripyat import D
from inventory_inputs import INPUTS
ROOT=Path('../..')
BASE='Vugg-Pripyat'
MODE='--write' in sys.argv and __name__=='__main__'
URL={
    "gfindex.json": "https://download.geofabrik.de/index-v1-nogeom.json",
    "salt.pdf": "https://repository.geologyscience.ru/server/api/core/bitstreams/d24f0c3d-50ce-484e-8109-ca1de5a6411d/content",
    "usgs.pdf": "https://pubs.usgs.gov/sir/2010/5090/bb/sir20105090bb.pdf",
    "by.pdf": "https://pubs.usgs.gov/myb/vol3/2024/myb3-2024-belarus.pdf",
    "yrmt.pdf": "https://pubs.usgs.gov/myb/vol3/2024/myb3-2024-malta.pdf",
    "dd.zip": "https://pubs.usgs.gov/sir/2010/5090/bb/sir20105090bb_gis.zip",
    "meta.html": "https://pubs.usgs.gov/publication/sir20105090BB",
    "doi.json": "https://api.crossref.org/works?query.title=Geochemical%20Conditions%20of%20Deposition%20in%20the%20Upper%20Devonian%20Prypiac&rows=1"
}
URL['mb-quarry.pdf']=INPUTS['mb-quarry.pdf']
ERA='https://era.org.mt/topic/quarries/'
INERT='https://era.org.mt/topic/permitted-quarries/'
def loc(k):
    return Path(k)if k=='mb-quarry.pdf' else D/k
def sha(b):return hashlib.sha256(b).hexdigest()
def save(f,b):
    p=ROOT/(BASE+f)
    if MODE:p.write_bytes(b)
    assert p.read_bytes()==b,f
def sheet(k,a):
    out=io.StringIO(newline='')
    w=csv.DictWriter(out,fieldnames=list(a[0]),lineterminator='\n')
    w.writeheader()
    w.writerows(a)
    save('-'+k+'.csv',out.getvalue().encode('utf-8-sig'))
def records(k):
    with (ROOT/k).open(encoding='utf-8-sig',newline='')as f:return list(csv.DictReader(f))
def read(k):return records(BASE+'-'+k+'.csv')
def table(page,y1,y2,x2=560):
    # Group printed words in PDF points from upper left, reading across each row.
    result=defaultdict(list)
    for w in page.extract_words(x_tolerance=1.6,y_tolerance=1.3):
        if w['x0']<x2 and y1<=w['top']<=y2:
            result[round(w['top'],1)].append((w['x0'],w['text']))
    for y,row in sorted(result.items()):yield y,sorted(row)
def audit(lo,hi,avg,n):
    # A set of n values contains at least one minimum and maximum.
    # Allow each printed quantity half a unit in its last printed place.
    if not lo:return '','',''
    def interval(s):
        v=Decimal(s)
        h=Decimal('0.5')*10**Decimal(v.as_tuple().exponent)
        return v-h,v+h
    a,b=interval(lo);c,d=interval(hi);e,f=interval(avg)
    k=int(n)
    assert k>=2 and a<=c
    lower=(a*(k-1)+c)/k
    upper=(d*(k-1)+b)/k
    return format(lower,'.5f'),format(upper,'.5f'),'outside'if f<lower or e>upper else 'possible'
def chemistry():
    import pdfplumber
    from bisect import bisect
    rows=[];a=[];pairs=[];therm=[];gas=[]
    pages=[4,6,9,9,11,12,13]
    def base(tab,i,y):
        page=pages[tab-1]
        return dict(key=f'T{tab}-{i}',table=tab,row=i,pdf=page,y_pt=y,url=URL['salt.pdf']+'#page='+str(page))
    def record(b,area,well,depth,bed,host,label,bromine=''):
        rows.append(dict(**b,area=area,borehole=well,depth_m=depth,bed=bed,host=host,plot=label,solid_Br_ppm=bromine))
    def ion(element,v,n='',span='',basis='Measured mean'):
        lo,hi=re.split(r'–|, ',span) if span else ('','')
        low,high,result=audit(lo,hi,v,n)
        if v=='…':basis='No value'
        a.append(dict(key=rows[-1]['key'],element=element,basis=basis,g_L=v,analyses=n,minimum=lo,maximum=hi,
            mean_floor=low,mean_ceiling=high,check=result))
    with pdfplumber.open(D/'salt.pdf')as pdf:
        for y,z in table(pdf.pages[3],138,697):
            if len(z)==1:
                area=z[0][1].rstrip(':')
                continue
            fields=['']*13
            for x,t in z:
                j=bisect([125,170,218,268,300,315,365,399,414,474,500,523],x)
                fields[j]=(fields[j]+' '+t).strip()
            i=int(fields[0])
            assert i==len(rows)+1
            record(base(1,i,y),area,fields[1],fields[2],'Frasnian' if i<=12 or 17<=i<=25 else 'Famennian','Halite',i,fields[-1])
            for col,j in zip(('K','Mg','Ca'),(3,6,9)):
                ion(col,fields[j+1],fields[j+2],fields[j])
        assert len(rows)==42
        for j,(y,z) in enumerate(table(pdf.pages[5],155,208),1):
            _,bed,k,mg,m,mc,ca,c,cc,i=[v for x,v in z]
            assert int(i)==42+j
            record(base(2,j,y),'Starobin','','','Mine 2 · III · '+bed,'Halite',i)
            ion('K',k,basis='Calculated before sylvite precipitation')
            ion('Mg',m,mc,mg)
            ion('Ca',c,cc,ca)
        for tab,ys in [(3,(150,183,302)),(4,(679,722,560))]:
            j=0
            for y,z in table(pdf.pages[8],*ys):
                if len(z)==1:continue
                j+=1
                v=[v for _,v in z]
                plot=v.pop() if v[-1].isdigit() else ''
                if tab==3:record(base(3,j,y),'Starobin','','','II · 4',v.pop(0),plot)
                else:record(base(4,j,y),'Rachytsa'if j<4 else 'Starobin',v.pop(0),v.pop(0),'III to II','Halite',plot)
                for el in ('K','Mg','Ca'):
                    val=v.pop(0)
                    ion(el,val,v.pop(0).strip('()') if val!='…'else '')
                assert not v
        assert len(rows)==56 and len(a)==168
        for y,z in table(pdf.pages[10],679,723):
            if len(z)==1:continue
            site,hole,depth,s,ns,d,nd=[v for _,v in z]
            pairs.append(dict(**base(5,len(pairs)+1,y),area=site,borehole=hole,depth_m=depth,
                        earlier_g_L=s,earlier_n=ns.strip('()'),later_g_L=d,later_n=nd.strip('()'),
                        difference=Decimal(d)-Decimal(s),ratio=round(float(d)/float(s),4)))
        for y,z in table(pdf.pages[11],154,258,302):
            v=[v for _,v in z]
            if len(v)==1:site=v[0].strip(':')
            else:
                x,y2=v[-1].split('–')
                therm.append(dict(**base(6,len(therm)+1,y),area=site,deposit=' '.join(v[:-1]),
                      host='Sedimentary halite',low_C=x,high_C=y2))
        for j,(y,z)in enumerate(table(pdf.pages[12],129,144),1):
            v=[v for _,v in z]
            assert len(v)==8
            for el,i in zip(('N2','CO2','CH4'),(1,3,5)):
                gas.append(dict(**base(7,j,y),basin=v[0],species=el,range_vol_pct=v[i],mean_vol_pct=v[i+1],analyses=v[7]))
    for k,v in [('hosts',rows),('ions',a),('stages',pairs),('thermal',therm),('gases',gas)]:sheet(k,v)
def starobin(refs):
    import pdfplumber
    from pyproj import Geod
    g=Geod(ellps='WGS84')
    with pdfplumber.open(D/'usgs.pdf')as f:
        page=f.pages[33]
        # Manual reading of Fig 3-3. Axis ticks are interior strokes along the frame.
        marks=[t for t in page.lines if 78<t['top']<425 and 3.9<max(t['width'],t['height'])<4.2]
        v=sorted([(t['x0'],t['top'] if t['top']<100 else t['bottom'])for t in marks if t['width']<.001])
        h=sorted([(t['x0']if t['x0']<100 else t['x1'],t['top'])for t in marks if t['height']<.001],key=lambda p:p[1])
        assert len(v)==4 and len(h)==6
        def line(x,a,b):
            return a[1]+(b[1]-a[1])*(x-a[0])/(b[0]-a[0])
        def grid(x,y):
            lo,hi=[line(y,v[j][::-1],v[j+1][::-1])for j in (0,2)]
            top,mid,bot=[line(x,h[j],h[j+1])for j in (0,2,4)]
            return 27+1/3+(x-lo)/(hi-lo)/3,53-((y-top)/(mid-top)if y<mid else 1+(y-mid)/(bot-mid))/6
        sheet('ticks',[dict(axis='lon'if j<4 else 'lat',value=round(27+int(1+j//2)/3 if j<4 else 53-((j-4)//2)/6,8),
                   x_pt=round(x,5),y_pt=round(y,5))for j,(x,y) in enumerate(v+h)])
        xy=lambda t:((t['x0']+t['x1'])/2,(t['top']+t['bottom'])/2)
        boxes=sorted([xy(t)for t in page.rects if 80<t['top']<420 and 7.1<t['width']<7.3 and 7.1<t['height']<7.3])
        assert len(boxes)==12
        # Labels in west-to-east order read before comparing to point data.
        shafts=[];points={r['number']:(r['lon'],r['lat'])for r in refs if r['layer']=='DDP_Deposits'}
        for key,(x,y),(x2,y2) in zip([993,54,53,55,991,56],boxes[::2],boxes[1::2],strict=True):
            assert math.hypot(x2-x,y2-y)<.02
            p=grid(x,y)
            diff=lambda k:g.inv(*p,*points[k])[2]
            scale=g.inv(*grid(x-3.59,y),*grid(x+3.59,y))[2]
            shafts.append(dict(id=key,x_pt=round(x,4),y_pt=round(y,4),map_lon=round(p[0],6),map_lat=round(p[1],6),
                        offset_m=round(diff(key),1),symbol_width_m=round(scale,1),nearest=min(points,key=diff),
                        group_m=round(diff(52),1),url=pp.REPORT+'#page=34'))
        sheet('shafts',shafts)
        holes=[]
        for t in page.curves:
            size=round(t['width'],1)
            if not (78<t['top']<425 and round(t['height'],1)==size):continue
            if size==4.9 and t['fill']:state='With potash'
            elif size==6.2 and not t['fill']:state='Without potash'
            else:continue
            x,y=xy(t)
            holes.append(dict(symbol=len(holes)+1,x_pt=round(x,4),y_pt=round(y,4),legend=state))
        sheet('drills',holes)
        print('Shaft offsets and closest IDs',[(r['id'],r['offset_m'],r['nearest'])for r in shafts])
        print('Drill marks',len(holes),len({(r['x_pt'],r['y_pt'])for r in holes}))
def raw_checks():
    import pypdfium2 as pdf
    files=[]
    for k,u in URL.items():
        b=loc(k).read_bytes()
        files.append(dict(file=k,bytes=len(b),sha256=sha(b),url=u))
    sheet('sources',files)
    with pp.zipfile.ZipFile(D/'dd.zip')as z:
        sheet('members',[dict(name=f.filename,bytes=f.file_size,sha256=sha(z.read(f)))for f in z.infolist()if not f.is_dir()])
    doc=[]
    for k,pages in [('salt',[1,4,6,7,8,9,10,11,12,13]),('usgs',[4,33,34,35,36,37,38,127]),('by',[3,6]),('yrmt',[3,5]),('mb-quarry',[7,9])]:
        name=k+'.pdf'
        with pdf.PdfDocument(str(loc(name)))as book:
            for n in pages:
                page=book[n-1]
                pixels=page.render(grayscale=True).to_pil()
                text=' '.join(page.get_textpage().get_text_range().split())
                doc.append(dict(file=name,pdf=n,text_sha256=sha(text.encode()),gray_sha256=sha(pixels.tobytes()),
                    width=pixels.width,height=pixels.height,url=URL[name]+f'#page={n}'))
    sheet('pages',doc)
    assert json.loads((D/'doi.json').read_bytes())['message']['items'][0]['DOI']=='10.1086/422667'
    assert pp.ARCHIVE in (D/'meta.html').read_text('utf8')
    refs=list(pp.references())
    assert all(abs(r['listed_lat']-r['lat'])+abs(r['listed_lon']-r['lon'])<1e-9 for r in refs)
    sheet('points',refs)
    starobin(refs)
    chemistry()
def process_malta():
    rows=read('Malta')
    assert len(rows)==133 and len({k for t in rows for k in t['codes'].split()})==86
    assert len({t['row'] for t in rows})==133
    def normal(s):return re.sub('^EP 0*','EP ',s)
    assert sum(bool(t['document'])for t in rows)==49
    assert all(not t['document']or t['document'].startswith('https://era.org.mt/wp-content/uploads/')for t in rows)
    assert sum(bool(t['cover_ep'])for t in rows)==41
    assert all(not t['cover_ep'] or normal(t['cover_ep'])==normal(t['ep'])for t in rows)
    assert {t['codes'] for t in rows if t['rock'] and t['cover_rock'] and t['rock']!=t['cover_rock']}=={'HM04','HM01','HM30'}
    assert [t['codes']for t in rows if t['ep']=='EP 0047/09']==['HM03','HM12']
    pairs=[]
    for r in read('inert'):
        linked=[t for t in rows if normal(t['ep'])==normal(r['ep'])]
        assert len(linked)<=1
        if linked:
            [hit]=linked
            assert hit['codes']==r['codes']
            test='Exact application'if hit['ep']==r['ep'] else 'Leading zero'
        else:
            assert r['ep']=='EP 0010/20'and r['codes']=='HM05'
            test='Year differs'
        pairs.append(dict(**r,match=hit['row'] if linked else '',test=test,url=INERT))
    assert Counter(t['test']for t in pairs)=={'Exact application':49,'Leading zero':2,'Year differs':1}
    sheet('applications',pairs)
    return rows
def events():
    events=[
    ('Starobin III','Carnallite','Sylvite','Hypothesis','Reduction in volume may help explain distortion of primary cycles. The interpretation does not identify a particular inclusion.','usgs',33),
    ('Pripyat III','Sylvite','Carnallite','Local replacement','Upper part of the lower sylvinite layer near subsidence troughs. Upward movement of Mg-bearing brines is proposed.','usgs',38),
    ('Washout model','Carnallite or sylvite','Halite','General mechanism','Potash dissolution followed by halite replacement. No assignment to Mine 2.','usgs',37),
    ('Four plates','Sedimentary halite','Diagenetic halite','Overgrowth interpretation','Table 5 separates fluid populations on a small plate in each comparison. Calcium rises in all four. See also PDF 12.','salt',11),
    ('Starobin III','Brine trapped in halite','Daughter sylvite','Inclusion phase','Fig. 5A. The authors reconstruct dissolved K before sylvite precipitation on PDF 9. This does not order the surrounding beds.','salt',8),
    ('Romny 6072','Brine trapped in halite','Daughter sylvite','Inclusion phase','Fig. 6, 518 m. Do not assign this photograph to an individual Table 1 measurement.','salt',10)]
    sheet('growth',[dict(area=a,earlier=b,later=c,level=d,note=e,file=f,pdf=n,url=URL[f+'.pdf']+f'#page={n}') for a,b,c,d,e,f,n in events])
def compare():
    # Only compare USGS facility rows at their published scale.
    ids={'BLR0006':'Peat across all regions. No named working.','BLR0015':'Group label. Compare six mine references, grouped ID 52 and NEU-78. Do not assign a shaft.',
     'BLR0020':'Petrikov. The old deposit point is a lead. Check the province and mine footprint separately.',
     'MLT0003':'Naxxar. Five distinct regulator codes make a point assignment ambiguous.',
     'MLT0004':'Żebbuġ, Gozo. No exact locality in this quarry register. Do not infer absence.'}
    raw=[r for r in records('Vugg-Yearbook.csv')if r['facility']in ids]
    assert len(raw)==5
    sheet('yearbook',[dict(id=r['facility'],test=ids[r['facility']],url=URL['by.pdf']+'#page=6' if r['facility'].startswith('B')else URL['yrmt.pdf']+'#page=5')for r in raw])
def controls(source):
    # Independent ODbL table. These references never supply government marker positions.
    import pyproj
    from shapely import geometry
    if source:
        selected={}
        for layer in ['points','multipolygons']:
            m,_,p,a=pp.og.raw.read('ws-BY.osm.pbf',layer=layer,bbox=(27.28,52.69,27.84,52.94))
            for v,g in zip(zip(*a),pp.sh.from_wkb(p),strict=True):
                t=dict(zip(m['fields'],v))
                kind='node'if layer=='points'else 'way'if t['osm_way_id']else 'relation'
                name=kind+'/'+(t.get('osm_way_id') or t['osm_id'])
                if name not in ['node/7343757101','way/148063247']:continue
                assert g.is_valid
                selected[name]=dict(osm=name,tag=t['man_made'],name=t['name']or'',geometry=g.wkt,
                    file='ws-BY.osm.pbf',credit='© OpenStreetMap contributors',license='ODbL 1.0',
                    url='https://www.openstreetmap.org/'+name)
        sheet('control',list(selected.values()))
    controls=read('control')
    assert [r['tag']for r in controls]==['mineshaft','works']
    node,works=[pp.sh.from_wkt(r['geometry']) for r in controls]
    db=next(t for t in read('points')if t['record']=='DDP-991')
    plan=next(t for t in read('shafts')if t['id']=='991')
    g=pyproj.Geod(ellps='WGS84')
    checks=[]
    for ref,x,y in [('database',db['lon'],db['lat']),('figure',plan['map_lon'],plan['map_lat'])]:
        p=geometry.Point(float(x),float(y))
        checks.append(dict(reference=ref,inside=works.contains(p),distance=round(g.inv(p.x,p.y,node.x,node.y)[2],1)))
    print('Berezovsky',checks,'node within works',works.contains(node))
    return checks
ADDED='AL BA BG BY EE HR LV ME MK RS XK'.split()
def regions(raw):
    # The ODbL compilation remains separate. Recheck the display assignments.
    import community_quarries as cq
    src=records('Vugg-OSM-extracts.csv')
    assert len(src)==75
    features=json.loads((ROOT/cq.GEO).read_bytes())['features']
    comp,held=cq.prepare(src,features)
    groups=[]
    countries=records('Vugg-country-coverage.csv')
    if raw:index={r['properties']['id']:r['properties'] for r in json.loads((D/'gfindex.json').read_bytes())['features']}
    for key in ADDED:
        [r]=[t for t in src if t['extract']==key]
        [c]=[t for t in countries if t['code']==key]
        p=Path(r['file'])
        if raw:
            name=r['url'].split('/')[-2]
            assert name in index
            assert r['url']==INPUTS[r['file']]
            stated=(D/(p.name+'.md5')).read_text().split()[0]
            with p.open('rb')as fp:
                assert hashlib.file_digest(fp,'md5').hexdigest()==stated
                fp.seek(0)
                assert hashlib.file_digest(fp,'sha256').hexdigest()==r['sha256']
            assert cq.timestamp(p)==r['utc']
        else:
            stated=next(t['md5']for t in read('coverage')if t['code']==key)
        visible=[t for t in comp['records'] if t['region']==key]
        supplied=[t for t in features if t['properties']['extract']==key]
        assert len(supplied)==int(r['polygons'])
        assert all(t['geometry']is None or pp.sh.geometry.shape(t['geometry']).contains(
            pp.sh.Point(t['properties']['lon'],t['properties']['lat']))for t in supplied)
        withheld=[t for t in held if t['source_code']==key]
        groups.append(dict(code=key,name=c['name'],file=p.name,utc=r['utc'],delivered=len(supplied),
             visible=len(visible),named=sum(bool(t['name'])for t in visible),
             material=sum(bool(t.get('product')or t.get('resource'))for t in visible),
             held=len(withheld),inventory=c['public_records'],yearbook_gaps=c['unplaced_ids'],
             md5=stated,sha256=r['sha256'],url=r['url']))
    sheet('coverage',groups)
    return groups
def run(raw=False):
    if raw:raw_checks()
    checks=controls(False)
    assert [t['inside']for t in checks]==[True,False]and [t['distance']for t in checks]==[109.9,3493.2]
    events()
    compare()
    process_malta()
    if raw:regions(raw)
    data={t:read(t) for t in ('hosts','ions','growth','stages','thermal','gases','drills','shafts','Malta','applications','yearbook','coverage')}
    data['points']=[r for r in read('points') if r['record'] or r['layer']=='DDP_Deposits' and r['number'] in ('52','47')]
    data['urls']=dict(article=URL['salt.pdf'],usgs=pp.REPORT,zip=pp.ARCHIVE,era=ERA,inert=INERT,bianco=URL['mb-quarry.pdf'])
    data['controls']=checks
    assert len(read('points'))==107 and len(data['points'])==9
    assert len(data['shafts'])==6 and all(t['id']==t['nearest'] for t in data['shafts'])
    assert [t['id']for t in data['shafts'] if float(t['offset_m'])>float(t['symbol_width_m'])]==['991']
    assert Counter(t['legend']for t in data['drills'])=={'With potash':131,'Without potash':29}
    assert len({(t['x_pt'],t['y_pt']) for t in data['drills']})==160
    assert Counter(t['table']for t in data['hosts'])=={'1':42,'2':6,'3':4,'4':4}
    assert len(data['ions'])==168 and sum(int(t['analyses'] or 0)for t in data['ions'])==773
    assert len({(t['key'],t['element'])for t in data['ions']})==168
    assert sum(t['basis']=='Measured mean'for t in data['ions'])==160
    assert sum(t['basis'].startswith('Calculated')for t in data['ions'])==6
    assert len([t for t in data['ions']if t['check']])==102
    assert {(t['key'],t['element'])for t in data['ions'] if t['check']=='outside'}=={('T1-1','Ca'),('T1-27','Ca'),('T2-3','Mg')}
    for t in data['ions']:
        assert audit(t['minimum'],t['maximum'],t['g_L'],t['analyses'])==(t['mean_floor'],t['mean_ceiling'],t['check'])
    assert len(data['stages'])==4 and len(data['growth'])==6
    for t in data['stages']:
        x,y=[Decimal(t[k+'_g_L']) for k in ('earlier','later')]
        assert y>x and y-x==Decimal(t['difference']) and round(float(y/x),4)==float(t['ratio'])
    assert len(data['thermal'])==7 and len(data['gases'])==6
    assert [sum(int(t['mean_vol_pct'])for t in data['gases']if t['row']==j) for j in '12']==[100,100]
    save('.json',(json.dumps(data,ensure_ascii=False,separators=(',',':'))+'\n').encode())
    print('Pripyat · six shafts, 160 drill symbols, seven fluid tables. Malta · 133 entries and 52 inert-list tests. Eleven community extracts.')
    return data
def verify(data,rows,manifest,raw=False):
    study=run(raw)
    assert {p.name:sha(p.read_bytes())for p in ROOT.glob(BASE+'*')if p.suffix in ('.json','.csv')}==manifest['pripyat_audits']
    keys=set()
    for t in study['points']:
        key=t['record']
        if not key:continue
        keys.add(key)
        r=rows[key]
        assert r[:5]==[float(t['lon']),float(t['lat']),t['site'],'Ukraine'if key=='DDP-H2'else 'Belarus','Salt'if key=='DDP-H2'else 'Potash']
        assert data['regional'][key]['url'].startswith(pp.REPORT)
    assert keys=={k for k in rows if k.startswith('DDP-')}
    assert len(keys)==7 and not keys & set(data['pointChanges'])
    assert [t['footprint'] for t in records('Vugg-footprint-points.csv')if t['record']=='DDP-55']==['TW-64066']
    countries=records('Vugg-country-coverage.csv')
    assert Counter(t['gap']for t in countries if t['code']!='XK')=={
        'No rows':5,'Single inventory':76,'Multiple inventories':168}
    assert [t['gap']for t in countries if t['code']=='XK']==['Multiple inventories']
    assert sum(int(t['public_records']) for t in countries)==len(rows)-2
    assert sum(int(t['point_records']) for t in countries)==774026
    actual=Counter(t['region']for t in data['osm']['records'])
    assert [t['code'] for t in study['coverage']]==ADDED
    for t in study['coverage']:
        assert actual[t['code']]==int(t['visible'])
        [r]=[p for p in data['osm']['extracts']if p['extract']==t['code']]
        assert all(r[k]==t[k] for k in ('sha256','file','url','utc'))
        assert int(r['polygons'])==int(t['delivered'])
    assert (ROOT/'index.html').read_bytes().count((ROOT/(BASE+'.json')).read_bytes().strip())==1
if __name__=='__main__':
    raw='--sources'in sys.argv or MODE
    if raw:controls(True)
    run(raw)
