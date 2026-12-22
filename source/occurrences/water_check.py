"""Audit the six non-MARHYS layers against original tables. Run from source/occurrences.
Checks stored concentrations at their actual display precision. No imports from the atlas parsers.
"""
import csv, gzip, hashlib, json, math, re, struct, zipfile
from collections import Counter, defaultdict
from pathlib import Path
import xlrd, openpyxl

out=Path('../..')
def read(f,enc='utf-8-sig'):
    with open(f,encoding=enc,newline='') as fp:yield from csv.DictReader(fp)
def number(x):
    try:
        v=float(x)
        if math.isfinite(v):return v
    except (ValueError,TypeError):pass
def positive(v):
    return number(v) is not None and float(v)>0
def audit():
    app=json.loads(gzip.decompress(Path('catalog.gz').read_bytes()))
    sources=json.loads(Path('sources.json').read_bytes())
    keys=set(app['keys'])
    stored=defaultdict(dict)
    for x,y,name,code,t,ph,src,data in app['fluids']:
        assert code not in stored[src]
        stored[src][code]=(x,y,name,t,ph,data)
    counts=defaultdict(Counter)
    units=defaultdict(dict)
    frequencies=defaultdict(Counter)
    def match(s,code,lon,lat,label,t,ph,data):
        c=counts[s]
        c['examined']+=1
        x,y=number(lon),number(lat)
        if x is None or y is None or abs(y)>90 or abs(x)>180 or x==y==0:
            c['position']+=1
            return
        vals={k:float(format(float(v),'.5g')) for k,v in data.items() if positive(v)}
        if not vals:
            c['empty']+=1
            return
        expect=(round(x,5),round(y,5),label,t,ph,vals)
        actual=stored[s].pop(str(code),None)
        assert actual==expect,(s,code,actual,expect)
        c['checked']+=1
        c['cells']+=len(vals)
        c['temperature']+=t is not None
        c['pH']+=ph is not None
        frequencies[s].update(vals.keys())
    # Historic spring spreadsheet. Select by heading, independently of column offsets.
    w=xlrd.open_workbook('../thermal/springs2.xls').sheet_by_index(0)
    hdr=w.row_values(0)
    for k,v in zip('Ca Cl CO3 K Mg Na SiO2 SO4'.split(),'Ca²⁺ Cl¯ CO₃²¯ K¯ Mg²⁺ Na SiO₂ SO₄²¯'.split()):
        units['Spring'][k]=v+' mg/L'
    cols={k:hdr.index(v.split()[0]) for k,v in units['Spring'].items()}
    for j in range(1,w.nrows):
        r=w.row_values(j)
        match('Spring',j+1,(r[0]+180)%360-180,r[1],str(r[4]),r[7] if positive(r[7]) else None,None,{k:r[n] for k,n in cols.items()})
    wb=openpyxl.load_workbook('argonne.xlsx',read_only=True,data_only=True)
    rows=iter(wb['All Data'].values)
    fields=next(rows)
    cols={k:i for i,f in enumerate(fields) if (k:={'PO4(P)':'P','H2S':'sulfide'}.get(f,f)) in keys}
    units['Geo']={k:fields[i]+' mg/L' for k,i in cols.items()}
    for j,r in enumerate(rows,2):
        m=dict(zip(fields,r))
        t,ph=m['Temperature(C)'],m['pH']
        match('Geo',j,m['Longitude'],m['Latitude'],str(m['Name'] or m['State'] or 'Geothermal compilation')+' · source '+str(m['Data Source']),
              round(t,2) if isinstance(t,(int,float)) and -3<=t<=600 else None,
              round(ph,2) if isinstance(ph,(int,float)) and 0<=ph<=14 else None,
              {k:r[i] for k,i in cols.items() if isinstance(r[i],(int,float))})
    wb.close()
    # Decode fixed-width dBASE records directly inside the downloaded zip, without OGR.
    with zipfile.ZipFile('USGS_NPWGDv3_shape.zip') as z, z.open(next(f for f in z.namelist() if f.endswith('.dbf'))) as f:
        total,start,size=struct.unpack_from('<IHH',f.read(32),4)
        pos=1
        columns={}
        for _ in range((start-33)//32):
            raw=f.read(32)
            name=raw[:11].strip(b'\0').decode()
            columns[name]=slice(pos,pos+raw[16])
            pos+=raw[16]
        assert pos==size and f.read(1)==b'\r'
        names={k:{'sulfide':'S','Fe':'FeTot','SiO2':'Si'}.get(k,k) for k in keys}
        units['Brine']={k:v+' mg/L' for k,v in names.items() if v in columns}
        for _ in range(total):
            r=f.read(size)
            assert r[:1]==b' ' and len(r)==size
            def get(k):return r[columns[k]].strip().decode('utf8')
            title=', '.join(v for v in [get('BASIN'),get('STATE')] if v not in ('','Unknown','-9999'))
            t,ph=number(get('TEMP_R')),number(get('PH'))
            match('Brine',int(get('IDUSGS')),get('LONGITUDE'),get('LATITUDE'),title or 'U.S. produced water',
                  round((t-32)*5/9,2) if t is not None and -5<t<1000 else None,ph if ph and 0<ph<=14 else None,
                  {k:r[columns[names[k]]] for k in units['Brine']})
    meta,body=Path('pore.tab').read_text(encoding='utf8').split('*/')
    coords={hole:(x,y) for hole,y,x in re.findall(r'(122-\d+[A-Z]) \* LATITUDE: ([-\d.]+) \* LONGITUDE: ([-\d.]+)',meta)}
    table=csv.DictReader(body.strip().splitlines(),delimiter='\t')
    for col in table.fieldnames[7:]:
        k=col.split()[0].replace('[SO4]2-','SO4').replace('Cl-','Cl')
        if k in keys:units['Pore'][k]=col
    for r in table:
        match('Pore',r['Sample label'],*coords[r['Event']],'Exmouth Plateau · '+r['Depth sed [m]']+' m depth',None,number(r['pH']),
              {k:r[field] for k,field in units['Pore'].items()})
    # Recover each unique, uncensored concentration. Multiple different values remain unresolved.
    for s in ('Well','Mine'):
        well=s=='Well'
        points=defaultdict(set)
        groups=defaultdict(lambda:defaultdict(set))
        for r in read('BemidjiWellMetadata.csv' if well else 'Silverton_CQ_sites.csv','cp1252' if well else 'utf8'):
            if well:points[r['USGS_Site_ID']].add((r['Dec_Long_NAD83'],r['Dec_Lat_NAD83']))
            else:points[r['site_name'],r['site_type']].add((r['long'],r['lat']))
        for r in read('BemidjiGroundwaterWellData.csv' if well else 'Silverton_CQ_data.csv','cp1252' if well else 'utf8'):
            if well:
                if r['QUAL'] or r['Sample_Type'] not in {'PUMPED','BAILED'}:continue
                site=r['USGS_Site_ID']
                code=r['Unique_ID']+' · '+r['Collection_Date']
                field,v,u=r['Constituent'],r['Value'],r['Unit']
                if field=='DO' and u!='mg/L':continue
            else:
                if r['censor_bool']!='FALSE':continue
                site=(r['site_name'],r['site_type'])
                code=r['EPA_site_ID']+' · '+r['date']
                field,v,u=r['param'],r['result'],r['units']
            k={'Si':'SiO2','DO':'O2','PO4':'P'}.get(field,field) if well else ('SiO2' if field=='Si' else field)
            if k not in keys|{'pH'} or not positive(v):continue
            if k!='pH':assert units[s].setdefault(k,field+' '+u)==field+' '+u
            groups[site,code][k].add(float(v))
        for (site,code),g in groups.items():
            xy=next(iter(points[site])) if len(points[site])==1 else (None,None)
            v={k:min(a) for k,a in g.items() if len(a)==1}
            label='Bemidji oil-spill study · '+site if well else ' · '.join(site)
            match(s,code,*xy,label,None,v.pop('pH',None),v)
    ingredients={(r['source'],r['proxy']):r for r in read(out/'Vugg-ingredients.csv')}
    results=[]
    for s,c in counts.items():
        assert not stored[s] and c['checked'] and units[s]==app['fields'][s],s
        for k in keys:
            v=ingredients[s,k]
            assert frequencies[s][k]==int(v['positive_records']) and units[s].get(k,'')==v['reported_field_and_unit'],(s,k)
        src=sources[s]
        for item in src['files']:
            assert hashlib.sha256(Path(item['file']).read_bytes()).hexdigest()==item['sha256']
        results.append([s,*[c[k] for k in ('examined','position','empty','checked','cells','temperature','pH')],
                        src['lookup'],src['url'],' | '.join(f['file']+' '+f['sha256'] for f in src['files'])])
        print(s,c)
    assert len(results)==6
    return results

if __name__=='__main__':
    rows=audit()
    with (out/'Vugg-water-check.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f)
        w.writerow('source source_rows_or_filtered_groups missing_invalid_or_ambiguous_position no_positive_tracked_field checked_records positive_cells temperatures pH locator citation inputs_sha256'.split())
        w.writerows(rows)
