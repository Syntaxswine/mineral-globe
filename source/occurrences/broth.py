"""Audit the pinned initial state. Keep studies, samples, controls and water separate."""
from collections import defaultdict
import json
from pathlib import Path

# Explicit locality matches. No automatic inference from country or nearby coordinates.
scopes={
 'naica_geothermal':('Naica07','Cave of Crystals · primary growth bands','10111567 10181941'),
 'grimsel_alpine_cleft':('Gerstenegg','Grimsel · Zinggenstock opening, Gerstenegg chemistry, Oberaar salinity',''),
 'reactivated_fluorite_vein':('PennineAlston','Regional analogue · Alston Block, multiple workings. Weardale-style scenario.',''),
 'deccan_zeolite':('min9060351','Regional analogue · Savda quarry complex, distinct from Nashik. Late apophyllite only.',''),
 'supergene_oxidation':('tsumeb','Same mine · second oxidation zone. Check the intended zone separately.','10304790')}
mine_refs={'gem_pegmatite':'10066479','jeffrey_mine':'10230083','elmwood':'10026426','porphyry':'COM00133.00'}
def build(catalog,registry,rows,write):
    studies=list(rows('Vugg-inclusions.csv'))
    index={(v['source'],v['locator']):i for i,v in enumerate(studies)}
    assert list(index)==[(a[1],a[2]) for a in catalog['trapped']]
    candidates=defaultdict(list)
    for i,v in enumerate(studies):
        if v['reporting_level']=='pooled hosts':continue
        for field,col,unit in [('T_C','Th_reported_C','°C Th'),('salinity','salinity_reported','wt% NaCl eq.')]:
            if v[col] and any(ch.isdigit() for ch in v[col]):
                candidates[v['vugg_id'],field].append([i,v[col],unit,'Thermometry'])
    for cell in rows('Vugg-inclusion-chemistry.csv'):
        role=cell['evidence_type']
        if role not in ('elemental analysis','bulk ions','brine summary','crush leachate') or cell['qualifier']!='reported':continue
        i=index[cell['source'],cell['locator']]
        if studies[i]['reporting_level']=='pooled hosts':continue
        assert cell['numeric_value'] and cell['vugg_id']==studies[i]['vugg_id']
        candidates[cell['vugg_id'],cell['analyte']].append([i,cell['reported_text'],cell['unit'],role])
    water=defaultdict(list)
    for v in rows('Vugg-Naica-water.csv'):water[v['analyte']].append(v)
    revision=json.loads(Path('scenario-source.json').read_bytes())['rev']
    base='https://github.com/Syntaxswine/Vugg-Simulator/blob/'+revision+'/'
    units=base+'js/20a-chemistry-activity.ts#L231-L262'
    results={}
    audit=[]
    paired=[]
    selected={i for group in [*mine_refs.values(),*(v[2] for v in scopes.values())] for i in group.split()}
    mapped={v['id']:v['name'] for v in rows('Vugg-mines.csv') if v['id'] in selected}
    # Read directly from the same pinned state used for the Vugg-broths export.
    for scenario,recipe in catalog['scenarios'].items():
        source,scope,ids=scopes.get(scenario,('','No study assigned to this scenario locality.',mine_refs.get(scenario,'')))
        targets=recipe.get('expects_species') or []
        initial=recipe['initial']
        fields={'T_C':initial.get('temperature_C'),'pressure_kbar':initial.get('pressure_kbar'),**initial['fluid']}
        review=[]
        for field,model in fields.items():
            hits=[];context=[]
            is_control=type(model) in (str,bool)
            for host in targets:
                for evidence in candidates[host,field]:
                    v=studies[evidence[0]]
                    if source=='Gerstenegg' and v['source'] in ('Zingg25','Oberaar25'):
                        if v['source']=='Oberaar25' and field=='salinity':hits.append(evidence)
                        continue
                    if v['source']==source and (source!='min9060351' or host=='apophyllite'):
                        hits.append(evidence)
                    elif evidence[3]!='crush leachate' and v['source']!=source:
                        context.append(evidence)
            # Deterministic examples. Never average across measurements, hosts, methods or sites.
            context.sort(key=lambda a:(studies[a[0]]['classification']!='primary',studies[a[0]]['country'] in ('United States','Unspecified'),a[0]))
            cells=water.get(field,[]) if source=='Naica07' else []
            converted=round(model/10,6) if field=='salinity' and type(model) in (float,int) else ''
            if is_control:
                status='Control'
                note='Model setting outside the chemical comparison.'
            elif source=='Gerstenegg' and field in ('T_C','pressure_kbar'):
                i=index['Zingg25','Tables 2, 5 · Z1']
                obs,unit=('450 ± 15','°C') if field=='T_C' else ('440 ± 20','MPa')
                assert obs in studies[i]['observation'] and float(obs.split()[0])==round(model*(100 if field=='pressure_kbar' else 1),8)
                hits=[[i,obs,unit,'Formation estimate']]
                status='Opening supported'
                note='Gnos et al. Table 5 · Zinggenstock Z1. The initial setting matches the central formation estimate. 4.4 kbar equals 440 MPa. The 200 °C homogenization measurement is a different quantity.'
            elif source=='Gerstenegg' and field=='salinity':
                assert len(hits)==4 and converted==.2
                status='Unit conflict'
                note='Scenario text gives ~1–3 wt%. The activity calculation implies 0.2 wt%. The younger Oberaar cleft gives 2.89–9.21 wt% equivalent. Z1 reports mol%, which cannot be compared directly.'
            elif source=='Naica07' and field=='T_C':
                assert len(hits)==31 and all(studies[h[0]]['classification']=='primary' for h in hits)
                status='Consistent' if 47<=model<=61 else 'Outside range'
                note='Authors infer growth near 54 ± 7 °C without pressure correction (p. 6). DR2 lists 31 heating results. Compare the initial setting only.'
            elif source=='Naica07' and field=='salinity':
                assert len(hits)==1 and hits[0][1]=='0.31–1.9 mass % NaCl'
                status='Consistent' if .31<=converted<=1.9 else 'Outside range'
                note='DR9a reports 0.31–1.9 mass % NaCl from freezing 33 inclusions. Conditional on the Vugg water-activity conversion. The two experiments used different fragments.'
            elif hits and field in ('T_C','salinity'):
                status='Indirect'
                note={'tsumeb':'Wulfenite heating was not repeatable. The oxidation zone and starting temperature may differ.',
                      'min9060351':'Savda JAL-13D apophyllite. Necking reported. Text and Table 5 disagree on ice melting. Earlier calcite readings excluded.',
                      'PennineAlston':'ESM 3 gives host ranges across the Alston Block. They have no per-sample keys to ESM 1.',
                      'Gerstenegg':'Quartz trails are ordered only within each series. No growth-stage assignment.'}[source]
                if field=='T_C':note+=' Homogenization temperature alone cannot establish the initial temperature.'
            elif hits and source=='PennineAlston':
                status='Indirect'
                note='Crush-leach extract as analysed. Dilution and mixed trapping times preclude a dissolved concentration comparison. Askrigg excluded.'
            elif hits and source=='Gerstenegg':
                assert all(x[3]=='elemental analysis' and x[2]=='ppm' for x in hits)
                status='Review zero' if model==0 and any(float(x[1])>0 for x in hits) else 'Measured label'
                note='Quartz assemblage averages in ppm. The two menus overlap on B trails. Label presence only. No proof of the starting amount or generation.'
            elif cells:
                status='Mine water'
                note='DR4 mine water collected in 1976–2003. Depth and year identify each sample. Modern water and trapped cave fluid have different histories.'
                if field=='pH':note+=' Measured at 20 °C.'
            elif source=='Gerstenegg' and field=='Na':
                status='Excluded'
                note='Na served as an internal standard. It cannot independently validate the sodium setting.'
            elif field=='pressure_kbar':
                status='Unknown'
                note='No matched trapping pressure. Mine depth alone is insufficient.'
            elif source=='Naica07' and field in ('S','CO3'):
                status='Excluded'
                note='DR4 reports '+('sulfate in mine water. Sulfur species are unresolved.' if field=='S' else 'alkalinity as CaCO3. It does not quantify dissolved carbonate ion.')
            elif context:
                status='Other sites'
                note='A target mineral has analogous data elsewhere. No reviewed link to this recipe locality and stage.'
            else:
                status='Unknown'
                note='No eligible match in this review. Missing measurements cannot establish zero.'
            # Per-row ratios cancel a common concentration scale. Never join fragments,
            # element menus or different host minerals to fill a missing denominator.
            ratios=[]
            denominator={'Gerstenegg':'Ca','PennineAlston':'Na'}.get(source)
            if (source,field) in [('Gerstenegg','K'),('Gerstenegg','Cl'),('Gerstenegg','Mg'),('Gerstenegg','Sr'),('PennineAlston','K'),('PennineAlston','Cl')]:
                reference=fields[denominator]
                assert reference>0
                for i,raw,unit,role in hits:
                    v=studies[i]
                    matches=[x for x in candidates[v['vugg_id'],denominator] if x[0]==i and x[2:]==[unit,role]]
                    if not matches:continue
                    other,=matches
                    if float(other[1])<=0:continue
                    value=float(raw)/float(other[1])
                    ratios.append([i,value])
                    paired.append([scenario,revision,source,v['locator'],v['sample'],v['vugg_id'],field,denominator,model,reference,model/reference,raw,other[1],unit,value,
                        role,'Regional comparison only. Assemblage averages or pooled extracts. No stage or dose validation.',v['source_url'],registry[source]['files'][0]['sha256']])
                assert ratios
                status='Ratio outside' if not min(t[1] for t in ratios)<=model/reference<=max(t[1] for t in ratios) else 'Ratio inside'
            example=(hits or context or [None])[0] if not cells and status not in ('Excluded','Control') else None
            v=studies[example[0]] if example else {}
            printed=example[1] if example else ' | '.join(c['depth_m_year']+' '+c['printed'] for c in cells)
            src=v.get('source','Naica07' if cells else 'Gerstenegg' if status=='Excluded' and source=='Gerstenegg' else 'Naica07' if status=='Excluded' else '')
            meta=registry.get(src,{})
            loc=v.get('locator','Table DR4 p. 11' if src=='Naica07' else 'pp. 32–33, 67' if src=='Gerstenegg' else '')
            unit=example[2] if example else cells[0]['unit'] if cells else ''
            audit.append([scenario,revision,' | '.join(targets),field,model,converted,units if converted!='' else '',status,scope,src if hits else source,
                len(hits),len(cells),len(context),src,loc,v.get('vugg_id',''),v.get('sample',''),v.get('classification',''),v.get('method',''),printed,unit,
                note,meta.get('url',''),' | '.join(f['sha256'] for f in meta.get('files',[])),ids])
            review.append(dict(field=field,ratios=ratios,denominator=denominator,model=model,status=status,note=note,converted=converted,hits=hits,
                context=len(context),example=example,water=[[c['depth_m_year'],c['printed'],c['unit']] for c in cells]))
        assert len(review)==len(fields)
        results[scenario]=dict(source=source,scope=scope,mines=[[i,mapped[i]] for i in ids.split()],rows=review)
    write('Vugg-broth-ratios.csv','scenario revision study locator sample host numerator denominator model_a model_b model_ratio reported_a reported_b common_unit reported_ratio method limitation citation sha256',paired)
    write('Vugg-broth-audit.csv','scenario revision target_hosts initial_field model_value activity_proxy_wt_pct conversion_source finding locality_scope scoped_study scoped_fields mine_water_fields other_study_fields example_source example_locator example_host example_sample classification method example_or_water_values unit limitation citation source_sha256 mine_reference_ids',audit)
    return dict(revision=revision,units=units,recipes=results)
