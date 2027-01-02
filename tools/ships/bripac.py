"""Brigada «Almogavares» VI de Paracaidistas (BRIPAC), para tools/shipgen.py.

Mismo soldado animado que los Boinas Verdes (boinas.py) y la Infanteria de Marina (infmarina.py): cuerpo, correaje y mochila con sus vertices, normales y pesos de
serie, asi que las 31 animaciones no se tocan. Cambian el casco, el fusil, la esterilla de la mochila y la pintura. Sigue fotos de 2026 del Ejercito de Tierra
(ejercicio Tormenta Alada) y de la OTAN (Steadfast Dart, Alemania): casco con funda boscosa y red de hojas, G36KV con visor y equipo boscoso pixelado.

Las coordenadas son las de boinas.py. El fusil se dibuja en el mismo perfil (0,586 mm por pixel), con la empuñadura en el mismo sitio.
"""
import math
import numpy as np
from PIL import Image
import shipgen as sg
import boinas as base
import infmarina as im
from boinas import CABEZA, CB, borde, mezcla, multicam, oscurece, plancha, pon, raya, ruido, tubo
from infmarina import boscoso, coyote

ESPALDA = "Base HumanSpine1"

# ------------------------------------------------------------------------------------------------------------------ el fusil G36KV
def g36kv(S):
    # culata, caja del mecanismo, empuñadura, guardamonte, disparador y cargador: los del G36K de boinas.py
    plancha(S, [(28, 148), (80, 148), (92, 268), (62, 392), (30, 395)], 34, "arma", .16)
    plancha(S, [(80, 150), (380, 143), (380, 160), (95, 167), (82, 167)], 24, "arma"); plancha(S, [(303, 158), (324, 158), (324, 242), (306, 243)], 24, "arma")
    plancha(S, [(322, 144), (410, 137), (410, 176), (322, 176)], 24, "arma"); plancha(S, [(322, 220), (410, 220), (410, 241), (322, 241)], 24, "arma")
    plancha(S, [(88, 266), (322, 239), (322, 248), (150, 286)], 24, "arma"); plancha(S, [(88, 266), (150, 286), (112, 330), (76, 352)], 24, "arma"); plancha(S, [(410, 137), (470, 109), (502, 107), (502, 240), (410, 240)], 34, "arma", .12)
    plancha(S, [(498, 118), (512, 106), (912, 106), (912, 226), (870, 240), (498, 240)], 46, "arma", .22); plancha(S, [(690, 238), (868, 238), (840, 287), (722, 308), (690, 308)], 38, "arma", .14); plancha(S, [(515, 238), (624, 238), (592, 302), (532, 428), (455, 386)], 32, "arma", .20)
    plancha(S, [(585, 304), (597, 296), (622, 316), (616, 325)], 14, "arma"); plancha(S, [(616, 316), (692, 312), (692, 321), (616, 325)], 14, "arma"); plancha(S, [(612, 238), (632, 238), (636, 300), (626, 306)], 8, "arma")
    plancha(S, [(736, 304), (839, 286), (854, 372), (746, 396)], 25, "cargador", canto="cargador"); plancha(S, [(746, 396), (854, 372), (888, 466), (778, 513)], 25, "cargador", canto="cargador")
    # asa alta con su carril, hueco por delante y poste del punto de mira
    plancha(S, [(470, 40), (880, 40), (880, 58), (470, 58)], 22, "carril", canto="carril"); plancha(S, [(880, 42), (1036, 58), (1044, 74), (880, 58)], 24, "arma"); plancha(S, [(484, 58), (690, 58), (712, 107), (500, 107)], 34, "arma", .10); plancha(S, [(1020, 62), (1048, 66), (1096, 116), (1046, 116)], 26, "arma")
    # guardamanos liso, cañon y bocacha
    plancha(S, [(888, 214), (913, 150), (1090, 114), (1312, 116), (1338, 176), (1338, 226), (938, 232)], 54, "arma", .26); tubo(S, 176, [(1334, 11), (1368, 11)], "acero", 8, (False, False)); tubo(S, 176, [(1366, 18), (1495, 18)], "acero", 8, tapa="hueco")
    # visor largo, con sus dos anillas y las torretas
    tubo(S, -5, [(411, 36), (520, 36), (534, 28), (716, 28), (734, 32), (881, 32)], "visor", 10, tapa="lente")
    for a in (560, 690): plancha(S, [(a, -37), (a + 30, -37), (a + 30, 40), (a, 40)], 40, "visor", .08, canto="visor")
    plancha(S, [(618, -54), (660, -54), (660, -27), (618, -27)], 26, "visor", canto="visor"); plancha(S, [(616, -24), (662, -24), (662, 14), (616, 14)], 62, "visor", .10, canto="visor")

def costado_arma(x, y, k, der=True):
    """Dibujo del costado del fusil, en pixeles del perfil."""
    T = np.empty(x.shape + (3,)); T[:] = COLOURS[k]; caja = lambda a, b, c, d: (x > a) & (x < c) & (y > b) & (y < d); marco = lambda a, b, c, d, g=2.4: caja(a - g, b - g, c + g, d + g) & ~caja(a + g, b + g, c - g, d - g)
    pon_ = lambda m, c: np.where(m[..., None], c if isinstance(c, tuple) else T * c, T)
    if k == "arma":
        T = pon_(caja(500, 108, 905, 120), 1.35); T = pon_(caja(500, 196, 905, 200), .5); T = pon_(marco(700, 126, 880, 158), .6); T = pon_(marco(548, 206, 664, 236), .65); T = pon_(np.abs(np.hypot(x - 586, y - 221) - 8) < 2.6, (150, 146, 136))      # ventana de expulsion y mando de tiro
        for cx, cy in ((520, 222), (676, 222), (884, 212), (1060, 100)): T = pon_(np.abs(np.hypot(x - cx, y - cy) - 7) < 2.6, .5)
        for c in range(1120, 1310, 62): T = pon_(caja(c - 22, 130, c + 22, 138), (18, 18, 19))                          # ranuras de ventilacion del guardamanos
        T = pon_(caja(930, 206, 1338, 210), .55); T = pon_((x > 455) & (x < 625) & (y > 250) & ((x * .5 + y) % 9 < 3), .84); T = pon_((x > 24) & (x < 60) & (y % 15 < 5) & (y > 170), .6)
    elif k == "cargador": T = pon_(np.abs((x - 742 - (y - 292) * .16 - np.maximum(0, y - 380) * .16) % 30 - 15) < 2.2, .7); T = pon_(caja(700, 288, 900, 306), .7)
    elif k == "carril": T = pon_((x % 17) < 7, .55)
    elif k == "visor": T = pon_(marco(622, -19, 656, 9), 1.5)
    return T

# ------------------------------------------------------------------------------------------------------------------ casco, red de hojas y esterilla
ALTO = 122.1                                                      # coronilla del casco
BAJO = ((0, 112.9), (30, 112.8), (48, 112.3), (66, 110.4), (84, 108.7), (110, 108.3), (140, 108.7), (180, 109.1))      # borde segun hacia donde mire (0 = frente): cubre las orejas
CY = CB[1] - .25
NORM = {}                                                         # luz propia de las hojas y la esterilla
def bajo(w): return float(np.interp(abs((math.degrees(w) + 180) % 360 - 180), [a for a, _ in BAJO], [z for _, z in BAJO]))
def radio(w):
    """Contorno visto desde arriba: algo mas largo que ancho."""
    return 1 / ((abs(math.sin(w)) / 8.0) ** 2.25 + (abs(math.cos(w)) / (9.45 if math.cos(w) > 0 else 9.9)) ** 2.25) ** (1 / 2.25)
def punto(w, a, mas=0.0):
    """Punto del casco: w, direccion; a, subida de 0 (borde) a 90 grados (coronilla)."""
    r = (radio(w) + mas + .38 * max(0, 1 - math.degrees(a) / 14)) * math.cos(a) ** .78; z = bajo(w); return (CB[0] + r * math.sin(w), CY - r * math.cos(w), z + (ALTO + mas - z) * math.sin(a) ** .92)
def casco(S):
    n = 24; W = [2 * math.pi * k / n for k in range(n)]; R = [[punto(w, math.radians(g)) for w in W] for g in (0, 9, 22, 37, 53, 69)]; O = (CB[0], CY, 111); den = []
    for w in W: r, z = borde(w); p = punto(w, 0, -.7); den.append(((p[0], p[1], p[2] + .1), (CB[0] + math.sin(w) * r * .8, CB[1] - math.cos(w) * r * .8, min(z, bajo(w)) - .15)))
    for A_, B_ in zip(R, R[1:]):
        for k in range(n):
            j = (k + 1) % n; w = (W[k] + math.pi / n + math.pi / 4) % (2 * math.pi); z = "casco_%d" % (w // (math.pi / 2)) if A_ is not R[-2] else "casco_c"
            for P in ([A_[k], A_[j], B_[j]], [A_[k], B_[j], B_[k]]): pon(S, P, "casco", O, z, CABEZA, esc=1.6)
    for k in range(n): pon(S, [R[-1][k], R[-1][(k + 1) % n], (CB[0], CY, ALTO)], "casco", O, "casco_c", CABEZA, esc=1.6)
    for k in range(n): j = (k + 1) % n; pon(S, [R[0][k], R[0][j], den[j][0], den[k][0]], "forro", (CB[0], CY, 125), None, CABEZA, liso=True); pon(S, [den[k][0], den[j][0], den[j][1], den[k][1]], "forro", (CB[0], CY, 125), None, CABEZA, liso=True)
def claro(w, h):
    """Partes del casco sin hojas: el frente, donde va la placa, y la goma de atras con el nombre."""
    g = abs((math.degrees(w) + 180) % 360 - 180); return (g < 34 and h < 6.6) or (g > 148 and 2.2 < h < 6.2)
HOJAS = []
def hojas(S):
    """Red mimetica: tiras de tela cortadas como hojas, sujetas por un lado y despegadas por el otro. Se ven por las dos caras."""
    rng = np.random.default_rng(11); HOJAS.clear(); c = 0
    for q in range(1500):
        w, a = 2 * math.pi * ((q * .61803) % 1) + rng.normal(0, .08), math.asin(min(1, (.10 + .90 * rng.random()))); p = np.array(punto(w, a, .05)); h = p[2] - bajo(w)
        if h < 1.9 or claro(w, h) or any(np.linalg.norm(p - o) < 1.18 for o in HOJAS): continue
        HOJAS.append(p); e = 1e-2; n = np.cross(np.array(punto(w + e, a)) - p, np.array(punto(w, a + e)) - p); n = n / (np.linalg.norm(n) + 1e-9); n *= np.sign(n @ (p - (CB[0], CY, 111))) or 1
        t = np.cross(n, rng.normal(size=3)); t /= np.linalg.norm(t); s = np.cross(n, t); L, A_, sube = rng.uniform(1.7, 2.6), rng.uniform(.70, 1.05), rng.uniform(.25, .80)
        P = [p - s * A_ * .55, p + t * L * .55 + n * sube * .45 - s * A_, p + t * L + n * sube, p + t * L * .5 + n * sube * .6 + s * A_]; k = "hoja%d" % (1 + c % 5); c += 1
        for d in (1, -1):
            pon(S, [tuple(map(float, x)) for x in P], k, tuple(map(float, p - n * 4 * d)), None, CABEZA, liso=True); f = S.faces[-1]; v = n + .35 * t; v = v / np.linalg.norm(v)
            for x in f["pts"]: NORM[base.llave(x, f["n"])] = tuple(map(float, v))
def esterilla(S):
    """Rollo de la esterilla, de pie sobre el bolsillo derecho de la mochila."""
    c, r, z0, z1, n = (-7.4, 20.0), 3.7, 86.5, 104.0, 12; W = [2 * math.pi * k / n for k in range(n)]; A_, B_ = ([(c[0] + r * math.cos(w), c[1] + r * math.sin(w), z) for w in W] for z in (z0, z1))
    for k in range(n):
        j = (k + 1) % n; pon(S, [A_[k], A_[j], B_[j], B_[k]], "rollo", (c[0], c[1], 95), "rollo_%d" % (k // 4), ESPALDA); f = S.faces[-1]
        for x in f["pts"]: NORM[base.llave(x, f["n"])] = ((x[0] - c[0]) / r, (x[1] - c[1]) / r, 0.0)
    pon(S, B_, "rollo", (c[0], c[1], 95), "rollo_t", ESPALDA); pon(S, A_, "rollo", (c[0], c[1], 95), "rollo_b", ESPALDA)

def build():
    NORM.clear(); S = sg.Ship(); base.cuerpo(S); casco(S); hojas(S); esterilla(S); g36kv(S); return S
def normales(verts):
    """Como en boinas.py; las hojas y la esterilla llevan su propia luz."""
    L = [(v, NORM[k]) for v in verts for k in [base.llave(v["pos"], v["normal"])] if k in NORM and k not in base.ORIG]; fuera = {id(v) for v, _ in L}; base.normales([v for v in verts if id(v) not in fuera])
    for v, n in L: v["normal"] = n

# ------------------------------------------------------------------------------------------------------------------ pintura
CORREA, GUANTE = (82, 83, 58), (112, 90, 64)
COLOURS = {"arma": (48, 49, 52), "canto": (66, 67, 71), "canto_o": (40, 41, 44), "acero": (92, 93, 95), "hueco": (12, 12, 12), "cargador": (70, 66, 57), "cargador_o": (56, 52, 45), "carril": (44, 45, 48), "carril_o": (52, 53, 56), "visor": (46, 47, 50), "visor_o": (42, 43, 46), "lente": (58, 44, 70),
           "forro": (56, 56, 40), "hoja1": (150, 126, 84), "hoja2": (116, 104, 68), "hoja3": (92, 95, 58), "hoja4": (128, 98, 66), "hoja5": (74, 72, 46), "rollo": (140, 136, 92)}
PLAIN = set(COLOURS) | base.PLAIN | {"casco"}
def equipo(Q): return boscoso(Q * 1.15) * np.array((.84, .86, .82))      # el chaleco y la mochila se ven mas oscuros que la guerrera
def pinta_casco(P, Q, N):
    x, y, z = P[..., 0] - CB[0], P[..., 1] - CY, P[..., 2]; w = np.abs(np.degrees(np.arctan2(x, -y))); b = np.interp(w, [a for a, _ in BAJO], [c for _, c in BAJO]); h = z - b; T = boscoso(Q * 1.25) * (1 + .10 * ruido(P, (4, 4, 2.5), 61))[..., None]
    libre = np.maximum((w < 36) * (h < 6.8), (w > 146) * (h > 2.0) * (h < 6.4)); red = (h > 1.9) * (1 - libre); R = mosaico(P); T = mezcla(T, R, red)      # entre las hojas de verdad, mas hojas pintadas
    T = oscurece(T, raya(h, .55, .10), .35); T = oscurece(T, raya(np.abs(x), 4.9, .10) * (w < 60) * (h > .5), .25)
    fr = (w < 75); u, v = x, z - 116.0; an = np.abs(u)                                                                                                                                # placa de la montura del visor nocturno: marco con tres puntos de sujeccion
    fuera = 1 + np.maximum(an - np.interp(-v, [-2.6, -2.3, .55, 2.0, 2.2], [.55, .75, 3.25, 1.75, 1.2]), np.abs(v - .2) - 2.45) * .9; den = np.minimum(np.maximum(an / 1.15, np.abs(v + .2) / 1.5), np.abs(an - 1.95) / .42 + np.abs(v + .75) / .95); T = oscurece(T, fr * (fuera < 1.18), .35); T = mezcla(T, (160, 142, 114), fr * np.clip((1 - fuera) * 9, 0, 1) * np.clip((den - 1) * 7, 0, 1)); T = oscurece(T, fr * raya(den, 1.02, .09) * (fuera < 1), .45)
    for a, c in ((0, 2.0), (-2.55, -.6), (2.55, -.6)): T = mezcla(T, (92, 82, 66), fr * np.clip((.30 - np.hypot(u - a, v - c)) * 8, 0, 1))
    T = mezcla(T, (58, 42, 34), raya(h, 3.6, .75) * (w > 146)); T = mezcla(T, (206, 200, 190), (w > 150) * raya(h, 3.5, .22) * (np.abs(x) < 2.3) * ((np.floor(x / .34) % 2) > 0)); T = mezcla(T, (224, 226, 220), (w > 146) * raya(h, 5.2, .48) * (np.abs(np.abs(x) - 1.35) < .62)); return T      # goma con el nombre y los dos cuadros reflectantes
def mosaico(P):
    """Hojas pintadas muy juntas: cada una con su tono y el borde en sombra."""
    rng = np.random.default_rng(21); C = []
    for q in range(6000):
        p = np.array(punto(2 * math.pi * rng.random(), math.asin(rng.random())))
        if all(((p - o) ** 2).sum() > .80 for o in C): C.append(p)
    C = np.array(C); G = rng.normal(size=C.shape); G /= np.linalg.norm(G, axis=1)[:, None]; tono = np.array([COLOURS["hoja%d" % k] for k in rng.choice((1, 2, 3, 4, 5), len(C), p=(.30, .22, .18, .18, .12))], float) * rng.uniform(.82, 1.06, len(C))[:, None]
    X = (P + .34 * np.stack([ruido(P, (.8, .8, .8), 63 + k, 1) for k in range(3)], -1)).reshape(-1, 3); out = np.empty(X.shape)
    for i in range(0, len(X), 20000):      # distancia alargada en una direccion distinta para cada hoja
        d = X[i:i + 20000, None] - C[None]; D = (d ** 2).sum(-1) - .55 * (d * G[None]).sum(-1) ** 2; o = np.argpartition(D, 1, 1)[:, :2]; v = np.sort(np.take_along_axis(D, o, 1), 1); k = D.argmin(1); b = np.sqrt(v[:, 1]) - np.sqrt(v[:, 0]); out[i:i + 20000] = tono[k] * np.clip(.60 + b * 2.4, .60, 1)[:, None]
    return out.reshape(P.shape)
def petalos():
    a = np.zeros((64, 64, 4), np.uint8); yy, xx = np.mgrid[0:64, 0:64]; m = np.zeros((64, 64), bool)
    for c, d in ((32, 14), (32, 50), (14, 32), (50, 32)): m |= np.hypot(xx - c, yy - d) < 11.5
    m |= (np.abs(xx - 32) < 8) & (np.abs(yy - 32) < 8); a[m] = (206, 62, 66, 255); return Image.fromarray(a)
ROJO = petalos()

def pinta(kind, P, Q, N, luz):
    """Color de cada punto. P: posicion; Q: la misma, a saltos de un 'pixel' de tela; N: normal suave."""
    x, y, z = P[..., 0], P[..., 1], P[..., 2]; nx, ny = N[..., 0], N[..., 1]; k = kind.split("_")[0]; arruga = lambda e, s=31: ruido(P, e, s, 2)
    if k == "casco": T = pinta_casco(P, Q, N)
    elif k == "rollo":                                            # esterilla: tejido de cuadritos, dos cintas y la espiral de la punta
        T = np.empty(P.shape); T[:] = COLOURS["rollo"]; u = np.arctan2(y - 20.0, x + 7.4) * 3.7; T = T * np.where(((np.floor(u / .5) + np.floor(z / .5)) % 2) > 0, 1.05, .93)[..., None]; r = np.hypot(x + 7.4, y - 20.0); T = np.where((N[..., 2] > .7)[..., None], np.where((((r + np.arctan2(y - 20.0, x + 7.4) / (2 * np.pi) * .9) % .9) < .36)[..., None], (70, 68, 44), (150, 146, 100)), T); T = mezcla(T, CORREA, np.maximum(raya(z, 92.5, .5), raya(z, 100.5, .5)) * (N[..., 2] < .7))
    elif k == "pierna":
        T = boscoso(Q) * (1 + .22 * arruga((7, 7, 2.4)))[..., None]; s = np.where(x > 0, 1, -1); cx = np.where(z > 45, 8.4, 10.4) * s
        bol = (z > 40.5) & (z < 53) & (np.abs(y + .5) < 5.4) & (nx * s > .35); T = oscurece(T, bol & ((raya(z, 41, .32) + raya(z, 52.4, .32) + raya(z, 49.4, .30) + raya(np.abs(y + .5), 5.0, .30)) > .3), .42); T = T * np.where(bol & (z > 49.4), 1.07, 1.0)[..., None]      # bolsillo
        fr = np.clip((-ny - .10) * 5, 0, 1); rod = (np.abs((x - cx) / 4.4) ** 3 + np.abs((z - 37.6) / 6.2) ** 3); T = oscurece(T, raya(rod, 1.0, .10) * fr, .32); T = oscurece(T, fr * (rod < 1) * raya(np.abs(z - 37.6), 2.1, .22), .22); T = mezcla(T, np.array((122, 106, 80)), np.clip((23 - z) / 14, 0, .30))
    elif k == "torso":                                            # guerrera entera de camuflaje y chaleco con cintas
        T = boscoso(Q) * (1 + .22 * arruga((7, 7, 2.4)))[..., None]; cx = x + .6; an = np.abs(cx); fr = np.clip(-ny * 5 + .3, 0, 1); es = np.clip(ny * 5 + .3, 0, 1); alto = 98.0 - .5 * np.clip(an - 5.2, 0, 9) ** 1.5; co = equipo(Q + 40) * (1 + .10 * arruga((5, 5, 3), 34))[..., None]
        panel = np.maximum(fr, es) * np.clip((8.9 - an) * 5, 0, 1) * np.clip((alto - z) * 4, 0, 1) * np.clip((z - 71) * 4, 0, 1); faja = np.clip((z - 73) * 4, 0, 1) * np.clip((85.5 - z) * 4, 0, 1); ch = np.maximum(panel, faja); T = mezcla(T, co, ch); lat = np.where(np.abs(nx) > .6, y, cx)
        T = mezcla(T, co * .82, ch * (z < 94) * raya(z % 2.5, 1.25, .58)); T = oscurece(T, ch * (z < 94) * raya(np.abs(z % 2.5 - 1.25), .64, .10), .45); T = oscurece(T, ch * (z < 94) * raya(z % 2.5, 1.25, .58) * raya(lat % 2.3, 1.15, .12), .45)      # cintas para los bolsillos
        T = oscurece(T, np.maximum(fr, es) * (raya(an, 8.9, .28) * (z > 85.5) * (z < alto) + raya(z, alto, .30) * (an < 8.9)) + raya(z, 85.4, .25) * (an > 8.9) + raya(z, 73, .25), .5)
        tir = np.clip((1.9 - np.abs(an - 6.2)) * 5, 0, 1) * (z > 92) * np.clip((103.4 - z) * 3, 0, 1); T = mezcla(T, CORREA, tir); T = oscurece(T, raya(np.abs(an - 6.2), 1.9, .2) * (z > 92) * (z < 103.2), .5)                                      # hombreras
        T = mezcla(T, (84, 82, 58), fr * (np.abs(cx - 3.6) < 2.1) * (np.abs(z - 94.9) < .75)); T = mezcla(T, CORREA, raya(z, 68.0, 1.5)); T = oscurece(T, raya(np.abs(z - 68), 1.55, .18), .5); T = mezcla(T, (46, 46, 42), raya(z, 68.0, 1.3) * fr * raya(cx, 0, 1.7)); T = oscurece(T, raya(z, 101.0 + .10 * an, .25) * fr * (an < 5), .35)
    elif kind == "bols_t": T = coyote(P) * .92; c, n, a, an_, z0, z1 = im.base.cajas()["bols_t"]; T = oscurece(T, raya(z, z1 - 3.4, .14) * (N @ n > .2), .5); col, m = base.muestra(ROJO, ((P - c) @ a) / 4.4 + .5, .5 - (z - (z0 + z1) / 2 + .8) / 4.4); T = mezcla(T, col, m * (N @ n > .3))      # botiquin
    elif kind == "bols_c1": T = multicam(Q) * .98
    elif k in ("bols", "mochila", "hebilla"):
        T = equipo(Q) * (1 + .10 * arruga((5, 5, 3), 34))[..., None]
        if k == "mochila" or kind.startswith("bols_m"): T = T * np.where((z % 2.6) < 1.15, .84, 1.0)[..., None]; T = oscurece(T, raya(z % 2.6, 1.15, .11) + raya(z % 2.6, .04, .11), .4)
    elif k == "mano": T = np.empty(P.shape); T[:] = GUANTE; T = T * (1 + .10 * arruga((2.4, 2.4, 2.4), 36))[..., None]; m, r = im.MANOS[kind]; T = mezcla(T, (66, 54, 40), np.clip((r - np.linalg.norm(P - m, axis=-1)) * 1.5, 0, 1) * .5)
    elif k == "cabeza":                                           # cara, con el barboquejo de cuatro puntos y la barbillera
        T = base_cara(P, N); a = np.abs(x + 1.75); T = mezcla(T, (70, 74, 50), np.maximum(raya(a - .22 * (z - 105.2), 4.15, .42) * (z > 104.4) * (z < 112) * (y < 2.5), raya(z, 104.5 + .10 * a ** 1.5, .50) * (a < 4.6) * (y < 1)))
    else: T = base_pinta(kind, P, Q, N, luz)
    return T * (1 + .035 * ruido(P, (.5, .5, .5), 41, 1))[..., None] if k not in ("brazo", "bota", "cana", "aro") else T
base_pinta, base_cara = base.pinta, base.cara
def brazo(T, P, N, _):
    """Bandera del brazo izquierdo y, debajo, el parche redondo de la unidad, de tono apagado."""
    T = pon_bandera(T, P, N, im.llana()); n, a, b, c = base.ejes_bandera(); u, v = (P - c) @ a, (P - c) @ b + 5.1; r = np.hypot(u / 1.75, v / 2.15); m = np.clip((1 - r) * 8, 0, 1) * (N @ n > .1) * (np.abs((P - c) @ n) < 5)
    T = mezcla(T, (50, 62, 46), m); return mezcla(T, (30, 34, 28), m * np.maximum(raya(r, .9, .08), (np.abs(u) < .28) * (np.abs(v) < 1.2) + (np.abs(v - .35) < .26) * (np.abs(u) < .95)))
pon_bandera, bolsillo_ = base.pon_bandera, base.bolsillo
def bolsillo(T, P, N, k, caja): return T if k == "bols_t" else bolsillo_(T, P, N, k, caja)
def extra(img, d, charts, density, to_px):
    """La misma pasada que boinas.py, con la pintura y los colores de este archivo."""
    cambios = dict(pinta=pinta, costado_arma=costado_arma, COLOURS={k: v for k, v in COLOURS.items() if k != "rollo"}, CINTA=CORREA, PARTES=dict(base.PARTES, casco="cabeza", rollo="tronco"), BOTA=(146, 110, 78), SUELA=(88, 68, 50), boscoso=boscoso, pon_bandera=brazo, bolsillo=bolsillo)
    antes = {k: getattr(base, k) for k in cambios}
    try: [setattr(base, k, v) for k, v in cambios.items()]; base.extra(img, d, charts, density, to_px)
    finally: [setattr(base, k, v) for k, v in antes.items()]
