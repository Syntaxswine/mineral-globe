"""South Atlantic working areas, archive evidence and inclusion observations.
The 2020 sheet supplies a grid. No imagery, map geometry or third-party
outline is used as a working boundary. Field evidence and lab samples never join.
"""
import hashlib
from functools import lru_cache
from pathlib import Path
import re
import subprocess

from pyproj import Transformer
from inventory_inputs import INPUTS

COUNTRY='Saint Helena, Ascension and Tristan da Cunha'
T='sh20.pdf'
H='sh12.pdf'
W='shwharf.pdf'
A='shar14.pdf'
F='sha70.pdf'
P='sh72.pdf'
L='sh94.pdf'
HASH={T:'4ae0f477782bd3c3',H:'9ce4d6afbefa4a7d',W:'5379fab50f19fe1a',
      A:'263b81ad3a815bfa',F:'613cb9c8f30901d6',P:'44081f0c2d81dc0a',
      L:'aae4fbeda473f0c7','sh19.pdf':'8cacbe58b41d3f5b','sh21.pdf':'a498e08156355bcd',
      'sh25.pdf':'0d4d4288acb49036','sh26.pdf':'8ba2f83f5020b32a','shtr.html':'2109f37b5583f19d'}
sha=lambda b:hashlib.sha256(b).hexdigest()

@lru_cache(None)
def read(f):
    b=Path(f).read_bytes()
    digest=sha(b)
    assert digest.startswith(HASH[f])
    if f==T:return digest,[''] # raster, file hash only
    if f.endswith('.html'):
        pages=[re.sub('<[^>]+>',' ',b.decode('latin1'))]
    else:
        t=subprocess.check_output(['pdftotext','-layout','-enc','UTF-8',f,'-'],stderr=subprocess.DEVNULL)
        pages=t.decode().split('\f')[:-1]
    return digest,[' '.join(p.split()) for p in pages]

def src(f,n,*anchors):
    digest,pages=read(f)
    p=pages[(n or 1)-1]
    for a in anchors:assert a in p,(f,n,a)
    return dict(file=f,page=n,file_sha256=digest,text_sha256=sha(p.encode()) if p else '',
                url=INPUTS[f]+('#page='+str(n) if n else ''))

# Poppler pdftoppm -scale-to 5700, x right and y down from top left.
# Tick references x 2374=208 km, 2897=210, 4203=215, y 461=8240,
# 983=8238, 1506=8236, 2028=8234. Nearest 50 m before reprojection.
def grid(x,y):
    return 208000+50*round((x-2374)*140/1829),8240000-50*round((y-461)*120/1567)

def sites():
    geo=Transformer.from_crs(32730,4326,always_xy=True).transform
    out=[]
    for i,x,y,title,mat,status,scale,anchor in [
        (1,2420,1505,'Donkey Plain','Construction material','Operating in 2019 report','hundreds of metres',
         'Quarry pattern at the head of Breakneck Valley, east of Donkey Plain. Compare the circled working on the road plan.'),
        (2,4185,1533,'Horse Point','Rock','Commercial supply in 2013–14 report','hundreds of metres',
         'Quarry pattern north of the waste facility label and west of the Horse Point trig. Cross-check the quarry callout on the 2021 plan.'),
        (3,1915,1960,'Horse Pasture','','Mapped quarry · activity unknown','hundreds of metres',
         'Quarry pattern east of the track, north of the camping area and west of Myrtle Grove Walk. Independent map reading.'),
        (4,2970,1145,'Lower Rupert’s Valley','Rock','Opened · idle at June 2014 checkpoint','valley sector · allow several hundred metres',
         'Approximate east valley side near the power station. Compare Fig. 3 lower arrow with the bend beyond the church. The rotated photo lacks a grid.'),
        (5,2018,1595,'Lemon Valley · eastern platform','Hill wash','Historical mortar working','defences area · allow several hundred metres',
         'Eastern flank of the coastal defences beside the fortification and camping area. HER 10796 locates the platform overlain by spoil.'),
    ]:
        e,n=grid(x,y)
        lon,lat=geo(e,n)
        assert -5.76<lon<-5.64 and -15.97<lat<-15.91
        out.append(dict(site=f'SHQ-{i}',name=title,commodity=mat,status=status,scale=scale,anchor=anchor,
                        pixel_x=x,pixel_y=y,utm30s_e=e,utm30s_n=n,lon=round(lon,6),lat=round(lat,6),
                        **src(T,1)))
    return out

def heritage():
    # Census of TYPE: Quarry in the HER printout, separate from keyword mentions.
    notes={
        10023:('Red building stone','Tool marks on a shallow cut. A link to the adjacent house is tentative.'),
        10034:('Blue stone','Exhausted working with discarded blocks, called High Knoll Stone. The survey refers to maps from the 1870s.'),
        10249:('Coral sand','Windblown sand used to make lime in the 18th and 19th centuries. Banks is a kiln lead. The quarry limits are unknown.'),
        10596:('Red stone','Hillside cut. Association with house 10598 is an interpretation.'),
        10617:('','Tool marks on a natural depression. Possible unused quarry or water tank. Extraction unresolved.'),
        10800:('Hill wash','Fine slope sediment extracted for mud mortar. Waste over the platform places at least part of the work after about 1700. Earlier use remains possible.'),
        10946:('Red freestone','Cave cut in the east side of upper James Valley. Later 19th century working reported. Extent and onset uncertain.'),
    }
    out=[]
    for page,text in enumerate(read(H)[1],1):
        if ' TYPE: Quarry ' not in text:continue
        m=re.search(r'ASSET (\d+) NAME: (.*?) PARCEL: (\S+)',text)
        k=int(m[1])
        mat,note=notes[k]
        out.append(dict(asset=k,title=m[2],parcel=m[3],material=mat,note=note,
                        site='SHQ-5' if k==10800 else '',decision='Mapped area' if k==10800 else
                        'Use uncertain' if k==10617 else 'Location pending',**src(H,page,'15 May 2012')))
    assert [r['asset'] for r in out]==list(notes)
    return out

def records():
    out=[]
    def add(k,label,locator,note,f,n,*anchors):
        out.append(dict(site='SHQ-'+str(k) if k else '',subject=label,locator=locator,note=note,**src(f,n,*anchors)))
    add(1,'Donkey Plain','2019/89 · cover',
        'The access road application header gives 2019/89 while the page footers give 2019/38. Keep both references.','sh19.pdf',1,'2019/89','2019/38')
    add(1,'Donkey Plain','§B and location plan',
        'Operator hauling construction material by road. The blue circle marks the working. The proposed corridor to the sea is separate.','sh19.pdf',2,'operates a quarry','Breakneck Valley')
    add(2,'Horse Point','Airport report 2013–14 · §5.2.1',
        'Rock came from a commercial quarry at Horse Point after Rupert’s Valley sources proved unsuitable. No grade or tonnage assigned.',A,36,'commercial quarry at Horse Point')
    add(2,'Horse Point','Airport report · printed p. 41',
        'The report confirms the wharf purchase at locality scale. It does not assign a specific excavation face or operator.',A,40,'commercial quarries at Horse Point')
    add(2,'Horse Point','2021/90 · Diagram 2 and text',
        'The quarry borders the northwest corner of the proposed satellite project. Keep the landfill separate.','sh21.pdf',3,'Horse Point quarry','north-western corner')
    add(2,'Horse Point','2021/90 · Diagram 3 on PDF 4',
        'Compare the quarry label to the trig and tracks. Do not use the red project polygon.','sh21.pdf',4,'earth satellite station')
    add(2,'Horse Point','2026/78 · site description',
        'Council report identifies an established rock operation. The application concerns an adjacent site. No additional quarry.','sh26.pdf',4,'established quarry and rock extraction')
    add(3,'Horse Pasture','Government sheet · quarry key',
        'The lone community outline in the SH extract is nearby. The sheet supports a quarry in this area. No operator, commodity, boundary match or activity date is established.',T,1)
    add(4,'Lower Rupert’s','Wharf planning statement · §2.26',
        'An existing lower working and an additional mid-valley proposal. Intended supply is distinct from actual purchases.',W,11,'existing quarry','mid-Valley quarry')
    add(4,'Lower Rupert’s','Wharf statement · Fig. 3',
        'Two arrows. Read the lower quarry against the power station and church. No independent extraction proof here for the mid-valley arrow.',W,12,'Showing Quarry Sites')
    add(4,'Lower Rupert’s','Airport report · Table 1, A',
        'The lower quarry was open but out of use at the end of June 2014. No closure date.',A,16,'Lower quarry','opened up, but not in use')
    add(0,'Rupert’s Hill','Airport report · Plate 1 and §5.2.1',
        'This hilltop option did not proceed. No match assumed to the mid-valley option.',A,22,'did not go ahead','Rupert’s Hill')
    add(5,'Lemon Valley','HER 10796 · description and interpretation',
        'The eastern platform overlooking Lemon Bay lies beneath quarry waste. Compare HER 10800 on the same parcel NG0327.',H,1650,'Lemon Bay','waste from quarrying')
    add(5,'Lemon Valley','HER 10800 · interpretation',
        'The cutting and separation area are linked to fine sediment for mortar. Processing and spoil disposal do not create extra pits.',H,1658,'mud mortars','Eastern Platform')
    add(0,'Banks · broken link','HER 10194 · historical context',
        'The path entry points to asset 10958 for a lime-sand quarry. The target is a different type of kiln. Do not silently substitute 10249.',H,454,'lime sand quarry (10958)')
    add(0,'Banks · target','HER 10958 · title',
        'A shot kiln. No evidence here for a sand excavation.',H,1957,'Shot Kiln Ruin')
    add(0,'Banks · alternative','HER 10205 · historical context',
        'The lime kiln links to coral sands of Banks ridge. Shared parcel RV0070 supports a lead to 10249, without proving the intended ID.',H,476,'on Banks ridge')
    add(0,'Upper Jamestown','2025/14 · diagram 1',
        'JT150002 matches HER 10946. The plan shows a development parcel near a former quarry. Locate the actual cut before mapping.','sh25.pdf',2,'former Quarry','The Old Playground')
    add(0,'Tristan da Cunha · Jenny’s Bog','Dawn Repetto · background and phase 1',
        'Building account and photographs document volcanic tuff taken from above Jenny’s Bog for the Thatched House Museum. The museum is a destination. Seek the cliff on a named survey before mapping.','shtr.html','',"cliff behind Jenny's Bog",'volcanic tuff')
    return out

def inclusions():
    rows=[]
    def log(scope,host,kind,measure,low,high,unit,method,locator,limit,f,n,*anchors):
        rows.append(dict(id=f'FI-{len(rows)+1:02}',scope=scope,host=host,kind=kind,measure=measure,
                         low=low,high=high,unit=unit,method=method,locator=locator,limit=limit,**src(f,n,*anchors)))
    scope='Ascension Island'
    hosts='Quartz and alkali feldspar · collective'
    ref='Roedder · COFFI 3 p. 62'
    log(scope,hosts,'Population','Type II · NaCl',50,70,'wt% NaCl','Author’s abstract · assay basis unspecified',ref,
        'Corrected author text. Applies to the dense aqueous population. Neither an equivalent-salt scale nor an individual assay is specified.',F,62,'50-70 weight percent NaCl','were erroneous')
    log(scope,hosts,'Population','Type III · CO₂','','','present','Author’s abstract',ref,
        'Water-rich vapour. The type I melt and mixed I–II inclusions are separate categories.',F,62,'steam or vapor')
    log(scope,'Quartz · granitic blocks','Compilation','Homogenization',590,612,'°C','Thermal compilation','Roedder · Table 7, JJ161',
        'High-temperature selection. No plate number or individual salinity paired to this interval.',P,171,'Ascension Island','590-612')
    log(scope,'Bulk granite blocks','Excluded matrix','Cl',0.054,0.054,'% Cl','Whole-rock report','Roedder · JJ66',
        'Bulk rock chlorine cannot supply an inclusion concentration.',P,76,'0.054 percent Cl')
    log(scope,'ER 63-135b · alkali feldspar','Phase','Halite','','','present','Microscopy and X-ray diffraction','Plate 4 · fig. 4',
        'Three NaCl diffraction lines in the crystal. Presumed primary fluid inclusions. No individual dissolved concentration.',P,182,'ER 63-135b','three strongest powder')
    log(scope,'ER 63-134 · quartz','Mixed','Possible NaCl cubes','','','tentative','Microscopy','Plate 4 · figs. 7–9',
        'Aqueous globules in trapped melt. Other droplets trapped independently. Do not use the glass composition as a fluid.',P,182,'ER 63-134','presumably NaCl')
    for figs,v,k,note in [
        ('1–2',-6,'Hydrohalite after freezing','After freezing at −78 °C, residual halite persists. Partly crossed polarizers in fig. 2.'),
        ('3',-1.7,'Partial breakdown','Temperature read from image label. Warming leaves halite plus solution and residual hydrohalite.'),
        ('4',-1.5,'Last hydrohalite disappears','A phase identification experiment. This is neither ice melting nor homogenization.')]:
        log(scope,'ER 63-133 · quartz','One inclusion',k,v,v,'°C','Cryomicroscopy','Plate 11 · '+figs,
            note,P,196,'ER 63-133','hydrohalite','-1.5°C')
    for group,k,low,high,limit in [
        ('Ascension + Bingham','I/Cl','~1e-5','8e-5','Approximate lower bound.'),
        ('Ascension + Bingham','Br/Cl','1e-3','3e-3','Range for the two localities together.'),
        ('Ascension + Bingham + St Austell','Cl/³⁶Ar','>1e8','','Many inclusions only.')]:
        log(group,'Quartz · grouped','Pooled',k,low,high,'ratio · basis unstated',
            'Neutron irradiation, laser decrepitation and noble-gas mass spectrometry','Irwin & Roedder · USGS Circular 1107, p. 151 right',
            limit+' No island-only values or plate crosswalk.',L,159,'Ascension and Bingham','Br/CI','mass')
    for n,phase,elements in [(17,'Gas','CO2 H2 N2 CH4 O2'),(17,'Liquid','Cl B S CN C K Na Li Si Al Ca'),(18,'Liquid','Mg Ti Fe Cr Ni Zn Sn Pb Ag')]:
        for el in elements.split():
            log('Transbaikalia · regional','Hydrothermal quartz',phase,el,'','','rare' if el in ('CH4','O2') else 'reported',
                'Emission microspectral analysis' if phase=='Liquid' else 'Gas method unspecified',
                'Dolomanova et al. · COFFI 3, pp. 17–18',
                'Author abstract. Species labels as printed. No concentrations, deposit or pit allocation.',
                F,n,'Mg, Ti' if n==18 else 'Dolomanova'.upper())
    return rows

def notes():
    out=[]
    def add(topic,locator,note,limit,f,p,*anchors):
        out.append(dict(topic=topic,locator=locator,note=note,limit=limit,**src(f,p,*anchors)))
    add('Ascension','COFFI 3 · p. 61','Start of Roedder’s 1970 entry. The original paper appeared in Russian in the Sobolev volume II, pp. 247–258.',
        'Read through the page break to the editors’ correction.',F,61,'Ascension Island')
    add('Ascension','COFFI 3 · p. 62','The editors restore the submitted English title and abstract and flag errors on the published p. 258.',
        'The population range does not supply a measurement for each photographed inclusion.',F,62,'were erroneous')
    add('Ascension','Plate 4 · caption','ER 63-135b. Growing alkali feldspar probably captured saline droplets. Halite formed inside.',
        'Presumed primary. The halite is a daughter mineral.',P,182,'sticking to the feldspar')
    add('Ascension','Plate 4 · caption','ER 63-134. Quartz growth enclosed melt with brine droplets. Cooling produced glass and separated phases inside the inclusions.',
        'Mixed trapping. The cubes are provisionally identified. No order between samples.',P,182,'During the growth of the host quartz')
    add('Ascension','Plate 4 · images','Compare feldspar in 4 with quartz in 7–9. Use the preceding caption for the sample numbers.',
        'Other frames on this plate include unrelated localities.',P,183,'PLATE 4')
    add('Ascension','Plate 11 · images','ER 63-133. Panels 1–4 follow a single quartz inclusion through a laboratory temperature cycle.',
        'Laboratory changes have no geological sequence implication.',P,197)
    add('Transbaikalia','Khetchikov, Ontoyev & Dorogovin · COFFI 3 p. 32','Geologiya Rudnykh Mestorozhdenii 12(4), 71–83 (1970). Regional quartz homogenization and gas analyses.',
        'Inspect the original tables for working and vein keys. No Bukuka pit or modern sample link in this digest.',F,32,'DOROGOVIN','71-83')
    add('Transbaikalia','Piznyur · COFFI 3 p. 55','Shahtama. Five stages and sodium-rich hydrothermal solutions. Seek Mineralogicheskii Sbornik 24(2), 207–213 (1970).',
        'The formation interval mixes environments. No stage-specific analyses here.',F,55,'Shahtama','207-213')
    add('Transbaikalia','Piznyur & Solomin · COFFI 3 p. 55','Davenda. Quartz inclusions across five stages with a reported 435 to 80 °C homogenization span. Seek volume 22(4), 378–385 (1969).',
        'Editorial digest. No assignment of temperatures to individual stages.',F,55,'Davenda','435° to 80°C')
    add('Adjara','Dolidze & Gabichvadze · COFFI 3 p. 17','Aqueous extraction after crushing gangue minerals. Georgian Academy bulletin 60(3), 621–624 (1970).',
        'Look for original analyses. A leach can combine generations.',F,17,'621-624')
    return out

def build():
    return dict(sites=sites(),heritage=heritage(),records=records(),inclusions=inclusions(),notes=notes())

def register(put,table):
    d=build()
    for k,v in d.items():table('Vugg-Atlantic-'+k+'.csv',v)
    for r in d['sites']:
        code=r['site']
        put(code,'SHQ',r['lon'],r['lat'],COUNTRY,'Saint Helena',r['name'],r['status'],
            r['commodity'],'','Quarry',r['url'],r['commodity'],file=T,dated='Area reference · 2020 sheet',
            position='Approximate · '+r['scale'],locator=f"UTM 30S · {r['utm30s_e']} E {r['utm30s_n']} N · 1:25,000",
            references=r['anchor'],shq=code)
    return d
