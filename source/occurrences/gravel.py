"""Audit two generations of Japan's C30 register. Positions are hypotheses."""
from pathlib import Path
from collections import defaultdict, Counter
from functools import lru_cache
import zipfile, hashlib
import naito
from sary import ROOT, tab, sha
D=Path(__file__).resolve().parent/'tsukumi64'
def url(f):return (D/(f+'.url')).read_text().strip()
HELD={968:('Bibai vs Hokuto',8231,2),979:('Nichinan, Miyazaki vs Tsukumi, Oita',596,90),
      980:('Hiroshima vs Kitakyushu, Fukuoka',0,80),981:('Ube vs Mine city',1497,74),
      982:('Yamaguchi vs Mine city',1680,72)}
REJECT={'ASI-'+str(n):v[0]for n,v in HELD.items()}

def grids(f):
    import numpy as np
    with zipfile.ZipFile(D/f)as z:
        s=z.read('C30-59L'+('-2K'if f=='origina.zip'else '')+'.txt').decode('cp932').splitlines()
    assert list(map(int,s[1].split()))==[9895,2698,3024,2698,0,0,1473]
    nodes={r[3:15]:list(map(int,r[15:31].split()))for r in s[2:2700]}
    lines={}
    i=2700
    while i<5724:
        head=s[i]
        count=int(head[-6:])
        end=i+1+(count+4)//5
        a=np.array([int(x)for r in s[i+1:end]for x in r.split()]).reshape(-1,2)
        assert len(a)==count and list(a[0])==nodes[head[3:15]] and list(a[-1])==nodes[head[15:27]]
        lines[head[3:9]+head[27:33]]=(i+1,a)
        i=end
    assert i==5724 and len(lines)==1349
    refs={}
    for i in range(5724,8422,2):
        r=s[i]
        n=int(r[27:35])
        assert n==int(r[37:47]) and int(r[-6:])==1 and s[i+1][12:].strip()=='0'
        k=s[i+1][:12]
        refs[n]=('cv_'+k[:6]+'-'+k[6:],i+1,*lines[k])
    return refs,s[8422:]

def edition(f):
    import numpy as np, pyogrio as ogr, shapely as sh
    from lxml import etree
    with zipfile.ZipFile(D/f)as z:
        t=etree.fromstring(z.read(z.namelist()[0]))
        fn=z.namelist()[3]
    meta,F,W,C=ogr.raw.read('/vsizip/'+(D/f).as_posix()+'/'+fn,encoding='cp932',return_fids=True)
    cv={next(iter(q.attrib.values())):np.fromstring(q.find('.//{*}posList').text,sep=' ').reshape(-1,2)[:,::-1]for q in t.findall('{*}Curve')}
    attrs=[]
    for i,(a,row,g)in enumerate(zip(t.findall('{*}GravelGatheringArea'),zip(*C),sh.from_wkb(W),strict=True)):
        key=a[0].attrib['{http://www.w3.org/1999/xlink}href'][1:]
        assert F[i]==i and next(iter(a.attrib.values()))=='fi_'+str(i+1)
        assert np.array_equal(cv[key],np.asarray(g.coords))
        assert list(row[:4])==[v.text for v in a[1:5]]
        attrs.append((key,*row))
    return cv,attrs

def facilities():
    import pyogrio as ogr
    m,f,g,c=ogr.raw.read('/vsizip/'+(D.parent/'asia22.zip').as_posix()+'/ASIA_DATA.shp',return_fids=True)
    for fid,cells in zip(f,zip(*c)):
        v=dict(zip(m['fields'],cells))
        if v['COUNTRY']=='Japan'and v['FAC_TYPE']=='Mine':
            yield dict(fid=int(fid),**v)

def control(rows):
    return naito.seq('/'.join(x for x in a if x)for a in sorted(rows))
@lru_cache(None)
def review():
    import numpy as np, shapely as sh
    from pyproj import Transformer,Geod
    tok,ds=grids('origin.zip')
    world,ds2=grids('origina.zip')
    t,T=edition('c30.zip')
    w,W=edition('c30a.zip')
    assert T==W and ds==ds2 and len(W)==1473
    groups=defaultdict(list)
    members=[]
    for i,((k,code,pref,no,area,date),r)in enumerate(zip(W,ds,strict=True),1):
        n=int(code)
        assert k==tok[n][0]==world[n][0]
        assert (n,pref,int(no),int(area))==(int(r[3:13]),r[16:18],int(r[18:21]),int(r[21:27]))
        raw=r[27:33]
        note={'01':'Ambiguous era · converted to 1984','02':'Ambiguous era · converted to 1927','99':'No survey date'}.get(raw[:2],'Showa')
        members.append(dict(id='F'+str(i),feature='fi_'+str(i),fid=i-1,ds_line=8422+i,record=r,code=code,curve=k,pref=pref,
            number=no,ares=area,raw_date=raw,date=date or '',issue=note))
        groups[n].append(i)
    assert len(groups)==1349
    # EPSG:15483, traditional axis order. Pin parameters even when a local grid is installed.
    tr=Transformer.from_pipeline('proj=pipeline step proj=unitconvert xy_in=deg xy_out=rad step proj=push v_3 step proj=cart ellps=bessel step proj=helmert x=-146.414 y=507.337 z=680.507 step inv proj=cart ellps=GRS80 step proj=pop v_3 step proj=unitconvert xy_in=rad xy_out=deg')
    geod=Geod(ellps='GRS80')
    def rep(a):
        line=sh.LineString(a)
        if not line.is_ring:return sh.line_interpolate_point(line,.5,normalized=True),''
        ring=sh.Polygon(a)
        return ring.representative_point(),round(abs(geod.geometry_area_perimeter(ring)[0])/100,4)
    pts=[]
    curves=[]
    vertices=[]
    for n,rows in sorted(groups.items()):
        k,sl,ll,a=tok[n]
        assert all(W[i-1]==W[rows[0]-1]for i in rows)
        assert np.array_equal(np.rint(t[k]*36000),a) and np.array_equal(np.rint(w[k]*36000),world[n][-1])
        _,code,pref,no,area,date=W[rows[0]-1]
        origin=np.array([(100+int(k[5:7]))*36000+int(k[8])*4500,int(k[3:5])*24000+int(k[7])*3000])
        delta=a-origin
        assert (delta>=0).all()and (delta<=[45000,30000]).all()
        candidate=np.column_stack(tr.transform(*((origin+delta/10)/36000).T))
        p,prior=rep(w[k])
        q,model=rep(candidate)
        pts.extend([p,q])
        for i,(pair,d,wd,xy)in enumerate(zip(a,delta,world[n][-1],candidate)):
            vertices.append(dict(code=code,curve=k,vertex=i+1,line=ll+1+i//5,slot=i%5+1,
                tokyo_x=pair[0],tokyo_y=pair[1],dx=d[0],dy=d[1],jgd_x=wd[0],jgd_y=wd[1],
                candidate_lon='%.8f'%xy[0],candidate_lat='%.8f'%xy[1]))
        curves.append(dict(id='G'+code,code=code,curve=k,mesh=k[3:9],feature=' | '.join('fi_'+str(i)for i in rows),
            s_line=sl,l_line=ll,vertices=len(a),pref=pref,region=naito.PREF[int(pref)-1],number=no,
            ares=''if area=='999999'else area,original_a=prior,model_a=model,
            within='yes'if (delta<=[4500,3000]).all()else 'no',original_lon='%.7f'%p.x,original_lat='%.7f'%p.y,
            lon='%.7f'%q.x,lat='%.7f'%q.y,shift_m=round(naito.gap((p.x,p.y),(q.x,q.y)),1)))
    asi=list(facilities())
    hits=naito.districts([dict(lon=p.x,lat=p.y)for p in pts]+[dict(lon=r['DDLONG'],lat=r['DDLAT'])for r in asi])
    for i,r in enumerate(curves):
        raw,new=hits[2*i],hits[2*i+1]
        def test(v):return 'no hit'if not v else 'match'if len(v)==1 and v[0][-1][:2]==r['pref']else 'conflict'
        ok=test(new)=='match'and r['model_a']!=''and r['code']not in ('1188','1212')
        r.update(before=test(raw),original_hit=control(raw),after=test(new),candidate_hit=control(new),
            district=''.join(new[0][1:-1])if len(new)==1 else '',site='JGR-'+r['code']if ok else '',
            decision='Provisional'if ok else 'Open line'if not r['model_a']else 'Shared outline'if r['code']in ('1188','1212')else 'No district hit')
    return curves,members,vertices,[(v,hits[i+len(pts)])for i,v in enumerate(asi)]

def register(put,links,table):
    for f in ('c30a.zip','origin.zip','c30.zip','origina.zip'):links['tsukumi64/'+f]=url(f)
    for r in review()[0]:
        if r['site']:
            put(r['site'],'JGR',float(r['lon']),float(r['lat']),'Japan',r['region'],
                'Registered gravel area '+r['code']+' · '+r['district'],'Provisional · historical register','Gravel','',
                'MLIT · C30 · reconstructed',url('gravel.html'),r['curve'],file='tsukumi64/origin.zip',
                locator='C30-59L.txt L '+str(r['l_line'])+' · S '+str(r['s_line'])+' · '+r['feature'],locality=r['district'],
                position='Provisional point. Tokyo mesh offsets divided by ten. Modern prefecture check only. No excavation confirmed.')
def positions(controls):
    from lxml.html import fromstring
    from naito import b,seq
    tr=fromstring(b('lime.html').decode()).xpath('//tr')
    cat={int(r['original']):r for r in tab('Naito-catalogue')}
    leads={972:('Closer to Isa than Shigeyasu. Retain only a municipal reference.',1554,73),
           995:('Aki ward vs the Shobara district symbol. Need operator evidence for the individual mine.',12113,0)}
    for v,hits in controls:
        n=int(v['POSITION'])
        note,key,idx=HELD.get(n,leads.get(n,('',0,0)))
        r=cat.get(key,{})
        row=' '.join(tr[idx-1].text_content().split())if idx else ''
        yield dict(id='ASI-'+str(n),name=v['FAC_NAME'],decision='Withheld'if n in HELD else 'Review'if note else 'Screen only',
            locator='ASIA_DATA.shp · FID '+str(v['fid'])+' · position '+str(n),year=int(v['YEAR']),
            company=v['OP_COMP'],material=v['COMMODITY'],where=v['LOCATION'],precision=v['PRECISION'],
            lon=v['DDLONG'],lat=v['DDLAT'],dms=v['DMSLONG']+' / '+v['DMSLAT'],hit=control(hits),
            directory=idx or '',name_jp=' '.join(tr[idx-1].xpath('./td')[1].text_content().split())if idx else '',
            row_sha256=sha(row.encode())if row else '',comparison=r.get('id',''),
            separation_m=round(naito.gap((v['DDLONG'],v['DDLAT']),(float(r['lon']),float(r['lat']))),1)if key else '',
            note=note,source='https://pubs.usgs.gov/of/2010/1254/ASIA_DD/asia_shape.zip')

def pages(f):
    import pypdfium2 as pdf
    with pdf.PdfDocument(str(D/f))as doc:
        for pg in doc:
            txt=pg.get_textpage()
            yield ' '.join(txt.get_text_bounded().split())
            txt.close()
            pg.close()

def takatori(p):
    import re
    cols='Li Al Cr Mn Ni Cu Zn Rb Sr Cs Ba Nd W Pb'.split()
    for t,header,labels in [(1,'Pb Stage-1',cols),(2,'Sr (ng)c) Stage-1',['δ7Li','87Sr/86Sr','Initial 87Sr/86Sr','Recovered Li','Recovered Sr'])]:
        text=p[t+2]
        cells=text.split(header)[1].split('Table 1.')[0].split(' JB-2')[0]
        # PDF's private dash and em dash are fused in three runs of two empty cells.
        cells=re.sub('[\uf8e7—]',' — ',cells).replace('–','-')
        stage=1
        a=cells.split()
        while a:
            name=a.pop(0)
            if name.startswith('Stage-'):
                stage=int(name[-1])
                continue
            assert re.fullmatch('M[0-9]+',name)
            for i,label in enumerate(labels):
                s=a.pop(0)
                if s!='—':float(s)
                kind='Crush leach'if t==1 else ['Li isotope','Sr isotope','Calculated','Recovery','Recovery'][i]
                units='µg/g quartz'if t==1 else ['‰ L-SVEC','ratio','ratio','ng','ng'][i]
                method='Quadrupole ICP-MS'if t==1 else ['MC-ICP-MS','TIMS','68.7 Ma correction','Li separation','Sr separation'][i]
                yield dict(id=name+'-'+str(t)+'-'+str(i+1),sample=name,stage=stage,measure=label,value=s,
                    status='Dash in table'if s=='—'else 'Calculated'if kind=='Calculated'else 'Reported',
                    units=units,kind=kind,method=method,host='Quartz',locality='Takatori · No. 7 vein',
                    site='GSJ-5206',file='gas.pdf',locator='p. '+str(311+t)+' · Table '+str(t)+' · '+name+' · '+label,
                    sha256=sha(text.encode()),source=url('gas.pdf')+'#page='+str(t+3))

def fluids(h,b):
    for i,(stage,host,vein,value,qual)in enumerate([
        ('Early','Adularia','Bonanza margin · ore >40 g/t Au','Several tens','Approximate maximum in some inclusions'),
        ('Early','Adularia','Deep low-grade margin · ore <4 g/t Au','Undetected','Detection limit unspecified'),
        ('Later','Quartz','Crosscutting quartz in rich vein','<0.8','Upper bound'),
        ('Later','Quartz','Rich vein · solid grains','0.04','Mean in the host crystal')],1):
        yield dict(id='H'+str(i),locality='Hishikari',site='GSJ-10450',scope=vein,stage=stage,host=host,
            material='Solid'if i==4 else 'Inclusions',measure='Au',value=value,units='µg/g',qualifier=qual+('. Host sodium and possible leakage preclude accurate quantification.'if i<3 else ''),
            method='LA-ICP-MS · preliminary abstract',file='gs.pdf',locator='A920 · left column · paragraphs 3–4',
            source=url('gs.pdf'),sha256=sha(h[0].encode()))
    for i,(stage,phase,gas,th,salt)in enumerate([
        ('Primary','VL','CO₂ + CH₄ + H₂S ± N₂ ± H₂','340–350','9.2–10.5'),
        ('Primary','VLC','CO₂','340–350',''),
        ('Pseudosecondary','VL','CO₂ + CH₄','205–245','5–6.5')],13):
        for j,(analyte,value,unit,method,limit)in enumerate([
            ('Gas',gas,'','Raman','Identified constituents only'),
            ('Homogenization',th,'°C','Microthermometry','Range, no trapping-temperature correction'),
            ('Salinity',salt or 'Undetermined','wt% NaCl equivalent','Cryometry','Equivalent concentration only')],1):
            yield dict(id='B'+str(i)+'-'+str(j),locality='Bukuka',site='',scope='Buk-4 · '+phase,stage=stage,
                host='Quartz',material='Inclusions',measure=analyte,value=value,units=unit,qualifier=limit,
                method=method,file='tpu.pdf',locator='p. 96 · table · Buk-4 · row '+str(i),
                source=url('tpu.pdf')+'#page=7',sha256=sha(b[6].encode()))

def growth(p,h,b):
    for i,(early,late,obs)in enumerate([
        ('1 · Wolframite, topaz, muscovite','2 · Sulfides','Quartz persists across all four stages. Fluorite spans 1 and 2.'),
        ('2 · Sulfides with fluorite','3 · Cassiterite','Pyrite and chalcopyrite share a stage. No pairwise sequence within that assemblage.'),
        ('3 · Cassiterite','4 · Rhodochrosite, calcite and clay','The stage division alone cannot establish mineral order within stage 4.'),
        ('Drusy quartz in stage 4','Clay coating','Text describes the covering relationship on euhedral crystals.')],1):
        yield dict(id='T'+str(i),locality='Takatori',scope='No. 7 vein',site='GSJ-5206',kind='Stage order'if i<4 else 'Coating',
            early=early,late=late,note=obs,locator='p. 310 final paragraph and p. 311 Fig. 2B'if i<4 else 'p. 311 · Samples · top right',
            file='gas.pdf',source=url('gas.pdf')+'#page=3',sha256=sha(p[2].encode()))
    yield dict(id='H',locality='Hishikari',scope='High-grade vein',site='GSJ-10450',kind='Crosscutting',
        early='Adularia and fine quartz at margin',late='Euhedral quartz',note='Do not transfer this cut to the low-grade vein.',
        locator='A920 · left column · paragraph 2',file='gs.pdf',source=url('gs.pdf'),sha256=sha(h[0].encode()))
    yield dict(id='B',locality='Bukuka',scope='Buk-4',site='',kind='Association only',
        early='',late='',note='Quartz veins with bismuthinite, pyrite and wolframite. Association IV does not identify pit 18 or order the minerals.',
        locator='p. 94 · association IV',file='tpu.pdf',source=url('tpu.pdf')+'#page=5',sha256=sha(b[4].encode()))

def copies(p):
    path=Path('literature/kukulbey/redina19.pdf')
    for i,(x,y)in enumerate(zip(p,pages(path.resolve()),strict=True),1):
        assert x==y
        yield dict(page=i,printed=89+i,characters=len(x),text_sha256=sha(x.encode()),original='redina19.pdf',alternate='tpu.pdf',
            comparison='Same normalized page text',source=url('tpu.pdf')+'#page='+str(i))

def sources():
    files={'gravel.html':'MLIT · C30 metadata and scope','paper.html':'MLIT · C30 original format',
           'terms.html':'MLIT · reuse conditions','olddata.html':'MLIT · original coordinate encoding',
           'mesh.pdf':'Statistics Bureau of Japan · second mesh','epsg.html':'EPSG 15483 · Tokyo to JGD2000',
           'origin.zip':'MLIT · C30-59L · Tokyo · text and field guide',
           'origina.zip':'MLIT · C30-59L · world · text and field guide',
           'c30.zip':'MLIT · Tokyo · GML and SHP','c30a.zip':'MLIT · world · GML and SHP',
           'c30.pdf':'MLIT · C30 specification','m8231center.png':'GSJ · Garo map tile',
           'm596center.png':'GSJ · Todaka map tile','sheet.pdf':'GSJ · Usuki · 1968 explanation',
           'htkh.html':'HTK · Garo chronology','gt.pdf':'HTK · development account',
           'quarry.pdf':'Todaka · Shigen-to-Sozai 122 · 2006 · pp. 624 ff.',
           'chrono.html':'Todaka · operator chronology','mine.html':'Todaka · production sections',
           'gas.pdf':'Masukawa, Nishio and Hayashi · Geochemical Journal 47 · 2013',
           'gs.pdf':'Murakami, Guillong and Heinrich · Goldschmidt 2009 · A920',
           'tpu.pdf':'Redina et al. 2019 · TPU journal copy'}
    for f,note in files.items():
        z=D/f
        yield dict(file=f,path='tsukumi64/'+f,bytes=z.stat().st_size,sha256=sha(z.read_bytes()),
            accessed=(D/(f+'.time')).read_text().strip(),note=note,source=url(f))
    for r in tab('Naito-sources'):
        if r['file']in ('lime.html','N03.zip','073_2017_DATA.zip','gsj596.json','gsj8231.json'):yield r
    for r in tab('regional-sources'):
        if r['file']in ('asia22.zip','literature/kukulbey/redina19.pdf','literature/kukulbey/ontoev64.pdf'):
            yield dict(file=Path(r['file']).name,path=r['file'],bytes=r['bytes'],sha256=r['sha256'],
                accessed='',note='Regional archive',source=r['input_or_query'])

NAMES='curves members vertices positions takatori fluids growth copies sources'.split()
def datasets():
    from kalba import stringify
    c,m,v,a=review()
    t,h,b=[list(pages(f))for f in ('gas.pdf','gs.pdf','tpu.pdf')]
    return {k:stringify(rows)for k,rows in dict(curves=c,members=m,vertices=v,positions=positions(a),
        takatori=takatori(t),fluids=fluids(h,b),growth=growth(t,h,b),copies=copies(b),sources=sources()).items()}
def compact(d):
    data={k:[{c:x for c,x in r.items()if x and not c.endswith('sha256')}for r in rows]
          for k,rows in d.items()if k not in ('vertices','copies','sources')}
    coords=defaultdict(list)
    for v in d['vertices']:coords[v['code']].append([int(v['dx']),int(v['dy'])])
    for r in data['curves']:r['trace']=coords[r['code']]
    return data
def build(table):
    d=datasets()
    assert list(d)==NAMES
    for k,v in d.items():table('Vugg-Gravel-'+k+'.csv',v)
    return compact(d)
