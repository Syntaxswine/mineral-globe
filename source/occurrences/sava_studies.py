"""Visible source basis for the eastern Alps and Samoborska Gora comparisons."""
import sava as S
from sava import D,ROOT,read,url,sha,fingerprint,flat,tab
from collections import Counter,defaultdict
from functools import lru_cache
import re,hashlib,json
import pdfplumber
from shapely.geometry import Polygon
import shapely
import pypdfium2 as pdf

@lru_cache(None)
def page(file,i):
    with pdf.PdfDocument(str(D/file))as doc:
        p=doc[i-1]
        t=p.get_textpage()
        r=flat(t.get_text_bounded().replace(chr(2),''))
        t.close()
        p.close()
    return r

def loc(file,pg):
    return dict(file=file,pdf=pg,sha256=sha(file),url=url(file)+'#page='+str(pg))

def extract(pg,y,centres,offset=0):
    row=['']*len(centres)
    for w in pg.extract_words():
        if abs(w['top']-y)>5:continue
        x=(w['x0']+w['x1'])/2-offset
        k=min(range(len(row)),key=lambda i:abs(centres[i]-x))
        if w['text']=='A' and k==0:row[0]+='_A'
        else:
            assert abs(centres[k]-x)<8 and not row[k],(w,k)
            row[k]=w['text'].replace('–','-')
    return row

THERM='phase F Te_C Tm_hyd_C Tm_ice_C Th_C wt_pct_NaCl_eq density_g_cm3 molality wt_pct_NaCl wt_pct_CaCl2 salt_ratio'.split()
IONS='Li Na K Mg Ca Cl I Br SO4'.split()
RATIOS='Q K_Na Br_Cl_x1000 SO4_Cl Cl_SO4 Na_K Na_Li'.split()
MIRROR='https://www.academia.edu/2952456/Ore_forming_fluids_in_the_Grubler_orebody_Idrija_mercury_deposit_Slovenia'
ID_URL='https://www.e-periodica.ch/download/smp-001:2004:84::383/pdf#page=8'
def solution(key,host,zone,raw,salt='',sample='',note='',top='',cells=''):
    rude=key.startswith('R')
    src=loc('pal.pdf',15)if rude else dict(file='',pdf=8,sha256='',url=MIRROR)
    fields=IONS+RATIOS[:4] if rude else 'Li Na K Mg Ca Cl SO4 Q Cl_SO4 Na_K Na_Li'.split()
    data=dict(zip(fields,raw,strict=True))
    def ion(k):
        return float(data[k]) if data.get(k) else 0
    plus=ion('Li')+ion('Na')+ion('K')+2*(ion('Ca')+ion('Mg'))
    minus=ion('Cl')+ion('I')+ion('Br')+2*ion('SO4')
    audit=dict(Q=plus/minus,K_Na=ion('K')/ion('Na'),Br_Cl_x1000=1000*ion('Br')/ion('Cl'),SO4_Cl=ion('SO4')/ion('Cl'),
        Cl_SO4=ion('Cl')/ion('SO4'),Na_K=ion('Na')/ion('K'),Na_Li=ion('Na')/ion('Li')if ion('Li') else '')
    out=dict(id=key,locality='Rude' if rude else 'Idrija',sample=sample,host=host,setting=zone,
        table='2 · p.107'if rude else '1 · p.179',top_pt=top,basis='µmol/L leachate' if rude else 'mmol/kg calculated',
        method='Bulk crush–leach · IC and AAS'if rude else 'Bulk crush–leach · table molality',
        evidence='PDF table'if rude else 'provisional mirror text',salinity_wt_pct_NaCl_eq=salt,
        **{k:data.get(k,'')for k in IONS+RATIOS},
        **{'check_'+k:round(audit[k],5) if data.get(k) not in (None,'','–')else ''for k in RATIOS},
        cations=round(plus,5),anions=round(minus,5),note=note,cell_sha256=fingerprint(cells or [host,salt,*raw]),**src,
        publisher=''if rude else ID_URL)
    return out

def chemistry():
    heat=[]
    assays=[]
    with pdfplumber.open(D/'pal.pdf',pages=[12,13,15])as z:
        for pg in z.pages[:2]:
            i=pg.page_number
            words=pg.extract_words()
            ys=[w['top']for w in words if w['text']in ('L+V','L+V+S','V+L','L±V') and w['x0']<125 and 166<=w['top']<817]
            assert len(ys)==(50 if i==12 else 14),ys
            for j,y in enumerate(ys,1):
                vals=extract(pg,y,[109,136,166,203,240,276,327,377,416,456,495,548],5.67 if i==13 else 0)
                for t in vals[1:]:
                    if t:float(t)
                zone='Stratabound / vein'if i==12 else 'Stratiform'if j<=7 else 'Late barite–galena'
                heat.append(dict(id='T'+str(1+len(heat)).zfill(2),locality='Rude',host='Barite' if zone.startswith('Late')else 'Quartz',
                    setting=zone,printed=i+92,section_row=j if j<=7 or i==12 else j-7,top_pt=round(y,2),
                    **dict(zip(THERM,vals,strict=True)),cell_sha256=fingerprint(vals),**loc('pal.pdf',i)))
        pg=z.pages[2]
        words=pg.extract_words(x_tolerance=.6)
        ys=[w['top']for w in words if 218<w['x0']<226 and 565<=w['top']<820 and re.fullmatch(r'0\.\d+',w['text'])]
        assert len(ys)==14,ys
        for j,y in enumerate(ys,1):
            cells=[w for w in words if y-1<w['top']<y+11]
            sample,=[w['text']for w in cells if w['x0']<120]
            host,=[w['text']for w in cells if 133<(w['x0']+w['x1'])/2<159]
            raw=['']*13
            for w in cells:
                x=(w['x0']+w['x1'])/2
                if x<216:continue
                labels=[225,257,288,319,350,381,412,444,475,500,520,546,574]
                k=min(range(13),key=lambda i:abs(x-labels[i]))
                assert abs(x-labels[k])<4 and not raw[k]
                raw[k]=w['text']
                float(w['text'])
            assert [k for k,t in enumerate(raw)if not t]==([7,11] if host in ('Haematite','Galena')else [])
            note={'S6/B':'Q exceeds the stratiform 1.0–7.1 prose range. §6.2 also mentions excess up to 9.6.',
                'S8/A':'Galena is absent from the caption. Row label and §6.2 support the host.'}.get(sample,'')
            zone='Stratiform'if j<=8 else 'Stratabound / vein' if j<=12 else 'Late barite–galena'
            if zone=='Stratiform'and host=='Quartz':note+=' Detrital quartz, mostly secondary inclusions (§6.2).'
            assays.append(solution(f'R{j:02d}',host,zone,raw,sample=sample,note=note.strip(),top=round(y,2),cells=[sample,host,zone,*raw]))
    assert [x['sample']for x in assays]=='S3/B S6/B S5/A S7/B S6/A S5/B S7/A S3/A S9/B 77a S9/A S10 S8/B S8/A'.split()
    assert 'secondary FIs' in page('pal.pdf',13) and 'Dionex DX–500' in page('pal.pdf',6)
    assert S.f('idmeta')['data']['attributes']['publicationYear']==2004
    for i,t in enumerate(['Quartz 2.6–12.8 0.0 63.1 6.7 427.3 277.7 98.4 22.8 9.7 4.3 9.3 –',
            'Barite 4.2–8.9 0.3 131.5 7.9 1022.9 298.2 237.0 74.2 7.0 3.2 16.7 515.5',
            'Cinnabar 3.6–9.0 0.0 73.1 6.1 119.1 85.8 158.2 4.4 3.0 34.7 12.0 –'],1):
        host,salt,*raw=t.split()
        assays.append(solution('I0'+str(i),host,'Grübler orebody',raw,salt,
            note='§4.4 missing sulphides/carbonates or solid dolomite carryover. Check original page before use.'))
    return heat,assays


def concentrates():
    t=page('mez.pdf',6)
    assert 'Br-poor samples' in t and 'Br 5.0' in page('mez.pdf',5)
    rows=[]
    for sample,tag,br,cl,iodine in re.findall(r'(ME-H-\d) (Br-rich|Cl-poor) (BDL|\d+) (\d+) ([\d.]+)',t):
        rows.append(dict(sample=sample,locality='Mežica · Moring',host='Sphalerite concentrate',method='INAA',
            units='mg/kg solid',printed_class=tag,prose_class='Br-poor'if tag=='Cl-poor'else tag,
            Br=br,Cl=cl,I=iodine,limit_Br='5.0',limit_Cl='100',limit_I='0.5',table='2 · p.164 · limits 1 p.163',**loc('mez.pdf',6)))
    assert len(rows)==5
    return rows

def growth():
    out=[]
    def event(k,i,setting,before,after,note,anchor,kind='order'):
        file=k+'.pdf'
        t=page(file,i)
        assert anchor in t,(i,anchor)
        out.append(dict(id=f'G{len(out)+1:02d}',locality={'old':'Idrija','mez':'Mežica','pal':'Rude'}[k],setting=setting,
            first=before,then=after,kind=kind,evidence=note,printed=i+{'old':396,'mez':158,'pal':92}[k],
            text_start=t.index(anchor),anchor_sha256=hashlib.sha256(anchor.encode()).hexdigest(),anchor_chars=len(anchor),**loc(file,i)))
    for a,b in [(1,2),(3,2),(3,4),(5,4),(5,6),('central cement',6)]:
        event('old',38,'Grübler · breccia cement',f'Crust {a}' if isinstance(a,int) else a,f'Crust {b}',
            'Textural interpretation, also discussed p.435. Crust numbers are spatial. Often only three or four are present.',
            'second crust is younger than first' if b==2 else 'fourth crust is younger than the third' if b==4 else 'sixth crust is younger')
    for mineral in ('Quartz','Cinnabar'):
        event('old',40,'Grübler · Priprava 2','Dolomite lining',mineral,'Crystals on the cavity lining. Mutual order open.','On this crust have grown')
    event('old',41,'Grübler · Priprava 2','Abrasion of cinnabar','Fresh cinnabar',
        'Undamaged aggregates on rounded cinnabar pebbles. Subsurface remobilization is the authors’ interpretation.','after the grinding')
    event('old',41,'Grübler · barite','White platy barite','Clear platy barite',
        'Authors distinguish two generations by habit, clarity and edge damage. No assignment of leachates.','two barite generations')
    event('pal',3,'Stratabound · Fig. 3B','Siderite','Quartz','Pervasive replacement.','Quartz pervasively replaces')
    event('pal',5,'Veins · Fig. 3C','Earlier mineralization','Late galena–barite veins','Crosscutting veins. No mutual order within the pair.','overprint earlier types')
    event('pal',9,'Figs. 5A–B','Pyrite II','Marcasite','Usual order per authors.','follows pyrite II')
    for m in ['Galena','Barite']:
        event('pal',9,'Figs. 12A–B','Greigite',m,'Late greigite still precedes this phase.','predating galena and barite')
    for m in ['Pyrite','Marcasite']:
        event('pal',9,'Figs. 7, 10, 13',m,'Chalcopyrite','Replacement or filling of broken grains.','replaces pyrite and marcasite')
    event('pal',9,'Tetrahedrite paragraph','Pyrite','Tetrahedrite','Replacement in text.','post–dates and replaces pyrite')
    event('pal',9,'Fig. 14','Tetrahedrite','Galena','Relative age stated, no observed replacement.','occurs before galena')
    for m in ['Pyrite','Chalcopyrite']:
        event('pal',9,'Figs. 12A, 13, 15',m,'Galena','Replacement. Separate youngest-phase wording for barite prevents ordering the pair.','replaces pyrite and chalcopyrite')
    event('mez',5,'Moring · Fig. 2','Host clasts','Replacement sphalerite','Local replacement. Complete loss of clasts in Fig. 2g is uncertain.','Replacement sphalerite')
    event('mez',5,'Moring · Fig. 2','Dark rim','Light cavity fill','Spatial gradation. No ME-H sample assigned to either texture.','Toward the interior','texture only')
    for m in ['Vein carbonates','Late zinc minerals (mainly smithsonite)']:
        event('mez',5,'Moring · Fig. 2','Secondary fractures',m,'Later infill. Order between the two fills is open.','Secondary fracture porosity')
    return out


def ratios(assays):
    out=[]
    for r in assays:
        for k,num,den,scale in [('Q','Li Na K Mg Mg Ca Ca','Cl I Br SO4 SO4',1),('K_Na','K','Na',1),('Br_Cl_x1000','Br','Cl',1000),
                ('SO4_Cl','SO4','Cl',1),('Cl_SO4','Cl','SO4',1),('Na_K','Na','K',1),('Na_Li','Na','Li',1)]:
            if r[k] in ('','–'):continue
            def half(x):return .5*10**-len(x.split('.')[1])
            def total(seq,sign):
                return sum(max(0,float(r[a])+sign*half(r[a]))for a in seq.split()if r[a])
            lo=scale*total(num,-1)/total(den,1)
            hi=scale*total(num,1)/total(den,-1)
            v=float(r[k])
            result='reproduced' if abs(v-r['check_'+k])<half(r[k])+1e-8 else (
                'rounding compatible' if lo<=v+half(r[k])and hi>=v-half(r[k])else 'unresolved')
            out.append(dict(id=r['id'],sample=r['sample'],key=k,reported=r[k],calculated=r['check_'+k],
                low=round(lo,6),high=round(hi,6),result=result,url=r['url']))
    return out

def plans(pp):
    anchors=[]
    for site,edition,file,i,area,coords in [
        ('SIR-156','2016 survey','stah.pdf',3,'p4-433500',[(469954.367,125930.441),(468719.828,125986.954),(469460.578,126499.604),(470937.505,126891.293)]),
        ('SIR-156','permit','stah.pdf',3,'p4-433500',[(469954.555,125930.122),(468719.903,125986.777),(469457.697,126502.437),(470939.963,126886.615)]),
        ('SIR-85','UL 81/2002','mezquarry.pdf',1,'p8-433576',[(490529.12,149113.60),(490560.72,149062.51),(490611.23,148979.92),(490640.24,148915.25),
            (490637.32,148884.88),(490629.32,148767.11),(490604.24,148721.70),(490557.59,148680.88),(490377.59,148703.79),(490329.57,149033.81)])]:
        geom=Polygon(coords)
        assert geom.is_valid
        for j,(x,y) in enumerate(coords,1):
            anchors.append(dict(site=site,edition=edition,area=area,marker=j,e=x,n=y,reconstructed_m2=round(geom.area,5),
                area_change_m2=round(geom.area-pp[area].area,5),symmetric_difference_m2=round(geom.symmetric_difference(pp[area]).area,5),
                edge_distance_m=round(S.Point(x,y).distance(pp[area].boundary),5),**loc(file,i)))
    return anchors

def footprints(areas,pp):
    for r in areas:
        g=pp[r['id']]
        # The small figure is a sketch. Metric comparisons always use full precision.
        r['lines']=[[[round(x,1),round(y,1)]for x,y in ring.coords] for poly in shapely.get_parts(g.simplify(.25))
            for ring in [poly.exterior,*poly.interiors]]
    site,mask=pp['p4-433500'],pp['p3-371872']
    return dict(original=round(site.area,3),decision=round(mask.area,3),beyond=round(mask.difference(site).area,3),
        difference=round(site.difference(mask).area,3),delta=round(site.difference(mask).area-230850,3),url=url('stpermit.pdf'))

def sources(rows):
    files={r[k]for r in rows for k in ('listing','detail_file')}
    for k in S.COUNT:
        files.update({k+'.json',k+'i.json'})
        for epsg in (3794,4326):files.update(file for _,file in S.layers(k,epsg))
    files.update('obc.json obc.xml gurs.xml open.html data.html year.pdf stah.pdf stpermit.pdf mezquarry.pdf stud.pdf id60.pdf pal.pdf mez.pdf old.pdf idmeta.json'.split())
    return [dict(file=k,bytes=len(read(k)),sha256=sha(k),url=url(k))for k in sorted(files)]

BASE='sites documents areas bulletin facilities'.split()
NAMES=BASE+'districts overlaps plans sources thermometry fluids ratios concentrates growth'.split()
def clean(rows):
    return [{k:'' if v is None else str(v) for k,v in r.items()}for r in rows]

def datasets(data,pp):
    h,a=chemistry()
    districts,hits=regional_screen(data["sites"],data["areas"],pp)
    return dict(**data,districts=districts,overlaps=hits,plans=plans(pp),sources=sources(data['sites']),thermometry=h,fluids=a,ratios=ratios(a),
        concentrates=concentrates(),growth=growth())

def regional_screen(sites,areas,pp):
    districts=[]
    for x in sorted(S.f('obc')['features'],key=lambda x:x['properties']['SIFRA']):
        p=x['properties']
        rows=[r for r in sites if r['eid']==p['EID_OBCINA']]
        m=[r for r in rows if r['action']=='map']
        n=Counter(r['site'][:3]for r in m)
        districts.append(dict(code=p['SIFRA'],name=p['NAZIV'],eid=p['EID_OBCINA'],mapped=len(m),held=len(rows)-len(m),
            pits=n['SIQ'],rights=n['SIR'],metal=n['SIM'],coal=n['SIC'],missing_material=sum(not r['product']for r in m),
            coverage='no mapped record' if not m else 'rights only' if n['SIR']==len(m) else 'working evidence'))
    assert sum(x['mapped']+x['held']for x in districts)==4756
    hits=[]
    order=sorted(a['id']for a in areas if a['category']=='site area')
    index=shapely.STRtree([pp[k] for k in order])
    links={a['id']:a['site']for a in areas}
    for r in sites:
        if r['site'].startswith('SIR')or r['position_check']=='zero grid':continue
        pt=S.Point(float(r['e']),float(r['n']))
        for i in sorted(index.query(pt,predicate='within')):
            k=order[i]
            hits.append(dict(site=r['site'],right=links[k],area=k,edge_m=round(pt.distance(pp[k].boundary),2),
                survey=r['survey'],action=r['action'],identity='containment only',url=r['url']))
    return districts,hits


def public(allrows,pp,changes):
    def compact(name,omit):
        return [{k:v for k,v in r.items()if k not in omit.split() and v!=''}for r in allrows[name]]
    out={k:allrows[k] for k in NAMES if k not in ('sites','areas','documents','sources')}
    out['sites']=compact('sites','detail_file sha256 legacy_X legacy_Y listing list_row point_file eid')
    grouped={}
    for r in compact('documents','digest source row item'):
        ed=r.pop('edition',None)
        key=tuple(r.items())
        if ed:
            item=grouped.setdefault(key,dict(**r,years=[]))
            item['years'].append(ed)
        else:grouped[key]=r
    out['documents']=list(grouped.values())
    for r in out['sites']:
        if r['action']=='map':r['world']=changes.get(r['site'],'SI')
        if r['position_check']=='zero grid':
            del r['lon'],r['lat']
    out['areas']=compact('areas','file sha256 url check_area_m2')
    out['test']=footprints(out['areas'],pp)
    out['links']={r['file']:r['url']for r in allrows['sources']if r['file'].endswith('.pdf')or r['file']in ('open.html','data.html')}
    return out

def build(changes,table):
    data={k:tab('Vugg-Sava-'+k+'.csv')for k in BASE}
    _,pp=S.polygons({r['site']:dict(r,e=float(r['e']),n=float(r['n']))for r in data['sites']})
    allrows=datasets(data,pp)
    for k in NAMES[len(BASE):]:table('Vugg-Sava-'+k+'.csv',allrows[k])
    return public({k:clean(v)for k,v in allrows.items()},pp,changes)
