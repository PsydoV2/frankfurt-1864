"""Entzerrt die Katasterblaetter in ein Metersystem (Nullpunkt Domturm).
  python tools/georef.py mosaic|suppl E0 E1 N0 N1 [px_pro_m] -> cache/view.jpg (mit 10-m-Gitter)
Scans werden bei Bedarf vom Stadtarchiv geladen und in cache/ abgelegt."""
import json, sys, pathlib, urllib.request
import cv2, numpy as np
ROOT = pathlib.Path(__file__).resolve().parent.parent
CACHE = ROOT / 'cache'
BASE = 'https://digitalisate.frankfurt.de/isg_ffm/'

def scan(f):
    p = CACHE / pathlib.Path(f).name
    if not p.exists():
        CACHE.mkdir(exist_ok=True)
        p.write_bytes(urllib.request.urlopen(BASE + f, timeout=90).read())
    return cv2.imread(str(p))

def mosaic(E0, E1, N0, N1, s=20, grid=True, suppl=False):
    """N0 = Sued, N1 = Nord."""
    W, H = int((E1 - E0) * s), int((N1 - N0) * s)
    out = np.full((H, W, 3), 255, np.uint8)
    for sh in json.load(open(ROOT / 'data/sheets.json'))['sheets']:
        if sh.get('suppl') and not suppl: continue
        (w, e), (n, so) = sh['E'], sh['N']
        if e <= E0 or w >= E1 or n <= N0 or so >= N1: continue
        to = lambda E, N: [(E - E0) * s, (N1 - N) * s]
        dst = np.float32([to(w, n), to(e, n), to(w, so), to(e, so)])
        M = cv2.getPerspectiveTransform(np.float32(sh['px']), dst)
        im = cv2.warpPerspective(scan(sh['file']), M, (W, H), flags=cv2.INTER_AREA)
        x0, y0 = [max(0, int(v)) for v in dst[0]]; x1, y1 = [max(0, int(v)) for v in dst[3]]
        out[y0:y1, x0:x1] = im[y0:y1, x0:x1]
    if grid:
        for E in range(int(np.ceil(E0 / 10) * 10), int(E1) + 1, 10):
            x = int((E - E0) * s); cv2.line(out, (x, 0), (x, H), (255, 120, 0), 1)
            cv2.putText(out, str(E), (x + 2, 14), 0, .5, (0, 0, 255), 1, cv2.LINE_AA)
        for N in range(int(np.ceil(N0 / 10) * 10), int(N1) + 1, 10):
            y = int((N1 - N) * s); cv2.line(out, (0, y), (W, y), (255, 120, 0), 1)
            cv2.putText(out, str(N), (2, y - 3), 0, .5, (0, 0, 255), 1, cv2.LINE_AA)
    return out

if __name__ == '__main__':
    a = [float(v) for v in sys.argv[2:]]
    s = a[4] if len(a) > 4 else 20
    cv2.imwrite(str(CACHE / 'view.jpg'), mosaic(*a[:4], s, suppl=sys.argv[1] == 'suppl'), [1, 88])
