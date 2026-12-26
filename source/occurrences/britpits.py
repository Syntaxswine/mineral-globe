"""BritPits open index. One row per consistent BGS reference, preserving service IDs."""
import csv,gzip,hashlib,io,json,re,subprocess,unicodedata,xml.etree.ElementTree as E
from collections import Counter,defaultdict
from pathlib import Path
import numpy as np
import pyproj,pyogrio,shapely as sh

BASE=Path('pits28')
OUT=Path('../..')
CREDIT='Contains British Geological Survey materials © UKRI 2026'
SOURCE='https://map.bgs.ac.uk/arcgis/rest/services/SDDS/BritPits/MapServer/0'
BOOK='literature/islands/dmq20.pdf'
INPUTS={
  "min.json": "https://map.bgs.ac.uk/arcgis/rest/services/GeoIndex_Onshore/minerals_wms/MapServer?f=pjson",
  "about.html": "https://www.bgs.ac.uk/datasets/britpits/",
  "license.html": "https://www.bgs.ac.uk/technologies/web-map-services-wms/geoindex-wms-services/",
  "f5.json": "https://map.bgs.ac.uk/arcgis/rest/services/GeoIndex_Onshore/minerals_wms/MapServer/5?f=pjson",
  "terms.html": "https://www.bgs.ac.uk/bgs-intellectual-property-rights/open-government-licence/",
  "brit.json": "https://map.bgs.ac.uk/arcgis/rest/services/SDDS/BritPits/MapServer?f=pjson",
  "brit0.json": "https://map.bgs.ac.uk/arcgis/rest/services/SDDS/BritPits/MapServer/0?f=pjson",
  "bid.json": "https://map.bgs.ac.uk/arcgis/rest/services/SDDS/BritPits/MapServer/0/query?f=json&where=1%3D1&returnIdsOnly=true",
  "totals.json": "https://map.bgs.ac.uk/arcgis/rest/services/SDDS/BritPits/MapServer/0/query?f=json&where=1%3D1&returnCountOnly=true",
  "statement.html": "https://www.bgs.ac.uk/news/new-data-reveals-latest-mineral-workings-around-great-britain-and-northern-ireland/",
  "bgs3684.xml": "https://map.bgs.ac.uk/arcgis/services/GeoIndex_Onshore/minerals_wms/MapServer/WmsServer?SERVICE=WMS&VERSION=1.1.1&REQUEST=GetFeatureInfo&LAYERS=Mines.and.quarries&QUERY_LAYERS=Mines.and.quarries&SRS=EPSG:27700&WIDTH=101&HEIGHT=101&X=50&Y=50&INFO_FORMAT=text%2Fxml&FORMAT=image%2Fpng&FEATURE_COUNT=10&BBOX=417425%2C377860%2C417825%2C378260",
  "bgs2.xml": "https://map.bgs.ac.uk/arcgis/services/GeoIndex_Onshore/minerals_wms/MapServer/WmsServer?SERVICE=WMS&VERSION=1.1.1&REQUEST=GetFeatureInfo&LAYERS=Mines.and.quarries&QUERY_LAYERS=Mines.and.quarries&SRS=EPSG:27700&WIDTH=101&HEIGHT=101&X=50&Y=50&INFO_FORMAT=text%2Fxml&FORMAT=image%2Fpng&FEATURE_COUNT=10&BBOX=394275%2C817880%2C394675%2C818280",
  "bouch.pdf": "https://nora.nerc.ac.uk/id/eprint/7660/1/BouchEtAl.pdf"
}
def pages():
    for n,start in enumerate(range(1,264551,2000),1):
        stop=min(start+1999,264550)
        yield f'uk{n:03}.json',start,stop,'https://map.bgs.ac.uk/arcgis/rest/services/SDDS/BritPits/MapServer/0/query?f=json&outFields=OBJECTID,PIT_NAME,PIT_STATUS,EASTING,NORTHING,BGS_REFERENCE&returnGeometry=true&orderByFields=OBJECTID&where=OBJECTID%20BETWEEN%20'+str(start)+'%20AND%20'+str(stop)
URLS={'pits28/'+k:v for k,v in INPUTS.items()}
URLS.update({'pits28/'+k:v for k,a,b,v in pages()})
# Individually reviewed facility to reference proposals. Recheck every edition.
REVIEWED={7: 3684, 351: 253764, 353: 190842, 355: 1371, 356: 1370, 358: 1375, 360: 1387, 363: 1397, 364: 253766, 372: 965, 30: 837, 38: 4147, 524: 242738, 391: 137655, 397: 244755, 401: 16537, 403: 244917, 404: 1179, 406: 239251, 413: 227854, 417: 227798, 420: 19468, 425: 224534, 459: 50819, 470: 221937, 472: 246097, 473: 246102, 475: 221925, 481: 135069, 488: 4163, 490: 246058, 493: 246109, 496: 246076, 497: 2352, 499: 2944, 501: 4058, 115: 1321, 116: 236016, 124: 2753, 133: 246036, 137: 246037, 138: 221923, 143: 3854, 151: 3454, 156: 262881, 170: 245139, 172: 253761, 174: 3637, 250: 2209, 251: 3940, 256: 1468, 275: 3310, 281: 244689, 286: 160, 287: 162, 288: 1899, 290: 4399, 292: 1909, 293: 1910, 294: 1911, 296: 2843, 300: 148, 302: 1635, 308: 2941, 316: 363, 325: 4351, 334: 2413, 335: 2414, 346: 15465, 184: 1513, 187: 244692, 190: 1520, 202: 24428, 205: 2047, 207: 245173, 214: 2065, 216: 2069, 236: 224529, 238: 4007, 244: 4714, 246: 6385, 247: 248669, 270: 7482, 84: 3964}
PLACED={f'GBR{i:04}':'BGP-'+str(r) for i,r in REVIEWED.items()}
STATE={'A':'Active','C':'Ceased','I':'Inactive','D':'Dormant','S':'Special','H':'H · no legend definition'}
WORK=re.compile(r'\b(?:quarr(?:y|ies)|pits?|mines?|collier(?:y|ies)|open[- ]?cast|OCCS|workings?|opencuts?|chwarel(?:i)?|chwar|gravelpits?|claypits?|sandpits?|chalkpits?|coalpits?|ironpits?|stonepits?|marlpits?)\b',re.I)
OTHER=re.compile(r'\b(?:whar(?:f|ves)|quays?|depots?|berth|jett(?:y|ies)|terminals?|recycl\w*|landfill|transfer|reclamation|concrete plant|processing plant|oil\s*field\w*|gas\s*field\w*|gas wells?|boreholes?|oil wells?|power statio\w*|coal washery|tipping|spoil heap|tip|dredg\w*|refiner\w+)\b|\b(?:dump|tips|tipside|washery|ash disposal|dumps|sorting plant|waste|slag heap|railhead|railway station|colliery spoil|coal processing|mine water|tailings|settling pond|brickworks|lime works|gasworks|coke works)\b',re.I)
# Search clues only. Keep out of the yearbook commodity fields.
MATERIAL=re.compile(r'\b(coal|clay|chalk|copper|lead|gold|silver|tin|ironstone|iron ore|iron|slate|sand|gravel|limestone|granite|barytes|fluorspar|salt|marl|gypsum|shale|sandstone|zinc|bauxite|quartz|dolomite|barite|kaolin|flint|basalt|ochre|peat|tungsten|china clay) *(?:pits?|quarr(?:y|ies)|mines?|workings?)\b',re.I)
def read(k):return json.loads((BASE/k).read_bytes())
def digest(b):return hashlib.sha256(b).hexdigest()
def norm(t):return re.sub('[^A-Z0-9]','',unicodedata.normalize('NFD',t).upper())
def company(t):return re.sub('LTD$|LIMITED$','',norm(t.replace('&','AND')))
def operator(a,b):
    if company(a)==company(b):return 'company stem'
    if a in ('Tarmac (A CRH Company)','Tarmac (CRH Company)') and b=='Tarmac Ltd.':return 'Tarmac trading name'
    if a=='British Fluorspar Ltd.' and b=='Fluorsid British Fluorspar Ltd.':return 'British Fluorspar trading name'
    return ''
letters='ABCDEFGHJKLMNOPQRSTUVWXYZ'
def grid(a,x,y):
 if len(a)==1 and len(x)==len(y)==6:return (int(x),int(y))
 if len(a)!=2 or len(x)!=len(y):return
 i,j=map(letters.index,a)
 return ((i%5*5-10+j%5)*100000+int(x.ljust(5,'0')),(19-i//5*5-j//5)*100000+int(y.ljust(5,'0')))
def parse(xml):
 for num,pg in enumerate(E.fromstring(xml).findall('.//{*}page'),33):
  if num>157:continue
  col=[[] for _ in range(3)]
  for ln in pg.findall('.//{*}line'):
   x,y=float(ln.attrib['xMin']),float(ln.attrib['yMin'])
   if not 30<y<805:continue
   words=' '.join(' '.join(ln.itertext()).split())
   col[0 if x<220 else 1 if x<400 else 2].append((y,words))
  for c,arr in enumerate(col,1):
   lines=[s for y,s in sorted(arr)]
   for k,s in enumerate(lines):
    g=re.match(r'^([A-HJ-Z]{1,2}) (\d{3,6}) (\d{3,6})(?: (.*))?$',s)
    if g and k>0 and k+1<len(lines):
     xy=grid(*g.groups()[:3])
     if xy:yield [num,c,k,s,*xy,lines[k-1],lines[k+1],lines[k+2:k+5]]

def directory():
    xml=subprocess.check_output(['pdftotext','-bbox-layout','-f','33','-l','157',BOOK,'-'])
    return list(parse(xml))

def index():
    seen=set()
    items={}
    for filename,first,last,_ in pages():
        d=read(filename)
        assert d['spatialReference']['wkid']==4326 and not d.get('exceededTransferLimit')
        assert len(d['features'])==last-first+1
        for i,f in enumerate(d['features'],first):
            a=f['attributes'];ref=a['BGS_REFERENCE']
            assert i==a['OBJECTID'] and i not in seen and isinstance(ref,int)
            seen.add(i)
            xy=[f['geometry'][k] for k in ('x','y')]
            item=[a['PIT_NAME'],a['PIT_STATUS'],a['EASTING'],a['NORTHING'],*xy]
            assert item[0].strip() and not item[0].lstrip().startswith(('=','@','+','-'))
            retained=items.setdefault(ref,[item,[]])
            assert retained[0]==item,ref
            retained[1].append(i)
    assert len(items)==258700 and seen==set(read('bid.json')['objectIds']) and len(seen)==read('totals.json')['count']
    return items

def geocode(items):
    # Use returned geography. Test two candidate grids but never substitute a converted point.
    x,y,lon,lat=np.asarray([v[0][2:] for v in items.values()],dtype=float).T
    shapes,code=pyogrio.raw.read('/vsizip/'+Path('ne-units.zip').resolve().as_posix(),columns=['ISO_A2_EH'])[2:]
    a=np.full(len(x),'',object)
    for c,f in zip(code[0],sh.from_wkb(shapes)):
        if c in ('GB','IE','GG','JE','IM'):
            mask=sh.contains_xy(f,lon,lat)
            assert not any(a[mask])
            a[mask]=c
    def residual(src):
        u,v=pyproj.Transformer.from_crs(src,4326,always_xy=True).transform(x,y)
        return pyproj.Geod(ellps='WGS84').inv(lon,lat,u,v)[2]
    bng,irish=residual(27700),residual(29903)
    assert not np.any((bng<15)&(irish<15))
    return {k:(c,27700 if b<15 else 29903 if d<15 else '',round(float(min(b,d)),2) if min(b,d)<15 else '')
            for k,c,b,d in zip(items,a,bng,irish,strict=True)}

def year_review(items,geo):
    import yearbook
    book=defaultdict(list);names=defaultdict(list);fac=defaultdict(list)
    for page,col,ln,g,x,y,n,op,notes in directory():
        book[norm(n)].append((page,col,g,x,y,op))
    for ref,(t,_) in items.items():names[norm(t[0])].append(ref)
    for r in yearbook.entries():
        if r['code']=='GB':fac[r['facility']].append(r)
    out=[];assigned={};shelf={}
    for k,entries in sorted(fac.items()):
        v=entries[0];name=v['name'];candidates=names[norm(name)]
        hits=set();passes=set();locators=[];accepted=[]
        for page,col,g,x,y,op in book[norm(name)]:
            label,east,north,*town=g.split()
            width=100 if len(label)==2 and len(east)==3 else 1
            refs=[]
            for ref in candidates:
                t=items[ref][0]
                if not t[2] or not (0<=t[2]-x<width and 0<=t[3]-y<width):continue
                refs.append(ref)
            hits.update(refs)
            if not refs:continue
            locators.append(f'{page}.{col}')
            if len(refs)!=1 or not town:continue
            ref=refs[0]
            if geo[ref][:2]!=('GB',27700 if width==100 else 29903):continue
            place=norm(' '.join(town))
            comp=operator(op,v['operator'])
            if not comp or not place or norm(v['place'].split(',')[0])!=place:continue
            passes.add(ref)
            accepted.append((page,col,comp,width,ref))
        if k in PLACED:
            ref=REVIEWED[int(k[3:])]
            assert passes==hits=={ref} and ref not in assigned,(k,passes,hits)
            page,col,comp,width,_=accepted[0]
            products=list(dict.fromkeys(r['commodity'] for r in entries))
            assert all(products) and not OTHER.search(name)
            assigned[ref]=(k,products)
            reason='Reviewed location'
            state=STATE[items[ref][0][1]]
        else:
            reason='No exact index name'
            if candidates:reason='No exact directory grid match'
            if hits:reason='Check operator, place or grid'
            if len(hits)>1:reason='Multiple grid candidates'
            if OTHER.search(name):reason='Check non-extraction use'
            if passes and len(hits)==1:reason='Review apparent match'
            page=col=comp=width=state=''
        row=dict(facility=k,yearbook_name=name,entry_ids='|'.join(r['entry'] for r in entries),operator=v['operator'],
                 status=v['status'],commodity='|'.join(r['commodity'] for r in entries),site=PLACED.get(k,''),
                 bgs_status=state,decision=reason,index_name_count=len(candidates),grid_references='|'.join(map(str,sorted(hits))),
                 directory_checks='|'.join(locators),pdf_page=page,column=col,grid_cell_m=width,operator_check=comp)
        out.append(row);shelf[k]=row
    assert len(fac)==449 and len(assigned)==84
    save('Vugg-British-yearbook.csv',out)
    return assigned,shelf

def save(f,rows):
    with (OUT/f).open('w',encoding='utf-8-sig',newline='')as out:
        w=csv.DictWriter(out,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader(); w.writerows(rows)
def register(put):
    items=index()
    geo=geocode(items)
    assigned,book=year_review(items,geo)
    stats=Counter();terms=Counter();states=Counter()
    with (OUT/'Vugg-BritPits.csv.gz').open('wb') as f,gzip.GzipFile(filename='',fileobj=f,mode='wb',mtime=0,compresslevel=6) as z,io.TextIOWrapper(z,encoding='utf-8-sig',newline='') as text:
        writer=csv.writer(text,lineterminator='\n')
        writer.writerow('bgs_reference object_ids name status easting northing longitude latitude interior test_epsg residual_m decision name_clue site yearbook'.split())
        for ref,(t,oids) in items.items():
            name,s,e,n,x,y=t;x=round(x,6);y=round(y,6)
            land,grid,err=geo[ref]
            fid,goods=assigned.get(ref,('',[]))
            if land!='GB':decision='check jurisdiction or shoreline'
            elif not grid:decision='check grid'
            elif OTHER.search(name):decision='other use'
            elif fid:decision='yearbook link'
            elif WORK.search(name):decision='working name'
            else:decision='context only'
            clue=MATERIAL.search(name)
            term=clue[1].lower() if clue else ''
            stats[decision]+=1
            site=''
            if decision in ('yearbook link','working name'):
                site='BGP-'+str(ref)
                if term:terms[term]+=1
                states[s]+=1
                url=SOURCE+'/query?where=BGS_REFERENCE%3D'+str(ref)+'&outFields=*&f=pjson'
                put(site,'BGP',x,y,'United Kingdom','',name.strip(),STATE[s],goods[0] if goods else '',', '.join(goods[1:]),
                    'BritPits index',url,', '.join(goods),locator='BGS '+str(ref),file=f'pits28/uk{(oids[0]-1)//2000+1:03}.json',
                    bp=[s,e,n,oids,grid,err,term,fid])
            assert not fid or site==PLACED[fid]
            writer.writerow([ref,'|'.join(map(str,oids)),name,s,e,n,x,y,land,grid,err,decision,term,site,fid])
    print('BritPits',stats,states,terms)
    return dict(book=book,stats=stats,terms=terms,states=states,credit=CREDIT)

if __name__=='__main__':
    register(lambda *a,**kw:None)
