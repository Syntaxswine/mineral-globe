// npm ci --prefix minfile-reader --ignore-scripts, then node minfile.cjs
// Only read the public occurrence fields, names, status and production tables.
const fs=require('node:fs'),{default:Reader}=require('./minfile-reader/node_modules/mdb-reader')
const db=new Reader(fs.readFileSync('minfile-bc.accdb'))
const exported={}
for(const prefix of ['E01','E02','E19','E20A','E20B','E30','R02','R08','R18A','R18B','R19','R20','R30']){
 const name=db.getTableNames().find(t=>t.startsWith(prefix+'_')),table=db.getTable(name)
 const columns=prefix==='E01'?['MINFILE_ID','MINFILNO','N83_LATDEG','N83_LATMIN','N83_LATSEC','N83_LATHEM','N83_LONDEG','N83_LONMIN','N83_LONSEC','N83_LONHEM','LOC_ACC','OPENPIT','UGROUND']:undefined
 const data=table.getData(columns?{columns}:{})
 if(data.length!==table.rowCount)throw Error('Incomplete '+name)
 exported[prefix]=data
}
fs.writeFileSync('bc-input.json',JSON.stringify(exported,(_,v)=>typeof v==='string'?v.trim():v))
