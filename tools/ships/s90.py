"""S-90, el sucesor del S-80, para tools/shipgen.py. Es un diseño imaginado para el mod: del S-90 de verdad no hay planos publicados.

Parte del S-81 medido en fotos (s81.py): mismo casco, mismos timones de popa y mismas marcas, con un tramo recto mas por detras de la vela
y todo un 8 % mayor. Lo que cambia: doce lanzadores verticales de misiles a ras de cubierta, vela mas baja y larga sin timones, timones de
proa en el casco, helice carenada y pintura negra azulada.

Las medidas van en metros del S-80 (x + = babor, m desde la popa, z desde el eje del casco), como en s81.py; build() lo agranda todo al final.
"""
import math
import numpy as np
from PIL import Image, ImageDraw
import shipgen as sg
import s81 as base
from s81 import cara, tubo, cupula, caja, ala, curva, raya, tramo, mezcla, oscurece, ruido, cifra, normales

CORTE, MAS, ESCALA = 31.5, 6.4, 1.08               # donde se alarga el casco, cuanto (m) y aumento final
POPA, PROA = -.9, 80.81 + MAS
CENTRO = 2.5                                        # centro de la eslora, el mismo que el del S-81
def enbase(m): return np.where(m <= CORTE, m, np.maximum(CORTE, m - MAS)) if isinstance(m, np.ndarray) else m if m <= CORTE else max(CORTE, m - MAS)
def lomo(m): return curva(base.PERFIL, enbase(m), 1)

# ------------------------------------------------------------------------------------------------------------------ casco
EST = [m for m in base.MM if m < 31] + [CORTE, 36.0, 41.0] + [m + MAS for m in base.MM if m > 34]
def casco(S):
    R = [(m, base.anillo(enbase(m))) for m in EST]
    for (ma, A), (mb, B) in zip(R, R[1:]):
        t = "p" if mb <= CORTE + .01 else "c" if mb <= 59 else "a"
        for sx in (1, -1):
            for i in range(len(A) - 1):
                P = [(sx * A[i][0], ma, A[i][1]), (sx * A[i + 1][0], ma, A[i + 1][1]), (sx * B[i + 1][0], mb, B[i + 1][1]), (sx * B[i][0], mb, B[i][1])]
                key = "lomo_" + t if i >= 13 else "fondo_" + t if i < 3 else "costado_%s%s" % ("b" if sx > 0 else "e", t)
                for T in ([P[0], P[1], P[2]], [P[0], P[2], P[3]]): cara(S, T, "casco", (0, (ma + mb) / 2, 0), "cono_%d" % (i // 5 * sx) if mb < 2.61 else "nariz" if ma > 79.2 + MAS else key)
    a = R[0][1]; r = [(x, 1.0, z) for x, z in a] + [(-x, 1.0, z) for x, z in a[::-1][1:-1]]
    for p, q in zip(r, r[1:] + r[:1]): cara(S, [p, q, (0, 1.0, 0)], "casco", (0, 5, 0), "tapas")

# --------------------------------------------------------------------------------------------------- lanzadores verticales
TUBOS = [(s * .80, 43.5 - 1.70 * k) for k in range(6) for s in (1, -1)]       # dos filas de seis, a popa de la vela
R_TAPA = .59
CAMPO = (TUBOS[-1][1] - .95, TUBOS[0][1] + .95, 1.52)                          # zona de los lanzadores: de, a, semiancho
def _casco_en(x, m):
    """Altura del casco a semiancho x."""
    A = [(w, z) for w, z in base.anillo(enbase(m)) if z > .5][::-1]; return float(np.interp(abs(x), [w for w, _ in A], [z for _, z in A]))
def lanzadores(S):
    """Tapas a ras de cubierta: siguen la curva del casco y solo asoman 3 cm, para que se dibujen por encima de el."""
    for q, (x, m) in enumerate(TUBOS):
        def an(r, h, n=24): return [(a, b, _casco_en(a, m) + h) for a, b in ((x + r * math.cos(2 * math.pi * k / n), m + r * math.sin(2 * math.pi * k / n)) for k in range(n))]
        A, B, C = an(R_TAPA + .03, -.02), an(R_TAPA, .03), an(R_TAPA * .5, .035); c = (x, m, _casco_en(x, m) + .035)
        for k in range(24):
            j = (k + 1) % 24; cara(S, [A[k], A[j], B[j], B[k]], "brocal", (x, m, 3), "cantos")
            for T in ([B[k], B[j], C[j]], [B[k], C[j], C[k]], [C[k], C[j], c]): cara(S, T, "tapa", (x, m, 0), "tapa_%d" % q)

# ------------------------------------------------------------------------------------------------------------------ vela
# altura, canto de popa, semiancho y canto de proa. Mas baja y larga que la del S-80, y tendida hacia delante por abajo
VELA = ((3.62, 50.3, 2.02, 70.6), (3.98, 50.35, 1.86, 69.2), (4.28, 50.4, 1.68, 67.7), (4.62, 50.5, 1.54, 66.5), (5.10, 50.65, 1.45, 65.6), (5.80, 50.9, 1.39, 64.9), (6.70, 51.3, 1.34, 64.35), (7.50, 51.7, 1.27, 63.95),
        (8.05, 52.0, 1.17, 63.6), (8.42, 52.3, 1.02, 63.2), (8.64, 52.7, .82, 62.7), (8.77, 53.2, .58, 62.0), (8.83, 54.0, .30, 61.0))
PERF = (0, .004, .015, .035, .065, .11, .17, .25, .35, .46, .57, .68, .78, .87, .94, .985, 1)
def grueso(u): return max(0, 10 * (.2969 * math.sqrt(u) - .1260 * u - .3516 * u * u + .2843 * u ** 3 - .1036 * u ** 4))
def vela(S):
    C = [[(w * grueso(u), b - (b - a) * u, z) for u in PERF] + [(-w * grueso(u), b - (b - a) * u, z) for u in PERF[::-1][1:-1]] for z, a, w, b in VELA]; n = len(C[0]); k0 = len(VELA) - 4
    for q, (A, B) in enumerate(zip(C, C[1:])):
        for i in range(n):
            j = (i + 1) % n; z = "vela_t" if q >= k0 else "vela_b" if A[i][0] + A[j][0] > 0 else "vela_e"; m = (A[i][1] + A[j][1]) / 2
            for P in ([A[i], A[j], B[j]], [A[i], B[j], B[i]]): cara(S, P, "vela", (0, min(61, max(54, m)), 2.0 if q < k0 else 7.5), z)
    T = C[-1]
    for i in range(n // 2):
        a, b, c, d = T[i], T[i + 1], T[(n - i - 1) % n], T[(n - i) % n]
        for P in (([a, b, c], [a, c, d]) if i else ([a, b, c],)): cara(S, P, "vela", (0, 57, 5), "vela_t")

MASTILES = dict(snorkel=55.1, comunicaciones=56.7, optronico=58.0, optronico2=59.25)
def mastiles(S):
    """Mastiles izados, mas cortos que los del S-80 y con dos optronicos; la bandera va en su asta, sobre el puente."""
    m = MASTILES["snorkel"]; tubo(S, (0, m, 8.4), (0, m, 11.6), .42, "mast", "mast1", 14); caja(S, (0, m + .03, 11.78), (.46, .64, .18))
    m = MASTILES["comunicaciones"]; x = .12; tubo(S, (x, m, 8.4), (x, m, 9.5), .25, "cabeza", "cabeza2", 12, False); tubo(S, (x, m, 9.5), (x, m, 11.9), .25, "mast", "mast3", 12, False); tubo(S, (x, m, 11.9), (x, m, 12.2), .275, "cabeza", "cabeza3", 12); tubo(S, (x, m, 12.2), (x, m, 12.65), .25, "domo", "domo", 12, False); cupula(S, (x, m, 12.65), .25, .24, "domo", "domo", 12)
    for k, h, x in (("optronico", 12.9, -.16), ("optronico2", 11.5, .16)):
        m = MASTILES[k]; tubo(S, (x, m, 8.4), (x, m, h - .5), .24, "mast", "mast_" + k, 10); tubo(S, (x, m, h - .5), (x, m, h), .30, "cabeza", "cab_" + k, 12); cupula(S, (x, m, h), .30, .26, "cabeza", "cab_" + k, 12)
    m = 61.7; tubo(S, (0, m, 8.5), (0, m, 11.55), .045, "cabeza", "asta", 6)
    for s in (1, -1): cara(S, [(s * .015, m - .05, 10.35), (s * .015, m - 1.70, 10.35), (s * .015, m - 1.70, 11.45), (s * .015, m - .05, 11.45)], "bandera", (-s, m - .8, 10.9), "bandera%d" % s)

# ------------------------------------------------------------------------------------------------------------------ timones
def timones(S):
    k0 = len(S.faces); base.timones(S)                       # los de popa y el sonar remolcado, iguales que en el S-81; los de la vela, fuera
    S.faces[k0:] = [f for f in S.faces[k0:] if (base.Y0 - f["pts"][0][1]) / base.U < 30]
    for s in (1, -1):                                        # timones de proa, en el casco
        ala(S, ((3.0, 76.0, 78.9, .25), (3.55, 76.0, 78.9, .24), (4.2, 76.05, 78.75, .20), (5.4, 76.15, 78.45, .14), (6.1, 76.25, 78.25, .10), (6.32, 76.55, 78.05, .06), (6.40, 76.95, 77.75, .02)), lambda d, g, s=s: (s * d, 1.70 + g), lambda n, s=s: ("proa_t%d" if n[2] > 0 else "proa_f%d") % s)

def popa(S):
    """Helice carenada: un anillo fijo con sus aletas y, dentro, el rotor, que gira con el hueso de la helice. Es supuesta."""
    n = 32; PE, PI = ((-.9, 1.56), (-.5, 1.68), (.2, 1.83), (1.0, 1.92), (1.7, 1.92), (2.1, 1.84), (2.25, 1.74)), ((2.25, 1.74), (2.12, 1.66), (1.6, 1.62), (.6, 1.58), (-.3, 1.50), (-.9, 1.48))
    R = lambda m, r: [(r * math.cos(2 * math.pi * k / n), m, r * math.sin(2 * math.pi * k / n)) for k in range(n)]
    for T, fuera in ((PE, True), (PI, False)):
        for (a, ra), (b, rb) in zip(T, T[1:]):
            A, B = R(a, ra), R(b, rb)
            for k in range(n):
                j = (k + 1) % n; p = base.med([A[k], A[j]]); c = (0, (a + b) / 2, 0) if fuera else (p[0] * 3, (a + b) / 2, p[2] * 3)
                cara(S, [A[k], A[j], B[j], B[k]], "anillo" if fuera else "dentro", c, "anillo_%d" % (k * 4 // n) if fuera else "tapas")
    A, B = R(-.9, 1.56), R(-.9, 1.48)
    for k in range(n): j = (k + 1) % n; cara(S, [A[k], A[j], B[j], B[k]], "dentro", (0, 5, 0), "cantos")
    for k in range(8):                                       # aletas fijas entre el casco y el anillo
        w = math.pi / 8 + math.pi / 4 * k; c, s = math.cos(w), math.sin(w)
        for g in (1, -1): cara(S, [(r * c - g * .04 * s, m, r * s + g * .04 * c) for r, m in ((.45, 1.15), (1.62, 1.15), (1.66, 1.85), (.65, 1.85))], "dentro", (-g * -s * -5, 1.5, -g * c * 5), "tapas")
    k0 = len(S.faces); U, Y, AX = base.U, base.Y, base.AXIS
    tubo(S, (0, 1.1, 0), (0, -.35, 0), (.45, .34), "buje", "buje", 14, False); tubo(S, (0, -.35, 0), (0, -.95, 0), (.34, .05), "buje", "buje", 14)
    for k in range(9):
        f = 2 * math.pi * k / 9; st = []
        for i in range(5):
            u = i / 4; r = .34 + (1.45 - .34) * u; a = f + .35 * u ** 1.5; w = .46 - .10 * u; t = .95 - .25 * u; c, s = math.cos(a), math.sin(a)
            p = lambda o: (r * c - o * math.cos(t) * s, .35 + o * math.sin(t), r * s + o * math.cos(t) * c); st.append((p(-w), p(w)))
        for (a1, b1), (a2, b2) in zip(st, st[1:]):
            for g, P in ((1, [a1, b1, b2, a2]), (-1, [a1, a2, b2, b1])): S.face([base.Q(*p) for p in P], "prop", base.Q(0, .35 - 4 * g, 0)); S.faces[-1]["esc"] = .6
    for f in S.faces[k0:]: f["bone_name"] = "Bone_Prop"

# sonar de costado: el del S-81, estirado en proporcion a la eslora y a la misma distancia relativa de la proa
ESTIRA = PROA / 80.81
F0, F1 = PROA - (80.81 - base.FLANCO[0][0]) * ESTIRA, base.FLANCO[0][0]
def del_s81(m): return F1 + (m - F0) / ESTIRA                                  # de metros de aqui a los del sonar del S-81
def flanco(S):
    k0 = len(S.faces); base.flanco(S)
    for f in S.faces[k0:]:
        f["pts"] = [(x, base.Y(F0 + ((base.Y0 - y) / base.U - F1) * ESTIRA), z) for x, y, z in f["pts"]]; n = f["n"]; f["n"] = sg.norm((n[0], n[1] / ESTIRA, n[2]))

ESC = {"lomo_c": 1.3, "tapa_": 1.5, "fondo": .45}
def build():
    S = sg.Ship(); casco(S); lanzadores(S); vela(S); mastiles(S); timones(S); flanco(S); popa(S)
    for m in (20.5, 70.0): z = lomo(m); tubo(S, (0, m, z - .1), (0, m, z + .34), .15, "cabeza", "hidro%d" % m, 8, False); cupula(S, (0, m, z + .34), .15, .13, "cabeza", "hidro%d" % m, 8, 2)
    yc = base.Y((POPA + PROA) / 2)
    for f in S.faces:
        f["bone_name"] = f.get("bone_name") or "Bone_Root"; f["esc"] = next((v for k, v in ESC.items() if str(f["chart"]).startswith(k)), f.get("esc", 1.0))
        f["pts"] = [(x * ESCALA, CENTRO + (y - yc) * ESCALA, base.AXIS + (z - base.AXIS) * ESCALA) for x, y, z in f["pts"]]
    return S
def enmetros(P):
    """De la malla acabada a los metros de este archivo."""
    return P[..., 0] / (base.U * ESCALA), (POPA + PROA) / 2 - (P[..., 1] - CENTRO) / (base.U * ESCALA), (P[..., 2] - base.AXIS) / (base.U * ESCALA)

# ------------------------------------------------------------------------------------------------------------------ pintura
GRIME = .8
COLOURS = {"casco": (37, 42, 50), "vela": (36, 41, 49), "tapa": (52, 56, 62), "brocal": (24, 26, 29), "timon": (40, 44, 51), "flanco": (60, 63, 67), "anillo": (44, 48, 54), "dentro": (26, 28, 31),
           "sonar": (30, 33, 37), "buje": (96, 92, 80), "prop": (112, 96, 64), "mast": (150, 153, 154), "domo": (112, 117, 120), "cabeza": (30, 32, 35), "cabeza_top": (30, 32, 35), "bandera": (170, 30, 36)}
PLAIN = set(COLOURS)
BLANCO, NEGRO, CRISTAL = (198, 201, 200), (12, 13, 15), (86, 100, 114)
def suave_(a, b, v): k = np.clip((v - a) / (b - a), 0, 1); return k * k * (3 - 2 * k)
def azula(T):
    """Del gris antracita del S-81 a negro azulado, sin tocar las marcas blancas."""
    lum = T.mean(-1, keepdims=True); k = np.clip((120 - lum) / 50, 0, 1); return T * (1 - k) + k * T * (np.array(COLOURS["casco"]) / np.array(base.COLOURS["casco"]))
def losetas(T, u, v, P):
    """Losetas que absorben el sonido: juntas finas y tono algo distinto en cada una."""
    a, b = 1.20, .80; i, j = np.floor(u / a), np.floor(v / b); h = np.modf(np.abs(np.sin(i * 12.9898 + j * 78.233) * 43758.5453))[0]
    T = T * (1 + .11 * (h - .5))[..., None]; return oscurece(T, np.maximum(raya(np.mod(u, a), a / 2, .022), raya(np.mod(v, b), b / 2, .022)), .20)
TRAZOS = {"S": ((0, 0, 1, .18), (0, .41, 1, .59), (0, .82, 1, 1), (0, .5, .24, 1), (.76, 0, 1, .5)),
          "-": ((.1, .41, .9, .59),),
          "9": ((0, 0, 1, .18), (0, .41, 1, .59), (0, .82, 1, 1), (0, .5, .24, 1), (.76, 0, 1, 1)),
          "1": ((.38, 0, .62, 1), (.16, .78, .5, .94), (.16, 0, .84, .16))}      # los trazos de cada letra del numeral
def letrero(u, v, txt, h):
    """Mascara de un letrero de altura h centrado en (0, 0); u hacia la derecha del que lee."""
    w, paso = h * .58, h * .76; M = 0
    for k, c in enumerate(txt):
        a = (u - (k - (len(txt) - 1) / 2) * paso) / w + .5; b = v / h + .5
        for x0, y0, x1, y1 in TRAZOS[c]: M = np.maximum(M, tramo(a, x0, x1, .03 / w) * tramo(b, y0, y1, .03 / h))
    return M

def pinta_casco(x, m, z, N, G):
    ax = np.abs(x); campo = (z > 3.6) * (ax < 1.75) * (m > CAMPO[0] - .6) * (m < CAMPO[1] + .6)
    mb = np.where(campo > 0, CORTE, enbase(m)); T = azula(base.pinta_casco(x, mb, z, N, G))             # sin las escotillas del S-81 donde van los lanzadores
    v = np.arctan2(ax, z) * 3.65; lo = (1 - suave_(77, 81, m))[..., None] * ((ax > 1.66) | (z < 1.9))[..., None]; T = T * (1 - lo) + losetas(T, m, v, G) * lo      # en la punta de la proa las losetas se pierden
    for f in (34.4, 37.9): T = oscurece(T, raya(m, f, .022) * (z > -2.4), .34)
    T = mezcla(T, (120, 124, 126), .55 * raya(ax, 1.52, .028) * (z > 3) * (tramo(m, 12.0, 29.4) + tramo(m, 70.8, 81.4)))           # borde claro de la zona de paso
    a, b, w = CAMPO; T = oscurece(T, (z > 3.6) * np.clip(raya(ax, w, .022) * tramo(m, a, b) + (raya(m, a, .022) + raya(m, b, .022)) * (ax < w), 0, 1), .6)       # junta de la zona de lanzadores
    for k in range(5): T = oscurece(T, (z > 3.6) * raya(m, 42.65 - 1.70 * k, .018) * (ax < w), .35)
    for tx, tm in TUBOS:
        if m.max() > tm - 1 and m.min() < tm + 1: T = oscurece(T, (z > 3.6) * raya(np.hypot(x - tx, m - tm), R_TAPA + .055, .035), .75)        # rendija alrededor de cada tapa
    return T
def pinta_tapa(x, m, z, N, G, q):
    tx, tm = TUBOS[q]; u, v = x - tx, m - tm; d = np.hypot(u, v); T = np.empty(x.shape + (3,)); T[:] = COLOURS["tapa"]; T = T * (1 + .05 * ruido(G, (.3, .3, .3), 61) + .05 * ruido(G, (.09, .09, .09), 52, 1))[..., None]
    T = oscurece(T, raya(d, .47, .016), .45); return mezcla(T, (96, 100, 105), .55 * raya(d, R_TAPA - .03, .018))
def pinta_vela(x, m, z, N, G):
    ax = np.abs(x); T = np.empty(x.shape + (3,)); T[:] = COLOURS["vela"]; T = T * (1 + .05 * ruido(G, (2, 1.8, 1.2), 15) + .02 * ruido(G, (.1, .1, .1), 16, 1))[..., None]; lado = np.abs(N[..., 0]) > .5; techo = N[..., 2] > .6
    T = np.where(((z > 4.5) & lado)[..., None], losetas(T, m, z * 1.0, G), T)
    for f in (53.2, 56.2, 62.0): T = oscurece(T, raya(m, f, .02) * tramo(z, 4.5, 8.3), .35)
    T = oscurece(T, raya(z, 4.50 + .5 * np.clip((m - 64.0) / 3, 0, 1), .03), .45)
    re = tramo(m, 53.5, 55.0) * tramo(z, 7.25, 7.95) * lado; T = mezcla(T, NEGRO, re); T = mezcla(T, (62, 66, 71), re * np.clip(sum(raya(m, 53.5 + .25 * k, .026) for k in range(1, 6)) + sum(raya(z, 7.25 + .175 * k, .022) for k in range(1, 4)), 0, 1))     # rejilla
    fr = tramo(m, 62.55, 63.62) * tramo(z, 7.62, 8.02) * (ax < 1.0); T = mezcla(T, (58, 63, 68), tramo(z, 7.58, 8.06) * (m > 62.45) * (ax < 1.05) * (N[..., 2] < .8)); T = mezcla(T, CRISTAL, tramo(z, 7.64, 8.00) * (m > 62.55) * (ax < 1.0) * (N[..., 2] < .8) * (1 - np.clip(sum(raya(ax, c, .022) for c in (0, .22, .44, .64, .80)), 0, 1)))   # cristales del puente
    T = oscurece(T, (raya(m, 60.9, .03) + raya(m, 62.4, .03)) * techo * (ax < .45) + raya(ax, .45, .03) * techo * tramo(m, 60.9, 62.4) + raya(x, 0, .02) * techo * tramo(m, 60.9, 62.4), .6)      # compuertas del puente
    for c in MASTILES.values(): T = oscurece(T, raya(np.hypot(x, m - c), .50, .03) * techo, .5)
    T = oscurece(T, (raya(m, 62.9, .025) + raya(m, 63.6, .025)) * tramo(z, 4.9, 6.4) * lado + (raya(z, 4.9, .025) + raya(z, 6.4, .025)) * tramo(m, 62.9, 63.6) * lado, .45)      # puerta
    s = np.where(x > 0, 1, -1); return mezcla(T, BLANCO, .88 * letrero((58.6 - m) * -s * -1, z - 6.35, "S-91", 1.15) * lado)     # numeral, legible por las dos bandas
def pinta_timon(x, m, z, N, G, key):
    T = np.empty(x.shape + (3,)); T[:] = COLOURS["timon"]; T = T * (1 + .05 * ruido(G, (.8, .8, .8), 31) + .02 * ruido(G, (.1, .1, .1), 32, 1))[..., None]
    if key.startswith("aleta"):                             # como en el S-81: parte movil, mas clara
        ax = np.abs(x); b = np.interp(ax, (1.45, 2.3, 3.6, 4.56, 5.25, 5.75, 5.9), (3.50, 3.38, 3.32, 3.35, 3.72, 3.90, 3.86)); T = mezcla(T, (84, 89, 95), tramo(b - m, .02, 9)); T = oscurece(T, raya(m, b, .035), .75); T = mezcla(T, (62, 67, 73), .5 * raya(ax, 2.55, .02) * (m > b)); return oscurece(T, raya(ax, 5.05, .02) * (m < b), .4)
    if key.startswith("timon"):                             # timones verticales, con las marcas de calado y el aviso de helice
        T = T * .9; T = oscurece(T, raya(m, 5.68, .025) * tramo(np.abs(z), 2.2, 5.7), .45)
        if key.startswith("timon_a"):
            for q in range(8): T = mezcla(T, BLANCO, .92 * cifra((4.97 - m) * 1.1, (z - (1.88 + 1.42 * q / 7)) * 1.35, q))
            u, v = m - 3.68, z - 5.60; a = np.arctan2(v, u); r = np.hypot(u, v); T = mezcla(T, BLANCO, (r < .13) * (np.cos(3 * (a - math.pi / 2)) > .35) * (m > 3.4)); T = mezcla(T, BLANCO, .8 * (tramo(m, 3.92, 4.22) * raya(z, 5.62, .05) * tramo(np.abs((m * 9) % 1 - .5), 0, .3, .1) + tramo(m, 3.92, 4.22) * raya(z, 5.52, .015)))      # aspas de aviso de helice
        return T
    ax = np.abs(x); return oscurece(T, raya(ax, 3.95, .03) + raya(m, 76.9, .025) * (ax > 3.95), .6)
def pinta_flanco(x, m, z, N, G):
    T = np.empty(x.shape + (3,)); T[:] = COLOURS["flanco"]; T = T * (1 + .035 * ruido(G, (.8, .8, .8), 31) + .02 * ruido(G, (.1, .1, .1), 32, 1))[..., None]; v = del_s81(m)
    for f in np.arange(45.0, 69, 4.0): T = oscurece(T, raya(v, f, .025), .4)
    return mezcla(oscurece(T, raya(z, -.98, .02), .3), (48, 50, 53), .5 * np.clip((-1.4 - z) / 1.2, 0, 1))

def extra(img, d, charts, density, to_px):
    """Como en s81.py: cada punto de la textura se lleva a su sitio en el submarino y alli se decide su color."""
    K = 2
    for c in charts:
        if c.get("liso"): continue
        e = density * c["k"] * K; w, h = int(math.ceil(c["w"])) * K + 4, int(math.ceil(c["h"])) * K + 4; P = np.zeros((h, w, 3)); N = np.zeros((h, w, 3)); hay = np.zeros((h, w), bool); R, V = np.array(c["R"]), np.array(c["U"]); k = c["faces"][0]["kind"]; key = str(c["key"])
        for f in c["faces"]:
            X = np.array(f["pts"], float); q = np.stack([(X @ R - c["x0"]) * e + 2, (c["y1"] - X @ V) * e + 2], 1); x0, y0 = np.maximum(np.floor(q.min(0)).astype(int) - 1, 0); x1, y1 = np.ceil(q.max(0)).astype(int) + 2; x1, y1 = min(x1, w), min(y1, h)
            if x1 <= x0 or y1 <= y0: continue
            m = Image.new("L", (int(x1 - x0), int(y1 - y0)), 0); ImageDraw.Draw(m).polygon([(a - x0, b - y0) for a, b in q], fill=255, outline=255); yy, xx = np.nonzero(np.asarray(m))
            P[yy + y0, xx + x0] = np.c_[xx + x0 + .5, yy + y0 + .5, np.ones(len(xx))] @ np.linalg.lstsq(np.c_[q, np.ones(len(q))], X, rcond=None)[0]; N[yy + y0, xx + x0] = f["n"]; hay[yy + y0, xx + x0] = True
        x, m, z = enmetros(P); G = np.stack([x, m, z], -1); T = np.empty(P.shape); T[:] = COLOURS[k]; T = T * (1 + .035 * ruido(G, (.8, .8, .8), 31) + .02 * ruido(G, (.1, .1, .1), 32, 1))[..., None]
        if k == "casco": T = pinta_casco(x, m, z, N, G)
        elif k == "tapa": T = pinta_tapa(x, m, z, N, G, int(key.split("_")[1]))
        elif k == "vela": T = pinta_vela(x, m, z, N, G)
        elif k == "timon": T = pinta_timon(x, m, z, N, G, key)
        elif k == "flanco": T = pinta_flanco(x, m, z, N, G)
        elif k == "anillo": T = oscurece(T, raya(m, 1.1, .03) + raya(m, -.35, .03), .5)
        elif k == "mast":
            n = ruido(G, (.15, .15, .30), 41, 1); T = mezcla(T, (78, 84, 90), np.clip((n - .20) * 12, 0, 1)); T = mezcla(T, (118, 123, 127), np.clip((-.34 - n) * 14, 0, 1) * .7)
        elif k == "bandera":
            a = (z - 10.35) / 1.1; u = 60.86 - m; T[:] = (170, 30, 36); T = mezcla(T, (232, 182, 34), tramo(a, .25, .75, .01)); v = a - .5
            T = mezcla(T, (158, 36, 40), tramo(np.abs(u), 0, .10, .01) * tramo(v, -.13, .10, .01)); T = mezcla(T, (210, 200, 188), tramo(np.abs(np.abs(u) - .15), 0, .022, .01) * tramo(v, -.12, .10, .01)); T = mezcla(T, (176, 116, 30), tramo(np.abs(u), 0, .08, .01) * tramo(v, .11, .17, .01))
        lleno = np.clip(T, 0, 255) * hay[..., None]; W2, H2 = w // 2, h // 2; s = lleno[:H2 * 2, :W2 * 2].reshape(H2, 2, W2, 2, 3).sum((1, 3)); n = hay[:H2 * 2, :W2 * 2].reshape(H2, 2, W2, 2).sum((1, 3)); o = np.asarray(img).copy(); X0, Y0_ = int(c["px"]) - 1, int(c["py"]) - 1; zz = n > 0; reg = o[Y0_:Y0_ + H2, X0:X0 + W2]; zz = zz[:reg.shape[0], :reg.shape[1]]; reg[zz, :3] = s[:reg.shape[0], :reg.shape[1]][zz] / n[:reg.shape[0], :reg.shape[1]][zz][:, None]; img.paste(Image.fromarray(o))
