"""USGS regional facilities. Keep commodity rows, dates and ID scopes independent."""
import csv, hashlib, json
from collections import defaultdict
from pathlib import Path
import pyogrio, shapely, xlrd

base='https://pubs.usgs.gov/of/'
series={
 'ASI':('asia22.zip','2010/1254/','ASIA_DD/asia_shape.zip'),
 'EUR':('eur22.zip','2010/1257/','EUROPE_DD/eur_shape.zip'),
 'NEU':('nceu22.zip','2010/1255/','NCEURA_DD/nceura_shape.zip'),
 'LAC':('lat22.zip','2006/1375/','zip/OF1375_MinOps_LAC.zip')}
zone={'Turkey','Iran','U.A.E.','Saudi Arabia','Iraq','Oman','Israel','Jordan','Yemen','Syria','Kuwait','Lebanon','Bahrain','Qatar'}
african='https://doi.org/10.5066/P97EQWXP'
def clean(v):
    return '' if v in (None,'<null>','-','­­','NA') else ' '.join(str(v).split())
def layer(file,sub='',name=None):
    meta,ids,geo,values=pyogrio.raw.read('/vsizip/'+Path(file).resolve().as_posix()+sub,layer=name,return_fids=True)
    assert meta['crs']=='EPSG:4326'
    for fid,point,row in zip(ids,geo,zip(*values)):
        yield int(fid),shapely.from_wkb(point),dict(zip(meta['fields'],row))

def register(put,links):
    def enter(src,uid,country,x,y,date,kind,where,method,locator,file,url,lines,area='',position='',references=''):
        # One tuple per provider commodity record, also shown in the site card.
        def merge(i,sep=' / '):return sep.join(dict.fromkeys(t[i] for t in lines if t[i]))
        name=merge(1) or (where or country)+' (unnamed '+kind.lower()+')'
        put(src+'-'+uid,src,round(float(x),7),round(float(y),7),country,area,name,merge(4),merge(2,', '),'',method,
            url,merge(2,', '),locator=locator,file=file,locality=where,position=position,accuracy=merge(5),dated=date,
            deposit=kind,references=references,facility=lines)
    links['afdb22.json']='https://www.sciencebase.gov/catalog/item/607611a9d34e018b3201cbbf?format=json'
    file='Africa_GIS.gdb.zip'
    item,=[f for f in json.loads(Path('afdb22.json').read_bytes())['files'] if f['name']==file]
    links[file]=item['url']
    assert hashlib.md5(Path(file).read_bytes()).hexdigest()==item['checksum']['value']
    groups=defaultdict(list)
    for fid,p,r in layer(file,'/Africa_GIS.gdb','AFR_Mineral_Facilities'):
        if r['FeatureTyp']!='Mines and Quarries':continue
        assert abs(p.x-r['Longitude'])<1e-6 and abs(p.y-r['Latitude'])<1e-6
        groups[r['FeatureUID']].append((fid,r))
    assert len(groups)==881 and sum(map(len,groups.values()))==1174
    for uid,rows in groups.items():
        r=rows[0][1]
        assert all(v[k]==r[k] for _,v in rows for k in ('Country','Longitude','Latitude','DsgAttr06'))
        if all(v['LocOpStat'] in ('Construction','Planned') for _,v in rows):continue
        lines=[['OBJECTID '+str(fid),v['FeatureNam'],v['DsgAttr02'],clean(v['DsgAttr03']),v['LocOpStat'],
                v['LocConfid'],clean(v['MemoOther'])]for fid,v in rows]
        enter('AFR',uid,r['Country'],r['Longitude'],r['Latitude'],str(r['DsgAttr06']),r['FeatureTyp'],
              clean(r['MemoLoc']),'','AFR_Mineral_Facilities · FeatureUID '+uid,file,african,lines,
              clean(r['ADM1']),'LocConfid · '+clean(r['LocSource1']),clean(r['InfSource1']))
    for src,(file,report,part) in series.items():
        links[file]=base+report+part
        for fid,p,r in layer(file):
            latin=src=='LAC'
            kind=r['Op_Type' if latin else 'FAC_TYPE']
            if kind not in ('Mine','Mine and Plant','Quarry'):continue
            status=r['Status' if latin else 'STATUS']
            if status not in ('Active','Inactive'):continue
            x,y=(r['DD_Lon'],r['DD_Lat']) if latin else (r['DDLONG'],r['DDLAT'])
            assert abs(p.x-x)<.01 and abs(p.y-y)<.01
            uid=str(int(r['Position' if latin else 'POSITION']))
            date=str(int(r['Year' if latin else 'YEAR']))
            locator='Position '+uid+' · SHP FID '+str(fid)
            where='' if latin else clean(r['LOCATION'])
            name=clean(r['Op_Name' if latin else 'FAC_NAME'])
            good=clean(r['Commodity' if latin else 'COMMODITY'])
            precision='' if latin else clean(r['PRECISION'])
            enter(src,uid,r['Country' if latin else 'COUNTRY'],x,y,date,kind,where,clean(r['Method' if latin else 'MM']),
                  locator,file,base+report,[[locator,name,good,'',status,precision,clean(r['Notes' if latin else 'NOTES'])]],
                  position='Decimal coordinates in source')
    file='af06.xls'
    links[file]=base+'2006/1135/table1.xls'
    sheet=xlrd.open_workbook(file).sheet_by_name('Sheet1')
    for row in range(1,sheet.nrows):
        uid,country,name,kind,_,_,y,x,good,method,_,status,*_=sheet.row_values(row)
        if country not in zone or kind not in ('mine','mines','quarry'):continue
        if not isinstance(x,float) or not isinstance(y,float):continue
        locator=f'Sheet1 row {row+1} · Position {int(uid)}'
        enter('MEA',str(int(uid)),country,x,y,'2006 report',kind,'',clean(method),locator,file,base+'2006/1135/',
              [[locator,clean(name),clean(good),'',status.capitalize(),'','']],position='DD Longitude and DD Latitude')
def export(out,records,accepted):
    with (out/'Vugg-facilities.csv').open('w',encoding='utf-8-sig',newline='')as f:
        w=csv.writer(f)
        w.writerow('site_id map_status country_as_published longitude latitude year_or_edition type locator row name commodity form status precision note file source'.split())
        import gravel
        for code,r in records.items():
            for line in r.get('facility',[]):
                w.writerow([code,'mapped' if code in accepted else 'held · locality conflict' if code in ('LAC-288','NEU-258') or code in gravel.REJECT else 'held · country check',r['country'],r['lon'],r['lat'],
                            r['dated'],r['deposit'],r['locator'],*line,r['file'],r['url']])
