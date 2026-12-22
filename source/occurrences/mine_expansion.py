"""OMI, MINOCC and INGEMMET. Source files stay local and the query register is exported."""
import csv,html,json,re,zipfile
import xml.etree.ElementTree as et
from datetime import date as calendar_date,timedelta
from pathlib import Path
from ontario_tiles import tiles,indexes

peru='https://geocatmin.ingemmet.gob.pe/arcgis/rest/services/SERV_METALOGENETICO/MapServer/1'
qld='https://spatial-gis.information.qld.gov.au/arcgis/rest/services/GeoscientificInformation/MiningResources/MapServer'
query='/query?where=1%3D1&outFields=objectid,site_no,occur_name,site_locality,loc_method,loc_accuracy,date_current,mine_status,exposure_type,main_commodity,main_commodity_code,all_commodities,group_name&returnGeometry=true&outSR=4326&orderByFields=site_no&resultRecordCount=2000&f=json&resultOffset='
def read(name):return json.loads(Path(name).read_bytes())
def register(put,links,goods):
    def add(code,*args,**kw):
        assert code not in ids
        ids.add(code)
        put(code,*args,**kw)
    ids=set()
    for url,name in indexes:links[name]=url
    for cat,url,path in tiles():
        links[path]=url
        with zipfile.ZipFile(path) as z:
            tree=et.fromstring(z.read('doc.kml'))
            for p in tree.iterfind('.//{*}Placemark'):
                x,y,*_=p.findtext('.//{*}coordinates').split(',')
                desc=p.findtext('{*}description')
                text=html.unescape(re.sub('<[^>]*>','',desc.replace('<br>','||')))
                status,name,primary,secondary,code=(t.strip() for t in text.split('||||'))
                assert code.startswith('MDI') and ('mineral-inventory='+code) in desc
                assert status==['Producing Mine','Past Producing Mine','Past Producing Mine (Low Tonnage)'][cat]
                name,primary,secondary=[v.split(':',1)[1].strip()for v in [name,primary,secondary]]
                add('ON-'+code,'ON',float(x),float(y),'Canada','Ontario',name,status,primary,secondary,'',
                    'https://www.geologyontario.mines.gov.on.ca/persistent-linking?mineral-inventory='+code,
                    ' | '.join([primary,secondary]).strip(' |'),locator=code+' · '+path,file=path)
    assert len(ids)==1135
    for layer in (2,101,102,14,15,16):
        base=qld+'/'+str(layer)+'/query?'
        count='qmine-count-'+str(layer)+'.json'
        links[count]=base+'where=1%3D1&returnCountOnly=true&f=json'
        n=read(count)['count']
        fetched=0
        for start in range(0,n,2000):
            path='qmine-'+str(layer)+'-'+str(start)+'.json'
            links[path]=qld+'/'+str(layer)+query+str(start)
            for feature in read(path)['features']:
                r=feature['attributes'];g=feature['geometry'];fetched+=1
                code=str(r['site_no'])
                assert r['mine_status']=={2:'OPERATING MINE',14:'OPERATING MINE',15:'CARE AND MAINTENANCE',101:'CARE AND MAINTENANCE',16:'ABANDONED MINE',102:'ABANDONED MINE'}[layer]
                date=(calendar_date(1970,1,1)+timedelta(days=r['date_current']//86400000)).isoformat() if r['date_current'] is not None else ''
                add('QLD-'+code,'QLD',round(g['x'],7),round(g['y'],7),'Australia','Queensland',r['occur_name'],
                    r['mine_status'].title(),(r['main_commodity'] or '').capitalize(),'','',
                    base+'where=site_no%3D'+code+'&outFields=*&outSR=4326&f=pjson',r['all_commodities'] or r['main_commodity_code'] or '',
                    locator='Layer '+str(layer)+' · site_no '+code+' · OBJECTID '+str(r['objectid']),file=path,
                    project=r['group_name'],position=r['loc_method'],locality=r['site_locality'],dated=date)
        assert fetched==n
    path='peru-1.json'
    links[path]=peru+'/query?where=1%3D1&outFields=*&returnGeometry=true&outSR=4326&f=json'
    layer=read(path)
    assert not layer.get('exceededTransferLimit')
    for feature in layer['features']:
        r=feature['attributes'];g=feature['geometry']
        if r['COD_TIPO']!='Mina' or r['ESTADO'] not in ('Inactivo','Cierre','Produccion','Activa','Paralizado','Abandonada'):continue
        assert r['REGISTRO']=='Publicable' and r['DATUM']=='84'
        code=r['COD_UNICO']
        series=[]
        for j,line in enumerate((r['PRODUCCION']or'').splitlines(),1):
            if not line.strip():continue
            m=re.fullmatch(r'(\d{4}) (\S+) ([\d.,]+) (\S+) \((.*)\)',line)
            assert m,line
            year,element,quantity,unit,period=m.groups()
            series.append([j,year,element,quantity,unit,period,line])
        add('PE-'+code,'PE',round(g['x'],7),round(g['y'],7),'Peru','',r['UNIDAD'],r['ESTADO'],
            goods(r['ELE_PRINC']),goods(r['ELE_ACOMPA']),r['METODO_EXPLOT']or'',
            peru+'/query?where=COD_UNICO%3D%27'+code+'%27&outFields=*&outSR=4326&f=pjson',
            ' | '.join([r['ELE_PRINC'] or '',r['ELE_ACOMPA']or'']).strip(' |'),
            locator='COD_UNICO '+code+' · OBJECTID '+str(r['OBJECTID'])+' · '+r['GLOBALID'],file=path,
            deposit=r['ST_YACIM'],series=series,quality=r['CD_CALIDAD'])
    assert len(ids)==1135+16287+358
def series_csv(out,records):
    with (out/'Vugg-Peru-production.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f)
        w.writerow('site_id site_name locator source_line year_label element printed_value printed_unit period printed_record source_url'.split())
        for k,r in records.items():
            for v in r.get('series',[]):w.writerow([k,r['name'],r['locator'],*v,r['url']])
