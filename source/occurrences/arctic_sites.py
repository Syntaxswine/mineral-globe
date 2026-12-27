"""Five Greenland mine reference positions from published studies.
Run in source/occurrences with the files from Vugg-Arctic-sources.csv.
"""
from pathlib import Path
import subprocess,re
import numpy as np
from pyproj import Transformer

D=Path("portal72")
def url(f):
    return (D/(f+".url")).read_text(encoding='utf8')

def page(f,n):
    return subprocess.check_output(["pdftotext","-f",str(n),"-l",str(n),"-layout",str(D/f),"-"],encoding="utf8")

def mapfit(f,n,locations,control,target,dx,dy):
    """Least-squares affine fit and a leave-one-station-out check in metres."""
    matrix=np.array([[x,y,1] for x,y in locations])
    reference=np.array(control)
    model=np.linalg.lstsq(matrix,reference,rcond=None)[0]
    sample=np.r_[target,1.]
    estimate=sample@model
    audit=[]
    for k,(x,y,z) in enumerate(matrix):
        other=np.arange(len(matrix))!=k
        test=np.linalg.lstsq(matrix[other],reference[other],rcond=None)[0]
        audit.append(dict(file=f,page=n,poppler_px=850,mark=k+1,x=x,y=y,easting=round(reference[k,0],3),
                          northing=round(reference[k,1],3),residual_m=round(np.linalg.norm(matrix[k]@model-reference[k]),2),
                          omitted_residual_m=round(np.linalg.norm(matrix[k]@test-reference[k]),2),
                          target_shift_m=round(np.linalg.norm(sample@test-estimate),2),
                          target_x=target[0],target_y=target[1],target_e=round(estimate[0],2),target_n=round(estimate[1],2),
                          horizontal_radius_m=round(np.linalg.norm(model[0]*dx)),vertical_radius_m=round(np.linalg.norm(model[1]*dy)),
                          url=url(f)+'#page='+str(n)))
    xy=Transformer.from_crs(32622,4326,always_xy=True).transform(*estimate)
    return tuple(round(v,3) for v in xy),audit

def maps():
    # Fig 5. Centre of dashed area, Lav 1–18 in numeric order, PDF long side 850 px.
    seq=[(291,208),(312,182),(317,187),(377,150),(312,213),(301,229),(240,284),(382,161),(372,175),
         (334,203),(493,101),(480,136),(459,200),(308,101),(270,111),(341,281),(444,111),(301,138)]
    lav=re.findall(r'Lav\s+(\d+)\s+(\d+\.\d+)\s+(\d+\.\d+)',page("seqi.pdf",16))
    assert [int(r[0])for r in lav]==list(range(1,19))
    proj=Transformer.from_crs(4326,32622,always_xy=True)
    loc=[proj.transform(-51-float(x)/60,64+float(y)/60)for i,y,x in lav]
    a,r=mapfit('seqi.pdf',16,seq,loc,(296.5,183.0),12,9)
    # Fig 2. The labelled deposit star alone. Nunngarut stars excluded.
    cameras=[(247.5,217),(450.5,313.5),(312.5,304.5),(282.5,119),(315,221.5),(304,356.5)]
    marks=re.findall(r'([MN]\d)\s+\d+ August 2016\s+[\d:]+\s+\d+\s+([\d,]+)\s+([\d,]+)',page("black.pdf",5))
    assert [r[0] for r in marks]==['M1','M2','M3','M4','N1','N2']
    loc=[tuple(int(v.replace(',',''))for v in r[1:]) for r in marks]
    b,s=mapfit("black.pdf",4,cameras,loc,(282,184),5,5)
    return a,b,r+s

def study():
    seq,angel,control=maps()
    assert seq==(-51.559,64.985) and angel==(-51.237,71.129)
    assert '60°21’N latitude, 44°50’W' in page("tech.pdf",28)
    assert '72Ø-188 (72°11.2´N 24°07.2´W' in page('east.pdf',21)
    assert re.search(r'Coal mine\s+-53.007482\s+70.084558',page('rob.pdf',10))
    locations=[
      (20,'Nalunaq','Gold',(-44.83333,60.35),'tech',28,'Amaroq MRE5 §4.1 · 60°21′N 44°50′W','Approximate mine location, rounded minutes. Smith et al. sampled 300 and 350 m level stopes. Individual stope assignments unavailable.','nal',11),
      (21,'Seqi · Fiskefjord','Olivine',seq,'seqi',16,'FR813 Fig. 5 and Table 1','Centre of dashed mining area, approximately 350 m wide. Fitted to 18 lichen stations. No individual quarry face assigned.','seqi',4),
      (18,'Black Angel · Maarmorilik','Lead, Zinc, Silver',angel,'black',4,'Data 7 (2022) 104 · Fig. 2 and Table 1','Deposit star calibrated to six camera positions, symbol radius about 180 m. Separate from the marble operation and satellite orebodies.','ma',11),
      (15,'Blyklippen · Mestersvig','Lead, Zinc',(-24.12,72.18667),'east',21,'GEUS Bulletin 21 · 72Ø-188 and Fig. 36','Hillside above workings. Keep the Nyhavn port separate. Last year differs between publications.','bly',10),
      (11,'Qullissat · Disko','Coal',(-53.007482,70.084558),'rob',10,'Robin des Bois 2009 · Qullissat coal mine row','Closed mine and town share one contamination reference point. District only. Do not use for an individual portal.','qul',4)]
    sites=[]
    for i,(row,name,goods,pt,pdf,n,loc,position,second,k) in enumerate(locations,4):
        f=pdf+'.pdf'
        sites.append(dict(site='GL-'+str(i),historical_row=row,name=name,commodity=goods,longitude=pt[0],latitude=pt[1],
          file=f,page=n,locator=loc,position=position,url=url(f)+'#page='+str(n),evidence=url(second+'.pdf')+'#page='+str(k)))
    return sites,control

def register(put,links):
    for r in study()[0]:
        key=(D/r['file']).as_posix()
        links[key]=url(r['file'])
        put(r['site'],'GL',r['longitude'],r['latitude'],'Greenland','',r['name'],'Documented extraction',r['commodity'],'',
            'Published study area',r['url'],r['commodity'],file=key,locator=r['locator'],position=r['position'],sourceRow=r['page'])
