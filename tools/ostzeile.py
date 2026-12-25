"""Ostzeile des Roemerbergs (Samstagsberg) in Endqualitaet: Nr. 28, 26, 24, 22/20, 18, 16 und Markt 39.
Masse aus Quellen abgegriffen: Nr. 28 nach Reiffensteins Ansicht (R1329), Nr. 24 und 22/20 nach den Fotos von Mylius 1870
(Staedel St.F.4461, St.F.4528-2; 80 Bildpunkte = 1 m). Nr. 26, 18, 16, Markt 39 und alle Rueckseiten sind nach Texten geschaetzt.
s laeuft in der Front von links (Nord) nach rechts (Sued)."""
import math, random
import numpy as np
from shapely.geometry import Polygon, Point, box
from shapely.geometry.polygon import orient
import detail as d
from detail import *

ADR = {'Römerberg 28', 'Römerberg 26', 'Römerberg 24', 'Römerberg 22', 'Römerberg 20', 'Römerberg 18', 'Römerberg 16', 'Markt 39'}
FREI = None; R = random.Random(64)
SIMS = lambda z, a=.16: [(0, z - .2), (a * .35, z - .19), (a * .5, z - .11), (a, z - .07), (a * 1.08, z), (0, z + .03)]

def koerper(P0, lagen, mat, rueck='kalk_grau', grund=None, balk='balken'):
    """Stapelt Geschosse. lagen: (z0, z1, Ausladung je Kante, {Kante: (Fenster, Material, Zusatzloecher)}). Nebenseiten bekommen einfache Fenster."""
    vor_ = None; n = len(P0)
    for z0, z1, aus, F in lagen:
        Q = versetzt(P0, aus)
        if vor_ is not None and any(aus): N().flaeche(Polygon(Q).difference(Polygon(vor_).buffer(.001)), z0, balk, 1, unten=True)
        for i in range(n):
            f = Wand(Q[i], Q[(i + 1) % n])
            if i in F: fe, m, *ex = F[i]; stockwerk(f, f.L, z0, z1, fe, m, ex[0] if ex else ()); continue
            fr = [q for q in FREI(f, f.L, grund) if q[1] - q[0] > 1.6] if f.L > 1.6 else []; fe = []
            for a, b in fr:
                k = max(1, int((b - a) / 2.3)); fe += [(a + (j + .5) * (b - a) / k, z0 + .85, .85, min(1.35, z1 - z0 - 1.15), dict(beklei='lack_ocker', bb=.08, quer=(1, 2, 1), kaempfer=.66)) for j in range(k)]
            if z1 - z0 < 1.9: fe = []
            stockwerk(f, f.L, z0, z1, fe, rueck, cell=1)
        vor_ = Q
    return vor_
def N(): return d.N

def giebeldach(Q, z0, h, hk, mat, fe=(), ov=.22, dach='schuppen', brett='lack_ocker', schuerze=0, seit=(.04, .04)):
    """Satteldach mit Giebel zur Front, Krueppelwalm der Hoehe hk vorn und hinten."""
    f = Wand(Q[0], Q[1]); L, c = f.L, f.L / 2; D = -min(f.inv(Q[2])[1], f.inv(Q[3])[1]); st = h / c; zk = z0 + h - hk; w = hk / st; hs = 1.35; vk = hk / hs
    sz = lambda x, y: ((x - f.p[0]) * f.r[0] + (y - f.p[1]) * f.r[1], (x - f.p[0]) * f.n[0] + (y - f.p[1]) * f.n[1]); welt = lambda pts: Polygon([f(s, t, 0)[:2] for s, t in pts])
    e2, e3 = f.inv(Q[2]), f.inv(Q[3]); G = welt([(-seit[0], ov), (L + seit[1], ov), (e2[0] + seit[1], e2[1] - ov), (e3[0] - seit[0], e3[1] - ov)]); zd = lambda x, y: z0 + h - st * np.abs(sz(x, y)[0] - c); la = math.hypot(1, st)
    hv = welt([(c - w, ov), (c + w, ov), (c, -vk)]) if hk else Polygon(); hh = welt([(c - w, -D - ov), (c, -D + vk), (c + w, -D - ov)]) if hk else Polygon()
    for sg in (-1, 1):
        H = welt([(c, 40), (c, -60), (c + sg * 50, -60), (c + sg * 50, 40)]).intersection(G).difference(hv).difference(hh)
        N().flaeche(H, zd, dach, 1.2, uv=lambda x, y: (sz(x, y)[1], -np.abs(sz(x, y)[0] - c) * la)); N().flaeche(H.difference(Polygon(Q)), lambda x, y: zd(x, y) - .05, 'balken', 2, unten=True)
    if hk:
        lh = math.hypot(1, hs); N().flaeche(hv, lambda x, y: zk + (ov - sz(x, y)[1]) * hs * hk / (hk + ov * hs), dach, 1, uv=lambda x, y: (sz(x, y)[0], -sz(x, y)[1] * lh)); N().flaeche(hh, lambda x, y: zk + (sz(x, y)[1] + D + ov) * hs * hk / (hk + ov * hs), dach, 1, uv=lambda x, y: (sz(x, y)[0], sz(x, y)[1] * lh))
    gi = [(0, z0), (L, z0), (c + w, zk), (c - w, zk)] if hk else [(0, z0), (L, z0), (c, z0 + h)]
    wandpoly(f, Polygon(gi).difference(unary_union([box(s - b / 2, z, s + b / 2, z + k) for s, z, b, k, *_ in fe])) if fe else Polygon(gi), mat, .5)
    for s, z, b, k, *o in fe: fenster(f, s, z, b, k, **{'laib': 'lack_weiss', 'tief': .05, 'var': int(s * 5 + z), **(o[0] if o else {})})
    g = Wand(Q[2], Q[3]); wandpoly(g, Polygon([(0, z0), (g.L, z0), (g.L * (.5 + w / L), zk), (g.L * (.5 - w / L), zk)] if hk else [(0, z0), (g.L, z0), (g.L / 2, z0 + h)]), 'schuppenwand', 1)
    b = .17                                                                                   # Windbretter
    for sg in (-1, 1):
        o = seit[sg > 0]; a = [(c + sg * (c + o), z0 - o * st), (c + sg * w, zk)]; platte(f, Polygon([a[0], a[1], (a[1][0], a[1][1] - b * la), (a[0][0], a[0][1] - b * la)]).buffer(0), ov - .05, ov, brett)
    if hk: profil(f, c - w - .12, c + w + .12, [(0, zk - .12), (ov - .02, zk - .1), (ov + .05, zk + .02), (0, zk + .1)], brett)
    if schuerze: pult(f, -seit[0], L + seit[1], z0 + schuerze, schuerze, .42)
    K = f(c, -D * .55, 0); x, y = K[0], K[1]; N().prisma([(x - .3, y - .42), (x + .3, y - .42), (x + .3, y + .42), (x - .3, y + .42)], z0 + h * .7, z0 + h + 1.05, 'ziegel', 'dunkel', 1); N().prisma([(x - .36, y - .48), (x + .36, y - .48), (x + .36, y + .48), (x - .36, y + .48)], z0 + h + 1.05, z0 + h + 1.17, 'werkstein', 'dunkel', 1)
    first = f(c, -vk if hk else ov, z0 + h + .03), f(c, -D + (vk if hk else 0), z0 + h + .03); stab(*first, .07, 'blei', 6)

def pult(f, s0, s1, z, h, aus, mat='schuppen', zu=(1, 1)):
    """Kleines Schieferdach ueber einem Geschossrand, Oberkante z."""
    l = math.hypot(h, aus); N().quad(f(s0, aus, z - h), f(s1, aus, z - h), f(s1, 0, z), f(s0, 0, z), mat, .6, (s0, 0, s1, l)); N().quad(f(s0, 0, z - h - .02), f(s1, 0, z - h - .02), f(s1, aus, z - h - .02), f(s0, aus, z - h - .02), 'balken', 1); kiste(f, s0, s1, aus - .05, aus, z - h - .05, z - h, 'balken')
    for s, k in ((s0, zu[0]), (s1, zu[1])):
        if k: P = [f(s, 0, z - h), f(s, aus, z - h), f(s, 0, z)]; N().add('balken', P, [(0, 0), (1, 0), (0, 1)], [(0, 1, 2), (0, 2, 1)])

def gaube(f, s, t, z, w, h, st, mat='lack_ocker', dach='schuppen', fe=True, gh=None):
    """Stehende Gaube mit Satteldach. f: Wand, t: Tiefe der Gaubenfront, st: Dachneigung dahinter."""
    a, b = s - w / 2, s + w / 2; gh = gh or w * .55; T = h / st; o = .08; g = vor(f, t)
    if fe: wandpoly(g, box(a, z, b, z + h).difference(box(a + .1, z + .12, b - .1, z + h - .08)), mat, 1); fenster(g, s, z + .12, w - .2, h - .2, tief=.05, kaempfer=None if h < .9 else .66, quer=(1, 2, 1), beklei=None, bank=False, var=3, laib=mat)
    else: wandpoly(g, box(a, z, b, z + h), mat, 1)
    P = [g(a, 0, z + h), g(b, 0, z + h), g(s, 0, z + h + gh)]; N().add(mat, P, [(0, 0), (w, 0), (w / 2, gh)], [(0, 1, 2)])
    for x, sg in ((a, -1), (b, 1)): P = [g(x, 0, z), g(x, -T, z + h), g(x, 0, z + h)]; N().add(dach, P, [(0, 0), (T, h), (0, h)], [(0, 1, 2), (0, 2, 1)])
    zt = z + h - o * gh / (w / 2); l = math.hypot(w / 2 + o, gh * (1 + 2 * o / w)); TT = T + gh / st
    N().quad(g(a - o, .1, zt), g(s, .1, z + h + gh), g(s, -TT, z + h + gh), g(a - o, -T, zt), dach, 1, (0, 0, l, T)); N().quad(g(s, .1, z + h + gh), g(b + o, .1, zt), g(b + o, -T, zt), g(s, -TT, z + h + gh), dach, 1, (0, 0, l, T))
    for x in (a - o, b + o): V = [g(x, .1, zt - .02), g(s, .1, z + h + gh - .02), g(s, -.05, z + h + gh - .02), g(x, -.05, zt - .02)]; V = V[::-1] if x < s else V; N().add(mat, V, [(0, 0), (1, 0), (1, .1), (0, .1)], [(0, 1, 2), (0, 2, 3), (0, 2, 1), (0, 3, 2)])
    for x in (a - o, b + o): stab(g(x, .1, zt), g(s, .1, z + h + gh), .02, mat, 4)
def spitze(x, y, z, k=1): N().drehkoerper(x, y, [(.05, z - .2), (.03, z + .35 * k), (.13 * k, z + .42 * k), (.13 * k, z + .47 * k), (.03, z + .55 * k), (.012, z + 1.1 * k), (0, z + 1.12 * k)], 'blei', 8)
def fallrohr(f, s, t, z, z0=.1, knick=()):
    p = [(t, z)] + list(knick); q = f(s, p[0][0], p[0][1])
    for a, b in p[1:] + [(p[-1][0], z0)]: e = f(s, a, b); stab(q, e, .05, 'blei', 8); q = e
    for y in np.arange(z0 + 1, p[-1][1], 1.9): N().drehkoerper(*f(s, p[-1][0], 0)[:2], [(.06, y), (.065, y + .02), (.065, y + .05), (.06, y + .07)], 'blei', 8)

# ---------------------------------------------------------------- Nr. 24 Wilder Mann (Foto 1870)
def wilder_mann(P, i):
    A = [.88, 2.57, 4.28, 6.0]; w = 1.06; W = 'lack_weiss'; o1 = dict(quer=(1, 3, 2), gitter=True, bb=.13); o2 = dict(quer=(1, 3, 1), kaempfer=.76, gitter=True, bb=.13); L0 = Wand(P[0], P[1]).L
    e = [(0, 4.3, [0] * 4, {0: ([], 'quader_hell', [box(.2, .15, 1.55, 3.55), box(1.9, .1, 3.24, 3.55), box(3.66, 1.2, 4.9, 3.5), box(5.38, 1.2, 6.62, 3.5)])}),
         (4.3, 7.5, [.22, 0, .1, 0], {0: ([(s, 4.98, w, 2.2, o1) for s in A], 'kalk_weiss')}), (7.5, 14.0, [.34, 0, .2, 0], {0: ([(s, 8.35, w, 1.85, o2) for s in A] + [(s, 11.6, w, 1.7, o2) for s in A], 'kalk_weiss')})]
    Q = koerper(P, e, 'kalk_weiss', grund=i); f = Wand(P[0], P[1]); g = Wand(*versetzt(P, [.22, 0, 0, 0])[:2]); k = Wand(Q[0], Q[1]); Z = 'quader_hell'
    for s in (4.28, 6.0): fenster(f, s, 1.2, 1.24, 2.3, tief=.14, quer=(1, 3, 1), kaempfer=.72, laib=Z, beklei=None)
    laibung(f, box(1.9, .1, 3.24, 3.55), .3, Z); T = vor(f, -.3); kiste(T, 1.9, 3.24, -.05, .1, 2.62, 2.74, 'lack_ocker'); N().quad(T(1.9, 0, 2.74), T(3.24, 0, 2.74), T(3.24, 0, 3.55), T(1.9, 0, 3.55), 'scheibe', 9)   # Tuer mit Oberlicht
    for s in (1.94, 2.25, 2.57, 2.89, 3.2): kiste(T, s - .025, s + .025, 0, .05, 2.74, 3.55, 'lack_ocker')
    kiste(T, 1.9, 3.24, 0, .05, 3.48, 3.55, 'lack_ocker'); raum(T, 1.9, 3.24, .1, 3.55, 1.7, vorn=-.05); tuer(T, 2.57, 3.24, .1, 2.62, 0, 'lack_braun');
    tuer(vor(T, .02), 1.93, 1.99, .1, 2.6, 0, 'lack_braun', felder=()); laibung(f, box(.2, .15, 1.55, 3.55), .14, Z); T = vor(f, -.14)       # Laden mit geschlossenem Holzladen
    kiste(T, .2, 1.55, -.05, .06, .15, .72, 'lack_grau'); kassette(T, .28, .84, .22, .64, .061, 'lack_grau'); kassette(T, .91, 1.47, .22, .64, .061, 'lack_grau'); kiste(T, .24, 1.51, -.05, .03, .72, 2.75, 'balken_hell'); kiste(T, .2, 1.55, -.05, .07, 2.75, 2.85, 'lack_grau'); N().quad(T(.2, 0, 2.85), T(1.55, 0, 2.85), T(1.55, 0, 3.55), T(.2, 0, 3.55), 'zimmer', 9, (.255, .1, .495, .9))
    for s in (.225, .54, .875, 1.21, 1.525): kiste(T, s - .025, s + .025, 0, .05, 2.85, 3.55, 'lack_grau')
    kiste(f, 0, L0, 0, .06, 0, .3, 'quader_hell'); profil(f, 0, L0, [(0, 3.72), (.05, 3.74), (.06, 3.82), (.13, 3.86), (.14, 3.92), (0, 3.95)], Z); profil(f, 0, L0, [(0, 4.08), (.06, 4.1), (.1, 4.2), (.2, 4.26), (.22, 4.3)], 'balken')
    for q, y0, y1 in ((g, 4.62, 7.3), (k, 7.9, 13.55)):
        for a, b in zip([-.5] + A, A + [L0 + .5]): m = (a + b) / 2; a, b = max(0, m - .2), min(L0, m + .2); (b - a > .1) and kiste(q, a, b, 0, .035, y0, y1, 'kalk_weiss', cell=1)
    profil(g, 0, L0, [(0, 4.3), (.05, 4.32), (.07, 4.4), (.03, 4.46), (0, 4.62)], 'kalk_weiss'); profil(g, 0, L0, [(0, 7.28), (.04, 7.3), (.1, 7.42), (.12, 7.5)], 'kalk_weiss'); profil(k, 0, L0, [(0, 7.5), (.05, 7.52), (.07, 7.6), (.03, 7.66), (0, 7.8)], 'kalk_weiss')
    for s in A:
        for z in (10.2, 13.3): kiste(k, s - .62, s + .62, 0, .15, z, z + .3 if z < 11 else 13.56, 'kalk_weiss')                                                     # Rollkaesten
        for z in np.arange(9.83, 10.2, .055): kiste(k, s - .53, s + .53, .03, .05, z, z + .035, 'lack_braun')
    profil(k, -.05, L0 + .05, [(0, 13.6), (.06, 13.62), (.1, 13.74), (.2, 13.8), (.24, 13.95), (.38, 14.0), (.42, 14.12), (0, 14.16)], 'lack_weiss'); rinne(k, -.05, L0, .4, 14.16)
    K = lambda u, v, z: (*((np.array(Q[0]) * (1 - u) + np.array(Q[1]) * u) * (1 - v) + (np.array(Q[3]) * (1 - u) + np.array(Q[2]) * u) * v), z); pr = [(-.045, 14.12), (.02, 14.6), (.11, 16.7), (.5, 19.3), (.89, 16.7), (.98, 14.6), (1.04, 14.1)]; o = 0
    for (v0, a), (v1, b) in zip(pr, pr[1:]):
        l = math.hypot((v1 - v0) * 8.2, b - a)
        if a < b: N().quad(K(0, v0, a), K(1, v0, a), K(1, v1, b), K(0, v1, b), 'schuppen', 1, (0, o, L0, o + l))
        else: N().quad(K(1, v1, b), K(0, v1, b), K(0, v0, a), K(1, v0, a), 'schuppen', 1, (0, -o - l, L0, -o))
        o += l
    for u, s in ((0, -1), (1, 1)): V = [K(u, 0, 14)] + [K(u, *q) for q in pr] + [K(u, 1, 14)]; I = [(0, j, j + 1) for j in range(1, len(V) - 1)]; N().add('kalk_grau', V, [(q[1], q[2]) for q in V], I if u else [t[::-1] for t in I])
    for s in A: gaube(k, s, -.12, 14.55, 1.2, 1.55, 3.0, 'lack_weiss', gh=.28); profil(vor(k, -.12), s - .68, s + .68, [(0, 14.45), (.1, 14.48), (.12, 14.56), (0, 14.58)], 'lack_weiss')
    x, y, _ = K(.8, .45, 0); N().prisma([(x - .45, y - .3), (x + .45, y - .3), (x + .45, y + .3), (x - .45, y + .3)], 18, 20.6, 'ziegel', 'dunkel', 1)
    fallrohr(k, L0 - .08, .5, 14.12, knick=[(.14, 13.5), (.14, 7.6), (-.05, 7.3), (-.02, 4.4), (-.22, 4.1)])

# ---------------------------------------------------------------- Nr. 22/20 Kleiner Dachsberg und Schluessel (Fotos 1870)
def dachsberg(P, i):
    S = [.56, 1.63, 2.66, 3.69, 4.88, 6.0, 7.3, 8.45]; L = Wand(P[0], P[1]).L; w = 'kalk_warm'; q = dict(quer=(1, 3, 1), kaempfer=.72, bb=.07); z3 = dict(quer=(1, 3, 1), kaempfer=.7, bb=.07, beklei='lack_weiss')
    e = [(0, 3.62, [0] * 4, {0: ([], 'lack_grau', [box(.35, 0, 2.35, 3.3), box(2.45, 0, 4.0, 3.3), box(4.06, 0, 6.76, 3.3), box(6.8, 0, 8.95, 3.3)])}),
         (3.62, 4.96, [0] * 4, {0: ([], 'lack_braun', [box(.25, 3.76, 3.86, 4.8), box(4.32, 3.76, 6.25, 4.8), box(6.66, 3.76, 8.95, 4.8)])}),
         (4.96, 8.1, [.38, 0, 0, 0], {0: ([(s, 6.02, .78, 1.62, q) for s in S], w)}), (8.1, 11.05, [.52, 0, .2, 0], {0: ([(s, 9.15, .76, 1.3, q) for s in S], w)}), (11.05, 14.0, [.66, 0, .3, 0], {0: ([(s, 11.96, .72, 1.42, z3) for s in S], w)})]
    Q = koerper(P, e, w, grund=i); f = Wand(P[0], P[1]); a = Wand(*versetzt(P, [.38, 0, 0, 0])[:2]); b = Wand(*versetzt(P, [.52, 0, 0, 0])[:2]); c = Wand(Q[0], Q[1])
    ladenfront(f, .35, 2.35, .12, 3.3, 2, 'lack_grau', bruest=1.0, ober=.75, seed=1); ladenfront(f, 2.45, 4.0, .12, 3.3, 2, 'lack_grau', ober=.75, tueren=(0,), seed=2); ladenfront(f, 4.06, 6.76, .12, 3.3, 4, 'lack_gruen', bruest=.95, ober=.8, seed=3); ladenfront(f, 6.8, 8.95, .12, 3.3, 3, 'lack_gruen', bruest=.95, ober=.8, tueren=(0,), seed=4)
    for x, y in ((.35, 2.35), (2.45, 4.0), (4.06, 6.76), (6.8, 8.95)): kiste(f, x, y, -.4, .02, 0, .12, 'werkstein')
    for s in (.17, 2.4, 4.03, 6.78, 9.0): kiste(f, s - .11, s + .11, 0, .07, 0, 3.4, 'lack_grau' if s < 4 else 'lack_gruen'); kiste(f, s - .14, s + .14, 0, .1, 0, .35, 'werkstein')
    profil(f, 0, L, [(0, 3.36), (.08, 3.38), (.12, 3.5), (.3, 3.56), (.32, 3.66), (0, 3.68)], 'lack_braun')                                                     # Gesims mit Blumentoepfen
    for x, y, m in ((.25, 3.86, 4), (4.32, 6.25, 2), (6.66, 8.95, 3)):
        for j in range(m): u = x + (j + .5) * (y - x) / m; fenster(f, u, 3.76, (y - x) / m - .1, 1.04, quer=(2, 2, 1), kaempfer=None, beklei=None, bank=False, laib='lack_braun', farbe='lack_ocker', var=1 + j)
        for j in range(1, m): u = x + j * (y - x) / m; kiste(f, u - .05, u + .05, -.09, 0, 3.76, 4.8, 'lack_braun')
    for s in np.arange(.5, 8.9, .23):
        if min(abs(s - 4.09), abs(s - 6.46)) > .22 and R.random() < (.92 if s < 6.4 else .45): topfpflanze(f, s, .19, 3.67, R)
    for s in (.12, 4.09, 6.46, 9.05): knagge(f, s, .2, 4.96, 1.2, .37, 'lack_ocker')
    N().quad(a(2.27, .05, 5.02), a(5.8, .05, 5.02), a(5.8, .07, 6.0), a(2.27, .07, 6.0), 'schild', 9, (0, 0, 1, 1)); [kiste(a, x, y, 0, .085, u, v, 'lack_braun') for x, y, u, v in ((2.23, 5.84, 4.98, 5.03), (2.23, 5.84, 5.99, 6.03), (2.23, 2.28, 5.0, 6.0), (5.79, 5.84, 5.0, 6.0))]
    profil(a, 0, L, [(0, 4.94), (.05, 4.96), (.07, 5.0), (0, 5.02)], w)
    for q_, z in ((a, 8.1), (b, 11.05)): profil(q_, 0, L, [(0, z - .2), (.03, z - .19), (.05, z - .08), (.13, z - .02), (.14, z)], 'lack_braun')
    for q_, z in ((a, 6.0), (b, 9.13), (c, 11.94)): profil(q_, 0, L, [(0, z - .1), (.05, z - .08), (.08, z - .02), (.08, z), (0, z + .01)], 'lack_weiss')
    for x, y, m in ((.2, 2.0, .62), (2.06, 4.1, .62), (4.44, 6.45, .5), (6.87, 8.95, .5)): markise(a, x, y, 7.78, .72, .95, int(x * 9)); markise(b, x, y, 10.62, .62 if x < 4 else .3, .5 if x < 4 else .22, int(x * 7) + 3)
    markise(f, .3, 3.95, 3.3, 1.15, .95, 5); markise(f, 4.1, 6.74, 3.32, .5, .12, 8); markise(f, 6.82, 8.95, 3.32, .5, .14, 9); markise(f, 1.9, 3.9, 4.86, .42, .16, 6); markise(f, 6.7, 8.8, 4.86, .5, .55, 7)
    profil(c, -.1, L + .1, [(0, 13.5), (.05, 13.52), (.08, 13.68), (.2, 13.78), (.24, 13.92), (.4, 14.0), (.42, 14.1), (0, 14.12)], 'lack_braun')
    y = dict(quer=(1, 2, 1), bb=.07, bank=True); giebeldach(Q, 14.1, 6.6, 1.7, 'schuppenwand', [(s, 14.75, .7, 1.25, y) for s in (1.9, 2.85, 3.8, 4.95, 5.9, 6.95)] + [(s, 17.0, .62, 1.05, y) for s in (3.4, 4.6, 5.8)], schuerze=.55)
    fallrohr(c, L - .06, .45, 14.0, knick=[(.1, 13.4), (.1, 11.2), (-.05, 10.8), (-.05, 8.2), (-.55, 4.8)])
    x = Wand(P[0], P[1]); [kiste(vor(x, 0), s0, s1, .75, 1.3, .1, .72, 'balken_hell') for s0, s1 in ((4.0, 4.6),)]                                                    # Kiste vor dem Laden
    for s, t, r_ in ((7.75, .55, .34), (8.3, .6, .36), (8.75, .5, .3)): sack(x, s, t, .06, r_)
def sack(f, s, t, z, r): x, y, _ = f(s, t, 0); rund(x, y, [(r * .55, z), (r * .9, z + .03), (r, z + .14), (r * .98, z + .34), (r * .86, z + .52), (r * .6, z + .64), (r * .24, z + .7), (r * .2, z + .73), (r * .34, z + .8), (r * .3, z + .84), (0, z + .8)], 'sack', 20, s, lambda a, k: 1 + .07 * math.sin(3 * a + 7 * k + s) + .035 * math.sin(7 * a - 5 * k) + .05 * math.sin(13 * a) * (k > .5))

# ---------------------------------------------------------------- Nr. 28 Grosser Engel und Markt 39 Kleiner Engel (Reiffenstein R1329)
def relief_flaeche(f, c, t0, dt, z0, h):
    import relief; q = relief.engel(); nz, ns = 96, 92; hb = lambda k: .23 + 1.07 * k; l = math.hypot(dt, h); P, U = [], []
    for k in np.linspace(0, 1, nz + 1):
        for e in np.linspace(-1, 1, ns + 1): s = e * hb(k); x, y = min(relief.B - 1, max(0, int((s / 2.6 + .5) * relief.B))), min(relief.HO - 1, int((1 - k) * relief.HO)); o = float(q[y, x]) * 1.15; P.append(f(c + s, t0 + dt * k + o * h / l, z0 + h * k - o * dt / l)); U.append((s / 2.6 + .5, k))
    I = []; m = ns + 1
    for a in range(nz):
        for b in range(ns): k = a * m + b; I += [(k, k + 1, k + m + 1), (k, k + m + 1, k + m)]
    N().add('engel', P, U, I)
def engel(P, i):
    """P: gemeinsamer Koerper; Kante 0 Roemerberg, 1 Sued, 2 Ost, 3 Markt (s=0 Osten)."""
    f = Wand(P[0], P[1]); m = Wand(P[3], P[0]); st = 'werkstein'; ho = 'lack_rotbraun'; L, M = f.L, m.L; ow = dict(quer=(2, 3, 2), beklei=ho, farbe='lack_haut', bb=.07, kaempfer=.6, bank=False)
    mz = [(.68, 1.17), (1.5, 2.0), (3.05, 3.55), (3.84, 4.52), (4.86, 5.58)]; loch = [bogenform(a, b, 3.14, 4.0, 'vorhang', .13) for a, b in mz]; mm = [(.35, 1.1), (1.4, 2.15), (2.45, 3.2), (4.3, 5.0), (5.3, 6.0), (6.4, 7.1), (7.4, 8.0)]; lm = [bogenform(a, b, 3.14, 4.0, 'vorhang', .13) for a, b in mm]
    og = [(4.57, 7.15, [.35, .0, 0, .55]), (7.15, 9.55, [.55, 0, 0, .8]), (9.55, 11.6, [.62, 0, 0, .95])]; sch, kl = 'schuppenwand', 'kalk_gruen'; F = []
    for (z0, z1, a), fs, z, h in zip(og, ([(.22, .3), (4.25, .5), (5.0, .5)], [(.15, .5), (4.55, .5)], [(.15, .5), (4.55, .5)]), (5.52, 8.05, 10.25), (1.12, .95, .88)):
        q = Wand(*versetzt(P, a)[3:], versetzt(P, a)[0]); F.append((z0, z1, a, {0: ([(s + a[3], z, w, h, ow) for s, w in fs], sch), 3: ([(s, z, .62, h + .1, ow) for s in (4.75, 5.95, 7.6)] + [(s, z, .7, h + .1, dict(ow, beklei='lack_weiss', farbe='lack_weiss')) for s in (.6, 1.45, 2.3, 3.15)], sch)}))
    sg = [box(.55, .5, 2.27, 1.86), box(2.73, .5, 4.52, 1.86), box(4.85, 0, 5.56, 2.3)]; sm = [box(.4, .75, 1.6, 2.2), box(1.95, .12, 2.85, 2.25), box(3.15, .75, 3.75, 2.2), box(4.4, .5, 5.9, 1.95), box(6.3, .5, 7.9, 1.95)]
    Q = koerper(P, [(0, 2.36, [0] * 4, {0: ([], st, sg), 3: ([], st, sm)}), (2.36, 4.57, [0] * 4, {0: ([], st, loch), 3: ([], st, lm)})] + F, sch, 'schuppenwand', i)
    # Obergeschosse am Markt: Kleiner Engel (oestliche Haelfte) verputzt, Farbgrenze wie ueberliefert
    for z0, z1, a in og: V = versetzt(P, a); q = Wand(V[3], V[0]); fe = [box(s - .35, {4.57: 5.52, 7.15: 8.05, 9.55: 10.25}[z0], s + .35, {4.57: 6.74, 7.15: 9.1, 9.55: 11.23}[z0]) for s in (.6, 1.45, 2.3, 3.15)]; wandpoly(vor(q, .012), box(0, z0, 3.92, z1).difference(unary_union(fe)), kl, .5); kiste(q, 3.88, 4.0, 0, .05, z0, z1, 'lack_gruen')
    # Erdgeschoss Roemerberg: Pfeiler mit Diamantquadern, zwei Schaufenster, Rundbogentuer
    for a, b in ((.04, .5), (2.27, 2.73), (4.55, 4.82), (5.6, L)):
        kiste(f, a, b, 0, .1, .5, 1.88, st); kassette(f, a + .06, b - .06, .6, 1.8, .101, st, .03, -.02); kiste(f, a - .04, b + .04, 0, .15, 0, .42, st); diamant(f, a + .03, b - .03, .07, .37, .15, st, .07); profil(f, a - .04, b + .04, [(0, .4), (.15, .42), (.14, .47), (.1, .5)], st); profil(f, a - .03, b + .03, [(0, 1.86), (.1, 1.88), (.16, 1.95), (.16, 1.99), (0, 2.0)], st); kiste(f, a, b, 0, .1, 2.0, 2.3, st); diamant(f, a + .05, b - .05, 2.03, 2.27, .1, st, .05)
    for a, b, n in ((.55, 2.27, 2), (2.73, 4.52, 3)):
        kiste(f, a, b, 0, .08, .38, .5, st); laibung(f, box(a, .5, b, 1.86), .16, st); T = vor(f, -.16); raum(T, a, b, .5, 1.86, .8); N().quad(T(a, 0, .51), T(b, 0, .51), T(b, -.7, .51), T(a, -.7, .51), 'lack_braun', 9); N().quad(T(a, 0, .5), T(b, 0, .5), T(b, 0, 1.86), T(a, 0, 1.86), 'scheibe', 9)
        for x in np.linspace(a, b, n + 1): kiste(T, x - .04, x + .04, 0, .07, .5, 1.86, ho)
        for x in np.linspace(a, b, 2 * n + 1)[1::2]: kiste(T, x - .012, x + .012, 0, .03, .5, 1.86, 'lack_haut')
        for z in (.53, 1.2, 1.83): kiste(T, a, b, 0, .07, z - .035, z + .035, ho)
        for z in (.86, 1.52): kiste(T, a, b, 0, .03, z - .012, z + .012, 'lack_haut')
        c = (a + b) / 2; platte(f, Polygon([(a + .2, 2.03), (b - .2, 2.03), (b - .45, 2.2), (a + .45, 2.2)]), 0, .05, st); x = a + .15
        while x < b - .15: r_ = R.uniform(.05, .09); rund(*T(x, -.35, 0)[:2], [(r_, .5), (r_, .5 + r_ * 3), (r_ * .4, .5 + r_ * 4), (0, .5 + r_ * 4.2)], R.choice(['ware1', 'ware2', 'ware3', 'ware4']), 8); x += .22
    for (a, b, u, v), n, mt, ob in (((.4, 1.6, .75, 2.2), 2, 'lack_weiss', .45), ((3.15, 3.75, .75, 2.2), 1, 'lack_weiss', .45), ((4.4, 5.9, .5, 1.95), 3, ho, 0), ((6.3, 7.9, .5, 1.95), 3, ho, 0)):
        laibung(m, box(a, u, b, v), .14, st); ladenfront(vor(m, -.14), a, b, u, v, n, mt, bruest=.03, ober=ob, seed=int(a * 10)); platte(m, box(a - .1, u - .1, b + .1, v + .08).difference(box(a, u, b, v)), 0, .045, st)
    laibung(m, box(1.95, .12, 2.85, 2.25), .2, st); T = vor(m, -.2); raum(T, 1.95, 2.85, 1.85, 2.25, .6); kiste(T, 1.95, 2.85, -.06, .2, 0, .13, st); tuer(T, 1.95, 2.85, .13, 1.9, 0, 'lack_gruen'); N().quad(T(1.95, 0, 1.9), T(2.85, 0, 1.9), T(2.85, 0, 2.25), T(1.95, 0, 2.25), 'scheibe', 9); kiste(T, 1.95, 2.85, 0, .06, 1.87, 1.94, 'lack_gruen')
    for a, b in ((0, .24), (1.68, 1.88), (2.92, 3.02), (4.0, 4.28), (6.02, 6.18), (M - .5, M)): kiste(m, a, b, 0, .08, .4, 2.3, st); kiste(m, a - .02, b + .02, 0, .12, 0, .4, st)
    laibung(f, box(4.85, 0, 5.56, 2.3), .22, st); T = vor(f, -.22); raum(T, 4.85, 5.56, 1.8, 2.3, .6); kiste(T, 4.85, 5.56, -.06, .22, 0, .14, st); tuer(T, 4.85, 5.56, .14, 1.86, 0, 'lack_tuer', ((.06, .44), (.5, .94))); N().drehkoerper(*T(5.2, .05, 0)[:2], [(0, 1.27), (.06, 1.3), (.075, 1.36), (.05, 1.42), (0, 1.44)], 'gold', 8); N().quad(T(4.85, 0, 1.9), T(5.56, 0, 1.9), T(5.56, 0, 2.3), T(4.85, 0, 2.3), 'scheibe', 9); [stab(T(5.2 + x, .02, 1.9), T(5.2 + x * 2.2, .02, 2.3), .009, 'eisen', 4) for x in (-.24, -.12, 0, .12, .24)]; kiste(T, 4.85, 5.56, 0, .08, 1.84, 1.92, ho)
    platte(f, box(4.85, 1.9, 5.56, 2.3).difference(bogenform(4.87, 5.54, 1.5, 2.27, 'stich', .33)), -.02, .01, st); kiste(f, 4.78, 5.62, 0, .45, 0, .14, 'sandplatten')
    for q, l in ((f, L), (m, M)): profil(q, -.02, l + .02, [(0, 2.32), (.1, 2.34), (.13, 2.4), (.2, 2.44), (.22, 2.5), (0, 2.54)], st)
    # Bobbelage: Fenster mit Vorhangbogen
    for q, F_, H_ in ((f, mz, loch), (m, mm, lm)):
        for (a, b), h_ in zip(F_, H_):
            laibung(q, h_, .12, st); fenster(vor(q, -.1), (a + b) / 2, 3.12, b - a, .92, quer=(1, 2, 1), kaempfer=None, farbe=ho, beklei=None, bank=False, laib=st, var=int(a * 3)); rand = bogenform(a - .08, b + .08, 3.6, 4.09, 'vorhang', .13).difference(h_).difference(box(a, 3.0, b, 3.95)); platte(q, rand, 0, .05, st); profil(q, a - .06, b + .06, [(0, 3.05), (.05, 3.07), (.07, 3.12), (0, 3.14)], st)
        for a, b in zip(F_, F_[1:]): x = (a[1] + b[0]) / 2; kiste(q, x - .05, x + .05, 0, .05, 2.6, 4.2, st)
    for q, l, o in ((f, L, .35), (m, M, .55)):
        kiste(q, -.03, l + .03, 0, .06, 4.34, 4.57, 'balken'); V = Wand(*(versetzt(P, og[0][2])[:2] if q is f else versetzt(P, og[0][2])[3:] + versetzt(P, og[0][2])[:1])); profil(V, 0, V.L, [(0, 4.55), (.06, 4.57), (.08, 4.66), (0, 4.72)], 'balken')
        for s in np.arange(.35, l, .62): kiste(q, s - .07, s + .07, 0, o + .02, 4.42, 4.57, 'balken')
    for s in (4.68, 5.72): knagge(f, s, .17, 4.42, .6, .3, st)
    for s in (.2, 2.3, 4.0, 6.2): knagge(m, s, .17, 4.42, .6, .45, st)
    x, y = f.p; rund(x, y, [(.03, 2.98), (.09, 3.02), (.12, 3.08), (.07, 3.14), (.1, 3.2), (.17, 3.45), (.27, 3.72), (.3, 3.74), (.3, 3.8), (.26, 3.83), (.33, 4.0), (.42, 4.12), (.47, 4.14), (.47, 4.2), (.43, 4.22), (.5, 4.32), (.54, 4.34), (.54, 4.5)], st, 24); x, y = m.p; rund(x, y, [(.03, 3.1), (.09, 3.14), (.11, 3.2), (.07, 3.26), (.16, 3.6), (.24, 3.8), (.27, 3.82), (.27, 3.88), (.23, 3.9), (.33, 4.15), (.4, 4.22), (.4, 4.4)], st, 20)
    # Schieferschuerzen, Balkenkoepfe und geschnitzte Knaggen ueber den Geschossen
    for (z0, z1, a), nx in zip(og, og[1:] + [None]):
        V = versetzt(P, a); q0, q3 = Wand(V[0], V[1]), Wand(V[3], V[0])
        if nx:
            U = versetzt(P, nx[2])
            for q, l in ((Wand(U[0], U[1]), 0), (Wand(U[3], U[0]), 1)): pult(q, 0 if l else -.15, q.L + (.15 if l else 0), z1 + .3, .22, .16); kiste(q, 0, q.L, -.1, .02, z1 - .16, z1 + .06, 'balken')
            if z0 < 5:
                for s in (4.4 + a[3], 5.62 + a[3]): knagge(q0, s, .14, z1 - .14, .5, .2, 'lack_schnitz')
                for s in (.2, 1.9, 3.94, 5.3, 6.9): knagge(q3, s, .14, z1 - .14, .5, .25, 'lack_schnitz')
    # Erker auf geschnitztem Dreieck
    V = versetzt(P, og[0][2]); base = Wand(V[0], V[1]); dx = og[0][2][3]; s0, s1 = 1.05 + dx, 3.8 + dx; tx = .72; prev = None
    for (z0, z1, a), o, z, h in zip(og, (.0, .1, .16), (5.68, 8.17, 10.39), (1.1, 1.0, .8)):
        z1 += .25 if z0 > 9 else .15; z0 += .1 if z0 < 5 else .15; vv = versetzt(P, a); b = Wand(vv[0], vv[1]); e = a[3] - dx; E = [b(s0 + e - o, tx + o, 0)[:2], b(s1 + e + o, tx + o, 0)[:2], b(s1 + e + o, -.02, 0)[:2], b(s0 + e - o, -.02, 0)[:2]]; q = Wand(E[0], E[1]); stockwerk(q, q.L, z0, z1, [(.72 + o, z, .5, h, ow), (q.L - .72 - o, z, .5, h, ow)], sch)
        for A, B in ((E[1], E[2]), (E[3], E[0])): g = Wand(A, B); stockwerk(g, g.L, z0, z1, [(g.L / 2, z, .4, h, ow)], sch)
        N().flaeche(Polygon(E), z0, 'balken', 1, unten=True); pult(q, -.12, q.L + .12, z0 + .24, .24, .16)
        for A, B in ((E[1], E[2]), (E[3], E[0])): pult(Wand(A, B), 0, Wand(A, B).L, z0 + .24, .24, .14, zu=(0, 0))
        kiste(q, -.03, q.L + .03, -.1, .03, z0 - .2, z0, 'balken')
        if prev: [knagge(prev, s, .15, z0 - .18, .55, .16, 'lack_schnitz') for s in (.12, prev.L / 2, prev.L - .12)]
        prev = q; oben = q
    c = 2.5; top = 4.5; F0, F1 = [f(1.12, .02 + .35 + tx, top), f(3.72, .02 + .35 + tx, top)], [f(c - .23, .12, 2.6), f(c + .23, .12, 2.6)]; sc = 'lack_schnitz'
    relief_flaeche(f, c, .12, .97, 2.6, 1.9); W0, W1 = f(1.12, 0, top), f(3.72, 0, top); N().add(sc, [F1[0], F0[0], W0, f(c - .23, 0, 2.6)], [(0, 0), (1, 2), (0, 2), (0, 0)], [(0, 1, 2), (0, 2, 3)]); N().add(sc, [F1[1], f(c + .23, 0, 2.6), W1, F0[1]], [(0, 0), (0, 0), (0, 2), (1, 2)], [(0, 1, 2), (0, 2, 3)]); kiste(f, .98, 3.86, 0, 1.12, 4.44, 4.67, 'balken')
    ebene = lambda s, t, z: f(s, .12 + (z - 2.6) / 1.9 * .97 + t, z)                                                                                                    # schraege Schnitzflaeche
    for sg in (-1, 1): stab(ebene(c + sg * .23, .0, 2.6), ebene(c + sg * 1.3, .0, 4.45), .07, ho, 8); stab(ebene(c + sg * .23, .045, 2.6), ebene(c + sg * 1.3, .045, 4.45), .03, sc, 6)
    kiste(f, c - .34, c + .34, 0, .3, 2.5, 2.62, st); kiste(f, c - .28, c + .28, 0, .22, 2.38, 2.5, st)
    # Dach: First laeuft parallel zum Platz ueber beide Haeuser, Giebel zum Markt, kleiner Krueppelwalm
    q = Wand(Q[0], Q[1]); D = 8.5; z0, zr = 11.6, 17.2; h = zr - z0; L_ = q.L; tm = D / 2 - .1; o = .3; stg = h / tm; zf = lambda t: z0 + h * (1 - abs(t + tm) / tm)
    for sg in (0, 1):
        t0, t1 = (o, -tm) if sg == 0 else (-2 * tm - o, -tm); w = lambda s, t: q(s, t, zf(t)); l = math.hypot(h, tm) * (1 + o / tm); k = .72; tk = t0 + (t1 - t0) * k; pts = [(0 - .15, t0), (L_ + .1, t0), (L_ + .1, tk), (L_ - .9, t1), (.75, t1), (-.15, tk)]
        J = [(0, 1, 2), (0, 2, 5), (5, 2, 3), (5, 3, 4)]; J = J if sg == 0 else [j[::-1] for j in J]; T = Polygon(pts); X = d.Netz(); X.flaeche(T, 0, 'x', .8); A = X.m['x']; V = np.vstack(A['P']); I = np.vstack(A['I']); I = I if sg == 0 else I[:, ::-1]; ii = np.array([w(s, t) for s, t, _ in V]); nz = np.cross(ii[I[0][1]] - ii[I[0][0]], ii[I[0][2]] - ii[I[0][0]])[2]; N().add('schuppen', ii, [(s, abs(t - t0) * l / abs(t1 - t0) * 1.0) for s, t, _ in V], I if nz > 0 else I[:, ::-1])
    kf = lambda s: q(s, -tm, zr); zk = zf(o + (-tm - o) * .72); ta, tb = o + (-tm - o) * .72, -2 * tm - o + (tm + o) * .72
    for s, e, g in ((-.15, .75, 1), (L_ + .1, L_ - .9, 0)): V = [q(s, tb, zk), q(s, ta, zk), kf(e)]; V = V if g else [V[1], V[0], V[2]]; N().add('schuppen', V, [(0, 0), (ta - tb, 0), ((ta - tb) / 2, 2)], [(0, 1, 2)])
    gm = Wand(Q[3], Q[0]); a = gm.L; fx = lambda t: gm.inv(q(0, t, 0))[0]; gp = Polygon([(fx(-2 * tm), z0), (fx(0), z0), (fx(ta), zf(ta) - .05), (fx(tb), zf(tb) - .05)]); fe = [(fx(-tm) + x, z, .62, 1.0) for x, z in ((-1.75, 12.3), (-.6, 12.3), (.6, 12.3), (1.75, 12.3), (-.5, 14.3), (.5, 14.3))]
    wandpoly(gm, gp.difference(unary_union([box(s - b / 2, z, s + b / 2, z + k) for s, z, b, k in fe])), sch, .5); [fenster(gm, s, z, b, k, tief=.05, **{k_: v for k_, v in ow.items() if k_ != 'tief'}) for s, z, b, k in fe]; gs = Wand(Q[1], Q[2]); fx = lambda t: gs.inv(q(L_, t, 0))[0]; wandpoly(gs, Polygon([(fx(0), z0), (fx(-2 * tm), z0), (fx(tb), zk - .05), (fx(ta), zk - .05)]), sch, 1)
    for A, B in (((-.12, o), (-.12, ta)), ((-.12, -2 * tm - o), (-.12, tb))): stab(q(A[0], A[1], zf(A[1]) - .08), q(B[0], B[1], zf(B[1]) - .08), .08, ho, 4)
    profil(gm, -.1, a + .1, [(0, 11.4), (.08, 11.42), (.12, 11.56), (.2, 11.6), (0, 11.72)], ho); profil(q, -.15, L_ + .1, [(0, 11.3), (.05, 11.32), (.08, 11.42), (.24, 11.46), (.27, 11.5), (.27, 11.56), (0, 11.6)], ho); stab(kf(.75), kf(L_ - .9), .07, 'blei', 6)
    [spitze(*kf(s)[:2], zr) for s in (.75, L_ - .9)]
    for s, z in ((1.3, 12.35), (1.45, 14.15), (6.0, 12.35), (5.75, 14.15)): t = -(z - z0) / stg; gaube(q, s + (.0 if s < 2 else -.25), t + .28, z, .52, .5, stg, ho)
    # Achteckiges Tuermchen ueber dem Erker
    x, y, _ = oben(oben.L / 2, -.98, 0); w = math.atan2(oben.n[1], oben.n[0]) + math.pi / 8; ring = lambda r: [(x + r * math.cos(w + k * math.pi / 4), y + r * math.sin(w + k * math.pi / 4)) for k in range(8)]
    E2 = Polygon([oben(-.15, .15, 0)[:2], oben(oben.L + .15, .15, 0)[:2], oben(oben.L + .15, -1.1, 0)[:2], oben(-.15, -1.1, 0)[:2]]); N().flaeche(E2, lambda X, Y: 11.85 + ((X - oben.p[0]) * -oben.n[0] + (Y - oben.p[1]) * -oben.n[1] + .15) * .55, 'schuppen', .7, uv=lambda X, Y: (Y, X)); profil(oben, -.15, oben.L + .15, [(0, 11.6), (.05, 11.62), (.08, 11.72), (.2, 11.78), (.2, 11.86), (0, 11.9)], ho)
    N().stumpf(ring(1.02), 11.7, ring(1.02), 12.35, 'schuppenwand', .5); N().stumpf(ring(1.0), 12.35, ring(1.0), 13.75, 'kalk_ocker', .5)
    for k in range(8):
        g = Wand(ring(1.0)[k], ring(1.0)[(k + 1) % 8]); [kiste(g, a, b, -.02, .05, 12.35, 13.75, ho) for a, b in ((-.02, .09), (g.L - .09, g.L + .02))]; kiste(g, 0, g.L, 0, .07, 12.3, 12.47, ho); kiste(g, 0, g.L, 0, .06, 13.6, 13.75, ho); kassette(g, .12, g.L - .12, 12.52, 13.55, .005, 'kalk_ocker', .03, .02)
        for r_, dz in ((.1, 13.42),): N().drehkoerper(*g(g.L / 2, .03, 0)[:2], [(0, 13.3), (.07, 13.34), (.1, 13.42), (.06, 13.5), (0, 13.53)], 'gold', 6)
        kiste(g, -.12, g.L + .12, 0, .28, 13.72, 13.84, ho)
    N().stumpf(ring(1.42), 13.8, ring(1.02), 14.2, 'schuppen', .5); N().stumpf(ring(1.02), 14.2, ring(.04), 18.2, 'schuppen', .5); spitze(x, y, 18.1, 1.1); g = Wand(ring(1.0)[7], ring(1.0)[0]); gaube(Wand(ring(.8)[7], ring(.8)[0]), g.L / 2 - .08, .12, 14.95, .5, .5, 4.0, ho)

# ---------------------------------------------------------------- geschaetzte Haeuser
def greif(P, i):
    """Nr. 26: 1562, im 18. Jh. barock umgebaut, verputzt, Giebel verschiefert (Textquelle); Achsen und Hoehen geschaetzt."""
    f = Wand(P[0], P[1]); L = f.L; A = [L * k for k in (.19, .5, .81)]; st = 'werkstein'; w = 'kalk_ocker'; o = dict(quer=(1, 3, 1), kaempfer=.72, bb=.13, beklei=st, sturz=True); u = dict(o, sturz=False)
    tb, fa, fb = bogenform(L * .39, L * .61, .12, 3.05, 'korb', .25), bogenform(.3, L * .34, .75, 3.0, 'korb', .25), bogenform(L * .66, L - .3, .75, 3.0, 'korb', .25)
    Q = koerper(P, [(0, 3.75, [0] * len(P), {0: ([], st, [tb, fa, fb])}), (3.75, 6.75, [.14] + [0] * (len(P) - 1), {0: ([(s, 4.65, .92, 1.7, o) for s in A], w)}), (6.75, 12.3, [.24] + [0] * (len(P) - 1), {0: ([(s, 7.55, .9, 1.6, o) for s in A] + [(s, 10.3, .88, 1.35, u) for s in A], w)})], w, grund=i)
    for q in (tb, fa, fb): laibung(f, q, .22, st); platte(f, q.buffer(.13, join_style=2).difference(q).intersection(box(0, .2, L, 4)), 0, .05, st)
    T = vor(f, -.2); raum(T, L * .39, L * .61, 2.45, 3.05, .6); kiste(T, L * .39, L * .61, -.06, .2, 0, .13, st); tuer(T, L * .39, L * .61, .12, 2.5, 0, 'lack_tuer'); N().quad(T(L * .39, 0, 2.5), T(L * .61, 0, 2.5), T(L * .61, 0, 3.05), T(L * .39, 0, 3.05), 'scheibe', 9); kiste(T, L * .39, L * .61, 0, .06, 2.48, 2.56, 'lack_ocker')
    for a, b in ((.3, L * .34), (L * .66, L - .3)): fenster(vor(f, -.12), (a + b) / 2, .75, b - a, 2.25, tief=.1, quer=(1, 3, 1), kaempfer=.7, beklei=None, bank=False, farbe='lack_ocker', laib=st, var=3); profil(f, a - .1, b + .1, [(0, .62), (.08, .65), (.1, .75), (0, .77)], st)
    kiste(f, 0, L, 0, .06, 0, .35, st); kiste(f, L * .37, L * .63, 0, .4, 0, .12, 'sandplatten'); g = Wand(*versetzt(P, [.14] + [0] * (len(P) - 1))[:2]); k = Wand(Q[0], Q[1]); profil(f, 0, L, [(0, 3.5), (.05, 3.52), (.08, 3.64), (.2, 3.72), (.22, 3.8), (.14, 3.84)], st); profil(g, 0, L, [(0, 6.5), (.04, 6.52), (.06, 6.62), (.16, 6.7), (.18, 6.78), (.1, 6.82)], st); profil(k, 0, L, [(0, 9.55), (.04, 9.56), (.06, 9.64), (0, 9.66)], st)
    for q, a, b in ((g, 3.85, 6.5), (k, 6.85, 11.9)): [kiste(q, x, y, 0, .04, a, b, st, cell=1) for x, y in ((0, .24), (L - .24, L))]
    profil(k, -.05, L + .05, [(0, 11.9), (.06, 11.92), (.1, 12.05), (.24, 12.15), (.3, 12.3), (.32, 12.38), (0, 12.42)], st)
    y = dict(bb=.07)
    giebeldach(Q[:1] + Q[1:2] + [Q[2], Q[3]], 12.3, 4.9, 1.3, 'schuppenwand', [(L / 2 - .55, 13.0, .72, 1.2, y), (L / 2 + .55, 13.0, .72, 1.2, y)], schuerze=.45)
def laubenberg(P, i):
    """Nr. 18: vor 1500, niedrige Geschosse, Krueppelwalm, bis 1944 verschiefert, Erdgeschoss und 1. Stock im 18. Jh. erneuert (Textquelle)."""
    f = Wand(P[0], P[1]); L = f.L; st = 'werkstein'; A = [L * k for k in (.13, .37, .63, .87)]; o = dict(quer=(1, 3, 1), bb=.09, beklei='lack_weiss'); q = dict(quer=(1, 2, 1), bb=.08, beklei='lack_weiss')
    loch = [box(.35, .75, 1.9, 2.75), box(2.2, .1, 3.15, 2.75), box(3.45, .75, L - .35, 2.75)]
    Q = koerper(P, [(0, 3.2, [0] * 4, {0: ([], st, loch)}), (3.2, 5.95, [.12, 0, 0, 0], {0: ([(s, 4.0, .86, 1.5, o) for s in A], 'kalk_grau')}), (5.95, 8.3, [.5, 0, .2, 0], {0: ([(s, 6.75, .8, 1.15, q) for s in A], 'schuppenwand')}), (8.3, 10.6, [.72, 0, .3, 0], {0: ([(s, 9.05, .78, 1.1, q) for s in A], 'schuppenwand')})], 'schuppenwand', 'schuppenwand', i)
    for a, b, n in ((.35, 1.9, 3), (3.45, L - .35, 3)): laibung(f, box(a, .75, b, 2.75), .16, st); ladenfront(vor(f, -.16), a, b, .75, 2.75, 2, 'lack_tuer', bruest=.02, ober=.55, seed=int(a * 10)); platte(f, box(a - .12, .63, b + .12, 2.87).difference(box(a, .75, b, 2.75)), 0, .05, st)
    laibung(f, box(2.2, .1, 3.15, 2.75), .25, st); T = vor(f, -.25); raum(T, 2.2, 3.15, 2.1, 2.75, .6); kiste(T, 2.2, 3.15, -.06, .25, 0, .11, st); tuer(T, 2.2, 3.15, .1, 2.15, 0, 'lack_gruen'); N().quad(T(2.2, 0, 2.15), T(3.15, 0, 2.15), T(3.15, 0, 2.75), T(2.2, 0, 2.75), 'scheibe', 9); kiste(T, 2.2, 3.15, 0, .06, 2.12, 2.2, 'lack_gruen'); kiste(f, 2.05, 3.3, 0, .4, 0, .1, 'sandplatten'); profil(f, 0, L, [(0, 3.0), (.04, 3.02), (.07, 3.12), (.14, 3.2)], st)
    for a, z, u in (([.12, 0, 0, 0], 5.95, .38), ([.5, 0, .2, 0], 8.3, .22)): g = Wand(*versetzt(P, a)[:2]); [knagge(g, s, .15, z - .02, .62, u, 'lack_schnitz') for s in (.12, L / 2, L - .12)]
    for a, z in (([.5, 0, .2, 0], 5.95), ([.72, 0, .3, 0], 8.3)): g = Wand(*versetzt(P, a)[:2]); pult(g, 0, L, z + .26, .24, .16); kiste(g, 0, L, -.08, .02, z - .14, z + .03, 'balken')
    k = Wand(Q[0], Q[1]); kiste(k, 0, L, 0, .06, 10.3, 10.6, 'lack_schnitz'); [platte(k, Point(s, 10.45).buffer(.09), .05, .08, 'lack_schnitz') for s in np.arange(.25, L, .3)]; profil(k, -.05, L + .05, [(0, 10.58), (.2, 10.6), (.26, 10.7), (0, 10.74)], 'balken')
    y = dict(bb=.07); giebeldach(Q, 10.65, 5.6, 1.9, 'schuppenwand', [(L / 2 - 1, 11.35, .7, 1.05, y), (L / 2, 11.35, .7, 1.05, y), (L / 2 + 1, 11.35, .7, 1.05, y), (L / 2, 13.3, .62, .9, y)], schuerze=.45)
def garkueche(P, i):
    """Nr. 16: 1541 an den Streben, steinernes Erdgeschoss mit grossen Fenstern und Ecksaeulchen, rot gestrichen (Reiffenstein); Masse geschaetzt."""
    f = Wand(P[0], P[1]); g = Wand(P[1], P[2]); L = f.L; st = 'werkstein'; ro = 'kalk_rot'; A = [L * (k + .5) / 6 for k in range(6)]; B = [g.L * (k + .5) / 6 for k in range(6)]; o = dict(quer=(1, 3, 1), bb=.08, beklei='lack_ocker', farbe='lack_weiss')
    loch = [box(.45, .85, 2.35, 3.0), box(2.8, .1, 3.85, 3.0), box(4.3, .85, L - .55, 3.0)]; ls = [box(s - .6, .95, s + .6, 2.8) for s in (1.6, 4.2, 6.9)]
    Q = koerper(P, [(0, 3.5, [0] * 4, {0: ([], st, loch), 1: ([], st, ls)}), (3.5, 6.2, [.15, .15, 0, 0], {0: ([(s, 4.35, .84, 1.45, o) for s in A], ro), 1: ([(s, 4.35, .84, 1.45, o) for s in B], ro)}), (6.2, 8.8, [.55, .5, 0, 0], {0: ([(s, 7.0, .8, 1.3, o) for s in A], ro), 1: ([(s, 7.0, .8, 1.3, o) for s in B], ro)}), (8.8, 11.3, [.72, .66, 0, 0], {0: ([(s, 9.6, .78, 1.2, o) for s in A], ro), 1: ([(s, 9.6, .78, 1.2, o) for s in B], ro)})], ro, grund=i)
    for q, F_ in ((f, ((.45, 2.35), (4.3, L - .55))), (g, [(s - .6, s + .6) for s in (1.6, 4.2, 6.9)])):
        for a, b in F_:
            lo, hi = (.85, 3.0) if q is f else (.95, 2.8); laibung(q, box(a, lo, b, hi), .2, st); m = 3 if q is f else 1
            for j in range(m): u = (b - a) / m; fenster(vor(q, -.12), a + (j + .5) * u, lo, u - .08 * (m > 1), hi - lo, tief=.08, quer=(1, 3, 2), kaempfer=.6, beklei=None, bank=False, farbe='lack_tuer', laib=st, var=3 if j else 1)
            for j in range(1, m): u = a + j * (b - a) / m; kiste(q, u - .06, u + .06, -.2, 0, lo, hi, st)
            platte(q, box(a - .14, lo - .12, b + .14, hi + .14).difference(box(a, lo, b, hi)), 0, .06, st)
    laibung(f, box(2.8, .1, 3.85, 3.0), .28, st); T = vor(f, -.28); raum(T, 2.8, 3.85, 2.25, 3.0, .6); kiste(T, 2.8, 3.85, -.06, .28, 0, .11, st); tuer(T, 2.8, 3.85, .1, 2.3, 0, 'lack_tuer', fluegel=2); N().quad(T(2.8, 0, 2.3), T(3.85, 0, 2.3), T(3.85, 0, 3.0), T(2.8, 0, 3.0), 'scheibe', 9); kiste(T, 2.8, 3.85, 0, .06, 2.27, 2.35, 'lack_tuer'); platte(f, box(2.66, .1, 3.99, 3.14).difference(box(2.8, .1, 3.85, 3.0)), 0, .06, st); kiste(f, 2.6, 4.05, 0, .45, 0, .12, 'sandplatten')
    for q in (f, g): profil(q, 0, q.L, [(0, 3.28), (.05, 3.3), (.08, 3.42), (.16, 3.5)], st); kiste(q, 0, q.L, 0, .06, 0, .4, st)
    x, y = np.array(P[1]) + (f.n + g.n) * .06; N().prisma([(x - .2, y - .2), (x + .2, y - .2), (x + .2, y + .2), (x - .2, y + .2)], 0, .75, st, st, 1); rund(x, y, [(.2, .75), (.21, .8), (.17, .9), (.15, 1.0), (.14, 2.3), (.17, 2.34), (.17, 2.4), (.14, 2.44), (.2, 2.7), (.24, 2.8), (.24, 2.95), (.2, 3.4)], st, 10)
    for j, (a, z, u) in enumerate((([.15, .15, 0, 0], 6.2, .38), ([.55, .5, 0, 0], 8.8, .17))):
        V = versetzt(P, a)
        for q in (Wand(V[0], V[1]), Wand(V[1], V[2])): [knagge(q, s, .17, z - .02, .85, u, 'lack_schnitz') for s in np.linspace(.12, q.L - .12, 4)]; [kiste(q, s - .06, s + .06, 0, u, z - .16, z, 'balken') for s in np.arange(.5, q.L, .7)]
    for a, z in (([.55, .5, 0, 0], 6.2), ([.72, .66, 0, 0], 8.8)):
        V = versetzt(P, a)
        for q in (Wand(V[0], V[1]), Wand(V[1], V[2])): profil(q, 0, q.L, [(0, z), (.06, z + .02), (.09, z + .1), (.05, z + .2), (0, z + .24)], 'lack_schnitz')
    k = Wand(Q[0], Q[1]); e = Wand(Q[1], Q[2]); [profil(q, -.05, q.L + .05, [(0, 11.0), (.06, 11.02), (.1, 11.18), (.26, 11.26), (.3, 11.36), (0, 11.4)], 'lack_ocker') for q in (k, e)]
    y = dict(bb=.07, beklei='lack_ocker'); c = k.L / 2; giebeldach(Q, 11.3, 6.2, 1.6, 'schuppenwand', [(c + x, 12.05, .74, 1.15, y) for x in (-1.8, -.6, .6, 1.8)] + [(c + x, 14.4, .66, 1.0, y) for x in (-.5, .5)], schuerze=.5, seit=(.04, .28)); fallrohr(k, .06, .3, 11.3, knick=[(.1, 10.8), (.1, 8.9), (-.4, 5.9)])

def terrasse(P):
    """Plattenstreifen vor den Haeusern mit Kellerluken: Eisengitter und schraege Bohlendeckel (Reiffenstein)."""
    q = [Wand(P[i], P[i + 1]) for i in range(len(P) - 1)]; aussen = [w(0, 2.5, 0)[:2] for w in q] + [q[-1](q[-1].L, 2.5, 0)[:2]]; T = Polygon(P + aussen[::-1]).buffer(0); T = max(getattr(T, 'geoms', [T]), key=lambda g: g.area)
    N().flaeche(T, .07, 'sandplatten', .6)
    for a, b in zip(aussen, aussen[1:]): f = Wand(a, b); kiste(f, 0, f.L, -.22, .02, 0, .085, 'werkstein', cell=1)
    for w, s, br, art in ((q[0], 1.4, 1.5, 'd'), (q[0], 3.6, 1.5, 'd'), (q[1], .75, .9, 'g'), (q[2], 5.2, 1.3, 'd'), (q[3], .9, 1.2, 'g'), (q[4], 1.2, 1.5, 'd'), (q[5], 1.1, 1.2, 'g'), (q[6], 1.5, 1.5, 'd'), (q[6], 5.6, 1.5, 'g')):
        a, b = s - br / 2, s + br / 2; tt = 1.15 if art == 'd' else .55; kiste(w, a - .1, b + .1, .06, tt + .1, .0, .1, 'werkstein')
        if art == 'd':
            n = 6; h = .3
            for j in range(n): x, y = a + j * br / n + .012, a + (j + 1) * br / n - .012; N().quad(w(x, tt, .14), w(y, tt, .14), w(y, .1, .1 + h), w(x, .1, .1 + h), 'balken_hell', 9); N().quad(w(x, tt, .1), w(y, tt, .1), w(y, tt, .14), w(x, tt, .14), 'balken_hell', 9)
            for x, r_ in ((a, 1), (b, 0)): V = [w(x, .1, .1), w(x, tt, .1), w(x, tt, .14), w(x, .1, .1 + h)]; N().add('balken_hell', V, [(0, 0), (1, 0), (1, .1), (0, .3)], [(0, 1, 2), (0, 2, 3), (0, 2, 1), (0, 3, 2)])
            for t in (.35, .85): z = .105 + h - (t - .1) * (h - .04) / (tt - .1); kiste(w, a, b, t - .03, t + .03, z, z + .012, 'eisen')
        else:
            N().quad(w(a, tt, .104), w(b, tt, .104), w(b, .1, .104), w(a, .1, .104), 'dunkel', 9); [kiste(w, x - .012, x + .012, .1, tt, .105, .125, 'eisen') for x in np.arange(a + .05, b, .1)]; kiste(w, a, b, .3, .33, .11, .13, 'eisen')

def bauen(netz, H, frei, sperr):
    global FREI; d.N = netz; FREI = frei; ix = {h['adr']: i for i, h in enumerate(H)}; fehlt = ADR - set(ix)
    if fehlt: raise SystemExit(f'Ostzeile: Adressen fehlen {fehlt}')
    p = lambda a: [tuple(q) for q in orient(H[ix[a]]['poly'], 1).exterior.coords[:-1]]
    def ab(P, q): k = min(range(len(P)), key=lambda j: math.dist(P[j], q)); return P[k:] + P[:k]
    a28 = [(-169.1, -7.6), (-168.4, -13.4), (-160.6, -13.2), (-160.6, -7.4)]; engel(a28, ix['Römerberg 28'])
    koerper([(-163.5, -13.3), (-163.4, -14.9), (-160.6, -14.7), (-160.6, -13.2)], [(0, 3.4, [0] * 4, {}), (3.4, 6.4, [0] * 4, {}), (6.4, 9.4, [0] * 4, {})], 'kalk_grau', grund=ix['Markt 39']); netz.flaeche(Polygon([(-163.5, -13.2), (-163.4, -14.9), (-160.5, -14.8), (-160.5, -13.1)]), lambda x, y: 9.4 + (y + 15) * .5, 'schuppen', 1)
    greif([(-168.4, -13.4), (-168.0, -17.7), (-160.5, -17.9), (-160.6, -14.7)], ix['Römerberg 26']); wilder_mann(ab(p('Römerberg 24'), (-168.0, -17.7)), ix['Römerberg 24'])
    dachsberg([(-167.3, -25.0), (-166.9, -34.2), (-158.1, -34.2), (-159.3, -24.1)], ix['Römerberg 22']); laubenberg(ab(p('Römerberg 18'), (-166.9, -34.2)), ix['Römerberg 18']); garkueche(ab(p('Römerberg 16'), (-166.6, -39.5)), ix['Römerberg 16'])
    terrasse([(-169.1, -7.6), (-168.4, -13.4), (-168.0, -17.7), (-167.3, -25.0), (-167.1, -29.4), (-166.9, -34.2), (-166.6, -39.5), (-166.3, -47.0)])
