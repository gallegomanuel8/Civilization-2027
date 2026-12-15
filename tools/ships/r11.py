"""R-11 Principe de Asturias (portaaviones ligero), para tools/shipgen.py.

Sistema de coordenadas del generador: Z arriba, proa hacia -Y, flotacion z = 0, babor = +X, estribor = -X. Escala 4,2
unidades por metro y plantilla Hyuga, como el L-61 (tools/ships/jci.py).

Las posiciones se dan en metros desde la popa (0 = espejo, 195,9 = canto de la rampa) y Y(m) las pasa a unidades. Salen de
medir fotos con la camara calibrada y cuadran con los datos publicados: 195,9 m de eslora, 187,5 m entre perpendiculares,
24,3 m de manga, cubierta de vuelo de 176 m, rampa de 46,5 m a 12 grados y ascensores de 18 x 9 y 10 x 15 m.
"""
import math, random
from PIL import Image, ImageDraw, ImageFont
import shipgen as sg

M = 4.2                                    # unidades por metro
ESL = 195.9
Y_STERN = 396.0
def Y(m): return Y_STERN - m * M           # metros desde la popa -> y del modelo
HB, DRAFT = 12.15 * M, 7.0 * M           # la quilla queda a 7 m; los 9,4 m de calado son con la helice
FD = 13.3 * M                              # cubierta de vuelo sobre el agua
T = 0.85 * M                               # canto de la cubierta de vuelo
AFT_DECK = 6.7 * M                         # cubierta de popa
FIN, ESC = 20.6, 15.6                      # ultima seccion entera de la cubierta de vuelo; el costado baja hasta la de popa en ESC
RAMPA, SUBE = 149.4, 4.95 * M              # la rampa empieza a 46,5 m de la proa y sube casi 5 m
ELEV_A = (-7.9, 7.2, 8.3, 19.6)            # ascensor de popa (m): x0, x1 y de popa a proa; vuela sobre el pozo
# canto de popa de la cubierta de vuelo, de babor a estribor (x, m): cortado en diagonal a los dos lados del ascensor
CANTO = ((17.0, 19.6), (9.0, 14.9), (7.6, 14.5), (7.2, 13.8), (5.4, 8.3), (-5.9, 8.3), (-7.9, 13.8), (-8.4, 14.5), (-12.8, 18.8), (-13.5, 20.0))
# pozo del ascensor en la cubierta de popa (x, m), abierto a proa hacia el hangar, y el punto del borde que le toca a cada uno
POZO = ((7.3, 19.8), (7.3, ESC), (7.3, 10.0), (6.3, 6.7), (4.4, 4.9), (2.0, 4.2), (-2.0, 4.2), (-4.4, 4.9), (-6.3, 6.7), (-7.3, 10.0), (-7.3, ESC), (-7.3, 19.8))
FUERA = ((1, 19.8), (1, ESC), (1, 10.0), (1, 5.0), (1, 0), (4.0, None), (-4.0, None), (-1, 0), (-1, 5.0), (-1, 10.0), (-1, ESC), (-1, 19.8))
PERFIL = ((ESC, 6.7), (17.2, 7.3), (18.4, 8.8), (19.2, 11.0), (19.8, 12.45))     # el costado sube en curva hasta la cubierta de vuelo
ELEV_F = (-11.2, -1.9, 87.6, 105.6)       # ascensor de proa (m): x0, x1 y de popa a proa
# borde de la cubierta de vuelo (m desde la popa, m desde crujia): la rampa va desviada a babor
BABOR = ((0, 17.0), (20, 17.0), (92, 15.6), (122, 15.4), (151, 13.7), (ESL, 10.0))
ESTRIBOR = ((0, 13.6), (60, 13.6), (122, 14.2), (132, 13.2), (151, 11.2), (175, 8.2), (ESL, 5.8))

def tramo(P, m):
    for (a, u), (b, v) in zip(P, P[1:]):
        if m <= b: return u + (v - u) * max(0.0, (m - a) / (b - a))
    return P[-1][1]
def borde(sx, m): return tramo(BABOR if sx > 0 else ESTRIBOR, m) * M
def suave(a, b, v): k = min(1.0, max(0.0, (v - a) / (b - a))); return k * k * (3 - 2 * k)

def fd_m(m):                               # altura de la cubierta de vuelo: en la rampa, un arco que acaba a 12 grados
    return FD + SUBE * max(0.0, (m - RAMPA) / (ESL - RAMPA)) ** 2
def fd_z(y): return fd_m((Y_STERN - y) / M)
def tapa(m):                               # canto alto del casco
    if m >= FIN: return fd_m(m) - T
    return AFT_DECK if m <= ESC else FD - T if m >= 19.8 else tramo(PERFIL, m) * M

# ----------------------------------------------------------------------------- casco
ALT = (0.0, 0.16, 0.32, 0.48, 0.62, 0.75, 0.86, 0.94, 1.0)    # niveles de la obra muerta (fraccion de la altura)
def roda(h): return 190.0 + (ESL - 190.0) * h ** 1.9            # la roda sube casi a plomo y se lanza bajo la rampa

def manga(sx, h, m):
    """Semimanga a la altura h (0 = flotacion, 1 = cubierta) y a m metros de la popa: abajo, proa fina; arriba, el borde de la rampa."""
    alto = min(HB * 1.015, borde(sx, m)) if h > 0 else HB
    W = HB + (alto - HB) * h ** 1.5
    if m > 150 and sx > 0: W += max(0.0, borde(1, m) - HB * 1.015) * suave(150, 172, m) * h ** 3    # babor: el casco se abre hasta el borde
    pop = (7.75 + (10.3 - 7.75) * min(1.0, h)) * M
    W = pop + (W - pop) * suave(-12, 52, m)
    t = (roda(h) - m) / (100.0 - 56.0 * h)
    return W * (0.0 if t <= 0 and h < 1 else 1.0 if t >= 1 or h >= 1 else math.sin(t * math.pi / 2) ** (1.15 * (1 - h) ** 0.8))

PUNTA, ROD = 192.0, 190.0                  # punta del bulbo y roda en la flotacion (m)
def obra_viva(sx, m):
    """Media seccion bajo el agua, de la quilla hacia arriba: lista de (semimanga, z). El bulbo forma parte del casco: es una gota
    baja que se abre en la proa y se funde con el costado."""
    cal = 7.0 * min(1.0, 0.08 + 0.92 * max(0.0, m - 3.0) / 62.0)
    n = math.sqrt(max(0.0, 1 - ((m - ROD) / (PUNTA - ROD)) ** 2)) if m > ROD else 1.0
    s = suave(150, 172, m)                                  # de seccion normal a seccion con bulbo
    zc = -4.5; zb = -cal * (1 - s) + (zc - 2.5 * n) * s; alto = 1.8 * n + 2.4 * n * (1 - suave(184.5, 191.0, m)); zt = -0.06 * cal * (1 - s) + (zc + alto) * s
    rx = 1.75 * n * suave(158, 186, m)
    def w(z):
        b = 0.0
        if rx > 0 and zb < z < zt: b = rx * (math.sqrt(max(0.0, 1 - ((z - zc) / (zt - zc)) ** 2)) if z > zc else max(0.0, 1 - ((zc - z) / (zc - zb)) ** 1.9) ** 0.7)
        h = manga(sx, 0, m) / M * (0.05 + 0.95 * math.sin(max(0.0, (z + cal) / cal) * math.pi / 2) ** 0.42) if m < ROD else 0.0
        return (h ** 2.4 + b ** 2.4) ** (1 / 2.4)
    Z = [zb + (zt - zb) * (1 - math.cos(math.pi * k / 6)) / 2 for k in range(7)]
    return [(0.0, zb)] + [(w(z) if k < 5 or m < ROD else 0.0, z) for k, z in enumerate(Z[1:])]

def seccion(sx, m0):
    """Media seccion, de la quilla a la cubierta. m0 es la posicion en la cubierta; cada nivel recorre la eslora desde su punto de la roda."""
    k = min(1.0, max(0.0, (m0 - 70) / (ESL - 70)))
    lanz = lambda z: 2.2 * (1 - z / AFT_DECK) * max(0.0, 1 - m0 / 9.0)        # espejo inclinado
    m = m0 - (ESL - ROD) * k; P = [(sx * w * M, Y(m + lanz(z * M * 0.5)), z * M) for w, z in obra_viva(sx, m)]
    for h in ALT:
        m = m0 - (ESL - roda(h)) * k; z = h * tapa(m0 if h == 1 else m)
        P.append((sx * manga(sx, h, m), Y(m + (lanz(z) if z < AFT_DECK else 0)), z))
    return P

EST = sorted(set([ESL - (ESL - 112.0) * (i / 24) ** 1.5 for i in range(25)] + [0, 3, 5, 10, ESC, 17.2, 18.4, 19.2, 19.8, FIN, 30, 42, 56, 72, 90, RAMPA]), reverse=True)
def casco(s):
    for sx, k in ((1, "hull_s"), (-1, "hull_p")):
        G = [seccion(sx, m) for m in EST]
        for A, B in zip(G, G[1:]):
            for j in range(len(A) - 1):
                P = [A[j], A[j + 1], B[j + 1], B[j]]; P = [p for i, p in enumerate(P) if math.dist(p, P[i - 1]) > 1e-4]
                if len(P) < 3: continue
                c = (0, (A[j][1] + B[j][1]) / 2 + 12, (A[j][2] + A[j + 1][2]) / 2)
                for t in ([P] if len(P) == 3 else [[P[0], P[1], P[2]], [P[0], P[2], P[3]]]):
                    n = sg.norm(sg.cross(sg.sub(t[1], t[0]), sg.sub(t[2], t[0])))
                    s.face(t, k, c, chart="frente" if abs(n[1]) > 0.72 and A[j][1] < Y(170) else k)
        N = [[(sx * w * M, Y(m), z * M) for w, z in obra_viva(sx, m)] for m in (191.75, 191.3, 190.7)] + [G[0][:8]]; p = (0.0, Y(PUNTA), -4.5 * M); N[-1][0] = (0.0, Y(ROD), N[-1][0][2])     # morro del bulbo
        for a, b in zip(N[0], N[0][1:]): s.face([p, a, b], k, (0, Y(188), -18), chart=k)
        for A, B in zip(N, N[1:]):
            for a, b, e, f in zip(A, A[1:], B[1:], B):
                for q in ([a, b, e], [a, e, f]):
                    if len({tuple(round(v, 3) for v in u) for u in q}) == 3 and sg.dot(c0 := sg.cross(sg.sub(q[1], q[0]), sg.sub(q[2], q[0])), c0) > 1e-6: s.face(q, k, (0, Y(187), -18), chart=k)
    L, R = [[seccion(sx, m) for m in EST] for sx in (1, -1)]
    for A, B, C, D in zip(L, L[1:], R, R[1:]):                              # quilla y cubiertas
        if Y(19.8) - 0.1 < A[-1][1] and B[-1][1] < Y(ESC) + 0.1:              # cara interior del costado, a la vista bajo la cubierta de vuelo
            for P, Q, sx in ((A, B, 1), (C, D, -1)): s.face([(P[-1][0] - sx * 3, P[-1][1], AFT_DECK), (Q[-1][0] - sx * 3, Q[-1][1], AFT_DECK), (Q[-1][0] - sx * .6, *Q[-1][1:]), (P[-1][0] - sx * .6, *P[-1][1:])], "interior", (sx * 400, P[-1][1], 40))
    for j in range(len(L[0]) - 1):                                           # espejo
        a, b, c, d = L[-1][j], L[-1][j + 1], R[-1][j + 1], R[-1][j]
        s.face([a, b, c] + ([d] if math.dist(a, d) > .01 else []), "transom", (0, Y(30), 10), chart="transom")

def punto(sx, x, z):
    """Punto del costado de proa a la semimanga x y altura z (m)."""
    a, b = 150.0, ESL
    for _ in range(40):
        m = (a + b) / 2
        if manga(sx, min(1.0, z * M / tapa(m)), m) / M > x: a = m
        else: b = m
    return (sx * x * M, Y(a), z * M)

def proa(s):
    """Escobenes con sus anclas, portas de amarre, redes de la rampa y canto claro."""
    for sx in (1, -1):
        G = lambda x, m, z: (sx * x * M, Y(m), z * M); a, b = G(1.0, 188.7, 8.0), G(5.2, 186.3, 9.7)
        e = [tuple(a[i] + (b[i] - a[i]) * u for i in range(3)) for u in (0, .72, .93, 1)]
        for p, q, u, v in zip(e, e[1:], (2.15, 2.0, 1.8), (2.0, 1.8, 1.45)): tronco(s, p, q, u * M, v * M, "escoben", 14)
        ax = sg.norm(sg.sub(b, a)); f = lambda d: tuple(b[i] + ax[i] * d * M for i in range(3)); s.cylinder(f(-.02), f(.05), .75 * M, "barrel", seg=10)
        c = f(.45); s.cylinder(f(0), f(.6), .22 * M, "ancla", seg=6)                            # ancla: cruz abajo y dos uñas hacia arriba
        s.obox((c[0], c[1], c[2] - .9 * M), (.32 * M, 1.25 * M, .3 * M), "ancla")
        for q in (-1, 1): s.obox((c[0] + sx * .15 * M, c[1] + q * .95 * M, c[2] + .35 * M), (.16 * M, .3 * M, 1.35 * M), "ancla", inset=.75)
        # porta de amarre, con su labio claro abajo
        Q = [punto(sx, x, z) for x, z in ((1.35, 14.3), (2.35, 14.3), (2.35, 15.7), (1.35, 15.7))]; o = lambda p, d: (p[0], p[1] - d, p[2])
        s.face([o(p, .35) for p in Q], "porta", (0, Y(180), 50)); s.face([o(p, .6) for p in (Q[0], Q[1], *[tuple(Q[i][j] + (Q[3 - i][j] - Q[i][j]) * .35 for j in range(3)) for i in (1, 0)])], "labio", (0, Y(180), 50))
        # redes de seguridad a lo largo de la rampa, colgadas del canto hacia fuera
        R = [m for m in EST if 150 < m <= ESL] + [150.0]
        for m1, m0 in zip(R, R[1:]):
            s.face([(sx * (borde(sx, v) + w), Y(v), fd_m(v) + h) for v, w, h in ((m0, 0, -1.2), (m1, 0, -1.2), (m1, 5.2, -.2), (m0, 5.2, -.2))], "red", (0, Y(m0), -900), chart="red_%d" % sx)
    p = punto(1, .02, 12.9); s.cylinder((0, p[1] + .5, p[2]), (0, p[1] - .8, p[2]), .48 * M, "labio", seg=10); s.cylinder((0, p[1] - .7, p[2]), (0, p[1] - 1.0, p[2]), .3 * M, "barrel", seg=8)

def tronco(s, p0, p1, r0, r1, kind, seg):
    """Tronco de cono entre dos puntos, con tapa en p1."""
    ax = sg.norm(sg.sub(p1, p0)); u = sg.norm(sg.cross(ax, (0, 0, 1))); v = sg.cross(ax, u)
    A, B = [[tuple(p[i] + r * (u[i] * math.cos(2 * math.pi * k / seg) + v[i] * math.sin(2 * math.pi * k / seg)) for i in range(3)) for k in range(seg)] for p, r in ((p0, r0), (p1, r1))]; c = tuple((p0[i] + p1[i]) / 2 for i in range(3))
    for k in range(seg): j = (k + 1) % seg; s.face([A[k], A[j], B[j], B[k]], kind, c)
    s.face(B, kind, c)

def cubierta(s):
    E = [m for m in EST if m >= FIN - 0.01]
    for m0, m1 in zip(E, E[1:]):
        y0, y1, z0, z1 = Y(m0), Y(m1), fd_m(m0), fd_m(m1); p0, p1, e0, e1 = borde(1, m0), borde(1, m1), -borde(-1, m0), -borde(-1, m1)
        c = (0, (y0 + y1) / 2, (z0 + z1) / 2 - T / 2)
        s.face([(p0, y0, z0), (p1, y1, z1), (e1, y1, z1), (e0, y0, z0)], "fdeck", c, chart="fdeck")
        for sx, u, v, key in ((1, p0, p1, "fdeck_edge_p"), (-1, e0, e1, "fdeck_edge_s")):
            s.face([(u, y0, z0 - T), (v, y1, z1 - T), (v, y1, z1), (u, y0, z0)], "labio" if m1 > 168 else "fd_edge", c, chart=key)
            h0, h1 = sx * manga(sx, 1, m0), sx * manga(sx, 1, m1)             # lo que vuela sobre el casco
            if abs(u - h0) + abs(v - h1) > 0.05: s.face([(u, y0, z0 - T), (v, y1, z1 - T), (h1, y1, z1 - T), (h0, y0, z0 - T)], "under", (0, y0, z0 + 50), chart="vuelo_%d" % sx)
    p, e, z, y = borde(1, ESL), -borde(-1, ESL), fd_m(ESL), Y(ESL)
    s.face([(e, y, z - T), (p, y, z - T), (p, y, z), (e, y, z)], "labio", (0, y + 10, z))
    # canto de popa, cortado en diagonal, con la plataforma del ascensor volando sobre el pozo
    C = [(x * M, Y(m)) for x, m in CANTO]; n = len(C); ab, es = (borde(1, FIN), Y(FIN)), (-borde(-1, FIN), Y(FIN))
    tira = lambda Q, z, k, ch, c: s.face([(x, y, z) for x, y in Q], k, c, chart=ch)
    V = [(x, Y(FIN)) for x, _ in C]; Q = [[ab, C[0], C[1], V[1]]] + [[V[k], C[k], C[k + 1], V[k + 1]] for k in (1, 2)] + [[V[3], C[3], C[4], C[5], C[6], V[6]], [V[6], C[6], C[7], V[7]], [V[7], C[7], C[8], C[9], es]]
    for q in Q: tira(q, FD, "fdeck", "fdeck", (0, Y(FIN), FD - 50)); tira(q, FD - T, "under", "bajo_popa", (0, Y(FIN), FD + 50))
    L = [ab] + C + [es]
    for k, (a, b) in enumerate(zip(L, L[1:])):
        h = T * (2.6 if 4 <= k <= 6 else 2.1 if k == 1 else 1.0)                   # la plataforma y el saliente de babor llevan mas canto
        s.face([(*a, FD - h), (*b, FD - h), (*b, FD), (*a, FD)], "canto" if h > T else "fd_edge", (0, Y(FIN), FD - h / 2))
    for sx in (1, -1):                                                          # mamparos bajo la cubierta, a los lados del pozo
        x = sx * 7.3 * M; h = sx * manga(sx, 1, 19.8)
        s.face([(x, Y(19.8), AFT_DECK), (h, Y(19.8), AFT_DECK), (h, Y(19.8), FD - T), (x, Y(19.8), FD - T)], "interior", (0, Y(60), 40))

def timon(s):
    """Bajo el agua: quillote, eje, helice de cinco palas y timon."""
    L = lambda m, z, x=0.0: (x * M, Y(m), -z * M)
    Q = [[L(25.0, 2.3, x), L(24.0, 6.6, x), L(66.0, 6.98, x), L(66.0, 6.5, x)] for x in (-.28, .28)]        # quillote: la quilla sigue recta hasta m = 25
    for q, d in ((Q[0], 50), (Q[1], -50)): s.face(q, "viva", (d, Y(40), -15))
    s.face([Q[0][1], Q[0][2], Q[1][2], Q[1][1]], "viva", (0, Y(40), 0)); s.face([Q[0][0], Q[0][1], Q[1][1], Q[1][0]], "viva", (0, Y(40), -15))
    s.cylinder(L(25.0, 4.9), L(12.6, 5.6), 0.35 * M, "viva", seg=8); s.cylinder(L(13.0, 5.6), L(10.6, 5.65), 0.55 * M, "bronce", seg=8)
    s.prism(-.2 * M, .2 * M, Y(15.4), Y(14.2), -5.4 * M, -1.0 * M, "viva"); s.prism(-.35 * M, .35 * M, Y(8.8), Y(3.8), -7.3 * M, -0.7 * M, "viva", bottom=True)
    for k in range(5):
        a = 2 * math.pi * k / 5 + .3; u, w = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a)); R = lambda r, q, dm: (M * (u[0] * r + w[0] * q), Y(11.6 + dm), M * (-5.6 + u[1] * r + w[1] * q))
        P = [R(.5, -.3, -.15), R(1.8, -1.0, -.5), R(3.0, -.4, -.2), R(3.0, .4, .2), R(1.8, 1.0, .5), R(.5, .3, .15)]
        for lado in (-30, 30): s.face([(x, y + lado * .004, z) for x, y, z in P], "bronce", (P[0][0], P[0][1] - lado, P[0][2]), chart="pala%d_%d" % (k, lado))

def popa(s):
    """Cubierta de popa en U alrededor del pozo del ascensor: cañones, barandillas, cabrestantes y grua."""
    U = [(x * M, Y(m)) for x, m in POZO]; B = []
    for a, m in FUERA: B.append((a * M, Y(0)) if m is None else (a * manga(a, 1, m) - a * (0.4 if ESC < m else 0), Y(m)))
    z0 = AFT_DECK - 3.2 * M
    for k in range(len(U) - 1):
        s.face([(*U[k], AFT_DECK), (*U[k + 1], AFT_DECK), (*B[k + 1], AFT_DECK), (*B[k], AFT_DECK)], "castillo", (0, 0, -100), chart="cub_popa")
        a, b = U[k], U[k + 1]; mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2; s.face([(*a, z0), (*b, z0), (*b, AFT_DECK), (*a, AFT_DECK)], "pozo", (mx * 2, my * 2 - Y(12), 20))
    s.face([(x, y, z0) for x, y in U], "pozo", (0, Y(12), -60))
    a, b = U[0], U[-1]; s.face([(*a, z0), (*b, z0), (*b, FD - T), (*a, FD - T)], "pozo", (0, Y(60), 20))                     # boca del hangar
    for x, m0, m1 in ((7.95, 14.6, 16.0), (-7.95, 14.6, 16.0)): s.prism((x - .45) * M, (x + .45) * M, Y(m1), Y(m0), AFT_DECK, FD - T, "guia")      # guias del ascensor
    # barandillas: la del pozo, con el paso abierto a popa, y la del borde
    z = AFT_DECK; pz = [(x * 1.03, y + 1.0, z) for x, y in U[1:-1]]; baranda(s, pz[:5] + [(0.6 * M, pz[4][1], z)]); baranda(s, [(-1.0 * M, pz[5][1], z)] + pz[5:])
    for sx in (1, -1): baranda(s, [(sx * (manga(sx, 1, m) - 1.2), Y(m) - (1.2 if m == 0 else 0), z) for m in (ESC - .5, 10, 5, 0)] + [(0, Y(0) - 1.2, z)])
    for x, m, g in ((8.1, 4.0, 172), (-8.1, 4.0, 188)): meroka(s, x * M, Y(m), z, yaw=g)
    for x in (4.6, -4.6):                                                       # cabrestantes
        s.cylinder((x * M, Y(2.2), z), (x * M, Y(2.2), z + 1.2), 3.2, "labio", seg=10); s.cylinder((x * M, Y(2.2), z + 1.2), (x * M, Y(2.2), z + 4.6), 1.9, "super", seg=8)
        s.cylinder((x * M, Y(2.2), z + 4.6), (x * M, Y(2.2), z + 5.4), 2.8, "super", seg=10)
    for x, m in ((9.3, 7.6), (-9.3, 7.6), (2.2, 1.0), (-2.2, 1.0)):               # bitas
        for q in (-1.5, 1.5): s.cylinder((x * M, Y(m) + (q if abs(x) > 8 else 0), z), (x * M + (q if abs(x) < 8 else 0), Y(m) + (q if abs(x) > 8 else 0), z + 2.2), 0.9, "dark", seg=6)
    s.obox((9.2 * M, Y(13.6), z + 3.2), (3.2, 4.0, 3.2), "labio"); s.obox((8.8 * M, Y(10.6), z + 0.7), (4.2, 4.6, 0.7), "tapa")
    g = lambda m, h: (-9.5 * M, Y(m), z + h)                                     # grua de la lancha, plegada
    for a, b, q in ((g(9.4, 0), g(10.8, 12), 1.1), (g(10.8, 12), g(13.6, 6), 1.0), (g(13.6, 0), g(13.6, 6), 1.2)): s.cylinder(a, b, q, "super", seg=6)
    # balcones bajo las esquinas de la cubierta de vuelo, con balsas
    for sx in (1, -1):
        x0, x1 = sorted((sx * 11.6 * M, sx * (15.4 if sx > 0 else 13.9) * M)); s.prism(x0, x1, Y(23.5), Y(17.8), 10.3 * M, 10.6 * M, "super"); xo = x1 - .5 if sx > 0 else x0 + .5
        baranda(s, [(xo, Y(23.4), 10.6 * M), (xo, Y(17.9), 10.6 * M), (sx * 12.0 * M, Y(17.9), 10.6 * M)], 3.6)
        for m in (18.4, 20.3, 22.2): s.cylinder((xo - sx * 2.4, Y(m), 10.6 * M + 2.4), (xo - sx * 2.4, Y(m + 1.5), 10.6 * M + 2.4), 1.9, "raft", seg=8)

def cinta(s, a, b, g, kind="rail", up=False):
    """Barra fina: una cinta a dos caras, inclinada para que se vea de lado y desde arriba (4 triangulos)."""
    ax = sg.norm(sg.sub(b, a)); u = sg.norm(sg.cross(ax, (0, 0, 1))) if abs(ax[2]) < .9 else (.707, .707, 0); v = sg.norm(sg.add(u, (0, 0, .9))) if abs(ax[2]) < .9 else u
    q = [tuple(p[i] + k * g * v[i] for i in range(3)) for p, k in ((a, -1), (b, -1), (b, 1), (a, 1))]; n = sg.cross(ax, v); m = tuple((a[i] + b[i]) / 2 for i in range(3))
    s.ncyl += 1
    for d in (-1, 1): s.face(q, kind, tuple(m[i] - d * n[i] for i in range(3)), chart="cinta%d_%d" % (s.ncyl, d))

def baranda(s, P, h=4.0):
    for a, b in zip(P, P[1:]):
        for k in (0.5, 1.0): cinta(s, (a[0], a[1], a[2] + h * k), (b[0], b[1], b[2] + h * k), 0.22)
        n = max(1, round(math.dist(a, b) / 11.0))
        for i in range(n + (b == P[-1])): q = [a[j] + (b[j] - a[j]) * i / n for j in range(3)]; cinta(s, tuple(q), (q[0], q[1], q[2] + h), 0.22)

# ----------------------------------------------------------------------------- isla
IX0, IX1, IM0, IM1, IZ = -13.6, -4.6, 56.0, 82.3, 7.9     # cuerpo de la isla (m): bandas, de popa a proa y altura del techo
def L(x, m, z): return (x * M, Y(m), FD + z * M)          # punto en metros: x, distancia a la popa y altura sobre la cubierta de vuelo

def esfera(s, x, m, z, rr, kind="radome"):
    """Radomo: bola con la base recortada sobre su asiento. z = centro."""
    an = [math.radians(a) for a in (-50, -20, 12, 42, 68)]; N = 14 if rr > 2 else 10 if rr > 1 else 8; c = L(x, m, z); R = rr * M
    aro = [[(c[0] + R * math.cos(a) * math.cos(2 * math.pi * k / N), c[1] + R * math.cos(a) * math.sin(2 * math.pi * k / N), c[2] + R * math.sin(a)) for k in range(N)] for a in an]
    for A, B in zip(aro, aro[1:]):
        for k in range(N): s.face([A[k], A[(k + 1) % N], B[(k + 1) % N], B[k]], kind, c)
    for k in range(N): s.face([aro[-1][k], aro[-1][(k + 1) % N], (c[0], c[1], c[2] + R)], kind, c)
    s.cylinder((c[0], c[1], c[2] - R * 0.95), (c[0], c[1], c[2] - R * 0.70), R * 0.62, "guia", seg=10)

def isla(s):
    B = lambda x0, x1, m0, m1, z0, z1, k="isla", **a: s.prism(x0 * M, x1 * M, Y(m1), Y(m0), FD + z0 * M, FD + z1 * M, k, **a)
    V = lambda a, b, g=0.10, k="isla", n=4: s.cylinder(L(*a), L(*b), g * M, k, seg=n)                  # viga
    def R(P, h=1.0): baranda(s, [L(*p) for p in P], h * M)
    B(IX0, IX1, IM0, IM1, 0, IZ, faces_kind={"left": "lado_e", "right": "lado_b", "front": "frente", "back": "trasera"})
    # puente: dos filas de ventanas, con los alerones abiertos por encima de la de abajo
    P = [(-14.2, 74.6), (-14.2, 80.6), (-13.0, 83.0), (-5.4, 83.0), (-3.2, 81.4), (-3.2, 76.0), (-4.6, 74.6)]; pie = [(max(IX0, min(IX1, x)), min(IM1, m)) for x, m in P]
    c = L(-9, 79, 8)
    for k in range(len(P)):
        a, b, a0, b0 = P[k], P[(k + 1) % len(P)], pie[k], pie[(k + 1) % len(P)]
        s.face([L(*a, 7.9), L(*b, 7.9), L(*b, 9.0), L(*a, 9.0)], "labio", c)
        if math.dist(a, a0) + math.dist(b, b0) > 0.1: s.face([p for p in (L(*a0, 7.2), L(*b0, 7.2), L(*b, 7.9), L(*a, 7.9))], "isla", c)
    s.face([L(*p, 8.75) for p in P], "isla_top", L(-9, 79, 0))
    B(-12.2, -5.6, 75.2, 82.2, 8.75, 10.5, faces_kind={"front": "puente", "left": "puente", "right": "puente"})
    B(-11.4, -6.0, 77.4, 81.9, 10.5, 12.6, faces_kind={"front": "ventanal"}, inset=0.06)
    # torre de celosia
    AL = [12.6, 15.6, 18.4, 21.4]; pata = lambda x, pr, z: (x + (0.35 if x < -9 else -0.35) * (z - 12.6) / 8.8, 81.7 if pr else 77.8 + 2.4 * (z - 12.6) / 8.8, z)
    for x in (-11.1, -6.3):
        for pr in (0, 1): V(pata(x, pr, 12.5), pata(x, pr, 21.5), 0.17, "mastil", 5)
    for z0, z1 in zip(AL, AL[1:]):
        E = [(-11.1, 0), (-11.1, 1), (-6.3, 1), (-6.3, 0)]
        for (xa, pa), (xb, pb) in zip(E, E[1:] + E[:1]): [cinta(s, L(*p), L(*q), g * M, "mastil") for p, q, g in ((pata(xa, pa, z1), pata(xb, pb, z1), .1), (pata(xa, pa, z0), pata(xb, pb, z1), .09), (pata(xb, pb, z0), pata(xa, pa, z1), .09))]
    B(-9.5, -7.9, 79.4, 81.0, 12.6, 21.4, "mastil"); B(-10.3, -9.7, 80.2, 81.2, 13.0, 19.0, "guia"); B(-7.5, -6.9, 79.2, 80.0, 14.4, 20.6, "guia")
    def plat(x0, x1, m0, m1, z, h=0.28): B(x0, x1, m0, m1, z, z + h, "mastil", bottom=True); R([(x0, m0, z + h), (x1, m0, z + h), (x1, m1, z + h), (x0, m1, z + h), (x0, m0, z + h)])
    plat(-14.0, -3.4, 78.8, 82.9, 14.0); plat(-11.8, -5.6, 79.4, 84.2, 17.8); plat(-11.6, -5.4, 77.8, 84.4, 21.4)
    for x in (-13.4, -4.0): V((x, 80.5, 14.0), (-10.9 if x < -9 else -6.5, 80.5, 12.4), .09, "mastil")
    # cruceta grande, con sus tornapuntas, y los equipos de los extremos
    for m in (80.3, 81.9): V((-14.6, m, 20.9), (-2.0, m, 20.9), .15, "mastil")
    B(-14.6, -2.0, 80.2, 82.0, 20.95, 21.1, "mastil", bottom=True); R([(-14.6, 80.2, 21.1), (-14.6, 82.0, 21.1), (-11.7, 82.0, 21.1)]); R([(-2.0, 80.2, 21.1), (-2.0, 82.0, 21.1), (-5.3, 82.0, 21.1)])
    for x in (-14.4, -2.2): V((x, 81.1, 20.9), (-10.6 if x < -9 else -6.8, 81.1, 17.9), .12, "mastil"); esfera(s, x, 82.6, 21.7, .55)
    V((-2.1, 80.4, 21.1), (-2.1, 80.4, 24.2), .07, "dark"); V((-13.2, 80.4, 21.1), (-13.2, 80.4, 23.0), .05, "dark")
    esfera(s, -10.2, 83.6, 18.9, .62); s.obox(L(-12.6, 81.6, 15.1), (.75 * M, .6 * M, .85 * M), "meroka"); s.cylinder(L(-12.6, 80.0, 14.3), L(-12.6, 80.0, 16.0), .6 * M, "meroka", seg=10)
    s.obox(L(-4.6, 81.6, 15.0), (.6 * M, .6 * M, .75 * M), "guia"); s.cylinder(L(-12.9, 83.4, 15.4), L(-12.9, 83.0, 15.4), .8 * M, "dark", seg=10)
    for m, z, w, x in ((83.6, 18.1, 1.5, -7.0), (82.4, 14.3, 1.3, -6.6)): V((x, m, z), (x, m, z + 1.3), .15, "mastil", 6); s.obox(L(x, m, z + 1.5), (w * M, .16 * M, .16 * M), "dark", yaw=25)      # radares de barra
    # radar aereo SPS-52: panel cuadrado inclinado, con la cuña por detras
    an = math.radians(18); g = lambda u, v, h: L(-8.8 + u * math.cos(an) - v * math.sin(an), 83.0 + v * math.cos(an) + u * math.sin(an), h)
    s.cylinder(L(-8.8, 82.6, 21.6), L(-8.8, 82.6, 23.6), .55 * M, "dark", seg=10); s.obox(L(-8.8, 82.4, 23.7), (1.0 * M, .7 * M, .3 * M), "dark", yaw=-18)
    F = [g(-2.3, .5, 23.7), g(2.3, .5, 23.7), g(2.3, -1.1, 27.4), g(-2.3, -1.1, 27.4)]; A = [g(-1.6, -1.1, 23.9), g(1.6, -1.1, 23.9), g(1.9, -1.6, 27.2), g(-1.9, -1.6, 27.2)]; cm = g(0, -.5, 25.5)
    s.face(F, "sps52", cm); s.face(A, "radar_atras", cm)
    for k in range(4): s.face([F[k], F[(k + 1) % 4], A[(k + 1) % 4], A[k]], "radar_atras", cm)
    # palo alto, vergas y TACAN
    x, m = -7.6, 79.3; V((x, m, 21.5), (x, m, 27.5), .36, "mastil", 8); V((x, m, 27.5), (x, m, 33.0), .24, "mastil", 8)
    for z, w in ((28.1, 2.6), (30.5, 2.5)):
        V((x - w, m, z), (x + w, m, z), .07, "mastil", 4)
        for q in (-w, -w * .5, w * .5, w): V((x + q, m, z), (x + q, m, z + 1.1), .04, "dark", 3)
    s.cylinder(L(x, m, 32.8), L(x, m, 33.2), .62 * M, "radome", seg=12); s.cylinder(L(x, m, 33.2), L(x, m, 33.8), .38 * M, "guia", seg=10); s.cylinder(L(x, m, 33.8), L(x, m, 34.2), .75 * M, "radome", seg=12)
    B(-8.4, -6.8, 77.3, 79.0, 24.6, 24.8, "mastil", bottom=True); R([(-8.4, 79.0, 24.8), (-8.4, 77.3, 24.8), (-6.8, 77.3, 24.8), (-6.8, 79.0, 24.8)], .8); s.obox(L(-7.6, 78.0, 25.5), (.5 * M, .5 * M, .6 * M), "meroka"); V((-7.6, 78.8, 26.6), (-7.6, 77.2, 26.6), .28, "guia", 6)
    # pico de la bandera: verga inclinada a popa, driza hasta el techo y la bandera cosida a la driza
    V((x, m, 22.6), (x, 75.2, 24.4), .09, "mastil", 5); V((x, 75.3, 24.3), (x, 75.3, 9.6), .03, "dark", 3)
    for sx, key in ((1, "flag_s"), (-1, "flag_p")): s.face([(x * M + sx * .12, *L(0, a, b)[1:]) for a, b in ((75.3, 20.6), (71.7, 20.6), (71.7, 23.0), (75.3, 23.0))], "flag", (x * M - sx, *L(0, 73, 22)[1:]), chart=key)
    # chimenea: redondeada a popa, con la cara de proa inclinada y los escapes encima
    b = [(-12.9, 57.7), (-11.9, 56.6), (-7.9, 56.6), (-6.9, 57.7), (-6.9, 66.4), (-12.9, 66.4)]
    def anillo(k, pr): return [(-9.9 + (px + 9.9) * k, 57.0 + (pm - 57.0) * k if pm < 60 else pr) for px, pm in b]
    cap = [[L(*p, z) for p in q] for q, z in ((b, IZ), (anillo(.97, 65.0), 12.2), (anillo(.80, 63.9), 13.1))]; c = L(-9.9, 61, 10)
    for A, C, k in ((cap[0], cap[1], "chim"), (cap[1], cap[2], "labio")):
        for q in range(6): s.face([A[q], A[(q + 1) % 6], C[(q + 1) % 6], C[q]], "chim_e" if k == "chim" and q == 5 else k, c)
    s.face(cap[2], "labio", c)
    for px, pm, g_, h in ((-10.7, 58.4, .85, 14.7), (-9.0, 60.2, .75, 14.5), (-11.0, 60.9, .62, 14.6), (-9.8, 62.6, .42, 14.6)):
        s.cylinder(L(px, pm, 13.0), L(px, pm, h), g_ * M, "labio", seg=10); s.cylinder(L(px, pm, h - .02), L(px, pm, h + .06), g_ * .86 * M, "barrel", seg=10)
    # plataforma del radar de control, sobre un portico, con la cupula grande
    B(-13.6, -4.8, 48.4, 56.0, 7.5, 7.8, "isla", bottom=True); R([(-4.9, 56.0, 7.8), (-4.9, 48.5, 7.8), (-13.5, 48.5, 7.8), (-13.5, 56.0, 7.8)]); esfera(s, -9.6, 52.2, 10.1, 2.75); s.cylinder(L(-9.6, 52.2, 7.8), L(-9.6, 52.2, 8.5), 2.0 * M, "labio", seg=14)
    for px in (-13.2, -5.3): B(px - .35, px + .35, 48.6, 49.6, 0, 7.5); B(px - .25, px + .25, 52.0, 52.6, 0, 7.5)
    B(-13.2, -5.3, 48.7, 49.4, 4.3, 4.8, "isla", bottom=True); B(-13.5, -12.0, 49.6, 56.0, 4.3, 4.5, "isla", bottom=True); B(-5.5, -5.1, 49.6, 56.0, 4.3, 4.7, "isla", bottom=True)
    for px in (-13.2, -5.3): V((px, 52.3, 5.6), (px, 55.9, 7.4), .12)
    # radomos pequeños: a proa, a popa y en el techo
    s.cylinder(L(-12.2, 83.7, 2.6), L(-12.2, 83.7, 2.85), 1.35 * M, "labio", seg=12); V((-12.2, 82.2, 1.2), (-12.2, 83.9, 2.6), .15); R([(-13.3, 83.2, 2.85), (-12.9, 84.7, 2.85), (-11.5, 84.7, 2.85), (-11.1, 83.2, 2.85)], .8); esfera(s, -12.2, 83.7, 4.1, 1.15)
    s.cylinder(L(-5.0, 47.6, 3.9), L(-5.0, 47.6, 4.1), 1.2 * M, "labio", seg=12); V((-5.3, 48.7, 2.6), (-5.0, 47.5, 3.9), .12); esfera(s, -5.0, 47.6, 5.3, 1.1)
    V((-7.0, 73.6, IZ), (-7.0, 73.6, 11.8), .12, "mastil", 6); esfera(s, -7.0, 73.6, 12.4, .8)
    # techo: barandilla, caseta, parabolica, latigos y balcon de estribor
    R([(-4.7, 74.6, IZ), (-4.7, 56.1, IZ)]); R([(-13.5, 74.6, IZ), (-13.5, 66.6, IZ)]); B(-12.4, -8.6, 70.2, 74.4, IZ, 9.6); B(-11.6, -9.6, 67.6, 69.4, IZ, 9.0, "guia")
    V((-5.6, 58.6, IZ), (-5.6, 58.6, 9.4), .1); s.cylinder(L(-5.5, 58.6, 9.7), L(-5.2, 58.4, 9.8), .75 * M, "meroka", seg=10)
    B(-15.0, -13.6, 62.0, 68.6, 7.0, 7.25, "isla", bottom=True); R([(-13.6, 62.0, 7.25), (-14.9, 62.0, 7.25), (-14.9, 68.6, 7.25), (-13.6, 68.6, 7.25)])
    for m_ in (63.2, 67.2): V((-14.5, m_, 7.2), (-14.5, m_, 16.6), .05, "dark", 3)
    B(-15.0, -13.6, 74.4, 79.6, 4.2, 4.4, "isla", bottom=True); R([(-13.6, 74.4, 4.4), (-14.9, 74.4, 4.4), (-14.9, 79.6, 4.4), (-13.6, 79.6, 4.4)]); V((-14.4, 77.0, -1.0), (-14.4, 77.0, 4.2), .16)
    # pescantes con las mangueras de repostar en la mar, a proa y a popa
    for m_, z in ((80.9, 7.2), (50.6, 7.4)):
        V((-13.6, m_ - 1.2, z + 1.0), (-15.8, m_ + .6, z - .6), .22, "isla", 6)
        for q in (-.35, 0, .4): V((-15.7, m_ + .5 + q, z - .6), (-14.9, m_ + .4 + q * 1.6, -2.2), .15, "barrel", 5)
    # grua de cubierta, plegada a popa, a proa de la isla
    B(-13.6, -11.4, 106.6, 109.0, 0, 3.4, "isla", inset=0.1); s.obox(L(-12.6, 107.8, 3.9), (.7 * M, .9 * M, .5 * M), "guia")
    V((-12.4, 107.4, 3.5), (-12.4, 101.4, 3.0), .32, "isla", 5); V((-12.4, 101.4, 3.0), (-12.4, 95.6, 1.6), .24, "isla", 5); V((-12.4, 95.8, 1.6), (-12.4, 95.8, 0), .14, "isla", 4)

# pasarelas bajo el canto de la cubierta: banda, de m a m, hasta que x y a que altura (m)
PASARELAS = ((-1, 23.5, 47, 15.0, 10.4), (-1, 47, 58, 15.9, 10.4), (-1, 58, 77, 15.0, 10.4), (-1, 77, 92.5, 15.9, 10.3), (-1, 92.5, 104, 14.6, 10.8), (-1, 104, 118, 15.4, 10.3), (-1, 118, 127, 16.8, 10.0), (-1, 127, 138.2, 15.4, 10.2),
             (1, 23.5, 59, 17.6, 10.4), (1, 59, 69, 16.2, 10.8), (1, 69, 118, 16.9, 10.4), (1, 118, 127.5, 18.0, 10.0), (1, 127.5, 138.2, 16.6, 10.2))
BALSAS = ((-1, 58.0, 72.5, 15.2, 12.1), (-1, 93.2, 104.0, 14.9, 12.1), (-1, 39.6, 42.2, 15.3, 11.3), (-1, 128.6, 131.0, 15.6, 11.1), (1, 98.0, 109.0, 17.1, 11.3), (1, 121.0, 126.8, 18.2, 10.9), (1, 130.5, 135.6, 16.9, 11.1), (1, 40.0, 45.0, 17.8, 11.3))
BOTES = ((-1, 94.6, 102.4, 14.3, 8.6), (-1, 50.2, 57.0, 14.2, 7.0), (1, 60.2, 67.8, 15.9, 8.3))
REDES = ((1, 23.5, 59), (1, 69.5, 97.5), (1, 109.5, 118), (-1, 23.5, 39), (-1, 106, 117.8))

def costados(s):
    """Pasarelas con barandilla, balsas, botes con sus pescantes, redes, escala real y los balcones de los Meroka de proa."""
    for sx, m0, m1, xo, z in PASARELAS:
        xi = 11.9; z *= M; c = (0, Y((m0 + m1) / 2), z - 1); h = .22 * M
        A, B, C, D = (sx * xi * M, Y(m0)), (sx * xo * M, Y(m0)), (sx * xo * M, Y(m1)), (sx * xi * M, Y(m1))
        s.face([(*p, z) for p in (A, B, C, D)], "pasarela", (0, Y(m0), z - 90)); s.face([(*p, z - h) for p in (A, B, C, D)], "under", (0, Y(m0), z + 90))
        for p, q in ((A, B), (B, C), (C, D)): s.face([(*p, z - h), (*q, z - h), (*q, z), (*p, z)], "labio" if p == B else "super", c)
        e = sx * (xo - .12) * M; baranda(s, [(e, Y(m0 + .1), z), (e, Y(m1 - .1), z)], 1.0 * M)
    for sx in (1, -1):                                                              # a proa, la pasarela cuelga del canto y sube con la rampa
        ms = [148.5, 156.0, 163.0, 170.0, 176.5]; f = lambda m, d, h: (sx * (borde(sx, m) + d * M), Y(m), fd_m(m) + h * M)
        for a, b in zip(ms, ms[1:]):
            c = (0, Y(a), fd_m(a) - 2.5 * M); s.face([f(a, -.6, -2.4), f(a, 1.25, -2.4), f(b, 1.25, -2.4), f(b, -.6, -2.4)], "pasarela", (0, Y(a), -90)); s.face([f(a, -.6, -2.6), f(a, 1.25, -2.6), f(b, 1.25, -2.6), f(b, -.6, -2.6)], "under", (0, Y(a), 900))
            s.face([f(a, 1.25, -2.6), f(b, 1.25, -2.6), f(b, 1.25, -2.4), f(a, 1.25, -2.4)], "labio", c); baranda(s, [f(a, 1.15, -2.4), f(b, 1.15, -2.4)], 1.0 * M)
        for a, d in ((ms[0], 1), (ms[-1], -1)): s.face([f(a, -.6, -2.6), f(a, 1.25, -2.6), f(a, 1.25, -2.4), f(a, -.6, -2.4)], "super", (0, Y(a + d), fd_m(a)))
    for sx, m0, m1, x, z in BALSAS: s.cylinder((sx * x * M, Y(m0), z * M), (sx * x * M, Y(m1), z * M), .52 * M, "balsas", seg=8)
    for sx, m0, m1, x, z in BOTES:
        mc = (m0 + m1) / 2; s.boat((sx * x * M, Y(mc), z * M), (m1 - m0) * M, 2.5 * M, 1.0 * M, "bote"); s.prism((sx * x - .55) * M, (sx * x + .55) * M, Y(mc + .2), Y(mc - 1.4), (z + 1.0) * M, (z + 1.9) * M, "super", inset=.2)
        for m in (m0 + 1.3, m1 - 1.7):
            P = [(sx * 12.2 * M, Y(m), 10.6 * M), (sx * (x + .3) * M, Y(m), 11.9 * M), (sx * x * M, Y(m), (z + 1.0) * M)]; s.cylinder(P[0], P[1], .2 * M, "super", seg=5); cinta(s, P[1], P[2], .07 * M, "dark")
    for sx, m0, m1 in REDES:
        n = max(1, round((m1 - m0) / 16))
        for i in range(n):
            a, b = m0 + (m1 - m0) * i / n, m0 + (m1 - m0) * (i + 1) / n
            s.face([(sx * (borde(sx, v) + w), Y(v), FD + h) for v, w, h in ((a, 0, -1.2), (b, 0, -1.2), (b, 4.6, -.6), (a, 4.6, -.6))], "red", (0, Y(a), -900), chart="red_%d" % sx)
    for d in (-1, 1): s.face([(-12.9 * M + d * .5, Y(m), z * M) for m, z in ((75.2, 8.5), (82.8, 8.5), (82.8, 9.7), (75.2, 9.7))], "red", (-12.9 * M - d, Y(79), 36), chart="escala_%d" % d)     # escala real, trincada
    for m in (75.6, 82.4): s.obox((-12.5 * M, Y(m), 9.1 * M), (.45 * M, .12 * M, .6 * M), "super")
    # balcones redondeados de los Meroka, con la panza en cuña hasta el casco y su brazola clara
    for sx in (1, -1):
        xc, mc, R = 14.6 if sx > 0 else 13.9, 141.8, 3.1; V = [(11.2, mc - R)] + [(xc + R * math.sin(a), mc - R * math.cos(a)) for a in (math.pi * k / 8 for k in range(9))] + [(11.2, mc + R)]
        at = lambda p, z: (sx * p[0] * M, Y(p[1]), z * M); ab = [(11.2 + (x - 11.2) * .42, mc + (m - mc) * .75) for x, m in V]; c = (sx * 12.5 * M, Y(mc), 8.6 * M)
        for k in range(len(V) - 1):
            s.face([at(V[k], 9.0), at(V[k + 1], 9.0), at(V[k + 1], 10.0), at(V[k], 10.0)], "labio", c)
            p, q = [(x + (xc - .3 - x) * .07, m + (mc - m) * .07) for x, m in (V[k], V[k + 1])]; w = at(((p[0] + q[0]) / 2, (p[1] + q[1]) / 2), 9.6)      # cara interior de la brazola y su canto
            s.face([at(p, 9.3), at(q, 9.3), at(q, 10.0), at(p, 10.0)], "super", (2 * w[0] - c[0], 2 * w[1] - c[1], w[2])); s.face([at(V[k], 10.0), at(V[k + 1], 10.0), at(q, 10.0), at(p, 10.0)], "labio", (0, Y(mc), 0))
            s.face([at(ab[k], 6.6), at(ab[k + 1], 6.6), at(V[k + 1], 9.0), at(V[k], 9.0)], "super", (0, Y(mc), 9.0 * M))
        s.face([at(p, 9.3) for p in V], "pasarela", (0, Y(mc), -90)); s.face([at(p, 6.6) for p in ab], "super", (0, Y(mc), 900)); meroka(s, sx * xc * M, Y(mc), 9.3 * M, yaw=-sx * 12)
    # pescantes amarillos, señal blanca y antenas de latigo abatidas
    for sx, m, x in ((-1, 45.4, 14.6), (-1, 126.0, 15.6), (1, 112.6, 16.6), (1, 57.0, 17.0)):
        s.cylinder((sx * x * M, Y(m), 10.5 * M), (sx * x * M, Y(m), 13.6 * M), .22 * M, "amarillo", seg=5); s.cylinder((sx * x * M, Y(m), 13.6 * M), (sx * (x + 1.7) * M, Y(m + .8), 13.2 * M), .24 * M, "amarillo", seg=5)
    cinta(s, (-15.2 * M, Y(119), 10.2 * M), (-15.2 * M, Y(119), 14.4 * M), .1 * M); esfera(s, -15.2, 119, 1.7, .5)
    for sx, m, x in ((-1, 27, 14.8), (-1, 110, 15.3), (-1, 136, 15.2), (1, 30, 17.4), (1, 84, 16.7), (1, 115, 16.7)): cinta(s, (sx * x * M, Y(m), 11.4 * M), (sx * (x + 6.5) * M, Y(m - 3), 11.9 * M), .09 * M, "labio")

def meroka(s, x, y, z, yaw=0.0):
    """CIWS Meroka: base redonda, dos tambores claros a los lados, haz de doce tubos en el centro y el radar de tiro a la izquierda."""
    c, sn = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); rot = lambda dx, dy, dz: (x + dx * c - dy * sn, y + dx * sn + dy * c, z + dz)
    s.cylinder((x, y, z), (x, y, z + 1.2), 7.0, "super", seg=12); s.cylinder((x, y, z + 1.2), (x, y, z + 5.0), 4.6, "super", seg=8)
    for d in (-3.5, 3.5):                                                       # carcasa clara, redondeada, partida por el hueco de los cañones
        s.cylinder(rot(d, 1.0, 5.0), rot(d, 1.0, 11.6), 3.0, "meroka", seg=10); s.dome(rot(d, 1.0, 11.6), 3.0, "meroka", seg=10, rings=2)
    s.obox(rot(0, 0.8, 8.6), (1.4, 4.2, 3.4), "guia", yaw=yaw, pitch=-8)
    for k in (-.9, .9): s.cylinder(rot(k, -3.0, 9.2), rot(k, -11.5, 10.6), 0.75, "barrel", seg=6)
    s.cylinder(rot(3.6, 1.0, 14.4), rot(3.6, 1.0, 16.6), 0.8, "guia", seg=6); s.cylinder(rot(3.6, 0.4, 17.4), rot(3.6, -1.2, 17.9), 2.7, "meroka", seg=12)

def build():
    s = sg.Ship(); casco(s); cubierta(s); proa(s); popa(s); timon(s); isla(s)
    costados(s)
    return s

PLAIN = set()
GRIME = 1.0
COLOURS = {"fdeck": (78, 80, 82), "under": (84, 87, 88), "fd_edge": (138, 141, 138), "labio": (186, 189, 186), "castillo": (104, 100, 96), "viva": (150, 60, 48), "viva_top": (150, 60, 48), "bronce": (168, 138, 78), "interior": (52, 55, 58), "pasarela": (84, 87, 86), "balsas": (206, 208, 204), "bote": (78, 81, 82), "bote_top": (104, 106, 102), "amarillo": (206, 152, 44), "escoben": sg.NAVY, "ancla": (58, 50, 46), "ancla_top": (58, 50, 46), "porta": (24, 26, 29), "red": (74, 68, 64), "pozo": (27, 29, 32), "canto": (112, 116, 116), "guia": (84, 89, 92), "guia_top": (84, 89, 92), "meroka": (178, 181, 177), "meroka_top": (178, 181, 177), "rail": (150, 153, 150), "raft": (214, 216, 212), "tapa": (150, 140, 92), "tapa_top": (172, 160, 104), "isla": sg.NAVY, "isla_top": (104, 107, 106), "lado_e": sg.NAVY, "lado_b": sg.NAVY, "frente": sg.NAVY, "trasera": sg.NAVY, "puente": sg.NAVY, "ventanal": sg.NAVY, "chim": sg.NAVY, "chim_e": sg.NAVY, "mastil": (118, 121, 119), "mastil_top": (104, 107, 106), "sps52": (190, 193, 188), "radar_atras": (150, 153, 149),
           "radar": (176, 179, 174), "radar_top": (176, 179, 174)}

# marcas de la cubierta de vuelo (metros): lineas transversales con la x de su barra, pista y montacargas de armamento
TOMAS = ((151.4, 7.6, "1"), (121.6, 9.0, "2"), (92.2, 10.4, "3"), (63.0, 11.8, "4"), (34.2, 13.0, "5"), (151.4, -6.4, "6"))
def pista(m): return 10.5 - 8.2 * (m - 16.2) / 177.1       # eje de la pista: en diagonal, de la esquina de babor al centro de la rampa
def eje_seguro(m): return 2.8 - 8.1 * (m - 12.0) / 182.7   # linea discontinua que no deben pasar las alas
MONTACARGAS = ((-7.7, -4.4, 130.8, 136.4), (-9.4, -7.8, 110.6, 115.4), (-8.3, -6.7, 40.6, 43.6))

def marcas(img, c, density, to_px):
    BL, AM, SEAM, OSC = (222, 223, 219, 255), (214, 148, 48, 255), (44, 46, 48, 255), (62, 64, 66, 255)
    # se pinta a cuatro veces el tamaño sobre un recorte de la cubierta y se reduce: lineas limpias, sin dientes
    K = 4; bx = (max(0, int(c["px"]) - 2), max(0, int(c["py"]) - 2), min(img.width, int(c["px"] + c["w"]) + 3), min(img.height, int(c["py"] + c["h"]) + 3))
    lona = img.crop(bx); lona = lona.resize((lona.width * K, lona.height * K), Image.NEAREST); d = ImageDraw.Draw(lona)
    def P(x, m): a = to_px(c, (x * M, Y(m), fd_m(m))); return ((a[0] - bx[0]) * K, (a[1] - bx[1]) * K)
    def tira(x0, m0, x1, m1, w, col, n=1):                                  # franja de ancho w (m), partida en n tramos para seguir la rampa
        L = math.hypot(x1 - x0, m1 - m0); u, v = -(m1 - m0) / L * w / 2, (x1 - x0) / L * w / 2
        for i in range(n):
            a, b = i / n, (i + 1) / n; p, q = (x0 + (x1 - x0) * a, m0 + (m1 - m0) * a), (x0 + (x1 - x0) * b, m0 + (m1 - m0) * b)
            d.polygon([P(p[0] + u, p[1] + v), P(q[0] + u, q[1] + v), P(q[0] - u, q[1] - v), P(p[0] - u, p[1] - v)], fill=col)
    def rayas(Q, w, on, off, col):                                          # linea discontinua por una lista de puntos
        resto, pinta = on, True
        for (x0, m0), (x1, m1) in zip(Q, Q[1:]):
            L = math.hypot(x1 - x0, m1 - m0); s = 0.0
            while s < L - 1e-6:
                e = min(L, s + resto)
                if pinta: tira(x0 + (x1 - x0) * s / L, m0 + (m1 - m0) * s / L, x0 + (x1 - x0) * e / L, m0 + (m1 - m0) * e / L, w, col)
                resto -= e - s; s = e
                if resto < 1e-6: pinta = not pinta; resto = on if pinta else off
    def marco(x0, x1, m0, m1, k): return [(x0 + k, m0), (x1 - k, m0), (x1, m0 + k), (x1, m1 - k), (x1 - k, m1), (x0 + k, m1), (x0, m1 - k), (x0, m0 + k), (x0 + k, m0)]
    # pista de despegue: banda oscura entre dos lineas blancas, con traviesas amarillas, hasta la barra de la rampa
    m0, m1 = 16.4, ESL - 2.2; N = 60
    for i in range(N):
        a, b = m0 + (m1 - m0) * i / N, m0 + (m1 - m0) * (i + 1) / N
        d.polygon([P(pista(a) + .95, a), P(pista(b) + .95, b), P(pista(b) - .95, b), P(pista(a) - .95, a)], fill=OSC)
        for k in (-1.0, 1.0): tira(pista(a) + k, a, pista(b) + k, b, .30, BL)
    m = m0 + 2
    while m < m1 - 1: tira(pista(m) - .75, m, pista(m) + .75, m, .32, AM); m += 3.0
    rayas([(eje_seguro(m), m) for m in (14.5, 60, 100, 149, 160, 170, 180, 188, ESL - 1.5)], .26, 2.0, 2.6, BL)
    # puntos de toma: linea de banda a banda, cortada en la pista, y dos barras a proa
    for m, x, n in TOMAS:
        if n != "6":
            e, p = -borde(-1, m) / M + .3, borde(1, m) / M - .3; tira(e, m, pista(m) - 1.6, m, .6, BL); tira(pista(m) + 1.6, m, p, m, .6, BL)
            for q in (e + 3.4, p - 3.0): tira(q - .6, m - 1.9, q + .6, m - 1.9, .5, BL)
        tira(x, m, x, m + 8.2, .85, BL, 4); tira(x, m + 14.2, x, m + 21.0, .85, BL, 4)
        d.text(P(x - 1.45 if n != "6" else x - 1.55, m + 2.6), n, fill=BL, font=ImageFont.truetype(sg.FONT, int(2.3 * M * density * K)), anchor="mm")
    # ascensores y montacargas: junta oscura y doble linea naranja a rayas
    x0, x1, a, b = ELEV_F; Q = marco(x0, x1, a, b, 1.3)
    for p, q in zip(Q, Q[1:]): tira(*p, *q, .22, SEAM)
    rayas(marco(x0 - .45, x1 + .45, a - .45, b + .45, 1.5), .3, .8, .45, AM); rayas(marco(x0 - 1.2, x1 + 1.2, a - 1.2, b + 1.2, 1.8), .3, .8, .45, AM)
    x0, x1, a, b = ELEV_A; Q = [(x0, 13.8), (x0, b - .9), (x0 + .9, b), (x1 - .9, b), (x1, b - .9), (x1, 13.8)]
    for p, q in zip(Q, Q[1:]): tira(*p, *q, .22, SEAM)
    rayas([(x0 + .4, 13.9), (-5.9 + .3, a + .4), (5.4 - .3, a + .4), (x1 - .4, 13.9)], .42, .8, .45, AM); rayas([(x0 - .5, 14.6), (x0 - .5, b - .7), (x0 + .7, b + .5), (x1 - .7, b + .5), (x1 + .5, b - .7), (x1 + .5, 14.8)], .3, .8, .45, AM)
    rayas([(x0 + .4, 14.6), (x0 + .4, b - 1.2), (x0 + 1.2, b - .5), (x1 - 1.2, b - .5), (x1 - .4, b - 1.2), (x1 - .4, 14.6)], .3, .8, .45, AM)
    for x0, x1, a, b in MONTACARGAS:
        Q = marco(x0, x1, a, b, .4)
        for p, q in zip(Q, Q[1:]): tira(*p, *q, .18, SEAM)
        rayas(marco(x0 - .35, x1 + .35, a - .35, b + .35, .5), .28, .6, .4, AM)
    rayas([(IX1 + .9, IM0), (IX1 + .9, 84.4), (IX0 + 1, 84.4)], .25, .8, .6, AM)        # franja de aviso alrededor de la isla
    tira(-3.2, ESL - 1.55, 7.6, ESL - 1.55, 1.15, AM)                                   # fin de la pista
    for x, m in ((11.6, 33.0), (11.0, 62.0), (8.0, 90.4), (10.6, 90.0), (7.4, 119.8), (9.8, 120.0), (5.6, 150.0), (9.4, 149.4), (-8.6, 126.5), (-5.6, 128.6), (0.6, 30.0), (-3.0, 48.0), (-1.0, 76.0)):   # sumideros y arraigos
        tira(x - .3, m, x + .3, m, .5, (48, 50, 52, 255))
    img.paste(lona.resize((bx[2] - bx[0], bx[3] - bx[1]), Image.BOX), bx[:2])

def pinta_isla(d, c, f, to_px, density):
    """Ventanas del puente, rejillas de ventilacion, puertas y portillos, en metros sobre cada cara."""
    k = f["kind"]; VID, MAR, REJ, RAY, PU = (24, 30, 36, 255), (104, 108, 107, 255), (70, 75, 78, 255), (98, 103, 105, 255), (108, 112, 110, 255); lw = max(1, int(density * .8))
    eje = abs(f["n"][1]) > .7; fijo = f["pts"][0][1] if eje else f["pts"][0][0]
    q = (lambda u, z: to_px(c, (u * M, fijo, FD + z * M))) if eje else (lambda u, z: to_px(c, (fijo, Y(u), FD + z * M)))
    def caja(u0, u1, z0, z1, fill, borde=None):
        a, b = q(u0, z0), q(u1, z1); d.rectangle((min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1])), fill=fill, outline=borde, width=lw)
    def fila(us, z0, z1, w):
        for u in us: caja(u - w / 2, u + w / 2, z0, z1, VID)
    def rejilla(u0, u1, z0, z1):
        caja(u0, u1, z0, z1, REJ, MAR); n = max(3, int((z1 - z0) / .3))
        for i in range(1, n): z = z0 + (z1 - z0) * i / n; d.line((*q(u0 + .1, z), *q(u1 - .1, z)), fill=RAY, width=1)
    def linea(u0, z0, u1, z1): d.line((*q(u0, z0), *q(u1, z1)), fill=PU, width=1)
    if k == "frente":
        fila([-12.9, -12.0], 6.3, 7.0, .6); fila([-10.6 + .78 * i for i in range(5)], 6.3, 7.0, .6); fila([-6.6, -5.9, -5.2], 6.3, 7.0, .55)
        linea(-13.6, 5.2, -4.6, 5.2); caja(-9.6, -8.6, .15, 2.2, PU, MAR); caja(-6.6, -5.6, .15, 2.2, PU, MAR); fila([-7.2], 3.4, 3.8, .4)
    elif k == "puente":
        if eje: fila([-11.6 + .86 * i for i in range(7)], 9.35, 10.1, .68)
        else: fila([81.4 - .95 * i for i in range(5)], 9.35, 10.1, .72)
    elif k == "ventanal": fila([-10.3, -7.2], 11.1, 12.0, 1.3)
    elif k == "lado_e":
        for a, b in ((64.0, 66.8), (67.5, 70.3)): rejilla(a, b, 4.0, 5.9); rejilla(a, b, 1.9, 3.8)
        rejilla(71.0, 72.5, 1.9, 3.8); rejilla(73.0, 74.5, 1.9, 3.8); rejilla(71.0, 73.2, 6.1, 7.3)
        for u in (62.6, 77.4): linea(u, 0, u, 7.9)
        linea(56, 5.2, 63, 5.2); caja(79.6, 80.6, .15, 2.2, PU, MAR); caja(58.6, 59.6, .15, 2.2, PU, MAR); fila([59.0, 61.0], 6.3, 6.8, .45)
    elif k == "lado_b":
        fila([81.6, 80.8, 80.0], 6.3, 7.0, .55); linea(56, 5.0, 76, 5.0); linea(56, 2.6, 70, 2.6)
        for u in (62.0, 68.5, 75.0): linea(u, 0, u, 7.9)
        for u in (79.0, 72.4, 65.6): caja(u - .5, u + .5, .15, 2.2, PU, MAR)
        caja(56.1, 60.6, .05, 2.1, (40, 43, 46, 255)); fila([58.0, 60.4, 64.0], 3.6, 4.1, .45); fila([59.0, 61.2, 66.4, 71.0, 72.2], 6.3, 6.8, .45)
    elif k == "trasera": linea(-13.6, 5.0, -4.6, 5.0); caja(-7.4, -6.4, .15, 2.2, PU, MAR); fila([-11.0, -9.0, -6.0], 3.6, 4.1, .45); fila([-12.0, -8.0], 6.2, 6.7, .45)
    elif k == "chim_e": rejilla(61.6, 63.4, 9.0, 11.0)

def extra(img, d, charts, density, to_px):
    font = lambda h: ImageFont.truetype(sg.FONT, max(6, int(h))); WIN, WHITE, YEL, RED, NEG = (26, 32, 38, 255), (222, 223, 219, 255), (214, 160, 48, 255), (150, 60, 48, 255), (30, 30, 32, 255)
    for c in charts:
        for f in c["faces"]:
            k = f["kind"]; P = [to_px(c, p) for p in f["pts"]]; zs = [p[2] for p in f["pts"]]
            if k in ("hull_s", "hull_p", "transom"):
                if max(zs) <= 0.01: d.polygon(P, fill=RED)
                elif min(zs) >= -0.01 and c["key"] in ("hull_s", "hull_p", "transom"): pass
            elif k == "canto":                                          # vigas de la plataforma del ascensor
                x0, x1, y0, y1 = min(p[0] for p in P), max(p[0] for p in P), min(p[1] for p in P), max(p[1] for p in P); h = y1 - y0
                d.rectangle((x0, y0 + h * .34, x1, y0 + h * .86), fill=(78, 76, 72, 255)); n = max(1, round((x1 - x0) / (9 * density)))
                for i in range(n + 1): a = x0 + (x1 - x0) * i / n; d.line((a, y0 + h * .3, a, y1), fill=(132, 135, 133, 255), width=max(1, int(density)))
            elif k in ("lado_e", "lado_b", "frente", "trasera", "puente", "ventanal", "chim_e"): pinta_isla(d, c, f, to_px, density)
            elif k == "sps52":                                          # nervios del SPS-52
                a, b, e, g = P
                for i in range(1, 12): u = i / 12; d.line((a[0] + (g[0] - a[0]) * u, a[1] + (g[1] - a[1]) * u, b[0] + (e[0] - b[0]) * u, b[1] + (e[1] - b[1]) * u), fill=(164, 167, 162, 255), width=1)
                d.line(P + P[:1], fill=(128, 131, 127, 255), width=max(1, int(density)))
            elif k == "flag":
                x0, x1, y0, y1 = min(p[0] for p in P), max(p[0] for p in P), min(p[1] for p in P), max(p[1] for p in P); h = y1 - y0
                d.rectangle((x0 - 1, y0 - 1, x1 + 1, y1 + 1), fill=(176, 24, 34, 255)); d.rectangle((x0 - 1, y0 + h * .25, x1 + 1, y0 + h * .75), fill=(232, 178, 20, 255))
    for key in ("hull_s", "hull_p", "transom"):
        c = sg.chart(charts, key); a, b = to_px(c, (0, Y(2.1), 2.8))[1], to_px(c, (0, Y(2.2), 0))[1]; d.rectangle((c["px"], a, c["px"] + c["w"], b), fill=NEG)
    for key, sx in (("hull_s", 1), ("hull_p", -1)):
        c = sg.chart(charts, key); d.text(to_px(c, (sx * HB, Y(131.8), 4.7 * M)), "R11", fill=(178, 182, 182, 255), font=font(6.9 * M * density), anchor="mm")
        for m, z in ((171.0, 11.4), (179.0, 12.2), (183.0, 12.4), (186.0, 3.2), (160.0, 10.2), (40.0, 4.4), (64.0, 3.6), (84.0, 4.2), (112.0, 3.4)):       # portillos e imbornales
            a = to_px(c, (sx * HB, Y(m), z * M)); g = .3 * M * density; d.rectangle((a[0] - g, a[1] - g * .7, a[0] + g, a[1] + g * .7), fill=WIN)
        rnd = random.Random(11 + sx); q = lambda m, z: to_px(c, (sx * HB, Y(m), z * M))
        def caja(a, b, z0, z1, col): u, v = q(a, z0), q(b, z1); d.rectangle((min(u[0], v[0]), min(u[1], v[1]), max(u[0], v[0]), max(u[1], v[1])), fill=col)
        caja(23.5, 146.0, 10.5, 12.4, (74, 78, 79, 255)); m = 24.0
        while m < 145:
            w = rnd.uniform(.8, 2.6); k = rnd.random()
            if k < .34: caja(m, m + w, 10.5, rnd.uniform(11.4, 12.2), (40, 43, 45, 255))
            elif k < .62: caja(m, m + w, 10.5, rnd.uniform(11.2, 12.1), (112, 116, 114, 255))
            elif k < .70: caja(m, m + .7, 10.7, 11.5, (148, 58, 46, 255))
            caja(m + w + .25, m + w + .45, 10.5, 12.4, (118, 121, 119, 255)); m += w + .7
        u, v = q(18.5, 8.1), q(182, 8.1); d.line((u[0], u[1], v[0], v[1]), fill=(92, 95, 94, 255), width=max(1, int(density * .7)))
        caja(31.6, 33.0, 2.7, 3.9, WIN); caja(148.6, 149.8, 5.6, 6.7, WIN); caja(154.0, 155.2, 8.7, 9.6, WIN)
    for c in charts:
        for f in c["faces"]:
            if f["kind"] == "balsas":                                  # contenedores de balsas, uno tras otro
                P = [to_px(c, p) for p in f["pts"]]
                if len(P) == 4:
                    n = max(1, round(abs(f["pts"][0][1] - f["pts"][2][1]) / (1.25 * M)))
                    for i in range(n + 1): k = i / n; d.line([(P[0][0] + (P[3][0] - P[0][0]) * k, P[0][1] + (P[3][1] - P[0][1]) * k), (P[1][0] + (P[2][0] - P[1][0]) * k, P[1][1] + (P[2][1] - P[1][1]) * k)], fill=(84, 87, 86, 255), width=max(1, int(density * 1.1)))
            if f["kind"] == "labio" and f["pts"][0][1] < Y(ESL) + .1 and abs(f["n"][1]) > .9:       # rodillos del canto de la rampa
                z = fd_m(ESL) - T * .45
                for i in range(8): a = to_px(c, ((-5.0 + i * 2.05) * M, Y(ESL), z)); g = .16 * M * density; d.rectangle((a[0] - g, a[1] - g, a[0] + g, a[1] + g), fill=(66, 68, 70, 255))
            elif f["kind"] == "red":                                    # malla de la red
                P = [to_px(c, p) for p in f["pts"]]; w = max(1, int(density * .7)); q = lambda u, v: tuple((P[0][i] * (1 - u) + P[1][i] * u) * (1 - v) + (P[3][i] * (1 - u) + P[2][i] * u) * v for i in (0, 1))
                n = max(1, round(abs(f["pts"][0][1] - f["pts"][1][1]) / 9)); GR = (150, 152, 148, 255)
                for i in range(n): d.line([q(i / n, 0), q(i / n, 1), q((i + 1) / n, 0)], fill=GR, width=w)
                d.line([q(0, .97), q(1, .97)], fill=GR, width=w)
    c = sg.chart(charts, "transom"); d.text(to_px(c, (-0.2 * M, Y(0.9), 3.9 * M)), "R11", fill=(178, 182, 182, 255), font=font(3.3 * M * density), anchor="mm")
    for x in (7.6, 6.6): q = to_px(c, (x * M, Y(2.0), 1.35 * M)); k = 0.16 * M * density; d.rectangle((q[0] - k, q[1] - k, q[0] + k, q[1] + k), fill=WIN)
    marcas(img, sg.chart(charts, "fdeck"), density, to_px)
