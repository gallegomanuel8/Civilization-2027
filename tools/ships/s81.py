"""S-81 Isaac Peral (clase S-80 Plus), para tools/shipgen.py.

Sistema del generador: Z arriba, proa hacia -Y, babor = +X, estribor = -X. La plantilla (Scorpene) tiene Y arriba, la eslora
en Z y la proa hacia +Z; el eje del casco esta a 72 de altura y la helice gira con el hueso Bone_Prop. El paso a la
plantilla lo hace tools/repaint_units.py.

Las posiciones se dan en metros: m desde el extremo de popa (0 = cubo de la helice, 80,81 = proa) y z desde el eje del
casco. Salen de los perfiles a escala de El Mundo y La Vanguardia y cuadran con los datos de la Armada: 80,81 m de eslora,
11,68 m de envergadura de los timones y 7,3 m de diametro del casco resistente.
"""
import math, random
from PIL import Image, ImageDraw, ImageFont
import shipgen as sg

AXIS = 72.0                       # altura del eje del casco (la de la plantilla)
U = 419.0 / 80.81                 # unidades por metro
Y0 = 212.0
def Y(m): return Y0 - m * U
def Q(x, m, z): return (x * U, Y(m), AXIS + z * U)
PROP = 0.6                        # plano de la helice (m)

# perfil del casco (m, altura del lomo, fondo): el lomo lleva encima la cubierta, asi que el casco es mas alto que ancho
PERFIL = ((1.0, .42, -.47), (2.5, .90, -.94), (4.0, 1.37, -1.40), (6.9, 2.35, -2.26), (9.9, 3.38, -2.97), (12.9, 4.07, -3.35), (15.8, 4.42, -3.57), (18.8, 4.62, -3.65), (30.0, 4.62, -3.65), (46.0, 4.62, -3.65),
          (58.0, 4.62, -3.65), (65.1, 4.60, -3.65), (68.5, 4.50, -3.65), (72.4, 4.20, -3.63), (75.4, 3.74, -3.53), (77.4, 3.22, -3.28), (78.8, 2.66, -2.88), (79.8, 2.00, -2.22), (80.45, 1.18, -1.36), (80.74, .55, -.65), (80.81, 0, 0))
ALTO = ((0, 1), (.30, .945), (.52, .83), (.72, .665), (.88, .48), (.965, .27), (1, 0))      # mitad alta de la seccion: hombros de la cubierta (altura, semimanga)

def interp(P, m, k):
    for a, b in zip(P, P[1:]):
        if m <= b[0]: return a[k] + (b[k] - a[k]) * max(0.0, (m - a[0]) / (b[0] - a[0]))
    return P[-1][k]
def suave(a, b, v): k = min(1.0, max(0.0, (v - a) / (b - a))); return k * k * (3 - 2 * k)

def anillo(m):
    """Medio contorno de la seccion a m metros, de la quilla al lomo: lista de (semimanga, z)."""
    t, f = interp(PERFIL, m, 1), -interp(PERFIL, m, 2); w = min(3.65, f); P = []
    for k in range(7): a = math.pi / 2 * k / 6; P.append((w * math.sin(a), -f * math.cos(a)))
    s = suave(4, 16, m) * (1 - suave(70, 79, m))               # en las puntas, la seccion vuelve a ser redonda
    for h, q in ALTO[1:]: P.append((w * (q * s + math.sqrt(1 - h * h) * (1 - s)), t * h))
    return P

def casco(s):
    R = [(m, anillo(m)) for m, *_ in PERFIL]
    for (ma, A), (mb, B) in zip(R, R[1:]):
        for sx in (1, -1):
            for i in range(len(A) - 1):
                P = [Q(sx * A[i][0], ma, A[i][1]), Q(sx * A[i + 1][0], ma, A[i + 1][1]), Q(sx * B[i + 1][0], mb, B[i + 1][1]), Q(sx * B[i][0], mb, B[i][1])]
                P = [p for k, p in enumerate(P) if math.dist(p, P[k - 1]) > 1e-3]
                key = "sub_top" if i >= 9 else "sub_bot" if i < 2 else "sub_xp" if sx > 0 else "sub_xn"
                if ma > 77: key = "nariz"
                if len(P) >= 3: s.face(P, "collar" if mb < 2.6 else "hull_sub", Q(0, (ma + mb) / 2, 0), chart="collar" if mb < 2.6 else key)
    a = R[0][1]; s.face([Q(x, 1.0, z) for x, z in a] + [Q(-x, 1.0, z) for x, z in a[::-1][1:-1]], "hull_sub", Q(0, 5, 0))

# ----------------------------------------------------------------------------- vela
# altura, canto de popa, semiancho y cuanto se adelanta la proa respecto a m = 55,65: abajo se alarga y hace el carenado
VELA = ((4.0, 45.85, 1.78, 5.6), (4.5, 45.9, 1.62, 4.3), (4.95, 45.95, 1.53, 3.2), (5.5, 46.0, 1.45, 2.35), (6.2, 46.1, 1.36, 1.75), (7.0, 46.2, 1.28, 1.52), (8.4, 46.35, 1.16, 1.50), (9.30, 46.45, 1.07, 1.45))
def techo(m): return 9.30 + .66 * suave(46.4, 51.5, m) - .22 * suave(55.8, 57.1, m)          # el techo sube hacia proa y se redondea
def planta(m0, w, av, n=8):
    """Contorno de la vela: proa redonda y popa afinada."""
    P = [(w * math.sin(a), 55.65 + av * math.cos(a)) for a in (math.pi / 2 * k / n for k in range(n + 1))] + [(w * .97, 53.0), (w * .84, 50.2), (w * .64, 48.0), (w * .46, m0 + .5), (w * .30, m0)]
    return P + [(-x, m) for x, m in P[::-1][:-1]]

def vela(s):
    C = [[Q(x, m, z) for x, m in planta(a, w, av)] for z, a, w, av in VELA]; c = Q(0, 52, 6); n = len(C[0]); hom = planta(*VELA[-1][1:])
    C.append([Q(x, m, max(9.31, techo(m) - .42)) for x, m in hom]); C.append([Q(x * .90, 52 + (m - 52) * .985, techo(m) - .13) for x, m in hom]); C.append([Q(x * .62, 52 + (m - 52) * .94, techo(m)) for x, m in hom])
    for A, B in zip(C, C[1:]):
        for i in range(n):
            j = (i + 1) % n
            if math.dist(A[i], B[i]) + math.dist(A[j], B[j]) > .05: s.face([A[i], A[j], B[j], B[i]], "sail", c, chart="vela_p" if A[i][0] + A[j][0] > 0 else "vela_s")
    T = C[-1]; k = n // 2
    for i in range(k): s.face([T[i], T[i + 1], T[(n - i - 1) % n], T[(n - i) % n]] if i else [T[0], T[1], T[n - 1]], "sail_top", Q(0, 52, 5), chart="vela_top")
    # aleta horizontal en el canto alto de popa, pestaña de la escotilla del puente y barandilla de mano
    P = [(-.75, 47.2), (.75, 47.2), (.95, 45.5), (-.95, 45.5)]
    for z, d in ((9.36, -3), (9.28, 3)): s.face([Q(x, m, z) for x, m in P], "fin", Q(0, 46.4, 9.3 + d))
    for a, b in zip(P, P[1:] + P[:1]): s.face([Q(*a, 9.28), Q(*b, 9.28), Q(*b, 9.36), Q(*a, 9.36)], "fin", Q(0, 46.4, 9.32))

def mastiles(s):
    """Mastiles izados, pintados de camuflaje claro, con sus cabezas, y la bandera en su asta sobre el puente."""
    def tubo(m, x, g, z0, z1, kind="mast", seg=10): s.cylinder(Q(x, m, z0), Q(x, m, z1), g * U, kind, seg=seg)
    tubo(49.1, 0, .46, 9.2, 13.05); s.obox(Q(0, 49.15, 13.2), (.46 * U, .66 * U, .17 * U), "cabeza")                             # snorkel
    tubo(50.35, .25, .30, 9.3, 12.65); tubo(50.35, .25, .17, 12.65, 13.5, "cabeza", 6); s.obox(Q(.25, 50.35, 13.75), (.16 * U, .58 * U, .17 * U), "cabeza", yaw=20)      # radar
    tubo(51.4, -.25, .30, 9.5, 13.9); tubo(51.4, -.25, .36, 13.9, 14.0, "cabeza"); tubo(51.4, -.25, .27, 14.0, 14.9)                  # comunicaciones
    tubo(52.75, .10, .38, 9.6, 14.0); s.obox(Q(.10, 52.75, 14.1), (.40 * U, .52 * U, .13 * U), "cabeza"); tubo(52.55, .10, .16, 14.2, 16.4, seg=6); tubo(53.0, .10, .10, 14.2, 15.4, seg=5)    # optronico
    xa, m = 0.0, 55.0; s.cylinder(Q(xa, m, 9.8), Q(xa, m, 12.7), .07 * U, "cabeza", seg=5)                                          # asta y bandera
    for sx, key in ((1, "flag_s"), (-1, "flag_p")):
        x = sx * .02; s.face([Q(x, m - .06, 11.45), Q(x, m - 1.55, 11.45), Q(x, m - 1.55, 12.6), Q(x, m - .06, 12.6)], "flag", Q(-sx, m - .9, 12), chart=key)

def ala(s, R, T, g, dir, kind="fin"):
    """Timon: raiz R = (m0, m1) y punta T = (m0, m1, distancia); g = semigrueso en la raiz. dir(u, v) -> (x, z) en metros."""
    def per(m0, m1, d, g):                                       # perfil fusiforme: borde de ataque, grueso maximo y borde de salida
        L = m1 - m0; return [(m1, d, 0), (m1 - .22 * L, d, g), (m1 - .60 * L, d, g * .8), (m0, d, .02), (m1 - .60 * L, d, -g * .8), (m1 - .22 * L, d, -g)]
    P = lambda e: (lambda x, z: Q(x, e[0], z))(*dir(e[1], e[2]))
    A, B = [P(e) for e in per(R[0], R[1], R[2], g)], [P(e) for e in per(T[0], T[1], T[2], g * .6)]; c = tuple(sum(p[i] for p in A + B) / 12 for i in range(3))
    for k in range(6): s.face([A[k], A[(k + 1) % 6], B[(k + 1) % 6], B[k]], kind, c)
    s.face(B, kind, c)

def popa(s):
    """Timones y sonar remolcado."""
    def timon(R, T, g, f, key):                                     # plano con su alerón movil a popa, mas claro
        ala(s, (R[0] + 1.35, R[1], R[2]), (T[0] + 1.0, T[1], T[2]), g, f)
        F = ((R[0], R[2] + .45, .02), (R[0] + 1.35, R[2], g * .72), (T[0] + 1.0, T[2], g * .45), (T[0], T[2], .02))      # (m, distancia, semigrueso)
        a, b = [[(lambda p: Q(p[0], m, p[1]))(f(d, k * e)) for m, d, e in F] for k in (1, -1)]
        c = tuple(sum(p[i] for p in a + b) / 8 for i in range(3)); s.face(a, "aleron", c, chart=key + "a"); s.face(b, "aleron", c, chart=key + "b"); s.face([a[2], a[3], b[3], b[2]], "aleron", c)
    for sx in (1, -1): timon((2.5, 7.1, .6), (2.7, 5.9, 5.84), .30, lambda d, g, sx=sx: (sx * d, g), "plano%d" % sx)
    ala(s, (3.3, 7.3, 1.2), (3.4, 6.5, 6.2), .30, lambda d, g: (g, d), "timon"); ala(s, (3.3, 7.3, .9), (3.4, 7.0, 3.85), .30, lambda d, g: (g, -d), "timon")
    # carenado del sonar remolcado sobre el timon, tubo de salida a popa y cable hasta el lomo
    G = [(7.1, .05), (6.9, .24), (6.2, .36), (5.2, .34), (4.5, .16)]; an = lambda m, g: [Q(g * math.cos(a), m, 6.5 + g * math.sin(a)) for a in (2 * math.pi * k / 8 for k in range(8))]
    for (a, ga), (b, gb) in zip(G, G[1:]):
        A, B = an(a, ga), an(b, gb)
        for k in range(8): s.face([A[k], A[(k + 1) % 8], B[(k + 1) % 8], B[k]], "fin", Q(0, (a + b) / 2, 6.5))
    s.cylinder(Q(0, 4.7, 6.5), Q(0, 2.3, 6.55), .11 * U, "fin", seg=6); s.cylinder(Q(0, 2.5, 6.55), Q(0, 2.2, 6.55), .17 * U, "fin", seg=6)
    s.cylinder(Q(0, 6.9, 6.4), Q(0, 11.9, 4.35), .09 * U, "cabeza", seg=5); s.prism(-.32 * U, .32 * U, Y(14.3), Y(11.5), AXIS + 3.5 * U, AXIS + 4.62 * U, "fin", inset=.35, inset_y=.4)

def build():
    s = sg.Ship(); casco(s); vela(s); mastiles(s); popa(s)
    for sx in (1, -1): ala(s, (54.4, 57.0, .9), (54.9, 56.5, 4.15), .19, lambda d, g, sx=sx: (sx * d, 7.6 + g), "fin")             # timones de la vela
    # sonar de costado: carenado largo y grueso a cada banda, por debajo del eje, con las puntas redondeadas
    for sx in (1, -1):
        G = [(29.2, .12), (29.6, .62), (30.4, .92), (31.6, 1.0), (45, 1.0), (61.6, 1.0), (62.8, .92), (63.5, .64), (63.8, .15)]
        sec = lambda m, k: [Q(sx * x, m, z) for x, z in ((3.50, -1.1 + 1.0 * k), (3.46 + .50 * k, -1.1 + .85 * k), (3.46 + .72 * k, -1.1 + .35 * k), (3.42 + .70 * k, -1.1 - .45 * k), (3.28 + .50 * k, -1.1 - .95 * k), (2.95, -1.1 - 1.2 * k))]
        for (a, ka), (b, kb) in zip(G, G[1:]):
            A, B = sec(a, ka), sec(b, kb)
            for i in range(5): s.face([A[i], A[i + 1], B[i + 1], B[i]], "flank", Q(sx * 2.4, (a + b) / 2, -1.1), chart="flanco_%d" % sx)
        for (m, k), d in ((G[0], 1), (G[-1], -1)): s.face(sec(m, k), "flank", Q(sx * 3, m + d * 3, -1.1))
    for m in (24.3, 44.6, 62.9): s.cylinder(Q(.0, m, 4.5), Q(.0, m, 5.0), .17 * U, "cabeza", seg=8); s.dome(Q(.0, m, 5.0), .17 * U, "cabeza", seg=8, rings=2)   # hidrofonos del lomo
    helice(s)
    return s

def helice(s):
    """Helice de siete palas en cimitarra, sobre el hueso de la helice."""
    y = Y(PROP); s.cylinder(Q(0, 1.1, 0), Q(0, .0, 0), .42 * U, "prop", seg=8); r0, r1, NS = 2.0, 1.8 * U, 6
    for k in range(7):
        st = []
        for i in range(NS + 1):
            u = i / NS; r = r0 + (r1 - r0) * u; phi = 2 * math.pi * k / 7 + .75 * u ** 1.6; w = 4.9 * math.sin(math.pi * (.18 + .72 * u)) * (1 - .55 * u) + .3; c, sn = math.cos(phi), math.sin(phi)
            p = lambda o: (r * c - o * math.cos(.65) * sn, y + o * math.sin(.65), AXIS + r * sn + o * math.cos(.65) * c); st.append((p(-w / 2), p(w / 2)))
        for (a1, b1), (a2, b2) in zip(st, st[1:]):
            for g, P in ((1, [a1, b1, b2, a2]), (-1, [a1, a2, b2, b1])): s.face(P, "prop", (0, y - 4 * g, AXIS)); s.faces[-1]["bone_name"] = "Bone_Prop"

PLAIN, GRIME = set(), 0.8
COLOURS = {"hull_sub": (46, 46, 47), "sail": (44, 45, 47), "sail_top": (50, 51, 53), "flank": (60, 57, 54), "fin": (42, 43, 45), "timon": (42, 43, 45), "aleron": (66, 68, 70), "collar": (66, 68, 70), "mast": (172, 163, 148), "cabeza": (34, 35, 37), "cabeza_top": (34, 35, 37),
           "fin_top": (42, 43, 45), "prop": (168, 134, 72)}

def extra(img, d, charts, density, to_px):
    """Se pinta a tres veces el tamaño y se reduce: juntas y marcas limpias, sin dientes."""
    K = 3; lona = img.convert("RGB").resize((img.width * K, img.height * K), Image.NEAREST)
    pinta(ImageDraw.Draw(lona), charts, density * K, lambda c, p: tuple(v * K for v in to_px(c, p)), K); img.paste(lona.resize(img.size, Image.BOX))

def pinta(d, charts, density, to_px, K):
    JUNTA, SUAVE, BL, AM, NEG = (25, 25, 26, 255), (62, 62, 63, 255), (196, 197, 192, 255), (190, 150, 70, 255), (14, 14, 15, 255); u = U * density; lw = max(2, round(.045 * u))
    ch = {c["key"]: c for c in charts if isinstance(c["key"], str)}; font = lambda h: ImageFont.truetype(sg.FONT, max(6, int(h * u)))
    def alto(m, h): return interp(PERFIL, m, 1) * h
    # --- casco: junta larga de la cubierta con su escalon, cuadernas, marcas de calado y portas
    for key, sx in (("sub_xp", 1), ("sub_xn", -1)):
        c = ch[key]; q = lambda m, z: to_px(c, Q(sx * 3.6, m, z))
        d.line([q(m, .34 * interp(PERFIL, m, 1)) for m in (9, 11, 14, 18, 30, 45, 60.5)] + [q(60.5, 1.95), q(75, 1.75)], fill=JUNTA, width=lw + 1)
        d.line([q(m, 3.2 * interp(PERFIL, m, 1) / 4.62) for m in (12, 20, 40, 60, 70, 76)], fill=JUNTA, width=lw)
        for m in [13.2 + 3.15 * k for k in range(20)]: d.line([q(m, -3.0), q(m, 3.3 * interp(PERFIL, m, 1) / 4.62)], fill=SUAVE, width=lw)
        d.line([q(64.5, -1.0), q(70, -.9), q(77, -.95)], fill=JUNTA, width=lw)
        for m0, z0, n, dz in ((72.6, 1.55, 9, .28), (21.5, 1.3, 5, .26)):                       # marcas de calado
            for k in range(n): a, b = q(m0 + .2 + k * .012, z0 + k * dz), q(m0 - .16 + k * .012, z0 + k * dz + .13); d.rectangle((min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1])), fill=BL)
        for m, z in ((66.0, 2.35), (25.5, 2.45)):                                              # marcas en C para los remolcadores
            a = q(m, z); g = .26 * u; d.arc((a[0] - g, a[1] - g, a[0] + g, a[1] + g), 60, 300, fill=BL, width=lw + 1)
        f = lambda k: [q(68.9 + x * k, -1.45 + z * k) for x, z in ((-.62, .62), (.22, .78), (.52, .55), (.70, -.55), (.42, -.80), (-.30, -.72), (-.52, -.45))]
        d.polygon(f(1.0), fill=(92, 93, 94, 255)); d.polygon(f(.66), fill=NEG)                # porta de proa con su marco claro
        for m in (12.6, 13.3): a, b = q(m + .2, 1.95), q(m - .2, 1.55); d.rectangle((min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1])), outline=(120, 121, 120, 255), width=lw)
    c = ch["sub_top"]; q = lambda x, m: to_px(c, Q(x, m, 4.6))                                   # lomo: franja antideslizante y escotillas
    for x in (-1.35, 1.35): d.line([q(x * k, m) for m, k in ((13.5, .25), (16, .7), (20, 1), (45, 1), (66, 1), (72, .75), (75, .35))], fill=JUNTA, width=lw + 1)
    for m in [13.2 + 3.15 * k for k in range(20)]: d.line([q(-2.2, m), q(2.2, m)], fill=SUAVE, width=lw)
    for m, g in ((19.5, .42), (33.5, .50), (41.5, .42), (66.5, .50), (70.5, .36)): a = q(0, m); g *= u; d.ellipse((a[0] - g, a[1] - g, a[0] + g, a[1] + g), outline=JUNTA, width=lw + 1)
    for x in (-.5, 0, .5):
        for m in (68.0, 68.5): a = q(x, m); g = .11 * u; d.rectangle((a[0] - g, a[1] - g, a[0] + g, a[1] + g), fill=(150, 151, 148, 255))
    # --- proa: seis tubos lanzatorpedos, cuatro en fila y dos debajo
    c = ch["nariz"]
    for x, z in ((-2.15, .35), (-.78, .45), (.78, .45), (2.15, .35), (-1.35, -.85), (1.35, -.85)): a = to_px(c, Q(x, 79.5, z)); g = .40 * u; d.ellipse((a[0] - g, a[1] - g, a[0] + g, a[1] + g), fill=(38, 38, 39, 255), outline=(84, 85, 86, 255), width=max(2, lw + 1))
    # --- vela: cristales del puente, rejilla de popa, barandilla de mano, puerta y juntas
    for key, sx in (("vela_p", 1), ("vela_s", -1)):
        c = ch[key]; q = lambda m, z: to_px(c, Q(sx * 1.1, m, z))
        def caja(m0, m1, z0, z1, col): a, b = q(m0, z0), q(m1, z1); d.rectangle((min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1])), fill=col)
        for z in (8.15, 8.72): caja(56.05, 57.2, z, z + .22, (126, 132, 138, 255))
        caja(55.35, 55.75, 7.95, 8.6, (112, 117, 122, 255)); caja(46.65, 48.6, 8.25, 9.15, NEG)
        for k in range(1, 6): a = 46.65 + k * .325; caja(a - .05, a + .05, 8.25, 9.15, (70, 72, 74, 255))
        for z in (8.55, 8.85): caja(46.65, 48.6, z - .03, z + .03, (70, 72, 74, 255))
        for z in (6.55, 8.05): d.line([q(46.3, z), q(56.9, z)], fill=SUAVE, width=lw)
        for m in (49.4, 52.6, 55.2): d.line([q(m, 4.7), q(m, 9.4)], fill=SUAVE, width=lw)
        d.line([q(46.2, 5.45), q(56.0, 5.7)], fill=(146, 147, 144, 255), width=lw)
        for k in range(9): a = q(46.6 + k * 1.15, 5.46 + k * .029); d.rectangle((a[0] - lw, a[1] - lw, a[0] + lw, a[1] + lw), fill=(176, 177, 173, 255))
        a, b = q(53.3, 6.6), q(52.6, 4.8); d.rectangle((min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1])), outline=JUNTA, width=lw)
        # costura del escotillon del puente
        d.line([q(53.6, 9.9), q(53.7, 9.0), q(55.6, 8.95), q(55.8, 9.8)], fill=JUNTA, width=lw + 1)
    # --- timon alto: marcas de calado, aspas de la helice y junta; mastiles de camuflaje; bandera
    rnd = random.Random(81)
    for c in charts:
        for f in c["faces"]:
            P = [to_px(c, p) for p in f["pts"]]; k = f["kind"]
            if k == "timon" and abs(f["n"][0]) > .9 and min(p[2] for p in f["pts"]) > AXIS:
                X = f["pts"][0][0]; q = lambda m, z: to_px(c, (X, Y(m), AXIS + z * U)); lo, hi = min(p[1] for p in f["pts"]), max(p[1] for p in f["pts"])
                if lo < Y(5.35) < hi:
                    for i in range(9): a = q(5.35, 1.95 + i * .27); d.rectangle((a[0] - .13 * u, a[1] - .05 * u, a[0] + .13 * u, a[1] + .05 * u), fill=BL)
                if lo < Y(3.95) < hi:
                    a = q(3.95, 5.6)
                    for i in range(3): w = math.radians(90 + 120 * i); d.line((a[0], a[1], a[0] + .22 * u * math.cos(w), a[1] - .22 * u * math.sin(w)), fill=BL, width=lw + 1)
            elif k == "mast" and len(P) == 4:
                x0, x1, y0, y1 = min(p[0] for p in P), max(p[0] for p in P), min(p[1] for p in P), max(p[1] for p in P)
                for i in range(max(1, int((y1 - y0) / (.75 * u)))):
                    cx, cy, g = rnd.uniform(x0, x1), rnd.uniform(y0, y1), rnd.uniform(.16, .34) * u; col = rnd.choice(((104, 106, 106, 255), (104, 106, 106, 255), (204, 194, 176, 255)))
                    d.polygon([(min(x1, max(x0, cx + g * .7 * math.cos(w))), min(y1, max(y0, cy + g * 1.3 * math.sin(w)))) for w in (0, 1.1, 2.2, 3.3, 4.4, 5.4)], fill=col)
            elif k == "collar" and len(P) == 4 and abs((math.atan2(f["n"][2], f["n"][0]) + math.pi / 4) % (math.pi / 2)) < .30: a = (sum(p[0] for p in P) / 4, sum(p[1] for p in P) / 4); d.rectangle((a[0] - .34 * u, a[1] - .05 * u, a[0] + .34 * u, a[1] + .05 * u), fill=(186, 188, 186, 255))      # anodos
    for key in ("flag_s", "flag_p"):
        c = ch[key]; x0, y0, w, h = (c[v] * K for v in ("px", "py", "w", "h")); d.rectangle((x0 - K, y0 - K, x0 + w + K, y0 + h + K), fill=(176, 24, 34, 255)); d.rectangle((x0 - K, y0 + h * .25, x0 + w + K, y0 + h * .75), fill=(232, 178, 20, 255))
    for sx in (1, -1):                                                                         # paneles del sonar de costado
        c = ch["flanco_%d" % sx]; q = lambda m, z: to_px(c, Q(sx * 4.1, m, z))
        for m in (34, 39, 44, 49, 54, 59, 61.5): d.line([q(m, -.3), q(m, -2.0)], fill=(44, 42, 40, 255), width=lw)
        d.line([q(31, -.55), q(62, -.55)], fill=(44, 42, 40, 255), width=lw)
