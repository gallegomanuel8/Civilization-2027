"""Genera las vistas previas del README (docs/previews/*.png) de los barcos con modelo propio.

Cada imagen junta tres vistas del modelo tal como esta en el mod: desde proa, desde popa y de costado. Se dibujan
sobre fondo claro y con sobremuestreo (ver gr2_mesh.render).

uso: python3 tools/previews.py [F-111 F-101 F-75 L-61 R-11 S-81 Leopardo-2E AV-8B EF-18 C-16 F-35B]
"""
import os, sys
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gr2_mesh as gm

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODELS = os.path.join(ROOT, "Earth 2027 Civilizations (v 1)", "Modelos personalizados")
OUT = os.path.join(ROOT, "docs", "previews")
Z_UP = [(0.9, -0.8, 0.6), (-0.9, 0.8, 0.6), (1, 0, 0.12)]          # plantillas con Z arriba (fragatas)
Y_UP = [(0.9, 0.6, 0.8), (-0.9, 0.6, -0.8), (1, 0.12, 0)]          # plantillas con Y arriba
SHIPS = {"F-111": ("ES_F110.gr2", "ESF110.dds", Z_UP, 2),
         "F-75": ("ES_F75.gr2", "ESF75_.dds", Z_UP, 2),
         "F-101": ("ES_F100.gr2", "ESF100_tex0000000.dds", Z_UP, 2),
         "L-61": ("ES_JCI.gr2", "ESJCI_tex0000.dds", Y_UP, 1),
         "R-11": ("ES_R11.gr2", "ESR11_tex0000.dds", Y_UP, 1),
         "S-81": ("ES_S81.gr2", "ESS81_tex0000.dds", Y_UP, 1),
         "Leopardo-2E": ("ES_LEOPARDO.gr2", "ESLEOPAR.dds", Z_UP, 2),
         "AV-8B": ("ES_HARRIER.gr2", "ESHARRIER_te.dds", Z_UP, 2),
         "EF-18": ("ES_EF18.gr2", "ESEF18_tex.dds", Z_UP, 2),
         "C-16": ("ES_EUROFIGHTER.gr2", "ESEUROFIGHTER_tex0.dds", Z_UP, 2),
         "F-35B": ("ES_F35B.gr2", "ESF35B_te.dds", Z_UP, 2)}
SKIP = ("DMG", "ICE", "CARRIER2")                                    # mallas de daño, hielo y auxiliares

def preview(name, width=1200, gap=20):
    gr2, tex, views, up = SHIPS[name]
    tex = Image.open(os.path.join(MODELS, tex)).convert("RGB")
    only = lambda m: not any(k in m["name"].upper() for k in SKIP)
    ims = [gm.render(os.path.join(MODELS, gr2), tex, view=v, up=up, size=width, only=only) for v in views]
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
