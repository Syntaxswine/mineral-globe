"""Rebuild the King Edward Cove and Los Pelambres readers. See Vugg-Cove.md."""
from pathlib import Path
from decimal import Decimal
import csv,io,json,re,sys,collections
from disc import root,ref,sha
from pyproj import Geod,Transformer

cache=Path('atlas36/ross62')
read=lambda k:ref('Cove-'+k)
norm=lambda s:' '.join(s.split())
metric=Geod(ellps='WGS84')
distance=lambda t,u:metric.inv(float(t['lon']),float(t['lat']),float(u['lon']),float(u['lat']))[2]
def put(name,b):
    f=root/('Vugg-Cove'+name)
    if '--write' in sys.argv:f.write_bytes(b)
    assert f.read_bytes()==b,f

def table(name,rows):
    f=io.StringIO()
    w=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
    put('-'+name+'.csv',f.getvalue().encode())

papers={'app':[ *range(207,230)],'eia':[12,17,57,58,59,60,61,62,63,85,86,87,88,103,109,110,111,112,113,114,150],
        'gs':[27,28],'jp':[8],'jp2':[8],'us':[15,50],'us2':[62],'us3':[195],
        'area':[1,8,19,20],'fia':[1,2,3,4]}
def originals():
    import fitz
    from lxml import html
    files=[]
    paths=['lat22.zip','chile/cl-13300.json','ne-units.zip']
    for name in [k+'.pdf' for k in papers]+['nora.html','living.html','jcu.html','bas.zip']+paths:
        if name in paths:
            b=Path(name).read_bytes()
            r=next(q for q in ref('regional-sources')if q['file']==name)
            assert sha(b)==r['sha256']
            url=r['input_or_query']
        else:
            b=(cache/name).read_bytes()
            url=(cache/(name+'.url')).read_text('utf8').strip()
        files.append(dict(key=name,url=url,bytes=len(b),sha256=sha(b)))
    table('sources',files)
    for file,terms in [('nora',['1996','40 equivalent','175','330','2–21','BF02280793']),
                       ('living',['Assemblage','40 equivalent','175','330']),
                       ('jcu',['2006','195-198','Pelambres'])]:
        b=(cache/(file+'.html')).read_bytes()
        s=norm(html.fromstring(b.decode()).text_content())
        assert all(v in s for v in terms),(file,[v for v in terms if v not in s])
    pages=[]
    result={}
    for k,nums in papers.items():
        with fitz.open(cache/(k+'.pdf'))as doc:
            for j in nums:
                p=doc[j-1]
                s=norm(p.get_text())
                result[k,j]=s
                pages.append(dict(key=k+str(j),file=k+'.pdf',page=j,text_sha256=sha(s.encode())))
            if k=='area':extract_ages(doc)
    table('pages',pages)
    photos=[]
    for j in (85,86,87,88,110,111,112,113,114):
        for y,x in re.findall(r'54°\s*(1[67]\.\d{3}) S,\s*36°(29\.\d{3}|30\.\d{3}) W',result['eia',j]):
            i=len(photos)
            q=('Q1'if i<5 else 'Q3'if i<8 else 'Q5b'if i<12 else 'Q6'if i<17 else 'View')
            photos.append(dict(key=('V'+str(i-16))if i>=17 else 'P'+str(i+1),group=q,page=j,s_min=y,w_min=x))
    assert len(photos)==25
    table('printed',photos)
    assert 'previous extraction' in result['app',210] and 'extraction has previously' in result['app',214]
    assert '3,500T' in result['gs',27] and 'Joe Corner' in result['gs',27]
    assert 'JGM-A-1' in result['us3',195] and '海外1965' in result['jp',8]
    assert 'Okumi' in result['us',50] and 'Iso' in result['us2',62]
    assert all(s in result['app',212] for s in ['936kg','596kg','342kg','37%'])
    assert '1595 m3 / 3509 tonnes' in result['eia',57] and '2603 m3 / 5727 tonnes' in result['eia',57]
    values=re.search(r'Th\(ºC\) (.*?) Salinity \(wt.%NaCl eq.\) (.*?) Table 1:',result['fia',3])
    table('fia',[dict(key='F'+str(i),number=i,kind='Brine'if i<6 else 'Vapour',
        Th_C=t,salinity_wt_NaCl_eq=v)for i,(t,v)in enumerate(zip(*(a.split()for a in values.groups()),strict=True),1)])
    # Direct inspection of both provider layers, including identical geometry.
    import facilities
    lac=[]
    for fid,p,r in facilities.layer('lat22.zip'):
        if r['Position']not in (481,504):continue
        assert p.x==r['DD_Lon']==-70.833 and p.y==r['DD_Lat']==-31.6
        lac.append(dict(key='LAC-'+str(int(r['Position'])),fid=fid,name=norm(r['Op_Name']),material=r['Commodity'],
          lon=p.x,lat=p.y,raw_lon=norm(r['DMS_Lon']),raw_lat=norm(r['DMS_Lat']),year=int(r['Year'])))
    table('latin',lac)
    src,=[r for r in json.loads(Path(paths[1]).read_bytes())['features']if r['attributes']['OBJECTID']==34979]
    t=src['attributes']
    assert t['id_instalacion']=='420400003' and t['datum_instalacion']=='PSAD-56' and t['huso_instalacion']==19
    assert t['utm_este_instalacion']==360000 and t['utm_norte_instalacion']==6490500
    assert t['transformacion_gis']=='PSAD_1956_To_WGS_1984_16'
    assert distance(dict(lon=src['geometry']['x'],lat=src['geometry']['y']),position(360000,6490500))<.01

def extract_ages(doc):
    rows=[]
    for j in (19,20):
        w=doc[j-1].get_text('words')
        if j==19:
            ys=[t[1]for t in w if 137<t[0]<162 and re.fullmatch(r'6,\d{3},\d{3}',t[4])]
            bands=zip([114]+[y+3 for y in ys[:-1]],[y+3 for y in ys])
        else:
            ys=[t[1]for t in w if 370<t[0]<378 and re.fullmatch(r'1[01]\.\d\d',t[4])]
            bands=zip([y-2 for y in ys],[y-2 for y in ys[1:]]+[467])
        for n,(low,high)in enumerate(bands,1):
            line=[t for t in w if low<t[1]<high]
            def col(x0,x1):return ' '.join(t[4]for t in line if x0<t[0]<x1)
            if j==19:
                raw=col(0,134)
                # The lab superscript follows a short sample name or a final depth.
                foot=re.fullmatch(r'(.+?)([12])( \((?:DDH|DAM|MAM).+\))?',raw)
                lab=foot[2]
                name=foot[1]+(foot[3]or'')
                north,east=col(134,202),col(203,250)
                suite,locality,unit=col(250,345),col(345,409),col(409,493)
                dt=col(493,600)
                re_total=re187=os187=''
            else:
                raw,coords=col(0,121).rsplit(' ',1)
                lab,name=raw[-1],raw[:-1]
                north,east=coords[1:-1].split('/')
                suite=['T4','T4','T4','B','T4','A','B','T4'][n-1]
                locality=col(121,199)
                unit='Los Pelambres'if n in (1,2,3,8)else 'Frontera transition' if n==7 else 'Frontera'
                re_total,re187,os187,dt=col(199,251),col(251,304),col(304,361),col(361,422)
            age,err=map(str.strip,dt.split('±'))
            assert lab in ('1','2','3') and float(err)>0
            rows.append(dict(key=('Zr'if j==19 else 'Mo')+str(n),page=j,row=n,sample=name,lab=lab,
              north=north.replace(',',''),east=east.replace(',',''),suite=suite,locality=locality,unit=unit,
              age_Ma=age,two_sigma_Ma=err,Re_ppm=re_total,Re187_ppm=re187,Os187_ppb=os187,
              text_sha256=sha(col(0,610).encode())))
    assert len(rows)==26
    table('ages',rows)

psad=Transformer.from_crs(24879,4248,always_xy=True)
shift=Transformer.from_pipeline('urn:ogc:def:coordinateOperation:EPSG::6972')
def position(x,y):
    a,b=psad.transform(float(x),float(y))
    lat,lon=shift.transform(b,a)
    return dict(lon=f'{lon:.8f}',lat=f'{lat:.8f}')

def cove(x,y):
    # Appendix 10, corrected Figure 2. Graticule 30" longitude, 10" latitude.
    return dict(lon=f'{-36.5+(x-601)/(120*288):.7f}',lat=f'{-54-17/60+(376-y)/(360*165):.7f}')

def survey():
    rows=[
    ('Q1','Track fan',210,'Alluvial fan','Scree, sand, gravel and cobbles','1st choice','Preferred',
     'Evidence of earlier removal at the west edge. Fine-grained metasediment inferred. The 2020 account gives no site number.'),
    ('Q2','Grytviken track',214,'Scree','Scree near bedrock','Excluded','Backup',
     'The visit describes previous extraction almost to bedrock and rejects further work. The later plan retains a small reserve option.'),
    ('Q3','Southwest slope',214,'Moraine','Sand, gravel and cobbles','Backup','Outside final pair',
     'Reinstated disturbance. A disturbed surface alone does not establish an earlier quarry.'),
    ('Q4','Wharf beach',218,'Beach','Sand with little gravel','Excluded','Outside final pair',
     'Hydrocarbons observed. The trial line runs along the beach and is distinct from the wharf foundation tests.'),
    ('Q5','Gull Lake dam',218,'Moraine','Brown sand with little gravel','Excluded','Outside final pair',
     'Three holes on the natural dam produced too little coarse material.'),
    ('Q5b','West end of dam',219,'Scree','Angular cobbles over sand and gravel','Backup','Outside final pair',
     'Tests at the accessible east end of the slope may be unrepresentative. One image position is far closer to Q3.'),
    ('Q6','Church moraine',222,'Moraine','Sand, gravel and cobbles','2nd choice','Outside final pair',
     'Wet ground prevented a third hole. This football pitch is at Grytviken, a separate locality from Prince Olav Harbour.'),
    ('Q7','Station hinterland',225,'Walkover','Material unknown','Excluded','Outside final pair',
     'Vegetated ground and former barracks reviewed on foot. No physical test or extraction established.')]
    # Approximate readings from the corrected sketch, not excavation centres.
    marks=[(535,170),(454,154),(96,374),(784,308),(169,508),(110,465),(234,174),(863,307)]
    photos=[]
    for r in read('printed'):
        lat=-(54+float(r['s_min'])/60)
        lon=-(36+float(r['w_min'])/60)
        photos.append(dict(**r,lon=f'{lon:.8f}',lat=f'{lat:.8f}'))
    out=[]
    for (key,name,page,terrain,material,visit,plan,note),(x,y)in zip(rows,marks,strict=True):
        group=[r for r in photos if r['group']==key]
        pos=cove(x,y)
        anchor=''
        if group:
            # Select a printed observation that minimizes the sum of geodesic distances.
            m=min(group,key=lambda q:sum(distance(q,t)for t in group))
            anchor=m['key']
            pos=dict(lon=m['lon'],lat=m['lat'])
        out.append(dict(key=key,code='GS',name=name,page=page,terrain=terrain,commodity=material,visit=visit,plan=plan,
           note=note,x=x,y=y,anchor=anchor,**pos,site='NIL-'+key if key in ('Q1','Q2')else ''))
    for t in photos:
        sites=[s for s in out if s['anchor']]
        q=min(sites,key=lambda s:distance(t,s))
        t['nearest']=q['key']
        t['distance_m']=f'{distance(t,q):.1f}'
    table('photos',photos)
    table('quarries',out)
    table('checks',controls(photos,out))
    return out

def controls(photos,out):
    # Figure 41. Stations 5 and 6 share one printed coordinate and one dot.
    dots=[(629,330),(296,186),(263,189),(138,91),(172,150),(172,150),(257,253),(273,399)]
    rows=[]
    for (x,y),q in zip(dots,photos[17:],strict=True):
        grid=dict(lon=-36.5+(x-462)/(120*220),lat=-54-17/60+(332-y)/(360*126))
        rows.append(dict(key=q['key'],figure='EIA 41',x=x,y=y,reference=q['key'],**grid,offset_m=f'{distance(grid,q):.2f}'))
    for (x,y),q in zip([(512,155),(412,145)],out[:2]):
        grid=dict(lon=-36.5+(x-549)/(120*272),lat=-54-17/60+(354-y)/(360*156))
        rows.append(dict(key=q['key'],figure='EIA 21',x=x,y=y,reference=q['anchor']or'Appendix 10 Fig. 2',
                         **grid,offset_m=f'{distance(grid,q):.2f}'))
    return rows

def shoreline():
    import pyogrio,shapely as sh
    rows=[]
    grid=Transformer.from_crs(4326,3031,always_xy=True)
    for f,sr in [(Path('ne-units.zip'),4326),(cache/'bas.zip',3031)]:
        path='/vsizip/'+f.resolve().as_posix()
        meta,_,geom,_=pyogrio.raw.read(path,columns=[])
        assert meta['crs']=='EPSG:'+str(sr)
        polys=sh.from_wkb(geom)
        centre=(-36.53,-54.27)
        if sr!=4326:centre=grid.transform(*centre)
        shape,=[v for v in polys if v.contains(sh.Point(centre))]
        for r in read('photos')+read('quarries'):
            xy=(float(r['lon']),float(r['lat']))
            if sr!=4326:xy=grid.transform(*xy)
            rows.append(dict(key=r['key'],file=f.name,inside=int(shape.contains(sh.Point(xy)))))
    table('coast',rows)

def second_pass():
    import subprocess
    from pyproj import Proj
    def layout(key,start,end):
        b=subprocess.check_output(['pdftotext','-q','-layout','-enc','UTF-8','-f',str(start),'-l',str(end),
                                   str(cache/(key+'.pdf')),'-'])
        return [norm(s) for s in b.decode().splitlines()]
    # Re-read rows in a different engine. Handle lab footnotes and short / long sample columns.
    a=layout('area',19,20)
    for t in read('ages'):
        tag=t['sample']
        north=f"{int(t['north']):,}"
        east=f"{int(t['east']):,}"
        age=t['age_Ma']+'±'+t['two_sigma_Ma']
        if t['page']=='19':
            matches=[s for s in a if north+' '+east in s]
            assert len(matches)==1 and age in matches[0].replace(' ',''),t
        else:
            matches=[s for s in a if tag+t['lab']+' ' in s]
            s,=matches
            assert north+'/'+east in a[a.index(s)+1] and age in s.replace(' ',''),s
            assert all(t[k].replace(' ','')in s.replace(' ','')for k in ('Re_ppm','Re187_ppm','Os187_ppb'))
    b=' '.join(layout('fia',3,3))
    for k in ('Th_C','salinity_wt_NaCl_eq'):
        assert ' '.join(q[k]for q in read('fia'))in b
    c=' '.join(layout('eia',85,114))
    for t in read('printed'):
        assert '54°'+t['s_min']+'S,36°'+t['w_min']+'W' in c.replace(' ','')
    for t in read('dates'):
        v=next(r for r in read('ages')if r['key']==t['key'])
        # Alternative numerical route via geocentric coordinates and the EPSG translation.
        lon,lat=Proj(proj='utm',zone=19,south=True,ellps='intl')(int(v['east']),int(v['north']),inverse=True)
        a1,b1,c1=Transformer.from_crs(4248,'+proj=geocent +ellps=intl +units=m +type=crs',
                                       always_xy=True).transform(lon,lat,0)
        x,y,_=Transformer.from_crs(4978,4979,always_xy=True).transform(a1-328,b1+340,c1-329)
        assert distance(t,dict(lon=x,lat=y))<.01
    print('Poppler checked ages and coordinate pairs, Re-Os entries, photo coordinates and FIA columns. Replayed PSAD56 conversion.')


def trials():
    records=[
     ('Q1',211,3,'2.3–2.5','35','All three gave similar results. Two samples of about 80 kg each.'),
     ('Q2',214,0,'','','Previous working. No trial pit.'),
     ('Q3',216,3,'2.5 / 2.2 / 2.0','35 / 20 / low','Rock or resistance at depth in the last two. Equal material from pits 1 and 2 combined for sampling.'),
     ('Q4',218,3,'','','Holes at 25 m spacing near low water. Little gravel. No samples.'),
     ('Q5',218,3,'2.3','Very low','About 30 m apart. No samples.'),
     ('Q5b',220,2,'2.5 / 2.0','25 / 20','Pit 1 is described as 2.5 m deep, but the last interval reaches 2.6 m.'),
     ('Q6',223,2,'~2 / ~2','30–35 / 25','A cut near the pitch and a test about 75 m north, near the church.'),
     ('Q7',225,0,'','','Walkover only.')]
    table('trials',[dict(key=k,page=n,pits=pits,depth_m=depth,over30_estimate_pct=yield_,reading=note)
                     for k,n,pits,depth,yield_,note in records])
    masses=[('Sieve','app',212,'kg',936,596,342,0),('Volume','eia',57,'m³',2603,1595,143,965),
            ('Tonnage','eia',57,'t',5727,3509,315,1903)]
    table('balance',[dict(key=k,file=f,page=p,unit=u,printed=total,first=a,second=b,third=c or '',
         summed=a+b+c,excess=a+b+c-total)for k,f,p,u,total,a,b,c in masses])

def crosscuts():
    # Order is local to the sample description. No joins to the unrelated FIA numbers.
    notes=[
     ('Mo1','Biotitized stock','T4','A','The T4 vein carries quartz and molybdenite. A later quartz-sulfide vein cuts it.'),
     ('Mo2','Biotitized stock','T4','','Chalcopyrite and molybdenite occupy the centre.'),
     ('Mo3','Biotitized stock','T4','','Quartz accompanies chalcopyrite, bornite and molybdenite.'),
     ('Mo4','T4 seam','B','','Quartz and molybdenite cut a T4 seam. Both cut altered andesite.'),
     ('Mo5','Porphyry B','T4','A','The T4 vein contains chalcopyrite and molybdenite. Thin A veins cut it.'),
     ('Mo6','Porphyry B and EB seams','A','','The quartz vein includes molybdenite and disseminated chalcopyrite.'),
     ('Mo7','Igneous breccia','B','','Molybdenite runs along the vein centre. The breccia contains andesite fragments.'),
     ('Mo8','Biotitized stock','T4','B and D','B and D veinlets cut the swarm. Their order relative to each other is unspecified.')]
    table('cuts',[dict(key=k,earlier=a,dated=b,later=c,note=s)for k,a,b,c,s in notes])
    tab=[
     ('L1','Earlier confined magmatic fluid','Grey quartz and quartz-tourmaline veins','~600','40','NaCl + CaCl₂ equivalent','Aqueous-carbonic. Aplite and pegmatite accompany the vein assemblage.'),
     ('L2','Later shallow veins','Vuggy veins and breccia cement','175–330','2–21','NaCl equivalent','Quartz, Fe-Mg carbonate and bladed barite. The authors infer boiling at 0.8–1.3 km.'),
     ('L3','Second brittle event','Hematitic fault fill','','','','No separate temperature or salinity reported in the abstract.')]
    table('living',[dict(key=k,stage=s,material=m,temperature_C=t,equiv_wt_pct=a,basis=b,reading=r)
                    for k,s,m,t,a,b,r in tab])
    refs=[
     ('H1','jp2',8,'Fig. 4 · item 1','Field programme in the Al Wajh gold district, 1963–65.'),
     ('H2','us',50,'References · Okumi','Three authors listed for the unpublished 1965 district report.'),
     ('H3','us2',62,'References · Okumi','Four authors including Iso. The open-file study has 216 pages.'),
     ('H4','us3',195,'A184 · Japanese Geological Mission','JGM-A-1. Five names including Kuwagata. The 1965 work was revised in 1967 by Hirayama. 216 pages and 151 illustrations.'),
     ('H5','jp',8,'p. 13 · item 5','GSJ reference 海外1965-1. Two parts on Al Wajh gold, with Hirayama among the credited authors.')]
    table('archive',[dict(key=k,file=f,page=p,locator=l,reading=r)for k,f,p,l,r in refs])
    # Two conspicuous unlabelled marks only. Pixel limits are a reading sensitivity, not statistical errors.
    checks=[]
    for k,x,y,label in [('Triangle',182,101,'Near 300 °C, lower salinity than the Table 1 brines'),
                        ('Cross',184,142,'Near 14 wt%, lower temperature than the Table 1 vapour groups')]:
        checks.append(dict(key=k,x=x,y=y,Th_C=f'{(x-28)*500/257:.1f}',salt_eq=f'{(193-y)*45/160:.1f}',limit=label))
    table('marks',checks)

def study():
    seen={}
    result=[]
    for r in read('ages'):
        k=r['key']
        xy=position(r['east'],r['north'])
        oid=seen.setdefault((r['east'],r['north']),k)
        result.append(dict(key=k,name=r['sample'],code='CL',commodity='Zircon'if k.startswith('Zr')else 'Molybdenite',
                           **xy,anchor=oid,site='NIL-'+k if oid==k else '',unit=r['unit']))
    table('dates',result)
    return result

def links(core):
    # Select by name within Chile. The two annual USGS commodity records share one coordinate.
    rr=[v for v in core if v[3]=='Chile'and 'pelambre'in v[2].lower()]
    years=read('latin')
    cl=next(v for v in ref('Chile-installations')if v['site']=='CLM-420400003')
    refpoint=position(cl['east'],cl['north'])
    assert distance(refpoint,dict(lon=cl['longitude'],lat=cl['latitude']))<.01
    for v in years:
        assert any(t[7]==v['key'] and t[4]==v['material'] and (t[0],t[1])==(float(v['lon']),float(v['lat'])) for t in rr)
    table('links',[dict(key=t[7],name=t[2],commodity=t[4],lon=t[0],lat=t[1])for t in rr])

def distances():
    pts=read('dates')
    cl=position(360000,6490500)
    wall=next(t for t in pts if t['key']=='Mo8')
    out=[]
    for r in read('links'):
        near=min(pts,key=lambda q:distance(q,r))
        out.append(dict(key=r['key'],to_install_m=f'{distance(cl,r):.2f}',to_wall_m=f'{distance(wall,r):.2f}',
                       nearest=near['key'],to_nearest_m=f'{distance(near,r):.2f}'))
    table('distances',out)
    assert len(out)==5 and sum(float(r['to_install_m'])>35000 for r in out)==2

def build(original=False,core=None):
    if original:originals()
    survey()
    trials()
    study()
    crosscuts()
    if original:
        shoreline()
        if core is None:
            import kian
            core=kian.core()
        links(core)
    distances()
    d={k:read(k)for k in 'sources pages photos checks quarries coast trials balance dates ages links distances latin cuts fia marks living archive'.split()}
    print({k:len(v)for k,v in d.items()})
    assert sum(int(v['pits'])for v in d['trials'])==16
    assert len(d['quarries'])==8 and len([t for t in d['quarries'] if t['site']])==2
    assert len(d['dates'])==26 and len([t for t in d['dates']if t['site']])==22
    assert len(d['photos'])==25 and d['photos'][10]['nearest']=='Q3'
    assert max(float(t['offset_m'])for t in d['checks'][:8])<5 and float(d['checks'][-1]['offset_m'])<5
    assert [q['key']for q in d['coast'] if q['file']=='bas.zip' and q['inside']=='0']==['V7']
    assert [q['excess']for q in d['balance']]==['2','100','0']
    assert len(d['fia'])==8 and d['fia'][4]['salinity_wt_NaCl_eq']=='39' and d['fia'][7]['Th_C']=='410'
    a,b=d['ages'][19:21]
    assert a['sample']==b['sample']=='MAM-17 (714)' and a['lab']!=b['lab']
    assert Decimal(a['age_Ma'])+Decimal(a['two_sigma_Ma'])<Decimal(b['age_Ma'])-Decimal(b['two_sigma_Ma'])
    assert d['dates'][-1]['anchor']=='Mo8' and len(d['pages'])==sum(map(len,papers.values()))
    put('.json',(json.dumps(d,ensure_ascii=False,separators=(',',':'))+'\n').encode())

def verify(data,rows,manifest,original):
    build(original,data['rows'])
    assert manifest['cove_audits']=={p.name:sha(p.read_bytes())for p in root.glob('Vugg-Cove*')if p.name=='Vugg-Cove.json' or (p.name.startswith('Vugg-Cove-') and p.suffix=='.csv')}
    assert all(t['key']in rows for t in read('links'))
    assert any(r['key']=='M59-24' and r['mods']=='1243'for r in ref('Shield-mods'))
    assert any(r['key']=='HJ-27' and r['dm']=='2613 3636'for r in ref('Hijaz-workings'))

if __name__=='__main__':
    assert '--write'not in sys.argv or '--sources'in sys.argv
    build('--sources'in sys.argv)
    if '--second'in sys.argv:second_pass()
