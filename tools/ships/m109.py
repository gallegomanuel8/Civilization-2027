"""Obus autopropulsado M109A5E (Ejercito de Tierra), para tools/shipgen.py.

Modelo nuevo, hecho de cero: sustituye la malla de la plantilla y conserva su esqueleto y sus animaciones.
Todo se da en metros: x (+ = izquierda del vehiculo), d = distancia a la primera rueda (negativo hacia el frente) y h = altura sobre el suelo.

Escala: 40,556 unidades por metro con el Scale 0,09 de la plantilla, que equivale a las 36,5 con 0,1 de los demas blindados. El eje de la torre, a
  3,06 m de la primera rueda, cae justo sobre el hueso que la hace girar.
Medidas: seis fotos resueltas a la vez (error medio de .3 a 2,1 cm). Cuatro son de M109 espanoles: costado, tres cuartos delantero y las dos esquinas
  de atras. Las otras dos, de frente y de popa, son de un M109A5 estadounidense con el mismo casco y la misma torre. La escala es la distancia entre
  la primera rueda y la ultima (3,962 m) y la anchura publicada (3,15 m). La planta del techo sale del manual TM 9-2350-311-10.
Pintura: verde liso con las marcas del 14 del GACA XII (desfile del 12 de octubre de 2022). La matricula es la de otro M109 espanol. En las fotos hay
  uno con una banderita en la antena; aqui va la misma bandera grande que en los demas blindados del mod."""
import math, random
from PIL import Image, ImageDraw
import shipgen as sg
from centauro import LETRAS
from pizarro import bandera_pinta

M, EJET = 40.556, (0.0, 3.060)                           # unidades por metro y eje de la torre (x, d)
XC, Y1, Z0 = 0.0, -4.0 - EJET[1] * M, 3.0
BODY, TURRET, GUN, REACH = "tank_bone_body", "tank_bone_turret", "tank_bone_gun", "tank_bone_reach"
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

def mez(A, B, t): return tuple(a + (b - a) * t for a, b in zip(A, B))
def anillo(s, C, eje, R, r, e, kind, seg=14, borde=None):
    """Argolla plana: centro, eje, radio de fuera, radio del agujero y grueso."""
    ax = sg.norm(eje); u = sg.norm(sg.cross(ax, (0, 0, 1) if abs(ax[2]) < .9 else (1, 0, 0))); v = sg.cross(ax, u); f = lambda g, w, k: tuple(C[i] + g * (math.cos(w) * u[i] + math.sin(w) * v[i]) + k * ax[i] for i in range(3))
    for k in range(seg):
        a, b = 2 * math.pi * k / seg, 2 * math.pi * (k + 1) / seg; w = (a + b) / 2; m = f((R + r) / 2, w, 0)
        for z in (e / 2, -e / 2): cara(s, [f(r, a, z), f(R, a, z), f(R, b, z), f(r, b, z)], kind, m)
        cara(s, [f(R, a, -e / 2), f(R, b, -e / 2), f(R, b, e / 2), f(R, a, e / 2)], borde or kind, m); cara(s, [f(r, a, -e / 2), f(r, b, -e / 2), f(r, b, e / 2), f(r, a, e / 2)], borde or kind, m)

# ----------------------------------------------------------------------------- casco
XP = 1.575                                               # semiancho de las chapas del costado
ALTO = [(-.807, 1.274), (.339, 1.586), (4.501, 1.592)]
BAJO = [(-.807, 1.000), (.013, 1.010), (.251, .961), (3.751, .991), (3.859, 1.023), (4.501, 1.023)]
def GL(d): return 1.274 + .2722 * (d + .807)              # altura del glacis
def GV(x, d, o=0.0): return (x, d - .2626 * o, GL(d) + .9649 * o)            # punto del glacis, o hacia fuera
CAPO = [(-1.575, -.229, -.110), (-1.083, -.286, -.138), (-.607, -.279, -.226), (.560, .470, .510)]      # frente del capo del motor: x, d del pie y d de la cima
HC = 1.650                                               # techo del capo del motor
def casco(s):
    c = (0, 2, 1.1)
    for sx in (1, -1):
        p = lambda x, d, h, sx=sx: (sx * x, d, h); D = sorted({a for a, _ in ALTO} | {a for a, _ in BAJO})
        for a, b in zip(D, D[1:]): cara(s, [p(XP, a, interp(BAJO, a)), p(XP, b, interp(BAJO, b)), p(XP, b, interp(ALTO, b)), p(XP, a, interp(ALTO, a))], "costado", c, "lat_%d" % sx)
        for (a, h), (b, g) in zip(BAJO, BAJO[1:]): cara(s, [p(XP, a, h), p(XP, b, g), p(1.10, b, g + .02), p(1.10, a, h + .02)], "bajo", (sx * 1.3, a, 3))
        cara(s, [p(1.10, -.55, .46), p(1.10, 4.52, .46), p(1.10, 4.52, 1.05), p(1.10, -.55, 1.05)], "bajo2", c); cara(s, [p(1.10, -.55, .46), p(1.10, 4.52, .46), p(0, 4.52, .44), p(0, -.55, .46)], "bajo", c)
        # brazos de las ruedas y amortiguadores
        for d in EJES: tubo(s, p(1.10, d - .36, .60), p(1.19, d - .36, .60), .075, "bajo2", 8); cara(s, [p(1.185, d - .36, .67), p(1.185, d - .36, .53), p(1.185, d, HR - .06), p(1.185, d, HR + .06)], "bajo2", (0, d, .5))
        frente_l(s, sx); popa_l(s, sx); cara(s, [p(1.10, 4.505, .62), p(1.262, 4.505, .62), p(1.262, 4.505, 1.03), p(1.10, 4.505, 1.03)], "bajo2", c); [cara(s, [p(1.10, -.790, .74), p(1.56, -.790, .74), p(1.56, -.790, 1.02), p(1.10, -.790, 1.02)], "bajo2", (sx * 1.3, y, .9)) for y in (-.6, -1.0)]
        cuad(s, p(0, -.950, GL(-.950)), p(.93, -.900, GL(-.900)), p(.93, .339, 1.586), p(0, .339, 1.586), "glacis", (0, 0, 0), "glacis"); cara(s, [p(.93, -.900, GL(-.900)), p(1.0, -.832, GL(-.832)), p(1.0, .339, 1.586), p(.93, .339, 1.586)], "glacis", (0, 0, 0), "glacis"); cara(s, [p(1.0, -.832, GL(-.832)), p(XP, -.807, 1.274), p(XP, .339, 1.586), p(1.0, .339, 1.586)], "glacis", (0, 0, 0), "glacis")
    cara(s, [(-XP, .339, 1.586), (XP, .339, 1.586), (XP, 4.501, 1.592), (-XP, 4.501, 1.592)], "techo", (0, 2, 1), "techo")
    morro(s); capo(s); conductor(s); luces(s); cierre(s); popa(s)
def morro(s):
    """Chapa del frente, algo en punta, y la curva de abajo."""
    c = (0, -.3, .9); P = lambda x, k: [(x, -.950 + k, GL(-.950 + k)), (x, -.950 + k, .700), (x, -.922 + k, .590), (x, -.845 + k, .500), (x, -.700, .462), (x, -.55, .460)]
    A, B, C = P(-.93, .05), P(0, 0), P(.93, .05)
    for i in range(5):
        for U, V in ((A, B), (B, C)): cuad(s, U[i], V[i], V[i + 1], U[i + 1], "morro" if i < 3 else "bajo", c, "morro" if i < 3 else None)
    for sx, L in ((1, C), (-1, A)):
        cara(s, L + [(sx * .93, -.55, 1.30)], "bajo2", c)
        cuad(s, L[0], (sx * 1.0, -.832, GL(-.832)), (sx * 1.0, -.832, .700), L[1], "morro", c, "esq_%d" % sx); tubo(s, (sx * .88, *MOT), (sx * 1.03, *MOT), .295, "verde2", 20, chart="mf_%d" % sx); tubo(s, (sx * 1.03, *MOT), (sx * 1.20, *MOT), .215, "bajo2", 14)
        for k in range(12): w = 2 * math.pi * k / 12; tubo(s, (sx * 1.03, MOT[0] + .255 * math.sin(w), MOT[1] + .255 * math.cos(w)), (sx * 1.045, MOT[0] + .255 * math.sin(w), MOT[1] + .255 * math.cos(w)), .016, "verde2", 5)
        # argollas de izado y ganchos de remolque
        y = -1.018; anillo(s, (sx * .886, y, 1.153), (1, 0, 0), .118, .058, .060, "verde2", 16); caja(s, sx * .856, sx * .916, -1.03, -.88, .955, 1.10, "verde2"); caja(s, sx * .83, sx * .905, -1.035, -.90, .835, .945, "verde2"); tubos(s, [(sx * .872, -1.01, .925), (sx * .872, -1.085, .905), (sx * .872, -1.085, .845), (sx * .872, -1.03, .815)], .019, "metal", 6)
    for x, h in ((-.672, .779), (-.369, .752), (-.052, .730), (.107, .733), (.403, .748), (.690, .775)): y = -.950 + .05 * abs(x) / .93; tubo(s, (x, y + .03, h), (x, y - .035, h - .010), .036, "verde2", 10, tapa="verde2"); tubo(s, (x, y - .036, h - .010), (x, y - .038, h - .010), .018, "hondo", 8)
    tubo(s, (-.231, -.92, .980), (-.231, -1.005, .970), .056, "verde2", 12, .040)
def frente_l(s, sx):
    """Chapa de detras de los faros."""
    p = lambda x, d, h: (sx * x, d, h); cara(s, [p(1.0, -.832, GL(-.832)), p(XP, -.807, 1.274), p(XP, -.807, 1.000), p(1.0, -.832, 1.000)], "morro", (0, 0, 1), "fre_%d" % sx); cara(s, [p(1.0, -.832, 1.0), p(1.0, -.832, .70), p(1.0, -.55, .70), p(1.0, -.55, 1.05)], "bajo2", (0, -.6, .9))
def luces(s):
    """Cajon de las luces, los dos faros de cada lado y su visera."""
    for sx in (1, -1):
        p = lambda x, d, h, sx=sx: (sx * x, d, h); extr(s, [(-.945, .867), (-.945, 1.000), (-.800, 1.015), (-.800, .867)], sx * 1.105, sx * 1.582, "verde2", kinds={0: "morro"}, charts={0: "lz_%d" % sx})
        A = [(1.222, 1.012), (1.215, 1.170), (1.262, 1.250), (1.335, 1.288), (1.462, 1.288), (1.535, 1.250), (1.572, 1.180), (1.566, 1.008)]; n = len(A); c = p(1.39, -.95, 1.12)
        for i in range(n - 1):
            (a, h), (b, g) = A[i], A[i + 1]; fa, fb = [(-1.090 if j in (2, 3, 4, 5) else -1.075 if j in (1, 6) else -1.028) for j in (i, i + 1)]; ta, tb = [(-.830 if v > 1.2 else -.845) for v in (h, g)]
            cuad(s, p(a, fa, h), p(b, fb, g), p(b, tb, g), p(a, ta, h), "verde", c, "vis_%d" % sx); e = lambda x, z: (x + (1.394 - x) * .055, z + (1.10 - z) * .055); (a1, h1), (b1, g1) = e(a, h), e(b, g); m = p((a + b) / 2 * 1.02 - .028, -.95, (h + g) / 2 + .2 * ((h + g) / 2 - 1.12)); cuad(s, p(a1, fa, h1), p(b1, fb, g1), p(b1, tb, g1), p(a1, ta, h1), "visera_i", m); cuad(s, p(a, fa, h), p(b, fb, g), p(b1, fb, g1), p(a1, fa, h1), "verde2", p(1.39, 0, 1.12))
        prisma(s, [p(x, -.965, h) for x, h in ((1.255, 1.040), (1.530, 1.040), (1.545, 1.120), (1.520, 1.210), (1.265, 1.210), (1.240, 1.120))], (0, .05, 0), "verde2", "verde2")
        for x, k in ((1.322, "faro"), (1.449, "faro_n")): tubo(s, p(x, -.955, 1.142), p(x, -1.000, 1.142), .058, "verde2", 14, tapas=False); cara(s, [p(x + .055 * math.cos(w), -.992, 1.142 + .055 * math.sin(w)) for w in (2 * math.pi * k_ / 14 for k_ in range(14))], k, p(x, 0, 1.142), "far%d_%d" % (round(x * 100), sx))
def cierre(s):
    """Soporte del cierre de marcha y el propio cierre, plegado sobre el glacis."""
    c = (0, -1.1, 1.1); prisma(s, [(x, -.985, h) for x, h in ((-.235, 1.06), (.305, 1.06), (.305, .930), (-.235, .930))], (0, .045, 0), "verde2")
    for x in (-.20, .035, .27): extr(s, [(-1.235, 1.285), (-1.150, 1.285), (-.960, 1.170), (-.960, .935), (-.990, .935), (-1.200, 1.190)], x - .013, x + .013, "verde2")
    tubo(s, (-.337, -1.215, 1.240), (.473, -1.215, 1.240), .026, "metal", 10)
    for a, b in ((-.335, -.215), (.285, .460)):
        n = 7
        for k in range(n): x = a + (b - a) * (k + .5) / n; tubo(s, (x - .008, -1.215, 1.240), (x + .008, -1.215, 1.240), .050, "muelle", 12)
    for x in (-.115, .150): tubo(s, (x - .05, -1.215, 1.240), (x + .05, -1.215, 1.240), .043, "verde2", 10)
    caja(s, -.345, .446, -1.165, -1.120, 1.075, 1.125, "verde2"); caja(s, -.235, .293, -1.135, -1.055, 1.318, 1.372, "verde2")
    # patas en V, cuna y brazo de cierre
    f = lambda x, t, o: (x, -1.10 + 1.115 * t - .235 * o, 1.340 + .270 * t + .972 * o)                                     # t a lo largo del cierre, o hacia arriba
    for sg_ in (1, -1):
        a, b = .028 + sg_ * .165, .028 + sg_ * .055; L = [(a - .024, 0), (a + .024, 0), (b + .022, .62), (b - .022, .62)]; prisma(s, [f(x, t, .050) for x, t in L], sg.sub(f(0, 0, -.030), f(0, 0, .050)), "verde2"); prisma(s, [f(x + (k) * .010, t, .066) for (x, t), k in zip(L, (-1, 1, 1, -1))], sg.sub(f(0, 0, .050), f(0, 0, .066)), "verde2")
    caja(s, -.10, .155, -1.10 + 1.115 * .60, -1.10 + 1.115 * .68, 1.46, 1.575, "verde2")
    C = f(.028, .74, .155); n = 7; W = [math.pi * (1.0 + k / n) for k in range(n + 1)]; g = lambda r, w, e: (C[0] + r * math.cos(w), C[1] - .235 * r * math.sin(w) + e, C[2] + .972 * r * math.sin(w))
    for a, b in zip(W, W[1:]):
        m = g(.135, (a + b) / 2, 0)
        for r in (.118, .155): cara(s, [g(r, a, -.035), g(r, b, -.035), g(r, b, .035), g(r, a, .035)], "verde2", m)
        for e in (-.035, .035): cara(s, [g(.118, a, e), g(.155, a, e), g(.155, b, e), g(.118, b, e)], "verde2", m)
    for sg_ in (1, -1): x = .028 + sg_ * .136; prisma(s, [f(x - .020, .72, .150), f(x + .020, .72, .150), f(x + .020 + sg_ * .02, .985, .115), f(x - .020 + sg_ * .02, .985, .115)], sg.sub(f(0, 0, .06), f(0, 0, .115)), "verde2")
    tubo(s, f(.200, .93, .10), f(-.145, .93, .10), .016, "verde2", 6); tubo(s, f(.20, .93, .10), f(.20, .99, .03), .012, "verde2", 6)
def capo(s):
    """Capo del motor: cajon bajo a la derecha, con el frente inclinado."""
    c = (-.6, .4, 1.4); Fp = [(x, a, GL(a) if a < .339 else 1.587) for x, a, _ in CAPO]; Fc = [(x, b, HC) for x, _, b in CAPO]; D = 1.285
    for i in range(3): cuad(s, Fp[i], Fp[i + 1], Fc[i + 1], Fc[i], "capo_f", c, "capo_f%d" % i)
    T_ = Fc + [(.560, 1.170, HC), (-1.40, 1.170, HC), (-1.575, 1.285, HC)]
    cara(s, [Fc[0], Fc[1], T_[5], T_[6]], "capo", c, "capo"); cara(s, [Fc[1], Fc[2], T_[5]], "capo", c, "capo"); cara(s, [Fc[2], Fc[3], T_[4], T_[5]], "capo", c, "capo")
    cara(s, [Fp[3], Fc[3], T_[4], (.560, 1.170, 1.587)], "verde2", c); cara(s, [T_[4], T_[5], (-1.40, 1.17, 1.588), (.56, 1.17, 1.588)], "verde2", c); cara(s, [T_[5], T_[6], (-1.575, 1.285, 1.588), (-1.40, 1.17, 1.588)], "verde2", c); [cara(s, L, "costado", c, "capo_l") for L in ([Fp[0], Fc[0], (-1.575, .339, 1.586)], [Fc[0], T_[6], (-1.575, .339, 1.586)], [(-1.575, .339, 1.586), T_[6], (-1.575, 1.285, 1.588)])]
    z = HC + .004; extr(s, [(-.02, HC + .001), (1.020, HC + .001), (1.020, HC + .012), (-.02, HC + .012)], -1.520, -1.050, "verde2", kinds={2: "rejilla"}, charts={2: "escape"}); extr(s, [(-.14, HC + .001), (1.10, HC + .001), (1.10, HC + .010), (-.14, HC + .010)], -.630, -.215, "verde2", kinds={2: "rejilla"}, charts={2: "toma"})
    # deflector del escape, setas, tapas y asas
    n = 5; W = [math.pi / 2 * k / n for k in range(n + 1)]; E = [(-1.560 + .36 * math.sin(w), 1.05 + .22 * math.cos(w)) for w in W]
    dentro = lambda q, z, e=0.0: (q[0] - .012 - e if z else q[0] + .012, q[1] - .05 if z else q[1] + .012, HC + (.100 if z else 0)); fuera = lambda q, z: (q[0] - .020 if z else q[0], q[1] - .062 if z else q[1], HC + (.100 if z else 0))
    for a, b in zip(E, E[1:]):
        F1, F2 = [fuera(a, 0), fuera(b, 0), fuera(b, 1), fuera(a, 1)], [dentro(a, 0), dentro(b, 0), dentro(b, 1), dentro(a, 1)]; u, w = (a[0] + b[0]) / 2 + 1.56, (a[1] + b[1]) / 2 - 1.05; cuad(s, *F1, "verde2", (-1.56 + 2 * u, 1.05 + 2 * w, HC)); cuad(s, *F2, "verde2", (-1.56 - u, 1.05 - w, HC)); cuad(s, F1[3], F1[2], F2[2], F2[3], "verde2", med(F1[:2]))
    tubo(s, (-1.264, -.215, 1.520), (-1.264, -.275, 1.555), .055, "verde2", 12, .046); tubo(s, (-.92, 1.075, HC), (-.92, 1.075, HC + .030), .062, "verde2", 14)
    for x, d in ((-.42, -.21), (-.95, 1.13)): caja(s, x - .05, x + .05, d - .025, d + .025, HC, HC + .035, "verde2")
    asa(s, (-1.00, .20, HC), (-1.00, .32, HC), (0, 0, .035)); asa(s, (-.75, .95, HC), (-.87, .95, HC), (0, 0, .035)); asa(s, (.10, .75, HC), (.10, .87, HC), (0, 0, .035)); caja(s, -.560, -.500, -.300, -.215, 1.545, 1.605, "verde2")
def conductor(s):
    """Escotilla en forma de gota, su resguardo con los periscopios y las tapas de las baterias."""
    X, D, R = .914, .800, .300; P = [(X + R * math.sin(math.radians(a)), D + R * math.cos(math.radians(a))) for a in range(150, 391, 20)] + [(1.262, .955), (1.300, .900), (1.290, .840)]
    prisma(s, [(x, d, 1.648) for x, d in P], (0, 0, -.058), "escotilla", "verde2", "esc_c"); tubo(s, (1.245, .885, 1.648), (1.245, .885, 1.668), .040, "verde2", 12)
    asa(s, (.80, .60, 1.648), (1.02, .60, 1.648), (0, 0, .055), .012); asa(s, (.86, 1.02, 1.648), (.98, 1.02, 1.648), (0, 0, .055), .012)
    G_ = [(.560, .600), (.545, .420), (.640, .345), (.905, .335), (1.170, .345), (1.265, .420), (1.250, .560)]; I_ = [(.640, .600), (.630, .465), (.690, .425), (.905, .418), (1.125, .425), (1.185, .465), (1.170, .560)]; h0, h1 = 1.586, 1.690
    for i in range(6): a, b, u, v = G_[i], G_[i + 1], I_[i], I_[i + 1]; m = ((a[0] + b[0] + u[0] + v[0]) / 4, (a[1] + b[1] + u[1] + v[1]) / 4, 1.63); cara(s, [(*a, h0), (*b, h0), (*b, h1), (*a, h1)], "verde2", m, "per%d" % i); cara(s, [(*u, h0), (*v, h0), (*v, h1), (*u, h1)], "hondo", m); cuad(s, (*a, h1), (*b, h1), (*v, h1), (*u, h1), "verde2", m)
    for q in (0, 6): a, u = G_[q], I_[q]; cara(s, [(*a, h0), (*u, h0), (*u, h1), (*a, h1)], "verde2", (.905, .45, 1.63))
    for x, d, gi in ((.590, .470, 1.2), (.905, .378, 0), (1.215, .470, -1.2)): cg, sn = math.cos(gi), math.sin(gi); f = lambda i, j, e, x=x, d=d, cg=cg, sn=sn: (x + i * cg + j * sn, d - i * sn + j * cg, 1.690 + e); extr(s, [(-.040, 0), (.040, 0), (.030, .022), (-.030, .022)], -.095, .095, "verde2", f=f); cara(s, [f(i, -.041, e) for i, e in ((-.085, -.075), (.085, -.075), (.085, -.012), (-.085, -.012))], "cristal", (.905, .6, 1.6))
    # tapas de las baterias sobre el glacis
    for n, L in enumerate(([(.905, -.745), (.870, -.700), (.870, -.420), (.905, -.380), (1.500, -.380), (1.535, -.415), (1.535, -.690), (1.500, -.735)], [(1.205, -.355), (1.170, -.320), (1.170, .270), (1.205, .305), (1.500, .305), (1.535, .270), (1.535, -.320), (1.500, -.355)])): prisma(s, [GV(x, d, .020) for x, d in L], tuple(u - v for u, v in zip(GV(0, 0, -.004), GV(0, 0, .020))), "glacis", "verde2", "bat%d" % n)
    B = lambda x, d, l, w, e: caja(s, -l, l, -w, w, -.004, e, "verde2", f=lambda a, b, o, x=x, d=d: GV(x + a, d + b, o))
    for x, d, l, w, e in ((1.03, -.770, .045, .030, .045), (1.36, -.770, .045, .030, .045), (1.14, -.17, .035, .045, .045), (1.14, .16, .035, .045, .045), (1.20, -.760, .020, .030, .060), (.905, -.345, .012, .045, .050), (.62, -.86, .055, .025, .050), (.60, -.44, .050, .030, .050), (-.38, -.60, .055, .030, .055), (-1.05, -.62, .055, .030, .055), (-1.20, -.44, .060, .035, .055)): B(x, d, l, w, e)
    for x, d in ((.24, -.42), (-.40, -.40), (-.72, -.34), (.55, -.10), (1.35, .02), (-1.30, -.70), (.80, .10)): tubo(s, GV(x, d), GV(x, d, .040), .016, "verde2", 6)
    for x, d in ((-.52, -.83), (.52, -.80)): asa(s, GV(x - .04, d), GV(x + .04, d), (0, -.01, .030), .007)
    tubo(s, GV(.68, -.82), GV(.68, -.82, .028), .075, "verde2", 14, .060)
    for i in range(14): d = -.30 + .60 * (i + .5) / 14; caja(s, -.012, .012, -.017, .017, 0, .012, "verde2", f=lambda a, b, o, d=d: GV(.478 + a, d + b, o))
    tubo(s, (-1.358, 1.509, 1.588), (-1.358, 1.509, 1.606), .100, "verde2", 18); prisma(s, [(x, d, 1.600) for x, d in ((.645, 1.255), (1.195, 1.255), (1.195, 1.525), (.645, 1.525))], (0, 0, -.012), "rejilla", "verde2", "aire")
    caja(s, 1.40, 1.47, 1.47, 1.55, 1.589, 1.66, "verde2"); asa(s, (1.36, .72, 1.588), (1.36, .82, 1.588), (0, 0, .05), .010)

# ----------------------------------------------------------------------------- popa
YP = 4.520
def popa_l(s, sx):
    """Azada de anclaje plegada, aleta, argolla y luz de un lado."""
    p = lambda x, d, h: (sx * x, d, h); c = (0, 4, 1.2)
    cara(s, [p(XP, 4.501, 1.023), p(XP, 4.501, 1.592), p(1.10, YP, 1.592), p(1.10, YP, 1.023)], "popa", c, "pol_%d" % sx)
    cuad(s, p(1.10, 4.50, 1.030), p(XP, 4.501, 1.023), p(1.612, 4.946, .800), p(1.262, 4.946, .800), "aleta", p(1.4, 4.6, .5), "ale_%d" % sx); cuad(s, p(1.262, 4.946, .800), p(1.612, 4.946, .800), p(1.612, 4.950, .752), p(1.262, 4.950, .752), "aleta", p(1.4, 4.6, .8), "ala_%d" % sx); cuad(s, p(1.10, 4.50, 1.022), p(XP, 4.501, 1.015), p(1.606, 4.940, .752), p(1.262, 4.940, .752), "bajo", p(1.4, 4.7, 1.5)); cara(s, [p(XP, 4.501, 1.023), p(1.612, 4.946, .800), p(1.612, 4.950, .752), p(XP, 4.501, .985)], "aleta", p(1.2, 4.7, .9))
    anillo(s, p(1.545, 4.625, 1.481), (1, 0, 0), .094, .052, .060, "verde2", 16); caja(s, sx * 1.505, sx * 1.545, 4.50, 4.62, 1.385, 1.575, "verde2"); tubo(s, p(1.500, YP - .02, 1.145), p(1.500, 4.600, 1.145), .046, "verde2", 12); cara(s, [p(1.500 + .036 * math.cos(w), 4.602, 1.145 + .036 * math.sin(w)) for w in (2 * math.pi * k / 10 for k in range(10))], "piloto", c)
    # chapas laterales, doblez de arriba, pala con su arco y brazo
    for x0, x1, L in ((1.418, 1.445, [(4.560, 1.615), (4.790, 1.640), (4.845, 1.560), (4.862, 1.440), (4.835, 1.310), (4.780, 1.230), (4.640, 1.260), (4.560, 1.330)]), (.712, .738, [(4.560, 1.615), (4.790, 1.640), (4.845, 1.560), (4.862, 1.440), (4.820, 1.250), (4.790, 1.000), (4.790, .560), (4.560, .560)])): extr(s, L, sx * x0, sx * x1, "verde2", lado="azada")
    extr(s, [(4.580, 1.600), (4.780, 1.622), (4.828, 1.548), (4.843, 1.445), (4.800, 1.395), (4.700, 1.375), (4.580, 1.375)], sx * .738, sx * 1.418, "azada", lado=False, charts={0: "az0_%d" % sx, 1: "az0_%d" % sx, 2: "az1_%d" % sx, 3: "az1_%d" % sx, 4: "az2_%d" % sx, 5: "az2_%d" % sx})
    A = [(.738, 1.375), (1.10, 1.375), (1.00, 1.18), (.985, .585)]; n = 6; W = [math.pi * k / n for k in range(n + 1)]; ar = [(.862 + .115 * math.cos(w), .700 + .110 * math.sin(w)) for w in W]; y = 4.640; m = p(.9, 4.4, 1.0)
    cara(s, [p(x, y, h) for x, h in ((.738, 1.375), (1.10, 1.375), (1.000, 1.180), (.985, .812), (.738, .812))], "azada", m, "az3_%d" % sx)
    for (a, h), (b, g) in zip(ar, ar[1:]): cara(s, [p(a, y, h), p(b, y, g), p(b, y, .812), p(a, y, .812)], "azada", m, "az3_%d" % sx)
    for L in ([(.738, .812), (.747, .812), (.747, .580), (.738, .580)], [(.977, .812), (.985, .812), (.985, .580), (.977, .580)]): cara(s, [p(x, y, h) for x, h in L], "azada", m, "az3_%d" % sx)
    cara(s, [p(x, y - .003, h) for x, h in ((.738, 1.375), (1.10, 1.375), (1.000, 1.180), (.985, .812), (.738, .812))], "bajo2", p(.9, 5.0, 1.0))
    cara(s, [p(.72, YP + .02, .56), p(1.02, YP + .02, .56), p(1.02, YP + .02, .84), p(.72, YP + .02, .84)], "hondo", c); tubo(s, p(.72, 4.66, .615), p(1.12, 4.66, .615), .046, "bajo2", 10)
    [extr(s, L, sx * .968, sx * 1.058, "brazo", charts={1: "bra_%d" % sx}) for L in ([(4.845, 1.330), (4.925, 1.300), (4.965, 1.180), (4.900, 1.200), (4.830, 1.270)], [(4.900, 1.200), (4.965, 1.180), (4.965, .470), (4.940, .405), (4.900, .405)])]; [extr(s, L, sx * .965, sx * 1.000, "verde2") for L in ([(4.845, 1.440), (4.600, 1.600), (4.600, 1.640), (4.800, 1.660), (4.862, 1.560), (4.880, 1.440)], [(4.845, 1.440), (4.880, 1.440), (4.870, 1.270), (4.840, 1.280)])]; tubo(s, p(.945, 4.890, 1.280), p(1.080, 4.890, 1.280), .038, "verde2", 10)
    tubos(s, [p(1.430, 4.800, 1.230), p(1.300, 4.860, 1.150), p(1.065, 4.930, 1.055)], .021, "verde2", 6)
def popa(s):
    """Chapa de popa con la puerta grande, su estribo, la manilla y el gancho."""
    c = (0, 4, 1.1); y = YP; cara(s, [(-1.10, y, .430), (1.10, y, .430), (1.10, y, 1.592), (-1.10, y, 1.592)], "popa", c, "popa"); extr(s, [(y, .405), (y + .10, .405), (y + .10, .470), (y, .500)], -1.05, 1.05, "verde2")
    P = [(.625, 1.530), (.625, .490), (.215, .490), (.055, .575), (-.095, .575), (-.250, .490), (-.605, .490), (-.605, 1.530)]; e = .075
    for L in ([P[0], P[1], P[2], P[3], (.055, 1.53)], [(.055, 1.53), P[3], P[4], (-.095, 1.53)], [(-.095, 1.53), P[4], P[5], P[6], P[7]]): cara(s, [(x, y + e, h) for x, h in L], "popa", c, "puerta")
    for a, b in zip(P, P[1:] + P[:1]): cara(s, [(a[0], y + e, a[1]), (b[0], y + e, b[1]), (b[0], y, b[1]), (a[0], y, a[1])], "verde2", (0, y, 1.0))
    extr(s, [(y, 1.548), (y + .055, 1.548), (y + .040, 1.590), (y, 1.590)], -.735, .735, "verde2")
    for h in (1.395, .620): caja(s, -.660, -.560, y + .03, y + .125, h - .045, h + .045, "verde2"); tubo(s, (-.645, y + .085, h - .075), (-.645, y + .085, h + .075), .026, "verde2", 8)
    tubo(s, (.0, y + .07, 1.020), (.0, y + .125, 1.020), .030, "verde2", 10); tubos(s, [(.0, y + .115, 1.020), (.060, y + .140, 1.005), (.120, y + .145, .965), (.200, y + .140, .850)], .015, "verde2", 6)
    tubos(s, [(.02, y + .085, .840), (-.06, y + .14, .825), (-.15, y + .15, .760), (-.20, y + .10, .640)], .020, "verde2", 6)
    z = .160; extr(s, [(y + .07, .930 + z), (y + .10, .930 + z), (y + .215, .800 + z), (y + .215, .755 + z), (y + .07, .755 + z)], -.410, -.050, "verde2")
    for x in (-.418, -.050): extr(s, [(y + .072, .925 + z), (y + .110, .925 + z), (y + .235, .800 + z), (y + .235, .755 + z), (y + .205, .755 + z)], x, x + .008, "verde2")
    for x in (.394, .152): cara_ = [(x, 1.392), (x - .160, 1.522), (x - .205, 1.480), (x - .045, 1.345)]; prisma(s, [(a, y + .112, h) for a, h in cara_], (0, -.037, 0), "verde2"); tubo(s, (x - .168, y + .110, 1.487), (x - .168, y + .135, 1.487), .024, "verde2", 9)
    caja(s, -.115, .075, y, y + .05, .430, .570, "verde2"); tubo(s, (-.020, y + .04, .490), (-.020, y + .22, .490), .042, "verde2", 10); extr(s, [(y + .17, .37), (y + .27, .38), (y + .29, .47), (y + .25, .55), (y + .17, .55)], -.052, .012, "metal")

# ----------------------------------------------------------------------------- tren de rodaje
EJES = (0.0, .682, 1.334, 1.982, 2.624, 3.267, 3.962); HR, RR = .384, .298; MOT, TEN = (-.669, .635), (4.620, .553); PASO = .1524
LOMO = [(-.420, .795), (-.02, .755), (.33, .715), (.70, .682), (1.33, .676), (1.98, .675), (2.62, .674), (3.27, .676), (3.96, .706), (4.36, .748)]      # la cadena descansa sobre las ruedas
def lazo():
    """Recorrido de la cara de dentro de la cadena, en sentido antihorario."""
    arc = lambda c, r, a, b, n: [(c[0] + r * math.cos(math.radians(a + (b - a) * k / n)), c[1] + r * math.sin(math.radians(a + (b - a) * k / n))) for k in range(n + 1)]
    H = arc(MOT, .207, 72, 236, 14) + arc((EJES[0], HR), RR, 236, 270, 5) + [(EJES[-1], HR - RR)] + arc((EJES[-1], HR), RR, 270, 292, 4) + arc(TEN, .212, 292, 440, 14) + LOMO[::-1]
    S = [math.dist(a, b) for a, b in zip(H, H[1:] + H[:1])]; n = round(sum(S) / PASO); out = []; k = 0; ac = 0.0
    for i in range(n):
        u = i * sum(S) / n
        while ac + S[k] < u: ac += S[k]; k += 1
        a, b = H[k], H[(k + 1) % len(H)]; f = (u - ac) / S[k]; out.append((a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f))
    return out
def torno(s, sx, C, P, kind, seg, chart=None, fase=0.0):
    """Perfil (x, radio), de fuera adentro del vehiculo, girado alrededor de un eje transversal en C = (d, h)."""
    f = lambda x, r, a: (sx * x, C[0] + r * math.sin(a), C[1] + r * math.cos(a))
    for (o0, r0), (o1, r1) in zip(P, P[1:]):
        m = (o1 - o0, r1 - r0); l = math.hypot(*m); nx, nr = m[1] / l, -m[0] / l
        for k in range(seg):
            a, b = 2 * math.pi * (k + fase) / seg, 2 * math.pi * (k + 1 + fase) / seg; w = (a + b) / 2; mo, mr = (o0 + o1) / 2, (r0 + r1) / 2; cara(s, [f(o0, r0, a), f(o0, r0, b), f(o1, r1, b), f(o1, r1, a)], kind, f(mo - nx * .05, mr - nr * .05, w), chart)
def disco(s, sx, C, x, r, kind, seg, chart=None, dentro=1): cara(s, [(sx * x, C[0] + r * math.sin(2 * math.pi * k / seg), C[1] + r * math.cos(2 * math.pi * k / seg)) for k in range(seg)], kind, (sx * (x - dentro), *C), chart)
def rodaje(s, sx):
    for j, d in enumerate(EJES): rueda(s, sx, j, (d, HR), RR)
    rueda(s, sx, 7, TEN, .212); motriz(s, sx); cadena(s, sx)
def rueda(s, sx, j, C, R):
    """Rueda doble: goma, llanta clara, plato hundido con su cordon y cubo con diez tornillos."""
    ch = "rue_%d_%d" % (sx, j); n = 24; g = .053 if j < 7 else .018; k_ = "goma" if j < 7 else "verde2"
    torno(s, sx, C, [(1.505, R - g), (1.510, R - .012), (1.500, R)], k_, n, ch); torno(s, sx, C, [(1.500, R), (1.418, R)], k_, n); torno(s, sx, C, [(1.350, R), (1.268, R)], k_, 16)
    torno(s, sx, C, [(1.448, .082), (1.440, .118), (1.462, .150), (1.447, R - .078), (1.500, R - g - .012), (1.505, R - g)], "plato", n, ch); torno(s, sx, C, [(1.515, .026), (1.508, .044), (1.492, .052), (1.485, .080), (1.448, .082)], "cubo", 16, ch); disco(s, sx, C, 1.518, .026, "cubo", 12, ch)
    disco(s, sx, C, 1.418, R, "bajo", n, None, -1); disco(s, sx, C, 1.350, R, "bajo", 16); disco(s, sx, C, 1.268, R, "bajo", 16, None, -1)
    for k in range(10): w = 2 * math.pi * k / 10; a = (C[0] + .098 * math.sin(w), C[1] + .098 * math.cos(w)); tubo(s, (sx * 1.440, *a), (sx * 1.462, *a), .0105, "cubo", 5)
def motriz(s, sx):
    """Rueda motriz de diez dientes, con el plato hundido."""
    D, H = MOT; Z = 10; ch = "mot_%d" % sx; pt = lambda x, r, a: (sx * x, D + r * math.sin(a), H + r * math.cos(a)); x0, x1 = 1.515, 1.549
    for k in range(Z):
        w = 2 * math.pi * (k + .3) / Z; A = [w + 2 * math.pi / Z * u for u in (-.5, -.27, -.09, .09, .27, .5)]; R = (.226, .232, .282, .282, .232, .226)
        for i in range(5):
            cara(s, [pt(x1, .180, A[i]), pt(x1, .180, A[i + 1]), pt(x1, R[i + 1], A[i + 1]), pt(x1, R[i], A[i])], "motriz", (sx * (x1 - 1), D, H), ch); m = (A[i] + A[i + 1]) / 2; cara(s, [pt(x0, R[i], A[i]), pt(x1, R[i], A[i]), pt(x1, R[i + 1], A[i + 1]), pt(x0, R[i + 1], A[i + 1])], "motriz", pt((x0 + x1) / 2, .15, m)); cara(s, [pt(x0, .16, A[i]), pt(x0, .16, A[i + 1]), pt(x0, R[i + 1], A[i + 1]), pt(x0, R[i], A[i])], "bajo2", (sx * (x0 + 1), D, H))
    C = (D, H); torno(s, sx, C, [(1.440, .075), (1.432, .108), (1.440, .130), (1.520, .165), (1.549, .180)], "motriz", 22, ch); torno(s, sx, C, [(1.452, .055), (1.440, .075)], "motriz", 16, ch); disco(s, sx, C, 1.452, .055, "hondo", 14); torno(s, sx, C, [(1.515, .19), (1.18, .19)], "bajo2", 16)
    for k in range(10): w = 2 * math.pi * (k + .3) / 10; tubo(s, pt(x1, .200, w), pt(x1 + .012, .200, w), .012, "motriz", 5)
def cadena(s, sx):
    """Cadena T136: banda continua y, encima, los conectores de los bordes, los tacos de goma y el diente guia de cada eslabon."""
    N = lazo(); n = len(N); A0, A1 = 1.205, 1.562; xm = 1.3845
    def marco(i): a, b = N[i % n], N[(i + 1) % n]; L = math.dist(a, b); T_ = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); return a, T_, (T_[1], -T_[0]), L
    ext = []
    for i in range(n): n0, n1 = marco(i - 1)[2], marco(i)[2]; m = (n0[0] + n1[0], n0[1] + n1[1]); l = math.hypot(*m); ext.append((m[0] / l, m[1] / l))
    E = lambda i, k: (N[i % n][0] + ext[i % n][0] * k, N[i % n][1] + ext[i % n][1] * k)
    for i in range(n):
        a, b, p, q = E(i, .038), E(i + 1, .038), E(i, 0), E(i + 1, 0); cm = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2); cx = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        cara(s, [(sx * A0, *a), (sx * A1, *a), (sx * A1, *b), (sx * A0, *b)], "cadena", (sx * xm, *cm)); cara(s, [(sx * A0, *p), (sx * A1, *p), (sx * A1, *q), (sx * A0, *q)], "cadena_int", (sx * xm, *cx)); [cara(s, [(sx * z, *a), (sx * z, *b), (sx * z, *q), (sx * z, *p)], "cadena_int", (sx * xm, *cm)) for z in (A0, A1)]
        o, T_, V, L = marco(i); g = lambda x, u, v: (sx * x, o[0] + T_[0] * u * L + V[0] * v, o[1] + T_[1] * u * L + V[1] * v)
        suelo = cm[1] < .12 and -.02 < cm[0] < 4.0; lomo = cm[1] > .66 and -.45 < cm[0] < 4.35
        def bloque(xa, xb, u0, u1, v0, v1, kind, k=0.0, caras=(0, 1, 2, 3, 4), ch=None):
            e = k / L; B, C = [g(xa, u0, v0), g(xb, u0, v0), g(xb, u1, v0), g(xa, u1, v0)], [g(xa + k, u0 + e, v1), g(xb - k, u0 + e, v1), g(xb - k, u1 - e, v1), g(xa + k, u1 - e, v1)]; c = g((xa + xb) / 2, (u0 + u1) / 2, (v0 + v1) / 2); F = [C] + [[B[z], B[(z + 1) % 4], C[(z + 1) % 4], C[z]] for z in range(4)]
            for z in caras: cara(s, F[z], kind, c, ch if z == 2 else None)
        bloque(1.532, 1.578, .06, .62, -.006, .046, "conector", .007, (1, 2, 3) if suelo else (0, 1, 2, 3), "con_%d" % sx); lomo or suelo or bloque(1.191, 1.237, .06, .62, -.006, .046, "conector", .007, (0, 1, 3, 4))
        bloque(1.250, 1.520, .10, .86, .034, .086, "zapata", .014, (1, 2, 3) if suelo else (0, 1, 2, 3, 4))
        if not suelo:
            c = g(xm, .5, -.03)
            for x in (1.366, 1.403): cara(s, [g(x, .25, 0), g(x, .75, 0), g(x, .62, -.075), g(x, .38, -.075)], "guia", c)
            for u, w in ((.25, .38), (.75, .62)): cara(s, [g(1.366, u, 0), g(1.403, u, 0), g(1.403, w, -.075), g(1.366, w, -.075)], "guia", c)

# ----------------------------------------------------------------------------- torre
HB, SE = 1.655, 12                                       # altura de la base y caras de cada lado del frente curvo
def HT(d): return interp([(1.80, 2.418), (2.20, 2.446), (2.657, 2.455), (4.458, 2.453)], d)                # canto del techo
def BA(u): a = math.asin(.570 / 1.562); w = a + (math.pi / 2 - a) * u; return (1.562 * math.sin(w), 2.570 - 1.180 * math.cos(w))      # planta de la base y del techo, del manual
def TE(u): a = math.asin(.530 / 1.206); w = a + (math.pi / 2 - a) * u; return (1.206 * math.sin(w), 2.657 - .944 * math.cos(w))
def CO(u, h, o=0.0):
    """Punto del frente curvo (lado izquierdo): u de la boca al costado."""
    A, B = BA(u), TE(u); g = HT(B[1]); t = (h - HB) / (g - HB); w = math.atan2(B[0], 2.62 - B[1]); return (A[0] + (B[0] - A[0]) * t + o * .91 * math.sin(w), A[1] + (B[1] - A[1]) * t - o * .91 * math.cos(w), h + o * .41)
def SP(d, h, o=0.0): return (1.562 - .4564 * (h - 1.673) + .9097 * o, d, h + .4152 * o)                      # costado plano: distancia, altura y hacia fuera
def torre(s):
    HUESO[0] = TURRET; c = (0, 3.1, 2.0)
    for sx in (1, -1):
        p = lambda P, sx=sx: (sx * P[0], P[1], P[2]); U = [k / SE for k in range(SE + 1)]
        for a, b in zip(U, U[1:]): cuad(s, p(CO(a, HB)), p(CO(b, HB)), p(CO(b, HT(TE(b)[1]))), p(CO(a, HT(TE(a)[1]))), "cono", c, "con_%d_%d" % (sx, int(a * 3 + 1e-6)))
        a_, b_, c_, d_ = [p(SP(d, h)) for d, h in ((4.458, 2.453), (3.680, HB), (3.712, 1.683), (4.437, 1.683))]; [cara(s, L, "lado", c, "lado_%d" % sx) for L in ([a_, p(CO(1, 2.455)), p(CO(1, HB)), b_], [a_, b_, c_], [a_, c_, d_])]
        # techo, por franjas, y fondo
        for a, b in zip(U, U[1:]): A, B = TE(a), TE(b); cara(s, [(0, A[1], HT(A[1]) + .012), (sx * A[0], A[1], HT(A[1])), (sx * B[0], B[1], HT(B[1])), (0, B[1], HT(B[1]) + .012)], "techo_t", c, "techo_t"); A, B = BA(a), BA(b); cara(s, [(0, A[1], HB), (sx * A[0], A[1], HB), (sx * B[0], B[1], HB), (0, B[1], HB)], "bajo", c)
        cara(s, [(0, 2.657, 2.467), (sx * 1.206, 2.657, 2.455), p(SP(4.458, 2.453)), (0, 4.458, 2.465)], "techo_t", c, "techo_t"); cara(s, [(0, 2.57, HB), (sx * 1.570, 2.57, HB), (sx * 1.570, 3.68, HB), (0, 3.68, HB)], "bajo", c); cara(s, [(0, 3.712, 1.683), (sx * 1.557, 3.712, 1.683), (sx * 1.557, 4.437, 1.683), (0, 4.437, 1.683)], "bajo", c); cara(s, [(0, 3.68, HB), p(SP(3.68, HB)), p(SP(3.712, 1.683)), (0, 3.712, 1.683)], "bajo", c)
        cara(s, [(0, 4.437, 1.683), p(SP(4.437, 1.683)), p(SP(4.458, 2.453)), (0, 4.458, 2.465)], "pared", c, "pared_%d" % sx)
        # boca del canon: marco inclinado, pared de dentro
        f = lambda x, h, o=0.0, sx=sx: (sx * x, 1.471 + (h - HB) * .443 - .914 * o, h + .405 * o)
        cuad(s, f(.455, HB), f(.570, HB), f(.530, HT(1.809)), f(.455, HT(1.809)), "verde2", c); prisma(s, [f(.445, 1.690, .030), f(.545, 1.690, .030), f(.512, 2.395, .030), f(.445, 2.395, .030)], tuple(u - v for u, v in zip(f(0, 0), f(0, 0, .030))), "marco", "verde2", "mar_%d" % sx)
        cara(s, [(sx * .455, 1.491, 1.700), (sx * .455, 1.799, 2.395), (sx * .455, 2.26, 2.395), (sx * .455, 2.26, 1.700)], "hondo", (sx * 1.2, 2.0, 2.0))
        # argollas: la grande de la proa, la de tornillo y la de atras
        A = p((.872, 1.845, 2.377)); anillo(s, A, (1, -sx * .25, 0), .076, .044, .044, "verde2", 14); caja(s, sx * .80, sx * .905, 1.86, 1.95, 2.31, 2.42, "verde2")
        anillo(s, p((.514, 1.932, 2.548)), (1, -sx * .6, 0), .054, .032, .022, "verde2", 12); tubo(s, p((.514, 1.932, 2.43)), p((.514, 1.932, 2.50)), .030, "verde2", 8); anillo(s, p((1.103, 4.266, 2.538)), (1, 0, 0), .088, .048, .042, "verde2", 16); caja(s, sx * 1.082, sx * 1.124, 4.180, 4.352, 2.445, 2.520, "verde2")
        costado_t(s, sx); trasera(s, sx)
    cara(s, [(-.455, 1.491, 1.700), (.455, 1.491, 1.700), (.455, 2.26, 1.700), (-.455, 2.26, 1.700)], "hondo", (0, 2, 1)); cara(s, [(-.455, 1.80, 2.395), (.455, 1.80, 2.395), (.455, 2.26, 2.395), (-.455, 2.26, 2.395)], "hondo", (0, 2, 3)); cara(s, [(-.455, 2.26, 1.70), (.455, 2.26, 1.70), (.455, 2.26, 2.395), (-.455, 2.26, 2.395)], "hondo", (0, 3, 2)); cara(s, [(-.455, 1.471, HB), (.455, 1.471, HB), (.455, 1.491, 1.700), (-.455, 1.491, 1.700)], "verde2", c); cara(s, [(-.455, 1.799, 2.395), (.455, 1.799, 2.395), (.455, 1.809, HT(1.809) + .002), (0, 1.809, HT(1.809) + .014), (-.455, 1.809, HT(1.809) + .002)], "verde2", c)
    bustle(s); tejado(s); visor(s); cupula(s); antena(s); HUESO[0] = BODY
def costado_t(s, sx):
    """Puerta lateral con su bisagra, cierres y asideros; a la izquierda, ademas, el bidon y la pala."""
    p = lambda d, h, o=0.0: (lambda P: (sx * P[0], P[1], P[2]))(SP(d, h, o)); B = lambda d0, d1, h0, h1, o, k="verde2": prisma(s, [p(a, h, o) for a, h in ((d0, h0), (d1, h0), (d1, h1), (d0, h1))], sg.sub(p(d0, h0, -.004), p(d0, h0, o)), k, "verde2")
    tubo(s, p(3.464, 2.415, .012), p(3.500, 1.690, .012), .013, "verde2", 6)
    for h, d in ((2.272, 3.470), (1.852, 3.492)): tubo(s, p(d, h + .055, .018), p(d, h - .055, .018), .026, "verde2", 8); B(d - .125, d + .055, h - .018, h + .018, .022)
    for d, h, l in ((2.870, 1.782, .055), (3.410, 1.757, .055), (4.055, 1.840, .030)): B(d - l, d + l, h - .018, h + .018, .028)
    B(4.135, 4.225, 1.755, 1.815, .024); tubo(s, p(4.225, 1.805, .035), p(4.265, 1.805, .035), .026, "goma", 8); B(3.700, 3.735, 2.335, 2.400, .022); B(2.665, 2.695, 2.335, 2.390, .020)
    q = lambda P: (sx * P[0], P[1], P[2]); prisma(s, [q(CO(u, h, .040)) for u, h in ((.60, 2.330), (.64, 2.330), (.64, 2.410), (.60, 2.410))], sg.sub(q(CO(.6, 2.33)), q(CO(.6, 2.33, .040))), "verde2")
    if sx > 0:
        L = [(4.105, 1.925), (4.135, 1.895), (4.410, 1.895), (4.440, 1.925), (4.452, 2.320), (4.418, 2.355), (4.158, 2.365), (4.118, 2.330)]; prisma(s, [p(d, h, .185) for d, h in L], sg.sub(p(4.3, 2.2, .020), p(4.3, 2.2, .185)), "bidon", "bidon", "bidon", True); caja(s, p(0, 2.365, .10)[0] - .030, p(0, 2.365, .10)[0] + .030, 4.20, 4.30, 2.395, 2.450, "bidon"); B(4.120, 4.440, 1.872, 1.892, .070)
        tubos(s, [p(4.085, 2.085, .04), p(4.112, 2.080, .192), p(4.450, 2.050, .192), p(4.470, 2.045, .02)], .010, "correa", 4); tubos(s, [p(4.270, 2.362, .06), p(4.270, 2.360, .192), p(4.262, 1.898, .192), p(4.262, 1.892, .08)], .010, "correa", 4)
        prisma(s, [p(d, h, .070) for d, h in ((2.500, 2.445), (2.530, 2.505), (2.590, 2.550), (2.670, 2.565), (2.757, 2.555), (2.757, 2.350), (2.710, 2.300), (2.630, 2.285), (2.555, 2.330), (2.510, 2.390))], sg.sub(p(0, 0, .058), p(0, 0, .070)), "negro", "negro", None, "negro"); tubo(s, p(2.700, 2.440, .078), p(3.860, 2.425, .060), .017, "verde2", 7); tubo(s, p(3.740, 2.427, .060), p(3.870, 2.425, .060), .026, "verde2", 7); [B(d - .02, d + .02, 2.395, 2.460, .075) for d in (2.800, 3.010, 3.760)]
def trasera(s, sx):
    """Baca de varilla y los dos cofres de cada lado de la trasera."""
    p = lambda x, d, h: (sx * x, d, h); A = lambda h: [p(1.215 + (2.45 - h) * .20, 4.455, h), p(1.330, 4.560, h), p(1.335, 4.640, h), p(1.270, 4.745, h), p(1.130, 4.785, h), p(.700, 4.815, h), p(.640, 4.760, h)]
    for h in (1.790, 1.975, 2.160, 2.345): tubos(s, A(h), .0125, "verde2", 5)
    for i, t in ((1, .5), (3, .5), (4, .30), (4, .75)): P = [mez(A(h)[i], A(h)[i + 1], t) for h in (1.790, 2.345)]; tubo(s, *P, .0125, "verde2", 5, None, False)
    for x in (.80, .98, 1.16): tubo(s, p(x, 4.45, 1.790), p(x, 4.79, 1.790), .010, "verde2", 5, None, False)
    caja(s, sx * .66, sx * 1.22, 4.440, 4.500, 1.700, 1.745, "verde2")
    for n, (x0, x1, d0, d1, h0, h1) in enumerate(((.675, 1.262, 4.970, 4.932, 2.080, 2.352), (.776, 1.372, 4.950, 4.927, 1.780, 2.054))):
        T_ = [p(x0, d0 - .170, h1), p(x0, d0, h1), p(x1 - .03, d1, h1), p(x1, d1 - .03, h1), p(x1, d1 - .145, h1)]; m = p((x0 + x1) / 2, 4.9, (h0 + h1) / 2); dn = lambda P, h0=h0: (P[0], P[1], h0)
        cara(s, T_, "cofre", m, "cft%d_%d" % (n, sx)); cara(s, [dn(P) for P in T_], "bajo", m); [cara(s, [a, b, dn(b), dn(a)], "cofre", m, "cf%d%s_%d" % (n, "abbcd"[i] if i < 4 else "e", sx)) for i, (a, b) in enumerate(zip(T_, T_[1:] + T_[:1]))]
        caja(s, sx * (x0 + .20), sx * (x0 + .26), d0 - .03, d0 + .008, h1 - .035, h1 + .012, "verde2"); caja(s, sx * (x1 - .012), sx * (x1 + .014), d1 - .10, d1 - .04, h0 + .02, h0 + .06, "verde2")
def bustle(s):
    """Cajon trasero de la torre, con sus dos puertas, bisagras, cierres y la trampilla de los proyectiles."""
    c = (0, 4.7, 2.05); X = .583; d0, d1, h0, h1 = 4.440, 4.985, 1.675, 2.449
    cara(s, [(-X, d1, h0), (X, d1, h0), (X, d1, h1), (-X, d1, h1)], "trasera", c, "trasera"); cara(s, [(-X, d0, h1), (X, d0, h1), (X, d1, h1), (-X, d1, h1)], "techo_t", c, "bus_t"); cara(s, [(-X, d0, h0), (X, d0, h0), (X, d1, h0), (-X, d1, h0)], "bajo", c); [cara(s, [(sx * X, d0, h0), (sx * X, d1, h0), (sx * X, d1, h1), (sx * X, d0, h1)], "trasera", c, "bus_%d" % sx) for sx in (1, -1)]
    for sx in (1, -1):
        b = lambda x0, x1, z0, z1, e=.028, k="verde2", sx=sx: caja(s, sx * x0, sx * x1, d1 - .004, d1 + e, z0, z1, k)
        for z in (2.335, 1.800): tubo(s, (sx * .600, d1 - .012, z - .090), (sx * .600, d1 - .012, z + .090), .024, "verde2", 8); b(.475, .590, z - .035, z + .035, .016)
        b(.145, .180, 2.075, 2.420, .030); b(.258, .294, 1.760, 2.070, .030); b(.105, .222, 2.385, 2.462, .060); b(.215, .335, 1.730, 1.790, .050); b(.170, .300, 2.035, 2.100, .055); tubo(s, (sx * .235, d1 + .05, 2.068), (sx * .235, d1 + .085, 2.068), .030, "verde2", 9); tubos(s, [(sx * .250, d1 + .075, 2.068), (sx * .37, d1 + .10, 2.058), (sx * .515, d1 + .100, 2.032)], .014, "verde2", 6)
    caja(s, -.045, .045, d1 - .004, d1 + .040, 1.945, 2.010, "verde2"); caja(s, -.035, .060, d1 - .004, d1 + .022, 1.768, 1.800, "verde2"); tubo(s, (-.150, d1 + .02, 1.745), (-.150, d1 + .02, 1.830), .018, "verde2", 6); caja(s, .110, .170, d1 - .004, d1 + .030, 1.775, 1.808, "verde2")
def tejado(s):
    """Escotilla del tirador, tapas y cajas del techo."""
    z = lambda x, d, e: (x, d, HT(max(d, 1.8)) + .012 * (1 - abs(x) / 1.206) + e)
    P = [(.620, 2.810), (.565, 2.865), (.565, 3.500), (.620, 3.560), (1.090, 3.560), (1.145, 3.500), (1.145, 2.865), (1.090, 2.810)]; prisma(s, [z(x, d, .052) for x, d in P], (0, 0, -.060), "escotilla", "verde2", "esc_t"); asa(s, z(.78, 2.92, .052), z(.93, 2.92, .052), (0, 0, .045), .011); [caja(s, x - .035, x + .035, 3.545, 3.615, 2.450, 2.520, "verde2") for x in (.69, 1.02)]
    prisma(s, [z(x, d, .026) for x, d in ((-.470, 1.880), (.560, 1.880), (.560, 2.440), (-.470, 2.440))], (0, 0, -.034), "techo_t", "verde2", "tapa_c"); caja(s, -.45, .54, 2.440, 2.470, 2.455, 2.500, "verde2")
    prisma(s, [z(x, d, .042) for x, d in ((.215, 2.480), (.456, 2.480), (.456, 3.550), (.215, 3.550))], (0, 0, -.050), "techo_t", "verde2", "tapa_l"); caja(s, .090, .456, 3.555, 3.790, 2.455, 2.560, "caja_t", charts={2: "caja_r"})
    caja(s, -.460, -.235, 1.715, 1.870, 2.425, 2.555, "verde2"); cara(s, [(-.435, 1.713, 2.445), (-.260, 1.713, 2.445), (-.260, 1.713, 2.535), (-.435, 1.713, 2.535)], "hondo", (0, 2, 2.5)); extr(s, [(1.660, 2.300), (1.700, 2.300), (1.790, 2.430), (1.715, 2.430)], -.44, -.25, "verde2")
    tubo(s, (.60, 3.68, 2.500), (.60, 4.02, 2.500), .030, "verde2", 8); tubo(s, (.60, 3.62, 2.500), (.60, 3.68, 2.500), .040, "verde2", 8)
def visor(s):
    """Capucha del anteojo panoramico, vuelta hacia atras como en la foto del 14: medio cilindro delante y ventana inclinada detras."""
    X, w = .704, .178; c = (X, 2.55, 2.68); G_ = [(2.300, 2.440), (2.306, 2.695), (2.330, 2.742), (2.390, 2.800), (2.480, 2.842), (2.585, 2.876), (2.716, 2.906)]; F_ = [(2.795, 2.655), (2.780, 2.600), (2.600, 2.545), (2.560, 2.440)]
    # planta por alturas: a cada x corresponde un retranqueo del frente redondo
    xs = [-1, -.92, -.70, -.38, 0, .38, .70, .92, 1]; r = [.135, .085, .035, .009, 0, .009, .035, .085, .135]
    P = lambda i, q: (X + xs[i] * w, q[0] + r[i] * max(0, 1 - (q[0] - 2.30) / .42), q[1] - (.035 * abs(xs[i]) ** 6 if q[1] > 2.74 else 0))
    for i in range(8):
        for a, b in zip(G_, G_[1:]): cuad(s, P(i, a), P(i + 1, a), P(i + 1, b), P(i, b), "visor_p", c, "visor")
    for i in (0, 8):
        L = [P(i, q) for q in G_]; B = [(X + xs[i] * w, *q) for q in F_]; cara(s, L[:3] + [B[2], B[3]], "visor_p", c, "visor_%d" % i); cara(s, L[2:] + [B[0], B[1], B[2]], "visor_p", c, "visor_%d" % i)
    a, b, e = G_[-1], F_[0], F_[1]; cara(s, [(X - w, *b), (X + w, *b), (X + w, *e), (X - w, *e)], "visor_p", c); cara(s, [(X - w, *e), (X + w, *e), (X + w, *F_[2]), (X - w, *F_[2])], "bajo2", c); cara(s, [(X - w, *F_[2]), (X + w, *F_[2]), (X + w, *F_[3]), (X - w, *F_[3])], "visor_p", c)
    n = (0, .954, .300); m = lambda x, t, o: (X + x, a[0] + (b[0] - a[0]) * t + n[1] * o, a[1] - .006 + (b[1] - a[1]) * t + n[2] * o); cara(s, [m(w, 1, 0), m(-w, 1, 0)] + [P(i, a) for i in range(9)], "visor_p", c)
    R = [(-.150, .10), (-.120, -.01), (.120, -.01), (.150, .10), (.150, .92), (.120, 1.03), (-.120, 1.03), (-.150, .92)]; I_ = [(-.112, .20), (-.095, .13), (.095, .13), (.112, .20), (.112, .82), (.095, .89), (-.095, .89), (-.112, .82)]; prisma(s, [m(x, t, .016) for x, t in R], (0, -.0153, -.0048), "marco_v", "verde2", "marco_v"); cara(s, [m(x, t, .018) for x, t in I_], "cristal", c, "cristal_v")
    caja(s, X + w - .01, X + w + .018, 2.462, 2.480, 2.770, 2.815, "verde2")
def cupula(s):
    """Cupula del jefe, a la derecha, con su tapa y la ametralladora de 12,70."""
    X, D = -.730, 3.650; t = lambda h: (X, D, h); tubo(s, t(2.450), t(2.505), .445, "verde2", 28, .435); tubo(s, t(2.505), t(2.530), .435, "verde2", 28, .395); tubo(s, t(2.530), t(2.560), .372, "escotilla", 28, .355, chart="cup"); caja(s, X - .10, X + .10, D + .36, D + .47, 2.500, 2.590, "verde2"); caja(s, X - .06, X + .06, D - .10, D - .03, 2.556, 2.625, "verde2"); asa(s, (X - .15, D + .12, 2.560), (X + .15, D + .12, 2.560), (0, 0, .045), .012)
    P = [(2.830, 2.985), (3.060, 2.985), (3.090, 2.760), (3.330, 2.570), (3.330, 2.510), (3.120, 2.510), (2.890, 2.690)]
    for sg_ in (1, -1): x = X + sg_ * .060; cara_ = [(x, *q) for q in P]; n = len(P); [cara(s, [(x + e, *q) for q in L], "verde2", (x, 3.0, 2.75)) for e in (.012, -.012) for L in (P[:3] + P[5:], P[2:6])]; [cara(s, [(x - .012, *P[i]), (x + .012, *P[i]), (x + .012, *P[(i + 1) % n]), (x - .012, *P[(i + 1) % n])], "verde2", (x, 3.05, 2.74)) for i in range(n)]
    caja(s, X - .070, X + .070, 2.860, 3.040, 2.950, 2.995, "verde2"); a = "arma"; H = 3.050
    caja(s, X - .036, X + .036, 2.780, 3.420, 2.995, 3.115, a, charts={"l0": "mg0", "l1": "mg1"}); caja(s, X - .030, X + .030, 2.880, 3.240, 3.115, 3.140, a); tubo(s, (X, 2.440, H), (X, 2.780, H), .034, a, 10); tubo(s, (X, 1.640, H), (X, 2.440, H), .0195, a, 9, .024); tubo(s, (X, 1.625, H), (X, 1.700, H), .026, a, 9); caja(s, X - .055, X + .055, 3.415, 3.435, 3.000, 3.100, a)
    for sg_ in (1, -1): tubo(s, (X + sg_ * .046, 3.430, 3.010), (X + sg_ * .046, 3.520, 3.095), .014, a, 6)
    caja(s, X + .075, X + .215, 2.900, 3.075, 2.920, 3.090, "verde2", charts={"l1": "mun"}); caja(s, X + .036, X + .085, 2.960, 3.040, 3.030, 3.075, a)
def tela(u, v):
    """Punto de la bandera: u del asta a la punta, v de abajo arriba. Mide 1,30 x 0,85 m, como la de los demas blindados; va en lo alto de la antena y ondea hacia atras."""
    h = 4.030 + .85 * v; t = (h - 2.72) / 2.19; w = 2 * math.pi * (1.15 * u - .12 * v); return (.500 - .100 * t + .060 * math.sqrt(u) * math.sin(w), 4.900 + .080 * t + 1.255 * u, h - .20 * u ** 1.5 + .018 * u * math.cos(w))
def antena(s):
    tubo(s, (.500, 4.900, 2.445), (.500, 4.900, 2.500), .060, "verde2", 12); tubo(s, (.500, 4.900, 2.500), (.500, 4.900, 2.720), .032, "muelle", 9, .020); tubo(s, (.500, 4.900, 2.720), (.400, 4.980, 4.910), .012, "antena", 5, .009); n, m = 14, 2
    for lado in (1, -1):
        for i in range(n):
            for j in range(m): L = [tela((i + a) / n, (j + b) / m) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))]; c = med(L); cuad(s, *L, "bandera", (c[0] - lado, c[1], c[2]), "band_%d" % lado)

# ----------------------------------------------------------------------------- canon M284 de 155 mm
MU, EL = (2.010, 2.030), math.radians(2.4)               # munon (d, h) y elevacion con la que se dibuja: deja la boca a la altura del fogonazo de la plantilla
def K(x, t, o): a = t - 2.020; return (x, MU[0] + a * math.cos(EL) + o * math.sin(EL), MU[1] - a * math.sin(EL) + o * math.cos(EL))      # t a lo largo del canon (negativo hacia la boca), o hacia arriba
def giro(s, P, kind, seg=18, chart=None, cx=0.0, co=0.0):
    """Perfil (t, radio), de delante atras, girado alrededor de un eje paralelo al canon."""
    f = lambda t, r, a: K(cx + r * math.sin(a), t, co + r * math.cos(a))
    for (t0, r0), (t1, r1) in zip(P, P[1:]):
        m = (t1 - t0, r1 - r0); l = math.hypot(*m); nt, nr = -m[1] / l, m[0] / l
        for k in range(seg): a, b = 2 * math.pi * k / seg, 2 * math.pi * (k + 1) / seg; w = (a + b) / 2; cara(s, [f(t0, r0, a), f(t0, r0, b), f(t1, r1, b), f(t1, r1, a)], kind, f((t0 + t1) / 2 - nt * .03, (r0 + r1) / 2 - nr * .03, w), chart if chart is None or "%d" not in chart else chart % (k * 3 // seg))
def tapa_c(s, t, r, kind, seg=18, chart=None, cx=0.0, co=0.0, atras=1): cara(s, [K(cx + r * math.sin(2 * math.pi * k / seg), t, co + r * math.cos(2 * math.pi * k / seg)) for k in range(seg)], kind, K(cx, t + atras, co), chart)
def canon(s):
    HUESO[0] = REACH
    giro(s, [(-3.470, .123), (-3.440, .127), (-3.435, .138), (-3.285, .138), (-3.280, .108)], "tubo", 20, "fre%d"); giro(s, [(-3.280, .108), (-2.430, .100)], "tubo", 18, "ca%d"); giro(s, [(-2.430, .100), (-2.430, .140), (-2.312, .140), (-2.305, .120)], "tubo", 18, "to%d"); giro(s, [(-2.305, .120), (-2.300, .168), (-2.255, .175), (-1.860, .175), (-1.848, .163), (-1.682, .163), (-1.676, .118)], "tubo", 22, "ev%d"); giro(s, [(-1.676, .118), (.545, .158)], "tubo", 20, "cb%d"); giro(s, [(.545, .158), (.548, .170), (.578, .170), (.580, .151)], "tubo", 20, "ar%d"); giro(s, [(.580, .151), (1.130, .144)], "tubo", 20, "cc%d")
    freno(s)
    # yugo que une el tubo con los dos cilindros de retroceso
    for (cx, co), r in (((.205, .205), .118), ((-.205, -.190), .118)):
        l = math.hypot(cx, co); e = (cx / l, co / l); n = (-e[1], e[0]); W = [math.atan2(e[1], e[0]) + math.radians(a) for a in range(-90, 91, 30)]; P = [(e[0] * -.02 + n[0] * -.185, e[1] * -.02 + n[1] * -.185)] + [(cx + r * math.cos(w), co + r * math.sin(w)) for w in W] + [(e[0] * -.02 + n[0] * .185, e[1] * -.02 + n[1] * .185)]
        prisma(s, [K(x, 1.105, o) for x, o in P], sg.sub(K(0, 1.215, 0), K(0, 1.105, 0)), "yugo", "yugo", "yugo%d" % (cx > 0), "yugo"); giro(s, [(1.100, .001), (1.090, .052), (1.105, .056)], "yugo", 12, None, cx, co)
    giro(s, [(1.092, .150), (1.075, .172), (1.100, .185)], "yugo", 20)
    for w in range(8): a = math.pi * (w + .5) / 4; q = K(.172 * math.sin(a), 1.085, .172 * math.cos(a)); tubo(s, q, sg.add(q, sg.sub(K(0, -.015, 0), K(0, 0, 0))), .012, "verde2", 5)
    HUESO[0] = GUN
    giro(s, [(1.215, .108), (1.262, .108), (1.264, .118), (1.284, .118), (1.286, .092), (2.10, .092)], "tubo", 16, "cs%d", .205, .205); giro(s, [(1.215, .108), (1.262, .108), (1.264, .118), (1.284, .118), (1.286, .092), (2.10, .092)], "tubo", 16, "ci%d", -.205, -.190); giro(s, [(1.215, .118), (2.10, .118)], "bajo2", 14)
    giro(s, [(1.200, .055), (1.215, .084), (2.10, .084)], "tubo", 16, "cr%d", .230, -.165); giro(s, [(1.095, .001), (1.098, .062), (1.200, .070)], "verde2", 10, None, .230, -.165); giro(s, [(1.110, .058), (1.112, .098), (1.130, .098), (1.132, .070)], "verde2", 8, None, .230, -.170)
    tubo(s, K(.300, 1.225, .035), K(.300, 1.60, .020), .014, "verde2", 6); tubo(s, K(.300, 1.225, .035), K(.300, 1.330, .031), .024, "verde2", 7); tubo(s, K(.205, 1.30, .315), K(.205, 1.30, .365), .024, "verde2", 8); tubo(s, K(.205, 1.30, .365), K(.205, 1.30, .380), .034, "verde2", 8)
    c = (0, *MU); n = 12; R = .325; W = [math.radians(-68 + 136 * k / n) for k in range(n + 1)]; g = lambda x, w: (x, MU[0] - R * math.cos(w), MU[1] + R * math.sin(w)); [cara(s, [g(-.440, a), g(.440, a), g(.440, b), g(-.440, b)], "rotor", c, "rotor") for a, b in zip(W, W[1:])]; HUESO[0] = BODY
def freno(s):
    """Freno de boca de dos camaras, abierto a los lados: aro de la boca, dos tabiques y las dos chapas de arriba y abajo."""
    n = 24; W = [2 * math.pi * k / n for k in range(n)]; S = lambda ax, ao, e=2.6: [(ax * math.copysign(abs(math.sin(w)) ** (2 / e), math.sin(w)), ao * math.copysign(abs(math.cos(w)) ** (2 / e), math.cos(w))) for w in W]; B = [(.0785 * math.sin(w), .0785 * math.cos(w)) for w in W]
    k_, ch = "tubo", "boca%d"
    def aro(t0, S0, t1, S1, chart=None):
        for i in range(n): j = (i + 1) % n; m = K((S0[i][0] + S1[j][0]) * .45, (t0 + t1) / 2, (S0[i][1] + S1[j][1]) * .45); cuad(s, K(S0[i][0], t0, S0[i][1]), K(S0[j][0], t0, S0[j][1]), K(S1[j][0], t1, S1[j][1]), K(S1[i][0], t1, S1[i][1]), k_, m, chart and chart % (i * 3 // n))
    def tabique(t, S0, atras):
        for i in range(n): j = (i + 1) % n; cara(s, [K(S0[i][0], t, S0[i][1]), K(S0[j][0], t, S0[j][1]), K(B[j][0], t, B[j][1]), K(B[i][0], t, B[i][1])], k_, K(0, t + atras, 0), "tab%d" % round(-t * 100))
    def anima(t0, t1):
        for i in range(n): j = (i + 1) % n; cara(s, [K(B[i][0], t0, B[i][1]), K(B[j][0], t0, B[j][1]), K(B[j][0], t1, B[j][1]), K(B[i][0], t1, B[i][1])], "hueco", K(B[i][0] * 2, (t0 + t1) / 2, B[i][1] * 2))
    A0, A1, A2, A3, A4, A5 = S(.105, .130), S(.130, .176), S(.137, .182), S(.140, .180), S(.139, .176), S(.123, .123, 2)
    aro(-4.191, A0, -4.140, A1, ch); aro(-4.140, A1, -4.020, A2, ch); tabique(-4.191, A0, 1); tabique(-4.020, A2, -1); anima(-4.191, -4.020); aro(-3.800, A3, -3.690, A4, ch); tabique(-3.800, A3, 1); tabique(-3.690, A4, -1); anima(-3.800, -3.690); aro(-3.545, S(.131, .142, 2.2), -3.470, A5, ch); tabique(-3.545, S(.131, .142, 2.2), 1)
    disc = [K(b[0], -3.40, b[1]) for b in B]; cara(s, disc, "hueco", K(0, -3.0, 0)); anima(-3.545, -3.40)
    # chapas de arriba y de abajo: el sector del aro que dejan las ventanas laterales
    I_ = lambda Sx: [(x * .74, math.copysign(min(abs(o), max(b for _, b in Sx) - .038), o)) for x, o in Sx]
    for t0, S0, t1, S1 in ((-4.020, A2, -3.800, A3), (-3.690, A4, -3.545, S(.131, .142, 2.2))):
        for sg_, ks in ((1, (-3, -2, -1, 0, 1, 2)), (-1, (9, 10, 11, 12, 13, 14))):
            J0, J1 = I_(S0), I_(S1); G = [(ks[z] % n, (ks[z] + 1) % n) for z in range(6)]
            for i, j in G: m = K((S0[i][0] + S1[j][0]) * .42, (t0 + t1) / 2, (S0[i][1] + S1[j][1]) * .42); cuad(s, K(S0[i][0], t0, S0[i][1]), K(S0[j][0], t0, S0[j][1]), K(S1[j][0], t1, S1[j][1]), K(S1[i][0], t1, S1[i][1]), k_, m, "bocs%d" % sg_); m = K((S0[i][0] + S1[j][0]) * .6, (t0 + t1) / 2, (S0[i][1] + S1[j][1]) * .6); cuad(s, K(J0[i][0], t0, J0[i][1]), K(J0[j][0], t0, J0[j][1]), K(J1[j][0], t1, J1[j][1]), K(J1[i][0], t1, J1[i][1]), "hueco", m, "boci%d" % sg_)
            for i in (G[0][0], G[-1][1]): cuad(s, K(S0[i][0], t0, S0[i][1]), K(J0[i][0], t0, J0[i][1]), K(J1[i][0], t1, J1[i][1]), K(S1[i][0], t1, S1[i][1]), k_, K(0, (t0 + t1) / 2, S0[i][1] * 1.1), "bocl%d" % sg_)

# Resolucion de cada pieza en la textura
ESCALA = {**{k: .20 for k in ("bajo", "bajo2", "hondo", "hueco", "antena", "muelle", "metal", "cadena_int", "guia", "correa", "negro")}, **{k: .42 for k in ("goma", "verde2", "arma", "conector", "zapata", "cadena", "rotor", "marco")}, **{k: .62 for k in ("tubo", "techo", "techo_t", "yugo", "pared", "aleta", "azada", "brazo", "escotilla", "visor_p", "caja_t", "capo", "visera_i", "cofre", "bidon")}, "costado": .72, "cono": .80, "lado": .92, "glacis": .72, "morro": .85, "popa": .85, "trasera": .85, "rejilla": .72, "faro": 1.4, "faro_n": 1.4, "bandera": 1.25, "plato": .85, "motriz": .80, "cubo": .85}
CURVAS, SUAVES = {"cono", "tubo", "visor_p", "rotor", "azada"}, set()          # piezas redondas: su luz se suaviza
def normales(verts, tope=.86):
    """En las piezas redondas se promedian las normales de las caras vecinas a menos de unos 30 grados, para que no se vean las facetas."""
    G = {}
    for v in verts:
        if v["pos"] in SUAVES: G.setdefault(v["pos"], []).append(v)
    for L in G.values():
        N = list({tuple(round(c, 4) for c in v["normal"]) for v in L}); R = [sg.norm(tuple(map(sum, zip(*[m for m in N if sg.dot(m, v["normal"]) > tope])))) for v in L]
        for v, n in zip(L, R): v["normal"] = n
def build():
    s = sg.Ship(); HUESO[0] = BODY; casco(s); [rodaje(s, sx) for sx in (1, -1)]; torre(s); canon(s); SUAVES.clear(); SUAVES.update(tuple(p) for f in s.faces if f["kind"] in CURVAS for p in f["pts"])
    for f in s.faces: k = str(f["chart"]); f["esc"] = .85 if k[:3] in ("rue", "mot") else ESCALA.get(f["kind"], .8)
    return s

# ----------------------------------------------------------------------------- pintura
VERDE = (84, 94, 66)                                     # el mismo verde de los demas blindados
def tono(k, c=VERDE): return tuple(max(0, min(255, int(v * k))) for v in c)
LISOS = ("verde", "costado", "glacis", "techo", "morro", "capo", "capo_f", "popa", "aleta", "azada", "brazo", "escotilla", "cono", "lado", "techo_t", "pared", "marco", "trasera", "cofre", "caja_t", "visor_p", "marco_v", "tubo", "yugo", "rotor", "plato", "cubo", "motriz")
COLOURS = {k: VERDE for k in LISOS}
COLOURS.update({"verde2": tono(.90), "bajo": tono(.34), "bajo2": tono(.46), "hondo": (26, 28, 24), "hueco": (16, 17, 16), "rejilla": tono(.40), "visera_i": tono(.62), "goma": (36, 36, 37), "cadena": (58, 50, 44), "cadena_int": (42, 38, 35), "guia": (74, 68, 62), "conector": (92, 86, 80), "zapata": (42, 42, 43), "metal": (112, 112, 106), "muelle": (52, 56, 50), "cristal": (34, 44, 46), "faro": (206, 206, 196), "faro_n": (34, 38, 44), "piloto": (70, 34, 32),
                "bidon": tono(.96), "correa": (98, 88, 68), "negro": (34, 36, 40), "arma": (36, 38, 42), "antena": (44, 46, 42), "bandera": (172, 26, 32)})
PLAIN, GRIME = set(COLOURS), 0.3
MARCA, ROJO, GUALDA, BLANCO = (40, 46, 66), (178, 28, 32), (236, 188, 30), (214, 212, 200)
LETRAS_ = {**LETRAS, "2": [[(0, .84), (.12, 1), (.40, 1), (.52, .86), (.52, .64), (0, 0), (.54, 0)]], "4": [[(.38, 0), (.38, 1), (0, .26), (.56, .26)]], "6": [[(.50, .86), (.38, 1), (.12, 1), (0, .86), (0, .14), (.12, 0), (.40, 0), (.52, .14), (.52, .46), (.40, .58), (.12, .58), (0, .46)]], "G": [[(.52, .84), (.40, 1), (.12, 1), (0, .86), (0, .14), (.12, 0), (.40, 0), (.52, .14), (.52, .46), (.28, .46)]], "I": [[(.12, 0), (.12, 1)]], "X": [[(0, 0), (.54, 1)], [(0, 1), (.54, 0)]]}
ANCHO = {" ": .28, "I": .24, "-": .36}
def rotulo(D, q, t, alto, ancho, col, w, u):
    """Letra de plantilla encajada en su ancho. q(a, b): metros a lo largo y hacia arriba."""
    n = sum(ANCHO.get(c, .54) for c in t) + .26 * (len(t) - 1); e = (ancho - w) / n; x = 0; g = max(1, int(w * u))
    for c in t:
        for L in LETRAS_[c]: P = [q(w / 2 + (x + a) * e, w / 2 + b * (alto - w)) for a, b in L]; D.line(P, fill=col, width=g, joint="curve"); [D.ellipse((p[0] - g / 2, p[1] - g / 2, p[0] + g / 2, p[1] + g / 2), fill=col) for p in P]
        x += ANCHO.get(c, .54) + .26
def extra(img, d, charts, density, to_px):
    """Detalle pintado a tres veces el tamano y reducido: juntas, pernos, rejillas, ruedas, cadena y marcas."""
    import numpy as np
    K_ = 3; A = np.asarray(img.convert("RGB")).astype(np.float32); rng = np.random.default_rng(21); g = np.zeros(A.shape[:2], np.float32)
    for n, p in ((90, .040), (340, .030)): g += p * (np.asarray(Image.fromarray(rng.random((n, n)).astype(np.float32)).resize(img.size, Image.BICUBIC)) * 2 - 1)
    lona_ = Image.fromarray(np.clip(A * (1 + g[..., None]), 0, 255).astype(np.uint8)).resize((img.width * K_, img.height * K_), Image.NEAREST)
    pinta(ImageDraw.Draw(lona_), charts, density * K_, lambda c, p: tuple(v * K_ for v in to_px(c, p))); img.paste(lona_.resize(img.size, Image.BOX))
PERNOS = [(-.706, 1.225), (-.702, 1.099), (-.722, 1.036), (-.414, 1.318), (-.157, 1.387), (.341, 1.527), (.533, 1.387), (.596, 1.387), (.534, 1.115), (.592, 1.114), (1.851, 1.389), (1.913, 1.389), (1.857, 1.437), (1.911, 1.437), (1.860, 1.115), (1.919, 1.115), (3.167, 1.434), (3.164, 1.390), (3.223, 1.390), (3.167, 1.116), (3.226, 1.116), (4.455, 1.421), (4.455, 1.136)]      # del costado, medidos en la foto
BORDES = {"costado", "glacis", "morro", "capo", "capo_f", "popa", "aleta", "azada", "brazo", "escotilla", "lado", "techo_t", "pared", "trasera", "cofre", "caja_t", "yugo", "marco_v", "bidon"}
def emblema(D, q, u):
    """Escudo de la plantilla del GACA XII: orla, corona de laurel y monte. q(a, b): metros desde el centro del borde de arriba."""
    g = lambda w: max(1, int(w * u)); W, H = .096, .222; R = [(-W, 0), (W, 0), (W, -.120)] + [(W * math.cos(w), -.120 - .102 * math.sin(w)) for w in (math.pi * k / 14 for k in range(1, 14))] + [(-W, -.120), (-W, 0), (W, 0)]
    D.line([q(a * .92, b * .96 - .004) for a, b in R], fill=MARCA, width=g(.015), joint="curve")
    for z in (1, -1):
        for k in range(9):
            w = math.radians(-62 + 15.5 * k); a, b = z * .057 * math.cos(w), -.102 + .062 * math.sin(w); t = w + math.radians(90); L = .013
            for o in (-.55, .55): v = t + o; A_ = (a + z * L * math.cos(v) * .1, b + L * .1); B_ = (a + z * L * 1.5 * math.cos(v), b + L * 1.5 * math.sin(v)); D.line([q(*A_), q(*B_)], fill=MARCA, width=g(.0085))
        D.line([q(z * .004, -.172), q(z * .026, -.160), q(z * .050, -.176)], fill=MARCA, width=g(.006))
    D.polygon([q(a, b) for a, b in ((-.044, -.128), (-.030, -.106), (-.016, -.100), (-.006, -.078), (.006, -.076), (.016, -.094), (.032, -.104), (.044, -.128))], fill=MARCA)
def bandera_p(D, q, a, h): [D.polygon([q(x * a, y * h) for x, y in ((0, y0), (1, y0), (1, y1), (0, y1))], fill=col) for y0, y1, col in ((0, 1, ROJO), (.25, .75, GUALDA))]
def UX(x, h):
    a, b = 0.0, 1.0
    for _ in range(30): m = (a + b) / 2; a, b = (m, b) if CO(m, h)[0] < x else (a, m)
    return a
def pinta(D, charts, density, to_px):
    JU, TO, LU = tono(.44), tono(.62), tono(1.20); rnd = random.Random(8); ch = {}
    for c in charts:
        key = str(c["key"]); ch[key] = c; u = density * M * c["k"]; lw = max(2, round(.009 * u)); q = lambda x, d, h, c=c: to_px(c, Q(x, d, h)); sx = -1 if "-1" in key else 1; kind = c["faces"][0]["kind"]
        def linea(a, b, col=JU, w=1.0): D.line([q(*a), q(*b)], fill=col, width=max(1, int(lw * w)))
        def raya(L, col=JU, w=1.0): D.line([q(*p) for p in L], fill=col, width=max(1, int(lw * w)), joint="curve")
        def poli(L, col): D.polygon([q(*p) for p in L], fill=col)
        def punto(p, r=.010, col=TO): a = q(*p); g = r * u; D.ellipse((a[0] - g, a[1] - g, a[0] + g, a[1] + g), fill=col)
        def perno(p, r=.013): a = q(*p); g = r * u; D.ellipse((a[0] - g * 1.25, a[1] - g * .85, a[0] + g * 1.25, a[1] + g * 1.6), fill=tono(.55)); D.ellipse((a[0] - g, a[1] - g, a[0] + g, a[1] + g), fill=tono(.92)); D.ellipse((a[0] - g * .7, a[1] - g * .8, a[0] + g * .5, a[1] + g * .3), fill=tono(1.26))
        if kind in BORDES:                                                                          # cantos: filo gastado por fuera y sombra por dentro
            E = {}
            for f in c["faces"]:
                P = f["pts"]
                for a, b in zip(P, P[1:] + P[:1]): k = tuple(sorted((tuple(round(v, 2) for v in a), tuple(round(v, 2) for v in b)))); E[k] = E.get(k, 0) + 1
            for (a, b), n in E.items():
                if n == 1: D.line([to_px(c, a), to_px(c, b)], fill=tono(.80), width=int(lw * 2.4)); D.line([to_px(c, a), to_px(c, b)], fill=tono(1.12), width=max(1, int(lw * .9)))
        if key[:4] == "lat_":
            X = sx * XP; [perno((X, d, h), .0155) for d, h in PERNOS]
            for _ in range(46): d = rnd.uniform(-.6, 4.4); h1 = interp(ALTO, d) - .02; l = rnd.uniform(.05, .28); linea((X, d, h1), (X, d + rnd.uniform(-.006, .006), h1 - l), tono(rnd.uniform(.90, .97)), rnd.uniform(.6, 2.0))
            for _ in range(900): d = rnd.uniform(-.75, 4.45); h0 = interp(BAJO, d) + abs(rnd.gauss(0, .040)); punto((X, d, h0), rnd.uniform(.003, .008), rnd.choice(((88, 96, 69), (86, 95, 68), (91, 96, 70))))
        elif key == "glacis":
            G = lambda x, d: GV(x, d, 0); raya([G(-1.55, -.400), G(1.55, -.350)], JU, 1.3); raya([G(-.48, -.40), G(-.52, -.90)], JU, 1.0); raya([G(.80, -.60), G(.90, -.94)], JU, 1.0); raya([G(.56, -.36), G(.62, .32)], JU, 1.1)
            for x, d in ((-.70, -.78), (-.20, -.80), (.28, -.80), (.64, -.72), (-1.25, -.55), (-.86, -.48), (-.30, -.47), (.30, -.44), (.98, -.42), (1.38, -.42), (.78, -.10), (1.30, .12), (.74, .22)): perno(G(x, d), .014)
            for _ in range(260): x, d = rnd.uniform(-1.5, 1.5), rnd.uniform(-.92, .30); punto(G(x, d), rnd.uniform(.003, .012), tono(rnd.choice((.90, .94, 1.08, 1.12))))
        elif key == "morro":
            Y = lambda x: -.950 + .05 * abs(x) / .93; F = lambda x, h: (x, Y(x) - .002, h); [perno(F(x, h), .013) for x, h in ((-.86, 1.18), (.80, .66), (-.80, .66))]
            A = (-.262, .897), (.218, .898), (.236, .799), (-.262, .799); poli([F(*p) for p in A], BLANCO); rotulo(D, lambda a, b: q(*F(-.247 + a, .813 + b)), "ET-098468 VE", .070, .440, ROJO, .0125, u)
            for _ in range(200): x = rnd.uniform(-.9, .9); punto(F(x, .60 + abs(rnd.gauss(0, .05))), rnd.uniform(.003, .009), rnd.choice(((88, 95, 69), (91, 95, 70))))
        elif key == "techo":
            W = [(sx_ * BA(k / 24)[0], BA(k / 24)[1], 1.592) for sx_, R_ in ((-1, range(24, -1, -1)), (1, range(25))) for k in R_]
            for w, t in ((9, .74), (6, .62), (3, .50)): raya([(-1.57, 4.45, 1.592)] + W + [(1.57, 4.45, 1.592)], tono(t), w)
            linea((1.20, .36, 1.59), (1.20, 1.22, 1.59), JU); linea((.62, 1.215, 1.59), (1.56, 1.215, 1.59), JU); [perno((1.47, d, 1.59), .012) for d in (.50, .82, 1.14)]
        elif key == "capo":
            for x in (-1.54, -.78, -.66, -.17, .50): [perno((x, d, HC), .010) for d in (.0, .28, .56, .84, 1.08)]
            linea((-.80, -.22, HC), (-.80, 1.15, HC), JU, 1.1); linea((-.14, -.18, HC), (-.14, 1.15, HC), JU, 1.1); linea((-.80, .56, HC), (-1.55, .56, HC), TO, .8)
        elif key in ("escape", "toma"):
            x0, x1, d0, d1, n = (-1.515, -1.055, -.015, 1.015, 24) if key == "escape" else (-.625, -.220, -.135, 1.095, 28)
            poli([(x0, d0, HC), (x1, d0, HC), (x1, d1, HC), (x0, d1, HC)], tono(.26)); [linea((x0, d0 + (d1 - d0) * (k + .5) / n, HC), (x1, d0 + (d1 - d0) * (k + .5) / n, HC), tono(.78), 1.9) for k in range(n)]; raya([(x0, d0, HC), (x1, d0, HC), (x1, d1, HC), (x0, d1, HC), (x0, d0, HC)], tono(.95), 3)
            [linea((x, d0, HC), (x, d1, HC), tono(.92), 2.4) for x in ([(x0 + x1) / 2] if key == "escape" else [])]
        elif key == "aire": poli([(.645, 1.255, 1.6), (1.195, 1.255, 1.6), (1.195, 1.525, 1.6), (.645, 1.525, 1.6)], tono(.26)); [linea((.655, 1.27 + .030 * k, 1.6), (1.185, 1.27 + .030 * k, 1.6), tono(.74), 1.5) for k in range(9)]; raya([(.645, 1.255, 1.6), (1.195, 1.255, 1.6), (1.195, 1.525, 1.6), (.645, 1.525, 1.6), (.645, 1.255, 1.6)], tono(.95), 2.6)
        elif key == "capo_f0": F = lambda x, t: mez((x, -.286 + .057 * (x + 1.083) / -.492 * -1, 1.41), (x, -.13, 1.60), t); [perno(F(x, t), .012) for x in (-1.50, -1.13) for t in (.15, .5, .85)]; raya([F(-1.46, .02), F(-1.46, .98)], JU); raya([F(-1.10, .02), F(-1.10, .98)], JU)
        elif key[:4] in ("con_",) and key.count("_") == 2:
            j = int(key[-1]); p = lambda P: (sx * P[0], P[1], P[2])
            if j == 0:
                raya([p(CO(.012, HB + .02)), p(CO(.012, 2.40))], JU, 1.4); [perno(p(CO(.030, 1.73 + .095 * k)), .010) for k in range(8)]
            raya([p(CO(j / 3 + k / 24, HB + .012)) for k in range(9)], tono(.66), 3); raya([p(CO(j / 3 + k / 24, HT(2.4) - .012)) for k in range(9)], tono(1.14), 1.4)
            for _ in range(10): a = rnd.uniform(j / 3 + .03, (j + 1) / 3 - .03); h1 = 2.40; l = rnd.uniform(.08, .35); raya([p(CO(a, h1)), p(CO(a, h1 - l))], tono(rnd.uniform(.91, .97)), rnd.uniform(.6, 2.0))
            if j == 0 and sx > 0: a0, a1 = UX(.690, 2.215), UX(.800, 2.215); bandera_p(D, lambda a, b: q(*p(CO(a0 + (a1 - a0) * a, 2.200 + b))), 1.0, .072)
        elif key[:5] == "lado_":
            p = lambda d, h: (lambda P: (sx * P[0], P[1], P[2]))(SP(d, h)); raya([p(3.462, 2.402), p(2.819, 2.388), p(2.828, 1.728), p(3.479, 1.712)], JU, 1.6); raya([p(3.470, 2.412), p(3.496, 1.70)], tono(.52), 2.2); raya([p(2.60, 1.668), p(3.67, 1.668), p(3.71, 1.696), p(4.43, 1.696)], tono(.66), 3)
            for _ in range(24): d = rnd.uniform(2.75, 4.40); h1 = rnd.uniform(2.10, 2.43); l = rnd.uniform(.05, .28); raya([p(d, h1), p(d + rnd.uniform(-.004, .004), h1 - l)], tono(rnd.uniform(.91, .97)), rnd.uniform(.6, 2.0))
            for d, h in ((2.845, 1.795), (2.895, 1.795), (3.385, 1.772), (3.435, 1.772), (4.04, 1.856), (4.07, 1.856), (4.155, 1.83), (4.205, 1.83)): perno(p(d, h), .008)
            z = lambda d0, h0, d1: (lambda a, b: q(*p(d0 + a, h0 + b))) if sx > 0 else (lambda a, b: q(*p(d1 - a, h0 + b)))             # siempre se lee de izquierda a derecha
            f = z(3.137, 2.167, 3.137); emblema(D, f, u); f = z(3.041, 1.856, 3.235); D.line([f(a, b) for a, b in ((.004, .003), (.190, .003), (.190, .076), (.004, .076), (.004, .003), (.190, .003))], fill=MARCA, width=max(1, int(.0085 * u)), joint="curve"); rotulo(D, lambda a, b: f(.018 + a, .018 + b), "GACA XII", .044, .158, MARCA, .0085, u)
            rotulo(D, z(3.685, 2.000, 3.883), "14", .195, .198, MARCA, .036, u)
        elif key == "techo_t":
            T_ = lambda x, d: (x, d, HT(max(1.8, d)))
            for (X, Y, R) in ((-.730, 3.650, .455), (.704, 2.53, .24)):
                for w, t in ((8, .80), (4, .62)): raya([T_(X + R * math.cos(a), Y + R * math.sin(a)) for a in (2 * math.pi * k / 30 for k in range(31))], tono(t), w)
            raya([T_(-1.18, 3.05), T_(-1.18, 4.30), T_(1.18, 4.30)], TO, .8); raya([T_(-.20, 2.45), T_(-.20, 4.44)], JU, .9); [perno(T_(x, d), .010) for x, d in ((-.40, 2.62), (-.40, 3.05), (.10, 2.70), (.10, 3.30), (-.05, 4.10), (.30, 4.10), (.75, 4.25), (-.60, 4.28), (-1.0, 2.75), (-.70, 2.40))]
            for _ in range(200): x, d = rnd.uniform(-1.1, 1.1), rnd.uniform(1.9, 4.4); punto(T_(x, d), rnd.uniform(.003, .010), tono(rnd.choice((.90, .94, 1.07))))
        elif key == "trasera":
            y = 4.985; linea((0, y, 1.69), (0, y, 2.44), JU, 1.8); raya([(-.135, y, 1.68), (-.135, y, 1.84), (-.085, y, 1.895), (.070, y, 1.898), (.120, y, 1.85), (.120, y, 1.68)], JU, 1.4)
            [perno((x, y, h), .009) for x in (-.55, -.50, .50, .55) for h in (1.80, 2.335)]
            for _ in range(16): x = rnd.uniform(-.55, .55); h1 = rnd.uniform(2.1, 2.44); linea((x, y, h1), (x, y, h1 - rnd.uniform(.05, .3)), tono(rnd.uniform(.90, .97)), rnd.uniform(.6, 2))
        elif key[:2] == "cf" and key[2] in "01" and key[3] == "b":
            n = int(key[2]); x0, x1, y0, y1, h0, h1 = (.675, 1.262, 4.970, 4.932, 2.080, 2.352) if n == 0 else (.776, 1.372, 4.950, 4.927, 1.780, 2.054); f = lambda x, h: (sx * x, y0 + (y1 - y0) * (x - x0) / (x1 - x0), h); linea(f(x0, h1 - .030), f(x1, h1 - .030), JU, 1.2)
            if n == 0 and sx > 0: bandera_p(D, lambda a, b: q(*f(1.200 - a, 2.215 + b)), .150, .088)
        elif key == "bidon":
            p = lambda d, h: SP(d, h, .185); L = [(4.140, 1.95), (4.408, 1.95), (4.418, 2.29), (4.150, 2.30)]; raya([p(*a) for a in L + L[:1]], tono(.80), 1.6); m_ = (4.279, 2.12); [(raya([p(*mez(a, m_, .12)), p(*mez(a, m_, .62))], tono(.82), 2.0), raya([p(*[v + .006 for v in mez(a, m_, .12)]), p(*[v + .006 for v in mez(a, m_, .62)])], tono(1.10), .8)) for a in L]
        elif key == "puerta":
            y = YP + .075; F = lambda x, h: (x, y, h); poli([F(.035, 1.390), F(-.297, 1.390), F(-.297, 1.170), F(.035, 1.170)], BLANCO)
            rotulo(D, lambda a, b: q(*F(-.030 - a, 1.290 + b)), "ET-VE", .076, .200, ROJO, .0135, u); rotulo(D, lambda a, b: q(*F(.022 - a, 1.188 + b)), "098468", .080, .306, ROJO, .0135, u)
            [perno(F(x, h), .010) for x in (.58, -.56) for h in (.62, .90, 1.18, 1.46)]
            for _ in range(320): x = rnd.uniform(-.6, .6); punto(F(x, .50 + abs(rnd.gauss(0, .07))), rnd.uniform(.003, .009), rnd.choice(((89, 95, 69), (92, 95, 71), (87, 93, 68))))
        elif key == "popa": [perno((sx_ * x, YP, h), .011) for sx_ in (1, -1) for x, h in ((.68, 1.50), (.68, 1.20), (.68, .90), (1.05, 1.45), (1.05, .60))]
        elif key[:4] == "ale_":
            for _ in range(240): t, w = rnd.random(), rnd.random(); punto(mez(mez((sx * 1.10, 4.50, 1.030), (sx * XP, 4.501, 1.023), w), mez((sx * 1.262, 4.946, .800), (sx * 1.612, 4.946, .800), w), t), rnd.uniform(.004, .013), rnd.choice(((92, 95, 70), (95, 95, 72), (88, 93, 68))))
        elif key[:4] == "az3_": Y = 4.640; [perno((sx * x, Y, h), .012) for x, h in ((.77, 1.33), (.94, 1.33), (.77, .90), (.95, .90))]
        elif key[:3] == "far":
            m = [m3(p) for f in c["faces"] for p in f["pts"]]; o = tuple(sum(p[i] for p in m) / len(m) for i in range(3)); a = q(*o); claro = kind == "faro"
            for g, col in ((.055, (96, 44, 38) if claro else (30, 32, 34)), (.045, (214, 212, 202) if claro else (44, 48, 56)), (.018, (236, 236, 230) if claro else (70, 76, 88))): g *= u; D.ellipse((a[0] - g, a[1] - g, a[0] + g, a[1] + g), fill=col)
        elif key[:4] == "cup": punto((-.73, 3.65, 2.56), .30, tono(.95))
        elif key == "yugo1" or key == "yugo0": o = .205 if key[-1] == "1" else -.200; [punto(K(o, 1.105, o), g, tono(t)) for g, t in ((.070, .70), (.056, 1.06), (.018, .60))]
        elif key == "con_%d" % sx:
            for f in c["faces"]:
                W = [m3(p) for p in f["pts"]]
                if len(W) == 4: m = med(W); [punto(mez(m, mez(W[a], W[b], .5), .52), .0105, (30, 27, 25)) for a, b in ((0, 3), (1, 2))]
        elif key[:3] == "mg0" or key[:3] == "mg1": x = -.766 if key[-1] == "0" else -.694; [linea((x, 2.80, h), (x, 3.40, h), (64, 66, 70), .8) for h in (3.03, 3.085)]
    ruedas_pinta(D, ch, to_px, density * M); bandera_pinta(D, ch, to_px, lambda u, v: Q(*tela(u, v)))
def ruedas_pinta(D, ch, to_px, u0):
    """Cara de fuera de las ruedas, la tensora y la motriz: goma con polvo, aro claro, roblones, sombra del hueco y cubo."""
    rnd = random.Random(5)
    for sx in (1, -1):
        for j, C in enumerate([(d, HR) for d in EJES] + [TEN]):
            c = ch["rue_%d_%d" % (sx, j)]; u = u0 * c["k"]; lw = max(2, round(.009 * u)); q = lambda r, w: to_px(c, Q(sx * 1.5, C[0] + r * math.sin(w), C[1] + r * math.cos(w))); o = q(0, 0); R = RR if j < 7 else .212
            aro = lambda r, col, w: D.ellipse((o[0] - r * u, o[1] - r * u, o[0] + r * u, o[1] + r * u), outline=col, width=max(1, int(lw * w)))
            if j < 7:
                for _ in range(160): r, w = rnd.uniform(R - .052, R - .004), rnd.uniform(0, 2 * math.pi); P = [q(r, w + .03 * i) for i in range(rnd.randint(2, 6))]; D.line(P, fill=rnd.choice(((58, 56, 53), (64, 60, 55), (44, 44, 44))), width=max(1, int(lw * rnd.uniform(.4, 1.2))))
                aro(R - .046, (30, 32, 28), 1.0); aro(R - .054, tono(1.18), 1.6); aro(R - .074, tono(.52), 2.2)
                for k in range(14): w = 2 * math.pi * k / 14 + j * .3; a = q(.196, w); g = .0062 * u; D.ellipse((a[0] - g, a[1] - g, a[0] + g, a[1] + g), fill=tono(1.22))
            else: aro(R - .012, tono(1.12), 1.4); aro(R - .035, tono(.55), 1.8)
            aro(.128, tono(1.10), 1.4); aro(.090, tono(.44), 2.4); aro(.056, tono(.56), 1.2)
            for k in range(10): w = 2 * math.pi * k / 10; a = q(.098, w); g = .012 * u; D.ellipse((a[0] - g, a[1] - g, a[0] + g, a[1] + g), fill=tono(.62)); g *= .65; D.ellipse((a[0] - g, a[1] - g * 1.2, a[0] + g, a[1] + g * .8), fill=tono(1.24))
            g = .013 * u; D.ellipse((o[0] - g, o[1] - g, o[0] + g, o[1] + g), fill=tono(1.24))
        c = ch["mot_%d" % sx]; u = u0 * c["k"]; lw = max(2, round(.009 * u)); o = to_px(c, Q(sx * 1.5, *MOT)); [D.ellipse((o[0] - r * u, o[1] - r * u, o[0] + r * u, o[1] + r * u), outline=col, width=max(1, int(lw * w))) for r, col, w in ((.182, tono(1.14), 1.2), (.166, tono(.60), 1.8), (.108, tono(.62), 2.2), (.078, tono(1.12), 1.2))]
