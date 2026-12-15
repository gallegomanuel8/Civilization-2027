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
    if y < -45: return D + 19.0 * ((-45 - y) / 220) ** 1.25
    return D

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
# (altura relativa, retraso de la roda, exponente de la proa, longitud de la proa); -1 = quilla, 0 = flotacion, 1 = cubierta
NIVELES = [(-1, 85.3, 0.95, 165), (-0.55, 66.0, 0.95, 165), (0, 42.7, 0.95, 165),
           (0.33, 28.6, 0.85, 152), (0.66, 14.5, 0.68, 140), (1, 0.0, 0.50, 130)]

def semimanga(j, y):
    f, off, p, L = NIVELES[j]
    t = (y - (Y_BOW + off)) / L
    fb = 1.0 if t >= 1 else max(0.0, math.sin(max(0.0, t) * math.pi / 2)) ** p
    sec = 0.05 + 0.95 * math.sin((1 + f) * math.pi / 2) ** 0.55 if f < 0 else 1 + 0.10 * f
    e = Y_STERN - Y_BOW
    fs = 1 - 0.12 * max(0.0, (y - (Y_STERN - 0.25 * e)) / (0.25 * e))
    return HB * fb * fs * sec

def sube(p):
    """La obra viva sube y se recoge hacia la popa, de la flotacion para abajo."""
    x, y, z = p
    if z >= 0: return p
    q = max(0.0, y - 150) / 34
    return (x * (1 - 0.10 * q), y + q * z * 1.9, z)

def casco_f111(s, n=34):
    g = []
    for k in range(n + 1):
        t = (k / n) ** 1.7; fila = []
        for j, (f, off, p, L) in enumerate(NIVELES):
            y = Y_BOW + off + t * (Y_STERN - Y_BOW - off)
            fila.append(sube((semimanga(j, y), y, f * DRAFT if f < 0 else f * deck(y))))
        g.append(fila)
    for sx, clave in ((1, "hull_s"), (-1, "hull_p")):
        for i in range(n):
            for j in range(5):
                a, b, c, d = [(sx * x, y, z) for x, y, z in (g[i][j], g[i][j + 1], g[i + 1][j + 1], g[i + 1][j])]
                for tri in ((a, b, c), (a, c, d)):            # triangulos: las caras de la proa no son planas
                    s.face(list(tri), clave, (0, (a[1] + c[1]) / 2 + 3, (a[2] + b[2]) / 2), chart=clave)
    for i in range(n):                                        # cubierta
        a, b = g[i][-1], g[i + 1][-1]
        P = [a, b, (-b[0], b[1], b[2]), (-a[0], a[1], a[2])]
        s.face(P[:3] if a[0] < 1e-6 else P, "deck", (0, a[1], -100), chart="deck")
    for a, b in zip(g[-1], g[-1][1:]):                        # espejo de popa
        s.face([a, b, (-b[0], b[1], b[2]), (-a[0], a[1], a[2])], "transom", (0, Y_STERN - 10, 0), chart="transom")

def borda_f111(s, y_fin=-222.0, y_puente=-146.0, paso=7.0):
    """Amurada maciza en la punta de la proa (prolonga el casco y va bajando) y barandilla fina hasta el puente."""
    borde = lambda y: semimanga(5, y)
    alto = lambda y: 3.6 * (1 - 0.75 * (y - Y_BOW) / (y_fin - Y_BOW))
    ys = [Y_BOW + (y_fin - Y_BOW) * (k / 14) ** 1.8 for k in range(15)]
    for ya, yb in zip(ys, ys[1:]):                            # amurada maciza: prolonga el casco
        for sx in (1, -1):
            sup = lambda p, y: (p[0] + sx * 0.45, p[1] - (0.9 if y < -255 else 0), p[2] + alto(y))
            den = lambda p: (p[0] * 0.97, p[1] + 0.6, p[2])
            a, b = (sx * borde(ya), ya, deck(ya)), (sx * borde(yb), yb, deck(yb)); ta, tb = sup(a, ya), sup(b, yb)
            clave = "hull_s" if sx > 0 else "hull_p"; ym = (ya + yb) / 2
            s.face([a, b, tb, ta], clave, (0, ym + 4, a[2] + 1), chart=clave)          # cara exterior
            s.face([den(a), den(b), den(tb), den(ta)], "super", (sx * 200, ym, a[2] + 1))   # cara interior
            s.face([ta, tb, den(tb), den(ta)], "super_top", (0, ya, 0))                # remate
    y = y_fin
    while y <= y_puente:                                      # barandilla fina hasta el puente
        for sx in (1, -1):
            x = sx * (borde(y) - 0.6); s.cylinder((x, y, deck(y)), (x, y, deck(y) + 3.4), 0.16, "rail", seg=4)
            if y + paso <= y_puente:
                y2 = y + paso; x2 = sx * (borde(y2) - 0.6)
                for h in (1.8, 3.4): s.cylinder((x, y, deck(y) + h), (x2, y2, deck(y2) + h), 0.12, "rail", seg=4)
        y += paso

# ----------------------------------------------------------------------------- superestructura
A = 0.1545
X = lambda z: 27.6 - A * z                                  # plano unico del costado: semimanga a la altura z sobre D, hasta lo alto de la torre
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

def edificio(s):
    """Costado, puente, basamento, torre, aguja y cubierta superior."""
    R=D+19; esp=lambda p:(-p[0],p[1],p[2])
    # --- costado de una pieza: curva a proa, pared, hombro curvo tras la torre y franja que sube hasta los radares
    C=[(-143,7.0),(-138,8),(-134.6,10.5),(-133,14),(-132.5,20)]
    bj=lambda y:max(0,deck(y)-D-1.2)                         # la pared nace justo bajo la cubierta, para no asomar por el casco
    for a,b in zip(C,C[1:]): lado(s,[(a[0],bj(a[0])),(b[0],bj(b[0])),b,a])
    lado(s,[(y,bj(y)) for y in(-132.5,-115,-95,-69)]+[(-69,20),(-132.5,20)]); lado(s,[(-124,20),(-69,20),(-69,30),(-124,30)])
    lado(s,[(-124,30),(-80,30),(-82,39),(-124,39)]); lado(s,[(-105,39),(-82,39),(-88,71),(-103.5,71)])
    K=[(-69,30),(-67,26.8),(-63.5,24),(-58,22)]
    for a,b in zip(K,K[1:]): lado(s,[(a[0],0),(b[0],0),b,a])
    lado(s,[(-58,0),(111,0),(ph(19),19),(-58,19)])
    cortes=[-58]+[v for m in MUESCAS for v in m]+[None]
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
    H(-69,ph(19),19); H(-82,-69,30); H(-133,-120,20)
    s.face([(-X(19),-69,R),(X(19),-69,R),(X(30),-69,D+30),(-X(30),-69,D+30)],'super',(0,-80,D+24))
    s.face([(-X(0),YH,D),(X(0),YH,D),(X(22),ph(22),D+22),(-X(22),ph(22),D+22)],'popa_hangar',(0,0,D+10)); s.face([(-X(19),ph(22)-1,R),(X(19),ph(22)-1,R),(X(22),ph(22)-1,D+22),(-X(22),ph(22)-1,D+22)],'super',(0,200,D+20)); s.face([(-X(22),ph(22)-1,D+22),(X(22),ph(22)-1,D+22),(X(22),ph(22),D+22),(-X(22),ph(22),D+22)],'super_top',(0,100,D))
    # --- casa del puente: mas a proa y mas alta, con las ventanas volcadas hacia fuera
    P=[(-16.5,-150.5),(16.5,-150.5),(24,-141),(24,-126),(-24,-126),(-24,-141)]
    s.poly_prism(P,D,D+22.5,'super'); s.poly_prism(P,D+22.5,D+28.2,'super',shrink=-.06,edge_kinds={0:'bridge_front',1:'bridge_front',2:'bridge_front',4:'bridge_front',5:'bridge_front'})
    s.poly_prism([(x*1.06,-138+(y+138)*1.02) for x,y in P],D+28.2,D+29.6,'super')
    s.prism(-12,12,-143.5,-131,D+29.6,D+35.8,'super',inset=.12,inset_y=.10)
    # --- basamento de la torre, con las esquinas de proa en chaflan
    a,b,c_=(14,-132.5),(X(20),-124),(X(39),-124); i=(0,-110,D+30)
    s.face([(-14,-132.5,D+20),(14,-132.5,D+20),(13,-131.5,D+39),(-13,-131.5,D+39)],'tower',i)
    for m in(lambda p:p,esp): s.face([m((14,-132.5,D+20)),m((b[0],-124,D+20)),m((c_[0],-124,D+39)),m((13,-131.5,D+39))],'tower',i)
    s.face([(-13,-131.5,D+39),(13,-131.5,D+39),(X(39),-124,D+39),(X(39),-100,D+39),(-X(39),-100,D+39),(-X(39),-124,D+39)],'super_top',i)
    # --- torre: las caras de los radares cierran contra la franja del costado
    T=[(6,-112.5,D+71),(X(71),-103.5,D+71),(X(71),-88,D+71),(6,-84,D+71)]; i=(0,-97,D+50)
    F=[(9,-122.6,D+39),(X(39),-105,D+39)]; G=[(X(30),-80,D+30),(9,-72.5,D+30)]
    s.face([esp(F[0]),F[0],T[0],esp(T[0])],'tower',i); s.face([esp(G[1]),G[1],T[3],esp(T[3])],'tower',i)
    for m in(lambda p:p,esp): s.face([m(F[0]),m(F[1]),m(T[1]),m(T[0])],'rad',i); s.face([m(G[0]),m(G[1]),m(T[3]),m(T[2])],'rad',i)
    s.face(T+[esp(p) for p in T[::-1]],'super_top',i)
    s.obox((0,-126,D+46),(.9,6.5,.8),'super',pitch=3)
    for sx in(-1,1):
        x0=X(44)-1; Q=[(sx*x0,-101,D+48),(sx*(x0+7),-98,D+47),(sx*(x0+7),-87,D+47),(sx*x0,-84,D+48)]; M=[(x,y,D+42) for x,y,z in Q]; B=[(sx*(x0+1.5),-97,D+38),(sx*(x0+1.5),-88,D+38)]; k=(sx*(x0+3),-92.5,D+43)
        s.face(Q,'super_top',k)
        for n in range(3): s.face([Q[n],Q[n+1],M[n+1],M[n]],'super',k)
        s.face([M[1],M[2],B[1],B[0]],'super',k); s.face([M[0],M[1],B[0]],'super',k); s.face([M[2],M[3],B[1]],'super',k); s.obox((sx*8.5,-94,D+77),(2.5,.8,.8),'super')
        # aleron del puente: balcon corrido en lo alto de la pared, con antepecho y fondo en cuña
        xi=X(21); o=[(-134,xi),(-131,29.6),(-98.5,29.6),(-95.5,xi)]; k=(sx*27,-115,D+21.5); w=lambda y,x,z:(sx*x,y,D+z)
        for (y0,xa),(y1,xb) in zip(o,o[1:]):
            s.face([w(y0,xa,20),w(y1,xb,20),w(y1,xb,25),w(y0,xa,25)],'aleron',k); g=lambda x:x-.8 if x>27 else x
            s.face([w(y0,g(xa),21.2),w(y1,g(xb),21.2),w(y1,g(xb),25),w(y0,g(xa),25)],'aleron',(sx*90,-115,D+23)); s.face([w(y0,xa,25),w(y1,xb,25),w(y1,g(xb),25),w(y0,g(xa),25)],'super_top',(0,-115,D))
        s.face([w(y,x,21.2) for y,x in o],'super_top',(sx*27,-115,D)); lo=[(-131,X(17)-.3),(-98.5,X(17)-.3)]
        s.face([w(-131,29.6,20),w(-98.5,29.6,20),w(-98.5,lo[1][1],17),w(-131,lo[0][1],17)],'aleron',k); s.face([w(-134,xi,20),w(-131,29.6,20),w(-131,lo[0][1],17)],'aleron',k); s.face([w(-98.5,29.6,20),w(-95.5,xi,20),w(-98.5,lo[0][1],17)],'aleron',k)
    cono=[(x,y-1.5) for x,y in((-4,-101),(4,-101),(8.4,-96),(8.4,-89),(4,-84),(-4,-84),(-8.4,-89),(-8.4,-96))]
    hex_frustum(s,cono,-94,D+71,D+107,1.0,.32,.35,'spire','dark_top')
    for z in(D+89,D+91):
        t=(z-D-71)/36; a=[(x*(1-.68*t)*1.06,-94+(y+94)*(1-.65*t)*1.06) for x,y in cono]
        for p,q in zip(a,a[1:]+a[:1]): s.face([(*p,z),(*q,z),(*q,z+.8),(*p,z+.8)],'dark',(0,-94,z))
    s.prism(-1.6,1.6,-96,-92,D+107,D+108.5,'dark')
    # --- cubierta superior, un poco mas baja que el antepecho
    for y,yaw in((-61,82),(-54.5,-98)): launcher(s,(0,y,R+4),yaw,12)
    s.prism(-11,11,-48,-8,R,D+37.5,'funnel',inset=.22,inset_y=.14,faces_kind={'top':'funnel_top'}); s.prism(-8.6,8.6,-45.2,-37,D+36,D+40,'funnel',inset=.06,inset_y=.1,faces_kind={'top':'funnel_top'})
    for y in(-31,-20): s.cylinder((0,y,D+37),(0,y,D+39.2),2.6,'dark',seg=10)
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
    for sx in(-1,1): baranda(s,[(sx*(semimanga(5,y)-.5),y,D) for y in range(114,184,8)])
    w=semimanga(5,183)-.5; baranda(s,[(-w+k*w/3,183.2,D) for k in range(7)])
    t=math.radians(14); n0=len(s.faces); ensign(s,181.0,D)
    for f in s.faces[n0:]:
        if f['kind']=='flag':                               # el paño no gira: canto de proa a lo largo del asta, bandas horizontales
            f['pts']=[(x,y+(D+(z-D)*math.cos(t)-D)*math.tan(t),D+(z-D)*math.cos(t)) for x,y,z in f['pts']]
        else: f['pts']=[(x,181+(y-181)*math.cos(t)+(z-D)*math.sin(t),D+(z-D)*math.cos(t)-(y-181)*math.sin(t)) for x,y,z in f['pts']]

def build():
    s = sg.Ship()
    # --- casco propio, bulbo, bolardos, cabrestantes y ancla
    casco_f111(s)
    bulb(s)
    for x in (-12, 12):
        for y in (-235, -215):
            s.cylinder((x, y, deck(y)), (x, y, deck(y) + 1.6), 0.9, "dark", seg=6)
    for x in (-6, 6):
        s.cylinder((x, -220, deck(-220)), (x, -220, deck(-220) + 2.2), 2.0, "super", seg=8)
    for x in (-20, 20):
        for y in (130, 172):
            s.cylinder((x, y, 17), (x, y, 18.4), 0.9, "dark", seg=6)
    s.obox((0, -241.5, 15), (4.2, 2.6, 2.6), "super")                                      # ancla en la roda
    borda_f111(s)
    # --- cañon OTO 127/64 LW (atado al casco, hueso 0) y VLS Mk41 de 16 celdas
    yg = -203.0; zg = deck(yg)
    oto127(s, yg, zg)
    zv = deck(-173.5)
    s.prism(-11, 11, -184, -163, zv - 1, zv + 2.0, "vls", inset=0.0, faces_kind={"top": "vls_top"})
    edificio(s)
    popa(s)
    return s

def make_extra(numeral, deck_number, vls_grid=(4, 4), hangar_doors=1, no_ports=None):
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
              if k == "bridge_front":                       # ventanas del puente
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
              elif k in ("super", "hangar", "funnel") and vert and w > 14 * density / 2 and h > 6 * density / 2:
                  # puertas estancas y portillos repartidos por los mamparos
                  nd = int(w / (24 * density))
                  for i in range(nd):
                      if rnd.random() < 0.55:
                          cx = x0 + w * (i + 0.5) / max(1, nd); dw, dh = 2.4 * density, min(h * 0.8, 5.5 * density)
                          d.rounded_rectangle((cx - dw / 2, y1 - dh - 1, cx + dw / 2, y1 - 1), radius=max(1, int(density * 0.6)), fill=(116, 119, 118, 255), outline=(60, 62, 64, 255))
                  if h > 9 * density:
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
          d.rectangle((xa, to_px(c, (0, 0, 2.2))[1], xb, to_px(c, (0, 0, 0))[1]), fill=(30, 30, 32, 255))   # franja negra de flotacion
          X = side * HB
          cx, cy = to_px(c, (X, Y_BOW + 0.17 * (Y_STERN - Y_BOW), 14.5))
          d.text((cx, cy), numeral, fill=(28, 28, 30, 255), font=font(10.5 * density), anchor="mm")
          # ancla en su escoben, delante del numeral
          ax, ay = to_px(c, (X, Y_BOW + 0.07 * (Y_STERN - Y_BOW), 19))
          r = 2.2 * density; d.ellipse((ax - r, ay - r * 0.8, ax + r, ay + r * 0.8), fill=(46, 48, 50, 255))
          d.line((ax, ay + r * 0.6, ax, ay + r * 2.2), fill=(46, 48, 50, 255), width=max(1, int(density * 0.7)))
          # marcas de calado (proa y popa)
          for yk in (Y_BOW + 0.045 * (Y_STERN - Y_BOW), Y_STERN - 6):
              for zk in range(2, 12, 3):
                  px, py = to_px(c, (X, yk, zk))
                  d.line((px - density, py, px + density, py), fill=WHITE, width=max(1, int(density * 0.5)))
          # junta de la cubierta y fila de portillos a media altura
          for yk in range(int(Y_BOW + 150), int(Y_STERN - 110), 12):
              if rnd.random() < 0.4 and not (no_ports and no_ports[0] <= yk <= no_ports[1]):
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
      d.rectangle((c["px"], to_px(c, (0, Y_STERN, 2.2))[1], c["px"] + c["w"], to_px(c, (0, Y_STERN, 0))[1]), fill=(30, 30, 32, 255))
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
EDIFICIO = {"wall", "super", "tower", "rad", "spire", "funnel", "popa_hangar", "cabina", "bridge_front", "aleron"}   # mismo gris y mismo acabado
L, OS = (72, 76, 77, 255), (34, 38, 41, 255)                # contornos y huecos

_base_extra = make_extra(" ", "111", no_ports=(-145, -100))   # los numerales se pintan aqui, no alli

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
    s = lambda rel, v: 1 - v * (1 - np.clip(rel * 2.2, 0, 1))
    k = (s((z - D) / 71, 0.15) / s((u - u0) / (u1 - u0), 0.34))[:, None, None]
    a = np.asarray(img.crop((x0, y0, x1, y1)).convert("RGB")).astype(np.float32) * k
    img.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), (x0, y0), m)

def rej(d,c,to_px,b,t,R):
    """Rejillas sobre una cara: (u0, u1, altura baja, altura alta, columnas, filas)."""
    en=lambda u,v:to_px(c,tuple((b[0][q]+(b[1][q]-b[0][q])*u)*(1-v)+(t[0][q]+(t[1][q]-t[0][q])*u)*v for q in range(3)))
    for u0,u1,z0,z1,nx,ny in R:
        h=t[0][2]-b[0][2]; v0,v1=(D+z0-b[0][2])/h,(D+z1-b[0][2])/h
        d.polygon([en(u0,v0),en(u1,v0),en(u1,v1),en(u0,v1)],fill=(62,65,66,255),outline=(40,42,44,255))
        for k in range(1,nx): x=u0+(u1-u0)*k/nx; d.line([en(x,v0),en(x,v1)],fill=(88,91,92,255),width=2)
        for k in range(1,ny): v=v0+(v1-v0)*k/ny; d.line([en(u0,v),en(u1,v)],fill=(88,91,92,255),width=2)

GR = [(.14, .80, 60.3, 69.3, 5, 5), (.10, .90, 55.6, 59, 7, 3)]          # radar y su rejilla, caras en diagonal
CH = [(.25, .75, 67.4, 69.2, 5, 2), (.25, .75, 63.8, 65.6, 5, 2)]        # rejillas pequeñas, proa, popa y costados

def torre(d, c, f, to_px):
    P = sorted(f["pts"], key=lambda p: p[2])
    if len(P) != 4 or P[0][2] > D + 40 or abs(P[3][2] - D - 71) > 0.5: return
    b, t = P[:2], P[2:]
    if math.dist(b[0][:2], t[0][:2]) + math.dist(b[1][:2], t[1][:2]) > math.dist(b[0][:2], t[1][:2]) + math.dist(b[1][:2], t[0][:2]): t = t[::-1]
    if abs(b[0][0]) > abs(b[1][0]): b, t = b[::-1], t[::-1]
    rej(d, c, to_px, b, t, GR if f["kind"] == "rad" else CH)

def costado(d, c, to_px, density):
    """Compuertas, taquillas, rejillas y puerta del aleron en la plancha del costado."""
    sx = 1 if c["key"] == "wall_s" else -1; p = lambda y, z: to_px(c, (sx * X(z), y, D + z)); w = max(1, int(density * 0.35))
    for ya, yb, za, zb in ((-34, -6, 1, 18.3), (40, 78, 1, 18.3), (-58, -40, 3, 9)):
        d.line([p(ya, za), p(yb, za), p(yb, zb), p(ya, zb), p(ya, za)], fill=(58, 61, 61, 255), width=w + 1)
    for y in (-60, -56.4, -52.8, -49.2): d.line([p(y, 14.6), p(y + 2.6, 14.6), p(y + 2.6, 17), p(y, 17), p(y, 14.6)], fill=(82, 85, 84, 255))
    b = [(sx * X(39), -105, D + 39), (sx * X(39), -82, D + 39)]; t = [(sx * X(71), -103.5, D + 71), (sx * X(71), -88, D + 71)]
    rej(d, c, to_px, b, t, CH + [(.02, .14, 42.5, 46.5, 3, 4)])
    d.polygon([p(-99, 21.4), p(-95.8, 21.4), p(-95.8, 27.4), p(-99, 27.4)], fill=(34, 37, 39, 255))

def ventanas(d, c, f, to_px, density):
    q = [to_px(c, p) for p in f["pts"]]; x0, x1 = min(p[0] for p in q), max(p[0] for p in q); y0, y1 = min(p[1] for p in q), max(p[1] for p in q); w, h = x1 - x0, y1 - y0
    n = max(2, round(w / (3.9 * density))); paso = int(w * 0.92 / n); d.rectangle((x0 + 1, y0 + 1, x1 - 1, y1 - 1), fill=(112, 116, 115, 255))
    for i in range(n): a = round((x0 + x1) / 2 - paso * n / 2) + i * paso; d.rectangle((a + 1, round(y0 + h * 0.18), a + paso - 2, round(y0 + h * 0.78)), fill=(26, 32, 38, 255))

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

def extra(img, d, charts, density, to_px):
    for c in charts:
        if c["key"] in ("wall_s", "wall_p"): pie(img, c, c["faces"], density)
        for f in c["faces"]:
            if f["kind"] in ("tower", "rad") and abs(f["n"][2]) < 0.6: pie(img, c, [f], density)
    _base_extra(img, d, charts, density, to_px)
    font = lambda h: ImageFont.truetype(sg.FONT, max(6, int(h * density)))
    for c in charts:
        if c["key"] in ("wall_s", "wall_p"): costado(d, c, to_px, density)
        for f in c["faces"]:
            k = f["kind"]
            if k in ("rad", "tower"): torre(d, c, f, to_px)
            elif k == "bridge_front": ventanas(d, c, f, to_px, density)
            elif k == "popa_hangar": puertas(d, c, to_px, density)
            elif k == "cabina": cristal(d, c, f, to_px)
    for key, sx in (("hull_s", 1), ("hull_p", -1)):         # costado del casco: numeral, aberturas de amarre y nombre
        c = sg.chart(charts, key); p = lambda y, z: to_px(c, (sx * HB, y, z))
        d.text(p(-123, 9.6), "F 111", fill=GRIS, font=font(8.5), anchor="mm")
        for y, z, a, b in ((174, 12.6, .6, 1.3), (176.5, 8.0, 1.1, 1.2), (169.5, 8.0, 1.1, 1.2)):
            u, v = p(y - a, z + b), p(y + a, z - b); d.rectangle((min(u[0], v[0]), min(u[1], v[1]), max(u[0], v[0]), max(u[1], v[1])), fill=OS, outline=L)
        d.text(p(178.2, 14.9), "BONIFAZ", fill=(176, 34, 30, 255), font=font(2.1), anchor="mm")
    espejo(img, d, charts, density, to_px)

COLOURS = {"launcher": (92, 96, 90), "launcher_top": (92, 96, 90), "dish": (196, 198, 196), "rail": (140, 143, 141)}
COLOURS.update({k: sg.NAVY for k in EDIFICIO})
PLAIN = set()                                               # nada liso: chapas y chorretones en todo el edificio
