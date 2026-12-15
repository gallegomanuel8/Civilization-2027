"""F-100 clase Alvaro de Bazan (F-101), para tools/shipgen.py.

Reutiliza la plataforma (casco, bulbo, proa) de la F-110 (tools/ships/f110.py) y le pone la superestructura de la
F-100: costados a paño con el casco (sin pasillos laterales), con una ligera inclinacion hacia dentro; cañon OTO 127/64 LW a proa,
VLS Mk41 de 48 celdas, bloque del puente con las dos caras de proa del radar SPY-1D en las esquinas, mastil de celosia
con vergas y radar, chimenea, lanzadores Harpoon, bloque de popa con las caras de popa del SPY-1D y las direcciones de
tiro (cupulas), mastil de popa, hangar con el CIWS en el techo y cubierta de vuelo.
"""
import math
import shipgen as sg
import f110
from f110 import deck, D

bulwark = f110.bulwark       # amurada de proa (compartida con la F-110)

NUMERAL = "F-101"
W = 31.6                    # semimanga de la superestructura a paño con el costado (casco a la altura de la cubierta)

def build():
    s = sg.Ship()
    f110.platform(s)
    # --- cañon OTO 127/64 LW (atado al casco)
    yg = -173.0; zg = deck(yg)
    f110.oto127(s, yg, zg, k=1.1)                                                       # OTO 127/64 LW
    # --- VLS Mk41 de 48 celdas (6 x 8)
    s.prism(-13, 13, -156, -124, deck(-140) - 1, deck(-140) + 2.0, "vls", inset=0.0, faces_kind={"top": "vls_top"})
    n0 = len(s.faces)                                     # desde aqui, la superestructura (se acorta al final)
    # --- bloque de proa: a paño con el costado, costados inclinados y frente plano
    s.prism(-W, W, -118, -18, D, D + 23, "super", inset=0.08, inset_y=0.03, faces_kind={"left": "flush", "right": "flush"})
    # puente con ventanas y alerones
    s.prism(-24, 24, -112, -58, D + 23, D + 32, "super", inset=0.10, inset_y=0.06, faces_kind={"front": "bridge_front"})
    for sx in (-1, 1):
        s.prism(min(sx * 22, sx * 30), max(sx * 22, sx * 30), -110, -102, D + 27, D + 31, "super")
    # --- torre a popa del frente del puente: bloque de planta hexagonal (3 caras a proa y 3 a popa, sin costados
    #     planos) que se estrecha con la altura; respiraderos en las dos caras delanteras en diagonal. Encima, el
    #     mastil de celosia con la antena
    dy = -22.0; zb = D + 23; HT = 35.0                    # desplazamiento respecto a la F-110, base y altura del bloque
    ya, yb, ym = -75 + dy, -41 + dy, -58 + dy; a = 8.0; kx, ky = 0.89, 0.90
    foot = [(-a, ya), (a, ya), (15.5, ym), (a, yb), (-a, yb), (-15.5, ym)]
    kinds = ["tower", "vent", "tower", "tower", "tower", "vent"]       # 0 frente, 1 y 5 diagonales de proa
    # la base se ensancha hasta el borde del bloque del puente sobre el que se apoya (semimanga de su tapa); la
    # tapa superior conserva su tamaño
    WB = W * (1 - 0.08 / 2) - 0.3; kb = WB / 15.5
    bot = [(x * kb, y, zb) for x, y in foot]
    LEAN = 5.0                                            # inclinacion hacia popa: la tapa se desplaza a popa
    tp = [(x * kx, ym + LEAN + (y - ym) * ky, zb + HT) for x, y in foot]
    c = (0, ym, zb + HT / 2)
    for i in range(6):
        j = (i + 1) % 6
        s.face([bot[i], bot[j], tp[j], tp[i]], kinds[i], c)
    s.face(tp, "super_top", c)
    # estructura a popa de la torre
    s.prism(-10, 10, -40 + dy, -20 + dy, zb, zb + 26, "super", inset=0.12, inset_y=0.06)   # pegada a la torre
    na = len(s.faces); ab = (0, ym + LEAN, zb + HT)
    antenna(s, ab)
    tilt = math.radians(4.0)                              # la antena se inclina un poco hacia popa, como la torre
    ct, st = math.cos(tilt), math.sin(tilt)
    for f in s.faces[na:]:
        f["pts"] = [(x, ab[1] + (y - ab[1]) * ct + (z - ab[2]) * st, ab[2] - (y - ab[1]) * st + (z - ab[2]) * ct) for x, y, z in f["pts"]]
        p0, p1, p2 = f["pts"][:3]
        f["n"] = sg.norm(sg.cross(sg.sub(p1, p0), sg.sub(p2, p0)))
    # --- bloque central: a paño, con los botes y la chimenea
    s.prism(-W, W, -18, 30, D, D + 15, "super", inset=0.08, inset_y=0.0, faces_kind={"left": "flush", "right": "flush"})
    for sx in (-1, 1):
        s.boat((sx * 22, 2, D + 15), 20, 7, 3.0)
        s.obox((sx * 26, -6, D + 18), (0.6, 0.6, 3), "dark"); s.obox((sx * 26, 10, D + 18), (0.6, 0.6, 3), "dark")
    s.prism(-10, 10, -14, 14, D + 15, D + 36, "funnel", inset=0.30, inset_y=0.20, faces_kind={"top": "funnel_top"})
    for y in (-5, 5):
        s.cylinder((0, y, D + 35), (0, y, D + 40), 2.3, "dark", seg=8)
    # --- lanzadores Harpoon (dos bloques de cuatro, cruzados) delante del bloque de popa
    for sx, yaw in ((-1, 28), (1, -28)):
        s.obox((sx * 9, 22, D + 18), (6.2, 8.5, 2.4), "dark", yaw=yaw, pitch=10)
    # --- bloque de popa con hangar (mas largo): a paño, caras de popa del SPY-1D y direcciones de tiro
    s.prism(-W, W, 30, 124, D, D + 18, "super", inset=0.08, inset_y=0.0, faces_kind={"back": "hangar_door", "left": "flush", "right": "flush"})
    s.poly_prism([(-22, 34), (22, 34), (22, 68), (10, 80), (-10, 80), (-22, 68)], D + 18, D + 32, "super", shrink=0.10,
                 edge_kinds={2: "spy", 4: "spy"})
    for sx in (-1, 1):
        s.dome((sx * 10, 44, D + 32), 2.8, "radome", seg=8)
    s.dome((0, 72, D + 32), 2.8, "radome", seg=8)
    s.cylinder((0, 56, D + 32), (0, 56, D + 60), 0.32, "antenna", seg=5)                         # antena de popa recta y fina
    s.cylinder((0, 64, D + 32), (0, 64, D + 36), 1.8, "super", seg=8)                            # radomo detras de la antena
    s.dome((0, 64, D + 36), 4.0, "radome", seg=10)
    # CIWS Meroka en el techo del hangar
    s.cylinder((0, 106, D + 18), (0, 106, D + 21), 3.4, "super", seg=8)
    s.obox((0, 106, D + 23.5), (3.0, 3.8, 2.6), "gun", inset=0.2)
    for k in range(3):
        s.cylinder((-1 + k, 102, D + 23.5), (-1 + k, 93, D + 24), 0.35, "dark", seg=4)
    # superestructura mas corta sobre el casco: el frente del puente retrocede y el hangar avanza, con lo que crecen
    # el castillo de proa y la cubierta de vuelo
    Y0, Y1, N0, N1 = -118.0, 124.0, -106.0, 110.0
    for f in s.faces[n0:]:
        f["pts"] = [(x, N0 + (y - Y0) * (N1 - N0) / (Y1 - Y0), z) for x, y, z in f["pts"]]
        p0, p1, p2 = f["pts"][:3]
        f["n"] = sg.norm(sg.cross(sg.sub(p1, p0), sg.sub(p2, p0)))
    bulwark(s)
    return s

def antenna(s, base):
    """Mastil de celosia grande sobre la torre: cuatro patas arriostradas en X, plataformas con barandilla, vergas,
    radar de superficie giratorio, cupulas, antenas de latigo, mastelero con su antena y la bandera."""
    x0, y0, z0 = base; L = "lattice"
    levels = [0.0, 12.0, 24.0, 34.0]                      # alturas de los arriostrados
    half = lambda z: 6.0 - 3.6 * z / 34.0                 # semiancho de la celosia (se estrecha hacia arriba)
    corners = lambda z: [(x0 + sx * half(z), y0 + sy * half(z) * 0.9, z0 + z) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for i in range(4):                                    # patas
        s.cylinder(corners(0)[i], corners(34)[i], 0.75, L, seg=5)
    for za, zc in zip(levels, levels[1:]):                # cruces de San Andres en las cuatro caras y aros horizontales
        A, B = corners(za), corners(zc)
        for i in range(4):
            j = (i + 1) % 4
            s.cylinder(A[i], B[j], 0.32, L, seg=4); s.cylinder(A[j], B[i], 0.32, L, seg=4)
            s.cylinder(B[i], B[j], 0.38, L, seg=4)
    # plataformas con barandilla
    for z, r in ((12.0, 6.2), (24.0, 4.8), (34.0, 4.0)):
        s.obox((x0, y0, z0 + z + 0.3), (r, r * 0.95, 0.35), L)
        for sx in (-1, 1):
            s.obox((x0 + sx * r, y0, z0 + z + 1.6), (0.15, r * 0.95, 0.15), L)
            s.obox((x0, y0 + sx * r * 0.95, z0 + z + 1.6), (r, 0.15, 0.15), L)
    # vergas con antenas colgantes
    s.obox((x0, y0, z0 + 27), (17, 0.55, 0.55), L)
    s.obox((x0, y0, z0 + 37), (10, 0.45, 0.45), L)
    for sx in (-1, 1):
        for k in (6, 11, 16):
            s.cylinder((x0 + sx * k, y0, z0 + 27), (x0 + sx * k, y0, z0 + 23.5), 0.2, "antenna", seg=4)
        s.dome((x0 + sx * 9, y0 + 1.5, z0 + 37.4), 1.4, "radome", seg=8)        # ESM
        s.cylinder((x0 + sx * 7, y0, z0 + 13), (x0 + sx * 8, y0, z0 + 22), 0.2, "antenna", seg=4)
    # radar de superficie giratorio (antena de barra) sobre la plataforma alta
    s.cylinder((x0, y0, z0 + 34.6), (x0, y0, z0 + 37.0), 1.1, "dark", seg=6)
    s.obox((x0, y0 + 0.6, z0 + 38.4), (7.5, 0.9, 1.3), "dark", pitch=-8)
    s.obox((x0, y0 - 0.6, z0 + 38.0), (7.0, 0.3, 0.8), "lattice")
    # cupulas de comunicaciones en la plataforma media, delante y detras
    s.dome((x0, y0 - 4.2, z0 + 24.6), 2.4, "radome", seg=8)
    s.dome((x0, y0 + 4.2, z0 + 24.6), 2.0, "radome", seg=8)
    # mastelero con IFF y antena de latigo
    s.cylinder((x0, y0, z0 + 34), (x0, y0, z0 + 52), 0.55, L, seg=5)
    s.cylinder((x0, y0, z0 + 46), (x0, y0, z0 + 48.5), 1.3, "dark", seg=8)
    s.obox((x0, y0, z0 + 50), (3.5, 0.3, 0.3), L)
    s.cylinder((x0, y0, z0 + 52), (x0, y0, z0 + 66), 0.3, "antenna", seg=4)
    f110.flag(s, (x0, y0 + 2, z0 + 27))                                        # bandera en la verga

_base_extra = f110.make_extra(NUMERAL, "101", vls_grid=(6, 8))

def extra(img, d, charts, density, to_px):
    _base_extra(img, d, charts, density, to_px)
    # cubierta de proa mas oscura (hasta la superestructura)
    from PIL import Image, ImageDraw
    t = sg.chart(charts, "deck")
    pts = [to_px(t, (40, y, deck(y))) for y in range(-275, -104, 5)] + [to_px(t, (-40, y, deck(y))) for y in range(-105, -276, -5)]
    m = Image.new("L", img.size, 0); ImageDraw.Draw(m).polygon(pts, fill=255)
    dark = img.point(lambda v: int(v * 0.62))
    img.paste(Image.composite(dark, img, m))
    # respiraderos de las caras delanteras en diagonal de la torre: gris algo mas oscuro que la estructura, con lamas
    for c in charts:
        for f in c["faces"]:
            if f["kind"] != "vent": continue
            poly = [to_px(c, p) for p in f["pts"]]
            xs = [p[0] for p in poly]; ys = [p[1] for p in poly]
            cx, cy = (min(xs) + max(xs)) / 2, min(ys) + (max(ys) - min(ys)) * 0.45
            r = min(max(xs) - min(xs), max(ys) - min(ys)) * 0.32
            oct_ = [(cx + r * math.cos(math.pi / 8 + i * math.pi / 4), cy + r * math.sin(math.pi / 8 + i * math.pi / 4)) for i in range(8)]
            d.polygon(oct_, fill=(112, 115, 113, 255), outline=(88, 91, 90, 255))
            for i in range(1, 8):
                yy = cy - r + i * r / 4
                if abs(yy - cy) < r * 0.9:
                    w = r * 0.92 * math.sqrt(max(0.0, 1 - ((yy - cy) / r) ** 2))
                    d.line((cx - w, yy, cx + w, yy), fill=(94, 97, 96, 255))
COLOURS = {"tower": sg.NAVY, "vent": sg.NAVY, "lattice": (150, 153, 150), "lattice_top": (150, 153, 150), "spy": (112, 116, 118), "spy_top": (112, 116, 118)}
