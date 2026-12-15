"""Leopardo 2E (Ejercito de Tierra), para tools/shipgen.py.

Sustituye la malla de la plantilla Leopard 2 de Earth 2022 y conserva su esqueleto: el casco va al hueso tank_bone_body, la
torre a tank_bone_turret (gira) y el cañon a tank_bone_gun (eleva).

Todo se da en metros: x (+ = izquierda del carro), d = distancia al eje de giro de la torre (negativo hacia el frente) y
h = altura sobre el suelo. Q(x, d, h) lo pasa a unidades: 36,5 por metro, como los demas carros del mod, con el eje de la torre
justo sobre el hueso que la hace girar. Medidas del plano del Leopard 2 (casco de 7,67 m, 3,70 m de ancho, siete ruedas en
4,945 m, eje del cañon a 2,01 m) y, para la torre en cuña, el cañon L/55 y los faldones, fotos del Leopardo 2E.
"""
import math, random
from PIL import Image, ImageDraw, ImageFont
import shipgen as sg

M, EJE, SUELO = 36.5, -10.88, 2.5           # unidades por metro, hueso de la torre y suelo
BODY, TURRET, GUN = "tank_bone_body", "tank_bone_turret", "tank_bone_gun"
def Q(x, d, h): return (x * M, EJE + d * M, SUELO + h * M)
RUEDAS = (-1.86, -1.02, -.23, .55, 1.38, 2.23, 3.08)
CANON = 2.0                                  # altura del eje del cañon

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
    extr(s, [(-3.20, 1.08), (-2.58, .52), (3.92, .52), (4.26, .86), (4.28, 1.34), (-3.02, 1.34)], -1.06, 1.06, "bajo", kinds={0: "proa_baja", 3: "popa_baja"})
    extr(s, [(-3.20, 1.08), (-3.02, 1.40), (-2.9, 1.40), (-2.9, 1.08)], -1.06, 1.06, "verde", kinds={0: "proa"})                       # plancha de los faros
    extr(s, [(-3.02, 1.40), (-1.05, 1.64), (1.28, 1.64), (1.28, 1.30), (-3.02, 1.30)], -1.71, 1.71, "verde", lado="costado", kinds={0: "glacis", 1: "techo_casco"})
    extr(s, [(1.28, 1.30), (1.28, 1.64), (4.20, 1.83), (4.24, 1.83), (4.20, 1.34)], -1.71, 1.71, "verde", lado="costado", kinds={1: "cubierta", 3: "hondo"})
    for sx in (1, -1):
        extr(s, [(-3.02, 1.40), (-3.28, 1.14), (-2.9, 1.265), (-2.9, 1.40)], sx * 1.06, sx * 1.72, "verde", kinds={0: "aleta_%d" % sx})          # aletas delanteras
        extr(s, [(-3.32, 1.16), (-3.06, 1.37), (-.72, 1.34), (-.72, .90), (-2.96, .93)], sx * 1.71, sx * 1.85, "faldon")                     # faldon blindado con su punta
        extr(s, [(-3.06, 1.37), (-1.02, 1.62), (-.72, 1.62), (-.72, 1.34)], sx * 1.70, sx * 1.80, "faldon_alto")
        extr(s, [(-.72, 1.32), (3.28, 1.32), (2.98, .89), (-.72, .89)], sx * 1.71, sx * 1.75, "faldon")
        tubo(s, (sx * 1.755, -.70, 1.338), (sx * 1.755, 4.12, 1.338), .026, "verde2", 7)                                                         # tubo a lo largo del costado, con sus bridas
        for j in range(8): d = -.52 + j * .63; caja(s, sx * 1.71, sx * 1.792, d - .03, d + .03, 1.300, 1.376, "verde")
        caja(s, sx * 1.75, sx * 1.80, -.74, -.60, .93, 1.36, "verde"); asa(s, (sx * 1.755, -.45, 1.15), (sx * 1.755, -.30, 1.15), (sx * .03, 0, 0))                # remate del faldon blindado
        for d in (-.05, 1.55):                                                                                                                # estribos plegables
            P = [(d - .30, .90), (d - .10, .74), (d + .22, .74), (d + .42, .90)]
            for a, b in zip(P, P[1:]): cinta(s, (sx * 1.77, *a), (sx * 1.77, *b), .016, "claro")
        rodaje(s, sx)
        # faros: soporte, optica grande por fuera, luz de guerra por dentro y jaula de tubo
        x = sx * .76; caja(s, x - .19, x + .19, -3.14, -3.05, 1.17, 1.34, "hondo"); caja(s, x - .19, x + .19, -3.19, -3.05, 1.15, 1.175, "verde2")
        y0, y1 = sorted((x + sx * .005, x + sx * .155)); caja(s, y0, y1, -3.205, -3.08, 1.19, 1.315, "verde2"); caja(s, y0 + .012, y1 - .012, -3.215, -3.205, 1.203, 1.302, "faro")
        tubo(s, (x - sx * .09, -3.08, 1.265), (x - sx * .09, -3.18, 1.265), .042, "verde2", 8); tubo(s, (x - sx * .09, -3.18, 1.265), (x - sx * .09, -3.19, 1.265), .032, "cristal", 8); caja(s, x - sx * .09 - .05, x - sx * .09 + .05, -3.17, -3.10, 1.175, 1.21, "verde2")
        J = [(-3.10, 1.16), (-3.265, 1.17), (-3.235, 1.375), (-3.05, 1.385)]
        for e in (-.21, .21): [cinta(s, (x + e, *a), (x + e, *b), .011, "verde2") for a, b in zip(J, J[1:])]
        for p in J[1:3]: cinta(s, (x - .21, *p), (x + .21, *p), .011, "verde2")
        H = lambda d: 1.40 + .24 * (d + 3.02) / 1.97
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
    H = lambda d: 1.40 + .24 * (d + 3.02) / 1.97
    extr(s, [(-2.02, H(-2.02) - .01), (-2.02, H(-2.02) + .025), (-1.42, H(-1.42) + .025), (-1.42, H(-1.42) - .01)], -.88, -.14, "verde", kinds={1: "tapa_conductor"})
    for x in (-.76, -.26): tubo(s, (x - .05, -1.40, H(-1.4) + .02), (x + .05, -1.40, H(-1.4) + .02), .022, "verde2", 6)
    asa(s, (-.60, -1.90, H(-1.9) + .02), (-.42, -1.90, H(-1.9) + .02), (0, 0, .035))
    for x, a in ((-.78, .15), (-.46, .15), (-.12, .13)): caja(s, x - a, x + a, -1.29, -1.11, 1.60, 1.712, "verde2"); caja(s, x - a + .02, x + a - .02, -1.305, -1.29, 1.625, 1.70, "cristal")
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

hc = lambda d: 1.64 + .19 * (d - 1.28) / 2.92          # altura de la cubierta del motor, en rampa desde la torre

def techo(s):
    """Cubierta del motor: rejillas de los ventiladores, tomas de aire, registros, tuberias, cables sujetos y el cofre de la derecha."""
    disco = lambda x, d, r0, a, b, kind, seg: tubo(s, (x, d - .065 * a, hc(d) + a), (x, d - .065 * b, hc(d) + b), r0, kind, seg)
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
    extr(s, [(2.50, 1.66), (2.50, 1.815), (4.00, 1.86), (4.20, 1.835), (4.20, 1.78)], -1.712, -1.245, "verde", lado="cofre", kinds={1: "techo_cofre", 2: "techo_cofre"})
    z = lambda d: 1.815 + .045 * (d - 2.5) / 1.5
    cinta(s, (-1.60, 2.95, z(2.95) + .03), (-1.60, 3.75, z(3.75) + .03), .016, "verde2"); [caja(s, -1.62, -1.58, d - .02, d + .02, z(d) - .01, z(d) + .03, "verde2") for d in (2.96, 3.35, 3.74)]
    for d in (2.80, 3.90): caja(s, -1.32, -1.25, d - .04, d + .04, z(d) - .02, z(d) + .006, "verde2")
    for x, d in ((1.36, 1.02), (-1.36, 1.02), (1.36, -.62), (-1.36, -.62)): tubo(s, (x, d, 1.63), (x, d, 1.655), .10, "verde2", 12)                                # tapones
    for sx in (1, -1):
        for d in (.35, 1.45): asa(s, (sx * 1.60, d, 1.645), (sx * 1.60, d + .17, 1.65), (0, 0, .035))


def trasera(s):
    """Persiana de lamas, pilotos, ventiladores, argollas, enganche y cables de remolque."""
    g = lambda h: 4.28 + .08 * (h - 1.34) / .46                                   # plano inclinado de la persiana
    N = 11; h0, h1 = 1.365, 1.765; P = (h1 - h0) / N
    for j in range(N):                                                            # cada lama: cara de arriba inclinada y canto
        a, b = h0 + j * P, h0 + j * P + P * .42; c = (0, 4.2, a); cara(s, [(-1.65, g(b) - .075, b + P * .50), (1.65, g(b) - .075, b + P * .50), (1.65, g(b), b), (-1.65, g(b), b)], "lama", (0, 4.2, a - .1), "lama%d" % j)
        cara(s, [(-1.65, g(a), a), (1.65, g(a), a), (1.65, g(b), b), (-1.65, g(b), b)], "lama", c, "lama%d" % j)
    for x, w in ((-1.68, .035), (-1.10, .013), (-.36, .013), (.36, .013), (1.10, .013), (1.68, .035)): extr(s, [(4.18, 1.345), (4.18, 1.83), (g(1.80) + .012, 1.80), (g(1.345) + .012, 1.345)], x - w, x + w, "verde")
    extr(s, [(4.18, 1.765), (4.18, 1.84), (4.30, 1.84), (g(1.80) + .016, 1.80), (g(1.765) + .016, 1.765)], -1.71, 1.71, "verde"); extr(s, [(4.18, 1.335), (4.18, 1.365), (g(1.365) + .012, 1.365), (g(1.335) + .012, 1.335)], -1.71, 1.71, "verde")
    tubo(s, (-1.20, 4.24, 1.848), (1.66, 4.24, 1.848), .014, "verde2", 5); caja(s, .02, .22, 4.16, 4.36, 1.82, 1.885, "verde2"); caja(s, .05, .13, 4.36, 4.365, 1.835, 1.87, "oscuro")         # tubo del canto y telefono exterior
    for sx in (1, -1):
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
    anillo(D, H, 1.12, .27, 1.66, .27, "oscuro", 16); anillo(D, H, 1.705, .25, 1.665, .235, "motriz", 24, ch, .3); anillo(D, H, 1.665, .235, 1.655, .10, "plato", 24, ch, 0)
    anillo(D, H, 1.655, .10, 1.70, .085, "buje", 12); disco(D, H, 1.70, .085, "buje", 12, ch)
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
def torre(s):
    n0 = len(s.faces); tubo(s, (0, 0, 1.60), (0, 0, 1.76), 1.0, "bajo", 28)                                  # corona de giro: la torre libra la cubierta del motor al girar
    # cuerpo: (d, semiancho, fondo, hombro, semiancho del techo, techo)
    E = [(-1.12, 1.16, 1.755, 2.22, .95, 2.30), (-.15, 1.24, 1.755, 2.34, 1.02, 2.49), (.62, 1.25, 1.755, 2.36, 1.02, 2.51), (1.45, 1.25, 1.90, 2.36, 1.02, 2.49), (2.50, 1.21, 1.93, 2.34, 1.04, 2.45)]
    sec = lambda e: [(-e[1], e[0], e[2]), (-e[1], e[0], e[3]), (-e[4], e[0], e[5]), (e[4], e[0], e[5]), (e[1], e[0], e[3]), (e[1], e[0], e[2])]
    KI = ("torre_d", "hombro", "techo", "hombro", "torre_i", "bajo")
    for a, b in zip(E, E[1:]):
        A, B = sec(a), sec(b); c = (0, (a[0] + b[0]) / 2, 2.1)
        for i in range(6): j = (i + 1) % 6; cara(s, [A[i], A[j], B[j], B[i]], KI[i], c, chart="t_" + KI[i] if i in (0, 2, 4) else None)
    cara(s, sec(E[0]), "oscuro", (0, 0, 2)); cara(s, sec(E[-1]), "verde", (0, 0, 2))
    # blindaje en cuña, a los dos lados del cañon
    for sx in (1, -1):
        p = lambda x, d, h: (sx * x, d, h); c = p(.75, -.7, 2.0); k = "i" if sx > 0 else "d"
        F1, F2, T1, T2, B1, B2, M2 = p(.33, -2.30, 1.96), p(1.00, -1.95, 1.96), p(.33, -1.12, 2.34), p(1.20, -1.02, 2.32), p(.33, -1.45, 1.755), p(1.22, -1.15, 1.755), p(1.35, -.95, 1.98)
        RT, RM, RB, TT = p(1.26, -.05, 2.41), p(1.38, .13, 2.00), p(1.28, 0.0, 1.755), p(.33, -.10, 2.50)
        cara(s, [F1, F2, T2, T1], "cuna_sup", c, "cuna_" + k); cara(s, [T1, T2, RT, TT], "cuna_sup", c, "cuna2_" + k); cara(s, [F1, F2, B2, B1], "cuna_inf", c)
        for P in ([F2, T2, M2], [F2, M2, B2]): cara(s, P, "cuna_lado", c, "cl_" + k)
        for P in ([T2, M2, RM, RT], [M2, B2, RB, RM]): cara(s, P, "cuna_lado", c, "cl2_" + k)
        cara(s, [F1, T1, B1], "oscuro", p(1, -1.5, 2)); cara(s, [B1, B2, RB, p(.33, 0, 1.755)], "bajo", c)
        S = [p(1.24, .34, 2.37), p(1.25, .46, 2.0), p(1.25, .34, 1.755)]; cara(s, [RT, RM, S[1], S[0]], "cuna_lado", p(1.0, 0, 2), "cl3_" + k); cara(s, [RM, RB, S[2], S[1]], "cuna_lado", p(1.0, 0, 2), "cl3_" + k)
        asa(s, p(1.07, -1.75, 1.965), p(1.28, -1.15, 1.975), (sx * .045, -.016, .01), .012); asa(s, p(1.355, -.75, 1.985), p(1.372, -.14, 1.995), (sx * .040, 0, .01), .012)         # pasamanos
        # lanzafumigenos: seis arriba y dos abajo, inclinados hacia delante, con la boca reforzada
        caja(s, sx * 1.24, sx * 1.40, .92, 2.04, 2.055, 2.085, "verde2"); caja(s, sx * 1.22, sx * 1.30, 1.36, 1.92, 1.93, 2.055, "verde2")
        for a, b in [(p(1.28, .99 + .19 * j + .08, 2.10), p(1.41, .99 + .19 * j - .09, 2.30)) for j in range(6)] + [(p(1.32, d + .07, 1.88), p(1.42, d - .06, 2.03)) for d in (1.52, 1.75)]:
            m = tuple(v + .80 * (w - v) for v, w in zip(a, b)); tubo(s, a, m, .048, "lanza", 7); tubo(s, m, b, .058, "lanza_boca", 7)
        for h0, h1, g in ((2.43, 2.49, .062), (2.49, 2.58, .040), (2.58, 2.67, .024)): tubo(s, p(1.04, 2.30, h0), p(1.04, 2.30, h1), g, "verde2" if g > .03 else "oscuro", 7)      # antena, con su base escalonada
        s.cylinder(Q(*p(1.04, 2.30, 2.66)), Q(*p(1.04, 2.40, 3.80)), .009 * M, "antena", seg=3)
        for a in ((.80, -.80, 2.36), (.98, .55, 2.48)): argolla(s, p(*a))                                                             # argollas de izado
    extr(s, [(-1.05, 1.76), (-1.70, 1.79), (-1.80, 1.96), (-1.62, 2.19), (-1.05, 2.37)], -.325, .325, "placa")                           # mantelete, entre las cuñas
    # cofres traseros: cajon con dos tapas arriba y, detras, trece columnas de casillas con aspas en dos modulos (cinco y ocho)
    F0, F1 = 2.50, 3.22; extr(s, [(F0, 1.93), (F0, 2.45), (F1, 2.385), (F1, 1.94)], -1.20, 1.20, "verde", kinds={1: "techo_cesta", 2: "hondo"})
    M0, M1 = 1.965, 2.355; MM = (M0 + M1) / 2; G = F1 + .012; ejes = []
    for x0, x1, m in ((1.18, .300, 5), (.250, -1.18, 8)):
        g = (x1 - x0) / m
        for j in range(m + 1): x = x0 + g * j; caja(s, x - .011, x + .011, F1 - .01, F1 + .055, M0 - .02, M1 + .02, "verde")
        for h in (M0 - .01, MM, M1 + .01): caja(s, x0, x1, F1 - .01, F1 + .045, h - .010, h + .010, "verde")
        for j in range(m):
            a, b = x0 + g * j, x0 + g * (j + 1)
            for z0, z1 in ((M0, MM), (MM, M1)):
                for u0, u1 in ((a, b), (b, a)): cara(s, [(u0 - .011, G, z0), (u0 + .011, G, z0), (u1 + .011, G, z1), (u1 - .011, G, z1)], "aspa", (0, 2.5, 2.2)); G += .0012
    H = lambda d: 2.45 - .065 * (d - F0) / (F1 - F0)
    for a, b in ((1.12, .30), (.22, -.93), (-.98, -1.17)):                                                                              # tapas: bisagras delante, cierres detras y asa
        for x in ((a - .14, b + .14) if a - b > .3 else ((a + b) / 2,)):
            for d in (2.55, 3.12): caja(s, x - .045, x + .045, d - .022, d + .022, H(d) - .01, H(d) + .028, "verde2")
        x = (a + b) / 2; asa(s, (x - min(.10, (a - b) / 3), 3.02, H(3.02)), (x + min(.10, (a - b) / 3), 3.02, H(3.02)), (0, 0, .045))
    for sx in (1, -1):
        for d0, d1 in ((2.09, 2.29), (2.68, 2.88), (2.95, 3.15)):                                                                            # costados: bastidores con malla
            x = sx * (1.232 if d0 < 2.4 else 1.20); a0, a1 = 1.985, 2.33 if d0 < 2.4 else 2.36 if d0 < 2.8 else 2.34; cara(s, [(x + sx * .006, d0, a0), (x + sx * .006, d1, a0), (x + sx * .006, d1, a1), (x + sx * .006, d0, a1)], "malla", (0, d0, 2.2), "malla_%d_%d" % (sx, int(d0 * 100)))
            for p in ((d0 - .022, d0 + .008, a0 - .02, a1 + .02), (d1 - .008, d1 + .022, a0 - .02, a1 + .02), (d0, d1, a0 - .022, a0 + .006), (d0, d1, a1 - .006, a1 + .022)): caja(s, x - sx * .01, x + sx * .042, *p, "verde2")
        for h in (2.03, 2.33): tubo(s, (sx * 1.205, 2.40, h), (sx * 1.205, 2.46, h), .022, "verde2", 6)                                                  # bisagras
        cinta(s, (sx * 1.215, 2.62, 2.0), (sx * 1.215, 2.62, 2.37), .014, "verde2")
    caja(s, .476, .828, F1 + .055, F1 + .070, 1.965, 2.155, "placa_bandera"); caja(s, .24, .31, F1 + .04, F1 + .11, 2.29, 2.36, "oscuro")                       # placa con la bandera y luz de convoy
    # blindaje añadido del techo, con los cantos en rampa
    B = [(-.66, -.46, 2.41), (.62, -.62, 2.38), (1.0, -.05, 2.46), (1.0, 1.15, 2.47), (.72, 1.44, 2.47), (-.82, 1.44, 2.47), (-1.02, 1.1, 2.47), (-1.02, .0, 2.46)]
    T = [(x, d, 2.585) for x, d in ((-.52, -.06), (.50, -.12), (.85, .10), (.86, 1.08), (.64, 1.34), (-.74, 1.34), (-.88, 1.02), (-.88, .12))]
    for i in range(8): j = (i + 1) % 8; cara(s, [B[i], B[j], T[j]], "placa", (0, .5, 2.2), "pl_%d" % i); cara(s, [B[i], T[j], T[i]], "placa", (0, .5, 2.2), "pl_%d" % i)
    cara(s, T, "techo_placa", (0, .5, 2.2))
    # visor del tirador (EMES 15): caja con tapa volada, ventana hundida y portezuelas abiertas
    caja(s, -.84, -.30, -.96, -.50, 2.30, 2.68, "verde"); caja(s, -.86, -.28, -1.02, -.48, 2.68, 2.71, "verde2"); caja(s, -.78, -.36, -.975, -.955, 2.40, 2.65, "oscuro"); caja(s, -.75, -.55, -.985, -.97, 2.43, 2.62, "cristal"); caja(s, -.52, -.39, -.985, -.97, 2.47, 2.60, "cristal")
    for x in (-.87, -.28): caja(s, x - .014, x + .014, -1.20, -.96, 2.38, 2.66, "verde2"); caja(s, x - .022, x + .022, -1.00, -.96, 2.42, 2.46, "oscuro")
    # visor auxiliar, bajo su capota curva
    A = [(-.08 + .125 * math.cos(math.pi * k / 6), 2.36 + .15 * math.sin(math.pi * k / 6)) for k in range(7)]
    for (x0, h0), (x1, h1) in zip(A, A[1:]): cara(s, [(x0, -.90, h0), (x1, -.90, h1), (x1, -.52, h1), (x0, -.52, h0)], "verde2", (-.08, -.7, 2.36), "capota")
    cara(s, [(x, -.52, h) for x, h in A], "verde2", (-.08, -.7, 2.36)); cara(s, [(x, -.88, h) for x, h in A], "oscuro", (-.08, -.7, 2.36)); caja(s, -.14, -.02, -.94, -.86, 2.33, 2.42, "verde2")
    # cupula del jefe: anillo, bloque de visores con su visera y tapa con bisagra
    cx, cd = -.46, .40; tubo(s, (cx, cd, 2.57), (cx, cd, 2.62), .43, "verde", 18); tubo(s, (cx, cd, 2.62), (cx, cd, 2.71), .36, "cupula", 18); tubo(s, (cx, cd, 2.71), (cx, cd, 2.735), .395, "verde2", 18); tubo(s, (cx, cd + .02, 2.735), (cx, cd + .02, 2.76), .29, "escotilla", 16)
    caja(s, cx - .31, cx + .31, cd - .50, cd - .30, 2.57, 2.71, "verde"); caja(s, cx - .34, cx + .34, cd - .55, cd - .26, 2.71, 2.735, "verde2"); caja(s, cx - .26, cx + .26, cd - .515, cd - .50, 2.60, 2.69, "cristal")
    caja(s, cx - .09, cx + .09, cd + .28, cd + .44, 2.70, 2.775, "verde2"); asa(s, (cx - .08, cd - .12, 2.76), (cx + .08, cd - .12, 2.76), (0, 0, .045))
    # escotilla del cargador: aro para la ametralladora, tapa, visor
    lx, ld = .46, .44; tubo(s, (lx, ld, 2.57), (lx, ld, 2.625), .43, "verde", 18); tubo(s, (lx, ld, 2.625), (lx, ld, 2.65), .395, "verde2", 18); tubo(s, (lx, ld, 2.65), (lx, ld, 2.675), .31, "escotilla", 16)
    caja(s, lx - .10, lx + .10, ld + .29, ld + .45, 2.62, 2.695, "verde2"); asa(s, (lx - .08, ld - .12, 2.675), (lx + .08, ld - .12, 2.675), (0, 0, .045))
    caja(s, .40, .78, -.40, -.16, 2.42, 2.63, "verde"); caja(s, .37, .81, -.43, -.14, 2.63, 2.65, "verde2"); caja(s, .45, .73, -.415, -.40, 2.52, 2.61, "cristal")
    # ametralladora MG3: afuste, cajon de mecanismos, culata, camisa del cañon, boca, alza y caja de municion
    mx_, mh = .84, 2.90; tubo(s, (mx_, .50, 2.62), (mx_, .50, 2.84), .026, "oscuro", 6); caja(s, mx_ - .035, mx_ + .035, .40, .62, 2.82, 2.855, "oscuro")
    caja(s, mx_ - .032, mx_ + .032, .28, .72, mh - .045, mh + .045, "arma"); caja(s, mx_ - .022, mx_ + .022, .72, .80, mh - .03, mh + .02, "arma"); caja(s, mx_ - .02, mx_ + .02, .80, .98, mh - .075, mh + .025, "arma"); caja(s, mx_ - .014, mx_ + .014, .62, .67, mh - .14, mh - .04, "arma")
    tubo(s, (mx_, .28, mh), (mx_, -.14, mh), .026, "arma", 6); tubo(s, (mx_, -.14, mh), (mx_, -.26, mh), .017, "arma", 6); caja(s, mx_ - .008, mx_ + .008, -.12, -.10, mh + .02, mh + .065, "arma"); caja(s, mx_ - .008, mx_ + .008, .34, .38, mh + .04, mh + .08, "arma"); caja(s, mx_ + .04, mx_ + .18, .38, .58, 2.76, 2.90, "verde2")
    # periscopio panoramico del jefe: tambor, cabeza con ventana y, por detras, el arco con su tejadillo
    px, pd = -.10, 1.06; tubo(s, (px, pd, 2.57), (px, pd, 2.66), .22, "verde", 14); tubo(s, (px, pd, 2.66), (px, pd, 2.71), .185, "verde2", 14)
    s.poly_prism([Q(px + x, pd + d, 0)[:2] for x, d in ((-.11, -.16), (.11, -.16), (.16, -.08), (.16, .10), (.10, .15), (-.10, .15), (-.16, .10), (-.16, -.08))], SUELO + 2.71 * M, SUELO + 2.97 * M, "verde", shrink=.10)
    caja(s, px - .095, px + .095, pd - .172, pd - .14, 2.74, 2.93, "oscuro"); caja(s, px - .07, px + .07, pd - .18, pd - .17, 2.76, 2.91, "cristal"); caja(s, px - .08, px + .08, pd + .14, pd + .165, 2.72, 2.93, "verde2")
    for e in (-1, 1): caja(s, px + e * .20 - .022, px + e * .20 + .022, pd + .10, pd + .19, 2.57, 3.03, "verde2"); caja(s, px + e * .20 - .022, px + e * .20 + .022, pd - .06, pd + .10, 2.985, 3.03, "verde2")
    s.poly_prism([Q(px + x, pd + d, 0)[:2] for x, d in ((-.19, -.18), (.19, -.18), (.25, -.11), (.25, .15), (.19, .21), (-.19, .21), (-.25, .15), (-.25, -.11))], SUELO + 3.03 * M, SUELO + 3.065 * M, "tejadillo")
    # detras de las escotillas: equipo de refrigeracion a la izquierda, arcon bajo a la derecha, y barandilla de lado a lado
    caja(s, .30, 1.0, 1.50, 2.02, 2.43, 2.66, "equipo"); caja(s, .16, .30, 1.60, 1.96, 2.43, 2.60, "verde"); caja(s, .50, .74, 2.02, 2.10, 2.45, 2.54, "verde2"); caja(s, .62, 1.0, 1.50, 1.74, 2.66, 2.70, "verde2")
    caja(s, -.98, -.24, 1.52, 2.02, 2.43, 2.56, "equipo"); caja(s, -.62, -.36, 1.46, 1.60, 2.47, 2.65, "verde2"); caja(s, -.92, -.68, 2.02, 2.10, 2.45, 2.53, "verde2")
    cinta(s, (-1.0, 2.16, 2.535), (1.0, 2.16, 2.535), .012, "verde2"); [caja(s, x - .01, x + .01, 2.15, 2.17, 2.44, 2.54, "verde2") for x in (-.99, -.33, .33, .99)]
    tubo(s, (.02, 1.84, 2.45), (.02, 1.84, 2.60), .03, "verde2", 6); tubo(s, (.02, 1.84, 2.60), (.02, 1.84, 2.66), .016, "oscuro", 5)
    tag(s, n0, TURRET)

def canon(s):
    """Cañon L/55: collarin, manguito termico con abrazaderas, evacuador de humos abultado por arriba y boca con su colimador."""
    n0 = len(s.faces)
    P = ((-1.68, .190, 2.0), (-1.96, .186, 2.0), (-1.99, .172, 2.0), (-2.22, .166, 2.0), (-2.24, .155, 2.0), (-2.50, .148, 2.0), (-2.53, .165, 2.005), (-2.58, .165, 2.005), (-2.68, .212, 2.035), (-3.00, .212, 2.035), (-3.12, .160, 2.01), (-3.15, .142, 2.0), (-3.25, .142, 2.0), (-3.27, .112, 2.0),
         (-4.30, .106, 2.0), (-4.315, .117, 2.0), (-4.39, .117, 2.0), (-4.405, .106, 2.0), (-5.28, .100, 2.0), (-5.295, .111, 2.0), (-5.37, .111, 2.0), (-5.385, .099, 2.0), (-6.16, .094, 2.0), (-6.175, .110, 2.0), (-6.33, .110, 2.0), (-6.345, .088, 2.0), (-6.52, .088, 2.0), (-6.55, .080, 2.0))      # (d, radio, altura del eje)
    for (d0, r0, h0), (d1, r1, h1) in zip(P, P[1:]): cono(s, d0, d1, r0, r1, "canon", 18, h0, h1)
    C = lambda r: [(r * math.sin(a), -6.55, CANON + r * math.cos(a)) for a in (2 * math.pi * k / 18 for k in range(18))]; A, B = C(.080), C(.060)
    for k in range(18): cara(s, [A[k], A[(k + 1) % 18], B[(k + 1) % 18], B[k]], "canon", (0, -6, CANON))
    cara(s, B, "boca", (0, -6, CANON))                                                                                                # anima de 120 mm
    caja(s, -.135, -.045, -6.36, -6.20, 2.035, 2.125, "verde2"); caja(s, -.12, -.06, -6.20, -6.195, 2.05, 2.11, "cristal")                        # colimador de la boca
    for d, g in ((-3.20, .142), (-2.555, .165), (-4.35, .117), (-5.33, .111)): caja(s, -.025, .025, d - .03, d + .03, CANON + g - .015, CANON + g + .022, "verde2")      # cierres de las abrazaderas
    tag(s, n0, GUN)


def build():
    s = sg.Ship(); casco(s); torre(s); canon(s); return s

# ----------------------------------------------------------------------------- pintura
VERDE = (84, 93, 70)                          # verde del Ejercito de Tierra
tono = lambda k: tuple(int(v * k) for v in VERDE)
COLOURS = {k: VERDE for k in ("verde", "proa", "glacis", "techo_casco", "cubierta", "costado", "faldon", "faldon_alto", "aleta_1", "aleta_-1", "persiana", "torre_d", "torre_i", "hombro", "techo", "cuna_sup", "cuna_lado", "cuna_inf", "techo_cesta", "placa", "techo_placa", "cupula", "canon")}
COLOURS.update({"verde2": tono(.90), "proa_baja": tono(.92), "popa_baja": tono(.88), "bajo": tono(.66), "llanta": (128, 132, 112), "motriz": tono(.98), "buje": tono(1.0), "goma": (34, 34, 33), "cadena": (62, 48, 39), "cadena_int": (42, 37, 34), "zapata": (43, 43, 43), "conector": (104, 74, 54), "guia": (82, 74, 68), "brazo": tono(.5), "cuenco": tono(.84), "disco": tono(.90), "plato": tono(.74), 
                "oscuro": (40, 42, 39), "arma": (34, 35, 35), "cristal": (46, 66, 66), "faro": (214, 212, 196), "naranja": (206, 112, 32), "tubo": tono(.78), "claro": (136, 138, 122), "lanza": tono(.72), "antena": (40, 41, 38), "boca": (18, 18, 18),
                "ventilador": (36, 38, 35), "pilotos_1": tono(.8), "pilotos_-1": tono(.8), "hondo": (30, 32, 29), "lama": tono(1.04), "piloto": (112, 44, 34), "rojo": (188, 38, 32), "cable": (150, 151, 138), "tapa_1": tono(.94), "tapa_-1": tono(.94), "enganche": tono(.78), "malla": (27, 28, 27), "placa_bandera": VERDE, "aspa": tono(1.12), "lanza_boca": (128, 131, 120), "equipo": tono(.97), "equipo_top": tono(.97), "escotilla": tono(.95), "tejadillo": tono(1.0), "reja": (38, 40, 36), "malla_fina": (40, 42, 38), "tapa_toma": tono(.98), "registro": tono(.95), "registro_top": tono(1.0), "cofre": VERDE, "techo_cofre": VERDE, "tapa_conductor": tono(1.0)})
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
            if k in ("glacis", "techo_casco", "cubierta", "proa", "aleta_1", "aleta_-1", "cuna_sup", "cuna_lado", "cuna_inf", "faldon", "faldon_alto", "placa") and not str(c["key"]).startswith("pl_"): D.line(P + P[:1], fill=tono(.72), width=lw)          # cantos
            if k in ("cuna_inf", "placa") and not str(c["key"]).startswith("pl_"):                                # tornilleria a lo largo de los cantos
                G_ = [sum(w[i] for w in W) / len(W) for i in range(3)]
                for a, b in zip(W, W[1:] + W[:1]):
                    L_ = math.dist(a, b); m = int(L_ / .24)
                    if L_ > .45: [punto([(a[i] + (b[i] - a[i]) * (e + .5) / m) * .86 + G_[i] * .14 for i in range(3)], .015) for e in range(m)]
            if k == "glacis":
                H = lambda d: 1.40 + .24 * (d + 3.02) / 1.97
                for x in (-1.06, 1.06): linea((x, -3.0, H(-3.0)), (x, -1.75, H(-1.75)), JU, 1.4); linea((x, -1.75, H(-1.75)), (x * 1.35, -1.08, H(-1.08)), JU, 1.4)
                linea((-1.71, -1.40, H(-1.4)), (1.71, -1.40, H(-1.4))); linea((0.2, -2.95, H(-2.95)), (.2, -1.4, H(-1.4)))
                for sx in (1, -1):                                        # registros atornillados sobre los guardabarros
                    L = [(sx * 1.16, -2.18), (sx * 1.44, -2.18), (sx * 1.44, -1.48), (sx * 1.24, -1.48)]; poli([(x, d, H(d)) for x, d in L], tono(1.04), JU); [punto((x, d, H(d)), .012) for a, b in zip(L, L[1:] + L[:1]) for e in (.15, .5, .85) for x, d in [((a[0] + (b[0] - a[0]) * e) * .94 + sx * 1.32 * .06, (a[1] + (b[1] - a[1]) * e) * .94 - 1.83 * .06)]]
                L = [(.42, -1.95), (.92, -1.95), (.92, -1.50), (.42, -1.50)]; poli([(x, d, H(d)) for x, d in L], tono(1.03), JU); [punto((x, d, H(d)), .012) for x in (.46, .67, .88) for d in (-1.91, -1.72, -1.54)]
                for d in (-2.8, -2.45, -2.1, -1.75):
                    [(punto((x, d, H(d)), .019), punto((x - .004, d - .005, H(d)), .010, LU)) for x in (-.95, -.6, -.15, .33, .67, 1.0) if not (-2.05 < d < -1.4 and (-.9 < x < -.1 or .4 < x < .95))]
                for x in (-.9, -.45, 0, .45, .9): punto((x, -2.98, H(-2.98)), .013)
            elif k == "techo_casco":
                circ((0, 0, 1.64), 1.06, tono(.82), JU); circ((0, 0, 1.64), 1.0, tono(.7), JU)
                for sx in (1, -1):                                        # registros del techo de la barcaza, con su tornilleria
                    for d in (-.75, .12, .75): linea((sx * 1.10, d, 1.64), (sx * 1.7, d, 1.64), TO)
                    for d0, d1, x0 in ((-1.0, -.82, .95), (-.42, .05, 1.16), (.20, .68, 1.16)):
                        L = [(sx * x0, d0), (sx * 1.56, d0), (sx * 1.56, d1), (sx * x0, d1)]; poli([(x, d, 1.64) for x, d in L], tono(1.04), JU); [punto((sx * x, d, 1.64), .012) for x in (x0 + .04, (x0 + 1.56) / 2, 1.52) for d in (d0 + .04, d1 - .04)]
                linea((-1.7, 1.2, 1.64), (1.7, 1.2, 1.64), TO)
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
                x = md[0]; linea((x, 3.02, 1.60), (x, 3.02, 1.86), JU, 1.2); poli([(x, a, h) for a, h in ((2.62, 1.715), (2.90, 1.715), (2.90, 1.775), (2.62, 1.775))], tono(.74), JU); [punto((x, a, h), .016, NE) for a, h in ((2.55, 1.79), (2.98, 1.80), (3.95, 1.83))]
            elif k == "tapa_conductor": D.line(P + P[:1], fill=JU, width=int(lw * 1.3)); [punto((x, d, 1.40 + .24 * (d + 3.02) / 1.97 + .025), .014) for x in (-.83, -.19) for d in (-1.96, -1.72, -1.48)]
            elif k == "proa_baja": [punto((x, -3.14 + .0, 1.026), .016) for x in (-.9, -.6, -.3, 0, .3, .6, .9)]; linea((-1.0, -2.95, .854), (-.92, -2.62, .556), TO); linea((1.0, -2.95, .854), (.92, -2.62, .556), TO)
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
                poli([(x, -3.1, h) for x, h in ((-.16, 1.34), (.16, 1.34), (.02, 1.15), (-.16, 1.15))], tono(1.05), JU)
                for x in (-.45, -.28, .28, .45): punto((x, -3.1, 1.32), .016); punto((x, -3.1, 1.15), .016)
                for x in (-.52, .52): linea((x, -3.2, 1.1), (x, -3.03, 1.39), TO)
            elif k == "aleta_-1":                                        # clase de puente, en amarillo
                a = q(-1.48, -3.15, 1.27); D.ellipse((a[0] - .13 * u, a[1] - .085 * u, a[0] + .13 * u, a[1] + .085 * u), fill=(214, 168, 36)); D.text(a, "70", fill=(30, 30, 26), font=font(.12), anchor="mm")
            elif k in ("faldon", "faldon_alto", "costado") and abs(n[0]) > .9:
                x = md[0]; blind = mx[1] < -.6
                if k == "faldon_alto" or (k == "faldon" and blind):
                    for d in (-2.62, -1.98, -1.35):
                        if k == "faldon" or d > -2.5: linea((x, d, mn[2]), (x, d, 1.36 if k == "faldon" else min(1.62, 1.37 + .25 * (d + 3.06) / 2.04)), JU, 1.6)
                        for e in (-.06, .06): punto((x, d + e, 1.29 if k == "faldon" else 1.385), .02, NE)
                elif k == "faldon":
                    for d in (.10, .95, 1.80, 2.60): linea((x, d, .89), (x, d, 1.32), JU, 1.5)
                    for j in range(26): punto((x, -.62 + j * .15, 1.275), .012)
                    for j in range(9): punto((x, -.5 + j * .4, .925), .012)
                elif mx[1] < 1.4:                                        # costado de la barcaza, tramo delantero
                    for d in (-.7, .62): linea((x, d, 1.36), (x, d, 1.64), JU, 1.2)
                    for d in (-.6, -.1, .52, .72, 1.2): punto((x, d, 1.61), .012)
                else:                                                     # tramo del motor: rejilla, portezuela con asa y, en la izquierda, dos registros
                    z = lambda d: hc(d) - .035
                    linea((x, 1.40, 1.36), (x, 1.40, hc(1.4)), JU, 1.2); linea((x, 2.48, 1.36), (x, 2.48, hc(2.48)), JU, 1.5)
                    poli([(x, a, h) for a, h in ((1.52, 1.385), (1.84, 1.385), (1.84, 1.625), (1.52, 1.625))], OS, JU)
                    for j in range(1, 8): linea((x, 1.52 + .04 * j, 1.395), (x, 1.52 + .04 * j, 1.615), tono(.98), 1.3)
                    poli([(x, a, h) for a, h in ((2.00, 1.395), (2.38, 1.395), (2.38, 1.65), (2.00, 1.65))], tono(1.03), JU); linea((x, 2.12, 1.565), (x, 2.26, 1.565), NE, 1.8); linea((x, 2.12, 1.565), (x, 2.12, 1.53), NE, 1.4); linea((x, 2.26, 1.565), (x, 2.26, 1.53), NE, 1.4); [punto((x, a, h), .013) for a in (2.03, 2.35) for h in (1.42, 1.625)]
                    if n[0] > 0:
                        for a, b in ((2.60, 3.18), (3.32, 3.92)): poli([(x, u_, h) for u_, h in ((a, 1.415), (b, 1.415), (b, 1.655), (a, 1.655))], tono(1.03), JU); linea((x, (a + b) / 2 - .07, 1.56), (x, (a + b) / 2 + .07, 1.56), NE, 1.8); [punto((x, e, 1.62), .013) for e in (a + .05, b - .05)]
                    else: poli([(x, a, h) for a, h in ((3.10, 1.40), (4.0, 1.40), (4.0, 1.56), (3.10, 1.56))], tono(1.05), TO)
                    for a in (1.46, 1.92, 2.54, 3.25, 4.02): punto((x, a, 1.395), .014); punto((x, a, z(a)), .014)
            elif k == "cadena" and len(W) == 4: linea([(a + b) / 2 for a, b in zip(W[0], W[3])], [(a + b) / 2 for a, b in zip(W[1], W[2])], (44, 35, 29), 1.5)
            elif k == "zapata" and abs(mx[0] - mn[0]) > .15 and len(W) == 4:      # goma gastada
                for j in range(3): a = [sum(w) / 4 for w in zip(*W)]; punto((a[0] + rnd.uniform(-.08, .08), a[1] + rnd.uniform(-.03, .03), a[2] + rnd.uniform(-.03, .03)), rnd.uniform(.008, .016), (62, 61, 59))
            elif k == "conector" and abs(n[0]) > .9: circ(md, .020, (52, 40, 33)); circ(md, .011, (124, 92, 68))
            elif k == "techo_cesta":                                     # tapas de los cofres
                for a, b in ((1.12, .30), (.22, -.93), (-.98, -1.17)): poli([(x, d, 2.45 - .065 * (d - 2.5) / .72) for x, d in ((a, 2.55), (b, 2.55), (b, 3.16), (a, 3.16))], tono(1.03), JU); [punto((x, d, 2.42), .012) for x in (a - .04, b + .04) for d in (2.62, 2.85, 3.08)]
            elif k == "escotilla" and n[2] > .9:
                circ(md, .25, None, JU); circ(md, .07, None, TO); [punto((md[0] + .21 * math.cos(math.pi * j / 4), md[1] + .21 * math.sin(math.pi * j / 4), md[2]), .012) for j in range(8)]
            elif k == "equipo_top":
                D.line(P + P[:1], fill=JU, width=lw)
                if md[0] > 0: poli([(x, d, md[2]) for x, d in ((.36, 1.56), (.58, 1.56), (.58, 1.96), (.36, 1.96))], OS, JU); [linea((.37, 1.60 + .045 * j, md[2]), (.57, 1.60 + .045 * j, md[2]), tono(.95), 1.2) for j in range(8)]
                else: [linea((x, 1.54, md[2]), (x, 2.0, md[2]), TO) for x in (-.73, -.49)]; [punto((x, d, md[2])) for x in (-.93, -.29) for d in (1.57, 1.97)]
            elif k == "tejadillo_top": D.line(P + P[:1], fill=TO, width=lw); [punto((md[0] + a, md[1] + b, md[2])) for a in (-.17, .17) for b in (-.1, .1)]
            elif k == "techo": linea((-1.0, 1.47, 2.49), (1.0, 1.47, 2.49)); linea((-1.0, 2.13, 2.46), (1.0, 2.13, 2.46)); linea((.1, 2.13, 2.46), (.1, 2.5, 2.45), TO); [punto((x, d, 2.46), .013) for x in (-.9, -.45, 0, .45, .9) for d in (2.2, 2.42)]
            elif k == "techo_placa":
                for x, d_ in ((-.46, .40), (.46, .44)): circ((x, d_, 2.58), .46, None, TO)
                for x, d_ in ((0, -.05), (0, .2), (0, .6), (.78, 1.0), (-.80, 1.0), (.4, 1.25), (-.5, 1.25), (.3, 1.0), (-.5, 1.0)): punto((x, d_, 2.58), .02)
            elif k == "cupula" and abs(n[2]) < .5: D.rectangle((min(p[0] for p in P) + .02 * u, min(p[1] for p in P) + .035 * u, max(p[0] for p in P) - .02 * u, min(p[1] for p in P) + .10 * u), fill=(46, 66, 66))
    # --- cuñas: placas atornilladas, junta, trampillas y marcas, por cada banda
    ch = {c["key"]: c for c in charts if isinstance(c["key"], str)}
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
        for j in range(5):
            a = 2 * math.pi * j / 5; D.polygon([q(a - .34, .155), q(a - .36, .215), q(a, .226), q(a + .36, .215), q(a + .34, .155), q(a, .148)], fill=NE)
        for j in range(10): a = math.pi * (j + .5) / 5; D.line([q(a, .09), q(a, .15)], fill=tono(1.05), width=int(lw * 2)); p = q(a + .31, .118); g = .014 * u; D.ellipse((p[0] - g, p[1] - g, p[0] + g, p[1] + g), fill=tono(.45))
        for j in range(12): p = q(2 * math.pi * (j + .5) / 12, .288); g = .019 * u; D.ellipse((p[0] - g, p[1] - g, p[0] + g, p[1] + g), fill=tono(.48)); g = .012 * u; D.ellipse((p[0] - g, p[1] - g, p[0] + g, p[1] + g), fill=tono(1.16))
        o = q(0, 0); g = .02 * u; D.ellipse((o[0] - g, o[1] - g, o[0] + g, o[1] + g), fill=(170, 150, 70))
        c = ch["cuna_" + lado]; z = lambda d, x: 1.96 + .38 * (d + 2.30 - .52 * (x - .33)) / 1.18; q = lambda x, d: to_px(c, Q(sx * x, d, z(d, x)))
        for x, d in ((.42, -2.18), (.6, -2.1), (.78, -2.0), (.95, -1.9), (.45, -1.25), (.75, -1.2), (1.05, -1.12), (.5, -1.7), (.95, -1.5)): a = q(x, d); g = .017 * u; D.ellipse((a[0] - g, a[1] - g, a[0] + g, a[1] + g), fill=TO)
        if sx < 0: L = [q(.30, -1.12), q(.84, -1.12), q(.78, -1.42), q(.50, -1.86), q(.36, -1.72)]; D.polygon(L, fill=tono(.84)); D.line(L + L[:1], fill=tono(.55), width=lw)       # canal de vision del EMES
        for j in range(6): a = q(.42 + .105 * j, -2.20 + .0546 * j); g = .018 * u; D.ellipse((a[0] - g, a[1] - g, a[0] + g, a[1] + g), fill=TO); D.ellipse((a[0] - g * .7, a[1] - g * .9, a[0] + g * .5, a[1] + g * .3), fill=LU)
        for x0, x1 in ((.48, .70), (.78, .96)):
            off = .52 * ((x0 + x1) / 2 - .33); L = [q(x0, -2.08 + off), q(x1, -2.08 + off), q(x1 - .02, -1.84 + off), q(x0 + .02, -1.84 + off)]; D.polygon(L, fill=tono(1.12)); D.line(L + L[:1], fill=JU, width=lw)
            if sx > 0 and x0 < .6: bandera(D, (sum(p[0] for p in L) / 4, sum(p[1] for p in L) / 4), .15 * u, .10 * u)
        c = ch["cl_" + lado]; q = lambda d, h: to_px(c, Q(sx * 1.25, d, h))
        for h in (2.14, 1.84): L = [q(-1.40, h), q(-1.12, h), q(-1.12, h + .06), q(-1.40, h + .06)]; D.line(L + L[:1], fill=NE, width=int(lw * 1.6)); [D.ellipse((p[0] - .012 * u, p[1] - .012 * u, p[0] + .012 * u, p[1] + .012 * u), fill=NE) for p in (q(-1.32, h + .03), q(-1.20, h + .03))]
        c = ch["cl2_" + lado]; q = lambda d, h: to_px(c, Q(sx * 1.36, d, h)); D.line([to_px(c, Q(sx * 1.20, -1.02, 2.32)), to_px(c, Q(sx * 1.35, -.95, 1.98)), to_px(c, Q(sx * 1.22, -1.15, 1.755))], fill=NE, width=int(lw * 2.6))
        for d, h in ((-.85, 2.26), (-.45, 2.30), (-.12, 2.34), (-.9, 1.82), (-.5, 1.82), (-.1, 1.82)): p = q(d, h); g = .016 * u; D.ellipse((p[0] - g, p[1] - g, p[0] + g, p[1] + g), fill=TO)
        a = q(-.42, 2.22); g = .060 * u; D.polygon([(a[0] - g, a[1] - g * 1.2), (a[0] + g, a[1] - g * 1.2), (a[0] + g, a[1] + g * .6), (a[0], a[1] + g * 1.5), (a[0] - g, a[1] + g * .6)], outline=(38, 43, 42), width=int(lw * 1.4)); D.ellipse((a[0] - g * .45, a[1] - g * .6, a[0] + g * .45, a[1] + g * .5), fill=(38, 43, 42))       # escudo
        a = q(-.42, 2.08); D.rectangle((a[0] - .155 * u, a[1] - .042 * u, a[0] + .155 * u, a[1] + .042 * u), outline=(38, 43, 42), width=int(lw * 1.3)); D.text(a, "RAC 16", fill=(38, 43, 42), font=font(.066), anchor="mm")
        c = ch["t_torre_" + lado]; D.text(to_px(c, Q(sx * 1.25, .65, 2.22)), "111", fill=(34, 39, 40), font=font(.16), anchor="mm")
        q = lambda d, h: to_px(c, Q(sx * 1.24, d, h))
        for d in (2.06, 2.31): D.line([q(d, 1.95 if d > 1 else 1.7), q(d, 2.34)], fill=JU, width=int(lw * 1.4))

def bandera(D, c, w, h):
    D.rectangle((c[0] - w / 2, c[1] - h / 2, c[0] + w / 2, c[1] + h / 2), fill=(176, 24, 34)); D.rectangle((c[0] - w / 2, c[1] - h / 4, c[0] + w / 2, c[1] + h / 4), fill=(232, 178, 20))
