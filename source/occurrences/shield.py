"""Saudi Arabia and Taiwan. See Vugg-Shield.md for reconstruction and limits."""
from pathlib import Path
import collections, csv, io, json, re, sys
from disc import root,ref,sha

cache=Path('atlas36/ore61')
read=lambda name:ref('Shield-'+name)
def put(name,b):
    f=root/('Vugg-Shield'+name)
    if '--write' in sys.argv:f.write_bytes(b)
    assert f.read_bytes()==b,f
def table(name,rows):
    f=io.StringIO()
    w=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
    put('-'+name+'.csv',f.getvalue().encode())
def files():
    import yearbook
    land=next(r for r in ref('regional-sources')if r['file']==yearbook.units)
    rows=[]
    for name in ['metal.pdf','industrial.pdf','tw.json','tw.csv','tai.pdf',yearbook.units]:
        b=(Path(name)if name==yearbook.units else cache/name).read_bytes()
        url=land['input_or_query'] if name==yearbook.units else (cache/(name+'.url')).read_text('utf8').strip()
        rows.append(dict(key=name,url=url,bytes=len(b),sha256=sha(b)))
    assert rows[-1]['sha256']==land['sha256']
    table('sources',rows)
def fingerprint(w):
    return sha(' '.join(v[4] for v in w).encode())
def outside(p,z):
    import fitz
    return [t for t in z if not p.rect.contains(fitz.Rect(t[:4]))]

def words(p):
    import fitz
    return p.get_text("words",clip=fitz.INFINITE_RECT(),flags=fitz.TEXTFLAGS_WORDS & ~fitz.TEXT_MEDIABOX_CLIP)
decimal=re.compile(r'^\d{2}\.\d{2,}$')
def scan(book):
    for j,p in enumerate(book,1):
        w=words(p)
        nums=[r for r in w if decimal.match(r[4]) and 12<float(r[4])<59]
        if len(nums)>=2 and (any(r[4].lower()in('longitude','long','long_x')for r in w)or len([v for v in nums if len(v[4])>=7])>=2):
            yield j,w,nums
def ser(v):return ' '.join(str(x[4])for x in v)
def rules(p):
    return [tuple(a['rect'])for a in p.get_drawings() if a['rect'].width<1.5 and a['rect'].height>1]
def borders(rr,v):
    y=(v[1]+v[3])/2
    return sorted(set(round(x,2) for x,y0,x1,y1 in rr if y0<y<y1))
skip=['I257','I263','M117','M226','M276','M500']
def grid(p,q):
    x=q[0]
    rr=rules(p)
    bv=borders(rr,x)
    if bv:return bv
    rs=collections.defaultdict(list)
    for a in p.get_drawings():
        f=a['rect']
        if f.height<2 and f.width>10 and x[1]-80<f.y0<x[1]+1:rs[round(f.y0,2)].append(f)
    if not rs:return []
    h=max(rs,key=lambda h:(len(rs[h]),h))
    vv=sorted(rs[h],key=lambda u:u.x0)
    return [round(vv[0].x0,1)]+[round((v1.x1+v2.x0)/2,1)for v1,v2 in zip(vv,vv[1:])]+[round(vv[-1].x1,1)]

def cx(q):return (q[0]+q[2])/2
def cy(q):return (q[1]+q[3])/2
def groups(k,p,w,q):
    from bisect import bisect_right
    g=grid(p,q)
    for col,bv in ([('L',g[:7]),('R',g[8:])] if k=='M466' else [('',g)]):
        cols=lambda t:bisect_right(bv,cx(t))-1
        n=len(bv)-1
        pts=[v for v in q if len(v[4])>=6 and 0<=cols(v)<n]
        pts.sort(key=lambda t:(round(cy(t),1),cx(t)))
        x=min(map(cols,pts))
        assert all(cols(t)in (x,x+1) for t in pts),k
        east,north=([t for t in pts if cols(t)==a]for a in (x,x+1))
        assert len(east)==len(north)and all(abs(cy(a)-cy(b))<2 for a,b in zip(east,north)),k
        rr=rules(p)
        def data(v):
            top=cy(v)
            edges=[(a,b)for xx,a,_,b in rr if a<top<b and bv[0]-.1<=xx<bv[-1]+.1]
            if edges:
                low,high=collections.Counter(edges).most_common(1)[0][0]
                return [t for t in w if low<cy(t)<high and 0<=cols(t)<n]
            return [t for t in w if abs(cy(t)-top)<2 and 0<=cols(t)<n]
        for idx,(v,b) in enumerate(zip(east,north),1):
            z=data(v)
            if k=='I442':
                add={6:13,8:22,9:13,14:13}.get(idx,0)
            elif k[0]=='I' and k!='I446':
                add=21 if (k,idx)==('I328',5) else 10.5 if idx==len(east) or cy(east[idx])-cy(v)>16 else 0
            elif (k=='M163' and idx in (3,4))or(k=='M475' and idx in (20,25,27,32)):
                add=10.5
            else:add=0
            z+=[t for t in w if t not in z and 2<=cy(t)-cy(v)<=add and 0<=cols(t)<n and not (k=='I442' and t[4] in ('A','B','C'))]
            fields=[ser([t for t in z if cols(t)==j])for j in range(n)]
            yield k+col+'-'+str(idx),x,fields,cy(v),v,z,bv

# Map numbers are PDF pages. Blank material cells do not inherit a neighbour.
subjects={44:'Phosphate',83:'Bauxite',109:'Gypsum and anhydrite',148:'Kaolin',
    150:'Kaolinitic clay',**dict.fromkeys([171,173,175,180,181,182,183,184,185],'Clay'),
    207:'Barite',218:'Bentonite',230:'Diatomite',244:'Dolomite',245:'Dolomite',
    252:'Feldspar and nepheline syenite',271:'Fluorite',280:'Garnet',288:'Graphite',
    305:'Kyanite',328:'Magnesite',361:'Pyrite',378:'Scoria and pozzolan',423:'Talc',
    430:'Pyrophyllite',442:'Titanium',446:'Placer titanium',461:'Wollastonite',
    475:'Zeolite',484:'Olivine and peridot'}
metal={466:'Chromium',497:'Iron',498:'Iron',502:'Iron formation',507:'Ironstone',531:'Thorium'}
status={44:7,83:8,109:7,148:6,150:6,171:7,218:6,230:6,252:5,280:7,288:8,305:6,484:6}

def saudi(pages):
    import fitz,yearbook
    out=[]
    for vol,file in [('I','industrial.pdf'),('M','metal.pdf')]:
        with fitz.open(cache/file)as book:
            for j,w,q in scan(book):
                k=vol+str(j)
                if k in skip:continue
                p=book[j-1]
                pairs=list(groups(k,p,w,q))
                pages.append(dict(key=k,file=file,page=j,pairs=len(pairs),words=len(w),
                            beyond=len(outside(p,w)),text_sha256=fingerprint(w)))
                for key,x,b,y,v,z,_ in pairs:
                    a=2 if k in ('I207','I271','I461') else 1
                    row=int(key.split('-')[1])
                    subject=(subjects[j] if vol=='I'else metal.get(j,''))
                    field=b[3] if k=='I442' or (vol=='M' and x==4)else ''
                    lon,lat=b[x:x+2]
                    if k in ('M531','I446'):lat,lon=lon,lat
                    state=b[status[j]]if vol=='I' and j in status else ''
                    if k=='I280':
                        assert state.startswith('Occurrence ')
                        state='Occurrence'
                    assert b[a] and (field or subject) and decimal.fullmatch(lon) and decimal.fullmatch(lat)
                    out.append(dict(key=key,code='SA',source=k,row=row,y_pt=f'{y:.2f}',mods=b[0],
                        old_id=b[1] if a==2 else '',name=b[a],alias=b[a+1] if x>a+1 else '',
                        field=field,subject=subject,status=state,lon=lon,lat=lat,
                        clipped=len(outside(p,z)),row_sha256=fingerprint(z)))
    world=ref('country-coverage')
    label=next(r['source_label'] for r in world if r['code']=='SA')
    _,_,detail=yearbook.spatial([[float(t['lon']),float(t['lat']),t['name'],label,'','','',t['key']] for t in out],world)
    errors={t['id']:t['reason']+' '+t['units']for t in detail}
    for t in out:
        k=t['key']
        hold=errors.get(k,'').strip()
        if k in ('I442-7','I442-8'):hold='Shared cells in the Wadi Hayyan pair'
        t.update(hold=hold,site=''if hold else 'NIL-'+k)
    table('mods',out)
    print('Saudi',len(out),len(errors),collections.Counter(r['hold']for r in out if r['hold']))

def unplaced():
    # Names in the same tables without a decimal pair. No imputation from neighbours.
    rows=[
        ('M108','11','Masarah','','Gold',''),
        ('M108','11','Mansourah','','Gold',''),
        ('M108','12','Umm Selam','','Gold',''),
        ('M108','12','Amana','','Gold',''),
        ('M301','6','Mahawiyah','0048','Undetermined',''),
        ('I446','1','Al Khuraybah','','Beach placer and sabkha','28°04′53″ N 33°08′12″ E')]
    table('missing',[dict(key='U'+str(i),source=k,after=n,name=name,mods=mid,material=t,position=p,
              hold='Printed longitude west of Saudi Arabia'if p else 'No coordinate pair')for i,(k,n,name,mid,t,p)in enumerate(rows,1)])

def nearby(core):
    from pyproj import Geod
    geod=Geod(ellps='WGS84')
    refs=[('Baseline',r[7],r[2],r[0],r[1])for r in core if 33<=r[0]<=57 and 15<=r[1]<=34]
    for source,kind in [('Nile-names','GeoNames'),('Hijaz-workings','Hijaz')]:
        refs.extend((kind,v['key'],v['name'],float(v['lon']),float(v['lat']))for v in ref(source)
            if v.get('code','SA')=='SA' and v['lon'] and v['lat'] and not v['hold'])
    out=[]
    for t in read('mods'):
        if not t['site']:continue
        lon,lat=float(t['lon']),float(t['lat'])
        for kind,key,name,x,y in refs:
            if abs(x-lon)>.02 or abs(y-lat)>.02:continue
            metres=geod.inv(lon,lat,x,y)[2]
            if metres<=1000:
                out.append(dict(pair=t['key'],kind=kind,record=key,name=name,m=f'{metres:.2f}'))
    table('near',out)

def rights():
    from datetime import datetime
    tr=dict(zip('大理石 白雲石 矽砂 蛇紋石 滑石礦 天然氣 石油礦 瓷土礦 石棉礦 寶石礦 水晶礦 火粘土 石灰石 硫磺礦 金礦 銀礦 銅礦 雲母礦'.split(),
        'marble|dolomite|silica sand|serpentinite|talc|natural gas|petroleum|china clay|asbestos|gemstones|rock crystal|fireclay|limestone|sulfur|gold|silver|copper|mica'.split('|')))
    raw=(cache/'tw.csv').read_bytes().splitlines(keepends=True)
    reader=csv.reader(io.StringIO(b''.join(raw).decode('utf-8-sig'),newline=''))
    header=next(reader)
    assert len(header)==12 and header[5]=='礦區所在地'
    meta=json.loads((cache/'tw.json').read_bytes())['result']
    assert meta['title']=='現存礦業權清冊'
    item,=meta['distribution']
    assert item['resourceDownloadUrl']==(cache/'tw.csv.url').read_text('utf8').strip()
    rows=[]
    previous=reader.line_num
    for i,r in enumerate(reader,1):
        start_line=previous+1
        end_line=reader.line_num
        record=b''.join(raw[previous:end_line])
        previous=end_line
        assert len(r)==12 and i==int(r[0])
        terms=r[6].split()
        start,end,date=[datetime.strptime(v,'%Y%m%d').date().isoformat()for v in r[9:]]
        assert date=='2025-03-05' and start<=end
        rows.append(dict(key='R'+str(i),district=r[1],licence=r[2],name=r[4],place=' / '.join(r[5].splitlines()),original=r[6],
                    materials=', '.join(tr[t]for t in terms),kind='Oil and gas' if '天然氣'in terms else 'Solid minerals',
                    district_ha=r[7],land_ha=r[8],start=start,end=end,date=date,flag='Ends before list date' if end<date else '',
                    line_start=start_line,line_end=end_line,line_sha256=sha(record)))
    assert item['resourceAmount']==len(rows)==112
    assert previous==len(raw)==124 and sum(t['line_start']!=t['line_end']for t in rows)==11
    table('rights',rows)

def inclusions(pages):
    import fitz
    with fitz.open(cache/'tai.pdf')as doc:
        for j,p in enumerate(doc,1):
            w=words(p)
            pages.append(dict(key='T'+str(j),file='tai.pdf',page=j,pairs='',words=len(w),
                         beyond=len(outside(p,w)),text_sha256=fingerprint(w)))
        text=' '.join(doc[3].get_text().split()).replace('Ž . ','')
        text=text[text.index('Penshan'):text.index('F.I.sfluid')]
        fields='sample host elevation_m type origin th_C th_n th_avg_C salt_wt_NaCl_eq salt_n star salt_avg_wt'.split()
        pattern=r'(\d{3}) ([HI]-Qtz) (\d+) ([I]+[abc]) ([PS]) (\d+–\d+) (\d+) (\d+) ([\d.]+–[\d.]+) (\d+) (\) )?([\d.]+)'
        out=[]
        for i,m in enumerate(re.finditer(pattern,text),1):
            h=dict(zip(fields,m.groups()))
            name='Penshan'if i<14 else 'Hsumei'if i<18 else '1st Changien'if i<21 else '3rd Changien'if i<24 else 'Buffalo'
            assert (h.pop('star') is not None)==h['type'].startswith('III')
            method='Final halite melting'if h['type'].startswith('III')else 'Ice melting'
            out.append(dict(key='T'+str(i),source='T4',table_row=i,body=name,**h,method=method,
                hold_range='Reversed in print'if i==21 else '',text_sha256=sha(m[0].encode())))
        assert ' '.join(re.sub(pattern,'',text).split())=='Penshan Hsumei 1st Changien 3rd Changien Buffalo'
        table('thermal',out)
        # Table 3. Read left column of the page at six sample headers and six gas baselines.
        w=words(doc[8])
        def band(y):return sorted([t for t in w if 85<t[0]<260 and abs(t[1]-y)<1],key=cx)
        head=band(72)
        assert ser(head)=='209 139 132 174 202 160'
        gas=[]
        for i,name in enumerate(['H2O','CO2','N2','CH4','Ar','SO2']):
            cells=band(100+i*10)
            assert len(cells)==6
            for j,(v,t) in enumerate(zip(head,cells),1):
                assert abs(cx(v)-cx(t))<12
                raw=t[4]
                mode='Detected only' if raw=='de.'else ('Below detection' if name=='Ar' else 'Dash') if raw=='–' else 'Numeric'
                gas.append(dict(key='B'+v[4]+'-'+name,source='T9',column=j,sample=v[4],gas=name,
                 raw=raw,mol_pct=raw if mode=='Numeric'else '',mode=mode,x_pt=f'{t[0]:.2f}',y_pt=f'{t[1]:.2f}'))
        table('bulk',gas)
        # Hand reading, not OCR. The hash binds the figure, not the interpretation.
        xref,=[v[0] for v in doc[8].get_images() if v[2:4]==(4299,3606)]
        img=sha(doc.xref_stream_raw(xref))
        fig=[('Total','5–70','509312'),('SO₂','64','1088'),('SO','48','784'),('CO₂','44','1488'),
             ('H₂S','34',''),('S or O₂','32','125'),('N₂ or CO','28','568'),('N₂O','18','387072')]
        table('peaks',[dict(key='F'+str(i),source='T9',figure=4,sample=201,trace=i,label=l,m_z=mz,
                imax_counts=n,image_sha256=img) for i,(l,mz,n) in enumerate(fig,1)])

def events():
    rows=[
    ('Penshan','Silicification','Ore in altered zones','Sequence','160 §3 opening paragraph','Fissure fill, stockworks and disseminations postdate alteration.'),
    ('Penshan','Igneous quartz','Hydrothermal quartz','Overgrowth','160 §3.2 first paragraph','Some phenocrysts carry later quartz. This observation does not order all fluid groups.'),
    ('Penshan','Cavity quartz','Pyrite','Association','160 opening and §3.2','Quartz can enclose pyrite. This gives no district-wide order for the two minerals.'),
    ('Penshan','Ore stage','Shallow barite veinlets','Late stage','160 opening paragraph','Gold also occurs with late barite. Gold alone cannot identify a stage.'),
    ('Changjen and Buffalo','Silicified breccia','Ore in cavities and fractures','Inferred sequence','161 opening paragraph','The authors infer later ore from the spaces it fills.'),
    ('Changjen and Buffalo','Hydrothermal quartz','Sulfides','Suggested overlap','161 §4.2 opening paragraph','Quartz may postdate leaching. Much of it may overlap sulfide deposition. Some quartz encloses enargite.'),
    ('Buffalo · 164','Porous residual silica','Quartz cement','Texture','161 §4.2 last paragraph and 162 first column','The five tabulated groups share this sample. The host texture establishes no order among them.'),
    ('Changjen and Buffalo','Ore stage','Shallow barite deposition','Late stage','161 opening paragraph','The study also describes local gold grades in the late barite stage.')]
    table('events',[dict(key='E'+str(i),body=b,first=a,other=c,basis=d,locator=l,reading=r,source=('T6'if l.startswith('160')else 'T7'))for i,(b,a,c,d,l,r)in enumerate(rows,1)])

def build(original=False,core=None):
    if original:
        files()
        pages=[]
        saudi(pages)
        rights()
        inclusions(pages)
        table('pages',pages)
        if core is None:
            import kian
            core=kian.core()
        nearby(core)
    events()
    unplaced()
    data={k:read(k)for k in 'mods missing near rights thermal bulk peaks events pages sources'.split()}
    print({k:len(v)for k,v in data.items()})
    mods=data['mods']
    sites={v['key']for v in mods if v['site']}
    assert len(sites)==1946 and len(mods)==len({v['key']for v in mods})==1949
    assert len({(r['lon'],r['lat'])for r in mods if r['site']})==1822
    assert len({(float(r['lon']),float(r['lat']))for r in mods if r['site']})==1812
    assert sum(r['clipped']!='0'for r in mods)==148
    assert sum(r['status']in ('Mine','Quarry','Abandoned quarry')for r in mods if r['site'])==9
    assert len(data['near'])==43 and all(t['pair']in sites and 0<=float(t['m'])<=1000 for t in data['near'])
    assert len({v['district']for v in data['rights']})==112 and sum(bool(v['flag'])for v in data['rights'])==17
    pop=data['thermal']
    assert len({r['sample']for r in pop})==21
    assert [sum(int(r[k])for r in pop)for k in ('th_n','salt_n')]==[706,672]
    assert len(pop)==29 and pop[20]['salt_wt_NaCl_eq']=='12–4.3'
    for q in pop:
        for field,avg in [('th_C','th_avg_C'),('salt_wt_NaCl_eq','salt_avg_wt')]:
            a,b=map(float,q[field].split('–'))
            assert (a<=float(q[avg])<=b)==(not q['hold_range']or field=='th_C'),q
    for sample in ('209','139','132','174','202','160'):
        cells=[r for r in data['bulk']if r['sample']==sample]
        assert len(cells)==6 and len(set(c['gas']for c in cells))==6
        assert sum(bool(c['mol_pct'])for c in cells)==4
        assert abs(sum(float(c['mol_pct']or 0)for c in cells)-100)<.01
        assert any(t['sample']==sample for t in pop)
    for k in ('mods','thermal','rights','pages'):
        for r in data[k]:
            for field in list(r):
                if field.endswith('sha256'):del r[field]
    put('.json',(json.dumps(data,ensure_ascii=False,separators=(',',':'))+'\n').encode())


def second_pass():
    """Independent text engine. Preserve page and token multiplicity, including clipped rows."""
    import subprocess,fitz
    raw=(cache/'tw.csv').read_bytes().splitlines(keepends=True)
    cursor=1
    for t in read('rights'):
        a,b=int(t['line_start'])-1,int(t['line_end'])
        assert a==cursor
        cursor=b
        record=b''.join(raw[a:b])
        assert sha(record)==t['line_sha256']
        r,=csv.reader(io.StringIO(record.decode(),newline=''))
        assert (r[0],r[1],r[2],r[4],r[5].replace('\r\n',' / '),r[6])==(t['key'][1:],t['district'],t['licence'],t['name'],t['place'],t['original'])
        assert r[7:]==[t['district_ha'],t['land_ha']]+[t[k].replace('-','')for k in ['start','end','date']]
    assert cursor==len(raw)
    total=0
    mods=read('mods')
    for name in ['industrial.pdf','metal.pdf']:
        selected=[t for t in read('pages')if t['file']==name]
        with fitz.open(cache/name) as doc,fitz.open()as enlarged:
            for r in selected:
                j=int(r['page'])-1
                enlarged.insert_pdf(doc,from_page=j,to_page=j)
                enlarged[-1].set_mediabox(fitz.Rect(-250,-550,1150,1100))
            b=enlarged.tobytes()
        from xml.etree import ElementTree as ET
        bbox=ET.fromstring(subprocess.run(['pdftotext','-bbox','-q','-','-'],input=b,capture_output=True,check=True).stdout)
        for page,r in zip(bbox.iterfind('.//{*}page'),selected,strict=True):
            tok=collections.defaultdict(list)
            for v in page.iterfind('.//{*}word'):tok[v.text].append((float(v.get('xMin')),float(v.get('yMin'))))
            for t in mods:
                if t['source']!=r['key']:continue
                a,right=t['lon'],t['lat']
                if t['source']in ('I446','M531'):a,right=right,a
                assert any(x<u and abs(y-z)<2 for x,y in tok[a]for u,z in tok[right]),t['key']
        pages=subprocess.run(['pdftotext','-enc','UTF-8','-q','-raw','-','-'],input=b,capture_output=True,check=True).stdout.decode().split('\f')
        assert len(pages)==len(selected)+1
        for r,s in zip(selected,pages):
            tokens=collections.Counter(re.findall(r'\d{2}\.\d{3,}',s))
            wanted=collections.Counter(t[a]for t in mods if t['source']==r['key']for a in ('lat','lon'))
            assert not wanted-tokens,r['key']
            total+=sum((wanted&tokens).values())
    print('Poppler coordinate tokens',total)
    assert total==len(mods)*2

def verify(data,rows,manifest,original):
    build(original,data['rows'])
    assert manifest['shield_audits']=={p.name:sha(p.read_bytes())for p in root.glob('Vugg-Shield*')if p.suffix in ('.json','.csv')}
    assert all(t['record']in rows for t in read('near')if t['kind']=='Baseline')
    assert all(k in rows for k in ('IPP-TWN033','10069689','10142213'))

if __name__=='__main__':
    assert '--write'not in sys.argv or '--sources'in sys.argv
    build('--sources'in sys.argv)
    if '--second'in sys.argv:second_pass()
