// mdb-reader 4.0.0 · unmodified MODAT 2023 Access member. No Office runtime.
import MDBReader from './binghi94/node_modules/mdb-reader/lib/node.js'
import fs from 'node:fs'
const dir=new URL('./binghi94/',import.meta.url)
const db=new MDBReader(fs.readFileSync(new URL('db.accdb',dir)))
const names='Commodity_Summary General_Data General_Description Site Other_Name Data_Production Data_Production_Commodity Ore_Minerals Gangue_Minerals Alteration Alteration_Mineral Ore_Textures'.split(' ')
for(const k of names){
 const table=db.getTable('Tbl_'+k)
 const a=table.getData()
 if(a.length!==table.rowCount)throw Error(k)
 console.log(k,table.rowCount,a.length,table.getColumnNames().join(' '))
 fs.writeFileSync(new URL(k+'.json',dir),JSON.stringify(a))
}