"""Jamaican quarry records and comparison geometry. Run from source/occurrences.
No operator, address, licence-holder or contact fields are exported.
"""
from pathlib import Path
from math import floor,ceil
from collections import Counter,defaultdict
import csv,json,hashlib,io,sys
root=Path('../..')
d=Path('honey28')
read=lambda k:json.loads((d/k).read_bytes())
sha=lambda b:hashlib.sha256(b).hexdigest()
def path(k):return root/f'Vugg-Harbour-{k}.csv'
def rows(k):
 with path(k).open(encoding='utf-8-sig',newline='')as f:return list(csv.DictReader(f))
def table(k,records):
 s=io.StringIO(newline='')
 w=csv.DictWriter(s,fieldnames=list(records[0]),lineterminator='\n')
 w.writeheader();w.writerows(records)
 b=s.getvalue().encode('utf-8-sig')
 if '--write'in sys.argv:
  if not path(k).exists() or path(k).read_bytes()!=b:path(k).write_bytes(b)
 else:assert path(k).read_bytes()==b,k
urls={
 "jm-web.json": "https://www.arcgis.com/sharing/rest/content/items/820514f7a4394991bf355f5b4cc73f99?f=json",
 "jm-view.json": "https://www.arcgis.com/sharing/rest/content/items/820514f7a4394991bf355f5b4cc73f99/data?f=json",
 "ops-item.json": "https://www.arcgis.com/sharing/rest/content/items/836558f0cbab4de3aff42be6e261f894?f=json",
 "ops.json": "https://www.arcgis.com/sharing/rest/content/items/836558f0cbab4de3aff42be6e261f894/data?f=json",
 "app-item.json": "https://www.arcgis.com/sharing/rest/content/items/a82ef2809390465b9e654664bc8590b3?f=json",
 "jm-app.json": "https://www.arcgis.com/sharing/rest/content/items/a82ef2809390465b9e654664bc8590b3/data?f=json",
 "copy-item.json": "https://www.arcgis.com/sharing/rest/content/items/cf29293d97de40be99947070760aaad7?f=json",
 "copy.json": "https://www.arcgis.com/sharing/rest/content/items/cf29293d97de40be99947070760aaad7/data?f=json",
 "jm-item.json": "https://www.arcgis.com/sharing/rest/content/items/10f2a0592aae45579ea469ed853e1b29?f=json",
 "jm-service.json": "https://services6.arcgis.com/3R3y1KXaPJ9BFnsU/ArcGIS/rest/services/JAMMIA_web_map/FeatureServer?f=json",
 "jm-layers.json": "https://services6.arcgis.com/3R3y1KXaPJ9BFnsU/ArcGIS/rest/services/JAMMIA_web_map/FeatureServer/layers?f=json",
 "jm-jis.html": "https://jis.gov.jm/mines-and-geology-division-launches-mineral-information-system/",
 "elev078.tif": "https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N18_00_W078_00_DEM/Copernicus_DSM_COG_10_N18_00_W078_00_DEM.tif",
 "elev079.tif": "https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N18_00_W079_00_DEM/Copernicus_DSM_COG_10_N18_00_W079_00_DEM.tif",
 "elev18-77.tif": "https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N18_00_W077_00_DEM/Copernicus_DSM_COG_10_N18_00_W077_00_DEM.tif",
 "elev17-77.tif": "https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N17_00_W077_00_DEM/Copernicus_DSM_COG_10_N17_00_W077_00_DEM.tif",
 "elev17-78.tif": "https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N17_00_W078_00_DEM/Copernicus_DSM_COG_10_N17_00_W078_00_DEM.tif",
 "jm-12.json": "https://services6.arcgis.com/3R3y1KXaPJ9BFnsU/ArcGIS/rest/services/JAMMIA_web_map/FeatureServer/12/query?where=1%3D1&outFields=OBJECTID%2CStatus%2Cq_mtrl%2CParish%2Cql_id_1%2Cql_locn%2Cql_id&outSR=4326&orderByFields=OBJECTID&f=json",
 "jm-13.json": "https://services6.arcgis.com/3R3y1KXaPJ9BFnsU/ArcGIS/rest/services/JAMMIA_web_map/FeatureServer/13/query?where=1%3D1&outFields=OBJECTID%2CStatus%2Cq_mtrl%2CParish%2Cql_id_1%2Cql_locn%2Cql_id&outSR=4326&orderByFields=OBJECTID&f=json",
 "jm-14.json": "https://services6.arcgis.com/3R3y1KXaPJ9BFnsU/ArcGIS/rest/services/JAMMIA_web_map/FeatureServer/14/query?where=1%3D1&outFields=OBJECTID%2CID%2CNUMBER%2CLOCATION%2CMATERIAL%2CPARISH%2CEASTINGS%2CNORTHINGS&outSR=4326&orderByFields=OBJECTID&f=json",
 "jm-18.json": "https://services6.arcgis.com/3R3y1KXaPJ9BFnsU/ArcGIS/rest/services/JAMMIA_web_map/FeatureServer/18/query?where=1%3D1&outFields=OBJECTID%2CStatus%2Cq_mtrl%2CParish%2Cql_id_1%2Cql_locn%2Cql_id&outSR=4326&orderByFields=OBJECTID&f=json",
 "jm-24.json": "https://services6.arcgis.com/3R3y1KXaPJ9BFnsU/ArcGIS/rest/services/JAMMIA_web_map/FeatureServer/24/query?where=1%3D1&outFields=OBJECTID%2CQL_ID%2CQry_Locn%2CStatus%2Cq_mtrl%2CParish&outSR=4326&orderByFields=OBJECTID&f=json",
 "jm-33.json": "https://services6.arcgis.com/3R3y1KXaPJ9BFnsU/ArcGIS/rest/services/JAMMIA_web_map/FeatureServer/33/query?where=1%3D1&outFields=OBJECTID%2Cql_locn%2Cparish%2Cq_mtrl%2Cstatus%2Cql_id_1&outSR=4326&orderByFields=OBJECTID&f=json",
 "jm-34.json": "https://services6.arcgis.com/3R3y1KXaPJ9BFnsU/ArcGIS/rest/services/JAMMIA_web_map/FeatureServer/34/query?where=1%3D1&outFields=OBJECTID%2Cql_locn%2Cparish%2Cq_mtrl%2Cstatus%2Cql_id&outSR=4326&orderByFields=OBJECTID&f=json",
 "jm-35.json": "https://services6.arcgis.com/3R3y1KXaPJ9BFnsU/ArcGIS/rest/services/JAMMIA_web_map/FeatureServer/35/query?where=1%3D1&outFields=OBJECTID%2Cql_locn%2Cparish%2Cq_mtrl%2Cstatus%2Cql_id&outSR=4326&orderByFields=OBJECTID&f=json",
 "jm-36.json": "https://services6.arcgis.com/3R3y1KXaPJ9BFnsU/ArcGIS/rest/services/JAMMIA_web_map/FeatureServer/36/query?where=1%3D1&outFields=OBJECTID%2Cql_locn%2Cparish%2Cq_mtrl%2Cstatus%2Cql_id&outSR=4326&orderByFields=OBJECTID&f=json",
 "jm-37.json": "https://services6.arcgis.com/3R3y1KXaPJ9BFnsU/ArcGIS/rest/services/JAMMIA_web_map/FeatureServer/37/query?where=1%3D1&outFields=OBJECTID%2Cql_locn%2Cparish%2Cq_mtrl%2Cstatus%2Cql_id&outSR=4326&orderByFields=OBJECTID&f=json",
 "jm-38.json": "https://services6.arcgis.com/3R3y1KXaPJ9BFnsU/ArcGIS/rest/services/JAMMIA_web_map/FeatureServer/38/query?where=1%3D1&outFields=OBJECTID%2Cql_locn%2Cparish%2Cq_mtrl%2Cstatus%2Cql_id&outSR=4326&orderByFields=OBJECTID&f=json",
 "jm-39.json": "https://services6.arcgis.com/3R3y1KXaPJ9BFnsU/ArcGIS/rest/services/JAMMIA_web_map/FeatureServer/39/query?where=1%3D1&outFields=OBJECTID%2Cql_locn%2Cparish%2Cq_mtrl%2Cstatus%2Cql_id&outSR=4326&orderByFields=OBJECTID&f=json",
 "jm-40.json": "https://services6.arcgis.com/3R3y1KXaPJ9BFnsU/ArcGIS/rest/services/JAMMIA_web_map/FeatureServer/40/query?where=1%3D1&outFields=OBJECTID%2Cql_locn%2Cparish%2Cq_mtrl%2Cstatus%2Cql_id%2Cql__id&outSR=4326&orderByFields=OBJECTID&f=json",
 "jm-41.json": "https://services6.arcgis.com/3R3y1KXaPJ9BFnsU/ArcGIS/rest/services/JAMMIA_web_map/FeatureServer/41/query?where=1%3D1&outFields=OBJECTID%2Cql_locn%2Cparish%2Cq_mtrl%2Cstatus%2Cql_id&outSR=4326&orderByFields=OBJECTID&f=json",
 "jm-42.json": "https://services6.arcgis.com/3R3y1KXaPJ9BFnsU/ArcGIS/rest/services/JAMMIA_web_map/FeatureServer/42/query?where=1%3D1&outFields=OBJECTID%2Cql_locn%2Cparish%2Cq_mtrl%2Cstatus%2Cql_id&outSR=4326&orderByFields=OBJECTID&f=json",
 "jm-43.json": "https://services6.arcgis.com/3R3y1KXaPJ9BFnsU/ArcGIS/rest/services/JAMMIA_web_map/FeatureServer/43/query?where=1%3D1&outFields=OBJECTID%2Cql_locn%2Cparish%2Cq_mtrl%2Cstatus%2Cql_id&outSR=4326&orderByFields=OBJECTID&f=json",
 "jm-44.json": "https://services6.arcgis.com/3R3y1KXaPJ9BFnsU/ArcGIS/rest/services/JAMMIA_web_map/FeatureServer/44/query?where=1%3D1&outFields=OBJECTID%2Cql_locn%2Cparish%2Cq_mtrl%2Cstatus%2Cql_id&outSR=4326&orderByFields=OBJECTID&f=json",
 "jm-45.json": "https://services6.arcgis.com/3R3y1KXaPJ9BFnsU/ArcGIS/rest/services/JAMMIA_web_map/FeatureServer/45/query?where=1%3D1&outFields=OBJECTID%2Cql_id%2Cql_locn%2Cparish%2Cq_mtrl%2Cstatus%2CDte_lce_gr%2CDte_exp_lc%2CAcres%2CHectares%2Cql__id%2Cql_id_1%2CDte_lc_gr%2CSep_15_sta&outSR=4326&orderByFields=OBJECTID&f=json",
 "jm-48.json": "https://services6.arcgis.com/3R3y1KXaPJ9BFnsU/ArcGIS/rest/services/JAMMIA_web_map/FeatureServer/48/query?where=1%3D1&outFields=OBJECTID%2CPARISH&outSR=4326&orderByFields=OBJECTID&f=json",
 "jm-45-count.json": "https://services6.arcgis.com/3R3y1KXaPJ9BFnsU/ArcGIS/rest/services/JAMMIA_web_map/FeatureServer/45/query?where=1%3D1&returnCountOnly=true&f=json"
}
web='https://www.arcgis.com/home/item.html?id='
def register(put,links):
 for name,u in urls.items():links[str(d/name).replace('\\','/')]=u
 for r in rows('quarries'):
  if not r['site']:continue
  id=r['site'];code=id.split('-')[0]
  put(id,code,float(r['lon']),float(r['lat']),'Jamaica',r['parish'],r['name'],r['status'],r['material'],'','Quarry',
      r['url'],r['material'],file='honey28/'+r['file'],locator=r['locator'],position='Approximate guide point. '+r['caution'],dated=r['edition'])
def layer(n):return read(f'jm-{n}.json')['features']
def source_geometry():
 import shapely as sh,numpy as np,pyproj,rasterio
 from contextlib import ExitStack
 geo=pyproj.Transformer.from_crs(3857,4326,always_xy=True).transform
 m=pyproj.Transformer.from_crs(4326,3448,always_xy=True).transform
 def polygon(f):
  rings=f['geometry']['rings']
  assert all(r[0]==r[-1]for r in rings)
  return sh.build_area(sh.union_all([sh.LineString(r) for r in rings]))
 mp=lambda s:sh.transform(s,m,interleaved=False)
 par={t['attributes']['PARISH']:mp(polygon(t))for t in layer(48)if '&'not in t['attributes']['PARISH']}
 assert len(par)==14 and all(v.is_valid and not v.is_empty for v in par.values())
 guide=read('jm-view.json')
 op,=[l for l in guide['operationalLayers']if l['title']=='Quarry Operation']
 assert op['itemId']==read('ops-item.json')['id']=='836558f0cbab4de3aff42be6e261f894'
 assert read('jm-web.json')['owner']==read('ops-item.json')['owner']=='MGD_GOJ'
 assert read('jm-app.json')['map']['itemId']==read('copy-item.json')['id']=='cf29293d97de40be99947070760aaad7'
 assert read('app-item.json')['id']=='a82ef2809390465b9e654664bc8590b3'
 assert read('ops-item.json')['modified']==1604352751000 and read('copy-item.json')['modified']==1547746610000
 primary=read('ops.json')['layers'][0]
 assert primary['layerDefinition']['name']=='Quarry_Status_Points'
 g=primary['featureSet']['features']
 lr=next(x for x in read('copy.json')['operationalLayers']if x['title']=='Large Scale Quarry')['featureCollection']['layers'][0]['featureSet']['features']
 assert len(g)==456 and len(lr)==24
 records=[];points={}
 with ExitStack()as stack:
  models={(n,w):stack.enter_context(rasterio.open(d/(f'elev0{w}.tif'if n==18 and w>=78 else f'elev{n}-{w}.tif')))for n,w in [(18,79),(18,78),(18,77),(17,78),(17,77)]}
  for prefix,group in [('JMQ',g),('JML',lr)]:
   newer=prefix=='JMQ'
   for j,r in enumerate(group):
    a=r['attributes'];geom=r['geometry'];fid=a['FID'];assert fid==j
    assert geom['spatialReference']['latestWkid']==3857
    X,Y=geom['x'],geom['y']
    x,y=(round(v,6)for v in geo(X,Y))
    assert -78.5<x<-76.1 and 17.6<y<18.6
    pt=sh.Point(*m(x,y))
    f=models[floor(y),ceil(-x)]
    i,c=f.index(x,y)
    h=f.read(1,window=rasterio.windows.Window(c-1,i-1,3,3))
    assert h.shape==(3,3)and h.min()>=0
    dem=float(h[1,1])
    ql=a['QL__']if newer else a['ql_id']
    assert ql>0
    if newer:assert ql==a['QL_']and fid+(fid>=85)==a['ORIG_FID']
    key=f'{prefix}-{fid}'
    points[key]=pt
    p=a['Parish'].strip()
    alt=a['Parish_1'].strip()if newer else ''
    unit=min(par,key=lambda u:par[u].distance(pt))
    land=par[unit].contains(pt)
    labels={p.replace('St Thomas','St. Thomas'),alt}
    loc=a['Location'if newer else'ql_locn'].strip()
    mat=a['Quarry_Mat'if newer else'q_mtrl'].strip()
    status=a['Licence_St'if newer else'Status'].strip()
    caution=[];hold=''
    if newer:
     if status not in ('Current','Expired'):hold='No current or expired licence label in this record.'
     if alt!=p:caution.append('Parish fields disagree.')
     if not land or dem<=0:hold='Coastal conflict. Both elevation and the parish outline miss this position.'
     elif unit not in labels:hold='Outside the named parish. Inspect the boundary and source plan.'
     if fid==229:
      assert ql==2113 and (p,alt)==('St. Andrew','Clarendon')
      hold='The parish fields disagree and the other use of QL 2113 is at York Town in Clarendon.'
     if unit==alt and unit!=p and land:caution.append('The second parish contains the point.')
    else:
     assert status=='Active'
     if any(v['ql']==ql and v['site']and v['key'].startswith('JMQ-')for v in records):
      hold='A licence record already represents this number. Same operation unproven.'
     if any(v['east']==X and v['north']==Y and v['ql']!=ql for v in records):
      hold='The other edition uses these coordinates with a different number.'
     if not hold:assert land and unit in labels and dem>0
     caution.append('Historical activity label only.')
    if 0<np.count_nonzero(h)<9:caution.append('The 3 by 3 elevation window includes zero cells.')
    caution.append('No present activity or extraction volume inferred.')
    title=(loc or mat)+' · QL '+str(ql)
    date='2 Nov 2020'if newer else'17 Jan 2019'
    label=('Licence marked '+status.lower()if newer else'Quarry marked active')+' in the '+date+' map item'
    file='ops.json'if newer else'copy.json'
    ref=read('ops-item.json'if newer else'copy-item.json')['id']
    records.append(dict(key=key,site=''if hold else key,hold=hold,fid=fid,original_fid=a.get('ORIG_FID',''),ql=ql,location=loc,name=title,material=mat,
     parish=p,second=alt,inside=unit if land else'',parish_m=round(par[p.replace('St Thomas','St. Thomas')].distance(pt),1)if p else'',
     margin_m=round(par[unit].boundary.distance(pt),1),east=X,north=Y,lon=x,lat=y,elevation_m=round(dem,2),positive_cells=int(np.count_nonzero(h)),
     licence=status,application=a['Applicatio'].strip()if newer else'',status=label if not hold else'',caution=' '.join(caution),
     edition=date,file=file,locator=('Quarry_Status_Points'if newer else'Large_Scale_Quarry')+f' · FID {fid} · QL {ql}',url=web+ref))
 assert len(points)==480
 table('quarries',records)
 print('Points',Counter((t['key'][:3],bool(t['site']))for t in records))
 return records,points
def comparison():
 import shapely as sh,pyproj,re
 geo=pyproj.Transformer.from_crs(3857,4326,always_xy=True).transform
 m=pyproj.Transformer.from_crs(4326,3448,always_xy=True).transform
 mp=lambda s:sh.transform(s,m,interleaved=False)
 def polygon(g):return sh.build_area(sh.union_all([sh.LineString(r)for r in g['rings']]))
 pins=rows('quarries')
 points={r['key']:sh.Point(*m(float(r['lon']),float(r['lat'])))for r in pins}
 pairs=[]
 for j,a in enumerate(pins):
  for b in pins[j+1:]:
   same=a['ql']==b['ql']
   zero=(a['east'],a['north'])==(b['east'],b['north'])
   if not(same or zero):continue
   pairs.append(dict(key=a['key']+'_'+b['key'],a=a['key'],b=b['key'],same_number=int(same),same_grid=int(zero),
    same_material=int(a['material'].casefold()==b['material'].casefold()),same_place=int(a['location'].casefold()==b['location'].casefold()),
    separation_m=round(points[a['key']].distance(points[b['key']]),1)))
 table('pairs',pairs)
 survey=[];matches=[];objects={}
 rounds=[12,13,14,18,24,*range(33,45)]
 defs={x['id']:x for x in read('jm-layers.json')['layers']}
 assert read('jm-45-count.json')['count']==len(layer(45))==0
 for k in rounds:
  f=read(f'jm-{k}.json')
  assert f['spatialReference']['wkid']==4326 and not f.get('exceededTransferLimit')
  for r in f['features']:
   a=r['attributes'];g=r.get('geometry')
   number=next((str(a[v]).strip()for v in ('ql_id','ql_id_1','NUMBER','QL_ID')if a.get(v)),'')
   q=re.fullmatch(r'(?:QL\s*)?(\d+)',number)
   ql=str(int(q[1]))if q and int(q[1])else''
   oid=a['OBJECTID'];id=f'{k}-{oid}'
   assert id not in objects
   loc=(a.get('ql_locn')or a.get('LOCATION')or a.get('Qry_Locn')or'').strip()
   par=(a.get('Parish')or a.get('parish')or a.get('PARISH')or'').strip()
   mat=(a.get('q_mtrl')or a.get('MATERIAL')or'').strip()
   status=(a.get('Status')or a.get('status')or'').strip()
   kind='point' if k<24 else 'line'if k==24 else'area'
   if not g:shape=None
   elif k==24:shape=mp(sh.MultiLineString(g['paths']))
   elif k>=33:shape=mp(polygon(g))
   else:shape=sh.Point(*m(g['x'],g['y']))
   if shape is not None:assert not shape.is_empty and shape.is_valid
   objects[id]=shape
   s=dict(key=id,layer=k,oid=oid,title=defs[k]['name'],kind=kind if g else'missing',reported=number,ql=ql,place=loc,parish=par,material=mat,status=status,
    file=f'jm-{k}.json',url=urls['jm-service.json'].split('?')[0]+'/'+str(k))
   survey.append(s)
   for t in pins:
    if t['ql']!=ql:continue
    p=points[t['key']]
    matches.append(dict(key=t['key']+'_'+id,record=t['key'],survey=id,kind=s['kind'],
     distance_m=round(shape.distance(p),2)if g else'',inside=int(shape.contains(p))if g and kind=='area'else'',
     edge_m=round(shape.boundary.distance(p),2)if g and kind=='area'else'',
     parish_text_equal=int(par.casefold()==t['parish'].casefold())if par else'',
     material_text_equal=int(mat.casefold()==t['material'].casefold())if mat else''))
 table('survey',survey);table('matches',matches)
 print('Comparisons',len(pairs),Counter(t['kind']for t in survey),len(matches),sum(x['inside']==1 for x in matches))
 # Compare, do not count separately, point subsets from the earlier service.
 subsets=[]
 for target,pool in [('12','JML'),('18','13')]:
  for r in survey:
   if str(r['layer'])!=target:continue
   p=objects[r['key']]
   if pool=='JML':
    candidates=[(points[t['key']].distance(p),t['key'])for t in pins if t['key'].startswith('JML')]
   else:
    candidates=[(objects[t['key']].distance(p),t['key'])for t in survey if t['layer']==13]
   near,idx=min(candidates)
   peer=next(t for t in (pins if pool=='JML'else survey)if t['key']==idx)
   same=bool(r['ql'])and peer['ql']==r['ql']
   subsets.append(dict(key=r['key'],pool=pool,nearest=idx,distance_m=round(near,4),same_number=int(same),
     same_material=int(peer['material'].casefold()==r['material'].casefold()),same_status=int(r['status']==(peer['licence']if pool=='JML'else peer['status'])),
     tied=sum(abs(n-near)<.0001 for n,code in candidates)))
 table('subsets',subsets)
 guide=read('jm-view.json')['operationalLayers']
 materials=[];leases=[];outlines={}
 names={'Metallic_Occurences':'Metallic occurrence','Barite':'Barite','Gypsum':'Gypsum','Industrial_Grade_Limestone':'Industrial limestone',
 'Ornamental_stones':'Ornamental stone','Pharmaceutical_food_grade_Limestone':'High purity limestone','Salt_Brines':'Salt brine','CLAYS':'Clay',
 'SRA':'Skid resistant aggregate','Marble_Dimensions_stone':'Marble and dimension stone'}
 for v in guide:
  for l in v.get('featureCollection',{}).get('layers',[]):
   name=l['layerDefinition'].get('name','')
   for t in l.get('featureSet',{}).get('features',[]):
    if name not in names and name not in ('SML165','SML172','SML173'):continue
    a=t['attributes'];g=t.get('geometry')
    if g:assert g['spatialReference']['latestWkid']==3857
    if name.startswith('SML'):
     s=mp(sh.transform(polygon(g),geo,interleaved=False))
     assert s.is_valid
     outlines[name]=s
     leases.append(dict(key=name,source_ha=a['Area_ha'],shape_m2=a['Shape_Area'],computed_ha=round(s.area/10000,2),oid=a['OBJECTID'],fid=a['FID']))
     continue
    x,y=(round(n,6)for n in geo(g['x'],g['y']))if g else ('','')
    pt=sh.Point(*m(x,y))if g else None
    alt_x=next(a[k]for k in ('x','X','X_CORD','X_Coordina')if k in a)
    alt_y=next(a[k]for k in ('y','Y','Y_CORD','Y_Cordinat')if k in a)
    dist=round(pt.distance(sh.Point(*m(float(alt_x),float(alt_y)))),1)if g and alt_x and alt_y and -79<float(alt_x)<-75 and 17<float(alt_y)<19 else''
    closest,site=min((pt.distance(points[r['key']]),r['site'])for r in pins if r['site'])if g else(0,'')
    nacl=''
    if name=='Salt_Brines':
     item=re.search(r'([\d.]+)g/litre of Sodium Chloride',a['Notes'])
     if item:nacl=item[1]
    materials.append(dict(key='M'+str(len(materials)+1),layer=name,fid=a['FID'],identifier=a.get('Occurrence',''),
     family=names[name],commodity=a.get('Commoditie')or names[name],description=a.get('Mineral_Pr')or a.get('Type')or a.get('Rock_type')or a.get('Colour')or'',
     place=(a.get('Location')or a.get('Locality')or a.get('Region')or'').strip(),parish=(a.get('Parish')or'').strip(),
     state=a.get('Deposit_St')or a.get('Status')or'',type=a.get('Deposit_Ty')or a.get('Grade')or'',
     NaCl_g_L=nacl,lon=x,lat=y,listed_lon=alt_x,listed_lat=alt_y,delta_m=dist,nearest=site,distance_m=round(closest,1)if g else''))
 print('Areas',leases,'shared',outlines['SML172'].intersection(outlines['SML173']).area/10000)
 print('Resources',len(materials))
 table('resources',materials);table('leases',leases)
 # Same-code outlines may overlap. Keep the point and polygon tests independent.
 intersections=[]
 areas=[s for s in survey if s['kind']=='area'and s['ql']]
 for i,a in enumerate(areas):
  for b in areas[i+1:]:
   if a['ql']!=b['ql']:continue
   x,y=objects[a['key']],objects[b['key']]
   intersections.append(dict(key=a['key']+'_'+b['key'],ql=a['ql'],a=a['key'],b=b['key'],a_m2=round(x.area,2),b_m2=round(y.area,2),
    overlap_m2=round(x.intersection(y).area,2),gap_m=round(x.distance(y),2)))
 table('intersections',intersections)
 a,b=outlines['SML172'],outlines['SML173']
 table('bounds',[dict(key='172_173',overlap_ha=round(a.intersection(b).area/10000,2),union_ha=round(a.union(b).area/10000,2),
  proposal_ha=8335,file='sml.pdf',page=43)])
def pack():
 data={k:rows(k)for k in ('quarries','pairs','survey','matches','subsets','intersections','resources','leases','bounds','yearbook','fluids','thermal','leaches','growth')}
 data['urls']={r['file']:r['url']for r in rows('sources')}
 data['cells']={}
 for r in rows('cells'):
  data['cells'].setdefault(r['key'],[]).append([r[k] for k in ('cell','analyte','value')])
 return data
def audit():
 import statistics,math,re
 from harbour_studies import extra
 data=pack()
 assert data['urls']=={**urls,**extra}
 q={r['key']:r for r in data['quarries']}
 assert len(q)==480 and Counter(r['site'][:3]for r in q.values())=={'JMQ':355,'JML':5,'':120}
 assert {k for k,r in q.items()if r['site'].startswith('JML')}=={'JML-'+str(i)for i in [0,6,12,20,21]}
 for k,r in q.items():
  assert bool(r['site'])!=bool(r['hold']) and r['site']in ('',k)
  assert k.split('-')[1]==r['fid']and r['file'] in data['urls']
  lat=math.degrees(math.atan(math.sinh(float(r['north'])/6378137)))
  lon=math.degrees(float(r['east'])/6378137)
  assert abs(lat-float(r['lat']))<=5.01e-7 and abs(lon-float(r['lon']))<=5.01e-7
 assert len(data['pairs'])==56 and {(r['a'],r['b'])for r in data['pairs']}=={(a,b)for j,a in enumerate(q)for b in list(q)[j+1:]if q[a]['ql']==q[b]['ql']or
  (q[a]['east'],q[a]['north'])==(q[b]['east'],q[b]['north'])}
 survey={r['key']:r for r in data['survey']}
 assert Counter(t['kind']for t in survey.values())==dict(point=736,line=46,area=189,missing=3)
 matches=data['matches']
 assert len(matches)==834 and {(r['record'],r['survey'])for r in matches}=={(a,b)for a,r in q.items()for b,s in survey.items()if r['ql']==s['ql']}
 inside=[r for r in matches if r['inside']=='1']
 assert len(inside)==137 and len({t['record']for t in inside})==134 and len({t['survey']for t in inside})==121
 assert len(data['subsets'])==220 and all(r['same_number']=='1'for r in data['subsets']if r['pool']=='JML')
 assert len(data['resources'])==121 and sum(not r['lon']for r in data['resources'])==3
 assert [t['NaCl_g_L']for t in data['resources']if t['NaCl_g_L']]==['74.4','87.0']
 assert all(not r['nearest']or q[r['nearest']]['site'] for r in data['resources'])
 assert len(data['leases'])==3 and len(data['bounds'])==1 and len(data['yearbook'])==7
 assert len(data['growth'])==10 and len(rows('pages'))==15
 f=data['fluids'];t={r['key']:r for r in data['thermal']}
 assert len(f)==183 and len(t)==199 and len(data['leaches'])==3
 assert Counter(x['host'] for x in f)=={'quartz':130,'sphalerite':53}
 assert len({x['inclusion']for x in f})==182 and [(x['key'],x['repeat'])for x in f if x['repeat']]==[('C21','C30'),('C30','C21')]
 assert sum(bool(r['match'])for r in f)==31 and sum(not r['Th_C'] for r in f)==27
 cells=rows('cells')
 assert Counter(r['kind'] for r in cells if r['unit']=='µg/g')=={'number':3605,'limit':3015,'blank':724}
 assert len(cells)==7365 and len({(r['key'],r['cell'])for r in cells})==len(cells)
 for r in cells:
  raw=r['value']
  assert r['kind']==('blank'if not raw else'limit'if raw.startswith('<')else'number')
  if raw:assert math.isfinite(float(raw.lstrip('<')))
 zn=defaultdict(list)
 for r in f+data['leaches']:
  c=data['cells'][r['key']]
  assert all(re.fullmatch('[A-Z]+'+r['row'],a)for a,b,v in c)
  assert len(c)==(7 if r['key'][0]=='L'else 38 if r['host']=='sphalerite'else 41)
  if r['key'][0]=='L':continue
  if r['match']:
   m=t[r['match']]
   assert m['match']==r['key']and all(m[k]==r[k]for k in ('unit','host','inclusion','group'))
   assert all(abs(float(r[k])-float(m[k]))<1e-6 for k in ('Th_C','salinity_wt'))
  v,=[v for a,k,v in c if k=='Zn66']
  if r['host']=='sphalerite':assert v.startswith('<')
  if r['location']=='Piesberg':zn[r['group']].append(float(v))
 for group,expected in [('group A',[23,100,406,1471]),('group B',[11,618,2029,3408])]:
  a=zn[group];assert [len(a),round(min(a)),round(statistics.median(a)),round(max(a))]==expected
 p=root/'Vugg-Harbour.json'
 if '--sources'in sys.argv and '--write'in sys.argv:p.write_bytes(json.dumps(data,ensure_ascii=False,separators=(',',':')).encode()+b'\n')
 assert json.loads(p.read_bytes())==data
 print('Harbour verified: 360 mapped, 120 held, 834 comparisons, 183 analysis rows, 31 thermal links, 10 growth notes.')
def verify(data,records,manifest,original):
 audit()
 assert {p.name:sha(p.read_bytes())for p in root.glob('Vugg-Harbour*')if p.suffix in ('.csv','.json')}==manifest['harbour_audits']
 assert {k for k in records if k.startswith(('JMQ-','JML-'))}=={r['site']for r in rows('quarries')if r['site']}
 for r in rows('quarries'):
  if not r['site']:continue
  k=r['site'];m=records[k];v=data['regional'][k]
  assert m[:5]==[float(r['lon']),float(r['lat']),r['name'],'Jamaica',r['material']]
  assert v['source']==k[:3]and v['url']==r['url']and v['locator']==r['locator']
  assert (m[6],m[9])==(r['status'],r['parish'])
 world,=[v for v in data['world']if v['code']=='JM']
 assert world['public_records']==548
if __name__=='__main__':
 if '--sources'in sys.argv:
  from harbour_studies import studies
  source_geometry();comparison();studies(d,root,table,urls,sha)
 audit()
