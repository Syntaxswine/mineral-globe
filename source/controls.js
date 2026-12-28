const pointers=new Map()
let tap=null
// Solve for a north-up camera that keeps the same point under the cursor.
// x,y,z are its east, north and forward components in the current view.
function zoomNorth(x,y,ratio){
 const [lon,lat]=viewAngles()
 const z=sqrt(Math.max(0,1-x*x-y*y))
 const up=y*cos(lat)+z*sin(lat), along=z*cos(lat)-y*sin(lat)
 // A parallel can only project as far sideways as its own radius.
 const radius=hypot(x,along)
 const east=Math.max(-radius,Math.min(radius,x*ratio)),north=y*ratio
 // Keep the original side of the pole when both solutions are visible.
 const forward=(along<0?-1:1)*sqrt(Math.max(0,radius*radius-east*east))
 const depth=sqrt(Math.max(0,1-east*east-north*north))
 const turn=radius<1e-12?0:atan2(x,along)-atan2(east,forward)
 faceNorth(lon+turn,atan2(up,forward)-atan2(north,depth))
}
function scale(factor,px=x0,py=y0){
 const next=Math.max(.55,Math.min(14,zoom*factor))
 const dx=px-x0,dy=y0-py,d=hypot(dx,dy)
 if(next===zoom)return
 if(d>0&&d<R&&d*zoom<next*R){
   if(northLocked)zoomNorth(dx/R,dy/R,zoom/next)
   else{
     // In free rotation, turn along the pointer's radial direction.
     const a=asin(d/R)-asin(d*zoom/(next*R))
     const u=dx/d,v=dy/d
     const axis=mix(X,Y,u,v)
     const delta=mix(axis,Z,cos(a)-1,-sin(a))
     X=mix(X,delta,1,u);Y=mix(Y,delta,1,v)
     Z=mix(Z,axis,cos(a),sin(a))
   }
 }
 if(R)R*=next/zoom
 zoom=next;render()
}
map.onpointerdown=e=>{
 if(e.button!==0)return
 map.setPointerCapture(e.pointerId)
 tap=pointers.size?null:e
 pointers.set(e.pointerId,e)
}
map.onpointerup=e=>{
 if(tap?.pointerId===e.pointerId)pick(e)
 tap=null
 pointers.delete(e.pointerId)
}
map.onpointercancel=map.onlostpointercapture=e=>{tap=null;pointers.delete(e.pointerId)}
map.onpointerleave=()=>coordinates(Z)
map.onpointermove=e=>{
 const old=pointers.get(e.pointerId)
 if(old){
   if(tap&&hypot(e.clientX-tap.clientX,e.clientY-tap.clientY)<4)return
   tap=null
   const other=[...pointers.values()].find(p=>p.pointerId!==e.pointerId)
   if(other){
     const distance=p=>hypot(other.clientX-p.clientX,other.clientY-p.clientY)
     scale(Math.max(1,distance(e))/Math.max(1,distance(old)),(old.clientX+other.clientX)/2,(old.clientY+other.clientY)/2)
   }
   if(R)rotate((e.clientX-old.clientX)/pointers.size,(e.clientY-old.clientY)/pointers.size)
   pointers.set(e.pointerId,e)
 }else{
   const x=(e.clientX-x0)/R,y=(y0-e.clientY)/R,z=1-x*x-y*y
   coordinates(z<0||!R?Z:mix(mix(X,Y,x,y),Z,1,sqrt(z)))
 }
}
map.onwheel=e=>{e.preventDefault();scale(Math.exp(-Math.sign(e.deltaY)*.14),e.clientX,e.clientY)}
map.ondblclick=e=>{clearSelection();scale(1.55,e.clientX,e.clientY)}
$('north').onclick=()=>{faceNorth(...viewAngles());render()}
const lockButton=$('northLock'),lockKey='lithos.northLock'
function setNorthLock(on){
 northLocked=on
 lockButton.setAttribute('aria-pressed',String(on))
 lockButton.title=on?'North Lock on · Allow free rotation':'North Lock off · Keep north up'
 $('lockState').textContent=on?'Locked':'Free'
 if(on)faceNorth(...viewAngles())
 render()
}
lockButton.onclick=()=>{
 setNorthLock(!northLocked)
 try{localStorage.setItem(lockKey,String(northLocked))}catch{} // Optional in offline or private browsing.
}
$('plus').onclick=()=>scale(1.3)
$('minus').onclick=()=>scale(1/1.3)
$('reset').onclick=()=>{clearSelection();reset()}
$('fold').onclick=()=>{if(small())clearSelection();fold(!$('layers').hidden)}
const dialog=document.querySelector('dialog')
$('info').onclick=()=>dialog.showModal()
$('close').onclick=()=>dialog.close()
$('full').onclick=()=>document.fullscreenElement?document.exitFullscreen():document.documentElement.requestFullscreen()
$('full').hidden=!document.fullscreenEnabled
document.onchange=render
window.onkeydown=e=>{
 if(dialog.open||$('coverage').open||e.ctrlKey||e.metaKey||!R)return
 if(e.key==='Escape'){clearSelection();return}
 if(e.target.tagName==='SELECT')return
 const step=.13*R/zoom
 switch(e.key){
 case 'ArrowLeft':rotate(-step,0);break
 case 'ArrowRight':rotate(step,0);break
 case 'ArrowUp':rotate(0,-step);break
 case 'ArrowDown':rotate(0,step);break
 case 'Home':clearSelection();reset();break
 case '+':case '=':scale(1.3);break
 case '-':scale(1/1.3);break
 default:return
 }
 e.preventDefault()
}
window.onresize=()=>{const wasSmall=small();resize();if(!wasSmall&&small())fold(true)}
reset()
let savedNorthLock=false
try{savedNorthLock=localStorage.getItem(lockKey)==='true'}catch{}
setNorthLock(savedNorthLock)
if(gl){resize();fold(small())}
setup().catch(error=>{$('loading').textContent=error.message;console.error(error)})
