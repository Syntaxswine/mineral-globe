"""Polish Geological Institute · 2025 extraction returns and MIDAS deposit geometry."""
from pathlib import Path
import re
import json
import hashlib
import unicodedata
from collections import Counter,defaultdict
from decimal import Decimal
import pypdfium2 as pdf
import pyproj
import shapely as sh

D=Path('poland')
# End of ordinal, deposit ID, name, state, start/end of Wydobycie. PDF points.
COLS={'gravel':(67.3,110.2,266.1,294.4,393.7,436.2),
      'stone':(47.5,89.9,229.4,262.0,391.8,458.4),
      'copper':(43.7,72.0,148.6,179.6,466.1,501.5),
      'salt':(34.3,69.7,151.7,174.4,480.5,514.7)}
def page_rows(group,p):
    a,b,c,d,e,f=COLS[group]
    t=p.get_textpage()
    # First column rules. Include full-width dividers. A continued name can
    # occupy several text lines within the same ruled row.
    cuts=[p.get_height(),0]
    for o in p.get_objects(filter=[pdf.raw.FPDF_PAGEOBJ_PATH]):
        x,y,w,h=o.get_bounds()
        if h-y<1.1 and x<a-6 and w>=a-1.5:cuts.append((y+h)/2)
        if abs(x-a)<.3 and h-y>4:cuts.append(y if group!='copper' else 0)
    if group=='copper':cuts.append(201.9)
    cuts=sorted(set(cuts),reverse=True)
    for top,bottom in zip(cuts,cuts[1:]):
        if top-bottom<5:continue
        def cell(x0,x1,sep=' '):
            s=t.get_text_bounded(x0+.8,bottom+.6,x1-.6,top-.6)
            return sep.join(' '.join(part.split()) for part in s.splitlines() if part.strip())
        lp=cell(0,a)
        if not lp.isdigit():continue
        yield [lp,cell(a,b),cell(b,c),cell(c,d),cell(e,f,'|'),cell(f,594),round(top,2),round(bottom,2)]

def tables():
    for k in COLS:
        with pdf.PdfDocument(D/(k+'25.pdf')) as doc:
            for n in range(len(doc)):
                yield from ([k,n+1]+r for r in page_rows(k,doc[n]))
GROUPS={'gravel':('PIASKI I ŻWIRY','Sand and gravel'),'stone':('KAMIENIE ŁAMANE I BLOCZNE','Dimension and crushed stone'),
        'salt':('SOLE KAMIENNE','Rock salt'),'copper':('RUDY MIEDZI','Copper and silver ores')}
STATE={'E':'Regular extraction','T':'Intermittent extraction','Z':'Discontinued','P':'Preliminary appraisal','R':'Detailed appraisal','M':'Removed from balance'}
Q='https://geologia.pgi.gov.pl/srv/rest/services/midas/MapServer/'
def normal(s):
    return re.sub('[^a-z0-9]','',unicodedata.normalize('NFD',s.lower().replace('ł','l')))
def read_survey():
    layers=[]
    for prefix,layer,expected in [('geo',0,18185),('old',3,4012)]:
        path=D/('ids.json' if layer==0 else 'old-ids.json')
        ids=sorted(json.loads(path.read_bytes())['objectIds'])
        assert len(ids)==len(set(ids))==expected
        features=defaultdict(list)
        for start in range(0,len(ids),950):
            file=D/f'{prefix}-{start:05}.json'
            batch=json.loads(file.read_bytes())
            assert not batch.get('exceededTransferLimit') and batch['spatialReference']['wkid']==2180
            assert [v['attributes']['OBJECTID'] for v in batch['features']]==ids[start:start+950]
            for feature in batch['features']:
                a=feature['attributes']
                features[str(a['NR_ZLOZA'])].append(dict(a,file=file.as_posix(),layer=layer,geometry=feature['geometry']))
        layers.append(features)
    return layers

def link(rows):
    from inventory_inputs import INPUTS
    live,archive=read_survey()
    grouped=defaultdict(list)
    for k,page,lp,no,title,code,output,county,top,base in rows:
        filename=f'poland/{k}25.pdf'
        assert code in STATE and len(output.split('|'))==(3 if k=='copper' else 1)
        out=output.split('|')[0]
        reason=''
        prev=live.get(no) or archive.get(no) or []
        if not no.isdigit():reason='printed ID is not numeric'
        elif code in ('R','P'):reason='appraisal only'
        elif code=='M' and out=='-':reason='removal without extraction evidence'
        elif not prev:reason='no MIDAS geometry'
        elif no in live and no in archive:reason='current and archive both present'
        elif 'Bałtycki Obszar Morski' in county:reason='marine field'
        elif any(GROUPS[k][0] not in (f.get('KOPALINA_ALL') or f['KOPALINA']) for f in prev):reason='commodity mismatch'
        else:
            for f in prev:
                name=normal(title)
                label=normal(f['NAZWA_ZL'])
                if name!=label and not (k=='stone' and name.startswith(label) and name[len(label):].isdigit()):
                    reason='name mismatch'
        entry=dict(group=k,table=3 if k=='stone' else 2,page=page,lp=lp,midas=no,printed_name=title.replace('\x02','-'),
            county=county,state=code,output_kt=out,Cu_kt=output.split('|')[1] if k=='copper' else '',
            Ag_t=output.split('|')[2] if k=='copper' else '',top=top,bottom=base,
            file=filename,url=INPUTS[filename]+'#page='+str(page),decision=reason,site='')
        grouped[no if no.isdigit() else title].append(entry)
    return grouped,live,archive

def shape(a):
    rings=a['geometry']['rings']
    if len(rings)==1:return sh.Polygon(rings[0])
    return sh.build_area(sh.MultiLineString(rings))

def screen(rows):
    grouped,live,archive=link(rows)
    areas=[]
    accepted={}
    trans=pyproj.Transformer.from_crs(2180,4326,always_xy=True)
    for no,entries in grouped.items():
        ok=[e for e in entries if not e['decision']]
        if not ok:continue
        fs=live.get(no) or archive[no]
        geoms=[shape(a) for a in fs]
        reason=''
        if not all(g.is_valid and g.area>0 and abs(g.area-a['SHAPE.AREA'])<max(.1,g.area*1e-5)
                   for g,a in zip(geoms,fs)):reason='invalid polygon or area mismatch'
        if reason:
            for r in ok:r['decision']=reason
            continue
        k='PGI-'+no
        # One locator per deposit. Never place a centroid in a gap between fields.
        best=max(range(len(fs)),key=lambda i:(geoms[i].area,-fs[i]['OBJECTID']))
        for i,(a,g) in enumerate(zip(fs,geoms)):
            pin=sh.point_on_surface(g)
            assert g.contains(pin)
            x,y=trans.transform(pin.x,pin.y)
            assert 14<x<24.3 and 49<y<55
            areas.append(dict(site=k,layer=a['layer'],objectid=a['OBJECTID'],selected='yes' if i==best else 'no',
                deposit=a['NAZWA_ZL'],field=(a['POLE_ZLOZA'] or '').strip(),source_symbol=a['SYMBOL_KOPALINY'],
                mineral=a.get('KOPALINA_ALL') or a['KOPALINA'],area_m2=a['SHAPE.AREA'],
                source_document=a['NR_DOK'],update=a['AKTUALIZACJA'],source_grid=a['UKL_WSP'],location_basis=a['LOKACJA'],
                attachment=a['LOKACJA_ZAL'],removal=a.get('USUNIECIE'),east=pin.x,north=pin.y,longitude=x,latitude=y,file=a['file']))
            if i==best:main=areas[-1]
        for e in ok:e.update(site=k,decision='mapped')
        accepted[k]=(ok,main,len(fs))
    return accepted,areas,[r for entries in grouped.values() for r in entries]

if __name__=='__main__':
    m,g,r=screen(json.loads(Path('tmp/pl-scan.json').read_bytes()))
    print(len(m),len(g),len(r),Counter(a['decision'] for a in r))
    print(Counter((a['group'],a['state']) for a in r if a['site']))
    print('counts',Counter(a['layer'] for _,a,_ in m.values()),Counter(len(rows) for rows,_,_ in m.values()))
    print('sites',Counter(next(k for k in 'EZTM' if k in [a['state'] for a in rows]) for rows,_,_ in m.values()))
    print('multi',sum(n>1 for _,_,n in m.values()),'positive',sum(any(a['output_kt']!='-' for a in rows) for rows,_,_ in m.values()))
    print('rejected',[(a['midas'],a['printed_name']) for a in r if a['decision']=='invalid polygon or area mismatch'][:15])

def counties(areas,rows):
    # PRG 2025 via the published 380-powiat GeoPackage. Test every field,
    # including the ones omitted from the one-position-per-deposit map.
    import pyogrio
    meta,_,wkb,(codes,names,_)=pyogrio.raw.read('poland/powiat.gpkg')
    polys=sh.from_wkb(wkb)
    assert meta['crs']=='EPSG:4258' and len(polys)==380 and all(sh.is_valid(polys))
    assert list(meta['fields'])==['jpt_kod_je','jpt_nazwa','regon']
    x,y=pyproj.Transformer.from_crs(2180,4258,always_xy=True).transform(
        [float(a['east']) for a in areas],[float(a['north']) for a in areas])
    i,j=sh.STRtree(polys).query(sh.points(x,y),predicate='within')
    assert len(i)==len(set(i))==len(areas)
    labels=defaultdict(list)
    for r in rows:
        if r['site']:labels[r['site']].append(r['county'])
    for idx,poly in zip(i,j):
        a=areas[idx]
        expected=normal(names[poly].removeprefix('powiat '))
        for county in labels[a['site']]:
            assert expected in {normal(part.strip().removeprefix('m. ')) for part in county.split(',')},a['site']
        a.update(teryt=codes[poly],PRG_2025=names[poly])

def register(put,table):
    import solotvyno
    m,areas,rows=screen(list(tables()))
    assert len(m)==7342 and len(areas)==8578 and len(rows)==12203
    table('Vugg-Poland-extraction.csv',rows)
    counties(areas,rows)
    table('Vugg-Poland-fields.csv',areas)
    compare=solotvyno.study(table)
    for k,(entries,a,n) in m.items():
        groups=list(dict.fromkeys(e['group'] for e in entries))
        types=[GROUPS[g][1] for g in groups]
        codes=list(dict.fromkeys(e['state'] for e in entries))
        state=' / '.join(STATE[c] for c in codes)
        yes=any(e['output_kt']!='-' for e in entries)
        no=k.split('-')[1]
        small=[{key:e[key] for key in ('group','page','lp','printed_name','state','output_kt','Cu_kt','Ag_t','url')} for e in entries]
        url=Q+str(a['layer'])+'/query?where=NR_ZLOZA%3D'+no+'&outFields=*&f=html'
        put(k,'PGI',a['longitude'],a['latitude'],'Poland',entries[0]['county'],a['deposit'],state,types[0],
            ', '.join(types[1:]+(['Halite'] if 'salt' in groups else [])),
            'Deposit reference',url,a['mineral'],file=a['file'],dated='2025-12-31',
            locator='PIG-PIB · MIDAS '+no+' · OBJECTID '+str(a['objectid']),position='Largest documented field · interior proxy',
            pgi=dict(rows=small,n=n,teryt=a['teryt'],archive=a['layer']==3,field=a['field'],objectid=a['objectid'],
                 doc=a['source_document'],yes=yes))
    for site in compare['sites']:
        if not site['site']:continue
        num=site['mine']
        name='Solotvyno · Mine '+str(num)+(' · '+site['name'] if num!=9 else '')
        put(site['site'],'SLT',site['lon'],site['lat'],'Ukraine','Zakarpattia',name,'Historical',
            'Rock salt','Halite','Underground mine',site['map_url'],'Salt',file='poland/bgs20.pdf',
            locator='Stoeckl et al. 2020 · Fig. 1',position='Map symbol · approximate working area',slt=num)
    return dict(**compare,decisions=Counter(r['decision'] for r in rows),labels={k:v[1] for k,v in GROUPS.items()})
