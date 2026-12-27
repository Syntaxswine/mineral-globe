"""Mongolia. Keep projects, dated tenements, workings and laboratory sites separate."""
from collections import Counter,defaultdict
from functools import lru_cache
from pathlib import Path
from datetime import datetime,timezone,timedelta
from lxml.html import fromstring
from pyproj import Geod,Transformer
from shapely.geometry import Point,Polygon,shape
from shapely.ops import transform
import shapely as sh
import json,re
from sary import ROOT,tab,sha,pack

D=Path(__file__).resolve().parent/'anas61'
G=Geod(ellps='WGS84')
EIA='https://eic.mn/envimpact/more.php?reportid='
PLACE={'MNG0026':'MCA-015285','MNG0034':'MCA-000723','MNG0018':'MCA-000011','MNG0025':'MCA-000198','MNG0027':'MCA-017111','MNG0040':'MCA-014799'}
def b(f):return (D/f).read_bytes()
def url(f):return b(f+'.url').decode().strip()
def j(f):return json.loads(b(f+'.json'))
def date(ms):return (datetime(1970,1,1,tzinfo=timezone.utc)+timedelta(milliseconds=ms)).date().isoformat()if ms else ''
def digest(v):return sha(pack(v).encode())
def norm(v):return re.sub('[^а-яөүёa-z0-9]','',v.lower())
def org(v):return re.sub(r'(?:гхоххк|ххк|хк|төүг|онөаатүг)$','',norm(v))
def join(v):return ' | '.join(dict.fromkeys(map(str,v)))
def ha(g):return abs(G.geometry_area_perimeter(g)[0])/10000
def polygons(tag):
    ids=j(tag+'ids')['objectIds']
    found=[]
    for i in range((len(ids)+499)//500):
        f=(tag+'-'if tag else 'lic')+str(i)+'.json'
        for v in json.loads(b(f))['features']:
            r=v['properties']
            found.append(r['FID'])
            yield dict(r,g=shape(v['geometry']),file=f,geometry_sha256=digest(v['geometry']))
    assert sorted(ids)==sorted(found)and len(set(found))==len(ids)

def boundary(features):
    items=list(features)
    idx=sh.STRtree([g for r,g in items])
    return lambda p:[items[i][0]for i in sorted(idx.query(p,predicate='within'))]

def lookup():
    adm=list(polygons('adm'))
    districts=boundary((r,r['g'])for r in adm if r['TYPE']==3)
    provinces=boundary((r,r['g'])for r in adm if r['TYPE']==2)
    features=json.loads((D.parent/'paro60'/'pin.geojson').read_bytes())['features']
    other=boundary((r['properties'],shape(r['geometry']))for r in features)
    def locate(p):
        a,d=provinces(p),districts(p)
        return dict(province=join(r['NAME']for r in a),aimag=join(r['NAME_L1']for r in a),
            district=join(r['NAME']for r in d),soum=join(r['NAME_L1']for r in d),unit=join(r['ID']for r in d),
            control=join(r['shapeName']for r in other(p)),
            consistent='yes'if len(a)==len(d)==1 and d[0]['PARENT_ID']==a[0]['ID']else 'review')
    return locate

def editions():
    result=[]
    for tag in ('old','old2',''):
        items=[v for v in polygons(tag)if v['TYPE_EN']in ('Mining License','Exploration License')]
        index={v['CODE']:v for v in items}
        assert len(index)==len(items)
        result.append(index)
    return result
def timeline(ed):
    for code in sorted(set().union(*ed)):
        a,h,z=[v.get(code)for v in ed]
        earliest=a or h
        changes=[]
        for key in ('NAME_MN','HOLDER_MN','AREA_HA','MIN_MN','GRANT_DATE','EXP_DATE','geometry_sha256'):
            values=[round(v[key],2)if key=='AREA_HA'else v[key]for v in (a,h,z)if v]
            if len(set(values))>1:changes.append(key.replace('geometry_sha256','outline'))
        row=dict(id=code,span='Both periods'if earliest and z else '2024 only'if earliest else '2025 only',
            changes=join(changes)or 'No observed difference',intersection_ha='',old_only_ha='',new_only_ha='')
        if earliest and z and earliest['g'].is_valid and z['g'].is_valid:
            x,y=earliest['g'],z['g']
            row.update(intersection_ha=round(ha(x.intersection(y)),4),old_only_ha=round(ha(x.difference(y)),4),
                new_only_ha=round(ha(y.difference(x)),4))
        for v,p in zip((a,h,z),('apr01','apr16','mar12')):
            for key,field in zip(('fid','name','holder','area_ha','commodity','geometry_sha256','file'),
                ('FID','NAME_MN','HOLDER_MN','AREA_HA','MIN_MN','geometry_sha256','file')):
                row[p+'_'+key]=v[field]if v else ''
        yield row

def t(el):return ' '.join(el.text_content().split())
def parse(raw):
    # No nearest-number matching, no unsuffixed numbers. A and А remain leads.
    direct=r'(?<![\w/])([MМ]V)\s*([-–—]?)\s*([0-9]{8}|[0-9]{6})(?!\w)'
    for m in re.finditer(direct,raw):
        code='MV-'+m[3]
        yield code,'Literal'if m[0]==code else 'Typography',m[0]
    for m in re.finditer(r'(?<![\w/-])([0-9]{1,6})\s*[АA](?!\w)',raw):
        yield 'MV-'+m[1].zfill(6),'Suffix lead',m[0]
def witness(title):
    if re.search(r'хаалт|нөхөн сэргэ|хайгуул',title,re.I):return ''
    x=re.search(r'\b(?:уурхай\w*|олборло\w*|карьер\w*|орды[гн]\b.{0,58}?(?:ашигла|олборло)\w*|орд\s+ашигла\w*)',title,re.I)
    return ' … '.join(x[0].split()[::max(1,len(x[0].split())-1)])if x else ''
def evidence(licences):
    for i,r in enumerate(fromstring(b('all.html').decode()).xpath('//article'),1):
        n=r.xpath('.//h2/a/@href')[0].split('=')[-1]
        assert n.isdigit()
        title=t(r.xpath('.//h2')[0])
        fields=[t(p).split('::')[-1].strip()for p in r.xpath('.//div[contains(@class,"entry-content")]/p')]
        owner,place=fields[:2]
        raw=fields[2].split(':')[-1].strip()if len(fields)>2 else ''
        term=witness(title)
        tokens=list(dict.fromkeys(parse(raw)))
        row=dict(id='E'+n,report=n,serial=i,date=t(r.xpath('.//time')[0]),witness=term,
            tokens=join(tok for k,mode,tok in tokens),codes=join(k for k,mode,tok in tokens),
            matched=join(k for k,mode,tok in tokens if k in licences),qualified='',source=EIA+n,
            title_sha256=digest(title),operator_sha256=digest(owner),place_sha256=digest(place),
            licence_sha256=digest(raw),article_sha256=digest(t(r)))
        pairs=[]
        for u,(k,mode,tok)in enumerate(tokens,1):
            ref=licences.get(k)
            check=[]
            if ref:
                if org(owner)==org(ref['holder_mn'])and org(owner):check.append('Holder')
                for label,key in [('Province','aimag'),('District','soum')]:
                    text=norm(ref[key])
                    # Word start avoids reading Govi or Tov inside another region.
                    if text and any(norm(part).startswith(text)for part in re.split(r'[^\w-]+',place)):check.append(label)
                if norm(ref['aimag'])==norm(ref['soum'])and len(check)==2 and 'Holder'not in check and norm(place).count(norm(ref['aimag']))<2:check.remove('District')
            status=('Absent in March'if not ref else 'Suffix lead'if mode=='Suffix lead'else 'Review project type'if not term
                else 'Check operator and location'if len(check)<2 else 'Project reference')
            pairs.append(dict(id='E'+n+'-'+str(u),report='E'+n,date=row['date'],code=k,token=tok,form=mode,
                witness=term,agreement=join(check),decision=status,source=EIA+n))
        row['qualified']=join(z['code']for z in pairs if z['decision']=='Project reference')
        yield row,pairs

def overview(ed):
    locate=lookup()
    for code,v in ed[-1].items():
        g=v['g']
        p=g.centroid
        method='Centroid'
        if not g.contains(p):
            p=g.representative_point()
            method='Interior point'
        fid=v['FID']
        link=url(v['file']).split('?')[0]+f'?where=FID%3D{fid}&outFields=FID,CODE,NAME_EN,NAME_MN,TYPE_EN,MIN_EN,AREA_HA&outSR=4326&f=geojson'
        row=dict(id=code,fid=fid,name=v['NAME_EN'].strip(),native=v['NAME_MN'].strip(),
            kind=v['TYPE_EN'],commodity=(v['MIN_EN']or '').strip(),mineral=v['MIN_MN'].strip(),
            holder=v['HOLDER_EN'],holder_mn=v['HOLDER_MN'],grant=date(v['GRANT_DATE']),expiry=date(v['EXP_DATE']),
            flag=v['MRPAM'],area_ha=v['AREA_HA'],measured_ha=round(ha(g),4),valid='yes'if g.is_valid else 'no',
            method=method,lon=p.x,lat=p.y,**locate(p),file=v['file'],locator=f"March 2025 · FID {fid} · {code}",
            source=link,geometry_sha256=v['geometry_sha256'])
        yield row

@lru_cache(None)
def screen():
    ed=editions()
    refs={r['id']:r for r in overview(ed)}
    reports,pairs=[],[]
    bycode=defaultdict(list)
    for r,items in evidence(refs):
        reports.append(r)
        pairs.extend(items)
        for v in items:bycode[v['code']].append(v)
    for code,r in refs.items():
        group=bycode[code]
        accepted=[v['report']for v in group if v['decision']=='Project reference']
        decision=('Exploration'if code.startswith('XV-')else 'Invalid boundary'if r['valid']!='yes'
            else 'Boundary review'if r['consistent']!='yes'or not r['control']else
            'EIA project'if accepted else 'Feasibility reference'if code=='MV-017121'else
            'Check report'if group else 'Licence only')
        r.update(reports=join(v['report']for v in group),references=join(accepted),decision=decision,
            site='MCA-'+code[3:]if decision in ('EIA project','Feasibility reference')else '')
    return list(refs.values()),reports,pairs,ed
def register(put,links,table):
    for f in ['all.html']+[f'lic{i}.json'for i in range(7)]:links['anas61/'+f]=url(f)
    for r in screen()[0]:
        if not r['site']:continue
        put(r['site'],'MCA',r['lon'],r['lat'],'Mongolia',r['province'],r['name'],r['decision'],
            r['commodity'],'','Mongolia · EITI licence area',r['source'],r['commodity'],file='anas61/'+r['file'],
            locator=r['locator'],locality=r['district'],position=r['method']+' of licence polygon. Project evidence only. No pit position or production inferred.')

def land(ed):
    """Screen whole polygons against Tang & Werner, including tenements without project matches."""
    import pyogrio.raw
    project=Transformer.from_crs(4326,6933,always_xy=True).transform
    bbox=project(87,41)+project(121,53)
    meta,fids,wkb,(ids,)=pyogrio.raw.read('tmp/footprints.shp',bbox=bbox,return_fids=True,columns=['OBJECTID'])
    assert all(ids==fids+1)
    areas=sh.from_wkb(wkb)
    tree=sh.STRtree(areas)
    for code,v in ed[-1].items():
        if not v['g'].is_valid or code.startswith('XV-'):continue
        g=transform(project,v['g'])
        for i in sorted(tree.query(g)):
            a=areas[i]
            if not a.is_valid:continue
            size=g.intersection(a).area
            if size<1:continue
            u=int(ids[i])
            yield dict(id=code+'-'+str(u),code=code,polygon=u,intersection_m2=round(size,1),
                licence_pct=round(100*size/g.area,4),footprint_pct=round(100*size/a.area,4),epsg=6933,
                locator='Tang & Werner v2 · OBJECTID '+str(u),source='https://doi.org/10.5281/zenodo.7894216')

def local(g,p):
    # Centre an azimuthal equidistant plane on the observation. Densify long edges.
    project=Transformer.from_crs(4326,f'+proj=aeqd +lat_0={p.y} +lon_0={p.x} +ellps=WGS84',always_xy=True).transform
    return round(transform(project,sh.segmentize(g,0.001)).distance(Point(0,0)),1)
def labs(ed):
    items=[(k,v['g'])for k,v in ed[-1].items()if k.startswith('MV-')and v['g'].is_valid and 'Coal'in v['MIN_EN']]
    # Geodesic distance rerank all polygons within a conservative angular envelope.
    tree=sh.STRtree([g for k,g in items])
    for r in tab('Paro-samples'):
        for field in ('book','attribute','symbol'):
            x,y=[float(r[field+'_'+k])for k in ('x','y')]
            p=Point(x,y)
            radius=items[tree.nearest(p)][1].distance(p)*2+.01
            near=sorted((local(items[i][1],p),items[i][0])for i in tree.query(sh.box(x-radius,y-radius,x+radius,y+radius)))
            dist,code=near[0]
            yield dict(id=r['id']+'-'+field,sample=r['id'],lab=r['lab'],mine=r['mine'],method=r['method'],
                collection=r['collection'],version=field,lon=x,lat=y,district=r[field+'_area'],
                closest=code,distance_m=dist,inside=join(k for d,k in near if d==0),
                bulagt_m=local(ed[-1]['MV-017121']['g'],p)if r['id']=='S31'else '',
                locator=('WoCQI · row '+r['row']if field=='book'else 'OFR 2015–1144 · '+field+' · '+r['locator']),
                source='Vugg-Paro-samples.csv'if field=='book'else r['source'])

def quarry(ed):
    elements=j('way')['elements']
    w,=[v for v in elements if v['type']=='way'and v['id']==798396449]
    coords={v['id']:(v['lon'],v['lat'])for v in elements if v['type']=='node'}
    geom=Polygon([coords[n]for n in w['nodes']])
    assert geom.is_valid and w['tags']['name']=='Хөвбулаг уурхай'
    for tag,db in zip(('Apr01','Apr16','Mar12'),ed):
        r=db['MV-017121']
        g=r['g']
        shared=ha(g.intersection(geom))
        yield dict(id=tag,code='MV-017121',label=w['tags']['name'],fid=r['FID'],file=r['file'],
            way=w['id'],version=w['version'],edit=w['timestamp'],quarry_ha=round(ha(geom),4),
            licence_ha=round(ha(g),4),shared_ha=round(shared,4),of_way_pct=round(100*shared/ha(geom),3),
            of_licence_pct=round(100*shared/ha(g),3),credit='© OpenStreetMap contributors · ODbL 1.0',
            source='https://www.openstreetmap.org/way/798396449/history/1')

def cases():
    for n in ('7588','7673','7674','6618','9426','9223'):
        v,=[r for r in tab('Paro-'+('archive'if n.startswith('7')else 'index'))if r['fund']==n]
        desc,link={
          '7588':('2015 feasibility · 17121А, Mandal-Altai, lignite, Delger. Number, operator, commodity, district and named quarry agree. The licence is called Bulagt.','MV-017121'),
          '7673':('Anas · 1981–84 exploration later allocated to Shar Khad 14532А. The licence name alone would miss this link.','MV-014532'),
          '7674':('Anas · 2011 extraction and reserve movement. The year belongs to that filing, not both modern polygons.',''),
          '6618':('Exploration · 15266Х. No XV-015266 match in the three editions. A missing exploration code proves no conversion.',''),
          '9426':('Later Hövbulag exploration · 15266Х. Keep distinct from the 17121А feasibility case.',''),
          '9223':('Anas bodies 3 and 4 · 2019 exploration. No parcel succession inferred from 12829Х.','')
        }[n]
        yield dict(id='F'+n,topic='Anas'if n in ('7673','7674','9223')else 'Hövbulag',codes=link,
            locator='Fund '+n,token=v['tokens'],note=desc,source=v['source'])
    yield dict(id='A1',topic='Anas',codes='MV-014532 | MV-021634',locator='EIC 9931 · letter 11/4182 · 6 July 2026 · p. 1',
        token='MV-014532, MV-021634',note='Visual reading. One fluorite project in Tumentsogt, open and underground. Two Shar Khad licence areas under F J P M. Neither establishes a shaft position.',
        source=url('4865.pdf')+'#page=1')
    for k,topic,file,loc,note in [
      ('A2','Altan Tsagaan Ovoo','ato.pdf','NI 43-101 · pp. 15, 41, 43, 92, 280','Property defined as MV-017111. The report distinguishes the earlier boundary. Figure 9.1 is historical.'),
      ('A3','Boroo','step.html','Steppe Gold · 1 August 2024 · opening paragraph','The company reported acquiring Boroo Gold from a subsidiary of Boroo Pte. Distinguish operator, parent and former owner.'),
      ('A4','Boroo','ops.html','Operations · Boroo and Ulaanbulag','Corporate grouping corroborates the mine names. It does not locate individual veins or workings.')]:
        yield dict(id=k,topic=topic,codes='MV-017111'if k=='A2'else 'MV-000198 | MV-015285',locator=loc,token='',note=note,
            source=url(file)+('#page=15'if k=='A2'else ''))

def facilities(ref):
    notes={
      18:([11],'Erdenetiin Ovoo · operator, Cu–Mo, Bayan-Undur and E7558/E5242. Project reference.'),
      19:([9630,17541,17535],'E6900 names MAK. E10099 groups three parcels in Mandakh, Dornogovi. Yearbook says Omnogovi.'),
      44:([1105,3284,21065],'E4740 and E7727 name MongolCzech. E9858 groups three codes under a different name. No unique parcel.'),
      25:([198],'E7881 names Boroo, gold, Selenge and one licence. Other reports list groups. Reference to the named parcel. Ownership changed.'),
      26:([15285],'E8317 and fund 10058 name both districts. The area crosses into Selenge. The original centre remains in Tov. See Eruu district check.'),
      27:([17111],'E9506 connects ATO to Urd tsagaan ovoo. Independent NI 43-101 property definition p. 15. Operator label differs.'),
      29:([8888,17607,21585],'E9712 lists two licences. E9096 identifies body V in the east. No single Bayangol parcel selected.'),
      33:([],'No secure link to the named operator and the specific Tsav working.'),
      34:([723,20759],'E7305 lists two codes. The operator locates the zinc project 13 km north of Baruun-Urt, in Sukhbaatar. Table 1 ties it to 723. See Eruu.'),
      40:([14799],'E5691 ties E-Trans and limestone to Tevsh Nuur, Bayantsagaan. E7941 corroborates the suffix ID.'),
      41:([],'Olon Ovoot station and operator do not isolate a parcel.'),
      42:([],'Aggregate of multiple placer workings.')}
    u=defaultdict(list)
    for r in tab('Yearbook'):
        if r['code']=='MN':u[r['facility']].append(r)
    for k,group in sorted(u.items()):
        r=group[0]
        codes,note=notes.get(int(k[3:]),([],'Earlier independent placement retained.'))
        yield dict(id=k,name=r['name'],place=r['place'],operator=r['operator'],commodity=join(v['commodity']for v in group),
            entries=join(v['entry']for v in group),site=r['site'],codes=join('MV-%06d'%i for i in codes),
            decision='Licence reference'if k in PLACE else 'Earlier placement'if r['site']else 'Open',
            note=note,source=r['source'])

@lru_cache(None)
def pages(k):
    import pypdfium2 as pdf
    with pdf.PdfDocument(str(D/(k+'.pdf')))as doc:
        result=[]
        for page in doc:
            obj=page.get_textpage()
            result.append(' '.join(obj.get_text_bounded().split()))
            obj.close()
            page.close()
        return result

def cite(k,page,locator):
    return dict(file=k+'.pdf',pdf=page,locator=locator,passage_sha256=sha(pages(k)[page-1].encode()),
        source=url(k+'.pdf')+'#page='+str(page))
def fluids():
    # Independent ranges, never paired end members. No transfer of a graph symbol to a sample ID.
    rows=[
    ('A','L',220,490,9.0,22.5,'',''),('A','V',259,395,5.4,25.4,'',''),('A','S',215,362,36.2,43.5,228,500),
    ('B','L',280,377,19.5,27.4,'',''),('B','V',333,500,16,21.7,'',''),('B','S',215,432,36.2,51.1,330,500),
    ('C','L',160,350,3.4,15.6,'','')]
    for vein,kind,lo,hi,a,z,x,y in rows:
        yield dict(id=vein+kind,deposit='Bayan-Uul',host='Quartz',vein=vein,phase=dict(L='Liquid-rich',V='Vapor-rich',S='Halite-bearing')[kind],
            th_min=lo,th_max=hi,td_min=x,td_max=y,salinity_min=a,salinity_max=z,units='°C · wt% NaCl equivalent',
            method='Linkam LK600 · '+('halite dissolution [33]'if kind=='S'else 'freezing depression [32]'),
            warning={'C':'Fig. 14 encloses a blue V symbol in the C group. Text says L only. Use §5.3 over abstract.',
            'B':'Conclusion reaches 550 °C. Results give V to 500 and S Th to 432. Keep Td separate.',
            'A':'S Th and Td have separate ranges. No opaque daughter identification assumed.'}[vein],
            **cite('bay',15 if vein=='C'else 14,'§5.3 · '+vein+' veinlets · method p. 9'))
    for v,z,phase,lo,hi,a,b1 in [('I','Main','I',194,327,'',''),('II','Main','II',194,282,'',''),('III','Main','III',208,240,'',''),
        ('CI','Central','I',289,355,'',''),('CII','Central','II',254,292,'',''),
        ('BI','Boroo','I · CO₂-rich',317,362,3,6),('BII','Boroo','II · aqueous',237,305,3.6,5.4)]:
        bor=z=='Boroo'
        yield dict(id='K'+v,deposit='Boroo'if bor else 'Gatsuurt',host='Quartz',vein='Two quartz vein generations'if bor else z+' zone · disseminated and stockwork',
            phase=phase,th_min=lo,th_max=hi,td_min='',td_max='',salinity_min=a,salinity_max=b1,
            units='°C · wt% NaCl equivalent'if bor else '°C',method='Fluid inclusion study · thesis summary',
            warning='Primary types. No one-to-one link to vein generations or licence.'if bor else 'No salinity in this passage. Type numbers local to this study.',
            **cite('bor',14,'Khishgee 2015 · '+('§5.4.2'if bor else '§5.4.1 · begins p. 13')))

# Hand read on p. 22. Red/orange fused staircases are intervals. Pixel positions
# are relative to the 1395 x 1024 window with top-left at (905,2145) in a 4275 px page.
MARKS={
 'L':[(509,209),(493,254),(509,288),(554,350),(378,364),(568,371),(657,368),(476,378),
      (369,399),(440,392),(668,401),(310,406),(395,406),(415,406),(420,406),(493,416),
      (509,406),(509,418),(556,406),(599,418),(399,435),(568,431),(366,448),(439,447),
      (476,447),(534,448),(572,452),(561,474),(620,505),(600,535),(582,546),
      (192,563),(202,556),(313,553),(323,553),(378,556),(399,556),(196,590),(189,609),
      (199,602),(250,602),(389,589),(395,608),(192,631),(250,626),(347,631),(428,657),(189,673)],
 'V':[(554,195),(540,279),(628,342),(439,358),(439,364),(510,382),(439,394),(466,430),(568,431),(229,546)],
 'S':[(1138,291),(980,395),(987,389),(943,422),(858,498),(819,538),(771,595)]}
def marks():
    import pypdfium2 as pdf
    import numpy as np
    with pdf.PdfDocument(str(D/'bay.pdf'))as doc:
        p=doc[21]
        bitmap=p.render(scale=4275/p.get_height(),rev_byteorder=True)
        a=bitmap.to_numpy()[2145:3169,905:2300].astype(int)
    # Retain separable centres. Reject covered or overlapping triangles, doubled
    # diamonds and every crowded square except the isolated high-salinity one.
    drop={'L':{(440,392),(420,406),(509,406),(509,418),(568,431),(189,609),(199,602)},
          'V':{(439,358),(439,364)},'S':set(MARKS['S'][1:])}
    for phase,points in MARKS.items():
        for j1,(x,y)in enumerate(points,1):
            if (x,y)in drop[phase]:continue
            rgb={'L':(167,167,165),'V':(39,114,187),'S':(255,126,36)}[phase]
            count=int((np.max(np.abs(a[y-5:y+6,x-5:x+6]-rgb),axis=2)<32).sum())
            if count<65:raise ValueError((phase,x,y,count))
            ellipse='C'if x<465 and y>514 else 'A + B'if phase!='S'else 'Outside ovals'
            yield dict(id='P'+phase+str(j1),deposit='Bayan-Uul',phase=phase,oval=ellipse,x=x,y=y,
                approx_th_c=round(600*(898-y)/844),approx_wt=round(60*(x-122)/1193,1),
                centre_pixels=count,scope='Selected graphic mark · about ±10 °C and ±0.7 wt% for symbol width',
                warning='V symbol inside C oval conflicts with C text. No allocation.'if phase=='V'and ellipse=='C'else
                'Graphic estimate only. No inclusion ID, unique count or individual vein assignment.',
                **cite('bay',22,'Fig. 14 · crop pixel '+str(x)+', '+str(y)))

def growth():
    entries=[
    (11,'6d–f','BDH-78-22_560m','Biotite','Chlorite','Partial replacement · diorite porphyry'),
    (11,'7c–d','','Plagioclase','Sericite','Phyllic replacement · host rock'),
    (11,'7c–d','','K-feldspar','Sericite','Phyllic replacement · host rock'),
    (11,'7c–d','','Biotite','Chlorite','Phyllic replacement · host rock'),
    (13,'8b','BDH-78-36_797m','A vein','B vein','Cut · potassic'),
    (13,'8c','BHD-78-30_690m','A vein','B vein','Cut · phyllic'),
    (13,'8d','BHD-78-31_713m','Early chalcopyrite vein','B vein','Cut · phyllic'),
    (13,'8d','BHD-78-31_713m','B vein','C vein','Cut · phyllic'),
    (13,'8e','BDH-78-35_780m','B vein','C vein','Cut · potassic'),
    (13,'8f','BHD-78-7_438m','C vein','Calcite vein','Cut · late barren vein'),
    (14,'9i','BDH-78-1_404m','Chalcopyrite','Sphalerite','Caption describes alteration. Body p. 13 gives association only.')]
    for i,(p,f,r,a,b1,note)in enumerate(entries,1):
        yield dict(id='G'+str(i),deposit='Bayan-Uul',sample=r,early=a,late=b1,evidence=note,
          **cite('bay',p,'Fig. '+f+(' · §5 text'if f=='7c–d'else ' · caption')))
def isotopes():
    for i,(s,m,v,x)in enumerate([('BDH-42-1','Chalcopyrite','',-.5),('BU180815-5','Chalcopyrite','',-.6),
        ('BU180815-6','Chalcopyrite','',2.3),('BDH-78-36','Pyrite','B',5.3),('BDH-78-14','Pyrite','C',-1.4),
        ('BU180815-7','Molybdenite','',1.9),('BDH-78-1','Pyrite','C',2.1),('BDH-78-14','Quartz','C',5.6),
        ('BDH-78-36','Quartz','B',7.8),('BDH-78-43','Quartz','A',5.3)],1):
        yield dict(id='T'+str(i),deposit='Bayan-Uul',sample=s,phase=m,vein=v,value=x,
          units='δ¹⁸O H₂O ‰'if i>7 else 'δ³⁴S V-CDT ‰',
          warning='Derived water. Compare conflicting mineral and fluid labels pp. 16, 23–24.'if i>7 else
          'Below the stated overall minimum on p. 17.'if i==5 else 'Mineral isotope. Not an inclusion assay.',
          **cite('bay',19,'Table 2 · data row '+str(i)))

def sources():
    files={'all.html':'Mongolia EIC · mining project category · heading, visible date and licence field',
        '4865.pdf':'Report 9931 · scan · letter 11/4182 p. 1',
        'way.json':'© OpenStreetMap contributors · way 798396449 v1 and nodes · ODbL 1.0',
        'bor.pdf':'Chinbat Khishgee 2015 · North Khentei doctoral thesis · §5.4',
        'bay.pdf':'Bilegsaikhan et al. 2024 · 10.3390/min14030320 · CC BY 4.0',
        'ato.pdf':'Steppe Gold · ATO technical report · property definition',
        'ops.html':'Steppe Gold · Boroo and Ulaanbulag',
        'step.html':'Steppe Gold · transaction release 1 August 2024'}
    for tag,desc in [('old','Licenses 20240401'),('old2','MLicense0416'),('','Licenses · MRPAM 2025.03.12'),('adm','AdminUnit')]:
        prefix=tag or 'fs'
        for f in [(tag+'meta'if tag else 'info'),prefix,prefix+'0',tag+'ids']+[
            (tag+'-'if tag else 'lic')+str(i)for i in range((len(j(tag+'ids')['objectIds'])+499)//500)]:
            files[f+'.json']='ArcGIS · eitiadmin · '+desc
    for f,note in files.items():
        yield dict(file=f,path='anas61/'+f,bytes=(D/f).stat().st_size,sha256=sha(b(f)),
            accessed=b(f+'.time').decode().strip(),note=note,source=url(f))
    for r in tab('Paro-sources'):
        if r['file']in ('pin.geojson','tailan.pdf'):
            yield {k:r[k]for k in ('file','path','bytes','sha256','accessed','note','source')}
    for k in ('Yearbook','Paro-samples','Paro-archive','Paro-index'):
        p=ROOT/('Vugg-'+k+'.csv')
        yield dict(file=p.name,path='../../'+p.name,bytes=p.stat().st_size,sha256=sha(p.read_bytes()),
            accessed='',note='Related register',source=p.name)
    for ext in ('dbf','shp','shx','prj','cpg'):
        p=Path('tmp/footprints.'+ext)
        yield dict(file=p.name,path=p.as_posix(),bytes=p.stat().st_size,sha256=sha(p.read_bytes()),
            accessed='',note='Tang & Werner v2 · EPSG:6933 · CC BY 4.0',source='https://doi.org/10.5281/zenodo.7894216')
NAMES='licences reports pairs timeline land facilities cases quarry labs fluids marks growth isotopes sources'.split()
def datasets():
    from kalba import stringify
    ref,reports,pairs,ed=screen()
    return {k:stringify(rows)for k,rows in dict(licences=ref,reports=reports,pairs=pairs,timeline=timeline(ed),land=land(ed),
        facilities=facilities(ref),cases=cases(),quarry=quarry(ed),labs=labs(ed),fluids=fluids(),marks=marks(),
        growth=growth(),isotopes=isotopes(),sources=sources()).items()}
def compact(d):
    return {k:[{c:x for c,x in r.items()if x and not c.endswith('sha256')}for r in rows]
        for k,rows in d.items()if k!='sources'}
def build(table):
    d=datasets()
    assert list(d)==NAMES
    for k,v in d.items():table('Vugg-Anas-'+k+'.csv',v)
    return compact(d)
