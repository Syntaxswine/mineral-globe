// The coverage denominator is public source records. Coordinates never join samples.
const mineResearch=(()=>{
 const docs='https://github.com/Syntaxswine/mineral-globe/blob/main/'
 const button=(id,name)=>'<button class="inlineButton" id="'+id+'">'+esc(name)+'</button>'
 const num=n=>n.toLocaleString('en-US')
 function district(data){
  const cells=data.quarryField.district
  const keys=[...new Set(cells.map(r=>r.sample))]
  const lake=(code,other)=>{
   const profile=cells.filter(r=>r.sample===code)
   const val=f=>profile.find(r=>r.field===f).printed
   const prior=f=>data.lakes.find(r=>r.sample===other&&r.field===f).printed
   return '<article><strong>'+esc(profile[0].location)+' · '+code+'</strong><p>Dissertation · pH '+val('pH')+' · sulfate '+val('SO4')+' mg/L<br>2018 paper · '+other+' · pH '+prior('pH')+' · sulfate '+prior('SO4')+' mg/L</p></article>'
  }
  return '<details id="bkWaters"><summary>Trace the two pits and nine water samples · 2020 thesis</summary>'+
   '<p>Chechel gives sample codes for both slopes. The samples differ from those printed in 2018. The codes alone cannot establish a date sequence or identify pit 18.</p>'+
   lake('БК-15-8','1-В')+lake('БК-02-12','1-С')+
   '<p>Review needed · 211 numerical values from indexed text. The full PDF mirror returned HTTP 410. An original page check is still needed. These are district waters. No quartz inclusion is linked.</p>'+
   keys.map(key=>{
    const sample=cells.filter(r=>r.sample===key)
    return '<details><summary>'+esc(key+' · '+sample[0].location)+'</summary>'+
     [0,13].map(j=>'<p><b>Table '+sample[j].table+' · '+(j?'trace elements':'water properties')+'</b></p><small>'+
      sample.slice(j,j===0?13:28).map(c=>esc(c.field+' '+c.printed+(c.value?' '+c.unit:''))).join(' · ')+'</small>').join('')+'</details>'
   }).join('')+'<p>Dash means not determined. The flag н.о. is retained without a numerical value. Methods are described for the study in §1.2.</p>'+
   link(docs+'Vugg-Shore-district.csv','Inspect the sample and table indices')+'</details>'
 }
 function countries(data,back){
  const all=data.world, base=all.filter(r=>r.code!=='XK'),count=k=>base.filter(r=>r[k]).length
  display('Mine coverage','<div class="mineDirectory atlasAudit"><div class="mineActions">'+button('gapBack','← Mine search')+
   button('findReports','Search 2024 yearbook ↗')+footprintView.browse+button('ivGo','Ivigtut fluids ↗')+'</div>'+
   '<h3>Three views of public coverage</h3><div class="worldTotals">'+
   [['public_records','Source labels'],['point_records','Map interiors'],['yearbook_ids','Yearbook IDs']].map(([key,t])=>'<div><strong>'+count(key)+' / 249</strong><small>'+t+'</small></div>').join('')+'</div>'+
   '<p>Counts overlap. A blank means no evidence in that view. Kosovo (XK) appears separately from the 249 reference labels. No country is certified complete. All three simplified map hits in Monaco lie in La Turbie, France. The boundary review keeps Monaco on the research list.</p>'+
   '<p>Tang & Werner v2 · '+num(data.foot.length)+' land footprints, including '+num(data.foot.filter(r=>!r[5].length).length)+' with no public position inside. A dump, plant or pond can have its own outline. Maus et al. v2 adds a second view with '+num(data.maus.length)+' areas. Overlapping surveys count separately. Neither changes the mine totals.</p>'+
   link(docs+'Vugg-footprint-coverage.csv','Satellite comparison by area')+
   '<details><summary>How to read the three counts</summary><p>Labels follow the inventory, sometimes a parent country. One blank label and one joint Russia–Kazakhstan entry have no single country. MRDS is historical, WU is annual production. GeoNames (GAZ) points identify named features. They still need independent review.</p>'+
   '<p>Map counts test only the first coordinate against Natural Earth 1:10m map units. '+num(data.pointUnassigned)+' records have no single listed interior. Coastlines, borders and coordinates can differ. This check leaves all original names and points intact.</p>'+
   '<p>The USGS 2024 yearbook lists facilities and groups of workings, often without a precise locality. Only reviewed positions enter the globe. The source-label button searches the current edition. Map counts always use public data. Separate openings are excluded.</p>'+
   link(docs+'Vugg-country-coverage.csv','Country register')+' · '+link(docs+'Vugg-point-review.csv','Position differences')+'</details>'+
   '<div class="mineSelectors"><input id="gapFind" aria-label="Find country or territory" placeholder="Country, territory or code"><select aria-label="Coverage" id="gapFilter"><option value="">All areas</option>'+
   ['No rows','Single inventory','Multiple inventories'].map(t=>'<option value="'+t+'">'+(t==='No rows'?'No source label':t)+' · '+all.filter(r=>r.gap===t).length+'</option>').join('')+
   '<option value="community">Community outlines, no inventory label</option><option value="landOnly">Satellite footprints, no inventory label</option><option value="gazOnly">Gazetteer labels only</option><option value="inside">Points without a source label</option><option value="new">Yearbook only</option><option value="none">Empty in all three views</option><option value="unresolved">Gaps after boundary review</option><option value="missing">Missing commodities</option></select></div><small id="gapCount"></small><div id="gapRows"></div></div>')
  $('viewFootprints').onclick=()=>back('tw:')
  $('gapBack').onclick=()=>back()
  $('findReports').onclick=()=>yearbookView.open(data,back)
  $('ivGo').onclick=()=>yearbookView.fluids(data,back)
  const norm=t=>t.normalize('NFD').replace(/\p{M}/gu,'').toLowerCase()
  const update=()=>{
   const q=norm($('gapFind').value.trim()),f=$('gapFilter').value
   const rows=all.filter(r=>{
    if(!norm([r.name,r.source_label,r.code].join(' ')).includes(q))return false
    if(f==='community')return !r.public_records&&data.osm.stats.get(r.code)?.shown
    if(f==='landOnly')return !r.public_records&&(data.tw.stats.has(r.code)||data.tw.mv.has(r.code))
    if(f==='unresolved')return !r.public_records&&!r.yearbook_ids&&(!r.point_records||r.code==='MC')
    if(f==='gazOnly')return /^GAZ [0-9]+$/.test(r.by_inventory)
    if(f==='missing')return r.no_commodity
    if(f==='inside')return !r.public_records&&r.point_records
    if(f==='new'||f==='none')return !r.public_records&&!r.point_records&&(f==='new')===!!r.yearbook_ids
    return !f||r.gap===f
   }).sort((a,b)=>a.public_records-b.public_records||a.name.localeCompare(b.name))
   const total=k=>num(rows.reduce((n,r)=>n+r[k],0))
   const records=total('public_records'),ids=total('yearbook_ids')
   $('gapCount').textContent=rows.length+(rows.length===1?' area · ':' areas · ')+records+(String(records)==='1'?' record':' records')+' by label · '+total('point_records')+' by map · '+ids+(String(ids)==='1'?' yearbook ID':' yearbook IDs')
   $('gapRows').innerHTML=rows.map(r=>'<article><strong>'+esc(r.name)+' · '+r.code+'</strong>'+
     '<div class="worldTotals">'+[['iso','public_records','by label'],['land','point_records','by map'],['yb','yearbook_ids','yearbook IDs']].map(([k,n,t])=>
      r[n]?'<button class="inlineButton" data-'+k+'="'+r.code+'">'+num(r[n])+' '+t+' ↗</button>':'<small>0 '+t+'</small>').join('')+'</div>'+
     (data.tw.mv.has(r.code)?link('#maus/'+r.code,'Maus v2 · '+num(data.tw.mv.get(r.code).all)+' outlines · '+num(data.tw.mv.get(r.code).empty)+' without a position inside')+'<br>':'')+
     (data.tw.stats.has(r.code)?'<button class="inlineButton" data-tw="'+r.code+'">'+num(data.tw.stats.get(r.code).all)+' land footprints · '+num(data.tw.stats.get(r.code).empty)+' without a position inside ↗</button>':'')+
     (data.osm.stats.has(r.code)?(data.osm.stats.get(r.code).shown?'<button class="inlineButton" data-osm="'+r.code+'">'+num(data.osm.stats.get(r.code).shown)+' community outlines ↗</button>':'')+
      '<small>'+link('https://www.openstreetmap.org/copyright','© OpenStreetMap contributors')+' · '+(data.osm.stats.get(r.code).shared?'Shared extract '+data.osm.stats.get(r.code).shared+' · '+(data.osm.heldBy[data.osm.stats.get(r.code).shared]||0)+' held across extract':data.osm.stats.get(r.code).total?(data.osm.stats.get(r.code).total-data.osm.stats.get(r.code).shown)+' held for boundary review':'No quarry polygons in this extract')+'</small>':'')+
     (discLayer.countryLink(r.code))+
     (r.code==='SA'?link('#registers/hijaz','58 historical descriptions · 3 plan references · 16 exploration holes'):'')+
     (r.code==='AL'?link('#registers/drin/history','63 historical areas · 573 extraction permits · 861 resource points'):'')+
     (r.code==='LB'?link('#registers/drin/quarries','Seven gravel quarry labels · Nabatieh extract'):'')+
     (r.code==='BH'?'<small>Two approximate quarry references around Askar. Jiddah Island remains unplaced.</small>'+link('#registers/askar','Inspect the 2017 survey'):'')+
     (r.code==='OM'?link('#registers/oman','Four quartz fluid populations · no mine assignment'):'')+
     (r.code==='CY'?link('#registers/oman/thermal','Troodos inclusions · filter by region'):'')+
     (r.code==='FO'?'<button class="inlineButton" data-faroes="1">Quarries, growth and Lopra fluids ↗</button><small>31 mapped areas · 11 points outside the generalized coast. Faroese Environment Agency, Umhvørvisstovan.</small>':'')+
     (data.pacific.some(p=>p.code===r.code)?'<button class="inlineButton" data-pacarea="'+r.code+'">Quarry accounts · '+data.pacific.filter(p=>p.code===r.code&&!p.site).length+' unplaced ↗</button>':'')+
     (r.code==='CH'?'<small>swisstopo · 1,609 point records across 11 themes. Multiple materials and faces may share one site. 29 perimeter checks.</small>'+
      link(docs+'Vugg-Swiss.csv','Screened features')+' · '+link('#mine/CHQ-80149','Lengenbach quarry'):'')+
     (r.code==='KR'?link('#registers/facet/korea','5,147 closed-mine addresses · off map'):'')+
     (r.code==='CA'?link('#registers/facet/sites','MinCan · 906 mapped histories and 41 held'):'')+
     (r.code==='AT'?link('#registers/facet/fluids/S','Compare Koralpe inclusion fluids'):'')+
     (r.code==='XK'?link('#trepca','Compare breccia fluids and carbonate growth'):'')+
     (r.code==='TT'?'<small>Mining applications only. The four linked yearbook positions are operator references.</small>'+link('#mine/TTM-10','Tumbason Road · compare editions'):'')+
     (r.code==='MU'?'<small>One property plan. None of the eight yearbook groups has a unique position.</small>'+link('#mine/MUS-1','St Julien · survey'):'')+
     (r.code==='TL'?'<small>Seven licence areas from ten awards. Individual production unknown.</small>'+link('#mine/TLM-7','Hera · inspect vertices'):'')+
     (r.code==='SJ'?'<small>© Norwegian Polar Institute · 3 mine and 24 abandoned mine symbols. Svalbard only. Jan Mayen remains unrepresented.</small>'+link('#mine/NPI-28','Pyramiden · district history'):'')+
     (r.code==='MT'?'<small class="gold">Malta · '+data.alpine.mt.pairs+' licensed quarry IDs linked to '+data.alpine.mt.valid+' valid geometries locally. CC BY-NC-ND 4.0. No licensed shapes or points included. Tal-Warda comes from an independent paper.</small>'+
      link('#registers/facet/malta','Check the quarry codes')+' · '+link(data.alpine.malta,'Source metadata')+' · '+link(docs+'source/occurrences/swiss.py','Linkage check'):'')+
     (r.code==='GM'?'<small class="gold">Wassu · a laterite quarry is documented east of the circles. The submitted coordinates land west of them. Position withheld.</small>'+link(docs+'Vugg-Fagaalu.md#wassu-in-the-gambia','Check the two bearings'):'')+
     (r.code==='AS'?'<small>One approximate platform at Faga’alu · no island-wide inventory.</small>'+link('#shore/tutuila','Trace the cut'):'')+
     (data.kafubu.americas.some(t=>t.code===r.code)?link('#registers/kafubu/americas/'+data.kafubu.americas.find(t=>t.code===r.code).key,'USGS · 2013–15')+' · ':'')+
     (data.kafubu.links.some(t=>t.code===r.code)?link('#registers/kafubu/links/'+data.kafubu.links.find(t=>t.code===r.code).facility,'African comparisons')+' · ':'')+
     (r.code==='BT'?link('#registers/paro/portal','Bhutan map and district checks')+' · ':r.code==='MN'?link('#registers/anas','Licence areas and lab checks')+' · '+link('#registers/paro/deposits','Coal mines and archive')+' · ':'')+
     (r.code==='CN'?link('#registers/qin/facilities','Compare facilities and fluid chemistry')+' · ':'')+
     (r.code==='KZ'?link('#registers/kalba/sites','Compare plans and fluids')+' · ':'')+
     (r.code==='ZA'?link('#registers/azzer/diamonds','2005 diamond mines')+' · ':'')+
     (r.code==='MA'?link('#registers/azzer/gas','Bou Azzer fluids')+' · ':'')+
     (r.code==='ZM'?link('#registers/kafubu/fluids','Emerald spectra')+' · ':'')+
     (r.code==='RU'?link('#registers/kafubu/archive/Z','Bukuka shafts')+' · ':'')+
     (r.code==='DE'?link('#registers/erz/workings','Extraction surveys')+' · '+link('#registers/erz/historic','Historic areas')+' · '+link('#registers/erz/links','Yearbook'):'')+
     (r.code==='TJ'?link('#registers/erz/quartz','Pamir quartz'):'')+
     (['RU','MN'].includes(r.code)?link('#registers/erz/fluorite/'+(r.code==='RU'?'F11-6':'F10-1'),'Fluorite inclusions')+' · ':'')+
     (r.code==='NO'?link('#registers/fjord/workings','Workings · © DMF')+' · '+link('#registers/fjord/links','Yearbook review')+' · '+link('#registers/fjord/archive','Mine plans'):'')+
     (r.code==='RU'?link('#registers/fjord/archive/FM','Bukuka specimen')+' · '+link('#registers/fjord/gas','Kola quartz'):'')+
     (r.code==='MM'?link('#registers/kachin/groups','Rare earth tanks')+' · '+link('#registers/kachin/isotopes','Mawchi inclusions'):'')+
     (data.kachin.sites.some(v=>v.iso===r.code)?link('#registers/kachin/sites/'+data.kachin.sites.find(v=>v.iso===r.code).uid,'USGS SWAsia survey'):'')+
     (r.code==='NZ'?link('#registers/waikato/quarries','Quarry records and mining rights'):'')+
     (r.code==='RU'?link('#registers/waikato/history','Kalguty · workings and quartz fluids'):'')+
     (r.code==='RU'?link('#registers/baksan/timeline','Tyrnyauz · history and fluids'):'')+
     (data.baksan.sites.some(v=>v.iso===r.code)?link('#registers/baksan/sites/'+data.baksan.sites.find(v=>v.iso===r.code).uid,'USGS facility comparison'):'')+
     (r.code==='RU'?link('#registers/taiga/permits','Russian environmental reviews'):r.code==='CN'?link('#registers/taiga/local/CN-2','West Ujimqin register'):'')+
     (['MN','RU'].includes(r.code)?link('#registers/taiga/fluids/'+(r.code==='MN'?'R10-7':'R11-6-7'),'Fluorite inclusion populations'):'')+
     (data.forge.projects.some(v=>v.iso===r.code)?link('#registers/forge/projects/'+data.forge.projects.find(v=>v.iso===r.code).project,'Inspect an iron or coal project'):'')+
     (r.code==='RU'?link('#registers/chita','Chita archive and inclusion groups'):'')+
     (r.code==='ZA'?link('#registers/veld','Check survey and parent farms'):r.code==='KZ'?link('#registers/veld/licenses','Review bilingual license ledger')+'<small>Industrial points and deposit areas can differ by kilometres.</small>'+link('#registers/turgai','Review mining plans and pit evidence')+' · '+link('#registers/sary','Review Kazakh workings and fluid evidence'):'')+
     (r.code==='RO'?'<small>ANRMPSG omits precious ores and other categories. Area points are approximate.</small>'+link('#registers/carpath','Explore Romanian areas and fluid evidence'):'')+
     (r.code==='SK'?'<small>GKÚ named features and Bratislava permits are partial. See the separate reports for output.</small>'+link('#registers/tatry','Review names, parcels and production'):'')+
     (r.code==='HR'?'<small>Ministry of Economy · JISMS · 26 Dec 2026. Extraction fields include closed rights. Exploration and requests excluded.</small>'+link('#registers/adria','Review fields, scope and USGS links'):'')+
     (r.code==='SI'?'<small>GeoZS · rights, historical registers and surveyed pits. Seven missing coordinates. Coverage is incomplete.</small>'+link('#registers/sava','Compare sites, boundaries and evidence'):'')+
     (r.code==='BT'?'<small>95 surveyed area centres. Four fall across the generalized India outline. Both detailed maps place them in Bhutan.</small>'+link('#registers/druk','Review leases, output and map differences'):'')+
     (r.code==='WF'?'<small>One basalt quarry in Sigave. Separate Tuatafa permits remain unconfirmed.</small>'+link('#registers/matapu','Review the Matapu inspection'):'')+
     (r.code==='NZ'?link('#registers/qmap','Survey points and coast check')+' · '+link('#registers/hauraki','Hauraki fluids'):'')+
     (r.code==='CZ'?'<small>ČGS · mined deposits and a separate register of workings. Fourteen border checks.</small>'+link('#registers/czech','Inspect a deposit')+' · '+link('#registers/former','Review old workings'):'')+
     (r.code==='IO'?'<small>Atoll reference for reef removal by 1972.</small>'+link('#registers/diego','Read the letter'):'')+
     (r.code==='TK'?'<small>The coarse map misses the inhabited motu. Two observed and two historical areas.</small>'+link('#registers/islands','Compare survey evidence'):'')+
     (r.code==='TF'?'<small>Two historical island references. No individual pit positions.</small>'+link('#registers/islands/TFA-1','Check the phosphate history'):'')+
     (r.code==='MC'?'<small class="gold">Three map hits · La Turbie, France. Monaco still needs a source.</small>'+link(docs+'Vugg-IGN-boundaries.csv','IGN')+' · '+link(docs+'Vugg-Craie-turbie.csv','BRGM points'):'')+
     (/^GAZ [0-9]+$/.test(r.by_inventory)?'<small class="gold">GeoNames only · verify extraction and identity</small>':'')+
     '<small>'+esc(r.by_inventory)+(r.no_commodity?' · '+num(r.no_commodity)+' without commodity labels':'')+
     (r.unplaced_ids?' · '+num(r.unplaced_ids)+' yearbook IDs without positions':'')+'</small></article>').join('')
  }
  $('gapRows').onclick=e=>{
   if(e.target.dataset.faroes)return back('fo')
   if(e.target.dataset.osm)return back('osm:'+e.target.dataset.osm)
   if(e.target.dataset.pacarea)return back('pac:'+e.target.dataset.pacarea)
   const {iso,land,yb,tw}=e.target.dataset
   if(tw)back('tw:'+tw)
   if(iso)back(all.find(r=>r.code===iso).source_label)
   if(land)back('@'+land)
   if(yb)yearbookView.open(data,back,yb)
  }
  $('gapFilter').onchange=$('gapFind').oninput=update
  update()
 }
 const comparisons={'KUK-2':['10255453','NEU-612'],'KUK-3':['10304442','NEU-611']}
 function overlaps(data,m){
  const ids=comparisons[m.site]
  if(!ids)return ''
  const rad=Math.PI/180
  return '<h3>Possible overlaps · identity unresolved</h3><small>Similar names and tungsten records. Distances are to the rounded study centre. Inspect the original positions separately.</small>'+
    ids.map(id=>{
     const [x,y,name]=data.rows.find(r=>r[7]===id)
     const d=Math.sin((y-m.latitude)*rad/2)**2+Math.cos(y*rad)*Math.cos(m.latitude*rad)*Math.sin((x-m.longitude)*rad/2)**2
     const km=Math.round(12742*Math.asin(Math.sqrt(d)))
     return button('compare-'+id,name+' · '+id+' · ≈'+num(km)+' km ↗')
    }).join('')+'<br>'+link(docs+'Vugg-methods.md#kukulbey-name-checks','Check these distances')
 }
 function view(data,code,back){
  const keys={'KUK-1':'Bukuka','KUK-2':'Belukha-East','KUK-3':'Antonovogora'}
  const m=data.regional[code].kuk, rows=data.kuk.filter(r=>r.site_context===code)
  const sample=code==='KUK-1'
  const cite=d=>'<article><strong>'+esc(d.item)+'</strong> · '+link(d.page_url,d.locator)+
    '<p>'+esc(d.evidence)+'</p><small>'+esc(d.limit)+'</small></article>'
  function compare(r){
   const v=data.kukProse[r.table_row-1]
   const panels=data.kukPanels.filter(t=>t.candidate_table_row===r.table_row)
   return '<div class="kukProse" data-row="'+v.table_row+'"><p><b>Text · '+esc(v.locator)+'</b></p>'+
    (v.prose_Th_C?'<p>Homogenization · '+esc(v.prose_Th_C)+' °C in text · '+(v.table_Th_C==='н.о.'?'<strong>undetermined in table</strong>':esc(v.table_Th_C)+' °C in table')+'</p>':'')+
    (v.inferred_chloride_cations?'<p>Inferred chloride system · '+esc(v.inferred_chloride_cations)+'</p>':'')+
    '<p>'+esc(v.note)+'</p>'+link(v.page_url,'Read paragraph')+(v.continued?' · '+link(v.continued,'Continuation'):'')+
    panels.map(t=>'<article class="kukPhoto">'+link(t.image,'Fig. 3 '+t.panel+' · row '+t.grid_row+', column '+t.grid_column)+
     '<p>'+esc([t.gas_label,t.solid_label].filter(Boolean).join(' · '))+'</p><small>'+t.scale_bar_um+' µm scale bar · '+esc(t.host)+' · '+
     (t.phase_caption_en===t.phase_caption_ru?esc(t.phase_caption_en):esc('Russian '+t.phase_caption_ru+' / English '+t.phase_caption_en))+
     '</small> '+link(t.caption,'Check captions')+'</article>').join('')+'</div>'
  }
  const readings=rows.map(r=>'<details><summary>'+esc('Row '+r.table_row+' · '+r.sample+' · '+r.timing+' '+r.host+' · '+r.phase)+'</summary>'+
    '<p>'+esc(r.assemblage)+' · table '+r.association_table+(r.association_prose?' · prose '+esc(r.association_prose):'')+'</p>'+
    '<strong>Raman · '+esc(r.Raman_gas)+'</strong><p>'+esc([['Th_C','Th','°C'],['wt_pct_NaCl_eq','Salinity','wt% NaCl eq.'],['Teu_minus_C','Eutectic','−°C'],['Tice_minus_C','Ice melt','−°C'],['Th_CO2_C','CO₂ Th','°C'],['pressure_bar_estimate','Estimated pressure','bar']].filter(([k])=>r[k]!=='н.о.').map(([k,t,u])=>t+' '+r[k]+' '+u).join(' · '))+'</p>'+
    '<small>'+esc(r.qualification)+'</small>'+compare(r)+'<div class="mineActions">'+link(r.table_url,'Table p. 96')+link(r.context_url,'Context p. '+r.context_page)+'</div></details>').join('')
  display(m.name+' · Kukulbey','<div class="mineDirectory atlasAudit"><div class="mineActions">'+
   button('kukBack','← Mine search')+Object.keys(keys).filter(k=>k!==code).map(k=>button(k,data.regional[k].name)).join('')+'</div>'+
   '<h3>Historical tungsten working</h3><strong>'+esc(m.aliases)+'</strong><p>'+esc(m.evidence)+'</p><small>'+esc(m.position)+'</small>'+
   '<div class="mineActions">'+button('kukMap','Show study area')+link(m.url,'Mining p. 37')+link(m.map_url,'Fig. 1')+'</div>'+
   data.neaStudies.filter(t=>t.site===code&&t.key.startsWith('growth-')).map(t=>
    '<article><strong>'+esc(t.material)+'</strong><p>'+esc(t.evidence)+'</p><small>'+esc(t.limit)+'</small>'+link(t.url,t.locator)+'</article>').join('')+
   overlaps(data,m)+(sample?pyreneesCard('KUK-1'): '')+(sample?'<h3>Pit 18 · sample link unresolved</h3><a href="#registers/disc/cases/Bukuka">Compare the original coordinate notes ↗</a><p>Ontoev ties bismuthinite sample <b>3/56</b> to pit 18. Buk-4 has bismuthinite too, but its fluids were measured in vein quartz. The 1964 account describes stockwork stringers. Neither mineral nor deposit fixes the location.</p>'+
    link('#registers/chita','1913 and 1915 plans · technical projects Р-1908')+footprintView.lake(data)+district(data)+
    '<details id="bukukaSurvey"><summary>2003 survey · Soviet and later sources</summary>'+
    '<p>The M-50-26 deposit entry places the field at 51°11′ N, 116°37′ E. That is about 4.5 km from the centre of the 2019 study box. Neither point identifies a pit.</p>'+
    data.neaStudies.filter(t=>t.site===code&&t.key.startsWith('bib-')).map(t=>
     '<article><strong>'+esc(t.material)+'</strong><p>'+esc(t.evidence)+'</p><small>'+esc(t.limit)+'</small>'+link(t.url,t.locator)+'</article>').join('')+
    link(docs+'Vugg-NE-Asia-studies.csv','Bibliographic and geological notes')+'</details>'+
    '<details id="bukukaCatalogue"><summary>Plans of 1913 and 1915 · report 309229 · Р-153</summary>'+
    '<p><b>Start with Ф. 210, Оп. 1, Д. 2130 and 2131.</b> The archive lists two plans. Their sheets remain unseen. Neither description gives a pit number. The stop decision, last ore production and administrative liquidation may have different dates.</p>'+
    data.findingAids.map(a=>'<article><strong>'+esc(a.reference)+'</strong>'+link(a.url,a.locator)+
     '<p>'+esc(a.finding)+'</p><small>'+esc(a.qualification)+'</small></article>').join('')+
    link(docs+'Vugg-Bukuka-catalogue.csv','Check all 21 catalogue references')+'</details>'+
    data.trace.filter(r=>['Bukuka • pits 18 and 19','3/56','56077 • 1953','Buk-4','Bukuka'].includes(r.item)&&r.locator!=='p. 93 • Fig. 1 II').map(cite).join('')+
    '<details><summary>All '+data.trace.length+' archival entries</summary>'+data.trace.map(cite).join('')+'</details>'+
    link(docs+'Vugg-Bukuka-trace.csv','Archive register'):'')+
   '<h3>2019 · '+rows.length+' inclusion groups</h3><p>Each line is a group, sometimes spanning two specimens. Ranges use decimal commas. Ice and eutectic columns use the printed minus-degree convention. Undetermined fields are omitted. Raman gases are qualitative, ± marks qualified presence.</p>'+
   '<p>Expand a group to compare the table with the text and photographs. The chloride systems are interpretations of freezing behaviour. Photographs show candidate groups, with no individual analysis number or working location.</p>'+
   link(docs+'Vugg-Kukulbey-prose.csv','Paragraph audit')+' · '+link(docs+'Vugg-Kukulbey-panels.csv','12 panel readings')+
   button('kukGrowth',sample?'Open Buk-4 growth evidence ↗':'Open growth evidence ↗')+readings+link(docs+'Vugg-Kukulbey.csv','All readings and source fingerprints')+'</div>')
  $('kukBack').onclick=()=>back()
  $('kukGrowth').onclick=()=>associations.inspectClaim('Paper/'+keys[code]+(sample?'/04':'/01'))
  for(const id of comparisons[code]||[])$('compare-'+id).onclick=()=>mineLayer.jump(id)
  $('kukMap').onclick=()=>mineLayer.jump(code)
  for(const k of Object.keys(keys))if(k!==code)$(k).onclick=()=>view(data,k,back)
 }
 return {view,countries}
})()
