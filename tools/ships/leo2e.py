"""Leopardo 2E (Ejercito de Tierra), para tools/shipgen.py.

Sustituye la malla de la plantilla Leopard 2 de Earth 2022 y conserva su esqueleto: el casco va al hueso tank_bone_body, la
torre a tank_bone_turret (gira) y el cañon a tank_bone_gun (eleva).

Todo se da en metros: x (+ = izquierda del carro), d = distancia al eje de giro de la torre (negativo hacia el frente) y
h = altura sobre el suelo. Q(x, d, h) lo pasa a unidades: 36,5 por metro, como los demas carros del mod, con el eje de la torre
justo sobre el hueso que la hace girar. El rodaje sale del plano del Leopard 2 (siete ruedas en 4,945 m); el casco, los
faldones, la torre y el cañon L/55, de diez fotos del Leopardo 2E ajustadas a la vez (error medio de 1 a 3 pixeles, unos 2 cm).
La bandera de la antena la pidio el dueño del mod: no sale de las fotos.
"""
import math, random
from PIL import Image, ImageDraw, ImageFont
import shipgen as sg
from pizarro import bandera_pinta

M, EJE, SUELO = 36.5, -10.88, 2.5           # unidades por metro, hueso de la torre y suelo
BODY, TURRET, GUN = "tank_bone_body", "tank_bone_turret", "tank_bone_gun"
def Q(x, d, h): return (x * M, EJE + d * M, SUELO + h * M)
RUEDAS = (-1.86, -1.02, -.23, .55, 1.38, 2.23, 3.08)
CANON = 2.0                                  # altura del eje del cañon
TC, CO = 1.675, 1.725                        # techo de la barcaza y semiancho del costado
GL = lambda d: 1.40 + .275 * (d + 3.0) / 2.05          # altura del glacis
hc = lambda d: TC + .137 * (d - 1.40) / 2.98           # altura de la cubierta del motor, en rampa desde la torre
DT = .08                                     # la popa va 8 cm mas atras que en el plano de base

def tag(s, n0, bone):
    for f in s.faces[n0:]: f["bone_name"] = bone
def cara(s, P, kind, c, chart=None):
    P = [Q(*p) for p in P]; s.face(P, kind, Q(*c), chart=chart)
def extr(s, prof, x0, x1, kind, lado=None, kinds=None, charts=None):
    """Perfil convexo (d, h) extruido a lo ancho de x0 a x1. lado: tipo de las dos tapas; kinds: tipo de caras sueltas."""
    c = ((x0 + x1) / 2, sum(p[0] for p in prof) / len(prof), sum(p[1] for p in prof) / len(prof)); n = len(prof)
    for i in range(n): a, b = prof[i], prof[(i + 1) % n]; cara(s, [(x0, *a), (x1, *a), (x1, *b), (x0, *b)], (kinds or {}).get(i, kind), c, (charts or {}).get(i))
    for x in (x0, x1): cara(s, [(x, *p) for p in prof], lado or kind, c)
def caja(s, x0, x1, d0, d1, h0, h1, kind, **k): s.prism(min(x0, x1) * M, max(x0, x1) * M, EJE + d0 * M, EJE + d1 * M, SUELO + h0 * M, SUELO + h1 * M, kind, bottom=True, **k)
def tubo(s, a, b, r, kind, seg=8): s.cylinder(Q(*a), Q(*b), r * M, kind, seg=seg)
def cono(s, d0, d1, r0, r1, kind, seg=14, h0=CANON, h1=CANON, chart=None):
    A, B = [[(r * math.sin(2 * math.pi * k / seg), d, h + r * math.cos(2 * math.pi * k / seg)) for k in range(seg)] for d, r, h in ((d0, r0, h0), (d1, r1, h1))]
    for k in range(seg): cara(s, [A[k], A[(k + 1) % seg], B[(k + 1) % seg], B[k]], kind, (0, (d0 + d1) / 2, CANON))
def cinta(s, a, b, g, kind="tubo"):
    """Barra fina a dos caras, visible de lado y desde arriba."""
    a, b = Q(*a), Q(*b); g *= M; ax = sg.norm(sg.sub(b, a)); u = sg.norm(sg.cross(ax, (0, 0, 1))) if abs(ax[2]) < .9 else (.707, .707, 0); v = sg.norm(sg.add(u, (0, 0, .8))) if abs(ax[2]) < .9 else u
    q = [tuple(p[i] + k * g * v[i] for i in range(3)) for p, k in ((a, -1), (b, -1), (b, 1), (a, 1))]; n = sg.cross(ax, v); m = tuple((a[i] + b[i]) / 2 for i in range(3)); s.ncyl += 1
    for e in (-1, 1): s.face(q, kind, tuple(m[i] - e * n[i] for i in range(3)), chart="cinta%d_%d" % (s.ncyl, e))

def asa(s, a, b, v, g=.010, kind="verde2"):
    """Asidero: dos patas y el agarre, entre a y b, separado v de la chapa."""
    A, B = tuple(p + q for p, q in zip(a, v)), tuple(p + q for p, q in zip(b, v)); [cinta(s, *e, g, kind) for e in ((a, A), (A, B), (b, B))]
def argolla(s, p, r=.075, kind="verde2"):
    x, d, h = p; L = [(x, d + r * math.cos(w), h + r * 1.2 * math.sin(w)) for w in (math.pi * k / 5 for k in range(6))]; [cinta(s, a, b, .016, kind) for a, b in zip(L, L[1:])]

# ----------------------------------------------------------------------------- casco
def casco(s):
    n0 = len(s.faces)
    extr(s, [(-3.32, 1.10), (-2.58, .52), (3.97, .52), (4.34, .86), (4.36, 1.35), (-3.0, 1.35)], -1.06, 1.06, "bajo", kinds={0: "proa_baja", 3: "popa_baja"})
    extr(s, [(-3.32, 1.10), (-3.0, 1.40), (-2.9, 1.40), (-2.9, 1.10)], -1.06, 1.06, "verde", kinds={0: "proa"})                          # plancha de los faros
    extr(s, [(-3.0, 1.40), (-.95, TC), (1.40, TC), (1.40, 1.30), (-3.0, 1.30)], -CO, CO, "verde", lado="costado", kinds={0: "glacis", 1: "techo_casco"})
    extr(s, [(1.40, 1.30), (1.40, TC), (4.34, hc(4.34)), (4.325, hc(4.325) - .02), (4.28, 1.35)], -CO, CO, "verde", lado="costado", kinds={1: "cubierta", 2: "hondo", 3: "hondo"})
    for sx in (1, -1):
        # aletas delanteras: plano en rampa con la esquina de fuera cortada
        p = lambda x, d, h: (sx * x, d, h); N, P, K, J, I, G = p(1.06, -3.32, 1.10), p(1.74, -3.28, 1.16), p(1.74, -3.17, 1.325), p(1.44, -3.0, 1.40), p(1.06, -3.0, 1.40), p(1.72, -2.92, 1.41); c = p(1.4, -2.9, 1.2)
        cara(s, [N, P, J, I], "aleta_%d" % sx, c); cara(s, [P, K, J], "aleta_%d" % sx, c, "corte_%d" % sx); cara(s, [K, G, J], "verde", c); cara(s, [N, P, p(1.74, -2.9, 1.25), p(1.06, -2.9, 1.15)], "bajo", p(1.4, -3.0, 1.9))
        # faldon blindado: pieza de punta y tres planchas; encima, la fila en rampa que sigue al glacis
        L = [(-3.28, 1.16), (-3.17, 1.325), (-2.735, 1.345), (-2.735, .918), (-3.05, .965), (-3.17, 1.0)]; f = [p(1.865 - .22 * (-2.735 - d), d, h) for d, h in L]; m = p(1.70, -2.9, 1.15)
        cara(s, f, "faldon_punta", m, "punta_%d" % sx); [cara(s, [a, b, (sx * 1.71, *b[1:]), (sx * 1.71, *a[1:])], "bajo" if i > 1 else "faldon_punta", m) for i, (a, b) in enumerate(zip(f, f[1:] + f[:1]))]
        cara(s, [(sx * 1.71, *v[1:]) for v in f], "bajo", p(1.80, -2.9, 1.15))
        extr(s, [(-2.725, 1.345), (-.85, 1.345), (-.85, .935), (-2.725, .92)], sx * 1.72, sx * 1.875, "faldon")
        extr(s, [(-2.73, 1.41), (-.95, 1.655), (-.95, 1.35), (-2.73, 1.35)], sx * 1.71, sx * 1.80, "faldon_alto")
        extr(s, [(-.845, 1.335), (3.42, 1.335), (3.42, 1.135), (3.215, .94), (1.0, .89), (-.845, .91)], sx * 1.73, sx * 1.79, "faldon")
        extr(s, [(3.428, 1.335), (4.27, 1.335), (4.27, 1.135), (3.428, 1.135)], sx * 1.735, sx * 1.79, "faldon")                              # plancha sobre la rueda motriz
        tubo(s, (sx * 1.80, -.84, 1.362), (sx * 1.80, 4.24, 1.362), .027, "verde2", 7)                                                           # tubo a lo largo del costado, con sus bridas
        for d in (-.80, -.02, .81, 1.62, 2.52, 3.41, 4.24): caja(s, sx * 1.72, sx * 1.838, d - .035, d + .035, 1.325, 1.40, "verde")
        for x, P in ((1.80, [(-.44, .92), (-.25, .76), (.02, .745), (.24, .91)]), (1.80, [(1.30, .91), (1.50, .755), (1.82, .735), (1.98, .92)]), (1.862, [(-1.93, .94), (-1.85, .825), (-1.67, .815), (-1.61, .94)])):      # estribos plegables
            for a, b in zip(P, P[1:]): cinta(s, (sx * x, *a), (sx * x, *b), .015, "claro")
        rodaje(s, sx)
        # faros: soporte, optica grande por fuera, luz de guerra por dentro y jaula de tubo
        x = sx * .76; extr(s, [(-3.232, 1.175), (-3.232, 1.345), (-3.02, 1.400), (-3.02, 1.30)], x - .19, x + .19, "verde2", kinds={0: "hondo"}); caja(s, x - .19, x + .19, -3.280, -3.140, 1.15, 1.175, "verde2")
        y0, y1 = sorted((x + sx * .005, x + sx * .155)); caja(s, y0, y1, -3.295, -3.170, 1.19, 1.315, "verde2"); caja(s, y0 + .012, y1 - .012, -3.305, -3.295, 1.203, 1.302, "faro")
        tubo(s, (x - sx * .09, -3.170, 1.265), (x - sx * .09, -3.270, 1.265), .042, "verde2", 8); tubo(s, (x - sx * .09, -3.270, 1.265), (x - sx * .09, -3.280, 1.265), .032, "cristal", 8); caja(s, x - sx * .09 - .05, x - sx * .09 + .05, -3.260, -3.190, 1.175, 1.21, "verde2")
        J = [(-3.190, 1.16), (-3.355, 1.17), (-3.325, 1.375), (-3.140, 1.385)]
        for e in (-.21, .21): [cinta(s, (x + e, *a), (x + e, *b), .011, "verde2") for a, b in zip(J, J[1:])]
        for p in J[1:3]: cinta(s, (x - .21, *p), (x + .21, *p), .011, "verde2")
        H = GL
        tubo(s, (sx * 1.46, -2.86, 1.40), (sx * 1.46, -2.86, 1.45), .062, "verde2", 8); tubo(s, (sx * 1.46, -2.86, 1.45), (sx * 1.46, -2.86, 1.525), .045, "naranja", 8)           # baliza con su proteccion
        asa(s, (sx * 1.385, -2.86, 1.42), (sx * 1.535, -2.86, 1.42), (0, 0, .13), .010)
        tubo(s, (sx * 1.30, -2.55, H(-2.55) - .02), (sx * 1.30, -2.553, H(-2.55) + .025), .155, "verde2", 14); tubo(s, (sx * 1.30, -2.553, H(-2.55) + .025), (sx * 1.30, -2.555, H(-2.55) + .04), .115, "verde", 14)
        cinta(s, (sx * 1.58, -2.60, 1.455), (sx * 1.58, -2.45, 1.55), .014, "verde2"); cinta(s, (sx * 1.58, -2.45, 1.55), (sx * 1.28, -2.30, 1.55), .014, "verde2"); caja(s, sx * 1.06, sx * 1.30, -2.37, -2.24, 1.525, 1.56, "verde2")      # retrovisor abatido
        for d in (-2.05, -1.35): asa(s, (sx * 1.50, d, H(d) - .01), (sx * 1.50, d + .16, H(d + .16) - .01), (0, 0, .04))
        # anillas de remolque de la plancha baja
        x = sx * .80; caja(s, x - .045, x + .045, -3.02, -2.80, .74, .90, "verde2"); A = [(x + .07 * math.sin(a), -3.035 - .01 * math.cos(a), .80 - .085 * math.cos(a)) for a in (math.radians(v) for v in (-115, -60, 0, 60, 115))]
        for a, b in zip(A, A[1:]): tubo(s, a, b, .020, "enganche", 5)
        tubo(s, (x - .09, -3.02, .84), (x + .09, -3.02, .84), .020, "enganche", 6)
    trasera(s)
    # puesto del conductor (delante a la derecha): tapa, visores y limpiaparabrisas; y conducto frente a la torre
    H = GL
    extr(s, [(-2.02, H(-2.02) - .01), (-2.02, H(-2.02) + .025), (-1.42, H(-1.42) + .025), (-1.42, H(-1.42) - .01)], -.88, -.14, "verde", kinds={1: "tapa_conductor"})
    for x in (-.76, -.26): tubo(s, (x - .05, -1.40, H(-1.4) + .02), (x + .05, -1.40, H(-1.4) + .02), .022, "verde2", 6)
    asa(s, (-.60, -1.90, H(-1.9) + .02), (-.42, -1.90, H(-1.9) + .02), (0, 0, .035))
    for x, a in ((-.78, .15), (-.46, .15), (-.12, .13)): caja(s, x - a, x + a, -1.29, -1.11, 1.60, 1.708, "verde2"); caja(s, x - a + .02, x + a - .02, -1.305, -1.29, 1.625, 1.70, "cristal")
    caja(s, .22, .46, -1.26, -1.12, 1.60, 1.68, "verde2"); caja(s, .52, .60, -1.24, -1.16, 1.60, 1.66, "verde2")
    techo(s)
    tag(s, n0, BODY)

PASO = .184                                   # paso de la cadena
def lazo():
    """Recorrido de la cadena (cara interior): envolvente de las ruedas extremas, la tensora y la motriz, partida en eslabones iguales."""
    C = [(dc + r * math.cos(2 * math.pi * k / 72), hc + r * math.sin(2 * math.pi * k / 72)) for dc, hc, r in ((-2.75, .87, .30), (3.68, .87, .33), (RUEDAS[0], .455, .35), (RUEDAS[-1], .455, .35)) for k in range(72)]
    C = sorted(set(C)); giro = lambda o, a, b: (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]); H = []
    for P in (C, C[::-1]):
        h = []
        for p in P:
            while len(h) > 1 and giro(h[-2], h[-1], p) <= 0: h.pop()
            h.append(p)
        H += h[:-1]
    S = [math.dist(a, b) for a, b in zip(H, H[1:] + H[:1])]; n = round(sum(S) / PASO); out = []; k = 0; ac = 0.0
    for i in range(n):
        u = i * sum(S) / n
        while ac + S[k] < u: ac += S[k]; k += 1
        a, b = H[k], H[(k + 1) % len(H)]; f = (u - ac) / S[k]; out.append((a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f))
    return out                                                               # sentido antihorario: el exterior queda a la derecha del avance

def corona(s, x, h, d0, r0, d1, r1, kind, seg, chart=None, pared=False):
    """Corona, cono o pared de revolucion con el eje a lo largo del carro (mira hacia atras)."""
    p = lambda d, rr, k: (x + rr * math.sin(2 * math.pi * k / seg), d, h + rr * math.cos(2 * math.pi * k / seg))
    for k in range(seg):
        m = 2 * math.pi * (k + .5) / seg; c = (x, (d0 + d1) / 2, h) if pared else (x + .5 * (r0 + r1) * math.sin(m), min(d0, d1) - 1, h + .5 * (r0 + r1) * math.cos(m)); cara(s, [p(d0, r0, k), p(d0, r0, k + 1), p(d1, r1, k + 1), p(d1, r1, k)], kind, c, chart)

def techo(s):
    """Cubierta del motor: rejillas de los ventiladores, tomas de aire, registros, tuberias, cables sujetos y el cofre de la derecha."""
    disco = lambda x, d, r0, a, b, kind, seg: tubo(s, (x, d - .046 * a, hc(d) + a), (x, d - .046 * b, hc(d) + b), r0, kind, seg)
    for sx in (1, -1):
        disco(sx * .565, 3.51, .515, -.02, .028, "verde2", 26); disco(sx * .565, 3.51, .475, .028, .032, "reja", 26)                                # ventiladores, con su aro
        for a in (.6, 2.2, 3.9, 5.5): x, d = sx * .565 + .50 * math.cos(a), 3.51 + .50 * math.sin(a); caja(s, x - .025, x + .025, d - .025, d + .025, hc(d), hc(d) + .045, "verde2")
        disco(sx * .80, 2.36, .23, -.02, .055, "malla_fina", 18); disco(sx * .80, 2.36, .25, .055, .075, "tapa_toma", 18)                         # tomas de aire, con el costado de rejilla
    caja(s, -.30, .28, 2.14, 2.62, hc(2.14) - .02, hc(2.62) + .035, "verde"); caja(s, -.20, .18, 2.22, 2.54, hc(2.62) + .03, hc(2.62) + .055, "registro"); asa(s, (-.08, 2.30, hc(2.62) + .05), (.06, 2.30, hc(2.62) + .05), (0, 0, .03))      # registro central
    disco(.44, 2.74, .085, -.01, .03, "verde2", 10); s.dome(Q(.44, 2.74, hc(2.74) + .03), .07 * M, "verde2", seg=8, rings=2); disco(-.44, 2.74, .06, -.01, .035, "verde2", 8)
    # tuberia alrededor de los ventiladores, con sus abrazaderas
    P = [(1.14, 2.80), (1.14, 3.98), (1.03, 4.09), (-1.00, 4.09), (-1.11, 3.98), (-1.11, 2.95)]; z = lambda p, e=.024: (*p, hc(p[1]) + e)
    for a, b in zip(P, P[1:]): tubo(s, z(a), z(b), .021, "verde2", 6)
    for x, d in ((1.14, 3.0), (1.14, 3.7), (.6, 4.09), (-.35, 4.09), (-1.11, 3.2), (-1.11, 3.8)): caja(s, x - .032, x + .032, d - .032, d + .032, hc(d) - .01, hc(d) + .05, "verde2")
    for x, d in ((1.50, 1.75), (1.58, 2.45), (1.62, 3.10), (1.62, 3.70), (-1.175, 2.75), (-1.175, 3.45)): caja(s, x - .035, x + .035, d - .02, d + .02, hc(d) - .01, hc(d) + .052, "verde2")            # grapas de los cables
    # cofre de la banda derecha, mas alto que la cubierta, con asa larga y cierres
    extr(s, [(2.50, 1.70), (2.50, 1.835), (4.00, 1.87), (4.28, 1.845), (4.28, 1.79)], -1.722, -1.245, "verde", lado="cofre", kinds={1: "techo_cofre", 2: "techo_cofre"})
    z = lambda d: 1.835 + .035 * (d - 2.5) / 1.5
    cinta(s, (-1.60, 2.95, z(2.95) + .03), (-1.60, 3.75, z(3.75) + .03), .016, "verde2"); [caja(s, -1.62, -1.58, d - .02, d + .02, z(d) - .01, z(d) + .03, "verde2") for d in (2.96, 3.35, 3.74)]
    for d in (2.80, 3.90): caja(s, -1.32, -1.25, d - .04, d + .04, z(d) - .02, z(d) + .006, "verde2")
    for x, d in ((1.36, 1.02), (-1.36, 1.02), (1.36, -.62), (-1.36, -.62)): tubo(s, (x, d, TC - .01), (x, d, TC + .015), .10, "verde2", 12)                                # tapones
    for sx in (1, -1):
        for d in (.35, 1.45): asa(s, (sx * 1.60, d, TC + .005), (sx * 1.60, d + .17, TC + .005), (0, 0, .035))


def trasera(s):
    """Persiana de lamas, pilotos, ventiladores, argollas, enganche y cables de remolque."""
    g = lambda h: 4.28 + .08 * (h - 1.34) / .46                                   # plano inclinado de la persiana
    n1 = len(s.faces); N = 11; h0, h1 = 1.365, 1.765; P = (h1 - h0) / N
    for j in range(N):                                                            # cada lama: cara de arriba inclinada y canto
        a, b = h0 + j * P, h0 + j * P + P * .42; c = (0, 4.2, a); cara(s, [(-1.63, g(b) - .075, b + P * .50), (1.63, g(b) - .075, b + P * .50), (1.63, g(b), b), (-1.63, g(b), b)], "lama", (0, 4.2, a - .1), "lama%d" % j)
        cara(s, [(-1.63, g(a), a), (1.63, g(a), a), (1.63, g(b), b), (-1.63, g(b), b)], "lama", c, "lama%d" % j)
    for x, w in ((-1.10, .013), (-.36, .013), (.36, .013), (1.10, .013)): extr(s, [(4.18, 1.345), (4.18, 1.83), (g(1.80) + .012, 1.80), (g(1.345) + .012, 1.345)], x - w, x + w, "verde")
    extr(s, [(4.18, 1.765), (4.18, 1.84), (4.30, 1.84), (g(1.80) + .016, 1.80), (g(1.765) + .016, 1.765)], -1.625, 1.625, "verde"); extr(s, [(4.18, 1.335), (4.18, 1.365), (g(1.365) + .012, 1.365), (g(1.335) + .012, 1.335)], -1.625, 1.625, "verde")
    tubo(s, (-1.20, 4.24, 1.848), (1.66, 4.24, 1.848), .014, "verde2", 5); caja(s, .02, .22, 4.16, 4.36, 1.82, 1.885, "verde2"); caja(s, .05, .13, 4.36, 4.365, 1.835, 1.87, "oscuro")         # tubo del canto y telefono exterior
    for sx in (1, -1):
        # canto de la esquina, cortado en bisel
        A, B = [[(sx * x, d + e, h) for x, d in ((1.595, 4.20), (CO, 4.20), (CO, 4.27), (1.635, 4.355), (1.595, 4.355))] for h, e in ((1.34, -.06), (1.815, .012))]
        for a in range(5): b = (a + 1) % 5; cara(s, [A[a], A[b], B[b], B[a]], "verde", (sx * 1.65, 4.26, 1.55))
        cara(s, B, "verde", (sx * 1.65, 4.26, 1.55)); cara(s, A, "verde", (sx * 1.65, 4.26, 1.55))
        # guardabarros con los pilotos metidos en su hueco
        extr(s, [(3.22, 1.335), (4.30, 1.335), (4.30, 1.31), (3.22, 1.31)], sx * 1.06, sx * 1.72, "verde"); caja(s, sx * 1.08, sx * 1.72, 4.24, 4.27, 1.13, 1.34, "hondo")
        extr(s, [(4.24, 1.145), (4.40, 1.125), (4.40, 1.095), (4.24, 1.115)], sx * 1.06, sx * 1.74, "verde"); caja(s, sx * 1.70, sx * 1.74, 4.20, 4.36, 1.12, 1.34, "verde"); cara(s, [(sx * 1.08, 4.27, 1.12), (sx * 1.06, 4.38, 1.12), (sx * 1.06, 4.34, 1.34), (sx * 1.08, 4.27, 1.34)], "verde", (sx * 1.4, 4.3, 1.2)); cara(s, [(sx * 1.08, 4.27, 1.12), (sx * 1.06, 4.38, 1.12), (sx * 1.06, 4.34, 1.34), (sx * 1.08, 4.27, 1.34)], "verde", (0, 4.3, 1.2))
        caja(s, sx * 1.46, sx * 1.67, 4.27, 4.33, 1.18, 1.27, "piloto"); corona(s, sx * 1.365, 1.225, 4.27, .068, 4.325, .068, "claro", 12, None, True); corona(s, sx * 1.365, 1.225, 4.325, .068, 4.325, .054, "claro", 12); tubo(s, (sx * 1.365, 4.27, 1.225), (sx * 1.365, 4.322, 1.225), .054, "rojo", 12)
        tubo(s, (sx * 1.245, 4.27, 1.225), (sx * 1.245, 4.31, 1.225), .032, "claro", 8)
        # ventilador: aro, pared interior y rejilla hundida
        x, h = sx * .90, 1.13; corona(s, x, h, 4.25, .175, 4.335, .175, "verde2", 18, None, True); corona(s, x, h, 4.335, .175, 4.335, .148, "verde2", 18); ch = "vent_%d" % sx; corona(s, x, h, 4.335, .148, 4.285, .140, "hondo", 18); tubo(s, (x, 4.26, h), (x, 4.286, h), .141, "ventilador", 18)
        # argolla: taco, grillete y bulon
        x, h = sx * .95, .845; caja(s, x - .055, x + .055, 4.24, 4.34, h - .05, h + .07, "claro"); A = [(x + .075 * math.sin(a), 4.36 + .012 * math.cos(a), h - .02 - .085 * math.cos(a)) for a in (math.radians(v) for v in (-115, -60, 0, 60, 115))]
        for a, b in zip(A, A[1:]): tubo(s, a, b, .022, "claro", 5)
        tubo(s, (x - .10, 4.345, h + .02), (x + .10, 4.345, h + .02), .020, "claro", 6)
        tubo(s, (sx * .64, 4.25, .78), (sx * .64, 4.29, .78), .056, "rojo", 12)                                                                     # reflectantes
        # cable: del canto de la cubierta a la argolla del otro lado, cruzando en el centro, con su casquillo y su ojal
        o = .03 if sx > 0 else 0; C = ([(1.28, 1.50), (1.50, 1.80), (1.60, 2.60), (1.62, 3.72), (1.52, 4.06)] if sx > 0 else [(.82, 1.60), (1.11, 1.90), (1.175, 2.50), (1.175, 3.95)]); C = [(a, b, hc(b) + .024) for a, b in C] + [(1.40 if sx > 0 else 1.19, 4.27, 1.868), (1.18 if sx > 0 else 1.08, 4.405, 1.79), (.86, 4.41, 1.565), (.50, 4.41, 1.335), (.16, 4.41, 1.135), (-.16, 4.395, .985), (-.44, 4.385, .885)]; C = [(sx * a, b + (o if b > 4.3 else 0), c) for a, b, c in C]
        for a, b in zip(C, C[1:]): tubo(s, a, b, .019, "cable", 5)
        tubo(s, C[-1], (-sx * .70, 4.38 + o, .820), .030, "claro", 6); E = [(-sx * .70, 4.38 + o, .820), (-sx * .80, 4.38, .845), (-sx * .93, 4.385, .795), (-sx * .80, 4.38, .775), (-sx * .70, 4.38 + o, .820)]
        for a, b in zip(E, E[1:]): tubo(s, a, b, .017, "claro", 4)
        caja(s, sx * .10, sx * .70, 4.26, 4.30, 1.01, 1.30, "tapa_%d" % sx)                                                                          # tapas sobre la plancha trasera
        for q in (.22, .56): caja(s, sx * (q - .022), sx * (q + .022), 4.27, 4.325, .955, 1.025, "claro")                                              # cierres
    corona(s, 0, .84, 4.25, .125, 4.295, .115, "verde2", 8, None, True); tubo(s, (0, 4.26, .84), (0, 4.296, .84), .115, "enganche", 8); caja(s, -.035, .035, 4.29, 4.40, .76, .92, "claro", inset=.15); tubo(s, (0, 4.37, .74), (0, 4.37, .80), .045, "claro", 6)
    for f in s.faces[n1:]: f["pts"] = [(x, y + DT * M, z) for x, y, z in f["pts"]]

def rodaje(s, sx):
    """Cadena de eslabones con zapatas, conectores y dientes guia; siete ruedas dobles, rueda tensora, rueda motriz y brazos."""
    N = lazo(); n = len(N); X0, X1 = 1.085, 1.645
    def anillo(d, h, xa, ra, xb, rb, kind, seg, chart=None, dentro=None):      # corona o cono entre dos circulos
        an = [2 * math.pi * k / seg for k in range(seg)]; p = lambda x, r, a: (sx * x, d + r * math.sin(a), h + r * math.cos(a))
        for k in range(seg):
            a, b = an[k], an[(k + 1) % seg]; m = (a + b) / 2 if b else a + math.pi / seg
            c = (sx * ((xa + xb) / 2), d, h) if dentro is None else (sx * ((xa + xb) / 2 - .5), d + dentro * math.sin(m), h + dentro * math.cos(m))
            cara(s, [p(xa, ra, a), p(xa, ra, b), p(xb, rb, b), p(xb, rb, a)], kind, c, chart)
    def disco(d, h, x, r, kind, seg, chart=None): cara(s, [(sx * x, d + r * math.sin(2 * math.pi * k / seg), h + r * math.cos(2 * math.pi * k / seg)) for k in range(seg)], kind, (sx * (x - 1), d, h), chart)
    def rueda(d, h, R, j, seg=18):
        ch = "rueda_%d_%d" % (sx, j)
        anillo(d, h, 1.12, R, 1.35, R, "goma", 12); anillo(d, h, 1.43, R, 1.66, R, "goma", seg)                  # dos discos con el hueco del diente guia
        anillo(d, h, 1.66, R, 1.668, R - .068, "goma", seg, ch, 0)                                                # flanco de goma y, pintado, el borde claro de la llanta
        anillo(d, h, 1.668, R - .068, 1.585, R * .60, "cuenco", seg, ch, R); anillo(d, h, 1.585, R * .60, 1.592, R * .20, "disco", seg, ch, 0)                # cuenco hundido y plato
        anillo(d, h, 1.590, R * .29, 1.665, R * .25, "buje", 10); anillo(d, h, 1.665, R * .25, 1.69, R * .14, "buje", 10, ch, 0); disco(d, h, 1.69, R * .14, "buje", 10, ch)
    for j, d in enumerate(RUEDAS): rueda(d, .455, .35, j)
    rueda(-2.75, .87, .30, 7)
    for j, d in enumerate(RUEDAS):                                              # brazos de suspension, por dentro
        a, b = (d + .46, .70), (d, .455); e = .07; cara(s, [(sx * 1.09, a[0], a[1] + e), (sx * 1.09, b[0], b[1] + e), (sx * 1.09, b[0], b[1] - e), (sx * 1.09, a[0], a[1] - e)], "oscuro", (0, d, .6))
    for d in (-1.45, .15, 1.8, 2.65): anillo(d, .74, 1.06, .11, 1.14, .11, "brazo", 10); disco(d, .74, 1.14, .11, "brazo", 10)        # pivotes sobre el costado
    # rueda motriz: dos coronas dentadas, plato hundido y cubo
    D, H = 3.68, .87; Z = 12; ch = "motriz_%d" % sx; pt = lambda x, r, a: (sx * x, D + r * math.sin(a), H + r * math.cos(a))
    for x0, x1 in ((1.655, 1.705),):
        fuera = x1 > 1.5
        for k in range(Z):
            w = 2 * math.pi * k / Z; A = [w + 2 * math.pi / Z * u for u in (-.5, -.27, -.13, .13, .27, .5)]; R = (.335, .335, .415, .415, .335, .335)
            for i in range(5):
                cara(s, [pt(x1, .25, A[i]), pt(x1, .25, A[i + 1]), pt(x1, R[i + 1], A[i + 1]), pt(x1, R[i], A[i])], "motriz", (sx * (x1 - 1), D, H), ch) if fuera else None
                m = (A[i] + A[i + 1]) / 2; cara(s, [pt(x0, R[i], A[i]), pt(x1, R[i], A[i]), pt(x1, R[i + 1], A[i + 1]), pt(x0, R[i + 1], A[i + 1])], "motriz", pt((x0 + x1) / 2, .2, m))
    anillo(D, H, 1.12, .27, 1.66, .27, "oscuro", 16); anillo(D, H, 1.7045, .262, 1.665, .235, "motriz", 24, ch, .3); anillo(D, H, 1.665, .235, 1.668, .025, "plato", 24, ch, 0); anillo(D, H, 1.668, .025, 1.685, .022, "buje", 8); disco(D, H, 1.685, .022, "buje", 8, ch)
    # cadena: banda continua y, encima, las piezas de cada eslabon (el tramo de arriba va oculto por el faldon)
    def marco(i):
        a, b = N[i % n], N[(i + 1) % n]; L = math.dist(a, b); T = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); return a, T, (T[1], -T[0]), L
    ext = []
    for i in range(n):
        n0, n1 = marco(i - 1)[2], marco(i)[2]; m = (n0[0] + n1[0], n0[1] + n1[1]); l = math.hypot(*m); ext.append((m[0] / l, m[1] / l))
    E = lambda i, k: (N[i % n][0] + ext[i % n][0] * k, N[i % n][1] + ext[i % n][1] * k)
    for i in range(n):
        a, b, p, q = E(i, .045), E(i + 1, .045), E(i, 0), E(i + 1, 0); cm = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2); cx = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        cara(s, [(sx * X0, *a), (sx * X1, *a), (sx * X1, *b), (sx * X0, *b)], "cadena", (sx * 1.39, *cm)); cara(s, [(sx * X0, *p), (sx * X1, *p), (sx * X1, *q), (sx * X0, *q)], "cadena_int", (sx * 1.39, *cx))
        for x, k in ((X1, 1),): cara(s, [(sx * x, *a), (sx * x, *b), (sx * x, *q), (sx * x, *p)], "cadena_int", (sx * (x - k), *cm))
        o, T, V, L = marco(i)
        if cm[1] > 1.02 and -2.55 < cm[0] < 3.25: continue
        def bloque(x0, x1, u0, u1, v0, v1, kind, k=0.0, caras=(0, 1, 2, 3, 4)):      # caja en el marco del eslabon: u a lo largo, v hacia fuera; k = chaflan
            g = lambda x, u, v: (sx * x, o[0] + T[0] * u * L + V[0] * v, o[1] + T[1] * u * L + V[1] * v); e = k / L
            B, C = [g(x0, u0, v0), g(x1, u0, v0), g(x1, u1, v0), g(x0, u1, v0)], [g(x0 + k, u0 + e, v1), g(x1 - k, u0 + e, v1), g(x1 - k, u1 - e, v1), g(x0 + k, u1 - e, v1)]; c = g((x0 + x1) / 2, (u0 + u1) / 2, (v0 + v1) / 2)
            F = [C] + [[B[z], B[(z + 1) % 4], C[(z + 1) % 4], C[z]] for z in range(4)]
            for z in caras: cara(s, F[z], kind, c)
        bloque(1.645, 1.712, -.21, .21, .000, .078, "conector", .014, (0, 1, 2, 3) if cm[1] > .11 else (1, 2, 3))                                    # conectores de los extremos
        if cm[1] < .11: bloque(1.40, 1.635, .17, .83, .045, .100, "zapata", .012, (1, 2, 3))                                                        # en el suelo solo se ven los cantos
        else:
            bloque(1.115, 1.355, .17, .83, .045, .100, "zapata", .012); bloque(1.425, 1.63, .17, .83, .045, .100, "zapata", .012)               # zapatas de goma
            bloque(1.360, 1.420, -.22, .22, .045, .082, "conector", .010, (0, 1, 3)); bloque(1.030, 1.085, -.21, .21, .000, .078, "conector", .014, (0, 1, 3))      # conector central e interior
        if cm[0] < 3.5 and cm[0] > -2.75:                                                                                                  # diente guia
            g = lambda x, u, v: (sx * x, o[0] + T[0] * u * L + V[0] * v, o[1] + T[1] * u * L + V[1] * v); c = g(1.39, .5, -.03)
            for x in (1.362, 1.418): cara(s, [g(x, .22, 0), g(x, .78, 0), g(x, .66, -.085), g(x, .34, -.085)], "guia", c)
            for u, w in ((.22, .34), (.78, .66)): cara(s, [g(1.362, u, 0), g(1.418, u, 0), g(1.418, w, -.085), g(1.362, w, -.085)], "guia", c)

# ----------------------------------------------------------------------------- torre
XI = {1: .33, -1: .172}                      # borde interior de cada cuña: la izquierda deja sitio a la ametralladora coaxial
filo = lambda x: -1.90 - .70 * (1.275 - x)              # d del filo de la cuña (h 2,045)
cresta = lambda x: -1.345 - .68 * (1.25 - x)            # d del borde de arriba (h 2,335)
def rampa(x, t): return (x, filo(x) + t * (cresta(x) - filo(x)), 2.045 + .29 * t)         # punto de la cara de arriba: t = 0 en el filo, 1 en la cresta
BL = 1.222                                   # semiancho de la torre
TB = lambda d: 2.43 - .075 * max(0, (d - 2.77) / .70)   # tapa del cofre trasero

def tela(u, v):
    """Punto de la bandera: u del asta a la punta, v de abajo arriba. Mide 1,30 x 0,85 m, como la del Pizarro; va en la antena izquierda y ondea hacia atras."""
    h = 2.975 + .85 * v; t = (h - 2.69) / 1.15; w = 2 * math.pi * (1.15 * u - .12 * v); return (1.0 + .060 * math.sqrt(u) * math.sin(w), 2.54 + .09 * t + 1.255 * u, h - .20 * u ** 1.5 + .018 * u * math.cos(w))
def bandera_antena(s):
    n, m = 14, 2
    for lado in (1, -1):
        for i in range(n):
            for j in range(m): L = [tela((i + a) / n, (j + b) / m) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))]; c = tuple(sum(q[k] for q in L) / 4 for k in range(3)); [cara(s, T, "bandera", (c[0] - lado, c[1], c[2]), "band_%d" % lado) for T in ((L[0], L[1], L[2]), (L[0], L[2], L[3]))]
def torre(s):
    n0 = len(s.faces); tubo(s, (0, 0, 1.62), (0, 0, 1.73), 1.0, "bajo", 28)                                  # corona de giro
    # cuerpo: (d, semiancho, fondo, hombro, semiancho del techo, techo)
    E = [(-.50, 1.14, 1.72, 2.40, 1.05, 2.446), (.385, BL, 1.72, 2.450, 1.06, 2.485), (.65, BL, 1.725, 2.456, 1.06, 2.50), (1.39, BL, 1.88, 2.450, 1.06, 2.50), (2.46, BL, 1.885, 2.423, 1.09, 2.462)]
    sec = lambda e: [(-e[1], e[0], e[2]), (-e[1], e[0], e[3]), (-e[4], e[0], e[5]), (e[4], e[0], e[5]), (e[1], e[0], e[3]), (e[1], e[0], e[2])]
    KI = ("torre_d", "hombro", "techo", "hombro", "torre_i", "bajo")
    for a, b in zip(E, E[1:]):
        A, B = sec(a), sec(b); c = (0, (a[0] + b[0]) / 2, 2.1)
        for i in range(6): j = (i + 1) % 6; cara(s, [A[i], A[j], B[j], B[i]], KI[i], c, chart="t_" + KI[i] if i in (0, 2, 4) else None)
    cara(s, sec(E[-1]), "verde", (0, 0, 2))
    # blindaje en cuña, a los dos lados del cañon
    Z = {1: (.50, -.45, 2.446), -1: (-.50, -.45, 2.446)}
    for sx in (1, -1):
        xi = XI[sx]; p = lambda x, d, h: (sx * x, d, h); R = lambda x, t: p(*rampa(x, t)); c = p(.8, -1.0, 2.05); k = "i" if sx > 0 else "d"
        A, F, T, I = R(1.275, 0), R(xi, 0), R(1.25, 1), R(xi, 1)
        ST, SM, SB = p(1.305, -.96, 2.362), p(1.416, -.88, 2.05), p(1.318, -.955, 1.72)                       # junta entre las dos planchas del costado
        N1, N, R1, Rm, R3 = p(1.268, -.16, 2.462), p(1.275, .28, 2.465), p(1.285, .36, 2.44), p(1.416, .107, 2.048), p(1.314, .30, 1.72)
        q = lambda x: -1.48 - .76 * (1.258 - x); u = lambda x: -1.29 - .59 * (1.25 - x); BI, BO, LI, Bf = p(xi, q(xi), 1.815), p(1.258, -1.48, 1.815), p(xi, u(xi), 1.715), p(1.25, -1.29, 1.718)
        roof = lambda x, d: 2.335 + .065 * (d - cresta(x)); zt = Z[sx]
        if sx > 0:
            cara(s, [F, A, T, I], "cuna_sup", c, "cuna_i"); cara(s, [I, T, ST], "techo_cuna", c, "techo_i"); cara(s, [I, ST, zt], "techo_cuna", c, "techo_i"); cara(s, [ST, N1, zt], "techo_cuna", c, "techo_i")
            cara(s, [BI, BO, Bf, LI], "cuna_inf2", c)
        else:
            # rebaje delante del visor del tirador
            tt = lambda x, d: (d - filo(x)) / (cresta(x) - filo(x)); C1, C2, C3, C4 = R(.935, 1), R(.937, tt(.937, -1.742)), R(.465, tt(.465, -2.169)), R(.43, 1); K1, K2 = p(.95, -1.15, 2.345), p(.45, -1.23, 2.345)
            K1r, K2r = p(.95, -1.15, roof(.95, -1.15)), p(.45, -1.23, roof(.45, -1.23))
            for P in ([A, T, C1, C2], [F, A, C2, C3], [F, C3, C4, I]): cara(s, P, "cuna_sup", c, "cuna_d")
            for P in ([C1, T, ST, K1r], [K1r, ST, N1, zt], [K1r, zt, K2r], [K2r, zt, I, C4]): cara(s, P, "techo_cuna", c, "techo_d")
            cara(s, [C2, C3, K2], "rebaje", p(.7, -1.5, 1.9)); cara(s, [C2, K2, K1], "rebaje", p(.7, -1.5, 1.9)); cara(s, [C1, C2, K1, K1r], "rebaje_l", p(1.2, -1.4, 2.3)); cara(s, [C4, C3, K2, K2r], "rebaje_l", p(.2, -1.6, 2.3))
            # hueco de abajo, para que el conductor vea y abra su escotilla
            g = lambda x: p(x, q(x), 1.815); w = lambda x: p(x, u(x), 1.716); G0, G1, H0, H1 = g(1.06), g(.62), w(1.03), w(.60); m = p(.8, -1.2, 1.6)
            cara(s, [BI, G1, H1, LI], "cuna_inf2", c); cara(s, [G0, BO, Bf, H0], "cuna_inf2", c); a, b = p(1.03, -.95, 1.82), p(.60, -.95, 1.82)
            for P in ([G0, G1, b, a], [a, b, p(.60, -.95, 1.700), p(1.03, -.95, 1.700)], [G0, a, p(1.03, -.95, 1.716), H0], [G1, b, p(.60, -.95, 1.716), H1]): o = [sum(v[i] for v in P) / 4 for i in range(3)]; cara(s, P, "hondo", tuple(2 * a_ - b_ for a_, b_ in zip(o, m)))
        cara(s, [F, A, BO, BI], "cuna_inf", c)
        cara(s, [A, T, ST, SM], "cuna_lado", c, "cl_" + k); cara(s, [SM, SB, Bf, BO, A], "cuna_lado", c, "clb_" + k)
        cara(s, [Rm, SM, ST, N1, N, R1], "cuna_lado", c, "cl2_" + k); cara(s, [SM, Rm, R3, SB], "cuna_lado", c, "cl2b_" + k)
        KT, KM, KB = p(BL, .385, 2.452), p(BL, .385, 2.05), p(BL, .385, 1.74); c3 = p(1.0, -.1, 2.0); cara(s, [R1, Rm, KM, KT], "cuna_lado", c3, "cl3_" + k); cara(s, [Rm, R3, KB, KM], "cuna_lado", c3, "cl3b_" + k); cara(s, [N, R1, KT], "verde", c3); cara(s, [N1, N, KT, p(1.05, -.2425, 2.4575)], "verde", c3)
        P = [LI, Bf, SB, R3, KB, p(xi, .385, 1.74)] if sx > 0 else [H0, Bf, SB, R3, KB, p(xi, .385, 1.74), p(xi, -.95, 1.716), p(1.03, -.95, 1.716)]
        cara(s, P if sx > 0 else P[:6] + [P[7]], "bajo", c); sx < 0 and cara(s, [LI, H1, p(.60, -.95, 1.716), p(xi, -.95, 1.716)], "bajo", c)
        cara(s, [F, I, p(xi, -1.2, 2.34), p(xi, -1.2, 1.715), LI, BI], "cuna_int", p(1, -1.6, 2.0))                                         # cara que mira al cañon
        for h0, h1 in ((2.355, 2.42), (2.15, 2.235)): caja(s, sx * 1.215, sx * 1.262, .355, .425, h0, h1, "verde2")                           # bisagras
        # pasamanos a la altura del canto
        L = lambda t: tuple(a + t * (b - a) for a, b in zip(A, SM)); asa(s, L(.13), L(.78), (sx * .052, -.012, 0), .015); L = lambda t: tuple(a + t * (b - a) for a, b in zip(SM, Rm)); asa(s, L(.30), L(1.02), (sx * .052, 0, 0), .015)
        # lanzafumigenos: seis arriba y dos abajo, con la boca reforzada, sobre su bancada
        caja(s, sx * 1.215, sx * 1.40, .92, 2.42, 2.098, 2.130, "verde2"); caja(s, sx * 1.215, sx * 1.30, 1.665, 1.84, 1.895, 2.098, "verde"); cinta(s, (sx * 1.225, 1.08, 1.97), (sx * 1.38, 1.08, 2.10), .018, "verde2"); cinta(s, (sx * 1.225, 2.30, 1.97), (sx * 1.38, 2.30, 2.10), .018, "verde2")
        for m_, a_, h_ in [(1.133 + .2128 * j, 1.290 + .2128 * j, 2.378) for j in range(6)] + [(1.955, 2.105, 2.10), (2.187, 2.337, 2.10)]:
            a, b = p(1.300, a_, h_ - .180), p(1.400, m_, h_); mix = lambda t: tuple(v + t * (w - v) for v, w in zip(a, b)); tubo(s, a, mix(.22), .054, "lanza_boca", 7); tubo(s, mix(.22), mix(.84), .046, "lanza", 7); tubo(s, mix(.84), b, .053, "lanza_tapa", 7)
            caja(s, sx * 1.225, sx * 1.345, a_ - .055, a_ + .025, h_ - .25, h_ - .125, "verde2")
        for h0, h1, g in ((2.43, 2.52, .075), (2.52, 2.575, .050), (2.575, 2.70, .024)): tubo(s, p(1.0, 2.54, h0), p(1.0, 2.54, h1), g, "verde2" if g > .03 else "oscuro", 8)      # antena, con su base escalonada
        s.cylinder(Q(*p(1.0, 2.54, 2.69)), Q(*p(1.0, 2.63, 3.84)), .009 * M, "antena", seg=3)
    bandera_antena(s)
    # entre las dos cuñas: chapa en rampa con el arco del cañon, hueco oscuro y afuste de la coaxial
    xs = [-.172, -.13, -.08, 0, .08, .13, .172, .33]; bj = [CANON + math.sqrt(.190 ** 2 - x * x) if x < .19 else 2.095 for x in xs]; c = (0, -1.5, 1.9); dc = lambda x: cresta(XI[-1]) + (x + XI[-1]) / (XI[1] + XI[-1]) * (cresta(XI[1]) - cresta(XI[-1])); S = [(x, dc(x) - (2.335 - h) * 2.03, h) for x, h in zip(xs, bj)]; U = [(x, dc(x), 2.335) for x in xs]
    for i in range(7): cara(s, [S[i], S[i + 1], U[i + 1], U[i]], "cuna_sup", c, "cuna_c")
    cara(s, [U[0], U[-1], Z[1], Z[-1]], "techo_cuna", c, "techo_c"); cara(s, [(-.172, -1.2, 1.715), (.33, -1.2, 1.715), (.33, -1.2, 2.34), (-.172, -1.2, 2.34)], "oscuro", (0, 0, 2)); extr(s, [(-1.15, 1.80), (-1.70, 1.82), (-1.78, 1.97), (-1.62, 2.15), (-1.15, 2.26)], -.168, .326, "bajo")
    caja(s, .19, .322, -2.50, -2.16, 2.045, 2.115, "verde2"); tubo(s, (.272, -2.45, 2.185), (.272, -2.02, 2.255), .027, "arma", 8); tubo(s, (.205, -2.27, 2.13), (.205, -2.27, 2.27), .022, "verde2", 6); tubo(s, (.205, -2.27, 2.235), (.205, -2.27, 2.262), .034, "verde2", 6)
    # cofres traseros: cajon con tapas y casillas con aspas en los costados y detras (trece columnas, en dos modulos)
    F0, F1 = 2.46, 3.44; extr(s, [(F0, 1.89), (F0, 2.43), (2.77, 2.43), (F1, 2.355), (F1, 1.89)], -1.205, 1.205, "verde", kinds={1: "techo_cesta", 2: "techo_cesta", 3: "hondo"}, charts={1: "cesta", 2: "cesta"})
    M0, M1 = 1.92, 2.325; MM = (M0 + M1) / 2; G = F1 + .012
    for x0, x1, m in ((1.18, .300, 5), (.250, -1.18, 8)):
        g = (x1 - x0) / m
        for j in range(m + 1): x = x0 + g * j; caja(s, x - .011, x + .011, F1 - .01, F1 + .040, M0 - .02, M1 + .02, "verde")
        for h in (M0 - .01, MM, M1 + .01): caja(s, x0, x1, F1 - .01, F1 + .034, h - .010, h + .010, "verde")
        for j in range(m):
            a, b = x0 + g * j, x0 + g * (j + 1)
            for z0, z1 in ((M0, MM), (MM, M1)):
                for u0, u1 in ((a, b), (b, a)): cara(s, [(u0 - .011, G, z0), (u0 + .011, G, z0), (u1 + .011, G, z1), (u1 - .011, G, z1)], "aspa", (0, 2.5, 2.2)); G += .0012
    for a, b in ((1.12, .30), (.22, -.93), (-.98, -1.17)):                                                                              # tapas: bisagras delante, cierres detras y asa
        for x in ((a - .14, b + .14) if a - b > .3 else ((a + b) / 2,)):
            for d in (2.62, 3.36): caja(s, x - .045, x + .045, d - .022, d + .022, TB(d) - .01, TB(d) + .028, "verde2")
        x = (a + b) / 2; asa(s, (x - min(.10, (a - b) / 3), 3.24, TB(3.24)), (x + min(.10, (a - b) / 3), 3.24, TB(3.24)), (0, 0, .045))
    for sx in (1, -1):
        for d0, d1, a1 in ((2.590, 2.750, 2.372), (3.045, 3.190, 2.355), (3.215, 3.360, 2.340)):                                              # costados: bastidores con malla
            x, a0 = sx * 1.205, 1.925; cara(s, [(x + sx * .006, d0, a0), (x + sx * .006, d1, a0), (x + sx * .006, d1, a1), (x + sx * .006, d0, a1)], "malla", (0, d0, 2.2), "malla_%d_%d" % (sx, int(d0 * 100)))
            for P in ((d0 - .022, d0 + .006, a0 - .02, a1 + .02), (d1 - .006, d1 + .022, a0 - .02, a1 + .02), (d0, d1, a0 - .022, a0 + .006), (d0, d1, a1 - .006, a1 + .022)): caja(s, x - sx * .01, x + sx * .038, *P, "verde2")
        for h in (2.11, 2.27): caja(s, sx * 1.20, sx * 1.209, 2.478, 2.548, h, h + .115, "hondo")                                                 # peldaños embutidos
        asa(s, (sx * 1.208, 2.80, 2.395), (sx * 1.208, 2.97, 2.39), (sx * .03, 0, 0)); cinta(s, (sx * 1.216, 2.885, 1.95), (sx * 1.216, 2.885, 2.33), .010, "verde2")
    caja(s, .476, .828, F1 + .040, F1 + .055, 1.965, 2.155, "placa_bandera"); caja(s, .24, .31, F1 + .03, F1 + .10, 2.26, 2.33, "oscuro")                       # placa con la bandera y luz de convoy
    # blindaje añadido del techo: escalon delante, esquinas en faceta y la mitad derecha mas larga
    B = [(-1.235, -.14, 2.458), (-1.0, -.08, 2.452), (-.50, -.42, 2.446), (.50, -.42, 2.446), (.92, 0.0, 2.452), (1.235, -.14, 2.458), (1.222, 1.0, 2.452), (-1.222, 1.545, 2.445)]
    T = [(-1.10, .03, 2.597), (-.86, .0, 2.60), (-.48, -.405, 2.54), (.48, -.405, 2.54), (.88, -.0, 2.59), (1.13, .06, 2.585), (1.165, 1.12, 2.600), (-1.175, 1.55, 2.560)]
    Y = [(-.95, .32, 2.645), (-.80, .20, 2.645), (-.46, -.02, 2.645), (.42, -.02, 2.645), (.78, .14, 2.645), (1.0, .32, 2.645), (1.0, 1.02, 2.645), (-1.0, 1.42, 2.645)]; c = (0, .5, 2.2)
    for i in range(8):
        j = (i + 1) % 8
        for P in ([B[i], B[j], T[j]], [B[i], T[j], T[i]]): cara(s, P, "placa", c, "pl_%d" % i)
        for P in ([T[i], T[j], Y[j]], [T[i], Y[j], Y[i]]): cara(s, P, "placa", c, "pr_%d" % i)
    cara(s, Y, "techo_placa", c)
    for sx, L in ((1, (.30, .82)), (-1, (.35, .80, 1.25))):
        for d in L: X = 1.105 + .05 * d; caja(s, sx * (X - .05), sx * (X + .03), d - .035, d + .035, 2.545, 2.603, "verde2")                                                      # cierres de las planchas del techo
    for a in ((.80, .30, 2.64), (-.98, .55, 2.63)): argolla(s, a)
    # visor del tirador (EMES 15), hundido en su rebaje: dos cuerpos con la ventana metida y tapa volada
    for P, h1 in ((((-.955, -.63), (-.915, -1.150), (-.660, -1.150), (-.660, -.63)), 2.535), (((-.660, -.63), (-.660, -1.225), (-.452, -1.225), (-.452, -.63)), 2.552)): s.poly_prism([Q(x, d, 0)[:2] for x, d in P], SUELO + 2.32 * M, SUELO + h1 * M, "verde")
    caja(s, -.895, -.665, -1.160, -1.15, 2.355, 2.515, "oscuro"); caja(s, -.865, -.695, -1.166, -1.16, 2.375, 2.497, "cristal"); caja(s, -.645, -.467, -1.235, -1.225, 2.350, 2.533, "oscuro"); caja(s, -.625, -.487, -1.241, -1.235, 2.370, 2.515, "cristal")
    for x0, x1, d, h in ((-.93, -.655, -1.195, 2.535), (-.675, -.438, -1.268, 2.552)): caja(s, x0, x1, d, -.63, h, h + .014, "verde2")
    for x, d in ((-.912, -1.20), (-.664, -1.265), (-.445, -1.265)): caja(s, x - .010, x + .010, d, -1.14, 2.345, 2.535, "verde2")
    # visor auxiliar, bajo su capota curva, y argolla de izado delante del techo
    A = [(.102 * math.cos(math.pi * k / 6), 2.385 + .120 * math.sin(math.pi * k / 6)) for k in range(7)]
    for (x0, h0), (x1, h1) in zip(A, A[1:]): cara(s, [(x0, -1.45, h0), (x1, -1.45, h1), (x1, -1.06, h1), (x0, -1.06, h0)], "verde2", (0, -1.25, 2.385), "capota")
    cara(s, [(x, -1.06, h) for x, h in A], "verde2", (0, -1.25, 2.385)); cara(s, [(x, -1.42, h) for x, h in A], "oscuro", (0, -1.25, 2.385))
    extr(s, [(-.86, 2.425), (-.77, 2.53), (-.72, 2.53), (-.64, 2.435)], .402, .424, "verde2"); caja(s, .37, .455, -.87, -.63, 2.42, 2.445, "verde2")
    # cupula del jefe, con visores alrededor, tapa y el visor trasero
    cx, cd = -.555, .58; tubo(s, (cx, cd, 2.63), (cx, cd, 2.672), .465, "verde", 16); tubo(s, (cx, cd, 2.672), (cx, cd, 2.768), .425, "cupula", 8); tubo(s, (cx, cd, 2.768), (cx, cd, 2.800), .455, "verde2", 16); tubo(s, (cx, cd, 2.800), (cx, cd, 2.822), .30, "escotilla", 16)
    extr(s, [(1.02, 2.62), (1.02, 2.80), (1.30, 2.80), (1.56, 2.74), (1.56, 2.62)], -.965, -.72, "verde"); asa(s, (cx - .08, cd - .14, 2.82), (cx + .08, cd - .14, 2.82), (0, 0, .045)); caja(s, cx - .09, cx + .09, cd + .30, cd + .44, 2.79, 2.84, "verde2")
    # escotilla del cargador: aro para la ametralladora, tapa y visor en la esquina del blindaje
    lx, ld = .59, .46; tubo(s, (lx, ld, 2.63), (lx, ld, 2.685), .415, "verde", 18); tubo(s, (lx, ld, 2.685), (lx, ld, 2.725), .405, "verde2", 18); tubo(s, (lx, ld, 2.725), (lx, ld, 2.745), .31, "escotilla", 16)
    caja(s, lx - .10, lx + .10, ld + .29, ld + .44, 2.70, 2.77, "verde2"); asa(s, (lx - .08, ld - .12, 2.745), (lx + .08, ld - .12, 2.745), (0, 0, .045))
    e = .7071; w = lambda a, b, h: (.70 + e * a + e * b, -.21 + e * a - e * b, h)                 # a: a lo largo del canto; b: hacia fuera
    for h0, h1, a0, a1, b0, b1, kd in ((2.44, 2.612, -.02, .30, -.18, .018, "verde"), (2.612, 2.630, -.035, .315, -.19, .045, "verde2"), (2.492, 2.598, .02, .26, .018, .026, "cristal")):
        P = [w(a, b, 0) for a, b in ((a0, b0), (a1, b0), (a1, b1), (a0, b1))]; s.poly_prism([Q(*v)[:2] for v in P], SUELO + h0 * M, SUELO + h1 * M, kd)
    # ametralladora MG3: afuste, cajon de mecanismos, culata, camisa del cañon, boca, alza y caja de municion
    mx_, mh = .95, 2.97; tubo(s, (mx_, .50, 2.70), (mx_, .50, 2.91), .026, "oscuro", 6); caja(s, mx_ - .035, mx_ + .035, .40, .62, 2.89, 2.925, "oscuro")
    caja(s, mx_ - .032, mx_ + .032, .28, .72, mh - .045, mh + .045, "arma"); caja(s, mx_ - .022, mx_ + .022, .72, .80, mh - .03, mh + .02, "arma"); caja(s, mx_ - .02, mx_ + .02, .80, .98, mh - .075, mh + .025, "arma"); caja(s, mx_ - .014, mx_ + .014, .62, .67, mh - .14, mh - .04, "arma")
    tubo(s, (mx_, .28, mh), (mx_, -.14, mh), .026, "arma", 6); tubo(s, (mx_, -.14, mh), (mx_, -.26, mh), .017, "arma", 6); caja(s, mx_ - .008, mx_ + .008, -.12, -.10, mh + .02, mh + .065, "arma"); caja(s, mx_ - .008, mx_ + .008, .34, .38, mh + .04, mh + .08, "arma"); caja(s, mx_ + .04, mx_ + .18, .38, .58, 2.83, 2.97, "verde2")
    # periscopio panoramico del jefe: tambor, cabeza con ventana y, por detras, el arco con su tejadillo
    px, pd = -.24, 1.18; tubo(s, (px, pd, 2.60), (px, pd, 2.71), .215, "verde", 14); tubo(s, (px, pd, 2.71), (px, pd, 2.76), .180, "verde2", 14)
    s.poly_prism([Q(px + x, pd + d, 0)[:2] for x, d in ((-.10, -.17), (.10, -.17), (.15, -.09), (.15, .10), (.10, .15), (-.10, .15), (-.15, .10), (-.15, -.09))], SUELO + 2.75 * M, SUELO + 2.99 * M, "verde", shrink=.06)
    caja(s, px - .092, px + .092, pd - .180, pd - .15, 2.775, 2.955, "oscuro"); caja(s, px - .068, px + .068, pd - .188, pd - .178, 2.795, 2.935, "cristal"); caja(s, px - .08, px + .08, pd + .14, pd + .165, 2.76, 2.95, "verde2")
    for e in (-1, 1): caja(s, px + e * .165 - .020, px + e * .165 + .020, pd + .12, pd + .20, 2.64, 3.058, "verde2")
    s.poly_prism([Q(px + x, pd + d, 0)[:2] for x, d in ((-.13, -.26), (.13, -.26), (.18, -.19), (.18, .15), (.14, .21), (-.14, .21), (-.18, .15), (-.18, -.19))], SUELO + 3.058 * M, SUELO + 3.092 * M, "tejadillo")
    caja(s, px - .115, px + .115, pd - .215, pd + .13, 2.99, 3.06, "oscuro")
    # detras de las escotillas: caja alta a la izquierda, equipo bajo, caja a la derecha con su orificio
    extr(s, [(1.045, 2.44), (1.045, 2.70), (1.58, 2.71), (1.66, 2.67), (1.70, 2.44)], .36, .952, "equipo", kinds={1: "equipo_top"}); extr(s, [(1.80, 2.44), (1.82, 2.60), (2.32, 2.585), (2.42, 2.50), (2.42, 2.43)], .16, .92, "equipo")
    extr(s, [(1.50, 2.44), (1.50, 2.70), (1.84, 2.705), (1.86, 2.44)], -1.13, -.42, "equipo"); tubo(s, (-1.12, 1.68, 2.60), (-1.134, 1.68, 2.60), .062, "oscuro", 12); cinta(s, (-1.05, 1.88, 2.60), (-1.05, 2.05, 2.48), .035, "verde2")
    caja(s, -.72, -.30, 1.98, 2.10, 2.45, 2.53, "verde2"); tubo(s, (.02, 1.84, 2.45), (.02, 1.84, 2.60), .03, "verde2", 6); tubo(s, (.02, 1.84, 2.60), (.02, 1.84, 2.66), .016, "oscuro", 5)
    tag(s, n0, TURRET)

def canon(s):
    """Cañon L/55: collarin, evacuador de humos abultado por arriba, manguito termico con abrazaderas y boca con su colimador."""
    n0 = len(s.faces)
    P = ((-1.68, .185, 2.0), (-2.10, .176, 2.0), (-2.13, .160, 2.0), (-2.55, .150, 2.0), (-2.57, .142, 2.0), (-2.76, .136, 2.0), (-2.785, .142, 2.012), (-2.84, .158, 2.032), (-2.93, .166, 2.045), (-3.29, .166, 2.045), (-3.37, .155, 2.030), (-3.42, .124, 2.006), (-3.425, .114, 2.0), (-3.50, .114, 2.0), (-3.51, .103, 2.0),
         (-4.78, .099, 2.0), (-4.79, .105, 2.0), (-4.98, .105, 2.0), (-4.99, .098, 2.0), (-5.96, .094, 2.0), (-5.97, .100, 2.0), (-6.11, .100, 2.0), (-6.115, .080, 2.0), (-6.47, .078, 2.0), (-6.50, .074, 2.0))      # (d, radio, altura del eje)
    for (d0, r0, h0), (d1, r1, h1) in zip(P, P[1:]): cono(s, d0, d1, r0, r1, "canon", 18, h0, h1)
    C = lambda r: [(r * math.sin(a), -6.50, CANON + r * math.cos(a)) for a in (2 * math.pi * k / 18 for k in range(18))]; A, B = C(.074), C(.060)
    for k in range(18): cara(s, [A[k], A[(k + 1) % 18], B[(k + 1) % 18], B[k]], "canon", (0, -6, CANON))
    cara(s, B, "boca", (0, -6, CANON))                                                                                                # anima de 120 mm
    caja(s, -.118, -.070, -6.36, -6.16, 1.955, 2.045, "verde2"); caja(s, -.165, -.105, -6.31, -6.30, 1.945, 2.055, "verde2"); caja(s, -.112, -.080, -6.366, -6.36, 1.970, 2.030, "cristal")      # colimador de la boca, a la derecha
    tag(s, n0, GUN)

def normales(verts):
    """El cañon es redondo: en cada punto se promedian las normales de las caras vecinas para que no se vean las facetas."""
    G = {}
    for v in verts:
        if v.get("bone_name") == GUN: G.setdefault(tuple(round(c, 2) for c in v["pos"]), []).append(v)
    for g in G.values():
        N = list({tuple(round(c, 4) for c in v["normal"]) for v in g})
        for v in g: n = v["normal"]; v["_n"] = sg.norm(tuple(map(sum, zip(*[m for m in N if sg.dot(m, n) > .82]))))
    for g in G.values():
        for v in g: v["normal"] = v.pop("_n")


def build():
    s = sg.Ship(); casco(s); torre(s); canon(s)
    for f in s.faces:
        if f["kind"] == "bandera": f["esc"] = 1.5                # el escudo de la bandera pide mas detalle que el resto
    return s

# ----------------------------------------------------------------------------- pintura
VERDE = (84, 93, 70)                          # verde del Ejercito de Tierra
tono = lambda k: tuple(int(v * k) for v in VERDE)
TINTA, EMBLEMA = (34, 39, 40), (38, 43, 42)    # numeral de la torre; escudo y unidad de la cuña
COLOURS = {k: VERDE for k in ("verde", "proa", "glacis", "techo_casco", "cubierta", "costado", "faldon", "faldon_alto", "aleta_1", "aleta_-1", "persiana", "torre_d", "torre_i", "hombro", "techo", "cuna_sup", "cuna_lado", "cuna_inf", "techo_cesta", "placa", "techo_placa", "cupula", "canon", "techo_cuna", "rebaje", "faldon_punta")}
COLOURS.update({"verde2": tono(.90), "proa_baja": tono(.92), "popa_baja": tono(.88), "bajo": tono(.66), "llanta": (128, 132, 112), "motriz": tono(.98), "buje": tono(1.0), "goma": (34, 34, 33), "cadena": (62, 48, 39), "cadena_int": (42, 37, 34), "zapata": (43, 43, 43), "conector": (104, 74, 54), "guia": (82, 74, 68), "brazo": tono(.5), "cuenco": tono(.84), "disco": tono(.90), "plato": tono(.74), 
                "oscuro": (40, 42, 39), "arma": (34, 35, 35), "cristal": (46, 66, 66), "faro": (214, 212, 196), "naranja": (206, 112, 32), "tubo": tono(.78), "claro": (136, 138, 122), "cuna_inf2": tono(.90), "cuna_int": tono(.62), "rebaje_l": tono(.92), "lanza_tapa": (62, 65, 58), "lanza": tono(.90), "antena": (40, 41, 38), "boca": (18, 18, 18),
                "ventilador": (36, 38, 35), "pilotos_1": tono(.8), "pilotos_-1": tono(.8), "hondo": (30, 32, 29), "lama": tono(1.04), "piloto": (112, 44, 34), "rojo": (188, 38, 32), "cable": (150, 151, 138), "tapa_1": tono(.94), "tapa_-1": tono(.94), "enganche": tono(.78), "malla": (27, 28, 27), "placa_bandera": VERDE, "aspa": tono(1.12), "lanza_boca": tono(.76), "equipo": tono(.97), "equipo_top": tono(.97), "escotilla": tono(.95), "tejadillo": tono(1.0), "reja": (38, 40, 36), "malla_fina": (40, 42, 38), "tapa_toma": tono(.98), "registro": tono(.95), "registro_top": tono(1.0), "cofre": VERDE, "techo_cofre": VERDE, "tapa_conductor": tono(1.0), "bandera": (172, 26, 32)})
COLOURS.update({k + "_top": v for k, v in list(COLOURS.items())})
PLAIN, GRIME = set(COLOURS), 0.3               # sin chapas de buque ni chorretones

def extra(img, d, charts, density, to_px):
    """Detalle pintado a tres veces el tamaño y reducido: juntas, tornilleria, rejillas, cadena y marcas."""
    import numpy as np
    K = 3; A = np.asarray(img.convert("RGB")).astype(np.float32); rng = np.random.default_rng(16); g = np.zeros(A.shape[:2], np.float32)
    for n, p in ((90, .045), (340, .035)): g += p * (np.asarray(Image.fromarray(rng.random((n, n)).astype(np.float32)).resize(img.size, Image.BICUBIC)) * 2 - 1)       # desgaste suave
    lona = Image.fromarray(np.clip(A * (1 + g[..., None]), 0, 255).astype(np.uint8)).resize((img.width * K, img.height * K), Image.NEAREST)
    pinta(ImageDraw.Draw(lona), charts, density * K, lambda c, p: tuple(v * K for v in to_px(c, p))); img.paste(lona.resize(img.size, Image.BOX))

def pinta(D, charts, density, to_px):
    u = density * M; lw = max(2, round(.012 * u)); JU, LU, TO, NE, OS = tono(.45), tono(1.22), tono(.62), (20, 21, 20), (44, 47, 41); rnd = random.Random(2)
    font = lambda h: ImageFont.truetype(sg.FONT, max(8, int(h * u)))
    for c in charts:
        for f in c["faces"]:
            k = f["kind"]; pts = f["pts"]; R, n = c["R"], f["n"]
            W = [((p[0]) / M, (p[1] - EJE) / M, (p[2] - SUELO) / M) for p in pts]; P = [to_px(c, p) for p in pts]
            mn = [min(w[i] for w in W) for i in range(3)]; mx = [max(w[i] for w in W) for i in range(3)]; md = [(a + b) / 2 for a, b in zip(mn, mx)]
            def q(x, d, h): return to_px(c, Q(x, d, h))
            def linea(a, b, col=JU, w=1): D.line([q(*a), q(*b)], fill=col, width=int(lw * w))
            def punto(p, r=.013, col=TO): a = q(*p); g = r * u; D.ellipse((a[0] - g, a[1] - g, a[0] + g, a[1] + g), fill=col)
            def poli(L, col, borde=None): L = [q(*p) for p in L]; D.polygon(L, fill=col); borde and D.line(L + L[:1], fill=borde, width=lw)
            def circ(p, r, col=None, borde=None, w=1): a = q(*p); g = r * u; D.ellipse((a[0] - g, a[1] - g, a[0] + g, a[1] + g), fill=col, outline=borde, width=int(lw * w))
            if k in ("glacis", "techo_casco", "cubierta", "proa", "aleta_1", "aleta_-1", "faldon", "faldon_alto", "faldon_punta") and not str(c["key"]).startswith("corte_"): D.line(P + P[:1], fill=tono(.72), width=lw)          # cantos
            if k == "cuna_inf":                                      # tornillos avellanados bajo el filo
                sx = 1 if md[0] > 0 else -1; D.line(P + P[:1], fill=tono(.74), width=lw)
                for x in (.30, .46, .64, .82, 1.0, 1.15) if sx < 0 else (.46, .64, .82, 1.0, 1.15): e = .28; circ((sx * x, filo(x) + e * .40, 2.045 - e * .23), .030, None, tono(1.12), .8); punto((sx * x, filo(x) + e * .40, 2.045 - e * .23), .012, tono(.55))
            if k in ("cuna_inf2", "rebaje"): D.line(P + P[:1], fill=tono(.72), width=lw)
            if k == "glacis":
                H = GL
                for x in (-1.06, 1.06): linea((x, -2.99, H(-2.99)), (x, -1.75, H(-1.75)), JU, 1.4); linea((x, -1.75, H(-1.75)), (x * 1.35, -1.08, H(-1.08)), JU, 1.4)
                linea((-1.71, -1.40, H(-1.4)), (1.71, -1.40, H(-1.4))); linea((0.2, -2.95, H(-2.95)), (.2, -1.4, H(-1.4)))
                for sx in (1, -1):                                        # registros atornillados sobre los guardabarros
                    L = [(sx * 1.16, -2.18), (sx * 1.44, -2.18), (sx * 1.44, -1.48), (sx * 1.24, -1.48)]; poli([(x, d, H(d)) for x, d in L], tono(1.04), JU); [punto((x, d, H(d)), .012) for a, b in zip(L, L[1:] + L[:1]) for e in (.15, .5, .85) for x, d in [((a[0] + (b[0] - a[0]) * e) * .94 + sx * 1.32 * .06, (a[1] + (b[1] - a[1]) * e) * .94 - 1.83 * .06)]]
                L = [(.42, -1.95), (.92, -1.95), (.92, -1.50), (.42, -1.50)]; poli([(x, d, H(d)) for x, d in L], tono(1.03), JU); [punto((x, d, H(d)), .012) for x in (.46, .67, .88) for d in (-1.91, -1.72, -1.54)]
                for d in (-2.8, -2.45, -2.1, -1.75):
                    [(punto((x, d, H(d)), .019), punto((x - .004, d - .005, H(d)), .010, LU)) for x in (-.95, -.6, -.15, .33, .67, 1.0) if not (-2.05 < d < -1.4 and (-.9 < x < -.1 or .4 < x < .95))]
                for x in (-.9, -.45, 0, .45, .9): punto((x, -2.96, H(-2.96)), .013)
            elif k == "techo_casco":
                circ((0, 0, TC), 1.06, tono(.82), JU); circ((0, 0, TC), 1.0, tono(.7), JU)
                for sx in (1, -1):                                        # registros del techo de la barcaza, con su tornilleria
                    for d in (-.75, .12, .75): linea((sx * 1.10, d, TC), (sx * 1.7, d, TC), TO)
                    for d0, d1, x0 in ((-.93, -.80, 1.02), (-.42, .05, 1.16), (.20, .68, 1.16)):
                        L = [(sx * x0, d0), (sx * 1.56, d0), (sx * 1.56, d1), (sx * x0, d1)]; poli([(x, d, TC) for x, d in L], tono(1.04), JU); [punto((sx * x, d, TC), .012) for x in (x0 + .04, (x0 + 1.56) / 2, 1.52) for d in (d0 + .04, d1 - .04)]
                linea((-1.7, 1.26, TC), (1.7, 1.26, TC), TO)
            elif k == "cubierta":                                        # juntas y tornillos de la cubierta del motor
                z = lambda x, d: (x, d, hc(d))
                for x in (1.20, -1.21): linea(z(x, 1.45), z(x, 4.15), JU, 1.3)
                for d in (2.02, 2.90): linea(z(-1.2, d), z(1.2, d), JU, 1.2)
                linea(z(0, 2.90), z(0, 4.1), TO); linea(z(0, 1.45), z(0, 2.02), TO); linea(z(-1.2, 1.45), z(1.2, 1.45), JU)
                for d in (2.15, 3.05, 3.95): linea(z(1.22, d), z(1.70, d), TO)
                for d in (1.55, 1.92, 2.12, 2.80, 3.0): [punto(z(x, d), .014) for x in (-1.12, -.56, -.05, .05, .56, 1.12)]
                for d in (1.6, 2.0, 2.3, 2.9, 3.2, 3.8, 4.1): punto(z(1.67, d), .013); punto(z(1.26, d), .013)
                for sx in (1, -1): circ(z(sx * .565, 3.51), .55, None, tono(.6), 1.5); circ(z(sx * .80, 2.36), .285, None, tono(.62), 1.4); poli([z(sx * a, b) for a, b in ((.30, 1.56), (.95, 1.56), (.95, 1.92), (.30, 1.92))], tono(1.04), JU)
            elif k == "reja" and n[2] > .9:                              # malla del ventilador, con sus nervios
                c0 = md; m_ = .475; G = (84, 90, 74)
                for j in range(-7, 8):
                    e = j * .062; w = math.sqrt(max(0, m_ * m_ - e * e)); linea((c0[0] + e, c0[1] - w, c0[2]), (c0[0] + e, c0[1] + w, c0[2]), G, .55); linea((c0[0] - w, c0[1] + e, c0[2]), (c0[0] + w, c0[1] + e, c0[2]), G, .55)
                for j in range(4): w = math.pi * j / 4; linea((c0[0] - m_ * math.cos(w), c0[1] - m_ * math.sin(w), c0[2]), (c0[0] + m_ * math.cos(w), c0[1] + m_ * math.sin(w), c0[2]), tono(1.05), 1.5)
                circ(c0, .10, tono(.95), JU); circ(c0, .29, None, tono(1.0), 1.2)
            elif k == "tapa_toma" and n[2] > .9: circ(md, .17, None, TO); [punto((md[0] + .21 * math.cos(j * .785), md[1] + .21 * math.sin(j * .785), md[2]), .012) for j in range(8)]
            elif k == "registro_top": D.line(P + P[:1], fill=JU, width=lw); [punto((x, d, md[2]), .012) for x in (mn[0] + .03, mx[0] - .03) for d in (mn[1] + .03, mx[1] - .03)]
            elif k == "techo_cofre": D.line(P + P[:1], fill=TO, width=lw); mx[1] < 4.05 and [linea((-1.245, d, mn[2]), (-1.71, d, mn[2]), JU, 1.2) for d in (3.30,)]
            elif k == "cofre" and n[0] < -.9:                            # costado del cofre: asa embutida, registro y tornillos
                x = md[0]; linea((x, 3.02, 1.60), (x, 3.02, 1.88), JU, 1.2); poli([(x, a, h) for a, h in ((2.62, 1.745), (2.90, 1.745), (2.90, 1.800), (2.62, 1.800))], tono(.74), JU); [punto((x, a, h), .016, NE) for a, h in ((2.55, 1.815), (2.98, 1.825), (3.95, 1.85))]
            elif k == "tapa_conductor": D.line(P + P[:1], fill=JU, width=int(lw * 1.3)); [punto((x, d, GL(d) + .025), .014) for x in (-.83, -.19) for d in (-1.96, -1.72, -1.48)]
            elif k == "proa_baja": PB = lambda x, h: (x, -3.32 + .74 * (1.10 - h) / .58, h); [punto(PB(x, 1.045), .016) for x in (-.9, -.6, -.3, 0, .3, .6, .9)]; [linea(PB(x, .88), PB(x * .92, .60), TO) for x in (-1.0, 1.0)]
            elif k in ("tapa_1", "tapa_-1") and abs(n[1]) > .9:
                sx = 1 if k[-2] != "-" else -1; y_ = mx[1]; D.line(P + P[:1], fill=JU, width=int(lw * 1.4)); [punto((sx * a, y_, b), .014, tono(.5)) for a in (.135, .665) for b in (1.04, 1.27)]
                if sx > 0: a, b = q(.17, y_, 1.235), q(.63, y_, 1.085); x0, x1 = sorted((a[0], b[0])); D.rectangle((x0, a[1], x1, b[1]), fill=(214, 213, 204), outline=(60, 60, 56), width=lw); D.text(((x0 + x1) / 2, (a[1] + b[1]) / 2), "ET 111", fill=(150, 30, 30), font=font(.105), anchor="mm")
                else: circ((-.40, y_, 1.155), .105, (214, 213, 204), (60, 60, 56))      # disco blanco de convoy, liso
            elif k == "enganche" and abs(n[1]) > .9: [punto((.085 * math.cos(math.pi * j / 4 + .4), md[1], .84 + .085 * math.sin(math.pi * j / 4 + .4)), .016, tono(1.1)) for j in range(8)]
            elif k == "piloto" and abs(n[1]) > .9: m_ = min(mn[0], mx[0], key=abs); s_ = 1 if md[0] > 0 else -1; poli([(m_ + s_ * .135, md[1], mn[2]), (m_ + s_ * .21, md[1], mn[2]), (m_ + s_ * .21, md[1], mx[2]), (m_ + s_ * .135, md[1], mx[2])], (186, 98, 40)); D.line(P + P[:1], fill=(40, 32, 28), width=lw)
            elif k == "lama" and n[2] < .3: linea((-1.65, md[1], mx[2]), (1.65, md[1], mx[2]), tono(1.25), 1.2)
            elif k == "placa_bandera" and abs(n[1]) > .9: bandera(D, q(*md), .50 * u, .245 * u)
            elif k == "malla":                                           # malla en rombos
                ex = abs(n[0]) > .7; T = lambda t_, h: (md[0], t_, h) if ex else (t_, md[1], h); a, b = (mn[1], mx[1]) if ex else (mn[0], mx[0]); m = 1 if ex else 20; z0, z1 = mn[2], mx[2]; f_ = 2 if ex else 4; G = tono(1.12)
                for j in range(m):
                    x0, x1 = a + (b - a) * j / m, a + (b - a) * (j + 1) / m
                    for e in range(f_): h_, g_ = z0 + (z1 - z0) * e / f_, z0 + (z1 - z0) * (e + 1) / f_; linea(T(x0, h_), T(x1, g_), G, 2.4); linea(T(x1, h_), T(x0, g_), G, 2.4); linea(T(x0, g_), T(x1, g_), G, 2.0)
            elif k == "ventilador" and abs(n[1]) > .9:
                for e in (.028, .056, .084, .112): circ((md[0], md[1], md[2]), e, None, (92, 97, 84), 1.3)
                for j in range(8): w = math.pi * j / 4; linea(md, (md[0] + .138 * math.cos(w), md[1], md[2] + .138 * math.sin(w)), (92, 97, 84), 1.2)
            elif k == "proa":
                PR = lambda x, h: (x, -3.32 + .32 * (h - 1.10) / .30, h); poli([PR(x, h) for x, h in ((-.16, 1.345), (.16, 1.345), (.02, 1.155), (-.16, 1.155))], tono(1.05), JU)
                for x in (-.45, -.28, .28, .45): punto(PR(x, 1.325), .016); punto(PR(x, 1.155), .016)
                for x in (-.52, .52): linea(PR(x, 1.105), PR(x, 1.39), TO)
            elif k == "aleta_-1" and len(W) == 4:                        # clase de puente, en amarillo
                a = q(-1.33, -3.155, 1.265); D.ellipse((a[0] - .13 * u, a[1] - .085 * u, a[0] + .13 * u, a[1] + .085 * u), fill=(214, 168, 36)); D.text(a, "70", fill=(30, 30, 26), font=font(.12), anchor="mm")
            elif k == "faldon_punta" and abs(n[0]) > .9: [punto((mx[0] if n[0] > 0 else mn[0], d, h), .015) for d, h in ((-3.14, 1.20), (-3.08, 1.05), (-2.95, 1.29), (-2.80, 1.30), (-2.80, .97))]
            elif k in ("faldon", "faldon_alto", "costado") and abs(n[0]) > .9:
                x = md[0]
                if k == "faldon_alto":
                    for d in (-2.15, -1.545): linea((x, d, 1.35), (x, d, min(1.655, 1.41 + .245 * (d + 2.73) / 1.78)), JU, 1.6)
                    for d in (-2.62, -2.21, -2.10, -1.60, -1.50, -.99): circ((x, d, 1.392), .022, None, NE, 1.2)
                elif k == "faldon" and mx[1] < -.8:                      # planchas blindadas, tres piezas
                    for d in (-2.11, -1.49): linea((x, d, mn[2]), (x, d, 1.345), JU, 1.6)
                    for d in (-2.66, -2.17, -2.05, -1.55, -1.43, -.91): punto((x, d, 1.285), .020, NE)
                elif k == "faldon" and mn[1] > 3: [punto((x, d, 1.287), .013) for d in (3.51, 3.73, 3.945, 4.16)]
                elif k == "faldon":
                    for d in (-.04, .78, 1.645, 2.54): linea((x, d, .89), (x, d, 1.335), JU, 1.5)
                    for j in range(19): punto((x, -.77 + j * .222, 1.290), .013)
                    for d in (-.72, -.35, -.01, .30, .65, .87, 1.10, 1.32, 1.54, 1.77, 1.99, 2.42, 2.65, 2.95): punto((x, d, .945), .012)
                elif mx[1] < 1.45:                                       # costado de la barcaza, tramo delantero
                    linea((x, .32, 1.36), (x, .32, TC), JU, 1.3)
                    for d, h in ((.27, 1.50), (1.30, 1.54)): circ((x, d, h), .026, None, JU); punto((x, d, h), .010)
                else:                                                     # tramo del motor: rejilla y una sola tapa grande de cantos redondos; el resto, liso
                    linea((x, 1.405, 1.36), (x, 1.405, hc(1.4)), JU, 1.3); poli([(x, a, h) for a, h in ((1.435, 1.385), (1.690, 1.385), (1.690, 1.612), (1.435, 1.612))], OS, JU)
                    for j in range(8): linea((x, 1.451 + .0318 * j, 1.390), (x, 1.451 + .0318 * j, 1.607), tono(1.02), .9)
                    r = .055; a0, a1, h0, h1 = 2.055, 2.865, 1.420, 1.645; L = [(a + r * math.cos(w), h + r * math.sin(w)) for a, h, g in ((a1 - r, h1 - r, 0), (a0 + r, h1 - r, 1), (a0 + r, h0 + r, 2), (a1 - r, h0 + r, 3)) for w in (math.pi / 2 * (g + e / 4) for e in range(5))]
                    poli([(x, a, h) for a, h in L], tono(1.02), JU); linea((x, 2.375, 1.580), (x, 2.525, 1.580), NE, 1.8); punto((x, 2.375, 1.580), .014, NE); punto((x, 2.525, 1.580), .014, NE)
                    poli([(x, a, h) for a, h in ((2.435, 1.640), (2.475, 1.640), (2.475, 1.690), (2.435, 1.690))], tono(1.12), JU); [punto((x, a, h), .013) for a, h in ((2.25, 1.605), (2.68, 1.605))]; [linea((x, a, 1.405), (x, a, 1.450), tono(1.2), 2.2) for a in (2.15, 2.75)]
            elif k == "cadena" and len(W) == 4: linea([(a + b) / 2 for a, b in zip(W[0], W[3])], [(a + b) / 2 for a, b in zip(W[1], W[2])], (44, 35, 29), 1.5)
            elif k == "zapata" and abs(mx[0] - mn[0]) > .15 and len(W) == 4:      # goma gastada
                for j in range(3): a = [sum(w) / 4 for w in zip(*W)]; punto((a[0] + rnd.uniform(-.08, .08), a[1] + rnd.uniform(-.03, .03), a[2] + rnd.uniform(-.03, .03)), rnd.uniform(.008, .016), (62, 61, 59))
            elif k == "conector" and abs(n[0]) > .9: circ(md, .020, (52, 40, 33)); circ(md, .011, (124, 92, 68))
            elif k == "techo_cesta":                                     # tapas de los cofres
                for a, b in ((1.12, .30), (.22, -.93), (-.98, -1.17)): poli([(x, d, TB(d)) for x, d in ((a, 2.56), (b, 2.56), (b, 3.41), (a, 3.41))], tono(1.03), JU); [punto((x, d, TB(d)), .012) for x in (a - .04, b + .04) for d in (2.62, 2.98, 3.34)]
            elif k == "escotilla" and n[2] > .9:
                circ(md, .25, None, JU); circ(md, .07, None, TO); [punto((md[0] + .21 * math.cos(math.pi * j / 4), md[1] + .21 * math.sin(math.pi * j / 4), md[2]), .012) for j in range(8)]
            elif k == "equipo_top":
                D.line(P + P[:1], fill=JU, width=lw)
                if md[0] > 0: poli([(x, d, md[2]) for x, d in ((.46, 1.12), (.86, 1.12), (.86, 1.50), (.46, 1.50))], OS, JU); [linea((.47, 1.155 + .045 * j, md[2]), (.85, 1.155 + .045 * j, md[2]), tono(.95), 1.2) for j in range(8)]
                else: [linea((x, 1.54, md[2]), (x, 2.0, md[2]), TO) for x in (-.73, -.49)]; [punto((x, d, md[2])) for x in (-.93, -.29) for d in (1.57, 1.97)]
            elif k == "tejadillo_top": D.line(P + P[:1], fill=TO, width=lw); [punto((md[0] + a, md[1] + b, md[2])) for a in (-.17, .17) for b in (-.1, .1)]
            elif k == "techo" and mx[1] > 2: [linea((-1.05, d, 2.48), (1.05, d, 2.48)) for d in (1.96, 2.40)]; [punto((x, d, 2.48), .013) for x in (-1.0, -.6, -.2, .2, .6, 1.0) for d in (2.03, 2.33)]
            elif k == "techo_placa":
                for x, d_, r_ in ((-.555, .58, .50), (.59, .46, .45)): circ((x, d_, 2.645), r_, None, TO)
                for x, d_ in ((0, .05), (.02, .35), (.03, .75), (.92, .95), (-.92, 1.05), (.4, .97), (.15, 1.05), (-.55, 1.22), (-.92, .25)): punto((x, d_, 2.645), .02)
            elif k == "placa" and str(c["key"]) == "pr_2": [punto((x, -.30, 2.57), .018) for x in (-.40, -.30, .10, .20, .40)]
            elif k == "cupula" and abs(n[2]) < .5: D.rectangle((min(p[0] for p in P) + .022 * u, min(p[1] for p in P) + .016 * u, max(p[0] for p in P) - .022 * u, min(p[1] for p in P) + .080 * u), fill=(46, 66, 66))
    # --- cuñas: placas atornilladas, junta, trampillas y marcas, por cada banda
    ch = {c["key"]: c for c in charts if isinstance(c["key"], str)}
    bandera_pinta(D, ch, to_px, lambda u, v: Q(*tela(u, v)))
    for lado, sx in (("i", 1), ("d", -1)):
        for j in range(8):                                                   # ruedas: tornillos del plato y del buje, y sombra del cuenco
            d0, h0, R_ = (RUEDAS[j], .455, .35) if j < 7 else (-2.75, .87, .30); c = ch["rueda_%d_%d" % (sx, j)]; q = lambda a, rr: to_px(c, Q(sx * 1.66, d0 + rr * math.sin(a), h0 + rr * math.cos(a)))
            o = q(0, 0)
            g = (R_ - .057) * u; D.ellipse((o[0] - g, o[1] - g, o[0] + g, o[1] + g), outline=(134, 138, 118), width=int(.019 * u)); g = (R_ - .066) * u; D.ellipse((o[0] - g, o[1] - g, o[0] + g, o[1] + g), outline=tono(.6), width=lw)
            g = .030 * u; D.ellipse((o[0] - g, o[1] - g, o[0] + g, o[1] + g), fill=tono(.6)); g = .019 * u; D.ellipse((o[0] - g, o[1] - g, o[0] + g, o[1] + g), fill=(176, 44, 36))
            for rr, col, w in ((R_ * .60, tono(.55), 1.6), (R_ * .33, tono(.52), 2.2), ): g = rr * u; D.ellipse((o[0] - g, o[1] - g, o[0] + g, o[1] + g), outline=col, width=int(lw * w))
            for a in (2 * math.pi * (k + .5) / 8 for k in range(8)):
                p = q(a, R_ * .47); g = .0175 * u; D.ellipse((p[0] - g, p[1] - g, p[0] + g, p[1] + g), fill=tono(.42)); g = .012 * u; D.ellipse((p[0] - g - lw * .3, p[1] - g - lw * .5, p[0] + g - lw * .3, p[1] + g - lw * .5), fill=tono(1.18))
        c = ch["motriz_%d" % sx]; q = lambda a, rr: to_px(c, Q(sx * 1.69, 3.68 + rr * math.sin(a), .87 + rr * math.cos(a)))       # rueda motriz: ventanas, nervios y tornillos
        arco = lambda a0, a1, r, m=6: [q(a0 + (a1 - a0) * e / m, r) for e in range(m + 1)]
        for j in range(12):                                                  # doce casillas: seis abiertas y seis ciegas, alternas, y doce tornillos en el plato
            a = math.pi * j / 6; D.polygon(arco(a - .228, a + .228, .233) + [q(a + .215, .178), q(a, .166), q(a - .215, .178)], fill=(17, 18, 17) if j % 2 == 0 else tono(.86), outline=tono(.58)); D.line([q(a + .2618, .160), q(a + .2618, .232)], fill=tono(1.14), width=int(lw * 1.6))
            D.line([q(a - .2618, .158), q(a, .163), q(a + .2618, .158)], fill=tono(1.14), width=int(lw * 1.6)); p = q(a + .2618, .125); g = .0175 * u; D.ellipse((p[0] - g, p[1] - g, p[0] + g, p[1] + g), fill=tono(.46)); g = .0135 * u; D.ellipse((p[0] - g, p[1] - g, p[0] + g, p[1] + g), fill=tono(1.04))
        for j in range(6): a = math.pi * j / 3; D.line([q(a, .02), q(a, .150)], fill=tono(.62), width=int(lw * 2.4)); D.line([q(a, .02), q(a, .150)], fill=tono(1.14), width=int(lw * 1.2))
        for j in range(12): p = q(2 * math.pi * (j + .5) / 12, .288); g = .019 * u; D.ellipse((p[0] - g, p[1] - g, p[0] + g, p[1] + g), fill=tono(.48)); g = .012 * u; D.ellipse((p[0] - g, p[1] - g, p[0] + g, p[1] + g), fill=tono(1.16))
        # cuña, cara de arriba: junquillo del filo, tornillos y chapas atornilladas
        xi = XI[sx]; c = ch["cuna_" + lado]; q = lambda x, t: to_px(c, Q(sx * x, *rampa(x, t)[1:])); pt = lambda p, r, col: D.ellipse((p[0] - r * u, p[1] - r * u, p[0] + r * u, p[1] + r * u), fill=col); tz = lambda h: (h - 2.045) / .29
        D.line([q(xi, .015), q(1.27, .015)], fill=tono(1.20), width=int(lw * 2.2)); D.line([q(xi, .060), q(1.265, .060)], fill=tono(.60), width=int(lw * 1.3)); D.line([q(1.262, .02), q(1.238, .98)], fill=tono(1.20), width=int(lw * 2)); D.line([q(1.235, .05), q(1.212, .97)], fill=tono(.62), width=int(lw)); D.line([q(xi, .02), q(xi, .98)], fill=JU, width=int(lw * 1.6)); D.line([q(xi, .985), q(1.24, .985)], fill=tono(.66), width=lw)
        for x, t in ([(.402, .14), (.877, .14), (.57, .84), (1.14, .84)] if sx > 0 else [(.26, .11), (.443, .11), (.625, .11), (.81, .11), (1.145, .76), (.38, .80)]): p = q(x, t); pt(p, .030, tono(1.24)); pt(p, .017, tono(.56))
        for x, t in ((.40, .52), (.40, .90), (.92, .50), (1.02, .93), (.80, .93)) if sx > 0 else ((.23, .45), (.23, .85), (.75, .32), (.55, .32), (.95, .55), (1.10, .45)): pt(q(x, t), .012, TO)
        for L in (([(.41, 2.214), (.673, 2.210), (.79, 2.080), (.54, 2.078)], [(.972, 2.190), (1.152, 2.190), (1.240, 2.092), (.995, 2.081), (.945, 2.115)]) if sx > 0 else ([(.922, 2.117), (1.178, 2.117), (1.205, 2.078), (.962, 2.077)],)):
            P = [q(x, tz(h)) for x, h in L]; D.polygon(P, fill=tono(1.24)); D.line(P + P[:1], fill=tono(.60), width=lw); m = (sum(p[0] for p in P) / len(P), sum(p[1] for p in P) / len(P)); [pt((p[0] * .84 + m[0] * .16, p[1] * .84 + m[1] * .16), .011, tono(.5)) for p in P]
            if len(L) == 5: [D.polygon([q(x, tz(h)) for x, h in ((1.045 + .046 * e0, 2.161 - .036 * e0), (1.150 + .046 * e0, 2.161 - .036 * e0), (1.150 + .046 * e1, 2.161 - .036 * e1), (1.045 + .046 * e1, 2.161 - .036 * e1))], fill=col) for e0, e1, col in ((0, 1, (176, 24, 34)), (.25, .75, (232, 178, 20)))]
        if sx < 0:                                                           # cantos del rebaje del visor
            L = [q(.935, 1), q(.937, .682), q(.465, .507), q(.43, 1)]; D.line(L, fill=tono(.60), width=int(lw * 1.5))
        # costados de la cuña: junta de las dos planchas, trampillas, tornillos, escudo y unidad
        Z = lambda key, d, h, x=1.36: to_px(ch[key + lado], Q(sx * x, d, h))
        for key, a, b in (("cl_", (1.305, -.96, 2.362), (1.416, -.88, 2.05)), ("cl2_", (1.305, -.96, 2.362), (1.416, -.88, 2.05)), ("clb_", (1.416, -.88, 2.05), (1.318, -.955, 1.72)), ("cl2b_", (1.416, -.88, 2.05), (1.318, -.955, 1.72))): D.line([to_px(ch[key + lado], Q(sx * p[0], *p[1:])) for p in (a, b)], fill=NE, width=int(lw * 2.2))
        for key, h0, h1 in (("cl_", 2.145, 2.200), ("clb_", 1.868, 1.923)):
            L = [Z(key, -1.24, h0), Z(key, -.925, h0), Z(key, -.935, h1), Z(key, -1.21, h1)]; D.line(L + L[:1], fill=NE, width=int(lw * 1.5)); [pt(Z(key, d, (h0 + h1) / 2), .012, NE) for d in (-1.10, -.99)]
        for key, L in (("cl_", ((-1.27, 2.29), (-1.20, 2.29), (-1.04, 2.26), (-1.02, 2.32), (-.99, 2.09), (-1.37, 2.09), (-1.70, 2.08))), ("clb_", ((-1.42, 1.97), (-1.05, 1.97), (-1.10, 1.80), (-1.26, 1.78), (-1.70, 2.02))), ("cl2_", ((-.86, 2.31), (-.80, 2.34), (-.36, 2.38), (-.05, 2.34), (.25, 2.41), (-.39, 2.11), (.06, 2.11), (-.85, 2.11))), ("cl2b_", ((-.85, 1.97), (-.38, 1.98), (.05, 1.98), (-.89, 1.79), (-.79, 1.76), (-.37, 1.79), (0.0, 1.76), (.18, 1.79)))):
            for d, h in L: p = Z(key, d, h); pt(p, .015, tono(.56)); pt((p[0] - .004 * u, p[1] - .005 * u), .008, tono(1.14))
        MA = EMBLEMA; a = Z("cl2_", -.235, 2.325, 1.325); w, g = .068 * u, .085 * u; L = [(a[0] - w, a[1] - g), (a[0] + w, a[1] - g), (a[0] + w, a[1] + g * .35)] + [(a[0] + w * math.cos(e), a[1] + g * .35 + g * .65 * math.sin(e)) for e in (math.pi * j / 6 for j in range(1, 6))] + [(a[0] - w, a[1] + g * .35)]
        D.line(L + L[:1], fill=MA, width=int(lw * 1.4)); D.line([(a[0], a[1] - g), (a[0], a[1] + g)], fill=MA, width=lw); D.line([(a[0] - w, a[1] - g * .1), (a[0] + w, a[1] - g * .1)], fill=MA, width=lw); D.ellipse((a[0] - w * .42, a[1] - g * .42, a[0] + w * .42, a[1] + g * .22), fill=MA)       # escudo
        a = Z("cl2_", -.20, 2.188, 1.365); D.rectangle((a[0] - .150 * u, a[1] - .038 * u, a[0] + .150 * u, a[1] + .038 * u), outline=MA, width=int(lw * 1.3)); D.text(a, "RAC 16", fill=MA, font=font(.068), anchor="mm")
        # costado de la torre: numeral a su tamaño y su sitio, soldadura y tornillos
        c = ch["t_torre_" + lado]; q = lambda d, h: to_px(c, Q(sx * BL, d, h))
        for e in (-.135, 0, .135): a, b = q(.735 + e, 2.165), q(.735 + e, 2.392); r = .021 * u; D.rectangle((a[0] - r, b[1], a[0] + r, a[1]), fill=TINTA); D.polygon([(b[0] - r, b[1]), (b[0] + r, b[1]), (b[0] - r, b[1] + .062 * u), (b[0] - .058 * u, b[1] + .078 * u), (b[0] - .058 * u, b[1] + .040 * u)], fill=TINTA)
        D.line([q(.985, 1.80), q(.985, 2.44)], fill=tono(.80), width=lw); D.line([q(.395, 1.73), q(.395, 2.44)], fill=JU, width=int(lw * 1.6)); D.line([q(2.448, 1.90), q(2.448, 2.42)], fill=tono(.7), width=lw)
        for d, h in ((1.13, 1.99), (1.13, 1.94), (.50, 1.78), (.50, 2.41), (2.38, 1.93), (2.38, 2.38)): pt(q(d, h), .013, TO)

def bandera(D, c, w, h):
    D.rectangle((c[0] - w / 2, c[1] - h / 2, c[0] + w / 2, c[1] + h / 2), fill=(176, 24, 34)); D.rectangle((c[0] - w / 2, c[1] - h / 4, c[0] + w / 2, c[1] + h / 4), fill=(232, 178, 20))
