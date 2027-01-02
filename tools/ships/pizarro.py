"""VCI Pizarro, fase I (Ejercito de Tierra), para tools/shipgen.py.

Modelo nuevo, hecho de cero: sustituye la malla del Warrior de la plantilla y conserva su esqueleto y sus animaciones.
Todo se da en metros: x (+ = izquierda del vehiculo), d = distancia al eje de giro de la torre (negativo hacia el frente) y h = altura
sobre el suelo. T(x, d, h) da los puntos de la torre, medidos desde el eje del canon y la base de la torre. Q lo pasa a unidades: 36,5
por metro, como los demas carros del mod, con el eje de la torre justo sobre el hueso que la hace girar.

Medidas: siete fotos de Pizarro espanoles resueltas a la vez (error medio de 1 a 2 cm). La escala sale de dos planos acotados del manual:
  la torre (boca a 3,208 m del eje, 2,148 m de ancho, canon 0,291 m sobre la base) y el rodaje (3,99 m entre la primera y la ultima rueda).
Forma: casco (CANTO, ONDA), placas reactivas del glacis (PLACAS), tapa del motor, puesto del conductor, cables y puerta de la izquierda,
  cofre, rejilla y herramientas de la derecha, cajas y porton de la popa, rodaje (siete ruedas, motriz, tensora, rodillos y cadena de
  eslabones) y torre (cunas y bloques reactivos, visores, escotillas, lanzafumigenos, cofres y canon).
Pintura: verde liso, marcas del 240 del RIMZ 31 y bandera en la antena izquierda, como la llevan los de Letonia. El dibujo de las placas esta copiado de la foto llevada a su plano (losetas de 20 x 46 cm)."""
import math, random
from PIL import Image, ImageDraw, ImageFont
import shipgen as sg

M, EJE, SUELO = 36.5, 30.8, 5.5                          # unidades por metro (como los demas carros del mod), hueso de la torre y suelo
XT, HB = -.344, 1.786                                    # eje de la torre (va a la derecha del centro) y altura de su base
X0 = 4.7 - XT * M
BODY, TURRET, GUN, REACH = "tank_bone_body", "tank_bone_turret", "tank_bone_gun", "tank_bone_reach"
def Q(x, d, h): return (X0 + x * M, EJE + d * M, SUELO + h * M)
def m3(p): return ((p[0] - X0) / M, (p[1] - EJE) / M, (p[2] - SUELO) / M)
def T(x, d, h): return (XT + x, d, HB + h)               # punto de la torre: x desde el eje del canon, d desde el eje de giro, h desde la base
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
    if l > 1e-9 and abs(sg.dot(sg.sub(D, A), n)) / l > .003: cara(s, [A, B, C], kind, c, chart); cara(s, [A, C, D], kind, c, chart)
    else: cara(s, [A, B, C, D], kind, c, chart)
def extr(s, prof, x0, x1, kind, lado=None, kinds=None, charts=None, f=None):
    """Perfil convexo (d, h) extruido a lo ancho. lado: tipo de las tapas; kinds y charts: por cara. f: cambio de coordenadas (T para la torre)."""
    f = f or (lambda *p: p); n = len(prof); c = f((x0 + x1) / 2, sum(p[0] for p in prof) / n, sum(p[1] for p in prof) / n)
    for i in range(n):
        k = (kinds or {}).get(i, kind)
        if k: a, b = prof[i], prof[(i + 1) % n]; cara(s, [f(x0, *a), f(x1, *a), f(x1, *b), f(x0, *b)], k, c, (charts or {}).get(i))
    for x in (x0, x1): (lado or kind) and cara(s, [f(x, *p) for p in prof], lado or kind, c, (charts or {}).get("l%d" % (x > (x0 + x1) / 2)))
def caja(s, x0, x1, d0, d1, h0, h1, kind, f=None, **k): extr(s, [(d0, h0), (d1, h0), (d1, h1), (d0, h1)], x0, x1, kind, f=f, **k)
def tubo(s, a, b, r, kind, seg=8, r1=None, tapas=True, chart=None):
    ax = sg.norm(sg.sub(b, a)); u = sg.norm(sg.cross(ax, (0, 0, 1) if abs(ax[2]) < .9 else (1, 0, 0))); v = sg.cross(ax, u); r1 = r if r1 is None else r1; c = med([a, b])
    A, B = [[tuple(p[i] + g * (math.cos(w) * u[i] + math.sin(w) * v[i]) for i in range(3)) for w in (2 * math.pi * k / seg for k in range(seg))] for p, g in ((a, r), (b, r1))]
    for k in range(seg): cuad(s, A[k], A[(k + 1) % seg], B[(k + 1) % seg], B[k], kind, c, chart)
    if tapas: r > .004 and cara(s, A, kind, c); r1 > .004 and cara(s, B, kind, c)
def tubos(s, L, r, kind, seg=6, chart=None):
    for a, b in zip(L, L[1:]): tubo(s, a, b, r, kind, seg, None, False, chart)
def asa(s, a, b, v, g=.010, kind="verde2"): A, B = sg.add(a, v), sg.add(b, v); tubos(s, [a, A, B, b], g, kind, 5)
def interp(L, x):
    for a, b in zip(L, L[1:]):
        if x <= b[0]: return a[1] + (b[1] - a[1]) * max(0, x - a[0]) / (b[0] - a[0])
    return L[-1][1]

# ----------------------------------------------------------------------------- casco
AN, FA = 1.40, 1.47                                      # semiancho del costado y de los faldones
CANTO = {1: [(-3.45, 1.200), (-2.77, 1.402), (-2.29, 1.550), (-1.80, 1.672), (-1.46, 1.740), (-1.15, 1.778), (-.24, 1.788), (2.55, 1.788)],         # canto alto del costado, por lado
         -1: [(-3.45, 1.205), (-2.81, 1.425), (-2.29, 1.590), (-1.62, 1.772), (-1.10, 1.788), (2.55, 1.775)]}
ONDA = [(-3.42, .883), (-3.18, .832), (-2.95, .797), (-2.71, .785), (-2.38, .808), (-2.06, .857), (-1.73, .892), (-1.39, .862), (-1.20, .822), (-1.0, .796), (-.72, .815), (-.39, .886), (-.16, .899), (.11, .862), (.32, .822), (.53, .803), (.75, .815), (.95, .852), (1.34, .904), (2.0, .915), (2.13, .960), (2.28, 1.028), (2.57, 1.033)]
PLETINAS = [(-3.40, -2.76), (-2.49, -1.85), (-1.68, -1.165), (-.92, -.27), (-.02, .40), (.66, 1.30), (1.42, 1.99), (2.23, 2.52)]
def G(x, v, o=0.0): return (x, -3.478 + .958 * v - .287 * o, 1.193 + .287 * v + .958 * o)          # punto de las placas del glacis: v por la pendiente, o hacia fuera
PLACAS = [(-.90, .86, .08, .575), (-1.00, 1.03, .580, .995), (-1.00, 1.03, 1.0, 1.375), (-.78, .10, 1.382, 1.665), (1.035, 1.225, .72, 1.90), (-1.33, -1.025, .93, 1.35), (-1.33, -1.025, 1.355, 1.795), (-1.33, -1.025, 1.80, 2.15)]
def casco(s):
    # barcaza, frontal bajo y panza
    F = [(-3.745, 1.144), (-3.700, 1.105), (-3.066, .440)]; c = (0, -1, .9)
    cara(s, [(-.915, -3.48, 1.140), (.915, -3.48, 1.140), (.915, *F[0]), (-.915, *F[0])], "verde", c); cara(s, [(-.915, *F[0]), (.915, *F[0]), (.915, *F[1]), (-.915, *F[1])], "verde", c)
    [cara(s, [(q * .915, -3.48, 1.10), (q * .915, -3.48, 1.140), (q * .915, *F[0]), (q * .915, *F[1])], "verde2", (0, -3.5, 1.1)) for q in (1, -1)]
    e = lambda x, h: (x, -3.700 + (1.105 - h) * .953, h)
    cara(s, [e(-.915, 1.105), e(.915, 1.105), e(.915, .44), e(-.915, .44)], "frente", c, "frente")
    for sx in (1, -1):
        cara(s, [e(sx * .44, .44), e(sx * .915, .44), (sx * .915, -2.985, .355), (sx * .68, -2.985, .355)], "bajo", c); cara(s, [(sx * .44, -3.066, .44), (sx * .68, -2.985, .355), (sx * .68, 2.5, .355), (sx * .44, 2.5, .44)], "bajo", c)
        cara(s, [(sx * .68, -2.985, .355), (sx * .915, -2.985, .355), (sx * .915, 2.5, .355), (sx * .68, 2.5, .355)], "bajo", c); cara(s, [(sx * .915, *p) for p in ((-3.48, 1.14), (-3.70, 1.105), (-3.066, .44), (-2.985, .355), (2.5, .355), (2.55, 1.14))], "bajo", c)
        cara(s, [(sx * .915, -3.45, 1.125), (sx * FA, -3.45, 1.125), (sx * FA, 2.55, 1.125), (sx * .915, 2.55, 1.125)], "bajo", (sx * 1.2, 0, 2))                                  # suelo del saliente
        extr(s, [(-3.0, .865), (-3.40, .865), (-3.50, .825), (-3.55, .75), (-3.55, .66), (-3.50, .58), (-3.40, .515), (-3.0, .40)], sx * .62, sx * .925, "frente2", charts={i: "bol%d" % sx for i in range(1, 7)})               # carter del mando final
        costado(s, sx); aleta(s, sx); faldon(s, sx); rodaje(s, sx); faro(s, sx); trasera(s, sx)
        # argolla de remolque delantera, con su bulon
        x = sx * .79; extr(s, [(-3.62, 1.10), (-3.70, 1.12), (-3.79, 1.05), (-3.80, .985), (-3.72, .955), (-3.60, .99)], x - .035, x + .035, "verde2"); tubo(s, (x - .085, -3.735, 1.027), (x + .085, -3.735, 1.027), .028, "metal", 8)
        A = [(x + sx * a, -3.755, h) for a, h in ((-.050, 1.03), (-.058, .93), (-.03, .865), (.03, .855), (.055, .90))]; tubos(s, A, .022, "verde2", 6)
    cara(s, [(-.44, -3.066, .44), (.44, -3.066, .44), (.44, 2.5, .44), (-.44, 2.5, .44)], "bajo", c)
    # techo entre los dos cantos: glacis base (bajo las placas) y techo plano
    z = lambda d: min(interp(CANTO[1], d), interp(CANTO[-1], d)) - .060; st = sorted({-3.48, -2.79, -2.29, -1.70, -1.40, -1.12})
    for a, b in zip(st, st[1:]): cara(s, [(-1.33, a, z(max(a, -3.45))), (1.33, a, z(max(a, -3.45))), (1.33, b, z(b) if b > -1.2 else z(b)), (-1.33, b, z(b))], "glacis", c, "glacis")
    cara(s, [(-1.33, -1.12, z(-1.12)), (1.33, -1.12, z(-1.12)), (1.33, -1.12, 1.765), (-1.33, -1.12, 1.765)], "verde", c); cara(s, [(-1.33, -1.12, 1.765), (1.33, -1.12, 1.765), (1.33, 2.55, 1.765), (-1.33, 2.55, 1.765)], "techo", c, "techo")
    placas(s); capo_motor(s); conductor(s); techo(s); izquierda(s); derecha(s); popa(s)
def costado(s, sx):
    C = CANTO[sx]; c = (0, 0, 1.4); sec = lambda d, t: [(sx * AN, d, 1.12), (sx * AN, d, t - .062), (sx * (AN - .018), d, t - .022), (sx * (AN - .055), d, t), (sx * 1.33, d, t - .004), (sx * 1.33, d, t - .22)]
    KI = ("costado", "canto", "canto", "canto", "verde")
    for (d0, t0), (d1, t1) in zip(C, C[1:]):
        A, B = sec(d0, t0), sec(d1, t1)
        for i in range(5): cuad(s, A[i], A[i + 1], B[i + 1], B[i], KI[i], c if i < 4 else (sx * 1.38, d0, 1.5), "%s_%d" % (("cos", "can", "can", "can", "cin")[i], sx))
    [cara(s, [sec(*e)[0], *sec(*e)[1:5], (sx * 1.33, e[0], 1.12)], "verde", c) for e in (C[0], C[-1])]
def aleta(s, sx):
    p = lambda x, d, h: (sx * x, d, h); c = p(1.2, -3.5, 1.0)
    R = [(.918, -3.690), (1.36, -3.690), (1.435, -3.665), (1.472, -3.60), (1.474, -3.425)]; ALTO = [1.128, 1.128, 1.128, 1.126, 1.126]; BAJO = [.850, .828, .818, .815, .884]; EX = [0, .035, .030, .014, 0]     # el faldon delantero se abre hacia abajo
    for i in range(4):
        a, b = R[i], R[i + 1]; cuad(s, p(*a, ALTO[i]), p(*b, ALTO[i + 1]), p(b[0] + EX[i + 1], b[1], BAJO[i + 1]), p(a[0] + EX[i], a[1], BAJO[i]), "aleta", c, "ale_%d" % sx if i < 2 else "alf_%d" % sx)
        cuad(s, p(a[0] - .01, a[1] + .02, ALTO[i]), p(b[0] - .02, b[1] + .015, ALTO[i + 1]), p(b[0] + EX[i + 1] - .02, b[1] + .015, BAJO[i + 1]), p(a[0] + EX[i] - .01, a[1] + .02, BAJO[i]), "bajo", p(1.5, -4, 1.0)); cuad(s, p(a[0] + EX[i], a[1], BAJO[i]), p(b[0] + EX[i + 1], b[1], BAJO[i + 1]), p(b[0] + EX[i + 1] - .02, b[1] + .015, BAJO[i + 1]), p(a[0] + EX[i] - .01, a[1] + .02, BAJO[i]), "bajo", p(1.2, -3.6, 2))
    cara(s, [p(.895, -3.692, 1.132), p(1.36, -3.692, 1.130), p(1.435, -3.665, 1.130), p(1.472, -3.60, 1.130), p(1.474, -3.42, 1.130), p(.895, -3.42, 1.146)], "verde", c)
    [cara(s, [p(.917, -3.690, 1.128), p(.917, -3.42, 1.128), p(.917, -3.42, .87), p(.917, -3.690, .850)], "bajo", p(e, -3.5, 1.0)) for e in (.5, 1.3)]                                       # canto de dentro
    extr(s, [(-3.62, 1.13), (-3.40, 1.13), (-3.30, 1.225), (-3.46, 1.195)], sx * .915, sx * 1.33, "verde")                                                                # arranque del costado sobre la aleta
def faldon(s, sx):
    x = sx * FA; xi = sx * (FA - .018)
    for (d0, a), (d1, b) in zip(ONDA, ONDA[1:]):
        cara(s, [(x, d0, 1.126), (x, d1, 1.126), (x, d1, b), (x, d0, a)], "faldon", (0, d0, 1), "fal_%d" % sx); cara(s, [(xi, d0, 1.12), (xi, d1, 1.12), (xi, d1, b), (xi, d0, a)], "bajo", (sx * 2, d0, 1)); cara(s, [(x, d0, a), (x, d1, b), (xi, d1, b), (xi, d0, a)], "bajo", (x, d0, 2))
    cara(s, [(x, -3.425, 1.126), (x, 2.57, 1.126), (sx * AN, 2.57, 1.150), (sx * AN, -3.425, 1.150)], "verde", (0, 0, 0)); cara(s, [(x, 2.57, 1.126), (xi, 2.57, 1.126), (xi, 2.57, 1.033), (x, 2.57, 1.033)], "verde2", (0, 0, 1))
    tubo(s, (sx * 1.468, -3.47, 1.165), (sx * 1.468, 2.47, 1.170), .026, "verde2", 8)                                                                                     # tubo a lo largo del costado y sus bridas
    for d in (-2.62, -1.86, -1.02, -.26, .55, 1.34, 2.10, 2.42): caja(s, sx * 1.405, sx * 1.49, d - .05, d + .05, 1.166, 1.206, "verde2"); caja(s, sx * 1.488, sx * 1.503, d - .02, d + .02, 1.150, 1.206, "verde2")
    for d in (-1.75, -.14, 1.36):                                                                                                                                          # bisagras entre planchas
        for h in (1.035, .925): caja(s, x, x + sx * .024, d - .045, d + .045, h - .018, h + .018, "verde2")
    for h in (1.06, .93): caja(s, sx * 1.468, sx * 1.500, -3.47, -3.385, h - .02, h + .02, "verde2")

def faro(s, sx):
    p = lambda x, d, h: (sx * x, d, h)
    tubo(s, p(1.165, -3.52, 1.298), p(1.165, -3.60, 1.298), .070, "verde2", 14, .098); tubo(s, p(1.165, -3.60, 1.298), p(1.165, -3.655, 1.298), .098, "verde2", 16); tubo(s, p(1.165, -3.655, 1.298), p(1.165, -3.664, 1.298), .082, "faro", 16, .070)
    caja(s, sx * 1.12, sx * 1.21, -3.60, -3.50, 1.17, 1.22, "verde2"); extr(s, [(-3.66, 1.385), (-3.52, 1.385), (-3.52, 1.425), (-3.64, 1.425)], sx * 1.11, sx * 1.22, "oscuro")          # tapa del faro de guerra
    J = [p(1.045, -3.70, 1.15), p(1.045, -3.72, 1.43), p(1.10, -3.72, 1.455), p(1.24, -3.72, 1.455), p(1.295, -3.72, 1.43), p(1.315, -3.70, 1.15)]; tubos(s, J, .013, "verde2", 6); tubos(s, [p(1.045, -3.72, 1.42), p(1.045, -3.45, 1.36), p(1.045, -3.42, 1.20)], .012, "verde2", 5); tubos(s, [p(1.295, -3.72, 1.42), p(1.36, -3.44, 1.36), p(1.36, -3.40, 1.19)], .012, "verde2", 5)
    tubo(s, p(1.262, -3.585, 1.20), p(1.262, -3.585, 1.285), .038, "verde2", 8); tubo(s, p(1.262, -3.585, 1.285), p(1.262, -3.585, 1.365), .036, "naranja", 10)
    # retrovisor abatido
    R = [(1.425, -3.36 + .17 * math.cos(w) - .02 * math.sin(w), 1.262 + .062 * math.sin(w) + .02 * math.cos(w)) for w in (2 * math.pi * k / 12 for k in range(12))]; c = p(1.40, -3.36, 1.262)
    cara(s, [p(*r) for r in R], "espejo", c, "esp_%d" % sx); cara(s, [p(a - .035, b, h) for a, b, h in R], "bajo", p(1.5, -3.36, 1.262))
    for a, b in zip(R, R[1:] + R[:1]): cara(s, [p(*a), p(*b), p(b[0] - .035, *b[1:]), p(a[0] - .035, *a[1:])], "goma", c)
    tubos(s, [p(1.36, -3.52, 1.21), p(1.39, -3.40, 1.265)], .014, "verde2", 5)

def placas(s):
    """Blindaje reactivo del glacis: placas a escala, con el canto a la vista."""
    for i, (a, b, v0, v1) in enumerate(PLACAS):
        g = .055 if i != 3 else .050; T_ = [G(a, v0), G(b, v0), G(b, v1), G(a, v1)]; B_ = [G(a, v0, -g), G(b, v0, -g), G(b, v1, -g), G(a, v1, -g)]; c = med(T_ + B_)
        cara(s, T_, "era", c, "era")
        for k in range(4): j = (k + 1) % 4; cara(s, [T_[k], T_[j], B_[j], B_[k]], "era_canto" if k else "era_sombra", c)
    e = lambda x, h, o=0: (x, -3.700 + (1.105 - h) * .953 - .70 * o, h - .72 * o)                                                                                                # tres placas bajo el pico
    for x0, x1 in ((-.612, -.215), (-.207, .200), (.208, .612)):
        P = [e(x0 - (.0 if x0 < -.5 else 0), 1.112, .045), e(x1, 1.112, .045), e(x1 + (.03 if x1 > .5 else 0), .962, .045), e(x0 + (.03 if x0 < -.5 else 0), .962, .045)]; R = [e(p[0], h, -.01) for p, h in zip(P, (1.112, 1.112, .962, .962))]; c = med(P + R)
        cara(s, P, "era_pico", c, "pico"); [cara(s, [P[k], P[(k + 1) % 4], R[(k + 1) % 4], R[k]], "era_canto", c) for k in range(4)]
    for x, v in ((-.92, .20), (-.92, .40), (-.90, 1.45), (-.90, 1.58)):                                                                                                       # soportes de las tapas del motor, en los huecos de la derecha
        a = [G(x + .10, v), G(x - .26, v + .03), G(x - .26, v + .09), G(x + .10, v + .06)]; b = [G(*q) for q in ((x + .10, v, .045), (x - .26, v + .03, .02), (x - .26, v + .09, .02), (x + .10, v + .06, .045))]; c = med(a + b)
        cara(s, b, "verde2", c); [cara(s, [a[k], a[(k + 1) % 4], b[(k + 1) % 4], b[k]], "verde2", c) for k in range(4)]
def capo_motor(s):
    """Tapa de la toma de aire, delante de la torre: cara inclinada y techo hasta la torre."""
    A = [(.10, -1.905, 1.655), (-.93, -1.905, 1.655)]; B = [(.02, -1.79, 1.800), (-1.03, -1.79, 1.800)]; C = [(.0, -1.10, 1.818), (-1.06, -1.10, 1.818)]; c = (-.5, -1.4, 1.65); D = [(.0, -1.10, 1.70), (-1.06, -1.10, 1.70)]
    cara(s, [A[0], A[1], B[1], B[0]], "capo", c, "capo"); cara(s, [B[0], B[1], C[1], C[0]], "techo2", c, "capo2"); cara(s, [C[0], C[1], D[1], D[0]], "verde2", c)
    for k in (0, 1): e = [(A[k][0], -1.70, 1.60), (C[k][0], -1.10, 1.70)]; cuad(s, A[k], B[k], C[k], (C[k][0], -1.10, 1.70), "verde2", c)
def conductor(s):
    z = 1.80; tubo(s, (.62, -1.36, 1.70), (.62, -1.36, 1.815), .37, "verde2", 22); tubo(s, (.62, -1.36, 1.815), (.62, -1.36, 1.845), .33, "escotilla", 22)
    tubos(s, [(.98, -1.12, 1.80), (.98, -1.20, 1.88), (.62, -1.30, 1.875)], .022, "verde2", 6); tubo(s, (.86, -1.08, 1.835), (1.12, -1.08, 1.835), .034, "verde2", 8)
    for x, d, y, w in ((.62, -1.79, 0, .155), (.27, -1.70, .45, .095), (.97, -1.70, -.45, .11)):                                                                                   # tres periscopios
        cy, sy = math.cos(y), math.sin(y); f = lambda a, b, h, x=x, d=d, cy=cy, sy=sy: (x + a * cy + b * sy, d - a * sy + b * cy, h); caja(s, -w, w, -.075, .09, 1.60, 1.768, "verde2", f=f)
        P = [f(a, -.078, h) for a, h in ((-w + .022, 1.660), (w - .022, 1.660), (w - .022, 1.745), (-w + .022, 1.745))]; cara(s, P, "cristal", f(0, .05, 1.7))
    caja(s, .10, 1.12, -1.80, -1.64, 1.56, 1.630, "verde2")
def periscopio(s, x, d, y, w, h0, h1, f=lambda *p: p, k="verde2"):
    cy, sy = math.cos(y), math.sin(y); g = lambda a, b, h: f(x + a * cy + b * sy, d - a * sy + b * cy, h); caja(s, -w, w, -.05, .05, h0, h1, k, f=g); cara(s, [g(a, -.053, h) for a, h in ((-w + .014, h0 + .4 * (h1 - h0)), (w - .014, h0 + .4 * (h1 - h0)), (w - .014, h1 - .012), (-w + .014, h1 - .012))], "cristal", g(0, .03, (h0 + h1) / 2))
def techo(s):
    # cupula trasera de la izquierda, con su corona de periscopios, y tapa plana de la derecha
    c = (.66, 1.68); z = 1.765; tubo(s, (*c, z), (*c, z + .085), .46, "verde2", 24, .43); tubo(s, (*c, z + .085), (*c, z + .175), .34, "verde2", 20, .33); tubo(s, (*c, z + .175), (*c, z + .195), .35, "escotilla", 22)
    for k in range(7): w = -.95 + k * .62; periscopio(s, c[0] + .385 * math.sin(w), c[1] - .385 * math.cos(w), -w, .085, z + .08, z + .180)
    tubo(s, (c[0] - .22, c[1] + .16, z + .225), (c[0] + .24, c[1] + .16, z + .225), .030, "verde2", 8); [caja(s, c[0] + a, c[0] + a + .05, c[1] + .02, c[1] + .22, z + .19, z + .235, "verde2") for a in (-.20, .16)]
    tubo(s, (-.70, 1.70, z), (-.70, 1.70, z + .030), .40, "verde2", 22); tubo(s, (-.70, 1.70, z + .030), (-.70, 1.70, z + .050), .34, "escotilla", 22); asa(s, (-.80, 1.55, z + .05), (-.60, 1.55, z + .05), (0, 0, .04))
    for sx in (1, -1):
        for d in (-.55, 1.0, 2.38): caja(s, sx * 1.20, sx * 1.23, d - .055, d + .055, z, z + .085, "verde2")                                                                             # cancamos
        asa(s, (sx * 1.10, .55, z), (sx * 1.10, .75, z), (0, 0, .05)); asa(s, (sx * .55, 2.42, z), (sx * .75, 2.42, z), (0, 0, .06))
    caja(s, -.12, .10, 1.45, 1.95, z, z + .035, "verde2"); caja(s, .95, 1.20, -.45, .10, z, z + .022, "verde2"); tubo(s, (1.13, .32, z), (1.13, .32, z + .05), .06, "verde2", 10)

CABLE_A = [(-2.30, 1.525), (-2.04, 1.580), (-1.71, 1.640), (-1.48, 1.668), (-1.01, 1.682), (-.77, 1.700), (-.47, 1.728), (-.06, 1.730), (.52, 1.715), (.99, 1.700), (1.47, 1.715), (2.09, 1.700)]
CABLE_B = [(-2.20, 1.315), (-1.88, 1.370), (-1.63, 1.440), (-1.46, 1.500), (-1.21, 1.590), (-.86, 1.660), (-.47, 1.690), (-.06, 1.695), (.26, 1.670), (.75, 1.625), (1.25, 1.628), (1.62, 1.628), (2.04, 1.545)]
def ojal(s, d, h, dd, dh):
    """Ojal del cable: casquillo y anilla alargada, tumbado sobre el costado."""
    l = math.hypot(dd, dh); u = (dd / l, dh / l); v = (-u[1], u[0]); p = lambda a, b: (1.452, d + u[0] * a + v[0] * b, h + u[1] * a + v[1] * b)
    tubo(s, p(-.06, 0), p(.06, 0), .030, "ojal", 9, .040); tubo(s, p(.06, 0), p(.13, 0), .040, "ojal", 9, .034); m = 18; e = lambda k, q: p(.215 + (.118 + q) * math.cos(2 * math.pi * k / m), (.055 + q) * math.sin(2 * math.pi * k / m))
    for k in range(m):                                                                          # anilla: cara de fuera, dos chaflanes y el canto del hueco
        A = [(-.030, .0), (-.026, .022), (-.008, .032), (.012, .032), (.028, .022), (.032, .0)]; c = e(k + .5, 0)
        for (q0, x0), (q1, x1) in zip(A, A[1:] + A[:1]): cuad(s, sg.add(e(k, q0), (x0, 0, 0)), sg.add(e(k + 1, q0), (x0, 0, 0)), sg.add(e(k + 1, q1), (x1, 0, 0)), sg.add(e(k, q1), (x1, 0, 0)), "ojal", sg.add(c, (.008, 0, 0)))
def izquierda(s):
    x = 1.440
    for C in (CABLE_A, CABLE_B): tubos(s, [(x, *p) for p in C], .019, "cable", 6, "cable")
    ojal(s, -2.30, 1.525, -.62, -.24); ojal(s, -2.20, 1.315, -.80, -.12); ojal(s, 2.09, 1.700, .8, .0); ojal(s, 2.04, 1.545, .8, -.10)
    for d, h in ((-1.46, 1.670), (-.90, 1.690), (-.46, 1.728), (-.05, 1.730), (.55, 1.714), (.98, 1.700), (1.48, 1.715)): caja(s, 1.40, 1.466, d - .012, d + .012, h - .035, h + .028, "verde2")
    for d, h in ((-1.88, 1.370), (-1.18, 1.597), (.78, 1.624), (1.25, 1.628), (1.62, 1.628)): caja(s, 1.40, 1.466, d - .012, d + .012, h - .035, h + .028, "verde2")
    r = .05; L = [(-.735, 1.235), (.27, 1.235), (.31, 1.275), (.31, 1.555), (.27, 1.595), (-.70, 1.595), (-.735, 1.575)]; c = (1.35, -.2, 1.4); cara(s, [(1.418, *p) for p in L], "puerta", c, "puerta"); [cara(s, [(1.418, *a), (1.418, *b), (1.398, *b), (1.398, *a)], "puerta", c) for a, b in zip(L, L[1:] + L[:1])]
    for h in (1.262, 1.565): caja(s, 1.40, 1.436, -.85, -.62, h - .020, h + .020, "verde2"); tubo(s, (1.43, -.76, h - .03), (1.43, -.76, h + .03), .018, "verde2", 7)
    tubo(s, (1.40, .385, 1.415), (1.455, .385, 1.415), .026, "verde2", 8); tubo(s, (1.435, .385, 1.36), (1.435, .385, 1.45), .012, "metal", 6)
    tubo(s, (1.40, -1.55, 1.550), (1.436, -1.55, 1.550), .058, "verde2", 12); caja(s, 1.43, 1.462, -1.565, -1.535, 1.49, 1.61, "verde2"); caja(s, 1.398, 1.412, -3.01, -2.70, 1.205, 1.275, "placa_m")

REJ = [(-.49, 1.245), (-.49, 1.665), (-1.43, 1.672), (-2.075, 1.512), (-2.075, 1.238)]
def derecha(s):
    # cofre de chapa nervada
    x0, x1 = -1.40, -1.535; P = [(-.53, 1.250), (.87, 1.250), (.87, 1.815), (-.53, 1.815)]; c = (-1.45, .2, 1.5)
    H = [1.250, 1.415, 1.432, 1.449, 1.535, 1.552, 1.569, 1.675, 1.692, 1.709, 1.815]; X = [x1, x1, x1 - .014, x1, x1, x1 - .014, x1, x1, x1 - .014, x1, x1]
    for i in range(10): cara(s, [(X[i], -.53, H[i]), (X[i], .87, H[i]), (X[i + 1], .87, H[i + 1]), (X[i + 1], -.53, H[i + 1])], "cofre", (-1.0, .2, (H[i] + H[i + 1]) / 2), "cofre")
    for (a, b) in zip(P, P[1:] + P[:1]): cara(s, [(x0, *a), (x1, *a), (x1, *b), (x0, *b)], "verde", c)
    caja(s, -1.40, -1.43, -.60, -.545, 1.22, 1.74, "verde2"); [caja(s, -1.40, -1.55, -.575, -.545, h - .02, h + .02, "verde2") for h in (1.40, 1.66)]
    # rejilla de los radiadores: marco y lamas
    c = (-1.3, -1.2, 1.45); g = .055; I = [(-.545, 1.298), (-.545, 1.617), (-1.418, 1.622), (-2.018, 1.474), (-2.018, 1.291)]; X_, Y_ = -1.402, -1.422
    for i in range(5): j = (i + 1) % 5; cara(s, [(Y_, *REJ[i]), (Y_, *REJ[j]), (Y_, *I[j]), (Y_, *I[i])], "marco", c, "marco"); cara(s, [(Y_, *REJ[i]), (Y_, *REJ[j]), (X_, *REJ[j]), (X_, *REJ[i])], "marco", c); cara(s, [(Y_, *I[i]), (Y_, *I[j]), (X_ - .002, *I[j]), (X_ - .002, *I[i])], "bajo", (-1.41, *[2 * m - g_ for m, g_ in zip(med([(0, *I[i]), (0, *I[j])])[1:], (-1.25, 1.45))]))
    cara(s, [(X_ - .003, *p) for p in I], "rejilla", (-1.0, -1.2, 1.45), "rejilla")
    # herramientas y soportes de la parte de atras
    for h in (1.375, 1.515): tubo(s, (-1.445, 1.45, h), (-1.445, 2.12, h), .018, "madera" if h < 1.45 else "verde2", 6); caja(s, -1.42, -1.47, 2.06, 2.20, h - .04, h + .04, "verde2")
    for d in (1.42, 1.78): caja(s, -1.40, -1.465, d - .025, d + .025, 1.32, 1.60, "verde2")
    for d, h in ((2.37, 1.32), (1.37, 1.70), (1.59, 1.655), (2.09, 1.62)): caja(s, -1.40, -1.44, d - .03, d + .03, h - .05, h + .05, "verde2")

def bidon(s, x, d, h0):
    caja(s, x - .17, x + .17, d, d + .16, h0, h0 + .40, "bidon", charts={1: "bidon"}); extr(s, [(d + .02, h0 + .40), (d + .14, h0 + .40), (d + .12, h0 + .45), (d + .04, h0 + .45)], x - .14, x + .10, "bidon"); tubo(s, (x + .12, d + .08, h0 + .40), (x + .15, d + .08, h0 + .46), .026, "bidon", 7)
    for z in (h0 + .10, h0 + .24): caja(s, x - .19, x + .19, d - .01, d + .175, z, z + .025, "verde2")
def trasera(s, sx):
    p = lambda x, d, h: (sx * x, d, h)
    if sx > 0:
        extr(s, [(2.55, .905), (2.55, 1.782), (3.15, 1.782), (3.165, 1.25), (2.86, .965)], .62, AN, "verde", lado="caja_l", kinds={0: "bajo", 1: "techo2", 2: "caja_t"}, charts={2: "cajat_1"}); caja(s, .68, 1.34, 2.60, 3.10, 1.782, 1.800, "verde2")
        tubos(s, [(1.10, 3.180, 1.79), (1.06, 3.190, 1.66), (.95, 3.195, 1.54), (.80, 3.195, 1.46), (.67, 3.190, 1.42), (.590, 3.150, 1.42), (.585, 3.00, 1.46), (.585, 2.85, 1.55), (.585, 2.70, 1.68), (.60, 2.60, 1.80)], .024, "manguera", 8)
    else:
        extr(s, [(2.55, 1.24), (2.55, 1.745), (3.13, 1.745), (3.13, 1.24)], -.60, -1.12, "verde", lado="caja_l", kinds={0: "bajo", 1: "techo2", 2: "caja_t"}, charts={2: "cajat_-1"}); caja(s, -.66, -1.06, 2.60, 3.08, 1.745, 1.762, "verde2")
        extr(s, [(2.55, .905), (2.55, 1.270), (3.15, 1.270), (3.15, 1.17), (2.86, .965)], -.60, -AN, "verde", lado="caja_l", kinds={0: "bajo", 1: "pisa"}); bidon(s, -.84, 3.135, 1.28); tubo(s, (-1.13, 2.62, 1.50), (-1.17, 2.62, 1.50), .085, "oscuro", 12)
    # piloto y argolla de remolque
    caja(s, sx * 1.17, sx * 1.39, 3.15, 3.185, 1.185, 1.245, "piloto", charts={1: "pil_%d" % sx})
    x = sx * .72; caja(s, x - .04, x + .04, 2.55, 2.68, .60, .74, "verde2"); A = [(x + .065 * math.cos(w), 2.70, .63 + .075 * math.sin(w)) for w in (math.pi * k / 4 for k in range(9))]; tubos(s, A, .020, "verde2", 6)
def popa(s):
    c = (0, 1, 1); cara(s, [(-1.33, 2.55, 1.125), (1.33, 2.55, 1.125), (1.33, 2.55, 1.765), (-1.33, 2.55, 1.765)], "verde", c); cara(s, [(-.915, 2.55, 1.13), (.915, 2.55, 1.13), (.915, 2.50, .44), (-.915, 2.50, .44)], "verde", c); [cara(s, [(q * .44, 2.50, .44), (q * .915, 2.50, .44), (q * .915, 2.5, .355), (q * .68, 2.5, .355)], "bajo", c) for q in (1, -1)]
    P = [(-.56, 1.66), (-.50, 1.72), (.50, 1.72), (.56, 1.66), (.56, .74), (.42, .58), (-.42, .58), (-.56, .74)]; c = (0, 2.55, 1.2); cara(s, [(x, 2.625, h) for x, h in P], "porton", c, "porton"); [cara(s, [(a[0], 2.625, a[1]), (b[0], 2.625, b[1]), (b[0], 2.50, b[1]), (a[0], 2.50, a[1])], "verde", c) for a, b in zip(P, P[1:] + P[:1])]
    for h in (1.44, .92): caja(s, -.60, -.30, 2.625, 2.675, h - .045, h + .045, "verde2"); tubo(s, (-.60, 2.66, h - .06), (-.60, 2.66, h + .06), .028, "verde2", 8)                                      # bisagras a la derecha
    caja(s, -.22, .10, 2.625, 2.70, 1.33, 1.58, "verde2"); cara(s, [(-.18, 2.703, 1.44), (.06, 2.703, 1.44), (.06, 2.703, 1.55), (-.18, 2.703, 1.55)], "cristal", (0, 2.6, 1.5)); tubo(s, (.0, 2.625, 1.17), (.0, 2.665, 1.17), .085, "goma", 14)      # visor y tronera
    asa(s, (.38, 2.625, 1.28), (.38, 2.625, 1.10), (0, .05, 0), .013); caja(s, -.50, -.16, 2.62, 2.632, .64, .74, "matricula", charts={1: "matricula"})

# ----------------------------------------------------------------------------- tren de rodaje
RUEDAS = (-2.548, -1.864, -1.213, -.565, .120, .763, 1.442); HR, RR = .375, .292; MOT, TEN = (-3.10, .745), (2.110, .752)
PASO = .152
def lazo():
    C = [(dc + r * math.cos(2 * math.pi * k / 72), hc + r * math.sin(2 * math.pi * k / 72)) for dc, hc, r in ((*MOT, .255), (*TEN, .235), (RUEDAS[0], HR, RR), (RUEDAS[-1], HR, RR)) for k in range(72)]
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
    return out                                           # sentido antihorario: el exterior queda a la derecha del avance
def rodaje(s, sx):
    """Cadena de eslabones con dos zapatas de goma y bordes salientes; siete ruedas dobles, rueda motriz delante, tensora detras y rodillos."""
    N = lazo(); n = len(N); A0, A1 = .945, 1.445
    def anillo(d, h, xa, ra, xb, rb, kind, seg, chart=None, dentro=None):
        an = [2 * math.pi * k / seg for k in range(seg)]; p = lambda x, r, a: (sx * x, d + r * math.sin(a), h + r * math.cos(a))
        for k in range(seg):
            a, b = an[k], an[(k + 1) % seg]; m = a + math.pi / seg; c = (sx * ((xa + xb) / 2), d, h) if dentro is None else (sx * ((xa + xb) / 2 - .5), d + dentro * math.sin(m), h + dentro * math.cos(m)); cara(s, [p(xa, ra, a), p(xa, ra, b), p(xb, rb, b), p(xb, rb, a)], kind, c, chart)
    def disco(d, h, x, r, kind, seg, chart=None): cara(s, [(sx * x, d + r * math.sin(2 * math.pi * k / seg), h + r * math.cos(2 * math.pi * k / seg)) for k in range(seg)], kind, (sx * (x - 1), d, h), chart)
    def rueda(d, h, R, j, x, seg=20):
        ch = "rue_%d_%d" % (sx, j); anillo(d, h, x - .32, R, x - .20, R, "goma", 12); anillo(d, h, x - .12, R, x, R, "goma", seg); anillo(d, h, x, R, x + .004, R - .031, "goma", seg, ch, 0)
        anillo(d, h, x + .004, R - .031, x - .085, R - .080, "cuenco", seg, ch, R); anillo(d, h, x - .085, R - .080, x - .100, .055, "plato", seg, ch, 0); anillo(d, h, x - .100, .072, x + .005, .064, "buje", 12); anillo(d, h, x + .005, .064, x + .012, .022, "buje", 12, ch, 0); anillo(d, h, x + .012, .022, x + .035, .016, "buje", 6); disco(d, h, x + .035, .016, "buje", 6)
        [cara(s, [(sx * (x - e), d + R * math.sin(2 * math.pi * k / m), h + R * math.cos(2 * math.pi * k / m)) for k in range(m)], "bajo", (sx * x, d, h)) for e, m in ((.32, 12), (.12, seg))]; cara(s, [(sx * (x - .20), d + R * math.sin(math.pi * k / 6), h + R * math.cos(math.pi * k / 6)) for k in range(12)], "bajo", (sx * (x - .3), d, h))
        for k in range(6): w = math.pi * (k + .5) / 3; tubo(s, (sx * (x + .006), d + .043 * math.sin(w), h + .043 * math.cos(w)), (sx * (x + .018), d + .043 * math.sin(w), h + .043 * math.cos(w)), .011, "hueco", 5)
    for j, d in enumerate(RUEDAS): rueda(d, HR, RR, j, 1.305)
    rueda(*TEN, .225, 7, 1.335, 18)
    for d in RUEDAS: a, b = (d - .30, .60), (d, HR); e = .05; cara(s, [(sx * .955, a[0], a[1] + e), (sx * .955, b[0], b[1] + e), (sx * .955, b[0], b[1] - e), (sx * .955, a[0], a[1] - e)], "bajo2", (0, d, .5)); tubo(s, (sx * .915, *a), (sx * .985, *a), .075, "bajo2", 10)
    for d in (-1.60, -.18, 1.16): tubo(s, (sx * .93, d, .905), (sx * 1.30, d, .905), .095, "goma", 12); disco(d, .905, 1.303, .060, "buje", 10)                                           # rodillos de vuelta
    # rueda motriz: corona dentada, plato y mando final
    D, H = MOT; Z = 11; ch = "mot_%d" % sx; pt = lambda x, r, a: (sx * x, D + r * math.sin(a), H + r * math.cos(a)); x0, x1 = 1.300, 1.342
    for k in range(Z):
        w = 2 * math.pi * k / Z; A = [w + 2 * math.pi / Z * u for u in (-.5, -.25, -.11, .11, .25, .5)]; R = (.214, .214, .260, .260, .214, .214)
        for i in range(5):
            cara(s, [pt(x1, .165, A[i]), pt(x1, .165, A[i + 1]), pt(x1, R[i + 1], A[i + 1]), pt(x1, R[i], A[i])], "motriz", (sx * (x1 - 1), D, H), ch); m = (A[i] + A[i + 1]) / 2; cara(s, [pt(x0, R[i], A[i]), pt(x1, R[i], A[i]), pt(x1, R[i + 1], A[i + 1]), pt(x0, R[i + 1], A[i + 1])], "motriz", pt((x0 + x1) / 2, .15, m))
            cara(s, [pt(x0, .15, A[i]), pt(x0, .15, A[i + 1]), pt(x0, R[i + 1], A[i + 1]), pt(x0, R[i], A[i])], "bajo2", (sx * (x0 + 1), D, H))
    anillo(D, H, 1.00, .19, x0, .19, "bajo2", 16); anillo(D, H, x1, .165, x1 - .055, .128, "motriz", 22, ch, .3); anillo(D, H, x1 - .055, .128, x1 - .055, .06, "motriz", 22, ch, 0); anillo(D, H, x1 - .055, .06, x1 - .030, .052, "motriz", 14); disco(D, H, x1 - .030, .052, "motriz", 14, ch)
    for k in range(10): w = 2 * math.pi * k / 10; tubo(s, pt(x1 - .055, .100, w), pt(x1 - .034, .100, w), .015, "buje", 6)
    # cadena: banda continua y, encima, las piezas de cada eslabon
    def marco(i): a, b = N[i % n], N[(i + 1) % n]; L = math.dist(a, b); T_ = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); return a, T_, (T_[1], -T_[0]), L
    ext = []
    for i in range(n): n0, n1 = marco(i - 1)[2], marco(i)[2]; m = (n0[0] + n1[0], n0[1] + n1[1]); l = math.hypot(*m); ext.append((m[0] / l, m[1] / l))
    E = lambda i, k: (N[i % n][0] + ext[i % n][0] * k, N[i % n][1] + ext[i % n][1] * k)
    for i in range(n):
        a, b, p, q = E(i, .035), E(i + 1, .035), E(i, 0), E(i + 1, 0); cm = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2); cx = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        cara(s, [(sx * A0, *a), (sx * A1, *a), (sx * A1, *b), (sx * A0, *b)], "cadena", (sx * 1.195, *cm)); cara(s, [(sx * A0, *p), (sx * A1, *p), (sx * A1, *q), (sx * A0, *q)], "cadena_int", (sx * 1.195, *cx)); [cara(s, [(sx * z, *a), (sx * z, *b), (sx * z, *q), (sx * z, *p)], "cadena_int", (sx * 1.195, *cm)) for z in (A0, A1)]
        o, T_, V, L = marco(i)
        if cm[1] > .97 and -3.0 < cm[0] < 1.95: continue
        def bloque(xa, xb, u0, u1, v0, v1, kind, k=0.0, caras=(0, 1, 2, 3, 4)):
            g = lambda x, u, v: (sx * x, o[0] + T_[0] * u * L + V[0] * v, o[1] + T_[1] * u * L + V[1] * v); e = k / L
            B, C = [g(xa, u0, v0), g(xb, u0, v0), g(xb, u1, v0), g(xa, u1, v0)], [g(xa + k, u0 + e, v1), g(xb - k, u0 + e, v1), g(xb - k, u1 - e, v1), g(xa + k, u1 - e, v1)]; c = g((xa + xb) / 2, (u0 + u1) / 2, (v0 + v1) / 2); F = [C] + [[B[z], B[(z + 1) % 4], C[(z + 1) % 4], C[z]] for z in range(4)]
            for z in caras: cara(s, F[z], kind, c)
        suelo = cm[1] < .10
        bloque(A1 - .04, A1 + .004, .06, .60, -.005, .045, "conector", .008, (1, 2, 3) if suelo else (0, 1, 2, 3)); suelo or bloque(A0 - .025, A0 + .02, .06, .60, -.005, .045, "conector", .008, (0, 1, 3))
        for xa, xb in ((.985, 1.165), (1.225, 1.405)): bloque(xa, xb, .10, .84, .030, .083, "zapata", .010, (1, 2, 3) if suelo else (0, 1, 2, 3, 4))
        if True:                                                                                                                                       # diente guia, entre los dos discos
            g = lambda x, u, v: (sx * x, o[0] + T_[0] * u * L + V[0] * v, o[1] + T_[1] * u * L + V[1] * v); c = g(1.145, .5, -.03)
            for x in (1.120, 1.170): cara(s, [g(x, .25, 0), g(x, .75, 0), g(x, .62, -.075), g(x, .38, -.075)], "guia", c)
            for u, w in ((.25, .38), (.75, .62)): cara(s, [g(1.120, u, 0), g(1.170, u, 0), g(1.170, w, -.075), g(1.120, w, -.075)], "guia", c)

# ----------------------------------------------------------------------------- torre
HG = .291                                                # altura del eje del canon sobre la base de la torre
def torre(s):
    HUESO[0] = TURRET; tubo(s, T(0, 0, -.06), T(0, 0, .035), .82, "bajo", 28)
    # cuerpo: (d, semiancho derecho, izquierdo, fondo, hombro, semianchos del techo, techo). Plano de la torre, figura 3.3 del manual
    E = [(-.90, .50, .50, .030, .260, .49, .49, .300), (-.312, .934, .976, .030, .560, .870, .930, .585), (-.215, .934, .982, .030, .640, .860, .930, .690), (.44, .905, .930, .032, .650, .850, .880, .700), (1.18, .838, .800, .100, .640, .800, .760, .695)]
    sec = lambda e: [T(-e[1], e[0], e[3]), T(-e[1], e[0], e[4]), T(-e[5], e[0], e[7]), T(e[6], e[0], e[7]), T(e[2], e[0], e[4]), T(e[2], e[0], e[3])]; KI = ("torre_d", "hombro", "techo_t", "hombro", "torre_i", "bajo")
    for a, b in zip(E, E[1:]):
        A, B = sec(a), sec(b); c = T(0, (a[0] + b[0]) / 2, .3)
        for i in range(6): j = (i + 1) % 6; cuad(s, A[i], A[j], B[j], B[i], KI[i], c, "t_" + KI[i] if i != 5 and a[0] > -.9 else None)
    cara(s, sec(E[0]), "bajo", T(0, 0, .3)); cara(s, sec(E[-1]), "verde", T(0, 0, .3), "t_popa")
    for sx in (1, -1): cunas(s, sx); lanzas(s, sx)
    # mantelete entre las dos cunas y caja de los visores
    P = [(-.90, .10), (-1.02, .16), (-1.04, .28), (-.98, .39), (-.86, .470), (-.68, .525), (-.45, .580), (-.22, .630), (-.22, .10)]; extr(s, P, -.150, .150, "mantelete", lado="bajo", f=T)
    tubo(s, T(.215, -1.0, HG), T(.215, -1.135, HG), .042, "hueco", 10); tubo(s, T(.215, -1.0, HG), T(.215, -1.175, HG), .016, "arma", 8)                                        # ametralladora coaxial
    visor(s, -.660, -.092, -.090, .070, .645, .868, .040); visor(s, .218, .612, -.175, .080, .690, .878, .030)
    # escotillas, periscopios y asas del techo
    for x, d, r in ((-.485, .52, .285), (.390, .50, .280)):
        z = .70; tubo(s, T(x, d, z - .02), T(x, d, z + .030), r + .035, "verde2", 24); tubo(s, T(x, d, z + .030), T(x, d, z + .062), r, "escotilla", 24, r - .012); tubos(s, [T(x - .12, d + r + .03, z + .03), T(x - .12, d + r - .05, z + .10), T(x + .12, d + r - .05, z + .10), T(x + .12, d + r + .03, z + .03)], .017, "verde2", 6)
    f = T
    for x, d, y, w in ((.70, .30, -1.1, .08), (.74, .58, -1.65, .08), (.10, .32, .75, .075), (.08, .62, 1.6, .075), (-.84, .24, 1.0, .06), (-.14, .72, -1.4, .06)): periscopio(s, x, d, y, w, .69, .770 if x < 0 else .795, T)
    for sx in (1, -1):                                                                                                                                                     # antenas
        x = sx * .70; tubo(s, T(x, 1.085, .69), T(x, 1.085, .735), .065, "verde2", 10); tubo(s, T(x, 1.085, .735), T(x, 1.085, .90), .030, "muelle", 8, .018); tubo(s, T(x, 1.085, .90), T(*mastil(2.60)) if sx > 0 else T(x + sx * .02, 1.16, 2.05), .009, "antena", 3)
        asa(s, T(sx * .30, 1.02, .695), T(sx * .50, 1.02, .695), (0, 0, .045))
    bandera(s)
    # cofres traseros
    caja(s, -.315, .270, 1.18, 1.405, .250, .665, "verde", f=T, charts={1: "t_cofre"}, kinds={2: "techo2"}); caja(s, -.26, .20, 1.18, 1.345, .115, .245, "verde2", f=T)
    for a, b, q in ((-.80, -.330, 1), (.285, .745, -1)):
        o, i = (a, b) if q > 0 else (b, a); P = [(o, 1.18), (o, 1.225), (o + q * .10, 1.330), (i, 1.375), (i, 1.18)]; c = T((a + b) / 2, 1.25, .4)
        for h in (.140, .655): cara(s, [T(x, d, h) for x, d in P], "techo2" if h > .5 else "bajo", c)
        for u, v in zip(P, P[1:]): cara(s, [T(*u, .140), T(*v, .140), T(*v, .655), T(*u, .655)], "verde", c, "t_lat%d" % q)
def mastil(h): return (.70 + .010 * (h - .90), 1.085 + .055 * (h - .90), h)                       # antena izquierda, que lleva la bandera
def tela(u, v):
    """Punto de la bandera: u del asta a la punta, v de abajo arriba. Mide 1,30 x 0,85 m, como la de la foto, y ondea hacia atras."""
    x, d, h = mastil(1.70 + .85 * v); w = 2 * math.pi * (1.15 * u - .12 * v); return T(x + .060 * math.sqrt(u) * math.sin(w), d + 1.255 * u, h - .20 * u ** 1.5 + .018 * u * math.cos(w))
def bandera(s):
    n, m = 14, 2
    for lado in (1, -1):
        for i in range(n):
            for j in range(m): A, B, C, D = tela(i / n, j / m), tela((i + 1) / n, j / m), tela((i + 1) / n, (j + 1) / m), tela(i / n, (j + 1) / m); c = med([A, B, C, D]); cuad(s, A, B, C, D, "bandera", (c[0] - lado, c[1], c[2]), "band_%d" % lado)
def visor(s, x0, x1, d0, d1, h0, h1, v):
    """Caja de un visor, abierta por delante: visera, marco, cristal hundido y persianas laterales."""
    c = T((x0 + x1) / 2, (d0 + d1) / 2, (h0 + h1) / 2); g = .022; tp = h1 - .018
    extr(s, [(d0, h0), (d1, h0), (d1, tp), (d0 - .01, tp)], x0, x1, "verde", kinds={3: None, 0: None}, f=T); extr(s, [(d0 - v, tp + .004), (d1, tp), (d1, h1), (d0 - v, h1 + .006)], x0 - .012, x1 + .012, "verde2", kinds={2: "techo2"}, f=T)
    I = [(x0 + g, h0 + .045), (x1 - g, h0 + .045), (x1 - g, tp - .008), (x0 + g, tp - .008)]; O = [(x0, h0), (x1, h0), (x1, tp), (x0, tp)]; F = d0; H = d0 + .060
    for k in range(4): j = (k + 1) % 4; cara(s, [T(O[k][0], F, O[k][1]), T(O[j][0], F, O[j][1]), T(I[j][0], F, I[j][1]), T(I[k][0], F, I[k][1])], "verde2", T((x0 + x1) / 2, F + 1, (h0 + h1) / 2)); m = [(I[k][i] + I[j][i]) / 2 for i in (0, 1)]; cara(s, [T(I[k][0], F, I[k][1]), T(I[j][0], F, I[j][1]), T(I[j][0], H, I[j][1]), T(I[k][0], H, I[k][1])], "bajo", T(2 * m[0] - (x0 + x1) / 2, F, 2 * m[1] - (h0 + h1) / 2))
    cara(s, [T(x, H, h) for x, h in I], "visor", T((x0 + x1) / 2, H + 1, (h0 + h1) / 2), "visor%d" % (x0 > 0))
W0, W1, V1, V0 = (.158, -1.180, .410), (.658, -1.355, .392), (.690, -1.036, .087), (.205, -.950, .087)            # cuna: filo por dentro y por fuera, y fondo
SA, SB = (.696, -.985), (.956, -.380)                    # bloque lateral de la cuna, delante y detras
def cunas(s, sx):
    """Blindaje reactivo de la torre: cuna frontal, bloque lateral con aspas y placas del techo."""
    f = lambda x, d, h: T(sx * x, d, h); k = "i" if sx > 0 else "d"; w0, v0 = W0, V0; xi = w0[0]
    I1, I2, SFt, SRt, R1 = (xi, -.800, .530), (xi, -.235, .690), (*SA, .500), (*SB, .500), (.880, -.240, .640); c = f(.6, -.75, .32)
    cuad(s, f(*w0), f(*W1), f(*V1), f(*v0), "cuna_baja", c, "cub_" + k); cuad(s, f(*w0), f(*W1), f(*SFt), f(*I1), "cuna_alta", c, "cut_" + k); cara(s, [f(*I1), f(*SFt), f(*I2)], "cuna_alta", c, "cut_" + k); cara(s, [f(*SFt), f(*R1), f(*I2)], "cuna_alta", c, "cut_" + k); cara(s, [f(*SFt), f(*SRt), f(*R1)], "cuna_alta", c, "cut_" + k)
    cuad(s, f(*W1), f(*SFt), f(*SA, .087), f(*V1), "cuna_lado", c, "cul_" + k); cara(s, [f(*w0), f(*I1), f(*I2), f(xi, -.235, .10), f(*v0)], "cuna_int", f(1.2, -.75, .3)); cara(s, [f(*v0), f(*V1), f(*SA, .087), f(xi, -.6, .087)], "bajo", c)
    u = sg.norm((SB[0] - SA[0], SB[1] - SA[1], 0)); nx, nd = -u[1] * -1, u[0] * -1; P = lambda a, h, o=0: f(SA[0] + u[0] * a + (u[1]) * o, SA[1] + u[1] * a - u[0] * o, h); L = .660                # a: a lo largo del bloque; o: hacia fuera
    for a0, a1, h0, h1 in ((.012, .438, .295, .492), (.012, .438, .090, .290), (.443, L, .090, .492)):
        A = [P(a0, h0, .030), P(a1, h0, .030), P(a1, h1, .030), P(a0, h1, .030)]; B = [P(a0, h0, -.03), P(a1, h0, -.03), P(a1, h1, -.03), P(a0, h1, -.03)]; cc = med(A + B); cara(s, A, "aspa", cc, "asp_" + k); [cara(s, [A[i], A[(i + 1) % 4], B[(i + 1) % 4], B[i]], "era_canto", cc) for i in range(4)]
    cara(s, [f(*SRt), f(*SB, .087), f(.90, -.20, .087), f(.90, -.20, .55)], "verde2", c); cara(s, [f(*SA, .087), f(*SB, .087), f(.90, -.20, .087), f(xi, -.4, .087)], "bajo", c); cara(s, [f(*SA, .087), f(*SB, .087), f(*SRt), f(*SFt)], "verde2", c)
def lanzas(s, sx):
    """Seis lanzafumigenos por banda sobre su repisa, con tapa de goma."""
    o, z = (0, -.062) if sx < 0 else (.035, 0); X = lambda d: .955 + o - max(0, d - .55) * (.12 if sx < 0 else .20); f = lambda x, d, h: T(sx * x, d, h + z - (.030 * (d + .2) if sx < 0 else 0))
    for a, b in ((-.20, .46), (.46, 1.00)):
        P = [f(X(a) - .16, a, .442), f(X(a) + .095, a, .442), f(X(b) + .095, b, .442), f(X(b) - .16, b, .442)]; R = [sg.add(p, (0, 0, .022)) for p in P]; c = med(P + R); cara(s, R, "verde2", c); cara(s, P, "bajo", c); [cara(s, [P[k], P[(k + 1) % 4], R[(k + 1) % 4], R[k]], "verde2", c) for k in range(4)]
    for d in (-.100, .125, .335, .540, .740, .930):
        x = X(d); g = lambda a, b, h: f(x + a, d + b, h); extr(s, [(-.045, .464), (.085, .464), (.085, .560), (.045, .625), (-.045, .555)], -.055, .055, "lanza", f=g)
        a, b = g(.0, .035, .530), g(.012, -.095, .690); tubo(s, a, b, .040, "lanza", 9, .042); e = sg.norm(sg.sub(b, a)); b2 = tuple(b[i] + e[i] * .030 for i in range(3)); tubo(s, tuple(b[i] - e[i] * .012 for i in range(3)), b2, .052, "goma", 12); tubo(s, b2, tuple(b2[i] + e[i] * .006 for i in range(3)), .014, "metal", 6)
def canon(s):
    """Mauser MK 30-2: camisa nervada con su fuelle, tubo y freno de boca. Cotas del plano de la torre."""
    HUESO[0] = GUN; Z = 12; g = lambda d, r, a, e=1.0: T(r * math.sin(a), d, HG + e * r * math.cos(a))
    st = [(-1.02, .118), (-1.20, .110), (-1.68, .088)]                                                                                                                      # camisa: nervios a lo largo
    for (d0, r0), (d1, r1) in zip(st, st[1:]):
        for k in range(Z):
            w = 2 * math.pi / Z; A = [k * w - w * .5, k * w - w * .20, k * w + w * .20, k * w + w * .5]; R = [(.88, 1.0), (1.0, 1.0), (1.0, .88)]
            for i in range(3):
                q = ((A[i], .88 if i == 0 else 1.0), (A[i + 1], 1.0 if i < 2 else .88)); cuad(s, g(d0, r0 * q[0][1], q[0][0]), g(d0, r0 * q[1][1], q[1][0]), g(d1, r1 * q[1][1], q[1][0]), g(d1, r1 * q[0][1], q[0][0]), "camisa" if i == 1 else "camisa2", T(0, (d0 + d1) / 2, HG))
    extr(s, [(-1.00, .115), (-1.02, .205), (-1.62, .205), (-1.02, .100)][::-1], -.045, .045, "verde2", f=T)
    for a, b, r, q in ((-1.66, -1.70, .092, .092), (-1.70, -1.745, .092, .088), (-1.745, -1.79, .088, .078), (-1.79, -1.835, .078, .068), (-1.835, -1.880, .066, .048)): tubo(s, T(0, a, HG), T(0, b, HG), r, "fuelle", 16, q)
    HUESO[0] = REACH; tubo(s, T(0, -1.86, HG), T(0, -2.98, HG), .038, "tubo", 14, .030, False); tubo(s, T(0, -2.98, HG), T(0, -3.03, HG), .036, "tubo", 14, .040); tubo(s, T(0, -3.03, HG), T(0, -3.120, HG), .040, "tubo", 14, .040); tubo(s, T(0, -3.120, HG), T(0, -3.150, HG), .046, "boca", 14, .050); tubo(s, T(0, -3.150, HG), T(0, -3.208, HG), .050, "boca", 16, .047)
    cara(s, [T(.026 * math.cos(w), -3.2095, HG + .026 * math.sin(w)) for w in (2 * math.pi * k / 12 for k in range(12))], "hueco", T(0, -3, HG)); HUESO[0] = BODY

# Resolucion de cada pieza en la textura: las lisas y las escondidas ocupan poco, y las que llevan marcas, mas
ESCALA = {**{k: .22 for k in ("bajo", "bajo2", "hueco", "arma", "antena", "cadena_int", "conector", "guia", "metal", "era_canto", "era_sombra", "cuna_int", "muelle", "madera", "naranja")}, **{k: .40 for k in ("goma", "cadena", "zapata", "glacis", "buje", "cable", "boca", "tubo", "fuelle", "camisa", "camisa2", "canto")},
          **{k: .62 for k in ("verde2", "verde", "lanza", "frente", "frente2", "techo", "motriz", "techo2", "caja_l", "cristal", "escotilla", "faldon", "aleta", "costado", "cofre", "pisa", "porton", "bidon")}, "torre_d": 1.6, "torre_i": 1.6, "matricula": 1.5, "aspa": 1.15, "visor": 1.3, "faro": 1.2, "bandera": 1.25}
def build():
    s = sg.Ship(); HUESO[0] = BODY; casco(s); torre(s); canon(s)
    for f in s.faces:
        f["esc"] = .95 if str(f["chart"])[:4] in ("rue_", "mot_") else ESCALA.get(f["kind"], 1.0)
    return s

# ----------------------------------------------------------------------------- pintura
VERDE = (84, 94, 66)                                     # verde del Ejercito de Tierra
def tono(k, c=VERDE): return tuple(max(0, min(255, int(v * k))) for v in c)
LISOS = ("verde", "costado", "canto", "faldon", "aleta", "frente", "frente2", "glacis", "techo", "techo2", "techo_t", "era", "era_pico", "capo", "puerta", "cofre", "marco", "caja_l", "caja_t", "porton", "torre_d", "torre_i", "hombro", "cuna_alta", "cuna_lado", "aspa", "camisa", "escotilla", "mantelete", "plato", "motriz", "lanza")
COLOURS = {k: VERDE for k in LISOS}
COLOURS.update({"verde2": tono(.90), "frente2": tono(.95), "era_canto": tono(.62), "era_sombra": tono(.36), "cuna_baja": tono(.86), "bajo": tono(.40), "bajo2": tono(.46), "camisa2": tono(.62), "cuna_int": tono(.58), "cuenco": tono(.88), "buje": tono(1.0), "goma": (36, 36, 37), "cadena": (44, 41, 39), "cadena_int": (38, 35, 33), "zapata": (48, 48, 49), "conector": (62, 57, 52), "guia": (70, 66, 60),
                "metal": (128, 130, 122), "oscuro": (32, 34, 31), "hueco": (20, 21, 20), "cristal": (40, 52, 56), "visor": (38, 44, 74), "faro": (218, 218, 206), "naranja": (204, 104, 36), "espejo": tono(.96), "cable": (126, 130, 134), "manguera": (112, 116, 110), "ojal": tono(1.12), "placa_m": tono(1.02), "rejilla": tono(.74), "madera": (128, 104, 68), "bidon": tono(.98), "pisa": tono(.96), "piloto": (150, 40, 34), "matricula": (214, 212, 204),
                "arma": (34, 35, 36), "fuelle": (52, 54, 60), "tubo": (58, 61, 66), "boca": (66, 64, 62), "muelle": (40, 42, 42), "antena": (44, 46, 42), "bandera": (172, 26, 32)})
PLAIN, GRIME = set(COLOURS), 0.3
def extra(img, d, charts, density, to_px):
    """Detalle pintado a tres veces el tamano y reducido: juntas, tornillos, placas reactivas, rejilla, ruedas y marcas."""
    import numpy as np
    K = 3; A = np.asarray(img.convert("RGB")).astype(np.float32); rng = np.random.default_rng(16); g = np.zeros(A.shape[:2], np.float32)
    for n, p in ((90, .040), (340, .030)): g += p * (np.asarray(Image.fromarray(rng.random((n, n)).astype(np.float32)).resize(img.size, Image.BICUBIC)) * 2 - 1)
    lona = Image.fromarray(np.clip(A * (1 + g[..., None]), 0, 255).astype(np.uint8)).resize((img.width * K, img.height * K), Image.NEAREST)
    pinta(ImageDraw.Draw(lona), charts, density * K, lambda c, p: tuple(v * K for v in to_px(c, p)), lona); img.paste(lona.resize(img.size, Image.BOX))
# Letras y numeros de trazo, en una caja de 1 de alto; valen para cualquier cara
LETRAS = {"0": [[(.12, 0), (.40, 0), (.52, .14), (.52, .86), (.40, 1), (.12, 1), (0, .86), (0, .14), (.12, 0)]], "1": [[(.08, .80), (.26, 1), (.26, 0)]], "2": [[(0, .80), (.10, 1), (.42, 1), (.52, .86), (.52, .62), (0, .06), (0, 0), (.52, 0)]], "3": [[(0, .88), (.12, 1), (.40, 1), (.52, .88), (.52, .62), (.40, .52), (.18, .52)], [(.40, .52), (.52, .40), (.52, .12), (.40, 0), (.12, 0), (0, .12)]], "4": [[(.40, 0), (.40, 1), (0, .28), (.55, .28)]],
          "R": [[(0, 0), (0, 1), (.38, 1), (.50, .88), (.50, .62), (.38, .50), (0, .50)], [(.26, .50), (.52, 0)]], "I": [[(.10, 0), (.10, 1)]], "M": [[(0, 0), (0, 1), (.30, .35), (.60, 1), (.60, 0)]], "Z": [[(0, 1), (.52, 1), (0, 0), (.52, 0)]], "E": [[(.48, 1), (0, 1), (0, 0), (.48, 0)], [(0, .52), (.40, .52)]], "T": [[(0, 1), (.56, 1)], [(.28, 1), (.28, 0)]], " ": []}
LETRAS.update({"5": [[(.50, 1), (.04, 1), (0, .56), (.14, .64), (.38, .64), (.52, .50), (.52, .14), (.38, 0), (.12, 0), (0, .12)]], "P": [[(0, 0), (0, 1), (.38, 1), (.50, .88), (.50, .58), (.38, .46), (0, .46)]],
               "A": [[(0, 0), (.27, 1), (.54, 0)], [(.09, .32), (.45, .32)]], "C": [[(.52, .84), (.40, 1), (.12, 1), (0, .86), (0, .14), (.12, 0), (.40, 0), (.52, .16)]]})
ANCHO = {"I": .20, "1": .34, "M": .60, " ": .24}
# Marcas de la unidad. pizarro_bripac.py las cambia por las de la BRIPAC; ESCUDO(D, q, z, u, sx) dibuja un escudo distinto del leon
UNIDAD, NUMERAL, CIRCULO, ESCUDO = "RIMZ 31", "240", "31", None
def pinta(D, charts, density, to_px, lona):
    u = density * M; lw = max(2, round(.010 * u)); JU, TO, LU, NE, MA = tono(.45), tono(.62), tono(1.20), (22, 23, 21), (40, 45, 36); rnd = random.Random(2); ch = {}
    CANTOS = {"glacis", "techo", "capo", "puerta", "cofre", "marco", "caja_l", "caja_t", "porton", "techo2", "hombro", "frente", "mantelete", "techo_t", "pisa"}
    for c in charts:
        if isinstance(c["key"], str): ch[c["key"]] = c
        u = density * M * c["k"]; lw = max(2, round(.010 * u))
        q = lambda x, d, h, c=c: to_px(c, Q(x, d, h))
        def linea(a, b, col=JU, w=1.0): D.line([q(*a), q(*b)], fill=col, width=max(1, int(lw * w)))
        def punto(p, r=.012, col=TO): a = q(*p); g = r * u; D.ellipse((a[0] - g, a[1] - g, a[0] + g, a[1] + g), fill=col)
        def perno(p, r=.013): a = q(*p); g = r * u; D.ellipse((a[0] - g, a[1] - g, a[0] + g, a[1] + g), fill=tono(.5)); g *= .62; D.ellipse((a[0] - g * 1.3, a[1] - g * 1.5, a[0] + g * .7, a[1] + g * .5), fill=LU)
        for f in c["faces"]:
            k = f["kind"]; n = f["n"]; W = [m3(p) for p in f["pts"]]; P = [to_px(c, p) for p in f["pts"]]; mn = [min(w[i] for w in W) for i in range(3)]; mx = [max(w[i] for w in W) for i in range(3)]; md = [(a + b) / 2 for a, b in zip(mn, mx)]
            if k in CANTOS and str(c["key"])[:3] not in ("ale", "alf"): D.line(P + P[:1], fill=tono(.74), width=lw)
            if k == "era": placa_glacis(mn, mx, linea, punto, perno)
            elif k == "era_pico":
                a, b, z0, z1 = mn[0] + .035, mx[0] - .035, mn[2] + .02, mx[2] - .02; m = (a + b) / 2; zm = (z0 + z1) / 2; e = lambda x, h: (x, md[1], h)
                for p0, p1 in ((e(a, z1), e(m - .02, zm)), (e(m + .02, zm), e(b, z0)), (e(a, z0), e(m - .02, zm)), (e(m + .02, zm), e(b, z1))): linea(p0, p1, tono(.55), 1.6); linea(p0, p1, tono(1.10), .7)
                [perno(e(x, z), .012) for x in (mn[0] + .02, m, mx[0] - .02) for z in (z0, z1)]
            elif k == "faldon":
                for d in (-1.75, -.14, 1.36):
                    if mn[1] <= d <= mx[1]: linea((md[0], d, 1.126), (md[0], d, interp(ONDA, d)), JU, 1.5)
                for d0, d1 in PLETINAS:                                                              # pletinas atornilladas bajo el tubo
                    a, b = max(d0, mn[1]), min(d1, mx[1])
                    if a < b: linea((md[0], a, 1.098), (md[0], b, 1.098), tono(1.10), 2.0); linea((md[0], a, 1.080), (md[0], b, 1.080), JU, 1.0)
                    [perno((md[0], d0 + (d1 - d0) * (j + .5) / 4, 1.100), .011) for j in range(4) if mn[1] <= d0 + (d1 - d0) * (j + .5) / 4 < mx[1]]
            elif k == "costado":
                for d in ((-2.62, 1.0, 2.45) if md[0] > 0 else (-2.30, 1.02, 2.45)):
                    if mn[1] < d < mx[1]: linea((md[0], d, 1.14), (md[0], d, interp(CANTO[1 if md[0] > 0 else -1], d) - .07), tono(.80), .9)
            elif k == "rejilla":
                x = md[0]; d = -2.0
                while d < -.55: linea((x, d, 1.295), (x, d, min(1.619, 1.474 + .148 * (d + 2.018) / .60)), tono(.36), 1.5); d += .034
            elif k == "marco" and n[0] < -.9:
                for A, B in zip(W, W[1:]):
                    l = math.dist(A, B); m = int(l / .20)
                    if l > .15: [perno((A[0], A[1] + (B[1] - A[1]) * (j + .5) / max(1, m) , A[2] + (B[2] - A[2]) * (j + .5) / max(1, m)), .009) for j in range(max(1, m)) if min(A[2], B[2]) <= A[2] + (B[2] - A[2]) * (j + .5) / max(1, m)] if A[1] in [r_[0] for r_ in REJ] else None
            elif k == "glacis" and md[1] < -2: [punto((x, d, md[2]), .012) for x in (-1.2, 1.2) for d in (-3.3, -2.9, -2.5)]
            elif k == "techo":
                z = 1.765
                for A, B in (((-1.33, 1.18), (1.33, 1.18)), ((.02, 1.18), (.02, 2.5)), ((-1.33, -.92), (1.33, -.92)), ((1.10, -.9), (1.10, 1.18)), ((-1.18, -.9), (-1.18, 1.18))): linea((*A, z), (*B, z), JU, 1.2)
                for x in (-1.26, 1.26): [punto((x, -1.0 + .25 * j, z), .012) for j in range(14)]
                a = q(XT, 0, z); [D.ellipse((a[0] - g * u, a[1] - g * u, a[0] + g * u, a[1] + g * u), outline=col, width=w * lw) for g, col, w in ((.98, tono(.55), 2), (.90, tono(.42), 6))]
            elif k == "capo": [perno((x, md[1], z), .011) for x in (-.90, -.62, -.32, -.02) for z in (1.675, 1.785)]
            elif k == "techo2" and abs(n[2]) > .9 and mx[1] - mn[1] > .3: linea((mn[0] + .03, mn[1] + .03, md[2]), (mx[0] - .03, mn[1] + .03, md[2]), TO)
            elif k == "escotilla" and n[2] > .9:
                r = (mx[0] - mn[0]) / 2; a = q(*md); [D.ellipse((a[0] - g * r * u, a[1] - g * r * u, a[0] + g * r * u, a[1] + g * r * u), outline=TO, width=lw) for g in (.90, .58)]; [punto((md[0] + r * .76 * math.cos(j * .785), md[1] + r * .76 * math.sin(j * .785), md[2]), .012) for j in range(8)]
            elif k == "porton" and n[1] > .9: L = [(-.48, .80), (-.48, 1.62), (.48, 1.62), (.48, .80), (.36, .66), (-.36, .66)]; [linea((a[0], md[1], a[1]), (b[0], md[1], b[1]), tono(.78), 1.0) for a, b in zip(L, L[1:] + L[:1])]
            elif k == "matricula" and n[1] > .9: letras(D, q, lambda a, b: (-.355 + .0 - a, md[1], .662 + b), "ET", .056, (168, 40, 36), .010 * u, -1)
            elif k == "bidon" and n[1] > .9:
                a, b, z0, z1 = mn[0] + .03, mx[0] - .03, mn[2] + .03, mx[2] - .03
                if z1 - z0 > .2: linea((a, md[1], z0), (b, md[1], z1), tono(.70), 2.2); linea((a, md[1], z1), (b, md[1], z0), tono(.70), 2.2); linea((a, md[1], z0), (b, md[1], z1), tono(1.08), 1.0); linea((a, md[1], z1), (b, md[1], z0), tono(1.08), 1.0)
            elif k == "piloto" and n[1] > .9: a = [q(x, md[1], z) for x, z in ((md[0] + .03, mn[2]), (md[0] + .075, mn[2]), (md[0] + .075, mx[2]), (md[0] + .03, mx[2]))]; D.polygon(a, fill=(196, 104, 42)); D.line(P + P[:1], fill=(40, 30, 26), width=lw)
            elif k == "faro" and n[1] < -.9:
                a = q(*md); [D.ellipse((a[0] - g * u, a[1] - g * u, a[0] + g * u, a[1] + g * u), fill=col) for g, col in ((.070, (188, 192, 190)), (.050, (222, 224, 218)), (.022, (246, 244, 230)))]; [linea((md[0] + x, md[1], md[2] - .055), (md[0] + x, md[1], md[2] + .055), (166, 170, 168), .5) for x in (-.036, -.012, .012, .036)]
            elif k == "zapata" and mx[0] - mn[0] > .12 and len(W) == 4:
                for _ in range(3): a = [sum(w) / 4 for w in zip(*W)]; punto((a[0] + rnd.uniform(-.06, .06), a[1] + rnd.uniform(-.02, .02), a[2] + rnd.uniform(-.02, .02)), rnd.uniform(.006, .014), (66, 66, 66))
            elif k == "mantelete" and md[1] > -1.0 and n[2] > .3: [perno(T(x, md[1], md[2] - HB), .011) for x in (-.12, .12)]
            elif k == "visor":
                L = lambda a, b, z0, z1: [q(mn[0] + (mx[0] - mn[0]) * e, md[1], mn[2] + (mx[2] - mn[2]) * z) for e, z in ((a, z0), (b, z0), (b, z1), (a, z1))]
                if str(c["key"]) == "visor0": D.polygon(L(0, .27, 0, 1), fill=(30, 33, 32)); D.polygon(L(.30, .66, .08, .62), fill=(112, 120, 150)); D.polygon(L(.36, .60, .16, .52), fill=(30, 32, 66)); D.polygon(L(.70, 1, 0, 1), fill=(40, 52, 98)); [D.line(L(e, e + .001, 0, 1)[1:3], fill=NE, width=lw) for e in (.28, .69)]
                else: D.polygon(L(0, .30, 0, 1), fill=(40, 44, 42)); D.polygon(L(.32, 1, 0, 1), fill=(52, 58, 52))
            elif k == "verde" and str(c["key"]) == "t_popa": [linea(T(x, 1.18, .12), T(x, 1.18, .62), TO, .8) for x in (-.32, .28)]
            elif k == "verde" and str(c["key"]) == "t_cofre" and n[1] > .9: linea(T(-.315, 1.405, .455), T(.27, 1.405, .455), JU, 2); [punto(T(x, 1.405, h), .014, JU) for x in (-.24, .19) for h in (.50, .36)]
    ruedas(D, ch, to_px, density * M); bandera_pinta(D, ch, to_px); torre_pinta(D, ch, to_px, density * M); u = density * M * ch["era"]["k"]
    # el 31 en su circulo, sobre las placas
    q = lambda *p: to_px(ch["era"], Q(*p)); a = [q(*G(-.71 + .112 * math.cos(w), .33 + .112 * math.sin(w))) for w in (2 * math.pi * j / 40 for j in range(41))]; D.line(a, fill=(48, 54, 50), width=int(.013 * u), joint="curve"); letras(D, q, lambda a, b: G((-.775 if len(CIRCULO) > 1 else -.741) + a, .270 + b), CIRCULO, .120, (48, 54, 50), .018 * u)
def placa_glacis(mn, mx, linea, punto, perno):
    """Losetas de 20 x 46 cm con su aspa grabada, pernos en las juntas y en los cantos."""
    x0, x1, v0, v1 = mn[0], mx[0], (mn[1] + 3.478) / .958, (mx[1] + 3.478) / .958; w = .2035; vm = (v0 + v1) / 2; a0 = 0 if x1 - x0 > .5 else (x1 if x0 < 0 else x0); cols = [a0 + w * j for j in range(-12, 13)]
    if abs((v1 - v0) - .283) < .02: w *= 2.16; cols = [x0 + (x1 - x0) * j / 2 for j in range(3)]; w = cols[1] - cols[0]
    filas = [(v0, v1)] if v1 - v0 < .6 else [(v0 + (v1 - v0) * j / 3, v0 + (v1 - v0) * (j + 1) / 3) for j in range(3)]
    def seg(a, va, b, vb, col, g):
        if a > b: a, va, b, vb = b, vb, a, va
        if b <= x0 or a >= x1: return
        f = lambda x: va + (vb - va) * (x - a) / (b - a); a_, b_ = max(a, x0), min(b, x1); linea(G(a_, f(a_)), G(b_, f(b_)), col, g)
    for z0, z1 in filas:
        zm = (z0 + z1) / 2; e = .012
        for a in cols:
            b = a + w; m = a + w / 2
            seg(m + .006, zm + .02, b - e, z1 - .02, tono(.80), .8); seg(a + e, z0 + .02, m - .006, zm - .02, tono(.80), .8); seg(a + e, z1 - .02, m - .006, zm + .02, tono(.58), 1.0); seg(m + .006, zm - .02, b - e, z0 + .02, tono(.58), 1.0)
            if x0 + .01 < a < x1 - .01: linea(G(a, z0), G(a, z1), tono(.66), .8); [punto(G(a + q, z0 + (z1 - z0) * t), .0085, tono(.42)) for t in (.2, .42, .62, .82) for q in (-.012, .012)]
            [perno(G(x, z), .013) for x in (a + .025, m, b - .025) for z in (z0 + .022, z1 - .022) if x0 + .01 < x < x1 - .01]
        if z0 > v0 + .01: linea(G(x0, z0), G(x1, z0), JUNTA, 1.4)
JUNTA = tono(.42)
def letras(D, q, f, texto, alto, col, w, sent=1):
    """Escribe con trazos: f(a, b) da el punto a la distancia a a la derecha y b hacia arriba."""
    x = 0
    for t in texto:
        for L in LETRAS[t]:
            P = [q(*f(x + a * alto, b * alto)) for a, b in L]; D.line(P, fill=col, width=max(1, int(w)), joint="curve")
            for p in P: D.ellipse((p[0] - w / 2, p[1] - w / 2, p[0] + w / 2, p[1] + w / 2), fill=col)
        x += (ANCHO.get(t, .52) + .22) * alto
def ruedas(D, ch, to_px, u):
    u *= ch["rue_1_0"]["k"]; lw = max(2, round(.010 * u))
    for sx in (1, -1):
        for j in range(8):
            (d0, h0), R = ((RUEDAS[j], HR), RR) if j < 7 else (TEN, .225); c = ch["rue_%d_%d" % (sx, j)]; q = lambda a, r: to_px(c, Q(sx * 1.2, d0 + r * math.sin(a), h0 + r * math.cos(a))); o = q(0, 0); aro = lambda r, col, w: D.ellipse((o[0] - r * u, o[1] - r * u, o[0] + r * u, o[1] + r * u), outline=col, width=max(1, int(lw * w)))
            aro(R - .028, tono(1.16), 1.4); aro(R - .080, tono(.64), 1.6); aro(.100, tono(.52), 3.0)
            for k in range(12): p = q(2 * math.pi * k / 12, .118); g = .012 * u; D.ellipse((p[0] - g, p[1] - g, p[0] + g, p[1] + g), fill=tono(.46)); g *= .6; D.ellipse((p[0] - g * 1.4, p[1] - g * 1.6, p[0] + g * .6, p[1] + g * .4), fill=tono(1.18))
        c = ch["mot_%d" % sx]; q = lambda a, r: to_px(c, Q(sx * 1.3, MOT[0] + r * math.sin(a), MOT[1] + r * math.cos(a))); o = q(0, 0)
        for k in range(6): w = 2 * math.pi * (k + .5) / 6; D.polygon([q(w + a, r) for a, r in ((-.30, .128), (0, .122), (.30, .128), (.34, .142), (.24, .160), (0, .164), (-.24, .160), (-.34, .142))], fill=(24, 25, 22))        # aberturas del plato
        for r, col, w in ((.198, tono(.74), 1.0), (.168, tono(.55), 1.6), (.055, tono(.6), 1.6)): D.ellipse((o[0] - r * u, o[1] - r * u, o[0] + r * u, o[1] + r * u), outline=col, width=max(1, int(lw * w)))
        for k in range(22): p = q(2 * math.pi * (k + .5) / 22, .186); g = .009 * u; D.ellipse((p[0] - g, p[1] - g, p[0] + g, p[1] + g), fill=tono(.48))
def bandera_pinta(D, ch, to_px, punto=None):
    """Rojigualda con el escudo a media altura del asta, por las dos caras. punto(u, v): sitio de la tela (la usa tambien el Centauro)."""
    punto = punto or (lambda u, v: Q(*tela(u, v)))
    ROJO, GUALDA, ORO, PLATA, AZUL, GRANATE = (172, 26, 32), (238, 188, 28), (196, 142, 34), (222, 222, 216), (44, 78, 140), (142, 22, 40)
    for lado in (1, -1):
        c = ch["band_%d" % lado]; q = lambda a, b: to_px(c, punto(a / 1.30, b / .85)); poli = lambda L, col: D.polygon([q(*p) for p in L], fill=col); N = 26
        poli([(1.30 * k / N, .2125) for k in range(N + 1)] + [(1.30 * k / N, .6375) for k in range(N, -1, -1)], GUALDA)
        X, Y = .425, .400; f = lambda a, b: (X + (a if lado > 0 else a) * 1.0, Y + b); rec = lambda a0, a1, b0, b1, col: poli([f(a0, b0), f(a1, b0), f(a1, b1), f(a0, b1)], col)
        g = lado                                                                                    # Castilla, siempre a la izquierda de quien mira
        CAMPO = [(-.082, .085), (.082, .085), (.082, -.045), (.066, -.088), (.030, -.108), (0, -.114), (-.030, -.108), (-.066, -.088), (-.082, -.045)]; poli([f(a * 1.10, b * 1.08) for a, b in CAMPO], ORO); poli([f(a, b) for a, b in CAMPO], GRANATE)
        h = lambda a0, a1, b0, b1, col: rec(g * a0, g * a1, b0, b1, col)
        h(.0, .078, -.010, .081, PLATA); h(.022, .056, .012, .058, (150, 60, 96)); h(-.056, -.022, .014, .060, ORO)                                                  # Castilla y Leon
        for k in range(4): h(-.074 + .020 * k, -.064 + .020 * k, -.080 + (.0 if k else .012), -.014, GUALDA)                                                         # Aragon
        h(.018, .060, -.070, -.024, ORO); h(.028, .050, -.060, -.034, GRANATE)                                                                                      # Navarra
        poli([f(.024 * math.cos(w), -.006 + .030 * math.sin(w)) for w in (math.pi * k / 6 for k in range(12))], AZUL)
        poli([f(-.066, .100), (X - .080, Y + .150), f(-.045, .176), f(0, .186), f(.045, .176), f(.080, .150), f(.066, .100)], GRANATE); rec(-.070, .070, .092, .110, ORO); [rec(a - .007, a + .007, .110, .172, ORO) for a in (-.050, 0, .050)]; rec(-.012, .012, .180, .204, ORO)
        for e in (-1, 1): rec(e * .128 - .017, e * .128 + .017, -.090, .080, PLATA); rec(e * .128 - .026, e * .128 + .026, -.112, -.086, AZUL); rec(e * .128 - .024, e * .128 + .024, .076, .096, ORO); rec(e * .128 - .016, e * .128 + .016, .096, .122, ORO); poli([f(e * .128 - .030, -.030), f(e * .128 + .030, .010), f(e * .128 + .030, .040), f(e * .128 - .030, .0)], ROJO)
def torre_pinta(D, ch, to_px, u0):
    u = u0; lw = max(2, round(.010 * u))
    MA = (38, 43, 35); mez = lambda A, B, t: tuple(a + (b - a) * t for a, b in zip(A, B)); ju = tono(.45)
    for sx, k in ((1, "i"), (-1, "d")):
        f = lambda x, d, h: T(sx * x, d, h)
        # aspas del bloque lateral
        c = ch["asp_" + k]; u = u0 * c["k"]; L = math.dist(SA, SB); q = lambda a, h: to_px(c, Q(*f(SA[0] + (SB[0] - SA[0]) * a / L, SA[1] + (SB[1] - SA[1]) * a / L, h)))
        def rib(a, b, w=.016): D.line([q(*a), q(*b)], fill=tono(.55), width=int((w + .010) * u)); D.line([q(*a), q(*b)], fill=tono(1.14), width=int(w * u))
        for z0, z1 in ((.310, .478), (.106, .274)): zm = (z0 + z1) / 2; [rib(a, b) for a, b in (((.040, z1), (.205, zm + .008)), ((.245, zm - .008), (.415, z0)), ((.040, z0), (.205, zm - .008)), ((.245, zm + .008), (.415, z1)))]
        [rib(a, b) for a, b in (((.462, .468), (.540, .318)), ((.555, .318), (.638, .468)), ((.462, .112), (.540, .278)), ((.555, .278), (.638, .112)))]
        for a in (.025, .13, .23, .33, .425, .460, .55, .645):
            for h in (.480, .302, .284, .100): p = q(a, h); g = .010 * u; D.ellipse((p[0] - g, p[1] - g, p[0] + g, p[1] + g), fill=tono(.48)); g *= .6; D.ellipse((p[0] - g * 1.4, p[1] - g * 1.6, p[0] + g * .6, p[1] + g * .4), fill=tono(1.18))
        # caras de la cuna: dos losetas por fila, con aspa
        def losetas(key, A, B, C, E_, col, w):
            """A, B: canto de delante, de dentro afuera; E_, C: canto de atras."""
            c = ch[key]; p = lambda a, b: to_px(c, Q(*f(*mez(mez(A, B, a), mez(E_, C, a), b))))
            for a0, a1 in ((.0, .46), (.46, 1.0)):
                m = (a0 + a1) / 2; e = .04
                for s0, s1 in (((a0 + e, .07), (m - .02, .46)), ((m + .02, .54), (a1 - e, .93)), ((a0 + e, .93), (m - .02, .54)), ((m + .02, .46), (a1 - e, .07))): D.line([p(*s0), p(*s1)], fill=col[0], width=int(w * u)); D.line([p(*s0), p(*s1)], fill=col[1], width=max(1, int(w * .45 * u)))
                for a in (a0 + .03, m, a1 - .03):
                    for b in (.04, .96): z = p(a, b); g = .012 * u; D.ellipse((z[0] - g, z[1] - g, z[0] + g, z[1] + g), fill=tono(.46)); g *= .6; D.ellipse((z[0] - g * 1.4, z[1] - g * 1.6, z[0] + g * .6, z[1] + g * .4), fill=tono(1.18))
            D.line([p(.46, 0), p(.46, 1)], fill=ju, width=int(lw * 1.3)); D.line([p(0, 1), p(1, 1)], fill=ju, width=int(lw * 1.6)); D.line([p(0, 0), p(1, 0)], fill=tono(1.16), width=int(lw * 1.6))
        u = u0; xi = W0[0]; I1, I2, SF, R1 = (xi, -.800, .530), (xi, -.235, .690), (*SA, .500), (.880, -.240, .640)
        losetas("cut_" + k, W0, W1, SF, I1, (tono(.62), tono(.86)), .012); losetas("cut_" + k, I1, SF, R1, I2, (tono(.62), tono(.86)), .012); losetas("cub_" + k, W0, W1, V1, V0, (tono(.60), tono(1.04)), .018)
        c = ch["cul_" + k]
        for A in ((.668, -1.25, .36), (.682, -1.10, .16), (.690, -1.02, .44), (.692, -1.01, .30), (.692, -1.01, .13)): p = to_px(c, Q(*f(*A))); g = .013 * u; D.ellipse((p[0] - g, p[1] - g, p[0] + g, p[1] + g), fill=tono(.46)); g *= .6; D.ellipse((p[0] - g * 1.4, p[1] - g * 1.6, p[0] + g * .6, p[1] + g * .4), fill=tono(1.18))
        # costado: escudo, RIMZ 31 y numeral 240. s: a la derecha de quien mira
        c = ch["t_torre_" + k]; u = u0 * c["k"]; lw = max(2, round(.010 * u)); q = lambda *p: to_px(c, Q(*p)); X = lambda d: .97 - .06 * max(0, d - .1); z = lambda d, h: f(X(d), d, h); s_ = sx
        if ESCUDO: ESCUDO(D, q, z, u, sx)
        else:
            E_ = [(-.020, .377), (.210, .377), (.210, .255), (.185, .205), (.095, .177), (.005, .205), (-.020, .255)]; P = [q(*z(d, h)) for d, h in E_]; D.line(P + P[:1], fill=MA, width=int(.008 * u))
            for A in ([(.05, .345), (.09, .355), (.14, .345), (.15, .32), (.11, .31), (.06, .30), (.05, .275), (.10, .27), (.15, .28)], [(.10, .27), (.12, .235), (.09, .205)], [(.05, .275), (.035, .24)], [(.15, .28), (.165, .245)]): D.line([q(*z(d, h)) for d, h in A], fill=MA, width=int(.012 * u), joint="curve")
        B = [(.012, .150), (.292, .150), (.292, .072), (.012, .072)]; P = [q(*z(d, h)) for d, h in B]; D.line(P + P[:1], fill=MA, width=int(.008 * u))
        ini = .034 if s_ > 0 else .270; letras(D, q, lambda a, b: z(ini + s_ * a, .090 + b), UNIDAD, .043, MA, .0085 * u)
        ini = .505 if s_ > 0 else .765; alto, base = (.190, .176) if s_ > 0 else (.170, .155); letras(D, q, lambda a, b: z(ini + s_ * a * .72, base + b), NUMERAL, alto, MA, .024 * u)
        for d in (.45,): D.line([q(*z(d, .05)), q(*z(d, .42))], fill=tono(.80), width=lw)
