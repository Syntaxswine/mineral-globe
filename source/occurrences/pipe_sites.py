"""Historical diamond localities. One source row is not necessarily one mine."""
import csv, re, subprocess, zipfile
from collections import Counter
from pathlib import Path
from functools import lru_cache
from lxml.html import fromstring
import xlrd
from pyproj import Geod

D=Path('portal76')
root=Path('../..')
g=Geod(ellps='WGS84')
PLACE={'ZWE0043':'AFR-ZWE056','SLE0004':'AFR-SLE007','BWA0013':'KDM-1'}
kar=(round(25+28/60+13/3600,7),round(-21-30/60-35/3600,7))
def url(f):
    return (D/(f+'.url')).read_text(encoding='utf8').strip()
def ref(f,n):
    return url(f+'.pdf')+'#page='+str(n)
@lru_cache(None)
def pages(f):
    return subprocess.check_output(['pdftotext','-layout',str(D/(f+'.pdf')),'-']).decode().replace('\r','').split('\f')
def table(name):
    with (root/f'Vugg-{name}.csv').open(encoding='utf-8-sig',newline='') as fp:
        return list(csv.DictReader(fp))

# Micon, Table 1.1. Use working type at the assessment date. Mir caveat pp. 18,26 (PDF).
assets={
 8542:('Udachnaya Pipe','Udachny','Underground'),
 42940:('Zarnitsa Pipe','Udachny','Open pit'),
 38706:('Kluch Piropovy Placer','Udachny','Open pit'),
 39025:('Zakonturnaya Deluvial Placer','Udachny','Open pit'),
 29869:('Jubilee Pipe','Aikhal','Open pit'),
 44056:('Aikhal Pipe','Aikhal','Underground'),
 8540:('Komsomolskaya Pipe','Aikhal','Open pit'),
 10848:('Mir Pipe','Mirny','Underground'),
 30856:('International Pipe','Mirny','Underground'),
 29865:('Sytykanskaya pipe','Aikhal','Open pit'),
 13730:('Irelyakh Placer','Mirny','Open pit / dredging'),
 16779:('Nyurbinskaya Placer','Nyurba','Open pit'),
 13728:('Gornoye Placer','Mirny','Dredging'),
 13732:('Vodorazdelnye Galechniki Placer','Mirny','Open pit'),
 8541:('Nyurbinskaya Pipe','Nyurba','Open pit'),
 8539:('Botuobinskaya Pipe','Nyurba','Open pit'),
 52988:('Botuobinskaya Placer','Nyurba','Open pit'),
 10689:('Arkhangelskaya Pipe','Lomonosov','Open pit'),
 10693:('Karpinskogo-1 Pipe','Lomonosov','Open pit')}
warnings={
 10848:'Micon PDF pp. 18, 26 report flooding and suspension. Underground is the method.',
 29869:'Superseded edition 7182 has the same coordinates and a different sheet list.',
 8540:'Central ore column only. The report names the broader pipe.',
 44056:'2017 reference. Earlier edition 7181 has a different position.',
 52988:'2017 placer position. The pipe has a separate passport. Earlier edition 16778 differs.',
 16779:'Placer passport В-638. Earlier edition 18130 differs. Micon’s 2013 report also locates the placer near the pipe.',
 29865:'Micon PDF p. 17 reports withdrawal from production in 2001.',
 13730:'Lower Irelyakh. The replaced 1983 passport 13729 has a different point. No individual dredge located.',
 38706:'Stream placer. Keep separate from the nearby deluvial placer.',
 8542:'Whole pipe. East body samples have no analytical coordinates here.'}
hold={'RS003DIA':8542,'RS004DIA':29865,'RS006DIA':29869,'RS007DIA':44056,'RS008DIA':10848}
def passports():
    out={}
    rows=' '.join(pages('ass0')[7].split())
    for n in range(1,18):
        f=f'r{n}.html'
        doc=fromstring((D/f).read_text(encoding='utf8'))
        for i,tr in enumerate(doc.xpath('//tr[td/a[contains(@href,"view_one")]]'),1):
            key=int(tr.xpath('.//a/@href')[0].split('=')[-1])
            num,name,ores,pos,_=[' '.join(c.text_content().split())for c in tr.xpath('./td')]
            name=name.removesuffix(' ссылка')
            xy,sheet,district=pos.split('/',2)
            lat,lon=map(float,re.fullmatch(r'шир=([0-9.]+),долг=([0-9.]+)',xy).groups())
            code,edition=num.rsplit(' /',1)
            assert key not in out and 'алмаз'in ores.lower()
            asset,group,method=assets.get(key,('','',''))
            if key==29865:
                assert '2001 the Sytykansky open pit was withdrawn' in ' '.join(pages('ass0')[16].split())
            elif asset:
                assert group+' GOK' in rows.split(asset,1)[1][:100] and method.split(' /')[0].casefold() in rows.split(asset,1)[1][:145].casefold()
            out[key]=dict(id=key,passport=code,edition=edition,name=name,latitude=lat,longitude=lon,
                sheet=sheet,district=district,page=n,row=i,file=f,
                site=f'RFD-{key}' if asset else '',asset=asset,division=group,method=method,
                scope=warnings.get(key,'Deposit reference.' if asset else 'Catalogue only.'),
                source='https://reports.geologyscience.ru/kadastr_view_one.php?id='+str(key),
                assessment=ref('ass0',17 if key==29865 else 8) if asset else '')
    assert len(out)==330 and set(assets)<=out.keys()
    for r in out.values():
        r['other_editions']=' | '.join(str(k)for k,t in out.items()if t['passport']==r['passport'] and k!=r['id'])
    return out

labels={'United States of America':'United States','Democratic Republic of Con':'Congo (Kinshasa)',
        'Congo':'Congo (Brazzaville)',"Cote d'Ivoire":"Cote D'Ivoire"}
prod={'YA':'Artisanal','YC':'Commercial','Y':'Scale unspecified'}
def screen(catalogue):
    import yearbook
    with zipfile.ZipFile(D/'dia.zip')as z:
        wb=xlrd.open_workbook(file_contents=z.read('DIADATA Excel file.xls'))
    s=wb.sheet_by_name('DIADATA')
    err=wb.sheet_by_name('ERRATA')
    flags=set(err.col_values(err.row_values(0).index('PRIMKEY'),1))
    assert s.nrows==1176 and len(flags)==84
    def date(n,j):
        c=s.cell(n,j)
        if c.ctype==xlrd.XL_CELL_DATE:
            return xlrd.xldate_as_datetime(c.value,wb.datemode).date().isoformat()
        return str(c.value)
    audit=[];pts=[]
    for i in range(1,s.nrows):
        r=dict(zip(s.row_values(0),s.row_values(i)))
        key=r['PRIMKEY'];country=labels.get(r['COUNTRY'],r['COUNTRY'])
        p=r['MINEINFO'];loc=r['LOCDER'];lon,lat=r['LONG'],r['LAT']
        assert r['VERSION']==1.1
        note='';other=hold.get(key);offset=None
        if p not in prod:note='Production code'
        elif loc!='A1':note='Indirect or unknown position'
        elif not r['RES']:note='Blank resource field'
        elif key in flags:note='ERRATA subset'
        elif other:
            t=catalogue[other]
            offset=round(g.inv(lon,lat,t['longitude'],t['latitude'])[2])
            assert offset>1000
            note='Different Russian reference'
        else:
            assert r['RES']=='DIA' and r['NAME']
            pts.append([lon,lat,r['NAME'],country,'','','',str(i)])
        audit.append(dict(row=i+1,key=key,name=r['NAME'],country=country,resource=r['RES'],
            production=p,location=loc,deposit=r['DIAINFO'],errata=int(key in flags),
            discovery=date(i,20),disc_precision=int(r['DISCPRES']),first_output=date(i,22),
            prod_precision=int(r['PRODPRES']),longitude=lon,latitude=lat,compare=other,separation_m=offset,
            decision=note,site='',source='DIADATA Excel file.xls · DIADATA'))
    _,diff,details=yearbook.spatial(pts,table('country-coverage'))
    for r in audit:
        if r['decision']:continue
        i=r['row']-1
        if str(i)in diff:
            r['decision']='Different country' if diff[str(i)] else 'No country interior'
        else:
            r.update(site=f'DIA-{i:04}',decision='Historical reference')
    assert sum(r['errata']for r in audit)==84
    return audit

def register(put,links):
    cat=passports()
    for f in ['dia.zip','ass0.pdf','kar1.pdf',*(f'r{i}.html'for i in range(1,18))]:
        links[(D/f).as_posix()]=url(f)
    for r in screen(cat):
        if not r['site']:continue
        kind={'P':'Primary','S':'Secondary','M':'Marine','U':'Unspecified deposit'}[r['deposit']]
        put(r['site'],'DIA',r['longitude'],r['latitude'],r['country'],'',r['name'],
            'Historical diamond production area · '+prod[r['production']],'Diamond','','',
            'https://www.prio.org/data/10','Diamond',file=(D/'dia.zip').as_posix(),
            locator=f"DIADATA XLS 1.1 · DIADATA worksheet row {r['row']} · {r['key']} · {r['production']} · A1",
            position=kind+' · PRIO source coordinates. A field or river can cover many workings. Two decimals, variable accuracy. No claim of present production.')
    for k in assets:
        r=cat[k]
        f=f'rf{k}.html'
        doc=' '.join(fromstring((D/f).read_text(encoding='utf8')).text_content().split())
        assert 'прибл. +- 60 минут' in doc and 'состояние паспорта: действующий' in doc
        links[(D/f).as_posix()]=url(f)
        report='PDF p. 17' if k==29865 else 'Table 1.1'
        put(r['site'],'RFD',r['longitude'],r['latitude'],'Russia',r['district'],r['asset']+' · '+r['name'],
            'Withdrawn in 2001' if k==29865 else 'Suspended in 2018 assessment' if k==10848 else 'Diamond working · 2018 assessment',
            'Diamond','',r['method'],r['source'],'Diamond',file=(D/f).as_posix(),
            locator=f"{r['passport']} /{r['edition']} · {r['sheet']} · Micon {report} · {r['division']} GOK",
            position='Approximate deposit area · catalogue warns ±60 arcminutes. Datum unspecified. '+r['scope'],references=r['assessment'])
    put('KDM-1','KDM',*kar,'Botswana','Central District','Karowe Diamond Mine · AK6',
        'Operating open pit · 2023 study','Diamond','','Open pit',ref('kar1',75),'Diamond',
        file=(D/'kar1.pdf').as_posix(),locator='Lucara · PDF pp. 75, 79 · §4.1 and Table 4-1 · ML 2008/6L',
        position='Published geographic property point. The UTM alternative is nearer the drill collars. Neither identifies an inclusion or sample.')
