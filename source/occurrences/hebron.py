"""Quarry *symbols* from Abukhalaf (2009/10), registered to 2017 Sentinel-2.
Use hebron_fit.py to repeat image analysis. The offline build uses its frozen
measurements and does not need OpenCV. All coordinates are derived estimates.
"""
import csv
from pathlib import Path
from collections import Counter
import numpy as np
from pyproj import Transformer

FILES={
    "west30/psthesis.html": "https://art.torvergata.it/handle/2108/1256",
    "west30/abuk.pdf": "https://art.torvergata.it/bitstream/2108/1256/1/MOTASEM%20ABUKHALAF%20Tesi.pdf",
    "west30/psmap.html": "https://geomolg.ps/Geocortex/Essentials/REST/sites/A3/map/mapservices",
    "west30/qmore.html": "https://geomolg.ps/Geocortex/Essentials/REST/sites/A3/map/mapservices/130/layers/3",
    "west30/q3.json": "https://orthophotos.geomolg.ps/adaptor/rest/services/MiscellaneousLayers_02/MapServer/3?f=pjson",
    "west30/scene17.json": "https://earth-search.aws.element84.com/v1/search?collections=sentinel-2-l2a&bbox=35.17,31.55,35.18,31.59&limit=100&datetime=2017-01-01T00:00:00Z/2017-12-31T23:59:59Z",
    "west30/octY.tif": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/36/R/YV/2017/10/S2B_36RYV_20171023_0_L2A/B04.tif",
    "west30/octN.tif": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/36/S/YA/2017/10/S2B_36SYA_20171023_0_L2A/B04.tif",
    "west30/febY.tif": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/36/R/YV/2017/2/S2A_36RYV_20170220_0_L2A/B04.tif",
    "west30/febN.tif": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/36/S/YA/2017/2/S2A_36SYA_20170220_0_L2A/B04.tif"
}
URL=FILES["west30/abuk.pdf"]
ROOT=Path('../..')
# Plate with dots, figure, source PDF photo page, metres, bar pixels,
# crop centre in original JPEG (upper left, 0 based), half widths in 10 m pixels,
# estimated centre in overview, fitted scale adjustment, Oct and Feb peaks.
SHEETS=[
    (37,'4.9.b',35,3400,236,463,645,195,490,463,645,1,537,1243,537,1242),
    (40,'4.10.b',40,920,449,737,920,120,130,627,138,1,755,506,755,505),
    (48,'4.11.b',48,840,498,659,480,94,50,524,302,1,603,737,603,736),
    (54,'4.12.b',54,840,442,735,916,114,127,532,560,1,626,1140,626,1139),
    (63,'4.13.b',63,1400,330,547,443,179,129,497,784,1,599,1461,600,1461),
    (72,'4.14.b',72,720,282,421,314,87,52,578,967,1.01,717,1715,717,1715),
    (77,'4.15.b',77,640,420,736,600,92,55,365,984,1,431,1756,431,1756)]
KEYS='map_page figure photo_page bar_m bar_px cx cy half_w half_h start_x start_y factor oct_x oct_y feb_x feb_y'.split()
SPECS={r[0]:dict(zip(KEYS,r)) for r in SHEETS}
TRANSFORM=Transformer.from_crs(32636,4326,always_xy=True)
PLANS={40:155,48:150,54:153,63:148,72:146,77:144}
GROUPS={37:'Outside clusters',40:'Beit Fajjar',48:'Irbea',54:'Shyoukh',63:'Injas',72:'Sour Mayen',77:'Sannoud'}

def projected(plate,x,y):
    a=SPECS[plate]
    theta=np.deg2rad(1.1)
    # N tile rows 9400:9996 followed by R tile rows 0:2100, both 10 m.
    # Pixel (0,0) has centre (699965,3505995) in UTM zone 36N.
    i=x-a['cx']
    j=y-a['cy']
    s=a['factor']*a['bar_m']/a['bar_px']
    u=s*(i*np.cos(theta)+j*np.sin(theta))
    v=s*(i*np.sin(theta)-j*np.cos(theta))
    return 699965+10*a['oct_x']+u,3505995-10*a['oct_y']+v

def match_plan(dots,plan):
    # Independently digitized from the recommendations. The legend and
    # surrounding symbols are excluded. Never require a match for every dot.
    a=np.array([[int(t['plan_x']),int(t['plan_y'])] for t in plan])
    b=(dots-dots.min(axis=0))/np.ptp(dots,axis=0)*np.ptp(a,axis=0)+a.min(axis=0)
    design=np.c_[dots,np.ones(len(dots))]
    for step in range(5):
        dist=np.linalg.norm(b[:,None]-a,axis=2)
        win=dist.argmin(axis=1)
        ok=dist.min(axis=1)<(18 if step==0 else 16)
        b=design@np.linalg.lstsq(design[ok],a[win[ok]],rcond=None)[0]
    assert len(set(win[ok]))==len(plan)==sum(ok)
    paired={}
    for i in np.flatnonzero(ok):
        j=win[i]
        assert dist[:,j].argmin()==i
        assert np.partition(dist[i],1)[1]>2*dist[i,j]
        paired[i]=dict(plan[j],residual_px=round(dist[i,j],2))
    return paired

def read(name):
    with (ROOT/f'Vugg-Hebron-{name}.csv').open(encoding='utf-8-sig') as fp:
        return list(csv.DictReader(fp))

def sites():
    symbols,plans=read('marks'),read('plans')
    for page,info in SPECS.items():
        group=GROUPS[page]
        marks=[m for m in symbols if int(m['page'])==page]
        xy=np.array([[float(m['x']),float(m['y'])] for m in marks])
        pairs=match_plan(xy,[p for p in plans if int(p['plan_page'])==PLANS[page]]) if page in PLANS else {}
        for i,(m,(x,y)) in enumerate(zip(marks,xy)):
            px=pairs.get(i,{})
            e,n=projected(page,x,y)
            lon,lat=TRANSFORM.transform(e,n)
            pos='Overview' if page==37 else 'Cluster'
            area=group
            if page==54:area+=' south' if y>1040 else ' north'
            label=px.get('label','')
            yield dict(site=m['site'],area=area,scope=pos,figure=info['figure'],page=page,
                x=m['x'],y=m['y'],easting_m=round(e,1),northing_m=round(n,1),
                longitude=round(lon,5),latitude=round(lat,5),plan_page=px.get('plan_page',''),
                plan_x=px.get('plan_x',''),plan_y=px.get('plan_y',''),plan_label=label,
                proposal=px.get('proposal',''),residual_px=px.get('residual_px',''),
                url=URL+'#page='+str(page))

def register(put,table):
    rows=list(sites())
    assert Counter(r['page'] for r in rows)=={37:40,40:34,48:20,54:67,63:110,72:11,77:23}
    for r in rows:
        page=r['page']
        code=r['site']
        name=r['area']+' · quarry symbol '+code[4:]
        common='Abukhalaf · Fig. '+r['figure']+' · PDF p. '+str(page)
        put(code,'HBQ',r['longitude'],r['latitude'],'Palestine, State of','Southern West Bank · '+r['area'],
            name,'Mapped in 2009/10 study · status unknown','Limestone','','Quarry',r['url'],'Limestone',
            locator=common,file='west30/abuk.pdf',
            position='Published map symbol aligned to October 2017 Sentinel-2 imagery',
            accuracy='Approximate '+('overview' if page==37 else 'cluster')+' map position. No surveyed point or pit boundary.',
            references='Limestone is the study material. Individual grades, ownership and present use are unknown.')
    table('Vugg-Hebron-quarries.csv',rows)
    return dict(rows=rows,controls=list(SPECS.values()),source=URL)
