"""F-100 clase Alvaro de Bazan (F-101), para tools/shipgen.py.

Reutiliza la plataforma (casco, bulbo, proa) de la F-110 (tools/ships/f110.py) y le pone la superestructura de la
F-100: costados a paño con el casco (sin pasillos laterales), con una ligera inclinacion hacia dentro; cañon Mk45 a proa,
VLS Mk41 de 48 celdas, bloque del puente con las dos caras de proa del radar SPY-1D en las esquinas, mastil de celosia
con vergas y radar, chimenea, lanzadores Harpoon, bloque de popa con las caras de popa del SPY-1D y las direcciones de
tiro (cupulas), mastil de popa, hangar con el CIWS en el techo y cubierta de vuelo.
"""
import math
import shipgen as sg
import f110
from f110 import deck, D

NUMERAL = "F-101"
W = 31.6                    # semimanga de la superestructura a paño con el costado (casco a la altura de la cubierta)

def build():
    s = sg.Ship()
    f110.platform(s)
    # --- cañon Mk45 de 127 mm (atado al casco), tubo corto
    yg = -173.0; zg = deck(yg)
    s.cylinder((0, yg, zg - 1), (0, yg, zg + 2.0), 7.2, "super", seg=10)
    s.obox((0, yg + 0.5, zg + 5.0), (6.0, 9.0, 3.2), "gun", inset=0.32)
    s.cylinder((0, yg - 9, zg + 4.7), (0, yg - 24, zg + 5.3), 1.0, "gun", seg=6)
    # --- VLS Mk41 de 48 celdas (6 x 8)
    s.prism(-13, 13, -156, -124, deck(-140) - 1, deck(-140) + 2.0, "vls", inset=0.0, faces_kind={"top": "vls_top"})
    n0 = len(s.faces)                                     # desde aqui, la superestructura (se acorta al final)
    # --- bloque de proa: a paño con el costado, costados inclinados y frente plano
    s.prism(-W, W, -118, -18, D, D + 23, "super", inset=0.08, inset_y=0.03, faces_kind={"left": "flush", "right": "flush"})
    # puente con ventanas y alerones
    s.prism(-24, 24, -112, -58, D + 23, D + 32, "super", inset=0.10, inset_y=0.06, faces_kind={"front": "bridge_front"})
    for sx in (-1, 1):
        s.prism(min(sx * 22, sx * 30), max(sx * 22, sx * 30), -110, -102, D + 27, D + 31, "super")
    # --- torre (la misma que la F-110, desplazada a popa del frente del puente): bloque delantero con las caras del
    #     SPY-1D formando el escalon y aguja de popa, pero cortada a media altura; encima, el mastil de celosia
    dy = -22.0; zb = D + 23; H = 48.0                     # desplazamiento respecto a la F-110, base y altura de la aguja
    s.prism(-11, 11, -60 + dy, -32 + dy, zb, zb + H, "spire", inset=0.84 * H / 78, inset_y=0.86 * H / 78, faces_kind={"top": "super_top"})
    s.prism(-15.5, 15.5, -75 + dy, -41 + dy, zb, zb + 35, "mast", inset=0.22, inset_y=0.20, faces_kind={"top": "super_top", "back": "spire"})
    # estructura a popa de la torre
    s.prism(-14, 14, -34 + dy, -14 + dy, zb, zb + 26, "super", inset=0.12, inset_y=0.06)
    top = zb + H; yc = -46 + dy
    legs = [((-4.5, yc - 4, top), (-1.8, yc + 2, top + 32)), ((4.5, yc - 4, top), (1.8, yc + 2, top + 32)), ((0, yc + 5, top), (0, yc + 3, top + 32))]
    for a, b in legs:
        s.cylinder(a, b, 0.8, "lattice", seg=5)
    s.obox((0, yc, top + 10), (4.5, 0.45, 0.45), "lattice")                                    # arriostrado
    s.obox((0, yc + 1, top + 18), (5, 5, 0.8), "lattice")                                      # plataforma
    s.obox((0, yc + 2, top + 23), (14, 0.6, 0.6), "lattice")                                   # verga principal
    s.obox((0, yc + 2, top + 29), (8, 0.5, 0.5), "lattice")                                    # verga alta
    s.obox((0, yc + 2, top + 34.5), (5.5, 1.8, 1.4), "dark")                                   # radar de superficie
    s.cylinder((0, yc + 2, top + 32), (0, yc + 2, top + 52), 0.5, "antenna", seg=4)            # antena
    s.dome((0, yc + 6, top + 19), 2.2, "radome", seg=8)
    f110.flag(s, (0, yc + 2, top + 23))                                                        # bandera en la verga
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
    s.cylinder((0, 58, D + 32), (0, 58, D + 56), 0.7, "lattice", seg=5)                          # mastil de popa
    s.obox((0, 58, D + 49), (6, 0.5, 0.5), "lattice")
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
    return s

extra = f110.make_extra(NUMERAL, "101", vls_grid=(6, 8))
COLOURS = {"lattice": (150, 153, 150), "lattice_top": (150, 153, 150), "spy": (112, 116, 118), "spy_top": (112, 116, 118)}
