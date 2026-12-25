"""Historical quarry symbols on Upolu, Samoa. Independent of the OSM layer."""
import csv, math
import numpy as np
from pyproj import Transformer, Geod
from inventory_inputs import INPUTS

# pdftoppm -scale-to 3000 -png -singlefile -f 28 -l 28 -x 305 -y 1170 -W 1655 -H 910 ws-taylor.pdf out
# Crop pixels measured from top left. No basemap features used for calibration.
FIT=[(168,234,390,8470),(1590,240,460,8470),(167,753,390,8450),(1590,759,460,8450)]
TEST=[(371,495,400,8460),(778,497,420,8460),(1184,498,440,8460),(574,236,410,8470),(981,238,430,8470)]
REPORT='ws-taylor.pdf'
LOC='§2.3.1, Fig. 2.2, PDF 27–29'
STARS=[
 ('Mount Olo',274,316,19,'Aggregate','Consent conditional in report',
  'Further quarrying raised concern about drinking-water contamination. Seek the Water Authority review and any subsequent consent plan.'),
 ('Saleimoa',442,244,19,'Basalt','Private · constraints reported',
  'Noise, dust and haulage constraints. Insufficient material for the road project. The aviation report identifies basalt.'),
 ('Alafua',670,287,19,'Basalt','Government · reported closed',
  'Face inspection and basalt quality favoured this site. Further use required assessment. Suitability does not establish supply.'),
 ('Ulia',499,359,20,'Basalt','Inspected · status unknown',
  'Insufficient material for the road project and variable quality. Included among the basalt quarries by the aviation report.')]
def pin(i):
    return 'PAC-'+str(i+8)
def url(f,p):
    return INPUTS[f]+'#page='+str(p)
def locate():
    fit=np.linalg.lstsq([[x,y,1] for x,y,*_ in FIT],np.array([a[2:] for a in FIT])*1000,rcond=None)[0]
    convert=Transformer.from_crs(32702,4326,always_xy=True)
    grid=lambda x,y: [x,y,1]@fit
    residual=max(np.linalg.norm(grid(x,y)-[e*1000,n*1000]) for x,y,e,n in TEST)
    sx,sy=map(np.linalg.norm,fit[:2])
    assert residual<100 and abs(sx*304-15000)<100
    with open('pac-runways.csv',encoding='utf-8-sig',newline='') as fp:
        [(line,r)]=[(line,r) for line,r in enumerate(csv.DictReader(fp),2) if r['id']=='246224']
    assert r['airport_ident']=='NSFA'
    ends=[[float(r[s+'_'+a+'itude_deg']) for a in ('long','lat')] for s in ('le','he')]
    mid=Geod(ellps='WGS84').npts(*ends[0],*ends[1],1)[0]
    offset=Geod(ellps='WGS84').inv(*convert.transform(*grid(195,214)),*mid)[2]
    assert 200<offset<500
    out=[]
    for i,(name,x,y,radius,*_) in enumerate(STARS):
        e,n=grid(x,y)
        lon,lat=convert.transform(e,n)
        out.append(dict(site=pin(i),name=name,source=REPORT,url=url(REPORT,28),locator=LOC,
            long_px=3000,crop_xywh='305 1170 1655 910',x=x,y=y,half_width_px=radius,
            fit_px_km=str(FIT),checks_px_km=str(TEST),max_grid_residual_m=round(residual),
            bar_15km_px=304,east_m_px=round(float(sx),4),south_m_px=round(float(sy),4),
            plane_px='195 214',airport='NSFA',runway_id=246224,runways_line=line,midpoint_offset_m=round(offset),
            symbol_half_width_m=round(radius*sx),crs='EPSG:32702 inferred',east_m=round(e),north_m=round(n),
            lon=round(lon,3),lat=round(lat,3)))
    return out
def review(add,books):
    # Cross-references at report scale. No evidence from operator locations is transferred to coordinates.
    for r,site,why,f,p in zip(books[42:], [pin(1),pin(2)]+['']*7,[
        'Shared 2013 assessment, private ownership and matching dust and noise constraints. Link at report scale only. The licence boundary is unknown.',
        'Shared 2013 assessment, government ownership and closure. Link at report scale. Operating dates conflict within the aviation report.',
        'Two licensees. Road report Fig. 3.5 site 2 names Saleimoa. Obtain the separate permit outlines before attaching either operation.',
        'A wharf reference cannot identify the pit. Check the Downer site plan against the airport works.',
        'Two quarries within 1 km of the East Coast Road in the road report. The company name does not select one.',
        'Fig. 3.3 distinguishes three proposed locations and a crusher. Check the 51-acre lease on PDF 28. The 3.1 km access description and later road distances may refer to different sites or routes.',
        'Verify the Mountain concession boundary. A crusher can process material hauled from another pit.',
        'Separate extraction account behind the school. Obtain the development plan. Neither a school nor the road is a quarry coordinate.',
        'Do not transfer the later consent to the 2017 Olo symbol. Recover the approved area and check groundwater conditions.'],
        ['ws-taylor.pdf','ws-taylor.pdf','ws-ln.pdf','prif.pdf','ws-ecr.pdf','pac-sam.pdf','pac-port.pdf','pac-port.pdf','ws-taylor.pdf'],
        [28,28,33,165,50,20,27,27,28]):
        assert r['code']=='WS'
        r.update(site=site,decision=why,compare=url(f,p))
    for i,(name,x,y,radius,rock,status,obs) in enumerate(STARS):
        add('WS',name,'West Coast Road · Oct 2017 draft',REPORT,28,LOC,obs,pin(i),
            'Approximate figure symbol. Original 2013 assessment listed as unpublished on PDF 141 of the cross-island road report.')
        books[-1]['compare']=url('ws-ln.pdf',141)
    for r in books:r.setdefault('compare','')

def register(put,table):
    import yearbook
    places=locate()
    samples=[[p['lon'],p['lat'],p['name'],'Samoa','','','',p['site']] for p in places]
    hits,changes,_=yearbook.spatial(samples,[dict(code='WS',source_label='Samoa')])
    assert hits=={'WS':4} and not changes
    for p,(_,x,y,radius,rock,status,obs) in zip(places,STARS):
        put(p['site'],'PAC',p['lon'],p['lat'],'Samoa','Upolu',p['name']+' Quarry',status,rock,'','Quarry',
            p['url'],rock,locator=LOC,file=REPORT,upolu=p,position='Approximate 2017 map symbol. Pit and permit boundaries unknown.',
            aviation=url('pac-apw.pdf',29) if p['site']!='PAC-8' else '')
    table('Vugg-Upolu.csv',places)
