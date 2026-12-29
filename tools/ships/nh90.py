"""NH90 Caiman (HT.29) de las FAMET (Ejercito de Tierra), para tools/shipgen.py.

Modelo nuevo, hecho de cero: sustituye la malla del Black Hawk de la plantilla y conserva su esqueleto y sus animaciones.
Todo se da en metros: x (+ = izquierda del helicoptero), d = distancia al eje del rotor principal (+ hacia la cola) y h = altura sobre
el suelo. La plantilla tiene Z arriba y el morro a -Y, igual que el modelo: no hace falta girarlo.

Medidas: siete fotos de helicopteros espanoles (ET-803, ET-805 y ET-822) resueltas a la vez, con un error medio de 1 a 3 cm. Escala: 9,81 m
  entre los ejes de los dos rotores (19,56 de largo total menos los radios de 8,15 y 1,60). Comprobacion aparte: 16,16 m del morro a la
  cola (publicado, 16,09-16,13), puerta de 1,53 m de alto (1,50) y 3,65 m de ancho en las barquillas (3,63).
Forma: cuerpo (CUERPO), capos del rotor y de los motores (CAPO, MOTOR), tomas con malla, escapes, puro con el tunel del eje, deriva con su
  caja, estabilizador (solo a la derecha, con tirante), barquillas del tren, morro con camara y radar, estribos, antenas y tren fuera.
Puerta derecha corrida hacia delante, con la cabina de tropa a la vista; la izquierda, cerrada. La ametralladora y su tirador siguen la
  ficha del Ejercito (12,70 y 7,62 mm); el afuste no se ve en las fotos y es aproximado.
Pintura: verde, marron y negro calculados pixel a pixel sobre el punto del helicoptero que le toca (CAMO: derecha del ET-805 y del ET-822;
  izquierda del ET-803 y del ET-822), marcas del ET-805. La panza es aproximada: ninguna foto la ensena entera.
Montaje: el juego dibuja girando las palas de los dos rotores, asi que no estan en la malla (PALAS); huesos propios para el rotor de cola y
  la boca de la ametralladora (HUESOS)."""
import math
from PIL import Image, ImageDraw, ImageFont
import shipgen as sg

HR = 4.20                                                 # altura de las palas sobre el suelo
X0, M, Y0, Z0 = -2.6, 30.7, 4.7, 306 - HR * 30.7          # plantilla (Black Hawk): Z arriba, morro a -Y; el juego dibuja las palas en x -2,6, y 4,7, z 306
FUS, COLA = "Fuselage", "Airplane tail"
def Q(x, d, h): return (X0 + x * M, Y0 + d * M, Z0 + h * M)
def m3(p): return ((p[0] - X0) / M, (p[1] - Y0) / M, (p[2] - Z0) / M)

DUROS = set()
def cara(S, P, kind, c, chart=None, bone=None):
    """Poligono plano en metros. c: punto interior (para orientar la cara hacia fuera)."""
    P = [Q(*p) for p in P]; L = []
    for p in P:
        if not L or math.dist(p, L[-1]) > 1e-3: L.append(p)
    if len(L) > 2 and math.dist(L[0], L[-1]) < 1e-3: L.pop()
    if len(L) < 3: return
    n = sg.cross(sg.sub(L[1], L[0]), sg.sub(L[2], L[0]))
    if sg.dot(n, n) < 1e-9: return
    S.face(L, kind, Q(*c), chart=chart); d = (sum(p[1] for p in L) / len(L) - Y0) / M
    S.faces[-1]["bone_name"] = bone or (FUS if d < 5.6 else COLA)

def tubo(S, a, b, r, kind, seg=8, bone=None, r1=None, tapas=True, chart=None):
    ax = sg.norm(tuple(q - p for p, q in zip(a, b))); u = sg.norm(sg.cross(ax, (0, 0, 1) if abs(ax[2]) < .9 else (1, 0, 0))); v = sg.cross(ax, u); r1 = r if r1 is None else r1
    A, B = [[tuple(p[i] + g * (math.cos(w) * u[i] + math.sin(w) * v[i]) for i in range(3)) for w in (2 * math.pi * k / seg for k in range(seg))] for p, g in ((a, r), (b, r1))]; c = tuple((p + q) / 2 for p, q in zip(a, b))
    for k in range(seg): cara(S, [A[k], A[(k + 1) % seg], B[(k + 1) % seg], B[k]], kind, c, chart, bone)
    if tapas: r > .004 and cara(S, A, kind, c, None, bone); r1 > .004 and cara(S, B, kind, c, None, bone)
def tuberia(S, L, r, kind, nom, seg=8, bone=None):
    for a, b in zip(L, L[1:]): tubo(S, a, b, r, kind, seg, bone, None, True, nom)

# ----------------------------------------------------------------------------- curvas
def hermite(p0, p1, m0, m1, u):
    a, b, c, d = 2 * u ** 3 - 3 * u ** 2 + 1, u ** 3 - 2 * u ** 2 + u, 3 * u ** 2 - 2 * u ** 3, u ** 3 - u ** 2
    return tuple(a * p + b * t + c * q + d * w for p, t, q, w in zip(p0, m0, p1, m1))
def suave(E, paso, fijas=()):
    """Intercala estaciones (d, v1, v2, ...) con Catmull-Rom; fijas: valores de d que tienen que caer en una estacion."""
    def val(d):
        i = max(0, min(len(E) - 2, sum(e[0] <= d for e in E) - 1)); p0, p1, p2, p3 = E[max(0, i - 1)], E[i], E[i + 1], E[min(len(E) - 1, i + 2)]; D = p2[0] - p1[0]; u = (d - p1[0]) / D
        return (d,) + tuple(hermite((p1[q],), (p2[q],), ((p2[q] - p0[q]) / max(1e-6, p2[0] - p0[0]) * D,), ((p3[q] - p1[q]) / max(1e-6, p3[0] - p1[0]) * D,), u)[0] for q in range(1, len(p1)))
    ds = {E[0][0], E[-1][0], *[f for f in fijas if E[0][0] < f < E[-1][0]]}
    for a, b in zip(E, E[1:]): m = max(1, round((b[0] - a[0]) / paso)); ds |= {a[0] + (b[0] - a[0]) * k / m for k in range(m)}
    L = sorted(ds); out = [L[0]]
    for d in L[1:]:
        if d - out[-1] < paso * .3 and d not in fijas and d != L[-1]: continue
        if d - out[-1] < paso * .3 and out[-1] not in fijas and out[-1] != L[0]: out.pop()
        out.append(d)
    return [val(d) for d in out]
def media(K, vivo, pasos):
    """Media seccion (x >= 0) por los puntos K = [(x, h), ...] de arriba (eje) a abajo (eje). vivo[i] (0 a 1) hace arista en el punto i."""
    n = len(K); ext = [(-K[1][0], K[1][1])] + list(K) + [(-K[-2][0], K[-2][1])]
    def tang(i, lado):
        c = tuple((ext[i + 2][j] - ext[i][j]) / 2 for j in range(2)); w = vivo[i]
        o = tuple(K[i][j] - K[i - 1][j] for j in range(2)) if lado < 0 else tuple(K[i + 1][j] - K[i][j] for j in range(2))
        a, b = math.hypot(*c), math.hypot(*o); c = tuple(v * min(1, 1.3 * b / a) for v in c) if a > 1e-9 else c
        return tuple(c[j] * (1 - w) + o[j] * w for j in range(2))
    P = [K[0]]
    for i in range(n - 1):
        m0, m1 = tang(i, 1), tang(i + 1, -1)
        for k in range(1, pasos[i] + 1): P.append(hermite(K[i], K[i + 1], m0, m1, k / pasos[i]))
    return P
def piel(S, R, kind, nom, zona=None, bone=None, cerrado=True, kinds=None, salta=None):
    """Piel entre anillos de puntos (x, d, h). La normal sale del orden de los puntos."""
    for i, (A, B) in enumerate(zip(R, R[1:])):
        N = len(A)
        for k in range(N if cerrado else N - 1):
            j = (k + 1) % N; P = [A[k], A[j], B[j], B[k]]; m = tuple(sum(p[q] for p in P) / 4 for q in range(3))
            if salta and salta(m): continue
            n = sg.cross(tuple(B[k][q] - A[k][q] + B[j][q] - A[j][q] for q in range(3)), tuple(A[j][q] - A[k][q] + B[j][q] - B[k][q] for q in range(3))); l = math.sqrt(sg.dot(n, n))
            if l < 1e-9: continue
            n = tuple(v / l for v in n); c = tuple(m[q] - n[q] * .05 for q in range(3)); kd = (kinds and kinds(m)) or kind; z = zona(n, m) if zona else nom
            if max(abs(sg.dot(sg.sub(P[q], P[0]), sg.norm(sg.cross(sg.sub(P[1], P[0]), sg.sub(P[2], P[0]))))) if q == 3 else 0 for q in range(4)) > 2e-3: cara(S, [A[k], A[j], B[j]], kd, c, z, bone); cara(S, [A[k], B[j], B[k]], kd, c, z, bone)
            else: cara(S, P, kd, c, z, bone)
TRAMO = 3.0
def zona_fus(nom, up=.72):
    def z(n, m):
        if n[2] > up: return "%s_s:%d" % (nom, (m[1] + 6) // TRAMO)
        if n[2] < -up: return "%s_b:%d" % (nom, (m[1] + 6) // TRAMO)
        return nom + ("_i" if n[0] > 0 else "_d")
    return z
def zona_cuerpo(n, m):
    """Como zona_fus, con un dibujo propio a cada lado para el parabrisas y el morro, que miran hacia delante."""
    if m[1] < -3.35 and n[2] > -.2 and n[1] < -.25:
        q, k = max((sg.dot(n, v), i) for i, v in enumerate(((0, 0, 1), (1, 0, 0), (-1, 0, 0), sg.norm((.42, -.60, .68)), sg.norm((-.42, -.60, .68)))))
        return ("fus_s:0", "fus_i", "fus_d", "fus_fi", "fus_fd")[k]
    return zona_fus("fus")(n, m)
def anillo(P, d): return [(-x, d, h) for x, h in P] + [(x, d, h) for x, h in P[::-1]][1:-1]
def tapa(S, R, kind, nom, hacia):
    c = tuple(sum(p[q] for p in R) / len(R) for q in range(3))
    for a, b in zip(R, R[1:] + R[:1]): cara(S, [a, b, c], kind, (c[0], c[1] - hacia * .5, c[2]), nom)
def loft(S, R, kind, nom, bone=None, fin=True, zona=None):
    """Piel entre anillos, orientada desde el centro de cada tramo (piezas convexas en cualquier direccion)."""
    ce = [tuple(sum(p[q] for p in r) / len(r) for q in range(3)) for r in R]; zona = zona or (lambda n: nom)
    def pon(P, c):
        n = sg.cross(sg.sub(P[1], P[0]), sg.sub(P[2], P[0]))
        if sg.dot(n, sg.sub(tuple(sum(p[q] for p in P) / len(P) for q in range(3)), c)) < 0: n = sg.mul(n, -1)
        cara(S, P, kind, c, zona(sg.norm(n) if sg.dot(n, n) > 1e-16 else (0, 0, 1)), bone)
    for (A, B), (a, b) in zip(zip(R, R[1:]), zip(ce, ce[1:])):
        c = tuple((u + v) / 2 for u, v in zip(a, b))
        for k in range(len(A)): j = (k + 1) % len(A); pon([A[k], A[j], B[j]], c); pon([A[k], B[j], B[k]], c)
    if fin:
        for q, r, c, o in ((0, R[0], ce[0], ce[1]), (1, R[-1], ce[-1], ce[-2])):
            for a, b in zip(r, r[1:] + r[:1]): cara(S, [a, b, c], kind, o, "%s_t%d" % (nom, q), bone)
def lados(nom, up=.72): return lambda n: nom + ("_s" if n[2] > up else "_b" if n[2] < -up else "_i" if n[0] > 0 else "_d")
def disco(c, eje, r, n=16):
    a, b = [k for k in range(3) if k != eje]; r = r if isinstance(r, tuple) else (r, r); out = []
    for k in range(n): w = 2 * math.pi * k / n; p = list(c); p[a] += r[0] * math.cos(w); p[b] += r[1] * math.sin(w); out.append(tuple(p))
    return out
def esfera(S, c, r, kind, nom, bone=None, n=16, m=8, u0=0, u1=1):
    """Elipsoide de semiejes r = (x, d, h), en rodajas a lo largo de d."""
    loft(S, [disco((c[0], c[1] - r[1] * math.cos(w), c[2]), 1, (max(.002, r[0] * math.sin(w)), max(.002, r[2] * math.sin(w))), n) for w in (math.pi * (u0 + (u1 - u0) * k / m) for k in range(m + 1))], kind, nom, bone, fin=u0 > 0 or u1 < 1, zona=lados(nom))

# ----------------------------------------------------------------------------- cuerpo
# d, techo, (x, h) de: lomo, hombro, quilla lateral, costado bajo, canto de la panza; panza
CUERPO = [(-5.235, 1.38, .02, 1.38, .06, 1.37, .08, 1.34, .06, 1.28, .03, 1.26, 1.26),
          (-5.20, 1.47, .18, 1.465, .33, 1.44, .40, 1.35, .33, 1.20, .19, 1.13, 1.12),
          (-5.10, 1.60, .30, 1.59, .53, 1.53, .62, 1.38, .53, 1.12, .33, 1.02, 1.00),
          (-4.92, 1.75, .39, 1.735, .68, 1.65, .79, 1.44, .71, 1.05, .47, .915, .895),
          (-4.70, 1.90, .45, 1.885, .79, 1.755, .905, 1.51, .84, 1.02, .60, .85, .835),
          (-4.50, 2.045, .47, 2.015, .87, 1.815, .97, 1.55, .92, 1.01, .68, .815, .80),
          (-4.20, 2.28, .52, 2.18, .99, 1.815, 1.045, 1.595, .97, 1.01, .78, .795, .78),
          (-3.90, 2.49, .60, 2.36, 1.09, 1.80, 1.115, 1.62, 1.00, 1.02, .85, .785, .77),
          (-3.68, 2.645, .60, 2.56, .99, 2.24, 1.16, 1.635, 1.02, 1.05, .89, .78, .765),
          (-3.49, 2.745, .60, 2.71, .905, 2.60, 1.195, 1.64, 1.035, 1.07, .91, .775, .76),
          (-3.20, 2.82, .70, 2.80, 1.03, 2.64, 1.235, 1.64, 1.045, 1.09, .93, .77, .755),
          (-2.80, 2.86, .84, 2.84, 1.12, 2.66, 1.265, 1.64, 1.05, 1.10, .94, .77, .755),
          (-1.60, 2.86, .87, 2.835, 1.13, 2.66, 1.27, 1.63, 1.05, 1.10, .94, .765, .75),
          (0.00, 2.84, .88, 2.82, 1.13, 2.66, 1.27, 1.60, 1.05, 1.10, .94, .75, .735),
          (1.20, 2.84, .90, 2.82, 1.15, 2.67, 1.27, 1.57, 1.05, 1.10, .94, .745, .73),
          (2.30, 2.84, .88, 2.82, 1.14, 2.70, 1.255, 1.56, 1.04, 1.10, .93, .77, .755),
          (3.00, 2.84, .80, 2.84, 1.05, 2.80, 1.15, 1.62, .97, 1.20, .86, .93, .915),
          (3.60, 2.80, .65, 2.80, .96, 2.80, 1.02, 1.74, .88, 1.40, .78, 1.16, 1.145),
          (4.40, 2.755, .45, 2.755, .82, 2.78, .87, 1.92, .78, 1.68, .70, 1.53, 1.515),
          (5.00, 2.72, .36, 2.72, .72, 2.75, .76, 2.08, .72, 1.92, .66, 1.83, 1.82),
          (5.38, 2.71, .32, 2.71, .66, 2.73, .69, 2.20, .67, 2.06, .62, 2.00, 1.99),
          (5.70, 2.70, .30, 2.70, .61, 2.71, .64, 2.24, .62, 2.08, .57, 2.03, 2.02),
          (7.20, 2.66, .22, 2.66, .39, 2.65, .42, 2.25, .41, 2.07, .36, 2.02, 2.01),
          (8.60, 2.60, .12, 2.60, .20, 2.575, .235, 2.25, .225, 2.08, .19, 2.03, 2.02),
          (9.20, 2.60, .09, 2.60, .15, 2.56, .175, 2.25, .165, 2.09, .135, 2.045, 2.035),
          (9.84, 2.60, .05, 2.60, .07, 2.56, .075, 2.25, .07, 2.10, .055, 2.065, 2.06)]
PASOS = (4, 3, 4, 3, 2, 2)
def viveza(d):
    if d < -4.6: return (0, .1, .2, .1, .1, .2, 0)
    if d < -3.4: return (0, 0, .5, .55, .2, .45, 0)
    if d < 3: return (0, .3, .65, .85, .3, .6, 0)
    return (0, .3, .85, .3, .3, .8, 0)
PUERTA = (-.82, .76)                                       # hueco de la puerta derecha
def cuerpo(S):
    E = suave(CUERPO, .22, fijas=PUERTA); R = []
    for e in E: d, T, *v, b = e; R.append(anillo(media([(0, T)] + list(zip(v[::2], v[1::2])) + [(0, b)], viveza(d), PASOS), d))
    hueco = lambda m: m[0] < -.9 and PUERTA[0] < m[1] < PUERTA[1] and 1.10 < m[2] < 2.66
    piel(S, R, "verde", "fus", zona_cuerpo, salta=hueco); tapa(S, R[0], "verde", "fus_p", -1); tapa(S, R[-1], "verde", "fus_t", 1)

# d, techo, (x, h) de: lomo, hombro, costado, base; el capo se apoya en el techo del fuselaje
CAPO = [(-3.26, 2.86, .20, 2.855, .36, 2.845, .44, 2.83, .45, 2.79),
        (-3.18, 2.93, .24, 2.925, .44, 2.90, .55, 2.85, .57, 2.79),
        (-3.00, 3.01, .32, 3.00, .55, 2.95, .67, 2.88, .70, 2.79),
        (-2.67, 3.13, .38, 3.12, .62, 3.04, .76, 2.92, .81, 2.79),
        (-2.28, 3.265, .43, 3.25, .67, 3.15, .80, 2.98, .85, 2.79),
        (-1.85, 3.39, .47, 3.38, .73, 3.27, .86, 3.05, .87, 2.79),
        (-1.27, 3.54, .54, 3.53, .81, 3.42, .95, 3.13, .86, 2.79),
        (-.67, 3.62, .57, 3.61, .89, 3.51, 1.065, 3.17, .87, 2.785),
        (-.20, 3.63, .58, 3.62, .97, 3.49, 1.155, 3.19, 1.0, 2.735)]
MOTOR = [(-.42, 3.40, .52, 3.40, .90, 3.36, 1.07, 3.16, .87, 2.775),
         (-.28, 3.52, .54, 3.52, .99, 3.45, 1.15, 3.19, .97, 2.745),
         (0.00, 3.55, .56, 3.55, 1.05, 3.48, 1.24, 3.23, 1.12, 2.69),
         (.50, 3.60, .60, 3.65, 1.09, 3.58, 1.25, 3.29, 1.22, 2.64),
         (1.20, 3.60, .62, 3.64, 1.09, 3.55, 1.23, 3.26, 1.235, 2.62),
         (1.90, 3.55, .60, 3.57, 1.03, 3.45, 1.205, 3.18, 1.22, 2.62),
         (2.50, 3.44, .54, 3.44, .93, 3.30, 1.13, 3.05, 1.17, 2.66),
         (3.00, 3.29, .45, 3.27, .80, 3.16, .99, 2.96, 1.05, 2.70),
         (3.50, 3.12, .33, 3.10, .55, 3.02, .72, 2.88, .80, 2.72),
         (3.85, 3.02, .22, 3.00, .34, 2.94, .42, 2.85, .46, 2.72)]
def capo(S):
    for E, nom, vv in ((CAPO, "cap", (0, .2, .55, .25, 1)), (MOTOR, "mot", (0, .15, .6, .25, 1))):
        R = []
        for e in suave(E, .18):
            d, T, *v = e; P = media([(0, T)] + list(zip(v[::2], v[1::2])), vv, (4, 4, 4, 3)); R.append([(-x, d, h) for x, h in P] + [(x, d, h) for x, h in P[::-1]][:-1])
        piel(S, R, "verde", nom, zona_fus(nom, .66)); tapa(S, R[0], "verde", nom + "_p", -1); tapa(S, R[-1], "verde", nom + "_t", 1)
def supere(c, a, b, p, n=20):
    """Anillo casi rectangular (superelipse) en el plano x-h."""
    return [(c[0] + a * math.copysign(abs(math.cos(w)) ** p, math.cos(w)), c[1], c[2] + b * math.copysign(abs(math.sin(w)) ** p, math.sin(w))) for w in (2 * math.pi * k / n for k in range(n))]
TOMA = [(-.27, .86, 3.62, .06, .05), (-.24, .86, 3.63, .21, .11), (-.14, .87, 3.66, .30, .165), (0, .885, 3.69, .36, .20), (.10, .89, 3.70, .375, .21)]
TOMA2 = [(.10, .89, 3.70, .385, .22), (.35, .89, 3.655, .385, .215), (.60, .885, 3.58, .375, .165), (.90, .875, 3.52, .355, .125), (1.25, .86, 3.46, .33, .10)]
def tomas(S):
    for sx, q in ((1, "i"), (-1, "d")):
        loft(S, [supere((sx * x, d, h), a, b, .8) for d, x, h, a, b in TOMA], "malla", "malla_" + q, FUS, zona=lados("malla_" + q))
        loft(S, [supere((sx * x, d, h), a, b, .8) for d, x, h, a, b in suave([(d, x, h, a, b) for d, x, h, a, b in TOMA2], .2)], "verde", "toma_" + q, FUS, zona=lados("toma_" + q))
        tuberia(S, [(sx * 1.16, 1.22, 3.52), (sx * 1.18, 1.20, 3.65), (sx * 1.185, .73, 3.69), (sx * 1.17, .71, 3.55)], .016, "asa", "asa", 6, FUS)
    # carenado de detras del rotor y cuello inclinado de delante
    loft(S, [[(-w, d, 3.45), (-w, d, t - .10), (-w * .8, d, t - .02), (-w * .4, d, t), (w * .4, d, t), (w * .8, d, t - .02), (w, d, t - .10), (w, d, 3.45)] for d, w, t in ((.40, .30, 3.70), (.50, .40, 3.79), (.90, .42, 3.75), (1.30, .40, 3.68), (1.70, .34, 3.60), (2.05, .20, 3.52))], "verde", "dog", FUS, zona=lados("dog"))
    R = [[(a * math.cos(w), (f if math.sin(w) < 0 else .44) * math.sin(w), h) for w in (2 * math.pi * k / 28 for k in range(28))] for h, a, f in ((3.42, .70, 1.32), (3.55, .62, 1.06), (3.68, .54, .80), (3.78, .47, .58), (3.86, .40, .42), (3.885, .37, .385))]
    loft(S, R, "verde", "cue", FUS, fin=False, zona=lados("cue", .6)); B = R[-1]
    for a, b in zip(B, B[1:] + B[:1]): cara(S, [a, b, (0, 0, 3.86)], "hueco", (0, 0, 3), "cue_t")
# escapes: d, centro x, semiancho, borde de fuera y de dentro, fondo
ESC = [(2.18, .80, .06, 3.40, 3.39, 3.31), (2.26, .80, .17, 3.44, 3.425, 3.24), (2.42, .81, .235, 3.485, 3.46, 3.17), (2.70, .82, .265, 3.525, 3.49, 3.09), (2.98, .82, .255, 3.53, 3.49, 3.07), (3.22, .79, .205, 3.50, 3.47, 3.10), (3.42, .74, .125, 3.44, 3.42, 3.20), (3.55, .69, .025, 3.38, 3.37, 3.32)]
def escapes(S):
    for sx, q in ((1, "i"), (-1, "d")):
        F, I = [], []
        for d, x, w, o, i, b in suave(ESC, .10):
            X = lambda f: sx * (x + w * f); m = lambda f: (o + i) / 2 + (o - i) / 2 * f
            F.append([(X(1), d, o), (X(1.02), d, b + (o - b) * .72), (X(.86), d, b + (o - b) * .38), (X(.5), d, b + (o - b) * .10), (X(0), d, b), (X(-.5), d, b + (i - b) * .10), (X(-.86), d, b + (i - b) * .42), (X(-1), d, i)])
            I.append([(X(1), d, o), (X(.80), d, m(.8) - .012), (X(.62), d, m(.62) - .05 - w * .22), (X(0), d, m(0) - .06 - w * .42), (X(-.62), d, m(-.62) - .05 - w * .22), (X(-.80), d, m(-.8) - .012), (X(-1), d, i)])
        c = lambda R: tuple(sum(p[k] for r in R for p in r) / sum(len(r) for r in R) for k in range(3))
        for R, kd, s, nom in ((F, "escape", 1, "esc_" + q), (I, None, -1, "esci_" + q)):
            for A, B in zip(R, R[1:]):
                for k in range(len(A) - 1):
                    P = [A[k], A[k + 1], B[k + 1], B[k]]; m = tuple(sum(p[j] for p in P) / 4 for j in range(3)); v = [sum(p[j] for p in A + B) / (2 * len(A)) for j in (0, 2)]; o = (v[0], m[1], v[1] + .03) if s > 0 else (v[0], m[1], 2.6)
                    kk = kd or ("escape" if k in (0, 5) else "ducto"); cara(S, [P[0], P[1], P[2]], kk, o, nom, FUS); cara(S, [P[0], P[2], P[3]], kk, o, nom, FUS)
def lomo(S):
    """Tunel del eje del rotor de cola sobre el puro."""
    R = [[(r * math.sin(w), d, b + (t - b) * max(0, math.cos(w)) ** .75 - (.05 if abs(w) > 1.56 else 0)) for w in (-1.571 + math.pi * k / 12 for k in range(13))] for d, r, t, b in ((3.70, .20, 2.90, 2.74), (5.5, .195, 2.89, 2.68), (7.1, .19, 2.885, 2.64), (8.2, .18, 2.865, 2.60), (8.80, .15, 2.86, 2.58))]
    piel(S, [r[::-1] for r in R], "verde", "lom", cerrado=False)
PERFIL = ((0, 0), (.02, .22), (.07, .38), (.18, .48), (.36, .50), (.62, .46), (.84, .38), (1, .30))
# altura delante y detras, borde de ataque, borde de salida, grueso, centro x
DERIVA = [(2.62, 2.30, 8.45, 9.94, .24, .0), (2.80, 2.50, 8.62, 10.02, .26, .0), (2.95, 2.75, 8.76, 10.12, .27, .01), (3.20, 3.05, 9.00, 10.215, .26, .02), (3.50, 3.40, 9.28, 10.345, .25, .03), (3.80, 3.75, 9.55, 10.47, .24, .04), (3.95, 3.95, 9.68, 10.54, .23, .05)]
def cola(S):
    R = []
    for a, b, l0, l1, t, x in DERIVA:
        L = [(l0 + (l1 - l0) * f, a + (b - a) * f, g * t) for f, g in PERFIL]; R.append([(x + g, d, h) for d, h, g in L] + [(x - g, d, h) for d, h, g in L[::-1][:-1]])
    loft(S, R, "verde", "der", COLA, zona=lambda n: "der_c" if n[1] > .8 else "der_i" if n[0] > 0 else "der_d")
    # caja del rotor de cola, a lo ancho, con la punta redonda a la derecha
    def corte(x, a, b, c, e, f): return [(x, a[0], a[1]), (x, b[0], b[1]), (x, c[0], c[1]), (x, e[0], e[1]), (x, f[0], f[1])]
    C = [(-.44, 9.78, 4.02, .06, .05), (-.42, 9.80, 4.02, .16, .11), (-.36, 9.83, 4.01, .25, .16), (-.22, 9.90, 4.01, .33, .20), (0, 9.95, 4.02, .37, .22), (.20, 9.93, 4.03, .33, .20), (.30, 9.88, 4.05, .22, .17), (.42, 9.82, 4.06, .15, .15)]
    loft(S, [disco((x, d, h), 0, (a, b), 18) for x, d, h, a, b in C], "verde", "caj", COLA, zona=lados("caj"))
    loft(S, [[(-.32, 9.95, 4.19), (.16, 9.95, 4.22), (.16, 9.95, 3.86), (-.32, 9.95, 3.84)], [(-.20, 10.45, 4.08), (.12, 10.45, 4.09), (.12, 10.45, 3.90), (-.20, 10.45, 3.88)], [(-.05, 10.64, 4.01), (.11, 10.64, 4.01), (.11, 10.64, 3.93), (-.05, 10.64, 3.93)]], "verde", "cajb", COLA, zona=lados("cajb"))
def estabilizador(S):
    R = [[(x, a + (z - a) * f, h + g * t + (k - h) * f) for f, g in P_EST] + [(x, a + (z - a) * f, h - g * t + (k - h) * f) for f, g in P_EST[::-1][1:-1]] for x, a, z, h, k, t in
         ((-.04, 8.98, 9.96, 2.14, 2.13, .13), (-.5, 9.03, 9.965, 2.175, 2.17, .125), (-1.6, 9.15, 9.985, 2.26, 2.27, .115), (-2.70, 9.265, 10.0, 2.34, 2.36, .10), (-2.77, 9.33, 9.97, 2.345, 2.36, .06))]
    loft(S, R, "gris", "est", COLA, zona=lambda n: "est" + ("_s" if n[2] > 0 else "_b"))
    tubo(S, (-.10, 9.42, 2.86), (-1.05, 9.42, 2.26), .032, "metal", 10, COLA, None, True, "mont")
P_EST = ((0, 0), (.015, .20), (.06, .36), (.16, .48), (.32, .50), (.55, .40), (.78, .24), (1, .05))
# barquillas: d, x dentro, x fuera, techo dentro y fuera, suelo
BARQ = [(.66, 1.15, 1.42, 1.02, .98, .86), (.72, 1.12, 1.60, 1.14, 1.06, .78), (.86, 1.1, 1.735, 1.27, 1.17, .73), (1.10, 1.1, 1.81, 1.38, 1.27, .70), (1.45, 1.1, 1.835, 1.43, 1.31, .69), (2.05, 1.1, 1.82, 1.44, 1.31, .69), (2.50, 1.08, 1.73, 1.42, 1.29, .72), (2.95, 1.0, 1.51, 1.36, 1.24, .84), (3.30, .92, 1.29, 1.27, 1.17, .97), (3.52, .88, 1.13, 1.19, 1.13, 1.05)]
def barquillas(S):
    for sx, n in ((1, "bar_i"), (-1, "bar_d")):
        R = []
        for d, a, b, t, u, s in suave(BARQ, .16):
            c = b - a; m = (u + s) / 2 - .05; R.append([(sx * x, d, h) for x, h in ((a, t), (a + c * .45, t - (t - u) * .35), (b - c * .16, u + .005), (b - c * .05, u - (u - m) * .25), (b, m), (b - c * .03, s + (m - s) * .35), (b - c * .15, s + .012), (b - c * .4, s), (a, s))])
        loft(S, R, "verde", n, FUS, zona=lados(n))
def rueda(S, x, d, h, r, a, bone, nom="rueda"):
    loft(S, [disco((x + e * a, d, h), 0, r * k, 20) for e, k in ((-.46, .80), (-.36, .95), (-.17, 1), (.17, 1), (.36, .95), (.46, .80))], "goma", nom, bone, fin=False, zona=lambda n: nom + ("f" if abs(n[0]) > .7 else "b"))
    for g in (-1, 1):
        A, B = disco((x + g * a * .46, d, h), 0, r * .80, 20), disco((x + g * a * .42, d, h), 0, r * .50, 20); o = (x + g * a * .32, d, h)
        for k in range(20): j = (k + 1) % 20; cara(S, [A[k], A[j], B[j], B[k]], "goma", (x, d, h), "flanco", bone); cara(S, [B[k], B[j], o], "llanta", (x, d, h), "llanta", bone)
def tren(S):
    for sx in (1, -1):
        rueda(S, sx * 1.45, 1.44, .22, .30, .20, FUS); q = lambda x, d, h: (sx * x, d, h); n = "tren%d" % sx
        tubo(S, q(1.30, 1.10, .80), q(1.30, 1.42, .24), .05, "tren", 10, FUS, .045, True, n); tubo(S, q(1.22, 1.44, .22), q(1.40, 1.44, .22), .045, "tren", 10, FUS, None, True, n); tubo(S, q(1.28, 1.62, .85), q(1.29, 1.46, .26), .035, "metal", 8, FUS, None, True, n)
        rueda(S, sx * .14, -4.28, .08, .21, .13, FUS, "ruedan")
    tubo(S, (0, -4.24, .85), (0, -4.27, .10), .045, "tren", 10, FUS, None, True, "trenm"); tubo(S, (-.10, -4.28, .08), (.10, -4.28, .08), .035, "tren", 8, FUS, None, True, "trenm")
# ----------------------------------------------------------------------------- rotores
PALAS = False
ROTOR, TILT = "First propeller01", 0.0          # hueso que gira. El mastil real se inclina 4,5 grados hacia delante, pero el juego dibuja las palas horizontales
def giro(x, d, z): return (x, d * math.cos(TILT) + z * math.sin(TILT), HR + z * math.cos(TILT) + d * math.sin(TILT))
def cabeza(S):
    R = [[giro(r * math.cos(w), r * math.sin(w), z) for w in (2 * math.pi * k / 28 for k in range(28))] for r, z in ((.60, .04), (.645, .075), (.635, .115), (.57, .165), (.45, .215), (.28, .25), (.10, .265), (.01, .267))]
    loft(S, R, "verde", "domo", ROTOR); R = [[giro(r * math.cos(w), r * math.sin(w), z) for w in (2 * math.pi * k / 20 for k in range(20))] for r, z in ((.20, -.62), (.20, -.30), (.24, -.20), (.24, .06))]
    loft(S, R, "negro", "mastil", ROTOR)
    for k in range(4):
        w = math.radians(45 + 90 * k); c, s = math.cos(w), math.sin(w); P = lambda q, e, z: giro(c * q - s * e, s * q + c * e, z)
        tubo(S, P(.15, 0, -.02), P(.80, 0, -.01), .085, "negro", 10, ROTOR, .07, True, "brazo"); tubo(S, P(.60, .13, -.03), P(.60, -.13, -.03), .055, "negro", 8, ROTOR, None, True, "brazo"); tubo(S, P(.28, .14, -.50), P(.52, .16, -.05), .022, "metal", 6, ROTOR, None, True, "brazo")
def rotor_cola(S):
    tubo(S, (.36, 9.82, 4.06), (.72, 9.82, 4.06), .10, "negro", 14, COLA, .085, True, "ccola"); tubo(S, (.72, 9.82, 4.06), (.84, 9.82, 4.06), .06, "negro", 12, COLA, .045, True, "ccola")
    for k in range(4): w = math.radians(20 + 90 * k); tubo(S, (.66, 9.82 + .05 * math.cos(w), 4.06 + .05 * math.sin(w)), (.66, 9.82 + .32 * math.cos(w), 4.06 + .32 * math.sin(w)), .045, "negro", 8, COLA, .035, True, "ccola")
class Piel:
    """Punto de la piel: rayo horizontal (x) o vertical (z) contra las caras ya hechas."""
    def __init__(self, S, pre):
        import numpy as np
        T = []
        for f in S.faces:
            if str(f["chart"]).startswith(pre): p = [m3(a) for a in f["pts"]]; T += [(p[0], p[k], p[k + 1]) for k in range(1, len(p) - 1)]
        self.T = np.array(T); self.np = np
    def corte(self, i, j, k, u0, v0):
        a, b, c = self.T[:, 0], self.T[:, 1], self.T[:, 2]; np = self.np; d = (b[:, i] - a[:, i]) * (c[:, j] - a[:, j]) - (c[:, i] - a[:, i]) * (b[:, j] - a[:, j]); ok = abs(d) > 1e-9; d = np.where(ok, d, 1)
        u = ((u0 - a[:, i]) * (c[:, j] - a[:, j]) - (c[:, i] - a[:, i]) * (v0 - a[:, j])) / d; v = ((b[:, i] - a[:, i]) * (v0 - a[:, j]) - (u0 - a[:, i]) * (b[:, j] - a[:, j])) / d
        g = ok & (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6); return (a[:, k] + u * (b[:, k] - a[:, k]) + v * (c[:, k] - a[:, k]))[g]
    def x(self, sx, d, h): X = self.corte(1, 2, 0, d, h) * sx; return (float(X.max()) * sx, d, h)
    def z(self, x, d, lado=1): Z = self.corte(0, 1, 2, x, d) * lado; return float(Z.max()) * lado
    def normal(self, sx, d, h, e=.02):
        a, b, c, f = self.x(sx, d - e, h), self.x(sx, d + e, h), self.x(sx, d, h - e), self.x(sx, d, h + e); n = sg.norm(sg.cross(sg.sub(b, a), sg.sub(f, c))); return self.x(sx, d, h), n if n[0] * sx > 0 else sg.mul(n, -1)
def bulto(S, P, sx, d, h, a, b, alto, kind, nom, n=14, caida=0):
    """Tapa abombada pegada a la piel: semiejes a (a lo largo) y b (a lo alto); caida > 0 la alarga hacia abajo en punta."""
    c, N = P.normal(sx, d, h); U = sg.norm(sg.cross((0, 0, 1), N)); V = sg.norm(sg.cross(N, U)); R = []
    for r, z in ((1, -.02), (.92, .38), (.70, .75), (.38, .95), (.02, 1)):
        L = []
        for k in range(n):
            w = 2 * math.pi * k / n; u, v = a * r * math.cos(w), b * r * math.sin(w) * (1 + (caida if math.sin(w) < 0 else 0)); L.append(tuple(c[i] + U[i] * u + V[i] * v + N[i] * (z * alto if z > 0 else z) for i in range(3)))
        R.append(L)
    loft(S, R, kind, nom, FUS, fin=False)
def caja(S, x0, x1, d0, d1, h0, h1, kind, nom, bone=None, bis=0):
    b = bis; loft(S, [[(x, d0 + g, h0 + g), (x, d1 - g, h0 + g), (x, d1 - g, h1 - g), (x, d0 + g, h1 - g)] for x, g in ((x0, 0),) + (((x1 - math.copysign(b, x1 - x0), 0),) if b else ()) + ((x1, b),)], kind, nom, bone)
def morro(S):
    # capucha del centro, con los hombros hundidos a los lados
    R = [[(x, d, h) for x, h in ((-w, b), (-w * .97, t - (t - b) * .45), (-w * .82, t - (t - b) * .16), (-w * .5, t - (t - b) * .03), (0, t), (w * .5, t - (t - b) * .03), (w * .82, t - (t - b) * .16), (w * .97, t - (t - b) * .45), (w, b))] for d, w, t, b in ((-4.62, .10, 1.93, 1.88), (-4.80, .24, 1.915, 1.72), (-4.99, .31, 1.885, 1.60), (-5.18, .325, 1.795, 1.46), (-5.32, .315, 1.725, 1.38), (-5.43, .285, 1.645, 1.355), (-5.51, .22, 1.55, 1.35), (-5.535, .15, 1.48, 1.355))]
    loft(S, R, "negro2", "capu", FUS, zona=lados("capu", .5))
    tubo(S, (.10, -5.10, 1.235), (.10, -5.49, 1.235), .10, "negro2", 16, FUS, None, False, "flir"); esfera(S, (.10, -5.49, 1.235), (.10, .065, .10), "negro2", "flir", FUS, 16, 4, 0, .5); tubo(S, (.10, -5.553, 1.235), (.10, -5.558, 1.235), .055, "lente", 12, FUS)
    esfera(S, (0, -5.02, .99), (.32, .40, .30), "negro2", "radar", FUS, 20, 12)
    for sx in (1, -1):
        q = lambda x, d, h: (sx * x, d, h); n = "_i" if sx > 0 else "_d"
        tubo(S, q(.90, -4.60, 1.42), q(.975, -4.66, 1.43), .028, "marron", 8, FUS, .024, True, "pitot"); tuberia(S, [q(.965, -4.64, 1.425), q(.985, -4.78, 1.455), q(.98, -4.95, 1.485), q(.97, -5.06, 1.50)], .021, "marron", "pitot", 8, FUS); tubo(S, q(.97, -5.06, 1.50), q(.965, -5.19, 1.525), .013, "metal", 8, FUS, .006, True, "pitot")
        loft(S, [[q(.52, -4.98, 1.62), q(.60, -4.80, 1.66), q(.70, -4.80, 1.52), q(.64, -4.98, 1.49)], [q(.60, -5.03, 1.745), q(.68, -4.86, 1.78), q(.80, -4.84, 1.60), q(.72, -5.02, 1.56)]], "negro2", "aler" + n, FUS)      # alertador laser
        # cortacables de abajo, brazos y escobillas de los limpiaparabrisas
        loft(S, [[q(x - e, -4.45, 2.0), q(x + e, -4.45, 2.0), q(x + e, -4.66, 1.88), q(x - e, -4.66, 1.88)] if z == 0 else [q(x - .01, -4.60, 2.14), q(x + .01, -4.60, 2.14), q(x + .01, -4.68, 2.12), q(x - .01, -4.68, 2.12)] for z, x, e in ((0, .50, .045), (1, .54, 0))], "negro2", "defl", FUS)
        tuberia(S, [q(.42, -4.52, 2.06), q(.36, -4.36, 2.24), q(.22, -4.06, 2.44)], .013, "negro2", "limpia", 6, FUS); tubo(S, q(.36, -4.40, 2.21), q(.12, -3.80, 2.60), .012, "negro2", 6, FUS, None, True, "limpia")
        # antena de cuchilla sobre su pedestal
        loft(S, [[q(.98, -2.90, 2.74), q(1.13, -2.90, 2.68), q(1.13, -2.40, 2.68), q(.98, -2.40, 2.74)], [q(1.03, -2.84, 2.855), q(1.13, -2.84, 2.845), q(1.13, -2.47, 2.845), q(1.03, -2.47, 2.855)]], "verde", "ped" + n, FUS)
        loft(S, [[q(x, d0, h), q(x + .02, d0 + .08, h), q(x + .012, d1, h), q(x - .012, d1, h), q(x - .02, d0 + .08, h)] for x, d0, d1, h in ((1.085, -2.80, -2.49, 2.84), (1.06, -2.775, -2.555, 3.28))], "negro2", "ant" + n, FUS)
    loft(S, [[(-.02, -3.80, 2.585), (.02, -3.80, 2.585), (.02, -3.58, 2.70), (-.02, -3.58, 2.70)], [(-.018, -3.86, 2.70), (.018, -3.86, 2.70), (.018, -3.66, 2.74), (-.018, -3.66, 2.74)], [(-.01, -4.02, 2.85), (.01, -4.02, 2.85), (.01, -3.98, 2.86), (-.01, -3.98, 2.86)]], "negro2", "cortac", FUS)
    tubo(S, (-.55, -4.17, .84), (-.55, -4.17, .73), .035, "negro2", 8, FUS); esfera(S, (-.55, -4.17, .72), (.075, .06, .075), "negro2", "faro", FUS, 12, 6); tubo(S, (-.55, -4.215, .72), (-.55, -4.238, .72), .058, "luz_b", 12, FUS)
def panza(S):
    loft(S, [[(x, d, h) for x, d in ((-.03, -3.50), (.03, -3.50), (.03, -3.36), (-.03, -3.36))] for h in (.78, .61)], "negro2", "antp", FUS); loft(S, [[(-.05, -3.60, h), (.05, -3.60, h), (.05, -3.28, h), (-.05, -3.28, h)] for h in (.62, .59)], "negro2", "antp", FUS)
    esfera(S, (0, -4.0, .70), (.09, .10, .13), "negro2", "gotap", FUS, 12, 6); caja(S, -.10, .10, -3.80, -3.66, .70, .80, "marron", "cajp", FUS); esfera(S, (-.70, 4.06, 1.25), (.12, .19, .13), "negro2", "pop", FUS, 14, 8); tubo(S, (0, 5.95, 2.04), (0, 5.95, 1.94), .06, "marron", 10, COLA, .045, True, "ganchop")
    for sx in (1, -1):
        q = lambda x, d, h: (sx * x, d, h); n = "_i" if sx > 0 else "_d"
        loft(S, [[q(x0, -.80, h0), q(x1, -.80, h0), q(x1, .56, h0), q(x0, .56, h0)] for x0, x1, h0 in ((1.12, 1.33, .76), (1.12, 1.355, .80), (1.12, 1.355, .845))], "estribo", "estr" + n, FUS)       # estribo de la puerta
        for d in (-.62, .40): tubo(S, q(.95, d - .10, .80), q(1.20, d, .80), .025, "estribo", 6, FUS, None, True, "estrb")
        tubo(S, q(1.30, -.80, .82), q(1.02, -1.25, .98), .022, "estribo", 6, FUS, None, True, "estrb")
        esfera(S, q(1.42, .82, .74), (.075, .09, .075), "negro2", "farob" + n, FUS, 12, 6); tubo(S, q(1.42, .735, .74), q(1.42, .725, .74), .055, "claro", 12, FUS)
def costados(S):
    P = Piel(S, ("fus",)); B = Piel(S, ("bar",))
    for sx in (1, -1):
        q = lambda x, d, h: (sx * x, d, h); n = "_i" if sx > 0 else "_d"
        # caja de sensores y bengalas, con los cantos en bisel
        R = [[(P.x(sx, d, h)[0] + sx * z, d, h) for d, h in L] for z, L in ((-.03, [(.82, 2.01), (1.06, 2.24), (1.60, 2.24), (1.60, 1.91), (1.30, 1.79), (.85, 1.91)]), (.17, [(.95, 2.01), (1.10, 2.18), (1.55, 2.18), (1.56, 1.93), (1.30, 1.84), (.97, 1.92)]), (.235, [(1.04, 2.01), (1.13, 2.11), (1.50, 2.11), (1.50, 1.96), (1.30, 1.90), (1.05, 1.94)]))]
        loft(S, R, "verde", "sens" + n, FUS, zona=lados("sens" + n)); x = P.x(sx, 1.4, 2.05)[0] * sx
        caja(S, *(sx * v for v in (x + .10, x + .245)), 1.33, 1.46, 1.965, 2.07, "claro", "sensv" + n, FUS)
        bulto(S, P, sx, 1.52, 1.50, .12, .15, .12, "verde", "bul" + n, 14, .25)
        # lanzador de bengalas del techo, railes y tirador
        loft(S, [[q(x, d, h) for x, h in ((.92, 2.76), (1.15, 2.68), (1.19, 2.80), (1.12, 2.90), (.98, 2.90))] for d in (-2.03, -1.72)], "verde", "lanz" + n, FUS)
        for k in range(4): tubo(S, q(1.10 - .035 * (k % 2), -1.72 + .0, 2.80 + .035 * (k // 2)), q(1.10 - .035 * (k % 2), -1.655, 2.80 + .035 * (k // 2)), .016, "metal", 6, FUS)
        tubo(S, q(1.145, -2.45, 2.70), q(1.145, .95, 2.68), .022, "gris", 8, FUS, None, True, "rail"); tubo(S, q(1.175, -.72, 2.725), q(1.175, .92, 2.70), .017, "metal", 8, FUS, None, True, "rail2")
        for d in (-2.72, -1.95): tubo(S, q(.98, d + .35, 2.79), q(.98, d + .33, 2.92), .008, "negro2", 5, FUS)
        # peldaño, tirador y sondas del morro
        a = P.x(sx, -3.40, 1.25)[0]; loft(S, [[(a - sx * .02, -3.55, h), (a + sx * .085, -3.50, h), (a + sx * .085, -3.30, h), (a - sx * .02, -3.22, h)] for h in (1.235, 1.265)], "marron", "peld", FUS)
        for d, h in ((-2.72, 2.08),): b = P.x(sx, d, h)[0]; loft(S, [[(b - sx * .02, d - .10, z), (b + sx * .09, d - .07, z), (b + sx * .09, d + .07, z), (b - sx * .02, d + .10, z)] for z in (h - .02, h + .02)], "marron", "tira", FUS)
        # barquilla: luz de navegacion, baliza y su base
        a, N = B.normal(sx, 1.07, 1.08); tubo(S, a, tuple(a[k] + N[k] * .04 for k in range(3)), .035, "rojo" if sx > 0 else "luz_v", 10, FUS, .02)
        z = B.z(sx * 1.68, 2.04); tubo(S, (sx * 1.68, 2.04, z - .01), (sx * 1.68, 2.04, z + .04), .045, "verde", 12, FUS, None, True, "lampb"); esfera(S, (sx * 1.68, 2.04, z + .045), (.045, .045, .035), "blanco", "lampara", FUS, 12, 6)
        z = P.x(sx, .95, 2.35)[0]; tubo(S, (z, 2.05, 2.36), (z + sx * .04, 2.05, 2.36), .02, "metal", 8, FUS)
    # antena de barra del costado izquierdo, separada de la piel
    L = [(1.20, 4.02, 2.02), (1.12, 5.15, 2.06), (1.09, 5.42, 2.10), (1.07, 5.62, 2.27), (1.06, 5.80, 2.40), (1.02, 6.00, 2.415), (.90, 6.70, 2.40), (.78, 7.62, 2.33)]; tuberia(S, L, .018, "metal", "barra", 8, COLA)
    for k, d, h in ((0, 4.22, 1.98), (1, 5.20, 2.08), (4, 5.78, 2.30), (6, 6.62, 2.30), (7, 7.55, 2.24)): b = P.x(1, d, h); tubo(S, b, L[k], .016, "negro2", 6, COLA, None, True, "barra2"); tubo(S, b, (b[0] + .02, d, h), .045, "negro2", 8, COLA, None, True, "barra2")
    # escape de aire redondo del capo derecho
    C = Piel(S, ("cap",)); a, N = C.normal(-1, -2.04, 3.10); tubo(S, tuple(a[k] - N[k] * .03 for k in range(3)), tuple(a[k] + N[k] * .02 for k in range(3)), .145, "claro", 20, FUS, .135, False, "ojo"); tubo(S, a, tuple(a[k] + N[k] * .012 for k in range(3)), .128, "hueco", 20, FUS)
    M_ = Piel(S, ("mot",))
    for sx in (1, -1):
        for d, h, l in ((2.0, 3.16, .10), (.77, 3.30, .05), (.77, 2.90, .05)): a, N = M_.normal(sx, d, h); caja(S, a[0] - sx * .02, a[0] + sx * (.09 if l > .06 else .035), d - l, d + l * .6, h - .055, h + .055, "negro2", "scoop", FUS)
def tapa_cola(S):
    tubo(S, (-.05, 10.38, 4.05), (-.05, 10.41, 4.19), .055, "gris", 12, COLA, .05, True, "baliza"); tubo(S, (-.05, 10.41, 4.19), (-.05, 10.42, 4.27), .05, "claro", 12, COLA, None, True, "balizav"); tubo(S, (-.05, 10.42, 4.27), (-.05, 10.423, 4.29), .058, "negro2", 12, COLA)
    tubo(S, (.03, 10.02, 2.72), (.03, 10.15, 2.735), .035, "gris", 10, COLA, .05, True, "luzc"); esfera(S, (.03, 10.17, 2.737), (.05, .055, .045), "blanco", "luzcv", COLA, 12, 6)
    for x, z in ((.05, 2.10), (.05, 2.32), (.07, 3.55), (.07, 3.92), (.07, 4.0)): d = 9.86 + (z - 2.07) * .40; tubo(S, (x, d, z), (x, d + .13, z), .006, "negro2", 5, COLA)      # descargadores
    for x in (-.9, -1.7, -2.45): tubo(S, (x, 9.98, 2.19 + (-x) * .066), (x, 10.12, 2.19 + (-x) * .066), .006, "negro2", 5, COLA)
    for d, k in ((7.12, "blanco"), (6.90, "rojo"), (5.79, "blanco")): esfera(S, (0, d, 2.88), (.05, .09 if d < 6 else .05, .035), k, "luzl%d" % d, COLA, 10, 6)
    tuberia(S, [(-.10, 9.43, 3.50), (-.10, 9.36, 3.53), (-.10, 9.29, 3.42), (-.09, 9.37, 3.38)], .011, "negro2", "asac", 6, COLA)
    for z, d in ((2.60, 8.08), (2.12, 8.02)): caja(S, -.20, -.36, d - .07, d + .09, z - .05, z + .04, "negro2", "bisagra", COLA)
    tubo(S, (-.08, 9.42, 2.86), (-.16, 9.42, 2.86), .05, "negro2", 8, COLA); tubo(S, (-1.05, 9.36, 2.27), (-1.05, 9.48, 2.27), .035, "negro2", 8, COLA)
def interior(S):
    """Cabina de tropa, vista por la puerta derecha abierta."""
    f = lambda P, k, c: cara(S, P, k, c, "int" + k, FUS); a, b = -1.15, 1.45; x0, x1 = -1.0, 1.02
    f([(x0, a, 1.135), (x1, a, 1.135), (x1, b, 1.135), (x0, b, 1.135)], "suelo", (0, 0, 0)); f([(x0, a, 2.59), (x1, a, 2.59), (x1, b, 2.59), (x0, b, 2.59)], "interior", (0, 0, 4)); f([(x1, a, 1.135), (x1, b, 1.135), (x1, b, 2.59), (x1, a, 2.59)], "interior", (3, 0, 2))
    for d, o in ((a, -3), (b, 4)): f([(x0 - .1, d, 1.135), (x1, d, 1.135), (x1, d, 2.59), (x0 - .1, d, 2.59)], "interior", (0, o, 2))
    f([(.985, -.42, 1.75), (.985, .16, 1.75), (.985, .16, 2.38), (.985, -.42, 2.38)], "cristal", (3, 0, 2))
    caja(S, .55, .98, -.9, 1.3, 1.50, 1.56, "asiento", "asi", FUS); caja(S, .90, .98, -.9, 1.3, 1.56, 2.30, "asiento", "asi", FUS)
    cara(S, [(-1.0, a, 2.59), (-1.0, b, 2.59), (-1.14, b, 2.67), (-1.14, a, 2.67)], "interior", (-1.0, 0, 4), "inttecho", FUS)      # remate del techo contra el dintel
    for d in PUERTA:                                                                                 # canto del hueco
        L = [(1.135, 2.67), (1.16, 2.10), (1.275, 1.62), (1.05, 1.11)] if 0 else [(1.13, 2.66), (1.27, 1.62), (1.05, 1.10)]; s = 1 if d < 0 else -1
        for (p, h), (r, k) in zip(L, L[1:]): cara(S, [(-p, d, h), (-r, d, k), (-.95, d, k), (-.95, d, h)], "gris", (-1.1, d - s, 1.9), "canto", FUS)
    cara(S, [(-1.055, PUERTA[0], 1.10), (-1.055, PUERTA[1], 1.10), (-.95, PUERTA[1], 1.135), (-.95, PUERTA[0], 1.135)], "suelo", (-1, 0, .5), "canto", FUS)
CORR = 1.655
def puerta(S):
    """Hoja derecha, corrida hacia delante por fuera de la piel."""
    P = Piel(S, ("fus",)); d0, d1 = -2.49, -.83; ds = [d0 + (d1 - d0) * k / 6 for k in range(7)]; hs = [2.665, 2.50, 2.2, 1.9, 1.66, 1.60, 1.40, 1.135]
    X = lambda d, h: -max(-P.x(-1, d, min(h, 2.60))[0], 1.05) - .055 if h > 1.12 else 0
    G = [[(X(d, h) + (.012 if d in (d0, d1) or h in (hs[0], hs[-1]) else 0), d, h) for h in hs] for d in ds]
    for A, B in zip(G, G[1:]):
        for k in range(len(hs) - 1): cara(S, [A[k], A[k + 1], B[k + 1], B[k]], "verde", (0, A[0][1], 1.8), "hoja", FUS)
    for A, o in ((G[0], 9), (G[-1], -9)):
        for k in range(len(hs) - 1): cara(S, [A[k], A[k + 1], (A[k + 1][0] + .05, *A[k + 1][1:]), (A[k][0] + .05, *A[k][1:])], "gris", (A[k][0], o, 1.8), "canto", FUS)
    for k, o in ((0, -9), (-1, 9)):
        for A, B in zip(G, G[1:]): cara(S, [A[k], B[k], (B[k][0] + .05, *B[k][1:]), (A[k][0] + .05, *A[k][1:])], "gris", (0, 0, o), "canto", FUS)
def bultos_puerta(S):
    I, D = Piel(S, ("fus",)), Piel(S, ("hoja",))
    for sx, P, o in ((-1, D, 0), (1, I, CORR)):
        for d, h, c in ((-2.10, 2.50, .9), (-1.28, 2.50, .9), (-2.08, 1.30, -.2), (-1.20, 1.30, -.2)): bulto(S, P, sx, d + o, h, .10, .10, .055, "verde", "bp%d" % sx, 12, c)
        a = P.x(sx, -1.62 + o, 1.60)[0]; tuberia(S, [(a, -1.80 + o, 1.60), (a + sx * .05, -1.74 + o, 1.61), (a + sx * .05, -1.52 + o, 1.62), (a, -1.46 + o, 1.61)], .014, "negro2", "tirp", 6, FUS)
PUNTERIA, AFUSTE, CAIDA = math.radians(58.5), (-1.10, .0), .13                            # apunta como el fogonazo de la plantilla: 31 grados a la derecha del morro y algo hacia abajo
def en_arma(u, v, h): c, n = math.cos(PUNTERIA), math.sin(PUNTERIA); return (AFUSTE[0] - u * c + v * n, AFUSTE[1] - u * n - v * c, h)
def arma(S):
    """Ametralladora de 7,62 en su afuste, en la puerta derecha, con el tirador."""
    P = en_arma; D = lambda q, v=0, z=0: P(q, v, 1.98 + z - q * CAIDA)
    tubo(S, P(-.06, 0, 1.135), P(0, 0, 1.90), .03, "gris", 8, FUS, None, True, "afu"); tubo(S, P(0, 0, 1.86), P(0, 0, 1.94), .055, "gris", 8, FUS, None, True, "afu")
    loft(S, [[D(q, v, z) for v, z in ((-.035, -.06), (.035, -.06), (.035, .05), (-.035, .05))] for q in (-.28, .28)], "arma", "mag", FUS); tubo(S, D(.28), D(.86), .017, "arma", 8, FUS, None, True, "mag"); tubo(S, D(.28, 0, -.035), D(.62, 0, -.035), .014, "arma", 8, FUS, None, True, "mag"); tubo(S, D(.80), D(.90), .024, "arma", 8, FUS, None, True, "mag")
    loft(S, [[D(q, v, z) for v, z in ((-.02, -.05), (.02, -.05), (.02, .02), (-.02, .02))] for q in (-.50, -.28)], "arma", "mag", FUS); loft(S, [[P(u, v, z) for u, z in ((-.07, 1.78), (.07, 1.78), (.07, 1.94), (-.07, 1.94))] for v in (.05, .17)], "caja_m", "cinta", FUS)
    # tirador: piernas, torso, brazos, casco
    k = -.60; tubo(S, P(k - .02, .13, 1.14), P(k + .02, .11, 1.62), .085, "mono", 8, FUS, .095, True, "sold"); tubo(S, P(k + .22, -.16, 1.14), P(k + .20, -.15, 1.52), .075, "mono", 8, FUS, .085, True, "sold"); tubo(S, P(k + .20, -.15, 1.52), P(k, -.11, 1.62), .09, "mono", 8, FUS, .095, True, "sold")
    loft(S, [[P(k + e + a * math.cos(w), b * math.sin(w), h) for w in (2 * math.pi * q / 12 for q in range(12))] for h, a, b, e in ((1.58, .12, .19, 0), (1.72, .13, .20, 0), (1.95, .15, .225, .02), (2.10, .13, .215, .03), (2.18, .07, .11, .03))], "chaleco", "sold", FUS)
    esfera(S, P(k + .05, 0, 2.31), (.125, .125, .13), "casco", "sold", FUS, 14, 8); loft(S, [[P(k + u, v * w, z) for v, z in ((-1, 2.24), (1, 2.24), (1, 2.32), (-1, 2.32))] for u, w in ((.10, .09), (.185, .055))], "visera", "sold", FUS)
    for v in (-1, 1): tubo(S, P(k + .03, v * .21, 2.06), P(k + .10, v * .22, 1.86), .055, "mono", 8, FUS, .05, True, "sold"); tubo(S, P(k + .10, v * .22, 1.86), P(k + .20, v * .04, 1.96), .05, "mono", 8, FUS, .04, True, "sold")
PALA = [(.78, .055, .055, .07), (1.35, .07, .07, .065), (1.62, .14, .20, .06), (1.80, .27, .27, .058), (2.1, .325, .325, .056), (7.45, .325, .325, .045), (7.72, .26, .33, .038), (7.95, .12, .345, .028), (8.10, -.06, .355, .02), (8.15, -.20, .36, .012)]    # radio, cuerda por delante y por detras del eje, grueso
def palas(S):
    """Palas quietas para las vistas previas: en el mod las dibuja el juego, girando."""
    for k in range(4):
        w = math.radians(45 + 90 * k); c, s = math.cos(w), math.sin(w); P = lambda q, e, z: giro(c * q - s * e, s * q + c * e, z + .012 * q)
        R = [[P(q, a, 0), P(q, a * .55 - b * .1, g * .55), P(q, -b * .45, g * .42), P(q, -b, 0), P(q, -b * .45, -g * .35), P(q, a * .55 - b * .1, -g * .45)] for q, a, b, g in PALA]; loft(S, R, "pala", "pala%d" % k, FUS, zona=lados("pala%d" % k, 0))
        w = math.radians(20 + 90 * k); c, s = math.cos(w), math.sin(w); P = lambda q, e, z: (.66 + z, 9.82 + c * q - s * e, 4.06 + s * q + c * e)
        for A, kd in (([(.30, .04, .04, .05), (.50, .05, .05, .045), (.62, .15, .15, .035), (1.48, .16, .16, .025)], "pala_c"), ([(1.48, .16, .16, .025), (1.58, .15, .16, .02), (1.60, .11, .15, .012)], "rojo")):
            loft(S, [[P(q, a, 0), P(q, 0, g / 2), P(q, -b, 0), P(q, 0, -g / 2)] for q, a, b, g in A], kd, "pcola", COLA)
PINTADAS = {"verde", "gris", "malla"}
def reparte(S):
    G = {}
    for f in S.faces: G.setdefault(f["chart"], set()).add(f["kind"])
    for f in S.faces: k = G[f["chart"]]; c = str(f["chart"]); f["esc"] = 1.0 if "verde" in k and not c.startswith(("ped", "lanz", "lampb", "bp", "bul", "sens")) else .5 if k & PINTADAS or "verde" in k else .16
# Puntos de los efectos del juego que en la plantilla (Black Hawk) no caen donde toca en este modelo: huesos nuevos (con N al final) a los que apunta
# FX_ES_NH90.ftsxml. El rotor de cola se dibuja a 10,5 unidades del hueso, hacia su eje x: aqui, a la izquierda.
# nombre: (hueso al que sustituye, hueso del que copia la orientacion, hueso padre, (x, d, h), media vuelta)
HUESOS = {"Box02N": ("Box02B", "Box02", "Airplane tail", (.70 - 10.5 / M, 9.82, 4.06), False), "fx_MachineGunN": ("fx_MachineGunB", "fx_MachineGunB", "Fuselage", en_arma(.93, 0, 1.98 - .93 * CAIDA), False)}
def build():
    S = sg.Ship(); cuerpo(S); capo(S); lomo(S); cola(S); estabilizador(S); barquillas(S); tomas(S); escapes(S); morro(S); panza(S); costados(S); tapa_cola(S); interior(S); puerta(S); bultos_puerta(S); arma(S); tren(S); cabeza(S); rotor_cola(S)
    if PALAS: palas(S)
    reparte(S); return S
def normales(verts, corte=.80):
    G = {}
    for v in verts: G.setdefault(tuple(round(c, 2) for c in v["pos"]), []).append(v)
    for k, g in G.items():
        cc = .996 if k in DUROS else corte; N = list({tuple(round(c, 4) for c in v["normal"]) for v in g})
        for v in g: n = v["normal"]; v["_n"] = sg.norm(tuple(map(sum, zip(*[m for m in N if sg.dot(m, n) > cc])))) if len(N) > 1 else n
    for v in verts: v["normal"] = v.pop("_n")
# ----------------------------------------------------------------------------- pintura
# Manchas en (d, h) trazadas sobre las fotos llevadas a la piel del modelo. Derecha: ET-805 y ET-822. Izquierda: ET-803 (puerta cerrada) y
# ET-822. La base es el gris oscuro; encima van el verde ("v") y el marron ("m").
VERDE, MARRON, NEGRO = (137, 162, 135), (125, 93, 70), (74, 75, 79)
ROJO, AMARILLO, ROTULO = (178, 44, 46), (226, 178, 44), (40, 42, 44)
FD = [(.062, 3.62), (.303, 3.345), (.476, 3.14), (.683, 2.92), (.89, 2.81), (1.06, 2.71), (1.11, 2.59), (1.08, 2.43), (.945, 2.25), (.82, 2.02), (.82, 1.79), (.96, 1.63), (1.30, 1.59), (1.545, 1.60), (1.634, 1.48), (1.67, 1.31), (1.69, 1.07), (1.717, .3)]
FI = [(.19, 3.72), (.197, 3.61), (.314, 3.476), (.507, 3.28), (.77, 3.06), (1.128, 2.84), (1.47, 2.69), (1.624, 2.54), (1.54, 2.37), (1.197, 2.324), (.92, 2.26), (.817, 2.10), (.824, 1.89), (.955, 1.717), (1.197, 1.62), (1.54, 1.565), (1.666, 1.38), (1.638, 1.06), (1.61, .3)]
CD = [(-2.766, 2.86), (-2.61, 2.655), (-2.57, 2.38), (-2.65, 2.07), (-2.61, 1.78), (-2.73, 1.607), (-2.97, 1.57), (-3.09, 1.43), (-3.04, 1.17), (-3.02, .3)]
CI = [(-2.62, 2.96), (-2.548, 2.62), (-2.54, 2.345), (-2.47, 2.09), (-2.34, 1.78), (-2.40, 1.64), (-2.63, 1.57), (-2.666, 1.24), (-2.67, .3)]
PD = [(5.87, 3.2), (5.894, 2.82), (6.2, 2.72), (6.505, 2.667), (6.47, 2.52), (6.533, 2.41), (6.617, 2.28), (6.583, 2.144), (6.45, 2.078), (6.17, 2.11), (5.98, 2.11), (5.87, 2.01), (5.85, 1.7)]
PI = [(6.2, 3.2), (6.24, 2.87), (6.305, 2.733), (6.483, 2.61), (6.55, 2.478), (6.51, 2.339), (6.46, 2.22), (6.405, 2.04), (6.40, 1.7)]
RD = [(8.2, 3.2), (8.2, 2.733), (8.205, 2.578), (8.117, 2.456), (7.98, 2.367), (7.99, 2.178), (8.0, 1.7)]
RI = [(8.33, 3.2), (8.305, 2.817), (8.03, 2.69), (7.76, 2.61), (7.76, 2.394), (7.84, 2.228), (7.87, 1.7)]
MORRO_M = [(-5.3, .3), (-5.3, 1.27), (-5.04, 1.30), (-4.83, 1.345), (-4.61, 1.50), (-4.455, 1.62), (-4.007, 1.64), (-3.855, 1.79), (-3.44, 2.66), (-3.60, 2.70), (-3.66, 3.3), (-3.27, 3.3), (-3.24, 2.84), (-3.0, 2.80)]
CAMO = {-1: {"v": [FD + [(.55, .3), (.55, 1.05), (.70, 1.2), (.72, 2.74), (-.66, 2.74), (-.56, 2.876), (-.407, 3.03), (-.40, 3.21), (-.49, 3.39), (-.593, 3.62), (-.65, 4.2), (0, 4.2)],
                   [(-1.25, 2.70), (-1.66, 2.876), (-1.90, 3.03), (-1.96, 3.21), (-1.87, 3.39), (-1.73, 3.52), (-1.70, 3.9), (-3.40, 3.9), (-3.33, 2.90), (-3.0, 2.86)] + CD + [(-2.25, .3), (-2.30, 1.05), (-2.52, 1.12), (-2.50, 2.70)],
                   [(4.0, 3.3), (4.0, 2.79), (4.2, 2.667), (4.21, 2.54), (4.06, 2.39), (4.04, 2.244), (4.17, 2.106), (4.73, 2.03), (4.92, 1.95), (5.0, 1.7)] + PD[::-1],
                   RD + [(9.05, 1.7), (9.017, 2.067), (8.906, 2.217), (8.856, 2.41), (8.92, 2.617), (9.07, 2.79), (9.22, 3.04), (9.27, 3.317), (9.405, 3.54), (9.56, 3.733), (9.66, 3.87), (9.86, 3.80), (10.0, 3.95), (9.98, 4.18), (9.98, 4.6), (9.2, 4.6)]],
             "m": [FD[::-1] + [(.0, 4.2), (1.6, 4.2), (1.593, 3.53), (1.648, 3.29), (1.68, 3.08), (1.82, 2.86), (1.92, 2.73), (2.23, 2.65), (2.58, 2.57), (2.77, 2.45), (2.83, 2.28), (2.92, 2.0), (3.06, 1.72), (3.13, 1.52), (3.17, 1.24), (3.2, .3)], PD + RD[::-1], MORRO_M + CD]},
        1: {"v": [FI + [(.23, .3), (.23, .76), (.266, 1.2), (.355, 1.407), (.314, 1.545), (.403, 1.82), (.369, 2.10), (.272, 2.30), (.286, 2.51), (.162, 2.68), (-.127, 2.786), (-.25, 3.0), (-.424, 3.24), (-.528, 3.48), (-.62, 4.2), (.10, 4.2)],
                  [(-1.70, 3.9), (-1.78, 3.52), (-1.976, 3.38), (-1.824, 3.207), (-1.56, 3.02), (-1.41, 2.86), (-1.37, 2.44), (-1.48, 2.19), (-1.48, 2.0), (-1.383, 1.74), (-1.355, 1.476), (-1.25, 1.06), (-1.18, .3)] + CI[::-1] + [(-3.0, 2.90), (-3.33, 2.90), (-3.40, 3.9)],
                  [(3.95, 3.3), (3.944, 2.87), (3.89, 2.617), (3.83, 2.394), (3.85, 2.228), (3.97, 2.117), (4.306, 2.07), (4.86, 2.04), (5.0, 1.7)] + PI[::-1],
                  RI + [(9.25, 1.7), (9.25, 2.01), (9.27, 2.22), (9.194, 2.34), (9.005, 2.506), (8.92, 2.73), (8.95, 2.95), (9.083, 3.117), (9.333, 3.27), (9.483, 3.45), (9.555, 3.706), (9.60, 3.86), (9.86, 3.80), (10.0, 3.95), (9.98, 4.18), (9.98, 4.6), (9.2, 4.6)]],
            "m": [FI[::-1] + [(.12, 4.2), (1.76, 4.2), (1.783, 3.51), (1.817, 3.2), (1.83, 2.99), (1.92, 2.79), (2.507, 2.71), (2.66, 2.517), (2.70, 2.07), (2.783, 1.76), (3.0, 1.586), (3.335, 1.46), (3.68, 1.345), (3.955, 1.276), (4.0, .3)], PI + RI[::-1], MORRO_M + CI]}}
HOJA_V = [(-.7, 2.9), (-1.79, 2.9), (-1.79, 2.67), (-1.66, 2.45), (-1.80, 2.2), (-1.87, 1.9), (-1.80, 1.62), (-1.54, 1.57), (-1.50, 1.45), (-1.545, 1.345), (-1.62, 1.15), (-1.66, .9), (-.7, .9)]
LISAS = (("domo", MARRON), ("cue", VERDE), ("toma", MARRON), ("est", (84, 85, 88)), ("ped", MARRON), ("lanz", VERDE), ("bul", VERDE), ("sens", MARRON), ("lampb", MARRON))       # piezas de un solo tono
class Mancha:
    """Distancia con signo (+ dentro) a un grupo de contornos suavizados, en una rejilla que se lee con interpolacion."""
    PASO = .02
    def __init__(self, Ps, u0, u1, v0, v1):
        import numpy as np
        self.np, self.u0, self.v0 = np, u0, v0; U, V = np.meshgrid(np.arange(u0, u1, self.PASO), np.arange(v0, v1, self.PASO)); F = np.full(U.shape, -9.0)
        for P in Ps:
            for _ in range(3): P = [q for a, b in zip(P, P[1:] + P[:1]) for q in ((a[0] * .75 + b[0] * .25, a[1] * .75 + b[1] * .25), (a[0] * .25 + b[0] * .75, a[1] * .25 + b[1] * .75))]
            F = np.maximum(F, dist(P, U, V))
        self.F = F
    def __call__(self, u, v):
        np = self.np; a = np.clip((u - self.u0) / self.PASO, 0, self.F.shape[1] - 1.001); b = np.clip((v - self.v0) / self.PASO, 0, self.F.shape[0] - 1.001); i, j = np.asarray(a).astype(int), np.asarray(b).astype(int); p, q = a - i, b - j; F = self.F
        return (F[j, i] * (1 - p) + F[j, i + 1] * p) * (1 - q) + (F[j + 1, i] * (1 - p) + F[j + 1, i + 1] * p) * q
def dist(P, U, V, cerrado=True):
    """Distancia al contorno P: con signo (+ dentro) si es cerrado; si es una linea, distancia sin signo."""
    import numpy as np
    d2 = np.full(U.shape, 1e9); den = np.zeros(U.shape, bool)
    for (ax, ay), (bx, by) in zip(P, P[1:] + (P[:1] if cerrado else [])):
        ex, ey = bx - ax, by - ay; l = ex * ex + ey * ey
        if l < 1e-12: continue
        k = np.clip(((U - ax) * ex + (V - ay) * ey) / l, 0, 1); d2 = np.minimum(d2, (U - ax - k * ex) ** 2 + (V - ay - k * ey) ** 2)
        if cerrado and ay != by: den ^= ((ay > V) != (by > V)) & (U < ex * (V - ay) / (by - ay) + ax)
    return np.where(den, 1, -1) * np.sqrt(d2) if cerrado else np.sqrt(d2)
def redondea(P, r, n=4):
    """Poligono con las esquinas redondeadas."""
    out = []
    for a, b, c in zip(P[-1:] + P[:-1], P, P[1:] + P[:1]):
        u = min(.45, r / max(1e-6, math.dist(a, b))); v = min(.45, r / max(1e-6, math.dist(b, c))); p = tuple(b[k] + (a[k] - b[k]) * u for k in (0, 1)); q = tuple(b[k] + (c[k] - b[k]) * v for k in (0, 1))
        out += [tuple((1 - t) ** 2 * p[k] + 2 * t * (1 - t) * b[k] + t * t * q[k] for k in (0, 1)) for t in (j / n for j in range(n + 1))]
    return out
MANCHAS = {}
def clase(sx, d, h, hoja=False):
    import numpy as np
    if not MANCHAS:
        for s in (1, -1):
            for c in "vm": MANCHAS[s, c] = Mancha(CAMO[s][c], -6, 11, .5, 4.5)
        MANCHAS["hoja"] = Mancha([HOJA_V], -3, 0, .7, 3)
    if hoja: return "v" if MANCHAS["hoja"](np.array(d), np.array(h)) > 0 else "n"
    return "m" if MANCHAS[sx, "m"](np.array(d), np.array(h)) > 0 else "v" if MANCHAS[sx, "v"](np.array(d), np.array(h)) > 0 else "n"
# Dibujos sobre la piel. vista: "l" costado (d, h) del lado sx; "s" desde arriba (x, d); "b" desde abajo (x, d); "p" de frente (x, h)
def dibujos():
    L = []; G = (.985, 1.0)
    def pon(solo, vista, sx, P, col, ancho=None, cerrado=True): L.append(dict(solo=solo, vista=vista, sx=sx, P=[tuple(p) for p in P], col=col, ancho=ancho, cerrado=cerrado))
    def ventana(solo, vista, sx, P, r=.05, marco=.030, c1=(52, 63, 78), c2=(118, 138, 158)):
        P = redondea(P, r); cx = sum(p[0] for p in P) / len(P); cy = sum(p[1] for p in P) / len(P); e = lambda f, dx=0: [(cx + (p[0] - cx) * f + dx, cy + (p[1] - cy) * f) for p in P]
        pon(solo, vista, sx, P, c1); u0, u1 = min(p[0] for p in P), max(p[0] for p in P); v0, v1 = min(p[1] for p in P), max(p[1] for p in P); W = u1 - u0
        L.append(dict(solo=solo, vista=vista, sx=sx, P=P, col=c2, ancho=None, cerrado=True, brillo=(u0, u1, v0, v1))); pon(solo, vista, sx, P, (28, 30, 33), marco)
    def guiones(solo, sx, P, paso, ancho, hoja=False, cerrado=True):
        """Marco de trazos de rescate: claros sobre fondo oscuro y oscuros sobre el verde."""
        Q_ = P + P[:1] if cerrado else P
        for a, b in zip(Q_, Q_[1:]):
            l = math.dist(a, b); n = max(1, round(l / paso)); u = ((b[0] - a[0]) / l, (b[1] - a[1]) / l); v = (-u[1], u[0])
            for k in range(n):
                q = l * (k + .25) / n; w = l / n * .5; p = (a[0] + u[0] * q, a[1] + u[1] * q); c = (p[0] + u[0] * w / 2, p[1] + u[1] * w / 2); col = NEGRO if clase(sx, *c, hoja) == "v" else VERDE
                pon(solo, "l", sx, [(p[0] + u[0] * f * w + v[0] * g * ancho / 2, p[1] + u[1] * f * w + v[1] * g * ancho / 2) for f, g in ((0, -1), (1, -1), (1, 1), (0, 1))], col)
    f = ("fus",)
    caja_ = lambda a, b, c, d: [(a, c), (b, c), (b, d), (a, d)]
    pon(f, "s", 0, [(-.78, 2.62), (-.20, 2.62), (-.20, 7.25), (-.28, 7.25), (-.60, 5.4), (-.78, 4.4)], (66, 67, 71)); pon(f, "s", 0, [(.78, 2.62), (.20, 2.62), (.20, 7.25), (.28, 7.25), (.60, 5.4), (.78, 4.4)], (66, 67, 71))      # pasillo antideslizante
    pon(f, "s", 0, [(-.98, -3.75), (.98, -3.75), (.98, -3.20), (-.98, -3.20)], MARRON)                                      # techo de la cabina
    for sx in (1, -1):
        # ventana lateral de la cabina, ventana baja, ceja y luna
        W = [(-2.91, 2.60), (-3.50, 2.615), (-3.86, 1.79), (-3.01, 1.775)]; guiones(f, sx, [(-2.865, 2.655), (-3.505, 2.67)], .15, .06, cerrado=False); guiones(f, sx, [(-2.945, 1.72), (-3.90, 1.735)], .15, .06, cerrado=False); guiones(f, sx, [(-2.865, 2.655), (-2.955, 1.72)], .15, .06, cerrado=False)
        ventana(f, "l", sx, W, .06, .045); pon(f, "l", sx, [(-2.96, 2.20), (-3.66, 2.235)], (28, 30, 33), .032, False); pon(f, "l", sx, [(-3.27, 2.60), (-3.36, 2.22)], (28, 30, 33), .024, False)
        pon(f, "l", sx, [(-3.935, 1.765), (-3.535, 2.66)], MARRON, .038, False)
        ventana(f, "l", sx, [(-3.98, 1.585), (-4.43, 1.605), (-4.485, 1.48), (-4.455, 1.03), (-4.36, .985), (-4.12, 1.015), (-3.985, 1.36)], .06, .04, (36, 45, 56), (78, 94, 112))
        ventana(f, "s", 0, [(sx * x, d) for x, d in ((1.10, -2.86), (.88, -2.80), (.62, -3.02), (.37, -3.24), (.37, -3.55), (.70, -3.52), (.93, -3.30))], .06, .035, (44, 58, 86), (104, 130, 168))
        ventana(f, "s", 0, [(sx * x, d) for x, d in ((.86, -3.60), (.06, -3.68), (.07, -4.33), (.47, -4.285), (.84, -4.115), (1.045, -3.93))], .05, .03, (46, 62, 94), (112, 140, 180))
        # ventana de atras y tapas
        pon(f, "l", sx, redondea(caja_(2.09, 2.58, 1.69, 2.35), .07), .80, .012); ventana(f, "l", sx, caja_(2.135, 2.53, 1.735, 2.305), .05, .035)
        for a, b, c, d in ((2.36, 2.49, 2.41, 2.555), (1.905, 2.015, 1.835, 1.95)): pon(f, "l", sx, caja_(a, b, c, d), (30, 31, 33)); pon(f, "l", sx, caja_(a - .03, b + .03, c - .03, d + .03), .8, .01)
        # rejillas de la quilla, flotador, tapas y juntas
        pon(f, "l", sx, caja_(-3.84, -3.06, .84, 1.10), (50, 52, 56)); pon(f, "l", sx, caja_(-3.84, -3.06, .84, 1.10), (36, 37, 40), .012)
        for a in (-2.64, -2.48): pon(f, "l", sx, caja_(a, a + .135, .925, 1.075), (28, 29, 31)); pon(f, "l", sx, caja_(a, a + .135, .925, 1.075), .75, .012)
        for P in ([(-2.58, 1.66), (-2.58, .80)], [(-3.9, 1.70), (-3.9, .80)], [(1.05, 1.52), (1.05, 1.12)], [(3.02, 2.75), (3.05, 1.1)], [(4.45, 2.72), (4.45, 1.55)], [(5.42, 2.72), (5.42, 2.0)], [(8.02, 2.60), (8.02, 2.0)]): pon(f, "l", sx, P, .72, .014, False)
        pon(f, "l", sx, redondea(caja_(-2.93, -2.72, 1.33, 1.55), .04), .78, .010); pon(f, "l", sx, [(1.75, 1.55), (1.95, 1.55), (1.95, 1.62)], .78, .010, False)
        for d, h in ((-3.45, 1.52), (4.12, 2.55), (5.95, 2.52), (4.6, 2.60)): pon(f, "l", sx, caja_(d, d + .05, h, h + .08), .55)
        pon(f, "l", sx, caja_(.82, .90, 1.37, 1.43), (188, 36, 34))
        # capos: junta, ranuras y tomas
        for P in ([(-.36, 3.45), (-.30, 2.80)], [(1.71, 3.50), (1.83, 3.05), (1.92, 2.72)], [(-.36, 2.93), (-1.0, 2.90)]): pon(("cap", "mot", "toma"), "l", sx, P, .68, .014, False)
        for d, h, a, b in ((-1.06, 3.05, .05, .07), (-.38, 3.20, .045, .06), (.55, 3.05, .03, .03)): pon(("cap", "mot"), "l", sx, redondea(caja_(d - a, d + a, h - b, h + b), .05), (30, 31, 33))
        pon(("mot",), "s", 0, [(sx * .58, .60), (sx * 1.10, .60), (sx * 1.10, .68), (sx * .58, .68)], (34, 34, 36)); pon(("toma",), "s", 0, [(sx * .58, .60), (sx * 1.14, .60), (sx * 1.14, .67), (sx * .58, .67)], (34, 34, 36))
        for x, d in ((.78, 2.0), (.80, 1.70)): pon(("mot",), "s", 0, [(sx * (x - .07), d - .05), (sx * (x + .07), d - .05), (sx * (x + .07), d + .05), (sx * (x - .07), d + .05)], (32, 33, 35))
        pon(("mot",), "l", sx, caja_(2.30, 2.44, 2.86, 2.95), (32, 33, 35)); pon(("mot",), "l", sx, caja_(2.88, 3.0, 2.93, 3.02), (32, 33, 35))
        # barquilla
        b = ("bar_i",) if sx > 0 else ("bar_d",); pon(b, "l", sx, redondea(caja_(1.23, 1.37, .92, 1.05), .02), (30, 31, 33)); pon(b, "l", sx, caja_(1.19, 1.41, .88, 1.09), .75, .010)
        for d in (1.45, 1.98, 2.42): pon(b, "l", sx, [(d, 1.36), (d, .72)], .74, .012, False)
        # deriva: cruz de San Andres y ventana del pie
        h0, h1 = 3.455, 3.765; te = lambda h: 9.905 + (h - 2.30) * .374; A = [(te(h1) - .19, h1), (te(h1) - .02, h1), (te(h0) - .02, h0), (te(h0) - .19, h0)]; pon(("der",), "l", sx, A, (232, 233, 228))
        for p, q in ((0, 2), (1, 3)): pon(("der",), "l", sx, [A[p], A[q]], (28, 29, 31), .026, False)
        pon(("fus", "der", "lom"), "l", sx, [(8.63, 2.80), (8.37, 2.80), (8.37, 2.69), (8.62, 2.68)], (62, 66, 68)); pon(("der",), "l", sx, [(8.80, 2.95), (8.62, 2.72)], .75, .012, False)
        pon(("fus",), "l", sx, [(7.77, 2.50), (7.90, 2.52), (8.0, 2.17), (7.86, 2.15)], (32, 33, 35)) if sx < 0 else None
        pon(("fus",), "l", sx, caja_(8.21, 8.77, 2.08, 2.375), (226, 172, 40)); pon(("fus",), "l", sx, [(8.71, 2.228), (8.60, 2.285), (8.60, 2.255), (8.30, 2.255), (8.30, 2.20), (8.60, 2.20), (8.60, 2.17)], (184, 38, 36))
    # puertas: hoja izquierda cerrada, hoja derecha corrida
    I = [(-.85, 2.66), (.80, 2.66), (.80, 1.13), (-.85, 1.13)]; pon(f, "l", 1, redondea(I, .10), .55, .016); J = [(-.77, 2.57), (.71, 2.57), (.71, 1.21), (-.77, 1.21)]; guiones(f, 1, J, .187, .06)
    guiones(f, 1, [(-.52, 2.50), (.29, 2.50), (.29, 1.65), (-.52, 1.65)], .16, .055); ventana(f, "l", 1, caja_(-.43, .20, 1.73, 2.41), .08, .032); ventana(f, "l", 1, caja_(-1.42, -.98, 1.73, 2.38), .06, .03)
    h = ("hoja",); guiones(h, -1, [(-2.41, 2.57), (-.91, 2.57), (-.91, 1.21), (-2.41, 1.21)], .187, .06, True); guiones(h, -1, [(-1.98, 2.50), (-1.13, 2.50), (-1.13, 1.62), (-1.98, 1.62)], .16, .055, True); ventana(h, "l", -1, caja_(-1.90, -1.22, 1.71, 2.41), .08, .034)
    for solo, sx, o, m in ((f, 1, CORR, -1), (h, -1, 0, 1)):
        P = [(-2.50, 1.62), (-2.40, 1.70), (-2.40, 1.68), (-2.02, 1.68), (-2.02, 1.56), (-2.40, 1.56), (-2.40, 1.54)]; pon(solo, "l", sx, [((d + o) if sx < 0 else (-1.66 + o - (d + 1.66) * -1), z - .20) for d, z in P], (150, 156, 150), .010)
    for k in range(4):                                                                         # escotaduras de la campana del rotor, sobre cada brazo
        w = math.radians(45 + 90 * k); c, s = math.cos(w), math.sin(w); pon(("domo",), "s", 0, [(c * (.655 + .15 * math.cos(v)) - s * .19 * math.sin(v), s * (.655 + .15 * math.cos(v)) + c * .19 * math.sin(v)) for v in (2 * math.pi * j / 20 for j in range(20))], (30, 31, 33))
    pon(f, "s", 0, [(0, -3.64), (0, -4.40)], MARRON, .085, False)                                                              # montante central del parabrisas
    # reja del capo de delante
    R = [(.02 + .34 * math.cos(2 * math.pi * k / 24), -2.665 + .225 * math.sin(2 * math.pi * k / 24)) for k in range(24)]; pon(("cap",), "s", 0, R, (92, 92, 88)); pon(("cap",), "s", 0, R, (196, 198, 192), .022)
    for x in (-.16, .02, .20): pon(("cap",), "s", 0, [(x, -2.88), (x, -2.45)], (206, 208, 202), .018, False)
    for d in (-2.74, -2.60): pon(("cap",), "s", 0, [(-.30, d), (.34, d)], (206, 208, 202), .018, False)
    # techo de los motores: chapas antideslizantes y linea de los capos
    for P in ([(.55, 2.05), (-.12, 2.08), (-.62, 2.0), (-.66, 2.36), (-.62, 3.0), (-.44, 2.32), (.02, 2.30), (.40, 2.95), (.60, 2.95)],): pon(("mot",), "s", 0, P, (62, 63, 67))
    pon(("mot", "dog"), "s", 0, [(-.95, 1.72), (0, 1.99), (.95, 1.72)], .62, .014, False)
    return L
def pinta(base, charts, density, to_px, K):
    """Color de cada pixel segun el punto del helicoptero que le toca: camuflaje, dibujos, hollin y uso. En los costados manda la mancha de su lado;
    en el lomo y la panza se pasa poco a poco de la de un lado a la del otro."""
    import numpy as np
    clase(1, 0, 1); V, R, N = (np.array(c, np.float32) for c in (VERDE, MARRON, NEGRO)); A = np.asarray(base).astype(np.float32).copy(); w = 1.0 / (density * M * K); DB = dibujos(); lonja = lambda C, f, col, e: C + np.clip(f / e + .5, 0, 1)[:, None] * (col - C)
    caj = np.array([[min(p[k] for p in D["P"]) - (D["ancho"] or 0) for k in (0, 1)] + [max(p[k] for p in D["P"]) + (D["ancho"] or 0) for k in (0, 1)] for D in DB])
    for c in charts:
        fs = [f for f in c["faces"] if f["kind"] == "verde"]
        if not fs: continue
        key = str(c["key"]); lisa = next((col for k, col in LISAS if key.startswith(k)), None); n0 = sg.cross(c["R"], c["U"]); k = density * c["k"] * K; e = max(.012, 1.2 * w / c["k"]); e2 = max(.004, 1.0 * w / c["k"]); mios = [i for i, D in enumerate(DB) if key.startswith(D["solo"])]
        xs = [p[0] - X0 for f in c["faces"] for p in f["pts"]]; ancho = None
        if min(xs) < -.4 and max(xs) > .4:
            B = {}
            for f in c["faces"]:
                P = [m3(p) for p in f["pts"]]
                for a, b in zip(P, P[1:] + P[:1]):
                    for q in range(6): s = a[1] + (b[1] - a[1]) * q / 5; g = round(s * 10); B[g] = max(B.get(g, 0), abs(a[0] + (b[0] - a[0]) * q / 5))
            ks = sorted(B); ancho = lambda s: np.maximum(np.interp(s * 10, ks, [B[g] for g in ks]), .02)
        for f in fs:
            P = [tuple(v * K for v in to_px(c, p)) for p in f["pts"]]; x0, y0 = [int(min(p[i] for p in P)) - 4 for i in (0, 1)]; x1, y1 = [int(max(p[i] for p in P)) + 5 for i in (0, 1)]
            x0, y0, x1, y1 = max(0, x0), max(0, y0), min(base.width, x1), min(base.height, y1); m = Image.new("L", (x1 - x0, y1 - y0), 0); d = ImageDraw.Draw(m); T = [(a - x0, b - y0) for a, b in P]; d.polygon(T, fill=255); d.line(T + T[:1], fill=255, width=5)
            if max(x1 - x0, y1 - y0) < 16: d.rectangle((0, 0, x1, y1), fill=255)
            yy, xx = np.nonzero(np.asarray(m)); n = f["n"]; nn = sg.dot(n, n0); ru = (xx + x0 + .5 - c["px"] * K) / k + c["x0"]; uu = c["y1"] - (yy + y0 + .5 - c["py"] * K) / k
            if abs(nn) > .08: ww = (sg.dot(n, f["pts"][0]) - ru * sg.dot(n, c["R"]) - uu * sg.dot(n, c["U"])) / nn
            else: ww = np.full(ru.shape, sum(sg.dot(p, n0) for p in f["pts"]) / len(f["pts"]))
            X, S_, H = [(ru * c["R"][i] + uu * c["U"][i] + ww * n0[i] - o) / M for i, o in ((0, X0), (1, Y0), (2, Z0))]
            t = np.clip(X / ancho(S_), -1, 1) if ancho else np.full(X.shape, 1.0 if sum(xs) > 0 else -1.0)
            if key.startswith("bp"): S_c = S_
            if lisa is not None: C = np.repeat(np.array(lisa, np.float32)[None], len(X), 0)
            elif key.startswith(("hoja", "bp-1")): C = lonja(np.repeat(N[None], len(X), 0), MANCHAS["hoja"](S_, H), V, e)
            elif key.startswith("bar"):
                C = np.repeat(R[None], len(X), 0); C = lonja(C, 1.68 - S_ + .05 * np.sin(5 * H), V, e)
                if n[2] > .5: C = lonja(C, np.minimum(np.minimum(S_ - .95 - (1.55 - abs(X)) * .3, 2.25 - S_ - (1.6 - abs(X)) * .3), 1.62 - abs(X)), N, e)
            else:
                C = np.repeat(N[None], len(X), 0)
                HH = np.full(H.shape, 2.74) if key == "lom" else H                      # el tunel del lomo: franjas de lado a lado
                for q, col in (("v", V), ("m", R)): C = lonja(C, MANCHAS[1, q](S_, HH) * (1 + t) / 2 + MANCHAS[-1, q](S_, HH) * (1 - t) / 2, col, e)
            if key.startswith("fus_b"): C = lonja(C, np.minimum(S_ + 2.75, 1.65 - S_) + .06 * np.sin(4 * X + 1), V, e)                       # la panza va en verde entre el morro y el tren
            q3 = [m3(p) for p in f["pts"]]; lo, hi = [np.array([g(p[i] for p in q3) for i in range(3)]) for g in (min, max)]; lado = 1 if n[0] > 0 else -1
            for i in mios:
                D = DB[i]; v = D["vista"]
                if v == "l" and (lado != D["sx"] or abs(n[0]) < .22) or v == "s" and n[2] < .12 or v == "b" and n[2] > -.3: continue
                a, b = (1, 2) if v == "l" else (0, 1)
                if hi[a] < caj[i, 0] or lo[a] > caj[i, 2] or hi[b] < caj[i, 1] or lo[b] > caj[i, 3]: continue
                U_, W_ = ((S_, H) if v == "l" else (X, S_)); F = dist(D["P"], U_, W_, D["cerrado"]); F = F if D["ancho"] is None else D["ancho"] / 2 - abs(F); col = D["col"]
                if D.get("brillo"):                                                      # reflejo en diagonal de los cristales
                    u0, u1, v0, v1 = D["brillo"]; p_, r_ = (U_ - u0) / (u1 - u0), (W_ - v0) / (v1 - v0); g = np.clip(1 - abs(p_ + r_ * .7 - .95) / .22, 0, 1) * .75 + np.clip(r_ - .55, 0, 1) * .5; C = C + (np.clip(F / e2 + .5, 0, 1) * g)[:, None] * (np.array(col, np.float32) - C)
                elif isinstance(col, float): C = C * (1 - np.clip(F / e2 + .5, 0, 1)[:, None] * (1 - col))
                else: C = lonja(C, F, np.array(col, np.float32), e2)
            if key.startswith("mot"): g = .5 * np.exp(-((abs(X) - .80) / .30) ** 2) * np.clip((S_ - 2.9) / .5, 0, 1); C = C + g[:, None] * (np.array((52, 50, 49), np.float32) - C)             # hollin bajo los escapes
            z = 1 + .022 * np.sin(3.1 * S_ + 4.3 * H + 1.7 * X) + .018 * np.sin(7.7 * S_ - 5.9 * H + 6.1 * X + 1) + .012 * np.sin(17 * S_ + 13 * H + 9 * X + 2)
            if abs(n[2]) < .7: z = z * (1 - .05 * np.clip(np.sin(41 * S_) * np.sin(15.3 * S_ + 1) - .35, 0, 1))
            A[yy + y0, xx + x0] = C * (z * (1 - .12 * np.clip((1.0 - H) / .4, 0, 1)))[:, None]
    base.paste(Image.fromarray(np.clip(A, 0, 255).astype(np.uint8)))
COLOURS = {"verde": VERDE, "negro": (44, 46, 49), "negro2": (56, 58, 62), "malla": (92, 92, 88), "asa": MARRON, "hueco": (26, 27, 28), "escape": (88, 87, 88), "ducto": (112, 108, 102), "marron": MARRON, "lente": (24, 30, 44), "luz_b": (250, 236, 200), "claro": (200, 202, 200), "blanco": (236, 238, 234), "rojo": (190, 34, 34), "luz_v": (40, 160, 90),
           "estribo": (52, 54, 58), "suelo": (74, 76, 78), "interior": (46, 48, 52), "cristal": (84, 104, 128), "asiento": (96, 42, 38), "arma": (30, 31, 33), "caja_m": (74, 82, 60), "mono": (104, 98, 76), "chaleco": (74, 72, 56), "casco": (52, 56, 48), "visera": (18, 20, 24),
           "gris": (84, 85, 88), "goma": (40, 40, 41), "llanta": (112, 114, 112), "tren": (152, 154, 152), "metal": (152, 154, 152), "pala": (150, 146, 128), "pala_c": (74, 74, 72)}
PLAIN, GRIME = set(COLOURS), 0.3
def extra(img, d, charts, density, to_px):
    K = 2; base = Image.new("RGB", (img.width * K, img.height * K), COLOURS["verde"]); D = ImageDraw.Draw(base)
    for c in charts:
        for f in c["faces"]:
            P = [tuple(v * K for v in to_px(c, p)) for p in f["pts"]]; D.polygon(P, fill=COLOURS[f["kind"]]); D.line(P + P[:1], fill=COLOURS[f["kind"]], width=6)
            if max(max(p[i] for p in P) - min(p[i] for p in P) for i in (0, 1)) < 6: x, y = P[0]; D.rectangle((x - 4, y - 4, x + 4, y + 4), fill=COLOURS[f["kind"]])        # caras diminutas: que no asome el fondo
    pinta(base, charts, density, to_px, K); Lz = Lienzo(base, charts, density, to_px, K)
    for sx, q in ((1, "i"), (-1, "d")):
        for a in range(7):                                                                 # malla de las tomas
            x = sx * (.56 + a * .11); Lz.linea([(x, 0, z) for z in (3.46, 3.56, 3.66, 3.76, 3.86, 3.92)], (0, 1, 0), (178, 180, 174), .014, solo="malla_" + q); Lz.linea([(x, -.3, 5), (x, .12, 5)], (0, 0, -1), (178, 180, 174), .014, solo="malla_" + q)
        for z in (3.56, 3.66, 3.76): Lz.linea([(sx * .45, 0, z), (sx * 1.3, 0, z)], (0, 1, 0), (178, 180, 174), .014, solo="malla_" + q)
        e = (-sx, 0, 0); Lz.imagen(numeral("ET", ROTULO), sx, 5.355 - sx * .305, 2.475, .205, "fus", .30); Lz.imagen(numeral(MATRICULA, ROTULO), sx, 5.355 + sx * .39, 2.475, .205, "fus", .475); Lz.escarapela((sx, 5.355, 2.482), .125, e, solo="fus")
        Lz.texto("PELIGRO", sx, 8.46, 2.315, .040, (92, 56, 30), solo="fus"); Lz.texto("DANGER", sx, 8.46, 2.138, .040, (92, 56, 30), solo="fus"); Lz.texto("NO STEP", sx, 2.72, 1.10, .045, (214, 214, 200), solo="bar")
    Lz.texto("HT.29-" + MATRICULA[1:], -1, 9.95, 3.33, .075, (46, 47, 50), solo="der"); Lz.texto("RESCUE", -1, -2.22, 1.42, .05, (170, 176, 168), solo="hoja"); Lz.texto("RESCATE", 1, -.12, 1.42, .05, (170, 176, 168), solo="fus")
    if Lz.fallos: print("    marcas sin sitio:", sorted(set(Lz.fallos)))
    img.paste(base.resize(img.size, Image.LANCZOS))
MATRICULA = "805"
TRAZOS = {"E": [[(50, 0), (0, 0), (0, 100), (50, 100)], [(0, 49), (42, 49)]], "T": [[(0, 0), (56, 0)], [(28, 0), (28, 100)]], "0": [[(12, 0), (40, 0), (52, 14), (52, 86), (40, 100), (12, 100), (0, 86), (0, 14), (12, 0)]],
          "8": [[(12, 0), (40, 0), (52, 12), (52, 38), (40, 49), (12, 49), (0, 38), (0, 12), (12, 0)], [(12, 49), (40, 49), (52, 61), (52, 88), (40, 100), (12, 100), (0, 88), (0, 61), (12, 49)]], "5": [[(50, 0), (2, 0), (0, 46), (38, 44), (52, 56), (52, 86), (38, 100), (12, 100), (0, 90)]]}
def numeral(t, col, g=15):
    """Numeral de trazo fino y esquinas cortadas, como el pintado en el puro de cola (no depende de ninguna fuente)."""
    u = 5; paso = 74; w = (paso * (len(t) - 1) + 56 + g) * u; m = Image.new("RGBA", (w, (100 + g) * u), tuple(col) + (0,)); d = ImageDraw.Draw(m); q = g * u / 2
    for i, c in enumerate(t):
        for L in TRAZOS[c]:
            P = [((x + i * paso) * u + q, y * u + q) for x, y in L]; d.line(P, fill=tuple(col) + (255,), width=int(2 * q))
            for x, y in P[1:-1]: d.ellipse((x - q, y - q, x + q, y + q), fill=tuple(col) + (255,))
    for i, c in enumerate(t):                                                                  # extremos cuadrados de los trazos horizontales y verticales
        for L in TRAZOS[c]:
            for x, y in (L[0], L[-1]):
                if c != "7" or y == 0: x, y = (x + i * paso) * u + q, y * u + q; d.rectangle((x - q, y - q, x + q, y + q), fill=tuple(col) + (255,))
    return m
class Lienzo:
    """Pinta en el atlas como si se mirara el helicoptero desde una vista: cada punto (x, s, h) se lleva a la piel con un rayo en la
    direccion de la vista (eje: de fuera hacia la piel) y se pasa al pixel del dibujo de textura de la cara que toca."""
    def __init__(self, lona, charts, density, to_px, K):
        import numpy as np
        self.np, self.lona, self.K, self.charts, self.D = np, lona, K, charts, ImageDraw.Draw(lona)
        self.px = lambda i, p: tuple(v * K for v in to_px(charts[i], Q(*p)))
        tri, nor, cid = [], [], []
        for i, c in enumerate(charts):
            for f in c["faces"]:
                P = [((p[0] - X0) / M, (p[1] - Y0) / M, (p[2] - Z0) / M) for p in f["pts"]]
                for k in range(1, len(P) - 1): tri.append((P[0], P[k], P[k + 1])); nor.append(f["n"]); cid.append(i)
        self.T, self.N, self.C = np.array(tri), np.array(nor), np.array(cid); self.mascaras = {}; self.fallos = []; self.fondo = lona.copy()
        self.u = density * M * K                                                    # pixeles de la lona por metro
    def piel(self, P, eje, minimo=.30, solo=None):
        np = self.np; P = np.asarray(P, float); e = np.asarray(eje, float); e /= np.linalg.norm(e)
        sel = (self.N @ -e) > minimo
        if solo: sel &= np.array([str(self.charts[c]["key"]).startswith(solo) for c in self.C])   # solo las piezas de ese nombre
        T, C = self.T[sel], self.C[sel]
        v0, e1, e2 = T[:, 0], T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]; hh = np.cross(e, e2); a = (e1 * hh).sum(1)
        ok = np.abs(a) > 1e-12; f = 1 / np.where(ok, a, 1); O = P - e * 8.0
        out, cc = np.full(P.shape, np.nan), np.full(len(P), -1)
        for i in range(0, len(P), 48):
            o = O[i:i + 48]; s = o[:, None, :] - v0[None]; u = f[None] * (s * hh[None]).sum(2); q = np.cross(s, e1[None])
            v = f[None] * (q @ e); t = f[None] * (q * e2[None]).sum(2)
            hit = ok[None] & (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6) & (t > 0); t = np.where(hit, t, np.inf)
            j = t.argmin(1); tt = t[np.arange(len(j)), j]; g = np.isfinite(tt)
            out[i:i + 48][g] = o[g] + e * tt[g, None]; cc[i:i + 48][g] = C[j[g]]
        return out, cc
    def denso(self, P, paso=.02, cerrado=False):
        P = list(P) + ([P[0]] if cerrado else []); out = [P[0]]
        for a, b in zip(P, P[1:]):
            n = max(1, int(math.dist(a, b) / paso)); out += [tuple(a[i] + (b[i] - a[i]) * k / n for i in range(3)) for k in range(1, n + 1)]
        return out
    def linea(self, P, eje, col, ancho, solo=None):
        Q3, C = self.piel(self.denso(P), eje, solo=solo)
        w = max(1, int(round(ancho * self.u))); tramo = []
        def suelta():
            if len(tramo) > 1:
                i = tramo[0][0]; pts = [self.px(i, p) for _, p in tramo]
                if not isinstance(col, float): self.D.line(pts, fill=col, width=w)
                else:                                                                      # a trozos, para seguir los cambios de tono
                    for k in range(0, len(pts) - 1, 6): q = pts[k:k + 7]; self.D.line(q, fill=self.tono(q[len(q) // 2], col), width=w)
        for p, c in zip(Q3, C):
            if c < 0 or (tramo and tramo[-1][0] != c): suelta(); tramo = []
            if c >= 0: tramo.append((c, p))
        suelta()
    def tono(self, q, g):
        x, y = int(q[0]), int(q[1]); x = min(max(x, 0), self.lona.width - 1); y = min(max(y, 0), self.lona.height - 1)
        return tuple(int(v * g) for v in self.fondo.getpixel((x, y)))
    def mascara(self, i):
        """Mascara de las caras de un dibujo de textura (para que lo pintado no se salga de su pieza en el atlas)."""
        if i not in self.mascaras:
            c = self.charts[i]; X = [[self.px(i, ((p[0] - X0) / M, (p[1] - Y0) / M, (p[2] - Z0) / M)) for p in f["pts"]] for f in c["faces"]]
            x0, y0 = [int(min(p[k] for P in X for p in P)) - 2 for k in (0, 1)]; x1, y1 = [int(max(p[k] for P in X for p in P)) + 3 for k in (0, 1)]
            m = Image.new("L", (x1 - x0, y1 - y0), 0); e = ImageDraw.Draw(m)
            for P in X: e.polygon([(a - x0, b - y0) for a, b in P], fill=255)
            self.mascaras[i] = (x0, y0, m)
        return self.mascaras[i]
    def pega(self, i, capa, x0, y0, col):
        """Pega 'capa' (mascara L, esquina x0, y0) con el color 'col', recortada a las caras del dibujo i."""
        mx, my, m = self.mascara(i); np = self.np
        a = np.asarray(capa).astype(np.float32); b = np.zeros_like(a)
        X0, Y0, X1, Y1 = max(x0, mx), max(y0, my), min(x0 + capa.width, mx + m.width), min(y0 + capa.height, my + m.height)
        if X1 <= X0 or Y1 <= Y0: return
        b[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0] = np.asarray(m)[Y0 - my:Y1 - my, X0 - mx:X1 - mx]
        k = Image.fromarray((a * b / 255).astype(np.uint8)); self.lona.paste(Image.new("RGB", capa.size, col), (x0, y0), k)
    def relleno(self, i, pts, col):
        x0, y0 = int(min(p[0] for p in pts)) - 2, int(min(p[1] for p in pts)) - 2; x1, y1 = int(max(p[0] for p in pts)) + 3, int(max(p[1] for p in pts)) + 3
        m = Image.new("L", (x1 - x0, y1 - y0), 0); ImageDraw.Draw(m).polygon([(a - x0, b - y0) for a, b in pts], fill=255); self.pega(i, m, x0, y0, col)
    def poligono(self, P, eje, col, nombre="", solo=None):
        Q3, C = self.piel(self.denso(P, .015, True), eje, solo=solo); bien = [int(c) for c in C if c >= 0]
        if len(bien) < .9 * len(C): self.fallos.append(nombre or str(P[0]))
        if not bien: return
        i = max(set(bien), key=bien.count); pts = [self.px(i, p) for p, c in zip(Q3, C) if c == i]
        if isinstance(col, float): col = self.tono((sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)), col)
        if len(pts) > 2: self.relleno(i, pts, col)
    def cuadro(self, m, esq, eje, nombre, solo):
        """Lleva la imagen m (RGBA) al cuadrilatero de cuatro puntos (arriba izq., arriba der., abajo der., abajo izq., vistos desde fuera)."""
        np = self.np; Q3, C = self.piel(esq, eje, solo=solo)
        if (C < 0).any() or len(set(C.tolist())) > 1: self.fallos.append(nombre); return
        i = int(C[0]); dst = np.array([self.px(i, p) for p in Q3], np.float32); lado = max(math.dist(dst[0], dst[1]), 1) * 3
        if m.width > lado: m = m.resize((max(4, int(lado)), max(4, int(m.height * lado / m.width))), Image.LANCZOS)
        src = np.array([[0, 0], [m.width, 0], [m.width, m.height], [0, m.height]], np.float32); x0, y0 = np.floor(dst.min(0)).astype(int) - 2; x1, y1 = np.ceil(dst.max(0)).astype(int) + 3; F = 3
        Mt = persp(src, ((dst - np.array([x0, y0], np.float32)) * F).astype(np.float32)); w = Image.fromarray(deforma(np.asarray(m), Mt, (int(x1 - x0) * F, int(y1 - y0) * F)), "RGBA").convert("RGBa").resize((int(x1 - x0), int(y1 - y0)), Image.BOX).convert("RGBA")
        self.lona.paste(w.convert("RGB"), (int(x0), int(y0)), w.getchannel("A"))
    def letras(self, t, col):
        font = ImageFont.truetype(FUENTE, 160); bb = font.getbbox(t); m = Image.new("RGBA", (bb[2] - bb[0] + 4, bb[3] - bb[1] + 4), tuple(col) + (0,)); ImageDraw.Draw(m).text((2 - bb[0], 2 - bb[1]), t, fill=tuple(col) + (255,), font=font); return m
    def texto(self, t, sx, s, h, alto, col, ancho=None, solo=None, giro=0):
        """Letrero en el costado sx, centrado en (s, h) y derecho para quien mira desde fuera."""
        m = self.letras(t, col); a = (ancho or alto * m.width / m.height) / 2; b = alto / 2; self.cuadro(m, [(sx, s - sx * a, h + b), (sx, s + sx * a, h + b), (sx, s + sx * a, h - b), (sx, s - sx * a, h - b)], (-sx, 0, 0), t, solo)
    def imagen(self, m, sx, s, h, alto, solo=None, ancho=None):
        a = (ancho or alto * m.width / m.height) / 2; b = alto / 2; self.cuadro(m, [(sx, s - sx * a, h + b), (sx, s + sx * a, h + b), (sx, s + sx * a, h - b), (sx, s - sx * a, h - b)], (-sx, 0, 0), "escudo", solo)
    def circulo(self, c, r, plano, n=48):
        a, b = {"dh": (1, 2), "xd": (0, 1)}[plano]
        return [tuple(c[k] + (r[0] * math.cos(2 * math.pi * j / n) if k == a else r[1] * math.sin(2 * math.pi * j / n) if k == b else 0) for k in range(3)) for j in range(n)]
    def elipse(self, c, ra, rb, eje, col, plano="dh", solo=None): self.poligono(self.circulo(c, (ra, rb), plano), eje, col, solo=solo)
    def escarapela(self, c, r, eje, plano="dh", solo=None):
        for k, col in ((1, ROJO), (.70, AMARILLO), (.33, ROJO)): self.elipse(c, r * k, r * k, eje, col, plano, solo)

FUENTE = next((f for f in ("/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf", "/usr/share/fonts/TTF/DejaVuSansCondensed-Bold.ttf", sg.FONT) if __import__("os").path.exists(f)), sg.FONT)
def persp(src, dst):
    """Matriz 3x3 que lleva los cuatro puntos src a dst (como getPerspectiveTransform de OpenCV)."""
    import numpy as np
    A, b = [], []
    for (x, y), (u, v) in zip(src.astype(float), dst.astype(float)):
        A += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]; b += [u, v]
    return np.append(np.linalg.solve(np.array(A), np.array(b)), 1).reshape(3, 3)
def deforma(a, Mt, size):
    """Aplica la matriz Mt a la imagen a con Pillow (como warpPerspective de OpenCV; Pillow cuenta desde el borde del pixel, no desde el centro)."""
    import numpy as np
    T = lambda k: np.array([[1, 0, k], [0, 1, k], [0, 0, 1.0]])
    C = T(.5) @ np.linalg.inv(Mt) @ T(-.5); C /= C[2, 2]
    return np.asarray(Image.fromarray(a).transform(size, Image.PERSPECTIVE, tuple(C.ravel()[:8]), Image.BILINEAR))
