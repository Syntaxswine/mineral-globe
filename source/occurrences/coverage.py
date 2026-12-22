"""Measure coverage of named occurrences and same-record ingredient proxies."""
import csv, io, json, re, sys, zipfile, unicodedata, math, gzip
from functools import lru_cache
from collections import Counter, defaultdict
from pathlib import Path
sys.path.insert(0,'../deps')
import pyogrio, numpy as np, openpyxl, xlrd
import evidence

spec=json.loads(Path('vugg.json').read_text(encoding='utf8'))
audit=json.loads(Path('audit.json').read_text(encoding='utf8'))
parent={'haidingerite':'pharmacolite','tincalconite':'borax','pararealgar':'realgar',
        'meta-autunite':'autunite','metatorbernite':'torbernite','metazeunerite':'zeunerite'}
assert len(spec)==184 and {k for k,v in spec.items() if not v[2]}==set(parent)
@lru_cache(maxsize=75000)
def norm(s):
    return ''.join(c for c in unicodedata.normalize('NFKD',s.casefold()) if c.isalnum())
aliases={norm(k):k for k in spec if k!='HMC'}
aliases.update(celestite='celestine',baryte='barite',lollingite='loellingite',
               niccolite='nickeline',kottigite='koettigite',
               highmgcalcite='HMC',highmagnesiumcalcite='HMC',sulphur='native_sulfur')
for k in spec:
    if k.startswith('native_'): aliases[k[7:]]=k
groups={'feldspar','tourmaline','apatite','wolframite','apophyllite','stilbite','heulandite',
        'thomsonite','chabazite','tennantite','tetrahedrite','lepidolite','amosite','crocidolite'}
members={}
for group,subtypes in {
    'chabazite':'Ca Na K Sr Mg','thomsonite':'Ca Sr','heulandite':'Ca Na K Sr Ba','stilbite':'Ca Na',
}.items():
    for suffix in subtypes.split():members[norm(group+'-'+suffix)]=group
for name in ['Fluorapophyllite-(K)','Hydroxyapophyllite-(K)','Fluorapophyllite-(Na)']:
    members[norm(name)]='apophyllite'
aliases.update(members)
raw_keys=set().union(*(set(v[2] or {}) for v in spec.values()))
def needed(k):
    family=spec[k][1]
    sulfur={'sulfate':'SO4','sulfide':'sulfide','native':'elemental S'}
    return [sulfur[family] if a=='S' else a for a in (spec[k][2] or {})]
keys=sorted(set().union(*(set(needed(k))for k in spec))|{'Ge','Y'})
items={k:dict(formula=v[0],family=v[1],requires=v[2],need=needed(k),parent=parent.get(k),
              group=k in groups,changes=k in audit['changed'],sites=[],samples=[],refs=[],scenarios=[],
              inclusion=[0,0,0],omitted=0,partial=[])for k,v in spec.items()}
def loc(x,y):
    try:x,y=float(x),float(y)
    except (ValueError,TypeError):return None
    if abs(x)<=180 and abs(y)<=90 and (x!=0 or y!=0):return [round(x,5),round(y,5)]
def names(text):
    return {aliases[norm(s)]:s.strip() for s in (text or '').split(',') if norm(s) in aliases}
sites=[]
unmapped=[]
def read_med():
    # Keep only leaf localities, skip meteorite finds, never borrow a parent's position.
    with open('tbl_locality.csv',encoding='utf8') as f:
        meteorites={r[2]for r in (line.split('\t')for line in f)if r[4]=='1'}
    with open('MED_export.csv',encoding='utf8') as f:
        assert next(f).strip().endswith('MED_minerals_at_loc')
        for line in f:
            mid,med,leaf,url,short,full,gps,origin,_,_,_,reported=line.rstrip('\r\n').split('\t')
            if leaf!='1' or origin!='mindat' or mid in meteorites or not reported:continue
            y,x=gps.split(',')
            place=full.strip('"').replace('""','"')
            country=place.rsplit(', ',1)[-1]
            if country=='USA':country='United States'
            if loc(x,y):add_site(x,y,place,country,'MED',mid,[reported])
            else:
                for k,raw in names(reported).items():
                    items[k]['omitted']+=1
                    unmapped.append([k,mid,place,raw,url])
def add_site(x,y,name,country,source,ref,fields):
    co=loc(x,y)
    if not co:return
    matches={}
    for idx,ls in enumerate(fields):
        parsed=({k:k for k in ls.split(',')} if source in {'Case','ODP'} else names(ls))
        for k,label in parsed.items():matches.setdefault(k,[idx,label])
    if not matches:return
    i=len(sites)
    sites.append([*co,(name or 'Unnamed').strip(),(country or 'Unspecified').strip(),source,str(ref)])
    for k,(col,label) in matches.items():
        items[k]['sites'].append([i,col,label])
def read_mrds():
    with zipfile.ZipFile('mrds.zip') as z:
        stream=io.TextIOWrapper(z.open('mrds.csv'),encoding='latin1',newline='')
        for r in csv.DictReader(stream):
            add_site(r['longitude'],r['latitude'],r['site_name'],r['country'],'MRDS',r['dep_id'],[r['ore'],r['gangue']])
def read_other():
    with open('../of2009-1034_data/VMS.tab',encoding='mac_roman',newline='') as f:
        for i,r in enumerate(csv.reader(f,delimiter='\t'),1):
            add_site(r[13],r[9],r[0],r[4].replace(chr(16),'').replace('Guatamala','Guatemala'),'VMS',i,[r[40]])
    for layer in ['pCu_deps_pros','sedCu_deps_pros']:
        m,_,_,v=pyogrio.raw.read(next(Path('..').glob('sir*/*.gdb')),layer=layer,read_geometry=False,
                                  columns=['GMRAP_ID','Name','Country','Longitude','Latitude','Minerals'])
        for row in zip(*v):
            d=dict(zip(m['fields'],row))
            add_site(d['Longitude'],d['Latitude'],d['Name'],d['Country'],layer.split('_')[0],d['GMRAP_ID'],[d['Minerals']])
    for locality,url,ls in audit['refs']:
        for key in {aliases.get(norm(s))for s in ls}-{None}:items[key]['refs'].append([locality,url])
    for scenario,ls in audit['scenarios'].items():
        for k in ls:
            if k in items:items[k]['scenarios'].append(scenario)
def positive(x):
    return isinstance(x,(int,float)) and math.isfinite(x) and x>0
# Original source units remain display-only. No conversion to simulator ppm.
fluids=[]
entries=defaultdict(list)
fluid_fields={}
def fluid(source,coords,label,ref,temp,ph,vals):
    if not coords or not vals:return
    entries[source].append([*coords,label,str(ref),temp,ph,vals])
def marine():
    w=openpyxl.load_workbook('marine.xlsx',read_only=True,data_only=True).active
    rows=iter(w.iter_rows(max_col=121,values_only=True));headers=[next(rows) for i in range(14)]
    head= list(headers[11]); units=headers[12]
    conv={'SiO2':'Si','SO4':'∑SO4','sulfide':'∑H2S','P':'∑PO4'}
    ix={k:head.index(conv.get(k,k)) for k in keys if conv.get(k,k) in head}
    fluid_fields['Vent']={k:str(head[i])+' '+str(units[i]) for k,i in ix.items()}
    for n,r in enumerate(rows,15):
        if r[25]!='HF':continue
        vals={k:r[i] for k,i in ix.items() if positive(r[i])}
        t,ph=r[32],r[36]
        fluid('Vent',loc(r[27],r[26]),str(r[4] or r[3] or 'Vent fluid')+' · '+str(r[1])+' · ref '+str(r[21]),n,
              round(t,2) if isinstance(t,(float,int)) and -3<=t<=600 else None,
              round(ph,2) if isinstance(ph,(float,int)) and 0<=ph<=14 else None,vals)
def springs():
    w=xlrd.open_workbook('../thermal/springs2.xls').sheet_by_index(0)
    ix={'Ca':25,'Cl':32,'CO3':34,'K':39,'Mg':43,'Na':49,'SiO2':58,'SO4':60}
    assert [w.cell_value(0,i) for i in ix.values()]==['Ca²⁺','Cl¯','CO₃²¯','K¯','Mg²⁺','Na','SiO₂','SO₄²¯']
    fluid_fields['Spring']={k:w.cell_value(0,i)+' mg/L' for k,i in ix.items()}
    print('Spring headers',fluid_fields['Spring'])
    for i in range(1,w.nrows):
        r=w.row_values(i)
        vals={k:r[j] for k,j in ix.items() if positive(r[j])}
        fluid('Spring',loc((r[0]+180)%360-180,r[1]),str(r[4]),i+1,r[7] if positive(r[7]) else None,None,vals)
def geothermal():
    w=openpyxl.load_workbook('argonne.xlsx',read_only=True,data_only=True)['All Data']
    rows=iter(w.values)
    head=list(next(rows))
    conv={'sulfide':'H2S','P':'PO4(P)'}
    ix={k:head.index(conv.get(k,k)) for k in keys if conv.get(k,k) in head}
    fluid_fields['Geo']={k:head[i]+' mg/L' for k,i in ix.items()}
    for n,r in enumerate(rows,2):
        vals={k:r[j] for k,j in ix.items() if positive(r[j])}
        t,ph=r[7:9]
        fluid('Geo',loc(r[4],r[3]),str(r[1] or r[5] or 'Geothermal compilation')+' · source '+str(r[0]),n,
              round(t,2) if isinstance(t,(int,float)) and -3<=t<=600 else None,
              round(ph,2) if isinstance(ph,(int,float)) and 0<=ph<=14 else None,vals)
def brines():
    f=next(Path('.').glob('US*/*.shp'))
    hdr=set(pyogrio.read_info(f)['fields'])
    conv={'SiO2':'Si','sulfide':'S','Fe':'FeTot'}
    ix={k:conv.get(k,k) for k in keys if conv.get(k,k) in hdr}
    fluid_fields['Brine']={k:field+' mg/L' for k,field in ix.items()}
    print('Brine fields',list(ix))
    m,_,_,v=pyogrio.raw.read(f,read_geometry=False,columns=['IDUSGS','LATITUDE','LONGITUDE','STATE','BASIN','PH','TEMP_R',*ix.values()])
    cols={k:i for i,k in enumerate(m['fields'])}
    for row in zip(*v):
        data=dict(zip(cols,row))
        vals={k:float(data[field]) for k,field in ix.items() if data[field]>0 and math.isfinite(data[field])}
        ph,t=data['PH'],data['TEMP_R']
        label=', '.join(s for s in (data['BASIN'],data['STATE'])if s and s not in ('-9999','Unknown'))
        fluid('Brine',loc(data['LONGITUDE'],data['LATITUDE']),label or 'U.S. produced water',data['IDUSGS'],
              round((float(t)-32)*5/9,2) if -5<t<1000 else None,float(ph) if 0<ph<=14 else None,vals)
def match_fluids():
    recipes=defaultdict(list)
    for k,v in items.items():
        if v['need']:recipes[tuple(sorted(v['need']))].append(k)
    for source,rows in entries.items():
        print(source,len(rows))
        for r in rows:
            matches=[k for recipe,ks in recipes.items() if all(a in r[6] for a in recipe) for k in ks]
            i=len(fluids)
            fluids.append([*r[:6],source,{k:float(f'{x:.5g}') for k,x in r[6].items()}])
            for k in matches:items[k]['samples'].append(i)
    # Keep one-missing-field records for unsupported recipes. Never add these to full counts.
    for k,a in items.items():
        if a['samples'] or len(a['need'])<2:continue
        need=set(a['need'])
        a['partial']=[n for n,r in enumerate(fluids)if len(need.difference(r[7]))==1]
def finish():
    out=[]
    for k,a in items.items():
        occ=[sites[s[0]] for s in a['sites']]
        src=Counter(s[4] for s in occ)
        samples=[fluids[n] for n in a['samples']]
        count=Counter(s[6] for s in samples)
        countries={s[3] for s in occ if s[3]!='Unspecified'}
        a['us']=sum(s[3] in ['United States','United States of America','USA','United States (USA)'] for s in occ)
        a['regions']=len(countries)
        a['tp']=sum(r[4] is not None and r[5] is not None for r in samples)
        out.append([k,a['formula'],a['family'],len(occ),a['us'],len(countries),src['MRDS'],src['VMS'],src['pCu'],src['sedCu'],
                    len(a['refs']),a['parent'] or '',', '.join(a['need']),len(samples),count['Vent'],count['Spring'],count['Brine'],a['tp'],
                    *a['inclusion'],a['group'],a['changes'],', '.join(a['scenarios']),src['MED'],a['omitted'],
                    count['Geo'],sum(norm(n[2]) in members for n in a['sites']),src['ODP'],src['Case'],count['Pore'],count['Mine'],
                    len(a['partial']),len(a['trapped']),sum(trapped[j][4]=='primary' for j in a['trapped']),
                    len(set(tuple(v[:2])for v in occ)),len(set(tuple(v[:2])for v in samples)),count['Well'],bool(samples and count['Well']==len(samples))])
    with open('../../Vugg-coverage.csv','w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f)
        w.writerow('vugg_id formula family mapped_reports US_reports region_labels MRDS VMS porphyry sedimentary curated_lists transformation_parent required_proxies all_fields_records vent_HF spring_areas US_produced_water with_T_and_pH Bear_Lodge_microthermometry Bear_Lodge_petrography Bear_Lodge_primary broad_label ingredient_change_vs_checkout scenario_targets MED_mapped MED_unmapped geothermal_compilation group_member_reports core_samples case_records pore_water Silverton_site_days one_missing_if_no_full host_analysis_rows primary_classified_rows mapped_coordinates all_fields_coordinates Bemidji_wells only_Bemidji'.split())
        w.writerows(out)
    sc=json.loads(Path('scenario-source.json').read_text(encoding='utf8'))
    catalog=dict(items=items,sites=sites,fluids=fluids,fields=fluid_fields,keys=keys,anchors=audit['anchors'],
                 trapped=trapped,cases=cases,scenarios={k:{x:a.get(x)for x in ['initial','anchor','sources','expects_species']}for k,a in sc['scenarios'].items()})
    Path('catalog.json').write_text(json.dumps(catalog,ensure_ascii=True,separators=(',',':'),allow_nan=False),encoding='utf8')
    with open('unmapped.csv','w',newline='',encoding='utf-8-sig') as f:
        w=csv.writer(f)
        w.writerow(['vugg_id','mindat_id','locality','reported_name','url'])
        w.writerows(unmapped)
    Path('catalog.gz').write_bytes(gzip.compress(Path('catalog.json').read_bytes(),compresslevel=4,mtime=0))
    print('Site records',len(sites),Counter(s[4] for s in sites),Counter(s[3] for s in sites).most_common(5))
    print('Fluid records',len(fluids),Counter(s[6] for s in fluids))
    print('no sites',[k for k,a in items.items()if not a['sites']])
    for n in (3,13,14,15,16,17):print(n,sum(bool(a[n])for a in out),sum(a[n]for a in out))
if __name__=='__main__':
    read_mrds();read_other();read_med()
    cases=evidence.extra_sites(add_site,items)
    trapped=evidence.trapped(items)
    marine();springs();brines();geothermal()
    evidence.extra_fluids(fluid,fluid_fields,keys,loc)
    match_fluids();finish()
    from direct import refresh
    refresh()
