"""USGS facility comparisons, Tyrnyauz geology and inclusion populations."""
from baksan import (D,ROOT,read,url,fp,clean,tab,sha,pack,SRC,archive_file,PLACEMENTS,PACIFIC,LEGACY,
                    lru_cache,defaultdict,Counter,re)
from sary_studies import strings
from lxml.html import fromstring
from decimal import Decimal
NAMES='sites features screen links legacy timeline chemistry thermal growth ages sources'.split()
def norm(t):return clean(t).casefold()
def shared(a,b):
    return ' | '.join(sorted(({norm(v)for v in a}&{norm(v)for v in b})-{''}))
def by(v,k):
    d=defaultdict(list)
    for r in v:d[r[k]].append(r)
    return d
def links(data,y):
    names=defaultdict(set)
    for key,g in y.items():
        names[g[0]['country'],norm(g[0]['name'])].add(key)
    features=by(data['features'],'uid')
    for a in data['sites']:
        uid=a['uid']
        f=features[uid]
        keys=set().union(*(names[x['country'],norm(x['name'])] for x in f))
        for key in sorted(keys|({uid}if uid in y else set())):
            h=y[key];r=h[0]
            op=shared([x['operator']for x in f],[x['operator']for x in h])
            mineral=shared([x['commodity']for x in f],[x['commodity']for x in h])
            same=key in keys
            if key in PACIFIC and PACIFIC[key]==a['site']:
                assert r['site']==a['site'] and same and op and mineral and len(keys)==1
                verdict='Reviewed reference'
            elif not same:verdict='ID collision'
            elif key=='FJI0007':
                assert r['site']==a['site']=='IPP-FJI006' and op
                verdict='Manual comparison · see Vugg-Reef-links'
            elif r['site']:verdict='Prior placement'
            elif not a['site']:verdict=a['decision']
            elif len(keys)>1:verdict='Multiple yearbook IDs'
            elif uid in ('PHL031','MNG049'):verdict='Check district'
            else:verdict='Check operator or commodity'
            yield dict(id=uid+'-'+key,uid=uid,facility=key,country=a['country'],name=a['name'],yearbook_name=r['name'],
                operator=op,commodity=mineral,place=a['place'],yearbook_place=r['place'],decision=verdict,site=r['site'],
                source_rows=' | '.join(str(v['record'])for v in h),url=r['source'],sha256=r['sha256'])
WHY={
129:'Same position as Tishinsky. Check mine plan.',
225:'Same position as Ridder-Sokolny. Check mine plan.',
233:'Kazzinc and East Kazakhstan. Different commodity lists. Also shares an older map position with Yubileyno-Snegirikhinsky. Area only.',
222:'Multiple commodity rows and operator change.',235:'Processing record. Keep separate from 222.',
255:'Naryn and gold agree. Approximate location only.',
325:'Check position against mine district in northwestern Russia.',
529:'Goryachegorsk and nepheline match. Approximate location only.',
405:'Check Buryatia vs Transbaikal before placement.',
493:'Outside expected Altay region. Check both rows.',499:'Outside expected Altay region. Check both rows.',
490:'Lead and zinc records share a point with different precision codes.',495:'Compare row 490. Complex may span several workings.',
491:'A complex can include multiple mines. Check district.',
512:'West Transbaikal. Molybdenum row 512 shares the Dzhida tungsten position at 622.',
509:'Chita and Zabaykalsk. Approximate enterprise reference. See also the Chita evidence.',
511:'Sorsk enterprise and molybdenum.',
510:'North Caucasus. Approximate mine position. Compare tungsten row 613 and the deposit passport.',
569:'Leningrad and Fosforit match.',
636:'Buribai district and zinc.',
694:'Oglanly and bentonite. An unnamed sulfur row also uses this position.',
704:'Limestone does not identify the gypsum or salt working.',726:'Different position from 704. No single reference for the grouped commodities.'}
def legacy(y):
    import facilities
    named=defaultdict(list)
    for key,g in y.items():named[g[0]['country'],norm(g[0]['name'])].append(key)
    file='nceu22.zip'
    digest=sha((D.parent/file).read_bytes())
    rows=list(facilities.layer(file))
    for fid,p,v in rows:
        n=int(v['POSITION'])
        for key in named[v['COUNTRY'],norm(v['FAC_NAME'])]:
            if v['FAC_TYPE']not in ('Mine','Mine and Plant','Quarry'):continue
            h=y[key];r=h[0]
            pairing=LEGACY.get(key)==n
            if pairing:assert r['site']=='NEU-'+str(n)
            assert n in WHY or key=='KAZ0074'
            yield dict(id='N'+str(n),facility=key,country=r['country'],site=r['site'],candidate='NEU-'+str(n),
                name=v['FAC_NAME'],old_area=v['LOCATION'],old_product=v['COMMODITY'],old_operator=v['OP_COMP'],
                old_status=v['STATUS'],accuracy=v['PRECISION'],lon=v['DDLONG'],lat=v['DDLAT'],
                operator=r['operator'],place=r['place'],commodity=' | '.join(x['commodity']for x in h),
                status=' | '.join(dict.fromkeys(x['status']for x in h)),footnote=r['location_footnote'],
                decision='Reviewed reference' if pairing else 'Prior placement' if r['site']else 'Review',
                note=WHY.get(n,'Retain KQS-11.'),locator=f'POSITION {n} · FID {fid}',file=file,sha256=digest,url=url('rus10.html'),
                entries=' | '.join(x['entry']for x in h),yearbook_sha256=r['sha256'],yearbook_url=r['source'])
@lru_cache(None)
def page(f,p):
    import pypdfium2 as pdf
    with pdf.PdfDocument(read(f))as doc:
        pg=doc[p-1]
        txt=pg.get_textpage()
        s=clean(txt.get_text_bounded())
        txt.close();pg.close()
    return s
@lru_cache(None)
def html(f):return fromstring(read(f).decode())
def proof(f,p,anchor,where):
    if p:t=page(f,p)
    elif f in ('eco.html','rus21.html'):
        t=clean(html(f).xpath('//p')[int(where.split()[0])-1].text_content())
    elif f=='rcsi.html':t=clean(html(f).xpath('//*[contains(text(),"low-density")]')[0].text_content())
    else:t=clean(html(f).text_content())
    assert all(s in t for s in anchor.split('|')),(f,p,anchor)
    return dict(file=f,locator=('PDF '+str(p)+' · 'if p else '')+where,anchor=anchor,url=url(f)+(f'#page={p}' if p else ''),
        sha256=fp(f),text_sha256=sha(t.encode()))
def timeline():
    days=[
    ('2001','Plant history','Bankruptcy and halt in production reported retrospectively.','vnedra.html',0,'2001 году предприятие обанкротилось','Industry account · history'),
    ('2002','Deposit passport','A-2865 / A-3, Elbrus district. W and Mo, also Au, Ag, Cu, Bi. The printed 43.4166, 42.915300 has ±60 arcminutes uncertainty. No map correction.','pass.html',0,'А-2865|60 минут|2002|вольфрам, молибден','Rosgeolfond 1398'),
    ('2007','Molybdenum mine','Approximate 43.39, 42.86. Active in this inventory. Conflicts with the shutdown history.','neutable.pdf',16,'510 2007 Russia Molybdenum|Tyrnyauz|43.39 42.86 A','USGS OFR 2010-1255 · 510'),
    ('2007','Tungsten complex','Same approximate point, separately indexed as active. No second pit inferred.','neutable.pdf',19,'613 2007 Russia Tungsten|Tyrnyauz|43.39 42.86 A','USGS OFR 2010-1255 · 613'),
    ('2008','Inclusion method','Chernova describes 3D phase-volume work on Tyrnyauz fluorite. No specimen key ties the model to the seven analyses.','msu.pdf',11,'Micromine|Тырныауз','Lomonosov · geology 11'),
    ('2019','Slepaya sampling','Mukulansky pit, underground exploration workings and core. Do not assign all the textures to one working.','eco.html',0,'Мукуланскому карьеру|керна скважин','7 · sampling')]
    for i,(date,title,note,file,p,anchor,where)in enumerate(days,1):
        yield dict(id='T'+str(i),date=date,title=title,note=note,**proof(file,p,anchor,where))
    permits={x['record']:x for x in tab('Taiga-permits') if 'вольфрам'in x['terms']}
    for key,r in permits.items():
        assert 'Тырныаузского'in r['title']
        when=re.search(r'(\d\d)\.(\d\d)\.(\d{4})',r['header'])
        title='Industrial site'if 'площадка ГОКа'in r['title']else 'Hydrometallurgical plant'
        yield dict(id=key,date='-'.join(reversed(when.groups())),title=title,note='Regulatory review. No extraction or restart established.',
            file='Vugg-Taiga-permits.csv',locator=r['locator'],anchor=r['header'],url=r['url'],sha256=sha((ROOT/'Vugg-Taiga-permits.csv').read_bytes()),text_sha256=r['row_sha256'])
    y,=[x for x in tab('Yearbook') if x['entry']=='FAC_RUS0210_01']
    assert 'Not in operation as of 2022' in y['location_footnote']
    yield dict(id='T7',date='2022',title='Yearbook status reference',note='2024 edition lists the mine as inactive. The molybdenum location note refers to 2022.',
        file='2024MYBv3_Facilities_table.csv',locator=y['entry'],anchor=y['location_footnote'],url=y['source'],sha256=y['sha256'],text_sha256='')
def chemistry():
    t=page('thermo.pdf',131)
    raw=re.findall(r'([A-Z][a-z]?) \(([0-9.]+)\)',t)
    assert len(raw)==28 and raw[0]==('Na','140') and raw[-1]==('Gd','0.002')
    for n,(el,v)in enumerate(raw,1):
        signal='Solution escape' if el in 'K Zn Cu Cs As'.split()else 'Cavity opens' if el in 'Na Mn Fe Sb La Ce'.split()else 'No timing reported'
        yield dict(element=el,reported=v,unit='g/kg solution',mg_kg=format(Decimal(v)*1000,'f'),
            signal=signal,host='Fluorite',group='Seven primary multiphase inclusions >100 µm',
            method='LA-ICP-MS · 50 µm beam · 0.001 J · area ablation',context='Group composition. No individual values or averaging rule given.',
            **proof('thermo.pdf',131,el+' ('+v+')','p. 130 · element '+str(n)))
def thermal():
    series=[
    ('Fluorite','Primary multiphase','Cooling to','−120','°C','Supercooling. Do not use as an equilibrium temperature.',129,'–120°С'),
    ('Fluorite','Primary multiphase','Freezing on warming','≈−60','°C','Freezes on warming after supercooling.',130,'–60°С'),
    ('Fluorite','Primary multiphase','Eutectic melting','≈−4','°C','Authors compare H₂O–NaF. No quantitative fluoride result.',130,'–4°С'),
    ('Fluorite','Primary multiphase','Hydrohalite to halite','≈0','°C','Small isotropic phase.',130,'гидрогалита'),
    ('Fluorite','Primary multiphase','Unidentified phase disappears','26–27','°C','Developed on freezing.',130,'26-27°С'),
    ('Fluorite','Primary multiphase','Small isotropic phase dissolves','117','°C','Following hydrohalite transition.',130,'117°С'),
    ('Fluorite','Primary multiphase','Larger isotropic phase dissolves','206–197','°C','Order as printed.',130,'206-197°С'),
    ('Fluorite','Primary multiphase','Largest isotropic phase dissolves','475–469','°C','Order as printed. Last NaCl crystal used for the equivalent estimate.',130,'475-469°С'),
    ('Fluorite','Primary multiphase','Estimated salt concentration','57','wt% · H₂O–NaCl basis','Binary equivalent. The elemental analysis includes other salts.',130,'57 мас. %'),
    ('Fluorite','Primary multiphase','Magnetite dissolves','620–613','°C','Order as printed.',130,'620-613°С'),
    ('Fluorite','Primary multiphase','Homogenization','630–624','°C','Gas bubble disappears. Some inclusions leaked. Number reaching Th unspecified.',130,'630-624°С'),
    ('Quartz','Early · 1A and 1B','Gas','CO₂ + CH₄','','Low density. Separate or attached to solid inclusions of quartz or feldspar.',0,'type 1A|type 1B'),
    ('Quartz','Early · 2','Brine-melt solids','Halite and sylvite','','Also an opaque mineral. Halite dissolution completes homogenization.',0,'halite, sylvite|type 2'),
    ('Quartz','Late · 3A','Aqueous-carbonic gas','CO₂','','Low salinity, no number in the abstract.',0,'Type 3A'),
    ('Quartz','Late · 3B','Salinity','35–36','wt% NaCl eq.','Halite present. Paired with gaseous inclusions in the later assemblage.',0,'35–36 wt. %'),
    ('Quartz','Late · 3B','Homogenization','530–560','°C','Bubble disappears. Do not attach this range to early type 2.',0,'530–560 °C')]
    for i,(host,group,event,value,unit,note,p,anchor) in enumerate(series,1):
        yield dict(id='F'+str(i),host=host,group=group,event=event,value=value,unit=unit,note=note,
            **proof('thermo.pdf' if p else 'rcsi.html',p,anchor,'Printed '+str(p-1) if p else 'Soloviev et al. 2026 · abstract'))
def growth():
    a='Skarn stage'
    b='Productive metasomatism'
    c='Quartz–amphibole–plagioclase'
    series=[
     (a,'Plagioclase','Garnet',1195,'граната по плагиоклазу','Growth on earlier plagioclase.'),
     (a,'Amphibole','Pyroxene',1195,'амфибол – пироксеном','Skarn replacement.'),
     (a,'Biotite','Pyroxene',1195,'биотит и амфибол','Same replacement statement.'),
     (a,'Sodic plagioclase','More calcic plagioclase',1195,'натровые плагиоклазы','Composition shift.'),
     (b,'Garnet','Plagioclase',1195,'Гранат замещается плагиоклазом','Replacement reverses the earlier relation.'),
     (b,'Calcic plagioclase','More sodic plagioclase',1195,'кальциевый плагиоклаз','Reverse compositional direction.'),
     (b,'Pyroxene','Amphibole',1195,'пироксен – амфиболом','Opposite relation to the skarn stage.'),
     (c,'Disseminated molybdenite','Molybdenite intergrown with scheelite',1197,'Молибденит представлен в двух генерациях','Intergrowth does not order the later two minerals.'),
     (c,'Amphibole','Chlorite',1197,'амфибол часто замещается хлоритом','Replacement also involves sulfides.'),
     (c,'Host assemblage','Calcite veinlets',1197,'Породы секутся тонкими','Crosscutting veins up to 0.1 mm.'),
     ('Quartz–biotite–amphibole','Scheelite assemblage','Fluorite',1202,'Явно более поздними|флюорит','Also late chlorite, sericite and sulfides. No order within that group.'),
     ('Quartz–pyroxene–plagioclase','Pyroxene','Chlorite and stilpnomelane',1205,'пироксен замещается','Aggregate replaces pyroxene.'),
     ('Pyroxene–fluorite–vesuvianite','Pyroxene','Chlorite and stilpnomelane',1209,'замещают зерна пироксена','Fractures and rims.'),
     ('Pyroxene–fluorite–vesuvianite','Host assemblage','Calcite',1209,'Все минералы замещаются кальцитом','Associated sulfides cannot be ordered separately.'),
     ('Crosscutting','Skarn','Leucocratic granite',81,'секущих скарны','Granite zircon ages constrain the intrusion, not the age of each ore mineral.'),
     ('Intrusion sequence','Leucocratic granite','Eldzhurtin biotite granite',81,'Следующим было внедрение','Authors infer an intrusion sequence.'),
     ('Intrusion sequence','Eldzhurtin granite and dykes','Rhyolite',81,'далее – внедрение субвулканических тел риолитов','Field sequence. Age uncertainties overlap.'),
     ('Quartz inclusion assemblages','Types 1 and 2','Types 3A and 3B',0,'first (early) assemblage|second (late) assemblage','Inferred fluid unmixing. No crosswalk to the fluorite brine.')]
    for i,(event,first,last,n,anchor,note)in enumerate(series,1):
        f='eco.html' if n>100 else 'rus21.html' if n else 'rcsi.html'
        yield dict(id='G'+str(i),phase=event,earlier=first,later=last,note=note,
            **proof(f,0,anchor,str(n)+' · HTML p element' if n else 'Soloviev et al. 2026 · abstract'))
def ages():
    f='rus21.html'
    host=['Tonalite–granodiorite','Gabbro-diorite dyke','Leucocratic granite · old zircon','Leucocratic granite · young zircon','Eldzhurtin granite','Rhyolite']
    for n,t in enumerate(html(f).xpath('//table')[2:],2):
        old=n<5
        rows=t.xpath('.//tr')
        for i,x in enumerate(rows[3 if old else 2:],4 if old else 3):
            v=[clean(y.text_content()) for y in x.xpath('th|td')]
            assert len(v)==(14 if old else 11)
            anomaly=n==7 and v[0]=='30'
            yield dict(id='Z'+str(n)+'-'+v[0],rock=host[n-2],spot=v[0],pb_column='206Pbс'if n==5 else '206Pb',pb_g_t=v[1],u_g_t=v[2],th_u=v[3],
                ratio75=v[4],sigma75=v[5],ratio68=v[6],sigma68=v[7],rho=v[8],age75_Ma=v[9]if old else '',age75_2sigma=v[10]if old else '',
                age68_Ma=v[11 if old else 9],age68_sigma=v[12 if old else 10],age_error='2σ'if old else '1σ',
                D_pct=v[13]if old else '',basis='Table 2–4 convention' if old else 'Ratios uncorrected · age corrected for common Pb and Th/U disequilibrium',
                note='Check original reduction. Both reported ratios are exceptional relative to neighboring spots. Retain the reported age.'if anomaly else '',
                locator=f'Table {n} · HTML row {i}',url=url(f),row_sha256=sha(pack(v).encode()),sha256=fp(f))
def sources():
    files='pass.html vnedra.html eco.html rcsi.html rus21.html thermo.pdf neutable.pdf neu.txt rus10.html msu.pdf cn.json ind.json'.split()
    for k in SRC:
        for suffix in ('Metadata.zip','LayerPackages.zip','.gdb.zip'):
            files.append(archive_file(k,suffix))
    for f in files:
        yield dict(file=f,bytes=len(read(f)),sha256=fp(f),retrieved_utc=read(f+'.time').decode(),url=url(f))
def datasets(data):
    y=by(tab('Yearbook'),'facility')
    extra=dict(links=links(data,y),legacy=legacy(y),timeline=sorted(timeline(),key=lambda r:r['date']),chemistry=chemistry(),
               thermal=thermal(),growth=growth(),ages=ages(),sources=sources())
    return {**data,**{k:strings(v)for k,v in extra.items()}}
def public(d):
    return {k:[{f:v for f,v in r.items()if v and not f.endswith('sha256')and f not in ('file','references','location_ref')}
        for r in a] for k,a in d.items()if k not in ('sources','screen')}
def build(table):
    d=datasets({k:tab('Baksan-'+k)for k in NAMES[:3]})
    for k in NAMES[3:]:table('Vugg-Baksan-'+k+'.csv',d[k])
    return public(d)
