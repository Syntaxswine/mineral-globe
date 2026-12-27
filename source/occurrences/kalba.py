"""East Kazakhstan mine plans and a broader screening of the archived Turgai hearing pages."""
from pathlib import Path
from functools import lru_cache
from collections import Counter,defaultdict
import re,csv,json,hashlib,math
import sary,turgai as t
from turgai import GEOD,sha,pack,interior,geod,degrees
import shapely as sh
D=Path(__file__).resolve().parent/'steppe58'
ROOT=D.parents[2]
NAMES='sites notices outlines intersections workings development isotopes order histograms inclusions assays archive sources'.split()
PLACEMENTS={'KAZ0116':'KBA-1','KAZ0114':'KBA-24132','KAZ0193':'KBA-20765'}
def file(f):
    if f=='lefa.pdf':return D.parent/'steppe57'/f
    if f.endswith('.html')and f!='25749.html':return t.path(f)
    return D/f
def url(f):
    if f in ('z1.pdf','z2.pdf'):f='172289.rar'
    return Path(str(file(f))+'.url').read_text(encoding='utf8').strip()
@lru_cache(None)
def digest(f):return sha(file(f).read_bytes())
@lru_cache(None)
def page(f,n):
    import pypdfium2 as pdf
    with pdf.PdfDocument(file(f))as doc:
        p=doc[n-1];tp=p.get_textpage()
        s=' '.join(tp.get_text_bounded().split())
        tp.close();p.close()
    return s
def cite(f,n,locator):
    return dict(file=f,pdf=n,locator=locator,passage_sha256=sha(page(f,n).encode()),source=url(f)+('#page='+str(n)if not f.startswith('z')else ''))
def note(k,locator):
    f=str(k)+'.html'
    return dict(file=f,pdf='',locator=locator,passage_sha256=sha(t.raw(k).encode()),source=url(f))
def tab(name):
    with (ROOT/('Vugg-'+name+'.csv')).open(encoding='utf-8-sig',newline='')as fp:return list(csv.DictReader(fp))
def stringify(rows):
    return [{k:str(x)for k,x in r.items()}for r in rows]
# Coordinates transcribed in vertex order. Preserve the displayed DMS precision as text.
OLD='lefa.pdf'
STUDIES={
 1:('Suzdal','Суздальское',25749,5.9,'219351.pdf',73,'Table 1 · existing allotment. Nearby prose says Table 2.',
 '50 01 31.8 79 43 28.2|50 02 39.1 79 44 35.9|50 03 17.3 79 45 44.6|50 02 39.5 79 46 41.5|50 01 11.6 79 43 57.7',
 67,'Table 1.1 · p. 211',
 '50 01 31.8 79 43 28.2|50 02 39.1 79 44 35.9|50 03 17.3 79 45 44.6|50 02 39.5 79 46 41.5|50 01 11.6 79 43 57.7',
 'All five vertices recur. The name, operator FIK Alel and gold agree with KAZ0116. No portal inferred.'),
 2:('Zherek','Жерек',20745,1.52,'z2.pdf',7,'172289.rar · mining plan 2025–28 · Table 2.1. Compare impact report p. 11 Table 1.',
 '50 09 55.4 80 00 49.3|50 09 58.0 80 00 41.0|50 10 14.0 80 00 55.0|50 10 12.0 80 01 01.0|50 10 27.0 80 01 11.0|50 09 47.2 80 02 16.0|50 09 44.0 80 02 22.0|50 09 29.0 80 02 10.0|50 09 31.3 80 02 03.5',
 101,'Table 2.1 · p. 245',
 '50 09 55.4 80 00 49.3|50 10 27 80 01 11|50 09 47.2 80 02 16|50 09 31.3 80 02 03.5',
 'All four older corners recur in a larger nine-corner outline. No inference of an increase in pit size.'),
 3:('Balazhal','Балажал',33028,0.520161,'284359.pdf',9,'Table 3 · mining allotment. Heading also says 52,000 m².',
 '49 0 58.4 82 15 0.4|49 0 46.8 82 15 27.8|49 0 27.85 82 14 54.82|49 0 41.68 82 14 32.63',
 126,'Table 3.1 · p. 270 · read image for point 4 longitude',
 '49 00 36 82 14 40.8|49 00 58.4 82 15 00.4|49 00 46.8 82 15 27.8|49 00 27.5 82 15 00.9',
 'Two corners recur. 0.520161 km² equals 520,161 m². The printed alternative of 52,000 m² is inconsistent.'),
 4:('Southern Ashaly','Южные Ашалы',25865,2.461,'219260.pdf',9,'Subsoil boundary · p. 9, deposit centre · p. 10',
 '48 58 25.3 82 05 33.8|48 58 24.4 82 07 2.3|48 57 46.31 82 07 1.51|48 57 37.37 82 05 57.9|48 57 37.6 82 05 32.8',
 0,'','','The source gives a deposit centre. Borehole 263 and the photographed inclusions have no adopted coordinates here.')}
# The value is a source-specific plan name, a material and any reason to hold it off the map.
DECISIONS="""16918|Uzynzhal|Polymetallic ore|
17230|Maralikhinskoye|Gold|Compare the revised project outline in notice 36749.
17307|Kyzyltu|Molybdenum, copper|
17503|Strezhanskoye|Polymetallic ore|The coordinate introduction refers to the impact area.
17630|Benkala|Copper|
17656|Pervomayskoye|Diorite, granite|Compare KTG-31573 before adding another quarry.
18384|West Borly|Manganese|Several projects in one filing. Last table names West Borly. See the competing Borly rings.
18443|Karabulak|Gold|
18806|Kok-Dzhon · Kesiktobe · Atkum|Phosphate rock|
19736|North Samombet|Copper|
20738|Koksu|Phosphate rock|Eight corners agree with Table 1.1. Their area disagrees with 5,909 ha. Check the plan before locating KAZ0198.
20745|Zherek|Gold|Represented by KBA-2 using the mining plan.
20759|Kokzhon · Kistas|Phosphate rock|
20765|Aksai|Phosphate rock|
21666|Chekmar|Unspecified ore|
22871|Kepcham|Molybdenum, copper|
23063|Sadchikovskoye|Sand|Compare KTG-21873, already mapped.
23412|Sholaktau · Molodezhnaya mine|Phosphate rock|The heading combines site and impact geography. Verify against the mine plan before linking KAZ0192.
23651|Stepok|Gold|
23778|Sarbai|Iron|Two first-corner versions. Already represented by KTG-2.
23928|Chilisai|Phosphate rock|
24091|East Borly|Manganese|Competing East Borly ring. KAZ0067 describes copper.
24097|Zhosabay|Gold, polymetallic ore|
24132|Bakyrchik|Gold|
24373|Tellur|Gold|
25614|East Borly|Manganese|Compare 24091. No choice between the two shapes.
26054|Sholkyzyl|Gold|
26597|Shubartobe|Manganese|Two different extents for Shubartobe. Check the specific land use.
26603|Shubartobe|Manganese|Compare 26597. No choice between these shapes.
27117|Dalabay|Gold|
27453|Akbeit|Gold|
28372|Tuyuk|Lead, barite|
29002|Kyzylkiya|Copper|
29320|Sherubay-Nura · field 9-bis|Coal|
29899|Belsu|Gold|The text calls a list of points the centre. Check the project plan.
30346|Kok-Dzhon · Kesiktobe|Phosphate rock|Check the Atkum sub-block before counting another working.
31179|Kaskabulak|Gold|
31421|Suvenir|Gold|
31778|Sarytas|Gold|
31949|Bukhtarminskoye · south|Iron|
32446|East Besshoky|Copper|
32773|Tuz|Gold|
32794|Sarybas|Gold|
32837|Senym|Gold|
33211|Yesymzhal|Manganese|
33354|Batystau|Polymetallic ore|Combined site and impact heading.
34086|Tasoba|Manganese|
34656|North Leonidovskoye|Gold|Compare KTG-32331, already mapped.
34767|Mariinskoye|Sand|Compare KTG-33175, already mapped.
34833|Sherubay-Nura · field 6/7|Coal|Industrial site. Locate the working separately.
35431|Zagadka|Gold|
35517|Taunsor 25 · body 2|Bauxite|Multiple project areas. KTG-29099 represents this body.
35576|Drozhilovskoye|Gold|Compare KTG-33363, already mapped.
36071|Aksoran|Lead|
36240|Mamontovskoye|Gold|
36518|Aurtash|Celestine, barite|Combined site and impact heading.
36749|Maralikhinskoye|Gold|Compare 17230 and obtain the amendment plan.
36885|Zhezdy|Manganese|
37184|Aidarly|Copper|Stated 39,166.8 ha differs from the extracted polygon. Verify completeness.
38461|Sarybulak|Copper|The heading describes an impact area."""
CHOICES={int(i):(name,metal,hold) for i,name,metal,hold in (s.split('|')for s in DECISIONS.splitlines())}

def parse(s):return [(z.split()[:3],z.split()[3:])for z in s.split('|')]
def sqm(g):return abs(GEOD.geometry_area_perimeter(g)[0])
def centre(k):
    return degrees(parse({4:'48 57 48 82 06 17',24373:'51 50 12 71 48 46'}[k]))[0]

def rings():
    result={};rejected=Counter()
    country=sh.union_all(sh.from_wkb(sary.io.raw.read(sary.D/'adm.geojson')[2]))
    groups=defaultdict(list)
    for entry in tab('Turgai-plans'):
        if not entry['detail_file']or entry['sites']:continue
        k=int(entry['hearing'])
        assert digest(entry['detail_file'])==entry['detail_sha256']
        pairs,section,index=t.parse(k)
        try:points=degrees(pairs)
        except ValueError:
            rejected['invalid DMS']+=1
            continue
        if not t.test(points)or not all(45<x<89 and 40<y<56 for x,y in points):
            rejected['no candidate']+=1
            continue
        groups[sh.normalize(sh.Polygon(points)).wkt].append((k,pairs,index,entry))
    assert set(CHOICES)=={g[0][0]for g in groups.values()}
    sites=[];notices=[];outline=[]
    def save(k,hr,label,metal,why,source,dms,hold='',stated='',old=False):
        v=degrees(dms)
        g=sh.Polygon(v)
        assert g.is_valid and g.area>0
        key=('O'if old else 'B')+str(k)
        result[key]=g
        pt=centre(k)if k in (4,24373)else interior(v)
        assert g.contains(sh.Point(pt)),k
        site=''if hold or old else 'KBA-'+str(k)
        if site:
            assert country.contains(g),k
        total=round(sqm(g),2)
        item=dict(id=key,name=label,material=metal,hearing=hr,site=site,
                  decision='Historical' if old else 'Held' if hold else 'Mapped',vertices=len(dms),
                  geometry=sh.to_geojson(g),dms=pack(dms),sqm=total,reported_km2=stated,
                  datum='WGS84'if k in (28372,26054)else 'Datum unconfirmed · displayed as WGS84',
                  note=hold or why,**source)
        outline.append(item)
        if site:
            sites.append(dict(id=site,outline=key,name=label,commodity=metal,
              kind='Deposit centre'if k in (4,24373)else 'Allotment label'if k in STUDIES else 'Project area',
              lon=pt[0],lat=pt[1],facility=next((i for i,s in PLACEMENTS.items()if s==site),''),
              hearing=hr,note=why,**source))
    for k,(label,local,hr,area,f,n,title,s,p,early,o,info)in STUDIES.items():
        save(k,hr,label,'Gold',info,cite(f,n,title),parse(s),stated=area)
        if p:save(k,'',label,'Gold','Wardell Armstrong · 2011 licence. No mine marker generated from this edition.',cite(OLD,p,early),parse(o),old=True)
    assert digest('219260.pdf')==digest('238717.pdf')
    assert centre(4)==t.degrees([(('48','57','48'),('82','06','17'))])[0] and '48057/48//'in page('219260.pdf',10)
    assert digest('220627.pdf')==digest('220644.pdf')
    assert t.degrees(t.dms_text(page('220644.pdf',14)))[0]==centre(24373)
    assert t.degrees(t.dms_text(page('208090.pdf',13))[:4])==degrees(t.parse(23651)[0])
    for k,f in [(20738,'170127.pdf'),(20765,'169957.pdf')]:
        assert t.degrees(t.dms_text(page(f,9)))==degrees(t.parse(k)[0])
    assert degrees(parse(STUDIES[2][7]))==degrees(t.parse(20745)[0])
    for name,g in groups.items():
        k,pairs,index,first=g[0]
        label,metal,hold=CHOICES[k]
        msg={24132:'Bakyrchik Mining Enterprise. Compare attachment 205417 and USGS KAZ0114.',
            20765:'GPK Kazphosphate. Compare Table 1.1 in 169957 and KAZ0193.',
            23651:'Table 1.2 in 208090 gives these four corners for Stepok. Four Tellur notices repeat them in error or with broader scope.',
            24373:'Centre from Tellur plan p. 14 lies in this outline, outside the Stepok block.',
            31949:'South block only. See the separate north block in the same notice.',
            23928:'Temir-Service files this plan. The operator in KAZ0199 is different. No facility link.'}.get(k,'')
        ref=note(k,f'Notice {k} · last coordinate section · character {index+1}')
        if k==24373:ref=cite('220644.pdf',14,'Tellur deposit centre · p. 14 · boundary in notice 24373')
        save(k,k,label,metal,msg or 'Reference inside a proposed project boundary. Extraction status unverified.',ref,pairs,hold,
             stated={23651:5.518,20738:59.09,37184:391.668,20745:1.52}.get(k,''))
        if k==31949:
            north=t.raw(k).split('Координаты территории северного участка:')[1].split('Координаты территории южного участка:')[0]
            v=t.dms_text(north)
            assert len(v)==4
            save('31949N',k,'Bukhtarminskoye · north','Iron','Separate north project block in the same filing.',
                 note(k,'Notice 31949 · Координаты территории северного участка'),v)
        for i,x,at,e in g:
            switch=k==23651 and 'Теллур'in e['title']
            if switch:assert i in (25569,25571,28024,28029)
            notices.append(dict(id=str(i),outline='B'+str(k),project='Tellur'if switch else label,
                decision='Name conflict'if switch else 'Held'if hold else 'Reference'if i==k else 'Repeated outline',
                title=e['title'],registration=e['registration'],published=e['published'],hearing_date=e['hearing_date'],
                offset=at,dms=pack(x),note='The title names Tellur. Its coordinates match Stepok exactly. Compare B24373.'if switch else hold,
                **note(i,'Notice '+str(i)+' · normalized text at character '+str(at+1))))
    assert len(sites)==40 and len(notices)==120 and len(outline)==68
    return sites,notices,outline,result
def register(put,links,table):
    sites,notices,outlines,_=rings()
    for r in sites:
        key=r['id']
        f='172289.rar' if r['file']=='z2.pdf'else r['file']
        p=file(f).relative_to(D.parent).as_posix()
        links[p]=url(f)
        put(key,'KBA',r['lon'],r['lat'],'Kazakhstan','',r['name'],r['kind'],r['commodity'],'',
            'Kazakhstan · Kalba and national mining plans',r['source'],r['name'],file=p,locator=r['locator'],
            position='Approximate plan reference. '+r['note'])
import struct,zlib,subprocess
def rar_members(data):
    assert data[:7]==b'Rar!\x1a\x07\x00'
    i=7
    entries=[]
    renamed=bytearray(data)
    while i<len(data):
        crc,kind,flags,size=struct.unpack_from('<HBHH',data,i)
        assert size>=7 and zlib.crc32(data[i+2:i+size])&65535==crc
        packed=struct.unpack_from('<I',data,i+7)[0] if flags&32768 else 0
        if kind==0x74:
            assert not flags&0x105
            length=struct.unpack_from('<H',data,i+26)[0]
            name=data[i+32:i+32+length].split(b'\x00')[0].decode('cp866')
            ascii_key=(str(len(entries)+1)+'_'*(length-5)+'.pdf').encode()
            assert len(ascii_key)==length and name.endswith('.pdf')
            renamed[i+32:i+32+length]=ascii_key
            struct.pack_into('<H',renamed,i+3,flags&~0x200)
            struct.pack_into('<H',renamed,i,zlib.crc32(renamed[i+2:i+size])&65535)
            entries.append((name,ascii_key.decode(),struct.unpack_from('<I',data,i+11)[0],struct.unpack_from('<I',data,i+16)[0]))
        i+=size+packed
    import tempfile
    with tempfile.TemporaryDirectory()as tmp:
     f=Path(tmp)/'plain-names.rar'
     f.write_bytes(renamed)
     for name,key,n,crc in entries:
        result=subprocess.run(['tar','-xOf',str(f),key],stdout=subprocess.PIPE,check=True).stdout
        assert len(result)==n and zlib.crc32(result)==crc and result.startswith(b'%PDF')
        yield name,result

def intersections(outlines):
    from pyproj import Transformer
    import pyogrio
    import numpy as np
    tr=Transformer.from_crs(4326,6933,always_xy=True)
    projected={k:sh.transform(g,tr.transform,interleaved=False)for k,g in outlines.items()}
    bounds=tuple(sh.total_bounds(list(projected.values())))
    meta,_,wkb,(codes,)=pyogrio.raw.read('tmp/footprints.shp',columns=['OBJECTID'],bbox=bounds)
    ground=sh.from_wkb(wkb)
    keep=sh.is_valid(ground)&(sh.area(ground)>=100)
    ground,codes=ground[keep],codes[keep]
    for k,g in projected.items():
        hits=[]
        for j in np.flatnonzero(sh.intersects(ground,g)):
            area=ground[j].intersection(g).area
            if area:hits.append((int(codes[j]),area))
        new='B'+k[1:]
        earlier=k.startswith('O')
        shared=len(set(g.exterior.coords)&set(projected[new].exterior.coords))if earlier else ''
        overlap=g.intersection(projected[new]).area if earlier else ''
        yield dict(id=k,area_m2=round(g.area,2),compared_to=new if earlier else '',same_corners=shared,
          overlap_m2=round(overlap,2)if earlier else '',old_percent=round(100*overlap/g.area,4)if earlier else '',
          count=len(hits),footprints=pack(['TW-'+str(i)for i,a in sorted(hits)]),
          areas_m2=pack([round(a,2)for i,a in sorted(hits)]),note='Tang & Werner v2 · EPSG:6933 · positive intersection area. Overlap alone cannot identify a working, its product or its dates.')
def snapshots(notices):
    from xml.etree import ElementTree
    from zipfile import ZipFile
    with ZipFile(file('205417.docx'))as z:
        tex=' '.join(' '.join(ElementTree.fromstring(z.read('word/document.xml')).itertext()).split())
        assert degrees(t.dms_text(tex))==degrees(t.parse(24132)[0])
    docs={'lefa.pdf':'Wardell Armstrong · Nord Gold CPR · January 2011 · Kazakhstan section',
       'naumov.pdf':'Kovalev et al. 2014 · Geology and Geophysics 55(10), 1478–1494 · Russian edition',
       'ashaly.pdf':'Greku et al. 2025 · Ores and Metals 1, 57–82 · doi:10.47765/0869-5997-2025-10004'}
    parents={'219351.pdf':25749,'172289.rar':20745,'284359.pdf':33028,'219260.pdf':25865,'238717.pdf':27899,
      '205417.docx':24132,'169957.pdf':20765,'170127.pdf':20738,'208090.pdf':23651,'220644.pdf':25569,'220627.pdf':25571}
    for f,i in parents.items():
        assert 'LoadFile/'+f.split('.')[0]in file(str(i)+'.html').read_text(encoding='utf8')
        docs[f]='Hearing '+str(i)+' · attachment'
    for i in sorted(set(parents.values())|{int(r['id'])for r in notices}):
        docs[str(i)+'.html']='Kazakhstan environmental hearings · detail '+str(i)
    for i,(name,body)in enumerate(rar_members(file('172289.rar').read_bytes()),1):
        key=f'z{i}.pdf'
        assert file(key).read_bytes()==body
        docs[key]='Member of 172289.rar · '+name
    for f,desc in docs.items():
        path=file(f)
        time='172289.rar'if f.startswith('z')else f
        yield dict(file=f,path=path.relative_to(D.parent).as_posix(),
         accessed=Path(str(file(time))+'.time').read_text().strip(),bytes=path.stat().st_size,
         sha256=digest(f),source=url(f),note=desc)
    for fname in ['Vugg-Turgai-plans.csv','Vugg-footprint-sources.csv']:
        p=ROOT/fname
        yield dict(file=fname,path='../../'+fname,accessed='',bytes=p.stat().st_size,sha256=sha(p.read_bytes()),
           source=fname,note='Local register · see individual source links')
def datasets():
    import kalba_studies as s
    sites,notices,outlines,result=rings()
    return {k:stringify(r)for k,r in dict(sites=sites,notices=notices,outlines=outlines,
            intersections=intersections(result),workings=s.workings(),development=s.development(),isotopes=s.isotopes(),
            order=s.order(),histograms=s.histograms(),inclusions=s.inclusions(),assays=s.assays(),
            archive=s.archive(),sources=snapshots(notices)).items()}
def compact(d):
    return {k:[{c:x for c,x in r.items()if x and c!='passage_sha256'}for r in rows]for k,rows in d.items()if k!='sources'}
def build(table):
    d=datasets()
    assert list(d)==NAMES
    for k in NAMES:table('Vugg-Kalba-'+k+'.csv',d[k])
    return compact(d)
