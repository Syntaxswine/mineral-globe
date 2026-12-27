"""Rebuild the Nalunaq workbooks and Arctic archive register without modifying sources.
Requires Poppler pdftotext, libarchive bsdtar (tar.exe on Windows), lxml, openpyxl,
numpy and pyproj. Run inside source/occurrences. See Vugg-Arctic.md.
"""
from pathlib import Path
from collections import Counter
from openpyxl import load_workbook
from openpyxl.utils import get_column_letter as L
from lxml.html import fromstring
import mine_sections
import csv,json,hashlib,re,math,subprocess,shutil
from arctic_sites import D, page, study, url

ROOT=Path('../..')
def sha(data):
    return hashlib.sha256(data).hexdigest()

def js(f):
    return json.loads((D/f).read_bytes())

def src(f,n):
    return url(f)+'#page='+str(n)

def data(n,computed=True):
    s=load_workbook(D/f's{n}.xlsx',data_only=computed).active
    assert s.title==('Sheet1' if n==3 else f'Table S{n}')
    return list(s.values)

def check_figshare():
    result=[]
    for i in [1,2,3]:
        j=js(f's{i}.json')
        meta,=j['files']
        f=f's{i}.xlsx'
        buf=(D/f).read_bytes()
        assert meta['download_url']==url(f) and len(buf)==meta['size']
        assert meta['computed_md5']==meta['supplied_md5']==hashlib.md5(buf).hexdigest()
        assert j['license']['name']=='CC BY 4.0'
        result.append(dict(table='S'+str(i),doi='https://doi.org/'+j['doi'],name=meta['name'],
                           md5=meta['computed_md5'],sha256=sha(buf),url=url(f)))
    return result

def lab_index():
    # Read the CSVs in memory. Do not unpack paths or republish signals.
    tar=shutil.which('bsdtar') or 'tar'
    archive=D/'lab.7z'
    members=subprocess.check_output([tar,'-tf',archive],encoding='utf8').splitlines()
    runs=[]
    for f in sorted(members):
        if not f.lower().endswith('.csv'):continue
        assert re.fullmatch(r'RawLAICPMSNalunaq/(gold|major elements)/[\w-]+\.D/[\w-]+\.csv',f)
        buf=subprocess.check_output([tar,'-xOf',archive,f])
        lines=buf.decode('latin1').splitlines()
        h=lines[2].split(',')
        assert h[0]=='Time [Sec]' and 'Na23' in h
        ts=[]
        for row in csv.reader(lines[3:]):
            if not row:continue
            assert len(row)==len(h)
            ts.append(float(row[0]))
        assert all(a<b for a,b in zip(ts,ts[1:]))
        runs.append(dict(file=Path(f).name,path=f,sha256=sha(buf),bytes=len(buf),rows=len(ts),
                         first_s=ts[0],last_s=ts[-1],channels=' '.join(h[1:]),source='https://doi.org/10.17033/DATA.00000274'))
    assert len({r['file'].casefold()for r in runs})==len(runs)==45
    return runs

def thermal():
    srcs=data(1,False)
    grid=data(1)
    starts=[k for k,v in enumerate(grid[1]) if v]
    assert len(starts)==15
    out=[]
    for first in starts:
        sample=next(v for v in reversed(grid[0][:first+1]) if v)
        last=next(k for k in range(first,len(grid[2]))if str(grid[2][k]).startswith('Salin'))
        for row in range(4,33):
            values=grid[row-1]
            if not any(v is not None for v in values[first:last+1]):continue
            if first==8 and row==14:continue  # M14, N14 average the ten entries
            obs=dict(sample=sample,phase=grid[1][first],cells=L(first+1)+str(row)+':'+L(last+1)+str(row),
                     Tsol_Halite=None,Th=None,Tfm=None,Tmice=None,Tmhh=None,decrep=None,wt_pct=None,
                     expression='',input_cell='',ice_test_only=None,flag='',source='S1')
            for k in range(first,last+1):
                value=values[k]
                if value is None:continue
                measure=grid[2][k]
                if not measure:
                    assert str(value).lower().startswith('decrep')
                    obs['decrep']=value
                elif measure.startswith('Salinity'):
                    obs['wt_pct']=value
                    formula=srcs[row-1][k]
                    if isinstance(formula,str):
                        assert formula.startswith(('=26.242+','=1.76958*'))
                        # Store as inert text. Never evaluate the spreadsheet formula as code.
                        obs['expression']=formula[1:]
                        inputs=set(re.findall(r'([A-Z]+)(\d+)',formula))
                        (col,r),=inputs
                        assert int(r)==row
                        obs['input_cell']=col+r
                        halite=formula.startswith('=26')
                        key='Tsol_Halite' if halite else 'Tmice'
                        assert L(next(c for c in range(first,last)if grid[2][c].replace(' ','_')==key)+1)==col
                        if obs[key] is None:obs['flag']='Blank input · hold'
                        x=(obs[key]or 0)/100 if halite else -(obs[key] or 0)
                        coefficients=([26.242,.4928,1.42,-.223,.04129,.006295,-.001967,.0001112]
                                      if halite else [0,1.76958,-.042384,.00052778])
                        assert abs(sum(a*x**n for n,a in enumerate(coefficients))-value)<1e-8
                else:
                    assert measure.replace(' ','_') in obs
                    obs[measure.replace(' ','_')]=value
            if obs['decrep']:obs['flag']='Decrepitation note · hold'
            if obs['Tmice'] is not None and obs['Tmice']>0:obs['flag']='Positive ice temperature as supplied · hold'
            if obs['input_cell'] in ('L7','L8','L9','L10'):
                # Reuse the ice equation seen elsewhere in S1 only as a check against Table 1.
                v=-obs['Tmice']
                obs['ice_test_only']=1.76958*v-.042384*v*v+.00052778*v**3
            out.append(obs)
    assert [t['input_cell']for t in out if t['flag'].startswith('Blank')]==['L7','L8','L9','L10','CB19']
    assert len(out)==267 and sum(bool(t['expression'])for t in out)==164
    assert Counter(r[52]for r in grid[3:18])==Counter(r[52]for r in grid[40:55])
    skip=[]
    for row,col,why in [(14,12,'Mean'),(14,13,'Mean')]+[(n,52,'Sorted repeat of BA4:BA18')for n in range(41,56)]:
        skip.append(dict(cell=L(col+1)+str(row),reason=why,value=grid[row-1][col],source='S1'))
    return out,skip

def chemistry(runs):
    raw={r['file']:r for r in runs}
    analyses=[]
    pairs=[]
    for i,start,count,offset in [(2,4,12,13),(3,3,4,5)]:
        matrix=data(i)
        for k in range(start-1,len(matrix[0])):
            file=matrix[0][k]
            if not file:continue
            col=L(k+1)
            key=f'S{i}-{col}'
            w,cl=[matrix[j][k]for j in (1,2)]
            nominal=10*w/58.5
            assert math.isclose(nominal,cl,abs_tol=2e-12)
            run=raw.get(file)
            assert run or file=='NAL-7B.csv'
            if run:assert ('/gold/' in run['path'])==(i==3)
            item=dict(analysis=key,table=f'S{i}',column=col,file=file,run_sha256=run['sha256'] if run else '',
                      wt_pct=w,Cl_label=cl,per_kg_solution=nominal,per_kg_water_if_binary=nominal/(1-w/100),
                      flag='26.242 in sample 2 · check salinity basis' if w==26.242 else '',source=f'S{i}')
            analyses.append(item)
            sodium=matrix[4+offset][k]
            for j in range(4,4+count):
                norm=matrix[j][k]
                rec=matrix[j+offset][k]
                isotope=matrix[j][0]
                assert isotope==matrix[j+offset][0]
                assert matrix[j][1]=='µg/g' and matrix[j+offset][1]=='mg/kg'
                if run:assert isotope in run['channels'].split()
                ratio=None
                if isinstance(norm,str):
                    assert norm.startswith('<') and rec==0
                    flag='Censored · zero in reconstruction'
                else:
                    assert norm>0
                    ratio=rec/(norm*sodium)
                    flag=('Numeric input · zero in reconstruction' if rec==0 else
                          'Scaling differs' if not math.isclose(ratio,1,abs_tol=1e-8)else '')
                pairs.append(dict(analysis=key,isotope=isotope,normal_cell=col+str(j+1),relative_to_Na_1=norm,
                                  result_cell=col+str(j+1+offset),reconstructed_mg_kg=rec,
                                  result_over_relative_times_Na=ratio,flag=flag,source=f'S{i}'))
    assert len(analyses)==99 and len(pairs)==1028
    return analyses,pairs

def article(analyses,pairs,thermals):
    # Manuscript tables are compared separately. Match on run stem and the
    # integer sodium result allowing less than 1 mg/kg (some values truncate).
    head,salt,cl,na=[s.split()[-18:]for s in page('nal.pdf',45).splitlines()
        if ' '.join(s.split()).startswith(('Na23 mg','Analysis','Cl molal','salinity'))]
    sodium={p['analysis']:p['reconstructed_mg_kg']for p in pairs if p['isotope']=='Na23'}
    printed=[]
    for i,(name,w,c,n) in enumerate(zip(head,salt,cl,na),1):
        row,=[r for r in analyses if r['file'][:-4].casefold()==name.casefold() and abs(sodium[r['analysis']]-float(n))<1]
        key=row['analysis']
        flags=[label for label,v,other in [('salinity',w,row['wt_pct']),('Cl',c,row['Cl_label'])] if abs(float(v)-other)>.005001]
        printed.append(dict(table=2,position=i,file_stem=name,printed_Na=n,mg_kg=sodium[key],candidate=key,
                            printed_wt=w,sheet_wt=row['wt_pct'],printed_Cl=c,sheet_Cl=row['Cl_label'],
                            differs=' + '.join(flags),source=src('nal.pdf',45)))
    groups=[]
    for t in page('nal.pdf',44).splitlines():
        if t.strip().startswith('Sample ') and t.strip()[7].isdigit():
            label=t.strip()
        m=re.search(r'(Lw\S+)\s+(\d+)',t)
        if m:groups.append((label,m[1],int(m[2])))
    buckets=list(dict.fromkeys(r['sample']for r in thermals))
    labels=list(dict.fromkeys(t[0]for t in groups))
    assert len(labels)==len(buckets)==10
    check=[]
    for a,b in zip(labels,buckets):
        assert a[:8]==b[:8]
        ns=[k for name,phase,k in groups if name==a]
        rows=[r for r in thermals if r['sample']==b]
        check.append(dict(article=a,workbook=b,table1_counts=' + '.join(map(str,ns)),table1_total=sum(ns),
                          sheet_rows=len(rows),difference=len(rows)-sum(ns),source=src('nal.pdf',44)))
    assert len(printed)==18 and sum(len(r['differs'])>0 for r in printed)==4
    assert sum(t['table1_total']for t in check)==269
    return printed,check

def archive():
    # Report IDs are strings as printed. Dates in report titles and catalogue years can differ.
    items=[
     (18717,'147510','Bukuka','1937 mine survey office annual account','Look for the early mine layout.'),
     (8990,'369217','Bukuka','1939–40 exploration, Cherkashenin','Compare with 117154 before deduplicating.'),
     (21931,'117154','Bukuka','1939–40 exploration, Konstantinov','Different author, year and inventory number.'),
     (23223,'135167','Bukuka','1948 work at Bukuka and Belukha','Keep the two tungsten deposits separate.'),
     (20396,'132398','Bukuka','Reserve explanation as of 1 January 1950','Check for plans supporting reserve blocks.'),
     (10900,'317950','Bukuka','1953 exploration party, Bubyakin and Shchegolikhin','Compare working numbers with the 1955 reserve calculation.'),
     (12186,'309229','Bukuka','Reserve calculation as of 1 July 1955','Existing lead. Check against the second inventory number 7858.'),
     (12711,'311964','Bukuka','1955 combine report, drilling and mine surveying indexed','Two map sheets. Seek survey drawings.'),
     (2519,'305670','Bukuka','1956 season, Bubyakin, indexed for mine surveying','Priority. Seek a pit 18 plan and specimen log. The suffix in 3/56 cannot date it alone.'),
     (12711,'97277','Bukuka','1967 wall-rock petrography dissertation','Compare alteration terminology across Bukuka and Belukha.'),
     (11546,'103135','Allakh-Yun','Bayagantay-Zvon, as of 1 January 1966','Separate reach. Catalogue year 1965.'),
     (3428,'37653','Allakh-Yun','Koro-Samyr, blocks 65-С1р and 66-С1р, TKZ 30','2006 recalculation for dredging. Do not assign either block to the 2018 parcel.'),
     (3919,'417773','Allakh-Yun','Eastern Most, as of 16 October 2012','Different reach from Koro-Samyr.')]
    out=[]
    for p,num,area,study,lead in items:
        f=('reports' if p==3919 else 'r')+str(p)+'.html'
        doc=fromstring((D/f).read_bytes())
        links=[]
        for k,row in enumerate(doc.xpath('//tr'),1):
            columns=[' '.join(z.text_content().split())for z in row.xpath('./td')]
            if columns and columns[0].startswith(num+'/'):
                links.append((k,columns,row.xpath('.//a/@href')[0]))
        k,cols,original=links[0]
        assert len(links)==1 and len(cols)==7 and original.startswith('http://www.rfgf.ru/catalog/docview.php?did=')
        out.append(dict(area=area,inventory=num,year=cols[0].split('/')[1],study=study,next_check=lead,
                        scope='Catalogue only',file=f,row=k,source=url(f),record_url_as_indexed=original,
                        row_sha256=sha('\t'.join(cols).encode())))
    return out

def history(sites):
    table=page('fin.pdf',45).splitlines()
    refs={r['historical_row']:r['site'] for r in sites}
    refs.update({5:'GL-3',22:'GL-2',23:'GL-1'})
    notes={
        1:'Island scale. Do not assume Qullissat.',
        4:'Overlapping dates as printed. Check the first end year.',
        5:'Historical operation. See the two published positions in the globe.',
        10:'One mine, three historical symbols on Fig. 4. No exact link to a 1915 cut.',
        11:'The town and mine share a point in a separate inventory.',
        14:'Marble and Black Angel metal production are separate.',
        15:'SR243 gives 554,000 t. Bulletin 21 ends in 1962. Keep both discrepancies.',
        18:'Black Angel mountain, distinct from the marble operation.',
        20:'Historical interval only. Check the later Amaroq report separately.',
        22:'Open end in a 2020 table does not indicate current status.',
        23:'Open end in a 2020 table does not indicate current status.'}
    result=[]
    for k,s in enumerate(table[7:30],1):
        name,commodity,period,tonnes=re.split('  +',s.strip())
        result.append(dict(position=k,name=name,commodity=commodity,period=period,ore_t_as_printed=tonnes,
                           site=refs.get(k,''),limit=notes.get(k,'No position assigned in this inventory.'),
                           source=src('fin.pdf',45)))
    assert result[19]['name'].startswith('Nalunaq') and len(result)==23
    return result

def stages():
    assert 'No unequivocally primary fluid inclusions' in page('nal.pdf',12)
    assert 'Both the main vein quartz and the quartz-plagioclase veins are cut' in page('nal.pdf',11)
    return [dict(event=i,stage=stage,evidence=evidence,relation=meaning,locator=ref,source=src('nal.pdf',n))
      for i,(stage,evidence,meaning,n,ref) in enumerate([
       ('D2 · main vein','Quartz with minor plagioclase and diopside. Fractures record repeated opening.','Earlier quartz generation. Mineral association alone does not order the accessories.',11,'Vein petrography · Figs. 3 and 4'),
       ('Main vein to veinlets','Steep quartz–plagioclase veinlets cut the earlier quartz.','Crosscut. Minor albite and epidote accompany the veinlets.',11,'Fig. 3d and Fig. 4d'),
       ('Inclusion trails','Diffuse intragranular trails predate the quartz–plagioclase veins. Linear trails cut grains.','Relative trapping sequence. No unequivocal primary inclusions reported.',12,'Fig. 8a–b'),
       ('D3 · extension','Quartz–calcite–sulphide veins cut both earlier vein sets. Visible gold occurs with several sulphides.','Crosscut is observed. D3 is the authors’ interpretation. Solid gold may affect laser signals.',11,'Figs. 3c, e, f and 5a'),
       ('D4 · fractures and oxidation','Secondary trails cut clear quartz. Arsenopyrite has hematite–goethite rims.','Rims postdate arsenopyrite. Timing of alteration relative to faulting is interpreted.',11,'Fig. 5b–c')],1)]

def related(sites):
    """Keep conflicting country labels, positions and report subjects on their own rows."""
    import zipfile,io
    from pyproj import Geod
    references={
      '10038193':('GL-2','Chromium area with associated corundum. Do not merge with a ruby mine.'),
      '10073071':('GL-6','Masters 1975 names Black Angel at Marmorilik. Severe position conflict. Do not navigate to the mine using this point.'),
      '10133053':('GL-6','The name, commodity and cited mine film converge. Keep the different position and production status.')}
    coords={r['site']:(r['longitude'],r['latitude'])for r in sites}
    coords['GL-2']=(-50.32063,63.01067)
    register=Path('mrds.zip')
    digest=sha(register.read_bytes())
    assert digest=='31be4baaa86b082787bc74989146183db21badf7157db39b3f0a6fe0b38a5477'
    out=[]
    with zipfile.ZipFile(register)as z,io.TextIOWrapper(z.open('mrds.csv'),encoding='utf-8-sig',errors='replace',newline='')as f:
        for n,row in enumerate(csv.DictReader(f),2):
            key=row['dep_id']
            if key not in references:continue
            site,limit=references[key]
            assert row['country']=='Denmark'
            x,y=float(row['longitude']),float(row['latitude'])
            meters=Geod(ellps='WGS84').inv(*coords[site],x,y)[2]
            out.append(dict(mrds=key,site=site,record=n,name=row['site_name'],label=row['country'],latitude=y,longitude=x,
                            commodity=row['commod1'],status=row['dev_stat'],separation_km=round(meters/1000,2),limit=limit,
                            source=row['url'],file='mrds.zip',sha256=digest))
    assert sorted(r['separation_km'] for r in out)==[2.34,16.38,85.05]
    return out

def build():
    sheets=check_figshare()
    runs=lab_index()
    observations,omissions=thermal()
    assays,pairs=chemistry(runs)
    for r in runs:
        r['columns']=sum(a['file']==r['file'] for a in assays)
    printed,counts=article(assays,pairs,observations)
    sites,controls=study()
    files={'s1.json':'S1 metadata','s2.json':'S2 metadata','s3.json':'S3 metadata',
           's1.xlsx':'Smith et al. · S1 · CC BY 4.0','s2.xlsx':'Smith et al. · S2 · CC BY 4.0',
           's3.xlsx':'Smith et al. · S3 · CC BY 4.0','lab.7z':'Smith et al. · Brighton 274 · archive inspected locally only',
           'rawmeta.json':'DataCite · raw data record','sup.json':'Figshare collection 5635812 articles',
           'nal.pdf':'Smith, Banks, Ray & Bowers · accepted manuscript · PDF pp. 8–15, 44–45',
           'fin.pdf':'Ministry of Economic Affairs and Employment of Finland · 2020:57 · Table 4 p. 45',
           'tech.pdf':'Amaroq · Nalunaq MRE5 §4.1 · 2026 · PDF p. 28',
           'seqi.pdf':'NERI · FR813 · PDF pp. 4, 7, 16','black.pdf':'Data 7, 104 · PDF pp. 4–5',
           'ma.pdf':'DCE · SR648 · PDF p. 11','bly.pdf':'DCE · SR243 · PDF p. 10',
           'east.pdf':'GEUS Bulletin 21 · 72Ø-188 · file p. 21',
           'rob.pdf':'Robin des Bois · Greenland contaminated sites · 2009 pp. 9, 10, 23',
           'qul.pdf':'DCE · SR230 · PDF p. 4','buk.html':'Vernadsky museum · passport 258',
           'koro.html':'NedraDV · 26 April 2018 auction result','geo.html':'Vernadsky museum · access scope'}
    reg=archive()
    for row in reg:files[row['file']]='Vernadsky museum · Rosgeolfond report catalogue'
    text=lambda f:' '.join(fromstring((D/f).read_bytes()).text_content().split())
    buk=text('buk.html')
    assert '51.1917 116.640000' in buk and '+- 60 минут' in buk and 'А-94' in buk
    sale=text('koro.html')
    assert '26 апреля 2018' in sale and '62 634 000' in sale and 'Победитель аукциона Артель старателей «Дражник»' in sale
    assert 'только к метаинформации' in text('geo.html')
    files.update(mine_sections.papers)
    sources=[dict(file=f,credit=credit,source=url(f),bytes=(D/f).stat().st_size,sha256=sha((D/f).read_bytes()),
                  retrieved_utc=(D/(f+'.time')).read_text())for f,credit in files.items()]
    return dict(sources=sources,sheets=sheets,archive=reg,related=related(sites),history=history(sites),sites=sites,controls=controls,
                thermal=observations,excluded=omissions,runs=runs,analyses=assays,pairs=pairs,
                paper=printed,counts=counts,stages=stages(),**mine_sections.build())

def compact(t):
    # The browser carries the complete cell crosswalk without redistributing raw instrument traces.
    return {name:[list(rows[0]),*[list(row.values()) for row in rows]]for name,rows in t.items()}

def serialized(t):
    return json.dumps(compact(t),ensure_ascii=False,separators=(',',':'),allow_nan=False,
                      default=lambda v:v.item()).replace('<','\\u003c')+'\n'

if __name__=='__main__':
    tables=build()
    payload=serialized(tables)
    for name,rows in tables.items():
        name='operations' if name=='history' else name
        with (ROOT/f'Vugg-Arctic-{name}.csv').open('w',encoding='utf-8-sig',newline='')as fp:
            w=csv.DictWriter(fp,fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
        print(name,len(rows))
    (ROOT/'Vugg-Arctic.json').write_bytes(payload.encode())
