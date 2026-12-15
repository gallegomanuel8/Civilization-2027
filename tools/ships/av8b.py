"""AV-8B+ Harrier II Plus de la Armada, para tools/shipgen.py.

Sustituye la malla de la plantilla Harrier y conserva su esqueleto: cada zona va al mismo hueso que en el original (morro, centro,
cola y las dos alas), para que sirvan sus animaciones de vuelo, ataque y derribo.

Todo se da en metros: x (+ = izquierda del avion), s = distancia desde la punta del morro y h = altura sobre la punta del morro.
Medidas reales: 14,55 m de largo, 9,25 m de envergadura y 4,24 m de estabilizador. Perfil y marcas, de fotos de la Novena Escuadrilla.
"""
import math, random
from PIL import Image, ImageDraw, ImageFont
import shipgen as sg

M, MORRO, Z0 = 21.74, -139.2, 18.5           # unidades por metro, posicion de la punta del morro y altura
FRONT, BODY, TAIL, WL, WR = "bone_FRONT", "bone_BODY", "bone_TAIL", "bone_WING_L", "bone_WING_R"
def Q(x, s, h): return (x * M, MORRO + s * M, Z0 + h * M)
def cara(S, P, kind, c, chart=None, bone=None):
    P = [Q(*p) for p in P]; L = []
    for p in P:
        if not L or math.dist(p, L[-1]) > 1e-4: L.append(p)
    if len(L) > 2 and math.dist(L[0], L[-1]) < 1e-4: L.pop()
    if len(L) < 3: return
    n = sg.cross(sg.sub(L[1], L[0]), sg.sub(L[2], L[0]))
    if sg.dot(n, n) < 1e-10: return
    S.face(L, kind, Q(*c), chart=chart); m = sum(p[1] for p in L) / len(L); s = (m - MORRO) / M
    S.faces[-1]["bone_name"] = bone or (FRONT if s < 4.0 else BODY if s < 6.4 else TAIL)

# ----------------------------------------------------------------------------- piezas basicas
def anillo(e, N):
    """Seccion (s, cx, semiancho, techo, fondo, altura del ancho maximo, exponente): N puntos, desde el costado izquierdo hacia arriba."""
    s, cx, a, t, b, zc, n = e; out = []
    for k in range(N):
        w = 2 * math.pi * k / N; c, d = math.cos(w), math.sin(w); f = lambda v: math.copysign(abs(v) ** (2 / n), v)
        out.append((cx + a * f(c), s, zc + ((t - zc) if d >= 0 else (zc - b)) * f(d)))
    return out

def suave(E, paso):
    """Intercala secciones con una curva suave (Catmull-Rom) entre las dadas."""
    out = []
    for i in range(len(E) - 1):
        p0, p1, p2, p3 = E[max(0, i - 1)], E[i], E[i + 1], E[min(len(E) - 1, i + 2)]; m = max(1, round((p2[0] - p1[0]) / paso))
        for j in range(m):
            u = j / m; v = [p1[0] + (p2[0] - p1[0]) * u]
            for q in range(1, len(p1)):
                d = p2[0] - p1[0]; t1 = (p2[q] - p0[q]) / max(1e-6, p2[0] - p0[0]) * d; t2 = (p3[q] - p1[q]) / max(1e-6, p3[0] - p1[0]) * d
                v.append((2 * u ** 3 - 3 * u ** 2 + 1) * p1[q] + (u ** 3 - 2 * u ** 2 + u) * t1 + (3 * u ** 2 - 2 * u ** 3) * p2[q] + (u ** 3 - u ** 2) * t2)
            out.append(tuple(v))
    return out + [E[-1]]

def cuerpo(S, E, N, kind, nom, bone=None, tapa0=None, tapa1=None, kinds=None, media=False):
    """Piel entre secciones. Se reparte en cuatro dibujos (izquierda, arriba, derecha y abajo) para que la textura no se estire."""
    R = [anillo(e, N) for e in E]; q = N // 4; h = N // 8
    zona = lambda k: ("i", "s", "d", "b")[((k + h) % N) // q] if N % 8 == 0 else ("i", "s", "d", "b")[int(((k + .5) / N * 8 + 1) % 8 // 2)]
    if media: zona = lambda k: "i" if math.cos(2 * math.pi * (k + .5) / N) > 0 else "d"      # solo dos dibujos: cada costado entero
    for i in range(len(E) - 1):
        c = (E[i][1], (E[i][0] + E[i + 1][0]) / 2, (E[i][3] + E[i][4]) / 2)
        for k in range(N):
            j = (k + 1) % N; z = zona(k); kk = (kinds or {}).get(z, kind); A, B, C, D = R[i][k], R[i][j], R[i + 1][j], R[i + 1][k]
            cara(S, [A, B, C, D], kk, c, "%s_%s" % (nom, z) + (":%d" % (c[1] // TRAMO) if z in "sb" else ""), bone)
    for r, e, t, g in ((R[0], E[0], tapa0, 1), (R[-1], E[-1], tapa1, -1)):
        if t: cara(S, r, t, (e[1], e[0] + g, (e[3] + e[4]) / 2), None, bone)

TRAMO = 2.6                                   # largo de cada tramo de textura de lomo y panza, en metros
def ancho(E, s, h):
    """Semiancho del fuselaje en (s, h): situa las marcas sobre la chapa y no en el eje."""
    i = max(0, min(len(E) - 2, sum(e[0] <= s for e in E) - 1)); u = max(0, min(1, (s - E[i][0]) / (E[i + 1][0] - E[i][0]))); _, _, a, t, b, zc, n = [p + (q - p) * u for p, q in zip(E[i], E[i + 1])]
    v = min(1, abs(h - zc) / max(1e-3, (t - zc) if h > zc else (zc - b))); return a * max(0, 1 - v ** n) ** (1 / n)
def ancho_cabina(s, h):
    i = max(0, min(len(CABINA) - 2, sum(e[0] <= s for e in CABINA) - 1)); u = max(0, min(1, (s - CABINA[i][0]) / (CABINA[i + 1][0] - CABINA[i][0]))); _, a, t, z = [p + (q - p) * u for p, q in zip(CABINA[i], CABINA[i + 1])]
    v = max(0, min(1, (h - z) / (t - z))) ** (1 / .85); return a * (1 - v * v) ** .425

PERFIL = ((0, 0), (.015, .20), (.06, .36), (.16, .48), (.34, .50), (.56, .40), (.78, .20), (1, .012))
def plano(S, E, kind, nom, nz, bone=None, tapa=True, kinds=None):
    """Ala o deriva: estaciones (borde de ataque, borde de salida, grueso); nz es la direccion del grueso."""
    for lado in (1, -1):
        L = [[tuple(a[i] + (b[i] - a[i]) * f + lado * nz[i] * g * t for i in range(3)) for f, g in PERFIL] for a, b, t in E]
        for A, B, (a0, b0, _), (a1, b1, _) in zip(L, L[1:], E, E[1:]):
            c = tuple((a0[i] + b0[i] + a1[i] + b1[i]) / 4 for i in range(3))
            for k in range(len(PERFIL) - 1): cara(S, [A[k], A[k + 1], B[k + 1], B[k]], (kinds or {}).get(lado, kind), tuple(c[i] - lado * nz[i] for i in range(3)), "%s_%d" % (nom, lado), bone)
    if tapa:
        a, b, t = E[-1]; U = [tuple(a[i] + (b[i] - a[i]) * f + nz[i] * g * t for i in range(3)) for f, g in PERFIL]; D = [tuple(a[i] + (b[i] - a[i]) * f - nz[i] * g * t for i in range(3)) for f, g in PERFIL][::-1]
        p = E[-2][0]; cara(S, U + D, kind, (p[0], (a[1] + b[1]) / 2, p[2]), None, bone)

def tubo(S, a, b, r, kind, seg=8, bone=None, r1=None, tapas=True, chart=None):
    ax = sg.norm(tuple(q - p for p, q in zip(a, b))); u = sg.norm(sg.cross(ax, (0, 0, 1) if abs(ax[2]) < .9 else (1, 0, 0))); v = sg.cross(ax, u); r1 = r if r1 is None else r1
    A, B = [[tuple(p[i] + g * (math.cos(w) * u[i] + math.sin(w) * v[i]) for i in range(3)) for w in (2 * math.pi * k / seg for k in range(seg))] for p, g in ((a, r), (b, r1))]; c = tuple((p + q) / 2 for p, q in zip(a, b))
    for k in range(seg): cara(S, [A[k], A[(k + 1) % seg], B[(k + 1) % seg], B[k]], kind, c, chart, bone)
    if tapas: r > .004 and cara(S, A, kind, c, None, bone); r1 > .004 and cara(S, B, kind, c, None, bone)

def chapa(S, P, g, eje, kind, bone=None, nom=None):
    """Pieza plana de canto recto: contorno P y grueso g a lo largo de eje."""
    c = tuple(sum(p[i] for p in P) / len(P) for i in range(3)); A, B = [[tuple(p[i] + e * g / 2 * eje[i] for i in range(3)) for p in P] for e in (1, -1)]
    cara(S, A, kind, c, nom and nom + "_a", bone); cara(S, B, kind, c, nom and nom + "_b", bone)
    for i in range(len(P)): j = (i + 1) % len(P); cara(S, [A[i], A[j], B[j], B[i]], kind, c, None, bone)

def aletas(S, x, h, s0, s1, r0, r1, kind, bone, giro=.785, flecha=.12):
    """Cuatro aletas en cruz alrededor de un misil."""
    for k in range(4):
        w = giro + k * math.pi / 2; c, d = math.cos(w), math.sin(w); n = (-d, 0, c); P = [(x + r0 * c, s0, h + r0 * d), (x + r1 * c, s0 + flecha, h + r1 * d), (x + r1 * c, s1, h + r1 * d), (x + r0 * c, s1, h + r0 * d)]
        for e in (1, -1): cara(S, [tuple(p[i] + e * .007 * n[i] for i in range(3)) for p in P], kind, tuple(sum(p[i] for p in P) / 4 - e * n[i] for i in range(3)), None, bone)

# ----------------------------------------------------------------------------- avion
MORRO_E = [(0, 0, .004, .004, -.004, 0, 2), (.10, 0, .085, .085, -.065, .01, 2), (.30, 0, .185, .20, -.13, .03, 2), (.62, 0, .29, .335, -.205, .05, 2), (1.0, 0, .375, .455, -.245, .08, 2.05), (1.5, 0, .455, .575, -.262, .12, 2.15), (2.0, 0, .51, .70, -.275, .17, 2.3), (2.5, 0, .545, .79, -.305, .20, 2.45), (3.0, 0, .565, .855, -.33, .22, 2.6), (3.6, 0, .58, .94, -.36, .25, 2.7), (4.45, 0, .60, 1.15, -.37, .28, 2.7)]
CENTRO_E = [(3.64, 0, 1.085, .93, -.375, .30, 2.5), (3.95, 0, 1.165, .99, -.405, .32, 2.6), (4.5, 0, 1.19, 1.09, -.42, .36, 2.7), (5.3, 0, 1.12, 1.21, -.425, .40, 2.8), (6.2, 0, 1.01, 1.29, -.41, .42, 2.8), (7.2, 0, .91, 1.33, -.375, .44, 2.7), (8.2, 0, .81, 1.34, -.30, .47, 2.6), (9.2, 0, .71, 1.34, -.19, .52, 2.45), (10.2, 0, .60, 1.335, -.06, .58, 2.35), (11.2, 0, .48, 1.33, .09, .67, 2.25),
            (12.2, 0, .355, 1.32, .31, .79, 2.15), (13.0, 0, .255, 1.31, .54, .90, 2.1), (13.66, 0, .185, 1.30, .76, 1.0, 2.05)]
LOMO_E = [(3.95, 0, .40, 1.52, .70, .95, 2.2), (4.35, 0, .44, 1.445, .70, .95, 2.2), (4.9, 0, .50, 1.385, .75, 1.0, 2.2), (5.8, 0, .60, 1.365, .80, 1.05, 2.3), (7.0, 0, .62, 1.355, .85, 1.08, 2.4), (8.4, 0, .55, 1.35, .90, 1.10, 2.4), (9.6, 0, .42, 1.34, .95, 1.12, 2.3)]
CABINA = [(1.84, .27, .735, .715), (2.10, .345, .955, .715), (2.45, .405, 1.205, .735), (2.82, .435, 1.405, .765), (3.20, .45, 1.525, .80), (3.60, .45, 1.560, .865), (3.98, .425, 1.520, .97)]
ALA = lambda x: (1.20 - .205 * x)               # altura del plano medio del ala: 11,6 grados de diedro negativo
def borde(x): return 5.78 + (x - .75) * .772, 9.10 + (x - .75) * .186           # bordes de ataque y de salida

BANDAS = {"amraam": [.425, .44, .78, .84, 1.20, 1.215, 1.90, 1.96, 2.62, 2.635], "sidewinder": [.62, .635, .84, .90, 1.18, 1.195, 1.50, 1.56, 2.15, 2.165]}     # juntas oscuras y franjas (amarilla, carga; marron, motor)
BANDA_C = {k: ["junta", "banda0", "junta", "banda1", "junta"] for k in BANDAS}
def ala(S, sx):
    b = WL if sx > 0 else WR; nz = (sx * .2, 0, .98); E = []
    for x in (.35, .75, 1.35, 2.0, 2.7, 3.4, 4.0, 4.36): a, z = borde(x); E.append(((sx * x, a, ALA(x)), (sx * x, z, ALA(x) - .03), .115 * (z - a) * (1 - .06 * x)))
    for x, a, z, t in ((4.50, 8.86, 9.80, .075), (4.585, 9.12, 9.81, .05), (4.625, 9.42, 9.80, .025)): E.append(((sx * x, a, ALA(x)), (sx * x, z, ALA(x) - .02), t))
    plano(S, E, "ala", "ala_%d" % sx, nz, b, kinds={1: "ala", -1: "ala_inf"})
    # extension del encastre (LERX)
    P = [(sx * x, s, 1.065 - .075 * (x - .62) - .030 * max(0, s - 4.35)) for x, s in ((.62, 4.30), (.80, 4.42), (.98, 4.66), (1.13, 4.98), (1.24, 5.32), (1.31, 5.70), (1.345, 6.24), (.62, 6.24))]; chapa(S, P, .030, (0, 0, 1), "lerx", BODY, "lerx_%d" % sx)
    # detalles del ala: resalte del borde de ataque, luces, tobera de control en la punta, carenas de los mandos y tapajuntas de la raiz
    x = 2.10; a = borde(x)[0]; h = ALA(x); cuerpo(S, [(a - .11, sx * x, .012, h + .012, h - .012, h, 2), (a - .04, sx * x, .040, h + .045, h - .045, h, 2), (a + .10, sx * x, .045, h + .075, h - .075, h, 2), (a + .42, sx * x, .020, h + .145, h - .145, h, 2)], 8, "borde", "resalte_%d" % sx, b)
    x = 4.52; h = ALA(x); cuerpo(S, suave([(8.86, sx * 4.44, .02, h + .01, h - .03, h - .01, 2), (9.02, sx * x, .075, h + .03, h - .105, h - .03, 2.4), (9.40, sx * x, .085, h + .028, h - .125, h - .04, 2.6), (9.75, sx * x, .060, h + .015, h - .085, h - .03, 2.4), (9.93, sx * x, .015, h, h - .035, h - .015, 2)], .2), 12, "ala_inf", "punta_%d" % sx, b)
    chapa(S, [(sx * 4.47, 9.28, h - .128), (sx * 4.57, 9.28, h - .128), (sx * 4.57, 9.42, h - .126), (sx * 4.47, 9.42, h - .126)], .012, (0, 0, 1), "boca", b); chapa(S, [(sx * 4.47, 9.18, h + .040), (sx * 4.57, 9.18, h + .036), (sx * 4.57, 9.30, h + .036), (sx * 4.47, 9.30, h + .040)], .010, (0, 0, 1), "boca", b)
    tubo(S, (sx * 4.475, 8.90, h - .005), (sx * 4.50, 8.99, h - .005), .028, "luz_i" if sx > 0 else "luz_d", 8, b, .040); tubo(S, (sx * 4.57, 9.86, h - .015), (sx * 4.57, 9.95, h - .018), .018, "claro", 6, b, .010)
    for x, f, g in ((1.45, .84, .028), (3.25, .86, .024), (3.95, .86, .022)): a, z = borde(x); h = ALA(x); cuerpo(S, [(a + (z - a) * (f - .17), sx * x, .012, h - .03, h - .07, h - .05, 2), (a + (z - a) * (f - .05), sx * x, g, h - .01, h - .105, h - .06, 2.4), (z + .02, sx * x, g * .8, h - .0, h - .075, h - .04, 2.4), (z + .10, sx * x, .006, h - .02, h - .045, h - .035, 2)], 8, "ala_inf", "mando_%d_%d" % (sx, x * 100), b)
    for x in (2.95, 3.65): z = borde(x)[1]; tubo(S, (sx * x, z - .01, ALA(x) - .03), (sx * x, z + .09, ALA(x) - .03), .005, "oscuro", 3, b, .003, False)
    chapa(S, [(sx * .70, 8.10, 1.155), (sx * .86, 8.35, 1.10), (sx * .89, 8.95, 1.060), (sx * .80, 9.50, 1.060), (sx * .72, 9.66, 1.075), (sx * .68, 9.60, 1.10)], .025, (sx * .30, 0, .95), "lomo", TAIL, "raiz_%d" % sx)
    # carena y rueda del patin lateral
    x = sx * 2.62; h = ALA(2.62); cuerpo(S, [(7.55, x, .02, h - .10, h - .16, h - .13, 2), (7.95, x, .10, h - .03, h - .28, h - .16, 2.6), (8.35, x, .118, h + .085, h - .31, h - .12, 3.4), (8.9, x, .120, h + .125, h - .31, h - .10, 3.6), (9.4, x, .118, h + .105, h - .27, h - .09, 3.6), (9.75, x, .108, h + .060, h - .225, h - .085, 3.4), (10.05, x, .092, h + .025, h - .18, h - .08, 3.2)], 16, "gris", "patin_%d" % sx, b, None, "hueco")
    tubo(S, (x, 10.0, h - .10), (x, 10.17, h - .13), .022, "claro", 6, b); tubo(S, (x - .055, 10.17, h - .14), (x + .055, 10.17, h - .14), .165, "goma", 14, b); tubo(S, (x - .062, 10.17, h - .14), (x + .062, 10.17, h - .14), .07, "claro", 8, b)
    # soportes: interior con deposito, medio con AMRAAM y exterior con Sidewinder
    for xx, s0, s1, baja in ((1.95, 6.75, 8.85, .30), (3.22, 7.65, 9.10, .22), (3.92, 8.10, 9.35, .17)):
        h = ALA(xx); x = sx * xx; chapa(S, [(x, s0, h - .02), (x, s0 + .10, h - baja * .8), (x, s0 + .28, h - .10 - baja), (x, s1 - .35, h - .10 - baja), (x, s1, h - baja * .55), (x, s1 + .05, h - .02)], .085, (1, 0, 0), "gris", b, "sop_%d_%d" % (sx, xx * 10))
    x = sx * 1.95; h = ALA(1.95) - .40 - .315
    cuerpo(S, suave([(5.55, x, .008, h + .008, h - .008, h, 2), (5.62, x, .05, h + .05, h - .05, h, 2), (5.90, x, .145, h + .145, h - .145, h, 2), (6.35, x, .24, h + .24, h - .24, h, 2), (7.0, x, .31, h + .31, h - .31, h, 2), (7.6, x, .32, h + .32, h - .32, h, 2), (8.4, x, .315, h + .315, h - .315, h, 2), (9.2, x, .235, h + .235, h - .235, h, 2), (9.85, x, .115, h + .115, h - .115, h, 2), (10.15, x, .04, h + .04, h - .04, h, 2)], .34), 20, "deposito", "dep_%d" % sx, b, None, "oscuro")
    for e in (1, -1): chapa(S, [(x + e * .08, 9.42, h - .02), (x + e * .46, 9.86, h - .12), (x + e * .46, 10.10, h - .12), (x + e * .05, 10.02, h - .02)], .022, (0, 0, 1), "gris", b)
    chapa(S, [(x, 9.42, h + .12), (x, 9.80, h + .40), (x, 10.02, h + .40), (x, 10.02, h + .05)], .022, (1, 0, 0), "gris", b)
    for s in (7.28, 8.02):                                                # tirantes del soporte y argollas
        for e in (1, -1): tubo(S, (x + e * .03, s, h + .42), (x + e * .19, s, h + .265), .014, "oscuro", 5, b); tubo(S, (x + e * .19, s, h + .29), (x + e * .20, s, h + .245), .030, "claro", 6, b)
        tubo(S, (x, s + .12, h + .30), (x, s + .12, h + .42), .022, "oscuro", 6, b)
    tubo(S, (x + sx * .10, 6.72, h + .255), (x + sx * .11, 6.72, h + .288), .05, "claro", 10, b)                                                # tapon de llenado
    for xx, baja, r, s0, lar, cono, K in ((3.22, .22, .089, 6.95, 3.10, .42, "amraam"), (3.92, .17, .064, 7.35, 2.75, .12, "sidewinder")):
        h = ALA(xx) - .10 - baja - r - .035; x = sx * xx; g = r + .052
        if K == "sidewinder":                                             # riel largo con morro en punta, como en las fotos
            chapa(S, [(x, s0 + .35, h + g - .005), (x, s0 + .62, h + g + .055), (x, s0 + 2.62, h + g + .055), (x, s0 + 2.72, h + g + .02), (x, s0 + 2.62, h + r - .006), (x, s0 + .62, h + r - .006)], .075, (1, 0, 0), "gris", b, "riel_%d" % sx)
            for s in (.95, 1.55, 2.25): chapa(S, [(x, s0 + s, h + r - .01), (x, s0 + s, h + r + .03), (x, s0 + s + .07, h + r + .03), (x, s0 + s + .07, h + r - .01)], .095, (1, 0, 0), "oscuro", b)
        else:
            chapa(S, [(x, s0 + .95, h + r - .006), (x, s0 + .88, h + g + .01), (x, s0 + 2.25, h + g + .01), (x, s0 + 2.18, h + r - .006)], .07, (1, 0, 0), "gris", b, "riel2_%d" % sx)
            for s in (1.12, 1.92):
                for e in (1, -1): tubo(S, (x + e * .03, s0 + s, h + g), (x + e * .075, s0 + s, h + r * .78), .010, "oscuro", 5, b)
        tubo(S, (x, s0, h), (x, s0 + cono, h), .006 if K == "amraam" else r * .62, K + "_p", 14, b, r)
        V = [cono] + BANDAS[K] + [lar]
        for m, (p, z) in enumerate(zip(V, V[1:])): tubo(S, (x, s0 + p, h), (x, s0 + z, h), r, K if m % 2 == 0 else BANDA_C[K][m // 2], 14, b, None, False)
        tubo(S, (x, s0 + lar, h), (x, s0 + lar + .035, h), r * .92, "oscuro", 12, b, r * .72); tubo(S, (x, s0 + lar + .03, h), (x, s0 + lar + .037, h), r * .60, "boca", 12, b)                     # tobera del motor
        chapa(S, [(x + sx * r * .72, s0 + lar * .40, h - r * .72), (x + sx * r * .72, s0 + lar * .40, h - r * .60), (x + sx * r * .72, s0 + lar * .84, h - r * .60), (x + sx * r * .72, s0 + lar * .84, h - r * .72)], .028, (.7, 0, -.7), "claro", b)      # conducto exterior
        if K == "amraam":
            aletas(S, x, h, s0 + 1.35, s0 + 1.75, r, r + .16, "aleta_m", b, .785, .24); aletas(S, x, h, s0 + lar - .42, s0 + lar - .05, r, r + .20, "aleta_m", b, .785, .18)
            for k in range(4): w = .785 + k * math.pi / 2; c, d = math.cos(w), math.sin(w); tubo(S, (x + c * r * .8, s0 + lar - .25, h + d * r * .8), (x + c * (r + .025), s0 + lar - .25, h + d * (r + .025)), .035, "oscuro", 6, b)
        else:
            tubo(S, (x, s0 - .025, h), (x, s0 + .002, h), r * .25, "optica", 10, b, r * .62); aletas(S, x, h, s0 + .20, s0 + .40, r, r + .18, "aleta_m", b, .785, .15); aletas(S, x, h, s0 + .46, s0 + .58, r, r + .10, "aleta_m", b, .785, .08)
            aletas(S, x, h, s0 + lar - .55, s0 + lar - .03, r, r + .19, "aleta_m", b, .785, .25)
            for k in range(4): w = .785 + k * math.pi / 2; c, d = math.cos(w), math.sin(w); R_ = r + .185; tubo(S, (x + c * R_ - d * .012, s0 + lar - .09, h + d * R_ + c * .012), (x + c * R_ + d * .012, s0 + lar - .09, h + d * R_ - c * .012), .032, "claro", 8, b)      # ruedas estabilizadoras

def build():
    S = sg.Ship()
    cuerpo(S, suave(MORRO_E, .28), 24, "gris", "morro", kinds={"b": "panza", "s": "lomo"})
    cuerpo(S, suave(CENTRO_E, .40), 32, "gris", "centro", None, None, "gris", kinds={"b": "panza", "s": "lomo"})
    cuerpo(S, suave(LOMO_E, .45), 16, "lomo", "dorso")
    # labio y conducto de la toma de aire, con el motor al fondo
    e0 = CENTRO_E[0]; f = lambda s, d: (s, 0, e0[2] - d, e0[3] - d * .8, e0[4] + d * .8, e0[5], e0[6]); L = [anillo(e, 32) for e in (e0, f(3.585, .025), f(3.565, .06), f(3.60, .10), f(3.80, .125), f(4.10, .16), f(4.40, .26))]
    for i, (A, B) in enumerate(zip(L, L[1:])):
        for k in range(32):
            j = (k + 1) % 32; m = [sum(v) / 4 for v in zip(A[k], A[j], B[j], B[k])]; fuera = (0, m[1] + (.3 if i < 2 else 0), .30) if i < 3 else (m[0] * 2, m[1], .30 + (m[2] - .30) * 2)
            cara(S, [A[k], A[j], B[j], B[k]], "labio" if i < 3 else "conducto" if i < 5 else "conducto2", fuera, "toma%d_%d" % (i, k // 4), FRONT if i < 4 else BODY)
    cara(S, L[-1], "motor", (0, 5.4, .3), "motor", BODY)
    # cabina: parabrisas y cubierta
    C = suave(CABINA, .20); K = 12; R = [[(a * math.copysign(abs(math.cos(w)) ** .85, math.cos(w)), s, z + (t - z) * math.sin(w) ** .85) for w in (math.pi * k / K for k in range(K + 1))] for s, a, t, z in C]
    for (A, B, e) in zip(R, R[1:], C):
        for k in range(K): cara(S, [A[k], A[k + 1], B[k + 1], B[k]], "cristal", (0, e[0], .75), "cabina_" + ("i" if k < 4 else "s:0" if k < 8 else "d"), FRONT)
    cara(S, R[-1], "gris", (0, 3.5, 1.2), None, FRONT)
    # marcos en relieve: arco del parabrisas, cerco trasero y railes laterales; espejos y cordon detonante van pintados
    def perfil(s, e):
        i = max(0, min(len(C) - 2, sum(c[0] <= s for c in C) - 1)); v = (s - C[i][0]) / (C[i + 1][0] - C[i][0]); _, a, t, z = [p + (q - p) * v for p, q in zip(C[i], C[i + 1])]
        return [((a + e) * math.copysign(abs(math.cos(w)) ** .85, math.cos(w)), s, z + (t - z + e) * math.sin(w) ** .85) for w in (math.pi * k / 14 for k in range(15))]
    for s0, s1, g, n in ((2.80, 2.885, .020, "arco"), (3.90, 4.03, .016, "cerco")):
        A, B, A0, B0 = perfil(s0, g), perfil(min(s1, 3.98), g), perfil(s0, 0), perfil(min(s1, 3.98), 0)
        for k in range(14):
            for P, o in (([A[k], A[k + 1], B[k + 1], B[k]], (0, s0, .9)), ([A0[k], A0[k + 1], A[k + 1], A[k]], (0, s0 + 1, .9)), ([B0[k], B0[k + 1], B[k + 1], B[k]], (0, s1 - 1, .9))): cara(S, P, "marco", o, n + "%d" % (k // 5), FRONT)
    for sx in (1, -1):
        L = [(sx * (ancho_cabina(s, z0) + .012), s, z0) for s, z0 in ((1.84, .730), (2.10, .735), (2.45, .755), (2.82, .785), (3.20, .82), (3.60, .885), (3.96, .985))]
        for a, b in zip(L, L[1:]): tubo(S, a, b, .022, "marco", 5, FRONT, None, False)
        tubo(S, (sx * .10, 2.78, 1.36), (sx * .10, 2.84, 1.36), .03, "oscuro", 6, FRONT)
    # rejillas y aletas tras la cabina, como una pequeña escalera
    for j in range(5): chapa(S, [(-.075, 4.22 + .055 * j, 1.455 - .008 * j), (-.075, 4.235 + .055 * j, 1.505 - .010 * j), (.075, 4.235 + .055 * j, 1.505 - .010 * j), (.075, 4.22 + .055 * j, 1.455 - .008 * j)], .012, (0, 1, 0), "oscuro", BODY)
    for x in (-.085, .085): chapa(S, [(x, 4.17, 1.45), (x, 4.19, 1.51), (x, 4.50, 1.465), (x, 4.52, 1.41)], .014, (1, 0, 0), "lomo", BODY)
    # FLIR sobre el morro, sondas y antenas
    cuerpo(S, [(1.04, 0, .12, .59, .40, .47, 5), (1.08, 0, .150, .635, .40, .49, 5), (1.20, 0, .158, .665, .40, .50, 5), (1.52, 0, .160, .715, .42, .53, 5), (1.74, 0, .140, .725, .46, .58, 4), (1.90, 0, .09, .715, .5, .6, 3)], 16, "gris", "flir", FRONT, "marco")
    caja = lambda x0, x1, s0, s1, h0, h1, k, b=None: chapa(S, [((x0 + x1) / 2, s0, h0), ((x0 + x1) / 2, s0, h1), ((x0 + x1) / 2, s1, h1), ((x0 + x1) / 2, s1, h0)], abs(x1 - x0), (1, 0, 0), k, b)
    caja(-.085, .085, 1.022, 1.05, .455, .585, "optica", FRONT); caja(-.105, .105, 1.028, 1.05, .440, .452, "oscuro", FRONT); caja(-.105, .105, 1.028, 1.05, .588, .600, "oscuro", FRONT)
    tubo(S, (0, 1.80, .70), (0, 1.80, .92), .008, "oscuro", 4, FRONT); tubo(S, (0, 1.80, .92), (0, 1.74, .95), .008, "oscuro", 4, FRONT)
    for sx in (1, -1): tubo(S, (sx * .46, 1.45, .0), (sx * .56, 1.38, -.02), .012, "oscuro", 5, FRONT); tubo(S, (sx * .56, 1.38, -.02), (sx * .56, 1.16, -.02), .012, "claro", 6, FRONT, .007)
    for sx in (1, -1):
        x = sx * (ancho(MORRO_E, 1.78, -.05) - .01); caja(x - .03, x + .03, 1.74, 1.82, -.085, -.02, "oscuro", FRONT); tubo(S, (x + sx * .02, 1.73, -.052), (x + sx * .02, 1.70, -.052), .020, "claro", 6, FRONT)              # sonda de temperatura
        x = sx * (ancho(MORRO_E, 1.30, .30) - .005); tubo(S, (x, 1.30, .30), (x + sx * .05, 1.31, .30), .016, "oscuro", 6, FRONT); chapa(S, [(x + sx * .05, 1.27, .30), (x + sx * .05, 1.31, .325), (x + sx * .05, 1.42, .315), (x + sx * .05, 1.42, .285)], .012, (1, 0, 0), "oscuro", FRONT)      # veleta de angulo de ataque
        x = sx * (ancho(MORRO_E, 3.25, .05) - .004); caja(x - .02, x + .02, 3.18, 3.34, .03, .06, "oscuro", FRONT)                                                                                       # estribo
    caja(-.07, .07, 2.48, 2.78, -.36, -.28, "gris", FRONT); caja(-.03, .03, 3.28, 3.36, -.40, -.33, "oscuro", FRONT); tubo(S, (0, 1.36, -.25), (0, 1.36, -.29), .05, "oscuro", 8, FRONT, .035)
    chapa(S, [(0, 7.28, 1.34), (0, 7.36, 1.62), (0, 7.46, 1.62), (0, 7.50, 1.34)], .03, (1, 0, 0), "oscuro", TAIL); tubo(S, (0, 7.85, 1.34), (0, 7.85, 1.40), .05, "rojo", 8, TAIL, .035)
    chapa(S, [(0, 1.95, -.26), (0, 2.02, -.38), (0, 2.12, -.38), (0, 2.18, -.27)], .025, (1, 0, 0), "oscuro", FRONT); chapa(S, [(0, 9.1, -.17), (0, 9.2, -.32), (0, 9.32, -.32), (0, 9.4, -.15)], .025, (1, 0, 0), "oscuro", TAIL)
    for x, s in ((.27, 4.66), (-.27, 4.66), (.46, 5.72), (-.46, 5.72)):              # tomas redondas de refrigeracion, con su carena
        h = 1.43 if s < 5 else 1.36; cuerpo(S, suave([(s, x, .062, h + .062, h - .062, h, 2), (s + .05, x, .070, h + .070, h - .070, h, 2), (s + .20, x, .062, h + .050, h - .080, h - .02, 2), (s + .46, x, .020, h - .035, h - .10, h - .07, 2)], .10), 12, "lomo", "toma%d_%d_" % (x * 100, s * 100), BODY); tubo(S, (x, s - .002, h), (x, s + .004, h), .050, "boca", 12, BODY)
    for x in (.16, -.16): chapa(S, [(x, 4.98, 1.385), (x, 5.00, 1.402), (x, 5.20, 1.400), (x, 5.22, 1.383)], .020, (1, 0, 0), "formacion", BODY)                                                            # luces de formacion
    chapa(S, [(-.10, 5.36, 1.375), (-.10, 5.42, 1.455), (-.10, 5.78, 1.385), (-.10, 5.78, 1.36)], .16, (1, 0, 0), "lomo", BODY); chapa(S, [(-.10, 5.350, 1.378), (-.10, 5.405, 1.448), (-.10, 5.425, 1.440), (-.10, 5.37, 1.372)], .13, (1, 0, 0), "boca", BODY)      # toma abatible
    tubo(S, (0, 7.85, 1.335), (0, 7.85, 1.362), .105, "claro", 14, TAIL, .085); s_ = 8.75; chapa(S, [(-.11, s_, 1.352), (.11, s_, 1.352), (.11, s_ + .17, 1.350), (-.11, s_ + .17, 1.350)], .018, (0, 0, 1), "oscuro", TAIL)
    for x, s in ((.33, 6.55), (-.33, 6.55), (.36, 8.25), (-.36, 8.25)): tubo(S, (x, s, 1.335), (x, s, 1.352), .030, "oscuro", 8, TAIL)
    for sx in (1, -1):
        w = lambda s, h: ancho(CENTRO_E, s, h)
        for j, h in enumerate((.74, .55, .36, .17, -.02)):                # puertas auxiliares entreabiertas
            a = w(3.86, h); c_ = w(4.04, h); P = [(sx * (a + .006), 3.85, h + .045), (sx * (a + .006), 3.85, h - .045), (sx * (c_ - .075), 4.03, h - .045), (sx * (c_ - .075), 4.03, h + .045)]
            for e in (1, -1): cara(S, [(x - sx * .004 * e, s, hh) for x, s, hh in P], "puerta", (sx * (a - e * .5), 3.95, h), None, BODY)
        x = w(4.20, .02); chapa(S, [(sx * x, 4.16, .035), (sx * (x + .11), 4.20, .03), (sx * (x + .11), 4.36, .02), (sx * x, 4.40, .02)], .016, (0, 0, 1), "claro", BODY)                                    # aleta clara bajo las puertas
        for s in (5.50, 5.60): 
            for k in range(6): w_ = math.pi * 2 * (k + .5) / 12 - math.pi / 2 if sx > 0 else math.pi * 2 * (k + .5) / 12 + math.pi / 2; tubo(S, (sx * 1.19 + .19 * math.cos(w_), s, .39 + .215 * math.sin(w_)), (sx * 1.19 + .215 * math.cos(w_), s, .39 + .24 * math.sin(w_)), .012, "claro", 5, BODY)      # pernos del collar de la tobera
        x = w(8.7, .95); cuerpo(S, [(s, sx * (w(s, 1.12) - .082), a, 1.12 + b_, 1.12 - b_, 1.12, 3.2) for s, a, b_ in ((9.66, .030, .085), (9.70, .065, .120), (9.78, .092, .140), (10.15, .096, .142), (10.56, .092, .140), (10.66, .062, .118), (10.71, .030, .085))], 16, "gris", "persiana_%d" % sx, TAIL, "gris", "gris", None, True)      # abultamiento de las persianas
        for s, h in ((9.42, -.02), (10.9, .14)): x = w(s, h) - .01; chapa(S, [(sx * x, s, h), (sx * (x + .05), s + .02, h), (sx * (x + .05), s + .14, h), (sx * x, s + .16, h)], .014, (0, 0, 1), "oscuro", TAIL)
        for s in (4.95, 6.95): tubo(S, (sx * .50, s, -.36), (sx * .50, s + .42, -.36), .055, "quilla", 8, BODY, .045)                                                                                     # herrajes de las quillas
    chapa(S, [(0, 5.35, -.41), (0, 5.40, -.46), (0, 5.62, -.46), (0, 5.66, -.41)], .10, (1, 0, 0), "oscuro", BODY); chapa(S, [(0, 6.05, -.41), (0, 6.08, -.45), (0, 6.16, -.45), (0, 6.20, -.40)], .05, (1, 0, 0), "oscuro", BODY); tubo(S, (0, 9.21, -.18), (0, 9.21, -.235), .045, "rojo", 8, TAIL, .030)
    # sonda de reabastecimiento, a la izquierda sobre la toma de aire
    cuerpo(S, suave([(4.22, .88, .055, .985, .875, .93, 2), (4.50, .90, .085, 1.06, .89, .97, 2), (5.1, .86, .10, 1.14, .92, 1.03, 2), (5.7, .80, .05, 1.20, 1.08, 1.14, 2)], .4), 10, "gris", "sonda", BODY); tubo(S, (.88, 4.06, .925), (.88, 4.13, .927), .022, "oscuro", 10, BODY, .040); tubo(S, (.88, 4.13, .927), (.88, 4.26, .93), .044, "bronce", 10, BODY, .055); [tubo(S, (.90 - .05 * (s - 4.5), s, .965 + .10 * (s - 4.5)), (.90 - .05 * (s - 4.5), s + .03, .968 + .10 * (s - 4.5)), g, "claro", 10, BODY) for s, g in ((4.44, .092), (4.78, .105), (5.12, .112))]
    for sx in (1, -1):
        # tobera delantera (aire frio): carena con la escarapela y boca hacia atras
        cuerpo(S, suave([(4.38, sx * 1.12, .02, .42, .36, .39, 2), (4.62, sx * 1.13, .15, .58, .20, .39, 2.4), (5.0, sx * 1.14, .235, .665, .115, .39, 2.8), (5.46, sx * 1.16, .235, .66, .12, .39, 3)], .16), 16, "gris", "fria_%d" % sx, BODY, None, "oscuro", None, True)
        cuerpo(S, [(5.44, sx * 1.175, .195, .625, .155, .39, 3), (5.70, sx * 1.22, .195, .62, .16, .39, 3.4), (5.95, sx * 1.27, .18, .60, .18, .39, 3.6)], 16, "tobera1", "fria2_%d" % sx, BODY, None, "boca")
        # tobera trasera (gases calientes) y chapa termica
        cuerpo(S, suave([(6.75, sx * .86, .06, .30, .05, .17, 2.2), (7.05, sx * .93, .16, .42, -.07, .17, 2.6), (7.35, sx * .97, .19, .44, -.10, .17, 3), (7.85, sx * 1.06, .17, .40, -.06, .17, 3.4)], .25), 16, "tobera2", "cal_%d" % sx, TAIL, None, "boca")
        # quillas de la panza (LIDS), con sus escalones
        L = [(4.62, -.40), (4.60, -.50), (4.68, -.58), (4.95, -.60), (5.20, -.62), (5.42, -.71), (5.75, -.74), (5.98, -.80), (6.40, -.83), (7.75, -.84), (7.98, -.80), (8.10, -.68), (8.12, -.28)]
        chapa(S, [(sx * (.50 + .30 * (-.28 - h)), s, h) for s, h in L], .06, (sx * .96, 0, .29), "quilla", BODY, "lids_%d" % sx)
        chapa(S, [(0, 4.30, -.40), (sx * .50, 4.30, -.39), (sx * .50, 4.36, -.56), (sx * .40, 4.38, -.62), (0, 4.38, -.62)], .04, (0, .97, .24), "valla", BODY)
        ala(S, sx)
        # estabilizador, con 15 grados de diedro negativo
        g = lambda x: 1.16 - .268 * x; E = [((sx * x, a, g(x)), (sx * x, z, g(x)), t) for x, a, z, t in ((.12, 11.95, 13.62, .12), (.35, 12.13, 13.68, .11), (.9, 12.60, 13.86, .085), (1.5, 13.10, 14.05, .06), (2.02, 13.54, 14.22, .035), (2.12, 13.72, 14.24, .02))]
        plano(S, E, "ala", "estab_%d" % sx, (sx * .26, 0, .966), TAIL, kinds={1: "ala", -1: "ala_inf"})
        chapa(S, [(sx * .20, 10.9, .10), (sx * .52, 11.35, -.04), (sx * .52, 11.75, -.04), (sx * .20, 11.95, .20)], .03, (0, 0, 1), "panza", TAIL)                              # aletas de la panza trasera
    # deriva, con la toma de ventilacion en su base, y quilla trasera
    plano(S, [((0, a, h), (0, z, h), t) for h, a, z, t in ((1.22, 10.95, 13.62, .17), (1.42, 11.25, 13.645, .16), (1.56, 11.62, 13.66, .15), (1.74, 11.92, 13.68, .14), (2.1, 12.27, 13.72, .125), (2.5, 12.66, 13.77, .105), (2.83, 12.98, 13.81, .085), (3.02, 13.20, 13.835, .07), (3.13, 13.42, 13.85, .05), (3.18, 13.64, 13.86, .03))], "deriva", "deriva", (1, 0, 0), TAIL)
    cuerpo(S, [(9.78, 0, .085, 1.475, 1.25, 1.38, 2.2), (10.4, 0, .09, 1.475, 1.25, 1.37, 2.2), (11.35, 0, .07, 1.47, 1.25, 1.36, 2.2)], 12, "lomo", "ventila", TAIL, "hueco")
    plano(S, [((0, a, h), (0, z, h), t) for h, a, z, t in ((.75, 11.2, 13.55, .16), (.28, 11.1, 13.55, .14), (.08, 11.45, 13.52, .12), (-.03, 12.1, 13.42, .09), (-.06, 12.6, 13.24, .05))], "deriva", "ventral", (1, 0, 0), TAIL)
    # aguijon de cola, con las toberas de control
    cuerpo(S, suave([(13.55, 0, .17, 1.30, .97, 1.135, 2.4), (14.16, 0, .165, 1.295, .975, 1.135, 2.4)], .3), 20, "gris", "aguijon", TAIL)
    cuerpo(S, suave([(14.16, 0, .170, 1.300, .970, 1.135, 2.3), (14.28, 0, .155, 1.285, .985, 1.134, 2.1), (14.40, 0, .115, 1.245, 1.02, 1.133, 2), (14.47, 0, .065, 1.195, 1.07, 1.132, 2)], .08), 20, "domo", "domo", TAIL, None, "domo")
    tubo(S, (0, 14.46, 1.13), (0, 14.52, 1.13), .030, "claro", 10, TAIL, .024); tubo(S, (0, 14.52, 1.13), (0, 14.55, 1.13), .024, "oscuro", 8, TAIL, .008)
    for sx in (1, -1):
        tubo(S, (sx * .150, 14.04, 1.13), (sx * .185, 14.04, 1.13), .058, "oscuro", 12, TAIL, .050); tubo(S, (sx * .180, 14.04, 1.13), (sx * .187, 14.04, 1.13), .036, "boca", 10, TAIL)       # toberas de control
        chapa(S, [(sx * .168, 13.80, 1.075), (sx * .168, 13.80, 1.185), (sx * .168, 13.91, 1.185), (sx * .168, 13.91, 1.075)], .02, (1, 0, 0), "boca", TAIL)
        tubo(S, (sx * .105, 14.33, 1.06), (sx * .145, 14.34, 1.045), .026, "claro", 8, TAIL, .016); tubo(S, (sx * .105, 14.33, 1.21), (sx * .140, 14.34, 1.225), .022, "oscuro", 8, TAIL, .014)
        g = lambda x: 1.16 - .268 * x                                       # descargadores de estatica
        for x, s in ((1.2, 13.94), (1.6, 14.07), (2.0, 14.20)): tubo(S, (sx * x, s, g(x)), (sx * x, s + .09, g(x)), .005, "oscuro", 3, TAIL, .003, False)
        tubo(S, (sx * .30, 11.72, .80), (sx * .345, 11.73, .80), .04, "oscuro", 8, TAIL, .028)
        chapa(S, [(sx * .50, 10.3, .92), (sx * .56, 10.36, .92), (sx * .56, 10.50, .92), (sx * .50, 10.56, .92)], .02, (0, 0, 1), "oscuro", TAIL)                                                   # toma pequeña
    for h, s in ((2.0, 13.71), (2.4, 13.76), (2.8, 13.81)): tubo(S, (0, s, h), (0, s + .09, h), .005, "oscuro", 3, TAIL, .003, False)
    for h in (1.62, 2.06, 2.50, 2.92): s = 13.31 + .096 * (h - 1.62); chapa(S, [(0, s - .05, h - .03), (0, s - .05, h + .03), (0, s + .07, h + .02), (0, s + .07, h - .02)], .085 - .022 * (h - 1.62), (1, 0, 0), "oscuro", TAIL)      # bisagras del timon
    tubo(S, (0, 13.70, 3.17), (0, 13.70, 3.235), .030, "claro", 8, TAIL, .020); tubo(S, (0, 13.42, 2.98), (0, 13.42, 2.981), .001, "oscuro", 3, TAIL, .001, False)
    chapa(S, [(0, 12.52, 2.36), (0, 12.40, 2.40), (0, 12.40, 2.43), (0, 12.58, 2.43)], .012, (1, 0, 0), "oscuro", TAIL)                                                                          # antena del borde de ataque
    return S

def normales(verts, corte=.72):
    """Luz suave: en cada punto se promedian las normales de las caras vecinas que forman poco angulo; los cantos quedan vivos."""
    G = {}
    for v in verts: G.setdefault(tuple(round(c, 2) for c in v["pos"]), []).append(v)
    for g in G.values():
        N = list({tuple(round(c, 4) for c in v["normal"]) for v in g})
        for v in g: n = v["normal"]; v["_n"] = sg.norm(tuple(map(sum, zip(*[m for m in N if sg.dot(m, n) > corte])))) if len(N) > 1 else n
    for v in verts: v["normal"] = v.pop("_n")

# ----------------------------------------------------------------------------- pintura
G1, G2, G3 = (140, 144, 146), (131, 135, 138), (152, 155, 156)     # gris de los costados, del lomo y de la panza
tono = lambda k, c=G1: tuple(int(min(255, v * k)) for v in c)
COLOURS = {"gris": G1, "lomo": G2, "panza": G3, "valla": tono(.95), "ala": G2, "ala_inf": G3, "deriva": G1, "deposito": tono(1.08), "quilla": G3, "labio": tono(1.04), "conducto": (104, 107, 108), "conducto2": (52, 54, 56), "motor": (32, 34, 36), "cristal": (30, 36, 42), "optica": (26, 30, 36), "hueco": (24, 25, 26), "boca": (22, 21, 20),
           "oscuro": (52, 54, 56), "claro": (176, 179, 178), "goma": (30, 30, 30), "rojo": (170, 28, 26), "bronce": (128, 104, 66), "tobera1": (112, 113, 111), "tobera2": (60, 57, 54), "amraam": (182, 185, 184), "amraam_p": (205, 207, 204), "sidewinder": (176, 180, 180), "sidewinder_p": (60, 62, 64), "banda0": (196, 156, 44), "banda1": (112, 66, 42), "junta": (112, 115, 116), "lerx": (122, 127, 130), "borde": (124, 131, 136), "luz_i": (176, 30, 28), "luz_d": (34, 128, 70), "formacion": (172, 165, 118), "puerta": (126, 130, 132), "marco": (120, 124, 126), "domo": (126, 128, 128), "aleta_m": (164, 168, 168)}
COLOURS.update({k + "_top": v for k, v in list(COLOURS.items())})
PLAIN, GRIME = set(COLOURS), 0.3

def extra(img, d, charts, density, to_px):
    """Detalle pintado a tres veces el tamaño y reducido: paneles, remaches, desgaste y marcas."""
    import numpy as np
    K = 3; A = np.asarray(img.convert("RGB")).astype(np.float32); rng = np.random.default_rng(9); g = np.zeros(A.shape[:2], np.float32)
    for n, p in ((40, .035), (130, .035), (420, .025)): g += p * (np.asarray(Image.fromarray(rng.random((n, n)).astype(np.float32)).resize(img.size, Image.BICUBIC)) * 2 - 1)
    lona = Image.fromarray(np.clip(A * (1 + g[..., None]), 0, 255).astype(np.uint8)).resize((img.width * K, img.height * K), Image.NEAREST)
    capa = Image.new("RGBA", lona.size, (0, 0, 0, 0)); pinta(lona, capa, charts, density * K, lambda c, p: tuple(v * K for v in to_px(c, p)))
    img.paste(lona.resize(img.size, Image.BOX))

def pinta(lona, capa, charts, density, to_px):
    from PIL import ImageFilter
    D = ImageDraw.Draw(lona); u = density * M; ch = {c["key"]: c for c in charts if isinstance(c["key"], str)}; lw = max(2, round(.010 * u)); JU, RE = tono(.70), tono(.80); NE = (26, 27, 28); rnd = random.Random(4)
    font = lambda h: ImageFont.truetype(sg.FONT, max(8, int(h * u)))
    estado = {}
    def cierra():
        """Lo pintado en una pieza no sale de ella: fuera de su contorno se recupera lo que habia."""
        if not estado: return
        c, antes = estado.pop("c"), estado.pop("antes"); X = [[to_px(c, p) for p in f["pts"]] for f in c["faces"]]; x0, y0 = [int(min(p[i] for P in X for p in P)) - 4 for i in (0, 1)]; x1, y1 = [int(max(p[i] for P in X for p in P)) + 5 for i in (0, 1)]
        m = Image.new("L", (x1 - x0, y1 - y0), 0); e = ImageDraw.Draw(m)
        for P in X: P = [(a - x0, b - y0) for a, b in P]; e.polygon(P, fill=255); e.line(P + P[:1], fill=255, width=5)
        antes.paste(lona.crop((x0, y0, x1, y1)), (x0, y0), m); lona.paste(antes)
    def en(c):
        cierra(); lado = {"_i": 1, "_d": -1}.get(c[-2:], 0); X = {"morro": lambda s, h: ancho(MORRO_E, s, h), "centro": lambda s, h: ancho(CENTRO_E, s, h), "cabina": ancho_cabina}.get(c.split("_")[0]) if lado else None
        c = ch[c]; estado.update(c=c, antes=lona.copy()); return (lambda x, s, h: to_px(c, Q(lado * X(s, h), s, h))) if X else (lambda x, s, h: to_px(c, Q(x, s, h)))
    def tramos(c):
        for k in [k for k in ch if k.startswith(c + ":")]: yield en(k)
    def mancha(poligonos, color, alfa, radio):
        """Suciedad difuminada: se dibuja aparte y se funde con la pintura."""
        m = Image.new("L", (lona.width // 6, lona.height // 6), 0); e = ImageDraw.Draw(m)
        for P in poligonos: e.polygon([(a / 6, b / 6) for a, b in P], fill=alfa)
        m = m.filter(ImageFilter.GaussianBlur(radio * u / 6)).resize(lona.size, Image.BILINEAR); lona.paste(Image.new("RGB", lona.size, color), (0, 0), m)
    def escarapela(q, r, sy=1.0):
        for k, col in ((1, (166, 30, 38)), (.74, (226, 172, 38)), (.36, (166, 30, 38))): g = r * k * u; D.ellipse((q[0] - g, q[1] - g * sy, q[0] + g, q[1] + g * sy), fill=col)
    def texto(q, t, h, col): D.text(q, t, fill=col, font=font(h), anchor="mm")
    def inclinado(q, t, h, col, ang):
        f = font(h); b = f.getbbox(t); i = Image.new("L", (b[2] + 8, b[3] + 8), 0); ImageDraw.Draw(i).text((4, 4), t, fill=255, font=f); i = i.rotate(ang, expand=True, resample=Image.BICUBIC); lona.paste(Image.new("RGB", i.size, col), (int(q[0] - i.width / 2), int(q[1] - i.height / 2)), i)
    def remaches(P, col=None, paso=.055, g=.0075):
        """Fila de remaches a lo largo de una linea quebrada (en pixeles)."""
        col = col or tono(.78)
        for a, b in zip(P, P[1:]):
            m = max(1, int(math.dist(a, b) / (paso * u)))
            for k in range(m + 1): x, y = a[0] + (b[0] - a[0]) * k / m, a[1] + (b[1] - a[1]) * k / m; D.ellipse((x - g * u, y - g * u, x + g * u, y + g * u), fill=col)
    def linea(P, col=JU, w=1): D.line(P, fill=col, width=max(1, int(lw * w)))
    # --- suciedad
    for sx, z in ((1, "i"), (-1, "d")):
        q = en("centro_" + z); mancha([[q(0, 7.8, .40), q(0, 8.6, .55), q(0, 10.4, .50), q(0, 11.4, .42), q(0, 10.6, .12), q(0, 8.8, -.15), q(0, 7.8, -.1)]], (66, 54, 44), 195, .12)
        mancha([[q(0, 7.7, .36), q(0, 8.9, .42), q(0, 9.1, .05), q(0, 7.7, .0)]], (40, 34, 30), 190, .08)
    for sx in (1, -1):
        q = en("ala_%d_1" % sx); mancha([[q(sx * x0, borde(x0)[0] + a, 0), q(sx * x1, borde(x1)[0] + a, 0), q(sx * x1, borde(x1)[1] - b, 0), q(sx * x0, borde(x0)[1] - b, 0)] for x0, x1, a, b in ((.9, 1.5, .6, .9), (2.2, 2.9, .5, .7), (3.5, 4.1, .3, .4))], (170, 171, 166), 80, .22)
        mancha([[q(sx * .9, 7.9, 0), q(sx * 1.7, 8.1, 0), q(sx * 1.7, 9.2, 0), q(sx * .9, 9.1, 0)]], (70, 70, 70), 50, .15)
    # --- fuselaje: paneles, remaches, rejillas y marcas
    for sx, z in ((1, "i"), (-1, "d")):
        q = en("morro_" + z); R = lambda s0, s1, h0, h1, q=q, col=JU, w=1: linea([q(0, s0, h0), q(0, s1, h0), q(0, s1, h1), q(0, s0, h1), q(0, s0, h0)], col, w)
        for s in (1.02, 1.62, 2.32, 3.10): linea([q(0, s, .9), q(0, s, -.4)])
        linea([q(0, 1.02, .10), q(0, 3.6, .12)], RE); R(1.15, 1.50, .16, .40); R(1.72, 2.12, .14, .44); R(2.42, 2.86, -.10, .08); R(1.10, 1.42, -.12, .04)
        for s0 in (1.95, 2.72): D.line([q(0, s0, -.045), q(0, s0 + .34, -.045)], fill=(186, 182, 118), width=int(.028 * u))          # luces de formacion
        for L in ([(1.14, .15), (1.51, .15), (1.51, .41), (1.14, .41)], [(1.71, .13), (2.13, .13), (2.13, .45), (1.71, .45)], [(2.41, -.11), (2.87, -.11), (2.87, .09), (2.41, .09)], [(2.50, .14), (2.80, .14), (2.80, .30), (2.50, .30)]): P = [q(0, *p) for p in L]; remaches(P + P[:1])
        for s in (.985, 1.055, 1.60, 2.30, 3.08): remaches([q(0, s, h / 20) for h in range(-5, 15)], paso=.05)
        linea([q(0, 1.60, .50), q(0, 1.78, .56), q(0, 2.6, .66), q(0, 3.4, .78)], tono(.82), 1.2); remaches([q(0, 1.60, .47), q(0, 2.6, .63), q(0, 3.4, .75)])
        for j in range(3): linea([q(0, 1.22 + .02 * j, .06 - .03 * j), q(0, 1.36 + .02 * j, .06 - .03 * j)], (178, 182, 184), 1.2)                # rotulos pequeños
        R(2.90, 3.20, .02, .22); R(3.28, 3.52, -.16, .0); linea([q(0, 2.98, -.02), q(0, 3.14, -.02)], (178, 182, 184), 1.2)
        for s, h in ((1.66, .30), (2.20, .02), (2.36, .22), (3.02, -.14), (3.40, .22)): a = q(0, s, h); g = .022 * u; D.ellipse((a[0] - g, a[1] - g, a[0] + g, a[1] + g), outline=tono(.6), width=lw)
        mancha([[q(0, 2.9, .30), q(0, 3.3, .34), q(0, 3.3, -.10), q(0, 2.9, -.05)]], (92, 88, 82), 70, .07); mancha([[q(0, 1.0, -.10), q(0, 3.6, -.22), q(0, 3.6, -.4), q(0, 1.0, -.3)]], (86, 84, 80), 70, .06)
        texto(q(0, 2.26, .43), "ARMADA", .20, (192, 196, 198)); texto(q(0, 2.26, .265), "01-914", .105, (184, 188, 190))
        s = 2.92; D.polygon([q(0, s, .56), q(0, s + .17, .56), q(0, s + .085, .40)], outline=(194, 198, 199), width=int(lw * 1.5)); D.rectangle(sorted_box(q(0, 3.14, .57), q(0, 3.50, .38)), fill=(172, 176, 178))
        for j in range(4): linea([q(0, 3.17, .54 - .042 * j), q(0, 3.47, .54 - .042 * j)], (140, 145, 148), .8)
        q = en("centro_" + z); R = lambda s0, s1, h0, h1, q=q, col=JU, w=1: linea([q(0, s0, h0), q(0, s1, h0), q(0, s1, h1), q(0, s0, h1), q(0, s0, h0)], col, w)
        for P in ([(7.9, -.2), (7.9, .62), (8.9, .60), (8.9, -.1)],): D.polygon([q(0, *p) for p in P], fill=(112, 106, 98))                                                                 # chapa termica tras la tobera caliente
        for j in range(9): linea([q(0, 7.95 + .115 * j, .60), q(0, 7.95 + .115 * j, -.2)], (78, 70, 62), 1.1)
        for h in (.08, .34): linea([q(0, 7.9, h), q(0, 8.9, h)], (78, 70, 62), 1)
        P = [q(0, *p) for p in ((7.9, .62), (8.9, .60), (8.9, -.1))]; linea(P, NE, 1.3); remaches([q(0, 7.9, .65), q(0, 8.93, .63), q(0, 8.93, -.1)], (84, 80, 74), .05)
        for j in range(9): s = 9.0 + .42 * j; linea([q(0, s, .95), q(0, s, -.2)], tono(.86), .9)                                                                                                   # cuadernas marcadas
        P = [q(0, *p) for p in ((9.02, .86), (9.06, .90), (9.44, .90), (9.48, .86), (9.48, .40), (9.44, .36), (9.06, .36), (9.02, .40))]; D.polygon(P, fill=(128, 126, 120)); linea(P + P[:1], tono(.55), 1.3); remaches(P + P[:1], tono(.66))
        linea([q(0, 4.22, .98), q(0, 6.3, 1.06)], RE); linea([q(0, 4.22, -.12), q(0, 7.8, -.12)], JU, 1.1); remaches([q(0, 4.30, -.09), q(0, 7.8, -.09)]); linea([q(0, 5.95, 1.0), q(0, 5.95, -.12)]); remaches([q(0, 6.0, 1.0), q(0, 6.0, -.1)]); linea([q(0, 4.62, 1.0), q(0, 4.62, .72)]); linea([q(0, 4.62, .06), q(0, 4.62, -.4)])
        for a, b, c_, e in ((4.30, 4.55, .74, .92), (4.68, 5.10, .74, .92), (6.10, 6.62, -.06, .16), (6.10, 6.62, .22, .50), (4.75, 5.35, -.06, .06), (6.72, 7.02, .60, .86)): R(a, b, c_, e); P = [q(0, *p) for p in ((a + .03, c_ + .03), (b - .03, c_ + .03), (b - .03, e - .03), (a + .03, e - .03))]; remaches(P + P[:1])
        for s, h in ((4.42, .83), (6.36, .36), (6.36, .05), (5.05, .0), (8.5, .78), (9.95, .76), (11.25, .68), (12.25, .60)): a = q(0, s, h); g = .020 * u; D.ellipse((a[0] - g, a[1] - g, a[0] + g, a[1] + g), outline=tono(.6), width=lw); D.line([(a[0] - g * .6, a[1]), (a[0] + g * .6, a[1])], fill=tono(.6), width=lw)
        for s, h in ((5.55, -.04), (6.80, -.02)): a = q(0, s, h); D.ellipse((a[0] - .16 * u, a[1] - .05 * u, a[0] + .16 * u, a[1] + .05 * u), fill=(172, 175, 175), outline=RE)
        for s, h, w_ in ((4.52, .62, .12), (8.15, .97, .16), (10.75, .86, .12), (11.9, .88, .10)): [linea([q(0, s, h - .022 * j), q(0, s + w_ * (1 - .2 * j), h - .022 * j)], (106, 110, 112), .9) for j in range(3)]               # rotulos de servicio
        mancha([[q(0, s, 1.0), q(0, s + .06, 1.0), q(0, s + .10, h), q(0, s + .03, h)] for s, h in ((4.65, .5), (6.28, .3), (7.3, .6), (9.3, .5), (10.5, .55), (11.7, .6), (12.4, .65))], (96, 92, 86), 95, .03)
        mancha([[q(0, 4.2, -.18), q(0, 7.9, -.16), q(0, 7.9, -.45), q(0, 4.2, -.45)]], (96, 94, 90), 90, .06); mancha([[q(0, 4.6, 1.2), q(0, 9.4, 1.25), q(0, 9.4, 1.08), q(0, 4.6, 1.0)]], (168, 169, 165), 60, .07)
        for s in (4.22, 6.3, 7.9, 9.35, 10.55, 11.75, 12.7): linea([q(0, s, 1.4), q(0, s, -.45)])
        linea([q(0, 8.0, .98), q(0, 13.6, 1.06)], RE); linea([q(0, 9.35, .20), q(0, 12.7, .62)], RE)
        for a in range(6):                                              # puertas auxiliares de la toma de aire
            h0 = .80 - .19 * a; D.polygon([q(0, 3.84, h0), q(0, 4.02, h0 - .01), q(0, 4.02, h0 - .105), q(0, 3.84, h0 - .12)], fill=NE); P = [q(0, 3.84, h0), q(0, 4.02, h0 - .01), q(0, 4.02, h0 - .105), q(0, 3.84, h0 - .12)]; linea(P + P[:1], tono(1.18), 1.2)
        R(9.55, 10.35, .62, .92); R(8.15, 8.85, .60, .90); R(11.0, 11.5, .55, .80); R(6.45, 7.3, .62, .88)
        R(9.75, 10.62, 1.02, 1.24, col=tono(1.12), w=2)                                                                               # rejillas de la bodega de equipos
        for s0 in (9.83, 10.22):                                          # dos columnas de persianas
            for j in range(7): h0 = 1.222 - .027 * j; D.polygon([q(0, s0, h0), q(0, s0 + .27, h0), q(0, s0 + .27, h0 - .016), q(0, s0, h0 - .016)], fill=NE); linea([q(0, s0, h0 - .018), q(0, s0 + .27, h0 - .018)], tono(1.2), .7)
        P = [q(0, *p) for p in ((9.73, 1.005), (10.64, 1.005), (10.64, 1.255), (9.73, 1.255))]; remaches(P + P[:1])
        for s in (7.86, 9.31, 10.51, 11.79, 12.66): remaches([q(0, s, h / 20) for h in range(-4, 27)], paso=.05)
        P = [q(0, *p) for p in ((10.98, .53), (11.52, .53), (11.52, .82), (10.98, .82))]; remaches(P + P[:1]); P = [q(0, *p) for p in ((9.53, .60), (10.37, .60), (10.37, .94), (9.53, .94))]; remaches(P + P[:1])
        R(12.05, 12.45, .52, .70); R(12.82, 13.2, .72, .92)
        for P in ([(4.10, .70), (4.46, .47), (4.46, .42), (4.10, .63)], [(4.10, .02), (4.46, .24), (4.46, .29), (4.10, .09)]): D.polygon([q(0, *p) for p in P], fill=(176, 180, 182))                 # aviso de la toma de aire
        R(4.12, 4.40, .31, .40, col=(176, 180, 182), w=1.6); linea([q(0, 4.15, .355), q(0, 4.37, .355)], (176, 180, 182), 2)
        texto(q(0, 11.28, 1.01), "VA.1B-24", .095, NE); D.rectangle(sorted_box(q(0, 11.66, 1.14), q(0, 11.72, 1.0)), fill=NE); a = q(0, 12.15, .78); g = .045 * u; D.ellipse((a[0] - g, a[1] - g, a[0] + g, a[1] + g), fill=NE)
        for s in (4.22, 9.35, 10.55, 11.75): [D.ellipse((p[0] - 2, p[1] - 2, p[0] + 2, p[1] + 2), fill=RE) for p in (q(0, s + .05, 1.0 - .06 * j) for j in range(16))]
        q0 = en("persiana_%d_%s" % (sx, z)); q = lambda s, h: q0(sx * (ancho(CENTRO_E, s, 1.12) + .03), s, h)
        for s0 in (9.86, 10.20):
            D.polygon([q(s0 - .02, 1.235), q(s0 + .29, 1.235), q(s0 + .29, 1.035), q(s0 - .02, 1.035)], fill=tono(1.10)); P = [q(s0 - .02, 1.235), q(s0 + .29, 1.235), q(s0 + .29, 1.035), q(s0 - .02, 1.035)]; linea(P + P[:1], tono(.62), 1.1)
            for j in range(7): h0 = 1.222 - .027 * j; D.polygon([q(s0, h0), q(s0 + .27, h0), q(s0 + .27, h0 - .017), q(s0, h0 - .017)], fill=NE)
        q = en("fria_%d_%s" % (sx, "i" if sx > 0 else "d")); x = sx * 1.375; escarapela(q(x, 5.08, .39), .20); linea([q(sx * 1.2, 4.64, .6), q(sx * 1.28, 4.64, .39), q(sx * 1.2, 4.64, .15)]); linea([q(x, 5.38, .7), q(x, 5.38, .1)]); D.polygon([q(sx * 1.17, 4.47, .39), q(sx * 1.25, 4.60, .42), q(sx * 1.25, 4.60, .36)], fill=NE)
        # deriva
        q = en("deriva_%d" % sx); D.polygon([q(0, 13.34, 1.30), q(0, 13.50, 2.97), q(0, 13.95, 2.97), q(0, 13.75, 1.30)], fill=tono(.90))                                                        # timon, algo mas oscuro
        linea([q(0, 13.28, 1.30), q(0, 13.455, 2.98)], NE, 1.4); linea([q(0, 13.34, 1.30), q(0, 13.515, 2.98)], tono(.5), 1.2); linea([q(0, 13.40, 2.98), q(0, 13.95, 2.98)], JU, 1.5); linea([q(0, 12.95, 2.86), q(0, 13.46, 2.90)], JU, 1.2); remaches([q(0, 12.95, 2.83), q(0, 13.44, 2.87)], paso=.05)
        linea([q(0, 11.86, 1.36), q(0, 11.90, 1.72)], JU, 1.2); remaches([q(0, 11.90, 1.36), q(0, 11.94, 1.74)]); remaches([q(0, 11.3, 1.38), q(0, 13.25, 1.38)]); linea([q(0, 11.95, 1.66), q(0, 13.30, 1.66)], RE); linea([q(0, 12.62, 2.40), q(0, 13.38, 2.40)], RE); linea([q(0, 12.95, 1.66), q(0, 13.16, 2.86)], RE)
        D.polygon([q(0, 11.80, 1.66), q(0, 12.64, 2.46), q(0, 13.04, 2.86), q(0, 13.04, 2.82), q(0, 12.68, 2.44), q(0, 11.90, 1.68)], fill=(150, 140, 100))                                            # borde de ataque gastado
        mancha([[q(0, 12.3, 1.9), q(0, 12.9, 1.8), q(0, 13.2, 2.3), q(0, 12.8, 2.4)]], (166, 168, 166), 70, .12); mancha([[q(0, 11.6, 1.2), q(0, 13.7, 1.2), q(0, 13.7, 1.36), q(0, 11.6, 1.36)]], (92, 88, 82), 80, .05)
        for a, b, w in (((12.40, 2.10), (12.46, 1.92), .6), ((12.46, 1.92), (12.58, 1.86), .6), ((12.9, 2.6), (12.86, 2.44), .6)): linea([q(0, *a), q(0, *b)], tono(.78), w)                      # grietas de pintura
        texto(q(0, 12.50, 1.50), "ARMADA", .205, (194, 198, 200)); D.line([q(0, 12.62, 1.76), q(0, 13.10, 2.44)], fill=tono(.72), width=int(.058 * u)); D.line([q(0, 12.63, 1.775), q(0, 13.09, 2.425)], fill=(206, 208, 178), width=int(.036 * u))
        texto(q(0, 13.24, 2.30), "14", .13, NE); texto(q(0, 12.76, 2.24), "2", .10, (178, 182, 184))
        a = q(0, 13.17, 2.64); w = .165 * u; Y = (222, 160, 36); V_ = (150, 84, 24)                                                             # emblema: alas, ancla y corona
        for e in (1, -1):
            D.polygon([(a[0], a[1] + w * .02), (a[0] + e * w * .45, a[1] - w * .10), (a[0] + e * w, a[1] - w * .20), (a[0] + e * w * .82, a[1] + w * .02), (a[0] + e * w * .60, a[1] + w * .16), (a[0] + e * w * .34, a[1] + w * .28), (a[0], a[1] + w * .36)], fill=Y, outline=V_)
            for k in (.35, .6): D.line([(a[0] + e * w * .12, a[1] + w * .12), (a[0] + e * w * (k + .25), a[1] + w * (.16 - .3 * k))], fill=V_, width=max(1, lw // 2))
        g = w * .16; D.ellipse((a[0] - g, a[1] - g * .4, a[0] + g, a[1] + g * 1.9), fill=(156, 32, 34), outline=V_); D.polygon([(a[0] - g, a[1] - g * .8), (a[0] - g * 1.3, a[1] - g * 2.2), (a[0], a[1] - g * 1.7), (a[0] + g * 1.3, a[1] - g * 2.2), (a[0] + g, a[1] - g * .8)], fill=(156, 32, 34), outline=V_); D.ellipse((a[0] - g * .4, a[1] - g * 2.9, a[0] + g * .4, a[1] - g * 2.0), fill=Y)
        q = en("ventral_%d" % sx); linea([q(0, 11.6, .30), q(0, 13.4, .30)], RE); remaches([q(0, 11.5, .34), q(0, 13.45, .34)]); linea([q(0, 12.75, .7), q(0, 12.75, -.1)], JU, 1.2); remaches([q(0, 12.80, .7), q(0, 12.80, -.1)]); P = [q(0, *p) for p in ((11.9, .06), (12.6, .06), (12.6, .24), (11.9, .24))]; linea(P + P[:1], RE); mancha([[q(0, 11.1, .6), q(0, 13.5, .7), q(0, 13.5, .45), q(0, 11.1, .25)]], (78, 70, 62), 110, .08)
        q = en("aguijon_" + z); D.polygon([q(0, 13.74, 1.26), q(0, 14.15, 1.26), q(0, 14.15, 1.0), q(0, 13.74, 1.0)], fill=(176, 174, 166)); P = [q(0, *p) for p in ((13.76, 1.24), (14.13, 1.24), (14.13, 1.02), (13.76, 1.02))]; remaches(P + P[:1], (90, 88, 84), .04); linea([q(0, 13.735, 1.3), q(0, 13.735, .97)], NE, 1.2); linea([q(0, 14.15, 1.3), q(0, 14.15, .97)], NE, 1.4)
        mancha([[q(0, 13.95, 1.2), q(0, 14.14, 1.2), q(0, 14.14, 1.05), q(0, 13.95, 1.05)]], (60, 54, 48), 110, .025)
        # deposito, misiles, sonda y quillas
        for zz in "id":                                                    # deposito: costuras, remaches, tapas, rotulos y cono de cola claro
            q0 = en("dep_%d_%s" % (sx, zz)); h = ALA(1.95) - .715; q = lambda s, v: q0(sx * 1.95 + (.3 if zz == "i" else -.3), s, h + v)
            D.polygon([q(5.4, .4), q(5.68, .4), q(5.68, -.4), q(5.4, -.4)], fill=(150, 146, 112)); D.polygon([q(9.22, .4), q(10.3, .4), q(10.3, -.4), q(9.22, -.4)], fill=(170, 173, 173))
            for s in (6.30, 7.05, 8.45, 9.22, 9.55): linea([q(s, .4), q(s, -.4)], JU, 1.2); remaches([q(s + .045, .35), q(s + .045, -.35)], paso=.045)
            linea([q(6.3, -.02), q(9.2, -.02)], tono(.86)); P = [q(*p) for p in ((7.45, -.12), (7.85, -.12), (7.85, .12), (7.45, .12))]; linea(P + P[:1]); remaches(P + P[:1])
            for s, v, g in ((6.62, .05, .055), (6.95, -.10, .035), (8.15, .06, .055), (8.72, -.04, .04)): a = q(s, v); g *= u; D.ellipse((a[0] - g, a[1] - g, a[0] + g, a[1] + g), outline=tono(.62), width=lw); D.ellipse((a[0] - g * .25, a[1] - g * .25, a[0] + g * .25, a[1] + g * .25), fill=tono(.62))
            for j in range(3): linea([q(7.98, .10 - .035 * j), q(8.30 - .05 * j, .10 - .035 * j)], (104, 108, 110), 1)
            for s in (9.70, 9.78): linea([q(s, .05), q(s + .03, -.05)], NE, 2)
            mancha([[q(6.0, -.10), q(9.4, -.10), q(9.4, -.4), q(6.0, -.4)]], (92, 90, 86), 90, .05); mancha([[q(7.2, .4), q(7.5, .4), q(7.6, -.1), q(7.3, -.1)], [q(8.2, .4), q(8.4, .4), q(8.5, .0), q(8.3, .0)]], (84, 80, 74), 70, .05)
        for xx, s0, s1, baja in ((1.95, 6.75, 8.85, .30), (3.22, 7.65, 9.10, .22), (3.92, 8.10, 9.35, .17)):                               # soportes: herrajes, juntas y pernos
            for lado in "ab":
                q0 = en("sop_%d_%d_%s" % (sx, xx * 10, lado)); h = ALA(xx); q = lambda s, v: q0(sx * xx, s, h - v); B = .10 + baja
                linea([q(s0 + .3, .12), q(s1 - .1, .12)]); remaches([q(s0 + .3, .09), q(s1 - .1, .09)]); linea([q(s0 + .55, 0), q(s0 + .55, B)]); linea([q(s1 - .55, 0), q(s1 - .55, B)])
                for s in (s0 + .40, s0 + .62, s1 - .72, s1 - .50): D.polygon([q(s, B - .02), q(s + .10, B - .02), q(s + .10, B - .075), q(s, B - .075)], fill=NE); a = q(s + .05, B - .11); g = .014 * u; D.ellipse((a[0] - g, a[1] - g, a[0] + g, a[1] + g), fill=(188, 190, 188))
        for n in ("riel_%d" % sx, "riel2_%d" % sx):
            for lado in "ab": q0 = en(n + "_" + lado); xx = 3.92 if n[4] == "_" else 3.22; h = ALA(xx) - .10 - {3.92: .17, 3.22: .22}[xx] + .0; linea([q0(sx * xx, 7.3, h - .03), q0(sx * xx, 10.2, h - .03)], tono(.66), 1); [linea([q0(sx * xx, s, h + .1), q0(sx * xx, s, h - .2)], JU) for s in (8.2, 8.9, 9.5)]
    for sx in (1, -1):
        for lado in "ab":
            q0 = en("lerx_%d_%s" % (sx, lado)); q = lambda x, s: q0(sx * x, s, 1.0); L = [(.70, 4.42), (.96, 4.72), (1.10, 5.02), (1.20, 5.34), (1.27, 5.72), (1.30, 6.2)]; remaches([q(*p) for p in L], tono(.62)); linea([q(.62, 5.3), q(1.24, 5.32)], JU, 1.2); linea([q(.62, 5.85), q(1.33, 5.85)], JU, 1.2); remaches([q(.64, 5.89), q(1.30, 5.89)]); linea([q(.80, 4.5), q(.80, 6.2)], RE)
            mancha([[q(.62, 4.4), q(.8, 4.5), q(.8, 6.2), q(.62, 6.2)]], (96, 94, 88), 90, .05); a = q(1.0, 5.6); g = .05 * u; D.ellipse((a[0] - g, a[1] - g, a[0] + g, a[1] + g), fill=(142, 145, 144), outline=RE)
            q0 = en("raiz_%d_%s" % (sx, lado)); q = lambda x, s: q0(sx * x, s, 1.1); remaches([q(.73, 8.2), q(.84, 8.4), q(.87, 9.1), q(.81, 9.6)], tono(.6)); remaches([q(.73, 8.2), q(.73, 9.58)], tono(.6)); linea([q(.7, 8.9), q(.9, 8.9)], JU)
    for sx in (1, -1):
        for z in "id":
            q0 = en("patin_%d_%s" % (sx, z)); h = ALA(2.62); q = lambda s, v: q0(sx * 2.62 + (.1 if z == "i" else -.1), s, h + v)
            for s in (8.35, 8.95, 9.55, 9.88): linea([q(s, .15), q(s, -.35)], JU, 1.1); remaches([q(s + .035, .13), q(s + .035, -.33)], paso=.045)
            linea([q(8.0, -.14), q(10.0, -.08)], JU, 1.2); remaches([q(8.4, -.11), q(10.0, -.05)]); mancha([[q(9.4, .1), q(10.05, .05), q(10.05, -.2), q(9.4, -.3)]], (90, 86, 80), 90, .05)
    # --- lomo y panza
    for q in tramos("dorso_s"):
        for e in (1, -1):                                                 # bocas de ventilacion a los dos lados de la escalera
            P = [q(e * (.125 + .25 * math.sin(w)), 4.50 - .30 * math.cos(w * .98), 1.4) for w in (math.pi / 2 * k / 8 for k in range(9))]; D.polygon(P + [q(e * .125, 4.50, 1.4)], fill=NE); linea(P, tono(.7), 1.5)
        D.polygon([q(-.08, 4.18, 1.4), q(.08, 4.18, 1.4), q(.08, 4.50, 1.4), q(-.08, 4.50, 1.4)], fill=tono(1.1)); [D.polygon([q(-.065, 4.215 + .055 * j, 1.4), q(.065, 4.215 + .055 * j, 1.4), q(.065, 4.245 + .055 * j, 1.4), q(-.065, 4.245 + .055 * j, 1.4)], fill=NE) for j in range(5)]
        for x in (-.40, .40): linea([q(x, 4.6, 1.4), q(x, 9.5, 1.4)], RE, 1.1); remaches([q(x * .93, 4.6, 1.4), q(x * .93, 9.5, 1.4)])
        P = [q(-.30, 6.35, 1.4), q(.30, 6.35, 1.4), q(.30, 7.02, 1.4), q(-.30, 7.02, 1.4)]; linea(P + P[:1], JU, 1.3); P = [q(-.28, 7.2, 1.4), q(.28, 7.2, 1.4), q(.28, 8.55, 1.4), q(-.28, 8.55, 1.4)]; linea(P + P[:1], JU, 1.1)
        D.polygon([q(-.6, 8.66, 1.4), q(.6, 8.66, 1.4), q(.6, 9.0, 1.4), q(-.6, 9.0, 1.4)], fill=tono(1.04, G2)); [linea([q(-.6, s, 1.4), q(.6, s, 1.4)], JU, 1.2) for s in (8.66, 9.0)]; [remaches([q(-.6, s, 1.4), q(.6, s, 1.4)], tono(.62), .06, .010) for s in (8.70, 8.96)]             # banda remachada tras el ala
        D.polygon([q(-.15, 8.72, 1.4), q(.15, 8.72, 1.4), q(.15, 8.95, 1.4), q(-.15, 8.95, 1.4)], fill=(172, 175, 174), outline=tono(.5)); a = q(.0, 9.12, 1.4); g = .05 * u; D.ellipse((a[0] - g, a[1] - g, a[0] + g, a[1] + g), outline=tono(.55), width=lw)
        for x, s in ((.30, 5.5), (-.28, 7.6), (.25, 7.75), (-.2, 6.15), (.12, 9.3)): a = q(x, s, 1.4); g = .075 * u; D.ellipse((a[0] - g, a[1] - g, a[0] + g, a[1] + g), fill=(150, 152, 149), outline=RE)                # parches claros
        mancha([[q(-.45, 5.9, 1.4), q(.45, 5.9, 1.4), q(.40, 8.5, 1.4), q(-.40, 8.5, 1.4)]], (156, 154, 144), 80, .15); mancha([[q(-.5, s, 1.4), q(.5, s, 1.4), q(.5, s + .12, 1.4), q(-.5, s + .12, 1.4)] for s in (5.0, 6.28, 8.6, 9.05)], (92, 90, 84), 75, .05)
        [remaches([q(-.6, s, 1.4), q(.6, s, 1.4)]) for s in (4.95, 6.25, 7.05, 7.95, 8.85)]
        for s in (4.35, 5.0, 6.3, 7.1, 8.0, 8.9): linea([q(-.6, s, 1.4), q(.6, s, 1.4)])
        linea([q(0, 5.0, 1.4), q(0, 7.1, 1.4)], RE)
        for x, s in ((.22, 5.45), (-.22, 5.45), (.22, 6.7), (-.22, 6.7), (.2, 8.4), (-.2, 8.4)): a = q(x, s, 1.4); g = .07 * u; D.ellipse((a[0] - g, a[1] - g, a[0] + g, a[1] + g), fill=tono(1.06, G2), outline=JU, width=lw)
        D.rectangle(sorted_box(q(.12, 5.12, 1.4), q(.34, 5.32, 1.4)), fill=NE)
    for q in tramos("morro_s"):
        linea([q(-.5, 1.02, .5), q(.5, 1.02, .5)]); linea([q(-.5, 1.62, .6), q(.5, 1.62, .6)])
    for q in tramos("morro_b"):
        [linea([q(-.6, s, -.3), q(.6, s, -.3)]) for s in (1.02, 1.62, 2.32, 3.10)]; linea([q(-.17, 2.4, -.3), q(-.17, 3.5, -.3), q(.17, 3.5, -.3), q(.17, 2.4, -.3), q(-.17, 2.4, -.3)], JU, 1.3); linea([q(0, 2.4, -.3), q(0, 3.5, -.3)])
    for q in tramos("centro_b"):
        D.polygon([q(-.44, 4.55, -.4), q(.44, 4.55, -.4), q(.44, 7.95, -.4), q(-.44, 7.95, -.4)], fill=(128, 130, 128)); P = [q(-.44, 4.55, -.4), q(.44, 4.55, -.4), q(.44, 7.95, -.4), q(-.44, 7.95, -.4)]; linea(P + P[:1], tono(.55), 1.4); remaches(P + P[:1])                # hueco del cañon, entre las quillas
        for s in (5.1, 5.75, 6.35): linea([q(-.44, s, -.4), q(.44, s, -.4)], JU, 1.1); remaches([q(-.42, s + .04, -.4), q(.42, s + .04, -.4)])
        for x, s in ((-.30, 4.8), (.30, 4.8), (-.30, 5.45), (.30, 5.45), (-.30, 6.1), (.30, 6.1)): a = q(x, s, -.4); g = .030 * u; D.ellipse((a[0] - g, a[1] - g, a[0] + g, a[1] + g), fill=tono(.55), outline=tono(1.1))
        for x in (-.72, .72): linea([q(x, 4.3, -.35), q(x * .8, 8.9, -.2)], RE); remaches([q(x * .96, 4.3, -.35), q(x * .76, 8.9, -.2)])
        for s in (8.35, 8.8, 9.6, 10.35, 11.0, 11.6): linea([q(-.8, s, -.2), q(.8, s, -.2)], tono(.84), 1); remaches([q(-.8, s + .04, -.2), q(.8, s + .04, -.2)], tono(.8))
        P = [q(-.34, 8.45, -.2), q(.34, 8.45, -.2), q(.30, 9.02, -.2), q(-.30, 9.02, -.2)]; linea(P + P[:1], JU, 1.2); remaches(P + P[:1])
        mancha([[q(x - .05, 8.0, -.2), q(x + .05, 8.0, -.2), q(x * .7 + .04, 11.2, 0), q(x * .7 - .04, 11.2, 0)] for x in (-.4, -.15, .2, .45)], (60, 52, 46), 120, .05)
        for s0 in (9.72, 10.06):
            D.rectangle(sorted_box(q(-.06, s0, -.1), q(-.32, s0 + .26, -.1)), fill=NE); [linea([q(-.06, s0 + .065 * j, -.1), q(-.32, s0 + .065 * j, -.1)], tono(.7)) for j in range(1, 4)]
        D.rectangle(sorted_box(q(.12, 9.80, -.1), q(.20, 10.25, -.1)), fill=(196, 178, 92)); D.rectangle(sorted_box(q(-.04, 9.12, -.2), q(.04, 9.30, -.2)), fill=(120, 34, 32))
        [linea([q(-1, s, -.4), q(1, s, -.4)]) for s in (4.22, 5.0, 6.3, 7.9, 9.35, 10.55)]; linea([q(-.28, 6.35, -.4), q(-.28, 7.85, -.4), q(.28, 7.85, -.4), q(.28, 6.35, -.4), q(-.28, 6.35, -.4)], JU, 1.4); linea([q(0, 6.35, -.4), q(0, 7.85, -.4)]); mancha([[q(-.6, 8.0, -.3), q(.6, 8.0, -.3), q(.4, 10.8, 0), q(-.4, 10.8, 0)]], (74, 64, 54), 120, .12)
    # --- alas y estabilizadores
    for sx in (1, -1):
        for lado in (1, -1):
            q0 = en("ala_%d_%d" % (sx, lado)); q = lambda x, s: q0(sx * x, s, ALA(x)); bs = lambda x, f: borde(x)[0] + (borde(x)[1] - borde(x)[0]) * f
            CL, AL = (206, 207, 200), (184, 188, 188); pol = lambda L, col, borde=None: (D.polygon([q(x, bs(x, f)) for x, f in L], fill=col), borde and linea([q(x, bs(x, f)) for x, f in L + L[:1]], borde, 1.1))
            rnd.seed(5 + lado); tiras = []                                # desgaste en el sentido del vuelo
            for k in range(34): x = rnd.uniform(.85, 4.3); f0 = rnd.uniform(.08, .5); f1 = f0 + rnd.uniform(.12, .45); w = rnd.uniform(.01, .05); tiras.append(([q(x - w, bs(x, f0)), q(x + w, bs(x, f0)), q(x + w * .6, bs(x, min(.98, f1))), q(x - w * .6, bs(x, min(.98, f1)))], k % 2))
            mancha([P for P, k in tiras if k], (94, 92, 88), 62, .035); mancha([P for P, k in tiras if not k], (172, 173, 167), 70, .035)
            # borde de ataque postizo, mas azulado, y largueros y costillas con su remachado
            L = [q(x / 10, bs(x / 10, 0) - .05) for x in range(7, 45)] + [q(x / 10, bs(x / 10, 0) + .15 - .012 * (x / 10)) for x in range(44, 6, -1)]; D.polygon(L, fill=(126, 133, 138)); linea(L[38:], tono(.55), 1.4); remaches([q(x / 10, bs(x / 10, 0) + .19 - .012 * (x / 10)) for x in range(7, 45)], tono(.66), .05)
            for f in (.22, .42, .60): linea([q(.8, bs(.8, f)), q(4.34, bs(4.34, f))], RE, 1.1); remaches([q(.8, bs(.8, f + .012)), q(4.34, bs(4.34, f + .012))]); remaches([q(.8, bs(.8, f - .012)), q(4.34, bs(4.34, f - .012))])
            for x in (1.05, 1.5, 1.95, 2.40, 2.86, 3.22, 3.58, 3.92, 4.22): linea([q(x, bs(x, .08)), q(x, bs(x, .63))], tono(.84), 1); remaches([q(x + .03, bs(x, .08)), q(x + .03, bs(x, .63))], tono(.80))
            # flap y aleron: hueco oscuro, tapajuntas claro y herrajes
            for x0, x1, f0, g in ((.80, 2.50, .655, .062), (2.74, 4.32, .665, .040)):
                pol([(x0, f0 - .020), (x1, f0 - .020), (x1, f0), (x0, f0)], NE); pol([(x0, f0), (x1, f0), (x1, f0 + (g * .30 if lado > 0 else .006)), (x0, f0 + (g * .34 if lado > 0 else .006))], CL if x0 < 1 else AL, tono(.55))
                linea([q(x0, bs(x0, f0)), q(x0, bs(x0, 1))], NE, 1.8); linea([q(x1, bs(x1, f0)), q(x1, bs(x1, 1))], NE, 1.8)
                linea([q(x0, bs(x0, .95)), q(x1, bs(x1, .95))], RE, 1); remaches([q(x0, bs(x0, .94)), q(x1, bs(x1, .94))])
                for k in range(1, 6): x = x0 + (x1 - x0) * k / 6; linea([q(x, bs(x, f0 + .03)), q(x, bs(x, .94))], tono(.86), .9)
                for k in range(4): x = x0 + (x1 - x0) * (k + .5) / 4; pol([(x - .035, f0 - .018), (x + .035, f0 - .018), (x + .035, f0 + .004), (x - .035, f0 + .004)], (96, 98, 98))
            if lado > 0:
                pol([(.80, .800), (2.50, .785), (2.50, .806), (.80, .828)], CL, tono(.55)); pol([(.80, .792), (2.50, .777), (2.50, .785), (.80, .800)], NE); [pol([(x - .05, .785), (x + .05, .785), (x + .05, .815), (x - .05, .815)], (84, 86, 86)) for x in (1.0, 2.3)]
                for j in range(13): x = 2.92 + .108 * j; f = .215; linea([q(x, bs(x, f)), q(x, bs(x, f + .030))], NE, 2.2)                  # generadores de torbellinos
                escarapela(q(3.40, bs(3.40, .42)), .215)
            else:
                for x in (1.95, 2.62, 3.22, 3.92): pol([(x - .10, .12), (x + .10, .12), (x + .10, .60), (x - .10, .60)], (142, 145, 145), RE); mancha([[q(x - .05, bs(x, .35)), q(x + .05, bs(x, .35)), q(x + .04, bs(x, .98)), q(x - .04, bs(x, .98))]], (84, 80, 74), 110, .04)
                for x, f in ((1.35, .28), (1.35, .50), (2.35, .34), (2.95, .46)): P = [q(x - .13, bs(x, f) - .16), q(x + .13, bs(x, f) - .16), q(x + .13, bs(x, f) + .16), q(x - .13, bs(x, f) + .16)]; linea(P + P[:1], JU, 1.1); remaches(P + P[:1])
            # panel desmontable de la punta, luz y banda de formacion; parches, registros y numeros de servicio
            linea([q(4.32, bs(4.32, 0)), q(4.32, bs(4.32, 1))], JU, 1.5); remaches([q(4.29, bs(4.29, 0)), q(4.29, bs(4.29, 1))], tono(.6), .05); remaches([q(4.36, 8.6), q(4.36, 9.75)], tono(.6), .05); D.polygon([q(4.45, 9.46), q(4.55, 9.50), q(4.55, 9.72), q(4.45, 9.68)], fill=(206, 188, 104), outline=tono(.5))
            P = [q(x, s) for x, s in ((3.60, bs(3.6, .50) - .13), (3.86, bs(3.86, .50) - .15), (3.90, bs(3.9, .50) + .12), (3.62, bs(3.62, .50) + .13))]
            if lado > 0: D.polygon(P, fill=(160, 162, 157)); linea(P + P[:1], tono(.66), 1); remaches(P + P[:1], tono(.55), .05, .010)
            for x, f, g in ((1.1, .25, .07), (1.65, .50, .06), (2.3, .30, .07), (2.9, .52, .06), (3.05, .33, .05), (1.25, .56, .05), (2.05, .54, .05), (4.05, .38, .05)): a = q(x, bs(x, f)); g *= u; D.ellipse((a[0] - g, a[1] - g, a[0] + g, a[1] + g), fill=(152, 154, 150) if lado > 0 else (146, 149, 149), outline=RE, width=lw)
            for x, f in ((1.3, .36), (2.6, .30), (1.85, .16), (3.75, .30)): [linea([q(x, bs(x, f) + .035 * j), q(x + .14 - .03 * j, bs(x, f) + .035 * j)], tono(.78), .9) for j in range(3)]
            mancha([[q(.75, bs(.75, 0)), q(.95, bs(.95, 0)), q(.95, bs(.95, 1)), q(.75, bs(.75, 1))]], (90, 88, 84), 85, .06); mancha([[q(2.52, bs(2.5, .5)), q(2.72, bs(2.7, .5)), q(2.72, bs(2.7, 1)), q(2.52, bs(2.5, 1))]], (88, 86, 80), 80, .05)
            q0 = en("estab_%d_%d" % (sx, lado)); q = lambda x, s: q0(sx * x, s, 1.16 - .268 * x); linea([q(.3, 12.20), q(2.02, 13.63)], JU); remaches([q(.3, 12.25), q(2.0, 13.66)]); linea([q(.3, 13.1), q(2.05, 13.98)], JU); linea([q(.95, 12.75), q(.95, 13.8)], RE); linea([q(1.5, 13.2), q(1.5, 13.98)], RE); linea([q(.40, 12.28), q(.40, 13.6)], JU, 1.2); remaches([q(.45, 12.35), q(.45, 13.6)]); remaches([q(.4, 13.60), q(2.0, 14.12)])
            a = q(.70, 13.0); g = .03 * u; D.ellipse((a[0] - g, a[1] - g, a[0] + g, a[1] + g), fill=tono(.6)); D.polygon([q(1.75, 13.38), q(2.02, 13.62), q(2.02, 13.70), q(1.75, 13.46)], fill=(168, 164, 140)); mancha([[q(.5, 12.8), q(1.2, 13.2), q(1.3, 13.7), q(.5, 13.4)]], (164, 162, 154), 70, .12); mancha([[q(.2, 12.0), q(.42, 12.1), q(.42, 13.7), q(.2, 13.7)]], (84, 78, 70), 90, .05)
    # --- toma de aire: alabes del compresor; y toberas: persianas y quemado
    en("motor"); c = ch["motor"]; o = to_px(c, Q(0, 4.4, .30))
    for k in range(60): w = math.pi * k / 30; D.line([o, (o[0] + 1.1 * u * math.cos(w), o[1] + 1.1 * u * math.sin(w))], fill=(66, 69, 72), width=lw)
    cierra()
    for c in charts:
        for f in c["faces"]:
            if f["kind"] == "boca" and len(f["pts"]) > 8:
                P = [to_px(c, p) for p in f["pts"]]; y0, y1 = min(p[1] for p in P), max(p[1] for p in P); x0, x1 = min(p[0] for p in P), max(p[0] for p in P)
                for j in range(1, 5): y = y0 + (y1 - y0) * j / 5; D.line([(x0, y), (x1, y)], fill=(92, 86, 80), width=int(lw * 1.6))
                D.line(P + P[:1], fill=(96, 92, 88), width=int(lw * 2))
    # --- cabina: reflejo del cielo, interior oscuro, marco del parabrisas y cordon detonante
    for z in "isd":
        
        if z != "s":
            q = en("cabina_" + z)
            X = [to_px(ch["cabina_" + z], p) for f in ch["cabina_" + z]["faces"] for p in f["pts"]]; x0, x1, y0, y1 = min(p[0] for p in X), max(p[0] for p in X), min(p[1] for p in X), max(p[1] for p in X)
            for j in range(int(y1 - y0) + 1): v = 1 - j / (y1 - y0); D.line([(x0, y0 + j), (x1, y0 + j)], fill=tuple(int(p + (r - p) * v ** 1.6) for p, r in zip((34, 39, 44), (112, 134, 154))))
            CL, OS, GR = (150, 168, 182), (17, 19, 21), (58, 62, 64)
            D.polygon([q(0, 1.85, .70), q(0, 4.0, .96), q(0, 4.0, 1.10), q(0, 3.3, .98), q(0, 2.7, .94), q(0, 1.95, .80)], fill=OS)                                       # borda y consolas
            D.polygon([q(0, 2.02, .78), q(0, 2.40, .98), q(0, 2.72, 1.01), q(0, 2.72, .80)], fill=(26, 28, 30)); D.line([q(0, 2.02, .79), q(0, 2.40, .985), q(0, 2.72, 1.015)], fill=GR, width=lw)    # visera del tablero
            D.polygon([q(0, 2.38, .98), q(0, 2.56, 1.00), q(0, 2.60, 1.20), q(0, 2.46, 1.17)], outline=(120, 148, 140), fill=(62, 84, 88)); D.line([q(0, 2.36, .98), q(0, 2.46, 1.18)], fill=OS, width=int(lw * 2)); D.line([q(0, 2.57, 1.0), q(0, 2.61, 1.21)], fill=OS, width=int(lw * 2))       # visor HUD
            D.polygon([q(0, 3.16, .84), q(0, 3.52, .90), q(0, 3.66, 1.30), q(0, 3.44, 1.32)], fill=(44, 48, 44)); D.polygon([q(0, 3.40, 1.26), q(0, 3.66, 1.25), q(0, 3.74, 1.43), q(0, 3.50, 1.45)], fill=(30, 32, 34), outline=GR)               # asiento y reposacabezas
            D.line([q(0, 3.22, .90), q(0, 3.50, 1.28)], fill=(118, 108, 78), width=int(lw * 1.6)); D.polygon([q(0, 3.52, 1.34), q(0, 3.60, 1.335), q(0, 3.63, 1.39), q(0, 3.55, 1.395)], fill=(140, 40, 36))          # atalajes y asa de expulsion
            for s, h, col in ((2.95, .92, (150, 34, 30)), (3.05, .95, (170, 172, 168)), (2.80, .91, (190, 160, 60)), (3.72, 1.06, (150, 34, 30))): a = q(0, s, h); g = .016 * u; D.ellipse((a[0] - g, a[1] - g, a[0] + g, a[1] + g), fill=col)
            D.line([q(0, 3.74, 1.00), q(0, 3.86, 1.40)], fill=GR, width=int(lw * 2.4))                  # larguero y cordon detonante
            mancha([[q(0, 2.02, .83), q(0, 2.72, 1.13), q(0, 2.74, 1.06), q(0, 2.14, .80)]], (214, 224, 232), 175, .018); mancha([[q(0, 3.02, 1.08), q(0, 3.16, 1.40), q(0, 3.26, 1.41), q(0, 3.10, 1.06)]], (196, 210, 222), 105, .022); mancha([[q(0, 2.3, 1.02), q(0, 2.8, 1.34), q(0, 2.8, 1.5), q(0, 2.2, 1.1)]], (168, 190, 208), 80, .05)      # brillos
        else:
          for q in tramos("cabina_s"):
            for j in range(40): t = j / 39; a, b = q(-.5, 1.7 + 2.4 * t, 1.3), q(.5, 1.7 + 2.4 * t + .08, 1.3); e = .5 + .5 * math.sin(t * 5 - .6); D.rectangle(sorted_box(a, b), fill=tuple(int(p + (r - p) * e) for p, r in zip((62, 74, 86), (120, 142, 162))))
            D.polygon([q(-.20, 1.9, 1), q(.20, 1.9, 1), q(.24, 2.45, 1), q(-.24, 2.45, 1)], fill=(44, 52, 60)); D.polygon([q(-.10, 2.40, 1), q(.10, 2.40, 1), q(.10, 2.62, 1), q(-.10, 2.62, 1)], fill=(60, 78, 86), outline=(24, 26, 28))            # tablero y HUD, vistos desde arriba
            D.polygon([q(-.15, 3.42, 1), q(.15, 3.42, 1), q(.17, 3.74, 1), q(-.17, 3.74, 1)], fill=(38, 42, 44), outline=(70, 76, 78)); D.polygon([q(-.17, 3.0, 1), q(.17, 3.0, 1), q(.17, 3.40, 1), q(-.17, 3.40, 1)], fill=(50, 58, 60)); D.line([q(-.08, 3.05, 1), q(-.05, 3.40, 1)], fill=(120, 110, 80), width=int(lw * 1.4)); D.line([q(.08, 3.05, 1), q(.05, 3.40, 1)], fill=(120, 110, 80), width=int(lw * 1.4))
            for e in (1, -1): D.line([q(e * (.235 + (0, .022, .030, -.004, -.026, .010)[j % 6]), 2.95 + .05 * j, 1.5) for j in range(20)], fill=(200, 207, 210), width=int(lw * .9))
            D.line([q(-.20, 2.93, 1.5), q(.20, 2.93, 1.5)], fill=(206, 212, 214), width=lw); mancha([[q(.05, 2.1, 1), q(.16, 2.1, 1), q(.20, 2.75, 1), q(.08, 2.75, 1)], [q(.22, 2.95, 1), q(.30, 2.95, 1), q(.30, 3.8, 1), q(.24, 3.8, 1)]], (206, 218, 228), 120, .03)
    cierra()
    for z in ("morro_i", "morro_d", "morro_s:0", "morro_b:0"):                # radomo algo mas oscuro que el resto
        q = en(z); a = [q(x, s, h) for s in (-.2, 1.0) for x in (-1, 1) for h in (-1, 1)]; b = [int(min(p[0] for p in a)), int(min(p[1] for p in a)), int(max(p[0] for p in a)), int(max(p[1] for p in a))]
        lona.paste(Image.new("RGB", (b[2] - b[0], b[3] - b[1]), (70, 74, 78)), (b[0], b[1]), Image.new("L", (b[2] - b[0], b[3] - b[1]), 70))
    for z in "id":                                                          # dentro de la toma de aire, el costado del morro queda en sombra
        c = "morro_" + z; q = en(c); X = [to_px(ch[c], p) for f in ch[c]["faces"] for p in f["pts"]]; y0, y1 = min(p[1] for p in X), max(p[1] for p in X); a, b = q(0, 3.66, .3)[0], q(0, 3.86, .3)[0]; e = 1 if b > a else -1
        for j in range(int(abs(b - a)) + 1): f = j / abs(b - a); D.line([(a + e * j, y0), (a + e * j, y1)], fill=tuple(int(p + (w - p) * f) for p, w in zip((78, 81, 83), (34, 36, 38))), width=2)
        D.rectangle(sorted_box((b, y0), (b + e * u, y1)), fill=(34, 36, 38))
    cierra()

def sorted_box(a, b): return (min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1]))
