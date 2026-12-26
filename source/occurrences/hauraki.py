"""Aggregate Hauraki evidence. No extrapolation to individual assays or QMAP points."""
import re,html,json
from hashlib import sha256
from matapu import path,digest,INPUTS
import pypdfium2 as pdf

def read(table):
    j=json.loads(path('simpson.json').read_bytes())
    doi='10.2113/econgeo.110.3.763'
    assert j['doi']==doi
    abstract=[html.unescape(re.sub('<[^>]+>','',p)) for p in re.findall(r'<p>(.*?)</p>',j['docAbstract'],re.S)]
    assert len(abstract)==7
    out=[]
    def record(p,marker,kind,group,item,value,unit,limit):
        body=abstract[p-1]
        assert marker in body,(p,marker)
        out.append(dict(key='H'+str(len(out)+1),kind=kind,population=group,measurement=item,value=value,unit=unit,
            limit=limit,locator='Simpson et al. 2015 · abstract ¶'+str(p),source='https://pubs.usgs.gov/publication/70145309',
            doi=doi,file=path('simpson.json').as_posix(),sha256=digest('simpson.json'),
            passage_sha256=sha256(body.encode()).hexdigest()))
    for marker,group,item,value,note in [
        ('~260 to 10,200','Quartz','Na','~260–10,200','Host grouping across the study.'),
        ('~9,700 to 13,700','Amethyst','Na','~9,700–13,700','The Na ranges overlap. No individual assignment.'),
        ('0.3 to 988','Combined study','Sb','0.3–988','Sb also occurs in the host.'),
        ('3.33 to 418','Combined study','As','3.33–418','No pairing to individual Sb measurements.'),
        ('231 ppm','Combined study','Al','up to 231','A trapped solid could contribute this signal.'),
        ('less than their respective detection limits','Combined study','Au','below detection','No numerical limit in the abstract.'),
        ('less than their respective detection limits','Combined study','Ag','below detection','No numerical limit in the abstract.')]:
        record(2,marker,'LA-ICP-MS',group,item,value,'ppm',note)
    for p,group,measure,t,sal,mark in [
        (4,'Karangahake · Maria vein','modelled deposition','225–262','<3.9','<3.9 wt'),
        (5,'Martha · quartz · liquid-rich','homogenization','189–225','<1.7','less than 1.7'),
        (5,'Martha · quartz · vapor-rich','homogenization','205–243','<1.7','less than 1.7'),
        (5,'Martha · amethyst · pseudosecondary','homogenization','218–241','~4.0','around 4.0'),
        (5,'Martha · secondary','homogenization','213–242','3.2–4.2','3.2–4.2'),
        (6,'Waitekauri · quartz','homogenization','210–265','<1.2','less than 1.2')]:
        assert mark in abstract[p-1]
        lo,hi=t.split('–')
        assert hi+'°C' in abstract[p-1]
        note=('Hydrostatic boiling assumption.' if p==4 else 'Quartz limit shared across both groups.' if sal=='<1.7'
              else 'The sentence does not repeat the host.' if sal=='3.2–4.2' else 'Reported population range.')
        record(p,lo+'°','Thermal',group,measure,t,'°C',note)
        record(p,mark,'Salinity',group,'NaCl equivalent',sal,'wt%',note)
    for p,name,t,steam in [(4,'Karangahake','287','8–17'),(5,'Martha','295','15–23'),(6,'Waitekauri','283','13–18')]:
        assert all(v+'%' in abstract[p-1] or v+' and ' in abstract[p-1] or v+' to ' in abstract[p-1] for v in steam.split('–'))
        record(p,t+'°C','Derived',name,'deep reservoir',t,'°C','Na/K geothermometer estimate.')
        record(p,'steam loss','Derived',name,'steam loss',steam,'%','Interpreted boiling path.')
    table('Vugg-Hauraki-fluids.csv',out)
    events=[]
    doc=pdf.PdfDocument(str(path('mauk.pdf')))
    for page,locator,key,kind,observation,limit in [
        (0,'abstract ¶1','alternate','alternation','Banded quartz alternates with coarse quartz and amethyst.','Initial phase unspecified.'),
        (0,'abstract ¶1','mineralization occurs','association','Mineralization is confined to colloform or crustiform bands in the study.','No claim that every band carries ore.'),
        (1,'p. 1 ¶2','microbreccias','growth order','Vein bands formed before the discontinuities cutting across them.','SEM cathodoluminescence reveals the breaks. No fluid analysis attached.'),
        (1,'p. 1 ¶3','confined to the Favona','association','The authors restrict four silver minerals to Favona in this comparison.','Aguilarite, naumannite, mckinstryite and stromeyerite. No order given.'),
        (2,'pp. 1–2 ¶4','episodic precipitation','interpretation','Selective occupation of fine bands suggests repeated precious metal deposition.','The proposed magmatic fluid pulses remain an interpretation.')]:
        if page:
            body=' '.join(doc[page-1].get_textpage().get_text_bounded().split())
            f='mauk.pdf'
        else:
            body=abstract[0]
            f='simpson.json'
        assert key in body
        events.append(dict(locator=('Mauk et al. 2016 · ' if page else 'Simpson et al. 2015 · ')+locator,kind=kind,
            observation=observation,limit=limit,file=path(f).as_posix(),sha256=digest(f),
            text_sha256=sha256(body.encode()).hexdigest(),source=INPUTS[f]+'#page='+str(page) if page else out[0]['source']))
    doc.close()
    table('Vugg-Hauraki-growth.csv',events)
    return dict(chem=out,events=events)
