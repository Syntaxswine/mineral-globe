"""Estimate areas from green symbols on Mayotte COPIL 2, slide 18.
Coordinates measure pixel centres, origin at the top left. Tangents use RGM04 / UTM 38S.
The legend distinguishes authorized areas, historical workings and image interpretations.
"""
import hashlib
import json
import subprocess
import tempfile
from pathlib import Path
import numpy as np
import pyproj
import shapely as sh
from PIL import Image
from inventory_inputs import INPUTS

report='may-copil.pdf'
coast='may-communes.json'
def markers():
    with tempfile.TemporaryDirectory() as temp:
        prefix=str(Path(temp)/'page')
        subprocess.run(['pdfimages','-f','18','-l','18','-j',report,prefix],check=True,stderr=subprocess.DEVNULL)
        src=Path(prefix+'-002.jpg')
        fingerprint=hashlib.sha256(src.read_bytes()).hexdigest()
        with Image.open(src) as im:
            assert im.size==(507,719)
            rgb=np.asarray(im,dtype=float)
    centres=[]
    for u,v in [(296,176),(333,192),(258,544)]:
        r,g,b=rgb[v-6:v+7,u-6:u+7].transpose(2,0,1)
        y,x=np.where((g-r>70)&(g-b>40))
        assert 40<=len(x)<=58
        centres.append([round(u+x.mean()-6,2),round(v+y.mean()-6,2)])
    return fingerprint,rgb,np.array(centres)
def estimate():
    fingerprint,im,greenpts=markers()
    j=json.loads(Path(coast).read_bytes())['features']
    def trans(co1,co2):return pyproj.Transformer.from_crs(co1,co2,always_xy=True)
    proj=trans(4326,4471);inv=trans(4471,4326)
    polys={f['properties']['nom']:sh.transform(sh.geometry.shape(f['geometry']),proj.transform,interleaved=False) for f in j}
    land=sh.union_all(list(polys.values()))
    parts=sorted(sh.get_parts(land),key=lambda g:-g.area)
    red,green,blue=im.transpose(2,0,1)
    hue=red-blue
    # Constrain candidate transitions to a narrow strip along the outer shoreline.
    # Positive land scores discriminate shaded beige from pale blue water.
    signal=np.clip((hue+45)/40,0,1)
    def sample(poly):
     curve=poly.exterior
     # 0.17 km spacing and a 70 metre tangent offset
     distances=np.arange(0,curve.length,170)
     def along(d):
      return sh.get_coordinates(sh.line_interpolate_point(curve,d%curve.length))
     p=along(distances)
     v=along(distances+70)-along(distances-70)
     n=np.stack([-v[:,1],v[:,0]],axis=1)
     n/=np.maximum(1,np.linalg.norm(n,axis=1)[:,None])
     n[sh.contains_xy(poly,*(p+n*100).T)]*=-1
     return p,n
    ps,ns=sample(parts[0])
    p0=np.array([516000,8584000])
    def project(x,params):
     a,b,m=params
     return (x-p0)*[1,-1]/m+[a,b]
    def align(params,ps,ns):
     u=project(ps,params)
     normal=ns*[1,-1]
     offsets=np.arange(-12,13)
     pts=np.rint(u[:,None,:]+normal[:,None,:]*offsets[None,:,None]).astype(int)
     x,y=pts.transpose(2,0,1)
     valid=(x.min(1)>0)&(x.max(1)<506)&(y.min(1)>0)&(y.max(1)<611)
     values=signal[y.clip(0,610),x.clip(0,505)]
     # Require sustained land then water on opposite sides of a detected edge.
     c=np.cumsum(values,axis=1)
     edge=(2*c[:,5:-5]-c[:,:-10]-c[:,10:])/5
     good=(edge.max(axis=1)>.62)&valid
     dist=offsets[5:-5][edge.argmax(axis=1)]+.5
     return normal[good],dist[good],ps[good],good
    def fit(p,n):
     params=[237,311,64.1]
     for iteration in range(12):
      normal,ds,z,_=align(params,p,n)
      jac=np.column_stack([normal,-np.sum(normal*(z-p0)*[1,-1],axis=1)/params[2]**2])
      w=(1+(ds/(5 if iteration<5 else 2.7))**2)**(-.5)
      params+=np.linalg.lstsq(jac*w[:,None],ds*w,rcond=None)[0]
     return params
    def ground(px,params):
     return (px-params[:2])*[1,-1]*params[2]+p0
    q=fit(ps,ns)

    # Withhold Petite Terre (part 1) completely. This measures coastal fit
    # along normals only, conditional on finding a usable blue-to-land transition.
    _,err,_,valid=align(q,*sample(parts[1]))
    assert len(err)>=60 and np.percentile(abs(err),90)<5
    assert abs(q[2]*78-5000)<90
    return (fingerprint,greenpts,q,inv,ground(greenpts,q),polys,len(valid),len(err),
            round(float(np.percentile(abs(err),90)*q[2])))
def register(put,table,yt):
    fp,markers,q,inv,ground,polys,total,n,err=estimate()
    rows=[]
    source=INPUTS[report]+'#page=18'
    sha=hashlib.sha256(Path(report).read_bytes()).hexdigest()
    for i,(xy,p) in enumerate(zip(markers,ground,strict=True),1):
        x,y=map(lambda v:round(v,4),inv.transform(*p))
        assert yt.contains(sh.Point(x,y))
        name,=[k for k,v in polys.items() if v.contains(sh.Point(p))]
        assert name==('Bandrele' if i==3 else 'Koungou')
        note=('The only green phonolite symbol. The authorized list names ETPC at M’tsamoudou. The point lies close to the generalized municipal boundary.' if i==3 else
              'The authorized list names IBS at Miangani (Kangani) and ETPC at Koungou. Two green basalt symbols lack individual operator labels. This symbol has no firm operator link.')
        label=['Northern basalt · western symbol','Northern basalt · eastern symbol','M’tsamoudou · phonolite area'][i-1]
        item=dict(site='YTQ-'+str(i),label=label,material='Phonolite' if i==3 else 'Basalt',note=note,
                  file=report,page=18,source=source,sha256=sha,image_sha256=fp,pixel_x=float(xy[0]),pixel_y=float(xy[1]),
                  pixel_at_516000_e=round(float(q[0]),6),pixel_at_8584000_n=round(float(q[1]),6),
                  metres_per_pixel=round(float(q[2]),6),holdout_attempts=total,holdout_edges=n,
                  holdout_p90_m=err,longitude=x,latitude=y,commune=name,
                  boundary_distance_m=round(polys[name].boundary.distance(sh.Point(p))))
        rows.append(item)
        put(item['site'],'YTQ',x,y,'Mayotte',name,label,'Authorised · 6 Nov 2024',item['material'],'','',source,item['material'],
            locator=f'COPIL 2 · slide 18 · green symbol {i} · pixel {xy[0]}, {xy[1]}',file=report,
            position='Map symbol only · approximate to hundreds of metres',mayotte=item)
    table('Vugg-Mayotte.csv',rows)
