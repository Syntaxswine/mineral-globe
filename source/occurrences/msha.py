"""MSHA operations. Keep every ID in the register. Only map fixed, located workings."""
from pathlib import Path
from collections import Counter,defaultdict
import re,csv,io,zipfile,json
from pyproj import Transformer
import shapely as sh
import pyogrio
from inventory_inputs import INPUTS
ROOT=Path('gaps26')
ISLANDS=dict(VI='Virgin Islands, U.S.',MP='Northern Mariana Islands',PR='Puerto Rico',GU='Guam',AS='American Samoa')
def data(f):
    with zipfile.ZipFile(ROOT/f) as z:
        info,=z.infolist()
        with io.TextIOWrapper(z.open(info),encoding='cp1252',errors='replace',newline='') as src:
            for n,r in enumerate(csv.DictReader(src,delimiter='|',quoting=csv.QUOTE_NONE),2):
                assert None not in r and None not in r.values(),(n,r['MINE_ID'])
                yield n,{k:(v[1:-1] if v.startswith('"') and v.endswith('"') else v) for k,v in r.items()}

def counties():
    state={r['STUSAB']:r['STATE'] for r in csv.DictReader((ROOT/'mscodes.txt').read_text().splitlines(),delimiter='|')}
    m,_,g,c=pyogrio.raw.read('/vsizip/'+(ROOT/'county24.zip').resolve().as_posix(),columns=['STATEFP','COUNTYFP'])
    assert m['crs']=='EPSG:4269' and list(m['fields'])==['STATEFP','COUNTYFP']
    return state,dict(zip(zip(*c),sh.from_wkb(g)))

def register():
    lookup,polys=counties()
    transformer=Transformer.from_crs('EPSG:4326','EPSG:4269',always_xy=True)
    groups=defaultdict(list);records={}
    for n,r in data('msmines.zip'):
        k=r['MINE_ID']
        assert k not in records and len(k)==7 and k.isdigit()
        state=r['STATE'];x=r['LONGITUDE'];y=r['LATITUDE']
        county=r['FIPS_CNTY_CD'];typ=r['CURRENT_MINE_TYPE']
        reason='review county'
        if r['PORTABLE_OPERATION']!='N':reason='portable'
        elif typ not in ['Surface','Underground']:reason='facility' if typ=='Facility' else 'no mine type'
        elif re.search(r'\b(?:portable|mobile)\b',r['CURRENT_MINE_NAME'],re.I):reason='mobile name review'
        elif not x or not y:reason='missing position'
        elif not (-180<=float(x)<=180 and -90<=float(y)<=90) or (float(x)==float(y)==0):reason='invalid position'
        elif (lookup[state],county) not in polys:reason='county unresolved'
        else:groups[lookup[state],county].append(k)
        records[k]=dict(id=k,row=n,state=state,county=county,district=r['FIPS_CNTY_NM'],name=r['CURRENT_MINE_NAME'],kind=typ,
            status=r['CURRENT_MINE_STATUS'],since=r['CURRENT_STATUS_DT'],primary=r['PRIMARY_SIC'],secondary=r['SECONDARY_SIC'],
            sic=r['PRIMARY_SIC_CD'],other=r['SECONDARY_SIC_CD'],lon=x,lat=y,portable=r['PORTABLE_OPERATION'],decision=reason)
    for county,keys in groups.items():
        x,y=transformer.transform(*zip(*[(float(records[k]['lon']),float(records[k]['lat'])) for k in keys]))
        hit=sh.contains_xy(polys[county],x,y)
        for k,ok in zip(keys,hit):
            records[k]['decision']='mapped' if ok else 'county mismatch'
    return records

def reverse(d):
    # Deliberately do not edit delivered coordinates, even for strong sign candidates.
    _,polys=counties()
    m,_,g,c=pyogrio.raw.read('/vsizip/'+Path('ne-units.zip').resolve().as_posix(),columns=['ISO_A2_EH'])
    units={k:sh.union_all(sh.from_wkb(g[c[0]==k])) for k in ('GU','MP')}
    out=[]
    for k,r in d.items():
        cc=r['state']
        if cc not in units or not r['lon'] or float(r['lon'])>=0:continue
        x=-float(r['lon']);y=float(r['lat'])
        polygon=polys.get(('66' if cc=='GU' else '69',r['county']))
        out.append(dict(id=k,reported_lon=r['lon'],east_test=x,lat=y,code=cc,
                        county=r['county'],inside_county=bool(sh.contains_xy(polygon,x,y)),
                        inside_land=bool(sh.contains_xy(units[cc],x,y)),decision=r['decision']))
    return out

def annual(d,write=None):
    # Keep distinct reporting subunits even if hours and production occur in the same year.
    stats=defaultdict(lambda:[0,0,0,0,0,0,0,0])
    islands=[]
    counts=Counter()
    for row,r in data('msannual.zip'):
        k=r['MINE_ID'];year=int(r['CALENDAR_YR']);h=int(r['ANNUAL_HRS']);c=r['ANNUAL_COAL_PROD'];unit=r['SUBUNIT_CD']
        site=d[k]
        assert site['name']==r['CURR_MINE_NM'] and site['state']==r['STATE_ABBR']
        assert 2000<=year<=2026 and h>=0
        s=stats[k]
        s[0]+=1
        s[1]+=h
        s[2]|=1<<(year-2000)
        if h and unit in ('01','03','04','06'):s[3]|=1<<(year-2000)
        if c:
            s[4]|=1<<(year-2000)
            if int(c)>0:s[5]|=1<<(year-2000)
        if h and unit=='03':s[6]|=1<<(year-2000)
        if h and unit=='01':s[7]|=1<<(year-2000)
        if site['state'] in ISLANDS:islands.append([k,row,year,unit,h,c])
        if write:write.writerow([k,row,year,unit,h,c])
        counts['reports']+=1
        counts['null']+=int(not c)
        counts['positive']+=int(bool(c) and int(c)>0)
    return stats,islands,dict(counts)

def build(put,table):
    d=register()
    # The deterministic compressed table is a separate download. Do not put all subunits in HTML.
    import gzip
    with io.BytesIO() as b:
        with gzip.GzipFile(fileobj=b,mode='wb',mtime=0,filename='') as g:
            with io.TextIOWrapper(g,encoding='utf8',newline='') as stream:
                writer=csv.writer(stream,lineterminator='\n')
                writer.writerow(['mine_id','file_line','year','subunit','hours','coal_raw'])
                stats,territory,counts=annual(d,writer)
        Path('../../Vugg-MSHA-years.csv.gz').write_bytes(b.getvalue())
    pos=reverse(d)
    table('Vugg-MSHA-longitudes.csv',pos)
    cells=[]
    rows=[]
    for k,r in d.items():
        assert '\ufffd' not in str(r)
        row=[r[v] for v in ('id','row','state','county','district','name','kind','status','since','primary','secondary','sic','other','lon','lat','decision')]
        s=stats.get(k,[0]*8)
        cells.append(row+s)
        rows.append(dict(**r,reports=s[0],hours=s[1],reported_years=s[2].bit_count(),
               mining_unit_years=s[3].bit_count(),coal_entered_years=s[4].bit_count(),positive_coal_years=s[5].bit_count()))
        if r['decision']!='mapped':continue
        st=r['state']
        put('MSH-'+k,'MSH',float(r['lon']),float(r['lat']),ISLANDS.get(st,'United States'),
            r['district']+' · '+st,r['name'],r['status'],r['primary'],r['secondary'],r['kind'],
            INPUTS['gaps26/msha.html'],r['primary'],file='gaps26/msmines.zip',locator='Mines.txt line '+str(r['row']))
    table('Vugg-MSHA.csv',rows)
    return dict(records=cells,islands=territory,reverse=pos,counts=counts)
