"""Tigre HAD-E de las FAMET (Ejercito de Tierra), para tools/shipgen.py.

Modelo nuevo, hecho de cero: sustituye la malla del Tiger de Earth 2022 y conserva su esqueleto y sus animaciones.
Todo se da en metros: x (+ = izquierda del helicoptero), s = distancia desde la punta del morro (sin el canon) y h = altura sobre el suelo.
Medidas reales: 14,08 m de largo sin canon, 15,00 m con canon, rotor de 13,00 m, 4,52 m de alas, 3,83 m de alto y 2,38 m de via.
La plantilla tiene Y arriba y el morro hacia +Z: el modelo se hace con Z arriba y el morro hacia -Y, y repaint_units.py lo gira
(ship_frame 0). La cabeza del rotor (s 5,13) cae en el hueso del rotor de la plantilla.

Ronda 1 (fase 1, fuselaje): morro, cabina, cuerpo central, carenado del rotor, capos de los motores, puro de cola, deriva y quilla.
Ronda 2 (fase 2, volumenes grandes): alas, estabilizador con sus placas, tren, visor del techo, filtros de las tomas, canon, rotor
  principal de 13 m (con PALAS = True) y rotor de cola de 2,70 m. Contornos comprobados con el plano y tres imagenes.
Ronda 10 (fase 5, montaje): el juego dibuja girando las palas de los dos rotores, asi que se quitan de la malla (PALAS); huesos propios
  para el rotor de cola, la boca del canon y los tubos de los misiles (HUESOS); vertices repetidos soldados (sg.suelda).
Ronda 9 (fase 4, pintura): camuflaje verde, marron y negro calculado pixel a pixel sobre el punto del helicoptero que le toca (CAMO: derecha
  del ET-709; izquierda, lomo y alas de las otras imagenes), marcas del ET-709, escudo del BHELA I, cruz de San Andres, letreros y hollin.
  El atlas se reparte: las piezas lisas ocupan poco y la pintura sube de 85 a 123 pixeles por metro.
Ronda 8 (fase 3, zona 6, costados y panza): caja de sensores y bengalas bajo el puro, tren con vastago, camisa, collares, tijeras y bujes,
  luces, peldanos, tiradores, tapas, antenas de la panza y faro; juntas y puertas pintadas. La antena de HF pasa al costado izquierdo.
Ronda 7 (fase 3, zona 5, armas): puntas de las alas con su carenado, alertador y luz, soportes, cuatro Spike ER en cada soporte de
  dentro y dos Mistral en cada uno de fuera (CARGA = False las quita), con la foto del primer HAD de serie (Commons, Tiger_MSPO14b).
Ronda 6 (fase 3, zona 4, lomo y motores): filtros de arena con rejilla de lamas, cuello y purga (ET-709), boca de los motores con labio,
  escapes ovalados con reborde, toma del carenado, salida de aire de detras, gotas y lamas de los capos, y cabeza del rotor completa.
Ronda 5 (fase 3, zona 3, cabina): cristales abiertos como huecos con el canto de los marcos, interior (suelos, mamparos, tableros con
  pantallas, consolas, asientos blindados), dos tripulantes con casco y visera, asas, limpiaparabrisas, cortacables, aros, tiradores y
  visor del techo giratorio con su ventana, la bola de la camara y sus montantes.
Ronda 4 (fase 3, zona 2, morro): punta redonda con su tapa negra, ventana de los sensores con dos lentes por lado, aro turquesa, cierres,
  juntas y remaches, sondas dobles, peldanos, pieza baja de encima, bandeja de la panza, torreta (bloque con muesca, escudos, motor,
  cilindros y cables) y canon con su cuna, carenado delantero, soporte y freno de boca ranurado.
Ronda 3 (fase 3, zona 1, cola): caja de reenvio con su cono izquierdo y su brazo, cubo con horquillas, bielas y manguitos, palas con
  borde de ataque blanco, antena larga de HF con sus postes (derecha), asa, baliza, luz de cola, luces y sensores del estabilizador,
  talon en cuna con arista viva, canto de salida de la deriva en cuna, rejillas con lamas, liston izquierdo, pasamanos y palanca amarilla.
"""
import math, random
from PIL import Image, ImageDraw, ImageFont
import shipgen as sg

X0, M, MORRO, Z0 = -2.6, 32.9, -164.08, 188.0            # unidades por metro, posicion de la punta del morro y altura del suelo
FUS, COLA = "Fuselage", "Airplane tail"
def Q(x, s, h): return (X0 + x * M, MORRO + s * M, Z0 + h * M)       # X0: el eje de la plantilla (y del rotor) esta en x = -2,6

DUROS = set()
def clave(p): return tuple(round(c, 2) for c in Q(*p))
def cara(S, P, kind, c, chart=None, bone=None):
    """Poligono plano en metros. c: punto interior (para orientar la cara hacia fuera)."""
    P = [Q(*p) for p in P]; L = []
    for p in P:
        if not L or math.dist(p, L[-1]) > 1e-4: L.append(p)
    if len(L) > 2 and math.dist(L[0], L[-1]) < 1e-4: L.pop()
    if len(L) < 3: return
    n = sg.cross(sg.sub(L[1], L[0]), sg.sub(L[2], L[0]))
    if sg.dot(n, n) < 1e-10: return
    S.face(L, kind, Q(*c), chart=chart); s = (sum(p[1] for p in L) / len(L) - MORRO) / M
    S.faces[-1]["bone_name"] = bone or (FUS if s < 9.0 else COLA)

def tubo(S, a, b, r, kind, seg=8, bone=None, r1=None, tapas=True, chart=None):
    ax = sg.norm(tuple(q - p for p, q in zip(a, b))); u = sg.norm(sg.cross(ax, (0, 0, 1) if abs(ax[2]) < .9 else (1, 0, 0))); v = sg.cross(ax, u); r1 = r if r1 is None else r1
    A, B = [[tuple(p[i] + g * (math.cos(w) * u[i] + math.sin(w) * v[i]) for i in range(3)) for w in (2 * math.pi * k / seg for k in range(seg))] for p, g in ((a, r), (b, r1))]; c = tuple((p + q) / 2 for p, q in zip(a, b))
    for k in range(seg): cara(S, [A[k], A[(k + 1) % seg], B[(k + 1) % seg], B[k]], kind, c, chart, bone)
    if tapas: r > .004 and cara(S, A, kind, c, None, bone); r1 > .004 and cara(S, B, kind, c, None, bone)

# ----------------------------------------------------------------------------- curvas
def hermite(p0, p1, m0, m1, u):
    a, b, c, d = 2 * u ** 3 - 3 * u ** 2 + 1, u ** 3 - 2 * u ** 2 + u, 3 * u ** 2 - 2 * u ** 3, u ** 3 - u ** 2
    return tuple(a * p + b * t + c * q + d * w for p, t, q, w in zip(p0, m0, p1, m1))

def suave(E, paso):
    """Intercala estaciones (s, v1, v2, ...) con Catmull-Rom: cada valor sigue una curva suave a lo largo de s."""
    out = []
    for i in range(len(E) - 1):
        p0, p1, p2, p3 = E[max(0, i - 1)], E[i], E[i + 1], E[min(len(E) - 1, i + 2)]; m = max(1, round((p2[0] - p1[0]) / paso))
        for j in range(m):
            u = j / m; v = [p1[0] + (p2[0] - p1[0]) * u]
            for q in range(1, len(p1)):
                d = p2[0] - p1[0]; t1 = (p2[q] - p0[q]) / max(1e-6, p2[0] - p0[0]) * d; t2 = (p3[q] - p1[q]) / max(1e-6, p3[0] - p1[0]) * d
                v.append(hermite((p1[q],), (p2[q],), (t1,), (t2,), u)[0])
            out.append(tuple(v))
    return out + [E[-1]]

def media(K, vivo, pasos):
    """Media seccion (x >= 0) por los puntos clave K = [(x, h), ...] de arriba (eje) a abajo (eje). vivo[i] (0 a 1) hace arista en
    el punto i; pasos[i] = tramos entre el punto i y el siguiente. En los dos extremos la curva cruza el eje en horizontal."""
    n = len(K); ext = [(-K[1][0], K[1][1])] + list(K) + [(-K[-2][0], K[-2][1])]
    def tang(i, lado):                                  # lado -1: llegando al punto i; +1: saliendo
        c = tuple((ext[i + 2][j] - ext[i][j]) / 2 for j in range(2)); w = vivo[i]
        o = tuple(K[i][j] - K[i - 1][j] for j in range(2)) if lado < 0 else tuple(K[i + 1][j] - K[i][j] for j in range(2))
        return tuple(c[j] * (1 - w) + o[j] * w for j in range(2))
    P = [K[0]]
    for i in range(n - 1):
        m0, m1 = tang(i, 1), tang(i + 1, -1)
        for k in range(1, pasos[i] + 1): P.append(hermite(K[i], K[i + 1], m0, m1, k / pasos[i]))
    return P

def piel(S, R, kind, nom, zona=None, bone=None, cerrado=True, kinds=None):
    """Piel entre anillos de puntos (x, s, h). La normal sale del orden de los puntos (anillos en el mismo sentido); zona(n, p)
    da el dibujo de textura de cada cara; kinds(i, k) cambia el tipo de cara por tramo y punto."""
    for i, (A, B) in enumerate(zip(R, R[1:])):
        N = len(A)
        for k in range(N if cerrado else N - 1):
            j = (k + 1) % N; P = [A[k], A[j], B[j], B[k]]
            m = tuple(sum(p[q] for p in P) / 4 for q in range(3))
            n = sg.cross(tuple(B[k][q] - A[k][q] + B[j][q] - A[j][q] for q in range(3)), tuple(A[j][q] - A[k][q] + B[j][q] - B[k][q] for q in range(3)))
            l = math.sqrt(sg.dot(n, n))
            if l < 1e-9: continue
            n = tuple(v / l for v in n); c = tuple(m[q] - n[q] * .05 for q in range(3))
            cara(S, P, (kinds or (lambda i, k: None))(i, k) or kind, c, zona(n, m) if zona else nom, bone)

TRAMO = 2.6
def zona_fus(nom):
    """Dibujo de textura segun hacia donde mira la cara: lomo y panza por tramos, cada costado entero."""
    def z(n, m):
        if n[2] > .75: return "%s_s:%d" % (nom, m[1] // TRAMO)
        if n[2] < -.75: return "%s_b:%d" % (nom, m[1] // TRAMO)
        return nom + ("_i" if n[0] > 0 else "_d")
    return z
def anillo(P, s):
    """Anillo completo a partir de la media seccion [(x, h), ...] de arriba (eje) a abajo (eje)."""
    return [(-x, s, h) for x, h in P] + [(x, s, h) for x, h in P[::-1]][1:-1]
def lineal(E, paso):
    """Estaciones intercaladas en recta (paneles planos: cabina)."""
    out = []
    for a, b in zip(E, E[1:]):
        m = max(1, round((b[0] - a[0]) / paso)); out += [tuple(p + (q - p) * k / m for p, q in zip(a, b)) for k in range(m)]
    return out + [E[-1]]
def tapa(S, R, kind, nom, hacia):
    """Cierra un anillo con un abanico; hacia = -1 mira al morro, +1 a la cola."""
    c = tuple(sum(p[q] for p in R) / len(R) for q in range(3))
    for a, b in zip(R, R[1:] + R[:1]): cara(S, [a, b, c], kind, (c[0], c[1] - hacia * .5, c[2]), nom)

# ----------------------------------------------------------------------------- cuerpo
# (s, T techo, U canto del techo x h, S costado alto x h, K linea de cintura x h, L costado bajo x h, B canto de la panza x h, Bc panza)
MORRO_E = [(0.0, 1.31, .055, 1.302, .085, 1.28, .10, 1.235, .085, 1.185, .055, 1.165, 1.158),
           (.022, 1.348, .09, 1.335, .14, 1.295, .165, 1.23, .14, 1.155, .09, 1.12, 1.112),
           (.07, 1.378, .13, 1.36, .20, 1.305, .23, 1.225, .205, 1.14, .13, 1.092, 1.082),
           (.15, 1.40, .165, 1.38, .26, 1.32, .29, 1.22, .26, 1.13, .175, 1.08, 1.07),
           (.30, 1.43, .20, 1.405, .32, 1.33, .355, 1.21, .32, 1.12, .22, 1.07, 1.06),
           (.70, 1.55, .25, 1.53, .41, 1.40, .465, 1.17, .43, 1.09, .33, 1.045, 1.04),
           (1.0, 1.65, .28, 1.63, .45, 1.45, .515, 1.13, .485, 1.02, .39, .935, .93),
           (1.47, 1.81, .33, 1.79, .465, 1.47, .55, 1.08, .55, .92, .45, .745, .73)]
CABINA = [MORRO_E[-1],
          (2.05, 2.30, .35, 2.28, .47, 1.72, .55, 1.27, .55, .95, .48, .63, .60),
          (2.87, 2.44, .36, 2.42, .475, 1.95, .55, 1.54, .55, 1.0, .48, .61, .58),
          (3.83, 2.98, .36, 2.96, .48, 2.32, .55, 1.86, .55, 1.1, .48, .595, .565),
          (4.40, 2.95, .39, 2.93, .50, 2.40, .55, 2.05, .55, 1.1, .48, .585, .56),
          (4.70, 2.93, .50, 2.91, .55, 2.60, .55, 2.09, .55, 1.1, .48, .58, .555),
          (6.35, 2.89, .50, 2.87, .55, 2.60, .55, 2.05, .55, 1.1, .48, .57, .54),
          (6.80, 2.86, .50, 2.84, .55, 2.55, .55, 2.02, .55, 1.1, .48, .59, .565),
          (6.84, 2.10, .42, 2.08, .54, 2.00, .55, 1.80, .55, 1.1, .48, .59, .565)]
PURO = [CABINA[-1],
        (7.5, 2.05, .40, 2.03, .53, 1.93, .55, 1.70, .55, 1.1, .45, .63, .60),
        (8.2, 2.00, .30, 1.99, .46, 1.88, .50, 1.58, .48, 1.05, .37, .67, .64),
        (8.9, 1.97, .18, 1.955, .345, 1.79, .415, 1.46, .395, 1.03, .28, .71, .675),
        (9.21, 1.95, .13, 1.935, .305, 1.75, .38, 1.43, .36, 1.02, .24, .73, .69),
        (10.2, 1.85, .11, 1.835, .25, 1.66, .312, 1.38, .30, 1.02, .21, .785, .745),
        (11.24, 1.72, .09, 1.705, .195, 1.56, .24, 1.34, .23, 1.05, .17, .845, .805),
        (11.95, 1.70, .08, 1.685, .15, 1.54, .185, 1.33, .175, 1.07, .125, .885, .845)]
# talon: desde s 11,95 los costados se cierran en cuna, con una arista viva (foto del ET-709)
TALON = [PURO[-1], (12.35, 1.62, .04, 1.60, .08, 1.50, .105, 1.32, .10, 1.10, .07, .925, .885), (12.68, 1.40, .008, 1.39, .016, 1.35, .022, 1.24, .022, 1.08, .016, .955, .945)]
def sec(e, v, pasos):
    s, T, Ux, Uh, Sx, Sh, Kx, Kh, Lx, Lh, Bx, Bh, Bc = e
    return media([(0, T), (Ux, Uh), (Sx, Sh), (Kx, Kh), (Lx, Lh), (Bx, Bh), (0, Bc)], (0,) + v + (0,), pasos)
PASOS = (2, 3, 2, 2, 3, 2)
def viveza(s):
    """Cantos: redondos en la punta del morro, vivos en la cabina (paneles planos) y suaves en el puro."""
    def t(T):
        for (a, u), (b, w) in zip(T, T[1:]):
            if s <= b: return u + (w - u) * max(0, s - a) / (b - a)
        return T[-1][1]
    u = t([(0, 0), (.4, .55), (1.47, 1), (4.4, 1), (6.9, .8), (9.2, .35)]); k = t([(0, 0), (.4, .8), (1.47, 1), (7, .9), (9, .3)])
    b = t([(0, .2), (1.47, .6), (7, .55), (9, .2)])
    return (u, t([(0, 0), (1.47, 1), (4.4, 1), (6.9, .6), (9.2, .1)]), k, t([(0, 0), (1.47, .8), (7, .8), (9.2, .1)]), b)
def cuerpo(S):
    E = suave(MORRO_E[:2], .06)[:-1] + suave(MORRO_E[1:], .12)[:-1] + lineal(CABINA, .32)[:-1] + suave(PURO, .3)[:-1] + lineal(TALON, .37)
    R = [anillo(sec(e, viveza(e[0]), PASOS), e[0]) for e in E]
    for e, a in zip(E, R):                              # cantos vivos: linea de cintura (K) y canto del techo de la cabina (U)
        for k in ((7,) if .45 < e[0] < 6.5 else ()) + ((2,) if 1.4 < e[0] < 4.45 else ()): DUROS.update((clave(a[k]), clave(a[-k])))
    for e, a in zip(E, R):
        if abs(e[0] - 11.95) < 1e-6: DUROS.update(clave(q) for q in a if .80 < q[2] < 1.6)
    piel(S, R, "verde", "fus", zona_fus("fus")); tapa(S, R[0], "verde", "fus_d", -1); tapa(S, R[-1], "verde", "fus_d", 1)

# ----------------------------------------------------------------------------- carenado del rotor y capos de los motores
# (s, techo, canto x h, costado x h, base x h)
CARENADO = [(4.55, 3.42, .38, 3.40, .47, 3.28, .50, 2.70), (4.9, 3.45, .39, 3.43, .48, 3.30, .515, 2.70), (6.0, 3.44, .39, 3.42, .475, 3.28, .515, 2.65),
            (6.4, 3.385, .385, 3.365, .46, 3.22, .50, 2.6), (6.73, 3.29, .37, 3.27, .44, 3.12, .48, 2.55), (7.05, 3.12, .37, 3.10, .42, 2.97, .44, 2.5), (7.35, 2.905, .36, 2.89, .395, 2.80, .40, 2.45)]
def carenado(S):
    R = [anillo(media([(0, e[1]), (e[2], e[3]), (e[4], e[5]), (e[6], e[7]), (0, e[7])], (0, .3, .4, 1, 0), (2, 3, 2, 1)), e[0]) for e in suave(CARENADO, .3)]
    piel(S, R, "verde", "car", zona_fus("car")); tapa(S, R[0], "verde", "car_f", -1);
    # salida de aire de detras: canto de 4 cm, tunel oscuro y fondo
    A = R[-1]; g = lambda s: [(math.copysign(max(0, abs(p[0]) - .045), p[0]), s, min(p[2] - .010, A[0][2] - .035)) for p in A]
    B, C = g(7.35), g(7.00); loft(S, [A, B], "verde", "car_r", FUS, False, zona=lambda n: "car_r"); D = (0, 7.0, 2.62)
    for k in range(len(B)): j = (k + 1) % len(B); m = tuple((B[k][q] + C[j][q]) / 2 for q in range(3)); cara(S, [B[k], B[j], C[j], C[k]], "hueco", tuple(2 * m[q] - (0, m[1], 2.62)[q] for q in range(3)), "car_n", FUS); cara(S, [C[k], C[j], D], "hueco", (0, 6.5, 2.62), "car_o", FUS)
CAPOS = [(6.73, 2.84, .42, 2.81, .64, 2.66, .72, 2.38, .66, 2.10, .50, 1.96), (7.0, 2.83, .43, 2.80, .655, 2.65, .735, 2.37, .67, 2.09, .50, 1.95),
         (7.4, 2.725, .43, 2.715, .65, 2.59, .735, 2.33, .67, 2.06, .50, 1.93), (7.9, 2.66, .42, 2.64, .62, 2.51, .71, 2.28, .65, 2.03, .48, 1.90),
         (8.34, 2.55, .35, 2.53, .52, 2.40, .595, 2.20, .55, 1.99, .40, 1.86), (8.7, 2.40, .25, 2.37, .37, 2.26, .43, 2.10, .40, 1.93, .28, 1.82),
         (8.95, 2.24, .15, 2.21, .23, 2.12, .27, 2.00, .25, 1.88, .17, 1.80), (9.21, 1.96, .06, 1.95, .10, 1.92, .11, 1.89, .10, 1.85, .06, 1.80)]
def capos(S):
    R = [anillo(media([(0, e[1])] + [(e[i], e[i + 1]) for i in (2, 4, 6, 8, 10)] + [(0, e[11])], (0, .2, .1, .1, .1, .8, 0), (2, 2, 2, 2, 2, 1)), e[0]) for e in suave(CAPOS, .22)]
    # boca de los motores: labio redondeado, algo inclinado, y fondo oscuro metido 15 cm
    def mete(P, d, s): return [(math.copysign(max(0, abs(x) - d), x), s + (h - 2.4) * .18, 2.38 + math.copysign(max(0, abs(h - 2.38) - d), h - 2.38)) for x, _, h in P]
    L = [mete(R[0], .075, 7.02), mete(R[0], .060, 6.84), mete(R[0], .030, 6.79), mete(R[0], .008, 6.80)]; R = R[1:]
    piel(S, [L[1], L[2], L[3]] + R, "verde", "cap", zona_fus("cap"))
    c = (0, 7.02, 2.38)
    for A, B in ((L[1], L[0]),):
        for k in range(len(A)): j = (k + 1) % len(A); m = tuple((A[k][q] + B[j][q]) / 2 for q in range(3)); cara(S, [A[k], A[j], B[j], B[k]], "hueco", tuple(m[q] + (m[q] - (m[0] * .8, m[1], 2.38)[q]) for q in range(3)), "cap_n", FUS); cara(S, [B[k], B[j], c], "hueco", (0, 8, 2.38), "cap_o", FUS)
    tapa(S, R[-1], "verde", "cap_i", 1)

# ----------------------------------------------------------------------------- deriva y quilla
PERFIL = ((0, 0), (.02, .20), (.08, .36), (.20, .48), (.40, .50), (.62, .48), (.84, .42), (1, .09))      # el canto de salida es una cuna con arista
def aleta(S, E, kind, nom):
    """Aleta vertical por rebanadas (h delante, h detras, s delante, s detras, grueso)."""
    R = []
    for ha, hz, a, z, t in E:
        P = lambda f, g: (g * t, a + (z - a) * f, ha + (hz - ha) * f)
        R.append([P(f, g) for f, g in PERFIL] + [P(f, -g) for f, g in PERFIL[::-1][:-1]])
    for a in R: DUROS.update((clave(a[6]), clave(a[8])))
    if E[0][0] > E[-1][0]: R = R[::-1]
    piel(S, [r[::-1] for r in R], kind, nom, lambda n, m: nom + ("_i" if n[0] > 0 else "_d"), COLA)
    for r, dh in ((R[0], .3), (R[-1], -.3)):
        n = len(PERFIL); c = tuple(sum(p[q] for p in r) / len(r) for q in range(3))
        for k in range(n - 1): cara(S, [r[k], r[k + 1], r[-k - 2] if k < n - 2 else r[n - 1], r[-k - 1] if k else r[0]], kind, (c[0], c[1], c[2] + dh), nom + "_t%d" % (dh > 0), COLA)
DERIVA = [(1.30, 1.30, 11.50, 12.60, .18), (1.45, 1.45, 11.35, 12.84, .285), (1.70, 1.70, 11.20, 13.03, .30), (1.76, 1.76, 11.45, 13.07, .30), (1.90, 1.90, 11.62, 13.16, .295), (2.24, 2.24, 11.93, 13.37, .27), (2.86, 2.80, 12.63, 13.71, .22), (3.0, 2.90, 12.80, 13.78, .19),
          (3.36, 3.25, 13.17, 14.08, .10)]
QUILLA = [(.95, 1.0, 9.95, 12.35, .30), (.74, .84, 10.15, 12.02, .26), (.315, .44, 10.66, 11.78, .15)]
def cola(S): aleta(S, DERIVA, "verde", "der"); aleta(S, QUILLA, "verde", "qui")

# ----------------------------------------------------------------------------- fase 2: volumenes grandes
def loft(S, R, kind, nom, bone=None, fin=True, zona=None):
    """Piel entre anillos, orientada desde el centro de cada tramo (sirve para piezas convexas en cualquier direccion)."""
    ce = [tuple(sum(p[q] for p in r) / len(r) for q in range(3)) for r in R]; zona = zona or (lambda n: nom)
    def pon(P, c):
        n = sg.cross(sg.sub(P[1], P[0]), sg.sub(P[2], P[0]))
        if sg.dot(n, n) < 1e-14: n = sg.cross(sg.sub(P[2], P[0]), sg.sub(P[-1], P[0]))
        if sg.dot(n, sg.sub(tuple(sum(p[q] for p in P) / len(P) for q in range(3)), c)) < 0: n = sg.mul(n, -1)
        cara(S, P, kind, c, zona(sg.norm(n) if sg.dot(n, n) > 1e-16 else (0, 0, 1)), bone)
    for (A, B), (a, b) in zip(zip(R, R[1:]), zip(ce, ce[1:])):
        c = tuple((u + v) / 2 for u, v in zip(a, b))
        for k in range(len(A)): j = (k + 1) % len(A); pon([A[k], A[j], B[j]], c); pon([A[k], B[j], B[k]], c)
    if fin:
        for q, r, c, o in ((0, R[0], ce[0], ce[1]), (1, R[-1], ce[-1], ce[-2])):         # cada tapa, en su propio dibujo de textura
            for a, b in zip(r, r[1:] + r[:1]): cara(S, [a, b, c], kind, o, "%s_t%d" % (nom, q), bone)
def arriba_abajo(nom): return lambda n: nom + ("_s" if n[2] > 0 else "_b")
def dentro_fuera(nom): return lambda n: nom + ("_i" if n[0] > 0 else "_d")
PERFIL_ALA = ((0, 0), (.015, .16), (.06, .32), (.16, .46), (.32, .50), (.55, .38), (.78, .20), (1, .03))
def rebanada(a, z, t, n):
    """Perfil entre el borde de ataque a y el de salida z, con grueso t en la direccion n."""
    P = [tuple(a[i] + (z[i] - a[i]) * f + n[i] * g * t for i in range(3)) for f, g in PERFIL_ALA]
    return P + [tuple(a[i] + (z[i] - a[i]) * f - n[i] * g * t for i in range(3)) for f, g in PERFIL_ALA[::-1][:-1]]
def disco(c, eje, r, n=16):
    """Anillo de radio r alrededor de c, perpendicular al eje 0 (x), 1 (s) o 2 (h)."""
    a, b = [k for k in range(3) if k != eje]; r = r if isinstance(r, tuple) else (r, r); out = []
    for k in range(n):
        w = 2 * math.pi * k / n; p = list(c); p[a] += r[0] * math.cos(w); p[b] += r[1] * math.sin(w); out.append(tuple(p))
    return out

# Alas: x, s de ataque, h de ataque, s de salida, h de salida, grueso (planta y frente del plano; rotas hacia abajo en x 1,46)
ALA = [(.45, 4.40, 1.86, 5.55, 1.74, .28), (.90, 4.48, 1.86, 5.55, 1.74, .275), (1.40, 4.56, 1.85, 5.55, 1.73, .27), (1.52, 4.58, 1.83, 5.55, 1.71, .26),
       (2.12, 4.69, 1.63, 5.55, 1.55, .19), (2.24, 4.74, 1.60, 5.52, 1.53, .14), (2.26, 4.85, 1.59, 5.45, 1.54, .07)]
def alas(S):
    for sx, b, n in ((1, "wing01", "ala_i"), (-1, "wing02", "ala_d")):
        loft(S, [rebanada((sx * x, a, h), (sx * x, z, k), t, (0, 0, 1)) for x, a, h, z, k, t in ALA], "verde", n, b, zona=arriba_abajo(n))
# Estabilizador y placas de los extremos (contorno de costado del plano; abiertas unos 5 grados)
PLACA = [(12.165, 1.32), (12.18, 1.43), (12.25, 1.53), (13.15, 2.22), (13.58, 2.20), (12.69, 1.09), (12.40, 1.08), (12.28, 1.12), (12.20, 1.20)]
def estabilizador(S):
    loft(S, [rebanada((x, 12.32, 1.42), (x, 12.87, 1.42), .085, (0, 0, 1)) for x in (-1.20, -.6, 0, .6, 1.20)], "verde", "est", COLA, zona=arriba_abajo("est"))
    for sx in (1, -1):
        X = lambda s, d: (-1.17 - (s - 12.2) * .08 if sx < 0 else 1.25 - (s - 12.2) * .06) + sx * d    # las dos, giradas al mismo lado (planta)
        c = (sum(p[0] for p in PLACA) / len(PLACA), sum(p[1] for p in PLACA) / len(PLACA)); e = [(c[0] + (s - c[0]) * .93, c[1] + (h - c[1]) * .93) for s, h in PLACA]
        n = "placa_i" if sx > 0 else "placa_d"
        loft(S, [[(X(s, d), s, h) for s, h in L] for d, L in ((-.03, e), (-.012, PLACA), (.012, PLACA), (.03, e))], "verde", n, COLA, zona=lambda v: n + ("_i" if v[0] > 0 else "_d"))
def rueda(S, x, s, h, r, a, bone):
    """Neumatico con el hombro redondeado y el cubo claro algo hundido."""
    loft(S, [disco((x + d * a, s, h), 0, r * k, 20) for d, k in ((-.46, .80), (-.36, .95), (-.17, 1), (-.15, .975), (-.11, .975), (-.09, 1), (.09, 1), (.11, .975), (.15, .975), (.17, 1), (.36, .95), (.46, .80))], "goma", "rueda", bone, fin=False, zona=dentro_fuera("rueda%d" % (s * 10 + x)))
    for g in (-1, 1):
        U, V = disco((x + g * a * .46, s, h), 0, r * .80, 20), disco((x + g * a * .49, s, h), 0, r * .58, 20); W = disco((x + g * a * .44, s, h), 0, r * .44, 20)
        for k in range(20): j = (k + 1) % 20; cara(S, [U[k], U[j], V[j], V[k]], "goma", (x, s, h), "flanco", bone); cara(S, [V[k], V[j], W[j], W[k]], "goma", (x - g * a * 2, s, h), "flanco", bone)
        o = (x + g * a * .30, s, h); A = disco((x + g * a * .44, s, h), 0, r * .44, 20); B = disco(o, 0, r * .38, 20)
        for k in range(20): j = (k + 1) % 20; cara(S, [A[k], A[j], B[j], B[k]], "llanta", (x + g * a * .30, s + (A[k][1] - s) * 2, h + (A[k][2] - h) * 2), "llanta", bone); cara(S, [B[k], B[j], o], "llanta", (x, s, h), "llanta", bone)
def gota(S, c, l, r, nom):
    """Carenado en gota, alargado hacia la cola."""
    loft(S, [disco((c[0], c[1] + l * f, c[2]), 1, (r * g * .8, r * g), 10) for f, g in ((-.32, .1), (-.28, .55), (-.18, .9), (0, 1), (.2, .8), (.45, .42), (.68, .05))], "verde", nom, FUS, zona=dentro_fuera(nom))
def tren(S):
    for sx in (1, -1):
        n = "tren_%d" % sx; f = "gota_%d" % sx; q = lambda x, s, h: (sx * x, s, h)
        gota(S, q(.57, 2.90, 1.45), .62, .10, f + "a"); gota(S, q(.56, 2.87, .73), 1.0, .115, f + "b")
        # amortiguador: vastago cromado, camisa negra y collares
        a, b = (.60, 2.94, 1.42), (1.03, 3.58, .36); L = lambda u: q(*(p + (w - p) * u for p, w in zip(a, b)))
        tubo(S, L(0), L(.42), .034, "metal", 10, FUS, None, True, n); tubo(S, L(.40), L(1), .056, "tren", 12, FUS, .056, True, n)
        for u in (.40, .56, .80): tubo(S, L(u), L(u + .03), .064, "negro", 12, FUS, None, True, n + "c")
        # brazo de abajo, con su collar, el eje y las tijeras
        a2, b2 = (.55, 2.82, .70), (1.03, 3.62, .29); G = lambda u: q(*(p + (w - p) * u for p, w in zip(a2, b2)))
        tubo(S, G(0), G(.45), .066, "tren", 12, FUS, None, True, n); tubo(S, G(.43), G(1), .056, "tren", 12, FUS, .050, True, n); tubo(S, G(.42), G(.50), .076, "negro", 12, FUS, None, True, n + "c"); tubo(S, G(.90), G(1.02), .066, "negro", 12, FUS, None, True, n + "c")
        tubo(S, q(.99, 3.67, .29), q(1.30, 3.69, .29), .045, "tren", 10, FUS, None, True, n)
        m = q(.93, 3.30, .20)
        for u, v in ((G(.52), m), (m, G(.93))):
            for d in (-.022, .022): tubo(S, (u[0] + d, u[1], u[2] - .05), (v[0] + d * .4, v[1], v[2] - .02), .012, "negro", 6, FUS, None, True, n + "t")
        rueda(S, sx * 1.19, 3.69, .29, .29, .24, FUS); tubo(S, q(1.27, 3.69, .29), q(1.305, 3.69, .29), .038, "claro", 10, FUS, None, True, n + "b"); tubo(S, q(1.30, 3.69, .29), q(1.31, 3.69, .29), .014, "negro", 8, FUS, None, True, n + "b")
        for k in range(6): w = math.pi * k / 3; tubo(S, q(1.215, 3.69 + .070 * math.cos(w), .29 + .070 * math.sin(w)), q(1.275, 3.69 + .070 * math.cos(w), .29 + .070 * math.sin(w)), .013, "negro", 6, FUS, None, True, n + "e")
        # luz del carenado de abajo
        boton(S, Piel(S, (f + "b",)), sx, 3.13, .735, .030, .008, "claro", "negro", "luzt" + n, 10)
    tubo(S, (0, 11.12, .42), (0, 11.24, .27), .045, "tren", 10, COLA, None, True, "tren_c")
    for x in (-.085, .085): tubo(S, (x, 11.20, .30), (x, 11.35, .17), .022, "tren", 8, COLA, None, True, "tren_c")
    tubo(S, (-.10, 11.35, .17), (.10, 11.35, .17), .022, "tren", 8, COLA, None, True, "tren_c"); tubo(S, (-.10, 11.21, .30), (.10, 11.21, .30), .03, "tren", 8, COLA, None, True, "tren_c")
    tubo(S, (.03, 11.20, .30), (.20, 11.27, .315), .014, "amarillo", 6, COLA, .020, True, "palanca")      # palanca amarilla del bloqueo
    rueda(S, 0, 11.35, .17, .17, .12, COLA)
def redondo(c, a, b, p, n=20):
    """Superelipse en el plano x-h: caja de esquinas redondas."""
    return [(c[0] + a * math.copysign(abs(math.cos(w)) ** p, math.cos(w)), c[1], c[2] + b * math.copysign(abs(math.sin(w)) ** p, math.sin(w))) for w in (2 * math.pi * (k + .5) / n for k in range(n))]
VISOR = [(2.985, .24), (3.00, .30), (3.05, .35), (3.13, .372), (3.22, .378), (3.31, .370), (3.385, .335), (3.43, .26), (3.45, .15), (3.455, .02)]     # h, radio
def visor(S):
    """Visor del techo: tambor de 75 cm sobre su base, con la ventana mirando adelante (como en la vista de proa izquierda)."""
    C = (0, 4.17); N = 32; pt = lambda w, h, r: (r * math.sin(w), C[1] - r * math.cos(w), h); ang = [2 * math.pi * k / N for k in range(N)]
    loft(S, [disco((0, C[1], h), 2, (.30, .33), 20) for h in (2.88, 2.985)], "negro", "visor_b", FUS, False, zona=dentro_fuera("visor_b"))
    W = lambda k: k % N < 5 or k % N >= N - 5                                    # columnas de la ventana: unos 56 grados a cada lado
    H0, H1 = 2, 6                                                                 # filas de la ventana (h 3,05 a 3,385)
    zona = lambda n: "vis_s" if n[2] > .75 else "vis_f" if n[1] < -.35 else "vis_t" if n[1] > .6 else dentro_fuera("vis")(n)
    for i, ((h0, r0), (h1, r1)) in enumerate(zip(VISOR, VISOR[1:])):
        for k in range(N):
            if H0 <= i < H1 and W(k): continue
            a, b = ang[k], ang[(k + 1) % N] or 2 * math.pi; P = [pt(a, h0, r0), pt(b, h0, r0), pt(b, h1, r1), pt(a, h1, r1)]; m = (a + b) / 2
            cara(S, P, "verde", (0, C[1], 3.20), zona(sg.norm((math.sin(m), -math.cos(m), (r0 - r1) / (h1 - h0)))), FUS)
    # hueco: suelo, techo, costados y fondo oscuros
    a = ang[5]; hb, ht, rb, rt = VISOR[H0][0], VISOR[H1][0], VISOR[H0][1], VISOR[H1][1]; sf = C[1] - .06
    ar = lambda h, rr: [pt(ang[k % N] if k >= 0 else ang[k % N] - 2 * math.pi, h, rr) for k in range(-5, 6)]
    for h, rr, o in ((hb, rb, -.2), (ht, rt, .2)):
        L = ar(h, rr); L = L + [(L[-1][0], sf, h), (L[0][0], sf, h)]; c = (0, C[1] - .15, h)
        for u, v in zip(L, L[1:] + L[:1]): cara(S, [u, v, c], "hueco", (0, C[1] - .15, h + o), "vis_h%d" % (o > 0), FUS)
    for sx in (1, -1):
        for i in range(H0, H1):
            (h0, r0), (h1, r1) = VISOR[i], VISOR[i + 1]; u, v = pt(sx * a, h0, r0), pt(sx * a, h1, r1); cara(S, [u, v, (v[0], sf, h1), (u[0], sf, h0)], "hueco", (u[0] + sx * .3, sf, h0), "vis_l%d" % sx, FUS)
    cara(S, [(-.33, sf, hb), (.33, sf, hb), (.33, sf, ht), (-.33, sf, ht)], "hueco", (0, sf + .3, 3.2), "vis_p", FUS)
    tubo(S, (.115, 4.12, 3.215), (.115, 4.00, 3.215), .06, "negro", 12, FUS, None, True, "vis_e")                    # soporte de la bola
    esfera(S, (.115, 3.955, 3.215), (.105, .105, .115), "blanco", "vis_o", FUS)                                       # bola de la camara
    loft(S, [redondo((-.13, s, 3.215), x, z, .5, 12) for s, x, z in ((4.12, .085, .12), (3.95, .085, .12), (3.93, .07, .10))], "verde", "vis_c", FUS); boton_f(S, (-.13, 3.928, 3.215), .050, "lente", "vis_c2")
    for x in (-.262, -.008):                                                                                           # montantes curvos delante de la ventana
        L = [(math.sqrt(max(0, rr * rr - x * x)), h) for h, rr in VISOR[H0:H1 + 1]]
        loft(S, [[(x + dx, C[1] - y + ds, h) for dx, ds in ((-.018, .004), (.018, .004), (.018, .035), (-.018, .035))] for y, h in L], "verde", "vis_m%d" % (x < -.1), FUS)
def esfera(S, c, r, kind, nom, bone=None, n=14, m=8, kinds=None):
    """Elipsoide; kinds(p) puede cambiar el material de cada cara segun su punto medio."""
    A = [[(c[0] + r[0] * math.sin(b) * math.cos(a), c[1] + r[1] * math.sin(b) * math.sin(a), c[2] + r[2] * math.cos(b)) for a in (2 * math.pi * k / n for k in range(n))] for b in (math.pi * j / m for j in range(m + 1))]
    for X, Y in zip(A, A[1:]):
        for k in range(n):
            P = [X[k], X[(k + 1) % n], Y[(k + 1) % n], Y[k]]; q = tuple(sum(p[i] for p in P) / 4 for i in range(3)); kd = kinds(q) if kinds else kind
            cara(S, P, kd, c, "%s_%s_%s" % (nom, kd, "s" if q[2] > c[2] + r[2] * .6 else "d" if q[0] < c[0] else "i"), bone)
def boton_f(S, c, r, kind, nom, n=14):
    """Lente redonda que mira al morro."""
    A, B = disco((c[0], c[1], c[2]), 1, r, n), disco((c[0], c[1] - .01, c[2]), 1, r, n); loft(S, [A, B], "negro", nom, FUS, False); cara(S, B, kind, c, nom + "_l", FUS)

# Filtros de arena de las tomas (caja con rejilla del ET-709): s arriba, s abajo, x de fuera, techo, suelo
FILTRO = [(5.06, 4.93, .56, 2.88, 2.17), (5.05, 4.92, .80, 2.87, 2.17), (5.07, 4.94, .865, 2.86, 2.18), (6.30, 6.20, .865, 2.85, 2.19), (6.42, 6.32, .82, 2.82, 2.20), (6.50, 6.42, .72, 2.79, 2.10)]
def tomas(S):
    for sx in (1, -1):
        n = "fil_i" if sx > 0 else "fil_d"; zn = lambda v, n=n: n + ("_s" if v[2] > .7 else "_b" if v[2] < -.7 else "_f" if v[1] < -.7 else "_t" if v[1] > .7 else "")
        q = lambda a, b, s1, s0, h: s0 + (s1 - s0) * (h - b) / (a - b)
        loft(S, [[(sx * x, q(t1, b, s1, s0, h), h) for x, h in ((.45, t1), (a - .05, t1), (a, t1 - .05), (a, b + .07), (a - .05, b), (.45, b))] for s1, s0, a, t1, b in FILTRO], "filtro", n, FUS, zona=zn)
        # rejilla: fondo oscuro y 17 lamas verticales
        X = lambda d: sx * (.865 + d); S0 = lambda k, h: 5.12 + k * .0655 + (h - 2.56) * .15; H0, H1 = 2.29, 2.79
        cara(S, [(X(.004), S0(-.25, H0), H0), (X(.004), S0(16.75, H0), H0), (X(.004), S0(16.75, H1), H1), (X(.004), S0(-.25, H1), H1)], "hueco", (0, 5.6, 2.5), n + "_rf", FUS)
        for k in range(18):
            a, b = k - .30, k + .02; c = (X(-.05), S0(k - .14, 2.54), 2.54); Y = [(S0(a, H0), H0), (S0(b, H0), H0), (S0(b, H1), H1), (S0(a, H1), H1)]
            cara(S, [(X(.020), s, h) for s, h in Y], "filtro", c, n + "_rl", FUS)
            for u in (0, 1): s0, s1 = Y[u][0], Y[3 - u][0]; cara(S, [(X(.020), s0, H0), (X(.020), s1, H1), (X(.002), s1, H1), (X(.002), s0, H0)], "filtro", (X(0), c[1] + 0, 2.54), n + "_rc%d" % u, FUS)
        # cuello redondo que entra en la boca del motor
        loft(S, [elipse((sx * .41, s, 2.40), (1, 0, 0), (0, 0, 1), a, b, 20) for s, a, b in ((6.40, .30, .34), (6.46, .325, .375), (6.62, .325, .38), (6.70, .305, .36), (6.74, .27, .32))], "verde", n + "c", FUS, zona=lambda v, n=n: n + "c" + ("_s" if v[2] > .8 else "_t" if v[1] > .8 else "_i" if v[0] > 0 else "_d"))
        # purga del filtro: carenado bajo la caja, tubo abierto y asa negra
        loft(S, [elipse((sx * x, s, h), (1, 0, 0), (0, 0, 1), a, b, 12) for s, x, h, a, b in ((5.20, .78, 2.18, .05, .02), (5.90, .79, 2.17, .07, .06), (6.30, .80, 2.19, .085, .085))], "filtro", n + "p", FUS, zona=dentro_fuera(n + "p"))
        tubo(S, (sx * .80, 6.28, 2.19), (sx * .80, 6.44, 2.20), .078, "filtro", 14, FUS, None, True, n + "p1"); A, B, C = [disco((sx * .80, s, 2.205), 1, rr, 14) for s, rr in ((6.43, .066), (6.66, .066), (6.66, .056))]; D = disco((sx * .80, 6.50, 2.205), 1, .05, 14)
        loft(S, [A, B], "verde", n + "p2", FUS, False, zona=dentro_fuera(n + "p2")); loft(S, [B, C], "metal", n + "p3", FUS, False)
        for k in range(14): j = (k + 1) % 14; m = tuple((C[k][w] + C[j][w]) / 2 for w in range(3)); cara(S, [C[k], C[j], D[j], D[k]], "claro", (2 * m[0] - sx * .80, 6.58, 2 * m[2] - 2.205), n + "p4", FUS); cara(S, [D[k], D[j], (sx * .80, 6.50, 2.205)], "hueco", (sx * .8, 6.3, 2.2), n + "p5", FUS)
        tuberia(S, [(sx * x, s, h) for x, s, h in ((.80, 6.36, 2.28), (.85, 6.36, 2.33), (.85, 6.53, 2.33), (.80, 6.55, 2.27))], .012, "negro", n + "pa", 6)
def prisma(S, L, x0, x1, kind, nom, bone=None):
    """Chapa de contorno L = [(s, h), ...] entre x0 y x1."""
    seis = lambda n: nom + (("_i", "_d"), ("_t", "_f"), ("_s", "_b"))[max(range(3), key=lambda k: abs(n[k]))][n[max(range(3), key=lambda k: abs(n[k]))] < 0]
    loft(S, [[(x, s, h) for s, h in L] for x in (x0, x1)], kind, nom, bone, zona=seis)
def canon(S):
    """Torreta bajo el morro y canon de 30 mm; la boca queda en s -0,92 (15,00 m de largo total). Medido en las tres imagenes."""
    G1, G2 = "Machine gun01", "Machine gun02"
    loft(S, [disco((0, .66, h), 2, r, 20) for h, r in ((1.10, .29), (1.035, .29), (1.03, .25), (.985, .25))], "negro", "torre", G1)
    # bloque de delante con su muesca, escudos de los costados y motor de elevacion
    prisma(S, [(.40, 1.0), (.82, 1.0), (.82, .74), (.52, .74), (.36, .86)], -.165, -.045, "negro", "bloq_a", G1); prisma(S, [(.40, 1.0), (.82, 1.0), (.82, .74), (.52, .74), (.36, .86)], .045, .165, "negro", "bloq_b", G1)
    prisma(S, [(.46, 1.0), (.82, 1.0), (.82, .80), (.46, .90)], -.05, .05, "negro2", "bloq_c", G1)
    E = [(.42, .99), (.62, 1.02), (.92, 1.02), (.89, .88), (.82, .62), (.77, .54), (.64, .54), (.39, .84)]
    for sx in (1, -1):
        n = "escudo%d" % sx; f = lambda d, k: [(sx * (.17 + d + (.035 if s > .6 else 0)), .64 + (s - .64) * k, .76 + (h - .76) * k) for s, h in E]
        loft(S, [f(0, .97), f(.012, 1), f(.03, 1), f(.04, .96)], "negro", n, G1, zona=dentro_fuera(n))
        tubo(S, (sx * .085, .98, 1.0), (sx * .085, .96, .60), .045, "negro2", 10, G1, None, True, "cil_t")                                    # cilindros verticales de detras
        tubo(S, (sx * .085, .975, .88), (sx * .085, .968, .74), .056, "negro", 10, G1, None, True, "cil_t")
        tubo(S, (sx * .15, .74, .56), (sx * .235, .74, .56), .038, "metal", 10, G1, None, True, "perno_t")                                     # eje de elevacion
    tubo(S, (0, .24, .755), (0, .62, .72), .080, "negro2", 16, G1, None, True, "motor_t"); tubo(S, (0, .222, .757), (0, .245, .755), .062, "negro", 14, G1, None, True, "motor_t")
    # cuna y canon, a lo largo de su eje
    A, B = (0, .80, .53), (0, -.92, 1.17); u = sg.norm(sg.sub(B, A)); w = (0, u[2], -u[1]); L = math.dist(A, B)
    P = lambda d, x=0, z=0: (x, A[1] + u[1] * d + w[1] * z, A[2] + u[2] * d + w[2] * z)
    caja = lambda d, a, z1, z0: [P(d, x, z) for x, z in ((-a, z0 + .02), (-a + .02, z0), (a - .02, z0), (a, z0 + .02), (a, z1 - .02), (a - .02, z1), (-a + .02, z1), (-a, z1 - .02))]
    zc = lambda nom: (lambda n: nom + ("_i" if n[0] > .6 else "_d" if n[0] < -.6 else "_s" if n[2] > 0 else "_b"))
    loft(S, [caja(d, a, z1, z0) for d, a, z1, z0 in ((.02, .13, .085, -.135), (.42, .13, .08, -.13), (.72, .11, .055, -.085), (.92, .07, .035, -.04))], "negro", "cuna", G2, zona=zc("cuna"))
    loft(S, [caja(d, a, z1, z0) for d, a, z1, z0 in ((-.15, .125, .07, -.12), (-.13, .14, .10, -.14), (-.02, .14, .10, -.14))], "negro", "culata", G2, zona=zc("culata"))
    loft(S, [elipse(P(d, 0, .0), (1, 0, 0), w, a, b, 14) for d, a, b in ((.60, .05, .02), (.65, .125, .055), (.74, .165, .082), (.88, .165, .085), (.98, .13, .070), (1.03, .06, .040))], "negro", "bulbo", G2, zona=zc("bulbo"))
    for x in (-.018, .018): loft(S, [[P(d, x + e, z) for d, z in ((.60, .05), (.92, .05), (.80, .155), (.73, .155))] for e in (-.012, .012)], "negro", "mira%d" % (x > 0), G2, zona=dentro_fuera("mira%d" % (x > 0)))
    tubo(S, P(.765, 0, .10), P(.765, 0, .20), .024, "metal", 8, G2, None, True, "mira_t")
    tubo(S, P(.95), P(L - .17), .026, "canon", 12, G2, .021, True, "canon")
    for k in range(4): tubo(S, P(L - .17 + k * .045), P(L - .143 + k * .045), .034, "canon", 12, G2, None, True, "bocacha")                       # freno de boca con ranuras
    tubo(S, P(L - .17), P(L), .024, "negro2", 10, G2, None, True, "bocacha_n")
    tuberia(S, [(.10, .50, .70), (.12, .40, .74), (.12, .24, .72), (.09, .16, .74)], .008, "goma", "cable_t", 6, G1)
    tuberia(S, [(-.10, .92, .62), (-.13, 1.06, .72), (-.10, 1.02, .90), (-.08, .98, .98)], .012, "goma", "cable_t2", 6, G1)

# ----------------------------------------------------------------------------- rotores
PALAS = False                                 # las palas de los dos rotores las dibuja el juego, girando (efectos HELICOPTERGUNSHIP_BLADES_01 y _02);
#                                               True las mete tambien en la malla, quietas (sirve para las imagenes)
ROTOR, HR = "First propeller01", 3.62         # hueso que gira y altura de las palas en la raiz
# Pala: radio, distancia del eje al borde de ataque y al de salida, grueso. Gira a derechas vista desde arriba (plano).
PALA = [(.30, .085, .085, .09), (1.22, .085, .085, .075), (1.50, .20, .31, .062), (2.6, .20, .31, .058), (4.0, .20, .31, .054), (5.55, .20, .31, .05), (5.95, .185, .32, .042), (6.25, .13, .335, .032), (6.42, .04, .35, .022), (6.50, -.12, .355, .012)]
BANDAS = ("amarillo", "azul", "rojo", "luz_v")                                             # color de cada pala en su raiz
def ejes_pala(k):
    w = math.radians(45 + 90 * k); R = (math.cos(w), math.sin(w), 0); T = (math.sin(w), -math.cos(w), 0)
    if sg.cross(R, T)[2] < 0: T = (-T[0], -T[1], 0)
    return R, (T if GIRO > 0 else (-T[0], -T[1], 0))
def rotor(S):
    """Cabeza del rotor: mastil, plato oscilante con sus bielas, cruz de los amortiguadores, manguitos y plato de encima; y las palas."""
    e = (0, 5.13); B = ROTOR; cu = lambda n: "cab%d" % (int((math.atan2(n[1], n[0]) + math.pi) / 1.5708) % 4); P = lambda R, T, q, d, h: (R[0] * q + T[0] * d, e[1] + R[1] * q + T[1] * d, h)
    loft(S, [disco((0, e[1], h), 2, q, 18) for h, q in ((3.30, .13), (3.60, .12))], "negro", "mastil", B, False, zona=cu)
    loft(S, [disco((0, e[1], h), 2, q, 20) for h, q in ((3.44, .20), (3.455, .245), (3.485, .245), (3.50, .20))], "metal", "oscil", B, zona=arriba_abajo("oscil"))
    loft(S, [disco((0, e[1], h), 2, q, 20) for h, q in ((3.565, .22), (3.58, .26), (3.665, .26), (3.68, .20), (3.71, .20))], "negro", "cabeza", B, zona=lambda n: "cabeza" + ("_s" if n[2] > .5 else "_b" if n[2] < -.5 else cu(n)))
    loft(S, [disco((0, e[1], h), 2, q, 28) for h, q in ((3.705, .505), (3.72, .522), (3.74, .515), (3.785, .43), (3.815, .27), (3.83, .05), (3.8305, .002))], "verde", "plato", B, False, zona=arriba_abajo("plato"))
    for k in range(28): a, b = [(.505 * math.cos(2 * math.pi * u / 28), e[1] + .505 * math.sin(2 * math.pi * u / 28), 3.705) for u in (k, k + 1)]; cara(S, [a, b, (0, e[1], 3.70)], "hueco", (0, e[1], 3.9), "plato_h", B)
    for k in range(4):
        R, T = ejes_pala(k); w = math.radians(90 * k); U = (math.cos(w), math.sin(w), 0); V = (-U[1], U[0], 0)
        # cruz de los amortiguadores, entre pala y pala, con su tope
        loft(S, [[P(U, V, q, d, h) for d, h in ((-a, 3.525), (a, 3.525), (a, 3.575), (-a, 3.575))] for q, a in ((.08, .06), (.52, .055), (.60, .07), (.64, .05))], "negro", "cruz%d" % k, B, zona=lambda n, k=k: "cruz%d_%s" % (k, "s" if n[2] > .5 else "b" if n[2] < -.5 else "l%d" % (sg.dot(n, V) > 0)))
        tubo(S, P(U, V, .57, 0, 3.53), P(U, V, .57, 0, 3.46), .030, "negro", 8, B, .022, True, "tope")
        tubo(S, P(R, T, .225, .12, 3.47), P(R, T, .33, .125, 3.62), .018, "metal", 8, B, None, True, "biela_r")                                    # biela de paso y su cuerno
        tubo(S, P(R, T, .33, .15, 3.62), P(R, T, .33, .04, 3.62), .024, "negro", 8, B, None, True, "cuerno")
        # amortiguador de arrastre, al lado de la raiz: vastago negro y cilindro claro (va sujeto a la pala: sin pala no se pone)
        if PALAS: tubo(S, P(R, T, .24, -.135, 3.64), P(R, T, 1.12, -.125, 3.635), .024, "negro", 8, B, .020, True, "amort"); tubo(S, P(R, T, .40, -.134, 3.64), P(R, T, .62, -.132, 3.64), .036, "metal", 10, B, None, True, "amort_m"); tubo(S, P(R, T, .34, -.134, 3.64), P(R, T, .40, -.134, 3.64), .028, "claro", 10, B, None, True, "amort_m")
        for q in (.36, 1.10) if PALAS else (): tubo(S, P(R, T, q, -.15, 3.635), P(R, T, q, -.06, 3.63), .020, "negro", 6, B, None, True, "amort_s")
        if not PALAS: loft(S, [rebanada(P(R, T, q, .085, HR), P(R, T, q, -.085, HR), .09, (0, 0, 1)) for q in (.20, .55)], "verde", "munon%d" % k, B, zona=arriba_abajo("munon%d" % k)); continue
        A = []
        for q, a, z, g in PALA: h = HR + .16 * (max(0, q - .42) / 6.08) ** 1.5; A.append(rebanada(P(R, T, q, a, h), P(R, T, q, -z, h), g, (0, 0, 1)))
        n0 = len(S.faces); loft(S, A, "pala", "pala%d" % k, B, zona=arriba_abajo("pala%d" % k))
        for f in S.faces[n0:]:                                                         # la pala se guarda tumbada en el atlas
            if f["chart"][-2:] in ("_s", "_b"): f["axes"] = (R, T)
GIRO = -1                                     # las palas giran a derechas vistas desde arriba (borde curvo de la punta en el plano)
# ----------------------------------------------------------------------------- fase 3, zona 1: cola
def tuberia(S, L, r, kind, nom, seg=8, bone=COLA):
    """Tubo por una lista de puntos."""
    for a, b in zip(L, L[1:]): tubo(S, a, b, r, kind, seg, bone, None, True, nom)
def elipse(c, ex, ey, a, b, n=16): return [tuple(c[i] + ex[i] * a * math.cos(w) + ey[i] * b * math.sin(w) for i in range(3)) for w in (2 * math.pi * k / n for k in range(n))]
POD = [(12.60, 2.93, .05, .05), (12.63, 2.935, .12, .11), (12.72, 2.95, .20, .175), (12.88, 2.955, .245, .21), (13.10, 2.95, .255, .215), (13.35, 2.905, .23, .20), (13.60, 2.84, .175, .165), (13.80, 2.78, .115, .12), (13.90, 2.75, .07, .085)]
def rotor_cola(S):
    """Caja de reenvio con su cono del costado izquierdo, brazo y rotor de tres palas de 2,70 m en el derecho."""
    loft(S, [disco((0, s, h), 1, (a, b), 18) for s, h, a, b in POD], "verde", "pod", COLA, zona=dentro_fuera("pod"))
    X, Y, H = (1, 0, 0), (0, 1, 0), (0, 0, 1)
    loft(S, [elipse((x, s, h), Y, H, a, b) for x, s, h, a, b in ((.12, 13.05, 2.95, .42, .175), (.24, 13.05, 2.945, .37, .145), (.36, 13.06, 2.935, .30, .10), (.47, 13.07, 2.925, .235, .055), (.535, 13.08, 2.92, .19, .022))], "verde", "conopod", COLA, zona=lambda n: "conopod" + ("_s" if n[2] > 0 else "_b"))
    c = (-.46, 13.09, 2.92); loft(S, [elipse((x, c[1], c[2]), Y, H, r, r, 18) for x, r in ((-.10, .17), (-.24, .155), (-.355, .145), (-.36, .11))], "verde", "brazo", COLA, zona=lambda n: "brazo" + ("_s" if n[2] > 0 else "_b"))
    loft(S, [elipse((x, c[1], c[2]), Y, H, r, r, 18) for x, r in ((-.36, .06), (-.40, .06))], "metal", "eje_c", COLA)
    loft(S, [elipse((x, c[1], c[2]), Y, H, r, r, 18) for x, r in ((-.395, .10), (-.41, .135), (-.435, .135), (-.45, .10))], "metal", "plat_c", COLA)          # plato de mando
    loft(S, [elipse((x, c[1], c[2]), Y, H, r, r, 18) for x, r in ((-.44, .11), (-.45, .13), (-.51, .13), (-.53, .09), (-.555, .05))], "negro", "cubo_c", COLA)
    for k in range(3):
        w = math.radians(90 + 120 * k); R = (0, math.cos(w), math.sin(w)); T = (0, math.sin(w), -math.cos(w)); A = []           # T: borde de ataque
        P = lambda r, d, x=0: tuple(c[i] + R[i] * r + T[i] * d + (x if i == 0 else 0) for i in range(3))
        PC = ((.24, .055, .055, .05), (.33, .06, .07, .045), (.44, .125, .15, .04), (.90, .125, .15, .034), (1.22, .125, .15, .028), (1.31, .10, .145, .022), (1.35, .04, .12, .012))
        for r, a, z, g in PC: A.append(rebanada(P(r, a, -.018 * a / .125), P(r, -z, .018 * z / .125), g, X))
        n0 = len(S.faces); loft(S, A, "pala", "pcola%d" % k, COLA, zona=dentro_fuera("pcola%d" % k))
        for f in S.faces[n0:]:
            if f["chart"][-2:] in ("_i", "_d"): f["axes"] = (R, T)
        if not PALAS: del S.faces[n0:]
        for g in (.034, -.034): tubo(S, P(.06, 0, g), P(.27, 0, g), .022, "negro", 8, COLA, .018, True, "horq_c")                                   # horquilla de la pala
        for r in (.13, .25): tubo(S, P(r, 0, -.06), P(r, 0, .06), .016, "metal", 6, COLA, None, True, "perno_c")
        tubo(S, P(.18, .12, .03), P(.10, .075, .05), .012, "metal", 6, COLA, None, True, "biela_c"); tubo(S, P(.18, .12, .03), P(.20, .02, .02), .015, "negro", 6, COLA, None, True, "biela_c")
        L = [P(.27, -.03, -.04), P(.22, -.10, -.07), P(.13, -.12, -.06), P(.06, -.07, -.05)]; tuberia(S, L, .008, "goma", "manguito", 6)                 # manguitos del cubo
# Antena larga de HF: sale de la caja de reenvio, baja por delante de la deriva y sigue por el costado IZQUIERDO hasta la boca del motor
# (foto en vuelo por debajo y foto del primer HAD de serie; en la del ET-709 asoma por detras del puro). (x, s, h)
HF = [(.03, 12.66, 2.95), (.04, 12.36, 2.93), (.06, 11.97, 2.57), (.13, 11.40, 2.06), (.36, 10.87, 1.74), (.55, 9.40, 1.72), (.68, 8.50, 1.82), (.80, 7.00, 2.01), (.81, 6.62, 2.02)]
def le_deriva(h): return next((a[2] + (b[2] - a[2]) * (h - a[0]) / (b[0] - a[0]) for a, b in zip(DERIVA, DERIVA[1:]) if a[0] <= h <= b[0]), DERIVA[-1][2])
def detalle_cola(S):
    # antena de HF con sus postes; los de delante se apoyan en el capo y en el puro
    tuberia(S, HF, .016, "claro", "hf"); P = Piel(S, ("fus", "cap")); tubo(S, HF[-1], (.81, 6.52, 2.02), .022, "negro", 8, COLA, .016, True, "hf_t")
    for a, b in (((.045, 12.24, 2.815), (.03, 12.46, 2.66)), ((.13, 11.42, 2.075), (.05, 11.66, 1.92)), ((.45, 10.13, 1.73), P.x(1, 10.18, 1.45)), ((.60, 9.05, 1.76), P.x(1, 9.10, 1.52)), ((.70, 8.32, 1.845), P.x(1, 8.36, 1.55)), ((.775, 7.32, 1.97), P.x(1, 7.34, 1.72))):
        b = (b[0] - .03, b[1], b[2]) if a[1] < 11 else b; tubo(S, a, b, .018, "negro", 6, COLA if a[1] > 9 else FUS, .024, True, "hf_p"); tubo(S, (a[0], a[1] - .04, a[2]), (a[0], a[1] + .04, a[2]), .024, "negro", 6, COLA if a[1] > 9 else FUS, None, True, "hf_g")
    # asa del borde de ataque
    s0, s1 = le_deriva(2.16) + .03, le_deriva(2.03) + .03
    tuberia(S, [(0, s0, 2.16), (0, s0 - .10, 2.23), (0, s0 - .19, 2.20), (0, s1 - .11, 2.09), (0, s1, 2.03)], .010, "metal", "asa")
    # baliza roja y luz de cola
    loft(S, [disco((0, 13.27, h), 2, r, 14) for h, r in ((3.30, .065), (3.365, .065), (3.37, .048))], "verde", "bal_b", COLA)
    loft(S, [disco((0, 13.27, h), 2, r, 14) for h, r in ((3.365, .046), (3.41, .046), (3.44, .036), (3.455, .012))], "rojo", "baliza", COLA)
    tubo(S, (0, 13.90, 3.10), (0, 14.12, 3.075), .030, "verde", 10, COLA, None, True, "luzc"); tubo(S, (0, 14.11, 3.076), (0, 14.15, 3.072), .025, "blanco", 10, COLA, .015, True, "luzc_b")
    # luces de situacion bajo el estabilizador y sensores en las puntas
    for sx, k in ((1, "rojo"), (-1, "luz_v")):
        a = "luze_%d" % sx; C = lambda f, r: disco((sx * .98, 12.74 + f, 1.375), 1, (r, r * .85), 10)
        loft(S, [C(-.26, .008), C(-.20, .035), C(-.05, .055), C(.10, .055)], "verde", a, COLA, zona=dentro_fuera(a)); loft(S, [C(.10, .048), C(.15, .040), C(.18, .012)], k, a + "l", COLA)
        tubo(S, (sx * 1.13, 12.60, 1.37), (sx * 1.13, 12.98, 1.40), .052, "verde", 12, COLA, None, True, a + "s"); tubo(S, (sx * 1.13, 12.97, 1.40), (sx * 1.13, 13.00, 1.402), .040, "negro", 12, COLA, None, True, a + "t")
    # antena corta por detras de la deriva (foto del ET-709)
    tubo(S, (0, 13.18, 2.24), (0, 13.36, 2.22), .035, "verde", 8, COLA, None, True, "ant_t"); tubo(S, (0, 13.35, 2.22), (0, 13.43, 2.21), .042, "negro", 10, COLA, .030, True, "ant_t")
    # liston negro del costado izquierdo y pasamanos del puro
    P = Piel(S)
    for sx in (1, -1):
        L = [P.x(sx, 10.66 + (11.36 - 10.66) * k / 6, .90 + (1.47 - .90) * k / 6) for k in range(7 if sx > 0 else 0)]
        for (x0, a, h), (x1, b, k) in zip(L, L[1:]):
            w = .020; q = [(x0 + sx * .012, a - w, h + w), (x0 + sx * .012, a + w, h - w), (x1 + sx * .012, b + w, k - w), (x1 + sx * .012, b - w, k + w)]; d = [(u - sx * .03, v, z) for u, v, z in q]; c = tuple(sum(v[i] for v in q + d) / 8 for i in range(3))
            cara(S, q, "negro", c, "liston%d" % sx, COLA)
            for m in ((0, 1), (1, 2), (2, 3), (3, 0)): cara(S, [q[m[0]], q[m[1]], d[m[1]], d[m[0]]], "negro", c, "liston%d_c" % sx, COLA)
        a, b = P.x(sx, 9.72, 1.28), P.x(sx, 10.12, 1.30); f = lambda p, d, ds=0: (p[0] + sx * d, p[1] + ds, p[2])
        tuberia(S, [f(a, -.01), f(a, .065, .02), f(b, .065, -.02), f(b, -.01)], .012, "metal", "pasam%d" % sx, 6)
    # rejilla de ventilacion: tres lamas en cada costado, sobre el hueco pintado
        for k in range(4):
            u = k / 3; s0, s1, h = 11.02 + .05 * u, 11.29 - .12 * u, 1.60 - .17 * u; A, B, C, D = P.x(sx, s0, h), P.x(sx, s1, h), P.x(sx, s1, h - .022), P.x(sx, s0, h - .022)
            A, B = [(p[0] + sx * .004, p[1], p[2]) for p in (A, B)]; C, D = [(p[0] + sx * .030, p[1], p[2]) for p in (C, D)]; c = (A[0] - sx * .1, (s0 + s1) / 2, h - .05)
            cara(S, [A, B, C, D], "verde", c, "lama%d" % sx, COLA); cara(S, [D, C, (A[0] - sx * .01, s1, h - .03), (A[0] - sx * .01, s0, h - .03)], "hueco", (A[0], c[1], h + .1), "lama%d_b" % sx, COLA)
# ----------------------------------------------------------------------------- fase 3, zona 3: cabina
# Cristales: huecos de verdad por los que se ve el interior (el juego no dibuja transparencias en las unidades).
# De costado (s, h), del plano; los de arriba y el parabrisas en planta (s0, s1, semiancho delante, semiancho detras).
VENTANAS = [[(1.66, 1.80), (2.07, 2.24), (2.82, 2.36), (2.82, 1.87), (2.29, 1.42), (1.93, 1.42)],
            [(2.95, 2.43), (3.80, 2.90), (4.33, 2.86), (4.33, 2.56), (3.80, 1.88), (2.95, 1.91)]]
TECHO = [(1.53, 2.01, .290, .305), (2.10, 2.82, .305, .310), (2.93, 3.77, .310, .315)]
GRUESO = .035
def m3(p): return ((p[0] - X0) / M, (p[1] - MORRO) / M, (p[2] - Z0) / M)
def corta(P, W, i, j):
    """Quita del poligono P (3D, convexo) la parte que cae dentro del poligono convexo W, dado en las coordenadas i, j. Devuelve los trozos."""
    ce = (sum(p[0] for p in W) / len(W), sum(p[1] for p in W) / len(W)); out = []
    for a, b in zip(W, W[1:] + W[:1]):
        f = lambda p: (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]); sg_ = 1 if f(ce) > 0 else -1; d = [sg_ * f((p[i], p[j])) for p in P]
        den, fue = [], []
        for k in range(len(P)):
            p, q, u, v = P[k], P[(k + 1) % len(P)], d[k], d[(k + 1) % len(P)]
            if u >= -1e-9: den.append(p)
            if u <= 1e-9: fue.append(p)
            if (u > 1e-9 and v < -1e-9) or (u < -1e-9 and v > 1e-9): w = u / (u - v); x = tuple(p[c] + (q[c] - p[c]) * w for c in range(3)); den.append(x); fue.append(x)
        if len(fue) > 2: out.append(fue)
        P = den
        if len(P) < 3: break
    return out
def abre_cabina(S):
    """Recorta los cristales en la piel, da grueso a los marcos y forra la cabina por dentro."""
    P0 = Piel(S, ("fus",)); viejas = S.faces[:]; S.faces[:] = []; pared = []
    roof = [[(-w0, a), (w0, a), (w1, b), (-w1, b)] for a, b, w0, w1 in TECHO]
    for f in viejas:
        Q3 = [m3(p) for p in f["pts"]]; s0, s1, h = min(p[1] for p in Q3), max(p[1] for p in Q3), max(p[2] for p in Q3); k = str(f["chart"])
        if not (k.startswith("fus") and s1 > 1.46 and s0 < 4.42 and h > 1.20 and abs(f["n"][1]) < .95): S.faces.append(f); continue
        T = [Q3]
        if abs(f["n"][0]) > .5:
            for W in VENTANAS: T = [x for p in T for x in corta(p, W, 1, 2)]
        elif f["n"][2] > .3:
            for W in roof: T = [x for p in T for x in corta(p, W, 0, 1)]
        for q in T:
            c = tuple(sum(p[i] for p in q) / len(q) - f["n"][i] * .05 for i in range(3)); n0 = len(S.faces); cara(S, q, f["kind"], c, k, f["bone_name"])
            if len(S.faces) > n0 and s0 < 4.36: pared.append((q, f["n"]))
    for q, n in pared:                                                             # forro interior
        e = (math.copysign(1, n[0]), 0, 0) if abs(n[0]) > .5 else (0, 0, 1); d = [tuple(p[i] - e[i] * GRUESO for i in range(3)) for p in q]; m = tuple(sum(p[i] for p in d) / len(d) for i in range(3)); cara(S, d, "interior", tuple(m[i] + n[i] * .05 for i in range(3)), "int_" + ("s" if n[2] > .75 else "i" if n[0] > 0 else "d"), FUS)
    def canto(L, dentro, nom):                                                     # canto del marco
        for a, b in zip(L, L[1:] + L[:1]):
            c = tuple((u + v) / 2 for u, v in zip(a[0], b[0])); cara(S, [a[0], b[0], b[1], a[1]], "junta", tuple(c[i] + (c[i] - dentro[i]) for i in range(3)), nom, FUS)
    den = lambda W: [tuple(a[i] + (b[i] - a[i]) * k / 6 for i in range(2)) for a, b in zip(W, W[1:] + W[:1]) for k in range(6)]
    for sx in (1, -1):
        for j, W in enumerate(VENTANAS):
            L = [(P0.x(sx, s, h), (P0.x(sx, s, h)[0] - sx * GRUESO, s, h)) for s, h in den(W)]; c = (L[0][0][0], sum(p[0] for p in W) / len(W), sum(p[1] for p in W) / len(W)); canto(L, c, "canto%d%d" % (sx, j))
    for j, W in enumerate(roof):
        L = [((x, s, P0.z(x, s)), (x, s, P0.z(x, s) - GRUESO)) for x, s in den(W)]; c = (0, (W[0][1] + W[2][1]) / 2, P0.z(0, W[0][1])); canto(L, c, "cantot%d" % j)
    return P0
def asiento(S, s, h, n):
    """Asiento blindado con su cojin, cabecero y tripulante (casco con visera, mono, brazos y piernas). s: respaldo; h: suelo."""
    B = FUS; prisma(S, [(s - .50, h + .10), (s - .50, h + .27), (s - .02, h + .24), (s, h + .10)], -.23, .23, "consola", "as_b" + n, B); prisma(S, [(s - .48, h + .27), (s - .48, h + .32), (s - .06, h + .29), (s - .06, h + .24)], -.19, .19, "cojin", "as_c" + n, B)
    prisma(S, [(s - .06, h + .20), (s + .05, h + .88), (s + .11, h + .88), (s + .03, h + .20)], -.235, .235, "consola", "as_r" + n, B); prisma(S, [(s - .09, h + .28), (s + .012, h + .84), (s + .05, h + .84), (s - .05, h + .28)], -.18, .18, "cojin", "as_d" + n, B)
    prisma(S, [(s - .005, h + .87), (s + .02, h + 1.08), (s + .09, h + 1.08), (s + .07, h + .87)], -.13, .13, "consola", "as_h" + n, B)
    for sx in (1, -1): prisma(S, [(s - .16, h + .42), (s - .08, h + .82), (s + .06, h + .82), (s - .04, h + .42)], sx * .225, sx * .25, "consola", "as_l%d" % sx + n, B)
    # tripulante
    X, Y, H = (1, 0, 0), (0, 1, 0), (0, 0, 1)
    loft(S, [elipse((0, s - .17 + d, h + z), X, Y, a, b, 14) for z, d, a, b in ((.30, -.02, .165, .12), (.45, 0, .17, .115), (.62, .03, .185, .115), (.74, .05, .19, .10), (.80, .06, .13, .075), (.84, .06, .065, .06))], "mono", "tr_t" + n, B, zona=lambda v: "tr_t%s_%s" % (n, "f" if v[1] < 0 else "t"))
    prisma(S, [(s - .30, h + .42), (s - .27, h + .74), (s - .20, h + .74), (s - .20, h + .42)], -.12, .12, "chaleco", "tr_c" + n, B)
    c = (0, s - .125, h + .955); tubo(S, (0, s - .11, h + .80), (0, s - .12, h + .90), .055, "piel", 10, B, None, True, "tr_n" + n)
    esfera(S, c, (.118, .142, .135), "casco", "tr_k" + n, B, 20, 14, lambda q: "visera" if q[1] < c[1] - .055 and c[2] - .035 < q[2] < c[2] + .075 else "piel" if q[1] < c[1] - .055 and q[2] <= c[2] - .035 else "casco")
    for sx in (1, -1):
        tubo(S, (sx * .18, s - .12, h + .73), (sx * .225, s - .22, h + .50), .050, "mono", 8, B, .043, True, "tr_a" + n); tubo(S, (sx * .225, s - .22, h + .50), (sx * .13, s - .46, h + .50), .043, "mono", 8, B, .034, True, "tr_a" + n); esfera(S, (sx * .12, s - .49, h + .505), (.038, .05, .035), "guante", "tr_m%d" % sx + n, B, 8, 5)
        tubo(S, (sx * .09, s - .16, h + .37), (sx * .12, s - .54, h + .44), .075, "mono", 8, B, .060, True, "tr_p" + n); tubo(S, (sx * .12, s - .54, h + .44), (sx * .11, s - .66, h + .10), .058, "mono", 8, B, .045, True, "tr_p" + n)
def cabina(S, P0):
    B = FUS; F, G = 1.21, 1.69                                                     # suelos de delante y de detras
    for a, b, h in ((1.46, 2.86, F), (2.80, 4.42, G)): cara(S, [(-.52, a, h), (.52, a, h), (.52, b, h), (-.52, b, h)], "interior", (0, a, h - 1), "suelo%d" % (h > 1.5), B)
    cara(S, [(-.52, 2.80, F), (.52, 2.80, F), (.52, 2.80, G), (-.52, 2.80, G)], "interior", (0, 9, 1.4), "mamp1", B)
    L = [(P0.x(1, 4.40, h)[0] - .025, h) for h in (G, 1.95, 2.2, 2.4, 2.6, 2.8)] + [(.36, 2.90)]                  # mamparo de popa, dentro de la piel
    cara(S, [(x, 4.40, h) for x, h in L] + [(-x, 4.40, h) for x, h in L[::-1]], "interior", (0, 9, 2.3), "mamp2", B)
    prisma(S, [(1.47, F), (1.47, 1.76), (1.56, 1.82), (1.90, 1.93), (2.00, 1.88), (1.985, 1.60), (2.02, F)], -.34, .34, "consola", "tab1", B)     # viseras de los tableros
    prisma(S, [(2.83, G), (2.80, 2.28), (2.88, 2.375), (3.22, 2.46), (3.30, 2.43), (3.40, 2.26), (3.375, 2.02), (3.40, G)], -.35, .35, "consola", "tab2", B)
    for s, h, k in ((1.995, 1.74, "1"), (3.385, 2.13, "2")):
        for x in (-.16, .16): prisma(S, [(s - .03, h - .085), (s - .02, h + .085), (s + .012, h + .085), (s + .004, h - .085)], x - .11, x + .11, "pantalla", "pant" + k + str(x > 0), B)
    for sx in (1, -1):
        for a, b, h, z in ((1.95, 2.80, F, 1.52), (3.30, 4.38, G, 1.99)): prisma(S, [(a, h), (a, z), (b, z), (b, h)], sx * .28, sx * .50, "consola", "cons%d%d" % (sx, h > 1.5), B)
    asiento(S, 2.66, F, "1"); asiento(S, 4.12, G, "2")
    # asas en los marcos del parabrisas y del cristal de arriba, y limpiaparabrisas
    top = lambda x, s, d=0: (x, s, P0.z(x, s) + d)
    for sx in (1, -1):
        for a, b in ((1.70, 1.88), (3.05, 3.24)): x = sx * (.325 if a < 2 else .335); tuberia(S, [top(x, a, -.01), top(x, a + .01, .038), top(x, b - .01, .038), top(x, b, -.01)], .009, "negro", "asa%d%d" % (sx, a > 2), 6)
    tubo(S, top(-.06, 1.48, -.02), top(-.06, 1.48, .045), .026, "negro", 10, B, .020, True, "limp"); tuberia(S, [top(-.06, 1.48, .035), top(.10, 1.60, .045), top(.21, 1.76, .035)], .010, "negro", "limp", 6)
    tuberia(S, [top(.215, 1.60, .018), top(.215, 1.95, .018)], .011, "goma", "limp", 6)
    tubo(S, top(.20, 3.81, -.02), top(.20, 3.81, .040), .024, "negro", 10, B, .020, True, "limp2"); tuberia(S, [top(.20, 3.81, .035), top(.23, 3.60, .040), top(.24, 3.36, .030)], .010, "negro", "limp2", 6); tuberia(S, [top(.24, 3.62, .018), top(.24, 3.10, .018)], .011, "goma", "limp2", 6)
    # cortacables del borde del techo (dos varillas hacia delante y arriba)
    loft(S, [[(x + dx, s + ds, h + ds * .6) for dx, ds in ((-.006, -w), (.006, -w), (.006, w), (-.006, w))] for x, s, h, w in ((.23, 3.82, 2.965, .035), (.21, 3.74, 3.04, .032), (.16, 3.62, 3.13, .024), (.10, 3.50, 3.19, .008))], "negro", "corta1", B, zona=dentro_fuera("corta1"))
    loft(S, [[(x + dx, s + ds, h + ds * .6) for dx, ds in ((-.006, -w), (.006, -w), (.006, w), (-.006, w))] for x, s, h, w in ((.325, 3.83, 2.955, .030), (.325, 3.74, 3.03, .026), (.32, 3.62, 3.17, .016), (.31, 3.48, 3.35, .007))], "negro", "corta2", B, zona=dentro_fuera("corta2"))
    for sx in (1, -1):                                                             # aro detras de la ventana y tiradores
        a = P0.x(sx, 4.47, 2.50); q = lambda d, s, h=2.50: (a[0] + sx * d, s, h); tuberia(S, [q(-.02, 4.44), q(.045, 4.42), q(.12, 4.45), q(.12, 4.53), q(.045, 4.56), q(-.02, 4.54)], .011, "negro", "aroc%d" % sx, 6)
        for s, h in ((2.55, 1.58), (4.07, 2.17)): b = P0.x(sx, s, h); loft(S, [[(b[0] + sx * d, s + u, h + v) for u, v in ((-.045, -.030), (-.035, -.040), (.045, .030), (.035, .040))] for d in (-.01, .022)], "negro", "tir%d%d" % (sx, s > 3), B)

# ----------------------------------------------------------------------------- fase 3, zona 6: costados y panza
def costados(S):
    P = Piel(S, ("fus",)); B = FUS
    # caja de sensores y bengalas bajo el arranque del puro, con los lanzadores a los lados y dos sensores hacia atras
    E = [(7.50, .20, .66, .57), (7.60, .34, .68, .485), (7.80, .41, .70, .455), (8.12, .45, .72, .445), (8.56, .45, .74, .465), (8.80, .38, .76, .56), (8.98, .32, .78, .66)]
    loft(S, [[(-w, s, b + .04), (-w + .05, s, b), (w - .05, s, b), (w, s, b + .04), (w, s, u), (-w, s, u)] for s, w, u, b in E], "verde", "caja", B, zona=lambda n: "caja_b" if n[2] < -.7 else "caja_i" if n[0] > .4 else "caja_d" if n[0] < -.4 else "caja_f" if n[1] < 0 else "caja_t")
    for sx in (1, -1):
        n = "i" if sx > 0 else "d"; q = lambda x, s, h: (sx * x, s, h)
        prisma(S, [(8.10, .475), (8.10, .665), (8.52, .665), (8.52, .475)], sx * .43, sx * .525, "claro2", "beng" + n, B)
        for k in range(5):
            for m in range(2): cara(S, [q(.529, 8.125 + k * .076, .495 + m * .082), q(.529, 8.187 + k * .076, .495 + m * .082), q(.529, 8.187 + k * .076, .562 + m * .082), q(.529, 8.125 + k * .076, .562 + m * .082)], "celeste", (0, 8.3, .57), "beng_c" + n, B)
        prisma(S, [(8.62, .55), (8.62, .69), (8.78, .71), (8.80, .57)], sx * .34, sx * .47, "verde", "sens" + n, B); tubo(S, q(.405, 8.785, .64), q(.405, 8.815, .64), .046, "negro", 12, B, None, True, "senl" + n); tubo(S, q(.405, 8.81, .64), q(.405, 8.82, .64), .034, "lente_azul", 12, B, None, True, "senl2" + n)
        # peldano plegado de arriba, tirador hundido con su barra, y luz de encima del ala con su hueco
        y = P.x(sx, 3.80, 1.555)[0]; prisma(S, [(3.69, 1.565), (3.92, 1.565), (3.90, 1.54), (3.71, 1.54)], y - sx * .02, y + sx * .045, "negro", "peld2" + n, B)
        y = P.x(sx, 4.07, 1.0)[0]; tubo(S, (y + sx * .016, 3.95, .985), (y + sx * .016, 4.22, .985), .013, "negro", 6, B, None, True, "tirad" + n)
        boton(S, P, sx, 5.19, 2.0, .050, .028, "claro", "metal", "luza" + n, 12)
        for s, h, k in ((10.76, 1.165, "turquesa"), (11.06, 1.03, "rojo") if sx > 0 else (10.86, 1.165, "naranja")): boton(S, P, sx, s, h, .024, .008, "negro", k, "arop%s%d" % (n, s * 10), 10, COLA)
        for h in (1.46, 1.24): boton(S, P, sx, 7.90, h, .030, .006, "metal", "negro", "anc%s%d" % (n, h * 100), 10)
    # tapa en gota del costado izquierdo (boca de repostaje) y panel del derecho con sus cuatro cierres
    y = P.x(1, 5.38, 1.13)[0]; loft(S, [[(y - .02 + d, 5.38 + (s - 5.38) * k, 1.13 + (h - 1.13) * k) for s, h in ((5.24, 1.10), (5.30, 1.24), (5.42, 1.25), (5.54, 1.12), (5.46, 1.0), (5.34, .99))] for d, k in ((0, 1), (.05, .88), (.065, .6))], "verde", "gotar", B, zona=lambda n: "gotar")
    for s in (7.42, 7.72):
        for h in (.88, 1.18): boton(S, P, -1, s, h, .018, .006, "metal", "negro", "cierr%d%d" % (s * 100, h * 100), 8)
    # antenas de la panza, faro sobre su brazo delante de la bandeja
    prisma(S, [(3.24, .59), (3.26, .45), (3.32, .45), (3.42, .59)], .268, .292, "negro", "ant_b1", B); loft(S, [disco((0, 4.60, h), 2, w, 14) for h, w in ((.58, .09), (.535, .09), (.525, .07))], "negro", "ant_b2", B); loft(S, [redondo((.36, s, .56), .06, g, .5, 8) for s, g in ((3.62, .012), (3.66, .030), (3.88, .030), (3.92, .012))], "negro", "ant_b3", B)
    tubo(S, (.16, 1.98, .56), (.16, 1.96, .47), .016, "negro", 6, B, None, True, "faro_p"); loft(S, [disco((.16, s, .42), 1, w, 14) for s, w in ((2.03, .025), (2.0, .055), (1.95, .068), (1.93, .068))], "negro", "faro", B, zona=dentro_fuera("faro")); tubo(S, (.16, 1.932, .42), (.16, 1.922, .42), .058, "claro", 14, B, None, True, "faro_l")

# ----------------------------------------------------------------------------- fase 3, zona 5: puntas de las alas, soportes y armas
# Carga espanola: cuatro Spike ER en cada soporte de dentro (x 1,445) y dos Mistral en cada uno de fuera (x 2,17).
# Formas, de la foto del primer HAD de serie (Commons, Tiger_MSPO14b); Spike ER: 1,67 m de largo y 17 cm de diametro.
CARGA = True                                                                         # False: solo los soportes
TILT = math.radians(5)                                                               # las armas van con el morro 5 grados hacia arriba (plano y ET-709)
def eje_arma(x0, s0, h0, a=TILT):
    """Coordenadas del arma: d hacia delante desde su centro, x hacia fuera del eje y z hacia arriba."""
    return lambda d, x=0, z=0: (x0 + x, s0 - math.cos(a) * d + math.sin(a) * z, h0 + math.sin(a) * d + math.cos(a) * z)
def anillo_a(P, d, x, z, r, n=12): return [P(d, x + r * math.cos(w), z + r * math.sin(w)) for w in (2 * math.pi * k / n for k in range(n))]
def lados(nom): return lambda n: nom + ("_i" if n[0] > .7 else "_d" if n[0] < -.7 else "_s" if n[2] > 0 else "_b")
def caja_a(S, P, D, kind, nom, bone):
    """Caja a lo largo del eje del arma; D = [(d, semiancho, z de arriba, z de abajo, bisel), ...]."""
    loft(S, [[P(d, x, z) for x, z in ((-a, z0 + b), (-a + b, z0), (a - b, z0), (a, z0 + b), (a, z1 - b), (a - b, z1), (-a + b, z1), (-a, z1 - b))] for d, a, z1, z0, b in D], kind, nom, bone, zona=lados(nom))
def spike(S, P, x, z, nom, bone, N=12):
    """Tubo del Spike ER con los dos aros, la lente clara al fondo de la boca y la tapa negra de detras."""
    A = lambda d, q: anillo_a(P, d, x, z, q, N); zc = lambda n: nom + ("_a0" if n[1] < -.8 else "_a1" if n[1] > .8 else "_i" if n[0] > 0 else "_d")
    loft(S, [A(-.835, .094), A(-.785, .092), A(.765, .085), A(.785, .097), A(.835, .097)], "tubo", nom, bone, False, zona=zc)
    B, C = A(.835, .083), A(.74, .078); c = P(.74, x, z); T = A(-.835, .078); e = P(-.835, x, z)
    U, V = A(.835, .097), A(-.835, .094)
    for k in range(N):
        j = (k + 1) % N; cara(S, [U[k], U[j], B[j], B[k]], "tubo", P(0, x, z), nom + "_a0", bone); cara(S, [V[k], V[j], T[j], T[k]], "tubo", P(0, x, z), nom + "_a1", bone); cara(S, [B[k], B[j], C[j], C[k]], "hueco", tuple(2 * B[k][q] - P(.835, x, z)[q] for q in range(3)), nom + "_h", bone); cara(S, [C[k], C[j], c], "hueco", P(0, x, z), nom + "_f", bone); cara(S, [T[k], T[j], e], "negro2", P(0, x, z), nom + "_t", bone)
    loft(S, [A(.74, .052), A(.768, .049), A(.788, .030)], "metal", nom + "_l", bone, False, zona=lambda n: nom + "_l"); L = A(.788, .030)
    for a, b in zip(A(.7685, .046), A(.7685, .046)[1:] + A(.7685, .046)[:1]): cara(S, [a, b, P(.794, x, z)], "blanco", P(.70, x, z), nom + "_l1", bone)
def lanzador_spike(S, sx, bone):
    P = eje_arma(sx * 1.445, 5.06, 1.155); n = "sp%d" % (sx > 0)
    for i, (x, z) in enumerate(((-.103, .155), (.103, .155), (-.103, -.155), (.103, -.155))): spike(S, P, x, z, n + str(i), bone)
    caja_a(S, P, [(.52, .06, .06, -.06, .01), (.40, .085, .075, -.075, .015), (-.48, .085, .075, -.075, .015), (-.56, .06, .06, -.06, .01)], "negro", n + "e", bone)                # espina entre las dos filas
    caja_a(S, P, [(.60, .13, .255, .235, .008), (.42, .15, .375, .230, .02), (-.36, .15, .375, .230, .02), (-.40, .15, .31, .230, .02), (-.62, .14, .30, .230, .02)], "negro", n + "c", bone)       # caja de arriba, con la frente en cuna
    for d in (.18, -.22): tubo(S, P(d, 0, .36), P(d, 0, .43), .030, "metal", 8, bone, None, True, n + "g")
    tubo(S, P(-.50, .155, .27), P(-.62, .155, .27), .020, "metal", 8, bone, None, True, n + "m"); tubo(S, P(-.60, .165, .27), P(-.60, .175, .19), .009, "metal", 6, bone, None, True, n + "m")
    tuberia(S, [P(.38, -.05, .36), P(.46, -.06, .46), (sx * 1.445 - .06, 4.70, 1.67)], .012, "goma", n + "k", 6, bone)
def pod_mistral(S, sx, bone):
    """Dos Mistral en sus tubos, a los lados de un cuerpo plano, con la ojiva negra, tres abrazaderas y la banda naranja."""
    P = eje_arma(sx * 2.17, 5.02, 1.215); n = "ms%d" % (sx > 0)
    caja_a(S, P, [(.80, .045, .03, -.045, .008), (.70, .080, .055, -.075, .02), (.45, .085, .075, -.085, .02), (-.75, .085, .075, -.085, .02), (-.88, .06, .05, -.06, .015)], "tubo2", n + "c", bone)
    for sg_x in (1, -1):
        m = n + ("a" if sg_x > 0 else "b"); x, z = sg_x * .138, -.020; A = lambda d, q: anillo_a(P, d, x, z, q, 12); zc = lambda v, m=m: m + ("_i" if v[0] > 0 else "_d")
        loft(S, [A(-.90, .055), A(.74, .055)], "tubo2", m, bone, False, zona=zc); loft(S, [A(-1.0, .054), A(-.99, .062), A(-.90, .062), A(-.885, .055)], "negro", m + "t", bone, zona=lambda v, m=m: m + "t" + ("_i" if v[0] > 0 else "_d"))
        loft(S, [A(.72, .056), A(.735, .070), A(.84, .070), A(.90, .060), A(.955, .040), A(.985, .015), A(.99, .002)], "negro", m + "o", bone, zona=lambda v, m=m: m + "o" + ("_i" if v[0] > 0 else "_d"))
        for d in (.50, .10, -.62): loft(S, [A(d - .016, .055), A(d - .012, .063), A(d + .012, .063), A(d + .016, .055)], "metal", m + "z", bone, False, zona=lambda v, m=m: m + "z" + ("_i" if v[0] > 0 else "_d"))
        loft(S, [A(-.10, .0565), A(-.03, .0565)], "naranja", m + "n", bone, False, zona=lambda v, m=m: m + "n" + ("_i" if v[0] > 0 else "_d"))
        caja_a(S, eje_arma(sx * 2.17 + sg_x * .092, 5.02, 1.215), [(.60, .018, .035, -.06, .004), (-.70, .018, .035, -.06, .004)], "tubo2", m + "s", bone)                    # apoyo del tubo en el cuerpo
    for d in (.30, -.12): caja_a(S, P, [(d + .07, .05, .10, .06, .01), (d + .03, .035, .185, .06, .01), (d - .03, .035, .185, .06, .01), (d - .07, .05, .10, .06, .01)], "metal", n + "g%d" % (d > 0), bone)
    tubo(S, P(-.42, 0, .06), P(-.42, 0, .17), .045, "tubo2", 12, bone, None, True, n + "p")
def soportes(S):
    for sx, b, n in ((1, "wing01", "i"), (-1, "wing02", "d")):
        # punta del ala: carenado con el morro redondo y la cola en punta
        E = [(4.64, 2.12, 2.24, 1.60, 1.49), (4.67, 2.075, 2.275, 1.635, 1.455), (4.74, 2.05, 2.29, 1.66, 1.435), (4.90, 2.04, 2.295, 1.67, 1.42), (5.20, 2.04, 2.295, 1.655, 1.405), (5.50, 2.05, 2.285, 1.585, 1.395), (5.75, 2.09, 2.26, 1.48, 1.39), (5.88, 2.15, 2.20, 1.415, 1.385)]
        loft(S, [redondo((sx * (x0 + x1) / 2, s, (h1 + h0) / 2), (x1 - x0) / 2, (h1 - h0) / 2, .55, 16) for s, x0, x1, h1, h0 in E], "verde", "punta_" + n, b, zona=lados("punta_" + n))
        # caja del alertador con su ventana, y luz de situacion
        q = lambda x, s, h: (sx * x, s, h); C = [(2.25, 1), (2.335, 1), (2.375, .72)]
        loft(S, [[q(x, 5.19 - .125 * k, 1.495), q(x, 5.19 + .125 * k, 1.495), q(x, 5.19 + .125 * k, 1.64), q(x, 5.19 - .125 * k, 1.64)] for x, k in C], "alerta", "alerta_" + n, b, zona=lambda v, n=n: "alerta_%s_%s" % (n, "f" if v[1] < -.5 else "t" if v[1] > .5 else "s" if v[2] > .5 else "b" if v[2] < -.5 else "l"))
        cara(S, [q(2.379, 5.14, 1.525), q(2.379, 5.24, 1.525), q(2.379, 5.24, 1.615), q(2.379, 5.14, 1.615)], "ventana", (0, 5.19, 1.57), "alerta_v" + n, b)
        esfera(S, q(2.275, 4.80, 1.535), (.045, .055, .032), "rojo" if sx > 0 else "luz_v", "luz_ala" + n, b, 10, 6)
        # soporte de dentro: montante de perfil redondo; el de fuera, una cuna bajo la punta; y remate de la articulacion en el borde de salida
        f = lambda h, a, z, g: [(sx * 1.445 + g / 2 * math.copysign(abs(math.sin(w)) ** .8, math.sin(w)), (a + z) / 2 + (z - a) / 2 * math.copysign(abs(math.cos(w)) ** .7, math.cos(w)), h) for w in (2 * math.pi * k / 16 for k in range(16))]
        loft(S, [f(1.80, 4.68, 5.44, .18), f(1.61, 4.68, 5.42, .175), f(1.575, 4.71, 5.38, .14)], "verde", "sopi_" + n, b, zona=lados("sopi_" + n))
        loft(S, [redondo((sx * 2.17, s, 1.41), w, g, .5, 10) for s, w, g in ((4.72, .03, .02), (4.80, .055, .035), (5.35, .055, .035), (5.45, .03, .02))], "verde", "sopf_" + n, b, zona=lados("sopf_" + n))
        loft(S, [redondo((sx * 1.47, s, h), w, g, .7, 10) for s, h, w, g in ((5.30, 1.755, .03, .02), (5.42, 1.745, .07, .05), (5.62, 1.72, .065, .05), (5.78, 1.69, .035, .03), (5.84, 1.675, .01, .01))], "verde", "art_" + n, b, zona=lados("art_" + n))
        if CARGA: lanzador_spike(S, sx, b); pod_mistral(S, sx, b)

# ----------------------------------------------------------------------------- fase 3, zona 4: lomo y motores
def recorta(S, pre, W, i, j, vale):
    """Abre un hueco de contorno convexo W (coordenadas i, j) en las caras cuyo dibujo empieza por pre y cumplen vale(normal)."""
    viejas = S.faces[:]; S.faces[:] = []
    for f in viejas:
        if not (str(f["chart"]).startswith(pre) and vale(f["n"])): S.faces.append(f); continue
        for q in corta([m3(p) for p in f["pts"]], W, i, j): cara(S, q, f["kind"], tuple(sum(p[k] for p in q) / len(q) - f["n"][k] * .05 for k in range(3)), f["chart"], f["bone_name"])
ESCAPE = (8.09, .385, .45, .22)                                                      # centro s, x; semiejes a lo largo y a lo ancho
def lomo(S):
    PC, PK = Piel(S, ("car",)), Piel(S, ("cap",))
    for sx in (1, -1):
        n = "i" if sx > 0 else "d"
        # toma rehundida del costado del carenado: rampa que se mete 11 cm hasta la pared de detras
        W = [(5.27, 3.265), (5.73, 3.265), (5.73, 2.975), (5.27, 2.975)]; recorta(S, "car_" + n, W, 1, 2, lambda v: v[0] * sx > .5)
        a, b, c, d = [PC.x(sx, *w) for w in W]; B, C = [(p[0] - sx * .13, p[1], p[2]) for p in (b, c)]; B1, C1 = [(p[0] - sx * .055, 5.53, p[2]) for p in (a, d)]
        cara(S, [a, B1, C1, d], "verde", (a[0] - sx * .5, 5.5, 3.12), "toma_r" + n, FUS); cara(S, [B1, B, C, C1], "hueco", (a[0] - sx * .5, 5.5, 3.12), "toma_f" + n, FUS); cara(S, [b, B, C, c], "hueco", (a[0], 9, 3.12), "toma_p" + n, FUS); [cara(S, L, "hueco", (a[0], 5.6, 9), "toma_a" + n, FUS) for L in ([b, a, B1], [b, B1, B])]; [cara(S, L, "hueco", (a[0], 5.6, -9), "toma_b" + n, FUS) for L in ([c, d, C1], [c, C1, C])]
        # salida pequena en la union del carenado con el fuselaje, abierta hacia atras
        x = .535; loft(S, [[(sx * (x - .03), s, 2.99), (sx * (x + d), s, 2.985), (sx * (x + d), s, 2.985 - g), (sx * (x - .03), s, 2.985 - g - .03)] for s, d, g in ((5.28, -.01, .02), (5.45, .05, .055), (5.62, .085, .075))], "verde", "salida" + n, FUS, False, zona=lambda v, n=n: "salida%s_%s" % (n, "s" if v[2] > .6 else "b" if v[2] < -.6 else "l"))
        cara(S, [(sx * (x - .03), 5.62, 2.99), (sx * (x + .085), 5.62, 2.985), (sx * (x + .085), 5.62, 2.91), (sx * (x - .03), 5.62, 2.88)], "hueco", (sx * x, 5, 2.95), "salida%s_h" % n, FUS)
        # carenado en gota del capo con su boca hacia delante
        y = PK.x(sx, 7.34, 2.08)[0]; G = lambda s, r1, r2: [(y + sx * (r1 * math.cos(w) - .025), s, 2.085 + r2 * math.sin(w)) for w in (2 * math.pi * k / 12 for k in range(12))]
        L = [G(7.20, .105, .062), G(7.30, .11, .066), G(7.42, .085, .052), G(7.54, .05, .02)]; loft(S, L, "verde", "gotac" + n, FUS, False, zona=dentro_fuera("gotac" + n)); H = G(7.23, .085, .045); m = (y, 7.23, 2.085)
        for k in range(12): u = (k + 1) % 12; cara(S, [L[0][k], L[0][u], H[u], H[k]], "verde", (y, 8, 2.085), "gotac%s_l" % n, FUS); cara(S, [H[k], H[u], m], "hueco", (y, 8, 2.085), "gotac%s_h" % n, FUS)
        # escape: boca ovalada con reborde, inclinada hacia fuera y atras
        s0, x0, a, b = ESCAPE; N = 24; E = lambda k, f, dh, ds=0: (sx * (x0 + b * f * math.sin(2 * math.pi * k / N)), s0 + ds + a * f * math.cos(2 * math.pi * k / N), 2.645 - .100 * math.cos(2 * math.pi * k / N) * f - .045 * math.sin(2 * math.pi * k / N) * f + dh)
        recorta(S, "cap", [(sx * (x0 + b * .985 * math.sin(2 * math.pi * k / N)), s0 - .06 + a * .86 * math.cos(2 * math.pi * k / N)) for k in range(N)], 0, 1, lambda v: v[2] > .05)
        F = [[E(k, .98, -.24, -.08) for k in range(N)], [E(k, 1.03, -.012) for k in range(N)], [E(k, 1.0, 0) for k in range(N)], [E(k, .95, -.004) for k in range(N)], [E(k, .80, -.13, -.03) for k in range(N)], [E(k, .55, -.24, -.09) for k in range(N)]]
        for q, (A, D) in enumerate(zip(F, F[1:])):
            for k in range(N):
                u = (k + 1) % N; P = [A[k], A[u], D[u], D[k]]; m = tuple(sum(p[w] for p in P) / 4 for w in range(3)); o = (sx * x0, s0, m[2])
                ce = o if q < 2 else (m[0], m[1], m[2] - 1) if q == 2 else tuple(2 * m[w] - (sx * x0, s0, m[2] + .10)[w] for w in range(3))
                cara(S, P, ("verde", "verde", "metal", "escape", "escape2")[q], ce, "esc%s_%d%s" % (n, q, "" if q > 1 else "abcd"[k * 4 // N]), FUS)
        o = E(0, 0, -.24, -.09)
        for k in range(N): cara(S, [F[-1][k], F[-1][(k + 1) % N], o], "hueco", (o[0], o[1], 1), "esc%s_f" % n, FUS)
        # lamas de la salida baja del capo
        for k in range(3):
            q = [PK.x(sx, s, 2.03 - k * .035 - (s - 7.92) * .10) for s in (7.93, 8.10)]; e = [(p[0] + sx * .022, p[1], p[2] - .018) for p in q]; cara(S, q + e[::-1], "verde", (q[0][0], 8, 1.7), "lamac" + n, FUS)

# ----------------------------------------------------------------------------- fase 3, zona 2: morro
def boton(S, P, sx, s, h, r, alto, kind, borde, nom, n=14, bone=FUS):
    """Disco redondo sobre la piel de un costado (lente, tapa, cierre), orientado con ella."""
    c, N = P.normal(sx, s, h); T = sg.norm(sg.cross((0, 0, 1), N)); U = sg.cross(N, T); pt = lambda d: tuple(c[i] + N[i] * d for i in range(3))
    A, B = elipse(pt(-.01), T, U, r, r, n), elipse(pt(alto), T, U, r, r, n)
    for k in range(n): j = (k + 1) % n; cara(S, [A[k], A[j], B[j], B[k]], borde, pt(0), nom + "_c", bone)
    C, D = elipse(pt(alto), T, U, r * .82, r * .82, n), elipse(pt(alto - .006), T, U, r * .80, r * .80, n)
    for k in range(n): j = (k + 1) % n; cara(S, [B[k], B[j], C[j], C[k]], borde, pt(-.1), nom + "_b", bone); cara(S, [C[k], C[j], D[j], D[k]], borde, tuple(2 * q - v for q, v in zip(D[k], pt(alto))), nom + "_b", bone)
    cara(S, D, kind, pt(-.1), nom, bone)
CIERRES = [(.68, 1.37), (1.20, 1.52), (.81, 1.235), (1.19, 1.29)]                     # cierres del panel del morro (s, h)
def detalle_morro(S):
    P = Piel(S, ("fus",))
    # tapa redonda negra de la punta
    loft(S, [disco((0, s, 1.245), 1, r, 16) for s, r in ((.07, .090), (.015, .088), (-.018, .074), (-.032, .045), (-.036, .015))], "negro", "punta", FUS, zona=lambda n: "punta")
    for sx in (1, -1):
        n = "i" if sx > 0 else "d"
        boton(S, P, sx, .215, 1.195, .052, .010, "lente", "negro", "len1" + n); boton(S, P, sx, .345, 1.205, .050, .012, "lente_azul", "negro", "len2" + n)
        boton(S, P, sx, .625, 1.105, .030, .010, "negro", "turquesa", "aro" + n, 12)
        for k, (s, h) in enumerate(CIERRES): boton(S, P, sx, s, h, .017, .006, "metal", "metal", "cie%s%d" % (n, k), 8)
        # sonda doble: brazo hacia fuera y abajo con dos tubos hacia delante, de punta clara
        a, _ = P.normal(sx, 1.76, 1.25); q = lambda x, h, ds=0: (sx * x, 1.76 + ds, h); x0 = abs(a[0]); perf = ((-.07, 0), (-.045, .034), (.035, .034), (.07, 0), (.035, -.034), (-.045, -.034))
        loft(S, [[(sx * x, 1.76 + e, h + f) for e, f in perf] for x, h in ((x0 - .03, 1.262), (x0 + .09, 1.215), (x0 + .28, 1.12), (x0 + .295, 1.112))], "verde", "sonda" + n, FUS, zona=arriba_abajo("sonda" + n))
        for x, h in ((x0 + .13, 1.193), (x0 + .262, 1.128)):
            tubo(S, q(x, h), q(x, h, -.21), .020, "verde", 8, FUS, .016, True, "tubo" + n); tubo(S, q(x, h, -.21), q(x, h, -.40), .014, "claro", 8, FUS, .011, True, "tubp" + n)
        # peldano plegado y su chapa
        b, _ = P.normal(sx, 2.17, .95); loft(S, [[(b[0] + sx * d, s, h) for s, h in ((2.07, .955), (2.27, .955), (2.25, .935), (2.09, .935))] for d in (-.02, .055)], "negro", "peldano" + n, FUS, zona=arriba_abajo("peldano" + n))
    # pieza baja sobre el morro (chapa con dos nervios) y bandeja de la panza
    T = lambda s: next(a[1] + (b[1] - a[1]) * (s - a[0]) / (b[0] - a[0]) for a, b in zip(MORRO_E, MORRO_E[1:]) if a[0] <= s <= b[0])
    for x in (-.075, .075): loft(S, [[(x + e, s, h) for s, h in ((.80, T(.80) - .02), (.80, T(.80) + .012), (.90, T(.90) + .045), (1.05, T(1.05) + .05), (1.09, T(1.09) + .01), (1.09, T(1.09) - .02))] for e in (-.012, .012)], "negro", "nervio%d" % (x > 0), FUS, zona=dentro_fuera("nervio%d" % (x > 0)))
    loft(S, [[(x, s, h + d) for x, h in ((-.075, T(s)), (.075, T(s))) for d in ((.035, -.02) if x < 0 else (-.02, .035))] for s in (.93, 1.06)], "negro", "nervio_t", FUS)
    loft(S, [[(-w, s, .66), (-w, s, b + .03), (-w + .04, s, b), (w - .04, s, b), (w, s, b + .03), (w, s, .66)] for s, w, b in ((1.62, .30, .64), (1.70, .335, .555), (1.80, .34, .532), (2.45, .34, .530), (2.70, .30, .56), (2.76, .28, .60))], "verde", "bandeja", FUS, zona=lambda n: "bandeja_b" if n[2] < -.6 else "bandeja_f" if n[1] < -.6 else dentro_fuera("bandeja")(n))
class Piel:
    """Punto de la piel de un costado: rayo horizontal desde fuera contra las caras ya hechas del fuselaje, la deriva y la quilla."""
    def __init__(self, S, pre=("fus", "der", "qui")):
        import numpy as np
        T = []
        for f in S.faces:
            if str(f["chart"]).startswith(pre):
                p = [((a[0] - X0) / M, (a[1] - MORRO) / M, (a[2] - Z0) / M) for a in f["pts"]]; T += [(p[0], p[k], p[k + 1]) for k in range(1, len(p) - 1)]
        self.T = np.array(T); self.np = np
    def x(self, sx, s, h):
        a, b, c = self.T[:, 0], self.T[:, 1], self.T[:, 2]; np = self.np
        d = (b[:, 1] - a[:, 1]) * (c[:, 2] - a[:, 2]) - (c[:, 1] - a[:, 1]) * (b[:, 2] - a[:, 2]); ok = abs(d) > 1e-9; d = np.where(ok, d, 1)
        u = ((s - a[:, 1]) * (c[:, 2] - a[:, 2]) - (c[:, 1] - a[:, 1]) * (h - a[:, 2])) / d; v = ((b[:, 1] - a[:, 1]) * (h - a[:, 2]) - (s - a[:, 1]) * (b[:, 2] - a[:, 2])) / d
        g = ok & (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6); X = (a[:, 0] + u * (b[:, 0] - a[:, 0]) + v * (c[:, 0] - a[:, 0]))[g]
        return (float((X * sx).max()) * sx, s, h)
    def z(self, x, s):
        """Altura de la piel vista desde arriba en (x, s)."""
        a, b, c = self.T[:, 0], self.T[:, 1], self.T[:, 2]; np = self.np; d = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (c[:, 0] - a[:, 0]) * (b[:, 1] - a[:, 1]); ok = abs(d) > 1e-9; d = np.where(ok, d, 1)
        u = ((x - a[:, 0]) * (c[:, 1] - a[:, 1]) - (c[:, 0] - a[:, 0]) * (s - a[:, 1])) / d; v = ((b[:, 0] - a[:, 0]) * (s - a[:, 1]) - (x - a[:, 0]) * (b[:, 1] - a[:, 1])) / d
        g = ok & (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6); return float((a[:, 2] + u * (b[:, 2] - a[:, 2]) + v * (c[:, 2] - a[:, 2]))[g].max())
    def normal(self, sx, s, h, d=.02):
        """Punto de la piel y normal hacia fuera."""
        a, b, c, e = self.x(sx, s - d, h), self.x(sx, s + d, h), self.x(sx, s, h - d), self.x(sx, s, h + d); n = sg.norm(sg.cross(sg.sub(b, a), sg.sub(e, c)))
        return self.x(sx, s, h), n if n[0] * sx > 0 else sg.mul(n, -1)

PINTADAS = {"verde", "pala", "filtro", "tubo"}                                        # materiales que llevan camuflaje, rotulos o lineas
def reparte(S):
    """Reparto del atlas: las piezas lisas de un solo color ocupan poco, y el camuflaje y los rotulos se llevan la resolucion."""
    G = {}
    for f in S.faces: G.setdefault(f["chart"], set()).add(f["kind"])
    for f in S.faces: k = G[f["chart"]]; c = str(f["chart"]); f["esc"] = .15 if not k & PINTADAS else .45 if k == {"pala"} else .7 if "tubo" in k else .35 if c.startswith(("vis_", "tubo", "sonda", "luze", "salida", "lama")) else 1.0
# Puntos de los efectos del juego que en la plantilla no caen donde toca en este modelo. Son huesos nuevos (con T al final) que se
# añaden al esqueleto, y ES_TIGRE.ftsxml apunta a ellos, como hace el Blackhawk del mod con su rotor de cola. (hueso padre, (x, s, h), media vuelta)
HUESOS = {"Box02T": ("Airplane tail", (-.13, 13.09, 2.92), True),                    # el rotor de cola se dibuja a 10,5 unidades del hueso; en el Tigre va a la derecha
          "fx_MachineGunT": ("Machine gun02", (0, -.94, 1.15), False),               # boca del canon
          "fx_PROJECTILE_01T": ("wing02", (-1.55, 4.20, 1.30), False), "fx_PROJECTILE_02T": ("wing02", (-1.34, 4.20, .98), False),        # tubos Spike
          "fx_PROJECTILE_03T": ("wing01", (1.34, 4.20, .98), False), "fx_PROJECTILE_04T": ("wing01", (1.55, 4.20, 1.30), False)}
def build():
    S = sg.Ship(); cuerpo(S); cabina(S, abre_cabina(S)); carenado(S); capos(S); lomo(S); cola(S)
    alas(S); estabilizador(S); tren(S); visor(S); tomas(S); canon(S); rotor(S); rotor_cola(S); detalle_cola(S); detalle_morro(S); costados(S); soportes(S); reparte(S); return S

def normales(verts, corte=.80):
    """Luz suave: en cada punto se promedian las normales de las caras vecinas que forman poco angulo; los cantos quedan vivos."""
    G = {}
    for v in verts: G.setdefault(tuple(round(c, 2) for c in v["pos"]), []).append(v)
    for k, g in G.items():
        cc = .996 if k in DUROS else corte; N = list({tuple(round(c, 4) for c in v["normal"]) for v in g})
        for v in g: n = v["normal"]; v["_n"] = sg.norm(tuple(map(sum, zip(*[m for m in N if sg.dot(m, n) > cc])))) if len(N) > 1 else n
    for v in verts: v["normal"] = v.pop("_n")

# ----------------------------------------------------------------------------- camuflaje
# Manchas en (s, h) medidas en las fotos aplanadas sobre la piel: costado derecho, del ET-709; costado izquierdo y lomo, de las
# otras imagenes. Base marron; encima el verde y encima el negro. La diagonal oscura del capo derecho del ET-709 y el bloque de
# debajo del ala son sombras (de una pala y del ala), no pintura.
VERDE, MARRON, NEGRO = (116, 138, 102), (135, 99, 67), (57, 60, 65)
CAMO = {1: {"v": [[(4.98, 3.7), (4.88, 3.42), (4.74, 3.15), (4.62, 2.98), (4.44, 2.85), (4.38, 2.6), (4.46, 2.3), (4.62, 2.04), (4.60, 1.92), (4.40, 1.78), (4.12, 1.58), (3.94, 1.30), (3.88, 1.05), (3.94, .80), (4.08, .60), (4.15, .30), (5.9, .30), (6.0, .5), (6.0, 1.2), (5.9, 2.0), (6.0, 2.9), (6.4, 3.2), (6.6, 3.7)],
                  [(7.45, 3.0), (7.5, 2.7), (7.6, 2.45), (7.66, 2.2), (7.70, 2.0), (7.88, 1.86), (8.2, 1.74), (8.42, 1.5), (8.54, 1.2), (8.60, .95), (8.64, .7), (8.65, .3), (10.6, .3), (10.6, .9), (10.8, 1.4), (12.2, 1.75), (12.8, 2.3), (13.2, 3.0), (13.1, 3.6), (12.0, 3.2), (9.5, 3.0)]],
            "n": [[(-.3, 1.9), (.6, 1.75), (.95, 1.62), (1.2, 1.54), (1.42, 1.38), (1.50, 1.15), (1.64, 1.0), (1.92, .78), (2.05, .58), (2.05, .2), (-.3, .2)],
                  [(6.2, 3.7), (6.12, 3.45), (6.0, 3.2), (5.86, 3.0), (5.6, 2.9), (5.45, 2.65), (5.36, 2.4), (5.22, 2.12), (5.4, 1.93), (5.6, 1.75), (5.7, 1.5), (5.67, 1.2), (5.56, .9), (5.38, .62), (5.3, .3), (6.0, .3), (6.15, .62), (6.4, .85), (6.75, 1.14), (6.96, 1.36), (6.72, 1.62), (6.5, 1.92), (6.36, 2.12), (6.42, 2.4), (6.5, 2.75), (6.62, 2.95), (6.76, 3.1), (6.88, 3.35), (7.1, 3.7)],
                  [(10.9, 1.95), (10.78, 1.78), (10.42, 1.5), (10.28, 1.2), (10.18, .85), (10.1, .6), (9.8, .2), (10.85, .2), (10.83, .6), (10.95, .9), (11.15, 1.2), (11.45, 1.45), (11.8, 1.48), (12.1, 1.48), (12.45, 1.65), (12.6, 1.98), (12.8, 2.24), (13.2, 2.45), (13.7, 2.58), (14.3, 2.65), (14.3, 3.0), (13.72, 3.02), (13.45, 3.14), (13.28, 3.32), (13.2, 3.6), (13.0, 3.6), (12.9, 3.0), (12.75, 2.72), (12.66, 2.5), (12.53, 2.29), (12.32, 2.07), (12.0, 1.89), (11.55, 1.83), (11.2, 1.84)]]},
        -1: {"v": [[(5.5, 3.7), (5.4, 3.43), (5.0, 3.30), (4.79, 3.15), (4.66, 2.98), (4.54, 2.8), (4.50, 2.55), (4.56, 2.3), (4.68, 2.08), (4.62, 1.94), (4.42, 1.80), (4.15, 1.64), (3.96, 1.36), (3.88, 1.08), (3.93, .84), (4.05, .64), (4.1, .3), (6.0, .3), (6.1, 1.2), (6.0, 2.0), (6.0, 2.9), (6.4, 3.2), (6.6, 3.7)],
                   [(7.5, 3.0), (7.52, 2.68), (7.74, 2.38), (7.88, 2.06), (7.98, 1.82), (8.12, 1.72), (8.32, 1.48), (8.43, 1.22), (8.5, .95), (8.54, .7), (8.55, .3), (10.6, .3), (10.6, .9), (10.8, 1.4), (12.2, 1.7), (12.7, 2.3), (12.9, 3.0), (12.9, 3.6), (12.0, 3.2), (9.5, 3.0)]],
             "n": [[(-.3, 1.9), (.6, 1.75), (.95, 1.62), (1.15, 1.56), (1.37, 1.48), (1.56, 1.28), (1.72, 1.12), (1.82, .95), (1.9, .74), (1.96, .56), (1.96, .2), (-.3, .2)],
                   [(6.25, 3.7), (6.06, 3.40), (6.0, 3.22), (5.92, 3.08), (5.80, 2.96), (5.66, 2.88), (5.44, 2.55), (5.22, 2.2), (5.32, 2.06), (5.58, 1.92), (5.9, 1.6), (5.98, 1.2), (5.9, .9), (5.72, .66), (5.6, .3), (6.3, .3), (6.45, .62), (6.62, .78), (6.82, .92), (7.08, 1.1), (7.30, 1.32), (7.28, 1.46), (7.05, 1.58), (6.8, 1.72), (6.58, 1.9), (6.5, 2.08), (6.5, 2.4), (6.55, 2.8), (6.78, 2.9), (6.74, 3.1), (6.54, 3.4), (6.5, 3.7)],
                   [(11.05, 1.95), (10.95, 1.76), (10.45, 1.5), (10.34, 1.28), (10.27, 1.05), (10.24, .8), (10.0, .5), (9.8, .2), (11.0, .2), (10.97, .55), (10.95, .78), (11.02, .92), (11.22, 1.12), (11.48, 1.34), (12.1, 1.36), (12.27, 1.5), (12.42, 1.76), (12.58, 2.06), (12.76, 2.3), (12.97, 2.5), (13.2, 2.62), (13.6, 2.7), (14.3, 2.72), (14.3, 3.0), (13.75, 3.0), (13.45, 3.12), (13.28, 3.32), (13.2, 3.6), (12.8, 3.6), (12.72, 2.95), (12.69, 2.7), (12.66, 2.48), (12.57, 2.24), (12.41, 2.04), (12.20, 1.9), (11.9, 1.83), (11.5, 1.80), (11.2, 1.86)]]}}
CAMO_ALA = {"n": [[(-.6, 4.50), (.45, 4.485), (1.38, 4.63), (1.47, 4.68), (1.47, 4.95), (1.45, 5.3), (1.48, 5.7), (1.48, 6.4), (-.6, 6.4)]], "m": [[(-.6, 3.8), (.98, 3.8), (.98, 4.45), (.94, 4.56), (.80, 4.60), (-.6, 4.56)]]}      # cara de arriba de las alas (|x|, s)
LISAS = (("est", MARRON), ("placa", MARRON), ("luze", MARRON), ("vis", MARRON), ("bal", MARRON), ("fil_ic", MARRON), ("fil_dc", MARRON), ("plato", VERDE), ("esci", VERDE), ("escd", VERDE), ("punta", VERDE), ("art", VERDE), ("sop", VERDE),
         ("conopod", NEGRO), ("pod", NEGRO), ("brazo", NEGRO))                              # piezas de un solo tono
class Mancha:
    """Distancia con signo (+ dentro) a un grupo de contornos suavizados, en una rejilla que se lee con interpolacion."""
    PASO = .02
    def __init__(self, Ps, u0, u1, v0, v1):
        import numpy as np
        self.np, self.u0, self.v0 = np, u0, v0; U, V = np.meshgrid(np.arange(u0, u1, self.PASO), np.arange(v0, v1, self.PASO)); F = np.full(U.shape, -9.0)
        for P in Ps:
            for _ in range(3): P = [q for a, b in zip(P, P[1:] + P[:1]) for q in ((a[0] * .75 + b[0] * .25, a[1] * .75 + b[1] * .25), (a[0] * .25 + b[0] * .75, a[1] * .25 + b[1] * .75))]
            d2 = np.full(U.shape, 1e9); den = np.zeros(U.shape, bool)
            for (ax, ay), (bx, by) in zip(P, P[1:] + P[:1]):
                ex, ey = bx - ax, by - ay; l = ex * ex + ey * ey
                if l < 1e-12: continue
                k = np.clip(((U - ax) * ex + (V - ay) * ey) / l, 0, 1); d2 = np.minimum(d2, (U - ax - k * ex) ** 2 + (V - ay - k * ey) ** 2)
                if ay != by: den ^= ((ay > V) != (by > V)) & (U < ex * (V - ay) / (by - ay) + ax)
            F = np.maximum(F, np.where(den, 1, -1) * np.sqrt(d2))
        self.F = F
    def __call__(self, u, v):
        np = self.np; a = np.clip((u - self.u0) / self.PASO, 0, self.F.shape[1] - 1.001); b = np.clip((v - self.v0) / self.PASO, 0, self.F.shape[0] - 1.001); i, j = a.astype(int), b.astype(int); p, q = a - i, b - j; F = self.F
        return (F[j, i] * (1 - p) + F[j, i + 1] * p) * (1 - q) + (F[j + 1, i] * (1 - p) + F[j + 1, i + 1] * p) * q
def camufla(base, charts, density, to_px, K):
    """Pinta cada pixel de las caras de camuflaje segun el punto del helicoptero que le toca. En los costados manda la mancha de su
    lado; en el lomo y la panza se pasa poco a poco de la de un lado a la del otro, asi que los bordes cruzan sin escalones."""
    import numpy as np
    L = {(sx, c): Mancha(CAMO[sx][c], -.4, 14.5, .1, 3.8) for sx in (1, -1) for c in "vn"}; Al = {c: Mancha(CAMO_ALA[c], 0, 2.6, 3.9, 6.0) for c in "nm"}
    A = np.asarray(base).astype(np.float32).copy(); V, R, N = (np.array(c, np.float32) for c in (VERDE, MARRON, NEGRO)); w = 1.0 / (density * M * K)
    tapa_ = lambda C, f, col, e: C + (np.clip(f / e + .5, 0, 1) * 1.0)[:, None] * (col - C)
    for c in charts:
        fs = [f for f in c["faces"] if f["kind"] in ("verde", "filtro")]
        if not fs: continue
        key = str(c["key"]); lisa = next((col for k, col in LISAS if key.startswith(k)), None); n0 = sg.cross(c["R"], c["U"]); k = density * c["k"] * K; e = max(.012, 1.2 * w / c["k"])
        xs = [p[0] - X0 for f in c["faces"] for p in f["pts"]]
        if min(xs) < -.4 and max(xs) > .4:                                                                              # pieza a caballo del eje: su semiancho a lo largo de s
            B = {}
            for f in c["faces"]:
                P = [m3(p) for p in f["pts"]]
                for a, b in zip(P, P[1:] + P[:1]):
                    for q in range(6): s = a[1] + (b[1] - a[1]) * q / 5; g = round(s * 10); B[g] = max(B.get(g, 0), abs(a[0] + (b[0] - a[0]) * q / 5))
            ks = sorted(B); ancho = lambda s: np.maximum(np.interp(s * 10, ks, [B[g] for g in ks]), .02)
        else: ancho = None
        for f in fs:
            P = [tuple(v * K for v in to_px(c, p)) for p in f["pts"]]; x0, y0 = [int(min(p[i] for p in P)) - 4 for i in (0, 1)]; x1, y1 = [int(max(p[i] for p in P)) + 5 for i in (0, 1)]
            x0, y0, x1, y1 = max(0, x0), max(0, y0), min(base.width, x1), min(base.height, y1); m = Image.new("L", (x1 - x0, y1 - y0), 0); d = ImageDraw.Draw(m); T = [(a - x0, b - y0) for a, b in P]; d.polygon(T, fill=255); d.line(T + T[:1], fill=255, width=5)
            if max(x1 - x0, y1 - y0) < 16: d.rectangle((0, 0, x1, y1), fill=255)
            yy, xx = np.nonzero(np.asarray(m)); n = f["n"]; nn = sg.dot(n, n0); ru = (xx + x0 + .5 - c["px"] * K) / k + c["x0"]; uu = c["y1"] - (yy + y0 + .5 - c["py"] * K) / k
            if abs(nn) > .08: ww = (sg.dot(n, f["pts"][0]) - ru * sg.dot(n, c["R"]) - uu * sg.dot(n, c["U"])) / nn
            else: ww = np.full(ru.shape, sum(sg.dot(p, n0) for p in f["pts"]) / len(f["pts"]))
            X, S_, H = [(ru * c["R"][i] + uu * c["U"][i] + ww * n0[i] - o) / M for i, o in ((0, X0), (1, MORRO), (2, Z0))]
            if key.startswith("ala"):
                C = np.repeat(V[None], len(X), 0)
                if n[2] > -.3: C = tapa_(C, Al["n"](abs(X), S_), N, e)
                C = tapa_(C, Al["m"](abs(X), S_), R, e)
            elif lisa is not None: C = np.repeat(np.array(lisa, np.float32)[None], len(X), 0)
            else:
                t = np.clip(X / ancho(S_), -1, 1) if ancho else np.full(X.shape, 1.0 if sum(xs) > 0 else -1.0)
                C = np.repeat(R[None], len(X), 0)
                for q, col in (("v", V), ("n", N)): C = tapa_(C, L[1, q](S_, H) * (1 + t) / 2 + L[-1, q](S_, H) * (1 - t) / 2, col, e)
            if key.startswith("cap"):                                                      # hollin detras de los escapes
                g = .72 * np.exp(-((abs(X) - ESCAPE[1]) / .24) ** 2) * np.clip((S_ - 7.95) / .5, 0, 1) * np.exp(-np.clip(S_ - 8.45, 0, 9) / .28) * np.clip((H - 2.0) / .25, 0, 1); C = C + g[:, None] * (np.array((48, 46, 43), np.float32) - C)
                C[((abs(X) - ESCAPE[1]) / ESCAPE[3]) ** 2 + ((S_ - ESCAPE[0]) / ESCAPE[2]) ** 2 < 1] = COLOURS["escape"]              # piel que asoma dentro del escape
            z = 1 + .022 * np.sin(3.1 * S_ + 4.3 * H + 1.7 * X) + .018 * np.sin(7.7 * S_ - 5.9 * H + 6.1 * X + 1) + .012 * np.sin(17 * S_ + 13 * H + 9 * X + 2)       # tono desigual de la pintura usada
            if abs(n[2]) < .7: z = z * (1 - .05 * np.clip(np.sin(41 * S_) * np.sin(15.3 * S_ + 1) - .35, 0, 1))                                                  # regueros verticales
            if f["kind"] == "filtro": z = z * .86
            A[yy + y0, xx + x0] = C * (z * (1 - .10 * np.clip((.85 - H) / .4, 0, 1)))[:, None]
    base.paste(Image.fromarray(np.clip(A, 0, 255).astype(np.uint8)))

# ----------------------------------------------------------------------------- pintura
ROJO, AMARILLO = (178, 44, 46), (226, 178, 44)
COLOURS = {"verde": VERDE, "hueco": (30, 31, 30), "goma": (44, 44, 45), "llanta": (58, 61, 60), "tren": (62, 66, 62), "negro": (50, 53, 54), "pala": (92, 108, 82), "metal": (128, 130, 128), "claro": (196, 200, 196), "blanco": (236, 238, 232), "rojo": (190, 32, 34), "luz_v": (40, 150, 80), "amarillo": (214, 170, 40), "negro2": (36, 38, 40), "canon": (74, 78, 82), "lente": (22, 24, 28), "lente_azul": (74, 124, 196), "turquesa": (60, 160, 164),
            "interior": (52, 60, 68), "consola": (76, 84, 92), "cojin": (128, 112, 82), "pantalla": (44, 78, 92), "junta": (120, 130, 128), "mono": (86, 94, 68), "chaleco": (62, 68, 54), "casco": (72, 80, 66), "visera": (18, 20, 24), "piel": (176, 132, 104), "guante": (50, 52, 46),
            "filtro": (84, 90, 88), "azul": (40, 74, 168), "escape": (84, 78, 72), "escape2": (44, 41, 39), "tubo": (52, 66, 50), "tubo2": (78, 86, 62), "naranja": (206, 104, 40), "alerta": (112, 88, 64), "ventana": (44, 62, 84), "celeste": (112, 158, 190), "claro2": (150, 160, 162)}
VENTANA_M = [(.12, 1.195), (.13, 1.24), (.165, 1.28), (.23, 1.30), (.455, 1.315), (.425, 1.105), (.23, 1.10), (.165, 1.115), (.13, 1.15)]         # ventana de los sensores
PLAIN, GRIME = set(COLOURS), 0.3
def cierra(L): return L + L[:1]
def ensancha(W, d):
    """Poligono convexo con cada lado movido d hacia fuera."""
    c = (sum(p[0] for p in W) / len(W), sum(p[1] for p in W) / len(W)); R = []
    for a, b in zip(W, W[1:] + W[:1]):
        l = math.dist(a, b); n = ((b[1] - a[1]) / l, (a[0] - b[0]) / l); g = 1 if n[0] * (a[0] - c[0]) + n[1] * (a[1] - c[1]) > 0 else -1; n = (n[0] * g, n[1] * g); R.append((n, n[0] * a[0] + n[1] * a[1] + d))
    out = []
    for (m, p), (n, q) in zip(R[-1:] + R[:-1], R): k = m[0] * n[1] - m[1] * n[0]; out.append(((p * n[1] - q * m[1]) / k, (m[0] * q - n[0] * p) / k))
    return out
def extra(img, d, charts, density, to_px):
    K = 2; base = Image.new("RGB", (img.width * K, img.height * K), COLOURS["verde"]); D = ImageDraw.Draw(base)
    for c in charts:
        for f in c["faces"]:
            P = [tuple(v * K for v in to_px(c, p)) for p in f["pts"]]; D.polygon(P, fill=COLOURS[f["kind"]]); D.line(P + P[:1], fill=COLOURS[f["kind"]], width=6)
            if max(max(p[i] for p in P) - min(p[i] for p in P) for i in (0, 1)) < 6: x, y = P[0]; D.rectangle((x - 4, y - 4, x + 4, y + 4), fill=COLOURS[f["kind"]])        # caras diminutas: que no asome el fondo
    camufla(base, charts, density, to_px, K); Lz = Lienzo(base, charts, density, to_px, K)
    for sx in (1, -1):
        for V in VENTANAS:                                                                     # marcos: junta clara de sellado y contorno del panel
            Lz.linea(cierra([(sx, s, h) for s, h in ensancha(V, .012)]), (-sx, 0, 0), COLOURS["junta"], .018, solo="fus"); Lz.linea(cierra([(sx, s, h) for s, h in ensancha(V, .055)]), (-sx, 0, 0), .66, .010, solo="fus")
    linea = .66                                                                                # color < 1: el tono que hay debajo, mas oscuro
    for a, b, w0, w1 in TECHO: Lz.linea(cierra([(x, s, 4) for x, s in ensancha([(-w0, a), (w0, a), (w1, b), (-w1, b)], .010)]), (0, 0, -1), COLOURS["junta"], .016, solo="fus")
    for sx in (1, -1):                                                                         # lomo y motores
        e = (-sx, 0, 0); Lz.poligono([(sx, 8.19, 2.115), (sx, 8.49, 2.10), (sx, 8.47, 1.93), (sx, 8.19, 1.92)], e, COLOURS["hueco"], solo="cap"); Lz.linea([(sx, s, h) for s, h in ((8.15, 2.15), (8.53, 2.135), (8.51, 1.89), (8.15, 1.88), (8.15, 2.15))], e, linea, .012, solo="cap")
        Lz.poligono([(sx, 7.92, 2.05), (sx, 8.12, 2.03), (sx, 8.10, 1.925), (sx, 7.92, 1.935)], e, COLOURS["hueco"], solo="cap")
        Lz.linea([(sx, 7.12, 2.72), (sx, 7.12, 1.98)], e, linea, .010, solo="cap"); Lz.linea([(sx, 7.62, 2.60), (sx, 7.62, 1.96)], e, linea, .010, solo="cap")
        Lz.linea([(sx, 6.07, 3.38), (sx, 5.92, 2.95)], e, linea, .010, solo="car"); Lz.linea([(sx, 6.75, 3.20), (sx, 6.75, 2.90)], e, linea, .010, solo="car")
        Lz.poligono([(sx * .33, 7.16, 4), (sx * .52, 7.18, 4), (sx * .52, 7.38, 4), (sx * .33, 7.40, 4)], (0, 0, -1), COLOURS["hueco"], solo="cap")
        Lz.linea([(sx * .23, 6.62, 4), (sx * .29, 6.86, 4)], (0, 0, -1), COLOURS["hueco"], .025, solo="car")
    Lz.poligono([(-.36, 6.80, 4), (.36, 6.80, 4), (.36, 7.335, 4), (-.36, 7.335, 4)], (0, 0, -1), COLOURS["hueco"], solo="cap")        # suelo de la salida de detras
    Lz.elipse((0, 5.18, 4), .31, .46, (0, 0, -1), COLOURS["hueco"], plano="xs", solo="car"); Lz.elipse((.05, 6.35, 4), .055, .055, (0, 0, -1), COLOURS["rojo"], plano="xs", solo="car")
    Lz.poligono([(-.30, 0, 3.39), (.30, 0, 3.39), (.32, 0, 3.25), (-.32, 0, 3.25)], (0, 1, 0), COLOURS["hueco"], solo="car_f")
    if PALAS:
        for k in range(4):
            R, T = ejes_pala(k); Pt = lambda q, d: (R[0] * q + T[0] * d, 5.13 + R[1] * q + T[1] * d, 0)
            for z in (1, -1):
                e = (0, 0, -z); Lz.poligono([Pt(.90, .08), Pt(.96, .08), Pt(.96, -.08), Pt(.90, -.08)], e, COLOURS[BANDAS[k]], solo="pala%d" % k)
                Lz.poligono([Pt(1.62, .195), Pt(5.5, .195), Pt(5.5, .155), Pt(1.62, .155)], e, COLOURS["claro"], solo="pala%d" % k)
    if True:                                                                                   # costados: juntas, puertas, rejillas y tapas
        osc = COLOURS["hueco"]; caja_l = lambda s0, h0, s1, h1: [(s0, h0), (s1, h0), (s1, h1), (s0, h1), (s0, h0)]
        for sx in (1, -1):
            e = (-sx, 0, 0); W = lambda L, a=.010, c=linea: Lz.linea([(sx, s, h) for s, h in L], e, c, a, solo="fus"); Pg = lambda L, c=osc: Lz.poligono([(sx, s, h) for s, h in L], e, c, solo="fus")
            W([(5.78, 1.92), (6.42, 1.92), (6.46, 1.86), (6.46, .74), (6.40, .68), (5.84, .68), (5.78, .74), (5.78, 1.92)], .012); W(caja_l(5.88, 1.32, 6.34, 1.84)); W(caja_l(5.88, .76, 6.34, 1.24))                    # puerta de detras del ala
            W([(6.56, 1.86), (7.20, 1.80), (7.24, 1.74), (7.24, .74), (7.18, .69), (6.56, .68), (6.56, 1.86)], .012)
            W([(8.12, 1.86), (8.12, .68)], .012); W([(8.12, 1.36), (9.40, 1.31), (11.40, 1.30)]); W([(10.62, 1.68), (10.55, 1.30), (10.60, .80)], .012); W([(8.55, 1.74), (9.10, 1.62), (9.10, 1.36)])
            W([(3.62, 1.72), (3.62, .66)]); W([(4.45, 2.02), (4.45, .66)]); W([(1.50, .80), (3.62, .72), (5.78, .66)]); W([(4.45, 2.60), (4.45, 2.20)]); W([(4.90, 2.88), (4.90, 2.10)]); W(caja_l(4.58, 2.38, 4.74, 2.60))
            for k in range(9): Lz.elipse((sx, 3.70, .80 + k * .095), .006, .006, e, linea, solo="fus")
            Pg([(3.93, .965), (4.24, .965), (4.24, 1.02), (4.17, 1.09), (4.00, 1.09), (3.93, 1.03)]); Pg([(5.05, 1.96), (5.10, 2.07), (5.28, 2.07), (5.33, 1.96), (5.28, 1.935), (5.10, 1.935)], .72)
            Lz.elipse((sx, 2.44, .88), .075, .075, e, linea, solo="fus"); Lz.elipse((sx, 2.44, .88), .064, .064, e, .999, solo="fus")
        W = lambda sx, L, a=.010, c=linea: Lz.linea([(sx, s, h) for s, h in L], (-sx, 0, 0), c, a, solo="fus")
        Lz.poligono([(1, 3.40, 1.26), (1, 3.57, 1.26), (1, 3.57, .92), (1, 3.40, .92)], (-1, 0, 0), osc, solo="fus")                                                   # solo izquierda: hueco, lamas y banda estriada
        W(1, caja_l(3.88, 1.31, 4.10, 1.47))
        for k in range(5): W(1, [(3.905, 1.335 + k * .028), (4.075, 1.335 + k * .028)], .012, osc)
        W(1, [(4.54, .72), (4.54, 1.62), (4.62, 1.74)]); W(1, [(4.72, .72), (4.72, 1.56), (4.84, 1.66)])
        W(1, [(5.18, 1.58), (5.27, 1.49), (5.18, 1.40), (5.09, 1.49), (5.18, 1.58)])
        Lz.elipse((1, 4.62, 2.27), .035, .055, (-1, 0, 0), osc, solo="fus")
        Lz.poligono([(-1, 6.60, .985), (-1, 7.18, .945), (-1, 7.18, .83), (-1, 6.60, .85)], (1, 0, 0), osc, solo="fus")                                                  # solo derecha: rejilla larga y panel
        W(-1, [(4.54, .72), (4.54, 1.62)]); W(-1, [(4.72, .72), (4.72, 1.62)])
        for k in range(12): W(-1, [(6.66 + k * .044, .96 - k * .003), (6.66 + k * .044, .865 - k * .001)], .010, .999)
        W(-1, caja_l(7.34, .82, 7.80, 1.25), .012)
        Lz.linea([(.13, s, 4) for s in (9.30, 11.0)], (0, 0, -1), linea, .010, solo="fus"); Lz.linea([(-.13, s, 4) for s in (9.30, 11.0)], (0, 0, -1), linea, .010, solo="fus")   # lomo del puro
    for sx in (1, -1):                                                                         # morro
        e = (-sx, 0, 0); Lz.poligono([(sx, s, h) for s, h in VENTANA_M], e, (46, 49, 52), solo="fus"); W = lambda L, a=.012, c=linea: Lz.linea([(sx, s, h) for s, h in L], e, c, a, solo="fus")
        W(VENTANA_M + VENTANA_M[:1]); W([(.56, 1.46), (.60, 1.38), (.635, 1.25), (.64, 1.14)]); W([(.64, 1.14), (1.42, 1.12)]); W([(1.30, 1.70), (1.42, 1.60), (1.42, 1.12)], .03, .84); W([(1.42, 1.12), (1.58, .76)], .03, .84)
        for s, h in CIERRES: Lz.elipse((sx, s, h), .045, .032, e, .78, solo="fus")
        for k in range(26): Lz.elipse((sx, .70 + k * .028, 1.095), .004, .004, e, linea, solo="fus")
        W([(1.86, .97), (1.98, .97), (1.98, .83), (1.86, .83), (1.86, .97)]); Lz.elipse((sx, 1.92, .90), .03, .035, e, linea, solo="fus")
    for sx in (1, -1):
        Lz.poligono([(sx, 10.99, 1.625), (sx, 11.31, 1.625), (sx, 11.17, 1.40), (sx, 11.08, 1.40)], (-sx, 0, 0), COLOURS["hueco"])           # rejilla de la cola
        Lz.poligono([(sx, 11.80, 1.14), (sx, 11.92, 1.14), (sx, 11.92, 1.02), (sx, 11.81, 1.02)], (-sx, 0, 0), COLOURS["hueco"], solo="fus")
        Lz.poligono([(sx, 11.70, .72), (sx, 11.80, .72), (sx, 11.78, .56), (sx, 11.69, .56)], (-sx, 0, 0), COLOURS["hueco"], solo="qui")
    for k in range(3 if PALAS else 0):                                                         # borde de ataque blanco de las palas de cola
        w = math.radians(90 + 120 * k); R = (math.cos(w), math.sin(w)); T = (math.sin(w), -math.cos(w)); P = lambda a, d: (-1, 13.09 + R[0] * a + T[0] * d, 2.92 + R[1] * a + T[1] * d)
        for e in (1, -1): Lz.poligono([P(.45, .12), P(1.28, .115), P(1.28, .085), P(.45, .085)], (e, 0, 0), COLOURS["blanco"], solo="pcola%d" % k)
    marcas(Lz); global FALLOS; FALLOS = Lz.fallos
    img.paste(base.resize(img.size, Image.BOX))

CREMA, ROTULO = (206, 190, 152), (30, 32, 34)
def escudo(n=640):
    """Escudo del Batallon de Helicopteros de Ataque I (Almagro) en blanco y negro, como en el morro del ET-709: corona, dos palas en
    aspa y escudo negro con dos fusiles cruzados y un helicoptero de frente. Dibujo simplificado propio. Devuelve RGBA."""
    W, H = int(n * .80), n; im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); B, G = (252, 252, 248, 255), (22, 23, 25, 255); u = n / 100.0; X = lambda *P: [(W / 2 + x * u, y * u) for x, y in P]
    for g, col in ((2.4, G), (0, B)):                                                          # palas en aspa, con su escalon
        for sx in (1, -1): d.polygon(X(*[(sx * x, y) for x, y in ((-37 - g, 14), (-27, 5 - g), (-18 + g * .4, 14), (37 + g, 86), (27, 95 + g), (18 - g * .4, 86))]), fill=col)
    E = lambda g: X(*[(-24 - g, 34 - g), (24 + g, 34 - g)] + [((24 + g) * math.cos(a), 62 + (27 + g) * math.sin(a)) for a in (math.pi * k / 24 for k in range(25))])
    d.polygon(E(5.6), fill=G); d.polygon(E(4.4), fill=B); d.polygon(E(0), fill=G)
    for g, col in ((2.6, G), (0, B)):                                                          # corona
        d.polygon(X((-15 - g, 30 + g), (-19 - g, 13), (-12, 6 - g), (0, 3 - g), (12, 6 - g), (19 + g, 13), (15 + g, 30 + g)), fill=col); d.ellipse(X((-3.5 - g, -g * .3), (3.5 + g, 7 + g)), fill=col)
    for x in (-9, 0, 9): d.line(X((x * 1.15, 10), (x * .9, 23)), fill=G, width=int(1.6 * u))
    d.line(X((-15, 25), (15, 25)), fill=G, width=int(1.6 * u))
    for sx in (1, -1):                                                                         # fusiles con su granada
        L = lambda a, b, w: d.line(X((sx * a[0], a[1]), (sx * b[0], b[1])), fill=B, width=int(w * u)); L((-19, 38), (14, 78), 6.2); L((-20, 37), (-13, 45), 8.0); L((8, 71), (15.5, 80), 9.5)
    d.line(X((-21, 46), (21, 46)), fill=B, width=int(2.4 * u)); d.line(X((0, 45), (0, 54)), fill=B, width=int(4 * u)); d.ellipse(X((-11.5, 48.5), (11.5, 70.5)), fill=B, outline=G, width=int(1.2 * u)); d.line(X((0, 53), (0, 61)), fill=G, width=int(1.2 * u)); d.line(X((-7, 61), (7, 61)), fill=G, width=int(1.2 * u))
    for sx in (1, -1):
        d.line(X((sx * 9, 66), (sx * 19, 66)), fill=B, width=int(1.8 * u))
        for x in (12, 15.7, 19.4): d.ellipse(X((sx * x - 1.7, 61), (sx * x + 1.7, 64.4)), fill=B)
    return im
TRAZOS = {"E": [[(50, 0), (0, 0), (0, 100), (50, 100)], [(0, 49), (42, 49)]], "T": [[(0, 0), (56, 0)], [(28, 0), (28, 100)]], "7": [[(0, 0), (52, 0), (52, 10), (22, 100)]], "0": [[(12, 0), (40, 0), (52, 14), (52, 86), (40, 100), (12, 100), (0, 86), (0, 14), (12, 0)]],
          "9": [[(52, 52), (12, 52), (0, 40), (0, 13), (12, 0), (40, 0), (52, 13), (52, 87), (40, 100), (12, 100), (0, 88)]]}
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
def ba_deriva(h, k): return next(a[k] + (b[k] - a[k]) * (h - a[k - 2]) / (b[k - 2] - a[k - 2]) for a, b in zip(DERIVA, DERIVA[1:]) if a[k - 2] <= h <= b[k - 2])
def marcas(Lz):
    """Marcas del ET-709 (costado derecho medido en la foto; en el izquierdo, el mismo orden leido del morro a la cola)."""
    def T(t, sx, s, h, alto, col=ROTULO, ancho=None, solo="fus", giro=0): Lz.texto(t, sx, s, h, alto, col, ancho, solo, giro)
    for sx in (1, -1):
        e = (-sx, 0, 0); Lz.imagen(numeral("ET", ROTULO), sx, 9.40 - sx * .312, 1.045, .195, "fus", .265); Lz.imagen(numeral("709", ROTULO), sx, 9.40 + sx * .378, 1.045, .195, "fus", .42)
        Lz.escarapela((sx, 9.40, 1.045), .125, e, solo="fus")
        # cruz de San Andres en el canto de atras de la punta de la deriva
        h0, h1 = 2.985, 3.225; A = [(ba_deriva(h1, 3) - .195, h1), (ba_deriva(h1, 3) - .03, h1), (ba_deriva(h0, 3) - .03, h0), (ba_deriva(h0, 3) - .195, h0)]; Lz.poligono([(sx, s, h) for s, h in A], e, COLOURS["blanco"], "cruz", solo="der")
        for a, b in ((0, 2), (1, 3)): Lz.linea([(sx,) + A[a], (sx,) + A[b]], e, (26, 28, 30), .022, solo="der")
        T("PELIGRO", sx, 12.06, 1.775, .040, CREMA, solo="der"); Lz.poligono([(sx, s, h) for s, h in ((11.93, 1.685), (12.10, 1.685), (12.10, 1.667), (12.15, 1.705), (12.10, 1.743), (12.10, 1.725), (11.93, 1.725))], e, CREMA, "flecha", solo="der")
    T("HA.28-09-10010", -1, 11.69, .935, .055, (64, 46, 34), ancho=.50); Lz.imagen(escudo(), -1, 2.79, 1.17, .215, solo="fus")
    for k, x in enumerate(("EXTINTOR", "FIRE", "EXTINGUISHER")): T(x, 1, 4.045, 1.225 - k * .040, .031)
    Lz.rotulo([(1, s, h) for s, h in ((1.60, 1.50), (1.76, 1.50))], 3); Lz.rotulo([(1, s, h) for s, h in ((2.06, 1.375), (2.22, 1.375))], 3); Lz.rotulo([(1, 9.70, 1.325), (1, 9.90, 1.325)], 2)      # placas de texto que en las imagenes no se leen
    for z in range(4):                                                                         # rotulo de los tubos Spike
        for sx in (1, -1): Lz.tubos(z, sx)
    for sx in (1, -1):                                                                         # alas y capos: no pisar
        Lz.techo("NO STEP", sx, 1.74, 5.06, .055, ROTULO, solo="ala"); Lz.elipse((sx * 1.47, 4.98, 4), .055, .035, (0, 0, -1), COLOURS["rojo"], plano="xs", solo="ala")
        Lz.techo("NO STEP", sx, .50, 7.52, .045, ROTULO, solo="cap")

class Lienzo:
    """Pinta en el atlas como si se mirara el avion desde una vista: cada punto (x, s, h) se lleva a la piel con un rayo en la
    direccion de la vista (eje: de fuera hacia la piel) y se pasa al pixel del dibujo de textura de la cara que toca."""
    def __init__(self, lona, charts, density, to_px, K):
        import numpy as np
        self.np, self.lona, self.K, self.charts, self.D = np, lona, K, charts, ImageDraw.Draw(lona)
        self.px = lambda i, p: tuple(v * K for v in to_px(charts[i], Q(*p)))
        tri, nor, cid = [], [], []
        for i, c in enumerate(charts):
            for f in c["faces"]:
                P = [((p[0] - X0) / M, (p[1] - MORRO) / M, (p[2] - Z0) / M) for p in f["pts"]]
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
            c = self.charts[i]; X = [[self.px(i, ((p[0] - X0) / M, (p[1] - MORRO) / M, (p[2] - Z0) / M)) for p in f["pts"]] for f in c["faces"]]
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
    def techo(self, t, sx, x, s, alto, col, solo=None):
        """Letrero en una cara de arriba, a lo ancho y derecho para quien lo lee desde la cola."""
        m = self.letras(t, col); a = alto * m.width / m.height / 2; b = alto / 2; self.cuadro(m, [(sx * x + a, s - b, 4), (sx * x - a, s - b, 4), (sx * x - a, s + b, 4), (sx * x + a, s + b, 4)], (0, 0, -1), t, solo)
    def imagen(self, m, sx, s, h, alto, solo=None, ancho=None):
        a = (ancho or alto * m.width / m.height) / 2; b = alto / 2; self.cuadro(m, [(sx, s - sx * a, h + b), (sx, s + sx * a, h + b), (sx, s + sx * a, h - b), (sx, s - sx * a, h - b)], (-sx, 0, 0), "escudo", solo)
    def rotulo(self, P, n):
        """Placa de texto ilegible: n renglones finos a trazos."""
        (x, s0, h), (_, s1, _) = P; e = (-x, 0, 0)
        for k in range(n):
            s = s0
            for q in (.30, .16, .34, .12)[k % 2:] + (.24,): b = min(s1, s + q * (s1 - s0)); s < s1 and self.linea([(x, s, h - k * .024), (x, b, h - k * .024)], e, ROTULO, .010, solo="fus"); s = b + .012
    def tubos(self, z, sx):
        """Letrero de los tubos Spike por su cara de fuera."""
        K_ = [i for i, c in enumerate(self.charts) if str(c["key"]).startswith(tuple("sp%d%d" % (sx > 0, k) for k in range(4))) and str(c["key"]).endswith("_i" if sx > 0 else "_d")]
        for i in K_[z:z + 1]:
            P = self.np.array([m3(p) for f in self.charts[i]["faces"] for p in f["pts"]]); s, h = (P[:, 1].min() + P[:, 1].max()) / 2, (P[:, 2].min() + P[:, 2].max()) / 2; self.texto("SPIKE-ER", sx, s - .15, h + .15 * math.tan(TILT), .045, CREMA, solo=str(self.charts[i]["key"]))
    def circulo(self, c, r, plano, n=48):
        a, b = {"sh": (1, 2), "xs": (0, 1)}[plano]
        return [tuple(c[k] + (r[0] * math.cos(2 * math.pi * j / n) if k == a else r[1] * math.sin(2 * math.pi * j / n) if k == b else 0) for k in range(3)) for j in range(n)]
    def elipse(self, c, ra, rb, eje, col, plano="sh", solo=None): self.poligono(self.circulo(c, (ra, rb), plano), eje, col, solo=solo)
    def escarapela(self, c, r, eje, plano="sh", solo=None):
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
