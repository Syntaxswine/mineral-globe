"""Kazuki Naito, GSJ/AIST Interim Reports 69 and 73, with MLIT N03 controls.
Keep map observations as observations. Their IDs do not enumerate physical mines.
"""
from functools import lru_cache
from pathlib import Path
from collections import Counter,defaultdict
import csv,io,re,json,zipfile,math,hashlib
from sary import tab,sha,ROOT
D=Path(__file__).resolve().parent/'khajuu63'
OLD='069_2015_GJSON.zip'
CSV='073_2017_DATA.zip'
PREFIX='GSJ-'
def b(f):return (D/f).read_bytes()
def url(f):return b(f+'.url').decode().strip()
def unpack(f,i=0):
    with zipfile.ZipFile(D/f)as z:return z.read(z.namelist()[i])
def seq(v):return ' | '.join(dict.fromkeys(str(k)for k in v if k))
def first(s):return s.split(' | ')[0]
def digest(s):return sha(s.encode('utf8'))
def edition():
    content=unpack(CSV,1)
    rows=content.decode('cp932').splitlines()
    items=list(csv.DictReader(rows))
    assert len(items)==len(rows)-1==12981 and len(set(v['id']for v in items))==12981
    for n,r in enumerate(items,2):
        yield r,n,sha(rows[n-1].encode('cp932'))
SCALE={'20万分の1地質図幅':200000,'7.5万分の1地質図幅':75000,'7万5千分の1地質図幅':75000,
       '5万分の1地質図幅':50000,'50万分の1鉱物資源図':500000}
STATUS={'-1':'No mining indicated','0':'History unclear','1':'Mining on another scale','2':'Mining on cited sheet'}
PREF='Hokkaido Aomori Iwate Miyagi Akita Yamagata Fukushima Ibaraki Tochigi Gunma Saitama Chiba Tokyo Kanagawa Niigata Toyama Ishikawa Fukui Yamanashi Nagano Gifu Shizuoka Aichi Mie Shiga Kyoto Osaka Hyogo Nara Wakayama Tottori Shimane Okayama Hiroshima Yamaguchi Tokushima Kagawa Ehime Kochi Fukuoka Saga Nagasaki Kumamoto Oita Miyazaki Kagoshima Okinawa'.split()
# A material term, a chemical element and a mineral species are not interchangeable.
# Preserve ambiguous historical script for direct inspection.
LEXICON="""Gold 金 金鉱 金鑛
Silver 銀 銀鉱 銀鑛
Copper 銅 銅鉱 銅鑛
Manganese マンガン マンガン鉱 マンガン鉱山 満俺 滿俺鑛
Manganese_earth マンガン土
Manganese_feldspar マンガン長石
Manganiferous_hematite 含マンガン赤鉄鉱
Iron 鉄 鉄鉱 鐵鑛
Tin スズ 錫 錫鉱 錫鑛
Lead 鉛 鉛鉱 鉛鑛
Zinc 亜鉛 亜鉛鉱 亞鉛 亞鉛鑛
Mercury 水銀 水銀鑛
Tungsten タングステン タングステン鉱 重石鑛
Molybdenum モリブテン モリブデン モリブデン鉱 水鉛鑛
Molybdenite 輝水鉛鉱
Chromium クロム クローム クローム鉱
Chromite クロム鉄鉱床 クローム鉄鉱 格魯謨鐵鑛
Chromium_sand 砂クロム 砂クローム
Antimony アンチモニ アンチモニー アンチモニー鉱 アンチモニー鉱床 アンチモン 安質母尼鑛
Nickel ニッケル
Arsenic ひ素 ヒ素 砒石 砒素 砒鉱 砒鑛
Titanium チタン
Iron_sulfide 硫化鉄 硫化鉄鉱 硫化鐵鑛
Cu-bearing_iron_sulfide 含銅硫化鉄 含銅硫化鉄鉱 含銅硫化鉄鉱床
Pyrrhotite 磁流鉄鉱 磁硫鉄鉱
Pyrite 黄鉄鉱
Chalcopyrite 黄銅鉱
Magnetite 磁鉄鉱
Iron_sand 砂鉄
Placer_gold 砂金
Placer_platinum 砂白金
Platinum 白金
Limonite 褐鉄 褐鉄鉱 褐鉄鉱床
Barium バリウム バリューム
Cinnabar 辰砂
Beryllium ベリリウム
Bismuth 蒼鉛 ビスマス
Uranium ウラン
Cobalt コバルト
Boron ホウ素
Beryl 緑柱石
Aluminum アルミニウム
Garnet ざくろ石 ガーネット
Fluorite 蛍石 螢石
Feldspar 長石
Gypsum 石膏
Barite 重晶石
Talc タルク 滑石
Asbestos 石綿 石綿鉱床 アスベスト
Graphite 石墨 黒鉛
Sulfur 硫黄 硫黄鉱 硫黄鉱床
Silica_rock けい石 珪石
Silica_sand 珪砂
Quartz 石英
Quartz_sand 石英砂
Diatomite 珪藻土
Clay 粘土
White_clay 白土
Siliceous_white_clay 珪酸白土
Acid_clay 酸性白土
Clay_minerals 粘土鉱物
Pottery_clay 陶土
Pottery_stone 陶石 とう石（陶石）
Rōseki ろう石 ロウ石 蝋石
Kaolinitic_rōseki カオリン質ろう石
Kaolin カオリン
Refractory_material 耐火材料
Fire_clay 耐火粘土
Bentonite ベントナイト
Limestone 石灰石 石灰岩
Crystalline_limestone 石灰石（結晶質）
Calcareous_earth 石灰土
Lime 石灰
Dolomite ドロマイト 苦灰石
Marble 大理石
Stone 石材
Whetstone 砥石
Coal 石炭
Lignite 亜炭
Brown_coal 褐炭
Coal_or_lignite 石炭または亜炭 石炭ないし亜炭
Potassium 加里 カリ カリウム
Phosphorus リン 燐
Guano_(phosphate) グアノ(燐鉱床)
Alunite 明礬石 明ばん石
Jarosite 鉄明礬石
Mica 雲母
Sericite セリサイト 絹雲母
Glauconite 海緑石
Zeolite ふっ石（沸石） ゼオライト 沸石
Diopside 透輝石
Wollastonite 珪灰石
Opal オパール
Amber 琥珀
Perlite パーライト
Obsidian 黒曜石
Pumice_sand 浮石砂
Peridotite かんらん岩
Pegmatite ペグマタイト
Unresolved_甑土 甑土
Oil 石油 油井 石油井
Natural_gas 天然ガス 天然瓦斯 ガス ガス田 ガス井
Oil_and_gas_well 石油・ガス井
Iodine ヨウ素
Methane メタン"""
WORDS={key:label.replace('_',' ')for s in LEXICON.splitlines()for label,*keys in [s.split()]for key in keys}
def products(s):
    parts=re.split('[,・、 ]+|および|及び|(?<=長石)及(?=石英)',s)if s not in WORDS else [s]
    return ', '.join(dict.fromkeys(WORDS[x]for x in parts if x))
def districts(refs):
    import numpy as np,shapely as sh,pyogrio as ogr
    path='/vsizip/'+(D/'N03.zip').as_posix()+'/N03-20250101.shp'
    meta,fids,wkb,cols=ogr.raw.read(path,return_fids=True)
    assert meta['crs']=='EPSG:6668'and list(meta['fields'])==['N03_00'+n for n in '123457']
    polygons=sh.from_wkb(wkb)
    pts=sh.points([(float(r['lon']),float(r['lat']))for r in refs])
    i,j=sh.STRtree(polygons).query(pts)
    sh.prepare(polygons[np.unique(j)])
    ok=sh.covers(polygons[j],pts[i])
    hits=defaultdict(list)
    for index,k in zip(i[ok],j[ok]):
        hits[index].append([str(fids[k])]+[str(c[k]or '')for c in cols])
    return hits
BORDER={'13051','13053',*(str(n)for n in range(13054,13065))}
ERRATA={'6041':('五ッ浜鉱山','五ヶ浜鉱山','2025-12-15'),'6105':('西空川','西三川','2022-11-10'),
        '6126':('?差鉱山','杁差鉱山','2022-11-10')}
LABELS={10450:'Hishikari',11818:'Hishikari',8231:'Garo',9120:'Nittetsu Higashishikagoe',9121:'Higashishikagoe',
    8112:'Shiriya',11271:'Shiriya',1554:'Shigeyasu',1497:'Isa',12256:'Isa',1680:'Shuho',12213:'Sumitomo Shuho',
    3234:'Fujiwara',10575:'Fujiwara',12324:'Fujiwara',5619:'Omi',11592:'Omi',596:'Todaka Tsukumi',
    597:'Nittetsu Tsukumi',604:'Tsukumi',609:'Onoda Tsukumi',11946:'Torigatayama',11238:'Hachinohe'}

def coords(r):
    return float(r['lon']),float(r['lat'])
def gap(p,q):
    from pyproj import Geod
    return Geod(ellps='WGS84').inv(*p,*q)[-1]
@lru_cache(None)
def catalogue():
    data=list(edition())
    controls=districts([r for r,_,_ in data])
    rows=[]
    for i,(r,n,hashcode)in enumerate(data):
        key=r['id']
        scale=SCALE[r['map_name'].split('「')[0]]
        h=controls.get(i,[])
        fid,pref,branch,county,town,ward,code=h[0]if len(h)==1 else ['']*7
        if r['work_status']in ('0','-1'):match=STATUS[r['work_status']]
        elif r['mineral_id']in ('301','303'):match='Oil or gas group'
        elif key in BORDER:match='Island attribution held'
        elif not town:match='No single polygon'
        else:match='Mapped'
        name=LABELS.get(int(key),'')
        title=' · '.join(v for v in (name,r['mine_name'])if v)or r['map_name'].split('「')[1].rstrip('」')+' · '+key
        material=products(r['mineral_j'])if match in ('Mapped','No single polygon','Island attribution held')else ''
        rows.append(dict(id='J'+key,original=key,site=PREFIX+key if match=='Mapped'else '',decision=match,
            name=title,printed=r['mine_name'],material=material,native=r['mineral_j'],symbol=r['mineral'],
            group=r['cat_id'],kind=r['mineral_id'],legend=r['legend_name'],work_status=r['work_status'],history=STATUS[r['work_status']],
            year=r['map_pub_year'],sheet=r['map_name'],scale=scale,width_m=scale//500,map_uri=r['map_uri'],
            publisher=r['map_publisher'],lon=r['lon'],lat=r['lat'],fid=fid,prefecture=pref,region=PREF[int(code[:2])-1]if code else '',
            branch=branch,county=county,town=town,ward=ward,unit=code,correction=seq(ERRATA.get(key,[])),
            file=CSV,locator='mine_jp.csv · row '+str(n)+' · ID '+key,row_sha256=hashcode,source=url('jp.html')))
    return rows
def register(put,links,table):
    for f in (CSV,'N03.zip'):
        links['khajuu63/'+f]=url(f)
    for r in catalogue():
        if not r['site']:continue
        xy=coords(r)
        put(r['site'],'GSJ',*xy,'Japan',r['region'],r['name'],r['history'],r['material'],'',
            'GSJ · Naito '+r['year']+' sheet · 1:'+str(r['scale']),r['map_uri'],r['native'],
            file='khajuu63/'+CSV,locator=r['locator'],locality=r['town']+r['ward'],
            position='Printed symbol centre. About '+str(r['width_m'])+' m across. No current status or individual shaft implied.')

# Yearbook pointers select exactly one historical map observation per reviewed facility.
TIES={66:(10450,0),147:(3234,52),154:(1497,74),158:(9120,4),161:(8112,12),
      162:(11946,78),166:(1554,73),168:(1680,72),171:(8231,2),173:(596,90),213:(5619,23)}
PLACE={'JPN%04d'%k:PREFIX+str(v[0])for k,v in TIES.items()}

SHEETS=(10450,10575,11238,11465,11818,11946,12324,1497,2014,2622,3234,5619,596,8112,8231,9120,9121)
TILES={2622:(0,'2015','Cu and occurrence triangle. The sheet supports the earlier position, but J2631 also has Cu about 299 m away. No mine identity or relocation inferred.'),
       2014:(1,'2017','Cu and working symbol. The later position fits the Kumamoto sheet.'),
       10450:(2,'2017','Au and 菱刈鉱山. See the adjoining tile to the west for the edge of the symbol.'),
       11818:(4,'2017','Large ring and Au,Ag across the tile seam. This coarse marker is not a second shaft.')}
def inside(t,p):
    if not t or not p:return ''
    w,s,e,n=t['bounds']
    return 'Inside'if w<=p[0]<=e and s<=p[1]<=n else 'Outside'
def editions(cat):
    old={int(t['properties']['id']):(n,t) for n,t in enumerate(json.loads(unpack(OLD))['features'],1)}
    new={int(r['original']):r for r in cat}
    sheets=[];changes=[];tiles={}
    for k in SHEETS:
        stem='gsj'+str(k)
        t=json.loads(b(stem+'.json'))
        uri=new[k]['map_uri']
        assert url(stem+'.html')==uri and uri.endswith('map'+str(t['properties']['map_id']))
        tiles[uri]=(stem,t)
        members=[v for v in cat if v['map_uri']==uri]
        outside=seq(r['id']for r in members if inside(t,coords(r))=='Outside')
        w,s,e,n=t['bounds']
        sheets.append(dict(id='S'+str(k),name=t['name'],sheet=new[k]['sheet'],count=len(members),outside=outside,
            west=w,south=s,east=e,north=n,map_uri=uri,file=stem+'.json',locator='TileJSON · bounds',source=url(stem+'.json')))
    for k in sorted(set(old)|set(new)):
        n,r=old.get(k,('',{}));a=r.get('properties',{});x=new.get(k,{})
        p=r.get('geometry',{}).get('coordinates');q=coords(x)if x else None
        dist=round(gap(p,q),2)if p and q else ''
        decision=('Later only'if not a else 'Earlier only'if not x else 'Same coordinates'if p==list(q)else
                  'Over 1 km'if dist>1000 else 'Within 1 km')
        changed=seq(label for label,prev,now in [('Name','mine_name','printed'),('Sheet','map_name','sheet'),
             ('Year','map_pub_year','year'),('Material','mineral_j','native'),('Legend','legend_name','legend')]
             if a and x and str(a[prev])!=x[now])
        stem,t=tiles.get(x.get('map_uri'),('',{}))
        pin=inside(t,p)if x and a.get('map_name')==x['sheet']else ''
        qin=inside(t,q)
        extra=west=pixel=note=ref=''
        if k in TILES:
            tile,ref,note=TILES[k];lon,lat=p if ref=='2015'else q
            z=t['maxzoom'];u=2**z*(lon+180)/360;v=2**z*(1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2
            def target(dx):return t['properties']['alternate_tile_templates']['png'][0]['template'].format(z=z,x=int(u)+dx,y=int(v))
            extra=url('tile%d.png'%tile)
            assert extra==target(0)
            pixel='%.1f%% right, %.1f%% down'%(100*(u%1),100*(v%1))
            if tile in (2,4):
                west=url('tile%d.png'%(tile+1))
                assert west==target(-1)
        changes.append(dict(id='E'+str(k),later=x.get('id',''),decision=decision,metres=dist,changed=changed,
            name=a.get('mine_name',''),sheet=a.get('map_name',''),year=a.get('map_pub_year',''),
            material=a.get('mineral_j',''),legend=a.get('legend_name',''),lon=p[0]if p else '',lat=p[1]if p else '',
            bounds='S'+stem[3:]if stem else '',prior=pin,current=qin,edition=ref,pixel=pixel,tile=extra,west=west,note=note,
            file=OLD if n else CSV,locator='GeoJSON · feature '+str(n)if n else x['locator'],source=url('jp.html')))
    return changes,sheets

# 1-based HTML tr positions including region headers. Extra rows are leads only.
REVIEW={139:67,140:21,141:19,142:32,143:22,144:34,145:11,146:38,148:59,149:83,150:29,151:48,152:15,153:80,
        159:69,160:88,163:87,164:33,165:13,167:37,169:26,170:81,172:76,173:90,174:17,175:41,177:28,203:13,208:13}
MORE={66:[11818],147:[10575,12324],154:[12256],158:[9121],161:[11271],168:[12213],213:[11592],
      142:[11532],145:[11238],150:[11465],159:[12099],160:[597,604,11749],163:[609,604,11749],173:[11749]}
CAUTION={
 66:'Isa, Kagoshima. The SMM operation and gold label agree. Silver appears on the coarser sheet. Neither marker identifies a sampled vein.',
 142:'Buko district crosses the question of identity. Marker in Chichibu, Yearbook in Yokoze.',
 145:'Hachinohe listing, but the coarse marker falls in Hashikami.',
 150:'The district includes both limestone and dolomite. Need a quarry plan.',
 154:'Ube Isa includes the operator prefix. The printed name is Isa in Mine City, Yamaguchi.',
 158:'Nittetsu prefix on the detailed sheet. Directory row 5 is a different name, Shikagoe.',
 159:'Ikura and Ikurano need an explicit historical crosswalk.',
 160:'Two operators share the Shin-Tsukumi name in rows 87 and 88. Earlier Nittetsu label lacks Shin.',
 162:'The directory address is in Suzaki. Kochi Prefecture §5 places this quarry in Niyodogawa. Do not move it to the coast.',
 163:'Rows 87 and 88 are separate listings. Do not transfer the former Onoda label to this facility.',
 173:'Gomagara section only. Todaka company history and 2006 paper p.624 distinguish the other face. See Vugg-Gravel.md.'}
def facilities(cat):
    from lxml.html import fromstring
    tr=fromstring(b('lime.html').decode()).xpath('//tr')
    lookup={int(v['original']):v for v in cat}
    jp=defaultdict(list)
    for r in tab('Yearbook'):
        if r['code']=='JP':jp[r['facility']].append(r)
    for k,entries in jp.items():
        r=entries[0];n=int(k[3:]);key,row=TIES.get(n,(0,REVIEW.get(n,0)))
        a=lookup.get(key,{})
        cells=[' '.join(t.text_content().split())for t in tr[row-1].xpath('./td')]if row else []
        operator,name=cells[:2]if cells else ('','')
        if key and row:
            assert a['town']in cells[3]or n==162
            assert name.rstrip('鉱山')in a['printed']or (n==154 and a['printed']=='伊佐鉱山') or (n==173 and name=='戸髙鉱山' and a['printed']=='戸高津久見鉱山')
            assert 'Limestone'in a['material']
        others=MORE.get(n,[])
        lead='lime.html'if row else 'smm.html'if n==66 else ''
        note=CAUTION.get(n,'Same mine name, municipality and limestone. No pit or continuity across editions implied.'if key else
            'Directory lead only. A place of business or complex name does not locate a working.'if row else 'No reviewed marker link.')
        witness={66:'smmjp.html',162:'kochi.html',171:'htk.html'}.get(n)
        yield dict(id=k,name=r['name'],entries=seq(v['entry']for v in entries),material=seq(v['commodity']if n==66 else v['form']or v['commodity']for v in entries),
            operator=r['operator'],place=r['place'],decision='Map reference'if key else 'Unplaced',reference=a.get('id',''),
            site=a.get('site',''),other=seq(lookup[h]['id']for h in others),
            offsets_m=seq(str(round(gap(coords(a),coords(lookup[h]))))for h in others)if key else '',
            company=operator,listing=name,row_sha256=digest(' | '.join(cells))if cells else '',
            note=note,file=lead,locator='Directory · tr '+str(row)if row else 'Hishikari Mine'if n==66 else '',
            source=url(lead)if lead else '',witness=url(witness)if witness else '')

def sources():
    files={'jp.html':'GSJ, AIST · Interim Reports · downloads and updates',
           'use.html':'GSJ, AIST · terms of use',
           'jp.pdf':'Kazuki Naito · GSJ Interim Report 69 · 2015',
           OLD:'GSJ, AIST · first edition GeoJSON',
           '069_2015_SHP.zip':'GSJ, AIST · first edition SHP and DBF',
           '073_2017.pdf':'Kazuki Naito · GSJ Interim Report 73 · 2017',
           CSV:'GSJ, AIST · second edition including corrections through 2025-12-15',
           '073_2017_errata.pdf':'GSJ, AIST · errata to second edition',
           'mlit.html':'MLIT · National Land Numerical Information · N03 metadata',
           'N03.zip':'MLIT · administrative areas · 2025-01-01 · JGD2011',
           'smm.html':'Sumitomo Metal Mining · Hishikari Mine',
           'smmjp.html':'Sumitomo Metal Mining · Hishikari Mine · Japanese',
           'lime.html':'Limestone Association of Japan · members and mines',
           'htk.html':'HTK · Garo',
           'kochi.html':'Kochi Prefecture · section 5 · Torigatayama',
           'torigata.pdf':'Nittetsu Mining · Torigatayama operation · transport route',
           'san.pdf':'Nishimura et al. 2008 · doi:10.2465/jmps.070612a · pp. 94–99',
           'gifu.pdf':'Ohtani, Sasada and Matsunaga · Hijiori fracture development · pp. 217–227',
           'faure.pdf':'Faure and Matsuhisa · NZ Geothermal Workshop 2000 · hydrogen isotopes · pp. 25–30',
           'p7397.pdf':'Mongolia EIC · Khajuu Ulaan · 2022 performance report',
           'p7431.pdf':'Mongolia EIC · Khajuu Ulaan · 2024 plan'}
    for k in (9965,7827,2026):files['e%d.html'%k]='Mongolia EIC · assessment '+str(k)
    for k in SHEETS:
        files['gsj%d.html'%k]='GSJ, AIST · publication record'
        files['gsj%d.json'%k]='GSJ, AIST · TileJSON'
    for i in range(6):files['tile%d.png'%i]='GSJ, AIST · original sheet tile · visual control'
    for f,note in files.items():
        with (D/f).open('rb')as fp:h=hashlib.file_digest(fp,'sha256').hexdigest()
        yield dict(file=f,path='khajuu63/'+f,bytes=(D/f).stat().st_size,sha256=h,accessed=b(f+'.time').decode().strip(),
            note=note,source=url(f))
    for r in tab('Eruu-sources'):
        if r['file']in ('d0.json','ng25.pdf','ng23.pdf','tz20.pdf','lic0.json','lic2.json','lic3.json','lic4.json'):yield r
    for k in ('Yearbook','Eruu-planning','Eruu-archive','Anas-licences','Anas-reports'):
        p=ROOT/('Vugg-'+k+'.csv')
        yield dict(file=p.name,path='../../'+p.name,bytes=p.stat().st_size,sha256=sha(p.read_bytes()),
            accessed='',note='Related register',source=p.name)

NAMES='catalogue editions sheets facilities khajuu vertices raman fluids growth sources'.split()
def datasets():
    import khajuu,saganoseki as s
    from kalba import stringify
    cat=catalogue()
    changes,sheets=editions(cat)
    return {k:stringify(rows)for k,rows in dict(catalogue=cat,editions=changes,sheets=sheets,facilities=facilities(cat),
        khajuu=khajuu.claims(),vertices=khajuu.vertices(),raman=s.raman(),fluids=s.fluids(),growth=s.growth(),
        sources=sources()).items()}
def compact(d):
    return {k:[{c:x for c,x in r.items()if x and not c.endswith('sha256')and
        not (k in ('catalogue','editions')and c in ('source','file','publisher'))}for r in rows]
        for k,rows in d.items()if k!='sources'}
def build(table):
    d=datasets()
    assert list(d)==NAMES
    for k,v in d.items():table('Vugg-Naito-'+k+'.csv',v)
    return compact(d)
