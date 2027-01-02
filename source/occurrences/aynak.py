"""Afghan mine and quarry register, locality tests and Aynak fluid evidence."""
from pathlib import Path
from collections import Counter,defaultdict
import json,io,math,zipfile,sys,csv,re
from disc import root,ref,sha
from lampang import pack
d=Path('atlas36/af53')
read=lambda s:ref('Aynak-'+s)
norm=lambda s:' '.join(s.split())
def put(s,raw):
    p=root/('Vugg-Aynak'+s)
    if '--write' in sys.argv:p.write_bytes(raw)
    assert p.read_bytes()==raw,p
def table(k,rows):
    io1=io.StringIO()
    w=csv.DictWriter(io1,fieldnames=rows[0],lineterminator='\n')
    w.writeheader();w.writerows(rows)
    put('-'+k+'.csv',io1.getvalue().encode())
def sources():
    import fitz
    inputs=[];pages=[]
    for f in 'yr.pdf 2016.pdf af.json adm.zip oft.xls of.pdf bakh.pdf pan.pdf gia.pdf jeg.pdf aymap.pdf ay.pdf ay.xml ays.zip fp.pdf'.split():
        raw=(d/f).read_bytes()
        inputs.append(dict(key=f,url=(d/(f+'.url')).read_text('utf8').strip(),bytes=len(raw),sha256=sha(raw)))
        if f.endswith('.pdf'):
            with fitz.open(d/f)as doc:
                for p in doc:
                    pages.append(dict(file=f,pdf=p.number+1,pymupdf=fitz.VersionBind,sha256=sha(norm(p.get_text()).encode())))
    table('sources',inputs);table('pages',pages)

def grid(doc):
    import bisect
    for n in range(5,13):
        p=doc[n-1]
        lines=sorted(set(round(t['rect'].y0,1)for t in p.get_drawings()if t['rect'].height<1 and 34<t['rect'].x0<37 and 70<t['rect'].width<90))
        words=p.get_text('words')
        for i,(y,b)in enumerate(zip(lines,lines[1:]),1):
            cells=[[]for _ in range(6)]
            for x,top,x1,bottom,w,*_ in words:
                if y<=(top+bottom)/2<b:cells[bisect.bisect([113.8,258.8,363.8,468.9,536.35],x)].append(w)
            yield f'{n}-{i:02}',y,[' '.join(c)for c in cells]
def resolved(doc):
    prev=['']*4
    label=None
    for k,y,row in grid(doc):
        if not row[1]or k=='5-01':continue
        raw=row[:4];filled=[(prev[i]if v.lower()=='do.'else v)for i,v in enumerate(raw)]
        prev=filled
        yield k,filled+row[4:]

def key(s):return ''.join(c for c in s.casefold()if c.isalnum())
def signature(operator,name,place):
    party=operator.removesuffix(' (Karimzai Group, 100%)')
    facility=name.replace('Mine at ','Mine in ').replace('District1','District')
    return tuple(map(key,(party,facility,place)))

def districts():
    import shapely as sh
    with zipfile.ZipFile(d/'adm.zip')as z:
        features=json.loads(z.read('afg_admin2.geojson'))['features']
    areas={}
    for feature in features:
        t=feature['properties']
        g=sh.from_geojson(json.dumps(feature['geometry']))
        assert g.is_valid and t['adm2_pcode']not in areas
        areas[t['adm2_pcode']]=(t['adm1_name'],t['adm2_name'],g)
    assert len(areas)==457
    return areas

def locate(areas,province,place):
    # Explicit spelling candidates within the declared province. Never geocode a district centre.
    variants="""Kash=Khash
Kuran Wa Munjan=Koran Wa Monjan
Dahdadi=Dehdadi
Nahar Shahi=Nahr-e-Shahi
Nahri Shahi=Nahr-e-Shahi
Kohmard=Kahmard
Shibar=Shebar
Shiber=Shebar
Andakhoy=Andkhoy
Pashtoonkot=Pashtun Kot
Dishu=Disho
Anjil=Injil
Chest Sharif=Chesht-e-Sharif
Ghorian=Ghoryan
Zandjan=Zindajan
Char Asyab=Chahar Asyab
Istalif=Istalef
Khak Jabbar=Khak-e-Jabar
Sorobi=Surobi
Nish=Neash
Nejrab=Nijrab
Qarghayi=Qarghayee
Puli Alam=Pul-e-Alam
Day Mirdad=Daimirdad
Nirkh=Nerkh
Saydabad=Sayedabad
Dara Momand=Momand Darah
Shirzad=Sherzad
Sara Rod=Surkh Rod
Hesa Awal=Hesa-e-Awal
Jabel Seraj=Jabal Saraj
Kohi Safi=Koh-e-Safi
Sheikh Ali=Shekh Ali
Chah Aab=Chah Ab
Tarinkot=Tirenkot
Tirin Kut=Tirenkot
Tarnak Aw Jaldak=Tarnak Wa Jaldak
Qala-I-Naw=Qala-e Naw"""
    alias=dict(line.split('=')for line in variants.splitlines())
    province={'Jowzjan':'Jawzjan','Panjshir':'Panjsher'}.get(province,province)
    assert any(pr==province for pr,_,_ in areas.values()),province
    text=place.replace('Distirct','District')
    if ' District'not in text:return province,'','','No district label'
    label=text.split(' District')[0].split(', ')[-1]
    target=alias.get(label,label)
    hits=[k for k,(pr,di,_)in areas.items()if pr==province and key(di)==key(target)]
    if len(hits)!=1:return province,label,'','District unresolved'
    code=hits[0]
    return province,label,code,('Name match'if label==areas[code][1]and text==place else 'Spelling candidate')

def register(areas):
    import fitz
    with fitz.open(d/'yr.pdf')as doc:
        raw={k:(y,r)for k,y,r in grid(doc)}
        full=dict(resolved(doc))
        assert len(raw)==241 and len(full)==233
    ledger=[v for v in ref('Yearbook')if v['code']=='AF']
    vault=defaultdict(list)
    for t in ledger:vault[signature(t['operator'],t['name'],t['place'])].append(t)
    out=[]
    for k,(spec,operator,name,place,value,unit)in full.items():
        y,original=raw[k]
        matched=vault[signature(operator,name,place)]
        assert len({t['facility']for t in matched})<=1
        tag=matched[0]if matched else {}
        basis='Operator, facility and place'
        if not matched:basis='Outside extraction register'
        elif len(matched)>1:basis='Same ID on two rows. Product basis from PDF only'
        elif operator!=tag['operator']:basis='Ownership suffix or typography'
        elif name.replace('District1','District')!=tag['name']:basis='Compare facility wording'
        province=place.split(', ')[-1].removesuffix(' Province')
        prov,label,code,status=locate(areas,province,place)
        named=name.replace('Distirct','District').replace('District1','District')
        alt=named.split(' in ')[-1].split(' of ')[-1][:-9]if named.endswith(' District')else ''
        other=''
        if alt and label and key(alt)!=key(label):
            other=locate(areas,province,alt+' District')[2]
            status='Name and location disagree'
        else:alt=''
        group='Chromite'if spec in ('Cr content','Gross weight')else 'Talc'if spec in ('Processed','[Unspecified]')else spec.split(',')[0]
        kind='Quarry'if name.startswith('Quarr')else 'Mine'if matched else 'Plant or mill'
        if k in ('6-02','6-03'):group='Lapis lazuli'
        out.append(dict(key=k,pdf=k.split('-')[0],band=int(k.split('-')[1]),top=y,commodity=group,basis=spec,operator=operator,
            facility=name.replace('District1','District'),place=place,kind=kind,capacity=value,unit=unit,
            inactive=int(name.endswith('District1')),shared=value.split('C')[-1]if 'C'in value else '',
            province=prov,district=label,code=code,other=alt,other_code=other,check=status,
            yearbook=tag.get('facility',''),entries=' '.join(t['entry']for t in matched),site=tag.get('site',''),comparison=basis,
            printed=pack(original),sha256=sha(pack(original).encode())))
    assert set(t['entry']for t in ledger)=={j for v in out for j in v['entries'].split()}
    table('facilities',out)
    print(Counter(v['kind']for v in out),Counter(v['check']for v in out))
    regions=[]
    for k,(pr,di,g)in sorted(areas.items()):
        matches=[t for t in out if t['code']==k and not t['other']]
        conflicts=[t for t in out if t['other']and k in (t['code'],t['other_code'])]
        regions.append(dict(key=k.replace('.','-'),code=k,province=pr,name=di,entries=len(matches),
            ids=len({t['yearbook']for t in matches if t['yearbook']}),conflicts=len(conflicts)))
    table('districts',regions)

def context(areas):
    import shapely as sh
    # Schematic SVG geometry only. Keep source geometries intact for covers tests.
    cache={}
    districts=read('districts')
    places=read('facilities')
    provinces=[]
    shapes=[]
    for i,(k,(pr,di,g))in enumerate(areas.items()):
        simple=g.simplify(.016,preserve_topology=True)
        def shape(geom):
            polys=geom.geoms if geom.geom_type=='MultiPolygon'else [geom]
            return [[[round((x-59)*1000*.83),round((39-y)*1000)]for x,y in poly.exterior.coords]for poly in polys]
        shapes.append(dict(key=k.replace('.','-'),lines=pack(shape(simple))))
        cache.setdefault(pr,[]).append(g)
    for pr,geoms in cache.items():
        geom=sh.union_all(geoms).simplify(.045,preserve_topology=True)
        members=[v for v in places if v['province']==pr]
        ids={v['yearbook']for v in members if v['yearbook']}
        zones=[v for v in districts if v['province']==pr]
        provinces.append(dict(key=zones[0]['key'][:7],name=pr,districts=len(zones),entries=len(members),
            facilities=len(ids),placed=len({t['yearbook']for t in members if t['site']}),
            mines=sum(v['kind']=='Mine'for v in members),quarries=sum(v['kind']=='Quarry'for v in members),
            conflicts=sum(bool(v['other'])for v in members),shape=pack(shape(geom))))
    table('bounds',shapes);table('provinces',provinces)

def stations(areas):
    import shapely as sh,pyproj,xlrd,fitz
    sheet=xlrd.open_workbook(d/'oft.xls').sheet_by_index(0)
    legacy={int(t['row']):t for t in ref('Afghanistan')}
    points=[]
    def add(k,title,x,y,src,where,kind,note,other='',old='',new='',site='',original=''):
        ids=[code for code,(_,_,g)in areas.items()if g.covers(sh.Point(x,y))]
        assert len(ids)==1,(k,ids)
        pr,di,_=areas[ids[0]]
        points.append(dict(key=k,name=title,lon=f'{x:.7f}',lat=f'{y:.7f}',raw=original,region=pr,district=di,code=ids[0],
            source=src,locator=where,category=kind,note=note,compare=other,metres='',old=old,facility=new,site=site))
    for n,material,new,note in [
      (96,'fluorite','5-25','The old province is Oruzgan. Today this coordinate falls in Neash, Kandahar. The 2016 yearbook connects Amania with the Nesh deposit. No concession or pit boundary.'),
      (137,'emerald','5-28','The coordinate columns and the note give different longitudes. The mapped entry fits the district label. This favours the column for the locality only.'),
      (341,'ruby','5-29','Historic ruby and sapphire workings span a zone. The adjacent mica entry is a different commodity.'),
      (342,'muscovite','','Same name in the same district, yet the source identifies mica. Excluded as evidence for the ruby listing.'),
      (651,'lapis lazuli','6-02','Sary-Sang is a name and mineral candidate for the Sar-e-Sang area. Nine lapis zones are described. No individual licence identified.'),
      (84,'chalcopyrite','','Aynak spans multiple sectors. Sheet1 rows 85 and 86 give no separate southern or western position.')]:
        t=legacy[n]
        row=sheet.row_values(n-1)
        assert row[0]==t['name']and material in row[11].lower() and (row[4],row[5])==(t['latitude'],t['longitude'])
        add('R'+str(n),t['name']+' · '+material,float(row[16]),float(row[15]),'oft.xls','Sheet1 row '+str(n)+' · A, E–F, I, L, N, P–Q',
            'Historical reference',note,{341:'J1',342:'R341',137:'B2'}.get(n,''),t['site'],new,original=row[4]+' '+row[5])
    assert '69-30-00E'in sheet.cell_value(136,13)
    add('B2','Buzmal · alternative',69.5,35+28/60+35/3600,'oft.xls','Sheet1 N137','Coordinate conflict',
        'The note attributes this version to Kazmi and Snee. It differs from the longitude in F137. Do not average the two.','R137',new='5-28',original='35°28′35″ N 69°30′00″ E')
    with fitz.open(d/'jeg.pdf')as doc:
        passage=norm(doc[1].get_text())
        assert all(s in passage for s in ['1996','34°25’98','69°49’80','34°26’19','69°49’08'])
    add('J1','Jegdalek · upper endpoint',69+49/60+8/3600,34+26/60+19/3600,'jeg.pdf','2 · GPS survey, p. 111','Ruby and sapphire',
        'Bowersox surveyed the workings in 1996. The paper appeared in 2000. This endpoint at 2,000 m is readable. The lower endpoint prints 98 and 80 seconds. No line or lower pin.','R341',new='5-29',site='AYF-J1',original='34°26′19″ N 69°49′08″ E')
    for k,page,title,y,x,loc,detail in [
        ('S1',30,'Bagkhei · marble','34.34856','69.28179','Fig. 2A–18','Laminated marble at a prospect. Photo station only.'),
        ('S2',35,'Quartz and K-feldspar','34.422261','69.26019','Field description','The observers saw veins without signs of copper mineralization. A local negative observation.'),
        ('S3',39,'Meta-aplite dike','34.42783','69.26404','Fig. 2A–28','A felsic dike cuts amphibolite. The coordinate belongs to the dike photo, not the trench in the next figure.')]:
        with fitz.open(d/'aymap.pdf')as doc:
            assert y+'° N, '+x+'° E'in norm(doc[page-1].get_text())
        add(k,title,float(x),float(y),'aymap.pdf',str(page)+' · '+loc,'Geological station',detail,site='AYF-'+k,original=y+'° N '+x+'° E')
    for t in points:
        if t['compare']:
            v=next(p for p in points if p['key']==t['compare'])
            t['metres']=round(pyproj.Geod(ellps='WGS84').inv(*map(float,[t['lon'],t['lat'],v['lon'],v['lat']]))[2])
    table('positions',points)
    print([(t['key'],t['district'],t['metres'])for t in points])

def melt(t):return 1.78*t-.0442*t**2+.000557*t**3
def dissolve(t):
 g=t/100
 return 26.242+.4928*g+1.42*g**2-.223*g**3+.04129*g**4+.006295*g**5-.001967*g**6+.0001112*g**7

def studies():
    from lxml import etree
    tree=etree.parse(str(d/'ay.xml'))
    def content(t):return norm(' '.join(t.itertext()))
    tables=tree.xpath('//table-wrap')
    def rows(k):return [[content(c)for c in r]for r in tables[k-1].xpath('.//tr')]
    text=content(tree.getroot())
    assert all(k in text for k in ['0.000557','26.242','0.4928','0.04129','0.006295','0.001967','0.0001112'])
    q=rows(2)
    cores=[]
    for i,v in enumerate(q[1:],1):
        if len(v)==4:region=v[2]
        cores.append(dict(key=v[1],tr=i+1,area=region,depth_m=v[-1],thermometry=int(v[1]=='104-5')))
    table('cores',cores)
    fluids=[]
    for i,(phase,fm,ice,sol,th,s,note)in enumerate(rows(4)[1:],1):
        # Keep >400 as a threshold. No point estimate or extrapolation outside the table.
        eq='';cal=err=lo=hi=''
        if s=='?':check='Undetermined'
        else:
            if sol!='?':func=dissolve;T=float(sol.lstrip('>'));eq='2';tol=1
            else:func=melt;T=-float(ice.replace('−','-'));eq='1';tol=.2
            cal=round(func(T),5)
            if sol.startswith('>'):check='Threshold only'
            else:
                err=round(cal-float(s),5)
                lo,hi=sorted(round(func(T+j*tol),5)for j in (-1,1))
                check='Printed precision'if round(cal,1)==float(s)else 'Check rounding'
        flags=[]
        if sol!='?'and 'Sh'not in phase:flags.append('Dissolution temperature without Sh code')
        if sol!='?'and float(th)<float(sol.lstrip('>')):flags.append('Liquid–vapour event first')
        if note:flags.append(note)
        fluids.append(dict(key=f'F{i:02}',sample='104-5',pdf=16 if i<=10 else 17,xml_tr=i+1,type=phase,first_C=fm,ice_C=ice,
            dissolve_C=sol,liquid_vapour_C=th,salt_wt_pct_NaCl_eq=s,note=note,equation=eq,replay=cal,difference=err,
            at_precision_low=lo,at_precision_high=hi,check=check,flags=' / '.join(flags)))
    table('fluids',fluids)
    metals(rows(3))

def metals(data):
    from openpyxl import load_workbook
    from openpyxl.utils import get_column_letter as col
    with zipfile.ZipFile(d/'ays.zip')as z:
        raw=z.read('minerals-4485953-supplementary.xlsx')
    book=load_workbook(io.BytesIO(raw),read_only=True,data_only=True)
    b,c=[list(t.values)for t in book.worksheets[1:3]]
    book.close()
    head=c[1][3:16]
    def supports(v,a):
        return a<float(v[1:])if v.startswith('<')else abs(float(v)-a)<=0.500001*10**-len(v.partition('.')[2])
    def agrees(t,r):
        return all(supports(v,r[37+head.index(u)])for u,v in zip(data[1][3:],t[3:]))
    samples=[];cells=[]
    for tr,t in enumerate(data[2:38],3):
        (ci,r),=[(n,r)for n,r in enumerate(c[2:38],3)if agrees(t,r)]
        (bi,src),=[(n,v)for n,v in enumerate(b[9:],10)if v[4]==r[0]]
        total=sum(r[3:16])
        assert math.isclose(total/1000,r[16],rel_tol=1e-10)
        key=f'M{tr-2:02}'
        differences=[]
        for i,element in enumerate(head):
            j=b[0].index(element)
            amount=src[j]
            adopted=r[3+i]
            if amount!=adopted:
                assert amount=='<0.000'and adopted==.001
                differences.append(element)
            calc=100*adopted/total
            assert math.isclose(calc,r[37+i],abs_tol=1e-9)
            shown=t[data[1].index(element)]if element in data[1]else ''
            cells.append(dict(key=key+'-'+element,assay=key,element=element,raw_cell=col(j+1)+str(bi),ppb=amount,
                RSD=src[j+1],input_cell=col(4+i)+str(ci),used=adopted,normalized_cell=col(38+i)+str(ci),
                metal_percent=r[37+i],printed=shown,changed=int(amount!=adopted)))
        name='-'.join(s for s in t[1:3]if s)
        samples.append(dict(key=key,area=t[0],label=name,table3a_tr=tr,normalized=r[35],workbook_row=ci,
            mineral=r[2],raw_label=r[0],run=src[0],raw_row=bi,acquired=src[1].isoformat(),
            substituted=' '.join(differences),name_check=int(name!=r[35]),archive_member_sha256=sha(raw)))
    assert len({t['workbook_row']for t in samples})==len({t['raw_row']for t in samples})==36
    table('assays',samples);table('metals',cells)

def relations():
    data=[
        ('3703-3a','fp.pdf','11 · Fig. 7e','Intergrowth','Chalcopyrite','Bornite','Replacement possible. Compare the alternative in Fig. 4c of 2026.'),
        ('3703-3a','ay.pdf','8 · Fig. 4c','Alternatives','Chalcopyrite','Bornite','Exsolution or replacement. Reused image, no new independent replication.'),
        ('3703-4','fp.pdf','11 · Fig. 7f','Replacement','Pyrite and bornite','Chalcopyrite','The relative age of the first two phases remains open.'),
        ('304-2','fp.pdf','11 · Fig. 7h','Replacement','Pyrite and bornite','Chalcopyrite','Also 2026 Fig. 4d. Same observation.'),
        ('2901-3','ay.pdf','8 · Fig. 4e','Replacement','Pyrite','Chalcopyrite','Local relationship in reflected light.'),
        ('1001-2','fp.pdf','11 · Fig. 7c','Crosscutting','Host fabric','Pyrite veins','Also 2026 Fig. 4f. Restricted to the vein generation.'),
        ('301-3','fp.pdf','11 · Fig. 7g','Possible exsolution','Chalcopyrite','Bornite','The texture admits more than one process.'),
        ('301-3','fp.pdf','12 · Fig. 8a','Possible replacement','Bornite','Chalcopyrite','The authors use residual islands to suggest partial replacement. Different field of view.'),
        ('3901-1','fp.pdf','12 · Fig. 8f','Overgrowth','Inclusion-rich pyrite','Pyrite overgrowth','Separate euhedral grains do not themselves carry this order.'),
        ('3901-1','fp.pdf','12 · Fig. 8g','Enclosure','Barite','Enclosing pyrite core','An inclusion relationship in one aggregate.'),
        ('2901-4','fp.pdf','12 · Fig. 8e','Association','Cobaltite','Chalcopyrite','No internal order from association alone.'),
        ('104-5','ay.pdf','16 · Fig. 6','Secondary inclusions','Host quartz','Healed fracture fluids','Multiple generations cannot be separated confidently. No assignment to ore deposition.'),
        ('Field S3','aymap.pdf','39 · Fig. 2A–28','Crosscutting','Amphibolite','Meta-aplite dike','Field station outside the drill-core suite.')]
    table('growth',[dict(key=f'G{i:02}',sample=n,source=f,locator=loc,relation=role,first=a,second=b,
        ordered=int(i in (3,4,5,6,9,10,12,13)),note=v)for i,(n,f,loc,role,a,b,v)in enumerate(data,1)])


def build(original=False):
    if original:
        sources()
        areas=districts()
        register(areas)
        context(areas)
        stations(areas)
        studies()
    relations()
    out={k:read(k)for k in 'sources facilities provinces districts bounds positions cores fluids assays metals growth'.split()}
    for k,a in out.items():assert len({v['key']for v in a})==len(a),k
    assert len(read('pages'))==292 and len(out['sources'])==15
    f=out['facilities'];r=out['positions'];t=out['fluids'];x=out['metals']
    assert Counter(i['kind']for i in f)=={'Quarry':114,'Mine':105,'Plant or mill':14}
    assert len({i['yearbook']for i in f if i['yearbook']})==214
    assert len({i['site']for i in f if i['site']})==2
    assert len({k for i in f for k in i['entries'].split()})==219
    assert Counter(i['check']for i in f)=={'Name match':62,'Spelling candidate':114,'District unresolved':26,'No district label':22,'Name and location disagree':9}
    assert Counter(t['shared']for t in f)=={'':227,'1':2,'2':2,'3':2}
    assert len(out['provinces'])==34 and sum(int(p['entries'])for p in out['provinces'])==233
    assert {v['key']for v in out['districts']}=={v['key']for v in out['bounds']}and len(out['bounds'])==457
    assert len(r)==11 and sum(bool(v['site'])for v in r)==4 and all(not v['site']for v in r if v['source']=='oft.xls')
    assert {v['key']:v['metres']for v in r if v['key']in ('J1','B2')}=={'J1':'620','B2':'30252'}
    assert len(out['cores'])==8 and sum(int(v['thermometry'])for v in out['cores'])==1
    assert Counter(i['check']for i in t)=={'Printed precision':12,'Check rounding':2,'Threshold only':1,'Undetermined':2}
    assert [i['key']for i in t if i['check']=='Check rounding']==['F05','F10']
    assert all(i['sample']=='104-5'for i in t)
    assert len(out['assays'])==36 and sum(int(t['name_check'])for t in out['assays'])==6
    assert len(x)==468 and sum(int(v['changed'])for v in x)==11 and sum(bool(v['printed'])for v in x)==396
    for a in out['assays']:
        cells=[v for v in x if v['assay']==a['key']]
        denom=sum(float(v['used'])for v in cells)
        assert len(cells)==13 and all(math.isclose(100*float(v['used'])/denom,float(v['metal_percent']),abs_tol=1e-9)for v in cells)
    assert len(out['growth'])==13
    put('.json',(pack(out)+'\n').encode())
    print('Afghanistan · 233 facility lines, 457 districts, 11 position checks, 17 secondary inclusions and 36 sulphide assays')

def poppler():
    import subprocess,fitz,bisect
    from lxml import etree
    def text(k,mode,f,l):
        return subprocess.check_output(['pdftotext','-q',mode,'-f',str(f),'-l',str(l),'-enc','UTF-8',str(d/(k+'.pdf')),'-']).decode()
    def compact(t):return re.sub(r'\s+','',t).replace('ﬁ','fi').replace('ﬂ','fl')
    doc=etree.fromstring(text('yr','-bbox',5,12).encode())
    pages=[[(float(v.get('xMin')),(float(v.get('yMin'))+float(v.get('yMax')))/2,v.text)for v in p.iter('{*}word')]for p in doc.iter('{*}page')]
    with fitz.open(d/'yr.pdf')as doc:
        lines={p.number+1:sorted(set(round(t['rect'].y0,1)for t in p.get_drawings()
            if t['rect'].height<1 and 34<t['rect'].x0<37 and 70<t['rect'].width<90))for p in doc if p.number>=4}
    for t in read('facilities'):
        number=int(t['pdf'])
        top=float(t['top'])
        end=min(y for y in lines[number]if y>top)
        cells=[[]for i in range(6)]
        for x,y,w in pages[number-5]:
            if top<y<end:cells[bisect.bisect([113.8,258.8,363.8,468.9,536.35],x)].append(w)
        assert [compact(''.join(c))for c in cells]==list(map(compact,json.loads(t['printed']))),t['key']
    groups=[s for s in text('ay','-raw',16,17).splitlines()if 'Lw+'in s]
    assert len(groups)==17
    for t,rendered in zip(read('fluids'),groups):
        assert compact(rendered)==compact(''.join(t[k]for k in ('type','first_C','ice_C','dissolve_C','liquid_vapour_C','salt_wt_pct_NaCl_eq','note'))),t
    printed=compact(text('ay','-raw',12,13))
    for v in read('assays'):
        cells={t['element']:t['printed']for t in read('metals')if t['assay']==v['key']}
        amounts=''.join(cells[k]for k in 'Fe Co Ni Cu Zn As Se Mo Ag Cd Pb'.split())
        assert amounts in printed,v['key']
    print('Second reader · 1,398 facility cells, all 17 fluid rows and 396 normalized metal fields passed')

def verify(data,records,manifest,original):
    build(original)
    assert {p.name:sha(p.read_bytes())for p in root.glob('Vugg-Aynak*')if p.suffix in ('.csv','.json')}==manifest['aynak_audits']

if __name__=='__main__':
    assert '--write'not in sys.argv or '--sources'in sys.argv
    build('--sources'in sys.argv)
    if '--poppler'in sys.argv:poppler()
