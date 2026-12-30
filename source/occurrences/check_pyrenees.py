"""Replay survey pages, joins and field limits. From source/occurrences run
python check_pyrenees.py [--sources] or --write to create the reviewed study.
The Salau Table 5 text transcription is deliberately provisional.
"""
import csv,hashlib,io,json,sys
from decimal import Decimal as dec
from pathlib import Path
root=Path('../..')
D=Path('portal79')
def sha(data):return hashlib.sha256(data).hexdigest()
def source_files():
    # Verify bytes before parsing, including geometry used for country checks.
    files={r['file']:r for r in read('Vugg-regional-sources.csv')
           if r['file'].startswith('portal79/') or r['file']in('es-ign.zip','ne-units.zip','ws-AD.osm.pbf')}
    assert len(files)==15
    for name,ref in files.items():
        assert sha(Path(name).read_bytes())==ref['sha256'],name
    assert sha(Path('mrds.zip').read_bytes())=='31be4baaa86b082787bc74989146183db21badf7157db39b3f0a6fe0b38a5477'
def read(name):
    with (root/name).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def emit(file,raw):
    path=root/file
    if '--write' in sys.argv:path.write_bytes(raw)
    assert path.read_bytes()==raw,file
def table(name,rows):
    f=io.StringIO(newline='')
    w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
    emit('Vugg-Pyrenees-'+name+'.csv',f.getvalue().encode('utf-8-sig'))

# Only numerical fields legible in the accessible text. No density assignments
# or normalisation. The printed +/- symbol is damaged. Keep the second
# number separately without assigning a confidence level or precision model.
def gases():
    obs=[
      ('24/24','centre','67.09 4.36|5.80 0.47|25.74 3.69|1.23 0.18|0.158 0.028'),
      ('20/2','border','80.88 2.63|6.39 0.64|10.25 1.91|0.42 0.08|0.063 0.013'),
      ('25/3','border','16.1 16.1|64.3 12.2|9.90 1.97|?|0.0000'),
      ('24/10','centre','56.22 5.58|29.1 3.53|11.38 1.59|3.23 0.45|0.079 0.011'),
      ('25/5','border','52.55 ?|?|?|3.3 0.42|0.0000'),
      ('28/4','centre','55.27 5.68|39.7 5.0|?|2.1 0.20|?')]
    doi='https://doi.org/10.2113/gsecongeo.84.5.1172'
    access='https://www.researchgate.net/publication/247863316_The_scheelite_skan_deposit_of_Salau_Ariege_French_Pyrenees'
    copy='https://horizon.documentation.ird.fr/exl-doc/pleins_textes/pleins_textes_6/b_fdi_35-36/41863.pdf#page=31'
    codes=['24/24','2012','2513','24/10','2515','2814']
    warnings={'20/2':'Sum 98.003 mol %. Check the scan. Pressure estimate flagged in the paper.','25/3':'Probable decrepitation. Exclude from pressure interpretation.',
              '25/5':'CO2 and CH4 cells damaged. Water spread unreadable.',
              '28/4':'CH4 and H2S cells damaged.'}
    for i,(sample,loc,fields)in enumerate(obs,1):
        cells=fields.split('|')
        for field,cell in zip(['H2O','CO2','CH4','N2','H2S'],cells):
            vals=cell.split()
            value='' if vals[0]=='?' else vals[0]
            yield dict(row=i,ocr_id=codes[i-1],sample_reading=sample,position=loc,deposit='Salau · Véronique',
              locator='Level 1230 · F1 · type 2 ore · quartz · type II inclusion',component=field,
              mol_pct=value,printed_spread=vals[1] if len(vals)==2 and vals[1]!='?' else '',
              basis='Optical aqueous filling estimate' if field=='H2O'else 'Raman with aqueous fraction estimate',
              status='Provisional OCR'if value else 'Unreadable · held',
              warning=warnings.get(sample,'')+(' Printed zero, limit unknown.'if value=='0.0000' else ''),
              page='1202 · Table 5 and Raman paragraph',doi=doi,text_access=access,scan_lead=copy)
def gallery():
    # Figure 11 reports truncated volumes. Keep these distinct from products.
    for item,area,length,vol in [('A','2.45','3','7.35'),('B','1.82','8.7','15.83'),
        ('C','','','3.24'),('D','2.08','12.2','25.37'),('E','2.64','7.9','20.85'),
        ('F','2.64','9.2','24.28'),('G','1.3','21','27.30'),('H','2.64','7','18.48')]:
        yield dict(gallery=item,area_m2=area,length_m=length,figure_m3=vol,product_m3=str(dec(area)*dec(length))if area else '',
            role='Inferred drain · prose gives 18.43'if item=='H'else 'Included in A–G',
            figure='4' if item=='H'else '11',pdf_page=15 if item=='H'else 20,
            url='https://www.fundaciomarcelchevalier.org/patrimoni/articles.html?download=28%3Ala-mina-de-llorts-antecedents-historics-i-caracteristiques-geologiques#page='+('15'if item=='H'else '20'))

def evidence():
    from pyrenees import url,pages
    from lxml import html
    import unicodedata
    receipts=[]
    def add(file,place,statement,scope,text,substr,page=''):
        t=' '.join(unicodedata.normalize('NFKC',text).split())
        assert substr in t,(file,place,substr)
        receipts.append(dict(file=file,locator=place,reading=statement,limit=scope,
             url=url(file)+('#page='+str(page) if page else ''),sha256=sha((D/file).read_bytes()),scope_sha256=sha(t.encode())))
    def doc(file,values):
        source=pages(file,sorted({a[0] for a in values}))
        for pg,key,anchor,claim,bound in values:
            add(file,'PDF '+str(pg)+' · '+key,claim,bound,source[pg],anchor,pg)
    doc('and.pdf',[(28,'Figure 5 and text','13 explotacions','13 numbered workings and 18 separate showings.','Prospects are included among the numbered workings.'),
       (32,'Llorts and Sedornet','Sedornet','Contact at Llorts and a mineralised fault breccia at Sedornet.','Different contexts despite matching metal.'),
       (34,'Ransol','Mener Nou','The three mines worked the carbonate member of the Ransol Formation.','The summary table prints Fm. Seo. Retain the discrepancy. Hydrothermal origin is a hypothesis.'),
       (41,'Bibliography','Sedornet','Turu and Ribes 1992b, 38 pages. Turu and Colomer 1993, 63 pages.','Unpublished reports. Seek separate surveys for both Sedornet levels.')])
    doc('stone.pdf',[(3,'§3.4','1979','Lambert III on the 1979 1:10,000 map series. Arduix is in Valls de Valira.','Bixessarri refers to the village and oral testimony.'),
       (4,'nos. 10–11','532870-31050','Ansalonga has three points. La Cortinada has two.','1985 oral history cannot identify an individual pit.'),
       (7,'§4.2 entries 1–3','15450','Old and new Cal Cotet, Alt Urgell. Pyrite alteration to limonite reported. Cable at Rocafort.','No equivalence to a Spanish register asserted.'),
       (8,'entries 5–8','527300-19850','Two slate workings below Canòlich, one coordinate. Dump recovery at Vila.','No active quarry status inferred.')])
    doc('andgeo.pdf',[(33,'§4.3.2','datum NTF','National mapping context for Lambert zone III, NTF.','A separate survey. The datum on the original mine sheets needs confirmation.')])
    doc('llorts.pdf',[(8,'printed 124–125','cinc mostres','Five mine-water samples, pH 3.66 (SD 0.1) and Eh 0.21 (SD 0.0074).','Eh unit unstated in this passage. Mine water only.'),
        (9,'printed 126 · photo 4 discussion','pirita','Oxides follow a shear. The author attributes iron mobilisation to pyrite alteration.','Interpretation of weathering. No inclusion analysis.'),
        (10,'printed 128 · diffraction peaks 3–6','4.9715','XRD assignments include goethite, quartz and hematite.','Peak assignments do not order the minerals.'),
        (11,'printed 130–131','333.20','A–G volume 124.22 m³. Prose adds 18.43 for H. Ore 182.18 t, gangue 120.06 t, reported total 333.20 t.','Components sum to 302.24 t. Neither total is a production ledger.'),
        (15,'Figure 4',"18'48",'Gallery H drawn with 2.64 m² section over 7 m.','Intent as a drain is the author’s interpretation.'),
        (20,'Figure 11',"124'22",'Seven volumes total 124.22 m³. Different dimensions led to a two-phase hypothesis.','No individual dates for those phases.')])
    doc('iem.pdf',[(22,'printed 21 §2.3.1','506 867','Mine de Salau and Ancienne Mine d’Anglade are names for the site. Lambert II extended yard 1230, 506867 / 1749349.','The surface yard does not locate an inclusion underground.')])
    doc('couflens.pdf',[(1,'MPY1449','1 749 116','Site reference 506110 / 1749116, columns X L2E and Y L2E.','The same page says RGS93. Project under the column convention as a check only.'),
        (2,'Description','scheelite','Former scheelite mine in Couflens.','No present operating status inferred.')])
    for file,n,term,claim in [('llorts.html',1,'1842','Iron ore accounts span 1842–1846.'),
          ('ransol.html',2,'vuit companyies','At least eight teams were active together in the later 18th century.'),
          ('cabana.html',3,'reeixit','The historical outcome of the later Cabana effort is uncertain.')]:
        el=html.fromstring((D/file).read_text(encoding='utf8')).xpath('//p')[n-1]
        add(file,'government description · paragraph '+str(n),claim,'Local history. No pit-to-row key supplied.',el.text_content(),term)
    txt=' '.join(x.text_content()for x in html.fromstring((D/'w21.html').read_bytes()).xpath('//pre'))
    for n,anchor,claim,scope in [
        ('3b–d','level 1230','Véronique breccia and coarse scheelite are documented at level 1230.','Sharing a level cannot identify a Raman sample.'),
        ('5','Three main steps','Scheelite skarn precedes massive sulfide breccia, then late alteration.','Author synthesis. No absolute age assigned.'),
        ('6b','intersecting the coarse scheelite','The pyrrhotite–chalcopyrite–sphalerite assemblage intersects coarse scheelite.','One section.'),
        ('6c','cemented by massive pyrrhotite','Fragmented coarse scheelite precedes pyrrhotite cement.','Preserve this local texture separately from early pyrrhotite.'),
        ('6d','cemented by chalcopyrite','Arsenopyrite fragments precede chalcopyrite and pyrrhotite cement.','Cannot order the two cements.')]:
        start=txt.index('Fig. '+n[0]+'. ')
        end=txt.index('Fig. '+n[0]+'. ',start+6)
        add('w21.html','Poitrenaud et al. 2021 · Fig. '+n,claim,scope,txt[start:end],anchor)
    bodies=[]
    for file,year in [('auction20.html','2020'),('bukauct.html','2024')]:
        doc=html.fromstring((D/file).read_bytes())
        ps=[' '.join(el.text_content().split())for el in doc.xpath('//p')]
        bodies.append(ps)
        assert len(ps)==54 and year in doc.text_content()
        for n,key,claim in [(7,'25.10.2024','Contains an October 2024 placer resource reference even on the 2020 listing.'),
              (10,'7858','Reserve inventory 7858 and GKZ protocol 1344 of 23 August 1956.'),
              (11,'16329','1988–90 Sherlovogorsk party · Khozev 16329 concerns placers.'),
              (20,'штокверк','Two settings include quartz veins and wolframite-bearing greisen stockwork.'),
              (22,'120 рудных жил','About 120 ore veins are described.')]:
            add(file,'HTML paragraph '+str(n),claim,'Shared synopsis only. No pit 18 or Buk-4 key.',ps[n-1],key)
    assert bodies[0]==bodies[1]
    # The earlier Bukuka catalogue already cites the deposit page on this
    # service. Do not count repetitions there as independent evidence either.
    ref,=[r for r in read('Vugg-Bukuka-catalogue.csv') if r['file']=='literature/islands/buk-info.html']
    orig=Path(ref['file']).read_bytes()
    assert sha(orig)==ref['sha256']
    deposit=[' '.join(el.text_content().split()) for el in html.fromstring(orig).xpath('//p')]
    assert len(deposit)==53
    for n in (7,10,11,20,22):
        assert bodies[0][n-1]==deposit[n-2]
    return receipts

def positions(raw):
    # The BRGM yard, geosite and two inventory positions describe different
    # things. Geodesic distances here are from the rounded WGS84 yard.
    import zipfile
    from pyproj import Transformer,Geod
    xy=Transformer.from_crs(27572,4326,always_xy=True)
    geod=Geod(ellps='WGS84')
    pts=[('SLA-1','Carreau 1230','BRGM PDF 22',506867,1749349,'Surface survey reference','iem.pdf'),
         ('MPY1449','Geosite','DREAL PDF 1',506110,1749116,'L2E interpreted conditionally · RGS93 also printed','couflens.pdf'),
         ('10021630','Salau Mine',21230,1.18526,42.76576,'Historical position · Société Minière d’Anglade',''),
         ('10257219','Anglade Salau',250763,1.50195,42.66575,'Historical position · Société Minière d’Anglade','')]
    if raw:
        needed={r[2]:r for r in pts[2:]}
        with zipfile.ZipFile('mrds.zip') as z, io.TextIOWrapper(z.open('mrds.csv'),encoding='latin1',newline='') as f:
            for n,row in enumerate(csv.DictReader(f),2):
                if n not in needed:continue
                key,name,_,x,y,*_=needed.pop(n)
                assert (row['dep_id'],row['site_name'],float(row['longitude']),float(row['latitude']))==(key,name,x,y)
                assert "SOCIETE MINIERE D'ANGLADE" in row['ref']
        assert not needed
    for i,(key,name,page,x,y,limit,file)in enumerate(pts):
        lon,lat=(round(v,6)for v in xy.transform(x,y))if file else (x,y)
        if i==0:origin=(lon,lat)
        yield dict(id=key,name=name,locator=page if file else f'mrds.csv · row {page} including header',
            x=x,y=y,crs='EPSG:27572' if file else 'WGS84 assumption',lon=lon,lat=lat,
            from_yard_m=round(geod.inv(*origin,lon,lat)[2],1),meaning=limit,
            url=(SOURCES[file]+'#page='+page.split()[-1] if file else 'https://mrdata.usgs.gov/mrds/show-mrds.php?dep_id='+key))

SOURCES={"couflens.pdf":"https://www.systext.org/sites/all/documents/bibliographie_APM/Salau/2016_Note_DREAL-Occitanie_Salau-Inventaire-Patrimoine-Geologique.pdf","iem.pdf":"https://www.systext.org/sites/all/documents/bibliographie_APM/Salau/2011_RP_BRGM-INERIS_Salau-Etude-Sanitaire-Preliminaire-IEM.pdf"}
def alternatives(raw,source):
    from pyproj import Transformer
    xy=Transformer.from_crs(27563,4326,always_xy=True)
    if raw:
        from pyrenees import pages
        page=pages('stone.pdf',[4])[4].replace(' ','')
    for name,n,coords,why in [
       ('Ansalonga',10,[(533100,30360),(533090,30430),(533150,30513)],'Tufa formation only'),
       ('La Cortinada',11,[(533100,30530),(532870,31050)],'1985 extraction by oral account · individual site unclear')]:
        for i,(x,y)in enumerate(coords,1):
            if raw:assert f'{x}-{y}'in page
            lon,lat=(round(v,6)for v in xy.transform(x,y))
            yield dict(locality=name,entry=n,point=i,x=x,y=y,crs='EPSG:27563',lon=lon,lat=lat,
                       hold=why,pdf_page=4,url=source+'#page=4')

def growth(docs):
    for site,figure,before,after,relation,scope in [
        ('Cal Cotet','§4.2 entries 1–3','Pyrite','Limonite','Alteration described','Slate outcrop · no individual quarry assigned'),
        ('Llorts','photo 4 discussion','Pyrite','Iron oxides','Proposed alteration','Shear context · inferred iron source'),
        ('Salau','Fig. 5','Scheelite skarn','Massive sulfide breccia','Stage synthesis','Deposit model'),
        ('Salau','Fig. 5','Massive sulfide breccia','Late alteration','Stage synthesis','Deposit model'),
        ('Salau','Fig. 6b','Coarse scheelite','Pyrrhotite + chalcopyrite + sphalerite','Intersection','Assemblage · no internal order'),
        ('Salau','Fig. 6c','Coarse scheelite','Massive pyrrhotite','Fragment then cement','Polished section · other pyrrhotite may be earlier'),
        ('Salau','Fig. 6d','Arsenopyrite','Chalcopyrite + massive pyrrhotite','Fragment then cement','Polished section · no order between cements')]:
        r,=[r for r in docs if figure in r['locator']]
        yield dict(locality=site,earlier=before,later=after,relationship=relation,scope=scope,locator=r['locator'],
                   source=r['url'],doi='10.1051/bsgf/2020044' if site=='Salau' else '',passage_sha256=r['scope_sha256'])

def study(raw=False):
    if raw:
        source_files()
        table('evidence',evidence())
    docs=read('Vugg-Pyrenees-evidence.csv')
    assert len(docs)==36
    def url(file):return next(r['url'].split('#')[0]for r in docs if r['file']==file)
    table('held',list(alternatives(raw,url('stone.pdf'))))
    table('growth',list(growth(docs)))
    for file,u in SOURCES.items():assert url(file)==u
    for i in range(1,6):assert docs[-i]['scope_sha256']==docs[-i-5]['scope_sha256']
    obs=list(gases())
    table('inclusions',obs)
    assert len(obs)==30 and sum(bool(r['mol_pct'])for r in obs)==25
    inc=[]
    for i in range(1,7):
        group=[r for r in obs if r['row']==i]
        assert [r['component'] for r in group]==['H2O','CO2','CH4','N2','H2S']
        r=group[0]
        values=[v['mol_pct'] or None for v in group]
        total=str(sum(map(dec,values))) if all(values) else None
        inc.append([r['sample_reading'],r['position'],values,total,r['warning']])
    assert [v[3]for v in inc]==['100.018','98.003',None,'100.009',None,None]
    gal=list(gallery())
    table('galleries',gal)
    assert sum(dec(r['figure_m3']) for r in gal[:7])==dec('124.22')
    pts=list(positions(raw))
    table('positions',pts)
    buk=[[r[k] for k in ('table_row','timing','phase','Th_C','wt_pct_NaCl_eq')]for r in read('Vugg-Kukulbey.csv')if r['sample']=='Buk-4']
    assert [r[0]for r in buk]==['13','14','15'] and buk[1][-1]=='н.о.'
    data=dict(galleries=[[r['gallery'],r['figure_m3']] for r in gal],gases=inc,
        salau=[[r['id'],r['name'],r['from_yard_m']] for r in pts],buk=buk,
        thermal=obs[0]['doi'],text=obs[0]['text_access'],fig=gal[0]['url'],
        earlier=url('auction20.html'),later=url('bukauct.html'),llorts=url('llorts.html'),
        dreal=pts[1]['url'],growth='https://doi.org/10.1051/bsgf/2020044')
    emit('Vugg-Pyrenees.json',(json.dumps(data,ensure_ascii=False,indent=2)+'\n').encode())
    return data

def verify(data,rows,manifest,raw):
    model=study(raw)
    if raw:
        import pyrenees as p
        table('Andorra',list(p.read_andorra()))
        table('border',list(p.cotet()))
    a=read('Vugg-Pyrenees-Andorra.csv')
    b=read('Vugg-Pyrenees-border.csv')
    assert len(a)==52 and len(b)==3
    selected={r['site']:r for r in a if r['site']}
    assert len(selected)==23 and not {'ADR-2503','ADR-2504','ADR-2511','ADR-2701'}&set(selected)
    assert sum(r['statement']=='Prospect'for r in selected.values())==6
    assert sum(r['held']=='Mineralisation table only'for r in a)==18
    assert [r['site']for r in b]==['CTE-1','CTE-2','']
    assert {r['inside_IGN']for r in b}=={'34092525239'}
    assert len(manifest['pyrenees_audits'])==9
    for file,digest in manifest['pyrenees_audits'].items():assert sha((root/file).read_bytes())==digest
    inventory={r['file']:r for r in read('Vugg-regional-sources.csv')}
    for r in read('Vugg-Pyrenees-evidence.csv'):
        source=inventory['portal79/'+r['file']]
        assert r['sha256']==source['sha256'] and r['url'].split('#')[0]==source['input_or_query']
    expected_exceptions={'ADR-2911':'FR','ADR-2912':'FR','ADR-2913':'FR','CTE-1':'AD','CTE-2':'AD'}
    assert {r['id']:r['point_code']for r in read('Vugg-point-review.csv')if r['id'][:4] in ('ADR-','CTE-','SLA-')}==expected_exceptions
    expected=set(selected)|{'CTE-1','CTE-2','SLA-1'}
    assert {k for k,v in data['regional'].items()if v.get('pyr')}==expected
    for key in expected:
        r=rows[key]
        v=data['regional'][key]
        assert v['source']==key[:3] and v['url'] and v['locator'] and v['position']
        if key in selected:
            src=selected[key]
            assert r[3]=='Andorra' and r[2]==src['name'] and v['pyr'][:2]==[src['x'],src['y']]
            assert v['pyr'][3]==(src['inside_AD_world']=='True')
            assert r[:2]==[float(src['lon']),float(src['lat'])]
        elif key.startswith('CTE'):
            src=b[int(key[-1])-1]
            assert r[3]=='Spain' and r[:2]==[float(src['longitude']),float(src['latitude'])]
    assert rows['ADR-2908'][:2]==rows['ADR-2909'][:2]
    for key,_,_ in model['salau']:
        if key=='MPY1449':continue
        src=next(r for r in read('Vugg-Pyrenees-positions.csv')if r['id']==key)
        assert rows[key][:2]==[float(src['lon']),float(src['lat'])] and rows[key][3]=='France'
    ad=next(r for r in read('Vugg-country-coverage.csv') if r['code']=='AD')
    assert (ad['public_records'],ad['point_records'],ad['no_commodity'])==('24','23','1')

if __name__=='__main__':
    raw='--sources'in sys.argv or '--write'in sys.argv
    if raw and '--write'not in sys.argv:
        import pyrenees as p
        table('Andorra',list(p.read_andorra()))
        table('border',list(p.cotet()))
    print('Survey volumes, inclusion transcripts, Buk-4 and Salau positions',study(raw)['salau'])
