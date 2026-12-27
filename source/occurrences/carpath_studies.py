from carpath import *
from math import log10
from collections import defaultdict
def dims(v):return v[4]-v[2],v[5]-v[3]
def xy(v):return (v[4]+v[2])/2,(v[5]+v[3])/2
def inside(x,y,box):return box[0]<=x<=box[2]and box[1]<=y<=box[3]
def marks(objects):
    def make(v,x,y,symbol,parts=1):
        source=v[0][0]+str(v[1])
        colour=v[7]if v[0]=='line'else v[6]
        return dict(symbol=symbol,cmyk=pack(colour),x_pt=round(x,4),y_pt=round(y,4),
            path=source,parts=parts)
    lines={v[1]:v for v in objects if v[0]=='line'}
    for v in objects:
        dx,dy=dims(v);x,y=xy(v)
        if not v[11] or not 1.1<dx<8 or not .2<dy<8:continue
        if v[0]=='rect':
            symbol='short dash' if dy<dx/2 and dx<2.9 else 'dash'if dy<dx/2 else 'square'
        elif v[0]=='curve':
            kind=''.join(q[0]for q in (v[13]or []))
            symbol={'mll':'triangle','mlll':'diamond','mcccc':'circle'}.get(kind,kind)
        else:continue
        yield make(v,x,y,symbol)
    skip=-1
    for i,v in lines.items():
        if i<skip:continue
        dx,dy=dims(v)
        if not 1.0<dy<3.5 or dx>3.5:continue
        # A plus begins on the vertical. An x or six-spoke mark begins on a diagonal.
        for n,symbol in ([(4,'plus')]if dx<.01 else[(6,'star'),(4,'x')]):
            group=[lines[k]for k in range(i,i+n)if k in lines]
            if len(group)!=n or any(w[7]!=v[7] for w in group):continue
            types=['v'if a<.01 else'h'if b<.01 else'd' for a,b in map(dims,group)]
            if ''.join(types)!={'plus':'vvhh','star':'ddddvv','x':'dddd'}[symbol]:continue
            if any(abs(max(dims(w))-dy)>.05 for w in group):continue
            x=v[4];y=v[5]
            if any(min(abs(w[2]-x),abs(w[4]-x))>.04 or min(abs(w[3]-y),abs(w[5]-y))>.04 for w in group):continue
            yield make(v,x,y,symbol,n)
            skip=i+n;break
# axes by rule index, with x and y domain endpoints in printed units. T means °C vs wt% NaCl equivalent.
PANELS=[
 ('RF-T','r322',0,350,0,6),('RF-K','c412',1e3,1e5,1e2,1e5),
 ('RM-T','r646',150,500,0,20),('RM-K','c1404',1e2,1e6,10,1e5),
 ('RM-Cs','c1136',1e2,1e6,.1,1e3),('RM-Zn','r795',1e2,1e6,1,1e4),('RM-Cu','r818',1e2,1e6,1,1e4),
 ('PC-T','r304',200,550,0,45),('PC-K','r153',1e2,1e6,100,1e5),
 ('PC-Cs','r1',1e4,1e6,1,1e3),('PC-Pb','r246',1e4,1e6,10,1e4),('PC-Cu','r52',1e3,1e5,100,1e5)]
LEGS={'RF-T':[407],'RF-K':[441],'RM':[841,848,855],'PC-T':[315],'PC-K':[220],'PC-Cs':[34],'PC-Pb':[279],'PC-Cu':[127]}
def index(objects):
    return {v[0][0]+str(v[1]):v[2:6]for v in objects if v[0]in ['rect','curve']}
def belongs(p,b,slack=0):
    return inside(p['x_pt'],p['y_pt'],[b[0]-slack,b[1]-slack,b[2]+slack,b[3]+slack])

def glyphs():
    import pdfplumber
    with pdfplumber.open(D/'eth.pdf')as doc:
        page=doc.pages[-1]
        for kind in ['rect','curve','line','char','image']:
            for i,w in enumerate(page.objects[kind]):
                if w['x0']<3950 or w['top']>2700:continue
                yield [kind,i,*[round(w[k],4)for k in ('x0','top','x1','bottom')],w.get('non_stroking_color'),w.get('stroking_color'),w.get('text'),w.get('linewidth'),w.get('pts') if kind=='curve' and len(w['pts'])<30 else None,w.get('fill'),w.get('stroke'),w.get('path') if kind=='curve' and len(w.get('path',[]))<24 else None]

def chart_objects(objects):
    idx=index(objects);pts=list(marks(objects))
    for n,z,*bounds in PANELS:
        box=idx[z];leg='RM'if n.startswith('RM-')else n
        ps=[dict(v)for v in pts if belongs(v,box,.5)and not(n=='RF-K'and belongs(v,idx['r441']))]
        yield n,z,bounds,box,leg,ps
def legends(objects):
    idx=index(objects);pts=list(marks(objects))
    for k,ns in LEGS.items():
        for no in ns:
            b=idx['r'+str(no)]
            chars=[v for v in objects if v[0]=='char'and inside(*xy(v),b)]
            syms=[dict(p)for p in pts if belongs(p,b)]
            for p in sorted(syms,key=lambda t:(t['y_pt'],t['x_pt'])):
                x,y=p['x_pt'],p['y_pt']
                end=min([s['x_pt']-3 for s in syms if s['x_pt']>x+32 and abs(s['y_pt']-y)<7]+[b[2]])
                near=[v for v in chars if x<xy(v)[0]<end and abs(xy(v)[1]-y)<3.7]
                label=''.join(v[8] for v in sorted(near,key=lambda v:v[2])).strip()
                yield dict(key=k,block=no,label=label,**p)

def grid_check(g,n,b,bd):
    x,y,u,v=b
    lines=[t for t in g if t[0]=='line' and inside(*xy(t),[x-2,y-2,u+2,v+2])]
    h=sorted(t[3]for t in lines if dims(t)[0]>u-x-2 and dims(t)[1]<.03)
    w=sorted(t[2]for t in lines if dims(t)[1]>v-y-2 and dims(t)[0]<.03)
    def check_axis(p,a,b):
        ticks=[log10(m*10**i)for i in range(-1,7)for m in range(1,10)if a<=m*10**i<=b]
        assert len(p)==len(ticks)
        return max(abs(v-(p[0]+(p[-1]-p[0])*(t-ticks[0])/(ticks[-1]-ticks[0])))for t,v in zip(ticks,p))
    if n.endswith('-T'):
        expected={'RF-T':7,'RM-T':11,'PC-T':10}[n]
        assert len(h)==expected and abs(w[0]-x)<.01
        error=max(abs(y+(v-y)*i/(expected-1)-t)for i,t in enumerate(h))
    else:error=max(check_axis(h[::-1],*bd[2:]),check_axis(w,*bd[:2]))
    return round(error,5),len(h),len(w)

def plots(g):
    import math
    names={'RF':'Rodu–Frasin · epithermal vein quartz','RM':'Roșia Montană · mixed quartz populations',
           'PC':'Rodu polymict breccia · porphyry-type clast'}
    L=list(legends(g))
    keys=defaultdict(list);labels=Counter()
    for r in L:
        keys[r['key'],r['symbol'],r['cmyk']].append(r)
        labels[r['key'],r['label']]+=1
    panels=[];marksout=[];cells=[]
    for n,z,bd,box,k,ps in chart_objects(g):
        group,ion=n.split('-')
        thermal=ion=='T'
        x0,y0,x1,y1=box
        rings={'RF-T':range(392,411,2),'RF-K':range(460,464),'PC-T':range(168,175,2)}.get(n,[])
        targets=[t for t in g if t[0]=='curve'and t[1]in rings]
        assert len(targets)==len(rings)
        xs='Th'if thermal else'Na+K'if n in ('PC-Cs','PC-Pb')else'Na'
        ys='Salinity'if thermal else ion
        err,h,w=grid_check(g,n,box,bd)
        count=Counter((round(p['x_pt'],2),round(p['y_pt'],2))for p in ps)
        panels.append(dict(panel=n,population=names[group],method='microthermometry'if thermal else'LA-ICP-MS',
            x_axis=xs,y_axis=ys,scale='linear'if thermal else'log10',frame=z,left=x0,top=y0,right=x1,bottom=y1,
            xmin=bd[0],xmax=bd[1],ymin=bd[2],ymax=bd[3],grid_residual_pt=err,h_rules=h,v_rules=w,
            marks=len(ps),centres_001pt=len(count),pdf=4,**ledger('eth.pdf')))
        for q in ps:
            x,y=q['x_pt'],q['y_pt']
            style=keys[k,q['symbol'],q['cmyk']]
            identical=count[round(x,2),round(y,2)]
            label=style[0]['label']if len(style)==1 else''
            flags=[]
            if n.startswith('RM-')and not thermal:
                status='Shared thermal legend only'if style else'No matching style'
                label=''
            elif len(style)!=1:status='Ambiguous style'if style else'No matching style'
            elif labels[k,label]>1:status='Repeated label'
            else:status='Unique legend style'
            flagged=[]
            for t in targets:
                radius=math.dist(xy(t),(x,y))
                if radius<max(dims(t))/2:
                    flagged.append('c'+str(t[1]))
                    if thermal:flags.append('Hotter arrow · lower bound')
                    elif radius<1:flags.append('Solid contamination ring')
                    else:flags.append('Near contamination ring')
            if identical>1:flags.append('Overplotted')
            if n=='PC-Cu':flags.append('Na axis vs Na+K caption')
            if thermal and y>y1-1:flags.append('On or near salinity baseline')
            ident=n+'-'+q['path']
            marksout.append(dict(id=ident,panel=n,legend=label,match=status,candidates=' | '.join(c['label']for c in style),
                legend_paths=' '.join(c['path']for c in style),coincident=identical,flags=' | '.join(dict.fromkeys(flags)),
                annotation=' '.join(flagged),**q))
            for dim,element,unit,lo,hi,position,start,end in [
                ('x',xs,'°C'if thermal else'ppm',*bd[:2],x,x0,x1),
                ('y',ys,'wt% NaCl eq.'if thermal else'ppm',*bd[2:],y,y1,y0)]:
                def value(a):
                    f=min(1,max(0,(a-start)/(end-start)))
                    return lo+(hi-lo)*f if thermal else 10**(log10(lo)+f*log10(hi/lo))
                delta=sorted(value(position+u)for u in (-1,1))
                tag='lower bound'if thermal and dim=='x'and flagged else'axis disputed'if n=='PC-Cu'and dim=='x'else'plot estimate'
                cells.append(dict(id=ident,axis=dim,field=element,unit=unit,estimate=format(value(position),'.4g'),
                    low_at_1pt=format(delta[0],'.5g'),high_at_1pt=format(delta[1],'.5g'),qualifier=tag))
    return dict(panels=panels,legend=L,marks=marksout,values=cells)


@lru_cache(None)
def pagetext(file,page):
    import pypdfium2 as pdf
    with pdf.PdfDocument(str(D/file))as book:
        pg=book[page-1]
        txt=pg.get_textpage()
        s=' '.join(txt.get_text_bounded().split())
        txt.close();pg.close()
        return s

def receipt(file,page,key):
    s=pagetext(file,page)
    pos=s.index(key)
    assert s.count(key)==1,(page,key)
    return dict(pdf=page,offset=pos,page_sha256=digest(s.encode()),**ledger(file))
def rm(page,key):return receipt('rm0.pdf',page,key)

def growth():
    # Relations within a row only, never a total ordering across localities or samples.
    rr='RM-03-RR-30';ch='RM-CH-99-04';sw='RM-03-SW-08'
    v='Base-metal–Au veins'
    for i,(n,source,key,sample,a,rel,b,limit)in enumerate([
      (11,'Breccias · Fig. 3C','Chinga material was brecciated','Chinga','Chinga','fragmented by','renewed hydrothermal brecciation','Local, multiple pulses.'),
      (11,'Adularia alteration','replacement of plagioclase','Altered dacite','Plagioclase','replaced by','Adularia','Where strongly altered.'),
      (11,'Phyllic alteration','replace plagioclase or adularia','Alteration','Plagioclase or secondary adularia','replaced by','Sericite','Two possible precursors.'),
      (14,'Vein textures','cutting Chinga',v,'Chinga','cut or overgrown by','Vug linings','Local contact.'),
      (14,'Typical sequence','followed by coarse-grained',v,'Fine pyrite, sphalerite, galena and quartz','before','Coarser sphalerite and galena','No order within each group.'),
      (14,'Typical sequence','which are overgrown',v,'Coarser sphalerite and galena','overgrown by','Large quartz with minor adularia','Typical, not universal.'),
      (14,'Carbonate','coprecipitated with',v,'Large quartz','overlaps and is overgrown by','Carbonates','A late coating need not date all carbonate.'),
      (14,'Gold deposition','Precipitation of gold',v,'Gold or electrum','overlaps','Large quartz growth','Starts late in coarse sulfide deposition. Also coincides with chalcopyrite.'),
      (14,'South Cetate','crosscut the volcaniclastic','Southern pit','Volcaniclastic breccia','cut by','Quartz–carbonate–gold veins','Vein class, not an internal order.'),
      (16,'§5.2','that cut Montana',rr,'Montana dacite','cut by','Early pyrite–quartz vein','Deep Cetate.'),
      (16,'§5.2','overgrow pyrite',rr,'Pyrite','overgrown by','Quartz','Partial conversion to marcasite. Conversion time unclear.'),
      (16,'§5.2','pyrite were brecciated',rr,'Vein quartz and pyrite','brecciated before or during','Incorporation in Chinga','Prior to main mineralization.'),
      (18,'Fig. 11','overgrowing pyrite',ch,'Pyrite and sphalerite','overgrown by','Zoned hydrothermal quartz','No order assigned between sulfides.'),
      (18,'Fig. 11 and PDF 16 §5.2','overgrown by carbonates',ch,'Zoned quartz','overlaps and is overgrown by','Carbonate','Trapped solids also record simultaneous precipitation.'),
      (18,'Fig. 11','and later quartz',ch,'Zoned quartz','overgrown by','Another quartz generation','Relative to the host only.'),
      (18,'§5.2 · southern pit','Carbonate precipitated later',sw,'Quartz','partly covered by','Later carbonate','Also solid inclusions in outer growth zones.')
    ],1):
        yield dict(id=f'RM.G{i:02}',sample=sample,subject=a,relation=rel,target=b,limit=limit,locator=source,**rm(n,key))

def sequence():
    s=pagetext('rm0.pdf',18)
    groups=re.findall(r'(\d) = (?:assemblage )?(\w+)',s)
    assert [int(n) for n,v in groups]==list(range(1,8))
    for n,name in groups+[('8','')]:
        extrap=n=='8'
        yield dict(sample='RM-CH-99-04',zone=n,assemblage=name,locator='Fig. 12D'if extrap else'Fig. 11B',
                   evidence='No inclusion measurement. Zone 7 temperature assumed for the fluid isotope calculation.' if extrap else
                   'Entrapment order. Carbonate solid in an aqueous inclusion (Fig. 11C).'if n=='4'else'Entrapment order within one quartz crystal.',
                   **(rm(19,'For zone 8')if extrap else rm(18,n+' = '+('assemblage 'if n=='1'else'')+name)))

def summaries():
    def item(page,key,group,analyte,qual,lo,hi,note):
        thermal=analyte in ['Th','Salinity']
        return dict(population=group,method='Microthermometry'if thermal else'LA-ICP-MS',field=analyte,
            unit={'Th':'°C','Salinity':'wt% NaCl eq.'}.get(analyte,'ppm'),qualifier=qual,low=lo,high=hi,
            limit=note,locator='§5.2'if thermal else'§5.3',**rm(page,key))
    for pg,k,g,x,y,t,u,note in [
      (16,'2.4 and 3.2','RM-03-RR-30',2.4,3.2,210,255,'Six assemblages, 82 inclusions. No boiling evidence. Th bounds trapping T from below.'),
      (16,'1.0 to 3.3','RM-CH-99-04',1,3.3,215,270,'58 measurements, eight aqueous assemblages in text. Fig. 11 names seven stages. Do not equate counts.'),
      (18,'0.2 and 2.4','RM-02-KK-03 · aqueous',.2,2.4,200,260,'72 inclusions for Th. See preceding page for sample ID.'),
      (18,'3.4 wt%','RM-03-SW-08',3.4,3.4,245,245,'One aqueous assemblage of nine inclusions.')]:
        for a,l,h in [('Salinity',x,y),('Th',t,u)]:
            yield item(pg,k,g,a,'reported'if l==h else'range',l,h,note)
    yield item(18,'0.2 and 0.7','RM-02-KK-03 · vapor','Salinity','range',.2,.7,'Few measurable inclusions. Th unavailable.')
    for e,b in [('Fe',1000),('Cu',50),('Zn',50),('Ba',20),('Pb',20)]:
        yield item(20,'Fe >1000','Black polymict breccia · intermediate-density and brine in quartz fragments',e,'commonly >',b,'','Population tendency, no individual values.')
    yield item(20,'Sb of >50','RM-03-RR-30','Sb','>',50,'','Hydrothermal quartz.')
    yield item(20,'generally <10','RM-CH-99-04 and RM-02-KK-02','Sb','generally <','',10,'KK-02 as printed. Do not merge with KK-03.')
    for k,g,q,l,h,n in [
        ('0.39-0.81','Large low-salinity inclusions','possible signal',.39,.81,'Few readings. Authors tentative.'),
        ('793 ppm','High Au results','suspect',2,793,'Approximately 2 ppm and up. Surface contamination or micronuggets likely. Exclude from fluid inference.'),
        ('0.5-5 ppm','Low salinity','detection limits',.5,5,'Typical limits, not Au measurements.'),
        ('25 ppm for','High salinity','detection limits',5,25,'Typical limits, not Au measurements.')]:
        yield item(20,k,g,'Au',q,l,h,n)


def facilities(sites):
    def leads(yy):
        name=fold(re.sub('^(Mine[s]? in (?:[Dd]eposit in )?|Quarr(?:y|ies) in )| (?:Mine|Quarry|polymetallic mine)$','',yy['name'],flags=re.I))
        loc=fold(yy['place'].split(',')[0].replace('Deposit in ',''))
        for r in sites:
            if r['action']=='hold':continue
            nm=fold(r['name']);adm=fold(r['municipality'])
            if (name and name in nm) or (len(loc)>3 and loc in nm) or name==adm:yield r['site']
    extra={42:[871],56:[6330,15802],96:[921,922],140:[6230,17690],146:[512],151:[418]}
    notes={
        40:'Cupru Min 2024 PDF 5. Copper at Roșia Poieni, Lupșa. Distinct from Roșia Montană gold.',
        41:'Moldova Nouă copper district, named Banatite quarry perimeter only. Inactive in USGS, operating in INSPIRE. No status transfer.',
        42:'Băița Bihor lists Bi, Mo, limestone and W. Cannot place Băița Plai polymetallic ore on this evidence.',
        49:'Plural county listing. Multiple gypsum fields in Prahova.',
        54:'Heidelberg PDF 2 confirms Cerașu gypsum only. Knauf holds a Drajnei license. No evidence by elimination for Lespezi.',
        56:'Monitorul Oficial 73, art. 2, 8280/2007 names Knauf gypsum at Dumbrava–Căpușu, rather than Dumbrava alone.',
        57:'North and south sectors. No unique choice.',
        58:'Monitorul Oficial 73, art. 1, 6947/2006 names Knauf at Cerașu–Valea Drajnei. Gypsum is second to anhydrite in the layer.',
        61:'Pietroasa Dealul Iancului is a gypsum lead within Cluj. Verify the operator and subarea.',
        94:'Named Praid salt deposit. SALROM reports flooding in 2025. See events before interpreting status.',
        96:'Two Târgu Ocna salt areas. Keep both as leads.',
        123:'Bogata II basalt with Hoghiz locality. Do not merge nearby Hoghiz workings.',
        135:'Podeni limestone, Cluj. Table 5 row 5 inside, PDF 14 lists Marmosim. USGS Moldoveni differs from mapped Moldovenești.',
        140:'Rușchița has multiple areas. An independent coordinate in the extension does not identify the USGS quarry.',
        146:'Pietroasa–Deva has divergent rock labels. Check Table 5 row 10 and PDF 14 against the basalt perimeter.',
        150:'Check travertine separately from limestone.',
        151:'Table 5 row 7 combines two names. An enclosed coordinate cannot settle rock type or ownership.',
        154:'Do not silently equate diabase and basalt.'}
    group=defaultdict(list);lookup={r['site']:r for r in sites}
    for r in tab('Vugg-Yearbook.csv'):
        if r['code']=='RO':group[r['facility']].append(r)
    for f,rows in group.items():
        yy=rows[0];i=int(f[3:])
        site=PLACEMENTS.get(f,'')
        choices=sorted(set(leads(yy))|{'ROM-'+str(j)for j in extra.get(i,[])}|({site}if site else set()))
        assert all(lookup[k]['action']=='map'for k in choices)
        reason=notes.get(i,'Named area, mineral and county agree.'if site else
            'Text lead only. Verify locality, material, scope and operator.'if choices else'No supported perimeter link. The register has commodity and date gaps.')
        if site:
            r=lookup[site]
            assert fold(r['county']) in fold(yy['place'])
            if r['review'].startswith('End'):reason+=' Source end field predates snapshot.'
        yield dict(facility=f,entries=' '.join(x['entry']for x in rows),site=site,candidates=' '.join(choices),
            name=yy['name'],place=yy['place'],operator=yy['operator'],status=yy['status'],currentness=yy['currentness'],
            material=' | '.join(dict.fromkeys(x[k]for x in rows for k in ['commodity','form','descriptor']if x[k])),
            reason=reason,source=yy['source'])
def events():
    for site,when,t,file,page,key in [
        ('ROM-910','2024','SALROM lists Praid among production areas for deicing salt. No tonnage inferred.','salt24.pdf',23,'SARE DESZĂPEZIRE'),
        ('ROM-910','2025-05-29','SALROM reports failure of an underground barrier around 10:52 and water damage in the Telegdy workings.','praid29.pdf',1,'10.52'),
        ('ROM-910','2025-06-13','SALROM reports intensified roof collapses in older workings on June 11.','praid13.pdf',1,'11.06.2025'),
        ('ROM-364','2024','Cupru Min dates opening to 1977, semi-industrial concentrate to 1983 and industrial production to 1985.','cu24.pdf',5,'în 1983'),
        ('ROM-15802','2024-01-26','Monitorul Oficial 73, art. 2. Knauf gypsum concession at Dumbrava–Căpușu.','mo73.pdf',4,'8.280/2007'),
        ('ROM-13456','2024-01-26','Monitorul Oficial 73, art. 1. Knauf gypsum concession at Cerașu–Valea Drajnei.','mo73.pdf',4,'6.947/2006'),
        ('ROU0054','2026','Heidelberg lists Cerașu gypsum. Perimeter unresolved.','heidelberg.pdf',2,'Cariera Ceraşu Prahova'),
        ('ROM-2441','Table row 24','Podeni limestone operator Marmosim listed in Cluj.','stone.pdf',14,'Podeni CJ')
    ]:
        yield dict(reference=site,date=when,note=t,**receipt(file,page,key))

def context(data):
    polys={r['site']:transform(sh.from_geojson(a['geometry']),project) for r,a in zip(data['sites'],data['areas'],strict=True) if r['action']=='map'}
    names=list(polys);tree=sh.STRtree(list(polys.values()))
    rows=[]
    for i,(a,p) in enumerate(polys.items()):
        for h in sorted(tree.query(p)):
            if h<=i:continue
            b=names[h];q=polys[b];area=p.intersection(q).area
            if area<1:continue
            rows.append(dict(first=a,second=b,sq_m=round(area,2),first_pct=round(100*area/p.area,4),second_pct=round(100*area/q.area,4)))
    materials=['Rușchița|marble','Moneasa|breccia marble limestone','Alun|marble','Vașcău|limestone','Podeni|sandstony limestone',
      'Albești|fossiliferous limestone','Geoagiu & Cărpiniș|travertine','Viștea|limestone','Măcin|granite','Pietroasa–Deva|trachyte',
      'Codru Babadag|sandstony limestone','Borsec|travertine','Măgura Călanului|oolithic and clastic limestone']
    coords=re.findall(r'(4[0-9]\.[0-9]+) (2[0-9]\.[0-9]+)',pagetext('stone.pdf',17))
    stones=[]
    for i,(nm,(lat,lon))in enumerate(zip(materials,coords,strict=True),1):
        point=Point(project(float(lon),float(lat)))
        n,m=nm.split('|')
        closest=min(polys,key=lambda s:point.distance(polys[s]))
        status='ceased'if i in [3,12,13]else'conservation and exploitation'if i==7 else'in exploitation'
        stones.append(dict(row=i,name=n,rock=m,status=status,x_lat=lat,y_lon=lon,nearest=closest,
            offset_m=round(point.distance(polys[closest]),1),inside=' '.join(k for k,v in polys.items()if v.contains(point)),**receipt('stone.pdf',17,lat)))
    return stones,rows


BASE=['sites','areas']
NAMES=BASE+'facilities events stone overlaps growth sequence summaries panels legend marks values sources'.split()
def strings(rows):
    return [{k:str(v)for k,v in r.items()} for r in rows]
def datasets(data):
    sources=[]
    for file in sorted(D.glob('*.url')):
        name=file.name[:-4]
        if name in ('wallier.pdf','wfs.xml'):continue
        sources.append(dict(file=name,bytes=(D/name).stat().st_size,sha256=sha(name),retrieved_utc=read(name+'.time').decode().strip(),url=url(name)))
    stone,overlaps=context(data)
    extra=dict(facilities=facilities(data['sites']),stone=stone,overlaps=overlaps,events=events(),
        growth=growth(),sequence=sequence(),summaries=summaries(),**plots(j('glyphv')),sources=sources)
    return {**data,**{k:strings(v) for k,v in extra.items()}}
def public(d):
    out={k:[{x:y for x,y in r.items()if not x.endswith('sha256')} for r in d[k]] for k in NAMES if k not in ('sources','areas','legend')}
    for r,a in zip(out['sites'],d['areas'],strict=True):
        assert r['site']==a['site']
        shape=transform(sh.from_geojson(a['geometry']),project)
        x,y=project(float(r['lon']),float(r['lat']))
        r['outline']=[[[round(i-x,1),round(y-j,1)]for i,j in ring.coords]for poly in sh.get_parts(shape.simplify(.5))for ring in sh.get_rings(poly)]
    return out
def load_base():
    csv.field_size_limit(max(csv.field_size_limit(),16000000))
    return {k:tab('Vugg-Carpath-'+k+'.csv')for k in BASE}
def build(table):
    data=datasets(load_base())
    for k in NAMES[len(BASE):]:table('Vugg-Carpath-'+k+'.csv',data[k])
    return public(data)
