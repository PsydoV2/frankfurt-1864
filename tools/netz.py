"""Kleine Geometrie-Bibliothek: sammelt Dreiecke je Material, UV in Metern."""
import numpy as np, math
import mapbox_earcut as earcut
from shapely.geometry import Polygon, box
from shapely.prepared import prep

class Netz:
    def __init__(s): s.m = {}
    def add(s, mat, P, UV, I):
        a = s.m.setdefault(mat, dict(P=[], U=[], I=[], n=0))
        a['P'].append(np.asarray(P, 'f8').reshape(-1, 3)); a['U'].append(np.asarray(UV, 'f8').reshape(-1, 2))
        a['I'].append(np.asarray(I, 'i8').reshape(-1, 3) + a['n']); a['n'] += len(a['P'][-1])
    def quad(s, a, b, c, d, mat, cell=1.6, uv=None):
        """a,b unten, c,d oben, von aussen gegen den Uhrzeigersinn. uv=(u0,v0,u1,v1) oder Meter."""
        a, b, c, d = (np.asarray(q, 'f8') for q in (a, b, c, d))
        w, h = max(np.linalg.norm(b - a), np.linalg.norm(c - d)), max(np.linalg.norm(d - a), np.linalg.norm(c - b))
        if w < 1e-4 or h < 1e-4: return
        nu, nv = max(1, math.ceil(w / cell)), max(1, math.ceil(h / cell))
        u, v = np.meshgrid(np.linspace(0, 1, nu + 1), np.linspace(0, 1, nv + 1)); u, v = u.ravel()[:, None], v.ravel()[:, None]
        P = (a * (1 - u) + b * u) * (1 - v) + (d * (1 - u) + c * u) * v
        if uv is None:
            o = (a[0] + a[1]) if abs(b[2] - a[2]) < 1e-6 else 0
            uv = (o, a[2], o + w, a[2] + h)
        U = np.hstack([uv[0] + (uv[2] - uv[0]) * u, uv[1] + (uv[3] - uv[1]) * v])
        i = (np.arange(nv)[:, None] * (nu + 1) + np.arange(nu)[None]).ravel(); k = nu + 1
        s.add(mat, P, U, np.vstack([np.c_[i, i + 1, i + k + 1], np.c_[i, i + k + 1, i + k]]))
    def flaeche(s, poly, z, mat, cell=None, unten=False, uv=None):
        """Waagrechte/geneigte Flaeche ueber Polygon; z(x,y) Funktion oder Zahl."""
        if poly.is_empty: return
        zf = z if callable(z) else (lambda x, y: np.full_like(x, z))
        uvf = uv or (lambda x, y: (x, y))
        for g in getattr(poly, 'geoms', [poly]):
            if g.geom_type != 'Polygon' or g.area < .01: continue
            teile = [g]
            if cell:
                x0, y0, x1, y1 = g.bounds; pg = prep(g); teile = []
                for x in np.arange(math.floor(x0 / cell) * cell, x1, cell):
                    for y in np.arange(math.floor(y0 / cell) * cell, y1, cell):
                        b = box(x, y, x + cell, y + cell)
                        if pg.contains(b): teile.append(b)
                        elif pg.intersects(b):
                            t = g.intersection(b); teile += [q for q in getattr(t, 'geoms', [t]) if q.geom_type == 'Polygon' and q.area > 1e-3]
            for t in teile:
                R = [np.asarray(t.exterior.coords)[:-1]] + [np.asarray(r.coords)[:-1] for r in t.interiors]
                V = np.vstack(R)[:, :2]; I = earcut.triangulate_float64(V, np.cumsum([len(r) for r in R]).astype('u4')).reshape(-1, 3)
                if not len(I): continue
                A = V[I]; f = np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]) if False else (A[:, 1, 0] - A[:, 0, 0]) * (A[:, 2, 1] - A[:, 0, 1]) - (A[:, 1, 1] - A[:, 0, 1]) * (A[:, 2, 0] - A[:, 0, 0])
                I = np.where(((f < 0) != unten)[:, None], I[:, ::-1], I)
                x, y = V[:, 0], V[:, 1]; s.add(mat, np.c_[x, y, zf(x, y)], np.c_[uvf(x, y)], I)
    def quader(s, f, s0, s1, t0, t1, z0, z1, mat, hinten=False, unten=True, cell=9):
        """Kiste im Wandsystem f(s, t, z): s entlang der Wand, t nach aussen."""
        p = lambda a, b, c: f(a, b, c)
        s.quad(p(s0, t1, z0), p(s1, t1, z0), p(s1, t1, z1), p(s0, t1, z1), mat, cell)
        s.quad(p(s0, t0, z0), p(s0, t1, z0), p(s0, t1, z1), p(s0, t0, z1), mat, cell)
        s.quad(p(s1, t1, z0), p(s1, t0, z0), p(s1, t0, z1), p(s1, t1, z1), mat, cell)
        s.quad(p(s0, t1, z1), p(s1, t1, z1), p(s1, t0, z1), p(s0, t0, z1), mat, cell)
        if unten: s.quad(p(s0, t0, z0), p(s1, t0, z0), p(s1, t1, z0), p(s0, t1, z0), mat, cell)
        if hinten: s.quad(p(s1, t0, z0), p(s0, t0, z0), p(s0, t0, z1), p(s1, t0, z1), mat, cell)
    def prisma(s, pts, z0, z1, mat, deckel=None, cell=1.8):
        for a, b in zip(pts, pts[1:] + pts[:1]): s.quad((*a, z0), (*b, z0), (*b, z1), (*a, z1), mat, cell)
        if deckel: s.flaeche(Polygon(pts), z1, deckel)
    def stumpf(s, p0, z0, p1, z1, mat, cell=1.8):
        n = len(p0)
        for i in range(n):
            j = (i + 1) % n; s.quad((*p0[i], z0), (*p0[j], z0), (*p1[j], z1), (*p1[i], z1), mat, cell)
    def drehkoerper(s, x, y, prof, mat, n=12, dreh=0):
        R = lambda r: [(x + r * math.cos(dreh + 2 * math.pi * i / n), y + r * math.sin(dreh + 2 * math.pi * i / n)) for i in range(n)]
        for (r0, z0), (r1, z1) in zip(prof, prof[1:]): s.stumpf(R(max(r0, .002)), z0, R(max(r1, .002)), z1, mat)

def wand(p, q):
    """Koordinatensystem einer Wandkante (Polygon gegen den Uhrzeigersinn)."""
    p, q = np.asarray(p, 'f8'), np.asarray(q, 'f8'); L = float(np.linalg.norm(q - p)); t = (q - p) / L; n = np.array([t[1], -t[0]])
    return (lambda s, a, z: (*(p + t * s + n * a), z)), L, t, n
