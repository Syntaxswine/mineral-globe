// node check_north.cjs [URL] · Playwright Chromium or CHANNEL=msedge
const assert=require('node:assert/strict')
const {chromium}=require('playwright')
const path=require('node:path')
const {pathToFileURL}=require('node:url')
const url=process.argv[2]||pathToFileURL(path.resolve(__dirname,'../../index.html')).href
// Read the actual GPU transform. Checking the compass icon alone could miss a tilted map.
async function camera(page){
 return page.evaluate(async()=>{
  await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))
  const gl=document.getElementById('earth').getContext('webgl2')
  const program=gl.getParameter(gl.CURRENT_PROGRAM)
  const uniform=k=>Array.from(gl.getUniform(program,gl.getUniformLocation(program,k)))
  const [x,y,r]=uniform('view'),d=Math.min(devicePixelRatio,2)
  return {x:x/d,y:innerHeight-y/d,r:r/d,b:uniform('basis'),needle:document.getElementById('needle').style.transform}
 })
}
function upright({b,needle}){
 assert.ok(b.every(Number.isFinite))
 assert.equal(b[1],0,'camera east must be horizontal')
 assert.ok(b[4]>=0,'north cannot be inverted')
 assert.equal(parseFloat(needle.split('(')[1]),0,'compass')
 for(let i=0;i<3;i++)for(let j=i;j<3;j++){
  const dot=b.slice(i*3,i*3+3).reduce((s,a,k)=>s+a*b[j*3+k],0)
  assert.ok(Math.abs(dot-(i===j?1:0))<2e-6,'camera must remain orthonormal')
 }
}
function point({x,y,r,b},px,py){
 const u=(px-x)/r,v=(y-py)/r,w=Math.sqrt(1-u*u-v*v)
 return b.slice(0,3).map((a,k)=>u*a+v*b[k+3]+w*b[k+6])
}
function close(a,b){
 assert.ok(a.every((v,i)=>Math.abs(v-b[i])<2e-6),JSON.stringify({a,b}))
}
async function ready(page){
 await page.locator('#loading').waitFor({state:'hidden',timeout:60000})
 await page.locator('#northLock').waitFor()
}
async function drag(page,x,y,dx,dy){
 await page.mouse.move(x,y);await page.mouse.down()
 await page.mouse.move(x+dx,y+dy,{steps:6});await page.mouse.up()
}
async function desktop(page){
 const lock=page.getByRole('button',{name:'North Lock',exact:true})
 const state=()=>lock.getAttribute('aria-pressed')
 assert.equal(await state(),'false')
 await page.locator('#occ').uncheck()
 const home=await camera(page)
 await drag(page,home.x,home.y,119,60)
 const free=await camera(page)
 assert.ok(Math.abs(free.b[1])>.02,'free rotation')
 await page.locator('#north').click()
 const once=await camera(page)
 upright(once);close(once.b.slice(6),free.b.slice(6));assert.equal(await state(),'false')
 await drag(page,home.x,home.y,80,25)
 const before=await camera(page)
 await lock.focus();await page.keyboard.press('Space')
 const on=await camera(page)
 upright(on);close(on.b.slice(6),before.b.slice(6))
 assert.equal(on.r,before.r);assert.equal(await state(),'true')
 await drag(page,home.x,home.y,-165,-92)
 const rolled=await camera(page)
 upright(rolled);assert.notDeepEqual(rolled.b,on.b)
 await page.keyboard.press('ArrowLeft');upright(await camera(page))
 await page.locator('#reset').click()
 const center=await camera(page),px=Math.round(center.x+center.r*.4),py=Math.round(center.y-center.r*.18)
 close(home.b,center.b);assert.equal(await state(),'true')
 await page.mouse.move(px,py)
 await page.mouse.wheel(0,-100)
 await page.waitForFunction(()=>document.getElementById('zoom').textContent!=='1.00×')
 const zoomed=await camera(page)
 upright(zoomed);close(point(zoomed,px,py),point(center,px,py))
 await page.mouse.dblclick(px,py)
 const double=await camera(page)
 upright(double);assert.ok(double.r>zoomed.r)
 close(point(double,px,py),point(zoomed,px,py))
 await page.keyboard.press('Home')
 // A locked camera can reach both poles without rolling through them.
 for(const sign of [1,-1]){
  for(let i=0;i<4;i++)await drag(page,home.x,home.y,0,sign*290)
  const pole=await camera(page)
  upright(pole);assert.equal(pole.b[7],sign)
  await page.keyboard.press('ArrowRight');upright(await camera(page))
  await page.mouse.move(px,py);await page.mouse.wheel(0,-100)
  await page.waitForFunction(()=>document.getElementById('zoom').textContent!=='1.00×')
  upright(await camera(page));await page.keyboard.press('Home')
 }
 await page.reload({timeout:120000});await ready(page)
 assert.equal(await state(),'true')
 await lock.click()
 assert.equal(await state(),'false')
 const unlocked=await camera(page)
 upright(unlocked)
 await drag(page,unlocked.x,unlocked.y,110,40)
 assert.ok(Math.abs((await camera(page)).b[1])>.02)
}
async function phone(page){
 const lock=page.locator('#northLock')
 await lock.tap()
 assert.equal(await lock.getAttribute('aria-pressed'),'true')
 const session=await page.context().newCDPSession(page)
 const touch=(type,...points)=>session.send('Input.dispatchTouchEvent',{type,touchPoints:points.map(([x,y],id)=>({x,y,id}))})
 const before=await camera(page)
 await touch('touchStart',[102,390],[238,408])
 await touch('touchMove',[88,387],[249,417])
 await touch('touchMove',[74,381],[265,424])
 await touch('touchEnd')
 const after=await camera(page)
 assert.ok(after.r>before.r);upright(after)
 await page.reload({timeout:120000});await ready(page)
 assert.equal(await lock.getAttribute('aria-pressed'),'false','storage disabled')
 await page.setViewportSize({width:640,height:320})
 await lock.tap()
 assert.equal(await lock.getAttribute('aria-pressed'),'true')
 upright(await camera(page))
}
;(async()=>{
 const browser=await chromium.launch({channel:process.env.CHANNEL||undefined,headless:true,args:['--enable-unsafe-swiftshader']})
 try{
  for(const mobile of [false,true]){
   const page=await browser.newPage({viewport:mobile?{width:390,height:844}:{width:1320,height:840},hasTouch:mobile})
   const errors=[]
   page.on('pageerror',e=>errors.push(e.message))
   if(mobile)await page.addInitScript(()=>Object.defineProperty(window,'localStorage',{get(){throw Error('disabled')}}))
   await page.goto(url,{timeout:120000})
   await ready(page)
   if(mobile)await phone(page);else await desktop(page)
   assert.deepEqual(errors,[])
   await page.close()
   console.log(mobile?'North Lock · touch, landscape and blocked storage passed':'North Lock · free and locked rotation, compass, zoom, both poles and reload passed')
  }
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
