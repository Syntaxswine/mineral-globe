// Render every route and verify links within the Central Asia register.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict')
const pamirData=JSON.parse(fs.readFileSync('../../Vugg-Pamir.json'))
const els={},$=k=>els[k]??={},esc=x=>String(x).replaceAll('<','&lt;')
const link=(url,l)=>'<a href="'+url+'">'+l+'</a>'
const show=vm.runInNewContext(fs.readFileSync('pamir.js','utf8')+';pamirView',{pamirData,$,esc,link})
const seen=new Set(),links=new Set()
const opts={repo:'Vugg-',go(k,l){links.add(k);return link('#'+k,l)},pick(i,l,list,v){
 const element=$(i)
 element.items=list.map(a=>a[0]);element.selectedIndex=element.items.indexOf(v)
 assert.ok(element.selectedIndex>=0);element.value=v
 return ''}}
const counts={"controls":4,"atlas":606,"tien":384,"gold":96,"facilities":21,"windows":54,"pairs":159,"growth":12,"fluids":8,"inclusions":75,"bulk":15,"compare":5,"archive":2}
for(const [tab,n]of Object.entries(counts)){
 show(tab,opts)
 const el=$('pmPick')
 assert.equal(new Set(el.items).size,n,tab)
 seen.add('pamir/'+tab)
 for(const [i,key]of el.items.entries()){
  el.selectedIndex=i;el.value=key;el.onchange()
  const html=$('pmRead').innerHTML
  assert.ok(!/undefined|NaN/.test(html),tab+' '+key)
  assert.ok(html.includes('#registers/pamir/'+tab+'/'+key+'"'),tab+' '+key)
  seen.add('pamir/'+tab+'/'+key)
 }
}
for(const k of links)if(k.startsWith('pamir/'))assert.ok(seen.has(k),k)
console.log(seen.size,'routes and',links.size,'targets checked')



function records([cols,values]){
 return values.map(row=>Object.fromEntries(cols.map((k,i)=>[k,row[i]])))
}
const data=Object.fromEntries(Object.keys(counts).filter(k=>k!=='archive').map(k=>[k,records(pamirData[k])]))
const near=(v,w,t=.0001)=>assert.ok(Math.abs(v-w)<t,v+' ≠ '+w)
for(const r of data.bulk){
 const positive=+r.Na + +r.K + 2*(+r.Mg + +r.Ca),negative= +r.Cl + +r.HCO3 + 2*r.SO4
 near(+r.balance_pct,100*(positive-negative)/(positive+negative),.00051)
 near(+r.gas_ratio,r.CO2/r.CH4)
}
for(const r of data.compare){
 const b=data.bulk.find(x=>x.no===r.no)
 for(const id of r.tests.split('|')){
  const t=data.inclusions.find(x=>x.id===id)
  assert.equal(t.phase,b.phase)
  assert.equal(t.sample===b.sample,r.rule==='Literal')
  assert.equal(t.sample.replace(/[- /]/g,''),b.sample.replace(/[- /]/g,''))
  if(t.tab==='35'&&r.factor){
   near(t.c1*b.CH4/b.CO2,+r.factor,.0051)
   assert.equal(r.gas_ratio,t.c1)
  }
 }
}
assert.deepEqual(data.compare.filter(x=>x.factor&&x.rule==='Literal').map(x=>x.sample),['М-273','М-231'])
assert.equal(data.inclusions.find(t=>t.id==='T34-8').c4,'>370')
assert.equal(data.inclusions.find(t=>t.id==='T33-30').c4,'>340 (декр)')
for(const row of data.gold){
 if(!row.lon||!row.sheets)continue
 const test=(x,y)=>Math.max(...row.sheets.split('|').map(s=>{
  const [a,z,n]=s.split('-')
  const w=(+z-31)*360+30*((n-1)%12),top=(a==='K'?44:40)*60-20*Math.floor((n-1)/12)
  x=Math.round(x*60)/60;y=Math.round(y*60)/60
  return Math.round(Math.min(60*x-w,w+30-60*x,top-60*y,60*y-top+20))
 }))
 const d=test(row.lon,row.lat)
 assert.equal(row.book_test,d>0?'Inside':d<0?'Outside':'On edge')
 if(row.trial_lon)assert.ok(test(row.trial_lon,row.trial_lat)>0&&d<0)
}
const totals={original:0,exact:0,relaxed:0},ids=[]
for(const r of data.windows){
 const pairs=data.pairs.filter(t=>r.tag===t.tag)
 assert.equal(r.pairs,pairs.map(t=>t.row).join('|'))
 for(const t of pairs){
  const masked=t.both.split('|').every(v=>['pyrrhotite','quartz','pyrite','gold','molybdenite','chalcopyrite'].includes(v))
  assert.equal(masked,t.result==='All recur')
  if(masked)totals[t.rule]++
  if(masked&&t.rule==='exact')ids.push(t.row)
 }
}
assert.deepEqual(totals,{original:1,exact:4,relaxed:9})
assert.deepEqual(ids,['1','31','32','74'])
const maps=[...data.atlas,...data.tien].filter(t=>t.site)
assert.equal(maps.length,86)
for(const r of maps)assert.ok(links.has('map/'+r.site))
console.log('Gas ratios, charge, sheet edges, all 159 comparisons and 86 mine links checked')

for(const r of data.controls){
 const rank=r.ranked.split('|'),counts=r.histogram.split('|').map(()=>0)
 const exact=data.pairs.filter(p=>p.rule==='exact').map(p=>p.both.split('|'))
 const comb=(i,v)=>{
  if(v.length===4){
   if(r.no==='1'&&!(v[1]<4&&v[2]>=4&&v[2]<8&&v[3]>=12))return
   const test=v.map(j=>rank[j])
   counts[exact.filter(x=>x.every(k=>test.includes(k))).length]++
  }else for(let j=i;j<rank.length;j++)comb(j+1,v.concat(j))
 }
 comb(0,[])
 assert.equal(counts.join('|'),r.histogram)
 assert.equal(counts.reduce((x,y)=>x+y),+r.tested)
}
