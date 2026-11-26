"""Hoja de contacto de los cuadros de un nudo 3D. Uso: python .claude/cuadros.py nudo-carrete [amarre|giro-360] [tamaño]"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw
root = Path(__file__).resolve().parent.parent
d = root / sys.argv[1] / 'fotogramas' / (sys.argv[2] if len(sys.argv) > 2 else 'amarre')
sz = int(sys.argv[3]) if len(sys.argv) > 3 else 170
fs = sorted(d.glob('*.png')); C = 8; R = (len(fs) + C - 1) // C
out = Image.new('RGB', (C * sz, R * sz), (15, 74, 80)); dr = ImageDraw.Draw(out)
for i, f in enumerate(fs):
    im = Image.open(f).convert('RGBA').resize((sz, sz)); x, y = i % C * sz, i // C * sz
    out.paste(im, (x, y), im); dr.text((x + 4, y + 2), f.stem, fill='white')
p = root / '.claude' / 'capturas' / f'{sys.argv[1]}.png'; out.save(p); print(p, out.size)
