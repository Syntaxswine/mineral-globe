"""Screen the saved JATS corpus for 90 hosts open at e2052d0. Names never imply assays."""
from pathlib import Path
from collections import defaultdict
import csv,hashlib,re,xml.etree.ElementTree as ET

keys=Path('pending-90.txt').read_text(encoding='utf-8-sig').split()
aliases={'HMC':'high[ -](?:Mg|magnesium)[ -]calcite|magnesian calcite',
 'koettigite':'k[oö]e?ttigite','loellingite':'l[oö]e?llingite','tigers_eye':"tiger.?s? eye",
 'chalcocite':'chalcocite|chalcosine','covellite':'covellite|covelline','nickeline':'nickeline|niccolite',
 'mimetite':'mimetite|mimetesite','cobaltite':'cobaltite|cobaltine','chabazite':'chabazite|chabasite',
 'metacinnabar':'metacinnabar(?:ite)?','lepidolite':'lepidolite|lithium mica'}
patterns={k:aliases.get(k,k.replace('_','[ -]')) for k in keys}
names=re.compile(r'\b(?:'+'|'.join('(?P<h%d>%s)'%(j,patterns[k]) for j,k in enumerate(keys))+r')s?\b',re.I)
fluid=re.compile(r'\b(?:fluid[- ]inclusions?|FIs?|FIAs?|microthermometr\w*|homogeni[sz]ation|crush[- ]leach\w*|gas[- ]liquid inclusions?)\b')
def digest(data):return hashlib.sha256(data).hexdigest()
def blocks(root):
    for s in root.findall('.//body//sec'):
        for i,p in enumerate(s.findall('p'),1):yield (s.get('id') or 'section')+' ¶'+str(i),p
    for t in root.findall('.//table-wrap')+root.findall('.//fig'):
        label=t.get('id') or t.findtext('label')
        for c in t.findall('caption'):yield label+' caption',c
        for i,tr in enumerate(t.findall('.//tr'),1):yield label+' tr '+str(i),tr

def run(debug=False):
    assert len(set(keys))==90
    inputs=[];hits=defaultdict(list);docs=defaultdict(set)
    for f in sorted(Path('literature').glob('*.xml')):
        data=f.read_bytes()
        root=ET.fromstring(data)
        doi=root.findtext('.//article-id[@pub-id-type="doi"]')
        link='https://doi.org/'+doi
        inputs.append([f.name,link,digest(data)])
        for loc,node in blocks(root):
            s=' '.join(' '.join(node.itertext()).split())
            mentions={keys[int(m.lastgroup[1:])] for m in names.finditer(s)}
            for k in sorted(mentions):
                docs[k].add(doi)
                if not fluid.search(s.replace('Fluid','fluid').replace('Homogenization','homogenization').replace('Microthermometr','microthermometr')):continue
                hits[k].append([k,link,loc,digest(s.encode())])
                if debug:
                    i=re.search(patterns[k],s,re.I).start()
                    print(k,f.stem,loc.split('-')[0],s[max(0,i-61):i+92])
    assert len(inputs)==105 and len(set(v[1] for v in inputs))==len(inputs)
    if debug:print('totals',len(docs),len(hits),sum(map(len,hits.values())))
    return inputs,docs,hits

notes={
 'min10121093':'Maletoyvayam ore association. Quartz hosts the measured inclusions (§5 ¶1).',
 'min11090997':'Silver ore inventory and study methods. No separate sample in either silver sulfide is identified.',
 'min11121426':'Ore phases are discussed as boiling indicators. The cited fluid inclusions are in quartz.',
 'min12010024':'Mineral list followed by fluid studies of quartz associated with W mineralization.',
 'min12060712':'Ulug-Sair. These minerals identify the vein assemblage. Quartz is the inclusion host.',
 'min12121539':'Bytíz. A missing equilibrium phase or a temperature comparison cannot identify the fluid host.',
 'min13020279':'Celestine hosts these inclusions. Strontianite is a possible product of replacement.',
 'min13040573':'Daughter phase or assemblage. No independent strontianite-hosted fluid analysis.',
 'min14121278':'Assemblage and stage temperatures. No analyzed inclusion attributed to the named silver mineral.',
 'min15020109':'Strontianite is a solid inside inclusions. Its EDS analysis identifies the solid.',
 'min15050489':'Covellite is a solid phase inside a fluorite-hosted inclusion.',
 'min9060351':'Stage context only. Obtain Srikantappa & Mookherjee (ACROFI 2008, p. 176) for Pune. No transfer of the 250–280 °C range to a single host.'}

def export(write,previous):
    inputs,docs,hits=run()
    assert sum(map(len,hits.values()))==27
    write('Vugg-screen-inputs.csv',['xml','citation','sha256'],inputs)
    lookup={link:f.split('.')[0] for f,link,_ in inputs}
    records=[];out=[]
    for k in keys:
        r=next(r.copy() for r in previous if r['vugg_id']==k)
        for hit in hits[k]:records.append([*hit,notes[lookup[hit[1]]]])
        r.update(search_pattern=patterns[k],articles_with_name=len(docs[k]),blocks_with_fluid_term=len(hits[k]))
        if hits[k] and not int(r['observations']):
            r['review_note']=notes[lookup[hits[k][0][1]]]
            r['review_url']=hits[k][0][1]
        out.append(r)
    write('Vugg-screen-hits.csv','vugg_id citation block text_sha256 review'.split(),records)
    write('Vugg-90-search.csv',list(out[0]),[list(r.values()) for r in out])
    return out

if __name__=='__main__':run(True)
