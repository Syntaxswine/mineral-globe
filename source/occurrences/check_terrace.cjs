// Render every route and verify links within the Argentina register.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict')
const terraceData=JSON.parse(fs.readFileSync('../../Vugg-Terrace.json'))
const els={},$=k=>els[k]??={},esc=x=>String(x).replaceAll('<','&lt;')
const link=(url,l)=>'<a href="'+url+'">'+l+'</a>'
const show=vm.runInNewContext(fs.readFileSync('terrace.js','utf8')+';terraceView',{terraceData,$,esc,link})
const seen=new Set(),links=new Set()
const opts={repo:'Vugg-',go(k,l){links.add(k);return link('#'+k,l)},pick(i,l,list,v){
 const element=$(i)
 element.items=list.map(a=>a[0]);element.selectedIndex=element.items.indexOf(v)
 assert.ok(element.selectedIndex>=0);element.value=v
 return ''}}
const counts={"sites":2576,"deposits":3558,"sequence":3523,"annual":48,"inclusions":24,"growth":18,"waters":233,"archive":3}
for(const [tab,n]of Object.entries(counts)){
 show(tab,opts)
 const el=$('tePick')
 assert.equal(new Set(el.items).size,n,tab)
 seen.add('terrace/'+tab)
 for(const [i,key]of el.items.entries()){
  el.selectedIndex=i;el.value=key;el.onchange()
  const html=$('teRead').innerHTML
  assert.ok(!/undefined|NaN/.test(html),tab+' '+key)
  assert.ok(html.includes('#registers/terrace/'+tab+'/'+key+'"'),tab+' '+key)
  seen.add('terrace/'+tab+'/'+key)
 }
}
for(const k of links)if(k.startsWith('terrace/'))assert.ok(seen.has(k),k)
console.log(seen.size,'routes and',links.size,'targets checked')


// Replay from the raw index cells without trusting the generated lag or source-row fields.
function records([cols,values]){
 return values.map(v=>Object.fromEntries(v.map((x,i)=>[cols[i],x])))
}
const list=records(terraceData.deposits).filter(v=>v.index_row).sort((a,b)=>a.index_row-b.index_row)
const trials=records(terraceData.sequence),stream=[]
for(const r of list){
 if(r.index_lon)stream.push([r.index_row,r.index_lat,r.index_lon])
 for(const x of [r.index_name,r.index_products])if(/^-\d+\.\d+ -\d+\.\d+$/.test(x))stream.push([r.index_row,...x.split(' ')])
}
assert.equal(stream.length,3523)
const fail=[]
for(const [i,t]of trials.entries()){
 const a=list[i]
 assert.equal(a.number,t.number)
 assert.deepEqual([t.source_row,t.test_lat,t.test_lon],stream[i])
 if(a.card_name&&(t.test_lat!==a.card_lat||t.test_lon!==a.card_lon))fail.push(t.number)
}
assert.deepEqual(fail.sort(),['26196','5013','5052'])
assert.equal(trials.filter(t=>t.raw==='Over 1 km'&&t.test==='Within 20 m').length,2123)
assert.equal(trials.filter(t=>t.raw==='Within 20 m'&&t.test!=='Within 20 m').length,0)
const incl=records(terraceData.inclusions)
assert.deepEqual(incl.filter(r=>r.Tice_C==='-2.5').map(r=>r.NaCl_eq_wt_pct),['4.074','4.153','4.074'])
for(const r of incl){
 if(r.Tice_C){
  const x=-r.Tice_C
  assert.ok(Math.abs(+r.Bodnar_wt_pct-x*(1.78-x*(.0442-.000557*x)))<5.1e-7)
 }
}
const waters=records(terraceData.waters)
for(const r of waters){
 if(['na','k','ca','mg','hco3','so4','cl'].some(x=>!r[x+'_mgl']||+r[x+'_mgl']<0)||+r.co3_mgl<0){
  assert.equal(r.residual_pct,'')
  continue
 }
 const p=r.ca_mgl*2/40.078+r.mg_mgl*2/24.305+r.na_mgl/22.9898+r.k_mgl/39.0983
 const n=r.hco3_mgl/61.0168+2*r.so4_mgl/96.06+r.cl_mgl/35.45
 function check(x,v){
  assert.notEqual(v,'')
  assert.ok(Math.abs(+v-100*(p-x)/(p+x))<5.1e-7)
 }
 check(n,r.residual_pct)
 if(r.co3_mgl)check(n+2*r.co3_mgl/60.0089,r.with_carbonate_pct)
 else assert.equal(r.with_carbonate_pct,'')
}
console.log('Coordinate stream, card exceptions, inclusion equation and water screen replayed')
