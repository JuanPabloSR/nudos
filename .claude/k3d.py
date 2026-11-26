"""Baja un nudo de Knots3D.com y arma la carpeta nudo-*/ igual que las demás.

Uso: python .claude/k3d.py <slug-en-knots3d> <carpeta>
     python .claude/k3d.py double-fishermans-knot nudo-pescador-doble

Deja originales/ (hoja de sprites y JSON), fotogramas/amarre y fotogramas/giro-360
(400x400, fondo transparente, en el orden de la animación) y los dos GIF.
"""
import json, re, sys, urllib.request
from pathlib import Path
from PIL import Image

UA = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36',
      'Accept': 'text/html,*/*', 'Accept-Language': 'en'}
BASE = 'https://knots3d.com/'


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA)) as r:
        return r.read()


def frames(js_text, sheet):
    data = json.loads(re.search(r'=\s*(\{.*\})', js_text, re.S).group(1))
    anim = next(v['frames'] for k, v in data['animations'].items() if k != 'Knots3D.com')
    out = []
    for i in anim:
        x, y, w, h, _, rx, ry = data['frames'][i]
        im = Image.new('RGBA', (400, 400))
        im.paste(sheet.crop((x, y, x + w, y + h)), (200 - rx, 200 - ry))
        out.append(im)
    return out, data.get('framerate', 10)


def main(slug, folder):
    root = Path(__file__).resolve().parent.parent / folder
    page = get(BASE + 'en/' + slug).decode('utf8')
    sprites = sorted(set(re.findall(r'resource/sprite/([\w-]+)\.js', page)))
    if not sprites:
        sys.exit('No encontré sprites en la página de ' + slug)
    (root / 'originales').mkdir(parents=True, exist_ok=True)
    for name in sprites:
        js = get(f'{BASE}resource/sprite/{name}.js').decode('utf8')
        img_name = json.loads(re.search(r'=\s*(\{.*\})', js, re.S).group(1))['images'][0]
        png = get(f'{BASE}resource/sprite/{img_name}')
        (root / 'originales' / f'{name}.js').write_text(js, encoding='utf8')
        (root / 'originales' / img_name).write_bytes(png)
        sheet = Image.open(root / 'originales' / img_name).convert('RGBA')
        fr, fps = frames(js, sheet)
        kind = 'giro-360' if name.endswith('360') else 'amarre'
        d = root / 'fotogramas' / kind
        d.mkdir(parents=True, exist_ok=True)
        for k, im in enumerate(fr, 1):
            im.save(d / f'{k:03d}.png')
        fr[0].save(root / f'{kind}.gif', save_all=True, append_images=fr[1:], duration=int(1000 / fps),
                   loop=0, disposal=2, transparency=0)
        print(f'{folder}: {kind} {len(fr)} cuadros')


if __name__ == '__main__':
    main(*sys.argv[1:3])
