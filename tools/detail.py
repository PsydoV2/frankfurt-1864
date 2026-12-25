"""Baukasten fuer Haeuser in Endqualitaet: Fenster mit Rahmen und Sprossen, Profile, Knaggen, Laeden, Markisen.
Alles in Wandkoordinaten f(s, t, z): s entlang der Wand (von aussen gesehen nach rechts), t nach aussen, z Hoehe in Metern."""
import math, random
import numpy as np
from shapely.geometry import Polygon, box
from shapely.ops import unary_union
from netz import Netz
N = None                                                    # gemeinsames Netz, von ostzeile.py gesetzt

class Wand:
    def __init__(s, p, q):
        s.p, s.q = np.asarray(p, 'f8')[:2], np.asarray(q, 'f8')[:2]; s.L = float(np.linalg.norm(s.q - s.p)); s.r = (s.q - s.p) / s.L; s.n = np.array([s.r[1], -s.r[0]])
    def __call__(s, a, t, z): return (*(s.p + s.r * a + s.n * t), z)
    def inv(s, xy): d = np.asarray(xy, 'f8')[:2] - s.p; return float(d @ s.r), float(d @ s.n)

def vor(f, dt=0, ds=0, dz=0): return lambda s, t, z: f(s + ds, t + dt, z + dz)
def kiste(f, s0, s1, t0, t1, z0, z1, mat, hinten=False, unten=True, cell=3): N.quader(f, s0, s1, t0, t1, z0, z1, mat, hinten, unten, cell)
def versetzt(pts, aus):
    """Viereck, dessen Kanten i um aus[i] nach aussen geschoben sind."""
    n = len(pts); W = [Wand(pts[i], pts[(i + 1) % n]) for i in range(n)]; out = []
    for i in range(n):
        a, b = W[i - 1], W[i]; A = np.array([a.r, -b.r]).T; k = np.linalg.solve(A, (b.p + b.n * aus[i]) - (a.p + a.n * aus[i - 1])); out.append(tuple(a.p + a.n * aus[i - 1] + a.r * k[0]))
    return out

def wandpoly(f, poly, mat, cell=.5, t=0):
    T = Netz(); T.flaeche(poly, 0, 'x', cell)
    if 'x' not in T.m: return
    a = T.m['x']; P = np.vstack(a['P']); I = np.vstack(a['I']); o = f(0, 0, 0); o = o[0] + o[1]
    N.add(mat, [f(x, t, y) for x, y, _ in P], P[:, :2] + [o % 7, 0], I)
def laibung(f, poly, tief, mat):
    c = list(Polygon(poly).exterior.coords); c = c if Polygon(poly).exterior.is_ccw else c[::-1]
    for (a, x), (b, y) in zip(c, c[1:]): N.quad(f(a, 0, x), f(b, 0, y), f(b, -tief, y), f(a, -tief, x), mat, .6)
def platte(f, poly, t0, t1, mat, cell=None):
    """Ausgesaegte Form: Vorderseite bei t1, Rand bis t0 zurueck."""
    for g in getattr(poly, 'geoms', [poly]):
        if g.area < 1e-4: continue
        wandpoly(vor(f, t1), g, mat, cell or 9)
        for R in [g.exterior, *g.interiors]:
            c = list(R.coords); c = c if R.is_ccw == (R is g.exterior or R.coords[:] == g.exterior.coords[:]) else c[::-1]
            for (a, x), (b, y) in zip(c, c[1:]): N.quad(f(a, t0, x), f(b, t0, y), f(b, t1, y), f(a, t1, x), mat, 9)
def profil(f, s0, s1, pts, mat, kappen=True, cell=.8):
    """Gezogenes Profil, pts = (t, z) von unten nach oben."""
    for (t0, z0), (t1, z1) in zip(pts, pts[1:]): N.quad(f(s0, t0, z0), f(s1, t0, z0), f(s1, t1, z1), f(s0, t1, z1), mat, cell)
    if kappen:
        I = [(0, i, i + 1) for i in range(1, len(pts) - 1)]
        for s in (s0, s1): P = [f(s, *q) for q in pts]; N.add(mat, P, pts, I); N.add(mat, P, pts, [i[::-1] for i in I])
def knagge(f, s, b, z, h, aus, mat, zier=True):
    """Geschwungene Konsole: Oberkante z, Hoehe h, Ausladung aus."""
    k = np.linspace(0, 1, 9); pts = [(aus * (.16 + .84 * (x ** 1.7 if x < .5 else 1 - (1 - x) ** 1.4 * .82)), z - h + h * .86 * x) for x in k]; pts = [(0, z - h)] + pts + [(aus * 1.06, z - h * .14), (aus * 1.06, z), (0, z)]
    profil(f, s - b / 2, s + b / 2, pts, mat, cell=9)
    if zier:
        for x in (.3, .52, .74): kiste(f, s - b * .62, s + b * .62, 0, aus * (.2 + .84 * x ** 1.6), z - h + h * .86 * x - .018, z - h + h * .86 * x + .018, mat, cell=9)

def bogenform(s0, s1, z0, z1, art='gerade', stich=.2):
    m, w = (s0 + s1) / 2, (s1 - s0) / 2
    if art == 'gerade': return box(s0, z0, s1, z1)
    if art == 'stich': o = [(m + w * math.cos(a), z1 - stich + stich * math.sin(a)) for a in np.linspace(0, math.pi, 13)]
    if art == 'vorhang':                                     # spaetgotischer Vorhangbogen: drei nach unten haengende Kreisstuecke
        o = []
        for i in (2, 1, 0): c = s0 + (2 * i + 1) * w / 3; o += [(c + w / 3 * x, z1 - stich * (1 - x * x) * (1 if i != 1 else .55)) for x in np.linspace(1, -1, 7)]
    if art == 'korb': o = [(s1, z1 - stich), (s1 - w * .45, z1), (s0 + w * .45, z1), (s0, z1 - stich)]     # drei stumpfe Seiten
    return Polygon([(s0, z0), (s1, z0)] + o)

def fenster(f, s, z, w, h, tief=.09, kaempfer=.66, quer=(1, 2, 1), halb=1, farbe='lack_weiss', beklei='lack_weiss', bb=.1, bank=True, gitter=False, var=0, laib='kalk_weiss', sturz=False):
    """Kreuzstockfenster. quer = Sprossenfelder (senkrecht je Fluegel, Reihen unten, Reihen oben)."""
    a, b, c, d = s - w / 2, s + w / 2, z, z + h; g = vor(f, -tief); laibung(f, box(a, c, b, d), tief, laib); r = .045
    N.quad(g(a, -.01, c), g(b, -.01, c), g(b, -.01, d), g(a, -.01, d), 'zimmer', 9, ((var % 4) / 4 + .004, 0, (var % 4 + 1) / 4 - .004, 1))
    for x0, x1, y0, y1 in ((a, a + r, c, d), (b - r, b, c, d), (a, b, c, c + r * 1.3), (a, b, d - r, d)): kiste(g, x0, x1, -.01, .035, y0, y1, farbe)
    if halb: kiste(g, s - .032, s + .032, -.01, .045, c, d, farbe)
    k = c + h * kaempfer if kaempfer else d
    if kaempfer: kiste(g, a, b, -.01, .055, k - .032, k + .032, farbe)
    sp, u, o = quer; fl = [(a, s), (s, b)] if halb else [(a, b)]
    for x0, x1 in fl:
        for i in range(1, sp): x = x0 + (x1 - x0) * i / sp; kiste(g, x - .011, x + .011, -.01, .018, c, d, farbe, unten=False)
        for lo, hi, n in ((c, k, u), (k, d, o)):
            for i in range(1, n): y = lo + (hi - lo) * i / n; kiste(g, x0, x1, -.01, .018, y - .011, y + .011, farbe)
    if beklei:
        for x0, x1 in ((a - bb, a), (b, b + bb)): kiste(f, x0, x1, 0, .028, c, d + bb, beklei)
        kiste(f, a, b, 0, .028, d, d + bb, beklei); kiste(f, a - bb - .015, a - bb + .02, 0, .045, c, d + bb, beklei); kiste(f, b + bb - .02, b + bb + .015, 0, .045, c, d + bb, beklei); kiste(f, a - bb - .015, b + bb + .015, 0, .05, d + bb - .025, d + bb + .02, beklei)
    if sturz: profil(f, a - bb - .05, b + bb + .05, [(0, d + bb + .02), (.05, d + bb + .03), (.09, d + bb + .09), (.11, d + bb + .12), (0, d + bb + .14)], beklei)
    if bank: profil(f, a - bb - .05, b + bb + .05, [(0, c - .09), (.035, c - .08), (.05, c - .035), (.095, c - .025), (.1, c), (-tief * 0, c + .012)], beklei or farbe)
    if gitter:
        for y in (c + .05, c + .21): kiste(f, a, b, .02, .032, y - .007, y + .007, 'eisen')
        for i in range(1, 10): x = a + w * i / 10; kiste(f, x - .005, x + .005, .022, .03, c + .05, c + .21, 'eisen', unten=False)
        for i in range(4): N.drehkoerper(*f(a + w * (i + .5) / 4, .026, 0)[:2], [(0, c + .1), (.02, c + .13), (0, c + .16)], 'eisen', 4)

def stockwerk(f, L, z0, z1, F, mat, extra=(), cell=.5):
    """Wandflaeche mit Oeffnungen. F: Liste (s, z, b, h, Optionen fuer fenster())"""
    loch = [box(s - w / 2, z, s + w / 2, z + h) for s, z, w, h, *_ in F] + list(extra); p = box(0, z0, L, z1)
    if loch: p = p.difference(unary_union(loch))
    wandpoly(f, p, mat, cell)
    for i, (s, z, w, h, *o) in enumerate(F): fenster(f, s, z, w, h, **{'var': int(abs(s * 7.3 + z * 3.1)) , 'laib': mat if not mat.startswith('schuppen') else 'lack_weiss', **(o[0] if o else {})})

def kassette(f, s0, s1, z0, z1, t, mat, r=.035, tief=.014):
    a = [(s0, z0), (s1, z0), (s1, z1), (s0, z1)]; b = [(s0 + r, z0 + r), (s1 - r, z0 + r), (s1 - r, z1 - r), (s0 + r, z1 - r)]
    for i in range(4): j = (i + 1) % 4; N.quad(f(a[i][0], t, a[i][1]), f(a[j][0], t, a[j][1]), f(b[j][0], t + tief, b[j][1]), f(b[i][0], t + tief, b[i][1]), mat, 9)
    N.quad(f(b[0][0], t + tief, b[0][1]), f(b[1][0], t + tief, b[1][1]), f(b[2][0], t + tief, b[2][1]), f(b[3][0], t + tief, b[3][1]), mat, 9)
def diamant(f, s0, s1, z0, z1, t, mat, h=.05):
    m = f((s0 + s1) / 2, t + h, (z0 + z1) / 2); a = [f(s0, t, z0), f(s1, t, z0), f(s1, t, z1), f(s0, t, z1)]
    for i in range(4): N.add(mat, [a[i], a[(i + 1) % 4], m], [(0, 0), (.3, 0), (.15, .15)], [(0, 1, 2)])
def tuer(f, s0, s1, z0, z1, t, mat, felder=((.12, .45), (.52, .93)), fluegel=1):
    kiste(f, s0, s1, t - .05, t, z0, z1, mat); w = (s1 - s0) / fluegel
    for i in range(fluegel):
        a, b = s0 + i * w, s0 + (i + 1) * w
        if i: kiste(f, a - .02, a + .02, t, t + .02, z0, z1, mat)
        for u, v in felder: kassette(f, a + .09, b - .09, z0 + (z1 - z0) * u, z0 + (z1 - z0) * v, t + .001, mat)
    N.drehkoerper(*f(s0 + .07, t + .04, 0)[:2], [(0, z0 + 1.02), (.022, z0 + 1.035), (.022, z0 + 1.06), (0, z0 + 1.075)], 'gold', 6)

def ladenfront(f, s0, s1, z0, z1, n, mat, bruest=.75, ober=.5, tueren=(), regal=True, seed=0):
    """Hoelzerne Ladenfront mit n Feldern, tueren = Feldnummern mit offener Tuer. Dahinter ein dunkler Raum mit Regalen."""
    r = random.Random(seed); w = (s1 - s0) / n; T = 1.1; ko = z1 - ober if ober else z1
    raum(f, s0, s1, z0, z1, T)
    for i in range(n + 1): x = s0 + i * w; x = min(max(x, s0 + .045), s1 - .045); kiste(f, x - .045, x + .045, -.05, .035, z0, z1, mat); kiste(f, x - .025, x + .025, .035, .05, z0 + .1, z1 - .05, mat)
    kiste(f, s0, s1, -.05, .05, ko - .04, ko + .04, mat); kiste(f, s0, s1, -.05, .06, z1 - .06, z1, mat)
    for i in range(n):
        a, b = s0 + i * w + .045, s0 + (i + 1) * w - .045
        if ober: N.quad(f(a, -.02, ko + .04), f(b, -.02, ko + .04), f(b, -.02, z1 - .06), f(a, -.02, z1 - .06), 'scheibe', 9)
        if i in tueren: kiste(vor(f, 0), a, a + .04, -b + a, 0, z0, ko - .04, mat, hinten=True); continue
        kiste(f, a, b, -.05, 0, z0, z0 + bruest, mat); kassette(f, a + .05, b - .05, z0 + .12, z0 + bruest - .07, .001, mat); kiste(f, a, b, -.05, .055, z0 + bruest - .02, z0 + bruest + .025, mat)
        N.quad(f(a, -.02, z0 + bruest), f(b, -.02, z0 + bruest), f(b, -.02, ko - .04), f(a, -.02, ko - .04), 'scheibe', 9); kiste(f, a, b, -.03, -.005, (z0 + bruest + ko) / 2 - .012, (z0 + bruest + ko) / 2 + .012, mat)
        if regal:
            for y in np.linspace(z0 + bruest + .03, ko - .5, 3):
                kiste(f, a, b, -.42, -.1, y - .02, y, 'lack_braun'); x = a + .06
                while x < b - .07:
                    q = r.uniform(.035, .07); hh = r.uniform(.1, .28); m = r.choice(['ware1', 'ware2', 'ware3', 'ware4'])
                    if r.random() < .8: rund(*f(x, -.26 + r.uniform(-.08, .08), 0)[:2], [(q * .8, y), (q, y + hh * .2), (q, y + hh * .7), (q * .5, y + hh * .85), (q * .55, y + hh), (0, y + hh)], m, 9)
                    x += 2.3 * q

def raum(f, s0, s1, z0, z1, T=1.0, mat='innen', vorn=0):
    """Dunkler Kasten hinter durchsichtigen Oeffnungen."""
    v = vorn
    N.quad(f(s0, v, z0), f(s1, v, z0), f(s1, -T, z0), f(s0, -T, z0), mat, 1.2); N.quad(f(s0, -T, z1), f(s1, -T, z1), f(s1, v, z1), f(s0, v, z1), mat, 1.2); N.quad(f(s0, -T, z0), f(s1, -T, z0), f(s1, -T, z1), f(s0, -T, z1), mat, 1.2)
    N.quad(f(s0, v, z0), f(s0, -T, z0), f(s0, -T, z1), f(s0, v, z1), mat, 1.2); N.quad(f(s1, -T, z0), f(s1, v, z0), f(s1, v, z1), f(s1, -T, z1), mat, 1.2)
def rund(x, y, prof, mat, n=14, dreh=0, form=None):
    """Drehkoerper mit weichen Normalen; form(a, k) verbeult den Radius."""
    a = dreh + np.arange(n + 1) * 2 * math.pi / n; P, U = [], []; v = 0
    for i, (r, z) in enumerate(prof):
        if i: v += math.dist(prof[i - 1], prof[i])
        for j, w in enumerate(a): q = max(r, .001) * (form(w, i / len(prof)) if form else 1); P.append((x + q * math.cos(w), y + q * math.sin(w), z)); U.append((j / n * 6.28 * max(p[0] for p in prof), v))
    I = []; m = n + 1
    for i in range(len(prof) - 1):
        for j in range(n): k = i * m + j; I += [(k, k + 1, k + m + 1), (k, k + m + 1, k + m)]
    N.add(mat, P, U, I)
def markise(f, s0, s1, z, aus, fall, seed=0, volant=.14):
    n = max(6, int((s1 - s0) / .09)); r = random.Random(seed); m = 6; P, U = [], []; S = np.linspace(s0, s1, n + 1)
    for j in range(m + 1):
        k = j / m
        for i, s in enumerate(S): wo = .018 * math.sin(i * .9 + seed) * k - .05 * math.sin(k * math.pi); P.append(f(s, aus * k, z - fall * k + wo)); U.append((s, k * math.hypot(aus, fall)))
    for i, s in enumerate(S): P.append(f(s, aus + .015, z - fall - volant * (.72 + .28 * abs(math.sin((s - s0) / .2 * math.pi))) + .018 * math.sin(i * .9 + seed))); U.append((s, math.hypot(aus, fall) + volant))
    I = []
    for j in range(m + 1):
        for i in range(n): a = j * (n + 1) + i; I += [(a, a + n + 1, a + 1), (a + 1, a + n + 1, a + n + 2)]
    N.add('markise', P, U, I); [stab(f(s, 0, z - fall - .1), f(s, aus, z - fall), .009, 'eisen') for s in (s0 + .03, s1 - .03)]
def stab(p, q, r, mat, n=5):
    p, q = np.array(p), np.array(q); d = q - p; L = np.linalg.norm(d); d /= L; h = np.array([0, 0, 1.]) if abs(d[2]) < .9 else np.array([1., 0, 0]); a = np.cross(d, h); a /= np.linalg.norm(a); b = np.cross(d, a)
    R = [r * (a * math.cos(2 * math.pi * i / n) + b * math.sin(2 * math.pi * i / n)) for i in range(n)]
    for i in range(n): j = (i + 1) % n; N.quad(p + R[j], p + R[i], q + R[i], q + R[j], mat, 9)
def topfpflanze(f, s, t, z, r):
    h = r.uniform(.12, .17); x, y, _ = f(s, t, 0); rund(x, y, [(.05, z), (.075, z + h), (.085, z + h), (.085, z + h + .025), (0, z + h + .02)], 'ton', 8); H = r.uniform(.16, .38); bl = r.random() < .35
    for i in range(26):
        a, k = r.uniform(0, 6.28), r.random(); d = .15 * math.sin(k * 2.6 + .35) * r.uniform(.4, 1); c = np.array([x + d * math.cos(a), y + d * math.sin(a), z + h + H * k]); u = np.array([math.cos(a), math.sin(a), r.uniform(-.2, .9)]) * r.uniform(.035, .06); v = np.array([-math.sin(a), math.cos(a), r.uniform(-.3, .3)]) * .024
        N.add('bluete' if bl and k > .6 and r.random() < .5 else 'laub', [c - u, c + v, c + u, c - v], [(0, 0), (1, 0), (1, 1), (0, 1)], [(0, 1, 2), (0, 2, 3)])
def rinne(f, s0, s1, t, z, fall=None):
    pts = [(t + .07 + .07 * math.cos(a), z + .07 * math.sin(a)) for a in np.linspace(math.pi, 2 * math.pi, 7)]; profil(f, s0, s1, pts, 'blei', cell=2); N.quad(f(s0, t, z - .015), f(s1, t, z - .015), f(s1, t + .14, z - .015), f(s0, t + .14, z - .015), 'dunkel', 2)
    if fall is not None:
        for p, q in fall: stab(p, q, .045, 'blei', 8)
def flaeche3(pts, mat, cell=None):
    """Ebenes Vieleck im Raum, UV: u waagrecht, v in Fallrichtung (Meter)."""
    P = np.array(pts, 'f8'); n = np.cross(P[1] - P[0], P[2] - P[0]); n /= np.linalg.norm(n); u = np.cross([0, 0, 1.], n); u /= np.linalg.norm(u); v = np.cross(n, u); o = P[0] - u * (P[0] @ u) * 0
    q = Polygon([((p - o) @ u, (p - o) @ v) for p in P]); T = Netz(); T.flaeche(q, 0, 'x', cell or 1.0); a = T.m['x']; X = np.vstack(a['P']); N.add(mat, o + X[:, :1] * u + X[:, 1:2] * v, X[:, :2] + [(o @ u) % 5, 0], np.vstack(a['I']))
