"""S-81 Isaac Peral (clase S-80 Plus), para tools/shipgen.py.

Sistema del generador: Z arriba, proa hacia -Y (estribor = -X). La plantilla (Scorpene) tiene Y arriba, la eslora en
Z y la proa hacia +Z; el eje del casco esta a ~72 de altura y la helice (hueso Bone_Prop) en z = -210. El paso a la
plantilla (x, y, z) -> (x, z, -y) lo hace tools/repaint_units.py.

Casco de revolucion (80,8 m de eslora, 7,3 m de diametro: relacion ~11), proa redondeada, popa conica; vela a un
tercio de la eslora con los mastiles; timones en cruz y helice de siete palas atada al hueso de la helice para que gire.
"""
import math
from PIL import ImageFont
import shipgen as sg

AXIS = 72.0                       # altura del eje del casco (la de la plantilla)
R = 20.0                          # radio del casco
Y_BOW, Y_TAIL = -207.0, 204.0     # proa y extremo de la popa conica
PROP_Y = 209.0                    # helice (sobre el hueso de la plantilla)

def profile():
    pts = []
    for k in range(9):                                     # proa roma y redondeada (semielipsoide corto)
        a = k / 8; y = Y_BOW + 34 * a
        pts.append((y, R * (1 - (1 - a) ** 2.2) ** 0.5))
    pts += [(-120.0, R), (0.0, R), (130.0, R)]             # cuerpo cilindrico
    for k in range(1, 7):                                  # popa: se estrecha rapido al final
        a = k / 6; y = 130 + (Y_TAIL - 130) * a
        pts.append((y, R * (1 - a ** 1.6) + 2.5 * a))
    return pts

def build():
    s = sg.Ship()
    s.lathe(profile(), AXIS, "hull_sub", seg=20, flat_top=0.80)          # por encima casi plano, con una ligera curva
    top = AXIS + R * 0.88
    # --- vela: a un 38 % de la eslora desde la proa, baja y algo larga; frente redondeado y laterales casi verticales
    SY0, SY1, SH = -82.0, -22.0, 20.0                     # proa y popa de la vela, altura sobre el lomo
    # planta redondeada: frente semicircular y popa redondeada (mas estrecha)
    RS, RR = 5.8, 4.2
    foot = [(RS * math.cos(math.pi + math.pi * k / 8), SY0 + RS + RS * math.sin(math.pi + math.pi * k / 8)) for k in range(9)]
    foot += [(RS, SY1 - 16)]
    foot += [(RR * math.cos(math.pi * k / 8), SY1 - RR + RR * math.sin(math.pi * k / 8) * 0.9) for k in range(9)]
    foot += [(-RS, SY1 - 16)]
    s.poly_prism(foot, top - 3, top + SH - 2.4, "sail", shrink=0.03, top_kind="sail_top")
    # borde superior redondeado: remate biselado
    s.poly_prism([(x * 0.97, y) for x, y in foot], top + SH - 2.4, top + SH, "sail", shrink=0.30, top_kind="sail_top")
    # carenado delantero: baja en curva desde el frente de la vela y termina en punta sobre la cubierta
    zd = top - 1.0; n = 7
    st = []
    for k in range(n + 1):
        a = k / n                                         # 0 = pegado a la vela, 1 = punta
        y = SY0 + 1.5 - 20.0 * a
        w = RS * 0.95 * (1 - a) ** 0.8
        h = (SH * 0.62) * (1 - a) ** 1.7
        st.append((y, w, h))
    for (y0, w0, h0), (y1, w1, h1) in zip(st, st[1:]):
        for sx in (1, -1):
            P = [(sx * w0, y0, zd), (sx * w1, y1, zd), (0, y1, zd + h1), (0, y0, zd + h0)]
            if w1 < 1e-3 and h1 < 1e-3: P = [P[0], P[1], P[3]]
            s.face(P, "sail", (0, (y0 + y1) / 2, zd + 0.1))
    # mastiles: dos de celosia (tres montantes con travesaños) y dos solidos
    zb = top + SH
    def lattice(x, y, h, w=1.1):
        pts = [(x - w, y - w * 0.6), (x + w, y - w * 0.6), (x, y + w)]
        for px, py in pts:
            s.cylinder((px, py, zb), (px, py, zb + h), 0.22, "mast", seg=4)
        for k in range(1, int(h / 2.5)):
            s.obox((x, y - w * 0.1, zb + k * 2.5), (w, w * 0.8, 0.15), "mast")
        s.cylinder((x, y, zb + h), (x, y, zb + h + 3), 0.25, "mast", seg=4)
    lattice(0.0, SY0 + 14, 18); lattice(0.0, SY0 + 22, 13, 0.9)
    s.cylinder((-1.6, SY0 + 30, zb), (-1.6, SY0 + 30, zb + 9), 0.8, "mast", seg=6)
    s.cylinder((1.6, SY0 + 36, zb), (1.6, SY0 + 36, zb + 6), 0.9, "mast", seg=6)
    s.obox((1.6, SY0 + 36, zb + 7), (1.6, 1.2, 1.0), "mast")
    # --- timones de la vela (horizontales, a dos tercios de la altura y en la parte delantera)
    for sx in (1, -1):
        zt = top + SH * 0.5                               # a media altura, grandes: casi hasta el ancho del casco
        p0, p1 = (sx * 5.7, SY0 + 5, zt), (sx * 5.7, SY0 + 17, zt)
        p2, p3 = (sx * 19.5, SY0 + 14, zt), (sx * 19.5, SY0 + 8, zt)
        s.face([p0, p1, p2, p3], "fin", (sx * 10, SY0 + 8, zt - 5)); s.face([p0, p3, p2, p1], "fin", (sx * 10, SY0 + 8, zt + 5))
    # marcas blancas verticales en los costados (proa y centro, como en el perfil)
    # --- carenado del sonar lateral (largo y bajo, a cada banda)
    for sx in (1, -1):
        x0 = sx * R * 0.93; zc = AXIS - R * 0.35
        s.obox((x0 + sx * 0.6, 20, zc), (1.0, 85, 1.6), "flank")
    # --- bandera de España en el periscopio alto de la vela
    xp, yp, zp = 0.0, SY0 + 14, top + SH + 19
    for sx, key in ((1, "flag_s"), (-1, "flag_p")):
        x = xp + sx * 0.12                              # una sola bandera: dos caras pegadas, una por banda
        s.face([(x, yp + 1.6, zp - 4.2), (x, yp + 8.6, zp - 4.2), (x, yp + 8.6, zp), (x, yp + 1.6, zp)], "flag", (xp - sx, yp + 4, zp - 2), chart=key)
    # --- timones en cruz (vertical arriba y abajo, horizontales a cada banda)
    yf0, yf1 = 178.0, 196.0                              # cuerda corta, pegados a la helice
    def fin(p_root0, p_root1, p_tip1, p_tip0):
        c = tuple((a + b) / 2 for a, b in zip(p_root0, p_tip1))
        n = len(s.faces)
        s.face([p_root0, p_root1, p_tip1, p_tip0], "fin", (c[0] + 0.01, c[1], c[2] + 0.01))
        s.face([p_root0, p_tip0, p_tip1, p_root1], "fin", (c[0] - 0.01, c[1], c[2] - 0.01))
    def r_at(y):
        for (ya, ra), (yb, rb) in zip(profile(), profile()[1:]):
            if ya <= y <= yb: return ra + (rb - ra) * (y - ya) / (yb - ya)
        return 2.0
    for d in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        span = 11.0 if d[1] > 0 else (7.0 if d[1] < 0 else 7.5)         # pequeños: el superior ~0,3 del diametro
        dx, dz = d
        for off in (-0.8, 0.8):                            # dos caras separadas (grosor)
            ox, oz = (off, 0) if dz else (0, off)
            r0, r1 = r_at(yf0), r_at(yf1)
            p0 = (dx * r0 + ox, yf0, AXIS + dz * r0 + oz); p1 = (dx * r1 + ox, yf1, AXIS + dz * r1 + oz)
            p2 = (dx * (r1 + span) + ox, yf1 + 2, AXIS + dz * (r1 + span) + oz); p3 = (dx * (r0 + span * 0.85) + ox, yf0 + 7, AXIS + dz * (r0 + span * 0.75) + oz)
            s.face([p0, p1, p2, p3], "fin", (-dx * 50 + ox * 30, (yf0 + yf1) / 2, AXIS - dz * 50 + oz * 30))
    # --- helice de siete palas sobre el hueso de la helice
    n0 = len(s.faces)
    s.cylinder((0, Y_TAIL - 1, AXIS), (0, PROP_Y + 3, AXIS), 2.4, "prop", seg=8)
    # palas: planchas radiales ligeramente inclinadas
    for k in range(7):
        a = 2 * math.pi * k / 7; ca, sa = math.cos(a), math.sin(a)
        ta = (-sa, ca)                                     # tangente
        r0, r1, w = 2.2, 9.0, 2.2
        P = lambda r, t, y: (r * ca + t * ta[0], y, AXIS + r * sa + t * ta[1])
        for sgn in (1, -1):
            s.face([P(r0, -w * 0.6, PROP_Y - 0.6 * sgn), P(r1, -w, PROP_Y + 0.4 * sgn), P(r1, w, PROP_Y + 0.4 * sgn), P(r0, w * 0.6, PROP_Y - 0.6 * sgn)],
                   "prop", (0, PROP_Y - 3 * sgn, AXIS))
            s.faces[-1]["bone_name"] = "Bone_Prop"
    return s

COLOURS = {"hull_sub": (30, 31, 33), "sail": (30, 31, 33), "sail_s": (30, 31, 33), "sail_p": (30, 31, 33), "sail_top": (27, 28, 30), "flank": (24, 25, 27), "flank_top": (24, 25, 27),
           "fin": (28, 29, 31), "mast": (22, 22, 24), "mast_top": (22, 22, 24), "prop": (58, 60, 62), "prop_top": (58, 60, 62)}

def extra(img, d, charts, density, to_px):
    SEAM = (60, 61, 63, 255)
    lw = max(1, int(density * 0.45))
    # juntas de las placas: una linea longitudinal en cada costado y cortes transversales cada cierto trecho
    for key, X in (("sub_xp", R), ("sub_xn", -R)):
        c = next((c for c in charts if c["key"] == key), None)
        if c is None: continue
        za = AXIS + R * 0.30
        d.line((*to_px(c, (X, Y_BOW + 30, za)), *to_px(c, (X, 150, za))), fill=SEAM, width=lw)
        for y in range(-150, 150, 34):
            d.line((*to_px(c, (X, y, AXIS - R * 0.2)), *to_px(c, (X, y, AXIS + R * 0.75))), fill=SEAM, width=lw)
    c = next((c for c in charts if c["key"] == "sub_top"), None)
    if c is not None:
        for y in range(-150, 150, 34):
            d.line((*to_px(c, (-R, y, AXIS + R)), *to_px(c, (R, y, AXIS + R))), fill=SEAM, width=lw)
    WHITE = (205, 205, 200, 255)
    for key, X in (("sub_xp", R), ("sub_xn", -R)):
        c = next((c for c in charts if c["key"] == key), None)
        if c is None: continue
        for y in (Y_BOW + 26, 55.0):
            d.line((*to_px(c, (X, y, AXIS - R * 0.05)), *to_px(c, (X, y, AXIS + R * 0.55))), fill=WHITE, width=max(1, int(density * 0.7)))
    for c in charts:                                       # marca roja en el timon superior
        for f in c["faces"]:
            if f["kind"] == "fin" and abs(f["n"][0]) > 0.9 and min(p[2] for p in f["pts"]) > AXIS + 4:
                xs = [to_px(c, p)[0] for p in f["pts"]]; ys = [to_px(c, p)[1] for p in f["pts"]]
                cx, cy = sum(xs) / len(xs), min(ys) + (max(ys) - min(ys)) * 0.25
                d.rectangle((cx - 2.2 * density, cy - 0.6 * density, cx + 2.2 * density, cy + 0.6 * density), fill=(190, 30, 30, 255))
    for key in ("flag_s", "flag_p"):
        c = next((c for c in charts if c["key"] == key), None)
        if c is None: continue
        x0, y0, w, h = c["px"], c["py"], c["w"], c["h"]
        d.rectangle((x0 - 1, y0 - 1, x0 + w + 1, y0 + h + 1), fill=(198, 11, 30, 255))
        d.rectangle((x0 - 1, y0 + h * 0.25, x0 + w + 1, y0 + h * 0.75), fill=(255, 196, 0, 255))
