"""Offline check of Fig. 5-2 against three Sentinel-2 B04 granules.
Run python ice_register.py --fetch to recover missing B04 ranges only.
Do not distribute the WorldView image. Byte positions refer to the frozen IEE.
"""
from pathlib import Path
from io import BytesIO
import hashlib,json,struct,zlib
import numpy as np
from PIL import Image
from inventory_inputs import INPUTS
P=Path('literature/icefield')
SCENES=['S2B_58CEU_2021'+date+'_0_L2A' for date in ('0117','0123','0222')]

def raster(page):
    offset,size,digest={
        9:(439476,694397,'87a515d80f6d91bbe3ba427278503fd0d79a754fa815a2c96092d78e41c49b02'),
        10:(1137043,652989,'c84a21973a51ff142c27d056e91f22b4ba25a4b652a634eb5bc6b6589e33e0c8')
    }[page]
    data=(P/'mcm21.pdf').read_bytes()[offset:offset+size]
    assert hashlib.sha256(data).hexdigest()==digest
    return np.asarray(Image.open(BytesIO(data))).astype(float)

def part(scene,k):
    path=P/f'{scene}-{k}.bin'
    url,r=INPUTS[path.as_posix()].split('#')
    a,b=map(int,r[6:].split('-'))
    return path,url,a,b

def fetch():
    import urllib.request
    for scene in SCENES:
        for k in ('header',36,47):
            path,url,a,b=part(scene,k)
            if not path.exists():
                req=urllib.request.Request(url,headers={'Range':f'bytes={a}-{b}'})
                with urllib.request.urlopen(req,timeout=60) as res:
                    assert res.status==206 and res.headers['Content-Range'].startswith(f'bytes {a}-{b}/')
                    data=res.read()
                assert len(data)==b-a+1
                path.write_bytes(data)

def check_tiles(scene):
    info=next(q for q in json.loads((P/'summer.json').read_bytes())['features'] if q['id']==scene)
    path,url,_,_=part(scene,'header')
    assert info['assets']['red']['href']==url and info['properties']['s2:processing_baseline']=='02.14'
    header=path.read_bytes()
    def read(fmt,k):return struct.unpack_from('<'+fmt,header,k)
    i=read('I',4)[0]
    tags={a[0]:a[-1] for a in [read('HHII',i+2+n*12) for n in range(read('H',i)[0])]}
    assert [tags[k] for k in (256,257,259,317,322,323)]==[10980,10980,8,2,1024,1024]
    assert read('6d',tags[33922])==(0,0,0,499980,1400020,0) and read('3d',tags[33550])[:2]==(10,10)
    for k in (36,47):
        path,src,a,b=part(scene,k)
        assert src==url and path.stat().st_size==b-a+1
        assert [read('I',tags[t]+4*k)[0] for t in (324,325)]==[a,b-a+1]

def reflectance(granule):
    tiles=[]
    for tile in (36,47):
        blob=(P/f'{granule}-{tile}.bin').read_bytes()
        tiles.append(np.frombuffer(zlib.decompress(blob),'<u2').reshape(1024,1024).cumsum(1,dtype='uint16'))
    # Full resolution red band. West and north pixel edges in EPSG:32758.
    return np.vstack(tiles)[880:1230,712:1012],499980+(3072+712)*10,1400020-(3072+880)*10

def normalize(a):
    def mean(q):
        b=np.pad(q,5,mode='edge').cumsum(0).cumsum(1)
        return (b[10:,10:]-b[:-10,10:]-b[10:,:-10]+b[:-10,:-10])/100
    a=np.log(np.clip(a,1,None))
    res=a-mean(a)
    return res/np.sqrt(.025+mean(res*res))
def map_points():
    I=raster(10)[:1310,:1170]
    grey=I.mean(axis=2)
    grey[I[:,:,0]-I[:,:,1]>24]=np.nan
    blocks=grey.reshape(131,10,117,10)
    n=np.isfinite(blocks).sum(axis=(1,3))
    return normalize(np.divide(np.nansum(blocks,axis=(1,3)),n,out=np.full(n.shape,80.),where=n>0))
def sample(image,x,y):
    j=x.astype(int);k=y.astype(int)
    dx=x-j;dy=y-k
    return (image[k,j]*(1-dx)+image[k,j+1]*dx)*(1-dy)+(image[k+1,j]*(1-dx)+image[k+1,j+1]*dx)*dy
def initial(granule):
    raw,x0,y0=reflectance(granule)
    r=normalize(raw)
    src=map_points()
    # Raster reference uses pixel centres. Translation by FFT cross-correlation.
    yy,xx=np.indices((155,139))
    f=np.fft.rfft2(r)
    def trial(angle):
        d=np.deg2rad(angle)
        px=np.cos(d)*(xx-69)+np.sin(d)*(yy-77)
        py=-np.sin(d)*(xx-69)+np.cos(d)*(yy-77)
        X=px*.856+58.5;Y=py*.856+65.5
        mask=(X>=0)&(X<116)&(Y>=0)&(Y<130)
        canvas=np.zeros_like(r)
        w=sample(src,X[mask],Y[mask])
        canvas[yy[mask],xx[mask]]=w-w.mean()
        score=np.fft.irfft2(f*np.fft.rfft2(canvas).conj(),s=r.shape,axes=(0,1))/(w*w).sum()
        patch=score[40:150,25:140]
        i,j=np.unravel_index(patch.argmax(),patch.shape)
        return float(patch.max()),angle,int(x0+10*(j+25+69.5)),int(y0-10*(i+40+77.5))
    return sorted([trial(i) for i in range(-22,23)],reverse=True)[:2]

def compare_figures():
    # Identical background? Compare high-contrast terrain around the older GR-6
    # label, excluding coloured annotations and avoiding a fit to any polygons.
    old=raster(9)
    new=raster(10)
    y,x=np.mgrid[450:730,190:470]
    X=(x+.5)*1179/1075-.5
    Y=(y+.5)*1525/1391-.5
    a=old[y,x]
    def similarity(i,j):
        b=new[(Y+j).round().astype(int),(X+i).round().astype(int)]
        ok=(np.ptp(a,axis=2)<15)&(np.ptp(b,axis=2)<15)
        return np.corrcoef(a[:,:,1][ok],b[:,:,1][ok])[0,1]
    return max((float(similarity(i,j)),i,j) for i in range(-2,3) for j in range(-2,3))

if __name__=='__main__':
    import sys
    if '--fetch' in sys.argv:fetch()
    for scene in SCENES:
        check_tiles(scene)
        print(scene,initial(scene))
    print(compare_figures())
