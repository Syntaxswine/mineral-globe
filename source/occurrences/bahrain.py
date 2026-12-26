"""Label references in a printed land-use map, not surveyed quarry boundaries."""
import math
import re
import hashlib
from pathlib import Path
import numpy as np
from pyproj import Transformer

FILES={
    "gulf29/bqeia.pdf": "https://www.nexi.go.jp/environment/info/pdf/eia_17-042_04.pdf",
    "gulf29/alba.pdf": "https://www.albasmelter.com/uploads/ESIA_Report_of_Reduction_Line_6_and_PS5.pdf",
    "gulf29/nihr.pdf": "https://www.nihr.org.bh/EN/MediaHandler/GenericHandler/documents/download/NIHR_2019_En.pdf",
    "gulf29/bhland.html": "https://www.tenderboard.gov.bh/tenderdetails/?id=560%2F2024%2FBTB+%28MUN-CMS-37-2024-M1%29",
    "gulf29/bq.html": "https://www.nationalquarry.net/",
    "gulf29/jid.json": "https://api.crossref.org/works/10.1111/aae.12026",
    "gulf29/omanCross.json": "https://api.crossref.org/works/10.1016/j.gca.2021.11.012",
    "gulf29/oman.xml": "https://api.elsevier.com/content/article/PII:S0016703721006578?httpAccept=text/xml",
    "gulf29/jabal.pdf": "https://wiredspace.wits.ac.za/server/api/core/bitstreams/7e092d50-bf36-4c26-808b-cc8a2649c068/content"
}
OUT=Path('../..')
base='gulf29/'
mapurl=FILES[base+'bqeia.pdf']+'#page=33'
earth=Transformer.from_crs(32639,4326,always_xy=True)
grid=Transformer.from_crs(4326,32639,always_xy=True)

# X and Y grid intersections in the 1202 x 1700 JPX, from the upper left.
# Each coefficient is estimated on its own axis. Half pixels allowed.
ticks=[('E',454000+2000*i,x) for i,x in enumerate((160.5,322,484,646,808,970,1132))]
ticks+=[('N',2892000-2000*i,y) for i,y in enumerate((102.5,264.5,426.5,588.5,750.5,912.5,1074.5,1236.5,1398.5))]
boxes=[('BHR-1','Quarry',(610,1296,673,1315)),('BHR-2','Askar Landfill Site',(632,1070,701,1131))]
def fit():
    models={}
    controls=[]
    for axis in ('E','N'):
        marks=[(v,p) for a,v,p in ticks if a==axis]
        value,pixel=np.asarray(marks).T
        slope,b=np.polyfit(pixel,value,1)
        models[axis]=(slope,b)
        for i,(v,p) in enumerate(marks):
            m,c=np.polyfit(np.delete(pixel,i),np.delete(value,i),1)
            controls.append(dict(axis=axis,pixel=p,utm_m=v,residual_m=round(slope*p+b-v,3),
                 leave_out_residual_m=round(m*p+c-v,3),source=mapurl))
    return models,controls

def positions():
    text=Path(base+'bq.html').read_text('utf8')
    marker=re.search(r'position:\s*new google.maps.LatLng\(([\d.]+),([\d.]+)\)',text)
    lat,lon=map(float,marker.groups())
    assert (lat,lon)==(26.010102,50.5985188) and 'National Quarries' in text
    mx,my=grid.transform(lon,lat)
    models,controls=fit()
    assert max(abs(c['leave_out_residual_m']) for c in controls)<10
    result=[]
    for key,label,box in boxes:
        x0,y0,x1,y1=box
        px,py=(x0+x1)/2,(y0+y1)/2
        e,n=[np.polyval(models[a],p) for a,p in [('E',px),('N',py)]]
        lng,lt=earth.transform(e,n)
        result.append(dict(site=key,label=label,pixel_box=' '.join(map(str,box)),
            centre_x=px,centre_y=py,easting=round(e,1),northing=round(n,1),
            longitude=round(lng,6),latitude=round(lt,6),
            text_width_m=round(abs((x1-x0)*models['E'][0])),text_height_m=round(abs((y1-y0)*models['N'][0])),
            company_lon=lon,company_lat=lat,marker_offset_m=round(math.hypot(e-mx,n-my)),
            decision='Label only. Marker comparison does not identify the operator or face.',
            locator='Environment Arabia · Fig. 3.2 · July 2017 · report p. 22, PDF 33 · image 74 0 · UTM 39N WGS84',
            url=mapurl,company=FILES[base+'bq.html']))
    return result,controls

def events():
    items=[
      ('BHR-2','1986 onward as reported','2019','nihr.pdf',109,'¶25','The national report describes disposal at Askar in a former or repurposed rock quarry. The date belongs to waste disposal.'),
      ('BHR-2','2014 assessment','2014','alba.pdf',78,'opening paragraph, Fig. 19 and following text','Open quarries supplied rock and limestone. The reported filled area of about 2.4 km² and mean 15 m depth concern waste, not the orebody.'),
      ('BHR-1','July 2017 map','2017','bqeia.pdf',33,'Fig. 3.2 · south of the 5 km circle','The map labels a quarry. Its material and its ownership are unspecified.'),
      ('BHR-2','July 2017 map','2017','bqeia.pdf',33,'Fig. 3.2 · hatched area','The landfill label is a location reference for the earlier quarry use. The industrial shading is not an excavation boundary.'),
      ('district','2024 tender','2024','bhland.html',0,'560/2024/BTB · scope','An assessment was requested for a new landfill in a quarry west of Askar. The tender does not identify either label or establish completion.'),
      ('district','undated company pin','','bq.html',0,'Location map · marker.position','A company location is not a third excavation. No lease or operating period links it to a specific label.'),
      ('elsewhere','Jiddah Island','2013','jid.json',0,'Højlund · 10.1111/aae.12026','A separate historical stone quarry lead. No surveyed position from the article metadata.')]
    return [dict(scope=scope,event=event,edition=date,source=file,locator=locator,note=note,
        url=(FILES[base+file]+('#page='+str(pg) if pg else '')) if file!='jid.json' else 'https://doi.org/10.1111/aae.12026',
        sha256=hashlib.sha256(Path(base+file).read_bytes()).hexdigest())
        for scope,event,date,file,pg,locator,note in items]

def register(put,table):
    rows,controls=positions()
    history=events()
    for r in rows:
        old=r['site']=='BHR-2'
        commodity='Limestone, Rock' if old else ''
        put(r['site'],'BHR',r['longitude'],r['latitude'],'Bahrain','Southern Governorate · Askar and Jaww',
            'Askar landfill · earlier open quarries' if old else 'Quarry south of Askar landfill',
            'Quarry reuse · 2014 assessment' if old else 'Quarry label · 2017 map',
            commodity,'','Quarry',mapurl,commodity,locator=r['locator'],file=base+'bqeia.pdf',sourceRow=r['site'],
            accuracy='Land-use label centre. Text spans about '+str(r['text_width_m'])+' m. No surveyed pit limit.',
            references='Two land uses, no count of operators. Opening, closure and current activity remain unknown.')
    for key,v in [('labels',rows),('controls',controls),('history',history)]:
        table('Vugg-Bahrain-'+key+'.csv',v)
    return dict(labels=rows,events=history)
