"""Leopardo 2E (Ejercito de Tierra), para tools/shipgen.py.

Sustituye la malla de la plantilla Leopard 2 de Earth 2022 (Z arriba, frente hacia -Y, suelo en z ~2.5) y conserva su
esqueleto y sus animaciones: el casco va al hueso tank_bone_body, la torre a tank_bone_turret (gira) y el cañon a
tank_bone_gun (eleva). Misma escala que la plantilla: ~36,5 unidades por metro, que con Scale 0.1 da ~3,65 unidades
de juego por metro, como el resto de carros del mod (Leclerc, Challenger 2, Leopard 1, T-14...).

Medidas: casco de 7,7 m, 10,97 m con el cañon a proa, 3,74 m de ancho, 2,64 m al techo de la torre (3,0 m con el PERI); cañon L/55 de 120 mm;
siete ruedas de rodaje por banda; faldones laterales con el tramo de proa blindado; torre con blindaje en cuña
delante, visor EMES 15 del tirador, periscopio PERI R17 del jefe, lanzafumigenos y cesta en el bustle.
Camuflaje OTAN de tres colores (verde, marron y negro) y bandera de España en los costados de la torre.
"""
import math
from PIL import Image, ImageDraw
import shipgen as sg

M = 36.5                                   # unidades por metro
GZ = 2.5                                   # suelo
GUN_Z = 75.0                               # eje del cañon
BODY, TURRET, GUN = "tank_bone_body", "tank_bone_turret", "tank_bone_gun"
WHEELS = [-78.0 + 37.0 * i for i in range(7)]
WR = 13.0                                  # radio de las ruedas de rodaje (700 mm)
TX0, TX1 = 44.0, 65.0                      # cadena: de x = 44 a 65 (635 mm)

def tag(s, n0, bone):
    for f in s.faces[n0:]: f["bone_name"] = bone

def ext_x(s, prof, x0, x1, kind, caps=True, chart=None, kinds=None):
    """Extrusion a lo largo de X de un perfil convexo (y, z): tapas en x0 y x1 y caras alrededor."""
    cy = sum(p[0] for p in prof) / len(prof); cz = sum(p[1] for p in prof) / len(prof); xc = (x0 + x1) / 2
    for i, (a, b) in enumerate(zip(prof, prof[1:] + prof[:1])):
        s.face([(x0, a[0], a[1]), (x1, a[0], a[1]), (x1, b[0], b[1]), (x0, b[0], b[1])], (kinds or {}).get(i, kind), (xc, cy, cz))
    if caps:
        for x, key in ((x1, "s"), (x0, "p")):
            s.face([(x, y, z) for y, z in prof], kind, (xc, cy, cz), chart=f"{chart}_{key}" if chart else None)

def prism_h(s, foot, z0, ztops, kind, top_kind=None):
    """Bloque de planta convexa (x, y) con la tapa a distinta altura en cada vertice (cuñas, techos inclinados)."""
    c = (sum(p[0] for p in foot) / len(foot), sum(p[1] for p in foot) / len(foot), (z0 + sum(ztops) / len(ztops)) / 2)
    n = len(foot)
    for i in range(n):
        j = (i + 1) % n; a, b = foot[i], foot[j]
        s.face([(a[0], a[1], z0), (b[0], b[1], z0), (b[0], b[1], ztops[j]), (a[0], a[1], ztops[i])], kind, c)
    s.face([(x, y, z) for (x, y), z in zip(foot, ztops)], top_kind or kind, c)

def casco(s):
    n0 = len(s.faces)
    ext_x(s, [(-104, 40), (-88, 15), (158, 13), (176, 26), (181, 44)], -42, 42, "hull")                     # caja inferior
    ext_x(s, [(-110, 46), (-62, 66), (176, 69), (181, 62), (181, 44), (-104, 40)], -66, 66, "hull",          # caja superior
          kinds={0: "glacis", 1: "deck"})
    for sx in (1, -1):                                                         # faldones: tramo de proa blindado
        s.obox((sx * 68.8, -77, 46.5), (2.8, 31, 16.5), "skirt")              # tramo de proa, mas grueso
        s.obox((sx * 67.2, 63, 46.5), (1.2, 109, 16.5), "skirt")
        # cadena: banda abierta alrededor de las ruedas (las ruedas se ven por los lados)
        prof = [(-114, 30), (-100, 43), (168, 45), (180, 32), (150, GZ), (-84, GZ)]
        x0, x1 = (TX0, TX1) if sx > 0 else (-TX1, -TX0)
        ext_x(s, prof, x0, x1, "track", caps=False)
        for y in WHEELS:                                                       # ruedas de rodaje: bandaje y llanta
            z = GZ + 3 + WR
            s.cylinder((sx * 45, y, z), (sx * 63, y, z), WR, "tire", seg=12)
            s.cylinder((sx * 62.9, y, z), (sx * 63.6, y, z), WR - 2.2, "rim", seg=12)
            s.cylinder((sx * 63.5, y, z), (sx * 65.0, y, z), 3.0, "hub", seg=8)
        for y, z, r in ((-102, 31, 11.0), (168, 33, 12.5)):                     # rueda tensora y rueda motriz
            s.cylinder((sx * 45, y, z), (sx * 63, y, z), r, "tire" if y < 0 else "sprocket", seg=12)
            s.cylinder((sx * 62.9, y, z), (sx * 64.2, y, z), r - 2.5, "rim", seg=12)
    # frente: faros y ganchos; trasera: cajas y pilotos
    for sx in (1, -1):
        s.obox((sx * 52, -98, 54), (4.5, 2.5, 3), "box"); s.obox((sx * 52, -101, 54), (2.6, 0.6, 1.8), "glass")
        s.obox((sx * 24, -108, 42), (3.5, 3, 2.5), "dark")
        s.obox((sx * 44, 183, 56), (14, 2.5, 6), "box"); s.obox((sx * 60, 182.5, 64), (3, 1.5, 1.5), "glass")
    s.obox((0, 178, 70.5), (40, 3, 1.5), "rail")                              # asidero del bustle sobre la trasera
    tag(s, n0, BODY)

def torre(s):
    n0 = len(s.faces)
    T0, T1 = 70.0, 99.0                                                      # techo a 2,64 m del suelo
    foot = [(-50, -62), (50, -62), (52, 70), (46, 132), (-46, 132), (-52, 70)]
    s.poly_prism(foot, T0, T1, "turret", shrink=0.03, top_kind="troof")
    for f in s.faces[n0:]:                                                     # costados de la torre: su trozo de atlas
        if abs(f["n"][0]) > 0.9 and min(p[1] for p in f["pts"]) < 0:
            f["chart"] = "tside_s" if f["n"][0] > 0 else "tside_p"
    for sx in (1, -1):                                                         # blindaje en cuña, a cada lado del mantelete
        F = [(sx * 13, -114), (sx * 51, -64), (sx * 51, -57), (sx * 13, -60)]
        if sx < 0: F = F[::-1]
        prism_h(s, F, 73.0, [87, 96, 100, 96] if sx > 0 else [96, 100, 96, 87], "wedge", "wedge_top")
    s.prism(-13, 13, -98, -62, 90, 98, "turret", inset=0.0, inset_y=0.2)     # techo sobre el mantelete
    # visor EMES 15 (tirador, a la derecha) y periscopio PERI R17 (jefe, a la izquierda)
    s.prism(-38, -22, -62, -42, T1, T1 + 9, "box", inset=0.06, inset_y=0.1)
    s.obox((-30, -62.5, T1 + 4.5), (6, 0.5, 3), "glass")
    s.cylinder((30, -14, T1), (30, -14, T1 + 10), 4.6, "box", seg=10)
    s.obox((30, -15, T1 + 14), (5.5, 4.8, 4.2), "box"); s.obox((30, -20, T1 + 14.5), (4.2, 0.5, 2.6), "glass")
    # escotillas del jefe y del cargador, ametralladora MG3
    for x, y in ((27, 22), (-27, 28)): s.cylinder((x, y, T1), (x, y, T1 + 1.8), 10.5, "hatch", seg=12)
    s.cylinder((-27, 28, T1 + 1.8), (-27, 28, T1 + 8), 0.9, "dark", seg=5)
    s.obox((-27, 22, T1 + 9), (1.4, 9, 1.4), "dark"); s.cylinder((-27, 13, T1 + 9), (-27, 2, T1 + 9.2), 0.55, "dark", seg=5)
    # lanzafumigenos (4 + 4) y antenas
    for sx in (1, -1):
        for k in range(4):
            y = 74 + k * 5.5
            s.cylinder((sx * 49, y, 92), (sx * 57, y - 2, 96.5), 1.9, "dark", seg=6)
        s.cylinder((sx * 40, 126, T1), (sx * 40, 126, T1 + 46), 0.35, "antenna", seg=4)
        s.cylinder((sx * 40, 126, T1), (sx * 40, 126, T1 + 3), 1.6, "dark", seg=6)
    # cesta del bustle: marco de tubo alrededor de la trasera de la torre
    P = [(-44, 104), (-47, 140), (47, 140), (44, 104)]
    for (xa, ya), (xb, yb) in zip(P, P[1:]):
        for z in (82, 93): s.cylinder((xa, ya, z), (xb, yb, z), 0.7, "rail", seg=4)
    for x, y in P[1:3]: s.cylinder((x, y, 78), (x, y, 93), 0.7, "rail", seg=4)
    s.obox((0, 137, 80), (44, 2.5, 1), "rail")
    tag(s, n0, TURRET)

def canon(s):
    n0 = len(s.faces)
    z = GUN_Z
    s.obox((0, -106, z + 3), (11, 9, 13), "mantlet", inset=0.12)
    for y0, y1, r, k in ((-114, -142, 5.4, "barrel"), (-142, -158, 5.0, "barrel"), (-158, -162, 6.0, "barrel"),
                         (-162, -176, 6.8, "barrel"), (-176, -180, 6.0, "barrel"), (-180, -226, 4.6, "barrel"), (-226, -229.5, 5.0, "muzzle")):
        s.cylinder((0, y0, z), (0, y1, z), r, k, seg=10)
    tag(s, n0, GUN)

def build():
    s = sg.Ship()
    casco(s); torre(s); canon(s)
    return s

# ----------------------------------------------------------------------------- pintura
CAMO = {"hull", "glacis", "deck", "skirt", "skirt_top", "turret", "troof", "wedge", "wedge_top", "box", "box_top",
        "mantlet", "mantlet_top", "barrel", "barrel_top", "hatch", "rim", "sprocket", "turret_top", "hull_top", "hatch_top",
        "rim_top", "sprocket_top"}
NEUTRAL = (150, 150, 150)
VERDE, MARRON, NEGRO = (70, 80, 54), (86, 64, 44), (34, 34, 32)
COLOURS = {k: NEUTRAL for k in CAMO}
COLOURS.update({"track": (46, 44, 42), "track_top": (46, 44, 42), "tire": (30, 30, 30), "tire_top": (30, 30, 30),
                "hub": (52, 54, 48), "hub_top": (52, 54, 48), "muzzle": (40, 42, 38), "muzzle_top": (40, 42, 38),
                "glass": (40, 66, 74), "glass_top": (40, 66, 74), "rail": (52, 56, 46), "rail_top": (52, 56, 46),
                "dark": (36, 36, 34), "dark_top": (36, 36, 34), "antenna": (40, 40, 38)})
PLAIN = set(COLOURS)                                        # sin chapas de buque ni chorretones
GRIME = 0.35

def camo(img, charts, density):
    """Camuflaje OTAN: manchas de tres colores calculadas en 3D (continuas de una cara a otra), que multiplican el
    sombreado ya pintado."""
    import numpy as np
    rng = np.random.default_rng(20)
    def ondas(n, L):
        k = rng.normal(size=(n, 3)); k[:, 1] *= 0.6; k[:, 2] *= 1.3          # manchas algo alargadas a lo largo
        k = k / np.linalg.norm(k, axis=1)[:, None] * (2 * np.pi / L) * rng.uniform(0.7, 1.4, (n, 1))
        return k, rng.uniform(0, 2 * np.pi, n)
    W1, W2, WW = ondas(7, 120.0), ondas(7, 95.0), ondas(5, 40.0)
    def campo(P, W):
        k, ph = W; return np.sin(P @ k.T + ph).sum(-1)
    A = np.asarray(img.convert("RGB")).astype(np.float32)
    for c in charts:
        caras = [f for f in c["faces"] if f["kind"] in CAMO]
        if not caras: continue
        R, U = np.array(c["R"]), np.array(c["U"]); N = np.cross(R, U)
        x0, y0 = int(c["px"]) - 2, int(c["py"]) - 2; x1, y1 = int(c["px"] + c["w"]) + 3, int(c["py"] + c["h"]) + 3
        x0, y0, x1, y1 = max(0, x0), max(0, y0), min(A.shape[1], x1), min(A.shape[0], y1)
        if x1 <= x0 or y1 <= y0: continue
        m = Image.new("L", (x1 - x0, y1 - y0), 0); dm = ImageDraw.Draw(m)
        for f in caras:
            dm.polygon([(c["px"] + (sg.dot(p, c["R"]) - c["x0"]) * density - x0, c["py"] + (c["y1"] - sg.dot(p, c["U"])) * density - y0) for p in f["pts"]], fill=255)
        mk = np.asarray(m) > 0
        if not mk.any(): continue
        d = np.mean([sg.dot(p, tuple(N)) for f in caras for p in f["pts"]])
        gy, gx = np.mgrid[y0:y1, x0:x1].astype(np.float32) + 0.5
        a = (gx - c["px"]) / density + c["x0"]; b = c["y1"] - (gy - c["py"]) / density
        P = a[..., None] * R + b[..., None] * U + d * N
        P = P + 7.0 * np.sin(P[..., [2, 0, 1]] / np.array([13.0, 17.0, 11.0]))           # bordes irregulares
        g = campo(P, W1) + 0.35 * campo(P, WW); h = campo(P, W2) + 0.35 * campo(P, WW)
        col = np.empty(P.shape[:2] + (3,), np.float32); col[:] = VERDE
        col[g > 1.1] = MARRON
        col[h > 2.4] = NEGRO
        blk = A[y0:y1, x0:x1]
        blk[mk] = np.clip(col[mk] * (blk[mk] / NEUTRAL[0]), 0, 255)
    img.paste(Image.fromarray(A.astype(np.uint8)))

def extra(img, d, charts, density, to_px):
    camo(img, charts, density)
    d = ImageDraw.Draw(img, "RGBA")
    LINE = (24, 26, 22, 140)
    for c in charts:
        for f in c["faces"]:
            k = f["kind"]
            if k == "deck":                                        # rejillas del motor y escotilla del conductor
                for y0, y1 in ((112, 140), (146, 174)):
                    for sx in (1, -1):
                        Q = [to_px(c, (sx * x, y, 69)) for x, y in ((8, y0), (54, y0), (54, y1), (8, y1))]
                        d.polygon(Q, fill=(30, 32, 28, 230))
                        for q in range(1, 9):
                            yy = y0 + (y1 - y0) * q / 9
                            d.line([to_px(c, (sx * 8, yy, 69)), to_px(c, (sx * 54, yy, 69))], fill=(66, 70, 60, 255), width=max(1, int(density * 0.3)))
            elif k == "glacis":                                     # escotilla del conductor (a la derecha, -X)
                cx, cy = to_px(c, (-30, -76, 61)); r = 9 * density
                d.ellipse((cx - r, cy - r * 0.8, cx + r, cy + r * 0.8), outline=LINE, width=max(1, int(density * 0.4)))
            elif k == "troof":
                for x, y in ((27, 22), (-27, 28)):
                    cx, cy = to_px(c, (x, y, 99)); r = 12.5 * density
                    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=LINE, width=max(1, int(density * 0.4)))
    for c in charts:                                                # paneles de los faldones (obox, una cara por chart)
        for f in c["faces"]:
            if f["kind"] == "skirt" and abs(f["n"][0]) > 0.9:
                X = f["pts"][0][0]; zs = [p[2] for p in f["pts"]]; ys = [p[1] for p in f["pts"]]
                for y in range(int(min(ys)) + 30, int(max(ys)), 30):
                    d.line([to_px(c, (X, y, min(zs))), to_px(c, (X, y, max(zs)))], fill=LINE, width=max(1, int(density * 0.35)))
    for key in ("tside_s", "tside_p"):                              # bandera de España en los costados de la torre
        c = next((c for c in charts if c["key"] == key), None)
        if c is None: continue
        f = c["faces"][0]; X = sum(p[0] for p in f["pts"]) / len(f["pts"])
        sx = 1 if X > 0 else -1; z0, z1, y0, y1 = 84, 94, -40, -25
        for za, zb, col in ((z0, z1, (198, 11, 30, 255)), (z0 + 2.5, z1 - 2.5, (255, 196, 0, 255))):
            Q = [to_px(c, (X + sx * 0.01, y, z)) for y, z in ((y0, za), (y1, za), (y1, zb), (y0, zb))]
            d.polygon(Q, fill=col)
