"""Liest data/*.txt und liefert ueberschneidungsfreie Grundrisse."""
import pathlib, math, random
from shapely.geometry import Polygon, LineString, box
from shapely import affinity
from shapely.ops import unary_union
ROOT = pathlib.Path(__file__).resolve().parent.parent
P = lambda s: [tuple(map(float, q.split(','))) for q in s.split()]
rows = lambda f: [[c.strip() for c in l.split('|')] for l in open(ROOT / 'data' / f, encoding='utf8') if l.strip() and l[0] != '#']

def haeuser():
    out, belegt = [], []
    for adr, name, g, dach, stil, pts in rows('haeuser.txt'):
        pts = P(pts); poly = Polygon(pts)
        if not poly.is_valid: raise SystemExit(f'ungueltig: {adr} {name}')
        out.append(dict(adr=adr, name=name, g=int(g), dach=dach, stil=stil, poly=poly, front=(pts[0], pts[1]), fern=False))
    U = unary_union([h['poly'] for h in out]).buffer(.05, join_style=2)
    rnd = random.Random(1864)
    for g, w, pts in rows('umgebung.txt'):
        pts = P(pts); w = float(w); poly = Polygon(pts).buffer(0).difference(U)
        a = math.degrees(math.atan2(pts[1][1] - pts[0][1], pts[1][0] - pts[0][0]))
        R = affinity.rotate(poly, -a, origin=pts[0]); x0, y0, x1, y1 = R.bounds
        y = y0
        while y < y1:
            d = 11 + rnd.random() * 3; x = x0
            while x < x1:
                b = w * (.8 + .4 * rnd.random()); c = R.intersection(box(x, y, x + b, y + d)); x += b
                for q in getattr(c, 'geoms', [c]):
                    if q.geom_type == 'Polygon' and q.area > 18:
                        q = affinity.rotate(q, a, origin=pts[0]).simplify(.1)
                        u = (math.cos(math.radians(a)), math.sin(math.radians(a))); c0 = q.centroid
                        out.append(dict(adr='', name='', g=int(g) + rnd.choice([-1, 0, 0]), dach=rnd.choice('GGT'), stil='s', poly=q,
                                        front=((c0.x, c0.y), (c0.x + u[0], c0.y + u[1])), fern=True))
            y += d
        U = U.union(poly.buffer(.05))
    return out

if __name__ == '__main__':
    import cv2, numpy as np, georef
    E0, E1, N0, N1, s = -260, -105, -118, 48, 10
    im = georef.mosaic(E0, E1, N0, N1, s, grid=False, suppl=True); H = haeuser()
    ov = im.copy(); px = lambda q: np.int32([[(x - E0) * s, (N1 - y) * s] for x, y in q])
    for h in H: cv2.fillPoly(ov, [px(h['poly'].exterior.coords)], (90, 90, 220) if not h['fern'] else (200, 160, 90))
    im = cv2.addWeighted(ov, .3, im, .7, 0)
    for h in H:
        cv2.polylines(im, [px(h['poly'].exterior.coords)], True, (0, 0, 255), 1)
        if not h['fern']: cv2.line(im, *map(tuple, px(h['front']).tolist()), (0, 170, 0), 3)
    A = [h for h in H if not h['fern']]
    for i, a in enumerate(A):
        for b in A[:i]:
            o = a['poly'].intersection(b['poly']).area
            if o > 1.5: print('Ueberlappung', a['adr'], '/', b['adr'], round(o, 1), 'm2')
    print(len(A), 'Haeuser belegt,', len(H) - len(A), 'Umgebung'); cv2.imwrite(str(ROOT / 'cache/check.jpg'), im)
