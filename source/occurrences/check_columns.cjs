// node check_columns.cjs reads the shipped artifact. --local compares the original build as well.
const fs=require('node:fs'),z=require('node:zlib'),crypto=require('node:crypto'),assert=require('node:assert/strict')
const restore=require('./mine_columns.cjs')
const hash=()=>crypto.createHash('sha256')
const manifest=JSON.parse(fs.readFileSync('../../provenance.json'))
function compare(m){
 const h=hash()
 for(const r of m.rows)h.update(JSON.stringify(r)+'\n')
 for(const k of Object.keys(m.regional))h.update(JSON.stringify([k,m.regional[k]])+'\n')
 return h.digest('hex')
}
function local(){
 const m=JSON.parse(z.gunzipSync(fs.readFileSync('release/prepack.gz')))
 return compare(m)
}
function shipped(){
 const page=fs.readFileSync('../../index.html')
 assert.equal(hash().update(page).digest('hex'),manifest.archive_sha256)
 assert.ok(page.includes(restore.toString()))
 const atlas=require('./atlas_parts.cjs')
 const blob=Buffer.from(atlas.packaged(manifest).join(''),'base64')
 assert.equal(hash().update(atlas.bundled(manifest)).digest('hex'),manifest.offline_sha256)
 assert.equal(atlas.downloadPage(),fs.readFileSync('../../offline.html','utf8'))
 assert.equal(hash().update(blob).digest('hex'),manifest.payload_sha256['mines.gz'])
 const m=JSON.parse(z.gunzipSync(blob))
 assert.equal(m.storage,manifest.mine_encoding)
 assert.equal(restore(m).rows.length,manifest.mine_records)
 assert.equal(Object.keys(m.regional).length,manifest.regional_records)
 return compare(m)
}
const a=shipped()
if(process.argv.includes('--local')){
 if(global.gc)global.gc()
 assert.equal(a,local())
}
const test=()=>({storage:'point-columns-1',rows:Array.from({length:15},(_,i)=>[i]),regional:[[0,1,[['x','r',0],['v','v',[false]],['s','s',''],['b','b',[[1],[2]]]]]]})
assert.deepEqual(restore(test()).regional['7'],{x:0,v:false,s:'',b:[1,2]})
for(const damage of [v=>v.rows[2].pop(),v=>v.regional.push(...v.regional),v=>v.regional[0][2][0][1]='?',v=>v.storage='unknown']){
 const v=test();damage(v);assert.throws(()=>restore(v))
}
console.log('Verified reconstructed point and regional tables',a)
