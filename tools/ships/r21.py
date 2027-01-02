"""R-21 Princesa Leonor (portaaviones español imaginado), para tools/shipgen.py.

El barco no existe: es un diseño propio. Las proporciones son las de un portaaviones de unas 42.000 toneladas con catapultas (las del
Charles de Gaulle: 261,5 m de eslora, 64 m de ancho en la cubierta, 31,5 m en la flotacion, pista a 8,5 grados y ascensores de 19 x 12,5 m).
La isla de caras inclinadas sigue el estilo de la F-110, y su torre usa las mismas piezas que la de la F-110 del mod (f110.py), a otra escala.
No es nuclear: lleva chimenea.
La cubierta va vacia: el dueño del mod pidio que no llevase ninguna unidad encima.

Sistema de coordenadas del generador: Z arriba, proa hacia -Y, flotacion z = 0, babor = +X, estribor = -X. Escala 4,2 unidades por metro y
plantilla Hyuga, como el R-01, el R-11 y el L-61. Las posiciones se dan en metros desde la popa (0 = canto de popa, 261 = canto de proa).
"""
import math, random
from PIL import Image, ImageDraw, ImageFont
import shipgen as sg
from r11 import baranda, cinta, tronco
import f110

M = 4.2; ESL = 261.0; Y_STERN = 503.0
def Y(m): return Y_STERN - m * M
FD, T = 18.0, 1.0                          # cubierta de vuelo sobre el agua y su canto (m)
CAL, BOOT = 9.4, 1.5                       # calado y alto de la franja negra
ZK, ZS = 7.6, FD - 5.4                     # arranque de los voladizos en el costado y pie de su pared exterior
ZP, MP = ZK, 13.0                          # cubierta de maniobra de popa: altura y mamparo del fondo
def suave(a, b, v): k = min(1.0, max(0.0, (v - a) / (b - a))); return k * k * (3 - 2 * k)
def tabla(P, m):
    for (a, u), (b, v) in zip(P, P[1:]):
        if m <= b: return u + (v - u) * max(0.0, (m - a) / (b - a))
    return P[-1][1]
def C(x, m, z): return (x * M, Y(m), z * M)          # metros sobre el agua
def V(x, m, z): return (x * M, Y(m), (FD + z) * M)   # metros sobre la cubierta de vuelo

# ----------------------------------------------------------------------------- casco
POPA, PROA = 4.5, 260.0                    # cuadernas extremas, medidas en lo alto del costado
FLOT = ((4.5, 11.9), (20, 13.3), (40, 14.7), (65, 15.7), (160, 15.75), (180, 15.0), (200, 12.9), (215, 10.2), (230, 6.7), (243, 3.4), (252, 1.4), (258, .4), (260, .06))
ALTO = ((4.5, 12.6), (20, 14.4), (40, 15.6), (60, 16.0), (200, 16.0), (214, 15.6), (225, 14.5), (240, 12.4), (250, 10.7), (256, 9.3), (259, 8.0), (260, 6.9))
NIV = (0.0, BOOT, 4.6, ZK, 11.5, 15.4, FD - T)
def roda(z): return 247.0 + 13.0 * (z / 17) ** .9 if z >= 0 else 247.0 - 5 * (-z / CAL) ** 1.5
def espejo(z): return 7.0 - 2.5 * min(1.0, z / ZP) if z >= 0 else 7.0 + 24 * (-z / CAL) ** 1.4
def est(m0, z): return m0 + (roda(z) - PROA) * suave(165, PROA, m0) + (espejo(z) - POPA) * (1 - suave(POPA, 62, m0))
def manga(m0, z):
    b0, b1 = tabla(FLOT, m0), tabla(ALTO, m0); return b0 + (b1 - b0) * (z / (FD - T)) ** (1.0 + 1.0 * suave(185, 248, m0))
def media(sx, m0):
    P = []; e = .34 + .62 * suave(150, 250, m0) + .5 * (1 - suave(8, 70, m0)); cal = CAL * min(1.0, .14 + .86 * suave(3, 55, m0)); b0 = tabla(FLOT, m0)
    for k in range(6):
        z = -cal * (1 + math.cos(math.pi * k / 5.3)) / 2; P.append((b0 * (.04 + .96 * math.sin(max(0.0, (z + cal) / cal) * math.pi / 2) ** e) if k else b0 * .04, est(m0, z * CAL / cal), z))
    return [(sx * x * M, Y(m), z * M) for x, m, z in P + [(manga(m0, z), est(m0, z), z) for z in NIV]]
EST = sorted({POPA, 8, 13.0, 17, 22, 29, 36, 40, 47, 54, 62, 73.2, 89.8, 109.2, 125.8, 148, 168, 180, 190, 200, 207, 214, 220, 226, 232, 238, 243, 247.5, 251.5, 254.5, 257, 259, PROA}, reverse=True)
HUECOS = ((73.2, 89.8), (109.2, 125.8))                       # puertas del hangar, en estribor
CASCO = set()
def tri(s, P, k, c, key=None):
    P = [p for i, p in enumerate(P) if math.dist(p, P[i - 1]) > 2e-3]
    for t in ([P] if len(P) == 3 else [[P[0], P[1], P[2]], [P[0], P[2], P[3]]] if len(P) == 4 else []):
        w = sg.cross(sg.sub(t[1], t[0]), sg.sub(t[2], t[0]))
        if sg.dot(w, w) > 1e-5: n = sg.norm(w); s.face(t, k, c, chart=key or k)
def casco(s):
    N = 6 + len(NIV)
    for sx, k in ((1, "hull_s"), (-1, "hull_p")):
        G = [media(sx, m) for m in EST]
        for A in G: CASCO.update(A)
        for m0, m1, A, B in zip(EST, EST[1:], G, G[1:]):
            for j in range(N - 1):
                if sx < 0 and (m1, m0) in HUECOS and j >= 6 and ZK - .01 <= NIV[j - 6] < 15.3: continue       # puertas del hangar
                if m0 <= MP and NIV[max(0, j - 6)] >= ZK - .01 and j >= 6: continue                   # la popa va abierta por encima de la cubierta de maniobra
                tri(s, [A[j], A[j + 1], B[j + 1], B[j]], "viva" if j < 6 else k, (0, (A[j][1] + B[j][1]) / 2 + (30 if m0 > 200 else 0), A[j][2]))
        # costado de la popa abierta: pared con una ventana grande
        for m0, m1 in ((MP, 8), (8, POPA)):
            for z0, z1 in ((ZK, 9.4), (14.8, FD - T)) if m0 == MP else ((ZK, FD - T),):
                P = [C(sx * manga(m, z), est(m, z), z) for m, z in ((m0, z0), (m0, z1), (m1, z1), (m1, z0))]; s.face(P, k, (0, P[0][1], P[0][2]), chart=k); s.face([(x - sx * .6, y, z) for x, y, z in P], "dentro", (sx * 900, P[0][1], P[0][2]))
    L, R = [[media(sx, m) for m in EST] for sx in (1, -1)]
    for A, B, D, E in zip(L, L[1:], R, R[1:]): tri(s, [A[0], B[0], E[0], D[0]], "viva", (0, A[0][1], 900))
    for j in range(N - 1): tri(s, [L[0][j], L[0][j + 1], R[0][j + 1], R[0][j]], "viva" if j < 6 else "roda", (0, Y(200), L[0][j][2]), None if j < 6 else "roda")          # proa
    for j in range(N - 1):                                                                                                   # espejo
        if j < 6 or NIV[j - 6] < ZP - .01: tri(s, [L[-1][j], L[-1][j + 1], R[-1][j + 1], R[-1][j]], "viva" if j < 6 else "espejo", (0, Y(60), L[-1][j][2]), None if j < 6 else "espejo")
    # cubierta de maniobra de popa, mamparo del fondo, pilares y barandilla
    a, b = manga(POPA, ZP), manga(MP, ZP); s.face([C(a, POPA, ZP), C(b, MP, ZP), C(-b, MP, ZP), C(-a, POPA, ZP)], "castillo", (0, 0, -900)); L_ = [(manga(MP, z), est(MP, z), z) for z in (ZP, 9.4, 14.8, FD - T)]
    s.face([C(-L_[0][0], *L_[0][1:])] + [C(*p) for p in L_] + [C(-x, m, z) for x, m, z in L_[:0:-1]], "fondo", (0, Y(90), 50), chart="fondo")
    for sx in (1, -1):
        for x in (4.2, 9.2): s.cylinder(C(sx * x, 5.4, ZP), C(sx * x, 5.4, FD - T), .28 * M, "super", seg=6)
        for x, m in ((2.4, 8.5), (6.8, 9.5)): s.cylinder(C(sx * x, m, ZP), C(sx * x, m, ZP + .9), .55 * M, "dark", seg=8)
    a = manga(POPA, ZP) - .2; baranda(s, [C(a, POPA + .2, ZP), C(-a, POPA + .2, ZP)], 1.05 * M)
    for m, w, h in ((9.6, 1.5, 1.3), (11.6, 1.0, 1.9)): [s.prism(min(sx * (w + .6), sx * (3 * w + .6)) * M, max(sx * (w + .6), sx * (3 * w + .6)) * M, Y(m + .8), Y(m - .8), ZP * M, (ZP + h) * M, "super") for sx in (1, -1)]
    for sx in (1, -1):
        s.cylinder(C(sx * 9.6, 7.4, ZP + .7), C(sx * 7.8, 7.4, ZP + .7), .75 * M, "gris", seg=10); [s.obox(C(sx * x, 7.4, ZP + .5), (.12 * M, .9 * M, .5 * M), "dark") for x in (7.7, 9.7)]          # chigres
        for x in (1.6, 5.6, 10.3): s.obox(C(sx * x, POPA + .55, ZP + .25), (.5 * M, .3 * M, .25 * M), "dark")
    # luces de aproximacion: tira vertical que baja del canto de la cubierta, en el eje de la pista
    s.obox(C(PX, .1, 14.2), (.35 * M, .12 * M, 2.8 * M), "dark"); [s.obox(C(PX, -.1, z), (.2 * M, .08 * M, .2 * M), k) for z, k in ((16.4, "ambar"), (15.4, "ambar"), (14.4, "ambar"), (13.4, "rojo"), (12.4, "rojo"))]
    # bulbo, ejes, helices y timones
    N_, RB = 8, ((254.5, .2), (253.2, 1.5), (249, 2.35), (241, 2.5), (230, 1.7)); A = [[C(r * math.cos(2 * math.pi * k / N_), m, -6.4 + 1.2 * r * math.sin(2 * math.pi * k / N_)) for k in range(N_)] for m, r in RB]
    for p, q in zip(A, A[1:]):
        for k in range(N_): s.face([p[k], p[(k + 1) % N_], q[(k + 1) % N_], q[k]], "viva", (0, (p[0][1] + q[0][1]) / 2, -6.4 * M))
    s.face(A[0], "viva", C(0, 240, -6.4))
    for sx in (1, -1):
        x, m = sx * 6.6, 17.5; s.cylinder(C(x, m + 26, -5.6), C(x, m, -6.0), .42 * M, "viva", seg=6); s.cylinder(C(x, m + .8, -6.0), C(x, m - 1.5, -6.0), .8 * M, "bronce", seg=8); s.prism((x - .2) * M, (x + .2) * M, Y(m + 3.6), Y(m + 2.0), -5.7 * M, -2.4 * M, "viva"); s.prism((x - .35) * M, (x + .35) * M, Y(m - 3), Y(m - 8.0), -7.6 * M, -1.6 * M, "viva", bottom=True)
        for k in range(5):
            a = 2 * math.pi * k / 5; u, w = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a)); q = lambda r, t, d: C(x + u[0] * r + w[0] * t, m + d, -6.0 + u[1] * r + w[1] * t)
            for l in (-30, 30): s.face([(p[0], p[1] + l * .004, p[2]) for p in (q(.6, -.4, .1), q(1.9, -1.2, .4), q(2.9, -.3, .1), q(2.9, .5, -.1), q(1.9, 1.2, -.4), q(.6, .4, -.1))], "bronce", C(x, m + l, -6.0))

def normales(verts, tope=.84):
    G = {}
    for v in verts:
        if v["pos"] in CASCO: G.setdefault(v["pos"], []).append(v)
    for A in G.values():
        N = [v["normal"] for v in A]
        for v, n in zip(A, N): q = [o for o in N if sg.dot(o, n) > tope]; v["normal"] = sg.norm(tuple(sum(o[i] for o in q) for i in range(3)))

# ----------------------------------------------------------------------------- cubierta de vuelo
ANG = math.tan(math.radians(8.5)); PX = -3.0                     # pista: pendiente y posicion de su eje en la popa
def eje(m, d=0.0): return PX + ANG * m + d
BAB = ((0, 11.0), (1.2, 12.4), (22, 15.9), (40, 18.4), (100, 27.2), (148, 34.2), (203, 34.2), (214.5, 16.4), (226, 15.2), (241, 13.2), (251, 11.6), (257.5, 10.0), (260.2, 8.4), (261, 7.0))
ESTR = ((0, 11.0), (1.2, 12.4), (22, 15.3), (36, 16.9), (54, 29.5), (198, 29.5), (212.5, 16.4), (226, 15.2), (241, 13.2), (251, 11.6), (257.5, 10.0), (260.2, 8.4), (261, 7.0))
def borde(sx, m): return tabla(BAB if sx > 0 else ESTR, m)
BAJO = (72.0, 91.0)                                              # este ascensor se ve abajo, a la altura del hangar
ASC = ((72.0, 91.0), (108.0, 127.0)); XA = -17.0                  # ascensores de estribor: popa y proa de cada uno, y canto interior
VOL = ((1, 22.0, 214.5), (-1, 36.0, 71.0), (-1, 92.0, 107.0), (-1, 128.0, 212.5))         # voladizos: banda y extremos
CORTES = sorted({m for m, _ in BAB + ESTR} | {m for a in ASC for m in a} | {m for v in VOL for m in v[1:]} | {75, 120, 175}, reverse=True)
def cubierta(s):
    for a, b in zip(CORTES, CORTES[1:]):
        c = V(0, (a + b) / 2, -T / 2); p, q, e, f = borde(1, a), borde(1, b), -borde(-1, a), -borde(-1, b)
        if a <= BAJO[1] and b >= BAJO[0]: e = f = XA
        s.face([V(p, a, 0), V(q, b, 0), V(f, b, 0), V(e, a, 0)], "fdeck", c, chart="fdeck_1" if b >= 120 else "fdeck_0")
        for sx, u, v in ((1, p, q), (-1, e, f)):
            s.face([V(u, a, -T), V(v, b, -T), V(v, b, 0), V(u, a, 0)], "fd_edge", c, chart="canto_%d" % sx)
            h0, h1 = (sx * (manga(max(POPA, min(PROA, m)), FD - T) - .5) for m in (a, b)); s.face([V(u, a, -T), V(v, b, -T), V(h1, b, -T), V(h0, a, -T)], "under", V(0, (a + b) / 2, 90))
        if b < MP: s.face([V(p, a, -T), V(q, b, -T), V(f, b, -T), V(e, a, -T)], "under", V(0, a, 90))
    for m, d in zip(BAJO, (1, -1)): s.face([V(XA, m, -T), V(-borde(-1, m), m, -T), V(-borde(-1, m), m, 0), V(XA, m, 0)], "fd_edge", V(-23, m - d * 9, -.5))
    baranda(s, [V(-29.3, 71.8, 0), V(XA + .2, 71.8, 0), V(XA + .2, 91.2, 0), V(-29.3, 91.2, 0)], 1.05 * M)
    for m, d in ((ESL, 1), (0, -1)): b = borde(1, m); s.face([V(b, m, -T), V(-b, m, -T), V(-b, m, 0), V(b, m, 0)], "fd_edge", V(0, m - d * 9, 0), chart="canto_f%d" % d)

def costado(m, z):
    """Semimanga real de la malla del casco en la posicion m y a la altura z (entre cuadernas, en linea recta)."""
    return tabla(sorted((est(e, z), manga(e, z)) for e in EST), m)
def voladizos(s):
    for n, (sx, a, b) in enumerate(VOL):
        E = sorted({m for m in CORTES if a <= m <= b} | {round(est(e, ZK), 3) for e in EST if a + 1.5 < est(e, ZK) < b - 1.5}, reverse=True); key = "vol_%d" % sx
        def S(m): h = costado(m, ZK); e = max(borde(sx, m) - .7, h + .25); k = min(1.0, (e - h) / 7); z = ZS + (1 - k) * 2.6; return [V(sx * (h - .04), m, ZK - FD), V(sx * e, m, z - FD), V(sx * (e + .25), m, -T)]
        for m0, m1 in zip(E, E[1:]):
            A, B = S(m0), S(m1); c = V(0, (m0 + m1) / 2, -6); CASCO.update((A[0], B[0]))
            tri(s, [A[0], A[1], B[1], B[0]], "panza", (c[0], c[1], 900), "panza_%d" % sx); tri(s, [A[1], A[2], B[2], B[1]], "pared", c, key)
        for m, d in ((a, 1), (b, -1)):
            P = S(m)
            if abs(P[1][0] - P[0][0]) > 2 * M: s.face(P + [V(sx * (manga(m, FD - T) - .3), m, -T)], "tapa", V(sx * 20, m + d * 9, -4), chart="tapa%d_%d" % (n, d))
    # redes de seguridad por todo el canto, salvo en los ascensores y en la salida de las catapultas
    for sx, P in ((1, BAB), (-1, ESTR)):
        for (a, u), (b, v) in zip(P[1:], P[2:]):
            if b > 258 or (sx > 0 and a == 203): continue
            tr = [(a, b)]
            if sx > 0 and a == 40: tr = [(40, 50), (88, 100)]
            if sx > 0 and a == 148: tr = [(196, 203)]
            if sx < 0 and a == 54: tr = [(54, 71.4), (91.6, 107.4), (127.6, 198)]
            for c, d in tr:
                f = lambda m: u + (v - u) * (m - a) / (b - a); nx, nm = (d - c), -(f(d) - f(c)); L = math.hypot(nx, nm); nx, nm = nx / L * 1.5, nm / L * 1.5
                Q = [V(sx * f(c), c, -.55), V(sx * f(d), d, -.55), V(sx * (f(d) + nx), d + nm, -.25), V(sx * (f(c) + nx), c + nm, -.25)]
                for z in (-900, 900): s.face(Q, "red", (Q[0][0], Q[0][1], z)); s.faces[-1]["liso"] = True
                n = max(1, round((d - c) / 5))
                for i in range(n + 1): m = c + (d - c) * i / n; cinta(s, V(sx * f(m), m, -.5), V(sx * (f(m) + nx), m + nm, -.2), .06 * M, "rail"); s.faces[-1]["liso"] = s.faces[-2]["liso"] = True

def hueco(s, P, kind, hacia, chart=None):
    """Cara de un hueco: 'hacia' es un punto del interior, al que mira."""
    k = [sum(p[i] for p in P) / len(P) for i in range(3)]; s.face(P, kind, tuple(2 * k[i] - hacia[i] for i in range(3)), chart=chart)
def ascensores(s):
    for n, ((a, b), (u, v)) in enumerate(zip(ASC, HUECOS)):
        x1 = -borde(-1, a) + .05; zt = 7.9 - FD if n == 0 else 0.0; zb = zt - 1.5 if n == 0 else -1.7; c = V(-23, (a + b) / 2, (zt + zb) / 2); g = .35 if n == 0 else 0; Q = ((XA + g, a + g), (x1, a + g), (x1, b - g), (XA + g, b - g)) if n else ((XA, a + g), (x1, a + g), (x1, b - g), (XA, b - g))
        for (x, m), (w, o) in zip(Q, Q[1:] + Q[:1]): s.face([V(x, m, zb), V(w, o, zb), V(w, o, zt if n == 0 else -T), V(x, m, zt if n == 0 else -T)], "fd_edge", c)
        s.face([V(x, m, zb) for x, m in Q], "under", (c[0], c[1], 9999))
        if n == 0:                                                      # plataforma bajada, con sus cables y su barandilla
            s.face([V(x, m, zt) for x, m in Q], "plataf", (c[0], c[1], -9999), chart="plataf")
            for m in (a + .9, b - .9):
                for x in (XA - .9, x1 + .9): s.cylinder(V(x, m, zt), V(x, m, -T + .2), .07 * M, "dark", seg=4)
        for m in (a + 2.2, (a + b) / 2, b - 2.2): P = [V(XA + .6, m, zb - 4.2), V(x1 + 1.5, m, zb), V(XA + .6, m, zb)]; s.face(P, "super", V(XA, m + 3, zb)); s.face(P, "super", V(XA, m - 3, zb))
        xh = -manga(a, 12); xf = -3.0; i = C(-9, (u + v) / 2, 11.5)      # interior del hangar: suelo, techo, costados y fondo
        hueco(s, [C(xh, u, ZK), C(xh, v, ZK), C(xf, v, ZK), C(xf, u, ZK)], "hsuelo", i); hueco(s, [C(xh, u, 15.4), C(xh, v, 15.4), C(xf, v, 15.4), C(xf, u, 15.4)], "htecho", i)
        for x in (-7.0, -12.5): s.prism((x - .12) * M, (x + .12) * M, Y(v - .4), Y(u + .4), ZK * M, (ZK + .03) * M, "ambar")
        for m in (u, v): hueco(s, [C(xh, m, ZK), C(xf, m, ZK), C(xf, m, 15.4), C(xh, m, 15.4)], "hpared", i)
        hueco(s, [C(xf, u, ZK), C(xf, v, ZK), C(xf, v, 15.4), C(xf, u, 15.4)], "hfondo", i, chart="hangar%d" % n)
        for x in (-13.5, -10.0, -6.5): [s.obox(C(x, m, 15.2), (.25 * M, 1.5 * M, .1 * M), "luz") for m in (u + 3, (u + v) / 2, v - 3)]
        for m in (u - .2, v + .2): s.prism((xh - .5) * M, (xh + .3) * M, Y(m + .35), Y(m - .35), (ZK - .2) * M, 15.6 * M, "super")
        s.prism((xh - .45) * M, (xh + .3) * M, Y(v + .5), Y(u - .5), 15.4 * M, 16.0 * M, "super", bottom=True)
        for m in (a + .35, b - .35): s.prism((xh - 1.3) * M, (xh + .2) * M, Y(m + .45), Y(m - .45), 7.0 * M, 16.9 * M, "super"); s.prism((xh - 1.55) * M, (xh - 1.3) * M, Y(m + .2), Y(m - .2), 7.0 * M, 16.9 * M, "dark")

# ----------------------------------------------------------------------------- isla
def encoge(P, d):
    """Poligono convexo con todos sus lados metidos d metros hacia dentro."""
    a = sum(x * v - u * y for (x, y), (u, v) in zip(P, P[1:] + P[:1])); g = 1 if a > 0 else -1; L = []
    for (x, y), (u, v) in zip(P, P[1:] + P[:1]): l = math.hypot(u - x, v - y); n = (-(v - y) / l * g, (u - x) / l * g); L.append(((x + n[0] * d, y + n[1] * d), (u - x, v - y)))
    Q = []
    for (p, r), (q, t) in zip(L[-1:] + L[:-1], L): k = ((q[0] - p[0]) * t[1] - (q[1] - p[1]) * t[0]) / (r[0] * t[1] - r[1] * t[0]); Q.append((p[0] + r[0] * k, p[1] + r[1] * k))
    return Q
def bloque(s, P, z0, z1, kind, ins=0.0, top=None, bottom=False, kinds=None, key=None):
    """Bloque de planta P (x, m) en metros sobre la cubierta; ins = lo que se meten las caras hacia dentro al subir. Devuelve la planta de arriba."""
    Q = encoge(P, ins) if ins else P; c = V(sum(p[0] for p in P) / len(P), sum(p[1] for p in P) / len(P), (z0 + z1) / 2)
    for i in range(len(P)): j = (i + 1) % len(P); s.face([V(*P[i], z0), V(*P[j], z0), V(*Q[j], z1), V(*Q[i], z1)], (kinds or {}).get(i, kind), c, chart=key and "%s_%d" % (key, i))
    if top is not False: s.face([V(*p, z1) for p in Q], top or "techo", c)
    if bottom: s.face([V(*p, z0) for p in P], "under", c)
    return Q
def rect(x0, x1, m0, m1, ch=0.0):
    if not ch: return [(x1, m0), (x1, m1), (x0, m1), (x0, m0)]
    return [(x1, m0 + ch), (x1, m1 - ch), (x1 - ch, m1), (x0 + ch, m1), (x0, m1 - ch), (x0, m0 + ch), (x0 + ch, m0), (x1 - ch, m0)]
def octo(x, m, r, k=.55): return rect(x - r, x + r, m - r, m + r, r * k)
def bola(s, x, m, z, r, kind="radome", N=12):
    an = [math.radians(a) for a in (-45, -12, 20, 50, 74)]; c = V(x, m, z); R = r * M; A = [[(c[0] + R * math.cos(a) * math.cos(2 * math.pi * k / N), c[1] + R * math.cos(a) * math.sin(2 * math.pi * k / N), c[2] + R * math.sin(a)) for k in range(N)] for a in an]
    for p, q in zip(A, A[1:]):
        for k in range(N): s.face([p[k], p[(k + 1) % N], q[(k + 1) % N], q[k]], kind, c); s.faces[-1]["liso"] = True
    s.face(A[-1], kind, c); s.faces[-1]["liso"] = True
    BOLAS.append((c, set(p for a in A for p in a)))
BOLAS = []
def corta(P, z):
    """Parte de un poligono convexo que queda por encima de la altura z."""
    O = []
    for a, b in zip(P, P[1:] + P[:1]):
        if a[2] >= z: O.append(a)
        if (a[2] >= z) != (b[2] >= z): k = (z - a[2]) / (b[2] - a[2]); O.append(tuple(a[i] + (b[i] - a[i]) * k for i in range(3)))
    return O
def isla(s):
    viga = lambda a, b, g=.1, k="mastil", n=4: s.cylinder(V(*a), V(*b), g * M, k, seg=n)
    def R(P, h=1.05): baranda(s, [V(*p) for p in P], h * M)
    base = [(-18.0, 135.6), (-18.0, 179.0), (-20.6, 184.0), (-26.2, 184.0), (-28.9, 179.0), (-28.9, 135.6), (-26.4, 131.6), (-20.5, 131.6)]
    Q = bloque(s, base, 0, 8.6, "isla", .85, key="isla")
    # puente de mando: vuela sobre la base, con la banda de ventanas inclinada hacia fuera
    P = [(-17.6, 161.5), (-17.6, 179.0), (-20.6, 184.6), (-26.3, 184.6), (-29.3, 179.0), (-29.3, 161.5)]; A = encoge(P, .5)
    bloque(s, A, 8.0, 10.1, "isla", -.15, False, True); B = encoge(A, -.15); bloque(s, B, 10.1, 11.9, "vent", -.35, False); D = encoge(B, -.45); bloque(s, D, 11.9, 12.45, "isla", .1, "techo", True)
    # puesto de control de vuelo, hacia la pista
    P = rect(-22.0, -16.6, 149.0, 158.5, .9); bloque(s, P, 8.0, 9.5, "isla", 0, False, True); bloque(s, P, 9.5, 11.2, "vent", -.3, False); bloque(s, encoge(P, -.4), 11.2, 11.7, "isla", .1, "techo", True)
    # torre y aguja de la F-110 del mod, reducidas para que quepan en la isla
    cx, cm, zb = -23.45, 170.2, 10.5; t = sg.Ship(); f110.torre(t); f110.aguja(t)
    for sx in (1, -1): W = f110.Pl(sx); t.face([W(19, 0), W(19, 1), W(f110.ZR, 1), W(f110.ZR, 0)], "rad", (0, -84, f110.D + 45), chart="lado%d" % sx)          # en la fragata, esta pared es la del casco
    E = lambda q: (cx * M + q[0], Y(cm) + q[1] + 83.8, (FD + zb) * M + q[2] - f110.D - 19)
    for f in t.faces:
        f = dict(f, pts=corta([E(q) for q in f["pts"]], (FD + 12.45) * M), chart=f["chart"] and "t_" + f["chart"])
        if len(f["pts"]) > 2: s.faces.append(f)
    zt = zb + 48 / M                                                    # techo de la torre
    bloque(s, [(-18.9, 172.5), (-18.9, 176.6), (-20.9, 179.2), (-26.0, 179.2), (-28.0, 176.6), (-28.0, 172.5)], 12.45, 15.1, "isla", .45, "techo", key="caseta")          # caseta al pie de la torre, a proa
    T8 = octo(cx, cm - .1, 3.15, .62); R([(x, m, zt) for x, m in T8 + T8[:1]], .95)
    for x, m in ((cx + 2.5, cm + 2.2), (cx - 2.5, cm + 2.2), (cx + 2.5, cm - 2.4), (cx - 2.5, cm - 2.4)): viga((x, m, zt), (x, m, zt + 2.6), .07, "mastil"); s.cylinder(V(x, m, zt + 1.1), V(x, m, zt + 1.9), .17 * M, "claro", seg=6)
    for sx in (-1, 1):                                                  # repisas de los costados: radomo pequeño, camara y proyector
        x = cx + sx * 5.35; s.cylinder(V(x, cm + .3, zb + 6.1), V(x, cm + .3, zb + 6.7), .3 * M, "super", seg=6); bola(s, x, cm + .3, zb + 7.15, .55, N=8); s.cylinder(V(x, cm - 1.2, zb + 6.1), V(x, cm - 1.2, zb + 6.8), .22 * M, "dark", seg=6)
        viga((cx + sx * .9, cm - 1.0, zt + 4.4), (cx + sx * 4.3, cm - 1.0, zt + 4.0), .1); viga((cx + sx * 4.3, cm - 1.0, zt + 3.1), (cx + sx * 4.3, cm - 1.0, zt + 5.4), .05, n=3); viga((cx + sx * 2.7, cm - 1.0, zt + 3.3), (cx + sx * 2.7, cm - 1.0, zt + 5.2), .05, n=3)          # verga con antenas
        for h in (1.2, 2.6): cinta(s, V(cx + sx * (4.3 - h * .3), cm - 1.0, zt + 4.0), V(cx + sx * (5.0 - h * .1), cm - 1.6 - h * .5, 12.6), .018 * M, "dark")          # drizas
    zp = zt + 8.5; s.cylinder(V(cx, cm - .9, zp), V(cx, cm - .9, zp + 1.2), .62 * M, "claro", seg=10); s.cylinder(V(cx, cm - .9, zp + 1.2), V(cx, cm - .9, zp + 1.5), .4 * M, "dark", seg=8); viga((cx, cm - .9, zp + 1.5), (cx, cm - .9, zp + 4.6), .08)
    for z, w in ((zp + 2.4, .95), (zp + 3.3, .6)): viga((cx - w, cm - .9, z), (cx + w, cm - .9, z), .05, n=3); viga((cx, cm - .9 - w, z), (cx, cm - .9 + w, z), .05, n=3)
    # techo del puente: radomos, radar de navegacion y camaras
    for x, m, r in ((-19.6, 180.6, .8), (-27.2, 180.6, .8), (-19.4, 164.2, 1.05), (-27.5, 164.2, 1.05)): s.cylinder(V(x, m, 12.4), V(x, m, 13.1), r * .55 * M, "super", seg=8); bola(s, x, m, 13.0 + r * .8, r, N=10)
    s.cylinder(V(-23.4, 177.6, 15.0), V(-23.4, 177.6, 16.3), .24 * M, "super", seg=6); s.obox(V(-23.4, 177.6, 16.5), (1.7 * M, .16 * M, .2 * M), "claro", yaw=18); s.obox(V(-23.4, 182.2, 13.0), (1.2 * M, .13 * M, .16 * M), "claro", yaw=-24); s.cylinder(V(-23.4, 182.2, 12.4), V(-23.4, 182.2, 12.9), .18 * M, "super", seg=6)
    for x, m in ((-20.4, 177.3), (-26.5, 177.3)): bola(s, x, m, 15.5, .42, "dark", N=8)
    for x, m, w in ((-18.9, 178.6, 40), (-28.0, 178.6, -40)): s.cylinder(V(x, m, 12.4), V(x, m, 13.4), .1 * M, "super", seg=5); s.cylinder(V(x, m, 13.55), V(x + .35 * math.sin(math.radians(w)), m + .35, 13.55), .3 * M, "dark", seg=8)          # proyectores
    R([(-18.2, 162.2, 12.45), (-18.2, 178.6, 12.45), (-20.9, 183.9, 12.45), (-26.0, 183.9, 12.45), (-28.7, 178.6, 12.45), (-28.7, 162.2, 12.45)])
    # entre el puente y la chimenea: caseta con dos lanzadores de señuelos y una camara
    bloque(s, rect(-27.2, -22.2, 157.2, 161.6, .4), 8.5, 10.6, "isla", .2, "techo")
    for x, w in ((-26.0, -62), (-23.4, 62)):
        for q in (-.55, .55): a = math.radians(w); s.cylinder(V(x, 159.4 + q, 10.9), V(x + math.sin(a) * 1.5, 159.4 + q, 12.1), .34 * M, "dark", seg=6)
        s.obox(V(x, 159.4, 10.85), (.55 * M, .95 * M, .3 * M), "super")
    for x in (-21.3, -25.6): s.cylinder(V(x, 182.9, 12.4), V(x, 182.9, 13.0), .3 * M, "super", seg=6); bola(s, x, 182.9, 13.4, .5, "dark", N=8)
    # chimenea, con la boca negra y tres salidas
    P = rect(-27.6, -20.9, 146.0, 156.0, 1.2); P = bloque(s, P, 8.5, 14.6, "chim", .75, False, key="chim"); P = bloque(s, P, 14.6, 16.0, "negro", .2, "negro")
    for m in (148.6, 151.0, 153.4): s.cylinder(V(-24.25, m, 15.9), V(-24.25, m, 16.9), .8 * M, "negro", seg=10)
    for sx in (-1, 1):                                                  # tomas de aire con lamas en relieve y tubos
        x = -24.25 + sx * 3.25
        for m in (148.4, 151.0, 153.6):
            s.obox(V(x, m, 10.4), (.28 * M, 1.05 * M, 1.5 * M), "toma"); [s.obox(V(x + sx * .3, m, z), (.1 * M, .95 * M, .09 * M), "claro2") for z in (9.3, 9.85, 10.4, 10.95, 11.5)]
        s.cylinder(V(x - sx * .3, 146.9, 8.6), V(x - sx * .55, 146.9, 14.2), .14 * M, "gris", seg=6); s.cylinder(V(x - sx * .3, 155.1, 8.6), V(x - sx * .55, 155.1, 14.2), .14 * M, "gris", seg=6)
    bloque(s, rect(-26.6, -21.9, 156.3, 157.0), 8.5, 12.2, "chim", .1, "techo")
    # popa de la isla: torre pequeña con el radar giratorio de largo alcance
    P = rect(-27.3, -19.9, 132.9, 140.1, 1.5); P = bloque(s, P, 8.4, 13.2, "torre2", .75, False, key="torre2"); bloque(s, encoge(P, -.3), 13.2, 13.5, "isla", 0, "techo", True); s.cylinder(V(-23.6, 136.5, 13.5), V(-23.6, 136.5, 15.3), .95 * M, "super", seg=10); s.cylinder(V(-23.6, 136.5, 15.3), V(-23.6, 136.5, 15.7), 1.25 * M, "gris", seg=10)
    P8 = rect(-26.9, -20.3, 133.3, 139.7, 1.2); R([(x, m, 13.5) for x, m in P8 + P8[:1]], .95)
    w = math.radians(28); G = lambda a, d, h: V(-23.6 + a * math.cos(w) + d * math.sin(w), 136.5 - a * math.sin(w) + d * math.cos(w), 17.5 + h); j = G(0, 0, 0)
    F_, B_ = [G(a, .45 - .14 * h, h) for a, h in ((-4.1, -1.2), (4.1, -1.2), (4.1, 1.2), (3.5, 1.8), (-3.5, 1.8), (-4.1, 1.2))], [G(a, -.15 - .14 * h, h) for a, h in ((-4.1, -1.2), (4.1, -1.2), (4.1, 1.2), (3.5, 1.8), (-3.5, 1.8), (-4.1, 1.2))]
    s.face(F_, "antena", j, chart="antena_f"); s.face(B_, "antena2", j)
    for i in range(6): k = (i + 1) % 6; s.face([F_[i], F_[k], B_[k], B_[i]], "gris", j)
    for a in (-2.6, 0, 2.6): s.obox(G(a, -.45, 0), (.14 * M, .25 * M, 1.5 * M), "gris", yaw=-28)
    s.obox(G(0, -.5, -.3), (3.4 * M, .2 * M, .16 * M), "gris", yaw=-28); s.cylinder(V(-23.6, 136.5, 15.6), G(0, -.4, -.4), .35 * M, "gris", seg=6)
    # entre las dos torres: antena grande de satelite, palo con radar de navegacion y barandilla
    s.cylinder(V(-25.9, 143.0, 8.6), V(-25.9, 143.0, 9.8), .9 * M, "super", seg=10); bola(s, -25.9, 143.0, 11.2, 1.7, N=14)
    viga((-20.9, 143.0, 8.6), (-20.9, 143.0, 17.4), .24, "super", 8); viga((-20.9, 143.0, 17.4), (-20.9, 143.0, 20.4), .08)
    for z, r in ((13.6, 1.1), (16.6, .8)): s.cylinder(V(-20.9, 143.0, z), V(-20.9, 143.0, z + .15), r * M, "super", seg=8)
    for q in (-1, 1): viga((-20.9, 143.0, 15.4), (-20.9 + q * 1.5, 143.0, 15.4), .06); viga((-20.9 + q * 1.5, 143.0, 14.9), (-20.9 + q * 1.5, 143.0, 16.2), .05, n=3); viga((-20.9 + q * 1.3, 143.0 - .9, 8.6), (-20.9, 143.0, 12.4), .08, "super")
    s.obox(V(-20.9, 143.0, 14.5), (1.25 * M, .15 * M, .17 * M), "claro", yaw=-35); viga((-20.9, 143, 13.7), (-20.9, 143, 14.4), .2); R([(-18.9, 158.0, 8.6), (-18.9, 136.0, 8.6), (-20.9, 132.6, 8.6), (-26.0, 132.6, 8.6), (-28.0, 136.0, 8.6), (-28.0, 160.0, 8.6)])
    relieve(s)
    # bandera en el pico del palo de popa de la torre
    viga((cx, cm + .4, zt + 4.2), (cx, cm - 4.3, zt + 5.8), .08)
    for sx in (1, -1): s.face([(cx * M + sx * .12, *V(0, a, b)[1:]) for a, b in ((cm - 4.3, zt + 1.5), (cm - 8.7, zt + 1.1), (cm - 8.7, zt + 4.0), (cm - 4.3, zt + 4.4))], "flag", (cx * M - sx, *V(0, cm, 25)[1:]), chart="bandera_%d" % sx)
    viga((cx, cm - 4.25, zt + .9), (cx, cm - 4.25, zt + 5.8), .05, n=3)

def relieve(s):
    """Lo que sobresale de las paredes de la isla: puertas, tomas de aire, tubos, escalas, focos, pasarelas y puestos contra incendios."""
    for sx, x0 in ((1, -18.0), (-1, -28.9)):
        W = lambda z: x0 - sx * .0988 * z                               # pared de la isla a la altura z
        def pieza(m, z, l, h, g, k): s.obox(V(W(z) + sx * g * .4, m, z), (g * M, l * M, h * M), k)
        for m in (134.9, 148.0, 158.5, 177.0): pieza(m, 1.15, .55, 1.1, .12, "super"); pieza(m, 1.15, .42, .95, .17, "puerta")
        for m, z in ((139.0, 2.9), (162.4, 2.9), (162.4, 5.4), (141.8, 2.9)):
            pieza(m, z, 1.25, .8, .2, "toma"); [pieza(m, z + q, 1.2, .07, .34, "claro2") for q in (-.55, -.18, .18, .55)]
        for m in (136.0, 145.6, 160.7, 165.2): s.cylinder(V(W(0) + sx * .2, m, 0), V(W(8.2) + sx * .2, m, 8.2), .1 * M, "gris", seg=5)
        for m in (136.1, 146.6, 160.2, 178.4): pieza(m, .75, .35, .55, .22, "rojo")          # contra incendios
        for m in (149.9, 164.1, 175.6): pieza(m, 2.5, .38, .38, .14, "naranja")
        for m in (143.0, 153.0, 164.9, 177.6): pieza(m, 7.25, .5, .22, .45, "super"); pieza(m, 7.2, .42, .14, .6, "luz")          # focos de la cubierta
        # pasarela volada con escala
        a, b, z = 137.0, 145.0, 5.0; x = W(z); s.prism(min(x, x + sx * 1.25) * M, max(x, x + sx * 1.25) * M, Y(b), Y(a), (FD + z - .15) * M, (FD + z) * M, "super", bottom=True); baranda(s, [V(x + sx * 1.15, a + .1, z), V(x + sx * 1.15, b - .1, z)], 1.05 * M)
        m = a + 1.2
        while m < b: cinta(s, V(x, m, z - 1.3), V(x + sx * 1.1, m, z - .1), .07 * M, "super"); m += 3.1
        for q in (.35, 1.0): cinta(s, V(W(0) + sx * q, b + 3.6, 0), V(x + sx * (q + .15), b - .3, z), .09 * M, "super")
    for x in (-24.9, -23.4, -21.9): s.cylinder(V(x, 183.9, 1.5), V(x, 183.55, 7.9), .09 * M, "gris", seg=5)
    s.obox(V(-23.4, 183.95, 1.15), (.6 * M, .14 * M, 1.1 * M), "puerta")

# ----------------------------------------------------------------------------- armas, botes y equipo de los costados
def plataforma(s, sx, P, z):
    """Repisa pegada al costado: P = lista de (x, m) de la parte de fuera; la panza baja hacia el casco."""
    a, b = P[0][1], P[-1][1]; h = lambda m, zz: manga(m, FD + zz) - .3; c = V(sx * (h(a, z) + 2), (a + b) / 2, z - 1); O = [(h(a, z), a)] + P + [(h(b, z), b)]
    s.face([V(sx * x, m, z) for x, m in O], "suelo", (c[0], c[1], -900))
    for (x, m), (u, n) in zip(O, O[1:]):
        if max(x, u) > h(m, z) + .1: s.face([V(sx * x, m, z - 1.0), V(sx * u, n, z - 1.0), V(sx * u, n, z), V(sx * x, m, z)], "pared", c)
    f = lambda x, m: (h(m, z - 4.6) + .0, m) if x > h(m, z) + .01 else (h(m, z), m)
    for (x, m), (u, n) in zip(O[1:-1], O[2:-1]): s.face([V(sx * x, m, z - 1.0), V(sx * u, n, z - 1.0), V(sx * f(u, n)[0], n, z - 4.6), V(sx * f(x, m)[0], m, z - 4.6)], "panza", V(0, m, 40))
    for x, m in (P[0], P[-1]): q = -1 if m == a else 1; s.face([V(sx * h(m, z), m, z - 1.0), V(sx * x, m, z - 1.0), V(sx * f(x, m)[0], m, z - 4.6)], "panza", V(0, m - q * 9, z))
    baranda(s, [V(sx * (x - .15), m, z) for x, m in O[1:-1]], 1.05 * M)
def torreta(s, x, m, z, yaw):
    """Cañon antiaereo cercano, de caja facetada."""
    c, n = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); G = lambda a, d, h: V(x + d * c + a * n, m + a * c - d * n, z + h)
    s.cylinder(V(x, m, z), V(x, m, z + .5), 1.25 * M, "super", seg=10); B = [(1.5, .55), (.5, 1.15), (-1.4, 1.15), (-1.7, .7)]; B += [(a, -d) for a, d in B[::-1]]; t = [(a * .62 - .1, d * .6) for a, d in B]; k = G(0, 0, 1.3)
    for i in range(8): j = (i + 1) % 8; s.face([G(*B[i], .5), G(*B[j], .5), G(*t[j], 2.3), G(*t[i], 2.3)], "torreta", k)
    s.face([G(*p, 2.3) for p in t], "torreta_top", k); s.cylinder(G(.9, 0, 1.45), G(4.1, 0, 2.0), .1 * M, "barrel", seg=6); s.cylinder(G(3.6, 0, 1.92), G(4.15, 0, 2.02), .17 * M, "barrel", seg=6); s.cylinder(G(-.6, 0, 2.3), G(-.6, 0, 2.9), .35 * M, "dark", seg=8)
def costados(s):
    # cuatro repisas: las de proa llevan los misiles y un cañon; las de popa, un cañon
    for sx, P, z, x, m, w in ((1, [(21.5, 207.0), (24.0, 209.5), (24.0, 221.0), (21.5, 224.0)], -5.2, 20.7, 220.0, 20), (-1, [(21.5, 205.5), (24.0, 208.0), (24.0, 219.5), (21.5, 222.5)], -5.2, 20.7, 218.5, -20),
                              (1, [(19.0, 15.5), (21.6, 17.7), (21.6, 26.0), (19.0, 28.3)], -5.0, 18.4, 21.8, 150), (-1, [(19.0, 21.0), (21.6, 23.2), (21.6, 31.5), (19.0, 33.8)], -5.0, 18.4, 27.3, -150)):
        plataforma(s, sx, P, z); torreta(s, sx * x, m, z, w)
        if m > 100:
            a = m - 9.6; s.prism(min(sx * 17.6, sx * 22.6) * M, max(sx * 17.6, sx * 22.6) * M, Y(a + 6.0), Y(a), (FD + z) * M, (FD + z + 1.1) * M, "vls")
    # espejo de aterrizaje, en la banda de babor, y puesto del oficial de señales
    m = 92.0; x = borde(1, m); s.prism((x - .4) * M, (x + 2.4) * M, Y(m + 2.2), Y(m - 2.2), (FD - 1.6) * M, (FD - 1.2) * M, "super", bottom=True); s.obox(V(x + 1.2, m, .5), (1.9 * M, .18 * M, .14 * M), "verde"); s.obox(V(x + 1.2, m, .7), (.3 * M, .22 * M, 1.3 * M), "ambar"); s.cylinder(V(x + 1.2, m + .5, -1.2), V(x + 1.2, m + .5, .9), .14 * M, "super", seg=5)
    m = 36.0; x = borde(1, m); s.prism((x - .4) * M, (x + 2.2) * M, Y(m + 3), Y(m - 3), (FD - 1.3) * M, (FD - 1.0) * M, "super", bottom=True); baranda(s, [V(x - .1, m + 2.9, -1.0), V(x + 2.1, m + 2.9, -1.0), V(x + 2.1, m - 2.9, -1.0), V(x - .1, m - 2.9, -1.0)], 1.05 * M)
    # balsas en grupos, sobre la pared de los voladizos
    for sx, L in ((1, (58.0, 76.0, 108.0, 155.0, 172.0, 189.0)), (-1, (58.0, 134.0, 176.0, 189.0))):
        for m0 in L:
            for i in range(5):
                m = m0 + i * 1.75; x = sx * (borde(sx, m) + .25); s.cylinder(V(x, m + .72, -3.0), V(x, m - .72, -3.0), .44 * M, "bidon", seg=6); s.face([(p[0], p[1] - 1.44 * M, p[2]) for p in s.faces[-1]["pts"]], "bidon", V(x, m, -3.0))
                for f in s.faces[-8:]: f["liso"] = True
    # botes semirrigidos en sus nichos
    for sx, m in ((1, 130.0), (-1, 161.0)): s.boat(V(sx * (borde(sx, m) - .55), m, -4.6), 10.5 * M, 3.0 * M, 1.5 * M, "bote"); [cinta(s, V(sx * (borde(sx, m) - .5), m + q, -1.1), V(sx * (borde(sx, m) - .5), m + q, -3.2), .07 * M, "dark") for q in (-3.0, 3.0)]
    # pasarelas de babor bajo el canto, con taquillas, y puestos de proa
    for sx, a, b in ((1, 50.5, 87.5), (1, 101.0, 146.0), (1, 150.0, 195.0), (1, 218.0, 250.0), (-1, 217.0, 250.0), (-1, 131.0, 156.0), (-1, 167.0, 196.0)):
        N = max(1, round((b - a) / 11)); E = [a + (b - a) * i / N for i in range(N + 1)]; z = -2.0 if a < 210 else -1.9; w = 1.9 if a < 210 else 1.5; L = [(borde(sx, m) + w - .45, m) for m in E]
        for (u, m), (v, n) in zip(L, L[1:]):
            d = 2.2 if a < 210 else 2.6; c = V(0, (m + n) / 2, z - .1)
            s.face([V(sx * (u - d), m, z), V(sx * u, m, z), V(sx * v, n, z), V(sx * (v - d), n, z)], "suelo", (0, c[1], -9999)); s.face([V(sx * (u - d), m, z - .2), V(sx * u, m, z - .2), V(sx * v, n, z - .2), V(sx * (v - d), n, z - .2)], "under", (0, c[1], 9999)); s.face([V(sx * u, m, z - .2), V(sx * v, n, z - .2), V(sx * v, n, z), V(sx * u, m, z)], "gris", c); s.faces[-1]["liso"] = True
            cinta(s, V(sx * (u - 1.6), m + .3, z - 1.6), V(sx * (u - .1), m + .3, z - .15), .07 * M, "dark")
        for u, m in (L[0], L[-1]): s.face([V(sx * (u - 2.2), m, z - .2), V(sx * u, m, z - .2), V(sx * u, m, z), V(sx * (u - 2.2), m, z)], "gris", V(0, (a + b) / 2, z))
        baranda(s, [V(sx * (u - .08), m, z) for u, m in L], 1.05 * M); rnd = random.Random(int(a)); m = a + 2
        while m < b - 2:
            k = rnd.choice(("gris", "super", "claro", "rojo", "dark", "gris", "claro2")); l = rnd.uniform(.3, .8); h = rnd.uniform(.35, .6); s.obox(V(sx * (borde(sx, m) + .35), m, z + h), (.28 * M, l * M, h * M), k); m += l * 2 + rnd.uniform(1.5, 4.5)
    # costillas y traca horizontal en la pared de los voladizos
    for sx, a, b in VOL:
        m = math.ceil((a + 3) / 6) * 6.0; bt = 130.0 if sx > 0 else 161.0
        while m < min(b - 3, 202 if sx > 0 else 197):
            h = costado(m, ZK); e = borde(sx, m) - .7
            if e - h > 4 and abs(m - bt) > 7: zi = ZS + (1 - min(1.0, (e - h) / 7)) * 2.6 - FD; s.prism(min(sx * (e - .2), sx * (e + .42)) * M, max(sx * (e - .2), sx * (e + .42)) * M, Y(m + .14), Y(m - .14), (FD + zi + .05) * M, (FD - 2.75) * M, "costilla")
            m += 6
    for sx in (1, -1):                                                  # cinton del casco y quilla de balance
        L = [m for m in (18, 30, 44, 58, 75, 100, 125, 150, 172, 184, 194, 203, 211, 219)]
        for z in (4.3, 6.7):
            for a, b in zip(L, L[1:]): s.face([C(sx * (costado(a, z) + .16), a, z - .12), C(sx * (costado(b, z) + .16), b, z - .12), C(sx * (costado(b, z) + .16), b, z + .12), C(sx * (costado(a, z) + .16), a, z + .12)], "gris", (0, Y((a + b) / 2), z * M)); s.faces[-1]["liso"] = True
        # ancla en su escoben
        m, z = 251.6, 10.4; x = costado(m, z); s.obox(C(sx * (x + .12), m, z), (.16 * M, .2 * M, 1.0 * M), "dark"); s.obox(C(sx * (x + .1), m, z - .85), (.2 * M, 1.1 * M, .2 * M), "dark"); [s.obox(C(sx * (x + .15), m + q * .95, z - .4), (.14 * M, .2 * M, .6 * M), "dark", inset=.5) for q in (-1, 1)]
        # escala real recogida y tomas de combustible
        m0 = 186.0 if sx > 0 else 142.0; x = costado(m0, 6.0) + .35; s.obox(C(sx * x, m0, 6.0), (.28 * M, 6.0 * M, .28 * M), "claro2"); [s.obox(C(sx * x, m0 + q, 6.3), (.32 * M, .35 * M, .45 * M), "super") for q in (-5.6, 5.6)]
    # estacion de aprovisionamiento en la mar: postes en A a estribor
    for m in (137.5, 173.5): x = borde(-1, m) + .1; [cinta(s, V(-x, m + q, -3.6), V(-(x + 1.5), m, 1.2), .13 * M, "super") for q in (-1.3, 1.3)]; s.obox(V(-(x + 1.5), m, 1.2), (.3 * M, .4 * M, .25 * M), "dark")
    # grua plegada en el canto de estribor, entre los dos ascensores
    gx, gm = -28.0, 104.6; s.cylinder(V(gx, gm, -.9), V(gx, gm, 2.3), .95 * M, "super", seg=12); s.obox(V(gx, gm, 3.1), (1.15 * M, 1.25 * M, .85 * M), "super", inset=.2); s.obox(V(gx + .2, gm - .2, 3.3), (1.0 * M, .5 * M, .45 * M), "cristal")
    a, b = (gx, gm - .9, 3.0), (gx - .3, 93.4, 1.2); pz = lambda u, w, h: V(a[0] + (b[0] - a[0]) * u + w * (1 - .55 * u), a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u + h * (1 - .55 * u))
    for w, h in ((-.5, 0), (.5, 0), (0, 1.0)): cinta(s, pz(0, w, h), pz(1, w, h), .12 * M, "ambar")
    for i in range(8):
        for w in (-.5, .5): cinta(s, pz(i / 8, w, 0), pz((i + .5) / 8, 0, 1.0), .06 * M, "ambar"); cinta(s, pz((i + .5) / 8, 0, 1.0), pz((i + 1) / 8, w, 0), .06 * M, "ambar")
    s.cylinder(V(gx - .3, 93.6, -.1), V(gx - .3, 93.6, 1.2), .2 * M, "dark", seg=6)
    # radomos y antenas planas en repisas del canto
    for sx, m, r in ((1, 96.8, .95), (1, 148.0, 1.15), (1, 197.5, .8), (-1, 65.0, 1.05), (-1, 129.6, .8), (-1, 199.5, .95)):
        x = borde(sx, m) + 1.15; s.cylinder(V(sx * x, m, -2.6), V(sx * x, m, -1.0), r * .8 * M, "super", seg=8); s.cylinder(V(sx * (x - .9), m, -3.9), V(sx * x, m, -2.6), .35 * M, "super", seg=6); bola(s, sx * x, m, -.9 + r * .75, r, N=10)
    # antenas de latigo del canto
    for sx, m, l in ((1, 47, 8), (1, 120, 9), (1, 146, 8), (1, 232, 7), (1, 246, 7), (-1, 64, 8), (-1, 101, 8), (-1, 134, 9), (-1, 232, 7), (-1, 246, 7)): x = borde(sx, m); cinta(s, V(sx * x, m, -.6), V(sx * (x + l * .42), m, l * .9 - .6), .05 * M, "claro")

def equipo(s):
    """Lo fijo de la cubierta: pantalla contra el chorro levantada, cables de frenado, trampillas, puestos y luces. Sin vehiculos ni aeronaves."""
    (x0, m0), (x1, m1) = CAT[0]; L = math.hypot(x1 - x0, m1 - m0); u = ((x1 - x0) / L, (m1 - m0) / L); n = (u[1], -u[0]); q = lambda a, w, z: V(x0 - u[0] * a + n[0] * w, m0 - u[1] * a + n[1] * w, z)
    for w in (-3.35, 0, 3.35):                                          # tres paños a 50 grados, con sus tirantes
        A, B, D, E = q(9.0, w - 1.6, .05), q(9.0, w + 1.6, .05), q(11.7, w + 1.6, 3.2), q(11.7, w - 1.6, 3.2); k = q(10.35, w, 1.6); s.face([A, B, D, E], "chorro", tuple(2 * k[i] - q(6, w, 5)[i] for i in range(3)), chart="chorro%d" % (w > 0)); z = [tuple(p[i] + (q(.25, 0, -.18)[i] - q(0, 0, 0)[i]) for i in range(3)) for p in (A, B, D, E)]; s.face(z, "gris", q(4, w, 6))
        for a, b in ((A, B), (B, D), (D, E), (E, A)): i = (A, B, D, E).index(a); j = (A, B, D, E).index(b); s.face([a, b, z[j], z[i]], "gris", k)
        for o in (-1.0, 1.0): s.cylinder(q(13.9, w + o, .05), q(11.3, w + o, 2.6), .13 * M, "claro2", seg=5)
    for m in (46, 58, 70):                                              # cables de frenado, un poco levantados
        a, b = (eje(m, 10.8), m - 10.8 * ANG), (eje(m, -10.8), m + 10.8 * ANG); s.cylinder(V(*a, .12), V(*b, .12), .06 * M, "dark", seg=4); [s.cylinder(V(*p, 0), V(*p, .3), .42 * M, "dark", seg=8) for p in (a, b)]
    for x, m, a, b in MONTA: s.prism((x - a) * M, (x + a) * M, Y(m + b), Y(m - b), FD * M, (FD + .16) * M, "montacargas")
    for x, m in ((-5.2, 199.0), (eje(160, 11.8), 160.0)): s.obox(V(x, m, .22), (1.0 * M, 1.5 * M, .22 * M), "super", inset=.3); s.obox(V(x, m, .55), (.55 * M, .9 * M, .16 * M), "cristal", inset=.35)          # puestos de mando de las catapultas
    for x, m, k in ((-27.4, 189.0, "rojo"), (-27.4, 190.6, "gris"), (-27.6, 128.9, "gris"), (-27.6, 58.0, "rojo"), (-27.6, 59.8, "gris"), (-27.6, 61.6, "gris"), (31.9, 176.0, "rojo"), (31.9, 177.6, "gris"), (-27.4, 196.0, "gris"), (-27.6, 94.6, "gris")): s.obox(V(x, m, .32), (.35 * M, .5 * M, .32 * M), k)
    # antenas de comunicaciones abatidas en celosia, fuera del canto
    for sx, m in ((1, 64.0), (1, 82.0), (1, 110.0), (-1, 46.0), (-1, 152.0), (1, 226.0), (-1, 226.0)):
        x = borde(sx, m) + .6; a, b = V(sx * x, m, -1.3), V(sx * (x + 5.2), m + .4, 4.6)
        for o in (-.28, .28): cinta(s, (a[0], a[1] + o * M, a[2]), (b[0], b[1] + o * .4 * M, b[2]), .07 * M, "claro2")
        for i in range(6): t = lambda f, o: tuple(a[j] + (b[j] - a[j]) * f + (o * (1 - .6 * f) * M if j == 1 else 0) for j in range(3)); cinta(s, t(i / 6, -.28), t((i + 1) / 6, .28), .035 * M, "claro2")
def build():
    s = sg.Ship(); CASCO.clear(); BOLAS.clear(); casco(s); cubierta(s); voladizos(s); ascensores(s); isla(s); costados(s); equipo(s)
    LISAS = {"under", "panza", "dark", "mastil", "rail", "claro", "claro2", "viva", "bronce", "negro", "super", "gris", "barrel", "castillo", "suelo", "dentro", "verde", "ambar", "rojo", "naranja", "toma", "puerta", "luz", "cristal", "costilla", "hsuelo", "htecho", "hpared", "montacargas", "canto"}
    for f in s.faces:
        k = f["kind"]
        if k in ("vent", "flag", "panel"): f["esc"] = 2.0
        elif k in ("tower", "rad", "spire", "chorro") or f["chart"] in ("espejo", "isla_0", "isla_4", "antena_f"): f["esc"] = 1.6
        if k in LISAS or k[-4:] == "_top" and k[:-4] in LISAS: f["liso"] = True
    return s

# ----------------------------------------------------------------------------- pintura
GRIME = .5
GRIS = sg.NAVY                             # gris de la Armada, como el L-61 y la F-110
PLAIN = {"isla", "vent", "torre2", "chim", "torreta", "torreta_top", "vls", "tower", "rad", "spire", "panel", "aleron_top", "antena", "antena2", "chorro", "hull_s", "hull_p", "roda", "pared", "tapa", "espejo"}
COLOURS = {k: GRIS for k in PLAIN | {"tapa", "roda", "hull_s", "hull_p", "pared", "espejo", "super"}}
COLOURS |= {"fdeck": (82, 85, 87), "fd_edge": (112, 115, 114), "under": (70, 73, 72), "panza": (98, 101, 99), "techo": (108, 111, 110), "super_top": (118, 121, 119), "castillo": (92, 92, 90), "suelo": (92, 94, 93), "fondo": (70, 73, 74), "dentro": (92, 95, 94), "hangar": (38, 41, 44),
            "red": (58, 61, 62), "rail": (140, 143, 141), "mastil": (96, 99, 98), "claro": (186, 189, 187), "claro_top": (186, 189, 187), "radome": (206, 208, 206), "negro": (38, 40, 42), "viva": (118, 44, 38), "viva_top": (118, 44, 38), "bronce": (168, 138, 78), "bidon": (206, 208, 205),
            "torreta_top": (146, 149, 146), "vls_top": (92, 95, 95), "bote": (150, 153, 149), "bote_top": (58, 60, 61), "verde": (70, 150, 96), "verde_top": (70, 150, 96), "ambar": (226, 168, 56)}
COLOURS |= {"gris": (122, 125, 123), "claro2": (164, 167, 164), "toma": (56, 59, 60), "puerta": (96, 99, 98), "luz": (238, 236, 216), "rojo": (172, 42, 36), "naranja": (216, 98, 40), "cristal": (30, 38, 44), "costilla": (126, 129, 127), "hsuelo": (80, 82, 81), "htecho": (50, 53, 55), "hpared": (106, 109, 107),
            "hfondo": (100, 103, 101), "montacargas": (112, 115, 115), "chorro": (116, 118, 114), "antena": (54, 58, 62), "antena2": (72, 76, 78), "aleron_top": (102, 105, 104), "canto": (84, 87, 87), "panel": (116, 119, 118), "plataf": (80, 83, 85), "dark": (48, 50, 52)}
COLOURS |= {k + "_top": COLOURS[k] for k in ("gris", "claro2", "toma", "puerta", "luz", "rojo", "naranja", "cristal", "costilla", "ambar", "verde", "canto", "dark")} | {"montacargas_top": (98, 101, 100), "super_top": (120, 123, 121)}
E1, E2 = ASC
def tinta(img, u, v, k):
    """Oscurece o aclara (k) un rectangulo de la textura, respetando lo que hay debajo."""
    b = (int(min(u[0], v[0])), int(min(u[1], v[1])), int(max(u[0], v[0])) + 1, int(max(u[1], v[1])) + 1); img.paste(img.crop(b).convert("RGB").point(lambda x: min(255, int(x * k))).convert("RGBA"), b[:2])
def chapas(img, c, density, semilla):
    """Planchas del forro: cada una con su tono, juntas finas y regueros suaves que bajan de ellas."""
    import numpy as np
    x0, y0 = int(c["px"]) - 1, int(c["py"]) - 1; w, h = int(c["w"]) + 3, int(c["h"]) + 3; A = np.asarray(img.crop((x0, y0, x0 + w, y0 + h)).convert("RGB")).astype(np.float32); R = np.random.default_rng(semilla); k = density * c["k"]
    yy, xx = np.mgrid[0:h, 0:w] / k; f = np.floor(yy / 11.5).astype(int); O = R.uniform(0, 40, f.max() + 2)[f]; g = np.floor((xx + O) / 40.0).astype(int); T = R.normal(0, .022, (f.max() + 2, g.max() + 2)); v = 1 + T[f, g]
    v *= np.where(((xx + O) % 40.0) < 1.05 / k, .93, 1.0); v *= np.where((yy % 11.5) < 1.05 / k, .90, 1.0); z = R.random(w); z = np.where(z > .86, .93 + .05 * R.random(w), 1.0); v *= 1 - (1 - z)[None, :] * np.clip((yy % 22) / 22, 0, 1)
    img.paste(Image.fromarray(np.clip(A * v[..., None], 0, 255).astype(np.uint8)).convert("RGBA"), (x0, y0))
def extra(img, d, charts, density, to_px):
    for i, c in enumerate(charts):
        if c["key"] in ("hull_s", "hull_p", "roda", "espejo") or str(c["key"]).startswith(("vol_", "tapa")): chapas(img, c, density, 50 + i)
    WIN, NEG = (26, 31, 36, 255), (30, 31, 33, 255); fuente = lambda h: ImageFont.truetype(sg.FONT, max(6, int(h)))
    for c in charts:                                                # franja negra de la flotacion
        if c["key"] not in ("hull_s", "hull_p", "espejo", "roda"): continue
        for f in c["faces"]:
            zs = [p[2] for p in f["pts"]]
            if max(zs) <= BOOT * M + .02: d.polygon([to_px(c, p) for p in f["pts"]], fill=NEG)
    for key, sx in (("hull_s", 1), ("hull_p", -1)):
        c = sg.chart(charts, key); q = lambda m, z: to_px(c, (sx * 40, Y(m), z * M))
        def caja(a, b, z0, z1, col): u, v = q(a, z0), q(b, z1); d.rectangle((min(u[0], v[0]), min(u[1], v[1]), max(u[0], v[0]), max(u[1], v[1])), fill=col)
        texto(img, q(233.5, 7.3), "R-21", 5.0 * M * density, (196, 199, 196))
        for a, b in ((236.5, 240.0), (242.0, 245.5), (247.5, 250.5)): caja(a, b, 13.2, 14.9, WIN)          # aberturas del castillo cerrado
        caja(250.4, 252.8, 9.5, 12.0, (78, 81, 81, 255))         # escoben y ancla
        for m in (34, 66, 99, 140, 196): tinta(img, q(m, 4.75), q(m + 1.3, 6.5), .8); tinta(img, q(m + .14, 4.9), q(m + 1.16, 6.36), 1.19)
        rnd = random.Random(31 + sx)
        for i in range(30): m, z = rnd.uniform(24, 222), rnd.uniform(2.4, 3.9); tinta(img, q(m - .1, BOOT + .1), q(m + .1, z), .88); caja(m - .2, m + .2, z - .2, z + .2, (52, 55, 56, 255))          # descargas, con su reguero
        for m0 in (16.0, 244.6):                              # columnas de calado
            for k in range(6): caja(m0 - .18, m0 + .18, BOOT + .4 + k * .7, BOOT + .72 + k * .7, (202, 205, 201, 255))
        for m in (206.0, 209.0, 222.0): caja(m, m + 1.5, 11.6, 12.5, WIN)
        for i in range(60): m, z, h = rnd.uniform(12, 222), rnd.uniform(4, 7.4), rnd.uniform(1.0, 4.5); tinta(img, q(m - .05, max(BOOT, z - h)), q(m + .05, z), rnd.uniform(.86, .95))          # regueros finos
        tinta(img, q(183.0, 3.4), q(189.0, 6.2), .84); tinta(img, q(183.3, 3.6), q(188.7, 6.0), 1.12)           # portalon
    c = sg.chart(charts, "espejo"); k = M * density * c["k"]; texto(img, to_px(c, (0, Y(espejo(5.7)), 5.7 * M)), "PRINCESA LEONOR", 1.1 * k, (214, 216, 212)); texto(img, to_px(c, (0, Y(espejo(3.4)), 3.4 * M)), "R-21", 1.1 * k, (214, 216, 212))
    c = sg.chart(charts, "fondo"); q = lambda x, z: to_px(c, (x * M, Y(MP), z * M))
    for x, w, h in ((-9.5, 1.1, 2.2), (-3.2, 1.9, 3.2), (3.2, 1.9, 3.2), (9.5, 1.1, 2.2)): a, b = q(x - w, ZP + .1), q(x + w, ZP + .1 + h); d.rectangle((min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1])), fill=(44, 47, 49, 255))
    for c in charts:
        if str(c["key"]).startswith("vol_"):                        # pared de los voladizos: pasarelas abiertas, nichos y puertas
            sx = int(c["key"][4:]); q = lambda m, z: to_px(c, (sx * 120, Y(m), (FD + z) * M)); rnd = random.Random(7 + sx)
            def caja(a, b, z0, z1, col): u, v = q(a, z0), q(b, z1); d.rectangle((min(u[0], v[0]), min(u[1], v[1]), max(u[0], v[0]), max(u[1], v[1])), fill=col)
            bt = 130.0 if sx > 0 else 161.0; caja(bt - 6.4, bt + 6.4, -5.0, -1.35, (34, 37, 40, 255)); L = [(a, b) for q_, a, b in VOL if q_ == sx]
            for a, b in L:
                m = max(a + 4, 46 if sx > 0 else a + 4)
                while m < min(b, 203 if sx > 0 else 198) - 5:
                    w = rnd.choice((3.4, 5.2, 7.0))
                    if abs(m + w / 2 - bt) > 7 + w / 2 and m + w < b - 2: caja(m, m + w, -2.5, -1.35, (46, 49, 52, 255)); caja(m, m + w, -2.02, -1.94, (128, 131, 129, 255)); [caja(m + w * i / 3 - .05, m + w * i / 3 + .05, -2.5, -1.35, (128, 131, 129, 255)) for i in (1, 2)]
                    m += w + rnd.choice((1.6, 2.6, 4.0))
        elif str(c["key"]).startswith("hangar"):                     # fondo del hangar: puertas, lineas y luces
            n = int(c["key"][6:]); a, b = HUECOS[n]; q = lambda m, z: to_px(c, (-3 * M, Y(m), z * M))
            def caja(a, b, z0, z1, col): u, v = q(a, z0), q(b, z1); d.rectangle((min(u[0], v[0]), min(u[1], v[1]), max(u[0], v[0]), max(u[1], v[1])), fill=col)
            caja(a, b, ZK, ZK + 1.1, (74, 77, 76, 255)); caja(a, b, ZK + 1.1, ZK + 1.3, (206, 160, 60, 255)); caja(a + 5.0, a + 11.6, ZK, 13.4, (62, 65, 66, 255)); [caja(a + 5.0 + i * 1.65 - .05, a + 5.0 + i * 1.65 + .05, ZK, 13.4, (90, 93, 92, 255)) for i in range(5)]
            for m in (a + 1.2, a + 13.2): caja(m, m + 1.1, ZK, ZK + 2.2, (54, 57, 58, 255)); caja(m - .6, m - .1, ZK + 1.6, ZK + 2.3, (176, 46, 40, 255))
            [caja(a + .4 + i * 2.1, a + 1.6 + i * 2.1, 14.5, 14.8, (238, 234, 210, 255)) for i in range(8)]
        elif c["key"] == "plataf":                                     # plataforma del ascensor bajado
            a, b = BAJO; q = lambda x, m: to_px(c, V(x, m, -10)); g = max(2, int(.34 * M * density)); lin = lambda L, col, w=g: d.line([q(*p) for p in L], fill=col, width=w)
            lin([(XA - .5, a + .8), (-29.0, a + .8), (-29.0, b - .8), (XA - .5, b - .8), (XA - .5, a + .8)], (222, 168, 52, 255)); lin([(XA - 1.5, a + 2), (-28.0, b - 2)], (112, 115, 116, 255)); lin([(-28.0, a + 2), (XA - 1.5, b - 2)], (112, 115, 116, 255))
            for i in range(1, 5): lin([(XA, a + i * 3.8), (-29.5, a + i * 3.8)], (64, 67, 69, 255), 1)
        for f in c["faces"]:
            k = f["kind"]; P = [to_px(c, p) for p in f["pts"]]; x0, x1, y0, y1 = min(p[0] for p in P), max(p[0] for p in P), min(p[1] for p in P), max(p[1] for p in P); mt = M * density * c["k"]
            if k == "vent":                                           # ventanas del puente y del control de vuelo
                l = math.dist(P[0], P[1]); n = max(1, round(l / mt / 1.45)); e = lambda u, v: tuple((P[0][i] * (1 - u) + P[1][i] * u) * (1 - v) + (P[3][i] * (1 - u) + P[2][i] * u) * v for i in (0, 1))
                for i in range(n): a, b = (i + .09) / n, (i + .91) / n; d.polygon([e(a, .14), e(b, .14), e(b, .88), e(a, .88)], fill=WIN)
            elif k == "panel": f110.bastidor(img, c, f, to_px)         # bastidores de radar y captadores, como en la F-110
            elif k == "chorro": [d.line((x0, y0 + (y1 - y0) * i / 6, x1, y0 + (y1 - y0) * i / 6), fill=(84, 87, 86, 255), width=max(1, int(mt * .12))) for i in range(1, 6)]; d.rectangle((x0, y0, x1, y0 + .45 * mt), fill=(214, 160, 50, 255)); d.rectangle((x0, y1 - .35 * mt, x1, y1), fill=(40, 42, 44, 255))
            elif k == "antena":                                       # malla del radar de largo alcance
                for i in range(1, 16): x = x0 + (x1 - x0) * i / 16; d.line((x, y0, x, y1), fill=(92, 97, 100, 255), width=1)
                for i in range(1, 7): y = y0 + (y1 - y0) * i / 7; d.line((x0, y, x1, y), fill=(92, 97, 100, 255), width=1)
            elif k == "nada": [d.rectangle((x0 + .25 * (x1 - x0), y1 - (1.2 + i * .55) * mt, x1 - .25 * (x1 - x0), y1 - (.95 + i * .55) * mt), fill=(64, 67, 68, 255)) for i in range(5)]
            elif k == "vls_top":
                for i in range(2):
                    for j in range(8): a, b = x0 + (x1 - x0) * (.08 + .84 * i / 2), y0 + (y1 - y0) * (.05 + .9 * j / 8); d.rectangle((a + 1, b + 1, a + (x1 - x0) * .40, b + (y1 - y0) * .095), fill=(70, 73, 74, 255), outline=(52, 55, 56, 255))
            elif k == "flag":
                F = f["pts"]; e = lambda u, v: tuple(F[0][i] * (1 - u) * (1 - v) + F[1][i] * u * (1 - v) + F[2][i] * u * v + F[3][i] * (1 - u) * v for i in range(3)); eje_v = abs(F[1][2] - F[0][2]) < abs(F[3][2] - F[0][2]); g = (lambda u, v: e(u, v)) if eje_v else (lambda u, v: e(v, u))
                d.rectangle((x0 - 1, y0 - 1, x1 + 1, y1 + 1), fill=(176, 24, 34, 255)); f110.capa(img, c, to_px, lambda D_, px: D_.polygon([px(g(u, v)) for u, v in ((0, .25), (1, .25), (1, .75), (0, .75))], fill=(232, 178, 20, 255)))
    for key, sx in (("isla_0", 1), ("isla_4", -1)):                 # costados de la isla: numeral, portillos y puertas
        c = sg.chart(charts, key); k = M * density * c["k"]; x = -18.0 if sx > 0 else -28.9; q = lambda m, z: to_px(c, (x * M, Y(m), (FD + z) * M))
        def caja(a, b, z0, z1, col): u, v = q(a, z0), q(b, z1); d.rectangle((min(u[0], v[0]), min(u[1], v[1]), max(u[0], v[0]), max(u[1], v[1])), fill=col)
        texto(img, q(171.3, 4.3), "21", 3.9 * k, (212, 214, 210)); [(caja(m - .12, m + .82, 5.28, 6.22, (164, 167, 164, 255)), caja(m, m + .7, 5.4, 6.1, WIN)) for m in (146.5, 149.0, 151.5, 154.0, 156.5, 159.0)]; texto(img, q(152.6, 4.35), "PRINCESA LEONOR", .78 * k, (206, 208, 204)); caja(150.5, 155.5, .1, 3.3, (104, 107, 106, 255)); [caja(150.5, 155.5, z, z + .08, (84, 87, 86, 255)) for z in (.9, 1.7, 2.5)]
    for i in (0, 1): marcas(img, sg.chart(charts, "fdeck_%d" % i), density, to_px)

def texto(img, c, t, h, col, ang=0):
    """Letrero centrado en c con h pixeles de alto de letra, dibujado a cuatro veces el tamaño."""
    f = ImageFont.truetype(sg.FONT, max(8, int(h * 4 / .73))); x0, y0, x1, y1 = f.getbbox(t); z = Image.new("L", (x1 - x0 + 8, y1 - y0 + 8), 0); ImageDraw.Draw(z).text((4 - x0, 4 - y0), t, font=f, fill=255)
    if ang: z = z.rotate(ang, expand=True, resample=Image.BICUBIC)
    z = z.resize((max(1, z.width // 4), max(1, z.height // 4)), Image.LANCZOS); img.paste(Image.new("RGBA", z.size, tuple(col) + (255,)), (int(c[0] - z.width / 2), int(c[1] - z.height / 2)), z)

MONTA = ((-20.6, 192.5, 2.2, 3.4), (-22.0, 99.5, 2.4, 3.6), (-2.5, 138.0, 1.9, 3.0))            # montacargas de armas: x, m y semilados
CAT = (((2.5, 172.0), (3.0, 254.0)), ((eje(112, 5.0), 112.0), (eje(199, 5.0), 199.0)))               # catapultas: cola y salida
def marcas(img, c, density, to_px):
    """Cubierta de vuelo, pintada a cuatro veces el tamaño y reducida."""
    BL, AM, RO, OSC = (226, 226, 220, 255), (222, 168, 52, 255), (178, 58, 50, 255), (54, 57, 59, 255); K = 4
    bx = (max(0, int(c["px"]) - 2), max(0, int(c["py"]) - 2), min(img.width, int(c["px"] + c["w"]) + 3), min(img.height, int(c["py"] + c["h"]) + 3)); lona = img.crop(bx); lona = lona.resize((lona.width * K, lona.height * K), Image.NEAREST); lona = lona.convert("RGB"); d = ImageDraw.Draw(lona, "RGBA"); mt = M * density * c["k"] * K
    def P(x, m): a = to_px(c, V(x, m, 0)); return ((a[0] - bx[0]) * K, (a[1] - bx[1]) * K)
    def tira(x0, m0, x1, m1, w, col):
        L = math.hypot(x1 - x0, m1 - m0); u, v = -(m1 - m0) / L * w / 2, (x1 - x0) / L * w / 2; d.polygon([P(x0 + u, m0 + v), P(x1 + u, m1 + v), P(x1 - u, m1 - v), P(x0 - u, m0 - v)], fill=col)
    def rayas(x0, m0, x1, m1, w, on, off, col, fase=0.0):
        L = math.hypot(x1 - x0, m1 - m0); t = fase
        while t < L: e = min(L, t + on); tira(x0 + (x1 - x0) * t / L, m0 + (m1 - m0) * t / L, x0 + (x1 - x0) * e / L, m0 + (m1 - m0) * e / L, w, col); t += on + off
    def marco(x0, x1, a, b, w, col, on=None, off=0.0):
        Q = ((x0, a), (x0, b), (x1, b), (x1, a))
        for (u, v), (x, z) in zip(Q, Q[1:] + Q[:1]): rayas(u, v, x, z, w, on, off, col) if on else tira(u, v, x, z, w, col)
    def letra(x, m, t, h, col, ang=0): a = P(x, m); texto(lona, a, t, h * mt, col[:3], ang)
    R_ = random.Random(77)
    for i in range(150):                                             # paños de antideslizante de distinta epoca
        x, m, a, b = R_.uniform(-29, 33), R_.uniform(6, 250), R_.uniform(1.5, 7), R_.uniform(3, 16); t = R_.randint(14, 34); d.polygon([P(x, m), P(x, m + b), P(x + a, m + b), P(x + a, m)], fill=(40, 42, 44, t) if i % 5 < 3 else (150, 152, 150, t))
    d.polygon([P(eje(7, -10), 7), P(eje(202, -10), 202), P(eje(202, 10), 202), P(eje(7, 10), 7)], fill=(44, 46, 48, 62))                                  # la pista, mas oscura
    for m in range(8, 260, 3):                                       # puntos de trinca, en cuadricula
        for x in range(-28, 35, 3): a = P(x + .5, m); d.ellipse((a[0] - .17 * mt, a[1] - .17 * mt, a[0] + .17 * mt, a[1] + .17 * mt), fill=(40, 43, 45, 200))
    for k in range(8): g = 2.6 - k * .33; d.polygon([P(-18.0 + g, 131 - g), P(-18.0 + g, 185 + g), P(-29.5, 185 + g), P(-29.5, 131 - g)], fill=(22, 24, 26, 20))          # sombra al pie de la isla
    for m in range(24, 258, 24): tira(-30, m, 35, m, .22, (60, 63, 65, 190))                                    # juntas del revestimiento
    rnd = random.Random(21)
    for i in range(190): m = rnd.uniform(18, 110); x = eje(m, rnd.uniform(-5, 5)); tira(x, m, x + ANG * 14, m + 14, rnd.uniform(.3, .9), (26, 28, 30, rnd.randint(14, 40)))             # rodadura de la toma
    for i in range(60): x, m, r = rnd.uniform(-26, 28), rnd.uniform(20, 245), rnd.uniform(4, 16); tira(x, m, x, m + r, rnd.uniform(.4, 2.2), (34, 36, 38, rnd.randint(6, 14)) if i % 2 else (190, 192, 190, rnd.randint(4, 9)))
    # pista en angulo: bordes, eje a trazos, umbral y cables de frenado
    f = 202.0
    for w in (10.0, -10.0): tira(eje(7, w), 7, eje(f - (0 if w > 0 else -2), w), f - (0 if w > 0 else -2), .75, BL)
    rayas(eje(16), 16, eje(200), 200, .55, 6.0, 4.5, BL); [tira(eje(4.0 + .0, w), 4.0, eje(11.0, w), 11.0, .8, BL) for w in (-7.6, -5.1, -2.6, 2.6, 5.1, 7.6)]
    for m in (46, 58, 70): a, b = eje(m, 10.8), eje(m, -10.8); tira(a, m - 10.8 * ANG, b, m + 10.8 * ANG, .24, (28, 30, 32, 255)); [d.ellipse((*[v - .55 * mt for v in P(x, n)], *[v + .55 * mt for v in P(x, n)]), fill=(44, 47, 49, 255)) for x, n in ((a, m - 10.8 * ANG), (b, m + 10.8 * ANG))]
    rayas(eje(14, -13.4), 14, eje(196, -13.4), 196, .5, 2.0, 1.4, RO); rayas(eje(14, -13.4), 14, eje(196, -13.4), 196, .5, 1.4, 2.0, BL, 2.0)               # limite de aparcamiento
    # catapultas: carril, franjas y pantallas contra el chorro
    for (x0, m0), (x1, m1) in CAT:
        tira(x0, m0, x1, m1, 1.5, (66, 69, 71, 255)); tira(x0, m0, x1, m1, .34, (22, 24, 26, 255)); L = math.hypot(x1 - x0, m1 - m0); u = ((x1 - x0) / L, (m1 - m0) / L); n = (u[1], -u[0])
        for w in (-1.9, 1.9): rayas(x0 + n[0] * w, m0 + n[1] * w, x1 + n[0] * w, m1 + n[1] * w, .28, 3.0, 2.0, AM)
        for w in (-3.7, 3.7): rayas(x0 + n[0] * w, m0 + n[1] * w, x1 - u[0] * 6 + n[0] * w, m1 - u[1] * 6 + n[1] * w, .3, 1.6, 1.6, BL)
        q = lambda a, w: (x0 - u[0] * a + n[0] * w, m0 - u[1] * a + n[1] * w); [tira(x0 + u[0] * t + n[0] * .8, m0 + u[1] * t + n[1] * .8, x0 + u[0] * t - n[0] * .8, m0 + u[1] * t - n[1] * .8, .12, (40, 43, 45, 255)) for t in range(4, int(L), 4)]; Q = [q(9, -5), q(9, 5), q(14.5, 5), q(14.5, -5)]; d.polygon([P(*p) for p in Q], fill=(70, 73, 75, 255))
        for a, b in zip(Q, Q[1:] + Q[:1]): tira(*a, *b, .32, AM)
        for w in (-2.5, 0, 2.5): tira(*q(9, w), *q(14.5, w), .18, OSC)
    # ascensores, con marco a rayas y junta; grua y tomas de la isla
    for a, b in ASC:
        if a == BAJO[0]: tira(XA + .7, a - .6, XA + .7, b + .6, .55, RO); rayas(XA + .7, a - .6, XA + .7, b + .6, .55, .9, .9, BL); continue
        d.polygon([P(x, m) for x, m in ((XA, a), (XA, b), (-29.5, b), (-29.5, a))], fill=(76, 79, 81, 255)); marco(-29.3, XA, a, b, .3, (28, 30, 32, 255)); tira(XA + .7, a - .6, XA + .7, b + .6, .55, RO); rayas(XA + .7, a - .6, XA + .7, b + .6, .55, .9, .9, BL)
        for x0, m0, x1, m1 in ((XA - 1, a + 1, -28.5, b - 1), (-28.5, a + 1, XA - 1, b - 1)): tira(x0, m0, x1, m1, .22, (92, 95, 97, 255))
    rayas(-15.9, 129.6, -15.9, 186.4, .36, 1.0, .9, AM); rayas(-15.9, 186.4, -29.0, 186.4, .36, 1.0, .9, AM); rayas(-15.9, 129.6, -29.0, 129.6, .36, 1.0, .9, AM)
    # lineas de rodaje, de los ascensores a las catapultas, puestos de estacionamiento y montacargas
    for L in (((-15.0, 81.5), (-9.5, 88.0), (-7.0, 100.0), (-5.5, 130.0), (-3.0, 150.0), (1.5, 159.0)), ((-15.0, 117.5), (-10.0, 124.0), (-7.0, 134.0)), ((-7.0, 100.0), (-9.5, 60.0), (-12.5, 44.0)), ((-13.5, 192.0), (-12.0, 206.0), (-9.5, 219.0))):
        for a, b in zip(L, L[1:]): tira(*a, *b, .26, AM)
    for m in (38.0, 46.5, 55.0, 63.5): tira(-22.5, m, -14.5, m + 4.5, .24, BL); tira(-14.5, m + 2.6, -14.5, m + 6.4, .24, BL)
    for m in (190.5, 199.0): tira(-24.5, m + 6, -17.5, m + 2, .24, BL)
    for m in (168.0, 177.0, 186.0, 195.0): tira(eje(m, 11.8), m, min(eje(m, 11.8) + 5, 33.5), m + 2.2, .24, BL) if eje(m, 11.8) < 32 else None
    for x, m, a, b in MONTA: marco(x - a - .35, x + a + .35, m - b - .35, m + b + .35, .32, RO); [rayas(x + q * (a + .35), m - b - .35, x + q * (a + .35), m + b + .35, .32, .8, .8, BL) for q in (-1, 1)]
    for m0, x0_ in ((30, -8.0), (206, 1.0), (70, 20.5)):                # registros y sumideros
        for i in range(6): a = P(x0_ + i * 1.6, m0 + (i % 2) * 2.2); d.rectangle((a[0] - .4 * mt, a[1] - .4 * mt, a[0] + .4 * mt, a[1] + .4 * mt), outline=(46, 49, 51, 255), width=max(1, int(.1 * mt)))
    # puntos de toma de helicopteros
    for i, m in enumerate((94, 126, 158, 190)):
        x = eje(m, -5.0); r = 4.1 * mt; a = P(x, m); d.ellipse((a[0] - r, a[1] - r, a[0] + r, a[1] + r), outline=BL, width=max(2, int(.38 * mt))); letra(x, m, str(4 - i), 3.0, BL)
    # zona de proa: linea de seguridad y numeral grande, que se lee viniendo de popa
    for sx in (1, -1):
        L = [(m, x - 1.1) for m, x in (BAB if sx > 0 else ESTR) if m > (214 if sx > 0 else 212)]; [tira(sx * u, a, sx * v, b, .35, BL) for (a, u), (b, v) in zip(L, L[1:-1])]
    letra(-7.6, 231.0, "21", 6.2, BL)
    tira(-10.5, 2.0, 10.5, 2.0, 1.0, BL)
    img.paste(lona.resize((bx[2] - bx[0], bx[3] - bx[1]), Image.BOX).convert("RGBA"), bx[:2])
