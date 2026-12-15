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
    N = 14                                                 # proa roma y redondeada (semielipsoide corto): anillos
    for k in range(N + 1):                                 # repartidos por angulo, muy juntos en la punta
        a = 1 - math.cos(math.pi / 2 * k / N); y = Y_BOW + 34 * a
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
    # mastiles: tubos lisos de distinta altura (periscopios y antenas izables), con la cabeza algo mas gruesa
    zb = top + SH
    def tube(x, y, h, r, head=None):
        s.cylinder((x, y, zb), (x, y, zb + h), r, "mast", seg=8)
        if head: s.cylinder((x, y, zb + h), (x, y, zb + h + head[1]), head[0], "mast", seg=8)
    tube(0.0, SY0 + 14, 19.0, 0.75, (0.95, 2.2))           # periscopio de ataque (lleva la bandera)
    tube(0.0, SY0 + 21, 14.0, 0.9, (1.15, 2.6))            # periscopio optronico
    tube(-1.6, SY0 + 29, 10.0, 0.7, (0.9, 1.6))            # antena de comunicaciones
    tube(1.6, SY0 + 35, 7.0, 0.95)                          # snorkel
    s.obox((1.6, SY0 + 35, zb + 7.8), (1.5, 1.2, 0.9), "mast")
    tube(-1.4, SY0 + 41, 5.0, 0.6, (0.75, 1.2))            # radar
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
    yf0, yf1 = 166.0, 196.0                              # timones grandes, pegados a la helice
    TIP_R = 30.0                                          # radio de la punta de los timones (11,68 m de envergadura)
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
        span = TIP_R - r_at(yf1)                          # 11,68 m de punta a punta (mas que el diametro del casco)
        dx, dz = d
        for off in (-0.8, 0.8):                            # dos caras separadas (grosor)
            ox, oz = (off, 0) if dz else (0, off)
            r0, r1 = r_at(yf0), r_at(yf1)
            p0 = (dx * r0 * 0.75 + ox, yf0, AXIS + dz * r0 * 0.75 + oz); p1 = (dx * r1 * 0.75 + ox, yf1, AXIS + dz * r1 * 0.75 + oz)   # raiz metida en el casco
            p2 = (dx * (r1 + span) + ox, yf1 + 1, AXIS + dz * (r1 + span) + oz); p3 = (dx * (r1 + span) + ox, yf0 + 12, AXIS + dz * (r1 + span) + oz)
            s.face([p0, p1, p2, p3], "fin", (-dx * 50 + ox * 30, (yf0 + yf1) / 2, AXIS - dz * 50 + oz * 30))
    # --- helice de siete palas sobre el hueso de la helice
    n0 = len(s.faces)
    s.cylinder((0, Y_TAIL - 1, AXIS), (0, PROP_Y + 3, AXIS), 2.4, "prop", seg=8)
    # palas en cimitarra: el eje de cada pala se curva hacia atras (sesgo) a medida que se aleja del cubo; la pala
    # es ancha en el centro y afilada en la punta, con paso (borde de ataque adelantado)
    r0, r1, NS = 2.2, 9.5, 6
    for k in range(7):
        a0 = 2 * math.pi * k / 7
        st = []
        for i in range(NS + 1):
            u = i / NS; r = r0 + (r1 - r0) * u
            phi = a0 + 0.75 * u ** 1.6                          # sesgo creciente hacia la punta
            w = 3.4 * math.sin(math.pi * (0.18 + 0.72 * u)) * (1 - 0.55 * u) + 0.25   # ancho de la pala
            tp = 0.65                                             # angulo de paso (rad)
            c, sn = math.cos(phi), math.sin(phi); T = (-sn, c)
            def pt(off):
                return (r * c + off * math.cos(tp) * T[0], PROP_Y + off * math.sin(tp), AXIS + r * sn + off * math.cos(tp) * T[1])
            st.append((pt(-w / 2), pt(w / 2)))
        for (a1, b1), (a2, b2) in zip(st, st[1:]):
            for sgn in (1, -1):
                Q = [a1, b1, b2, a2] if sgn > 0 else [a1, a2, b2, b1]
                s.face(Q, "prop", (0, PROP_Y - 4 * sgn, AXIS))
                s.faces[-1]["bone_name"] = "Bone_Prop"
    return s

COLOURS = {"hull_sub": (44, 46, 49), "sail": (42, 44, 47), "sail_s": (42, 44, 47), "sail_p": (42, 44, 47), "sail_top": (50, 52, 55), "flank": (24, 25, 27), "flank_top": (24, 25, 27),
           "fin": (40, 42, 45), "mast": (22, 22, 24), "mast_top": (22, 22, 24), "prop": (58, 60, 62), "prop_top": (58, 60, 62)}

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
    # aberturas de inundacion: hileras de ranuras oscuras en la parte alta de los costados, por tramos
    SLOT = (12, 12, 13, 255)
    for key, X in (("sub_xp", R), ("sub_xn", -R)):
        c = next((c for c in charts if c["key"] == key), None)
        if c is None: continue
        for ya, yb in ((-176, -100), (-10, 60), (96, 150)):
            for y in range(ya, yb, 5):
                for zz in (AXIS + R * 0.62, AXIS + R * 0.50):
                    p, q = to_px(c, (X, y, zz + 0.9)), to_px(c, (X, y + 2.6, zz - 0.9))
                    d.rectangle((min(p[0], q[0]), min(p[1], q[1]), max(p[0], q[0]), max(p[1], q[1])), fill=SLOT)
        # tubos lanzatorpedos: tres compuertas por banda en la proa, en dos alturas
        for y, zz in ((Y_BOW + 13, AXIS + 3.5), (Y_BOW + 13, AXIS - 4.5), (Y_BOW + 19, AXIS - 0.5)):
            p, q = to_px(c, (X, y - 3.4, zz + 1.9)), to_px(c, (X, y + 3.4, zz - 1.9))
            d.ellipse((min(p[0], q[0]), min(p[1], q[1]), max(p[0], q[0]), max(p[1], q[1])), fill=(14, 14, 15, 255), outline=(70, 71, 73, 255))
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
