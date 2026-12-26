"""Independent map and histogram checks. The Richter HTML transcript needs source review."""
from collections import Counter
from pathlib import Path
from io import BytesIO
import hashlib, json, math
import numpy as np

ROOT=Path('../..')
def digest(f):
    return hashlib.sha256(Path(f).read_bytes()).hexdigest()

def verify(data,rows,table,manifest):
    raw=(ROOT/'index.html').read_bytes().split(b'const omanStudy=',1)[1]
    o,end=json.JSONDecoder().raw_decode(raw[:110000].decode('utf8','ignore'))
    assert o==json.loads((ROOT/'Vugg-Oman-study.json').read_bytes())
    def compare(name,part):
        assert digest(ROOT/name)==manifest['audits'][name]
        assert table(name)==[{k:str(v) for k,v in r.items()} for r in part]
    for part in ('growth','thermal','stages','chemistry','bins'):
        compare('Vugg-Oman-'+part+'.csv',o[part])
    assert digest(ROOT/'Vugg-Oman-study.json')==manifest['audits']['Vugg-Oman-study.json']
    assert Counter(r['region'] for r in o['thermal'])==dict(Oman=30,Cyprus=7)
    assert Counter(r['host'] for r in o['thermal'])==dict(Quartz=29,Calcite=2,Epidote=6)
    assert len(o['growth'])==12 and len(o['stages'])==48
    assert len(o['chemistry'])==52
    assert [(r['sample'],r['host']) for r in o['thermal'] if r['row'] in (2,3,9,31)]==[('LR17-BUN-Ta','Quartz')]*4
    for idx,n,tds,k,na,eq in [(2,57,'40.7','1.68','4.195','48–50'),(3,4,'2.9','0.075','0.231','2.6–2.9'),
                              (9,28,'4.2','0.056','0.396','3.8–4.0'),(31,27,'3.2','0.012','0.439','3.1–3.2')]:
        subset={r['element']:r for r in o['chemistry'] if r['thermal_context']==idx}
        assert set(subset)==set('Li B Na Mg Cl K Ca Fe Rb Sr Br Ba CO2'.split())
        assert {(v['TDS_wt_pct'],v['count']) for v in subset.values()}=={(tds,n)}
        assert (subset['K']['central'],subset['Na']['central'])==(k,na)
        assert o['thermal'][idx-1]['salinity_wt_NaCl_eq']==eq
        if idx==3:assert {e for e,r in subset.items() if 'Only one' in r['basis']}==set('Li B Ca Br Ba'.split())
        if idx==31:
            assert subset['Mg']['central']=='9.8eE-4' and 'Withheld' in subset['Mg']['basis']
            assert 'Calc.' in subset['Fe']['central'] and 'Equilibrium' in subset['Fe']['basis']
    d=data['askar']
    compare('Vugg-Bahrain-labels.csv',d['labels'])
    compare('Vugg-Bahrain-history.csv',d['events'])
    assert digest(ROOT/'Vugg-Bahrain-controls.csv')==manifest['audits']['Vugg-Bahrain-controls.csv']
    assert {k for k,r in rows.items() if r[3]=='Bahrain'}=={'BHR-1','BHR-2'}
    assert rows['BHR-1'][4]=='' and rows['BHR-2'][4]=='Limestone, Rock'
    for r in d['labels']:
        assert rows[r['site']][:2]==[r['longitude'],r['latitude']]
    bh=next(r for r in data['world'] if r['code']=='BH')
    assert bh['public_records']==bh['point_records']==2 and bh['no_commodity']==1 and bh['by_inventory']=='BHR 2'

def sources(table):
    import pypdfium2 as pdfium
    from pypdf import PdfReader
    from PIL import Image
    from pyproj import Transformer
    def raster(f,obj):
        return np.asarray(Image.open(BytesIO(PdfReader('gulf29/'+f).get_object(obj).get_data()))).astype(int)
    def page(f,i):
        with pdfium.PdfDocument('gulf29/'+f) as doc:
            return doc[i-1].get_textpage().get_text_bounded()
    src={r['file']:r['sha256'] for r in table('Vugg-regional-sources.csv') if r['file'].startswith('gulf29/')}
    assert len(src)==9 and all(digest(k)==v for k,v in src.items())
    # The embedded subset font maps ordinary letters 29 code points below ASCII.
    encoded=page('alba.pdf',78)
    decoded=''.join(chr(ord(c)+29) for c in encoded if c!=' ')
    assert 'open quarries' in decoded and 'limestone are continuously excavated' in decoded
    assert 'rock quarry' in page('nihr.pdf',109) and 'Askar landfill' in page('nihr.pdf',109)
    assert 'new engineered landfill in the quarry' in Path('gulf29/bhland.html').read_text('utf8')
    assert '10.1016/j.gca.2021.11.012' in Path('gulf29/oman.xml').read_text('utf8')
    assert json.loads(Path('gulf29/omanCross.json').read_bytes())['message']['author'][0]['family']=='Richter'
    # Reconstruct with the adjacent grid interval alone, then reverse the published geography.
    im=raster('bqeia.pdf',74)
    assert im.shape==(1700,1202,3)
    tr=Transformer.from_crs(4326,32639,always_xy=True)
    controls=table('Vugg-Bahrain-controls.csv')
    assert len(controls)==16 and max(abs(float(r['leave_out_residual_m'])) for r in controls)<6.2
    for r in table('Vugg-Bahrain-labels.csv'):
        ix,iy,jx,jy=map(int,r['pixel_box'].split())
        # The yellow words must occupy the recorded pixel box.
        red,green,blue=im[iy:jy+1,ix:jx+1].transpose(2,0,1)
        y,x=np.where((red>200)&(green>185)&(blue<125))
        assert len(x)>375 and np.ptp(x)>jx-ix-6 and np.ptp(y)>jy-iy-5
        e=460000+((ix+jx)/2-646)*2000/162
        n=2880000-((iy+jy)/2-1074.5)*2000/162
        q=tr.transform(float(r['longitude']),float(r['latitude']))
        assert math.dist(q,(e,n))<2
        assert abs(math.dist(q,tr.transform(50.5985188,26.010102))-int(r['marker_offset_m']))<.6
    # Read all 90 slots from the original figure. Colour keys come from its own legend.
    im=raster('jabal.pdf',2625)
    assert im.shape==(667,1439,3)
    keys=im[[45,94,142],178]
    observations=Counter()
    for i in range(30):
        x=round(124+(i+.5)*(1410-124)/30)
        for y in (455,281,106):
            pix=im[y,x]
            distance=np.linalg.norm(keys-pix,axis=1)
            if min(distance)<15:
                observations[(10*i,[15,17,20][distance.argmin()])]+=1
    bins=table('Vugg-Oman-bins.csv')
    assert observations=={(int(r['bin_start_C']),int(r['sample'][-2:])):int(r['count']) for r in bins}
    assert [sum(int(r['count']) for r in bins if r['origin']==s) for s in ['Primary','Secondary']]==[6,7]
    print('Reversed both Bahrain references, checked nine files and reread 13 inclusions in the Wadi Bani Awf histogram.')
