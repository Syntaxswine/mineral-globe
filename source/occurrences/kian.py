"""GEMDATA audit and independent Kianjavato fluid evidence. Run from source/occurrences."""
import base64,csv,gzip,io,json,math,re,struct,sys,zipfile
from collections import Counter,defaultdict
from pathlib import Path
from disc import root,ref,sha
from lampang import pack
d=Path('atlas36/strata56')
read=lambda name:ref('Kian-'+name)
norm=lambda s:' '.join(s.split())
def put(name,b):
    p=root/('Vugg-Kian'+name)
    if '--write' in sys.argv:p.write_bytes(b)
    assert p.read_bytes()==b,p
def table(name,rows):
    f=io.StringIO()
    w=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
    w.writeheader();w.writerows(rows)
    put('-'+name+'.csv',f.getvalue().encode())
def sources():
    import fitz
    files=[];pages=[];members=[]
    def fingerprint(name,raw):
        if not name.endswith('.pdf'):return
        with fitz.open(stream=raw,filetype='pdf')as pdf:
            for p in pdf:
                pages.append(dict(file=name,pdf=p.number+1,text_sha256=sha(norm(p.get_text()).encode()),
                    gray_72dpi_sha256=sha(p.get_pixmap(colorspace=fitz.csGRAY).samples),version=fitz.VersionBind))
    for f in ['gem.html','prio.html','gem.zip','study.pdf','dev.pdf','kian.pdf','emer.pdf','MG.zip','madmyb.pdf']:
        b=(d/f).read_bytes()
        url=(d/(f+'.url')).read_text('utf8').strip()
        files.append(dict(key=f,url=url,bytes=len(b),sha256=sha(b)))
        fingerprint(f,b)
    ne=next(t for t in ref('Disc-sources')if t['source']=='ne-units.zip')
    assert sha(Path(ne['source']).read_bytes())==ne['sha256']
    files.append(dict(key=ne['source'],url=ne['url'],bytes=ne['bytes'],sha256=ne['sha256']))
    with zipfile.ZipFile(d/'gem.zip')as z:
        for v in z.infolist():
            b=z.read(v)
            members.append(dict(key=v.filename,bytes=len(b),crc32=f'{v.CRC:08x}',sha256=sha(b)))
            fingerprint(v.filename,b)
        with fitz.open(stream=z.read('GEMDATA codebook.pdf'),filetype='pdf')as doc:
            tags=[]
            for p in doc:
                for m in re.finditer(r'URL ?(\d{3})\b',norm(p.get_text())):
                    tags.append(dict(key='URL'+m[1],pdf=p.number+1,offset=m.start()))
            table('references',tags)
    table('sources',files);table('members',members);table('pages',pages)

# Compare unmodified dBase rows and shape index entries to GDAL. The non-ASCII
# bytes in the full table read consistently as DOS accents, e.g. Galiléia.
full='GEMDATA'
compact='GEMDATA compact dataset'
def shapetable(z,f):
    import pyogrio,shapely as sh
    raw=z.read(f+'.dbf')
    n,start,width=struct.unpack_from('<IHH',raw,4)
    fields=[(raw[j:j+11].split(b'\0')[0].decode(),raw[j+16],chr(raw[j+11]))for j in range(32,start-1,32)]
    shp=z.read(f+'.shp');idx=z.read(f+'.shx')
    assert len(idx)==100+8*n and len(shp)==struct.unpack_from('>I',shp,24)[0]*2
    prefix='/vsizip/'+(d/'gem.zip').resolve().as_posix()+'/'+f+'.shp'
    meta,_,wkb,cols=pyogrio.raw.read(prefix,encoding='CP850')
    assert len(wkb)==n and list(meta['fields'])==[x[0]for x in fields]
    for i in range(n):
        b=raw[start+i*width:start+(i+1)*width]
        assert b[:1]==b' '
        off=1;values={}
        for (name,size,kind),column in zip(fields,cols,strict=True):
            v=b[off:off+size].decode('cp850').strip();off+=size
            if kind=='C':assert v==str(column[i]or'').strip(),(i,name,v,column[i])
            else:assert float(v)==float(column[i]),(i,name,v,column[i])
            values[name]=v
        assert off==width
        pos,length=struct.unpack_from('>II',idx,100+i*8);pos*=2
        assert struct.unpack_from('>II',shp,pos)==(i+1,length)
        record=shp[pos+8:pos+8+2*length]
        subtype=struct.unpack_from('<I',record)[0]
        if f==full:
            assert subtype==1
            points=[struct.unpack_from('<dd',record,4)]
        else:
            assert subtype==8
            count=struct.unpack_from('<I',record,36)[0]
            points=[struct.unpack_from('<dd',record,40+j*16)for j in range(count)]
        assert points==list(map(tuple,sh.get_coordinates(sh.from_wkb(wkb[i]))))
        yield values,points,dict(row=i+1,dbf_offset=start+i*width,dbf_sha256=sha(b),shp_offset=pos,shape_sha256=sha(record))
def cellsafe(x):
    return str(int(x))if isinstance(x,float)and x.is_integer()else str(x).strip()
def sheet(z):
    import xlrd
    book=xlrd.open_workbook(file_contents=z.read('ERRATA.xls'))
    s=book.sheet_by_index(0)
    assert s.ncols==38 and s.nrows==249
    for i in range(1,s.nrows):
        vals=s.row_values(i)
        yield dict(zip(s.row_values(0),map(cellsafe,vals))),dict(row=i+1,cells_sha256=sha(pack(vals).encode()))
gemfields='RUBY SAPPHIRE EMERALD AQUAMARINE HELIODOR MOGANITE GOSHENITE NEPHRITE JADEITE LAPIS_LAZU OPAL TOURMALINE PERIODIT TOPAZ PEARL GARNET ZIRCON SPINEL AMBER QUARZ'.split()
names='Ruby Sapphire Emerald Aquamarine Heliodor Moganite Goshenite Nephrite Jadeite Lapis_lazuli Opal Tourmaline Periodit Topaz Pearl Garnet Zircon Spinel Amber Quartz'.split()
def gemtext(a):
    return ', '.join(k.replace('_',' ')+(' ★'if v=='5'else'')for k,v in zip(names,a,strict=True)if v in('1','5'))
def codes():
    world=ref('country-coverage')
    ids={v['source_label']:v['code']for v in world if v['source_label']}
    ids.update({'Bahamas':'BS','Cook Island':'CK','Czech Republik':'CZ','Democratic Republic of Congo':'CD','Italia':'IT','Kazakhastan':'KZ','Micronesia':'FM','Myanmar':'MM','Tadjikistan':'TJ'})
    return ids

def groups(points,sets,prj):
    import pyproj
    trans=pyproj.Transformer.from_crs(prj,'EPSG:4326',always_xy=True)
    by={v['PRIMKEY']:v for v,_,_ in points}
    xy=lambda v:(float(v['LONGITUDE']),float(v['LATITUDE']))
    changes=[];rows=[];labels={};inventory={};vertices=[]
    for r,pts,meta in sets:
        g=r['GROUPID']
        printed=re.findall(r'[A-Z]{2}\d{3}GEM',r['PREMKEYS'])
        assert g not in inventory
        members=[]
        for k in printed:
            if k=='PP001GEM':
                assert g=='210'
                k='CG001GEM'
            assert k in by and k not in labels
            labels[k]=(g,'code differs'if g=='210'else'printed')
            members.append(k)
        projected=[]
        for j,(x,y)in enumerate(pts,1):
            lon,lat=trans.transform(x,y)
            pair=round(lon,2),round(lat,2)
            projected.append(pair)
            vertices.append(dict(group=g,part=j,x=x,y=y,lon=round(lon,8),lat=round(lat,8)))
        inventory[g]=(r,meta,members,projected)
    missing=set(by)-set(labels)
    assert missing=={'BR069GEM'}|{f'CE{i:03d}GEM'for i in range(21,54)}
    # Only two lists end in commas. Compare complete coordinate multisets,
    # including duplicate positions. Do not claim an order among tied marks.
    for g,(r,meta,members,projected)in inventory.items():
        if r['PREMKEYS'].endswith(','):
            assert g in ('121','262') and len(r['PREMKEYS'])==199
            tail=sorted(k for k in missing if by[k]['COUNTRY']==r['COUNTRY'])
            assert Counter(projected)==Counter(xy(by[k])for k in members+tail)
            for k in tail:labels[k]=(g,'inferred tail')
            members+=tail
        a=[by[k]for k in members]
        assert len(a)==len(projected)
        mismatch=len(a)-sum((Counter(projected)&Counter(map(xy,a))).values())
        assert mismatch=={'301':1,'395':1,'486':4}.get(g,0)
        diffs=[]
        for i,k in enumerate(gemfields):
            wanted=max(int(t[k])for t in a)
            v=int(float(list(r.values())[7+i]))
            if wanted!=v:
                changes.append(dict(group=g,field=k,recomputed=wanted,printed=v))
                diffs.append(k)
        for k in ['MINING','DISC_P','PRO_P','DISC_Y','PRO_Y']:
            vals=[int(t[k])for t in a]
            wanted=min(x or 99999 for x in vals)if k.endswith('_Y')else max(vals)
            if wanted!=int(float(r[k])):
                changes.append(dict(group=g,field=k,recomputed=wanted,printed=int(float(r[k]))))
                diffs.append(k)
        lon,lat=[sum(float(t[k])for t in a)/len(a) for k in ('LONGITUDE','LATITUDE')]
        rows.append(dict(key=g,**meta,country=r['COUNTRY'],printed=r['PREMKEYS'],members=' '.join(members),
            count=len(a),mismatch=mismatch,aggregate_check=' '.join(diffs),lat=round(lat,8),lon=round(lon,8),
            compact_lat=round(float(r['LATITUDE']),8),compact_lon=round(float(r['LONGITUDE']),8),
            mining=int(float(r['MINING'])),discovery=int(float(r['DISC_Y'])),production=int(float(r['PRO_Y'])),
            production_rows=sum(t['MINING']=='1'for t in a),gems=gemtext([str(int(float(v)))for v in list(r.values())[7:27]])))
    assert set(by)==set(labels)
    table('differences',changes)
    table('groups',rows);table('vertices',vertices)
    return labels

def register():
    import yearbook
    with zipfile.ZipFile(d/'gem.zip')as z:
        a=list(shapetable(z,full))
        sets=list(shapetable(z,compact))
        labels=groups(a,sets,z.read(compact+'.prj').decode())
        err=list(sheet(z))
    ids=codes()
    world=ref('country-coverage')
    by={r['code']:r for r in world}
    screen=[]
    for r,positions,m in a:
        x,y=positions[0]
        assert (x,y)==(float(r['LONGITUDE']),float(r['LATITUDE']))
        code=ids[r['COUNTRY']]
        screen.append([x,y,r['NAME'],by[code]['source_label'],'','','',r['PRIMKEY']])
    _,exceptions,details=yearbook.spatial(screen,world)
    table('borders',details)
    rows=[];book=[]
    for dist,items in [('Main',a),('Errata',[(r,None,m)for r,m in err])]:
        for r,pts,meta in items:
            main=dist=='Main'
            code=ids[r['COUNTRY']]
            key=r['PRIMKEY']if main else 'E'+str(meta['row'])
            book.append(dict(id=key,**meta,**r))
            vals=[r[q]for q in gemfields]if main else list(r.values())[10:30]
            assert all(t in ('0','1','5','')or(key=='E95'and t=='Antananarivo')for t in vals)
            material=gemtext(vals)
            issues=[]
            if not main:issues.append('Publisher errata')
            if key in exceptions:issues.append('Other country · '+exceptions[key]if exceptions[key]else'No unique map unit')
            if key in ('TI001GEM','TI002GEM','TI003GEM','TI004GEM','EG001GEM','NG001GEM'):issues.append('Compact geometry differs')
            if key=='CG001GEM':issues.append('New Guinea label at 14° E')
            if key=='ID012GEM':issues.append('Lampung label at 0°')
            if key=='NG001GEM':issues.append('Cameroon in codebook p. 13')
            if key in ('MA010GEM','MA015GEM'):issues.append('Outside the mapped Mananjary cluster')
            if key=='E95':issues.append('Place name in ruby column')
            g,method=labels.get(key,('',''))
            refs=[r.get('LOCSOURCE',r.get('SOURCE_REF')),r['INFOSOURCE'],r['GEOSOURCE']]
            tags=sorted(set(re.findall(r'URL ?\d{3}', ' '.join(refs))))
            rows.append(dict(key=key,book=dist,row=meta['row'],code=code,country=r['COUNTRY'],name=r['NAME'],
                lat=r['LATITUDE'if main else'LAT'],lon=r['LONGITUDE'if main else'LONG'],
                gems=material,flags=''.join(t if t in ('0','1','5')else'-' for t in vals),
                mining=r['MINING'],discovery=r['DISC_Y'],disc_p=r['DISC_P'],production=r['PRO_Y'],pro_p=r['PRO_P'],
                place_note=r['GEOCOM'],note=r['COMMENT'],location=refs[0],info=refs[1],position=refs[2],
                tags=' '.join(t.replace(' ','')for t in tags),group=g,link=method,hold=' / '.join(issues),
                site=''if issues else'KIG-'+key))
        table('dbf'if dist=='Main'else'errata',book)
        book=[]
    table('sites',rows)
    return rows


def extract(doc,n):
    p=doc[n-1];w=p.get_text('words')
    bars=list(t['rect']for t in p.get_drawings()if t['rect'].x0<73 and t['rect'].width>100)
    borders=set()
    for r in bars:borders.update([round(r.y0,1),round(r.y1,1)])
    ys=sorted(borders)+[p.rect.height-58] if n in [11,12,13,16] else sorted(borders)
    for y,b in zip(ys,ys[1:]):
        line=[(x,s)for x,t,_,v,s,*_ in w if y<(t+v)/2<b]
        cols=[71,187,265,324,595,790]if n<=14 else [71,214,301,530]
        yield y, [' '.join(s for x,s in line if l<=x<r)for l,r in zip(cols,cols[1:])]

def madagascar():
    import fitz,pyproj
    sites=[t for t in read('sites')if t['code']=='MG']
    match=lambda text,name:bool(re.search(r'\b'+re.escape(name)+r'\b',text,re.I))
    # Facility table order differs from USGS geodatabase order. Each match
    # below uses the product, location and operator, including ditto entries.
    use=[8,9,10,11,12,14,13,15,16,10,17,18,19,20,21,22,23,24,25]
    facilities=[]
    with fitz.open(d/'madmyb.pdf')as doc:
        words=doc[6].get_text('words')
        rows=sorted((y,s)for x,y,_,_,s,*_ in words if 490<x<540 and 300<y<658)
        assert 'Capacity shared with similarly numbered facilities'in norm(doc[8].get_text())
        assert len(rows)==len(use)
        via=[t for t in ref('Yearbook')if t['code']=='MG'and t['group']=='Gemstones']
        assert len(via)==len(use)
        for j,((y,val),num)in enumerate(zip(rows,use),1):
            stop=rows[j][0]-3 if j<len(rows)else 672
            found=norm(' '.join(s for x,b,_,_,s,*_ in words if y-3<=b<stop)).replace('- ','-')
            item,=[t for t in via if t['facility']==f'MDG{num:04d}'and (num!=10 or t['form']==('Aquamarine'if j==3 else'Quartz'))]
            assert not item['site']
            # Verify each named place, carrying the single ditto location.
            place=item['place'].split(',')[0]
            assert place in found or (num==15 and 'do.'in found), (j,place,found)
            assert val in found and (val=='NA' or found.endswith(' t') or ' t 'in found),found
            hit=' '.join(t['key']for t in sites if match(t['name'],place))
            facilities.append(dict(key='F'+str(j),id=item['entry'],facility=item['facility'],pdf=7,row=j,top_pt=round(y,2),
                form=item['form'],name=item['name'],place=item['place'],operator=item['operator'],value=val,
                shared='C2'if val.endswith('C2')else'',refs=hit))
    table('facilities',facilities)
    with fitz.open(d/'dev.pdf')as doc:
        a=[(i,y,r)for i in range(11,15)for y,r in extract(doc,i)]
        b=[(i,y,r)for i in (16,17)for y,r in extract(doc,i)]
        assert len(a)==len(b)==69
    # Preserve separate S3 rows. A repeated name has two possible S4 distances.
    fixes={'ambalavihy (village)':'ambalavihy village','ambarinakoho (rush 2018)':'ambarinakoho',
        'sakameloka':'sakameloka village','manamboay zv':'manamboay'}
    distances=[]
    for j,(n,y,(name,km,kind))in enumerate(b,1):
        float(km)
        distances.append(dict(key=f'D{j:02d}',name=name,pdf=n,top_pt=y,km=km,kind=kind))
    checks=[]
    for j,(n,y,(name,stone,primary,source,note))in enumerate(a,1):
        links=[r for r in distances if fixes.get(r['name'].lower(),r['name'].lower())==name.lower()]
        assert len(links)==(2 if name=='Ambarinakoho'else 1)
        assert all(v['kind']==('Primary 'if primary=='Yes'else'Secondary ')+stone.replace(' & ',' and ')for v in links)
        keys=' '.join(t['key']for t in sites if match(t['name'],name))
        fac=' '.join(t['key']for t in facilities if match(t['place'],name))
        checks.append(dict(key=f'M{j:02d}',pdf=n,top_pt=y,name=name,stone=stone,primary=primary,source=source,note=note,
            s4=' '.join(v['key']for v in links),refs=keys,facilities=fac))
    assert len({k for v in checks for k in v['s4'].split()})==69
    table('deposits',checks);table('distances',distances)
    gaz={};mines=[]
    with zipfile.ZipFile(d/'MG.zip')as z:lines=z.read('MG.txt').decode().splitlines()
    old={r['key']:r for r in ref('Cairn-names')if r['code']=='MG'}
    for n,s in enumerate(lines,1):
        v=s.split('\t')
        key='GN-'+v[0]
        if v[7] in ('MN','MNQR'):
            assert old[key]['name']==v[1]
            mines.append(key)
        elif v[0]not in ('1061335','1063531','1058595','1058621','1058629'):continue
        gaz[v[0]]=dict(key=v[0],line=n,name=v[1],kind=v[7],lat=v[4],lon=v[5],adm1=v[10],adm2=v[11],line_sha256=sha(s.encode()))
    assert set(mines)==set(old) and len(gaz)==8
    table('places',list(gaz.values()))
    geod=pyproj.Geod(ellps='WGS84')
    def dist(a,b):
        return round(geod.inv(*[float(v[k])for v in [a,b]for k in ['lon','lat']])[2]/1000,2)
    checks=[]
    for t in sites:
        if 'Emerald'not in t['gems']or t['book']!='Main' or t['key']=='MA038GEM':continue
        checks.append(dict(key=t['key'],city_km=dist(t,gaz['1061335']),kian_km=dist(t,gaz['1063531']),
            namesake_km=dist(t,gaz['1058595'])if t['key']=='MA010GEM'else''))
    table('offsets',checks)
def evidence():
    import numpy as np, fitz
    from scipy import ndimage
    with fitz.open(d/'kian.pdf')as doc:
        assert doc[10].get_images()[0][0]==66
        raster=fitz.Pixmap(doc,66)
        im=np.frombuffer(raster.samples,np.uint8).reshape(raster.height,raster.width,raster.n)[:,:,0]>127
        assert im.shape==(4129,3569)
        text=[norm(p.get_text())for p in doc]
    # Fig 8b. Check both ends and all intermediate temperature ticks.
    ticks=np.where(im[2149:2194].sum(axis=0)>35)[0]
    marks=np.split(ticks,np.where(np.diff(ticks)>1)[0]+1)
    assert len(marks)==15 and max(abs(m.mean()-(481+3009*i/14))for i,m in enumerate(marks))<2
    assert im[2141:2145,481:3490].mean()>.8 and im[3747:3749,481:3490].mean()>.4
    lab,n=ndimage.label(im,np.ones((3,3)))
    cells=[]
    for y,x in ndimage.find_objects(lab):
        w=x.stop-x.start;h=y.stop-y.start
        if x.start<507 or y.start<2590 or h<23 or w<23 or y.stop>3699:continue
        mark=im[y,x]
        xx=4+(x.start+w/2-481)*28/3009
        yy=100*(3748-(y.start+h/2))/1605
        value=round(xx*2)/2
        ratio=round(yy/10)*10
        assert abs(xx-value)<.09 and abs(yy-ratio)<.6
        ink=mark.mean()
        shape='square'if w<45 else'circle'if ink<.31 else'diamond'if .50<ink<.61 else'overlap'
        kind={'square':'S','circle':'P','diamond':'Q','overlap':'X'}[shape]
        cells.append(dict(key=f'B{len(cells)+1:02d}',type=kind,shape=shape,Th_CO2_C=value,water_vol_pct=ratio,
            x=x.start,y=y.start,width=w,height=h,ink=round(float(ink),5),mask_sha256=sha(mark.tobytes())))
    assert Counter(t['type']for t in cells)=={'Q':25,'P':8,'S':13,'X':2}
    assert sorted(t['Th_CO2_C']for t in cells if t['type']=='X')==[9.5,27]
    table('marks',cells)
    # Fig 8a stacks, visually transcribed from bottom up. Use interior
    # ink density to check hatching and solid fills independently.
    bins=[]
    for j,seq in enumerate('- - S QS QS SPP SSSSPP P - SS P - - - Q QP Q Q QP QQQQQ QQQ QSP Q QQSP QQQSSP QQ QQ Q'.split()):
        x=round(452+(j+.5)*3009/28)
        if seq=='-':seq=''
        for i,v in enumerate(seq):
            y=round(1674-(i+.5)*229)
            density=im[y-60:y+60,x-33:x+33].mean()
            assert ('Q'if density>.9 else'S'if density>.15 else'P')==v
        bins.append(dict(key=str(4+j),upper=5+j,x=x,P=seq.count('P'),S=seq.count('S'),Q=seq.count('Q'),
            marks=' '.join(t['key']for t in cells if 4+j<=t['Th_CO2_C']<5+j)))
    table('bins',bins)
    assert '65ëC' in text[11]and '19ëC'in text[11]and 'CO2-CH4'in text[11]
    assert 'two inclusions'in text[8]and 'too small for Raman'in text[8]
    assert '1ÿ2 wt.% NaCl equiv'in text[9]
    assert '50ëC' in text[13] and '1.5 kbar' in text[13]
    # Figure labels read visually. The gas panels and their caption share one inclusion.
    bands=[]
    for k,gas,shift in [('a','CO2',1284),('a','CO2',1389),('b','CH4',2914)]:
        bands.append(dict(key='R'+str(shift),pdf=12,figure='9'+k,phase=gas,raman_cm=shift,Tm_final_C=-65,Th_liquid_C=-19,
            sample='One mixed inclusion',host='Unspecified in caption'))
    table('raman',bands)
    # Height by unit interval, x axis 1048 to 1099. Species are labelled
    # above clusters and cannot be uniquely assigned for every column.
    table('solids',[dict(key=str(x),upper=x+1,phases=n,pdf=12,figure=10)for x,n in
        [(1049,4),(1085,2),(1086,4),(1087,1),(1088,7),(1090,7),(1091,2),(1093,6),(1095,2),(1096,2),(1098,1)]])
    readings=[
        ('Carbonic','Emerald P, PS and quartz S–PS','CO₂ homogenization','5','30','Similar range in both hosts',7,'6'),
        ('Carbonic','Both hosts','Clathrate melting','6.5','7.5','Several inclusions',7,'text'),
        ('Aqueous','Both hosts','First ice melting','-8','-4','Usual range. A few reach −18 °C.',7,'7a'),
        ('Aqueous','Both hosts','Final ice melting','-2','0','Usual range',7,'7b'),
        ('Aqueous','Both hosts','Liquid homogenization','80','350','Mainly 150–290 °C',7,'7c'),
        ('CO₂ + water','Both hosts','CO₂ homogenization','6','31','Water fraction estimated visually at 10–70 vol.%',7,'8'),
        ('CO₂ + water','Both hosts','Clathrate melting','6.5','7.5','Reported range',7,'text'),
        ('Methane-rich','Both hosts','Gas homogenization','-85','-78','Usual range. Isolated values of −110 °C.',7,'text'),
        ('CO₂ + methane','Host unresolved','Final gas melting','-70','-58','First melt as low as −110 °C',9,'text'),
        ('CO₂ + methane','Host unresolved','Liquid homogenization','-63','18.5','Raman detects both gases',9,'9'),
        ('CO₂ + methane','Host unresolved','Clathrate melting','11','12','Two cases at 11 and 12 °C',9,'text'),
        ('Relict carbonic','One quartz grain','CO₂ homogenization','-52','12','Dispersed primary inclusions, interpreted as re-equilibrated',9,'11')]
    table('thermal',[dict(key=f'T{i:02d}',fluid=f,host=h,measurement=m,low_C=l,high_C=u,limit=s,pdf=p,figure=fig)
        for i,(f,h,m,l,u,s,p,fig)in enumerate(readings,1)])
    table('growth',[dict(key=k,title=t,pdf=p,locator=loc,observation=ob,interpretation=claim,limit=limit)
        for k,t,p,loc,ob,claim,limit in [
        ('G1','One possible survivor',9,'p. 149 and Fig. 11',
         'One quartz grain has dispersed, irregular CO₂ inclusions and a broad range of homogenization temperatures.',
         'Vapnik et al. allow a small amount of quartz to predate emerald. The densest inclusion may record peak metamorphism.',
         'This grain may have re-equilibrated. The inclusions cannot date the whole quartz population.'),
        ('G2','Emerald at a contact',3,'p. 143, before Technique',
         'Phlogopite-rich bands at the pegmatite–hornblendite contact contain emerald, quartz, calcite, hornblende, chlorite and plagioclase.',
         'The authors relate emerald growth to metasomatic exchange. They cite a phlogopite age of 490 ± 8 Ma.',
         'The age belongs to phlogopite. The assemblage alone gives no order.'),
        ('G3','Different waters during growth',6,'pp. 146–147 and 150',
         'Several fluid types can occur within one primary or pseudosecondary population in emerald.',
         'The authors propose contemporaneous trapping of distinct carbonic, methane-rich and aqueous fluids.',
         'No common concentration follows from occurrence on the same trail.'),
        ('G4','What came after emerald?',13,'p. 153, left column',
         'Fractures can contain inclusions in emerald and lack them in the adjacent quartz. Most quartz trails are secondary or pseudosecondary.',
         'The authors favor growth of most quartz with or after emerald. The discussion also considers older quartz.',
         'A strict quartz-after-emerald rule would discard both the overlap and the proposed relict grain.')]])


def second():
    """Check the two Madagascar tables with a second PDF reader and a different pass over each row."""
    from lxml import etree
    import subprocess,unicodedata
    def pages(f,x,y):
        b=subprocess.check_output(['pdftotext','-q','-bbox','-f',str(x),'-l',str(y),'-enc','UTF-8',str(d/f),'-'])
        return [[(float(w.get('xMin')),float(w.get('yMin')),w.text)for w in p.iter('{*}word')]for p in etree.fromstring(b).iter('{*}page')]
    stmt=pages('madmyb.pdf',7,9)
    for t in read('facilities'):
        value=''.join(s for x,y,s in sorted(stmt[0])if 490<x<540 and abs(y-float(t['top_pt']))<4)
        assert value==t['value'],t
    assert any(s=='shared'for x,y,s in stmt[-1])
    paper=pages('dev.pdf',11,17)
    def normalized(v):
        return re.sub(r'\s+','',unicodedata.normalize('NFKC',v)).replace('\xad','')
    for tab,fields,bounds in [('deposits',['name','stone','primary','source','note'],[69,187,265,324,595,800]),
                               ('distances',['name','km','kind'],[70,214,301,534])]:
        rows=read(tab)
        for i,r in enumerate(rows):
            n=int(r['pdf'])
            nextrow=rows[i+1] if i+1<len(rows)else None
            stop=float(nextrow['top_pt'])if nextrow and nextrow['pdf']==r['pdf']else (535 if tab=='deposits'else 773 if n==16 else 525)
            words=[(x,y,s)for x,y,s in paper[n-11]if float(r['top_pt'])-.5<=y<stop-.5]
            for k,l,h in zip(fields,bounds,bounds[1:]):
                s=''.join(w for x,y,w in sorted(words,key=lambda p:(round(p[1]/3),p[0]))if l<=x<h)
                assert normalized(s)==normalized(r[k]),(r['key'],k,s[:80],r[k][:80])
    print('Poppler verified 69 deposit rows, 69 distance rows and all 19 capacity fields')

def core():
    import mine_columns
    manifest=json.loads((root/'provenance.json').read_bytes())
    packed=base64.b64decode(b''.join((root/v['file']).read_bytes().split(b'="',1)[1][:-3]for v in manifest['mine_parts']),validate=True)
    assert sha(packed)==manifest['payload_sha256']['mines.gz']
    data=json.loads(gzip.decompress(packed))
    mine_columns.decode(data)
    return data['rows']
def near(rows):
    import pyproj,numpy as np
    from scipy.spatial import cKDTree
    geod=pyproj.Geod(ellps='WGS84')
    def coords(lonlat):
        x,y=np.radians(np.array(lonlat,dtype=float).T)
        return np.stack([np.cos(y)*np.cos(x),np.cos(y)*np.sin(x),np.sin(y)],axis=1)
    sites=[r for r in read('sites')if r['site']]
    names=defaultdict(list)
    tree=cKDTree(coords([t[:2]for t in rows]))
    hits=tree.query_ball_point(coords([(r['lon'],r['lat'])for r in sites]),1001/6300000)
    for r,idx in zip(sites,hits):
        for i in idx:
            t=rows[i]
            m=geod.inv(float(r['lon']),float(r['lat']),t[0],t[1])[2]
            if m<=1000:names[r['key']].append(dict(source=r['key'],record=t[7],name=t[2],m=round(m,2)))
    table('near',[row for k in sorted(names)for row in sorted(names[k],key=lambda t:(t['m'],t['record']))])
def countries():
    world=ref('country-coverage')
    sites=read('sites')
    hits={v['source']for v in read('near')}
    out=[]
    for t in world:
        selected=[r for r in sites if r['code']==t['code']]
        if not selected:continue
        main=[r for r in selected if r['book']=='Main']
        mapped=[r for r in main if r['site']]
        production=[r for r in mapped if r['mining']=='1']
        out.append(dict(key=t['code'],name=t['name'],existing=t['public_records'],unplaced=t['unplaced_ids'],main=len(main),
            mapped=len(mapped),held=len(main)-len(mapped),errata=len(selected)-len(main),
            productive=sum(v['mining']=='1'for v in main),mapped_production=len(production),
            near=sum(v['key']in hits for v in mapped),production_near=sum(v['key']in hits for v in production)))
    table('countries',out)

def build(original=False,records=None):
    if original:
        sources();register();madagascar();evidence()
        near(core()if records is None else records)
    countries()
    out={k:read(k)for k in 'sources references sites countries groups vertices differences near deposits distances facilities places offsets marks bins raman solids thermal growth'.split()}
    for k,vals in out.items():
        if 'key'in vals[0]:assert len({t['key']for t in vals})==len(vals),k
    s=out['sites'];g=out['groups']
    assert len(s)==1270 and len(g)==623 and len(out['vertices'])==1022
    assert Counter(k for v in g for k in v['members'].split())==Counter(t['key']for t in s if t['book']=='Main')
    assert len(out['countries'])==85 and sum(int(t['errata'])for t in out['countries'])==248
    assert sum(bool(t['site'])for t in s)==943
    assert sum(t['mining']=='1'and bool(t['site'])for t in s)==480
    assert sum(t['mining']=='1' for t in s if t['book']=='Main')==519
    assert sum(v['link']=='inferred tail'for v in s)==34 and sum(int(t['mismatch'])for t in g)==6
    assert Counter(k for t in g for k in t['aggregate_check'].split())==Counter(t['field']for t in out['differences'])
    assert len(out['deposits'])==len(out['distances'])==69
    assert len(out['facilities'])==19 and sum(t['value']=='9eC2'for t in out['facilities'])==7
    assert [v['key']for v in out['offsets']if float(v['city_km'])>100]==['MA010GEM','MA015GEM']
    assert [sum(int(v[k])for v in out['bins'])for k in 'PSQ']==[11,14,27]
    assert sorted(k for v in out['bins']for k in v['marks'].split())==[t['key']for t in out['marks']]
    assert len(out['near'])==141 and len({r['source']for r in out['near']})==71
    assert len(out['differences'])==548 and sum(bool(v['aggregate_check'])for v in g)==302
    assert sum(int(v['production_near'])for v in out['countries'])==36
    assert len({(v['lat'],v['lon'])for v in s if v['site']})==863
    assert {v['key']for v in s if v['mining']=='2'}=={'CA018GEM','MU001GEM','BM054GEM'}
    assert set(tag for v in s for tag in v['tags'].split())-{v['key']for v in out['references']}=={'URL063'}
    assert len(out['marks'])==48 and len(out['growth'])==4 and len(out['thermal'])==12
    assert {v['raman_cm']for v in out['raman']}=={'1284','1389','2914'}
    for k in ['marks','groups','places']:
        for v in out[k]:
            for field in list(v):
                if field.endswith('_sha256'):del v[field]
    put('.json',(pack(out)+'\n').encode())
    print('GEMDATA · 1,022 full, 248 errata, 623 compact. Kianjavato · 48 plotted positions, 12 thermal readings and 3 Raman peaks.')
def verify(data,rows,manifest,original):
    build(original,data['rows'])
    assert manifest['kian_audits']=={f.name:sha(f.read_bytes())for f in root.glob('Vugg-Kian*')if f.suffix in ('.csv','.json')}
    assert all(t['record']in rows for t in read('near'))
if __name__=='__main__':
    assert '--write'not in sys.argv or '--sources'in sys.argv
    build('--sources'in sys.argv)
    if '--second' in sys.argv:second()
