"""L-61 Juan Carlos I (LHD), para tools/shipgen.py.

Sistema de coordenadas del generador: Z arriba, proa hacia -Y, flotacion z = 0 (estribor = -X). Eslora ~950 unidades
(231 m, ~4,2 unidades por metro). La plantilla (Hyuga) tiene Y arriba y la eslora en Z: el paso a ella lo hace
tools/repaint_units.py con un giro (sin espejo).

Perfil: casco alto de costados casi verticales, proa lanzada con bulbo integrado en las secciones; cubierta de vuelo
corrida con salto de esqui a babor y castillo mas bajo a estribor; plataforma baja a popa; isla a estribor con puente,
palo de proa (Lanza-N), palo central con cupulas y bandera, chimenea y palo de popa; "L 61" en los costados.
"""
import math, random
from PIL import Image, ImageDraw, ImageFont
import shipgen as sg

NUMERAL = "L 61"
Y_BOW, Y_STERN, HB, DRAFT = -500.0, 470.0, 64.0, 28.0
HD = 80.0                          # altura del casco (apoyo de la cubierta de vuelo)
FD = 84.0                          # cubierta de vuelo: ~20 m sobre el agua
T = 4.0                            # grosor de la cubierta de vuelo
RAMP0, RAMP_H = -315.0, 21.6       # la rampa de despegue empieza en y = RAMP0 y sube RAMP_H hasta la punta
TIP = Y_BOW                        # la punta de la rampa es la roda (la proa sube y se integra en la rampa)
FLARE = 0.04
# niveles del casco: (altura, donde empieza la roda, longitud de la proa, exponente); proa muy lanzada, llena arriba y fina en el agua
NIVELES = [(0.0, -390.0, 290.0, 1.1), (10.0, -400.0, 257.0, 1.0), (20.0, -409.5, 225.0, 0.92), (30.0, -419.5, 192.0, 0.86), (40.0, -430.0, 160.0, 0.80),
           (50.0, -440.5, 130.0, 0.74), (67.0, -458.7, 97.0, 0.65), (80.0, -473.0, 84.0, 0.60)]
FIN_PROA = -300.0                  # hasta aqui el casco se abre hacia el borde de la cubierta de vuelo
FD_END = 409.0                     # la cubierta de vuelo acaba ~14,5 m antes que el casco: debajo, la cubierta de popa
AFT_DECK = 61.0                    # cubierta de popa (unos 5,5 m por debajo de la de vuelo)
ESCALON = 6.0                      # el costado baja casi a plomo de una cubierta a la otra
LANZ = 12.0                        # lanzamiento del espejo: lo que la cubierta de popa sobresale de la flotacion
NOTCH = (-28.0, 28.0, 352.0)       # ascensor de popa, centrado: x0, x1 y donde empieza
ELEV_F = (-47.0, -3.5, -213.0, -144.0)  # ascensor de proa, a proa de la isla (x0, x1, y0, y1)
DOCK_HW = 35.0                     # semiancho de la puerta del dique (16,8 m)
NICHOS = ((1, -73.0, 24.0), (-1, 185.0, 17.0))   # huecos de las embarcaciones: banda, centro y semilargo (uno por banda)
NICHE_Z = (51.0, 66.0)
XR = -8.5                          # canto de estribor de la rampa
CUT0, CUT1 = -370.0, -412.0        # a estribor la cubierta acaba en diagonal: de la borda (CUT0) al costado de la rampa (CUT1)
ZC = 67.0                          # castillo de proa a estribor, unos 4 m por debajo de la cubierta de vuelo
REDES = ((1, 406.0, -496.0), (-1, 406.0, 204.0), (-1, -160.0, -368.0))   # redes de seguridad: banda, de popa a proa

def deck(y):
    if y > FD_END: return HD - (HD - AFT_DECK) * min(1.0, (y - FD_END) / ESCALON)
    return HD

def espejo(z): return Y_STERN - LANZ * (1 - z / AFT_DECK)     # plano inclinado del espejo de popa

def cuadernas(n=28):
    """Posicion de las secciones del casco (0 = roda, 1 = espejo): juntas en la curva de la proa y pocas en la parte recta."""
    y0 = NIVELES[-1][1]
    return [((-95 - y0) * (k / n) ** 1.45) / (Y_STERN - y0) for k in range(n + 1)] + [(y - y0) / (Y_STERN - y0) for y in (60.0, 225.0, 320.0, Y_STERN)]

# obra viva: el bulbo forma parte del casco, que se abre para hacerlo y se cierra despues con un empalme suave
PUNTA, ROD = -418.0, NIVELES[0][1]                          # punta del bulbo y roda en la flotacion
ZT = -1.5                                                   # lomo del bulbo

def suave(a, b, y): k = min(1.0, max(0.0, (y - a) / (b - a))); return k * k * (3 - 2 * k)

def obra_viva(y):
    """Media seccion del casco bajo el agua en la eslora y, de la quilla hacia arriba: lista de (semimanga, z).
    El bulbo tiene forma de gota: casi tan alto como el calado, ancho en el tercio de arriba y en V hacia la quilla."""
    n = math.sqrt(max(0.0, 1 - ((ROD - y) / (ROD - PUNTA)) ** 2)) if y < ROD else 1.0      # morro redondeado
    zc = -11.5; zb = zc - 16.0 * n - 0.5 * suave(-390.0, -360.0, y); zt = zc + 7.0 * n + 3.0 * n * suave(-411.0, -389.0, y)
    rx = 11.3 * n * (1 - suave(-355.0, -235.0, y))
    def w(z):
        b = 0.0
        if rx > 0 and zb < z < zt: b = rx * (math.sqrt(1 - ((z - zc) / (zt - zc)) ** 2) if z > zc else (1 - ((zc - z) / (zc - zb)) ** 1.7) ** 0.8)
        tb = (y - ROD - 14 * min(1.0, -z / 12)) / 290.0
        fb = 0.0 if tb <= 0 else 1.0 if tb >= 1 else math.sin(tb * math.pi / 2) ** 1.1
        h = HB * fb * (0.05 + 0.95 * math.sin(max(0.0, (z + DRAFT) / DRAFT) * math.pi / 2) ** 0.55)
        return (h ** 2.4 + b ** 2.4) ** (1 / 2.4)           # la mas ancha de las dos, con el encuentro redondeado
    Z = [zb + (zt - zb) * (1 - math.cos(math.pi * k / 5)) / 2 for k in range(6)]
    return [(0.0, zb)] + [(w(z), z) for z in Z[1:] + ([ZT * 0.5] if y >= ROD - 0.01 else [])]

def castillo(A):
    """La misma seccion del casco, cortada a la altura del castillo."""
    a, b = A[-2], A[-1]; k = (ZC - a[2]) / (b[2] - a[2])
    return A[:-1] + [tuple(a[i] + (b[i] - a[i]) * k for i in range(3))]

def casco(s, stations=40, transom=0.97):
    """Como shipgen.hull, con el escalon de popa en su sitio exacto y el espejo inclinado."""
    L = Y_STERN - Y_BOW; yc = NIVELES[-1][1]; Lc = Y_STERN - yc
    ts = cuadernas()
    ts = sorted([a for a in ts if min(abs(yc + a * Lc - v) for v in (CUT0, CUT1, RAMP0, FIN_PROA)) > 2 and abs(yc + a * Lc - FD_END - ESCALON / 2) > 8] + [(FD_END - yc) / Lc, (FD_END + ESCALON - yc) / Lc, (CUT0 - yc) / Lc] + [(v - yc) / Lc for v in (CUT1, RAMP0, FIN_PROA)])
    g = []
    for a in ts:
        yv = ROD + a * (Y_STERN - ROD)                       # bajo el agua, secciones planas en la misma eslora que la flotacion
        fs = 1 - (1 - transom) * max(0.0, (yv - (Y_STERN - 0.25 * L)) / (0.25 * L)); incl = max(0.0, min(1.0, (yv - 400.0) / 70.0))
        fila = [(w * fs, yv - (Y_STERN - espejo(z)) * incl, z) for w, z in obra_viva(yv)]
        for j in range(len(NIVELES)):
            z, y0, Lp, p = NIVELES[j]; y = y0 + a * (Y_STERN - y0); fz = 0.5 + 0.5 * z / HD; z = min(z, deck(y))
            tb = (y - y0) / Lp; fb = 1.0 if tb >= 1 else math.sin(tb * math.pi / 2) ** p
            fs = 1 - (1 - transom) * max(0.0, (y - (Y_STERN - 0.25 * L)) / (0.25 * L))
            sec = 1.0 + FLARE * fz
            if z < AFT_DECK - 0.01: y -= (Y_STERN - espejo(z)) * max(0.0, min(1.0, (y - 400.0) / 70.0))
            fila.append((HB * fb * fs * sec, y, z))
        g.append(fila)
    for sx, k in ((1, "hull_s"), (-1, "hull_p")):
        for A, B in zip(g, g[1:]):
            if sx < 0 and B[-1][1] <= CUT0 + 0.1: A, B = castillo(A), castillo(B)
            for j in range(len(A) - 1):
                a, b, c, d = A[j], A[j + 1], B[j + 1], B[j]
                if abs(a[2] - b[2]) + abs(c[2] - d[2]) < 0.01: continue
                s.face([(sx * p[0], p[1], p[2]) for p in (b, c, d, a)], k, (0, (a[1] + c[1]) / 2, (a[2] + b[2]) / 2), chart=k)
        M = [[(w, y, z) for w, z in obra_viva(y)] for y in (PUNTA + 0.7, PUNTA + 3.0, PUNTA + 7.5, PUNTA + 15.0, ROD)]   # morro del bulbo, a proa de la roda
        M[-1] = g[0][:6]; M[:-1] = [A[:6] for A in M[:-1]]; punta = (0.0, PUNTA, -11.5); lado = lambda p: (sx * p[0], p[1], p[2])
        for j in range(5):
            s.face([punta, lado(M[0][j]), lado(M[0][j + 1])], k, (0, ROD, -15), chart=k)
            for A, B in zip(M, M[1:]): s.face([lado(p) for p in (A[j + 1], B[j + 1], B[j], A[j])], k, (0, (A[j][1] + B[j][1]) / 2, -15), chart=k)
    for A, B in zip(g, g[1:]):
        a, b = A[-1], B[-1]
        if abs(a[1] - FD_END) < 0.1: continue                # en el escalon va el mamparo, no cubierta
        if b[1] <= CUT0 + 0.1:                               # a proa, media cubierta: a estribor, el castillo, mas bajo
            a, b = castillo(A)[-1], castillo(B)[-1]
            s.face([(0, a[1], ZC), (0, b[1], ZC), (-b[0], b[1], ZC)] + ([(-a[0], a[1], ZC)] if a[0] > 1e-6 else []), "castillo", (-10, b[1], 0), chart="castillo")
            continue
        P = [a, b, (-b[0], b[1], b[2]), (-a[0], a[1], a[2])]
        s.face(P[:3] if a[0] < 1e-6 else P, "deck", (0, (a[1] + b[1]) / 2, -100), chart="deck")
    for a, b in zip(g[-1], g[-1][1:]):
        s.face([a, b, (-b[0], b[1], b[2]), (-a[0], a[1], a[2])], "transom", (0, Y_STERN - 60, 20), chart="transom")

def fd_z(y):                       # altura de la cubierta de vuelo (rampa: arco suave)
    if y >= RAMP0: return FD
    t = (RAMP0 - y) / (RAMP0 - TIP)
    return FD + RAMP_H * (t ** 1.5)

def hull_hw(y):                    # semimanga del casco a la altura de la cubierta (la misma formula que shipgen.hull)
    z, y0, L, p = NIVELES[-1]; tb = (y - y0) / L
    fb = 1.0 if tb >= 1 else math.sin(max(0.0, tb) * math.pi / 2) ** p if tb > 0 else 0.0
    return HB * fb * (1 + FLARE)

def roda(y):                       # por encima del casco la roda sigue con la misma inclinacion hasta la punta de la rampa
    y0 = NIVELES[-1][1]
    return HD if y >= y0 else min(fd_z(y) - T, HD + (y0 - y) * 1.0)

def xr(y):                         # borde de babor: la cubierta (y la rampa) es rectangular hasta el final
    return HB + 4

def xl(y):                         # borde de estribor: recto hasta CUT0 y, desde ahi, en diagonal hasta la rampa
    W = HB + 4
    return -W + (W + XR) * min(1.0, max(0.0, (CUT0 - y) / (CUT0 - CUT1)))

def pie_rampa(y):                  # pie del costado de estribor de la rampa: el castillo y, mas a proa, la roda
    ys = NIVELES[-2][1]; y8 = NIVELES[-1][1]
    if y >= ys: return -min(-XR, hull_hw(y + (y8 - ys)) + 0.2), ZC - 0.5
    return 0.0, ZC + (HD - ZC) * (ys - y) / (ys - y8) if y >= y8 else roda(y)

def flight_deck(s, stations=34):
    ys = [FD_END - (FD_END - TIP) * (k / stations) ** 1.25 for k in range(stations + 1)]
    extra = [RAMP0, FIN_PROA, NIVELES[-1][1], -485.0, NOTCH[2]] + [CUT0, CUT1, -458.7]
    ys = sorted(set([round(y, 3) for y in ys + extra]), reverse=True)
    y0 = NIVELES[-1][1]           # en la proa, las mismas cuadernas que el casco, para que no queden rendijas entre los dos
    ys = [y for y in ys if y >= FIN_PROA or y in (RAMP0, CUT0, CUT1, -458.7, -485.0, TIP, y0)]
    ys = sorted(ys + [y for y in (y0 + a * (Y_STERN - y0) for a in cuadernas()) if y0 < y < FIN_PROA and min(abs(y - v) for v in (CUT0, CUT1, RAMP0, FIN_PROA)) > 2], reverse=True)
    nx0, nx1, ny = NOTCH
    def piece(y0, y1, a0, b0, a1, b1, z0, z1):
        c = (0, (y0 + y1) / 2, (z0 + z1) / 2 - T / 2)
        s.face([(b0, y0, z0), (b1, y1, z1), (a1, y1, z1), (a0, y0, z0)], "fdeck", c, chart="fdeck")
        s.face([(b0, y0, z0 - T), (a0, y0, z0 - T), (a1, y1, z1 - T), (b1, y1, z1 - T)], "under", c, chart="fdeck_under")
    def edge(x0, y0, z0, x1, y1, z1, out, key, h=T):
        s.face([(x0, y0, z0 - h), (x1, y1, z1 - h), (x1, y1, z1), (x0, y0, z0)], "fd_edge", (x0 - out * 20, (y0 + y1) / 2, z0 - 2), chart=key)
    for y0, y1 in zip(ys, ys[1:]):
        if y0 > RAMP0 + 0.01:                           # cubierta plana a todo lo ancho
            piece(y0, y1, xl(y0), xr(y0), xl(y1), xr(y1), FD, FD)
        else:                                             # proa: mitad de babor = rampa; mitad de estribor = plana
            z0, z1 = fd_z(y0), fd_z(y1)
            piece(y0, y1, XR, xr(y0), XR, xr(y1), z0, z1)
            if y0 > CUT1 + 0.01:
                piece(y0, y1, xl(y0), XR, xl(y1), XR, FD, FD)
                s.face([(XR, y0, FD), (XR, y1, FD), (XR, y1, z1), (XR, y0, z0)], "fd_edge", (20, (y0 + y1) / 2, FD), chart="ramp_side")   # costado de la rampa
            else:
                edge(XR, y0, z0, XR, y1, z1, -1, "ramp_side")
                (xa, za), (xb, zb) = pie_rampa(y0), pie_rampa(y1)
                s.face([(xa, y0, za), (xb, y1, zb), (XR, y1, z1 - T), (XR, y0, z0 - T)], "muro", (40, (y0 + y1) / 2, HD), chart="ramp_wall")
        zr0, zr1 = (fd_z(y0), fd_z(y1)) if y0 <= RAMP0 + 0.01 else (FD, FD)
        edge(xr(y0), y0, zr0, xr(y1), y1, zr1, 1, "fdeck_edge_p")
        if y0 > CUT0 + 0.01:
            edge(xl(y0), y0, FD, xl(y1), y1, FD, -1, "fdeck_edge_s")
        if y0 <= FIN_PROA + 0.01:                  # proa: el casco se abre hacia arriba hasta los bordes
            b0, b1 = hull_hw(y0), hull_hw(y1)
            s.face([(b0, y0, roda(y0)), (b1, y1, roda(y1)), (xr(y1), y1, zr1 - T), (xr(y0), y0, zr0 - T)], "hullup", (0, (y0 + y1) / 2, HD - 40), chart="hullup_p")
            if y1 >= CUT0 - 0.01:                         # estribor: franja en la que la cubierta de vuelo sobresale del casco
                s.face([(-b0, y0, HD), (xl(y0), y0, FD - T), (xl(y1), y1, FD - T), (-b1, y1, HD)], "fcdeck", (0, (y0 + y1) / 2, HD + 40), chart="fcdeck")
    # pared en diagonal del castillo, con el borde de la cubierta de vuelo encima
    W = HB + 4; b = hull_hw(CUT0); c = (-30, CUT0 + 60, 70)
    s.face([(-b, CUT0, ZC - 0.5), (XR, CUT1, ZC - 0.5), (XR, CUT1, FD - T), (-W, CUT0, FD - T)], "proa_muro", c)
    s.face([(-W, CUT0, FD - T), (XR, CUT1, FD - T), (XR, CUT1, FD), (-W, CUT0, FD)], "labio", c)
    zt = fd_z(TIP)
    s.face([(XR, TIP, zt - T), (xr(TIP), TIP, zt - T), (xr(TIP), TIP, zt), (XR, TIP, zt)], "labio", (0, TIP + 10, zt - 2))
    # canto de popa de la cubierta de vuelo (el ascensor de popa va a ras de cubierta)
    zf = FD
    a, b = xl(FD_END), xr(FD_END)
    s.face([(a, FD_END, zf - T), (b, FD_END, zf - T), (b, FD_END, zf), (a, FD_END, zf)], "fd_edge", (0, FD_END - 10, zf - 2))
    # mamparo de popa bajo la cubierta de vuelo: claro, con el hueco del ascensor en el centro
    hw = hull_hw(FD_END) * 0.992; ya, yb = FD_END + ESCALON, FD_END; zt = FD - T; c = (0, FD_END - 30, 70)   # tumbado a proa, como el costado
    for sx, xn in ((-1, nx0), (1, nx1)):
        s.face([(xn, ya, AFT_DECK), (sx * hw, ya, AFT_DECK), (sx * hw, yb, zt), (xn, yb, zt)], "mamparo", c)
        s.face([(xn, ya, AFT_DECK), (xn, ny, AFT_DECK), (xn, ny, zt), (xn, yb, zt)], "hueco", (sx * 60, 380, 70))   # paredes del hueco
    s.face([(nx0, ny, AFT_DECK), (nx1, ny, AFT_DECK), (nx1, ny, zt), (nx0, ny, zt)], "hueco", (0, ny - 30, 70))
    s.face([(nx0, ny, AFT_DECK), (nx1, ny, AFT_DECK), (nx1, ya, AFT_DECK), (nx0, ya, AFT_DECK)], "hueco", (0, 380, 0))

def baranda(s, P, h=3.4):
    """Barandilla por una lista de puntos."""
    for a in P: s.cylinder(a, (a[0], a[1], a[2] + h), 0.16, "rail", seg=3)
    for a, b in zip(P, P[1:]):
        for q in (h * 0.5, h): s.cylinder((a[0], a[1], a[2] + q), (b[0], b[1], b[2] + q), 0.13, "rail", seg=3)

def cupula(s, x, y, z, r, poste=0.0):
    """Cupula blanca (cilindro y casquete) sobre un poste."""
    if poste: s.cylinder((x, y, z), (x, y, z + poste), r * 0.35, "isla", seg=6)
    s.cylinder((x, y, z + poste), (x, y, z + poste + r * 0.9), r, "radome", seg=12); s.dome((x, y, z + poste + r * 0.9), r, "radome", seg=12)

def esfera(s, x, y, z, r):
    """Radomo grande de satelite: bola blanca con la base recortada, sobre su asiento. z = base."""
    an = [math.radians(a) for a in (-52, -18, 18, 50, 76)]; zc = z - r * math.sin(an[0]); N = 12
    aro = [[(x + r * math.cos(a) * math.cos(2 * math.pi * k / N), y + r * math.cos(a) * math.sin(2 * math.pi * k / N), zc + r * math.sin(a)) for k in range(N)] for a in an]
    for A, B in zip(aro, aro[1:]):
        for k in range(N): j = (k + 1) % N; s.face([A[k], A[j], B[j], B[k]], "radome", (x, y, zc))
    for k in range(N): s.face([aro[-1][k], aro[-1][(k + 1) % N], (x, y, zc + r)], "radome", (x, y, zc))
    s.cylinder((x, y, z - 1.6), (x, y, z + 0.2), r * 0.5, "dark", seg=8)

def barra(s, x, y, z, h, w, yaw=0.0, kind="dark"):
    """Radar de barra giratoria: pedestal y antena horizontal."""
    s.cylinder((x, y, z), (x, y, z + h), 0.9, "isla", seg=6); s.obox((x, y, z + h * 0.45), (1.5, 1.5, h * 0.22), "isla"); s.obox((x, y, z + h + 0.7), (w, 0.8, 0.75), kind, yaw=yaw)

def lanza(s, x, y, z, yaw=28.0):
    """Radar aereo Lanza-N: antena plana de unos 18 x 12, inclinada hacia arriba, con el cajon en cuña por detras."""
    c, q = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); g = lambda u, v, h: (x + u * c - v * q, y + u * q + v * c, z + h)
    s.cylinder((x, y, z - 3.5), (x, y, z), 2.6, "dark", seg=10); s.obox((x, y, z + 0.6), (3.4, 2.6, 0.8), "dark", yaw=yaw)
    F = [g(-9, -3.2, 1.2), g(9, -3.2, 1.2), g(9, -0.6, 13.2), g(-9, -0.6, 13.2)]; B = [g(-8, 3.4, 1.8), g(8, 3.4, 1.8), g(8, 2.6, 12.4), g(-8, 2.6, 12.4)]; m = g(0, 0.4, 7)
    s.face(F, "lanza", m); s.face(B, "radar", m)
    for k in range(4): j = (k + 1) % 4; s.face([F[k], F[j], B[j], B[k]], "radar", m)
    a = g(0, 0.6, 14.4); s.obox(a, (4.2, 0.9, 1.1), "radar", yaw=yaw)                              # interrogador IFF, encima

def anillo(s, A, B, za, zb, kind, dentro):
    """Banda de paredes entre dos contornos abiertos (listas de (x, y)) a distinta altura."""
    for (a, b), (c, d) in zip(zip(A, A[1:]), zip(B, B[1:])):
        s.face([(*a, za), (*b, za), (*d, zb), (*c, zb)], kind, dentro)

def cruceta(s, x, y, z, w, l):
    """Plataforma de un palo: repisa ancha de banda a banda, con su cartabon debajo, barandilla y antenas en las puntas."""
    s.obox((x, y, z), (w, l, 0.5), "isla")
    for sx in (-1, 1):
        c = (x, y, z)
        for dy in (-l * 0.6, l * 0.6): s.face([(x + sx * 5, y + dy, z - 0.5), (x + sx * w * 0.9, y + dy, z - 0.5), (x + sx * 5, y + dy, z - 6)], "isla", (x, y, z - 3))
        s.face([(x + sx * w * 0.9, y - l * 0.6, z - 0.5), (x + sx * w * 0.9, y + l * 0.6, z - 0.5), (x + sx * 5, y + l * 0.6, z - 6), (x + sx * 5, y - l * 0.6, z - 6)], "isla", (x, y, z + 3))
        baranda(s, [(x + sx * q, y - l, z + 0.5) for q in (w, w * 0.6, 6)], 3.0)
        s.cylinder((x + sx * (w - 1), y, z), (x + sx * (w - 1), y, z + 10), 0.35, "antenna", seg=4)

def isla(s):
    """Isla de estribor: cuerpo con frente tumbado y esquinas en chaflan, puente corrido, primario de vuelo en voladizo
    sobre la cubierta, palo de proa con el radar, palo central con las cupulas, chimenea y palo de popa."""
    R = FD + 37.0; f = lambda x, y, z: (x, y, FD + z); c = (-43, 30, FD + 15)
    # --- cuerpo: el frente es ancho abajo y estrecho arriba; las esquinas se abren en chaflan
    F1, F2, A1, A2 = f(-62.5, -133, 0), f(-21.5, -133, 0), f(-62.5, 197, 0), f(-21.5, 197, 0)
    f1, f2, s1, s2 = f(-53, -125, 37), f(-35, -125, 37), f(-60.5, -114, 37), f(-26.7, -114, 37)
    a1, a2, t1, t2 = f(-54, 189, 37), f(-34, 189, 37), f(-60.5, 180, 37), f(-26.7, 180, 37)
    s.face([F1, F2, f2, f1], "frente", c); s.face([F2, s2, f2], "isla", c); s.face([F1, s1, f1], "isla", c)
    s.face([A1, A2, a2, a1], "trasera", c); s.face([A2, t2, a2], "isla", c); s.face([A1, t1, a1], "isla", c)
    s.face([F2, A2, t2, s2], "isla_p", c, chart="isla_p"); s.face([F1, A1, t1, s1], "isla_s", c, chart="isla_s")
    s.face([f1, f2, s2, t2, a2, a1, t1, s1], "isla_top", c)
    # --- puente: banda que se abre hacia fuera al subir, con dos filas de ventanas
    P = lambda e: [(-60.5 - e, -88), (-60.5 - e, -115 - e * 0.4), (-53 - e * 0.4, -126 - e), (-35 + e * 0.4, -126 - e), (-26.7 + e, -115 - e * 0.4), (-26.7 + e, -88)]
    d = (-44, -90, FD + 43)
    anillo(s, P(0), P(0.6), R, R + 5, "vent_b", d); anillo(s, P(0.6), P(2.4), R + 5, R + 11, "vent_a", d); anillo(s, P(2.4), P(1.6), R + 11, R + 12.6, "isla", d)
    s.face([(x, y, R + 12.6) for x, y in P(1.6)], "isla_top", d)
    baranda(s, [(x, y, R + 12.6) for x, y in P(0.2)])
    s.prism(-59, -28, -88, -41, R, R + 12.2, "isla", inset=0.03, inset_y=0.04)                  # cuerpo detras del puente
    # --- primario de vuelo: cabina acristalada en voladizo sobre la cubierta, con fondo en cuña y balcon a proa
    Q = lambda e: [(-27, -91 - e), (-15 + e * 0.4, -91 - e), (-9.5 + e, -84 - e * 0.4), (-9.5 + e, -60 + e * 0.4), (-15 + e * 0.4, -53 + e), (-27, -53 + e)]
    d = (-24, -72, R + 5); B = [(-27, -84), (-25.5, -84), (-25, -80), (-25, -64), (-25.5, -60), (-27, -60)]
    anillo(s, B, Q(-0.8), R - 10, R - 1.5, "isla", (-24, -72, R + 1)); anillo(s, Q(-0.8), Q(0), R - 1.5, R + 4.5, "vent_b", d); anillo(s, Q(0), Q(1.8), R + 4.5, R + 10.5, "vent_a", d); anillo(s, Q(1.8), Q(0.2), R + 10.5, R + 12, "isla", d)
    s.face([(x, y, R + 12) for x, y in Q(0.2)], "isla_top", d); baranda(s, [(x, y, R + 12) for x, y in Q(-0.8)])
    s.prism(-27, -17, -112, -91, R - 1.5, R + 4.2, "isla", inset=0.0)                            # balcon entre el puente y el primario
    # --- equipo en el techo del puente
    cupula(s, -56.5, -119, R + 12.6, 3.4, 1.0); cupula(s, -44, -101, R + 12.6, 3.4, 6.0); cupula(s, -18, -60, R + 12, 3.4, 1.0)
    barra(s, -50, -118, R + 12.6, 8.0, 4.6, 20)                                                # Aries de navegacion
    for x, y in ((-53, -108), (-36, -108)): s.cylinder((x, y, R + 12.6), (x, y, R + 20), 0.25, "antenna", seg=4); s.obox((x, y, R + 20), (1.8, 0.25, 0.25), "antenna")
    # --- palo de proa: cara de popa tiznada, cruceta y radar
    s.prism(-53, -35, -93, -70, R + 12, FD + 74, "isla", inset=0.25, inset_y=0.22, faces_kind={"back": "tizne"})
    cruceta(s, -44, -81.5, FD + 74, 20, 5.5)
    s.prism(-48.5, -39.5, -87, -77, FD + 74, FD + 80.5, "isla", inset=0.12, inset_y=0.12)
    lanza(s, -44, -80.5, FD + 84); s.obox((-44, -88, FD + 79), (6.4, 1.0, 1.1), "labio", yaw=-8); s.cylinder((-44, -87.5, FD + 74), (-44, -87.5, FD + 78), 1.0, "isla", seg=6)   # radar de barra, delante y debajo
    s.cylinder((-38, -74, FD + 74), (-38, -74, FD + 106), 0.45, "antenna", seg=5); s.cylinder((-38, -74, FD + 99), (-38, -74, FD + 101.5), 1.1, "isla", seg=8)
    for x in (-58, -29): cupula(s, x, -81.5, FD + 74.5, 1.1, 2.2)
    cupula(s, -36.5, -83, FD + 60, 1.2, 1.0); s.obox((-36, -83, FD + 59.6), (2.2, 1.6, 0.4), "isla")
    # --- palo central: columna que se abre en dos brazos con las cupulas grandes y, en medio, una pequeña
    s.prism(-51, -35, 24, 44, R, FD + 66, "isla", inset=0.28, inset_y=0.28); cruceta(s, -43, 34, FD + 69, 18, 4.5)
    s.prism(-47.5, -38.5, 29, 39, FD + 66, FD + 70, "isla")
    for sx in (-1, 1): esfera(s, -43 + sx * 15.0, 34, FD + 71.5, 5.6)
    esfera(s, -43, 34, FD + 77.5, 3.6); s.cylinder((-43, 34, FD + 69), (-43, 34, FD + 76.5), 0.7, "isla", seg=6)
    for a in range(3): s.cylinder((-43 + 3 * math.cos(a * 2.094), 34 + 3 * math.sin(a * 2.094), FD + 69.5), (-43, 34, FD + 75), 0.3, "isla", seg=4)
    for dy in (-17, 17): s.cylinder((-43, 34, FD + 68), (-43, 34 + dy, FD + 68), 0.5, "isla", seg=4); s.cylinder((-43, 34 + dy, FD + 66), (-43, 34 + dy, FD + 91), 0.8, "radome", seg=6)
    s.cylinder((-30, 22, R), (-30, 22, FD + 68), 1.2, "isla", seg=6)                              # poste de maniobra con sus tirantes
    for z0, z1 in ((39, 54), (64, 52)): s.cylinder((-30, 22, FD + z0), (-38.5, 30, FD + z1), 0.5, "isla", seg=4)
    # --- cajas de equipos, chimenea con el escape acodado
    s.prism(-52, -38, 52, 60, R, FD + 42, "isla"); s.prism(-56, -34, 64, 80, R, FD + 43.5, "isla", inset=0.06, inset_y=0.1)
    s.prism(-57, -30, 88, 118, R, FD + 51.5, "isla", inset=0.12, inset_y=0.14)
    s.cylinder((-44, 106, FD + 51), (-44, 106, FD + 55), 3.2, "escape", seg=10); s.cylinder((-44, 105, FD + 54), (-44, 113, FD + 58.5), 3.2, "escape", seg=10)
    cupula(s, -34, 91, FD + 51.5, 1.6, 1.5)
    for y, z in ((84, 92), (122, 88)): s.cylinder((-29.5, y, R), (-29.5, y, R + 5), 0.7, "isla", seg=5); s.cylinder((-29.5, y, R + 5), (-29.5, y, FD + z), 0.28, "radome", seg=4)
    # --- palo de popa: el mas alto, con el escalon de los sensores a popa
    s.prism(-54, -32, 132, 162, R, FD + 72, "isla", inset=0.26, inset_y=0.2); s.prism(-52, -34, 158, 175, R, FD + 62, "isla", inset=0.12, inset_y=0.12)
    cruceta(s, -43, 147, FD + 72.5, 17, 5.0)
    s.cylinder((-43, 148, FD + 72), (-43, 148, FD + 93), 1.8, "isla", seg=8)
    barra(s, -38, 156, FD + 72, 5.0, 4.4, 35)                                                   # radar de barra en lo alto de la torre
    s.prism(-49.5, -36.5, 141.5, 154.5, FD + 89, FD + 90, "isla")                               # cofa con los cuatro receptores en las esquinas
    for sx in (-1, 1):
        for sy in (-1, 1): s.obox((-43 + sx * 5.6, 148 + sy * 5.6, FD + 92.2), (1.2, 1.2, 2.2), "isla"); s.cylinder((-43 + sx * 5.2, 148 + sy * 5.2, FD + 89), (-43, 148, FD + 82), 0.35, "isla", seg=4)
    baranda(s, [(-43 + a * 6.2, 148 + b * 6.2, FD + 90) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))], 3.0)
    s.cylinder((-43, 148, FD + 93), (-43, 148, FD + 96), 1.1, "isla", seg=6); s.cylinder((-43, 148, FD + 96), (-43, 148, FD + 101), 2.3, "radome", seg=10)   # tambor del radiofaro TACAN
    s.cylinder((-43, 148, FD + 101), (-43, 148, FD + 121), 0.6, "antenna", seg=5); s.cylinder((-43, 148, FD + 121), (-43, 148, FD + 122.5), 2.4, "antenna", seg=8); s.cylinder((-43, 148, FD + 122.5), (-43, 148, FD + 126), 0.2, "antenna", seg=4)
    for z, w in ((82, 7), (104, 4.5), (112, 3)): s.obox((-43, 148, FD + z), (w, 0.4, 0.4), "antenna")
    # repisa de popa con los radares que guian a los aviones en la aproximacion, y el de control en el borde del techo
    s.prism(-52, -34, 168, 180, FD + 61, FD + 62, "isla"); baranda(s, [(-34.5, 170, FD + 62), (-34.5, 179.5, FD + 62), (-51.5, 179.5, FD + 62)], 3.0)
    s.obox((-47, 173, FD + 65), (2.6, 2.2, 3.0), "isla"); s.obox((-39, 175, FD + 65.5), (3.6, 1.0, 2.6), "labio", yaw=20, pitch=12); s.cylinder((-39, 175, FD + 62), (-39, 175, FD + 64), 0.8, "isla", seg=6)
    s.cylinder((-38, 182, R), (-38, 182, R + 9), 1.6, "isla", seg=8); s.obox((-38, 182, R + 10.5), (5.0, 1.0, 0.9), "dark", yaw=15); s.obox((-38, 184, R + 7), (1.1, 1.3, 4.4), "dark")
    # --- barandilla del techo, escalera exterior de popa y caballete en cubierta
    baranda(s, [(-28, y, R) for y in (-38, -18, 2, 22, 42, 62, 82, 102, 122, 142, 162, 180)]); baranda(s, [(-59.5, y, R) for y in (-38, 2, 42, 82, 122, 162, 180)])
    for sx in (-3, 3):
        for dy in (-4.5, 4.5): s.cylinder((-40 + sx, 214 + dy, FD), (-40 + sx * 0.3, 214 + dy * 0.25, FD + 27), 0.6, "crane", seg=4)
    for z in (8, 16, 23): s.obox((-40, 214, FD + z), (2.6 * (1 - z / 40), 4 * (1 - z / 36), 0.35), "crane")
    # --- grua de proa, plegada sobre su apoyo, y su cabina
    s.cylinder((-59, -222, FD), (-59, -222, FD + 13), 5.0, "crane", seg=10); s.obox((-59, -221, FD + 17), (4.2, 5.5, 4.0), "crane"); s.obox((-52, -222, FD + 16), (2.6, 3.2, 4.0), "crane")
    s.obox((-59, -196, FD + 21), (1.7, 27, 1.9), "crane", pitch=-2)
    for sx in (-3, 3): s.cylinder((-59 + sx, -167, FD), (-59, -167, FD + 20), 0.8, "crane", seg=5)

def proa(s):
    """Balcones de las ametralladoras, anclas, equipo del castillo y escala a la rampa."""
    # balcon de babor, bajo la rampa: fondo oscuro, repisa en cuña, barandilla y ametralladora
    ys = (-419.0, -405.0, -391.0, -376.0); x = lambda y: hull_hw(y) + 0.9
    for a, b in zip(ys, ys[1:]): s.face([(x(a), a, 69.5), (x(b), b, 69.5), (x(b), b, 80), (x(a), a, 80)], "hueco", (0, (a + b) / 2, 75))
    B = [(x(-422) - 2, -422), (74, -416), (74, -378), (x(-372) - 2, -372)]; c = (60, -397, 68)
    s.face([(u, v, 69.5) for u, v in B], "super_top", (60, -397, 60))
    for (a, b), (d, e) in zip(B, B[1:]): s.face([(a, b, 68), (d, e, 68), (d, e, 69.5), (a, b, 69.5)], "super", c)
    s.face([B[1] + (68,), B[2] + (68,), (hull_hw(-380) - 1, -380, 60), (hull_hw(-414) - 1, -414, 60)], "super", (50, -397, 80))
    s.face([B[0] + (68,), B[1] + (68,), (hull_hw(-414) - 1, -414, 60)], "super", (60, -397, 68)); s.face([B[3] + (68,), B[2] + (68,), (hull_hw(-380) - 1, -380, 60)], "super", (60, -397, 68))
    baranda(s, [(73.4, v, 69.5) for v in (-415, -403, -391, -379)]); 
    # balcon de estribor, en el extremo de la pared del castillo
    s.obox((-68, -374, 73.5), (5.5, 5, 0.6), "super"); baranda(s, [(-63, -378.6, 74), (-73, -378.6, 74), (-73, -369.5, 74)])
    for gx, gy, gz in ((70, -397, 69.5), (-69, -374, 74)):
        s.cylinder((gx, gy, gz), (gx, gy, gz + 3.2), 0.9, "dark", seg=6); s.obox((gx, gy, gz + 4.2), (1.2, 1.6, 1.0), "dark"); s.cylinder((gx, gy - 1, gz + 4.4), (gx, gy - 7, gz + 4.8), 0.3, "dark", seg=4)
    # anclas, colgadas en su nicho (el nicho va pintado)
    for sx in (-1, 1):
        s.cylinder((sx * 10.6, -388, 15.0), (sx * 14.4, -370, 15.5), 3.0, "ancla", seg=10)
        s.obox((sx * 18.6, -374, 23), (1.2, 1.0, 4.5), "dark"); s.obox((sx * 17.2, -375, 19.2), (1.4, 4.0, 1.2), "dark")
    # castillo: borda baja, caperuza blanca, molinete y escala de subida a la rampa
    _, y0, L, p = NIVELES[-2]; bx = lambda v: -HB * (1 + FLARE) * math.sin(min(1.0, (v - y0) / L) * math.pi / 2) ** p + 1.2
    baranda(s, [(bx(v), v, ZC) for v in (-455, -449, -441, -431, -419, -405, -390, -376)], 3.0)
    s.cylinder((-39, -424, ZC), (-39, -424, ZC + 2), 2.4, "radome", seg=6)
    for k in range(6): p, q = [(-39 + 2.4 * math.cos(a * math.pi / 3), -424 + 2.4 * math.sin(a * math.pi / 3), ZC + 2) for a in (k, k + 1)]; s.face([p, q, (-39, -424, ZC + 8)], "radome", (-39, -424, ZC + 2))
    for u in (-15.5, -10.5): s.cylinder((u, -424, ZC), (u, -411, FD), 0.35, "rail", seg=4)
    for k in range(1, 8): f = k / 8; s.cylinder((-15.5, -424 + 13 * f, ZC + (FD - ZC) * f), (-10.5, -424 + 13 * f, ZC + (FD - ZC) * f), 0.22, "rail", seg=3)

def build():
    s = sg.Ship()
    casco(s)
    flight_deck(s)
    proa(s)
    isla(s)
    # --- costados: nichos con las cuatro RHIB, balsas salvavidas y pasarelas bajo el borde de la cubierta de vuelo
    for sx, y, l in NICHOS:
        s.boat((sx * (HB + 1.0), y, NICHE_Z[0] + 4.5), l * 1.6, 8.0, 4.5, kind="rhib")
    for sx, ya, yb in REDES:                              # redes de seguridad a lo largo del borde, sujetas a ras de cubierta
        n = round((ya - yb) / 25)
        for k in range(n):
            a, b = ya + (yb - ya) * k / n, ya + (yb - ya) * (k + 1) / n; za, zb = (fd_z(a), fd_z(b)) if sx > 0 else (FD, FD)
            s.face([(sx * (HB + 4), a, za - 0.8), (sx * (HB + 4), b, zb - 0.8), (sx * (HB + 10), b, zb - 0.2), (sx * (HB + 10), a, za - 0.2)], "red", (0, (a + b) / 2, -900), chart="red_p" if sx > 0 else "red_s")
    for k in range(4):                                    # red de estribor de la rampa, sobre el castillo
        a, b = CUT1 - 21 * k, CUT1 - 21 * (k + 1)
        s.face([(XR, a, fd_z(a) - 0.8), (XR, b, fd_z(b) - 0.8), (XR - 6, b, fd_z(b) - 0.2), (XR - 6, a, fd_z(a) - 0.2)], "red", (XR, b, -900), chart="red_r")
    # --- castillo de proa: molinetes del ancla y bitas
    for x, y in ((-25, -432), (-50, -408)): s.cylinder((x, y, ZC), (x, y, ZC + 4), 2.6, "chigre", seg=8)
    for x, y in ((-58, -396), (-36, -436), (-12, -446)): s.obox((x, y, ZC + 1.2), (2.6, 1.2, 1.2), "dark")
    # --- cubierta de popa: barandillas, bolardos y cabrestantes
    def aft_hw(y):
        L = Y_STERN - Y_BOW
        fs = 1 - (1 - 0.97) * max(0.0, (y - (Y_STERN - 0.25 * L)) / (0.25 * L))
        return HB * fs * (1 + FLARE) - 1.5
    zr = AFT_DECK
    ys_ = [FD_END + 8 + k * (Y_STERN - 2 - FD_END - 8) / 5 for k in range(6)]
    for sx in (1, -1):
        for ya, yb in zip(ys_, ys_[1:]):                     # barandilla en los costados
            s.cylinder((sx * aft_hw(ya), ya, zr + 4.5), (sx * aft_hw(yb), yb, zr + 4.5), 0.3, "super", seg=4)
        for y in ys_:
            s.cylinder((sx * aft_hw(y), y, zr), (sx * aft_hw(y), y, zr + 4.5), 0.25, "super", seg=4)
    xs_ = [-aft_hw(Y_STERN - 2) + k * 2 * aft_hw(Y_STERN - 2) / 10 for k in range(11)]
    for xa, xb in zip(xs_, xs_[1:]):                         # barandilla de popa
        s.cylinder((xa, Y_STERN - 2, zr + 4.5), (xb, Y_STERN - 2, zr + 4.5), 0.3, "super", seg=4)
    for x in xs_:
        s.cylinder((x, Y_STERN - 2, zr), (x, Y_STERN - 2, zr + 4.5), 0.25, "super", seg=4)
    for sx in (1, -1):
        for y in (FD_END + 24, Y_STERN - 14):                # bolardos dobles junto a la borda
            for dy in (-2.5, 2.5):
                s.cylinder((sx * (aft_hw(y) - 6), y + dy, zr), (sx * (aft_hw(y) - 6), y + dy, zr + 2.6), 1.3, "dark", seg=8)
        for x in (12, 44): s.obox((sx * x, Y_STERN - 5, zr + 0.9), (3.2, 1.2, 0.9), "dark")      # guias de amarre en la borda
    for x in (-34, 0, 34):                                   # tres chigres de amarre, con el tambor a lo ancho
        s.obox((x, Y_STERN - 24, zr + 1.0), (6.5, 3.6, 1.0), "chigre")
        s.cylinder((x - 5.5, Y_STERN - 24, zr + 4.2), (x + 5.5, Y_STERN - 24, zr + 4.2), 2.6, "chigre", seg=10)
        for e in (-5.5, 0, 5.5): s.cylinder((x + e - 0.4, Y_STERN - 24, zr + 4.2), (x + e + 0.4, Y_STERN - 24, zr + 4.2), 3.6, "chigre", seg=10)
    s.cylinder((0, Y_STERN - 4, zr), (0, Y_STERN + 4, zr + 24), 0.5, "super", seg=5)             # asta de popa, caida hacia fuera
    s.obox((50, FD_END + 12, zr + 12), (9, 8, 0.4), "super")                                     # repisa de babor con su grua
    s.cylinder((53, FD_END + 11, zr + 12), (53, FD_END + 11, zr + 16), 1.3, "super", seg=6); s.obox((47, FD_END + 13, zr + 16.5), (7, 0.9, 0.9), "super")
    for x in (42, 58): s.cylinder((x, FD_END + 19, zr), (x, FD_END + 19, zr + 12), 0.5, "super", seg=4)
    # --- compuerta del dique: marco y visera en saliente
    q = lambda z: espejo(z) + 0.6
    for sx in (-1, 1): s.obox((sx * 38.5, q(24), 24), (2.2, 1.3, 23.0), "marco", pitch=-math.degrees(math.atan(LANZ / AFT_DECK)))
    s.prism(-41, 41, espejo(49) - 1, espejo(49) + 5.5, 47.5, 51.0, "marco")
    # bandera de España, izada en el mastil vertical de popa del palo central: la vaina va pegada al mastil
    for sx, key in ((1, "flag_p"), (-1, "flag_s")):
        x = -43 + sx * 0.15
        s.face([(x, 51, FD + 79), (x, 65, FD + 79), (x, 65, FD + 88), (x, 51, FD + 88)], "flag", (-43 - sx, 58, FD + 83), chart=key)
    return s

PLAIN = set()                                           # costados con las mismas chapas y chorretones que las fragatas
GRIME = 1.0
COLOURS = {"castillo": (104, 100, 96), "ancla": sg.NAVY, "ancla_top": sg.NAVY, "proa_muro": sg.NAVY, "labio": (176, 179, 176), "muro": sg.NAVY, "red": (74, 68, 64), "hull_s": sg.NAVY, "hull_p": sg.NAVY, "transom": sg.NAVY,   # mismo gris que las fragatas
           "fdeck": (74, 76, 78), "elevator": (70, 72, 74), "mamparo": sg.NAVY, "hueco": (40, 42, 44), "chigre": (120, 124, 122), "chigre_top": (120, 124, 122), "marco": sg.NAVY, "marco_top": (132, 135, 133), "under": (96, 99, 100), "fd_edge": sg.NAVY, "hullup": sg.NAVY, "fcdeck": (104, 107, 108),
           "super": sg.NAVY, "rail": (150, 153, 151), "tizne": (92, 88, 84), "escape": (84, 66, 58), "escape_top": (40, 34, 32), "lanza": (112, 112, 100), "radar": (92, 93, 84), "radar_top": (92, 93, 84),
           **{k: sg.NAVY for k in ("isla", "isla_p", "isla_s", "frente", "trasera", "vent_a", "vent_b")}, "isla_top": (112, 115, 114), "rhib": (214, 214, 208), "rhib_top": (92, 94, 96),
           "crane": sg.NAVY, "crane_top": (120, 123, 121)}

def pinta_isla(d, charts, to_px, density):
    """Ventanas del puente y del primario, señales blancas de la banda de babor, puertas y rotulos."""
    VID, MARCO, BL, PU = (24, 30, 36, 255), (104, 108, 107, 255), (214, 217, 213, 255), (112, 116, 114, 255)
    def en(c, f):
        P = sorted(f["pts"], key=lambda p: p[2]); b, t = P[:2], P[2:]
        if math.dist(b[0][:2], t[0][:2]) + math.dist(b[1][:2], t[1][:2]) > math.dist(b[0][:2], t[1][:2]) + math.dist(b[1][:2], t[0][:2]): t = t[::-1]
        return math.dist(b[0], b[1]), lambda u, v: to_px(c, tuple((b[0][i] + (b[1][i] - b[0][i]) * u) * (1 - v) + (t[0][i] + (t[1][i] - t[0][i]) * u) * v for i in range(3)))
    for c in charts:
        for f in c["faces"]:
            k = f["kind"]
            if k in ("vent_a", "vent_b") and len(f["pts"]) == 4:
                ancho, g = en(c, f)
                frente = k == "vent_b" and abs(f["n"][1]) > 0.9 and max(p[0] for p in f["pts"]) < -30   # abajo, el frente va ciego
                if frente: continue
                n = max(2, round(ancho / 5.2)); lo, hi = (0.12, 0.86) if k == "vent_a" else (0.25, 0.88)
                for i in range(n): a, b = (i + 0.10) / n, (i + 0.90) / n; d.polygon([g(a, lo), g(b, lo), g(b, hi), g(a, hi)], fill=VID, outline=MARCO)
            elif k == "lanza":
                _, g = en(c, f)
                for i in range(1, 14): d.line([g(0.02, i / 14), g(0.98, i / 14)], fill=(74, 75, 68, 255), width=1)
                d.line([g(0, 0), g(1, 0), g(1, 1), g(0, 1), g(0, 0)], fill=(60, 61, 56, 255), width=2)
            elif k == "frente":
                q = lambda x, z: to_px(c, (x, -133 + 8 * z / 37, FD + z))
                for x in (-39.5,):
                    for z in (24, 27): a = q(x, z); r = 1.1 * density; d.ellipse((a[0] - r, a[1] - r, a[0] + r, a[1] + r), fill=BL)
                for x in (-30, -55): d.polygon([q(x - 1.6, 0.4), q(x + 1.6, 0.4), q(x + 1.6, 7), q(x - 1.6, 7)], fill=PU, outline=(68, 72, 71, 255))
                for x in (-49, -47, -44.5): a = q(x, 20); r = 0.45 * density; d.ellipse((a[0] - r, a[1] - r, a[0] + r, a[1] + r), fill=(70, 74, 74, 255))
            elif k == "trasera":
                q = lambda x, z: to_px(c, (x, 197 - 8 * z / 37, FD + z))
                d.polygon([q(-30, 0.4), q(-24, 0.4), q(-24, 12), q(-30, 12)], fill=(52, 55, 56, 255)); d.polygon([q(-50, 0.4), q(-46.5, 0.4), q(-46.5, 7.5), q(-50, 7.5)], fill=PU, outline=(68, 72, 71, 255))
                for x in (-51, -45, -39): d.polygon([q(x - 1.5, 28), q(x + 1.5, 28), q(x + 1.5, 30.5), q(x - 1.5, 30.5)], fill=(92, 96, 95, 255))
    t = sg.chart(charts, "isla_p"); q = lambda y, z: to_px(t, (-21.5 - 5.2 * z / 37, y, FD + z)); font = lambda h: ImageFont.truetype(sg.FONT, max(6, int(h * density)))
    caja = lambda y0, y1, z0, z1, **k: d.polygon([q(y0, z0), q(y1, z0), q(y1, z1), q(y0, z1)], **k)
    for y, n in ((-64, "3"), (51, "4"), (166, "5")):           # referencias blancas de los puntos de toma
        caja(y - 0.9, y + 0.9, 11, 35 if n != "3" else 25, fill=BL); d.text(q(y + 6, 15), n, fill=BL, font=font(7), anchor="mm")
    d.text(q(-14, 28), "PELIGRO ROTORES EN MOVIMIENTO", fill=BL, font=font(2.2), anchor="mm"); d.text(q(-14, 23.8), "Y GASES EXHAUSTACION", fill=BL, font=font(2.2), anchor="mm"); d.text(q(118, 27), "PROHIBIDO FUMAR", fill=BL, font=font(2.2), anchor="mm")
    for y in (-118, -98, -80, -46, -28, -6, 14, 36, 62, 88, 112, 140): caja(y, y + 3.2, 0.5, 7.2, fill=PU, outline=(68, 72, 71, 255))
    caja(20, 31, 0.5, 8.5, fill=(58, 61, 62, 255)); caja(178, 189, 0.5, 13, fill=(52, 55, 56, 255))
    for y in (-112, -107): caja(y, y + 3, 24, 28, fill=(96, 100, 100, 255))
    t = sg.chart(charts, "isla_s"); q = lambda y, z: to_px(t, (-62.5 + 2 * z / 37, y, FD + z)); caja = lambda y0, y1, z0, z1, **k: d.polygon([q(y0, z0), q(y1, z0), q(y1, z1), q(y0, z1)], **k)
    for y, z in ((-92, 12), (-86.5, 12), (96, 14), (101.5, 14), (96, 26), (101.5, 26)): caja(y, y + 3.6, z, z + 6.5, fill=(84, 86, 83, 255), outline=(64, 67, 66, 255))
    caja(40, 49, 3, 13, fill=(46, 49, 50, 255)); caja(168, 171.5, 0.5, 8, fill=PU, outline=(68, 72, 71, 255))

TOMAS = (-296.8, -179.0, -57.7, 65.6, 185.4, 305.7)   # lineas transversales: un punto de toma a proa de cada una

def marcas(img, d, charts, P, band, density, to_px):
    """Pintura de la cubierta de vuelo, situada sobre una foto aerea del buque."""
    BL, AM, NA, RO = (222, 223, 219, 255), (214, 170, 48, 255), (196, 108, 46, 255), (150, 60, 48, 255)
    w = lambda u: max(1, round(u * density))
    def caja(x0, x1, y0, y1, col): a, b = P(x0, y0), P(x1, y1); d.rectangle((min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1])), fill=col)
    def linea(x0, y0, x1, y1, col, u): d.line((*P(x0, y0), *P(x1, y1)), fill=col, width=w(u))
    def marco(x0, x1, y0, y1, col):                       # cerco doble de los ascensores, con las esquinas redondeadas
        for e in (0, 2.6):
            a, b = P(x0 - e, y0 - e), P(x1 + e, y1 + e)
            d.rounded_rectangle((min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1])), radius=w(4), outline=col, width=w(0.9))
    def rotulo(x, y, txt, h):                             # letras que se leen mirando a proa
        f = ImageFont.truetype(sg.FONT, 60); bb = f.getbbox(txt); m = Image.new("L", (bb[2] - bb[0], bb[3] - bb[1]), 0); ImageDraw.Draw(m).text((-bb[0], -bb[1]), txt, fill=255, font=f)
        m = m.resize((max(1, round(m.width * h * density / m.height)), max(1, round(h * density))), Image.LANCZOS)
        a, b = P(x, y), P(x, y - 10); ang = math.degrees(math.atan2(-(b[1] - a[1]), b[0] - a[0])) - 90; m = m.rotate(ang, expand=True)
        img.paste(Image.new("RGBA", m.size, BL), (round(a[0] - m.width / 2), round(a[1] - m.height / 2)), m)
    # plataformas de los ascensores, con la junta oscura
    for x0, x1, y0, y1 in (ELEV_F, (NOTCH[0], NOTCH[1], NOTCH[2], FD_END - 1), (-22.5, -10, -253.5, -229)):
        a, b = P(x0, y0), P(x1, y1); d.rectangle((min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1])), outline=(38, 40, 42, 255), width=w(0.7))
        marco(x0 + 0.5, x1 - 0.5, y0 + 0.5, y1 - 0.5, NA)
    # lineas blancas de los bordes
    for x, ya, yb in ((HB + 2.6, FD_END - 2, TIP + 3), (-HB - 2.6, FD_END - 2, CUT0 + 2)): linea(x, ya, x, yb, BL, 0.8)
    linea(-HB - 2.6, CUT0 + 2, XR - 1, CUT1 + 3, BL, 0.8); linea(-HB, FD_END - 1.5, HB, FD_END - 1.5, NA, 1.2)
    # puntos de toma: transversal, trazo inclinado, eje discontinuo a babor y marcas amarillas del borde
    for n, y in enumerate(TOMAS, 1):
        linea({1: -1.5, 2: -45, 6: -64}.get(n, -20), y, HB + 2, y, BL, 1.6)
        linea(5, y - 42, 29, y - 17, BL, 2.0)
        caja(43.5, 46.8, y - 33, y - 1, BL)
        if n == 1: caja(43.5, 46.8, y - 71, y - 53, BL)
        else: caja(43.5, 46.8, y - 84, y - 59, BL); caja(43.5, 46.8, y - 89, y - 87.5, BL); caja(50, 53.5, y - 64, y - 62, AM); caja(50, 53.5, y - 94, y - 92, AM)
        rotulo(51.5, y - 12, str(n), 6.5)
        yt = y + 19; caja(56.5, 68, yt - 0.8, yt + 0.8, AM); d.polygon([P(59.5, yt - 1), P(65, yt - 1), P(62.2, yt - 5)], fill=AM)
        caja(62, 67, y - 5, y - 3, NA)
    # punto de toma de estribor, a proa de la grua
    linea(-HB - 2, -317.5, -9.5, -317.5, BL, 1.6); caja(-43.8, -40.5, -351, -319, BL); caja(-44.5, -41.2, -384, -374, BL); rotulo(-50, -332, "7", 6.5); caja(-63, -59, -346, -344, NA)
    # linea de seguridad, roja y blanca, y linea naranja junto al escalon de la rampa
    y = FD_END - 4
    while y > TIP + 12:
        linea(-2.2, y, -2.2, y - 6.5, BL, 0.9); linea(-2.2, y - 6.5, -2.2, y - 10, RO, 0.9); y -= 10
    linea(XR - 1.8, -290, XR - 1.8, CUT0 - 2, NA, 1.2)
    # linea de despegue: banda negra estrecha entre dos lineas blancas, con marcas amarillas cada 3 m y largas cada 15 m
    ya, yb = NOTCH[2] - 8, TIP + 14; band(30.6, 38.8, ya, yb, (34, 36, 38, 255))
    for x in (30.4, 39.0):
        for k in range(40): linea(x, ya + (yb - ya) * k / 40, x, ya + (yb - ya) * (k + 1) / 40, BL, 0.9)
    k = 0; y = yb + 8
    while y < ya:
        if k % 5 == 0: linea(29, y, 40.4, y, AM, 1.0)
        else: linea(32.8, y, 36.6, y, AM, 0.7)
        y += 12.8; k += 1
    caja(13, 62.5, TIP + 7, TIP + 11, AM)                  # barra amarilla al final de la rampa
    c = sg.chart(charts, "red_r")
    for k in range(10): a, b = CUT1 - 8.4 * k, CUT1 - 8.4 * (k + 1); q = lambda x, y: to_px(c, (x, y, fd_z(y))); d.line([q(XR - 0.3, a), q(XR - 5.4, (a + b) / 2), q(XR - 0.3, b)], fill=(196, 198, 194, 255), width=1); d.line([q(XR - 5.6, a), q(XR - 5.6, b)], fill=(206, 208, 204, 255), width=1)
    # redes de seguridad: malla oscura con la celosia clara en zigzag
    for key, sx in (("red_p", 1), ("red_s", -1)):
        c = sg.chart(charts, key); q = lambda x, y: to_px(c, (sx * x, y, FD))
        for s_, ya, yb in REDES:
            if s_ != sx: continue
            n = round((ya - yb) / 8); paso = (yb - ya) / n
            for k in range(n):
                a, m, b = ya + paso * k, ya + paso * (k + 0.5), ya + paso * (k + 1)
                d.line([q(HB + 4.3, a), q(HB + 9.4, m), q(HB + 4.3, b)], fill=(196, 198, 194, 255), width=1); d.line([q(HB + 9.6, a), q(HB + 9.6, b)], fill=(206, 208, 204, 255), width=1)
    # pared del castillo: puertas y portillo
    for c in charts:
        for f in c["faces"]:
            if f["kind"] != "proa_muro": continue
            g = lambda u, z: to_px(c, (-hull_hw(CUT0) + (hull_hw(CUT0) + XR) * u, CUT0 + (CUT1 - CUT0) * u, z))
            for u, z0, z1, e in ((0.24, ZC, ZC + 8, 0.025), (0.42, ZC, ZC + 8, 0.025), (0.60, ZC, ZC + 8, 0.025), (0.78, ZC + 3, ZC + 6, 0.02)): d.polygon([g(u - e, z0), g(u + e, z0), g(u + e, z1), g(u - e, z1)], fill=(112, 116, 114, 255), outline=(68, 72, 71, 255))

def extra(img, d, charts, density, to_px):
    pinta_isla(d, charts, to_px, density)
    font = lambda h: ImageFont.truetype(sg.FONT, max(6, int(h)))
    WIN, WHITE, YEL = (26, 32, 38, 255), (228, 228, 224, 255), (226, 186, 40, 255)
    rnd = random.Random(61)
    for c in charts:
        for f in c["faces"]:
            k = f["kind"]; poly = [to_px(c, p) for p in f["pts"]]
            xs = [p[0] for p in poly]; ys = [p[1] for p in poly]
            x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys); w, h = x1 - x0, y1 - y0
            vert = abs(f["n"][2]) < 0.6
            if k == "bridge_front":
                n = max(4, int(w / (3.0 * density)))
                for i in range(n):
                    a = x0 + w * (0.05 + 0.9 * i / n); b = a + w * 0.9 / n * 0.8
                    d.polygon([(a, y0 + h * 0.25), (b, y0 + h * 0.25), (b, y0 + h * 0.55), (a, y0 + h * 0.55)], fill=WIN)
            elif k in ("funnel_top", "dark_top"):
                d.polygon(poly, fill=(32, 32, 34, 255))
            elif k == "super" and vert and h > 8 * density:
                for i in range(int(w / (9 * density))):
                    if rnd.random() < 0.45:
                        cx = x0 + (i + 0.5) * 9 * density; cy = y0 + h * 0.3
                        d.rectangle((cx - density, cy - 1.5 * density, cx + density, cy + 1.5 * density), fill=WIN)
    # --- casco: obra viva roja, flotacion negra, L-61, aberturas y ancla
    for key, side in (("hull_s", 1), ("hull_p", -1)):
        c = sg.chart(charts, key)
        for f in c["faces"]:
            if max(p[2] for p in f["pts"]) <= 0.01:
                d.polygon([to_px(c, p) for p in f["pts"]], fill=(148, 46, 40, 255))
        d.rectangle((c["px"], to_px(c, (0, 0, 4.2))[1], c["px"] + c["w"], to_px(c, (0, 0, 0))[1]), fill=(30, 30, 32, 255))
        X = side * HB
        q = lambda y, z: to_px(c, (X, y, z)); lado = 1 if side > 0 else -1
        # numeral, con el mismo criterio que en las fragatas: gris claro, letra normal y la mitad del alto del costado
        d.text(q(-193 if side > 0 else -188.5, 42), NUMERAL, fill=(178, 182, 182, 255), font=font(42 * density), anchor="mm")
        def hueco(y, z, a, b, col=(44, 47, 49, 255), borde=(78, 81, 81, 255)): u, v = q(y - a, z + b), q(y + a, z - b); d.rectangle((min(u[0], v[0]), min(u[1], v[1]), max(u[0], v[0]), max(u[1], v[1])), fill=col, outline=borde)
        # nicho del ancla
        d.polygon([q(-364, 31), q(-374, 31), q(-389, 15), q(-371, 15)], fill=(48, 50, 52, 255), outline=(112, 115, 114, 255))
        # orificios de amarre, con el aro claro
        for y, z in ((-434, 56), (-425, 56), (-395, 52), (-381, 52), (-367, 52), (-353, 52), (-331, 52)):
            a = q(y, z); e = 1.5 * density; d.ellipse((a[0] - e, a[1] - e * 0.8, a[0] + e, a[1] + e * 0.8), fill=(206, 208, 204, 255)); e *= 0.62; d.ellipse((a[0] - e, a[1] - e * 0.8, a[0] + e, a[1] + e * 0.8), fill=(34, 36, 38, 255))
        for y, z in ((-173, 68), (-14, 61), (59, 75), (296, 60)):          # rejillas de ventilacion, por parejas
            for e in (-4.2, 4.2): hueco(y + e, z, 3.0, 4.2, (88, 91, 90, 255), (66, 69, 69, 255))
        for y, z in ((-300, 70), (-262, 62), (-130, 72), (-118, 58), (20, 70), (120, 66), (236, 70), (352, 66)): hueco(y, z, 1.6, 1.6)
        for sx, yb, l in NICHOS:                                                # hueco de la embarcacion
            if sx == side: hueco(yb, sum(NICHE_Z) / 2, l, (NICHE_Z[1] - NICHE_Z[0]) / 2, (44, 46, 48, 255), (112, 115, 114, 255))
        if side < 0: hueco(92, 60, 5, 5, (44, 46, 48, 255))
    # --- espejo de popa: puerta del dique con lamas
    c = sg.chart(charts, "transom")
    for f in c["faces"]:                                    # espejo: obra viva roja y flotacion negra, como el casco
        if max(p[2] for p in f["pts"]) <= 0.01:
            d.polygon([to_px(c, p) for p in f["pts"]], fill=(148, 46, 40, 255))
        elif min(p[2] for p in f["pts"]) < -0.01:            # cara que cruza la flotacion: su parte sumergida
            lo = [p for p in f["pts"] if p[2] < 0]
            if lo:
                xa_ = min(p[0] for p in f["pts"]); xb_ = max(p[0] for p in f["pts"])
                zm = min(p[2] for p in f["pts"]); pa, pb = to_px(c, (xa_, espejo(0), 0)), to_px(c, (xb_, espejo(zm), zm))
                d.rectangle((min(pa[0], pb[0]), min(pa[1], pb[1]), max(pa[0], pb[0]), max(pa[1], pb[1])), fill=(148, 46, 40, 255))
    pa, pb = to_px(c, (0, espejo(4.2), 4.2)), to_px(c, (0, espejo(0.0), 0.0))
    d.rectangle((c["px"], min(pa[1], pb[1]), c["px"] + c["w"], max(pa[1], pb[1])), fill=(30, 30, 32, 255))
    E = lambda x, z: to_px(c, (x, espejo(z), z))
    def R(x0, x1, z0, z1, **k): a, b = E(x0, z0), E(x1, z1); d.rectangle((min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1])), **k)
    R(-DOCK_HW - 2, DOCK_HW + 2, 2, 48, fill=(62, 65, 67, 255))                # hueco de la compuerta
    for z0, z1 in ((2.5, 15), (17.5, 30), (33, 44)):                         # paños reforzados, en tres filas
        for k in range(8):
            x = -DOCK_HW + 2 * DOCK_HW * k / 8; R(x + 0.7, x + 2 * DOCK_HW / 8 - 0.7, z0, z1, fill=(92, 96, 98, 255))
    for z in (16.2, 31.5): R(-DOCK_HW, DOCK_HW, z - 1.1, z + 1.1, fill=(150, 153, 151, 255))   # vigas horizontales
    for x in (-50, -56): R(x - 1.6, x + 1.6, 13, 19, fill=(58, 60, 62, 255), outline=(110, 113, 112, 255))   # dos portillos a estribor
    for c in charts:                                                        # mamparo: puertas, persiana y portillos
        for f in c["faces"]:
            if f["kind"] != "mamparo": continue
            sx = 1 if f["pts"][1][0] > 0 else -1; P = lambda x, z: to_px(c, (sx * x, FD_END + ESCALON * (1 - z / 19), AFT_DECK + z))
            def M(x0, x1, z0, z1, col): a, b = P(x0, z0), P(x1, z1); d.rectangle((min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1])), fill=col, outline=(84, 87, 86, 255))
            M(33, 37, 0.3, 9, (124, 127, 125, 255)); M(42, 50, 12.5, 18, (126, 112, 92, 255) if sx > 0 else (112, 115, 114, 255)); M(54, 57, 0.3, 8, (124, 127, 125, 255)); M(39, 40.6, 10, 12, (44, 46, 48, 255))
    # --- cubierta de vuelo: franja oscura de despegue a babor (sigue por la rampa), con sus lineas blancas,
    #     linea central discontinua y lineas transversales blancas que cruzan hasta la isla
    t = sg.chart(charts, "fdeck")
    P = lambda x, y: to_px(t, (x, y, fd_z(y)))
    def band(x0, x1, ya, yb, col):
        pts = []
        for y in [ya + (yb - ya) * i / 24 for i in range(25)]: pts.append(P(x0, y))
        for y in [yb + (ya - yb) * i / 24 for i in range(25)]: pts.append(P(x1, y))
        d.polygon(pts, fill=col)
    marcas(img, d, charts, P, band, density, to_px)
    for key in ("flag_s", "flag_p"):
        c = next((c for c in charts if c["key"] == key), None)
        if c is None: continue
        x0, y0, w, h = c["px"], c["py"], c["w"], c["h"]
        d.rectangle((x0 - 1, y0 - 1, x0 + w + 1, y0 + h + 1), fill=(198, 11, 30, 255))
        d.rectangle((x0 - 1, y0 + h * 0.25, x0 + w + 1, y0 + h * 0.75), fill=(255, 196, 0, 255))
