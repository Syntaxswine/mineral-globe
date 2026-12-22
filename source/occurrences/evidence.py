"""Source-specific parsing for cores, inclusions, and modern water chemistry."""
import csv,io,re,json,math
from collections import defaultdict,Counter
from pathlib import Path

def table(fn):
    meta,data=Path(fn+'.tab').read_text(encoding='utf8').split('*/')
    return meta,list(csv.reader(io.StringIO(data.strip("\r\n")),delimiter='\t'))

def number(v):
    try:return float(v) if math.isfinite(float(v)) else None
    except (ValueError,TypeError):return None

def extra_sites(add_site,items):
    cases={}
    for r in csv.DictReader(open('cases.csv',encoding='utf-8-sig')):
        cases[r['id']]=r
        add_site(r['longitude'],r['latitude'],r['name'],r['region'],'Case',r['id'],[r['key']])
        items[r['key']]['sites'][-1][2]=r['label']
    _,a=table('hmc')
    assert a[0][6:]==['Arg [%]','LMC [%]','HMC [%]','Dol [%]']
    for n,row in enumerate(a[1:],1):
        # Retain measurements by sample, including depth, at the reported hole position.
        found=[key for idx,key in enumerate(['aragonite','calcite','HMC','dolomite'],6) if (number(row[idx]) or 0)>0]
        if not found:continue
        add_site(row[2],row[1],'Great Australian Bight · '+row[5]+' m below seafloor','Australia','ODP',row[4]+' · row '+str(n),[','.join(found)])
        for idx,key in enumerate(['aragonite','calcite','HMC','dolomite'],6):
            if key in found:items[key]['sites'][-1][2]=a[0][idx]+' = '+row[idx]
    return cases

def extra_fluids(fluid,fields,keys,loc):
    meta={r['USGS_Site_ID']:loc(r['Dec_Long_NAD83'],r['Dec_Lat_NAD83']) for r in csv.DictReader(open('BemidjiWellMetadata.csv',encoding='cp1252'))}
    groups=defaultdict(lambda:defaultdict(set))
    fields['Well']={}
    for r in csv.DictReader(open('BemidjiGroundwaterWellData.csv',encoding='cp1252')):
        if r['Sample_Type'] not in ('PUMPED','BAILED') or r['QUAL'] or (number(r['Value']) or 0)<=0:continue
        orig=r['Constituent']
        k={'Si':'SiO2','DO':'O2','PO4':'P'}.get(orig,orig)
        if k not in keys and k!='pH':continue
        if k=='O2' and r['Unit']!='mg/L':continue
        if k!='pH':
            label=orig+' '+r['Unit']
            assert fields['Well'].setdefault(k,label)==label
        groups[(r['Unique_ID'],r['USGS_Site_ID'],r['Collection_Date'])][k].add(float(r['Value']))
    for (uid,site,date),data in groups.items():
        vals={k:next(iter(v))for k,v in data.items()if len(v)==1}
        ph=vals.pop('pH',None)
        fluid('Well',meta[site],'Bemidji oil-spill study · '+site,uid+' · '+date,None,ph,vals)
    meta,a=table('pore')
    coords={id:loc(x,y) for id,y,x in re.findall(r'(122-\d+\w) \* LATITUDE: ([-.\d]+) \* LONGITUDE: ([-.\d]+)',meta)}
    ix={k:j for j,k in enumerate(['Cl','Mg','Ca','Sr','Ba','Li','Na','K','Rb','SO4','SiO2','Fe','Mn'],7)if k in keys}
    fields['Pore']={k:a[0][j]for k,j in ix.items()}
    for r in a[1:]:
        fluid('Pore',coords[r[0]],'Exmouth Plateau · '+r[2]+' m depth',r[1],None,number(r[4]),
              {k:number(r[j]) for k,j in ix.items()if (number(r[j]) or 0)>0})
    # Group only within the same site, type, EPA ID and date. Drop censored and ambiguous results.
    sites=defaultdict(set)
    for r in csv.DictReader(open('Silverton_CQ_sites.csv')):
        sites[(r['site_name'],r['site_type'])].add((r['long'],r['lat']))
    days=defaultdict(lambda:defaultdict(set))
    for n,r in enumerate(csv.DictReader(open('Silverton_CQ_data.csv')),2):
        if r['censor_bool']!='FALSE' or (number(r['result']) or 0)<=0:continue
        k={'Si':'SiO2'}.get(r['param'],r['param'])
        if k in keys or k=='pH':
            assert r['units']==('SU' if k=='pH' else 'mg/L')
            days[(r['site_name'],r['site_type'],r['EPA_site_ID'],r['date'])][k].add(float(r['result']))
    fields['Mine']={}
    for (name,kind,code,date),data in days.items():
        where=sites[name,kind]
        if len(where)!=1:continue
        vals={k:next(iter(v))for k,v in data.items()if len(v)==1}
        ph=vals.pop('pH',None)
        fields['Mine'].update({k:('Si' if k=='SiO2' else k)+' mg/L' for k in vals})
        fluid('Mine',loc(*next(iter(where))),name+' · '+kind,code+' · '+date,None,ph,vals)

def trapped(items):
    results=[]
    for a in items.values():a['trapped']=[]
    def add(k,src,ref,label,kind,obs,th=None,sal=None):
        assert k in items
        items[k]['trapped'].append(len(results))
        results.append([k,src,str(ref),label,kind,obs,number(th),number(sal)])
    for j,fn in enumerate(['microthermometry','petrography']):
        with open('BearLodgeFLINC_'+fn+'.csv',encoding='cp1252',errors='replace',newline='') as f:
            for n,r in enumerate(csv.DictReader(f),2):
                for k in ('quartz','calcite','fluorite','barite'):
                    if k not in r['Host_Mineral'].lower():continue
                    items[k]['inclusion'][j]+=1
                    if r.get('AssemblageType')=='primary':items[k]['inclusion'][2]+=1
                    add(k,['BL-T','BL-P'][j],n,' · '.join(filter(None,[r['Sample_ID'],r['Area'],r.get('Inclusion_ID')])),
                        r.get('AssemblageType') or 'unclassified',r['Host_Mineral']+' · '+r['Phases'],r.get('Th_Total'))
    _,a=table('920191')
    assert a[0][19].startswith('Th ')
    for n,r in enumerate(a[1:],1):
        add({'quarz':'quartz'}.get(r[8],r[8]),'Brothers',n,' · '.join(r[4:7]),{'P':'primary','S':'secondary'}[r[15]],
            'Event '+r[0]+' · Tm '+(r[17] or '—')+' °C · re-equilibration '+(r[14] or '—'),r[19])
    _,a=table('925165')
    assert 'total, average' in a[0][21] and a[0][25].startswith('Sal')
    for n,r in enumerate(a[1:],1):
        add(r[0].lower(),'YGX-T',n,r[4],{'PFI':'primary','SFI':'secondary'}[r[1][:3]],r[1]+' · '+r[5]+' · n='+r[6],r[21],r[25])
    _,a=table('925158')
    for n,r in enumerate(a[1:],1):
        add('quartz','YGX-I',n,r[0],'bulk analysis','mg/L · '+' · '.join(k+' '+v for k,v in zip(['K','Na','Ca','Mg','F','Cl','SO4'],r[1:8])))
    _,a=table('925163')
    for n,r in enumerate(a[1:],1):
        host=r[1].split()[0].lower()
        add({'quarrz':'quartz','cassitirite':'cassiterite'}.get(host,host),'YGX-G',n,r[0],'gas step',
            'Step '+r[2]+' · CO2 '+r[4]+'% · CH4 '+r[5]+'% · N2 '+r[6]+'% · H2O '+r[7]+'%')
    for r in csv.DictReader(open('huwniki.csv',encoding='utf-8-sig')):
        obs='g/L · '+' · '.join(k+' '+r[k+'_g_L']+' (n='+r[k+'_n']+')' for k in ['K','Mg','SO4'])
        add('halite','Huwniki','Table '+r['table']+' point '+r['point'],r['sample'],r['category'],obs)
    return results
