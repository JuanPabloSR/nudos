"""Cuadros ampliados de una zona. Uso: python .claude/zoomcuadros.py carpeta seq x0 y0 x1 y1 escala cuadro1,cuadro2,... salida.png"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw
root = Path(__file__).resolve().parent.parent
k, seq, x0, y0, x1, y1, s, fl, outn = sys.argv[1:10]
x0, y0, x1, y1, s = int(x0), int(y0), int(x1), int(y1), float(s)
fl = [int(v) for v in fl.split(',')]
w, h = int((x1 - x0) * s), int((y1 - y0) * s); C = min(8, len(fl)); R = (len(fl) + C - 1) // C
out = Image.new('RGB', (C * w, R * h), (15, 74, 80)); dr = ImageDraw.Draw(out)
for i, n in enumerate(fl):
    im = Image.open(root / k / 'fotogramas' / seq / f'{n:03d}.png').convert('RGBA').crop((x0, y0, x1, y1)).resize((w, h))
    x, y = i % C * w, i // C * h; out.paste(im, (x, y), im); dr.text((x + 4, y + 2), str(n), fill='white')
out.save(root / '.claude' / 'capturas' / outn); print(out.size)
