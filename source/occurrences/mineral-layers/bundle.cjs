'use strict';
// Guard each integration point when assembling the public atlas.
const fs=require('node:fs'),path=require('node:path');
const read=name=>fs.readFileSync(path.join(__dirname,name),'utf8');
function replaceOnce(source,needle,change){
  const i=source.indexOf(needle);
  if(i<0||i!==source.lastIndexOf(needle))throw Error('Mineral Layers needs one atlas hook for '+needle);
  return source.slice(0,i)+change+source.slice(i+needle.length);
}
module.exports=function bundle(script){
  if(script.includes('const mineralLayers=(()=>{'))throw Error('Mineral Layers atlas hook already installed');
  // Share the existing lazy network and the atlas's own record URL resolver.
  const api='return {clefts,claims,inspectClaim,load,';
  script=replaceOnce(script,api,api+'async layers(){await load();return {records:net.records,terms:net.terms,extra:net.extra,names}},url,');
  const draw='\n drawRecords()\n';
  script=replaceOnce(script,draw,draw+' mineralLayers.draw()\n');
  const pick='function pick(e){';
  script=replaceOnce(script,pick,pick+'\n if(mineralLayers.pick(e))return');
  const scale='Math.min(44,zoom*factor)';
  script=replaceOnce(script,scale,'Math.min(mineralLayers.maxZoom(),zoom*factor)');
  const app=read('app.js'),map=read('map.js'),engine=read('engine.js');
  const missing=fs.readFileSync(path.join(__dirname,'missing.json.gz')).toString('base64');
  const lineage=fs.readFileSync(path.join(__dirname,'lineage.json.gz')).toString('base64');
  const notes=fs.readFileSync(path.join(__dirname,'notes.json.gz')).toString('base64');
  const unzip=require('node:zlib').gunzipSync;
  const noteIndex=JSON.parse(unzip(Buffer.from(notes,'base64')));
  if(noteIndex.original!==require('node:crypto').createHash('sha256').update(unzip(Buffer.from(missing,'base64'))).digest('hex'))
    throw Error('Refresh the Mineral Layers note index for these lists.');
  const worker=['const additional='+read('other.json').trim()+';',
    'const missingPayload="'+missing+'",lineagePayload="'+lineage+'";',
    'const notesPayload="'+notes+'";',
    engine,read('adapt.js'),read('originals.js'),read('ladder.js'),read('notes.js'),read('comparison.js'),read('alignments.js'),read('worker.js')].join('\n');
  const ui='<style>'+read('theme.css')+'\n'+read('radii.css')+'\n'+read('missing.css')+'\n'+read('visual.css')+'\n'+read('align.css')+'\n'+read('overprint.css')+'</style>'+read('view.html');
  const study=JSON.parse(read('fieldnotes.json')),cases=JSON.parse(read('screen.json'));
  const embedded=script.split('const networkPayload=()=>"')[1]?.split('"')[0]||'';
  const edition=require('node:crypto').createHash('sha256').update(Buffer.from(embedded,'base64')).digest('hex');
  if(study.edition!==edition||cases.length!==54)
    throw Error('Replay the overprint screen for this network');
  const scriptBody=[
    'const mineralLayers=(()=>{',
    'const workerSource='+JSON.stringify(worker)+',markup='+JSON.stringify(ui)+';',
    'const globeStyle='+JSON.stringify(read('globe.css'))+';',
    engine,read('ladder.js'),read('sensitivity.js'),read('comparison.js'),read('alignments.js'),
    'const opCases='+JSON.stringify(cases)+',opEvidence='+JSON.stringify(study)+';',
    'function explorer(root,host,source,landing){',map,read('radii.js'),read('missing.js'),read('evidence.js'),read('scope.js'),read('review.js'),read('visual.js'),read('align.js'),read('overprint.js'),app,'}',
    read('globe.js'), '})();'
  ].join('\n');
  return replaceOnce(script,"\n"+"mineLayer.followMine()",'\n'+scriptBody+'\nmineLayer.followMine()');
};
