"""Survey evidence, source-defined IDs and decisions about placing a marker.
Run from source/occurrences via mines.py. Keep the survey tables beside this file.
"""
import csv
import gzip
import hashlib
import json
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path
from inventory_inputs import INPUTS

ATTR='Source: IPIS – International Peace Information Service vzw'
OPEN='https://ipisresearch.be/home/maps-data/open-data/'
DESC='https://www.data.gouv.fr/datasets/base-des-installations-classees-icpe'
def digest(name):
    return hashlib.sha256(Path(name).read_bytes()).hexdigest()

def regions():
    import pyogrio, shapely as sh
    meta,_,geo,attrs=pyogrio.raw.read('/vsizip/'+Path('ne-units.zip').resolve().as_posix(),columns=['ISO_A2_EH'])
    assert meta['crs']=='EPSG:4326'
    land={k:sh.union_all(sh.from_wkb(geo[attrs[0]==k])) for k in ['CF','CD','FR','YT','JE','GG','IM','GP']}
    for g in land.values():sh.prepare(g)
    return land

def ipis(put,table,land):
    import shapely as sh
    visits=[];sites=[]
    for cc,iso,label,total,n in [('caf','CF','Central African Republic',914,360),('cod','CD','Congo (Kinshasa)',7419,3469)]:
        file=cc+'_mines_opendata.csv'
        source=digest(file)
        seen=set()
        by=defaultdict(list)
        with open(file,encoding='utf-8-sig',newline='') as stream:
            for i,r in enumerate(csv.DictReader(stream),2):
                pid=r['pcode']
                assert pid.startswith(cc+'mine') and pid[-5:].isdigit()
                assert r['id'] not in seen
                seen.add(r['id'])
                assert r['source'] in ('ipis','thirdparty') and r['visit_onsite'] in ('1','0')
                date.fromisoformat(r['visit_date'])
                p=sh.from_wkb(r['geom'])
                assert p.geom_type=='Point' and sh.get_srid(p)==4326
                assert max(abs(float(r['longitude'])-p.x),abs(float(r['latitude'])-p.y))<=.000005001
                by[pid].append((i,r))
        assert (len(seen),len(by))==(total,n)
        for pid,obs in sorted(by.items()):
            for key in ['longitude','latitude','name','location_origin']:
                assert len({r[key] for i,r in obs})==1
            latest=sorted(obs,key=lambda t:(t[1]['visit_date'],int(t[1]['id'])),reverse=True)
            _,a=latest[0]
            x,y=map(float,[a['longitude'],a['latitude']])
            ok=land[iso].contains(sh.Point(x,y))
            assert ok==(pid!='codmine02871')
            key=cc.upper()+'-'+pid[-5:]
            items=[];terms=[];primary=set()
            for ordinal,r in latest:
                row=dict(id=r['id'],source=r['source'],visit_date=r['visit_date'],visit_onsite=r['visit_onsite'],
                         work_units=r['n_pits' if iso=='CD' else 'n_chantiers'],exploitation=r.get('exploitation',''),
                         mineral_origin=r.get('mineral_origin',''))
                for k in ('m1','m2','m3'):
                    other=r.get(k+'_specify','')
                    text=r[k]
                    if text and text!='other':terms.append(text.capitalize())
                    if other:terms.append(other)
                    row[k]=text
                    row[k+'_specify']=other
                if r['m1']:primary.add((r['m1'],row['m1_specify']))
                row.update(record=ordinal)
                visits.append(dict(site=key,pcode=pid,**row,region=r['province' if iso=='CD' else 'prefecture'],
                                   district=r['territoire' if iso=='CD' else 'sousprefecture'],
                                   file=file,sha256=source,attribution=ATTR))
                items.append(row)
            goods=', '.join(dict.fromkeys(terms))
            onsite=sum(a['visit_onsite']=='1' for a in items)
            assert a['location_origin'] in ('gps','approx')
            rec=dict(site=key,pcode=pid,name=a['name'],country=label,longitude=a['longitude'],latitude=a['latitude'],
                     location_origin=a['location_origin'],observations=len(items),onsite=onsite,
                     third_party=sum(r['source']=='thirdparty' for r in items),first_date=items[-1]['visit_date'],
                     last_date=items[0]['visit_date'],reported=goods,different_primary=int(len(primary)>1),
                     decision='mapped' if ok else 'held · DRC label, Burundi polygon. Verify original survey.',
                     file=file,source=INPUTS[file],dictionary=INPUTS['ipis-'+cc+'.pdf'],sha256=source,attribution=ATTR)
            sites.append(rec)
            if not ok:continue
            regions_seen=list(dict.fromkeys(r['province' if iso=='CD' else 'prefecture'] for i,r in latest))
            loc='GPS' if a['location_origin']=='gps' else 'Approximate'
            put(key,cc.upper(),x,y,label,' / '.join(regions_seen),a['name'],
                'Survey · includes on-site' if onsite else 'Survey · remote only',goods,'','',OPEN,goods,
                locator='IPIS · '+pid,file=file,aliases=pid,
                position=loc+' · latest known position repeated across visits',survey=rec,observations=items)
    assert len(visits)==8333 and len(sites)==3829
    for row in visits+sites:
        assert not any(str(v).lstrip().startswith(('=','+','@')) for v in row.values())
    table('Vugg-IPIS-sites.csv',sites)
    table('Vugg-IPIS-visits.csv',visits)

def icpe(put,table,land,inventory):
    """Assemble same-day sources by S3IC, never by company or commune."""
    import shapely as sh
    from pyproj import Transformer
    geo='icpe-20190928.geojson.gz'
    detail='icpe_detail.json.gz'
    hashes=digest(geo),digest(detail)
    assert json.loads(Path('fr-icpe-cat.json').read_bytes())['license']=='fr-lo'
    assert '20190928T000000Z%20icpe.geojson.gz' in Path('fr-arch.html').read_text('utf8')
    with gzip.open(geo) as f:points=json.load(f)
    assert points['crs']['properties']['name'].endswith('CRS84')
    index={f['properties']['code_s3ic']:(i,f) for i,f in enumerate(points['features'],1)}
    assert len(index)==len(points['features'])==51200
    existing={int(k[4:]):k for k in inventory if k.startswith(('BFC-','FGE-'))}
    assert len(existing)==623
    grouped={}
    with gzip.open(detail) as f:rows=json.load(f)
    assert len(rows)==52284
    for i,r in enumerate(rows,1):
        items=[(j,s) for j,s in enumerate(r.get('details') or [],1) if s['rubrique']=='2510']
        if not items:continue
        id=r['id']
        assert id not in grouped and id!='0000.00000'
        grouped[id]=i,r,items
    assert len(grouped)==4165
    tr=Transformer.from_crs(2154,4326,always_xy=True)
    def canon(t):return t.replace('"',"'").replace('–','-').replace('\x96','-')
    audit=[];decision=Counter()
    for id,(ordinal,r,items) in sorted(grouped.items()):
        rows1=[(j,s) for j,s in items if s['ali'] in ('1','1a','1b')]
        number=int(id.replace('.',''))
        old=existing.get(number,'')
        pos,f=index.get(id,('',None))
        d=f['properties'] if f else {}
        x,y=f['geometry']['coordinates'] if f else ('','')
        quality=d.get('lib_precis','')
        agreement=('exact' if r['nom']==d['nom_ets'] else 'punctuation' if canon(r['nom'])==canon(d['nom_ets']) else 'different') if d else ''
        if not rows1:why='other or unspecified subdivision'
        elif old:why='existing inventory ID candidate'
        elif not f:why='no matching point'
        elif quality!='Coordonnées précises':why='insufficient precision'
        elif agreement=='different' or r['nom']=='Nom non-publiable':why='identity check'
        elif r['etat_activite']=='En construction':why='construction'
        else:
            assert f['geometry']['type']=='Point' and d['epsg']==2154 and d['precis_loc']==2
            x1,y1=tr.transform(d['x'],d['y'])
            assert max(abs(x-x1),abs(y-y1))<.00000501
            why='mapped' if land['FR'].contains(sh.Point(x,y)) else 'outside map interior'
        decision[why]+=1
        code='ICPE-'+str(number).zfill(10) if why=='mapped' else ''
        published=[]
        for j,s in items:
            fields=dict(item=j,section=s['ali'].strip(),status=s['etat_activite'],
                        authorised=s['date_autorisation'],regime=s['regime_autorise'],
                        volume=s['volume'],unit=s['unite'])
            audit.append(dict(s3ic=id,site=code,decision=why,candidate=old,detail_row=ordinal,**fields,
                              establishment=r['etat_activite'],geo_row=pos,precision=quality,
                              name_comparison=agreement,commune=d.get('nomcommune',''),insee=d.get('cd_insee',''),
                              x_2154=d.get('x',''),y_2154=d.get('y',''),longitude=x,latitude=y,
                              geo_sha256=hashes[0],detail_sha256=hashes[1]))
            if s['ali'] in ('1','1a','1b'):published.append(fields)
        if not code:continue
        state={'En fonctionnement':'Operating at entry','En cessation d\'activité':'Cessation at entry'}[r['etat_activite']]
        # A regulatory facility can span several workings or have mixed subrow status.
        put(code,'ICPE',x,y,'France',d['num_dep'],d['nomcommune']+' · '+id,
            state,'','','',DESC,'',locator='2019-09-28 · S3IC '+id+' · 2510',file=detail,sourceRow=ordinal,
            locality=d['nomcommune'],position=quality,aliases=id+' '+d['cd_insee'],
            icpe=dict(id=id,geo=pos,detail=ordinal,insee=d['cd_insee'],x=d['x'],y=d['y'],
                      comparison=agreement,status=r['etat_activite'],entries=published))
    assert len(audit)==4697 and decision['mapped']==2078
    table('Vugg-ICPE.csv',audit)

def bukuka_aids():
    """Finding aids, not the unseen plans, reports or sample registers."""
    import html,re
    out=[]
    def add(file,section,uid,terms,summary,limit):
        text=Path(file).read_text('utf8')
        if section=='Горно-геологические условия':
            part,=[p for p in text.splitlines() if '7858' in p and '1344' in p]
        elif section=='history':
            part,=[p for p in re.findall(r'<p>(.*?)</p>',text,re.S) if '23 февраля' in p]
        else:
            rows=re.findall(r'<tr\b[^>]*>(.*?)</tr>',text,re.S)
            if section==1:assert len(rows)==1
            part=rows[section-1]
        flat=' '.join(html.unescape(re.sub(r'<[^>]*>',' ',part)).split())
        assert all(key in flat for key in terms),(file,section)
        out.append(dict(reference=uid,locator=section if isinstance(section,str) and section!='history' else 'История' if section=='history' else 'HTML table row '+str(section),
                        finding=summary,qualification=limit,url=INPUTS[file],file=file,sha256=digest(file),
                        text_sha256=hashlib.sha256(flat.encode('utf8')).hexdigest()))
    add('buk-report.html',2,'Росгеолфонд · 309229 / 1955',['309229','Щеголихин','Яцевило','Букукинского','1.07.1955','M-50-30'],
        'Yu. I. Shchegolikhin and V. V. Yatsevilo • GKZ wolframite reserve calculation as of 1 July 1955 • sheet M-50-30.',
        'Catalogue only. Seek drawings and sections, if present. This predates the 1964 publication and cannot identify the modern samples.')
    add('literature/islands/buk-info.html','Горно-геологические условия','Недра ДВ · 7858 / ГКЗ 1344',
        ['Щеголихин','Яцевило','1 июля 1955','инв. № 7858','протокол № 1344 от 23.08.1956'],
        'A second index cites inventory 7858 and USSR GKZ approval protocol 1344 of 23 August 1956. Authors, subject and reserve date suggest the report catalogued as 309229.',
        'Secondary synopsis. The inventory system is unspecified. Seek annexed plans under both numbers. No pit or sample key verified.')
    add('buk-fund.html','history','ГАЗК · Р-153',['23 февраля 1960','июне 1960','Букука'],
        'The regional finding aid dates the decision to stop mining to 23 February 1960 and liquidation to June 1960.',
        'Administrative milestones. The last extraction date and the conflicting 1959 closure account are unresolved.')
    add('buk-opisi.html',2,'Р-153 · inventory 1',['1935-1955','Годовые отчеты'],
        'Annual operations and capital reports, 1935–55.',
        'Search for annual working plans. The specimen code 3/56 alone does not establish a collection year.')
    add('buk-opisi.html',3,'Р-153 · inventory 2',['1942-1960','Производственный','Антонова Гора','Белуха'],
        'Production and planning files, 1942–60. Includes geological parties for Antonova Gora and Belukha.',
        'Look for mid-1950s working plans and pit numbers. A Bukuka pit index is not described.')
    for n in (1,2):
        add(f'buk-op{n}.html',1,'Р-153 · inventory '+str(n)+' · item list',['№ фонда','Листов'],
            'The legacy archive returned a table header with no item rows.',
            'No file number or volume inspected. An empty legacy page does not establish an empty collection.')
    # GAZK inventories. Check the call number, date and folio count independently of
    # the page position. The index has historical spelling variants and near-names.
    def file_record(source,row,fond,inv,case,year,leaves,term,description,limit):
        file=f'portal78/{source}.html'
        cells=re.findall(r'<td\b[^>]*>(.*?)</td>',re.findall(r'<tr\b[^>]*>(.*?)</tr>',Path(file).read_text('utf8'),re.S)[row-1],re.S)
        cols=[' '.join(html.unescape(re.sub(r'<[^>]*>',' ',c)).split()) for c in cells]
        assert cols[:5]==['Ф',str(fond),str(inv),str(case),''] and cols[6:]==[year,str(leaves)],cols
        add(file,row,f'ГАЗК · Ф. {fond} · Оп. {inv} · Д. {case}',[term],
            f'{year} · {leaves} '+('leaf' if leaves==1 else 'leaves')+'. '+description,limit)
    file_record('nera',2907,210,1,2130,'1915',1,'План Букукинского рудника',
        'Plan of the Bukuka mine.','Index only. Seek the legend, dated revisions and grid. A pit number may change between editions.')
    file_record('nera',2908,210,1,2131,'1913',1,'на горе «Букука»',
        'Exploration plan on Mount Bukuka.','No scan examined. Exploration marks need a survey tie to later workings.')
    file_record('f31',8375,31,1,4144,'1916',266,'планы эскизов горных работ Букукунского',
        'Schneider reports and working sketches. The catalogue spells the tungsten mine Букукунского and also names Sushaniki.',
        'Spelling lead only. Check the title block before attributing a sketch to Bukuka.')
    file_record('f31',8376,31,1,4145,'1916',230,'Букукинского и Соктуйского',
        'Wolframite prospecting around Bukuka and Soktui.','Two mines. Check individual field sheets before assigning a locality.')
    file_record('f17',97,17,2,32,'1917-1919',177,'на Букукинском месторождении',
        'Exploration, extraction and mine administration.','The catalogue does not identify a particular working.')
    file_record('f31',2681,31,2,861,'1911',20,'Букукинским рудником',
        'Production correspondence.','A file date does not date the start of mining.')
    file_record('f31',2690,31,2,864,'1912',160,'в горе Букука',
        'Tungsten exploration rights on Mount Bukuka.','No completed workings demonstrated.')
    file_record('nera',2547,210,1,1772,'1916 - 1919',303,'Букуке и Шерловой горе',
        'Wolframite shipment files for Bukuka and Sherlovaya Gora.','Do not assign combined quantities to Bukuka.')
    file_record('nera',2654,210,1,1879,'1917',25,'Букукинского месторождения',
        'Wolframite concentrate extraction budget.','An estimate cannot establish output.')
    file_record('nera',2583,210,1,1808,'1916 - 1917',14,'ссыльнокаторжных',
        'Exiled prisoners working at the tungsten mine.','Index description. Work locations and individual accounts uninspected.')
    file_record('nera',2607,210,1,1832,'1916 - 1917',338,'мобилизации бурят',
        'Mobilisation of Buryats for military service and assignment to work at the mine.','File scope only. No worker counts inferred.')
    file_record('f105',146,105,2,74,'1918',175,'18.05.1918',
        'Staffing and assistance documents dated 18 May.','The description also covers Kavakovsk gold operations.')
    file_record('nera',2939,210,1,2161,'1917',4,'на Букукинском руднике',
        'Accident file at the mine.','Check the working name inside the file.')
    file_record('nera',2931,210,1,2153,'1917',30,'на Букукинском прииске',
        'Accident file with the label прииск.','Do not assume the same working or the same accident as file 2161.')
    return out

def register(put,table,inventory):
    import mayotte
    table('Vugg-Bukuka-catalogue.csv',bukuka_aids())
    land=regions()
    ipis(put,table,land)
    icpe(put,table,land,inventory)
    mayotte.register(put,table,land['YT'])
