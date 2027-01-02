"""R-01 Dedalo (portaaviones, antes USS Cabot CVL-28), para tools/shipgen.py.

Sistema de coordenadas del generador: Z arriba, proa hacia -Y, flotacion z = 0, babor = +X, estribor = -X. Escala 4,2
unidades por metro y plantilla Hyuga, como el R-11 y el L-61.

Aspecto del 1 de junio de 1988 (Mediterraneo): dos chimeneas, palo de popa negro y cuatro balsas naranjas. Las posiciones se dan
en metros desde la popa (0 = tina de popa, 189,7 = roda) y salen de calibrar a la vez siete fotos de la Marina de EE. UU. (Commons:
6430231 a 6430233, Rota 1976, 1981 y 1982). Datos publicados: 189,7 m de eslora, 182,9 en la flotacion, 21,8 de manga y cubierta de vuelo
de 168 x 22 m.
"""
import math, random
from PIL import Image, ImageDraw, ImageFont
import shipgen as sg
from r11 import baranda, cinta, tronco

M = 4.2; ESL = 189.7; Y_STERN = 383.0
def Y(m): return Y_STERN - m * M
FD, T = 14.4, 0.8                          # cubierta de vuelo sobre el agua y su canto (m)
CAL, BOOT = 7.4, 1.35                      # calado y alto de la franja negra
def suave(a, b, v): k = min(1.0, max(0.0, (v - a) / (b - a))); return k * k * (3 - 2 * k)
def tabla(P, m):
    for (a, u), (b, v) in zip(P, P[1:]):
        if m <= b: return u + (v - u) * max(0.0, (m - a) / (b - a))
    return P[-1][1]
def C(x, m, z): return (x * M, Y(m), z * M)     # metros sobre el agua
def V(x, m, z): return (x * M, Y(m), (FD + z) * M)   # metros sobre la cubierta de vuelo

# ----------------------------------------------------------------------------- casco
FLOT = ((4.8, 0), (5.1, 1.9), (5.7, 3.2), (7, 4.4), (9, 5.3), (13, 6.3), (21, 7.4), (32, 8.7), (45, 9.7), (55, 10.4), (65, 10.8), (75, 10.9), (112, 10.9), (122, 10.5), (130, 9.6), (142, 7.9), (154, 5.9), (166, 3.9), (178, 1.8), (184, .75), (187.8, 0))
CUB = ((3.9, 0), (4.2, 2.1), (4.8, 3.6), (5.6, 4.9), (7, 6.0), (9, 6.8), (13, 7.7), (21, 8.9), (35, 9.8), (50, 10.1), (125, 10.1), (140, 9.6), (150, 8.9), (160, 7.9), (168, 6.9), (174, 5.9), (180, 3.8), (185, 1.8), (188, .7), (189.7, .06))
MURO = ((5.2, 6.7), (7, 7.2), (10, 7.7), (20, 8.9), (35, 9.8), (50, 10.1), (140, 10.1), (150, 9.9), (160, 9.5), (173.4, 8.9))     # costado bajo la cubierta de vuelo
ALTO = ((3.9, 6.6), (15, 7.0), (40, 8.2), (172, 8.3), (180, 8.9), (189.7, 9.9))                                                 # cubierta principal y castillo
REPISA = ((40, 7.3), (47, 7.1), (57, 6.6), (68, 6.1), (85, 5.9), (104, 5.9), (112, 6.1), (123, 6.7), (135, 7.3), (144, 7.6))         # canto alto del pantoque blindado
def zm(m): return tabla(ALTO, m)
def zr(m): return tabla(REPISA, m)
def pant(m): return suave(44, 54, m) * (1 - suave(130, 143, m))      # cuanto sobresale el pantoque
def roda(z): return 187.8 + 1.9 * z / 9.9 if z >= 0 else 187.8 - 11 * (-z / CAL) ** 2.4
def popa_(z): return 4.8 - .9 * z / 6.6 if z >= 0 else 4.8 + 20 * (-z / CAL) ** 1.5
def est(m0, z):                            # estacion del nivel z que corresponde a la m0 de la cubierta
    return m0 + (roda(z) - ESL) * suave(120, ESL, m0) + (popa_(z) - 3.9) * (1 - suave(3.9, 60, m0))
def quilla(m): return CAL * min(1.0, .10 + .90 * suave(2, 50, m))

def media(sx, m0):
    """Media seccion de la quilla a la cubierta principal: lista de (x, m, z)."""
    P = []; cal = quilla(m0); mw = est(m0, 0); b0 = tabla(FLOT, mw); b1 = tabla(CUB, m0); e = .40 + .65 * suave(120, 185, m0) + .5 * (1 - suave(8, 60, m0))
    for k in range(7):
        z = -cal * (1 + math.cos(math.pi * k / 6)) / 2 if k < 6 else -.001; m = est(m0, z * CAL / cal)
        P.append((b0 * (.03 + .97 * math.sin(max(0.0, (z + cal) / cal) * math.pi / 2) ** e) if k else b0 * .03, m, z))
    top, r, p = zm(m0), zr(m0), pant(m0); n = lambda z: b0 + (b1 - b0) * max(0.0, z / top) ** 1.25
    for z in (0.0, BOOT, 3.6): P.append((n(z) + .5 * p * (z / r) ** 2, est(m0, z), z))
    P += [(n(r) + .55 * p, est(m0, r), r), (n(r) + (b1 - n(r)) * p, est(m0, r), r), (b1, m0, top)]
    return [(sx * x * M, Y(m), z * M) for x, m, z in P]

EST = sorted({3.9, 4.05, 4.3, 4.8, 5.6, 7, 9, 13, 17, 21, 28, 35, 42, 48, 54, 62, 72, 88, 104, 114, 122, 130, 137, 143, 149, 155, 160, 165, 168.5, 172, 173.4, 176, 179, 182, 184.5, 186.5, 188.2, 189.2, ESL}, reverse=True)
def casco(s):
    def tri(P, k, c, key=None):
        P = [p for i, p in enumerate(P) if math.dist(p, P[i - 1]) > 2e-3]
        for t in ([P] if len(P) == 3 else [[P[0], P[1], P[2]], [P[0], P[2], P[3]]] if len(P) == 4 else []):
            w = sg.cross(sg.sub(t[1], t[0]), sg.sub(t[2], t[0]))
            if sg.dot(w, w) > 1e-5: n = sg.norm(w); n = n if sg.dot(n, sg.sub(t[0], c)) > 0 else sg.mul(n, -1); s.face(t, k, c, chart="espejo" if n[1] > .45 and max(p[1] for p in t) > Y(8.2) and min(p[2] for p in t) > 1.2 * M and max(p[2] for p in t) < 6.9 * M and k != "repisa" else key or k)
    for sx, k in ((1, "hull_s"), (-1, "hull_p")):
        G = [media(sx, m) for m in EST]
        for m, A in zip(EST, G):
            for p in A: CASCO.add(p)
        for m0, m1, A, B in zip(EST, EST[1:], G, G[1:]):
            for j in range(len(A) - 1):
                c = (0, (A[j][1] + B[j][1]) / 2 + (14 if m0 > 150 else -14 if m0 < 20 else 0), min(A[j][2], B[j][2]) if j != 10 else -900)
                tri([A[j], A[j + 1], B[j + 1], B[j]], "repisa" if j == 10 else k, c, "repisa_%d" % sx if j == 10 else None)
        # costado de la cubierta principal a la de vuelo
        ms = [m for m in EST if 5.5 < m <= 173.4]
        def W(m):
            a, b = tabla(CUB, m), tabla(MURO, m); z0, z1 = zm(m), FD - T; d = 1.1 * suave(168, 173.4, m)
            return [(sx * x * M, Y(m - q), z * M) for x, q, z in ((a, 0, z0), (a + (b - a) * .55, d * .5, z0 + (z1 - z0) * .33), (a + (b - a) * .9, d * .9, z0 + (z1 - z0) * .66), (b, d, z1))]
        for a, b in zip(ms, ms[1:]):
            A, B = W(a), W(b)
            for p in A + B: CASCO.add(p)
            for j in range(3): tri([A[j], A[j + 1], B[j + 1], B[j]], k, (0, (A[0][1] + B[0][1]) / 2, A[j][2]))
        for P in ((173.3, 172.0, 169.8), (12.9, 10.0, 7.5, 5.7)):                  # cara interior del costado donde se ve: bajo la rampa de proa y en la popa
            for a, b in zip(P, P[1:]):
                A, B = W(a), W(b)
                for j in range(3): s.face([(p[0] - sx * .5, *p[1:]) for p in (A[j], A[j + 1], B[j + 1])], "dentro2", (sx * 900, A[0][1], A[j][2])); s.face([(p[0] - sx * .5, *p[1:]) for p in (A[j], B[j + 1], B[j])], "dentro2", (sx * 900, A[0][1], A[j][2]))
    L, R = [[media(sx, m) for m in EST] for sx in (1, -1)]
    for m0, m1, A, B, D, E in zip(EST, EST[1:], L, L[1:], R, R[1:]):                # quilla y cubierta
        tri([A[0], B[0], E[0], D[0]], "hull_s", (0, A[0][1], 900), "quilla")
        if m0 > 170 or m0 <= 13: tri([A[-1], B[-1], E[-1], D[-1]], "castillo", (0, A[0][1], -900), "castillo_%d" % (m0 > 100))

CASCO = set()
def normales(verts, tope=.80):
    G = {}
    for v in verts:
        if v["pos"] in CASCO: G.setdefault(v["pos"], []).append(v)
    for A in G.values():
        N = [v["normal"] for v in A]
        for v, n in zip(A, N): q = [o for o in N if sg.dot(o, n) > tope]; v["normal"] = sg.norm(tuple(sum(o[i] for o in q) for i in range(3)))

# ----------------------------------------------------------------------------- cubierta de vuelo
BAB = ((4.3, 11.1), (116.4, 11.2), (120.6, 14.2), (134.4, 14.2), (138.2, 11.2), (145, 11.1), (158, 10.5), (172.7, 9.7))          # borde de babor, con el ensanche frente a la isla
ESTR = ((4.3, 11.1), (140, 11.0), (158, 10.0), (172.7, 9.1))
LAB_P = ((170.3, 0.0), (171.5, -.12), (172.3, -.45), (172.7, -1.05), (172.2, -1.5), (171.0, -1.55))                     # cantos redondeados de proa y popa (m, altura)
LAB_A = ((6.0, 0.0), (5.1, -.1), (4.5, -.42), (4.3, -.95), (4.7, -1.4), (5.8, -1.5))
def borde(sx, m): return tabla(BAB if sx > 0 else ESTR, m)
def cubierta(s):
    E = sorted({170.3, 158, 145, 138.2, 134.4, 127.5, 120.6, 116.4, 100, 80, 60, 40, 20, 6.0}, reverse=True)
    for a, b in zip(E, E[1:]):
        c = (0, Y((a + b) / 2), (FD - T / 2) * M); p, q, e, f = borde(1, a), borde(1, b), -borde(-1, a), -borde(-1, b)
        s.face([V(p, a, 0), V(q, b, 0), V(f, b, 0), V(e, a, 0)], "fdeck", c, chart="fdeck")
        for sx, u, v in ((1, p, q), (-1, e, f)):
            s.face([V(u, a, -T), V(v, b, -T), V(v, b, 0), V(u, a, 0)], "fd_edge", c, chart="canto_%d" % sx)
            h0, h1 = sx * tabla(MURO, a), sx * tabla(MURO, b); s.face([V(u, a, -T), V(v, b, -T), V(h1, b, -T), V(h0, a, -T)], "under", (0, c[1], 900), chart="vuelo_%d" % sx)
    for P, d in ((LAB_P, 1), (LAB_A, -1)):
        for (a, za), (b, zb) in zip(P, P[1:]):
            s.face([V(borde(1, a), a, za), V(borde(1, b), b, zb), V(-borde(-1, b), b, zb), V(-borde(-1, a), a, za)], "labio", (0, Y(170.0 if d > 0 else 6.6), (FD - .8) * M), chart="labio_%d" % d)
        for sx in (1, -1): s.face([V(sx * borde(sx, m), m, z) for m, z in P], "labio", (0, Y(P[0][0]), FD * M))
    s.face([V(borde(1, 171), 171.0, -1.5), V(-borde(-1, 171), 171.0, -1.5), V(-8.9, 166, -1.5), V(8.9, 166, -1.5)], "under", (0, 0, 900)); s.face([V(11.1, 5.8, -1.5), V(-11.1, 5.8, -1.5), V(-7.6, 14, -1.5), V(7.6, 14, -1.5)], "under", (0, 0, 900))

def proa(s):
    """Castillo: tina grande vacia, la caseta con la tina pequeña, bidones, anclas y barandillas."""
    a, b = tabla(CUB, 170.0) - .04, tabla(MURO, 170.0) - .04; L = [(a, zm(170)), (a + (b - a) * .55, zm(170) + 1.7), (a + (b - a) * .9, zm(170) + 3.4), (b, FD - T)]; s.face([C(x, 170.0, z) for x, z in L] + [C(-x, 170.0, z) for x, z in L[::-1]], "interior", (0, Y(150), 40))
    tina(s, 0, 179.7, -3.5, 2.85, 1.35, None, "oxido", piso=-4.5); [s.cylinder(C(x, m, zm(m)), C(x, m, 9.7), .28 * M, "super", seg=6) for x, m in ((1.9, 181.6), (-1.9, 181.6), (2.0, 178.0), (-2.0, 178.0), (0, 177.3))]
    s.prism(-4.9 * M, 4.9 * M, Y(176.9), Y(170.2), 10.1 * M, 10.35 * M, "puentecillo", bottom=True); z = 10.35 * M
    baranda(s, [(4.8 * M, Y(170.8), z), (4.8 * M, Y(176.8), z), (2.6 * M, Y(176.8), z)], 1.0 * M); baranda(s, [(-4.8 * M, Y(170.8), z), (-4.8 * M, Y(176.8), z), (-2.6 * M, Y(176.8), z)], 1.0 * M)
    for x, m in ((4.6, 176.4), (-4.6, 176.4), (4.6, 173.4), (-4.6, 173.4), (1.6, 176.5), (-1.6, 176.5)): s.cylinder(C(x, m, zm(m)), C(x, m, 10.1), .13 * M, "super", seg=5)
    tina(s, .9, 175.3, -1.9, 1.5, 2.1, None, "oxido", piso=-2.7, kind="caseta")
    for x, m in ((2.9, 178.0), (4.6, 173.6)): s.cylinder(C(x, m + .9, 11.2), C(x, m - .9, 11.2), .72 * M, "bidon", seg=10); s.face(s.faces[-1]["pts"], "bidon", C(x, m, 11.2)); s.cylinder(C(x, m - .85, 11.2), C(x, m + .92, 11.2), .7 * M, "bidon", seg=10)
    for sx in (1, -1):
        # ancla en su escoben y barandilla del castillo
        b = C(sx * 3.35, 181.6, 7.0); a = C(sx * 2.0, 182.0, 6.9); tronco(s, a, b, .85 * M, .78 * M, "hull_top", 10); x = b[0] + sx * 1.3
        s.obox((x, b[1], b[2] + .2 * M), (.16 * M, .2 * M, 1.0 * M), "ancla"); s.obox((x, b[1], b[2] - .75 * M), (.2 * M, 1.05 * M, .2 * M), "ancla")
        for q in (-1, 1): s.obox((x + sx * .5, b[1] + q * .85 * M, b[2] - .25 * M), (.12 * M, .2 * M, .65 * M), "ancla", inset=.6)
        baranda(s, [C(sx * (tabla(CUB, m) - .15), m, zm(m)) for m in (174.0, 177.0, 180.0, 183.0, 186.0, 189.2)], 1.0 * M)
        for m in (185.5, 178.5): s.cylinder(C(sx * 1.0, m - .5, zm(m)), C(sx * 1.0, m - .5, zm(m) + .55), .24 * M, "dark", seg=6)
    for x in (.9, -.9): s.cylinder(C(x, 183.9, zm(184)), C(x, 183.9, zm(184) + .9), .5 * M, "super", seg=8)
    s.cylinder(C(0, 189.3, 9.8), C(0, 189.3, 12.6), .05 * M, "super", seg=4)

# ----------------------------------------------------------------------------- cañones
def tina(s, x, m, z, r, h, tipo=None, suelo="suelo", piso=None, kind="tina", a=0.0, sx=0, seg=14):
    """Tina abierta: pared por fuera y por dentro, borde y suelo. z = borde sobre la cubierta de vuelo; sx = banda, para las cartelas hasta el costado."""
    R = lambda q, zz: [(x * M + q * M * math.cos(2 * math.pi * k / seg), Y(m) + q * M * math.sin(2 * math.pi * k / seg), (FD + zz) * M) for k in range(seg)]
    p = z - h + .25 if piso is None else piso; A, B, D, E, F = R(r, z - h), R(r, z), R(r - .13, z), R(r - .13, p), R(r * .55, z - h - .35); c = (x * M, Y(m), (FD + z - h / 2) * M)
    for k in range(seg):
        j = (k + 1) % seg; s.face([A[k], A[j], B[j], B[k]], kind, c); s.face([B[k], B[j], D[j], D[k]], kind + "_top", (c[0], c[1], -900))
        w = tuple((D[k][i] + D[j][i]) / 2 for i in range(3)); s.face([E[k], E[j], D[j], D[k]], "dentro", (2 * w[0] - c[0], 2 * w[1] - c[1], w[2]))
        if kind == "tina": s.face([F[k], F[j], A[j], A[k]], "under", c)
    s.face(E, suelo, (c[0], c[1], -900)); s.face(F if kind == "tina" else A, "under", (c[0], c[1], 9999))
    if sx:                                                              # cartelas y pasarela hasta el costado
        for q in (-.55, .55):
            b = tabla(MURO, m); cinta(s, C(sx * b, m + q * r, FD + z - h - 2.3), C(abs(x) * sx + sx * r * .35, m + q * r, FD + z - h - .3), .13 * M, "super")
    if tipo: cañon(s, x, m, p, tipo, a)

def cañon(s, x, m, z, tipo, yaw=0.0):
    """Bofors dobles de 40 mm (con escudo) o director de tiro. yaw 0 = tubos hacia proa; 90 = hacia babor."""
    c, n = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); G = lambda a, d, h: V(x + d * c + a * n, m + a * c - d * n, z + h)      # a = hacia donde apunta, d = a su izquierda
    if tipo == "director":
        s.cylinder(V(x, m, z), V(x, m, z + 1.0), .22 * M, "dark", seg=6); s.obox(V(x, m, z + 1.25), (.42 * M, .34 * M, .3 * M), "gris2", yaw=-yaw); s.cylinder(G(.3, 0, 1.3), G(.55, 0, 1.35), .36 * M, "claro", seg=8); return
    s.cylinder(V(x, m, z), V(x, m, z + .45), 1.0 * M, "gris2", seg=8); s.obox(G(-.15, 0, .95), (.62 * M, .75 * M, .5 * M), "gris2", yaw=-yaw); s.obox(G(.55, 0, 1.25), (1.0 * M, .06 * M, .55 * M), "tina", yaw=-yaw)
    for d in (-.28, .28):
        s.cylinder(G(.5, d, 1.35), G(1.35, d, 1.55), .13 * M, "claro" if tipo == "funda" else "gris2", seg=6); s.cylinder(G(1.35, d, 1.55), G(2.75, d, 1.9), .07 * M, "claro" if tipo == "funda" else "barrel", seg=5)
    for d in (-.45, .45): s.obox(G(-.5, d, 1.6), (.16 * M, .3 * M, .3 * M), "dark", yaw=-yaw)

# banda, x, m, borde, radio, alto y montaje (medidos; los de estribor, con menos precision)
TINAS = ((1, 13.0, 155.2, -1.8, 1.2, 1.4, "director"), (1, 12.9, 152.8, -1.5, 1.0, 1.3, "director"), (1, 13.8, 147.5, -1.4, 2.2, 1.6, "doble"), (1, 14.3, 138.6, -1.3, 2.2, 1.6, "doble"), (1, 13.5, 108.3, -1.2, 1.15, 1.5, "director"),
         (1, 13.9, 99.6, -1.2, 2.55, 1.6, "doble"), (1, 12.5, 82.5, -1.0, .95, 1.4, "director"), (1, 12.9, 68.8, -1.3, 1.65, 1.6, "director"), (1, 13.6, 59.3, -1.6, 2.35, 1.6, "doble"), (1, 13.2, 42.8, -1.7, 1.55, 1.5, "director"), (1, 12.8, 30.3, -1.1, 1.25, 1.5, "director"), (1, 13.5, 21.6, -2.3, 2.45, 1.6, "doble"),
         (-1, 12.6, 157.4, -1.8, 1.2, 1.4, "director"), (-1, 13.4, 146.3, -1.4, 2.2, 1.6, "doble"), (-1, 13.8, 138.4, -1.4, 2.2, 1.6, "doble"), (-1, 13.9, 62.6, -1.6, 2.3, 1.6, "doble"), (-1, 13.9, 56.4, -1.6, 2.3, 1.6, "doble"), (-1, 12.9, 32.4, -1.5, 1.35, 1.5, "director"), (-1, 13.6, 20.2, -2.3, 2.45, 1.6, "doble"))
def costados(s):
    for sx, x, m, z, r, h, t in TINAS: tina(s, sx * x, m, z, r, h, t, a=sx * (62 if m > 90 else 105), sx=sx)
    # plataforma ovalada de proa, con dos montajes pequeños, y la rectangular entre las dos tinas
    for sx, m0, m1, xo, z in ((1, 160.6, 164.9, 13.8, -1.9), (1, 140.9, 145.3, 15.0, -1.5), (-1, 161.4, 165.6, 13.0, -1.9)):
        xi = tabla(MURO, m0) - .2; k = .9; P = [(xi, m0), (xo - k, m0), (xo, m0 + k), (xo, m1 - k), (xo - k, m1), (xi, m1)]; c = V(sx * (xi + xo) / 2, (m0 + m1) / 2, z - .7); G = lambda p, zz, q=0: V(sx * (p[0] - q * (1 if p[0] > xi else 0)), p[1] + (q if p[1] < (m0 + m1) / 2 else -q) * .8, zz)
        for a, b in zip(P, P[1:]): s.face([G(a, z - 1.5), G(b, z - 1.5), G(b, z), G(a, z)], "tina", c); w = [G(a, z - 1.2, .13), G(b, z - 1.2, .13), G(b, z, .13), G(a, z, .13)]; u = tuple(sum(p[i] for p in w) / 4 for i in range(3)); s.face(w, "dentro", tuple(2 * u[i] - c[i] for i in range(3))); s.face([G(a, z), G(b, z), G(b, z, .13), G(a, z, .13)], "tina_top", (0, c[1], -900))
        s.face([G(p, z - 1.2) for p in P], "suelo", (0, c[1], -900)); s.face([G(p, z - 1.5) for p in P], "under", (0, c[1], 9999))
        if m0 > 150: [cañon(s, sx * (xo - 1.5), m, z - 1.2, "director", sx * 60) for m in (m0 + 1.2, m1 - 1.2)]
        else: s.prism((xo - 2.3) * M, (xo - 1.0) * M, Y(144.4), Y(143.0), (FD + z - 1.2) * M, (FD + z + .5) * M, "gris2")
    # pasarelas con barandilla bajo el canto de la cubierta; en el ensanche cuelgan mas afuera
    for sx, m0, m1, xo, z in ((1, 12.0, 116.0, 12.5, -2.2), (1, 119.8, 135.6, 15.3, -2.2), (1, 148.0, 166.5, 12.2, -2.2), (-1, 12.0, 77.5, 12.5, -2.2), (-1, 133.0, 166.5, 12.3, -2.2)):
        n = max(1, round((m1 - m0) / 34))
        for i in range(n):
            a, b = m0 + (m1 - m0) * i / n, m0 + (m1 - m0) * (i + 1) / n; c = (0, Y((a + b) / 2), (FD + z - .1) * M); xi = 9.6 if m0 < 145 else 9.2
            s.face([V(sx * xi, a, z), V(sx * xo, a, z), V(sx * xo, b, z), V(sx * xi, b, z)], "pasarela", (0, c[1], -900), chart="pas%d_%d" % (sx, m0)); s.face([V(sx * xi, a, z - .2), V(sx * xo, a, z - .2), V(sx * xo, b, z - .2), V(sx * xi, b, z - .2)], "under", (0, c[1], 9999))
            s.face([V(sx * xo, a, z - .2), V(sx * xo, b, z - .2), V(sx * xo, b, z), V(sx * xo, a, z)], "super", c)
        for m in (m0, m1): s.face([V(sx * 9.6, m, z - .2), V(sx * xo, m, z - .2), V(sx * xo, m, z), V(sx * 9.6, m, z)], "super", V(0, (m0 + m1) / 2, z))
        libre = sorted((max(m0, m - r * .9), min(m1, m + r * .9)) for q, x, m, _, r, _, _ in TINAS if q == sx and m0 < m < m1); a = m0
        for u, v in libre + [(m1, m1)]:
            if u - a > 1.5: baranda(s, [V(sx * (xo - .1), a, z), V(sx * (xo - .1), u, z)], 1.0 * M)
            a = max(a, v)
        m = m0 + 2.2
        while m < m1 - 1: cinta(s, C(sx * 10.0, m, FD + z - 2.0), V(sx * (xo - .3), m, z - .2), .1 * M, "super"); m += 6.4
    # balsas: bidones blancos, naranjas y los del ensanche de babor
    for sx, x, z, L in ((1, 14.75, -1.35, [118.3 + 1.75 * i for i in range(10)]), (1, 12.55, -1.15, [157.9, 104.9, 103.3, 95.4, 93.8, 90.0, 88.4, 79.6, 78.0, 74.4, 72.8, 65.6, 64.0]), (-1, 12.5, -1.15, [134.6, 149.8, 151.4, 75.6, 74.0, 72.4, 68.6, 67.0, 52.0, 50.4, 48.8, 45.4, 43.8, 40.0, 38.4, 27.6, 26.0])):
        for m in L: s.cylinder(V(sx * x, m + .74, z), V(sx * x, m - .74, z), .42 * M, "bidon_b", seg=8); s.face([(p[0], p[1] - 1.48 * M, p[2]) for p in s.faces[-1]["pts"]], "bidon_b", V(sx * x, m, z))
    for m in (55.5, 49.7, 45.7, 38.7):
        P = [(-.75, -.5), (-.5, -.8), (.5, -.8), (.75, -.5), (.75, .5), (.5, .8), (-.5, .8), (-.75, .5)]; c = V(12.9, m, -1.7)
        for a, b in zip(P, P[1:] + P[:1]): s.face([V(12.9 + a[0], m - 1.3, -1.7 + a[1]), V(12.9 + b[0], m - 1.3, -1.7 + b[1]), V(12.9 + b[0], m + 1.3, -1.7 + b[1]), V(12.9 + a[0], m + 1.3, -1.7 + a[1])], "naranja", c)
        for q in (-1.3, 1.3): s.face([V(12.9 + x, m + q, -1.7 + z) for x, z in P], "naranja", c)
    G = lambda sx, xi, xo, m0, m1, z0, z1, k="galeria": s.prism(min(sx * xi, sx * xo) * M, max(sx * xi, sx * xo) * M, Y(m1), Y(m0), (FD + z0) * M, (FD + z1) * M, k, bottom=True)
    for sx in (1, -1):
        G(sx, 9.0, 12.5, 6.6, 12.2, -2.5, -1.0); G(sx, 9.0, 12.7, 12.2, 18.6, -2.9, -.7); G(sx, 9.6, 12.7, 24.4, 28.7, -2.7, -.7); G(sx, 9.6, 12.7, 32.0, 35.4, -2.9, -.9)
        G(sx, 8.6, 11.5 if sx > 0 else 11.0, 167.3, 171.6, -2.2, -1.1)
    rnd = random.Random(9)
    for sx, m0, m1, x in ((1, 36, 115, 11.9), (1, 149, 160, 11.7), (-1, 36, 77, 11.9), (-1, 149, 161, 11.7), (1, 120, 135, 14.3), (-1, 134, 137, 11.7)):      # taquillas, devanaderas y cajas de municion
        m = m0
        while m < m1:
            a, h = rnd.uniform(.3, .8), rnd.uniform(.7, 1.25)
            if not any(q == sx and abs(t - m) < r + a for q, _, t, _, r, _, _ in TINAS): s.obox(V(sx * (x + rnd.uniform(-.3, .2)), m, -2.2 + h / 2), (.28 * M, a * M, h / 2 * M), rnd.choice(("gris2", "super", "super", "claro", "dark", "gris2", "super", "claro", "rojo")))
            m += a * 2 + rnd.uniform(.7, 3.2)
    # botes, antenas de latigo abatidas, pluma de carga y portillos de descarga
    for sx, m in ((1, 31.2), (-1, 28.2)):
        s.boat(C(sx * 11.9, m, FD - 6.0), 9.2 * M, 2.6 * M, 1.2 * M, "bote")
        for q in (-3.1, 3.1): cinta(s, C(sx * 10.0, m + q, FD - 2.6), C(sx * 12.3, m + q, FD - 2.9), .16 * M, "super"); cinta(s, C(sx * 11.9, m + q, FD - 2.9), C(sx * 11.9, m + q, FD - 4.8), .05 * M, "dark")
    for m in (114.2, 110.9, 105.8, 86.6, 76.4, 66.2): cinta(s, V(12.6, m, -1.5), V(20.2, m + .5, -4.4), .05 * M, "claro"); s.obox(V(12.9, m, -1.6), (.2 * M, .2 * M, .2 * M), "rojo")
    for d in (-1, 1): s.face([(11.0 * M + d * .5, Y(m), z * M) for m, z in ((75.0, 6.3), (86.0, 6.3), (86.0, 7.3), (75.0, 7.3))], "red", (11.0 * M - d, Y(80), 28), chart="escala_%d" % d)
    for m in (35.5, 52.5, 71.0): cinta(s, V(-12.4, m, -1.2), V(-12.4, m, 5.6 if m % 2 else 3.6), .045 * M, "claro")

def popa(s):
    s.face([C(7.7, 12.9, zm(13)), C(-7.7, 12.9, zm(13)), C(-7.7, 12.9, FD - T), C(7.7, 12.9, FD - T)], "interior", (0, Y(60), 40))
    # tina grande de popa, que vuela sobre el espejo, y la pequeña, mas alta
    tina(s, 0, 2.95, -7.1, 2.75, 1.4, "funda", a=180, piso=-8.0, seg=16); tronco(s, C(0, 5.0, 4.5), C(0, 3.4, 5.6), .9 * M, 1.7 * M, "remate", 12)
    s.cylinder(C(-.5, 8.6, zm(9)), C(-.5, 8.6, 9.8), 1.5 * M, "super", seg=12); tina(s, -.5, 8.6, -3.0, 1.75, 1.7, "director", a=180)
    for x in (4.9, -4.9): s.cylinder(C(x, 5.9, zm(6)), C(x, 5.9, FD - T), .16 * M, "super", seg=6); s.cylinder(C(x * .8, 9.5, zm(9)), C(x * .8, 9.5, zm(9) + .9), .45 * M, "dark", seg=8)
    for sx in (1, -1): baranda(s, [C(sx * (tabla(CUB, m) - .12), m, zm(m)) for m in (12.0, 9.0, 7.0, 5.6)], 1.0 * M)
    # bajo el agua: ejes, helices y timon
    for x, m in ((2.3, 21), (-2.3, 21), (5.2, 31), (-5.2, 31)):
        s.cylinder(C(x, m + 22, -4.9), C(x, m, -5.2), .24 * M, "viva", seg=6); s.cylinder(C(x, m + .5, -5.2), C(x, m - .9, -5.2), .5 * M, "bronce", seg=8); s.prism((x - .1) * M, (x + .1) * M, Y(m + 2.0), Y(m + 1.1), -5.0 * M, -2.6 * M, "viva")
        for k in range(4):
            a = math.pi * k / 2 + .4; u, w = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a)); q = lambda r, t, d: C(x + u[0] * r + w[0] * t, m + d, -5.2 + u[1] * r + w[1] * t)
            for l in (-30, 30): s.face([(p[0], p[1] + l * .004, p[2]) for p in (q(.4, -.25, .1), q(1.2, -.75, .3), q(1.75, -.2, .1), q(1.75, .3, -.1), q(1.2, .75, -.3), q(.4, .25, -.1))], "bronce", C(x, m + l, -5.2))
    s.prism(-.25 * M, .25 * M, Y(16.5), Y(11.2), -6.6 * M, -1.6 * M, "viva", bottom=True)

# ----------------------------------------------------------------------------- isla, chimeneas y palos
PI = ((-15.3, 118.6), (-10.1, 118.6), (-10.1, 126.0), (-11.4, 127.5), (-13.9, 127.5), (-15.3, 126.2))           # base de la isla
PP = ((-15.6, 118.2), (-9.9, 118.2), (-9.9, 121.3), (-9.1, 121.5), (-9.1, 125.3), (-10.4, 127.7), (-12.0, 128.6), (-14.2, 128.6), (-15.6, 127.4))      # puente
def bloque(s, P, z0, z1, kinds, top="isla_top", bottom=False, k=1.0):
    cx, cy = sum(p[0] for p in P) / len(P), sum(p[1] for p in P) / len(P); c = V(cx, cy, (z0 + z1) / 2); q = [(cx + (x - cx) * k, cy + (m - cy) * k) for x, m in P]
    for i in range(len(P)): j = (i + 1) % len(P); s.face([V(*P[i], z0), V(*P[j], z0), V(*q[j], z1), V(*q[i], z1)], kinds if isinstance(kinds, str) else kinds.get(i, kinds["*"]), c)
    if top: s.face([V(*p, z1) for p in q], top, c)
    if bottom: s.face([V(*p, z0) for p in P], "under", c)

def malla(s, c, W, H, yaw, cal=.35, kind="malla", n=5, pitch=0.0):
    """Reflector de rejilla curvo: c en metros sobre la cubierta; yaw 0 mira a proa."""
    a = math.radians(yaw); d = (math.sin(a), math.cos(a)); t = (math.cos(a), -math.sin(a)); G = []
    for i in range(n + 1):
        u = -1 + 2 * i / n; f = cal * u * u * W / 2; h = H / 2 * math.sqrt(max(.12, 1 - .72 * u * u)); G.append([V(c[0] + t[0] * u * W / 2 + d[0] * (f + pitch * k), c[1] + t[1] * u * W / 2 + d[1] * (f + pitch * k), c[2] + k * h) for k in (-1, 0, 1)])
    q = V(c[0] + d[0] * 9, c[1] + d[1] * 9, c[2]); r = V(c[0] - d[0] * 9, c[1] - d[1] * 9, c[2]); s.ncyl += 1
    for A, B in zip(G, G[1:]):
        for j in (0, 1): s.face([A[j], B[j], B[j + 1], A[j + 1]], kind, r, chart="malla%d" % s.ncyl); s.face([A[j], B[j], B[j + 1], A[j + 1]], kind, q, chart="mallb%d" % s.ncyl)
    for k in (0, 1, 2): [cinta(s, A[k], B[k], .05 * M, "mastil") for A, B in zip(G, G[1:])]

def lenteja(s, c, a, b, h, N=10):
    """Radomo aplastado y alargado."""
    R = [[(c[0] + a * math.cos(u) * math.cos(2 * math.pi * k / N), c[1] + b * math.cos(u) * math.sin(2 * math.pi * k / N), c[2] + h * math.sin(u)) for k in range(N)] for u in (-1.1, -.4, .4, 1.1)]
    for A, B in zip(R, R[1:]):
        for k in range(N): s.face([A[k], A[(k + 1) % N], B[(k + 1) % N], B[k]], "radome", c)
    s.face(R[-1], "radome", c); s.face(R[0], "radome", c)

def malla2(s, c, W, H, yaw, n=6):
    """Reflector de rejilla alto y estrecho, curvo de arriba abajo."""
    a = math.radians(yaw); d = (math.sin(a), math.cos(a)); t = (math.cos(a), -math.sin(a)); G = []
    for i in range(n + 1):
        u = -1 + 2 * i / n; f = .30 * u * u * H / 2; w = W / 2 * math.sqrt(max(.2, 1 - .7 * u * u)); G.append([V(c[0] + t[0] * k * w + d[0] * f, c[1] + t[1] * k * w + d[1] * f, c[2] + u * H / 2) for k in (-1, 1)])
    s.ncyl += 1
    for A, B in zip(G, G[1:]):
        for l in (-9, 9): s.face([A[0], A[1], B[1], B[0]], "malla", V(c[0] + d[0] * l, c[1] + d[1] * l, c[2]), chart="malla%d_%d" % (s.ncyl, l))
    for k in (0, 1): [cinta(s, A[k], B[k], .05 * M, "mastil") for A, B in zip(G, G[1:])]

def isla(s):
    B = lambda x0, x1, m0, m1, z0, z1, k="isla", **a: s.prism(x0 * M, x1 * M, Y(m1), Y(m0), (FD + z0) * M, (FD + z1) * M, k, **a)
    viga = lambda a, b, g=.10, k="isla", n=4: s.cylinder(V(*a), V(*b), g * M, k, seg=n)
    def R(P, h=1.0): baranda(s, [V(*p) for p in P], h * M)
    # soporte de la isla hasta el costado
    P = [(-10.0, 7.6), (-10.0, FD), (-15.3, FD), (-15.3, FD - 2.0)]
    for m, d in ((118.6, 1), (127.5, -1)): s.face([C(x, m, z) for x, z in P], "isla", C(-12, m + d, 12))
    s.face([C(-15.3, 118.6, FD - 2.0), C(-15.3, 127.5, FD - 2.0), C(-15.3, 127.5, FD), C(-15.3, 118.6, FD)], "isla", C(0, 123, FD)); s.face([C(-10.0, 118.6, 7.6), C(-10.0, 127.5, 7.6), C(-15.3, 127.5, FD - 2.0), C(-15.3, 118.6, FD - 2.0)], "under", C(-10, 123, 20))
    bloque(s, PI, 0, 3.3, {1: "lado_b", "*": "isla"}, None)
    bloque(s, PP, 3.0, 6.5, {3: "ala", 1: "ala2", 4: "frente", 5: "frente", 6: "frente", 7: "frente", "*": "isla"}, "isla_top", True)
    # puente alto: brazola clara y toldos oscuros alrededor
    Q = PP[2:] ; c = V(-12.6, 124, 7)
    for a, b in zip(Q, Q[1:]):
        s.face([V(*a, 6.5), V(*b, 6.5), V(*b, 7.75), V(*a, 7.75)], "toldo", c); w = [V(x + (-12.6 - x) * .03, m + (124 - m) * .03, z) for x, m, z in ((*a, 6.5), (*b, 6.5), (*b, 7.75), (*a, 7.75))]; u = tuple(sum(p[i] for p in w) / 4 for i in range(3)); s.face(w, "toldo", tuple(2 * u[i] - c[i] for i in range(3)))
    for a, b in zip(PP[1:], PP[2:]): s.face([V(x - (-12.6 - x) * .02, m - (124 - m) * .02, z) for x, m, z in ((*a, 6.35), (*b, 6.35), (*b, 6.62), (*a, 6.62))], "claro", c)
    # caseta de gobierno con su techo claro, que vuela hacia proa, y la del director detras
    bloque(s, ((-14.0, 125.4), (-10.9, 125.4), (-10.9, 127.6), (-14.0, 127.6)), 6.5, 8.75, {"*": "caseta2"}, None); bloque(s, ((-14.6, 125.0), (-10.2, 125.0), (-10.2, 127.4), (-11.3, 128.5), (-13.8, 128.5), (-14.6, 127.6)), 8.75, 9.0, "claro", "claro", True)
    B(-13.9, -11.9, 121.5, 123.6, 6.5, 9.4, inset_y=.1); B(-14.0, -11.8, 121.3, 123.8, 9.4, 9.55, "claro"); s.obox(V(-10.1, 123.8, 7.9), (.32 * M, .32 * M, .5 * M), "claro"); s.cylinder(V(-9.9, 126.1, 7.75), V(-9.9, 126.1, 8.5), .25 * M, "claro", seg=6)
    for x, m in ((-14.7, 122.0), (-14.6, 124.6)): s.cylinder(V(x, m, 6.5), V(x, m, 8.1), .28 * M, "dark", seg=6)
    # popa de la isla: cubiertas abiertas con barandilla, equipos oscuros y proyectores
    for z in (3.3, 4.9): B(-15.6, -9.9, 116.4, 118.3, z - .15, z, "isla", bottom=True); R([(-9.95, 118.2, z), (-9.95, 116.5, z), (-15.5, 116.5, z), (-15.5, 118.2, z)])
    for x in (-10.2, -15.3): viga((x, 116.7, 0), (x, 116.7, 4.9), .12)
    for x, m, z in ((-10.5, 117.2, 4.2), (-10.6, 117.3, 5.9), (-14.6, 117.2, 5.9)): s.cylinder(V(x, m, z), V(x + .5, m - .5, z), .42 * M, "dark", seg=8)
    for x0, x1, m0, m1, z0, z1 in ((-13.6, -11.6, 116.9, 118.3, 3.3, 4.6), (-14.9, -13.2, 118.4, 120.3, 6.5, 7.9), (-11.3, -10.2, 118.5, 119.7, 6.5, 7.5)): B(x0, x1, m0, m1, z0, z1, "gris2")
    R([(-9.95, 121.2, 6.5), (-9.95, 118.3, 6.5), (-15.5, 118.3, 6.5), (-15.5, 121.0, 6.5)])
    for m in (120.0, 121.4): viga((-10.0, m, 0), (-10.0, m, 3.3), .14)
    # grua: tambor, poste y pluma de celosia hacia estribor
    gx, gm = -12.4, 130.0; s.cylinder(V(gx, gm, -2.2), V(gx, gm, 2.0), 1.4 * M, "isla", seg=14); s.cylinder(V(gx, gm, 1.99), V(gx, gm, 2.05), 1.2 * M, "dark", seg=12); s.cylinder(V(gx + .5, gm, 2.0), V(gx + .5, gm, 5.8), .3 * M, "isla", seg=8); s.obox(V(gx - .9, gm + .2, 2.7), (.5 * M, .6 * M, .7 * M), "dark")
    a, b = (gx - 1.0, gm + .3, 2.3), (-22.5, 131.0, 9.3); pz = lambda u, w, h: tuple(a[i] + (b[i] - a[i]) * u + (0, w * (1 - .75 * u), h * (1 - .75 * u))[i] for i in range(3)); N = 7
    for w, h in ((-.6, 0), (.6, 0), (-.45, .95), (.45, .95)): cinta(s, V(*pz(0, w, h)), V(*pz(1, w, h)), .11 * M, "claro")
    for i in range(N):
        for w in (-1, 1): cinta(s, V(*pz(i / N, .6 * w, 0)), V(*pz((i + 1) / N, .45 * w, .95)), .06 * M, "claro"); cinta(s, V(*pz((i + 1) / N, .6 * w, 0)), V(*pz((i + 1) / N, .45 * w, .95)), .05 * M, "claro")
        cinta(s, V(*pz(i / N, -.6, 0)), V(*pz((i + 1) / N, .6, 0)), .05 * M, "claro")
    cinta(s, V(gx + .5, gm, 5.7), V(*b), .05 * M, "claro"); cinta(s, V(*b), V(b[0], b[1], 7.0), .04 * M, "dark"); s.cylinder(V(b[0], b[1], 7.2), V(b[0], b[1], 6.1), .22 * M, "claro", seg=6)
    # palo: tripode claro hasta 14 m y palo oscuro hasta arriba
    px, pm = -10.9, 120.4; viga((px, pm, 6.5), (px, pm, 16.4), .38, "mastil", 10); viga((px, pm, 16.4), (px, pm, 20.0), .28, "mastil", 8); viga((px, pm, 20.0), (px, pm, 24.9), .14, "mastil", 6)
    for x in (-13.6, -11.4): viga((x, 127.2, 9.0), (px, pm + .9, 14.0), .13, "claro", 6)
    viga((-12.9, 124.4, 10.8), (-11.3, 124.4, 10.8), .08, "claro"); viga((px - .9, pm + .2, 6.5), (px - .2, pm + .5, 14.0), .2, "claro", 6)
    plat = lambda x0, x1, m0, m1, z, k="mastil": B(x0, x1, m0, m1, z, z + .16, k, bottom=True)
    plat(px - .7, px + .7, pm, 124.6, 14.05); viga((px, pm + .2, 12.6), (px, 123.4, 14.05), .1, "mastil"); s.cylinder(V(px, 123.6, 14.2), V(px, 123.6, 15.3), .74 * M, "radome", seg=14); s.face(s.faces[-1]["pts"], "radome", V(px, 123.6, 14))            # tambor blanco
    plat(px - .6, px + .6, 115.9, 125.4, 16.3); viga((px, 117.2, 15.3), (px, 119.9, 14.4), .08, "mastil"); lenteja(s, V(px, 117.0, 16.95), .6 * M, 1.7 * M, .36 * M); viga((px, 117.0, 16.4), (px, 117.0, 16.7), .2, "mastil")
    viga((px - 3.3, pm, 16.2), (px + 3.3, pm, 16.2), .09, "mastil"); viga((px - 2.7, pm, 22.6), (px + 2.7, pm, 22.6), .06, "mastil")
    viga((px, 123.5, 16.4), (px, 123.5, 17.0), .22, "mastil"); malla(s, (px - .2, 123.9, 18.1), 3.6, 2.3, 55); viga((px, 123.5, 17.0), (px - .9, 123.9, 18.1), .1, "mastil")
    plat(px - .5, px + .5, 117.6, 123.2, 19.8); viga((px, 118.3, 19.95), (px, 118.3, 20.7), .1, "mastil"); s.obox(V(px, 118.3, 20.8), (1.2 * M, .12 * M, .12 * M), "dark", yaw=35)
    for m, w in ((122.5, 1), (118.3, -1)):                              # bocinas claras a los dos lados de la cruceta
        for x in (-1.2, -.4, .4, 1.2): s.obox(V(px + x, m + w * .4, 19.4), (.2 * M, .5 * M, .24 * M), "claro", yaw=12 * x)
    viga((px, 122.6, 19.9), (px, 122.6, 21.0), .09, "mastil"); malla(s, (px, 122.9, 21.2), 2.2, 1.1, 0, n=3)
    s.cylinder(V(px, pm, 24.9), V(px, pm, 25.6), .72 * M, "radome", seg=12); s.cylinder(V(px, pm, 24.3), V(px, pm, 24.9), .4 * M, "mastil", seg=8)
    # antena grande de rejilla, a popa del palo, sobre su plataforma con tornapuntas
    plat(px - 1.5, px + 1.5, 114.9, 119.9, 8.1); R([(px - 1.4, 119.4, 8.26), (px - 1.4, 115.0, 8.26), (px + 1.4, 115.0, 8.26), (px + 1.4, 119.4, 8.26)], .9)
    for x in (-1.3, 1.3): viga((px + x, 115.4, 8.1), (px + x * .2, 119.9, 6.6), .09, "mastil")
    s.cylinder(V(px, 116.9, 8.2), V(px, 116.9, 9.4), .42 * M, "mastil", seg=8); malla2(s, (px - .5, 116.8, 10.2), 2.2, 3.7, 92); cinta(s, V(px, 116.9, 9.3), V(px + 1.3, 116.8, 10.2), .08 * M, "mastil")
    # chimeneas: salen del costado, suben por fuera de la cubierta y acaban en un tejadillo negro
    for m0, m1, x0, x1, xb in ((105.2, 108.7, -17.0, -15.0, -13.6), (79.8, 82.5, -17.6, -15.6, -11.6)):
        c = V((x0 + x1) / 2, (m0 + m1) / 2, 1); q = lambda x, m, z: V(x, m, z)
        for m in (m0, m1): s.face([q(x0, m, -3.2), q(xb, m, -3.2), q(xb, m, 0), q(x1, m, 3.0), q(x1, m, 3.5), q(x0, m, 3.5)], "chim", c)
        for P in (((x0, -3.2), (x0, 3.5)), ((xb, -3.2), (xb, 0)), ((xb, 0), (x1, 3.0)), ((x1, 3.0), (x1, 3.5))): s.face([q(P[0][0], m0, P[0][1]), q(P[0][0], m1, P[0][1]), q(P[1][0], m1, P[1][1]), q(P[1][0], m0, P[1][1])], "chim", q((x0 + xb) / 2, c[1] and (m0 + m1) / 2, 0))
        bloque(s, ((x0 - .2, m0 - .2), (x1 + .2, m0 - .2), (x1 + .2, m1 + .2), (x0 - .2, m1 + .2)), 3.5, 3.95, "tope", "tope", True)
        P = [(-10.0, FD - 5.9), (-10.0, FD - 2.0), (xb, FD - 1.4), (xb, FD - 3.2), (x0, FD - 3.2)]; c = C(-13, (m0 + m1) / 2, FD - 3.4)
        for m in (m0, m1): s.face([C(x, m, z) for x, z in P], "chim", c)
        s.face([C(-10.0, m0, FD - 5.9), C(-10.0, m1, FD - 5.9), C(x0, m1, FD - 3.2), C(x0, m0, FD - 3.2)], "under", (c[0], c[1], 9999)); s.face([C(-10.0, m0, FD - 2.0), C(-10.0, m1, FD - 2.0), C(xb, m1, FD - 1.4), C(xb, m0, FD - 1.4)], "chim", (c[0], c[1], -900))
        for m in (m0 + .4, m1 - .4): viga((-10.0, m, -7.2), (x0 + .4, m, -3.3), .16)
    s.cylinder(V(-15.4, 109.4, -.5), V(-15.4, 109.4, 4.4), .24 * M, "tope", seg=6); s.cylinder(V(-15.4, 109.5, 4.4), V(-15.4, 108.7, 4.7), .28 * M, "tope", seg=6)
    B(-16.6, -16.4, 83.2, 90.5, -.9, .7, "chim"); B(-13.9, -13.7, 99.0, 104.0, -.9, .5, "chim")
    # entre chimeneas: cubierta auxiliar con botes de humo y mangueras
    s.face([V(-10.9, 83.0, -.9), V(-13.9, 83.0, -.9), V(-13.9, 104.8, -.9), V(-10.9, 104.8, -.9)], "pasarela", (0, 0, -900)); s.face([V(-10.9, 83.0, -1.1), V(-13.9, 83.0, -1.1), V(-13.9, 104.8, -1.1), V(-10.9, 104.8, -1.1)], "under", (0, 0, 9999)); R([(-13.8, 83.1, -.9), (-13.8, 104.7, -.9)])
    for m in (86.0, 91.0, 101.0): viga((-10.0, m, -4.0), (-13.6, m, -1.1), .13)
    s.face([V(-10.9, 109.4, -.5), V(-15.0, 109.4, -.5), V(-15.0, 118.3, -.5), V(-10.9, 118.3, -.5)], "pasarela", (0, 0, -900)); s.face([V(-10.9, 109.4, -.7), V(-15.0, 109.4, -.7), V(-15.0, 118.3, -.7), V(-10.9, 118.3, -.7)], "under", (0, 0, 9999)); R([(-14.9, 109.5, -.5), (-14.9, 118.2, -.5)])
    for m in (110.5, 116.5): viga((-10.0, m, -4.2), (-14.6, m, -.8), .14)
    for m in (111.6, 113.4, 115.0): B(-14.3, -12.9, m - .5, m + .5, -.5, .6, "gris2")
    # palo de popa, negro
    qx, qm = -15.75, 96.0; viga((qx, qm, -3.2), (qx, qm, 9.0), .36, "negro", 10); viga((qx, qm, 9.0), (qx, qm, 13.6), .26, "negro", 8); viga((qx, qm, 13.6), (qx, qm, 19.0), .10, "negro", 5); viga((-10.0, qm, -4.9), (qx, qm, -3.1), .3, "isla", 6); viga((-11.5, qm, -1.0), (qx, qm, -1.0), .16, "negro")
    for z, a, b in ((4.9, 92.0, 100.0), (9.0, 91.6, 99.7)):
        B(qx - .28, qx + .28, a, b, z, z + .2, "negro", bottom=True)
        for m in (a, b): viga((qx, m + (.6 if m < qm else -.6), z), (qx, qm, z - 1.3), .09, "negro")
    for m, z in ((92.3, 5.1), (99.7, 5.1), (92.0, 9.2)): s.cylinder(V(qx, m, z), V(qx, m, z + 1.35), .42 * M, "negro", seg=8); s.dome(V(qx, m, z + 1.35), .42 * M, "negro", seg=8, rings=2)
    for z, w in ((13.5, 2.9), (11.6, 1.2), (17.6, 1.1)):
        viga((qx, qm - w, z), (qx, qm + w, z), .06, "negro"); viga((qx - w * .8, qm, z), (qx + w * .8, qm, z), .06, "negro")
        if w > 2: [viga((qx + x, qm + m, z - .5), (qx + x, qm + m, z + 1.0), .035, "negro", 3) for x, m in ((0, -w), (0, w), (-w * .8, 0), (w * .8, 0), (0, -w * .5), (0, w * .5))]
    # banderas: una en cada palo, a popa
    for x, m, z in ((px, pm - 1.1, 22.9), (qx, qm - .9, 17.3)):
        for sx in (1, -1): s.face([(x * M + sx * .12, *V(0, a, b)[1:]) for a, b in ((m, z), (m - 1.9, z), (m - 1.9, z + 1.25), (m, z + 1.25))], "flag", (x * M - sx, *V(0, m, z + .7)[1:]), chart="bandera%d_%d" % (sx, m))
        viga((x, m + (1.1 if x > -12 else .9), z + 1.3), (x, m - .1, z + 1.3), .05, "mastil", 3)
    viga((-16.4, 104.2, 3.9), (-16.4, 104.2, 9.4), .05, "dark", 3); viga((-16.6, 83.4, 0), (-16.6, 83.4, 8.6), .05, "dark", 3)
    # tractores amarillos junto a la isla, como en las tres fotos
    for x, m, g in ((-8.0, 123.6, 8), (-8.2, 119.6, -14)): s.obox(V(x, m, .55), (.85 * M, 1.6 * M, .35 * M), "amarillo", yaw=g); s.obox(V(x, m - .3, 1.05), (.6 * M, .6 * M, .22 * M), "amarillo", yaw=g)
    B(-10.0, -9.3, 125.0, 126.6, 0, 1.3, "rojo")

def build():
    s = sg.Ship(); CASCO.clear(); casco(s); cubierta(s); proa(s); costados(s); popa(s); isla(s)
    for f in s.faces:                       # mas resolucion para las ventanas y los numerales
        if f["kind"] in ("frente", "ala", "ala2", "lado_b", "caseta2") or f["chart"] == "espejo": f["esc"] = 2.4
    return s

# ----------------------------------------------------------------------------- pintura
PLAIN = set(); GRIME = .9
GRIS = (166, 172, 163)                     # gris de la Armada en los ochenta (el mismo tono verdoso de la F-75)
COLOURS = {k: GRIS for k in ("hull_s", "hull_p", "hull_top", "super", "isla", "tina", "caseta", "caseta2", "ala", "ala2", "frente", "lado_b", "chim", "galeria")}
COLOURS |= {k + "_top": (172, 177, 169) for k in ("super", "isla", "tina", "caseta", "chim", "caseta2", "galeria")}
COLOURS |= {"fdeck": (100, 94, 89), "fd_edge": (132, 136, 129), "labio": (196, 194, 185), "under": (78, 82, 79), "espejo": GRIS, "repisa": (66, 64, 59), "castillo": (104, 98, 92), "interior": (48, 51, 52), "pasarela": (88, 91, 87), "puentecillo": (150, 155, 147), "puentecillo_top": (112, 110, 103), "suelo": (98, 97, 92), "dentro": (148, 153, 145), "dentro2": (104, 109, 104), "oxido": (150, 112, 82),
            "gris2": (126, 131, 124), "gris2_top": (138, 143, 135), "claro": (186, 190, 180), "claro_top": (192, 195, 186), "bidon": (206, 178, 150), "bidon_b": (212, 212, 204), "naranja": (204, 74, 42), "rojo": (176, 44, 40), "rojo_top": (176, 44, 40), "amarillo": (222, 156, 36), "amarillo_top": (226, 164, 46),
            "toldo": (84, 86, 82), "tope": (30, 31, 32), "tope_top": (30, 31, 32), "negro": (34, 36, 39), "negro_top": (34, 36, 39), "mastil": (98, 101, 96), "mastil_top": (98, 101, 96), "malla": (88, 92, 88), "radome": (222, 222, 214), "radome_top": (222, 222, 214), "viva": (118, 44, 38), "viva_top": (118, 44, 38), "bronce": (168, 138, 78),
            "ancla": (168, 172, 164), "ancla_top": (168, 172, 164), "hueco": (24, 25, 27), "bote": (186, 189, 180), "bote_top": (112, 112, 104), "remate": (150, 155, 147), "red": (118, 122, 115), "rail": (164, 168, 160)}

E1, E2 = (-5.9, 7.2, 119.5, 133.0), (-6.7, 6.7, 34.8, 47.0)                                      # ascensores (x0, x1, popa, proa)
TOMAS = ((149.4, -2.7, 6.4, 1.9, 5.2), (116.5, -2.7, 12.3, 6.4, 7.2), (87.2, -2.9, 11.6, 6.2, 7.2), (58.8, -8.4, 10.5, -.8, 7.2), (28.0, -8.7, 10.3, -1.3, 7.0))      # puntos de toma: m, extremos de la linea, vertice de la flecha y largo del brazo
def extra(img, d, charts, density, to_px):
    WIN, NEG, ROJ = (26, 30, 33, 255), (26, 27, 29, 255), (118, 44, 38, 255); fuente = lambda h: ImageFont.truetype(sg.FONT, max(6, int(h)))
    for c in charts:                                                # obra viva y franja negra
        if c["key"] not in ("hull_s", "hull_p", "espejo", "quilla"): continue
        for f in c["faces"]:
            zs = [p[2] for p in f["pts"]]
            if max(zs) <= .02: d.polygon([to_px(c, p) for p in f["pts"]], fill=ROJ)
            elif max(zs) <= BOOT * M + .02: d.polygon([to_px(c, p) for p in f["pts"]], fill=NEG)
    for key, sx in (("hull_s", 1), ("hull_p", -1)):
        c = sg.chart(charts, key); rnd = random.Random(5 + sx); q = lambda m, z: to_px(c, (sx * 40, Y(m), z * M)); w = max(1, int(density * .8))
        def caja(a, b, z0, z1, col): u, v = q(a, z0), q(b, z1); d.rectangle((min(u[0], v[0]), min(u[1], v[1]), max(u[0], v[0]), max(u[1], v[1])), fill=col)
        # sombra bajo la cubierta de vuelo, tuberias, puertas y equipos de la banda alta
        caja(13, 166, 13.0, 13.6, (112, 117, 110, 255)); m = 14.0
        while m < 166:
            k = rnd.random(); g = rnd.uniform(.5, 1.5)
            if k < .24: caja(m, m + .8, 9.0, 11.0, (70, 74, 71, 255))
            elif k < .46: caja(m, m + .12, 8.4, 13.4, (112, 117, 111, 255)); caja(m + .5, m + .62, 8.4, 13.4, (112, 117, 111, 255))
            elif k < .62: caja(m, m + g, 11.8, 12.8, (118, 123, 116, 255))
            elif k < .72: caja(m, m + .55, 11.0, 11.8, (150, 52, 44, 255))
            m += g + rnd.uniform(1.2, 3.4)
        for a in range(46, 141, 2): g = .30 * min(1, (a - 44) / 12, (144 - a) / 8) + .06; d.polygon([q(a, zr(a) - .05), q(a + 2, zr(a + 2) - .05), q(a + 2, zr(a + 2) + 2 * g), q(a, zr(a) + 2 * g)], fill=(66, 63, 58, 255))
        d.polygon([q(168.6, 8.7), q(166.4, 8.7), q(166.4, 9.9), q(167.4, 9.9)], fill=WIN)                   # porta triangular de proa
        for m, z in ((92.0, 8.6), (88.6, 8.6), (54.0, 9.2)) if sx > 0 else ((70.0, 8.6), (52.0, 9.0)): caja(m, m + 1.5, z - .9, z + 1.3, WIN)
        if sx > 0: caja(36.6, 40.0, 8.3, 11.2, (30, 32, 34, 255)); caja(26.0, 36.4, 9.4, 11.6, (70, 73, 70, 255)); caja(42.4, 45.0, 10.3, 11.4, (38, 40, 42, 255))        # nicho del bote
        else: caja(37.0, 41.0, 8.3, 11.4, (30, 32, 34, 255)); caja(23.5, 33.0, 9.4, 11.6, (70, 73, 70, 255))
        a, b = q(5.9, 8.2), q(10.4, 10.4); d.rounded_rectangle((min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1])), radius=abs(a[1] - b[1]) * .48, fill=(22, 23, 25, 255))      # abertura ovalada de popa
        for i in range(28): m = 120 + i * 1.9; g = .16; caja(m - g, m + g, 9.0 - g + .012 * (m - 120), 9.0 + g + .012 * (m - 120), WIN) if rnd.random() < .6 else None
        for i in range(16): m = rnd.uniform(20, 176); g = .2; z = rnd.uniform(3.0, 5.2); caja(m - g, m + g, z - g, z + g, WIN)
        for i in range(60):                                          # regueros de oxido, finos
            m = rnd.uniform(12, 182); z = rnd.uniform(2.6, 6.0); h = rnd.uniform(.8, 3.4); g = rnd.uniform(.03, .09); caja(m - g, m + g, max(BOOT, z - h), z, tuple(int(GRIS[i] * .86 * (1 - f) + (112, 84, 58)[i] * f) for i in range(3)) + (255,)) if (f := rnd.uniform(.25, .6)) else None
    c = sg.chart(charts, "espejo"); d.text(to_px(c, (0, Y(4.4), 2.3 * M)), "R01", fill=(226, 228, 222, 255), font=fuente(1.65 * M * density * c["k"]), anchor="mm")
    for c in charts:
        for f in c["faces"]:
            k = f["kind"]; P = [to_px(c, p) for p in f["pts"]]; x0, x1, y0, y1 = min(p[0] for p in P), max(p[0] for p in P), min(p[1] for p in P), max(p[1] for p in P); mt = M * density * c["k"]
            if k in ("frente", "ala"):                                # dos filas de ventanas
                n = max(1, int((x1 - x0) / mt / .95)); paso = (x1 - x0) / n
                for z in (4.0, 5.75):
                    a, b = y0 + (6.5 - z - .32) * mt, y0 + (6.5 - z + .32) * mt
                    if k == "ala" and z < 5: continue
                    for i in range(n): d.rectangle((x0 + paso * (i + .17), a, x0 + paso * (i + .83), b), fill=WIN)
                d.line((x0, y0 + 1.75 * mt, x1, y0 + 1.75 * mt), fill=(120, 126, 118, 255), width=max(1, int(density)))
            elif k == "ala2": [d.rectangle((x0 + (x1 - x0) * u - .28 * mt, y0 + .5 * mt, x0 + (x1 - x0) * u + .28 * mt, y0 + 1.1 * mt), fill=WIN) for u in (.25, .7)]
            elif k == "caseta2": n = max(1, int((x1 - x0) / mt / 1.0)); [d.rectangle((x0 + (x1 - x0) * (i + .15) / n, y0 + .35 * mt, x0 + (x1 - x0) * (i + .85) / n, y0 + 1.05 * mt), fill=WIN) for i in range(n)]
            elif k == "lado_b":                                       # costado de babor de la isla: numeral, puertas y tubos
                u = lambda m, z: to_px(c, (f["pts"][0][0], Y(m), (FD + z) * M)); d.text(u(122.9, 1.75), "R01", fill=(232, 233, 226, 255), font=fuente(1.55 * mt), anchor="mm")
                for m in (120.6, 125.2): a, b = u(m - .42, .15), u(m + .42, 1.95); d.rectangle((min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1])), fill=(74, 79, 76, 255))
            elif k == "caseta" and y1 - y0 > mt: cx = (x0 + x1) / 2; d.rectangle((cx - .18 * mt, y0 + 1.1 * mt, cx + .18 * mt, y0 + 1.5 * mt), fill=WIN)
            elif k == "chim" and x1 - x0 > 2 * mt and y1 - y0 > 5 * mt: d.rectangle((x0, y0, x1, y0 + .5 * mt), fill=(58, 60, 58, 255)); [d.line((x0, y0 + z * mt, x1, y0 + z * mt), fill=(128, 134, 126, 255), width=1) for z in (2.2, 4.4)]
            elif k == "galeria" and x1 - x0 > 2.5 * mt and y1 - y0 > mt: n = max(2, int((x1 - x0) / mt / 1.7)); [d.rectangle((x0 + (x1 - x0) * (i + .5) / n - .2 * mt, y0 + .5 * mt, x0 + (x1 - x0) * (i + .5) / n + .2 * mt, y0 + .95 * mt), fill=WIN) for i in range(n)]
            elif k == "naranja" and x1 - x0 > 1.5 * mt and y1 - y0 > .7 * mt: d.rectangle((x0 + .5 * mt, (y0 + y1) / 2 - .16 * mt, x1 - .5 * mt, (y0 + y1) / 2 + .16 * mt), fill=(238, 222, 204, 255))
            elif k == "malla":                                       # rejilla del reflector
                for i in range(1, 4): u = i / 4; d.line((P[0][0] + (P[3][0] - P[0][0]) * u, P[0][1] + (P[3][1] - P[0][1]) * u, P[1][0] + (P[2][0] - P[1][0]) * u, P[1][1] + (P[2][1] - P[1][1]) * u), fill=(124, 128, 122, 255), width=1)
                d.line((*P[0], *P[3]), fill=(124, 128, 122, 255), width=1)
            elif k == "red":
                n = 12
                for i in range(n): a, b = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n; d.line((a, y1, (a + b) / 2, y0, b, y1), fill=(62, 65, 62, 255), width=max(1, int(density * .7)))
            elif k == "flag": h = y1 - y0; d.rectangle((x0 - 1, y0 - 1, x1 + 1, y1 + 1), fill=(176, 24, 34, 255)); d.rectangle((x0 - 1, y0 + h * .25, x1 + 1, y0 + h * .75), fill=(232, 178, 20, 255))
            elif k == "labio" and c["key"] == "labio_1":                 # junta oscura del labio de proa
                xs = to_px(c, V(.4, 171, -.3))[0]; d.rectangle((xs - .22 * mt, y0, xs + .22 * mt, y1), fill=(52, 54, 53, 255))
            elif k == "labio" and c["key"] == "labio_-1": xs = to_px(c, V(-.6, 5, -.3))[0]; d.rectangle((xs - .5 * mt, y0, xs + .5 * mt, y1), fill=(168, 40, 36, 255))
    marcas(img, sg.chart(charts, "fdeck"), density, to_px)

def marcas(img, c, density, to_px):
    """Cubierta de vuelo de 1988, pintada a cuatro veces el tamaño y reducida."""
    BL, AM, RO, OSC = (232, 230, 222, 255), (224, 164, 48, 255), (176, 62, 52, 255), (64, 60, 57, 255); K = 4
    bx = (max(0, int(c["px"]) - 2), max(0, int(c["py"]) - 2), min(img.width, int(c["px"] + c["w"]) + 3), min(img.height, int(c["py"] + c["h"]) + 3)); lona = img.crop(bx); lona = lona.resize((lona.width * K, lona.height * K), Image.NEAREST); lona = lona.convert("RGB"); d = ImageDraw.Draw(lona, "RGBA")          # en RGB: asi los colores con transparencia se mezclan
    def P(x, m): a = to_px(c, V(x, m, 0)); return ((a[0] - bx[0]) * K, (a[1] - bx[1]) * K)
    def tira(x0, m0, x1, m1, w, col):
        L = math.hypot(x1 - x0, m1 - m0); u, v = -(m1 - m0) / L * w / 2, (x1 - x0) / L * w / 2; d.polygon([P(x0 + u, m0 + v), P(x1 + u, m1 + v), P(x1 - u, m1 - v), P(x0 - u, m0 - v)], fill=col)
    def rayas(x0, m0, x1, m1, w, on, off, col, fase=0.0):
        L = math.hypot(x1 - x0, m1 - m0); t = fase
        while t < L: e = min(L, t + on); tira(x0 + (x1 - x0) * t / L, m0 + (m1 - m0) * t / L, x0 + (x1 - x0) * e / L, m0 + (m1 - m0) * e / L, w, col); t += on + off
    m = 7.0
    while m < 170: tira(-11.2, m, 14.3, m, .1, (62, 58, 55, 105)); m += 1.9                      # juntas transversales de arraigo
    for m in (17.4, 49.5, 80.5, 112.0, 141.5): tira(-11.2, m, 14.3, m, .28, (56, 52, 50, 200))
    rnd = random.Random(3)
    for i in range(150): x, m, r = rnd.uniform(-10, 10), rnd.uniform(10, 166), rnd.uniform(3, 14); tira(x, m, x, min(169, m + r), rnd.uniform(.3, 1.5), (40, 36, 34, rnd.randint(7, 20)) if i % 3 else (214, 204, 190, rnd.randint(6, 14)))
    for m, r in ((141, 7), (112, 9), (80, 8), (52, 9), (24, 6)): tira(0, m - r, 0, m + r, 15, (40, 37, 35, 16)); tira(1, m - r * .6, 1, m + r * .6, 11, (40, 37, 35, 14))
    rayas(5.1, 170.0, 5.1, 7.0, .32, 3.0, 2.2, AM); rayas(.5, 166.5, -4.9, 40.0, .18, 3.2, 3.4, (206, 203, 194, 255)); rayas(-5.2, 32.0, -6.4, 9.0, .18, 3.0, 3.2, (206, 203, 194, 255))
    for x, m in ((1.6, 159.8), (1.8, 143.0), (6.4, 127.9), (6.6, 99.6), (6.4, 106.0), (0, 71.5), (-.4, 41.0), (-.6, 78.0)): tira(x, m - 2.4, x, m + 2.4, .5, BL)
    for x, m in ((-4.6, 164.5), (-1.4, 161.5), (-3.2, 155.0), (8.6, 112.0), (-4.0, 101.0), (3.4, 76.0), (3.6, 52.5), (7.6, 24.4), (-7.4, 53.0)): tira(x, m - .35, x, m + .35, .7, BL)
    for m, e, p, x, l in TOMAS: tira(e, m, p, m, .62, BL); tira(x, m, x + .1, m + l + .8, .46, BL); tira(x, m, x - l, m + l, .46, BL)
    # proa: linea blanca y amarilla, y linea del labio; popa: linea amarilla y franja blanca
    tira(-8.7, 168.6, .8, 168.6, .8, BL); tira(.8, 168.6, 10.0, 168.6, 1.3, AM); [tira(x, 168.8, x, 170.4, .4, BL if x < 2 else AM) for x in (-3.2, .9, 5.1)]
    tira(-10.3, 17.5, 10.9, 17.5, .62, AM); tira(-11.1, 6.35, 11.1, 6.35, .9, BL)
    for x0, x1, a, b in (E1, E2):                                  # ascensores: junta y marco a rayas rojas y blancas
        for (u, v), (w, z) in zip(((x0, a), (x0, b), (x1, b), (x1, a)), ((x0, b), (x1, b), (x1, a), (x0, a))): tira(u, v, w, z, .2, OSC); tira(u, v, w, z, .0001, OSC)
        g = .55; Q = ((x0 - g, a - g), (x0 - g, b + g), (x1 + g, b + g), (x1 + g, a - g))
        for (u, v), (w, z) in zip(Q, Q[1:] + Q[:1]): tira(u, v, w, z, .5, RO); rayas(u, v, w, z, .5, .7, .7, BL)
    Q = ((.3, 137.3), (.3, 139.4), (2.0, 139.4), (2.0, 137.3))
    for (u, v), (w, z) in zip(Q, Q[1:] + Q[:1]): tira(u, v, w, z, .3, RO)
    rayas(-9.1, 114.5, -9.1, 129.5, .25, .8, .7, BL)                                     # aviso alrededor de la isla
    img.paste(lona.resize((bx[2] - bx[0], bx[3] - bx[1]), Image.BOX).convert("RGBA"), bx[:2])
