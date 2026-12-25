"""data/*.txt -> web/public/stadt.glb + haeuser.json.  python tools/bauen.py [--ohne-licht]"""
import sys, json, math, random, time, struct, pathlib
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box
from shapely.geometry.polygon import orient
from shapely.ops import unary_union, split
from shapely.strtree import STRtree
from shapely.prepared import prep
from daten import haeuser, ROOT
from netz import Netz, wand
import ostzeile
T0 = time.time(); N = Netz(); H = haeuser(); BASIS = [h['poly'] for h in H]; baum = STRtree(BASIS)

def frei_stuecke(f, L, eigen):
    """Abschnitte der Wand, vor denen kein anderes Haus steht."""
    n = max(2, math.ceil(L / .4)); ok = []
    for i in range(n):
        p = Point(f((i + .5) * L / n, .45, 0)[:2]); ok.append(not any(j != eigen and BASIS[j].contains(p) for j in baum.query(p)))
    out, a = [], None
    for i, o in enumerate(ok + [False]):
        if o and a is None: a = i
        if not o and a is not None: out.append((a * L / n, i * L / n)); a = None
    return out

def fenster(f, sc, z, w, h, mat='fenster', rahmen='sandstein', tief=.16, laden=None, bank=True, rb=.13):
    a, b = sc - w / 2, sc + w / 2; g = lambda s, t, y: f(s, t, y)
    N.quad(g(a, -tief, z), g(b, -tief, z), g(b, -tief, z + h), g(a, -tief, z + h), mat, 9, (0, 0, 1, 1))
    if tief > 0:
        for q in ((g(a, 0, z), g(a, -tief, z), g(a, -tief, z + h), g(a, 0, z + h)), (g(b, -tief, z), g(b, 0, z), g(b, 0, z + h), g(b, -tief, z + h)),
                  (g(a, -tief, z + h), g(b, -tief, z + h), g(b, 0, z + h), g(a, 0, z + h)), (g(a, 0, z), g(b, 0, z), g(b, -tief, z), g(a, -tief, z))): N.quad(*q, rahmen, 9)
    if rahmen:
        N.quader(f, a - rb, a, 0, .045, z, z + h, rahmen, unten=False); N.quader(f, b, b + rb, 0, .045, z, z + h, rahmen, unten=False)
        N.quader(f, a - rb, b + rb, 0, .06, z + h, z + h + rb * 1.15, rahmen)
        N.quader(f, a - rb - .04, b + rb + .04, 0, .13 if bank else .05, z - .11, z, rahmen)
    if laden:
        for x in (a - rb - w / 2 - .01, b + rb + .01): N.quader(f, x, x + w / 2, .015, .06, z - .02, z + h + .02, laden, unten=False)

def wandfeld(f, s0, s1, z0, z1, off, mat):
    """Wand mit gleich hohen, rechteckigen Oeffnungen off=[(a,b)], za, zb"""
    of, za, zb = off
    if not of: return N.quad(f(s0, 0, z0), f(s1, 0, z0), f(s1, 0, z1), f(s0, 0, z1), mat)
    if za > z0: N.quad(f(s0, 0, z0), f(s1, 0, z0), f(s1, 0, za), f(s0, 0, za), mat)
    if zb < z1: N.quad(f(s0, 0, zb), f(s1, 0, zb), f(s1, 0, z1), f(s0, 0, z1), mat)
    x = s0
    for a, b in of + [(s1, s1)]:
        N.quad(f(x, 0, za), f(a, 0, za), f(a, 0, zb), f(x, 0, zb), mat); x = b

def bogen(f, s0, s1, z0, z1, sc, w, h, stich, mat, fuell, tief=.35, spitz=False, trim='sandstein'):
    """Wandstueck mit einer Bogenoeffnung"""
    a, b = sc - w / 2, sc + w / 2; n = 10; k = np.linspace(-1, 1, n + 1)
    zz = z0 + h - stich + stich * ((1 - np.abs(k)) ** .62 if spitz else np.sqrt(np.clip(1 - k * k, 0, 1))); ss = sc + k * w / 2
    N.quad(f(s0, 0, z0), f(a, 0, z0), f(a, 0, z1), f(s0, 0, z1), mat); N.quad(f(b, 0, z0), f(s1, 0, z0), f(s1, 0, z1), f(b, 0, z1), mat)
    for i in range(n):
        p, q, y, x = ss[i], ss[i + 1], zz[i], zz[i + 1]
        N.quad(f(p, 0, y), f(q, 0, x), f(q, 0, z1), f(p, 0, z1), mat, 2); N.quad(f(p, -tief, y), f(q, -tief, x), f(q, 0, x), f(p, 0, y), trim, 9)
        U = [(p, z0), (q, z0), (q, x), (p, y)]; N.add(fuell, [f(u, -tief, v) for u, v in U], U if fuell in ('tor', 'tor2', 'dunkel') else [((u - a) / w, (v - z0) / h) for u, v in U], [(0, 1, 2), (0, 2, 3)])
    N.quad(f(a, 0, z0), f(a, -tief, z0), f(a, -tief, zz[0]), f(a, 0, zz[0]), trim, 9); N.quad(f(b, -tief, z0), f(b, 0, z0), f(b, 0, zz[-1]), f(b, -tief, zz[-1]), trim, 9)

def haus(i, h):
    r = random.Random(i * 7919 + 1864); poly = orient(h['poly'], 1); stil, g = h['stil'], h['g']
    a, b = map(np.array, h['front']); fd = (b - a) / np.linalg.norm(b - a); cen = np.array(poly.centroid.coords[0])
    putz = f'putz{r.randrange(8)}'; laden = r.choice([None, None, 'laden_gruen', 'laden_grau']) if stil == 'p' else r.choice([None, None, None, 'laden_grau'])
    eg = r.uniform(3.5, 4.0); og = [eg] + [max(2.55, r.uniform(2.95, 3.2) - .1 * k) for k in range(g - 1)]
    egm = 'sandstein' if stil != 'p' or r.random() < .4 else putz
    if stil == 'r': og, putz, egm, laden = [6.0, 6.6, 3.9], 'putz0', 'putz0', None
    if stil == 'g': og, putz, egm, laden = [5.0, 4.4, 4.4], 'sandstein_grau', 'sandstein_grau', None
    nachbarn = unary_union([BASIS[j] for j in baum.query(poly.buffer(2)) if j != i]); z = 0; vor = poly; ausk = r.uniform(.16, .26) if stil == 'p' else 0
    for k, gh in enumerate(og):
        P = poly
        if ausk and k: 
            P = poly.buffer(ausk * min(k, 2), join_style=2).difference(nachbarn)
            if P.geom_type != 'Polygon': P = max(P.geoms, key=lambda q: q.area)
            P = orient(Polygon(P.exterior).simplify(.06), 1)
            if k < 3: N.flaeche(P.difference(vor.buffer(.001)), z, 'balken', unten=True)
        pts = list(P.exterior.coords)[:-1]
        for p, q in zip(pts, pts[1:] + pts[:1]):
            f, L, t, n = wand(p, q)
            if L < .05: continue
            frei = frei_stuecke(f, L, i) if L > .8 else []
            mat = egm if k == 0 else putz
            if h['fern']:
                N.quad(f(0, 0, z), f(L, 0, z), f(L, 0, z + gh), f(0, 0, z + gh), putz, 4)
                for s0, s1 in frei:
                    nf = int((s1 - s0) / 1.9)
                    for j in range(nf): fenster(f, s0 + (j + .5) * (s1 - s0) / nf, z + .95, 1.0, 1.6, tief=-.03, rahmen=None)
                continue
            x = 0; haupt = abs(float(t @ fd)) > .94 and (np.array(f(L / 2, 0, 0)[:2]) - cen) @ n > 0 and (((a + b) / 2 - cen) @ n > 0)
            for s0, s1 in frei + [(L, L)]:
                if s0 > x + .01: N.quad(f(x, 0, z), f(s0, 0, z), f(s0, 0, z + gh), f(x, 0, z + gh), mat, 3)
                x = s1; W = s1 - s0
                if W < .02: continue
                if W < 1.7: N.quad(f(s0, 0, z), f(s1, 0, z), f(s1, 0, z + gh), f(s0, 0, z + gh), mat); continue
                if k == 0: erdgeschoss(f, s0, s1, gh, haupt, mat, r, stil)
                else:
                    ab = 1.55 if stil == 'p' else 2.0
                    if stil == 'r': ab = 2.35
                    nf = max(1, round((W - .5) / (ab if haupt else ab * 1.35))); w = min(1.02 if stil != 'r' else 1.25, (W - .4) / nf - .42)
                    if w < .5: N.quad(f(s0, 0, z), f(s1, 0, z), f(s1, 0, z + gh), f(s0, 0, z + gh), mat); continue
                    hh = min(1.72, gh - 1.25); zb = z + .82
                    if stil == 'r' and k == 1: hh, zb = 3.9, z + 1.2
                    if stil == 'g': hh, zb, w = 2.2, z + 1.2, min(w, 1.15)
                    c = [s0 + (j + .5) * W / nf for j in range(nf)]
                    wandfeld(f, s0, s1, z, z + gh, ([(q_ - w / 2, q_ + w / 2) for q_ in c], zb, zb + hh), mat)
                    ld = laden if W / nf > 2 * w + .5 else None
                    for q_ in c: fenster(f, q_, zb, w, hh, rahmen='sandstein' if stil in 'srg' else 'balken_hell', laden=ld)
                    if k == 1 or stil == 's': N.quader(f, s0, s1, 0, .09, z - .12, z + .06, 'sandstein' if stil != 'p' else 'balken')
        vor = P; z += gh
    dach(i, h, orient(vor, 1), z, fd, (a + b) / 2, putz, r, nachbarn)

def erdgeschoss(f, s0, s1, gh, haupt, mat, r, stil):
    W = s1 - s0
    if stil == 'r':
        n = max(1, round(W / 4.6)) if haupt else max(1, round(W / 5))
        for j in range(n):
            a, b = s0 + j * W / n, s0 + (j + 1) * W / n
            bogen(f, a, b, 0, gh, (a + b) / 2, 2.7 if haupt else 1.4, 4.6 if haupt else 2.6, 1.7 if haupt else .5, mat, 'tor' if haupt else 'dunkel', .5, spitz=haupt)
        return
    n = max(1, round(W / (2.75 if haupt else 3.6))); tuer = r.randrange(n)
    for j in range(n):
        a, b = s0 + j * W / n, s0 + (j + 1) * W / n; c = (a + b) / 2
        if haupt or j == tuer:
            ist = j == tuer; w = min(b - a - .5, (1.35 if ist else 2.05)); bogen(f, a, b, 0, gh, c, w, min(3.05, gh - .5), .28 if stil == 'p' else w * .42, mat, r.choice(['tor', 'tor2']) if ist else 'laden', .28)
            if ist: N.quader(f, c - w / 2 - .15, c + w / 2 + .15, 0, .38, 0, .16, 'platten', unten=False)
        else:
            w = min(1.0, b - a - .5); wandfeld(f, a, b, 0, gh, ([(c - w / 2, c + w / 2)], 1.2, 2.75), mat); fenster(f, c, 1.2, w, 1.55)
    N.quader(f, s0, s1, 0, .07, 0, .45, 'sandstein', unten=False)

def dach(i, h, P, z0, fd, fm, putz, r, nachbarn):
    stil = h['stil']; G = h['dach'] == 'G'; q = np.array([fd[1], -fd[0]]); acr = fd if G else q           # acr: Richtung quer zum First
    V = np.array(P.exterior.coords)[:-1]; u = V @ acr; uc, hw = (u.max() + u.min()) / 2, (u.max() - u.min()) / 2
    st = (1.45 if G else 1.15) if not h['fern'] else 1.1
    if stil == 'r': st = 1.35
    HH = min(st * hw, 9.5 if stil == 'r' else 8.6); st = HH / hw; zd = lambda x, y: z0 + HH - st * np.abs(x * acr[0] + y * acr[1] - uc)
    if stil == 'g': z0 += .3
    al = np.array([-acr[1], acr[0]]); lang = math.sqrt(1 + st * st); D = P.buffer(.28, join_style=2).difference(nachbarn) if stil not in 'rg' else P
    M = 400; c0 = acr * uc; first = [tuple(c0 + al * M), tuple(c0 - al * M)]
    for sg in (1, -1):
        halb = Polygon([*first, tuple(c0 - al * M + acr * sg * M), tuple(c0 + al * M + acr * sg * M)])
        N.flaeche(D.intersection(halb), zd, 'schiefer', 2.2 if not h['fern'] else 5, uv=lambda x, y: (x * al[0] + y * al[1], -np.abs(x * acr[0] + y * acr[1] - uc) * lang))
    pts = list(P.exterior.coords)[:-1]; gm = putz if stil in 'srg' or r.random() < .5 else 'schieferwand'
    for p, e in zip(pts, pts[1:] + pts[:1]):
        f, L, t, n = wand(p, e)
        if L < .05: continue
        zp, ze = float(zd(*p)), float(zd(*e)); up, ue = p @ acr - uc if False else np.dot(p, acr) - uc, np.dot(e, acr) - uc
        poly = [(0, z0), (L, z0), (L, ze)]; 
        if up * ue < 0: k = up / (up - ue); poly.append((k * L, z0 + HH))
        poly.append((0, zp)); I = [(0, j, j + 1) for j in range(1, len(poly) - 1)]
        N.add(gm, [f(s, 0, y) for s, y in poly], [(p[0] + p[1] + s, y) for s, y in poly], I)
        if h['fern']: continue
        frei = frei_stuecke(f, L, i) if L > 1.5 else []; giebel = up * ue < 0 and abs(float(t @ acr)) > .8
        if giebel and frei:
            k = up / (up - ue) * L; zz = z0 + .7; stufe = 2.75
            if stil == 'r':                                                    # Treppengiebel
                m = 6                                                          # First liegt bei schraeger Front nicht mittig: jede Seite fuer sich
                for x0, zf, br in ((0, zp, k / m), (L, ze, (k - L) / m)):
                    for j in range(m):
                        s0, s1 = sorted((x0 + j * br, x0 + (j + 1) * br)); top = zf + (j + 1) * (z0 + HH - zf) / m + .55
                        N.quader(f, s0, s1, -.55, .06, z0, top, putz, hinten=True, cell=2.5); N.quader(f, max(0, s0 - .05), min(L, s1 + .05), -.6, .13, top, top + .16, 'sandstein', hinten=True)
            while zz + 1.9 < z0 + HH:
                b = (z0 + HH - zz - 1.6) / st; nf = max(1, int(2 * b / 1.9)) if b > .5 else 0
                for j in range(nf):
                    s = k + (j - (nf - 1) / 2) * 1.85
                    if any(x + .5 < s < y - .5 for x, y in frei): fenster(f, s, zz, .82, 1.3, rahmen='balken_hell' if stil == 'p' else 'sandstein', tief=-.075 if stil == 'r' else -.02, rb=.1)
                zz += stufe
        elif frei and abs(float(t @ al)) > .8:                                 # Traufe: Gesims und Gauben
            for s0, s1 in frei:
                if stil == 'g':
                    j = s0
                    N.quader(f, s0, s1, 0, .35, z0 - .6, z0 + .35, 'sandstein_grau')
                    while j < s1 - .6: N.quader(f, j, j + .9, -.05, .35, z0 + .35, z0 + 1.45, 'sandstein_grau', hinten=True); j += 1.7
                    continue
                N.quader(f, s0, s1, 0, .24, z0 - .26, z0 - .03, 'balken' if stil == 'p' else 'sandstein')
                if G or s1 - s0 < 3: continue
                m = max(1, int((s1 - s0) / 3.3))
                for j in range(m):
                    s, w, d = s0 + (j + .5) * (s1 - s0) / m, .62, .75; zu = z0 + st * d - .1; hh = 1.5; dt = (hh + .1) / st
                    if zu + hh + .5 > z0 + HH: continue
                    v = lambda a, b, c, d=d: f(a, b - d, c); N.quad(v(s - w, 0, zu), v(s + w, 0, zu), v(s + w, 0, zu + hh), v(s - w, 0, zu + hh), 'balken_hell', 9)
                    fenster(lambda a, b, c: v(a, b, c), s, zu + .22, .86, 1.12, rahmen=None, tief=-.02)
                    N.quad(v(s - w, -dt, zu + hh), v(s - w, 0, zu), v(s - w, 0, zu + hh), v(s - w, -dt, zu + hh), 'schiefer', 9); N.quad(v(s + w, 0, zu), v(s + w, -dt, zu + hh), v(s + w, -dt, zu + hh), v(s + w, 0, zu + hh), 'schiefer', 9)
                    gh, o = .55, .12; tt = dt + gh / st
                    N.add('balken_hell', [v(s - w, 0, zu + hh), v(s + w, 0, zu + hh), v(s, 0, zu + hh + gh)], [(0, 0), (1, 0), (.5, .5)], [(0, 1, 2)])
                    N.quad(v(s - w - o, o, zu + hh - .08), v(s, o, zu + hh + gh), v(s, -tt, zu + hh + gh), v(s - w - o, -dt, zu + hh - .08), 'schiefer', 9)
                    N.quad(v(s, o, zu + hh + gh), v(s + w + o, o, zu + hh - .08), v(s + w + o, -dt, zu + hh - .08), v(s, -tt, zu + hh + gh), 'schiefer', 9)
    c = np.array(P.centroid.coords[0]); c = c - acr * (c @ acr - uc)
    for j in range(1 if h['fern'] else r.choice([1, 2])):
        x, y = c + al * r.uniform(-2.5, 2.5) + acr * r.choice([-1, 1]) * r.uniform(.5, 1.2)
        if P.contains(Point(x, y)): N.prisma([(x - .26, y - .38), (x + .26, y - .38), (x + .26, y + .38), (x - .26, y + .38)], z0 + HH * .55, z0 + HH + 1.1, 'ziegel', 'dunkel', 9)

def ngon(x, y, r, n, d=0): return [(x + r * math.cos(d + 2 * math.pi * k / n), y + r * math.sin(d + 2 * math.pi * k / n)) for k in range(n)]

def lanzett(f, s, z, w, h, rahmen='sandstein'):
    k = np.linspace(-1, 1, 9); y = z + h - w * 1.1 + w * 1.1 * (1 - np.abs(k)) ** .6; x = s + k * w / 2
    for r_, m, o in ((1.28, rahmen, .03), (1, 'kirche', .06)):
        for i in range(8): N.quad(f(s + k[i] * w / 2 * r_, o, z - (.15 if r_ > 1 else 0)), f(s + k[i + 1] * w / 2 * r_, o, z - (.15 if r_ > 1 else 0)), f(s + k[i + 1] * w / 2 * r_, o, y[i + 1] + (.25 if r_ > 1 else 0)), f(s + k[i] * w / 2 * r_, o, y[i] + (.25 if r_ > 1 else 0)), m, 9, (i / 8, 0, (i + 1) / 8, 1) if m == 'kirche' else None)

SPERR = []
def nikolaikirche():
    """Grundriss: Kataster. Hoehen, Turm: Delkeskamp 1864 (geschaetzt)."""
    S = 'sandstein'; schiff = [(-198.6, -69.9), (-194.5, -85.5), (-177.8, -82.3), (-180.5, -66.0)]; h = 11.5
    chor = [(-180.4, -69.5), (-179, -79.8), (-173.4, -78.6), (-171.0, -75.2), (-172.6, -71.4), (-176.5, -69.0)]; sakr = [(-181.5, -66.2), (-180.5, -70.5), (-174.6, -70.6), (-175.3, -65.6)]
    SPERR.extend([Polygon(schiff), Polygon(chor), Polygon(sakr)])
    for pts, hh in ((schiff, h), (chor, 10.5)):
        for p, q in zip(pts, pts[1:] + pts[:1]):
            f, L, t, n = wand(p, q); N.quad(f(0, 0, 0), f(L, 0, 0), f(L, 0, hh), f(0, 0, hh), 'putz5', 1.8); N.quader(f, 0, L, 0, .12, 0, .7, S, unten=False)
            m = max(1, round(L / 4.1))
            for j in range(m):
                if L > 3: lanzett(f, (j + .5) * L / m, 3.0, 1.5, hh - 4.2)
            for j in range(m + 1): 
                x = min(max(j * L / m, .3), L - .3); N.quader(f, x - .3, x + .3, 0, .75, 0, hh * .62, S, unten=False); N.quader(f, x - .22, x + .22, 0, .4, hh * .62, hh * .86, S)
            N.quader(f, -.2, L + .2, -.1, .42, hh - .1, hh + .25, S); 
            for j in range(int(L / .55) + 1): N.quader(f, j * .55 - .07, j * .55 + .07, .22, .36, hh + .25, hh + 1.05, S, hinten=True, unten=False)
            N.quader(f, -.2, L + .2, .18, .42, hh + 1.05, hh + 1.2, S, hinten=True)
        P = Polygon(pts); N.flaeche(P, hh, 'platten')
    P = Polygon(schiff).buffer(-1.1, join_style=2); c = np.array(P.exterior.coords)[:-1]; al = (np.array(schiff[3]) - schiff[0]); al /= np.linalg.norm(al); ac = np.array([-al[1], al[0]]); u = c @ ac; uc, hw = (u.max() + u.min()) / 2, (u.max() - u.min()) / 2; HH = 9.5
    v = c @ al; v0, v1 = v.min(), v.max(); K = lambda a, b, z: (*(al * a + ac * (uc + b)), z); w = 2.4
    N.quad(K(v0, -hw, h), K(v1, -hw, h), K(v1 - w, 0, h + HH), K(v0 + w, 0, h + HH), 'schiefer', 2); N.quad(K(v1, hw, h), K(v0, hw, h), K(v0 + w, 0, h + HH), K(v1 - w, 0, h + HH), 'schiefer', 2)
    N.quad(K(v0, hw, h), K(v0, -hw, h), K(v0 + w, 0, h + HH), K(v0 + w, 0, h + HH), 'schiefer', 2); N.quad(K(v1, -hw, h), K(v1, hw, h), K(v1 - w, 0, h + HH), K(v1 - w, 0, h + HH), 'schiefer', 2)
    cc = [tuple(q) for q in np.array(Polygon(chor).buffer(-.9, join_style=2).exterior.coords)[:-1]]; m = np.array(Polygon(chor).centroid.coords[0])
    if Polygon(cc).exterior.is_ccw is False: cc = cc[::-1]
    N.stumpf(cc, 10.5, [tuple(m + (np.array(q) - m) * .02) for q in cc], 17.5, 'schiefer')
    N.prisma(orient_pts(sakr), 0, 5.2, 'putz5', 'schiefer'); m = np.mean(sakr, 0); N.stumpf(orient_pts(sakr), 5.2, [tuple(m + (np.array(q) - m) * .02) for q in orient_pts(sakr)], 8.4, 'schiefer')
    x, y = -180.3, -80.2; N.prisma(ngon(x, y, 3.7, 4, .97), 0, 19, 'putz5', 'platten'); T = ngon(x, y, 3.0, 8, .3); N.prisma(T, 19, 31, S, 'platten')
    for p, q in zip(T, T[1:] + T[:1]):
        f, L, *_ = wand(p, q); lanzett(f, L / 2, 20.2, 1.0, 4.2); lanzett(f, L / 2, 25.6, 1.0, 4.2); N.quader(f, -.1, L + .1, 0, .3, 30.8, 31.2, S)
        N.add('schiefer', [f(0, .1, 31.2), f(L, .1, 31.2), f(L / 2, .05, 33.6)], [(0, 0), (L, 0), (L / 2, 2)], [(0, 1, 2)])
    N.stumpf(ngon(x, y, 2.8, 8, .3), 31.2, ngon(x, y, .06, 8, .3), 47, 'schiefer'); N.drehkoerper(x, y, [(.0, 46.7), (.3, 47), (0, 47.35)], 'gold', 8); N.drehkoerper(x, y, [(.05, 47.3), (.05, 48.6)], 'gold', 4)
    SPERR.append(Polygon(ngon(x, y, 3.7, 4, .97)))
def orient_pts(p): return list(orient(Polygon(p), 1).exterior.coords)[:-1]

def dom():
    """Zustand vor dem Brand 1867: Turm mit Kuppel. Lage: Kataster, Hoehen geschaetzt."""
    S = 'sandstein_dunkel'
    for z0, z1, r in ((0, 24, 9.9), (24, 44, 9.4)):
        T = ngon(0, 0, r, 4, math.pi / 4 + .12); N.prisma(T, z0, z1, S, 'platten', 4)
        for p, q in zip(T, T[1:] + T[:1]):
            f, L, *_ = wand(p, q); [lanzett(f, L * s, z0 + 4, 2.2, z1 - z0 - 7, S) for s in (.3, .7)]; N.quader(f, -.4, L + .4, 0, .6, z1 - .5, z1 + 1, S); [N.quader(f, x - .8, x + .8, 0, 1.6, z0, z1 - 1, S) for x in (.5, L - .5)]
    T = ngon(0, 0, 6.8, 8, .5); N.prisma(T, 44, 64, S, 'platten', 4)
    for p, q in zip(T, T[1:] + T[:1]): f, L, *_ = wand(p, q); lanzett(f, L / 2, 47, 2.0, 13, S); N.quader(f, -.3, L + .3, 0, .5, 63.5, 65, S); N.quader(f, -.45, .45, 0, .9, 44, 66.5, S)
    N.drehkoerper(0, 0, [(6.2, 64.5), (5.9, 67), (4.7, 69.5), (2.6, 71.3), (1.5, 71.8), (1.5, 74), (0, 76)], 'schiefer', 8, .5)
    al = np.array([math.cos(.12), math.sin(.12)]); ac = np.array([-al[1], al[0]]); K = lambda a, b, z: (*(al * a + ac * b), z)
    for a0, a1, b in ((7, 58, 12), ):
        pts = [K(a0, -b, 0)[:2], K(a1, -b, 0)[:2], K(a1, b, 0)[:2], K(a0, b, 0)[:2]]; N.prisma(pts, 0, 20, S, None, 4)
        N.quad(K(a0, -b, 20), K(a1, -b, 20), K(a1, 0, 36), K(a0, 0, 36), 'schiefer', 4); N.quad(K(a1, b, 20), K(a0, b, 20), K(a0, 0, 36), K(a1, 0, 36), 'schiefer', 4)
    pts = [K(22, -27, 0)[:2], K(36, -27, 0)[:2], K(36, 27, 0)[:2], K(22, 27, 0)[:2]]; N.prisma(pts, 0, 20, S, None, 4)
    N.quad(K(36, -27, 20), K(36, 27, 20), K(29, 27, 34), K(29, -27, 34), 'schiefer', 4); N.quad(K(22, 27, 20), K(22, -27, 20), K(29, -27, 34), K(29, 27, 34), 'schiefer', 4)

def paulskirche():
    x, y = -299.7, 62.1; E = lambda k, m=24, d=.2: [(x + math.cos(d) * 19 * k * math.cos(a) - math.sin(d) * 15 * k * math.sin(a), y + math.sin(d) * 19 * k * math.cos(a) + math.cos(d) * 15 * k * math.sin(a)) for a in np.arange(m) * 2 * math.pi / m]
    N.prisma(E(1), 0, 22, 'sandstein', None, 4); N.stumpf(E(1.03), 22, E(1.03), 23, 'sandstein', 4)
    for k0, z0, k1, z1 in ((1.03, 23, .8, 28), (.8, 28, .45, 32), (.45, 32, .02, 34)): N.stumpf(E(k0), z0, E(k1), z1, 'schiefer', 4)
    T = ngon(x + 5, y - 19, 5.6, 4, math.pi / 4 + .2); N.prisma(T, 0, 34, 'sandstein', 'platten', 4); N.prisma(ngon(x + 5, y - 19, 3.6, 12), 34, 44, 'sandstein', None, 4); N.drehkoerper(x + 5, y - 19, [(4, 44), (3.4, 46.5), (1.8, 48.3), (0, 49)], 'schiefer', 12)

def platz():
    B = 'sandstein'; x, y = -199.1, -26.25                                   # Gerechtigkeitsbrunnen, Lage und Achteck aus dem Kataster
    SPERR.append(Polygon(ngon(x, y, 3.05, 8, .39))); a, i = ngon(x, y, 2.95, 8, .39), ngon(x, y, 2.6, 8, .39)
    N.prisma(ngon(x, y, 3.5, 8, .39), 0, .16, 'platten', 'platten'); N.prisma(a, .16, 1.12, B); N.stumpf(ngon(x, y, 3.05, 8, .39), 1.12, ngon(x, y, 3.05, 8, .39), 1.26, B); N.flaeche(Polygon(ngon(x, y, 3.05, 8, .39)).difference(Polygon(i)), 1.26, B); N.stumpf(i[::-1], .16, i[::-1], 1.26, B); N.flaeche(Polygon(i), .92, 'wasser')
    N.drehkoerper(x, y, [(.95, .3), (.95, 1.5), (.8, 1.65), (.62, 1.75), (.62, 2.9), (.78, 3.0), (.78, 3.18), (.5, 3.3), (.42, 3.5)], B, 8)
    N.drehkoerper(x, y, [(.36, 3.5), (.40, 3.7), (.30, 4.3), (.23, 4.62), (.27, 4.95), (.25, 5.12), (.08, 5.2), (.075, 5.28), (.13, 5.38), (.125, 5.5), (.02, 5.6)], B, 10)
    fa = lambda s, t, z: (x + s, y + t, z); N.quader(fa, -.62, -.2, -.06, .06, 4.95, 5.07, B, hinten=True); N.quader(fa, .2, .62, -.06, .06, 4.95, 5.07, B, hinten=True)
    N.quader(fa, -.65, -.61, -.02, .02, 4.9, 6.0, 'eisen', hinten=True); N.quader(fa, .36, .88, -.012, .012, 4.93, 4.96, 'eisen', hinten=True); [N.drehkoerper(x + d, y, [(0, 4.62), (.13, 4.68), (.12, 4.7)], 'eisen', 8) for d in (.38, .86)]
    x, y = -180.7, -19.5; SPERR.append(box(x - .6, y - .6, x + .6, y + .6)); N.prisma(ngon(x, y, .45, 4, .78), 0, 2.3, B, B); N.drehkoerper(x, y, [(.5, 2.3), (.5, 2.45), (.2, 2.9), (0, 3.2)], B, 4, .78); N.prisma(ngon(x - .85, y, .55, 4, .78), 0, .65, B, 'wasser')
    for x, y in ((-215, -20), (-212, -52), (-203, -92), (-186, -60), (-173.5, -4.5), (-206, 13), (-174.5, -48), (-190, -12)):   # Gaslaternen: Standorte geschaetzt
        SPERR.append(Point(x, y).buffer(.2)); N.drehkoerper(x, y, [(.2, 0), (.2, .3), (.1, .5), (.07, .9), (.05, 3.0), (.09, 3.1), (.04, 3.2)], 'eisen', 8); N.drehkoerper(x, y, [(.13, 3.2), (.22, 3.65)], 'laterne', 4, .78); N.drehkoerper(x, y, [(.27, 3.65), (.1, 3.85), (.06, 3.95), (0, 4.05)], 'eisen', 4, .78)
    U = unary_union(BASIS + SPERR[:4]); G = box(-300, -151, -48, 95)
    weg = U.buffer(1.15, join_style=2).difference(U).intersection(G); nah = box(-245, -125, -100, 40)
    N.flaeche(weg.intersection(nah), .02, 'platten', 1.3); N.flaeche(G.difference(U).difference(weg.buffer(-.4)).intersection(nah), 0, 'pflaster', 1.3)
    N.flaeche(G.difference(U).difference(nah), 0, 'pflaster', 5); N.quad((-300, -151, -5), (-48, -151, -5), (-48, -151, 0), (-300, -151, 0), 'sandstein', 6)
    N.quad((-700, -420, -4), (400, -420, -4), (400, -151, -4), (-700, -151, -4), 'wasser', 60)

for i, h in enumerate(H):
    if h['adr'] not in ostzeile.ADR: haus(i, h)
ostzeile.bauen(N, H, frei_stuecke, SPERR)
nikolaikirche(); dom(); paulskirche(); platz()
teile = {}
for m, a in N.m.items():
    P, U, I = np.vstack(a['P']), np.vstack(a['U']), np.vstack(a['I']); A = P[I]; f = np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]); I = I[np.linalg.norm(f, axis=1) > 1e-7]
    f = f[np.linalg.norm(f, axis=1) > 1e-7]; n = np.zeros_like(P); [np.add.at(n, I[:, k], f) for k in range(3)]; l = np.linalg.norm(n, axis=1, keepdims=True); teile[m] = dict(P=P, U=U, I=I, N=n / np.where(l > 0, l, 1))
nv = sum(len(t['P']) for t in teile.values()); print(f"{nv} Punkte, {sum(len(t['I']) for t in teile.values())} Dreiecke, {time.time() - T0:.0f}s")
if '--ohne-licht' in sys.argv: [t.update(C=np.full((len(t['P']), 3), .6)) for t in teile.values()]
else:
    from licht import backen; backen(teile)
    print(f'Licht {time.time() - T0:.0f}s')

def glb(pfad):
    J = dict(asset=dict(version='2.0', generator='frankfurt-1864'), scene=0, scenes=[dict(nodes=[0])], nodes=[], meshes=[], materials=[], accessors=[], bufferViews=[], buffers=[]); B = bytearray()
    def acc(a, ct, ty, ziel, norm=False):
        while len(B) % 4: B.append(0)
        J['bufferViews'].append(dict(buffer=0, byteOffset=len(B), byteLength=a.nbytes, target=ziel)); B.extend(a.tobytes()); d = dict(bufferView=len(J['bufferViews']) - 1, componentType=ct, count=len(a.reshape(-1)) if ty == 'SCALAR' else len(a), type=ty)
        if norm: d['normalized'] = True
        if ty == 'VEC3': d.update(min=a.min(0).tolist(), max=a.max(0).tolist())
        J['accessors'].append(d); return len(J['accessors']) - 1
    yup = lambda a: np.c_[a[:, 0], a[:, 2], -a[:, 1]].astype('f4')
    for m, t in sorted(teile.items()):
        J['materials'].append(dict(name=m)); C = (np.sqrt(np.clip(t['C'] / 2, 0, 1)) * 255).round().astype('u1')
        J['meshes'].append(dict(primitives=[dict(material=len(J['materials']) - 1, indices=acc(t['I'].astype('u4'), 5125, 'SCALAR', 34963), attributes=dict(POSITION=acc(yup(t['P']), 5126, 'VEC3', 34962), NORMAL=acc(yup(t['N']), 5126, 'VEC3', 34962), TEXCOORD_0=acc(t['U'].astype('f4'), 5126, 'VEC2', 34962), COLOR_0=acc(np.c_[C, np.full(len(C), 255, 'u1')], 5121, 'VEC4', 34962, True)))])); J['nodes'].append(dict(mesh=len(J['meshes']) - 1, name=m))
    while len(B) % 4: B.append(0)
    J['scenes'][0]['nodes'] = list(range(len(J['nodes'])))   # ein Netz je Material: feineres Raster beim Verdichten
    J['buffers'] = [dict(byteLength=len(B))]; j = json.dumps(J).encode(); j += b' ' * (-len(j) % 4)
    pfad.write_bytes(struct.pack('<4sII', b'glTF', 2, 28 + len(j) + len(B)) + struct.pack('<I4s', len(j), b'JSON') + j + struct.pack('<I4s', len(B), b'BIN\0') + B)
(ROOT / 'cache').mkdir(exist_ok=True); glb(ROOT / 'cache/stadt_roh.glb')
rd = lambda p: [[round(x, 2), round(y, 2)] for x, y in list(p.exterior.coords)[:-1]]
json.dump(dict(haeuser=[dict(adr=h['adr'], name=h['name'], p=rd(h['poly'])) for h in H], sperren=[rd(p) for p in SPERR]), open(ROOT / 'web/public/haeuser.json', 'w'), ensure_ascii=False, separators=(',', ':'))
