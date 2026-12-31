// A fixed reading of the default 15 km search. Changing the comparison
// radius here never changes the map window or the original memberships.
const opRoot='https://github.com/Syntaxswine/mineral-globe/blob/main/';
const opHome='https://syntaxswine.github.io/mineral-globe/#mineral-layers/overprint/';
const opLink=(u,s)=>'<a target="_blank" rel="noopener noreferrer" href="'+esc(u)+'">'+esc(s)+' ↗</a>';
const opGuide=r=>opEvidence.guides[r.box.split(':').slice(1).join(':')];
const opModes=['Original fields','Mapped list','Similar mapped list'];
const opRules=[
  'Same mapped list, then identical original terms after removing the target. Ore and gangue stay separate.',
  'Identical mapped minerals after excluding broad labels. At least two on each record. Other source terms may differ.',
  'At least two shared mapped minerals and at least two thirds of the combined set shared. Broad labels excluded.'
];
function opOpenFit(c,back){
  const settings={...AlignmentSearch.defaults};
  function find(data){
    const r=data.rows.find(v=>v.box===c.box&&v.mineral===c.mineral&&v.parent===null);
    if(!r||r.n!==c.n)return openDialog('Recheck this window','<p>The current network differs from the field register.</p>');
    alignRequest({type:'aligned',index:r.i,box:r.box,key:r.key,history:false},'Opening source records…',
      d=>alignmentDetail(r,d,data,back));
  }
  const cache=alignCache[0];
  if(cache&&Object.entries(settings).every(([k,v])=>cache.settings[k]===v))find(cache);
  else alignRequest({type:'align',history:false,settings},'Replaying the worldwide search on the globe…',find);
}
function opPlot(c,links){
  const project=Minerals.projector(c.lon,c.lat);
  const xy=p=>{const [x,y]=project(...p);return [150+x*9,150-y*9];};
  const dot=(p,color,kind)=>{
    const [x,y]=xy(p);
    return kind?'<rect x="'+(x-4)+'" y="'+(y-4)+'" width="8" height="8" fill="none" stroke="'+color+'" stroke-width="2"/>':
      '<circle cx="'+x+'" cy="'+y+'" r="3.3" fill="'+color+'" stroke="#0b1922"/>';
  };
  return '<svg class="opPlot" viewBox="0 0 300 300" role="img" aria-label="North up, 15 kilometre radius. '+c.n+' reported positions and '+links.length+' matched links.">'+
    '<circle cx="150" cy="150" r="135" fill="#122534" stroke="#547183"/><path d="M15 150H285M150 15V285" stroke="#304555"/>'+
    '<g fill="none" stroke="#314b5e" stroke-dasharray="2 4"><circle cx="150" cy="150" r="45"/><circle cx="150" cy="150" r="90"/></g>'+
    links.map(([a,b])=>'<path stroke="#ffb468" stroke-width="1.6" d="M'+xy(a[4])+'L'+xy(b[4])+'"/>').join('')+
    c.positions.map(p=>dot(p,'#65e9d0')).join('')+links.map(([a,b])=>dot(b[4],'#ffc186',true)).join('')+
    '<g fill="#e1eef6" font-size="13"><text x="14" y="24">N ↑</text><text x="70" y="283">5 km</text></g><path d="M18 276v7m0-3h45m0-4v7" stroke="#e1eef6"/></svg>';
}
function opStudy(c,links){
  const district=opGuide(c),named=c.positions.length;
  const same=opCases.filter(t=>c!==t&&c.ids.join()===t.ids.join());
  const rec=t=>{
    const a=c.source==='MED'&&opEvidence.alaska[t[0]];
    const url=host.url(t[2]);
    return '<div>'+(/^https?:/.test(url)?opLink(url,t[6]||t[0]):esc(t[6]))+
      '<small>'+esc(c.source+' '+t[0])+' · row '+t[1]+' · '+esc(t[5].join(', ').replaceAll('_',' '))+'</small>'+
      (a?'<small>'+opLink(a[4],a[0]+' · p. '+a[1])+' · '+esc(a[2])+'<br>'+esc(a[3])+'</small>':'')+'</div>';
  };
  const refs=links.map(([a,b,km])=>'<div class="opEdge"><b>'+km.toFixed(3)+' km</b><section><strong>● Lists '+esc(c.mineral)+'</strong>'+rec(a)+'</section><section><strong>□ Unlisted</strong>'+rec(b)+'</section></div>').join('');
  const gem=c.faultN?c.faultN+' of '+named+' listed positions within 15 km of a mapped active trace. Nearest '+c.nearest[0]+' km · GEM feature '+c.nearest[1]+' · '+c.source+' '+c.nearest[2]+'.':'No mapped active trace within 15 km of a listed position in this edition.';
  const strata=['missing','unconsolidated sediments','basic volcanics','siliciclastics','basic plutonics','mixed sediments','carbonates','acid volcanics','metamorphics','acid plutonics','intermediate volcanics','water','pyroclastics','intermediate plutonics','evaporites','undefined','ice'];
  const loss=c.lost.length?c.lost.length+' of '+c.tested+' repeated lists break the fit when withheld individually.':c.tested?'The shape survives removing each repeated list in turn.':'No repeated primary list to withhold.';
  return '<div class="opSplit"><div>'+opPlot(c,links)+'<div class="opKey">● Listed &nbsp; <b>□ Matched, unlisted</b></div></div><section>'+
    '<small>'+esc(c.tag+' · '+c.source+' · '+c.box)+'</small><h3>'+esc(c.mineral)+'</h3><b>'+esc(district.place)+'</b>'+
    '<p>'+named+' of '+c.total+' positions · '+c.type+'<br>'+c.span.toFixed(2)+' × '+c.width.toFixed(2)+' km</p>'+
    '<button id="opMap" class="primary">Inspect fit &amp; globe →</button><small>Opens the original fit with omission tests and Show on globe.</small></section></div>'+
    '<p><a href="#registers/manto/windows/'+esc(c.tag)+'">Compare vein stages</a> · <a href="#registers/orebody/windows/'+esc(c.tag)+'">Check replacement textures</a> · <a href="#registers/lavra/windows/'+esc(c.tag)+'">Compare complete and mapped lists</a> · <a href="#registers/tarn/windows/'+esc(c.tag)+'">Does the same mineral contrast repeat?</a> · <a href="#registers/rutile/windows/'+esc(c.tag)+'">Do the contrasts reuse the same points?</a> · <a href="#registers/karoo/windows/'+esc(c.tag)+'">Which neighbours report a difference?</a> · <a href="#registers/facet/windows/'+esc(c.tag)+'">What changes if one record is missing?</a> · <a href="#registers/lode/areas/'+esc(c.tag)+'">Do the growth markers occur on one list?</a> · <a href="#registers/sud/stress/'+esc(c.tag)+'-asMapped">Test the spacing with shared locations removed</a> · '+(['L14','L15'].includes(c.tag)?'<a href="#registers/sud/fits/'+esc(c.tag)+'-cards">Move the Sudbury reference points and refit the band</a> · ':'')+'<a href="#registers/pine/areas/'+esc(c.tag)+'">Test what merging coordinates would add</a> · <a href="#registers/grove/areas/'+esc(c.tag)+'">Compare the Yankee growth markers</a> · <a href="#registers/agder/cases/'+esc(c.tag)+'">Check Norwegian heritage coverage</a> · <a href="#registers/suomi/cases/'+esc(c.tag)+'">Check for reused locations</a> · <a href="#registers/emirates/transects/'+esc(c.tag)+'">Refit without each matched pair</a> · <a href="#registers/scarp/bands/'+esc(c.tag)+'">Test location uncertainty</a> · <a href="#registers/ghat/windows/'+esc(c.tag)+'">What would a quarry traverse reveal?</a>'+(c.tag==='L34'?' · <a href="#registers/agder/plans/226649-1">Three Frøyså cuts in one outline</a>':'')+'</p>'+
    '<h3>'+links.length+' matched '+(links.length===1?'pair':'pairs')+' in this window</h3>'+
    (refs||'<p>No comparable pair at these settings. A short list, shared coordinates or insufficient neighbours can prevent a match.</p>')+
    (links.length?'<p class="opMuted">Lists describe localities. An unlisted mineral may be present. Two points can be parts of one working.</p>':'')+
    '<div class="opNote"><h3>Geological reading</h3><p>'+esc(district.reading)+'</p><p><b>Next test</b> &nbsp;'+esc(district.ask)+'</p>'+opLink(district.url,district.ref)+'</div>'+
    opStrict(c.tag)+opExtra(c.tag)+opTrial(c)+
    '<details class="opChecks"><summary>Reporting, map context and uncertainty</summary>'+
    '<p>Requiring ≥3 mapped layers leaves '+c.richer+' of '+named+' positions. '+esc(({few:'Too few for a fit',gap:'The remaining gap is too wide',line:'Line retained or recovered',band:'Band retained or recovered'})[c.refit]||c.refit)+'.</p>'+
    '<p>'+c.families+' distinct primary lists. '+esc(loss)+' '+(same.length?'Identical positions in '+esc(same.map(v=>v.tag+' '+v.mineral).join(', '))+'.':'')+'</p>'+
    '<p>Shuffle the target labels within each mapped list length. '+c.movable+' of '+named+' positives can move. '+c.narrow+' of 999 draws still fit at least as slender a shape. The windows were selected for shape in advance. This is a sensitivity check only.</p>'+
    '<p>'+esc(gem)+' Coverage is incomplete. Older structures can be missing and recent faults can postdate the mineralisation.</p>'+
    '<p>GLiM at 0.5° · '+esc(c.rocks.map(k=>strata[Math.max(0,k)]).join(', '))+'. Regional cells cannot identify a specimen host.</p>'+
    '<p>'+opLink(opRoot+'Vugg-Overprint-context.csv','GEM and GLiM lookups')+' · '+opLink(opRoot+'Vugg-Overprint-original.csv','All original matches')+'</p></details>'+
    (c.tag==='L10'?'<p>'+opLink('https://syntaxswine.github.io/mineral-globe/#registers/oam/pairs/71','Dwyer and the roadcut · check the survey positions')+'</p>':'')+
    '<p>'+opLink(opHome+c.tag,'Link to this case')+' · '+opLink(opRoot+'Vugg-Overprint.md','Sources and methods')+'</p>';
}
function opTrial(c){
  const t=c.trial;
  if(!t)return '';
  return '<div class="opNote"><h3>What if one report changes?</h3><p>'+esc(t.reason)+' · MED '+esc(t.code)+
    '</p><p>'+c.n+' → '+t.n+' positions. The '+esc(t.state)+' remains, '+t.span.toFixed(2)+' × '+t.width.toFixed(2)+
    ' km. Only this fit was recomputed. Pair counts and catalogue entries above remain as published.</p>'+
    opLink(opRoot+'Vugg-Overprint-trials.csv','Four one-record trials')+'</div>';
}
function opStrict(tag){
  const pairs={L01:[28,29],L02:[38],L06:[68],L13:[83],L37:[110],L45:[137]}[tag]
  if(!pairs)return ''
  return '<div class="opNote"><h3>Same background list</h3><p>Does the difference survive a check of both sources?</p>'+
   pairs.map(i=>opLink('#registers/tanami/pairs/'+i,'Compare pair '+i)).join(' · ')+'</div>'
}
function opExtra(tag){
  if(tag==='L16')return '<div class="opNote"><h3>Which rock contains the zoisite?</h3><p>At Burgegg a report lists fissure minerals. At Gupper the marble section and the remaining pegmatite tell different stories. At Fürpaß the host rock itself contains abundant zoisite. These three entries cannot trace a single later event.</p>'+
    opLink('#registers/matra/koralpe/42330','Check the 15 records and quarry descriptions')+' · '+opLink('#registers/iris/koralpe/247509','Compare the Austrian survey')+' · '+opLink('#registers/matra/modes/4','Compare four rock compositions')+'</div>';
  if(['L01','L06','L34'].includes(tag)){
    const rows=opEvidence.iveland.filter(v=>v.candidate===tag);
    const about={
      L01:'At Skripeland 1 the survey names zircon where the catalogue omits it. At Landås 1 a younger dike cuts an older one. A location can contain more than one generation.',
      L06:'Ertveit 4 and 5 are about 20 m apart in the survey and 57 m on the map. Only the first description mentions euxenite and monazite. The second exposure was small. The paper gives no Ce determination for this pair.',
      L34:'Two photographs document partial beryl replacement. At Landås 1 the caption names a garnet missing from the list. At Skripeland 1 only the core was partly replaced. This does not establish a regional garnet front.'
    };
    return '<div class="opNote"><h3>What survived dissolution?</h3><p>Storsynken still lists quartz. The specimen shows where some of it was lost.</p><a href="#registers/knipan/corridor/5">Inspect the five breccias</a> · <a href="#registers/knipan/cases/'+esc(tag)+'">Check N50 workings</a><h3>Inside the 1935 survey</h3><p>'+esc(about[tag])+'</p>'+
      '<details class="opChecks"><summary>Read '+rows.length+' passages · H. Bjørlykke</summary>'+
      rows.map(r=>'<p>'+opLink(r.url,r.locator+' · p. '+r.printed_page)+
        (r.med_code?'<small>MED '+r.med_code+' · row '+r.med_row+' · '+esc(r.med_status)+'</small>':'')+
        esc(r.observation)+' '+esc(r.scope)+'</p>').join('')+'</details>'+
      opLink(opRoot+'Vugg-Overprint-Iveland.csv','Page register')+'</div>';
  }
  if(tag==='L38'||tag==='L39')return '<p><a href="#registers/craie/lists/294777">Compare the 23 lists</a> · All nine positives describe beach or creek alluvials. The twelve Groix lists omit staurolite. A <a href="#registers/craie/sands/1">separate beach survey</a> reports it in 34 of 38 samples. Sampling and transport can produce a band without a later growth event.</p>';
  if(tag==='L22'||tag==='L49')return '<p><a href="#registers/attica/lists/1935">Compare the 38 lists</a> · Eight include both minerals. <a href="#registers/attica/vein/FL8012">Vein 80 sphalerite</a> records an overgrowth. No observed contact orders ankerite and epsomite.</p><p>'+opLink('https://www.sciencedirect.com/science/article/pii/S0169136826003434','Lavrion fluid inclusions')+' · Regional sphalerite study, 10–20 wt% NaCl equivalent and 120–280 °C homogenisation. No link to the generation of either mapped target.</p>';
  if(tag==='L36')return '<p>'+opLink('https://www.sciencedirect.com/science/article/pii/S0016703702014084','Tin Mountain inclusion study')+' · Primary fluid inclusions coexist with crystallised melt inclusions. Do not transfer them to the other pegmatites.</p>';
  if(tag==='L02'||tag==='L13')return '<p>'+opLink(opRoot+'Vugg-Overprint-Alaska.csv','Check all 51 Alaska page references')+' · The USGS entries and the catalogue may share the same reporting history.</p>';
  if(tag==='L06')return '<p>'+opLink('https://www.mindat.org/loc-189632.html','Quarry 1 provenance warning')+' · A general Æretveit label cannot locate a specimen in quarry 4 or 5.</p>';
  return '';
}
function opButte(){
  const u='https://www.segweb.org/Common/Uploaded%20Files/pdf/brian-j-skinner-award/2008-rusk--p307.pdf#page=';
  return '<div class="opNote"><small>SEPARATE FIELD CHECK · ELBA, MONTANA</small><h3>One district, several clocks</h3>'+
    '<p>In a 5 km window, quartz and pyrite are shared. Chalcocite adds 28 exclusive positions and rhodochrosite 18. Neither mineral gives the time of the other.</p>'+
    '<p>Weed places Poulin on the Syndicate lode. The chalcocite fractures on the previous page belong to Keegan. Silver King has several structures, and the description does not place rhodochrosite on the 250 ft face.</p>'+
    opLink('https://pubs.usgs.gov/pp/0074/report.pdf#page=178','Poulin · p. 166')+' · '+opLink('https://pubs.usgs.gov/pp/0074/report.pdf#page=266','Silver King · p. 250')+'</div>'+
    '<h3>Which vein cut which?</h3><p>Quartz and quartz–molybdenite veins commonly cut the early dark micaceous veins. A few deep intersections reverse that order. Gray sericitic veins cut earlier classes. Main Stage cuts the earlier veins.</p>'+
    '<p>'+opLink(u+8,'Rusk et al. · Table 1')+' · '+opLink(opRoot+'Vugg-Butte-growth.csv','Ten scoped relationships')+'</p>'+
    '<h3>Fluid populations</h3><p>Six summaries cover 4,171 counted inclusions. Ranges are unpaired. B20(MS) mixes primary and secondary material.</p>'+
    '<div class="opTable"><table><thead><tr><th>Type</th><th>Count</th><th>Th °C</th><th>Salt wt%</th><th>CO₂ mol%</th></tr></thead><tbody>'+
    butteStudy.groups.map(([n,k,a,b,s,t,g])=>'<tr>'+[n,k,a+'–'+b,s+'–'+t,g].map(v=>'<td>'+esc(v)+'</td>').join('')+'</tr>').join('')+'</tbody></table></div>'+
    '<p>Salt as NaCl equivalent. The CO₂ values use the CO₂–H₂O basis. Homogenisation depends on phase. '+opLink(u+16,'Table 3 · p. 322')+'</p>'+
    '<h3>Same inclusion, two CO₂ estimates</h3><p>Raman measurement in teal, ICE calculation in amber. Each connector follows one digitised mark in Figure 9. No mark carries a mine ID.</p>'+
    '<div class="opDeltas">'+butteStudy.pairs.map(([a,b],i)=>'<div><span>F9-'+(i+1)+'</span><i><em style="left:'+10*Math.min(a,b)+'%;width:'+10*Math.abs(a-b)+'%"></em><b style="left:'+a*10+'%"></b><b style="left:'+b*10+'%"></b></i><strong>'+a.toFixed(2)+' / '+b.toFixed(2)+'</strong></div>').join('')+'</div>'+
    '<p>0–10 mol% CO₂. Eight of 13 marks differ by at most one percentage point. Plot readings are approximate. '+opLink(u+14,'Figure 9 · p. 320')+'</p>'+
    '<div class="opNote"><b>What would decide it?</b><p>Trace one named vein at comparable depth through a single host. Identify crosscutting quartz generations before selecting primary inclusions in each.</p>'+
    opLink(opRoot+'Vugg-Butte.md','Plans, samples and calculation')+'</div><button id="opMine">Open Silver King on globe</button>';
}
function opSalau(){
  const s=pyreneesStudy;
  const toggle=(key,label,on)=>'<button id="'+key+'" aria-pressed="'+on+'">'+label+'</button>';
  return '<div class="opNote"><small>SEPARATE FIELD CHECK · SALAU, FRENCH PYRENEES</small>'+
    '<h3>What puts this cement second?</h3><p>A crystal must break before another mineral can fill the gaps. Compare two examples from polished sections.</p></div>'+
    '<div class="seg opSpecimen">'+toggle('opSc','6c · Scheelite',true)+toggle('opAs','6d · Arsenopyrite',false)+'</div>'+
    '<div id="opRelation" aria-live="polite"></div>'+
    '<small>Conceptual section · colours distinguish roles. Shapes, proportions and spacing are illustrative.</small>'+
    opLink(s.growth,'Poitrenaud et al. · figures 3, 5 and 6')+' · '+opLink(opRoot+'Vugg-Pyrenees-evidence.csv','Caption evidence')+
    '<h3>Can the fluids date that break?</h3><p>Two centre readings from quartz along the F1 fault at Véronique, level 1230 have opposite CO₂ and CH₄ proportions. The paper gives no measured link from either inclusion to these contacts.</p>'+
    '<div class="opTable"><table><thead><tr><th>Reading</th><th>CO₂</th><th>CH₄</th><th>Sum · 5 species</th></tr></thead><tbody>'+
    s.gases.filter(a=>a[1]==='centre'&&a[3]).map(([id,,v,t])=>'<tr>'+[id,v[1],v[2],t].map(a=>'<td>'+esc(a)+'</td>').join('')+'</tr>').join('')+
    '</tbody></table></div><p>Mol % · provisional text transcription. Five cells across the full six readings are unreadable. '+opLink(s.thermal,'Table 5, p. 1202')+'</p>'+
    '<div class="opNote"><b>What would decide it?</b><p>Find quartz growth zones visibly cut by the breccia and quartz sealing it. Compare primary inclusions in each zone and check for later fracture trails. Verify the original analytical sheet first.</p>'+
    opLink(opRoot+'Vugg-Pyrenees.md','Locations, uncertainty and next sources')+'</div>'+
    '<button id="opMine">Salau · compare all six readings</button>';
}
function opContact(arsenic){
  $('opAs').setAttribute('aria-pressed',String(arsenic));
  $('opSc').setAttribute('aria-pressed',String(!arsenic));
  const early=arsenic?'Arsenopyrite':'Coarse scheelite';
  const late=arsenic?'Chalcopyrite and pyrrhotite':'Pyrrhotite';
  $('opRelation').innerHTML='<svg viewBox="0 0 360 111" role="img" aria-label="'+early+' fragments surrounded by '+late+' cement">'+
    '<rect x="1" y="4" width="358" height="104" rx="9" fill="#c7804e"/>'+
    '<g fill="#103845" stroke="#91eadf" stroke-width="2">'+
    (arsenic?'<path d="M11 71L76 13 66 41 88 65 36 85Z"/><path d="M93 13L137 39 98 59 79 38Z"/>'+
      '<path d="M66 93L129 59 146 81 99 99Z"/><path d="M149 47L199 14 214 41 170 70Z"/>'+
      '<path d="M184 79L221 52 238 74 210 97Z"/><path d="M216 13L276 43 250 66Z"/>'+
      '<path d="M255 85L289 44 313 55 294 96Z"/><path d="M289 35L323 12 347 51Z"/><path d="M310 96L326 60 346 67Z"/>':
    '<path d="M13 33L60 14 111 19 90 57 50 62 16 51Z"/>'+
    '<path d="M20 64L48 73 89 69 99 93 30 98Z"/><path d="M128 21L164 12 210 28 169 50 107 58Z"/>'+
    '<path d="M103 71L154 62 178 70 162 98 117 95Z"/><path d="M181 56L226 26 245 42 242 91 181 98 193 72Z"/>'+
    '<path d="M253 15L307 14 346 33 320 57 268 52Z"/><path d="M259 64L321 68 346 50 342 95 274 99Z"/>')+'</g></svg>'+
    '<div class="opKey"><b>'+early+' fragments</b> → <strong>'+late+' cement</strong></div><p>'+
    (arsenic?'The enclosed fragments predate both sulfides. This caption leaves the order between the two cements open.':
      'Coarse scheelite broke before this pyrrhotite filled the gaps. Other pyrrhotite in the deposit may belong to a different generation.')+'</p>';
}
function overprint(tag='L06',mode=0,km=5,only=false){
  const salau=tag==='Salau',study=tag==='Butte'||salau;
  const pairs=r=>r.trials[km][mode];
  const available=opCases.filter(r=>pairs(r).length);
  if(!available.length)only=false;
  const cases=only?available:opCases;
  const c=cases.find(t=>t.tag===tag)||cases[0];
  const option=(value,label,active)=>'<option value="'+value+'"'+(active?' selected':'')+'>'+esc(label)+'</option>';
  openDialog('Overprint study','<div id="opStudy"><div class="seg"><button id="opScreen" aria-pressed="'+!study+'">54 candidates</button><button id="opStages" aria-pressed="'+(study&&!salau)+'">Butte · growth &amp; fluids</button><button id="opSalau" aria-pressed="'+salau+'">Salau · textures</button></div>'+
    (salau?opSalau():study?opButte():'<p>Where do comparable lists differ by one mineral? Compare distinct positions in the same source. Each can be used once per case.</p>'+
    '<div class="opControls"><label>Compare<select id="opMode">'+opModes.map((m,i)=>option(i,m,i===mode)).join('')+'</select></label>'+
    '<label>Within<select id="opKm">'+[1,2,5].map(n=>option(n,n+' km',n===km)).join('')+'</select></label></div>'+
    '<small>'+opRules[mode]+'</small><div class="row spread"><strong id="opCount">'+available.length+' of 54 cases · '+available.reduce((s,v)=>s+pairs(v).length,0)+' pairs</strong>'+
    '<label><input type="checkbox" id="opOnly" '+(only?'checked':'')+'> Pairs only</label></div>'+
    '<div class="opPicker"><button id="opPrev" aria-label="Previous case">‹</button><select id="opCase" aria-label="Candidate">'+cases.map(v=>option(v.tag,v.tag+' · '+v.mineral+' · '+opGuide(v).place+(pairs(v).length?' ('+pairs(v).length+')':''),c===v)).join('')+'</select><button id="opNext" aria-label="Next case">›</button></div>'+
    opStudy(c,pairs(c))+'<p><a href="#registers/suomi/contrast/38">See how two late fluids differ in one Finnish specimen</a></p><button id="opCsv">Save 54 cases at these settings</button>')+'</div>');
  $('opStages').onclick=()=>overprint('Butte',mode,km,only);
  $('opSalau').onclick=()=>overprint('Salau',mode,km,only);
  $('opScreen').onclick=()=>overprint(opLast,mode,km,only);
  if(study){
    if(salau){
      opContact(false);
      $('opAs').onclick=()=>opContact(true);
      $('opSc').onclick=()=>opContact(false);
    }
    $('opMine').onclick=()=>{dialog.close();host.mine(salau?'SLA-1':'10014477');};
    return;
  }
  opLast=c.tag;
  const change=(id,newTag=c.tag)=>{
    overprint(newTag,+$('opMode').value,+$('opKm').value,$('opOnly').checked);
    $(id).focus({preventScroll:true});
  };
  for(const k of ['opMode','opKm','opOnly'])$(k).onchange=()=>change(k);
  $('opCase').onchange=e=>change('opCase',e.target.value);
  for(const [k,n]of [['opPrev',-1],['opNext',1]])$(k).onclick=()=>change(k,cases[(cases.indexOf(c)+n+cases.length)%cases.length].tag);
  $('opMap').onclick=()=>opOpenFit(c,()=>overprint(c.tag,mode,km,only));
  $('opCsv').onclick=()=>exportMineralTable([['Case','Source','Window','Target','District','Rule','Within km','Pairs','Listed / unlisted codes','Next test','Reference','Open'],
    ...opCases.map(v=>[v.tag,v.source,v.box,v.mineral,opGuide(v).place,opModes[mode],km,pairs(v).length,pairs(v).map(([a,b])=>a[0]+' / '+b[0]).join(' | '),opGuide(v).ask,opGuide(v).url,opHome+v.tag])],'overprint-cases.csv');
}
let opLast='L06';
