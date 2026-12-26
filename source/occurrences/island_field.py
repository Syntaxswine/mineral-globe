"""Rebuild Cayman map locations, Bermuda field sections and Larga water-isotope readings.
Inputs are registered in inventory_inputs. Only --imagery accesses the network.
"""
import hashlib
import io
import json
import re
import subprocess
from collections import defaultdict
from decimal import Decimal as D
from functools import lru_cache
from itertools import combinations
from pathlib import Path

import numpy as np
from PIL import Image
from pypdf import PdfReader
from pyproj import Transformer
import shapely as sh
from caribbean import groups
from inventory_inputs import INPUTS

PRODROMUS='https://repository.si.edu/bitstream/handle/10088/1559/Bermuda_Prodromus.pdf'
HIGHSTAND='https://repository.si.edu/server/api/core/bitstreams/f68bb74d-9fdd-444f-8e6b-50bd5c3a9210/content'
SCENES={'kyjune.rgb':'44032ea4d54cd85b','kysept.rgb':'35974373a001cbf0'}
sha=lambda b:hashlib.sha256(b).hexdigest()
clean=lambda s:' '.join(s.split())
FILE='kygeo.pdf'

def imagery():
    import rasterio
    from rasterio.windows import Window
    with rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',GDAL_HTTP_TIMEOUT='60'):
        for name,pin in SCENES.items():
            with rasterio.open(INPUTS[name]) as f:
                w=Window(6115,5599,2681,1553)
                assert f.crs.to_epsg()==32617 and tuple(f.window_transform(w))[:6]==(10,0,461110,0,-10,2144030)
                raw=f.read(window=w).tobytes()
                assert sha(raw).startswith(pin)
                path=Path(name)
                if path.exists():assert path.read_bytes()==raw
                else:path.write_bytes(raw)

@lru_cache(None)
def digest(file):
    return sha(Path(file).read_bytes())

@lru_cache(None)
def pages(f):
    return subprocess.check_output(['pdftotext','-layout','-enc','UTF-8',f,'-'],
                                   stderr=subprocess.DEVNULL).decode().split('\f')

def proof(f,n,*anchors):
    txt=clean(pages(f)[n-1])
    for a in anchors:assert a in txt,(f,n,a)
    return dict(file=f,page=n,file_sha256=digest(f),text_sha256=sha(txt.encode()),url=INPUTS[f]+'#page='+str(n))

def fit(fig,raster,check=False):
    # Match separate blocks with zero-mean normalized cross-correlation.
    # Nominal 2 miles / 339 pixels. Match only areas clear of coloured overlays.
    A=np.mean(fig.astype(float),axis=2);B=np.mean(raster.astype(float),axis=2)
    C=np.array([[.950,-.004],[.004,.950],[553.,286.]])
    from numpy.lib.stride_tricks import sliding_window_view
    step=30 if check else 36
    for scale,radius in [(3,30),(2,12),(1,4)]:
        matches=[]
        for y in range(111 if check else 65,1170,93):
            for x in range(99 if check else 53,1710,93):
                if (x<100 and y>1050) or (x>1570 and y<165):continue
                # Mask coloured linework, study limits and parcels.
                crop=fig[y-42:y+43,x-42:x+43,:].astype(float)
                if np.count_nonzero((np.max(crop,axis=-1)>220)&(np.ptp(crop,axis=-1)>45))>6:continue
                cy,cx=np.mgrid[-step:step+1:scale,-step:step+1:scale]
                u,v=np.stack([cx.ravel(),cy.ravel()],axis=-1).dot(np.linalg.inv(C[:2])).round().astype(int).T
                target=A[y+v,x+u]
                if np.std(target)<12:continue
                target-=np.mean(target)
                bx,by=np.rint([x,y,1]@C).astype(int)
                span=step+radius
                sample=B[by-span:by+span+1:scale,bx-span:bx+span+1:scale]
                rows=sliding_window_view(sample,cx.shape).reshape(-1,len(target))
                rows=rows-rows.mean(axis=1)[:,None]
                cc=(rows@target)/np.maximum(np.sqrt(np.sum(rows**2,axis=1)*np.sum(target**2)),1e-6)
                ind=cc.argmax()
                j,i=divmod(ind,1+radius*2//scale)
                if cc[ind]>.60:
                    matches.append([x,y,bx+i*scale-radius,by+j*scale-radius,cc[ind]])
        m=np.array(matches)
        keep=np.ones(len(m),bool)
        X=np.c_[m[:,:2],np.ones(len(m))]
        for cut in [22,10,6,4,3]:
            C=np.linalg.lstsq(X[keep],m[keep,2:4],rcond=None)[0]
            err=np.linalg.norm(X@C-m[:,2:4],axis=1)
            keep=err<=cut
    # The last cut reports outliers. Refit only to the final consensus.
    C=np.linalg.lstsq(X[keep],m[keep,2:4],rcond=None)[0]
    err=np.linalg.norm(X@C-m[:,2:4],axis=1)
    points=[dict(x=int(x),y=int(y),col=int(i),row=int(j),correlation=round(c,4),
                 residual_m=round(e*10,2),retained=int(ok)) for (x,y,i,j,c),e,ok in zip(m,err,keep)]
    return C,points

def cayman():
    page=PdfReader(FILE).pages[17]
    assert '/VP' not in page
    image=page['/Resources']['/XObject']['/Image140']._data
    rgb=np.array(Image.open(io.BytesIO(image)))
    assert rgb.shape==(1362,1762,3)
    controls=[]
    models=[]
    for i,(file,pin) in enumerate(SCENES.items()):
        assert digest(file).startswith(pin)
        C,pts=fit(rgb,np.fromfile(file,dtype='uint8').reshape(3,1553,2681).transpose(1,2,0),bool(i))
        assert sum(p['retained'] for p in pts)==[33,18][i]
        models.append(C)
        controls.extend(dict(file=file,**p,scene_sha256=digest(file),map_image_sha256=sha(image),url=INPUTS[file]) for p in pts)
    # Codes identify nearby patches of one class. Do not equate one fill with one parcel or pit.
    # Groups are indexed by decreasing component size, then first pixel.
    legend=[
        ('Active',1156,1255,[5,5,6,5,5,4,5,4,4,4,11]),
        ('Completed',1156,1290,[1,8,7,1,10,2]),
        ('Not active',1340,1255,[3,3,9]),
        ('Proposed',1340,1290,[0]*8)]
    cores=[]
    fwd=Transformer.from_crs(32617,4326,always_xy=True).transform
    prov=proof(FILE,18,'Figure 6: Quarry Locations')
    for kind,u,v,labels in legend:
        r=rgb[v,u].astype(int)
        yy,xx=np.nonzero(np.max(np.abs(rgb[:1200].astype(np.int16)-r),axis=2)<18)
        blobs=[a for a in groups(zip(xx.tolist(),yy.tolist())) if len(a)>=12]
        assert len(blobs)==len(labels)
        for rank,(seq,g) in enumerate(zip(labels,blobs),1):
            pts=np.array(g)
            # Keep point inside its own fill, even when the mean falls outside.
            x,y=pts[np.argmin(np.sum((pts-pts.mean(0))**2,axis=1))].tolist()
            xy=[np.array([x,y,1])@c for c in models]
            dx,dy=xy[0]
            lon,lat=fwd(461110+10*(dx+.5),2144030-10*(dy+.5))
            cores.append(dict(site='KYQ-'+str(seq) if seq else '',kind=kind,rank=rank,x=x,y=y,pixels=len(g),
                lon=round(lon,5),lat=round(lat,5),fit_shift_m=round(np.linalg.norm(xy[0]-xy[1])*10,1),
                swatch_x=u,swatch_y=v,**prov))
    return cores,controls

def bermuda():
    # Manual transcriptions from the scientific articles. The coordinate pair is a field exposure.
    obs=[
        (1,'Wilkinson Quarry','UWQ 1 · east wall',21,8.9,42,52.2,8,'15 Feb 1999 · Lower Town Hill limestone fissure',
         'Reddish sediment fills a fissure. The site description identifies Lower Town Hill even though the quarry also worked older rock.'),
        (1,'Wilkinson Quarry','UWQ 8 · north wall',21,13.9,42,53.2,8,'10 Nov 2003 · Walsingham Formation',
         'The early fossil fissure was nearby. Its identity with UWQ 8 is unproven.'),
        (2,'Biermans Quarry','NE wall',19,0.5,43,45.3,9,'Locality 10 · Town Hill, Smiths Parish',
         'The authors describe this wall as disused. The bird bones have no precise position within the quarry.'),
        (3,'Government Quarry','Calonectris · NW face',20,28.3,42,27.4,2,'§2 · horizontal crevice excavated in 1981',
         'A fossil locality within the quarry. The depot and the UGQ 4 section have different spatial support.')]
    geo=json.loads(Path('bmstrata.geojson').read_bytes())
    assert len(geo['features'])==507 and not geo.get('exceededTransferLimit')
    units=[(sh.geometry.shape(f['geometry']),f['properties']) for f in geo['features']]
    out=[]
    for i,name,label,a,b,c,d,n,where,limit in obs:
        x=-(64+c/60+d/3600)
        y=32+a/60+b/3600
        row,=[r for g,r in units if g.contains(sh.Point(x,y))]
        raw=f'32°{a}′{b:04.1f}″ N 64°{c}′{d:04.1f}″ W'
        url=(HIGHSTAND if i==3 else PRODROMUS)+'#page='+str(n)
        out.append(dict(site='BMQ-'+str(i),name=name,wall=label,dms=raw,lon=round(x,6),lat=round(y,6),page=n,
              locator=where,caution=limit,source='Olson & Hearty · §2' if i==3 else 'Olson et al. 2005 · localities 8–10',
              url=url,reading='Manual · PDF bytes unavailable locally',map_unit=row['GEOLOGY'],object_id=row['OBJECTID'],
              layer_url=INPUTS['bmstrata.geojson'],layer_sha256=digest('bmstrata.geojson')))
    return out

def sections():
    rows=[]
    def part(site,key,n,caption,event,limit,f=None,*anchors):
        src=proof(f,n,*anchors) if f else dict(file='',page=n,file_sha256='',text_sha256='',url=PRODROMUS+'#page='+str(n))
        rows.append(dict(site=site,section=key,locator=caption,observation=event,limit=limit,**src))
    part('BMQ-1','UWQ 8',8,'Olson et al. · locality 8','Floor calcite flowstone · 62.9 ± 1.5 ka. Ceiling stalactites · 55.2 ± 0.9 ka. Both U/Th.',
         'Two dated positions. Neither date measures mining or the full duration of deposition.')
    part('BMQ-2','Town Hill',9,'Olson et al. · locality 10','Lower Town Hill, red soil, Upper Town Hill.',
         'The glacial interpretation of the soil is tentative. These are stratigraphic units.')
    part('BMQ-2','BQ',4,'Hearty & Vacher 1994 · right column','Bierman’s, Rocky Heights and DeSilva refer to one quarry.',
         'Historical names. No current operator inferred.','bmage.pdf','Rocky Heights','DeSilva')
    part('BMQ-3','UGQ 4',10,'Kindler & Hearty 2000 · p. 50, right column','Erosion separates travertine 4c below from pebbly calcarenite 4d above.',
         'This section is distinct from Calonectris. The mapped point does not locate UGQ 4.','bmugq.pdf','erosional','4d','4c')
    part('BMQ-3','BER 1',10,'Kindler & Hearty 2000 · p. 50, cement description','Early bladed or fibrous rims precede equant to bladed cement at contacts and in pores. Both are now low-Mg calcite.',
         'The proposed original aragonite or high-Mg calcite is an interpretation of texture.','bmugq.pdf','isopachous rims','low-Mg calcite','equant to bladed')
    part('BMQ-3','BER 1',11,'Fig. 14 · base of 4d, UGQ 4','Two cement generations overlie the travertine contact.',
         'Marine origin of the inner rim is the authors’ inference. No inclusion chemistry measured here.','bmugq.pdf','Sample BER 1','two generations','travertine')
    return rows

def larga():
    file='pr22s.pdf'
    single=[]
    means=[]
    refs=proof('pr22.pdf',3,'In total, 64','30 different depth intervals','hydraulic crusher','L2130-I, Picarro')
    for n in (2,3,4,5):
        src=proof(file,n)
        num=0
        for line in pages(file)[n-1].splitlines():
            fields=line.split()
            if not fields or not fields[0][0].isdigit():continue
            num+=1
            key=fields[0].rstrip('*')
            common=dict(id=key,star=int(fields[0].endswith('*')),data_row=num,row_sha256=sha(clean(line).encode()),**src)
            if n!=5:
                assert len(fields)==9 and re.fullmatch(r'\d+[abc]?_[ABC]',key)
                single.append(dict(**common,depth_mm=fields[1],depth_error=fields[2],water_uL=fields[3],
                    water_uL_g=fields[4],o18=fields[5],o18_error=fields[6],h2=fields[7],h2_error=fields[8]))
            else:
                assert len(fields) in (11,17)
                labels='age_ka age_error water_uL_g o18 o18_error h2 h2_error calcite_o18 calcite_error Ta Ta_error Tb Tb_error Tc Tc_error'.split()
                means.append(dict(**common,n=int(fields[1]),**dict(zip(labels,fields[2:]+['']*6)),
                                  paper_sha256=refs['file_sha256'],paper_url=refs['url']))
    # Predeclared neighbourhood. Allow adjacent number 20 for 19 only as a separate sensitivity check.
    def number(k):return int(re.match(r'\d+',k)[0])
    for row in means:
        stem=number(row['id'])
        pool=[r for r in single if number(r['id'])==stem]
        def matches(records,attributes):
            return [' + '.join(r['id'] for r in subset) for subset in combinations(records,row['n'])
                    if all(abs(sum(D(r[k]) for r in subset)-D(row[k])*len(subset))<=D('.01')*len(subset)
                           for k in attributes)]
        keys=['o18','h2']
        candidates=matches(pool,keys)
        both=matches(pool,keys+['water_uL_g'])
        expanded=matches([r for r in single if number(r['id']) in (19,20)],keys) if stem==19 else []
        row.update(oxygen_only=' | '.join(matches(pool,['o18'])),
                   hydrogen_content=' | '.join(matches(pool,['h2','water_uL_g'])),
                   hydrogen_only=' | '.join(matches(pool,['h2'])),
                   pool=' '.join(r['id'] for r in pool),n_matches=len(candidates),
                   isotope_matches=' | '.join(candidates),content_matches=' | '.join(both),
                   alternate=' | '.join(expanded))
    return single,means

def build():
    cores,controls=cayman()
    walls=bermuda()
    single,means=larga()
    return dict(cores=cores,controls=controls,walls=walls,sections=sections(),readings=single,means=means)

def register(put,table):
    data=build()
    for name,items in data.items():table('Vugg-Shore-'+name+'.csv',items)
    by=defaultdict(list)
    for row in data['cores']+data['walls']:
        if row['site']:by[row['site']].append(row)
    for code,items in sorted(by.items()):
        ky=code.startswith('KYQ-')
        r=items[0]
        points=[(p['lon'],p['lat']) for p in items]
        status=r['kind']+' · survey class' if ky else 'Historical extraction documented'
        name='EWA · quarry area '+code[4:] if ky else r['name']
        mat='' if ky else 'Limestone'
        where='Grand Cayman' if ky else 'Smiths Parish' if code=='BMQ-2' else 'Hamilton Parish'
        label='EWA §3.8 · Figure 6 · '+r['kind'] if ky else r['wall']+' · '+r['locator']
        detail=('Coloured areas grouped by proximity within one legend class. No operator or separate quarry count inferred.'
                if ky else r['caution'])
        pos=('Registered map · approximate, not a parcel boundary' if ky else 'Published field exposure · datum unspecified')
        put(code,code[:3],*points[0],'Cayman Islands' if ky else 'Bermuda',where,name,status,mat,'','Quarry',r['url'],mat,
            file=FILE if ky else 'bmenv.pdf' if code!='BMQ-2' else 'bmage.pdf',position=pos,
            dated='2024 assessment' if ky else 'Historical sections',locator=label,references=detail,shore=code,shore_points=points)
    return data

if __name__=='__main__':
    import sys
    if sys.argv[1:]==['--imagery']:imagery()
    else:print({k:len(v) for k,v in build().items()})
