"""Schnitzwerk am Erkerfuss des Grossen Engel als Hoehenbild (nach Reiffenstein R1329: Engel mit Schriftband, Ranken, Rosettenfriese)."""
import math, functools
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter as G, distance_transform_edt as edt
B, HO = 1040, 852                                             # 2,60 m x 2,13 m, 400 Bildpunkte je Meter
@functools.lru_cache
def engel():
    h = np.zeros((HO, B)); m = B / 2
    def auf(zeichne, hoch, rund):
        nonlocal h; im = Image.new('L', (B, HO)); zeichne(ImageDraw.Draw(im)); d = edt(np.asarray(im) > 127); k = np.clip(d / rund, 0, 1); h = np.maximum(h, 0) + hoch * np.sqrt(1 - (1 - k) ** 2)
    P = lambda *q: [(m + x, y) for x, y in q]; sp = lambda q: [(2 * m - x, y) for x, y in q]
    def blatt(d, x, y, a, l, b):                             # Akanthusblatt aus fuenf Lappen
        for i, (da, k) in enumerate(((-1.0, .55), (-.5, .8), (0, 1), (.5, .8), (1.0, .55))):
            c, s = math.cos(a + da), math.sin(a + da); u = np.linspace(0, 1, 9); o = b * np.sin(u * math.pi) ** .8
            e = [(x + c * l * k * t - s * w, y + s * l * k * t + c * w) for t, w in zip(u, o)] + [(x + c * l * k * t + s * w, y + s * l * k * t - c * w) for t, w in zip(u[::-1], o[::-1])]; d.polygon(e, fill=255)
    rand = lambda y: 92 + (1 - y / HO) * 428                 # halbe Breite des Dreiecks
    for sg in (-1, 1):                                       # Ranken in den beiden Randstreifen
        def ranke(d):
            pt = [(m + sg * (rand(y) * .80 + 20 * math.sin(y / 34)), y) for y in range(130, 780, 4)]; d.line(pt, fill=255, width=11, joint='curve')
        auf(ranke, .02, 6)
        for j, y in enumerate(range(150, 780, 53)): auf(lambda d: blatt(d, m + sg * (rand(y) * .80 + 20 * math.sin(y / 34)), y, (-1 if j % 2 else 1) * .9 + (0 if sg > 0 else math.pi) * 1, 58, 11), .03, 9)
    for x0 in range(-3, 4):                                  # Rosettenfries
        def ros(d, x0=x0):
            for a in range(8): x, y = m + x0 * 92 + 17 * math.cos(a * .785), 88 + 17 * math.sin(a * .785); d.ellipse((x - 10, y - 10, x + 10, y + 10), fill=255)
        auf(ros, .024, 9); auf(lambda d, x0=x0: d.ellipse((m + x0 * 92 - 9, 79, m + x0 * 92 + 9, 97), fill=255), .02, 8)
    for x0 in range(-3, 3): auf(lambda d, x0=x0: d.polygon(P((x0 * 92 + 46, 62), (x0 * 92 + 60, 88), (x0 * 92 + 46, 114), (x0 * 92 + 32, 88)), fill=255), .022, 12)
    for y, w in ((36, 18), (142, 14)): auf(lambda d, y=y, w=w: d.rectangle((m - rand(y) * .62 - 30, y - w / 2, m + rand(y) * .62 + 30, y + w / 2), fill=255), .03, 7)
    for r in range(4):                                       # Fluegel: Federreihen
        for j in range(9 - r):
            for sg in (-1, 1):
                a = -2.72 + j * .20 - r * .04; l = 214 - 38 * r - abs(j - 1) * 9; x, y = 34, 292; c, s = math.cos(a), math.sin(a); u = np.linspace(.16, 1, 9); b = 13 * np.sin(np.linspace(.35, 1, 9) * math.pi) ** .5 + 1
                e = [(x - c * l * t - s * q, y + s * l * t * .8 + c * q) for t, q in zip(u, b)] + [(x - c * l * t + s * q, y + s * l * t * .8 - c * q) for t, q in zip(u[::-1], b[::-1])]; e = [(m + sg * a_, b_) for a_, b_ in e]; auf(lambda d: d.polygon(e, fill=255), .014, 7)
    auf(lambda d: d.ellipse((m - 62, 172, m + 62, 296), fill=255), .012, 6); auf(lambda d: d.ellipse((m - 52, 182, m + 52, 286), fill=0) or d.ellipse((m - 41, 193, m + 41, 278), fill=255), .03, 12)
    auf(lambda d: d.polygon(P((-26, 268), (26, 268), (62, 330), (54, 430), (92, 620), (60, 640), (-60, 640), (-92, 620), (-54, 430), (-62, 330)), fill=255), .055, 34)
    auf(lambda d: d.ellipse((m - 25, 200, m + 25, 268), fill=255), .05, 22)
    for x in (-60, -34, -10, 16, 42, 66): auf(lambda d, x=x: d.line(P((x * .5, 440), (x * .85, 530), (x * 1.12, 634)), fill=255, width=9, joint='curve'), .016, 5)
    for x in (-10, 10): h -= .012 * np.exp(-(((np.arange(B)[None] - m - x) / 5.5) ** 2 + ((np.arange(HO)[:, None] - 230) / 3.5) ** 2))
    auf(lambda d: d.line(P((0, 236), (0, 246)), fill=255, width=7), .01, 3)
    for sg in (-1, 1): auf(lambda d: d.line(P((sg * 48, 330), (sg * 96, 396), (sg * 60, 432)), fill=255, width=30, joint='curve'), .03, 14)
    band = [(x, 452 + 24 * math.sin(x / 48)) for x in range(-190, 191, 10)]; auf(lambda d: d.polygon(P(*[(x, y - 23) for x, y in band], *[(x, y + 23) for x, y in band[::-1]]), fill=255), .05, 7)
    for sg in (-1, 1): auf(lambda d: d.ellipse((m + sg * 190 - 24, 430 - sg * 18, m + sg * 190 + 24, 488 - sg * 18), fill=255), .03, 14)
    for y in (672, 716): auf(lambda d, y=y: [d.ellipse((m + x - 24, y - 18, m + x + 24, y + 18), fill=255) for x in (-52, 0, 52) if abs(x) < rand(y) * .5], .03, 16)
    auf(lambda d: blatt(d, m, 760, math.pi / 2, 70, 14), .03, 10)
    return G(h, 1.6)
