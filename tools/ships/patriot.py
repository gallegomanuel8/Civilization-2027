"""Lanzador Patriot M901 sobre camion MAN KAT1 8x8 (Ejercito de Tierra, Mando de Artilleria Antiaerea), para tools/shipgen.py.

Modelo nuevo, hecho de cero: sustituye la malla de la plantilla (un Roland sobre AMX-30) y conserva su esqueleto y sus animaciones; solo
  cambian de sitio los tres puntos por donde sale el misil, que se llevan a la boca de un contenedor.
Todo se da en metros: x (+ = izquierda del vehiculo), d = distancia al primer eje (negativo hacia el frente) y h = altura sobre el eje de las ruedas
  (el suelo queda a -0,60). El lanzador va en sus propios ejes: x, u (de la culata a la boca) y t (hacia arriba de los contenedores).

Escala: 26,071 unidades por metro con el Scale 0,14 de la plantilla, que equivale a las 36,5 con 0,1 de los demas blindados.
Medidas: siete fotos resueltas a la vez (error medio de 0,4 a 1,3 cm): seis de lanzadores alemanes, que llevan el mismo camion y el mismo montaje, y
  una del lanzador espanol en Incirlik (EMAD, octubre de 2025). La escala es la distancia entre los dos primeros ejes (1,93 m); con ella salen los 2,9 m
  de ancho y los 6,1 x 1,09 x 0,99 m de cada contenedor que dan las publicaciones.
Postura: la de tiro, como en todas las fotos: lanzador a 38 grados, mirando hacia la cabina, y los cuatro estabilizadores en el suelo.
Pintura: camion en verde liso y contenedores en tres tonos, como en la foto espanola, con su matricula ET-VE 118658."""
import math, random
from PIL import Image, ImageDraw
import shipgen as sg
from centauro import LETRAS
from pizarro import bandera_pinta

M, D0, SUELO = 26.071, 4.0, .600                         # unidades por metro, d que cae en el centro de la casilla y radio de la rueda
XC, Y1, Z0 = 0.0, -D0 * 26.071, 1.4
BODY = "tank_bone_body"
def Q(x, d, h): return (XC + x * M, Y1 + d * M, Z0 + (h + SUELO) * M)
def m3(p): return ((p[0] - XC) / M, (p[1] - Y1) / M, (p[2] - Z0) / M - SUELO)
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
    for x in (x0, x1):
        k = "l%d" % (x > (x0 + x1) / 2); q = (kinds or {}).get(k, lado if lado is not None else kind)
        if q: cara(s, [f(x, *p) for p in prof], q, c, (charts or {}).get(k))
def caja(s, x0, x1, d0, d1, h0, h1, kind, f=None, **k): extr(s, [(d0, h0), (d1, h0), (d1, h1), (d0, h1)], x0, x1, kind, f=f, **k)      # caras: 0 abajo, 1 atras, 2 arriba, 3 delante
def prisma(s, P, e, kind, canto=None, chart=None, fondo=False):
    """Placa: poligono plano P y grueso e (vector hacia dentro)."""
    R = [sg.add(p, e) for p in P]; c = med(P + R); cara(s, P, kind, c, chart); fondo and cara(s, R, fondo if isinstance(fondo, str) else "bajo", c)
    for a, b, a1, b1 in zip(P, P[1:] + P[:1], R, R[1:] + R[:1]): cara(s, [a, b, b1, a1], canto or kind, c)
def tubo(s, a, b, r, kind, seg=8, r1=None, tapas=True, chart=None, tapa=None, fase=0.0):
    ax = sg.norm(sg.sub(b, a)); u = sg.norm(sg.cross(ax, (0, 0, 1) if abs(ax[2]) < .9 else (1, 0, 0))); v = sg.cross(ax, u); r1 = r if r1 is None else r1; c = med([a, b])
    A, B = [[tuple(p[i] + g * (math.cos(w) * u[i] + math.sin(w) * v[i]) for i in range(3)) for w in (2 * math.pi * (k + fase) / seg for k in range(seg))] for p, g in ((a, r), (b, r1))]
    for k in range(seg): cuad(s, A[k], A[(k + 1) % seg], B[(k + 1) % seg], B[k], kind, c, chart)
    if tapas: r > .004 and cara(s, A, tapa or kind, c); r1 > .004 and cara(s, B, tapa or kind, c)
def tubos(s, L, r, kind, seg=6, chart=None):
    for i, (a, b) in enumerate(zip(L, L[1:])): tubo(s, a, b, r, kind(i) if callable(kind) else kind, seg, None, False, chart)
def asa(s, a, b, v, g=.012, kind="verde2"): A, B = sg.add(a, v), sg.add(b, v); tubos(s, [a, A, B, b], g, kind, 5)
def mez(A, B, t): return tuple(a + (b - a) * t for a, b in zip(A, B))
def interp(L, x):
    for a, b in zip(L, L[1:]):
        if x <= b[0]: return a[1] + (b[1] - a[1]) * max(0, x - a[0]) / (b[0] - a[0])
    return L[-1][1]
def argolla(s, C, eje, R, r, kind="verde2", seg=12):
    """Argolla de barra redonda (seccion cuadrada): centro, eje, radio y media barra."""
    ax = sg.norm(eje); u = sg.norm(sg.cross(ax, (0, 0, 1) if abs(ax[2]) < .9 else (1, 0, 0))); v = sg.cross(ax, u); P = [tuple(C[i] + R * (math.cos(w) * u[i] + math.sin(w) * v[i]) for i in range(3)) for w in (2 * math.pi * k / seg for k in range(seg + 1))]; tubos(s, P, r, kind, 4)
def disco(s, C, eje, r, kind, seg=12, chart=None, atras=.1):
    ax = sg.norm(eje); u = sg.norm(sg.cross(ax, (0, 0, 1) if abs(ax[2]) < .9 else (1, 0, 0))); v = sg.cross(ax, u); cara(s, [tuple(C[i] + r * (math.cos(w) * u[i] + math.sin(w) * v[i]) for i in range(3)) for w in (2 * math.pi * k / seg for k in range(seg))], kind, sg.sub(C, sg.mul(ax, atras)), chart)

# ----------------------------------------------------------------------------- ruedas 14.00 R20
EJES = (0.0, 1.930, 5.444, 6.974)
XR, RR = 1.215, .600                                      # plano medio del neumatico y radio
def rueda(s, f, ch, seg=24, tacos=20, dentro=True):
    """f(o, r, a): o hacia fuera desde el plano medio, r radio, a angulo desde arriba."""
    def torno(P, kind, chart=None, n=seg):
        for (o0, r0), (o1, r1) in zip(P, P[1:]):
            m = (o1 - o0, r1 - r0); l = math.hypot(*m); nx, nr = -m[1] / l, m[0] / l
            for k in range(n):
                a, b = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n; w = (a + b) / 2; mo, mr = (o0 + o1) / 2, (r0 + r1) / 2; cara(s, [f(o0, r0, a), f(o0, r0, b), f(o1, r1, b), f(o1, r1, a)], kind, f(mo - nx * .05, mr - nr * .05, w), chart)
    torno([(.130, RR - .016), (.158, RR - .050), (.186, .490), (.184, .400), (.160, .312)], "flanco", ch); torno([(-.130, RR - .016), (.130, RR - .016)], "banda")
    torno([(-.158, .33), (-.186, .47), (-.160, RR - .045), (-.130, RR - .016)], "goma_i", None, 16); dentro and cara(s, [f(-.158, .33, 2 * math.pi * k / 16) for k in range(16)], "bajo", f(1, 0, 0))
    torno([(.160, .312), (.172, .302), (.150, .285)], "llanta", ch); torno([(.150, .285), (.055, .262), (.050, .225)], "llanta_h"); torno([(.050, .225), (.120, .150), (.128, .140)], "llanta", ch); cara(s, [f(.128, .140, 2 * math.pi * k / seg) for k in range(seg)], "llanta", f(0, 0, 0), ch)
    n = tacos; q = 2 * math.pi / n
    for lado in (1, -1):
        for k in range(n):
            w = q * (k + (.5 if lado < 0 else 0)); A = [(.012, w - q * .06), (.012, w + q * .44), (.170, w + q * .26), (.170, w - q * .36)]; T = [f(lado * o, RR + (-.026 if o > .1 else .002), a) for o, a in A]; B = [f(lado * (o + (.012 if o > .1 else 0)), RR - (.085 if o > .1 else .020), a) for o, a in A]; c = f(lado * .1, RR - .03, w)
            cara(s, T, "taco", c); [cara(s, [T[i], T[(i + 1) % 4], B[(i + 1) % 4], B[i]], "taco_l", c) for i in (1, 2, 3)]
REP = (-.885 + .186, .694, 1.742)                         # rueda de repuesto: plano medio, d y h
def ruedas(s):
    for sx in (1, -1):
        for j, d in enumerate(EJES):
            f = lambda o, r, a, sx=sx, d=d: (sx * (XR + o), d + r * math.sin(a + j * .7), r * math.cos(a + j * .7)); rueda(s, f, "rue%d_%d" % (j, sx))
            for k in range(10): w = 2 * math.pi * k / 10; tubo(s, f(.120, .108, w), f(.146, .108, w), .014, "verde2", 5)
            tubo(s, f(.128, 0, 0), f(.150, 0, 0), .058, "verde2", 9)
    rueda(s, lambda o, r, a: (REP[0] - o, REP[1] + r * math.sin(a), REP[2] + r * math.cos(a)), "rue9_-1")

# ----------------------------------------------------------------------------- bastidor, ejes y bajos
def bastidor(s):
    caja(s, -.45, .45, -1.05, 8.55, .12, .66, "bajo"); caja(s, -.62, .62, -1.10, 1.30, .20, .72, "bajo"); caja(s, -.55, .55, 2.40, 4.70, .02, .30, "bajo", kinds={2: None})
    for d in EJES:
        tubo(s, (-1.05, d, 0), (1.05, d, 0), .085, "bajo2", 8); tubo(s, (-.24, d, 0), (.24, d, 0), .20, "bajo2", 10)
        for sx in (1, -1):
            for k in range(5): h = .20 + .095 * k; tubo(s, (sx * .80, d + .02, h), (sx * .80, d + .02, h + .052), .098, "muelle", 9)
            tubo(s, (sx * .80, d + .02, .14), (sx * .80, d + .02, .70), .066, "bajo", 6)
    # largueros y piso que unen la cabina, el generador y los armarios
    caja(s, -.95, .95, 1.300, 4.930, .660, .960, "bajo2"); [caja(s, sx * .62, sx * .93, 1.300, 3.340, .960, 1.418, "bajo2") for sx in (1, -1)]; [caja(s, -.62, .62, d, d + .14, .960, 1.418, "bajo2") for d in (1.32, 2.30, 3.18)]; caja(s, -.55, .55, 3.42, 4.76, .960, 1.300, "bajo2")
    # guardabarros oscuro de las dos ultimas ruedas y viguetas de la cubierta
    caja(s, -1.40, 1.40, 4.95, 7.70, .93, 1.045, "bajo2"); caja(s, -.95, .95, 4.85, 8.42, .66, .93, "bajo2", kinds={2: None})
    for d in (5.28, 6.20, 7.12): caja(s, -1.38, 1.38, d - .05, d + .05, .80, .94, "bajo2")
def delante(s):
    """Parachoques inclinado, con sus rejillas, ganchos y placas a rayas."""
    c = (0, -1.0, .6); n = (0, -.727, -.687); P = lambda x, t, o=0: (x, -1.501 + .377 * t + n[1] * o, .717 - .394 * t + n[2] * o)           # t de arriba abajo; o hacia fuera
    xs = [-1.355, -1.10, -.70, .70, 1.10, 1.355]
    for a, b in zip(xs, xs[1:]):
        if abs(a + b) / 2 < 1.0 and abs(a + b) > .5:                                                   # hueco de los faros
            for t0, t1 in ((0, .24), (.80, 1)): cara(s, [P(a, t0), P(b, t0), P(b, t1), P(a, t1)], "paragolpes", c, "parag")
            I = [P(a, .24), P(b, .24), P(b, .80), P(a, .80)]; J = [P(x, t, -.10) for x, t in ((a, .24), (b, .24), (b, .80), (a, .80))]; cara(s, J, "hondo", c); m = med(I + J); [cara(s, [I[i], I[(i + 1) % 4], J[(i + 1) % 4], J[i]], "bajo2", sg.add(I[i], sg.sub(I[i], m))) for i in range(4)]
            for k in range(9): x = a + (b - a) * (k + .5) / 9; tubo(s, P(x, .23, -.006), P(x, .81, -.006), .009, "verde2", 4, tapas=False)
            z = .5 * (a + b); tubo(s, P(z - math.copysign(.10, z), .50, -.095), P(z - math.copysign(.10, z), .50, -.030), .062, "verde2", 10, tapa="faro")
        else: cara(s, [P(a, 0), P(b, 0), P(b, 1), P(a, 1)], "paragolpes", c, "parag")
    cara(s, [P(-1.355, 0), P(1.355, 0), (1.355, -1.02, .717), (-1.355, -1.02, .717)], "techo", c); cara(s, [P(-1.355, 1), P(1.355, 1), (1.355, -.95, .323), (-1.355, -.95, .323)], "bajo", c)
    for sx in (1, -1):
        cara(s, [P(sx * 1.355, 0), P(sx * 1.355, 1), (sx * 1.355, -.95, .323), (sx * 1.355, -1.02, .717)], "verde", c); prisma(s, [P(sx * x, t, .010) for x, t in ((1.170, .02), (1.350, .02), (1.350, .98), (1.170, .98))], sg.mul(n, -.012), "rayas", "verde2", "ray_p%d" % sx)
        f = lambda x, t, o, sx=sx: P(sx * x, t, o); caja(s, .533, .567, .44, .96, 0, .055, "verde2", f=f); [(tubo(s, f(.550 - e, t, .062), f(.550 + e, t, .062), r, "verde2", 12, tapa="verde2"), [disco(s, f(.550 + z * (e + .002), t, .062), sg.sub(f(.55 + z, t, .062), f(.55, t, .062)), r * .5, "hondo", 8, atras=.02) for z in (1, -1)]) for t, r, e in ((.55, .044, .022), (.93, .052, .026))]
        caja(s, sx * .72, sx * .82, -1.512, -1.40, .650, .724, "verde2")
        tubos(s, [(sx * .70, -1.14, .325), (sx * .72, -1.17, .225), (sx * .98, -1.17, .225), (sx * 1.00, -1.14, .325)], .012, "verde2", 5); caja(s, sx * .72, sx * .98, -1.19, -1.13, .215, .228, "verde2")
    tubos(s, [P(-.17, .36, .03), P(-.15, .30, .10), P(.15, .30, .10), P(.17, .36, .03)], .017, "verde2", 6); tubos(s, [P(.15, .30, .10), P(.42, .88, .05)], .017, "verde2", 6); [caja(s, x - .03, x + .03, -1.45, -1.38, .57, .66, "verde2") for x in (-.17, .17)]
    [tubo(s, P(x - .018, .90, .04), P(x + .018, .90, .04), .048, "verde2", 10) for x in (-.13, .02, .24)]
    prisma(s, [(x, -1.462, h) for x, h in ((-.62, .750), (-.16, .750), (-.16, .850), (-.62, .850))], (0, .02, 0), "matricula", "verde2", "matf")
    cara(s, [(-1.10, -1.38, .72), (1.10, -1.38, .72), (1.10, -1.38, .66), (-1.10, -1.38, .66)], "bajo", c)

# ----------------------------------------------------------------------------- cabina
def XB(d, sx): return interp([(-1.41, 1.195), (-.74, 1.150), (.05, 1.060 if sx < 0 else 1.152), (1.2, 1.152)], d)            # semiancho por debajo de la cintura
def XT(d, sx): return interp([(-1.41, 1.100), (.05, .960 if sx < 0 else 1.108), (1.2, 1.108)], d)                              # y en el alero
HS, HCI, HAL = .672, 1.262, 1.990                         # umbral, cintura y alero
NARIZ = [(-1.385, .720), (-1.440, .760), (-1.440, .860), (-1.455, .872), (-1.455, 1.215), (-1.440, 1.245), (-1.412, 1.300)]
TECHO = 2.095
def cabina(s):
    c = (0, -.7, 1.4); DR = {1: .05, -1: -.02}
    X = lambda d, h, sx: interp([(HS, XB(d, sx)), (HCI, XB(d, sx) - .022), (1.317, XB(d, sx) - .050), (HAL, XT(d, sx))], h)
    s_ = lambda d, h, sx: (sx * X(d, h, sx), d, h)
    for (a, h), (b, g) in zip(NARIZ, NARIZ[1:]):
        w = [1.115 if z < 1.25 else 1.00 for z in (h, g)]; cara(s, [(-w[0], a, h), (w[0], a, h), (w[1], b, g), (-w[1], b, g)], "nariz", c, "nariz")
        for sx in (1, -1): d_ = -1.36; cuad(s, (sx * w[0], a, h), (sx * w[1], b, g), s_(d_, g, sx), s_(d_, max(h, .70), sx), "nariz", c, "esq_%d" % sx)
    cara(s, [(-1.0, -1.412, 1.30), (1.0, -1.412, 1.30), (1.0, -1.412, 1.975), (.915, -1.412, 2.072), (-.915, -1.412, 2.072), (-1.0, -1.412, 1.975)], "frente", c, "frente")
    cuad(s, (-.915, -1.412, 2.072), (.915, -1.412, 2.072), (.86, -1.300, TECHO + .012), (-.86, -1.300, TECHO + .012), "techo", c, "techo_c")
    for sx in (1, -1):
        D = [-1.36, -.74, DR[sx]]; H = [HS, HCI, 1.317, HAL]
        for a, b in zip(D, D[1:]):
            for h, g in zip(H, H[1:]):
                h_ = h if h != HS or b <= -.70 else None
                if h_ is None: cara(s, [s_(-.74, HS, sx), s_(-.74, HCI, sx), s_(-.375, HCI, sx), s_(-.375, 1.115, sx)], "lado", c, "lado_%d" % sx); cara(s, [s_(-.375, HCI, sx), s_(b, HCI, sx), s_(b, 1.115, sx), s_(-.375, 1.115, sx)], "lado", c, "lado_%d" % sx)
                else: cuad(s, s_(a, h, sx), s_(b, h, sx), s_(b, g, sx), s_(a, g, sx), "lado", c, "lado_%d" % sx)
        cuad(s, (sx * 1.0, -1.412, 1.30), (sx * 1.0, -1.412, 1.975), s_(-1.36, HAL, sx), s_(-1.36, 1.317, sx), "frente", c, "pil_%d" % sx); cara(s, [(sx * 1.0, -1.412, 1.30), s_(-1.36, 1.317, sx), s_(-1.36, 1.300, sx)], "nariz", c); [cara(s, L, "techo", c) for L in ([(sx * 1.0, -1.412, 1.975), (sx * .915, -1.412, 2.072), s_(-1.36, HAL, sx)], [(sx * .915, -1.412, 2.072), (sx * .86, -1.300, TECHO + .012), s_(-1.30, HAL, sx)], [(sx * .915, -1.412, 2.072), s_(-1.30, HAL, sx), s_(-1.36, HAL, sx)])]
        e = DR[sx] + .03; cuad(s, s_(-1.30, HAL, sx), s_(e, HAL, sx), (sx * (.80 if sx < 0 else .86), e, TECHO), (sx * .86, -1.300, TECHO + .012), "techo", c, "ale_%d" % sx)
        # alero: vierteaguas que sobresale del costado
        A, B = s_(-1.31, HAL, sx), s_(e, HAL, sx); o = lambda P, k, z: (P[0] + sx * k, P[1], P[2] + z); cuad(s, o(A, .022, -.012), o(B, .022, -.012), o(B, -.02, .006), o(A, -.02, .006), "techo", c); cuad(s, o(A, .022, -.012), o(B, .022, -.012), o(B, -.02, -.012), o(A, -.02, -.012), "bajo2", o(med([A, B]), 0, .3))
        tubos(s, [s_(-.52, 1.170, sx), sg.add(s_(-.50, 1.170, sx), (sx * .035, 0, 0)), sg.add(s_(-.36, 1.170, sx), (sx * .035, 0, 0)), s_(-.34, 1.170, sx)], .013, "verde2", 6)
        # ventana de la puerta: marco y cristal
        R = lambda o, m: [sg.add(s_(d, h, sx), (sx * o, 0, 0)) for d, h in ((-1.215 + m, 1.342 + m), (-1.255 + m, 1.382 + m), (-1.255 + m, 1.880 - m), (-1.215 + m, 1.920 - m), (-.450 - m, 1.920 - m), (-.372 - m, 1.845 - m), (-.352 - m, 1.382 + m), (-.392 - m, 1.342 + m))]; prisma(s, R(.012, 0), (-sx * .02, 0, 0), "marco_v", "verde2", "mv_%d" % sx); cara(s, R(.015, .038), "cristal", c, "vp_%d" % sx)
        # tapa oscura de la esquina, intermitente y peldano de goma
        prisma(s, [(sx * x, -1.530, h) for x, h in ((.975, .945), (.995, .925), (1.150, .925), (1.165, .945), (1.172, 1.205), (1.150, 1.230), (.990, 1.230), (.970, 1.205))], (0, .10, 0), "tapa_e", "tapa_e", "tap_%d" % sx); tubo(s, (sx * 1.105, -1.42, .860), (sx * 1.105, -1.462, .860), .040, "verde2", 9); tubo(s, (sx * 1.105, -1.462, .860), (sx * 1.105, -1.495, .860), .034, "ambar", 9, .026); tubos(s, [(sx * 1.185, -1.345, .85), (sx * 1.215, -1.40, .85), (sx * 1.215, -1.40, .76), (sx * 1.19, -1.345, .74)], .010, "verde2", 5)
        espejo(s, sx)
        # luna: cristal con su junta
        V = lambda m, y: [(sx * x, y, h) for x, h in ((.105 + m * .6, 1.362 + m), (.925 - m * .4, 1.362 + m), (.968 - m * .7, 1.378 + m * .7), (.988 - m, 1.425 + m * .4), (.988 - m, 1.955 - m * .4), (.905 - m * .4, 2.048 - m), (.105 + m * .6, 2.048 - m), (.066 + m * .7, 2.032 - m * .7), (.050 + m, 1.990 - m * .4), (.050 + m, 1.420 + m * .4), (.066 + m * .7, 1.378 + m * .7))]; prisma(s, V(0, -1.424), (0, .012, 0), "goma", "goma"); cara(s, V(.030, -1.427), "cristal", c, "luna_%d" % sx)
        for a, b in (((.50, 1.335), (.16, 1.72)), ((.46, 1.335), (.135, 1.70))): tubo(s, (sx * a[0], -1.450, a[1]), (sx * b[0], -1.462, b[1]), .008, "arma", 4)
        tubo(s, (sx * .125, -1.455, 1.43), (sx * .135, -1.455, 1.83), .012, "arma", 5); caja(s, sx * .44, sx * .54, -1.47, -1.42, 1.312, 1.345, "arma")
        caja(s, sx * .55, sx * .66, -1.385, -1.12, 2.080, 2.165, "verde2", kinds={3: "hondo"}); caja(s, sx * .70, sx * .82, -1.365, -1.28, 2.085, 2.140, "ambar2"); caja(s, sx * .53, sx * .70, -1.435, -1.35, 1.245, 1.262, "verde2")
    asa(s, (.0, -1.415, 1.72), (.0, -1.415, 1.99), (0, -.055, 0), .011); asa(s, (-.03, -1.415, 1.32), (-.03, -1.415, 1.56), (0, -.055, 0), .011)
    # techo y pared de atras
    cara(s, [(-.86, -1.300, TECHO + .012), (.86, -1.300, TECHO + .012), (.86, .08, TECHO), (-.80, .01, TECHO)], "techo", c, "techo_c"); xb, xt = XB(-.02, -1), XT(-.02, -1); [cara(s, [(x, -.02, h) for x, h in L], "verde", c, "tras_c") for L in ([(-xb, .72), (.05, .72), (.05, HCI), (-xb + .022, HCI)], [(-xb + .022, HCI), (.05, HCI), (.05, 1.317), (-xb + .050, 1.317)], [(-xb + .050, 1.317), (.05, 1.317), (.05, TECHO), (-.80, TECHO), (-xt, HAL)])]; [cara(s, [(z, -.86, .50), (z, 1.32, .50), (z, 1.32, 1.02), (z, -.86, 1.02)], "bajo", c) for z in (1.0, -1.0)]; cara(s, [(-1.0, -1.35, HS), (1.0, -1.35, HS), (1.0, 0, HS), (-1.0, 0, HS)], "bajo", c)
    extr(s, [(-1.330, TECHO), (-1.270, 2.155), (-.10, 2.165), (.0, TECHO)], -.54, .54, "techo", charts={1: "techo_s"})
    # escotilla y baca de tubo
    tubo(s, (-.02, -.52, 2.160), (-.02, -.52, 2.195), .33, "verde2", 18, .31); disco(s, (-.02, -.52, 2.196), (0, 0, 1), .27, "techo", 18, "escot")
    h = 2.350                                                                                       # baca: triangulada en dos fotos, algo a la derecha del centro
    for x, o in ((-.483, -1), (.241, 1)): tubos(s, [(x, -1.303, 2.115), (x, -1.254, h), (x, -.42, h - .055), (x + o * .16, -.12, h - .075), (x + o * .16, -.02, 2.110)], .018, "verde2", 5); tubo(s, (x, -.80, 2.160), (x, -.80, h - .030), .015, "verde2", 5, tapas=False)
    tubo(s, (-.483, -1.254, h), (.241, -1.254, h), .018, "verde2", 5, tapas=False); tubo(s, (-.643, -.12, h - .075), (.401, -.12, h - .075), .016, "verde2", 5, tapas=False)
    tubo(s, (-.70, -.02, 2.095), (-.70, -.02, 2.20), .040, "verde2", 9, .028); tubo(s, (-.70, -.02, 2.20), (-.70, .0, 2.72), .009, "antena", 5, .006)
def espejo(s, sx):
    """Arco de tubo y espejo vuelto hacia el conductor, triangulados en dos fotos."""
    p = lambda x, d, h: (sx * x, d, h); L = [p(1.03, -1.370, 1.855), p(1.20, -1.420, 1.880), p(1.605, -1.510, 1.890), p(1.655, -1.512, 1.845), p(1.660, -1.495, 1.360), p(1.610, -1.490, 1.315), p(1.330, -1.456, 1.310), p(1.170, -1.410, 1.365), p(1.03, -1.370, 1.375)]; tubos(s, L, .013, "arma", 6); tubo(s, p(1.24, -1.430, 1.881), p(1.29, -1.445, 1.322), .009, "arma", 5, tapas=False); [caja(s, sx * .985, sx * 1.065, -1.415, -1.345, h - .035, h + .035, "verde2") for h in (1.855, 1.375)]
    def placa(C, a, b, k): w = (.6, .8); q = lambda u, z, o: p(C[0] + w[0] * u + .8 * o, C[1] + w[1] * u - .6 * o, C[2] + z); g = .022; R = [(-a + g, -b), (a - g, -b), (a, -b + g), (a, b - g), (a - g, b), (-a + g, b), (-a, b - g), (-a, -b + g)]; prisma(s, [q(u, z, .030) for u, z in R], tuple(-sx * .8 * .045 if i == 0 else .6 * .045 if i == 1 else 0 for i in range(3)), "tapa_e", "arma", None, "espejo")
    placa((1.640, -1.430, 1.600), .100, .190, 0); tubo(s, p(1.658, -1.505, 1.605), p(1.655, -1.445, 1.605), .020, "arma", 6)
    if sx < 0: placa((1.620, -1.415, 1.330), .110, .066, 1); tubo(s, p(1.660, -1.497, 1.400), p(1.650, -1.430, 1.385), .012, "arma", 5)
def motor(s):
    """Capo del motor, detras de la cabina por el lado izquierdo, y radiador con la rueda de repuesto por el derecho."""
    c = (.4, .6, 1.5); d0, d1, x0 = .05, 1.196, -.42; XI, XC_ = 1.152, 1.120
    cuad(s, (XI - .018, d0, 1.115), (XI - .018, d1, 1.115), (XI - .022, d1, HCI), (XI - .022, d0, HCI), "lado", c, "mot"); cuad(s, (XI - .022, d0, HCI), (XI - .022, d1, HCI), (XI - .050, d1, 1.317), (XI - .050, d0, 1.317), "lado", c, "mot"); cuad(s, (XI - .050, d0, 1.317), (XI - .050, d1, 1.317), (1.108, d1, HAL), (1.108, d0, HAL), "lado", c, "mot")
    cuad(s, (1.108, d0, HAL), (1.118, d1 + .012, HAL), (.90, d1 + .012, 2.130), (.86, d0, 2.110), "techo", c, "mot_t"); cuad(s, (.86, d0, 2.110), (.90, d1 + .012, 2.130), (x0, d1 + .012, 2.130), (x0, d0, 2.110), "techo", c, "mot_t"); cara(s, [(x0, d1, .72), (1.130, d1, .72), (1.130, d1, HCI), (1.102, d1, 1.317), (1.108, d1, HAL), (.90, d1, 2.128), (x0, d1, 2.128)], "verde", c, "mot_a"); cara(s, [(x0, -.02, .72), (x0, d1, .72), (x0, d1, 2.12), (x0, -.02, 2.12)], "bajo2", c)
    cara(s, [(x0, d0 - .005, 1.30), (1.095, d0 - .005, 1.30), (1.108, d0 - .005, HAL), (.86, d0 - .005, 2.108), (x0, d0 - .005, 2.108)], "verde", c)
    # bandeja de encima del motor, abierta por arriba
    A = [(-.30, .12), (.80, .12), (.80, 1.16), (-.30, 1.16)]
    for a, b in zip(A, A[1:] + A[:1]): P = [(*a, 2.12), (*b, 2.12), (*b, 2.300), (*a, 2.300)]; cara(s, P, "verde2", (.25, .64, 2.2)); m = med(P); cara(s, [mez(p, (.25, .64, p[2]), .03) for p in P], "bajo2", sg.add(m, sg.sub(m, (.25, .64, 2.2))))
    tubos(s, [(*a, 2.300) for a in A + A[:1]], .014, "arma", 5)
    # radiador, con su chapa perforada, y brazo de la grua de la rueda
    caja(s, -1.090, -.900, .073, 1.270, 1.300, 1.680, "radiador", charts={"l0": "radiad"}, kinds={0: "bajo2", 1: "verde2", 2: "verde2", 3: "verde2"}); caja(s, -1.075, -.90, .16, 1.24, 1.225, 1.300, "bajo2"); caja(s, -1.070, -1.01, .20, 1.10, 1.135, 1.190, "verde2"); asa(s, (-1.06, .073, 1.36), (-1.06, .073, 1.62), (0, -.055, 0), .012); [caja(s, -1.095, -1.05, d, d + .035, 1.12, 1.32, "verde2") for d in (1.13, 1.22)]
    caja(s, -1.115, -1.055, .42, 1.350, 1.870, 1.945, "verde2"); caja(s, -1.115, -1.055, .42, 1.350, 1.775, 1.815, "verde2"); prisma(s, [(-1.120, d, h) for d, h in ((.20, 1.760), (.45, 1.760), (.62, 1.870), (.62, 1.945), (.20, 1.955))], (.05, 0, 0), "verde2", "verde2", None, "verde2"); tubo(s, (-1.03, .33, 1.855), (-1.165, .33, 1.855), .085, "verde2", 12); tubo(s, (-1.165, .33, 1.855), (-1.185, .33, 1.855), .045, "bajo2", 8); tubo(s, (-1.10, .24, 1.74), (-1.10, .24, 1.80), .030, "verde2", 7)
    for x in (-1.09, -.50): caja(s, x - .03, x + .03, 1.29, 1.35, 1.10, 2.02, "verde2")
    caja(s, -1.12, -.47, 1.29, 1.35, 1.96, 2.02, "verde2"); tubo(s, (-.52, *REP[1:]), (-.40, *REP[1:]), .12, "bajo2", 10)
def guardas(s):
    """Guardabarros de las dos primeras ruedas: faja, chapa inclinada con las rayas, peldano y tolva."""
    for sx in (1, -1):
        p = lambda x, d, h, sx=sx: (sx * x, d, h); c = p(1.2, .4, 1.06)
        caja(s, sx * 1.045, sx * 1.365, -.30, 1.370, 1.000, 1.118, "faja", kinds={0: "bajo"}, charts={"l%d" % (sx > 0): "faja_%d" % sx}); A, B = (-.300, 1.118), (-.300, 1.000); C, D = (-.790, .560), (-.890, .600)
        extr(s, [(-.385, 1.118), (-.300, 1.118), (-.300, 1.000), (-.720, .600), (-.900, .600)], sx * 1.165, sx * 1.365, "faja", charts={"l%d" % (sx > 0): "faji_%d" % sx}, kinds={2: "bajo"})
        n = sg.norm((0, -.518, -.515)); n = (0, -.709, .705); q = lambda x, t, o: p(x, -.385 - .515 * t + n[1] * o, 1.118 - .518 * t + n[2] * o); prisma(s, [q(x, t, .012) for x, t in ((1.180, .02), (1.360, .02), (1.360, .93), (1.180, .93))], sg.mul(n, -.014), "rayas", "verde2", "ray_g%d" % sx)
        caja(s, sx * 1.12, sx * 1.355, -1.10, -.80, .435, .600, "verde", kinds={0: "bajo"}); caja(s, sx * 1.06, sx * 1.375, -1.155, -.844, .400, .432, "verde2"); tubos(s, [p(1.345, -1.12, .40), p(1.345, -1.10, .185), p(1.345, -.86, .185), p(1.345, -.875, .40)], .012, "verde2", 5); caja(s, sx * 1.10, sx * 1.36, -1.10, -.86, .175, .198, "verde2"); tubo(s, p(1.36, -.809, .545), p(1.398, -.809, .545), .034, "ambar", 10)
        # tolva entre las ruedas
        T = [(.541, 1.000), (1.235, 1.000), (1.235, .790), (1.023, .408), (.801, .408)]; I = [(.500, 1.000), (1.235, 1.000), (1.235, .790), (1.023, .408), (.620, .408)]; o, i = [p(1.330, *a) for a in T], [p(.98, *a) for a in I]; m = med(o + i); cara(s, o, "tolva", m, "tol_%d" % sx); cara(s, i, "bajo2", m)
        for a in range(1, 5): b = (a + 1) % 5; cuad(s, o[a], o[b], i[b], i[a], "verde" if a == 4 else "verde2", m)
        tubo(s, p(1.325, 1.075, .405), p(1.355, 1.075, .405), .030, "ambar", 9)
        if sx > 0: tubos(s, [p(1.02, .62, .29), p(1.10, .72, .26), p(1.20, .88, .30), p(1.295, 1.02, .385)], .062, "escape", 10); disco(s, p(1.300, 1.025, .389), p(.66, .60, .45), .054, "hondo", 10); caja(s, .70, 1.00, .30, .80, .05, .33, "bajo2")
        else: caja(s, sx * 1.334, sx * 1.345, .905, 1.165, .905, .955, "verde2"); caja(s, sx * 1.334, sx * 1.345, .86, 1.02, .50, .53, "verde2")

# ----------------------------------------------------------------------------- generador, pasarelas y armarios
def generador(s):
    c = (0, 1.8, 2.1); X, d0, d1, h0, h1 = .985, 1.410, 2.220, 1.590, 2.680
    caja(s, -X, X, d0, d1, h0, h1, "gen", kinds={0: "bajo"}, charts={1: "gen_a", 2: "gen_t", 3: "gen_f", "l0": "gen_d", "l1": "gen_i"}); caja(s, -.90, .90, 1.46, 2.17, 1.44, 1.590, "bajo2")
    for sx in (1, -1):
        for d in (1.50, 2.13): argolla(s, (sx * .90, d, 2.735), (1, 0, 0), .048, .011)
    y = d1; pl = lambda x0, x1, z0, z1, ch: prisma(s, [(x, y + .014, h) for x, h in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))], (0, -.016, 0), "gen", "verde2", ch); pl(.945, .275, 1.965, 2.630, "pta1"); pl(-.055, -.570, 2.130, 2.620, "pta2"); persiana(s, -.070, -.555, 1.680, 2.060, 7, lambda a, h, o: (a, y + o, h)); persiana(s, 1.505, 1.765, 2.130, 2.420, 8, lambda a, h, o: (X + o, a, h)); prisma(s, [(X + .014, d, h) for d, h in ((1.815, 1.690), (2.165, 1.690), (2.165, 2.270), (1.815, 2.270))], (-.016, 0, 0), "gen", "verde2", "pta3")
    for x, h in ((.610, 2.055), (-.305, 2.225)): tubo(s, (x, y + .012, h), (x, y + .030, h), .048, "verde2", 12, .044, tapa="tirador")
    tubo(s, (X + .012, 1.97, 1.80), (X + .030, 1.97, 1.80), .048, "verde2", 12, .044, tapa="tirador")
    for d, h in ((1.545, 2.135), (2.110, 2.135)): tubo(s, (-X - .002, d, h), (-X - .016, d, h), .046, "verde2", 12, .042, tapa="tirador")
    extr(s, [(1.60, 1.96), (2.10, 1.96), (2.10, 2.02), (1.62, 2.19)], -X, -X - .20, "verde2"); caja(s, -X - .16, -X, 1.86, 2.02, 1.64, 1.96, "bajo2")
def persiana(s, a0, a1, h0, h1, n, f):
    """Rejilla de lamas inclinadas. f(a, h, o): o hacia fuera."""
    m = f((a0 + a1) / 2, (h0 + h1) / 2, -.3); cara(s, [f(a0, h0, .003), f(a1, h0, .003), f(a1, h1, .003), f(a0, h1, .003)], "hondo", m); g = .018
    for (p, q, r, t) in ((a0, a1, h0, h0 + g), (a0, a1, h1 - g, h1)): cara(s, [f(p, r, .020), f(q, r, .020), f(q, t, .020), f(p, t, .020)], "verde2", m)
    z = math.copysign(g, a1 - a0)
    for p, q in ((a0, a0 + z), (a1 - z, a1)): cara(s, [f(p, h0, .020), f(q, h0, .020), f(q, h1, .020), f(p, h1, .020)], "verde2", m)
    for k in range(n): u = h0 + g + (h1 - h0 - 2 * g) * k / n; v = u + (h1 - h0 - 2 * g) / n; cara(s, [f(a0, u + (v - u) * .28, .024), f(a1, u + (v - u) * .28, .024), f(a1, v, .005), f(a0, v, .005)], "lama", m)
def pasarela(s, sx, X1, d0, d1):
    """Pasarela abatida al costado del generador, con su barandilla."""
    X0 = .985; p = lambda x, d, h: (sx * x, d, h); H0, H1 = 1.418, 1.500; g = .022; a, b = sorted((sx * X0, sx * X1))
    cara(s, [p(X0, d0, H1 - .006), p(X1, d0, H1 - .006), p(X1, d1, H1 - .006), p(X0, d1, H1 - .006)], "piso", p(1.3, 2, 0), "pas_%d" % sx); cara(s, [p(X0, d0, H1 - .007), p(X1, d0, H1 - .007), p(X1, d1, H1 - .007), p(X0, d1, H1 - .007)], "bajo2", p(1.3, 2, 9))
    caja(s, sx * (X1 - .035), sx * X1, d0, d1, H0, H1, "verde2", charts={"l%d" % (sx > 0): "pasb_%d" % sx}); [caja(s, a, b, d - .02, d + .02, H0, H1, "verde2") for d in (d0 + .02, d1 - .02)]
    for d in (d0 + g, (d0 + d1) / 2, d1 - g): caja(s, sx * (X1 - 2 * g), sx * X1, d - g, d + g, H1, 2.400, "verde2")
    for h in (2.378, 1.925): caja(s, sx * (X1 - 2 * g + .006), sx * (X1 - .006), d0, d1, h - g, h + g, "verde2")
def armarios(s):
    """Armarios de la electronica, a los dos lados, con el hueco de los mandos en medio."""
    for sx, X in ((1, 1.431), (-1, 1.500)):
        a, b = .95, X; h0, h1 = .765, 1.472; p = lambda x: sx * x
        for k, (d0, d1) in enumerate(((3.300, 3.775), (4.330, 4.850))): caja(s, p(a), p(b), d0, d1, h0, h1, "armario", kinds={0: "bajo"}, charts={"l%d" % (sx > 0): "arm%d_%d" % (k, sx), 1: "ara%d_%d" % (k, sx), 3: "arf%d_%d" % (k, sx), 2: "art%d_%d" % (k, sx)}); [caja(s, p(b), p(b + .014), d - .012, d + .012, z - .040, z + .040, "verde2") for d in (d0 + .02, d1 - .02) for z in (.93, 1.30)]
        caja(s, p(a), p(b - .10), 3.775, 4.330, h0 + .02, h1 - .02, "armario", kinds={0: "bajo", "l%d" % (sx > 0): "mandos"}, charts={"l%d" % (sx > 0): "man_%d" % sx}); caja(s, p(a), p(b), 3.775, 4.330, h1 - .035, h1, "verde2"); caja(s, p(a), p(b), 3.775, 4.330, h0, h0 + .03, "verde2"); caja(s, p(b - .10), p(b - .02), 3.92, 4.20, 1.31, 1.35, "metal"); tubos(s, [(p(b - .09), 4.05, 1.22), (p(b - .02), 4.07, 1.14), (p(b - .03), 4.12, .98), (p(b - .09), 4.14, .90)], .020, "goma", 6)
        caja(s, p(.55), p(a), 3.35, 4.80, .72, 1.40, "bajo2"); asa(s, (p(b), 4.40, 1.05), (p(b), 4.40, 1.15), (sx * .03, 0, 0), .008, "metal"); asa(s, (p(b), 3.70, 1.05), (p(b), 3.70, 1.15), (sx * .03, 0, 0), .008, "metal")
def bajos(s):
    """Deposito y baterias a la derecha; caja con ranuras, calderin y filtro a la izquierda."""
    n = 5; r = .085; X0, X1, h0, h1 = -1.372, -.86, .095, .632; C = [(X0 + r, h0 + r, 180), (X0 + r, h1 - r, 90)]; P = []
    for cx, ch, w0 in ((X0 + r, h1 - r, 90), (X0 + r, h0 + r, 180)): P += [(cx + r * math.cos(math.radians(w0 + 90 * k / 3)), ch + r * math.sin(math.radians(w0 + 90 * k / 3))) for k in range(4)]
    P = [(X1, h1)] + P + [(X1, h0)]; c = (-1.1, 3.6, .36)
    for (x, h), (x1, g) in zip(P, P[1:]): cara(s, [(x, 3.030, h), (x, 4.244, h), (x1, 4.244, g), (x1, 3.030, g)], "deposito", c, "depo")
    [cara(s, [(x, d, h) for x, h in P], "deposito", c, "dep%d" % (d > 3.5)) for d in (3.030, 4.244)]
    for d in (3.32, 3.42, 3.97, 4.07):
        for (x, h), (x1, g) in zip(P[:-1], P[1:-1]): f = lambda x, h: (x - .010 if x < -1.2 else x, h + (.010 if h > .5 else -.010 if h < .2 else 0)); a, b = f(x, h), f(x1, g); cara(s, [(a[0], d - .02, a[1]), (a[0], d + .02, a[1]), (b[0], d + .02, b[1]), (b[0], d - .02, b[1])], "verde2", c)
    caja(s, -1.372, -.95, 4.375, 4.750, .085, .520, "verde", charts={"l0": "bat"}); [caja(s, -1.392, -1.372, d - .025, d + .025, h - .018, h + .018, "metal") for d, h in ((4.46, .46), (4.68, .46), (4.46, .37), (4.55, .28), (4.46, .22))]; caja(s, -1.36, -.90, 2.98, 4.78, .035, .075, "verde2"); [tubo(s, (-1.36, d, .055), (-1.39, d, .055), .030, "ambar", 9) for d in (3.22, 4.42)]
    tubo(s, (-1.10, 4.42, .60), (-1.10, 4.62, .60), .060, "bajo2", 8); tubo(s, (-1.22, 4.46, .60), (-1.22, 4.46, .68), .045, "verde2", 8)
    caja(s, .95, 1.440, 4.080, 4.590, .050, .725, "verde", charts={"l1": "ran"}); [caja(s, 1.440, 1.462, 4.115 + .092 * k, 4.115 + .092 * k + .045, .10, .67, "verde2") for k in range(5)]
    for a, b in ((3.145, 3.20), (3.72, 3.776)): tubo(s, (1.30, a, .205), (1.30, b, .205), .085 if a < 3.5 else .108, "verde", 14, .108 if a < 3.5 else .085)
    tubo(s, (1.30, 3.20, .205), (1.30, 3.72, .205), .108, "verde", 14, tapas=False); caja(s, .92, 1.36, 3.10, 3.80, .045, .080, "bajo2"); caja(s, .90, 1.10, 3.16, 3.98, .36, .72, "bajo2"); extr(s, [(1.05, .38), (1.36, .38), (1.36, .46), (1.28, .72), (1.05, .72)], 3.22, 3.86, "verde", f=lambda a, b, c: (b, a, c)); [cara(s, [(1.362 - .08 * t, 3.29 + .10 * k, .465 + .255 * t) if e == 0 else (1.362 - .08 * t, 3.335 + .10 * k, .465 + .255 * t) for t, e in ((.12, 0), (.12, 1), (.88, 1), (.88, 0))], "hondo", (1.0, 3.5, .5)) for k in range(6)]; caja(s, 1.34, 1.38, 3.10, 4.02, .335, .365, "verde2"); caja(s, .72, 1.22, 2.58, 3.02, .07, .385, "escape")

# ----------------------------------------------------------------------------- estabilizadores: se pueden recoger cambiando estas cuatro cifras
XG1, XG2, DG1, DG2 = 2.690, 2.450, 1.300, 7.920          # x del gato delantero y del trasero, y d de cada par
def gato(s, sx, x, d, tapa, h1, ch):
    """Gato vertical: camisa, cuerpo con cartelas, brida, vastago y zapata."""
    p = lambda a, b, h: (sx * (x + a), d + b, h); S = -SUELO
    tubo(s, p(0, 0, .735), p(0, 0, h1), .072, "gato", 14, chart=None, tapa="verde2"); tubo(s, p(0, 0, .140), p(0, 0, .735), .110, "gato", 16); tubo(s, p(0, 0, .735), p(0, 0, .775), .110, "gato", 16, .075, False); tubo(s, p(0, 0, .098), p(0, 0, .140), .145, "verde2", 16); tubo(s, p(0, 0, .050), p(0, 0, .092), .145, "verde2", 16); tubo(s, p(0, 0, S + .10), p(0, 0, .050), .0625, "vastago", 14, tapas=False)
    for h in (.655, .500, .335):                                                                 # recortes de media luna de la camisa
        for z in (1, -1): L = [(.105 * math.sin(w), h + .028 - .055 * math.cos(w) ** 2 * (1 if abs(math.sin(w)) < 1 else 0)) for w in (math.radians(g) for g in (-88, -60, -30, 0, 30, 60, 88))]; m = [p(a, z * (math.sqrt(max(0, .1115 ** 2 - a * a)) + .0035), b) for a, b in L]; [cara(s, [m[i], m[i + 1], (m[i + 1][0], m[i + 1][1], p(0, 0, h + .028)[2]), (m[i][0], m[i][1], p(0, 0, h + .028)[2])], "bajo2", p(0, 0, h)) for i in range(6)]
    caja(s, sx * (x - .150), sx * (x - .085), d - .055, d + .055, .30, .74, "verde2"); [caja(s, sx * (x - .160), sx * (x - .150), d - .055, d + .055, z - .02, z + .02, "metal") for z in (.36, .52, .68)]
    z = .400; c = (sx * x, d, S - 1); A = [(-z, -z), (z, -z), (z, z), (-z, z)]; B = [(a * .28, b * .28) for a, b in A]
    for i in range(4): j = (i + 1) % 4; cara(s, [p(*A[i], S + .015), p(*A[j], S + .015), p(*B[j], S + .110), p(*B[i], S + .110)], "zapata", c); cara(s, [p(*A[i], S + .004), p(*A[j], S + .004), p(*A[j], S + .015), p(*A[i], S + .015)], "verde2", c); m = mez((*A[i], 0), (*A[j], 0), .5); u = sg.norm(sg.sub((*A[j], 0), (*A[i], 0))); q0 = [m[0] * .72, m[1] * .72]; asa(s, p(q0[0] - u[0] * .10, q0[1] - u[1] * .10, S + .045), p(q0[0] + u[0] * .10, q0[1] + u[1] * .10, S + .045), (0, 0, .085), .011)
    cara(s, [p(*b, S + .110) for b in B], "zapata", c); tubo(s, p(0, 0, S + .11), p(0, 0, S + .135), .10, "verde2", 12)
    if tapa == 1: caja(s, sx * (x - .125), sx * (x + .110), d - .125, d + .125, 1.150, 1.275, "verde2")
    else: L = [(-.135, 1.265), (.135, 1.265), (-.135, 1.060)]; [cara(s, [p(a, b, h) for a, h in L], "verde2", (sx * x, d, 1.2)) for b in (-.075, .075)]; [cara(s, [p(L[i][0], -.075, L[i][1]), p(L[j][0], -.075, L[j][1]), p(L[j][0], .075, L[j][1]), p(L[i][0], .075, L[i][1])], "verde2", (sx * x, d, 1.18)) for i, j in ((0, 1), (1, 2), (2, 0))]
def estabilizadores(s):
    for sx in (1, -1):
        p = lambda x, d, h, sx=sx: (sx * x, d, h); X, D, w = XG1, DG1, .125; gato(s, sx, X, D, 1, 1.20, "ga1_%d" % sx)
        # brazo delantero: cajon que baja de canto y cartela junto al gato
        L = [(.95, 1.045), (X - .13, 1.045), (X - .13, 1.275), (1.36, 1.425), (.95, 1.425)]; c = p(1.8, D, 1.2); [cara(s, [p(x, D + e, h) for x, h in L], "brazo", c, "bra%d_%d" % (e > 0, sx)) for e in (-w, w)]
        for i in range(5): a, b = L[i], L[(i + 1) % 5]; cara(s, [p(a[0], D - w, a[1]), p(a[0], D + w, a[1]), p(b[0], D + w, b[1]), p(b[0], D - w, b[1])], "bajo2" if i == 0 else "brazo", c)
        G = [(2.170, 1.045), (X - .110, 1.045), (X - .110, .375), (2.480, .375)]; c = p(2.45, D, .8); [cara(s, [p(x, D + e, h) for x, h in G], "brazo", c, "car%d_%d" % (e > 0, sx)) for e in (-.09, .09)]; [cara(s, [p(a[0], D - .09, a[1]), p(a[0], D + .09, a[1]), p(b[0], D + .09, b[1]), p(b[0], D - .09, b[1])], "verde2", c) for a, b in zip(G[1:], G[2:] + G[:1])]
        for z in (.36, .55, .76): caja(s, sx * (X - .16), sx * (X - .10), D - .10, D + .10, z - .03, z + .03, "verde2")
        for h, k in ((1.205, 0), (1.015, 1)): f = (1.200, 2.750) if k == 0 else (1.55, 2.42); prisma(s, [p(X - .09, D + .125, h + .045), p(X - .09, D + .125, h - .045), p(f[0], f[1], h - .028), p(f[0], f[1], h + .028)], (0, .012, 0), "tirante", "tirante", "tir%d_%d" % (k, sx), "tirante")
        tubo(s, p(1.05, 1.62, 1.30), p(1.05, 2.70, 1.30), .045, "metal", 8); caja(s, sx * .93, sx * 1.30, 1.44, 1.62, 1.05, 1.40, "bajo2"); caja(s, sx * .93, sx * 1.25, 2.62, 2.80, 1.12, 1.36, "verde2")
        tubos(s, [p(1.0, D - .09, 1.455), p(1.6, D - .10, 1.425), p(2.2, D - .10, 1.350), p(X - .16, D - .12, 1.280), p(X - .15, D - .15, 1.10), p(X - .145, D - .15, .78)], .014, "goma", 5); tubos(s, [p(1.0, D - .02, 1.450), p(1.7, D - .03, 1.415), p(2.3, D - .03, 1.335), p(X - .18, D - .06, 1.290)], .014, "goma", 5)
        # brazo trasero: viga corredera
        X, D = XG2, DG2; gato(s, sx, X, D, 0, 1.225, "ga2_%d" % sx); caja(s, sx * 1.36, sx * (X - .06), D - .140, D + .140, .735, 1.005, "brazo", kinds={0: "bajo2"}, charts={1: "vig1_%d" % sx, 3: "vig0_%d" % sx, 2: "vigt_%d" % sx}); caja(s, sx * 1.36, sx * (X - .09), D - .152, D - .140, .845, .870, "goma"); caja(s, sx * 1.36, sx * (X - .09), D + .140, D + .152, .845, .870, "goma")
        G = [(2.215, .735), (X - .100, .735), (X - .100, .375), (2.300, .375)]; c = p(2.3, D, .55); [cara(s, [p(x, D + e, h) for x, h in G], "brazo", c) for e in (-.08, .08)]; [cara(s, [p(a[0], D - .08, a[1]), p(a[0], D + .08, a[1]), p(b[0], D + .08, b[1]), p(b[0], D - .08, b[1])], "verde2", c) for a, b in zip(G[1:], G[2:] + G[:1])]
        tubos(s, [p(X - .10, D - .10, .72), p(2.05, D - .12, .60), p(1.70, D - .10, .545), p(1.38, D - .02, .60)], .018, "goma", 6); tubos(s, [p(X - .11, D - .13, .98), p(X - .10, D - .15, .80), p(X - .10, D - .14, .45)], .013, "goma", 5)

# ----------------------------------------------------------------------------- cubierta y trasera
def cubierta(s):
    c = (0, 7, .9); caja(s, -1.440, 1.440, 4.930, 8.935, 1.045, 1.085, "cubierta", kinds={0: "bajo", 1: "verde2", 3: "verde2", "l0": "verde", "l1": "verde"}, charts={2: "cub", "l0": "cub_-1", "l1": "cub_1"})
    for sx in (1, -1): extr(s, [(4.93, .78), (5.02, .78), (5.30, 1.045), (4.93, 1.045)], sx * 1.36, sx * 1.42, "verde2"); caja(s, sx * 1.405, sx * 1.446, 4.93, 7.68, 1.000, 1.090, "verde2", charts={"l%d" % (sx > 0): "bor_%d" % sx})
    caja(s, -1.400, 1.400, 8.060, 8.930, .775, 1.045, "viga", kinds={0: "bajo"}, charts={1: "vtras", 3: "vdel", "l0": "vlat_-1", "l1": "vlat_1"}); caja(s, -1.400, 1.400, 7.660, 7.760, .775, 1.045, "bajo2")
    for sx in (1, -1):
        p = lambda x, d, h, sx=sx: (sx * x, d, h); prisma(s, [p(x, 8.942, h) for x, h in ((1.390, .785), (1.110, .785), (1.110, 1.035), (1.390, 1.035))], (0, -.013, 0), "rayas", "verde2", "ray_t%d" % sx); caja(s, sx * 1.400, sx * 1.462, 8.440, 8.925, .795, 1.040, "viga", charts={"l%d" % (sx > 0): "cof_%d" % sx}); tubos(s, [p(1.37, 8.53, 1.085), p(1.37, 8.54, 1.270), p(1.37, 8.90, 1.270), p(1.37, 8.91, 1.085)], .013, "verde2", 6); caja(s, sx * 1.00, sx * 1.08, 8.905, 8.950, .80, 1.10, "verde2"); caja(s, sx * .54, sx * .575, 8.93, 8.945, .79, 1.03, "verde2")
    # trampillas y herrajes del centro
    for x in (.45, -.35): extr(s, [(8.50, 1.085), (8.95, 1.085), (8.95, 1.105), (8.72, 1.150), (8.50, 1.130)], x - .17, x + .17, "verde2"); tubo(s, (x - .05, 8.90, 1.125), (x + .05, 8.90, 1.125), .035, "verde2", 9)
def popa(s):
    """Travesano de las luces, placas a rayas, matricula, faldillas y bandeja plegada de atras."""
    c = (0, 8.4, .4); caja(s, -1.420, 1.420, 8.480, 8.610, .360, .545, "bajo2", kinds={0: "bajo"}); [caja(s, sx * .96, sx * 1.45, 8.608, 8.622, .372, .515, "goma") for sx in (1, -1)]; caja(s, -.75, .75, 8.40, 8.60, .10, .36, "bajo2"); tubo(s, (0, 8.60, .22), (0, 8.74, .22), .07, "verde2", 10); caja(s, -.06, .06, 8.72, 8.79, .15, .29, "verde2")
    for sx in (1, -1):
        p = lambda x, d, h, sx=sx: (sx * x, d, h); prisma(s, [p(x, 8.640, h) for x, h in ((.864, .080), (1.440, .080), (1.440, .242), (.864, .242))], (0, -.012, 0), "rayas", "verde2", "ray_b%d" % sx, "bajo2"); prisma(s, [p(x, 8.530, h) for x, h in ((.95, .050), (1.395, .050), (1.395, .420), (.95, .420))], (0, -.02, 0), "goma", "goma", None, "goma"); tubo(s, p(1.395, 8.610, .440), p(1.395, 8.640, .440), .056, "piloto", 12); tubo(s, p(1.415, 8.528, .426), p(1.450, 8.528, .426), .032, "ambar", 9); caja(s, sx * 1.00, sx * 1.30, 8.610, 8.640, .400, .485, "piloto_l", charts={1: "pil_%d" % sx}); [caja(s, sx * x - .03, sx * x + .03, 8.28, 8.48, .36, .78, "bajo2") for x in (.45, 1.15)]
        tubos(s, [p(1.40, 8.50, .545), p(1.42, 8.44, .66), p(1.40, 8.40, .775)], .018, "goma", 5)
    prisma(s, [(x, 8.665, h) for x, h in ((1.350, .560), (1.080, .560), (1.080, .755), (1.350, .755))], (0, -.012, 0), "matricula", "verde2", "matr", "bajo2"); caja(s, 1.12, 1.31, 8.60, 8.655, .55, .60, "verde2"); caja(s, 1.19, 1.24, 8.58, 8.655, .60, .78, "verde2")
    # bandeja plegada: dos brazos y un bastidor de tubo inclinado hacia atras
    A, B = (9.130, .395), (9.600, -.160); q = lambda x, t: (x, A[0] + (B[0] - A[0]) * t, A[1] + (B[1] - A[1]) * t); x0, x1 = .690, -.820
    tubos(s, [q(x0, 0), q(x0, .93), q(x0 - .05, 1), q(x1 + .05, 1), q(x1, .93), q(x1, 0), q(x0, 0)], .021, "verde2", 6)
    for x in (.40, .10, -.20, -.52): tubo(s, q(x, 0), q(x, 1), .015, "verde2", 5, tapas=False)
    tubo(s, q(x0, .5), q(x1, .5), .015, "verde2", 5, tapas=False)
    for x in (.38, -.25): prisma(s, [(x - .02, 8.88, .775), (x - .02, 8.96, .775), (x - .02, 9.17, .395), (x - .02, 9.09, .395)], (.04, 0, 0), "verde2", "verde2", None, "verde2"); tubo(s, (x, 8.62, .45), q(x, .55), .014, "verde2", 5, tapas=False)
def carrete(s):
    """Carrete del cable de datos, en el costado derecho."""
    C = (7.161, .798); x0, x1 = -1.47, -1.80
    for x, e in ((x0, .015), (x1, -.015)): tubo(s, (x, *C), (x + e, *C), .262, "verde2", 22, tapas=True); 
    tubo(s, (x0, *C), (x1, *C), .215, "cable", 18, tapas=False); tubo(s, (x1 - .015, *C), (x1 - .05, *C), .055, "verde2", 10)
    for k in range(4): w = math.pi * k / 2 + .4; a = lambda r: (x1 - .016, C[0] + r * math.sin(w), C[1] + r * math.cos(w)); tubo(s, a(.05), a(.25), .016, "verde2", 4, tapas=False)
    caja(s, -1.47, -1.40, 6.93, 7.40, .52, 1.045, "verde2"); prisma(s, [(-1.835, 7.161 - .04, .78), (-1.835, 7.161 + .04, .78), (-1.835, 7.161 + .04, 1.075), (-1.835, 7.161 - .04, 1.075)], (.014, 0, 0), "verde2", "verde2", None, "verde2"); caja(s, -1.835, -1.43, 7.12, 7.20, 1.060, 1.085, "verde2")

# ----------------------------------------------------------------------------- mesa giratoria y lanzador
EL, (DP, HP) = math.radians(38), (7.851, 1.537)
def G(x, u, t): return (x, DP - u * math.cos(EL) + t * math.sin(EL), HP + u * math.sin(EL) + t * math.cos(EL))
DT = 6.816                                                # eje de giro
BOCA = G(-.537, 5.206 + .10, 1.138 + .407)                # boca del contenedor alto de la derecha, por donde sale el misil
PUNTOS = {"missile01": BOCA, "adj_missile01": BOCA, "Point_PROJECTILE": BOCA}
def mesa(s):
    tubo(s, (0, DT, 1.085), (0, DT, 1.150), .80, "verde2", 32, tapas=False, chart=None)
    for sx in (1, -1):
        p = lambda x, d, h, sx=sx: (sx * x, d, h); L = "l%d" % (sx > 0)
        extr(s, [(6.000, 1.150), (7.640, 1.150), (7.760, 1.360), (6.070, 1.360), (6.000, 1.280)], sx * .640, sx * .930, "mesa", charts={L: "mes_%d" % sx, 2: "mest_%d" % sx})
        extr(s, [(7.360, 1.360), (7.760, 1.360), (8.030, 1.560), (7.700, 1.830), (7.560, 1.830)], sx * .770, sx * .840, "mesa", charts={L: "cue_%d" % sx}); extr(s, [(7.700, 1.250), (7.960, 1.250), (8.030, 1.560), (7.760, 1.360)], sx * .700, sx * .900, "verde2"); tubo(s, p(.72, 7.610, 1.757), p(.96, 7.610, 1.757), .062, "metal", 12); tubo(s, p(.93, 7.610, 1.757), p(.975, 7.610, 1.757), .040, "verde2", 9)
        actuador(s, sx)
    caja(s, -.640, .640, 6.000, 6.320, 1.150, 1.330, "mesa", kinds={0: "bajo"}); caja(s, -.640, .640, 7.150, 7.640, 1.150, 1.420, "mesa", kinds={0: "bajo"}); caja(s, -.56, .56, 6.42, 7.06, 1.150, 1.300, "bajo2"); caja(s, -.50, .50, 7.64, 8.05, 1.200, 1.520, "bajo2", charts={1: "conm"}, kinds={1: "conect"})
    # cajas del lado izquierdo
    caja(s, .940, 1.090, 7.150, 7.350, 1.140, 1.465, "armario", charts={"l1": "cja1"}); caja(s, .940, 1.110, 6.710, 6.915, 1.200, 1.408, "armario", charts={"l1": "cja2"}); caja(s, .930, 1.120, 7.540, 7.960, 1.355, 1.415, "verde2"); [caja(s, .92, .96, d, d + .08, 1.10, 1.25, "verde2") for d in (6.76, 7.21)]
    # mangueras por la cubierta
    for k, (h, z) in enumerate(((1.105, 0), (1.112, .06), (1.105, .12))): tubos(s, [(1.02 + z, 4.86, 1.36 - .04 * k), (1.12 + z, 5.15, 1.18), (1.15 + z * .8, 5.60, h), (1.12 + z * .7, 6.25, h), (1.02 + z * .5, 6.70, h + .02), (.90, 7.00, 1.16)], .019, lambda i, k=k: "cinta" if i == 1 and k < 2 else "goma", 6)
def actuador(s, sx):
    A, B = (sx * .900, 6.240, 1.250), (sx * .930, 5.334, 3.813); f = lambda t: mez(A, B, t); ax = sg.norm(sg.sub(B, A)); u = (1, 0, 0); v = sg.norm(sg.cross(ax, u)); u = sg.cross(v, ax); q = lambda a, b, t: tuple(f(t)[i] + a * u[i] + b * v[i] for i in range(3)); L = math.dist(A, B)
    tubo(s, sg.add(A, (-.13, 0, 0)), sg.add(A, (.13, 0, 0)), .085, "verde2", 12); W = lambda w, t0, t1, k, w1=None, ch=None: [cara(s, [q(a * w, b * w, t0), q(a1 * w, b1 * w, t0), q(a1 * (w1 or w), b1 * (w1 or w), t1), q(a * (w1 or w), b * (w1 or w), t1)], k, f((t0 + t1) / 2), ch and ch % i) for i, ((a, b), (a1, b1)) in enumerate((((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))))]
    m = lambda z: z / L; tubo(s, f(m(.05)), f(m(.22)), .115, "verde2", 12); tubo(s, f(m(.22)), f(m(.255)), .175, "verde2", 16); tubo(s, f(m(.255)), f(m(.50)), .105, "verde2", 12, tapas=False)
    for k in range(6): w = 2 * math.pi * k / 6; a = lambda t: q(.140 * math.cos(w), .140 * math.sin(w), t); tubo(s, a(m(.255)), a(m(.50)), .022, "verde2", 5, tapas=False)
    tubo(s, f(m(.50)), f(m(.54)), .175, "verde2", 16); tubo(s, q(-.10 * sx, .22, m(.40)), q(-.10 * sx, .08, m(.40)), .050, "verde2", 9)
    W(.088, m(.54), m(1.66), "actua", ch="act%d_%%d" % sx); cara(s, [q(a * .088, b * .088, m(1.66)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], "verde2", f(0)); W(.098, m(1.50), m(1.62), "verde2"); cara(s, [q(a * .098, b * .098, m(1.62)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], "verde2", f(0))
    R = [.084, .070, .084, .070, .080, .068, .074, .064, .062]; T = [1.62 + k * (L - .07 - 1.62) / 8 for k in range(9)]                       # fuelle de lona
    for (a, r0), (b, r1) in zip(zip(T, R), zip(T[1:], R[1:])): tubo(s, f(m(a)), f(m(b)), r0, "lona", 10, r1, False)
    tubo(s, f(m(L - .09)), f(m(L - .06)), .078, "verde2", 10); tubo(s, sg.add(B, (-.10, 0, 0)), sg.add(B, (.06, 0, 0)), .060, "metal", 10)
def armazon(s):
    """Armazon que lleva los contenedores: largueros, viga del canto con el gancho del mastil, travesanos, tirantes y canaletas."""
    P = [(-.10, -.055), (.50, -.085), (1.25, -.270), (3.20, -.270), (3.93, -.020), (3.93, .085), (-.10, .085)]
    for sx in (1, -1):
        extr(s, [P[1], P[2], P[3], P[4], P[5], (.50, .085)], sx * .615, sx * .730, "armazon", f=G, kinds={5: None}, charts={"l%d" % (sx > 0): "lar_%d" % sx}); extr(s, [P[0], P[1], (.50, .085), P[6]], sx * .615, sx * .730, "armazon", f=G, kinds={1: None}, charts={"l%d" % (sx > 0): "lar_%d" % sx}); extr(s, [(.10, -.055), (.62, -.090), (.62, .085), (.10, .085)], sx * .730, sx * .770, "verde2", f=G)
        cara_ = [(.730, 3.500), (.780, 3.420), (1.030, 3.720), (1.030, 3.860), (.730, 3.860)]; [cara(s, [G(sx * x, u, t) for x, u in cara_], "verde2", G(sx * .85, 3.7, .06)) for t in (.085, .040)]; cara(s, [G(sx * .78, 3.42, .04), G(sx * 1.03, 3.72, .04), G(sx * 1.03, 3.72, .085), G(sx * .78, 3.42, .085)], "verde2", G(sx * .8, 3.8, .06)); prisma(s, [G(sx * .905, u, t) for u, t in ((3.24, .30), (3.50, .30), (3.50, .085), (3.36, .150))], (sx * .012, 0, 0), "verde2", "verde2", None, "verde2"); caja(s, sx * .73, sx * .92, 3.28, 3.44, .19, .285, "verde2", f=G)
        for a, b in (((.60, 3.10), (.10, 1.42)), ((.60, 3.35), (.22, 3.84))): tubo(s, G(sx * a[0], a[1], -.02), G(sx * b[0], b[1], -.02), .034, "verde2", 4, tapas=False)
        caja(s, sx * .58, sx * .74, 3.04, 3.20, -.34, -.20, "verde2", f=G); cuad(s, G(sx * .58, 3.08, -.30), G(sx * .58, 3.18, -.30), G(sx * .40, 3.22, -.24), G(sx * .40, 3.12, -.24), "verde2", G(sx * .5, 3.15, 0))
        # tensores y apoyos de los contenedores
        for u in (1.17, 3.89): caja(s, sx * .10, sx * 1.02, u - .035, u + .035, .085, .230, "verde2", f=G) if u < 3 else None
    a = .045; extr(s, [(3.845, -.020), (4.005, -.020), (4.020, .030), (4.020, .250), (3.990, .300), (3.845, .300)], -1.040, 1.040, "armazon", f=G, charts={1: "vca", 3: "vca2", 0: "vca0", 5: "vca5"})
    K = [(1.040, -.020), (1.344, .035), (1.344, .090), (1.344, .215), (1.300, .225), (1.270, .120), (1.180, .120), (1.140, .250), (1.040, .300)]; Z = G(1.15, 3.93, .08)
    for L in (K[:3] + [K[5], K[6]], [K[2], K[3], K[4], K[5]], [K[0], K[6], K[7], K[8]]): [cara(s, [G(x, u, t) for x, t in L], "armazon", Z) for u in (3.860, 4.005)]
    for i in range(8): x, y = K[i], K[i + 1]; o = {0: (0, .1), 1: (-.1, 0), 2: (-.1, 0), 4: (.1, 0), 6: (-.1, 0)}.get(i, (0, -.1)); m = G((x[0] + y[0]) / 2 + o[0], 3.93, (x[1] + y[1]) / 2 + o[1]); cara(s, [G(x[0], 3.86, x[1]), G(x[0], 4.005, x[1]), G(y[0], 4.005, y[1]), G(y[0], 3.86, y[1])], "verde2", m)
    caja(s, -.62, .62, 3.080, 3.300, -.250, -.120, "verde2", f=G); caja(s, -.62, .62, 1.180, 1.420, -.220, -.090, "verde2", f=G); caja(s, -.62, .62, .980, 1.060, -.150, .060, "verde2", f=G); caja(s, -.62, .62, .02, .12, -.050, .080, "verde2", f=G)
    # rejilla de paso entre los contenedores
    for x in (-.115, -.058, 0, .058, .115): caja(s, x - .006, x + .006, 1.42, 3.84, .060, .085, "arma", f=G)
    for k in range(18): u = 1.45 + .138 * k; caja(s, -.125, .125, u - .006, u + .006, .060, .085, "arma", f=G)
    [caja(s, sx * .730, sx * .862, 2.650, 3.290, -.030, .150, "armazon", f=G) for sx in (1, -1)]
# contenedores
XM, SM = .537, .408                                       # centro y semiancho
CU, CB = -.185, 5.206                                     # culata y boca
T0 = (.304, 1.138); HT_ = .814                            # bajo de cada piso y altura
COST = (.225, .500, 1.150, 1.630, 1.980, 2.450, 2.810, 3.215, 3.885, 4.430, 4.960)            # costillas
RE = .092                                                 # cuanto se mete la chapa entre costillas
def _curva(P, n=2):
    """Redondea un poligono cortando sus esquinas."""
    for _ in range(n): P = [q for a, b in zip(P, P[1:] + P[:1]) for q in ((a[0] * .75 + b[0] * .25, a[1] * .75 + b[1] * .25), (a[0] * .25 + b[0] * .75, a[1] * .25 + b[1] * .75))]
    return P
# Camuflaje calcado de las fotos, en (u, z) para el costado y en (a, z) para las tapas; a = x desde el centro del contenedor y z desde su base. 1 marron, 2 negro
M_COST = [(1, _curva(L)) for L in ([(-.30, .95), (.16, .95), (.10, .40), (-.02, .20), (-.30, .16)], [(1.12, .50), (1.28, .52), (1.45, .46), (1.49, .30), (1.45, .12), (1.80, .06), (1.80, -.1), (1.12, -.1)], [(1.84, .95), (2.06, .95), (2.03, .70), (1.88, .73)], [(2.05, .95), (2.50, .95), (2.42, .56), (2.36, .22), (2.08, .22)], [(3.36, -.1), (3.42, .32), (3.60, .38), (3.80, .30), (3.93, .38), (3.93, -.1)], [(4.26, .10), (4.44, .38), (4.62, .22), (4.62, .0)])] + [(2, _curva(L)) for L in (
    [(-.30, .20), (-.02, .20), (.16, .34), (.30, .20), (.20, -.1), (-.30, -.1)], [(.36, .72), (.66, .66), (.72, .30), (.62, -.1), (.34, -.1)], [(.80, .95), (1.38, .95), (1.30, .68), (1.16, .56), (1.04, .40), (.94, .46), (.88, .66)], [(1.69, .62), (1.80, .77), (1.94, .75), (2.06, .70), (2.06, .24), (1.70, .24)], [(2.04, .24), (2.44, .24), (2.44, -.1), (2.04, -.1)], [(2.44, .95), (3.24, .95), (3.40, .72), (3.48, .50), (3.42, .28), (3.28, .20), (3.06, .24), (2.90, -.1), (2.46, -.1)], [(4.20, .52), (4.28, .72), (4.42, .80), (5.30, .80), (5.30, .60), (4.96, .58), (4.84, .38), (4.60, .30), (4.44, .16), (4.26, .28)])]
M_CUL = [(1, _curva(L)) for L in ([(.50, .90), (-.05, .90), (-.04, .63), (.08, .66), (.14, .62), (.19, .72), (.25, .69), (.31, .58), (.36, .53), (.50, .50)],)] + [(2, _curva(L)) for L in ([(-.03, .90), (-.50, .90), (-.50, .50), (-.29, .50), (-.265, .42), (-.245, .29), (-.205, .26), (-.155, .29), (-.135, .43), (-.07, .47), (-.035, .60)], [(.50, .21), (.33, .27), (.22, .34), (.11, .28), (.03, .22), (.01, .12), (.03, -.1), (.50, -.1)])]
M_BOC = [(1, _curva(L)) for L in ([(-.50, .90), (-.155, .90), (-.17, .69), (-.21, .65), (-.29, .66), (-.50, .73)], [(-.50, .48), (-.16, .44), (-.08, .41), (-.11, .27), (-.30, .24), (-.50, .18)])] + [(2, _curva(L)) for L in ([(-.42, -.1), (-.02, -.1), (-.03, .18), (-.085, .29), (-.16, .315), (-.27, .29), (-.35, .20), (-.41, .10)], [(.09, .90), (.50, .90), (.50, .20), (.35, .20), (.30, .28), (.24, .37), (.12, .345), (.03, .39), (-.01, .52), (.03, .61), (.10, .60), (.12, .70)])]
def _dentro(P, x, y):
    import numpy as np
    r = np.zeros(x.shape, bool)
    for (a, b), (c, d) in zip(P, P[1:] + P[:1]):
        if b != d: r ^= ((b > y) != (d > y)) & (x < (c - a) * (y - b) / (d - b) + a)
    return r
def ck(x, u, t):
    """Tono del camuflaje en un punto del lanzador: 0 verde, 1 marron, 2 negro. Los cuatro contenedores llevan las mismas manchas."""
    import numpy as np
    x, u, t = [np.atleast_1d(np.asarray(v, float)) for v in np.broadcast_arrays(x, u, t)]; a, z = x - np.where(x > 0, XM, -XM), t - np.where(t > 1.127, T0[1], T0[0]); r = np.zeros(x.shape, int); cul, boc = u < CU + .010, u > CB - .010
    arriba = ~cul & ~boc & (z - HT_ / 2 > np.abs(a)); v = np.where(arriba, .80 - (SM - np.abs(a)) * .85, z); uu = np.where(arriba & (a * x < 0), u + .55, u)          # el techo, que no se ve bien, repite el costado doblado hacia dentro
    for M_, donde, p, q in ((M_COST, ~cul & ~boc, uu, v), (M_CUL, cul, a, z), (M_BOC, boc, a, z)):
        for k, P in M_: r[donde & _dentro(P, p, q)] = k
    return r
def kc(P):
    """Tipo de una pieza pequena segun el camuflaje de su centro (ejes del lanzador)."""
    return ("cont_v", "cont_m", "cont_n")[int(ck(*P)[0])]
def contenedor(s, sx, k):
    X, t0 = sx * XM, T0[k]; t1 = t0 + HT_; n = "%d%d" % (sx > 0, k); g = lambda a, u, t: G(X + a, u, t0 + t); c = g(0, 2.5, HT_ / 2); r = SM - RE
    # chapa del cuerpo, metida entre las costillas
    for nom, A, B in (("a", (r, RE), (r, HT_ - RE)), ("b", (-r, RE), (-r, HT_ - RE)), ("c", (-r, HT_ - RE), (r, HT_ - RE)), ("d", (-r, RE), (r, RE))): cara(s, [g(A[0], CU + .05, A[1]), g(A[0], CB - .05, A[1]), g(B[0], CB - .05, B[1]), g(B[0], CU + .05, B[1])], "cont" if nom != "d" else "cont_b", c, "con%s_%s" % (nom, n) if nom != "d" else None)
    # tapas: canto y placa
    for u, e, nom in ((CU, .085, "cul"), (CB, -.085, "boc")):
        q = SM - .012; cara(s, [g(-q, u, .012), g(q, u, .012), g(q, u, HT_ - .012), g(-q, u, HT_ - .012)], "tapa", c, "%s_%s" % (nom, n)); a, b = u + e * .15, u + e
        for (x0, z0), (x1, z1), ch in (((SM, 0), (SM, HT_), "a"), ((-SM, 0), (-SM, HT_), "b"), ((-SM, HT_), (SM, HT_), "c"), ((-SM, 0), (SM, 0), "d")): cara(s, [g(x0, a, z0), g(x0, b, z0), g(x1, b, z1), g(x1, a, z1)], "cont" if ch != "d" else "cont_b", c, "con%s_%s" % (ch, n) if ch != "d" else None); i = lambda x, z: (x * (q / SM), HT_ / 2 + (z - HT_ / 2) * (1 - .024 / HT_)); (p0, y0), (p1, y1) = i(x0, z0), i(x1, z1); cara(s, [g(x0, a, z0), g(x1, a, z1), g(p1, u, y1), g(p0, u, y0)], kc((X + (x0 + x1) / 2, u + e * .3, t0 + (z0 + z1) / 2)), c)
        aro(s, g, b, SM, r, 1 if e > 0 else -1, X, t0)
    for u in COST:
        w = .030 if u not in (1.150, 3.885) else .042
        for (x0, z0), (x1, z1), ch in (((SM, 0), (SM, HT_), "a"), ((-SM, 0), (-SM, HT_), "b"), ((-SM, HT_), (SM, HT_), "c"), ((-SM, 0), (SM, 0), "d")): cara(s, [g(x0, u - w / 2, z0), g(x0, u + w / 2, z0), g(x1, u + w / 2, z1), g(x1, u - w / 2, z1)], "cont" if ch != "d" else "cont_b", c, "con%s_%s" % (ch, n) if ch != "d" else None)
        for e in (w / 2, -w / 2): aro(s, g, u + e, SM, r, 1 if e > 0 else -1, X, t0)
    # huecos para la carretilla: media chapa por fuera
    for a in (SM - .010, -SM + .010):
        for u0, u1 in ((1.645, 1.965), (2.465, 2.795)): cara(s, [g(a, u0, .03), g(a, u1, .03), g(a, u1, .285), g(a, u0, .285)], "cont", c, "con%s_%s" % ("a" if a > 0 else "b", n)); cara(s, [g(a, u0, .285), g(a, u1, .285), g(math.copysign(r, a), u1, .285), g(math.copysign(r, a), u0, .285)], "cont_n", g(a, u0, 0))
    # cierres de los tensores
    for u in (1.150, 3.885):
        for a in (1, -1): caja(s, X + a * (SM - .06), X + a * (SM + .055), u - .055, u + .055, t0 - .035, t0 + .050, "verde2", f=G); k and caja(s, X + a * (SM - .05), X + a * (SM + .020), u - .040, u + .040, t1 - .01, t1 + .045, "verde2", f=G)
    bastidores(s, X, t0)
    # conectores de la culata
    for a, z, q in ((-.040, .137, .052), (-.180, .137, .046)): tubo(s, g(a, CU, z), g(a, CU - .020, z), q, "cont_v", 12, tapa="cont_n"); tubo(s, g(a, CU - .020, z), g(a, CU - .030, z), q * .60, "cont_v", 10, tapa="cont_n" if a > -.1 else "cont_v")
    for a in (1, -1): argolla(s, g(a * .30, 4.43 + .0, HT_ + .035), (1, 0, 0), .040, .008, "verde2", 8) if k else None
def aro(s, g, u, R, r, sg_, X, t0):
    """Cara de una costilla: marco cuadrado entre el canto y la chapa."""
    O = [(-R, 0), (R, 0), (R, HT_), (-R, HT_)]; I = [(-r, RE), (r, RE), (r, HT_ - RE), (-r, HT_ - RE)]
    for i in range(4): j = (i + 1) % 4; m = ((O[i][0] + O[j][0]) / 2, (O[i][1] + O[j][1]) / 2); cara(s, [g(O[i][0], u, O[i][1]), g(O[j][0], u, O[j][1]), g(I[j][0], u, I[j][1]), g(I[i][0], u, I[i][1])], kc((X + m[0], min(max(u, CU + .02), CB - .02), t0 + m[1])) if i else "cont_b", g(m[0], u - sg_ * .05, m[1])) if i in (0, 2) else [cara(s, [g(*A, *()) for A in ((L[0][0], u, L[0][1]), (L[1][0], u, L[1][1]), (L[2][0], u, L[2][1]), (L[3][0], u, L[3][1]))], kc((X + m[0], min(max(u, CU + .02), CB - .02), t0 + (L[0][1] + L[1][1]) / 2)), g(m[0], u - sg_ * .05, (L[0][1] + L[1][1]) / 2)) for h in (0, 1) for L in [(mez(O[i], O[j], .5 * h), mez(O[i], O[j], .5 * h + .5), mez(I[i], I[j], .5 * h + .5), mez(I[i], I[j], .5 * h))]]
def bastidores(s, X, t0):
    """Bastidores laterales de apoyo, delante y detras, con su patin. Los colores, los de la foto espanola."""
    V, C, N = "cont_v", "cont_m", "cont_n"
    for a in (1, -1):
        x0, x1 = X + a * .472, X + a * .514; f = G; b = lambda u0, u1, z0, z1, k, e=0: caja(s, x0 + a * e, x1 - a * e, u0, u1, t0 + z0, t0 + z1, k, f=f)
        for p0, p1, s0, s1, dr in ((.0, .61, -.420, .680, 1), (4.434, 5.046, 4.420, 5.450, -1)):
            A = [(p0 - .045, p0 + .045, .0, .30, N if dr > 0 else C), (p0 - .045, p0 + .045, .30, .785, C if dr > 0 else N), (p1 - .045, p1 + .045, .0, .42, N if dr > 0 else C), (p1 - .045, p1 + .045, .42, .785, V if dr > 0 else N), (p0 + .045, p0 + .22, .705, .785, C if dr > 0 else N), (p0 + .22, p1 - .045, .705, .785, V if dr > 0 else N), (p0 + .045, p1 - .045, .0, .100, N if dr > 0 else V)]; [b(*q) for q in A]
            w = s0 + (s1 - s0) * .55; [b(u0, u1, -.110, -.004, k, -.012) for u0, u1, k in ((s0, w, N if dr > 0 else C), (w, s1, N if dr > 0 else V))]
            q0, q1 = ((p1 - .05, .70), (p0 + .05, .11)) if dr > 0 else ((p0 + .05, .70), (p1 - .05, .11)); y = (x0 + x1) / 2; tubo(s, G(y, q0[0], t0 + q0[1]), G(y, q1[0], t0 + q1[1]), .024, V if dr > 0 else N, 4, tapas=False); v = p0 + .05 if dr > 0 else p1 - .05; m = .44; w = q1[0] + (q0[0] - q1[0]) * (m - q1[1]) / (q0[1] - q1[1]); tubo(s, G(y, v, t0 + m), G(y, w, t0 + m), .022, C if dr > 0 else V, 4, tapas=False)
            for u in (p0, p1): tubo(s, G(X + a * (SM - .12), u, t0 + .675), G(x0, u, t0 + .745), .036, V, 6, tapas=False); tubo(s, G(X + a * (SM - .10), u, t0 + .055), G(x0, u, t0 + .055), .030, N, 5, tapas=False); disco(s, G(x1 + a * .004, u, t0 + .745), sg.sub(G(x1 + a, 0, 0), G(x1, 0, 0)), .030, "metal2", 8, atras=.02)
            z = p0 - .045 if dr > 0 else p1 + .045; o = -1 if dr > 0 else 1; y = (x0 + x1) / 2; tubos(s, [G(y, z, t0 + .775), G(y, z + o * .075, t0 + .765), G(y, z + o * .085, t0 + .705), G(y, z, t0 + .665)], .013, C, 5)
def mastil(s):
    """Mastil de la antena de datos: tubo grueso, tubo telescopico y riostra."""
    A, B = (1.260, 7.205), (1.265, 6.965); tubo(s, (*A, 1.820), (*A, 4.980), .0875, "mastil", 16); tubo(s, (*A, 4.980), (*A, 5.000), .098, "verde2", 16); tubo(s, (*A, 2.30), (*A, 2.36), .100, "verde2", 16)
    tubo(s, (*B, 1.880), (*B, 5.020), .0425, "mastil", 12); tubo(s, (*B, 5.020), (*B, 5.560), .034, "verde2", 10); [tubo(s, (*B, h), (*B, h + .025), .050, "verde2", 10) for h in (2.62, 3.25, 3.90, 4.55, 4.995)]; tubo(s, (*B, 5.56), (*B, 5.60), .052, "verde2", 10); tubo(s, (*B, 5.60), (*B, 5.74), .026, "verde2", 8, .016)
    for h in (2.33, 4.86): caja(s, 1.225, 1.300, B[1] - .02, A[1] - .06, h - .03, h + .03, "verde2")
    caja(s, 1.150, 1.330, 6.860, 7.060, 2.56, 2.70, "verde2"); tubo(s, G(.62, 1.33, -.13), (1.18, 6.98, 2.63), .040, "verde2", 8); tubo(s, (1.235, 6.93, 1.93), (1.069, 6.402, 1.327), .028, "verde2", 7); caja(s, 1.02, 1.12, 6.36, 6.45, 1.09, 1.34, "verde2")
    caja(s, 1.18, 1.35, B[1] - .06, B[1] + .06, 5.17, 5.19, "verde2"); tubos(s, [(1.31, B[1], 5.18), (1.35, B[1] - .05, 5.05), (1.31, B[1] - .01, 4.90)], .011, "goma", 5); tubos(s, [(1.312, B[1] + .01, 4.90), (1.315, B[1] + .02, 3.9), (1.312, B[1] + .02, 2.75), (1.22, 6.70, 1.60), (1.10, 6.60, 1.12)], .010, "goma", 5)
    tubo(s, (*B, 5.74), (B[0], B[1] + .02, 6.640), .010, "antena", 5, .006); n, m = 14, 2
    for lado in (1, -1):
        for i in range(n):
            for j in range(m): L = [tela((i + a) / n, (j + b) / m) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))]; c = med(L); cuad(s, *L, "bandera", (c[0] - lado, c[1], c[2]), "band_%d" % lado)
def tela(u, v):
    """Punto de la bandera: u del asta a la punta, v de abajo arriba. Mide 1,30 x 0,85 m, como la de los demas blindados; va en lo alto del mastil."""
    h = 5.770 + .85 * v; w = 2 * math.pi * (1.15 * u - .12 * v); return (1.265 + .060 * math.sqrt(u) * math.sin(w), 6.966 + .018 * v + 1.255 * u, h - .20 * u ** 1.5 + .018 * u * math.cos(w))
def suave(P, n=3):
    """Curva que pasa por los puntos (Catmull-Rom)."""
    P = [P[0]] + P + [P[-1]]; L = []
    for a, b, c, d in zip(P, P[1:], P[2:], P[3:]):
        for k in range(n): t = k / n; L.append(tuple(.5 * (2 * b[i] + (c[i] - a[i]) * t + (2 * a[i] - 5 * b[i] + 4 * c[i] - d[i]) * t * t + (3 * b[i] - a[i] - 3 * c[i] + d[i]) * t ** 3) for i in range(3)))
    return L + [P[-1]]
def cables(s):
    """Mangueras de la culata: codo en cada contenedor, bajada por la izquierda y vuelta hasta la caja de conexiones, con sus cintas de color."""
    for sx in (1, -1):
        X = sx * XM
        for k in (0, 1):
            g = lambda a, u, z: G(X + a, CU + u, T0[k] + z); tubo(s, g(.255, .01, .155), g(.255, -.080, .155), .040, "conec", 9); tubo(s, g(.265, -.080, .160), g(.105, -.105, .080), .030, "conec", 8)
            P = [g(.115, -.103, .085), g(.250, -.130, -.010), g(.345, -.125, -.110)]; y, h = P[-1][1], P[-1][2]; x = X + .345; z = (.42 if sx > 0 else -.16) - .13 * k
            if k: q = G(x + .03, CU - .12, T0[0] + .22); P += [q, (x + .03, q[1] - .02, q[2] - .24)]; y, h = P[-1][1], P[-1][2]
            P += [(x + .01, y - .02, max(1.36, h - .20)), ((x * .75 + z * .25), 8.40 + .06 * k, 1.235), ((x * .3 + z * .7), 8.28 + .06 * k, 1.225), (z, 8.20, 1.32), (z, 8.10, 1.36)]; tubo(s, (z, 8.12, 1.36), (z, 8.045, 1.36), .038, "conec", 8); L = suave(P, 3); n = len(L) - 1; cin = {round(n * f): c for f, c in ((.08, "cinta"), (.42, "cinta_a"), (.52, "cinta"), (.70, "cinta"), (.86, "cinta"))}; tubos(s, L, .026, lambda i: cin.get(i, "goma"), 6)
        a = G(sx * XM + .22, CU - .07, T0[1] + .03); tubos(s, suave([a, G(sx * XM + .13, CU - .10, T0[0] + .55), G(sx * XM + .04, CU - .10, T0[0] + .20)], 3), .010, "goma", 4)

ESCALA = {**{k: .16 for k in ("bajo", "bajo2", "hondo", "goma_i", "antena", "muelle", "cable")}, **{k: .30 for k in ("goma", "verde2", "arma", "metal", "metal2", "taco", "taco_l", "banda", "llanta_h", "cont_v", "cont_m", "cont_n", "cont_b", "cinta", "cinta_a", "conec", "lama", "lona", "escape", "ambar", "ambar2")}, **{k: .50 for k in ("techo", "mesa", "gato", "vastago", "zapata", "tolva", "armario", "deposito", "mastil", "armazon", "viga", "cubierta", "piso", "verde", "faja", "lama_n", "mandos", "conect")}, "actua": .75, "cont": .60, "tapa": 1.0, "nariz": .80, "frente": .60, "lado": .70, "gen": .72, "rayas": 1.0, "radiador": .8, "brazo": .62, "matricula": 2.2, "bandera": .80, "flanco": .85, "llanta": .85, "cristal": .5, "tirador": .8, "piloto_l": 1.0}
CURVAS, SUAVES = {"flanco", "banda", "llanta", "gato", "vastago", "mastil", "lona", "llanta_h"}, set()
def normales(verts, tope=.86):
    """En las piezas redondas se promedian las normales de las caras vecinas a menos de unos 30 grados, para que no se vean las facetas."""
    G_ = {}
    for v in verts:
        if v["pos"] in SUAVES: G_.setdefault(v["pos"], []).append(v)
    for L in G_.values():
        N = list({tuple(round(c, 4) for c in v["normal"]) for v in L}); R = [sg.norm(tuple(map(sum, zip(*[m for m in N if sg.dot(m, v["normal"]) > tope])))) for v in L]
        for v, n in zip(L, R): v["normal"] = n
def build():
    s = sg.Ship(); HUESO[0] = BODY
    for f in (ruedas, bastidor, delante, cabina, motor, guardas, generador, armarios, bajos, estabilizadores, cubierta, popa, carrete, mesa, armazon, mastil, cables): f(s)
    pasarela(s, 1, 1.430, 1.215, 2.935); pasarela(s, -1, 1.925, 1.190, 2.830); [contenedor(s, sx, k) for sx in (1, -1) for k in (0, 1)]
    SUAVES.clear(); SUAVES.update(tuple(p) for f in s.faces if f["kind"] in CURVAS for p in f["pts"])
    for f in s.faces: f["esc"] = .85 if str(f["chart"])[:3] == "rue" else ESCALA.get(f["kind"], .5)
    return s

# ----------------------------------------------------------------------------- pintura
VERDE = (90, 93, 75)                                      # verde del camion: en la foto espanola es mas gris que el de los contenedores
CAMO = ((82, 90, 66), (94, 73, 61), (54, 53, 53))         # verde, marron y negro de los contenedores
def tono(k, c=VERDE): return tuple(max(0, min(255, int(v * k))) for v in c)
LISOS = ("verde", "techo", "nariz", "frente", "lado", "tolva", "faja", "gen", "armario", "deposito", "brazo", "gato", "viga", "cubierta", "mesa", "actua", "armazon", "mastil", "marco_v", "tapa_e", "paragolpes", "llanta", "zapata", "piso", "radiador", "mandos", "conect", "tirador", "lama_n")
COLOURS = {k: VERDE for k in LISOS}
COLOURS.update({"cont": CAMO[0], "tapa": CAMO[0], "cont_v": CAMO[0], "cont_b": tono(.78, CAMO[0]), "cont_m": CAMO[1], "cont_n": CAMO[2], "verde2": tono(.92), "tapa_e": tono(.80), "bajo": tono(.32), "bajo2": tono(.46), "hondo": (24, 26, 23), "lama": tono(.86), "lama_n": tono(.40), "llanta_h": tono(.42), "goma": (36, 36, 37), "goma_i": (30, 30, 31), "flanco": (40, 40, 40), "banda": (32, 32, 33), "taco": (46, 46, 46), "taco_l": (38, 38, 38), "muelle": (44, 46, 42), "metal": (120, 120, 114), "metal2": (96, 98, 90), "vastago": (62, 62, 64), "cristal": (40, 50, 52), "espejo": (120, 132, 138),
                "faro": (206, 206, 196), "ambar": (206, 104, 30), "ambar2": (186, 168, 96), "piloto": (150, 30, 28), "piloto_l": (120, 34, 30), "matricula": (222, 220, 212), "rayas": (224, 222, 214), "tirante": (226, 176, 40), "arma": (40, 42, 42), "antena": (44, 46, 42), "bandera": (172, 26, 32), "cinta": (92, 178, 156), "cinta_a": (46, 84, 160), "conec": (112, 112, 100), "lona": (112, 112, 96), "cable": (38, 38, 38), "escape": (80, 77, 70)})
PLAIN, GRIME = set(COLOURS), 0.3
ROJO, GUALDA = (196, 34, 36), (236, 188, 30)
LETRAS_ = {**LETRAS, "2": [[(0, .84), (.12, 1), (.40, 1), (.52, .86), (.52, .64), (0, 0), (.54, 0)]], "4": [[(.38, 0), (.38, 1), (0, .26), (.56, .26)]], "6": [[(.50, .86), (.38, 1), (.12, 1), (0, .86), (0, .14), (.12, 0), (.40, 0), (.52, .14), (.52, .46), (.40, .58), (.12, .58), (0, .46)]]}
ANCHO = {" ": .28, "I": .24, "1": .34, "-": .36, ".": .20}
def rotulo(D, q, t, alto, ancho, col, w, u):
    """Letra encajada en su ancho. q(a, b): metros a lo largo y hacia arriba."""
    n = sum(ANCHO.get(c, .54) for c in t) + .24 * (len(t) - 1); e = (ancho - w) / n; x = 0; g = max(1, int(w * u))
    for c in t:
        for L in LETRAS_.get(c, [[(.06, .46), (.14, .46)]]): P = [q(w / 2 + (x + a) * e, w / 2 + b * (alto - w)) for a, b in L]; D.line(P, fill=col, width=g, joint="curve"); [D.ellipse((p[0] - g / 2, p[1] - g / 2, p[0] + g / 2, p[1] + g / 2), fill=col) for p in P]
        x += ANCHO.get(c, .54) + .24
def puntos(c, density):
    """Coordenadas en metros de cada pixel de una pieza plana del atlas (con dos pixeles de margen)."""
    import numpy as np
    e = density * c["k"]; x0, y0 = int(c["px"] * 3) - 6, int(c["py"] * 3) - 6; w, h = int(c["w"] * 3) + 13, int(c["h"] * 3) + 13; x0, y0 = max(0, x0), max(0, y0)
    a = c["x0"] + ((x0 + np.arange(w) + .5) / 3 - c["px"]) / e; b = c["y1"] - ((y0 + np.arange(h) + .5) / 3 - c["py"]) / e; a, b = np.meshgrid(a, b); R, U = c["R"], c["U"]; N = sg.cross(R, U); k = sg.dot(c["faces"][0]["pts"][0], N)
    return x0, y0, [((R[i] * a + U[i] * b + N[i] * k) - o) / M - z for i, (o, z) in enumerate(((XC, 0), (Y1, 0), (Z0, SUELO)))]
def aL(x, d, h):
    """De metros del vehiculo a los ejes del lanzador."""
    a, b = d - DP, h - HP; return x, -a * math.cos(EL) + b * math.sin(EL), a * math.sin(EL) + b * math.cos(EL)
def extra(img, d, charts, density, to_px):
    """Detalle pintado a tres veces el tamano y reducido: camuflaje, rayas, juntas, rejillas, ruedas y marcas."""
    import numpy as np
    K_ = 3; A = np.asarray(img.convert("RGB")).astype(np.float32); rng = np.random.default_rng(31); g = np.zeros(A.shape[:2], np.float32)
    for n, p in ((90, .035), (340, .028)): g += p * (np.asarray(Image.fromarray(rng.random((n, n)).astype(np.float32)).resize(img.size, Image.BICUBIC)) * 2 - 1)
    B = np.array(Image.fromarray(np.clip(A * (1 + g[..., None]), 0, 255).astype(np.uint8)).resize((img.width * K_, img.height * K_), Image.NEAREST)); pal = np.array(CAMO, np.float32)
    for c in charts:
        kind, key = c["faces"][0]["kind"], str(c["key"])
        if kind in ("cont", "tapa"):
            x0, y0, P = puntos(c, density); S = B[y0:y0 + P[0].shape[0], x0:x0 + P[0].shape[1]]; q = [p[:S.shape[0], :S.shape[1]] for p in P]; k = ck(*aL(*q)); f = S.astype(np.float32) @ np.array([.3, .5, .2], np.float32) / sum(a * b for a, b in zip(CAMO[0], (.3, .5, .2))); S[:] = np.clip(pal[k] * f[..., None], 0, 255).astype(np.uint8)
        elif kind == "rayas":
            x0, y0, P = puntos(c, density); S = B[y0:y0 + P[0].shape[0], x0:x0 + P[0].shape[1]]; q = [p[:S.shape[0], :S.shape[1]] for p in P]; W = [m3(p) for p in c["faces"][0]["pts"]]; h0, h1 = min(p[2] for p in W), max(p[2] for p in W); l = math.dist(*[next(p for p in W if abs(p[2] - h) < 1e-6 and abs(p[0]) == min(abs(r[0]) for r in W if abs(r[2] - h) < 1e-6)) for h in (h0, h1)]); r = np.abs(q[0]) + (q[2] - h0) / (h1 - h0) * l; S[(r - .80) % .283 < .1415] = ROJO
    lona_ = Image.fromarray(B); del B; pinta(ImageDraw.Draw(lona_), charts, density * K_, lambda c, p: tuple(v * K_ for v in to_px(c, p))); img.paste(lona_.resize(img.size, Image.BOX))
BORDES = {"lado", "nariz", "frente", "techo", "tolva", "faja", "gen", "armario", "deposito", "brazo", "viga", "cubierta", "mesa", "armazon", "paragolpes", "tapa", "cont", "marco_v", "tapa_e", "zapata", "actua"}
def pinta(D, charts, density, to_px):
    JU, TO, LU = tono(.46), tono(.66), tono(1.16); rnd = random.Random(8); ch = {}
    for c in charts:
        key = str(c["key"]); ch[key] = c; u = density * M * c["k"]; lw = max(2, round(.009 * u)); q = lambda x, d, h, c=c: to_px(c, Q(x, d, h)); sx = -1 if "-1" in key else 1; kind = c["faces"][0]["kind"]
        def linea(a, b, col=JU, w=1.0): D.line([q(*a), q(*b)], fill=col, width=max(1, int(lw * w)))
        def raya(L, col=JU, w=1.0): D.line([q(*p) for p in L], fill=col, width=max(1, int(lw * w)), joint="curve")
        def poli(L, col): D.polygon([q(*p) for p in L], fill=col)
        def punto(p, r=.010, col=TO): a = q(*p); g = r * u; D.ellipse((a[0] - g, a[1] - g, a[0] + g, a[1] + g), fill=col)
        def perno(p, r=.011): a = q(*p); g = r * u; D.ellipse((a[0] - g * 1.2, a[1] - g * .9, a[0] + g * 1.2, a[1] + g * 1.5), fill=tono(.58)); D.ellipse((a[0] - g, a[1] - g, a[0] + g, a[1] + g), fill=tono(.94)); D.ellipse((a[0] - g * .7, a[1] - g * .8, a[0] + g * .4, a[1] + g * .3), fill=tono(1.2))
        if kind in BORDES:                                                                          # cantos: filo gastado por fuera y sombra por dentro
            E = {}; osc, cla = ((tono(.80), tono(1.12)) if kind not in ("cont", "tapa") else ((50, 50, 46), (104, 106, 92)))
            for f in c["faces"]:
                P = f["pts"]
                for a, b in zip(P, P[1:] + P[:1]): k = tuple(sorted((tuple(round(v, 2) for v in a), tuple(round(v, 2) for v in b)))); E[k] = E.get(k, 0) + 1
            for (a, b), n in E.items():
                if n == 1: D.line([to_px(c, a), to_px(c, b)], fill=osc, width=int(lw * 2.2)); D.line([to_px(c, a), to_px(c, b)], fill=cla, width=max(1, int(lw * .8)))
        if key[:5] == "lado_":
            X = lambda d, h: (sx * 1.10, d, h); raya([X(-1.325, .70), X(-1.325, 1.955), X(-.245, 1.955), X(-.235, 1.262), X(-.72, .70), X(-1.325, .70)], JU, 1.8); linea(X(-1.33, HCI - .035), X(.05, HCI - .035), tono(.72), 1.6); raya([X(-1.24, 1.03), X(-.50, 1.03)], tono(.70), 2.2); raya([X(-1.24, 1.012), X(-.52, 1.012)], tono(1.12), 1.0); raya([X(-1.24, .87), X(-.62, .87)], tono(.70), 2.2); raya([X(-1.24, .852), X(-.64, .852)], tono(1.12), 1.0); raya([X(-.195, 1.32), X(-.195, 1.93)], tono(.74), 1.2); [punto(X(d, h), .012, tono(1.24)) for d, h in ((-1.29, 1.86), (-1.29, 1.45), (-.27, 1.86), (-.27, 1.40), (-.98, 1.305), (-.50, 1.305), (-1.05, 1.945), (-.42, 1.945))]
        elif key == "mot":
            X = lambda d, h: (1.11, d, h); [raya([X(a + .03, h0), X(b - .03, h0), X(b, h0 + .03), X(b, h1 - .03), X(b - .03, h1), X(a + .03, h1), X(a, h1 - .03), X(a, h0 + .03), X(a + .03, h0)], t, w) for a, b, h0, h1 in ((.105, .375, 1.345, 1.925), (.425, 1.135, 1.345, 1.925), (.105, .375, 1.155, 1.235), (.425, 1.135, 1.155, 1.235)) for t, w in ((tono(.70), 2.0), (tono(1.10), .7))]
        elif key == "nariz":
            F = lambda x, h: (x, -1.455, h); [linea(F(-1.1, h), F(1.1, h), tono(.66), 2.2) or linea(F(-1.1, h - .016), F(1.1, h - .016), tono(1.14), 1.0) for h in (.985, 1.100)]; poli([F(-.10, .775), F(.36, .775), F(.36, .845), F(-.10, .845)], tono(.40)); [linea(F(-.09, .782 + .0125 * k), F(.35, .782 + .0125 * k), tono(.80), .8) for k in range(5)]
            [perno(F(x, .80), .012) for x in (-1.0, 1.0, .55)]
            for _ in range(140): punto(F(rnd.uniform(-1.1, 1.1), .73 + abs(rnd.gauss(0, .05))), rnd.uniform(.003, .008), tono(rnd.choice((.90, 1.06, 1.1))))
        elif key == "techo_c": T = lambda x, d: (x, d, TECHO); raya([T(-.66, -1.14), T(.66, -1.14), T(.66, .02), T(-.66, .02), T(-.66, -1.14)], tono(.6), 2.4)
        elif key == "techo_s": T = lambda x, d: (x, d, 2.165); [punto((-.02, -.52, 2.165), r, tono(k)) for r, k in ((.39, .72), (.355, .95))]
        elif key == "escot": raya([(-.02 + .22 * math.cos(w), -.52 + .22 * math.sin(w), 2.2) for w in (2 * math.pi * k / 24 for k in range(25))], tono(.7), 1.6)
        elif key == "gen_a":
            Y = lambda x, h: (x, 2.22, h); [raya([Y(x0, h0), Y(x1, h0), Y(x1, h1), Y(x0, h1), Y(x0, h0)], tono(.55), 3.0) for x0, x1, h0, h1 in ((.957, .263, 1.953, 2.642), (-.043, -.582, 2.118, 2.632))]
            poli([Y(.165, 2.445), Y(.050, 2.445), Y(.050, 2.612), Y(.165, 2.612)], (206, 214, 218)); poli([Y(.158, 2.500), Y(.057, 2.500), Y(.057, 2.605), Y(.158, 2.605)], (46, 126, 188)); punto(Y(.1075, 2.556), .037, (214, 224, 230)); punto(Y(.1075, 2.552), .021, (46, 126, 188)); [linea(Y(.150, 2.485 - .012 * k), Y(.065, 2.485 - .012 * k), (70, 128, 176), .7) for k in range(3)]
        elif key == "pta1":
            Y = lambda x, h: (x, 2.234, h)
            for x0, x1, h0, h1 in ((.895, .800, 2.500, 2.545), (.660, .560, 2.155, 2.200)): poli([Y(x0, h0), Y(x1, h0), Y(x1, h1), Y(x0, h1)], (196, 52, 48)); [linea(Y(x0 - .008, h0 + .010 + .012 * k), Y(x1 + .008, h0 + .010 + .012 * k), (228, 190, 182), .7) for k in range(3)]
        elif key == "pta3": poli([(1.0, d, h) for d, h in ((1.93, 1.895), (2.01, 1.895), (2.01, 1.945), (1.93, 1.945))], (196, 52, 48))
        elif key == "gen_i": raya([(.985, d, h) for d, h in ((1.803, 1.678), (2.177, 1.678), (2.177, 2.282), (1.803, 2.282), (1.803, 1.678))], tono(.55), 3.0)
        elif key == "gen_d": X = lambda d, h: (-.985, d, h); raya([X(1.450, 2.02), X(2.18, 2.02), X(2.18, 2.63), X(1.450, 2.63), X(1.450, 2.02)], JU, 2.0); linea(X(1.60, 1.60), X(1.60, 1.96), JU, 1.4)
        elif key == "gen_f":
            Y = lambda x, h: (x, 1.41, h); [raya([Y(x0, h0), Y(x1, h0), Y(x1, h1), Y(x0, h1), Y(x0, h0)], JU, 1.8) for x0, x1, h0, h1 in ((.93, .30, 2.16, 2.63), (.22, -.40, 2.16, 2.63), (.93, .30, 1.66, 2.10))]
        elif key == "gen_t": raya([(-.90, 1.48, 2.68), (.90, 1.48, 2.68), (.90, 2.15, 2.68), (-.90, 2.15, 2.68), (-.90, 1.48, 2.68)], tono(.74), 1.6)
        elif key == "radiad":
            X = lambda d, h: (-1.09, d, h); poli([X(.115, 1.325), X(1.235, 1.325), X(1.235, 1.655), X(.115, 1.655)], tono(.90))
            for i in range(56):
                for j in range(17): punto(X(.125 + .020 * i + (.010 if j % 2 else 0), 1.335 + .0195 * j), .0060, tono(.42))
            linea(X(.165, 1.31), X(.165, 1.67), tono(1.10), 1.6)
        elif key[:4] == "tol_": p = lambda d, h: (sx * 1.33, d, h); raya([p(.60, .965), p(1.20, .965), p(1.20, .80), p(1.01, .44), (p(.82, .44)), p(.60, .965)], tono(.74), 1.4); raya([p(.66, .95), p(.86, .47)], tono(.70), 2.2)
        elif key[:5] == "faja_": p = lambda d, h: (sx * 1.365, d, h); [perno(p(-.18 + .245 * k, 1.085), .012) for k in range(7)]; [punto(p(rnd.uniform(-.28, 1.35), 1.0 + abs(rnd.gauss(0, .02))), rnd.uniform(.003, .008), tono(rnd.choice((.88, 1.08)))) for _ in range(80)]
        elif key[:3] == "arm" and kind == "armario":
            X = 1.431 if sx > 0 else -1.5; d0, d1 = (3.300, 3.775) if key[3] == "0" else (4.330, 4.850); p = lambda d, h: (X, d, h); raya([p(d0 + .03, .80), p(d1 - .03, .80), p(d1 - .03, 1.44), p(d0 + .03, 1.44), p(d0 + .03, .80)], JU, 1.6)
            for i in range(3):
                for j in range(4): perno(p(d0 + .10 + (d1 - d0 - .20) * i / 2, .90 + .15 * j), .007)
        elif key[:4] == "man_":
            X = (1.331 if sx > 0 else -1.4); p = lambda d, h: (X, d, h); poli([p(3.80, .80), p(4.30, .80), p(4.30, 1.44), p(3.80, 1.44)], tono(.42))
            for a, b, z0, z1, k in ((3.86, 4.24, 1.16, 1.40, .66), (3.86, 4.02, .86, 1.10, .74), (4.08, 4.25, .86, 1.10, .60)): poli([p(a, z0), p(b, z0), p(b, z1), p(a, z1)], tono(k)); raya([p(a, z0), p(b, z0), p(b, z1), p(a, z1), p(a, z0)], tono(1.0), 1.0)
            for k in range(8): punto(p(3.90 + .042 * k, 1.34), .010, (176, 176, 168) if k % 3 else (190, 60, 48)); punto(p(3.90 + .042 * k, 1.22), .008, (30, 30, 30))
        elif key == "cub":
            T = lambda x, d: (x, d, 1.085); raya([T(DT * 0 + .96 * math.cos(w), DT + .96 * math.sin(w)) for w in (2 * math.pi * k / 40 for k in range(41))], tono(.6), 2.6); [linea(T(-1.40, d), T(1.40, d), tono(.70), 1.6) for d in (5.60, 8.06, 8.48)]; [linea(T(x, 5.60), T(x, 8.06), tono(.70), 1.4) for x in (-1.12, 1.12)]
            for _ in range(500): punto(T(rnd.uniform(-1.4, 1.4), rnd.uniform(5, 8.9)), rnd.uniform(.004, .016), tono(rnd.choice((.90, .94, 1.05, 1.09))))
        elif key[:4] == "pas_":
            X0, X1, d0, d1 = (.985, 1.395, 1.24, 2.91) if sx > 0 else (.985, 1.89, 1.215, 2.805); nx, nd = int((X1 - X0) / .045), int((d1 - d0) / .045)
            for i in range(nx):
                for j in range(nd): punto((sx * (X0 + .03 + .045 * i), d0 + .02 + .045 * j, 1.5), .0135, tono(.38))
        elif key[:5] == "pasb_": X, d0, d1 = (1.43, 1.215, 2.935) if sx > 0 else (1.925, 1.19, 2.83); [punto((sx * X, d0 + .03 + .04 * k, 1.462), .009, tono(.40)) for k in range(int((d1 - d0) / .04))]
        elif key == "vtras":
            Y = lambda x, h: (x, 8.93, h); [linea(Y(x, .78), Y(x, 1.04), tono(.5), 1.8) for x in (.46, -.30, -.73, .73)]; [perno(Y(x, h), .010) for x in (.40, .52, -.24, -.36, -.67, -.79) for h in (.82, 1.0)]
        elif key[:3] == "vig" and "_" in key: d = 7.78 if key[3] == "0" else 8.06; [linea((sx * 1.40, d, h), (sx * 2.38, d, h), tono(k), 1.6) for h, k in ((.985, 1.08), (.752, .72))] if key[3] in "01" else None
        elif key[:4] == "pil_": Y = lambda x, h: (sx * x, 8.64, h); poli([Y(1.00, .40), Y(1.09, .40), Y(1.09, .485), Y(1.00, .485)], (196, 190, 180)); poli([Y(1.22, .40), Y(1.30, .40), Y(1.30, .485), Y(1.22, .485)], (196, 104, 36))
        elif key == "matr":
            Y = lambda x, h: (x, 8.665, h); raya([Y(1.346, .564), Y(1.084, .564), Y(1.084, .751), Y(1.346, .751), Y(1.346, .564)], ROJO, 1.0); rotulo(D, lambda a, b: q(*Y(1.320 - a, .668 + b)), "ET.VE", .062, .205, ROJO, .011, u); rotulo(D, lambda a, b: q(*Y(1.332 - a, .582 + b)), "118658", .062, .232, ROJO, .011, u)
        elif key == "matf": Y = lambda x, h: (x, -1.462, h); raya([Y(-.616, .754), Y(-.164, .754), Y(-.164, .846), Y(-.616, .846), Y(-.616, .754)], ROJO, .7); rotulo(D, lambda a, b: q(*Y(-.600 + a, .770 + b)), "ET.VE 118658", .060, .420, ROJO, .0095, u)
        elif key[:3] == "mes" and key[:4] == "mes_": p = lambda d, h: (sx * .93, d, h); poli([p(6.80, 1.20), p(6.98, 1.20), p(6.98, 1.33), p(6.80, 1.33)], tono(.40)); poli([p(6.82, 1.215), p(6.96, 1.215), p(6.96, 1.315), p(6.82, 1.315)], tono(1.2)); poli([p(7.05, 1.24), p(7.21, 1.24), p(7.21, 1.32), p(7.05, 1.32)], (168, 170, 162)); [perno(p(d, 1.18), .009) for d in (6.15, 6.45, 6.75, 7.05, 7.35, 7.60)]
        elif key[:3] == "act" and kind == "actua":
            for f in c["faces"]:
                W = [m3(p) for p in f["pts"]]; i = key[-1]; e = lambda a, b: mez(mez(W[0], W[3], b), mez(W[1], W[2], b), a)
                raya([e(.5, .03), e(.5, .97)], tono(.70), 1.6)
                if i in "13": poli([e(.12, .10), e(.88, .10), e(.88, .34), e(.12, .34)], (206, 206, 198)); poli([e(.35, .17), e(.65, .17), e(.65, .27), e(.35, .27)], (190, 60, 48))
        elif key[:4] in ("lar_",): p = lambda u_, t: G(sx * .73, u_, t); [perno(p(.2 + .38 * k, .05), .010) for k in range(10)]
        elif kind == "tapa":
            nom, n = key.split("_"); X, t0 = (XM if n[0] == "1" else -XM), T0[int(n[1])]; U_ = CU if nom == "cul" else CB; p = lambda a, z: G(X + a, U_, t0 + z); clara = (112, 112, 100)
            for z in ((.775, .245, .755) if nom == "cul" else (.775, .06)): linea(p(-.36, z), p(.36, z), (40, 40, 38), 1.5); linea(p(-.36, z - .006), p(.36, z - .006), clara, .8)
            for k in range(9): [punto(p(-.36 + .09 * k, z), .0065, clara) for z in ((.735, .225, .035) if nom == "cul" else (.735, .035))]
            [punto(p(z, .10 + .09 * k), .0065, clara) for k in range(8) for z in (-.375, .375)]; e = -1 if nom == "cul" else 1; poli([p(e * a, z) for a, z in ((.300, .800), (.394, .800), (.394, .690), (.318, .680))], (226, 150, 46))
            if nom == "cul": poli([p(a, z) for a, z in ((-.225, .055), (-.375, .055), (-.375, .115), (-.225, .115))], (212, 210, 202)); [linea(p(-.250 - .010 * k, .072), p(-.250 - .010 * k, .100), (30, 30, 30), .7 + .5 * (k % 3 == 0)) for k in range(10)]; [linea(p(.20 - .02 * (k % 2), .52 - .028 * k), p(-.10, .52 - .028 * k), (74, 84, 62), .8) for k in range(5)]
        elif key[:3] == "con" and kind == "cont" and key[3] in "ab":
            n = key[5:]; X, t0 = (XM if n[0] == "1" else -XM), T0[int(n[1])]; z_ = X + (1 if key[3] == "a" else -1) * (SM - RE); p = lambda u_, t: G(z_, u_, t0 + t); fuera = z_ * X > 0 and abs(z_) > XM
            pass
            if fuera:
                poli([p(1.80, .47), p(1.90, .47), p(1.90, .57), p(1.80, .57)], (214, 122, 62)); [poli([p(a, z), p(b, z), p(b, e), p(a, e)], (196, 198, 190)) for a, b, z, e in ((.98, 1.06, .66, .71), (1.33, 1.48, .645, .695), (1.52, 1.60, .665, .695), (1.35, 1.43, .595, .635))]; [linea(p(1.345 + .012 * k, .60), p(1.345 + .012 * k, .63), (60, 60, 56), .7) for k in range(6)]
                w0 = lambda a, b, D_=p: D_(a, b); [linea(p(3.40, .56 - .035 * k), p(3.40 + (.30, .24, .27, .18)[k], .56 - .035 * k), (60, 72, 52), 1.2) for k in range(4)]; raya([p(2.22, .62), p(2.22, .44)], (150, 154, 130), 2.6); poli([p(2.185, .46), p(2.255, .46), p(2.22, .39)], (150, 154, 130)); raya([p(2.93, .40), p(3.08, .40)], (150, 154, 130), 2.6); poli([p(3.07, .435), p(3.07, .365), p(3.13, .40)], (150, 154, 130))
        elif key[:4] in ("bra0", "bra1"): e = 1 if key[3] == "1" else -1; p = lambda x, h: (sx * x, DG1 + e * .125, h); raya([p(.98, 1.065), p(2.54, 1.065)], tono(.70), 1.6); raya([p(1.38, 1.405), p(2.54, 1.255)], tono(1.12), 1.4); linea(p(1.34, 1.05), p(1.34, 1.42), JU, 1.6)
        elif key[:4] in ("car0", "car1"): e = 1 if key[3] == "1" else -1; p = lambda x, h: (sx * x, DG1 + e * .09, h); poli([p(2.44, .625), p(2.52, .625), p(2.52, .665), p(2.44, .665)], (196, 198, 190))
        elif kind == "tirante":
            for f in c["faces"]:
                W = [m3(p) for p in f["pts"]]; e = lambda a, b: mez(mez(W[0], W[3], a), mez(W[1], W[2], a), b)
                [poli([e(k / 9, 0), e((k + .55) / 9, 0), e(min(1, (k + 1.0) / 9), 1), e((k + .45) / 9, 1)], (34, 34, 34)) for k in range(9)]
    ruedas_pinta(D, ch, to_px, density * M); bandera_pinta(D, ch, to_px, lambda u, v: Q(*tela(u, v)))
def ruedas_pinta(D, ch, to_px, u0):
    """Cara de fuera: flanco con aros y polvo, llanta verde con su aro, y el buje con el punto rojo."""
    rnd = random.Random(5)
    for key, c in ch.items():
        if key[:3] != "rue" or c["faces"][0]["kind"] not in ("flanco", "llanta"): continue
        rep = key[3] == "9"; sx = -1 if key.endswith("-1") else 1; d, h = (REP[1], REP[2]) if rep else (EJES[int(key[3])], 0.0); u = u0 * c["k"]; lw = max(2, round(.009 * u)); q = lambda r, w: to_px(c, Q(sx * 1.4, d + r * math.sin(w), h + r * math.cos(w))); o = q(0, 0); aro_ = lambda r, col, w: D.ellipse((o[0] - r * u, o[1] - r * u, o[0] + r * u, o[1] + r * u), outline=col, width=max(1, int(lw * w)))
        for _ in range(380): r, w = rnd.uniform(.33, .56), rnd.uniform(0, 2 * math.pi); k = rnd.choice(((60, 57, 52), (68, 63, 56), (46, 46, 46))); D.line([q(r, w + .02 * i) for i in range(rnd.randint(3, 9))], fill=k, width=max(1, int(lw * rnd.uniform(.5, 1.6))))
        for r, col, w in ((.545, (66, 64, 61), 1.0), (.460, (64, 62, 60), .9), (.350, (62, 60, 58), 1.0), (.322, (26, 26, 26), 1.6), (.306, tono(1.16), 1.6), (.292, tono(.62), 1.2), (.222, tono(1.12), 1.2), (.150, tono(.60), 1.8), (.138, tono(1.10), .9)): aro_(r, col, w)
        for k in range(28):
            if k % 14 < 4: w = 2 * math.pi * k / 28; D.line([q(.500, w), q(.500, w + .12)], fill=(76, 74, 70), width=lw * 2)
        g = .020 * u; D.ellipse((o[0] - g, o[1] - g, o[0] + g, o[1] + g), fill=(170, 52, 44))
