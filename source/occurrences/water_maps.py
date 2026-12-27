"""Render the reference plates from numeric JRC cells and original vertices.
The maps are for inspection only. Measurements use native arrays and full polygons.
"""
import base64,io
from PIL import Image
import rasterio.warp as warp
from rasterio.transform import from_origin
from water_mines import ROOT,D,maus,rows,sh,Transformer,np,rasterio
ink='#0c1c2b'
white='#fcf0cd'
mint='#86efd6'
gold='#ffb54d'
pale='#b0c6d9'
blue=['#192e40','#2f526d','#387fa8','#72ccf5']
def lab(x,y,name,size=15,c=white,align='start'):
 return f'<text x="{x}" y="{y}" fill="{c}" font-family="Arial,sans-serif" font-size="{size}" font-weight="600" text-anchor="{align}" stroke="{ink}" stroke-width="3" paint-order="stroke">{name}</text>'
def line(x,y,a,b,c,d=1.2):
 return f'<path d="M{x:.1f} {y:.1f} L{a:.1f} {b:.1f}" stroke="{c}" stroke-width="{d}"/>'
def box(x,y,w,h,c):
 return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}"/>'
def start(title,sub,h):
 return (f'<svg xmlns="http://www.w3.org/2000/svg" width="720" height="{h}" viewBox="0 0 720 {h}" role="img" aria-label="{title}">'
  +box(0,0,720,h,ink)+lab(19,35,title,25)+lab(20,60,sub,15,pale))
def end(y,zone):
 out=lab(19,y,'Water occurrence',15)+lab(20,y+26,'1984–2024',14,pale)
 for i,label in enumerate(['Zero','1–49%','50–89%','90–100%']):
  x=185+132*i
  out+=box(x,y-11,23,20,blue[i])+lab(x+31,y+5,label,15)
 return out+lab(19,y+51,'Source: EC JRC/Google · Maus et al. v2 · adapted under CC BY-SA 4.0',14,pale)+lab(700,y+51,'UTM '+str(zone)+'N',14,pale,'end')+'</svg>\n'

def tile(src,zone,left,top,w,h,east,north,scale):
 # Location of top left edge, then metres per display unit. Two samples per SVG unit.
 target=np.full((h*2,w*2),255,np.uint8)
 with rasterio.open(D/(src+'.tif'))as f:
  warp.reproject(source=rasterio.band(f,1),destination=target,
      dst_transform=from_origin(east,north,scale/2,scale/2),dst_crs='EPSG:'+str(32600+zone),
      resampling=warp.Resampling.nearest,dst_nodata=255)
 assert target.max()<=100
 a=np.digitize(target,[1,50,90]).astype('uint8')
 buf=io.BytesIO()
 pic=Image.fromarray(a)
 pic.putpalette(list(bytes.fromhex(''.join(c[1:]for c in blue))))
 pic.save(buf,format='PNG',bits=2)
 data=base64.b64encode(buf.getvalue()).decode()
 raster=f'<image x="{left}" y="{top}" width="{w}" height="{h}" href="data:image/png;base64,{data}"/>'
 tr=Transformer.from_crs(4326,32600+zone,always_xy=True)
 def xy(x,y):
  a,b=tr.transform(float(x),float(y))
  return left+(a-east)/scale,top+(north-b)/scale
 def contour(g,c,width):
  pos=[xy(*v)for v in g.exterior.coords]
  coords=' '.join(f'{x:.2f},{y:.2f}'for x,y in pos)
  assert not len(g.interiors)
  return f'<polygon points="{coords}" fill="none" stroke-linejoin="round" stroke="{c}" stroke-width="{width}"/>'
 def ruler(m):
  x,y=left+14,top+h-20
  return line(x,y,x+m/scale,y,white,4)+lab(x,y-8,str(m//1000)+' km',14)
 return raster,xy,contour,ruler
def koro():
 out=start('Allakh-Yun  /  The boundary at Koro-Samyr','MV-44818 in mint · gold lines show parcels · historical datum unspecified · grid north up',762)
 a=maus.shapes()[0][44817]
 points=rows('Water-corners')
 for i,(x,st,e,n,m) in enumerate([(18,'District',621900,6726100,105),(371,'Koro-Samyr',641200,6705600,11.5)]):
  out+=lab(x,90,st,18)
  r,xy,contour,ruler=tile('130E_70N',53,x,104,331,532,e,n,m)
  out+=r+f'<clipPath id="clip{i}">'+box(x,104,331,532,white)+f'</clipPath><g clip-path="url(#clip{i})">'
  out+=contour(a,mint,2.3)
  for j,prefix in enumerate(['Koro','Mar','Kaver']):
   ps=[v for v in points if v['parcel'].startswith(prefix)]
   ring=sh.Polygon([(float(v['lon']),float(v['lat']))for v in ps])
   out+=contour(ring,gold,2 if i else 1.8)
   if i and not j:
    for k,v in enumerate(ps):
     b,c=xy(v['lon'],v['lat'])
     out+=f'<circle cx="{b:.1f}" cy="{c:.1f}" r="4.3" fill="{gold}"/>'
     dx,dy=[(9,-8),(12,4),(11,7),(11,15),(-23,6),(-19,-10),(-30,12),(-25,-8)][k]
     out+=lab(b+dx,c+dy,str(k+1),16)
  if i==0:
   for name,l,t,dx,dy in [('Koro-Samyr',223,317,-110,-1),('Mar',274,477,-46,-10),('Kaverzny',258,138,-91,3)]:
    out+=lab(l+dx,t+dy,name,16)
  out+='</g>'+ruler(1000 if i else 5000)
 out+=lab(18,661,'Corner numbers follow Churakova (2020), Fig. 2.3 · outside the earlier licence.',15)
 return out+end(695,53)
def qarhan():
 out=start('Qarhan  /  The drilled core and the ponds','ISL1A in gold · selected satellite outlines in mint · grid north up',542)
 a=maus.shapes()[0]
 r,xy,contour,ruler=tile('90E_40N',46,18,77,684,340,629700,4112300,190)
 out+=r+contour(a[44748],mint,2)+contour(a[42939],mint,1.6)+ruler(10000)
 x,y=xy(94+43/60+41/3600,37+3/60+50/3600)
 out+=f'<circle cx="{x}" cy="{y}" r="6" fill="{gold}" stroke="{ink}" stroke-width="2"/>'
 out+=lab(x+14,y-4,'ISL1A',18,gold)+lab(66,238,'MV-42940',16,mint)+lab(374,314,'MV-44749',17,mint)
 out+=lab(18,443,'Li et al. (2021) · ISL1A lies outside both mapped surveys. Other outlines omitted.',15)
 return out+end(476,46)
if __name__=='__main__':
 for key,fn in [('Koro',koro),('Qarhan',qarhan)]:
  f=ROOT/('Vugg-'+key+'.svg')
  f.write_bytes(fn().encode())
  print(f.name,f.stat().st_size)
