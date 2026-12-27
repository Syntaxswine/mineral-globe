// This exact function is embedded in the globe. Local uncompressed tables skip expansion.
function restoreMineTables(data){
 if(!Object.hasOwn(data,'storage'))return data
 if(data.storage!=='point-columns-1')throw Error('Unsupported mine table encoding')
 const cols=data.rows,count=cols[0].length
 if(cols.length!==15||!cols.every(c=>c.length===count))throw Error('Invalid point columns')
 const rows=new Array(count)
 for(let i=0;i<count;i++){
  const r=new Array(cols.length)
  for(let j=0;j<cols.length;j++)r[j]=cols[j][i]
  rows[i]=r
 }
 data.rows=rows
 const regional=Object.create(null)
 for(const [loc,n,cells] of data.regional){
  if(Array.isArray(loc)&&loc.length!==n)throw Error('Invalid point indices')
  const batch=new Array(n)
  for(let i=0;i<n;i++){
   const row=rows[Array.isArray(loc)?loc[i]:loc+i]
   if(!row||Object.hasOwn(regional,row[7]))throw Error('Bad regional point')
   batch[i]=[row,regional[row[7]]={}]
  }
  for(const [k,tag,a] of cells){
   if(k==='__proto__'||!['r','s','v','b'].includes(tag)||
      tag==='r'&&!(Number.isInteger(a)&&a>=0&&a<15)||
      tag==='v'&&a.length!==n||tag==='b'&&(!a.length||a.some(c=>c.length!==n)))throw Error('Invalid survey column')
   for(let i=0;i<n;i++){
    const [row,record]=batch[i]
    record[k]=tag==='r'?row[a]:tag==='s'?a:tag==='v'?a[i]:a.map(c=>c[i])
   }
  }
 }
 data.regional=regional
 delete data.storage
 return data
}
module.exports=restoreMineTables
