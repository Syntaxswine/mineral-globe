// The only browser-side code that knows the host's controls or projection.
// The panel itself lives in a shadow tree and is created only on first use.
const launch=document.createElement('button');
launch.id='mineralLayersOpen';
launch.innerHTML='<span>Mineral layers ↗</span><span class="mlBadge">Experimental</span>';
launch.title='Find boundaries, lines and bands in mineral records';
$('associations').after(launch);
const style=document.createElement('style');
style.textContent=globeStyle;
document.head.append(style);
const panel=document.createElement('dialog');
panel.id='mineralLayersPanel';
panel.setAttribute('aria-label','Mineral layers');
panel.addEventListener('keydown',e=>e.stopPropagation());
const container=document.createElement('div');
const root=container.attachShadow({mode:'open'});
panel.append(container);
const ribbon=document.createElement('section');
ribbon.id='mineralLayersRibbon';ribbon.hidden=true;
ribbon.setAttribute('aria-label','Mapped mineral pattern');
document.body.append(panel,ribbon);
let app=null,overlay=null,picks=[],extra=[];
const host={
  async data(){
    const {records,terms,extra:more,names}=await associations.layers();
    extra=more;
    const keys=Object.keys(items);
    return {records,terms,extra:more,sites,names,keys,labels:keys.map(label),edition:publicAtlas?'Public':'Research'};
  },
  mineral:()=>key,
  url:id=>associations.url(id<sites.length?sites[id]:extra[id-sites.length]),
  center:()=>({lon:atan2(Z[0],Z[2])/rad,lat:asin(Math.max(-1,Math.min(1,Z[1])))/rad}),
  get earth(){return assets[0]},
  mine:id=>{close();mineLayer.jump(id)},
  close,project
};
function dropOverlay(){
  if(!overlay)return;
  overlay=null;picks=[];ribbon.hidden=true;ribbon.replaceChildren();
  zoom=Math.min(zoom,44);render();
}
const route='#mineral-layers';
const routes=new Map([[route,''],[route+'/compare','compare'],
  [route+'/overprint','L06'],[route+'/overprint/Butte','Butte'],[route+'/overprint/Salau','Salau'],...opCases.map(c=>[route+'/overprint/'+c.tag,c.tag]),
  ...['alignments','missed','equal','blacksburg','unseen','smart','shortlist'].map(k=>[route+'/'+k,k]),[route+'/hendrickson','10308009'],
  [route+'/jumper-golden-rule','10077899']]);
function close(keepRoute){
  dropOverlay();
  if(panel.open)panel.close();
  if(app){app.dispose();app=null;}
  root.replaceChildren();extra=[];
  if(keepRoute!==true&&routes.has(location.hash)){
    // Preserve the base URL, including the local file path for offline copies.
    try{history.replaceState(history.state,'',location.href.split('#')[0]);}catch{}
  }
}
function open(id){
  if(panel.open)return;
  dropOverlay();
  panel.showModal();
  if(!app){
    root.innerHTML=markup;
    app=explorer(root,host,workerSource,routes.get(location.hash));
  }else app.refresh();
  if(!app.resumeAlignment(id)&&id!=null)app.inspect(id);
  root.getElementById('exit').focus({preventScroll:true});
}
launch.onclick=()=>open();
panel.oncancel=e=>{e.preventDefault();close();};
$('reset').addEventListener('click',()=>{if(overlay)close()});
window.addEventListener('hashchange',()=>{
  if(app)close(true);
  if(routes.has(location.hash))open();
});
window.addEventListener('pagehide',e=>{if(!e.persisted)app?.dispose()});
if(routes.has(location.hash))open();

function project(o){
  panel.close();
  clearSelection();
  if(small())fold(true);
  overlay={...o,points:o.points.map(p=>({...p,v:xyz(p.coords)})),levels:o.levels.map(line=>line.map(xyz)),
    paths:o.paths.map(line=>line.map(xyz)),polygon:o.polygon.map(xyz)};
  orient(...o.center);
  zoom=.71*6371.0088/o.extent;
  ribbon.innerHTML='<div class="mlTitle"><strong>'+esc(o.title)+'</strong><span>'+o.radius+' km radius</span></div>'+
    '<div class="mlLegend"><span>● '+o.na+' · '+esc(o.a)+'</span>'+
    (o.b?'<span>◆ '+o.nb+' · '+esc(o.b)+'</span>':'')+(o.tag?'<span>◯ '+esc(o.tag)+'</span>':'')+'</div>'+
    '<div class="mlActions"><small>'+esc(o.caption)+'</small><button id="mlBack">Compare ↗</button><button id="mlClear">Clear</button></div>';
  $('mlBack').onclick=()=>open();$('mlClear').onclick=close;
  ribbon.hidden=false;
  render();
}
function pixel(v){
  return dot(v,Z)>.005?[x0+R*dot(v,X),y0-R*dot(v,Y)]:null;
}
function draw(){
  if(!overlay)return;
  const o=overlay;
  picks=[];
  ctx.save();
  if(o.polygon.length){
    const pts=o.polygon.map(pixel);
    if(pts.every(Boolean)){
      ctx.beginPath();
      pts.forEach(([x,y],i)=>i?ctx.lineTo(x,y):ctx.moveTo(x,y));
      ctx.closePath();
      ctx.fillStyle='#33f8d536';ctx.fill();
      ctx.lineWidth=1.7;ctx.strokeStyle='#112735bc';ctx.stroke();
    }
  }
  if(o.levels.length)stroke(o.levels,'#0d313f50',1);
  ctx.setLineDash([7,6]);
  stroke(o.paths,o.line?'#69ffe6':'#fffde9',2.3);
  ctx.setLineDash([]);
  const colors=['#f7fbff','#59efd4','#ffae5d','#fff4df','#ced8df'];
  const size=Math.max(3,Math.min(6,Math.sqrt(R*o.radius/6371)/2.45));
  const labels=[];
  for(const p of o.points){
    const q=pixel(p.v);
    if(!q)continue;
    const [x,y]=q;
    if(x<0||x>w||y<0||y>h)continue;
    const kind=p.kind,r=kind===4?2:kind===0?size*.68:size;
    picks.push({id:p.id,x,y});
    ctx.beginPath();
    if(kind===2){
      const d=r*1.18;
      ctx.moveTo(x,y-d);ctx.lineTo(x+d,y);ctx.lineTo(x,y+d);ctx.lineTo(x-d,y);ctx.closePath();
    }else ctx.arc(x,y,r,0,Math.PI*2);
    ctx.globalAlpha=o.tag&&!p.tagged ? .47 : kind===4 ? .63 : 1;
    ctx.lineWidth=1.6;
    ctx.fillStyle=kind===0?'#182939':kind===3?colors[1]:colors[kind];
    ctx.strokeStyle=kind===0?colors[0]:'#0b1a28';
    ctx.fill();
    if(kind===3){
      ctx.beginPath();ctx.arc(x,y,r,-Math.PI/2,Math.PI/2);
      ctx.fillStyle=colors[2];ctx.fill();
      ctx.beginPath();ctx.arc(x,y,r,0,Math.PI*2);
    }
    ctx.stroke();
    if(p.tagged){
      ctx.beginPath();ctx.arc(x,y,r+3,0,Math.PI*2);
      ctx.lineWidth=2;ctx.strokeStyle='#fff69d';ctx.stroke();
    }
    if(o.names&&p.label&&(p.tagged||(!o.tag&&kind>0&&kind<4)))labels.push({x,y,name:p.label});
  }
  ctx.globalAlpha=1;
  ctx.font='600 12px "Segoe UI",sans-serif';
  ctx.lineJoin='round';ctx.textBaseline='middle';ctx.textAlign='left';
  const used=[];
  for(const {x,y,name} of labels){
    if(used.length>=(small()?4:9))break;
    const width=ctx.measureText(name).width;
    for(const a of [x+11,x-width-11]){
      const b=y-6;
      if(a<8||a+width>w-50||b<84||b>h-142)continue;
      if(picks.some(p=>p.x>a-6&&p.x<a+width+6&&Math.abs(p.y-b)<12))continue;
      if(used.some(([l,r,t])=>a<r+15&&a+width>l-15&&Math.abs(t-b)<27))continue;
      ctx.lineWidth=3;ctx.strokeStyle='#081828ed';ctx.strokeText(name,a,b);
      ctx.fillStyle='#fff';ctx.fillText(name,a,b);
      used.push([a,a+width,b]);break;
    }
  }
  ctx.restore();
}
function pick(e){
  if(!overlay)return false;
  let target=null,d=e.pointerType==='touch'?17:10;
  for(const p of picks){
    const ds=hypot(p.x-e.clientX,p.y-e.clientY);
    if(ds<=d){target=p;d=ds;}
  }
  if(!target)return false;
  open(target.id);return true;
}
// The quarry register uses the same fixed fits and field notes as the overprint viewer.
function caseEvidence(tag){
  const c=opCases.find(t=>t.tag===tag);
  const guide=opEvidence.guides[c.box.split(':').slice(1).join(':')];
  const shared=opCases.filter(t=>t!==c&&t.ids.join()===c.ids.join()).map(t=>t.tag);
  const [original,strict,similar]=c.trials[5].map(p=>p.length);
  return {place:guide.place,ask:guide.ask,reading:guide.reading,shared,original,strict,similar,
    shape:c.type,n:c.n,total:c.total,span:c.span,width:c.width};
}
return {draw,pick,caseEvidence,maxZoom:()=>overlay?Math.max(44,2.2*6371/overlay.extent):44};
