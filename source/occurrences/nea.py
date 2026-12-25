"""Review the Northeast Asia survey, Lu et al. and a frozen GeoNames gap screen.
Rows are provider observations. No cross-inventory deduplication or reserve sums.
"""
import csv
import hashlib
import json
import re
import subprocess
import zipfile
from collections import Counter
from pathlib import Path
from xml.etree import ElementTree as ET

import pyogrio
import shapely as sh
import xlrd
from inventory_inputs import INPUTS

ROOT='literature/nea/'
CODES='AS AD AI AQ AW BH BJ BM BQ BV IO BN KY CC KM CK DM GQ FK FO TF GM GI GD GU GW HM VA KW LI MO MV MQ MC MS NU NF PW PN BL SH KN LC MF PM VC WS SM ST SG SX GS TK TO TC TV UM WF AX'.split()
FOLLOWUP='CX CW HK LB MT MU PS QA SJ TL TT VG VI XK'.split()
LOOK=re.compile(r'\b(?:production|produce[ds]?|producing|yielded|work(?:ed|ings)|mine[ds]?|mining|recover(?:ed|y)|extract(?:ed|ion)|quarr(?:y|ies)|exploited|output|excavated|operat(?:ed|ing)|dredged|adits?|shafts?)\b',re.I)
# Manual exclusions from the lexical screen. References to a nearby working,
# an ore district, exploration, a test or production + reserves alone do not suffice.
SKIP=set(map(int,'20 99 107 113 114 116 125 126 162 169 174 225 233 246 265 267 271 276 282 293 297 302 308 316 318 345 352 353 362 373 375 391 411 540 541 582 759 770 860 907 950 953 965 972 976 1206 1237 1249 1259 1264 1386 1447 1629'.split()))
COUNTRIES={'China':'CN','Russia':'RU','Japan':'JP','Mongolia':'MN','Korea':'KR'}
SYMBOLS=dict(p.split('=') for p in (
    'Au=Gold Ag=Silver Cu=Copper Pb=Lead Zn=Zinc Mo=Molybdenum Sn=Tin W=Tungsten Bi=Bismuth '
    'Sb=Antimony S=Sulfur F=Fluorine Fe=Iron Ni=Nickel Hg=Mercury As=Arsenic Be=Beryllium '
    'Cr=Chromium Mn=Manganese Ta=Tantalum Li=Lithium Pt=Platinum Ti=Titanium Ba=Barium '
    'CaF2=Fluorite NaCl=Halite SnO2=Tin-oxide PGE=Platinum-group-elements').split())

def source(f):
    return INPUTS[ROOT+f]

def sha(b):
    return hashlib.sha256(b).hexdigest()

def norm(s):
    return ' '.join(str(s).split())

def documents(name):
    path=ROOT+name
    return subprocess.check_output(['pdftotext','-layout','-enc','UTF-8',path,'-']).decode().split('\f')

def countries():
    meta,_,wkb,attr=pyogrio.raw.read('/vsizip/'+Path('ne-units.zip').resolve().as_posix(),columns=['ISO_A2_EH'])
    assert meta['crs']=='EPSG:4326'
    keys=set(COUNTRIES.values())|set('AD BJ LI GI PW GU UM VC SG TV HK LB MT QA XK SJ TT TL MU'.split())
    result={k:sh.union_all(sh.make_valid(sh.from_wkb(wkb[attr[0]==k]))) for k in keys}
    for g in result.values():sh.prepare(g)
    return result

def wunu():
    """Read physical cells, not the repeated values of merged grid columns."""
    for i,f in [(1,'wu1.docx'),(2,'wu2.xls')]:
        info=json.loads(Path(ROOT+f'wu{i}.json').read_bytes())
        obj,=info['files']
        content=Path(ROOT+f).read_bytes()
        assert info['doi']=='10.3389/feart.2023.1121856.s00'+str(i+2)
        assert obj['download_url']==source(f) and obj['size']==len(content)
        assert hashlib.md5(content).hexdigest()==obj['computed_md5']
    assert 'melt inclusions' in xlrd.open_workbook(ROOT+'wu2.xls').sheet_by_index(0).cell_value(3,0)
    with zipfile.ZipFile(ROOT+'wu1.docx') as z:
        xml=z.read('word/document.xml')
    tag='{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
    rows=ET.fromstring(xml).findall('.//'+tag+'tr')
    def read(tr):
        cells=tr.findall(tag+'tc')
        spans=[int(s.get(tag+'val')) if (s:=t.find('.//'+tag+'gridSpan')) is not None else 1 for t in cells]
        return spans,[norm(''.join(t.text or '' for t in c.iter(tag+'t'))) for c in cells]
    assert len(rows)==225 and read(rows[1])[0]==[1,1,1,1,1,2,1,1]
    assert 'Salinity' in read(rows[1])[1][6] and not any(read(rows[222])[1])
    assert 'clathrate' in read(rows[-1])[1][0]
    fp=sha(Path(ROOT+'wu1.docx').read_bytes())
    records=[]
    seen={}
    for i,tr in enumerate(rows[2:222],3):
        spans,values=read(tr)
        assert spans==[1,1,1,1,1,1,2,1]
        sample,stage,phase,size,ice,other,salt,th=values
        assert phase in 'CLVS' and bool(ice)==(phase in 'LV') and bool(other)==(phase in 'CS')
        assert 0<float(size) and 0<float(salt)<100 and float(th)>0
        signature=tuple(values)
        records.append(dict(site='NEA-979',table_row=i,sample=sample,stage=stage,host='Quartz',type=phase,
            size_um=size,Tm_ice_C=ice,Tm_s_or_clathrate_C=other,wt_pct_NaCl_eq=salt,Th_C=th,
            first_identical_row=seen.get(signature,''),timing='Not assigned per inclusion',
            method='Microthermometry · THMS600',doi='10.3389/feart.2023.1121856',supplement='10.3389/feart.2023.1121856.s003',
            url=source('wu1.docx'),file_sha256=fp,cells_sha256=sha('\t'.join(values).encode())))
        seen.setdefault(signature,i)
    return records

def studies():
    out=[]
    def add(key,site,material,claim,limit,file,loc,page=0):
        out.append(dict(key=key,site=site,material=material,evidence=claim,limit=limit,locator=loc,
                        url=source(file)+(f'#page={page}' if page else ''),sha256=sha(Path(ROOT+file).read_bytes())))
    for n,site,loc in [(962,'KUK-1','Bukukinskoye'),(960,'KUK-2','Belukhinskoye')]:
        add('growth-'+str(n),site,'Quartz–wolframite → sulfide aggregates',
            'The compilation describes sulfide aggregates superimposed on earlier quartz–wolframite mineralization.',
            'Deposit scale. No individual sulfide order, specimen or pit linkage.',
            'lode_deposits.txt',f'OF 03-220 · {loc} · line {n}, field 15')
    for page,author,title,qual in [
        (2,'Barabanov 1961','Eastern Transbaikal wolframite mineralogy · vol. 1, 360 pp.','Regional lead.'),
        (7,'Doktorovich-Grebnitsky 1921','Kukulbey tungsten deposits · Geological Committee, no. 38.','The deposit entry spells the name Doctorovich.'),
        (8,'Druzhinin 1968','Structural controls on tungsten and molybdenum deposits.','Two same-year listings on this page. Edition unresolved.'),
        (10,'Gaivoronsky 1995','Bukukinsky deposit · Ore Deposits of Transbaikalia, vol. 1, book 1, pp. 146–148.','Seek the original map and any pit numbers.'),
        (22,'Levitsky 1964','Geology of Transbaikalia ore deposits · Nauka, 335 pp.','Regional lead.'),
        (37,'Skursky 1996','Mineral wealth of Transbaikalia · Chita, 692 pp.','Regional lead.')]:
        add('bib-'+str(page),'KUK-1',author,title,qual+' Bibliography only.','lode_references.pdf',f'Lode bibliography · PDF {page}',page)
    for key,material,text,limit,loc in [
        ('I-II','I → II · molybdenum veins','Early biotite-bearing quartz gives way to quartz with K-feldspar and molybdenite.',
         'An interpreted sequence of vein assemblages. No order assigned within a vein.','§3 · Fig. 4A–D'),
        ('II-III','II → III · copper veins','Later quartz with sericite, chalcopyrite and pyrite follows the Mo assemblages.',
         'Crosscutting, alteration and mineralization inform the authors’ sequence.','§3 · Fig. 4B–F'),
        ('gas','Raman · CO₂','The authors report CO₂ only in inclusions from early molybdenite-bearing quartz veins.',
         'Fig. 6B labels a late Mo C-type inclusion. Table 1 contains C rows only in early Mo. The figure cannot be matched to a row.','Results · Figs. 6 and 8'),
        ('solid','Raman · hematite','A red daughter mineral in inclusions from Cu and Mo veins is identified as hematite.',
         'A daughter solid cannot supply a dissolved iron concentration.','Results · Fig. 8C')]:
        add(key,'NEA-979',material,text,limit,'wunu.xml',loc)
    add('operation','NEA-979','Open pit · 2019 disclosure','The filing reports open-pit operation. Its licence table lists copper and molybdenum.',
        'PDF 158 gives permit C1000002008093210000700. Scale in the disclosure is capacity. No production series inferred.',
        'wucn.pdf','Company filing · PDF 237, also PDF 158',237)
    add('angaur','GAZ-7671035','Angaur · phosphate pits','USGS records ponds from early mining and mentions the end of mining in 1955.',
        'Island-level context. The GeoNames label ends in 1954. No individual pit identification.',
        'palau83.pdf','Water resources of Palau · pp. 85, 87',101)
    texts=Path(ROOT+'lode_deposits.txt').read_bytes().split(b'\r\r\n')
    def survey_note(i,title,claim,limit,anchor,site=True):
        fields=texts[i-1].decode('cp1252').split('\t')
        assert anchor in fields[14]
        add('line-'+str(i),'NEA-'+str(i) if site else '',title,claim,limit,'lode_deposits.txt',
            f'OF 03-220 · {norm(fields[3])} · line {i}, field 15')
    survey_note(1282,'Gold I → gold II','Fineness increases from 636 to 800–950 in the later generation.',
        'Compilation citing Moiseenko 1965 and Eirish 1972. No inclusion tied to a gold generation.','early gold is 636 fine')
    survey_note(1024,'Breccia replacement','Chlorite replaces breccia high in the system. At 700–800 m the replacement is quartz–muscovite–topaz greisen.',
        'These are two relations to the breccia. Depth alone gives no relative order between the alteration assemblages.','replaced by chlorite')
    survey_note(979,'Earlier survey · Weishi 1994','Deposit fluids reported as 51 wt% NaCl, density 1.12 g/cm³.',
        'No sample or phase key. NaCl and NaCl equivalent are not assumed interchangeable.','51 wt% NaCl')
    for i,host,span,term in [(290,'Unspecified','200–350','temperature'),(316,'Unspecified','220–400','Th'),
        (336,'Quartz','250–370','Th'),(465,'Fluorite','310–330','Th'),(470,'Beryl','240–308','Th'),
        (491,'Quartz','310–330','Th'),(545,'Unspecified','1480C to 3560C','verbatim'),
        (549,'Quartz','138-2320 C','verbatim'),(803,'Quartz','240–350','Th'),(1424,'Unspecified','80–220','Th')]:
        unresolved=term=='verbatim'
        survey_note(i,host+' · inclusion host' if host!='Unspecified' else 'Inclusion host unspecified',
            'Ambiguous temperature text · '+span if unresolved else 'Fluid inclusion '+term+' · '+span+' °C.',
            'Possible lost degree signs. No numeric conversion.' if unresolved else
            'Compilation only. No individual trapping time or chemistry assigned. Check the original references.',
            'inclusion',i in (470,1424))
    return out

def dms(value,decimal):
    parts=re.findall(r'\d+(?:\.\d+)?',value)
    return abs(sum(float(a)/60**j for j,a in enumerate(parts))-float(decimal))<1e-5

def norm_goods(raw):
    return ', '.join(SYMBOLS.get(t,t).replace('-',' ') if t in SYMBOLS else t for t in re.split(r'[, ]+',raw) if t)

def survey(put,table,land):
    decisions=[]
    attached=[]
    for f in ['lode_references','placer_references','introduction']:
        path=ROOT+f+'.pdf'
        assert hashlib.md5(Path(path).read_bytes()).hexdigest()==Path(path+'.md5').read_text().strip()
    for placer,stem in enumerate(['lode_deposits','placer_districts']):
        file=stem+'.txt'
        text=Path(ROOT+file).read_bytes()
        rows=text.split(b'\r\r\n')
        assert rows.pop()==b''
        workbook=xlrd.open_workbook(ROOT+stem+'.xls')
        sheet=workbook.sheet_by_index(0)
        assert len(rows)==sheet.nrows-1==[1674,91][placer]
        for i,line in enumerate(rows,1):
            r=line.decode('cp1252').split('\t')
            assert len(r)==sheet.ncols
            excel=sheet.row_values(i)
            # Verify identity, both coordinate formats, both commodity fields,
            # model, size and country independently of the truncated narratives.
            for k in [*range(12),len(r)-1]:
                if k in (5-placer,7-placer):
                    assert abs(float(r[k])-float(excel[k]))<1e-8
                else:assert norm(r[k])==norm(excel[k]),(stem,i,k)
            name=norm(r[9 if placer else 3])
            major,minor=map(norm,r[8-placer:10-placer])
            lat,y,lon,x=r[4-placer:8-placer]
            x,y=map(float,(x,y))
            country=norm(r[-1])
            iso=COUNTRIES[country]
            target=norm(r[10])
            coord=dms(lat,y) and dms(lon,x)
            summary=norm(r[-3])
            textcols=r[12:-2]
            hit=next(((j,m) for j,col in enumerate(textcols,13) if (m:=LOOK.search(col))),None)
            entry=('P' if placer else 'L')+str(i)
            number=i+10000*placer
            why='No working evidence selected'
            keep=False
            if hit:
                keep=True
                why='Reported district workings' if placer else 'Reported mining'
                if i in ([8,9,49,79] if placer else SKIP):
                    keep=False
                    why='Mining term insufficient or refers to another target'
                    if placer and i==49:why='Zero production'
                    if not placer and i in (225,1259,1264):why='Explicitly unmined'
                    if not placer and i in (540,541,770):why='Combined production and reserves'
                    if not placer and i==582:why='Leach method test'
                elif not placer and i in (13,150,567):why='Mine described · output unconfirmed'
                elif not placer and i in (902,1521,1643,1647):why='Underground workings · extraction unconfirmed'
                if keep and not coord:keep=False;why='DMS and decimal conflict'
                if keep and not sh.contains_xy(land[iso],x,y):keep=False;why='Outside mapped interior'
            if not placer and i in (960,962):
                why='Existing Kukulbey study · comparison only'
                assert 'superimposed' in summary
            if not placer and i==979:
                assert coord and sh.contains_xy(land['CN'],x,y)
                why='2019 disclosure · open pit'
                keep=True
            site='NEA-'+str(number) if keep else ''
            j,match=hit or ('',None)
            note=''
            if placer and i in (65,66,68,69,70):note='Parts share district figures. Never sum repeated output.'
            if placer and i in (56,63):note='Huma and Mohe repeat a tonnage and interval. Independence unresolved.'
            if not placer and i==150:note='Owner-reported 1950–52 concentrate production is explicitly unconfirmed. The survey describes an adit.'
            if not placer and i in (902,1521,1643,1647):note='Exploration or adit evidence only. The workings do not establish commercial production.'
            if not placer and i==1031:note='The compilation flags the start decade as uncertain.'
            if not placer and i==979:note='Newer evidence confirms mining. The 2003 deposit reference cannot locate any individual fluid sample.'
            item=dict(entry=entry,site=site,name=name,code=iso,country=country,map_key='-'.join(r[:3]),
                latitude_dms=norm(lat),longitude_dms=norm(lon),latitude=r[5-placer],longitude=r[7-placer],
                angle_check='agree' if coord else 'review',major=major,minor=minor,model=target,
                decision=why,note=note,hit_field=j,hit_term=match[0] if match else '',
                field_offset=match.start() if match else '',references=norm(r[-2]),
                source=source(file),line=i,sha256=sha(line),sheet=sheet.name,xls_row=i+1,
                summary_text_chars=len(r[-3]),summary_xls_chars=len(excel[-3]))
            decisions.append(item)
            if not keep:continue
            label='Korea, South' if country=='Korea' else country
            pos='District reference · may include many placers' if placer else 'Deposit reference · may cover multiple workings'
            put(site,'NEA',round(x,6),round(y,6),label,'',name,why,norm_goods(major),norm_goods(minor),'',
                source(file),', '.join(t for t in [major,minor] if t),file=ROOT+file,nea=item,position=pos,
                locator=f'OF 03-220 · {stem} · line {i} · map '+item['map_key'],sourceRow=i,
                deposit=target,references=item['references'])
            attached.append(site)
    assert len(decisions)==1765
    table('Vugg-NE-Asia.csv',decisions)
    return attached

GAZCODES={'S.MN':'Mine','S.MNAU':'Gold mine','S.MNC':'Coal mine','S.MNCR':'Chrome mine','S.MNCU':'Copper mine',
    'S.MNFE':'Iron mine','S.MNN':'Salt mine','S.MNQ':'Abandoned mine','S.MNQR':'Quarry','L.MNA':'Mining area'}
# Same-file island references only test gross placement. They do not confirm
# independent extraction, sovereignty or an individual pit footprint.
ISLANDS={'7602043':'2194171','7576000':'5854925','7576020':'5854906','7576052':'5854921','7576397':'7576395'}
HELD={'7576279':'Johnston area · placement needs a historical shoreline',
    '7576404':'Boating installation · extraction unclear','7602658':'Borrow pit · island identity unresolved',
    '7732822':'Dredging basin · extraction unclear','7732952':'Dredging basins · extraction unclear'}
def gazetteer(put,table,land):
    assert 'Creative Commons Attribution 4.0' in Path(ROOT+'geo-info.txt').read_text('utf8')
    assert set(GAZCODES)<=set(t.split('\t')[0] for t in Path(ROOT+'geo-code.txt').read_text('utf8').splitlines())
    names={r['Code']:r['Name'] for r in csv.DictReader(Path('literature/kukulbey/country-list.csv').open(encoding='utf-8-sig'))}
    review=[];counts=[]
    names['XK']='Kosovo'
    for cc in CODES+FOLLOWUP:
        file='gn-'+cc+'.zip'
        path=ROOT+file
        with zipfile.ZipFile(path) as z:
            rows=z.read(cc+'.txt').split(b'\n')
            if not rows[-1]:rows.pop()
        ids={t.split(b'\t')[0].decode():i for i,t in enumerate(rows)}
        assert len(ids)==len(rows)
        n=hits=0
        for i,t in enumerate(rows,1):
            a=t.decode().split('\t')
            assert len(a)==19
            key=a[6]+'.'+a[7]
            if key not in GAZCODES:continue
            uid,name=a[:2]
            assert a[8]==cc
            hits+=1
            lon,lat=float(a[5]),float(a[4])
            other=ISLANDS.get(uid,'')
            link=''
            reason=HELD.get(uid,'Mining area · possible overlap' if key=='L.MNA' else '')
            if cc=='MT':
                assert not land[cc].covers(sh.Point(lon,lat))
                reason='No land match · shared coordinate' if uid in ('2563366','2563367') else 'No land match · coastal review'
            if other:
                q=rows[ids[other]].decode().split('\t')
                assert q[7]=='ISL' and abs(lat-float(q[4]))<.01 and abs(lon-float(q[5]))<.01
                link=q[1]
            elif not reason:
                assert land[cc].distance(sh.Point(lon,lat))<.025,(name,uid)
            site='' if reason else 'GAZ-'+uid
            material={'S.MNAU':'Gold','S.MNC':'Coal','S.MNCR':'Chromium','S.MNCU':'Copper',
                      'S.MNFE':'Iron','S.MNN':'Salt'}.get(key,'')
            basis='Feature class' if material else ''
            if not material and (m:=re.search(r'phosphat\w*|bauxite|granite|limestone|guano',name,re.I)):
                material='Phosphate' if m[0].lower().startswith('phosphat') else m[0].title()
                basis='Name only'
            item=dict(site=site,id=uid,country=cc,name=name,feature=key,label=GAZCODES[key],material=material,basis=basis,
                      latitude=a[4],longitude=a[5],modified=a[18],decision=reason or 'Gazetteer point',
                      comparison_island=link,island_id=other,source=source(file),line=i,line_sha256=sha(t),
                      attribution='GeoNames · CC BY 4.0')
            review.append(item)
            if not site:continue
            n+=1
            put(site,'GAZ',lon,lat,names[cc],'',name,'Named feature · '+GAZCODES[key],material,'','',
                'https://www.geonames.org/'+uid+'/',material,file=path,gaz=item,sourceRow=i,
                locator=f'GeoNames · {cc}.txt line {i} · ID {uid}',
                position='Gazetteer coordinates only · no extraction boundary or operating date')
        counts.append(dict(code=cc,country=names[cc],features=len(rows),hits=hits,plotted=n,held=hits-n,
                           source=source(file),archive_sha256=sha(Path(path).read_bytes())))
    table('Vugg-gazetteer.csv',review)
    table('Vugg-gazetteer-coverage.csv',counts)

def register(put,table):
    land=countries()
    survey(put,table,land)
    gazetteer(put,table,land)
    table('Vugg-Wunugetushan.csv',wunu())
    table('Vugg-NE-Asia-studies.csv',studies())
