"""Legt die Pruefbilder cache/k*.png klein nebeneinander: cache/alle.jpg"""
import pathlib
from PIL import Image
C = pathlib.Path(__file__).resolve().parent.parent / 'cache'; F = sorted(C.glob('k?.png')); s = Image.new('RGB', (1284, 364 * -(-len(F) // 2)))
for i, f in enumerate(F): s.paste(Image.open(f).convert('RGB').resize((640, 360)), ((i % 2) * 644, i // 2 * 364))
s.save(C / 'alle.jpg', quality=88)
