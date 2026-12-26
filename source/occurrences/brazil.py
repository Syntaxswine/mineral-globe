"""SGB mineral occurrences with working evidence. Each link is to a station."""
import datetime
import json
import re
import unicodedata
from collections import Counter
from pathlib import Path

import pyogrio
import pyproj
import shapely as sh

D=Path('brazil')
SERVICE='https://geoportal.sgb.gov.br/server/rest/services/geologia/ocorrencias/MapServer/0'
FACES={'Mina':'mine exposure','Frente de lavra':'working face','Pedreira':'quarry',
       'Caixa de empréstimo':'borrow pit'}
FLUIDS={'Gás natural','Petróleo','Água mineral','Água termal','Óleo'}
OFFSITE=re.compile(r'estrada|pr[oó]xim|caminho|acesso|vizinh|ao lado|rodovia|adjacente| km|\b\d+\s*(km|m)\b|margem|^folha |^sw de minas|^br[ -]\d|^trilha|^ponte',re.I)

def read(path):
    return json.loads(path.read_bytes())

def inventory():
    features=[]
    for path in sorted(D.glob('sgb-[0-9]*.json')):
        obj=read(path)
        assert obj['spatialReference']['wkid']==4326 and not obj.get('exceededTransferLimit')
        for f in obj['features']:
            a=f['attributes']
            assert a['DATUM']=='WGS84' and all(abs(f['geometry'][k.lower()]-a[k])<1e-8 for k in 'XY')
            assert a['SITUACAO_MINA']==a['SITUACAO_GARIMPO']
            features.append(dict(a,file=path.as_posix()))
    ids=read(D/'sgb-ids.json')['objectIds']
    assert len(features)==len(set(ids))==read(D/'sgb-count.json')['count']==36484
    assert sorted(ids)==[a['OBJECTID'] for a in features]
    assert len({a['ID_OCORRENCIA'] for a in features})==len(ids)
    return features

def norm(t):
    return re.sub('[^a-z0-9]','',unicodedata.normalize('NFKD',(t or '').casefold()))

def municipalities(records):
    info,_,wkb,columns=pyogrio.raw.read(str(D/'BR_Municipios_2024.zip'),
        columns=['CD_MUN','NM_MUN','SIGLA_UF'])
    assert info['crs']=='EPSG:4674' and len(wkb)==5573
    code,name,uf=columns
    tr=pyproj.Transformer.from_crs(4326,4674,always_xy=True)
    x,y=tr.transform(*zip(*[(a['X'],a['Y']) for a in records]))
    hits=sh.STRtree(sh.from_wkb(wkb)).query(sh.points(x,y),predicate='within')
    matches=[[] for _ in records]
    for i,j in zip(*hits):
        matches[i].append((code[j],name[j],uf[j]))
    return [v[0] if len(v)==1 else ('','','') for v in matches]

def decision(a,place):
    econ=a['STATUS_ECONOMICO']
    face=a['TIPO_AFLORAMENTO']
    if econ not in ('Mina','Garimpo'):
        if face not in FACES:return 'outside selection'
        return 'working exposure, economic class '+econ
    if face and face not in FACES:return 'other exposure'
    subs=set((a['SUBSTANCIAS'] or '').split(', '))
    if subs & FLUIDS:return 'water or hydrocarbon'
    if 'Amerício' in subs:return 'unexpected commodity, verify'
    method=a['METODO_GEOPOSICIONAMENTO']
    if method.startswith('Ponto qualquer'):return 'arbitrary title point'
    if not method.startswith(('GPS','Levantamento')):return 'uncertain positioning'
    if OFFSITE.search(a['TOPONIMIA']):return 'review place description'
    if not place[0]:return 'no unique IBGE containment'
    if place[2]!=a['UF']:return 'state missing or differs'
    if norm(place[1])!=norm(a['MUNICIPIO']):return 'municipality differs'
    return 'mapped exposure' if face else 'mapped proxy'

def screen():
    records=inventory()
    candidates=[a for a in records if a['STATUS_ECONOMICO'] in ('Mina','Garimpo') or a['TIPO_AFLORAMENTO'] in FACES]
    return [(a,p,decision(a,p)) for a,p in zip(candidates,municipalities(candidates))]

if __name__=='__main__':
    rows=screen()
    print(len(rows),Counter(r for a,p,r in rows))
    mapped=[a for a,p,r in rows if r.startswith('mapped')]
    print(len(mapped),Counter(a['UF'] for a in mapped),Counter(a['TIPO_AFLORAMENTO'] for a in mapped))
    print(Counter(a['STATUS_ECONOMICO'] for a in mapped),Counter(a['SITUACAO_MINA'] for a in mapped))
    print(sum(not a['SUBSTANCIAS'] for a in mapped),len(set((a['X'],a['Y']) for a in mapped)))
    print([(a['ID_OCORRENCIA'],p,r) for a,p,r in rows if a['ID_OCORRENCIA'] in [70833,70835,12331]])

# English search equivalents only. The survey's SUBSTANCIAS remain on each card.
TERMS=dict(t.split('=') for t in """Ouro=Gold|Argila=Clay|Calcário=Limestone|Granito=Granite|Areia=Sand|Rocha ornamental=Dimension stone|Brita=Crushed stone|Ferro=Iron|Manganês=Manganese|Mármore=Marble|Saibro=Weathered aggregate|Cascalho=Gravel|Tungstênio=Tungsten|Arenito=Sandstone|Gnaisse=Gneiss|Feldspato=Feldspar|Basalto=Basalt|Caulim=Kaolin|Estanho=Tin|Quartzito=Quartzite|Diamante=Diamond|Quartzo=Quartz|Dolomito=Dolostone|Bário=Barium|Tântalo=Tantalum|Gipsita=Gypsum|Ardósia=Slate|Calcário dolomítico=Dolomitic limestone|Cromo=Chromium|Água marinha=Aquamarine|Berílio=Beryllium|Alumínio=Aluminum|Flúor=Fluorine|Diatomita=Diatomite|Ágata=Agate|Albita=Albite|Alexandrita=Alexandrite|Amazonita=Amazonite|Ametista=Amethyst|Amianto=Asbestos|Antimônio=Antimony|Apatita=Apatite|Asbesto=Asbestos|Bentonita=Bentonite|Calcedônia=Chalcedony|Calcita=Calcite|Carvão mineral=Coal|Chumbo=Lead|Cianita=Kyanite|Citrino=Citrine|Cobre=Copper|Crisoberilo=Chrysoberyl|Córindon=Corundum|Enxofre=Sulfur|Esmeralda=Emerald|Espodumênio=Spodumene|Esteatito (Pedra-sabão)=Soapstone|Fosfato=Phosphate|Fósforo=Phosphorus|Grafita=Graphite|Granada=Garnet|Ilmenita=Ilmenite|Lítio=Lithium|Magnesita=Magnesite|Molibdênio=Molybdenum|Muscovita=Muscovite|Nióbio=Niobium|Níquel=Nickel|Opala=Opal|Pegmatito=Pegmatite|Pirita=Pyrite|Platina=Platinum|Prata=Silver|Quartzo rosa=Rose quartz|Quartzo fumê=Smoky quartz|Quartzo hialino (Cristal de rocha)=Rock crystal|Rutilo=Rutile|Salgema=Rock salt|Scheelita=Scheelite|Seixo (Material para construção civil)=Aggregate|Serpentinito=Serpentinite|Talco=Talc|Terras raras=Rare earths|Titânio=Titanium|Topázio=Topaz|Turfa=Peat|Turmalina=Tourmaline|Urânio=Uranium|Vermiculita=Vermiculite|Xisto=Schist|Zinco=Zinc|Zircônio=Zirconium""".split('|'))

def register(put,table):
    rows=screen()
    selected=[(a,p,reason) for a,p,reason in rows if reason.startswith('mapped')]
    assert len(selected)==8596 and len(rows)==13657
    points=Counter((a['X'],a['Y']) for a,_,_ in selected)
    audit=[]
    states=Counter()
    for a,(code,town,state),reason in rows:
        n=a['ID_OCORRENCIA']
        mapped=reason.startswith('mapped')
        site=f'SGB-{n}' if mapped else ''
        x,y=a['X'],a['Y']
        economic=a['STATUS_ECONOMICO']
        activity=a['SITUACAO_MINA'] or ''
        face=a['TIPO_AFLORAMENTO'] or ''
        method=a['METODO_GEOPOSICIONAMENTO']
        raw=a['SUBSTANCIAS'] or ''
        date=datetime.datetime.fromtimestamp(a['DATA_CADASTRO']/1000,datetime.timezone.utc).date().isoformat()
        audit.append(dict(site=site,decision=reason,occurrence=n,station=a['ID_AFLORAMENTO'],
            field=(a['NUMERO_CAMPO'] or '').strip(),registered_utc=date,classification=economic,
            exposure=face,activity=activity,substances=raw,position_method=method,
            longitude_WGS84=x,latitude_WGS84=y,municipality=a['MUNICIPIO'] or '',uf=a['UF'] or '',
            IBGE_2024=code,polygon_name=town,polygon_uf=state,
            mapped_at_same_xy=points[x,y],objectid=a['OBJECTID'],file=a['file']))
        if not mapped:continue
        states[state]+=1
        name=' '.join(a['TOPONIMIA'].split())
        if norm(name) in ('','naoconsta','semtoponimia','semnome','naoinformado') or len(name)>85:
            name=f'{town} · {economic} {n}'
        material=', '.join(TERMS.get(t,t) for t in raw.split(', '))
        field=a['NUMERO_CAMPO'] or ''
        locator=f"SGB · occurrence {n} · station {a['ID_AFLORAMENTO']}"+(' · '+field if field.strip() else '')
        url=SERVICE+'/query?where=ID_OCORRENCIA%3D'+str(n)+'&outFields=ID_OCORRENCIA,ID_AFLORAMENTO,NUMERO_CAMPO,TOPONIMIA,MUNICIPIO,UF,STATUS_ECONOMICO,TIPO_AFLORAMENTO,SITUACAO_MINA,SUBSTANCIAS,METODO_GEOPOSICIONAMENTO,X,Y,DATUM&f=html'
        label={'Ativo(a)':'active at entry','Inativo(a)':'inactive at entry','':'activity unknown'}[activity]
        put(site,'SGB',x,y,'Brazil',town+' · '+state,name,economic+' · '+label,material,'',
            FACES.get(face,'Occurrence proxy'),url,raw,file=a['file'],locator=locator,
            position=method,dated=date,project=a['PROJETO'] or '',rocks=a['ROCHAS_HOSPEDEIRAS'] or '',
            br=dict(ibge=code,face=face,activity=activity,shared=points[x,y],sheet=a['CODIGO_FOLHA'] or ''))
    table('Vugg-Brazil-stations.csv',audit)
    from brazil_fluids import studies
    return dict(states=dict(sorted(states.items())),decisions=Counter(r['decision'] for r in audit),**studies(table))
