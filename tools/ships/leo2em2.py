"""Leopardo 2EM2+ para tools/shipgen.py: la malla del Leopardo 2E (leo2e.py) sin tocar nada, pintada de negro con camuflaje gris.

Es una version imaginada para el mod (no existe un carro real con este nombre): la pidio asi el dueño. El carro se pinta dos
veces con todo su detalle, una en negro y otra en gris, y se juntan con una mascara de manchas. La mascara se calcula con la
posicion de cada punto sobre el carro, en metros, de modo que una mancha sigue sin cortes de una chapa a la de al lado.
"""
import numpy as np
from PIL import Image, ImageDraw
import shipgen as sg
import leo2e as base

Q, normales = base.Q, base.normales
NEGRO, GRIS = (41, 42, 44), (112, 115, 118)
CLARO = (176, 178, 180)                              # numeral, escudo y unidad: en negro no se verian
CUBRE = .40                                          # parte del carro que ocupa el gris
# piezas que no llevan camuflaje: rodaje, goma, cristales, armas, luces, mallas y banderas
SIN = ("llanta", "motriz", "buje", "goma", "cadena", "cadena_int", "zapata", "conector", "guia", "brazo", "cuenco", "disco", "plato", "oscuro", "arma",
       "cristal", "faro", "naranja", "antena", "boca", "ventilador", "hondo", "piloto", "rojo", "cable", "malla", "placa_bandera", "bandera", "bajo", "reja")
_casco = []

def _con(color, f):
    """Ejecuta f con el verde de leo2e cambiado por otro color; las marcas oscuras pasan a claras."""
    g = {k: getattr(base, k) for k in ("VERDE", "tono", "TINTA", "EMBLEMA")}
    sube = 2.2 if color is NEGRO else 1.0                       # sobre negro los filos necesitan mas contraste para verse
    base.VERDE, base.TINTA, base.EMBLEMA = color, CLARO, CLARO
    base.tono = lambda k: tuple(min(255, int(v * (1 + (k - 1) * sube if k > 1 else k))) for v in color)
    try: return f()
    finally: [setattr(base, k, v) for k, v in g.items()]

def _colores(color):
    """Los colores de leo2e con el verde cambiado; los grises verdosos sueltos pasan a gris neutro."""
    out = {}
    for k, c in base.COLOURS.items():
        r = [a / b for a, b in zip(c, base.VERDE)]; raiz = k[:-4] if k.endswith("_top") else k
        if max(r) - min(r) < .05: out[k] = tuple(min(255, int(v * sum(r) / 3)) for v in (NEGRO if raiz in SIN else color))       # es un tono del verde
        elif max(c) - min(c) < 26: m = sum(c) / 3; out[k] = (int(m * .62),) * 3 if raiz == "llanta" else (int(m),) * 3
        else: out[k] = c
    return out
COLOURS, GRISES, PLAIN, GRIME = _colores(NEGRO), _colores(GRIS), base.PLAIN, base.GRIME

def build():
    s = base.build(); _casco[:] = [s]; return s

def _ruido(P, paso, semilla):
    """Ruido suave en 3D (valores al azar en una rejilla de 'paso' metros, interpolados) en los puntos P (n, 3)."""
    N = 24; T = np.random.default_rng(semilla).random((N, N, N)); q = P / np.asarray(paso) + 500; i = np.floor(q).astype(int); f = q - i; f = f * f * (3 - 2 * f); v = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1):
                w = (f[:, 0] if a else 1 - f[:, 0]) * (f[:, 1] if b else 1 - f[:, 1]) * (f[:, 2] if c else 1 - f[:, 2]); v = v + w * T[(i[:, 0] + a) % N, (i[:, 1] + b) % N, (i[:, 2] + c) % N]
    return v
def _campo(P):
    """Manchas alargadas e inclinadas, de algo mas de un metro, con un borde un poco irregular."""
    x, d, h = P.T; G = np.stack([x * .9 + h * .35, d * .80 - h * .75 + x * .25, h * 1.0 + d * .22], 1)
    v = _ruido(G, (.95, 1.15, .80), 11) + .20 * _ruido(G, (.34, .40, .30), 5) + .05 * _ruido(G, (.10, .10, .10), 3)
    for d0, h0, rd, rh in ((.735, 2.28, .42, .26), (-.22, 2.26, .36, .24)):          # el numeral y el escudo van siempre sobre negro, para que se lean
        v = v - .8 * (abs(x) > 1.0) * np.exp(-((d - d0) / rd) ** 4 - ((h - h0) / rh) ** 4)
    return np.maximum(v, 0)

def _mascara(charts, density, size):
    """1 donde va el gris. Cada pixel del atlas se lleva a su sitio en el carro para preguntar por la mancha."""
    val = np.full((size, size), -1.0, np.float32)
    for c in charts:
        k = density * c["k"]; R, U = np.array(c["R"]), np.array(c["U"])
        for f in c["faces"]:
            raiz = f["kind"][:-4] if f["kind"].endswith("_top") else f["kind"]
            if raiz in SIN: continue
            p0 = np.array(f["pts"][0]); n = np.array(f["n"], float); px = [(c["px"] + (sg.dot(p, c["R"]) - c["x0"]) * k, c["py"] + (c["y1"] - sg.dot(p, c["U"])) * k) for p in f["pts"]]
            a0, b0 = [int(min(p[i] for p in px)) - 3 for i in (0, 1)]; a1, b1 = [int(max(p[i] for p in px)) + 4 for i in (0, 1)]
            a0, b0, a1, b1 = max(a0, 0), max(b0, 0), min(a1, size), min(b1, size)
            if a1 <= a0 or b1 <= b0: continue
            im = Image.new("L", (a1 - a0, b1 - b0), 0); q = [(x - a0, y - b0) for x, y in px]; D = ImageDraw.Draw(im); D.polygon(q, fill=1); D.line(q + q[:1], fill=1, width=4)
            ys, xs = np.nonzero(np.asarray(im))
            if not len(xs): continue
            r, u = (xs + a0 + .5 - c["px"]) / k + c["x0"], c["y1"] - (ys + b0 + .5 - c["py"]) / k; N = np.cross(R, U); nn = n @ N          # plano de la cara: n·p = n·p0
            P = r[:, None] * R + u[:, None] * U; t = (n @ p0 - P @ n) / nn if abs(nn) > .05 else np.full(len(r), p0 @ N); P = P + t[:, None] * N
            val[ys + b0, xs + a0] = _campo(np.stack([P[:, 0] / base.M, (P[:, 1] - base.EJE) / base.M, (P[:, 2] - base.SUELO) / base.M], 1))
    corte = np.quantile(val[val >= 0], 1 - CUBRE); return np.where(val < 0, 0, np.clip((val - corte) / .012 + .5, 0, 1))

def extra(img, d, charts, density, to_px):
    gris = _con(GRIS, lambda: sg.paint(_casco[0], charts, density, img.width, extra=base.extra, colours=GRISES, plain=PLAIN, grime=GRIME))
    _con(NEGRO, lambda: base.extra(img, d, charts, density, to_px))
    m = Image.fromarray((_mascara(charts, density, img.width) * 255).astype(np.uint8)); img.paste(gris.convert(img.mode), (0, 0), m)
    # lo que queda verdoso del 2E (aros de las ruedas, mallas) pasa a gris neutro; banderas, luces y oxido tienen mas color y no cambian
    A = np.asarray(img.convert("RGB")).astype(np.float32); alto, azul, m = A.max(2), A[..., 2], A.mean(2)
    v = (azul <= A.min(2)) & (alto - azul > 7) & (alto - azul < 30) & (m < 190); A[v] = (m[v] * np.where(m[v] > 90, .72, 1))[:, None]
    img.paste(Image.fromarray(A.astype(np.uint8)).convert(img.mode))
