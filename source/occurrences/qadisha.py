"""Lebanon quarry annex and Qadisha calcite–water record."""
from pathlib import Path
from collections import Counter,defaultdict
import json,io,math,zipfile,sys,csv,re
from disc import root,ref,sha
from lampang import pack
d=Path('atlas36/cross55')
read=lambda s:ref('Qadisha-'+s)
norm=lambda s:' '.join(s.split())
def put(s,raw):
    p=root/('Vugg-Qadisha'+s)
    if '--write' in sys.argv:p.write_bytes(raw)
    assert p.read_bytes()==raw,p
def table(k,rows):
    io1=io.StringIO()
    w=csv.DictWriter(io1,fieldnames=rows[0],lineterminator='\n')
    w.writeheader();w.writerows(rows)
    put('-'+k+'.csv',io1.getvalue().encode())

def sources():
    import fitz
    files=[];pages=[]
    for f in 'memo.pdf memo2.pdf cad.zip cad.xlsx adm.json quarry.json yr.pdf lbnf.pdf q1.txt q2.txt noaa.html'.split():
        raw=(d/f).read_bytes()
        url=(d/(f+'.url')).read_text('utf8').strip()
        files.append(dict(key=f,url=url,bytes=len(raw),sha256=sha(raw)))
        if not f.endswith('.pdf'):continue
        with fitz.open(d/f)as doc:
            for p in doc:
                pix=f in ('memo.pdf','memo2.pdf')
                payload=p.get_pixmap(colorspace=fitz.csGRAY).samples if pix else norm(p.get_text()).encode()
                pages.append(dict(file=f,pdf=p.number+1,method='gray-72dpi'if pix else 'text',pymupdf=fitz.VersionBind,sha256=sha(payload)))
    table('sources',files);table('pages',pages)

def annex():
    import fitz,bisect,unicodedata
    with fitz.open(d/'memo.pdf')as doc:
        for n in range(3,39):
            p=doc[n-1]
            rects=[i[1]for draw in p.get_drawings() for i in draw['items'] if i[0]=='re']
            cols=sorted(set(round(r.x1,1)for r in rects if r.height>55 and r.width<1.2))
            lines=sorted(set(round(r.y1,1)for r in rects if r.width>450 and r.height<1.1))
            assert len(cols)==9,(n,cols)
            glyphs=[(c,s['font'])for b in p.get_text("rawdict")['blocks'] for l in b.get("lines",[])for s in l['spans'] for c in s['chars']]
            cnt=0
            for y,y2 in zip(lines,lines[1:]):
                row=['']*8
                bold=set()
                for c,f in glyphs:
                    x0,y0,x1,y1=c['bbox']
                    if y<(y0+y1)/2<y2:
                        j=bisect.bisect(cols,(x0+x1)/2)-1
                        if 0<=j<8:
                            row[j]+=c['c']
                            if f.endswith('F3') and c['c'].strip():bold.add(j)
                row=[unicodedata.normalize('NFKC',norm(s))for s in row]
                if not row[0].isdigit():continue
                cnt+=1
                yield n,cnt,y,row,tuple(sorted(bold))

def land(n):return next((title for stop,title in [(18,'Register'),(21,'Public'),(24,'Partly public'),(25,'Partly public, rest unknown'),(27,'Some sites unidentified'),(28,'Unknown'),(38,'Private')]if n<=stop))
def survey():
    raw=[]
    for p,i,y,r,b in annex():
        assert (5 in b)==(not r[3])
        a=dict(key=f'{p}-{i:02}',pdf=p,row=i,top_pt=y,tenure=land(p),bold_name=int(5 in b))
        a.update(zip('code province district parcel area label material volume'.split(),r))
        raw.append(a)
    table('lines',raw)
    groups()
def number(s):
    if s in ('','-','NA'):return None
    assert re.fullmatch(r'[0-9,]+',s)
    return int(s.replace(',',''))
def summary(t,g,k):
    x=[number(i[k])for i in g]
    n=sum(v is None for v in x)
    total=sum(v for v in x if v is not None)
    value=number(t[k])
    state='no subtotal'if value is None else 'conflict'if total!=value else 'partial sum agrees'if n else 'agrees'
    return {k+'_missing':n,k+'_sum':total if n<len(x)else'',k+'_check':state}
material={'متعدد':'Multiple','مقلع بحص':'Gravel','حجر زيني':'Decorative stone','مرملة':'Sand pit','حجر جيري':'Limestone',
          'الحجر الجيري':'Limestone','مقلع صخر':'Rock quarry','Average':'Average · unclear','Gravel':'Gravel'}
def groups():
    lines=read('lines')
    a=[r for r in lines if r['tenure']=='Register']
    b=defaultdict(list)
    for t in lines[len(a):]:b[t['code']].append(t)
    assert set(b)=={t['code'] for t in a}and len(b)==len(a)==788
    assert {k for k in b if len(b[k])>1}=={'411','412','413','414'}
    parcels=[];totals=[];batch=[];changes=[]
    for t in a:
        for other in b[t['code']]:
            for k in 'province district parcel area label material volume'.split():
                if t[k]!=other[k]:changes.append([t['code'],k,t[k],other[k]])
        if t['parcel']:
            batch.append(t)
            continue
        assert len({q['label']for q in batch})==1 and int(batch[-1]['code'])+1==int(t['code'])
        places=sorted(set(q['district']for q in batch))
        assert (len(places)>1)==(t['code']=='903')
        for q in batch:
            parcels.append(dict(key=q['code'],group=t['code'],ref=q['key'],district=q['district'],parcel=q['parcel'],
                name=q['label'],kind=material[q['material']],area_m2=q['area'],volume_m3=q['volume'],
                tenure=' / '.join(v['tenure']for v in b[q['code']]),repeats=' '.join(v['key']for v in b[q['code']])))
        totals.append(dict(key=t['code'],ref=t['key'],province=t['province'],district=t['district'],label=t['label'],name=batch[0]['label'],
            kind=material[t['material']],member_types=' / '.join(sorted(set(material[v['material']]for v in batch))),members=len(batch),
            area_m2=t['area'],volume_m3=t['volume'],**summary(t,batch,'area'),**summary(t,batch,'volume'),
            tenure=' / '.join(v['tenure']for v in b[t['code']]),repeats=' '.join(v['key']for v in b[t['code']])))
        batch=[]
    assert not batch and len(changes)==1 and changes[0][:2]==['1646','label']
    table('parcels',parcels);table('groups',totals)

# Reviewed locality candidates by first group, province, district, cadastre.
# One label with a district disagreement gets separate reviews for the two groups.
candidates="""13 2130
48 2240
56 2242
86 2227
90 2353
97 2359
101 2316
113 2316 Touitieh is the place component of a longer label.
122 2354
153 2357
184 8105
237 8171
295 8128
600 8183 Check Cheibeh against Chaaibeh. Arabic boundary label includes mountain.
620 8121
628 8174
632 8112
644 8122
705 8206
751 8205
772 3180
895 - Baasir in Aley conflicts with the Chouf district of Baassir.
903 - Four parcel rows say Aley and three say Chouf. The subtotal says Chouf.
909 3324 Baasir is the place component. Ka’kur is unresolved.
915 3330 Arabic label matches Dahr el Mghara.
917 3320
957 3415
1088 3573
1220 3572
1233 3571
1240 - Kfar Dibiane and Mchaa Kfar Dibiane are distinct boundary records.
1266 3657
1304 3616
1316 3658
1318 3694
1323 3674
1423 4105
1436 4122
1439 4215 Berguess is the place component. Khamees is unresolved.
1441 4215
1450 4448
1452 4446
1454 4406
1456 4410
1471 4305
1496 4322
1498 71162
1515 7147
1539 7137
1583 7134
1646 - Badbhoun in El Koura differs from the printed Batroun district. Operator name alone is insufficient.
1649 5110 Chekka is the place component. The label includes more than one company.
1655 5110 Chekka is the place component of the Holcim label.
1779 - No unambiguous Al Hawakeer boundary found in the named district.
1788 5441 District printed as Danniyeh. The boundary layer combines Minieh and Danniyeh.
1810 5320
1812 5642
1823 6270
1848 6257 Compare Al Sarirah with Srayri in Jezzine.
1857 6276
1888 - Khallet Khazem and Mazraat Khallet Khazen have different final consonants in Arabic too.
1892 6265
1910 6312
1916 6355
1920 6319
1924 6317
1928 6321"""


def geodata():
    import openpyxl,shapely as sh,pyproj,fitz
    with zipfile.ZipFile(d/'cad.zip')as z:features=json.loads(z.read('lbn_admin3.geojson'))['features']
    book=openpyxl.load_workbook(d/'cad.xlsx',read_only=True)
    it=book['lbn_admin3'].values
    headers=next(it)
    rows={t[0]:dict(zip(headers,t))for t in it}
    book.close()
    polys={};meta={}
    for i,f in enumerate(features,1):
        a=f['properties'];k=a['adm3_pcode']
        assert k not in meta and all(rows[k][v]==a[v]for v in ['adm3_name','adm3_name1','adm2_pcode','adm1_pcode'])
        polys[k]=sh.from_geojson(json.dumps(f['geometry']))
        assert polys[k].is_valid
        meta[k]=dict(key=k.replace('.','-'),pcode=k,name=a['adm3_name'],arabic=a['adm3_name1'],district=a['adm2_name'],
            district_ar=a['adm2_name1'],province=a['adm1_name'],feature=i,geometry_sha256=sha(pack(f['geometry']).encode()))
    assert len(polys)==len(rows)==1609
    def code(v):
        return 'LBN.%03d.%03d.%03d'%(int(v[0]),int(v[1]),int(v[2:])) if v!='-'else''
    groups=read('groups')
    lookup={t['key']:t for t in groups}
    loc={}
    for line in candidates.splitlines():
        first,v,*note=line.split()
        t=lookup[first];k=code(v)
        if k:
            assert t['district']==meta[k]['district_ar']or t['district']=='الضنية',(t,k)
        loc[t['name'],t['district']]=(k,' '.join(note))
    review=[]
    assert len(loc)==67
    for t in groups:
        k,note=loc[t['name'],t['district']]
        review.append(dict(key=t['key'],name=t['name'],pcode=k,decision='district only'if not k else'place candidate',reason=note))
    table('places',review)
    marked=sorted({t['pcode'] for t in review if t['pcode']})
    # Preserve all rings. The globe uses a label within the largest part of a zone.
    def inside(g):
        ring=max(sh.get_parts(g),key=lambda x:x.area)
        return ring.representative_point()
    project=pyproj.Transformer.from_crs(4326,32636,always_xy=True)
    def simpl(g):
        paths=[]
        g=sh.transform(g,project.transform,interleaved=False).simplify(18,preserve_topology=True)
        g=sh.transform(g,pyproj.Transformer.from_crs(32636,4326,always_xy=True).transform,interleaved=False)
        for poly in sh.get_parts(g):
            for ring in sh.get_rings(poly):
                paths.append([[round(x,6),round(y,6)]for x,y in ring.coords])
        return pack(paths)
    zones=[]
    for n,k in enumerate(marked,1):
        g=polys[k];xy=inside(g)
        assert g.contains(xy)
        ids=[t['key']for t in review if t['pcode']==k]
        zones.append(dict(meta[k],site='QDZ-'+k[4:].replace('.',''),groups=' '.join(ids),shape=simpl(g),
            lat=round(xy.y,7),lon=round(xy.x,7)))
    table('zones',zones)
    def at(x,y):
        p=sh.Point(x,y)
        return ' '.join(k for k,g in polys.items()if g.covers(p))
    gaz=[]
    for t in ref('Cairn-names'):
        if t['code']=='LB':
            k=at(float(t['lon']),float(t['lat']))
            gaz.append(dict(key=t['key'],name=t['name'],prior=t['prior'],pcode=k,district=meta[k]['district'],zone=meta[k]['name'],
                groups=' '.join(v['key']for v in review if v['pcode']==k)))
    table('names',gaz)
    # Two AUB services expose the same file. Check the prior source hashes before comparing.
    raw=(d/'quarry.json').read_bytes()
    assert [t['sha256']for t in ref('Drin-sources')if t['file']in ('nabgeo.json','naba.json')]==[sha(raw)]*2
    old={t['key']:t for t in ref('Drin-sites')}
    geod=pyproj.Geod(ellps='WGS84')
    area=lambda g:abs(geod.geometry_area_perimeter(sh.orient_polygons(g))[0])
    parcels=read('parcels')
    matches=[];shares=[]
    shapes={}
    for f in json.loads(raw)['features']:
        v=f['properties'];key='DRQ-'+str(v['OBJECTID'])
        vol=number(v['QuarryVolume'])
        t,=[p for p in parcels if number(p['volume_m3'])==vol]
        assert t['kind']=='Gravel'and v['SiteClassification'].startswith('Gravel')
        k=loc[lookup[t['group']]['name'],t['district']][0]
        assert k in marked
        g=sh.from_geojson(json.dumps(f['geometry']))
        shapes[key]=g
        size=area(g)
        assert round(size)==int(old[key]['area_m2'])
        compare=[]
        for j in polys:
            if g.intersects(polys[j]):
                x=area(g.intersection(polys[j]))
                if x>.01:
                    compare.append((x,j))
                    shares.append(dict(source=key,pcode=j,name=meta[j]['name'],area_m2=round(x,2),percent=round(x/size*100,4)))
        assert max(compare)[1]==k
        parcel=number(t['area_m2'])
        matches.append(dict(key=key,object_id=v['OBJECTID'],name=v['QuarryName'],class_raw=v['SiteClassification'],
            volume_m3=vol,parcel=t['key'],group=t['group'],parcel_m2=parcel,polygon_m2=round(size,1),
            pcode=k,percent=round(max(compare)[0]/size*100,3),area_ratio=round(size/parcel,6),
            geometry_sha256=sha(pack(f['geometry']).encode())))
    left,right=shapes['DRQ-2'],shapes['DRQ-3']
    assert left.touches(right)
    shared=left.intersection(right)
    assert len(sh.get_parts(shared))==2 and round(geod.geometry_length(shared),2)==1138.05
    assert [(r['parcel'],next(p['parcel']for p in parcels if p['key']==r['parcel']))for r in matches if r['group']=='1450']==[('1449','23'),('1448','22')]
    table('matches',matches);table('shares',shares)
    # Independent check of the five yearbook lines. No personal facility ID is created.
    refs={'LBN0026':('5143','Assia'),'LBN0027':('5316','Bnehrane'),'LBN0023':('-','Beqaa'),
        'LBN0025':('3212','Kafarchima'),'LBN0021':('3126','Kahaleh')}
    with fitz.open(d/'yr.pdf')as doc:s=norm(doc[5].get_text())
    year=[]
    for v in ref('Yearbook'):
        if v['code']!='LB':continue
        k=v['facility'];pc,place=refs[k];pc=code(pc)
        assert place in s and place in v['place']and v['operator']in s and not v['site']
        note={'LBN0021':'Yearbook says Baabda. Kahhaleh is in Aley in the boundary edition.',
          'LBN0023':'Only the governorate is supplied. No individual location.',
          'LBN0027':'Bnehran is a place candidate. Chira Stone Mountain has no identified parcel.'}.get(k,'Place only. No named group or operator match.')
        assert pc not in marked
        year.append(dict(key=k,operator=v['operator'],name=v['name'],place=v['place'],commodity=v['commodity'],form=v['form'],
           pdf=6,entry=v['entry'],pcode=pc,zone=meta[pc]['name']if pc else'',district=meta[pc]['district']if pc else'',note=note))
    table('facilities',year)
    # Area-level cave coordinates from the manuscript. 4 decimal digits in both archives.
    lon=36+2/60+11/3600;lat=34+14/60+38/3600
    k=at(lon,lat)
    assert k=='LBN.005.002.002'
    table('cave',[dict(key='Qad',site='QDZ-CAVE',lat=f'{lat:.8f}',lon=f'{lon:.8f}',alt_m=1720,pcode=k,
        zone=meta[k]['name'],district=meta[k]['district'],archive_m=round(geod.inv(lon,lat,36.0364,34.2439)[2],2))])


def lab():
    import fitz
    from decimal import Decimal as D
    with fitz.open(d/'lbnf.pdf')as doc:
        text=[norm(p.get_text())for p in doc]
        def block(n):
            rows=defaultdict(list)
            for x,y,_,_,s,*_ in doc[n-1].get_text('words'):
                if 140<y<392:rows[round(y,1)].append((x,s))
            return [(y,[s for _,s in sorted(a)])for y,a in sorted(rows.items())]
        left,right=block(27),block(28)
    assert len(left)==len(right)==20
    assert "34°14'38" in text[5] and "36°02'11"in text[5]and '1720 m'in text[5]
    assert 'Picarro L2130i'in text[6]and 'hydraulically crushed'in text[6]
    tracks=[];ages=[];gaps=[];pending={}
    for i in [1,2]:
        file=f'q{i}.txt'
        raw=(d/file).read_text('utf8')
        assert '10.1017/qua.2023.24'in raw and '34.2439'in raw and '36.0364'in raw
        seg=1
        for line,s in enumerate(raw.splitlines(),1):
            v=s.split('\t')
            if s.startswith('#\tU/Th'):
                pending[i,D(v[2])]=(line,v,sha(s.encode()))
            if s.startswith('#\tEvent; hiatus'):gaps.append(dict(stalagmite=i,depth_mm=v[2],notice=line))
            if not s or s[0]in '#d':continue
            if i==1:v=v[:2]+['','']+v[2:]
            depth,age,plus,minus,thick,oxygen,carbon=v
            if age=='NA':
                assert oxygen==carbon=='NA'
                r=next(a for a in gaps if a['stalagmite']==i and a['depth_mm']==depth)
                r.update(key='D'+str(len([a for a in gaps if 'key'in a])+1),line=line,before=tracks[-1]['key'],age_shallow=tracks[-1]['age_BP'])
                seg+=1
                continue
            assert 'NA' not in (age,oxygen,carbon)
            t=dict(key=f'Q{i}-{line}',stalagmite=i,line=line,segment=seg,depth_mm=depth,age_BP=age,error_plus=plus,error_minus=minus,
                thickness_mm=thick,d18O_VPDB=oxygen,d13C_VPDB=carbon,line_sha256=sha(s.encode()))
            tracks.append(t)
            for a in gaps:
                if a.get('line')==line-1 and i==a['stalagmite']:a.update(after=t['key'],age_deep=age)
    for a,(early,late)in zip(gaps,[(3247,5787),(6108,6408),(5,7016),(7844,8326)],strict=True):
        a.update(author_young=early,author_old=late)
    table('breaks',gaps);table('calcite',tracks)
    for j,((y,v),(z,w))in enumerate(zip(left,right),1):
        assert abs(y-z)<.2 and len(w)==6
        n=1 if j<=10 else 2
        sample=' '.join(v[:-13])
        depth=v[-13]
        line,r,digest=pending[n,D(depth)]
        ratio=D(v[-4])
        factor=''if r[19]=='NA'else str((D(r[19])/ratio).normalize().to_eng_string())
        a=dict(key=f'T{j:02d}',stalagmite=n,row=j,top_pt=y,depth_mm=depth,sample=sample,archived_sample=r[4],used=r[10],
            label_match=int(sample.rstrip('*')==r[4]),age_BP=w[4],error_BP=w[5][1:],archive_BP=r[25],archive_error=r[26],
            age_match=int((w[4],w[5][1:])==(r[25],r[26])),ratio=v[-4],ratio_error=v[-3][1:],archive_ratio=r[19],
            archive_error_ratio=r[20],factor=factor,uncorrected=v[-2],archived_uncorrected=r[7],line=line,line_sha256=digest)
        ages.append(a)
    table('dates',ages)
    # Same table printed twice within the manuscript, with ~ markers in the inline copy.
    def groups_at(n):
        return re.findall(r'Level ([ABE]\*?) ~?([\d.-]+) ([A-Z0-9_a-z]+) (-[\d.]+) (-[\d.]+) ([\d.]+) ([\d.]+) ([\d.]+) ([\d.]+)±([\d.]+)',text[n-1])
    a=groups_at(8)
    assert a==groups_at(29)and len(a)==5
    fluids=[]
    for j,(level,age,id,h,o,vol,mass,water,temp,err) in enumerate(a,1):
        star=level.endswith('*')
        rate=D(vol)/D(mass)
        # Rounded inputs can straddle the stated threshold.
        lo=(D(vol)-D('.005'))/(D(mass)+D('.005'))
        hi=(D(vol)+D('.005'))/(D(mass)-D('.005'))
        state='below'if hi<D('.5')else'above'if lo>D('.5')else'boundary'
        x,y=map(D,age.split('-')if '-'in age else(age,age))
        nearby=[t['key']for t in tracks if t['stalagmite']==2 and 1000*x<=D(t['age_BP'])<=1000*y]
        fluids.append(dict(key=id.replace('_','-'),id=id,level=level,row=j,age_ka=age,d2H=h,d18O=o,volume_ul=vol,
            mass_g=mass,printed_ul_g=water,computed_ul_g=f'{rate:.5f}',min_rounded=f'{lo:.5f}',max_rounded=f'{hi:.5f}',
            check=state,star=int(star),Tfi_C=temp,uncertainty_C=err,d_excess=f'{D(h)-8*D(o):.2f}',age_overlap=' '.join(nearby)))
    table('fluids',fluids)
    assert '-6.5 ‰ and -41.8 ‰'in text[8]
    means=[]
    for label,q in [('above',[t for t in fluids if t['check']=='above']),('unstarred',[t for t in fluids if not t['star']]),
                    ('except-E',fluids[:4]),('all',fluids)]:
        def avg(k):return sum(D(t[k])for t in q)/len(q)
        means.append(dict(key=label,n=len(q),samples=' '.join(t['key']for t in q),d18O=f"{avg('d18O'):.5f}",
            d2H=f"{avg('d2H'):.5f}",matches_printed=int(round(avg('d18O'),1)==D('-6.5')and round(avg('d2H'),1)==D('-41.8'))))
    table('means',means)


def second():
    import subprocess,bisect,unicodedata
    from lxml import etree
    def pop(file,mode,a,b):
        return subprocess.check_output(['pdftotext','-q',mode,'-f',str(a),'-l',str(b),'-enc','UTF-8',str(d/file),'-'])
    doc=etree.fromstring(pop('memo.pdf','-bbox',3,38))
    cols=[62.7,128.3,184.7,223.5,282,436.9,506.4]
    names='code province district parcel area label material volume'.split()
    bypage=defaultdict(list)
    for t in read('lines'):bypage[int(t['pdf'])].append(t)
    for n,p in enumerate(doc.iter('{*}page'),3):
        if n==19:cols=[86.8,139,195.4,234.2,292.7,427.5,485.9]
        words=[((float(v.get('xMin'))+float(v.get('xMax')))*.5,float(v.get('yMin')),v.text)for v in p.iter('{*}word')]
        lines=sorted([y for x,y,w in words if x<cols[0] and w.isdigit()])
        for y,t in zip(lines,bypage[n],strict=True):
            row=[[]for _ in range(8)]
            for x,b,w in sorted(words):
                if abs(b-y)<3:row[bisect.bisect(cols,x)].append(w)
            for k,v in zip(names,row):
                # Arabic words in bbox mode are emitted in visual order.
                value=unicodedata.normalize('NFKC',''.join(v))
                if re.search('[\u0600-\u06ff]',value):
                    value=''.join(reversed(value))
                    if k=='label':
                        # Numeric suffixes can be separate bidirectional runs.
                        assert Counter(value)==Counter(t[k].replace(' ','')),(n,t[k],value)
                        continue
                if n==36 and k=='label'and t['code']=='1646':
                    # Visible cell is clipped. Poppler also reads the two hidden letters.
                    assert t[k]=='Bdeyhoun1 Cimenterie Nationa'and value==t[k].replace(' ','')+'le'
                    continue
                assert value==t[k].replace(' ',''),(n,k,t[k],value)
    for i in (8,29):
        s=re.sub(r'\s+','',pop('lbnf.pdf','-raw',i,i).decode())
        for v in read('fluids'):
            assert ''.join(v[k]for k in ['id','d2H','d18O','volume_ul','mass_g','printed_ul_g','Tfi_C'])+'±'+v['uncertainty_C'] in s
    tables=list(etree.fromstring(pop('lbnf.pdf','-bbox',27,28)).iter('{*}page'))
    for t in read('dates'):
        for i,b in enumerate(tables):
            values=[(float(v.get('xMin')),v.text)for v in b.iter('{*}word')if abs(float(v.get('yMin'))-float(t['top_pt'])-2)<3]
            words=[w for x,w in sorted(values)]
            assert (words[-4]==t['ratio']and words[-13]==t['depth_mm'])if i==0 else(words[-2]==t['age_BP']and words[-1]=='±'+t['error_BP']),t
    print('Poppler passed · 12,640 quarry fields, both inclusion tables and the 20 split-page U–Th rows')

def build(original=False):
    if original:
        sources();survey();geodata();lab()
    else:groups()
    out={k:read(k)for k in 'sources groups parcels places matches shares names facilities cave calcite breaks dates fluids means zones'.split()}
    for k,rows in out.items():
        if k!='shares':assert len({r['key']for r in rows})==len(rows),k
    assert len(read('pages'))==114 and len(read('lines'))==1580 and len(out['sources'])==11
    assert len(out['groups'])==143 and len(out['parcels'])==645
    assert Counter(t['volume_check']for t in out['groups'])=={'agrees':138,'partial sum agrees':5}
    assert sum(number(t['volume_m3'])for t in out['groups'])==177236088
    assert [t['key']for t in out['groups']if t['area_check']=='conflict']==['1515','1649']
    assert len(out['zones'])==58 and len(out['places'])==143
    assert Counter(k for t in out['zones']for k in t['groups'].split())==Counter(t['key']for t in out['places']if t['pcode'])
    assert sum(not t['pcode']for t in out['places'])==6
    assert len(out['matches'])==7 and len(out['shares'])==10
    assert [t['key']for t in out['matches']if abs(float(t['area_ratio'])-1)>.02]==['DRQ-5']
    assert len(out['facilities'])==len(out['names'])==5
    assert len(out['calcite'])==228 and len(out['breaks'])==4 and len(out['dates'])==20
    assert [t['key']for t in out['dates']if t['age_match']=='0'or t['label_match']=='0']==['T16']
    assert len({t['parcel']for t in out['parcels']})==584
    assert sum(int(t['volume_missing'])for t in out['groups'])==26
    assert sum(int(t['area_missing'])for t in out['groups'])==103
    assert not any(t['groups']for t in out['names'])
    assert [t['key']for t in out['dates']if t['used']=='no']==['T10','T16']
    assert Counter(float(t['factor']or 0)for t in out['dates']if t['label_match']=='1')=={0:2,1:1,10:8,1000:1,10000:7}
    assert len(out['fluids'])==5 and [t['key']for t in out['means']if t['matches_printed']=='1']==['except-E']
    # Compact file for the globe. Full paths to the individual cells stay in the CSV.
    out['lines']=[{k:t[k]for k in ('key','code','tenure','label','top_pt')}for t in read('lines')]
    put('.json',(pack(out)+'\n').encode())
    print('Lebanon · 645 parcel entries, 143 groups, 58 candidate zones, 7 links, 5 inclusion extracts and 228 calcite pairs')

def verify(data,records,manifest,original):
    build(original)
    assert {p.name:sha(p.read_bytes())for p in root.glob('Vugg-Qadisha*')if p.suffix in ('.csv','.json')}==manifest['qadisha_audits']

if __name__=='__main__':
    assert '--write'not in sys.argv or '--sources'in sys.argv
    build('--sources'in sys.argv)
    if '--second'in sys.argv:second()
