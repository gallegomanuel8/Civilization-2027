"""Genera las vistas previas del README (docs/previews/*.png) de los barcos con modelo propio.

Cada imagen junta tres vistas del modelo tal como esta en el mod: desde proa, desde popa y de costado. Se dibujan
sobre fondo claro y con sobremuestreo (ver gr2_mesh.render).

uso: python3 tools/previews.py [F-111 F-101 F-75 L-61 R-11 R-01 S-81 S-90 Leopardo-2E Leopardo-2EM2 AV-8B EF-18 C-16 F-35B FCAS Predator-B ScanEagle Tigre NH90 Pizarro BRIPAC-mecanizada Centauro VAMTAC-Spike Dragon M109 M60 FT-17 Patriot Teruel Boinas-Verdes Infanteria-de-Marina BRIPAC]
"""
import os, sys
from PIL import Image, ImageChops
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gr2_mesh as gm

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODELS = os.path.join(ROOT, "Earth 2027 Civilizations (v 1)", "Modelos personalizados")
OUT = os.path.join(ROOT, "docs", "previews")
Z_UP = [(0.9, -0.8, 0.6), (-0.9, 0.8, 0.6), (1, 0, 0.12)]          # plantillas con Z arriba (fragatas)
SOLDADO = [(-0.6, -1, 0.2), (0.8, 0.8, 0.3), (1, -0.35, 0.1)]       # de frente por la derecha (emblema), de espaldas (mochila) y por la izquierda (bandera)
Y_UP = [(0.9, 0.6, 0.8), (-0.9, 0.6, -0.8), (1, 0.12, 0)]          # plantillas con Y arriba
SHIPS = {"F-111": ("ES_F110.gr2", "ESF110.dds", Z_UP, 2),
         "F-75": ("ES_F75.gr2", "ESF75_.dds", Z_UP, 2),
         "F-101": ("ES_F100.gr2", "ESF100_tex0000000.dds", Z_UP, 2),
         "L-61": ("ES_JCI.gr2", "ESJCI_tex0000.dds", Y_UP, 1),
         "R-11": ("ES_R11.gr2", "ESR11_tex0000.dds", Y_UP, 1),
         "R-01": ("ES_R01.gr2", "ESR01_tex0000.dds", Y_UP, 1),
         "R-21": ("ES_R21.gr2", "ESR21_tex0000.dds", Y_UP, 1),
         "S-81": ("ES_S81.gr2", "ESS81_tex0000.dds", Y_UP, 1),
         "S-90": ("ES_S90.gr2", "ESS90_tex0000.dds", Y_UP, 1),
         "Leopardo-2E": ("ES_LEOPARDO.gr2", "ESLEOPAR.dds", Z_UP, 2),
         "Leopardo-2EM2": ("ES_LEO2EM2.gr2", "ESLEO2EM.dds", Z_UP, 2),
         "AV-8B": ("ES_HARRIER.gr2", "ESHARRIER_te.dds", Z_UP, 2),
         "EF-18": ("ES_EF18.gr2", "ESEF18_tex.dds", Z_UP, 2),
         "C-16": ("ES_EUROFIGHTER.gr2", "ESEUROFIGHTER_tex0.dds", Z_UP, 2),
         "F-35B": ("ES_F35B.gr2", "ESF35B_te.dds", Z_UP, 2),
         "FCAS": ("ES_FCAS.gr2", "ESFCAS_te.dds", Z_UP, 2),
         "Predator-B": ("ES_PREDATOR.gr2", "ESPREDATOR_tex000000.dds", Z_UP, 2),
         "ScanEagle": ("ES_SCANEAGLE.gr2", "ESS.dds", Z_UP, 2),
         "Tigre": ("ES_TIGRE.gr2", "ESTIGRE_te.dds", Y_UP, 1),
         "NH90": ("ES_NH90.gr2", "ESNH90_te.dds", Z_UP, 2),
         "Pizarro": ("ES_PIZARRO.gr2", "ESPIZARRO_tex0000.dds", Z_UP, 2),
         "BRIPAC-mecanizada": ("ES_BRIPAC_MEC.gr2", "ESBRIPACMEC_tex00.dds", Z_UP, 2),
         "Centauro": ("ES_CENTAURO.gr2", "ESCENTAURO_tex000.dds", Z_UP, 2),
         "VAMTAC-Spike": ("ES_SPIKE.gr2", "ESSPIKE_tex000000.dds", Z_UP, 2),
         "Taurus": ("ES_TAURUS.gr2", "ESTAURUS_.dds", Z_UP, 2),
         "Dragon": ("ES_DRAGON.gr2", "ESDRAG.dds", Z_UP, 2),
         "M109": ("ES_M109.gr2", "ESM109_tex00000000.dds", Z_UP, 2),
         "M60": ("ES_M60.gr2", "ESM.dds", Z_UP, 2),
         "FT-17": ("ES_FT17.gr2", "ESF.dds", Z_UP, 2),
         "Patriot": ("ES_ROLAND.gr2", "ESROLAND_tex.dds", Z_UP, 2),
         "Teruel": ("ES_TERUEL.gr2", "ESTERUEL_tex000000000000000.dds", Z_UP, 2),
         "Boinas-Verdes": ("ES_BOINAS.gr2", "ESBOINAS_tex0000000000000000.dds", SOLDADO, 2),
         "Infanteria-de-Marina": ("ES_INFMARINA.gr2", "ESINFMARINA_tex0000000000000.dds", SOLDADO, 2),
         "BRIPAC": ("ES_BRIPAC.gr2", "ESBRIPAC_tex0000000000000000.dds", SOLDADO, 2),
         "La-Legion": ("ES_LEGION.gr2", "ESLEGION_tex0000000000000000.dds", SOLDADO, 2)}
SKIP = ("DMG", "ICE", "CARRIER2")                                    # mallas de daño, hielo y auxiliares

def palas_tigre(meshes):
    """Palas de los dos rotores del Tigre. En el mod no van en la malla (las dibuja el juego, girando): aqui se añaden para que se vea completo."""
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "ships"))
    import tigre
    tigre.PALAS = True
    m = max(meshes, key=lambda m: len(m["pos"])); uv = m["uv"][max(range(len(m["pos"])), key=lambda i: m["pos"][i][1] - abs(m["pos"][i][2]) * .2)]    # verde del plato del rotor
    pos, tris = [], []
    for f in tigre.build().faces:
        if not str(f["chart"]).startswith(("pala", "pcola")): continue
        n = len(pos); pos += [(x, z, -y) for x, y, z in f["pts"]]; tris += [(n, n + k, n + k + 1) for k in range(1, len(f["pts"]) - 1)]
    return dict(m, name="palas", pos=pos, uv=[uv] * len(pos), tris=tris)
def palas_nh90(meshes):
    """Lo mismo para el NH90: cada pieza toma el color del punto de la textura que mas se le parece."""
    import numpy as np
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "ships"))
    import nh90
    nh90.PALAS = True
    m = max(meshes, key=lambda m: len(m["pos"])); T = np.asarray(Image.open(os.path.join(MODELS, "ESNH90_te.dds")).convert("RGB")).astype(int)
    def tono(k): y, x = divmod(int(abs(T - np.array(nh90.COLOURS[k])).sum(2).argmin()), T.shape[1]); return (x + .5) / T.shape[1], (y + .5) / T.shape[0]
    uv = {k: tono(k) for k in ("pala", "pala_c", "rojo")}
    pos, uvs, tris = [], [], []
    for f in nh90.build().faces:
        if not str(f["chart"]).startswith(("pala", "pcola")): continue
        n = len(pos); pos += f["pts"]; uvs += [uv[f["kind"]]] * len(f["pts"]); tris += [(n, n + k, n + k + 1) for k in range(1, len(f["pts"]) - 1)]
    return dict(m, name="palas", pos=pos, uv=uvs, tris=tris)
EXTRA = {"Tigre": palas_tigre, "NH90": palas_nh90}

def preview(name, width=1200, gap=20):
    gr2, tex, views, up = SHIPS[name]
    tex = Image.open(os.path.join(MODELS, tex)).convert("RGB")
    only = lambda m: not any(k in m["name"].upper() for k in SKIP)
    ms = gm.Granny(os.path.join(MODELS, gr2)).meshes()
    if name in EXTRA: ms.append(EXTRA[name](ms))
    ims = [gm.render(os.path.join(MODELS, gr2), tex, view=v, up=up, size=width, meshes=ms, only=only) for v in views]
    if views is SOLDADO:                                              # figura de pie: las tres vistas en fila, recortadas
        ims = [i.crop(ImageChops.difference(i, Image.new("RGB", i.size, i.getpixel((i.width - 1, 0)))).getbbox()) for i in (j.convert("RGB") for j in ims)]
        k = min(1, (width - gap * 4) / sum(i.width for i in ims)); ims = [i.resize((int(i.width * k), int(i.height * k)), Image.LANCZOS) for i in ims]
        fila = Image.new("RGB", (width, max(i.height for i in ims) + gap * 2), gm.BG); x = (width - sum(i.width for i in ims) - gap * 2) // 2
        for i in ims: fila.paste(i, (x, fila.height - gap - i.height)); x += i.width + gap
        ims = [fila]
    out = Image.new("RGB", (width, sum(i.height for i in ims) + gap * (len(ims) - 1)), gm.BG)
    y = 0
    for im in ims:
        out.paste(im, (0, y)); y += im.height + gap
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, f"{name}.png")
    out.save(path, optimize=True)
    return path

if __name__ == "__main__":
    for n in sys.argv[1:] or list(SHIPS):
        print(preview(n))
