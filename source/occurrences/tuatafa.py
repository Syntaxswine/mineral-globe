"""Replay the two Tuatafa location plans. This review never adds working markers.

From source/occurrences run python tuatafa.py [--write] with the two
fingerprinted files described in Vugg-Coasts.md. Pixel selections are manual.
"""
import csv
import io
import json
import sys
from hashlib import sha256
from pathlib import Path

import numpy as np
import pypdfium2 as pdf
from pyproj import Transformer
from shapely.geometry import Point, Polygon, shape

ORIGINAL = 'https://www.wallis-et-futuna.gouv.fr/content/download/10528/68412/file/JOWF%2520N%25C2%25B0%2520576%2520du%252031%2520Mai%25202021%2520ERRATUM.pdf'
DIGEST = 'bfc9e8400b01daf829815de0aed521fbebae68ccdb1c2e48c87eeeea752fe96b'
LAND = '015702f68d17a38520a586dc10db1e8775c05fd30065594666dd2e8cca8127c5'
# First two controls lie on the NW headland. Pixel origin at upper left.
# Columns are 0-based ring vertex, quarry x/y at p26, processing x/y at p28.
NORTH = [
    (0,38,92,42,48), (4,24,101,28,56), (8,10,130,14,86),
    (15,14,146,18,102), (22,4,175,7,131), (23,4,190,6,148),
    (665,238,185,236,154), (679,204,188,209,156), (697,181,136,185,95),
    (709,154,139,157,99), (712,144,149,147,112), (719,121,143,122,102),
    (738,71,103,75,60),
]
# Less certain matches farther down the west coast. Include as a stress test.
WEST = [
    (55,81,377,80,361), (72,86,421,86,408), (99,127,447,127,442),
    (104,153,446,154,442), (114,152,468,152,467),
]
PLANS = {
    26: ((718,486), 'cf85fb339c9173553d553650b5896fa2610ce8c395021fb4ef6b98eabe3e78d7'),
    28: ((721,492), '31e3e6ce957543ad5c28e6e24d276633ab30788ec13fc0a942ace26a15c846d8'),
}
FEATURES = [
    (26, '2021-525', 'quarry', 174,161),
    (28, '2021-526', 'quarry repeated', 178,124),
    (28, '2021-526', 'processing', 277,177),
]


def source():
    raw = Path('cores27/wf576.pdf').read_bytes()
    assert sha256(raw).hexdigest() == DIGEST
    doc = pdf.PdfDocument(raw)
    for n, (size, digest) in PLANS.items():
        # Duplicate image objects on the same page have the same pixels.
        page = doc[n-1]
        images = list(page.get_objects(filter=[pdf.raw.FPDF_PAGEOBJ_IMAGE]))
        assert images
        for obj in images:
            assert tuple(obj.get_px_size()) == size
            assert sha256(obj.get_data()).hexdigest() == digest
    def words(n):
        p = doc[n-1]
        return ' '.join(p.get_textpage().get_text_bounded().split())
    assert '2021-525' in words(23) and '2021-526' in words(26)
    assert 'ALENATO FUTUNA' in words(24) and 'TUATAFA' in words(24)
    assert 'basalte' in words(24) and '15 000 m' in words(24)
    assert 'chaque mois' in words(25) and '7 jours' in words(25)
    assert 'criblage, concassage et stockage' in words(26)
    for n in (24,27):
        assert all(t in words(n) for t in ('7 ha', '5 ans', '75 000 m', '207 kW'))
    coast = Path('cores27/wf.json').read_bytes()
    assert sha256(coast).hexdigest() == LAND
    islands = shape(json.loads(coast)['features'][0]['geometry'])
    futuna, = [z for z in islands.geoms if z.bounds[0] < -178.18 and z.area > .001]
    grid = Transformer.from_crs(4326,32701,always_xy=True)
    vertices = np.array([grid.transform(*xy[:2]) for xy in futuna.exterior.coords])
    assert len(vertices) == 748
    return vertices


def estimate(nodes, page, marks, target_pixel):
    data = np.array(marks)
    g = nodes[data[:,0]]
    col = 1 if page == 26 else 3
    px = data[:,col:col+2]
    a = np.column_stack((px, np.ones(len(px))))
    target = np.array(target_pixel)
    def fit(mask):
        m, _, rank, _ = np.linalg.lstsq(a[mask], g[mask], rcond=None)
        assert rank == 3
        return m
    m = fit(slice(None))
    error = np.linalg.norm(a@m-g,axis=1)
    result = target@m
    loo = max(np.linalg.norm(target@fit(np.arange(len(a)) != i)-result) for i in range(len(a)))
    printed = px * np.array([12,-12])
    shifted = printed + (g-printed).mean(axis=0)
    return (result, *np.linalg.norm(m[:2],axis=1), np.sqrt(np.mean(error**2)),
            max(error), loo, np.sqrt(np.mean(np.sum((shifted-g)**2,axis=1))))


def review():
    nodes = source()
    island = Polygon(nodes)
    geographic = Transformer.from_crs(32701,4326,always_xy=True)
    output = io.StringIO()
    w = csv.writer(output, lineterminator='\n')
    w.writerow('order,role,x_px,y_px,controls,trial_e_32701,trial_n_32701,trial_lon,trial_lat,x_m_px,y_m_px,rms_m,max_residual_m,max_omit_one_shift_m,translated_12m_px_rms_m,inside_land,decision,page_url,pdf_sha256'.split(','))
    for controls in (NORTH, NORTH+WEST):
        positions = []
        for page, number, role, x, y in FEATURES:
            pos, *errors = estimate(nodes, page, controls, [x,y,1])
            positions.append(pos)
            lon, lat = geographic.transform(*pos)
            w.writerow([number,role,x,y,len(controls),*map(round,pos),round(lon,5),round(lat,5),
                        *(round(d,1) for d in errors),island.contains(Point(pos)),
                        'permit only / approximate / outside inventory',ORIGINAL+'#page='+str(page),DIGEST])
        repeat = np.linalg.norm(positions[0]-positions[1])
        sep = np.linalg.norm(positions[1]-positions[2])
        print(f'{len(controls)} controls, repeat offset {repeat:.1f} m, same-sheet separation {sep:.1f} m')
        assert repeat < 50 and 1500 < sep < 2000
    return output.getvalue()


if __name__ == '__main__':
    result = review()
    target = Path('../../Vugg-Tuatafa-review.csv')
    if sys.argv[1:] == ['--write']:
        target.write_bytes(result.encode('utf-8-sig'))
    else:
        assert not sys.argv[1:]
    assert result == target.read_text(encoding='utf-8-sig')
