"""VRC-105 Centauro (Ejercito de Tierra), para tools/shipgen.py.

Modelo nuevo, hecho de cero: sustituye la malla del Centauro de la plantilla y conserva su esqueleto y sus animaciones.
Todo se da en metros: x (+ = izquierda del vehiculo), d = distancia al primer eje (negativo hacia el frente) y h = altura sobre el suelo.

Escala: 30,71 unidades por metro. Con ella la primera y la ultima rueda (a 4,50 m) caen justo sobre los huesos que las hacen girar y el
  eje de la torre (a 3,25 m del primer eje), sobre el suyo. Las otras dos ruedas reparten su peso entre dos huesos (PESO_2 y PESO_3), para
  que su centro de giro sea tambien el suyo. CustomArt.xml amplia la unidad (Scale .1189) para que quede a la escala de los demas carros.

Medidas: seis fotos de Centauro espanoles resueltas a la vez (error medio de .5 a 2,4 cm). La escala es la separacion publicada de los ejes
  (1,60 + 1,45 + 1,45 m). Forma: casco (glacis, chaflanes, repisa, arcos, cofres), ruedas, torre con su blindaje anadido, visores,
  cupulas, lanzafumigenos, cesta y canon de 105/52.
Pintura: verde liso y marcas del Regimiento Numancia n.o 9 (emblema copiado de la foto llevada a su plano, disco 30 y matricula). La bandera de la antena la pidio el dueno del mod: no sale en ninguna foto."""
import math, random
from PIL import Image, ImageDraw
import shipgen as sg
from pizarro import bandera_pinta

M, XC, Y1, RODA = 30.71, 4.7, -69.1, .60                  # unidades por metro, hueso de la torre a lo ancho, hueso de la primera rueda y altura del centro de las ruedas
Z0 = 20.5 - RODA * M
EJES, DT = (0.0, 1.60, 3.05, 4.50), 3.253                 # ejes de las ruedas y eje de la torre
BODY, TURRET, GUN, REACH = "tank_bone_body", "tank_bone_turret", "tank_bone_gun", "tank_bone_reach"
def reparto(d, a, ya, b, yb): t = (Y1 + d * M - ya) / (yb - ya); return ((a, round(1 - t, 4)), (b, round(t, 4)))
_MF, _MM = ("tank_bone_MFwheel", -26.0), ("tank_bone_Mwheel", 25.5)
PESO_2, PESO_3 = reparto(EJES[1], *_MF, *_MM), reparto(EJES[2], *_MF, *_MM)
H_RUEDA = ("tank_bone_Fwheel", PESO_2, PESO_3, "tank_bone_MBwheel")
def Q(x, d, h): return (XC + x * M, Y1 + d * M, Z0 + h * M)
def m3(p): return ((p[0] - XC) / M, (p[1] - Y1) / M, (p[2] - Z0) / M)
HUESO = [BODY]
def cara(s, P, kind, c, chart=None):
    """Poligono plano en metros. c: punto interior, para orientar la cara hacia fuera."""
    P = [Q(*p) for p in P]; L = []
    for p in P:
        if not L or math.dist(p, L[-1]) > 1e-3: L.append(p)
    if len(L) > 2 and math.dist(L[0], L[-1]) < 1e-3: L.pop()
    if len(L) < 3: return
    n = sg.cross(sg.sub(L[1], L[0]), sg.sub(L[2], L[0]))
    if sg.dot(n, n) < 1e-9: return
    s.face(L, kind, Q(*c), chart=chart); s.faces[-1]["bone_name"] = HUESO[0]
def med(P): return tuple(sum(p[i] for p in P) / len(P) for i in range(3))
def cuad(s, A, B, C, D, kind, c, chart=None):
    """Cuatro puntos: una cara si son coplanarios y dos triangulos si no."""
    n = sg.cross(sg.sub(B, A), sg.sub(C, A)); l = math.sqrt(sg.dot(n, n))
    if l > 1e-9 and abs(sg.dot(sg.sub(D, A), n)) / l > .004: cara(s, [A, B, C], kind, c, chart); cara(s, [A, C, D], kind, c, chart)
    else: cara(s, [A, B, C, D], kind, c, chart)
def extr(s, prof, x0, x1, kind, lado=None, kinds=None, charts=None, f=None):
    """Perfil convexo (d, h) extruido a lo ancho. lado: tipo de las tapas; kinds y charts: por cara. f: cambio de coordenadas."""
    f = f or (lambda *p: p); n = len(prof); c = f((x0 + x1) / 2, sum(p[0] for p in prof) / n, sum(p[1] for p in prof) / n)
    for i in range(n):
        k = (kinds or {}).get(i, kind)
        if k: a, b = prof[i], prof[(i + 1) % n]; cara(s, [f(x0, *a), f(x1, *a), f(x1, *b), f(x0, *b)], k, c, (charts or {}).get(i))
    for x in (x0, x1): lado is not False and (lado or kind) and cara(s, [f(x, *p) for p in prof], lado or kind, c, (charts or {}).get("l%d" % (x > (x0 + x1) / 2)))
def caja(s, x0, x1, d0, d1, h0, h1, kind, f=None, **k): extr(s, [(d0, h0), (d1, h0), (d1, h1), (d0, h1)], x0, x1, kind, f=f, **k)
def prisma(s, P, e, kind, canto=None, chart=None, fondo=False):
    """Placa: poligono plano P y grueso e (vector hacia dentro)."""
    R = [sg.add(p, e) for p in P]; c = med(P + R); cara(s, P, kind, c, chart); fondo and cara(s, R, fondo if isinstance(fondo, str) else "bajo", c)
    for a, b, a1, b1 in zip(P, P[1:] + P[:1], R, R[1:] + R[:1]): cara(s, [a, b, b1, a1], canto or kind, c)
def tubo(s, a, b, r, kind, seg=8, r1=None, tapas=True, chart=None, tapa=None):
    ax = sg.norm(sg.sub(b, a)); u = sg.norm(sg.cross(ax, (0, 0, 1) if abs(ax[2]) < .9 else (1, 0, 0))); v = sg.cross(ax, u); r1 = r if r1 is None else r1; c = med([a, b])
    A, B = [[tuple(p[i] + g * (math.cos(w) * u[i] + math.sin(w) * v[i]) for i in range(3)) for w in (2 * math.pi * k / seg for k in range(seg))] for p, g in ((a, r), (b, r1))]
    for k in range(seg): cuad(s, A[k], A[(k + 1) % seg], B[(k + 1) % seg], B[k], kind, c, chart)
    if tapas: r > .004 and cara(s, A, tapa or kind, c); r1 > .004 and cara(s, B, tapa or kind, c)
def tubos(s, L, r, kind, seg=6, chart=None):
    for a, b in zip(L, L[1:]): tubo(s, a, b, r, kind, seg, None, False, chart)
def asa(s, a, b, v, g=.010, kind="verde2"): A, B = sg.add(a, v), sg.add(b, v); tubos(s, [a, A, B, b], g, kind, 5)
def interp(L, x):
    for a, b in zip(L, L[1:]):
        if x <= b[0]: return a[1] + (b[1] - a[1]) * max(0, x - a[0]) / (b[0] - a[0])
    return L[-1][1]

# ----------------------------------------------------------------------------- casco
def AL(d): return 1.490 - .012 * d                        # semiancho de la repisa que recorre el costado
def FX(d, h): return .360 * d + .156 * h + 1.256          # semiancho de la chapa lateral delantera
def FP(d, h, o=0.0): return (FX(d, h) + .927 * o, d - .334 * o, h - .145 * o)
def G(x, v, o=0.0): return (x, -1.55 + .9796 * v - .2008 * o, 1.340 + .2085 * v + .9796 * o)       # glacis: v por la pendiente, o hacia fuera
def GB(v): return .932 + .117 * min(v, 1.45)              # semiancho del glacis
def NZ(x, h, o=0.0): return (x, -1.585 + (1.359 - h) * .9 - .743 * o, h - .669 * o)                  # chapa del frontal
def PX(h): return 1.385 - (h - 1.41) * .7625              # semiancho de la pared inclinada del costado
def PW(d, h, o=0.0): return (PX(h) + .795 * o, d, h + .606 * o)
TE = 1.800                                                # techo
ARCO1 = [(-.689, .662), (-.689, .765), (-.680, .878), (-.653, .989), (-.608, 1.097), (-.535, 1.202), (-.447, 1.273), (-.345, 1.326), (-.227, 1.362), (-.060, 1.386)]
TELAS = [[(.40, 1.325), (.565, 1.220), (.674, 1.101), (.756, .983), (.797, .920), (1.041, .920), (1.111, 1.131), (1.210, 1.226), (1.35, 1.325)], [(1.94, 1.325), (2.107, 1.212), (2.233, 1.029), (2.309, .927), (2.501, .930), (2.615, 1.126), (2.754, 1.265), (2.88, 1.325)],
         [(3.27, 1.325), (3.478, 1.160), (3.595, 1.005), (3.642, .939), (3.800, .941), (3.910, 1.054), (4.041, 1.211), (4.18, 1.325)], [(4.82, 1.325), (5.040, 1.179), (5.169, 1.008), (5.234, .859), (5.257, .742), (5.383, .660), (5.569, .665), (5.770, 1.085), (6.090, 1.085), (6.120, 1.325)]]
def casco(s):
    c = (0, 2, 1)
    # barcaza: panza, costados por dentro de las ruedas y techo de los pasos de rueda
    for a, b in (((-.36, .505), (.36, .505)),): cara(s, [(a[0], -.84, .53), (b[0], -.84, .53), (.62, 5.40, .47), (-.62, 5.40, .47)], "bajo", c)
    for sx in (1, -1):
        p = lambda x, d, h, sx=sx: (sx * x, d, h); cara(s, [p(.36, -.84, .53), p(.62, 5.40, .47), p(.86, 5.40, .72), p(.86, -.70, .70)], "bajo", c); cara(s, [p(.36, -.84, .53), p(.86, -.70, .70), p(.86, -.90, .60)], "bajo", c); cara(s, [p(.86, -.90, .60), p(.86, -.70, .70), p(1.10, -.70, .66), p(1.02, -1.0, .74)], "bajo", (sx, -.8, 3))
        cara(s, [p(.86, -.70, .66), p(.86, 5.72, .66), p(.86, 5.72, 1.335), p(.86, -.70, 1.335)], "bajo", c); cara(s, [p(.86, -.70, 1.330), p(1.19, -.70, 1.330), p(1.425, -.05, 1.330), p(1.42, .10, 1.330), p(1.39, .30, 1.330), p(1.385, 6.08, 1.330), p(.86, 6.08, 1.330)], "bajo", (sx, 2, 3)); [cara(s, [p(a, b, 1.330), p(e, g, 1.330), p(e, g, j), p(a, b, i)], "bajo", (0, 1, 1.35)) for a, b, i, e, g, j in ((1.19, -.70, 1.360, 1.425, -.05, 1.392), (1.425, -.05, 1.392, 1.42, .10, 1.385), (1.42, .10, 1.385, 1.39, .30, 1.385))]; cara(s, [p(1.11, -.689, .662), p(.86, -.689, .662), p(.86, -.689, 1.33), p(1.215, -.689, 1.33)], "bajo", (sx, -1.2, 1))
        lateral(s, sx); repisa(s, sx); chaflan(s, sx); faros(s, sx); cofre_popa(s, sx); espejo(s, sx)
        for d, a, b in ((.80, .92, 1.325), (2.42, .93, 1.325), (3.72, .94, 1.325)): cara(s, [p(.86, d, a), p(KX(a) - .03, d, a), p(1.37, d, b), p(.86, d, b)], "bajo2", (sx, d + 1, 1)); cara(s, [p(.86, d + .015, a), p(KX(a) - .03, d + .015, a), p(1.37, d + .015, b), p(.86, d + .015, b)], "bajo2", (sx, d - 1, 1))
        for d in EJES: tubo(s, p(.80, d, .60), p(1.075, d, .60), .075, "bajo2", 8); tubo(s, p(1.00, d + .02, .62), p(.96, d + .02, 1.33), .070, "bajo2", 8)                          # semieje y amortiguador
    morro(s); glacis(s); techo(s); popa(s); izquierda(s); derecha(s)
def tiras(s, L, tope, P, kind, chart, c):
    """Chapa con el borde de abajo en curva (L: d, h) y el de arriba en tope(d). P(d, h) da el punto."""
    for (d0, a), (d1, b) in zip(L, L[1:]):
        if d1 - d0 < 1e-6: continue
        cara(s, [P(d0, tope(d0)), P(d1, tope(d1)), P(d1, b), P(d0, a)], kind, c, chart)
def KX(h): return 1.405 - .66 * (1.326 - h)                # semiancho de los faldones entre ruedas
def L1(d): return 1.335 + (d + 1.55) * .0403              # canto alto de la chapa lateral delantera
def lateral(s, sx):
    p = lambda x, d, h: (sx * x, d, h); F = lambda d, h: p(FX(d, h), d, h); K = lambda d, h: p(KX(h), d, h); c = (0, 2, 1); I = lambda d, h: p(KX(h) - .020, d, h); FI = lambda d, h: p(FX(d, h) - .022, d, h)
    ab = [(-1.55, 1.330), (-1.450, 1.220), (-1.359, 1.086), (-.996, .769), (-.967, .751), (-.689, .662)]; tiras(s, ab + ARCO1[1:], L1, F, "costado", "lat_%d" % sx, c); tiras(s, ab + ARCO1[1:], L1, FI, "bajo", None, (sx * 3, 0, 1))
    for (d0, a), (d1, b) in list(zip(ARCO1, ARCO1[1:])): cara(s, [F(d0, a), F(d1, b), p(FX(d1, b) - .05, d1, b), p(FX(d0, a) - .05, d0, a)], "bajo", (sx * 1.2, -1.0, 1.35))
    for (d0, a), (d1, b) in zip(ab, ab[1:]): cara(s, [F(d0, a), F(d1, b), p(FX(d1, b) - .03, d1, b), p(FX(d0, a) - .03, d0, a)], "verde2", (sx * 1.0, 0, 1.6))
    for i, L in enumerate(TELAS):
        tiras(s, L, lambda d: 1.326, K, "costado", "tela%d_%d" % (i, sx), c); tiras(s, L, lambda d: 1.326, I, "bajo", None, (sx * 3, 2, 1)); m = med([(0, *q) for q in L])
        for (d0, a), (d1, b) in zip(L, L[1:]): cara(s, [K(d0, a), K(d1, b), I(d1, b), I(d0, a)], "verde2", (sx * (KX(m[2]) - .01), m[1], 1.5))
    cara(s, [K(5.569, .665), K(5.770, 1.085), p(.514, 5.770, 1.085), p(.514, 5.569, .665)], "verde2", c); cara(s, [K(5.770, 1.085), K(6.09, 1.085), p(.514, 6.09, 1.085), p(.514, 5.770, 1.085)], "bajo", c)
def repisa(s, sx):
    p = lambda x, d, h: (sx * x, d, h); c = (0, 3, 1.35); [cara(s, [p(x, -.60, 1.325), p(x, .215, 1.325), p(x, .215, 1.42), p(x, -.60, t_)], "bajo", (0, -.2, 1.35)) for x, t_ in ((1.06, 1.42), (1.24, 1.36))];  D = [.207, 1.0, 1.32, 2.36, 3.40, 4.40, 4.772, 5.40, 6.135]
    for a, b in zip(D, D[1:]):
        cara(s, [p(AL(a), a, 1.326), p(AL(b), b, 1.326), p(AL(b), b, 1.366), p(AL(a), a, 1.366)], "canto", c, "rep_%d" % sx); cara(s, [p(1.38, a, 1.326), p(1.38, b, 1.326), p(AL(b), b, 1.326), p(AL(a), a, 1.326)], "bajo", (sx, a, 3)); cara(s, [p(AL(a), a, 1.366), p(AL(b), b, 1.366), p(1.385, b, 1.412), p(1.385, a, 1.412)], "repisa", c, "ret_%d" % sx)
    # arranque en punta, junto al chaflan
    A, B, C, E_ = p(1.455, -.06, L1(-.06)), p(AL(.207), .207, 1.366), p(AL(.207), .207, 1.326), p(1.385, .207, 1.412); cara(s, [A, B, C], "canto", c); cara(s, [A, B, E_], "repisa", c); cara(s, [A, C, p(1.38, .207, 1.326)], "bajo", (sx, 0, 3)); cara(s, [A, p(1.40, .0, 1.386), p(1.38, .207, 1.326)], "bajo", (sx, 0, 3))
    cara(s, [p(AL(6.135), 6.135, 1.326), p(AL(6.135), 6.135, 1.366), p(1.33, 6.135, 1.412), p(1.33, 6.135, 1.326)], "verde2", c)
    # luces de galibo en su alojamiento, y escalones de rejilla
    for d, k in (((.38, "naranja"), (1.12, "luz_r"), (2.57, "luz_r"), (4.98, "luz_r")) if sx > 0 else ((.42, "luz_r"), (2.56, "naranja"), (4.91, "naranja"))): x = AL(d); caja(s, sx * (x - .06), sx * (x + .022), d - .075, d + .075, 1.345, 1.425, "verde2"); caja(s, sx * (x + .010), sx * (x + .034), d - .050, d + .050, 1.362, 1.408, k)
    for a, b in ((1.80, 2.13), (2.28, 2.52), (2.70, 2.82)) if sx > 0 else ((1.60, 2.02), (2.18, 2.44)):
        cara(s, [p(1.375, a, 1.445), p(1.375, b, 1.445), p(1.475, b, 1.445), p(1.475, a, 1.445)], "escalon", c, "esc%d_%d" % (a * 10, sx)); cara(s, [p(1.475, a, 1.445), p(1.475, b, 1.445), p(1.475, b, 1.418), p(1.475, a, 1.418)], "verde2", c); cara(s, [p(1.375, a, 1.443), p(1.375, b, 1.443), p(1.475, b, 1.443), p(1.475, a, 1.443)], "bajo", (sx, a, 3)); [cara(s, [p(1.375, q, 1.36), p(1.375, q, 1.445), p(1.475, q, 1.445), p(1.475, q, 1.418)], "verde2", (sx * 1.4, w, 1.4)) for q, w in ((a, 9), (a, -9), (b, 9), (b, -9))]
    for d in (.16, 4.545):                                                                                                                                                                          # orejetas para izar, con su ojo
        for q in (-.012, .012):
            P = [(-.115, 1.405), (-.112, 1.440), (-.052, 1.588), (-.030, 1.600), (.030, 1.600), (.052, 1.588), (.112, 1.440), (.115, 1.405)]; cara(s, [p(1.418 + q, d + a, h) for a, h in P], "oreja", (sx * (1.418 - q * 9), d, 1.5), "ore%d_%d_%d" % (d, sx, q > 0))
        for (a, h), (b, g) in zip(P, P[1:]): cara(s, [p(1.406, d + a, h), p(1.430, d + a, h), p(1.430, d + b, g), p(1.406, d + b, g)], "verde2", (sx * 1.418, d, 1.45))
def chaflan(s, sx):
    p = lambda P: (sx * P[0], P[1], P[2]); c = (0, 1, 1); D = [-1.55, -1.10, -.60, -.06]; L = [(FX(d, L1(d)), d, L1(d)) for d in D[:-1]] + [(1.455, -.06, L1(-.06))]; U = [G(GB((d + 1.55) / .9796), (d + 1.55) / .9796) for d in D]
    for i in range(3): cuad(s, p(L[i]), p(L[i + 1]), p(U[i + 1]), p(U[i]), "chaflan", c, "chf_%d" % sx)
    T0 = G(GB(2.21), 2.21); B0 = (1.385, .30, 1.412); T0 = (PX(TE - .004), .655, TE); cara(s, [p(L[3]), p(B0), p(T0)], "chaflan", c, "cht_%d" % sx); cara(s, [p(L[3]), p(T0), p(U[3])], "chaflan", c, "cht_%d" % sx); cara(s, [p(L[3]), p((1.385, .207, 1.412)), p(B0)], "chaflan", c)
    # pared inclinada
    st = [.30, 1.0, 1.80, 2.60, 3.40, 4.10, 4.772]
    for a, b in zip(st, st[1:]): A = [p(PW(max(a, .655) if h > 1.5 else a, h)) for h in (1.412, TE)]; B = [p(PW(b, h)) for h in (1.412, TE)]; cara(s, [A[0], B[0], B[1], A[1]], "pared", c, "par_%d" % sx)
    # abultamiento del anillo de la torre
    w = PX(1.700); O = [(2.44, w - .055), (2.52, w + .002), (3.95, w + .002), (4.05, w - .055)]
    for (a, x0), (b, x1) in zip(O, O[1:]): cara(s, [p((x0, a, 1.700)), p((x1, b, 1.700)), p((x1, b, 1.835)), p((x0, a, 1.835))], "pared", c); cara(s, [p((x0, a, 1.835)), p((x1, b, 1.835)), p((.70, b, 1.835)), p((.70, a, 1.835))], "verde2", c)
    for a in (2.63, 3.05, 3.50): cara(s, [p((w + .004, a, 1.755)), p((w + .004, a + .30, 1.755)), p((w + .004, a + .30, 1.800)), p((w + .004, a, 1.800))], "hondo", c)
def morro(s):
    c = (0, 1, 1); X = lambda h: .868 + (1.359 - h) * .272
    cara(s, [NZ(-X(1.35), 1.350, -.038), NZ(X(1.35), 1.350, -.038), NZ(1.03, .735, -.038), NZ(.86, .60, -.038), NZ(.36, .535, -.038), NZ(-.36, .535, -.038), NZ(-.86, .60, -.038), NZ(-1.03, .735, -.038)], "bajo2", c)
    prisma(s, [NZ(-X(1.359), 1.359), NZ(X(1.359), 1.359), NZ(X(1.085) - .01, 1.085), NZ(-X(1.085) + .01, 1.085)], (0, .033, .030), "frontal", "verde2", "frontal", "verde2"); prisma(s, [NZ(-X(1.078) - .012, 1.078), NZ(X(1.078) + .012, 1.078), NZ(1.050, .745), NZ(.88, .600), NZ(.36, .540), NZ(-.36, .540), NZ(-.88, .600), NZ(-1.050, .745)], (0, .033, .030), "frontal", "verde2", "frontal2")
    cara(s, [(-.868, -1.585, 1.359), (.868, -1.585, 1.359), (.932, -1.55, 1.340), (-.932, -1.55, 1.340)], "verde2", (0, -1.5, 0))
    for sx in (1, -1):
        x = sx * .585; q = NZ(x, .735); caja(s, x - .055, x + .055, q[1] - .07, q[1] + .05, .665, .790, "verde2"); tubo(s, (x - .075, q[1] - .055, .720), (x + .075, q[1] - .055, .720), .022, "metal", 7); A = [(x + .058 * math.cos(w), q[1] - .070 - .012 * math.sin(w), .665 + .072 * math.sin(w)) for w in (2 * math.pi * k / 10 for k in range(11))]; tubos(s, A, .020, "verde2", 6)              # grillete
        tubos(s, [(sx * .905, -1.48, 1.345), (sx * .985, -1.50, 1.345), (sx * 1.005, -1.42, 1.310)], .022, "verde2", 6); caja(s, sx * .90, sx * 1.02, -1.53, -1.36, 1.245, 1.300, "verde2"); caja(s, sx * .93, sx * 1.01, -1.55, -1.47, 1.225, 1.345, "verde2")                          # cierre de la esquina
def glacis(s):
    c = (0, 1, 1); V = [0, .72, 1.45, 2.206]
    for a, b in zip(V, V[1:]): cara(s, [G(-GB(a), a), G(GB(a), a), G(GB(b), b), G(-GB(b), b)], "glacis", c, "glacis")
    cara(s, [G(-GB(9), 2.206), G(GB(9), 2.206), (PX(TE), .655, TE), (-PX(TE), .655, TE)], "techo", c)
    e = (0, .0050, -.0245); P = [(1.085, 1.33), (.25, 1.33), (-.02, 1.58), (-.02, 1.742), (1.090, 1.742)]; prisma(s, [G(x, v, .025) for x, v in P], e, "placa", "canto_p", "placa1"); P = [(1.090, 1.752), (-.02, 1.752), (-.02, 2.20), (1.060, 2.20)]; prisma(s, [G(x, v, .025) for x, v in P], e, "placa", "canto_p", "placa2")
    for x, v in ((.31, .47), (-.25, .47), (.72, 1.02), (.03, 1.02), (-.38, 1.02), (-.72, 1.02)):                                                                                                    # topes de aleta
        A = [(0, 0), (0, .085), (.025, .100), (.055, .098), (.215, .012), (.215, 0)]; B = [G(x, v + a, b) for a, b in A]; R = [sg.add(q, (.045, 0, 0)) for q in B]; m = med(B + R); cara(s, B, "verde2", m); cara(s, R, "verde2", m); [cara(s, [B[i], B[i + 1], R[i + 1], R[i]], "verde2", m) for i in range(5)]
    for x, v in ((-.60, 1.68), (.52, 1.60), (-.62, .62), (.62, .62)): a, b = G(x - .075, v), G(x + .075, v); asa(s, a, b, (0, -.008, .040), .009)
    for x, v in ((.50, 1.03), (.80, 1.00), (-.55, .82), (-.80, .82)): A = G(x, v, .0); caja(s, x - .055, x + .055, A[1] - .04, A[1] + .04, A[2] - .01, A[2] + .035, "verde2")                       # cierres
    a, b = G(-.10, .22, .03), G(.29, .22, .03); a1, b1 = G(-.03, .86, .055), G(.22, .86, .055)                                                                                                     # apoyo del canon, abatido
    for q, w in ((a, a1), (b, b1)): tubo(s, q, w, .022, "verde2", 6); caja(s, q[0] - .035, q[0] + .035, q[1] - .05, q[1] + .05, q[2] - .05, q[2] + .05, "verde2")
    tubo(s, a1, b1, .024, "verde2", 6); tubo(s, tuple((i + j) / 2 for i, j in zip(a, a1)), tuple((i + j) / 2 for i, j in zip(b, b1)), .014, "verde2", 6)
def faros(s, sx):
    p = lambda x, d, h: (sx * x, d, h); D0, D1, H0, H1 = -1.60, -1.33, 1.362, 1.622; c = p(.69, -1.45, 1.49)
    I = [(.515, 1.385), (.865, 1.385), (.865, 1.600), (.515, 1.600)]; O = [(.490, H0), (.885, H0), (.885, H1), (.490, H1)]
    for (a, b), (a1, b1), (i, j), (i1, j1) in zip(O, O[1:] + O[:1], I, I[1:] + I[:1]):
        cara(s, [p(a, D0, b), p(a1, D0, b1), p(i1, D0, j1), p(i, D0, j)], "verde2", p(.69, 0, 1.49)); m = ((i + i1) / 2, (j + j1) / 2); cara(s, [p(i, D0, j), p(i1, D0, j1), p(i1, D0 + .10, j1), p(i, D0 + .10, j)], "hondo", p(2 * m[0] - .69, D0, 2 * m[1] - 1.49))
    cara(s, [p(a, D0 + .10, b) for a, b in I], "hondo", p(.69, 0, 1.49)); cara(s, [p(.490, D0, H1), p(.885, D0, H1), p(.885, -1.42, H1), p(.490, -1.42, H1)], "verde2", c); cara(s, [p(.490, -1.42, H1), p(.885, -1.42, H1), p(.885, D1, 1.40), p(.490, D1, 1.40)], "verde2", c)
    for x in (.490, .885): cara(s, [p(x, D0, H0), p(x, D0, H1), p(x, -1.42, H1), p(x, D1, 1.40), p(x, D1, H0)], "verde2", c, "far%d_%d" % (x * 10, sx))
    tubo(s, p(.615, D0 + .10, 1.515), p(.615, D0 + .035, 1.515), .072, "verde2", 14, .076); tubo(s, p(.615, D0 + .036, 1.515), p(.615, D0 + .026, 1.515), .068, "faro", 14, .058); caja(s, sx * .765, sx * .845, D0 + .05, D0 + .10, 1.410, 1.475, "naranja"); caja(s, sx * .750, sx * .840, D0 + .05, D0 + .10, 1.510, 1.590, "cristal")
    # faro auxiliar en su soporte
    x = 1.215; a = (.40, -.42); tubo(s, p(x, -.40, 1.655), p(x, -.47, 1.655), .045, "verde2", 12, .076); tubo(s, p(x, -.47, 1.655), p(x, -.520, 1.655), .078, "verde2", 14); tubo(s, p(x, -.520, 1.655), p(x, -.527, 1.655), .068, "faro", 14, .058)
    for q in (-.095, .095): P = [(-.560, 1.735), (-.485, 1.735), (-.485, 1.60), (-.395, 1.480 - q * .45), (-.420, 1.440 - q * .45), (-.545, 1.555)]; extr(s, P, sx * (x + q - .006), sx * (x + q + .006), "verde2")
    caja(s, sx * (x - .10), sx * (x + .10), -.560, -.485, 1.728, 1.742, "verde2")
def espejo(s, sx):
    p = lambda x, d, h: (sx * x, d, h); caja(s, sx * 1.20, sx * 1.33, .30, .42, 1.52, 1.655, "verde2"); tubos(s, [p(1.27, .33, 1.65), p(1.31, .22, 1.70), p(1.31, .02, 1.775), p(1.31, -.10, 1.80)], .014, "verde2", 6)
    c = p(1.31, -.13, 1.850); R = [(a, b) for a, b in ((-.165, -.095), (.165, -.095), (.190, -.060), (.190, .060), (.165, .095), (-.165, .095), (-.190, .060), (-.190, -.060))]
    F = lambda a, b, e: p(1.31 + a, -.13 + e - a * .12, 1.850 + b); cara(s, [F(a, b, .025) for a, b in R], "luna", c); cara(s, [F(a * .9, b * .85, -.045) for a, b in R], "verde2", c); [cara(s, [F(*a, .025), F(*b, .025), F(b[0] * .9, b[1] * .85, -.045), F(a[0] * .9, a[1] * .85, -.045)], "goma" if i % 2 else "verde2", c) for i, (a, b) in enumerate(zip(R, R[1:] + R[:1]))]

def cofre_popa(s, sx):
    """Cofre trasero: costado vertical, chaflan delantero, caras de popa y pared del hueco del porton."""
    p = lambda x, d, h: (sx * x, d, h); c = p(1.0, 5.4, 1.45); A, B, C, D = p(1.320, 4.772, 1.497), p(1.340, 4.912, TE), p(PX(TE), 4.772, TE), p(1.325, 6.09, 1.497)
    cara(s, [A, D, p(1.335, 6.09, TE), B], "cofre", c, "cof_%d" % sx); cara(s, [A, B, C], "chaflan", c); cara(s, [p(1.385, 4.772, 1.412), p(1.385, 6.09, 1.412), D, A], "repisa", c, "cre_%d" % sx); cara(s, [p(1.385, 4.772, 1.412), A, C], "pared", p(1.0, 5, 1.4))
    cara(s, [p(.514, 6.09, 1.135), p(1.29, 6.09, 1.135), p(1.385, 6.09, 1.215), p(1.385, 6.09, 1.412), p(1.325, 6.09, 1.497), p(1.335, 6.09, TE), p(.514, 6.09, TE)], "popa", c, "pop_%d" % sx); cara(s, [p(.514, 5.73, .72), p(.514, 6.09, 1.135), p(.514, 6.09, TE), p(.514, 5.73, TE)], "verde2", c); cara(s, [p(.519, 5.73, .72), p(.519, 6.09, 1.135), p(.519, 5.73, 1.135)], "bajo2", (0, 5.9, 1)); cara(s, [p(.514, 6.09, 1.135), p(1.29, 6.09, 1.135), p(1.25, 5.77, 1.085), p(.514, 5.77, 1.085)], "bajo", c); cuad(s, p(1.29, 6.09, 1.135), p(1.385, 6.09, 1.215), p(1.385, 5.77, 1.215), p(1.25, 5.77, 1.085), "verde2", p(.8, 5.9, 3)); cara(s, [p(1.25, 5.77, 1.085), p(1.385, 5.77, 1.215), p(1.385, 5.77, 1.326), p(1.25, 5.77, 1.326)], "verde2", (0, 9, 1.2))
    pass
    for x, h in ((.62, 1.735), (1.24, 1.735), (.62, 1.215), (1.24, 1.225)): tubo(s, p(x, 6.09, h), p(x, 6.135, h), .040, "verde2", 10, .034); tubo(s, p(x, 6.135, h), p(x, 6.155, h), .018, "metal", 6)
    caja(s, sx * 1.05, sx * 1.33, 6.05, 6.14, .985, 1.080, "verde2"); caja(s, sx * 1.07, sx * 1.31, 6.138, 6.150, 1.000, 1.066, "piloto", charts={1: "pil_%d" % sx})
    x = sx * .80; caja(s, x - .05, x + .05, 5.56, 5.76, .69, .80, "verde2"); A = [(x + .060 * math.cos(w), 5.80, .665 + .075 * math.sin(w)) for w in (2 * math.pi * k / 10 for k in range(11))]; tubos(s, A, .021, "verde2", 6)
    caja(s, sx * 1.30, sx * 1.39, 6.02, 6.16, 1.36, 1.49, "verde2"); tubo(s, p(1.345, 6.14, 1.47), p(1.345, 6.14, 1.66), .022, "verde2", 6); caja(s, sx * 1.30, sx * 1.39, 6.10, 6.16, 1.62, 1.68, "verde2")
def popa(s):
    c = (0, 4, 1.2); cara(s, [(-.514, 5.73, .72), (.514, 5.73, .72), (.514, 5.73, TE), (-.514, 5.73, TE)], "popa", c, "porton"); cara(s, [(-.514, 5.73, .72), (.514, 5.73, .72), (.62, 5.40, .47), (-.62, 5.40, .47)], "verde2", c); [cara(s, [(q * .62, 5.40, .47), (q * .514, 5.73, .72), (q * .965, 5.569, .665), (q * .86, 5.40, .60)], "bajo", c) for q in (1, -1)]
    prisma(s, [(-.43, 5.755, .86), (.43, 5.755, .86), (.43, 5.755, 1.70), (-.43, 5.755, 1.70)], (0, -.025, 0), "popa", "verde2", "porton2"); asa(s, (-.18, 5.755, 1.26), (.18, 5.755, 1.26), (0, .045, 0), .013); [tubo(s, (-.45, 5.765, h - .07), (-.45, 5.765, h + .07), .026, "verde2", 8) for h in (.98, 1.56)]
    caja(s, .60, .92, 6.09, 6.099, 1.395, 1.625, "matricula", charts={1: "matricula_t"}); caja(s, -.14, .14, 5.70, 5.80, .60, .74, "verde2")
def techo(s):
    c = (0, 3, 1.5); W = PX(TE); cara(s, [(-W, .655, TE), (W, .655, TE), (W, 4.772, TE), (-W, 4.772, TE)], "techo", c, "techo"); cara(s, [(-1.335, 4.912, TE), (1.335, 4.912, TE), (1.335, 5.73, TE), (-1.335, 5.73, TE)], "techo", c, "techo_p"); cara(s, [(-W, 4.772, TE), (W, 4.772, TE), (1.335, 4.912, TE), (-1.335, 4.912, TE)], "techo", c, "techo_p"); [cara(s, [(q * .514, 5.73, TE), (q * 1.335, 5.73, TE), (q * 1.335, 6.09, TE), (q * .514, 6.09, TE)], "techo", c, "techo_p") for q in (1, -1)]
    # rejilla del motor, delante a la derecha
    P = [(-.10, .575), (-.68, .575), (-1.045, .90), (-1.045, 1.86), (.00, 1.86), (.00, .90)]; z = lambda d: max(TE, 1.340 + .2085 * (d + 1.55) / .9796) if d > .6 else 1.340 + .2085 * (d + 1.55) / .9796; prisma(s, [(x, d, TE + .035) for x, d in P], (0, 0, -.045), "rejilla", "canto_p", "rejilla")
    # escotilla del conductor: aro, cupula y tres periscopios
    q = (.79, 1.04); tubo(s, (*q, TE - .01), (*q, TE + .022), .455, "verde2", 28, .445); R = [(.425, .022), (.405, .058), (.33, .100), (.21, .128), (.0, .140)]
    for (r0, z0), (r1, z1) in zip(R, R[1:]):
        for k in range(20):
            a, b = 2 * math.pi * k / 20, 2 * math.pi * (k + 1) / 20; f = lambda r, w, z_: (q[0] + r * math.sin(w), q[1] - r * math.cos(w), TE + z_); cuad(s, f(r0, a, z0), f(r0, b, z0), f(r1, b, z1), f(r1, a, z1), "cupula", (*q, 1.6), "domo")
    for w in (-.62, 0, .62):
        cx, cd = q[0] + .50 * math.sin(w), q[1] - .50 * math.cos(w); f = lambda a, b, h, w=w, cx=cx, cd=cd: (cx + a * math.cos(w) - b * math.sin(w), cd + a * math.sin(w) + b * math.cos(w), h); caja(s, -.125, .125, -.045, .055, TE - .06, TE + .108, "verde2", f=f); cara(s, [f(a, -.049, h) for a, h in ((-.108, TE + .025), (.108, TE + .025), (.108, TE + .096), (-.108, TE + .096))], "cristal", f(0, .05, TE + .06))
    f = lambda a, b, h: (1.12 + a * .8 + b * .6, 1.13 + a * -.6 + b * .8, h); caja(s, -.055, .055, -.17, .17, TE, TE + .055, "verde2", f=f); caja(s, -.30, -.05, -.05, .05, TE + .04, TE + .085, "verde2", f=f)
    tubo(s, (0, DT, TE - .02), (0, DT, 1.895), .96, "hondo", 36)
    for x, d in ((1.02, 5.15), (.80, 5.35), (.62, 5.05)): A = [(x + .075 * math.cos(w), d + .11 * math.sin(w), TE + .030) for w in (2 * math.pi * k / 10 for k in range(9))]; tubos(s, A, .024, "verde2", 6); tubo(s, A[0], A[-1], .020, "metal", 6)              # grilletes y cadena trincados en el techo
    tubos(s, [(1.0, 5.2, TE + .03), (.92, 5.45, TE + .035), (.74, 5.52, TE + .03), (.62, 5.36, TE + .035), (.60, 5.16, TE + .03)], .030, "goma", 6)
    for sx in (1, -1): asa(s, (sx * .80, 5.90, TE), (sx * 1.0, 5.90, TE), (0, 0, .055)); asa(s, (sx * 1.0, 1.92, TE), (sx * 1.0, 2.10, TE), (0, 0, .045))
def izquierda(s):
    c = (1.1, 1.1, 1.5); a, a2, b, cc, dd, e, f = (1.265, .467, 1.728), (1.225, .83, TE), (1.225, 1.643, TE), (1.485, 1.635, 1.530), (1.470, .467, 1.530), (1.470, .345, 1.412), (1.475, 1.776, 1.408); rl = (1.476, .83, 1.530); w = PX(TE); P2 = (1.335, 1.742, 1.662); t = PW(.42, 1.745, .004); q = PW(1.845, 1.797)
    cuad(s, a, a2, rl, dd, "caja_a", c, "caja_a"); cuad(s, a2, b, cc, rl, "caja_a", c, "caja_a"); cuad(s, dd, rl, (1.4725, .83, 1.408), e, "caja_b", c, "caja_b"); cuad(s, rl, cc, f, (1.4725, .83, 1.408), "caja_b", c, "caja_b"); cuad(s, a, dd, e, PW(.31, 1.56, .004), "caja_a", c); cara(s, [a, PW(.31, 1.56, .004), t], "caja_a", c)
    cuad(s, b, cc, f, P2, "caja_a", c); cara(s, [b, P2, q], "verde2", c); wf = PW(1.80, 1.412); cara(s, [P2, f, wf], "verde2", c); cara(s, [P2, wf, q], "verde2", c); cara(s, [a2, (w, .70, TE), (w, 1.85, TE), b], "caja_a", c); cara(s, [a, a2, (w, .70, TE)], "caja_a", c); cara(s, [a, (w, .70, TE), t], "caja_a", c)
    asa(s, (1.262, .86, 1.765), (1.262, 1.00, 1.765), (.022, 0, .030)); [(caja(s, 1.43, 1.497, d - .075, d + .075, 1.392, 1.432, "verde2"), caja(s, 1.462, 1.492, d - .03, d + .03, 1.42, 1.475, "verde2")) for d in (.69, 1.38)]
    # caja larga del equipo de trasvase
    P = [(1.205, 1.638), (1.395, 1.638), (1.482, 1.531), (1.406, 1.452), (1.34, 1.452)]; L = [[(x, d, h) for x, h in P] for d in (2.770, 4.122)]; c = med(L[0] + L[1])
    for i in range(4): cara(s, [L[0][i], L[0][i + 1], L[1][i + 1], L[1][i]], ("caja_c", "caja_c", "caja_d", "caja_d")[i], c, "larga")
    [cara(s, q, "verde2", c) for q in L]
    n = (.795, 0, .606)
    def rueda(d, h, r, g, kind, ch): a = PW(d, h); b = sg.add(a, tuple(g * i for i in n)); tubo(s, a, b, r, "verde2", 20, tapas=False); u = [tuple(b[i] + r * (math.cos(w) * (0, 1, 0)[i] + math.sin(w) * (-.606, 0, .795)[i]) for i in range(3)) for w in (2 * math.pi * k / 20 for k in range(20))]; cara(s, u, kind, PW(d, h, -1), ch); return b
    b = rueda(4.337, 1.625, .155, .075, "polea", "polea"); tubo(s, b, sg.add(b, tuple(.03 * i for i in n)), .030, "verde2", 10); b = rueda(2.318, 1.610, .078, .060, "polea2", "polea2"); tubo(s, b, sg.add(b, tuple(.02 * i for i in n)), .028, "verde2", 8); A = PW(2.318, 1.525, .03); caja(s, A[0] - .03, A[0] + .03, 2.285, 2.350, A[2] - .035, A[2] + .035, "verde2")
    A = [PW(d, h, .045) for d, h in ((2.045, 1.640), (2.045, 1.665), (2.095, 1.705), (2.150, 1.705), (2.205, 1.665), (2.205, 1.640), (2.045, 1.640))]; tubos(s, A, .012, "rojo", 6); tubo(s, PW(2.12, 1.70, .03), PW(2.12, 1.765, .04), .022, "rojo", 7); tubos(s, [PW(1.96, 1.78, .02), PW(2.0, 1.785, .05), PW(2.27, 1.785, .05), PW(2.31, 1.76, .02)], .014, "verde2", 6)
    A = [(1.192, 3.09, 1.760), (1.196, 3.25, 1.768), (1.196, 3.70, 1.772), (1.17, 4.05, 1.778), (1.14, 4.40, 1.785), (1.11, 4.62, 1.790)]; tubos(s, A, .013, "cable", 6); o = [(1.198, 3.09 - .075 + .075 * math.cos(w), 1.758 + .035 * math.sin(w)) for w in (2 * math.pi * k / 9 for k in range(10))]; tubos(s, o, .010, "metal", 5); caja(s, 1.09, 1.16, 4.58, 4.66, 1.775, 1.835, "verde2")      # cable de remolque
    for d in (4.96, 5.37, 5.79): tubo(s, (1.352, d, 1.455), (1.385, d, 1.480), .030, "verde2", 8, .016)
    # herrajes del cofre: dos soportes, bote y cierre
    x = 1.332
    for P in ([(4.95, 1.710), (5.12, 1.710), (5.20, 1.770), (5.235, 1.770), (5.235, 1.515), (5.20, 1.515), (5.12, 1.570), (4.95, 1.570)], [(5.27, 1.700), (5.55, 1.735), (5.60, 1.725), (5.60, 1.675), (5.555, 1.665), (5.555, 1.575), (5.62, 1.560), (5.62, 1.520), (5.55, 1.515), (5.27, 1.560)]):
        for (a, b), (e_, f_) in zip(P, P[1:] + P[:1]): cara(s, [(x, a, b), (x + .035, a, b), (x + .035, e_, f_), (x, e_, f_)], "verde2", (x, sum(q[0] for q in P) / len(P), 1.64))
        m = (sum(q[0] for q in P) / len(P), 1.64); [cara(s, [(x + .035, *a), (x + .035, *b), (x + .035, *m)], "cofre", (0, 5.3, 1.6), "her%d" % (P[0][0] * 10)) for a, b in zip(P, P[1:] + P[:1])]
    for d in (5.245, 5.60): caja(s, 1.33, 1.392, d - .020, d + .020, 1.515, 1.560, "verde2"); caja(s, 1.33, 1.392, d - .020, d + .020, 1.720, 1.765, "verde2"); caja(s, 1.36, 1.378, d - .014, d + .014, 1.53, 1.75, "verde2")
    bote(s, 1); caja(s, 1.10, 1.17, 4.80, 4.87, 1.60, 1.75, "verde2")
def bote(s, sx):
    L = [(1.330 + .085 * math.sin(w), 5.755 - .105 * math.cos(w)) for w in (math.pi * k / 8 for k in range(9))]; c = (sx * 1.33, 5.755, 1.71)
    for a, b in zip(L, L[1:]): cara(s, [(sx * a[0], a[1], 1.645), (sx * b[0], b[1], 1.645), (sx * b[0], b[1], 1.780), (sx * a[0], a[1], 1.780)], "verde2", c, "bote_%d" % sx)
    for h in (1.645, 1.780): cara(s, [(sx * a, b, h) for a, b in L], "verde2", c)
def derecha(s):
    p = lambda x, d, h: (-x, d, h); w = PX(TE); c = p(1.2, 1.1, 1.68); A, B, C, D = p(1.330, .63, TE), p(1.330, 1.47, TE), p(1.460, 1.681, 1.637), p(1.460, .518, 1.637); E_, F_ = p(1.410, .10, 1.490), p(1.160, -.02, 1.700)
    cara(s, [p(w, .70, TE), A, B, p(w, 1.58, TE)], "toma", c, "toma"); cara(s, [A, B, C, D], "toma", c, "toma"); cuad(s, B, C, PW_(1.76, 1.637), p(w, 1.58, TE), "toma", c); cuad(s, A, D, E_, F_, "toma", c, "toma_f"); cara(s, [A, p(w, .70, TE), F_], "toma", c, "toma_f")
    cara(s, [D, E_, p(1.395, .14, 1.405), p(1.440, .50, 1.44)], "verde2", c); cara(s, [D, C, PW_(1.76, 1.637), PW_(.50, 1.637)], "hondo", p(1.2, 1.1, 1.75)); cara(s, [PW_(.50, 1.637, .004), PW_(1.76, 1.637, .004), PW_(1.76, 1.450, .004), PW_(.50, 1.450, .004)], "toma_b", (0, 1, 1), "toma_b"); cara(s, [p(1.440, .50, 1.44), D, PW_(.50, 1.637), PW_(.50, 1.440)], "hondo", p(1.4, .1, 1.5)); caja(s, -1.32, -1.425, .42, 1.62, 1.412, 1.452, "verde2")
    P = [PW_(4.027, 1.690, .040), PW_(3.402, 1.690, .040), PW_(3.245, 1.482, .040), PW_(4.364, 1.482, .040)]; prisma(s, P, (.032, 0, -.024), "panel", "verde2", "panel")
    tubo(s, PW_(2.785, 1.655, .045), PW_(1.903, 1.540, .045), .030, "verde2", 8); [tubo(s, PW_(d, h, 0), PW_(d, h, .06), .024, "verde2", 7) for d, h in ((2.60, 1.631), (2.08, 1.563))]; tubo(s, PW_(2.92, 1.63, .045), PW_(3.03, 1.48, .045), .045, "verde2", 10)
    for (a, h0, b, h1, k) in ((4.93, 1.715, 5.52, 1.690, "madera"), (4.88, 1.545, 6.02, 1.515, "verde2")): tubo(s, p(1.375, a, h0), p(1.375, b, h1), .019, k, 7); [caja(s, -1.33, -1.40, d - .022, d + .022, h0 - .045, h0 + .045, "verde2") for d in (a + .14, b - .14)]
    bote(s, -1); caja(s, -1.335, -1.385, 4.93, 5.02, 1.665, 1.76, "verde2")
def PW_(d, h, o=0.0): a = PW(d, h, o); return (-a[0], a[1], a[2])

# ----------------------------------------------------------------------------- ruedas 14.00 R20
XR, RL = 1.2525, .595
def ruedas(s):
    for sx in (1, -1):
        for j, d in enumerate(EJES): HUESO[0] = H_RUEDA[j]; rueda(s, sx, j, d)
    HUESO[0] = BODY
def rueda(s, sx, j, d, seg=32):
    ch = "rue%d_%d" % (j, sx); f = lambda o, r, a: (sx * (XR + o), d + r * math.sin(a), RODA + r * math.cos(a))
    def torno(P, kind, chart=None, n=seg, fase=0.0):
        """Perfil (hacia fuera, radio) dado de fuera adentro del neumatico, girado alrededor del eje."""
        for (o0, r0), (o1, r1) in zip(P, P[1:]):
            m = (o1 - o0, r1 - r0); l = math.hypot(*m); nx, nr = -m[1] / l, m[0] / l
            for k in range(n):
                a, b = 2 * math.pi * (k + fase) / n, 2 * math.pi * (k + 1 + fase) / n; w = (a + b) / 2; mo, mr = (o0 + o1) / 2, (r0 + r1) / 2; cara(s, [f(o0, r0, a), f(o0, r0, b), f(o1, r1, b), f(o1, r1, a)], kind, f(mo - nx * .05, mr - nr * .05, w), chart)
    # el perfil se recorre desde el centro de la cara de fuera hacia la banda y de ahi a la cara de dentro: la normal queda a la izquierda
    torno([(.150, .292), (.176, .330), (.187, .420), (.186, .490), (.172, .543), (.150, .565)][::-1], "flanco", ch); torno([(.150, .565), (.120, RL - .012), (-.120, RL - .012), (-.150, .565)][::-1], "banda"); torno([(-.150, .565), (-.186, .490), (-.187, .400), (-.150, .29)][::-1], "bajo", None, 16)
    cara(s, [f(-.150, .29, 2 * math.pi * k / 16) for k in range(16)], "bajo", f(1, 0, 0))
    torno([(.150, .292), (.166, .290), (.166, .272), (.138, .268), (.138, .258), (.166, .252), (.170, .235), (.168, .172), (.158, .160), (.122, .152), (.122, .112)], "llanta", ch); torno([(.122, .112), (.152, .106), (.160, .092)], "llanta", ch, 20); cara(s, [f(.160, .092, 2 * math.pi * k / 20) for k in range(20)], "llanta", f(0, 0, 0), ch)
    for k in range(14):
        w = 2 * math.pi * k / 14; tubo(s, f(.122, .131, w), f(.140, .131, w), .011, "verde2", 5)
    # tacos del hombro, contrapeados a los dos lados
    n = 26; q = 2 * math.pi / n
    for lado in (1, -1):
        for k in range(n):
            w = q * (k + (.5 if lado < 0 else 0)); A = [(.045, w - q * .10), (.045, w + q * .46), (.158, w + q * .30), (.158, w - q * .34)]; T = [f(lado * o, RL + (-.012 if o > .1 else .008), a) for o, a in A]; B = [f(lado * (o + (.018 if o > .1 else 0)), RL - (.052 if o > .1 else .030), a) for o, a in A]; c = f(lado * .1, RL - .02, w)
            cara(s, T, "taco", c); [cara(s, [T[i], T[(i + 1) % 4], B[(i + 1) % 4], B[i]], "taco_l", c) for i in range(4)]

# ----------------------------------------------------------------------------- torre
HG = 2.205                                               # altura del eje del canon
P1, Q1, E1 = (.560, 1.635, 2.097), (1.405, 2.345, 2.095), (1.385, 3.993, 2.096)      # blindaje anadido: arista, arriba y abajo
P2, Q2, E2 = (.519, 1.748, 2.385), (1.326, 2.389, 2.386), (1.283, 4.007, 2.372)
P3, Q3, E3 = (.505, 1.800, 1.862), (1.205, 2.425, 1.858), (1.195, 4.010, 1.864)
MUESCA_I = [(0, 1.0), (.28, 1.0), (.36, .74), (.70, .74), (.77, .59), (1.00, .59), (1.03, .90), (1.06, .985), (1.648, 1.0)]      # canto alto del costado: distancia desde la esquina y altura (0 a 1)
MUESCA_D = [(0, .74), (.485, .74), (.60, .59), (.780, .59), (.80, .90), (.83, .985), (1.648, 1.0)]
def mez(A, B, t): return tuple(a + (b - a) * t for a, b in zip(A, B))
def torre(s):
    HUESO[0] = TURRET; c = (0, 3.2, 2.15); H0, H1 = 1.868, 2.490; base = [(.545, 1.766, 1.885), (1.115, 2.40, H0), (1.113, 3.90, 1.867), (1.112, 4.275, 1.866), (1.045, 4.67, 1.880), (.78, 5.03, 1.905)]; ZB, ZA = 2.415, 2.480; alto = [(.470, 1.760, ZA), (1.190, 2.40, ZB), (1.160, 3.90, ZB), (1.000, 4.25, ZA), (.870, 4.67, ZA), (.72, 5.03, ZA)]
    for sx in (1, -1):
        p = lambda P, sx=sx: (sx * P[0], P[1], P[2]); k = "i" if sx > 0 else "d"
        for i in range(5): cuad(s, p(base[i]), p(base[i + 1]), p(alto[i + 1]), p(alto[i]), "torre", c, "tor%d_%s" % (i, k))
        no, nl, W = (.190, 1.362, 2.211), (.545, 1.766, 1.885), (.478, 1.690, 2.402); cara(s, [p(no), p(W), p(nl)], "mejilla", c, "mej_" + k); T_ = alto[0]; U = (.170, 1.560, 2.420); cuad(s, p(no), p(W), p(T_), p(U), "torre", (0, 2.2, 2.0), "fre_" + k)          # mejilla y chapa alta
        cara(s, [p(W), p(T_), p(nl)], "torre", c); cara(s, [p(no), p(U), (sx * .17, 1.95, 2.42), (sx * .17, 1.95, 1.95), (sx * .19, 1.60, 2.02)], "hondo", (sx * 1, 1.7, 2.2))
        A = p((.150, 1.480, 2.402)); tubos(s, [(A[0] + .035 * math.cos(w), A[1], A[2] + .035 + .035 * math.sin(w)) for w in (2 * math.pi * i / 8 for i in range(9))], .010, "verde2", 5); a = p((.236, 1.60, 2.300)); b = p((.236, 1.440, 2.300)); tubo(s, a, b, .040, "torre", 10); tubo(s, b, p((.236, 1.395, 2.300)), .046, "goma", 12)      # cancamo y tapon del visor
        blindaje(s, sx); lanzas(s, sx); cupula(s, sx * .755, 3.055 if sx > 0 else 3.468, sx)
        a = p((1.02, 4.10, 2.025)); tubo(s, p((1.09, 4.10, 2.025)), p((1.20, 4.10, 2.045)), .036, "verde2", 9); tubo(s, p((1.195, 4.10, 2.044)), p((1.225, 4.10, 2.050)), .062, "verde2", 12)                       # bolardo de izado
    cara(s, [(-.545, 1.766, 1.885), (.545, 1.766, 1.885), (.190, 1.362, 2.211), (-.190, 1.362, 2.211)], "bajo2", c)
    [cuad(s, a, b, (-b[0], b[1], b[2]), (-a[0], a[1], a[2]), "bajo", (0, 3, 3)) for a, b in zip(base, base[1:])]; cara(s, [(-.78, 5.03, 1.905), (.78, 5.03, 1.905), (.72, 5.03, ZA), (-.72, 5.03, ZA)], "torre", c, "tor_popa")
    # techo: centro y popa altos, bandas de los lados mas bajas y joroba central de chapa estriada
    cara(s, [(-.42, 1.760, ZA), (.42, 1.760, ZA), (.42, 3.90, ZA), (-.42, 3.90, ZA)], "techo_t", c, "techo_t"); T_ = [(1.040, 3.90, ZA)] + alto[3:]
    for a, b in zip(T_, T_[1:]): cara(s, [a, b, (-b[0], b[1], b[2]), (-a[0], a[1], a[2])], "techo_t", c, "techo_t")
    for q in (1, -1):
        p = lambda x, d, h, q=q: (q * x, d, h); cara(s, [p(.42, 1.760, ZB), p(.485, 1.774, ZB), p(1.190, 2.40, ZB), p(1.160, 3.90, ZB), p(.42, 3.90, ZB)], "techo_t", c, "techo_l%d" % q); cara(s, [p(.42, 1.760, ZB), p(.42, 3.90, ZB), p(.42, 3.90, ZA), p(.42, 1.760, ZA)], "torre", c); cara(s, [p(.42, 3.90, ZB), p(1.160, 3.90, ZB), p(1.040, 3.90, ZA), p(.42, 3.90, ZA)], "torre", (0, 9, 2.4)); cara(s, [p(.470, 1.762, ZA), p(1.190, 2.402, ZB), p(.485, 1.776, ZB)], "torre", p(1.2, 1.2, 2.4))
        cara(s, [p(.42, 1.760, ZB), p(.485, 1.774, ZB), p(.470, 1.760, ZA), p(.42, 1.760, ZA)], "torre", c); cara(s, [p(1.160, 3.90, ZB), p(1.040, 3.90, ZA), p(1.000, 4.25, ZA)], "torre", c); prisma(s, [p(x, d, ZB + .030) for x, d in ((.56, 1.905), (1.135, 2.42), (1.120, 2.66), (.56, 2.22))], (0, 0, -.028), "estriada", "torre", "est%d" % q)
    J = [(1.92, ZA), (1.94, 2.520), (3.30, 2.592), (4.00, 2.668), (4.16, 2.545), (4.30, ZA)]; extr(s, J, -.31, .31, "torre", False, kinds={1: "estriada", 2: "estriada", 5: None}, charts={1: "joroba", 2: "joroba"}); [cara(s, [(q, *z) for z in Z_], "torre", (0, 3, 2.5)) for q in (.31, -.31) for Z_ in (J[:3] + [(3.30, ZA)], [(3.30, ZA)] + J[2:])]
    lona(s); visores(s); cesta(s)
    for x, d in ((.38, 4.62), (-.47, 4.55)): tubo(s, (x, d, 2.47), (x, d, 2.56), .060, "verde2", 10); tubo(s, (x, d, 2.56), (x, d, 2.74), .030, "muelle", 8, .020); tubo(s, (x, d, 2.74), (x + .02, d + .10, 4.05), .010, "antena", 3)
    bandera(s)
def tela(u, v):
    """Punto de la bandera: u del asta a la punta, v de abajo arriba. Mide 1,30 x 0,85 m, como la del Pizarro; va en la antena izquierda y ondea hacia atras."""
    h = 3.18 + .85 * v; t = (h - 2.74) / 1.31; w = 2 * math.pi * (1.15 * u - .12 * v); return (.38 + .02 * t + .060 * math.sqrt(u) * math.sin(w), 4.62 + .10 * t + 1.255 * u, h - .20 * u ** 1.5 + .018 * u * math.cos(w))
def bandera(s):
    n, m = 14, 2
    for lado in (1, -1):
        for i in range(n):
            for j in range(m): L = [tela((i + a) / n, (j + b) / m) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))]; c = med(L); cuad(s, *L, "bandera", (c[0] - lado, c[1], c[2]), "band_%d" % lado)
def lona(s):
    """Funda de lona entre el canon y el techo."""
    F = [[(-.17, 1.490, 2.400), (0, 1.475, 2.440), (.17, 1.490, 2.400)], [(-.33, 1.600, 2.455), (0, 1.580, 2.505), (.33, 1.600, 2.455)], [(-.45, 1.735, 2.490), (0, 1.720, 2.540), (.45, 1.735, 2.490)], [(-.45, 1.960, 2.482), (0, 1.985, 2.532), (.45, 1.960, 2.482)]]; c = (0, 1.9, 2.2)
    for A, B in zip(F, F[1:]):
        for i in (0, 1): cuad(s, A[i], A[i + 1], B[i + 1], B[i], "lona", c, "lona")
    for q in (0, 2):
        for A, B in zip(F, F[1:]): cuad(s, A[q], B[q], (B[q][0], B[q][1], 2.40), (A[q][0], A[q][1], 2.36), "lona", c)
def blindaje(s, sx):
    p = lambda P: (sx * P[0], P[1], P[2]); c = (0, 3.2, 2.1); k = "i" if sx > 0 else "d"; ks = "tetones" if sx > 0 else "chapa_t"; b = lambda A, B, u, w: mez(A, B, u / w)
    lomo = lambda P, R: (P[0] + (R[0] - P[0]) * .17 + .016 * (1 if P[0] > .8 else .6), P[1] + (R[1] - P[1]) * .17 - (.016 if P[1] < 2.4 else 0), P[2] + (R[2] - P[2]) * .20)
    p1, q1, e1 = lomo(P1, P3), lomo(Q1, Q3), lomo(E1, E3); e1 = (e1[0], E1[1], e1[2])
    # frente: a la izquierda, chapa entera; a la derecha, rebajada hacia el canon para no tapar el visor
    PF, wf = ([(0, 1.0), (.605, 1.0), (1.10, 1.0)] if sx > 0 else [(0, .30), (.64, .74), (1.10, .74)]), 1.10
    for (u0, t0), (u1, t1) in zip(PF, PF[1:]): cuad(s, p(b(P1, Q1, u0, wf)), p(b(P1, Q1, u1, wf)), p(mez(b(P1, Q1, u1, wf), b(P2, Q2, u1, wf), t1)), p(mez(b(P1, Q1, u0, wf), b(P2, Q2, u0, wf), t0)), ks, c, "blf_" + k)
    L = MUESCA_I if sx > 0 else MUESCA_D; w = 1.648
    for (u0, t0), (u1, t1) in zip(L, L[1:]): cuad(s, p(b(Q1, E1, u0, w)), p(b(Q1, E1, u1, w)), p(mez(b(Q1, E1, u1, w), b(Q2, E2, u1, w), t1)), p(mez(b(Q1, E1, u0, w), b(Q2, E2, u0, w), t0)), "tetones", c, "bll_" + k)
    cuad(s, p(P1), p(Q1), p(q1), p(p1), "lomo", c, "blf_" + k); cuad(s, p(Q1), p(E1), p(e1), p(q1), "lomo", c, "bll_" + k); cuad(s, p(p1), p(q1), p(Q3), p(P3), "chapa_b", c, "bbf_" + k); cuad(s, p(q1), p(e1), p(E3), p(Q3), "chapa_b", c, "bbl_" + k)
    # canto de arriba y testas
    t = lambda P, y=.03: (P[0] - .055, P[1] + y, P[2] - .01)
    for S_, A, B, C, D, W_ in ((PF, P1, Q1, P2, Q2, wf), (L, Q1, E1, Q2, E2, w)):
        for (u0, t0), (u1, t1) in zip(S_, S_[1:]): a, b_ = mez(b(A, B, u0, W_), b(C, D, u0, W_), t0), mez(b(A, B, u1, W_), b(C, D, u1, W_), t1); y = 0.0 if S_ is L and u1 >= W_ - .01 else .03; g_ = lambda P, y=.03, e=.05, h=2.075: (P[0] - e, P[1] + y, h); cuad(s, p(a), p(b_), p(t(b_, y)), p(t(a)), "verde2", (0, 3.2, -5)); cuad(s, p(t(a)), p(t(b_, y)), p(g_(b_, y)), p(g_(a)), "bajo2", (sx * 3, 0, 2.1)); cuad(s, p(g_(a)), p(g_(b_, y)), p(g_(b_, y, .16, 1.876)), p(g_(a, .03, .16, 1.876)), "bajo2", (sx * 3, 0, 2.0))
    B = [(.545, 1.766, 1.870), (1.115, 2.40, 1.870), (1.112, 4.02, 1.870)]; [(cuad(s, p(a), p(b_), p(d_), p(e_), "hondo", (0, 3, 1)), cuad(s, p(a), p(b_), p(d_), p(e_), "bajo", (0, 3, 3))) for a, b_, d_, e_ in ((P3, Q3, B[1], B[0]), (Q3, E3, B[2], B[1]))]
    f = PF[0][1]; A = mez(P1, P2, f); F_ = (.530, 1.745, A[2]); G_ = (.545, 1.766, 1.880); [cara(s, L_, "torre", (sx * .7, 3, 2.1)) for L_ in ([p(A), p(P1), p(F_)], [p(P1), p(p1), p(F_)], [p(p1), p(G_), p(F_)], [p(p1), p(P3), p(G_)])]; cara(s, [p(E2), p(E1), p(e1), p(E3), p((1.10, 4.02, 1.868)), p((1.02, 4.02, 2.42))], "torre", (0, -9, 2.1)); cara(s, [p(sg.add(z, (0, -.012, 0))) for z in (E2, E1, e1, E3, (1.10, 4.02, 1.868), (1.02, 4.02, 2.42))], "bajo2", (0, 9, 2.1))
    if sx < 0:                                                                                                                                                                                      # hueco del bolardo delantero, a la derecha
        a = mez(mez(Q1, E1, .74), mez(Q2, E2, .74), .42); tubo(s, p(sg.add(a, (-.05, 0, 0))), p(sg.add(a, (.030, 0, .008))), .034, "verde2", 9); tubo(s, p(sg.add(a, (.030, 0, .008))), p(sg.add(a, (.052, 0, .012))), .056, "verde2", 12)
def lanzas(s, sx):
    e = sg.norm((sx * .50, -.55, .62))
    for d in ((2.595, 2.845, 3.075, 3.335) if sx > 0 else (2.43, 2.66, 2.94, 3.24)):
        x = sx * 1.165; a = (x, d + .06, 2.215); q = lambda t: tuple(a[i] + e[i] * t for i in range(3)); tubo(s, a, q(.19), .050, "verde2", 10); tubo(s, q(.17), q(.235), .063, "goma", 12); tubo(s, q(.235), q(.242), .016, "metal", 6)
def cupula(s, x, d, sx):
    z = 2.434; tubo(s, (x, d, z - .02), (x, d, z + .012), .335, "verde2", 26); tubo(s, (x, d, z + .01), (x, d, z + .075), .270, "hondo", 20); tubo(s, (x, d, z + .072), (x, d, z + .098), .322, "verde2", 28, .318); tubo(s, (x, d, z + .098), (x, d, z + .126), .255, "escotilla", 24, .240)
    for k in range(9): w = 2 * math.pi * (k + .5) / 9; cy, sy = math.cos(w), math.sin(w); f = lambda a, b, h, cy=cy, sy=sy: (x + a * cy + b * sy, d + a * sy - b * cy, h); caja(s, -.075, .075, .20, .293, z + .012, z + .072, "verde2", f=f); cara(s, [f(a, .296, h) for a, h in ((-.062, z + .020), (.062, z + .020), (.062, z + .064), (-.062, z + .064))], "cristal", f(0, .2, z + .04))
    asa(s, (x - .08, d + .10, z + .126), (x + .08, d + .10, z + .126), (0, 0, .035), .009); tubo(s, (x - .10, d + .27, z + .125), (x + .10, d + .27, z + .125), .032, "verde2", 9)
    # MG-3 en su afuste
    P = (x + sx * .10, d + .235, z + .09); tubo(s, P, (P[0], P[1], z + .345), .026, "verde2", 9); R = (P[0], P[1] - .26, z + .325); tubo(s, (P[0], P[1] + .02, z + .325), R, .018, "verde2", 7); caja(s, R[0] - .04, R[0] + .04, R[1] - .045, R[1] + .045, z + .30, z + .39, "verde2")
    q = lambda a, h, o=0: (R[0] + o, R[1] + a, z + .43 + h); caja(s, R[0] - .032, R[0] + .032, R[1] - .10, R[1] + .30, z + .395, z + .470, "arma"); tubo(s, q(-.10, .0), q(-.62, .0), .024, "arma_c", 8); tubo(s, q(-.62, 0), q(-.70, 0), .030, "arma", 8, .020); extr(s, [(R[1] + .30, z + .40), (R[1] + .30, z + .455), (R[1] + .52, z + .475), (R[1] + .55, z + .36), (R[1] + .50, z + .355)], R[0] - .018, R[0] + .018, "arma"); extr(s, [(R[1] + .20, z + .40), (R[1] + .25, z + .40), (R[1] + .28, z + .30), (R[1] + .235, z + .30)], R[0] - .012, R[0] + .012, "arma"); caja(s, R[0] + sx * .045, R[0] + sx * .145, R[1] - .06, R[1] + .14, z + .30, z + .43, "verde2")
def visores(s):
    # panoramico del jefe, a la izquierda
    q = (.590, 2.665); z = 2.470; tubo(s, (*q, 2.41), (*q, z + .055), .175, "verde2", 22); g, h0, h1 = .045, z + .055, 2.805; a, b = .150, .165; P = [(-a + g, -b), (a - g, -b), (a, -b + g), (a, b - g), (a - g, b), (-a + g, b), (-a, b - g), (-a, -b + g)]; c = (*q, 2.65)
    for u, v in zip(P, P[1:] + P[:1]): cara(s, [(q[0] + u[0], q[1] + u[1], h0), (q[0] + v[0], q[1] + v[1], h0), (q[0] + v[0], q[1] + v[1], h1), (q[0] + u[0], q[1] + u[1], h1)], "visor_p", c, "pan")
    cara(s, [(q[0] + u, q[1] + v, h1) for u, v in P], "visor_p", c); cara(s, [(q[0] + u, q[1] - b - .003, h) for u, h in ((-.085, h0 + .065), (.085, h0 + .065), (.085, h1 - .035), (-.085, h1 - .035))], "cristal", c)
    # visor del tirador, a la derecha: caja abierta por delante
    x0, x1, d0, d1, h0, h1 = -.825, -.395, 2.350, 3.030, 2.40, 2.565; c = ((x0 + x1) / 2, 2.7, 2.5); e = .025; extr(s, [(d0 + .05, h0), (d1, h0), (d1, h1), (d0 - .02, h1)], x0, x1, "visor_t", kinds={3: None, 0: None})
    O = [(x0, h0), (x1, h0), (x1, h1), (x0, h1)]; I = [(x0 + e, h0 + .075), (x1 - e, h0 + .075), (x1 - e, h1 - .018), (x0 + e, h1 - .018)]; y = lambda h: d0 + .05 - .07 * (h - h0) / (h1 - h0)
    for k in range(4): j = (k + 1) % 4; cara(s, [(O[k][0], y(O[k][1]), O[k][1]), (O[j][0], y(O[j][1]), O[j][1]), (I[j][0], y(I[j][1]), I[j][1]), (I[k][0], y(I[k][1]), I[k][1])], "visor_t", c); m = [(I[k][i] + I[j][i]) / 2 for i in (0, 1)]; cara(s, [(I[k][0], y(I[k][1]), I[k][1]), (I[j][0], y(I[j][1]), I[j][1]), (I[j][0], d0 + .13, I[j][1]), (I[k][0], d0 + .13, I[k][1])], "hondo", (2 * m[0] - c[0], d0, 2 * m[1] - c[2]))
    cara(s, [(x, d0 + .13, h) for x, h in I], "visor", c, "visor")
def cesta(s):
    b = lambda P, r=.011, k="verde2": tubos(s, P, r, k, 5)
    for sx in (1, -1):
        p = lambda x, d, h, sx=sx: (sx * x, d, h)
        if sx > 0:                                                                                                                                                                                   # izquierda: rejilla de ventilacion, barandilla y caja gris
            c = (0, 4.4, 2.2); B = [(1.112, 4.300, 1.985), (1.052, 4.640, 1.985), (.885, 4.640, 2.445), (1.012, 4.300, 2.445)]; prisma(s, [sg.add(q, (.020, .004, .006)) for q in B], (-.018, 0, -.004), "persiana", "verde2", "persiana")
            for h in (2.05, 2.13, 2.21, 2.33, 2.42): x = 1.10 - (h - 1.98) * .25; b([p(x - .09, 4.70, h), p(x - .02, 4.78, h), p(x, 4.95, h), p(x - .02, 5.30, h), p(.86, 5.48, h)], .010)
            for d in (4.80, 5.10, 5.34): b([p(1.095, d, 2.04), p(.985, d, 2.44)], .011)
            caja(s, .82, 1.095, 4.915, 5.335, 2.252, 2.500, "caja_t", charts={"l1": "gris_i"}); caja(s, .81, 1.105, 4.905, 5.345, 2.485, 2.512, "verde2")
        else:                                                                                                                                                                                        # derecha: dos cajas y las herramientas de debajo
            caja(s, -.88, -1.120, 4.10, 4.665, 2.250, 2.512, "caja_t", charts={"l0": "gris_d1"}); caja(s, -.82, -1.110, 4.685, 5.300, 2.275, 2.530, "caja_t", charts={"l0": "gris_d2"}); caja(s, -.88, -1.02, 4.70, 5.28, 2.04, 2.20, "verde2"); [tubo(s, p(1.045, 4.72, h), p(1.045, 5.27, h), .017, "madera", 6) for h in (2.075, 2.125, 2.175)]; tubo(s, p(1.06, 4.95, 2.215), p(1.06, 5.06, 2.215), .035, "rojo", 8)
        # rejilla de pletinas con dos bidones
        X0, X1, D0, D1, Z0_, Z1_ = .82, 1.030, 5.440, 5.850, 1.985, 2.445
        for h in (2.00, 2.135, 2.285, 2.425): caja(s, sx * X1, sx * (X1 + .010), D0, D1, h - .018, h + .018, "verde2"); caja(s, sx * X0, sx * X1, D0, D0 + .010, h - .014, h + .014, "verde2"); caja(s, sx * X0, sx * X1, D1 - .010, D1, h - .014, h + .014, "verde2")
        for d in (5.46, 5.555, 5.65, 5.745, 5.83): caja(s, sx * (X1 + .001), sx * (X1 + .012), d - .015, d + .015, Z0_, Z1_, "verde2")
        for d in (5.47, 5.665) if sx < 0 else (5.665,): caja(s, sx * .84, sx * 1.015, d, d + .165, 2.0, 2.405, "bidon", charts={"l%d" % (sx > 0): "bid"})
    # cesta trasera
    X, D0, D1, H0, H1 = .80, 5.03, 5.900, 2.040, 2.465; cara(s, [(-X, D0, H0 - .02), (X, D0, H0 - .02), (X, D1, H0), (-X, D1, H0)], "malla", (0, 5.4, 3), "suelo_c"); cara(s, [(-X, D0, H0 - .012), (X, D0, H0 - .012), (X, D1, H0 + .008), (-X, D1, H0 + .008)], "malla", (0, 5.4, 1), "suelo_c2")
    for x0, x1 in ((.36, .80), (-.80, -.40)): caja(s, x0, x1, D1 - .012, D1 + .008, H0, H1, "torre", charts={1: "trasera%d" % (x0 > 0)})
    for h in (2.09, 2.17, 2.25, 2.33, 2.41, 2.455): tubo(s, (-.40, D1, h), (.36, D1, h), .011, "verde2", 5)
    for x in (-.30, -.19, -.08, .03, .14, .25): tubo(s, (x, D1, H0), (x, D1, H1), .009, "verde2", 5)
    tubo(s, (-.86, D1 + .02, H0 - .01), (.86, D1 + .02, H0 - .01), .030, "verde2", 10); b([(-X, D0, H1), (-X, D1, H1), (X, D1, H1), (X, D0, H1)], .016)
    for sx in (1, -1):
        for h in (2.12, 2.24, 2.36): b([(sx * X, D0, h), (sx * X, D1, h)], .010)
        for d in (5.20, 5.42): b([(sx * X, d, H0), (sx * X, d, H1)], .010)
    prisma(s, [(-.46, 5.62, 1.850), (.46, 5.62, 1.850), (.46, 5.96, 1.985), (-.46, 5.96, 1.985)], (0, 0, .012), "estriada", "verde2", "chapa_c", True)
def canon(s):
    """OTO Melara de 105/52: freno de boca con ventanas, camisa termica, evacuador y collar de goma."""
    P = [(-2.391, .058), (-2.386, .065), (-2.165, .066), (-2.160, .086), (-2.125, .090), (-2.120, .108), (-1.830, .111), (-1.822, .080), (-1.500, .084), (-1.495, .096), (-1.440, .096), (-1.436, .089), (-.420, .091), (-.415, .104), (-.215, .106), (-.205, .098), (-.190, .117), (.415, .118), (.420, .110), (.455, .110), (.460, .117), (.890, .118)]
    HUESO[0] = REACH; f = lambda d, r, a: (r * math.sin(a), d, HG + r * math.cos(a)); n = 20
    def torno(P, kd, chart, tapa=True):
        for (d0, r0), (d1, r1) in zip(P, P[1:]):
            k_ = kd(d0, d1); m = (d1 - d0, r1 - r0); l = math.hypot(*m)
            for k in range(n): a, b = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n; w = (a + b) / 2; mr, md = (r0 + r1) / 2, (d0 + d1) / 2; cara(s, [f(d0, r0, a), f(d0, r0, b), f(d1, r1, b), f(d1, r1, a)], k_, f(md + m[1] / l * .04, mr - m[0] / l * .04, w), "can%d" % (k * 4 // n) if abs(m[0]) > .1 and k_ == "tubo" else None)
    torno(P, lambda a, b: "franja" if a in (.420, .455) or b == .455 else "freno" if a == -2.120 else "tubo", None); cara(s, [f(-2.391, .058, 2 * math.pi * k / n) for k in range(n)], "hueco", (0, 0, HG)); 
    for k in range(10):                                                                                                                                                                             # ventanas del freno de boca
        for j in range(6): d, w, r = -2.095 + j * .043, 2 * math.pi * (k + .5) / 10, .1115; q = .21; cara(s, [f(d, r, w - q), f(d, r, w + q), f(d + .026, r, w + q), f(d + .026, r, w - q)], "hueco", (0, d, HG))
    extr(s, [(-1.785, HG + .075), (-1.785, HG + .150), (-1.755, HG + .172), (-1.590, HG + .172), (-1.570, HG + .075)], -.062, .062, "verde2"); tubo(s, (0, -1.700, HG), (0, -1.640, HG), .096, "verde2", 16)     # referencia de boca
    for d in (-.345, -.275): caja(s, .085, .118, d - .022, d + .022, HG - .010, HG + .045, "verde2"); caja(s, -.085, -.118, d - .022, d + .022, HG - .010, HG + .045, "verde2")
    HUESO[0] = GUN; torno([(.885, .120), (.895, .148), (.905, .154), (.985, .154), (1.000, .146)], lambda a, b: "goma", None); torno([(.998, .143), (1.150, .148), (1.155, .160), (1.420, .165), (1.900, .165)], lambda a, b: "tubo", None)
    for k in range(6): w = 2 * math.pi * (k + .5) / 6; cara(s, [f(d, r, w + e) for d, r, e in ((1.20, .163, -.22), (1.20, .163, .22), (1.33, .166, .22), (1.33, .166, -.22))], "hondo", (0, 1.27, HG))
    HUESO[0] = BODY

# Resolucion de cada pieza en la textura
ESCALA = {**{k: .20 for k in ("bajo", "bajo2", "hondo", "hueco", "antena", "muelle", "metal", "canto_p", "cable", "banda", "taco_l")}, **{k: .42 for k in ("goma", "taco", "tubo", "freno", "franja", "verde2", "arma", "arma_c", "malla", "madera", "rojo", "bajo", "canto", "chapa_b")}, **{k: .66 for k in ("techo", "torre", "techo_t", "chaflan", "costado", "repisa", "caja_a", "caja_b", "caja_c", "caja_d", "toma", "toma_b", "lona", "popa", "cupula", "caja_t", "bidon")},
          "tetones": 1.25, "lomo": 1.25, "mejilla": 1.9, "matricula": 1.6, "faro": 1.3, "visor": 1.2, "estriada": 1.0}
POR_CHART = {"band_1": 1.25, "band_-1": 1.25, "lat_1": 1.75, "lat_-1": 1.75, "frontal": 1.25, "frontal2": .66, "matricula_t": 1.6}
def build():
    s = sg.Ship(); HUESO[0] = BODY; casco(s); ruedas(s); torre(s); canon(s)
    for f in s.faces: k = str(f["chart"]); f["esc"] = POR_CHART.get(k) or (.90 if k[:3] == "rue" else 1.25 if k[:3] in ("blf", "bll") else ESCALA.get(f["kind"], .9))
    return s

# ----------------------------------------------------------------------------- pintura
VERDE = (84, 94, 66)                                     # verde del Ejercito de Tierra, el mismo del Pizarro
def tono(k, c=VERDE): return tuple(max(0, min(255, int(v * k))) for v in c)
LISOS = ("verde", "costado", "canto", "repisa", "chaflan", "pared", "frontal", "glacis", "placa", "techo", "cofre", "popa", "caja_a", "caja_b", "caja_c", "caja_d", "toma", "panel", "torre", "mejilla", "techo_t", "tetones", "chapa_t", "lomo", "chapa_b", "llanta", "cupula", "escotilla", "visor_p", "visor_t", "caja_t", "oreja", "tubo", "freno", "estriada", "polea", "polea2")
COLOURS = {k: VERDE for k in LISOS}
COLOURS.update({"verde2": tono(.90), "canto_p": tono(.60), "bajo": tono(.38), "bajo2": tono(.50), "hondo": (26, 28, 24), "hueco": (18, 19, 18), "rejilla": tono(.82), "persiana": tono(.96), "escalon": tono(.72), "malla": tono(.55), "toma_b": (30, 32, 28), "bidon": tono(.95), "lona": (92, 100, 88),
                "goma": (34, 35, 37), "flanco": (54, 54, 55), "banda": (32, 32, 33), "taco": (52, 52, 53), "taco_l": (38, 38, 39), "franja": (40, 44, 50), "metal": (128, 130, 122), "cristal": (34, 44, 52), "visor": (30, 36, 44), "luna": (96, 104, 104), "faro": (214, 212, 198), "naranja": (206, 104, 34), "luz_r": (150, 62, 50), "piloto": (146, 36, 32), "rojo": (182, 36, 32), "cable": (120, 122, 116), "madera": (128, 104, 68),
                "arma": (32, 33, 35), "arma_c": (38, 39, 41), "antena": (44, 46, 42), "muelle": (36, 38, 38), "matricula": (222, 220, 212), "bandera": (172, 26, 32)})
PLAIN, GRIME = set(COLOURS), 0.3
def extra(img, d, charts, density, to_px):
    """Detalle pintado a tres veces el tamano y reducido: juntas, pernos, chapa estriada, ruedas, emblema y marcas."""
    import numpy as np
    K = 3; A = np.asarray(img.convert("RGB")).astype(np.float32); rng = np.random.default_rng(16); g = np.zeros(A.shape[:2], np.float32)
    for n, p in ((90, .040), (340, .030)): g += p * (np.asarray(Image.fromarray(rng.random((n, n)).astype(np.float32)).resize(img.size, Image.BICUBIC)) * 2 - 1)
    lona_ = Image.fromarray(np.clip(A * (1 + g[..., None]), 0, 255).astype(np.uint8)).resize((img.width * K, img.height * K), Image.NEAREST)
    pinta(ImageDraw.Draw(lona_), charts, density * K, lambda c, p: tuple(v * K for v in to_px(c, p))); img.paste(lona_.resize(img.size, Image.BOX))
# Letras y numeros de trazo, en una caja de 1 de alto; valen para cualquier cara
LETRAS = {"0": [[(.12, 0), (.40, 0), (.52, .14), (.52, .86), (.40, 1), (.12, 1), (0, .86), (0, .14), (.12, 0)]], "1": [[(.08, .80), (.26, 1), (.26, 0)]], "3": [[(0, .88), (.12, 1), (.40, 1), (.52, .88), (.52, .62), (.40, .52), (.18, .52)], [(.40, .52), (.52, .40), (.52, .12), (.40, 0), (.12, 0), (0, .12)]], "5": [[(.50, 1), (.04, 1), (0, .56), (.36, .60), (.52, .46), (.52, .14), (.38, 0), (.10, 0), (0, .10)]],
          "7": [[(0, 1), (.52, 1), (.20, 0)]], "8": [[(.14, .52), (.02, .64), (.02, .88), (.14, 1), (.38, 1), (.50, .88), (.50, .64), (.38, .52), (.14, .52), (0, .38), (0, .12), (.14, 0), (.38, 0), (.52, .12), (.52, .38), (.38, .52)]], "9": [[(.52, .50), (.38, .40), (.14, .40), (0, .54), (0, .86), (.14, 1), (.38, 1), (.52, .86), (.52, .14), (.38, 0), (.10, 0)]],
          "E": [[(.48, 1), (0, 1), (0, 0), (.48, 0)], [(0, .52), (.40, .52)]], "T": [[(0, 1), (.56, 1)], [(.28, 1), (.28, 0)]], "V": [[(0, 1), (.27, 0), (.54, 1)]], "-": [[(.06, .46), (.32, .46)]], "R": [[(0, 0), (0, 1), (.38, 1), (.50, .88), (.50, .62), (.38, .50), (0, .50)], [(.26, .50), (.52, 0)]],
          "C": [[(.52, .84), (.40, 1), (.12, 1), (0, .86), (0, .14), (.12, 0), (.40, 0), (.52, .16)]], "L": [[(0, 1), (0, 0), (.46, 0)]], "A": [[(0, 0), (.27, 1), (.54, 0)], [(.10, .34), (.44, .34)]], " ": []}
ANCHO = {"1": .34, "-": .38, " ": .26}
def largo(t, alto, junto=.22): return sum((ANCHO.get(c, .52) + junto) * alto for c in t) - junto * alto
def letras(D, q, texto, alto, col, w, junto=.22):
    """Escribe con trazos: q(a, b) da el pixel a la distancia a a la derecha y b hacia arriba del arranque."""
    x = 0
    for t in texto:
        for L in LETRAS[t]:
            P = [q(x + a * alto, b * alto) for a, b in L]; D.line(P, fill=col, width=max(1, int(w)), joint="curve")
            for p in P: D.ellipse((p[0] - w / 2, p[1] - w / 2, p[0] + w / 2, p[1] + w / 2), fill=col)
        x += (ANCHO.get(t, .52) + junto) * alto
def emblema(D, q, u, col):
    """Emblema del Regimiento Numancia: corona, laurel, serpiente y dos lanzas. Trazado sobre la foto; caja de 1 x 1, origen abajo a la izquierda."""
    e = lambda x, y: q((x - 500) / 1000, (870 - y) / 1000); tz = lambda L, w: D.line([e(*p) for p in L], fill=col, width=max(1, int(w * u / 1000)), joint="curve"); po = lambda L: D.polygon([e(*p) for p in L], fill=col)
    po([(375, 200), (400, 170), (480, 158), (560, 162), (600, 190), (590, 225), (400, 232)]); tz([(402, 246), (578, 238)], 14); tz([(425, 270), (558, 266)], 14); tz([(480, 128), (480, 165)], 14); tz([(488, 172), (488, 222)], 10)
    tz([(505, 372), (545, 352), (590, 372), (596, 412), (560, 450), (480, 470), (442, 495), (455, 535), (520, 548), (590, 545), (612, 575), (570, 612), (505, 628), (485, 655), (520, 690), (560, 698)], 46); po([(400, 378), (440, 358), (505, 345), (520, 392), (470, 392), (462, 430), (440, 402), (412, 402)])
    for L in ([(370, 315), (330, 350), (318, 430), (310, 520), (325, 600), (380, 660), (470, 692)], [(620, 292), (680, 330), (716, 400), (738, 500), (735, 590), (690, 650), (600, 690)]):
        tz(L, 22)
        for (a, b), (c, d_) in zip(L, L[1:]):
            for t in (.15, .5, .85): x, y = a + (c - a) * t, b + (d_ - b) * t; l = math.hypot(c - a, d_ - b); n = ((d_ - b) / l, -(c - a) / l); [tz([(x, y), (x + n[0] * 42 * z - (c - a) / l * 18, y + n[1] * 42 * z - (d_ - b) / l * 18)], 17) for z in (1, -1)]
    tz([(130, 150), (330, 345)], 15); tz([(375, 690), (268, 862)], 15); po([(112, 138), (165, 160), (172, 192), (135, 178)]); tz([(805, 100), (675, 312)], 15); tz([(715, 668), (882, 815)], 15); po([(826, 84), (822, 120), (790, 140), (786, 112)])
    for L in ([(190, 205), (130, 232), (108, 262), (128, 312), (170, 290), (205, 268)], [(128, 312), (185, 350), (125, 405)], [(118, 335), (75, 385)], [(775, 165), (845, 188), (880, 200), (882, 262), (820, 240)], [(882, 262), (840, 300), (910, 350)], [(860, 270), (950, 325)], [(735, 220), (775, 222)]): tz(L, 19)
    tz([(545, 690), (545, 760)], 15); tz([(490, 735), (545, 700), (605, 722)], 13)
def alto_u(L, u):                                         # canto alto del blindaje a la distancia u de la esquina
    for a, b in zip(L, L[1:]):
        if u <= b[0]: return a[1] + (b[1] - a[1]) * (u - a[0]) / (b[0] - a[0])
    return L[-1][1]
def pinta(D, charts, density, to_px):
    JU, TO, LU, NE, AZ = tono(.46), tono(.60), tono(1.20), (24, 25, 22), (58, 78, 92); rnd = random.Random(4); ch = {}
    CANTOS = {"glacis", "placa", "techo", "pared", "repisa", "cofre", "popa", "caja_b", "caja_c", "caja_d", "panel", "techo_t", "chapa_t", "caja_t", "visor_t", "frontal", "costado"}
    for c in charts:
        if isinstance(c["key"], str): ch[c["key"]] = c
        u = density * M * c["k"]; lw = max(2, round(.009 * u)); q = lambda x, d, h, c=c: to_px(c, Q(x, d, h))
        def linea(a, b, col=JU, w=1.0): D.line([q(*a), q(*b)], fill=col, width=max(1, int(lw * w)))
        def punto(p, r=.010, col=TO): a = q(*p); g = r * u; D.ellipse((a[0] - g, a[1] - g, a[0] + g, a[1] + g), fill=col)
        def perno(p, r=.014): a = q(*p); g = r * u; D.ellipse((a[0] - g * 1.6, a[1] - g * 1.6, a[0] + g * 1.6, a[1] + g * 1.6), fill=tono(.80)); D.ellipse((a[0] - g, a[1] - g, a[0] + g, a[1] + g), fill=tono(.46)); g *= .60; D.ellipse((a[0] - g * 1.3, a[1] - g * 1.5, a[0] + g * .7, a[1] + g * .5), fill=LU)
        def letrero(a, b, alto=.022, col=AZ):                                                       # rotulo de servicio, ilegible a este tamano: solo su mancha
            n = max(3, int(math.dist(a, b) / .020)); t = 0
            while t < n:
                k = rnd.choice((2, 3, 5, 6)); e = min(n, t + k); D.line([q(*mez(a, b, t / n)), q(*mez(a, b, (e - .35) / n))], fill=col, width=max(1, int(alto * u))); t = e + 1
        for f in c["faces"]:
            k = f["kind"]; n = f["n"]; W = [m3(p) for p in f["pts"]]; P = [to_px(c, p) for p in f["pts"]]; mn = [min(w[i] for w in W) for i in range(3)]; mx = [max(w[i] for w in W) for i in range(3)]; md = [(a + b) / 2 for a, b in zip(mn, mx)]; sx = 1 if md[0] > 0 else -1; key = str(c["key"])
            if k in CANTOS and key[:3] not in ("lat", "chf", "cht", "par", "rep", "ret", "cre", "tel", "gla", "fro"): D.line(P + P[:1], fill=tono(.76), width=lw)
            if k == "banda": a, b, e, g_ = W[0], W[1], W[2], W[3]; [linea(mez(a, g_, t), mez(b, e, t), (22, 22, 23), 1.5) for t in (.36, .64)]; linea(mez(a, b, .5), mez(g_, e, .5), (22, 22, 23), 1.8)
            elif k == "taco":
                for _ in range(2): p = mez(mez(W[0], W[1], rnd.uniform(.2, .8)), mez(W[3], W[2], rnd.uniform(.2, .8)), rnd.uniform(.2, .8)); punto(p, rnd.uniform(.006, .013), (62, 62, 62))
            elif k == "escalon": [linea((mn[0], mn[1] + (mx[1] - mn[1]) * t, mx[2]), (mx[0], mn[1] + (mx[1] - mn[1]) * min(1, t + .09), mx[2]), tono(.34), 1.8) for t in [i / 9 for i in range(9)]]
            elif k == "malla":
                x = -.76
                while x < .78: linea((x, mn[1], md[2]), (x, mx[1], md[2]), tono(.92), 1.4); x += .075
                y = mn[1] + .04
                while y < mx[1]: linea((mn[0], y, md[2]), (mx[0], y, md[2]), tono(.92), 1.4); y += .075
            elif k == "rejilla":
                y = .60
                while y < 1.85: a = max(-.10 + max(0, .90 - y) * -.0, -.10) if y < .90 else 0; l = -1.045 if y > .90 else -.68 - (y - .575) / .325 * .365; r_ = 0 if y > .90 else -.10 + (y - .575) / .325 * .10; linea((l + .02, y, TE + .035), (r_ - .02, y, TE + .035), tono(.52), 1.4); y += .030
            elif k == "estriada" and abs(n[2]) > .5:
                g_ = .034; i = 0; y = mn[1] + g_ / 2
                while y < mx[1]:
                    x = mn[0] + g_ / 2 + (g_ / 2 if i % 2 else 0)
                    while x < mx[0]:
                        if dentro((x, y), W): z = plano_z(W, x, y); o = .010 * (1 if i % 2 else -1); linea((x - .009, y - o, z), (x + .009, y + o, z), tono(1.17), .9)
                        x += g_
                    y += g_ * .6; i += 1
            elif k == "persiana":
                for t in [i / 11 for i in range(1, 11)]: a, b = mez(W[0], W[3], t), mez(W[1], W[2], t); linea(mez(a, b, .05), mez(a, b, .95), tono(.26), 2.6); linea(sg.add(mez(a, b, .05), (0, 0, .012)), sg.add(mez(a, b, .95), (0, 0, .012)), tono(1.16), .8)
            elif k == "toma_b": [linea((md[0], mn[1] + .035 * i, mn[2]), (md[0], mn[1] + .035 * i, mx[2]), tono(.55), 1.0) for i in range(1, 37)]
            elif k == "faro" and n[1] < -.9: a = q(*md); [D.ellipse((a[0] - g * u, a[1] - g * u, a[0] + g * u, a[1] + g * u), fill=col) for g, col in ((.054, (184, 188, 186)), (.036, (226, 222, 204)), (.016, (250, 240, 210)))]
            elif k == "visor": D.polygon([q(*mez(mez(W[0], W[1], a), mez(W[3], W[2], a), b)) for a, b in ((.16, .10), (.60, .10), (.60, .90), (.16, .90))], fill=(16, 18, 22)); D.line([q(*mez(W[0], W[1], .64)), q(*mez(W[3], W[2], .64))], fill=tono(.7), width=lw * 2)
            elif k == "cristal" and len(W) == 4: a = [q(*mez(mez(W[0], W[1], i), mez(W[3], W[2], i), j)) for i, j in ((.55, .15), (.80, .15), (.66, .85), (.41, .85))]; D.polygon(a, fill=(58, 74, 84))
            elif k == "escotilla" and n[2] > .9: r_ = (mx[0] - mn[0]) / 2; a = q(*md); [D.ellipse((a[0] - g * r_ * u, a[1] - g * r_ * u, a[0] + g * r_ * u, a[1] + g * r_ * u), outline=TO, width=lw) for g in (.90, .52)]
            elif k == "bidon" and key == "bid": a, b, z0, z1 = mn[1] + .025, mx[1] - .025, mn[2] + .05, mx[2] - .05; [linea((md[0], *s0), (md[0], *s1), tono(.72), 2.0) for s0, s1 in (((a, z0), (b, z1)), ((a, z1), (b, z0)))]
            elif k == "piloto" and n[1] > .9: D.polygon([q(x, md[1], z) for x, z in ((md[0] - .02, mn[2]), (md[0] + .035, mn[2]), (md[0] + .035, mx[2]), (md[0] - .02, mx[2]))], fill=(198, 104, 42)); D.line(P + P[:1], fill=(40, 30, 26), width=lw)
            elif k in ("naranja", "luz_r") and abs(n[0]) > .9: D.line(P + P[:1], fill=tono(.45), width=lw * 2); linea((md[0], md[1], mn[2]), (md[0], md[1], mx[2]), (236, 196, 150) if k == "naranja" else (206, 150, 140), 1.6)
            elif k == "caja_t" and abs(n[0]) > .9: [punto((md[0], y, z), .009) for y in (mn[1] + .05, mx[1] - .05) for z in (mn[2] + .04, mx[2] - .04)]
            elif k == "cupula" and False: pass
        # costados y techos: detalle que abarca toda la pieza
        if key_(c, "lat_"):
            sx = 1 if c["key"].endswith("_1") else -1; F = lambda d, h: (sx * FX(d, h), d, h); [perno(F(d, h), .019) for d, h in ((-1.323, 1.300), (-1.124, 1.049), (-.755, 1.056), (-.967, .821), (-.735, .830), (-.551, 1.310))]; linea(F(-1.42, 1.205), F(-.985, .800), tono(.62), 1.6)
            a, b = (-1.090, 1.0) if sx > 0 else (-.800, -1.0); emblema(D, lambda x, y: q(*F(a + b * (x + .5) * .270, .940 + y * .300)), .285 * u, NE); t = "RCLAC 9"; w = largo(t, .034, .28); m = -.950; letras(D, lambda x, y: q(*F(m - b * w / 2 + b * x, .944 + y)), t, .034, NE, .010 * u, .28)
        elif key_(c, "frontal") and c["key"] == "frontal":
            F = lambda x, y: q(*NZ(x, 1.227 + y / 1.345)); [perno(NZ(x, h), .015) for x, h in ((-.78, 1.315), (-.30, 1.325), (.43, 1.325), (.80, 1.315), (-.86, 1.125), (-.32, 1.125), (.36, 1.125), (.86, 1.125))]
            linea(NZ(.381, 1.345), NZ(.381, 1.090), tono(.62), 1.4)
            D.polygon([F(x, y) for x, y in ((-.259, -.061), (.369, -.061), (.369, .053), (-.259, .053))], fill=(224, 222, 214)); t = "ET-105798-VE"; w = largo(t, .064, .22); letras(D, lambda a, b: F(.055 - w / 2 + a, -.036 + b), t, .064, (112, 52, 56), .0085 * u)
            D.polygon([F(-.583 + .112 * math.cos(w), -.018 + .112 * math.sin(w)) for w in (2 * math.pi * i / 40 for i in range(40))], fill=(222, 164, 30)); letras(D, lambda a, b: F(-.583 - largo("30", .108, .20) / 2 + a, -.072 + b), "30", .108, (28, 26, 22), .022 * u, .20)
        elif c["key"] == "frontal2": [perno(NZ(x, h), .015) for x, h in ((-.88, 1.02), (-.30, 1.02), (.36, 1.02), (.88, 1.02), (-.92, .80), (-.22, .86), (.26, .86), (.92, .80))]
        elif c["key"] == "glacis":
            g_ = lambda x, v: G(x, v); [linea(g_(*a), g_(*b), JU, 1.3) for a, b in (((.86, .51), (-.40, .51)), ((-.40, .51), (-.47, .58)), ((-.47, .58), (-.47, .97)), ((-.47, .97), (.92, .97)), ((.86, .51), (.92, .97)), ((-.95, 1.045), (.95, 1.045)), ((-.15, 1.33), (-.15, 1.75)), ((-.02, 1.76), (-.92, 1.76)), ((-.92, 1.76), (-.92, .30)), ((.36, 1.90), (-.60, 1.90)), ((-.60, 1.90), (-.92, 2.09)))]
            for x, v in ((.90, .19), (.53, .19), (.13, .19), (.0, .19), (-.40, .19), (-.84, .19), (.92, .45), (.54, .45), (.12, .45), (-.03, .45), (-.40, .45), (-.86, .45), (.80, .60), (.66, .60), (.50, .60), (.77, .90), (.57, .90), (.44, .90), (.93, 1.20), (.44, 1.20), (-.69, 1.66), (-.24, 1.66), (-.08, 1.66), (-1.00, .80), (-1.02, 1.30), (.97, .80)): perno(g_(x, v), .013)
            letrero(g_(-.62, 1.17), g_(-.34, 1.17), .014)
        elif c["key"] in ("placa1", "placa2"): [perno(G(x, v, .025), .015) for x, v in (((.97, 1.39), (.43, 1.39), (1.0, 1.62), (.66, 1.65), (.10, 1.66)) if c["key"] == "placa1" else ((1.02, 1.84), (.74, 1.85), (.44, 1.85), (.27, 1.96), (.03, 1.96), (.74, 2.14), (.45, 2.14), (.03, 2.12)))]; c["key"] == "placa1" and perno(G(.88, 1.65, .025), .026)
        elif key_(c, "chf_"): sx = 1 if c["key"].endswith("_1") else -1; [perno((sx * x, d, h), .019) for x, d, h in ((.985, -1.237, 1.393), (1.150, -.600, 1.505), (1.255, -.480, 1.430), (1.215, -.300, 1.545), (1.375, -.200, 1.440))]
        elif key_(c, "cht_"): sx = 1 if c["key"].endswith("_1") else -1; linea((sx * 1.44, -.04, 1.41), (sx * 1.10, .20, 1.70), LU, 1.2); letrero((sx * 1.375, -.10, 1.455), (sx * 1.13, -.02, 1.645), .018)
        elif key_(c, "par_"):
            sx = 1 if c["key"].endswith("_1") else -1; w = lambda d, h: (sx * PX(h), d, h)
            for d, h in ((1.905, 1.715), (1.965, 1.715), (2.33, 1.735), (2.39, 1.735), (2.62, 1.665), (2.68, 1.665), (3.12, 1.670), (3.18, 1.670), (3.62, 1.675), (3.68, 1.675), (1.93, 1.475), (2.62, 1.475), (4.20, 1.475), (2.05, 1.475)): perno(w(d, h), .013)
            if sx > 0: letrero(w(2.00, 1.600), w(2.26, 1.600), .016); letrero(w(2.00, 1.572), w(2.24, 1.572), .016); letrero(w(4.52, 1.735), w(4.70, 1.735), .014)
            linea(w(2.27, 1.42), w(2.27, 1.46), JU); linea(w(1.0, 1.42), w(1.0, 1.44), JU)
        elif key_(c, "ret_") or key_(c, "cre_"):
            sx = 1 if c["key"].endswith("_1") else -1; v = lambda d, t: (sx * (AL(d) + (1.385 - AL(d)) * t), d, 1.366 + .046 * t); [linea(v(d, 0), v(d, 1), JU, 1.2) for d in (.84, 2.36, 3.88)]; [punto(v(d, .5), .009) for d in (1.55, 2.05, 2.92, 3.45, 4.28, 4.80, 5.20)]; key_(c, "ret_") and letrero(v(5.40, .4), v(5.78, .4), .014)
        elif key_(c, "cof_"): sx = 1 if c["key"].endswith("_1") else -1; [perno((sx * 1.335, d, h), .017) for d, h in ((4.955, 1.765), (5.025, 1.765), (5.10, 1.765), (5.33, 1.770), (5.41, 1.770), (5.90, 1.770), (5.98, 1.770), (4.93, 1.53), (5.98, 1.53))]
        elif c["key"] == "larga": n_ = (.0, 1.0, 0); letrero((1.435, 3.08, 1.588), (1.435, 3.76, 1.588), .018)
        elif c["key"] == "caja_a": [punto((1.250, d, 1.774), .010) for d in (.90, 1.58)]
        elif c["key"] in ("polea", "polea2"):
            d0, h0, r_, g_ = (4.337, 1.625, .155, .075) if c["key"] == "polea" else (2.318, 1.610, .078, .060); b = PW(d0, h0, g_); e = lambda w, r1: (b[0] - .606 * r1 * math.sin(w), b[1] + r1 * math.cos(w), b[2] + .795 * r1 * math.sin(w)); a = q(*b); D.ellipse((a[0] - r_ * u, a[1] - r_ * u, a[0] + r_ * u, a[1] + r_ * u), outline=tono(.70), width=lw * 2)
            if c["key"] == "polea": [punto(e(2 * math.pi * (i + .5) / 8, .100), .021, (26, 28, 24)) for i in range(8)]
            D.ellipse((a[0] - .045 * u, a[1] - .045 * u, a[0] + .045 * u, a[1] + .045 * u), outline=TO, width=lw)
        elif key_(c, "ore"): sx = 1 if "_1_" in c["key"] else -1; m = [sum(w[i] for f in c["faces"] for w in map(m3, f["pts"])) / sum(len(f["pts"]) for f in c["faces"]) for i in range(3)]; d0 = .16 if m[1] < 2 else 4.545; D.polygon([q(m[0], d0 + a, h) for a, h in ((-.050, 1.468), (.050, 1.468), (.030, 1.540), (.012, 1.556), (-.012, 1.556), (-.030, 1.540))], fill=(34, 38, 30))
        elif key_(c, "pop_"): [linea((x0 * (1 if c["key"].endswith("_1") else -1), 6.09, a), (x1 * (1 if c["key"].endswith("_1") else -1), 6.09, b), tono(.70), 1.2) for x0, a, x1, b in ((.93, 1.16, .93, 1.77),)]
        elif c["key"] == "matricula_t": F = lambda t, alto, z, w: letras(D, lambda a, b: q(.76 - (a - largo(t, alto) / 2), 6.0995, z + b) if False else q(.76 + largo(t, alto) / 2 - a, 6.0995, z + b), t, alto, (56, 58, 60), w); F("ET VE", .070, 1.525, .011 * u); F("105798", .070, 1.425, .011 * u)
        elif c["key"] == "porton2": [linea((x, 5.755, .90), (x, 5.755, 1.66), tono(.80), 1.0) for x in (-.39, .39)]
        elif c["key"] == "techo": [perno((x, d, TE), .012) for x in (1.03, -1.03) for d in (2.0, 2.25, 4.30, 4.60)]; [linea(a, b, JU, 1.2) for a, b in (((-1.085, 1.98, TE), (1.085, 1.98, TE)), ((.10, .66, TE), (.10, 1.98, TE)))]; a = q(0, DT, TE); [D.ellipse((a[0] - g * u, a[1] - g * u, a[0] + g * u, a[1] + g * u), outline=tono(.48), width=lw * 3) for g in (1.02,)]
        elif key_(c, "mej_"):                                                                       # bandera pequena junto al canon, como en las fotos
            sx = 1 if c["key"].endswith("_i") else -1; e = lambda t, h: (sx * (.370 + .668 * t), 1.558 + .744 * t, 2.187 + h)
            for z0, z1, col in ((-.040, .040, (178, 26, 34)), (-.020, .020, (236, 184, 26))): D.polygon([q(*e(t, z)) for t, z in ((-.058, z0), (.058, z0), (.058, z1), (-.058, z1))], fill=col)
        elif key_(c, "blf_") or key_(c, "bll_"):
            sx = 1 if c["key"].endswith("_i") else -1; fr = key_(c, "blf_"); A, B, C_, D_, lar = (P1, Q1, P2, Q2, 1.10) if fr else (Q1, E1, Q2, E2, 1.648); L = (MUESCA_I if sx > 0 else MUESCA_D) if not fr else [(0, 1), (1.10, 1)] if sx > 0 else [(0, .30), (.64, .74), (1.10, .74)]; alt = .297
            e = lambda a, b: (lambda z: (sx * z[0], z[1], z[2]))(mez(mez(A, B, a / lar), mez(C_, D_, a / lar), b / alt))
            if not fr or sx > 0:
                i = 0; b = .018
                while b < alt - .012:
                    a = .016 + (.0118 if i % 2 else 0)
                    while a < lar - .010:
                        if b < alto_u(L, a) * alt - .014: punto(e(a, b - .0025), .0088, tono(.70)); punto(e(a, b + .0020), .0066, tono(1.16))
                        a += .0236
                    b += .0205; i += 1
            for a in ((.605,) if fr else (.51, 1.12)) if sx > 0 else (() if fr else (.485, .90)): linea(e(a, -.02), e(a, alto_u(L, a) * alt), tono(.36), 1.6); linea(e(a + .008, -.02), e(a + .008, alto_u(L, a) * alt), LU, .8)
            for a, b in ((.10, .27), (.565, .27), (.645, .27), (1.02, .27)) if fr and sx > 0 else () if fr else ((.08, .205), (.45, .205), (.56, .205), (1.08, .245), (1.16, .245), (1.60, .240)) if sx > 0 else ((.08, .195), (.44, .195), (.54, .150), (.94, .245), (1.60, .240)): perno(e(a, b), .013)
            if sx < 0 and not fr: D.polygon([q(*e(a, b)) for a, b in ((1.00, -.02), (1.27, -.02), (1.29, .02), (1.29, .13), (1.26, .165), (1.06, .165), (1.02, .13))], fill=(40, 45, 34)); 
        elif c["key"] == "panel":
            e = lambda a, b: q(*mez(mez(PW_(4.364, 1.482, .040), PW_(3.245, 1.482, .040), a), mez(PW_(4.027, 1.690, .040), PW_(3.402, 1.690, .040), a), b)); D.polygon([e(*z) for z in ((.17, .20), (.86, .20), (.84, .86), (.20, .86))], fill=(44, 49, 37)); D.line([e(*z) for z in ((.17, .20), (.86, .20), (.84, .86), (.20, .86), (.17, .20))], fill=LU, width=int(lw * 1.6))
            for a, b in (((.24, .36), (.74, .36)), ((.30, .62), (.62, .74))): D.line([e(*a), e(*b)], fill=tono(.95), width=int(.030 * u)); D.line([e(a[0], a[1] + .05), e(b[0], b[1] + .05)], fill=LU, width=lw)
        elif key_(c, "gris"): pass
    ruedas_pinta(D, ch, to_px, density * M); bandera_pinta(D, ch, to_px, lambda u, v: Q(*tela(u, v)))
def key_(c, t): return isinstance(c["key"], str) and c["key"].startswith(t)
def dentro(p, W):
    r = False; n = len(W); j = n - 1
    for i in range(n):
        a, b = W[i], W[j]
        if (a[1] > p[1]) != (b[1] > p[1]) and p[0] < (b[0] - a[0]) * (p[1] - a[1]) / (b[1] - a[1]) + a[0]: r = not r
        j = i
    return r
def plano_z(W, x, y): n = sg.cross(sg.sub(W[1], W[0]), sg.sub(W[2], W[0])); return W[0][2] - (n[0] * (x - W[0][0]) + n[1] * (y - W[0][1])) / n[2]
def ruedas_pinta(D, ch, to_px, u0):
    """Cara de fuera: llanta con su canal, plato, hueco del buje, tapon rojo y chapa; en el flanco, aros mas claros."""
    for sx in (1, -1):
        for j, d in enumerate(EJES):
            c = ch["rue%d_%d" % (j, sx)]; u = u0 * c["k"]; lw = max(2, round(.009 * u)); q = lambda r, w: to_px(c, Q(sx * 1.4, d + r * math.sin(w), RODA + r * math.cos(w))); o = q(0, 0); aro = lambda r, col, w: D.ellipse((o[0] - r * u, o[1] - r * u, o[0] + r * u, o[1] + r * u), outline=col, width=max(1, int(lw * w)))
            for r, col, w in ((.545, (58, 58, 59), 1.2), (.500, (62, 62, 63), 1.0), (.485, (36, 36, 37), 1.0), (.380, (56, 56, 57), 1.0), (.318, (30, 30, 31), 2.4), (.294, tono(.60), 1.0), (.270, (30, 33, 26), 3.0), (.250, tono(1.14), 1.4), (.172, tono(1.16), 1.6), (.158, tono(.58), 1.8), (.108, tono(.62), 1.4)): aro(r, col, w)
            f0 = (.6, 2.2, 1.3, .2)[j]
            for w in (f0, f0 + 2.1): a = q(.078, w); g = .013 * u; D.ellipse((a[0] - g, a[1] - g, a[0] + g, a[1] + g), fill=(176, 40, 34))
            a, b = q(.036, f0 + 1.0), q(.036, f0 + 1.0 + math.pi); D.line([a, b], fill=(196, 196, 190), width=int(.026 * u))
