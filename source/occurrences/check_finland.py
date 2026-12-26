"""Recount the visible data and check each Pampalo workbook cell independently."""
from pathlib import Path
import hashlib,struct
from collections import Counter

ROOT=Path(__file__).resolve().parents[2]
def verify(data,rows,table,manifest):
    d=data['finland']
    assert {k:len(v) for k,v in d.items()}==dict(mines=238,deposits=225,areas=7,boundaries=217,nearby=26,
        leads=70,pampalo=418,groups=58,magnetite=4,history=11,lapland=9)
    for k,v in d.items():
        name='Vugg-Finland-'+k+'.csv'
        assert manifest['audits'][name]==hashlib.sha256((ROOT/name).read_bytes()).hexdigest()
        assert table(name)==[{a:str(b)for a,b in r.items()}for r in v]
    mi=d['mines']
    ids=Counter(a['MINE_ID'] for a in mi)
    assert len(ids)==235 and {k for k,v in ids.items() if v>1}=={'159','205','355'}
    assert {a['DEPOSIT_ID']for a in mi}=={r['DEPOSIT_ID'] for r in d['deposits']}
    assert sum(bool(a['thematic'])for a in mi)==195
    assert Counter(a['MINE_STATUS']for a in mi)=={'Operating':61,'Closed':90,'Historic':60,'Under development':27}
    assert sum(not a['site'] for a in mi)==21
    assert {a['MINE_ID'] for a in mi if a['decision'].startswith('Development')}=={'51','193','216'}
    assert {k for k in rows if k.startswith('GTK-')}=={r['site'] for r in mi if r['site']}
    for r in mi:
        if not r['site']:
            assert not r['PRODUCTION'] and 'GTK-'+r['MINE_ID'] not in rows
            continue
        p=rows[r['site']]
        assert p[:5]==[r['LON_WGS84'],r['LAT_WGS84'],r['MINE_NAME'],r['region'],r['MAIN_COMMODITY_MINED'].capitalize()]
        if not r['decision'].startswith('Same'):assert p[6]==r['MINE_STATUS']
    for r in d['areas']:
        if r['site']:assert rows[r['site']][:5]==[r['lon'],r['lat'],r['label'],'Åland Islands',r['material']]
        else:assert r['lon']==r['lat']==''
    keys={k for k in rows if k.startswith(('GTK-','AXH-'))}
    assert len(keys)==217 and keys=={t['site']for t in d['boundaries']}
    assert all(data['regional'][k]['fi']==k for k in keys)
    assert len(keys.intersection(data['pointChanges']))==11
    assert {k for k in keys if rows[k][3]=='Åland Islands'}=={'GTK-230','GTK-242','GTK-168','AXH-257','AXH-1277','AXH-1648'}
    assert {r['site']for r in d['boundaries'] if r['relation']!='Inside'}=={'GTK-168','GTK-230'}
    assert [r['site']for r in d['boundaries']if r['ring_test']=='Inside']==['GTK-168']
    assert [r['site']for r in d['boundaries']if r['low_1m']=='1']==['GTK-230']
    assert sum(q[0] in keys for t in data['foot'] for q in t[5])==29
    assert all(rows[t['compare']][2]==t['other'] and 0<=t['distance_m']<=2000 for t in d['nearby'])
    assert {r['column'] for r in d['magnetite']}=={1,2,3,8}
    assert [r['ThLV_C'] for r in d['lapland']][:2]==['347–369','160–252']
    assert [r['first_row'] for r in d['groups'] if 'hold' in r['salinity_review']]==[84,100,162,244,315]
    assert Counter(r['kind']for r in d['pampalo'])=={'FI':310,'Average':54,'SD':54}
    fi=[r for r in d['pampalo'] if r['kind']=='FI']
    assert len({(r['sample'],r['fia'],r['fi'])for r in fi})==310
    elements='Li B Na Mg S Cl K Ca Mn Fe Cu Zn As Br Rb Sr Ag Sb Cs Ba W Au Pb'.split()
    assert sum(isinstance(t[k],str) and t[k].startswith('<')for k in elements for t in fi)==2785
    assert sum(isinstance(t[k],(int,float))for k in elements for t in fi)==4345
    assert [(r['row'],e)for r in fi for e in elements if float(str(r[e]).lstrip('<'))<=0]==[(358,'Sr'),(447,'Sr')]
    assert sum(isinstance(t['Au'],str) for t in fi)==272
    assert max((t['Au'],t['row'])for t in fi if not isinstance(t['Au'],str))==(1.1,341)
    assert max((t['S'],t['row'])for t in fi if not isinstance(t['S'],str))==(7400,453)
    assert sum(r[k]!=''for r in fi for k in ('Tm Ice','Tm Cla','T q3','Th carb'))==367

def read_cells(file):
    """Read BIFF8 record payloads without xlrd's sheet, SST or numeric decoder.
    Only the fixed edition with one sheet and one simple string table is supported.
    """
    from xlrd.compdoc import CompDoc
    buf=CompDoc(file.read_bytes()).get_named_stream('Workbook')
    def rk(data,pos):
        v=struct.unpack_from('<i',data,pos)[0]
        if v&2:x=v>>2
        else:x=struct.unpack('<d',struct.pack('<Ii',0,v&~3))[0]
        return x/100 if v&1 else float(x)
    i=0;cells={};strings=[]
    while i+4<=len(buf):
        code,n=struct.unpack_from('<HH',buf,i)
        body=buf[i+4:i+4+n];i+=n+4
        if code==0xfc:
            _,count=struct.unpack_from('<II',body)
            pos=8
            for idx in range(count):
                size,flags=struct.unpack_from('<HB',body,pos)
                assert flags in (0,1)
                pos+=3;end=pos+size*(1+flags)
                strings.append(body[pos:end].decode('utf-16le' if flags else 'latin-1'));pos=end
            assert pos==n
        elif code in (0xfd,0xbd,0x27e,0x203):
            row,col=struct.unpack_from('<HH',body)
            if code==0xfd:values=[strings[struct.unpack_from('<I',body,6)[0]]]
            elif code==0x203:values=[struct.unpack_from('<d',body,6)[0]]
            else:
                values=[rk(body,j)for j in range(6,n-2,6)]
                if code==0xbd:assert col+len(values)-1==struct.unpack_from('<H',body,n-2)[0]
            for j,x in enumerate(values):
                key=row+1,col+j
                assert key not in cells
                cells[key]=x
    assert len(cells)==11746
    return cells

def sources(table):
    import finland as f
    import subprocess
    from shapely.geometry import shape,Point
    receipts=[r for r in table('Vugg-regional-sources.csv') if r['file'].startswith('literature/finn/')]
    assert len(receipts)==70
    for r in receipts:
        a=Path(r['file']).read_bytes()
        assert hashlib.sha256(a).hexdigest()==r['sha256'] and len(a)==int(r['bytes'])
        assert f.INPUTS[r['file']]==r['input_or_query']
    d=f.build()
    for k,v in d.items():
        assert table('Vugg-Finland-'+k+'.csv')==[{a:str(b)for a,b in r.items()}for r in v]
    # Matrix-to-source, including cells under blank sample/group headers,
    # upper limits, averages, deviations and explicit empty rows.
    cells=read_cells(f.P/'pTable.xls')
    assert 'S0009254116306829' in f.read('pArt.json')['message']['alternative-id']
    rows={r['row']:r for r in d['pampalo']}
    groups={a['first_row']:a for a in d['groups']}
    for row in range(7,490):
        if row not in rows:
            assert all(cells.get((row,i),'')=='' for i in range(31))
            continue
        t=rows[row]
        if t['kind']=='FI':
            assert t['fi']==cells[row,2]
            assert t['sample']==cells[t['sample_row'],0] and t['sample_row']==max(a for a,b in cells if a<=row and b==0 and str(cells[a,b]).startswith('PAM-'))
            assert t['fia_row']==max(a for a,b in cells if a<=row and b==1)
            tag=cells[t['fia_row'],1]
            assert t['fia']==(tag if type(tag)==str else str(int(tag)))
        else:assert cells[row,0]==t['kind']
        for i in range(3,31):assert t[cells[5,i]]==cells.get((row,i),''),(row,i)
    for first,t in groups.items():
        assert t['count']==t['last_FI_row']-first+1
        assert ('hold' in t['salinity_review'])==(len({cells[j,7]for j in range(first,t['last_FI_row']+1)})>1)
    # Compare the grid points to the complete municipality layer without the spatial index.
    polys={r['properties']['kunta']:shape(r['geometry'])for r in f.read('municipal.json')['features']}
    for a in d['boundaries']:
        p=Point(a['easting'],a['northing'])
        target=polys[a['code']]
        assert target.contains(p)==(a['relation']=='Inside')
        assert abs(target.boundary.distance(p)-a['boundary_m'])<.051
        if not target.contains(p):assert min(poly.distance(p)for poly in polys.values())==target.distance(p)
    def page(filename,n):
        b=subprocess.check_output(['pdftotext','-layout','-f',str(n),'-l',str(n),str(f.P/filename),'-'],stderr=subprocess.DEVNULL)
        return ' '.join(b.decode('utf8').split())
    assert '300 ppb' in page('pamp2.pdf',1) and '50 ppb' in page('pamp2.pdf',1)
    assert '3000' in page('pamp.pdf',1) and '0.5' in page('pamp.pdf',1)
    assert '1843 to 1847' in ' '.join(line[:32].strip()for line in subprocess.check_output(
        ['pdftotext','-layout','-f','20','-l','20',str(f.P/'swe.pdf'),'-'],stderr=subprocess.DEVNULL).decode('utf8').splitlines())
    mag=page('mag.pdf',3)
    assert all(t in mag for t in ('Western pit, W-wall','Western pit, N-wall','middle pit','eastern pit'))
    assert 'trans-' in page('mag.pdf',8) and 'formation of biotite' in page('mag.pdf',8)
    heat=page('g44.pdf',149)
    for t in d['lapland']:
        for k in ('ice_wt_pct_eq','clathrate_wt_pct_eq','ThLV_C','ThTotal_C'):
            if t[k]:assert t[k].replace('–',' – ')in heat,t[k]
    assert 'maximum values' in page('g44.pdf',150)
    print('Finland and Åland · 70 inputs, 217 sites and the Pampalo BIFF8 cell matrix checked.')
