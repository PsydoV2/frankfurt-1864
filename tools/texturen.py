"""Erzeugt alle Oberflaechen prozedural (keine Fremdrechte): Farbe (.webp) + Normalen (_n.webp)."""
import numpy as np, pathlib, sys
from PIL import Image
from scipy.ndimage import gaussian_filter as G, distance_transform_edt as edt
OUT = pathlib.Path(__file__).resolve().parent.parent / 'web/public/tex'; OUT.mkdir(parents=True, exist_ok=True)
S = 1024; R = np.random.default_rng(1864)
yy, xx = np.mgrid[0:S, 0:S]

def noise(*sig, seed=None):
    r = np.random.default_rng(seed) if seed is not None else R
    o = 0
    for i, s in enumerate(sig):
        n = G(r.standard_normal((S, S)), s, mode='wrap'); o = o + n / n.std() / (i + 1)
    return o / np.std(o)

def save(name, rgb, h, k, q=82):
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * k; dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * k
    n = np.dstack([-dx, dy, np.ones_like(h)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    Image.fromarray((np.clip(rgb, 0, 1) * 255).astype('u1')).save(OUT / f'{name}.webp', quality=q)
    Image.fromarray(((n * .5 + .5) * 255).astype('u1')).save(OUT / f'{name}_n.webp', quality=q)

def col(c, v): return np.array(c)[None, None] * v[..., None]

def steine(reihen, breite, versatz=.5, fuge=4, jit=.25):
    """Verband aus Steinen: liefert (id, Abstand zur Fuge)."""
    idm = np.zeros((S, S), int); rh = S / reihen; k = 1
    for r in range(reihen):
        n = max(2, round(S / (breite * rh))); e = (np.arange(n) + R.uniform(-jit, jit, n) + (r % 2) * versatz) * S / n
        e = np.sort(e % S); y0, y1 = int(r * rh), int((r + 1) * rh)
        idm[y0:y1] = k + (np.searchsorted(e, np.arange(S)) % n)[None]; k += n
    b = (idm != np.roll(idm, 1, 0)) | (idm != np.roll(idm, 1, 1))
    d = edt(~np.tile(b, (3, 3)))[S:2 * S, S:2 * S]
    return idm, np.clip(d / fuge, 0, 1)

if '--fein' in sys.argv:                       # Haeuser in Endqualitaet, laeuft parallel
    from texturen_oz import machen; machen(S, yy, xx, noise, save, col, steine, OUT, R); raise SystemExit

# Putz: hell (wird im Browser je Haus eingefaerbt), Flecken und Laufspuren
f = noise(90, 30, 9, seed=1); lauf = G(np.random.default_rng(2).standard_normal((S, S)), (140, 5), mode='wrap'); lauf /= lauf.std()
fein = noise(1.2, 3, seed=3)
save('putz', col([.93, .92, .90], .9 + .035 * f + .035 * lauf + .018 * fein), .6 * noise(14, 5, seed=4) + .5 * fein, .22)

# Schiefer
idm, d = steine(16, 1.25, fuge=5, jit=.12); t = R.uniform(.7, 1.2, idm.max() + 1)[idm]; b = R.uniform(-.02, .02, idm.max() + 1)[idm]
lage = (yy % (S / 16)) / (S / 16)
c = col([.20, .215, .245], t * (.85 + .1 * noise(3, 20)) * (.55 + .45 * d) * (.75 + .25 * lage)); c[..., 0] += b; save('schiefer', c, 5 * lage + 1.5 * d + .3 * noise(2), .5)

# Roter Mainsandstein, Quader
idm, d = steine(6, 1.9, fuge=5, jit=.15); t = R.uniform(.82, 1.12, idm.max() + 1)[idm]
schicht = G(R.standard_normal((S, S)), (2, 60), mode='wrap'); schicht /= schicht.std()
c = col([.53, .39, .33], t * (.95 + .05 * noise(4, 40) + .035 * schicht)) * (.62 + .38 * d)[..., None]; save('sandstein', c, 4 * d + .5 * noise(2, 6), .45)

# Kopfsteinpflaster (Basalt), gewoelbt
idm, d0 = steine(13, 1.15, fuge=1, jit=.2); b = (idm != np.roll(idm, 1, 0)) | (idm != np.roll(idm, 1, 1))
d = np.clip(edt(~np.tile(b, (3, 3)))[S:2 * S, S:2 * S] / 26, 0, 1); d = 1 - (1 - d) ** 2.4; t = R.uniform(.72, 1.2, idm.max() + 1)[idm]; w = R.uniform(-.012, .02, idm.max() + 1)[idm]
c = col([.33, .32, .305], t * (.93 + .07 * noise(2, 9))); c[..., 0] += w; c[..., 2] -= w; sand = np.array([.33, .29, .235])[None, None] * (.9 + .1 * noise(2))[..., None]
m = np.clip(d * 2.2, 0, 1)[..., None]; save('pflaster', c * m + sand * (1 - m), 13 * d + .5 * noise(2), .5, 85)

# Gehweg-/Traufplatten
idm, d = steine(3, 1.35, fuge=7, jit=.15); t = R.uniform(.86, 1.1, idm.max() + 1)[idm]
save('platten', col([.47, .44, .40], t * (.94 + .06 * noise(3, 30, 90))) * (.6 + .4 * d)[..., None], 3 * d + .6 * noise(2, 7), .4)

# Holz (Bretter)
br = 7; bi = (xx // (S / br)).astype(int); fr = (xx % (S / br)) / (S / br); fuge = np.clip(np.minimum(fr, 1 - fr) * 22, 0, 1)
mas = G(R.standard_normal((S, S)), (90, 2), mode='wrap'); mas /= mas.std()
save('holz', col([.80, .78, .75], R.uniform(.88, 1.06, br)[bi] * (.93 + .07 * mas)) * (.45 + .55 * fuge)[..., None], 3 * fuge + .35 * mas, .4)

# Fenster: Kreuzstock mit Sprossen; Alpha-Kanal der Glasmaske steckt in fenster_m (Metall=Glas)
def fenster(name, W, H, cols, rows, kreuz, rahmen, gard):
    a = np.zeros((H, W, 3)); y, x = np.mgrid[0:H, 0:W]; u, v = x / W, y / H
    glas = np.ones((H, W), bool); rb = .055
    glas &= (u > rb) & (u < 1 - rb) & (v > rb * W / H) & (v < 1 - rb * W / H)
    for i in range(1, cols): glas &= abs(u - i / cols) > (.034 if i == cols / 2 else .012)
    for i in range(1, rows): glas &= abs(v - i / rows) > (.012 * W / H if abs(i / rows - kreuz) > .02 else .03 * W / H)
    a[:] = np.array([.045, .05, .055]) * (1.3 - .8 * v)[..., None]
    if gard:
        falt = .55 + .13 * np.sin(u * 95 + 2 * np.sin(v * 5)); o = (u < .30 - .10 * v) | (u > .70 + .10 * v) | (v < .16)
        a[o] = (np.array([.62, .60, .55])[None] * falt[o][:, None])
    a[~glas] = np.array(rahmen); e = edt(glas); a[~glas] *= (.75 + .25 * np.clip(edt(~glas) / 4, 0, 1))[~glas][:, None]; a[glas] *= np.clip(.35 + e / 9, 0, 1)[glas][:, None]
    Image.fromarray((np.clip(a, 0, 1) * 255).astype('u1')).save(OUT / f'{name}.webp', quality=88)
    m = np.dstack([np.zeros_like(u), np.where(glas, .08, .75), np.where(glas, .0, 0)]); Image.fromarray((m * 255).astype('u1')).save(OUT / f'{name}_m.webp', quality=88)
fenster('fenster', 384, 640, 4, 4, .25, [.80, .78, .71], True)
fenster('laden', 640, 768, 5, 4, .25, [.20, .19, .155], False)
fenster('kirche', 256, 1024, 4, 14, 9, [.10, .10, .10], False)
print(sum(p.stat().st_size for p in OUT.glob('*')) // 1024, 'KB')
