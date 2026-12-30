from pathlib import Path
from collections import Counter,defaultdict
import csv,io,json,sys,re,math,unicodedata,zipfile
import moldova as m
from moldova import D,sha
from moldova_fluids import compile_ions
ROOT=Path('../..')
P='Vugg-Moldova'
U={
   "terms.html": "https://resurseminerale.md/ro/termeni-si-conditii-3431.html",
   "graph.html": "https://www.resurseminerale.md/ro/graphic",
   "about.html": "https://resurseminerale.md/ro/despre-3363.html",
   "orhei.pdf": "https://orhei.md/media/files/files/2_con__inut_ceam_slobodca_petri__com_2026_8665435.pdf",
   "bk2.pdf": "https://izvestiya.tpu.ru/archive/article/download/2258/2057/853",
   "bk3.pdf": "https://repository.geologyscience.ru/server/api/core/bitstreams/48402830-4d79-4ae4-8ed7-53e4aa77fa00/content",
   "map.html": "https://www.resurseminerale.md/ro/resources-map",
   "en.html": "https://www.resurseminerale.md/en/resources-map",
   "cave.pdf": "https://imwerden.de/pdf/andrejchuk_peshhera_zolushka_2007.pdf",
   "ru.html": "https://www.resurseminerale.md/ru/resources-map",
   "tertiary.pdf": "https://ajsonline.org/article/60819.pdf",
   "MD.zip": "https://download.geonames.org/export/dump/MD.zip",
   "admin1.txt": "https://download.geonames.org/export/dump/admin1CodesASCII.txt"
}
U.update({"agrm.pdf":"https://www.moldovacurata.md/fileman/Concluzia_geologica.pdf","myb.pdf":"https://pubs.usgs.gov/myb/vol3/2024/myb3-2024-moldova.pdf","rezina.pdf":"https://primaria-rezina.md/wp-content/uploads/2025/08/Acord-de-Mediu-modificare-proiect-recultivare.pdf","holcim.pdf":"https://primaria-rezina.md/wp-content/uploads/2026/08/2026.08.05-Cerere-Acord-Mediu_HOLCIM_Moldova_.pdf"})
U['../gaps26/sk04.pdf']='https://bibliotekanauki.pl/articles/191589.pdf'
def save(name,b):
    path=ROOT/name
    if '--write'in sys.argv:path.write_bytes(b)
    assert path.read_bytes()==b,name
def sheet(tag,rows):
    f=io.StringIO(newline='')
    writer=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    save(P+'-'+tag+'.csv',f.getvalue().encode('utf-8-sig'))
def read(tag):
    with open(ROOT/(P+'-'+tag+'.csv'),encoding='utf-8-sig',newline='')as f:return list(csv.DictReader(f))
def km(x,y,u,v):
    x,y,u,v=map(math.radians,[x,y,u,v])
    return 12742.0176*math.asin(math.sqrt(math.sin((x-u)/2)**2*math.cos(y)*math.cos(v)+math.sin((y-v)/2)**2))
def norm(s):return re.sub('[^A-Z]','',unicodedata.normalize('NFD',s.upper()))
def dn(label):return re.sub('^(RAIONUL|RUL|MUN|MUNICIPIUL)|(?:DISTRICT|MUNICIPALITY)$','',norm(label))
def addresses():
    z=m.group()
    for k,a in z.items():U[f'q{k}.html']=a[0]['url']
    sheet('sources',[dict(file=k,sha256=sha((D/k).read_bytes()),bytes=(D/k).stat().st_size,url=u)for k,u in sorted(U.items())])
    return z
def events(group):
    # Reconcile three map languages and their list and grid versions.
    index=m.array()
    languages=[]
    for lang in ('map','en','ru'):
        t=m.array(lang)
        assert [x[1:4]for x in t]==[x[1:4]for x in index]
        a=list(map(m.describe,t))
        for way in ['locationsListHTML','locationsGridHTML']:
            assert a==list(map(m.describe,m.array(lang,way))), (lang,way)
        languages.append(a)
    mapping=defaultdict(list)
    original=[]
    for i,(ro,en,ru)in enumerate(zip(*languages,strict=True),1):
        k,title,use,ore,flag,url=ro
        assert (k,title)==en[:2]==ru[:2] and url==group[k][0]['url']
        mapping[(k,use,ore,flag)].append(i)
        original.append(dict(ordinal=i,id=k,title=title,material=use,ore=ore,flag=flag,
            english_ore=en[3],russian_ore=ru[3],lon=index[i-1][2],lat=index[i-1][1],url=url))
    sheet('map',original)
    entries=[];reserves=[]
    for k,marks in group.items():
        pt,sections=m.details(k)
        assert all(tuple(map(float,pt))==(float(t['lon']),float(t['lat'])) for t in marks)
        if not sections:
            [s]=marks
            assert m.FLAGS[s['flag']]=='Flagged by map'
            sections=[dict(**s,row=0,site='No section in detail table',operator='',values=[],offset='')]
        assert Counter(map(m.key,marks))==Counter(map(m.key,sections)),k
        for t in sections:
            ords=mapping[(k,*m.key(t))]
            op=t['operator']
            # Only publish corporate names used for the focused identity checks.
            show=op if k in {188,122,200,289,298,324,325,9,262,271} and t['flag']==m.WORK else ''
            fields=dict(id=k,row=t['row'],matching_rows=' '.join(map(str,ords)),site=t['site'],offset=t['offset'],
                flag=t['flag'],material=t['material'],ore=t['ore'],operator=show)
            entries.append(fields)
            for j,(date,val,unit)in enumerate(t['values'],1):
                reserves.append(dict(id=k,row=t['row'],line=j,date=date,amount=val,unit=unit))
    sheet('entries',entries)
    sheet('reserves',reserves)
    chart=[]
    for label,field in [('valorifications','flag'),('minerals','ore'),('materials','material'),('regions','region')]:
        qry=(D/'graph.html').read_text('utf8').split('chart_'+label+'.data = ')[1]
        rows=json.JSONDecoder().raw_decode(qry)[0]
        for row in rows:
            term=row[label[:-1]]
            ids=[t['id']for t in original if (t['title'].split(',')[-1].strip() if field=='region'else t[field])==m.clean(term)]
            chart.append(dict(chart=label,term=term,published=row['value'],map_rows=len(ids),ids=len(set(ids))))
    terms={m.clean(z['term'])for z in chart if z['chart']=='regions'}
    missing={t['title'].split(',')[-1].strip() for t in original}-terms
    assert missing=={'MUN. BALTI'}
    chart.append(dict(chart='regions',term='MUN. BALTI',published='',map_rows=1,ids=1))
    sheet('charts',chart)

def spatial(group):
    import pyogrio as og,shapely as sh
    adm={p[0][3:]:p[1]for t in (D/'admin1.txt').read_text('utf8').splitlines()if t.startswith('MD.')and(p:=t.split('\t'))}
    places=defaultdict(list)
    for t in zipfile.ZipFile(D/'MD.zip').read('MD.txt').decode().splitlines():
        p=t.split('\t')
        if p[6]=='P':
            for key in {norm(p[1]),norm(p[2])}:places[key].append(p)
    _,_,geom,attr=og.raw.read('/vsizip/'+Path('../countries.zip').resolve().as_posix(),columns=['ADMIN'])
    countries={name:sh.make_valid(sh.from_wkb(g))for g,name in zip(geom,attr[0]) if name in ('Moldova','Romania','Ukraine')}
    save(P+'-outline.json',(sh.to_geojson(countries['Moldova'].simplify(.008))+'\n').encode())
    matches=[];border=[]
    for k,a in group.items():
        t=a[0];x,y=float(t['lon']),float(t['lat'])
        state=[name for name,g in countries.items() if g.contains(sh.Point(x,y))]
        if state!=['Moldova']:border.append(dict(id=k,lon=x,lat=y,reference=' '.join(state)))
        title=t['name'].split(',')
        local=norm(title[1].split('.')[-1])
        district=dn(title[-1])
        for p in places[local]:
            region=adm.get(p[10],'')
            matches.append(dict(id=k,geonames=p[0],settlement=p[1],region=region,district_match=int(dn(region)==district),
                lon=p[5],lat=p[4],km=round(km(x,y,float(p[5]),float(p[4])),3),url='https://www.geonames.org/'+p[0]))
    sheet('controls',matches);sheet('borders',border)
    ids=m.working()
    test={k for k in ids if any(t['id']==k and not t['district_match'] and t['km']<1 for t in matches)
          and any(t['id']==k and t['district_match'] and t['km']>10 for t in matches)}
    assert test=={284,714}
    assert set(ids)&{t['id']for t in border}=={200}

def output_maps():
    original=read('map')
    entries=read('entries')
    values=read('reserves')
    assert len(original)==811 and len(entries)==811 and len({t['id']for t in entries})==711
    assert len({(float(t['lon']),float(t['lat']))for t in original})==530
    assert Counter(t['flag']for t in original)==Counter(t['flag']for t in entries)
    assert sum(t['flag']==m.WORK for t in entries)==189
    assert [r['id']for r in entries if r['row']=='0']==['447']
    assert len(values)==535
    assert Counter(r['date']for r in values)=={'01.01.2019':533,'15.12.2020':2}
    assert all(t['map_rows']==t['published']for t in read('charts')if t['chart']!='regions')
    ids=defaultdict(list)
    for t in entries:ids[t['id']].append(t)
    assert len({k for k,l in ids.items()if len({r['flag']for r in l})>1})==4
    lookup={t['id']:t for t in original}
    stat=defaultdict(list)
    for v in values:stat[v['id'],v['row']].append([v['date'],v['amount'],v['unit']])
    points=[]
    for k,arr in ids.items():
        o=lookup[k]
        worked=any(t['flag']==m.WORK for t in arr)
        review=m.HELD.get(int(k),'Locality reference'if worked else 'Outside working selection')
        sections=[[t['site'],t['offset'],m.FLAGS[t['flag']],t['material'],t['ore'],t['operator'],t['matching_rows'],stat[k,t['row']]]for t in arr]
        points.append([k,o['title'],float(o['lon']),float(o['lat']),review,sections,o['url']])
    assert sum(t[4]=='Locality reference'for t in points)==154
    return points

# Figure 6.1.2, p.14, printed X Y and ground height. No adjustment to fit the area.
PLAN="""246700.27 231631.62 85.67
246769.87 231718.88 92.98
246850.84 231800.36 102.67
246762.12 231890.26 115.57
246643.54 231916.39 119.51
246573.52 231893.45 122.11
246335.00 231808.10 115.60
246116.64 231706.58 119.50
245999.67 231655.27 124.50
245919.23 231607.77 117.80
245995.68 231554.10 98.80
246054.63 231480.50 97.50
246111.35 231409.74 88.80
246199.77 231455.87 85.90
246253.96 231484.15 88.10
246459.21 231520.86 83.00"""
def rezina(docs):
    from pyproj import Transformer
    import shapely as sh
    tr=Transformer.from_crs(4026,4326,always_xy=True)
    out=[]
    for p in (91,92):
        for i,x,y in re.findall(r'(\d+) (\d{6}\.\d+) (\d{6}\.\d+)',docs['holcim.pdf',p]):
            lon,lat=tr.transform(float(y),float(x))
            out.append(dict(vertex=int(i),north=x,east=y,lon=round(lon,7),lat=round(lat,7),pdf=p,url=U['holcim.pdf']+'#page='+str(p)))
    assert [r['vertex']for r in out]==list(range(1,22))
    poly=sh.Polygon([(float(t['east']),float(t['north']))for t in out])
    assert poly.is_valid and round(poly.area,2)==5219266.59
    t=m.group()[298][0]
    x,y=tr.transform(float(t['lon']),float(t['lat']),direction='INVERSE')
    assert round(poly.distance(sh.Point(x,y)),2)==600.43
    sheet('rezina',out)
    sheet('ciorna',[dict(id=298,east=round(x,2),north=round(y,2),lon=t['lon'],lat=t['lat'])])
    agency=docs['rezina.pdf',1]
    plan=docs['holcim.pdf',12]
    assert all(t in agency for t in ['Rezina II','Lafarge'])
    assert all(t in plan for t in ['succesoarea de drept','Lafarge','331,95','548 ha','111,8','30,5','60,07','13,68'])
    assert abs(548-(111.8+30.5+60.07+13.68)-331.95)<1e-6
    assert all(t in docs['myb.pdf',5]for t in ['Ciorna','Cosauti','Bogdanesti','Criva'])
    sheet('scope',[dict(label=name,value=round(v,3),unit=unit,url=U['holcim.pdf']+'#page='+str(page))
        for name,v,unit,page in [('21 listed vertices',poly.area/1e4,'ha',91),('Reported mining perimeter',548,'ha',12),
        ('Area after four exclusions',331.95,'ha',12),('Card to listed boundary',poly.distance(sh.Point(x,y)),'m',92)]])

def document_pages():
    import pypdfium2 as pdf
    pages=[];docs={}
    for file,indices in [('orhei.pdf',[12,14,18,19,56,62]),('cave.pdf',[3,21,57,58,186,187,188,193]),
                         ('tertiary.pdf',[20,21,22]),('../gaps26/sk04.pdf',[4]),('bk2.pdf',[4,5,7]),('agrm.pdf',[1,2]),('myb.pdf',[5]),('rezina.pdf',[1]),('holcim.pdf',[12,91,92])]:
        with pdf.PdfDocument(str(D/file))as f:
            for n in indices:
                page=f[n-1]
                txt=m.clean(page.get_textpage().get_text_range())
                docs[file,n]=txt
                raster=page.render(scale=1,grayscale=True).to_pil()
                pages.append(dict(file=file,page=n,clean_text_sha256=sha(txt.encode())if txt else '',
                    width=raster.width,height=raster.height,gray_sha256=sha(raster.tobytes()),url=U[file]+'#page='+str(n)))
    sheet('pages',pages)
    for file,n,terms in [('orhei.pdf',12,['Slobodca','PIETRIȘCOM']),('cave.pdf',57,['замещения зернами кальцита','Мамалыжского']),
                         ('cave.pdf',21,['5473068','5349974']),('cave.pdf',186,['120','мг/л'])]:
        assert all(term in docs[file,n] for term in terms)
    archived=Path('literature/kukulbey/redina19.pdf')
    assert (D/'bk2.pdf').read_bytes()==(D/'bk3.pdf').read_bytes()
    observations=[]
    with pdf.PdfDocument(str(archived))as a,pdf.PdfDocument(str(D/'bk2.pdf'))as b:
        assert len(a)==len(b)==13
        for n,(p,q) in enumerate(zip(a,b),1):
            def fields(page):
                return m.clean(page.get_textpage().get_text_range()).encode(),page.render(grayscale=True).to_pil().tobytes()
            s,r=fields(p)
            assert (s,r)==fields(q)
            observations.append(dict(page=n,original=sha(archived.read_bytes()),alternate=sha((D/'bk2.pdf').read_bytes()),
                page_text=sha(s),gray_pixels=sha(r),url=U['bk2.pdf']+'#page='+str(n)))
    sheet('bukuka',observations)
    return docs

def survey(docs):
    import shapely as sh
    from pyproj import Transformer
    # Default EPSG:4026 axis order is north, east. always_xy explicitly takes east then north.
    tr=Transformer.from_crs(4026,4326,always_xy=True)
    survey=[]
    for year,n,pattern in [(1972,18,r'(\d+) (Sonda \d+|P[.]int[.]\d|Reper \d(?: [(][^()]+[)])?) (.*?) 1972'),
               (2025,19,r'(\d+) (Dezvelirea \d+(?:/Sonda \d+|/P[.] int[.] 01)?|Sonda \d+|Aflorimentul 01|p\d+) (.*?) 2025(?:/1972)?')]:
        for i,name,fields in re.findall(pattern,docs['orhei.pdf',n]):
            a=fields.replace(',','.').split()
            if year==1972:
                if len(a)==3:continue
                x,y,z,top=a[-4:]
            else:
                x,y,z=a[:3] if len(a)==3 else a+['']
                top=''
            survey.append(dict(page=n,row=int(i),point=name,x=x,y=y,z=z,surface=top,url=U['orhei.pdf']+'#page='+str(n)))
    assert Counter(r['page']for r in survey)=={18:25,19:24}
    sheet('survey',survey)
    q=sh.Polygon([(float(y),float(x))for x,y,h in map(str.split,PLAN.splitlines())])
    assert q.is_valid and round(q.area)==229777
    out=[]
    for i,line in enumerate(PLAN.splitlines(),1):
        x,y,h=line.split()
        n,e=map(float,[x,y])
        lon,lat=tr.transform(e,n)
        match=min(survey,key=lambda r:math.hypot(n-float(r['x']),e-float(r['y'])))
        sep=math.hypot(n-float(match['x']),e-float(match['y']))
        out.append(dict(vertex=i,x=x,y=y,height=h,lat=round(lat,7),lon=round(lon,7),nearest_page=match['page'],
                   nearest_row=match['row'],nearest_label=match['point'],metres=round(sep,3),
                   other_height=match['surface'] or match['z'],url=U['orhei.pdf']+'#page=14'))
    sheet('plan',out)
    comparisons=[]
    for k in [324,325,9,262,269,271,272]:
        a=m.group()[k][0]
        e,n=tr.transform(float(a['lon']),float(a['lat']),direction='INVERSE')
        comparisons.append(dict(id=k,east=round(e,2),north=round(n,2),
            outside_m=round(q.distance(sh.Point(e,n)),2),swapped_m=round(q.distance(sh.Point(n,e)),2),url=a['url']))
    sheet('orhei',comparisons)

# Andrejczuk 2007 pp. 185–186. "-" in the source is left unquantified.
MAJOR="""8.02 0.31 28.29 4.68 7.45 - 33.93 0.53 - 13.26 7.3 2913
3.79:11.93 0.19:0.41 26.0:30.65 3.30:8.51 5.41:10.35 - 30.90:37.85 0.23:0.85 - 10.0:18.0 6.50:7.84 2630:3344
6.45 0.26 25.15 6.41 6.76 - 30.24 0.99 0.27 14.0 7.61 2581
2.75:13.49 0.16:0.35 18.43:30.20 4.05:7.72 6.00:7.60 - 29.49:31.01 0.96:1.04 0.07:0.42 12.00:16.00 7.50:7.70 2530:2628
2.22 0.07 4.06 4.65 7.14 1.20 1.39 1.26 0.29 11.5 8.1 580
1.0:3.4 0.05:0.10 2.80:5.80 3.30:5.70 5.50:8.90 0.60:2.00 0.42:2.90 0.59:2.09 0.06:0.64 8.00:14.00 7.79:9.00 436:650"""
TRACE="""12085 235 103.4 62.9 51.4 26.6 25.9 19.3 15.1 13.8 7.3 6.5 6.3 - 27.8
4872:21770 3.0:3031 0.0:487.0 3.2:148.0 0.7:211.8 0.01:444.8 2.7:118.0 7.4:75.0 7.0:45.0 0.01:234.2 1.5:60.0 1.5:12.0 2.0:9.7 - 5.0:80.6
8958 41.3 - 63.9 48.5 0.04 2.7 13.9 4.3 0.1 6.2 4.7 6.1 3.1 18.7
8096:10510 20.2:65.0 - 26.0:101.2 0.0:81.0 0.0:0.1 2.5:3.1 12.6:16.2 0.0:13.0 0.04:0.17 6.3:8.3 3.9:5.1 3.1:6.6 3.1:6.3 15.75:20.16
2467 41.7 59.9 20.0 376 0.23 0.5 3.13 - 0.12 12.9 1.93 5.0 0.42 39.48
1410:3670 19.0:67.7 42.0:70.0 7.0:35.5 226.0:582.0 0.0:0.46 0.2:0.8 2.8:3.7 - 0.0:0.2 1.1:29.0 1.4:2.5 2.9:6.5 0.0:0.7 16.8:75.6"""
def waters():
    rows=[]
    for page,table,components,counts in [
        (187,MAJOR,'Na K Ca Mg HCO3 CO3 SO4 Cl NO3 SiO2 pH Residue_105C',[23,3,12]),
        (188,TRACE,'Sr Mn Li Zr Ba Fe3+ Mo Co Pb Fe2+ Ni Cr Cu Ag Organic_C',[23,3,3])]:
        lines=table.splitlines()
        for i,label in enumerate(['Cave lakes','Quarry springs','Slope springs']):
            for j,(elem,mean,limits) in enumerate(zip(components.split(),lines[i*2].split(),lines[i*2+1].split(),strict=True),1):
                unit=('pH'if elem=='pH'else 'mg/L' if elem in ['Organic_C','SiO2'] else 'unit not printed'if elem=='Residue_105C'
                      else 'µmol as printed'if elem in ('Fe2+','Fe3+') else 'mg-equiv as printed'if page==187 else 'µg/L')
                if mean=='-':
                    assert limits=='-'
                    flag='Dash in source'
                else:
                    low,high=map(float,limits.split(':'))
                    flag='Within limits'if low<=float(mean)<=high else 'Outside printed limits'
                rows.append(dict(table='6.4'if page==187 else '6.5',pdf=page,group=label,n=counts[i],column=j,
                   component=elem,unit=unit,mean=mean,limits=limits.replace(':','–'),check=flag,url=U['cave.pdf']+'#page='+str(page)))
    assert [t['component']for t in rows if t['check'].startswith('Outside')]==['Ni']
    sheet('waters',rows)
    return rows
def run(raw=False):
    if raw:
        g=addresses()
        events(g)
        spatial(g)
        docs=document_pages()
        survey(docs)
        rezina(docs)
    pts=output_maps()
    salt,conv=compile_ions(ROOT,sheet)
    control=read('controls')
    print('Moldova',len(pts),'IDs',len(read('entries')),'sections and map leads',len(read('reserves')),'reserve entries')
    data=dict(points=pts,rezina=read('rezina'),ciorna=read('ciorna')[0],scope=read('scope'),filings={k:U[k+'.pdf'] for k in ['agrm','myb','rezina','holcim']},plan=read('plan'),survey=read('survey'),shift=read('orhei'),ions=salt,
        conversion=conv,waters=waters(),cave=U['cave.pdf'],buk=U['bk2.pdf'],ref=U['orhei.pdf'],
        controls=[t for t in control if t['id']in ('200','284','714')],outline=json.loads((ROOT/(P+'-outline.json')).read_bytes())['coordinates'])
    save(P+'.json',(json.dumps(data,ensure_ascii=False,separators=(',',':'))+'\n').encode())
    return data
def verify(data,rows,manifest,raw=False):
    study=run(raw)
    files={p.name:sha(p.read_bytes())for p in ROOT.glob(P+'*')if p.suffix in ('.json','.csv')}
    assert files==manifest['moldova_audits']
    seen=set()
    for k,_,x,y,state,sections,url in study['points']:
        if state!='Locality reference':continue
        key='MDQ-'+k
        active=[s for s in sections if s[2]=='Reported working']
        assert rows[key][:5]==[x,y,active[0][0]+' · locality reference','Moldova',', '.join(dict.fromkeys(m.MINERALS[s[4]]for s in active))]
        assert data['regional'][key]['url']==url
        seen.add(key)
    assert len(seen)==154 and seen=={k for k in rows if k.startswith('MDQ-')}
    assert sum(v[3]=='Moldova'for v in rows.values())==156
    assert (ROOT/'index.html').read_bytes().count((ROOT/(P+'.json')).read_bytes().strip())==1
if __name__=='__main__':run('--sources'in sys.argv or '--write'in sys.argv)
