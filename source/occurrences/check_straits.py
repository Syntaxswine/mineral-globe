"""Public replay with Python 3.10+. --sources uses pinned originals in portal80.
--write regenerates the reviewed study. Mine geometry is built by singapore.py.
"""
from pathlib import Path
from decimal import Decimal
from hashlib import sha256
from collections import Counter
import sys,csv,json,re,io,math
from singapore import ROOT,D,sha,url,page
PREFIX='Vugg-Straits'
def clean(t):return ' '.join(t.replace('\ufffe','').split())
def digest(s):return sha256(s.encode('utf8')).hexdigest()
def write(path,b):
    path=ROOT/path
    if '--write'in sys.argv:path.write_bytes(b)
    assert path.read_bytes()==b,path
def table(file,rows):
    f=io.StringIO(newline='')
    w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
    write(file,f.getvalue().encode('utf-8-sig'))
def read(file):
    with (ROOT/file).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def rows(k):return read(PREFIX+'-'+k+'.csv')
def sheet(k,out):table(PREFIX+'-'+k+'.csv',out)

# Each reported field is transcribed in the order on the page, retaining
# unresolved parenthetical values. Repeated gas rows remain distinct rows.
therm=[
(1,'Quartz','I','P',11,'N.d.','N.d.','–48 to –45 / –96 to –86','N.d.','N.d.','N.d.'),
(1,'Quartz','II','P',45,'300–390','–40 to –37','–20 to –12','N.d.','16.0–22.6','Na, Fe, K, and Mg chlorides'),
(1,'Quartz','III','P',35,'290–380','N.d.','N.d.','280–370','38–43','N.d.'),
(1,'Quartz','II','P–S',42,'320–350','–25 to –21','–11 to –7','N.d.','10.5–15.0','Na and K chlorides'),
(2,'Quartz','II','P',48,'225–290','–27 to –25','–18.5 to –7.7','N.d.','11.4–21.5','Na and Fe chlorides'),
(2,'Quartz','III','P',26,'250–270','N.d.','N.d.','240–255','35–36','N.d.'),
(3,'Quartz','II','P',30,'200–295','–38 to –36','–4.5 to –1.5','N.d.','2.5–7.1','Na, K, Mg, and Fe chlorides'),
(3,'Calcite','II','P',30,'230–330','–38 to –36','–3.8 to –2.4','N.d.','3.6–6.2','Na, K, Mg, and Fe chlorides'),
(4,'Quartz','II','P',52,'170–220','N.d.','–8 to –4(2)','N.d.','(3.3)6.4–11.7','N.d.')]
gas=[
(1,'I','P','85.4','14.6','Traces'),(1,'I','P','100','N.d.','Traces'),
(1,'II','P','76','24','Traces'),(1,'II','P','79.3','20.7','Traces'),(1,'II','P','74','26','Traces'),
*[(1,'II','P–S','100','N.d.','Traces')]*6,
(1,'III','P','14','86','Traces'),(1,'III','P','N.d.','100','Traces'),
(2,'I','P','100','N.d.','Traces'),*[(2,'II','P','100','N.d.','Traces')]*2,
*[(2,'III','P','100','N.d.','Traces')]*4,*[(3,'II','P','100','N.d.','Traces')]*2,
*[(4,'II','P','100','N.d.','Traces')]*2,*[(4,'II','P','N.d.','N.d.','100')]*2]
# Missing gas fractions are not imputed, even when the other column
# is 100. The authors distinguish N.d. in cells from the separate footnote.
def pdf_rows():
    import pdfplumber
    assert sha(D/'lugo.pdf')=='415784356802950981c491ead299c00d8e8a4dc00af26683e6ca59662ab2418d'
    doi='10.15372/RGG2019085'
    out={}
    with pdfplumber.open(D/'lugo.pdf')as f:
        for pg,key,expected,x,y0,y1,tol in [
            (13,'thermal',therm,[100,150,180,203,229,268,318,375,418,480,556],531,688,5.4),
            (16,'gas',gas,[175,230,300,378,458,550],112,436,0.6)]:
            a=[w for w in f.pages[pg-1].extract_words() if y0<w['top']<y1]
            group=[w for w in a if w['x0']<100]
            assert [w['text']for w in group]==['1','2','3','4']
            # Type is printed on every row. The mineralization number and
            # (Table 3) host are printed once per vertically centred block.
            levels=sorted(w['top']for w in a if w['text']in ('I','II','III'))
            assert len(levels)==len(expected)
            first=0
            for g,lab in enumerate(group,1):
                # Find the last line independently of the manual grouping.
                target=2*lab['top']-levels[first]
                last=min(range(first,len(levels)),key=lambda i:abs(levels[i]-target))
                assert abs(levels[last]-target)<7
                assert all(t[0]==g for t in expected[first:last+1])
                if pg==16:assert [w['text']for w in a if 100<w['x0']<170 and abs(w['top']-lab['top'])<.6]==['Quartz']
                first=last+1
            assert first==len(levels)
            out[key]=[]
            for n,(y,exp)in enumerate(zip(levels,expected),1):
                vals=[]
                for lo,hi in zip(x,x[1:]):
                    c=[w for w in a if lo<=w['x0']<hi and abs(w['top']-y)<tol]
                    vals.append(' '.join(w['text']for w in c if w['text']!='›'))
                assert vals==[str(v).replace(' / ',' ')for v in exp[1:]],(key,n,vals,exp)
                if pg==13:
                    g,h,t,k,count,th,te,tm,ts,salt,ions=exp
                    r=dict(row=n,group=g,host=h,type=t,kind=k,n=count,Th_C=th,Teut_C=te,Tmelt_C=tm,
                        Tsolid_C=ts,NaCl_eq_wt_pct=salt,inferred_solution=ions,method='Linkam THMSG-600 · salt system inferred',
                        limit={1:'Two melting ranges as printed. Phase assignment withheld.',9:'p. 189 gives –8 to –4 (–2) and 3.3–11.7. Parentheses unresolved.'}.get(n,'Group ranges only.'))
                else:
                    g,t,k,c,n2,w=exp
                    r=dict(row=n,group=g,host='Quartz',type=t,kind=k,CO2_vol_pct=c,N2_vol_pct=n2,H2O_vol_pct=w,
                         method='Raman · gas phase · instruments p. 176',limit='N.d. means not determined. No Th or salinity assigned.')
                r.update(deposit='Lugokanskoe',passport='1215',doi=doi,pdf_page=pg,printed=pg+173,table=2 if pg==13 else 3,
                        row_top_pt=round(y,2),x_left_bounds_pt=' '.join(map(str,x[:-1])),page_sha256=digest(clean(page('lugo.pdf',pg))),
                        url=url('lugo.pdf')+'#page='+str(pg))
                out[key].append(r)
    for key,rr in out.items():sheet(key,rr)

def ubin():
    """Read the printed water tint at 36 dpi. Fit 4 controls independently
    of the two eastern polygons. Save measurements only from the park map."""
    import pyogrio as pg,shapely as sh,numpy as np,subprocess
    from pyproj import Transformer
    from PIL import Image
    im=Image.open(io.BytesIO(subprocess.check_output(['pdftoppm','-singlefile','-r','36','-png',str(D/'island.pdf')])))
    assert im.size==(3260,2126)
    mask=np.all(np.asarray(im)==[204,230,232],axis=2)
    assert not mask[199,2445]
    groups=[]
    for name,x,y in [('Ketam',1078,830),('Kekek',1290,692),('Ubin',1419,1016),('Pekan',1731,1186),('Balai',2468,774)]:
        assert mask[y,x],name
        todo=[(x,y)]
        mask[y,x]=False
        for i,j in todo:
            for a,b in [(i+1,j),(i-1,j),(i,j+1),(i,j-1)]:
                if mask[b,a]:
                    mask[b,a]=False
                    todo.append((a,b))
        assert 4000<len(todo)<35000,(name,len(todo))
        groups.append((name,todo))
    assert (2333,800)in groups[-1][1] # seed inside western lobe
    proj=Transformer.from_crs(4326,3414,always_xy=True).transform
    _,_,g,a=pg.raw.read(str(D/'sg.osm.pbf'),layer='multipolygons',columns=['osm_way_id'],bbox=(103.94,1.39,104,1.44))
    ids=['54710390','54710402','54675465','54710580','54710433','54717647']
    q=[sh.transform(sh.from_wkb(g[list(a[0]).index(key)]),proj,interleaved=False)for key in ids]
    pos=np.array([complex(v.centroid.x,v.centroid.y) for v in q])
    pix=np.array([complex(x,-y)for _,p in groups for x,y in [np.mean(p,axis=0)]])
    def fit(keep):
        x=pix[keep]
        z=pos[keep]
        slope=np.vdot(x-x.mean(),z-z.mean())/np.vdot(x-x.mean(),x-x.mean())
        return slope,z.mean()-slope*x.mean()
    controls=list(range(4))
    slope,intercept=fit(controls)
    # Errors at western controls do not bound extrapolation to the east.
    # Predict both eastern pixels under every three-control refit as well.
    east=(pos[4:]-intercept)/slope
    for leave in controls:
        a,b=fit([i for i in controls if i!=leave])
        pred=(pos[4:]-b)/a
        assert all((round(v.real),round(-v.imag))in groups[-1][1]for v in pred)
        shifts=[round(float(abs(v)*abs(slope)),1)for v in pred-east]
        print('Without',groups[leave][0],'· eastern centres still inside Balai tint · shifts (m)',shifts)
    r=[]
    for i,(key,place)in enumerate(zip(ids,['Ketam','Kekek','Ubin','Pekan','Balai','Petai'])):
        j=min(i,4)
        dist=abs(pix[j]*slope+intercept-pos[i])
        held=''
        if i<4:
            a,b=fit([n for n in controls if n!=i])
            held=round(abs(pix[j]*a+b-pos[i]),1)
        pred=(pos[i]-intercept)/slope
        inside=(round(pred.real),round(-pred.imag))in groups[j][1]
        r.append(dict(label=place,osm_way=key,east=round(pos[i].real,1),north=round(pos[i].imag,1),
          map_label=groups[j][0],role='Fit'if i<4 else 'Withheld from fit',
          x_pixel=round(pix[j].real,2),y_pixel=round(-pix[j].imag,2),water_pixels=len(groups[j][1]),
          m_per_pixel=round(abs(slope),5),control_residual_m=round(dist,1)if i<4 else '',
          leave_one_out_m=held,projected_x_pixel=round(pred.real,1),projected_y_pixel=round(-pred.imag,1),
          inside_ink=inside,modern_min_gap_m=round(q[-2].distance(q[-1]),1)if i>=4 else '',
          map_sha256=sha(D/'island.pdf'),url=url('island.pdf')))
    assert all(v['inside_ink'] for v in r) and max(v['leave_one_out_m'] for v in r[:4])==15.1
    assert r[-1]['modern_min_gap_m']==106.2
    rings=[]
    for v,poly in zip(r,q):
        for j,part in enumerate(sh.get_parts(poly.simplify(6))):
            rings.append(dict(osm_way=v['osm_way'],name=v['label'],part=j+1,crs='EPSG:3414',simplify_m=6,
                outline=json.dumps([[round(x),round(y)]for x,y in part.exterior.coords],separators=(',',':')),
                credit='© OpenStreetMap contributors · ODbL 1.0 · BBBike Singapore · 2026-12-26'))
    sheet('outlines',rings)
    sheet('Ubin',r)
    return r

def documents():
    from lxml import html
    out=[]
    files=['sg.osm.pbf','sg.sum','map.html','btmap.pdf','bukit.pdf','rifle.html','tamp.pdf','island.pdf','pekan.html','roots.pdf','ubin.html',
           'ree.pdf','lugo.pdf','pass.html','bib.html','bar.html']
    src=[dict(file=f,url=url(f),sha256=sha(D/f),size=(D/f).stat().st_size)for f in files]
    sheet('sources',src)
    assert sha(D/'ree.pdf')=='48af9645155179cddcb23fb6e0577011e9250a534431c2fa23e655caaabc1d2a'
    def add(f,n,loc,substr,claim,bound,kind='Site'):
        if n:s=clean(page(f,n))
        else:
            tree=html.fromstring((D/f).read_text(encoding='utf8'))
            for el in tree.xpath('//script|//style'):el.drop_tree()
            s=clean(tree.text_content())
        for v in substr.split('|'): assert v in s,(f,n,v)
        out.append(dict(category=kind,file=f,pdf_page=n or '',locator=loc,observation=claim,limit=bound,
          scope_sha256=digest(s),url=url(f)+('#page='+str(n)if n else '')))
    add('btmap.pdf',1,'Scenic Quarries · 2–5, 7, 8','Little Guilin|Poh Kim Granite|Sin Seng Quarry|Dairy Farm Quarry|Hindhede Quarry|Singapore Quarry',
        'Six former sites marked on a self-guided route.','The numbers are itinerary stops. The legible map and site photographs govern visual placement.')
    add('rifle.html',0,'History · opening paragraph','former Sin Seng Quarry','Rifle Range park covers the former Sin Seng working.','The wetland represents one part of the park.')
    add('bukit.pdf',64,'Printed 61','presence of granite','Granite quarrying in the Bukit Timah area.','Regional rock context.')
    add('bukit.pdf',65,'Printed 62','1970s|closed in 1990|filled with rainwater|was filled in',
        'Dairy Farm closed in the 1970s and was filled in. Hindhede closed in 1990. Rain filled Hindhede and Singapore Quarry.','No water depth or hydraulic connection inferred.')
    add('tamp.pdf',19,'Printed 34–35','Sand quarrying in Tampines','District sand extraction documented from 1912.','A district history cannot date either surviving pit.')
    add('tamp.pdf',20,'Printed 36','Bedok Reservoir|Tampines Avenue 10|Filled with rainwater','Two surviving quarry landscapes, one converted into a reservoir and one rain-filled.','The 30 m depth is reported indirectly.')
    add('roots.pdf',2,'Pekan Quarry','Pekan Quarry was opened in 1947|Municipal Quarry No.','1947 opening for Municipal Quarry No. 1.','The 1847 account concerns island quarrying.')
    add('pekan.html',0,'Pekan Quarry','Municipal Quarry No. 1|1970','Heritage description gives closure in 1970.','Map link is a heritage stop.')
    add('ubin.html',0,'Pekan and Ketam','Ho Man Choo|Aik Hwa|1964 to 1999','NParks gives different former names for the two sites. Aik Hwa operated from 1964 to 1999.','Do not assign the same depth to each pit.')
    add('lugo.pdf',1,'Title and abstract','Lukoganskoe|Lugokanskoe','English title and body spell the name differently.','Single DOI, deposit context only.','Identity')
    add('pass.html',0,'Passport fields','Лугоканское|52.6006 119.751000|60 минут|А-124|А-1896|1988|медь|1215','The 1988 copper record and federal reference agree with Chita row 1215.','Approximate ±60 arcminutes as printed. No sample point or working status.','Identity')
    add('lugo.pdf',3,'Printed 176 · methods','Linkam THMSG-600|Ramanor U-1000|alpha300R','Heating and cooling on a Linkam stage and Raman spectroscopy on inclusion gases.','No per-row instrument attribution.','Method')
    add('lugo.pdf',11,'Printed 184 · ore stages','retrograde stage|molybdenite and scheelite','Retrograde skarn and local quartz–K-feldspar zones precede the main productive assemblage.','Neither a single growth pulse nor a sample match is implied.','Growth')
    add('lugo.pdf',12,'Printed 185 · Fig. 8 and surrounding text','Gold–polymetallic|cracks of','Gold–polymetallic mineralization overprints earlier sulfides.','Read across the page break to p. 186.','Growth')
    add('lugo.pdf',13,'Printed 186 · first column','earlier formed sulfides|Gold–bismuth mineral assemblage|superposed','Gold–bismuth mineralization is superposed on both earlier assemblages.','Groups 3 and 4 are geological settings. Later surface gold–silver timing is uncertain.','Growth')
    add('lugo.pdf',13,'Table 2 and note','primary–secondary|not determined|Borisenko','N.d. means not determined. The salt system is inferred.','Group ranges cannot be paired to gas rows.','Method')
    add('lugo.pdf',15,'Printed 188','predominance of N2|26 vol.%','The earliest quartz type III inclusions are nitrogen-rich.','Type II primary inclusions in this group reach 26 vol.% N2.','Reading')
    add('lugo.pdf',16,'Table 3, note and first paragraph','CH4, NH3, and H2S were not detected|3.3–11.7','Separate gas non-detection note for CH4, NH3 and H2S. Text salinity spans 3.3–11.7 for group 4.','Table 2 includes a parenthesized lower value. No normalization.','Reading')
    add('ree.pdf',3,'Printed 92 · geology','85 кварц|штокверками|две стадии|висмутином','The author describes 85 veins and stockworks, with early shallow and later steep veins.','The 120-vein synopsis and this count use uncertain definitions. No pit number assigned.','Identity')
    add('ree.pdf',5,'Printed 94 · results','две пробы рудного материала','Two contrasting ore composites.','Solid bulk chemistry only. No sample tie to Buk-4.','Method')
    add('ree.pdf',7,'Printed 96 · Fig. 6','БК-22|БК-16|Early wolframite','БК-22 early wolframite–sulfide–quartz and БК-16 late fluorite–sulfide–mica–quartz.','Reported generations from distinct specimens. Neither a pit assignment nor a direct contact.','Growth')
    add('ree.pdf',8,'Printed 97 · Fig. 7','БК-16-2-3|Монацит','Monazite, fluorite and quartz by pyrite in muscovite.','Association only.','Reading')
    add('ree.pdf',10,'Printed 99 · Fig. 11','БК-16-4-2-2|БK-16-4-2-2-2','Fluorapatite spectrum caption has an extra terminal 2 in English.','Preserve both captions. No silent merge.','Identity')
    add('ree.pdf',11,'Printed 100 · Fig. 14 and text','БК-5-3|ранних включений','Early wolframite–hübnerite grains enclosed in a quartz–muscovite–sulfide aggregate.','Solid inclusions. No internal order inferred among the enclosing minerals.','Growth')
    add('bib.html',0,'Barabanov V.F., 1961','Барабанов В.Ф. Минералогия вольфрамитовых|карьеров','Bibliography indicates discussions of individual workings.','Seek the index, pit plan and sample descriptions.','Lead')
    add('bar.html',0,'Document 107430','В первом томе монографии|авторизованным','Volume 1 concerns Bukuka and Belukha.','Authenticated download required. Contents unverified.','Lead')
    sheet('evidence',out)

def distances(raw):
    from pyproj import Geod
    g=Geod(ellps='WGS84')
    ref={r['id']:r for r in read('Vugg-gazetteer.csv') if r['country']=='SG'}
    osm={r['osm']:r for r in rows('features')}
    a=[]
    for source,key,issue in [
        ('1882551','w22733434','Gammon name agrees with old_name'),
        ('1882550','w382887345','Seng Chew name agrees'),
        ('1882320','r17085845','Unnamed quarry · hold'),
        ('1882320','w252392177','Unnamed quarry · hold'),
        ('NHB','w54710580','Pekan heritage stop versus lake reference')]:
        v=osm[key]
        if source=='NHB':
            x,y='103.9668715','1.4024105'
            if raw:assert 'maps?q='+y+','+x in (D/'pekan.html').read_text(encoding='utf8')
        else:
            x,y=[ref[source][k]for k in ['longitude','latitude']]
        metres=g.inv(float(x),float(y),float(v['lon']),float(v['lat']))[2]
        a.append(dict(reference='GAZ-'+source if source!='NHB'else source,lon=x,lat=y,feature=key,site=v['site'],
            offset_m=round(metres,1),evidence=issue,limit='No identity merge or coordinate repair.'))
    sheet('offsets',a)
    return a

def study(raw=False):
    if raw:
        import singapore
        singapore.register(lambda *a,**k:None,{},table)
        documents()
        pdf_rows()
        ubin()
    obs=rows('gas')
    th=rows('thermal')
    assert len(th)==9 and sum(int(t['n'])for t in th)==319
    assert len(obs)==26 and Counter(r['group']for r in obs)=={'1':13,'2':7,'3':2,'4':4}
    assert [tuple(t.values())[1:12] for t in th]==[tuple(map(str,x))for x in therm]
    for i,r in enumerate(obs):
        assert (int(r['group']),r['type'],r['kind'],r['CO2_vol_pct'],r['N2_vol_pct'],r['H2O_vol_pct'])==gas[i]
        values=gas[i][-3:]
        assert sum(Decimal(x)for x in values if x not in ('Traces','N.d.'))==100
    docs=rows('evidence')
    assert len(docs)==26 and sum(r['category']=='Growth'for r in docs)==5
    sources={r['file']:r for r in rows('sources')}
    for r in docs:assert sources[r['file']]['url']==r['url'].split('#')[0]
    item,=[r for r in read('Vugg-Chita-passports.csv')if r['id']=='1215']
    assert [item[k]for k in ('name','mineral','year','local_ref','federal_ref','lat','lon')]==['Лугоканское','медь','1988','А-124','А-1896','52.6006','119.7510']
    assert str(item['url'])==sources['pass.html']['url']
    dist=distances(raw)
    tags={r['site']:r['name']for r in rows('quarries')}
    assert len(tags)==14
    refs={r['osm'][1:]:r['site'] for r in rows('features')}
    study=dict(names=tags,offsets=[[r['reference'],r['site'],r['offset_m']]for r in dist],
        shapes=[[refs[r['osm_way']],r['name'],json.loads(r['outline'])]for r in rows('outlines')],
        urls={k:v['url']for k,v in sources.items() if k not in ('sg.osm.pbf','sg.sum')},
        gas=gas,thermal=therm,
        positions=[[refs[r['osm_way']],r['label'],float(r['east']),float(r['north']),r['leave_one_out_m']]for r in rows('Ubin')])
    write(PREFIX+'.json',(json.dumps(study,ensure_ascii=False,separators=(',',':'))+'\n').encode())
    return study

def verify(data,bykey,manifest,raw=False):
    m=study(raw)
    assert len(manifest['straits_audits'])==10
    for path,signature in manifest['straits_audits'].items():assert sha(ROOT/path)==signature
    assert set(m['names'])=={k for k,r in data['regional'].items()if r['source']=='SNG'}
    f={r['site']:r for r in rows('features') if r['site']}
    assert len(rows('features'))==19 and len(f)==14
    for r in rows('quarries'):
        site=r['site']
        v=data['regional'][site]
        t=f[site]
        b=bykey[site]
        assert b[:4]==[float(t['lon']),float(t['lat']),r['name'],'Singapore']
        assert (b[4]or'')==r['commodity'] and v['url']==r['url']
        assert v['sg']==[t['osm'],r['landscape'],int(t['modern_m2']),t['link']]
    sg,=[r for r in read('Vugg-country-coverage.csv') if r['code']=='SG']
    assert [int(sg[k])for k in ['public_records','point_records','no_commodity']]==[17,12,3]
    assert {r['id']for r in read('Vugg-point-review.csv')if r['id'].startswith('SNG-')}=={'SNG-'+str(n)for n in range(11,16)}
    print('Singapore · 14 references, five holds. Lugokanskoe · 26 gas rows, 319 thermal measurements in nine groups.')
if __name__=='__main__':
    s=study('--sources'in sys.argv or '--write'in sys.argv)
    print(len(s['shapes']),s['offsets'])
