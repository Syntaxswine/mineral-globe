// Run from the public checkout. Never reads a local unfiltered database.
'use strict';
const E=require('./engine.js'), adapt=require('./adapt.js');
const fs=require('node:fs'), path=require('node:path'),crypto=require('node:crypto'), z=require('node:zlib');
const assert=require('node:assert/strict');
const root=path.resolve(__dirname,'../../..');
const read=f=>fs.readFileSync(path.join(root,f));
const sha=data=>crypto.createHash('sha256').update(data).digest('hex');
const html=read('index.html').toString(), m=JSON.parse(read('provenance.json'));
assert.equal(sha(html),m.archive_sha256);
function unpack(label,start){
  const data=Buffer.from(html.split(start)[1].split('"')[0],'base64');
  assert.equal(sha(data),m.payload_sha256[label+'.gz']);
  return JSON.parse(z.gunzipSync(data));
}
const {sites,items}=unpack('catalog','const bytes=Uint8Array.from(atob("');
const {records,terms,extra}=unpack('network','const networkPayload=()=>"');
const keys=Object.keys(items),additional=require('./other.json');
const db=adapt({records,terms,extra,sites,keys,labels:keys,names:{},edition:'Public'});
function replay(radius,minimum){
  const selection=E.filter(db,{against:'core',radius,minimum});
  const groups=E.scan(db,selection).lists.boundary;
  const windows=E.windows(selection.filtered,selection.o);
  const candidates=groups.map(r=>{
    const {key,lon,lat,A,B,core,place,a,b,both,baseline,depth}=r;
    const evidence=windows.get(key).rows.map(row=>{
      const [,name,ctry,src,code,,,id]=db.rows[row.i];
      return {id,name,country:db.countries[ctry],source:db.sources[src],code,
        coordinates:db.coords[row.l],A:E.matches(row.ids,A),B:E.matches(row.ids,B),eligibleKeys:row.ids.map(k=>keys[k])};
    });
    const grade=depth.some(d=>d[3])?'persists':depth.some(d=>Math.min(d[1],d[2])>=minimum)?'weakens':'insufficient';
    const roleCheck=E.auditRole(db,windows.get(key).rows,r,selection.o,additional);
    return {roleCheck,key,place,lon,lat,a,b,both,baseline,core:core.map(i=>keys[i]),A:A.map(i=>keys[i]),B:B.map(i=>keys[i]),grade,depth,evidence};
  });
  console.log(radius,minimum,candidates.length,...['persists','weakens','insufficient'].map(g=>candidates.filter(r=>r.grade===g).length));
  console.log('MRDS field check · tested / disputed / fails minimum or overlap',
    candidates.filter(r=>r.roleCheck).length,candidates.filter(r=>r.roleCheck?.opposed).length,candidates.filter(r=>r.roleCheck?.fails).length);
  return {settings:selection.o,candidates};
}
const archive={additional:additional.sha256,index:sha(html),network:m.payload_sha256['network.gz'],engine:sha(fs.readFileSync(path.join(__dirname,'engine.js'))),
  depthFields:['eligible list length','A exclusive','B exclusive','split persists'],scans:[]};
for(const args of [[15,5],[5,5],[35,5],[15,3],[15,8]])archive.scans.push(replay(...args));
const dest=path.join(root,'.layers-review');
fs.mkdirSync(dest,{recursive:true});
fs.writeFileSync(path.join(dest,'replay.json'),JSON.stringify(archive)+'\n');
