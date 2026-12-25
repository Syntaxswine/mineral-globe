"""One vote per distinct source record. Run after mines.py and direct.py."""
import json,csv,gzip,itertools,hashlib
import fieldwork
from pathlib import Path
from collections import defaultdict,Counter
from coverage import norm,aliases

out=Path('../..')
read=lambda f:json.loads(Path(f).read_bytes())
sha=lambda f:hashlib.sha256(Path(f).read_bytes()).hexdigest()
def rows(name):
    with (out/name).open(encoding='utf-8-sig',newline='') as f:yield from csv.DictReader(f)
def write(name,header,values):
    with (out/name).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f);w.writerow(header.split());w.writerows(values)
catalog=read('catalog.json')
items,sites=catalog['items'],catalog['sites']
registry=read('sources.json')
regional=read('regional.json')
# Record IDs are local to a source. Never infer an association via spatial joins.
mines={r['id'] for r in rows('Vugg-mines.csv') if r['source']=='USGS MRDS'}
held={r['id'] for r in rows('Vugg-mine-review.csv') if r['source']=='USGS MRDS'}
raw=defaultdict(list)
defs={}
def member(key,name,role,cell=''):
    caveat='broad label' if items[key]['group'] else 'element label' if key.startswith('native_') and not norm(name).startswith('native') else ''
    token=(key,name,role,caveat,cell)
    return defs.setdefault(token,len(defs))
for key,item in items.items():
    for i,field,term in item['sites']:
        src,ref=sites[i][4:6]
        if src=='MRDS' and ref in held:continue
        role={'MRDS':'Gangue' if field else 'Ore','MED':'Locality list','VMS':'Column 41','pCu':'Minerals','sedCu':'Minerals','ODP':'Carbonate measurement','Case':'Report'}[src]
        raw[i].append(member(key,term,role))

extra=[]
dictionary={**aliases,'haematite':'hematite','sphene':'titanite','fluorspar':'fluorite'}
for code,r in regional.items():
    hits=defaultdict(list)
    for role,term,locator in r.get('fields',[]):
        k=dictionary.get(norm(term))
        if k:hits[k].append((role,term,locator))
    if not hits:continue
    i=len(sites)+len(extra)
    extra.append([r['lon'],r['lat'],r['name'],r['country'],r['source'],code,r['url'],r['locator']])
    for k,terms in hits.items():
        # Keep each occurrence field, while a mineral has just one membership per record.
        field,name,loc=[' / '.join(dict.fromkeys(parts))for parts in zip(*terms)]
        raw[i].append(member(k,name,field,loc))
def ref(r):
    src,code=r[4:6]
    if src=='MRDS':return 'https://mrdata.usgs.gov/mrds/show-mrds.php?dep_id='+code
    if src=='MED':return 'https://www.mindat.org/loc-'+code+'.html'
    if src=='Case':return catalog['cases'][code]['source']
    if len(r)>6:return r[6]
    return registry[src]['url']
def area(r):return r[3] not in ('United States','Unspecified','Unknown','')
def lookup(r):
    if len(r)>6:return r[7]
    if r[4]=='Case':return catalog['cases'][r[5]]['locator']
    return registry[r[4]]['lookup']
fieldwork.register(sites,extra,raw,member,registry,write)
sites=sites+extra
terms=list(defs)
records=[]
index={}
for i,ids in sorted(raw.items()):
    r=sites[i];src,code=r[4:6]
    assert len(ids)==len(set(terms[j][0]for j in ids))
    assert (src,code) not in index
    index[src,code]=i
    records.append([i,int(src in ('BC','NODD','TAS','VIC') or (src=='MRDS' and code in mines)),ids])
assert not any(src=='WA' for src,k in index)
assert not any(('MRDS',k) in index for k in held)
def members():
    for i,mine,ids in records:
        r=sites[i];x,y,name,country,src,code=r[:6]
        for j in ids:
            key,spelling,role,caution,token=terms[j]
            yield [src,code,name,country,y,x,mine,key,spelling,role,token,caution,ref(r)]
write('Vugg-association-members.csv','source record_id site country latitude longitude in_mine_overlay mineral source_term field field_locator caution record_url',members())
# How to recheck a study lead. Both the host and the named locality must agree.
# No species, measurements, or samples are transferred to the other mineral.
leads=[
 ('Paper','ZKN002','min14020176','North Pulang, ZKN002. Table 2 resolves the quartz samples by vein type. The mapped position represents the North Ore Section.'),
 ('Paper','Pohled-W','min14060610','Pohled tungsten vein. Check host and textural generation before combining Po samples.'),
 ('Paper','Bytiz-19','min12121539','Bytíz mine No. 19, gold vein above level 20. Preserve the numbered quartz generations.'),
 ('MED','144055','min14111166','Xiaorequanzi, Xinjiang. Table 1 distinguishes the two epithermal quartz stages.'),
 ('MED','6469','min14050485','Kangjiawan. Rb–Sr data concern quartz in ore-bearing veins. No individual sulfide assignment.'),
 ('MED','2387','min13121537','Azegour skarn. Keep the host distinct from the neighboring sulfides.'),
 ('BC','BC-093A  001','Boss-D','Boss Mountain mine, British Columbia. Compare MINFILE mineral roles with the Table XII host panel.'),
 ('MED','8819','Boss-D','Boss Mountain mine, British Columbia. The BC and MED lists overlap.'),
 ('MED','4549','YGX-T','Yaogangxian, Hunan. Verify the vein and growth stage before comparison.'),
 ('MED','4549','YGX-I','Yaogangxian, Hunan. Compare the host and sample in the isotope file.'),
 ('MED','4549','YGX-G','Yaogangxian, Hunan. Different minerals and gas extraction steps can share a source.'),
 ('MED','2428','tsumeb','Tsumeb, Namibia. The study concerns the second oxidation zone.'),
 ('MED','2428','Tsumeb34714','Tsumeb, Namibia. GIA 34714 is a separate specimen and provides no fluid recipe.'),
 ('MED','125858','Atacama-M','Mantos Blancos, Chile. Keep the Spence series separate.'),
 ('MED','191199','Atacama-S','Spence Cu deposit, Chile. Check the Spence panel separately from Mantos Blancos.'),
 ('MED','18808','azurite','Malbunka, Northern Territory, Australia. Check the azurite inclusion water column.'),
 ('MED','34713','geosciences12060236','Lened, Northwest Territories. Check host and growth zone in Tables S1 and S3.'),
 ('MED','4472','Abenab','Abenab West, Namibia. Tentative liquid phase only.'),
 ('MED','46420','min12010024','Borralha Mines, Portugal. Verify the scheelite generation and replacement history.'),
 ('MRDS','10055807','min12010024','Borralha Mines, Portugal. The MED and MRDS site records overlap.'),
 ('MRDS','10073078','Angouran','Angouran Pb-Zn mine, Iran. Check smithsonite stage against the source.'),
 ('MED','16608','Lusaka-Star','Star Zinc Mine, Zambia. Verify host and texture at the sampled position.'),
 ('MED','16608','Lusaka-S7','Star Zinc Mine, Zambia. Keep the S7 data tied to their own sample IDs.'),
 ('MED','1764','BlackForest','Urberg Gottesehre. Only named ESM1 records and single ESM2 matches by host, base sample and inclusion label. Chip identity needs verification.'),
 ('MED','1765','BlackForest','Wieden, Tannenboden. Only named ESM1 records and single ESM2 matches by host, base sample and inclusion label. Chip identity needs verification.'),
 ('MED','203392','min14121224','Kola Superdeep Borehole. Depth alone does not identify a grain or a growth stage.'),
 ('MED','68257','Rosia','Roșia Poieni, Romania. Check each host and sample ID.'),
 ('MED','62220','geosciences8120444','Sasa, North Macedonia. Verify the section and paragenetic stage.')
]
leads.extend(('Paper',key,fieldwork.papers[key][0],fieldwork.papers[key][6])
             for key in ('Zingg25','Oberaar25','Machow','Savda','Gerstenegg','Nenthead','Naica','Corrida','Taymet','Shulu-S1','Hadamengou','Koka','Blagodatnoye','Ulug-Sair','Dobroe','Konduyak','Pervomaiskoe','Prokop','Svetlinsk','Bukuka','Belukha-East','Antonovogora'))
links=defaultdict(list);audits=[];unique=set()
obs=list(rows('Vugg-inclusions.csv'))
checks={(r['source'],r['locator']):r for r in rows('Vugg-broth-checks.csv')}
counts=Counter((r['source'],r['locator'])for r in rows('Vugg-inclusion-chemistry.csv'))
def black_forest():
    # Locality labels in ESM2 alone do not resolve individual mines.
    # Preserve both original identifiers. The inferred join is a review lead.
    by_label=defaultdict(list)
    found={}
    def sample_key(v):
        _,sample,label,*_=v['sample'].split(' · ')
        return v['vugg_id'],sample.removeprefix('MS-').split(' ')[0],label
    for v in obs:
        if v['source']!='BlackForest' or not v['locator'].startswith('ESM1'):continue
        by_label[sample_key(v)].append(v)
        region=v['sample'].split(' · ')[0]
        if region in ('Urberg Gottesehre','Wieden, Tannenboden'):
            found[v['locator']]=('1764' if region=='Urberg Gottesehre' else '1765','','')
    for v in obs:
        if v['source']!='BlackForest' or not v['locator'].startswith('ESM2'):continue
        hits=by_label[sample_key(v)]
        if len(hits)!=1 or hits[0]['locator'] not in found:continue
        match=hits[0];site=found[match['locator']][0]
        if not match['sample'].startswith(v['sample'].split(' · ')[0]):continue
        found[v['locator']]=(site,match['locator'],match['sample'])
    assert sum(bool(ref)for _,ref,_ in found.values())==7
    return found
bf=black_forest()
leads.append(('Paper','Ivigtut','Kohler07','Same district and hosts. Distinct publication. Includes surrounding rocks. No cross-study specimen or growth-stage link.'))
for src,code,source,note in leads:
    i=index[src,code];r=sites[i]
    assert r[3]==registry[source]['country']
    for tid in raw[i]:
        k=terms[tid][0]
        matched=[v for v in obs if v['source']==source and v['vugg_id']==k and v['reporting_level']!='pooled hosts']
        if code=='Nenthead':
            matched=[v for v in matched if v['sample'].endswith(' · Nenthead · NY 787 436')]
        if source=='min14010086':
            # Table 1 and §4.4. The sample number alone can cover two lithologies.
            names={('Greisen','quartz'):{'KR-8','KR-11','KR-12','KNM-1'},('Greisen','fluorite'):{'KR-8'},
                   ('Greisen','cassiterite'):{'KR-10'},('Hydrothermal vein','quartz'):{'KR-12'},
                   ('Hydrothermal vein','fluorite'):{'KR-12'}}
            matched=[v for v in matched if v['sample'].split(' · ')[0] in names.get((v['sample'].split(' · ')[1],k),set())]
        if source=='BlackForest':matched=[v for v in matched if bf.get(v['locator'],('',))[0]==code]
        if not matched:continue
        links[i].append([k,source,len(matched),note,[v['locator']for v in matched]])
        for v in matched:
            unique.add((v['source'],v['locator']))
            key=(source,v['locator'])
            check=checks.get(key,{})
            audits.append([src,code,r[2],r[3],ref(r),k,source,v['locality'],v['locator'],v['sample'],v['classification'],v['method'],v['source_url'],note,
              counts[key],int(bool(check)),*[check.get(a,'')for a in ('required_proxies','measured_labels','matching_readings','missing_labels')],v['qualifications'],
              *(bf[v['locator']][1:] if source=='BlackForest' else ('',''))])
    assert any(a[1]==source for a in links[i])
write('Vugg-association-study-links.csv','site_source record_id site country site_url host study study_locality locator sample classification method study_url locality_lead_only analyte_fields in_broth_checks required_proxies measured_labels matching_readings missing_labels qualifications candidate_esm1_row candidate_esm1_sample',audits)

total=Counter();pairs=Counter();outside=Counter();minepairs=Counter();clear=Counter();origins=defaultdict(Counter);regions=defaultdict(set)
sources=Counter();srcpairs=Counter();eligible=Counter();contrib=0
for i,mine,ids in records:
    r=sites[i];src=r[4]
    sources[src]+=1
    if len(ids)>=2:
        srcpairs[src]+=1
        if mine:contrib+=1
    a={terms[j][0]:terms[j][3] for j in ids}
    total.update(a.keys())
    eligible.update(k for k,v in a.items()if not v)
    nonus=area(r)
    for pair in itertools.combinations(sorted(a),2):
        pairs[pair]+=1
        if nonus:outside[pair]+=1
        if mine:minepairs[pair]+=1
        if not any(a[k]for k in pair):clear[pair]+=1
        origins[pair][src]+=1
        if r[3] not in ('Unspecified','Unknown',''):regions[pair].add(r[3])
def summaries():
    for p,count in pairs.most_common():
        a,b=p;union=total[a]+total[b]-count
        assert 0<count<=min(total[a],total[b]) and count==sum(origins[p].values())
        yield [a,b,count,total[a],total[b],union,round(count/union,8),outside[p],minepairs[p],clear[p],len(regions[p]),len(origins[p]),' | '.join(s+' '+str(n)for s,n in sorted(origins[p].items()))]
write('Vugg-associations.csv','mineral_a mineral_b shared_records all_a all_b union_records jaccard non_US_records mine_records without_broad_or_element_labels region_labels source_count counts_by_source',summaries())
assert pairs['molybdenite','quartz']>0
assert any(s[0]=='molybdenite' for s in links[index['BC','BC-093A  001']])
stats=dict(minerals=len(total),connected=len({k for p in pairs for k in p}),pairs=len(pairs),votes=sum(pairs.values()),
           records=len(records),members=sum(total.values()),multi=sum(srcpairs.values()),mine_multi=contrib,
           membership_records=sources,multi_by_source=srcpairs,study_links=len(audits),unique_study_rows=len(unique),
           study_sites=len(links),strict_pairs=sum(1 for v in clear.values()if v),sources=len(sources))
from growth import build
pul=fieldwork.pulang(obs,write,sha)
growth,stats['growth'],evidence=build(index,sites,raw,terms,registry,ref,pul,audits,write,sha)
# Release the reported cells separately from the local archive. Include qualified
# values and the Martin-adit analyses even though they have no Prokop growth link.
cross={(v['study'],v['locator']):v for v in rows('Vugg-growth-chemistry.csv')}
def trace():
    for c in rows('Vugg-inclusion-chemistry.csv'):
        k=c['source']
        if k not in ('min11020144','min12040410','min16010099','min14121224','min13010011','min15030278','min9100572','min12060712','min14010086','min10010037'):continue
        v=cross.get((k,c['locator']),{})
        if not v:assert k=='min14121224' or (k=='min14010086' and c['sample'].startswith('KNM-3'))
        s=registry[k]
        doc,=[f for f in s['files'] if f['file'].endswith('.xml')]
        yield [k,c['locator'],c['sample'],c['vugg_id'],v.get('host_stage','unlinked'),v.get('claims',''),
               *[c[x]for x in ('classification','method','evidence_type','analyte','reported_text','unit','qualifier','numeric_value','detection_limit_as_printed','absolute_uncertainty_as_printed','qualifications')],
               c['source_url'],s['download'],doc['sha256']]
write('Vugg-fluid-audit.csv','study locator sample host host_stage claims classification method evidence_type analyte printed unit qualifier numeric_value detection_limit uncertainty_or_sd qualifications citation input_url xml_sha256',trace())
family=fieldwork.feldspars(catalog,write)
import broth,grimsel
addition=dict(grimsel=grimsel.build(catalog,registry,rows,write),machow=list(rows('Vugg-Machow.csv')),broth=broth.build(catalog,registry,rows,write),papers=[r for r in extra if r[4]=='Paper'],family=family,pulang=pul)
Path('supplement.gz').write_bytes(gzip.compress(json.dumps(addition,ensure_ascii=False,separators=(',',':')).encode(),mtime=0))
print(json.dumps(stats,indent=2))
payload=dict(extra=extra,terms=terms,records=records,leads=links,stats=stats,growth=growth,checks=list(checks.values()))
Path('network.gz').write_bytes(gzip.compress(json.dumps(payload,ensure_ascii=False,separators=(',',':')).encode(),compresslevel=5,mtime=0))
manifest=dict(stats=stats,input_sha256={k:sha(k) for k in ('catalog.json','sources.json','regional.json','mine-manifest.json','../../Vugg-inclusions.csv','../../Vugg-broth-checks.csv','../../Vugg-inclusion-chemistry.csv')},
   output_sha256={k.name:sha(k)for k in out.glob('Vugg-associa*.csv')},network_sha256=sha('network.gz'))
manifest['input_sha256'].update(evidence)
manifest['input_sha256']['literature/min14121224.xml']=sha('literature/min14121224.xml')
from vent_audit import review
manifest['input_sha256']['marine.xlsx']=review(catalog,registry['Vent'],write,sha)
manifest['input_sha256']['bc-geology.json']=sha('bc-geology.json')
manifest['input_sha256'].update({k:sha(k) for k in ('literature/pulang24.pdf','MED_export.csv','tbl_locality.csv','mrds.zip')})
manifest['supplement_sha256']=sha('supplement.gz')
manifest['output_sha256'].update({k:sha(out/k) for k in ('Vugg-Grimsel-elements.csv','Vugg-Grimsel-path.csv','Vugg-Grimsel-ratios.csv','Vugg-Machow.csv','Vugg-broth-ratios.csv','Vugg-anchor-chemistry.csv','Vugg-Naica-water.csv','Vugg-Pennines.csv','Vugg-broth-audit.csv','Vugg-copper-audit.csv','Vugg-Corrida.csv','Vugg-noble-gases.csv','Vugg-90-search.csv','Vugg-screen-inputs.csv','Vugg-screen-hits.csv','Vugg-vent-review.csv','Vugg-vent-held.csv','Vugg-paragenesis.csv','Vugg-growth-chemistry.csv','Vugg-growth-review.csv','Vugg-fluid-audit.csv','Vugg-study-localities.csv','Vugg-feldspar-family.csv')})
Path('network-manifest.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf8')
