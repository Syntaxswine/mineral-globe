const fs=require('fs')
const read=p=>fs.readFileSync(p,'utf8')
const layersPreview=process.argv.includes('--layers-preview')
const publish=process.argv.includes('--public'),rebuild=layersPreview||process.argv.includes('--rebuild')
if(layersPreview&&publish)throw Error('Use --layers-preview without --public')
const publicBuild=publish||rebuild
const dest=layersPreview?'../../Mineral-Layers-preview.html':publicBuild?'../../index.html':'../../Vugg-Atlas.html'
// A clean Git checkout can rebuild the interface from the shipped, filtered payloads.
const distribution=require('./atlas_parts.cjs')
const packed={}
let parts=[]
if(rebuild){
 const html=read('../../index.html')
 const manifest=JSON.parse(read('../../provenance.json'))
 parts=manifest.mine_parts
 distribution.packaged(manifest)
 const prefixes={'catalog.gz':'const bytes=Uint8Array.from(atob("','supplement.gz':'[Uint8Array.from(atob("','network.gz':'const networkPayload=()=>"'}
 for(const [file,marker] of Object.entries(prefixes)){
  const data=html.split(marker)[1]?.split('"')[0]
  if(!data||require('crypto').createHash('sha256').update(Buffer.from(data,'base64')).digest('hex')!==JSON.parse(read('../../provenance.json')).payload_sha256[file])throw Error('Invalid '+file)
  packed[file]=data
 }
}
if(publish)parts=distribution.split(fs.readFileSync('release/mines.gz'))
const base64=p=>packed[p]||fs.readFileSync(publish&&['network.gz','mines.gz'].includes(p)?'release/'+p:p).toString('base64')
// Store register bytes once, preserving UTF-8, whitespace and order.
// Existing mine navigation awaits prepare(). Spinning the globe and
// browsing mineral localities need none of these parsed objects.
const studies={"nguData":"NGU","gemmaData":"GeMMA","orphanData":"OAM","yukonData":"Yukon","bergData":"Berg","matraData":"Matra","tanamiData":"Tanami","scarpData":"Scarp","terraceData":"Terrace","pamirData":"Pamir","ghatData":"Ghat","riftData":"Rift","groveData":"Grove","pineData":"Pine","sudData":"Sud","lodeData":"Lode","facetData":"Facet","bellevueData":"Bellevue","suyocData":"Suyoc","jilauData":"Jilau","lampangData":"Lampang","aynakData":"Aynak","ishData":"Ish","qadishaData":"Qadisha","kianData":"Kian","baryData":"Bary","vohyData":"Vohy","nileData":"Nile","wetarData":"Wetar","shiftData":"Shift","coveData":"Cove","shieldData":"Shield","kweData":"Kwekwe","taguData":"Tagu","mekongData":"Mekong","ranongData":"Ranong","facesData":"Faces","artigasData":"Artigas","koryakData":"Koryak","creeksData":"Creeks","farData":"FarEast","taimyrData":"Taimyr","discData":"Disc","hijazData":"Hijaz","drinData":"Drin","lakeData":"Lake","temirData":"Temir","cairnData":"Cairn","paranaData":"Parana","marbleData":"Marble","jettyData":"Jetty","harbourData":"Harbour","landingData":"Landing","mantoData":"Manto","orebodyData":"Orebody","lavraData":"Lavra","tarnData":"Tarn","rutileData":"Rutile","karooData":"Karoo","emiratesData":"Emirates","suomiData":"Suomi","agderData":"Agder","knipanData":"Knipan","craieData":"Craie","atticaData":"Attica","reefmapData":"ReefMap","irisData":"Iris"}
const studyScript=()=>{
 const names=Object.keys(studies)
 const records=Object.values(studies).map(name=>{
  const data=fs.readFileSync('../../Vugg-'+name+'.json')
  const packed=require('node:zlib').gzipSync(data,{level:9})
  return '/*register:'+name+'*/"'+packed.toString('base64')+'"'
 })
 return 'let '+names.join(',')+';async function openStudyTables(){if('+names[0]+')return;['+names.join(',')+']=await Promise.all(['+records.join(',')+'].map(async b=>{const bytes=Uint8Array.from(atob(b),c=>c.charCodeAt(0));return new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream("gzip"))).json()}))}'
}
const layout=read('../layout.html')
const intro=layout.split('<aside>')[0].replaceAll('Mineral Atlas','Vugg · Mineral occurrences').replace('</style>',read('panel.css')+'</style>')
const nav=layout.slice(layout.indexOf('<div id="controls">'),layout.indexOf('<dialog>'))
const scene=read('../atlas.js').replace("['relief','porphyry','sediment','provinces','rocks','karst','worldKarst']","['relief']").replace('orient(-128,18)','orient(-35,28)').replace('0:276','0:310').replace('setupHeat()','').replace('drawFaults()','')
const mediation=JSON.parse(read('../../Vugg-Mediation.json'))
require('./mediation.cjs').checkArchive(mediation)
const selenite=JSON.parse(read('../../Vugg-Selenite.json'))
const tsumeb=JSON.parse(read('../../Vugg-Tsumeb.json'))
const waters=read('../../Vugg-Tsumeb-water.csv').trimEnd().split(/\r?\n/).slice(1).map(line=>{
 const values=line.split(',')
 if(values.length!==12||line.includes('"'))throw Error('Review changed Bowell table format')
 return values.slice(0,8)
})
if(waters.length!==60||tsumeb.rows.length!==12||tsumeb.revision!==require('./salinity-review.cjs').revision)throw Error('Incomplete Tsumeb audit')
if(selenite.revision!==tsumeb.revision||selenite.groups.length!==6||selenite.groups.some(g=>g.rows.length!==4))throw Error('Incomplete selenite comparison')
let script=[
  '(async function(){',
  'const balticStudy='+JSON.stringify(JSON.parse(read('../../Vugg-Baltic-study.json')))+';',
  'const northernStudy='+JSON.stringify(JSON.parse(read('../../Vugg-Kola.json')))+';',
  'const borneoStudy='+JSON.stringify(JSON.parse(read('../../Vugg-Malaysia-study.json')))+';',
  'const brineStudy='+JSON.stringify(JSON.parse(read('../../Vugg-Halite-study.json')))+';',
  'const omanStudy='+JSON.stringify(JSON.parse(read('../../Vugg-Oman-study.json')))+';',
  'const pennineStudy='+JSON.stringify(JSON.parse(read('../../Vugg-Pennine-study.json')))+';',
  'const publicAtlas='+publicBuild+';',
  'const mediationData='+JSON.stringify(mediation)+';',
  'const seleniteData='+JSON.stringify(selenite)+';',
  'const tsumebData='+JSON.stringify({tsumeb,waters})+';',
  'const salinityAudit='+JSON.stringify(require('./salinity-review.cjs'))+';',
  'const saltAudit='+read('../../Vugg-Grimsel-salinity.json')+';',
  'const bytes=Uint8Array.from(atob("'+base64('catalog.gz')+'"),c=>c.charCodeAt(0));',
  'const catalog=await new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream("gzip"))).json();',
  'const supplement=await new Response(new Blob([Uint8Array.from(atob("'+base64('supplement.gz')+'"),c=>c.charCodeAt(0))]).stream().pipeThrough(new DecompressionStream("gzip"))).json();',
  'const assets=["data:image/jpeg;base64,'+base64('../earth.jpg')+'"],lines='+read('../lines.json')+',registry='+read('sources.json')+';',
  require('./mine_columns.cjs').toString(),
  studyScript(),
  distribution.script(parts,publicBuild?null:base64('mines.gz')),
  'const networkPayload=()=>"'+base64('network.gz')+'";',
  scene,read('browser.js'),read('spain.js'),'const waterStudy='+read('../../Vugg-Water-study.json').trim()+';','const surveyMaps='+JSON.stringify(['Koro','Qarhan'].map(k=>base64('../../Vugg-'+k+'.svg')))+';',read('water.js'),'const arcticData='+read('../../Vugg-Arctic.json').trim()+';',read('arctic.js'),'const cabinetData='+read('../../Vugg-Cabinet.json').trim()+';','const tanzaniaData='+read('../../Vugg-Tanzania.json').trim()+';',read('tanzania.js'),'const pipesData='+read('../../Vugg-Pipes.json').trim()+';',read('pipes.js'),'const reefData='+read('../../Vugg-Reef.json').trim()+';',read('reef.js'),read('cabinet.js'),read('maus.js'),read('footprints.js'),read('kukulbey.js'),read('yearbook.js'),read('afghanistan.js'),read('faroes.js'),read('coal.js'),read('aruba.js'),read('polar_quarries.js'),'const urals='+JSON.stringify(JSON.parse(read('../../Vugg-Urals.json')))+';','const straitsStudy='+read('../../Vugg-Straits.json').trim()+';',read('straits.js'),'const irishStudy='+read('../../Vugg-Irish.json').trim()+';',read('irish.js'),'const armeniaStudy='+read('../../Vugg-Armenia.json').trim()+';',read('armenia.js'),'const moldovaStudy='+read('../../Vugg-Moldova.json').trim()+';',read('moldova.js'),'const cyprusStudy='+read('../../Vugg-Cyprus.json').trim()+';',read('cyprus.js'),'const pripyatStudy='+read('../../Vugg-Pripyat.json').trim()+';',read('pripyat.js'),'const fellsStudy='+read('../../Vugg-Fells.json').trim()+';',read('fells.js'),'const langdonData='+read('../../Vugg-Langdon.json').trim()+';',read('langdon.js'),read('yukon.js'),read('orphan.js'),read('gemma.js'),read('ngu.js'),read('berg.js'),read('matra.js'),read('tanami.js'),read('scarp.js'),read('terrace.js'),read('pamir.js'),read('ghat.js'),read('rift.js'),read('grove.js'),read('pine.js'),read('sud.js'),read('lode.js'),read('facet.js'),read('bellevue.js'),read('suyoc.js'),read('jilau.js'),read('lampang.js'),read('aynak.js'),read('ish.js'),read('qadisha.js'),read('kian.js'),read('bary.js'),read('vohy.js'),read('nile.js'),read('wetar.js'),read('shift.js'),read('cove.js'),read('shield.js'),read('kwekwe.js'),read('tagu.js'),read('mekong.js'),read('ranong.js'),read('faces.js'),read('artigas.js'),read('koryak.js'),read('creeks.js'),read('far.js'),read('taimyr.js'),read('disc.js'),read('hijaz.js'),read('drin.js'),read('lake.js'),read('temir.js'),read('cairn.js'),read('parana.js'),read('marble.js'),read('jetty.js'),read('harbour.js'),read('landing.js'),read('manto.js'),read('orebody.js'),read('lavra.js'),read('tarn.js'),read('rutile.js'),read('karoo.js'),read('emirates.js'),read('suomi.js'),read('agder.js'),read('knipan.js'),read('craie.js'),read('attica.js'),read('wit.js'),read('austrian.js'),read('chita.js'),read('nemunas.js'),read('plata.js'),read('cananea.js'),read('belgium.js'),read('namur.js'),read('gravel.js'),read('naito.js'),read('eruu.js'),read('anas.js'),read('paro.js'),read('qin.js'),read('kalba.js'),read('azzer.js'),read('kafubu.js'),read('erz.js'),read('fjord.js'),read('kachin.js'),read('waikato.js'),read('baksan.js'),read('taiga.js'),read('forge.js'),read('veld.js'),read('turgai.js'),read('sary.js'),read('carpath.js'),read('tatry.js'),read('adria.js'),read('sava.js'),read('druk.js'),read('mine_records.js'),read('areas.js'),'const zbudza='+JSON.stringify(JSON.parse(read('../../Vugg-Zbudza.json')))+';',read('frontier.js'),'const solotvynoArchive='+JSON.stringify(JSON.parse(read('../../Vugg-Solotvyno-archive.json')))+';','const polishShapes='+JSON.stringify(JSON.parse(read('../../Vugg-Poland-overlap.json')))+';',read('poland.js'),read('chile.js'),read('brazil.js'),read('island_field.js'),read('caribbean.js'),read('gulf.js'),read('sthelena.js'),read('bissau.js'),read('christmas.js'),read('estonia.js').replace('/*EGT_RINGS*/{}','/*EGT_RINGS*/'+read('estonia-areas.json').trim()),read('finland.js'),read('antilles.js'),'const butteStudy='+read('../../Vugg-Butte.json').trim()+';','const pyreneesStudy='+read('../../Vugg-Pyrenees.json').trim()+';',read('pyrenees.js'),read('mines.js'),read('associations.js'),"choose('fluorite')",read('inclusions.js'),read('broth.js'),read('grimsel.js'),read('tsumeb.js'),read('selenite.js'),read('mediation.js'),read('salinity.js'),read('../controls.js').replace('Math.min(14,','Math.min(44,'),
  'mineLayer.followMine()',
  '})().catch(err=>{document.getElementById("loading").textContent=err.message;console.error(err)})'
].join('\n')
// Use the filtered association network for Pages, offline downloads and rebuilds.
// --layers-preview changes the output path only.
if(publicBuild){
 script=require('./mineral-layers/bundle.cjs')(script)
}
new Function(script)
if(!nav||!intro.includes('id="map"')||scene.includes('setupHeat()'))throw Error('Unexpected parent template')
let panel=read('panel.html').replace('<!--NAV-->',nav).replace('<!--CC-BY-->',base64('mrt-attribution.png'))
if(publicBuild)panel=panel.replace('<!--OFFLINE-->','<small id="offlineGlobe" hidden><a href="offline.html" target="_blank" rel="noopener">Save the complete globe offline ↗</a></small>').replace('786,379','781,907').replace('605,220','600,748')
 .replace(/<a href="https:\/\/data\.ontario\.ca.*?covers selected producer categories\./,'Bulk BC, Ontario and Nordic inventories are excluded from this public edition.')
 .replace(/<p>Green squares.*?<\/p>/,'<p>Green squares mark regional mine records. BC growth reviews use approximate reference positions and source links.</p>')
 .replace(/Nordic data from .*?breakdown assumed\. /,'').replace(/Nordic data from .*?tonnages\. /,'')
 .replace('USGS, BC, Nordic or Tasmanian','USGS, Victorian or Tasmanian')
fs.writeFileSync(dest,intro+panel+'<script>'+script.replace(/<\/script/gi,'<\\/script')+'</script></html>')
if(publicBuild&&!layersPreview)fs.writeFileSync('../../offline.html',distribution.downloadPage())
if(publish){
 const manifest={archive_sha256:distribution.hash(fs.readFileSync(dest)),mine_parts:parts,payload_sha256:{'mines.gz':distribution.hash(fs.readFileSync('release/mines.gz'))}}
 const one=distribution.bundled(manifest)
 fs.writeFileSync('release/parts.json',JSON.stringify({mine_parts:parts,offline_sha256:distribution.hash(one),offline_bytes:one.length,download_page_sha256:distribution.hash(fs.readFileSync('../../offline.html'))}))
}
console.log('Wrote',fs.statSync(dest).size,'bytes')
