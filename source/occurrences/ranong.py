"""Thai mining rights, older operator register, and Ranong application-plan references."""
from pathlib import Path
from collections import defaultdict, Counter
import csv, datetime, hashlib, io, json, math, re, sys
from disc import ref, root, sha
import lampang as l
d=Path('atlas36/th49')
read=lambda k:ref('Ranong-'+k)
pack=l.pack
norm=l.norm
def put(t,raw):
    f=root/('Vugg-Ranong'+t)
    if '--write'in sys.argv:f.write_bytes(raw)
    assert f.read_bytes()==raw,f
def table(k,rows):
    s=io.StringIO()
    w=csv.DictWriter(s,fieldnames=rows[0],lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
    put('-'+k+'.csv',s.getvalue().encode())
def hashes():
    return {p.name:sha(p.read_bytes())for p in sorted(root.glob('Vugg-Ranong*'))if p.suffix in ('.csv','.json')}

# Visual index of bold section headings and first appearances of province strings.
sections="""1 Rock salt
2 Granite · decorative
18 Quartz · lump
19 Quartz · industrial
20 Calcite
23 Kaolin
31 Diatomite
32 Marl
33 Tin
35 Tin, wolfram and scheelite
37 Dolomitic limestone
39 Dolomite
43 Glass sand
45 Talc
46 Ball clay
50 Bentonite
51 Barite
53 Barite · chemical grade
54 Antimony
55 Perlite
56 Pyrophyllite
57 Fluorite
59 Phosphate
60 Feldspar
66 Manganese
67 Gypsum
76 Gemstones
78 Gold
80 Rhyolite
81 Lignite
88 Wolfram
89 Zinc
90 Greywacke
91 Granite · industrial
95 Shale · cement
97 Sandstone · decorative
98 Sandstone · industrial
99 Travertine
100 Gneiss
101 Basalt
106 Limestone · decorative
108 Limestone · construction
146 Limestone · cement
153 Limestone · other industry
159 Marble chips
160 Marble · decorative
175 Andesite
176 Iron
178 Anthracite
179 Anhydrite"""
provs='นครราชสีมา กาญจนบุรี กำแพงเพชร จันทบุรี ฉะเชิงเทรา ชุมพร ตาก นครนายก นครสวรรค์ ประจวบคีรีขันธ์ ปราจีนบุรี เพชรบูรณ์ ราชบุรี ลพบุรี ลำปาง เลย อุตรดิตถ์ อุทัยธานี นครศรีธรรมราช สงขลา ชัยนาท เพชรบุรี ลำพูน สระบุรี เชียงราย เชียงใหม่ นราธิวาส ระนอง สุราษฎร์ธานี อุดรธานี พังงา ภูเก็ต ยะลา แม่ฮ่องสอน กระบี่ ตรัง แพร่ ตราด ระยอง พะเยา สตูล สุโขทัย พิจิตร อุบลราชธานี ชลบุรี ปัตตานี บุรีรัมย์ ศรีสะเกษ สุรินทร์ น่าน ขอนแก่น ชัยภูมิ พัทลุง พิษณุโลก สระแก้ว สุพรรณบุรี หนองบัวลำภู'.split()
def spans(q):
    import fitz
    m=q.rotation_matrix
    for b in q.get_text('dict')['blocks']:
        for ln in b.get('lines',[]):
            for t in ln['spans']:
                v=fitz.Rect(t['bbox'])*m
                yield round(v.x0,1),round(v.y0,1),t["font"],round(t["size"],1),t['text']

def old(file):
    import fitz
    cat=dict(x.split(' ',1)for x in sections.splitlines())
    out=[];names={};heads=[];prov='';section='';group=0;last=None
    with fitz.open(d/file)as pdf:
        assert len(pdf)==179
        for i,q in enumerate(pdf,1):
            entries=list(spans(q))
            # Full-width ruled cells, independent of wrapped text and commas.
            rules=sorted({round(r.y0,1)for shape in q.get_drawings()for r in [shape['rect']*q.rotation_matrix]
                          if r.x0<76 and r.x1>144 and r.height<2})
            for x,y,f,s,t in entries:
                if x<7 and y>=63 and s==11:
                    section=str(i);heads.append(section)
            for x,y,f,s,t in sorted(entries,key=lambda z:(z[1],z[0])):
                if y<74:continue
                if x<7 and s==10:
                    if t not in names:names[t]=provs[len(names)]
                    prov=names[t]
                if f!='Helvetica'or not 75<x<130:continue
                text=t.strip()
                note=''
                if x>77:
                    prefix={113:'ชบ',114:'ชบ',129:'รบ'}[i]
                    text=prefix+text
                    note='Provincial prefix read visually'
                if (i,text)==(71,'698/13107,16'):
                    text='698/13107,'
                if (i,text)==(71,'846/14395'):
                    text='16846/14395'
                    note='Wrapped 16 + 846/14395'
                line=max(v for v in rules if v<y+1)
                bottom=min(v for v in rules if v>y+1)
                assert line>=74 and y+7<=bottom,(i,y,line,bottom)
                if last!=(i,line):group+=1
                last=(i,line)
                if i==82 and text.startswith('20146/'):
                    note='Next token 20147/13813 clipped in PDF, excluded. Next visible cell is a different listing.'
                assert prov and section and '/'in text
                out.append(dict(key='H'+str(len(out)+1),pdf=i,y_pt=y,group='G'+str(group),
                    permit=text.rstrip(','),prov=prov,section=section,material=cat[section],note=note))
    assert heads==list(cat) and len(names)==len(provs)==57
    return out

# Search terms only. Preserve the exact DPIM string and separate intended uses.
words=dict(v.split(' ',1) for v in """ดีบุก tin
หินปูน limestone
ถ่านหิน coal
หินแกรนิต granite
หินอ่อน marble
รัตนชาติ gemstones
ทรายแก้ว glass sand
หินบะซอลต์ basalt
ยิปซัม gypsum
ดินขาว kaolin
แอนไฮไดรต์ anhydrite
เฟลด์สปาร์ feldspar
ดินซีเมนต์ cement clay
หินทราย sandstone
หินดินดาน shale
แบไรต์ barite
ฟลูออไรต์ fluorite
ควอรตซ์ quartz
วุลแฟรม tungsten
ดินมาร์ล marl
แมงกานีส manganese
แคลไซต์ calcite
โดโลไมต์ dolomite
เหล็ก iron
ทองคำ gold
เงิน silver
ตะกั่ว lead
สังกะสี zinc
พลวง antimony
ฟอสเฟต phosphate
เกลือหิน rock salt
ไพโรฟิลไลต์ pyrophyllite
ชีไลต์ scheelite
ทัลก์ talc
หินทราเวอร์ทีน travertine
หินไรโอไลต์ rhyolite
ดินเบา diatomite
หินแอนดีไซต์ andesite
หินไนส์ gneiss
เพอร์ไลต์ perlite
แมกนีไซต์ magnesite
ดินบอลเคลย์ ball clay
ดินเบนทอไนต์ bentonite
หินเกรย์แวก greywacke
ทองแดง copper
แอนทราไซต์ anthracite
ลิกไนต์ lignite
เซอร์คอน zircon
โมนาไซต์ monazite
อิลเมไนต์ ilmenite
โคลัมไบต์ columbite
แทนทาไลต์ tantalite
พลอย gem material
ไพไรต์ pyrite
บอลเคลย์ ball clay
โดโลไมท์ dolomite
ดินเหนียวสี coloured clay
หินแกรย์แวก greywacke
โพแทช potash
หินควอร์ตไซต์ quartzite
เบนทอไนต์ bentonite
หินอื่นๆ other rock
ดินทนไฟ refractory clay
ดิกไคต์ dickite
โครไมต์ chromite
โดโลมิติกไลม์สโตน dolomitic limestone
อีเมอรี่ emery
แอนดีไซต์ andesite
หินเดไซต์ dacite
หินทรายแป้ง siltstone
หินนาคกระสวย หินนาคกระสวย
หินกรวดเหลี่ยม breccia
หินทัฟฟ์ tuff
หินเซอร์เพนทีนไนต์ serpentinite
แกรไฟต์ graphite
ตะกรัน slag
ซีโนไทม์ xenotime
ลูโคซีน leucoxene
รูไทล์ rutile
การ์เนต garnet
หินฮอร์นเฟลส์ hornfels""".splitlines())
def materials(label):
    found=[]
    for token in sorted(words,key=len,reverse=True):
        if token in label:
            found.append(words[token])
            label=label.replace(token,' ')
    return ', '.join(dict.fromkeys(found))
status={'สิ้นอายุ':'Expired','มีอายุ':'In force','ต่ออายุ':'Renewal','คืนสิทธิ์':'Rights returned','เพิกถอน':'Revoked','':'Unspecified'}
def iso(s):
    day,mo,yr=s.split()
    n='ม.ค. ก.พ. มี.ค. เม.ย. พ.ค. มิ.ย. ก.ค. ส.ค. ก.ย. ต.ค. พ.ย. ธ.ค.'.split().index(mo)+1
    return datetime.date(int(yr)-543,n,int(day)).isoformat()

def national(pages):
    from lxml import html
    out=[]
    for n in pages:
        q=html.fromstring((d/('fin%d.html'%n)).read_text('utf8'))
        for tr in q.xpath('//tbody/tr'):
            fields=[norm(t.text_content())for t in tr.xpath('td')]
            assert len(fields)==18
            flag=bool(tr.xpath('td[18]/a/@href'))
            out.append((fields[:16],flag))
    return out

def register(names):
    # Exclude natural-person and contact fields. Only selected corporate-name leads.
    rows=national(range(1,19))
    assert len(rows)==len({v[1]for v,f in rows})==3578
    assert [int(v[0]) for v,f in rows]==list(range(1,3579))
    ran=[v[1:]for v,f in national([85])]
    assert len(ran)==55 and ran==[v[1:]for v,f in rows if v[5]=='ระนอง']
    prov={v[2]:v[0]for v in names.values()}
    codes=defaultdict(list)
    for k,v in names.items():
        if len(v)==9:codes[v[2],v[5],v[8]].append(k)
    out=[]
    for v,f in rows:
        i,no,request,holder,_,p,a,s,goods,start,end,rai,ngan,wah,tsic,tag=v
        area=int(rai.replace(',',''))*1600+int(ngan)*400+int(wah)*4
        loc=codes[p,a,s]
        loc=loc[0]if len(loc)==1 else ''
        label=names[loc][7]+' · '+names[loc][4] if loc else ''
        corp='Akara Resources'if holder=='บมจ.อัครา รีซอร์สเซส'else ''
        if no=='30160/16062':
            assert 'ศิลาชัย' in holder
            corp='Silachai'
        if no in ('25342/16601','25359/16602','25361/16603'):
            assert 'มินเนอรัล' in holder
            corp='Mineral Resources Development'
        if no=='25352/16599':
            assert 'สิน - ประดิษฐ์'in holder
            corp='เหมืองแร่สิน-ประดิษฐ์'
        if goods:assert materials(goods),goods
        out.append(dict(key='F'+i,permit=no,application=request,province=prov[p],prov=p,district=a,tambon=s,
            code=loc,place=label,materials=materials(goods),thai=goods,issued=iso(start),expires=iso(end),
            rai=rai,ngan=ngan,wah=wah,area_m2=area,tsic=tsic,status=status[tag],status_th=tag,
            page=(int(i)-1)//200+1,line=(int(i)-1)%200+1,ranong_row=ran.index(v[1:])+1 if p=='ระนอง'else '',company_lead=corp))
    return out

def history(older,rights):
    by={t['permit']:t for t in rights}
    for t in older:
        other=by.get(t['permit'])
        review=''
        if other and t['prov']!=other['prov']:
            if t['permit']=='25134/14245':
                review='Songkhla heading and Thepha address disagree with Loei. Hold identity.'
            elif t['pdf']==78:
                review='Printed once under Phichit and again in a grouped Thai Dong listing. Keep both mentions.'
            elif t['pdf']==46:
                review='Address names Prachin Buri. The province grouping differs.'
            elif t['pdf']in (108,109):
                review='Address names Kanchanaburi. The province grouping differs.'
            else:raise ValueError(t)
        t.update(number_match=other['key'] if other else '',review=review)
    return older

# Consultation PDF 5. Pixel origin is the top-left of a fixed review crop.
# Each control is x,y,easting km,northing km. The interior checks do not enter the fit.
corners=[(125,119,460,1100),(959,123,467,1100),(121,834,460,1094),(955,833,467,1094)]
checks=[(482,239,463,1099),(243,358,461,1098),(838,478,466,1097),(362,597,462,1096),(600,715,464,1095)]
traces={
 '25361':[(612,251),(677,271),(672,288),(672,328),(643,328),(641,332),(663,365),(642,374),(620,368),(602,348),(609,328),(592,290)],
 '25359':[(677,271),(732,271),(711,356),(689,350),(641,332),(643,328),(672,328),(672,288)],
 '25342':[(732,271),(755,273),(757,280),(780,280),(781,290),(754,313),(746,331),(752,349),(742,359),(711,356)]}
# Thai numerals on PDF 1 and cross-references on PDF 5. The separate committee decision
# has an application and area, but no equivalent magenta footprint.
papers=[
 ('25361','1/2560','2017-01-20',[295,3,61],630,301,'West'),
 ('25359','2/2558','2015-08-28',[190,3,25],694,303,'Middle'),
 ('25342','4/2550','2007-11-19',[142,2,21],746,301,'East'),
 ('25352','9/2552','2009-10-26',[299,3,96],0,0,'Separate decision')]

def survey(rights):
    import numpy as np, pyproj, shapely as sh, pyogrio
    from fitz import Matrix,Rect,open as doc
    with doc(l.d/'hat.pdf')as pdf:
        pix=pdf[4].get_pixmap(matrix=Matrix(2.13,2.13),clip=Rect(58,210,546,615))
        assert (pix.x,pix.y,pix.width,pix.height)==(123,447,1040,863),(pix.x,pix.y,pix.width,pix.height)
    num=np.array([[x,y,1]for x,y,e,n in corners])
    target=np.array([[e*1000,n*1000]for x,y,e,n in corners])
    mat=np.linalg.lstsq(num,target,rcond=None)[0]
    def utm(x,y):return np.array([x,y,1])@mat
    out=[]
    for x,y,e,n in corners+checks:
        err=np.linalg.norm(utm(x,y)-[e*1000,n*1000])
        out.append(dict(x=x,y=y,e_m=e*1000,n_m=n*1000,role='control'if len(out)<4 else 'check',error_m=round(float(err),1)))
    table('grid',out)
    conv=pyproj.Transformer.from_crs(32647,4326,always_xy=True)
    # Locate the selected symbol within the published admin unit.
    path='/vsizip/'+(l.d/'th.zip').resolve().as_posix()+'/tha_admin_boundaries.gdb'
    _,_,w,_=pyogrio.raw.read(path,layer='tha_admin3',where="adm3_pcode='THA.069.001.007'")
    unit,=sh.from_wkb(w)
    items=[]
    for marker,app,date,dim,x,y,side in papers:
        t,=[t for t in rights if t['permit'].split('/')[0]==marker and t['application']=='รน'+app]
        assert t['code']=='THA.069.001.007'and t['materials']=='kaolin'
        area=dim[0]*1600+dim[1]*400+dim[2]*4
        row=dict(key=marker,application=app,applied=date,rai_ngan_wah='-'.join(map(str,dim)),application_m2=area,
            permit=t['permit'],record=t['key'],issued=t['issued'],grant_m2=t['area_m2'],delta_m2=int(t['area_m2'])-area,
            location=side,site='',x='',y='',utm_e='',utm_n='',lon='',lat='',trace='',sketch_m2='')
        if x:
            poly=sh.Polygon([utm(*xy)for xy in traces[marker]])
            e,n=utm(x,y)
            assert poly.is_valid and poly.contains(sh.Point(e,n))
            lon,lat=conv.transform(e,n)
            assert unit.contains(sh.Point(lon,lat))
            assert not unit.contains(sh.Point(*pyproj.Transformer.from_crs(32648,4326,always_xy=True).transform(e,n)))
            row.update(site='RAN-'+marker,x=x,y=y,utm_e=round(e),utm_n=round(n),lon=round(lon,5),lat=round(lat,5),
                       trace=pack(traces[marker]),sketch_m2=round(poly.area))
        items.append(row)
    table('plans',items)

# Table cells keyed by printed ordinal. Blank Tm and salinity are paired blanks.
# Tm and salt here in tenths for compact transcription. Sign is restored below.
samples={
 9:[(1,'Q','Hbx-2IV','Q4'),(5,'Q','Qs-4','Q5'),(12,'A','A14-1','A4'),(26,'A','A14-2','A4'),
    (37,'A','A14-3','A4'),(50,'B','BC-1','B4')],
 12:[(1,'N','N-1',''),(21,'N','N-1-1',''),(26,'N','N-1-2',''),(29,'N','N-1-4',''),
     (40,'N','N-1-5',''),(46,'N','N-1-6',''),(51,'N','N-1-6',''),(54,'N','N-1','')]}
cells={
 9:"""89/5/2 112/7/8 123/10/16 137 86/6/3 107 140 141/12/22 144 145/11/19
150 235/17/9 263/18/10 272/9/2 255/8/1 251/8/1 224/9/2 240/21/13 269/19/11 262/16/8
241/22/14 257/8/1 257/23/15 262/17/9 270/8/1 281/22/14 278/13/6 286/15/7 285/12/5 259/13/6
286/16/8 306/9/2 220/8/1 135/23/15 135/17/9 133/8/1 135/22/14 131/13/6 130/15/7 104/13/6
89/22/14 71/21/13 102/20/12 151/18/10 143/25/17 145/23/15 153/16/8 150/17/9 155/11/4 253/10/5
310/9/3 241/10/5 177/8/2 129/9/3 167/8/2 245/11/6 180/23/25 274/10/5 212/21/22 164/9/3""",
 12:"""263/10/5 267/19/19 258/30/36 311/11/6 235/14/11 264/11/6 278/12/8 294/18/17 226/16/14 330/15/13
231/18/17 235/22/23 219/11/6 330/14/11 351/14/11 230/19/19 400/16/14 450/19/19 104/29/34 97/26/29
376/14/11 321/10/5 321/28/33 332/32/39 248/18/17 347/33/40 323/9/3 333/12/8 322/12/8 341/10/5
331/29/34 319/31/37 366/26/29 207/7/1 312/10/5 307/12/8 317/12/8 284/19/19 279/12/8 347/18/18
348/12/8 323/10/5 333/13/9 376/30/36 273/12/8 369/9/3 322/28/33 356/14/11 319/10/5 309/11/6
326/350/439 308/347/424 450/350/431 405/305/332 222/309/340 320/329/383 300/360/456"""}
flags='VLVLVLLVVV VLLVLVLVVV LLVVLVLLVV LLVVVVVVVL LLLVLVLLLL DDDDDDD'.replace(' ','')
def fluid():
    from suyoc import melt
    out=[]
    for k in (9,12):
        for i,s in enumerate(cells[k].split(),1):
            th,*v=s.split('/')
            start,zone,sample,stage=next(t for t in reversed(samples[k])if t[0]<=i)
            phase=('V'if i in (50,53,55,57)else 'LV')if k==9 else flags[i-1]
            tm=salt=calc=diff=test=''
            if v:
                tm='%.1f'%(int(v[0])*(1 if phase=='D'else -1)/10)
                salt='%.1f'%(int(v[1])/10)
                if phase!='D':
                    calc='%.3f'%melt(tm)
                    diff='%.3f'%(float(calc)-float(salt))
                    test='Outside'
                    if melt(float(tm)+.1)-.05<=float(salt)<=melt(float(tm)-.1)+.05:test='Overlap'
                    if round(melt(tm),1)==float(salt):test='Same to 0.1'
            out.append(dict(key='T%d-%d'%(k,i),pdf=72 if k==9 else 93,table=k,number=i,locality=zone,
                sample=sample,first_row=start,stage=stage,phase=phase,origin='S',Th_C=th,Tm_C=tm,
                wt_pct_NaCl_eq=salt,binary_if_ice=calc,binary_minus_reported=diff,sensitivity=test))
    return out

def glyphs():
    import fitz,cv2,numpy as np
    def readimg(doc,n):
        pix=fitz.Pixmap(doc,doc[n-1].get_images()[0][0])
        img=np.frombuffer(pix.samples,np.uint8).reshape(pix.height,pix.width,3).mean(axis=2)
        count,_,comp,_=cv2.connectedComponentsWithStats(np.uint8(img<167))
        return img,[tuple(int(v)for v in row)for row in comp[1:] if row[4]>8]
    with fitz.open(d/'ct.pdf')as doc:
        groups=[];counts=Counter()
        for no in (72,93):
            im,c=readimg(doc,no)
            rows=[r for r in fluid()if r['pdf']==no]
            cols=[465,590,722,857,1013] if no==72 else [190,304,423,550,700]
            top,dy=(135,27.3)if no==72 else (114,24.83)
            for i,t in enumerate(rows):
                y0=top+i*dy
                for j,k in enumerate(['number','Th_C','Tm_C','wt_pct_NaCl_eq','phase']):
                    digits=re.sub('[.\\-]','',str(t[k]))+('S'if j==4 else '')
                    comp=sorted((x,y,w,h) for x,y,w,h,_ in c if abs(y+h/2-y0)<12 and abs(x+w/2-cols[j])<39 and 12<h<23)
                    assert len(comp)==len(digits),(t['key'],j,digits,comp)
                    for char,(x,y,w,h) in zip(digits,comp):
                        a=cv2.resize(im[y:y+h,x:x+w],(12,18))
                        groups.append((t['key'],k,char,(255-a).flatten().astype('float32')))
                    counts[k]+=len(digits)
    # Leave the entire row out of the reference set. This checks consistency of
    # individual glyphs, not decimal placement, sign, identity or interpretation.
    labels=np.array([c for r,k,c,v in groups])
    values=np.stack([v for r,k,c,v in groups])
    ids=np.array([r for r,k,c,v in groups])
    score=values@values.T
    sq=np.diag(score)
    gap=sq[:,None]+sq[None,:]-2*score
    gap[ids[:,None]==ids[None,:]]=np.inf
    near=labels[gap.argmin(axis=1)]
    bad=[(r,k,c,z)for (r,k,c,v),z in zip(groups,near)if c!=z]
    assert not bad,(len(bad),bad[:10])
    print('Readback',counts,len(labels))
# Summary of the author's local sequences. These are independent ordering systems.
def science():
    seq="""Q1|53|Microcrystalline quartz, pyrite and electrum with minor sulphides. Banded or brecciated.|Q2 and Q3 cut Q1 in Fig. 4.1a (PDF 55).
Q2|53|Banded quartz with subordinate calcite, illite, adularia, pyrite and chalcopyrite.|Its order relative to Q3 follows the stage labels alone.
Q3|53|Chalcedonic and mosaic quartz. Pyrite and electrum on the mosaic texture.|Q4 cuts both Q3 and Q1 in Fig. 4.1b.
Q4|54|Brecciated quartz and calcite. Electrum and sulphides with laumontite, illite and chlorite.|Flamboyant quartz precedes comb texture. See also PDF 53 for the assemblage.
Q5|54|Early greenish quartz bands give way to calcite-rich bands.|Calcite veins cut Q4. The quartz band precedes calcite in Fig. 4.1c–d.
A1|59|Grey quartz with dendritic pyrite, chalcopyrite, sphalerite and electrum.|A4 barite veinlets cut the gold-bearing A1 quartz.
A2|59|Comb quartz grows perpendicular to the vein wall, with illite, adularia, calcite, pyrite and chalcopyrite.|The sequence follows the author's five stages.
A3|59|Quartz with mosaic and comb textures. Trace calcite, illite, adularia, chlorite, pyrite and electrum.|The list alone gives no order within the assemblage.
A4|59|Quartz and calcite stockworks with barite, dolomite, base-metal sulphides and electrum.|Barite cuts A1. The text continues onto PDF 60 and describes electrum inclusions in pyrite.
A5|60|Calcite-rich veinlets close the stated sequence.|No inclusion measurement assigned to A5 in Table 9.
B1|65|Grey microcrystalline quartz, fine pyrite and subordinate electrum and sulphides.|B stages follow the author's crosscutting interpretation.
B2|65|Medium to coarse comb quartz with minor carbonates, chlorite, adularia and sulphides.|No within-stage order assigned.
B3|65|Mosaic quartz with trace dolomite, calcite, chlorite, adularia and pyrite.|No within-stage order assigned.
B4|65|Microcrystalline or feathery quartz and dolomite stockworks with calcite, clays and sulphides.|Table 9 assigns the BC-1 sample to this stage.
B5|65|Dolomite dominates veins with minor calcite and quartz.|This late stage is dolomite-rich, unlike A5.
NA|88|Granodiorite porphyry. Quartz, chlorite, illite, molybdenite, pyrite and chalcopyrite.|First in the author's Cu–Mo sequence.
NB|88|Granodiorite porphyry. Quartz, chlorite, illite, chalcopyrite and pyrite.|No molybdenite in the stated B list.
NC|88|Granodiorite porphyry. Quartz, chlorite, illite, chalcopyrite, pyrite, sphalerite and pyrrhotite.|The pyrrhotite association also occurs in D.
ND|88|Altered andesite. Quartz, chlorite, pyrite, chalcopyrite, sphalerite and pyrrhotite.|Type D vein and D inclusion code denote different things.
NE|88|Altered andesite. Quartz and epidote.|Last in the author's Cu–Mo sequence."""
    table('growth',[dict(key=k,locality=k[0],pdf=page,minerals=minerals,limit=note)
                    for k,page,minerals,note in (s.split('|')for s in seq.splitlines())])
    table('inclusions',fluid())

source_files=['fin%d.html'%i for i in [*range(1,19),85]]+['catalog.json','minegov.pdf','mine55.pdf','survey.pdf','env.pdf','ct.pdf','ct.json']
shared=['hat.pdf','rhr.pdf','th.zip']
pdfs={'hat':[1,5],'rhr':[1,3],'survey':[155],'env':[1,46],
      'ct':[1,53,54,55,59,60,65,71,72,73,88,91,92,93,97],
      'minegov':[1,18,25,34,36,46,71,78,82,95,108,109,113,114,129,179]}
def sources():
    import fitz
    rows=[]
    for f in source_files+shared:
        base=l.d if f in shared else d
        b=(base/f).read_bytes()
        if f=='th.zip':
            assert sha(b)==next(t['sha256'] for t in l.read('sources') if t['file']==f)
        rows.append(dict(key=f,url=(base/(f+'.url')).read_text('utf8').strip(),bytes=len(b),sha256=sha(b)))
    table('sources',rows)
    out=[]
    for k,ns in pdfs.items():
        with fitz.open((l.d if k+'.pdf'in shared else d)/(k+'.pdf'))as pdf:
            for n in ns:
                pix=pdf[n-1].get_pixmap(colorspace=fitz.csRGB,alpha=False)
                out.append(dict(file=k+'.pdf',pdf=n,width=pix.width,height=pix.height,rgb_sha256=sha(pix.samples),pymupdf=fitz.VersionBind))
    table('pages',out)
    assert json.loads((d/'ct.json').read_bytes())['metadata']['item_10006_date_granted_41']['attribute_value_mlt'][0]['subitem_dategranted']=='2015-03-22'

def admin():
    import pyogrio
    path='/vsizip/'+(l.d/'th.zip').resolve().as_posix()+'/tha_admin_boundaries.gdb'
    fields=['adm'+str(level)+'_'+v for level in (1,2,3) for v in ('pcode','name','name1')]
    m,_,_,a=pyogrio.raw.read(path,layer='tha_admin3',columns=fields,read_geometry=False)
    labels=list(zip(*(a[list(m['fields']).index(k)]for k in fields)))
    assert len(labels)==7425
    return {r[6]:r for r in labels}
def poppler():
    import subprocess
    # Poppler reports these coordinates in the rotated, visible page space.
    xml=subprocess.check_output(['pdftotext','-q','-bbox',str(d/'minegov.pdf'),'-']).decode()
    actual=[]
    for i,page in enumerate(xml.split('<page ')[1:],1):
        for x,y,num in re.findall(r'<word xMin="([0-9.]+)" yMin="([0-9.]+)"[^>]*>([^<]+)</word>',page):
            if not (75<float(x)<130 and 74<float(y)<565 and re.search(r'\d+/\d+',num)):continue
            actual.append((i,round(float(y),2),num.rstrip(',')))
    actual.sort()
    # PDF 82 has an extra token below a clipping path. It is absent in the rendered cell.
    assert actual.count((82,425.94,'20147/13813'))==1
    actual.remove((82,425.94,'20147/13813'))
    visible=read('history')
    assert len(actual)==len(visible)==1640
    for t,(i,y,num)in zip(visible,actual):
        assert str(i)==t['pdf'] and abs(float(t['y_pt'])-y)<3
        if i==71:num={'698/13107,16':'698/13107','846/14395':'16846/14395'}.get(num,num)
        if i in (113,114,129)and '.'in num:num=('รบ'if i==129 else 'ชบ')+num[num.index('.'):]
        assert num==t['permit'],(t,num)
    for k,n,anchors in [
        ('survey',155,['L7018','WGS84','Zone47']),('ct',54,['earlyandlate','calcite']),
        ('ct',55,['cutquartzveinsofStageQ4']),('ct',59,['Bariteoccurs','StageA1']),
        ('ct',65,['StageB4','StageB5']),('ct',71,['10002L','secondary','105°Cto295°C']),
        ('ct',72,['Table9','blankmeansnodata']),('ct',88,['earlytolater','granodiorite']),
        ('ct',91,['secondary','halite','45.6']),('ct',93,['Table12','quartzveinlets'])]:
        text=subprocess.check_output(['pdftotext','-q','-f',str(n),'-l',str(n),'-enc','UTF-8',str(d/(k+'.pdf')),'-']).decode()
        for a in anchors:assert a in re.sub(r'\s','',text),(k,n,a)
    print('Poppler matched map system, secondary origin, growth and inclusion anchors.')

def build(original=False):
    if original:
        sources()
        rights=register(admin())
        table('rights',rights)
        first=old('minegov.pdf')
        assert first==old('mine55.pdf')
        table('history',history(first,rights))
        survey(rights)
        glyphs()
    science()
    a={k:read(k)for k in 'sources rights history grid plans growth inclusions'.split()}
    import namyuen
    a['ubon']=namyuen.build(original,a['rights'])
    y=a['rights'];x=a['history'];v=a['inclusions'];plans=a['plans']
    assert len(y)==len({t['permit']for t in y})==3578
    assert all(t['issued']<=t['expires']and t['status']==status[t['status_th']]for t in y)
    assert len({t['province']for t in y})==64 and sum(bool(t['code'])for t in y)==3446
    assert Counter(t['status']for t in y)=={'In force':873,'Renewal':98,'Unspecified':69,'Expired':2529,'Rights returned':6,'Revoked':3}
    assert sum(t['code']=='THA.069.001.007'for t in y)==23
    assert len(x)==1640 and len({t['permit']for t in x})==1369
    assert len({t['group']for t in x})==1364 and len({t['section']for t in x})==50
    assert sum(bool(t['number_match'])for t in x)==1584 and len({t['permit']for t in x if t['number_match']})==1316
    assert sum(bool(t['review'])for t in x)==14 and len({t['permit']for t in x if t['review']})==12
    assert len(plans)==4 and sum(bool(t['site'])for t in plans)==3 and [int(t['delta_m2'])for t in plans]==[-104348,0,0,0]
    assert len(a['grid'])==9 and max(float(t['error_m'])for t in a['grid'])<17
    assert len(v)==117 and len({t['key']for t in v})==117 and len(a['growth'])==20
    assert Counter(t['sensitivity']for t in v)=={'':12,'Overlap':2,'Outside':102,'Same to 0.1':1}
    assert sum(bool(t['wt_pct_NaCl_eq'])for t in v)==112 and sum(t['phase']=='D'for t in v)==7
    assert len(read('pages'))==sum(map(len,pdfs.values()))
    # No new inventory records are merged into the core mine table.
    put('.json',(pack(a)+'\n').encode())
    print('Ranong · 3578 rights, 1640 historical mentions, 3 application references, 20 local stages and 117 secondary inclusions')

def verify(data,records,manifest,original):
    build(original)
    assert hashes()==manifest['ranong_audits']

if __name__=='__main__':
    assert '--write'not in sys.argv or '--sources'in sys.argv
    build('--sources'in sys.argv)
    if '--poppler'in sys.argv:poppler()
