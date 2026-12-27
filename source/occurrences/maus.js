// Both map layers carry independent locations. The overlap bars share an intersection, not a denominator.
const mausView=(()=>{
 const related=id=>{
  const notes={
   'MV-32235':['plan/P1','New TSF · test the project map'],
   'TW-3514':['plan/P1','New TSF · test the project map'],
   'TW-3516':['plan/P5','Tailings 3 · map control'],
   'MV-11436':['plan/P5','Tailings 3 · map control'],
   'MV-44417':['plan/P6','Buenavista · mine plan'],
   'TW-3511':['plan/P6','Buenavista · mine plan'],
   'MV-31505':['identity/FAC_MEX0176_01','Pilares · wollastonite'],
   'MV-31420':['identity/FAC_MEX0057_01','Pilares · copper'],
   'TW-3547':['identity/FAC_MEX0057_01','Pilares · copper'],
   'XDR-D16':['identity/FAC_MEX0055_01','USGS · Buenavista'],
   'XDR-D20':['identity/FAC_MEX0176_01','USGS · Pilares Wollastonita'],
   'XDR-D111':['identity/FAC_MEX0057_01','USGS · Pilares copper'],
   'XMI-M380220':['identity/FAC_MEX0176_01','Compare Nico and Pilares'],
   'XMI-M326222692':['identity/FAC_MEX0057_01','Compare Pilares sites'],
   'NEA-1647':['samplesLab/S6-9','Deputatskoye · compiled fluid analyses'],
   'NEU-606':['samplesLab/S6-9','Compare the district · samples unplaced'],
   'NSW-156411':['samplesLab/S16-6','Yankee Lode · sample locality open'],
   'NSW-156412':['samplesLab/S16-6','Yankee Lode · sample locality open']
  }
  const t=notes[id]
  return t?'<p>'+link('#registers/cananea/'+t[0],t[1])+'</p>':''
 }
 function compare(data,id,btn,repo){
  const cross=data.tw.cross.get(id),isMV=id.startsWith('MV-')
  const bar=(id,v,c)=>'<div style="display:flex;justify-content:space-between"><span>'+id+'</span><b>'+(v===0?'&lt;0.01':(v/100).toFixed(2))+'%</b></div>'+
    '<div style="height:6px;background:#233b4b;margin:3px 0 7px"><div style="width:'+v/100+'%;height:100%;background:'+c+'"></div></div>'
  const list=cross?.slice().sort((p,q)=>q[1]-p[1]||q[2]-p[2])
  return related(id)+'<h3>Two satellite surveys</h3>'+
   (cross===null?'<small class="gold">Projection creates a self-intersection. Only the original map and point test are available.</small>':
    list?.length?'<small>The same shared area as a percentage of each footprint. A small overlap can come from mapping differences.</small>'+
     list.map(([n,a,b,both])=>{
       const other=(isMV?'TW-':'MV-')+n
       return '<div class="twNote">'+bar(id,a,'#65dbd4')+bar(other,b,'#efbf70')+btn(other,'Open '+other)+(both?'<small>At least half of both outlines.</small>':'')+'</div>'
     }).join(''):'<small>No positive area in common with a tested outline from the other survey. Untested geometry and differences in coverage remain possible.</small>')+
   '<p>'+link(repo+'Vugg-Maus.md','Maus v2 and Tang & Werner · methods')+' · '+link(repo+'Vugg-Maus-overlap.csv','Area pairs')+'</p>'
 }
 return {related,compare}
})()
