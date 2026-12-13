"""L-61 Juan Carlos I (LHD), para tools/shipgen.py.

Sistema de coordenadas del generador: Z arriba, proa hacia -Y, flotacion z = 0 (estribor = -X). Eslora ~950 unidades
(231 m, ~4,1 unidades por metro). La plantilla (Hyuga) tiene Y arriba y la eslora en Z: el paso a ella lo hace
tools/repaint_units.py con un giro (sin espejo).

Perfil: casco alto de costados rectos, proa en V lanzada; cubierta de vuelo corrida con salto de esqui (12 grados)
en la proa que vuela sobre el casco; isla a estribor con puente, mastil de proa con radar, tres cupulas de
satelite, mastil de popa y grua; espejo de popa con la puerta del dique; "L-61" en los costados.
"""
import math, random
from PIL import ImageFont
import shipgen as sg

NUMERAL = "L-61"
Y_BOW, Y_STERN, HB, DRAFT = -500.0, 470.0, 64.0, 28.0
HD = 108.0                         # altura del casco (apoyo de la cubierta de vuelo)
FD = 112.0                         # cubierta de vuelo
T = 4.0                            # grosor de la cubierta de vuelo
RAMP0, RAMP_H = -280.0, 36.0       # la rampa de despegue empieza en y = RAMP0 y sube RAMP_H hasta la punta
TIP = Y_BOW                        # la punta de la rampa es la roda (la proa sube y se integra en la rampa)
BOW_LEN, FLARE, FINE = 300.0, 0.04, 1.1
FD_END = 422.0                     # la cubierta de vuelo acaba antes que el casco: debajo, la cubierta de popa
AFT_DECK = HD - 26.0               # cubierta de popa (un nivel mas abajo)
NOTCH = (18.0, 372.0)              # hueco del ascensor de popa: semiancho y donde empieza
CUT0, CUT1 = -285.0, -400.0    # a estribor la proa no tiene rampa: corte en diagonal entre estas esloras

def deck(y):
    if y > FD_END - 30: return HD - (HD - AFT_DECK) * min(1.0, (y - (FD_END - 30)) / 30.0)
    return HD

def fd_z(y):                       # altura de la cubierta de vuelo (rampa: arco suave)
    if y >= RAMP0: return FD
    t = (RAMP0 - y) / (RAMP0 - TIP)
    return FD + RAMP_H * (t ** 1.6)

def hull_hw(y):                    # semimanga del casco a la altura de la cubierta (la misma formula que shipgen.hull)
    tb = (y - Y_BOW) / BOW_LEN
    fb = 1.0 if tb >= 1 else max(0.0, math.sin(max(0.0, tb) * math.pi / 2) ** FINE)
    return HB * fb * (1 + FLARE)

def xr(y):                         # borde de babor: la cubierta (y la rampa) es rectangular hasta el final
    return HB + 4

def xl(y):                         # borde de estribor: la mitad de estribor acaba plana con una curva (sin rampa)
    W = HB + 4
    if y >= CUT0: return -W
    a = min(1.0, (CUT0 - y) / (CUT0 - CUT1))
    return -W * math.sqrt(max(0.0, 1 - a * a))

def flight_deck(s, stations=34):
    ys = [FD_END - (FD_END - TIP) * (k / stations) ** 1.25 for k in range(stations + 1)]
    extra = [RAMP0, NOTCH[1]] + [CUT0 + (CUT1 - CUT0) * k / 8 for k in range(9)]
    ys = sorted(set([round(y, 3) for y in ys + extra]), reverse=True)
    nh, ny = NOTCH
    def piece(y0, y1, a0, b0, a1, b1, z0, z1):
        c = (0, (y0 + y1) / 2, (z0 + z1) / 2 - T / 2)
        s.face([(b0, y0, z0), (b1, y1, z1), (a1, y1, z1), (a0, y0, z0)], "fdeck", c, chart="fdeck")
        s.face([(b0, y0, z0 - T), (a0, y0, z0 - T), (a1, y1, z1 - T), (b1, y1, z1 - T)], "under", c, chart="fdeck_under")
    def edge(x0, y0, z0, x1, y1, z1, out, key, h=T):
        s.face([(x0, y0, z0 - h), (x1, y1, z1 - h), (x1, y1, z1), (x0, y0, z0)], "fd_edge", (x0 - out * 20, (y0 + y1) / 2, z0 - 2), chart=key)
    for y0, y1 in zip(ys, ys[1:]):
        if y0 > ny + 0.01:                                # tramo con el hueco del ascensor de popa
            piece(y0, y1, xl(y0), -nh, xl(y1), -nh, FD, FD); piece(y0, y1, nh, xr(y0), nh, xr(y1), FD, FD)
        elif y0 > RAMP0 + 0.01:                           # cubierta plana a todo lo ancho
            piece(y0, y1, xl(y0), xr(y0), xl(y1), xr(y1), FD, FD)
        else:                                             # proa: mitad de babor = rampa; mitad de estribor = plana
            z0, z1 = fd_z(y0), fd_z(y1)
            piece(y0, y1, 0.0, xr(y0), 0.0, xr(y1), z0, z1)
            if xl(y0) < -0.01 or xl(y1) < -0.01:
                piece(y0, y1, xl(y0), 0.0, xl(y1), 0.0, FD, FD)
                s.face([(0, y0, FD), (0, y1, FD), (0, y1, z1), (0, y0, z0)], "fd_edge", (20, (y0 + y1) / 2, FD), chart="ramp_side")   # costado de la rampa
            else:
                edge(0, y0, z0, 0, y1, z1, -1, "ramp_side")
        zr0, zr1 = (fd_z(y0), fd_z(y1)) if y0 <= RAMP0 + 0.01 else (FD, FD)
        edge(xr(y0), y0, zr0, xr(y1), y1, zr1, 1, "fdeck_edge_p")
        if xl(y0) < -0.01:
            edge(xl(y0), y0, FD, xl(y1), y1, FD, -1, "fdeck_edge_s")
        if y0 <= Y_BOW + BOW_LEN + 0.01:                  # proa: el casco se abre hacia arriba hasta los bordes
            b0, b1 = hull_hw(y0), hull_hw(y1)
            s.face([(b0, y0, HD), (b1, y1, HD), (xr(y1), y1, zr1 - T), (xr(y0), y0, zr0 - T)], "hullup", (0, (y0 + y1) / 2, HD - 40), chart="hullup_p")
            def top_s(y):                                 # estribor: hasta la cubierta plana o, sin ella, hasta el borde de la rampa
                return (xl(y), FD - T) if xl(y) < -0.01 or y > RAMP0 else (0.0, fd_z(y) - T)
            (x0, z0_), (x1, z1_) = top_s(y0), top_s(y1)
            s.face([(-b0, y0, HD), (x0, y0, z0_), (x1, y1, z1_), (-b1, y1, HD)], "hullup", (0, (y0 + y1) / 2, HD - 40), chart="hullup_s")
    zt = fd_z(TIP)
    s.face([(0, TIP, HD), (xr(TIP), TIP, zt - T), (0, TIP, zt - T)], "hullup", (0, TIP + 30, HD), chart="hullup_front")
    s.face([(0, TIP, zt - T), (xr(TIP), TIP, zt - T), (xr(TIP), TIP, zt), (0, TIP, zt)], "fd_edge", (0, TIP + 10, zt - 2))
    # canto de popa de la cubierta de vuelo (con el hueco) y del hueco del ascensor
    zf = FD
    for a, b in ((xl(FD_END), -nh), (nh, xr(FD_END))):
        s.face([(a, FD_END, zf - T), (b, FD_END, zf - T), (b, FD_END, zf), (a, FD_END, zf)], "fd_edge", (0, FD_END - 10, zf - 2))
    for x in (-nh, nh):
        s.face([(x, ny, zf - T), (x, FD_END, zf - T), (x, FD_END, zf), (x, ny, zf)], "fd_edge", (0, (ny + FD_END) / 2, zf - 2))
    s.face([(-nh, ny, zf - T), (nh, ny, zf - T), (nh, ny, zf), (-nh, ny, zf)], "fd_edge", (0, ny + 10, zf - 2))
    s.face([(-nh, ny, zf - 14), (nh, ny, zf - 14), (nh, FD_END, zf - 14), (-nh, FD_END, zf - 14)], "elevator", (0, (ny + FD_END) / 2, zf - 30))
    # mamparo de popa del hangar bajo la cubierta de vuelo, sobre la cubierta de popa
    hw = hull_hw(FD_END) - 1
    s.face([(-hw, FD_END - 0.5, AFT_DECK), (hw, FD_END - 0.5, AFT_DECK), (hw, FD_END - 0.5, zf - T), (-hw, FD_END - 0.5, zf - T)], "hangar_back", (0, FD_END - 30, (AFT_DECK + zf) / 2))

def build():
    s = sg.Ship()
    s.hull(Y_BOW, Y_STERN, HB, deck, DRAFT, bow_len=BOW_LEN, stem_rake=0.09, flare=FLARE, transom=0.97, bow_fine=FINE, stations=40)
    flight_deck(s)
    X = -HB + 2                                         # la isla va a estribor (-X), a paño con el costado
    # --- isla: bloque principal
    s.prism(X, -18, -130, 150, FD, FD + 30, "super", inset=0.06, inset_y=0.02, faces_kind={"left": "flush"})
    # puente (con ventanas) y alerones
    s.prism(X + 2, -22, -122, -50, FD + 30, FD + 48, "super", inset=0.06, inset_y=0.05, faces_kind={"front": "bridge_front"})
    s.prism(-26, -14, -118, -108, FD + 40, FD + 46, "super")
    # mastil de proa: torre troncopiramidal, plataforma, radar giratorio y antena
    s.prism(-54, -32, -100, -66, FD + 48, FD + 88, "super", inset=0.35, inset_y=0.35)
    s.obox((-43, -83, FD + 90), (10, 9, 2), "super")
    s.obox((-43, -83, FD + 97), (9, 2.2, 4.5), "dark", pitch=-15)                                  # radar
    s.cylinder((-43, -83, FD + 92), (-43, -83, FD + 132), 1.1, "antenna", seg=5)
    s.obox((-43, -83, FD + 118), (14, 0.7, 0.7), "antenna")
    # cupulas de satelite sobre postes
    for (x, y) in ((-48, -10), (-30, 10), (-48, 32)):
        s.cylinder((x, y, FD + 30), (x, y, FD + 44), 1.6, "super", seg=6)
        s.dome((x, y, FD + 44), 5.5, "radome", seg=10)
    # chimeneas (dos tomas) y mastil de popa
    s.prism(X + 4, -26, 50, 96, FD + 30, FD + 46, "funnel", inset=0.2, inset_y=0.15, faces_kind={"top": "funnel_top"})
    s.prism(-50, -30, 104, 140, FD + 30, FD + 62, "super", inset=0.3, inset_y=0.3)
    s.cylinder((-40, 122, FD + 62), (-40, 122, FD + 98), 1.0, "antenna", seg=5)
    s.obox((-40, 122, FD + 86), (10, 0.6, 0.6), "antenna")
    s.dome((-40, 122, FD + 62), 3.2, "radome", seg=8)
    # grua a proa de la isla
    s.cylinder((-28, -160, FD), (-28, -160, FD + 10), 2.6, "super", seg=8)
    s.obox((-28, -150, FD + 14), (1.6, 14, 1.6), "crane", pitch=28)
    # bandera de España en el mastil de proa
    s.cylinder((-43, -78, FD + 108), (-43, -66, FD + 109), 0.4, "antenna", seg=4)
    for sx, key in ((1, "flag_s"), (-1, "flag_p")):
        x = -43 + sx * 0.15
        s.face([(x, -66, FD + 102), (x, -54, FD + 102), (x, -54, FD + 109), (x, -66, FD + 109)], "flag", (-43 - sx, -60, FD + 105), chart=key)
    return s

PLAIN = {"hull_s", "hull_p", "hullup", "transom"}       # costados sin el detalle de chapas y suciedad
COLOURS = {"hull_s": (172, 175, 173), "hull_p": (172, 175, 173), "transom": (166, 169, 167),   # costados en gris claro
           "fdeck": (74, 76, 78), "elevator": (70, 72, 74), "hangar_back": (78, 80, 82), "under": (96, 99, 100), "fd_edge": (160, 163, 162), "hullup": (168, 171, 169),
           "crane": (210, 200, 60), "crane_top": (210, 200, 60)}

def extra(img, d, charts, density, to_px):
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
        d.rectangle((c["px"], to_px(c, (0, 0, 3.0))[1], c["px"] + c["w"], to_px(c, (0, 0, 0))[1]), fill=(30, 30, 32, 255))
        X = side * HB
        cx, cy = to_px(c, (X, Y_BOW + 0.26 * (Y_STERN - Y_BOW), 62))
        d.text((cx, cy), NUMERAL, fill=(96, 99, 102, 255), font=font(46 * density), anchor="mm")
        ax, ay = to_px(c, (X, Y_BOW + 0.1 * (Y_STERN - Y_BOW), 70)); r = 6 * density
        d.rectangle((ax - r, ay - r * 0.7, ax + r, ay + r * 0.7), fill=(52, 54, 56, 255))
        for yk in range(int(Y_BOW + 380), int(Y_STERN - 60), 46):              # aberturas y portillos
            if rnd.random() < 0.55:
                px, py = to_px(c, (X, yk, 78 + rnd.choice((0, 12)))); d.rectangle((px - 2.5 * density, py - 2 * density, px + 2.5 * density, py + 2 * density), fill=(44, 46, 48, 255))
        for yk in range(int(Y_BOW + 200), int(Y_STERN - 20), 70):              # juntas verticales de bloques
            px, py0 = to_px(c, (X, yk, HD - 4)); _, py1 = to_px(c, (X, yk, 8))
            d.line((px, py0, px, py1), fill=(120, 123, 122, 255), width=max(1, int(density * 0.4)))
    # --- espejo de popa: puerta del dique con lamas
    c = sg.chart(charts, "transom")
    a, b = to_px(c, (-26, Y_STERN, 40)), to_px(c, (26, Y_STERN, 6))
    xa, xb = sorted((a[0], b[0])); ya, yb = sorted((a[1], b[1]))
    d.rectangle((xa, ya, xb, yb), fill=(112, 116, 118, 255), outline=(70, 72, 74, 255))
    for i in range(1, 8):
        yy = ya + (yb - ya) * i / 8; d.line((xa, yy, xb, yy), fill=(84, 88, 90, 255), width=max(1, int(density * 0.8)))
    # --- cubierta de vuelo: franja oscura de despegue a babor (sigue por la rampa), con sus lineas blancas,
    #     linea central discontinua y lineas transversales blancas que cruzan hasta la isla
    t = sg.chart(charts, "fdeck")
    P = lambda x, y: to_px(t, (x, y, fd_z(y)))
    def band(x0, x1, ya, yb, col):
        pts = []
        for y in [ya + (yb - ya) * i / 24 for i in range(25)]: pts.append(P(x0, y))
        for y in [yb + (ya - yb) * i / 24 for i in range(25)]: pts.append(P(x1, y))
        d.polygon(pts, fill=col)
    lw = max(1, int(density * 0.9))
    # franja estrecha y mas oscura de despegue, a babor, hasta el final de la rampa
    band(21, 35, FD_END - 2, TIP + 3, (46, 48, 50, 255))
    # lineas blancas pintadas (como en las fotos): a cada lado de la franja, una linea fina continua; lineas
    # transversales que cruzan la cubierta desde el borde de babor hasta la isla, con un trazo inclinado en su
    # extremo de estribor; y trazos cortos entre ellas en el centro de la cubierta
    for x in (19, 37):
        for y0 in range(int(FD_END - 2), int(TIP + 4), -8):
            d.line((*P(x, y0), *P(x, max(TIP + 4, y0 - 8))), fill=WHITE, width=lw)
    for y0 in range(int(NOTCH[1] - 24), int(RAMP0 + 10), -64):
        d.line((*P(HB, y0), *P(-14, y0)), fill=WHITE, width=lw)
        d.line((*P(-14, y0), *P(-24, y0 - 10)), fill=WHITE, width=lw)
        d.line((*P(6, y0 - 32), *P(-6, y0 - 32)), fill=WHITE, width=lw)
    for y0 in range(int(RAMP0), int(TIP + 30), -64):                         # en la rampa solo las lineas de la franja
        d.line((*P(17, y0), *P(39, y0)), fill=WHITE, width=lw)
    pa, pb = P(12, TIP + 3), P(46, TIP + 12)                                   # barra amarilla al final de la pista (babor)
    d.rectangle((min(pa[0], pb[0]), min(pa[1], pb[1]), max(pa[0], pb[0]), max(pa[1], pb[1])), fill=YEL)
    # contorno amarillo del hueco del ascensor de popa
    a, b = P(-NOTCH[0] - 1, NOTCH[1] - 1), P(NOTCH[0] + 1, FD_END)
    d.rectangle((min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1])), outline=YEL, width=max(1, int(density)))
    for key in ("flag_s", "flag_p"):
        c = next((c for c in charts if c["key"] == key), None)
        if c is None: continue
        x0, y0, w, h = c["px"], c["py"], c["w"], c["h"]
        d.rectangle((x0 - 1, y0 - 1, x0 + w + 1, y0 + h + 1), fill=(198, 11, 30, 255))
        d.rectangle((x0 - 1, y0 + h * 0.25, x0 + w + 1, y0 + h * 0.75), fill=(255, 196, 0, 255))
