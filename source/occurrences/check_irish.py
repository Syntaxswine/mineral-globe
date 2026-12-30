"""Replay Ireland and the Bukuka water comparison. --sources also reads the
pinned GSI services and original studies. --write regenerates these extracts.
"""
from pathlib import Path
from collections import Counter,defaultdict
from decimal import Decimal as Dec
import json,sys,csv,io,math,re
from irish_apm import ROOT,D,digest,link,text
PREFIX='Vugg-Irish'
URL={'convery':'https://theses.gla.ac.uk/7900/1/2017ConveryMRes.pdf',
     'kroll':'https://theses.gla.ac.uk/5747/1/2014Davidheiser-KrollPhD.pdf',
     'bukwater':'https://journals.vsu.ru/geology/article/download/10705/10162/',
     'ice':'https://fluid-inclusions.univ-lille.fr/co/004_ice_melting_H2O-NaCl_inclusion.html'}
def write(name,b):
    p=ROOT/name
    if '--write'in sys.argv:p.write_bytes(b)
    assert p.read_bytes()==b,name
def table(name,rows):
    out=io.StringIO(newline='')
    w=csv.DictWriter(out,fieldnames=list(rows[0]),lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
    write(name,out.getvalue().encode('utf-8-sig'))
def sheet(name,a):table(PREFIX+'-'+name+'.csv',a)
def read(name):
    with (ROOT/name).open(encoding='utf-8-sig',newline='')as f:return list(csv.DictReader(f))
def rows(name):return read(PREFIX+'-'+name+'.csv')
def address(src,n):
    return dict(pdf=n,url=URL[src]+'#page='+str(n))
def binary_salt(theta):
    assert 0<=theta<=Dec('21.2')
    return Dec('1.78')*theta-Dec('0.0442')*theta**2+Dec('0.0005572')*theta**3

def check_ice(r):
    # Comparator is the expression as displayed by Lille, not an attribution
    # of that expression to Convery. Signs printed on the page are immutable.
    n=Dec(r['ice_C'])
    flag=[]
    if n>0:flag.append('Positive final ice')
    if r['Te_C']!='N/A'and Dec(r['Te_C'])>0:flag.append('Positive Te')
    if r['Te_error']not in ('','N/A')and Dec(r['Te_error'])<0:flag.append('Negative margin')
    theta=-n
    calc=''
    delta=''
    if 0<=theta<=Dec('21.2'):
        c=binary_salt(theta)
        calc=f'{c:.3f}'
        delta=f"{Dec(r['salt'])-c:.3f}"
    alt=''
    if r['Th_C']=='N/A':
        alt=f"{Dec('0.5535')*Dec(r['freeze_C'])+Dec('22.2'):.5f}"
        flag.append('No Th · conditional freezing calculation')
    return dict(screen=' / '.join(flag),pure_NaCl=calc,printed_minus_model=delta,ice_from_freeze=alt)

# PDF page coordinates are points from the top left. Preserve each series,
# including superposed vectors. Group only the strokes of a single marker.
AXES={121:(165.72,242.28,307.44,152.40,250),
      123:(167.40,433.32,263.04,216.96,180),
      126:(173.64,224.52,293.28,126.00,250)}

def extract_charts(book,ref):
    def centre(o):
        return (round((o['x0']+o['x1'])/2,4),round((o['top']+o['bottom'])/2,4))
    def colour(o):return ''.join('%02x'%round(v*255)for v in o['non_stroking_color'])
    out=[]
    for n,(x0,y0,w,h,top)in AXES.items():
        p=book.pages[n-1]
        page=ref('convery',n)
        words=p.extract_words()
        assert any(abs(o['x0']-x0)<.001 and abs(o['height']-h)<.001 for o in p.lines)
        assert any(abs(o['top']-y0)<.001 and abs(o['width']-w)<.001 for o in p.lines)
        assert all(any(t['text']==str(v)and abs(centre(t)[0]-x)<2 and abs(centre(t)[1]-y)<2 for t in words)
                   for v,x,y in [(0,x0,y0+12),(25,x0+w,y0+12),(top,x0-16,y0-h)])
        marks=defaultdict(list)
        def group(seq,size,kind):
            assert len(seq)%size==0
            for j in range(0,len(seq),size):
                g=seq[j:j+size]
                k=colour(g[0])
                assert all(colour(a)==k and math.dist(centre(a),centre(g[0]))<.18 for a in g)
                marks[k].append((*centre(g[0]),kind,size))
        group(p.curves,2,'curve')
        if n==121:group(p.lines[14:],6,'line')
        if n==123:
            group([o for o in p.rects if o['width']<10],2,'rectangle')
            for k,size in [('71588f',4),('4198af',6),('93a9cf',4)]:
                group([o for o in p.lines[18:]if colour(o)==k],size,'line')
        assert sum(size for series in marks.values()for x,y,kind,size in series)==len(p.curves)+{121:24,123:142,126:0}[n]
        for k,series in marks.items():
            [(lx,ly,_,_)]=[m for m in series if m[0]>x0+w]
            label=' '.join(t['text']for t in words if centre(t)[0]>lx and abs(centre(t)[1]-ly)<2)
            assert label.startswith('N0'),(n,k,lx,ly,label)
            for i,(x,y,kind,num) in enumerate((m for m in series if m[0]<=x0+w),1):
                assert x0<=x<=x0+w and y0-h<=y<=y0
                out.append(dict(**page,series=label,legend_y_pt=ly,colour=k,primitive=kind,
                    strokes=num,ordinal=i,x_pt=x,y_pt=y))
    return out

def chart_pairs(symbols,inc):
    # Blind to the legend, host, row order and transect. Do not count a
    # repeated series as a second determination or fill empty host cells.
    out=[]
    for t in symbols:
        n=int(t['pdf'])
        x0,y0,w,h,top=AXES[n]
        a=(float(t['x_pt'])-x0)*25/w
        b=(y0-float(t['y_pt']))*top/h
        options=[r for r in inc if r['Th_C']!='N/A' and abs(float(r['salt'])-a)<=.05 and abs(float(r['Th_C'])-b)<=.5]
        assert len(options)==1,(t,options)
        r=options[0]
        out.append(dict(**t,id=r['id'],plotted_salt=f'{a:.4f}',plotted_Th_C=f'{b:.4f}',
            delta_salt=f"{a-float(r['salt']):.4f}",delta_Th_C=f"{b-float(r['Th_C']):.4f}"))
    assert Counter(int(r['pdf'])for r in out)=={121:37,123:63,126:12}
    ids=Counter(int(r['id'])for r in out)
    assert sorted(k for k,v in ids.items()if v>1)==list(range(18,25))
    assert [int(r['id'])for r in inc if r['Th_C']!='N/A' and int(r['id'])not in ids]==[16,17,*range(35,43)]
    for t in out:
        r=inc[int(t['id'])-1]
        if t['series']=='N02230 -882.4':assert r['sample']=='N02230-6'
        else:assert t['series'].split()[0]==r['sample']
        if not r['host']:assert int(t['pdf'])==121
    return out

def original():
    import pdfplumber as pl,pypdfium2 as pdf
    from lxml import html
    files=[]
    for k,url in URL.items():
        path=D/(k+('.html'if k=='ice'else '.pdf'))
        files.append(dict(file=path.name,sha256=digest(path.read_bytes()),size=path.stat().st_size,url=url))
    sheet('papers',files)
    ice=text(html.fromstring((D/'ice.html').read_text(encoding='utf8')).text_content())
    assert '0.0005572' in ice and '0.0442' in ice and '1.78' in ice
    def passage(src,n):
        with pdf.PdfDocument(str(D/(src+'.pdf')))as book:
            return text(book[n-1].get_textpage().get_text_range().replace('\ufffe',''))
    def ref(src,n):
        return dict(**address(src,n),page_text_sha256=digest(passage(src,n).encode()))
    with pl.open(D/'convery.pdf')as f:
        samples={}
        for n in [180,181,182]:
            for i,row in enumerate(f.pages[n-1].extract_table(),1):
                if row[3] and row[3].startswith('N0'):
                    hole,low,high,s,description=row
                    assert s not in samples
                    samples[s]=[n,i,low,high]
        summaries=[]
        for n in [122,125,126]:
            page=ref('convery',n)
            for i,a in enumerate(f.pages[n-1].extract_table()[1:],1):
                if n==126:a.insert(3,'')
                sid,host,th,err,salt,av,temp=a
                summaries.append(dict(sample=text(sid),host=text(host),range_C=th,margin=err,
                    range_salt=text(salt),mean_C=av,mean_salt=temp,row=i,**page))
        sheet('summaries',summaries)
        raw=[]
        for n in [243,244,245]:
            page=ref('convery',n)
            grid=f.pages[n-1].find_table()
            for i,v in enumerate(grid.extract(),1):
                if not v[2] or (n==243 and i==1):continue
                if v[0]:sample=v[0].replace(' ','')
                if v[1]:mineral=text(v[1])
                if n==245 and i in (5,12):mineral=''
                flag=''
                if n==244 and i<=6:flag='Saddle dolomite continued from p. 228'
                if sample=='N01579-2':flag='Host and sample conflict · see review'
                if sample=='N01001-4':flag='Host blank · sample conflict with summary'
                if sample=='N01056-1':flag='Host blank · calcite in summary'
                if sample=='N01093-2':flag='Printed before C heading · see p. 104'
                if sample=='N02230-7' and mineral=='Quartz':flag='Merged sample cell · quartz subrow'
                loc,seq,low,high=samples[sample]
                r=dict(id=len(raw)+1,sample=sample,host=mineral,block=flag,
                    **dict(zip(['Th_C','Th_error','salt','freeze_C','Te_C','Te_error','ice_C'],[text(t)for t in v[2:]],strict=True)))
                raw.append(dict(**r,**check_ice(r),from_m=low,to_m=high,register_pdf=loc,register_row=seq,
                    grid_row=i,row_top_pt=round(grid.rows[i-1].bbox[1],2),**page))
        sheet('inclusions',raw)
        sheet('plots',chart_pairs(extract_charts(f,ref),raw))
    with pl.open(D/'kroll.pdf')as f:
        page=ref('kroll',107)
        a=f.pages[106].extract_words()
        names=['Navan','Lisheen','Galmoy','Tynagh','Silvermines']
        groups=[(w['top'],w['text'])for w in a if w['text']in names and w['x0']<160]
        assert [v for _,v in groups]==names
        gas=[]
        for w in a:
            if not w['text'].startswith('IRHe-'):continue
            y=w['top']
            mine=max((h,g) for h,g in groups if h<y)[1]
            vals=[]
            left=[110,163,193,220,329,369,415,468,495,526,551]
            for lo,hi in zip(left,left[1:]):
                vals.append(' '.join(t['text']for t in a if lo<=t['x0']<hi and abs(t['top']-y)<1.2))
            assert all(vals[4:])and vals[1] in ('gal','mar')
            r=dict(zip(['sample','host','collection','location','solid_delta34S','He4_1e_minus6_cc_per_g','R_Ra','sigma','He4_Ne20','Ne20_as_printed'],vals,strict=True))
            gas.append(dict(deposit=mine,**r,recrush='yes'if vals[0].endswith('*')else'no',
                row_top_pt=round(y,2),**page))
        sheet('helium',gas)
    with pl.open(D/'bukwater.pdf')as f:
        page=ref('bukwater',3)
        a=f.pages[2].extract_table()
        names=['AG','BL','BK','BG','SP','DD']
        assert [s.split()[-1]for s in a[1][1:]]==['['+n+']'for n in names]
        out=[]
        for col,k in enumerate(names,1):
            for i,(key,r)in enumerate(zip('pH Eh HCO3 SO4 Cl F Ca Mg Na K Si P_total ion_sum'.split(),a[2:],strict=True),1):
                out.append(dict(code=k,field=key,unit='pH'if i==1 else'mV'if i==2 else'mg/L',range=r[col],
                    data_row=i,data_column=col,**page))
        sheet('waters',out)
    claims=[]
    def add(src,n,loc,match,obs,limit):
        t=passage(src,n)
        for s in match.split('|'):assert s in t,(n,s)
        claims.append(dict(study=src,locator=loc,observation=obs,limit=limit,**ref(src,n)))
    def nav(n,loc,match,obs,limit):add('convery',n,loc,match,obs,limit)
    nav(64,'p. 48 · method','200 μm|Nikon','Polished wafers and a microscope with inclusion stage.','Heating and freezing, no dissolved-element assay.')
    nav(65,'p. 49 · eutectic behaviour','CaCl2|KCl','Other chlorides can affect melting.','Pure NaCl is only a comparison model.')
    nav(66,'p. 50 · estimate and totals','0.5535|22.2|115|18 were','The text counts 133 inclusions including 18 monophase.','Only 132 rows on pp. 228–230. No omitted row manufactured.')
    nav(118,'p. 102 · monophase','monophase|indirectly constrained','Freezing can supply an indirect estimate of ice melting.','No cell-level observation flag.')
    nav(120,'p. 104 · C transect','N01001-4|N01093-2|N01056-1','Places three samples on transect C.','Table 6.5 labels the first sample differently.')
    nav(121,'p. 105 · Fig. 6.12','Transect calcites|N01001-4|N01056-1','The calcite plot includes both series left blank in the host column.','Indirect host support only. The chart has no wafer or growth-stage key.')
    nav(122,'p. 106 · A1 vein contact','N02230-7|wall-rock contact|late-stage calcite','The author locates saddle dolomite at the contact and groups late calcite results from two samples.','Individual calcite inclusions lack a generation key.')
    nav(123,'p. 107 · Fig. 6.15','N02230 - 882.4|N02230-6|N02230-7|106.5-126.5','Two plotted series repeat seven temperature and salinity pairs.','The extra depth label does not identify a new population. The saddle dolomite range differs from Table 6.6.')
    nav(126,'p. 110 · Fig. 6.18','6.18|N01579-2|calcite fluid inclusions|Dolomite','All five red markers match N01579-2. The figure caption names calcite.','Table 6.7 on the same page labels that sample dolomite.')
    nav(127,'p. 111 · interpretation','N01579-2|77.5-117|19.1-20.4','The interpretation agrees with the plot and appendix on the sample suffix and temperature range.','This strengthens the suffix only. The two tables disagree on the mineral.')
    nav(125,'p. 109 · A2 narrative','N01579-3|77.5-114','Narrative uses suffix 3 and upper Th of 114.','Both tables use suffix 2 and 117. Hosts disagree.')
    nav(195,'p. 179 · Fig. B6','Euhedral marcasite|pore space','Marcasite occupies space in chalcopyrite in N02230-5.','No specific inclusion assigned to marcasite.')
    nav(196,'p. 180 · N02230-6','cuts minor sph-gal veinlets','Calcite and saddle dolomite cut earlier sphalerite–galena veinlets.','Local crosscutting only.')
    nav(198,'p. 182 · Fig. D1','saddle dolomite|replacing galena','Chalcopyrite replaces galena. Saddle dolomite precedes coarse calcite in the blocky vein.','Separate relations in N02230-7. Do not date the mineralization from inclusion temperatures.')
    nav(225,'p. 209 · N01001-4','Four generations|overprint stage 3','Stratal dolomite precedes four vein stages. Barren calcite cuts the first two and fibrous calcite overprints the third.','Eight rows carry this sample label without a host or vein generation.')
    add('kroll',97,'p. 96 · §3.3','in vacuo|MAP 215-50|museum collections','Gas released by crushing sulfides. Sulfur was measured on residual solids.','Tynagh samples have only area-level provenance.')
    add('kroll',98,'p. 97 · §3.4','Atmosphere-corrected','Helium ratios corrected for atmosphere.','Do not apply a second correction.')
    add('kroll',113,'p. 112 · Table 3-A2','IRHe-23|Ga-Tra|4520','IRHe-19 is 4520 here versus 4500 in Table 3.1. IRHe-23 has the label Ga-Tra here.','Keep Table 3.1 labels and flag both differences. No extra rows pooled.')
    add('bukwater',3,'p. 110 · sampling and Table 1','34 водные пробы|SOLAAR|ICP-MS','34 samples across six disturbed mining areas. Pit, tailings and drainage waters were sampled.','Deposit ranges do not identify pit 18 or the fluid that formed Buk-4.')
    sheet('evidence',claims)

def gaps(mapped,directory):
    import irish_apm as m
    import shapely as sh
    refs={k:sh.Point(float(v['east']),float(v['north']))for k,v in mapped.items()}|directory
    tree=sh.STRtree(list(refs.values()))
    keys=list(refs)
    hits=defaultdict(list)
    for r in read('Vugg-Maus-points.csv'):
        if r['record'] in mapped:hits[r['footprint']].append(r['record'])
    assert sum(map(len,hits.values()))==87
    a=[]
    for t in read('Vugg-Maus-areas.csv'):
        if t['map_unit']!='IE':continue
        k=t['id']
        count=int(t['positions'])
        prev=count-len(hits[k])
        assert prev>=0
        pt=sh.Point(*m.TO_ITM.transform(float(t['lon']),float(t['lat'])))
        # Tie break by ID. This is distance between two references only.
        near=min(keys[i]for i in tree.query_nearest(pt,all_matches=True))
        a.append(dict(id=k,lon=t['lon'],lat=t['lat'],km2=t['area_km2'],previous_positions=prev,
            added=' '.join(hits[k]),positions=count,tw_overlap=t['tang_overlaps'],
            open=int(count==0 and t['tang_overlaps']=='0'),nearest_gsi=near,
            reference_m=round(pt.distance(refs[near]),2)))
    a.sort(key=lambda r:(-r['open'],-float(r['km2']),r['id']))
    assert len(a)==96 and sum(r['open']for r in a)==38
    assert sum(r['previous_positions']==0 and r['tw_overlap']=='0'for r in a)==69
    sheet('gaps',a)
    return a

def vein_check(thermal,plots):
    # Same reported Th is a selection criterion only. The pairs need not
    # record the same episode. Keep both calcites at 110 degrees.
    pop=[t for t in thermal if t['sample']=='N02230-7' and t['Th_C']!='N/A']
    a=[t for t in pop if t['host']=='Calcite']
    b=[t for t in pop if t['host']=='Saddle dolomite']
    assert (len(a),len(b))==(18,7)
    marked={t['id']for t in plots}
    visible=[t for t in a if t['id']in marked]
    omitted=[t for t in a if t['id']not in marked]
    def mean(seq,key):
        # Round once, after averaging unrounded ice conversions.
        vals=[binary_salt(-Dec(t['ice_C'])) if key=='pure_NaCl' else Dec(t[key]) for t in seq if t[key]]
        return round(sum(vals)/len(vals),3)
    assert [mean(seq,'salt') for seq in (visible,omitted,a,b)]==list(map(Dec,['18.080','18.950','18.467','22.386']))
    assert [t['id'] for t in pop if not t['pure_NaCl']]==['50']
    assert [mean(seq,'pure_NaCl') for seq in (a,b)]==list(map(Dec,['16.437','21.623']))
    same=sorted((t['Th_C'],t['id'],s['id'],Dec(s['salt'])-Dec(t['salt']))for t in a for s in b if t['Th_C']==s['Th_C'])
    assert same==[('106.5','29','45',Dec('6.2')),('107.0','32','46',Dec('3.3')),
                  ('110.0','26','49',Dec('0.7')),('110.0','31','49',Dec('7.8'))]
    assert all(Dec(t['pure_NaCl'])<Dec(s['pure_NaCl'])for t in a for s in b if t['Th_C']==s['Th_C'])

def study(raw=False):
    import irish_apm as m
    import shapely as sh
    if raw:
        import ireland
        records={}
        def put(key,source,x,y,country,region,name,*etc,**kw):
            records[key]=dict(name=name,lon=x,lat=y,**kw)
        directory_csv=io.StringIO(newline='')
        ireland.register(put,{},output=directory_csv)
        assert directory_csv.getvalue().encode('utf-8-sig')==(ROOT/'Vugg-Ireland.csv').read_bytes()
        m.register(put,{},table,records)
        original()
        del records
    index=rows('register')
    mapped={r['site']:r for r in index if r['decision']=='Mapped'}
    assert len(index)==len(set(r['site']for r in index))==24782
    assert Counter(k[:3]for k in mapped)=={'IAA':18547,'IAP':6007}
    assert sum(not v['commodity']for v in mapped.values())==13879
    # Re-read the exported shapes. Reverse the containment query and enumerate
    # *all* point and directory pairs instead of accepting only saved edges.
    directory={}
    for r in read('Vugg-Ireland.csv'):
        directory.setdefault(r['site_id'],sh.Point(float(r['X_ITM']),float(r['Y_ITM'])))
    lookup={k:sh.Point(float(v['east']),float(v['north']))for k,v in mapped.items()}
    pts={k:v for k,v in lookup.items()if k.startswith('IAP-')}
    point_keys=list(pts|directory)
    values=list((pts|directory).values())
    tree=sh.STRtree(values)
    ptree=sh.STRtree(list(directory.values()))
    exact=defaultdict(list)
    result={}
    for k,r in mapped.items():
        assert r['url']==link(int(k.startswith('IAA')),int(k.split('-')[1]))
        x,y=m.TO_LL.transform(*lookup[k].coords[0])
        assert abs(x-float(r['lon']))<1e-7 and abs(y-float(r['lat']))<1e-7
    def identical(k,geom):
        for prev in exact[geom]:result[prev,k,'Identical geometry']=0
        exact[geom].append(k)
    for k,p in pts.items():
        identical(k,p)
        for i in ptree.query(p.buffer(101).envelope):
            d=directory[list(directory)[i]]
            if d.distance(p)<=100:result[list(directory)[i],k,'Point within 100 m']=d.distance(p)
    shapes=rows('shapes')
    assert len(shapes)==18607
    for row in shapes:
        k=row['site']
        if k not in mapped:continue
        geom=sh.from_wkt(row['wkt'])
        assert geom.is_valid and geom.contains(lookup[k])
        assert abs(geom.area-float(mapped[k]['area_m2']))<0.001
        identical(k,geom)
        for i in tree.query(geom,predicate='contains'):
            result[point_keys[i],k,'Inside']=geom.boundary.distance(values[i])
    pairs=rows('links')
    assert len(pairs)==len(result)==401
    for r in pairs:
        value=result.pop((r['left'],r['right'],r['test']))
        assert abs(value-float(r['metres']))<0.00051
        # The UI and CSV are rounded independently from the geometry.
        r['display_metres']=round(value,1)
    assert not result
    misses={v['id']:v['point_code']for v in read('Vugg-point-review.csv')if v['id']in mapped}
    assert Counter(misses.values())=={'GB':26,'':209}
    gas=rows('helium')
    assert len(gas)==22 and len({r['sample'].strip('*')for r in gas})==20
    assert [r['sample']for r in gas if r['recrush']=='yes']==['IRHe-10*','IRHe-11*']
    assert [r['R_Ra'] for r in gas]==['0.062','0.055','0.045','0.071','0.048','0.068','0.095','0.096','0.031','0.199','0.206','0.140','0.133','0.099','0.135','0.032','0.042','0.041','0.159','0.210','0.177','0.163']
    waters=rows('waters')
    assert len(waters)==78 and [v['range'] for v in waters if v['code']=='BK'][3]=='299.1-1562'
    thermal=rows('inclusions')
    assert Counter(v['pdf']for v in thermal)=={'243':45,'244':50,'245':37}
    assert sum(r['Th_C']=='N/A'for r in thermal)==17
    assert sum(not r['host']for r in thermal)==15
    assert sum(not r['pure_NaCl']for r in thermal)==9
    for i,r in enumerate(thermal,1):
        assert int(r['id'])==i and all(r[k]==v for k,v in check_ice(r).items())
    plots=rows('plots')
    # Reconstruct assignments solely from exported marker geometry.
    keys=('id','plotted_salt','plotted_Th_C','delta_salt','delta_Th_C')
    assert chart_pairs([{k:v for k,v in t.items()if k not in keys}for t in plots],thermal)==plots
    vein_check(thermal,plots)
    checks=[]
    for t in rows('summaries'):
        selected=[r for r in thermal if r['sample']==t['sample'] and r['host']==t['host']]
        f=[r for r in selected if r['Th_C']!='N/A']
        note=[]
        def avg(seq,col):
            return str(round(sum(Dec(r[col])for r in seq)/len(seq),3))if seq else ''
        temp=avg(f,'Th_C')
        salt=avg(selected,'salt')
        lo,hi=map(Dec,t['range_C'].split('-'))
        if not lo<=Dec(t['mean_C'])<=hi:note.append('Printed mean outside range')
        if not selected:note.append('No exact sample and host match')
        if f and abs(Dec(temp)-Dec(t['mean_C']))>Dec('0.05'):note.append('Temperature mean differs')
        if selected and abs(Dec(salt)-Dec(t['mean_salt']))>Dec('0.05'):note.append('Salinity mean differs')
        if t['sample']=='N02230-5':note.append('Two paired rows only · monophase range unassigned')
        checks.append(dict(**t,matched=len(selected),appendix_mean_C=temp,appendix_mean_salt=salt,
            note=' / '.join(note)or'Means within 0.05 · ranges not reconciled',
            row_ids=' '.join(r['id']for r in selected)))
    assert len(checks)==15 and checks[1]['appendix_mean_C']=='116.833'
    sheet('comparison',checks)
    stats=Counter(r['decision']for r in index)
    study=dict(gaps=gaps(mapped,directory),misses=misses,holds=list(stats.items()),urls=URL,inc=thermal,summary=checks,
        gas=gas,water=waters,evidence=rows('evidence'),
        plots=[{k:v for k,v in t.items()if k!='page_text_sha256'}for t in plots])
    write(PREFIX+'.json',(json.dumps(study,ensure_ascii=False,separators=(',',':'))+'\n').encode())
    print('Verified 24,782 Irish decisions, 401 spatial checks, 132 inclusion rows, 112 plot symbols, 22 gas analyses and 78 separate water ranges.')
    return mapped,pairs

def verify(data,bykey,manifest,raw=False):
    mapped,pairs=study(raw)
    files=manifest['irish_audits']
    assert len(files)==14
    for name,h in files.items():assert digest((ROOT/name).read_bytes())==h
    assert {k for k in bykey if k.startswith(('IAP-','IAA-'))}==set(mapped)
    links=defaultdict(list)
    for t in pairs:
        a,b=t['left'],t['right']
        for u,w in ((a,b),(b,a)):
            links[u].append([w,t['test'],t['display_metres'],bykey[w][2]])
    for k in [k for k in bykey if k.startswith(('IEQ-','IAA-','IAP-'))]:
        meta=data['regional'][k]
        detail=meta['irish']
        assert detail[-1]==links[k],(k,detail[-1],links[k])
        if k.startswith('IEQ-'):continue
        r=mapped[k]
        assert bykey[k][:5]==[float(r['lon']),float(r['lat']),r['name'],'Ireland',r['commodity']]
        assert meta['url']==r['url'] and detail[:2]==[r['period'],r['dataset']]
        assert detail[4]==r['scope'] and bool(detail[8])==k.startswith('IAA-')
    for k in ['10079610','10073081','10073082','COM00729.00','COM00439.00']:
        assert bykey[k][3]=='Ireland',k
    print('Public Irish map and links agree.')
if __name__=='__main__':study('--sources'in sys.argv or '--write'in sys.argv)
