#!/usr/bin/env python3
"""Modelos personalizados: repintados de unidades a partir de modelos existentes del mod.

No toca la geometria (.gr2). Para cada unidad: copia su textura, la edita (borra marcas,
pinta numerales, escarapelas y banderas), crea un .fxsxml que apunta a la textura nueva
(misma malla y animaciones) y una definicion de arte nueva (ART_DEF_UNIT_...).
Tambien puede reutilizar un modelo que un mod trae pero no usa (Leopard 2 de Earth 2022).

Uso: python3 tools/repaint_units.py           (desde la carpeta del proyecto)
     python3 tools/repaint_units.py --probe   (texturas de prueba con cuadricula numerada)
     PREVIEW_DIR=/ruta python3 tools/repaint_units.py   (guarda vistas previas PNG)
Genera "Modelos personalizados/" dentro del mod y lo registra en el .modinfo.
Las unidades se asignan en tools/import_earth2022.py (tabla ASSIGN, opcion set/art).
"""
import glob, os, re, shutil, struct, sys
from PIL import Image, ImageDraw, ImageFont, ImageOps
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gr2_retexture as gr2
import gr2_mesh as gm

PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MOD = os.path.join(PROJ, "Earth 2027 Civilizations (v 1)")
E22_SRC = os.path.expanduser("~/.local/share/Steam/steamapps/compatdata/8930/pfx/drive_c/users/steamuser/Documents/"
                             "My Games/Sid Meier's Civilization 5/MODS/Earth 2022 (v 2)")
OUT_REL = "Modelos personalizados"
OUT = os.path.join(MOD, OUT_REL)
OLD_RELS = ["Spain (Feijoo)/Ships"]                      # ubicaciones antiguas a limpiar
FONT = "/usr/share/fonts/TTF/DejaVuSans-Bold.ttf"
PROBE = "--probe" in sys.argv
RED, YELLOW = (198, 11, 30, 255), (255, 196, 0, 255)
INK, WHITE = (38, 38, 42, 255), (235, 235, 235, 255)

# ------------------------------------------------------------------ ficheros del mod
def mod_file(name):
    for p in glob.glob(glob.escape(MOD) + "/**/*", recursive=True):
        if os.path.basename(p).lower() == name.lower() and OUT_REL not in p: return p
    raise FileNotFoundError(name)

USED_NAMES = set()
def unique_name(name, length):
    """Nombre de textura exclusivo con exactamente 'length' caracteres (el .gr2 no admite cambiar la longitud)."""
    stem = re.sub(r"[^A-Za-z0-9]", "", name)
    body = (stem + "_tex" + "0" * 64)[:length - 4]
    k = 0
    while (body + ".dds").lower() in USED_NAMES:
        k += 1; body = body[:-len(str(k))] + str(k)
    USED_NAMES.add((body + ".dds").lower())
    return body + ".dds"

def save_dds_rgba(im, path):
    """DDS A8R8G8B8 con cadena completa de mipmaps (no hace falta ninguna herramienta externa)."""
    im = im.convert("RGBA"); w, h = im.size; levels = [im]
    while levels[-1].size != (1, 1):
        lw, lh = levels[-1].size; levels.append(levels[-1].resize((max(1, lw // 2), max(1, lh // 2)), Image.LANCZOS))
    pf = struct.pack("<8I", 32, 0x41, 0, 32, 0x00FF0000, 0x0000FF00, 0x000000FF, 0xFF000000)
    hdr = struct.pack("<7I", 124, 0x2100F, h, w, w * 4, 0, len(levels)) + b"\0" * 44 + pf + struct.pack("<5I", 0x401008, 0, 0, 0, 0)
    with open(path, "wb") as f:
        f.write(b"DDS " + hdr)
        for lv in levels:
            r, g, b, a = lv.split(); f.write(Image.merge("RGBA", (b, g, r, a)).tobytes())

# ------------------------------------------------------------------ herramientas de pintura
def text_img(text, height, color):
    font = ImageFont.truetype(FONT, size=max(8, height * 2)); box = font.getbbox(text)
    im = Image.new("RGBA", (box[2] - box[0] + 4, box[3] - box[1] + 4), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((2 - box[0], 2 - box[1]), text, font=font, fill=color)
    return im.resize((max(1, round(im.width * height / im.height)), height), Image.LANCZOS)

def transform(im, op):
    ang, mirror = op
    if mirror: im = ImageOps.mirror(im)
    return im.rotate(ang, expand=True, resample=Image.BICUBIC)

def detect(tex, box, sample, light=True, angles=(0, 90, 180, 270)):
    """Orientacion (giro, espejo) del texto original dentro de box, comparandolo con 'sample' en las 8 variantes."""
    x0, y0, x1, y1 = box
    orig = ImageOps.autocontrast(tex.crop(box).convert("L"))
    if not light: orig = ImageOps.invert(orig)
    best = None
    for ang in angles:
        for mirror in (False, True):
            across = (y1 - y0) if ang in (0, 180) else (x1 - x0)
            t = transform(text_img(sample, max(4, across), (255, 255, 255, 255)), (ang, mirror))
            a = Image.new("L", t.size, 0); a.paste(t.getchannel("A")); a = a.resize(orig.size, Image.BILINEAR)
            s = sum(abs(p - q) for p, q in zip(orig.tobytes(), a.tobytes()))
            if best is None or s < best[0]: best = (s, (ang, mirror))
    return best[1]

def is_bg(p): return max(p[:3]) < 22                 # fondo negro de la textura (fuera de las piezas)

def erase(tex, box, pad=2, keep_black=True):
    """Borra una marca rellenando con interpolacion bilineal desde el borde de la caja (ignora el fondo negro)."""
    x0, y0, x1, y1 = box[0] - pad, box[1] - pad, box[2] + pad, box[3] + pad
    px = tex.load(); src = tex.copy().load()
    def edge(x, y):
        p = src[x, y]; return None if is_bg(p) else p
    for y in range(y0 + 1, y1):
        for x in range(x0 + 1, x1):
            if keep_black and is_bg(src[x, y]): continue
            cands = [(edge(x0, y), x - x0), (edge(x1, y), x1 - x), (edge(x, y0), y - y0), (edge(x, y1), y1 - y)]
            cands = [(c, d) for c, d in cands if c]
            if not cands: continue
            wsum = sum(1 / d for _, d in cands)
            px[x, y] = tuple(round(sum(c[i] / d for c, d in cands) / wsum) for i in range(3)) + (src[x, y][3],)

def stamp(tex, text, center, height, op, color):
    t = transform(text_img(text, height, color), op)
    tex.alpha_composite(t, (round(center[0] - t.width / 2), round(center[1] - t.height / 2)))

def roundel(tex, center, r):
    """Escarapela de Espana: rojo - amarillo - rojo."""
    ss = 4; big = Image.new("RGBA", (r * 2 * ss + 4, r * 2 * ss + 4), (0, 0, 0, 0)); d = ImageDraw.Draw(big); c = r * ss + 2
    for rad, col in ((r * ss, RED), (r * ss * 0.66, YELLOW), (r * ss * 0.33, RED)):
        d.ellipse((c - rad, c - rad, c + rad, c + rad), fill=col)
    big = big.resize((r * 2 + 1, r * 2 + 1), Image.LANCZOS)
    tex.alpha_composite(big, (round(center[0] - r), round(center[1] - r)))

def flag(tex, center, w, h, angle=0):
    """Bandera de Espana (franjas 1:2:1)."""
    f = Image.new("RGBA", (w * 4, h * 4), RED); ImageDraw.Draw(f).rectangle((0, h, w * 4, h * 3 - 1), fill=YELLOW)
    f = f.resize((w, h), Image.LANCZOS).rotate(angle, expand=True, resample=Image.BICUBIC)
    tex.alpha_composite(f, (round(center[0] - f.width / 2), round(center[1] - f.height / 2)))

def _affine_paste(tex, img, center, frame):
    """Pega 'img' (texto o bandera, horizontal y con su parte de arriba hacia arriba) en la textura de modo que,
    visto en el modelo 3D, se lea bien: el eje x de la imagen va en la direccion de lectura R y su 'arriba' en U."""
    R, U = frame
    def unit(v):
        l = (v[0] ** 2 + v[1] ** 2) ** 0.5; return (v[0] / l, v[1] / l)
    R, U = unit(R), unit(U)
    a, b, c, d = R[0], -U[0], R[1], -U[1]            # columnas: R para x, -U para y (y de imagen hacia abajo)
    det = a * d - b * c
    ia, ib, ic, id_ = d / det, -b / det, -c / det, a / det
    w, h = img.size; diag = int((w * w + h * h) ** 0.5) + 4
    ox, oy = round(center[0] - diag / 2), round(center[1] - diag / 2)
    # coordenada de salida (X, Y) relativa al centro -> coordenada de entrada
    coeffs = (ia, ib, -(ia * (diag / 2)) - ib * (diag / 2) + w / 2, ic, id_, -(ic * (diag / 2)) - id_ * (diag / 2) + h / 2)
    patch = img.transform((diag, diag), Image.AFFINE, coeffs, resample=Image.BICUBIC)
    tex.alpha_composite(patch, (ox, oy))

def stamp_frame(tex, text, center, height, frame, color):
    _affine_paste(tex, text_img(text, height, color), center, frame)

def flag_frame(tex, center, w, h, frame):
    f = Image.new("RGBA", (w * 4, h * 4), RED); ImageDraw.Draw(f).rectangle((0, h, w * 4, h * 3 - 1), fill=YELLOW)
    _affine_paste(tex, f.resize((w, h), Image.LANCZOS), center, frame)

def navy_grey(t, target=143, ref=None):
    """Gris de la Armada: los grises (poco saturados) se neutralizan y se escalan para que el casco ('ref', una caja
    de la textura) quede con luminancia media 'target' (el gris del casco de la F-110)."""
    px = t.load(); W, H = t.size; lum = []
    x0, y0, x1, y1 = ref or (0, 0, W, H)
    for y in range(y0, y1, 2):
        for x in range(x0, x1, 2):
            r, g, b, a = px[x, y]
            if max(r, g, b) - min(r, g, b) < 28 and 60 < r + g + b < 700: lum.append((r + g + b) / 3)
    k = target / (sum(lum) / len(lum))
    for y in range(H):
        for x in range(W):
            r, g, b, a = px[x, y]
            if max(r, g, b) - min(r, g, b) < 28:
                L = min(255, (r + g + b) / 3 * k)
                px[x, y] = (int(L + 2), int(L + 2), int(L - 1), a)

def retext(tex, box, sample, new, height, color, light=True):
    op = detect(tex, box, sample, light); erase(tex, box)
    stamp(tex, new, ((box[0] + box[2]) / 2, (box[1] + box[3]) / 2), height, op, color)

def probe(size):
    im = Image.new("RGBA", size, (255, 255, 255, 255)); d = ImageDraw.Draw(im)
    step = size[0] // 8; font = ImageFont.truetype(FONT, size=max(8, step // 3))
    cols = [(220, 60, 60), (60, 160, 60), (60, 90, 220), (220, 180, 40), (170, 60, 200), (40, 190, 200), (240, 130, 40), (120, 120, 120)]
    for i in range(8):
        for j in range(max(1, size[1] // step)):
            d.rectangle((i * step, j * step, (i + 1) * step - 1, (j + 1) * step - 1), fill=cols[(i + j) % 8], outline=(0, 0, 0))
            d.text((i * step + 4, j * step + 4), f"{chr(65 + j)}{i + 1}", font=font, fill=(255, 255, 255))
    return im

# ------------------------------------------------------------------ repintados
def f100(t, frame):      # Arleigh Burke -> F-101 Alvaro de Bazan (gris de la Armada, numeral grande en la proa)
    for box in ((345, 188, 367, 218), (428, 951, 448, 980), (346, 998, 360, 1009)): erase(t, box)
    navy_grey(t, 143, ref=(320, 300, 360, 800))      # mismo gris que el casco de la F-110
    for pt in ((350, 255), (441, 905)):                 # ~12% de la eslora desde la proa, en la parte alta del costado
        stamp_frame(t, "F101", pt, 22, frame(pt), INK)

def f110(t, frame):      # Type 45 -> F-111 Bonifaz, gris de la Armada; en la textura la proa esta a la izquierda
    r, g, b, a = t.split()   # y los costados estan boca abajo (la franja oscura es la flotacion)
    t.paste(Image.merge("RGBA", (r.point(lambda v: int(v * 0.74 + 6)), g.point(lambda v: int(v * 0.74 + 6)), b.point(lambda v: int(v * 0.72 + 4)), a)))
    for pt in ((165, 43), (165, 108)):                  # bajo el puente, como en las F-110 reales (sin cruzar costuras)
        stamp_frame(t, "F111", pt, 12, frame(pt), INK)

def jci(t, frame):             # Hyuga -> L-61 Juan Carlos I
    for box in ((78, 8, 150, 44), (82, 955, 156, 994), (270, 60, 287, 90), (476, 62, 494, 91)): erase(t, box)
    stamp(t, "61", (114, 26), 30, (180, False), WHITE)               # cubierta de vuelo: mismo giro que el "83" original
    stamp(t, "61", (119, 974), 30, (180, False), WHITE)
    stamp(t, "L61", (278.5, 75), 12, (90, False), INK)               # costado con el "1" abajo
    stamp(t, "L61", (485, 76.5), 12, (270, False), INK)              # costado con el "1" arriba

def f35b(t, frame):            # F-35B de los Marines -> Armada espanola
    for box in ((652, 158, 678, 240), (716, 262, 738, 292), (302, 160, 330, 184), (255, 235, 290, 270), (225, 272, 262, 308),
                (945, 805, 975, 830), (895, 880, 935, 915), (868, 918, 905, 955), (218, 378, 242, 402), (166, 455, 190, 482)):
        erase(t, box)
    roundel(t, (665, 200), 17); roundel(t, (665, 664), 17)             # alas
    flag(t, (258, 272), 30, 20); flag(t, (900, 918), 30, 20)          # derivas
    roundel(t, (230, 390), 9); roundel(t, (178, 468), 9)              # fuselaje

def eurofighter(t, frame):     # Eurofighter aleman -> Ejercito del Aire
    for box in ((254, 118, 286, 149), (70, 182, 102, 214), (469, 364, 496, 392), (105, 409, 131, 427)):
        erase(t, box)
    roundel(t, (270, 133), 13); roundel(t, (86, 198), 13); roundel(t, (482, 378), 11)
    flag(t, (118, 418), 22, 14)

def harrier(t, frame):         # AV-8B de los Marines -> Armada espanola
    vert = (90, 270)                                                  # "MARINES" va en vertical en las derivas
    op_tail1 = detect(t, (6, 78, 24, 145), "MARINES", angles=vert); op_tail2 = detect(t, (488, 162, 508, 262), "MARINES", angles=vert)
    for box in ((395, 74, 458, 104), (278, 104, 298, 124), (325, 104, 345, 124), (390, 104, 406, 122), (6, 78, 24, 145), (24, 110, 52, 168),
                (488, 162, 508, 262), (452, 246, 484, 284), (52, 258, 84, 296), (52, 380, 84, 416), (124, 290, 192, 312), (124, 367, 192, 390)):
        erase(t, box)
    roundel(t, (425, 89), 10); roundel(t, (305, 89), 10)               # las dos alas (simetricas respecto al eje, x=365)
    for pt in ((36, 118), (478, 222)):                                 # bandera en la deriva, por los dos lados
        flag_frame(t, pt, 22, 15, frame(pt))
    roundel(t, (68, 277), 12); roundel(t, (68, 398), 12)
    stamp(t, "ARMADA", (157, 301), 11, (180, True), INK)             # costado espejado en la textura
    stamp(t, "ARMADA", (157, 378), 11, (0, False), INK)

def leopardo(t, frame):  # Leopard 2 (camuflaje OTAN de tres tonos, como el Leopardo 2E) con banderas de Espana
    for pt in ((51, 99), (73, 123)):                                   # laterales de la torre
        flag_frame(t, pt, 16, 10, frame(pt))

def s81(t, frame):       # Scorpene -> S-81 Isaac Peral: casco negro antracita y bandera en la vela
    px = t.load(); W, H = t.size                       # (los dos costados de la vela comparten textura en espejo:
    for y in range(H):                                 #  la bandera, simetrica, se ve bien por ambos lados; un numeral no)
        for x in range(W):
            r, g, b, a = px[x, y]
            if max(r, g, b) < 90:
                L = (r + g + b) / 3 * 0.85
                px[x, y] = (int(L + 3), int(L + 3), int(L + 4), a)
    pt = (88, 38)                                      # costado de la vela, mitad delantera y parte alta
    flag_frame(t, pt, 18, 12, frame(pt, want=lambda n, c: n[0] > 0))

SF_GR2 = os.path.join(MOD, "SMANs WAW assets/04 - SF/ART/WAWUU_USA_SpecialForces.gr2")

def boinas(t, frame):    # Fuerzas especiales -> Boinas Verdes (MOE): boina verde, pixelado boscoso y bandera en los hombros
    import random
    N = 256; src = t.resize((N, N), Image.NEAREST); out = src.copy()
    m = gm.Granny(SF_GR2).meshes()[0]
    zs = [p[2] for p in m["pos"]]; lo, hi = min(zs), max(zs)
    label = Image.new("L", (N, N), 0); d = ImageDraw.Draw(label)
    for tri in m["tris"]:                              # 1 = ropa (piernas a hombros), 2 = boina, 3 = cara/cuello, 4 = botas
        h = (sum(m["pos"][i][2] for i in tri) / 3 - lo) / (hi - lo)
        k = 4 if h < 0.09 else 1 if h < 0.84 else 3 if h < 0.93 else 2
        d.polygon([(m["uv"][i][0] * N, m["uv"][i][1] * N) for i in tri], fill=k)
    rnd = random.Random(81)
    pal = [(150, 145, 104), (104, 110, 68), (64, 76, 44), (96, 76, 50), (44, 46, 36)]   # pixelado boscoso del ET
    B = 3; cam = {}
    for by in range(0, N, B):
        for bx in range(0, N, B):
            cam[(bx, by)] = pal[min(4, int(abs(rnd.gauss(0, 1.6))))] if rnd.random() < 0.85 else cam.get((bx - B, by), pal[1])
    sp, op, lp = src.load(), out.load(), label.load()
    for y in range(N):
        for x in range(N):
            r, g, b, a = sp[x, y]; k = lp[x, y]
            skin = r > g + 18 and r > b + 25
            L = (r + g + b) / 3 / 70.0                  # sombreado del original
            if k == 1 and not skin and g >= b - 3:
                c = cam[(x - x % B, y - y % B)]
                op[x, y] = tuple(min(255, int(v * (0.55 + 0.45 * L))) for v in c) + (a,)
            elif k == 2 and not skin:
                op[x, y] = tuple(min(255, int(v * (0.6 + 0.5 * L))) for v in (46, 104, 52)) + (a,)
    pt = (117, 25)                                     # parte exterior del brazo, a la altura del hombro
    flag_frame(out, pt, 12, 8, frame((pt[0] * t.width / N, pt[1] * t.height / N), up=2, want=lambda n, c: n[0] * c[0] > 0))
    return out

def ef18(t, frame):            # F/A-18 de la US Navy -> EF-18 del Ejercito del Aire
    for box in ((92, 89, 144, 108), (192, 89, 244, 108)): erase(t, box, keep_black=False)     # estrella y barras (negras)
    for box in ((438, 60, 450, 79), (259, 57, 270, 76), (458, 12, 505, 48), (440, 60, 492, 100), (486, 58, 508, 100),
                (462, 1, 480, 9), (484, 49, 500, 58)):
        erase(t, box)
    roundel(t, (117, 98), 6); roundel(t, (218, 98), 6)
    flag(t, (482, 30), 18, 12); flag(t, (466, 82), 18, 12)

# (nombre, funcion, art define original, textura original a sustituir)
REPAINTS = [
    ("ES_F100", f100, "ART_DEF_UNIT_AB_CLASS_DESTROYER888", "ArleighBurke_DIFF.dds"),
    ("ES_F110", f110, "ART_DEF_UNIT_TYPE45_CLASS", "type45.dds"),
    ("ES_JCI", jci, "ART_DEF_UNIT_DDH_HYUGA", "AAS_diffJAPAN.dds"),
    ("ES_F35B", f35b, "ART_DEF_UNIT_F35_LIGHTNING_II55", "F-35_DIFF.dds"),
    ("ES_EUROFIGHTER", eurofighter, "ART_DEF_UNIT_FIGHTER_EUROFIGHTERUE", "EurofighterGermany.dds"),
    ("ES_HARRIER", harrier, "ART_DEF_UNIT_AV8B_SEA_HARRIER_II", "Harrier_DIFF.dds"),
    ("ES_EF18", ef18, "ART_DEF_UNIT_FA-18", "FA-18_DIFF.dds"),
    ("ES_LEOPARDO", leopardo, "ART_DEF_UNIT_LEOPARD2A5_BATTLETANK", "Leopard2.dds",
     {"fx": "Units/Art/Leopard2.fxsxml", "src": E22_SRC}),      # modelo que Earth 2022 trae pero no usa
    ("ES_S81", s81, "ART_DEF_UNIT_SCORPENE_CLASS_SUBMARINE888", "Scorpene_diff.dds"),
    ("ES_BOINAS", boinas, "ART_DEF_UNIT_WAW_USA_SPECIAL_FORCES", "WAWUU_USA_SpecialForces_diff.dds"),
]
# Modelos que un mod trae pero no usa: (nombre, art define cuya animacion/escala se copia, ficheros a copiar, .fxsxml)
REUSE = [
    ("LEOPARD2_REAL", "ART_DEF_UNIT_LEOPARD2A5_BATTLETANK", ["Units/Art/Leopard2.fxsxml", "Units/Art/Leopard2.gr2", "Units/Art/Leopard2.dds"], "Leopard2.fxsxml"),
]

# ------------------------------------------------------------------ definiciones de arte
ART_TABLES = [("ArtDefine_UnitInfos", "Type", "info"), ("ArtDefine_UnitInfoMemberInfos", "UnitInfoType", "info"),
              ("ArtDefine_StrategicView", "StrategicViewType", "info"), ("ArtDefine_UnitMemberInfos", "Type", "member"),
              ("ArtDefine_UnitMemberCombats", "UnitMemberType", "member"), ("ArtDefine_UnitMemberCombatWeapons", "UnitMemberType", "member")]

def load_art():
    mi = glob.glob(glob.escape(MOD) + "/*.modinfo")[0]
    files = [os.path.join(MOD, f) for f in re.findall(r"<UpdateDatabase>([^<]+)</UpdateDatabase>", open(mi, encoding="utf-8-sig").read())
             if f.endswith(".xml") and not f.startswith(tuple([OUT_REL] + OLD_RELS)) and os.path.exists(os.path.join(MOD, f))]
    rows = {tb: [] for tb, _, _ in ART_TABLES}
    for f in files:
        x = re.sub(r"<!--.*?-->", "", open(f, encoding="utf-8", errors="ignore").read(), flags=re.S)
        for tb in rows:
            for blk in re.findall(rf"<{tb}>(.*?)</{tb}>", x, re.S): rows[tb] += re.findall(r"<Row>.*?</Row>", blk, re.S)
    return rows

def clone_art(rows, src_art, name, model):
    info_rows = [r for r in rows["ArtDefine_UnitInfoMemberInfos"] if f"<UnitInfoType>{src_art}</UnitInfoType>" in r]
    src_member = re.search(r"<UnitMemberInfoType>([^<]+)<", info_rows[-1]).group(1)
    new_art, new_member = f"ART_DEF_UNIT_{name}", f"ART_DEF_UNIT_MEMBER_{name}"
    out = {}
    for tb, key, kind in ART_TABLES:
        val = src_art if kind == "info" else src_member
        sel = [r for r in rows[tb] if f"<{key}>{val}</{key}>" in r]
        if tb in ("ArtDefine_UnitInfos", "ArtDefine_UnitMemberInfos", "ArtDefine_UnitInfoMemberInfos"): sel = sel[-1:]   # la ultima definicion gana
        for r in sel:
            r = r.replace(f">{src_art}<", f">{new_art}<").replace(f">{src_member}<", f">{new_member}<")
            if tb == "ArtDefine_UnitMemberInfos": r = re.sub(r"<Model>[^<]*</Model>", f"<Model>{model}</Model>", r)
            r = re.sub(r"\s+", " ", r)
            if r not in out.setdefault(tb, []):          # el mod original define algunos modelos dos veces (p. ej. el Harrier):
                out[tb].append(r)                         # una fila repetida haria que el juego rechazara el archivo entero
    return out, src_member

def model_of(rows, member):
    r = [r for r in rows["ArtDefine_UnitMemberInfos"] if f"<Type>{member}</Type>" in r][-1]
    return os.path.basename(re.search(r"<Model>([^<]+)<", r).group(1))

def main():
    if os.path.isdir(OUT): shutil.rmtree(OUT)
    os.makedirs(OUT)
    for old in OLD_RELS:
        if os.path.isdir(os.path.join(MOD, old)): shutil.rmtree(os.path.join(MOD, old))
    rows = load_art(); tables = {}; files = []
    for name, fn, src_art, tex_name, *extra in REPAINTS:
        ex = extra[0] if extra else {}
        art, src_member = clone_art(rows, src_art, name, f"{name}.fxsxml")
        fx_path = os.path.join(ex["src"], ex["fx"]) if ex.get("fx") else mod_file(model_of(rows, src_member))
        find = (lambda n: os.path.join(os.path.dirname(fx_path), n)) if ex.get("src") else mod_file
        tex = Image.open(find(tex_name)).convert("RGBA")
        # En Civ V la textura va grabada dentro del .gr2: se crea un .gr2 propio cuyo material apunta a una
        # textura con nombre exclusivo de la misma longitud (tools/gr2_retexture.py), y el .fxsxml apunta a ambos.
        fxs = open(fx_path, encoding="utf-8", errors="ignore", newline="").read()
        mesh = re.search(r'<Mesh file="([^"]+)"', fxs).group(1)
        gr2_src = find(os.path.basename(mesh))
        if PROBE: tex = probe(tex.size)
        else:
            res = fn(tex, lambda pt, g=gr2_src, s=tex.size, **kw: gm.text_frame(g, s, pt, **kw)[:2])
            if res is not None: tex = res                     # el repintado puede cambiar el tamano de la textura
        names = [os.path.basename(s.replace("\\", "/")) for s in gr2.strings(gr2_src) if s.lower().endswith(".dds")]
        # la textura que usa el motor es la del material FireGrafix (la misma que carga el .fxsxml);
        # las rutas tipo D:\projects\...\MissileCruiser_DIFF.dds son restos del programa 3D
        inner = next((n for n in names if n.lower() == tex_name.lower()), None)
        assert inner, (name, tex_name, names)
        dds = unique_name(name, len(inner))
        gr2.retexture(gr2_src, os.path.join(OUT, f"{name}.gr2"), inner, dds)
        save_dds_rgba(tex, os.path.join(OUT, dds))
        for old2, make in (ex.get("also") or {}).items():    # otras texturas del material (p. ej. el SREF)
            inner2 = next(n for n in names if n.lower() == old2.lower())
            dds2 = unique_name(name, len(inner2))
            gr2.retexture(os.path.join(OUT, f"{name}.gr2"), os.path.join(OUT, f"{name}.gr2"), inner2, dds2)
            save_dds_rgba(make(Image.open(find(old2)).convert("RGBA")), os.path.join(OUT, dds2))
            fxs = re.sub(r'(?<![\w\-.])' + re.escape(old2) + r'(?![\w])', dds2, fxs, flags=re.I); files.append(dds2)
        if ex.get("uv") and not PROBE:                        # cambios de coordenadas de textura del modelo
            print(f"    {gm.remap_uvs(os.path.join(OUT, f'{name}.gr2'), ex['uv'])} vertices con coordenadas de textura nuevas")
        if os.environ.get("PREVIEW_DIR"): tex.save(os.path.join(os.environ["PREVIEW_DIR"], f"{name}_preview.png"))
        fxs = fxs.replace(f'<Mesh file="{mesh}"', f'<Mesh file="{name}.gr2"')
        fxs, n = re.subn(r'(?<![\w\-.])' + re.escape(tex_name) + r'(?![\w])', dds, fxs, flags=re.I)
        if not n:   # el .fxsxml no lista la textura (p. ej. Leopard 2): se anade para que se cargue
            fxs = fxs.replace(f'<Mesh file="{name}.gr2"/>', f'<Mesh file="{name}.gr2"/>\n\t<Texture file="{dds}"/>', 1)
        open(os.path.join(OUT, f"{name}.fxsxml"), "w", encoding="utf-8", newline="").write(fxs)
        files += [dds, f"{name}.gr2", f"{name}.fxsxml"]
        print(f"  {name}: {os.path.basename(gr2_src)} [{inner}] -> {name}.gr2 [{dds}]")
        for tb, rs in art.items(): tables.setdefault(tb, []).extend(rs)
    for name, src_art, srcs, fx in REUSE:
        for s in srcs:
            shutil.copyfile(os.path.join(E22_SRC, s), os.path.join(OUT, os.path.basename(s))); files.append(os.path.basename(s))
        art, _ = clone_art(rows, src_art, name, fx)
        for tb, rs in art.items(): tables.setdefault(tb, []).extend(rs)
    xml = ['<?xml version="1.0" encoding="utf-8"?>', "<!-- Generado por tools/repaint_units.py -->", "<GameData>"]
    for tb, rs in tables.items(): xml += [f"\t<{tb}>"] + ["\t\t" + r for r in rs] + [f"\t</{tb}>"]
    open(os.path.join(OUT, "CustomArt.xml"), "w", encoding="utf-8").write("\n".join(xml + ["</GameData>\n"]))
    mi = glob.glob(glob.escape(MOD) + "/*.modinfo")[0]
    t = open(mi, encoding="utf-8-sig", newline="").read(); nl = "\r\n"
    for rel in [OUT_REL] + OLD_RELS:
        t = re.sub(r'[ \t]*<File md5="[^"]*" import="\d">' + re.escape(rel) + r'/[^<]*</File>\r?\n', "", t)
        t = re.sub(r'[ \t]*<UpdateDatabase>' + re.escape(rel) + r'/[^<]*</UpdateDatabase>\r?\n', "", t)
    ent = "".join(f'    <File md5="" import="1">{OUT_REL}/{n}</File>{nl}' for n in files) + f'    <File md5="" import="0">{OUT_REL}/CustomArt.xml</File>{nl}'
    t = t.replace("  </Files>", ent + "  </Files>", 1)
    t = t.replace("    </OnModActivated>", f"      <UpdateDatabase>{OUT_REL}/CustomArt.xml</UpdateDatabase>{nl}    </OnModActivated>", 1)
    open(mi, "w", encoding="utf-8-sig", newline="").write(t)
    print("ok", "(texturas de prueba)" if PROBE else "", [r[0] for r in REPAINTS] + [r[0] for r in REUSE])

if __name__ == "__main__":
    main()
