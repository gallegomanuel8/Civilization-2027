"""F-110 clase Bonifaz (F-111), para tools/shipgen.py.

Unidades del modelo plantilla (Type 45): eslora 450 (~3,1 por metro, 145 m), proa en -Y, flotacion z = 0.
Perfil de la F-110: cañón de 127 mm a proa, VLS Mk41 delante del puente, puente con el mastil integrado
(radar SPY-7 de cuatro caras) encima, lanzadores NSM en el centro, chimenea, botes en bandas laterales,
hangar con sistema de armas en el techo y cubierta de vuelo a popa.
"""
import math, random
from PIL import ImageFont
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

def build():
    s = sg.Ship()
    platform(s)
    # --- cañon OTO 127/64 LW, adelantado. Va atado al casco (hueso 0): los huesos del cañon de la plantilla
    #     estan mas a popa y al animarse lo harian girar alrededor de otro punto
    yg = -155.0; zg = deck(yg)
    oto127(s, yg, zg)                                                                           # OTO 127/64 LW
    # --- VLS Mk41 (16 celdas) con su brazola, separado del puente
    s.prism(-11, 11, -134, -113, deck(-123) - 1, deck(-123) + 2.0, "vls", inset=0.0, faces_kind={"top": "vls_top"})
    # --- bloque del puente: dos cubiertas, alerones y ventanas
    s.prism(-W, W, -82, -22, D, D + 12, "super", inset=0.06, inset_y=0.02, faces_kind={"left": "flush", "right": "flush"})
    s.prism(-22, 22, -80, -26, D + 12, D + 22, "super", inset=0.10, inset_y=0.04, faces_kind={"front": "bridge_front"})
    # --- mastil integrado (como en la F-111): la aguja arranca de abajo y su cara de popa sube de un tiron hasta el
    #     remate; por delante, un bloque mas bajo y ancho con las caras del SPY-7 forma el escalon
    # aguja de planta octogonal (3 caras a proa, 3 a popa y un costado estrecho a cada banda) que sube de un tiron
    spire = [(-6, -60), (6, -60), (11, -49), (11, -43), (6, -32), (-6, -32), (-11, -43), (-11, -49)]
    hex_frustum(s, spire, -46, D + 22, D + 100, 1.0, 0.16, 0.14, "spire", "dark_top")
    # bloque del radar SPY-7, sin inclinacion; la base llega al borde del puente sobre el que se
    # apoya y la tapa conserva su tamaño. Rejillas en las dos caras delanteras y las dos traseras en diagonal
    #     planta octogonal: 3 caras a proa, 3 a popa y un costado estrecho a cada banda; la tapa, algo mas estrecha
    mast = [(-8, -75), (8, -75), (15.5, -61), (15.5, -55), (8, -41), (-8, -41), (-15.5, -55), (-15.5, -61)]
    hex_frustum(s, mast, -58, D + 22, D + 57, (22 * 0.95 - 0.3) / 15.5, 0.58, 0.72,
                ["tower", "spy7", "tower", "spy7", "tower", "spy7", "tower", "spy7"], "super_top")
    for sx in (-1, 1):                                    # pequeño voladizo en cada costado, al pie de la torre
        s.prism(min(sx * 20.0, sx * 26.5), max(sx * 20.0, sx * 26.5), -62.5, -53.5, D + 19.5, D + 22.5, "super", inset=0.0)
    s.prism(-2.2, 2.2, -48.5, -43.5, D + 100, D + 102, "dark", inset=0.0, inset_y=0.0)            # remate
    # franja oscura de la aguja: anillo a ras
    zs0, zs1 = D + 76, D + 77.5
    ring = lambda z: [(x * (1 - 0.84 * (z - D - 22) / 78) * 1.04, -46 + (y + 46) * (1 - 0.86 * (z - D - 22) / 78) * 1.04) for x, y in spire]
    a0, a1 = ring(zs0), ring(zs1)
    for i in range(len(spire)):
        j = (i + 1) % len(spire)
        s.face([(*a0[i], zs0), (*a0[j], zs0), (*a1[j], zs1), (*a1[i], zs1)], "dark", (0, -46, (zs0 + zs1) / 2))
    # --- superestructura central (dos niveles), continua a paño
    s.prism(-W, W, -22, 92, D, D + 10, "super", inset=0.04, inset_y=0.0, faces_kind={"left": "flush_mid", "right": "flush_mid"})
    s.prism(-22, 22, -20, 88, D + 10, D + 18, "super", inset=0.08, inset_y=0.02)
    for sx in (-1, 1):
        for k in range(3):                                                                       # balsas salvavidas
            y = 54 + k * 8
            s.cylinder((sx * 24.6, y - 2.5, D + 13), (sx * 24.6, y + 2.5, D + 13), 2.0, "raft", seg=6)
    # --- lanzadores NSM: dos bloques de cuatro tubos cruzados, inclinados
    for sx, yaw in ((-1, 25), (1, -25)):
        launcher(s, (sx * 9, 2, D + 22), yaw, 12)
    # --- chimenea con escapes
    s.prism(-11, 11, 18, 50, D + 18, D + 38, "funnel", inset=0.25, inset_y=0.15, faces_kind={"top": "funnel_top"})
    for y in (28, 40):
        s.cylinder((0, y, D + 37), (0, y, D + 42), 2.4, "dark", seg=8)
    # --- mastil de popa con radar y cupula
    s.prism(-7, 7, 60, 74, D + 18, D + 34, "tower", inset=0.4, inset_y=0.4, faces_kind={"top": "mast_top"})
    s.obox((0, 67, D + 37), (6, 1.2, 2.5), "dark")
    s.dome((0, 67, D + 40), 2.8, "radome", seg=8)
    # --- hangar con sistema de armas en el techo
    s.prism(-W, W, 92, 124, 17.0, D + 18, "hangar", inset=0.06, inset_y=0.0, faces_kind={"back": "hangar_door", "left": "flush", "right": "flush"})
    for sx in (-1, 1):                                    # dos montajes Sentinel de 30 mm
        sentinel(s, sx * 12, 108, D + 18)
    # bandera de España al final de la popa, en su asta
    ensign(s, Y_STERN - 3.0, D)
    # amurada de proa fina, desde la roda hasta la altura del cañon
    bulwark(s, y0=-262.0, y1=yg, h=2.6, th=0.45)
    return s

def make_extra(numeral, deck_number, vls_grid=(4, 4), hangar_doors=1):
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
              if rnd.random() < 0.4:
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

extra = make_extra(NUMERAL, "111", hangar_doors=2)
COLOURS = {"launcher": (92, 96, 90), "launcher_top": (92, 96, 90), "dish": (196, 198, 196)}
