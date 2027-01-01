"""Cross-read the published map, unlocated inventory, and fluid table."""
from collections import Counter,defaultdict
from pathlib import Path
import csv, hashlib, sys

def verify(data,rows,table):
    import yearbook as y
    world={r['code']:r for r in data['world']}
    assert len(world)==250 and world['XK']['reference']=='Natural Earth supplemental unit'
    assert all(v['reference']=='country-list' for k,v in world.items() if k!='XK')
    raw=table('Vugg-Yearbook.csv')
    book=data['yearbook']
    assert len(raw)==len(book['rows'])==len({r['entry'] for r in raw})==7964
    src={r['file']:r for r in table('Vugg-regional-sources.csv')}
    ids=defaultdict(set);placed=defaultdict(set);n=Counter()
    for line,v in zip(raw,book['rows'],strict=True):
        assert [line[k] for k in book['keys']]==list(map(str,v))
        assert line['source']==book['source']==y.doi and line['sha256']==src[y.source]['sha256']
        code=line['code'];fid=line['facility']
        assert code in world and line['entry'].startswith('FAC_'+fid+'_')
        n[code]+=1
        ids[code].add(fid)
        if line['site']:
            if fid in y.grove.PLACE:
                assert line['site']==y.grove.PLACE[fid] and code=='IL' and rows[line['site']][3]=='Israel'
                placed[code].add(fid)
                continue
            if fid in y.rift.PLACE:
                assert line['site']==y.rift.PLACE[fid] and code=='CV' and rows[line['site']][3]=='Cabo Verde'
                placed[code].add(fid)
                continue
            if fid in y.ghat.PLACE:
                assert code=='IN' and line['site']==y.ghat.PLACE[fid] and rows[line['site']][3]=='India'
                placed[code].add(fid)
                continue
            if fid in y.pamir.PLACE:
                assert code=='KG' and line['site']==y.pamir.PLACE[fid] and rows[line['site']][3]=='Kyrgyzstan'
                placed[code].add(fid)
                continue
            if fid in y.terrace.PLACE:
                assert code=='AR' and line['site']==y.terrace.PLACE[fid] and rows[line['site']][3]=='Argentina'
                placed[code].add(fid)
                continue
            if fid in y.emirates.PLACE:
                assert code in ('FI','AE') and line['site']==y.emirates.PLACE[fid] and rows[line['site']][3]=={'AE':'United Arab Emirates','FI':'Finland'}[code]
                placed[code].add(fid)
                continue
            if fid in y.austrian.PLACE:
                assert code=='AT' and line['site']==y.austrian.PLACE[fid] and rows[line['site']][3]=='Austria'
                placed[code].add(fid)
                continue
            if fid in y.wit.PLACE:
                assert code in ('ZA','ZW') and line['site']==y.wit.PLACE[fid] and rows[line['site']][3]=={'ZA':'South Africa','ZW':'Zimbabwe'}[code]
                placed[code].add(fid)
                continue
            if fid in y.tanami.PLACE:
                assert code=='AU' and line['site']==y.tanami.PLACE[fid] and rows[line['site']][3]=='Australia'
                placed[code].add(fid)
                continue
            if fid in y.matra.PLACE:
                assert code=='HU' and line['site']==y.matra.PLACE[fid] and rows[line['site']][3]=='Hungary'
                placed[code].add(fid)
                continue
            if fid in y.tanzania_sites.PLACE:
                assert code=='TZ' and line['site']==y.tanzania_sites.PLACE[fid] and rows[line['site']][3]=='Tanzania'
                placed[code].add(fid)
                continue
            if fid in y.pipe_sites.PLACE:
                assert line['site']==y.pipe_sites.PLACE[fid] and rows[line['site']][3]==line['country']
                placed[code].add(fid)
                continue
            if fid in y.reef_sites.PLACE:
                assert line['site']==y.reef_sites.PLACE[fid] and rows[line['site']][3]==line['country']
                placed[code].add(fid)
                continue
            if fid in y.maus.PLACE:
                assert code=='MX' and line['site']==y.maus.PLACE[fid] and rows[line['site']][3]=='Mexico'
                marked=rows[line['site']]
                assert line['commodity'] in (marked[4]+', '+marked[5]).split(', ')
                placed[code].add(fid)
                continue
            if fid in y.manto.PLACE:
                assert line['site']==y.manto.PLACE[fid] and fid.startswith('PER')
                assert rows[line['site']][3]==world[code]['source_label']=='Peru'
                placed[code].add(fid)
                continue
            if fid in y.orebody.PLACE:
                assert line['site']==y.orebody.PLACE[fid] and fid=='COL0034'
                assert rows[line['site']][3]==world[code]['source_label']=='Colombia' and line['form']=='Emerald'
                placed[code].add(fid)
                continue
            if fid in y.tarn.PLACE:
                assert line['site']==y.tarn.PLACE[fid] and fid[:3]==line['site'][4:7]
                assert rows[line['site']][3]==world[code]['source_label']
                placed[code].add(fid)
                continue
            if fid in y.rutile.PLACE:
                assert line['site']==y.rutile.PLACE[fid] and fid[:3]==line['site'][4:7]
                assert rows[line['site']][3]==world[code]['source_label']
                placed[code].add(fid)
                continue
            if fid in y.kafubu.PLACE:
                assert line['site']==y.kafubu.PLACE[fid] and fid[:3]==line['site'][4:7]
                assert rows[line['site']][3]==world[code]['source_label']
                placed[code].add(fid)
                continue
            if fid in y.erz.PLACE:
                assert code=='DE' and line['site']==y.erz.PLACE[fid] and data['regional'][line['site']]['country']=='Germany'
                placed[code].add(fid)
                continue
            if fid in y.fjord.PLACE:
                assert code=='NO' and line['site']==y.fjord.PLACE[fid] and data['regional'][line['site']]['country']=='Norway'
                placed[code].add(fid)
                continue
            if fid in y.kachin.PLACE:
                assert line['site']==y.kachin.PLACE[fid] and data['regional'][line['site']]['country']==world[code]['source_label']
                placed[code].add(fid)
                continue
            if fid in y.waikato.PLACE:
                assert code=='NZ' and line['site']==y.waikato.PLACE[fid] and data['regional'][line['site']]['country']=='New Zealand'
                placed[code].add(fid)
                continue
            if fid in y.nemunas.PLACE:
                assert line['site']==y.nemunas.PLACE[fid] and code=='LT' and rows[line['site']][3]=='Lithuania'
                placed[code].add(fid)
                continue
            if fid in y.belgium.PLACE:
                assert line['site']==y.belgium.PLACE[fid] and code=='BE' and rows[line['site']][3]=='Belgium'
                placed[code].add(fid)
                continue
            if fid in y.naito.PLACE:
                assert line['site']==y.naito.PLACE[fid] and code=='JP' and rows[line['site']][3]=='Japan'
                placed[code].add(fid)
                continue
            if fid in y.anas.PLACE:
                assert line['site']==y.anas.PLACE[fid] and code=='MN' and rows[line['site']][3]=='Mongolia'
                placed[code].add(fid)
                continue
            if fid in y.paro.PLACE:
                assert line['site']==y.paro.PLACE[fid] and code=='BT' and rows[line['site']][3]=='Bhutan'
                placed[code].add(fid)
                continue
            if fid in y.qin.PLACE:
                assert line['site']==y.qin.PLACE[fid] and code=='CN' and rows[line['site']][3]=='China'
                placed[code].add(fid)
                continue
            if fid in y.baksan.PLACEMENTS:
                assert line['site']==y.baksan.PLACEMENTS[fid] and data['regional'][line['site']]['country']==world[code]['source_label']
                placed[code].add(fid)
                continue
            if fid in y.forge.PLACEMENTS:
                assert line['site']==y.forge.PLACEMENTS[fid] and line['site'].startswith('GIO-')
                assert data['regional'][line['site']]['country']==world[code]['source_label']
                placed[code].add(fid)
                continue
            assert code in ('GL','LV','SB','FJ','TT','KG','NC','GB','BT','SI','HR','SK','RO','KZ','ZA')
            v=data['regional'][line['site']]
            if code=='ZA':assert y.veld.PLACEMENTS[fid]==line['site'] and v['country']=='South Africa'
            elif code=='KZ':
                assert {**y.kalba.PLACEMENTS,**y.sary.PLACEMENTS,**y.turgai.PLACEMENTS,**y.veld.PLACEMENTS}[fid]==line['site'] and v['country']=='Kazakhstan'
            elif code=='RO':
                assert y.carpath.PLACEMENTS[fid]==line['site'] and v['country']=='Romania'
            elif code=='SK':
                assert y.tatry.PLACEMENTS[fid]==line['site'] and v['country']=='Slovakia'
            elif code=='HR':
                assert y.adria.PLACEMENTS[fid]==line['site'] and v['country']=='Croatia'
            elif code=='SI':
                assert y.sava.PLACEMENTS[fid]==line['site'] and v['country']=='Slovenia'
            elif code=='BT':
                assert y.druk.PLACEMENTS[fid]==line['site'] and v['country']=='Bhutan'
            else:assert (v['bp'][7] if code=='GB' else v[code.lower()]['facility'])==fid
            placed[code].add(fid)
    assert sum(map(len,ids.values()))==6380 and len(ids)==163
    expected={'ZA':{k for k in y.veld.PLACEMENTS if k.startswith('ZAF')},'KZ':set(y.kalba.PLACEMENTS)|set(y.sary.PLACEMENTS)|set(y.turgai.PLACEMENTS)|{k for k in y.veld.PLACEMENTS if k.startswith('KAZ')},'RO':set(y.carpath.PLACEMENTS),'SK':set(y.tatry.PLACEMENTS),'HR':set(y.adria.PLACEMENTS),'SI':set(y.sava.PLACEMENTS),'BT':{'BTN0012','BTN0020','BTN0021'}|set(y.paro.PLACE),'GB':set(y.britpits.PLACED),'NC':set(y.survey_coasts.MATCHES),'KG':{'KGZ0018'},'GL':{'GRL0001','GRL0003'},'LV':set(y.latvia.placements),'SB':{'SLB0002'},'FJ':{'FJI0004'},'TT':set(y.island_licences.PLACEMENTS)}
    for code,group in ids.items():
        matches=group & (y.manto.PLACE.keys()|y.orebody.PLACE.keys()|y.tarn.PLACE.keys()|y.rutile.PLACE.keys()|y.grove.PLACE.keys()|y.rift.PLACE.keys()|y.ghat.PLACE.keys()|y.pamir.PLACE.keys()|y.terrace.PLACE.keys()|y.emirates.PLACE.keys()|y.wit.PLACE.keys()|y.austrian.PLACE.keys()|y.tanami.PLACE.keys()|y.matra.PLACE.keys()|y.tanzania_sites.PLACE.keys()|y.pipe_sites.PLACE.keys()|y.reef_sites.PLACE.keys()|y.maus.PLACE.keys()|y.nemunas.PLACE.keys()|y.belgium.PLACE.keys()|y.naito.PLACE.keys()|y.anas.PLACE.keys()|y.qin.PLACE.keys()|y.forge.PLACEMENTS.keys()|y.baksan.PLACEMENTS.keys()|y.waikato.PLACE.keys()|y.kafubu.PLACE.keys()|y.erz.PLACE.keys()|y.fjord.PLACE.keys()|y.kachin.PLACE.keys())
        if matches:expected.setdefault(code,set()).update(matches)
    assert dict(placed)==expected
    assert not any(k in rows for k in set().union(*ids.values()))
    bylabel={r['source_label']:code for code,r in world.items() if r['source_label']}
    exceptions={r['id']:r for r in table('Vugg-point-review.csv')}
    assert {key:r['point_code'] for key,r in exceptions.items()}==data['pointChanges']
    spatial=Counter()
    for key,r in rows.items():
        code=bylabel.get(r[3],'')
        if key in exceptions:
            d=exceptions[key]
            assert d['source_country']==r[3] and d['source_code']==code and r[:2]==[float(d['longitude']),float(d['latitude'])]
            assert d['point_code']!=code or not code
            code=d['point_code']
        assert not code or code in world
        spatial[code]+=1
    assert spatial['']==data['pointUnassigned']==6699
    assert spatial['JM']==536 and world['JM']['public_records']==548
    assert {k for k in exceptions if k.startswith(('JMQ-','JML-'))}=={f'JMQ-{i}'for i in (69,105,142,246,247,328,378,379)}
    assert spatial['BB']==30 and world['BB']['public_records']==31 and exceptions['BBQ-30']['reason']=='no interior match'
    assert spatial['IT']==11288 and world['IT']['public_records']==11319
    assert Counter(r['reason']for k,r in exceptions.items()if k.startswith('ITQ-'))=={'no interior match':6,'different label':5}
    assert spatial['CA']==23379 and world['CA']['public_records']==23578
    assert Counter(r['reason']for k,r in exceptions.items()if k.startswith('OAM-'))=={'no interior match':144}
    assert {k for k in exceptions if k.startswith(('HEM-','NPM-'))}=={'HEM-1013273','HEM-1017779','HEM-1021324'}
    assert Counter(r['reason']for r in exceptions.values())=={'no interior match':6681,'unlisted unit':18,
        'different label':1204,'source has no single label':2}
    assert Counter(r['reason']for k,r in exceptions.items()if k.startswith('GSJ-'))=={'no interior match':137}
    assert Counter(r['reason']for k,r in exceptions.items()if k.startswith('JGR-'))=={'no interior match':110}
    assert spatial['LT']==1970 and world['LT']['public_records']==1980
    assert spatial['BE']==296 and world['BE']['public_records']==310
    assert spatial['JP']==11758 and world['JP']['public_records']==12012
    assert spatial['IS']==2774 and world['IS']['public_records']==2950
    assert Counter(r['reason']for k,r in exceptions.items()if k.startswith('VGN-'))=={'no interior match':176}
    assert exceptions['ZAC-803']['source_code']=='ZA' and exceptions['ZAC-803']['point_code']==''
    assert spatial['AX']==1 and world['AX']['public_records']==6
    assert spatial['DM']==10 and {k for k in exceptions if k.startswith('DMQ-')}=={'DMQ-2','DMQ-9','DMQ-10','DMQ-12'}
    assert spatial['AQ']==10 and {k for k in exceptions if k.startswith('AQP-')}=={'AQP-11'}
    assert {k for k in exceptions if k.startswith('AWM-')}=={'AWM-22','AWM-23'}
    assert spatial['AW']==21 and world['AW']['public_records']==23
    # Reconcile the displayed totals independently of the source-label join.
    methods=(Path(__file__).resolve().parents[2]/'Vugg-methods.md').read_text(encoding='utf8')
    for count,label in [(sum(r['public_records'] for r in world.values()),'assigned public records'),
                        (sum(r['no_commodity'] for r in world.values()),'without any of the three commodity fields'),
                        (len(rows)-spatial[''],'public records have a usable map code')]:
        assert f'{count:,} {label}' in methods
    for code,d in world.items():
        assert (d['point_records'],d['yearbook_rows'],d['yearbook_ids'],d['placed_ids'],d['unplaced_ids'])==(
            spatial[code],n[code],len(ids[code]),len(placed[code]),len(ids[code]-placed[code]))
    assert spatial['GL']==13 and spatial['PR']==569
    # Keep 14 placed yearbook facilities separate from the deposit reference points.
    assert n['LV']==33 and sum(k.startswith('LV-') for k in rows)==14
    assert sum(k.startswith('LVB-') for k in rows)==589
    # The global outline moves two Latvian references into Estonia and gains six from Lithuania.
    inbound=Counter(r['source_code'] for r in exceptions.values() if r['point_code']=='LV')
    assert inbound=={'LT':6}
    assert world['LV']['public_records']==603 and spatial['LV']==603-2+inbound['LT']
    assert {k:r['point_code'] for k,r in exceptions.items() if k.startswith('LVB-')}=={'LVB-B2884':'EE','LVB-B1118':'EE'}
    empty={k for k,d in world.items() if not (d['public_records'] or d['point_records'] or d['yearbook_ids'])}
    missing={k for k,d in world.items() if not d['public_records']}
    assert empty=={'BV','GS','HM','VA'} and missing==empty|{'MC'}
    priority=methods.split('**Search priorities.**',1)[1].split('\n',1)[0]
    assert all('('+k+')' in priority for k in missing)
    readme=(Path(__file__).resolve().parents[2]/'README.md').read_text(encoding='utf8')
    assert f'**{len(empty)}** reference labels empty across all three views' in readme
    assert f'**{len(missing)}** remain on the gap list after' in readme
    assert world['WF']['public_records']==world['WF']['point_records']==1 and world['WF']['yearbook_ids']==0
    lv=table('Vugg-Latvia.csv')
    areas=table('Vugg-Latvia-areas.csv')
    assert len(lv)==33 and {r['facility']:r['note'] for r in lv}==data['latvia']
    assert len(areas)==len({r['feature'] for r in areas})==4464
    assert Counter(r['kind'] for r in areas)=={'licence':504,'limit':3960}
    assert len({r['deposit'] for r in areas})==1352
    assert sum(r['geometry_valid']=='False' for r in areas)==32
    assert [r['feature'] for r in areas if r['in_broad_range']=='False']==['geoserver_limitu_apjomi.192157']
    bysite=defaultdict(dict)
    for r in areas:
        assert r['sha256']==src[r['file']]['sha256']
        assert bool(r['selected_wkt'])==bool(r['company'])==bool(r['selected_for'])
        if r['selected_for']:
            assert r['geometry_valid']==r['in_broad_range']=='True'
            assert r['start']<='2024.01.01' and r['end']>='2024.12.31'
            group=bysite[r['selected_for']]
            assert r['kind'] not in group
            group[r['kind']]=r
    assert set(bysite)==placed['LV'] and len(bysite)==14
    for r in lv:
        fid=r['facility']
        z,=[v for v in raw if v['facility']==fid]
        assert (r['name'],r['site'],r['entry'],r['record'])==(z['name'],z['site'],z['entry'],z['record'])
        if not r['site']:
            assert not (r['longitude'] or r['latitude'] or r['licence'] or r['limit'])
            continue
        assert float(r['parish_share'])>.9 and len(bysite[fid])==2
        x,y0=map(float,(r['longitude'],r['latitude']))
        assert rows[r['site']][:4]==[x,y0,r['local_name'],'Latvia']
        d=data['regional'][r['site']]
        assert {k:str(v) for k,v in d['lv'].items()}==r
        assert 0<d['lvMap']['overlap']<=100 and all(0<t<220 for t in d['lvMap']['marker'])
        for kind,a in bysite[fid].items():
            assert a['feature'].split('.')[-1]==r[kind]
            assert (a['material'],a['company'],a['deposit'])==(r['material'],r['holder'],r['deposit'])
            assert float(a['west'])<x<float(a['east']) and float(a['south'])<y0<float(a['north'])
    assert rows['LV-2'][4]=='Clays' and data['regional']['LV-2']['lv']['deposit']=='B250'
    assert rows['LV-36'][4]=='Dolomite' and 'LV-31' not in rows
    if '--sources' in sys.argv:
        import shapely as sh,json,subprocess
        snapshot={}
        for a in areas:
            file=a['file']
            if file not in snapshot:snapshot[file]=json.loads(Path(file).read_bytes())['features']
            feature=snapshot[file][int(a['ordinal'])-1]
            orig=feature['properties']
            assert feature['id']==a['feature'] and orig['numurs']==a['deposit'] and orig['nosaukums']==a['name']
            assert orig['izrakteni']==a['material'] and orig['beigu_datums']==a['end'] and orig['sakuma_datums']==a['start']
            assert str(orig['ir_derigs'])==a['valid_flag'] and str(orig.get('licence_id',orig.get('limits_id')))==a['document_id']
            shape=sh.geometry.shape(feature['geometry'])
            assert tuple(float(a[k]) for k in ['west','south','east','north'])==shape.bounds
            assert str(shape.is_valid)==a['geometry_valid']
            if a['selected_for']:
                point=rows[y.placements[a['selected_for']]]
                assert orig['adresats_nosaukums']==a['company'] and shape.contains(sh.Point(*point[:2]))
                assert sh.equals_exact(shape,sh.from_wkt(a['selected_wkt']),0)
        pdf=subprocess.check_output(['pdftotext','-f','67','-l','67','-layout','-enc','UTF-8','lv-schwenk.pdf','-']).decode()
        assert 'Māla karjers Caunes atrodas māla atradnē Brocēni II' in pdf and '46,97 ha' in pdf
        rebuilt={}
        y.latvia.register(lambda *args,**kwargs:None,lambda name,items:rebuilt.update({name:items}),y.entries())
        for name,items in rebuilt.items():
            for actual,expected in zip(table(name),items,strict=True):
                assert all(value==('' if expected.get(k) is None else str(expected[k])) for k,value in actual.items())
    sites=table('Vugg-Greenland.csv')
    assert {r['site'] for r in sites}=={'GL-1','GL-2','GL-3'}
    for r in sites:
        t=rows[r['site']]
        assert r['sha256']==src[r['file']]['sha256'] and t[:5]==[float(r['longitude']),float(r['latitude']),r['name'],'Greenland',r['commodity']]
    ions=table('Vugg-Ivigtut.csv')
    assert [{k:str(v) for k,v in d.items()} for d in data['ivigtut']]==ions
    assert Counter(r['host'] for r in ions)==dict(quartz=4,cryolite=6,fluorite=5,siderite=2)
    assert ions[11]['F']=='69 981' and ions[11]['Cl']=='92 147' and ions[16]['SO4']=='<14'
    assert ions[1]['F']=='522 663' and ions[12]['charge_ratio']=='0.4'
    for i,r in enumerate(ions,1):
        assert int(r['row'])==i
        digest=hashlib.sha256('|'.join(r[k] for k in y.ivigtut.fields).encode()).hexdigest()
        assert digest==r['fingerprint']
    if '--sources' in sys.argv:
        # Read the input in source order, irrespective of derived row order.
        raw_by_line={int(d['record']):d for d in raw}
        with open(y.source,encoding='utf-8-sig',newline='') as f:
            for i,r in enumerate(csv.DictReader(f),2):
                if r['Feature Type']=='Mines and Quarries':
                    d=raw_by_line.pop(i)
                    assert all(r[key]==d[k] for k,key in y.fields.items())
                else:assert i not in raw_by_line
        assert not raw_by_line
        coverage,changes,review=y.spatial(list(rows.values()),list(world.values()))
        assert coverage==spatial and changes==data['pointChanges']
        assert {d['id']:{k:str(v) for k,v in d.items()} for d in review}==exceptions
        import subprocess
        def page(file,j):
            return ' '.join(subprocess.check_output(['pdftotext','-f',str(j),'-l',str(j),'-layout','-enc','UTF-8',str(y.folder/file),'-'],
                             stderr=subprocess.DEVNULL).decode().split())
        assert '63,01067 N / 50,32063 W' in page('geus18.pdf',80)
        assert '66°33’N' in page('white.pdf',42) and '52°10’W' in page('white.pdf',42)
        assert "61°14'N, 48°10'W" in page('iv91.pdf',6)
        assert "61 °12'N, 48°11 'W" in page('iv99.pdf',9)
        with Path('../../Vugg-inclusion-chemistry.csv').open(encoding='utf-8-sig',newline='') as f:
            analytes=[r for r in csv.DictReader(f) if r['source']=='Kohler07']
        assert len(analytes)==132
        for a in analytes:
            d=ions[int(a['locator'].split()[-1])-1]
            assert a['reported_text']==d[a['analyte']] and a['sample']==d['sample'] and not a['numeric_value']
        assert not any(r['source']=='Kohler07' for r in table('Vugg-broth-checks.csv'))
    print(f'Reconciled {sum(map(len,ids.values())):,} facility IDs, {len(exceptions):,} position exceptions, {len(areas):,} Latvian features, Greenland survey references and 17 grouped fluid rows.')
