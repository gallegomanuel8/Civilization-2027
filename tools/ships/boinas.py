"""Boinas Verdes del Mando de Operaciones Especiales (MOE), para tools/shipgen.py.

El soldado sigue siendo el paracaidista animado del juego: de WAWUU_USA_SpecialForces.gr2 se toman tal cual los vertices, las normales y los pesos de hueso
del cuerpo, el correaje y la mochila, asi que las 31 animaciones no se tocan. Solo cambian tres cosas:
  - la boina y el fusil, que son piezas nuevas atadas a un solo hueso cada una ("Base HumanNeck2" y "gun");
  - el despliegue de la textura, que ya no comparte sitio entre el lado izquierdo y el derecho;
  - la pintura, que se calcula por la posicion de cada punto en el soldado.

Coordenadas: las del archivo (x + = izquierda del soldado, y - = frente, z = altura; el soldado mide unas 122 unidades, 68 por metro). El fusil se dibuja en
pixeles del perfil de un G36K (0,586 mm por pixel) y se coloca en el plano del M16 de serie, con la empuñadura en el mismo sitio.
"""
import collections, functools, math, os
import numpy as np
from PIL import Image, ImageDraw
import shipgen as sg
import gr2_mesh as gm

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FUENTE = os.path.join(RAIZ, "Earth 2027 Civilizations (v 1)", "SMANs WAW assets/04 - SF/ART/WAWUU_USA_SpecialForces.gr2")
CABEZA, ARMA = "Base HumanNeck2", "gun"

# ------------------------------------------------------------------------------------------------------------------ el soldado de serie
# piezas del modelo de serie, por orden de tamaño de su isla de textura (numero de triangulos entre parentesis)
PIEZAS = {0: "pierna", 1: "torso", 3: "boina", 4: "cabeza", 5: "brazo_i", 6: "brazo_d", 7: "mochila", 8: "mano_i", 23: "mano_d", 9: "bols_m1", 10: "bols_m2", 11: "bols_m3",
          13: "bols_p", 14: "pierna", 29: "pierna", 15: "cana_i", 16: "cana_d", 17: "bota_i", 18: "bota_d", 19: "bols_1", 20: "bols_2", 21: "bols_t", 22: "bols_3", 24: "bols_4",
          25: "bols_c1", 26: "bols_c2"}

@functools.lru_cache(None)
def soldado():
    """Vertices, normales, pesos y pieza de cada triangulo del modelo de serie."""
    g = gm.Granny(FUENTE); r = g.read(g.type_root, g.root); m = next(x for x in r["Meshes"] if x); V = m["PrimaryVertexData"]["Vertices"]
    B = [b["BoneName"] for b in m["BoneBindings"]]; t = m["PrimaryTopology"]; I = [list(i.values())[-1] if isinstance(i, dict) else i for i in (t.get("Indices") or t.get("Indices16"))]
    P = np.array([v["Position"][:3] for v in V], float); N = np.array([v["Normal"][:3] for v in V], float); U = np.array([v["TextureCoordinates0"][:2] for v in V], float); T = np.array(I).reshape(-1, 3)
    pesos = [tuple((B[b], w) for b, w in zip(v["BoneIndices"], v["BoneWeights"]) if w) for v in V]
    par = list(range(len(P)))
    def raiz(a):
        while par[a] != a: par[a] = par[par[a]]; a = par[a]
        return a
    visto = {}
    for i in range(len(P)): par[i] = visto.setdefault((tuple(np.round(P[i], 2)), tuple(np.round(U[i], 3))), i)
    for a, b, c in T: a, b, c = raiz(a), raiz(b), raiz(c); par[b] = a; par[raiz(c)] = raiz(a)
    G = collections.defaultdict(list)
    for k, q in enumerate(T): G[raiz(q[0])].append(k)
    pieza = np.empty(len(T), object)
    for n, l in enumerate(sorted(G.values(), key=lambda a: -len(a))):
        huesos = collections.Counter(b for k in l for i in T[k] for b, w in pesos[i] if w > 127); arma = huesos.get(ARMA, 0) > sum(huesos.values()) / 2
        pieza[l] = "arma" if arma else PIEZAS.get(n, "hebilla")
    return P, N, pesos, T, pieza

# ------------------------------------------------------------------------------------------------------------------ el fusil G36K
MU, F, UP, LD = (np.array(v) for v in ((5.3277, -8.2146, 85.2286), (.6447, .6841, -.3403), (-.6845, .3212, -.6544), (-.3384, .6549, .6758)))   # M16 de serie: centro, hacia la boca, arriba y lado derecho
PX, GIRO = .04784, math.radians(-5.0)                             # unidades por pixel del perfil (el M16 de serie va un 20 % mas grande que el soldado, y este igual) y caida del cañon
def A(x, y, w=0.0):
    """Pixel del perfil (x hacia la boca, y hacia abajo) y separacion w (mm reales hacia la derecha del arma) -> punto del modelo."""
    a, b = (x - 530) * PX, (325 - y) * PX; a, b = a * math.cos(GIRO) - b * math.sin(GIRO), a * math.sin(GIRO) + b * math.cos(GIRO)
    return tuple(MU + F * (a - 15.8) + UP * (b - 4.1) + LD * (w * PX * 1.706))
def perfil(P):
    """Inversa de A: puntos del modelo -> (x, y, w)."""
    q = P - MU; a, b, w = q @ F + 15.8, q @ UP + 4.1, q @ LD; c, s = math.cos(GIRO), math.sin(GIRO); a, b = a * c + b * s, -a * s + b * c
    return a / PX + 530, 325 - b / PX, w / (PX * 1.706)
def pon(S, P, kind, c, chart=None, hueso=ARMA, axes=None, esc=None, liso=False):
    S.face([tuple(p) for p in P], kind, tuple(c), chart=chart); f = S.faces[-1]; f["bone_name"] = hueso
    if axes: f["axes"] = axes(f["n"])
    if esc: f["esc"] = esc
    if liso: f["liso"] = True
def ejes_arma(n):
    U = tuple(UP); return sg.norm(sg.cross(U, n)), U
def plancha(S, Q, ancho, kind, bisel=0.0, canto="canto", costado="arma"):
    """Pieza de costados planos: poligono convexo Q del perfil y ancho total en mm, con el borde achaflanado."""
    h = ancho / 2; c = A(sum(q[0] for q in Q) / len(Q), sum(q[1] for q in Q) / len(Q)); n = len(Q); cx, cy = sum(q[0] for q in Q) / n, sum(q[1] for q in Q) / n
    D = [(x + (cx - x) * min(.45, bisel / PX / max(1, math.hypot(x - cx, y - cy))), y + (cy - y) * min(.45, bisel / PX / max(1, math.hypot(x - cx, y - cy)))) for x, y in Q] if bisel else Q
    hb = h - (bisel / PX / 1.706 * .8 if bisel else 0)
    for s in (1, -1):
        pon(S, [A(x, y, s * h) for x, y in D], kind, c, "%s_%s" % (costado, "d" if s > 0 else "i"), axes=ejes_arma, esc=1.25)
        if bisel:
            for i in range(n): j = (i + 1) % n; pon(S, [A(*D[i], s * h), A(*D[j], s * h), A(*Q[j], s * hb), A(*Q[i], s * hb)], canto, c, liso=True)
    for i in range(n): j = (i + 1) % n; pon(S, [A(*Q[i], hb), A(*Q[j], hb), A(*Q[j], -hb), A(*Q[i], -hb)], canto + "_o", c, liso=True)
def tubo(S, y, T, kind, n=8, tapas=(True, True), tapa=None):
    """Pieza torneada a lo largo del arma: T = [(x, radio en pixeles)], eje a la altura y."""
    R = [[A(x, y + r * math.cos(2 * math.pi * (k + .5) / n), r * math.sin(2 * math.pi * (k + .5) / n) * .586) for k in range(n)] for x, r in T]
    for (a, b), (ta, tb) in zip(zip(R, R[1:]), zip(T, T[1:])):
        for k in range(n):
            j = (k + 1) % n
            if abs(ta[1] - tb[1]) < .5 or abs(ta[0] - tb[0]) > .5: pon(S, [a[k], a[j], b[j], b[k]], kind, A((ta[0] + tb[0]) / 2, y), liso=True)
    for q, r, (x, _), d in ((0, R[0], T[0], 20), (1, R[-1], T[-1], -20)):
        if tapas[q]: pon(S, r, tapa or kind, A(x + d, y), liso=True)

def g36k(S):
    # culata: marco con dos ventanas
    plancha(S, [(28, 148), (80, 148), (92, 268), (62, 392), (30, 395)], 34, "arma", .16)
    plancha(S, [(80, 150), (380, 143), (380, 160), (95, 167), (82, 167)], 24, "arma"); plancha(S, [(303, 158), (324, 158), (324, 242), (306, 243)], 24, "arma")
    plancha(S, [(322, 144), (410, 137), (410, 176), (322, 176)], 24, "arma"); plancha(S, [(322, 220), (410, 220), (410, 241), (322, 241)], 24, "arma")
    plancha(S, [(88, 266), (322, 239), (322, 248), (150, 286)], 24, "arma"); plancha(S, [(88, 266), (150, 286), (112, 330), (76, 352)], 24, "arma"); plancha(S, [(410, 137), (470, 109), (502, 107), (502, 240), (410, 240)], 34, "arma", .12)
    # caja del mecanismo, brocal, empuñadura, guardamonte y disparador
    plancha(S, [(498, 118), (512, 106), (912, 106), (912, 226), (870, 240), (498, 240)], 46, "arma", .22)
    plancha(S, [(690, 238), (868, 238), (840, 287), (722, 308), (690, 308)], 38, "arma", .14)
    plancha(S, [(515, 238), (624, 238), (592, 302), (532, 428), (455, 386)], 32, "arma", .20)
    plancha(S, [(585, 304), (597, 296), (622, 316), (616, 325)], 14, "arma"); plancha(S, [(616, 316), (692, 312), (692, 321), (616, 325)], 14, "arma"); plancha(S, [(612, 238), (632, 238), (636, 300), (626, 306)], 8, "arma")
    # cargador curvo de plastico ahumado
    plancha(S, [(736, 304), (839, 286), (854, 372), (746, 396)], 25, "cargador", canto="cargador"); plancha(S, [(746, 396), (854, 372), (888, 466), (778, 513)], 25, "cargador", canto="cargador")
    # carril superior con su puente, alza y punto de mira abatidos
    plancha(S, [(512, 64), (1056, 64), (1056, 82), (512, 82)], 21, "carril", canto="carril"); plancha(S, [(512, 82), (770, 82), (712, 107), (512, 107)], 26, "arma")
    plancha(S, [(1012, 82), (1056, 82), (1096, 116), (1046, 116)], 26, "arma"); plancha(S, [(520, 52), (566, 46), (572, 64), (520, 64)], 20, "arma"); plancha(S, [(1006, 50), (1048, 54), (1052, 64), (1006, 64)], 20, "arma")
    # guardamanos con carriles laterales y sus tapas de color arena
    plancha(S, [(888, 214), (913, 150), (1090, 114), (1312, 116), (1335, 176), (1335, 226), (938, 232)], 50, "arma", .24)
    plancha(S, [(975, 158), (1296, 158), (1296, 200), (975, 200)], 62, "tapa", .10, canto="tapa"); plancha(S, [(975, 230), (1310, 226), (1310, 246), (975, 248)], 24, "tapa", canto="tapa")
    tubo(S, 176, [(1330, 9), (1368, 9)], "arma_t", 8, (False, False)); tubo(S, 176, [(1366, 18), (1495, 18)], "arma_t", 8, tapa="hueco")
    # visor de combate sobre el carril
    plancha(S, [(704, 40), (812, 40), (812, 66), (704, 66)], 26, "visor", canto="visor"); plancha(S, [(690, -8), (822, -8), (832, 48), (690, 48)], 46, "visor", .16, canto="visor")
    tubo(S, 22, [(632, 30), (694, 26)], "visor", 10, tapa="lente"); tubo(S, 20, [(826, 28), (846, 38), (900, 38)], "visor", 10, (False, True), tapa="lente")

# ------------------------------------------------------------------------------------------------------------------ la boina
BORDE = [(-1.99, -4.97, 114.51), (.84, -4.54, 114.58), (2.72, -2.17, 114.34), (3.77, 2.33, 113.58), (2.03, 8.23, 112.41), (-1.24, 9.65, 111.90), (-4.66, 8.53, 112.16), (-7.00, 2.81, 113.18),
         (-6.41, -1.76, 114.00), (-4.78, -4.29, 114.38)]            # corte de la cabeza de serie, que la boina tapa
CB = (-1.6, 2.3)                                                  # centro de la cabeza
def borde(w):
    """Punto del corte de la cabeza en la direccion w (0 = frente, 90 = izquierda del soldado)."""
    d = (math.sin(w), -math.cos(w)); mejor = None
    for a, b in zip(BORDE, BORDE[1:] + BORDE[:1]):
        e = (b[0] - a[0], b[1] - a[1]); q = (a[0] - CB[0], a[1] - CB[1]); D = d[0] * -e[1] + d[1] * e[0]
        if abs(D) < 1e-9: continue
        r = (q[0] * -e[1] + q[1] * e[0]) / D; t = (d[0] * q[1] - d[1] * q[0]) / D
        if r > 0 and -1e-6 <= t <= 1 + 1e-6: mejor = r, a[2] + (b[2] - a[2]) * t
    return mejor
def anillos():
    """Aro de cuero, tela y copa caida hacia la izquierda del soldado."""
    W = sorted(math.atan2(x - CB[0], -(y - CB[1])) % (2 * math.pi) for x, y, _ in BORDE); W = [w for a, b in zip(W, W[1:] + [W[0] + 2 * math.pi]) for w in ((a, (2 * a + b) / 3, (a + 2 * b) / 3) if b - a > .62 else (a, (a + b) / 2))]
    R = [[] for _ in range(7)]
    for w in W:
        r, z = borde(w); d = (math.sin(w), -math.cos(w))
        iz = max(0, math.sin(w - .10)) ** 1.3; at = max(0, -math.cos(w)) ** 1.5; fr = max(0, math.cos(w + .60)) ** 1.2          # cuanto mira a la izquierda, atras y al frente derecho (escudo)
        for q, (fuera, sube) in enumerate(((.28, -.50), (.42, .30), (.62 + 1.9 * iz + .2 * at, .65 - .45 * iz), (.62 + 4.0 * iz + .5 * at - .1 * fr, 2.3 - 2.3 * iz + .1 * at), (.05 + 4.1 * iz + .3 * at - .1 * fr, 3.7 - 2.9 * iz - .2 * at + .5 * fr), (-1.25 + 3.4 * iz - .2 * at - .2 * fr, 4.75 - 2.9 * iz - .1 * at + .5 * fr))):
            R[q].append((CB[0] + d[0] * (r + fuera), CB[1] + d[1] * (r + fuera), z + sube))
        a = R[5][-1]; t = .55; cx, cy = CB[0] + .7, CB[1] - .3; R[6].append((a[0] + (cx - a[0]) * t, a[1] + (cy - a[1]) * t, a[2] + (118.2 - a[2]) * .78 + .12 * math.sin(3 * w)))
    return R, (CB[0] + .7, CB[1] - .3, 118.35)
def boina(S):
    R, c = anillos(); n = len(R[0]); O = (CB[0] + .7, CB[1], 110)
    for q, (a, b) in enumerate(zip(R, R[1:])):
        z = "aro" if q == 0 else "boina"
        for k in range(n):
            j = (k + 1) % n; m = [(a[k][i] + a[j][i]) / 2 - CB[i] for i in (0, 1)]; sector = "%s_%d" % (z, ((math.atan2(m[0], -m[1]) + math.pi / 4) % (2 * math.pi)) // (math.pi / 2)) if q < 4 else "boina_copa"
            for P in ([a[k], a[j], b[j]], [a[k], b[j], b[k]]): pon(S, P, z, sg.sub(P[0], sg.cross(sg.sub(P[1], P[0]), sg.sub(P[2], P[0]))), sector, CABEZA, esc=1.7)      # el orden de los puntos ya mira hacia fuera
    for k in range(n): pon(S, [R[6][k], R[6][(k + 1) % n], c], "boina", O, "boina_copa", CABEZA, esc=1.7)

# ------------------------------------------------------------------------------------------------------------------ despliegue del cuerpo
DIR = [np.array(d, float) for d in ((0, -1, 0), (0, 1, 0), (1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1))]
ESC = {"cabeza": 2.0, "brazo_i": 1.25, "brazo_d": 1.1, "mano_i": 1.1, "mano_d": 1.1}
ORIG = {}                                                         # (punto, normal de la cara) -> normal y pesos de serie de esa esquina
def llave(p, n): return tuple(round(float(c), 3) for c in p) + tuple(round(float(c), 3) for c in n)
def cuerpo(S):
    """Triangulos de serie, repartidos en piezas de textura que miran a un mismo lado y no se pisan."""
    P, N, W, T, Z = soldado(); fn = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); ar = np.linalg.norm(fn, axis=1); fn = fn / ar[:, None]; ORIG.clear()
    lado = collections.defaultdict(list); q = lambda i: tuple(np.round(P[i], 2))
    for k, t in enumerate(T):
        for i in range(3): lado[frozenset((q(t[i]), q(t[(i + 1) % 3])))].append(k)
    libre = {k for k in range(len(T)) if Z[k] not in ("arma", "boina")}; nc = 0
    while libre:
        s = max(libre, key=lambda k: ar[k]); d = DIR[int(np.argmax([fn[s] @ e for e in DIR]))]; R, U = sg._basis(tuple(d), ""); R, U = np.array(R), np.array(U)
        malla = {}; grupo = []; cola = [s]; mirado = {s}
        while cola:
            cola.sort(key=lambda k: fn[k] @ d); k = cola.pop(); X = P[T[k]]; a = np.stack([X @ R, X @ U], 1) * 4; x0, y0 = np.floor(a.min(0)).astype(int); x1, y1 = np.ceil(a.max(0)).astype(int) + 1
            im = Image.new("L", (int(x1 - x0) + 1, int(y1 - y0) + 1)); ImageDraw.Draw(im).polygon([(x - x0, y - y0) for x, y in a], fill=1); yy, xx = np.nonzero(np.asarray(im)); c = [(int(x) + x0, int(y) + y0) for x, y in zip(xx, yy)]
            if sum(z in malla for z in c) > .34 * len(c) + 5: continue
            for z in c: malla[z] = 1
            grupo.append(k)
            for i in range(3):
                for v in lado[frozenset((q(T[k][i]), q(T[k][(i + 1) % 3])))]:
                    if v in libre and v not in mirado and Z[v] == Z[k] and fn[v] @ d > .60: mirado.add(v); cola.append(v)
        for k in grupo:
            libre.discard(k); X = P[T[k]]; n = tuple(fn[k]); S.face([tuple(map(float, x)) for x in X], Z[k], tuple(X.mean(0) - fn[k]), chart="%s#%d" % (Z[k], nc)); f = S.faces[-1]
            f.update(axes=(tuple(map(float, R)), tuple(map(float, U))), bone_name=CABEZA, esc=ESC.get(Z[k], 1.0), nv=[tuple(N[i]) for i in T[k]] if np.allclose(f["pts"][0], X[0]) else None)
            assert f["nv"], "triangulo vuelto"
            for i in T[k]: ORIG[llave(P[i], f["n"])] = tuple(map(float, N[i])), W[i]
        nc += 1

def build():
    S = sg.Ship(); cuerpo(S); boina(S); g36k(S); return S

def normales(verts):
    """Cuerpo: normales y pesos de serie. Boina: luz suave, con arista en el aro. Fusil: caras planas."""
    ac = collections.defaultdict(lambda: np.zeros(3)); z = lambda v: (tuple(round(c, 2) for c in v["pos"]))
    boi = [v for v in verts if v["bone_name"] == CABEZA and llave(v["pos"], v["normal"]) not in ORIG]
    for v in boi: ac[z(v)] += np.array(v["normal"])
    for v in boi: n = ac[z(v)]; v["normal"] = tuple(map(float, n / np.linalg.norm(n)))
    for v in verts:
        o = ORIG.get(llave(v["pos"], v["normal"])) if v["bone_name"] == CABEZA else None
        if o: v["normal"], v["bone_name"] = o

# ------------------------------------------------------------------------------------------------------------------ pintura
COLOURS = {"arma": (50, 50, 50), "canto": (70, 70, 70), "canto_o": (44, 44, 44), "arma_t": (38, 38, 38), "hueco": (12, 12, 12), "cargador": (62, 57, 48), "cargador_o": (54, 50, 43), "carril": (40, 40, 41), "carril_o": (52, 52, 53),
           "tapa": (143, 126, 97), "tapa_o": (128, 112, 86), "visor": (34, 34, 35), "visor_o": (42, 42, 43), "lente": (58, 42, 66)}
PLAIN = set(COLOURS) | set(PIEZAS.values()) | {"hebilla", "aro"}
# pixelado boscoso M09 y Multicam del chaleco y la mochila, medidos en las fotos y llevados a luz neutra
BOSCOSO = dict(verde=(94, 97, 63), pardo=(114, 97, 72), claro=(131, 126, 91), oscuro=(62, 56, 45))
MULTI = dict(arena=(170, 151, 113), verde=(129, 128, 88), pardo=(120, 93, 68), crema=(192, 177, 141), oscuro=(74, 64, 50))
OLIVA, CINTA, GUANTE, BOTA, SUELA, PIEL, PELO, BOINA = (95, 92, 66), (140, 121, 89), (150, 127, 96), (162, 126, 91), (104, 84, 66), (205, 156, 128), (52, 40, 32), (91, 93, 57)

def ruido(P, esc, semilla, oct=2):
    """Ruido suave en tres dimensiones, entre -1 y 1."""
    red = np.random.default_rng(semilla).random((32, 32, 32)).astype(np.float32); o = 0; a = 1.0; s = 0
    for k in range(oct):
        q = P / np.asarray(esc) * 2 ** k + 100 + 7 * k; i = np.floor(q).astype(int); t = q - i; t = t * t * (3 - 2 * t); v = 0
        for dx in (0, 1):
            for dy in (0, 1):
                for dz in (0, 1): v = v + red[(i[..., 0] + dx) % 32, (i[..., 1] + dy) % 32, (i[..., 2] + dz) % 32] * np.where(dx, t[..., 0], 1 - t[..., 0]) * np.where(dy, t[..., 1], 1 - t[..., 1]) * np.where(dz, t[..., 2], 1 - t[..., 2])
        o = o + a * v; s += a; a *= .5
    return (o / s * 2 - 1)
def boscoso(P):
    """Pixelado boscoso: manchas grandes verdes y pardas, toques claros y salpicado oscuro."""
    T = np.empty(P.shape); T[:] = BOSCOSO["verde"]; T[ruido(P, (6.6, 6.6, 5.0), 11) > .18] = BOSCOSO["pardo"]; T[ruido(P, (5.0, 5.0, 3.0), 12) > .30] = BOSCOSO["claro"]; T[ruido(P, (4.6, 4.6, 2.7), 13) > .28] = BOSCOSO["oscuro"]; return T
def multicam(P):
    a = np.clip(ruido(P, (11, 11, 8), 21) * 2.2 + .42, 0, 1)[..., None]; T = np.array(MULTI["verde"]) * (1 - a) + np.array(MULTI["arena"]) * a
    for esc, sem, u, c, f in (((9, 9, 4.0), 22, .20, "pardo", .8), ((7, 7, 2.6), 23, .27, "crema", .85), ((5, 5, 1.9), 24, .33, "oscuro", .8)):
        m = np.clip((ruido(P, esc, sem) - u) * 14, 0, 1)[..., None] * f; T = T * (1 - m) + np.array(MULTI[c]) * m
    return T

def sombra(X, N, tri, n=28, largo=11.0):
    """Cuanta luz del cielo llega a cada punto X entre los triangulos de su propia parte del cuerpo (1 = toda)."""
    rng = np.random.default_rng(3); k = np.arange(n) + .5; f = np.arccos(np.sqrt(1 - k / n)); w = math.pi * (1 + 5 ** .5) * k; loc = np.stack([np.cos(w) * np.sin(f), np.sin(w) * np.sin(f), np.cos(f)], 1)
    a = np.cross(N, np.where(np.abs(N[:, 2:]) < .9, [[0, 0, 1.]], [[1., 0, 0]])); a /= np.linalg.norm(a, axis=1)[:, None] + 1e-9; b = np.cross(N, a); O = X + N * .12; luz = np.zeros(len(X)); A0, E1, E2 = tri[:, 0], tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]
    for l in loc:
        D = a * l[0] + b * l[1] + N * l[2]
        for i in range(0, len(X), 4000):
            o, d = O[i:i + 4000, None], D[i:i + 4000, None]; p = np.cross(d, E2[None]); det = (E1[None] * p).sum(-1); det = np.where(np.abs(det) < 1e-9, 1e-9, det); s = o - A0[None]; u = (s * p).sum(-1) / det; q = np.cross(s, E1[None]); v = (d * q).sum(-1) / det; t = (E2[None] * q).sum(-1) / det
            t = np.where((u >= 0) & (v >= 0) & (u + v <= 1) & (t > .02), t, 1e9).min(1); luz[i:i + 4000] += np.clip(t / largo, 0, 1) ** .6
    return luz / n
PARTES = {"cabeza": "cabeza", "boina": "cabeza", "aro": "cabeza", "torso": "tronco", "mochila": "tronco", "bols": "tronco", "hebilla": "tronco", "pierna": "pierna", "cana": "pierna", "bota": "pierna", "brazo": "brazo", "mano": "brazo"}
def parte(k, x):
    p = PARTES.get(k.split("_")[0]); return None if p is None else p + ("_i" if x > 0 else "_d") if p in ("pierna", "brazo") else p

def escudo():
    """Emblema de la boina: corona ovalada de hojas doradas y machete en diagonal, simplificado."""
    n = 8; im = Image.new("RGBA", (26 * n, 34 * n), (0, 0, 0, 0)); d = ImageDraw.Draw(im); o, s = (188, 160, 96, 255), (112, 90, 50, 255); cx, cy = 13 * n, 17 * n
    for k in range(22):
        w = 2 * math.pi * (k + .5) / 22
        if abs(math.sin(w)) > .985 and math.sin(w) < 0: continue
        x, y = cx + 9.2 * n * math.cos(w), cy + 13 * n * math.sin(w); d.ellipse([x - 3.0 * n, y - 3.0 * n, x + 3.0 * n, y + 3.0 * n], fill=s); d.ellipse([x - 2.2 * n, y - 2.4 * n, x + 1.8 * n, y + 1.6 * n], fill=o)
    a, b = (cx + 3.6 * n, cy - 11.5 * n), (cx - 3.2 * n, cy + 9.5 * n); d.line([a, b], fill=(40, 38, 32, 255), width=5 * n); d.line([a, b], fill=(206, 206, 200, 255), width=3 * n)
    d.line([(cx - 5.2 * n, cy + 4.0 * n), (cx + 1.6 * n, cy + 6.4 * n)], fill=o, width=2 * n); d.line([(cx - 1.8 * n, cy + 5.6 * n), (cx - 3.8 * n, cy + 12 * n)], fill=s, width=3 * n); return im
def bandera():
    n = 10; im = Image.new("RGBA", (48 * n, 32 * n), (170, 30, 36, 255)); d = ImageDraw.Draw(im); d.rectangle([0, 8 * n, 48 * n, 24 * n], fill=(236, 186, 38, 255)); x, y = 17 * n, 16 * n
    for s in (-1, 1): d.rectangle([x + s * 5.4 * n - .8 * n, y - 4.5 * n, x + s * 5.4 * n + .8 * n, y + 5 * n], fill=(214, 206, 196, 255))
    d.polygon([(x - 3.6 * n, y - 4 * n), (x + 3.6 * n, y - 4 * n), (x + 3.6 * n, y + 2 * n), (x, y + 5.6 * n), (x - 3.6 * n, y + 2 * n)], fill=(158, 34, 40, 255)); d.rectangle([x, y - 4 * n, x + 3.6 * n, y], fill=(214, 206, 196, 255)); d.rectangle([x - 3.6 * n, y, x, y + 3 * n], fill=(214, 160, 40, 255))
    d.rectangle([x - 3.4 * n, y - 7 * n, x + 3.4 * n, y - 4.4 * n], fill=(178, 120, 36, 255)); d.rectangle([0, 0, 48 * n - 1, 32 * n - 1], outline=(70, 62, 44, 255), width=n); return im
def muestra(im, u, v):
    """Lee la imagen en coordenadas 0..1 (v hacia abajo); fuera es transparente."""
    a = np.asarray(im).astype(np.float32); h, w = a.shape[:2]; d = (u >= 0) & (u < 1) & (v >= 0) & (v < 1); o = a[np.clip((v * h).astype(int), 0, h - 1), np.clip((u * w).astype(int), 0, w - 1)]; return o[..., :3], o[..., 3] / 255 * d

def raya(v, c, e): return np.clip((e - np.abs(v - c)) * 6 + .5, 0, 1)
def mezcla(T, c, m): m = np.clip(m, 0, 1)[..., None]; return T * (1 - m) + (np.array(c, float) if not isinstance(c, np.ndarray) else c) * m
def oscurece(T, m, f): return T * (1 - np.clip(m, 0, 1) * f)[..., None]

def costado_arma(x, y, k, der=True):
    """Dibujo del costado del fusil en pixeles del perfil."""
    T = np.empty(x.shape + (3,)); T[:] = COLOURS[k]; caja = lambda a, b, c, d: (x > a) & (x < c) & (y > b) & (y < d)
    def marco(a, b, c, d, f=.45, g=2.2): return caja(a - g, b - g, c + g, d + g) & ~caja(a + g, b + g, c - g, d - g)
    if k == "arma":
        if der: T = np.where(marco(692, 160, 838, 190)[..., None], T * .5, T); T = np.where(caja(695, 163, 835, 187)[..., None], (66, 66, 60), T)      # ventana de expulsion
        if der: T = np.where(caja(664, 152, 688, 204)[..., None], T * .62, T)
        T = np.where(caja(690, 116, 890, 132)[..., None], T * .55, T); T = np.where(caja(884, 112, 986, 128)[..., None], T * .7, T)
        for a in (marco(694, 222, 862, 306), marco(452, 108, 500, 240)): T = np.where(a[..., None], T * .62, T)
        for yy in (140, 170, 200): T = np.where((caja(464, yy - 2, 492, yy + 2))[..., None], T * .55, T)
        T = np.where((np.abs(np.hypot(x - 580, y - 218) - 20) < 3)[..., None], T * .55, T); T = np.where(caja(560, 238, 612, 250)[..., None], (112, 46, 34), T)
        for c in (1120, 1170, 1220, 1270): T = np.where(caja(c - 15, 130, c + 15, 146)[..., None], (20, 20, 20), T)
        T = np.where((np.abs(y - 214) < 2.5)[..., None] & (x > 940)[..., None], T * .6, T)
        for cx, cy in ((512, 214), (850, 240), (882, 216), (1072, 124), (100, 252)): T = np.where((np.hypot(x - cx, y - cy) < 8)[..., None], T * 1.45, T)
        T = np.where(((x > 455) & (x < 625) & (y > 250) & ((x * .5 + y) % 9 < 3))[..., None], T * .86, T)
    elif k == "cargador":
        t = (y - 300 + (x - 790) * .22) / 210; bala = (t > .04) & (t < .72) & (((t * 21) % 1) < .55) & (np.abs((x - 742 - 40 * t - 26 * t * t) / 96 - .5) < .36); T = np.where(bala[..., None], (100, 82, 52), T); T = np.where((t > .92)[..., None], (44, 43, 40), T)
    elif k == "carril": T = np.where(((x % 17) < 7)[..., None] & (y < 73)[..., None], T * .55, T)
    elif k == "tapa": T = np.where(((x % 26) < 8)[..., None], T * .74, T)
    elif k == "visor": T = np.where(marco(712, 4, 800, 40)[..., None], T * 1.5, T)
    return T

def pinta(kind, P, Q, N, luz):
    """Color de cada punto del cuerpo. P: posicion; Q: la misma, a saltos de un 'pixel' de tela; N: normal suave."""
    x, y, z = P[..., 0], P[..., 1], P[..., 2]; nx, ny, nz = N[..., 0], N[..., 1], N[..., 2]; k = kind.split("_")[0]; fino = ruido(P, (.5, .5, .5), 41, 1); tela = 1 + .035 * fino
    arruga = lambda e, s=31: ruido(P, e, s, 2)
    if k in ("pierna", "brazo", "torso"):
        T = boscoso(Q); pl = arruga((7, 7, 2.4) if k != "brazo" else (4, 4, 4)); T = T * (1 + .22 * pl)[..., None]
    if k == "pierna":
        s = np.where(x > 0, 1, -1); cx = np.where(z > 45, 8.4, 10.4) * s; fuera = (x - cx) * s
        bol = (z > 40.5) & (z < 53) & (np.abs(y + .5) < 5.4) & (nx * s > .35); T = oscurece(T, bol & ((raya(z, 41, .32) + raya(z, 52.4, .32) + raya(z, 49.4, .30) + raya(np.abs(y + .5), 5.0, .30)) > .3), .42); T = T * np.where(bol & (z > 49.4), 1.07, 1.0)[..., None]      # bolsillo de la pierna
        rod = ((x - cx) / 4.7) ** 2 + ((z - 38.2) / 5.4) ** 2; frente = np.clip((-ny - .10) * 5, 0, 1); cinta = ((raya(z, 41.4, .75) + raya(z, 35.2, .75)) * (rod > .85)); T = mezcla(T, np.array(CINTA) * .82, cinta)      # rodillera con sus dos cintas
        T = mezcla(T, np.array((138, 119, 88)) * (1.06 - .16 * np.clip(rod, 0, 1))[..., None], np.clip((1 - rod) * 9, 0, 1) * frente); T = oscurece(T, frente * (rod < .8) * raya(np.abs(z - 38.2), 2.0, .16), .28); T = oscurece(T, raya(np.sqrt(np.maximum(rod, 0)), 1.0, .055) * frente, .5)
        T = mezcla(T, np.array((128, 114, 90)), np.clip((23 - z) / 14, 0, .30))                               # polvo en los bajos
    elif k == "cana":
        T = np.empty(P.shape); T[:] = BOTA; s = np.where(x > 0, 1, -1); d = np.clip((-ny - .55) * 6, 0, 1); tl = np.clip((z - 6.6) * 2, 0, 1) * np.clip((14.6 - z) * 3, 0, 1) * np.clip((np.abs(nx) - .45) * 5, 0, 1); T = mezcla(T, (176, 154, 120), tl); T = oscurece(T, tl * (1 - tl) * 4, .22); T = mezcla(T, np.array(BOTA) * .72, d * .60); T = mezcla(T, (150, 126, 97), d * (((z + .22 * (x - 11.5 * s)) % 1.9) < .55)); T = oscurece(T, raya(z, 15.2, .3), .35)      # caña y cordones
    elif k == "bota":
        T = np.empty(P.shape); T[:] = BOTA; T = T * (1.02 + .06 * arruga((3, 3, 2)))[..., None]; T = mezcla(T, np.array(BOTA) * .80, np.clip((-8.2 - y) * 2, 0, 1) * (z > .9)); T = mezcla(T, SUELA, z < .75); T = oscurece(T, raya(z, .85, .16), .45); T = oscurece(T, raya(y, 6.1, .2) * (z > .9), .3)
        s = np.where(x > 0, 1, -1); emp = np.clip((nz - .35) * 5, 0, 1) * (y < 0) * (y > -7); T = mezcla(T, (150, 126, 97), emp * (((y + 20) % 1.9) < .55) * (np.abs(x - (13.6 - y * .12) * s) < 1.9)); T = mezcla(T, (150, 134, 108), np.clip((3.5 - z) / 9, 0, .28))
    elif k == "brazo":
        T = T * (1 + .10 * arruga((2.2, 2.2, 2.2), 35))[..., None]
    elif k == "torso":
        sep = np.clip((z - 98.0 + .30 * np.abs(x + .5)) * 2, 0, 1); bajo = np.clip((66.5 - z) * 3, 0, 1); liso = np.empty(P.shape); liso[:] = OLIVA; liso = liso * (1 + .16 * arruga((6, 6, 3), 33))[..., None]; T = mezcla(liso, T, np.maximum(sep, bajo))      # camiseta lisa bajo el chaleco; hombros y faldon de camuflaje
        cx = x + .6; an = np.abs(cx); fr = np.clip(-ny * 5 + .3, 0, 1); es = np.clip(ny * 5 + .3, 0, 1); alto = 97.0 - .5 * np.clip(an - 5.5, 0, 9) ** 1.5; mc = multicam(P)
        panel = np.maximum(fr, es) * np.clip((8.9 - an) * 5, 0, 1) * np.clip((alto - z) * 4, 0, 1) * np.clip((z - 69) * 4, 0, 1); faja = np.clip((z - 71) * 4, 0, 1) * np.clip((85 - z) * 4, 0, 1); ch = np.maximum(panel, faja)
        T = mezcla(T, mc, ch); fila = ((z - 70) % 3.2); T = mezcla(T, mc * .86 + np.array(CINTA) * .10, ch * (fila < 1.35)); T = oscurece(T, ch * (raya(fila, 1.45, .14) + raya(fila, 3.1, .12)), .30); T = oscurece(T, ch * (fila < 1.35) * raya((an + .1) % 2.5, 1.25, .11), .15)      # cintas cosidas del chaleco
        T = oscurece(T, np.maximum(fr, es) * (raya(an, 8.9, .28) * (z > 85) * (z < alto) + raya(z, alto, .30) * (an < 8.9)), .5)
        tir = np.clip((1.75 - np.abs(an - 6.3)) * 5, 0, 1) * (z > 84.5) * np.clip((103.2 - z) * 3, 0, 1); T = mezcla(T, mc * .55 + np.array(CINTA) * .50, tir); T = oscurece(T, raya(np.abs(an - 6.3), 1.75, .2) * (tir > 0) + raya(np.abs(an - 6.3), 1.75, .2) * (z > 84.5) * (z < 103), .45); T = mezcla(T, (60, 54, 44), tir * fr * raya(z, 89.2, .8))      # tirantes de la mochila y hebilla
        T = mezcla(T, (92, 80, 60), raya(z, 68.0, 1.35)); T = oscurece(T, raya(np.abs(z - 68), 1.4, .18), .5); T = mezcla(T, (54, 49, 40), raya(z, 68.0, 1.2) * fr * raya(cx, 0, 1.5))      # cinturon
        T = oscurece(T, raya(z, 100.6 + .10 * an, .25) * fr * (an < 5), .35); T = oscurece(T, fr * raya(cx, 0, .16) * (z > 97), .4)
    elif k in ("bols", "mochila", "hebilla"):
        T = multicam(P) * (1.0 + .10 * arruga((5, 5, 3), 34))[..., None]
    elif k == "mano":
        T = np.empty(P.shape); T[:] = GUANTE; T = T * (1 + .12 * arruga((2, 2, 2), 36))[..., None]
    elif k == "cabeza": T = cara(P, N)
    elif k == "boina" or k == "aro":
        T = np.empty(P.shape); T[:] = BOINA if k == "boina" else (44, 40, 30)
        if k == "boina": T = T * (1 + .10 * arruga((4.5, 4.5, 3), 37) + .05 * fino)[..., None]
    return T * tela[..., None]

def cara(P, N):
    """Cara: piel, cejas, ojos, boca, orejas, barba rapada y pelo corto bajo la boina."""
    x, y, z = P[..., 0], P[..., 1], P[..., 2]; ny = N[..., 1]; T = np.empty(P.shape); T[:] = PIEL; T = T * (1 + .05 * ruido(P, (2.4, 2.4, 2.4), 51))[..., None]; c = x + 1.75; a = np.abs(c); fr = np.clip((-ny - .05) * 5, 0, 1); el = lambda u, v, ru, rv, m=3.0: np.clip((1 - (u / ru) ** 2 - (v / rv) ** 2) * m, 0, 1)
    T = mezcla(T, (214, 146, 118), el(a - 2.9, z - 109.6, 1.6, 1.5, 1.2) * .45 * fr); T = mezcla(T, (224, 176, 146), el(c, z - 110.6, .7, 2.0, 1.2) * .5 * fr)            # pomulos y lomo de la nariz
    bar = np.clip((108.9 - z + .55 * np.maximum(0, a - 2.4)) * .9, 0, 1) * np.clip((z - 103.4) * .8, 0, 1) * (y < 3.4); T = mezcla(T, (150, 114, 94), bar * .55)                         # barba rapada
    T = mezcla(T, (142, 92, 72), el(a - 1.75, z - 112.25, 1.45, .95, 2.0) * .75 * fr); T = mezcla(T, (214, 204, 194), el(a - 1.75, z - 112.12, .84, .33, 6) * fr); T = mezcla(T, (46, 34, 26), el(a - 1.70, z - 112.13, .36, .36, 6) * fr); T = mezcla(T, (52, 38, 30), raya(z - .12 * (a - 1.7) ** 2, 112.52, .13) * (np.abs(a - 1.75) < 1.05) * fr)      # ojos
    T = mezcla(T, PELO, np.clip((.21 - np.abs(z - 113.22 + .16 * np.maximum(0, a - 2.0) ** 2)) * 6, 0, 1) * (a > .75) * (a < 2.95) * fr * .80)                                         # cejas
    T = mezcla(T, (120, 72, 58), el(a - .85, z - 108.95, .38, .22, 3) * fr * .55); T = mezcla(T, (166, 96, 84), el(c, z - 107.0, 1.55, .42, 4) * fr * .85); T = mezcla(T, (96, 50, 44), raya(z, 107.05 - .03 * a * a, .10) * (a < 1.6) * fr); T = oscurece(T, el(c, z - 106.1, 1.2, .35, 2) * fr, .16)      # nariz y boca
    lado = np.clip((np.abs(N[..., 0]) - .55) * 5, 0, 1); zl = np.interp(y, [-1.3, -.5, -.1, .8, 1.3, 3.0, 3.6, 5.5, 9], [115.5, 113.4, 110.3, 109.8, 112.4, 112.3, 110.0, 107.0, 105.8]); pel = np.clip((z - zl) * 1.7 + .5, 0, 1) * np.interp(y, [-.6, .3, 1.2], [.35, .70, 1.0])
    T = mezcla(T, np.array(PELO) * (1 + .3 * ruido(P, (.5, .5, 1.2), 52, 1))[..., None], pel * .88)      # pelo corto, con patilla
    ore = el(y - 2.1 - .16 * (z - 110.4), z - 110.4, 1.15, 1.75, 4) * lado; T = mezcla(T, (198, 140, 114), ore); T = mezcla(T, (160, 104, 84), el(y - 2.2 - .16 * (z - 110.4), z - 110.7, .50, .95, 2) * lado * .7); T = oscurece(T, raya(np.sqrt(((y - 2.1 - .16 * (z - 110.4)) / 1.15) ** 2 + ((z - 110.4) / 1.75) ** 2), 1.06, .10) * lado, .22)
    return T

def cajas():
    """Marco propio de cada bolsillo: centro, hacia fuera, ancho y alto."""
    P, N, W, T, Z = soldado(); out = {}
    for k in sorted({z for z in Z if z.startswith("bols") or z == "mochila"}):
        q = P[np.unique(T[Z == k])]; c = (q.min(0) + q.max(0)) / 2; n = np.array([c[0], c[1] - 1.0, 0]); n = np.array([0, 1., 0]) if k in ("mochila", "bols_m1", "bols_t") else n / np.linalg.norm(n); a = np.cross([0, 0, 1.], n); u = (q - c) @ a; out[k] = c, n, a, (u.max() - u.min()) / 2, q[:, 2].min(), q[:, 2].max()
    return out
def extra(img, d, charts, density, to_px):
    """Cada punto de la textura se lleva a su sitio en el soldado y alli se decide su color."""
    K = 2; CJ = cajas(); trozos = []; ESCUDO, BAND = escudo(), bandera(); quien = collections.defaultdict(list)
    for c in charts:
        if c.get("liso"): continue
        e = density * c["k"] * K; w, h = int(math.ceil(c["w"])) * K + 4, int(math.ceil(c["h"])) * K + 4; P = np.zeros((h, w, 3)); N = np.zeros((h, w, 3)); hay = np.zeros((h, w), bool); kd = np.zeros((h, w), int); R, U = np.array(c["R"]), np.array(c["U"]); ks = sorted({f["kind"] for f in c["faces"]})
        for f in c["faces"]:
            X = np.array(f["pts"], float); nv = np.array(f.get("nv") or [f["n"]] * len(X), float); q = np.stack([(X @ R - c["x0"]) * e + 2, (c["y1"] - X @ U) * e + 2], 1); x0, y0 = np.maximum(np.floor(q.min(0)).astype(int) - 1, 0); x1, y1 = np.ceil(q.max(0)).astype(int) + 2; x1, y1 = min(x1, w), min(y1, h)
            if x1 <= x0 or y1 <= y0: continue
            m = Image.new("L", (int(x1 - x0), int(y1 - y0)), 0); ImageDraw.Draw(m).polygon([(a - x0, b - y0) for a, b in q], fill=255, outline=255); yy, xx = np.nonzero(np.asarray(m)); A_ = np.c_[q, np.ones(len(q))]; B_ = np.c_[xx + x0 + .5, yy + y0 + .5, np.ones(len(xx))]
            P[yy + y0, xx + x0] = B_ @ np.linalg.lstsq(A_, X, rcond=None)[0]; N[yy + y0, xx + x0] = B_ @ np.linalg.lstsq(A_, nv, rcond=None)[0]; hay[yy + y0, xx + x0] = True; kd[yy + y0, xx + x0] = ks.index(f["kind"])
            p = parte(f["kind"], X[:, 0].mean())
            if p: quien[p].append(X)
        N /= np.linalg.norm(N, axis=2)[..., None] + 1e-9; trozos.append((c, e, P, N, hay, kd, ks))
    tri = {p: np.array([[q[0], q[i], q[i + 1]] for q in L for i in range(1, len(q) - 1)]) for p, L in quien.items()}
    for c, e, P, N, hay, kd, ks in trozos:
        T = np.zeros(P.shape); k0 = ks[0]; luz = np.ones(hay.shape)
        if k0 in COLOURS:                                         # costados del fusil
            x, y, _ = perfil(P)
            for i, k in enumerate(ks): T = np.where((kd == i)[..., None], costado_arma(x, y, k, c["key"].endswith("_d")), T)
            T = T * (1 + .03 * ruido(P, (.4, .4, .4), 61, 1))[..., None]
        else:
            p = parte(k0, P[..., 0][hay].mean()); paso = 7; yy, xx = np.mgrid[0:hay.shape[0], 0:hay.shape[1]]; sub = hay & (yy % paso == 0) & (xx % paso == 0); pts = np.argwhere(sub)
            if len(pts):                                          # sombra entre piezas, calculada en una rejilla y repartida
                v = sombra(P[sub], N[sub], tri[p]); r, s = np.zeros(hay.shape), np.zeros(hay.shape); r[sub] = v; s[sub] = 1; g = np.exp(-.5 * (np.arange(-12, 13) / 4.5) ** 2)
                for ax in (0, 1): r = np.apply_along_axis(np.convolve, ax, r, g, "same") if r.shape[ax] > 25 else np.apply_along_axis(lambda a: np.convolve(a, g, "full")[12:12 + len(a)], ax, r); s = np.apply_along_axis(np.convolve, ax, s, g, "same") if s.shape[ax] > 25 else np.apply_along_axis(lambda a: np.convolve(a, g, "full")[12:12 + len(a)], ax, s)
                luz = np.where(s > 1e-6, r / np.maximum(s, 1e-6), v.mean())
            R, U = np.array(c["R"]), np.array(c["U"]); n = np.cross(R, U); t = .72; u, v = P @ R, P @ U; Q = (np.floor(u / t) + .5)[..., None] * t * R + (np.floor(v / t) + .5)[..., None] * t * U + (P @ n)[..., None] * n      # la tela cambia de color a saltos: pixelado
            for i, k in enumerate(ks): T = np.where((kd == i)[..., None], pinta(k, P, Q, N, luz), T)
            if k0 in CJ: T = bolsillo(T, P, N, k0, CJ[k0])
            if k0 == "boina" and p == "cabeza":                   # emblema, en el frente derecho
                w = math.radians(-37); dd = np.array([math.sin(w), -math.cos(w), 0]); a = np.array([math.cos(w), math.sin(w), 0]); b = (P - [CB[0], CB[1], 0]) @ a; col, m = muestra(ESCUDO, b / 2.75 + .5, (119.05 - P[..., 2]) / 3.6); T = mezcla(T, col, m * ((P - [CB[0], CB[1], 0]) @ dd > 3) * (N @ dd > .3))
            if k0 == "brazo_i": T = pon_bandera(T, P, N, BAND)
            T = T * (.52 + .56 * np.clip(luz, 0, 1))[..., None]
        lleno = np.clip(T, 0, 255) * hay[..., None]; h, w = hay.shape; W2, H2 = w // 2, h // 2; s = lleno[:H2 * 2, :W2 * 2].reshape(H2, 2, W2, 2, 3).sum((1, 3)); n = hay[:H2 * 2, :W2 * 2].reshape(H2, 2, W2, 2).sum((1, 3)); o = np.asarray(img).copy(); X0, Y0 = int(c["px"]) - 1, int(c["py"]) - 1; z = n > 0; reg = o[Y0:Y0 + H2, X0:X0 + W2]; z = z[:reg.shape[0], :reg.shape[1]]; reg[z, :3] = (s[:reg.shape[0], :reg.shape[1]][z] / n[:reg.shape[0], :reg.shape[1]][z][:, None]); img.paste(Image.fromarray(o))

def bolsillo(T, P, N, k, caja):
    """Tapa, cinta de cierre y costuras de cada bolsillo; correas y tapa de la mochila."""
    c, n, a, an, z0, z1 = caja; u = (P - c) @ a; z = P[..., 2]; t = (z - z0) / (z1 - z0); f = np.clip((N @ n - .25) * 5, 0, 1)
    if k == "mochila":
        T = oscurece(T, raya(z, 89.5, .22), .5); T = T * np.where(z > 89.5, 1.05, 1.0)[..., None]
        for s in (-1, 1): T = mezcla(T, CINTA, raya(u, s * 5.6, .75)); T = oscurece(T, raya(np.abs(u - s * 5.6), .82, .14), .45); T = mezcla(T, (58, 52, 43), raya(u, s * 5.6, .95) * raya(z, 86.8, .8))
        for zz in (75.0, 92.6): T = mezcla(T, CINTA, raya(z, zz, .55)); T = oscurece(T, raya(np.abs(z - zz), .62, .12), .4)
        return oscurece(T, raya(u, 0, .16) * (z > 89.5) * (N[..., 2] > .2), .4)
    T = T * np.where(t > .60, 1.07, 1.0)[..., None]; T = oscurece(T, raya(t * (z1 - z0), .60 * (z1 - z0), .22), .52); T = oscurece(T, f * raya(np.abs(u), an - .55, .14), .30)
    T = mezcla(T, CINTA, f * raya(u, 0, .62) * (t > .34)); T = oscurece(T, f * raya(np.abs(u), .70, .12) * (t > .34), .45); return mezcla(T, (58, 52, 43), f * raya(u, 0, .85) * raya(t * (z1 - z0), .47 * (z1 - z0), .55))

BANDERA = 5.4                                                     # ancho de la bandera del brazo
def pon_bandera(T, P, N, im):
    """Bandera en el brazo izquierdo, por fuera y a la altura del hombro."""
    n, a, b, c = ejes_bandera(); h = BANDERA; u, v = (P - c) @ a, (P - c) @ b; col, m = muestra(im, u / h + .5, .5 - v / (h * 2 / 3)); return mezcla(T, col, m * (N @ n > .2) * (np.abs((P - c) @ n) < 5))
@functools.lru_cache(None)
def ejes_bandera():
    """Plano del parche: la cara exterior del brazo, con el lado corto a lo largo de la manga."""
    P, N, W, T, Z = soldado(); q = P[T[Z == "brazo_i"]]; fn = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); ce = q.mean(1); hom, cod = np.array([12.9, 3.4, 96.8]), np.array([25.8, -5.8, 84.7]); e = (cod - hom) / np.linalg.norm(cod - hom); m = hom + e * 7.2      # eje del brazo, de hombro a codo
    fuera = np.array([.80, .22, .56]); fuera -= e * (fuera @ e); fuera /= np.linalg.norm(fuera); b = -e; a = np.cross(b, fuera); t = np.abs((ce - m) @ e) < 5; return fuera, a, b, m + fuera * float(np.median(((ce[t] - m) @ fuera)[((ce[t] - m) @ fuera) > 1.5]))
