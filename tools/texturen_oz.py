"""Feine Oberflaechen fuer Haeuser in Endqualitaet (Ostzeile). Laeuft aus texturen.py heraus."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import gaussian_filter as G, distance_transform_edt as edt

def machen(S, yy, xx, noise, save, col, steine, OUT, R):
    g = lambda s, seed: (lambda a: a / a.std())(G(np.random.default_rng(seed).standard_normal((S, S)), s, mode='wrap'))
    # Kalkputz: Kellenstruktur, feine Haarrisse, Ausbluehungen, Laufspuren
    v = np.abs(g(26, 41)); riss = np.exp(-(v / .02) ** 2) * (g(60, 42) > .5)
    fleck = noise(120, 45, 16, seed=43); kelle = g((17, 40), 44); korn = g(1.0, 45); lauf = g((170, 4), 46)
    t = .91 + .028 * fleck + .014 * kelle + .012 * korn + .018 * lauf - .16 * riss
    c = col([.945, .93, .90], t); c[..., 2] -= .012 * np.clip(fleck, 0, 2); save('kalk', c, 1.5 * kelle + .55 * korn - 2.2 * riss, .2, 86)
    # Schuppenschiefer (altdeutsche Deckung, wie bei Reiffenstein gezeichnet)
    nr, nc = 16, 14; rh, cw = S / nr, S / nc; h = np.full((S, S), -9.); idm = np.zeros((S, S)); rng = np.random.default_rng(47)
    ton = rng.uniform(.82, 1.14, (nr, nc)); blau = rng.uniform(-.011, .011, (nr, nc)); jx = rng.uniform(-.1, .1, (nr, nc)); farb = np.zeros((S, S)); bl = np.zeros((S, S)); kante = np.ones((S, S))
    for r in range(nr):                                         # von unten nach oben decken: obere Reihe liegt auf der unteren
        for k in range(nc):
            cx, cy = (k + (r % 2) * .5 + jx[r, k]) * cw, r * rh
            dx = (xx - cx + S / 2) % S - S / 2; dy = (yy - cy + S / 2) % S - S / 2
            a = np.abs(dx) / (cw * .56); unten = rh * (.62 + .55 * np.sqrt(np.clip(1 - a ** 2.3, 0, 1)))       # runder Rand
            m = (a < 1) & (dy > -rh * .55) & (dy < unten); z = 1 + dy / rh * .55 - .02 * (nr - r) * 0
            neu = m & (z > h); h[neu] = z[neu]; farb[neu] = ton[r, k]; bl[neu] = blau[r, k]; kante[neu] = np.clip((unten - dy)[neu] / 5, 0, 1)
    h[h < 0] = 0; c = col([.275, .28, .29], farb * (.93 + .05 * g(3, 48) + .05 * g((2, 24), 49))) * (.5 + .5 * kante)[..., None]; c[..., 0] -= bl; c[..., 2] += bl
    save('schuppen', c, 5.5 * h + 1.2 * kante + .35 * g(1.6, 50), .55, 88)
    # glatter roter Sandstein fuer Werkstein und Schnitzwerk
    sch = g((3, 80), 51); save('werkstein', col([.575, .465, .41], .96 + .035 * g(46, 52) + .03 * g(1.3, 53) + .02 * g((9, 30), 51)), .6 * g(1.5, 54) + .35 * g((12, 4), 55) - 1.4 * np.clip(g(2.2, 71) - 2.3, 0, 1), .22, 86)
    # gestrichenes Holz: Pinselstrich, abgeplatzte Stellen
    st = g((70, 1.6), 56); ab = np.clip((g((22, 7), 57) - 2.9) * 3, 0, 1); save('lack', col([.90, .89, .86], .95 + .025 * st + .02 * g(50, 58)) * (1 - .4 * ab)[..., None], .4 * st - 1.2 * ab, .18, 84)
    # Sandsteinplatten der Terrasse, abgetreten
    idm, d = steine(4, 1.5, fuge=6, jit=.25); ti = R.uniform(.84, 1.12, idm.max() + 1)[idm]; b = R.uniform(-.02, .03, idm.max() + 1)[idm]
    c = col([.50, .425, .37], ti * (.94 + .05 * noise(5, 40, 110))) * (.55 + .45 * d)[..., None]; c[..., 0] += b; save('sandplatten', c, 3.2 * d + .7 * g(9, 60) + .3 * g(1.5, 61), .4, 86)
    # Rundes Kopfsteinpflaster nach Mylius 1870: fast quadratische Steine in Reihen
    # altes Fensterglas: leichte Wellen
    w = .8 * g(38, 62) + .3 * g((60, 14), 63); save('glas', col([.5, .5, .5], np.ones((S, S))), w * 6, .35, 80)
    # Zimmer hinter dem Glas: Gardinen, 4 Varianten nebeneinander (Atlas 4x1)
    W, H = 1024, 512; y, x = np.mgrid[0:H, 0:W]; a = np.zeros((H, W, 3)); q = x // 256; u = (x % 256) / 256; vv = y / H
    a[:] = np.array([.055, .05, .045]) * (1.5 - vv)[..., None]
    falt = .60 + .10 * np.sin(u * 80 + 3 * np.sin(vv * 4 + q)) + .05 * np.sin(u * 173 + q); st = np.array([.80, .77, .70])
    def m(k, wo): a[(q == k) & wo] = (st * falt[..., None])[(q == k) & wo]
    bo = .42 * np.exp(-((vv - .72) / .28) ** 2 * 1.2); m(0, (u < .46 - bo * .9 * (vv < .72) - .30 * (vv >= .72)) | (u > .54 + bo * .9 * (vv < .72) + .30 * (vv >= .72)) | (vv < .10))
    m(1, vv > .45 + .012 * np.sin(u * 60)); m(2, (u < .17) | (u > .83) | (vv < .13)); a[(q == 3) & (vv < .55)] *= .55
    Image.fromarray((np.clip(a, 0, 1) * 255).astype('u1')).filter(ImageFilter.GaussianBlur(.8)).save(OUT / 'zimmer.webp', quality=86)
    # Markisenstoff
    s2 = np.where((xx // 64) % 2 == 0, 1.0, .82); save('markise', col([.86, .82, .73], s2 * (.95 + .04 * g(20, 64) + .02 * g(1, 65))), .5 * g((60, 18), 66), .25, 82)
    # Ladenschild nach dem Foto von 1870
    from PIL import ImageFont
    W, H = 1100, 320; im = Image.new('RGB', (W, H), (38, 30, 27)); d = ImageDraw.Draw(im); F = lambda g: ImageFont.truetype(str(OUT.parents[2] / 'data/schrift/AbrilFatface-Regular.ttf'), g); w = (232, 226, 208)
    d.rectangle((6, 6, W - 7, H - 7), outline=(96, 74, 52), width=5); d.text((W / 2, 84), 'Samen-Handlung', font=F(128), fill=w, anchor='mm'); d.text((W / 2 + 10, 160), 'von', font=F(40), fill=w, anchor='mm'); d.text((W / 2, 234), 'L. C. Kahl.', font=F(124), fill=w, anchor='mm')
    for x in (120, W - 120):
        for a in range(8): d.ellipse((x + 24 * np.cos(a * .785) - 17, 238 + 24 * np.sin(a * .785) - 17, x + 24 * np.cos(a * .785) + 17, 238 + 24 * np.sin(a * .785) + 17), fill=w)
        d.ellipse((x - 13, 225, x + 13, 251), fill=(150, 120, 70))
    a = np.asarray(im, 'f8') / 255 * (.93 + .05 * np.random.default_rng(70).standard_normal((H, W, 1))); Image.fromarray((np.clip(a, 0, 1) * 255).astype('u1')).filter(ImageFilter.GaussianBlur(.6)).save(OUT / 'schild.webp', quality=88)
    # Geschnitzter Engel: Farbe aus Verschattung, Normalen aus dem Hoehenbild
    import relief; from scipy.ndimage import gaussian_filter
    h = relief.engel(); hh, ww = h.shape; tief = np.clip((h - gaussian_filter(h, 14)) * 18, -.45, .3); r = np.random.default_rng(72); mas = gaussian_filter(r.standard_normal(h.shape), (30, 1.2)); mas /= mas.std()
    f = np.array([.52, .39, .27])[None, None] * (.86 + tief + .035 * mas)[..., None]; dx, dy = np.gradient(h * 400, axis=1), np.gradient(h * 400, axis=0); n = np.dstack([-dx, dy, np.ones_like(h) * 1.1]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    Image.fromarray((np.clip(f, 0, 1) * 255).astype('u1')).save(OUT / 'engel.webp', quality=88); Image.fromarray(((n * .5 + .5) * 255).astype('u1')).save(OUT / 'engel_n.webp', quality=88)
