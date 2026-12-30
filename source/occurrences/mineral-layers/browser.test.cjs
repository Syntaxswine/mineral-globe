const {chromium}=require('playwright');
const fs=require('node:fs');
const cp=require('node:child_process');
const path=require('node:path');
const assert=require('node:assert/strict');
const {pathToFileURL}=require('node:url');

const root=path.resolve(__dirname,'../../..');
const report=path.resolve(root,'.layers-review');
fs.mkdirSync(report,{recursive:true});
const log=path.join(report,'browser.json');

async function check(browser){
  const arg=process.argv[2],offline=arg==='--offline';
  const url=arg&&!offline?new URL(arg):pathToFileURL(path.join(root,offline?'Vugg-Public.html':'index.html'));
  assert.ok(!arg||offline||url.protocol==='https:','Expected --offline or the HTTPS globe URL');
  url.hash='';
  const page=await browser.newPage({viewport:{width:1440,height:900},acceptDownloads:true});
  const errors=[],requests=[];
  page.on('pageerror',e=>errors.push(e.stack));
  page.on('request',r=>{
    const u=new URL(r.url());
    if(/Vugg-index-\d+\.js$/.test(u.pathname))requests.push(r.url());
    if(/^https?:/.test(u.protocol)&&u.origin!==url.origin)errors.push(r.url());
  });
  if(offline)await page.context().setOffline(true);
  const host=page.locator('#mineralLayersPanel');
  const ui=s=>host.locator(s).first();
  const click=s=>ui(s).click();
  const wait=async()=>{
    await ui('#busy').waitFor({state:'hidden'});
    await page.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r(1)))));
  };
  const snap=async name=>{
    await page.screenshot({path:path.join(report,name+'.png')});
    if(await host.isVisible())assert.ok(await host.evaluate(el=>el.scrollWidth<=el.clientWidth+1),name+' horizontal overflow');
  };
  page.setDefaultTimeout(14000);
  async function open(){
    await page.locator('#mineralLayersOpen').click();await host.waitFor();await wait();
    assert.equal(await ui('#edition').textContent(),'Experimental · Public edition');
  }
  async function project(){
    await click('#project');
    await page.locator('#mineralLayersRibbon').waitFor();
    await wait();
    assert.ok(parseFloat(await page.locator('#zoom').textContent())>1);
  }
  const nativePoint=()=>page.evaluate(()=>{
    const canvas=document.getElementById('map'),ctx=canvas.getContext('2d'),{width,height}=canvas;
    const bytes=ctx.getImageData(0,0,width,height).data;
    for(let y=110;y<height-165;y++)for(let x=340;x<width-85;x++){
      const i=(y*width+x)*4;
      if(bytes[i]===89&&bytes[i+1]===239&&bytes[i+2]===212&&bytes[i+3]===255)return [x,y];
    }
  });
  async function alignments(){
    const arr=async()=>ui('#alResult').waitFor({timeout:60000});
    const shot=async label=>{
      await snap('align-'+label);
      assert.ok(await ui('#content').evaluate(el=>el.scrollWidth<=el.clientWidth+1),label+' overflow');
    };
    const option=async text=>{
      const i=await ui('#alRecord').evaluate((el,name)=>[...el.options].findIndex(o=>o.textContent.includes(name)),text);
      assert.ok(i>=0,text);await ui('#alRecord').selectOption(String(i));
    };
    await click('#align');await arr();
    assert.match(await ui('#alResult').innerText(),/4,746 grouped.*500 lines.*4,246 bands/);
    await ui('#alWhich').selectOption('unseen');
    assert.match(await ui('#alResult').innerText(),/520 grouped.*77 lines.*443 bands/);
    const exportRows=async(filename,length,button='#alExport')=>{
      const pending=page.waitForEvent('download');await click(button);
      const dest=path.join(report,filename);await (await pending).saveAs(dest);
      assert.equal(fs.readFileSync(dest,'utf8').split('\r\n').length,length+1);
    };
    await exportRows('unseen.csv',520);
    await click('#alChecks');assert.match(await ui('#alResult').innerText(),/54 grouped/);
    await exportRows('shortlist.csv',54);
    await click('#alContext');
    assert.match(await ui('#alResult').innerText(),/68 grouped/);
    await ui('#alType').selectOption('line');await shot('stable');
    assert.match(await ui('#alResult').innerText(),/4 grouped/);
    await click('#alBlack');await ui('#query').fill('Blacksburg Phlogopite MRDS');
    await click('.al-row');
    assert.match(await ui('#alDepend').innerText(),/12 records share one/);
    assert.match(await ui('#alSurvival').innerText(),/13 of 13/);
    await shot('blacksburg');
    await click('#alProject');await page.locator('#mineralLayersRibbon').waitFor();
    assert.match(await page.locator('#mineralLayersRibbon').innerText(),/13.*Phlogopite/);
    await snap('align-globe');await page.locator('#mlBack').click();
    await click('#alBack');assert.equal(await ui('#query').inputValue(),'Blacksburg Phlogopite MRDS');
    await click('#alReplay');await arr();
    assert.match(await ui('#alResult').innerText(),/88 fits.*45 lines.*43 bands/);
    const dl=page.waitForEvent('download');await click('#alExport');
    const csv=path.join(report,'alignments.csv');await (await dl).saveAs(csv);
    assert.equal(fs.readFileSync(csv,'utf8').split('\r\n').length,89);
    await click('#alChecks');assert.match(await ui('#alResult').innerText(),/1 fit/);
    assert.match(await ui('.al-row').innerText(),/Smart/);
    await click('#alEquals');await shot('equal');
    assert.match(await ui('#alResult').innerText(),/6 fits.*0 lines.*6 bands/);
    await ui('#query').fill('Smart Muscovite');await click('.al-row');
    assert.match(await ui('#alDetail').innerText(),/4\/8 vs 7\/14/);
    await exportRows('smart-mine.csv',11,'#alSave');
    assert.match(await ui('#alBackground').innerText(),/22 eligible positions together.*Too wide/);
    await click('#alCompare');await ui('#vePlot0').waitFor({timeout:30000});
    assert.match(await ui('#veTable').innerText(),/Equal shares/);
    await click('#auditBack');await click('#alBack');
    await click('#alJumper');await click('.al-row');
    assert.match(await ui('#alTitle0').innerText(),/8 \/ 20/);
    assert.match(await ui('#alTitle1').innerText(),/10 \/ 189/);
    await option('Jamestown');await click('#alOmit');await click('#alRight');
    assert.match(await ui('#alDim1').innerText(),/Line.*17.12.*0.82/);
    await option('Rawhide');await click('#alOmit');
    assert.match(await ui('#alDim0').innerText(),/Gap too large/);
    assert.match(await ui('#alDim1').innerText(),/Line.*17.12.*0.86/);
    await shot('jumper');
    const records=page.waitForEvent('download');await click('#alSave');
    const file=path.join(report,'jumper.csv');await (await records).saveAs(file);
    assert.match(fs.readFileSync(file,'utf8'),/Vulture/);
    await click('#alRestore');await click('#alBack');await click('#alGlobal');
    await click('#alOptions summary');await ui('#alDepth').selectOption('3');
    await ui('#alView').selectOption('hold');await click('#alRun');await arr();
    await ui('#query').fill('Jumper Ankerite MRDS');await ui('#alGroup').uncheck();
    await click('.al-row');assert.match(await ui('#alDim0').innerText(),/Line.*17.12.*0.80/);
    await click('#close');await click('#reset');await wait();
    console.log('Worldwide geometry, shortlist replay, record omissions and globe overlay passed');
  }
  async function alignPhone(){
    await page.evaluate(()=>location.hash='mineral-layers/smart');
    await ui('#alDim0').waitFor({timeout:60000});
    assert.match(await ui('#alSurvival').innerText(),/11 of 11/);
    await page.evaluate(()=>location.hash='mineral-layers/equal');
    await ui('#alResult').waitFor({timeout:60000});
    assert.match(await ui('#alResult').innerText(),/6 fits/);await snap('align-phone');
    await click('#alJumper');await click('.al-row');await ui('#alDim1').waitFor();
    await snap('align-phone-detail');
    assert.ok(await ui('#content').evaluate(el=>el.scrollWidth<=el.clientWidth+1));
    await click('#close');await click('#exit');await host.waitFor({state:'hidden'});
  }
  try{
    await page.goto(url.href,{timeout:90000});
    await page.locator('#loading').waitFor({state:'hidden'});
    await snap('entry');
    assert.equal(page.workers().length,0);
    assert.match(await page.locator('#mineralLayersOpen').innerText(),/Experimental/);
    await open();
    {
      await click('#opStart');
      assert.equal(await host.locator('#opCase option').count(),54);
      assert.match(await ui('#opCount').innerText(),/6 of 54 cases · 7 pairs/);
      assert.match(await ui('#opStudy').innerText(),/0\.057 km/);
      assert.match(await ui('#opStudy').innerText(),/20 m apart/);
      assert.match(await ui('#opStudy').innerText(),/33 → 32 positions/);
      for(const path of ['corridor/5','cases/L06']){
        const evidence=host.locator('#opStudy a[href="#registers/knipan/'+path+'"]');
        assert.equal(await evidence.count(),1,path);
        assert.equal(await evidence.getAttribute('target'),null,'Keep the active globe when opening the evidence');
      }
      await snap('overprint');
      for(const [rule,totals] of [[0,[3,3,7]],[1,[6,13,34]],[2,[41,68,118]]]){
        await ui('#opMode').selectOption(String(rule));
        for(const [j,radius] of [1,2,5].entries()){
          await ui('#opKm').selectOption(String(radius));
          assert.ok((await ui('#opCount').innerText()).endsWith('· '+totals[j]+' pairs'));
        }
      }
      await ui('#opMode').selectOption('0');
      await ui('#opOnly').check();
      assert.equal(await host.locator('#opCase option').count(),6);
      await ui('#opOnly').uncheck();
      for(let n=1;n<=54;n++){
        const tag='L'+String(n).padStart(2,'0');
        await ui('#opCase').selectOption(tag);
        assert.equal(await ui('#opCase').inputValue(),tag);
        assert.equal(await host.locator('.opPlot').count(),1);
        assert.match(await ui('#opStudy').innerText(),/Next test/);
        if(tag==='L34')assert.match(await ui('#opStudy').innerText(),/beryl replacement/);
      }
      await ui('#opCase').selectOption('L02');
      assert.match(await ui('#opStudy').innerText(),/MH150/);
      const pending=page.waitForEvent('download');
      await click('#opCsv');
      const download=await pending;
      const exported=path.join(report,'overprint-cases.csv');
      await download.saveAs(exported);
      assert.equal(fs.readFileSync(exported,'utf8').trim().split(/\r?\n/).length,55);
      await download.delete();
      await click('#opMap');await ui('#alDetail').waitFor({timeout:75000});
      await click('#alBack');assert.equal(await ui('#opCase').inputValue(),'L02');
      await click('#opStages');
      assert.equal(await host.locator('.opDeltas>div').count(),13);
      assert.equal(await host.locator('.opTable tbody tr').count(),6);
      await snap('overprint-butte');
      await click('#opSalau');
      assert.match(await ui('#opRelation').innerText(),/Coarse scheelite/);
      await click('#opAs');
      assert.match(await ui('#opRelation').innerText(),/Arsenopyrite fragments/);
      assert.equal(await host.locator('.opTable tbody tr').count(),2);
      await snap('overprint-salau');
      await page.setViewportSize({width:360,height:800});
      await click('#opSc');
      assert.ok(await ui('#opStudy').evaluate(el=>el.scrollWidth<=el.clientWidth+1));
      await snap('overprint-salau-phone');
      await click('#opScreen');
      await page.setViewportSize({width:360,height:800});
      await snap('overprint-phone');
      assert.ok(await ui('#content').evaluate(el=>el.scrollWidth<=el.clientWidth+1));
      await page.setViewportSize({width:1440,height:900});
      await click('#close');
      console.log('Checked every overprint case, nine trials, evidence CSV, map replay, Butte and Salau.');
      if(process.env.LAYERS_OVERPRINT_ONLY==='1'){
        await click('#exit');
        await page.goto(url.href+'#mineral-layers/overprint/L13');
        await ui('#opCase').waitFor();assert.equal(await ui('#opCase').inputValue(),'L13');
        await click('#opStages');await click('#opMine');
        await page.locator('#butteCheck').waitFor({state:'attached',timeout:65000});
        assert.deepEqual(errors,[]);return;
      }
    }
    console.log('First district:',await ui('#place').textContent(),await ui('#summary').textContent());
    assert.ok(await ui('#project').isEnabled());
    await snap('explorer');
    await alignments();
    if(process.env.LAYERS_ALIGN_ONLY==='1'){
      await page.setViewportSize({width:390,height:844});await alignPhone();
      assert.deepEqual(errors,[]);return;
    }
    const missing=async phone=>{
      const prefix=phone?'phone-':'';
      const fits=async()=>assert.ok(await ui('#content').evaluate(el=>el.scrollWidth<=el.clientWidth+1));
      await click('#missing');await click('#allMissing');await ui('#unmappedList .missing-row').waitFor();
      await fits();await snap(prefix+'missing-all');
      if(!phone){
        assert.match(await ui('#unmappedList').innerText(),/One repeated list/);
        const csv=page.waitForEvent('download');await click('#saveMissing');
        const dest=path.join(report,'missing-minerals.csv');await (await csv).saveAs(dest);
        assert.match(fs.readFileSync(dest,'utf8'),/"Pyrrhotite","MRDS","Ore","boundary","Sarah Ellen Mine"/);
      }
      await ui('#query').fill('pyrrhotite');await click('#unmappedList .missing-row');
      await ui('#sourceHits').waitFor();
      assert.match(await ui('#place').textContent(),/Sarah Ellen/);
      assert.match(await ui('.source-votes').textContent(),/24 of 24[\s\S]+0 of 8/);
      assert.match(await ui('.template-note').textContent(),/14 distinct lists/);
      await fits();await snap(prefix+'missing-evidence');
      await click('#openLadder');await ui('#stageMatches').waitFor();
      assert.match(await ui('.audit-finding').innerText(),/Observation independence unresolved/);
      assert.match(await ui('#stageMatches').textContent(),/3 \/ 3.*0 \/ 3.*\+100 pp/);
      assert.match(await ui('#stageStrict').innerText(),/Not assessable/);
      assert.match(await ui('#stageLocal').innerText(),/Gossan Howard/);
      await fits();await snap(prefix+'ladder');
      await click('#stageMatches summary');
      await ui('#stageLocal').scrollIntoViewIfNeeded();await fits();await snap(prefix+'pairing');
      await click('#lineageStep');
      assert.equal(await ui('#chainSite').inputValue(),'10079992');
      assert.match(await ui('#workChain').innerText(),/Mindat[\s\S]*MRDS 10079992[\s\S]*Wright & Raman/);
      await fits();await snap(prefix+'lineage');
      await ui('#chainSite').selectOption('10080124');
      assert.doesNotMatch(await ui('#workChain').innerText(),/Mindat/);
      assert.match(await ui('.observation').innerText(),/Microprobe/);
      await ui('#auditMineral').selectOption({label:'Muscovite'});
      await ui('#chainSite').waitFor();
      assert.equal(await ui('#chainSite').inputValue(),'10080124');
      assert.equal(await host.locator('#auditView .observation').count(),0);
      await ui('#auditMineral').selectOption({label:'Pyrrhotite'});
      await ui('.observation').waitFor();
      await click('#inspectChain');await ui('#back').waitFor();await click('#back');
      assert.equal(await ui('#chainSite').inputValue(),'10080124');
      await click('#auditSteps');
      await click('#auditMapTab');await fits();await snap(prefix+'ladder-map');
      assert.match(await ui('#allSitesCount').innerText(),/24 locations/);
      assert.match(await ui('#reviewCount').innerText(),/3 locations/);
      await ui('#auditHighlight').selectOption('repeat');
      assert.match(await ui('#reviewCount').innerText(),/9 locations/);
      await ui('#auditHighlight').selectOption('shared');
      assert.match(await ui('#reviewCount').innerText(),/24 locations/);
      await ui('#auditHighlight').selectOption('strict');
      assert.match(await ui('#reviewNote').innerText(),/not assessable/);
      await ui('#auditHighlight').selectOption('matched');
      assert.match(await ui('#reviewCount').innerText(),/7 locations/);
      await click('#mapChain button');await ui('#chainSite').waitFor();
      await click('#auditSteps');
      if(!phone){
        const csv=page.waitForEvent('download');await click('#auditCSV');
        const dest=path.join(report,'evidence.csv');await (await csv).saveAs(dest);
        const output=fs.readFileSync(dest,'utf8');
        assert.match(output,/Gossan Howard Mine[^\r\n]*Microprobe analysis/);
        assert.equal(output.split('\r\n').length,33);
      }
      for(const [mineral,n] of [['Cubanite',0],['Muscovite',1]]){
        await ui('#auditMineral').selectOption({label:mineral});
        await ui('#stageLocal').waitFor();
        assert.equal(await host.locator('#stageLocal .observation').count(),n);
        assert.doesNotMatch(await ui('#stageLocal').innerText(),/Gossan Howard/);
        await fits();
      }
      await click('#auditBack');await ui('#sourceHits').waitFor();
      assert.match(await ui('#heading').textContent(),/Pyrrhotite/);
      if(!phone){
        await ui('#sourcePlace').selectOption({index:1});
        await wait();await ui('#sourceHits').waitFor();
        assert.equal(await ui('#sourcePlace').inputValue(),'1');
        await ui('#sourcePlace').selectOption({index:0});
        await wait();await ui('#sourceHits').waitFor();
        await host.locator('#sourceHits .opt').filter({hasText:'10079992'}).first().click();
        await ui('.original-fields').waitFor();
        assert.match(await ui('.original-fields').textContent(),/Pyrrhotite · Ore/);
        await snap('missing-record');await click('#back');
        await click('#backMissing');assert.equal(await ui('#query').inputValue(),'pyrrhotite');
        await click('#localMissing');
        await snap('missing-district');
        assert.match(await ui('#unmappedList .missing-row').textContent(),/Pyrrhotite/);
        await click('#unmappedList .missing-row');
      }
      await click('#mapMissing');await wait();
      assert.match(await ui('#lens').innerText(),/Pyrrhotite/);
      assert.match(await ui('#groups').textContent(),/Pyrrhotite at 24 of 24/);
      await snap(prefix+'missing-map');
      if(!phone){
        await click('#radii');await ui('.scale-ring').waitFor();
        assert.match(await ui('.scale-ring').textContent(),/Pyrrhotite/);
        await click('[data-radius="35"]');await snap('missing-radii');await click('#closeScales');
        await project();await snap('missing-globe');await page.locator('#mlBack').click();await wait();
      }
      await click('#reset');await wait();
    };
    await missing(false);
    const checkNotes=async phone=>{
      const prefix=phone?'phone-':'';
      const fits=async name=>{
        await snap(prefix+name);
        assert.ok(await ui('#content').evaluate(el=>el.scrollWidth<=el.clientWidth+1),name);
      };
      await click('#missing');await click('#findNotes');
      await ui('#surveyCount').waitFor({timeout:60000});
      await fits('survey');
      assert.match(await ui('#surveyCount').innerText(),/71 record–mineral pairs.*63 records.*52 comparisons/);
      assert.match(await ui('#surveyRepeats').innerText(),/40 of 71 pairs/);
      assert.match(await ui('#surveyCoverage').innerText(),/1,206 outside MRDS and 28 MRDS/);
      await click('#openPassages');
      assert.match(await ui('#passageCounts').innerText(),/71 record.*63 records.*128 mentions/);
      await ui('#geoHeading').selectOption('No heading');
      assert.match(await ui('#passageCounts').innerText(),/46 record.*39 records.*61 mentions/);
      await fits('no-headings');
      if(!phone){
        const download=page.waitForEvent('download');await click('#savePassages');
        const file=path.join(report,'46-pairs.csv');await (await download).saveAs(file);
        const text=fs.readFileSync(file,'utf8');
        assert.equal(text.split('\r\n').length,62);
        assert.match(text,/Divide prospect \(NM058\)/);
      }
      await ui('#geoScope').selectOption('Specimen / working');
      assert.match(await ui('#passageCounts').innerText(),/11 record/);
      await ui('#geoLineage').selectOption('Traced observation');
      assert.match(await ui('#passageCounts').innerText(),/2 record.*3 mentions/);
      await ui('#geoHeading').selectOption('Local Geology');
      await ui('#geoScope').selectOption('Unresolved');
      await ui('#geoLineage').selectOption('Shared or inherited description');
      assert.match(await ui('#passageCounts').innerText(),/1 record.*1 mention/);
      assert.match(await ui('#passageRows .passage-card').innerText(),/Wildman Mahoney/);
      assert.match(await ui('#passageRows .passage-card').innerText(),/1906/);
      assert.match(await ui('#passageRows .passage-card').innerText(),/direction of reuse remain unverified/);
      await click('.passage-peers summary');
      assert.match(await ui('.passage-peer').innerText(),/Lincoln Consolidated Mines/);
      await fits('shared-local');
      await ui('#geoLineage').selectOption('');
      await ui('#geoScope').selectOption('Region');
      assert.equal(await ui('#savePassages').isDisabled(),true);
      await ui('#geoScope').selectOption('Specimen / working');
      await ui('#query').fill('Pacific vein');
      assert.match(await ui('#passageRows').innerText(),/1,600 ft/);
      await click('#passageBack');
      await ui('#surveyField').selectOption('both');
      assert.match(await ui('#surveyCount').innerText(),/145 record/);
      await ui('#surveyField').selectOption('all');
      assert.match(await ui('#surveyCount').innerText(),/161 record/);
      if(!phone){
        const csv=page.waitForEvent('download');await click('#saveSurvey');
        const dest=path.join(report,'survey.csv');await (await csv).saveAs(dest);
        assert.equal(fs.readFileSync(dest,'utf8').split('\r\n').length,162);
        await click('#surveyCurrent');await ui('#surveyCount').waitFor();
        await click('#surveyFull');await ui('#surveyField').waitFor();
      }else await ui('#surveyField').selectOption('geo');
      await ui('#query').fill('Wackwitz');
      await ui('.survey-row select').selectOption('1');await click('[data-survey]:has-text("Jamesonite")');
      await ui('#note10097560').waitFor();await fits('wackwitz');
      assert.match(await ui('#auditView').innerText(),/Polished sections/);
      await click('.test-note .passage-card summary');
      assert.match(await ui('.test-note .passage-card').innerText(),/Traced observation/);
      await click('.test-note .passage-card summary');
      await click('[data-test="stability"]');await click('#dropQuestion');await fits('stability');
      assert.match(await ui('#fitResult').innerText(),/0\.29°/);
      assert.match(await ui('#testCount').innerText(),/4 locations omitted/);
      await click('[data-test="notes"]');await click('#note10097560');
      assert.match(await ui('#testNumbers .test-stat:last-child').innerText(),/0 \/ 5\s*1 \/ 6/);
      await click('#auditBack');await click('#studyLink');
      await click('[data-case="1"]');await ui('#workFilter').waitFor();
      await ui('#workFilter').selectOption('strictAnalogy');await fits('dependence');
      assert.match(await ui('#testMembers').innerText(),/6 group records/);
      await ui('#workFilter').selectOption('445');await click('#onlyWork');
      assert.match(await ui('#testCount').innerText(),/74 \/ 109 records/);
      await click('#auditBack');await click('[data-case="2"]');await ui('#mergeWork').waitFor();
      await click('#mergeWork');
      assert.match(await ui('#testNumbers .test-stat:last-child').innerText(),/12 \/ 17\s*8 \/ 12/);
      await click('#auditBack');await click('[data-case="4"]');await ui('.repeat-group').waitFor();
      await click('.repeat-group:has-text("3,816") button');
      assert.match(await ui('#testNow').innerText(),/11\/12 vs 1\/23/);
      await fits('kennedy');
      await click('#resetTest');
      assert.match(await ui('#testNow').innerText(),/2\/12 vs 1\/23/);
      await click('#visualTab');
      assert.match(await ui('#veStatus0').innerText(),/Line\s*13 points/);
      assert.match(await ui('#veStatus1').innerText(),/Too few points\s*3 points/);
      await fits('visual-kennedy');
      await click('#auditBack');await click('[data-case="5"]');
      await ui('#veMetrics1').waitFor();
      assert.match(await ui('#veMetrics0').innerText(),/18.49 km/);
      assert.match(await ui('#veMetrics1').innerText(),/11.04 km gap/);
      assert.match(await ui('#veRecord').innerText(),/NM250/);
      await fits('visual-nome');
      await ui('#veLeft').selectOption('filed');
      assert.match(await ui('#veStatus0').innerText(),/Too wide/);
      await click('#veReset');await click('#veExtent');await click('#veTrace');
      assert.match(await ui('#workChain').locator('..').innerText(),/District summary/);
      await click('#visualTab');await click('#auditBack');await click('[data-case="6"]');
      await ui('#veMetrics1').waitFor();
      assert.match(await ui('#veStatus1').innerText(),/Line\s*7 points/);
      assert.match(await ui('#veTable').innerText(),/6\/15 vs 2\/5/);
      await click('#veOne summary');await ui('#veOneResults [data-point="10034614"]').waitFor();
      assert.match(await ui('#veOneResults').innerText(),/6 of 7 single-position omissions/);
      await click('#veOne summary');
      await ui('#vePosition').selectOption('10034614');
      assert.match(await ui('#veRecord').innerText(),/Rawhide tunnel/);
      await click('#veOmit');assert.match(await ui('#veMetrics1').innerText(),/8.20 km gap/);
      await click('#veClear');
      await ui('#vePosition').selectOption('10077899');
      assert.match(await ui('#veRecord').innerText(),/Great App vein/);
      await ui('#veRight').selectOption('traced');
      await ui('#vePosition').selectOption('10310611');await click('#veOmit');
      assert.match(await ui('#veMetrics1').innerText(),/17.05 km/);
      await fits('visual-jumper');
      await click('#veClear');await click('#veSources');
      assert.equal(await host.locator('#veSources article').count(),7);
      if(!phone){
        const csv=page.waitForEvent('download');await click('#veExport');
        const destination=path.join(report,'visual-comparison.csv');
        await (await csv).saveAs(destination);
        const saved=fs.readFileSync(destination,'utf8');
        assert.match(saved,/Great App vein/);assert.match(saved,/10072448/);
      }
      await click('#close');await click('#missing');await click('#visualBrowse');
      await ui('#veSummary').waitFor({timeout:60000});
      assert.match(await ui('#veSummary').innerText(),/4 of 2,189/);
      await fits('visual-index');
      await ui('#veBefore').selectOption('shared');await ui('#veAfter').selectOption('archived');
      await ui('#veFilter').selectOption('fit');
      assert.match(await ui('#veSummary').innerText(),/5 of 2,189/);
      await click('[data-comparison="433"]');await ui('#veMetrics0').waitFor();
      assert.match(await ui('#veStatus0').innerText(),/Too wide/);
      assert.match(await ui('#veMetrics1').innerText(),/17.12 km/);
      await click('#auditBack');assert.equal(await ui('#veFilter').inputValue(),'fit');
      await ui('#veFilter').selectOption('none');
      assert.match(await ui('#veSummary').innerText(),/1,234 of 2,189/);
      await click('[data-example="679"]');await ui('#veMetrics1').waitFor();
      assert.match(await ui('#veStatus1').innerText(),/Line\s*6 points/);
      await click('#close');await click('#reset');await wait();
    };
    await checkNotes(false);
    const scales=async name=>{
      const r=await ui('#radius').inputValue();
      await click('#radii');await ui('#scaleMap').waitFor();
      assert.equal(await host.locator('#scaleChoices button').count(),6);
      assert.equal(await ui('#scaleChoices [aria-pressed="true"]').getAttribute('data-radius'),r);
      assert.ok(await ui('#scaleContent').evaluate(el=>el.scrollWidth<=el.clientWidth+1));
      await snap(name);
    };
    await scales('radii');
    assert.match(await ui('#scaleFacts').textContent(),/Split/);
    await click('#stripChart button:nth-child(6)');
    assert.match(await ui('#stripReadout').textContent(),/ km/);
    await snap('radii-strip');
    await click('[data-radius="2"]');
    assert.equal(await host.locator('#stripChart [aria-pressed="true"]').count(),0);
    await click('[data-radius="150"]');await snap('radii-wide');
    const downloadRadii=async name=>{
      const saving=page.waitForEvent('download');await click('#saveScales');
      const exportFile=path.join(report,name+'.png');
      await (await saving).saveAs(exportFile);
      assert.ok(fs.statSync(exportFile).size>10000);
    };
    await downloadRadii('radii-export');
    await page.keyboard.press('Escape');await ui('#scaleDialog').waitFor({state:'hidden'});
    assert.ok(await host.isVisible());assert.equal(await ui('#radius').inputValue(),'15');
    const firstPlace=await ui('#place').innerText();
    await click('#wider');await ui('#results .wider-match').waitFor();
    assert.equal(await ui('#place').innerText(),firstPlace);
    await snap('wider');
    const top=await ui('#results .result').getAttribute('data-index');
    const more=await ui('#results .wider-match').innerText();
    await click('#results .result');await wait();
    assert.equal(await ui('#results [aria-pressed="true"]').getAttribute('data-index'),top);
    await scales('wider-district');
    const radius=more.match(/\d+/g).at(-1);
    await click('[data-radius="'+radius+'"]');await ui('#scaleFacts .wider-match').waitFor();
    await snap('wider-fit');await downloadRadii('wider-export');await click('#closeScales');
    await click('#wider');
    assert.equal(await ui('#results .result').getAttribute('data-index'),'0');
    assert.equal(await ui('#results [aria-pressed="true"]').getAttribute('data-index'),top);
    const common=async title=>{
      await ui('#against').selectOption('core');await wait();
      assert.equal(await ui('#k').inputValue(),'3');
      assert.ok(await ui('#k').isDisabled());
      assert.match(await ui('#caption').textContent(),/Shared/);
      await snap(title);
      await click('#compare');await ui('#coreCheck').waitFor();
      await snap(title+'-check');
      await click('#close');
    };
    await common('common');
    await ui('#radius').selectOption('5');await wait();
    assert.match(await ui('#caption').textContent(),/Split persists/);
    await click('#compare');
    assert.match(await ui('#coreCheck').textContent(),/5 minerals \(8 \/ 5, split persists\)/);
    await snap('paired-lengths');await click('#close');
    await click('#results [data-index="1"]');await wait();
    assert.match(await ui('#caption').innerText(),/11 positions/);
    await scales('radii-utah');
    assert.match(await ui('#scaleFacts').textContent(),/11 locations\. Split loses support/);
    await click('#closeScales');
    await click('#compare');
    assert.match(await ui('#roleCheck').innerText(),/2 A only, 12 B only and 14 shared/);
    await snap('utah-role');await click('#close');
    await click('#browse');await ui('#query').fill('Kearns-Keith');
    await click('#choices .opt');
    await ui('.record').waitFor();
    assert.match(await ui('.record').innerText(),/14700[\s\S]*Hanauer/);
    await click('#close');
    await project();await page.locator('#mlBack').click();await wait();
    await click('#reset');await wait();
    await click('#compare');await snap('contrast');
    assert.equal(await host.locator('#choices [data-layer]').count(),await page.locator('#mineral option').count());
    await click('#choices [data-layer]:enabled');
    assert.ok(await ui('#lens').isVisible());
    await scales('radii-lens');
    assert.ok(await ui('.scale-ring').isVisible());await click('#closeScales');
    await click('#lens');
    await project();
    await snap('boundary');
    const before=await nativePoint();assert.ok(before,'No group A marker on native map');
    await page.mouse.move(740,365);await page.mouse.down();await page.mouse.move(780,400,{steps:6});await page.mouse.up();
    await wait();
    const after=await nativePoint();assert.ok(after);assert.notDeepEqual(before,after);
    await page.mouse.click(...after);
    await ui('#dialog[open] .record').waitFor();await snap('point');
    await click('#close');await click('#texas');await wait();await snap('texas');
    await click('#missing');assert.match(await ui('#unmappedList').innerText(),/No additional/);
    await click('#close');
    assert.match(await ui('#groups').textContent(),/Malachite/);
    await scales('radii-texas');
    assert.match(await ui('#scaleFacts').textContent(),/75 km · Line/);
    await click('[data-radius="150"]');
    assert.match(await ui('#scaleFacts').textContent(),/Hatching/);
    await snap('radii-limit');await downloadRadii('texas-export');await click('#closeScales');
    await project();await snap('line');
    await page.locator('#mlBack').click();await wait();
    await click('#reset');await wait();await click('[data-tab="band"]');await wait();
    await scales('radii-band');await click('#closeScales');
    await project();await snap('band');
    await page.locator('#mlClear').click();await wait();
    assert.ok(parseFloat(await page.locator('#zoom').textContent())<=44);
    assert.ok(await page.locator('#mineralLayersRibbon').isHidden());
    // A phone visit in the overprint check can leave Field evidence collapsed.
    if(await page.locator('#mineral').isHidden())await page.locator('#fold').click();
    await page.locator('#mineral').selectOption('calcite');
    await open();
    await click('#selected');await wait();assert.equal(await ui('#minerals span').textContent(),'Calcite');
    await ui('#range').selectOption('400');await wait();assert.ok(await ui('#nearby').isVisible());
    await click('#reset');await wait();
    await ui('#against').selectOption('neighbors');await wait();await snap('neighbors');
    assert.match(await ui('#groups').textContent(),/Other nearby mineral lists/);
    await scales('radii-neighbors');
    assert.match(await ui('#scaleFacts').textContent(),/Other nearby mineral lists/);
    await click('#closeScales');
    await click('#world');await wait();await snap('world');
    assert.ok(await ui('#radii').isHidden());
    const saving=page.waitForEvent('download');await click('#save');const exported=await saving;
    const png=path.join(report,'world-export.png');
    await exported.saveAs(png);
    assert.ok(fs.statSync(png).size>1000);
    await click('#local');await wait();
    await click('[data-scope="all"]');await wait();
    await click('#more summary');await click('#broad');await wait();
    console.log('Unrestricted:',await ui('#summary').textContent());
    await click('#method');await snap('method');
    await page.keyboard.press('Escape');await ui('#dialog').waitFor({state:'hidden'});
    assert.ok(await host.isVisible());
    await page.keyboard.press('Escape');await host.waitFor({state:'hidden'});
    assert.equal(requests.length,0,'Layer search unexpectedly fetched the mine archive');
    await page.locator('#associations').click();await page.locator('#coverage').waitFor();
    await page.locator('#closeScope').click();
    await page.setViewportSize({width:390,height:844});
    // Wait for the globe's desktop-to-phone resize handler to finish folding.
    await page.locator('#fold[aria-expanded="false"]').waitFor();
    await page.locator('#fold').click();
    await page.locator('#fold[aria-expanded="true"]').waitFor();
    await open();await snap('phone');await missing(true);await checkNotes(true);await common('phone-core');
    await scales('phone-radii');await click('#stripChart button:nth-child(7)');
    await snap('phone-strip');await click('#closeScales');
    await project();await snap('phone-globe');
    await page.locator('#mlBack').click();await wait();
    await click('#browse');await click('#choices .opt');await ui('[data-visit]').waitFor();
    await click('[data-visit]');
    await page.locator('#detail:not([hidden])').waitFor({timeout:45000});
    assert.ok(await host.isHidden());
    if(offline)assert.equal(requests.length,0);
    else assert.ok(requests.length>0);
    await snap('native-record');
    // Opening a shared link from the address bar and navigating back out of it.
    await page.goto('about:blank');
    await page.goto(url.href+'#mineral-layers',{timeout:90000});
    await host.waitFor();await wait();
    assert.ok(await ui('#project').isEnabled());
    assert.equal(page.workers().length,1);
    const stopped=page.workers()[0].waitForEvent('close');
    await click('#exit');await stopped;
    assert.ok(await host.isHidden());
    assert.equal(new URL(page.url()).hash,'');
    await page.evaluate(()=>location.hash='mineral-layers');
    await host.waitFor();await wait();
    await page.evaluate(()=>location.hash='');
    await host.waitFor({state:'hidden'});
    await page.goto(url.href+'#mineral-layers/hendrickson',{timeout:90000});
    await ui('#veMetrics1').waitFor({timeout:60000});
    assert.match(await ui('#veMetrics1').innerText(),/11.04 km gap/);
    await click('#auditCSV');assert.ok(await ui('#veSources').evaluate(el=>el.open));
    await page.evaluate(()=>location.hash='mineral-layers/jumper-golden-rule');
    await ui('#vePosition option[value="10077899"]').waitFor({state:'attached',timeout:60000});
    assert.match(await ui('#veMetrics1').innerText(),/17.12 km × 0.80 km/);
    await page.evaluate(()=>location.hash='mineral-layers/compare');
    await ui('#veSummary').waitFor({timeout:60000});
    assert.match(await ui('#veSummary').innerText(),/4 of 2,189/);
    await click('#close');await click('#exit');await host.waitFor({state:'hidden'});
    assert.equal(new URL(page.url()).hash,'');
    await alignPhone();
    assert.deepEqual(errors,[]);
    console.log('Mineral Layers globe checks passed');
  }catch(error){
    console.error(errors,await ui('#busy').allTextContents(),await page.locator('#loading').textContent());
    await snap('error');throw error;
  }finally{await page.close();}
}
(async()=>{
  assert.ok(!fs.existsSync(log),'Inspect the previous test record before starting a new session');
  const server=await chromium.launchServer({channel:process.env.CHANNEL||'msedge',headless:true,args:['--disable-background-networking','--enable-unsafe-swiftshader']});
  const helper=server.process();
  const port=Number(new URL(server.wsEndpoint()).port);
  try{
    const creation=cp.execFileSync('powershell.exe',['-NoProfile','-Command','(Get-Process -Id '+helper.pid+').StartTime.ToUniversalTime().ToString("o")'],{windowsHide:true,encoding:'utf8'}).trim();
    fs.writeFileSync(log,JSON.stringify({pid:helper.pid,creation,executable:helper.spawnfile,owner:process.env.LAYERS_TEST_OWNER||'mineral-layers',task:'mineral-globe',purpose:'Verify mineral layer comparisons',port,start:creation,expiry:'End of test',stop:'Playwright browserServer.close',restart:'node source/occurrences/mineral-layers/browser.test.cjs',cwd:root}));
    const browser=await chromium.connect(server.wsEndpoint());
    try {await check(browser);} finally {await browser.close();}
  }finally{
    await server.close();
    assert.notEqual(helper.exitCode,null);
    await new Promise((resolve,reject)=>{
      const conn=require('node:net').connect(port,'127.0.0.1');
      conn.once('error',e=>{if(e.code==='ECONNREFUSED')resolve();else reject(e)});
      conn.once('connect',()=>{conn.end();reject(Error('Port still in use'))});
    });
    if(fs.existsSync(log)&&JSON.parse(fs.readFileSync(log,'utf8')).pid===helper.pid)fs.unlinkSync(log);
    console.log('Test browser exited and port released');
  }
})().catch(e=>{console.error(e);process.exitCode=1});
