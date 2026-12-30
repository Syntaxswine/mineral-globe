"""Zimmermann (2000) Table 5. Horizontal rows by source block.
Rows are summaries or determinations, never inferred to be unique crystals.
"""
import json
# sw marker, formation or site, sample, K Mg SO4 and three Jaenecke entries.
# Hyphens in sample column are literal. Preserve the source's reported decimals.
KP="""s Wieliczka breccia 144 818 135.64 79.7 7.0 13.2
s Wieliczka spiza_salt 155.3 918 183.91 77.8 6.6 15.6
s Wieliczka spiza_salt 273.9 1195 193.11 78.4 9.0 12.7
s Wieliczka shaft_salt 225.9 945 129.89 79.6 9.5 10.9
s Wieliczka green_salt 262.6 877 201.15 72.5 10.9 16.6
- Tyras Sel.-St.-348 299.4 1031 342.54 67.7 9.8 22.5
- Tyras Sel.-St.-348 299.4 1404 281.62 76.5 8.2 15.3
- Tyras Zabolotiv 409.5 1172 356.33 67.6 11.8 20.6
- Romania Slanic-Prah. 172.3 900 185.06 76.8 7.4 15.8
- Zbudza Zb-1 175.1 1036 118.39 83.4 7.1 9.5
- Zbudza Ep-2,_236.4 124.3 800 134.49 80.3 6.2 13.5
s Zbudza Ep-2,_238.4 152.5 804 160.92 77.2 7.3 15.5
s Zbudza Ep-2,_239.2 146.9 786 157.48 77.3 7.2 15.5
- Tereblin Solotvyne 437.7 1295 419.55 67.0 11.3 21.7
- Tereblin Mukacheve 268.3 818 229.89 69.2 11.4 19.5
- Romania Victoria_P04 254.2 927 198.86 74.0 10.1 15.9
- Romania Victoria_P11 262.6 645 80.462 75.3 15.3 9.4
- Romania Victoria_P12 276.8 1127 339.09 70.2 8.6 21.1
- Romania O._Dej_P50 192 618 94.255 76.5 11.9 11.7"""
GK="""71 144 631 100 78.6 9.0 12.4
70 135.6 609 101.15 78.3 8.7 13.0
68 110.1 591 97.704 79.4 7.4 13.1
65 155.3 759 104.6 80.6 8.3 11.1
63 146.9 586 108.05 76.4 9.6 14.1
61 127.1 518 95.405 76.5 9.4 14.1
59 121.4 613 98.853 79.4 7.9 12.8
57 135.6 581 103.45 77.3 9.0 13.7
56 144 563 101.15 76.5 9.8 13.7
55 146.9 591 112.65 76.0 9.5 14.5
54 132.7 550 98.853 76.9 9.3 13.8
53 127.1 604 111.5 77.5 8.2 14.3
52 127.1 572 110.35 76.7 8.5 14.8
50 93.2 500 94.255 78.0 7.3 14.7"""
GA="""s 105 172.3 813 159.77 76.8 8.1 15.1
s 106 169.4 804 122.99 79.5 8.4 12.2
s 107 155.3 809 118.39 80.5 7.7 11.8
s 16 183.6 863 137.93 79.0 8.4 12.6
s 120 169.4 909 116.09 81.9 7.6 10.5
s 118 217.5 890 140.23 78.1 9.5 12.3
s 117 206 904 117 80.4 9.2 10.4
s 98 212 850 118 79.1 9.9 11.0
s 100 211.8 850 128.74 78.4 9.8 11.9
s 99 155.3 827 127.59 80.1 7.5 12.4
- 97 121.4 750 121.84 80.4 6.5 13.1
s 6 146.9 804 147.13 78.5 7.2 14.4
s 87 146.9 854 131.04 80.7 6.9 12.4
s 91 209 1013 131.04 81.1 8.4 10.5
s 89 206 1022 143 80.6 8.1 11.2
s 12 146.9 854 133.34 80.5 6.9 12.6
s 10 158.1 909 142.53 80.4 7.0 12.6
- 9 132.7 922 127.59 82.6 5.9 11.4
- 8 127.1 859 139.08 80.9 6.0 13.1
s 20 138.4 772 151.73 77.8 7.0 15.3"""
# Na K Mg Ca Cl SO4 CB and three J entries.
GV="""Lezkowice_Z-1 1 4270 150 540 0 5460 140 -4.3 71.5 9.9 18.5
Lezkowice_Z-1 7 4390 60 500 0 5500 120 -5.2 76.9 4.6 18.5
Lezkowice_Z-1 8 4280 70 440 0 5520 120 -9.6 73.9 5.9 20.2
Woszczyce_IG1 2 4140 130 570 0 5520 150 -7.3 72.6 8.3 19.1
Woszczyce_IG1 4 4380 80 570 0 5570 140 -4.4 76.0 5.3 18.7
Woszczyce_IG1 7 4300 70 440 0 5460 140 -8.9 71.5 5.7 22.8"""

def compile_ions(root,sheet):
    rows=[]
    ratios=[]
    cross=json.loads((root/'Vugg-Zbudza.json').read_bytes())['rows']
    for tag,table in [('KP',KP),('GK',GK),('GA',GA),('GV',GV)]:
        for i,line in enumerate(table.splitlines(),1):
            key=tag+str(i).zfill(2)
            cols=line.split()
            na=ca=cl=cb=balance=''
            if tag=='GV':
                site,sample,na,k,mg,ca,cl,so,cb,jmg,jk,jso=cols
                plus=float(na)+float(k)+2*(float(mg)+float(ca))
                minus=float(cl)+2*float(so)
                balance=round(200*(plus-minus)/(plus+minus),3)
                sw='-'
            else:
                k,mg,so,jmg,jk,jso=cols[-6:]
                if tag=='KP':sw,site,sample=cols[:3]
                if tag=='GK':sw,site,sample='s','Zbudza','Ep-2,_'+cols[0]
                if tag=='GA':sw,site,sample=cols[0],'Wieliczka',cols[1]
            j=[float(mg),float(k)/2,float(so)]
            delta=max(abs(100*n/sum(j)-float(label))for n,label in zip(j,[jmg,jk,jso]))
            page=20 if tag in ('KP','GK')else 21
            rows.append(dict(key=key,pdf=page,block=tag,row=i,site=site.replace('_',' '),sample=sample.replace('_',' '),
                method='EDS-SEM'if tag=='GV'else 'Petrichenko',sw=int(sw=='s'),
                Na=na,K=k,Mg=mg,Ca=ca,Cl=cl,SO4=so,units='mmol/kg H2O',CB=cb,replay=balance,
                JMg=jmg,JK=jk,JSO4=jso,max_J_difference=round(delta,3),
                url='https://ajsonline.org/article/60819.pdf#page='+str(page)))
            if site!='Zbudza':continue
            [match]=[r for r in cross if r['table']==1 and r['authors'].startswith('Galamay & Karoli' if tag=='GK' else 'Kovalevich & Petrichenko')and
                     ((sample=='Zb-1'and r['borehole']=='Zb-1')or (r['borehole']=='Ep-2'and sample=='Ep-2,_'+r['sample'if tag=='GK'else'depth']))]
            if key=='GK07':
                assert (match['row'],match['jaenecke'])==(21,[7.9,79.4,12.8])
                assert [t['printed']for t in match['ions']]==['4.4(3)','13.5(3)','8.6(2)']
                for trial,expected,converted in [(4.4,[8.0,79.2,12.8],124.3),(4.3,match['jaenecke'],float(k))]:
                    mols=[trial/39.0983/2,13.5/24.305,8.6/96.06]
                    assert [round(v*100/sum(mols),1)for v in mols]==expected
                    assert round(trial*1000/39.0983*1.325/1.2,1)==converted
            for ion,mmol,mass,datum in zip(['K','Mg','SO4'],[k,mg,so],[39.0983,24.305,96.06],match['ions'],strict=True):
                [gl]=datum['values']
                factor=mass*float(mmol)/1000/gl
                ratios.append(dict(key=key,ion=ion,row_2004=match['row'],depth=match['depth'],sample=match['sample'],
                    cell=datum['printed'],g_L=gl,molar_mass=mass,mmol_kg=mmol,implied_L_kg=round(factor,6),
                    literal_1325=round(gl*1000*1.325/mass,3),percent_difference=round(100*(factor/1.325-1),2),
                    url='https://bibliotekanauki.pl/articles/191589.pdf#page=4'))
    assert len(rows)==59 and len(ratios)==54
    assert len({t['row_2004'] for t in ratios})==18
    assert max(t['max_J_difference']for t in rows)<.08
    assert all(round(t['replay'],1)==float(t['CB'])for t in rows if t['CB'])
    assert [t['key']+t['ion']for t in ratios if abs(t['implied_L_kg']-1.325/1.2)>.001]==['GK07K']
    sheet('salt',rows)
    sheet('conversion',ratios)
    return rows,ratios
