// Local verification cache only. Use the same MINFILE release as minfile.cjs.
const fs=require('node:fs'),{default:Reader}=require('./minfile-reader/node_modules/mdb-reader')
const db=new Reader(fs.readFileSync('minfile-bc.accdb'))
const code=new Map(db.getTable(db.getTableNames().find(t=>t.startsWith('E01_'))).getData({columns:['MINFILE_ID','MINFILNO']}).map(r=>[r.MINFILE_ID,'BC-'+r.MINFILNO.trim()]))
const text=db.getTable('C08_Capsule_Geology_Comments').getData()
fs.writeFileSync('bc-geology.json',JSON.stringify(text.map(r=>[code.get(r.MINFILE_ID),r.C08_ID,r.MINFILE_ID,r.CAPSUL_T])))
