"""Recount MARHYS HF records, retaining the workbook row behind each exclusion."""
from collections import Counter, defaultdict
from math import isfinite
import openpyxl

def review(catalog, source, write, sha):
    path='marine.xlsx'
    digest=sha(path)
    assert any(f['file']==path and f['sha256']==digest for f in source['files'])
    keys=catalog['keys']
    fields=catalog['fields']['Vent']
    stored={int(r[3]):r for r in catalog['fluids'] if r[6]=='Vent'}
    assert len(stored)==sum(r[6]=='Vent' for r in catalog['fluids'])
    totals=Counter()
    incomplete=Counter()
    invalid=defaultdict(list)
    held=[]
    counts=Counter()
    wb=openpyxl.load_workbook(path,read_only=True,data_only=True)
    try:
        sheet=wb['Tabelle1']
        rows=iter(sheet.iter_rows(max_col=121,values_only=True))
        headings=[next(rows) for _ in range(14)]
        names,units=headings[11:13]
        assert names[25:28]==('Sample type','Latitude','Longitude')
        aliases={'SiO2':'Si','SO4':'∑SO4','sulfide':'∑H2S','P':'∑PO4'}
        columns={k:names.index(aliases.get(k,k)) for k in keys if aliases.get(k,k) in names}
        assert fields=={k:f'{names[j]} {units[j]}' for k,j in columns.items()}
        for n,r in enumerate(rows,15):
            if r[25]!='HF':continue
            vals={k:r[j] for k,j in columns.items()
                  if isinstance(r[j],(float,int)) and isfinite(r[j]) and r[j]>0}
            totals.update(vals.keys())
            try:lat,lon=map(float,r[26:28])
            except (TypeError,ValueError):
                counts['missing']+=1
                incomplete.update(vals.keys())
                continue
            if not (-90<=lat<=90 and -180<=lon<=180 and (lat or lon)):
                for k in vals:invalid[k].append(n)
                assert abs(lat)>90, (n,lat,lon)
                held.append([n,r[4],r[26],r[27],'Latitude outside ±90°',' | '.join(vals),source['url'],digest])
                continue
            if not vals:
                counts['no_positive']+=1
                continue
            s=stored.pop(n)
            assert s[:2]==[round(lon,5),round(lat,5)] and s[7]=={k:float(format(v,'.5g')) for k,v in vals.items()},n
            counts['mapped']+=1
    finally:
        wb.close()
    assert not stored and (counts['missing'],len(held),counts['no_positive'],counts['mapped'])==(445,27,108,4209)
    assert len(invalid)==12
    def ingredients():
        for k in keys:
            numeric=totals[k]-incomplete[k]
            excluded=invalid.get(k,[])
            yield [k,fields.get(k,''),totals[k],incomplete[k],numeric,len(excluded),numeric-len(excluded),
                   ' | '.join(map(str,excluded)),source['url'],digest]
    write('Vugg-vent-review.csv','proxy reported_field_and_unit positive_HF missing_coordinate numeric_coordinates invalid_coordinates mapped_positive excluded_excel_rows citation workbook_sha256',ingredients())
    write('Vugg-vent-held.csv','excel_row field raw_latitude raw_longitude reason positive_proxies citation workbook_sha256',held)
    print('MARHYS HF',counts,'invalid positions',len(held),'affected proxies',len(invalid))
    return digest
