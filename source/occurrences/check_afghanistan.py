"""Independent checks. The public check needs only Python and the files in Git."""
from collections import Counter,defaultdict
from decimal import Decimal
import hashlib,json,struct
from pathlib import Path
from zipfile import ZipFile

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent.parent

def verify(data,rows,table,manifest):
    for f in ('Vugg-Afghanistan.csv','Vugg-Afghanistan-grid.csv','Afghanistan-grid.zip','Vugg-Nilaw.csv','Vugg-Kulam-Nilaw.csv'):
        assert hashlib.sha256((ROOT/f).read_bytes()).hexdigest()==manifest['audits'][f]
    raw=table('Vugg-Afghanistan.csv')
    af=data['afghan']
    assert len(raw)==len({r['row'] for r in raw})==1079 and af['decisions']==Counter(r['decision'] for r in raw)
    site={r['site']:r for r in raw if r['site']}
    assert len(site)==91 and set(site)=={k for k in rows if k.startswith('AFG-')}
    assert not any(k.startswith('ASM-') for k in rows)
    assert [r['name'] for r in raw if r['decision']=='coordinate conflict']==['Arbu','Bakumvij','Karkar','Karukh']
    assert all(not any(v for k,v in r.items() if k not in ('source','row','decision'))
               for r in raw if r['decision'] in ('publication notice','book only'))
    for id,r in site.items():
        point=rows[id]
        assert id=='AFG-'+r['row'] and point[2:5]==[r['name'],'Afghanistan',r['legend']]
        assert point[:2]==[float(r['decimal_longitude']),float(r['decimal_latitude'])]
        assert r['decision']=='mapped' and data['regional'][id]['af']['reported']==r['status']
        assert r['references']==data['regional'][id]['references']
        for v,k in zip(point,['longitude','latitude']):
            parts=[int(s) for s in r[k].strip()[:-1].split('-')]
            arc=sum(a*b for a,b in zip(parts,[3600,60,1]))
            assert abs(arc-v*3600)<=1.8001
    assert site['AFG-746']['mica_tonnes']=='24.5' and site['AFG-763']['mica_tonnes']=='48'
    assert rows['AFG-425'][2]=='Kulam vein' and 'AFG-424' not in rows and 'AFG-529' not in rows
    grid=table('Vugg-Afghanistan-grid.csv')
    fingerprints={t['file']:t['sha256'] for t in table('Vugg-regional-sources.csv')}
    with ZipFile(ROOT/'Afghanistan-grid.zip') as z:
        for name in set(z.namelist())-{'SOURCES.txt'}:
            assert hashlib.sha256(z.read(name)).hexdigest()==fingerprints[name]
        dbf=z.read('afgrid.dbf')
        shapes=z.read('afgrid.shp')
        wfs=json.loads(z.read('af-wfs.json'))['features']
    n,first,width=struct.unpack_from('<IHH',dbf,4)
    assert n==len(grid)==len(wfs)==len(af['grid'])==1069
    fields=[(dbf[i:i+11].rstrip(b'\0').decode(),dbf[i+16]) for i in range(32,first-1,32)]
    assert width==sum(k for _,k in fields)+1
    groups=defaultdict(list)
    off=100
    for i,(r,s,f) in enumerate(zip(grid,af['grid'],wfs),1):
        assert str(i)==r['row'] and f['id']==r['feature'] and r['feature'].endswith('.'+str(i))
        # Read the actual DBF columns and SHP records independently of GDAL.
        j=first+width*(i-1)
        assert dbf[j]==32
        j+=1
        for k,w in fields:
            assert dbf[j:j+w].decode().strip()==r[k]==str(f['properties'][k])
            j+=w
        number,length=struct.unpack_from('>2I',shapes,off)
        assert number==i and struct.unpack_from('<I',shapes,off+8)[0]==5
        assert struct.unpack_from('<2I',shapes,off+44)==(1,5)
        ring=[struct.unpack_from('<2d',shapes,off+56+16*j) for j in range(5)]
        assert ring[0]==ring[-1]
        off+=length*2+8
        x,y=[sum(a)/4 for a in zip(*ring[:4])]
        assert abs(x-float(r['easting']))<.00001 and abs(y-float(r['northing']))<.00001
        corners=json.loads(r['ring'])
        for a,b in zip(corners,f['geometry']['coordinates'][0][0]):
            assert max(abs(u-v) for u,v in zip(a,b))<.0000001
        groups[tuple(sorted((round(a,2),round(b,2))for a,b in ring[:4]))].append(r)
        assert s==[i,r['cell'],round(float(r['easting']),3),round(float(r['northing']),3),
            r['Commodity'],int(r['Confidence']),int(r['Year']),r['Province'],r['District'],
            r['Commodity2'],int(r['Con2']),int(r['Mine_Count']),r['differences'],
            [[round(a,7),round(b,7)]for a,b in corners[:4]]]
    assert off==len(shapes)
    assert Counter(map(len,groups.values()))=={1:957,2:56}
    differing=counts=0
    for g in groups.values():
        assert all(r['cell']=='ASM-'+g[0]['row'] for r in g)
        if len(g)==1:
            assert not g[0]['paired_row'] and not g[0]['differences']
            continue
        a,b=g
        assert a['paired_row']==b['row'] and b['paired_row']==a['row']
        diff=[k for k,_ in fields if a[k]!=b[k]]
        assert a['differences']==b['differences']==(' / '.join(diff) or 'same attributes')
        differing+=bool(diff)
        counts+='Mine_Count' in diff
    assert (differing,counts)==(21,3)
    assert sum(int(r['Mine_Count']) for r in grid if r['Province']=='Panjshir' and r['Commodity']=='Emerald')==196
    fluids=table('Vugg-Nilaw.csv')
    assert len(fluids)==67 and fluids==[{k:str(v) for k,v in d.items()} for d in af['fluids']]
    assert Counter(r['table'] for r in fluids)=={'1':28,'2':14,'3':20,'4':5}
    assert len({(r['table'],r['FIA'],r['column'])for r in fluids})==67
    sums=[]
    for r in fluids:
        if not r['component_sum'] or r['column']!='6':continue
        cells=[t['value'] for t in fluids if t['table']==r['table'] and t['FIA']==r['FIA'] and t['kind']=='calculated ratio']
        total=sum(Decimal(t.replace(',','.')) for t in cells)
        assert len(cells)==3 and total==Decimal(r['component_sum'])
        sums.append(total)
    assert sums==list(map(Decimal,['1','1','1.001800','1.000001','1.000001']))
    assert not any(t['FIA']=='II' and t['table']=='4' for t in fluids)
    assert af['events']==table('Vugg-Kulam-Nilaw.csv') and len(af['events'])==13
    print('Afghanistan · audited 91 working references, 1,069 DBF/WFS records and 1,013 square footprints. Recomputed five Nilaw sums.')

def sources(table):
    import xlrd
    sheet=xlrd.open_workbook(str(HERE/'af-of02-110.xls')).sheet_by_index(0)
    entries={int(r['row']):r for r in table('Vugg-Afghanistan.csv')}
    assert set(entries)=={i for i in range(7,sheet.nrows+1)if i not in (32,828) and sheet.cell_value(i-1,0)}
    for i,r in entries.items():
        src=sheet.row_values(i-1)
        if '*' in str(src[0]) or ('Bowersox and Chamberlin' in src[14] and ';' not in src[14]):
            assert not r['name'] and not r['site']
            continue
        for j,k in [(2,'district'),(3,'province'),(4,'latitude'),(5,'longitude'),(6,'codes'),(8,'status'),
                    (14,'references'),(15,'decimal_latitude'),(16,'decimal_longitude')]:
            assert str(src[j])==r[k]
        if r['site']:
            if i in [746,763]:
                assert r['year_mined'] in src[13] and (r['mica_tonnes']+' t of mica were mined') in src[13]
            else:
                assert any(term in src[8].lower()for term in ['mine','produc','mining'])
                assert 'Potential' not in src[8] and ('?' not in src[8] or i==344)
    print('Reconciled Afghanistan decisions to original Sheet1, including the two dated mica amounts.')
