"""R-11 Principe de Asturias (portaaviones ligero), para tools/shipgen.py.

Sistema de coordenadas del generador: Z arriba, proa hacia -Y, flotacion z = 0 (estribor = -X). Misma escala que el
L-61 (tools/ships/jci.py, ~4,2 unidades por metro) y misma plantilla (Hyuga, con Y arriba y la eslora en Z): el paso
a ella lo hace tools/repaint_units.py con un giro (sin espejo).

Medidas (Armada, Navypedia, Wikipedia): eslora 195,9 m, manga del casco 24,3 m, calado 9,4 m; cubierta de vuelo de
175,3 x 29 m con rampa de despegue de 12 grados y 46,5 m en la proa; dos ascensores (proa 18 x 9 m y popa 10 x 15 m,
este en el extremo de popa); isla a estribor con puente, mastil con el radar SPS-52 y chimenea; cuatro Meroka (dos
en la popa y uno a cada banda).
"""
import math, random
from PIL import ImageFont
import shipgen as sg

M = 4.2                                    # unidades por metro
Y_BOW, Y_STERN, HB, DRAFT = -427.0, 396.0, 51.0, 9.4 * M
FD = 52.0                                  # cubierta de vuelo: ~12 m sobre el agua
T = 3.0                                    # grosor de la cubierta de vuelo
HD = FD - T                                # el casco llega hasta la cara inferior de la cubierta de vuelo
W = 61.0                                   # semiancho de la cubierta de vuelo (29 m): vuela sobre el casco
TIP = Y_BOW + 27.0                         # punta de la rampa, algo a popa de la roda
RAMP0, RAMP_H = TIP + 46.5 * M, 20.8       # rampa de 46,5 m que sube ~5 m (12 grados en la punta)
FD_END = TIP + 175.3 * M                   # cubierta de vuelo de 175,3 m; a popa, la cubierta de popa (~14 m)
AFT_DECK = FD - 22.0
BOW_LEN, FLARE, FINE = 260.0, 0.05, 1.0
ELEV_F = (-34.0, 4.0, -120.0, -44.0)       # ascensor de proa (x0, x1, y0, y1): 9 x 18 m, a proa de la isla
ELEV_A = (31.5, 42.0)                      # ascensor de popa: semiancho (15 m) y largo (10 m), en el canto de popa
ISLA = (-W + 1.0, -27.0, 40.0, 200.0)      # isla a estribor, a paño con el borde de la cubierta

def deck(y):                               # cubierta del casco: bajo la de vuelo, y la cubierta de popa
    if y > FD_END - 20: return HD - (HD - AFT_DECK) * min(1.0, (y - (FD_END - 20)) / 20.0)
    return HD

def fd_z(y):                               # altura de la cubierta de vuelo; en la proa, la rampa (arco)
    if y >= RAMP0: return FD
    t = (RAMP0 - y) / (RAMP0 - TIP)
    return FD + RAMP_H * t * t

def half_w(y):                             # semiancho de la cubierta de vuelo: se estrecha hacia la punta de la rampa
    a = min(1.0, max(0.0, (y - TIP) / 250.0)); e = a * a * (3 - 2 * a)
    return W * (0.45 + 0.55 * e)

def hull_hw(y):                            # semimanga del casco a la altura de la cubierta (como shipgen.hull)
    tb = (y - Y_BOW) / BOW_LEN
    fb = 1.0 if tb >= 1 else max(0.0, math.sin(max(0.0, tb) * math.pi / 2) ** FINE)
    return HB * fb * (1 + FLARE)

def flight_deck(s, stations=36):
    ys = [FD_END - (FD_END - TIP) * (k / stations) ** 1.2 for k in range(stations + 1)]
    ys = sorted(set(round(y, 3) for y in ys + [RAMP0]), reverse=True)
    for y0, y1 in zip(ys, ys[1:]):
        z0, z1 = fd_z(y0), fd_z(y1); a0, a1 = half_w(y0), half_w(y1)
        c = (0, (y0 + y1) / 2, (z0 + z1) / 2 - T / 2)
        s.face([(a0, y0, z0), (a1, y1, z1), (-a1, y1, z1), (-a0, y0, z0)], "fdeck", c, chart="fdeck")
        s.face([(a0, y0, z0 - T), (-a0, y0, z0 - T), (-a1, y1, z1 - T), (a1, y1, z1 - T)], "under", c, chart="fdeck_under")
        for sx, key in ((1, "fdeck_edge_p"), (-1, "fdeck_edge_s")):
            p, q = (sx * a0, y0, z0), (sx * a1, y1, z1)
            s.face([(p[0], y0, z0 - T), (q[0], y1, z1 - T), q, p], "fd_edge", (0, (y0 + y1) / 2, z0 - 2), chart=key)
            if y1 < RAMP0 - 0.01:                          # proa: el casco se abre hacia arriba hasta la rampa
                b0, b1 = hull_hw(y0), hull_hw(y1)
                s.face([(sx * b0, y0, HD), (sx * b1, y1, HD), (sx * a1, y1, z1 - T), (sx * a0, y0, z0 - T)],
                       "hullup", (0, (y0 + y1) / 2, HD - 40), chart="hullup_p" if sx > 0 else "hullup_s")
    zt = fd_z(TIP); a = half_w(TIP); b = hull_hw(TIP)
    s.face([(-b, TIP, HD), (b, TIP, HD), (a, TIP, zt - T), (-a, TIP, zt - T)], "hullup", (0, TIP + 30, HD), chart="hullup_front")
    s.face([(-a, TIP, zt - T), (a, TIP, zt - T), (a, TIP, zt), (-a, TIP, zt)], "fd_edge", (0, TIP + 10, zt - 2))
    s.face([(-W, FD_END, FD - T), (W, FD_END, FD - T), (W, FD_END, FD), (-W, FD_END, FD)], "fd_edge", (0, FD_END - 10, FD - 2))
    hw = hull_hw(FD_END) - 1                                # mamparo de popa del hangar, sobre la cubierta de popa
    s.face([(-hw, FD_END - 0.5, AFT_DECK), (hw, FD_END - 0.5, AFT_DECK), (hw, FD_END - 0.5, FD - T), (-hw, FD_END - 0.5, FD - T)],
           "hangar_back", (0, FD_END - 30, (AFT_DECK + FD) / 2))

def meroka(s, x, y, z, yaw=0.0):
    """CIWS Meroka de 20 mm: base, torreta cuadrada, haz de doce tubos y radar de tiro encima."""
    c, sn = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    rot = lambda dx, dy, dz: (x + dx * c - dy * sn, y + dx * sn + dy * c, z + dz)
    s.cylinder((x, y, z), (x, y, z + 1.6), 4.2, "super", seg=10)
    s.obox(rot(0, 0.6, 4.4), (3.4, 4.0, 2.8), "gun", yaw=yaw, inset=0.15)
    s.cylinder(rot(0, -3.2, 4.0), rot(0, -13.5, 4.4), 1.15, "barrel", seg=8)
    s.obox(rot(0, 1.4, 8.6), (2.2, 1.6, 1.4), "dark", yaw=yaw)

def isla(s):
    x0, x1, y0, y1 = ISLA
    s.prism(x0, x1, y0, y1, FD, FD + 30, "super", inset=0.04, inset_y=0.02, faces_kind={"left": "flush"})
    # puente: dos niveles con ventanas a proa y alerones
    s.prism(x0 + 1, x1 - 2, y0 + 2, y0 + 62, FD + 30, FD + 44, "super", inset=0.05, inset_y=0.04, faces_kind={"front": "bridge_front"})
    s.prism(x0 + 4, x1 - 5, y0 + 6, y0 + 44, FD + 44, FD + 54, "super", inset=0.08, inset_y=0.08, faces_kind={"front": "bridge_front"})
    for sx in (-1, 1):
        xa = x1 - 2 if sx > 0 else x0 + 1
        s.prism(min(xa, xa + sx * 9), max(xa, xa + sx * 9), y0 + 4, y0 + 14, FD + 38, FD + 43, "super")
    # mastil con el SPS-52 (antena plana grande, inclinada) y palo con antenas
    xm, ym = (x0 + x1) / 2, y0 + 82
    s.prism(xm - 11, xm + 11, ym - 14, ym + 14, FD + 30, FD + 70, "super", inset=0.45, inset_y=0.45)
    s.obox((xm, ym, FD + 72), (7, 7, 2), "super")
    s.obox((xm, ym - 1, FD + 82), (11, 1.0, 8), "radar", pitch=-18)
    s.cylinder((xm, ym + 3, FD + 72), (xm, ym + 3, FD + 116), 0.9, "antenna", seg=5)
    s.obox((xm, ym + 3, FD + 100), (13, 0.6, 0.6), "antenna"); s.obox((xm, ym + 3, FD + 110), (8, 0.5, 0.5), "antenna")
    s.obox((xm, ym - 4, FD + 92), (5, 0.8, 1.2), "dark")                                    # radar de navegacion
    # chimenea unica, ancha, con la tapa oscura y dos escapes
    s.prism(x0 + 3, x1 - 3, y0 + 104, y0 + 150, FD + 30, FD + 60, "funnel", inset=0.18, inset_y=0.12, faces_kind={"top": "funnel_top"})
    for y in (y0 + 118, y0 + 136):
        s.cylinder(((x0 + x1) / 2, y, FD + 59), ((x0 + x1) / 2, y, FD + 64), 3.2, "dark", seg=10)
    # palo de popa con cupula y bandera de España
    xa, ya = (x0 + x1) / 2, y1 - 6
    s.cylinder((xa, ya, FD + 30), (xa, ya, FD + 66), 1.2, "antenna", seg=6)
    s.dome((xa, ya, FD + 66), 3.4, "radome", seg=10)
    s.cylinder((xa, ya - 2, FD + 54), (xa, ya + 10, FD + 55), 0.4, "antenna", seg=4)
    for sx, key in ((1, "flag_s"), (-1, "flag_p")):
        x = xa + sx * 0.15
        s.face([(x, ya + 10, FD + 48), (x, ya + 22, FD + 48), (x, ya + 22, FD + 55), (x, ya + 10, FD + 55)], "flag", (xa - sx, ya + 16, FD + 51), chart=key)

def build():
    s = sg.Ship()
    s.hull(Y_BOW, Y_STERN, HB, deck, DRAFT, bow_len=BOW_LEN, stem_rake=0.10, flare=FLARE, transom=0.92, bow_fine=FINE, stations=40)
    flight_deck(s)
    isla(s)
    # Meroka: uno a cada banda en un balcon bajo el borde de la cubierta, y dos en la cubierta de popa
    for sx in (1, -1):
        y = -250.0; xb = sx * (half_w(y) + 7)
        s.prism(min(sx * (hull_hw(y) - 2), xb + sx * 6), max(sx * (hull_hw(y) - 2), xb + sx * 6), y - 9, y + 9, FD - 17, FD - 14, "super")
        meroka(s, xb, y, FD - 14, yaw=-sx * 20)
        meroka(s, sx * 30, Y_STERN - 18, AFT_DECK, yaw=180 + sx * 30)
    # costados: balsas salvavidas bajo el borde de la cubierta de vuelo
    for sx in (1, -1):
        for y0 in (-120.0, 60.0, 240.0):
            for k in range(5):
                yy = y0 + k * 8
                s.cylinder((sx * (HB + 3), yy, FD - 9), (sx * (HB + 3), yy + 6, FD - 9), 2.2, "raft", seg=6)
    # cubierta de popa: barandilla, bolardos y cabrestantes
    def aft_hw(y):
        L = Y_STERN - Y_BOW
        fs = 1 - (1 - 0.92) * max(0.0, (y - (Y_STERN - 0.25 * L)) / (0.25 * L))
        return HB * fs * (1 + FLARE) - 1.5
    zr = AFT_DECK; ys_ = [FD_END + 3 + k * (Y_STERN - 2 - FD_END - 3) / 4 for k in range(5)]
    for sx in (1, -1):
        for ya, yb in zip(ys_, ys_[1:]): s.cylinder((sx * aft_hw(ya), ya, zr + 4.5), (sx * aft_hw(yb), yb, zr + 4.5), 0.3, "super", seg=4)
        for y in ys_: s.cylinder((sx * aft_hw(y), y, zr), (sx * aft_hw(y), y, zr + 4.5), 0.25, "super", seg=4)
        for dy in (-2.5, 2.5): s.cylinder((sx * 40, FD_END + 14 + dy, zr), (sx * 40, FD_END + 14 + dy, zr + 2.6), 1.3, "dark", seg=8)
    xs_ = [-aft_hw(Y_STERN - 2) + k * 2 * aft_hw(Y_STERN - 2) / 8 for k in range(9)]
    for xa, xb in zip(xs_, xs_[1:]): s.cylinder((xa, Y_STERN - 2, zr + 4.5), (xb, Y_STERN - 2, zr + 4.5), 0.3, "super", seg=4)
    for x in xs_: s.cylinder((x, Y_STERN - 2, zr), (x, Y_STERN - 2, zr + 4.5), 0.25, "super", seg=4)
    # proa: ancla y bolardos en el castillo bajo la rampa
    for sx in (1, -1): s.obox((sx * 14, Y_BOW + 34, HD - 12), (3.5, 2.6, 2.4), "dark")
    return s

PLAIN = {"hull_s", "hull_p", "hullup", "transom"}
GRIME = 0.5
COLOURS = {"fdeck": (78, 80, 82), "under": (104, 107, 108), "fd_edge": (150, 153, 151), "hangar_back": (92, 95, 96),
           "radar": (70, 73, 76), "radar_top": (70, 73, 76), "raft": (214, 216, 212)}

def extra(img, d, charts, density, to_px):
    font = lambda h: ImageFont.truetype(sg.FONT, max(6, int(h)))
    WIN, WHITE, YEL, RED = (26, 32, 38, 255), (228, 228, 224, 255), (226, 186, 40, 255), (148, 46, 40, 255)
    rnd = random.Random(11)
    for c in charts:
        for f in c["faces"]:
            k = f["kind"]; poly = [to_px(c, p) for p in f["pts"]]
            xs = [p[0] for p in poly]; ys = [p[1] for p in poly]
            x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys); w, h = x1 - x0, y1 - y0
            vert = abs(f["n"][2]) < 0.6
            if k == "bridge_front":                         # ventanas del puente
                n = max(4, int(w / (3.0 * density)))
                for i in range(n):
                    a = x0 + w * (0.05 + 0.9 * i / n); b = a + w * 0.9 / n * 0.8
                    d.polygon([(a, y0 + h * 0.25), (b, y0 + h * 0.25), (b, y0 + h * 0.6), (a, y0 + h * 0.6)], fill=WIN)
            elif k in ("funnel_top", "dark_top"):
                d.polygon(poly, fill=(32, 32, 34, 255))
            elif k in ("super", "funnel", "flush") and vert and h > 8 * density:   # portillos y puertas de la isla
                for i in range(int(w / (9 * density))):
                    if rnd.random() < 0.4:
                        cx = x0 + (i + 0.5) * 9 * density; cy = y0 + h * 0.3
                        d.rectangle((cx - density, cy - 1.5 * density, cx + density, cy + 1.5 * density), fill=WIN)
            elif k == "radar" and vert:                     # rejilla del SPS-52
                for i in range(1, 8): d.line((x0 + w * i / 8, y0, x0 + w * i / 8, y1), fill=(52, 55, 58, 255))
                for i in range(1, 6): d.line((x0, y0 + h * i / 6, x1, y0 + h * i / 6), fill=(52, 55, 58, 255))
    # --- casco: obra viva roja, flotacion negra, ancla y portillos
    for key, side in (("hull_s", 1), ("hull_p", -1)):
        c = sg.chart(charts, key)
        for f in c["faces"]:
            if max(p[2] for p in f["pts"]) <= 0.01: d.polygon([to_px(c, p) for p in f["pts"]], fill=RED)
        d.rectangle((c["px"], to_px(c, (0, 0, 2.8))[1], c["px"] + c["w"], to_px(c, (0, 0, 0))[1]), fill=(30, 30, 32, 255))
        X = side * HB
        ax, ay = to_px(c, (X, Y_BOW + 40, HD - 10)); r = 5 * density
        d.ellipse((ax - r, ay - r * 0.8, ax + r, ay + r * 0.8), fill=(46, 48, 50, 255))
        for yk in range(int(Y_BOW + 160), int(Y_STERN - 60), 24):
            if rnd.random() < 0.45:
                px, py = to_px(c, (X, yk, HD - 14)); r = 1.1 * density
                d.ellipse((px - r, py - r, px + r, py + r), fill=(40, 44, 48, 255))
    c = sg.chart(charts, "transom")                         # espejo: obra viva roja y flotacion negra
    for f in c["faces"]:
        if max(p[2] for p in f["pts"]) <= 0.01: d.polygon([to_px(c, p) for p in f["pts"]], fill=RED)
        elif min(p[2] for p in f["pts"]) < -0.01:
            xa_, xb_ = min(p[0] for p in f["pts"]), max(p[0] for p in f["pts"])
            pa, pb = to_px(c, (xa_, Y_STERN, 0)), to_px(c, (xb_, Y_STERN, min(p[2] for p in f["pts"])))
            d.rectangle((min(pa[0], pb[0]), min(pa[1], pb[1]), max(pa[0], pb[0]), max(pa[1], pb[1])), fill=RED)
    pa, pb = to_px(c, (0, Y_STERN, 2.8)), to_px(c, (0, Y_STERN, 0.0))
    d.rectangle((c["px"], min(pa[1], pb[1]), c["px"] + c["w"], max(pa[1], pb[1])), fill=(30, 30, 32, 255))
    # --- cubierta de vuelo: linea central discontinua, lineas de borde, puntos de toma y ascensores
    t = sg.chart(charts, "fdeck"); P = lambda x, y: to_px(t, (x, y, fd_z(y))); lw = max(1, int(density * 0.9))
    for y0 in range(int(FD_END - 8), int(TIP + 10), -20):           # eje de la pista, hasta la punta de la rampa
        d.line((*P(4, y0), *P(4, max(TIP + 10, y0 - 11))), fill=WHITE, width=lw + 1)
    for sx in (1, -1):                                               # lineas de borde
        for y0 in range(int(FD_END - 4), int(TIP + 6), -6):
            y1 = max(TIP + 6, y0 - 6); d.line((*P(sx * (half_w(y0) - 3), y0), *P(sx * (half_w(y1) - 3), y1)), fill=WHITE, width=lw)
    for n, y in enumerate((260.0, 150.0, 40.0, -70.0, -180.0)):     # puntos de toma de helicopteros, a babor
        cx, cy = P(30, y); r = 9 * density
        d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=WHITE, width=lw)
        d.text((cx, cy), str(n + 1), fill=WHITE, font=font(8 * density), anchor="mm")
    pa, pb = P(-W + 4, TIP + 4), P(W - 4, TIP + 10)                  # barra amarilla al final de la rampa
    d.rectangle((min(pa[0], pb[0]), min(pa[1], pb[1]), max(pa[0], pb[0]), max(pa[1], pb[1])), fill=YEL)
    def elev(xa, xb, ya, yb):
        a, b = P(xa, ya), P(xb, yb)
        d.rectangle((min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1])), fill=(68, 70, 72, 255), outline=(36, 38, 40, 255), width=lw)
        a, b = P(xa - 1.5, ya - 1.5), P(xb + 1.5, yb + 1.5)
        d.rectangle((min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1])), outline=YEL, width=max(1, int(density)))
    ex0, ex1, ey0, ey1 = ELEV_F; elev(ex0, ex1, ey0, ey1)
    hw, L = ELEV_A; elev(-hw, hw, FD_END - L, FD_END - 2.5)
    d.text(P(-28, FD_END - 70), "11", fill=WHITE, font=font(22 * density), anchor="mm")   # a estribor del eje, lejos de los puntos de toma
    for key in ("flag_s", "flag_p"):
        c = next((c for c in charts if c["key"] == key), None)
        if c is None: continue
        x0, y0, w, h = c["px"], c["py"], c["w"], c["h"]
        d.rectangle((x0 - 1, y0 - 1, x0 + w + 1, y0 + h + 1), fill=(198, 11, 30, 255))
        d.rectangle((x0 - 1, y0 + h * 0.25, x0 + w + 1, y0 + h * 0.75), fill=(255, 196, 0, 255))
