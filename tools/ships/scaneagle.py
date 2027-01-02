"""ScanEagle de la 11.ª Escuadrilla de Aeronaves de la Armada, para tools/shipgen.py.

Modelo nuevo, hecho de cero. La plantilla (UAV) no es este avion: es el mismo MQ-1 Predator de ES_PREDATOR con otra textura. Se conservan su esqueleto, sus
animaciones, su altura de vuelo y su envergadura en pantalla (210 unidades); el avion se amolda a esa medida.

Todo se da en metros: x (+ = izquierda del avion), d = distancia hacia popa desde la punta redonda del morro (sin la sonda) y h = altura sobre el eje del tubo
del fuselaje. Medidas sacadas de siete fotos resueltas a la vez (tres de aviones españoles: de costado, desde atras y en la catapulta; dos brasileños y dos
filipinos del mismo modelo, que dan la panza, el frente y la planta), con un error medio de 3 mm. Escala: 3,11 m de envergadura (dato del fabricante).
"""
import math
from PIL import Image, ImageDraw, ImageFont
import shipgen as sg

M, MORRO, Z0 = 67.5, -44.0, 119.0                                 # unidades por metro, y de la punta del morro y z del eje del fuselaje
def Q(x, d, h): return (x * M, MORRO + d * M, Z0 + h * M)
def m3(p): return (p[0] / M, (p[1] - MORRO) / M, (p[2] - Z0) / M)
CT, ST = 1.0, 0.0
DUROS = set()
def clave(p): return tuple(round(c, 2) for c in Q(*p))

def cara(S, P, kind, c, chart=None):
    """Poligono plano en metros. c: punto interior (para orientar la cara hacia fuera)."""
    P = [Q(*p) for p in P]; L = []
    for p in P:
        if not L or math.dist(p, L[-1]) > 1e-4: L.append(p)
    if len(L) > 2 and math.dist(L[0], L[-1]) < 1e-4: L.pop()
    if len(L) < 3: return
    n = sg.cross(sg.sub(L[1], L[0]), sg.sub(L[2], L[0]))
    if sg.dot(n, n) < 1e-10: return
    S.face(L, kind, Q(*c), chart=chart); S.faces[-1]["bone_name"] = "bone_BODY"
def med(P): return tuple(sum(p[i] for p in P) / len(P) for i in range(3))
def interp(T, d):
    if d <= T[0][0]: return T[0][1]
    for a, b in zip(T, T[1:]):
        if d <= b[0]: t = (d - a[0]) / (b[0] - a[0]); return a[1] + (b[1] - a[1]) * t
    return T[-1][1]
def curva(T, d):
    """Interpolacion suave (Hermite monotona) de una tabla."""
    if d <= T[0][0]: return T[0][1]
    if d >= T[-1][0]: return T[-1][1]
    k = next(i for i in range(len(T) - 1) if d <= T[i + 1][0]); s = [(b[1] - a[1]) / (b[0] - a[0]) for a, b in zip(T, T[1:])]
    m = lambda i: s[0] if i == 0 else s[-1] if i == len(T) - 1 else 0 if s[i - 1] * s[i] <= 0 else 2 * s[i - 1] * s[i] / (s[i - 1] + s[i])
    H = T[k + 1][0] - T[k][0]; t = (d - T[k][0]) / H; return T[k][1] * (2 * t ** 3 - 3 * t * t + 1) + m(k) * H * (t ** 3 - 2 * t * t + t) + T[k + 1][1] * (3 * t * t - 2 * t ** 3) + m(k + 1) * H * (t ** 3 - t * t)
def loft(S, R, kind, zona, fin=(False, False), nom=None):
    """Piel entre anillos cerrados de igual numero de puntos."""
    ce = [med(r) for r in R]; z = zona if callable(zona) else lambda n: zona
    for (A, B), (a, b) in zip(zip(R, R[1:]), zip(ce, ce[1:])):
        c = med([a, b])
        for k in range(len(A)):
            j = (k + 1) % len(A)
            for P in ([A[k], A[j], B[j]], [A[k], B[j], B[k]]):
                n = sg.cross(sg.sub(P[1], P[0]), sg.sub(P[2], P[0])); n = n if sg.dot(n, sg.sub(med(P), c)) >= 0 else sg.mul(n, -1); cara(S, P, kind, c, z(sg.norm(n) if sg.dot(n, n) > 1e-16 else (0, 0, 1)))
    for q, r, c, o in ((0, R[0], ce[0], ce[1]), (1, R[-1], ce[-1], ce[-2])):
        if fin[q]:
            for a, b in zip(r, r[1:] + r[:1]): cara(S, [a, b, c], kind, o, (nom or str(zona)) + "_t%d" % q)
def lados(nom, up=.72): return lambda n: nom + ("_s" if n[2] > up else "_b" if n[2] < -up else "_i" if n[0] > 0 else "_d")
def disco(c, eje, r, n=16):
    a, b = [k for k in range(3) if k != eje]; r = r if isinstance(r, tuple) else (r, r); out = []
    for k in range(n): w = 2 * math.pi * k / n; p = list(c); p[a] += r[0] * math.cos(w); p[b] += r[1] * math.sin(w); out.append(tuple(p))
    return out
def tubo(S, a, b, r, kind, seg=8, r1=None, chart=None, tapas=True):
    ax = sg.norm(sg.sub(b, a)); u = sg.norm(sg.cross(ax, (0, 0, 1) if abs(ax[2]) < .9 else (1, 0, 0))); v = sg.cross(ax, u); r1 = r if r1 is None else r1
    A, B = [[tuple(p[i] + g * (math.cos(w) * u[i] + math.sin(w) * v[i]) for i in range(3)) for w in (2 * math.pi * k / seg for k in range(seg))] for p, g in ((a, r), (b, r1))]; c = med([a, b])
    for k in range(seg): cara(S, [A[k], A[(k + 1) % seg], B[(k + 1) % seg], B[k]], kind, c, chart)
    if tapas: r > .004 and cara(S, A, kind, c, chart and chart + "_t"); r1 > .004 and cara(S, B, kind, c, chart and chart + "_t")

# ----------------------------------------------------------------------------- fuselaje
def eje(d): return -.03 * max(0, d - .9)                          # el tubo cae un poco hacia la helice
RADIO = [(.365, .0915), (.60, .0925), (1.0, .0905), (1.343, .0895), (1.386, .088), (1.431, .0845), (1.474, .0775), (1.51, .069), (1.54, .062), (1.565, .0545)]
def radio(d): return curva(RADIO, d)
NT = 40
def punto(d, g, r=None): r = radio(d) if r is None else r; w = math.radians(g); return (r * math.cos(w), d, eje(d) + r * math.sin(w))
MORRO_T = [(0, .004, .004, .004), (.003, .019, .015, .017), (.008, .031, .024, .028), (.018, .048, .044, .046), (.033, .072, .068, .068), (.05, .091, .090, .086), (.072, .106, .110, .101), (.095, .115, .122, .111), (.128, .121, .131, .118), (.163, .1235, .1355, .122),
           (.198, .1245, .136, .123), (.233, .1245, .1345, .123), (.268, .123, .131, .122), (.300, .1195, .1255, .119), (.322, .116, .119, .116), (.33, .1145, .1165, .1145), (.345, .1115, .108, .1105), (.358, .109, .104, .108)]      # d, hacia arriba, hacia abajo y semiancho
VENT = [(0, .047), (.047, .047), (.069, .054), (.089, .058), (.126, .061), (.173, .063), (.263, .063), (.322, .060)]                    # semiancho del hueco de la camara
VFIN = .322
def morro(S):
    """La boca de la camara es un canal que baja desde la sonda por delante y sigue por la panza; el resto es una sola piel."""
    n, nv = 32, 12; R = []; V = []; I = []; D = sorted([r[0] for r in MORRO_T] + [.0125, .0215, .0255, .029, .040])
    for d in D:
        t, b, w = (curva([(r[0], r[i]) for r in MORRO_T], d) for i in (1, 2, 3))
        k = min(1, interp(VENT, min(d, VFIN)) / w); g0 = -math.acos(k) if k < 1 else 0.0; g0 = min(g0, -.03)       # de aqui para abajo es hueco
        P = lambda g, e=1.0, dd=0.0: (e * w * math.cos(g), d + dd, e * (t if math.sin(g) >= 0 else b) * math.sin(g))
        R.append([P(g0 + (math.pi - 2 * g0) * i / n) for i in range(n + 1)]); G = [-math.pi - g0 + (math.pi + 2 * g0) * i / nv for i in range(nv + 1)]; V.append([P(g) for g in G]); e = 1 - .013 / max(w, .02); I.append([P(g, max(.3, e), .012 * max(0, 1 - d / .06)) for g in G])
    zona = lambda q: "mor_s" if q[2] > .80 else "mor_i" if q[0] > 0 else "mor_d"; c = (0, .18, 0)
    def piel(A, B, kind, dentro=False, nom=None):
        for i in range(len(A) - 1):
            for t in ([A[i], A[i + 1], B[i + 1]], [A[i], B[i + 1], B[i]]):
                v = sg.norm(sg.cross(sg.sub(t[1], t[0]), sg.sub(t[2], t[0]))); m = med(t); v = v if sg.dot(v, sg.sub(m, c)) >= 0 else sg.mul(v, -1)
                cara(S, t, kind, c, zona(v) if nom is None else nom)
    kf = D.index(VFIN)
    for i in range(len(R) - 1):
        piel(R[i], R[i + 1], "gris")
        if i >= kf: piel(V[i], V[i + 1], "gris")
        else:
            piel(I[i], I[i + 1], "vidrio", nom="ventana")
            for P0, P1, Q0, Q1, s in ((R[i][0], R[i + 1][0], I[i][-1], I[i + 1][-1], 1), (R[i][-1], R[i + 1][-1], I[i][0], I[i + 1][0], -1)): m = med([P0, P1, Q0, Q1]); cara(S, [P0, P1, Q1, Q0], "canto", (m[0] + s * .05, m[1], m[2] - .0), None); S.faces[-1]["liso"] = True
    for i in range(nv): m = med([V[kf][i], I[kf][i]]); cara(S, [V[kf][i], V[kf][i + 1], I[kf][i + 1], I[kf][i]], "canto", (m[0], 1, m[2]), None); S.faces[-1]["liso"] = True
    R = [r[:-1] + v[:-1] for r, v in ((R[-1], V[-1]),)]; n = len(R[0])
    A = R[0]; B = [(p[0] * .985, .3605, p[2] * .985) for p in A]; C = [punto(.352, math.degrees(math.atan2(p[2], p[0])), .094) for p in A]        # canto de atras y fondo negro de la junta
    loft(S, [A, B], "gris", None); [f.update(liso=True) for f in S.faces[-2 * n:]]
    for k in range(n): j = (k + 1) % n; cara(S, [B[k], B[j], C[j], C[k]], "negro", (0, 0, 0), None); S.faces[-1]["liso"] = True
    loft(S, [[punto(d, 360 * k / n, r) for k in range(n)] for d, r in ((.350, .0955), (.366, .0955), (.3661, .0915))], "negro", None); [f.update(liso=True) for f in S.faces[-4 * n:]]
    tubo(S, (0, .008, .0), (0, -.030, .001), .025, "negro", 14, .005, "conito", True); tubo(S, (0, -.028, .001), (0, -.0896, .0175), .0036, "claro", 6, .003, "sonda", True)
HU = [(1.425, 131), (1.433, 119), (1.446, 107), (1.462, 97), (1.476, 91), (1.496, 90), (1.515, 96), (1.53, 106), (1.545, 111), (1.565, 111)]       # borde de arriba del hueco del motor (grados)
HF = [(1.343, 243), (1.356, 238), (1.39, 229), (1.41, 221), (1.418, 213), (1.425, 200)]                                                    # borde de proa y de abajo
HB = 306                                                          # hasta donde falta la chapa por debajo
def fuselaje(S):
    L = [.366, .42, .48, .54, .60, .66, .72, .78, .84, .90, .96, 1.006, 1.075, 1.14, 1.2, 1.263, 1.30, 1.343]
    loft(S, [[punto(d, 360 * k / NT) for k in range(NT)] for d in L], "gris", lados("fus", .80))
    def tramo(ds, borde, r=1.0, kind="gris", dentro=False):
        A = []
        for d in ds: g1 = borde(d); A.append([punto(d, min(HB - 360 + 9 * k, g1), radio(d) * r) for k in range(34)])        # misma cuadricula que el tubo, cortada en el borde: sin grietas
        for P, R in zip(A, A[1:]):
            for k in range(33):
                for t in ([P[k], P[k + 1], R[k + 1]], [P[k], R[k + 1], R[k]]):
                    n = sg.cross(sg.sub(t[1], t[0]), sg.sub(t[2], t[0]))
                    if math.sqrt(sg.dot(n, n)) < 1e-9: continue
                    m = med(t); c = (0, m[1], eje(m[1])); n = sg.norm(n); n = n if sg.dot(n, sg.sub(m, c)) >= 0 else sg.mul(n, -1)
                    if dentro: cara(S, t, kind, (2 * m[0], m[1], 2 * m[2] - c[2]), None); S.faces[-1]["liso"] = True
                    else: cara(S, t, kind, c, "capo" + zona(n))
        return A
    zona = lambda n: "_s" if n[2] > .80 else "_i" if n[0] > 0 else "_d"
    a = tramo([1.343, 1.356, 1.37, 1.39, 1.41, 1.418, 1.425], lambda d: interp(HF, d)); b = tramo([1.425, 1.429, 1.433, 1.439, 1.446, 1.454, 1.462, 1.469, 1.476, 1.486, 1.496, 1.506, 1.515, 1.523, 1.53, 1.538, 1.545, 1.555, 1.565], lambda d: interp(HU, d))
    A = tramo([1.343, 1.356, 1.37, 1.39, 1.41, 1.418, 1.425], lambda d: interp(HF, d), .97, "negro", True); B = tramo([1.425, 1.429, 1.433, 1.439, 1.446, 1.454, 1.462, 1.469, 1.476, 1.486, 1.496, 1.506, 1.515, 1.523, 1.53, 1.538, 1.545, 1.555, 1.565], lambda d: interp(HU, d), .97, "negro", True)
    # canto de la chapa
    for ds, bo in (([1.343, 1.356, 1.37, 1.39, 1.41, 1.418, 1.425], HF), ([1.425, 1.429, 1.433, 1.439, 1.446, 1.454, 1.462, 1.469, 1.476, 1.486, 1.496, 1.506, 1.515, 1.523, 1.53, 1.538, 1.545, 1.555, 1.565], HU)):
        for d0, d1 in zip(ds, ds[1:]):
            P = [punto(d0, interp(bo, d0)), punto(d1, interp(bo, d1)), punto(d1, interp(bo, d1), radio(d1) * .965), punto(d0, interp(bo, d0), radio(d0) * .965)]; c = punto((d0 + d1) / 2, interp(bo, d0) - 20); cara(S, P, "gris", c, None); S.faces[-1]["liso"] = True
    g = [200 - (200 - 131) * k / 8 for k in range(9)]
    for u, v in zip(g, g[1:]): cara(S, [punto(1.425, u), punto(1.425, v), punto(1.425, v, radio(1.425) * .965), punto(1.425, u, radio(1.425) * .965)], "gris", punto(1.40, u), None); S.faces[-1]["liso"] = True
    # fondo del hueco: mamparo de proa, bloque del motor y eje
    cara(S, [punto(1.345, 360 * k / 40, .0878) for k in range(40)], "negro", (0, 1.2, 0), None); S.faces[-1]["liso"] = True
    n0 = len(S.faces); loft(S, [[punto(d, 360 * k / 12, r) for k in range(12)] for d, r in ((1.345, .050), (1.42, .054), (1.50, .044), (1.545, .030))], "motor", None, (False, True), "m"); loft(S, [disco((0, d, eje(d)), 1, r, 12) for d, r in ((1.53, .021), (1.585, .021))], "metal", None)
    cara(S, [punto(1.564, 360 * k / 40, .0538) for k in range(40)], "negro", (0, 1.2, 0), None)
    cara(S, [punto(1.5635, 360 * k / 40, .0538) for k in range(40)], "negro", (0, 2, 0), None); S.faces[-1]["liso"] = S.faces[-2]["liso"] = True
    P = [(-.034, -.074), (.050, -.070), (.052, -.010), (-.006, -.004), (-.036, -.040)]                    # bajos del motor, en negro: llenan el hueco hasta el conducto
    for (a, b), (c_, e) in zip(P, P[1:] + P[:1]): cara(S, [(a, 1.35, b), (c_, 1.35, e), (c_, 1.548, e * .86), (a, 1.548, b * .86)], "motor", (0, 1.45, -.04), None)
    cara(S, [(a, 1.548, b * .86) for a, b in P], "motor", (0, 1.40, -.04), None)
    # cilindro: bote gris que asoma por la derecha
    c = (1.482, -.006); loft(S, [disco((x, c[0], c[1]), 0, r, 24) for x, r in ((-.004, .046), (-.018, .0495), (-.050, .0500), (-.060, .0480), (-.067, .0420), (-.070, .034))], "bote", None, (False, True), "bote")
    loft(S, [disco((x, c[0], c[1]), 0, r, 8) for x, r in ((-.0698, .004), (-.0706, .004))], "negro", None, (False, True), "x")
    tubo(S, (-.034, 1.53, -.055), (-.034, 1.455, -.058), .012, "metal", 8); tubo(S, (-.048, 1.515, -.066), (-.046, 1.45, -.068), .0035, "metal", 6)
    for f in S.faces[n0:]: f["liso"] = True
def conducto(S):
    """Conducto de aire y escape bajo el motor: caja con la boca abierta a popa, fuelle y tubo de proa."""
    def anillo(d, x0, x1, h0, h1, e=.012, n=4):                    # rectangulo de esquinas redondas
        o = []
        for cx, ch, g in ((x1 - e, h1 - e, 0), (x0 + e, h1 - e, 90), (x0 + e, h0 + e, 180), (x1 - e, h0 + e, 270)): o += [(cx + e * math.cos(math.radians(g + 90 * k / (n - 1))), d, ch + e * math.sin(math.radians(g + 90 * k / (n - 1)))) for k in range(n)]
        return o
    R = [anillo(1.432, -.036, .026, -.134, -.074, .024), anillo(1.450, -.038, .030, -.134, -.072, .018), anillo(1.500, -.036, .032, -.131, -.072, .013), anillo(1.558, -.033, .033, -.124, -.073, .012)]; loft(S, R, "gris", lados("cond", .7)); cara(S, R[0], "gris", (0, 1.5, -.1), None); S.faces[-1]["liso"] = True
    I = [tuple([p[0] * .93 - .0, p[1], -.0985 + (p[2] + .0985) * .91]) for p in R[-1]]; J = [(p[0] * .9, 1.47, -.0985 + (p[2] + .0985) * .88) for p in R[-1]]; n = len(I)
    for A, B, k_ in ((R[-1], I, "gris"), (I, J, "hueco")):
        for k in range(n): j = (k + 1) % n; m = med([A[k], B[j]]); cara(S, [A[k], A[j], B[j], B[k]], k_, (m[0], 1, m[2]) if k_ == "gris" else (2 * m[0], m[1], 2 * m[2] + .0985), None); S.faces[-1]["liso"] = True
    cara(S, J, "negro", (0, 1.3, -.1), None); S.faces[-1]["liso"] = True
    n0 = len(S.faces); c = lambda d: (-.022 - .03 * (1.40 - d), d, -.108 - .16 * (1.432 - d))
    G = []
    for k in range(15): d = 1.434 - .064 * k / 14; r = .0300 if k % 2 else .0245; p = c(d); G.append(disco(p, 1, r, 14))
    loft(S, G, "goma", None, (True, True), "f"); [f.update(liso=True) for f in S.faces[n0:]]
    loft(S, [disco(c(d), 1, r, 16) for d, r in ((1.374, .027), (1.30, .0272), (1.292, .025), (1.287, .019))], "gris", lados("tubo", .7), (True, True), "tubo")
    n0 = len(S.faces); tubo(S, (.002, 1.477, -.128), (.003, 1.4765, -.136), .016, "metal", 10); tubo(S, (.003, 1.4765, -.134), (.004, 1.476, -.160), .0095, "laton", 10); tubo(S, (.004, 1.480, -.160), (.002, 1.452, -.158), .0095, "metal", 8)
    H = [(.002, 1.455, -.158), (.0, 1.425, -.157), (-.003, 1.398, -.158), (-.030, 1.374, -.151), (-.047, 1.372, -.128), (-.050, 1.383, -.106), (-.046, 1.395, -.085), (-.036, 1.402, -.060)]
    for k, (a, b) in enumerate(zip(H, H[1:])): tubo(S, a, b, .0085 if k == 0 else .0048, "negro", 6, .0075 if k == 0 else None)
    for f in S.faces[n0:]: f["liso"] = True
def helice(S):
    c = lambda d: (0, d, eje(d)); P = [(1.572, .046), (1.575, .0505), (1.60, .0465), (1.62, .0405), (1.64, .0325), (1.66, .0225), (1.677, .0125), (1.688, .005), (1.692, .0008)]
    loft(S, [disco(c(d), 1, r, 28) for d, r in P], "metal", lados("cono", .7)); cara(S, disco(c(1.572), 1, .046, 28), "negro", (0, 2, 0), None); S.faces[-1]["liso"] = True
    for q in (0, 1):
        w = math.radians(-1 + 180 * q); u, v = (math.cos(w), 0, math.sin(w)), (-math.sin(w), 0, math.cos(w)); o = c(1.592); R = []
        for r, a, e, g in ((.030, .010, .0075, 60), (.045, .012, .0065, 56), (.065, .0165, .0050, 50), (.090, .0195, .0040, 43), (.120, .0195, .0032, 36), (.150, .0170, .0026, 31), (.175, .0135, .0020, 27), (.195, .0085, .0015, 25), (.205, .0025, .0010, 24)):
            g = math.radians(g); e1 = [v[i] * math.cos(g) + (0, 1, 0)[i] * math.sin(g) for i in range(3)]; e2 = [-v[i] * math.sin(g) + (0, 1, 0)[i] * math.cos(g) for i in range(3)]
            R.append([tuple(o[i] + u[i] * r + e1[i] * a * p + e2[i] * e * z for i in range(3)) for p, z in ((-1, 0), (-.55, .8), (.25, 1), (1, 0), (.25, -.6), (-.55, -.6))])
        loft(S, R, "pala", None, (False, True), "pala"); [f.update(liso=True) for f in S.faces if str(f["chart"]).startswith("pala") or f["kind"] == "pala"]
# ----------------------------------------------------------------------------- ala
SUP = [(0, 0), (.006, .0083), (.02, .016), (.05, .025), (.1, .0326), (.18, .0384), (.28, .0403), (.4, .0384), (.54, .0314), (.68, .0218), (.8, .0134), (.91, .0064), (1, .0006)]
INF = [(0, 0), (.006, -.0143), (.02, -.0247), (.05, -.0338), (.1, -.0403), (.18, -.0442), (.28, -.0442), (.4, -.039), (.54, -.0299), (.68, -.0182), (.8, -.0091), (.91, -.0039), (1, -.0006)]
XR = .1865
def ala_d(x): return .6079 + (x - .1877) * .4355, .8736 + (x - .1824) * .3950
def ala_h(x): return .0550 + (x - .1877) * (.0355 - .0550) / 1.363, .0335 + (x - .1824) * (.0480 - .0335) / 1.361
def ala_p(x, f, t, k=1.0): a, b = ala_d(x); p, q = ala_h(x); return (x, a + (b - a) * f, p + (q - p) * f + t * (b - a) * k)
CBA = [(0, .400), (.04, .412), (.06, .428), (.08, .464), (.10, .497), (.12, .533), (.145, .572), (.165, .592), (.1865, .6074)]          # borde de ataque de la carena del ala
CBS = [(0, .960), (.04, .945), (.06, .918), (.08, .888), (.09, .872), (.105, .859), (.135, .855), (.161, .8615), (.1865, .8752)]          # borde de salida
def carena(x, f, t):
    """Pieza central: seccion del ala que sube hacia el lomo y se funde con el tubo (maximo suave de las dos superficies)."""
    a, b = interp(CBA, x), interp(CBS, x); y = max(0, min(1, x / XR)); d = a + (b - a) * f; p, q = ala_h(max(x, .1)); h = p + (q - p) * f; c = .2673 + (b - a - .2673) * .35 * (1 - y)
    w = h + t * c * (1 + 1.7 * (1 - y) ** 1.2) + .016 * (1 - y) ** 1.6 * math.sin(math.pi * f) ** .8; r = radio(d); T = eje(d) + (math.sqrt(r * r - x * x) if x < r * .985 else r * .1726 - (x - r * .985) * 9); e = .0035
    return (x, d, w + e * math.log(1 + math.exp(min(60, (T - w) / e))))
def carena_b(s, f, t):
    """La misma pieza por debajo: sale del costado del tubo y se abre en cuarto de circulo hasta la panza del ala. s = 0 en el tubo y 1 en la junta."""
    hondo = .050 * math.sin(math.pi * f) ** .7; p, q = ala_h(.1); h = p + (q - p) * f + t * .30 - hondo; r = .0915; x0 = math.sqrt(r * r - min(h, r * .9) ** 2) - .0015; x = x0 + (XR - x0) * s
    a, b = interp(CBA, x), interp(CBS, x); d = a + (b - a) * f; p, q = ala_h(max(x, .1)); u = min(1, (x - x0) / .055); return (x, d, p + (q - p) * f + t * (.2673 + (b - a - .2673) * .35 * (1 - s)) - hondo * (1 - math.sqrt(1 - (1 - u) ** 2)))
def ala(S, sx):
    n = "_i" if sx > 0 else "_d"
    X = [0, .010, .020, .030, .040, .050, .060, .068, .076, .083, .0905, .098, .106, .115, .126, .140, .155, .170, XR]; G = {1: [], -1: []}
    for x in X:
        G[1].append([carena(x, f, t) if x < XR else ala_p(x, f, t) for f, t in SUP])
    for u in (0, .012, .035, .07, .12, .18, .26, .36, .48, .62, .80, 1): G[-1].append([carena_b(u, f, t) for f, t in INF])
    for g in G.values(): a = g[-1]; q = [ala_p(XR, f, t) for f, t in (SUP if g is G[1] else INF)]; g[-1] = q
    for lado, nom in ((1, "cars"), (-1, "carb")):
        for A, B in zip(G[lado], G[lado][1:]):
            for k in range(len(A) - 1):
                q = [(sx * p[0], p[1], p[2]) for p in (A[k], A[k + 1], B[k + 1], B[k])]
                for t in ([q[0], q[1], q[2]], [q[0], q[2], q[3]]): m = med(t); cara(S, t, "gris", (m[0] - sx * (.05 if lado < 0 else .0), m[1], m[2] - lado * .05), nom + ("" if lado > 0 else n))
    X = [XR, .30, .45, .60, .78, .95, 1.10, 1.25, 1.40, 1.50, 1.540, 1.549]; K = [1] * 10 + [.97, .85]; BS = {}
    for lado, pf, nom in ((1, SUP, "alas"), (-1, INF, "alab")):
        F = [[(sx * p[0], p[1], p[2]) for p in (ala_p(x, f, t, k) for f, t in pf)] for x, k in zip(X, K)]; BS[lado] = F
        for A, B in zip(F, F[1:]):
            for k in range(len(A) - 1):
                c = med([A[k], B[k + 1]]); c = (c[0], c[1], c[2] - lado)
                for t in ([A[k], A[k + 1], B[k + 1]], [A[k], B[k + 1], B[k]]): cara(S, t, "gris", c, nom + n)
    for A, B in zip(BS[1], BS[1][1:]):
        i = BS[1].index(A); cara(S, [A[-1], B[-1], BS[-1][i + 1][-1], BS[-1][i][-1]], "gris", (A[-1][0], A[-1][1] - 1, A[-1][2]), None); S.faces[-1]["liso"] = True
    u, v = BS[1][-1], BS[-1][-1]
    for k in range(len(u) - 1): cara(S, [u[k], u[k + 1], v[k + 1], v[k]], "gris", (0, 1.3, 0), None); S.faces[-1]["liso"] = True
    # las dos varillas de mando de la panza del ala
    n0 = len(S.faces)
    for x in (1.182, 1.232): p, q = ala_p(x, .40, -.034), ala_p(x + .009, .78, -.022); p, q = (sx * p[0], p[1], p[2] - .001), (sx * q[0], q[1], q[2] - .002); tubo(S, p, q, .0050, "negro", 6); tubo(S, q, (q[0], q[1] + .010, q[2]), .0045, "laton", 6)
    for f in S.faces[n0:]: f["liso"] = True
# ----------------------------------------------------------------------------- derivas
SIM = [(0, 0), (.012, .020), (.04, .034), (.10, .050), (.20, .060), (.32, .062), (.48, .055), (.65, .039), (.80, .022), (.92, .009), (1, 0)]
def deriva_p(h):
    """Aleta de punta izquierda: borde de ataque y de salida a la altura h."""
    t = (h - .044) / .3083; u = (h - .0616) / .2931; return (1.5620 - .0075 * t, 1.2493 + .1425 * t), (1.5545 - .0050 * u, 1.4113 + .0802 * u)
def aletas(S, sx):
    n = "_i" if sx > 0 else "_d"; H = [.026, .044, .10, .17, .25, .32, .345, .3535]; F = {}
    for lado, nom in ((1, "fuera"), (-1, "dentro")):
        F[lado] = []
        for h in H:
            (xa, a), (xb, b) = deriva_p(h); c = b - a; e = .30 if h > .35 else .82 if h > .34 else 1; F[lado].append([(sx * (xa + (xb - xa) * f + lado * t * c * e), a + c * f, h + (.004 * (.5 - f) if h > .34 else 0)) for f, t in SIM])
        for A, B in zip(F[lado], F[lado][1:]):
            for k in range(len(A) - 1): [cara(S, t, "gris", (sx * (1.556 - lado), 1.35, .2), nom + n) for t in ([A[k], A[k + 1], B[k + 1]], [A[k], B[k + 1], B[k]])]
    for q, c in ((0, 1), (-1, 0)):
        A, B = F[1][q], F[-1][q]
        for k in range(len(A) - 1): cara(S, [A[k], A[k + 1], B[k + 1], B[k]], "gris", (sx * 1.556, 1.35, c), None); S.faces and S.faces[-1].update(liso=True)
    # gancho de recogida, por fuera del borde de ataque
    n0 = len(S.faces); h0, e = .018, .0080; EXT = [(1.553, 1.243), (1.588, 1.247), (1.600, 1.243), (1.606, 1.232), (1.602, 1.219), (1.567, 1.177), (1.559, 1.180)]; INT = [(1.553, 1.200), (1.566, 1.214), (1.577, 1.228), (1.580, 1.232), (1.5815, 1.226), (1.574, 1.208), (1.559, 1.180)]      # ranura donde queda cogido el cable
    for s in (1, -1):
        for i in range(6):
            for t in ([EXT[i], EXT[i + 1], INT[i + 1]], [EXT[i], INT[i + 1], INT[i]]):
                if abs((t[1][0] - t[0][0]) * (t[2][1] - t[0][1]) - (t[1][1] - t[0][1]) * (t[2][0] - t[0][0])) > 1e-9: m = med([(sx * x, d, h0) for x, d in t]); cara(S, [(sx * x, d, h0 + s * e) for x, d in t], "gancho", m)
    cara(S, [(sx * 1.553, 1.200, h0 + e), (sx * 1.553, 1.243, h0 + e), (sx * 1.553, 1.243, h0 - e), (sx * 1.553, 1.200, h0 - e)], "gancho", (sx * 1.60, 1.22, h0))
    for L, O in ((EXT, INT), (INT, EXT)):
        for i in range(6):
            (x0, d0), (x1, d1) = L[i], L[i + 1]; m = (sx * (x0 + x1) / 2, (d0 + d1) / 2, h0); o = [sx * (O[i][0] + O[i + 1][0]) / 2 - m[0], (O[i][1] + O[i + 1][1]) / 2 - m[1]]; o = o if L is EXT or i > 2 else [sx * 1.560 - m[0], 1.243 - m[1]]; v = (d1 - d0, -sx * (x1 - x0)); v = v if v[0] * o[0] + v[1] * o[1] > 0 else (-v[0], -v[1])        # v mira hacia dentro del gancho
            cara(S, [(sx * x0, d0, h0 + e), (sx * x1, d1, h0 + e), (sx * x1, d1, h0 - e), (sx * x0, d0, h0 - e)], "gancho", (m[0] + v[0], m[1] + v[1], h0))
    for f in S.faces[n0:]: f["liso"] = True
def deriva(S):
    H = [.066, .088, .15, .22, .30, .36, .386, .3935]; F = {}
    for lado in (1, -1):
        F[lado] = []
        for h in H: t = (h - .0826) / .3102; a, b = 1.1764 + .139 * t, 1.3461 + .0672 * t; c = b - a; e = .30 if h > .39 else .82 if h > .38 else 1; F[lado].append([(lado * t_ * c * e * .92, a + c * f, h) for f, t_ in SIM])
        for A, B in zip(F[lado], F[lado][1:]):
            for k in range(len(A) - 1): [cara(S, t, "gris", (-lado, 1.3, .2), "deriva" + ("_i" if lado > 0 else "_d")) for t in ([A[k], A[k + 1], B[k + 1]], [A[k], B[k + 1], B[k]])]
    A, B = F[1][-1], F[-1][-1]
    for k in range(len(A) - 1): cara(S, [A[k], A[k + 1], B[k + 1], B[k]], "gris", (0, 1.3, 0), None); S.faces and S.faces[-1].update(liso=True)
def antenas(S):
    n0 = len(S.faces); loft(S, [disco((0, .438, h), 2, r, 18) for h, r in ((.080, .0350), (.0965, .0350), (.1035, .0325), (.1075, .026), (.1088, .011))], "arena", None, (False, True), "gps")
    p = punto(.627, 266); q = sg.norm((p[0], 0, p[2])); loft(S, [[tuple(p[i] + q[i] * z + (0, 1, 0)[i] * .024 * r * math.cos(w) + (-q[2], 0, q[0])[i] * .012 * r * math.sin(w) for i in range(3)) for w in (2 * math.pi * k / 12 for k in range(12))] for z, r in ((-.002, 1), (.004, .8), (.007, .45), (.008, .1))], "cristal", None, (False, True), "foco")
    for f in S.faces[n0:]: f["liso"] = True
PUNTOS = {"fx_WingTrail_L": (1.55, 1.42, .06), "fx_WingTrail_R": (-1.55, 1.42, .06), "bone_MG_L": (.30, .64, .02), "bone_MG_R": (-.30, .64, .02), "fx_PROJECTILE_01": (-.30, .75, .0), "fx_PROJECTILE_02": (.30, .75, .0), "fx_PROJECTILE_03": (0, .75, -.10),
          "fx_EngineFire_L": (.03, 1.48, .0), "fx_EngineFire_R": (-.03, 1.48, .0), "Top_EngineFire_L": (.03, 1.40, .05), "Top_EngineFire_R": (-.03, 1.40, .05)}
def build():
    S = sg.Ship(); morro(S); fuselaje(S); conducto(S); helice(S); [ala(S, s) for s in (1, -1)]; [aletas(S, s) for s in (1, -1)]; deriva(S); antenas(S)
    return S
def normales(verts, corte=.72):
    """Luz suave: cada vertice promedia las caras vecinas que forman poco angulo con la suya."""
    G = {}
    for v in verts: G.setdefault(tuple(round(c, 2) for c in v["pos"]), []).append(v)
    G = [q for k, g in G.items() for q in (([v for v in g if v["normal"][2] >= -.22], [v for v in g if v["normal"][2] < -.22]) if k in DUROS else (g,)) if q]
    for g in G:
        N = list({tuple(round(c, 4) for c in v["normal"]) for v in g})
        for v in g: n = v["normal"]; v["_n"] = sg.norm(tuple(map(sum, zip(*[m for m in N if sg.dot(m, n) > corte])))) if len(N) > 1 else n
    for v in verts: v["normal"] = v.pop("_n")

# ----------------------------------------------------------------------------- pintura
GRIS = (176, 181, 181); NEGRO = (24, 25, 27); ROJO, AMARILLO = (204, 48, 44), (240, 200, 48); JUNTA = (60, 64, 66, 170)
COLOURS = {"gris": GRIS, "canto": (150, 154, 154), "claro": (186, 190, 190), "negro": (20, 21, 23), "vidrio": (21, 22, 25), "hueco": (34, 36, 38), "metal": (172, 173, 172), "motor": (40, 41, 43), "bote": (158, 160, 152), "laton": (176, 156, 108), "pala": (66, 67, 60), "goma": (58, 53, 50), "gancho": (54, 51, 48), "arena": (172, 157, 130), "cristal": (212, 216, 212)}
PLAIN = set(COLOURS); GRIME = .3
# letras de trazo recto con las esquinas cortadas, como las del avion: caja de 1 x 1, eje del trazo
OCT = [(.26, 0), (.74, 0), (1, .2), (1, .8), (.74, 1), (.26, 1), (0, .8), (0, .2), (.26, 0), (.4, 0)]
TRAZOS = {"M": [[(0, 0), (0, 1), (.5, .30), (1, 1), (1, 0)]], "E": [[(1, 1), (0, 1), (0, 0), (1, 0)], [(0, .5), (.8, .5)]], "J": [[(1, 1), (1, .2), (.74, 0), (.26, 0), (0, .2), (0, .28)]], "R": [[(0, 0), (0, 1), (.76, 1), (1, .85), (1, .58), (.76, .44), (0, .44)], [(.56, .44), (1, 0)]],
          "C": [[(1, .76), (1, .8), (.74, 1), (.26, 1), (0, .8), (0, .2), (.26, 0), (.74, 0), (1, .2), (1, .24)]], "I": [[(.5, 0), (.5, 1)]], "T": [[(0, 1), (1, 1)], [(.5, 1), (.5, 0)]], "O": [OCT], "D": [[(0, .5), (0, 0), (.74, 0), (1, .2), (1, .8), (.74, 1), (0, 1), (0, .45)]],
          "L": [[(0, 1), (0, 0), (1, 0)]], "A": [[(0, 0), (.42, 1), (.58, 1), (1, 0)], [(.2, .32), (.8, .32)]], "N": [[(0, 0), (0, 1), (1, 0), (1, 1)]], "0": [OCT], "1": [[(.5, 0), (.5, 1)]], "5": [[(1, 1), (.06, 1), (.06, .58), (.74, .58), (1, .42), (1, .2), (.74, 0), (.26, 0), (0, .2)]],
          "2": [[(0, .76), (0, .8), (.26, 1), (.74, 1), (1, .8), (1, .6), (.9, .5), (0, .2), (0, 0), (1, 0)]], "3": [[(0, .78), (.26, 1), (.74, 1), (1, .82), (1, .64), (.82, .52), (.42, .52)], [(.82, .52), (1, .38), (1, .18), (.74, 0), (.26, 0), (0, .2)]],
          "-": [[(0, .46), (1, .46)]], ".": [[(.5, 0), (.5, .03)]], " ": []}
ANCHOS = {"I": 0, "1": 0, "-": .14, ".": 0, " ": .66}
class Capa:
    """Dibujo plano en metros (a hacia la derecha, b hacia abajo si inv es falso) que luego se proyecta sobre la piel."""
    def __init__(self, a0, a1, b0, b1, E=1600): self.E = E; self.o = (a0, b0); self.im = Image.new("RGBA", (int((a1 - a0) * self.E), int((b1 - b0) * self.E)), (0, 0, 0, 0)); self.d = ImageDraw.Draw(self.im); self.np = None
    def q(self, p): return ((p[0] - self.o[0]) * self.E, (p[1] - self.o[1]) * self.E)
    def linea(self, P, ancho=.0022, col=JUNTA, cerrada=False): P = [self.q(p) for p in (list(P) + [P[0]] if cerrada else P)]; self.d.line(P, fill=col, width=max(1, round(ancho * self.E)), joint="curve")
    def poli(self, P, col): self.d.polygon([self.q(p) for p in P], fill=tuple(col) if len(col) == 4 else tuple(col) + (255,))
    def disco(self, c, r, col, rb=None): self.poli([(c[0] + r * math.cos(w), c[1] + (rb or r) * math.sin(w)) for w in (2 * math.pi * k / 48 for k in range(48))], col)
    def remaches(self, P, paso=.10, r=.0075, col=(60, 66, 72, 125)):
        s = 0
        for a, b in zip(P, P[1:]):
            L = math.dist(a, b); t = -s % paso
            while t < L: self.disco((a[0] + (b[0] - a[0]) * t / L, a[1] + (b[1] - a[1]) * t / L), r, col); t += paso
            s += L
    def difusa(self, P, col, radio):
        from PIL import ImageFilter
        m = Image.new("L", self.im.size, 0); ImageDraw.Draw(m).polygon([self.q(p) for p in P], fill=col[3]); m = m.filter(ImageFilter.GaussianBlur(radio * self.E)); c = Image.new("RGBA", self.im.size, tuple(col[:3]) + (255,)); c.putalpha(m); self.im.alpha_composite(c); self.d = ImageDraw.Draw(self.im)
    def escarapela(self, c, r): self.disco(c, r, ROJO); self.disco(c, r * .69, AMARILLO); self.disco(c, r * .34, ROJO)
    def texto(self, t, org, u, v, alto, largo, trazo, col=NEGRO, w=.80, hueco=.22):
        """org: pie izquierdo; u: sentido de lectura y v: hacia arriba (vectores unitarios); largo: longitud total medida."""
        t = t.replace("É", "e"); L = 0; X = []
        for c in t: k = ANCHOS.get(c.upper(), w); X.append((L, k)); L += k * alto + (trazo + hueco * alto if c != " " else 0)
        L -= hueco * alto; f = largo / L; g = trazo
        for c, (x, k) in zip(t, X):
            P = lambda a, b: (org[0] + u[0] * (x * f + g / 2 + a * k * alto * f) + v[0] * (g / 2 + b * (alto - g)), org[1] + u[1] * (x * f + g / 2 + a * k * alto * f) + v[1] * (g / 2 + b * (alto - g)))
            for T in TRAZOS[c.upper()]:
                L = [P(*q) for q in T]
                for i, j in ((0, 1), (-1, -2)): m = math.dist(L[i], L[j]) or 1; L[i] = tuple(p + (p - o) / m * g / 2 for p, o in zip(L[i], L[j]))        # remate cuadrado
                self.linea(L, g, tuple(col) + (255,))
            if c == "e": self.linea([P(.42, 1.22), P(.66, 1.42)], g * .9, tuple(col) + (255,))
    def lista(self):
        import numpy as np
        a = np.asarray(self.im).astype(np.float32) / 255; a[..., :3] *= a[..., 3:]; h, w = (a.shape[0] // 2) * 2, (a.shape[1] // 2) * 2; self.np = a[:h, :w].reshape(h // 2, 2, w // 2, 2, 4).mean((1, 3)); return self
    def muestra(self, a, b):
        import numpy as np
        e = self.E / 2; x, y = (a - self.o[0]) * e - .5, (b - self.o[1]) * e - .5; H, W = self.np.shape[:2]; x0, y0 = np.floor(x).astype(int), np.floor(y).astype(int); fx, fy = (x - x0)[..., None], (y - y0)[..., None]; o = 0
        for i, j, f in ((0, 0, (1 - fx) * (1 - fy)), (1, 0, fx * (1 - fy)), (0, 1, (1 - fx) * fy), (1, 1, fx * fy)): X, Y = x0 + i, y0 + j; ok = (X >= 0) & (X < W) & (Y >= 0) & (Y < H); o = o + f * np.where(ok[..., None], self.np[np.clip(Y, 0, H - 1), np.clip(X, 0, W - 1)], 0)
        return o
def des(x, d, h): return math.atan2(x, h - eje(d)) * .09          # tubo desenrollado: 0 en el lomo, + a la izquierda, a radio 9 cm
def gr(a): return math.radians(a) * .09
def flap(x, abajo=False): a, b = ala_d(x); f = interp([(.785, .72), (1.21, .735), (1.54, .755)] if abajo else [(.785, .755), (1.21, .80), (1.54, .80)], x); return a + (b - a) * f
def capas():
    """Dibujos planos en metros: tubo desenrollado, lados del morro (d, h), planta y panza (x, d) y aletas por fuera y por dentro (d, h)."""
    C = {}; T = C["tubo"] = Capa(.3, 1.6, -.36, .36, 2400)
    def tornillo(c, q, r=.0032): c.disco(q, r, (92, 95, 96, 235)); c.disco(q, r * .55, (196, 198, 196, 235))
    for d in (1.267, 1.080):
        for a in (45, -45, 135, -135):                               # cierres ovalados con sus dos tornillos
            c = (d, gr(a)); T.disco(c, .0195, (22, 23, 24), .0095); [T.disco((d + e, c[1]), .0045, (150, 152, 150)) or T.disco((d + e, c[1]), .0018, (30, 30, 30)) for e in (-.0085, .0085)]
    LET = tuple(round(v * .85) for v in GRIS)
    T.texto("ARMADA", (.880, gr(-125.5)), (-1, 0), (0, 1), .041, .238, .0074, LET, .80, .30); T.texto("ARMADA", (.642, gr(125.5)), (1, 0), (0, -1), .041, .238, .0074, LET, .80, .30)
    for s in (1, -1): T.linea([(.592, s * gr(100)), (.592, s * gr(156))], .0018, (90, 94, 95, 170)); T.linea([(.592, s * gr(98)), (.40, s * gr(91))], .0022, (70, 74, 76, 200)); [tornillo(T, (d, s * gr(a))) for d, a in ((.630, 97), (.585, 122), (.374, 123), (.862, 93), (.983, 94), (1.348, 148))]
    T.poli([(.423, gr(-155.7)), (.481, gr(-155.7)), (.481, gr(-170)), (.423, gr(-170))], NEGRO); [T.disco((.492, gr(a)), .0040, NEGRO) for a in (-160, -168)]
    for v in (0, 360, -360): T.poli([(.684, gr(180 - 16 - v)), (.711, gr(180 - 16 - v)), (.711, gr(180 + 16 - v)), (.684, gr(180 + 16 - v))], (222, 204, 44)); [T.linea([(.6885 + .0045 * i, gr(180 - 13 - v)), (.6885 + .0045 * i, gr(180 + (12 if i % 2 else 8) - v))], .0011, (96, 88, 30, 220)) for i in range(5)]
    for v in (0, 360, -360): tornillo(T, (.505, gr(180 - v))); tornillo(T, (.440, gr(180 - v)))
    for s in (1, -1):                                              # tapa de cada lado del morro, con sus dos ventanas cuadradas
        L = C["morro", s] = Capa(-.02, .38, -.15, .15, 2400); L.linea([(.239, .050), (.242, -.008), (.239, -.062), (.197, -.062), (.146, -.060), (.098, -.050), (.070, -.036), (.063, -.012), (.063, .014), (.070, .036), (.102, .050), (.136, .055), (.18, .054)], .0017, (84, 88, 90, 200), True)
        for a, b in ((.0035, .0245), (-.0235, -.0035)): L.poli([(.066, a - .001), (.0955, a - .001), (.0955, b + .001), (.066, b + .001)], (42, 44, 46)); L.poli([(.0675, a), (.0925, a), (.0925, b), (.0675, b)], (222, 222, 212)); L.poli([(.0925, b), (.0925, b - .006), (.0845, b)], (40, 42, 44))
        [tornillo(L, q) for q in ((.232, .027), (.231, -.037), (.072, .030), (.071, -.034), (.288, .017), (.288, -.022), (.287, -.061))]
    P, B = C["planta"], C["panza"] = Capa(-1.6, 1.6, .30, 1.70), Capa(-1.6, 1.6, .30, 1.70)
    H = [(.055, .782), (.087, .673), (.053, .540), (-.053, .540), (-.087, .673), (-.055, .782)]; P.linea(H, .0020, (78, 82, 84, 200), True); [P.disco((x, .591), .0085, (30, 31, 33)) or P.linea([(x - .005, .591), (x + .005, .591)], .0016, (90, 92, 92, 255)) for x in (.0435, -.0435)]
    P.poli([(-.003, 1.018), (-.049, 1.018), (-.049, 1.082), (-.003, 1.082)], (226, 122, 52)); [P.linea([(-.010 - .0068 * i, 1.026), (-.010 - .0068 * i, 1.074 if i % 2 else 1.066)], .0016, (110, 62, 30, 230)) for i in range(6)]
    P.poli([(-.003, .979), (-.036, .979), (-.036, 1.001), (-.003, 1.001)], (206, 214, 220)); P.linea([(-.007, .990), (-.032, .990)], .007, (92, 104, 118, 170)); P.poli([(-.014, .813), (-.042, .813), (-.042, .855), (-.014, .855)], (222, 204, 44)); [P.linea([(-.019 - .0055 * i, .819), (-.019 - .0055 * i, .848)], .0012, (110, 98, 30, 220)) for i in range(4)]
    P.poli([(0, .974), (.013, .957)] + [(.024 * math.cos(w), .938 - .024 * math.sin(w)) for w in (math.pi * k / 16 for k in range(-2, 19))] + [(-.013, .957)], (222, 224, 222)); P.disco((0, .938), .0155, (128, 136, 142)); P.disco((0, .938), .010, (206, 208, 206)); P.linea([(-.006, .943), (.006, .933)], .0025, (70, 78, 90, 255))
    for s in (1, -1):
        X = [.785, 1.0, 1.21, 1.38, 1.512]
        P.linea([(s * x, flap(x)) for x in X], .0032, (34, 36, 38, 255)); [P.linea([(s * x, flap(x)), (s * x, ala_d(x)[1] + .01)], .0020, (50, 53, 55, 235)) for x in (.785, 1.21, 1.512)]
        B.linea([(s * x, flap(x, True)) for x in X], .0070, (128, 120, 110, 150)); B.linea([(s * x, flap(x, True) + .0030) for x in X], .0016, (50, 50, 50, 235)); [B.linea([(s * x, flap(x, True)), (s * x, ala_d(x)[1] + .01)], .0020, (50, 53, 55, 235)) for x in (.785, 1.21, 1.512)]
        J = [(s * XR, ala_d(XR)[0] - .01), (s * XR, ala_d(XR)[1] + .01)]; P.linea(J, .0024, (66, 70, 72, 225)); B.linea(J, .0024, (212, 212, 208, 200)); [P.disco((s * (XR + e), ala_d(XR)[0] + .13), .0025, (90, 94, 96, 220)) for e in (-.008, .008)]
        P.escarapela((s * .512, .872), .042)
        B.poli([(s * 1.262, 1.218), (s * 1.265, 1.162), (s * 1.154, 1.119), (s * 1.150, 1.176)], (26, 26, 28)); [B.linea([(s * x, 1.146 + (x - 1.18) * .4), (s * (x + .003), 1.190 + (x - 1.18) * .4)], .010, (62, 62, 64, 255)) for x in (1.176, 1.226)]; [B.disco((s * x, d), .0028, (150, 146, 130)) for x, d in ((1.257, 1.211), (1.259, 1.167), (1.158, 1.126), (1.155, 1.172))]
        B.poli([(s * 1.350, 1.254), (s * 1.364, 1.202), (s * 1.296, 1.176), (s * 1.288, 1.231)], (36, 33, 31)); B.disco((s * 1.327, 1.215), .017, (96, 78, 62)); B.disco((s * 1.327, 1.215), .013, (52, 36, 32)); B.poli([(s * 1.318, 1.232), (s * 1.302, 1.226), (s * 1.297, 1.196), (s * 1.310, 1.200)], (226, 212, 176))          # luz bajo el ala, tras su ventana
        B.linea([(s * x, d) for x, d in ((1.526, 1.330), (1.529, 1.246), (1.380, 1.186), (1.370, 1.262))], .0016, (70, 70, 70, 140), True); [B.disco((s * x, d), .0032, (70, 68, 64)) for x, d in ((1.528, 1.330), (1.532, 1.292), (1.372, 1.255), (1.380, 1.192))]
        F, D = C["fuera", s], C["dentro", s] = Capa(1.15, 1.60, -.02, .38, 2400), Capa(1.15, 1.60, -.02, .38, 2400)
        F.poli([(1.4725, .357), (1.4585, .357), (1.358, .051), (1.372, .051)], (26, 27, 29)); F.linea([(1.366, .0505), (1.44, .0505)], .0024, (30, 31, 33, 255)); F.linea([(1.245, .0500), (1.366, .0505)], .0014, (100, 104, 105, 220)); [F.linea([(d, .028), (d, .050)], .0014, (100, 104, 105, 230)) for d in (1.275, 1.312)]; [tornillo(F, q) for q in ((1.325, .043), (1.292, .043), (1.40, .27))]
        D.linea([(1.4655, .357), (1.365, .051)], .0042, (34, 36, 38, 255)); D.linea([(1.366, .0505), (1.44, .0505)], .0022, (40, 42, 44, 255)); D.poli([(1.368, .056), (1.394, .058), (1.392, .068), (1.379, .082), (1.369, .074)], (26, 27, 29)); [tornillo(D, q, .0028) for q in ((1.350, .078), (1.345, .096), (1.318, .092), (1.324, .108), (1.41, .270))]
    A = C["deriva"] = Capa(1.10, 1.50, .05, .41, 2400); [tornillo(A, q, .0030) for q in ((1.276, .092), (1.235, .092), (1.198, .092))]
    W = C["ventana"] = Capa(-.02, .38, -.15, .15, 2400); W.poli([(.300, -.2), (.33, -.2), (.33, .1), (.300, .1)], (12, 12, 14)); W.linea([(.297, -.15), (.297, .02)], .0030, (70, 72, 78, 220)); W.poli([(.10, -.15), (.16, -.15), (.12, .02), (.07, .02)], (32, 34, 40, 200)); W.linea([(.205, -.102), (.190, -.103)], .0030, (128, 130, 130, 220)); W.linea([(.183, -.106), (.166, -.107)], .0030, (120, 122, 122, 220))
    return {k: c.lista() if c.np is None else c for k, c in C.items()}
def extra(img, d, charts, density, to_px):
    """Cada punto de la textura se lleva a su sitio en el avion y recoge alli el color base, un moteado muy suave y lo que diga el dibujo plano que le toca."""
    import numpy as np
    K = 2; C = capas(); rng = np.random.default_rng(23); u = density * M
    ruido = [np.asarray(Image.fromarray(rng.random((n, n)).astype(np.float32)).resize((1024, 1024), Image.BICUBIC)) * 2 - 1 for n in (24, 90, 300)]
    for c in charts:
        if c.get("liso"): continue
        k = str(c["key"]); e = density * c["k"] * K; w, h = int(math.ceil(c["w"])) * K + 4, int(math.ceil(c["h"])) * K + 4; P = np.zeros((h, w, 3), np.float32); N = np.zeros((h, w, 3), np.float32); T = np.zeros((h, w, 3), np.float32); T[:] = COLOURS[c["faces"][0]["kind"]]; hay = np.zeros((h, w), bool); R, U = np.array(c["R"]), np.array(c["U"])
        for f in c["faces"]:
            X = np.array(f["pts"], float); q = np.stack([(X @ R - c["x0"]) * e + 2, (c["y1"] - X @ U) * e + 2], 1); x0, y0 = np.maximum(np.floor(q.min(0)).astype(int) - 1, 0); x1, y1 = np.ceil(q.max(0)).astype(int) + 2; x1, y1 = min(x1, w), min(y1, h)
            if x1 <= x0 or y1 <= y0: continue
            m = Image.new("L", (int(x1 - x0), int(y1 - y0)), 0); ImageDraw.Draw(m).polygon([(a - x0, b - y0) for a, b in q], fill=255, outline=255); m = np.asarray(m) > 0; yy, xx = np.nonzero(m)
            A = np.c_[q, np.ones(len(q))]; S_, *_ = np.linalg.lstsq(A, X, rcond=None); P[yy + y0, xx + x0] = np.c_[xx + x0 + .5, yy + y0 + .5, np.ones(len(xx))] @ S_; N[yy + y0, xx + x0] = f["n"]; T[yy + y0, xx + x0] = COLOURS[f["kind"]]; hay[yy + y0, xx + x0] = True
        x, dd, hh = P[..., 0] / M, (P[..., 1] - MORRO) / M, (P[..., 2] - Z0) / M; nx, ny, nz = N[..., 0], N[..., 1], N[..., 2]
        g = sum(p * ruido[i][(dd * 640 + hh * 290 * (i + 1)).astype(int) % 1024, (x * 640 + hh * 410).astype(int) % 1024] for i, p in enumerate((.008, .009, .008))); T = T * (1 + g[..., None])
        def pon(cap, a, b, donde):
            nonlocal T
            s = cap.muestra(a, b) * donde[..., None]; T = T * (1 - s[..., 3:]) + s[..., :3] * 255
        sx = 1 if k.endswith("_i") else -1; todo = np.ones(x.shape, bool)
        zz = hh + .03 * np.maximum(0, dd - .9)                          # altura sobre el eje del tubo
        if k[:4] in ("fus_", "capo"):
            pon(C["tubo"], dd, np.arctan2(x, zz) * .09, todo); pon(C["planta"], x, dd, nz > .55)
            for d0, e, t in ((1.334, .0010, .62), (1.262, .0010, .62), (1.075, .0010, .62), (1.006, .0018, .34)): T = np.where((np.abs(dd - d0) < e)[..., None], T * t, T)
            if k[:4] == "capo": T = T * .97
        elif k[:4] == "mor_": pon(C["morro", 1], dd, hh, nx > .30); pon(C["morro", -1], dd, hh, nx < -.30)
        elif k[:4] in ("cars", "alas"): pon(C["planta"], x, dd, todo)
        elif k[:4] in ("carb", "alab"): pon(C["panza"], x, dd, todo)
        elif k[:5] == "fuera" or k[:6] == "dentro": pon(C[k[:-2], sx], dd, hh, todo)
        elif k[:6] == "deriva": pon(C["deriva"], dd, hh, todo)
        elif k == "ventana": pon(C["ventana"], dd, hh, todo)
        elif k[:4] == "cond": T = T * (1 - .16 * np.clip((dd - 1.50) / .058, 0, 1))[..., None]; T = np.where((np.abs(dd - 1.482) < .0009)[..., None], T * .6, T)
        elif k[:4] == "cono":                 # aluminio pulido: bandas de brillo segun el giro
            t = np.degrees(np.arctan2(zz, np.abs(x))); T = T * (.80 + .42 * np.exp(-((t - 40) / 18) ** 2) + .18 * np.exp(-((t + 25) / 22) ** 2))[..., None]
        lleno = np.clip(T, 0, 255) * hay[..., None]; W2, H2 = w // 2, h // 2; s = lleno[:H2 * 2, :W2 * 2].reshape(H2, 2, W2, 2, 3).sum((1, 3)); n = hay[:H2 * 2, :W2 * 2].reshape(H2, 2, W2, 2).sum((1, 3)); o = np.asarray(img).copy(); X0, Y0 = int(c["px"]) - 1, int(c["py"]) - 1; z = n > 0; reg = o[Y0:Y0 + H2, X0:X0 + W2]; z = z[:reg.shape[0], :reg.shape[1]]; reg[z, :3] = (s[:reg.shape[0], :reg.shape[1]][z] / n[:reg.shape[0], :reg.shape[1]][z][:, None]); img.paste(Image.fromarray(o))
