"""Mine and quarry names, Uganda map symbols, Kapoeta and Imonga. Run from source/occurrences."""
import csv,io,math,re,sys,zipfile
from collections import Counter,defaultdict
from functools import lru_cache
import hashlib,json,struct,unicodedata
from pathlib import Path
from disc import root,ref,sha
from lampang import pack
d=Path('atlas36/nile59')
read=lambda name:ref('Nile-'+name)
norm=lambda s:' '.join(s.split())
def put(name,b):
    p=root/('Vugg-Nile'+name)
    if '--write' in sys.argv:p.write_bytes(b)
    assert p.read_bytes()==b,p
def table(name,rows):
    f=io.StringIO()
    w=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
    w.writeheader();w.writerows(rows)
    put('-'+name+'.csv',f.getvalue().encode())



codes='MN MNAU MNC MNCR MNCU MNFE MNN MNQ MNQR MNA'.split()
prefix='https://download.geonames.org/export/dump/'
def gazette():
    countries={v['code']:v for v in ref('country-coverage')}
    legacy={t['id']:t for t in ref('gazetteer')}
    defs={}
    for row in (d/'geocodes.txt').read_text('utf8').splitlines():
        parts=row.split('\t')
        if parts[0].split('.')[-1]in codes:defs[parts[0]]=parts[1]
    assert len(defs)==10 and 'L.MNA'in defs
    goods=dict(MNAU='Gold',MNC='Coal',MNCR='Chrome',MNCU='Copper',MNFE='Iron',MNN='Salt')
    features=[dict(key=k,name=v,commodity=goods.get(k.split('.')[1],'')) for k,v in sorted(defs.items())]
    table('types',features)
    out=[];audit=[]
    pattern=re.compile(rb'\t(?:S\tMN(?:AU|C|CR|CU|FE|N|Q|QR)?|L\tMNA)\t')
    directory=(d/'geodir.html').read_text()
    for k in sorted(countries):
        file=k+'.zip';path=d/file
        url=prefix+file
        assert path.with_suffix('.zip.url').read_text()==url
        stamp=re.search('>'+re.escape(file)+r'</a> +(\d+-\d+-\d+ \d+:\d+)',directory)[1]
        hits=0;camp=0;count=0
        with zipfile.ZipFile(path)as archive:
            info=archive.getinfo(k+'.txt')
            with archive.open(info)as f:
                for line,b in enumerate(f,1):
                    count+=1
                    if b'\tS\tCMPMN\t'in b:camp+=1
                    if not pattern.search(b):continue
                    v=b.decode('utf8').rstrip('\r\n').split('\t')
                    typ=v[6]+'.'+v[7]
                    if typ not in defs:continue
                    assert len(v)==19 and v[0].isdigit()and abs(float(v[4]))<=90 and abs(float(v[5]))<=180
                    t=legacy.get(v[0],{})
                    out.append(dict(key='N'+v[0],code=k,feature=typ,name=v[1],ascii=v[2],lat=v[4],lon=v[5],
                           commodity=goods.get(v[7],''),modified=v[18],label=v[8],admin=v[10],line=line,
                           prior=t.get('site',''),prior_decision=t.get('decision',''),line_sha256=sha(b.rstrip(b'\r\n'))))
                    hits+=1
        audit.append(dict(key=k,url=url,directory_stamp=stamp,bytes=path.stat().st_size,sha256=sha(path.read_bytes()),
                          uncompressed=info.file_size,crc32=f'{info.CRC:08x}',rows=count,hits=hits,camps=camp))
    assert len(out)==len(set(t['key']for t in out)),Counter(t['key']for t in out).most_common(3)
    table('archives',audit)
    return out
def location(g,marks,kp):
    import yearbook
    world=ref('country-coverage')
    names={t['code']:t['source_label']for t in world}
    allrows=g+marks+kp
    test=[[float(r['lon']),float(r['lat']),r['name'],names[r['code']],'','','',r['key']]for r in allrows]
    _,errors,details=yearbook.spatial(test,world)
    table('borders',details)
    reasons={v['id']:v['reason']+' '+v['point_code']for v in details}
    groups=Counter((v['lat'],v['lon'])for v in g)
    for v in allrows:
        k=v['key']
        hold=[]
        if v.get('prior_decision'):hold.append('Legacy review · '+v['prior_decision'])
        if v.get('feature')=='L.MNA':hold.append('Area only')
        if v.get('label',v['code'])!=v['code']:hold.append('Archive and country field disagree')
        if k in errors:hold.append('Natural Earth · '+reasons[k].strip())
        if k.startswith('N'):v['shared']=groups[v['lat'],v['lon']]
        if k.startswith('K')and v['conflict']:hold.append('Conflicting field entries')
        v['hold']=' | '.join(hold)
        v['site']=''if hold else 'NIL-'+k
    for k,t in [('names',g),('marks',marks),('stations',kp)]:table(k,t)
def near(rows):
    from scipy.spatial import cKDTree
    import pyproj,numpy as np
    g=pyproj.Geod(ellps='WGS84')
    def coords(pts):
        x,y=np.deg2rad(np.array(pts,dtype=float).T)
        return np.array([np.cos(y)*np.cos(x),np.cos(y)*np.sin(x),np.sin(y)]).T
    tree=cKDTree(coords([r[:2]for r in rows]))
    a=[v for k in ['names','marks','stations']for v in read(k)if v['site']]
    out=[]
    for v,matches in zip(a,tree.query_ball_point(coords([(r['lon'],r['lat'])for r in a]),1001/6300000)):
        found=[]
        for i in matches:
            r=rows[i]
            m=g.inv(float(v['lon']),float(v['lat']),r[0],r[1])[2]
            if m<=1000:found.append((m,r[7],r[2],r[3]))
        if not found:continue
        m,key,name,country=min(found)
        out.append(dict(key=v['key'],count=len(found),record=key,name=name,region=country,m=f'{m:.2f}',
                   ties=sum(abs(t[0]-m)<0.005 for t in found)))
    table('near',out)
def countries():
    a=defaultdict(list)
    for t in read('names'):a[t['code']].append(t)
    hits={v['key']for v in read('near')}
    archive={r['key']:r for r in read('archives')}
    out=[]
    for t in ref('country-coverage'):
        k=t['code'];z=a[k];mapped=[v for v in z if v['site']]
        assert len(z)==int(archive[k]['hits'])
        out.append(dict(key=k,name=t['name'],existing=t['public_records'],unplaced=t['unplaced_ids'],hits=len(z),
               mapped=len(mapped),held=len(z)-len(mapped),legacy=sum(bool(v['prior_decision'])for v in z),
               commodity=sum(bool(v['commodity'])for v in mapped),quarries=sum(v['feature']=='S.MNQR'for v in mapped),
               near=sum(v['key']in hits for v in mapped),outside=sum(v['key']not in hits for v in mapped)))
    table('countries',out)

def uganda(doc):
    import numpy as np,pyproj,fitz
    p=doc[0]
    assert 'WGS_1984_UTM_Zone_36N'in p.get_text()and 'January 2020'in p.get_text()
    tr=p.get_texttrace();bb=p.get_bboxlog()
    text=lambda t:''.join(chr(c[0])for c in t['chars'])
    assert [text(t)for t in tr[805:819]]==[str(i)for i in (100000,300000,500000,700000,0,200000,400000)for _ in range(2)]
    # Intersections of the vertical stem and the two horizontal half-arms on the printed grid.
    dr=p.get_drawings()
    grid=[];xy=[];utm=[]
    for i,t in enumerate(dr):
        r=t['rect']
        if r.width!=0 or not 8.1<r.height<8.8:continue
        x,y=r.x0,dr[i+1]['rect'].y0
        assert dr[i+1]['rect'].x1==x==dr[i+2]['rect'].x0 and dr[i+2]['rect'].y0==y
        e,n=100000+200000*(len(grid)//3),200000*(len(grid)%3)
        grid.append(dict(key='G'+str(len(grid)+1),stroke=t['seqno'],x_pt=round(x,4),y_pt=round(y,4),east_m=e,north_m=n))
        xy.append([x,y,1]);utm.append([e,n])
    assert len(grid)==12
    def fit(x,y):return np.linalg.lstsq(x,y,rcond=None)[0]
    transform=fit(xy,utm)
    for j,t in enumerate(grid):
        def resid(matrix):return round(float(np.linalg.norm(xy[j]@matrix-utm[j])),2)
        t['residual_m']=resid(transform)
        t['held_out_m']=resid(fit(np.delete(xy,j,0),np.delete(utm,j,0)))
        assert t['held_out_m']<100
    table('grid',grid)
    def signature(t):
        return t['font']+' '+str(t['chars'][0][1])+' '+''.join('%02x'%round(c*255)for c in t['color'])
    def center(t):
        kind,box=bb[t['seqno']]
        assert kind=='fill-text'and len(t['chars'])==1
        a,b,c,e=box
        return (a+c)/2,(b+e)/2
    # A coloured shape plus its rim or central mark is one map feature.
    defs={};legend=[];parts=[]
    for t in tr[844:941]:
        if 'ESRI'in t['font']:parts.append(t)
        elif parts:
            pattern=tuple(map(signature,parts))
            assert pattern not in defs
            entry=dict(key='L'+str(len(legend)+1),printed=text(t),name=text(t).replace('Phospahates','Phosphates'),
                  group='Metallic'if len(legend)<18 else'Industrial',layers=len(parts),first=parts[0]['seqno'],
                  signature=' | '.join(pattern),colour=pattern[0][-6:])
            legend.append(entry);defs[pattern]=entry;parts=[]
    assert len(legend)==36 and not parts
    out=[];i=0
    project=pyproj.Transformer.from_crs(32636,4326,always_xy=True)
    for t in tr[739:769]:
        assert t['chars'][0][1]==9 and t['size']<9
    assert len(tr[739:769])==len(tr[769:799])==30
    while i<739:
        sig,=[v for v in defs if tuple(map(signature,tr[i:i+len(v)]))==v]
        start=i;layers=tr[i:i+len(sig)];i+=len(sig)
        entry=defs[sig]
        assert all(t['font'].startswith('ESRI')and t['seqno']==layers[0]['seqno']+j for j,t in enumerate(layers))
        points=np.array([center(t)for t in layers])
        x,y=points.mean(axis=0)
        gap=float(np.linalg.norm(points[0]-points[-1]))
        assert gap<1,(i,gap)
        e,n=[x,y,1]@transform
        lon,lat=project.transform(e,n)
        out.append(dict(key='U'+str(len(out)+1).zfill(3),code='UG',name=entry['name']+' occurrence',
           commodity=entry['name'],legend=entry['key'],group=entry['group'],lat=f'{lat:.6f}',lon=f'{lon:.6f}',
           first=layers[0]['seqno'],last=layers[-1]['seqno'],x_pt=f'{x:.3f}',y_pt=f'{y:.3f}',layer_offset_pt=round(gap,3),
           easting_m=round(e),northing_m=round(n)))
    assert len(out)==442 and i==739
    for t in legend:t['count']=sum(v['legend']==t['key']for v in out)
    table('legend',legend)
    return out
def kapoeta(doc):
    out=[]
    def dms(t):
        m=re.fullmatch(r"""(\d+)° (\d+)' ([\d.]+)" """,t+' ')
        assert m and float(m[2])<60 and float(m[3])<60,t
        return f'{int(m[1])+int(m[2])/60+float(m[3])/3600:.7f}'
    for page in [128,129,130]:
        words=[(x,y,w)for x,y,_,_,w,*_ in doc[page-1].get_text('words')if (130 if page==128 else 71)<y<(225 if page==130 else 530)]
        starts=[y for x,y,w in words if x<90 and w=='4°']
        lines=defaultdict(list)
        for x,y,w in words:
            idx=min(range(len(starts)),key=lambda j:abs(starts[j]-y))
            assert abs(starts[idx]-y)<9,(page,x,y,w)
            lines[idx].append((x,w))
        for j,y in enumerate(starts):
            cols=[70,180,285,370,475,545,633,722,825]
            a,b,name,item,none,thin,chem,remark=[' '.join(w for x,w in lines[j]if a<=x<b)for a,b in zip(cols,cols[1:])]
            assert name
            out.append(dict(key='K'+str(len(out)+1).zfill(2),code='SS',name=name,commodity='',lat=dms(a),lon=dms(b),page=page,
                row=j+1,y_pt=round(y,2),latitude=a,longitude=b,description=item,none=none,thin=thin,geochem=chem,remarks=remark))
    assert len(out)==58
    for t in out:
        twins=[v for v in out if v is not t and (t['lat'],t['lon'])==(v['lat'],v['lon'])]
        t['other']=' '.join(v['key']for v in twins)
        t['conflict']=' '.join(v['key']for v in twins if 'Not sampled'in (v['description'],t['description']))
    return out

def book(n):
    # Parse OOXML directly to retain raw lexical numbers, then reconcile with an independent reader.
    import openpyxl
    from lxml import etree as et
    f=d/f'imc{n}.xlsx'
    with zipfile.ZipFile(f)as z:
        qs=et.fromstring(z.read('xl/sharedStrings.xml'))
        strings=[''.join(a.text or ''for a in el.iter('{*}t'))for el in qs]
        tree=et.fromstring(z.read('xl/worksheets/sheet1.xml'))
        assert not list(tree.iter('{*}f'))
        a={}
        for r in tree.iter('{*}c'):
            v=r.findtext('{*}v')
            if v:a[r.get('r')]=strings[int(v)]if r.get('t')=='s'else v
    x=openpyxl.load_workbook(f,read_only=True)
    try:
        assert x.sheetnames==[['SampeList'],['LAICPMS_V3'],['LAICPMS_V2']][n-1]
        cells={r.coordinate:r.value for row in x.active for r in row if r.value is not None}
        assert cells.keys()==a.keys()
        for k,v in cells.items():assert (v==a[k] if isinstance(v,str)else v==float(a[k])),k
    finally:x.close()
    return a
def imonga(p):
    a,b,c=map(book,[1,2,3])
    samples=[];fi=[];fields=[]
    for i in range(2,109):
        if i==56:continue
        rg,area,hole,depth,code=[a[q+str(i)]for q in 'ABCDE']
        samples.append(dict(key=code,row=i,rg=rg,area=area,hole=hole,depth=depth))
    codes={r['key']for r in samples}
    assert len(codes)==106
    def num(x):return '' if x in ('','LOD','<1s9')else format(float(x.lstrip('<')),'.15g')
    for sheet,count,cols in [(c,39,'GHIJKLMNOPQRST'),(b,29,'HIJKLMNOPQRS')]:
        for i in range(2,count+2):
            f=lambda q:sheet.get(q+str(i),'')
            mix,sample,fia,no,vein,kind,salt=[''if not q else f(q) for q in (['']+list('ABCDEF')if sheet==c else 'ABCDEFG')]
            q=vein=='V2'
            assert q==(sheet==c)and kind in ('I','II')
            key=vein+'-'+str(i)
            # A MIX label may be a separate analytical alias. Never infer identity from depth or salinity.
            conflict=mix in codes and sample!=mix
            code=sample if sample in codes and not conflict else ''
            lead=sample[:-2]if sample.endswith('_2')else''
            if lead:assert lead in codes
            state=('Different cores'if conflict else 'Suffix unlinked'if lead else 'Sample code')
            fi.append(dict(key=key,sheet='LAICPMS_'+vein,row=i,sample=sample,mix=mix,match=state,linked=code,
             candidate=lead,fia=fia,inclusion=no,vein=vein,host='Quartz'if q else'Ferroan calcite',fluid=kind,
             salinity=num(salt),salinity_raw=salt,salt_cell=('F'if q else'G')+str(i)))
            for col in cols:
                header=sheet[col+'1']
                element=re.match('[A-Za-z]+',header)[0]
                raw=f(col)
                qualifier='Malformed limit'if raw=='<1s9'else'Blank'if not raw else'LOD'if raw=='LOD'else'Upper limit'if raw.startswith('<')else'Number'
                fields.append(dict(key=key+'-'+element,analysis=key,header=header,cell=col+str(i),analyte=element,
                    raw=raw,value=num(raw),qualifier=qualifier,unit='ppm'if q else'ratio to Na23'))
    assert len({(t['sample'],t['fia'],t['inclusion'])for t in fi})==68
    table('samples',samples);table('fluids',fi);table('cells',fields)
    text=lambda i:norm(p[i-1].get_text())
    assert '20 and 30 ppm'in text(13)and 'solid Au inclusion'in text(13)
    # First four lines of Appendix D on the rotated PDF page. Recompute reported summaries from quantified cells.
    rows=text(27).split('This study V2 Imonga ')[1].split(' Fusswinkel')[0]
    matches=re.findall(r'(min|max|average|n) ([\d.]+) (?:min|max|average|n) (?:ppm|−) ((?:[\d,]+ ){12}[\d,]+)',rows)
    assert len(matches)==4
    proof=[]
    for i,label in enumerate('Salinity Li Na Mg K Ca Mn Fe As Rb Sr Cs Ba Au'.split()):
        values=([float(t['salinity'])for t in fi if t['vein']=='V2'] if i==0 else
            [float(t['value'])for t in fields if t['unit']=='ppm'and t['analyte']==label and t['qualifier']=='Number'])
        row=dict(key=label,unit='wt% NaCl eq.'if not i else'ppm')
        errors=[]
        for (stat,salt,t),v in zip(matches,[min(values),max(values),sum(values)/len(values),len(values)]):
            raw=([salt]+t.split())[i]
            target=float(raw.replace(',',''))
            if abs(target-v)>(0 if stat=='n'else 0.05 if not i else 0.5)+1e-8:errors.append(stat)
            row[stat]=raw
            row[stat+'_calc']=round(v,6)
        row['different']=' '.join(errors)
        proof.append(row)
    assert [(r['key'],r['different'])for r in proof if r['different']]==[('Ca','n')]
    table('summary',proof)
    # Read all Table 1/2 columns including the authors' own pooled columns. Keep dashes as printed.
    series=[];slots={}
    for tno,txt in [(1,text(12)+' '+text(13)),(2,text(15))]:
        for block in txt.split('Sample(s) ')[1:]:
            items=block.split(' Overall ')[0].split()
            v2=len(items)==6
            assert v2 or len(items)==4
            stage='V2'if v2 else'V3'
            names=[(s,k) for s in items+['Overall']for k in (['I','II']if v2 else['I'])]
            if v2:names.append(('Overall','All'))
            assert len(names)in (5,15)
            if tno==1 and not v2 and 'TmCO2'in block:old=block
            if tno==1 and not v2 and 'TmCO2'not in block:
                assert old.split(' Overall ')[0]==block.split(' Overall ')[0]
                continue
            if tno==1:
                totals=block.split('# measured inclusions ')[1].split()[:len(names)]
                if not v2:block+=' '+txt.split('Sample(s) ')[-1]
            labels=['TmCO2','Tfm','Tmice','Tmclath','ThCO2','Thtot']if tno==1 else ['Salinity','Bulk Density']
            for j,name in enumerate(labels):
                part=block.split(name+' (')[-1].split(' min ',1)[1].split()
                stats=['min','max']+(['mode']if tno==1 else[])+['average','n']
                vals={}
                for stat in stats:
                    if stat!='min':assert part.pop(0)==stat,(name,stat,part[:3])
                    vals[stat]=part[:len(names)];part=part[len(names):]
                    assert all(re.fullmatch('[−0-9.]+',v)for v in vals[stat])
                for h,(label,kind)in enumerate(names,1):
                    k=stage+'C'+str(h)
                    if k not in slots:slots[k]=dict(key=k,vein=stage,fluid=kind,thermal=label,total=totals[h-1],column=h)
                    if tno==2:slots[k]['model']=label
                    series.append(dict(key=k+'-'+name.replace(' ',''),group=k,page=15 if tno==2 else 13 if not v2 and j>=4 else 12,
                         table=tno,property=name,unit='°C'if tno==1 else'wt% NaCl eq.'if j==0 else'g/cm³',
                         minimum=vals['min'][h-1],maximum=vals['max'][h-1],mode=vals.get('mode',['']*15)[h-1],
                         average=vals['average'][h-1],n=vals['n'][h-1]))
    assert len(slots)==20 and len(series)==160
    assert [k for k,t in slots.items()if t['model']!=t['thermal']]==['V3C3']
    table('groups',list(slots.values()));table('populations',series)
def growth():
    return [dict(key='P'+str(i+1),page=n,locator=l,earlier=a,later=b,evidence=t,limit=r)for i,(n,l,a,b,t,r)in enumerate([
     (8,'§5.1 · 1','V1 quartz and ferroan dolomite','Foliation','Veins formed before foliation and were deformed.','Pyrite and arsenopyrite association gives no mutual order.'),
     (8,'§5.1 · 2','Foliation','V2 mineralised veins','Post-foliation quartz, ferroan dolomite and chlorite.','Gold observed near sulfides, in fractures and enclosed in one pyrite.'),
     (7,'Fig. 4C','V2 vein','Andalusite','A rounded porphyroblast overgrows a quartz-dolomite vein.','Fig. 4D preserves the converse relation elsewhere.'),
     (7,'Fig. 4D','Andalusite','V2 vein','A narrow quartz-dolomite vein cuts the porphyroblasts.','No universal order across V2 and andalusite.'),
     (8,'§5.1 · Fig. 5B–C','Earlier V2 vein increments','Further V2 growth','Inclusion bands and changes of habit suggest stepwise opening and sealing.','Author interpretation. No inclusion numbers assigned to increments.'),
     (8,'§5.1 · 3','V2 veins','V3 ferroan calcite veins','The authors place these sulfide-bearing veins next in the sequence.','No gold observed in V3 during petrography.'),
     (8,'§5.1 · 4','V1, V2 and V3','V4 quartz veinlets','Barren quartz veinlets cross-cut the earlier generations.','No individual gas measurement assigned.'),
     (8,'§5.1 · Fig. 4A–D','All four generations','Late ferroan dolomite','Rhombic dolomite overprints the veins, host and porphyroblasts.','Separate from earlier vein dolomite.'),
     (8,'§5.1 · Fig. 4E','Sulfides','Iron oxides, hydroxides and covellite','Sulfides show alteration.','Relative age against the late rhombs is not fixed.')])]

def historic():
    data=[
      (2,'Sn1a-c','13.1',57,'305',83,'Liquid CO₂ and 30–80% water'),
      (2,'Sn1d-e','13.0',38,'301',142,'Gaseous CO₂, graphite and 70–80% water'),
      (2,'Sn2','17.4',8,'240',57,'Aqueous, CaCl₂ flagged'),
      (2,'Sn3','','','130–250','','Aqueous'),
      (3,'W1a','8.3',42,'311',43,'Liquid CO₂ and 10–50% water'),
      (3,'W1b','7.4',28,'331',22,'Gaseous CO₂ and 20–50% water'),
      (3,'W1c','9.9',31,'301',12,'Liquid CO₂ and 60–80% water'),
      (3,'W1d','8.5',39,'304',122,'Gaseous CO₂ and 60–80% water'),
      (3,'W1e','8.0',73,'261',158,'Gaseous CO₂, 75–85% water, graphite and CaCl₂'),
      (3,'W2','17.5',67,'176',64,'Aqueous, CaCl₂ flagged'),
      (3,'W3','4.5–0','','70–210','','Aqueous'),
      (4,'Au1a','8.0',62,'331',10,'Liquid CO₂ and 10–40% water'),
      (4,'Au1b','8.3',76,'315',37,'Liquid CO₂ and 40–60% water'),
      (4,'Au2','34',171,'278',113,'Liquid or gaseous CO₂, 75–95% water, halite'),
      (4,'Au3','7.3',26,'215',49,'Aqueous'),
      (4,'Au4','','','128–180',36,'Aqueous')]
    return [dict(key=k,table=t,page={2:4,3:6,4:7}[t],locality={2:'Rutongo, Rwanda',3:'Nyakabingo, Rwanda',
        4:'Rwanda and Burundi · pooled gold lodes'}[t],host='Quartz and cassiterite · unsplit'if k in ('Sn2','Sn3')else'Quartz',
        method='Clathrate dissociation'if k=='Au1b'else'Ice melting'if s else'No salinity given',
        wt_NaCl_eq=s,n_salinity=ns,Th_C=th,n_th=nt,phases=note)for t,k,s,ns,th,nt,note in data]
def sources():
    import fitz
    docs={};rows=[];pages=[]
    inputs={'uga0':[1],'kapfull':[1,20,65,66,71,97,128,129,130],'ugent':[1,5,6,7,8,9,11,12,13,15,22,23,24,25,26,27,28],
            'kasi':[1,3,4],'ug2022':[1,27],'pohl':[1,4,5,6,7]}
    for name in [k+'.pdf'for k in inputs]+['imc1.xlsx','imc2.xlsx','imc3.xlsx','geoinfo.txt','geocodes.txt','geodir.html']:
        f=d/name
        h=sha(f.read_bytes())
        rows.append(dict(key=name,url=f.with_suffix(f.suffix+'.url').read_text('utf8').strip(),bytes=f.stat().st_size,sha256=h))
        if f.stem not in inputs:continue
        pdf=docs[f.stem]=fitz.open(f)
        for n in inputs[f.stem]:
            p=pdf[n-1]
            pages.append(dict(key=f.stem+'-'+str(n),file=name,page=n,text_sha256=sha(norm(p.get_text()).encode()),
                gray72_sha256=sha(p.get_pixmap(colorspace=fitz.csGRAY,alpha=False).samples)))
        if f.stem=='kasi':assert any(t['pdf_sha256']==h and '56077'in t['item'] for t in ref('Bukuka-trace'))
    table('sources',rows);table('pages',pages)
    return docs
def namesakes():
    a=[]
    for k,name in [('RU','Bukuka'),('SS','Buno')]:
        with zipfile.ZipFile(d/(k+'.zip'))as z, z.open(k+'.txt')as f:
            for n,b in enumerate(f,1):
                if b'\t'+name.encode()+b'\t'not in b:continue
                t=b.decode().split('\t')
                if t[1]==name:a.append(dict(key=t[0],code=k,name=t[1],feature=t[6]+'.'+t[7],lat=t[4],lon=t[5],row=n,line_sha256=sha(b.rstrip(b'\r\n'))))
    assert {v['key']for v in a}=={'12792916','13099992','12558027'}
    table('places',a)
def workings():
    return [dict(key='S'+str(i+1),area=area,material='Alluvial gold',page=65,check=note)for i,(area,note)in enumerate([
      ('Kawokono','Area listed in §5. No working coordinate.'),
      ('Buno River','Fig. 5.24C–D shows stream panning and recovered gold. The village and sample codes do not locate a working.'),
      ('Anakanak','Compare the Nanakanak reference near station A-11. A similar spelling and proximity leave identity open.'),
      ('Kaitap','Artisanal pit pictured in Fig. 5.24A. No working coordinate attached.'),
      ('Namurunyang','Two panning sites described in the Singatha drainage. Do not collapse these to one point.'),
      ('Nakwasigira','Area listed in §5. No working coordinate.')])]
def comparisons():
    from pyproj import Geod
    g=Geod(ellps='WGS84')
    out=[]
    for t in read('names'):
        if t['code']!='UG':continue
        for v in read('marks'):
            m=g.inv(float(t['lon']),float(t['lat']),float(v['lon']),float(v['lat']))[2]
            out.append(dict(key=t['key']+'-'+v['key'],source=t['key'],mark=v['key'],commodity=v['commodity'],m=f'{m:.2f}'))
    assert len(out)==884
    table('district',sorted(out,key=lambda v:(v['source'],float(v['m']))))
def build(original,rows=None):
    if original:
        import kian
        docs=sources()
        namesakes()
        g=gazette()
        marks=uganda(docs['uga0'])
        kp=kapoeta(docs['kapfull'])
        location(g,marks,kp)
        near(kian.core()if rows is None else rows)
        imonga(docs['ugent'])
    countries()
    comparisons()
    table('growth',growth())
    table('historic',historic())
    table('areas',workings())
    out={k:read(k)for k in 'sources pages archives types names places borders countries near marks grid legend stations areas district fluids cells groups populations samples summary growth historic'.split()}
    for k,v in out.items():
        assert len(v)==len({t['id'if k=='borders'else'key']for t in v}),k
    assert len(out['countries'])==len(out['archives'])==250 and len(out['names'])==49285
    assert sum(int(t['rows'])for t in out['archives'])==13478750
    assert sum(int(t['mapped'])for t in out['countries'])==48998
    assert sum(int(t['outside'])for t in out['countries'])==16674
    assert len(out['near'])==32330 and sum(int(t['count'])for t in out['legend'])==len(out['marks'])==442
    shown={t['key']for k in ['marks','stations','names']for t in out[k]if t['site']}
    assert len(shown)==49494 and all(v['key']in shown and float(v['m'])<=1000 for v in out['near'])
    assert len(out['samples'])==106 and len(out['fluids'])==68 and len(out['populations'])==160
    assert Counter(v['qualifier']for v in out['cells'])=={'Number':630,'LOD':65,'Blank':1,'Upper limit':197,'Malformed limit':1}
    assert all(r['analysis']in {v['key']for v in out['fluids']}for r in out['cells'])
    assert [(v['cell'],v['value'])for v in out['cells']if v['analyte']=='Au'and v['qualifier']=='Number']==[('T18','20'),('T28','30')]
    for k in ['Salinity','Bulk Density']:
        a=[v['n']for v in out['populations']if v['group'].startswith('V2')and v['property']==k]
        assert sum(int(v) for v in a[:12]if v.isdigit())==146 and a[-3:]==['127','13','140']
    print({k:len(v)for k,v in out.items()})
    for k,v in list(out.items()):
        for t in v:
            for field in list(t):
                if field.endswith('_sha256'):del t[field]
        if k in ('names','near'):
            out[k]=[list(v[0])]+[list(t.values())for t in v]
    put('.json',(pack(out)+'\n').encode())
def second():
    import subprocess
    # Full independent tab-column check including excluded features, without the byte-pattern filter.
    names={t['key']:t for t in read('names')}
    types={t['key']for t in read('types')}
    for a in read('archives'):
        k=a['key']
        with zipfile.ZipFile(d/(k+'.zip'))as z,z.open(k+'.txt')as f:
            for n,line in enumerate(f,1):
                v=line.split(b'\t',9)
                if (v[6]+b'.'+v[7]).decode()not in types:continue
                item=names.pop('N'+v[0].decode())
                assert item['code']==k and int(item['line'])==n and sha(line.rstrip(b'\r\n'))==item['line_sha256']
            assert n==int(a['rows'])
    assert not names
    def text(k,n):
        return norm(subprocess.check_output(['pdftotext','-q','-layout','-f',str(n),'-l',str(n),'-enc','UTF-8',str(d/(k+'.pdf')),'-']).decode())
    for n in (128,129,130):
        s=text('kapfull',n)
        for t in read('stations'):
            if int(t['page'])==n:assert t['latitude']+' '+t['longitude']in s,t
    for n in (12,13,15):
        s=text('ugent',n)
        assert ('IMa22IC006'if n==15 else'IMb22IC006')in s
    print('Independent tab-column pass, Kapoeta DMS pairs and Imonga header conflicts verified')
def verify(data,rows,manifest,original):
    build(original,data['rows'])
    assert manifest['nile_audits']=={p.name:sha(p.read_bytes())for p in root.glob('Vugg-Nile*')if p.suffix in ('.json','.csv')}
    assert all(t['record']in rows for t in read('near'))
if __name__=='__main__':
    assert '--write'not in sys.argv or '--sources'in sys.argv
    build('--sources'in sys.argv)
    if '--second'in sys.argv:second()
