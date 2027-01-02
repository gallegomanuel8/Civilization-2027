"""Infanteria de Marina (Brigada «Tercio de Armada»), para tools/shipgen.py.

Mismo soldado animado que los Boinas Verdes (boinas.py): cuerpo, correaje y mochila con sus vertices, normales y pesos de serie, asi que las 31 animaciones
no se tocan. Cambian el casco con sus auriculares, el fusil, la funda de la pistola y la pintura. Sigue fotos del Estado Mayor de la Defensa de mayo de 2026
(ejercicio Eagle Thunder, Rumania): casco FEDUR Fe-Aguila, HK416A5 de 14,5 pulgadas con visor y aumento Aimpoint, equipo marron coyote y uniforme boscoso pixelado.

Las coordenadas son las de boinas.py. El fusil se dibuja en el mismo perfil (0,586 mm por pixel), con la empuñadura en el mismo sitio.
"""
import collections, math
import numpy as np
from PIL import Image, ImageDraw
import shipgen as sg
import boinas as base
from boinas import A, CABEZA, CB, borde, mezcla, oscurece, plancha, pon, raya, ruido, tubo

PIERNA_D = "Base HumanRThigh"
EYE = 156                                                         # eje del cañon en el perfil

# ------------------------------------------------------------------------------------------------------------------ el fusil HK416A5
def hk416(S):
    # culata, tubo del muelle y tuerca
    plancha(S, [(18, 122), (58, 114), (296, 124), (306, 184), (250, 198), (62, 320), (20, 334)], 36, "arma", .14); tubo(S, EYE, [(300, 24), (506, 24)], "arma_t", 8, (False, False)); tubo(S, EYE, [(478, 30), (500, 30)], "arma_t", 8)
    # cajon de mecanismos, brocal del cargador, empuñadura, guardamonte y disparador
    plancha(S, [(500, 112), (852, 112), (852, 200), (500, 200)], 40, "arma", .18); plancha(S, [(496, 196), (838, 196), (838, 236), (505, 242)], 26, "arma", .10); plancha(S, [(716, 232), (832, 232), (836, 288), (722, 296)], 32, "arma", .10)
    plancha(S, [(515, 238), (624, 238), (592, 302), (532, 428), (455, 386)], 32, "arma", .20); plancha(S, [(612, 286), (720, 282), (720, 292), (612, 297)], 13, "arma"); plancha(S, [(634, 240), (652, 240), (656, 286), (644, 290)], 8, "arma")
    # cargador
    plancha(S, [(728, 292), (832, 286), (848, 376), (742, 390)], 24, "cargador", canto="cargador"); plancha(S, [(742, 390), (848, 376), (878, 462), (774, 490)], 24, "cargador", canto="cargador")
    # carril superior corrido, guardamanos de cuatro carriles y apoyo delantero
    plancha(S, [(506, 94), (1287, 94), (1287, 113), (506, 113)], 21, "carril", canto="carril"); plancha(S, [(851, 112), (1287, 112), (1287, 200), (851, 200)], 44, "arma", .20)
    plancha(S, [(862, 140), (1282, 140), (1282, 176), (862, 176)], 60, "riel", .06, canto="riel"); plancha(S, [(862, 199), (1282, 199), (1282, 214), (862, 214)], 21, "riel", canto="riel"); plancha(S, [(1134, 212), (1225, 212), (1225, 238), (1134, 238)], 24, "arma")
    # cañon y bocacha
    tubo(S, EYE, [(1284, 17), (1482, 15)], "arma_t", 8, (False, False)); tubo(S, EYE, [(1480, 19), (1566, 19)], "arma_t", 8, tapa="hueco")
    # aumento 3X, punto rojo y laser del guardamanos
    plancha(S, [(664, 0), (732, 0), (732, 72), (664, 72)], 34, "visor", .10, canto="visor"); plancha(S, [(676, 70), (732, 70), (732, 96), (676, 96)], 24, "visor", canto="visor"); tubo(S, 32, [(511, 35), (536, 36), (540, 32), (606, 35), (622, 30), (668, 30)], "visor", 10, tapa="lente")
    plancha(S, [(764, 44), (858, 44), (858, 96), (764, 96)], 28, "visor", canto="visor"); tubo(S, 30, [(745, 32), (776, 32), (780, 29), (846, 29), (850, 33), (878, 33)], "visor", 10, tapa="lente")
    plancha(S, [(1010, 44), (1192, 44), (1192, 92), (1010, 92)], 54, "visor", .12, canto="visor"); plancha(S, [(1030, 30), (1112, 30), (1112, 46), (1030, 46)], 22, "visor", canto="visor"); tubo(S, 62, [(1186, 11), (1222, 11)], "visor", 6, tapa="lente"); plancha(S, [(523, 80), (636, 78), (636, 95), (523, 95)], 20, "visor", canto="visor")

def costado_arma(x, y, k, der=True):
    """Dibujo del costado del fusil, en pixeles del perfil."""
    T = np.empty(x.shape + (3,)); T[:] = COLOURS[k]; caja = lambda a, b, c, d: (x > a) & (x < c) & (y > b) & (y < d); marco = lambda a, b, c, d, g=2.4: caja(a - g, b - g, c + g, d + g) & ~caja(a + g, b + g, c - g, d - g)
    pon_ = lambda m, c: np.where(m[..., None], c if isinstance(c, tuple) else T * c, T)
    if k == "arma":
        if der: T = pon_(marco(700, 142, 822, 176), .5); T = pon_(caja(703, 145, 819, 173), (70, 70, 68)); T = pon_(caja(676, 150, 694, 186), .6)      # ventana de expulsion
        T = pon_(caja(500, 113, 852, 126), 1.35); T = pon_(caja(500, 126, 852, 134), 1.15); T = pon_(caja(500, 197, 850, 201), .45); T = pon_(caja(636, 150, 668, 184), 1.25); T = pon_(caja(740, 206, 770, 262), 1.3); T = pon_(marco(740, 206, 770, 262), .6)
        T = pon_(marco(506, 200, 836, 240, 1.8), .6); T = pon_(marco(720, 236, 834, 292), .6)
        for cx, cy, r in ((600, 216, 9), (668, 216, 6), (806, 214, 6), (520, 214, 6)): T = pon_(np.abs(np.hypot(x - cx, y - cy) - r) < 2.6, .5)
        for a, c in ((574, (170, 168, 160)), (640, (150, 40, 34))): T = pon_(caja(a, 208, a + 12, 218), c)              # seguro y marcas de tiro
        for c in range(900, 1280, 74): T = pon_(caja(c - 24, 122, c + 24, 134), (18, 18, 19))                          # ventanas del guardamanos
        T = pon_((x > 455) & (x < 625) & (y > 250) & ((x * .5 + y) % 9 < 3), .84); T = pon_(marco(70, 150, 288, 176) | ((x > 24) & (x < 50) & (y % 14 < 4) & (y > 130)), .55)
    elif k == "cargador": T = pon_(np.abs((x - 742 - (y - 292) * .16 - np.maximum(0, y - 380) * .16) % 34 - 17) < 2.4, .6); T = pon_(caja(700, 296, 900, 312), .7)
    elif k in ("carril", "riel"): T = pon_((x % 17) < 7, .55)
    elif k == "visor": T = pon_(marco(680, 40, 722, 90) | marco(772, 52, 850, 90) | marco(1020, 52, 1182, 86), 1.5)
    return T

# ------------------------------------------------------------------------------------------------------------------ casco y auriculares
ALTO = 121.9                                                      # coronilla del casco
BAJO = ((0, 113.0), (35, 112.9), (58, 113.5), (82, 114.3), (100, 113.2), (116, 110.4), (132, 109.0), (155, 108.6), (180, 108.8))      # borde del casco segun hacia donde mire (0 = frente): despeja las orejas
ACC = set()                                                       # puntos de los accesorios: caras planas, sin suavizar
def bajo(w): return float(np.interp(abs((math.degrees(w) + 180) % 360 - 180), [a for a, _ in BAJO], [z for _, z in BAJO]))
def radio(w):
    """Contorno del casco visto desde arriba: algo mas largo que ancho."""
    return 1 / ((abs(math.sin(w)) / 7.6) ** 2.25 + (abs(math.cos(w)) / (9.55 if math.cos(w) > 0 else 9.95)) ** 2.25) ** (1 / 2.25)
CY = CB[1] - .35
def punto(w, a, mas=0.0):
    """Punto del casco: w, direccion; a, subida de 0 (borde) a 90 grados (coronilla)."""
    r = (radio(w) + mas) * math.cos(a) ** .80; z = bajo(w); return (CB[0] + r * math.sin(w), CY - r * math.cos(w), z + (ALTO + mas - z) * math.sin(a) ** .92)
def casco(S):
    n = 24; W = [2 * math.pi * k / n for k in range(n)]; SUB = [math.radians(g) for g in (0, 9, 22, 37, 53, 69)]; R = [[punto(w, a) for w in W] for a in SUB]; O = (CB[0], CY, 112)
    den = []
    for w in W: r, z = borde(w); p = punto(w, 0, -.55); den.append(((p[0], p[1], p[2] + .1), (CB[0] + math.sin(w) * r * .8, CB[1] - math.cos(w) * r * .8, min(z, bajo(w)) - .15)))
    for (A_, B_) in zip(R, R[1:]):
        for k in range(n):
            j = (k + 1) % n; w = (W[k] + math.pi / n + math.pi / 4) % (2 * math.pi); z = "casco_%d" % (w // (math.pi / 2)) if A_ is not R[-2] else "casco_c"
            for P in ([A_[k], A_[j], B_[j]], [A_[k], B_[j], B_[k]]): pon(S, P, "casco", O, z, CABEZA, esc=1.7)
    for k in range(n): pon(S, [R[-1][k], R[-1][(k + 1) % n], (CB[0], CY, ALTO)], "casco", O, "casco_c", CABEZA, esc=1.7)
    for k in range(n):                                            # canto y forro: cierran el casco contra la cabeza
        j = (k + 1) % n; pon(S, [R[0][k], R[0][j], den[j][0], den[k][0]], "forro", (CB[0], CY, 125), None, CABEZA, liso=True); pon(S, [den[k][0], den[j][0], den[j][1], den[k][1]], "forro", (CB[0], CY, 125), None, CABEZA, liso=True)

def prisma(S, c, ejes, medio, kind, hueso=CABEZA, tapa=.78, n=8, pot=3.2, chart=None):
    """Caja de esquinas redondas: eje corto hacia fuera (ejes[0]) y contorno de n lados en el plano de los otros dos."""
    e, u, v = (np.array(x, float) / np.linalg.norm(x) for x in ejes); c = np.array(c, float); W = [2 * math.pi * (k + .5) / n for k in range(n)]; f = lambda t: math.copysign(abs(t) ** (2 / pot), t)
    an = lambda h, s: [tuple(c + e * h + u * medio[1] * s * f(math.cos(w)) + v * medio[2] * s * f(math.sin(w))) for w in W]; R = [an(-medio[0], 1), an(medio[0] * .35, 1), an(medio[0], tapa)]; k0 = len(S.faces)
    for a, b in zip(R, R[1:]):
        for k in range(n): j = (k + 1) % n; pon(S, [a[k], a[j], b[j], b[k]], kind, c - e * medio[0] * .2, None, hueso, liso=True)
    pon(S, R[2], kind, c, chart, hueso, liso=chart is None, esc=1.7 if chart else None); pon(S, R[0], kind, c, None, hueso, liso=True)
    for g in S.faces[k0:]: ACC.update(tuple(round(t, 2) for t in p) for p in g["pts"])
def barra(S, p, q, g, kind, hueso=CABEZA):
    """Varilla de seccion cuadrada entre dos puntos."""
    p, q = np.array(p, float), np.array(q, float); e = (q - p) / np.linalg.norm(q - p); u = np.cross(e, [0, 0, 1.]); u /= np.linalg.norm(u); v = np.cross(e, u); k0 = len(S.faces)
    E = [u * g + v * g, -u * g + v * g, -u * g - v * g, u * g - v * g]
    for k in range(4): a, b = E[k], E[(k + 1) % 4]; pon(S, [p + a, p + b, q + b, q + a], kind, (p + q) / 2, None, hueso, liso=True)
    for x, o in ((p, q), (q, p)): pon(S, [x + a for a in E], kind, o, None, hueso, liso=True)
    for f in S.faces[k0:]: ACC.update(tuple(round(float(t), 2) for t in x) for x in f["pts"])
def accesorios(S):
    x0 = CB[0]
    for s in (1, -1):                                             # auriculares, con su brazo hasta el carril del casco
        prisma(S, (x0 + s * 6.35, 2.3, 110.5), ((s, 0, .10), (0, 1, 0), (0, 0, 1)), (1.45, 2.5, 3.05), "copa", chart="copa_%d" % (s > 0), n=10, pot=3.6); prisma(S, (x0 + s * 7.45, .7, 116.2), ((s, 0, .3), (0, 1, 0), (0, 0, 1)), (.55, 1.05, 1.0), "soporte")
        for d in (-.5, .6): barra(S, (x0 + s * 7.75, .9 + d, 115.7), (x0 + s * 7.5, 1.9 + d * 1.4, 112.9), .10, "soporte")
    barra(S, (x0 + 6.6, .5, 108.9), (x0 + 5.2, -5.6, 107.3), .15, "soporte"); barra(S, (x0 + 5.2, -5.6, 107.3), (x0 + 2.0, -7.4, 107.0), .15, "soporte"); prisma(S, (x0 + 1.5, -7.6, 107.0), ((0, -1, 0), (1, 0, 0), (0, 0, 1)), (.45, .62, .45), "soporte", n=6)      # microfono
    prisma(S, (x0, CY - 9.25, 116.6), ((0, -1, .30), (1, 0, 0), (0, .30, 1)), (.55, 1.25, 1.5), "soporte"); prisma(S, (x0, CY - 9.9, 117.5), ((0, -1, .30), (1, 0, 0), (0, .30, 1)), (.65, .8, .75), "soporte"); barra(S, (x0 - .55, CY - 9.9, 118.0), (x0 - .5, CY - 9.6, 120.1), .14, "soporte"); barra(S, (x0 + .55, CY - 9.9, 118.0), (x0 + .5, CY - 9.6, 120.1), .14, "soporte"); barra(S, (x0 - .62, CY - 9.6, 120.05), (x0 + .62, CY - 9.6, 120.05), .14, "soporte")      # montura del visor nocturno
    prisma(S, (x0, CY + 3.6, 121.35), ((0, .34, 1), (1, 0, 0), (0, 1, -.34)), (.85, 1.75, 2.2), "baliza")                          # baliza
    prisma(S, (x0, CY + 9.35, 115.6), ((0, 1, .30), (1, 0, 0), (0, -.30, 1)), (.85, 3.0, 3.3), "contra", chart="contra", tapa=.92, n=12)      # bolsa trasera, con la bandera
    c = np.array((-17.2, 1.2, 57.0)); prisma(S, c, ((-1, 0, 0), (0, 1, 0), (0, .12, 1)), (1.35, 1.75, 5.2), "funda", PIERNA_D); prisma(S, c + (0, 1.7, 5.4), ((-1, 0, 0), (0, 1, .5), (0, -.5, 1)), (.75, 1.2, 2.1), "funda", PIERNA_D); prisma(S, (-14.9, 1.0, 60.5), ((-1, 0, 0), (0, 1, 0), (0, 0, 1)), (1.2, 1.3, 2.6), "funda", PIERNA_D)

def build():
    ACC.clear(); S = sg.Ship(); base.cuerpo(S); casco(S); accesorios(S); hk416(S); return S
def normales(verts):
    """Como en boinas.py, pero los accesorios conservan sus caras planas."""
    L = [(v, v["normal"]) for v in verts if v["bone_name"] == CABEZA and tuple(round(c, 2) for c in v["pos"]) in ACC and base.llave(v["pos"], v["normal"]) not in base.ORIG]; base.normales(verts)
    for v, n in L: v["normal"] = n

# ------------------------------------------------------------------------------------------------------------------ pintura
COYOTE, COYOTE_O, CAMISETA = (166, 136, 95), (122, 97, 65), (186, 156, 133)
COLOURS = {"arma": (50, 51, 54), "canto": (68, 69, 73), "canto_o": (40, 41, 44), "arma_t": (42, 42, 45), "hueco": (12, 12, 12), "cargador": (40, 41, 43), "cargador_o": (36, 37, 39), "carril": (46, 47, 50), "carril_o": (54, 55, 58), "riel": (52, 53, 56), "riel_o": (48, 49, 52),
           "visor": (54, 55, 59), "visor_o": (46, 47, 50), "lente": (66, 50, 78), "forro": (74, 60, 42), "copa": (66, 68, 70), "soporte": (36, 37, 39), "baliza": (176, 180, 178), "funda": (38, 39, 41), "contra": COYOTE}
PLAIN = set(COLOURS) | base.PLAIN | {"casco"}
def coyote(P):
    return np.array(COYOTE) * (1 + .07 * ruido(P, (5, 5, 3), 34) + .05 * ruido(P, (.7, .7, .7), 44, 1))[..., None]
def boscoso(P):
    """El mismo pixelado de boinas.py con las manchas de las fotos: pardo en zonas grandes y el oscuro en pintas pequeñas."""
    T = np.empty(P.shape); T[:] = (96, 99, 66); T[ruido(P, (5.6, 5.6, 4.0), 51) > .13] = (112, 91, 69); T[ruido(P, (4.0, 4.0, 2.3), 52) > .29] = (124, 120, 88); T[ruido(P, (3.0, 3.0, 1.75), 53) > .35] = (60, 55, 44); return T
def llana():
    """Bandera sin escudo, como los parches de las fotos."""
    im = Image.new("RGBA", (480, 320), (176, 30, 36, 255)); d = ImageDraw.Draw(im); d.rectangle([0, 80, 480, 240], fill=(240, 192, 42, 255)); d.rectangle([0, 0, 479, 319], outline=(84, 70, 52, 255), width=14); return im
def cortes(T, m, u, z, paso=2.05, largo=2.5):
    """Ranuras cortadas a laser del chaleco: filas de rayas cortas y oscuras."""
    return oscurece(T, m * raya(z % paso, paso / 2, .16) * (np.abs(u % largo - largo / 2) < largo * .36), .58)

def pinta_casco(P, N):
    x, y, z = P[..., 0] - CB[0], P[..., 1] - CY, P[..., 2]; w = np.abs(np.degrees(np.arctan2(x, -y))); b = np.interp(w, [a for a, _ in BAJO], [c for _, c in BAJO]); h = z - b; T = coyote(P) * 1.02
    ax = np.abs(x); cin = np.maximum.reduce([raya(ax, 1.75, .55) * (h > 2.2), raya(w, 60 + 3.0 * h, 4.2) * (h > 3.0) * (ax > 1.9), raya(w, 130 - 1.6 * h, 4.2) * (h > 1.4) * (ax > 1.9), raya(h, 3.35, .42) * (ax > 1.9)]); borde_ = np.maximum.reduce([raya(np.abs(ax - 1.75), .62, .09) * (h > 2.2), raya(np.abs(w - 60 - 3.0 * h), 4.9, .7) * (h > 3.7) * (ax > 2.4), raya(np.abs(w - 130 + 1.6 * h), 4.9, .7) * (h > 3.7) * (ax > 2.4), raya(h, 3.85, .10) * (ax > 2.4)])
    malla = (h > 3.8) * (ax > 2.3) * (1 - cin); q = .40; T = T * (1 - .08 * malla * ((np.floor(P[..., 0] / q) + np.floor(P[..., 1] / q) + np.floor(z / q)) % 2))[..., None]; T = mezcla(T, (176, 145, 110), cin * .75); T = oscurece(T, borde_ * (1 - cin), .42)      # rejilla entre cintas cosidas
    T = oscurece(T, raya(h, 1.05, .12) * (w < 50), .35); T = oscurece(T, raya(h, .25, .2), .25)
    pla = (ax < 2.5) * (h > 1.7) * (h < 4.7) * (w < 60); T = mezcla(T, np.array(COYOTE) * .90, pla); T = oscurece(T, (raya(ax, 2.5, .10) * (h > 1.7) * (h < 4.7) + raya(h, 1.7, .10) * (ax < 2.5) + raya(h, 4.7, .10) * (ax < 2.5)) * (w < 60), .5)
    for a, b_ in ((2.0, 2.2), (2.0, 3.2), (2.0, 4.2)): T = mezcla(T, (46, 38, 28), np.clip((.24 - np.hypot(ax - a, h - b_)) * 10, 0, 1) * (w < 60))      # placa de la montura, con sus taladros
    riel = (w > 52) * (w < 124) * (h > .7) * (h < 2.7); T = mezcla(T, np.array(COYOTE) * .88, riel); T = oscurece(T, raya(h, .7, .12) * (w > 52) * (w < 124) + raya(h, 2.7, .12) * (w > 52) * (w < 124) + raya(w, 52, .9) * (h > .7) * (h < 2.7) + raya(w, 124, .9) * (h > .7) * (h < 2.7), .5); T = oscurece(T, riel * (np.abs(h - 1.7) < .5) * ((w % 7.5) < 3.0), .62)      # carril lateral
    for a, c in ((46, 2.9), (131, 5.6)): T = mezcla(T, (196, 190, 176), np.clip((.34 - np.hypot((w - a) * .13, h - c)) * 8, 0, 1))      # remaches
    return T

def pinta(kind, P, Q, N, luz):
    """Color de cada punto. P: posicion; Q: la misma, a saltos de un 'pixel' de tela; N: normal suave."""
    x, y, z = P[..., 0], P[..., 1], P[..., 2]; nx, ny = N[..., 0], N[..., 1]; k = kind.split("_")[0]; arruga = lambda e, s=31: ruido(P, e, s, 2)
    if k == "casco": T = pinta_casco(P, N)
    elif k == "contra":                                           # bolsa trasera del casco: parche verde con el grupo sanguineo y bandera
        T = coyote(P); u, v = -(x - CB[0]), z - 116.0; T = mezcla(T, (118, 116, 78), (np.abs(u) < 1.5) * (np.abs(v - 1.45) < .95)); T = mezcla(T, (40, 40, 32), (np.abs(np.hypot(u, v - 1.7) - .38) < .13) * 1. + (np.abs(u) < 1.0) * raya(v, .85, .12)); col, m = base.muestra(llana(), u / 3.7 + .5, .5 - (v + 1.05) / 2.47); T = mezcla(T, col, m * (N[..., 1] > .3))
    elif k == "pierna":
        T = boscoso(Q) * (1 + .22 * arruga((7, 7, 2.4)))[..., None]; s = np.where(x > 0, 1, -1); cx = np.where(z > 45, 8.4, 10.4) * s
        bol = (z > 40.5) & (z < 53) & (np.abs(y + .5) < 5.4) & (nx * s > .35); T = oscurece(T, bol & ((raya(z, 41, .32) + raya(z, 52.4, .32) + raya(z, 49.4, .30) + raya(np.abs(y + .5), 5.0, .30)) > .3), .42); T = T * np.where(bol & (z > 49.4), 1.07, 1.0)[..., None]      # bolsillo
        fr = np.clip((-ny - .10) * 5, 0, 1); rod = (np.abs((x - cx) / 4.4) ** 3 + np.abs((z - 37.6) / 6.2) ** 3); T = T * (1 + .06 * np.clip((1 - rod) * 6, 0, 1) * fr)[..., None]; T = oscurece(T, raya(rod, 1.0, .10) * fr, .32); T = oscurece(T, fr * (rod < 1) * raya(np.abs(z - 37.6), 2.1, .22), .22)      # refuerzo de la rodilla, del mismo camuflaje
        T = mezcla(T, np.array((128, 114, 90)), np.clip((23 - z) / 14, 0, .30))
    elif k == "torso":
        cam = boscoso(Q) * (1 + .22 * arruga((7, 7, 2.4)))[..., None]; cx = x + .6; an = np.abs(cx); sep = np.clip((z - 98.6 + .34 * an) * 2, 0, 1); bajo_ = np.clip((66.5 - z) * 3, 0, 1); T = np.empty(P.shape); T[:] = CAMISETA; T = T * (1 + .15 * arruga((6, 6, 3), 33))[..., None]; T = mezcla(T, cam, np.maximum(sep, bajo_))      # camisa de combate: tronco liso y hombros de camuflaje
        fr = np.clip(-ny * 5 + .3, 0, 1); es = np.clip(ny * 5 + .3, 0, 1); alto = 98.0 - .5 * np.clip(an - 5.2, 0, 9) ** 1.5; co = coyote(P)
        panel = np.maximum(fr, es) * np.clip((8.9 - an) * 5, 0, 1) * np.clip((alto - z) * 4, 0, 1) * np.clip((z - 71) * 4, 0, 1); faja = np.clip((z - 73) * 4, 0, 1) * np.clip((85.5 - z) * 4, 0, 1); ch = np.maximum(panel, faja)
        T = mezcla(T, co, ch); lat = np.where(np.abs(nx) > .6, y, cx); T = cortes(T, ch * (z < 94), lat + .2, z)
        T = oscurece(T, np.maximum(fr, es) * (raya(an, 8.9, .28) * (z > 85.5) * (z < alto) + raya(z, alto, .30) * (an < 8.9)) + raya(z, 85.4, .25) * (an > 8.9) + raya(z, 73, .25), .5)
        tir = np.clip((1.9 - np.abs(an - 6.2)) * 5, 0, 1) * (z > 92) * np.clip((103.4 - z) * 3, 0, 1); T = mezcla(T, co * .96, tir); T = oscurece(T, raya(np.abs(an - 6.2), 1.9, .2) * (z > 92) * (z < 103.2), .5)                                      # hombreras del chaleco
        T = mezcla(T, (84, 82, 58), fr * (np.abs(cx - 3.6) < 2.1) * (np.abs(z - 94.9) < .75)); T = mezcla(T, np.array(COYOTE_O), raya(z, 68.0, 1.5)); T = oscurece(T, raya(np.abs(z - 68), 1.55, .18), .5); T = mezcla(T, (52, 50, 46), raya(z, 68.0, 1.3) * fr * raya(cx, 0, 1.7))      # parche y cinturon
        T = oscurece(T, raya(z, 101.0 + .10 * an, .25) * fr * (an < 5), .35)
    elif k in ("bols", "mochila", "hebilla"): T = coyote(P) * (1 + .08 * arruga((5, 5, 3), 34))[..., None]
    elif k == "mano": T = coyote(P) * np.array((.95, .92, .88)) * (1 + .08 * arruga((2.4, 2.4, 2.4), 36))[..., None]; m, r = (MANOS[kind]); T = mezcla(T, (74, 62, 46), np.clip((r - np.linalg.norm(P - m, axis=-1)) * 1.5, 0, 1) * .55)      # palma y puño mas oscuros
    elif k == "copa":                                             # auriculares: carcasa con nervios y mando
        T = np.empty(P.shape); T[:] = (74, 76, 79); u, v = y - 2.3, z - 110.5; T = T * (1 + .06 * arruga((1.2, 1.2, 1.2), 37))[..., None]; T = oscurece(T, raya(np.abs(u), 1.55, .10) * (v > -1.2) + raya(v, -1.25, .11), .45); T = mezcla(T, (40, 41, 43), np.clip((.72 - np.hypot(u + .2, v + 2.0)) * 6, 0, 1) + (v < -1.3) * .45); T = mezcla(T, (112, 114, 118), (np.abs(u) < 1.3) * raya(v, 1.5, .5) * .6)
    elif k == "cabeza":
        T = cara_(P, N); c = x + 1.75; a = np.abs(c); fr = np.clip((-ny + .15) * 5, 0, 1); gaf = ((a - 1.95) / 2.05) ** 2 * np.where(a > 1.95, .9, 1.0) + ((z - 112.0 + .05 * a) / 1.0) ** 2; T = mezcla(T, (26, 25, 26), np.clip((1 - gaf) * 6, 0, 1) * fr); T = mezcla(T, (22, 22, 23), raya(z, 112.55, .30) * (a < 5.6) * (y < 2)); T = mezcla(T, (96, 88, 84), np.clip((1 - ((a - 2.5) / .7) ** 2 - ((z - 112.35) / .22) ** 2) * 4, 0, 1) * fr * .6)      # gafas oscuras con su patilla
        T = mezcla(T, np.array(COYOTE) * .82, raya(z, 104.0 + .95 * np.maximum(0, a - 1.6), .42) * (y < 2.6) * (z < 110))      # barboquejo
    else: T = _pinta(kind, P, Q, N, luz)
    return T * (1 + .035 * ruido(P, (.5, .5, .5), 41, 1))[..., None] if k not in ("brazo", "bota", "cana", "aro") else T
def manos():
    """Centro de la palma de cada mano, para el refuerzo del guante."""
    P, N, W, T, Z = base.soldado(); return {k: (P[np.unique(T[Z == k])].mean(0) + np.array(d), 5.0) for k, d in (("mano_i", (0, 2.5, -2.5)), ("mano_d", (1.5, 2.5, 1.0)))}
MANOS = manos()
_pinta, cara_, _pon = base.pinta, base.cara, base.pon_bandera
def extra(img, d, charts, density, to_px):
    """La misma pasada que boinas.py, con la pintura y los colores de este archivo."""
    cambios = dict(pinta=pinta, costado_arma=costado_arma, COLOURS={k: v for k, v in COLOURS.items() if k not in ("contra", "copa")}, CINTA=COYOTE_O, PARTES=dict(base.PARTES, casco="cabeza", contra="cabeza", copa="cabeza"), boscoso=boscoso, pon_bandera=lambda T, P, N, im: _pon(T, P, N, llana()), BOTA=(168, 138, 102), SUELA=(118, 96, 74))
    antes = {k: getattr(base, k) for k in cambios}
    try: [setattr(base, k, v) for k, v in cambios.items()]; base.extra(img, d, charts, density, to_px)
    finally: [setattr(base, k, v) for k, v in antes.items()]
