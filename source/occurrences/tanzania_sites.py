"""Pure Earth TSIP. Field assessment points, not pit centroids."""
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path
import re, subprocess
D=Path("portal77")
P=Path("portal76")
ROOT=Path("../..")
def url(f):
    return Path(str(f)+'.url').read_text(encoding="utf8").strip()
@lru_cache(None)
def pdf(f):
    return subprocess.check_output(["pdftotext","-layout",str(f),"-"]).decode().replace("\r","").split("\f")
def parse():
    blocks=[]
    for page,left in enumerate([45,44,45,45,43,42,43,42,44,42,45,44,44,44,42,43],19):
        lines=pdf(D/'tsip.pdf')[page-1].splitlines()
        first=7 if page==28 or page>=30 else 10
        for line in lines:
            if not line.strip() or 'Site Name' in line or 'FUNDED' in line or 'APPENDIX' in line or line.strip()=='ID':continue
            if 'TZ-' in line:
                blocks.append([page,[],[],[],[]])
            _,ids,names,positions,labels=blocks[-1]
            ids.append(line[:first].strip())
            names.append(line[first:left].strip())
            if re.match('-[0-9.]|^- +',line[left:]):
                lat,lon,label=line[left:].split(None,2)
                positions.extend([lat,lon])
                labels.append(label)
            elif len(positions)==2 and positions[0]=='-':
                positions[0]+=line[left:].split()[0]
    for page,ids,names,(lat,lon),labels in blocks:
        key=''.join(ids)
        assert re.fullmatch('TZ-[0-9]+',key), (page,key)
        yield key, page,' '.join(' '.join(names).split()),lat,lon,' '.join(labels[0].split())

def geography():
    import shapely as s, json
    layers=[]
    for kind in ('districts',):
        features=json.loads((D/(kind+'.json')).read_bytes())['features']
        shapes=[s.geometry.shape(d['geometry']) for d in features]
        layers.append((s.STRtree(shapes),[d['properties']['shapeName'] for d in features]))
    def check(x,y):
        pt=s.Point(float(x),float(y))
        return tuple(' / '.join(names[i] for i in tree.query(pt,predicate='within')) for tree,names in layers)
    return check

PLACE={'TZA0012':'AFR-TZA003','TZA0023':'AFR-TZA003','TZA0024':'AFR-TZA018','TZA0035':'AFR-TZA014'}
receivers={1475,1666,1668,1905,4047,4048}
ambiguous={1868:'Goldfield extent',3830:'Locality only',4124:'Two sites together',5030:'Plant or mine unresolved',
    5038:'Repeated fractional digits in latitude and longitude. Check original GPS.'}
def screen():
    data=list(parse())
    main={k:(page,n,y,x,label) for k,page,n,y,x,label in data if page<=27}
    assert len(main)==187 and len(data)==267
    echo={}
    for k,page,n,y,x,label in data[187:]:
        assert main[k][1:4]==(n,y,x) and k not in echo
        echo[k]=page
    counts=Counter((x,y)for _,_,y,x,label in main.values() if 'Mining' in label)
    geo=geography()
    out=[]
    for k,(page,n,y,x,label) in main.items():
        if 'Mining' not in label:continue
        i=int(k[3:])
        district,=geo(x,y)
        why='Assessment point'
        if i in receivers:why='River, gulf or village'
        elif counts[x,y]>1:why='Shared coordinate'
        elif i in ambiguous:why=ambiguous[i]
        elif not district or 'district' in n.lower() and district.split()[0].lower() not in n.lower() or i in (2147,2171,2274,2507):
            why='Check district and date'
        site='TSP-'+str(i) if why=='Assessment point' else ''
        out.append(dict(key=k,site=site,page=page,name=n,latitude=y,longitude=x,district=district,
            gold='Gold' if 'gold' in n.lower() else '',industry=label.split(' ',1)[1].lstrip('- '),
            repeat=echo.get(k,''),decision=why,source=url(D/'tsip.pdf')+'#page='+str(page)))
    return out

# 2019 IPIS PNG. Read at native resolution in pixels from the upper left.
# Graticule ticks along top (30..35 E) and left (2..5 S). Nearest 0.01 degree.
ticks=[[1279,3514,5748.5,7983,10218,12453],[2300,4534.5,6769,9004]]
def locate(x,y):
    import numpy as np
    return tuple(round(float(np.polyval(np.polyfit(t,range(v,v+len(t)),1),p))*sgn,2)
                 for p,t,v,sgn in zip((x,y),ticks,(30,2),(1,-1)))
MAP=P/'tza-map.png'
SURVEY=P/'tzsurvey.pdf'
def areas():
    geo=geography()
    for n,x,y,r,count in [(1,6981,6168,'Nyambula',1),(2,9265,5732,'Maganzo',4)]:
        lon,lat=locate(x,y)
        district,=geo(lon,lat)
        yield dict(site=f'TDF-{n}',name=r+' · alluvial diamond area',longitude=lon,latitude=lat,district=district,
                   left_px=x,top_px=y,survey_sites=count,source=url(MAP),report=url(SURVEY)+'#page=32')
def register(put,links):
    for f in [D/'tsip.pdf',D/'districts.json',MAP,SURVEY]:
        links[f.as_posix()]=url(f)
    for r in screen():
        if not r['site']:continue
        put(r['site'],'TSP',float(r['longitude']),float(r['latitude']),'Tanzania',r['district'],r['name'],
            'Mining assessment · 2018 report',r['gold'],'','',r['source'],r['gold'],file=(D/'tsip.pdf').as_posix(),
            locator=f"Pure Earth · Appendix I · {r['key']} · PDF p. {r['page']}",
            position='Assessment location. Datum and pit unknown. District from 2021 screen. '+('Gold named.' if r['gold'] else 'Product unspecified.'))
    for r in areas():
        put(r['site'],'TDF',r['longitude'],r['latitude'],'Tanzania',r['district'],r['name'],
            'Field area · 2017–18 survey','Diamond','','Alluvial',r['report'],'Diamond',file=MAP.as_posix(),
            locator=f"IPIS – International Peace Information Service vzw · §3.3.2 · {r['survey_sites']} surveyed site(s)",
            position='WGS84 map symbol extent midpoint · approximate, kilometre scale. No pit IDs.',references=r['source'])
