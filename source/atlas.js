const $=id=>document.getElementById(id)
const icons={
 info:'M12 3a9 9 0 1 0 .01 0M12 11v5M12 8v.2',full:'M4 9V4h5m6 0h5v5m0 6v5h-5m-6 0H4v-5',
 layers:'M2 7l10-5 10 5-10 5zM2 12l10 5 10-5M2 17l10 5 10-5',up:'M6 15l6-6 6 6',
 fault:'M2 16l7-6 4 4 9-9M4 6l4-3M16 20l4-4',type:'M5 7V4h14v3M12 4v16M8 20h8',
 grid:'M12 2a10 10 0 1 0 .01 0M12 2q-9 10 0 20 9-10 0-20M2 12h20',
 home:'M3 11l9-8 9 8M5 10v10h5v-6h4v6h5V10',plus:'M4 12h16M12 4v16',minus:'M4 12h16',
 target:'M12 5a7 7 0 1 0 .01 0M12 2v5M12 17v5M2 12h5M17 12h5'
}
for(const el of document.querySelectorAll('[data-icon]')){
 const label=el.innerHTML
 el.innerHTML='<svg style="display:block" viewBox="0 0 24 24"><path d="'+icons[el.dataset.icon]+'"/></svg>'+(label?'<span>'+label+'</span>':'')
}
const map=$('map'),ctx=map.getContext('2d'),gl=$('earth').getContext('webgl2',{alpha:true,premultipliedAlpha:false})
const rad=Math.PI/180,{sin,cos,sqrt,atan2,asin,hypot}=Math
const xyz=([lon,lat])=>[sin(lon*rad)*cos(lat*rad),sin(lat*rad),cos(lon*rad)*cos(lat*rad)]
const dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2]
const mix=(a,b,c,s)=>a.map((x,i)=>x*c+b[i]*s)
let X,Y,Z,R,x0,y0,w,h,dpr,zoom,ready=false,queued=false
function orient(lon,lat){
 X=[cos(lon*rad),0,-sin(lon*rad)]
 Y=xyz([lon,lat+90]);Z=xyz([lon,lat])
}
let northLocked=false
function viewAngles(){
 return [atan2(Z[0],Z[2]),atan2(Z[1],hypot(Z[0],Z[2]))]
}
function faceNorth(lon,lat){
 // Stop at a pole. Continuing over it would reverse the compass.
 orient(lon/rad,Math.max(-90,Math.min(90,lat/rad)))
}
function rotate(dx,dy){
 if(northLocked){
   const [lon,lat]=viewAngles()
   // Compensate for converging meridians, with bounded sensitivity near the poles.
   faceNorth(lon-dx/(R*Math.max(.35,cos(lat))),lat+dy/R)
   return render()
 }
 const a=dx/R,b=-dy/R
 ;[X,Z]=[mix(X,Z,cos(a),sin(a)),mix(Z,X,cos(a),-sin(a))]
 ;[Y,Z]=[mix(Y,Z,cos(b),sin(b)),mix(Z,Y,cos(b),-sin(b))]
 render()
}
function reset(){orient(-128,18);zoom=1;render()}
function resize(){
 w=innerWidth;h=innerHeight;dpr=Math.min(devicePixelRatio,2)
 for(const c of document.querySelectorAll('canvas')){c.width=w*dpr;c.height=h*dpr}
 ctx.scale(dpr,dpr)
 const stars=$('stars').getContext('2d')
 stars.scale(dpr,dpr)
 let seed=17
 const rand=()=> (seed=seed*16807%2147483647)/2147483647
 for(let j=0;j<w*h/850;j++){
   stars.fillStyle='rgba(196,222,255,'+(.1+rand()**3*.65)+')'
   stars.beginPath();stars.arc(rand()*w,rand()*h,.25+rand()**3*.95,0,7);stars.fill()
 }
 gl.viewport(0,0,gl.drawingBufferWidth,gl.drawingBufferHeight)
 render()
}
const small=()=>w<=840||h<=630
function fold(state){
 $('layers').hidden=state
 $('fold').style.transform=state?'rotate(180deg)':''
 $('fold').setAttribute('aria-expanded',!state)
 render()
}
let program
async function setup(){
 if(!gl)throw Error('Enable WebGL 2 to explore this atlas.')
 program=gl.createProgram()
 function shader(type,source){
   const s=gl.createShader(type)
   gl.shaderSource(s,'#version 300 es\n'+source);gl.compileShader(s)
   if(!gl.getShaderParameter(s,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(s))
   gl.attachShader(program,s)
 }
 shader(gl.VERTEX_SHADER,`void main(){
 gl_Position=vec4(gl_VertexID==1?3.:-1.,gl_VertexID==2?3.:-1.,0.,1.);
 }`)
 shader(gl.FRAGMENT_SHADER,`precision highp float;
 uniform vec3 view;
 uniform mat3 basis;
 uniform vec2 enabled;
 uniform sampler2D relief,porphyry,sediment,provinces,rocks,karst,worldKarst;
 uniform sampler2D geothermal;
 uniform bool showHeat;
 uniform float pixelRatio;
 uniform int highlight;
 out vec4 color;
 void main(){
 vec2 p=(gl_FragCoord.xy-view.xy)/view.z;
 float r=length(p);
 if(r>1.){
 color=vec4(.20,.62,.96,.6*exp(-110.*(r-1.))+.17*exp(-22.*(r-1.)));return;
 }
 vec3 n=vec3(p,sqrt(max(0.,1.-r*r)));
 vec3 v=basis*n;
 vec2 uv=vec2(.5+atan(v.x,v.z)/6.2831853,.5-asin(clamp(v.y,-1.,1.))/3.14159265);
 vec2 dx=dFdx(uv),dy=dFdy(uv);
 dx.x-=round(dx.x);dy.x-=round(dy.x);
 vec3 land=textureGrad(relief,uv,dx,dy).rgb;
 // Match category IDs exactly, without interpolating neighboring formations.
 bool gap=false;
 if(highlight>=110){
   int code=int(round(texture(worldKarst,uv).r*255.));
   if(code>0 && (highlight==110 || (highlight==111 && code<=2) || (highlight==112 && code>=3))){
     land=mix(land,vec3(.08,.95,.82),.74);
   }
 }else if(highlight==101||highlight==102){
   vec2 local=vec2(fract(uv.x+12./360.)*360./132.,(uv.y*180.-12.)/66.);
   int flags=0;
   if(local.x<1. && local.y>=0. && local.y<1.)flags=int(round(texture(karst,local).r*255.));
   bool carbonate=highlight==101;
   gap=(flags & (carbonate?1:2))==0;
   if((flags & (carbonate?12:48))!=0)land=mix(land,vec3(.10,.97,.83),.79);
 }else if(highlight!=0){
   int code=highlight>0 ? int(round(texture(provinces,uv).b*255.)) : int(round(texture(rocks,uv).r*255.));
   gap=code==0 || (highlight<0 && (code==11 || code==15 || code==16));
   if(code==abs(highlight))land=mix(land,vec3(.10,.94,.83),.64);
 }
 if(gap){
   float line=1.-smoothstep(.015,.075,abs(fract((gl_FragCoord.x-gl_FragCoord.y)/(12.*pixelRatio))-.5));
   land=mix(land,vec3(.055,.10,.16),.53)+vec3(.095,.125,.15)*line;
 }
 float a=textureGrad(porphyry,uv,dx,dy).r*enabled.x;
 float b=textureGrad(sediment,uv,dx,dy).r*enabled.y;
 land=mix(land,vec3(1.,.66,.08),.85*sqrt(a));
 land=mix(land,vec3(1.,.38,.74),.82*sqrt(b));
 if(showHeat){
   vec4 cell=texture(geothermal,uv);
   land=mix(land,cell.rgb,.84*cell.a);
 }
 float light=dot(n,normalize(vec3(-.45,.55,1.)));
 land*=.71+.42*light;
 land+=vec3(.16,.44,.72)*pow(1.-n.z,3.)+vec3(.38,.55,.62)*pow(1.-n.z,16.);
 color=vec4(land,1.);
 }`)
 gl.linkProgram(program)
 if(!gl.getProgramParameter(program,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(program))
 gl.useProgram(program)
 for(const [i,key] of ['relief','porphyry','sediment','provinces','rocks','karst','worldKarst'].entries()){
   let img=new Image();img.src=assets[i];await img.decode()
   if(i>=3)saveLookup(key,img)
   const max=gl.getParameter(gl.MAX_TEXTURE_SIZE)
   if(img.width>max){
    const c=document.createElement('canvas');c.width=max;c.height=max/2
    const context=c.getContext('2d')
    context.imageSmoothingEnabled=i<3
    context.drawImage(img,0,0,max,max/2);img=c
   }
   gl.activeTexture(gl.TEXTURE0+i);gl.bindTexture(gl.TEXTURE_2D,gl.createTexture())
   gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE)
   gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,i>=3?gl.NEAREST:gl.LINEAR_MIPMAP_LINEAR)
   if(i>=3)gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.NEAREST)
   const gray=i!==0&&i!==3
   gl.texImage2D(gl.TEXTURE_2D,0,gray?gl.R8:gl.RGBA8,gray?gl.RED:gl.RGBA,gl.UNSIGNED_BYTE,img)
   if(i<3)gl.generateMipmap(gl.TEXTURE_2D)
   gl.uniform1i(uniform(key),i)
   if(gl.getError())throw Error('Could not load map textures.')
 }
 setupHeat()
 ready=true;$('loading').hidden=true;render()
}
const uniform=k=>gl.getUniformLocation(program,k)
const paths=Object.entries(lines).map(([k,list])=>[k,list.map(line=>line.map(xyz))])
const grid=[]
for(let i=-165;i<=180;i+=15)grid.push(Array.from({length:181},(_,j)=>xyz([i,j-90])))
for(let i=-75;i<=75;i+=15)grid.push(Array.from({length:361},(_,j)=>xyz([j-180,i])))
const labels=[
 [-101,49,'North American'],[-51,-15,'South American'],[-99,-19,'Nazca'],[-150,4,'Pacific'],[164,23,'Pacific'],[-74,15,'Caribbean'],[-95,7,'Cocos'],[15,13,'African'],[70,51,'Eurasian'],[78,15,'Indian'],[128,-26,'Australian'],[46,23,'Arabian'],[134,18,'Philippine Sea'],[49,-14,'Somali'],[-30,-73,'Antarctic'],[130,-74,'Antarctic'],[-45,-58,'Scotia']
]
function stroke(list,color,width){
 ctx.beginPath()
 for(const line of list){
   let pen=false
   for(const v of line){
     if(dot(v,Z)<.012){pen=false;continue}
     const x=x0+R*dot(v,X),y=y0-R*dot(v,Y)
     if(pen)ctx.lineTo(x,y);else ctx.moveTo(x,y)
     pen=true
   }
 }
 if(width>1){ctx.lineWidth=width+1.5;ctx.strokeStyle='#07101b88';ctx.stroke()}
 ctx.strokeStyle=color;ctx.lineWidth=width;ctx.stroke()
}
function coordinates(v){
 const lat=asin(Math.max(-1,Math.min(1,v[1])))/rad,lon=atan2(v[0],v[2])/rad
 $('coords').textContent=Math.abs(lat).toFixed(2)+'° '+(lat<0?'S':'N')+'   '+Math.abs(lon).toFixed(2)+'° '+(lon<0?'W':'E')
}
function render(){
 if(queued)return
 queued=true;requestAnimationFrame(draw)
}
function draw(){
 queued=false
 if(!ready)return
 const left=small()||$('layers').hidden?0:276,right=small()?0:48
 x0=(w+left-right)/2;y0=h*.515
 if(small()&&inspected&&h>w){
   // Keep a visited site above the bottom sheet without changing the zoom.
   y0=Math.min(y0,(112+$('detail').getBoundingClientRect().top)/2)
 }
 R=Math.min((w-left-right)*.46,h*.438)*zoom
 gl.uniform3f(uniform('view'),x0*dpr,(h-y0)*dpr,R*dpr)
 gl.uniformMatrix3fv(uniform('basis'),false,[...X,...Y,...Z])
 gl.uniform2f(uniform('enabled'),+$('por').checked,+$('sed').checked)
 gl.uniform1i(uniform('highlight'),Number($('geology').value))
 gl.uniform1f(uniform('pixelRatio'),dpr)
 gl.uniform1i(uniform('showHeat'),+$('heatMode').value!==0)
 gl.drawArrays(gl.TRIANGLES,0,3)
 ctx.clearRect(0,0,w,h)
 if($('grid').checked)stroke(grid,'#caedff38',.65)
 ctx.lineCap='round';ctx.lineJoin='round'
 drawFaults()
 if($('plates').checked)for(const [key,list] of paths){
   stroke(list,['CRB','OSR'].includes(key)?'#52e3ff':key.endsWith('TF')?'#d3a2ff':'#ff806a',Math.min(2.6,1.95*zoom**.25))
 }
 if($('names').checked){
   ctx.save();ctx.textAlign='center';ctx.shadowColor='#000';ctx.shadowBlur=4
   const boxes=[],drawn=new Set()
   for(const [lon,lat,name] of labels){
    const v=xyz([lon,lat]),depth=dot(v,Z)
    if(depth<.32||drawn.has(name))continue
    const x=x0+R*dot(v,X),y=y0-R*dot(v,Y)
    const tiny=['Cocos','Caribbean','Arabian','Scotia'].includes(name)
    if(tiny&&R<480)continue
    ctx.font='600 '+Math.max(9,Math.min(13,R/33)*(tiny?.85:1))+'px Segoe UI, sans-serif'
    ctx.letterSpacing='1.6px'
    const width=ctx.measureText(name.toUpperCase()).width/2
    if(hypot(Math.abs(x-x0)+width,Math.abs(y-y0)+14)>R||boxes.some(([a,b,c])=>Math.abs(x-a)<width+c+6&&Math.abs(y-b)<34))continue
    boxes.push([x,y,width])
    drawn.add(name)
    ctx.fillStyle='#f4fbffe0'
    for(const [j,t] of [name.toUpperCase(),'PLATE'].entries()){
      ctx.lineWidth=2;ctx.strokeStyle='#07152966';ctx.strokeText(t,x,y+15*j);ctx.fillText(t,x,y+15*j)
    }
   }
   ctx.restore()
 }
 drawRecords()
 $('needle').style.transform='rotate('+atan2(X[1],Y[1])+'rad)'
 $('zoom').textContent=zoom.toFixed(2)+'×'
 coordinates(Z)
}
