function radiusOptions(){return Array.from($('radius').options,o=>Number(o.value));}
function orderByRadius(list){
  if(wider?.tab!==tab)wider=null;
  const btn=$('wider'),matches=wider?.matches,pending=!!wider&&!matches;
  btn.parentElement.hidden=!list.length||opts.radius>=max(...radiusOptions());
  btn.disabled=working||pending;
  press(btn,!!wider);
  $('wideStatus').textContent=matches?matches.filter(m=>m.length).length+' of '+list.length+' match':
    pending?'Checking…':'New sites · within 20°';
  // Sort only the visible list. World pins, worker requests and the selected
  // district keep the same indices, including when returning to score order.
  const ranked=list.map((r,i)=>({r,i,more:matches?.[i]||[]}));
  if(matches)ranked.sort((a,b)=>b.more.length-a.more.length);
  return ranked;
}

// A second view of the current result. It never moves the globe or starts a new search.
function setupRadii(){
  const modal=$('scaleDialog');
  $('wider').title='Prefer fits with more locations in each group and a direction change of at most 20°. Select again to restore score order.';
  $('wider').onclick=()=>{
    if(working||!analysis)return;
    wider=wider?null:{tab};
    if(wider)job.postMessage({type:'wider',tab,request,radii:radiusOptions()});
    renderList();
  };
  $('radii').onclick=()=>{
    if(working||isWorld||!detail)return;
    $('saveScales').disabled=true;
    $('scaleContent').textContent='Checking the same groups at each radius…';
    modal.showModal();
    job.postMessage({type:'radii',tab,index,request,radii:radiusOptions(),lens});
  };
  $('closeScales').onclick=()=>modal.close();
  modal.onclick=e=>{
    const b=modal.getBoundingClientRect();
    if(e.target===modal&&(e.clientX<b.left||e.clientX>b.right||e.clientY<b.top||e.clientY>b.bottom))modal.close();
  };
  modal.onclose=()=>{
    $('saveScales').onclick=null;
    $('scaleContent').replaceChildren();
  };
}

function scaleStatus(row,boundary){
  const {fit,counts,reason,radius}=row;
  const minimum=opts.minimum,ref=radius===opts.radius;
  if(!counts.some(Boolean))return ['No records','No locations in this circle meet the current filters.'];
  if(!fit)return {
    few:['Too few',boundary?'Each group needs '+minimum+' exclusive locations.':'The fit needs '+minimum+' locations with this mineral set.'],
    short:['Too short','The group spans less than 45% of the radius.'],
    wide:['Too wide','The width exceeds one third of the length.'],
    gap:['Large gap','A gap between locations breaks the alignment.'],
    overlap:['Shared','Too many locations qualify for both groups.'],
    close:['Too close','The two group centers are less than '+distance(.15*radius)+' apart.'],
    mixed:['Mixed','Fewer than 76% of at least one group lie on its own side.'],
    apart:['Separated','Too few opposite-group neighbors meet the distance tests.']
  }[reason];
  const direction=ref?'':' · '+round(row.angle)+'° from the original '+(boundary?'A to B direction':'axis');
  if(boundary)return ['Split','Nearest A–B pair '+distance(fit.nearest)+direction+'.'];
  return [fit.type==='line'?'Line':'Band',distance(fit.span)+' long × '+distance(fit.width)+' wide · largest gap '+distance(fit.maxGap)+direction+'.'];
}

// Draw the same north-up extent in a thumbnail, detailed view or saved sheet.
function radiusMap(c,row,size,selected=-1){
  const small=size<150,{sites,fit,radius:R}=row;
  const m=size/2,r=m-(small?4:14),k=r/R,tau=2*Math.PI;
  const X=x=>m+x*k,Y=y=>m-y*k;
  const circle=rad=>{c.beginPath();c.arc(m,m,rad,0,tau);};
  const stroke=(col,w=1,dash=[])=>{
    c.strokeStyle=col;c.lineWidth=w;c.setLineDash(dash);c.stroke();c.setLineDash([]);
  };
  c.save();
  circle(r);c.fillStyle='#0c1924';c.fill();c.clip();
  c.beginPath();c.moveTo(0,m);c.lineTo(size,m);c.moveTo(m,0);c.lineTo(m,size);
  stroke('#253948');
  circle(r/2);stroke('#304353',1,[2,4]);
  if(fit?.type==='boundary'&&!small){
    const field=row.field??=makeField(sites,R);
    c.drawImage(field.layer,m-r,m-r,r*2,r*2);
    c.beginPath();
    for(const path of field.segs)path.forEach(([x,y],i)=>{
      const px=m-r+2*r*x/field.N,py=m-r+2*r*y/field.N;
      if(i)c.lineTo(px,py);else c.moveTo(px,py);
    });
    stroke('#0b1322ba',4);stroke('#f7f7ec',1.9,[6,4]);
  }else if(fit&&fit.type!=='boundary'){
    const {x,y,u,v,lo,hi,left,right}=fit;
    const pt=(a,b)=>[X(x+a*u-b*v),Y(y+a*v+b*u)];
    c.beginPath();c.moveTo(...pt(lo,left));c.lineTo(...pt(hi,left));
    c.lineTo(...pt(hi,right));c.lineTo(...pt(lo,right));c.closePath();
    c.fillStyle='#59e8d02c';c.fill();stroke('#70d6c98a');
    c.beginPath();c.moveTo(...pt(lo,0));c.lineTo(...pt(hi,0));stroke('#f7f7ec',small?1:2,[5,4]);
  }
  if(row.clipped){
    // Project the actual limit around the globe center. It is usually offset
    // from the selected district. Never show excluded ground as an empty survey.
    const {lon,lat,range}=opts.near,project=Minerals.projector(current().lon,current().lat);
    c.save();c.beginPath();c.rect(0,0,size,size);
    for(let i=0;i<256;i++){
      const a=i*tau/256,[x,y]=project(...Minerals.inverse(lon,lat,range*cos(a),range*sin(a)));
      if(i)c.lineTo(X(x),Y(y));else c.moveTo(X(x),Y(y));
    }
    c.closePath();stroke('#f9cc80',1,[4,3]);c.clip('evenodd');
    c.fillStyle='#10161ef2';c.fillRect(0,0,size,size);
    c.beginPath();
    for(let x=-size;x<size;x+=small?6:10){c.moveTo(x,0);c.lineTo(x+size,size);}
    stroke('#b7955f8a');c.restore();
  }
  if(selected>=0){
    const b=current(),w=2*r/row.strips.length;
    c.save();c.translate(m,m);c.rotate(-Math.atan2(b.v,b.u));
    c.fillStyle='#d0e9ff2e';c.fillRect(selected*w-r,-r,w,2*r);
    c.strokeStyle='#d7ebffb5';c.lineWidth=1;c.strokeRect(selected*w-r,-r,w,2*r);c.restore();
  }
  c.restore();
  circle(r);stroke('#486073',1.1);
  const dot=small?2.8:sites.length>400?3.5:sites.length>100?4.5:5.7;
  for(const p of sites){
    const x=X(p.x),y=Y(p.y);
    const rad=p.kind===4?dot*.4:p.kind===0?dot*.6:dot;
    drawSite(c,x,y,p.kind,rad);
    if(!small&&p.tagged){
      c.beginPath();c.arc(x,y,rad+2.6,0,tau);stroke('#ffe393',1.4);
    }
  }
  if(!small){
    c.fillStyle='#b8c9d8';c.font='600 13px "Segoe UI", sans-serif';c.textAlign='left';
    c.fillText('↑ N',10,22);c.fillText(R+' km',10,size-10);
  }
}
function paintRadius(canvas,row,size,selected=-1){
  canvas.width=canvas.height=size*2;
  const c=canvas.getContext('2d');
  c.scale(2,2);radiusMap(c,row,size,selected);
}

function renderRadii({sites,series}){
  const b=current(),boundary=b.type==='boundary',body=$('scaleContent');
  const background=[4,0,3,2,1],names=['Other','A','B','Both','Short lists'];
  const source=[meta.sources[b.s],opts.scope==='mine'?'Mines only':'All locations',
    opts.role==='ore'?'Ore or significant':'All roles',opts.strict?'Strict names':'Broad names included',
    opts.country>=0?meta.countries[opts.country]:'',opts.near?'Within '+opts.near.range+' km of '+latlon(opts.near.lon,opts.near.lat):''].filter(Boolean).join(' · ');
  const N=14,headings=['E','NE','N','NW','W','SW','S','SE'];
  const heading=(round(Math.atan2(b.v,b.u)*4/Math.PI)+8)%8;
  const first=headings[(heading+4)%8],last=headings[heading];
  const title=locationName(b)||districtLabel(b);
  const reference=opts.radius+' km';
  const sum=counts=>counts.reduce((a,v)=>a+v,0);
  for(const row of series){
    row.sites=sites.filter(p=>p.d<=row.radius+1e-8).sort((x,y)=>background.indexOf(x.kind)-background.indexOf(y.kind));
    [row.status,row.explanation]=scaleStatus(row,boundary);
    // Use the ORIGINAL axis for every profile, even if the new fit rotates
    // or fails. For splits it runs across the boundary from A toward B.
    row.strips=Array.from({length:N},()=>[0,0,0,0,0]);
    for(const p of row.sites){
      const f=(p.x*b.u+p.y*b.v)/row.radius;
      row.strips[clamp(Math.floor((f+1)*N/2),0,N-1)][p.kind]++;
    }
    const notes=[];
    if(row.clipped)notes.push('Hatching marks ground outside the '+opts.near.range+' km filter.');
    if(row.depth){
      if(row.depth.some(d=>d[3]))notes.push('Split holds for at least one equal list length.');
      else notes.push(row.depth.some(d=>min(d[1],d[2])>=opts.minimum)?'Split weakens at equal list length.':'Too few equal-length lists to check.');
    }
    if(row.audit?.opposed)notes.push('Other source field flags '+row.audit.opposed+' locations.'+(row.audit.fails?' Split loses support.':''));
    row.note=notes.join(' ');
  }
  body.innerHTML='<div class="scale-intro"><h3>'+esc(title)+'</h3><span>'+esc(latlon(b.lon,b.lat))+
    '</span></div><p>Same center and minerals at every radius. Your original search used '+reference+'.</p>'+
    '<div id="scaleChoices" role="group" aria-label="Radius in kilometers"></div>'+
    '<div class="scale-review"><div class="scale-plot"><canvas id="scaleMap" role="img"></canvas></div>'+
    '<div class="scale-detail"><div id="scaleFacts" aria-live="polite"></div>'+
    '<div class="row spread strip-title"><h3>Locations '+(boundary?'across the split':'along the axis')+'</h3>'+
    '<span id="stripPeak"></span></div><div id="stripChart" role="group" aria-label="Select a strip on the map"></div>'+
    '<div id="stripAxis"></div><p id="stripReadout" aria-live="polite"></p></div></div>'+
    '<div class="scale-foot"><p>'+esc(source)+' · Minimum '+opts.minimum+' per group</p>'+
    '<p>Circles reuse the same records. Empty areas can reflect gaps in reporting. Shapes describe reports and do not establish geology.</p></div>';
  const choices=$('scaleChoices'),chart=$('stripChart'),readout=$('stripReadout');
  function chooseRadius(row){
    const {radius:R,counts:n,sites,fit}=row;
    for(const btn of choices.children)press(btn,+btn.dataset.radius===R);
    const label=R+' km · '+row.status,description=fmt(sites.length)+' '+plural(sites.length,'location');
    const map=$('scaleMap');
    paintRadius(map,row,360);
    map.setAttribute('aria-label',label+' · '+description+' · '+row.explanation);
    const line=(kind,desc)=>'<div class="scale-count">'+symbolHTML(kind)+'<b>'+fmt(n[kind])+'</b><span>'+esc(desc)+'</span></div>';
    const detail=fit&&(fit.type!=='boundary'||row.field.segs.length)?
      key('dash',boundary?'Estimated transition':'Fitted axis'):'';
    $('scaleFacts').innerHTML='<div class="row spread scale-stat"><h3>'+label+'</h3><span>'+description+'</span></div>'+
      '<p>'+esc(row.explanation)+'</p>'+(row.wider?'<p class="wider-match">Wider match · More locations in each group, within 20°.</p>':'')+
      (row.note?'<p class="scale-note">'+esc(row.note)+'</p>':'')+
      line(1,'A · '+idsToName(b.A))+(boundary?line(2,'B · '+groupB(b)):'')+
      '<div class="scale-key">'+[3,0,4].map(i=>n[i]?key(i,fmt(n[i])+' '+(i===4?'with fewer than '+opts.k:names[i].toLowerCase())):'').join('')+
      (lens!==null?'<span class="scale-ring">◯ '+fmt(sites.filter(p=>p.tagged).length)+' '+esc(lensLabel(lens))+'</span>':'')+detail+'</div>';
    const peak=max(...row.strips.map(sum));
    $('stripPeak').textContent='Peak '+fmt(peak)+' · '+first+' → '+last;
    chart.replaceChildren();
    let selected=-1;
    const guide='Select a bar to see its strip on the map. Counts follow the original '+reference+' direction.';
    readout.textContent=guide;
    row.strips.forEach((counts,i)=>{
      const btn=document.createElement('button'),total=sum(counts);
      const km=j=>Number((R*(2*j/N-1)).toFixed(2));
      const text=km(i)+' to '+km(i+1)+' km · '+(total?
        [1,2,3,0,4].filter(k=>counts[k]).map(k=>names[k]+' '+fmt(counts[k])).join(' · '):'No matching records in this strip.');
      btn.type='button';btn.setAttribute('aria-label',text);btn.title=text;
      for(const k of background)if(counts[k]){
        const bar=document.createElement('span');
        bar.style.height=100*counts[k]/peak+'%';bar.style.background=colors[k];
        btn.appendChild(bar);
      }
      press(btn,false);
      btn.onclick=()=>{
        selected=selected===i?-1:i;
        Array.from(chart.children).forEach((el,j)=>press(el,j===selected));
        paintRadius(map,row,360,selected);readout.textContent=selected<0?guide:text;
      };
      chart.appendChild(btn);
    });
    $('stripAxis').innerHTML='<span>−'+R+' km</span><span>Center</span><span>+'+R+' km</span>';
  }
  for(const row of series){
    const btn=document.createElement('button');
    btn.dataset.radius=row.radius;
    const ref=row.radius===opts.radius;
    btn.title=(ref?'Original radius. ':row.wider?'Wider match. ':'')+row.explanation+(row.note?' '+row.note:'');
    btn.setAttribute('aria-label',row.radius+' km · '+row.status+(ref?' · original radius':'')+(row.clipped?' · clipped':''));
    btn.innerHTML='<strong>'+row.radius+' km</strong><canvas aria-hidden="true"></canvas><span'+
      (row.fit?' class="has-fit"':'')+'>'+row.status+'</span>';
    paintRadius(btn.querySelector('canvas'),row,112);
    btn.onclick=()=>chooseRadius(row);choices.appendChild(btn);
  }
  chooseRadius(series.find(row=>row.radius===opts.radius));
  body.scrollTop=0;
  $('saveScales').disabled=false;
  $('saveScales').onclick=()=>saveRadii(series,b,title,source);
}

function saveRadii(series,b,title,source){
  const out=document.createElement('canvas'),c=out.getContext('2d');
  const W=1536,H=560,top=192,boundary=b.type==='boundary',margin=30;
  out.width=W;out.height=top+Math.ceil(series.length/3)*H+115;
  const text=(s,x,y,size,color='#f0f6fa',w=W-margin*2)=>{
    c.font='500 '+size+'px "Segoe UI",sans-serif';c.fillStyle=color;c.fillText(s,x,y,w);
  };
  const subdued='#b4c4d4';
  c.fillStyle='#0a1119';c.fillRect(0,0,W,out.height);
  text('Mineral layers   /   '+title,margin,46,32);
  text(latlon(b.lon,b.lat)+'   ·   Original radius '+opts.radius+' km   ·   '+meta.edition+' edition   ·   '+source,margin,80,19,subdued);
  text('A   ●   '+idsToName(b.A),margin,122,23,colors[1]);
  if(boundary)text('B   ◆   '+groupB(b),margin,157,23,colors[2]);
  if(lens!==null)text('Gold rings · '+lensLabel(lens),W-405,122,19,'#ffe393',370);
  series.forEach((row,i)=>{
    const n=row.counts;
    c.save();c.translate(i%3*W/3+18,top+Math.floor(i/3)*H);
    c.fillStyle='#13202c';c.fillRect(0,0,476,H-20);
    text(row.radius+' km   /   '+row.status,18,38,25,row.fit?colors[1]:'#e0e6ed');
    c.save();c.translate(58,47);radiusMap(c,row,360);c.restore();
    text('A '+n[1]+(boundary?'   B '+n[2]+'   Both '+n[3]:'')+'   Other '+n[0]+(opts.k>1?'   Short lists '+n[4]:''),18,437,19,'#dfe9f2',440);
    text(row.explanation,18,467,17,subdued,440);
    if(row.clipped)text('Hatching marks the distance limit.',18,495,17,colors[2],440);
    if(row.depth)text((row.depth.some(d=>d[3])?'Equal-length split. ':'No equal-length split verified. ')+
      (row.audit?.fails?'Source check loses support.':''),18,522,17,colors[2],440);
    c.restore();
  });
  const threshold=opts.k>1?'Short lists have fewer than '+opts.k+' minerals. ':'Only locations with mineral reports are shown. ';
  text('Minimum '+opts.minimum+' exclusive locations per group. '+threshold+'Dashes show the '+(boundary?'estimated transition.':'fitted axis.'),margin,out.height-72,20,subdued);
  text('These circles reuse the same records. Gaps can reflect survey coverage. A pattern does not establish a geological boundary or production.',margin,out.height-36,20,subdued);
  out.toBlob(blob=>{
    if(!blob){$('saveScales').textContent='Export failed';return;}
    const a=document.createElement('a');
    a.download='mineral-radii-'+b.type+'.png';a.href=URL.createObjectURL(blob);
    a.click();setTimeout(()=>URL.revokeObjectURL(a.href),3000);
  });
}
