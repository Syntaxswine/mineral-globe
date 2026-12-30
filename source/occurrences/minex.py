"""Read both MinEx Africa listings by cell, keeping PDF pages and original deposit IDs."""
from collections import Counter
from pathlib import Path
from lxml.html import fromstring
import re,subprocess
D=Path("portal78")
def listing(name):
    main=name=='wb'
    result={}
    pages=fromstring(subprocess.check_output(['pdftotext','-bbox',str(D/(name+'.pdf')),'-']).decode('utf8')).xpath('//page')
    for page,p in enumerate(pages,1):
        # The two PDFs share a body font below 7 pt. Exclude larger country and group
        # headings, including the phantom ALGERIA behind several commodity headings.
        w=[(float(t.get('xmin')),float(t.get('ymin')),t.text) for t in p.xpath('.//word') if t.text and float(t.get('ymax'))-float(t.get('ymin'))<7]
        ids=sorted((y,t) for x,y,t in w if x<42 and t.isnumeric())
        for row,(y,key) in enumerate(ids):
            stop=ids[row+1][0] if row+1<len(ids) else y+40
            cells=sorted([(a,b,t) for a,b,t in w if y-1<b<stop-1],key=lambda q:(round((q[1]-y)/5.95),q[0]))
            def col(lo,hi,dy=32):
                return ' '.join(t for a,b,t in cells if lo<=a<hi and b<y+dy)
            r=dict(id=key,page=page,ordinal=row+1,
              name=col(44,104 if main else 98.9),country='' if main else col(166,207),
              coords=col(183,225,1) if main else col(207,246,1),
              primary=col(270,307) if main else col(289,324),
              status=col(521,593),startup=col(458,489),closure=col(489,521))
            assert key not in result
            result[key]=r
    assert result['100090']['name']=='LABÉ' and result['38319']['name']=='SÉGALA'
    assert len(result)==1888
    return result

def coverage(a,b):
    import pyogrio, shapely as sh, csv
    meta,_,geo,attrs=pyogrio.raw.read('/vsizip/'+Path('ne-units.zip').resolve().as_posix(),columns=['ISO_A2_EH'])
    assert meta['crs']=='EPSG:4326'
    import kukulbey
    with (kukulbey.base/'country-list.csv').open(encoding='utf-8-sig') as f:
        labels={**{r['Name']:r['Code'] for r in csv.DictReader(f)},**kukulbey.aliases}
    iso={k:{'Congo (DRC)':'Congo (Kinshasa)','Congo (Republic of)':'Congo (Brazzaville)',"Cote d'Ivoire":"Cote D'Ivoire"}.get(r['country'],r['country']) for k,r in b.items()}
    land={k:sh.union_all(sh.from_wkb(geo[attrs[0]==k])) for k in set(labels[v] for v in iso.values())}
    for g in land.values():sh.prepare(g)
    assert a.keys()==b.keys()
    for k,r in a.items():
        for f in ('name','coords','primary','startup','closure','status'):
            if k=='54594' and f=='status':
                assert r[f]=='Operating Mine - unsure if still operating' and b[k][f]==r[f][:-10]
            else:assert r[f]==b[k][f],(k,f,r[f],b[k][f])
        assert re.fullmatch(r'-?\d+\.\d\d -?\d+\.\d\d',r['coords'])
    xy=Counter(r['coords'] for r in a.values())
    rows=[]
    for k,r in a.items():
        state=r['status'].lower()
        eligible=bool(re.search('operating mine|closed mine|care and maintenance|past producer|old mine|historic workings',state))
        lat,lon=r['coords'].split()
        cc=labels[iso[k]]
        g=land[cc]
        why='No mine status'
        if eligible:
            if not g.contains(sh.Point(float(lon),float(lat))):why='Country check'
            elif xy[r['coords']]>1:why='Shared coordinate'
            else:why='Map'
        rows.append(dict(**r,iso=cc,label=iso[k],lat=lat,lon=lon,decision=why))
    return rows

def url(f):
    return Path(str(f)+'.url').read_text(encoding='utf8').strip()

def process():
    a,b=listing('wb'),listing('product')
    rows=coverage(a,b)
    assert Counter(r['decision'] for r in rows)=={'Map':922,'Country check':11,'Shared coordinate':84,'No mine status':871}
    return rows,b

def register(put,links,table):
    rows,b=process()
    first,second=D/'wb.pdf',D/'product.pdf'
    for f in [first,second,D/'book.pdf',D/'africa.html']:
        links[f.as_posix()]=url(f)
    audit=[]
    groups=Counter()
    for r in rows:
        k=r['id']
        co=b[k]
        groups[r['iso'],r['label'],r['decision']]+=1
        decision=r['decision']
        site='MXA-'+k if decision=='Map' else ''
        # Only publish a decision and two page/row addresses for unselected deposits.
        audit.append(dict(id=k,code=r['iso'],site=site,decision=decision,
            country_pdf=r['page'],country_row=r['ordinal'],product_pdf=co['page'],product_row=co['ordinal']))
        if not site:continue
        product={'Diamonds':'Diamond','PGE':'Platinum group elements'}.get(r['primary'],r['primary'])
        put(site,'MXA',float(r['lon']),float(r['lat']),r['label'],'',r['name'],r['status'],product,'','',
            url(first)+'#page='+str(r['page']),r['primary'],file=first.as_posix(),
            locator=f"MinEx · ID {k} · country PDF p. {r['page']} · row {r['ordinal']}",
            position='Deposit or district · 0.01° reporting grid. Pit and datum unspecified.',
            mx=dict(start=r['startup'],stop=r['closure'],commodity=co['page'],row=co['ordinal']))
    table('Vugg-MinEx-review.csv',audit)
    table('Vugg-MinEx-countries.csv',[dict(code=cc,country=label,mapped=groups[cc,label,'Map'],
        country_check=groups[cc,label,'Country check'],shared=groups[cc,label,'Shared coordinate'],
        no_mine_status=groups[cc,label,'No mine status']) for cc,label in sorted({(cc,label) for cc,label,why in groups})])
