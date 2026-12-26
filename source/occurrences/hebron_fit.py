"""Optional deterministic image replay of the seven Hebron frames.
Run in source/occurrences with original files (see Vugg-regional-sources.csv).
Dependencies: pypdf, numpy, Pillow, pyproj, rasterio, opencv-python-headless.
Creates no imagery. No external services. See Vugg-Hebron.md for limitations.
"""
import cv2 as cv
import numpy as np
import rasterio
from pypdf import PdfReader
import hebron as hb

cv.setNumThreads(1)

def scene(date):
    blocks=[]
    for letter,window,north in [('N',(9400,9996),3600000),('Y',(0,2100),3500040)]:
        with rasterio.open(f'west30/{date}{letter}.tif') as src:
            t=src.transform
            assert src.crs.to_epsg()==32636
            assert (t.a,t.b,t.c,t.d,t.e,t.f)==(10,0,699960,0,-10,north)
            blocks.append(src.read(1,window=(window,(0,1700))))
    return prep(np.clip(np.vstack(blocks).astype('f'),180,5500))

def prep(a):
    b=cv.GaussianBlur(a,(0,0),.7)
    return b-cv.GaussianBlur(b,(0,0),8.)

def affine(centre,scale,angle,dest):
    m=cv.getRotationMatrix2D(centre,angle,scale/10.)
    m[:,2]+=np.array(dest)-np.array(centre)
    return m

def register(sheet,source,x):
    """Correlation of band 4 against the red channel, not visual identification of operations."""
    b=sheet['bar_m']/sheet['bar_px']
    c=sheet['cx'],sheet['cy']
    w,h=sheet['half_w'],sheet['half_h']
    src=source[:,:,0].astype('f')
    if b<9:
        src=cv.GaussianBlur(src,(0,0),3.6/b)
    guess=affine((463,645),14.4,1.1,(536,1243))
    target=guess@np.array([sheet['start_x'],sheet['start_y'],1])
    dx,dy=np.round(target-[w,h]).astype(int)
    pad=133
    clip=x[dy-pad:dy+2*h+pad,dx-pad:dx+2*w+pad]
    assert clip.shape==(2*(h+pad),2*(w+pad))
    peaks=[]
    for factor in (.975,.99,1,1.01,1.025):
        for angle in (.5,1.1,1.7):
            m=affine(c,b*factor,angle,(w,h))
            y=prep(cv.warpAffine(src,m,(2*w,2*h),flags=cv.INTER_LINEAR))
            corr=cv.matchTemplate(clip,y,cv.TM_CCOEFF_NORMED)
            _,cc,_,(i,j)=cv.minMaxLoc(corr)
            px,py=int(i+w+dx-pad),int(j+h+dy-pad)
            corr[max(0,j-6):j+7,max(0,i-6):i+7]=-1
            peaks.append((float(cc),factor,angle,px,py,float(corr.max())))
    return max(peaks)

def centroids(im,k,second=False):
    red,green,blue=cv.split(im.astype('int16'))
    # Page 72 uses yellow. Magenta in Shyoukh also passes red minus green.
    m=np.minimum(green,red)-blue if k==72 else red-green
    n,l,stats,cts=cv.connectedComponentsWithStats((m>115).astype('uint8'))
    low,high={40:(380,500) if second else (400,460),48:(180,240),54:(265 if second else 290,350),63:(110,210 if second else 140),
              72:(70,125),77:(160,210)}[k]
    x,y=cts.T
    sel=(stats[:,4]>low)&(stats[:,4]<high)
    if k==40:sel&=x>260
    if k==48:sel&=y>260
    if k==54:sel&=~((x<245)&(y<462))
    if k==72:sel&=y<450
    return cts[sel]

def replay():
    doc=PdfReader('west30/abuk.pdf')
    def rgb(page,j=0):
        return np.asarray(doc.pages[page-1].images[j].image.convert('RGB'))
    marks=hb.read('marks')
    scores=[]
    scenes={k:scene(k) for k in ['oct','feb']}
    for page,v in hb.SPECS.items():
        # On page 72 object 0 is the contour map, 1 the orthophoto.
        photo=rgb(v['photo_page'],int(page==72))
        a=np.array([[float(r['x']),float(r['y'])] for r in marks if int(r['page'])==page])
        max_delta=''
        if page!=37:
            first=centroids(rgb(page),page)
            second=centroids(rgb(page,1) if page in (48,72) else rgb(page+1),page,True)
            assert {tuple(x) for x in first.round(2)}=={tuple(x) for x in a}
            # Pair the contour map's symbols in native frames, allowing for a
            # full-page JPEG rescale at Injas. Exclude the legend by distance.
            factor=1472/1183 if page==63 else 1
            distances=np.linalg.norm(a[:,None,:]*factor-second,axis=2)
            idx=distances.argmin(axis=1)
            assert len(set(idx))==len(a)
            max_delta=round(float(distances.min(axis=1).max()),2)
            assert max_delta<3,(page,max_delta)
        for date,x in scenes.items():
            cc,f,angle,px,py,other=register(v,photo,x)
            assert (px,py,angle,f)==(v[date+'_x'],v[date+'_y'],1.1,v['factor'])
            assert cc>other and cc>.25
            scores.append(dict(**v,scene=date,peak=round(cc,4),other_peak=round(other,4),
                contour_max_px=max_delta,symbols=len(a)))
            print(page,date,round(cc,4),round(other,4),px,py,len(a),max_delta)
    return scores

if __name__=='__main__':
    import csv
    rows=replay()
    with (hb.ROOT/'Vugg-Hebron-fit.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
