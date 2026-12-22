// Compare a fresh read of the Access database with every cached source field.
// The subsequent joins to the exported tables are checked independently in regional_check.py.
const fs=require('node:fs'), assert=require('node:assert/strict')
const {default:Reader}=require('./minfile-reader/node_modules/mdb-reader')
const db=new Reader(fs.readFileSync('minfile-bc.accdb'))
const cached=JSON.parse(fs.readFileSync('bc-input.json'))
let count=0
for(const key of 'E01 E02 E19 E20A E20B E30 R02 R08 R18A R18B R19 R20 R30'.split(' ')){
 const table=db.getTable(db.getTableNames().find(t=>t.startsWith(key+'_')))
 const rows=table.getData({columns:Object.keys(cached[key][0])})
 assert.equal(rows.length,table.rowCount)
 assert.equal(rows.length,cached[key].length)
 for(let i=0;i<rows.length;i++){
  const r=rows[i]
  for(const name in cached[key][i]){
   const a=r[name]
   assert.deepEqual(typeof a==='string'?a.trim():a,cached[key][i][name],key+' row '+(i+1)+' '+name)
  }
 }
 count+=rows.length
}
console.log('BC Access tables verified',count)
