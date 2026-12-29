"""F-75 Extremadura (clase Baleares), para tools/shipgen.py.

Modelo propio. Medidas sacadas de siete fotos ajustadas a la vez (dos de la F-75 y cinco de su gemela, la F-71), con unos 30 cm
de error en altura y 1 o 2 m a lo largo: casco de cubierta corrida con la proa lanzada, costado que sube sin escalon hasta la
cubierta 01 (de 40 a 99,8 m a babor y a 97,2 m a estribor), puente bajo de frente plano con chaflanes, torre unica («mack») con
el radar SPS-52, dos Meroka a popa de la torre, cubierta abierta con grua y bote, y caseta de popa con Harpoon, SPG-51 y Mk22.

Unidades del modelo plantilla (Type 45): ~3,1 por metro, proa en -Y, flotacion z = 0, babor = +X.
Aqui todo se escribe en metros: x (babor +), s (desde la punta de la proa) y z (sobre la flotacion).
"""
import math, os
from PIL import Image, ImageDraw, ImageFont
import numpy as np
import shipgen as sg

NUMERAL = "F 75"
K = 3.1                                   # unidades del modelo por metro
L, MANGA, CALADO = 133.6, 14.3, 4.7       # medidas publicadas
Y_BOW = -247.0; Y_STERN = Y_BOW + L * K
HB = MANGA / 2 * K
Y = lambda s: Y_BOW + s * K
Z = lambda h: h * K
def M(p): return (p[0] * K, Y_BOW + p[1] * K, p[2] * K)

# ----------------------------------------------------------------------------- piezas sueltas, en metros
def cara(s, P, kind, dentro, chart=None):
    P = [p for i, p in enumerate(P) if math.dist(p, P[i - 1]) > 1e-4]
    if len(P) >= 3: s.face([M(p) for p in P], kind, M(dentro), chart=chart)
def cil(s, a, b, r, kind, seg=8): s.cylinder(M(a), M(b), r * K, kind, seg=seg)
def caja(s, c, h, kind, yaw=0.0, pitch=0.0, inset=0.0): s.obox(M(c), tuple(q * K for q in h), kind, yaw=yaw, pitch=pitch, inset=inset)
def prisma(s, x0, x1, s0, s1, z0, z1, kind, **k): s.prism(x0 * K, x1 * K, Y(s0), Y(s1), z0 * K, z1 * K, kind, **k)
def bola(s, c, r, kind, seg=10, rings=3): s.dome(M(c), r * K, kind, seg=seg, rings=rings)
def esp(p): return (-p[0], p[1], p[2])
def bloque(s, bot, top, kinds, tk):
    """Pieza de caras planas entre dos poligonos con el mismo numero de puntos."""
    n = len(bot); c = tuple(sum(p[q] for p in bot + top) / (2 * n) for q in range(3))
    for i in range(n):
        j = (i + 1) % n; k = kinds[i] if isinstance(kinds, (list, tuple)) else kinds
        if k: cara(s, [bot[i], bot[j], top[j], top[i]], k, c)
    if tk: cara(s, top, tk, c)
def planta(s, P, z0, z1, kind, tk=None, kinds=None): bloque(s, [(x, v, z0) for x, v in P], [(x, v, z1) for x, v in P], kinds or kind, tk)
def sim(P): return P + [(-x, v) for x, v in P[::-1] if abs(x) > 1e-6]          # media planta de babor -> planta entera
def anillo(c, a, b, n, g=.5): return [(c[0] + a * math.cos(2 * math.pi * (k + g) / n), c[1] + b * math.sin(2 * math.pi * (k + g) / n)) for k in range(n)]
def baranda(s, P, alto=1.0, paso=2.6):
    """Barandilla sobre la polilinea P: candeleros y dos pasamanos."""
    for p0, p1 in zip(P, P[1:]):
        n = max(1, round(math.dist(p0, p1) / paso))
        for k in range(n):
            a = tuple(p0[i] + (p1[i] - p0[i]) * k / n for i in range(3)); cil(s, a, (a[0], a[1], a[2] + alto), .045, "rail", 3)
        for f in (.52, 1.0): cil(s, (p0[0], p0[1], p0[2] + alto * f), (p1[0], p1[1], p1[2] + alto * f), .032, "rail", 3)
def escala(s, a, b, ancho=.6, eje=0):
    """Escala entre los puntos a (pie) y b (cabeza); eje = 0 si los peldaños van en x, 1 si van en s."""
    d = (ancho / 2, 0, 0) if eje == 0 else (0, ancho / 2, 0); n = max(2, round((b[2] - a[2]) / .55))
    for q in (-1, 1): cil(s, tuple(a[i] + q * d[i] for i in range(3)), tuple(b[i] + q * d[i] for i in range(3)), .04, "rail", 3)
    for k in range(1, n):
        c = [a[i] + (b[i] - a[i]) * k / n for i in range(3)]; cil(s, tuple(c[i] - d[i] for i in range(3)), tuple(c[i] + d[i] for i in range(3)), .03, "rail", 3)
def disco(s, c, r, eje, kind, prof=.35, seg=12, detras=True):
    """Antena de plato: c = centro de la boca, eje = hacia donde mira."""
    e = sg.norm(eje); u = sg.norm(sg.cross(e, (0, 0, 1) if abs(e[2]) < .9 else (1, 0, 0))); v = sg.cross(e, u)
    R = [tuple(c[i] + r * (math.cos(t) * u[i] + math.sin(t) * v[i]) for i in range(3)) for t in (2 * math.pi * k / seg for k in range(seg))]; f = tuple(c[i] - prof * e[i] for i in range(3))
    for k in range(seg):
        a, b = R[k], R[(k + 1) % seg]; cara(s, [a, b, f], kind, tuple(c[i] - 9 * e[i] for i in range(3))); cara(s, [a, b, f], "tower2", tuple(c[i] + 9 * e[i] for i in range(3)))

def lin(T, v):
    for (a, p), (b, q) in zip(T, T[1:]):
        if v <= b: return p + (q - p) * (max(v, a) - a) / (b - a)
    return T[-1][1]
def suave(T, v):
    """Curva suave y sin ondas que pasa por los puntos de la tabla (Hermite monotona)."""
    n = len(T); d = [(T[i + 1][1] - T[i][1]) / (T[i + 1][0] - T[i][0]) for i in range(n - 1)]
    m = [d[0]] + [0 if d[i - 1] * d[i] <= 0 else 2 * d[i - 1] * d[i] / (d[i - 1] + d[i]) for i in range(1, n - 1)] + [d[-1]]
    if v <= T[0][0]: return T[0][1]
    for i in range(n - 1):
        if v <= T[i + 1][0]:
            h = T[i + 1][0] - T[i][0]; t = (v - T[i][0]) / h
            return (1 + 2 * t) * (1 - t) ** 2 * T[i][1] + t * (1 - t) ** 2 * h * m[i] + t * t * (3 - 2 * t) * T[i + 1][1] + t * t * (t - 1) * h * m[i + 1]
    return T[-1][1]

# ----------------------------------------------------------------------------- casco
BORDA = [(0, 7.4), (13.1, 6.68), (27.4, 5.77), (40.2, 5.1), (57.2, 4.53), (72.5, 4.2), (90.4, 4.07), (99.8, 4.05), (112.3, 4.08), (130.7, 4.23), (133.6, 4.25)]
CUB01 = [(40.0, 7.65), (46, 7.5), (57, 7.25), (70.8, 6.95), (76, 6.75), (134, 6.75)]     # cubierta 01, con su caida hacia popa
CANTO = [(0, 0), (1.4, .36), (2.9, .98), (4.9, 1.8), (7.05, 2.7), (11.8, 4.1), (16.3, 4.95), (21, 5.4), (26, 5.72), (31, 5.98), (36, 5.95), (40.3, 6.15), (47, 6.62), (56, 7.05), (62, 7.15), (84, 7.15), (92, 6.98), (100, 6.68), (109, 6.12), (118, 5.58), (126, 5.02), (131, 4.58), (133.6, 4.32)]
FLOTA = [(5.8, 0), (7.5, .55), (10, 1.2), (16.6, 2.7), (25.5, 4.1), (35.4, 5.2), (45, 6.0), (55, 6.55), (65, 6.8), (90, 6.8), (100, 6.4), (109, 5.9), (118, 5.3), (126, 4.75), (132.4, 4.28)]
SA, SB, SP, SE = 40.0, 45.95, 118.2, 121.4     # costado alto: empieza; acaba el antepecho de la galeria; empieza y acaba la curva de popa de la caseta
SF = {1: 99.8, -1: 97.2}                       # donde acaba el costado alto en cada banda (babor, estribor) y empieza el pasillo
HUECO = (71.9, 85.3)                           # hueco de los botes
def francobordo(v): return suave(BORDA, v)
def deck(y): return Z(francobordo((y - Y_BOW) / K))
def z01(v): return lin(CUB01, v)
def semimanga(v): return suave(CANTO, v)
def roda(z): return 5.8 * (1 - z / 7.4) if z >= 0 else 5.8 - z * .55
def popa_z(z): return L - 1.25 * max(0.0, 1 - z / 4.25) if z >= 0 else L - 1.25 + z * .3      # espejo inclinado
def quilla(v): return CALADO - (CALADO - .9) * max(0.0, (v - 104.0) / (L - 104.0)) ** 1.5
OBRA = (0.0, .22, .48, .75, 1.0)               # niveles de la obra muerta
VIVA = (1.0, .93, .78, .55, .28)               # niveles de la obra viva (fraccion del calado)
EST = sorted({0.0, .7, 1.6, 2.9, 4.4, 6.2, 8.4, 11, 14, 17.5, 21.5, 26, 31, 35.5, SA, SB, 51, 57, 62, 68.2, 70.6, HUECO[0], 78.5, HUECO[1], 91, SF[-1], SF[1], 105, 111, SP, 123, 127.5, 131, L})
CASCO = set()
def punto(v0, n):
    """Punto de la seccion v0 (medida en la cubierta): n >= 0, nivel de la obra muerta; n < 0, de la viva."""
    lleva = lambda z: roda(z) + v0 * (popa_z(z) - roda(z)) / L
    if n >= 0:
        fb = francobordo(v0); z = n * fb; w = suave(FLOTA, lleva(0.0)); return (0.0 if v0 == 0 else w + (semimanga(v0) - w) * n ** 1.3, lleva(0.0) + (v0 - lleva(0.0)) * n, z)
    v = lleva(-CALADO * -n * .5); D = quilla(v); z = D * n; v = lleva(z)
    return (0.0 if v0 == 0 else suave(FLOTA, lleva(0.0)) * (.05 + .95 * math.sin((1 + n) * math.pi / 2) ** .5), v, z)

def casco(s):
    N = [-q for q in VIVA] + list(OBRA); G = [[punto(v, n) for n in N] for v in EST]; CASCO.clear(); CASCO.update(M((q * p[0], p[1], p[2])) for F in G for p in F for q in (1, -1))
    for q, k in ((1, "hull_s"), (-1, "hull_p")):
        m = lambda p: (q * p[0], p[1], p[2])
        for A, B in zip(G, G[1:]):
            for j in range(len(N) - 1):
                a, b, c, d = m(A[j]), m(A[j + 1]), m(B[j + 1]), m(B[j]); e = (0, (a[1] + c[1]) / 2 + 3, (a[2] + b[2]) / 2 + (1 if a[2] < -.5 else 0))
                cara(s, [a, b, c], k, e, k); cara(s, [a, c, d], k, e, k)
        for A, B in zip(G, G[1:]): cara(s, [m(A[0]), m(B[0]), (0, B[0][1], B[0][2]), (0, A[0][1], A[0][2])], k, (0, A[0][1] + 2, 5), k)
    for A, B in zip(G, G[1:]):                                                                           # cubierta principal
        a, b = A[-1], B[-1]
        if a[1] < SA + 1 or a[1] >= HUECO[0] - .01: cara(s, [a, b, esp(b), esp(a)], "deck", (0, a[1], -50), "deck")
    for a, b in zip(G[-1], G[-1][1:]): cara(s, [a, b, esp(b), esp(a)], "transom", (0, L - 15, 1), "transom")
    # domo del sonar bajo el antepie: gota que asoma bajo la quilla y se funde con ella
    for q, k in ((1, "hull_s"), (-1, "hull_p")):
        R = []
        for v in (8.8, 10.5, 13.5, 17.5, 22.0, 28.0):
            u = (v - 8.0) / 20.0; r = 1.55 * math.sin(math.pi * min(1.0, u * 1.25) ** .8) if u < .8 else 1.55 * (1 - (u - .8) / .2) ** .7 * .55 + .2; h = 1.9 * (0.3 + 0.7 * math.sin(math.pi * min(1.0, u * 1.15) ** .7))
            zc = -4.6 + .9 * max(0.0, (v - 17.5) / 10.5); R.append([(q * r * math.cos(a), v, zc - h * math.sin(a) * 1.05) for a in (math.pi / 2, math.pi / 4, 0)] + [(q * r * math.cos(a) * .7, v, zc + h * .9 * math.sin(a)) for a in (math.pi / 4, math.pi / 2)])
        for A, B in zip(R, R[1:]):
            for j in range(4): cara(s, [A[j], A[j + 1], B[j + 1]], k, (0, (A[j][1] + B[j][1]) / 2, -4.4), k); cara(s, [A[j], B[j + 1], B[j]], k, (0, (A[j][1] + B[j][1]) / 2, -4.4), k)
        for a, b in zip(R[0], R[0][1:]): cara(s, [(0, 7.2, -4.6), a, b], k, (0, 12, -4.6), k)

def costado(s):
    """Costado alto: la plancha del casco sigue hasta la cubierta 01, con el antepecho de la galeria del puente, el panel a paño
    junto a la torre, el hueco de los botes y el pasillo de popa. Cubierta 01 y sus mamparos."""
    vs = [v for v in EST if SA <= v <= SF[1]]; H0, H1 = HUECO
    for q, k in ((1, "hull_s"), (-1, "hull_p")):
        f = lambda v, z: (q * semimanga(v), v, z); C = lambda P: cara(s, P, k, (0, sum(p[1] for p in P) / len(P), 6), k)
        for a, b in zip(vs, vs[1:]):
            if a >= SF[q]: continue
            if H0 <= a < H1: C([f(a, 6.32), f(b, 6.32), f(b, z01(b)), f(a, z01(a))]); continue             # dintel del hueco
            ta, tb = (8.13, 8.05) if a < SB else (z01(a), z01(b)); C([f(a, francobordo(a)), f(b, francobordo(b)), f(b, tb), f(a, ta)])
        C([f(68.2, z01(68.2)), f(70.6, z01(70.6)), f(70.6, 9.0), f(68.2, 9.0)])                           # panel a paño junto a la torre
        g = lambda v, z, e=.12: (q * (semimanga(v) - e), v, z); cara(s, [g(68.2, z01(68.2)), g(70.6, z01(70.6)), g(70.6, 9.0), g(68.2, 9.0)], "super", (q * 20, 69.4, 8))
        for v, d in ((68.2, 1), (70.6, -1)): cara(s, [g(v, z01(v)), f(v, z01(v)), f(v, 9.0), g(v, 9.0)], "super", (q * 7, v + d * 5, 8))
        cara(s, [g(SA, z01(SA)), g(SB, z01(SB)), g(SB, 8.05), g(SA, 8.13)], "super", (q * 20, 43, 7.8)); cara(s, [f(SA, 8.13), f(SB, 8.05), g(SB, 8.05), g(SA, 8.13)], "super_top", (q * 6, 43, 0)); cara(s, [f(SB, z01(SB)), g(SB, z01(SB)), g(SB, 8.05), f(SB, 8.05)], "super", (q * 6, 40, 7.8))
        # hueco de los botes: pared del fondo, mamparos de los extremos, techo y postes
        w = 4.6
        cara(s, [(q * w, H0, 4.0), (q * w, H1, 4.0), (q * w, H1, 6.5), (q * w, H0, 6.5)], "pocket", (0, 78, 5.5))
        for v, d in ((H0, -1), (H1, 1)): cara(s, [(q * w, v, 3.9), f(v, francobordo(v)), f(v, 6.75), (q * w, v, 6.75)], "super", (q * 6, v + d * 9, 5.5))
        cara(s, [f(H0, 6.32), f(78.5, 6.32), f(H1, 6.32), (q * w, H1, 6.32), (q * w, H0, 6.32)], "pocket", (q * 5, 78, 20))
        for v in (75.2, 79.2, 83.5): cil(s, g(v, 4.1, .2), g(v, 6.4, .2), .12, "super", 6)
        for a, b in ((75.2, 79.2), (79.2, 83.5)):
            for z in (4.65, 5.15): cil(s, g(a, z, .2), g(b, z, .2), .04, "rail", 3)
        # pasillo de popa: pared de la caseta metida y el mamparo del extremo del costado
        E = SF[q]; W = lambda v: lin([(97, 5.0), (99.8, 4.9), (SP, 3.85)], v); u = sorted({E, 105, 111, SP})
        cara(s, [(q * W(E), E, 4.0), f(E, francobordo(E)), f(E, z01(E)), (q * W(E), E, z01(E))], "super", (q * 6, E - 9, 5.5))
        for a, b in zip(u, u[1:]): cara(s, [(q * W(a), a, 3.95), (q * W(b), b, 3.95), (q * W(b), b, 6.75), (q * W(a), a, 6.75)], "super", (0, (a + b) / 2, 5), "caseta_s" if q > 0 else "caseta_p")
    R = CURVA; [cara(s, [(a[0], a[1], 4.0), (b[0], b[1], 4.0), (b[0], b[1], 6.75), (a[0], a[1], 6.75)], "super", (0, 117, 5)) for a, b in zip(R, R[1:])]     # frente curvo de popa de la caseta
    # cubierta 01, de una pieza en el atlas
    A = lambda q, v: q * (semimanga(v) if v <= SF[q] else lin([(97, 5.0), (99.8, 4.9), (SP, 3.85)], v)); ds = sorted(set(vs) | {105, 111, SP})
    for a, b in zip(ds, ds[1:]):
        x = [A(1, a) if a < SF[1] else A(1, a + .01), A(1, b), A(-1, b), A(-1, a) if a < SF[-1] else A(-1, a + .01)]
        cara(s, [(x[0], a, z01(a)), (x[1], b, z01(b)), (x[2], b, z01(b)), (x[3], a, z01(a))], "cub01", (0, a, -50), "cub01")
    cara(s, [(x, v, 6.75) for x, v in R], "cub01", (0, 118, -50), "cub01")
CURVA = [(3.85, SP), (3.55, 119.5), (2.65, 120.7), (1.4, 121.3), (0, SE), (-1.4, 121.3), (-2.65, 120.7), (-3.55, 119.5), (-3.85, SP)]

# ----------------------------------------------------------------------------- proa
def mk42(s, v):
    """Cañon Mk42 de 127/54, medido en seis fotos (torre de 4,4 x 3,8 m): aro de base, coraza de esquinas redondas con el techo abombado, frente
    partido por una ranura entre dos mejillas, caña a 7,1 m del eje y dos capuchas (la grande a babor, con su cupula; la chica en el eje)."""
    zd = francobordo(v); P = lambda x, d, z: (x, v + d, zd + z)
    revolucion(s, [(zd - .25, 2.05, 2.25), (zd + .14, 2.05, 2.25)], v - .16, "dark", 18); revolucion(s, [(zd + .1, 1.7, 1.95), (zd + .76, 1.7, 1.95)], v - .16, "super", 18, 2.6)
    coraza(s, [(zd + z, 1.9 * k, 1.85 * k) for z, k in ((.74, 1.0), (2.45, 1.0), (2.84, .94), (3.12, .79), (3.27, .52))], v + .22, .85, "gun")
    for q, h in ((1, 2.3), (-1, 2.15)):                                                                  # mejillas
        cil(s, P(q * 1.115, -1.575, .74), P(q * 1.115, -1.575, h), .785, "gun", 16); bola(s, P(q * 1.115, -1.575, h), .785, "gun", 16, 3)
    caja(s, P(0, -1.62, 1.85), (.36, .06, 1.02), "black"); caja(s, P(0, -1.85, 1.98), (.27, .4, .32), "dark")
    b = lambda d: P(0, d, 2.02 - (d + 2.4) * .072); cil(s, b(-2.1), b(-3.28), .21, "dark", 10); cil(s, b(-3.28), b(-7.1), .11, "barrel", 8)
    cil(s, P(1.28, -.56, 2.44), P(1.28, -.56, 3.62), .57, "gun", 14); bola(s, P(1.28, -.56, 3.6), .46, "gun", 12, 3)
    f = lambda d, z: [P(.88, -.8, z), P(1.52, -.8, z), P(1.52, d, z), P(.88, d, z)]                       # visor, con el frente inclinado arriba
    bloque(s, f(-1.53, 3.05), f(-1.53, 3.34), "gun", None); bloque(s, f(-1.53, 3.34), f(-1.2, 3.61), "gun", "gun"); caja(s, P(1.2, -1.54, 3.17), (.24, .03, .08), "black")
    bola(s, P(0, .54, 3.24), .37, "gun", 10, 3); caja(s, P(0, .2, 3.36), (.2, .04, .06), "black")
    for q in (-1, 1):                                                                                    # bisagras de las dos puertas laterales
        for z in (1.04, 1.77): caja(s, P(q * 1.91, .42, z), (.04, .13, .08), "black")
        caja(s, P(q * 1.9, .84, 1.9), (.04, .16, .05), "black")
    for k in range(6): cil(s, P(.5, -2.13, 1.05 + k * .34), P(.88, -2.38, 1.05 + k * .34), .03, "rail", 3)

def coraza(s, perfil, v, r, kind, m=5):
    """Cuerpo vertical de planta rectangular con esquinas en arco de radio r: perfil = [(z, semiancho, semilargo), ...]; el radio encoge con la planta."""
    A = [[(qx, qy, math.radians(a0 + 90 * k / (m - 1))) for k in range(m)] for qx, qy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270))]; A = sum(A, []); n = len(A); R = []
    for z, a, b in perfil:
        q = r * a / perfil[0][1]; R.append([(qx * (a - q) + q * math.cos(w), v + qy * (b - q) + q * math.sin(w), z) for qx, qy, w in A])
    s.ncyl += 1
    for P, Q in zip(R, R[1:]):
        for k in range(n): cara(s, [P[k], P[(k + 1) % n], Q[(k + 1) % n], Q[k]], kind, (0, v, (P[k][2] + Q[k][2]) / 2), f"rev{s.ncyl}_{k}")
    for k in range(1, n - 1): cara(s, [R[-1][0], R[-1][k], R[-1][k + 1]], kind, (0, v, R[-1][0][2] - 1))

def asroc(s, v):
    """Lanzador ASROC de ocho celdas sobre su base giratoria, apoyado en la cubierta, con la caja horizontal y mirando a proa."""
    zd = francobordo(v); P = lambda x, d, z: (x, v + d, zd + z)
    cil(s, P(0, 0, -.1), P(0, 0, .3), 1.65, "dark", 16)
    b = [(1.75, -1.25), (1.75, 1.1), (-1.75, 1.1), (-1.75, -1.25)]; t = [(1.75, -.75), (1.75, .75), (-1.75, .75), (-1.75, -.75)]     # caseta de giro, con el frente en rampa
    bloque(s, [P(x, d, .28) for x, d in b], [P(x, d, 1.25) for x, d in b], "asroc", None); bloque(s, [P(x, d, 1.25) for x, d in b], [P(x, d, 1.75) for x, d in t], "asroc", "asroc")
    for x in (-1.05, 1.05):
        caja(s, P(x, -1.27, .8), (.36, .04, .36), "black")
        for k in range(3): caja(s, P(x, -1.32, .58 + k * .22), (.34, .03, .035), "asroc")
    caja(s, P(0, -1.28, .85), (.34, .04, .34), "asroc")
    for q in (-1, 1):                                                                                   # brazos de los muñones
        a = [(q * 1.83, -.6, .55), (q * 1.83, .75, .55), (q * 1.83, .45, 2.75), (q * 1.83, -.05, 2.75)]; e = [(q * 2.02, y, z) for _, y, z in a]
        bloque(s, [P(*p) for p in a], [P(*p) for p in e], "tower2", "tower2"); cil(s, P(q * 1.8, .2, 2.45), P(q * 2.1, .2, 2.45), .24, "dark", 8)
    c, zc = .35, 2.93                                                                                    # caja: 5,4 x 3,6 x 1,95 m
    for q in (-1, 1):
        caja(s, P(q * .9, c, zc), (.87, 2.7, .97), "asroc")
        for d in (-1.35, 1.3): caja(s, P(q * 1.79, c + d, zc), (.03, 1.2, .82), "asroc")
        for d in (-1.7, .2, 1.8): caja(s, P(q * .9, c + d, zc + 1.0), (.7, .7, .04), "asroc")
    caja(s, P(0, c, zc), (.05, 2.69, .95), "black"); caja(s, P(0, c - 2.72, zc), (1.74, .03, .94), "black")
    for k in range(4):
        x = -1.33 + k * .87 + (.03 if k > 1 else -.03)
        for r in (-.48, .48): caja(s, P(x, c - 2.77, zc + r), (.39, .05, .43), "asroc"); cil(s, P(x + .12, c - 2.85, zc + r + .08), P(x + .12, c - 2.8, zc + r + .08), .09, "black", 6)

def revolucion(s, perfil, v, kind, seg=20, n=2.0, x=0.0):
    """Cuerpo vertical de planta eliptica (n = 2) o de rectangulo de esquinas redondas (n > 2): perfil = [(z, semieje x, semieje s), ...]."""
    e = lambda c: math.copysign(abs(c) ** (2 / n), c)
    R = [[(x + a * e(math.cos(2 * math.pi * (k + .5) / seg)), v + b * e(math.sin(2 * math.pi * (k + .5) / seg)), z) for k in range(seg)] for z, a, b in perfil]
    s.ncyl += 1
    for A, B in zip(R, R[1:]):
        for k in range(seg): cara(s, [A[k], A[(k + 1) % seg], B[(k + 1) % seg], B[k]], kind, (x, v, (A[k][2] + B[k][2]) / 2), f"rev{s.ncyl}_{k}")
    for k in range(1, seg - 1): cara(s, [R[-1][0], R[-1][k], R[-1][k + 1]], kind, (x, v, R[-1][0][2] - 1))

def proa(s):
    d = francobordo; w = lambda v, z=None: semimanga(v)
    for q in (1, -1):
        for v in (5.6, 14.5, 30.5):                                                                      # bitas dobles
            x = q * (w(v) - .75)
            for e in (-.4, .4): cil(s, (x, v + e, d(v) - .05), (x, v + e, d(v) + .5), .18, "dark", 5)
        cil(s, (q * 1.25, 9.4, d(9.4) - .1), (q * 1.25, 9.4, d(9.4) + .65), .55, "dark", 10); caja(s, (q * 1.25, 11.2, d(11.2) + .3), (.4, .8, .35), "dark")     # molinetes y sus motores
        for v in (2.6, 9.0, 24.5):                                                                         # guias de amarre en la regala
            caja(s, (q * (w(v) - .2), v, d(v) + .2), (.1, .3, .22), "dark")
        for v in (17.0, 28.8, 36.5): x = q * (w(v) - 1.3); cil(s, (x, v, d(v) - .05), (x, v, d(v) + .5), .13, "tower2", 5); cil(s, (x, v, d(v) + .5), (x, v, d(v) + .68), .3, "tower2", 8)    # respiraderos de seta
        caja(s, (q * 2.4, 30.0, d(30) + .35), (.5, .4, .4), "tower2")
        # ancla estibada en la amura: bloque de las uñas, ranura y caña, lobulo de la corona y boca del escoben, como en las fotos
        v, zc, f = 4.75, d(4.75) - .85, 1.0; nx = lambda vv, z: xcasco(vv, z); r = 24
        def P(dy, dz, o=0.0):
            a = math.radians(r); vv, z = v + dy * math.cos(a) - dz * math.sin(a), zc + dy * math.sin(a) + dz * math.cos(a); return (q * (nx(vv, z) + o), vv, z)
        caja(s, P(.1, .35, .12), (.24, .95, .52), "anchor", yaw=q * -22, pitch=r, inset=.12); caja(s, P(.15, .42, .36), (.05, .72, .05), "dark", yaw=q * -22, pitch=r)
        cil(s, P(-.3, -.62, -.2), P(-.3, -.62, .34), .68, "anchor", 14)
        cil(s, (q * (w(7.0) - .5), 7.0, d(7.0) + .05), (q * 1.25, 9.0, d(9) + .3), .1, "black", 4)          # cadena
        baranda(s, [(q * max(0.0, w(v) - .2), v, d(v)) for v in (.8, 3, 6, 10, 15, 20, 26, 32, 39.2)], 1.0)
    cil(s, (0, .7, d(0) - .05), (0, .5, d(0) + 5.0), .05, "antenna", 4); [cil(s, (q * .75, 2.9, d(3)), (0, .55, d(0) + 2.6), .035, "antenna", 3) for q in (-1, 1)]     # asta de proa
    caja(s, (0, 3.4, d(3.4) + .2), (.28, .28, .25), "dark"); caja(s, (0, 16.6, d(16.6) + .05), (.45, .45, .08), "dark"); mk42(s, 21.35); asroc(s, 34.3)
def xcasco(v, z):
    """Semimanga del casco en la posicion real (v, z) de la obra muerta, para apoyar piezas en el costado."""
    n = max(0.0, min(1.0, z / francobordo(v))); a, b = 0.0, L
    for _ in range(40):
        c = (a + b) / 2
        if punto(c, n)[1] < v: a = c
        else: b = c
    return punto((a + b) / 2, n)[0]

# ----------------------------------------------------------------------------- puente
Z2, ZR, ZW, ZT = 11.05, 9.3, 11.87, 14.15      # techo de la caseta de proa; cubierta 02 de la torre; canto del aleron; canto del antepecho del puente
def puente(s):
    """Frente plano con chaflanes hasta el castillo, galeria abierta con barandilla, alerones cerrados y, encima, la fila de ventanas
    y el antepecho alto; detras, la caseta del director Mk68 y la caseta 02 con las balsas y el radomo."""
    F, G = 39.35, 40.15; c = (0, 43, 9); zd = francobordo(F)                                            # frente y fin del chaflan
    P = [(4.2, F), (5.25, G), (5.25, 44.9)]; T = lambda z, e=0.0: [(x + (e if x > 0 else -e), v - (e if v < 44 else 0), z) for x, v in sim(P)]
    bloque(s, T(zd - .1), T(8.13), "super", None); bloque(s, T(8.13), T(10.3), ["super", "sombra", "super", "sombra", "super", "super"], None); bloque(s, T(10.3), T(ZW), "super", None); bloque(s, T(ZW), T(12.72), ["ventanas", "ventanas", "super", "ventanas", "ventanas", "ventanas"], None)
    bloque(s, T(12.72), T(12.86, .16), "super", None); bloque(s, T(12.86, .16), T(13.1, .16), "super", "super_top"); antepecho = [(x, v) for x, v, _ in T(0, .16)]
    A = antepecho[2:] + antepecho[:2] if False else [antepecho[2], antepecho[1], antepecho[0], antepecho[5], antepecho[4], antepecho[3]]
    for a, b in zip(A, A[1:]):                                                                            # antepecho alto del puente descubierto: cara de fuera, de dentro y canto
        i = lambda p: (p[0] * .965, p[1] + (.18 if p[1] < 44 else 0)); cara(s, [(*a, 13.1), (*b, 13.1), (*b, ZT), (*a, ZT)], "super", (0, 43, 13.5)); cara(s, [(*i(a), 13.1), (*i(b), 13.1), (*i(b), ZT), (*i(a), ZT)], "super", ((a[0] + b[0]) * 5, (a[1] + b[1]) / 2 * 10 - 9 * 43, 13.5)); cara(s, [(*a, ZT), (*b, ZT), (*i(b), ZT), (*i(a), ZT)], "super_top", (0, 43, 0))
    for q in (1, -1):
        m = lambda x, v, z: (q * x, v, z); W = 6.45
        # frente del costado alto, a los lados del frente plano, con la pantalla de la galeria y su montante inclinado
        cara(s, [m(4.2, F, zd), m(4.2, F, 8.13), m(semimanga(SA), SA, 8.13), m(semimanga(SA), SA, francobordo(SA))], "super", (0, 60, 7)); cara(s, [m(4.75, 39.6, 8.13), m(5.8, 39.85, 8.13), m(5.6, 39.82, 9.4), m(4.75, 39.6, 9.4)], "super", (0, 60, 9)); cara(s, [m(4.75, 39.67, 8.13), m(5.8, 39.92, 8.13), m(5.6, 39.89, 9.4), m(4.75, 39.67, 9.4)], "super", (0, 0, 9))
        cara(s, [m(4.15, F + .05, 7.66), m(semimanga(SA) - .05, SA, 7.66), m(5.2, 40.3, 7.66)], "cub01", m(5, 40, 0))
        cil(s, m(6.05, SA + .1, 8.1), m(5.85, SA + .25, 10.3), .08, "super", 5); caja(s, m(5.35, 39.72, 6.35), (.36, .06, .85), "door", yaw=q * 18)
        # aleron: caja cerrada por fuera, abierta por arriba, con el suelo a 10,25 m
        f = [m(5.2, G - .1, 10.25), m(6.05, G + .1, 10.25), m(W + .1, 46.6, 10.25), m(5.2, 46.6, 10.25)]; t = [(p[0], p[1], ZW) for p in f]; e = m(5.9, 43, 11)
        for i in (0, 1, 2): cara(s, [f[i], f[i + 1], t[i + 1], t[i]], "super", e)
        cara(s, f, "super", m(5.9, 43, 12)); g = [m(5.2, G + .05, 0), m(5.9, G + .25, 0), m(W - .05, 46.45, 0), m(5.2, 46.45, 0)]
        for i in (0, 1, 2): p, r = g[i], g[i + 1]; cara(s, [(p[0], p[1], 10.6), (r[0], r[1], 10.6), (r[0], r[1], ZW), (p[0], p[1], ZW)], "super", ((p[0] + r[0]) / 2 * (4 if i == 1 else 1), (p[1] + r[1]) / 2 + (0 if i == 1 else -5 if i == 0 else 5), 11)); cara(s, [t[i], t[i + 1], (r[0], r[1], ZW), (p[0], p[1], ZW)], "super_top", m(5.9, 43, 0))
        cara(s, [(p[0], p[1], 10.6) for p in g], "deck01", m(5.9, 43, 0)); caja(s, m(5.65, G + .0, 11.55), (.42, .2, .24), "super")
        cil(s, m(6.1, 41.9, 11.1), m(6.28, 41.92, 11.1), .52, "dish", 14); cil(s, m(6.1, 41.9, 11.1), m(6.31, 41.92, 11.1), .36, "badge", 12)      # escudo del barco
        for v in (42.2, 44.5): cil(s, m(semimanga(v) - .05, v, 7.45), m(semimanga(v) + .07, v, 7.45), .3, "super", 10)                                      # tapas redondas
        baranda(s, [m(6.0, 40.2, 8.05), m(6.42, SB - .1, 8.0)], 1.0, 1.9); escala(s, m(5.75, 45.6, 7.6), m(5.75, 43.7, 10.25), .6)
        caja(s, m(5.28, 42.4, 8.75), (.05, .42, .95), "door"); caja(s, m(5.28, 44.55, 12.3), (.05, .3, .5), "door")
        # techo del puente, por detras del antepecho
        baranda(s, [m(5.1, 45.1, 12.85), m(5.1, 46.2, 12.85)], 1.0)
        caja(s, m(3.6, 41.0, 13.55), (.35, .3, .45), "tower2")
    caja(s, (2.55, F - .03, 6.15), (.48, .05, .95), "door"); caja(s, (1.1, F - .04, 6.9), (.45, .05, .6), "tower2"); caja(s, (1.35, F - .3, 13.35), (.38, .2, .26), "tower2")     # puerta, registro y caja del frente
    for x in (-3.27, -2.33, -1.4, -.47, .47, 1.4, 2.33, 3.27): caja(s, (x, F - .06, 12.3), (.04, .06, .5), "super")                      # montantes entre ventanas
    cil(s, (-.4, F + .3, ZT), (-.4, F + .3, ZT + .4), .05, "mast", 4); [cil(s, (-.4, F + .3 + .42 * math.cos(a), ZT + .8 + .42 * math.sin(a)), (-.4, F + .3 + .42 * math.cos(b), ZT + .8 + .42 * math.sin(b)), .05, "mast", 3) for a, b in ((2 * math.pi * k / 8, 2 * math.pi * (k + 1) / 8) for k in range(8))]    # antena de cuadro
    # palo del puente, radar de navegacion y proyectores
    cil(s, (0, 41.4, 13.0), (0, 41.4, 19.1), .09, "tower2", 6); cil(s, (0, 43.4, 13.0), (0, 41.5, 16.4), .08, "tower2", 5); caja(s, (0, 41.4, 17.0), (.75, .06, .06), "tower2"); caja(s, (0, 41.4, 19.1), (.22, .22, .13), "dark"); caja(s, (0, 41.4, 16.4), (.4, .3, .05), "tower2")
    cil(s, (-2.6, 42.3, 13.0), (-2.6, 42.3, 15.9), .15, "tower2", 8); cil(s, (-2.6, 42.3, 15.2), (-2.6, 42.3, 15.32), .55, "tower2", 10); caja(s, (-2.6, 42.3, 16.2), (.28, .28, .34), "tower2"); caja(s, (-2.6, 42.3, 16.65), (1.25, .13, .1), "dish", yaw=20)
    for x, v in ((-3.4, 40.6), (2.9, 41.6)): cil(s, (x, v, 13.0), (x, v, 14.3), .1, "tower2", 6); cil(s, (x, v - .35, 14.5), (x, v + .4, 14.6), .36, "tower2", 10); cil(s, (x, v - .4, 14.49), (x, v - .35, 14.5), .3, "dark", 10)
    prisma(s, -4.6, 4.6, 44.8, 46.4, Z2 - .1, 12.85, "super")
    # caseta del director, con los costados en talud, y el Mk68
    b = sim([(1.6, 45.2), (2.9, 46.3), (2.9, 49.6), (2.2, 50.4)]); t = sim([(1.5, 45.4), (2.6, 46.4), (2.6, 49.0), (2.0, 49.7)])
    planta_t = lambda P, z: [(x, v, z) for x, v in P]; bloque(s, planta_t(b, Z2 - .05), planta_t(t, 13.65), "super", "super_top"); prisma(s, -3.4, 3.4, 49.2, 51.2, Z2 - .05, 13.0, "super")
    for q in (-1, 1): caja(s, (q * 2.8, 48.0, 12.15), (.1, .42, .9), "door"); escala(s, (q * 3.4, 46.9, Z2), (q * 2.75, 46.9, 13.6), .6, 1)
    baranda(s, [(x, v, 13.65) for x, v in ((-1.4, 45.55), (-2.45, 46.45), (-2.45, 48.9), (-1.9, 49.55), (1.9, 49.55), (2.45, 48.9), (2.45, 46.45), (1.4, 45.55), (-1.4, 45.55))], .95, 1.6); mk68(s, 47.0)
    # caseta 02 (hasta 57,3 m) y su techo; detras, la 02 de la torre
    planta(s, sim([(5.25, 44.7), (5.85, 45.95), (5.85, 57.3)]), 7.0, Z2, "super", "deck01", ["super"] * 5 + ["super"])
    for q in (1, -1):
        m = lambda x, v, z: (q * x, v, z); x = 5.85
        for v in (47.4, 53.9, 55.4, 56.7): balsa(s, m(6.15, v, 11.5), q)
        baranda(s, [m(5.7, 46.2, Z2), m(5.7, 48.6, Z2), m(5.7, 53.0, Z2), m(5.7, 57.1, Z2)], 1.0); baranda(s, [m(5.7, 57.1, Z2), m(2.0, 57.1, Z2)], 1.0)
        for v in (48.3, 57.0 - .5): caja(s, m(x + .03, v, z01(v) + 1.0), (.05, .42, .95), "door")
        for v, z, a, h in ((50.2, 9.0, .4, .3), (52.0, 8.7, .25, .25), (53.4, 9.4, .3, .22), (54.6, 8.6, .22, .3)): caja(s, m(x + .06, v, z), (.08, a, h), "tower2")
        cil(s, m(x + .12, 46.9, 7.5), m(x + .12, 46.9, 10.9), .1, "super", 6); cil(s, m(x + .12, 51.2, 7.4), m(x + .12, 51.2, 10.0), .13, "super", 6); caja(s, m(x + .3, 50.6, 10.5), (.32, .5, .45), "super")
        cil(s, m(semimanga(56.2) + .02, 56.2, .6), m(semimanga(56.2) + .02, 56.2, 7.2), .1, "super", 6)                                                          # tubo vertical del costado
        cil(s, m(x + .35, 49.6, 7.6), m(x + .35, 49.0, 7.6), .22, "tower2", 8); cil(s, m(4.6, 54.0, Z2), m(4.7, 54.2, 17.8), .05, "antenna", 3)
    cil(s, (.3, 54.9, Z2 - .05), (.3, 54.9, 13.2), .16, "tower2", 8); revolucion(s, [(13.15, .35, .35), (13.4, .58, .58), (13.95, .7, .7), (14.4, .6, .6), (14.65, .32, .32)], 54.9, "dish", 10, 2.0, .3)   # radomo de comunicaciones
    for x, v, a, b_, h in ((-3.4, 52.6, .7, .5, .55), (3.2, 53.2, .5, .7, .5), (-1.4, 56.3, .9, .4, .4), (2.4, 56.2, .5, .5, .7)): caja(s, (x, v, Z2 + h), (a, b_, h), "tower2")

def balsa(s, c, q):
    """Balsa salvavidas en su soporte de tubos, volada sobre el borde de la caseta."""
    cil(s, (c[0], c[1] - .62, c[2]), (c[0], c[1] + .62, c[2]), .34, "raft", 8)
    for e in (-.42, .42): cil(s, (c[0] - q * .5, c[1] + e, c[2] - .75), (c[0] + q * .35, c[1] + e, c[2] - .28), .05, "rail", 3)

def mk68(s, v):
    """Director Mk68 del cañon: pedestal, cuerpo de cajon con las dos orejas y el plato del SPG-53 encima, sobre su bastidor."""
    z = 13.65; cil(s, (0, v + .1, z), (0, v + .1, z + .55), 1.15, "tower2", 14)
    a = [(.7, v - 1.2), (1.15, v - .7), (1.15, v + 1.0), (.8, v + 1.35)]; b = [(.6, v - .95), (1.05, v - .55), (1.05, v + .9), (.7, v + 1.2)]
    bloque(s, [(x, y, z + .5) for x, y in sim([(p[0] * .82, p[1]) for p in a])], [(x, y, z + 1.1) for x, y in sim(a)], "tower2", None); bloque(s, [(x, y, z + 1.1) for x, y in sim(a)], [(x, y, z + 2.1) for x, y in sim(a)], "tower2", None); bloque(s, [(x, y, z + 2.1) for x, y in sim(a)], [(x, y, z + 2.45) for x, y in sim(b)], "tower2", "tower2")
    for q in (-1, 1): cil(s, (q * 1.1, v - .2, z + 1.65), (q * 1.55, v - .2, z + 1.65), .3, "tower2", 8); caja(s, (q * 1.2, v + .7, z + 1.5), (.1, .3, .4), "tower2"); cil(s, (q * .55, v + .5, z + 2.4), (q * .25, v - .05, z + 3.5), .07, "tower2", 4); cil(s, (q * .55, v - .5, z + 2.4), (q * .25, v - .2, z + 3.4), .06, "tower2", 4)
    caja(s, (0, v + .25, z + 3.7), (.34, .5, .26), "tower2"); disco(s, (0, v - .55, z + 3.75), .85, (0, -1, .1), "dish", .4, 14); cil(s, (0, v - .45, z + 3.75), (0, v - 1.0, z + 3.8), .05, "dark", 4)

# ----------------------------------------------------------------------------- torre y palo
VT = 65.4                                       # eje de la torre
def cub02(s):
    """Cubierta 02 de la torre: caseta estrecha con pasillo a las dos bandas y el vuelo de la cubierta hasta el costado."""
    planta(s, sim([(5.35, 57.2), (5.35, 71.6)]), 6.85, ZR - .06, "super")
    P = [(0, 57.3), (5.35, 57.3), (5.35, 61.8), (7.02, 68.2), (7.05, 71.9), (0, 71.9)]
    for q in (1, -1):
        m = lambda x, v, z: (q * x, v, z)
        cara(s, [m(x, v, ZR) for x, v in P], "deck01", (0, 65, 0), "cub02_s" if q > 0 else "cub02_p")
        for a, b in zip(P[2:], P[3:]): cara(s, [m(*a, ZR - .3), m(*b, ZR - .3), m(*b, ZR), m(*a, ZR)], "super", m(3, 66, 9))
        cara(s, [m(x, v, ZR - .3) for x, v in P[2:5] + [(5.35, 71.9)]], "pocket", m(6, 68, 20)); caja(s, m(5.38, 63.6, 8.05), (.05, .42, .9), "door"); caja(s, m(5.38, 62.2, 8.2), (.05, .3, .5), "black"); caja(s, m(5.38, 66.3, 8.3), (.06, .5, .5), "tower2")
        escala(s, m(5.45, 60.9, 7.2), m(5.45, 60.9, ZR), .5, 1); baranda(s, [m(5.25, 57.6, ZR), m(5.25, 61.8, ZR), m(6.6, 67.2, ZR)], 1.0)
        baranda(s, [m(semimanga(v) - .15, v, z01(v)) for v in (46.2, 51, 57, 62, 68.0)], 1.0)
        escala(s, m(4.6, 74.6, 6.8), m(4.6, 72.0, ZR), .6)
        meroka(s, q * 5.25, 69.95, q)
        caja(s, m(3.6, 58.6, ZR + .7), (.9, .6, .7), "tower2"); caja(s, m(2.2, 60.4, ZR + .45), (.5, .7, .45), "tower2"); cil(s, m(3.9, 60.9, ZR), m(3.9, 60.9, ZR + 1.0), .28, "tower2", 8)
    cara(s, [(5.35, 71.6, 6.85), (-5.35, 71.6, 6.85), (-5.35, 71.6, ZR - .06), (5.35, 71.6, ZR - .06)], "super", (0, 60, 8))

def meroka(s, x, v, q):
    """Montaje Meroka de 20 mm: plataforma redonda con barandilla, pedestal, torre redondeada con la faja oscura de la boca, los tubos,
    y encima el plato del radar y la mira. Estibado hacia popa, algo abierto hacia fuera."""
    z = ZR; g = math.radians(18) * q; ca, sa = math.cos(g), math.sin(g); P = lambda a, b, h: (x + a * ca + b * sa, v - a * sa + b * ca, z + h)      # b: hacia la boca (popa)
    A = anillo((x, v), 1.95, 1.95, 12); planta(s, A, z + .42, z + .58, "tower2", "deck01"); cil(s, (x, v, z - .02), (x, v, z + .45), 1.35, "super", 10); baranda(s, [(a, b, z + .58) for a, b in A + A[:1]], .95, 3.0)
    cil(s, (x, v, z + .55), (x, v, z + 1.8), 1.08, "gun", 14)
    pf = [(-1.15, 1.78), (-1.3, 2.1), (-1.22, 2.65), (-.9, 3.05), (-.4, 3.2), (.45, 3.2), (.95, 3.02), (1.25, 2.6), (1.3, 2.1), (1.1, 1.78)]          # perfil (b, h)
    for e in (-1, 1):
        for (a0, k0), (a1, k1) in (((.3, 1.0), (1.05, 1.0)), ((1.05, 1.0), (1.25, .84))):                    # cuerpo y canto rebajado de fuera
            F = lambda a, k, b, h: P(e * a, b * k, 2.45 + (h - 2.45) * k)
            for (b0, h0), (b1, h1) in zip(pf, pf[1:] + pf[:1]): cara(s, [F(a0, k0, b0, h0), F(a1, k1, b0, h0), F(a1, k1, b1, h1), F(a0, k0, b1, h1)], "gun", P(e * .6, 0, 2.45))
        cara(s, [P(e * 1.25, b * .84, 2.45 + (h - 2.45) * .84) for b, h in pf], "gun", P(0, 0, 2.45)); cara(s, [P(e * .3, b, h) for b, h in pf], "black", P(e * .6, 0, 2.45))
    for (b0, h0), (b1, h1) in zip(pf, pf[1:]): cara(s, [P(q_, b * .93, 2.45 + (h - 2.45) * .93) for q_, b, h in ((-.3, b0, h0), (.3, b0, h0), (.3, b1, h1), (-.3, b1, h1))], "black", P(0, 0, 2.45))
    cil(s, P(0, 1.0, 2.25), P(0, 2.95, 2.4), .19, "barrel", 8); cil(s, P(0, 1.1, 2.26), P(0, 1.5, 2.29), .26, "dark", 8)
    cil(s, P(-.2, -.1, 3.1), P(-.2, -.1, 3.75), .16, "tower2", 6); disco(s, P(-.2, .35, 3.95), .42, (sa * .97, ca * .97, .22), "dish", .22, 10); caja(s, P(-.2, 0, 3.9), (.2, .3, .16), "tower2", yaw=-math.degrees(g)); cil(s, P(.45, -.35, 3.1), P(.45, -.35, 3.4), .1, "tower2", 5); caja(s, P(.45, -.25, 3.6), (.24, .3, .22), "gun", yaw=-math.degrees(g))

TR = [(ZR - .05, 2.92, 3.36), (11.5, 2.75, 3.24), (14.2, 2.55, 3.04), (17.1, 2.4, 2.92)]       # tronco: (z, semieje x, semieje s)
def mack(s):
    """Torre unica: tronco ancho que se afina hacia arriba con su contrafuerte a popa, pasillo, bloque alto de doce caras, remate negro
    con las dos salidas de humos abiertas hacia las bandas, celosia, plataforma del SPS-52, mastelero y vergas."""
    revolucion(s, TR, VT, "tower", 20, 2.15); r = lambda z: tuple(lin([(t[0], t[i]) for t in TR], z) for i in (1, 2))
    C = [(17.12, 68.5, .8), (14.2, 68.55, 1.0), (12.8, 68.7, 1.15), (11.6, 69.0, 1.3), (10.4, 69.45, 1.5), (ZR - .02, 70.05, 1.75)]      # contrafuerte de popa: (z, s, media anchura); recto arriba y abierto en curva hacia la base
    for (z0, v0, w0), (z1, v1, w1) in zip(C, C[1:]):
        cara(s, [(-w0, v0, z0), (w0, v0, z0), (w1, v1, z1), (-w1, v1, z1)], "tower", (0, 65, z1), "contrafuerte")
        for q in (1, -1): cara(s, [(q * w0, v0, z0), (q * (w0 + .55), 67.6, z0), (q * (w1 + .55), 67.6, z1), (q * w1, v1, z1)], "tower", (0, 66, z1), f"contrafuerte{q}")
    for q in (1, -1):
        m = lambda x, v, z: (q * x, v, z)
        for v in (62.95, 63.5, 64.05): caja(s, m(r(12)[0] * (.62 if v < 63.2 else .8 if v < 63.8 else .92) + .03, v, 12.1), (.12, .17, .75), "black", yaw=q * (38 if v < 63.2 else 27 if v < 63.8 else 17))   # rejillas altas de proa
        caja(s, m(r(10.3)[0] - .02, 65.9, 10.25), (.1, .42, .92), "door"); caja(s, m(r(10.4)[0] * .9, 63.9, 10.6), (.12, .28, .3), "black", yaw=q * 20)
        for z in (11.45, 15.6): caja(s, m(r(z)[0] + .1, 66.8, z), (.12, .14, .12), "tower2")
        cil(s, m(r(10)[0] * .72 + .1, 67.75, 9.6), m(r(16)[0] * .72 + .1, 67.5, 17.1), .07, "tower2", 4)      # bajante
    escala(s, (-1.15, VT - 3.3, ZR), (-1.0, VT - 2.95, 17.2), .5)
    caja(s, (.4, 61.4, 15.05), (.85, .75, .06), "tower2"); cil(s, (.4, 62.2, 14.2), (.4, 61.2, 15.0), .07, "tower2", 4); cil(s, (.4, 61.3, 15.1), (.4, 61.3, 15.5), .1, "tower2", 5); cil(s, (.4, 61.05, 15.75), (.4, 61.55, 15.75), .26, "dark", 8)    # repisa del proyector de señales
    baranda(s, [(1.2, 62.1, 15.1), (1.2, 60.7, 15.1), (-.4, 60.7, 15.1), (-.4, 62.1, 15.1)], .9)
    # pasillo y bloque alto
    A = anillo((0, 65.2), 4.1, 3.98, 12); planta(s, A, 17.15, 17.35, "tower2", "deck01"); cara(s, [(x, v, 17.15) for x, v in A], "tower2", (0, 65, 30)); baranda(s, [(x * .985, 65.2 + (v - 65.2) * .985, 17.35) for x, v in A + A[:1]], .9, 3.0)
    for k in range(8): a = 2 * math.pi * (k + .5) / 8; cil(s, (2.4 * math.cos(a), VT + 2.8 * math.sin(a), 16.1), (3.8 * math.cos(a), 65.2 + 3.7 * math.sin(a), 17.17), .06, "tower2", 4)
    B = anillo((0, 65.35), 3.62, 3.55, 12); planta(s, B, 17.3, 20.45, "tower2", "black")
    for q in (1, -1):
        m = lambda x, v, z: (q * x, v, z)
        for x, v, y in ((3.38, 63.7, 28), (3.38, 67.0, -28), (2.1, 62.0, 62), (2.1, 68.75, -62)): caja(s, m(x * 1.02, v, 18.95), (.1, .16, 1.05), "tower2", yaw=q * y); caja(s, m(x * .99, v, 17.8), (.2, .16, .14), "tower2", yaw=q * y)         # antenas verticales
        caja(s, m(3.68, 65.6, 18.6), (.22, .42, .36), "tower2"); caja(s, m(3.62, 64.4, 18.4), (.06, .32, .8), "door"); caja(s, m(3.9, 65.6, 18.95), (.16, .5, .06), "tower2")
        # salidas de humos: dos bocas negras en cuña, abiertas hacia las bandas
        b = [m(.35, 62.35, 20.45), m(3.05, 62.55, 20.45), m(3.35, 66.9, 20.45), m(.35, 67.7, 20.45)]; t = [m(2.0, 63.2, 22.25), m(4.35, 63.5, 22.2), m(4.35, 66.5, 22.2), m(2.0, 66.7, 22.25)]
        bloque(s, b, t, "black", None); i = m(3.0, 65, 21.8); o = [tuple(p[k] + (i[k] - p[k]) * (.12 if k < 2 else 0) for k in range(3)) for p in t]; f = [(p[0] - q * .35, p[1], 21.5) for p in o]
        for k in range(4): j = (k + 1) % 4; cara(s, [t[k], t[j], o[j], o[k]], "black", (q * 3.0, 65, 0)); cara(s, [o[k], o[j], f[j], f[k]], "hollin", tuple(3 * (o[k][n] + o[j][n]) - 5 * i[n] for n in range(3)))
        cara(s, f, "hollin", (q * 3.0, 65, 0))
        cil(s, m(.9, 66.8, 20.4), m(.95, 67.1, 25.1), .14, "black", 5); cil(s, m(1.25, 69.0, 19.9), m(.95, 68.8, 25.1), .15, "black", 5)                     # patas de la celosia
        for z0, z1 in ((20.6, 22.0), (22.0, 23.5), (23.5, 25.0)): cil(s, m(.92, 66.95, z0), m(1.05, 68.85, z1), .06, "black", 3); cil(s, m(1.1, 68.9, z0), m(.93, 67.0, z1), .06, "black", 3)
        for z in (21.9, 23.45): cil(s, m(.95, 67.0, z), m(1.0, 71.0 if z > 23 else 70.0, z), .06, "black", 4)
        cil(s, m(1.15, 69.0, 19.8), m(1.4, 72.4, 25.1), .1, "black", 4); cil(s, m(1.0, 68.85, 23.0), m(1.3, 70.6, 25.1), .06, "black", 3); cil(s, m(.95, 67.0, 23.2), m(1.3, 64.2, 25.1), .08, "black", 4); cil(s, m(1.0, 71.0, 23.45), m(1.0, 68.8, 21.9), .05, "black", 3)
        cil(s, m(3.0, 67.3, 20.75), m(5.7, 67.5, 20.65), .12, "black", 5)                                      # vergas cortas de popa
        cil(s, m(1.3, 62.6, 22.0), m(1.3, 59.95, 21.95), .1, "black", 4); cil(s, m(1.3, 62.3, 20.5), m(1.3, 60.1, 21.9), .08, "black", 4); cil(s, m(1.3, 60.1, 21.9), m(3.6, 62.9, 21.2), .06, "black", 3)
        cil(s, m(6.35, 59.9, 21.95), m(6.35, 59.9, 21.3), .1, "black", 5)
        for x, h in ((2.0, 1.0), (4.4, 1.5)): cil(s, m(x, 59.9, 21.9), m(x, 59.9, 21.95 + h), .05, "black", 3)
        cil(s, m(5.9, 59.9, 21.9), m(4.9, 57.2, 11.0), .025, "black", 3); cil(s, m(3.0, 59.9, 21.9), m(3.4, 57.2, 11.0), .025, "black", 3)                         # drizas
    for a, z in ((-1, 21.4), (1, 22.7)): cil(s, (-.95, 67.0, z), (.95, 67.05, z + 1.3), .06, "black", 3); cil(s, (1.05, 68.85, z), (-1.05, 68.85, z + 1.3), .06, "black", 3)
    cil(s, (-6.4, 59.9, 21.95), (6.4, 59.9, 21.95), .13, "black", 6); prisma(s, -1.4, 1.4, 60.0, 62.8, 21.95, 22.03, "black", bottom=True)
    # radar de superficie: rejilla curva clara sobre su pedestal, a proa del remate
    prisma(s, -1.3, 1.3, 62.3, 64.3, 22.2, 22.3, "black", bottom=True); baranda(s, [(x, v, 22.3) for x, v in ((1.2, 64.2), (1.2, 62.4), (-1.2, 62.4), (-1.2, 64.2))], .8, 1.4); cil(s, (0, 63.3, 20.4), (0, 63.3, 23.5), .16, "black", 6)
    for k, g in enumerate((26, 9, -9, -26)): caja(s, ((k - 1.5) * .66, 63.0 + .16 * (abs(k - 1.5) - .5), 24.1), (.34, .05, .5), "rejilla", yaw=g, pitch=-12)
    cil(s, (0, 63.3, 23.6), (0, 62.5, 23.7), .05, "black", 3); caja(s, (0, 62.4, 23.75), (.16, .1, .12), "dark")
    # plataforma del radar principal
    z = 25.25; prisma(s, -1.6, 1.6, 63.7, 72.6, z - .16, z, "black", bottom=True); baranda(s, [(x, v, z) for x, v in ((1.5, 72.4), (1.5, 68), (1.5, 63.8), (-1.5, 63.8), (-1.5, 68), (-1.5, 72.4), (1.5, 72.4))], .95, 1.9)
    for f in s.faces:
        if f["kind"] == "rail" and f["pts"][0][2] > 21 * K: f["kind"] = "black"
    caja(s, (.9, 70.2, z + .7), (.3, .3, .7), "black"); cil(s, (-1.1, 64.6, z), (-1.1, 64.6, z + 1.2), .05, "black", 4); caja(s, (-1.1, 64.6, z + 1.4), (.24, .24, .24), "tower2")
    # SPS-52: antena plana grande, inclinada hacia atras, con sus aletas de los cantos
    cil(s, (0, 67.8, z), (0, 67.8, 27.0), .55, "black", 10); cil(s, (0, 67.8, 27.0), (0, 67.85, 28.6), .34, "black", 8); caja(s, (0, 67.8, 27.1), (.8, .7, .2), "black")
    caja(s, (0, 67.75, 29.35), (2.45, .3, 1.72), "rad3d", pitch=-18); caja(s, (0, 67.42, 29.46), (2.37, .06, 1.64), "rad3d", pitch=-18)
    for q in (-1, 1): caja(s, (q * 2.47, 67.6, 29.4), (.06, .6, 1.77), "black", pitch=-18)
    for x in (-1.8, -.6, .6, 1.8): caja(s, (x, 68.15, 29.22), (.06, .14, 1.64), "black", pitch=-18)
    cil(s, (0, 67.3, 27.4), (0, 65.6, 27.9), .08, "black", 4); caja(s, (0, 65.5, 28.0), (.5, .16, .16), "black")
    # mastelero, crucetas y antenas de guerra electronica
    cil(s, (0, 71.0, 22.6), (0, 71.0, 34.6), .13, "black", 6); cil(s, (0, 72.4, z), (0, 71.05, 28.4), .08, "black", 4); [cil(s, (q * 1.3, 71.0, z), (0, 71.0, 28.2), .06, "black", 3) for q in (-1, 1)]
    cil(s, (-1.0, 71.0, 32.4), (1.0, 71.0, 32.4), .07, "black", 4); cil(s, (0, 70.2, 32.4), (0, 71.8, 32.4), .06, "black", 4); [cil(s, (q * .8, 71.0, 32.4), (q * .8, 71.0, 33.0), .05, "black", 3) for q in (-1, 1)]
    caja(s, (0, 71.1, 33.4), (.2, .2, .25), "black"); cil(s, (0, 71.0, 34.4), (0, 71.5, 34.9), .07, "black", 4); caja(s, (0, 71.55, 35.2), (.42, .42, .24), "black"); cil(s, (0, 70.8, 34.4), (0, 70.75, 38.1), .05, "black", 4); [caja(s, (0, 70.76, h), (.22, .03, .03), "black") for h in (36.6, 37.5)]

# ----------------------------------------------------------------------------- popa
V3, Z3 = (82.4, 98.2), 9.5                    # caseta de popa y su techo
def caseta_popa(s):
    """Cubierta abierta con la grua (babor) y el bote (estribor), caseta de popa con el palo de celosia, los Harpoon y el SPG-51, y el
    lanzador Mk22 en el techo de la caseta metida."""
    P = sim([(2.6, 82.3), (4.3, 82.9), (5.25, 84.6), (5.45, 86.5), (5.45, 97.6), (4.9, 98.2)]); planta(s, P, 6.65, Z3, "super", "deck01")
    grua(s); bote(s)
    for q in (1, -1):
        m = lambda x, v, z: (q * x, v, z)
        baranda(s, [m(semimanga(v) - .15, v, 6.75) for v in (71.0, 80.0)], 1.0) if q > 0 else baranda(s, [m(semimanga(71.0) - .15, 71.0, 6.95), m(semimanga(73) - .15, 73.0, 6.85)], 1.0)
        baranda(s, [m(semimanga(v) - .15, v, 6.75) for v in (82.0, 88, 94, SF[q] - .1)], 1.0); baranda(s, [m(5.3, 86.6, Z3), m(5.3, 88.4, Z3)], 1.0); baranda(s, [m(5.3, 90.5, Z3), m(5.3, 97.6, Z3), m(4.7, 98.05, Z3), m(1.0, 98.05, Z3)], 1.0)
        for v in (86.6, 93.4, 95.0, 96.6): balsa(s, m(5.8, v, 9.95), q)
        for v in (87.4, 91.9, 96.0): caja(s, m(5.48, v, 7.75), (.05, .42, .95), "door")
        for v, z, a, h in ((85.3, 8.0, .3, .35), (89.4, 8.7, .4, .22), (90.5, 7.9, .25, .3), (94.2, 8.2, .3, .25)): caja(s, m(5.42 if v < 86 else 5.5, v, z), (.1, a, h), "tower2")
        for v, x in ((84.6, 4.35), (92.2, 4.4)): seta(s, m(x, v, Z3), q)                                       # ventiladores de caja con el lomo redondo
        cil(s, m(3.2, 82.9, Z3), m(3.2, 83.7, Z3 + .0), .05, "rail", 3); cil(s, m(3.0, 95.4, Z3 + .55), m(4.2, 95.4, Z3 + .55), .45, "tower2", 10); cil(s, m(2.0, 93.6, Z3), m(2.1, 93.8, 18.0), .05, "antenna", 3)
        caja(s, m(2.4, 97.4, Z3 + .4), (.5, .35, .4), "tower2")
    escala(s, (2.9, 100.6, 6.75), (2.9, 98.25, Z3), .7); caja(s, (-1.6, 98.23, 7.75), (.42, .05, .95), "door")
    # palo de celosia con el radar de los Meroka
    v = 83.7; pt = lambda f, a, b: (a * (1.15 - .55 * f), v + b * (1.05 - .45 * f), Z3 + 4.75 * f)
    for a in (-1, 1):
        for b in (-1, 1): cil(s, pt(0, a, b), pt(1, a, b), .1, "tower2", 5)
    for f0, f1 in ((0, .5), (.5, 1)):
        for a, b in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))): cil(s, pt(f0, *a), pt(f1, *b), .05, "tower2", 3); cil(s, pt(f1, *a), pt(f1, *b), .05, "tower2", 3)
    h = Z3 + 4.75; prisma(s, -1.35, 1.35, v - 1.4, v + 1.4, h, h + .14, "tower2", bottom=True); baranda(s, [(x, y, h + .14) for x, y in ((1.3, v + 1.35), (1.3, v - 1.35), (-1.3, v - 1.35), (-1.3, v + 1.35), (1.3, v + 1.35))], .95, 1.4)
    cil(s, (0, v + .4, h), (0, v + .4, h + 1.5), .3, "tower2", 8); caja(s, (0, v + .4, h + 1.6), (.34, .5, .3), "tower2"); cil(s, (0, v + .4, h + 1.8), (0, v + .4, h + 2.2), .12, "tower2", 5)
    for k, g in enumerate((20, 0, -20)): caja(s, ((k - 1) * .68, v + .1 + .1 * abs(k - 1), h + 2.5), (.36, .07, .3), "dish", yaw=g, pitch=-10)
    cil(s, (0, v - .1, h + 2.2), (0, v - .75, h + 2.15), .06, "tower2", 4); cil(s, (-.9, v - 1.0, h + .1), (-.9, v - 1.0, h + 1.5), .06, "tower2", 4); revolucion(s, [(h + 1.45, .16, .16), (h + 1.75, .34, .34), (h + 2.05, .26, .26)], v - 1.0, "dish", 8, 2.0, -.9)
    # Harpoon: un cuadruple por banda, atravesado y con la boca hacia el centro (foto de popa de la F-75)
    harpoon(s, (-4.1, 89.4, 11.45), 90); harpoon(s, (4.1, 89.4, 11.45), -90)
    # director SPG-51: tambor con su caja, anillo de barandilla y plato grande
    v = 96.4; cil(s, (0, v, Z3 - .05), (0, v, 12.45), 1.36, "super", 16); prisma(s, .55, 1.5, v + .2, v + 1.55, Z3 - .05, 12.55, "super"); caja(s, (1.38, v - .3, 10.6), (.06, .4, .85), "door")
    baranda(s, [(x, y, 12.45) for x, y in anillo((0, v), 1.42, 1.42, 9) + anillo((0, v), 1.42, 1.42, 9)[:1]], .75, 3.0)
    cil(s, (0, v, 12.4), (0, v, 13.9), .55, "tower2", 12); caja(s, (0, v - .1, 14.35), (.62, .55, .55), "tower2"); disco(s, (0, v + 1.05, 14.6), 1.2, (0, .94, .34), "dish", .5, 16); cil(s, (0, v + .6, 14.45), (0, v + 1.75, 14.85), .06, "tower2", 4); caja(s, (.95, v - .15, 14.4), (.3, .35, .28), "tower2")
    cil(s, (0, v + .55, 15.7), (0, v + 1.7, 15.95), .06, "tower2", 4)
    # techo de la caseta metida: Mk22, barandillas y equipos
    mk22(s, 116.9, 6.75)
    for q in (1, -1):
        W = lambda u: lin([(97, 5.0), (99.8, 4.9), (SP, 3.85)], u) - .12
        baranda(s, [(q * W(u), u, 6.75) for u in (SF[q] + .1, 105, 111, SP)] + [(q * (x - .12), u - .1, 6.75) for x, u in ((3.55, 119.5), (2.65, 120.7), (1.4, 121.3), (0.12, SE))], 1.0)
        cil(s, (q * 2.6, 104.5, 6.7), (q * 2.6, 104.5, 7.4), .15, "tower2", 5); cil(s, (q * 2.6, 104.5, 7.35), (q * 2.6, 104.5, 7.55), .32, "tower2", 8); caja(s, (q * 2.4, 109.6, 7.1), (.5, .4, .38), "tower2")
        for u in (102.0, 104.6, 108.4, 111.6, 114.6): caja(s, (q * (W(u) + .15), u, 5.2), (.05, .42, .95), "door", yaw=q * 3.4)
        for u in (103.3, 106.5, 113.0): caja(s, (q * (W(u) + .15), u, 5.6), (.05, .22, .3), "black", yaw=q * 3.4)
        balsa(s, (q * (W(106.5) + .1), 106.5, 7.3), q); balsa(s, (q * (W(112.5) + .1), 112.5, 7.3), q)
    caja(s, (0, 103.0, 6.8), (.5, .5, .06), "dark"); alcazar(s)

def seta(s, c, q):
    x, v, z = c; prisma(s, x - .42, x + .42, v - .62, v + .62, z - .05, z + .75, "tower2"); cil(s, (x - .42, v, z + .75), (x + .42, v, z + .75), .62, "tower2", 10); cara(s, [(x - .42, v + .62 * math.cos(a), z + .75 + .62 * math.sin(a)) for a in (2 * math.pi * k / 10 for k in range(10))], "tower2", c)
def grua(s):
    x, v = 5.5, 81.0; cil(s, (x, v, 6.6), (x, v, 9.35), .36, "tower2", 10); cil(s, (x - .55, v - .4, 6.7), (x - .55, v - .4, 9.0), .16, "tower2", 6); caja(s, (x + .1, v + .5, 8.1), (.28, .3, .4), "tower2"); caja(s, (x, v, 9.55), (.42, .7, .28), "tower2")
    a, b = (x, v - .3, 9.6), (5.0, 76.2, 11.9); c = tuple((p + r) / 2 for p, r in zip(a, b)); l = math.dist(a, b); caja(s, c, (.17, l / 2, .24), "tower2", yaw=-6, pitch=-math.degrees(math.asin((b[2] - a[2]) / l))); cil(s, (x, v - .5, 8.6), tuple(a[i] + (b[i] - a[i]) * .45 for i in range(3)), .09, "tower2", 5); cil(s, (b[0], b[1], b[2] - .1), (b[0], b[1], 9.9), .03, "rail", 3)
def bote(s):
    """Bote semirrigido en sus pescantes, en la banda de estribor."""
    x = -6.0; s.boat(M((x, 77.3, 6.95)), 6.8 * K, 2.2 * K, .95 * K); caja(s, (x, 78.0, 8.1), (.45, .6, .3), "tower2")
    for v in (75.0, 79.8): cil(s, (x + 1.5, v, 6.6), (x + 1.3, v, 9.2), .13, "tower2", 5); cil(s, (x + 1.3, v, 9.2), (x, v, 9.5), .11, "tower2", 5); cil(s, (x, v, 9.5), (x, v, 7.8), .03, "rail", 3); caja(s, (x, v, 6.85), (.8, .12, .14), "tower2")

def harpoon(s, c, rumbo):
    """Lanzador cuadruple: cuatro botes de 4,6 m a 35 grados, sobre un bastidor en A. rumbo: grados desde la proa hacia babor."""
    g, e = math.radians(rumbo), math.radians(35); d = (math.sin(g) * math.cos(e), -math.cos(g) * math.cos(e), math.sin(e)); u = (math.cos(g), math.sin(g), 0.0); w = sg.cross(u, d); w = w if w[2] > 0 else sg.mul(w, -1); P = lambda a, b, t: tuple(c[i] + a * u[i] + b * w[i] + t * d[i] for i in range(3))
    for a in (-.38, .38):
        for b in (-.38, .38):
            cil(s, P(a, b, -2.3), P(a, b, 2.3), .3, "launcher", 8)
            for t in (-2.25, 0, 2.15): cil(s, P(a, b, t), P(a, b, t + .14), .35, "launcher", 8)
    for t in (-1.25, 1.05):
        for a in (-.75, .75): p = P(a, -.7, t); cil(s, p, (p[0], p[1], Z3 - .02), .08, "tower2", 4)
        cil(s, P(-.8, -.74, t), P(.8, -.74, t), .09, "tower2", 4)
    p, r = P(0, -.74, 1.05), P(0, -.74, -1.25); cil(s, p, (r[0], r[1], Z3), .07, "tower2", 4)

def mk22(s, v, z):
    """Lanzador Mk22 de un brazo: base redonda, dos mejillas altas de cabeza redonda con las tapas de los muñones, y el brazo en vertical
    con el SM-1 en el carril (posicion de carga)."""
    cil(s, (0, v, z - .05), (0, v, z + .16), 1.72, "super", 20); cil(s, (0, v, z + .15), (0, v, z + .34), 1.45, "launcher", 18); zb = z + .34; P = lambda x, a, h: (x, v + a, zb + h)
    for q in (-1, 1):
        pf = [(-.85, 0), (-.42, 1.75), (-.36, 2.1), (-.18, 2.36), (.12, 2.42), (.36, 2.24), (.44, 1.9), (.62, 0)]; a = [P(q * .45, *p) for p in pf]; b = [P(q * .92, *p) for p in pf]; c = P(q * .7, 0, 1.1)
        cara(s, a, "launcher", c); cara(s, b, "launcher", c)
        for i in range(len(pf)): j = (i + 1) % len(pf); cara(s, [a[i], a[j], b[j], b[i]], "launcher", c)
        cil(s, P(q * .9, .04, 1.98), P(q * .98, .04, 1.98), .32, "launcher", 12); cil(s, P(q * .2, .04, 1.98), P(q * .46, .04, 1.98), .22, "dark", 8)
    caja(s, P(0, .1, .3), (.5, .5, .32), "launcher"); caja(s, P(0, .1, 1.9), (.19, .3, 1.75), "launcher"); caja(s, P(0, .12, 3.5), (.24, .34, .28), "launcher"); caja(s, P(0, -.22, 1.95), (.1, .05, 1.7), "dark")
    m = -.46; cil(s, P(0, m, .35), P(0, m, 4.15), .17, "missile", 10); cil(s, P(0, m, 4.15), P(0, m, 4.5), .1, "badge", 8); cil(s, P(0, m, 3.0), P(0, m, 3.12), .178, "dark", 10)
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2; ca, sa = math.cos(a), math.sin(a); F = lambda r, h: P(r * ca, m + r * sa, h)
        for h0, h1, r in ((.4, .85, .5), (1.2, 2.7, .3)):
            for t in (1, -1): cara(s, [F(.16, h0), F(r, h0), F(r, h1 - .15), F(.16, h1)], "missile", P(ca * .3 + t * sa, m + sa * .3 - t * ca, (h0 + h1) / 2))

def alcazar(s):
    """Toldilla: bitas, cabirantes, escotillas, escalas del mamparo de popa, barandillas y asta de la bandera."""
    d = francobordo
    for q in (-1, 1):
        w = lambda v: semimanga(v) - .15
        for v in (124.6, 130.2):
            x = q * (w(v) - .6)
            for e in (-.4, .4): cil(s, (x, v + e, d(v) - .05), (x, v + e, d(v) + .5), .18, "dark", 5)
        for v in (122.6, 127.6, 132.4):
            caja(s, (q * (w(v) - .05), v, d(v) + .2), (.1, .3, .22), "dark")
        cil(s, (q * 1.9, 127.2, d(127) - .05), (q * 1.9, 127.2, d(127) + .2), .5, "dark", 10); cil(s, (q * 1.9, 127.2, d(127) + .2), (q * 1.9, 127.2, d(127) + .85), .32, "launcher", 10)
        escala(s, (q * 2.6, 122.7, d(122.7)), (q * 2.05, 120.95, 6.75), .7); baranda(s, [(q * w(v), v, d(v)) for v in (SF[q] + .3, 105, 111, 118, 126, 131, 133.35)], 1.0)
        cil(s, (q * (w(129) - .02), 129.0, d(129) + .55), (q * (w(129) + .06), 129.0, d(129) + .55), .33, "ring", 8)
        cil(s, (q * 2.9, 124.3, d(124) + .5), (q * 1.8, 124.3, d(124) + .5), .42, "dark", 10); caja(s, (q * 1.5, 121.5, 4.95), (.3, .3, .8), "tower2")
    caja(s, (0, 121.45, 5.1), (.45, .05, .95), "door"); caja(s, (0, 125.6, d(125) + .05), (.6, .6, .08), "dark"); caja(s, (0, 130.8, d(130) + .3), (.95, .8, .32), "launcher"); caja(s, (0, 130.8, d(130) + .64), (.7, .6, .04), "dark")
    b = semimanga(133.35) - .15; baranda(s, [(-b, 133.35, d(133)), (b, 133.35, d(133))], 1.0)
    v = 133.0; z = d(v); cil(s, (0, v, z), (0, v + .5, z + 4.6), .06, "antenna", 5)
    P = [(0, v + .52, z + 4.5), (0, v + 3.4, z + 4.5), (0, v + 3.4, z + 2.55), (0, v + .32, z + 2.55)]
    for x, k in ((1, "flag_s"), (-1, "flag_p")): cara(s, P, "flag", (-x, v, z + 3), k)

def build():
    s = sg.Ship()
    casco(s); costado(s); proa(s); puente(s); cub02(s); mack(s); caseta_popa(s)
    for f in s.faces:
        if f["kind"] in ("rail", "antenna") or (f["kind"] in ("black", "tower2") and str(f["chart"] or "").startswith("cyl") and len(f["pts"]) == 4 and max(math.dist(f["pts"][0], f["pts"][1]), math.dist(f["pts"][1], f["pts"][2])) > 12 * min(math.dist(f["pts"][0], f["pts"][1]), math.dist(f["pts"][1], f["pts"][2]))): f["esc"] = .3     # tubos finos: no gastan atlas
        if f["kind"] == "ventanas": f["esc"] = 2.0
        ys = [p[1] for p in f["pts"]]; xs = [p[0] for p in f["pts"]]
        if f["chart"] in ("deck", "cub01", "cub02_s", "cub02_p") or (f["n"][2] > .8 and not f["chart"] and max(ys) - min(ys) > max(12, max(xs) - min(xs))): f["axes"] = ((0, -1, 0), (1, 0, 0))
    return s

def normales(verts, tope=.86):
    """Suaviza las normales del casco (caras vecinas a menos de unos 30 grados), para que no se vean los triangulos."""
    G = {}
    for v in verts:
        if v["pos"] in CASCO: G.setdefault(v["pos"], []).append(v)
    for A in G.values():
        N = [v["normal"] for v in A]
        for v, n in zip(A, N): m = [q for q in N if sg.dot(q, n) > tope]; v["normal"] = sg.norm(tuple(sum(q[i] for q in m) for i in range(3)))

# ----------------------------------------------------------------------------- pintura
GRIS = (160, 168, 157)                                     # gris verdoso de la Armada (medido en las fotos)
COLOURS = {"super": GRIS, "tower": GRIS, "gun": GRIS, "asroc": (166, 173, 163), "launcher": (120, 124, 122), "launcher_top": (120, 124, 122),
           "hull_s": GRIS, "hull_p": GRIS, "transom": GRIS, "dish": (196, 198, 196), "dish_top": (196, 198, 196), "rad3d": (40, 42, 44), "rad3d_top": (40, 42, 44), "missile": (226, 228, 226),
           "flag": (190, 30, 34), "rail": (170, 172, 170), "mast": (58, 60, 62), "ventanas": GRIS, "raft": (170, 172, 168), "tower2": GRIS, "door": (128, 135, 126), "black": (34, 35, 37), "black_top": (34, 35, 37),
           "hollin": (22, 22, 23), "dark": (44, 46, 48), "anchor": GRIS, "badge": (52, 92, 150), "pocket": (70, 74, 71), "barrel": (138, 145, 136), "deck01": (110, 114, 112), "cub01": (110, 114, 112),
           "ring": (214, 96, 40), "boat": (196, 200, 194), "boat_top": (150, 156, 150), "sombra": (118, 124, 116), "rejilla": (150, 152, 150), "rejilla_top": (150, 152, 150), "tower2_top": (128, 134, 126), "door_top": (128, 135, 126)}
PLAIN = set()

def rotulo(img, c, to_px, P0, du, txt, alto, col, fuente=None, ancho=1.0):
    """Texto apoyado en la pieza c: P0 es el centro y du el sentido de lectura (vector unitario en el modelo); arriba es +z."""
    f = ImageFont.truetype(fuente or sg.FONT, 96); x0, y0, x1, y1 = f.getbbox(txt)
    im = Image.new("L", (x1 - x0 + 8, y1 - y0 + 8), 0); ImageDraw.Draw(im).text((4 - x0, 4 - y0), txt, fill=255, font=f)
    k = alto / (y1 - y0); p0 = np.array(to_px(c, P0)); U = np.array(to_px(c, tuple(a + b for a, b in zip(P0, du)))) - p0; V = np.array(to_px(c, (P0[0], P0[1], P0[2] + 1))) - p0
    A = np.stack([U * k * ancho, -V * k], 1); c0 = np.array(im.size) / 2; Ai = np.linalg.inv(A)
    C = [p0 + A @ (np.array(p) - c0) for p in ((0, 0), (im.width, 0), (0, im.height), (im.width, im.height))]
    X0, Y0 = np.floor(np.min(C, 0)).astype(int); X1, Y1 = np.ceil(np.max(C, 0)).astype(int)
    o = Ai @ (np.array([X0, Y0]) - p0) + c0
    m = im.transform((int(X1 - X0), int(Y1 - Y0)), Image.AFFINE, (Ai[0, 0], Ai[0, 1], o[0], Ai[1, 0], Ai[1, 1], o[1]), Image.BICUBIC)
    img.paste(Image.new("RGBA", m.size, col), (int(X0), int(Y0)), m)

def recorta(img, c, to_px, capa):
    """Pega 'capa' solo dentro de las caras de la pieza c (lo pintado no sale a las piezas vecinas del atlas)."""
    m = Image.new("L", img.size, 0); e = ImageDraw.Draw(m)
    for f in c["faces"]: e.polygon([to_px(c, p) for p in f["pts"]], fill=255)
    img.paste(capa, (0, 0), Image.composite(capa.getchannel("A"), Image.new("L", img.size, 0), m))

def extra(img, d0, charts, density, to_px0):
    OSC = (82, 88, 84, 255); m = lambda p: to_px0
    def to_px(c, p):                                       # lo pintado en el espejo sigue su inclinacion
        if c["key"] == "transom": p = (p[0], Y(popa_z(p[2] / K)), p[2])
        return to_px0(c, p)
    NAR = "/usr/share/fonts/truetype/liberation/LiberationSansNarrow-Bold.ttf"
    if not os.path.exists(NAR): NAR = sg.FONT.replace("Sans-Bold", "SansCondensed-Bold")          # si no esta instalada, la estrecha de DejaVu
    for key, sx in (("hull_s", 1), ("hull_p", -1)):
        c = sg.chart(charts, key); p = lambda y, z: to_px(c, (sx * HB, y, z))
        capa = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(capa)
        # obra viva roja hasta 0,45 m sobre la flotacion, con su filo
        d.polygon([p(Y_BOW - 20, -Z(8)), p(Y_STERN + 20, -Z(8)), p(Y_STERN + 20, Z(.45)), p(Y_BOW - 20, Z(.45))], fill=(122, 50, 44, 255))
        d.line([p(Y_BOW - 20, Z(.45)), p(Y_STERN + 20, Z(.45))], fill=(88, 40, 36, 255), width=2)
        # numeral bajo el frente del puente (de 39,8 a 44,2 m), gris oscuro con filete claro
        P0 = (sx * HB, Y(42.0), Z(2.68))
        for off in ((-.06, 0), (.06, 0), (0, -.06), (0, .06)): rotulo(capa, c, to_px, (P0[0], P0[1] + sx * Z(off[0]), P0[2] + Z(off[1])), (0, sx, 0), NUMERAL, Z(2.25), (190, 194, 190, 255), NAR, .86)
        rotulo(capa, c, to_px, P0, (0, sx, 0), NUMERAL, Z(2.25), OSC, NAR, .86)
        # nombre del barco en letras rojizas, a popa
        rotulo(capa, c, to_px, (sx * HB, Y(123.8), Z(francobordo(123.8) - .85)), (0, sx, 0), "EXTREMADURA", Z(.42), (150, 58, 48, 255), NAR)
        # churretes suaves bajo las gateras del ancla y bajo los imbornales
        sucio = Image.new("RGBA", img.size, (0, 0, 0, 0)); ds = ImageDraw.Draw(sucio)
        for v, z0, largo in [(4.9, francobordo(4.9) - 2.4, 2.2)] + [(w, francobordo(w) - .25, 1.3 + .5 * ((w * 7) % 3)) for w in range(14, 130, 9)]:
            for k in range(6):
                za = z0 - largo * k / 6; zb = z0 - largo * (k + 1) / 6; a = int(46 * (1 - k / 6)); q0, q1 = p(Y(v) - sx * Z(.12), Z(za)), p(Y(v) + sx * Z(.12), Z(zb))
                ds.rectangle([min(q0[0], q1[0]), min(q0[1], q1[1]), max(q0[0], q1[0]), max(q0[1], q1[1])], fill=(96, 74, 58, a))
        capa.alpha_composite(sucio); ov = lambda v, z, a, b, col: d.ellipse([min(p(Y(v - a), 0)[0], p(Y(v + a), 0)[0]), p(0, Z(z + b))[1], max(p(Y(v - a), 0)[0], p(Y(v + a), 0)[0]), p(0, Z(z - b))[1]], fill=col)
        # salida de agua: mancha oscura en triangulo sobre la flotacion (107 m a babor, 115 m a estribor)
        v = 107.1 if sx > 0 else 115.1; d.polygon([p(Y(v + e), Z(z)) for e, z in ((-.95, .3), (-.75, .75), (-.32, 2.0), (.32, 2.0), (.75, .75), (.95, .3))], fill=(34, 36, 36, 255))
        for v in (61.3, 69.2): ov(v, 5.95, .3, .19, (38, 42, 42, 255)); ov(v, 4.42, .22, .15, (38, 42, 42, 255))            # portillos ovalados y desagues
        j = [p(Y(q), Z(francobordo(q))) for q in np.linspace(SA, SF[sx], 60)]; d.line(j, fill=(112, 118, 110, 120), width=1); d.line([(x, y - 1) for x, y in j], fill=(190, 198, 186, 110), width=1)      # cordon de la cubierta principal en el costado alto
        recorta(img, c, to_px, capa)
    for c in charts:                                                                                                    # ventanas del puente
        for f in c["faces"]:
            if f["kind"] != "ventanas": continue
            q = [to_px(c, p) for p in f["pts"]]; x0, x1 = min(p[0] for p in q), max(p[0] for p in q); y0, y1 = min(p[1] for p in q), max(p[1] for p in q); w, h = x1 - x0, y1 - y0; a = max(p[1] for p in f["pts"]) - min(p[1] for p in f["pts"]); r = w / (density * c["k"] * K)
            if a > 3 * K:                                    # costado: cuatro ventanas, en la parte de proa
                pr = to_px(c, min(f["pts"], key=lambda p: p[1]))[0]; g = 1 if pr < (x0 + x1) / 2 else -1; u = density * c["k"] * K; V = [(pr + g * (.35 + k * .95) * u, pr + g * (1.1 + k * .95) * u) for k in range(4)]
            else: n = max(1, round(r / .94)); V = [(x0 + w * (k + .12) / n, x0 + w * (k + .88) / n) for k in range(n)]
            for a, b in V: d0.rectangle((min(a, b), y0 + h * .16, max(a, b), y0 + h * .80), fill=(44, 50, 56, 255))
    c = sg.chart(charts, "transom"); TB = lambda x, z: to_px(c, (Z(x), Y_STERN, Z(z)))
    capa = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(capa)
    d.polygon([to_px(c, (x, 0, Z(z))) for x, z in ((-20, .45), (20, .45), (20, -8), (-20, -8))], fill=(122, 50, 44, 255))
    for off in ((-.06, 0), (.06, 0), (0, -.06), (0, .06)): rotulo(capa, c, to_px, (Z(off[0]), Y_STERN, Z(2.15 + off[1])), (-1, 0, 0), "F 75", Z(2.05), (190, 194, 190, 255), NAR, .88)
    for x in (-3.35, 3.35):                                                                                            # aberturas de amarre a los lados del numeral
        for e, col in ((.09, (122, 130, 121, 255)), (0, (30, 32, 33, 255))):
            a, b = TB(x - .62 - e, 2.0 - .51 - e), TB(x + .62 + e, 2.0 + .51 + e); d.rounded_rectangle([min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1])], radius=abs(a[0] - b[0]) * .2, fill=col)
        a, b = TB(x - .27, 1.73), TB(x + .27, 2.27); d.ellipse([min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1])], fill=(74, 78, 77, 255))
    rotulo(capa, c, to_px, (0, Y_STERN, Z(2.15)), (-1, 0, 0), "F 75", Z(2.05), OSC, NAR, .88); recorta(img, c, to_px, capa)
    for key in ("flag_s", "flag_p"):                                                                                    # bandera de España
        c = sg.chart(charts, key); z = francobordo(133.0); P = lambda v, h: to_px(c, (0, Y(v), Z(h)))
        d0.polygon([P(133.2, z + 4.01), P(136.5, z + 4.01), P(136.5, z + 3.04), P(133.2, z + 3.04)], fill=(240, 190, 20, 255))
