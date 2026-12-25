"""Latvian yearbook crosswalk. Keep permits, limits and reported facilities distinct."""
import hashlib,json,zipfile
from pathlib import Path
from inventory_inputs import INPUTS

# Hand-reviewed deposit, licence feature, limit feature, company registration,
# mineral, municipality, parish and reasoning. Examples of corroborating areas,
# not an enumeration of all parcels used by each operator.
matches={
 2:('B250',840071,189860,'40003386821','Māls','Saldus','Cieceres',
    'SCHWENK 2024 p. 67 places Caunes in Brocēni II. The 46.97 ha clay quarry is smaller than the mapped authorisation. Caunes namesakes in the register cover sand or gravel.'),
 4:('K16857',236774,236040,'40003562596','Kūdra','Balvu','Briežuciema',
    'COMPAQPEAT at Lutinānu. Only the valid pair is used. The geometries of features 827353 and 235682 are invalid.'),
 10:('K14258',893248,893296,'40003258598','Kūdra','Augšdaugavas','Nīcgales',
     'Laflora at Nīcgales. USGS renders both the place and municipality without diacritics.'),
 11:('K11905',347893579,236192,'40003258598','Kūdra','Jelgavas','Līvbērzes',
     'Kaigu spans parishes. Use the Laflora area predominantly in Līvbērzes. Other registered sections and holders exist.'),
 12:('K11901',236918,235678,'40003258598','Kūdra','Jelgavas','Valgundes',
     'Laflora at Drabiņu. Most of the polygon lies in Valgundes. A small part crosses the generalized boundary.'),
 13:('K16838',410191,236126,'41203011205','Kūdra','Ventspils','Vārves',
     'ZIBU Ventspils at Vārves. One of two pairs in force during the same period. The other pair is 761624 and 761618.'),
 27:('B2',719962,719971,'40003386821','Smilts-grants','Talsu','Laucienes',
     'Kurzeme also names a region. B2 records a deposit with that name in Talsu. Select SCHWENK among multiple holders.'),
 30:('B19',186636,190942,'40003747654','Dolomīts','Smiltenes','Apes',
     'Ape with a 1966 suffix. DSG Karjeri, dolomite and Smiltene agree. The suffix does not date first output.'),
 32:('B28',1723961,191137,'40003747654','Dolomīts','Jelgavas','Salgales',
     'DSG Karjeri at Iecava in Jelgavas. The deposit name alone could point across the municipal boundary.'),
 33:('B2503',410116,191035,'40003747654','Dolomīts','Bauskas','Iecavas',
     'DSG Karjeri at Jaunbemberi in Iecavas parish. This is distinct from the Iecava deposit in Jelgavas.'),
 34:('B4',1723990,190833,'40003747654','Dolomīts','Madonas','Praulienas',
     'Saikava has several area and holder records. One DSG Karjeri dolomite area represents this grouped listing.'),
 36:('B1771',831503,191129,'45403014802','Dolomīts','Jēkabpils','Salas',
     'Jēkabpils Dolomīts at Birži–Miķelāni. Select dolomite. Other products share the deposit code.'),
 38:('B18',734661,734636,'50003256461','Dolomīts','Ogres','Tīnūžu',
     'Kranciems dolomite. The yearbook names Saulkalne S Group. The holder is SAULKALNE S. This supports an area link only, without proving corporate identity.'),
 39:('B257',1313104,1181943,'40003386821','Kaļķakmens','Saldus','Novadnieku',
     'SCHWENK 2024 p. 67 identifies the Kūmas limestone quarry and describes reclamation. Select limestone. Sandy limestone is a separate row over the same area.')
}
pending={
 5:('','No clear Rucava name match. Seek the Latvian bog name on the Compaqpeat licence.'),
 9:('','Zilaiskalns may refer to an operating locality. Seek the registered bog name.'),
 14:('B2304','Vecozoliņi is a different name and the commodity does not match peat.'),
 15:('B2501 B2773 B2837','Viesīte variants lack a matching holder. Seek individual quarry names.'),
 16:('','Leimani may be a locality. A working or authorisation ID is missing.'),
 17:('B2536 B2569','Draudavas - 2 matches the company but falls in Aizkraukles, outside the stated Jēkabpils municipality. Other holders at Draudavas.'),
 18:('','Seek the licensed deposit name behind Saulejas.'),
 19:('B2392','Ošukalni - Cekules names a different holder. Check the permit and operating agreement.'),
 20:('','Peleci may name a district. Seek an operator map or permit number.'),
 21:('','USGS groups multiple locations. A single point would misrepresent this listing.'),
 22:('','No unique Cirma match. Seek the Salenieku Dolomits working name.'),
 23:('B2796','Kalngals has a different registered holder. Check historical operating rights.'),
 26:('B2404','Kļaviņi matches SCHWENK on limits only. Seek the corresponding municipal permit.'),
 28:('B1689 B43','The matching SCHWENK limits found for Praviņas end in 2022. Seek the subsequent permit.'),
 31:('B17 B1771','Birži is ambiguous. DSG Invest and Jēkabpils Dolomīts appear on different deposits. Do not merge with LVA0036.'),
 35:('B2228','Sienāži names DSG Invest. Verify its relationship to DSG Karjeri for this site and year.'),
 37:('B2274','Rītupes names SAULKALNE S. Seek evidence tying the named operator to that holder.'),
 40:('B2642','Mežiņi has other holders. Check DSG Karjeri operating rights and dates.'),
 41:('B2411','Vecdiļļas - 1 has other holders. The yearbook also mentions Sienazi. Check parcel numbers.')
}
placements={f'LVA{i:04}':f'LV-{i}' for i in matches}
products={'Dolomīts':'Dolomite','Kaļķakmens':'Limestone','Kūdra':'Peat','Smilts-grants':'Sand and gravel, construction','Māls':'Clays'}
def sha(name):
    return hashlib.sha256(Path(name).read_bytes()).hexdigest()

def notes():
    return {f'LVA{i:04}':row[-1] for i,row in {**matches,**pending}.items()}

def inset(out,x,y):
    """Project both full administrative shapes into a north-up 220 px drawing."""
    left,bottom,right,top=(min(s.bounds[0] for s in out),min(s.bounds[1] for s in out),
                           max(s.bounds[2] for s in out),max(s.bounds[3] for s in out))
    scale=196/max(right-left,top-bottom)
    def xy(x,y):
        return [round(110+(x-(left+right)/2)*scale,2),round(110-(y-(bottom+top)/2)*scale,2)]
    def paths(multi):
        return [[xy(*p) for p in ring.coords] for poly in multi.geoms
                for ring in [poly.exterior,*poly.interiors]]
    return dict(marker=xy(x,y),licence=paths(out[0]),limit=paths(out[1]),
                metres=round(196/scale),overlap=round(100*out[0].intersection(out[1]).area/out[0].union(out[1]).area,2))

def register(put,table,entries):
    import pyogrio,shapely as sh,pyproj
    for n in (1,3,4):
        cat=json.loads(Path(f'lv-meta{n}.json').read_bytes())['result']
        assert cat['license_title']=='CC0 1.0'
        if n==4:
            assert any(d['url']==INPUTS['lv-units.zip'] and d['size']==Path('lv-units.zip').stat().st_size for d in cat['resources'])
        else:
            assert any(d['url']==INPUTS['lv-licencu_apjomi.json'].split('?')[0] for d in cat['resources'])
    path=Path('lv-units.zip').resolve()
    with zipfile.ZipFile(path) as z:
        layer,=[s for s in z.namelist() if s.endswith('.shp')]
    meta,_,shapes,cols=pyogrio.raw.read('/vsizip/'+path.as_posix()+'/'+layer)
    assert meta['crs']=='EPSG:3059' and len(shapes)==592
    units=sh.from_wkb(shapes)
    tr=pyproj.Transformer.from_crs(4326,3059,always_xy=True)
    back=pyproj.Transformer.from_crs(3059,4326,always_xy=True)
    features={};audit=[]
    for kind,name,num in [('licence','lv-licencu_apjomi.json',504),('limit','lv-limitu_apjomi.json',3960)]:
        data=json.loads(Path(name).read_bytes())
        assert data['numberMatched']==len(data['features'])==num
        assert data['crs']['properties']['name'].endswith('::4326')
        digest=sha(name)
        for i,f in enumerate(data['features'],1):
            a=f['properties'];s=sh.geometry.shape(f['geometry'])
            k=kind,a['id']
            assert k not in features and f['id'].endswith('.'+str(k[1])) and not s.is_empty
            in_range=sh.box(20,55,29,59).covers(s)
            assert in_range or k==('limit',192157)
            # No names of private individuals or unreviewed ownership assertions.
            row=dict(kind=kind,feature=f['id'],document_id=a.get('licence_id',a.get('limits_id')),
                     deposit=a['numurs'],name=a['nosaukums'],part=a['dalas_id'],material=a['izrakteni'],
                     category=a['kategorija'],start=a['sakuma_datums'],end=a['beigu_datums'],
                     valid_flag=a['ir_derigs'],geometry_valid=s.is_valid,in_broad_range=in_range,
                     west=s.bounds[0],south=s.bounds[1],east=s.bounds[2],north=s.bounds[3],
                     selected_for='',company='',selected_wkt='',file=name,ordinal=i,version=data['timeStamp'],sha256=digest)
            audit.append(row)
            features[k]=(a,s,row)
    assert sum(not r['geometry_valid'] for r in audit)==32 and len({r['deposit'] for r in audit})==1352
    lv={int(r['facility'][3:]):r for r in entries if r['code']=='LV'}
    assert len(lv)==33 and set(lv)==matches.keys()|pending.keys() and matches.keys().isdisjoint(pending)
    reviews=[]
    for i,v in sorted(lv.items()):
        base=dict(facility=v['facility'],entry=v['entry'],record=v['record'],name=v['name'],site=v['site'])
        if i in pending:
            leads,note=pending[i]
            reviews.append(dict(**base,deposit=leads,note=note))
            continue
        code,lic,lim,reg,material,town,parish,note=matches[i]
        assert products[material] in (v['form'],v['commodity'])
        out=[]
        for kind,num in [('licence',lic),('limit',lim)]:
            a,geom,row=features[kind,num]
            assert a['numurs']==code and a['izrakteni']==material and a['adresats_nosaukums'].endswith(reg)
            assert geom.is_valid and row['in_broad_range'] and not row['selected_for']
            assert a['sakuma_datums']<='2024.01.01' and a['beigu_datums']>='2024.12.31'
            row.update(selected_for=v['facility'],company=a['adresats_nosaukums'],selected_wkt=sh.to_wkt(geom,rounding_precision=-1))
            out.append(sh.transform(geom,tr.transform,interleaved=False))
        b=features['licence',lic][0]
        assert a['nosaukums']==b['nosaukums']
        common=out[0].intersection(out[1])
        assert common.area>0,(i,lic,lim)
        j,=[j for j in range(len(units)) if (cols[1][j],cols[4][j])==(parish+' pagasts',town+' novads')]
        unit=units[j]
        share=common.intersection(unit).area/common.area
        assert share>.9,(i,share)
        centre=max(sh.get_parts(common),key=lambda s:s.area).representative_point()
        x,y=map(lambda n:round(n,6),back.transform(centre.x,centre.y))
        assert unit.contains(sh.Point(*tr.transform(x,y)))
        assert all(features[k][1].contains(sh.Point(x,y)) for k in [('licence',lic),('limit',lim)])
        label=('Caunes · ' if i==2 else '')+a['nosaukums']
        locator=f'LVĢMC {code} · licence feature {lic} · limit feature {lim}'
        item=dict(**base,deposit=code,note=note,local_name=label,holder=a['adresats_nosaukums'],material=material,
                  licence=lic,limit=lim,licence_dates=b['sakuma_datums']+' – '+b['beigu_datums'],
                  limit_dates=a['sakuma_datums']+' – '+a['beigu_datums'],unit=cols[0][j],
                  parish=cols[1][j],municipality=cols[4][j],parish_share=round(share,5),longitude=x,latitude=y,
                  support=INPUTS['lv-schwenk.pdf']+'#page=67' if i in (2,39) else '')
        reviews.append(item)
        put(v['site'],'LV',x,y,'Latvia',cols[4][j],label,'Assumed active · USGS yearbook 2024',
            products[material],'','','https://data.gov.lv/dati/dataset/zemes-dzilu-izmantosanas-licences-derigo-izraktenu-ieguvei',
            material,file='lv-licencu_apjomi.json',locator=locator,position='Inside licence and extraction limit. Pit footprint unknown.',
            lv=item,lvMap=inset(out,*tr.transform(x,y)),locality=cols[1][j])
    table('Vugg-Latvia-areas.csv',audit)
    table('Vugg-Latvia.csv',reviews)
    assert {r['facility']:r['note'] for r in reviews}==notes()
