function plataView(data,focus,{go,repo,pick,list,normalize,query,all,box}){
 const [tab,id]=focus?focus.split('/'):['symbols'],d=data.plata
 const tabs={symbols:'Mexico · symbols',sheets:'Map sheets',comparisons:'Nearby pairs',directory:'Establishments',groups:'Fresnillo · silver',coahuila:'Coahuila · brines',pilote:'El Pilote',growth:'Growth',harbour:'South Georgia · quarry 91'}
 const nav=(t,k,l)=>go('plata/'+t+(k?'/'+k:''),l||k||tabs[t],!k&&tab===t)
 const join=(...v)=>'<nav style="display:flex;flex-wrap:wrap;gap:5px 12px">'+v.filter(Boolean).join(' ')+'</nav>'
 const note=s=>s?'<p class="gold">'+esc(s)+'</p>':''
 const title=s=>'<h4>'+esc(s)+'</h4>'
 const grid=rows=>'<table><tbody>'+rows.filter(([,v])=>v!==undefined&&v!=='').map(([k,v])=>'<tr><th scope="row">'+esc(k)+'</th><td>'+esc(String(v))+'</td></tr>').join('')+'</tbody></table>'
 const csv=(k,l)=>link(repo+'Plata-'+k+'.csv',l)
 const credit='Fuente · '+link('https://www.inegi.org.mx/inegi/terminos.html','INEGI')+' · Geológicos serie I and Continuo Nacional. Adapted map and translations.'
 const sheets=new Map(d.sheets.map(r=>[r.id,r]))
 const sheet=r=>sheets.get(r.upc)
 const sym=k=>nav('symbols',k)
 const split=v=>v?v.split(' '):[]
 function view(initial,intro,group,label,detail){
  const rows=tab==='symbols'?d.symbols.map(v=>Object.fromEntries(d.columns.map((k,i)=>[k,v[i]]))):d[tab]
  $('shBody').innerHTML='<h3>Mexican workings and their evidence</h3>'+join(...Object.keys(tabs).map(t=>nav(t)))+
    '<p>'+intro+'</p><div id="shFilters">'+query('Search a name, label or record')+pick('mxGroup','Filter',all('All',rows.map(group)))+'</div>'+box+
    '<p>'+csv(tab,'Register')+' · '+csv('sources','Source files')+' · '+link(repo+'Plata.md','Methods and limits')+'</p>'
  const index=new Map(rows.map(r=>[r,normalize(Object.values(r).join(' ')+(tab==='symbols'?' '+sheet(r).sheet:''))]))
  list(rows,(r,q)=>(!$('mxGroup').value||group(r)===$('mxGroup').value)&&index.get(r).includes(q),label,
   r=>detail(r)+(r.source?'<p>'+link(r.source,r.locator||'Source')+'</p>':'')+
     '<p>'+link('#registers/plata/'+tab+'/'+r.id,'Link to this record')+'</p>',rows.find(r=>r.id===(id||initial)))
 }
 const locals=()=>join(...[202,203,204,205,206].map(n=>sym('D674847-'+n)))
 if(tab==='symbols')return view('D674847-202','6,226 mapped symbols, 259 repeats and 2,046 thermal or volcanic references. Mine names and current status unknown. '+credit,
   r=>r.kind+' · '+r.decision,r=>r.id+' · '+r.area+' · '+(r.material||r.kind),r=>{
    const s=sheet(r),pairs=d.comparisons.filter(v=>v.national===r.id||v.detail===r.id)
    return title(r.id+' · '+r.area)+join(r.site&&go('map/'+r.site,'Map · '+r.site),nav('sheets',r.upc,s.sheet+' · '+s.edition),link(s.source,'INEGI'))+
     grid([['Record',r.kind+' · '+r.decision],['Material',r.material||'Unspecified'],['Use',r.purpose],['Source', [r.primary,r.secondary,r.third,r.use,r.type].filter(t=>t&&t!=='N/A').join(' / ')],
      ['Row',r.row+' · FC '+r.fc],['Grid',s.reference],['Geometry',r.x+' / '+r.y],['DBF',r.dbf_x+' / '+r.dbf_y],['Grid offset',r.grid_offset_m+' m'],['Latitude',r.lat],['Longitude',r.lon]])+
     note(r.world_conflict&&('World layer · '+(r.world_conflict==='unassigned'?'no interior match':r.world_conflict)+'. Retained in Mexico from INEGI.'))+
     (split(r.group).length>1?title('Same symbol and point')+join(...split(r.group).map(sym)):'')+
     (r.coincident?title('Other symbols at this point')+join(...split(r.coincident).map(sym)):'')+
     (pairs.length?title('Other scale within 1 km')+join(...pairs.map(v=>nav('comparisons',v.id,v.metres+' m · '+v.relation))):'')+
     (/^D674847-20[2-6]$/.test(r.id)?note('Fresnillo district. No sample-to-symbol link.')+nav('groups','F3','Cerro Proaño quartz'):'')
   })
 if(tab==='sheets')return view('702825674847','National layer and 143 editions of the 1:250,000 sheets checked, including empty returns. '+credit,
   r=>r.layer?(+r.mines+ +r.banks?'Extraction':'No extraction symbol'):'No point layer',
   r=>r.sheet+' · '+r.title+' · '+r.edition,r=>title(r.title+' · '+r.edition)+grid([['UPC',r.id],['Scale',r.scale],['Grid',r.reference],['Point layer',r.layer||'Absent'],['All points',r.points],['Mine rows',r.mines],['Material banks',r.banks],['Thermal',r.thermal]])+
    join(...d.symbols.filter(v=>v[4]===r.id&&v[1]).slice(0,10).map(v=>sym(v[0])))+note('Up to ten extraction rows shown. Search the full UPC in Symbols for all records.'))
 if(tab==='comparisons')return view('','National and sheet symbols within 1 km. Labels and proximity suggest leads only. '+credit,
   r=>r.relation,r=>r.metres+' m · '+r.id,r=>title(r.relation+' · '+r.metres+' m')+grid([[r.national,r.left||'Unknown'],[r.detail,r.right||'Unknown'],['Shared',r.common]])+
    join(sym(r.national),sym(r.detail),link(r.sheet_url,'Detail source'))+note('WGS84 distance between map marks. No identity decision.'))
 if(tab==='directory')return view('32-212232','Fuente · INEGI · DENUE 11/2026. 3,380 sector 21 establishments summarized by state and activity. No new mine positions.',
   r=>r.area,r=>r.area+' · '+r.code,r=>title(r.activity)+grid([['State',r.area],['Activity',r.code],['Establishments',r.n]])+
   note(r.example_m&&('Fresnillo · entries 6724805 and 11770837 sit '+r.example_m+' m apart. One names a company, one a tourist mine museum. Both carry this code.')))
 if(tab==='groups')return view('F3','Cerro Proaño quartz · samples 115A and 115B. 50 analyses in 18 assemblages. Sample ranges inferred from figure labels, counts and Ag. '+csv('elements','252 cells'),
   r=>'Salinity band '+r.band,r=>r.id+' · '+r.figure_ids+' · '+r.Ag+' ppm Ag',r=>{
    const elements='Li Mg K Ca Mn Cu Zn Sr Ag Sb Ba Pb Bi'.split(' ')
    return title('115'+r.figure_ids[0]+' · '+r.figure_ids+' · n = '+r.n)+grid([['NaCl equiv.',r.NaCl_eq_wt_pct+' wt% · band '+r.band],['Th',r.Th_C==='N.D.#'?'Not determined':r.Th_C+' °C'],['Cl standard',r.Cl+' ppm · freezing data']])+
     note(r.issue)+join(link(r.figure,'Fig. '+r.panel),link(r.discussion,'Results'),nav('growth','G1','Quartz stages'))+
     title('LA-ICP-MS · ppm')+note('Means per assemblage. < marks the lowest detection limit when none detected. Sodium unreliable. Gold undetected.')+
     grid(elements.map(k=>[k,r[k]]))+title('Ca and K charge / chloride')+grid([['Printed means',r.partial_charge],['Ca −30%, K −50%',r.reduced_charge]])+
     note('A ratio above one needs a check on anions and analytical error. This partial calculation cannot reconstruct a broth.')+
     title('Why does the paper report 14 ppm Ag?')+grid(d.averages.map(v=>[v.method+' · '+v.substitution,v.Ag_ppm+' ppm']))+
     note('Two substitutions for missing Ag. Neither weighting recovers 14. The individual results remain unresolved.')+csv('averages','Recalculate the mean')+
     title('Nearby lead, zinc and silver symbols')+note('F13-3 · no specimen coordinates. The district report describes a stockwork 200 by 700 m in extent.')+locals()+link('https://mapserver.sgm.gob.mx/InformesTecnicos/CartografiaWeb/T322004ARRR0001_01.PDF#page=48','Fresnillo report · p. 45')
   })
 if(tab==='coahuila')return view('C32','Camprubí et al. · microthermometry. Distinguish NaCl equivalent, CaCl₂ and hydrocarbon records. Each row summarizes a population.',
   r=>r.family,r=>r.id+' · '+r.deposit+' · '+r.host,r=>title(r.deposit+' · '+r.family)+grid([['Setting',r.setting],['Host',r.host],['Count',r.n],['Phases',r.phases],['Th °C',r.Th_C],['Mean Th °C',r.mean_Th_C],['Ph bar',r.Ph_bar],
   ['Transition',r.process],['Range °C',r.transition_C],['Mean °C',r.mean_transition_C],['Basis',r.salt_unit],['Salinity',r.salinity||'No value'],['Mean',r.mean_salinity]])+note(r.issue)+
   (r.deposit==='El Pilote'?nav('pilote','P2','El Pilote · separate study'):nav('growth','G8','Growth evidence')))
 if(tab==='pilote')return view('P2','Levresse et al. · El Pilote microthermometry. Salt estimates depend on the model. Table and text disagree.',
   r=>r.event,r=>r.id+' · '+r.host+' · type '+r.type,r=>title(r.event+' · '+r.wall)+grid([['Host',r.host],['Type',r.type],['Count',r.n],['Th °C',r.Th_C],['Tf °C',r.Tf_C],['Hydrohalite °C',r.hydrohalite_C],['Sylvite °C',r.sylvite_C],['Halite °C',r.halite_C],['Solid 2 °C',r.solid2_C],['Solid 4 °C',r.solid4_C],['Solid 5 °C',r.solid5_C],['NaCl wt%¹',r.NaCl_wt_pct_as_labelled],['KCl wt%',r.KCl_wt_pct],['CaCl₂ wt%',r.CaCl2_wt_pct]])+
    note('¹ Table heading. Check equivalent versus component in text.')+note(r.issue)+join(link(r.discussion,'Read discussion'),nav('growth','G7','Colour sequence')))
 if(tab==='growth')return view('G1','Relations from the text and figure captions. No individual reading assigned from locality alone.',r=>r.place,r=>r.id+' · '+r.place+' · '+r.earlier,r=>title(r.place)+grid([['Earlier',r.earlier],['Later',r.later]])+note(r.basis)+
   (r.place==='El Pilote'?nav('pilote','P4','Fluorite populations'):r.place==='Cerro Proaño'?nav('groups','F3','Quartz chemistry'):''))
 if(tab==='harbour')return view('H91','Prince Olav Harbour · three numbering systems. Compare numbers 37, 38, 56, 73 and 91. Equal numbers can describe different features.',
   r=>r.plan?'Plan also numbered':r.basberg?'GIS also numbered':'Thesis number only',r=>r.number+' · '+r.feature,r=>title('Number '+r.number)+grid([['Gustafsson',r.feature],['2011 plan',r.plan||'No entry'],['Basberg ID',r.basberg||'No entry'],['GIS gid',r.gid]])+
    note('Quarry 91 remains unplaced. The survey team used GPS and a total station. We need their original field plan or control points.')+join(...[37,38,56,73,91].map(n=>nav('harbour','H'+n,''+n)))+
    join(link(r.plan_source,'Inspection plan key'),link(r.gis_source,'South Georgia GIS · accessed 2026'),link('https://creativecommons.org/licenses/by/4.0/','CC BY 4.0'),link('https://www.polar.se/media/qsajafj0/polarforskningssekretariatets-arsbok-2009.pdf#page=32','2009 survey')))
}
