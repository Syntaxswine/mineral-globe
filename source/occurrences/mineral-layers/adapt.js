'use strict';
// All rows are sourced from this edition's association network. Coordinates
// index positions only. A source record keeps its own complete mineral list.
function adapt({records,terms,extra,sites,labels,keys,names,edition}){
  const keyIndex=new Map(keys.map((k,i)=>[k,i]));
  const termsById=terms.map(([key,term,role,warning,locator])=>{
    if(!keyIndex.has(key))throw Error('Unknown mineral key in atlas network: '+key);
    return [keyIndex.get(key),role,warning,term,locator];
  });
  const coords=[],sources=[],countries=[],positions=new Map(),rows=[];
  function intern(list,value){
    const i=list.indexOf(value);
    return i<0?list.push(value)-1:i;
  }
  for(const [id,mine,terms] of records){
    const raw=id<sites.length?sites[id]:extra[id-sites.length];
    if(!raw||!terms?.length)throw Error('Missing atlas record '+id);
    const [lon,lat,name,country,src,code]=raw;
    if(!Number.isFinite(lat)||!Number.isFinite(lon)||Math.abs(lat)>90||Math.abs(lon)>180)throw Error('Unpositioned atlas record '+id);
    const position=lon+','+lat;
    if(!positions.has(position))positions.set(position,coords.push([lon,lat])-1);
    const seen=new Set();
    for(const j of terms){
      if(!termsById[j]||seen.has(termsById[j][0]))throw Error('Invalid mineral list on '+src+' '+code);
      seen.add(termsById[j][0]);
    }
    rows.push([positions.get(position),name||'',intern(countries,country||'Unspecified'),
      intern(sources,src),String(code),!!mine,terms,id]);
  }
  return {keys,labels,countries,sources,sourceNames:sources.map(s=>names[s]||s),edition,coords,rows,terms:termsById};
}
if(typeof module!=='undefined')module.exports=adapt;
