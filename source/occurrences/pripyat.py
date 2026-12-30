"""Keep dated production evidence separate from grouped and occurrence points."""
from pathlib import Path
import zipfile
import pyogrio as og
import shapely as sh
D=Path('malta85')
ARCHIVE='https://pubs.usgs.gov/sir/2010/5090/bb/sir20105090bb_gis.zip'
REPORT='https://pubs.usgs.gov/sir/2010/5090/bb/sir20105090bb.pdf'
def data(k):
    with zipfile.ZipFile(D/'dd.zip')as z:
        layer=next(n.split('.gdb/')[0]+'.gdb'for n in z.namelist()if '.gdb/'in n)
    g='/vsizip/'+(D/'dd.zip').resolve().as_posix()+'/'+layer
    m,_,pt,a=og.raw.read(g,layer='DDP_'+k)
    assert m['crs']=='EPSG:4326'
    return [dict(zip(m['fields'],v),xy=p)for v,p in zip(zip(*a),sh.from_wkb(pt),strict=True)]
def references():
    pot=data('Deposits')
    salt=data('Halite')
    assert (len(pot),len(salt))==(66,41)
    for layer,items in [('Deposits',pot),('Halite',salt)]:
        for t in items:
            mine=layer=='Deposits'
            key=int(t['ID_NO' if mine else 'Hal_Dep_ID'])
            x,y=t['xy'].x,t['xy'].y
            site=t['SITE_NAME' if mine else 'Hal_Name']
            kind=t['TYPE_REC'] if mine else 'Halite occurrence'
            status=t['P_STATUS'] if mine else t['Comments']
            code=''
            if kind=='mine':
                assert status=='Active Production (2012)' and t['COUNTRY']=='Belarus' and t['COMMODS']=='K'
                code='DDP-'+str(key)
            if not mine and 'production' in status:
                assert key==2 and '2000-2001'in status
                code='DDP-H2'
            yield dict(layer='DDP_'+layer,number=key,site=site,kind=kind,status=status,
                lon=x,lat=y,listed_lon=float(t['LONGITUDE' if mine else 'Longitude']),
                listed_lat=float(t['LATITUDE' if mine else 'Latitude']),
                minerals=(t['K_MINERALS']or'').strip() if mine else 'halite',record=code,url=ARCHIVE)
def register(put,links):
    source=(D/'dd.zip').as_posix()
    links[source]=ARCHIVE
    links[(D/'usgs.pdf').as_posix()]=REPORT
    for t in references():
        key=t['record']
        if not key:continue
        uk=key=='DDP-H2'
        put(key,'DDP',t['lon'],t['lat'],'Ukraine' if uk else 'Belarus','Donetsk' if uk else 'Pripyat Basin',
            t['site'],'Production reported · 2000–01' if uk else 'Production reported · 2012',
            'Salt' if uk else 'Potash','','',REPORT+('#page=127'if uk else '#page=34'),'HAL' if uk else 'K',
            file=source,locator='USGS 2010–5090–BB · DDPripyat.gdb · '+t['layer']+(' · Hal_Dep_ID ' if uk else ' · ID_NO ')+str(t['number']),
            position=('Halite occurrence with a production note. Use as an area reference only.' if uk else
            'USGS mine point. Figure 3–3 shows a shaft symbol. The collection point underground is unknown.'))
