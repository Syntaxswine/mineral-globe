"""Brazilian outcrop observations and two independent topaz microthermometry studies.

python faces.py verifies public tables. --sources replays original downloads.
--write refreshes this addition only. Core mine records stay unchanged.
"""
import csv, hashlib, io, json, math, re, sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

from disc import root, sha, ref, dist

cache = Path('atlas36/face43')
report = 'rel_Nota_Explicativa_Sobradinho.pdf'
archive = 'sig_sobradinho_vr.zip'
service = 'https://geoportal.sgb.gov.br/server/rest/services/geologia/afloramentos/MapServer'
classes = {'Frente de lavra':'Face', 'Pedreira':'Quarry', 'Mina':'Mine',
           'Caixa de empréstimo':'Borrow pit', 'Galeria':'Gallery'}
sources = '''service.json fields0.json fields2.json counts.json set.json workings.json
more0.json more127.json ctl.json picset.json imgcount.json catalogue.json
sobra.json bundle.json rel_Nota_Explicativa_Sobradinho.pdf carta_geologica_sobradinho.pdf
sig_sobradinho_vr.zip study0.pdf study2.pdf study4.pdf thesis.pdf'''.split()


def emit(ext, raw):
    f = root / ('Vugg-Faces' + ext)
    if '--write' in sys.argv:
        f.write_bytes(raw)
    assert f.read_bytes() == raw, f


def table(k, rows):
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=rows[0], lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
    emit('-' + k + '.csv', buf.getvalue().encode())


def read(k):
    return ref('Faces-' + k)


def hashes():
    return {p.name: sha(p.read_bytes()) for p in sorted(root.glob('Vugg-Faces*'))
            if p.suffix in ('.csv', '.json')}


def raw(k):
    return json.loads((cache/(k+'.json')).read_bytes())


def clean(x):
    return ' '.join((x or '').split())


def digest(x):
    return sha((x or '').encode())


def receipts():
    import fitz
    rows = []
    for file in sources:
        p = cache/file
        url = (cache/(file+'.url')).read_text(encoding='utf-8-sig').strip()
        assert url.startswith('https://')
        rows.append(dict(file=file, url=url, bytes=p.stat().st_size, sha256=sha(p.read_bytes())))
    for pub in raw('bundle')['_embedded']['bitstreams']:
        path = cache/pub['name']
        assert pub['sizeBytes'] == path.stat().st_size
        assert pub['checkSum']['value'] == hashlib.md5(path.read_bytes()).hexdigest()
    table('sources',rows)
    pages=[]
    for f,nums in ((report,[42,43,53,63,64,65,66,67,68]), ('study2.pdf',[1,3,4,5,6,8,9,10,11]),
                   ('thesis.pdf',[198,199]),('study4.pdf',[1,2,3,4]),('study0.pdf',[1,4,5,8])):
        with fitz.open(cache/f) as doc:
            for i in nums:
                pages.append(dict(file=f,page=i,sha256_text=digest(clean(doc[i-1].get_text())),
                                  source=next(r['url'] for r in rows if r['file']==f)+'#page='+str(i)))
    table('pages',pages)


def load():
    from brazil import inventory, municipalities, norm
    pack = raw('workings')
    assert not pack.get('exceededTransferLimit') and pack['spatialReference']['wkid']==4326
    stations = {}
    for row,feat in enumerate(pack['features'],1):
        r = feat['attributes']
        assert r['DATUM']=='WGS84'
        assert all(abs(r[k]-feat['geometry'][k.lower()])<1e-8 for k in 'XY')
        stations[r['ID_AFLORAMENTO']] = dict(r,row=row)
    tallies={a['TIPO_AFLORAMENTO']:a['TOTAL'] for a in (q['attributes'] for q in raw('counts')['features'])}
    assert Counter(r['TIPO_AFLORAMENTO'] for r in stations.values())=={k:tallies[k] for k in classes}
    assert sorted(r['OBJECTID']for r in stations.values())==sorted(raw('set')['objectIds'])
    assert len(stations)==len(pack['features'])==10128
    old = ref('Brazil-stations')
    decisions={int(v['occurrence']):v for v in old}
    review=[t for t in old if t['decision']=='review place description']
    missing=sorted(set(int(t['station']) for t in review)-stations.keys())
    assert len(missing)==252
    for start in (0,127):
        ids=','.join(map(str,missing[start:start+127]))
        name='more'+str(start)
        assert '%28'+ids+'%29' in (cache/(name+'.json.url')).read_text()
        assert raw(name)['features']==[]
    assert sorted(r['attributes']['ID_AFLORAMENTO']for r in raw('ctl')['features'])==[313895,459495]
    pics=defaultdict(list)
    all_photos=raw('catalogue')
    assert not all_photos.get('exceededTransferLimit')
    records=[v['attributes'] for v in all_photos['features']]
    assert sorted(p['OBJECTID'] for p in records)==sorted(raw('picset')['objectIds'])
    assert len(records)==raw('imgcount')['count']==len(set(p['ID_ILUSTRACAO']for p in records))==84222
    photos=[]
    for row,p in enumerate(records,1):
        i=p['ID_AFLORAMENTO']
        if i not in stations:continue
        pics[i].append(p)
        photos.append(dict(station=i, illustration=p['ID_ILUSTRACAO'], row=row, objectid=p['OBJECTID'],
                           filename=p['ARQUIVO'], listed_url=p['URL'], caption_sha256=digest(p['LEGENDA'])))
    assert len(photos)==5939 and len(pics)==2188
    table('illustrations',photos)
    matches=defaultdict(list)
    features=inventory()
    for k in ref('regional-sources'):
        if k['file'].startswith('brazil/sgb-') or k['file']=='brazil/BR_Municipios_2024.zip':
            assert sha(Path(k['file']).read_bytes())==k['sha256']
    for q in features:
        i = q['ID_AFLORAMENTO']
        if i not in stations:continue
        assert all(q[k]==stations[i][k] for k in ('X','Y','UF','MUNICIPIO','TOPONIMIA','TIPO_AFLORAMENTO',
                                                'NUMERO_CAMPO','METODO_GEOPOSICIONAMENTO'))
        matches[i].append(q)
    assert [i for i in matches if len(matches[i])>1]==[459495]
    checked=municipalities(list(stations.values()))
    return stations,matches,pics,checked,decisions,review


def survey():
    from brazil import norm, OFFSITE
    stations,matches,pics,checked,decisions,review=load()
    out=[]
    notes = {308844:'Clay extraction for brickworks.',308849:'Clay working for a brickworks.',
             308851:'Road surfacing material, described as piçarra.',308866:'Clay for Rio Branco brickworks.',
             459495:'Xaraés quarry. Two occurrence numbers, one station. Only 70383 lists limestone.',
             507107:'Imperial topaz working. The visit describes specularite, quartz, magnetite and kyanite.'}
    for (i,v), (code,name,state) in zip(stations.items(),checked):
        old=matches[i]
        o=[decisions[a['ID_OCORRENCIA']] for a in old if a['ID_OCORRENCIA'] in decisions]
        prev=next((r['decision']for r in o),'Other occurrence' if old else '')
        assert all(t['decision']==prev for t in o)
        core=next((r['site'] for r in o if r['site']),'')
        exposure=v['TIPO_AFLORAMENTO']
        method=v['METODO_GEOPOSICIONAMENTO']
        name_ok=bool(code and state==v['UF'] and norm(name)==norm(v['MUNICIPIO']))
        reason = ('Core link' if core else 'Gallery use unresolved' if exposure=='Galeria'
                  else 'Prior exclusion' if old and prev!='review place description'
                  else 'Position method' if not method.startswith('GPS')
                  else 'Municipality check' if not name_ok else '')
        field=clean(v['NUMERO_CAMPO'])
        rec=dict(key='AFB-'+str(i),station=i,row=v['row'],objectid=v['OBJECTID'],field=field,
                 uf=v['UF'],municipality=v['MUNICIPIO'],ibge=code,polygon=name,state=state,
                 lon=v['X'],lat=v['Y'],method=method,exposure=exposure,kind=classes[exposure],
                 hold=reason,prior=prev,core=core,
                 occurrence=' '.join(str(a['ID_OCORRENCIA']) for a in old),
                 substances=', '.join(dict.fromkeys(v for q in old for v in (q['SUBSTANCIAS'] or '').split(', ') if v)),
                 rocks=clean(v['ROCHAS']),sheet=clean(v['CODIGO_FOLHA']),
                 registered=datetime.fromtimestamp(v['DATA_CADASTRO']/1000,timezone.utc).date().isoformat() if v['DATA_CADASTRO'] else '',
                 photo_count=len(pics[i]),has_note=int(bool(clean(v['DESCRICAO']))),
                 place_flag=int(bool(OFFSITE.search(v['TOPONIMIA']))),place_sha256=digest(v['TOPONIMIA']),
                 note_sha256=digest(v['DESCRICAO']),note=notes.get(i,''))
        out.append(rec)
    table('stations',out)
    by={str(r['station']):r for r in out}
    checked=[]
    for t in review:
        k=t['station']
        a=by.get(k)
        result=(a['hold'] or 'GPS exposure') if a else 'No returned station'
        checked.append(dict(occurrence=t['occurrence'],station=k,field=t['field'],uf=t['uf'],
                            exposure=t['exposure'],decision=result,
                            method=t['position_method'],objectid=t['objectid'],file=t['file'],
                            row=a['row'] if a else '',evidence=(
                                'Sobradinho Table 6 and both map files' if k in sheet_ids() else
                                'Survey type only' if result=='GPS exposure' else 'Review pending')))
    assert len(checked)==827
    table('review',checked)


def sheet_ids():
    return {r['station']for r in read('sheet') if r['print_rows']}


def field_key(s):
    return re.sub(r'^MM-?0*','MM',s).replace('-','')


def sheet():
    import fitz, pyogrio, shapely
    from brazil import inventory
    def layer(name,id_field):
        path='zip://'+(cache/archive).resolve().as_posix()+'!Sobradinho/'+name+'.shp'
        info,_,wkb,cols=pyogrio.raw.read(path)
        assert info['crs']=='EPSG:4674'
        out={}
        for j,(xy,vs) in enumerate(zip(shapely.from_wkb(wkb),zip(*cols)),1):
            r=dict(zip(info['fields'],vs),row=j,lon=xy.x,lat=xy.y)
            assert r['DATUM']=='WGS84'
            assert max(abs(xy.x-r['LONGITUDE']),abs(xy.y-r['LATITUDE']))<1e-7
            out[int(r[id_field])]=r
        assert len(out)==len(wkb)
        return out
    stations=layer('Afloramento/sobradinho_afloramento','AFLORAMENT')
    ore=layer('Ocorrencia_Mineral/sobradinho_recmin','CODIGO_OBJ')
    assert len(stations)==135 and len(ore)==16
    byfield={field_key(r['AFLO_CAMPO']):i for i,r in stations.items()}
    assert len(byfield)==135 and byfield['MM127']==313895
    with fitz.open(cache/report) as doc:
        text=clean(doc[63].get_text())
        chem=clean(doc[42].get_text())
        assert 'MM-127 (garimpo Billig)' in clean(doc[64].get_text())
    mm=defaultdict(list)
    for j,m in enumerate(re.findall(r'(MM-\d{4}) (\S+) (\S+) (\S+) (-\d+,\d+) (-\d+,\d+)', text),1):
        mm[m[0]].append((j,*m[1:]))
    assert sum(map(len,mm.values()))==18 and len(mm)==16
    seen={r['ID_OCORRENCIA']:r for r in inventory()}
    links={seen[o]['ID_AFLORAMENTO']:o for o in ore}
    assert len(links)==16 and set(links)=={byfield[field_key(k)] for k in mm}
    notes={f['attributes']['ID_AFLORAMENTO']:f['attributes']['DESCRICAO'] for f in raw('workings')['features']}
    out=[]
    for i,v in stations.items():
        if i not in links and v['TIPO_AFLOR'] not in classes:continue
        k=v['AFLO_CAMPO']
        records=mm[k]
        o=links.get(i)
        t=seen.get(o,{})
        r=ore.get(o,{})
        stat=t.get('SITUACAO_MINA') or ''
        detail=t.get('MOTIVO_INATIVIDADE_MINA') or ''
        activity=records[0][3] if records else ''
        if records:
            assert k==t['NUMERO_CAMPO'] and v['TIPO_AFLOR']==t['TIPO_AFLORAMENTO']
            assert t['STATUS_ECONOMICO']==r['STATUS_ECO']
            assert [p[1]for p in records]==t['SUBSTANCIAS'].split(', ')==[
                s.split(' (')[0] for s in [r['SUBS_PRINC'],r['SUBS_SECUN']] if s]
            assert all(p[2]==t['STATUS_ECONOMICO'] and p[3]==activity for p in records)
            assert v['ERRO_LOCAC']==r['ERRO_METOD']=='5 a 100 m'
            for axis,label in [('lon','X'),('lat','Y')]:
                assert max(abs(x[axis]-t[label]) for x in (v,r))<1e-7
                assert all(abs(float(p[-1 if axis=='lon' else -2].replace(',','.'))-t[label])<=5.01e-7 for p in records)
        note=v['NOTAS']or''
        newer=notes.get(i,'')
        same='Missing in selection' if not newer else 'Same' if newer==note else (
            'Truncated prefix' if newer.startswith(note) else 'Check punctuation')
        result=('No resource row' if not records else 'Silent in service' if not stat else
                'Conflict' if (stat=='Ativo(a)')!=(activity=='Ativo(a)') else 'Same active flag')
        out.append(dict(key=k,station=i,exposure=v['TIPO_AFLOR'],town=v['MUNICIPIO'],lon=round(v['lon'],7),
                        lat=round(v['lat'],7),error=v['ERRO_LOCAC'],station_row=v['row'],occurrence=o,
                        ore_row=r.get('row'),print_rows=' '.join(str(a[0]) for a in records),
                        materials=t.get('SUBSTANCIAS'),economic=t.get('STATUS_ECONOMICO'),printed=activity,
                        service=stat,reason=detail,result=result,observations=same,
                        dbf_sha256=digest(note),sample_field=v['NUM_CAMPO_']))
    assert len(out)==19
    table('sheet',sorted(out,key=lambda r:r['key']))
    part=chem[chem.index('SiO2'):].split()
    labs=re.findall('JCC-[0-9]+',chem)
    fields=re.findall('MM[0-9]+[A-Z]?',chem)
    assert len(part)==583 and len(labs)==len(fields)==10 and part[31*11]==part[32*11]=='Ni'
    cells=[]
    for col,(lab,token) in enumerate(zip(labs,fields),1):
        i=byfield[re.match(r'MM\d+',field_key(token)).group()]
        sample=stations[i]['NUM_CAMPO_'] or ''
        match=field_key(token)in [field_key(s)for s in sample.split(', ')]
        for j in range(53):
            cells.append(dict(lab=lab,field=token,station=i if match else '',candidate=i,
                              archive=sample,link='Sample field matches' if match else 'Suffix differs',
                              column=col,row=j+1,label=part[11*j],value=part[11*j+col],
                              caution='Duplicate Ni label' if j in (31,32) else ''))
    table('rocks',cells)


# Transcribed from the page images. A slash preserves a printed pair in order.
# Bello Table I + II + III. Table I's repeated header over the total range is retained in the guide.
capao = """
1a 8.8/11.2 45/60 -57.0/-56.6 5/8 5.6/7.0 230/310 290/300 critical 0.8619 1.0463 0.9322/0.9680 5.77/8.13 0.6417/0.7553 0.0121/0.0206 0.3462/0.2240 7.0
1b 8.8/10.4 35/60 -56.8/-56.6 6/9 7.3 280/300 290/300 critical 0.8648 1.0339 0.9325/0.9747 5.23 0.6420/0.8257 0.0109/0.0141 0.3470/0.1602 5.2
1c 8.8/10.4 40/60 -57.4/-57.2 7/8 7.5 230/300 290/300 CO2 0.8619 1.0313 0.9297/0.9635 4.87 0.6436/0.7969 0.0102/0.0126 0.3463/0.1906 4.9
1d 8.0/10.4 40/60 -58.2/-57.0 5/8 6.1/7.3 290/320 300/310 critical 0.8655 1.0411 0.9356/0.9717 5.23/7.31 0.6368/0.7932 0.0117/0.0184 0.3481/0.1908 6.2
2a 10.4/12.8 30/50 -57.0/-56.6 6/8 6.4/7.7 260/300 270/300 H2O,critical,CO2 0.8476 1.0385 0.9361/0.9866 4.51/6.81 0.7268/0.8585 0.0107/0.0192 0.2582/0.1290 5.9
2b 12.0/12.8 30/50 -57.2/-56.6 6/8 6.8 - - - 0.8435 1.0403 0.9419/0.9812 6.12 0.7286/0.8539 0.0146/0.0171 0.2568/0.1290 6.1
2c 11.2/14.4 30/40 -57.2/-56.8 6/8 7.0 - - - 0.8387 1.0377 0.9581/0.9780 5.77 0.7986/0.8555 0.0151/0.0161 1.1864/0.1283 5.8
2d 11.2/12.8 30/50 -56.8/-56.6 6/8 7.1/7.5 290/300 290/300 critical 0.8463 1.0339 0.9400/0.9786 4.87/5.59 0.7304/0.8554 0.0115/0.0156 0.2581/0.1290 5.2
3a 21.6/22.4 10/20 -57.2/-56.6 5/7 5.6/6.4 280/290 280/290 H2O 0.7518 1.0494 0.9865/1.0235 6.81/7.79 0.9044/0.9456 0.0241/0.0251 0.0715/0.0331 7.4
3b 20.8/23.2 10/30 -57.8/-56.8 5/7 5.7/5.9 270/290 280/290 H2O 0.7536 1.0525 0.9625/1.0235 7.64/7.97 0.8605/0.9418 0.0220/0.0251 0.1170/0.0331 7.8
3c 20.8/22.4 10/30 -56.8/-56.6 5/7 6.0 280/290 280/290 H2O,CO2 0.7565 1.0501 0.9620/1.0208 7.48 0.8613/0.9432 0.0215/0.0235 0.1172/0.0333 7.5
3d 20.8/22.4 10/30 -57.8/-56.6 4/7 5.2/5.6 290/300 290/300 H2O 0.7559 1.0572 0.9664/1.0288 8.13/8.77 0.8580/0.9409 0.0234/0.0278 0.1177/0.0331 8.5
"""
ap = """
1 Secondary 2 -72/-70 -56.6 -6.5 5/6 18/19 0.7542 0.0406 0.2052 8.03 0.9042
2 Pseudosecondary 2 -65 -56.6 -5.0 8.0 23.5 0.7866 0.0175 0.1959 3.48 0.8893
3 Pseudosecondary 3 -59/-58 -57.1 -2.0 12.0 29 0.8133 0.0177 0.1690 3.42 0.8754
"""


def fluids():
    def parse(txt,cols):
        return [dict(zip(cols.split(),line.split(),strict=True))for line in txt.strip().splitlines()]
    cap=parse(capao, 'group_type ThCO2_C VCO2_percent TfCO2_C TmCl_C TmCl_average_C total_range_C total_mode_C phase dCO2 dH2O density salinity XH2O XNaCl XCO2 average_salt')
    sample=parse(ap, 'group origin phases25 Te_C TfCO2_C Tfg_C TmCl_C ThCO2_C XH2O XNaCl XCO2 salinity density')
    for v in cap:v.update(key='CL-'+v['group_type'],host='Topaz',pages='study2.pdf pp. 94–95 Tables I–III')
    for v in sample:v.update(key='AP50-'+v['group'],host='Topaz',pages='study4.pdf pp. 3–4 Tables 2–3')
    table('capao',cap)
    table('AP50',sample)
    checks=[]
    # Endpoints in print order are diagnostic pairings, never individual inclusions.
    # Compare two possible component counts, brine only, no CO2 in the mass denominator.
    for t in sample+cap:
        def halves(k):
            a=t[k].split('/')
            return list(map(float,a*2 if len(a)==1 and t in cap else a))
        for i,(w,s,c,wt) in enumerate(zip(*map(halves,('XH2O','XNaCl','XCO2','salinity')),strict=True)):
            def mass(w,s):
                return 100*s*58.44/(w*18.01528+s*58.44)
            def possible(n):
                # Independent intervals of half a unit in the last printed decimal.
                return (mass(w+.00005,(s-.00005)/n)<=wt+.005 and
                        mass(w-.00005,(s+.00005)/n)>=wt-.005)
            key=t['key']
            checks.append(dict(key=key,side=('first','second')[i] if t in cap else 'single',
                               water=w,salt=s,carbon=c,total=round(w+s+c,5),
                               closure='Impossible fraction' if c>1 else
                               'Check sum' if abs(1-w-s-c)>.00015001 else 'Closes',
                               printed=wt,formula=round(mass(w,s),5),half=round(mass(w,s/2),5),
                               formula_rounding=int(possible(1)),half_rounding=int(possible(2))))
    table('fractions',checks)
    assert len(checks)==27
    growth=[
        ('MM-0127','Billig','Mineralized volcanic unit','Agate and opal geodes',
         'Site observation','Station 313895 describes agate and less opal. No order between the two. The report places the face in glassy to partly glassy volcanic rock.',report,67,'Fig. 63 and field notes'),
        ('MM-0127','Billig','Host sampling','JCF-524 and JCF-525',
         'Sample scope','Host rocks from the working. The report does not equate either sample to a laboratory column in Table 3 or to an inclusion.',report,53,'Fig. 51 discussion'),
        ('MM-0127','Salto do Jacuí','Vesicle generation','Later hydrothermal filling',
         'Regional model','A hot lava cavity and subsequent mineral deposition are separate events in one model. The report also discusses other mechanisms.',report,63,'last paragraph'),
        ('MM-0127','Salto do Jacuí','Clay alteration and creation of cavities','Mineral fill with meteoric contribution',
         'Alternative model','Confined fluids create cavities before the later filling in this interpretation. The cited upper estimate of 60 °C is not a thermometer from Billig.',report,64,'Duarte discussion'),
        ('CL-1d','Capão do Lana','Topaz already present','Fracture healing within growing topaz',
         'Author interpretation','Type d trails terminate inside the host. Interpreted as pseudosecondary. This describes all three groups.', 'study2.pdf',6,'p. 96'),
        ('CL-3a','Capão do Lana','Groups 1 and 2','Group 3 proposed later',
         'Tentative order','Lower carbon dioxide fraction and lower homogenization temperatures motivate the proposal. Fluid interaction could also affect composition.', 'study2.pdf',11,'p. 101 conclusion'),
        ('CL-1a','Capão do Lana','Tremolite and pyrophyllite','Enclosure in topaz',
         'Solid inclusions','Both are described inside topaz. No relative order between the two minerals or specific sample group is given.', 'study2.pdf',11,'p. 101 mineral equilibria'),
        ('AP50-2','Antônio Pereira','Primary aqueous inclusions','Pseudosecondary and secondary fluids',
         'Author interpretation','The authors suggest increasing salinity and volatiles. Only the later populations are tabulated for AP50. FTIR identification of methane supplies no mole fraction.', 'study4.pdf',4,'Conclusions and p. 3'),
        ('AP50-1','Antônio Pereira','Primary topaz inclusions','Pseudosecondary inclusions',
         'Separate study','Primary total homogenization mostly 290–320 °C, lower for pseudosecondary. The reported salinity span is near zero to 9.6 wt% NaCl equivalent. No AP50 row assignment.', 'study0.pdf',5,'pp. 12–13, Fig. 3')]
    table('growth',[dict(key='G'+str(i),related=r,place=p,first=f,second=g,kind=k,reading=text,file=file,
                         page=page,locator=locator) for i,(r,p,f,g,k,text,file,page,locator)in enumerate(growth,1)])

def parcels():
    import pyproj, shapely as sh, pyogrio.raw
    path=Path('lode116/anm.zip')
    assert sha(path.read_bytes())==next(r['sha256']for r in ref('Lavra-sources')if r['file']==path.as_posix())
    areas={int(t['fid']):t for t in ref('Lavra-areas') if t['site']}
    assert len(areas)==41779
    meta,ids,wkb,cols=pyogrio.raw.read(path,fids=sorted(areas),return_fids=True,force_2d=True,columns=['PROCESSO'])
    assert meta['crs']=='EPSG:4674' and set(ids)==set(areas)
    for fid,b in zip(ids,wkb):
        assert sha(b)==areas[fid]['geometry_sha256']
    geometry=sh.from_wkb(wkb)
    tree=sh.STRtree(geometry)
    rows=[t for t in read('stations') if not t['hold']]
    tr=pyproj.Transformer.from_crs(4326,4674,always_xy=True)
    points=sh.points(*tr.transform(*zip(*[(float(r['lon']),float(r['lat'])) for r in rows])))
    hits=tree.query(points,predicate='within')
    reverse=sh.STRtree(points).query(geometry,predicate='contains')
    assert set(zip(*hits))==set(zip(*reverse[::-1])) and hits.shape[1]==953
    matches=[]
    for i,j in sorted(zip(*hits)):
        t=areas[ids[j]]
        r=rows[i]
        matches.append(dict(key=r['key'],site=t['site'],fid=t['fid'],material=t['material'],phase=t['phase'],
                            station_list=r['substances'],km_to_marker=dist(r['lon'],r['lat'],t['lon'],t['lat'])))
    table('parcels',matches)

    # Falsification controls. Use *printed* coordinates only, with the AP trial kept distinct.
    test=ref('Artigas-brazil')[0]
    assert test['key']=='BRG-1' and test['hold']
    field=next(r for r in read('stations')if r['station']=='507107')
    trial=pyproj.Transformer.from_crs(32723,4326,always_xy=True).transform(658956,7754021)
    checks=[('Angico',float(test['lon']),float(test['lat']),31982),
            ('MF-0634',float(field['lon']),float(field['lat']),31983),
            ('AP-location-trial',*trial,31983)]
    for label,x,y,zone in checks:
        project=pyproj.Transformer.from_crs(4674,zone,always_xy=True)
        p=sh.Point(*tr.transform(x,y))
        site=sh.transform(p,project.transform,interleaved=False)
        coords=[(site.distance(sh.transform(geometry[i],project.transform,interleaved=False)),int(ids[i]))
                for i in tree.query(p.buffer(.05))]
        length,fid=min(coords)
        expected={'Angico':(46618,234.6),'MF-0634':(427,171.7),'AP-location-trial':(427,355.8)}
        assert not len(tree.query(p,predicate='within'))
        assert (fid,round(length,1))==expected[label]


    # Relative coordinates rounded to metres only for drawing the two small insets.
    examples=[]
    for key in ('MM-0127','MM-0122'):
        t=next(r for r in read('sheet') if r['key']==key)
        pt=sh.Point(*tr.transform(float(t['lon']),float(t['lat'])))
        a=pyproj.Transformer.from_crs(4674,31982,always_xy=True)
        centre=sh.transform(pt,a.transform,interleaved=False)
        for idx in tree.query(pt.buffer(.021)):
            g=sh.transform(geometry[idx],a.transform,interleaved=False)
            if g.distance(centre)>1200:continue
            title=areas[ids[idx]]
            clipped=g.intersection(sh.box(centre.x-1250,centre.y-1250,centre.x+1250,centre.y+1250))
            paths=[]
            for poly in sh.get_parts(clipped):
                if poly.geom_type!='Polygon':continue
                for ring in (poly.exterior,*poly.interiors):
                    paths.append('M'+' '.join(str(round(x-centre.x))+','+str(round(centre.y-y))for x,y in ring.coords)+'Z')
            hit=bool(geometry[idx].contains(pt))
            assert hit==g.contains(centre)
            examples.append(dict(key=key,site=title['site'],material=title['material'],fid=title['fid'],
                                 relation='Inside' if hit else 'Outside',edge_m=round(centre.distance(g.boundary),1),
                                 drawing=' '.join(paths)))
    table('boundaries',sorted(examples,key=lambda t:(t['key'],t['edge_m'],t['fid'])))



def crosswalk(rows,data):
    # Southern Brazil through the equatorial north. 1 km spans less than one cell.
    cells=defaultdict(list)
    def put(x,y,k,slot):
        if -76<x<-32 and -35<y<7:
            cells[math.floor(x*20),math.floor(y*20)].append((x,y,k,slot))
    for r in data['rows']:
        put(*r[:2],r[7],1)
    repeat=Counter()
    for i,x,y in data['extra']:
        repeat[i]+=1
        put(x,y,data['rows'][i][7],1+repeat[i])
    hits=[]
    for q in rows:
        if q['hold']:continue
        x,y=float(q['lon']),float(q['lat'])
        assert -75<x<-33 and -34<y<6
        i,j=math.floor(x*20),math.floor(y*20)
        pairs=[]
        for a in range(i-1,i+2):
            for b in range(j-1,j+2):
                for X,Y,k,slot in cells.get((a,b),[]):
                    km=dist(x,y,X,Y)
                    if km<=1:pairs.append((km,k,slot))
        for km,k,slot in sorted(pairs):
            hits.append(dict(key=q['key'],core=k,position=slot,km=km))
    table('nearby',hits)
    return hits


def build(data,original=False):
    if original:
        receipts()
        sheet()
        survey()
        parcels()
    fluids()
    rows=read('stations')
    assert len(rows)==len(set(r['key'] for r in rows))==10128
    assert len(set(r['station'] for r in read('review')))==826
    assert Counter(t['decision'] for t in read('review'))=={'GPS exposure':514,'No returned station':252,'Position method':60,'Municipality check':1}
    assert Counter(r['result'] for r in read('sheet'))=={'Conflict':2,'No resource row':3,'Silent in service':3,'Same active flag':11}
    assert len(read('rocks'))==530
    assert len(read('illustrations'))==5939
    live=[r for r in rows if not r['hold']]
    assert all(r['method'].startswith('GPS') and r['uf']==r['state'] and r['ibge']and not r['core']for r in live)
    assert len(live)==3947 and len(set((r['lon'],r['lat'])for r in live))==3901
    assert Counter(r['kind'] for r in live)=={'Face':1337,'Mine':515,'Quarry':1371,'Borrow pit':724}
    assert not any(r[7].startswith('AFB-') for r in data['rows'])
    nearby=crosswalk(rows,data)
    first={}
    for r in nearby:first.setdefault(r['key'],r)
    inside=defaultdict(set)
    for r in read('parcels'):inside[r['key']].add(r['site'])
    assert len(inside)==927 and len(inside.keys()-first.keys())==96
    assert sum(r['core'] in inside.get(k,()) for k,r in first.items())==486
    registry=[]
    for region in ['BR']+sorted(set(t['uf'] for t in rows if t['uf'])|{'DF',''}):
        all_rows=[t for t in rows if region=='BR' or t['uf']==region]
        placed=[t for t in all_rows if not t['hold']]
        registry.append(dict(key=region or 'unknown',screened=len(all_rows),core=sum(bool(r['core'])for r in all_rows),
                             held=sum(bool(r['hold']and not r['core'])for r in all_rows),mapped=len(placed),
                             unique=len(set((r['lon'],r['lat'])for r in placed)),with_note=sum(int(r['has_note'])for r in placed),
                             illustrated=sum(int(r['photo_count'])>0 for r in placed),
                             description_review=sum(bool(r['prior'])for r in placed),
                             no_occurrence=sum(not r['occurrence']for r in placed),
                             beyond=sum(r['key']not in first for r in placed),
                             in_title=sum(r['key'] in inside for r in placed),
                             missed=sum(r['key'] in inside and r['key'] not in first for r in placed),
                             outside_both=sum(r['key'] not in inside and r['key'] not in first for r in placed)))
    assert sum(t['screened']for t in registry[1:])==10128
    table('coverage',registry)
    # Test of the location convention only. The congress paper gives neither zone nor datum on p. 2.
    import pyproj
    x,y=pyproj.Transformer.from_crs(32723,4326,always_xy=True).transform(658956,7754021)
    station=next(t for t in rows if t['station']=='507107')
    assert station['core']=='SGB-74952'
    trial=dict(easting=658956,northing=7754021,assumed_crs='EPSG:32723',lon=round(x,8),lat=round(y,8),
               station=station['station'],km=dist(x,y,station['lon'],station['lat']))
    assert trial['km']==0.1848
    table('trial',[trial])
    br=next(t for t in ref('country-coverage')if t['code']=='BR')
    packed={t:read(t) for t in 'sources sheet rocks parcels boundaries fractions capao AP50 growth coverage review'.split()}
    names='station field uf municipality lon lat kind method hold core occurrence substances rocks registered photo_count has_note place_flag note row sheet polygon state'.split()
    packed['stations']=[names]+[[r[k]for k in names] for r in rows]
    packed['photos']=[[r['station'],r['illustration']]for r in read('illustrations')]
    packed['near']=[[r['key'],r['core'],r['km'],r['position']]for r in first.values()]
    packed.update(country=br,trial=trial)
    emit('.json',(json.dumps(packed,ensure_ascii=False,separators=(',',':'))+'\n').encode())
    print('Brazilian field stations and fluid evidence checked',registry[0])



def independence(data):
    """Optional second distance method, plus exact position IDs including extra points."""
    import numpy as np
    from scipy.spatial import cKDTree
    positions=[(t[0],t[1],t[7],1) for t in data['rows']]
    extra=Counter()
    for i,x,y in data['extra']:
        extra[i]+=1
        positions.append((x,y,data['rows'][i][7],extra[i]+1))
    def xyz(xy):
        x,y=np.deg2rad(xy).T
        return np.column_stack((np.cos(y)*np.cos(x),np.cos(y)*np.sin(x),np.sin(y)))
    tree=cKDTree(xyz([(x,y)for x,y,_,_ in positions]))
    rows=[q for q in read('stations')if not q['hold']]
    pts=xyz([(float(q['lon']),float(q['lat']))for q in rows])
    R=6371.0088
    pairs=set()
    for row,point,ids in zip(rows,pts,tree.query_ball_point(pts,2*np.sin(1.001/(2*R)))):
        for i in ids:
            km=round(float(2*R*np.arcsin(np.linalg.norm(point-tree.data[i])/2)),4)
            if km<=1:
                _,_,key,pos=positions[i]
                pairs.add((row['key'],key,pos,km))
    assert pairs=={(q['key'],q['core'],int(q['position']),float(q['km']))for q in read('nearby')}
    print(f'3D chord-distance check passed for {len(positions)} positions and {len(pairs)} contacts')

def verify(data,records,manifest,original):
    build(data,original)
    assert hashes()==manifest['faces_audits']
    assert all(t['site'] in records for t in read('parcels'))
    assert all(t['core'] in records for t in read('nearby'))
    assert all(t['core'] in records for t in read('stations') if t['core'])


if __name__=='__main__':
    from disc import public_data
    data=public_data()
    build(data,'--sources' in sys.argv)
    if '--spatial' in sys.argv:independence(data)
