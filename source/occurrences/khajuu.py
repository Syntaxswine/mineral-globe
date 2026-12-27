"""Khajuu Ulaan · keep an ore body, an assessment and a surface title distinct."""
from naito import b,tab,seq,url,gap,digest
from lxml.html import fromstring
import re

BODY={
 757:('1','Below the 1,050 m level only. The cadastre uses Khairkhan Chuluu.'),
 783:('2, 3, 5','Body 3 also occurs under MV-016879. Obtain 1984–88 sections before tracing continuity.'),
 784:('7a','Do not substitute the undivided 7 reserve for 7a.'),
 785:('3','Body 3 also occurs under MV-003389. The titles alone do not delineate it.'),
 787:('','Delgerekh listing. Khajuu Ulaan occurs in the licence field. Different holder, kept apart.'),
 851:('4','Earlier use of MV-016879. Dadal in the planning entry conflicts with Darkhan.'),
 853:('1','Another holder and a different printed code, MB-016818. No alias assumed.')}
def claims():
    import eruu
    by={r['id']:r for r in tab('Eruu-planning')}
    for f in eruu.j('d0')['features']:
        a=f['properties'];n=int(a['NO'])if str(a['NO']).isdigit()else 0
        if n not in BODY:continue
        item=by['D'+str(a['OBJECTID'])]
        assert int(item['number'])==n and item['mineral']=='CaF2'and item['sheet']=='L-49-XIV'
        body,note=BODY[n]
        yield dict(id='K'+str(n),kind='Planning lead',date=a['DECISN_DT'],number=n,body=body,planning=item['id'],
            codes=item['codes'],fund=item['funds'],entries=item['entries'],scope=a['SUM_'],value='',note=note,
            file=item['file'],locator=item['locator'],source=item['source'])
    reports={v['id']:v for v in tab('Anas-reports')}
    for n in (2026,7827,9965):
        f='e%d.html'%n;r=reports['E'+str(n)]
        cells=[' '.join(t.text_content().split())for t in fromstring(b(f).decode()).xpath('//tr')]
        labels=cells[11].split('дугаар ')[-1]
        codes=['MV-%06d'%int(v)for v in re.findall(r'\d+',labels)]
        assert set(codes)==set(r['codes'].split(' | ')) and r['date']in cells[4]
        yield dict(id=r['id'],kind='Assessment',date=r['date'],number=n,body='',planning='',codes=seq(codes),fund='',entries='',
            scope=labels,value=cells[6].split('дугаар ')[-1],note='Bayantegsh Impex. Compare the codes in field 11. The report ID is not its year.',
            file=f,locator='EIC · fields 2, 4, 6, 8, 9, 11',source=url(f))
    four='MV-003389 | MV-006454 | MV-012203 | MV-016879'
    two='MV-003389 | MV-016879'
    # Report year and reference year differ. Never reassign production to individual parcels.
    events=[
    (7397,3,'2022','Area','','Table 1',four,'123.58 ha','The four register areas sum to 123.18 ha. The two codes with extra zeros in the header are checked against Table 1.'),
    (7397,4,'2022','Output','','Above Fig. 1',four,'16,350 t ore moved · 400 t fluorspar','Project total. The ratio is not a metallurgical recovery. The report also lists 11,148 m³ stripping.'),
    (7397,4,'2019','Remaining ore','1','§1.2',four,'C1 66,420 t · C2 56,900 t','All six body-class values together sum to 166,719 t.'),
    (7397,4,'2019','Remaining ore','4','§1.2',four,'B 20,509 t · C1 8,702 t','No licence column in this breakdown.'),
    (7397,4,'2019','Remaining ore','5','§1.2',four,'B 1,288 t','Keep separate from planned production.'),
    (7397,4,'2019','Remaining ore','7','§1.2',four,'C2 12,900 t','No suffix given.'),
    (7397,4,'2021–25','Plan','4, 5','§1.2',four,'Open and underground','The 2024 document describes a different date range for this pair.'),
    (7431,1,'2024','Place','','Cover','','Ikh Khet · Dornogovi','PDF 3, fields 5–8 give Darkhan, Khentii and four licences. The cadastre supports Darkhan. Retain both descriptions.'),
    (7431,4,'2024','Area','','Capacity',four,'123.8 ha','Different again from the 2022 report.'),
    (7431,4,'2024','Remaining ore','','Capacity',four,'B 20.2 kt at 84.5% · C1 86.3 at 46.3% · C2 63.5 at 29.8%','Printed total 169.7 kt. The three categories add to 170.0 kt. Grade is CaF₂ in ore, not a fluid analysis.'),
    (7431,4,'2024','Plan','1, 2, 5, 7','Capacity',four,'13-year scope','The same passage mentions bodies 4 and 5 for 2019–22.'),
    (7431,5,'2024','Area','','Coordinates',two,'68.65 ha','The register sum for this pair agrees. Compare the 2020 feasibility index, fund 9215.'),
    (7431,5,'2024','Remaining ore','','Deposit summary',two,'30.5 kt · mean 45.57% · cut-off 24.9%','Veins and stringers, thickness 1–2 m. Keep the narrower page scope separate.'),
    (7431,5,'2024','Historical lead','','Project purpose','','V. A. Khrapov · A. A. Makarov · Berkh from 1975','The retrospective prints 1954–1995. Do not infer a discovery year from this range.'),
    (7431,11,'2024','Section lead','3, 4','Geological reserves','','1,150 m level','The text discusses crosscuts beneath body 4 and excludes deeper material. A section is still needed to trace body 3.')]
    for i,(pdf,page,date,kind,body,loc,codes,value,note)in enumerate(events,1):
        f='p%d.pdf'%pdf
        yield dict(id='P'+str(i),kind=kind,date=date,number=pdf,body=body,planning='',codes=codes,fund='9215'if i==12 else '',
            entries='tz20-9215'if i==12 else '',scope='Project'if i==2 else 'Passage only',value=value,note=note,
            file=f,locator='PDF %d · '%page+loc,source=url(f)+'#page='+str(page))

# Table 1, in printed order. Minutes and seconds, E then N, fixed degrees 109 and 46.
CORNERS={
 6454:'52 16 20 14 / 52 40 20 14 / 52 40 19 58 / 52 16 19 58',
 3389:'52 32 18 55 / 52 32 19 15 / 52 57 19 15 / 52 57 18 55',
 12203:'52 14 19 15 / 52 14 19 32 / 52 40 19 32 / 52 40 19 15',
 16879:'53 5.29 19 16.74 / 52 41.8 19 16.74 / 52 41.8 19 39.75 / 53 5.29 19 39,75'}
def vertices():
    import anas
    index={r['id']:r for r in tab('Anas-licences')}
    ids={n:'MV-%06d'%n for n in CORNERS}
    wanted={int(index[k]['fid'])for k in ids.values()}
    cad={a['FID']:a for a in anas.polygons('')if a['FID']in wanted}
    for pdf,keys,page in [(7397,list(CORNERS),3),(7431,[16879,3389],5)]:
        for n in keys:
            k=ids[n];m=index[k];poly=cad[int(m['fid'])]
            assert poly['geometry_sha256']==m['geometry_sha256']
            pts=list(poly['g'].exterior.coords)[:-1]
            assert len(pts)==4
            for i,row in enumerate(CORNERS[n].split(' / '),1):
                x,y,z,w=row.split()
                p=109+int(x)/60+float(y)/3600,46+int(z)/60+float(w.replace(',','.'))/3600
                dist,j=min((gap(p,q),j)for j,q in enumerate(pts))
                sep=''if pdf==7397 and n==16879 and i==4 else '′'
                f='p%d.pdf'%pdf
                yield dict(id='V%d-%d-%d'%(pdf,n,i),code=k,corner=i,year='2022'if pdf==7397 else '2024',
                    printed='109°'+x+'′'+y+'″ E · 46°'+z+sep+w+'″ N',lon=round(p[0],9),lat=round(p[1],9),
                    vertex=j+1,east=pts[j][0],north=pts[j][1],metres=round(dist,2),fid=m['fid'],geometry_sha256=m['geometry_sha256'],
                    note='Missing minute separator interpreted using the 2024 repeat.'if not sep else '',
                    file=f,locator='PDF %d · '%page+('Table 1'if pdf==7397 else 'Coordinates')+' · '+str(n)+' · '+str(i),
                    source=url(f)+'#page='+str(page))
