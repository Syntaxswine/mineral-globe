// Join adjacent cells into paths so dash length follows bends at any zoom.
function contourPaths(segs){
  const edges=new Map(),seen=new Set(),paths=[];
  const at=p=>round(p[0]*1e5)+','+round(p[1]*1e5);
  segs.forEach((line,i)=>line.forEach((p,j)=>{
    const key=at(p);
    if(!edges.has(key))edges.set(key,[]);
    edges.get(key).push([i,j]);
  }));
  function follow(p){
    const path=[p];
    for(;;){
      const next=edges.get(at(p)).find(([i])=>!seen.has(i));
      if(!next)break;
      const [i,j]=next;seen.add(i);p=segs[i][1-j];path.push(p);
    }
    if(path.length>1)paths.push(path);
  }
  for(const list of edges.values())if(list.length===1)follow(segs[list[0][0]][list[0][1]]);
  for(let i=0;i<segs.length;i++)if(!seen.has(i))follow(segs[i][0]);
  return paths;
}
function makeField(sites,R) {
  const N=168,side=N+1,d=2*R/N;
  const a=new Float32Array(side*side),b=new Float32Array(a.length),ca=new Uint16Array(a.length),cb=new Uint16Array(a.length);
  // A sample contributes only to its own side. Shared or incomplete labels remain visible
  // as separate points. Do not interpolate beyond a local neighborhood.
  for(const p of sites){
    if(p.kind!==1&&p.kind!==2)continue;
    const v=p.kind===1?a:b,counts=p.kind===1?ca:cb;
    const x=(p.x+R)/d,y=(R-p.y)/d,r=.55*R/d,coef=-.5/(.14*R/d)**2;
    for(let j=max(0,Math.ceil(y-r));j<=min(N,y+r);j++)for(let i=max(0,Math.ceil(x-r));i<=min(N,x+r);i++){
      const q=(x-i)**2+(y-j)**2;
      if(q<=r*r){ const t=j*side+i;v[t]+=Math.exp(coef*q);counts[t]++; }
    }
  }
  const layer=document.createElement('canvas');
  layer.width=layer.height=side;
  const c=layer.getContext('2d'),im=c.createImageData(side,side);
  const segs=[],levels=[];
  for(let j=0;j<=N;j++)for(let i=0;i<=N;i++){
    const t=j*side+i;
    if((i-N/2)**2+(j-N/2)**2>(N/2)**2)continue;
    const z=a[t]+b[t],weight=z?a[t]/z:0;
    im.data.set([255-170*weight,161+77*weight,78+132*weight,min(99,43*Math.log1p(z*1.7))],4*t);
    if(i===N||j===N)continue;
    const corners=[t,t+1,t+side+1,t+side];
    function contour(fn,target) {
      const vs=corners.map(fn),ps=[];
      for(let u=0;u<4;u++){
        const h=(u+1)%4,one=vs[u],two=vs[h];
        if((one<0)===(two<0))continue;
        const m=one/(one-two);
        ps.push([i+[m,1,1-m,0][u],j+[0,m,1,1-m][u]]);
      }
      for(let u=1;u<ps.length;u+=2)target.push([ps[u-1],ps[u]]);
    }
    if(ca[t]>=2&&cb[t]>=2&&min(a[t],b[t])>.07)contour(k=>a[k]-b[k],segs);
    if(z>.2) for(const level of [.35,1,2.3,5,10])contour(k=>a[k]+b[k]-level,levels);
  }
  c.putImageData(im,0,0);
  return {layer,segs:contourPaths(segs),levels,N};
}
const colors=['#adbecf','#62efd5','#ffb269','#fff6d3','#81909f'];
function drawSite(C,x,y,kind,r,highlight=false) {
  C.beginPath();
  if(kind===2){let q=r*1.13;C.moveTo(x,y-q);C.lineTo(x+q,y);C.lineTo(x,y+q);C.lineTo(x-q,y);C.closePath();}
  else C.arc(x,y,r,0,Math.PI*2);
  C.lineWidth=kind===0?1.2:1.6;C.strokeStyle=kind===0?colors[0]:'#06141b';
  C.fillStyle=kind===0?'#122135':colors[kind];C.fill();
  if(kind===3){
    C.fillStyle=colors[1];C.fill();
    C.beginPath();C.arc(x,y,r,-Math.PI/2,Math.PI/2);C.fillStyle=colors[2];C.fill();
    C.beginPath();C.arc(x,y,r,0,2*Math.PI);
  }
  if(kind!==4)C.stroke();
  if(highlight){C.strokeStyle='white';C.lineWidth=1.6;C.beginPath();C.arc(x,y,r+4,0,Math.PI*2);C.stroke();}
}
function mapUI(){
  const canvas=$('map'),C=canvas.getContext('2d'),stage=$('stage'),tip=$('tip');
  let w=0,h=0,k=1,base=1,X0=0,Y0=0,dpr=1,sites=[],field=null,focal=null,geo=null;
  let hit=[],pan=null,hot=null,frame=0,showField=true,names=true,ring=null;
  const fingers=new Map();
  const X=x=>w/2+(x-X0)*k,Y=y=>h/2-(y-Y0)*k;
  const visible=(x,y,pad=0)=>x>=-pad&&x<=w+pad&&y>=-pad&&y<=h+pad;
  const symbol=(...args)=>drawSite(C,...args);
  function line(x,y,a,b,col,width=1,dash=[]){
    C.beginPath();C.moveTo(x,y);C.lineTo(a,b);C.strokeStyle=col;C.lineWidth=width;C.setLineDash(dash);C.stroke();C.setLineDash([]);
  }
  function text(str,x,y,size=12,color='#dce6ed',align='left',weight=500,halo=true){
    C.font=weight+' '+size+'px "Segoe UI",sans-serif';C.textAlign=align;C.textBaseline='middle';
    if(halo){C.strokeStyle='#09141ded';C.lineWidth=3.4;C.lineJoin='round';C.strokeText(str,x,y);}
    C.fillStyle=color;C.fillText(str,x,y);
  }
  function zoom(z,x=w/2,y=h/2){
    const prev=k;k=clamp(k*z,base*.55,base*(isWorld?150:18));
    X0+=(x-w/2)*(1/prev-1/k);Y0-=(y-h/2)*(1/prev-1/k);
    queue();
  }
  function fit(){
    if(!meta||!analysis||!w||!h)return;
    X0=0;Y0=0;
    if(isWorld){
      k=base=min((w-10)/360,(h-18)/165);
      if((opts.country>=0||opts.near||!current())&&analysis.xy.length){
        let x0=Infinity,x1=-Infinity,y0=Infinity,y1=-Infinity;
        for(let i=0;i<analysis.xy.length;i+=3){
          const x=analysis.xy[i],y=analysis.xy[i+1];x0=min(x0,x);x1=max(x1,x);y0=min(y0,y);y1=max(y1,y);
        }
        X0=(x0+x1)/2;Y0=(y0+y1)/2;
        k=max(base,min(w*.80/max(.25,x1-x0),h*.72/max(.25,y1-y0),base*100));
      }
    }else if(current() && sites.length){
      const radius=opts.radius,marked=sites.filter(p=>p.kind>=1&&p.kind<=3);
      let x0=Infinity,x1=-Infinity,y0=Infinity,y1=-Infinity;
      for(const p of marked){x0=min(x0,p.x);x1=max(x1,p.x);y0=min(y0,p.y);y1=max(y1,p.y);}
      X0=(x0+x1)/2;Y0=(y0+y1)/2;
      base=k=min(w*.75/max(.7*radius,x1-x0),h*.71/max(.7*radius,y1-y0));
      Y0+=h*.023/k;
    }
    tip.hidden=true;hot=null;queue();
  }
  function nice(v) {
    const p=10**Math.floor(Math.log10(v));
    return ([1,2,5,10].find(t=>p*t>=v)||10)*p;
  }
  function basemap(){
    C.fillStyle='#0b1520';C.fillRect(0,0,w,h);
    if(isWorld&&geo?.naturalWidth){
      C.save();C.globalAlpha=.52;
      C.drawImage(geo,X(-180),Y(90),360*k,180*k);
      C.restore();
    }
    const step=nice((isWorld?66:78)/k);
    for(let x=Math.ceil((X0-w/2/k)/step)*step;X(x)<w;x+=step)line(X(x),0,X(x),h,'#91afcd13');
    for(let y=Math.ceil((Y0-h/2/k)/step)*step;Y(y)>0;y+=step)line(0,Y(y),w,Y(y),'#91afcd13');
  }
  function overview(){
    const xy=analysis.xy;
    C.fillStyle='#94c1cd77';
    const size=clamp(Math.sqrt(k/base)*1.3,1.2,4);
    for(let i=0;i<xy.length;i+=3) {
      const x=X(xy[i]),y=Y(xy[i+1]);
      if(!visible(x,y))continue;
      C.fillRect(x-size/2,y-size/2,size,size);
      if(k/base>3||xy.length<4500)hit.push({x,y,label:'View location',id:xy[i+2],radius:5});
    }
    const list=analysis.lists[tab];
    for(let i=list.length-1;i>=0;i--){
      const b=list[i],x=X(b.lon),y=Y(b.lat);
      if(!visible(x,y))continue;
      const col=i===index?'#ffb468':'#5cedd1';
      C.fillStyle=col+'33';C.beginPath();C.arc(x,y,i===index?13:9,0,Math.PI*2);C.fill();
      symbol(x,y,i===index?2:1,i===index?6:4,i===index);
      hit.push({x,y,label:locationName(b),result:i,radius:11,note:idsToName(b.A)});
    }
    if(list[index]&&visible(X(list[index].lon),Y(list[index].lat))){
      const r=list[index],x=X(r.lon),y=Y(r.lat);
      text(districtLabel(r),x+(x>w*.66?-12:12),y-15,13,'#ffcc98',x>w*.66?'right':'left',600);
    }
    text('Lithos · Mineral layers',14,h-15,11,'#9bacb9');
  }
  function transition(){
    const R=opts.radius,N=field.N;
    C.save();C.beginPath();C.arc(X(0),Y(0),R*k,0,Math.PI*2);C.clip();
    C.drawImage(field.layer,X(-R),Y(R),2*R*k,2*R*k);
    const trace=(paths,color,width)=>{
      C.beginPath();C.strokeStyle=color;C.lineWidth=width;
      for(const path of paths)path.forEach(([x,y],i)=>{
        const a=X(R*(2*x/N-1)),b=Y(R*(1-2*y/N));
        if(i)C.lineTo(a,b);else C.moveTo(a,b);
      });
      C.stroke();
    };
    trace(field.levels,'#b8ede335',.9);
    C.setLineDash([7,6]);
    trace(field.segs,'#0c131afa',5);trace(field.segs,'#f4f6ec',2.2);
    C.restore();
  }
  function shape(r){
    const p=(d,f)=>[X(r.x+r.u*d-r.v*f),Y(r.y+r.v*d+r.u*f)];
    const edge=[p(r.lo,r.left),p(r.hi,r.left),p(r.hi,r.right),p(r.lo,r.right)];
    C.beginPath();edge.forEach(([x,y],i)=>i?C.lineTo(x,y):C.moveTo(x,y));C.closePath();
    C.fillStyle='#42f0d327';C.fill();C.strokeStyle='#70f4da86';C.lineWidth=1.2;C.stroke();
    const a=p(r.lo,0),b=p(r.hi,0);
    line(...a,...b,'#72fce2',1.8,[6,5]);
    for(const t of [r.lo,r.hi])line(...p(t,-5/k),...p(t,5/k),'#82ffe9',2);
  }
  function district(){
    const r=current();
    if(!r||!sites.length)return;
    const R=opts.radius;
    C.beginPath();C.arc(X(0),Y(0),R*k,0,Math.PI*2);
    C.strokeStyle='#91aabc63';C.lineWidth=1;C.setLineDash([3,6]);C.stroke();C.setLineDash([]);
    if(showField){
      if(r.type==='boundary'&&field)transition();else if(r.type!=='boundary')shape(r);
    }
    const bins=[],labels=[],rings=[];
    const r0=clamp(5.4*Math.sqrt(k/base)*min(1,Math.sqrt(95/sites.length)),2.4,8);
    for(const p of sites){
      const {kind,id}=p,x=X(p.x),y=Y(p.y);
      if(!visible(x,y,10)) continue;
      const marked=ring!==null&&p.layers.includes(ring);
      const dim=focal!==null&&kind!==focal;
      const radius=kind===4?1.7:kind===0?r0*.65:r0;
      C.globalAlpha=dim ? .17 : kind===4 ? .6 : ring!==null&&!marked ? .46 : 1;
      symbol(x,y,kind,radius,hot===id);
      if(marked&&!dim)rings.push([x,y,radius+3]);
      C.globalAlpha=1;
      const label=shortName(p.label);
      hit.push({x,y,id,label:p.label,note:groupTitle(kind)+' · '+p.reports+' '+plural(p.reports,'record'),radius:radius+5});
      if(!dim && (marked||ring===null&&kind>0&&kind<4) && names&&label)labels.push({x,y,kind,label,id});
    }
    for(const [x,y,radius] of rings){
      C.beginPath();C.arc(x,y,radius,0,Math.PI*2);C.lineWidth=1.6;C.strokeStyle='#ffec9c';C.stroke();
    }
    if(names){
      const heights=w<550?4:9;
      const ordered=labels.sort((a,b)=>a.id-b.id);
      for(const p of ordered){
        if(bins.length>=heights)break;
        const {label,x,y,kind}=p;
        const len=label.length*6.7+9;
        for(const [x0,y0] of [[x+11,y-8],[x+11,y+9],[x-11-len,y-8],[x-11-len,y+10]]){
          if(x0<7||x0+len>w-45||y0<63||y0>h-40)continue;
          if(bins.some(([a,b,c])=>abs(b-y0)<38&&x0<a+c+22&&x0+len>a-22))continue;
          if(hit.some(q=>q.x>x0-6&&q.x<x0+len+5&&abs(q.y-y0)<11)) continue;
          text(label,x0,y0,12,kind===1?'#bcf9ec':kind===2?'#ffdaaf':'#e9e9ff','left',540);
          bins.push([x0,y0,len]);break;
        }
      }
    }
    const d=nice(min(76,w*.1)/k);
    const length=d*k;
    line(17,h-23,17+length,h-23,'#c0d4dd',1.3);
    for(const x of [17,17+length])line(x,h-27,x,h-20,'#c0d4dd',1.3);
    text(distance(d),17+length/2,h-36,11,'#d1dfea','center');
    text('N',w-31,24,12,'#cbdde4','center',600);
    C.beginPath();C.moveTo(w-31,33);C.lineTo(w-36,49);C.lineTo(w-31,46);C.lineTo(w-26,49);C.closePath();C.fillStyle='#bed6e4';C.fill();
    text('Lithos · Mineral layers',w-13,h-14,10,'#90a2af','right');
  }
  function render(){
    frame=0;hit=[];
    if(!w||!h)return;
    C.setTransform(dpr,0,0,dpr,0,0);
    basemap();
    if(!analysis)return;
    if(isWorld)overview();else district();
  }
  function queue(){if(!frame)frame=requestAnimationFrame(render);}
  function resize(){
    w=canvas.clientWidth;h=canvas.clientHeight;dpr=min(devicePixelRatio||1,2);
    if(!w||!h)return;
    canvas.width=round(w*dpr);canvas.height=round(h*dpr);fit();queue();
  }
  function hitTest(x,y){
    let best=null,delta=Infinity;
    for(let i=hit.length-1;i>=0;i--){
      const r=hit[i],d=hypot(x-r.x,y-r.y);
      if(d<=r.radius&&d<delta){delta=d;best=r;}
    }
    return best;
  }
  function at(e){const b=canvas.getBoundingClientRect();return [e.clientX-b.left,e.clientY-b.top];}
  function end(){pan=null;tip.hidden=true;hot=null;queue();}
  function pinch(){
    const [[x,y],[x1,y1]]=Array.from(fingers.values());
    return {x:(x+x1)/2,y:(y+y1)/2,d:max(1,hypot(x-x1,y-y1))};
  }
  let pair;
  canvas.onpointerdown=e=>{
    const [x,y]=at(e);canvas.setPointerCapture(e.pointerId);fingers.set(e.pointerId,[x,y]);
    tip.hidden=true;
    if(fingers.size===2){pair=pinch();pan=null;return;}
    if(fingers.size===1)pan={x,y,X0,Y0};
  };
  canvas.onpointermove=e=>{
    const [x,y]=at(e);
    if(fingers.has(e.pointerId))fingers.set(e.pointerId,[x,y]);
    if(fingers.size>=2){
      const q=pinch();X0-=(q.x-pair.x)/k;Y0+=(q.y-pair.y)/k;zoom(q.d/pair.d,q.x,q.y);pair=q;return;
    }
    if(pan){
      X0=pan.X0-(x-pan.x)/k;Y0=pan.Y0+(y-pan.y)/k;queue();return;
    }
    if(e.pointerType==='touch')return;
    const p=hitTest(x,y);
    tip.hidden=!p;canvas.style.cursor=p?'pointer':'grab';
    if(p){
      tip.innerHTML='<strong>'+esc(p.label)+'</strong><small>'+esc(p.note||'Inspect records')+'</small>';
      tip.style.left=clamp(x+15,5,w-tip.offsetWidth-6)+'px';tip.style.top=clamp(y-12-tip.offsetHeight,5,h-tip.offsetHeight-6)+'px';
    }
    if(hot!==p?.id){hot=p?.id;queue();}
  };
  canvas.onpointerup=e=>{
    fingers.delete(e.pointerId);
    const [x,y]=at(e);
    if(pan&&hypot(x-pan.x,y-pan.y)<5){
      const p=hitTest(x,y);
      if(p?.result!=null)select(tab,p.result);
      else if(p)inspect(p.id,false);
    }
    end();
  };
  canvas.onpointercancel=e=>{fingers.delete(e.pointerId);end();};
  canvas.onpointerleave=()=>{if(!fingers.size)end();};
  canvas.ondblclick=e=>zoom(1.8,...at(e));
  canvas.onwheel=e=>{e.preventDefault();tip.hidden=true;zoom(Math.exp(clamp(-e.deltaY*(e.deltaMode?15:1),-140,140)*.002),...at(e));};
  $('center').onclick=fit;$('zin').onclick=()=>zoom(1.45);$('zout').onclick=()=>zoom(1/1.45);
  $('zones').onclick=()=>{showField=!showField;press($('zones'),showField);queue();};
  $('labels').onclick=()=>{names=!names;press($('labels'),names);queue();};
  const observer=new ResizeObserver(resize);
  observer.observe(stage);resize();
  return {
    geo:data=>{geo=data;queue();},
    resize,
    dispose(){observer.disconnect();cancelAnimationFrame(frame);},
    // Supply geographic coordinates to the native orthographic renderer.
    // These are the same fitted paths and positions shown in the detail pane.
    overlay(){
      const r=current(),R=opts.radius;
      const lonlat=(x,y)=>Minerals.inverse(r.lon,r.lat,x,y);
      const points=sites.map(p=>({coords:lonlat(p.x,p.y),id:p.id,kind:p.kind,label:shortName(p.label),
        tagged:ring!==null&&p.layers.includes(ring)}));
      const marked=sites.filter(p=>p.kind>0&&p.kind<4);
      const xs=marked.map(p=>p.x),ys=marked.map(p=>p.y);
      const center=lonlat((min(...xs)+max(...xs))/2,(min(...ys)+max(...ys))/2);
      const extent=max(.43*R,(max(...xs)-min(...xs))/2,(max(...ys)-min(...ys))/2);
      let paths=[],polygon=[];
      let levels=[];
      if(showField&&field){
        const convert=path=>path.map(([x,y])=>lonlat(R*(2*x/field.N-1),R*(1-2*y/field.N)));
        paths=field.segs.map(convert);
        levels=contourPaths(field.levels).map(convert);
      }else if(showField&&r.type!=='boundary'){
        const ends=(t,f)=>lonlat(r.x+r.u*t-r.v*f,r.y+r.v*t+r.u*f);
        paths=[[ends(r.lo,0),ends(r.hi,0)]];
        polygon=[ends(r.lo,r.left),ends(r.hi,r.left),ends(r.hi,r.right),ends(r.lo,r.right)];
      }
      return {points,paths,levels,polygon,center,extent,radius:R,
        title:locationName(r),a:idsToName(r.A),b:r.type==='boundary'?groupB(r):'',
        caption:showField?$('caption').textContent:'Estimate hidden · Select a marker to inspect its listing.',tag:ring===null?'':meta.labels[ring],names,
        line:r.type!=='boundary',na:detail.totals[1],nb:detail.totals[2]};
    },
    highlight:kind=>{focal=kind;queue();},
    ring:id=>{ring=id;queue();},
    view(data){
      sites=data?.sites.slice().sort((a,b)=>[1,2,2,3,0][a.kind]-[1,2,2,3,0][b.kind])||[];
      field=(!isWorld&&current()?.type==='boundary')?makeField(sites,opts.radius):null;
      focal=null;ring=null;$('layers').hidden=isWorld;fit();
      return field?.segs.length||0;
    },
    save(){
      render();
      const out=document.createElement('canvas'),c=out.getContext('2d'),factor=clamp(1150/w,1,2.5);
      const width=round(w*factor),height=round(h*factor);
      const detail=$('place').textContent,where=$('where').textContent;
      const r=current();
      const rows=isWorld?[$('caption').textContent]:[
        idsToName(r.A)+'  ·  '+(r.a??r.n)+' '+(r.both?'exclusive ':'')+'locations',
        r.type==='boundary'?groupB(r)+'  ·  '+r.b+' '+(r.both?'exclusive ':'')+'locations':'Span '+distance(r.span)+'   /   Width '+distance(r.width),
        $('caption').textContent];
      if(!isWorld&&ring!==null)rows.push('Gold rings · '+meta.labels[ring]);
      if(!isWorld)rows.push('Recorded minerals only. Survey coverage varies. A pattern does not establish production or a geological boundary.');
      out.width=width;out.height=height+115+rows.length*25;
      c.fillStyle='#101922';c.fillRect(0,0,out.width,out.height);
      function print(str,y,color,size=16){
        c.font='500 '+size+'px "Segoe UI",sans-serif';c.fillStyle=color;c.fillText(str,24,y,width-48);
      }
      print('Mineral layers  /  '+detail,33,'#f0f6fa',23);print(where,60,'#acbfcd',15);
      c.drawImage(canvas,0,78,width,height);
      rows.forEach((s,i)=>print(s,height+107+25*i,isWorld?'#bccdd9':i===0?'#6eedda':i===1&&r.type==='boundary'?'#ffc38b':'#a9b8c7'));
      out.toBlob(blob=>{
        if(!blob)return message('Image export failed.');
        const a=document.createElement('a');a.download='mineral-'+(isWorld?'world':tab)+'-'+(index+1)+'.png';
        a.href=URL.createObjectURL(blob);a.click();setTimeout(()=>URL.revokeObjectURL(a.href),3000);
      });
    }
  };
}
