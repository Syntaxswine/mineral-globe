"""Frozen input names for the second review of Spanish positions and the Swedish and French additions."""
INPUTS = {
    "es-ign.xml": "https://www.ign.es/atom/dataset_feeds/lin_lim_mun.es.xml",
    "es-ign.zip": "https://centrodedescargas.cnig.es/CentroDescargas/documentos/atom/au/lineas_limite_gml.zip",
    "igme-sheets.json": "https://mapas.igme.es/gis/rest/services/Referencias/IGME_Hojas50_WGS84/MapServer?f=json",
    "hojas-count.json": "https://mapas.igme.es/gis/rest/services/Referencias/IGME_Hojas50_WGS84/MapServer/0/query?where=1%3D1&returnCountOnly=true&f=json",
    "hojas0.json": "https://mapas.igme.es/gis/rest/services/Referencias/IGME_Hojas50_WGS84/MapServer/0/query?where=FID%3C600&outFields=FID,NUM,BIS,NOMBRE&outSR=4326&returnGeometry=true&f=json",
    "hojas1.json": "https://mapas.igme.es/gis/rest/services/Referencias/IGME_Hojas50_WGS84/MapServer/0/query?where=FID%3E%3D600&outFields=FID,NUM,BIS,NOMBRE&outSR=4326&returnGeometry=true&f=json",
    "sgu.zip": "https://resource.sgu.se/data/oppnadata/malmer-anrikningsverk/malmer-anrikningsverk.zip",
    "sgu-data.json": "https://api.sgu.se/oppnadata/malmer-anrikningsverk/ogc/features/v1/collections/malmer/items?limit=1000&f=json",
    "sgu-refs.json": "https://api.sgu.se/oppnadata/malmer-anrikningsverk/ogc/features/v1/collections/referenser/items?limit=5000&f=json",
    "regso-5630401.json": "https://geodata.scb.se/geoserver/stat/wfs?service=wfs&version=1.1.0&request=GetFeature&typeName=stat%3ARegSO_2025&srsName=EPSG%3A3006&outputFormat=application%2Fjson&bbox=614244,6452158,614254,6452168,EPSG%3A3006",
    "regso-22810401.json": "https://geodata.scb.se/geoserver/stat/wfs?service=wfs&version=1.1.0&request=GetFeature&typeName=stat%3ARegSO_2025&srsName=EPSG%3A3006&outputFormat=application%2Fjson&bbox=627238,6925901,627248,6925911,EPSG%3A3006",
    "regso-22840701.json": "https://geodata.scb.se/geoserver/stat/wfs?service=wfs&version=1.1.0&request=GetFeature&typeName=stat%3ARegSO_2025&srsName=EPSG%3A3006&outputFormat=application%2Fjson&bbox=684307,6992183,684317,6992193,EPSG%3A3006",
    "bretagne.json": "https://www.data.gouv.fr/api/1/datasets/carrieres-actives-definies-par-le-schema-regional-des-carrieres-de-bretagne/",
    "bourgogne.json": "https://www.data.gouv.fr/api/1/datasets/carrieres-en-bourgogne-franche-comte-1/",
    "bourgogne.zip": "https://ckan2.data.arnia-bfc.fr/dataset/3ecc7ae9-a23d-4b08-a7d0-285141f26152/resource/c6920c2a-c717-4978-9aeb-26d313d31047/download/n_carriere_p_r27.zip",
    "bourgogne.ods": "https://ckan2.data.arnia-bfc.fr/dataset/3ecc7ae9-a23d-4b08-a7d0-285141f26152/resource/6ae2b5ab-3c9f-41d4-98c6-78a32a0a6b2f/download/n_carriere_p_r27_dico_attribut_ideo.ods",
    "bretagne.geojson": "https://geobretagne.fr/geoserver/dreal_b/wfs?service=WFS&version=2.0.0&request=GetFeature&typeNames=dreal_b%3ASRCBRE_carrieres_actives&outputFormat=application%2Fjson&srsName=EPSG%3A4326",
    "bretagne-count.xml": "https://geobretagne.fr/geoserver/dreal_b/wfs?service=WFS&version=2.0.0&request=GetFeature&typeNames=dreal_b%3ASRCBRE_carrieres_actives&resultType=hits"
}
