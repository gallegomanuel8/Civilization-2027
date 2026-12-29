"""F-110 clase Bonifaz (F-111), para tools/shipgen.py.

Unidades del modelo plantilla (Type 45): eslora 450 (~3,1 por metro, 145 m), proa en -Y, flotacion z = 0.
Perfil de la F-111, a partir de fotos de la Bonifaz: proa ancha y redondeada, cañon OTO 127/64 y VLS Mk41 a proa; costado
liso de una sola plancha que sube hasta lo alto de la torre; basamento, torre con rejillas y aguja lisa; NSM, chimenea y
hangar con dos puertas y cabina de control de vuelo; espejo de popa vertical.
Las piezas sueltas de este modulo (bulb, dish, launcher, sentinel, flag, make_extra...) las usa tambien f100.py: no cambiarlas.
"""
import math, random
from PIL import Image, ImageDraw, ImageFont
import shipgen as sg

NUMERAL = "F-111"
Y_BOW, Y_STERN, HB, DRAFT = -265.0, 184.0, 26.2, 16.0
W = 28.5                              # semimanga a paño con el costado del casco (sin pasillos laterales)
D = 17.0                              # cubierta principal: a ras de la cubierta de vuelo desde la popa hasta el mastil

def deck(y):                          # plana a la altura de la cubierta de vuelo hasta el mastil; desde ahi sube hacia la proa
    if y < -115: s = (y + 265) / 100; return 33.0 - 7.32 * s - 0.96 * s * s      # canto del casco, ajustado a la vez a las fotos de costado y de proa
    return D + 3.0 * ((-55 - y) / 60) ** 1.45 if y < -55 else D

def bulb(s, y0=-168.0, y1=-212.0, tip=-228.0, z=-7.0, r=7.0, seg=10):
    """Bulbo de proa: cilindro horizontal que nace dentro del casco y acaba en punta redondeada."""
    ring = lambda y, rr: [(rr * math.cos(2 * math.pi * k / seg), y, z + rr * math.sin(2 * math.pi * k / seg)) for k in range(seg)]
    a, b, c = ring(y0, r), ring(y1, r), ring((y1 + tip) / 2 + 2, r * 0.75)
    ins = (0, (y0 + y1) / 2, z)
    for k in range(seg):
        j = (k + 1) % seg
        s.face([a[k], a[j], b[j], b[k]], "bulb", ins)
        s.face([b[k], b[j], c[j], c[k]], "bulb", ins)
        s.face([c[k], c[j], (0, tip, z)], "bulb", ins)

def platform(s):
    """Plataforma comun (F-110 y F-100): casco, bulbo, cabrestantes y bolardos."""
    s.hull(Y_BOW, Y_STERN, HB, deck, DRAFT, bow_len=165, stem_rake=0.19, flare=0.10, bow_fine=0.95)
    bulb(s)
    for x in (-12, 12):
        for y in (-215, -195):
            s.cylinder((x, y, deck(y)), (x, y, deck(y) + 1.6), 0.9, "dark", seg=6)
    for x in (-6, 6):
        s.cylinder((x, -200, deck(-200)), (x, -200, deck(-200) + 2.2), 2.0, "super", seg=8)
    for x in (-20, 20):
        for y in (130, 172):
            s.cylinder((x, y, 17), (x, y, 18.4), 0.9, "dark", seg=6)

def flag(s, base, length=8.0, height=5.4):
    """Bandera de España pequeña colgada de un pico que sale hacia popa desde 'base' (dos caras, una por banda)."""
    x0, y, z = base
    s.cylinder((0, y + 0.5, z), (0, y + length + 1, z + 0.8), 0.35, "antenna", seg=4)
    fy0, fy1, fz0, fz1 = y + length + 1, y + 2 * length + 1, z + 0.8, z + 0.8 - height
    for sx, key in ((1, "flag_s"), (-1, "flag_p")):
        x = sx * 0.15
        s.face([(x, fy0, fz1), (x, fy1, fz1), (x, fy1, fz0), (x, fy0, fz0)], "flag", (-sx, (fy0 + fy1) / 2, (fz0 + fz1) / 2), chart=key)

def hex_frustum(s, foot, ym, z0, z1, kb, kx, ky, kinds, top_kind, lean=0.0):
    """Bloque de planta poligonal (lista de (x, y)) que se estrecha con la altura: la base se ensancha 'kb' en X y la
    tapa se escala 'kx' en X y 'ky' en Y respecto a 'ym'; 'lean' desplaza la tapa a popa. kinds: tipo o lista (una por cara)."""
    kinds = kinds if isinstance(kinds, list) else [kinds] * len(foot)
    bot = [(x * kb, y, z0) for x, y in foot]
    tp = [(x * kx, ym + lean + (y - ym) * ky, z1) for x, y in foot]
    c = (0, ym, (z0 + z1) / 2)
    for i in range(len(foot)):
        j = (i + 1) % len(foot)
        s.face([bot[i], bot[j], tp[j], tp[i]], kinds[i], c)
    s.face(tp, top_kind, c)

def bulwark(s, y0=-262.0, y1=-140.0, h=3.2, th=0.9, step=5.0):
    """Amurada (reborde que hace de barandilla) a lo largo del borde de la cubierta de proa, desde la roda hasta la
    superestructura: sigue la curva del casco a la altura de la cubierta y el arrufo."""
    import math
    def edge(y):                                          # semimanga del casco a la altura de la cubierta (como shipgen.hull)
        tb = (y - Y_BOW) / 165.0
        fb = 1.0 if tb >= 1 else max(0.0, math.sin(max(0.0, tb) * math.pi / 2)) ** 0.95
        return HB * 1.10 * fb
    ys = [y0 + k * step for k in range(int((y1 - y0) / step) + 1)] + [y1]
    for ya, yb in zip(ys, ys[1:]):
        for sx in (1, -1):
            xa, xb = sx * edge(ya), sx * edge(yb); za, zb = deck(ya), deck(yb)
            ia, ib = xa - sx * th, xb - sx * th
            oa, ob = xa + sx * 0.25, xb + sx * 0.25           # ligera caida hacia fuera
            ins = (sx * max(0.0, edge((ya + yb) / 2) - th / 2), (ya + yb) / 2, (za + zb) / 2 + h / 2)
            s.face([(xa, ya, za), (xb, yb, zb), (ob, yb, zb + h), (oa, ya, za + h)], "flush", ins)          # cara exterior
            s.face([(ia, ya, za), (ib, yb, zb), (ib - sx * 0.0, yb, zb + h), (ia, ya, za + h)], "super", ins) # cara interior
            s.face([(oa, ya, za + h), (ob, yb, zb + h), (ib, yb, zb + h), (ia, ya, za + h)], "super_top", ins)  # remate

def ensign(s, y, z, staff=13.0, length=9.0, height=6.0):
    """Bandera de popa: asta vertical en (0, y) desde la cubierta z, con la bandera de España colgada de ella hacia
    popa por su lado del mastil (dos caras, una por banda)."""
    s.cylinder((0, y, z), (0, y, z + staff), 0.4, "antenna", seg=5)
    s.dome((0, y, z + staff), 0.7, "antenna", seg=5)                                           # perilla
    fy0, fy1, fz0, fz1 = y + 0.4, y + 0.4 + length, z + staff - 0.6, z + staff - 0.6 - height
    for sx, key in ((1, "flag_s"), (-1, "flag_p")):
        x = sx * 0.15
        s.face([(x, fy0, fz1), (x, fy1, fz1), (x, fy1, fz0), (x, fy0, fz0)], "flag", (-sx, (fy0 + fy1) / 2, (fz0 + fz1) / 2), chart=key)

def _tr(center, yaw=0.0, pitch=0.0):
    """Transformacion de un punto local (como obox): giro 'pitch' sobre X y 'yaw' sobre Z, y traslado."""
    cy, sy = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    cp, sp = math.cos(math.radians(pitch)), math.sin(math.radians(pitch))
    def tr(p):
        x, y, z = p
        y, z = y * cp - z * sp, y * sp + z * cp
        x, y = x * cy - y * sy, x * sy + y * cy
        return (center[0] + x, center[1] + y, center[2] + z)
    return tr

def mk45(s, yg, zg, k=1.0):
    """Cañon Mk 45 Mod 2 de 127/54: escudo redondeado de planta eliptica que se estrecha y retrasa al subir (frente
    tumbado y techo bombeado), mantelete y tubo negro de 54 calibres sin freno de boca. Proa hacia -Y."""
    s.cylinder((0, yg + 0.5 * k, zg - 1), (0, yg + 0.5 * k, zg + 1.0 * k), 6.2 * k, "super", seg=12)
    rings = [(1.0, 5.6, 8.0, 0.5), (3.8, 5.4, 7.4, 1.0), (5.6, 4.6, 6.0, 1.8), (6.6, 3.2, 4.2, 2.4)]
    N = 16
    pts = [[(a * k * math.cos(2 * math.pi * i / N), yg + (yc + b * math.sin(2 * math.pi * i / N)) * k, zg + z * k) for i in range(N)] for z, a, b, yc in rings]
    c = (0, yg + 1.2 * k, zg + 3.5 * k)
    for r0, r1 in zip(pts, pts[1:]):
        for i in range(N):
            j = (i + 1) % N
            s.face([r0[i], r0[j], r1[j], r1[i]], "gun", c)
    s.face(pts[-1], "gun_top", c)
    zt = zg + 3.4 * k
    s.obox((0, yg - 6.4 * k, zt), (1.2 * k, 1.0 * k, 1.4 * k), "dark", pitch=-30)
    s.cylinder((0, yg - 6.0 * k, zt), (0, yg - 10.0 * k, zt + 0.2 * k), 0.95 * k, "barrel", seg=8)
    s.cylinder((0, yg - 10.0 * k, zt + 0.2 * k), (0, yg - 24.0 * k, zt + 0.85 * k), 0.62 * k, "barrel", seg=8)

def dish(s, c, n, r, depth=1.2, seg=12):
    """Antena parabolica (iluminador): plato concavo de radio 'r' mirando hacia 'n', con su dorso oscuro."""
    n = sg.norm(n); a = sg.norm(sg.cross(n, (0, 0, 1) if abs(n[2]) < 0.9 else (1, 0, 0))); b = sg.cross(n, a)
    rim = [tuple(c[q] + r * (math.cos(2 * math.pi * i / seg) * a[q] + math.sin(2 * math.pi * i / seg) * b[q]) for q in range(3)) for i in range(seg)]
    mid = [tuple(c[q] + 0.55 * r * (math.cos(2 * math.pi * i / seg) * a[q] + math.sin(2 * math.pi * i / seg) * b[q]) - 0.7 * depth * n[q] for q in range(3)) for i in range(seg)]
    apex = tuple(c[q] - depth * n[q] for q in range(3))
    front = tuple(c[q] - 10 * n[q] for q in range(3)); back = tuple(c[q] + 10 * n[q] for q in range(3))
    for i in range(seg):
        j = (i + 1) % seg
        s.face([rim[i], rim[j], mid[j], mid[i]], "dish", front); s.face([mid[i], mid[j], apex], "dish", front)
        o = lambda P_: tuple(P_[q] - 0.25 * n[q] for q in range(3))               # dorso algo separado (sin parpadeo)
        s.face([o(rim[i]), o(mid[i]), o(mid[j]), o(rim[j])], "dark", back); s.face([o(mid[i]), o(apex), o(mid[j])], "dark", back)
    s.cylinder(apex, tuple(apex[q] - 1.2 * n[q] for q in range(3)), 0.9, "dark", seg=6)

def sentinel(s, x, y, z):
    """Montaje Sentinel de 30 mm: base, torreta facetada, tubo negro y sensor a un costado."""
    s.cylinder((x, y, z), (x, y, z + 1.2), 2.6, "super", seg=10)
    s.obox((x, y + 0.4, z + 2.9), (2.3, 3.0, 1.7), "gun", inset=0.28)
    s.cylinder((x, y - 2.6, z + 2.9), (x, y - 11.0, z + 3.1), 0.36, "barrel", seg=6)
    s.obox((x + 2.6, y - 0.5, z + 3.6), (0.7, 0.9, 0.8), "dark")

def launcher(s, center, yaw, pitch, L=17.0, r=1.45, gap=3.3):
    """Lanzador de cuatro tubos (2 x 2) en su cuna, orientado como obox."""
    tr = _tr(center, yaw, pitch)
    s.obox((center[0], center[1], center[2] - 2.4), (1.0, 2.5, 1.2), "dark", yaw=yaw)            # pedestal
    for ix in (-0.5, 0.5):
        for iz in (-0.5, 0.5):
            p0 = tr((ix * gap, -L / 2, iz * gap)); p1 = tr((ix * gap, L / 2, iz * gap))
            s.cylinder(p0, p1, r, "launcher", seg=8)
    for yy in (-L * 0.3, L * 0.3):                                                                # abrazaderas
        q = tr((0, yy, 0)); s.obox(q, (gap + 0.4, 0.5, gap + 0.4), "dark", yaw=yaw, pitch=pitch)

def face_octagon(d, c, f, to_px, size=0.62, v=0.55, fill=(84, 88, 92, 255), outline=(52, 54, 58, 255), grid=0, grid_col=None):
    """Dibuja un octogono regular sobre una cara (en sus coordenadas del mundo): centrado a lo ancho, a la altura
    relativa 'v'; 'size' = diametro respecto al menor de ancho y alto de la cara. 'grid' lineas de rejilla."""
    P = f["pts"]; nrm = f["n"]
    lo = [(P[0][q] + P[1][q]) / 2 for q in range(3)]; hi = [(P[2][q] + P[3][q]) / 2 for q in range(3)]
    C = [lo[q] + (hi[q] - lo[q]) * v for q in range(3)]
    R = sg.norm(sg.sub(P[1], P[0])); U = sg.norm(sg.cross(nrm, R))
    if sg.dot(U, sg.sub(hi, lo)) < 0: U = tuple(-u for u in U)
    wb = math.dist(P[0], P[1]); wt = math.dist(P[2], P[3]); hh = math.dist(lo, hi)
    rad = size * min(min(wb, wt), hh) / 2
    pt = lambda a, b: to_px(c, tuple(C[q] + a * R[q] + b * U[q] for q in range(3)))
    d.polygon([pt(rad * math.cos(math.pi / 8 + i * math.pi / 4), rad * math.sin(math.pi / 8 + i * math.pi / 4)) for i in range(8)], fill=fill, outline=outline)
    for i in range(1, grid + 1):
        bb = -rad * 0.85 + 1.7 * rad * i / (grid + 1); w = math.sqrt(max(0.0, rad * rad * 0.85 - bb * bb))
        d.line([pt(-w, bb), pt(w, bb)], fill=grid_col or outline)
        d.line([pt(bb, -w), pt(bb, w)], fill=grid_col or outline)

def oto127(s, yg, zg, k=1.0):
    """Cañon Leonardo OTO 127/64 LW: base circular baja, torre furtiva facetada (planta en punta hacia proa, costados
    inclinados hacia dentro y frente muy tumbado), mantelete con la ranura del tubo y tubo largo y fino sin freno de
    boca, con su manguito en la raiz, en negro. Proa hacia -Y; 'k' escala el conjunto. Atado al casco (hueso 0)."""
    s.cylinder((0, yg + 1.0 * k, zg - 1), (0, yg + 1.0 * k, zg + 1.0 * k), 6.0 * k, "super", seg=12)     # anillo de la base
    # planta de la torre: popa ancha y recta, costados paralelos y morro en punta truncada
    foot = [(-3.0, -9.5), (3.0, -9.5), (6.4, -3.0), (6.4, 6.5), (4.8, 8.5), (-4.8, 8.5), (-6.4, 6.5), (-6.4, -3.0)]
    top = [(-2.0, -4.0), (2.0, -4.0), (4.4, -1.2), (4.4, 5.6), (3.4, 7.2), (-3.4, 7.2), (-4.4, 5.6), (-4.4, -1.2)]
    z0, z1 = zg + 1.0 * k, zg + 6.2 * k
    B = [(x * k, yg + y * k, z0) for x, y in foot]; T = [(x * k, yg + y * k, z1) for x, y in top]
    c = (0, yg, (z0 + z1) / 2)
    for i in range(len(B)):
        j = (i + 1) % len(B)
        s.face([B[i], B[j], T[j], T[i]], "gun", c)
    s.face(T, "gun_top", c)
    # mantelete (ranura del tubo) sobre el frente tumbado, tubo largo y fino con manguito en la raiz
    zt = zg + 3.4 * k
    s.obox((0, yg - 6.6 * k, zt), (1.3 * k, 1.2 * k, 1.5 * k), "dark", pitch=-35)
    s.cylinder((0, yg - 7.0 * k, zt), (0, yg - 11.5 * k, zt + 0.22 * k), 0.95 * k, "barrel", seg=8)
    s.cylinder((0, yg - 11.5 * k, zt + 0.22 * k), (0, yg - 22.0 * k, zt + 0.75 * k), 0.6 * k, "barrel", seg=8)

# --- casco propio de la F-111: proa ancha y redondeada a la altura de la cubierta y estrecha en la flotacion
# (altura relativa, retraso de la roda, exponente, longitud y llenado de la proa); -1 = quilla, 0 = flotacion, 1 = canto del casco.
# Ajustados a la vez a la foto de costado y a la de proa, y a los puntos del casco que se ven en las dos
NIVELES = [(-1, 50.0, 1.10, 205, 1.7), (-0.55, 38.5, 1.10, 212, 1.7), (0, 35.4, 1.107, 217, 1.70), (0.2, 29.1, 1.06, 209, 1.57),
           (0.45, 20.1, 0.957, 187, 1.51), (0.7, 10.6, 0.762, 165, 1.42), (0.85, 5.2, 0.65, 145, 1.26), (1, 0.0, 0.46, 115, 1.05)]

def semimanga(j, y):
    f, off, p, L, n = NIVELES[j]
    t = (y - (Y_BOW + off)) / L
    fb = 1.0 if t >= 1 else (1 - (1 - max(0.0, t)) ** n) ** p
    sec = 0.05 + 0.95 * math.sin((1 + f) * math.pi / 2) ** 0.55 if f < 0 else 1 + 0.10 * f
    fs = 1 - 0.12 * max(0.0, (y - 104) / (Y_STERN - 104)) ** 1.25                # se estrecha a popa del hangar
    b = HB * fb * fs * sec
    return min(b, X(deck(y) - D) + 0.05) if f >= .7 and y < 111 else b            # el canto va a paño con la plancha del costado

def manga_z(y, z):
    """Semimanga del casco a la altura z (por encima de la flotacion): los niveles de NIVELES, interpolados."""
    f = max(0.0, min(1.0, z / deck(y)))
    for a, b in zip(NIVELES[2:], NIVELES[3:]):
        if f <= b[0]: k = (f - a[0]) / (b[0] - a[0]); _, off, p, L, n = [u + (v - u) * k for u, v in zip(a, b)]; break
    t = max(0.0, min(1.0, (y - (Y_BOW + off)) / L)); return HB * (1 - (1 - t) ** n) ** p * (1 + 0.10 * f)

def sube(p):
    """La obra viva sube y se recoge hacia la popa, de la flotacion para abajo."""
    x, y, z = p
    if z >= 0: return p
    q = max(0.0, y - 150) / 34
    return (x * (1 - 0.10 * q), y + q * z * 1.9, z)

CASCO = set()                                               # puntos del casco, para suavizar solo sus normales
YF = -215.0                                                 # desde aqui a proa, el casco sube por encima de la cubierta y hace de amurada
def casco_f111(s, n=44):
    g = []
    for k in range(n + 1):
        t = (k / n) ** 2.1; fila = []
        for j, (f, off, *_) in enumerate(NIVELES):
            y = Y_BOW + t * (Y_STERN - Y_BOW); y += off * max(0.0, 1 - (y - Y_BOW) / 125) ** 1.5      # secciones rectas a popa del puente; en la proa siguen la roda
            fila.append(sube((semimanga(j, y), y, f * DRAFT if f < 0 else f * deck(y))))
        g.append(fila)
    CASCO.clear(); CASCO.update((sx * p[0], p[1], p[2]) for fila in g for p in fila for sx in (1, -1))
    for sx, clave in ((1, "hull_s"), (-1, "hull_p")):
        for i in range(n):
            for j in range(len(NIVELES) - 1):
                a, b, c, d = [(sx * x, y, z) for x, y, z in (g[i][j], g[i][j + 1], g[i + 1][j + 1], g[i + 1][j])]
                for tri in ((a, b, c), (a, c, d)):            # triangulos: las caras de la proa no son planas
                    if len(set(tri)) == 3: s.face(list(tri), clave, (0, (a[1] + c[1]) / 2 + 3, (a[2] + b[2]) / 2), chart=clave)
    for i in range(n):                                        # cubierta (la de proa la pone cubierta_proa)
        a, b = g[i][-1], g[i + 1][-1]
        if b[1] > YF: s.face([a, b, (-b[0], b[1], b[2]), (-a[0], a[1], a[2])], "deck", (0, a[1], -100), chart="deck")
    for a, b in zip(g[-1], g[-1][1:]):                        # espejo de popa
        s.face([a, b, (-b[0], b[1], b[2]), (-a[0], a[1], a[2])], "transom", (0, Y_STERN - 10, 0), chart="transom")

def borda_f111(s, y_puente=-137.0, paso=7.0):
    """Cara interior y remate de la amurada de la punta, y barandilla fina desde ahi hasta el puente."""
    ys = [-264.99, -264.6, -264, -263.2, -262, -259, -255.5, -250, -243, -235, -225, YF]
    fuera = lambda y: (semimanga(-1, y) + .12, y - .05, deck(y) + .02); dentro = lambda y: (max(0.0, semimanga(-1, y) - .5), y + max(.15, .9 - .25 * (y + 265)), deck(y)); pie = lambda y: (max(0.0, manga_z(max(y, -261.7), cub(y)) - .4), max(y, -261.7) + .15, cub(y) - .3)
    for a, b in zip(ys, ys[1:]):
        for sx in (1, -1):
            m = lambda p: (sx * p[0], p[1], p[2])
            s.face([m(dentro(a)), m(dentro(b)), m(pie(b)), m(pie(a))], "super", (sx * 200, (a + b) / 2 - 60, 30)); s.face([m(fuera(a)), m(fuera(b)), m(dentro(b)), m(dentro(a))], "super_top", (0, a, 0))
    a, b = dentro(ys[0]), pie(ys[0]); s.face([(-a[0], a[1], a[2]), a, b, (-b[0], b[1], b[2])], "super", (0, -300, 40))      # cierre en la punta
    q = fuera(ys[0]); s.face([(-q[0], q[1], q[2]), q, a, (-a[0], a[1], a[2])], "super_top", (0, -264, 0))
    y = YF + 2
    while y <= y_puente:
        for sx in (1, -1):
            x = sx * (borde_cub(y)[0] - 0.4); s.cylinder((x, y, cub(y)), (x, y, cub(y) + 3.4), 0.16, "rail", seg=4)
            if y + paso <= y_puente:
                y2 = y + paso; x2 = sx * (borde_cub(y2)[0] - 0.4)
                for h in (1.8, 3.4): s.cylinder((x, y, cub(y) + h), (x2, y2, cub(y2) + h), 0.12, "rail", seg=4)
        y += paso

def repisa(s):
    """Repisa que sobresale bajo el hueco de babor."""
    w = lambda y, z, g=0: (manga_z(y, z) + g, y, z); a = [w(-195.9, 8.6), w(-192.1, 8.6), w(-192.1, 8.6, 2.2), w(-195.9, 8.6, 2.2)]; b = [w(-195.9, 6.8), w(-192.1, 6.8), w(-192.1, 8.0, 1.8), w(-195.9, 8.0, 1.8)]; c = (manga_z(-194, 8) + .6, -194, 8)
    s.face(a, "ancla", c); s.face(b, "canto", c); s.face([a[2], a[3], b[3], b[2]], "ancla", c)
    for k, n in ((1, 2), (0, 3)): s.face([a[k], a[n], b[n], b[k]], "ancla", c)

def ancla(s):
    """Ancla estibada en la roda (travesaño con las uñas y dos placas que suben por los costados) y bocina redonda encima."""
    m = lambda sx, L: [(sx * x, y, z) for x, y, z in L]
    for sx in (1, -1):
        P = m(sx, [(0, -246.9, 15.4), (3.7, -240.4, 18.3), (3.5, -244.4, 13.4), (0, -246.3, 13.4)]); s.face(P[:3], "ancla", (0, -230, 14)); s.face([P[0], P[2], P[3]], "ancla", (0, -230, 14))
        Q = [(x, y + .5, z) for x, y, z in P]; s.face(Q[:3], "ancla", (0, -260, 14)); s.face([P[0], P[1], Q[1], Q[0]], "ancla", (0, -243, 10)); s.face([P[1], P[2], Q[2], Q[1]], "ancla", (0, -243, 16))
    c = (0, -245, 13); b = [(-3.5, -243.4), (3.5, -243.4), (3.5, -246.3), (-3.5, -246.3)]
    s.poly_prism(b, 11.9, 13.7, "ancla", shrink=0.0, top_kind="ancla"); s.face([(x, y, 11.9) for x, y in b], "canto", c); s.obox((0, -246.5, 13.0), (.55, .35, .95), "dark")
    n = sg.norm((0, -.74, -.67)); p = (0, -251.9, 21.4); s.cylinder(sg.add(p, sg.mul(n, -1.2)), sg.add(p, sg.mul(n, .55)), 1.35, "canto", seg=12); s.cylinder(sg.add(p, sg.mul(n, .2)), sg.add(p, sg.mul(n, .62)), .95, "dark", seg=10)

# ----------------------------------------------------------------------------- superestructura
A = 0.199
ZQ, A2 = 22.4, 0.222                                        # por encima de los alerones la plancha se tumba mas (fotos de costado y de proa)
X = lambda z: 28.6 - A * min(z, ZQ) - A2 * max(0.0, z - ZQ) # plano del costado: semimanga a la altura z sobre D, hasta lo alto de la torre
ZR = 67.0                                                   # techo de la torre (sobre D)
# aristas verticales de la torre, medidas en la foto de costado: costado-diagonal, costado-popa y frente-diagonal
es = lambda z: -93.3 + (z - 23) * 0.111
ea = lambda z: -71.6 - (z - 27) * 0.19
def ef(z): return 5.5 + 0.118 * (66.5 - z), -99.1 - 0.257 * (66.5 - z)
def eb(z): return 5.5 + 0.118 * (66.5 - z), -68.5 + 0.257 * (66.5 - z)      # diagonal-popa: simetrica de la de proa (foto de popa)
def diag(z, x):                                             # y de la cara diagonal (prolongada hacia proa) a la altura z
    a, b = ef(z); return b - (es(z) - b) / (X(z) - a) * (a - x)
YH = 111.0                                                  # pie de la pared del hangar
ph = lambda z: YH - 4.0 * z / 22                            # esa pared, algo tumbada a proa
MUESCAS = [(-50, -45.5), (-38, -28), (-5, 4), (40, 50), (60, 75), (86, 91)]   # aberturas del antepecho (aproximadas)

def lado(s,yz):
    c=sum(p[0] for p in yz)/len(yz)
    for sx,k in((1,'wall_s'),(-1,'wall_p')): s.face([(sx*X(z),y,D+z) for y,z in yz],'wall',(0,c,D+8),chart=k)

def baranda(s,P,h=3.4):
    for a in P: s.cylinder(a,(a[0],a[1],a[2]+h),.16,'rail',seg=4)
    for a,b in zip(P,P[1:]):
        for q in(h*.53,h): s.cylinder((a[0],a[1],a[2]+q),(b[0],b[1],b[2]+q),.12,'rail',seg=4)

# --- puente, medido en la foto de costado (camara ajustada con la eslora, la manga y las lineas pintadas)
YP = -128.3                                                 # frente del puente
XV, XA = 21.0, 29.6                                         # semiancho del frente de ventanas y canto del aleron
ZS, ZF, ZT = 22.4, 26.3, 28.0                               # alfeizar, borde alto de la banda de ventanas y techo (sobre D)
xc = lambda z: X(z) + 0.7                                   # costado de la caseta, algo saliente de la pared

def cub(y):
    """Cubierta de proa: casi recta. La linea que separa el casco de la plancha clara (deck) cae mas deprisa hacia el puente."""
    return max(deck(y) if y > YF else 0.0, 26.9 + 0.030 * (-135 - y))
def borde_cub(y):                                           # semimanga del canto de esa cubierta y pie de la plancha
    p = min(X(deck(y) - D), semimanga(-1, y) - 0.05); return p - A * (cub(y) - deck(y)), p

def cubierta_proa(s):
    """Franja clara que sube desde el canto del casco hasta la cubierta de proa, y esa cubierta."""
    ys = [-261.9, -261, -259, -255.5, -250, -243, -235, -225, YF]                     # punta: cubierta hundida tras la amurada
    for a, b in zip(ys, ys[1:]):
        wa, wb = (max(0.0, manga_z(y, cub(y)) - .15) for y in (a, b)); s.face([(-wa, a, cub(a)), (wa, a, cub(a)), (wb, b, cub(b)), (-wb, b, cub(b))], "deck", (0, a, -100), chart="deck")
    ys = [YF, -205, -195, -184, -172, -160, -148, -138, YP + 1]
    for a, b in zip(ys, ys[1:]):
        (ta, pa), (tb, pb) = borde_cub(a), borde_cub(b); za, zb = cub(a), cub(b)
        for sx, k in ((1, "wall_s"), (-1, "wall_p")):
            s.face([(sx * pa, a, deck(a) - .08), (sx * pb, b, deck(b) - .08), (sx * tb, b, zb), (sx * ta, a, za)], "wall", (0, (a + b) / 2, za), chart=k)
        s.face([(-ta, a, za), (ta, a, za), (tb, b, zb), (-tb, b, zb)], "deck", (0, a, -100), chart="deck")

def puente(s):
    """Caseta baja de banda a banda: frente recto con once ventanas, chaflan con dos y costado con una; la banda de las
    ventanas cae hacia fuera y el faldon del techo hacia dentro. Alerones a ras del frente, con el fondo en cuña."""
    m = lambda sx, L: [(sx * x, y, D + z) for x, y, z in L]; c = (0, -115, D + 24); T = "super_top"; z0 = cub(YP) - D - .6
    s.face([(-X(z0), YP, D + z0), (X(z0), YP, D + z0), (X(ZS), YP, D + ZS), (-X(ZS), YP, D + ZS)], "frente", c, chart="frente")
    a, b, e = (XV, YP, ZS), (XV + .3, YP - 1.1, ZF), (XV + .1, YP - .7, ZT)                       # esquina frente-chaflan
    f, g, h = (xc(ZS), -123.4, ZS), (xc(ZF), -125.1, ZF), (xc(ZT), -124.8, ZT)                    # esquina chaflan-costado
    s.face(m(-1, [a]) + m(1, [a, b]) + m(-1, [b]), "bridge_front", c); s.face(m(-1, [b]) + m(1, [b, e]) + m(-1, [e]), "super", c)
    s.face(m(-1, [e]) + m(1, [e, h, (xc(ZT), -116.5, ZT)]) + m(-1, [(xc(ZT), -116.5, ZT), h]), T, (0, -115, D))
    for sx in (-1, 1):
        s.face(m(sx, [a, f, g, b]), "bridge_front", c); s.face(m(sx, [b, g, h, e]), "super", c)
        s.face(m(sx, [(xc(18.8), -121.8, 18.8), (xc(18.8), -116.5, 18.8), (xc(ZT), -116.5, ZT), h, g, f]), "bridge_side", c)
        s.face(m(sx, [(X(18.8) - .2, -116.5, 18.8), (xc(18.8), -116.5, 18.8), (xc(ZT), -116.5, ZT), (X(ZT) - .2, -116.5, ZT)]), "super", (sx * 20, -120, D + 23))
        # curva de la plancha del costado al pie del frente (dos caras)
        C = [(YP, 17.0), (-129.2, 13.9), (-130.7, 11.9), (-133.2, 10.8), (-136.2, cub(-136.2) - D)]; k = "wall_s" if sx > 0 else "wall_p"
        for p, q in zip(C, C[1:]):
            tri = [(YP, z0), p, q]; s.face([(sx * X(z), y, D + z) for y, z in tri], "wall", (0, -130, D + 8), chart=k)
            s.face([(sx * (X(z) - .5), y, D + z) for y, z in tri], "super", (sx * 90, -130, D + 12))
            s.face([(sx * X(p[1]), p[0], D + p[1]), (sx * X(q[1]), q[0], D + q[1]), (sx * (X(q[1]) - .5), q[0], D + q[1]), (sx * (X(p[1]) - .5), p[0], D + p[1])], T, (0, YP, D))
        # aleron: frente a ras del puente, antepecho, suelo y fondo en cuña
        w = lambda L: m(sx, L); i = (sx * 27, -110, D + 19.8); zw = 22.2; xi, yi, ya = XA - .8, YP + .8, -90.0
        s.face(w([(X(16.4), YP, 16.4), (XA, YP, 18.4), (XA, YP, zw), (X(ZS), YP, ZS)]), "frente", i, chart="frente")
        s.face(w([(XA, YP, 18.4), (XA, ya, 18.4), (XA, ya, zw), (XA, YP, zw)]), "aleron", i)
        s.face(w([(XA, ya, 18.4), (X(18.4), -87.6, 18.4), (X(zw), -87.6, zw), (XA, ya, zw)]), "aleron", i)
        s.face(w([(XA, YP, 18.4), (XA, ya, 18.4), (X(16.4), -88.4, 16.4), (X(16.4), YP, 16.4)]), "aleron_top", i)
        s.face(w([(XA, ya, 18.4), (X(18.4), -87.6, 18.4), (X(16.4), -88.4, 16.4)]), "aleron_top", i)
        s.face(w([(X(18.8) - .4, yi, 18.8), (xi, yi, 18.8), (xi, ya - .5, 18.8), (X(18.8) - .4, -88.4, 18.8)]), T, (sx * 27, -110, D))
        P = [(X(zw), yi), (xi, yi), (xi, ya - .5), (X(zw), -88.4)]; O = [(X(zw), YP), (XA, YP), (XA, ya), (X(zw), -87.6)]
        for n in range(3):
            (x0, y0), (x1, y1) = P[n], P[n + 1]; nx, ny = y1 - y0, x0 - x1; mx, my = (x0 + x1) / 2, (y0 + y1) / 2; r = (sx * (mx - nx), my - ny, D + 20) if (nx * (26 - mx) + ny * (-110 - my)) > 0 else (sx * (mx + nx), my + ny, D + 20)
            s.face(w([(x0, y0, 18.8), (x1, y1, 18.8), (x1, y1, zw), (x0, y0, zw)]), "aleron", r)
            s.face(w([(*P[n], zw), (*P[n + 1], zw), (*O[n + 1], zw), (*O[n], zw)]), T, (sx * 26, -110, D))
        s.face(w([(XV, YP, ZS), (X(ZS), YP, ZS), f]), T, (0, -120, D))                              # repisa bajo el chaflan

def basamento(s):
    """Basamento de la torre: las caras diagonales de la torre siguen hacia proa hasta un frente estrecho, con un bloque
    bajo delante. Entre esas caras, el puente y el aleron queda el recodo por el que se sale al balcon."""
    q = lambda sx, L: [(sx * x, y, D + z) for x, y, z in L]; i = (0, -95, D + 30); T = "super_top"; ZB = 18.8; w = 3.5; yh = -116.5
    F = lambda z: (*ef(z), z); G = lambda z: (w, diag(z, w), z)
    xh = lambda z: ef(z)[0] - (ef(z)[1] - yh) * (X(z) - ef(z)[0]) / (es(z) - ef(z)[1])      # donde la cara diagonal corta el mamparo de popa del puente
    s.face(q(-1, [G(ZT)]) + q(1, [G(ZT), G(36)]) + q(-1, [G(36)]), "tower", i)
    s.face(q(-1, [G(36)]) + q(1, [G(36), F(36)]) + q(-1, [F(36)]), T, i)
    for sx in (-1, 1):
        k = "diag_s" if sx > 0 else "diag_p"                 # mismo trozo de atlas que la cara de la torre: sin corte de tono
        s.face(q(sx, [F(27), F(36), G(36), (w, diag(27, w), 27)]), "tower", i, chart=k)
        s.face(q(sx, [(X(ZB), es(ZB), ZB), F(ZB), F(27), (X(27), es(27), 27), (X(ZQ), es(ZQ), ZQ)]), "recodo", i, chart=k)
        s.face(q(sx, [F(ZB), (xh(ZB), yh, ZB), (xh(27), yh, 27), F(27)]), "tower", i, chart=k)
        s.face(q(sx, [(xh(ZB), yh, ZB), (xc(ZB), yh, ZB), (xc(ZT), yh, ZT), (xh(ZT), yh, ZT)]), "super", (0, -122, D + 23))
        s.face(q(sx, [(xh(ZB), yh, ZB), (X(ZB) + .1, yh, ZB), (X(ZB) + .1, es(ZB), ZB)]), T, (0, -115, D))
    pl = [(-3.7, diag(33, 3.7) - .1), (-1.7, -125.8), (5.1, -124.3), (6.6, diag(33, 6.6) - .1)]; b = lambda n: (pl[n][0], pl[n][1] - .7, D + ZT); a = lambda n: (*pl[n], D + 33); j = (1, -117, D + 30)
    for n in range(3): s.face([b(n), b(n + 1), a(n + 1), a(n)], "super", j)
    s.face([a(n) for n in range(4)], T, j)
    s.obox((.4, -126.6, D + 29.8), (.8, .8, .35), "super")

# --- torre y aguja, medidas en la foto de costado y comprobadas en las de proa, amura de babor y popa
Pd = lambda sx, pr: (lambda z, u: _mez(sx, (ef if pr else eb)(z), (X(z), (es if pr else ea)(z)), u, z))   # cara diagonal: u = 0 junto al frente (o popa), 1 en el costado
Pl = lambda sx: (lambda z, u: (sx * X(z), es(z) + (ea(z) - es(z)) * u, D + z))                             # costado
Pf = lambda e: (lambda z, u: (e(z)[0] * (2 * u - 1), e(z)[1], D + z))                                       # frente y popa
def _mez(sx, a, b, u, z): return (sx * (a[0] + (b[0] - a[0]) * u), a[1] + (b[1] - a[1]) * u, D + z)

def panel(s, P, u0, u1, z0, z1, g, xs, zs, fuera):
    """Bastidor en relieve sobre una cara P(z, u): caja de grueso 'g' con barrotes en xs y zs (fracciones de su ancho y alto)."""
    q = [P(z0, u0), P(z0, u1), P(z1, u1), P(z1, u0)]; n = sg.norm(sg.cross(sg.sub(q[1], q[0]), sg.sub(q[3], q[0]))); c = [sum(p[k] for p in q) / 4 for k in range(3)]
    if sg.dot(n, sg.sub(c, fuera)) < 0: n = sg.mul(n, -1)
    o = [sg.add(p, sg.mul(n, g)) for p in q]; s.face(o, "panel", c); s.faces[-1]["rej"] = (xs, zs)
    for k in range(4): s.face([q[k], q[(k + 1) % 4], o[(k + 1) % 4], o[k]], "canto", sg.add(c, sg.mul(n, g / 2)))
    return n

RADAR = ((0, .145, .40, .61, .855, 1), (.03, .20, .38, .67, .845, .97))          # barrotes del bastidor grande, contados en la foto
REJA = (tuple(k / 9 for k in range(10)), (0, .30, .70, 1)); CORTA = (tuple(k / 6 for k in range(7)), (0, .16, .80, 1)); VOLADA = (tuple(k / 4 for k in range(5)), tuple(k / 5 for k in range(6)))
ZC, ZP = 56.4, 52.6                                         # canto y pie de la cuña que lleva los radares

def torre(s):
    """Torre de ocho caras, simetrica de proa a popa. En las diagonales, una cuña con el radar arriba y una rejilla debajo;
    rejillas dobles en las otras cuatro, y en cada costado un saliente de planta triangular con el fondo en cuña."""
    i = (0, -84, D + 45); f0, f1, b0, b1 = ef(36), ef(ZR), eb(19), eb(ZR); esp = lambda p: (-p[0], p[1], p[2]); T = "super_top"
    tp = [(*f1, D + ZR), (X(ZR), es(ZR), D + ZR), (X(ZR), ea(ZR), D + ZR), (*b1, D + ZR)]; s.face(tp + [esp(p) for p in tp[::-1]], T, i)
    s.face([(-f0[0], f0[1], D + 36), (*f0, D + 36), tp[0], esp(tp[0])], "tower", i); s.face([(-b0[0], b0[1], D + 19), (*b0, D + 19), tp[3], esp(tp[3])], "tower", i)
    for e in (ef, eb):
        for z0, z1 in ((63.2, 66.0), (58.6, 61.4)): panel(s, Pf(e), .20, .80, z0, z1, .5, *CORTA, i)
    for sx in (1, -1):
        for z0, z1 in ((63.2, 66.0), (58.6, 61.4)): panel(s, Pl(sx), .11, .82, z0, z1, .5, *CORTA, i)
        for pr in (1, 0):
            P = Pd(sx, pr); k = ("diag_" if pr else "diap_") + ("s" if sx > 0 else "p")
            s.face([P(27, 0), P(27, 1), P(ZR, 1), P(ZR, 0)], "rad", i, chart=k)
            if not pr: s.face([P(27, 0), P(27, 1), (sx * X(19), -69.5, D + 19), (sx * b0[0], b0[1], D + 19)], "tower", i, chart=k)
            a, b, c = P(ZP, 0), P(ZP, 1), P(ZR, .5); n = sg.norm(sg.cross(sg.sub(b, a), sg.sub(c, a)))
            if sg.dot(n, sg.sub(a, i)) < 0: n = sg.mul(n, -1)
            r0, r1, t0, t1 = sg.add(P(ZC, .065), sg.mul(n, 1.5)), sg.add(P(ZC, .935), sg.mul(n, 1.5)), P(ZR, 0), P(ZR, 1)
            s.face([t0, t1, r1, r0], "tower", i, chart="cu%s%d" % (k, 1)); s.face([r0, r1, b, a], "tower", i); s.face([t0, r0, a], "tower", i); s.face([t1, r1, b], "tower", i)
            alto = lambda z, u: _lin(_lin(r0, r1, u), _lin(t0, t1, u), z); bajo = lambda z, u: _lin(_lin(a, b, u), _lin(r0, r1, u), z)
            panel(s, alto, .26, .84, .055, .915, .8, *RADAR, i); panel(s, bajo, .13, .84, .06, .94, .5, *REJA, i)
            # media cara del saliente: prolonga la diagonal hacia fuera
            y = es if pr else ea; I1, I2 = (sx * X(45), y(45), D + 45), (sx * X(36.6), y(36.6), D + 36.6); O1, O2 = (sx * 26.3, -82.4, D + 45), (sx * 28.2, -82.0, D + 39.5); j = (sx * 21, -82.2, D + 41)
            s.face([I1, O1, O2, I2], "tower", j, chart=k)
            if pr: J1, J2 = (sx * X(45), ea(45), D + 45), (sx * X(36.6), ea(36.6), D + 36.6); s.face([I1, O1, J1], T, j); s.face([I2, O2, J2], "aleron_top", j)
            S = lambda z, u: _lin((sx * X(z), y(z), D + z), _lin(O2, O1, (z - 39.5) / 5.5), u); panel(s, S, .13, .47, 39.3, 43.6, .4, *VOLADA, j)
    # cuña que sale del frente, a estribor, y cajita a su lado
    R0, R1 = [(x, ef(z)[1], D + z) for x, z in ((-6.05, 43.2), (-4.1, 43.2), (-4.1, 40.4), (-6.05, 40.4))], [(x, -115.6, D + z) for x, z in ((-5.9, 44.2), (-4.3, 44.2), (-4.3, 43.5), (-5.9, 43.5))]; j = (-5.1, -109, D + 43)
    for q in range(4): s.face([R0[q], R0[(q + 1) % 4], R1[(q + 1) % 4], R1[q]], "super" if q != 2 else "aleron_top", j)
    s.face(R1, "super", j); s.obox((-.2, ef(43)[1] - .7, D + 43), (1.1, 1.0, .32), "super")

def _lin(a, b, t): return tuple(p + (q - p) * t for p, q in zip(a, b))

YA, ZA, KA = -79.2, 36.0, .28                               # eje, alto y estrechamiento de la aguja
def aguja(s):
    """Aguja de ocho caras con puerta, dos aros de sensores, brazos a las bandas y remate."""
    B = [(-3.2, -85.7), (3.2, -85.7), (8.4, -82.4), (8.4, -76.0), (3.2, -72.7), (-3.2, -72.7), (-8.4, -76.0), (-8.4, -82.4)]
    k = lambda z: 1 - (1 - KA) * (z - ZR) / ZA; at = lambda z, g=0.0: [(x * k(z) + g * _sg(x) * (.6 if abs(x) < 4 else 1), YA - .9 * (z - ZR) / ZA + (y - YA) * k(z) + g * _sg(y - YA) * (1 if abs(x) < 4 else .5), D + z) for x, y in B]
    b, t = at(ZR), at(ZR + ZA); c = (0, YA, D + ZR + 15)
    for n in range(8): s.face([b[n], b[(n + 1) % 8], t[(n + 1) % 8], t[n]], "spire", c, chart="puerta_aguja" if n == 0 else None)
    s.face(t, "dark_top", c)
    for z in (84.7, 86.5):                                  # aros: varilla alrededor y un captador en cada arista y cada cara
        lo, hi = at(z, .3), at(z + .35, .3); P = at(z + .18, .45)
        for n in range(8): m = (n + 1) % 8; s.face([lo[n], lo[m], hi[m], hi[n]], "dark", c); s.face([hi[n], hi[m], at(z + .4)[m], at(z + .4)[n]], "dark", (0, YA, D + z - 5))
        for n in range(8):
            for q in (P[n], _lin(P[n], P[(n + 1) % 8], .5)): s.obox(q, (.32, .32, .42), "dark")
    for sx in (-1, 1):                                      # brazos
        x0 = 8.4 * k(74) - .3; R0 = [(sx * x0, y, D + z) for y, z in ((-78.4, 76.1), (-76.6, 76.1), (-76.6, 74.0), (-78.4, 74.0))]; R1 = [(sx * 11.6, y, D + z) for y, z in ((-78.2, 76.0), (-76.8, 76.0), (-76.8, 74.9), (-78.2, 74.9))]; j = (sx * 9, -77.5, D + 75.3)
        for q in range(4): s.face([R0[q], R0[(q + 1) % 4], R1[(q + 1) % 4], R1[q]], "super", j)
        s.face(R1, "super", j)
    s.obox((-8.4 * k(81.4) - .5, -78.5, D + 81.6), (.9, 1.2, .8), "super", inset=-.0)                # captador de estribor
    s.obox((0, -82.9, D + ZR + ZA - .3), (.8, 1.45, .5), "canto"); s.obox((0, -76.3, D + ZR + ZA - 1.1), (.45, 1.5, .4), "dark")   # remate

def _sg(v): return (v > 0) - (v < 0)

def chimenea(s, R):
    """Chimenea: bloque de costados casi verticales con el techo en rampa hacia popa y el alojamiento de los escapes a proa."""
    b = [(-11.7, -28.2, R), (11.7, -28.2, R), (11.7, 1.4, R), (-11.7, 1.4, R)]; t = [(-10.3, -26.9, D + 37.5), (10.3, -26.9, D + 37.5), (10.5, -2.0, D + 34.2), (-10.5, -2.0, D + 34.2)]; c = (0, -13, D + 26)
    for n in range(4): s.face([b[n], b[(n + 1) % 4], t[(n + 1) % 4], t[n]], "funnel", c)
    s.face(t, "super_top", c)
    s.prism(-8.2, 8.2, -25.8, -14.5, D + 35.4, D + 41.0, "funnel", inset=.12, inset_y=.14, faces_kind={"top": "funnel_top"})
    for x in (-3.4, 3.4): s.cylinder((x, -20.2, D + 40.6), (x, -20.2, D + 42.4), 2.3, "dark", seg=10)

def edificio(s):
    """Costado, puente, basamento, torre, aguja y cubierta superior."""
    R=D+19; esp=lambda p:(-p[0],p[1],p[2])
    # --- costado de una pieza: pared, hombro curvo tras la torre y franja que sube hasta los radares
    bj=lambda y:max(0,deck(y)-D-.12); ZB=18.8                # la pared nace justo bajo la cubierta; ZB: suelo de los alerones
    lado(s,[(y,bj(y)) for y in(YP,-122,-115,-108,-101,es(ZB),-86,-78,-69)]+[(-69,ZB),(YP,ZB)]); lado(s,[(es(ZB),ZB),(-69,ZB),(-69,ZQ),(es(ZQ),ZQ)]); lado(s,[(es(ZQ),ZQ),(-69,ZQ),(-69,27),(es(27),27)])
    lado(s,[(es(27),27),(ea(27),27),(ea(ZR),ZR),(es(ZR),ZR)])
    K=[(-69,27),(-57.5,27),(-57,24.3),(-55.6,22.7),(-53,22)]
    lado(s,[(-69,bj(-69)),(-61,bj(-61)),(-53,0),(-53,22),(-69,22)])
    for a,b in zip(K,K[1:]): lado(s,[(a[0],22),(b[0],22),b,a] if b[1]>22 else [(a[0],22),b,a])
    lado(s,[(-53,0),(111,0),(ph(19),19),(-53,19)])
    cortes=[-53]+[v for m in MUESCAS for v in m]+[None]
    for a,b in zip(cortes[::2],cortes[1::2]):                # antepecho con sus aberturas
        lado(s,[(a,19),(b if b is not None else ph(19),19),(b if b is not None else ph(22),22),(a,22)]); e=b if b is not None else ph(22)
        for sx in(-1,1):
            q=lambda y,z,o:(sx*(X(z)-o),y,D+z); s.face([q(a,19,.9),q(e,19,.9),q(e,22,.9),q(a,22,.9)],'super',(sx*90,(a+e)/2,D+20)); s.face([q(a,22,0),q(e,22,0),q(e,22,.9),q(a,22,.9)],'super_top',(0,a,D))
            for y,o in((a,1),(e,-1)): s.face([q(y,19,0),q(y,19,.9),q(y,22,.9),q(y,22,0)],'super',(sx*25,y+o,D+20))
    for a,b in MUESCAS:
        for sx in(-1,1): baranda(s,[(sx*(X(20)-.5),y,R) for y in(a+.2,(a+b)/2,b-.2)],2.9)
    for sx in(-1,1):                                         # cara interior del hombro curvo
        for a,b in zip(K,K[1:]): q=lambda p,z,o:(sx*(X(z)-o),p[0],D+z); s.face([q(a,19,.9),q(b,19,.9),q(b,b[1],.9),q(a,a[1],.9)],'super',(sx*90,a[0],D+22)); s.face([q(a,a[1],0),q(b,b[1],0),q(b,b[1],.9),q(a,a[1],.9)],'super_top',(0,a[0],D))
    H=lambda y0,y1,z,x=None: s.face([(-X(z),y0,D+z),(X(z),y0,D+z),(X(z),y1,D+z),(-X(z),y1,D+z)],'super_top',(0,(y0+y1)/2,D))
    H(-69,ph(19),19); H(ea(27)-1,-69,27)
    s.face([(-X(19),-69,R),(X(19),-69,R),(X(27),-69,D+27),(-X(27),-69,D+27)],'super',(0,-80,D+24))
    s.face([(-X(0),YH,D),(X(0),YH,D),(X(22),ph(22),D+22),(-X(22),ph(22),D+22)],'popa_hangar',(0,0,D+10)); s.face([(-X(19),ph(22)-1,R),(X(19),ph(22)-1,R),(X(22),ph(22)-1,D+22),(-X(22),ph(22)-1,D+22)],'super',(0,200,D+20)); s.face([(-X(22),ph(22)-1,D+22),(X(22),ph(22)-1,D+22),(X(22),ph(22),D+22),(-X(22),ph(22),D+22)],'super_top',(0,100,D))
    puente(s); basamento(s)
    torre(s); aguja(s)
    # --- cubierta superior, un poco mas baja que el antepecho
    for y,yaw in((-46.5,82),(-37.5,-98)): launcher(s,(0,y,R+4),yaw,12)
    chimenea(s,R)
    s.prism(-9,9,-9,9,R,D+27.6,'super',inset=.15,inset_y=.08)
    s.prism(-16,16,30,99,R,D+27.3,'super',inset=.12,inset_y=.05); s.prism(-8,8,70,84,D+27.3,D+30,'super',inset=.1,inset_y=.1)
    s.cylinder((0,38,D+27),(0,38,D+32),5.4,'super',seg=12); s.cylinder((0,38,D+32),(0,38,D+35.5),1.6,'super',seg=8); dish(s,(0,39.8,D+38.6),(0,.8,.6),3.7,depth=1.4)
    s.cylinder((6.5,51,D+27),(6.5,51,D+29),1.6,'super',seg=8); s.cylinder((6.5,51,D+29),(6.5,51,D+30.8),2.6,'radome',seg=12); s.dome((6.5,51,D+30.8),2.6,'radome',seg=12)
    for sx in(-1,1):
        for y in(50,58,66): s.cylinder((sx*20.8,y-2.5,R+2),(sx*20.8,y+2.5,R+2),2,'raft',seg=6)

def popa(s):
    """Cabina de control de vuelo, repisas con los Sentinel, barandillas y bandera."""
    # cabina de control de vuelo, en cuña, entre las dos puertas
    T=[(-3.1,0),(-3.1,2.4),(-1.4,3.6),(1.4,3.6),(3.1,2.4),(3.1,0)]; B=[(-1.5,0),(-1.5,.5),(-.8,.9),(.8,.9),(1.5,.5),(1.5,0)]; i=(0,YH-8,D+11)
    q=lambda L,z:[(x,ph(z)+o-.05,D+z) for x,o in L]; a,b,e=q(B,4),q(T,9.5),q(T,16.5)
    for u,v,k in((a,b,'super'),(b,e,'cabina')):
        for n in range(5): s.face([u[n],u[n+1],v[n+1],v[n]],k,i)
    s.face(e,'super_top',i); s.prism(-2.2,2.2,ph(20)-1,ph(20)+3.2,D+19,D+22.6,'super')
    for sx in(-1,1):                                        # repisa en cuña de cada esquina, con su Sentinel de 30 mm
        x0=X(20)-1; A=[(sx*x0,96,D+20),(sx*(x0+6.2),96.5,D+20),(sx*(x0+6.2),107,D+20),(sx*x0,107.4,D+20)]; M=[(x,y,D+18) for x,y,z in A]; b=[(sx*(x0+1.2),98.5,D+15),(sx*(x0+1.2),105.5,D+15)]; k=(sx*(x0+2),102,D+18.5)
        s.face(A,'super_top',k)
        for n in range(3): s.face([A[n],A[n+1],M[n+1],M[n]],'super',k)
        s.face([M[1],M[2],b[1],b[0]],'super',k); s.face([M[0],M[1],b[0]],'super',k); s.face([M[2],M[3],b[1]],'super',k)
        sentinel(s,sx*(x0+3.3),102,D+20)
    # barandillas de la cubierta de vuelo y bandera con el asta inclinada
    for sx in(-1,1): baranda(s,[(sx*(semimanga(-1,y)-.5),y,D) for y in range(114,184,8)])
    w=semimanga(-1,183)-.5; baranda(s,[(-w+k*w/3,183.2,D) for k in range(7)])
    t=math.radians(14); n0=len(s.faces); ensign(s,181.0,D)
    for f in s.faces[n0:]:
        if f['kind']=='flag':                               # el paño no gira: canto de proa a lo largo del asta, bandas horizontales
            f['pts']=[(x,y+(D+(z-D)*math.cos(t)-D)*math.tan(t),D+(z-D)*math.cos(t)) for x,y,z in f['pts']]
        else: f['pts']=[(x,181+(y-181)*math.cos(t)+(z-D)*math.sin(t),D+(z-D)*math.cos(t)-(y-181)*math.sin(t)) for x,y,z in f['pts']]

def build():
    s = sg.Ship()
    # --- casco propio, bulbo, bolardos, cabrestantes y ancla
    casco_f111(s)
    bulb(s, y1=-205.0, z=-10.0, r=5.0, tip=-224.5)
    for y, w in ((-243, 6), (-226, 11)):
        for x in (-w, w):
            s.cylinder((x, y, cub(y)), (x, y, cub(y) + 1.6), 0.9, "dark", seg=6)
    for x in (-3.6, 3.6):
        s.cylinder((x, -237, cub(-237)), (x, -237, cub(-237) + 2.2), 1.8, "super", seg=8)
    for x in (-20, 20):
        for y in (130, 172):
            s.cylinder((x, y, 17), (x, y, 18.4), 0.9, "dark", seg=6)
    ancla(s); repisa(s)
    cubierta_proa(s); borda_f111(s)
    # --- cañon OTO 127/64 LW (atado al casco, hueso 0) y VLS Mk41 de 16 celdas
    yg = -219.0; zg = cub(yg)
    oto127(s, yg, zg)
    zv = cub(-185)
    s.prism(-8, 8, -193, -177, zv - 1, zv + 1.4, "vls", inset=0.0, faces_kind={"top": "vls_top"})
    edificio(s)
    popa(s)
    for f in s.faces:                                        # mas resolucion para las ventanas y las puertas del puente
        if f["kind"] == "bridge_front": f["esc"] = 2.2
        elif f["chart"] == "frente": f["esc"] = 1.5
        elif f["kind"] == "panel" or f["chart"] == "puerta_aguja": f["esc"] = 1.6
        ys = [p[1] for p in f["pts"]]; xs = [p[0] for p in f["pts"]]     # cubiertas largas tumbadas en el atlas: cabe todo a mas resolucion
        if f["chart"] == "deck" or (f["n"][2] > .8 and not f["chart"] and max(ys) - min(ys) > max(12, max(xs) - min(xs))): f["axes"] = ((0, -1, 0), (1, 0, 0))
    return s

def make_extra(numeral, deck_number, vls_grid=(4, 4), hangar_doors=1, no_ports=None, liso=False, franja=2.2):
  # liso: sin portillos ni ancla pintada en el costado; franja: alto de la banda negra de flotacion
  def extra(img, d, charts, density, to_px):
      font = lambda h: ImageFont.truetype(sg.FONT, max(6, int(h)))
      rnd = random.Random(111)
      DARK, WIN, WHITE = (34, 38, 42, 255), (26, 32, 38, 255), (226, 226, 222, 255)
      for c in charts:
          for f in c["faces"]:
              k = f["kind"]; poly = [to_px(c, p) for p in f["pts"]]
              xs = [p[0] for p in poly]; ys = [p[1] for p in poly]
              x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys); w, h = x1 - x0, y1 - y0
              vert = abs(f["n"][2]) < 0.6
              if k == "bridge_front" and not liso:          # ventanas del puente
                  n = max(3, int(w / (3.2 * density)))
                  for i in range(n):
                      a = x0 + w * (0.06 + 0.88 * i / n); b = a + w * 0.88 / n * 0.8
                      d.polygon([(a, y0 + h * 0.18), (b, y0 + h * 0.18), (b, y0 + h * 0.5), (a, y0 + h * 0.5)], fill=WIN)
              elif k == "mast" and vert:                    # caras del radar SPY-7: panel octogonal con rejilla
                  cx, cy = (x0 + x1) / 2, y0 + h * 0.45; r = min(w, h) * 0.3
                  oct_ = [(cx + r * math.cos(math.pi / 8 + i * math.pi / 4), cy + r * math.sin(math.pi / 8 + i * math.pi / 4)) for i in range(8)]
                  d.polygon(oct_, fill=(78, 82, 86, 255), outline=(52, 54, 58, 255))
                  for i in range(1, 5):
                      d.line((cx - r * 0.8, cy - r + i * r * 0.4, cx + r * 0.8, cy - r + i * r * 0.4), fill=(66, 70, 74, 255))
              elif k == "spy7":                             # panel octogonal del radar SPY-7 (cuatro caras)
                  face_octagon(d, c, f, to_px, size=0.80, v=0.56, fill=(78, 82, 86, 255), outline=(50, 52, 56, 255), grid=4, grid_col=(68, 72, 76, 255))
              elif k == "flush_mid" and vert:                # aberturas laterales de las embarcaciones (cerradas)
                  P = f["pts"]
                  ya_, yb_ = min(p[1] for p in P), max(p[1] for p in P); za_, zb_ = min(p[2] for p in P), max(p[2] for p in P)
                  X_ = sum(p[0] for p in P) / len(P)
                  for yc_ in (-4.0, 22.0):
                      pa, pb = to_px(c, (X_, yc_ - 10, zb_ - 1.2)), to_px(c, (X_, yc_ + 10, za_ + 1.2))
                      box = (min(pa[0], pb[0]), min(pa[1], pb[1]), max(pa[0], pb[0]), max(pa[1], pb[1]))
                      d.rectangle(box, fill=(110, 113, 112, 255), outline=(52, 54, 56, 255), width=max(1, int(density * 0.5)))
                      mx = (box[0] + box[2]) / 2; d.line((mx, box[1], mx, box[3]), fill=(70, 72, 74, 255), width=max(1, int(density * 0.35)))
              elif k == "vls_top":                           # celdas del VLS (vls_grid = columnas x filas)
                  nx_, ny_ = vls_grid
                  if (w > h) != (nx_ > ny_): nx_, ny_ = ny_, nx_
                  for i in range(nx_):
                      for j in range(ny_):
                          cx = x0 + (i + 0.5) * w / nx_; cy = y0 + (j + 0.5) * h / ny_; rr = min(w / nx_, h / ny_) * 0.36
                          d.rectangle((cx - rr, cy - rr, cx + rr, cy + rr), fill=(92, 95, 98, 255), outline=(48, 50, 52, 255))
              elif k == "hangar_door":                       # puerta(s) de persiana: una por hangar
                  spans = [(0.14, 0.86)] if hangar_doors == 1 else [(0.07, 0.47), (0.53, 0.93)]
                  for ua, ub in spans:
                      a, b = x0 + w * ua, x0 + w * ub
                      d.rectangle((a, y0 + h * 0.12, b, y1 - 1), fill=(118, 121, 121, 255), outline=(70, 72, 74, 255))
                      for i in range(1, 9):
                          yy = y0 + h * 0.12 + (h * 0.88) * i / 9; d.line((a, yy, b, yy), fill=(98, 101, 101, 255))
              elif k == "dark_top" or k == "funnel_top":
                  d.polygon(poly, fill=(32, 32, 34, 255))
              elif k in (("super", "hangar") if liso else ("super", "hangar", "funnel")) and vert and w > 14 * density / 2 and h > 6 * density / 2:
                  # puertas estancas y portillos repartidos por los mamparos
                  nd = int(w / (24 * density))
                  for i in range(nd):
                      if rnd.random() < 0.55:
                          cx = x0 + w * (i + 0.5) / max(1, nd); dw, dh = 2.4 * density, min(h * 0.8, 5.5 * density)
                          d.rounded_rectangle((cx - dw / 2, y1 - dh - 1, cx + dw / 2, y1 - 1), radius=max(1, int(density * 0.6)), fill=(116, 119, 118, 255), outline=(60, 62, 64, 255))
                  if h > 9 * density and not liso:
                      for i in range(int(w / (6 * density))):
                          if rnd.random() < 0.35:
                              cx = x0 + (i + 0.5) * 6 * density; cy = y0 + h * 0.3; r = 0.6 * density
                              d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=WIN)
              elif k == "bulb":
                  d.polygon(poly, fill=(148, 46, 40, 255))
              elif k == "spy":                               # panel octogonal del SPY-1D
                  cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; r = min(w, h) * 0.45
                  oct_ = [(cx + r * math.cos(math.pi / 8 + i * math.pi / 4), cy + r * math.sin(math.pi / 8 + i * math.pi / 4)) for i in range(8)]
                  d.polygon(oct_, fill=(84, 88, 92, 255), outline=(52, 54, 58, 255))
              elif k == "raft":
                  d.line((x0, (y0 + y1) / 2, x1, (y0 + y1) / 2), fill=(170, 170, 165, 255))
      # --- casco: flotacion, numeral, ancla, marcas de calado, portillos
      for key, side in (("hull_s", 1), ("hull_p", -1)):
          c = sg.chart(charts, key)
          for f in c["faces"]:                              # obra viva roja (antiincrustante)
              if max(p[2] for p in f["pts"]) <= 0.01:
                  d.polygon([to_px(c, p) for p in f["pts"]], fill=(148, 46, 40, 255))
          xa = c["px"]; xb = c["px"] + c["w"]
          d.rectangle((xa, to_px(c, (0, 0, franja))[1], xb, to_px(c, (0, 0, 0))[1]), fill=(30, 30, 32, 255))   # franja negra de flotacion
          X = side * HB
          cx, cy = to_px(c, (X, Y_BOW + 0.17 * (Y_STERN - Y_BOW), 14.5))
          d.text((cx, cy), numeral, fill=(28, 28, 30, 255), font=font(10.5 * density), anchor="mm")
          # ancla en su escoben, delante del numeral
          ax, ay = to_px(c, (X, Y_BOW + 0.07 * (Y_STERN - Y_BOW), 19))
          r = 2.2 * density
          if not liso:
              d.ellipse((ax - r, ay - r * 0.8, ax + r, ay + r * 0.8), fill=(46, 48, 50, 255))
              d.line((ax, ay + r * 0.6, ax, ay + r * 2.2), fill=(46, 48, 50, 255), width=max(1, int(density * 0.7)))
          # marcas de calado (proa y popa)
          for yk in () if liso else (Y_BOW + 0.045 * (Y_STERN - Y_BOW), Y_STERN - 6):
              for zk in range(2, 12, 3):
                  px, py = to_px(c, (X, yk, zk))
                  d.line((px - density, py, px + density, py), fill=WHITE, width=max(1, int(density * 0.5)))
          # junta de la cubierta y fila de portillos a media altura
          for yk in range(int(Y_BOW + 150), int(Y_STERN - 110), 12):
              if not liso and rnd.random() < 0.4 and not (no_ports and no_ports[0] <= yk <= no_ports[1]):
                  px, py = to_px(c, (X, yk, 11.0)); r = 0.55 * density
                  d.ellipse((px - r, py - r, px + r, py + r), fill=(40, 44, 48, 255))
      # --- cubierta: pasillos, cubierta de vuelo con circulo, linea, trincas y nombre
      t = sg.chart(charts, "deck")
      cx, cy = to_px(t, (0, 147, 17)); r = 18 * density
      d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=WHITE, width=max(2, int(density * 1.1)))
      d.line((*to_px(t, (0, 124, 17)), *to_px(t, (0, 168, 17))), fill=WHITE, width=max(2, int(density)))
      d.line((*to_px(t, (-12, 168, 17)), *to_px(t, (12, 168, 17))), fill=WHITE, width=max(2, int(density)))
      for gx in range(-18, 19, 6):
          for gy in range(130, 176, 6):
              px, py = to_px(t, (gx, gy, 17)); d.point((px, py), fill=(60, 62, 64, 255))
      for sx in (-1, 1):                                  # franjas de seguridad en los bordes
          d.line((*to_px(t, (sx * 23.2, 125, 17)), *to_px(t, (sx * 23.2, 182, 17))), fill=(200, 200, 196, 255), width=max(1, int(density * 0.6)))
      d.text(to_px(t, (0, 174.5, 17)), deck_number, fill=WHITE, font=font(9 * density), anchor="mm")
      c = sg.chart(charts, "transom")                     # espejo: obra viva roja y franja negra de flotacion
      for f in c["faces"]:
          if max(p[2] for p in f["pts"]) <= 0.01:
              d.polygon([to_px(c, p) for p in f["pts"]], fill=(148, 46, 40, 255))
      d.rectangle((c["px"], to_px(c, (0, Y_STERN, franja))[1], c["px"] + c["w"], to_px(c, (0, Y_STERN, 0))[1]), fill=(30, 30, 32, 255))
                                                          # numero en el espejo de popa
      tx, ty = to_px(c, (0, Y_STERN, 9.0))
      d.text((tx, ty), numeral, fill=(28, 28, 30, 255), font=font(7.5 * density), anchor="mm")
      for key in ("flag_s", "flag_p"):                    # rojo - amarillo (doble) - rojo
          c = next((c for c in charts if c["key"] == key), None)
          if c is None: continue
          x0, y0, w, h = c["px"], c["py"], c["w"], c["h"]
          d.rectangle((x0 - 1, y0 - 1, x0 + w + 1, y0 + h + 1), fill=(198, 11, 30, 255))
          d.rectangle((x0 - 1, y0 + h * 0.25, x0 + w + 1, y0 + h * 0.75), fill=(255, 196, 0, 255))
  return extra

# ----------------------------------------------------------------------------- pintura
EDIFICIO = {"wall", "super", "tower", "rad", "spire", "funnel", "popa_hangar", "cabina", "bridge_front", "bridge_side", "frente", "recodo", "aleron"}   # mismo gris y mismo acabado
L, OS = (72, 76, 77, 255), (34, 38, 41, 255)                # contornos y huecos

_base_extra = make_extra(" ", " ", liso=True, franja=4.1)   # los numerales se pintan aqui, no alli

def pie(img, c, caras, density):
    """paint() oscurece el pie de cada pieza por separado, y eso parte en dos la plancha que va de la cubierta a lo alto
    de la torre. Aqui esa sombra se cambia por una mas suave segun la altura, la misma en costado, basamento y torre."""
    import numpy as np
    dot = sg.dot; Q = [[(c["px"] + (dot(p, c["R"]) - c["x0"]) * density, c["py"] + (c["y1"] - dot(p, c["U"])) * density) for p in f["pts"]] for f in caras]
    q = [p for a in Q for p in a]
    x0, y0 = int(min(p[0] for p in q)) - 1, int(min(p[1] for p in q)) - 1; x1, y1 = int(max(p[0] for p in q)) + 2, int(max(p[1] for p in q)) + 2
    x0, y0, x1, y1 = max(0, x0), max(0, y0), min(img.width, x1), min(img.height, y1)
    m = Image.new("L", (x1 - x0, y1 - y0), 0); dm = ImageDraw.Draw(m)
    for P in Q: dm.polygon([(a - x0, b - y0) for a, b in P], fill=255)
    us = [dot(p, c["U"]) for g in c["faces"] for p in g["pts"]]; u0, u1 = min(us), max(us)
    u = c["y1"] - (np.arange(y0, y1) + 0.5 - c["py"]) / density
    P = sorted((dot(p, c["U"]), p[2]) for f in caras for p in f["pts"]); z = P[0][1] + (u - P[0][0]) * (P[-1][1] - P[0][1]) / (P[-1][0] - P[0][0])
    k = ((0.94 + 0.06 * np.clip((z - D) / 40, 0, 1)) / (0.80 + 0.20 * np.clip((u - u0) / (u1 - u0) * 2.5, 0, 1)))[:, None, None]
    a = np.asarray(img.crop((x0, y0, x1, y1)).convert("RGB")).astype(np.float32) * k
    img.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), (x0, y0), m)

def costado(d, c, to_px, density):
    """Compuertas, taquillas, rejillas y puerta del aleron en la plancha del costado."""
    sx = 1 if c["key"] == "wall_s" else -1; p = lambda y, z: to_px(c, (sx * X(z), y, D + z)); w = max(1, int(density * 0.35))
    for ya, yb in ((-22, 7), (58, 89)):                      # compuertas grandes: esquinas redondeadas, junta fina y dos soldaduras
        a, b = p(ya, 15.2), p(yb, .8); q = (min(a[0], b[0]), a[1], max(a[0], b[0]), b[1])
        for f in (.33, .67): x = q[0] + (q[2] - q[0]) * f; d.line([(x, q[1]), (x, q[3])], fill=(132, 136, 134, 255), width=1)
        d.rounded_rectangle(q, radius=1.4 * density, outline=(88, 91, 90, 255), width=w)
    for y in (-60, -56.4, -52.8, -49.2): d.line([p(y, 14.6), p(y + 2.6, 14.6), p(y + 2.6, 17), p(y, 17), p(y, 14.6)], fill=(82, 85, 84, 255))

MARCO, CRISTAL = (168, 172, 171, 255), (24, 29, 34, 255)

def cuadro(P, sx=0):
    """Coordenadas (u, v) de una cara de cuatro lados: u a lo largo, v de abajo arriba."""
    P = sorted(P, key=lambda p: p[2]); b, t = P[:2], P[-2:]
    if math.dist(b[0][:2], t[0][:2]) > math.dist(b[0][:2], t[1][:2]): t = t[::-1]
    return lambda u, v: tuple((b[0][q] + (b[1][q] - b[0][q]) * u) * (1 - v) + (t[0][q] + (t[1][q] - t[0][q]) * u) * v for q in range(3)), math.dist(b[0], b[1])

def amarres(img, c, sx, to_px):
    """Aberturas de amarre de la proa con su guia debajo, marcas de calado y simbolo del bulbo. La de mas a proa solo esta a
    estribor y el hueco bajo solo a babor, como en las fotos."""
    def dib(d, px):
        P = lambda y, z: px((0, y, z)); caja = lambda y, z, a, h, col: d.polygon([P(y - a, z - h), P(y + a, z - h), P(y + a, z + h), P(y - a, z + h)], fill=col)
        for y, z in ((-208, 24.3), (-220.3, 24.5), (-245.9, 25.0)) if sx < 0 else ((-208, 22.9), (-220.3, 23.0)):
            caja(y, z, 1.35, 1.1, (86, 90, 90, 255)); caja(y, z, 1.1, .85, (24, 27, 30, 255))      # a babor van mas bajas
        for y in (-207.9, -220.4): caja(y, 21.0, 2.1, .6, (30, 33, 36, 255)); caja(y - 1.7, 21.5, .4, 1.1, (30, 33, 36, 255)); caja(y + .3, 21.3, 1.3, .16, (150, 153, 151, 255))
        if sx > 0: caja(-194, 10.3, 2.0, 1.5, (86, 90, 90, 255)); caja(-194, 10.3, 1.7, 1.2, (24, 27, 30, 255))
        for y in (-219.8, -226.0):                          # columnas de calado
            for k in range(8): caja(y - .06 * k, .4 + .9 * k, .22, .24, BLANCO)
        for a in range(3): q = math.radians(60 * a + 30); d.line([P(-222.6 - .75 * math.cos(q), 2.9 - .75 * math.sin(q)), P(-222.6 + .75 * math.cos(q), 2.9 + .75 * math.sin(q))], fill=BLANCO, width=5)
    capa(img, c, to_px, dib, caja=((0, -250, 28), (0, -188, 0)))

def capa(img, c, to_px, dibuja, s=4, caja=None):
    """Dibuja sobre un trozo del atlas a 's' veces su tamaño y lo reduce, para que marcos y juntas finas salgan suaves."""
    x0, y0, w, h = int(c["px"]) - 2, int(c["py"]) - 2, int(c["w"]) + 5, int(c["h"]) + 5
    if caja: a, b = to_px(c, caja[0]), to_px(c, caja[1]); x0, y0 = int(min(a[0], b[0])), int(min(a[1], b[1])); w, h = int(max(a[0], b[0])) - x0 + 1, int(max(a[1], b[1])) - y0 + 1
    o = Image.new("RGBA", (w * s, h * s), (0, 0, 0, 0)); dibuja(ImageDraw.Draw(o), lambda p: tuple((v - q) * s for v, q in zip(to_px(c, p), (x0, y0))))
    a = o.getchannel("A").resize((w, h), Image.BOX); f = o.convert("RGBa").resize((w, h), Image.BOX).convert("RGBA").convert("RGB")
    img.paste(f, (x0, y0), a)

def vidrio(d, px, e, u0, u1, v0, v1, l, h):
    """Ventana de esquinas redondeadas con su marco claro; 'l' y 'h' = ancho y alto de la cara en unidades."""
    def forma(g, r):
        a, b, p, q = u0 + g / l, u1 - g / l, v0 + g / h, v1 - g / h; R = [(b, q, 0), (a, q, 90), (a, p, 180), (b, p, 270)]; o = []
        for x, y, ang in R:
            cx, cy = x - math.copysign(r / l, x - (a + b) / 2), y - math.copysign(r / h, y - (p + q) / 2)
            o += [px(e(cx + r / l * math.cos(math.radians(ang + k * 22.5)), cy + r / h * math.sin(math.radians(ang + k * 22.5)))) for k in range(5)]
        return o
    d.polygon(forma(0, .5), fill=MARCO); d.polygon(forma(.2, .34), fill=CRISTAL)

def ventanas(img, c, f, to_px):
    """Once ventanas en el frente y dos en cada chaflan, separadas y algo mas estrechas estas."""
    e, l = cuadro(f["pts"]); h = 4.05
    V = [((n + .5) / 11, 1.5) for n in range(11)] if l > 20 else [(.27, 1.0), (.72, 1.0)]
    capa(img, c, to_px, lambda d, px: [vidrio(d, px, e, m - a / l, m + a / l, .14, .77, l, h) for m, a in V])

def lateral(img, c, f, to_px):                              # la ventana del costado de la caseta
    sx = 1 if f["pts"][0][0] > 0 else -1; e = lambda u, v: (sx * xc(22.9 + 2.5 * v), -121.9 + 3.4 * u - .5 * v, D + 22.9 + 2.5 * v)
    capa(img, c, to_px, lambda d, px: vidrio(d, px, e, 0, 1, 0, 1, 3.4, 2.5))

def bastidor(img, c, f, to_px):
    """Bastidor de radar o de captadores: fondo gris y barrotes oscuros."""
    P = f["pts"]; e, l = cuadro(P); h = math.dist(e(.5, 0), e(.5, 1)); xs, zs = f["rej"]
    def dib(d, px):
        r = lambda u0, u1, v0, v1, col: d.polygon([px(e(u, v)) for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))], fill=col)
        r(0, 1, 0, 1, (116, 119, 118, 255)); g = .14 if len(xs) > 6 else .18
        for x in xs: r(max(0, x - g / l), min(1, x + g / l), 0, 1, (66, 69, 70, 255))
        for z in zs: r(0, 1, max(0, z - 1.35 * g / h), min(1, z + 1.35 * g / h), (44, 47, 49, 255))
    capa(img, c, to_px, dib)

def lamas(img, c, f, to_px):
    """Cuatro paneles altos en cada costado de la chimenea."""
    e, l = cuadro(f["pts"])
    if l < 20: return
    def dib(d, px):
        for k in range(4):
            a, b = .07 + .225 * k, .07 + .225 * k + .185; Q = [px(e(u, v)) for u, v in ((a, .12), (b, .12), (b, .84), (a, .84))]; d.line(Q + Q[:1], fill=(92, 95, 95, 255), width=5)
    capa(img, c, to_px, dib)

def puerta_aguja(img, c, to_px):
    """Puerta estanca al pie de la aguja, con su volante, dos cornamusas encima y la junta de la plancha."""
    y = lambda z: YA - .9 * (z - ZR) / ZA - 6.5 * (1 - (1 - KA) * (z - ZR) / ZA)
    def dib(d, px):
        p = lambda x, z: px((x, y(z), D + z)); caja = lambda x0, x1, z0, z1: [p(x0, z0), p(x1, z0), p(x1, z1), p(x0, z1)]
        o = lambda g: [p(sx * (1.45 - g - e), z) for sx, z, e in ((1, 68.4 + g, .5), (1, 68.9 + g, 0), (1, 74.2 - g, 0), (1, 74.7 - g, .5), (-1, 74.7 - g, .5), (-1, 74.2 - g, 0), (-1, 68.9 + g, 0), (-1, 68.4 + g, .5))]
        d.polygon(o(0), fill=(74, 77, 77, 255)); d.polygon(o(.22), fill=(132, 136, 134, 255)); d.polygon(caja(-.4, .4, 71.2, 72), fill=(70, 73, 74, 255))
        for x in (-1.9, 1.9): d.polygon(caja(x - .55, x + .55, 75.8, 76.5), fill=(44, 47, 49, 255))
        d.polygon(caja(-3, 3, 79.6, 79.85), fill=(104, 107, 106, 255))
    capa(img, c, to_px, dib)

def recodo(img, c, f, to_px):
    """Hueco por el que se sale del basamento al aleron, junto a la arista del costado."""
    e, l = cuadro(f["pts"]); u = (lambda a: a) if abs(e(0, 0)[0]) > abs(e(1, 0)[0]) else (lambda a: 1 - a)
    Q = [(1.0, 0), (5.0, 0), (5.0, .68), (4.4, .75), (1.6, .75), (1.0, .68)]
    capa(img, c, to_px, lambda d, px: d.polygon([px(e(u(a / l), v)) for a, v in Q], fill=(34, 37, 39, 255)))

def frente(d, c, to_px, density):
    """Puertas estancas al pie del puente (vistas en las fotos: una a estribor y dos a babor)."""
    k = density * c["k"]; z0 = cub(YP) - D
    for x in (-15.3, 19.6, 23.2):
        a, b = to_px(c, (x - 1.35, YP, D + z0 + 6)), to_px(c, (x + 1.35, YP, D + z0 + .8)); q = (min(a[0], b[0]), a[1], max(a[0], b[0]), b[1])
        d.rounded_rectangle(q, radius=.6 * k, fill=(130, 134, 132, 255), outline=(82, 85, 84, 255), width=max(1, round(.25 * k)))

def puertas(d, c, to_px, density):
    """Las dos puertas del hangar, de paneles lisos y esquinas en chaflan."""
    lw = max(1, round(density * 0.35)); h = lambda x, z: to_px(c, (x, ph(z), D + z))
    for sx in (-1, 1):
        Q = [h(sx * x, z) for x, z in ((4.6, 0), (4.6, 14.2), (5.5, 15.2), (21.2, 15.2), (22.2, 14.2), (22.6, 0))]
        d.polygon(Q, fill=(130, 134, 132, 255)); d.line(Q + [Q[0]], fill=L, width=lw + 1)
        for z in (3.8, 7.6, 11.4): d.line([h(sx * 4.7, z), h(sx * 22.4, z)], fill=(96, 100, 100, 255), width=lw)

def cristal(d, c, f, to_px):
    """Ventana de la cabina de control de vuelo."""
    P = sorted(f["pts"], key=lambda p: p[2]); b, t = P[:2], P[2:]
    if math.dist(b[0][:2], t[0][:2]) > math.dist(b[0][:2], t[1][:2]): t = t[::-1]
    g = lambda u, v: to_px(c, tuple((b[0][i] + (b[1][i] - b[0][i]) * u) * (1 - v) + (t[0][i] + (t[1][i] - t[0][i]) * u) * v for i in range(3)))
    d.polygon([g(.14, .2), g(.86, .2), g(.86, .78), g(.14, .78)], fill=(26, 32, 38, 255))

def espejo(img, d, charts, density, to_px):
    """Compuerta del sonar con el numeral encima y aberturas de amarre."""
    T = sg.chart(charts, "transom"); lw = max(1, round(density * 0.35)); e = lambda x, z: to_px(T, (x, Y_STERN, z))
    caja = lambda x0, x1, z0, z1: (min(e(x0, z0)[0], e(x1, z0)[0]), e(x0, z1)[1], max(e(x0, z0)[0], e(x1, z0)[0]), e(x0, z0)[1])
    d.rounded_rectangle(caja(-8, 5, 4, 16), radius=1.3 * density, outline=L, width=lw)
    for x, z, a, b in ((8.4, 12, .95, 1.5), (9.2, 7.2, 1.2, 1.1), (-12.2, 8.8, 1.0, 1.1), (-16, 12.6, .7, 1.0)): d.rectangle(caja(x - a, x + a, z - b, z + b), fill=OS, outline=L)
    for x in (12.4, 15.6): d.rectangle(caja(x - .9, x + .9, 3.6, 9.2), fill=(120, 124, 124, 255), outline=L); d.rectangle(caja(x - .55, x + .55, 4, 8.2), fill=OS)
    ft = ImageFont.truetype(sg.FONT, 90); bb = ft.getbbox("F 111"); t = Image.new("L", (bb[2] - bb[0], bb[3] - bb[1]), 0)
    ImageDraw.Draw(t).text((-bb[0], -bb[1]), "F 111", fill=255, font=ft)      # numeral alto y estrecho
    t = t.resize((round(14.5 * density), round(7.8 * density)), Image.LANCZOS); cx, cy = e(-1.2, 9.6)
    img.paste(Image.new("RGBA", t.size, GRIS), (round(cx - t.width / 2), round(cy - t.height / 2)), t)

GRIS = (178, 182, 182, 255)                                 # numerales
BLANCO = (196, 198, 194, 255)                               # marcas del costado

def numeral_estrecho(img, q, density):
    """«F111» de trazo fino, como el del costado de la Bonifaz: la F y tres unos con su pestaña, dibujados a mano."""
    k = 8; w, h = int((q[2] - q[0]) * k), int((q[3] - q[1]) * k); t = Image.new("L", (w, h), 0); d = ImageDraw.Draw(t); g = .14 * h; u = w / 20.1; a = 1.15 * u
    d.rectangle((0, 0, a, h), fill=255); d.rectangle((0, 0, 4.7 * u, g), fill=255); d.rectangle((0, .43 * h, 4.0 * u, .43 * h + g), fill=255)
    for x in (8.6 * u, 13.75 * u, 18.9 * u): d.rectangle((x, 0, x + a, h), fill=255); d.polygon([(x, 0), (x, .32 * h), (x - 1.2 * u, .32 * h), (x - 1.2 * u, .15 * h)], fill=255)
    t = t.resize((max(1, round(w / k)), max(1, round(h / k))), Image.LANCZOS); img.paste(Image.new("RGBA", t.size, GRIS), (round(q[0]), round(q[1])), t)

def moteado(img, density):
    """Variacion suave de tono de la pintura (sin chapas marcadas): manchas anchas y vetas verticales muy tenues."""
    import numpy as np
    r = np.random.default_rng(110); W, H = img.size; z = lambda n, m: np.asarray(Image.fromarray((r.random((n, m)) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)).astype(np.float32) / 255 - .5
    k = 1 + .050 * z(int(H / density / 9), int(W / density / 14)) + .034 * z(int(H / density / 22), int(W / density / 1.6)); a = np.asarray(img.convert("RGB")).astype(np.float32) * k[..., None]
    img.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)))

def extra(img, d, charts, density, to_px):
    moteado(img, density)
    for c in charts:
        if c["key"] in ("wall_s", "wall_p"): pie(img, c, c["faces"], density)
        F = [f for f in c["faces"] if f["kind"] in ("tower", "rad", "recodo") and abs(f["n"][2]) < 0.6]
        if F: pie(img, c, F, density)                       # todas las del trozo a la vez: una por una, las juntas saldrian claras
        F = [f for f in c["faces"] if f["kind"] in ("deck", "super_top")]
        if F: cubierta(img, c, F, to_px, density)
    _base_extra(img, d, charts, density, to_px)
    font = lambda h: ImageFont.truetype(sg.FONT, max(6, int(h * density)))
    for c in charts:
        if c["key"] in ("wall_s", "wall_p"): costado(d, c, to_px, density)
        if c["key"] == "frente": frente(d, c, to_px, density)
        if c["key"] == "puerta_aguja": puerta_aguja(img, c, to_px)
        for f in c["faces"]:
            k = f["kind"]
            if k == "panel": bastidor(img, c, f, to_px)
            elif k == "funnel" and abs(f["n"][0]) > .9: lamas(img, c, f, to_px)
            elif k == "bridge_front": ventanas(img, c, f, to_px)
            elif k == "bridge_side": lateral(img, c, f, to_px)
            elif k == "recodo": recodo(img, c, f, to_px)
            elif k == "popa_hangar": puertas(d, c, to_px, density)
            elif k == "cabina": cristal(d, c, f, to_px)
    for key, sx in (("hull_s", 1), ("hull_p", -1)):         # costado del casco: numeral, aberturas de amarre y nombre
        c = sg.chart(charts, key); p = lambda y, z: to_px(c, (sx * HB, y, z))
        (a, b), (e, g) = p(-123.1 if sx > 0 else -108.4, 13.8), p(-108.4 if sx > 0 else -123.1, 7.1); numeral_estrecho(img, (min(a, e), b, max(a, e), g), density)
        for y in (136.6, 67.6, 7.0, -98.4, -166.7): d.rectangle((*p(y, 10.1), p(y, 10.1)[0], p(y, 8.2)[1]), fill=BLANCO, width=1); u = p(y, 10.1); w = .85 * density; d.rectangle((u[0] - w, u[1] - .35 * density, u[0] + w, u[1] + .35 * density), fill=BLANCO); d.rectangle((u[0] - .35 * density, u[1], u[0] + .35 * density, u[1] + 1.8 * density), fill=BLANCO)
        for y, z, a, b in ((174, 12.6, .6, 1.3), (176.5, 8.0, 1.1, 1.2), (169.5, 8.0, 1.1, 1.2)):
            u, v = p(y - a, z + b), p(y + a, z - b); d.rectangle((min(u[0], v[0]), min(u[1], v[1]), max(u[0], v[0]), max(u[1], v[1])), fill=OS, outline=L)
        amarres(img, c, sx, to_px)
        d.text(p(178.2, 14.9), "BONIFAZ", fill=(176, 34, 30, 255), font=font(2.1), anchor="mm")
    espejo(img, d, charts, density, to_px)
    for key, sx in (("wall_s", 1), ("wall_p", -1)):         # sombra suave bajo el fondo en cuña del aleron
        c = sg.chart(charts, key); a, b = (to_px(c, (sx * X(16.4), y, D + 16.4)) for y in (YP, -88.4)); sombra(img, min(a[0], b[0]), max(a[0], b[0]), a[1], 4.5 * density)
    c = sg.chart(charts, "deck"); f = font(9); q = f.getbbox("111"); t = Image.new("L", (q[2] - q[0], q[3] - q[1]), 0)
    ImageDraw.Draw(t).text((-q[0], -q[1]), "111", fill=255, font=f); t = t.rotate(-90, expand=True); x, y = to_px(c, (0, 174.5, 17))
    img.paste(Image.new("RGBA", t.size, (226, 226, 222, 255)), (round(x - t.width / 2), round(y - t.height / 2)), t)      # numero en la cubierta de vuelo

def cubierta(img, c, caras, to_px, density):
    """Cubiertas: antideslizante de grano fino y soldaduras cada 20 unidades, sin el damero de chapas."""
    import numpy as np
    Q = [[to_px(c, p) for p in f["pts"]] for f in caras]; q = [p for a in Q for p in a]
    x0, y0, x1, y1 = max(0, int(min(p[0] for p in q)) - 1), max(0, int(min(p[1] for p in q)) - 1), min(img.width, int(max(p[0] for p in q)) + 2), min(img.height, int(max(p[1] for p in q)) + 2)
    if x1 <= x0 or y1 <= y0: return
    m = Image.new("L", (x1 - x0, y1 - y0), 0); dm = ImageDraw.Draw(m)
    for P in Q: dm.polygon([(a - x0, b - y0) for a, b in P], fill=255)
    r = np.random.default_rng(int(x0) * 7919 + int(y0)); k = 0.965 + 0.07 * r.random((y1 - y0, x1 - x0)); s = 20 * density * c["k"]
    if x1 - x0 > s * .8: k[:, (np.arange(x1 - x0) + s / 2) % s < 1] *= .93
    if y1 - y0 > s * .8: k[(np.arange(y1 - y0) + s / 2) % s < 1, :] *= .93
    a = np.asarray(img.crop((x0, y0, x1, y1)).convert("RGB")).astype(np.float32) * k[..., None]
    img.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), (x0, y0), m)

def sombra(img, x0, x1, y, alto, v=.34):
    """Oscurece una banda horizontal del atlas, mas junto a 'y' y nada al final."""
    import numpy as np
    x0, x1, y0, y1 = int(x0), int(x1), int(round(y)) - 1, int(round(y + alto)); a = np.asarray(img.crop((x0, y0, x1, y1)).convert("RGB")).astype(np.float32)
    k = 1 - v * np.linspace(1, 0, y1 - y0)[:, None, None] ** 1.3; img.paste(Image.fromarray((a * k).astype(np.uint8)), (x0, y0))

COLOURS = {"launcher": (92, 96, 90), "launcher_top": (92, 96, 90), "dish": (196, 198, 196), "rail": (140, 143, 141)}
COLOURS.update({k: sg.NAVY for k in EDIFICIO})
COLOURS.update({"hull_s": (107, 111, 111), "hull_p": (107, 111, 111), "transom": (107, 111, 111),       # casco algo mas oscuro que el edificio
                "bridge_front": (116, 119, 118), "aleron_top": (92, 95, 94), "canto": (84, 87, 87), "canto_top": (84, 87, 87), "ancla": (138, 144, 140), "vls": (112, 115, 114)})                               # caras que miran hacia abajo
PLAIN = EDIFICIO | {"hull_s", "hull_p", "transom", "aleron_top", "gun", "vls", "deck", "super_top", "canto", "ancla"}      # gris liso, igual en las dos bandas; el tono lo da moteado()

def normales(verts, tope=.82):
    """Suaviza las normales del casco (caras vecinas a menos de unos 35 grados), para que no se vean los triangulos."""
    G = {}
    for v in verts:
        if v["pos"] in CASCO: G.setdefault(v["pos"], []).append(v)
    for L in G.values():
        N = [v["normal"] for v in L]
        for v, n in zip(L, N): m = [q for q in N if sg.dot(q, n) > tope]; v["normal"] = sg.norm(tuple(sum(q[i] for q in m) for i in range(3)))
