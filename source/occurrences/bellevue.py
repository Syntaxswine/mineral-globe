"""BV-1 and South African farm portion evidence. Run from source/occurrences.
Default verifies the published tables offline. --sources reconstructs from originals.
Only --sources --write refreshes the tables. See Vugg-Bellevue.md for dependencies.
"""
import csv, io, json, re, sys, math
from pathlib import Path
from collections import Counter, defaultdict
from disc import root, sha, ref

cache=Path('atlas36/bv44')
thesis=Path('atlas36/face43/thesis.pdf')
url=next(r['url']for r in ref('Faces-sources')if r['file']=='thesis.pdf')
directory={x['code']:x for x in ref('Veld-directory')}
old={x['code']:x for x in ref('ReefMap-portions')}
parents=[x for x in ref('Veld-land') if x['series']=='D1' and x['state']=='geometry checked']
lith=dict(a='Olivine ferrodiorite',b='Quartz anorthosite',c='Anorthosite',d='Leucogabbronorite')
depths='83.69 83.81 105.23 106.90 306.10 352.60 417.90 893.90 910.10 1046.50 1413.80 1454.35'.split()
clean=lambda s: ' '.join(s.split())
compact=lambda s: ''.join(s.split())
pack=lambda t: json.dumps(t,ensure_ascii=False,separators=(',',':'))
def put(t,raw):
    p=root/('Vugg-Bellevue'+t)
    if '--write' in sys.argv:p.write_bytes(raw)
    assert p.read_bytes()==raw,p

def table(k,rows):
    f=io.StringIO()
    w=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
    put('-'+k+'.csv',f.getvalue().encode())

def read(k):return ref('Bellevue-'+k)
def hashes():
    return {p.name:sha(p.read_bytes())for p in sorted(root.glob('Vugg-Bellevue*')) if p.suffix in ('.csv','.json')}

def tail(r):return re.sub(r'^[^0-9]+?\s+\d+\s*','',r['listed'])
def trial(r):
    return [r['key'][4:20]+n.zfill(5)for n in re.findall(r'\d+',tail(r))if 0<int(n)<100000]
def suffix(r,region):
    t=tail(r).removeprefix(region+' ')
    if re.fullmatch(r'(?:REM?|REMAINDER) (?:OF )?[1-9]\d{0,4}',t):return 'Remainder'
    if re.fullmatch(r'(?:OF )?PTN [1-9]\d{0,4}',t):return 'Portion'
    if re.fullmatch(r'[1-9]\d{0,4}',t):return 'Number'
    if re.fullmatch(r'[1-9]\d{0,4} & [1-9]\d{0,4}',t):return 'Pair'
    return 'Unparsed'

def failure(r):
    if r['previous']:return 'Already mapped'
    if r['scope']!='MINE OPENCAST':return 'Outside opencast scope'
    if r['syntax']=='Unparsed':return 'Check land wording'
    if int(r['codes'])!=1:return 'Multiple directory codes'
    if int(r['matches'])!=1:return 'Multiple survey results' if int(r['matches']) else 'No survey return'
    if r['workflow']!='C':return 'Workflow review'
    if r['syntax']=='Remainder' and not r['tag'].startswith('RE/'):return 'Check remainder'
    if not int(r['same']):return 'Check parcel fields'
    if not r['inside_pct'] or float(r['inside_pct'])<99.9 or not int(r['coverage']):return 'Parent or border review'
    if not int(r['simple']) or float(r['km2'])>40:return 'Complex or broad'
    if not float(r['ha']):return 'No individual overlap of 1 ha'
    if int(r['overlaps_old']):return 'Prior parcel marker'
    if int(r['sequence'])>1:return 'Repeated within code'
    return ''

def land():
    import veld,pyogrio,pyproj,shapely as sh
    from urllib.parse import parse_qs,urlsplit
    tr=pyproj.Transformer.from_crs(4326,6933,always_xy=True)
    project=lambda g:sh.transform(g,tr.transform,interleaved=False)
    _,fids,gs,_=pyogrio.raw.read('tmp/footprints.shp',return_fids=True,bbox=tr.transform_bounds(16,-35,33,-22))
    shapes=sh.from_wkb(gs)
    valid=sh.is_valid(shapes)
    shapes=shapes[valid];fids=fids[valid];tree=sh.STRtree(shapes)
    nation,provs=veld.geo()
    sh.prepare(nation)
    farms=veld.parceldata()
    index={str(t['OBJECTID']):t for vs in veld.identifiers().values()for t in vs}
    leads=defaultdict(set)
    for r in parents:
        for k in trial(r):leads[k].add(r['code'])
    keys=sorted(leads)
    assert len(keys)==832
    def load(name):
        source=cache/(name+'.json')
        item=json.loads(source.read_bytes())
        assert not item.get('exceededTransferLimit')
        info,_,geo,fields=pyogrio.raw.read(source)
        assert info['crs']=='EPSG:4326' and len(geo)==len(item['features'])
        lookup=dict(zip(fields[0],sh.from_wkb(geo)))
        for n,f in enumerate(item['features'],1):
            a=f['attributes']
            yield n,a,lookup.pop(a['OBJECTID'])
        assert not lookup
    x0=round(28+45/60+20.327/3600,8);y0=-round(23+55/60+34.669/3600,8)
    local=pyproj.Transformer.from_crs(4326,32735,always_xy=True)
    collar=sh.Point(x0,y0)
    context=[]
    for name,oid in [('bvland',83817),('bvpart',497718)]:
        (_,t,g),=list(load(name))
        assert t['OBJECTID']==oid and t['FARMNAME_EXTENDED']=='BELLEVUE 808 LR' and g.contains(collar)
        assert provs['Limpopo'].contains(collar)
        distance=sh.transform(g.boundary,local.transform,interleaved=False).distance(sh.Point(*local.transform(x0,y0)))
        context.append(dict(file=name+'.json',oid=oid,key=t['PRCL_KEY'],tag=t.get('TAG_VALUE',''),farm=t['FARMNAME_EXTENDED'],
                            lon=x0,lat=y0,datum='WGS84 trial',edge_m=round(distance,1)))
    table('collar',context)
    returned=[];options=defaultdict(list)
    for j in range(0,len(keys),47):
        name=f'q{j:03d}'
        query=parse_qs(urlsplit((cache/(name+'.json.url')).read_text()).query)
        requested=keys[j:j+47]
        assert query['where']==["ID IN ("+','.join("'"+k+"'" for k in requested)+")"]
        for n,t,g in load(name):
            k=t['ID']
            assert k in requested and t['PRCL_TYPE']=='FP' and t['PRCL_KEY'][4:25]==k
            assert k==t['MAJ_CODE']+f"{t['PARCEL_NO']:08}{t['PORTION']:05}"
            record=dict(id=k,oid=t['OBJECTID'],parcel=t['PRCL_KEY'],workflow=t['WSTATUS'],legal=t['LSTATUS'],
                        tag=t['TAG_VALUE'],farm=t['FARMNAME'],region=t['MAJ_REGION'],province=t['PROVINCE'],
                        file=name+'.json',ordinal=n)
            returned.append(record);options[k].append((record,g,t))
    table('returns',returned)
    existing={r['parcel_key'][4:25] for r in old.values()if r['site']}
    assert len(existing)==32
    out=[];hits=[];times=Counter();maps={}
    for r in parents:
        code=r['code'];a=directory[code];p=index[r['oid']];parent=farms[int(r['oid'])]
        assert p['PRCL_KEY']==r['key']
        for pos,k in enumerate(trial(r),1):
            ident=f"{code}-{r['part']}-{pos}"
            times[code,k]+=1
            row=dict(key=ident,code=code,row=a['row'],part=r['part'],listed=r['listed'],name=a['name'],commodity=a['commodity'],
                     scope=a['kind'],parent=r['oid'],parent_key=r['key'],syntax=suffix(r,p['MAJ_REGION']),id=k,
                     codes=len(leads[k]),sequence=times[code,k],matches=len(options[k]),previous=old.get(code,{}).get('site','')or a['site'],
                     overlaps_old=int(k in existing),oid='',workflow='',tag='',same='',simple='',inside_pct='',coverage='',km2='',ha='')
            if len(options[k])==1:
                ret,g,t=options[k][0]
                row.update(oid=ret['oid'],workflow=ret['workflow'],tag=ret['tag'],
                           same=int(all(t[v]==p[v] for v in ['PROVINCE','FARMNAME','MAJ_REGION','MAJ_CODE','PARCEL_NO'])))
                if g.is_valid and g.area>0:
                    geo=project(g)
                    row.update(simple=int(g.geom_type=='Polygon'and not g.interiors),
                               inside_pct=round(geo.intersection(project(parent)).area*100/geo.area,6),
                               coverage=int(nation.covers(g)),km2=round(geo.area/1e6,7))
                    spans=[]
                    for j in sorted(tree.query(geo,predicate='intersects')):
                        part=geo.intersection(shapes[j])
                        if part.area>=10000:
                            hits.append(dict(key=ident,footprint='TW-'+str(int(fids[j])+1),ha=round(part.area/10000,5)))
                            spans.append(part)
                    row['ha']=round(sh.union_all(spans).area/10000,5)
            hold=failure(row)
            row.update(hold=hold,site='',lon='',lat='')
            if not hold:
                pt=g.representative_point()
                assert parent.covers(pt) and g.contains(pt)
                row.update(site='BVP-'+ident,lon=pt.x,lat=pt.y)
                # Independent display geometry. No area measurement uses the simplified traces.
                zone=32700+int((pt.x+180)//6)+1
                local=pyproj.Transformer.from_crs(6933,zone,always_xy=True)
                loc=lambda z:sh.transform(z,local.transform,interleaved=False)
                def rings(a):
                    for b in sh.get_parts(a.simplify(4)):
                        if b.geom_type=='Polygon':
                            for ring in (b.exterior,*b.interiors):
                                yield [[round(x,1),round(y,1)] for x,y in ring.coords]
                area=loc(geo)
                maps[ident]=dict(zone=zone,outline=list(rings(area)),cover=list(rings(loc(sh.union_all(spans)))),
                                 point=[round(n,1)for n in loc(project(pt)).coords[0]],
                                 pin_inside=int(sh.union_all(spans).covers(project(pt))))
            out.append(row)
            if code=='11879' and row['site']:
                if pos==1:first=g
                else:
                    print('Boundary gap in degrees',first.distance(g))
                    assert first.touches(g) and first.intersection(g).length>0
    put('-outlines.json',(pack(maps)+'\n').encode())
    table('tests',out)
    table('intersections',hits)
    print(len(out),len(hits),Counter(r['hold']for r in out),Counter(r['syntax']for r in out if r['site']))

def grid(page):
    # Cluster vertical cell edges into bands. Solid headers can add extra rules.
    from collections import defaultdict
    bands=defaultdict(list)
    for shape in page.get_drawings():
        r=shape['rect']
        if r.width<1 and r.height>5:
            bands[round(r.y0,1)].append(r)
    words=page.get_text('words')
    for top,group in sorted(bands.items()):
        edges=sorted(set(round(x.x0,1)for x in group))
        bottom=round(max(r.y1 for r in group),1)
        cells=[]
        for left,right in zip(edges,edges[1:]):
            cells.append(' '.join(w[4] for w in words
                         if left<=(w[0]+w[2])/2<right and top-0.25<=(w[1]+w[3])/2<bottom+0.25))
        yield top,bottom,cells

def rank(t,w):
    if not w:return 'No numeric match'
    v=float(t['tm']);x=float(w['tm'])
    if v==x:return 'Same Tm'
    if t['panel']=='d' and math.copysign(math.floor(abs(x)+0.5),x)==v:return 'Rounding compatible'
    return 'Tm conflict'

def core():
    import fitz
    pdf=fitz.open(thesis)
    def text(i):return clean(pdf[i-1].get_text())
    assert '23°55’34.669” S' in text(26) and '28°45’20.327” E' in text(26)
    assert all(k in text(34) for k in depths)
    assert 'Linkam 6500' in text(104) and 'LabRAM HR' in text(35)
    assert 'quartz as the host mineral' in text(88)
    def rows(i):
        for n,(a,b,v)in enumerate(grid(pdf[i-1]),1):
            yield dict(pdf=i,band=n,top=a,bottom=b),v
    records=[];water=[];gas=[]
    fields='tm phase th salt th_calc ph_bar density slope basis pressure_bar trap_c trap_bar'.split()
    for i in (185,186,187):
        for loc,v in rows(i):
            if i==187 and loc['top']>=300:break  # 3.1.2 switches to Stoffberg on this page.
            if v[0].startswith('-'):
                assert v[1]=='ice'and v[8]=='pressure estimate'and v[9]==v[11]=='3000'
                water.append(dict(key='W'+str(len(water)+1),**loc,**dict(zip(fields,v,strict=True))))
    lookup={(float(w['th']),float(w['salt'])):w for w in water}
    assert len(lookup)==len(water)==71
    panels=iter('abcd')
    names='label first tm co2 clath th th_co2 td system density salt'.split()
    for i in range(190,198):
        for loc,v in rows(i):
            if v[0].startswith('Sample'):
                panel=next(panels)
                assert v[4].replace(' ','')==('ThH2O' if panel=='d'else 'TmCLATH')
                continue
            assert v[0].startswith('BV')
            if panel=='d':v[4],v[5]=v[5],v[4]
            if panel!='b':v.insert(7,'')
            depth='910.10' if panel=='d' else re.match(r'BV[_-](\d+\.\d+)',v[0])[1]
            caveat={'106.90':'Appendix 1.1 and Fig. 4.1.2 use 106.20. Do not merge.',
                    '417.70':'Unlisted depth. Check 417.90 separately.',
                    '910.10':'Tentative reading of 910_(10). The sample list uses 910.10.'}.get(depth,'')
            t=dict(key='T'+str(len(records)+1),panel=panel,rock=lith[panel],depth=depth,note=caveat,**loc,
                   **dict(zip(names,v,strict=True)))
            w=lookup.get((float(t['th']),float(t['salt'])))if t['salt']else None
            t.update(sheet=w['key']if w else '',check=rank(t,w)if w else 'No salinity')
            if w:
                assert 'reading'not in w
                w.update(reading=t['key'],check=t['check'])
            records.append(t)
    for w in water:
        if 'reading'not in w:w.update(reading='',check='No numeric match')
    for i in range(162,182):
        for loc,v in rows(i):
            if v[0]=='No':continue
            if not v[0]:
                assert not any(v[:12]) and not v[13]  # carried comments
                continue
            n=compact(v[0])
            assert n.isdigit() and len(v)==14
            match=re.match(r'BV[-_ ]*(\d+)[.,_](\d+)',v[1])
            depth='.'.join(match.groups())
            values=[compact(x)for x in v[4:12]]
            state='Numeric'
            if values[-1]=='#DIV/0!':
                assert values[-3:-1]==['######','####']
                state='Undefined'
            else:
                total=sum(float(x)for x in values[-3:])
                if abs(total-1)>0.0001:state='Check sum'
            fields='peak_ch4 peak_n2 co2_1286 co2_1388 printed_sum x_ch4 x_n2 x_co2'.split()
            gas.append(dict(key='G'+str(len(gas)+1),**loc,number=n,depth=depth,label=v[1],type=v[2],fia=v[3],
                            **dict(zip(fields,values,strict=True)),state=state,solids=v[13]))
    table('thermal',records);table('sheet',water);table('gas',gas)
    # Local relative order only. A textural observation cannot assign a named fluid to a mineral generation.
    evidence=[
        ('83.69',64,'4.1.1d','Rutile with enclosed quartz','Quartz','Rutile','Enclosure permits local relative order.'),
        ('83.81',65,'4.1.2b','Amphibole encloses plagioclase, apatite and quartz','Quartz','Amphibole','The enclosed phases have no mutual order here.'),
        ('83.81',158,'1.1','Clinopyroxene inclusions in olivine','Clinopyroxene','Olivine','Relative order from enclosure only.'),
        ('106.20',65,'4.1.2a','Biotite encloses plagioclase laths','Plagioclase','Biotite','Keep separate from 106.90.'),
        ('106.20',65,'4.1.2c','Pyroxene encloses plagioclase laths','Plagioclase','Clinopyroxene','Keep separate from 106.90.'),
        ('352.60',64,'4.1.1b','Altered plagioclase with interstitial quartz','','','Association alone cannot date alteration against quartz.'),
        ('417.90',159,'1.1','Altered and fresh feldspar occur together','','','The alteration agent is unknown.'),
        ('893.90',159,'1.1','Amphibole encloses plagioclase and pyroxene','Plagioclase','Amphibole','Local enclosure. No assignment of a particular liquid.'),
        ('1413.80',160,'1.1','Clay minerals replace plagioclase','Plagioclase','Clay minerals','Replacement fluid unassigned.')]
    table('growth',[dict(key='E'+str(j),depth=k,pdf=i,locator=fig,texture=obs,earlier=a,later=b,limit=note)
                    for j,(k,i,fig,obs,a,b,note) in enumerate(evidence,1)])
    table('pages',[dict(pdf=i,text_sha256=sha(text(i).encode()),url=url+'#page='+str(i))
                   for i in [1,2,26,34,35,64,65,88,104,105,107,108,109,111,112,128,158,159,160,
                             *range(162,182),*range(185,188),*range(190,198)]])
    assert len(records)==120 and len(gas)==223
    print(Counter(t['state']for t in gas),Counter(t['check']for t in records))


def sources():
    rows=[]
    for path in [thesis,cache/'bvland.json',cache/'bvpart.json',cache/'sg.html',*sorted(cache.glob('q???.json'))]:
        data=path.read_bytes()
        rows.append(dict(file=path.name,url=Path(str(path)+'.url').read_text().strip(),bytes=len(data),sha256=sha(data)))
    assert rows[0]['sha256']==next(t['sha256']for t in ref('Faces-sources') if t['file']=='thesis.pdf')
    assert rows[0]['url']==url and len(rows)==22
    for v in [next(v for v in ref('Veld-sources')if v['file']=='dmpr.xlsx'),*ref('footprint-sources')]:
        path=Path('veld48/dmpr.xlsx') if v['file']=='dmpr.xlsx' else Path(v['file'])
        assert sha(path.read_bytes())==v['sha256']
        rows.append({k:v[k]for k in rows[0]})
    table('sources',rows)

def build(original=False):
    if original:
        sources()
        land()
        core()
    data={k:read(k)for k in 'sources tests intersections returns collar growth sheet thermal gas'.split()}
    tests=data['tests']
    expected=[(r['code'],r['part'],k)for r in parents for k in trial(r)]
    assert expected==[(t['code'],t['part'],t['id'])for t in tests]
    assert (len(tests),len(set(t[0]for t in expected)),len(set(t[2]for t in expected)))==(876,514,832)
    cnt=Counter(t['id']for t in data['returns'])
    assert sum(cnt.values())==759 and len(cnt)==732
    mapped=[t for t in tests if t['site']]
    assert len(mapped)==len({t['id']for t in mapped})==44 and len({t['code']for t in mapped})==34
    assert len({t['code']for t in mapped if t['code'] in old})==4
    data['maps']=json.loads((root/'Vugg-Bellevue-outlines.json').read_bytes())
    assert set(data['maps'])=={t['key']for t in mapped}
    hits=defaultdict(list)
    for r in data['intersections']:
        assert float(r['ha'])>=1
        hits[r['key']].append(float(r['ha']))
    assert len(data['intersections'])==288
    for t in tests:
        assert t['hold']==failure(t)and bool(t['site'])==bool(t['lon'])==bool(t['lat'])==bool(not t['hold'])
        assert cnt[t['id']]==int(t['matches'])
        if t['ha']:
            assert max(hits[t['key']],default=0)-0.00001<=float(t['ha'])<=sum(hits[t['key']])+0.001
        a=directory[t['code']]
        assert (t['name'],t['row'],t['commodity'])==(a['name'],a['row'],a['commodity'])
        t.update(farms=a['farms'],district=a['district_province'],prior=old.get(t['code'],{}).get('hold',''))
    data['country']=next(t for t in ref('country-coverage')if t['code']=='ZA')
    data['directory']=directory['11879']['url']
    data['thermal_summary']=[]
    for k,mean,page in [('a','9.23',107),('b','6.01',109),('c','9.12',109),('d','6.2',112)]:
        sal=[float(t['salt'])for t in data['thermal']if t['panel']==k and t['salt']]
        value=sum(sal)/len(sal)
        assert round(value,len(mean.split('.')[1]))==float(mean)
        data['thermal_summary'].append(dict(key=k,name=lith[k],n=len(sal),mean=round(value,5),low=min(sal),high=max(sal),reported=mean,pdf=page))
    assert len(data['thermal'])==120 and len(data['sheet'])==71
    assert Counter(t['check']for t in data['thermal'])=={'Same Tm':57,'No salinity':50,'Tm conflict':6,'Rounding compatible':7}
    for w in data['sheet']:
        group=[t for t in data['thermal']if t['th']and t['salt']and (float(t['th']),float(t['salt']))==(float(w['th']),float(w['salt']))]
        if w['reading']:
            t,=group
            assert w['key']==t['sheet']and t['key']==w['reading']and rank(t,w)==w['check']==t['check']
        else:assert not group and w['key']=='W16'
    assert {t['number']for t in data['gas']}==set(map(str,range(1,127)))
    assert Counter(t['state']for t in data['gas'])=={'Numeric':60,'Check sum':2,'Undefined':161}
    data['depths']=depths
    put('.json',(pack(data)+'\n').encode())
    print('Bellevue tables, 44 portion markers and four salinity means checked')

def poppler():
    """Independent extraction engine, fixed column cuts, same row bounds."""
    from xml.etree import ElementTree as et
    import subprocess
    xml=subprocess.check_output(['pdftotext','-q','-f','162','-l','197','-bbox','-enc','UTF-8',str(thesis),'-'])
    pages=dict(enumerate(et.fromstring(xml).findall('.//{*}page'),162))
    counts=Counter()
    fields='label first tm co2 clath th th_co2 system density salt'.split()
    for t in read('thermal')+read('sheet')+read('gas'):
        key=t['key'];panel=t.get('panel',key[0])
        cuts={'a':[72,305,355,405,453,501,549,597,668,716,764],
              'b':[72,289,332,368,403,446,487,527,554,656,713,770],
              'c':[72,298,346,394,442,490,538,586,657,705,753],
              'd':[72,317,367,390,431,469,519,557,638,677,716],
              'G':[72,94,217,298,343,383,418,458,498,547,582,611,646,722,769],
              'W':[72,117,156,187,239,301,363,410,461,586,621,723,770]}[panel]
        names=fields.copy()
        if panel=='d':names[4],names[5]=names[5],names[4]
        if panel=='b':names.insert(7,'td')
        if panel=='G':names='number label type fia peak_ch4 peak_n2 co2_1286 co2_1388 printed_sum x_ch4 x_n2 x_co2 skip solids'.split()
        if panel=='W':names='tm phase th salt th_calc ph_bar density slope basis pressure_bar trap_c trap_bar'.split()
        cells=defaultdict(list)
        for w in pages[int(t['pdf'])]:
            if not w.tag.endswith('word'):continue
            x,y=[(float(w.attrib[k+'Min'])+float(w.attrib[k+'Max']))/2 for k in 'xy']
            if float(t['top'])<=y<float(t['bottom']):
                for name,l,r in zip(names,cuts,cuts[1:]):
                    if l<=x<r:cells[name].append((round(y),x,w.text))
        for name in names:
            if name=='skip':continue
            actual=compact(''.join(w for y,x,w in sorted(cells[name])))
            assert actual==compact(t[name]),(key,name,actual,t[name])
            counts[key[0]]+=1
    assert counts=={'G':2899,'T':1243,'W':852}
    print('Poppler table cells',counts)

def verify(data,records,manifest,original):
    build(original)
    assert hashes()==manifest['bellevue_audits']

if __name__=='__main__':
    assert '--write' not in sys.argv or '--sources'in sys.argv
    build('--sources'in sys.argv)
    if '--poppler'in sys.argv:poppler()
