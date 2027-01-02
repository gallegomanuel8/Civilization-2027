"""Carro ligero Renault FT-17 del Ejercito de Tierra, para tools/shipgen.py.

Modelo nuevo, hecho de cero: sustituye la malla de la plantilla y conserva su esqueleto y sus animaciones.
Es el carro de la base de El Goloso, tal como quedo al restaurarlo en 2018: torre redonda de fundicion (Girod), cañon Puteaux de 37 mm y verde azulado.
Todo se da en metros: x (+ = izquierda del carro), d = distancia al frente de la cadena (hacia atras) y h = altura sobre el suelo.

Escala: 50,7 unidades por metro con el Scale 0,09 de la plantilla. Los demas blindados van a 40,56 con esa misma escala: el FT-17 se dibuja un 25 % mas
  grande de lo que le tocaria a su lado, porque a su tamaño real (5 m con la cola) casi no se veria en el mapa.
Medidas: dibujo de cuatro vistas con la misma torre y el mismo cañon, llevado a los 5,00 m de largo con cola y comprobado con cinco fotos del carro de
  El Goloso resueltas a la vez (dos de 2007 y tres de 2018; error medio de unos 2 pixeles): el dibujo y las fotos coinciden con unos 2 cm."""
import math, random
from PIL import Image, ImageDraw
import shipgen as sg
from pizarro import bandera_pinta

M, EJE = 50.7, 1.768                                     # unidades por metro y eje de la torre (d)
Y1, Z0 = -17.42 - EJE * M, 3.0
BODY, TURRET, GUN = "tank_bone_body", "tank_bone_turret", "tank_bone_gun"
def Q(x, d, h): return (x * M, Y1 + d * M, Z0 + h * M)
def m3(p): return (p[0] / M, (p[1] - Y1) / M, (p[2] - Z0) / M)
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
def rom(P0, P1, P2, P3, t):
    """Curva suave (Catmull-Rom) entre P1 y P2."""
    return tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3) for a, b, c, d in zip(P0, P1, P2, P3))
def suave(L, n):
    """Pasa por todos los puntos de L con n tramos entre cada dos."""
    o = []
    for i in range(len(L) - 1):
        a, b, c, d = L[max(0, i - 1)], L[i], L[i + 1], L[min(len(L) - 1, i + 2)]; o += [rom(a, b, c, d, k / n) for k in range(n)]
    return o + [tuple(L[-1])]
def fleje(s, L, e, kind, dentro):
    """Chapa fina curvada, con sus dos caras. dentro: punto del lado concavo."""
    for a, b in zip(L, L[1:]): P = [a, b, sg.add(b, e), sg.add(a, e)]; m = med(P); cuad(s, *P, kind, dentro); cuad(s, *P, kind, sg.add(m, sg.sub(m, dentro)))
def cinta(s, L, e, g, kind, chart=None):
    """Pletina que sigue la linea L: e es el vector de su ancho y g el de su grueso."""
    for a, b in zip(L, L[1:]):
        P = [a, b, sg.add(b, e), sg.add(a, e)]; c = med(P + [sg.add(p, g) for p in P]); R = [sg.add(p, g) for p in P]; cuad(s, *P, kind, c, chart); cuad(s, *R, kind, c, chart); cuad(s, a, b, R[1], R[0], kind, c); cuad(s, P[3], P[2], R[2], R[3], kind, c)
    for a, k in ((L[0], -1), (L[-1], 1)): P = [a, sg.add(a, e), sg.add(sg.add(a, e), g), sg.add(a, g)]; q = L[1] if k < 0 else L[-2]; cara(s, P, kind, sg.add(med(P), sg.sub(q, a)))
def torno(s, sx, C, P, kind, seg, chart=None, fase=0.0):
    """Perfil (x, radio) girado alrededor de un eje horizontal que pasa por C (d, h)."""
    f = lambda x, r, a: (sx * x, C[0] + r * math.sin(a), C[1] + r * math.cos(a))
    for (x0, r0), (x1, r1) in zip(P, P[1:]):
        m = (x1 - x0, r1 - r0); l = math.hypot(*m)
        if l < 1e-6: continue
        nx, nr = m[1] / l, -m[0] / l
        if nx < -1e-6 or (abs(nx) < 1e-6 and nr < 0): nx, nr = -nx, -nr
        for k in range(seg): a, b = fase + 2 * math.pi * k / seg, fase + 2 * math.pi * (k + 1) / seg; w = (a + b) / 2; g = f((x0 + x1) / 2 - nx * .02, (r0 + r1) / 2 - nr * .02, w); cuad(s, f(x0, r0, a), f(x0, r0, b), f(x1, r1, b), f(x1, r1, a), kind, g, chart if chart is None or "%d" not in chart else chart % (k * 4 // seg))
def disco(s, sx, C, x, r, kind, seg, chart=None, dentro=1): cara(s, [(sx * x, C[0] + r * math.sin(2 * math.pi * k / seg), C[1] + r * math.cos(2 * math.pi * k / seg)) for k in range(seg)], kind, (sx * (x - dentro), *C), chart)
def tuerca(s, a, b, r, kind):
    """Cabeza de tornillo: cuatro lados y la cara de fuera."""
    e = [(0, r * math.cos(w), r * math.sin(w)) for w in (.785 + math.pi / 2 * k for k in range(4))]; A, B = [[sg.add(p, q) for q in e] for p in (a, b)]; c = med([a, b]); cara(s, B, kind, a); [cara(s, [A[k], A[(k + 1) % 4], B[(k + 1) % 4], B[k]], kind, c) for k in range(4)]
def normales(verts, tope=.80):
    """En las piezas redondas se promedian las normales de las caras vecinas a menos de unos 37 grados, para que no se vean las facetas."""
    G = {}
    for v in verts:
        if v["pos"] in SUAVES: G.setdefault(v["pos"], []).append(v)
    for L in G.values():
        N = list({tuple(round(c, 4) for c in v["normal"]) for v in L}); R = [sg.norm(tuple(map(sum, zip(*[m for m in N if sg.dot(m, v["normal"]) > tope])))) for v in L]
        for v, n in zip(L, R): v["normal"] = n
S_ = 422.6                                               # pixeles por metro del dibujo
def D(X): return (X - 45) / S_                           # del costado del dibujo a metros
def H(Y): return (1018 - Y) / S_
def R2(*P): return [(D(X), H(Y)) for X, Y in P]

# ----------------------------------------------------------------------------- casco
A_, B_, C_ = (.262, .400, .930), (.170, .227, .570), (.257, .400, .420)      # proa: canto de arriba, el mas avanzado y el de abajo
VP0, VP1 = (.264, 1.115, 1.205), (.264, 1.212, 1.507)    # frente de la caja de la torre, abajo y arriba
ES0, ES1 = (.510, 1.365, 1.205), (.510, 1.448, 1.507)    # donde las chapas de esquina tocan el costado
L1, L2 = (.433, 1.115, 1.205), (.510, 1.450, 1.205)
E_, F_, F0 = (.510, 3.260, 1.507), (.510, 3.568, 1.365), (.510, 3.568, .410)
I_, G_, H_ = (.283, 3.940, .405), (.170, 4.130, 1.214), (.170, 4.130, .532)
HC = 1.648                                               # altura del caballete del techo del motor
def casco(s):
    c = (0, 2, 1.0); esp = lambda p, sx: (sx * p[0], p[1], p[2]); N = lambda p, **k: tuple(k.get(a, v) for a, v in zip("xdh", p))
    cara(s, [esp(A_, 1), esp(A_, -1), esp(B_, -1), esp(B_, 1)], "casco", (0, 1, .7), "proa"); cara(s, [esp(B_, 1), esp(B_, -1), esp(C_, -1), esp(C_, 1)], "casco", (0, 1, .7), "proab")
    cara(s, [esp(A_, 1), esp(A_, -1), esp(L1, -1), esp(L1, 1)], "casco", (0, 1, .7), "glacis")
    cara(s, [esp(VP0, 1), esp(VP0, -1), esp(VP1, -1), esp(VP1, 1)], "casco", c, "visor")
    cara(s, [esp(VP1, 1), esp(ES1, 1), (.51, 2.322, 1.507), (-.51, 2.322, 1.507), esp(ES1, -1), esp(VP1, -1)], "casco", c, "techo0")
    cara(s, [(-.51, 2.322, 1.507), (.51, 2.322, 1.507), (.18, 2.400, HC), (-.18, 2.400, HC)], "casco", (0, 3, 1.0), "techo1"); cara(s, [(-.18, 2.400, HC), (.18, 2.400, HC), (.18, 3.260, HC), (-.18, 3.260, HC)], "casco", c, "techo1")
    cara(s, [esp(G_, 1), esp(G_, -1), esp(H_, -1), esp(H_, 1)], "casco", c, "popa"); cara(s, [esp(G_, 1), esp(G_, -1), (0, 4.130, 1.275)], "casco", c, "popa"); cara(s, [esp(H_, 1), esp(H_, -1), esp(I_, -1), esp(I_, 1)], "bajo", c)
    cara(s, [esp(C_, 1), esp(C_, -1), (-.433, 1.115, .41), (.433, 1.115, .41)], "bajo", c); cara(s, [(.433, 1.115, .41), (-.433, 1.115, .41), (-.51, 1.45, .41), (.51, 1.45, .41)], "bajo", c); cara(s, [(.51, 1.45, .41), (-.51, 1.45, .41), esp(F0, -1), esp(F0, 1)], "bajo", c); cara(s, [esp(F0, 1), esp(F0, -1), esp(I_, -1), esp(I_, 1)], "bajo", c)
    for sx in (1, -1):
        p = lambda *q, sx=sx: (sx * q[0], q[1], q[2]); k = "_%d" % sx
        cara(s, [esp(A_, sx), esp(B_, sx), esp(C_, sx)], "casco", c, "chaf" + k)
        cara(s, [esp(C_, sx), p(.433, 1.115, .41), esp(L1, sx), esp(A_, sx)], "casco", c, "mor" + k); cara(s, [p(.433, 1.115, .41), p(.51, 1.45, .41), esp(L2, sx), esp(L1, sx)], "casco", c, "mor" + k)
        cara(s, [esp(VP0, sx), esp(L1, sx), esp(L2, sx), esp(ES0, sx)], "casco", (0, 2, .9), "rep" + k); cuad(s, esp(VP0, sx), esp(ES0, sx), esp(ES1, sx), esp(VP1, sx), "casco", c, "esq" + k)
        cara(s, [esp(ES0, sx), p(.51, 3.568, 1.205), esp(F_, sx), esp(E_, sx), esp(ES1, sx)], "casco", c, "lat" + k); cara(s, [p(.51, 1.45, .41), p(.51, 3.568, .41), p(.51, 3.568, 1.205), esp(L2, sx)], "casco", c, "lat" + k)
        cara(s, [esp(F0, sx), esp(I_, sx), esp(H_, sx), esp(G_, sx), esp(F_, sx)], "casco", c, "ang" + k)
        cara(s, [p(.51, 2.322, 1.507), esp(E_, sx), p(.18, 3.260, HC), p(.18, 2.400, HC)], "casco", c, "tej" + k)
        P2, P3, P4 = p(.262, 3.980, 1.254), p(.185, 3.980, 1.340), p(.185, 3.200, 1.640); cuad(s, esp(E_, sx), esp(F_, sx), P2, P3, "casco", c, "pue" + k); cara(s, [esp(E_, sx), P3, P4], "casco", c, "pue" + k)
        cuad(s, P2, esp(G_, sx), (0, 4.130, 1.275), (0, 3.980, 1.300), "casco", c, "pos" + k); cara(s, [P2, P3, (0, 3.980, 1.340), (0, 3.980, 1.300)], "casco", c)
    detalles(s); capota(s); cajas(s); escape(s); cola(s)
def detalles(s):
    """Chapa atornillada de la proa, trampilla del conductor, bisagras, asas, ganchos y argollas."""
    n = sg.norm((0, -.360, .173)); g = lambda x, t, e=0.0: tuple(a + (b - a) * t + n_ * e for a, b, n_ in zip((x * (.262 + (.170 - .262) * t) / .262, .400, .930), (x * .170 / .262 if 0 else x * (.262 + (.170 - .262) * t) / .262, .227, .570), (0, -.90, .43)))
    prisma(s, [g(-.250, .015, .016), g(.250, .015, .016), g(.250, .985, .016), g(-.250, .985, .016)], (0, .016, -.007), "casco", chart="chapa")
    u = (0, .097 / .317, .302 / .317); v = lambda x, t, e: (x, 1.115 + .097 * t - .952 * e, 1.205 + .302 * t + .306 * e)        # trampilla: plano del frente, t de abajo arriba
    prisma(s, [v(-.228, .04, .030), v(.228, .04, .030), v(.228, .90, .030), v(-.228, .90, .030)], (0, .028, -.009), "casco", chart="tramp")
    tubo(s, v(-.225, .925, .030), v(.225, .925, .030), .013, "casco2", 7); [tubos(s, [v(x, .97, .012), v(x, .95, .048), v(x, .78, .044)], .011, "casco2", 5) for x in (-.180, 0, .180)]
    G = lambda x, d, e=0.0: (x, d - .355 * e, .930 + (d - .400) * .3846 + .935 * e)                     # sobre el glacis
    for sx in (1, -1):
        p = lambda *q, sx=sx: (sx * q[0], *q[1:])
        for d in (.560, 1.000): x = .262 + (d - .4) * .239; prisma(s, [p(*G(x - .052, d - .030, .014)), p(*G(x + .004, d - .030, .014)), p(*G(x + .015, d + .030, .014)), p(*G(x - .040, d + .030, .014))], (0, .004, -.014), "casco2")
        asa(s, p(*G(.060, .930)), p(*G(.150, .930)), (0, -.012, .034), .009, "casco2")
        # gancho de la proa: grillete colgado de la oreja
        o = p(.330, .520, .655); caja(s, sx * .285, sx * .345, .490, .550, .625, .690, "casco2"); tubo(s, p(.345, .520, .700), p(.345, .520, .610), .022, "casco2", 7); tubos(s, suave([p(.345, .505, .695), p(.385, .492, .690), p(.410, .486, .655), p(.385, .492, .615), p(.345, .505, .608)], 2), .015, "casco2", 6)
        # grillete de popa
        e = lambda a, b, h, sx=sx: (sx * (.505 - .5965 * a + .512 * 0 + .859 * b), 3.568 + a * .859 * .999 + .512 * b, h)
        q = lambda t, b, h, sx=sx: (sx * (.505 - .335 * t + .859 * b), 3.568 + .562 * t + .512 * b, h)
        caja(s, 0, 1, 0, 1, 0, 1, "casco2", f=lambda a, b, c_: q(.37 + .07 * a, -.01 + .045 * b, .480 + .110 * c_)); tubos(s, suave([q(.40, .02, .575), q(.40, .070, .570), q(.44, .110, .535), q(.40, .070, .500), q(.40, .02, .495)], 2), .015, "casco2", 6)
        # brazos que unen el casco con el bastidor de las cadenas
        for d, x0, r in ((.470, .270, .030), (3.386, .440, .062)): tubo(s, p(x0, d, .505), p(.64, d, .505), r, "casco2", 9)
        extr(s, [(.425, .455), (.530, .455), (.530, .520), (.425, .500)], sx * .290, sx * .620, "casco2"); extr(s, [(1.55, .44), (1.66, .44), (1.66, .53), (1.55, .53)], sx * .500, sx * .640, "casco2"); extr(s, [(2.55, .44), (2.66, .44), (2.66, .53), (2.55, .53)], sx * .500, sx * .640, "casco2")
        # bisagras de las puertas del motor
        for x, h in ((.430, 1.544), (.245, 1.622)): caja(s, sx * (x - .035), sx * (x + .035), 3.215, 3.300, h - .012, h + .016, "casco2")
    tubo(s, (.0, .470, .965), (.0, .470, .985), .030, "casco2", 10); caja(s, -.020, .020, 1.000, 1.060, 1.150, 1.195, "casco2")
def capota(s):
    """Lomo del motor: cajon de delante y tapa inclinada, con la rendija de salida del aire a los lados."""
    F0_, F1_, R1_ = 2.940, 3.190, 3.985; X, x0 = .176, .064; TL, TC, RL, RC = 1.702, 1.750, 1.392, 1.436
    A = [(-X, TL), (-x0, TC), (x0, TC), (X, TL)]; B = [(-X, RL), (-x0, RC), (x0, RC), (X, RL)]; c = (0, 3.3, 1.5)
    for (a, h), (b, k) in zip(A, A[1:]): cara(s, [(a, F0_, h), (b, F0_, k), (b, F1_, k), (a, F1_, h)], "casco", c, "cap0")
    for i in range(3): cara(s, [(A[i][0], F1_, A[i][1]), (A[i + 1][0], F1_, A[i + 1][1]), (B[i + 1][0], R1_, B[i + 1][1]), (B[i][0], R1_, B[i][1])], "casco", c, "cap1")
    cara(s, [(x, F0_, h) for x, h in A] + [(X, F0_, HC - .01), (-X, F0_, HC - .01)], "casco", c, "capf"); cara(s, [(x, R1_, h) for x, h in B] + [(X, R1_, RL - .055), (-X, R1_, RL - .055)], "casco", c)
    for sx in (1, -1):
        p = lambda *q, sx=sx: (sx * q[0], *q[1:]); cara(s, [p(X, F0_, TL), p(X, F1_, TL), p(X, F1_, HC - .02), p(X, F0_, HC - .02)], "casco", c, "capl_%d" % sx)
        cara(s, [p(X, F1_, TL), p(X, R1_, RL), p(X, R1_, 1.366), p(X, F1_, 1.674)], "casco", c); cara(s, [p(X - .012, F1_, 1.690), p(X - .012, R1_, 1.380), p(X - .012, R1_, 1.310), p(X - .012, F1_, 1.600)], "hueco", c); cara(s, [p(X - .016, F1_, 1.625), p(X - .016, R1_ - .015, 1.326), p(X + .016, R1_ - .015, 1.326), p(X + .016, F1_, 1.625)], "hueco", (0, 3.5, 1.0))
    caja(s, -.060, .060, 3.170, 3.225, 1.752, 1.772, "casco2"); tubos(s, [(-.045, 3.00, 1.752), (-.040, 2.985, 1.790), (.040, 2.985, 1.790), (.045, 3.00, 1.752)], .010, "casco2", 5); tubo(s, (.0, 2.62, HC), (.0, 2.62, HC + .012), .062, "casco2", 14)
    caja(s, -.028, .028, 3.955, 4.000, 1.425, 1.462, "casco2"); tubo(s, (0, 3.985, 1.455), (.012, 4.005, 1.510), .010, "casco2", 5)
def cajas(s):
    """Las dos cajas de madera del costado izquierdo con sus correas de cuero, y los soportes de herramientas del derecho."""
    caja(s, .520, .640, 2.440, 3.170, 1.425, 1.525, "madera", charts={"l1": "maa", 2: "mat"}); [caja(s, .515, .646, a, b, 1.419, 1.531, "hierro") for a, b in ((2.436, 2.482), (3.128, 3.174))]
    caja(s, .515, .700, 2.480, 3.120, 1.215, 1.408, "madera2", charts={"l1": "mab", 2: "mat2"})
    for d in (2.700, 2.985): X = .712; cinta(s, [(.50, d, 1.535), (.650, d, 1.535), (.652, d, 1.425), (X, d, 1.415), (X, d, 1.150)], (0, .032, 0), (.006, 0, .006), "cuero")
    caja(s, .510, .535, 2.40, 3.20, 1.185, 1.212, "casco2"); tubo(s, (.58, 2.55, 1.545), (.58, 3.02, 1.545), .016, "madera3", 7); tubo(s, (.58, 2.49, 1.550), (.58, 2.56, 1.550), .030, "hierro", 8)
    for d, h in ((1.500, 1.385), (2.290, 1.400)): caja(s, -.535, -.508, d, d + .018, h - .17, h + .03, "casco2"); caja(s, -.590, -.520, d - .065, d + .010, h - .016, h + .004, "casco2"); caja(s, -.606, -.588, d - .080, d - .050, h - .085, h + .015, "cuero")
def escape(s):
    """Silencioso negro del costado derecho, con su chapa y el tubo de salida."""
    x, h, r = -.620, 1.285, .078; d0, d1 = 2.820, 3.590; tubo(s, (x, d0, h), (x, d1, h), r, "escape", 18, tapas=True, chart="esc"); tubo(s, (x, 3.25, h), (x, d1 - .005, h), r + .010, "escape", 18, chart="esc2"); tubo(s, (x, d1, h), (x, d1 + .012, h), r * .6, "escape", 14)
    cara(s, [(-.522, 2.800, 1.10), (-.522, 3.560, 1.10), (-.522, 3.560, 1.365), (-.522, 2.800, 1.365)], "casco", (0, 3, 1.2), "chapae"); [caja(s, -.560, -.515, a, a + .035, h - .11, h + .10, "casco2") for a in (2.96, 3.40)]
    tubos(s, suave([(x + .03, d1, h - .03), (x + .05, d1 + .06, h - .06), (x + .07, d1 + .07, h - .13), (-.515, d1 + .02, h - .17)], 2), .020, "escape", 7); tubos(s, suave([(-.530, 3.56, 1.245), (-.515, 3.66, 1.215), (-.470, 3.74, 1.140), (-.420, 3.79, 1.040), (-.395, 3.81, .965)], 2), .017, "casco2", 7)
def cola(s):
    """Cola para pasar trincheras: dos celosias y la chapa curvada que apoya en el suelo."""
    LISTON = lambda L, x, k="casco": [prisma(s, [(x, *p) for p in L], (.016 if x < 0 else -.016, 0, 0), k, fondo="casco", chart="cel_%d" % (1 if x > 0 else -1))]
    for sx in (1, -1):
        x = sx * .178
        for L in ((1795, 503), (2117, 583), (2112, 603), (1795, 524)), ((1795, 524), (1918, 554), (1880, 625), (1800, 545)), ((1868, 612), (1895, 606), (1985, 690), (1955, 710)), ((2062, 590), (2112, 603), (2110, 620), (2054, 660)), ((1778, 808), (2054, 636), (2070, 658), (1790, 834)), ((2054, 636), (2112, 603), (2110, 622), (2070, 658)): LISTON(R2(*L), x)
    L = [(D(a), H(b)) for a, b in ((1778, 834), (1900, 762), (1995, 702), (2070, 657), (2108, 622), (2134, 572), (2146, 540), (2154, 513))]; C0 = (0, 4.6, 1.4)
    for (a, h), (b, k) in zip(L, L[1:]):
        P = [(-.192, a, h), (.192, a, h), (.192, b, k), (-.192, b, k)]; cuad(s, *P, "casco", C0, "patin"); cuad(s, *[(x, d - .010, h_ + .012) for x, d, h_ in P], "casco", (0, 5.4, .2), "patini")
        for sx in (1, -1): cara(s, [(sx * .192, a, h), (sx * .192, b, k), (sx * .192, b - .010, k + .012), (sx * .192, a - .010, h + .012)], "casco2", C0)
    a, h = L[-1]; [extr(s, [(D(2054), H(636) + .02), (D(2112), H(603)), (D(2136), H(520)), (D(2142), H(500)), (D(2156), H(508)), (D(2147), H(540)), (D(2110), H(620))][::1][1:6] , sx * .178, sx * .194, "casco") for sx in (1, -1)]; cara(s, [(-.192, a, h), (.192, a, h), (.192, a - .010, h + .012), (-.192, a - .010, h + .012)], "casco2", C0)
    for (x0, a, h), (x1, b, k) in (((-.17, 4.44, 1.155), (.17, 4.44, 1.155)), ((-.17, 4.46, 1.150), (.17, 4.90, 1.030)), ((.17, 4.46, 1.150), (-.17, 4.90, 1.030)), ((-.17, 4.155, 1.190), (.17, 4.155, 1.190))): tubo(s, (x0, a, h), (x1, b, k), .012, "casco2", 5)
    [caja(s, sx * .150, sx * .200, 4.095, 4.150, h - .03, h + .03, "casco2") for sx in (1, -1) for h in (1.190, .470)]; tubo(s, (0, 4.130, .790), (0, 4.190, .790), .026, "casco2", 8); tubo(s, (0, 4.190, .790), (0, 4.255, .790), .011, "acero", 6)
    C = suave([(-.185, 4.150, 1.17), (-.200, 4.165, .95), (-.200, 4.160, .70), (-.190, 4.150, .48)], 3); tubos(s, C, .006, "acero", 4)

# ----------------------------------------------------------------------------- rodaje
CAD = [(123, 603), (176, 567), (230, 556), (276, 547), (341, 538), (387, 533), (452, 535), (502, 537), (567, 544), (613, 549), (679, 560), (725, 566), (786, 572), (834, 577), (897, 587), (945, 591), (1005, 602), (1054, 610), (1110, 616), (1162, 622), (1224, 629), (1270, 636),
       (1330, 646), (1377, 651), (1441, 663), (1488, 669), (1522, 674), (1543, 696), (1579, 728), (1601, 750), (1603, 782), (1603, 831), (1598, 868), (1573, 889), (1538, 920), (1515, 938), (1485, 950), (1441, 964), (1412, 974), (1379, 982), (1332, 990), (1302, 994), (1222, 994), (851, 994), (422, 991),
       (386, 984), (335, 972), (308, 965), (276, 953), (225, 934), (197, 922), (171, 901), (130, 869), (106, 850), (99, 817), (86, 772), (78, 740), (89, 712), (100, 666), (109, 633)]
MOT, TEN = (D(1476), H(805)), (D(277), H(743)); X0, X1 = .537, .885; NZ = 32
def lazo():
    """Linea de bulones de la cadena, repartida en 32 zapatas iguales (d, h)."""
    P = R2(*CAD); P.append(P[0]); S = [0.0]
    for a, b in zip(P, P[1:]): S.append(S[-1] + math.dist(a, b))
    o = []; j = 0
    for k in range(NZ):
        t = S[-1] * (k + .35) / NZ
        while S[j + 1] < t: j += 1
        u = (t - S[j]) / (S[j + 1] - S[j]); o.append(tuple(a + (b - a) * u for a, b in zip(P[j], P[j + 1])))
    return o
def cadena(s, sx):
    """Zapata: chapa con el labio de atras montado sobre la siguiente y, por dentro, los dos carriles con sus agujeros."""
    N = lazo(); p = lambda x, q: (sx * x, *q)
    for i in range(NZ):
        a, b = N[i], N[(i + 1) % NZ]; L = math.dist(a, b); t = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); n = (-t[1], t[0]); f = lambda u, v, a=a, t=t, n=n: (a[0] + t[0] * u + n[0] * v, a[1] + t[1] * u + n[1] * v); c = p((X0 + X1) / 2, f(L / 2, .0)); m_ = p((X0 + X1) / 2, f(L / 2, .036))
        k = "zap_%d" % (i % 4); A = [f(-.020, .028), f(L * .97, .030), f(L * .97, .043), f(-.020, .041)]
        cara(s, [p(X0, A[3]), p(X1, A[3]), p(X1, A[2]), p(X0, A[2])], "zapata", m_, k); cara(s, [p(X0, A[0]), p(X1, A[0]), p(X1, A[1]), p(X0, A[1])], "bajo", m_); cara(s, [p(X0, A[0]), p(X1, A[0]), p(X1, A[3]), p(X0, A[3])], "zapata_c", m_); [cara(s, [p(x, q) for q in A], "zapata_c", m_) for x in (X0, X1)]
        B = [f(L * .86, .040), f(L * 1.01, .062), f(L * 1.07, .070), f(L * 1.045, .049), f(L * .92, .028)]; m2 = p((X0 + X1) / 2, f(L * .98, .045))
        cara(s, [p(X0, B[0]), p(X1, B[0]), p(X1, B[1]), p(X0, B[1])], "zapata", p(.7, f(L * .98, .02)), "lab_%d" % (i % 4)); cara(s, [p(X0, B[1]), p(X1, B[1]), p(X1, B[2]), p(X0, B[2])], "filo", p(.7, f(L * 1.1, .02))); cara(s, [p(X0, B[2]), p(X1, B[2]), p(X1, B[3]), p(X0, B[3])], "filo", p(.7, f(L * .9, .06))); cara(s, [p(X0, B[3]), p(X1, B[3]), p(X1, B[4]), p(X0, B[4])], "zapata_c", p(.7, f(L * .95, .08)))
        for x in (X0, X1): cara(s, [p(x, B[0]), p(x, B[1]), p(x, B[3]), p(x, B[4])], "zapata_c", m2); cara(s, [p(x, B[1]), p(x, B[2]), p(x, B[3])], "filo", m2)
        for x0, x1, ch in ((.820, .862, "cos_%d" % sx), (.562, .600, None)):
            r = [f(-.012, -.034), f(L - .004, -.034), f(L - .004, .032), f(-.012, .032)]; m = p((x0 + x1) / 2, f(L / 2, 0)); cara(s, [p(x1, q) for q in r], "carril", m, ch); cara(s, [p(x0, q) for q in r], "zapata_c", m); cara(s, [p(x0, r[0]), p(x1, r[0]), p(x1, r[1]), p(x0, r[1])], "zapata_c", m)
def tensora(s, sx):
    """Rueda delantera de disco, con su eje, el puente y la horquilla que la empuja."""
    C = TEN; ch = "ten_%d" % sx; torno(s, sx, C, [(.640, .402), (.640, .442), (.660, .442), (.664, .405), (.772, .405), (.776, .398), (.792, .375), (.806, .110), (.826, .075)], "rueda", 32, ch); disco(s, sx, C, .826, .075, "rueda", 16, ch); disco(s, sx, C, .640, .442, "bajo", 24, None, -1)
    p = lambda *q: (sx * q[0], *q[1:]); tubo(s, p(.82, *C), p(.872, *C), .052, "casco2", 12); tubo(s, p(.872, *C), p(.905, *C), .032, "casco2", 8)
    caja(s, sx * .800, sx * .892, C[0] - .060, C[0] + .060, .560, .600, "casco2"); caja(s, sx * .855, sx * .892, C[0] + .045, C[0] + .078, .600, .735, "casco2")
    Y = [(.600, .655, .645), (.600, .698, .688), (1.040, .715, .690), (1.040, .660, .632)]; extr(s, [(.600, .688), (.600, .704), (1.045, .722), (1.045, .698)], sx * .835, sx * .880, "casco2"); extr(s, [(.600, .640), (.600, .656), (1.045, .654), (1.045, .630)], sx * .835, sx * .880, "casco2"); extr(s, [(.600, .640), (.600, .700), (1.045, .720), (1.045, .632)], sx * .825, sx * .838, "casco2"); caja(s, sx * .830, sx * .884, 1.030, 1.055, .625, .730, "casco2")
    tubo(s, p(.852, 1.05, .677), p(.852, 1.18, .677), .024, "acero", 9); tubo(s, p(.852, 1.18, .677), p(.852, 1.470, .677), .028, "casco2", 10)
def muelle(s, sx):
    """Muelle vertical, su tapa con el rodillo y el soporte de dos pletinas."""
    p = lambda *q: (sx * q[0], *q[1:]); d = 1.067; n = 13; Z = [.782 + .190 * k / (n * 2) for k in range(2 * n + 1)]
    for k in range(7): tubo(s, p(.800, d, .786 + .0275 * k), p(.800, d, .803 + .0275 * k), .056, "muelle", 10, None, False); k < 6 and tubo(s, p(.800, d, .803 + .0275 * k), p(.800, d, .8135 + .0275 * k), .040, "hondo", 8, None, False)
    caja(s, sx * .735, sx * .865, .998, 1.205, .738, .780, "casco2"); caja(s, sx * .735, sx * .860, 1.000, 1.140, .972, 1.000, "casco2"); extr(s, [(1.000, .998), (1.140, .998), (1.170, 1.060), (1.130, 1.095), (.955, 1.110), (.930, 1.075)], sx * .742, sx * .852, "casco2")
    q = (.954, 1.060); tubo(s, p(.690, *q), p(.845, *q), .076, "casco2", 16); tubo(s, p(.845, *q), p(.872, *q), .046, "casco2", 12); tubo(s, p(.872, *q), p(.888, *q), .024, "casco2", 7); tubo(s, p(.84, 1.125, 1.045), p(.872, 1.125, 1.045), .024, "casco2", 7)
    for a, sg_ in ((1.214, 1), (1.330, -1)):                     # pletinas curvadas hacia dentro
        W = [(.872, .562), (.850, .640), (.800, .740), (.795, .840), (.845, .915), (.862, .995)]
        for (x0, h0), (x1, h1) in zip(W, W[1:]):
            P = [p(.700, a, h0), p(x0, a, h0), p(x1, a, h1), p(.700, a, h1)]
            for e in (-.007, .007): cara(s, [(x, d_ + e, h) for x, d_, h in P], "casco2", p(.78, a, (h0 + h1) / 2))
            cara(s, [p(x0, a - .007, h0), p(x0, a + .007, h0), p(x1, a + .007, h1), p(x1, a - .007, h1)], "casco2", p(.5, a, (h0 + h1) / 2))
    caja(s, sx * .700, sx * .745, 1.214, 1.330, .562, .995, "bajo2"); caja(s, sx * .740, sx * .860, 1.214, 1.330, .985, .998, "casco2"); caja(s, sx * .740, sx * .852, 1.214, 1.330, .900, .915, "casco2"); caja(s, sx * .690, sx * .880, 1.165, 1.380, .560, .572, "casco2")
    [tubo(s, p(.845, a, .572), p(.845, a, .590), .014, "casco2", 6) for a in (1.180, 1.265, 1.365, 1.10)]
def bastidor(s, sx):
    """Larguero con su refuerzo, los carretones de abajo, la viga de los rodillos de arriba y el soporte de atras."""
    p = lambda *q: (sx * q[0], *q[1:]); X = .855; ch = "cos_%d" % sx
    T = [(178, 781), (1290, 781), (1345, 800), (1370, 808), (1400, 797), (1440, 767), (1456, 757), (1476, 752), (1500, 759), (1516, 774), (1526, 796)]; B = [(178, 835), (393, 937), (1330, 937), (1380, 932), (1430, 918), (1455, 897), (1488, 864), (1513, 838), (1526, 812)]
    XS = sorted({a for a, _ in T + B}); g = lambda L, a: interp(L, a); c = p(.74, 2, .4)
    for a, b in zip(XS, XS[1:]):
        q = [(D(a), H(g(T, a))), (D(b), H(g(T, b))), (D(b), H(g(B, b))), (D(a), H(g(B, a)))]; cara(s, [p(X, *v) for v in q], "larguero", c, ch); cara(s, [p(.640, *v) for v in q], "bajo2", c)
        cara(s, [p(.640, *q[0]), p(X + .012, *q[0]), p(X + .012, *q[1]), p(.640, *q[1])], "larguero", p(.74, (q[0][0] + q[1][0]) / 2, .1), "sob_%d" % sx if a < 1290 else None); cara(s, [p(.640, *q[3]), p(X, *q[3]), p(X, *q[2]), p(.640, *q[2])], "bajo", p(.74, (q[0][0] + q[1][0]) / 2, 1.0))
    cara(s, [p(.640, D(1526), H(796)), p(X, D(1526), H(796)), p(X, D(1526), H(812)), p(.640, D(1526), H(812))], "larguero", c); cara(s, [p(.640, D(178), H(781)), p(X, D(178), H(781)), p(X, D(178), H(835)), p(.640, D(178), H(835))], "larguero", c)
    fin = 1.420
    extr(s, [(D(178), H(813)), (D(178), H(779)), (fin, H(779)), (fin, H(813))], sx * X, sx * .902, "larguero", charts={"l1" if sx > 0 else "l0": "ref_%d" % sx})                                       # viga en U
    for L in (((178, 835), (178, 812), (202, 812), (395, 906), (393, 939)), ((393, 939), (395, 906), (560, 906), (560, 939))): extr(s, R2(*L), sx * X, sx * .898, "larguero", charts={"l1" if sx > 0 else "l0": "ref_%d" % sx})
    extr(s, R2((560, 939), (560, 909), (1232, 909), (1232, 939)), sx * X, sx * .866, "larguero", charts={"l1" if sx > 0 else "l0": "ref_%d" % sx}); extr(s, R2((640, 806), (640, 783), (1216, 783), (1216, 806)), sx * X, sx * .866, "larguero", charts={"l1" if sx > 0 else "l0": "ref_%d" % sx})
    if sx > 0: n = 20; E = [(1.392 + .125 * math.cos(2 * math.pi * k / n), .375 + .083 * math.sin(2 * math.pi * k / n)) for k in range(n)]; prisma(s, [(X + .010, *q) for q in E], (-.010, 0, 0), "larguero", chart="placa"); tubo(s, (X, 1.600, .375), (X + .022, 1.600, .375), .016, "casco2", 6)
    # carretones: chapa y ruedas
    for a, b, R in ((388, 690, (425, 538, 655)), (722, 898, (762, 862)), (942, 1116, (982, 1078)), (1156, 1332, (1195, 1292))):
        q = R2((a, 930), (b, 930), (b - 14, 962), (b - 30, 974), (a + 30, 974), (a + 14, 962)); extr(s, q, sx * .780, sx * .822, "carreton", charts={"l1" if sx > 0 else "l0": ch}); [tubo(s, p(.660, D(r), H(938)), p(.806, D(r), H(938)), .094, "carreton", 14) for r in R]
    extr(s, R2((400, 930), (1330, 930), (1330, 972), (400, 972)), sx * .700, sx * .720, "hondo")
    # viga de los rodillos
    V = R2((540, 577), (1312, 668), (1306, 690), (540, 604)); extr(s, V, sx * .806, sx * .832, "larguero", charts={"l1" if sx > 0 else "l0": "vig_%d" % sx}); n = len(ROD)
    for x, y in ROD: tubo(s, p(.680, D(x), H(y) - .036), p(.800, D(x), H(y) - .036), .062, "rueda", 14); tubo(s, p(.832, D(x), H(y)), p(.856, D(x), H(y)), .019, "casco2", 6)
    q = (D(1337), H(684)); tubo(s, p(.690, *q), p(.850, *q), .058, "casco2", 14); tubo(s, p(.850, *q), p(.874, *q), .030, "casco2", 8); extr(s, R2((1286, 781), (1316, 690), (1356, 690), (1358, 805)), sx * .775, sx * .800, "casco2"); [extr(s, R2((a, 690), (b, 690), (b + 2, 805), (a + 2, 796)), sx * .80, sx * .850, "casco2") for a, b in ((1318, 1326), (1348, 1356))]
    caja(s, sx * .700, sx * .840, 2.000, 2.200, .560, .595, "casco2"); tubo(s, p(.845, 2.03, .600), p(.845, 2.17, .600), .018, "casco2", 6); [tubo(s, p(.80, d, .560), p(.80, d, .585), .034, "casco2", 10) for d in (1.48, 2.70)]
ROD = ((650, 592), (817, 612), (995, 633), (1164, 653), (1290, 668))
def motriz(s, sx):
    """Corona dentada, con los huecos pintados, y el cubo que sale por el ojo del larguero."""
    d, h = MOT; Z = 12; ch = "mot_%d" % sx; f = lambda x, r, w: (sx * x, d + r * math.sin(w), h + r * math.cos(w))
    for x, fuera in ((.768, 1), (.700, 0)):
        for k in range(Z):
            w = 2 * math.pi * k / Z; A = [w + 2 * math.pi / Z * u for u in (-.5, -.30, -.16, .16, .30, .5)]; R = (.238, .246, .294, .294, .246, .238)
            for i in range(5):
                cara(s, [f(x, .03, A[i]), f(x, .03, A[i + 1]), f(x, R[i + 1], A[i + 1]), f(x, R[i], A[i])], "motriz" if fuera else "bajo2", f(.734, .15, w), ch if fuera else None)
                fuera and cara(s, [f(.700, R[i], A[i]), f(.768, R[i], A[i]), f(.768, R[i + 1], A[i + 1]), f(.700, R[i + 1], A[i + 1])], "motriz", f(.734, .12, w))
    torno(s, sx, MOT, [(.850, .118), (.874, .112), (.876, .080), (.886, .076), (.888, .052), (.906, .048)], "casco2", 18); disco(s, sx, MOT, .906, .048, "casco2", 12); disco(s, sx, MOT, .874, .112, "casco2", 18)
def rodaje(s, sx): cadena(s, sx); tensora(s, sx); muelle(s, sx); bastidor(s, sx); motriz(s, sx)

# ----------------------------------------------------------------------------- torre
NT = 40
def tp(r, w, h): return (r * math.sin(w), EJE - r * math.cos(w), h)          # w = 0 hacia el frente, + hacia la izquierda
def perfil(w):
    """Radio y altura de cada anillo de la fundicion: por delante la torre baja en rampa."""
    g = max(0.0, math.cos(w)) ** 1.6
    return [(.534, 1.507), (.534, 1.528), (.522, 1.537), (.431 - .030 * g, 1.930), (.421 - .030 * g, 1.968 - .012 * g), (.398 - .020 * g, 2.008 - .036 * g), (.350, 2.036 - .050 * g), (.230, 2.044 - .032 * g), (.0, 2.046)]
MP = lambda x, t, e=0.0: (x, 1.245 + .127 * t - .951 * e, 1.565 + .390 * t + .310 * e)                    # plano del marco del cañon: t de abajo arriba
def torre(s):
    HUESO[0] = TURRET; W = [2 * math.pi * k / NT for k in range(NT + 1)]; c = (0, EJE, 1.6)
    for a, b in zip(W, W[1:]):
        P, R = perfil(a), perfil(b); m = (a + b) / 2; z = "tor_%d" % (int((m + math.pi / 4) / (math.pi / 2)) % 4)
        for i in range(len(P) - 1):
            if i in (2, 3) and min(m, 2 * math.pi - m) < .45: continue      # detras del marco del cañon
            ci = tp(.2, m, P[i][1] - .05) if i < 5 else (0, EJE, 1.5); q = [tp(P[i][0], a, P[i][1]), tp(R[i][0], b, R[i][1]), tp(R[i + 1][0], b, R[i + 1][1]), tp(P[i + 1][0], a, P[i + 1][1])]; cuad(s, *q, "torre", ci, z if i < 4 else "cim")
        cara(s, [tp(.534, a, 1.507), tp(.534, b, 1.507), tp(.440, b, 1.507), tp(.440, a, 1.507)], "bajo", (0, EJE, 2))
    # marco del cañon: placa gruesa, rebaje oscuro y bloque del cañon
    X, c = .228, (0, EJE, 1.7); P = [MP(-X, 0), MP(X, 0), MP(X, 1), MP(-X, 1)]; Hq = [MP(-.172, .20), MP(.150, .20), MP(.150, .83), MP(-.172, .83)]
    for i in range(4): cara(s, [P[i], P[(i + 1) % 4], Hq[(i + 1) % 4], Hq[i]], "marco", c, "marco")
    A3 = [MP(x, t, -.075) for x, t in ((-.172, .20), (.150, .20), (.150, .83), (-.172, .83))]; cara(s, A3, "hueco", c); m0 = med(Hq); [cara(s, [Hq[i], Hq[(i + 1) % 4], A3[(i + 1) % 4], A3[i]], "marco", sg.sub(sg.add(Hq[i], Hq[(i + 1) % 4]), m0)) for i in range(4)]
    for a, b in zip(P, P[1:] + P[:1]): q = (0, .20, -.065); cara(s, [a, b, sg.add(b, q), sg.add(a, q)], "marco", c)
    # cupula, con la visera, el cuello y la seta
    C = (.085, 1.912); n = 28; f = lambda r, w, h: (C[0] + r * math.sin(w), C[1] - r * math.cos(w), h); W = [2 * math.pi * k / n for k in range(n + 1)]
    for (r0, h0), (r1, h1), k, ch in (((.220, 2.000), (.220, 2.062), "torre", None), ((.220, 2.062), (.200, 2.072), "torre", None), ((.200, 2.072), (.198, 2.156), "cuello", "cue"), ((.198, 2.152), (.243, 2.146), "bajo2", None), ((.243, 2.146), (.250, 2.160), "torre", None), ((.250, 2.160), (.243, 2.192), "torre", "seta"), ((.243, 2.192), (.217, 2.232), "torre", "seta"), ((.217, 2.232), (.165, 2.266), "torre", "seta"), ((.165, 2.266), (.090, 2.289), "torre", "seta"), ((.090, 2.289), (.0, 2.297), "torre", "seta")):
        for a, b in zip(W, W[1:]): m = (a + b) / 2; cuad(s, f(r0, a, h0), f(r0, b, h0), f(r1, b, h1), f(r1, a, h1), k, (C[0], C[1], h0 - .3) if k != "bajo2" else (C[0], C[1], 3.0), (ch + "_%d" % (int(m / (math.pi / 2)) % 4)) if ch == "cue" else ch)
    tubo(s, (*C, 2.290), (*C, 2.306), .014, "casco2", 6)
    # puertas de atras, con sus bisagras
    w0, w1 = math.pi - .54, math.pi + .54; n = 10; V = [w0 + (w1 - w0) * k / n for k in range(n + 1)]; r = lambda h: .522 + (.431 - .522) * (h - 1.537) / .393; z0, z1 = 1.612, 1.952; up = lambda w: z1 + .045 * (1 - ((w - math.pi) / .54) ** 2)
    for a, b in zip(V, V[1:]):
        m = (a + b) / 2; q0, q1, q2, q3 = tp(r(z0) + .024, a, z0), tp(r(z0) + .024, b, z0), tp(r(1.93) + .024, b, up(b)), tp(r(1.93) + .024, a, up(a)); cuad(s, q0, q1, q2, q3, "torre", (0, EJE, 1.7), "ptr")
        cuad(s, q0, q1, tp(r(z0) - .01, b, z0), tp(r(z0) - .01, a, z0), "torre", (0, EJE, 2)); cuad(s, q3, q2, tp(.36, b, up(b) + .008), tp(.36, a, up(a) + .008), "torre", (0, EJE, 1.5))
    for w in (w0, w1): cuad(s, tp(r(z0) + .024, w, z0), tp(r(1.93) + .024, w, z1), tp(r(1.93) - .02, w, z1), tp(r(z0) - .02, w, z0), "torre", (0, EJE + .4, 1.75))
    for w in (w0 - .035, w1 + .035):
        for h in (1.690, 1.880): e = tp(1, w, 0); u = (math.cos(w), math.sin(w)); R_ = r(h) + .012; o = tp(R_, w, h); caja(s, -.045, .045, -.020, .034, -.026, .026, "casco2", f=lambda a, b, k, o=o, u=u, w=w: (o[0] + a * u[0] + b * math.sin(w), o[1] + a * u[1] - b * math.cos(w), o[2] + k))
    asta(s)
def canon(s):
    """Cañon Puteaux SA 18 de 37 mm con el recuperador debajo, su bloque y el tubo del visor."""
    HUESO[0] = GUN; x, h = -.090, 1.806; B = lambda a, t, e: MP(a, t, e); k0, k1 = .28, .77
    P = [B(-.168, k0, .022), B(-.018, k0, .022), B(-.018, k1, .022), B(-.168, k1, .022)]; prisma(s, P, (0, .080, -.024), "cañon")
    tubo(s, (x, 1.36, h), (x, .940, h), .047, "cañon", 16, .044); tubo(s, (x, .940, h), (x, BOCA, h), .038, "cañon", 16, .037, tapa="cañon"); cara(s, [(x + .020 * math.cos(a), BOCA - .002, h + .020 * math.sin(a)) for a in (2 * math.pi * k / 12 for k in range(12))], "hueco", (x, 2, h))
    z = h - .090; tubo(s, (x, 1.33, z), (x, .965, z), .045, "cañon", 16); tubo(s, (x, .965, z), (x, .945, z), .046, "cobre", 16, None, False); E = [(.945, .044), (.915, .043), (.890, .035), (.875, .020), (.870, .0)]; [tubo(s, (x, a, z), (x, b, z), r0, "cañon", 16, max(.0041, r1), False) for (a, r0), (b, r1) in zip(E, E[1:])]
    caja(s, x - .030, x + .030, .980, 1.30, z, h, "cañon"); tubo(s, (.030, 1.34, h + .004), (.030, 1.105, h + .004), .033, "cañon", 14); cara(s, [(.030 + .016 * math.cos(a), 1.103, h + .004 + .016 * math.sin(a)) for a in (2 * math.pi * k / 10 for k in range(10))], "hueco", (.03, 2, h)); HUESO[0] = BODY
BOCA = .835
AS = (-.300, 2.130)                                      # asta de la bandera, en la torre (x, d)
def tela(u, v):
    """Punto de la bandera: u del asta a la punta, v de abajo arriba. Mide 0,84 x 0,55 m."""
    h = 2.620 + .55 * v; w = 2 * math.pi * (1.15 * u - .12 * v); return (AS[0] + .045 * math.sqrt(u) * math.sin(w), AS[1] + .81 * u, h - .13 * u ** 1.5 + .014 * u * math.cos(w))
def asta(s):
    x, d = AS; tubo(s, (x, d, 1.880), (x, d, 2.070), .016, "casco2", 7); tubo(s, (x, d, 2.07), (x, d, 3.230), .010, "asta", 6, .008); n, m = 12, 2
    for lado in (1, -1):
        for i in range(n):
            for j in range(m): L = [tela((i + a) / n, (j + b) / m) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))]; c = med(L); cuad(s, *L, "bandera", (c[0] - lado, c[1], c[2]), "band_%d" % lado)

# ----------------------------------------------------------------------------- montaje
HUESOS = {"fire": (GUN, "tank_bone_reach", GUN, (-.090, BOCA, 1.806), False)}       # de donde sale el fogonazo: la boca del cañon
ESCALA = {**{k: .20 for k in ("bajo", "bajo2", "hondo", "hueco", "asta", "muelle", "filo", "zapata_c", "hierro", "acero", "madera3", "cuero", "cobre")}, "casco": 1.0, "torre": .95, "marco": 1.0, "larguero": .85, "rueda": .75, "motriz": .8, "zapata": .55, "carril": .85, "carreton": .85, "madera": 1.0, "madera2": 1.0, "bandera": .62, "cañon": .5, "cuello": .8, "escape": .5}
LISAS = {"bajo", "bajo2", "hondo", "hueco", "asta", "muelle", "filo", "zapata_c", "hierro", "acero", "madera3", "cuero", "cobre", "carreton", "casco", "casco2", "larguero", "rueda", "motriz", "marco", "torre", "cañon", "madera", "madera2", "escape", "carril"}
CURVAS, SUAVES = {"torre", "cañon", "escape", "rueda", "cuello", "cobre", "carreton"}, set()
def build():
    s = sg.Ship(); HUESO[0] = BODY; casco(s); [rodaje(s, sx) for sx in (1, -1)]; torre(s); canon(s); HUESO[0] = BODY; SUAVES.clear(); SUAVES.update(tuple(p) for f in s.faces if f["kind"] in CURVAS for p in f["pts"])
    for f in s.faces:
        f["esc"] = ESCALA.get(f["kind"], .8)
        if f["chart"] is None and f["kind"] in LISAS: f["liso"] = True
    return s

# ----------------------------------------------------------------------------- pintura
VERDE = (83, 120, 110)                                   # verde azulado de la restauracion de 2018
def tono(k, c=VERDE): return tuple(max(0, min(255, int(v * k))) for v in c)
COLOURS = {k: VERDE for k in ("casco", "larguero", "rueda", "motriz", "marco", "torre", "cañon", "cuello")}
COLOURS.update({"casco2": tono(.93), "bajo": tono(.34), "bajo2": tono(.46), "hondo": (20, 26, 24), "hueco": (16, 19, 18), "zapata": (42, 42, 45), "zapata_c": (30, 30, 32), "carril": (34, 34, 36), "filo": (74, 74, 77), "carreton": tono(.84), "acero": (146, 146, 142), "madera3": (150, 118, 80), "muelle": tono(.86), "hierro": (44, 44, 46), "madera": (190, 156, 116), "madera2": (222, 184, 118), "cuero": (168, 84, 40),
                "escape": (46, 46, 48), "cobre": (104, 70, 54), "asta": (96, 70, 48), "bandera": (172, 26, 32)})
PLAIN, GRIME = set(COLOURS), 0.3
def extra(img, d, charts, density, to_px):
    """Detalle pintado a tres veces el tamaño y reducido: remaches, juntas, ruedas, agujeros de la cadena y letras de la fundicion."""
    import numpy as np
    K_ = 3; A = np.asarray(img.convert("RGB")).astype(np.float32); rng = np.random.default_rng(17); g = np.zeros(A.shape[:2], np.float32)
    for n, p in ((90, .040), (340, .030)): g += p * (np.asarray(Image.fromarray(rng.random((n, n)).astype(np.float32)).resize(img.size, Image.BICUBIC)) * 2 - 1)
    r = np.asarray(Image.fromarray(rng.random((900, 900)).astype(np.float32)).resize(img.size, Image.BICUBIC)) * 2 - 1
    for c in charts:
        if c["faces"][0]["kind"] in ("torre", "zapata") and not c.get("liso"): a, b, w, h = int(c["px"]), int(c["py"]), int(c["w"]) + 2, int(c["h"]) + 2; g[b:b + h, a:a + w] += .045 * r[b:b + h, a:a + w]
        if c.get("liso"): g[int(c["py"]):int(c["py"]) + int(c["h"]), int(c["px"]):int(c["px"]) + int(c["w"])] = 0
    hoja = Image.fromarray(np.clip(A * (1 + g[..., None]), 0, 255).astype(np.uint8)).resize((img.width * K_, img.height * K_), Image.NEAREST)
    pinta(hoja, charts, density * K_, lambda c, p: tuple(v * K_ for v in to_px(c, p))); img.paste(hoja.resize(img.size, Image.BOX))
def linea_de(a, b, n): return [mez(a, b, (k + .5) / n) for k in range(n)]
def pinta(hoja, charts, density, to_px_):
    """Cada pieza se pinta en su propio recorte, para que ninguna linea invada a las vecinas."""
    JU = tono(.48); rnd = random.Random(8); ch = {}
    for c in charts:
        if c.get("liso"): continue
        x0_, y0_ = int(3 * c["px"] - 6), int(3 * c["py"] - 6); hueco = hoja.crop((x0_, y0_, x0_ + int(3 * c["w"]) + 12, y0_ + int(3 * c["h"]) + 12)); D_ = ImageDraw.Draw(hueco); to_px = lambda c, p, x0_=x0_, y0_=y0_: (lambda v: (v[0] - x0_, v[1] - y0_))(to_px_(c, p))
        key = str(c["key"]); ch[key] = c; u = density * M * c["k"]; lw = max(2, round(.008 * u)); q = lambda p, c=c: to_px(c, Q(*p)); sx = -1 if "-1" in key else 1
        def raya(L, col=JU, w=1.0): D_.line([q(p) for p in L], fill=col, width=max(1, int(lw * w)), joint="curve")
        def poli(L, col): D_.polygon([q(p) for p in L], fill=col)
        def punto(p, r=.010, col=JU): a = q(p); g = r * u; D_.ellipse((a[0] - g, a[1] - g, a[0] + g, a[1] + g), fill=col)
        def perno(p, r=.0125, c_=VERDE): a = q(p); g = r * u; D_.ellipse((a[0] - g * 1.2, a[1] - g * .8, a[0] + g * 1.3, a[1] + g * 1.75), fill=tono(.52, c_)); D_.ellipse((a[0] - g, a[1] - g, a[0] + g, a[1] + g), fill=tono(.94, c_)); D_.ellipse((a[0] - g * .75, a[1] - g * .85, a[0] + g * .45, a[1] + g * .25), fill=tono(1.34, c_))
        def chato(p, r=.0115): a = q(p); g = r * u; D_.ellipse((a[0] - g * 1.5, a[1] - g * 1.5, a[0] + g * 1.5, a[1] + g * 1.5), fill=tono(.70)); D_.ellipse((a[0] - g, a[1] - g, a[0] + g, a[1] + g), fill=tono(1.16))
        if key[:4] in ('glac', 'tech', 'tej_', 'pue_', 'cap0', 'cap1', 'sob_'): perno = lambda p, r=.0115, c_=None: chato(p, r)
        def junta(a, b): raya([a, b], JU, 1.0); raya([sg.add(a, (0, .004, .006)), sg.add(b, (0, .004, .006))], tono(1.16), .6)
        def ranura(a, b, w=2.4): raya([a, b], (18, 24, 22), w); raya([sg.add(a, (0, 0, .012)), sg.add(b, (0, 0, .012))], tono(1.18), .7)
        if key[:4] == "lat_":
            X = .51; P = lambda d, h: (sx * X, d, h)
            junta(P(1.519, .42), P(1.519, 1.50)); junta(P(2.322, .42), P(2.322, 1.50)); junta(P(2.34, .930), P(3.56, .905))
            for d in (1.490, 1.548, 2.293, 2.351): [perno(P(d, h)) for h in (1.462, 1.345, 1.215, 1.100, .985, .86, .74, .62, .50)]
            [perno(P(1.655 + .118 * k, 1.462)) for k in range(5)]; raya([P(1.60, 1.424), P(2.17, 1.424), P(2.17, 1.500), P(1.60, 1.500), P(1.60, 1.424)], JU, .8)
            # solo se ven por el lado derecho: en el izquierdo los tapan las cajas
            [perno(P(d, h)) for d, h in ((2.430, 1.462), (2.66, 1.425), (2.78, 1.425), (2.92, 1.435), (3.04, 1.440), (3.18, 1.455), (3.235, 1.455), (3.235, 1.400), (3.235, 1.330), (2.43, 1.395), (2.52, 1.330))]; [perno(P(3.525, h)) for h in (1.300, 1.185, 1.060, .940, .820, .70, .58, .47)]
            [perno(P(d, h), .009) for d, h in ((3.35, .950), (3.39, .950), (3.33, .915), (3.37, .915))]
        elif key[:4] == "ang_":
            P = lambda t, h: (sx * (.505 - .335 * t), 3.568 + .562 * t, h)
            [perno(P(.055, h)) for h in (1.300, 1.185, 1.060, .940, .820, .70, .58, .47)]; [perno(P(.945, h)) for h in (1.175, 1.05, .93, .81, .69, .58)]; [perno(P(t, 1.325 - .151 * t)) for t in (.18, .34, .50, .66, .82)]; perno(P(.80, .495)); perno(P(.60, .450)); perno(P(.40, .445)); [perno(P(.30, h), .015) for h in (1.215, 1.165)]
        elif key == "visor":
            [perno((z * .246, 1.13 + .09 * t, 1.205 + .302 * t)) for z in (1, -1) for t in (.1, .5, .9)]
        elif key == "tramp":
            V = lambda x, t: (x, 1.09 + .097 * t, 1.215 + .302 * t); raya([V(-.228, .04), V(.228, .04), V(.228, .9), V(-.228, .9), V(-.228, .04)], tono(1.14), 1.6); ranura(V(-.045, .46), V(.045, .46), 2.8); [perno(V(x, t), .010) for x, t in ((-.085, .46), (.085, .46), (-.19, .14), (.19, .14), (-.19, .62), (.19, .62))]
        elif key[:4] == "esq_":
            P = lambda a, t: (sx * (.264 + .246 * a), mez((1.115, 1.212), (1.365, 1.448), a)[0] * (1 - t) + mez((1.115, 1.212), (1.365, 1.448), a)[1] * t, 1.205 + .302 * t)
            [perno(P(a, .88)) for a in (.14, .42, .72, .90)]; [perno(P(.90, t)) for t in (.10, .34, .60)]; [perno(P(a, .08)) for a in (.14, .42, .70)]; [perno(P(.13, t), .010) for t in (.34, .58)]; [perno(P(a, .55)) for a in (.36, .62)]; ranura(P(.34, .33), P(.66, .33), 2.4)
        elif key == "glacis":
            G = lambda x, d: (x, d, .930 + (d - .4) * .3846); junta(G(0, .41), G(0, 1.11)); [perno(G(z * .030, .47 + .085 * k), .009) for k in range(8) for z in (1, -1)]; [ranura(G(z * .100, .62), G(z * .100, .80), 2.4) for z in (1, -1)]; [raya([G(z * .262, .41), G(z * .430, 1.11)], tono(.70), 1.6) for z in (1, -1)]
        elif key[:4] == "mor_":
            P = lambda d, h: (sx * (.262 + (d - .4) * .239), d, h); [perno(P(.445, h)) for h in (.86, .78, .70, .62, .54, .47)]; [perno(P(.52 + .09 * k, .45)) for k in range(7)]
        elif key == "chapa":
            G = lambda x, t: (x * (.262 + (.170 - .262) * t) / .262, .40 - .173 * t, .93 - .36 * t); raya([G(-.25, .015), G(.25, .015), G(.25, .985), G(-.25, .985), G(-.25, .015)], tono(1.16), 1.5)
            [perno(G(x, .90), .0135) for x in (-.170, -.060, .060, .170)]; [perno(G(z * x, t), .0135) for z in (1, -1) for x, t in ((.215, .40), (.175, .70))]; [perno(G(z * .20, .22), .008) for z in (1, -1)]
        elif key == "proab": [perno((x, .227 + .173 * t, .57 - .15 * t)) for t, L in ((.22, (-.10, 0, .10)), (.80, (-.20, -.10, 0, .10, .20))) for x in L]
        elif key[:5] == "chaf_": [perno((sx * x, d, h)) for x, d, h in ((.245, .385, .82), (.230, .360, .71), (.235, .360, .50), (.205, .300, .57))]
        elif key[:4] == "tej_": P = lambda t, d: (sx * (.51 - .33 * t), d, 1.507 + .141 * t); [raya([P(0, d), P(1, d)], JU, .9) for d in (3.255,)]; [perno(P(.18, d), .011) for d in (2.45, 2.75, 3.10)]; [perno(P(.55, 3.20), .010)]
        elif key[:4] == "pue_":
            [perno((sx * x, d, h), .011) for x, d, h in ((.475, 3.40, 1.45), (.46, 3.56, 1.38), (.30, 3.92, 1.27), (.23, 3.95, 1.31))]
        elif key == "techo1": raya([(-.075, 2.41, HC), (-.075, 2.94, HC)], JU, .9); raya([(.075, 2.41, HC), (.075, 2.94, HC)], JU, .9); [perno((x, 2.44, HC), .010) for x in (-.14, .14)]
        elif key == "popa":
            P = lambda x, h: (x, 4.13, h); raya([P(-.13, .60), P(.13, .60), P(.13, 1.12), P(-.13, 1.12), P(-.13, .60)], JU, 1.0); [perno(P(z * .148, h), .010) for z in (1, -1) for h in (.62, .80, .98, 1.14)]
        elif key in ("cap0", "cap1"):
            for z in (1, -1):
                raya([(z * .064, 2.95, 1.75), (z * .064, 3.99, 1.40)] if key == "cap1" else [(z * .064, 2.94, 1.752), (z * .064, 3.19, 1.752)], tono(.72), 1.2); [perno((z * x, d, 1.72), .010) for x in (.095, .155) for d in ((2.97, 3.16) if key == "cap0" else (3.93,))]
            if key == "cap0": raya([(.040 * math.cos(a), 3.02 + .05 * math.sin(a), 1.752) for a in (2 * math.pi * k / 16 for k in range(17))], tono(.55), 1.4)
        elif key in ("esc", "esc2"):
            for k in range(14): w = rnd.uniform(0, 6.28); raya([(-.62 + .085 * math.cos(w), 2.84 + .7 * rnd.random(), 1.285 + .085 * math.sin(w)) for _ in range(2)], tono(rnd.uniform(1.1, 1.5), COLOURS["escape"]), 1.0)
        elif key == "chapae": [perno((-.522, d, h), .011) for d in (2.84, 3.05, 3.28, 3.52) for h in (1.13,)]
        elif key[:4] == "tor_":
            z = int(key[4]); r = lambda h: .522 + (.431 - .522) * (h - 1.537) / .393; a0 = z * math.pi / 2; T = lambda w, h: tp(r(h), w, h)
            raya([T(a0 - .785 + 1.57 * k / 12, 1.548) for k in range(13)], tono(.66), 1.6)
            [perno(T(a0 + w, h), .0105) for w in (-.62, -.25, .12, .50) for h in (1.600,)]
            if z in (1, 3):
                e = 1 if z == 1 else -1; [perno(T(a0 + w, h), .0095) for w, h in ((-.28, 1.80), (.02, 1.80), (.10, 1.69), (.42, 1.84), (.40, 1.70), (.60, 1.88))]
                if z == 1:                                   # letras en relieve de la fundicion: P GIROD / UGINE
                    for fila, (txt, h) in enumerate((("P GIROD", 1.700), ("UGINE", 1.655))):
                        for k, l in enumerate(txt):
                            if l != " ": o = a0 - .545 + .050 * k + .03 * fila; [raya([T(o + a * .034, h + b * .030) for a, b in L_], col, w_) for L_ in LETRAS_[l] for col, w_ in ((tono(.66), 1.5), (tono(1.20), .6))]
            if z == 0: [perno(T(w, h), .0105) for w in (-.52, .52) for h in (1.66, 1.74, 1.82, 1.89)]
        elif key == "cim": raya([tp(.36, 2 * math.pi * k / 30, 2) for k in range(31)], tono(.90), 2.0)
        elif key == "marco":
            raya([MP(x, t) for x, t in ((-.228, 0), (.228, 0), (.228, 1), (-.228, 1), (-.228, 0))], tono(1.18), 2.0); raya([MP(x, t) for x, t in ((-.176, .19), (.154, .19), (.154, .84), (-.176, .84), (-.176, .19))], tono(.60), 1.6); [perno(MP(z * .195, t), .012) for z in (1, -1) for t in (.07, .93)]; [perno(MP(z * .205, t), .008) for z in (1, -1) for t in (.35, .65)]
        elif key[:4] == "cue_":
            k = int(key[4]); C = (.085, 1.912); f = lambda w, h: (C[0] + .199 * math.sin(w), C[1] - .199 * math.cos(w), h); a0 = k * math.pi / 2 + math.pi / 4; raya([f(a0 - .8 + .1 * i, 2.098) for i in range(17)], tono(.62), 1.3); raya([f(a0 - .15 + .05 * i, 2.118) for i in range(7)], (20, 26, 23), 2.2); [perno(f(a0 + w, 2.083), .008) for w in (-.55, -.18, .18, .55)]
        elif key == "ptr":
            r = lambda h: .546 + (.431 - .522) * (h - 1.537) / .393; T = lambda w, h: tp(r(h), math.pi + w, h); raya([T(.0, 1.61), T(.0, 1.99)], (22, 32, 28), 1.8); raya([T(.02, 1.61), T(.02, 1.99)], tono(1.18), .8); [raya([T(z * .52, 1.615), T(z * .52, 1.95)], tono(.62), 1.4) for z in (1, -1)]; [perno(T(w, h), .0095) for w in (-.17, .17, -.40, .40) for h in (1.70, 1.87)]
        elif key[:4] == "ten_":
            o = (sx * .8, *TEN); f = lambda r, w: (sx * .8, TEN[0] + r * math.sin(w), TEN[1] + r * math.cos(w)); aro = lambda r, col, w: raya([f(r, 2 * math.pi * k / 48) for k in range(49)], col, w)
            aro(.404, tono(.55), 2.6); aro(.392, tono(1.14), 1.4); aro(.120, tono(.72), 2.0)
            for k in range(6): w = .35 + math.pi * k / 3; raya([f(.125, w), f(.385, w + .03)], tono(.50), 2.2); raya([f(.125, w + .03), f(.385, w + .05)], tono(1.20), 1.0)
            for _ in range(60): w = rnd.uniform(0, 6.28); r = rnd.uniform(.13, .38); punto(f(r, w), rnd.uniform(.004, .010), tono(rnd.choice((.82, .90, 1.10, 1.16))))
            [perno(f(.095, math.pi * k / 4), .010) for k in range(8)]
        elif key[:4] == "mot_":
            f = lambda r, w: (sx * .768, MOT[0] + r * math.sin(w), MOT[1] + r * math.cos(w)); n = 6
            for k in range(n): a, b = 2 * math.pi * (k + .13) / n, 2 * math.pi * (k + .87) / n; L = [f(.125, mez((a,), (b,), .22)[0]), f(.125, mez((a,), (b,), .78)[0])] + [f(.215, b + (a - b) * i / 6) for i in range(7)]; poli(L, (20, 28, 25)); raya(L + L[:1], tono(1.14), 1.2)
            raya([f(.235, 2 * math.pi * k / 40) for k in range(41)], tono(.74), 1.4)
        elif key[:4] == "cos_":
            X = .86; P = lambda x, y: (sx * X, D(x), H(y)); N = lazo()
            for i in range(NZ):                              # agujeros y bulones de la cadena
                a, b = N[i], N[(i + 1) % NZ]; t = lambda v: (sx * X, *mez(a, b, v)); [punto(t(v), .0165, (8, 8, 9)) for v in (.30, .70)]; [raya([t(v), t(v + .001)], (62, 62, 66), 1) for v in (.5,)]; punto(t(.0), .017, (104, 104, 108)); punto(t(.0), .009, (178, 178, 180)); punto(t(.5), .006, (74, 74, 78))
                n = (a[1] - b[1], b[0] - a[0]); l = math.hypot(*n); n = (n[0] / l, n[1] / l); raya([(sx * X, a[0] + n[0] * .027, a[1] + n[1] * .027), (sx * X, b[0] + n[0] * .027, b[1] + n[1] * .027)], (74, 74, 78), 1.0); raya([(sx * X, a[0] - n[0] * .029, a[1] - n[1] * .029), (sx * X, b[0] - n[0] * .029, b[1] - n[1] * .029)], (58, 58, 62), 1.0)
            [punto(P(x, y), .011, tono(.60)) for x, y in ((390, 882), (410, 861), (428, 838))]; [perno(P(x, y), .009) for x, y in ((1211, 836), (1247, 837), (1287, 838), (1222, 864), (1258, 864), (1305, 864), (1211, 888), (1248, 887), (1284, 886))]
            raya([P(*a) for a in ((1152, 812), (1185, 825), (1203, 845), (1203, 868), (1188, 890), (1150, 905))], tono(.72), 1.3); raya([P(*a) for a in ((1290, 783), (1345, 802), (1370, 810), (1400, 799), (1440, 769), (1470, 755), (1500, 763), (1524, 792))], tono(1.16), 1.8); sx < 0 and (perno(P(720, 858), .020))
            for a, b in ((388, 690), (722, 898), (942, 1116), (1156, 1332)): poli([P(a, 930), P(b, 930), P(b - 4, 944), P(a + 4, 944)], tono(.40)); raya([P(a + 4, 946), P(b - 4, 946)], tono(.58), 2.0); raya([P(a + 16, 961), P(a + 32, 972), P(b - 32, 972), P(b - 16, 961)], tono(1.10, COLOURS['carreton']), 1.2); [perno(P(x, 956), .010, COLOURS['carreton']) for x in (a + 40, b - 40)]
        elif key[:4] == "ref_":
            P = lambda x, y: (sx * .9, D(x), H(y)); raya([P(180, 781), P(640, 781)], tono(1.20), 1.6); raya([P(180, 811), P(640, 811)], tono(.66), 1.6); raya([P(200, 815), P(396, 909), P(560, 909)], tono(1.18), 1.3); raya([P(182, 833), P(393, 936), P(560, 936)], tono(.62), 1.6)
            [perno(P(575 + 43.5 * k, 924), .0095) for k in range(16)]; [perno(P(668 + 42 * k, 795), .0095) for k in range(14)]; raya([P(560, 911), P(1232, 911)], tono(1.16), 1.0); raya([P(640, 804), P(1216, 804)], tono(.66), 1.0)
        elif key == "placa":
            f = lambda a, b: (.9, 1.392 + a, .375 + b); E = lambda k, n=28: [f(.125 * k * math.cos(2 * math.pi * i / n), .083 * k * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]; raya(E(.96), tono(1.24), 2.0); raya(E(.84), tono(.62), 1.4); raya(E(.55), tono(1.14), 1.0)
            for k in range(13): w = math.pi * (.14 + .72 * k / 12); [raya([f(.085 * .98 * r * math.cos(w) * 1.3, z * .060 * r * math.sin(w)) for r in (.88, 1.06)], tono(1.26), 1.6) for z in (1, -1)]
            [raya([f(-.055 + .018 * k, z), f(-.046 + .018 * k, z)], tono(1.26), 1.6) for k in range(7) for z in (.010, -.012)]; [punto(f(z * .108, 0), .008, tono(.55)) for z in (1, -1)]
        elif key[:4] == "vig_":
            P = lambda x, y: (sx * .83, D(x), H(y)); raya([P(540, 579), P(1312, 670)], tono(1.20), 1.6); raya([P(540, 602), P(1306, 688)], tono(.62), 1.6)
        elif key[:4] == "sob_": [perno((sx * .83, D(690 + 47 * k), H(781)), .009) for k in range(13)]
        elif key in ("maa", "mab", "mat", "mat2"):
            base = COLOURS["madera" if key in ("maa", "mat") else "madera2"]; d0, d1, h0, h1, X = (2.44, 3.17, 1.44, 1.545, .64) if key in ("maa", "mat") else (2.50, 3.16, 1.235, 1.425, .70); y = (lambda a, b: (X, a, b)) if key in ("maa", "mab") else (lambda a, b: (.52 + (X - .52) * (b - h0) / (h1 - h0), a, h1))
            for k in range(26): b = rnd.uniform(h0, h1); w = rnd.uniform(.4, 1.6); raya([y(d0 + (d1 - d0) * i / 8, b + .004 * math.sin(i * .9 + k)) for i in range(9)], tono(rnd.choice((.80, .88, .94, 1.06, 1.10)), base), w)
            raya([y(d0, h0), y(d1, h0), y(d1, h1), y(d0, h1), y(d0, h0)], tono(.62, base), 1.6)
        elif key[:4] == "zap_" or key[:4] == "lab_":
            for f in c["faces"]:
                W = [m3(p) for p in f["pts"]]
                if len(W) == 4:
                    o = lambda a, b: mez(mez(W[0], W[1], a), mez(W[3], W[2], a), b)
                    for _ in range(5): a, b = rnd.uniform(.05, .95), rnd.uniform(.05, .9); raya([o(a, b), o(a + rnd.uniform(-.03, .03), b + .1)], rnd.choice(((56, 56, 59), (50, 50, 53), (34, 34, 36))), rnd.uniform(.8, 2.0))
                    if key[:3] == "zap": raya([o(0, .03), o(1, .03)], (20, 20, 22), 1.6); raya([o(0, .93), o(1, .93)], (26, 26, 28), 1.8)
                    else: [poli([o(a, .0), o(a + .05, .0), o(a + .05, .62), o(a, .62)], (14, 14, 15)) for a in (.36, .58)]; raya([o(0, .97), o(1, .97)], (84, 84, 87), 1.4)
        elif key[:4] == "cel_":
            [perno((sx * .18, D(x), H(y)), .0095) for x, y in ((1842, 527), (1872, 536), (1902, 545), (1828, 556), (1853, 580), (1876, 601), (2076, 607), (2098, 612), (2066, 640), (1940, 690), (1966, 696), (1830, 790), (1880, 760), (2010, 678))]
        elif key == "patin": [raya([(z * .18, 4.2, .5), (z * .18, 4.9, .95)], tono(.80), 1.4) for z in (1, -1)]
        hoja.paste(hueco, (x0_, y0_))
    D_ = ImageDraw.Draw(hoja); bandera_pinta(D_, ch, to_px_, lambda u, v: Q(*tela(u, v)))
LETRAS_ = {"P": [[(0, 0), (0, 1), (.8, 1), (.8, .5), (0, .5)]], "G": [[(.8, .8), (.5, 1), (0, .8), (0, .2), (.5, 0), (.8, .2), (.8, .5), (.5, .5)]], "I": [[(.4, 0), (.4, 1)]], "R": [[(0, 0), (0, 1), (.8, 1), (.8, .5), (0, .5), (.8, 0)]], "O": [[(0, .2), (0, .8), (.4, 1), (.8, .8), (.8, .2), (.4, 0), (0, .2)]], "D": [[(0, 0), (0, 1), (.5, 1), (.8, .7), (.8, .3), (.5, 0), (0, 0)]], "U": [[(0, 1), (0, .2), (.4, 0), (.8, .2), (.8, 1)]], "N": [[(0, 0), (0, 1), (.8, 0), (.8, 1)]], "E": [[(.8, 1), (0, 1), (0, 0), (.8, 0)], [(0, .5), (.6, .5)]]}
