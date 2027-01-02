"""Reconstruct the Si Wichian basalt concession and replay the Nam Yuen evidence.
Run via ranong.py. Read only listed pages. Never package the ONEP files themselves.
"""
import math, sys, json, zipfile, io, csv, re
from pathlib import Path
from functools import lru_cache
from disc import root, ref, sha

cache=Path('atlas36/th49')
portal='https://eia.onep.go.th/'
doc=portal+'services/web//doc/download-'
# ONEP identifier, local name, chapter/attachment member indices (zero based), PDF pages.
sources={
 '36118':('mm36118.zip', {2:[24,26],4:[86,87]}),
 '41027':('mm41027.zip', {19:[26,30],15:[16,17]}),
 '44503':('mm44503.zip', {3:[27,31],23:[8,19]}),
 '48653':('mm48653.zip', {3:[27,28,31],5:[224,225]}),
 '52054':('mon11414.zip',{3:[1,2,3,5,6,7],1:[3],4:[2,33,34,35,37,39],6:[5,6,7,9,234,235]}),
 '40740':('mon980.zip',{1:[1,3]}),
 '52874':('ubmon.pdf',{1:[2,4,5],3:[1,2,5,7,8,10,12]}), # ZIP signature despite cache name
 '2279':('ap2279.pdf',{-1:[14,32,34]}),
 'grid':('grid.pdf',{-1:[40]}),
}
def export(k,rows):
    p=root/('Vugg-Ranong-'+k+'.csv')
    s=io.StringIO()
    w=csv.DictWriter(s,fieldnames=rows[0],lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
    b=s.getvalue().encode()
    if '--write' in sys.argv:p.write_bytes(b)
    assert p.read_bytes()==b,k
    return ref('Ranong-'+k)

@lru_cache(None)
def member(key,i):
    import fitz
    f=cache/sources[key][0]
    if i<0:return fitz.open(f)
    with zipfile.ZipFile(f) as z:
        return fitz.open('pdf',z.read(z.namelist()[i]))

def capture():
    import fitz
    files=[];pages=[]
    for k,(name,parts) in sources.items():
        f=cache/name
        parent={'40740':980,'52874':2279,'2279':2279}.get(k,11414)
        landing=portal+'eia/detail?id='+str(parent)
        url=doc+('eia-approval' if k=='2279' else 'monitor')+'?id='+k
        if k=='grid':
            url=landing='https://www.rdpb.go.th/MediaUploader/File/10176/%E0%B8%AB%E0%B8%A5%E0%B8%B1%E0%B8%81%E0%B8%81%E0%B8%B2%E0%B8%A3%E0%B8%AD%E0%B9%88%E0%B8%B2%E0%B8%99%E0%B9%81%E0%B8%9C%E0%B8%99%E0%B8%97%E0%B8%B5%E0%B9%88%E0%B8%A0%E0%B8%B9%E0%B8%A1%E0%B8%B4%E0%B8%9B%E0%B8%A3%E0%B8%B0%E0%B9%80%E0%B8%97%E0%B8%A8.pdf'
            t=member(k,-1)[39].get_text()
            assert all(x in t for x in ('L7017','1975','L7018','WGS84'))
        else:
            assert url in (cache/('ubone.html' if parent==2279 else 'eia'+str(parent)+'.html')).read_text('utf8')
        h=sha(f.read_bytes())
        for i,ns in parts.items():
            m=member(k,i)
            n='';digest=''
            if i>=0:
                with zipfile.ZipFile(f) as z:
                    n=z.namelist()[i]
                    digest=sha(z.read(n))
            files.append(dict(id=k,landing=landing,url=url,cache=name,bytes=f.stat().st_size,sha256=h,
                member=i,name=n,pdf_sha256=digest or h))
            for num in ns:
                pix=m[num-1].get_pixmap(colorspace=fitz.csRGB,alpha=False)
                pages.append(dict(id=k,member=i,page=num,px_w=pix.width,px_h=pix.height,
                    rgb_sha256=sha(pix.samples),pymupdf=fitz.VersionBind))
    # Two earlier releases contain byte-identical attachment PDFs. The later
    # compound book preserves the three image streams. Count this as one grant.
    def page_scans(pdf,start):
        return [sha(pdf.extract_image(pdf[i].get_images()[0][0])['image']) for i in range(start,start+3)]
    for id_,index in [('41027',22),('44503',6)]:
        with zipfile.ZipFile(cache/sources[id_][0]) as z:
            b=z.read(z.namelist()[index])
            assert sha(b)=='00692d23c24ec9b5c9098766e6ae95255ec2c2885241e0106ff286384d490e33'
        assert page_scans(member(id_,index),0)==page_scans(member('52054',6),4)
    export('ubon-files',files)
    export('ubon-pages',pages)

# Corner i to i+1. Degree, minute, metres. Minute field on leg 14 printed as a dash.
traverse="""314 51 230.487
68 26 282.140
25 45 107.286
121 16 25.522
13 18 107.890
5 45 99.271
120 19 113.148
185 50 88.600
197 04 127.571
139 05 44.314
82 50 41.879
72 38 57.341
13 23 133.796
89 - 48.829
179 43 115.112
196 08 110.193
267 31 156.717
180 18 161.356
91 13 124.396
186 28 120.562
206 28 116.412
281 49 109.205
199 22 136.821
295 29 170.292
354 23 244.355"""
# Attachment 2 p. 2 (PDF 6). Manual centres of corner boxes, in the page rendered
# at 1.9 px per PDF point. Top left origin. The printed cross is at (266,515).
marks=[[481,863],[392,776],[533,719],[558,667],[570,674],[582,617],[587,562],[640,594],[636,642],[616,708],[632,725],[654,723],[683,713],[699,643],[726,642],[726,704],[710,762],[626,765],[626,854],[693,854],[686,919],[659,975],[602,964],[577,1034],[495,996]]
# Page points from axes of chapter 1 pp. 2,7. Grid step 1000 m, north decreases down.
ticks={"topo":[[120.92,177.83,234.5,291.46,348.04,404.67,461.67],[82.33,139.08,195.75,252.67,309.42,366.33,423,479.58]],"aerial":[[93.5,150.42,207.33,264,320.67,377.25,434.17,490.83],[97.67,154.75,211.25,268.25,324.67,381.17,438.17]]}
# Chapter 3 p. 2 of project 2279, figure 3-1. Manual tick centres at scale 1.5.
ticks['song']=[[v/1.5 for v in [173,253,333,412,492,571,651,731]],
               [v/1.5 for v in [217,297,376,456,536,615,695,775]]]
def vector(key,i,p,j):
    m=member(key,i)[p-1].get_drawings()[j]
    assert all(a[0]=='l' for a in m['items'])
    return [[round(x,2) for x in a[1]] for a in m['items']]

def survey():
    import numpy as np
    import shapely as sh
    from pyproj import Transformer
    def project(source,target,pts):
        return np.array(Transformer.from_crs(source,target,always_xy=True).transform(*np.array(pts).T)).T
    def locate(name,xy):
        orig={'topo':[500000,1608000],'aerial':[1147000,1616000],'song':[497000,1612000]}[name]
        pos=[]
        for tt,o,step,u in zip(ticks[name],orig,[1000,-1000],np.array(xy).T):
            known=np.arange(len(tt))*step+o
            coeff=np.polyfit(tt,known,1)
            assert max(abs(np.polyval(coeff,tt)-known))<10
            pos.append(np.polyval(coeff,u))
        return np.array(pos).T
    def centre(v):
        return np.array(sh.Polygon(v).centroid.coords[0])
    legs=[v.split() for v in traverse.splitlines()]
    a=np.radians([int(g)+(0 if m=='-' else int(m))/60 for g,m,_ in legs])
    steps=np.column_stack((np.sin(a),np.cos(a)))*np.array([float(t[2]) for t in legs])[:,None]
    raw=np.vstack((np.zeros(2),np.cumsum(steps,axis=0)))
    closure=np.linalg.norm(raw[-1])
    # Draw the closing segment from corner 25 directly to corner 1, with no adjustment to the other corners.
    rel=raw[:-1]
    pixels=(np.array(marks)-[266,515])*[1,-1]
    fit=np.linalg.lstsq(np.column_stack((rel,np.ones(25))),pixels,rcond=None)[0]
    delta=fit[2]@np.linalg.inv(fit[:2])
    origin=np.array([502600,1604800])
    survey=rel+origin+delta
    implied=pixels@np.linalg.inv(fit[:2])+origin
    residual=np.linalg.norm(survey-implied,axis=1)
    nominal=rel+origin+pixels[0]*25.4*10/(72*1.9)
    footprint=sh.Polygon(survey)
    assert footprint.is_valid and footprint.contains(footprint.centroid)
    assert closure<.07 and abs(footprint.area-231632)<1 and max(residual)<4
    c=centre(survey)
    ll=project(32648,4326,[c])[0]
    # The same outline is reused, starting with corner 4 and going in reverse.
    topo=np.array(vector('52054',3,2,29))
    aerial=np.array(vector('52054',3,7,102))
    assert np.ptp(aerial-topo,axis=0).max()<.2
    def order(v):return np.roll(v[::-1],4,axis=0)
    grid=order(locate('topo',topo))
    alt=order(project(32647,32648,locate('aerial',aerial)))
    eg=np.linalg.norm(grid-survey,axis=1)
    ea=np.linalg.norm(alt-survey,axis=1)
    assert max(eg)<21 and max(ea)<65
    assert vector('52054',4,2,29)==topo.tolist()
    r=member('52054',4)[1].get_drawings()[40]['rect']
    sump=locate('topo',[[(r.x0+r.x1)/2,(r.y0+r.y1)/2]])[0]
    assert footprint.contains(sh.Point(sump))
    # Use all 25 *observed* corners, never a rescaled polygon made to fit the area.
    out=[]
    for j,(g,m,s) in enumerate(legs):
        out.append(dict(corner=j+1,to_corner=(j+1)%25+1,pdf=6 if j<5 else 7,line=j+1 if j<5 else j-4,
            deg=g,minute=m,m=s,x_px=marks[j][0],y_px=marks[j][1],rel_e=round(rel[j,0],3),rel_n=round(rel[j,1],3),
            e48=round(survey[j,0],2),n48=round(survey[j,1],2),fit_m=round(residual[j],2),
            fig2_e=round(grid[j,0],2),fig2_n=round(grid[j,1],2),fig2_delta_m=round(eg[j],2),
            fig7_e48=round(alt[j,0],2),fig7_n48=round(alt[j,1],2),fig7_delta_m=round(ea[j],2)))
    export('traverse',out)
    # Song. Compare the government approval's hatched footprint to a later
    # monitoring graphic. L7017 -> Indian 1975, L7018 -> WGS84, zone 48.
    # Old scan: pixels of crop (162,170,360,325) PDF points rendered at 4x.
    old_ref=np.array([[146,113],[369,110],[585,105],[146,330],[369,328],[585,322],[144,550],[369,546],[584,541]])
    old_xy=np.array([[e,n] for n in (1608000,1607000,1606000) for e in (499000,500000,501000)])
    M=np.linalg.lstsq(np.column_stack((old_ref,np.ones(9))),old_xy,rcond=None)[0]
    old_res=np.linalg.norm(np.column_stack((old_ref,np.ones(9)))@M-old_xy,axis=1)
    west=[[389,342],[459,343],[536,350],[614,349],[597,407],[567,400],[544,450],[552,498],[492,499],
          [464,474],[493,421],[456,400],[417,444],[368,424],[361,396]]
    ot=np.column_stack((west,np.ones(len(west))))@M
    # PROJ Indian 1975 pipelines can differ. Make the selected 7 parameters explicit.
    conv=Transformer.from_pipeline('+proj=pipeline +step +inv +proj=utm +zone=48 +ellps=evrst30 '
        '+step +proj=push +v_3 +step +proj=cart +ellps=evrst30 +step +proj=helmert +x=293 +y=836 +z=318 '
        '+rx=0.5 +ry=1.6 +rz=-2.8 +s=2.1 +convention=position_vector +step +inv +proj=cart +ellps=WGS84 '
        '+step +proj=pop +v_3 +step +proj=utm +zone=48 +ellps=WGS84')
    old=np.array(conv.transform(*ot.T)).T
    assert np.max(np.abs(old-project(24048,32648,ot)))<12
    green=locate('song',vector('52874',3,2,46))
    red=locate('song',vector('52874',3,2,47))
    def stats(v):
        return dict(area=round(sh.Polygon(v).area,1),e=round(centre(v)[0]),n=round(centre(v)[1]),
                    corners=np.rint(v).astype(int).tolist())
    def sep(x,y):return round(float(np.linalg.norm(x-y)),1)
    observed=[]
    # Compare chapter 3 symbol centres to the same report's UTM station table.
    for idx,label,e,n,pg in [(10,'Village 1 · air',497613,1609104,1),(9,'Temple · air',501480,1606827,1),
        (8,'Village 3 · air',501244,1606350,1),(11,'Crusher · air',497902,1604621,1),(16,'Crusher · vibration',499755,1607942,7),
        (17,'Temple · vibration',501480,1606827,7),(18,'Village · vibration',501244,1606350,7),
        (26,'Groundwater 1',501244,1606350,10),(45,'Groundwater 2',497613,1609104,10),(44,'Groundwater 3',501480,1606827,10),
        (41,'Surface 1',500234,1610153,8),(42,'Surface 2',498632,1610865,8),(22,'Surface 3',498806,1610536,8)]:
        t=member('52874',3)[pg-1].get_text()
        assert str(e) in t and str(n) in t
        r=member('52874',3)[1].get_drawings()[idx]['rect']
        x,y=locate('song',[[(r.x0+r.x1)/2,(r.y0+r.y1)/2]])[0]
        observed.append(dict(station=label,page=pg,drawing=idx,e_print=e,n_print=n,e_icon=round(x),n_icon=round(y),
            difference_m=round(math.hypot(x-e,y-n))))
    export('song',observed)
    export('survey',[dict(permit='31895/16532',site='RAN-31895',lon=round(ll[0],5),lat=round(ll[1],5),
        e=round(c[0]),n=round(c[1]),area=round(footprint.area,2),length=round(sum(float(x[2]) for x in legs),3),
        closure=round(closure,4),fit_max=round(max(residual),2),scale_delta=sep(c,centre(nominal)),
        topo_delta=sep(c,centre(grid)),aerial_delta=sep(c,centre(alt)),topo_max=round(max(eg),1),aerial_max=round(max(ea),1),
        sump_e=round(sump[0]),sump_n=round(sump[1]),sump_delta=sep(sump,[203077,1604046]),
        song_old=json.dumps(stats(old)),song_green=json.dumps(stats(green)),song_red=json.dumps(stats(red)),
        song_max=round(max(old_res),1),song_delta=sep(centre(old),centre(green)))])

# Manual readings of Environmental Measurements Co. certificates, by lab number.
# Keep strings for censored fields. Recheck each against its chapter AND the multi-year compilation.
checks=[
 ('36118','2024-02-21',2,4,24,26,86,87,'1496 09:50 8.2 18 69 26','1497 10:45 7.4 280 124 0.07'),
 ('41027','2024-08-19',19,15,26,30,16,17,'1840 09:30 8.6 7.4 95 6.3','1841 10:20 7.4 320 118 0.07'),
 ('44503','2025-02-19',3,23,27,31,8,19,'0332 09:15 8.6 73 73 101','0333 10:20 7.4 310 110 0.84'),
 ('48653','2025-08-05',3,5,28,31,224,225,'1650 11:00 8.3 <2.5 79 43','1651 10:45 7.3 268 124 0.23'),
 ('52054','2026-02-24',4,6,33,37,234,235,'0714 10:50 8.3 35 134 29','0715 09:50 6.8 318 135 1.1')]
def values(p,y):
    a=sorted((x,s) for x,b,_,_,s,*_ in p.get_text('words') if abs(b-y)<2 and re.fullmatch('[<.0-9]+',s))
    assert len(a)==4,(a,y)
    return [s for x,s in a]

def water(original):
    out=[]
    for j,(k,date,chapter,annex,sp,wp,lab1,lab2,sv,wv) in enumerate(checks):
        for well,(pg,lab,reading) in enumerate(((sp,lab1,sv),(wp,lab2,wv))):
            number,time,*data=reading.split()
            e,n=(503403,1603122) if well else (203077,1604046)
            history=39 if well else 34
            i=j+1+well
            y=605 if well else [618,620,598,237,593][j]
            position_page=pg-int(not well and k=='48653')
            if original:
                src=member(k,chapter)
                assert values(src[pg-1],y)==data
                assert values(member('52054',4)[history-1],(393 if well else 345)+19*(i-1))==data
                t=' '.join(src[position_page-1].get_text().split())
                assert f'48 P {e} E, {n} N' in t
                assert member(k,annex)[lab-1].get_images()
            out.append(dict(key='WW'+number,station='Ban Na Samakkhi well' if well else 'Project pit',
                date=date,time=time,pH=data[0],TSS_mg_L='' if well else data[1],TDS_mg_L=data[1] if well else '',
                hardness_mg_L_as_CaCO3=data[2],turbidity_NTU=data[3],e_print=e,n_print=n,zone='48 P',
                position='Table only' if well else 'Conflict · unplaced',monitor=k,lab_member=annex,lab_pdf=lab,
                chapter_member=chapter,chapter_pdf=pg,row_y_pt=y,coordinate_pdf=position_page,summary_monitor=52054,
                summary_pdf=history,summary_row=i))
    if original:
        assert values(member('52054',4)[38],393)==['7.8','290.5','80','0.45']
    return export('pitwater',out)

def build(original,rights):
    if original:
        capture()
        survey()
    a={k:ref('Ranong-'+k) for k in ['traverse','survey','song','ubon-files','ubon-pages']}
    a['water']=water(original)
    lookup={t['key']:t for t in rights}
    assert all(lookup[k]['permit']==v and lookup[k]['materials']=='basalt' for k,v in {
        'F3187':'31895/16532','F3163':'31851/15150','F3178':'31878/16098','F3168':'31861/15794','F3169':'31862/15535'}.items())
    assert lookup['F3187']['area_m2']=='231632' and lookup['F3187']['expires']=='2028-09-24'
    assert lookup['F3163']['area_m2']=='286028'
    assert len(a['ubon-pages'])==sum(len(ns)for _,parts in sources.values() for ns in parts.values())
    assert len(a['survey'])==1 and len(a['traverse'])==25 and len(a['song'])==13
    # Independent summation using pure Python. No PDF or GIS packages needed for this check.
    x=y=area=0
    for i,r in enumerate(a['traverse']):
        assert int(r['corner'])==i+1 and int(r['to_corner'])==(i+1)%25+1
        assert math.hypot(float(r['rel_e'])-x,float(r['rel_n'])-y)<.001
        m=float(r['m']);ang=math.radians(int(r['deg'])+(0 if r['minute']=='-' else int(r['minute']))/60)
        dx=m*math.sin(ang);dy=m*math.cos(ang)
        if i<24:area+=x*dy-y*dx
        x+=dx;y+=dy
    s=a['survey'][0]
    assert abs(abs(area)/2-float(s['area']))<.01 and abs(math.hypot(x,y)-float(s['closure']))<.0001
    assert 999<float(s['song_delta'])<1002 and float(s['sump_delta'])>300000
    assert len(set(r['key']for r in a['water']))==10
    print('Nam Yuen · 25 survey legs, 13 station checks and 10 modern samples, with separate TSS / TDS')
    return a
