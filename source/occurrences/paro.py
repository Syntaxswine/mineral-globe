"""Bhutan MAS map and Mongolia coal. Keep point estimates tied to their source edition."""
from pathlib import Path
from collections import Counter,defaultdict
from functools import lru_cache
from pyproj import Geod
from shapely.geometry import shape,Point
import pyogrio.raw as io
import shapely as sh
import json,math,re,zipfile
from sary import ROOT,tab,sha,pack
D=Path(__file__).resolve().parent/'paro60'
G=Geod(ellps='WGS84')
REPORT='https://doi.org/10.3133/ofr20151144'
PUBLIC='https://dgm.gov.bt/MineralPortal/Information.do'
CHOICES={'BTN0013':47,'BTN0017':157,'BTN0018':158,'BTN0023':33,'BTN0024':188,'BTN0025':55,'BTN0027':27}
PLACE={k:'BMA-'+str(v)for k,v in CHOICES.items()}
def url(f):return (D/(f+'.url')).read_text(encoding='utf8').strip()
def digest(f):return sha((D/f).read_bytes())
def metres(a,b):return G.inv(*(float(r[k])for r in [a,b]for k in ['lon','lat']))[2]
def collapse(v):return ' '.join((v or '').split())
@lru_cache(None)
def districts():
    import druk
    return [[(f['properties'][key],shape(f['geometry']))for f in druk.read(name)['features']]
        for name,key in [('districts.json','dzongkhag'),('dz.json','shapeName')]]
def regions(x,y):
    p=Point(x,y)
    return [' | '.join(k for k,g in group if g.contains(p))for group in districts()]
def bhutan():
    import phosphate
    source=json.loads((D/'mines.json').read_bytes())
    for i,r in enumerate(source,1):
        name=collapse(r['mine_name'])
        x,y=r['lng'],r['lat']
        same=other=''
        if name=='NA' or not name:decision='Name unavailable'
        elif None in (x,y):decision='Missing coordinates'
        elif x==y==0:decision='Zero pair'
        elif not(-180<=x<=180 and -90<=y<=90):decision='Beyond degree limits'
        elif x==y:decision='Repeated coordinate'
        elif not (same:=regions(x,y)[0]):decision='Outside districts'
        elif i in (38,39):decision='Possible transposition'
        else:decision='Portal reference'
        if same:other=regions(x,y)[1]
        note={
          38:'Deorali and the Khanuekhola name point toward Dagana. The coordinates fall in Samtse. Check the adjacent row.',
          39:'Tading suggests Samtse. The point falls in Dagana near the preceding name’s surveyed centre. No swap made.',
          26:'Stone quarry. The audit separately lists a limestone mine. No transfer of product.',
          32:'Gidaphug Top. Compare the Nortak lease and the 2019 visit. Location within the mine remains unknown.',
          22:'RSA mine. Keep distinct from the Nortak Top lease.',
          23:'Stone quarry. Keep distinct from both marble leases.',
          43:'Closer to the West centre than to the centre with the same name.',
          55:'Pugli. Titi is the closer surveyed centre. Do not transfer Penden output there.',
          8:'The nearest centre names Khothakpa. The portal also has a separate Khothakpa listing.'
        }.get(i,'Map reference only. No date, production or surveyed footprint inferred.'if decision=='Portal reference'else
            'Retain as a source row only. An unavailable name or unusable point does not locate a working.')
        site='BMA-'+str(i)if decision=='Portal reference'else ''
        terms=[w for w in ('Stone','Quartzite','Iron Ore','Coal','Limestone','Marble','Gypsum','Talc','Dolomite','Granite')if ' '+w+' 'in ' '+name+' ']
        commodity=', '.join(terms)or ('Quartzite'if 'Quartizte'in name else '')
        yield dict(id='B'+str(i),ordinal=i,site=site,name=name,place=collapse(r['place']),raw_name=r['mine_name'],
          raw_place=r['place']or '',lat=y if y is not None else '',lon=x if x is not None else '',district=same,comparison=other,
          country_screen=('BT'if phosphate.inside('Bhutan',x,y)else 'Miss')if same else '',
          commodity=commodity,decision=decision,note=note,source=PUBLIC,
          locator='All Existing Mines · response row '+str(i),display_hash=sha(pack([r[k]for k in ['mine_name','place','lat','lng']]).encode()))
def raw(layer):
    src='/vsizip/'+(D/(layer+'.zip')).as_posix()
    m,ids,w,val=io.read(src,return_fids=True)
    assert m['crs']==('EPSG:4214' if layer=='analytical-data' else 'EPSG:4326')
    return [dict(idx=int(i),**dict(zip(m['fields'],v)),geom=sh.from_wkb(g))for i,g,v in zip(ids,w,zip(*val))]
@lru_cache(None)
def page(f,n):
    import pypdfium2 as pdf
    with pdf.PdfDocument(D/f)as book:
        p=book[n-1]
        txt=p.get_textpage()
        value=collapse(txt.get_text_bounded())
        txt.close();p.close()
    return value
def cite(f,n,location):
    return dict(file=f,pdf=n,locator=location,passage_sha256=sha(page(f,n).encode()),source=url(f)+'#page='+str(n))
def deposits():
    import phosphate
    pts=sorted(raw('coal-deposits'),key=lambda v:v['MapIDNum'])
    count=0
    for pdf,n in [(12,25),(14,26),(16,40),(18,40),(20,40),(22,4)]:
        s=page('mon.pdf',pdf)
        hits=list(re.finditer(r'(\d{2}\.\d{5,6})\s+(\d{2,3}\.\d{5,6})\s+(Deposit;? (?:Occurrence )?|Occurrence )(Active|Inactive|NA)\b',s))
        assert len(hits)==n,(pdf,len(hits))
        for h in hits:
            v=pts[count]
            count+=1
            i=count+int(count>=174)  # Both editions skip 174.
            y,x=h.group(1),h.group(2)
            g=v['geom']
            assert v['MapIDNum']==i and v['Longitude']==v['Latitude']
            assert max(abs(g.x-float(x)),abs(g.y-float(y)),abs(g.y-v['Latitude']))<.000001
            status=h.group(4)
            mine=status in ('Active','Inactive')
            if mine:assert phosphate.inside('Mongolia',float(x),float(y))
            yield dict(id='M'+str(i),number=i,site='MCL-'+str(i)if mine else '',name=v['FeatName'],
              feat=v['FeatType'],mine=status,dbf_activity=v['MineActiv']or '',coal=v['CoalType']or '',province=v['Aimag'],
              basin=v['CoalBasin']or '',region=v['CoalProv']or '',area=v['CoalArea']or '',geology=v['CoalGpsFms']or '',
              age=v['CoalAges']or '',lat=y,lon=x,raw_lat=v['Latitude'],raw_lon=v['Longitude'],
              geometry_x=g.x,geometry_y=g.y,offset_m=round(G.inv(g.x,g.y,float(x),float(y))[2],4),
              comments=v['Comments']or '',references=v['Sources'],original=v['OrigMapNum'],fid=v['idx'],
              decision='Reported mine'if mine else 'No activity label',
              note='The DBF longitude repeats latitude. Table 1 and geometry agree. Map scale only.'+
                 (' Activity differs in the attribute table. See both labels.'if i in (23,31)else ''),
              **cite('mon.pdf',pdf,'USGS OFR 2015–1144 · Table 1 · map '+str(i)))
    assert count==len(pts)==175
def register(put,links,table):
    for f in ['mines.json','coal-deposits.zip','mon.pdf']:links['paro60/'+f]=url(f)
    for r in bhutan():
        if r['site']:
            put(r['site'],'BMA',r['lon'],r['lat'],'Bhutan',r['district'],r['name'],'Portal listing',r['commodity'],'',
                'Bhutan DGM · public map',r['source'],r['commodity'],file='paro60/mines.json',
                locator=r['locator'],locality=r['place'],position='Portal point. Check name and lease against the survey centre.')
    for r in deposits():
        if r['site']:
            put(r['site'],'MCL',float(r['lon']),float(r['lat']),'Mongolia',r['province'],r['name'],
              r['mine']+' in source','Coal','', 'USGS · historical coal map',r['source'],'Coal',file='paro60/mon.pdf',
              locator=r['locator'],position='Map-scale coal reference. DBF longitude repeats latitude. Using the printed pair.')

# No datum conversion inferred. The analytical layer says Beijing 1954, the
# deposit layer says WGS84. These comparisons use the published numbers only.
MEASURES=dict(zip('ash sulfur sulfate_s pyritic_s organic_s hg_ppm fe_pct as_ppm cu_ppm pb_ppm sb_ppm zn_ppm'.split(),
    'L2AshYield L2SPercnt L2SulfateS L2PyriticS L2OrganicS L1HgPpm L1FePercnt L1AsPpm L1CuPpm L1PbPpm L1SbPpm L1ZnPpm'.split()))
def samples(deps):
    import coal
    from decimal import Decimal
    cols=dict(zip(coal.KEYS,coal.COLUMNS))
    original={r['lab_id']:r for r in tab('Coal-samples')if r['country']=='Mongolia'}
    areas=[(f['properties'],shape(f['geometry']))for f in json.loads((D/'pin.geojson').read_bytes())['features']]
    def screen(x,y):
        hits=[v for v,g in areas if g.contains(Point(float(x),float(y)))]
        return [' | '.join(v[k]for v in hits)for k in ('shapeName','shapeID')]
    basins=raw('coal-areas-basins-provinces')
    def basin(x,y):return ' | '.join(f['NAME']for f in basins if f['geom'].contains(Point(float(x),float(y))))
    records=[];readings=[]
    for i in sorted(raw('analytical-data'),key=lambda r:r['MapNumber']):
        n=int(i['MapNumber'])
        lab=str(int(i['Lab1SmpNum']))
        w=original.pop(lab)
        assert w['field']==i['PriFieldID'] and w['mine']==i['CoalMine']and w['job']==i['Lab1JobNum']
        lx,ly=w['lon'],w['lat']
        x,y=float(i['LongDD']),float(i['LatDD'])
        u,v=i['geom'].x,i['geom'].y
        hits=[d for d in deps if max(abs(d['geometry_x']-u),abs(d['geometry_y']-v))<1e-6]
        assert len(hits)==1
        d,=hits
        a,b=screen(lx,ly);c,e=screen(x,y);f,h=screen(u,v)
        # Manually reviewed names, independent of which dot is under a sample symbol.
        target=[22,23,31,28,37,39,None,21,76,15,19,18,17,1,8][(n-1)//2]if n<=30 else 97 if n==31 else {32:5,34:83,36:None}[n-n%2]
        same=target==d['number']
        verdict='Name compatible with symbol'if same else 'Symbol over another name'if target else 'No secure name link'
        note='The figure symbol cannot identify a specific working or sampling position.'
        if n in (13,14):note='Southern Sharyngol. Field 2 names Eldev. Neither a move to northern Sharyn Gol nor a Zuun dalan assignment follows.'
        if n in (15,16):note='Northern Sharyngol. Archive 7613 supports the district name. Keep separate from samples 13 and 14.'
        if n==31:
            verdict='Workbook district conflict'
            note='Delger in both field metadata and archive 7588. The later attribute pair and Fig. 3 symbol at deposit 97 fit that district. Original sampling coordinates unresolved.'
        if n in (36,37):note='Location approximate in the analytical comments. No mine assignment to Deed nuur.'
        records.append(dict(id='S'+str(n),number=n,lab=lab,job=w['job'],second_lab=i['Lab2SmpNum'],mine=w['mine'],kind=w['kind'],
            collection=2002,method=w['type'],field=w['field'],field2=w['field2'],area=w['province'],locality=w['city'],rank=w['rank'],
            context=i['Comments']or '',workbook=w['key'],sheet=w['sheet'],row=w['row'],site=w['site'],row_sha256=w['row_sha256'],
            book_x=lx,book_y=ly,attribute_x=x,attribute_y=y,symbol_x=u,symbol_y=v,datum='Beijing 1954 (shapefile)',
            book_area=a,attribute_area=c,symbol_area=f,book_code=b,attribute_code=e,symbol_code=h,
            book_basin=basin(lx,ly),attribute_basin=basin(x,y),symbol_basin=basin(u,v),
            attr_km=round(metres(w,dict(lon=x,lat=y))/1000,2),symbol_km=round(metres(w,dict(lon=u,lat=v))/1000,2),
            coincidence=d['id'],deposit=d['name'],name_lead='M'+str(target)if target else '',
            fid=i['idx'],decision=verdict,note=note,file='analytical-data.zip',source=url('analytical-data.zip'),
            locator='Fig. 3 · blue '+str(n)+' · MapNumber, separate from MapIDNum',figure=url('mon.pdf')+'#page=9'))
        for key,field in MEASURES.items():
            val=str(i[field])
            match=(w[key]==val)or Decimal(w[key])==Decimal(val)
            readings.append(dict(id='S'+str(n)+'-'+key.replace('_','-'),sample='S'+str(n),lab=lab,job=w['job'],mine=w['mine'],
              medium='Raw coal',parameter=key,unit='ppm'if key.endswith('_ppm')else '%',workbook=w['key'],
              sheet=w['sheet'],cell=cols[key]+w['row'],original=w[key],column=field,gis=val,match='Yes'if match else 'No',
              fid=i['idx'],method='Commercial laboratory'if field.startswith('L2')else 'USGS laboratory',
              locator='ASTM methods · OFR pp. 5–6 · analytical-data.zip',source=url('analytical-data.zip')))
    assert not original
    return records,readings

# Short subject index to the archive. A report title is not field verification.
FUNDS={
7573:('Nuurst Khotgor · south · open pit study',7),
7577:('Khovd River · tungsten vein 4 · follow-up exploration in 2013',0),
7579:('Nuurst Khotgor · east wing · 2003–13 exploration',7),
7580:('Nuurst Khotgor · Indert · 2003–13 exploration',7),
7588:('Хөв булаг · Khuv Bulag · Delger, Govi-Altai · open pit lignite feasibility · Mandal-Altai group',97),
7592:('Baruun Noyon Uul 1 · coal feasibility revision',0),
7593:('Burentsogt · underground tungsten study',0),
7599:('Baruun Dalan · 2013–14 exploration · distinguish from Zuun Dalan',0),
7611:('Tevshiin Govi · brown coal · open pit study',35),
7613:('Sharyn Gol · Darkhan-Uul · open pit feasibility revision',21),
7624:('Dalan · coal washing plant feasibility · Dalanjargalan',0),
7628:('Tsaidam Nuur · northeast · 2014 exploration · licence 10126',28),
7634:('Khumultei and Bayanjargalan · brown coal study',27),
7648:('Baganuur · extraction and reserve movement 2009–14',23),
7651:('Ovoot Tolgoi · extraction and reserves 2008–14',0),
7652:('Ikh Myangan · Tarialan · 2013 exploration',0),
7656:('Tukhum · Ulaanchuluut · exploration starting in 2008',0),
7673:('Anas · Tumensogt · 1981–84 exploration and later reserve allocation',0),
7674:('Anas · Tumensogt · 2011 fluorspar extraction and reserve movement',0)}
def archive():
    pages=[page('tailan.pdf',n) for n in range(1,10)]
    starts=[len(' '.join(pages[:i])) for i in range(9)]
    s=' '.join(pages)
    hits=list(re.finditer(r'(?<!\S)(\d{1,3}) (7\d{3}) ',s))
    for i,m in enumerate(hits):
        num=int(m[2]);assert num==7570+i and int(m[1])==i+1
        end=hits[i+1].start()if i+1<len(hits)else len(s)
        part=s[m.start():end].strip()
        p=sum(x<=m.start()for x in starts);q=sum(x<len(part)+m.start()for x in starts)
        subject,key=FUNDS.get(num,('',0))
        terms={'нүүрс':'Coal','жонш':'Fluorspar','гянтболд':'Tungsten','зэс':'Copper','төмр':'Iron','элс':'Sand',
               'хайрг':'Gravel','шавр':'Clay','шавар':'Clay','алтны':'Gold','шохойн':'Lime','боржин':'Granite'}
        tags=' | '.join(dict.fromkeys(v for k,v in terms.items()if k in part.lower()))
        dates=re.findall(r'2015-\d\d-\d\d',part)
        licenses=' | '.join(dict.fromkeys(re.findall(r'\d+[AАХX]',part)))
        yield dict(id='F'+str(num),fund=num,serial=i+1,topic=subject,lead='M'+str(key)if key else '',
            keywords=tags,tokens=licenses,dates=' | '.join(dates),last_page=q,entry_sha256=sha(part.encode()),
            decision='Subject reviewed'if subject else 'Index only',
            note='Keyword and licence tokens are search aids. Check the original entry and request the report before assigning a mine.',
            **cite('tailan.pdf',p,'Geological Information Centre · 2015 additions · fund '+str(num)))

PORTAL={12:81,13:47,17:157,18:158,20:18,21:12,22:26,23:33,24:188,25:55,26:129,27:27,28:39,29:48,30:72}
AUDIT={
 13:'Mukhia, Dagana and iron ore agree. Mouri is a spelling lead.',
 17:'BFAL and captive Pakchina quartzite in both the lease and JICA visit. Chukha and Chhukha spelling.',
 18:'BFAL, Samtse and Tintale quartzite. Distinguish the Lampathey lease in the same locality. Titaley is a spelling lead.',
 19:'A direction from Phuentsholing does not select one of several quartzite mines.',
 20:'Keep the earlier quarry placement. The MAS stone label alone cannot verify Yearbook quartzite.',
 22:'Separate limestone and stone entries in the audit. The MAS stone quarry is insufficient for this limestone mine.',
 23:'Kangrezi limestone, Pemagatshel and Dungsum (Yearbook Dungsam). Bidung Ri alone cannot separate the pair.',
 24:'Marung Ri limestone, Pemagatshel and Dungsum (Yearbook Dungsam). Keep separate from Kangrezi.',
 25:'PCAL, Penden and limestone at Pugli agree with lease and field report. Titi is a different mine.',
 26:'Uttaray dolomite collection has no coordinates and does not establish Uttare limestone.',
 27:'NRDCL at Homdhar in Zhemgang. Homdar is a spelling match at quarry level. No surveyed centre or lease outline confirmed.',
 28:'Tading in the portal but coordinates in Dagana. Investigate B38 and B39 before placing.',
 29:'Ngangshing is a spelling lead only. Zero coordinates.',
 30:'Named but zero coordinates.',
 31:'Sadu Madu lease in the audit. No named MAS placement.'}
def facilities(portal):
    raw={r['facility']:r for r in tab('Yearbook')if r['code']=='BT'}
    leases={v['id']:v for v in tab('Druk-leases')}
    for v in tab('Druk-facilities'):
        k=v['facility'];r=raw[k];i=int(k[-2:])
        l=leases.get(v['lease'],{})
        b=portal[PORTAL[i]-1]if i in PORTAL else {}
        if k in PLACE:assert b['site']==r['site']==PLACE[k] and l['id']
        else:assert v['site']==r['site']
        yield dict(id=k,name=r['name'],district=r['division'],operator=r['operator'],commodity=r['commodity'],form=r['form'],
            portal=b.get('id',''),portal_name=b.get('name',''),portal_screen=b.get('decision',''),lease=v['lease'],
            audit_name=l.get('name',''),audit_place=l.get('locality',''),audit_district=l.get('district',''),audit=l.get('url',''),
            earlier_candidates=v['candidates'],site=r['site'],decision='Portal placement'if k in PLACE else 'Prior placement'if r['site'] else 'Unplaced',
            note=AUDIT.get(i,v['reason']),source=r['source'],locator=r['entry']+' · record '+r['record'])
def comparisons(portal,projects):
    refs={v['record']:v for v in tab('Druk-centres')if v['record']==v['site']}
    assert len(refs)==95
    def clean(name):return ''.join(re.findall('[a-z0-9]',name.lower()))
    controls={22:'BTM-24',23:'BTQ-45',32:'BTM-25',33:'BTM-15',38:'BTM-8',39:'BTM-8',43:'BTQ-46',44:'BTQ-47',47:'BTM-9',55:'BTM-4',157:'BTM-11',158:'BTM-23',188:'BTM-16'}
    for r in portal+projects:
        project='ordinal'not in r
        if not project and not r['district']:continue
        key=r['id']
        near=min(refs.values(),key=lambda s:metres(s,r))
        names=[k for k,v in refs.items()if clean(v['name'])==clean(r['name'])]
        candidate=('BTM-25'if key=='BTd43'else controls.get(r.get('ordinal')))or (names[0]if len(names)==1 else '')
        c=refs.get(candidate)
        alt=min((s for s in portal if s['site']),key=lambda s:metres(s,r))if project else None
        yield dict(id=key,name=r['name'],kind='USGS project'if project else 'Portal',site=r['site'],commodity=r['commodity'],
          district=regions(float(r['lon']),float(r['lat']))[0],lon=r['lon'],lat=r['lat'],
          nearest=near['record'],nearest_name=near['name'],nearest_m=round(metres(r,near),2),nearest_url=near['url'],
          exact_names=' | '.join(names),control=candidate,control_name=c['name']if c else '',control_m=round(metres(r,c),2)if c else '',
          control_url=c['url']if c else '',portal=alt['id']if alt else '',portal_m=round(metres(r,alt),2)if alt else '',
          decision='Gidaphug Top'if key in ('BTd43','B32')else 'District conflict'if key in ('B38','B39')else
            'Nearest differs from control'if c and c!=near else 'Same normalized name'if near['site']in names else 'Proximity only',
          note=('Dependent sources. The project cites MAS and JICA. Converging references at the mine level only.'if key in ('B32','BTd43')else
            'Commodity differs from nearest quarry. No link.'if key in ('BTd32','BTd48')else
            'Keep separate. A nearby centre or a matching name does not identify a particular face or lease.'),
          source=r['source'],locator=r['locator']if not project else r['layer']+' · '+r['oid'])
def visits():
    leases={r['id']:r for r in tab('Druk-leases')}
    for k,op,b in [('B195-06','Nortak Mines and Minerals','B32'),('B195-07','RSA','B22')]:
        r=leases[k]
        yield dict(id=k,name=r['name'],portal=b,period=r['start']+' – '+r['end'],kind='Audit lease',
           observation=op+' · '+r['area']+' acres · listed deposit '+r['deposit_million_MT']+' million MT.',
           note='Reported lease interval and deposit estimate. Check later status separately.',file='audit.pdf',pdf=r['pdf_page'],
           locator='2014 audit · Appendix B · serial '+r['serial'],passage_sha256=r['page_sha256'],source=r['url'])
    for id,b,k,f,n,loc,where,obs,note in [
      ('Day','B32','Visit date','jica',40,'Visit schedule','Gidaphug pair','25 October 2019. Team visited RSA and Nortak on the same day.','Two mines.'),
      ('Lower','B22','Operations','jica',41,'5-2-1 (1)','Gidaphug · RSA','RSA operates the older marble mine. The report dates establishment to 1988.','Keep the stone quarry B23 separate too.'),
      ('Top','B32','Site visit','jica',42,'5-2-1 (2)','Gidaphug Top · Nortak','About 3,300 m. The team observed preparation for mining.','The prose calls the planned material limestone under a marble heading. Retain both terms.'),
      ('Strip','B32','Photo','jica',43,'Fig. 5-4','Gidaphug Top','Caption describes stripping soil and weathered rock.','No output inferred.'),
      ('Ascent','B32','Parallel edition','jica2',42,'Gidaphug Top · travel description','Gidaphug Top','Japanese edition describes roughly another hour uphill by mountain road.','Same mission. Travel time does not give straight-line distance.'),
      ('Review','B32','Regional account','jica',147,'Gidaphug paragraph','Gidaphug Top','Regional text describes exploitation by Nortak. It assigns chip and powder production to RSA.','No dated start of production for Top established. Do not override the visit.'),
      ('BFAL','B157','Operation','jica',44,'5-2-2','Pakchina','A captive quartzite mine of Bhutan Ferro Alloys.','Supports mine identity. No footprint supplied here.'),
      ('PCAL','B55','Operation','jica',47,'Penden limestone paragraph','Penden','The mine description explicitly identifies limestone.','Separate from Titi and Pugli stone quarry.')]:
        yield dict(id=id,name=where,portal=b,period='2019 visit'if n<44 else '2021 report',kind=k,observation=obs,note=note,
            **cite(f+'.pdf',n,loc))

SOURCES={
 'mines.json':'Bhutan DGM · All Existing Mines · blank POST from Information.do · displayed fields only',
 'jica.pdf':'JICA Bhutan mining plan · English · January 2021',
 'jica2.pdf':'JICA · Japanese edition · same visit',
 'mon.pdf':'Trippi & Belkin · USGS OFR 2015–1144 · Table 1, figure 3 and pp. 5–6',
 'mon.html':'USGS publication and distribution links',
 'tailan.pdf':'Mongolia · 2015 accessions in the Geological Information Centre · fund 7570–7680',
 'ea.pdf':'2017 environmental audit report · PDF 20, Khuv Bulag',
 'mng.json':'geoBoundaries gbOpen · MNG-ADM2-93677404 · metadata',
 'pin.geojson':'National Statistical Office of Mongolia, OCHA ROAP via geoBoundaries · 2021 simplified ADM2 · CC BY 3.0 IGO',
 'xiang.pdf':'Su et al. 2026 · Minerals 16, 933 · 10.3390/min16090933 · CC BY 4.0',
 'x-s1.zip':'Su et al. · Supplementary File.xlsx · Sheet1 · CC BY 4.0',
 'ur.pdf':'Kuandykov et al. 2026 · Geosciences 16, 473 · 10.3390/geosciences16110473 · CC BY 4.0'}
for layer in ('coal-deposits','analytical-data','coal-areas-basins-provinces'):
    SOURCES[layer+'.zip']='USGS · OFR 2015–1144 GIS layer'
    SOURCES[layer+'-metadata.html']='USGS · processing lineage and datum'
def snapshots():
    import coal
    from inventory_inputs import INPUTS
    for f,note in SOURCES.items():
        path=D/f
        yield dict(file=f,path='paro60/'+f,accessed=(D/(f+'.time')).read_text().strip(),
            bytes=path.stat().st_size,sha256=digest(f),source=url(f),note=note)
    for f in ('audit.pdf','districts.json','dz.json'):
        r,=[v for v in tab('Druk-sources')if v['file']==f]
        yield dict(file=f,path='druk41/'+f,accessed='',bytes=r['bytes'],sha256=r['sha256'],source=r['url'],
            note='Bhutan · historical lease or district comparison · Druk register')
    for k in ('Druk-centres','Druk-leases','Druk-facilities','Qin-projects','Yearbook','Coal-samples',''):
        p=ROOT/('Vugg-'+k+'.csv')if k else Path(coal.ROOT+coal.MAIN)
        yield dict(file=p.name,path='../../'+p.name if k else p.as_posix(),accessed='',bytes=p.stat().st_size,
            sha256=sha(p.read_bytes()),source=p.name if k else INPUTS[p.as_posix()],note='Earlier register or original workbook')
NAMES='portal comparisons facilities visits deposits samples assays archive inclusions populations raman growth relations urals sources'.split()
def datasets():
    from kalba import stringify
    import paro_studies as s
    portal=list(bhutan())
    projects=[r for r in tab('Qin-projects')if r['iso']=='BT'and r['site']]
    deps=list(deposits())
    samp,measure=samples(deps)
    data=list(s.workbook())
    return {k:stringify(rows)for k,rows in dict(portal=portal,comparisons=comparisons(portal,projects),
      facilities=facilities(portal),visits=visits(),deposits=deps,samples=samp,assays=measure,archive=archive(),
      inclusions=data,populations=s.populations(data),raman=s.raman(),growth=s.growth(),relations=s.relations(),
      urals=s.urals(),sources=snapshots()).items()}
def compact(d):
    return {k:[{c:x for c,x in r.items()if x and not c.endswith('sha256')and c!='display_hash'}for r in rows]
        for k,rows in d.items()if k!='sources'}
def build(table):
    d=datasets()
    assert list(d)==NAMES
    for k,v in d.items():table('Vugg-Paro-'+k+'.csv',v)
    return compact(d)
