// Read the shipped game from a Git object without using or changing the working tree.
const {execFileSync}=require('node:child_process')
const {createHash}=require('node:crypto')
const assert=require('node:assert/strict')
const fs=require('node:fs'),path=require('node:path')
const {tmpdir}=require('node:os')
const {pathToFileURL}=require('node:url')
const pinned='da1d0b9e0f2845a2d16e503883e3e7144be84174'
const digest=data=>createHash('sha256').update(data).digest('hex')

function snapshot(repo,ref=pinned){
 const git=(...args)=>execFileSync('git',['-C',repo,...args],{maxBuffer:64*1024*1024})
 const revision=git('rev-parse','--verify','--end-of-options',ref+'^{commit}').toString().trim()
 assert.match(revision,/^[0-9a-f]{40}$/)
 const read=name=>git('show',revision+':'+name)
 const html=read('index.html'),recipe=read('data/scenarios.json5')
 async function run(task,count=1){
  const {chromium}=require('playwright')
  const dir=fs.mkdtempSync(path.join(tmpdir(),'vugg-audit-'))
  const file=path.join(dir,'index.html')
  let browser
  try{
   fs.writeFileSync(file,html)
   browser=await chromium.launch({channel:process.env.CHANNEL||undefined,headless:true,args:['--enable-unsafe-swiftshader']})
   const errors=[]
   const pages=await Promise.all(Array.from({length:count},async()=>{
    const context=await browser.newContext({offline:true,serviceWorkers:'block'})
    const page=await context.newPage()
    page.on('pageerror',e=>errors.push(e.message.slice(0,150)))
    await page.goto(pathToFileURL(file).href,{timeout:60000})
    await page.waitForFunction(()=>typeof SCENARIOS!=='undefined'&&SCENARIOS.grimsel_alpine_cleft&&
     Number.isFinite(sulfateSaturationIndex('selenite',{Ca:1000,S:1000},25)),null,{timeout:30000})
    const embedded=await page.evaluate(async()=>await (await fetch('./data/scenarios.json5')).text())
    assert.equal(digest(embedded),digest(recipe),'bundled scenario asset differs from Git')
    return page
   }))
   const results=await task(...pages)
   assert.deepEqual(errors,[])
   return results
  }finally{
   try{if(browser)await browser.close()}
   finally{fs.rmSync(file,{force:true});fs.rmdirSync(dir)}
  }
 }
 return {run,revision,read,digest,html,recipe}
}
module.exports={snapshot,pinned,digest}
