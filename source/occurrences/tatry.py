"""Slovakia. Official place points and C parcels, distinct from output tables and community quarries."""
from collections import Counter,defaultdict
from pathlib import Path
import csv,json,re,hashlib,zipfile,unicodedata
from functools import lru_cache
from lxml import etree as E
from lxml.html import fromstring
import openpyxl,pyogrio
import shapely as sh
from shapely.geometry import Polygon,Point
from shapely.ops import transform
from pyproj import Transformer
D=Path(__file__).resolve().parent/'tatry44'
ROOT=D.parents[2]
def read(k):return (D/k).read_bytes()
def url(k):return read(k+'.url').decode()
def digest(b):return hashlib.sha256(b).hexdigest()
@lru_cache(None)
def sha(k):
    with (D/k).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def tab(k):
    with (ROOT/k).open(encoding='utf-8-sig',newline='')as fp:return list(csv.DictReader(fp))
def clean(s):return ' '.join(str(s or '').split())
def fold(s):return re.sub('[^a-z0-9]','',unicodedata.normalize('NFD',s.lower()))
def key(s):return digest(s.encode())
def doc(k):return fromstring(read(k+'.html').decode('utf8'))
proj=Transformer.from_crs(4258,5514,always_xy=True)
back=Transformer.from_crs(5514,4258,always_xy=True)
@lru_cache(None)
def units():
    with zipfile.ZipFile(D/'areas.zip')as z:z.extract('USJ_hranice_0.gpkg',D)
    meta,_,g,cols=pyogrio.raw.read(D/'USJ_hranice_0.gpkg',layer='ku_0',columns=['IDN5','NM5','NM4','NM3','NM2'],force_2d=True)
    assert meta['crs']=='EPSG:5514'
    bycode={}
    for attrs,geom in zip(zip(*cols),sh.from_wkb(g)):
        t={k:str(v)for k,v in zip(meta['fields'],attrs)}
        code=t['IDN5']
        assert code not in bycode
        bycode[code]=(t,geom)
    assert len(bycode)==3559
    return bycode

def names():
    with zipfile.ZipFile(D/'gn.zip')as z:z.extract('INSPIRE_GN.gpkg',D)
    meta,ids,g,cols=pyogrio.raw.read(D/'INSPIRE_GN.gpkg',layer='NamedPlace',where="localType='Baňa, šachta, štôlňa'",return_fids=True)
    assert meta['crs']=='EPSG:4258' and len(ids)==89
    data=units()
    codes=list(data)
    tree=sh.STRtree([data[c][1]for c in codes])
    out=[]
    for fid,xy,row in zip(ids,sh.from_wkb(g),zip(*cols)):
        a=dict(zip(meta['fields'],row))
        assert xy.geom_type=='Point'and a['localType']=='Baňa, šachta, štôlňa'
        p=Point(proj.transform(xy.x,xy.y))
        hit=tree.query(p,predicate='within')
        t,geom=data[codes[hit[0]]] if len(hit)==1 else (defaultdict(str),None)
        name=a['text']
        feature='Shaft name'if'šachta'in name.lower()else'Adit name'if'štôlňa'in name.lower()else'Mine / shaft / adit name'
        out.append(dict(site='SKG-'+str(fid),fid=int(fid),name=name,label=feature,classification=a['localType'],local_id=a['localId'],
            version=a['beginLifeSpanVersion'] or '',ku=t['IDN5'],cadastre=t['NM5'],town=t['NM4'],district=t['NM3'],region=t['NM2'],
            edge_m=round(geom.boundary.distance(p),1)if geom else '',lon=xy.x,lat=xy.y,action='map'if len(hit)==1 else'hold',
            url=url('gn.zip'),sha256=sha('gn.zip')))
    return out
def parcel_book():
    book=openpyxl.load_workbook(D/'lnba.xlsx',read_only=True,data_only=True)
    assert book.sheetnames==['Hárok1']
    rs=list(book.active.values)
    book.close()
    starts=[i for i,r in enumerate(rs)if i>=7 and r[2]]+[len(rs)]
    table=doc('lnba').xpath('//table//tr')[1:]
    assert len(starts)-1==len(table)==76
    units_by_label={(t['NM5'],t['NM3']):code for code,(t,_)in units().items()}
    out=[]
    for i,j in zip(starts,starts[1:]):
        rank=len(out)
        index=rank+{54:2,57:-1,62:-1}.get(i+1,0)
        tr=table[index]
        town,district,material=map(clean,rs[i][1:4])
        material=clean(' '.join(clean(k[3])for k in rs[i:j]))
        loc=re.split(r' - |, | \(',town)[0]
        if i+1 in (103,135):loc=loc.rsplit(' ',1)[0]
        district={'Blava II':'Bratislava II','D.Streda':'Dunajská Streda','Zl.Moravce':'Zlaté Moravce','Zl. Moravce':'Zlaté Moravce'}.get(district,district)
        ku=units_by_label.get((loc,district),'')
        plots=' | '.join(clean(t[1])for t in rs[i+1:j] if clean(t[1]))
        decision=' | '.join(clean(t[5])for t in rs[i:j]if clean(t[5]))
        cells=[clean(t.text_content())for t in tr.xpath('td')]
        assert fold(cells[0]).startswith(fold(town)[:6])
        out.append(dict(site='SKP-'+str(i+1),row=i+1,through=j,name=town,district=district,material=material,ku=ku,
            plots=plots,decision=decision,web=cells[0],web_material=cells[2],web_district=cells[1],web_row=index+1,
            file='lnba.xlsx',sha256=sha('lnba.xlsx'),url=url('lnba.xlsx')))
    return out

def numbers(r):
    def group(root,tail):return [str(root)+'/'+str(n) for n in tail]
    row=r['row']
    explicit={
        18:['101','104'],23:group(1386,[1,2,8,9])+group(1388,range(1,6)),
        32:group(469,[4,5,6])+group(475,[1,3,4,6,7,8,14]),34:group(10469,range(12,16))+group(10475,[5,17]),
        49:group(3738,[3,4,5]),73:group(1211,[8,11,12,13,14,16,17,18,19]),
        105:['5092/1']+group(5132,[26,27,28]),123:group(1062,range(2,8)),
        125:group(310,[14,15,21,22,25,57,58,59,60,61])+group(1678,[1,2])+group(1679,[1,3,4])+['1683/1',*map(str,range(1684,1689)),*map(str,range(1693,1696)),'1696/1','1696/2','1697/1','1697/2']+group(1700,range(1,5)),
        128:group(9737,[3,4,2]),131:group(1595,[16,17])+group(1613,[3,5]),152:group(2847,[1,2,5,12])+group(2850,[1,9,13]),
        167:[],176:['583/2','606/3']+group(583,[10,16,22,8,13,19])}
    if row in explicit:return explicit[row]
    s=r['plots'].replace('2642/222 až 2642/229',','.join(group(2642,range(222,230)))).replace('2296/1 až 2296/18',','.join(group(2296,range(1,19))))
    return list(dict.fromkeys(re.findall(r'\d+(?:/\d+)?',s)))
def selection(rows):
    needed=defaultdict(set)
    for r in rows:
        if r['ku']:needed[r['ku']].update(numbers(r))
    out={}
    for region in ['Bratislavsky','Trnavsky','Nitriansky']:
        f=region+'.zip'
        with zipfile.ZipFile(D/f)as z:
            for ku,labs in needed.items():
                member=ku+'.gml'
                if member not in z.namelist():continue
                assert ku not in out
                b=z.read(member)
                matches={}
                for m in re.finditer(b'<cp:CadastralParcel .*?</cp:CadastralParcel>',b,re.S):
                    label=re.search(b'<cp:label>(.*?)</cp:label>',m.group()).group(1).decode()
                    if label not in labs:continue
                    g=E.fromstring(b'<feature xmlns:cp="cp" xmlns:gml="gml" xmlns:base="base" xmlns:xsi="xsi" xmlns:xlink="xlink">'+m.group()+b'</feature>')[0]
                    assert g.findtext('{*}nationalCadastralReference')==ku+'_'+label+'.C'
                    def ring(r):
                        a=list(map(float,r.findtext('.//{*}posList').split()))
                        return list(zip(a[1::2],a[::2]))
                    assert g.find('.//{*}Surface').get('srsName').endswith('/4258')
                    poly=[Polygon(ring(t.find('{*}exterior')),[ring(v)for v in t.findall('{*}interior')])for t in g.findall('.//{*}PolygonPatch')]
                    shape=sh.MultiPolygon(poly)
                    y,x=map(float,g.findtext('.//{*}pos').split())
                    assert label not in matches
                    matches[label]=dict(ref=g.findtext('{*}nationalCadastralReference'),cp=g.get('{gml}id'),since=g.findtext('{*}validFrom'),
                        area=g.findtext('{*}areaValue'),lon=x,lat=y,geometry=sh.to_geojson(shape),offset=m.start(),fragment=digest(m.group()))
                out[ku]=dict(file=f,member=member,member_sha256=digest(b),plots=matches)
    assert out.keys()==needed.keys(),needed.keys()-out.keys()
    return out

PRODUCT={'štrkopiesky':'Sand and gravel','stav.kameň':'Construction stone','andezit':'Andesite','piesok':'Sand',
    'teh.surovina':'Brick raw material','dol.piesky':'Dolomitic sand','tehliarske suroviny':'Brick raw materials',
    'vápenec':'Limestone','kremenec':'Quartzite','':''}
def permits(refresh=False):
    rows=parcel_book()
    path=D/'checked.json'
    if refresh or not path.exists():path.write_text(json.dumps(selection(rows),ensure_ascii=False),'utf8')
    cache=json.loads(path.read_bytes())
    units_all=units()
    out=[]
    for r in rows:
        ku=r['ku']
        s=cache.get(ku,{})
        parcels=s.get('plots',{})
        nums=numbers(r)
        r['product']=PRODUCT[r['material']]
        assert fold(r['plots'])in fold(r['web'])and fold(r['material'])==fold(r['web_material'])
        candidates=[];reasons=[]
        if not ku:reasons.append('cadastral unit unresolved')
        if not nums:reasons.append('numeric cell ambiguous')
        if 'časť' in r['plots']or r['row']==181:reasons.append('partial parcel')
        if r['row']in(38,145):reasons.append('parenthetical reference')
        if not r['product']:reasons.append('material blank')
        for n in nums:
            q=parcels.get(n)
            issue=''
            if q:
                shape=sh.from_geojson(q['geometry'])
                p=Point(q['lon'],q['lat'])
                g=transform(proj.transform,shape)
                pt=Point(proj.transform(p.x,p.y))
                owner=units_all[ku][1]
                declared=float(q['area'])
                if not shape.is_valid or not g.is_valid:issue='invalid polygon'
                elif not shape.contains(p):issue='reference outside'
                elif not owner.contains(pt):issue='other cadastral unit'
                elif abs(g.area-declared)>max(5,declared*.015):issue='area discrepancy'
                else:candidates.append(q)
            else:issue='label absent'if ku else'no unit'
            if issue and issue not in reasons:reasons.append(issue)
            detail=q or {k:''for k in 'ref cp since area lon lat geometry offset fragment'.split()}
            out.append(dict(site=r['site'],ku=ku,label=n,**detail,projected_m2=round(g.area,2)if q else'',check=issue or 'inside',
                file=s.get('file',''),member=s.get('member',''),member_sha256=s.get('member_sha256','')))
        status='Closure work'if'likvid' in r['decision']else'Suspended at source'if'preru' in r['decision']else'Permit register'
        selected=max(candidates,key=lambda a:float(a['area']))if candidates and not reasons else {}
        r.update(status=status,requested=len(nums),found=sum(n in parcels for n in nums),checked=len(candidates),
            reference=selected.get('ref',''),lon=selected.get('lon',''),lat=selected.get('lat',''),
            action='map'if selected else'hold',reason=' | '.join(reasons))
    return rows,out
PLACEMENTS={'SVK0087':'SKG-85750'}
def assemble(refresh=False):
    a,b=permits(refresh)
    return dict(names=names(),permits=a,parcels=b)
def register(put,links,table):
    data=assemble()
    for k,v in data.items():table('Vugg-Tatry-'+k+'.csv',v)
    for label,rows in data.items():
        if label=='parcels':continue
        for r in rows:
            if r['action']!='map':continue
            i=r['site']
            gn=label=='names'
            f='gn.zip'if gn else'lnba.xlsx'
            links['tatry44/'+f]=url(f)
            maria=i=='SKG-85750'
            put(i,i[:3],r['lon'],r['lat'],'Slovakia',r['district'],r['name'],'Named feature'if gn else r['status'],
                ('Polymetallic ore'if maria else'')if gn else r['product'],'',r['label']if gn else'Non-reserved mineral permit',
                url('inspire.html')if gn else url('lnba.html'),
                ('HBÚ 2025 App. 10 · polymetalické rudy'if maria else'')if gn else r['material'],
                file='tatry44/'+f,locator='GKÚ · NamedPlace '+r['local_id']if gn else 'OBÚ Bratislava · Hárok1 B'+str(r['row'])+' · '+r['reference'],
                position='Gazetteer reference. Portal and activity unverified.'if gn else'Official reference point in the largest listed parcel. No pit extent or production inferred.')
        print('Slovakia',label,Counter(r['action']for r in rows))
