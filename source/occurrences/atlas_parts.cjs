// The compressed, filtered public index is unchanged. Store independently verifiable
// pieces small enough for Git and usable beside index.html in a local checkout.
const fs=require('node:fs'),crypto=require('node:crypto'),assert=require('node:assert/strict')
const hash=bytes=>crypto.createHash('sha256').update(bytes).digest('hex')
const read=file=>fs.readFileSync('../../'+file)
const chunk=18*1024*1024 // multiple of three so base64 joins without padding midstream
const prefix='document.currentScript.mineBlock="',suffix='";\n'
function split(bytes){
 const parts=[]
 for(let i=0;i<bytes.length;i+=chunk){
  const data=bytes.subarray(i,i+chunk)
  const code=prefix+data.toString('base64')+suffix
  const file='Vugg-index-'+String(parts.length+1).padStart(3,'0')+'.js'
  fs.writeFileSync('../../'+file,code)
  parts.push({file,bytes:code.length,sha256:hash(code)})
 }
 return parts
}
function packaged(manifest){
 const pieces=manifest.mine_parts.map(({file,sha256,bytes},i)=>{
  assert.equal(file,'Vugg-index-'+String(i+1).padStart(3,'0')+'.js')
  const src=read(file)
  assert.equal(hash(src),sha256,file)
  assert.equal(src.length,bytes)
  const code=src.toString('ascii')
  assert.ok(code.startsWith(prefix)&&code.endsWith(suffix))
  return code.slice(prefix.length,-suffix.length)
 })
 const blob=Buffer.from(pieces.join(''),'base64')
 assert.equal(hash(blob),manifest.payload_sha256['mines.gz'])
 return pieces
}
// Shared by web and disk builds. Preserve the HTML shell byte for byte except for
// this single substitution. Do not serialize the running globe or its UI state.
function assemble(html,parts){
 const split=html.split('const mineInline=null;')
 if(split.length!==2)throw Error('Unexpected atlas template')
 return [split[0],'const mineInline="',...parts,'";',split[1]]
}
function bundled(manifest){
 const html=read('index.html')
 assert.equal(hash(html),manifest.archive_sha256)
 return Buffer.from(assemble(html.toString('utf8'),packaged(manifest)).join(''))
}
// These functions are also included in the browser. HTTP payloads are data only.
// Chromium blocks fetch(file:), so a checkout uses adjacent classic scripts.
async function digest(bytes){
 const raw=await globalThis.crypto.subtle.digest('SHA-256',bytes)
 return Array.from(new Uint8Array(raw),b=>b.toString(16).padStart(2,'0')).join('')
}
async function checked(file,sha256){
 if(!globalThis.crypto?.subtle)throw Error('Open the HTTPS site to verify the download.')
 const response=await fetch(file+'?v='+sha256.slice(0,16))
 if(!response.ok)throw Error(file+' unavailable ('+response.status+'). Reload and retry.')
 const buffer=await response.arrayBuffer()
 if(await digest(buffer)!==sha256)throw Error(file+' differs from this edition. Reload and retry.')
 return buffer
}
async function readBlock({file,sha256,bytes}){
 const start='document.currentScript.mineBlock="',end='";\n'
 if(location.protocol==='file:'){
  const part=await new Promise((resolve,reject)=>{
   const s=document.createElement('script')
   s.src=file
   s.onload=()=>{s.remove();resolve(s.mineBlock)}
   s.onerror=()=>{s.remove();reject(Error('Keep the index files together or download the one-file globe from the public site.'))}
   document.head.append(s)
  })
  if(!part||await digest(new TextEncoder().encode(start+part+end))!==sha256)throw Error('Check the local copy of '+file)
  return part
 }
 const code=new TextDecoder().decode(await checked(file,sha256))
 if(code.length!==bytes||!code.startsWith(start)||!code.endsWith(end))throw Error('Unexpected part '+file)
 return code.slice(start.length,-end.length)
}
async function minePayload(note){
 if(mineInline)return [mineInline]
 let loaded=0
 return Promise.all(mineParts.map(async spec=>{
  const part=await readBlock(spec)
  if(note)note.textContent='Mine index · '+(++loaded)+' of '+mineParts.length+' parts checked'
  return part
 }))
}
const loaders=[digest,checked,readBlock]
function script(parts,inline){
 return ['const mineParts='+JSON.stringify(parts)+';','const mineInline='+(inline?JSON.stringify(inline):'null')+';',...loaders,minePayload].join('\n')
}
function downloadPage(){
 return fs.readFileSync('offline-template.html','utf8').replace('/*ATLAS_PARTS*/',()=>[...loaders,assemble].join('\n'))
}
module.exports={split,packaged,bundled,script,downloadPage,hash}
if(require.main===module){
 assert.equal(process.argv[2],'--offline','Use node atlas_parts.cjs --offline')
 const manifest=JSON.parse(read('provenance.json'))
 const file=bundled(manifest)
 assert.equal(hash(file),manifest.offline_sha256)
 fs.writeFileSync('../../Vugg-Public.html',file)
 console.log('Saved Vugg-Public.html',file.length,hash(file))
}
