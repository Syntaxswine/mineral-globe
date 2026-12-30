"""Compare the USGS names with the open BGS index, printed directory and ONS areas."""
from collections import Counter,defaultdict
from pathlib import Path
import csv,hashlib,io,json,re,subprocess,sys
d=Path('fells86')
root=Path('../..')
def save(key,rows):
    buf=io.StringIO(newline='')
    w=csv.DictWriter(buf,fieldnames=list(rows[0]),lineterminator='\n')
    w.writeheader();w.writerows(rows)
    p=root/('Vugg-Fells-'+key+'.csv')
    if '--write' in sys.argv:p.write_bytes(buf.getvalue().encode('utf-8-sig'))
    assert p.read_bytes()==buf.getvalue().encode('utf-8-sig'),key
def read(key):
    with (root/('Vugg-Fells-'+key+'.csv')).open(encoding='utf-8-sig',newline='')as f:return list(csv.DictReader(f))
def sha(b):return hashlib.sha256(b).hexdigest()
import xml.etree.ElementTree as E
def columns(xml):
 for num,pg in enumerate(E.fromstring(xml).findall('.//{*}page'),33):
  if num>157:continue
  col=[[] for _ in range(3)]
  for ln in pg.findall('.//{*}line'):
   x,y=float(ln.attrib['xMin']),float(ln.attrib['yMin'])
   if not 30<y<805:continue
   words=' '.join(' '.join(ln.itertext()).split())
   col[0 if x<220 else 1 if x<400 else 2].append((round(y,2),words))
  for c,arr in enumerate(col,1):
   yield num,c,sorted(arr)

def parsed(xml):
 import britpits as b
 for page,col,arr in columns(xml):
  for i,(y,line) in enumerate(arr):
   g=re.fullmatch(r'([A-HJ-Z]{1,2}) (\d{3}|\d{6}) (\d{3}|\d{6})(?: (.*))?',line)
   if not g or i<1 or i+1>=len(arr):continue
   pre,e,n,town=g.groups()
   if not (len(pre)==2 and len(e)==len(n)==3 or len(pre)==1 and len(e)==len(n)==6):continue
   x,y0=b.grid(pre,e,n)
   j=i-1
   while j and 10.9<=arr[j][0]-arr[j-1][0]<=12.2:j-=1
   title=' '.join(w for y_,w in arr[j:i])
   yield dict(page=page,col=col,y_pt=y,line=i,title=title,grid=pre+' '+e+' '+n,x=x,y=y0,width=100 if len(pre)==2 else 1,town=town or '',operator=arr[i+1][1])
def main_name(s):return s.split(' (',1)[0].strip()
def agreement(op,company):
 import britpits as b
 same=b.operator(op,company)
 if same:return same
 if op in ('Hanson Aggregates','Hanson Aggregates, South West','Hanson Cement')and company=='Heidelberg Materials AG':return 'Hanson brand'
 if op=='Aggregate Industries UK'and company=='Holcim UK Ltd.':return 'Holcim brand'
 if op in ('Breedon Northern','Breedon Southern')and company=='Breedon Group plc':return 'Breedon group'
 if op.upper()=='CEMEX UK MATERIALS LTD.'and company=='CEMEX UK Operations Ltd.':return 'Cemex group'
 if (op,company)==('Churchfield Stone Company Ltd.','The Churchfield Stone Company Ltd.'):return 'Article The'
 return ''
def shapes86():
 import numpy as np,shapely as sh,pyogrio
 index=json.loads((d/'boundaries.json').read_bytes())
 units={t['attributes']['FID']:t['attributes'] for t in index['features']}
 assert set(units)==set(range(1,219))
 areas={}
 for f in sorted(d.glob('b[0-9]*.json')):
  m,_,g,t=pyogrio.raw.read(f)
  assert m['crs']=='EPSG:27700'
  for i,code,name,shape in zip(*t,sh.from_wkb(g),strict=True):
   r=units[i]
   assert (code,name)==(r['CTYUA24CD'],r['CTYUA24NM'])
   assert i not in areas
   areas[i]=(code,name,shape,f.name)
 assert areas.keys()==units.keys(),sorted(units.keys()-areas.keys())
 return areas

def shoreline(items,geo,extra):
    import shapely as sh,pyproj,numpy as np
    units=shapes86()
    refs=[r for r in items if (geo[r][1]==27700 and geo[r][0] in ('','GB')) or r in extra]
    # Compare the native grid and a second position obtained from the displayed coordinates.
    # Northern Ireland uses the Irish grid. Compare only those with a named directory lead.
    native=np.array([items[r][0][2:4] for r in refs],dtype=float)
    mask=np.array([geo[r][1]==29903 for r in refs])
    def project(src,x,y):
        return np.column_stack(pyproj.Transformer.from_crs(src,27700,always_xy=True).transform(x,y))
    if mask.any():native[mask]=project(29903,*native[mask].T)
    reverse=project(4326,*np.round(np.array([items[r][0][4:]for r in refs]),6).T)
    p=sh.points(native);q=sh.points(reverse)
    a=sh.STRtree(p);b=sh.STRtree(q)
    first={};second={};gap={}
    for fid,(code,name,shape,fn) in units.items():
        assert shape.is_valid
        edge=shape.boundary
        for j in a.query(shape,predicate='contains'):
            r=refs[j]
            assert r not in first
            first[r]=fid
            if geo[r][0]=='' or r in extra:
                gap[r]=edge.distance(p[j])
        for j in b.query(shape,predicate='contains'):
            r=refs[j]
            assert r not in second
            second[r]=fid
    out={}
    for j,r in enumerate(refs):
        v=items[r][0]
        old,epsg,err=geo[r]
        u=first.get(r);w=second.get(r)
        if old=='GB'and u and u==w and r not in extra:continue
        code,name,_,src=units.get(u,('','',None,''))
        out[r]=dict(ref=r,name=v[0],easting=v[2],northing=v[3],epsg=epsg,common=old,
            lon=round(v[4],6),lat=round(v[5],6),residual=err,unit=code,area=name,file=src,
            reprojected=units[w][0]if w else '',margin_m=round(gap[r],3)if r in gap else '',
            extension=int(not old and epsg==27700 and u is not None and u==w and gap[r]>15))
    return out
def candidates(items,geo):
    import britpits as b,yearbook
    groups=defaultdict(list);names=defaultdict(list);choices=defaultdict(list)
    for r in yearbook.entries():
        if r['code']=='GB':groups[r['facility']].append(r)
    for r in items:names[b.norm(items[r][0][0])].append(r)
    xml=subprocess.check_output(['pdftotext','-bbox-layout','-f','33','-l','157',b.BOOK,'-'])
    for row in parsed(xml):choices[b.norm(main_name(row['title']))].append(row)
    checks=[];extra=set();reviews={}
    for k,group in sorted(groups.items()):
        t=group[0];name=b.norm(t['name']);grid_hits=set();local=set();valid=set();seen=[]
        assert len({r['operator']for r in group})==1
        for c in choices[name]:
            x,y,w=c['x'],c['y'],c['width']
            town=bool(c['town'])and b.norm(t['place'].split(',')[0])==b.norm(c['town'])
            op=agreement(c['operator'],t['operator'])
            hits=[r for r in names[name] if 0<=items[r][0][2]-x<w and 0<=items[r][0][3]-y<w]
            for r in hits or ['']:
                if r:
                    grid_hits.add(r)
                    if town:local.add(r)
                    if town and op and geo[r][1]==(27700 if w==100 else 29903):
                        valid.add(r);extra.add(r)
                line=dict(facility=k,page=c['page'],column=c['col'],y_pt=c['y_pt'],grid=c['grid'],
                    x=x,y=y,width=w,ref=r,town_match=int(town),operator=op,
                    label='With qualifier'if c['title']!=main_name(c['title'])else 'Full name',
                    title_sha256=sha(c['title'].encode()),operator_sha256=sha(c['operator'].encode()))
                checks.append(line);seen.append(line)
        reviews[k]=(group,names[name],grid_hits,local,valid,seen)
    return reviews,checks,extra
def area_ok(unit,division):
    if not unit:return False
    if unit==division:return True
    # Spelling and the two successor councils only. A nearby town is insufficient.
    return (division,unit) in {('Herefordshire','Herefordshire, County of'),('Durham','County Durham'),
        ('Rhondda Cynon Taff','Rhondda Cynon Taf'),('Cumbria','Cumberland'),('Cumbria','Westmorland and Furness')}
def reconcile(reviews,coast):
    import britpits as b
    accepted={};linked=defaultdict(list);records=[]
    for k,(group,names,hits,local,valid,seen)in reviews.items():
        t=group[0];cand=next(iter(valid)) if len(valid)==1 else ''
        p=coast.get(cand,{})
        why='No exact index name'
        if names:why='No directory cell match'
        if hits:why='Check town'
        if local:why='Check operator or grid'
        if len(local)>1:why='Multiple local references'
        elif cand:
            why='Check county or shoreline'
            if p['unit'] and p['unit']==p['reprojected'] and (p['common']=='GB'or p['extension']) and area_ok(p['area'],t['division']):
                why='Reviewed location'
        if b.OTHER.search(t['name']):why='Check non-extraction use'
        if why=='Reviewed location':linked[cand].append(k)
        line=next((z for z in seen if z['ref']==cand and z['town_match']and z['operator']),{})
        before=b.REVIEWED.get(int(k[3:]),'')
        r=dict(facility=k,old_ref=before,candidate=cand,ref='',reason=why,
            name_count=len(names),grid_refs='|'.join(map(str,sorted(hits))),
            local_refs='|'.join(map(str,sorted(local))),pages='|'.join(dict.fromkeys(str(z['page'])+'.'+str(z['column'])for z in seen if z['ref'])),
            page=line.get('page',''),column=line.get('column',''),width=line.get('width',''),
            method=line.get('operator',''),division=t['division'],ons=p.get('area',''),change='')
        records.append(r)
    for r in records:
        if r['reason']=='Reviewed location':
            if len(linked[r['candidate']])==1:
                r['ref']=r['candidate'];accepted[r['facility']]=r['ref']
            else:r['reason']='Two IDs compete'
        if r['old_ref']!=r['ref']:r['change']='Added' if r['ref'] else 'Withdrawn'
    return records
def run():
    import britpits as b
    items=b.index();geo=b.geocode(items)
    reviews,checks,extra=candidates(items,geo)
    c=shoreline(items,geo,extra)
    results=reconcile(reviews,c)
    print('Coverage',len(c),sum(r['extension']for r in c.values()),Counter(t['reason'] for t in results))
    print('Transitions',Counter(t['change']for t in results))
    print('Withdrawn',[(r['facility'],r['ons'],r['reason'])for r in results if r['change']=='Withdrawn'])
    save('coast',list(c.values()));save('trials',checks);save('links',results)
if __name__=='__main__':run()
