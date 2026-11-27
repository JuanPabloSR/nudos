"""Escena 3D del nudo serpiente (llavero), para .claude/render3d/render.py.

Uso: python .claude/escenas/serpiente.py  ->  escribe .claude/escenas/serpiente.json y serpiente-pasos.json

Modelo (el mismo de los dibujos): cada cordón es una lista de puntos de control. Cada punto tiene
una posición inicial (floja) y una lista de "apretados" (u, destino): cuando el nudo u se aprieta
(t[u] de 0 a 1) el punto se corre a su destino. La punta recorre su camino entre marcadores
(route) y lo que ya está armado no se mueve.

Cada nudo se escribe en coordenadas de su plantilla, con el cordón que envuelve (A) a la izquierda
y el otro (B) a la derecha; los nudos impares son el espejo (envuelve el de la derecha).
Fuente: https://useknots.com/paracord-knots/paracord-key-fobs/snake-knot/
  2. El cordón A envuelve al B.  3. B pasa por debajo de A.  4. B entra por el lazo desde arriba.  5. Apretar.
"""
import json, math
from pathlib import Path

AQUI = Path(__file__).resolve().parent
R = 6.0             # radio del cordón
CX, Y0 = 200, 78    # eje de la columna y primer nudo
HT = 17             # alto de un nudo apretado
N = 6               # nudos en total
KS = 10
VERDE, NARANJA = '#b5e23a', '#ff8a1f'

# ---------- plantilla de un nudo (A a la izquierda), relativa al punto de arranque K ----------
# (dx, dy, cruce): cruce +1 = encima, -1 = debajo
A_STAND = [(-6, 0, 0), (-14, 18, 0), (-16, 40, 0)]
A_CORE = [(-10, 62, -1), (4, 80, 0), (47, 88, 1), (66, 80, 0), (77, 60, 0), (66, 42, 0), (29, 37, -1),
          (8, 45, 0), (-10, 61, 1), (-28, 80, 0), (-48, 110, 1)]
A_TAIL_LOOSE = [(-60, 130, 0), (-70, 150, 0), (-78, 170, 0), (-84, 190, 0), (-88, 210, 0), (-90, 230, 0), (-91, 250, 0)]
B_STAND = [(6, 0, 0), (16, 18, 0), (29, 38, 1), (40, 60, 0), (47, 86, -1), (58, 112, 0), (68, 130, 0)]
B_ROUTE_B = [(62, 150, 0), (36, 160, 0), (-4, 150, 0), (-49, 111, -1), (-68, 96, 0)]
B_ROUTE_C = [(-66, 74, 0), (-48, 64, 0), (-20, 71, 1), (-2, 73, 1), (14, 83, -1)]
B_TAIL_LOOSE = [(28, 108, 0), (38, 136, 0), (44, 160, 0)]


def K(u):
    return (CX, Y0 + u * HT)


def place(u, d):
    """Punto de plantilla del nudo u en coordenadas absolutas (con espejo en los impares)."""
    kx, ky = K(u)
    s = -1 if u % 2 else 1
    return (kx + s * d[0], ky + d[1], d[2] * R)


def fx(dx):
    a = abs(dx)
    return math.copysign(min(a, 7) + max(0, a - 7) * 0.15, dx)


def tight(u, p):
    """Posición apretada de un punto del núcleo del nudo u."""
    kx, ky = K(u)
    return (kx + fx(p[0] - kx), ky + (p[1] - ky) * 0.17, p[2] * 1.5)


class Cord:
    def __init__(self, color):
        self.color, self.pts = color, []

    def add(self, base, ops=(), m=None):
        self.pts.append({'base': base, 'ops': list(ops), 'm': m})

    def mark(self, m):
        return next(i for i, p in enumerate(self.pts) if p['m'] == m)


def build():
    W, O = Cord(VERDE), Cord(NARANJA)
    cords = {0: W, 1: O}          # 0 = el que empieza a la izquierda
    # Argolla de arriba: el cordón doblado (mitad verde, mitad naranja)
    kx, ky = K(0)
    for x, y in [(200, ky - 46), (190, ky - 42), (185, ky - 30), (187, ky - 14)]:
        W.add((x, y, 0))
    for x, y in [(200, ky - 46), (210, ky - 42), (215, ky - 30), (213, ky - 14)]:
        O.add((x, y, 0))
    # Tramo de arranque del nudo 0 (verde = A, naranja = B)
    for i, d in enumerate(A_STAND):
        p = place(0, d); W.add(p, [(0, tight(0, p))], m='A0s' if i == len(A_STAND) - 1 else None)
    for i, d in enumerate(B_STAND):
        p = place(0, d); O.add(p, [(0, tight(0, p))], m='B0s' if i == len(B_STAND) - 1 else None)
    for u in range(N):
        A, B = (W, O) if u % 2 == 0 else (O, W)
        tag = str(u)
        for d in A_CORE:
            p = place(u, d); A.add(p, [(u, tight(u, p))])
        # Cola de A: queda colgando y, al apretar, pasa a ser el tramo de B del nudo siguiente
        for i, d in enumerate(A_TAIL_LOOSE):
            p = place(u, d); nxt = place(u + 1, B_STAND[i])
            ops = [(u, nxt)] + ([(u + 1, tight(u + 1, nxt))] if u + 1 < N else [])
            A.add(p, ops, m=f'A{tag}e' if i == len(A_TAIL_LOOSE) - 1 else None)
        for i, d in enumerate(B_ROUTE_B):
            p = place(u, d); B.add(p, [(u, tight(u, p))], m=f'B{tag}b' if i == len(B_ROUTE_B) - 1 else None)
        for d in B_ROUTE_C:
            p = place(u, d); B.add(p, [(u, tight(u, p))])
        for i, d in enumerate(B_TAIL_LOOSE):
            p = place(u, d); nxt = place(u + 1, A_STAND[i])
            ops = [(u, nxt)] + ([(u + 1, tight(u + 1, nxt))] if u + 1 < N else [])
            B.add(p, ops, m=f'B{tag}e' if i == len(B_TAIL_LOOSE) - 1 else None)
        # el arranque del nudo siguiente para cada cordón
        A.pts[-1]['m2'] = f'B{u + 1}s'
        B.pts[-1]['m2'] = f'A{u + 1}s'
    return W, O


def lerp(a, b, t):
    return tuple(x + (y - x) * t for x, y in zip(a, b))


def ease(t):
    return t * t * (3 - 2 * t)


def pos(p, t):
    q = p['base']
    for u, dest in p['ops']:
        q = lerp(q, dest, ease(min(1, max(0, t.get(u, 0)))))
    return q


def densef(P):
    out = []
    n = len(P)
    for i in range(n - 1):
        p0, p1, p2, p3 = P[max(0, i - 1)], P[i], P[i + 1], P[min(n - 1, i + 2)]
        for j in range(KS):
            s = j / KS
            out.append(tuple(0.5 * (2 * b + (-a + c) * s + (2 * a - 5 * b + 4 * c - d) * s * s + (-a + 3 * b - 3 * c + d) * s ** 3)
                             for a, b, c, d in zip(p0, p1, p2, p3)))
    out.append(P[-1])
    return out


def find(cord, m):
    for i, p in enumerate(cord.pts):
        if p['m'] == m or p.get('m2') == m:
            return i
    raise KeyError(m)


def visible(cord, t, m0, m1, e):
    """Cordón denso, cortado por largo de arco entre los marcadores m0 y m1 (e de 0 a 1)."""
    P = [pos(p, t) for p in cord.pts]
    D = densef(P)
    c = [0.0]
    for a, b in zip(D, D[1:]):
        c.append(c[-1] + math.dist(a, b))
    i0, i1 = find(cord, m0) * KS, find(cord, m1) * KS
    L = c[i0] + (c[i1] - c[i0]) * e
    out = [D[0]]
    for k in range(1, len(D)):
        if c[k] >= L:
            u = (L - c[k - 1]) / ((c[k] - c[k - 1]) or 1)
            out.append(lerp(D[k - 1], D[k], u))
            break
        out.append(D[k])
    return out


def main():
    W, O = build()
    # Estado por paso: hasta dónde se ve cada cordón (marcador) y qué tan apretado está cada nudo
    st = {'W': 'A0s', 'O': 'B0s', 't': {}}
    frames, steps = [], []

    def emit(n, change, cap, both=False):
        """change: dict con 'W'/'O' (nuevo marcador) y/o 't' (nudo que se aprieta)."""
        f0 = len(frames) + 1
        for k in range(1, n + 1):
            e = k / n
            t = dict(st['t'])
            if 'tight' in change:
                t[change['tight']] = e
            strands = []
            for nm, cord in (('W', W), ('O', O)):
                m1 = change.get(nm, st[nm])
                ee = e
                if both and nm in change:
                    ee = min(1, max(0, e * 2 - (0 if nm == change['first'] else 1)))
                pts = visible(cord, t, st[nm], m1, ee if m1 != st[nm] else 1)
                strands.append({'color': cord.color, 'pts': [[round(v, 2) for v in q] for q in pts]})
            frames.append({'strands': strands})
        for nm in ('W', 'O'):
            if nm in change:
                st[nm] = change[nm]
        if 'tight' in change:
            st['t'][change['tight']] = 1
        steps.append({'f': [f0 - (1 if f0 > 1 else 0), len(frames)], 'cap': cap})

    # Inicio: un cuadro
    emit(1, {}, 'start')
    caps = {
        0: ['Cruza el verde por encima del naranja y envuélvelo: queda un lazo verde alrededor del naranja.',
            'Pasa la punta naranja por debajo del verde.',
            'Métela por el lazo verde desde arriba: entra por delante y sale por detrás.',
            'Aprieta parejo, jalando las dos puntas hacia abajo. El nudo sube y tapa la unión.'],
        1: ['El siguiente va al revés: ahora el naranja envuelve al verde.',
            'Pasa la punta verde por debajo del naranja.',
            'Métela por el lazo naranja desde arriba.',
            'Aprieta y júntalo contra el primero.'],
    }
    for u in range(N):
        A, B = ('W', 'O') if u % 2 == 0 else ('O', 'W')
        if u < 2:
            emit(10, {A: f'A{u}e'}, caps[u][0])
            emit(6, {B: f'B{u}b'}, caps[u][1])
            emit(7, {B: f'B{u}e'}, caps[u][2])
            emit(10, {'tight': u}, caps[u][3])
        else:
            emit(8, {A: f'A{u}e', B: f'B{u}e', 'first': A}, f'nudo {u + 1}', both=True)
            emit(5, {'tight': u}, f'apretar {u + 1}')
    scene = {'size': 400, 'radius': R, 'texture': 'braid', 'frames': frames, 'spin': {'frame': -1, 'n': 24}}
    (AQUI / 'serpiente.json').write_text(json.dumps(scene), encoding='utf8')
    (AQUI / 'serpiente-pasos.json').write_text(json.dumps(steps, ensure_ascii=False, indent=1), encoding='utf8')
    print(len(frames), 'cuadros;', len(steps), 'pasos')


if __name__ == '__main__':
    main()
