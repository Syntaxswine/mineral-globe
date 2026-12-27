"""Vegagerðin Námuskrá and IS 50V. Auditable national register, no location repair."""
from collections import Counter,defaultdict
from functools import lru_cache
from pathlib import Path
import datetime, json, math
from sary import ROOT,sha
D=Path(__file__).resolve().parent/'nemunas65'
def read(f):return (D/f).read_bytes()
def meta(f,suffix):return read(f+'.'+suffix).decode().strip()
def url(f):return meta(f,'url')
def js(f):return json.loads(read(f+'.json'))
def present(x):return ''if x is None else x
# Controlled field translations. Retain both dimensions even for a single-material site.
TEXT={'Möl':'Gravel','Stórgrýtt möl':'Bouldery gravel','Sandur':'Sand','Sylti/leir':'Silt or clay',
 'Möl blönduð fínefnum (F2)':'Gravel with fines (F2)','Jökulruðningur':'Glacial till',
 'Fínefnaríkur sandur með möl':'Sand with fines and gravel','Fínefnaríkur sandur':'Sand with fines',
 'Mold':'Soil','Moldarblandað efni':'Soil mixture','Skriðuefni':'Slope debris','Stórgrýti':'Boulders',
 'Fínefnaríkt efni (F3)':'Fines-rich material (F3)','Basalt':'Basalt','Gjall':'Scoria','Þóleiít':'Tholeiite',
 'Dílabasalt':'Porphyritic basalt','Ólivínþóleiít':'Olivine tholeiite','Líparít':'Rhyolite',
 'Díorít':'Diorite','Andesít':'Andesite','Rauðamöl':'Red gravel','Gabbró':'Gabbro',
 None:'','Óskráð':'','Annað':''}
STATE={'Efnistöku lokið':'Extraction ended','Náma í notkun':'Reported in use','Efni búið':'Material exhausted'}
SKIP={'Engin fyrri efnistaka':'No prior extraction','Landeigandi andvígur efnistöku':'Owner objection',
      'Friðun':'Protection','Ekki skráð':'Status unknown'}
KINDS={'Setnáma':'Sediment','Storkubergsnáma':'Igneous rock','Set- og bergnáma':'Sediment and rock','Ekki skráð':'Unspecified'}
SIZES=(755,340,1783,628,178)
HOLES=(4216,2053,277)
def arc(holes=False):
    for i,n in enumerate(HOLES if holes else SIZES):
        key=('pids'if holes else 'nids')+str(i)
        ids=sorted(js(key)['objectIds'])
        assert len(ids)==len(set(ids))==n
        for off in range(0,n,900):
            name=('pit'if holes else 'quarry')+str(i)+'-'+str(off)
            data=js(name)
            assert data['spatialReference']['wkid']==3057
            for oid,r in zip(ids[off:off+900],data['features'],strict=True):
                a=r['attributes']
                assert a['OBJECTID']==oid
                assert max(abs(a['PNT_'+k.upper()]-r['geometry'][k])for k in 'xy')<.0001
                yield name+'.json',i,a

def shape(key,pts):
    import pyogrio as ogr,shapely as sh
    spec,ids,wkb,c=ogr.raw.read('/vsizip/'+(D/key).as_posix(),return_fids=True)
    g=sh.from_wkb(wkb)
    assert spec['crs']=='EPSG:4326'and all(sh.is_valid(g))
    xy=sh.points(pts)
    ix,j=sh.STRtree(g).query(xy)
    sh.prepare(g)
    inside=sh.contains(g[j],xy[ix])
    match={}
    for n,a in zip(ix[inside],j[inside]):
        assert n not in match
        match[n]=dict(zip(spec['fields'],[v[a]for v in c]))
    return match

def decision(p,land):
    if p['STADARFLOKKUN']=='Skering':return 'Road cut'
    assert p['STADARFLOKKUN']=='Náma'
    if p['EFNISTAKA']in SKIP:return SKIP[p['EFNISTAKA']]
    if p['FRAGANGUR']=='Óopnuð':return 'Conflicting status'
    if not land:return 'Position outside'
    return 'Mapped'

@lru_cache(None)
def catalogue():
    from lxml import etree
    from pyproj import Transformer,Geod
    root=etree.fromstring(read('ice.gml'))
    features=js('ice')['features']
    gml={n[0].get('fid'):(i,n[0])for i,n in enumerate(root.findall('{*}featureMember'),1)}
    rows={a['IDNAMA']:(file,i,a)for file,i,a in arc()}
    assert len(gml)==len(rows)==len(features)==len(set(v['id']for v in features))==3684
    points=[v['geometry']['coordinates']for v in features]
    coast=shape('coast.zip',points)
    areas=shape('areas.zip',points)
    assert set(coast)==set(areas)
    tr=Transformer.from_crs(3057,4326,always_xy=True)
    geod=Geod(ellps='WGS84')
    output=[]
    for index,v in enumerate(features):
        p=v['properties']
        key=p['FASTNR']
        assert v['id']=='namur_2022_1.'+str(rows[key][2]['OBJECTID'])
        ordinal,member=gml[v['id']]
        assert all(member.findtext('{*}'+k)==(None if val is None else str(val))for k,val in p.items())
        pt=member.find('.//{*}Point')
        assert pt.get('srsName').endswith('#3057')and v['geometry']['type']=='Point'
        x,y=map(float,pt.findtext('{*}coordinates').split(','))
        file,layer,a=rows[key]
        assert (x,y)==(a['PNT_X'],a['PNT_Y'])
        common=set(a)&set(p)
        assert len(common)==9 and all(a[k]==p[k]for k in common)
        lon,lat=points[index]
        error=geod.inv(lon,lat,*tr.transform(x,y))[-1]
        assert error<.004
        z=areas.get(index,{})
        shore=coast.get(index,{})
        reason=decision(p,z)
        prefix=str(key)
        lith=p['BERGGERD'];sed=p['SETGERD']
        material=', '.join(filter(bool,[TEXT[sed],TEXT[lith]]))
        output.append(dict(id='Q'+prefix,decision=reason,site='VGN-'+prefix if reason=='Mapped'else '',
            name=p['HEITI'],kind=KINDS[p['GERD']],status=STATE.get(p['EFNISTAKA'],SKIP.get(p['EFNISTAKA'],'')),
            material=material,lon=lon,lat=lat,easting=x,northing=y,residual_mm=round(error*1000,4),
            municipal=z.get('sveitarfel',''),municipal_code=z.get('nrsveitarf',''),
            municipality_uuid=z.get('uuid',''),coast_uuid=shore.get('uuid',''),gml=ordinal,geojson=index+1,
            arc=file,layer=layer,oid=a['OBJECTID'],legacy=present(a['GAMLANAMUNR']),linked=int(a['GRYFJA_BORHOLA']),
            cavities=present(a['HOLUFYLLINGAR']),alteration=present(a['UMMYNDUN']),fractures=present(a['SPRUNGUR']),
            vesicles=present(a['BLODRUR']),**{k:present(val)for k,val in p.items()}))
    return sorted(output,key=lambda r:r['FASTNR'])

def register(put,links,table):
    for f in ('ice.json','ice.gml','coast.zip','areas.zip'):links['nemunas65/'+f]=url(f)
    for r in catalogue():
        if not r['site']:continue
        put(r['site'],'VGN',r['lon'],r['lat'],'Iceland',r['municipal'],r['name'],r['status'],r['material'],'',
            'Vegagerðin · '+r['kind'],url('ice.html'),r['GERD']+' · '+r['EFNISTAKA'],
            file='nemunas65/ice.json',locator='namur_2022_1 · FASTNR '+str(r['FASTNR']),locality=r['municipal'],
            position='Register point in both IS 50V layers. Materials describe the site. Dates refer to records.')

def holes(cat):
    parents={r['FASTNR']:r for r in cat}
    seen=set()
    for f,i,a in arc(True):
        assert a['TEGUND']==[1,0,-1][i]
        r=parents.get(a['IDNAMA'])
        x,y=a['PNT_X'],a['PNT_Y']
        suspect=x==y==200000
        offset=math.hypot(x-r['easting'],y-r['northing'])if r and not suspect else None
        if r:seen.add(a['IDNAMA'])
        yield dict(id='H'+str(a['IDHOLA']),parent=r['id']if r else '',decision=r['decision']if r else 'Absent parent',
            survey=['Test pit','Borehole','Pit or borehole'][i],arc=f,layer=i,
            date=datetime.datetime.fromtimestamp(a['DAGS']/1000,datetime.timezone.utc).date().isoformat(),
            offset_m=''if offset is None else round(offset,2),
            review='Repeated 200000 pair'if suspect else 'No join'if not r else 'Over 1 km'if offset>1000 else 'Within 1 km',
            **{k:present(v) for k,v in a.items()})
    assert seen=={i for i,v in parents.items()if v['linked']==1}

def reports(cat):
    from gravel import pages
    index={v['FASTNR']:v for v in cat}
    report=list(pages(D/'steel.pdf'))
    for n,key,name in [(6,20140,'Nónfjall'),(8,19932,'Grjótnám við Þórshöfn'),(9,22057,'Bruni 1'),
                (11,18956,'Höfðaskarð'),(13,20459,'Hamranes'),(15,20494,'Helguvík')]:
        p=report[n-1]
        assert name+' og er nr. '+str(key)in ' '.join(p.split())
        yield dict(id='R'+str(key),parent=index[key]['id'],name=name,register=index[key]['name'],
            locator='Mannvit · PDF '+str(n)+' · printed '+str(n-3),
            note='The authors distinguish the sampled face at Efri Höfði from the older entry, probably about 150 m to its east. See Figure 10. Hold the sample apart.'if key==18956 else
                 'The study cites this register number and name. No individual specimen coordinate inferred.',
            file='steel.pdf',page_sha256=sha(p.encode()),source=url('steel.pdf')+'#page='+str(n))

LEADS={'305670':'1956 exploration · compare 122104. Seek section plans, level register and sampling book.',
 '122104':'1956 exploration · compare 305670. Same author and campaign. Possibly another accession of one report.',
 '300465':'Ore structure and composition at two deposits. Look for specimen labels and separate mine columns.',
 '311964':'Combine report on 1955 operations. Check annexes for work numbers and changes in numbering.',
 '147510':'Survey bureau report for 1937. Check levels, shaft numbering and later revisions.',
 '413952':'Conflicting dates. Catalogue says 1931 but the title refers to 1937.',
 '147529':'Year missing. Work in 1927–28. Keep the mines distinct.',
 '97277':'Wall-rock alteration study. Seek specimen keys and references to mine workings.',
 '238106':'Regional compilation. Follow references to original plans.',
 '309229':'Reserve calculation. Same entry as the earlier Bukuka catalogue review.',
 '317950':'1953 campaign. Seek survey plans predating the sample.',
 '132398':'Reserve calculations. Check numbering against later developments.',
 '135167':'Exploration report. Separate the two deposits before comparing names.',
 '65756':'Placer search. District context only.',
 '369217':'Early exploration. Trace changes in level and working numbers.'}
def rg(k):
 from lxml.html import fromstring
 for n,t in enumerate(fromstring(read(k+'.html')).xpath('//tr'),1):
  cells=[' '.join(q.text_content().split())for q in t.xpath('./td')]
  if not any('Букук' in v or 'букук' in v for v in cells):continue
  yield n,cells,t.xpath('.//a/@href')

def archive():
    leads={}
    for f in sorted(D.glob('geo*.html')):
        for n,r,u in rg(f.stem):
            k,y=r[0].split('/')
            assert k not in leads and len(u)==1
            leads[k]=dict(id='B'+k,accession=k,year=y,title=r[2],author=r[3],subject=r[4],commodity=r[5],
                location=r[-1],note=LEADS[k],file=f.name,locator='HTML tr '+str(n),source=url(f.name),catalogue=u[0],
                row_sha256=sha(json.dumps(r,ensure_ascii=False).encode()))
    assert leads.keys()==LEADS.keys()
    return [leads[k]for k in LEADS]

DOI='https://doi.org/10.1016/j.geothermics.2026.103637'
def ident(r):return (*r[:2],r[2].lower().replace('_','-'))
def chemistry():
    import openpyxl as xl
    from openpyxl.utils import get_column_letter as column
    book=xl.load_workbook(D/'c2.xlsx',data_only=True,read_only=True)
    try:
        th,br,ra,norm,raw,sig,lod=[list(v.values)for v in list(book)[2:]]
        assert book.sheetnames[2:]==['Table. S'+str(i)for i in range(3,7)]+['Table. S6 (cont '+str(i)+')'for i in range(1,4)]
    finally:book.close()
    assert len(th)==329 and len(br)==82 and len(ra)==71
    assert all(len(q)==187 and q[3][:42]==norm[3]for q in (norm,raw,sig,lod))
    assert all(r[2]=='Melt Inclusion' for r in norm[184:])
    spectra=[];cells=[]
    def lookup(v):
        indices=defaultdict(list)
        for n,r in enumerate(v[4:],5):indices[ident(r)].append(n)
        return {k:a[0]for k,a in indices.items()if len(a)==1}
    S=lookup(sig);L=lookup(lod)
    for n,r in enumerate(norm[4:184],5):
        k=ident(r)
        a=raw[n-1]
        assert r[:3]==a[:3]and r[2]!='Melt Inclusion'
        assert math.isclose(a[-1],a[5]/a[-3],rel_tol=1e-12)
        mismatch=positive=0
        for j,iso in enumerate(norm[3][3:],3):
            v,reported=r[j],a[j]
            assert isinstance(reported,(float,int))and reported>=0
            assert v==''or v>0
            calc=reported*a[-1]
            issue='Detection differs'if (v=='')!=(reported==0)else (
                'Factor mismatch'if v!=''and not math.isclose(v,calc,rel_tol=1e-10,abs_tol=1e-8)else '')
            mismatch+=bool(issue)
            positive+=v!=''
            cells.append(dict(id='A'+str(n),cell=column(j+1)+str(n),channel=iso,normalized_ppm=v,
                pysills_ppm=reported,replayed_ppm=calc if reported else '',review=issue,
                sigma_cell=column(j+1)+str(S[k])if k in S else '',
                sigma_ppm=present(sig[S[k]-1][j])if k in S else '',
                limit_cell=column(j+1)+str(L[k])if k in L else '',
                limit_ppm=present(lod[L[k]-1][j])if k in L else ''))
        spectra.append(dict(id='A'+str(n),sheet='Table. S6',row=n,code=r[0],filename=r[1],kind=r[2],
            cation_sum=a[-3],factor=a[-1],positive=positive,mismatches=mismatch,sigma_row=S.get(k,''),limit_row=L.get(k,''),
            scope='Solid only'if r[2]=='S-only'else 'Fluid',file='c2.xlsx',source=url('c2.xlsx'),article=DOI))
    thermal=[]
    for number,tab in enumerate((th,br,ra),3):
        for n,r in enumerate(tab[2:],3):
            r=list(map(present,r))
            assert not any(r[18:])
            value=quality=choice=review=''
            if number==5:
                quality=r[15]
                if quality=='+'and r[10]!='' and r[10]<1.02:review='Raman omitted'
                if r[14]!='':value=r[14];choice='Freezing'
                elif not review and r[13]!='':value=r[13];choice='Raman'
            if number==4:value=r[4];choice='Brine calculation'
            if number in (3,4) and r[:2]==[1718,1] and r[2]in (323,328) and r[3]=='S-brine':
                review='S3 and S4 differ'
            thermal.append(dict(id='T'+str(number)+'-'+str(n),sheet='Table. S'+str(number),row=n,depth=r[0],
                sample=r[1]if number==5 else '',grain=r[2]if number==5 else r[1],fi=r[3]if number==5 else '',
                code=r[4]if number==5 else '',kind=r[16]if number==5 else r[3],Th_C=r[5]if number==5 else r[2],
                observation=r[17]if number==5 else r[4]if number==3 else '',fia=r[5]if number==3 else '',
                range_cell=r[6]if number==3 else '',salinity_wt_pct_NaCl_eq=value,basis=choice,quality=quality,review=review,
                **dict(zip(('initial','final','i3425','i3260','ratio','molality','g_per_kg_solvent','raman','freezing'),
                           r[6:15]if number==5 else ['']*9)),file='c2.xlsx',source=url('c2.xlsx')))
    return spectra,cells,thermal

def literature():
    from gravel import pages
    reports={k:list(pages(D/k))for k in ('byron.pdf','ice23.pdf','ice25.pdf')}
    def evidence(f,n,loc):
        return dict(file=f,locator=loc,source=url(f)+'#page='+str(n),page_sha256=sha(reports[f][n-1].encode()))
    growth=[]
    for n,(p,fig,sample,earlier,later,relation,limit)in enumerate([
        (48,'13A','ASK57-11','Plagioclase','Chlorite','Replacement','Separate from albite replacement.'),
        (48,'13A','ASK57-11','Albite','Epidote','Partial replacement','No relative age between the two replacements.'),
        (48,'13B','ASK57-11','Epidote + quartz + K-feldspar','','Cavity fill','Association only.'),
        (61,'26A','ASK86-012','Vesicle chlorite, zeolites and epidote','Zeolite vein','Crosscut','Zeolites occur in both settings.'),
        (62,'27C','ASK86-12','Epidote and quartz in vesicle','Calcite vein','Crosscut','Retain the caption spelling of the sample.'),
        (62,'27E–F','ASK86-12','Chlorite and quartz','K-feldspar and albite','Caption interpretation','Intergrowth gives no internal order to the feldspars.')
    ],1):
        growth.append(dict(id='G'+str(n),setting='Hoffell · well samples',sample=sample,earlier=earlier,later=later,
          relation=relation,note=limit,**evidence('byron.pdf',p,'Pilicita Masabanda 2021 · p. '+str(p-2)+' · Fig. '+fig)))
    stages=['V1 + B1 and decrepitated melt inclusions','B2 and L1','L2 and L3','L4']
    for n,later in enumerate(stages[1:]):
        growth.append(dict(id='P'+str(n+1),setting='Hoffell · granite',sample='Quartz · assemblage sequence',
            earlier=stages[n],later=later,relation='Late group '+str(n+1),
            note='Growth-zone boundary to fractures. Source grouping only. No translation to 2026 S6 analysis IDs.',
            **evidence('ice25.pdf',76,'Pilicita & Bali 2025 · p. 60 · early and late inclusions')))
    populations=[]
    for n,(depth,kind,temp,salinity,basis,how)in enumerate([
        ('Feed · 3000–3200','Liquid endmember','~300','12','wt% NaCl eq','Freezing and Raman'),
        ('Feed · 3000–3200','Vapour minimum','~300','2.1','% as printed','Freezing and Raman'),
        ('Core 3 · 3650','Earlier liquid','~340','12','wt% NaCl eq','Freezing and Raman'),
        ('Core 3 · 3650','Second generation','~300','25–30','wt% FeCl₂ eq','Freezing and Raman'),
        ('Core 3 · 3650','Vapour minimum','','3.8','% as printed','Freezing and Raman'),
        ('Core 10 · 4300','Brine','430–460','52 ± 5','wt% NaCl eq','Homogenization mostly by halite dissolution'),
        ('Core 10 · 4300','Vapour minimum','','5.3','% as printed','Freezing and Raman')
    ],1):
        populations.append(dict(id='D'+str(n),setting='Reykjanes · IDDP-2',group=depth+' m',host='Quartz',kind=kind,Th_C=temp,
           value=salinity,units=basis,method=how,note='Wetting films compromise the vapour estimate.'if 'minimum'in kind else
           'Temperature and salinity at group scale. No same-inclusion pairing.',
           **evidence('ice23.pdf',26,'Hüne et al. 2023 · p. 14 · results')))
    for name,value in [('Pb',3900),('Zn',56000)]:
        populations.append(dict(id=name,setting='Geitafell · Hoffell',group='Early B1',host='Quartz',kind=name+' mean',Th_C='',
            value=value,units='ppm',method='LA-ICP-MS',note='2025 group mean. Do not pool with the later workbook.',
            **evidence('ice25.pdf',76,'Pilicita & Bali 2025 · p. 60 · two fluids')))
    return growth,populations

def sources():
    files=dict.fromkeys('ice.html ice.gml ice.json format.xml cap.xml terms.html services.html n.html namur.js namur.json n0.json'.split(),
        'Vegagerðin · Námuskrá · 27 Dec 2026 · CC BY 4.0')
    for glob in ('hole*.json','nids*.json','pids*.json','quarry*.json','pit*.json'):
        files.update({f.name:files['ice.html'] for f in sorted(D.glob(glob))})
    files.update(dict.fromkeys(['coast1.xml','coast.zip','areas.zip'],'Náttúrufræðistofnun · IS 50V · 27 Dec 2026'))
    files.update({'steel.pdf':'Mannvit 2022 · 7009341-000-GRP-0002','pu.pdf':'NÍ-98018 · Hekla licence context',
        'sib.pdf':'Redina et al. 2019 · repository copy','ice23.pdf':'Hüne et al. 2023 · p. 14',
        'ice25.pdf':'Pilicita & Bali 2025 · p. 60','byron.pdf':'Pilicita Masabanda 2021 · Figs. 13, 26, 27',
        'c2.xlsx':'Pilicita et al. · '+DOI+' · mmc2'})
    files.update({r['file']:'Russian geological reports index · title and accession only'for r in archive()})
    for f,note in files.items():
        yield dict(file=f,path='nemunas65/'+f,bytes=len(read(f)),sha256=sha(read(f)),accessed=meta(f,'time'),note=note,source=url(f))

NAMES='quarries holes reports archive spectra cells thermal growth populations sources'.split()
JAPAN='readings growth chain sources'.split()
def datasets():
    from kalba import stringify
    q=catalogue()
    a,c,t=chemistry()
    g,p=literature()
    return {k:stringify(rows)for k,rows in zip(NAMES,(q,holes(q),reports(q),archive(),a,c,t,g,p,sources()),strict=True)}
def compact(d):
    from sary import tab
    skip={'municipality_uuid','coast_uuid','HEITI','file','page_sha256','row_sha256','article'}
    data={k:[{c:x for c,x in r.items()if x and c not in skip and not (c=='source'and k in ('thermal','spectra'))}for r in rows]
          for k,rows in d.items()if k not in ('cells','sources')}
    by={v['id']:v for v in data['spectra']}
    data['channels']=[r['channel']for r in d['cells'][:39]]
    for v in d['cells']:
        by[v['id']].setdefault('values',[]).append([v[k]for k in ('cell','normalized_ppm','pysills_ppm','review','sigma_ppm','limit_ppm')])
    for k in JAPAN[:-1]:
        data['j'+k]=[{c:x for c,x in v.items()if not c.endswith('sha256')}|{'id':v.get('id','J'+v.get('step',''))}
                      for v in tab('Nishiyama-'+k)]
    return data
def build(table):
    d=datasets()
    for k,v in d.items():table('Vugg-Namur-'+k+'.csv',v)
    return compact(d)
