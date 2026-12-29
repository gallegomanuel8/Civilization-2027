"""EF-18M Hornet (C.15) del Ejercito del Aire, para tools/shipgen.py.

Sustituye la malla de la plantilla FA-18 del Megamod y conserva su esqueleto: morro, centro y cola van a sus huesos, cada ala al suyo,
los timones de direccion a bone_WING_R02/R03 y los estabilizadores a bone_WING_L01/R01, para que sirvan las animaciones.

Todo se da en metros: x (+ = izquierda del avion), s = distancia desde la punta del morro y h = altura sobre la punta del morro.
Medidas reales: 17,07 m de largo, 11,43 m de envergadura (12,31 con los misiles de punta) y 6,58 m de estabilizador.
Rehecho en diciembre de 2026 midiendo trece fotos a la vez: ala 0,85 m mas atras, LEX estrecho y de punta redonda, bocas de las tomas a 8,7 m del morro con su
placa separadora, motores mas juntos, estabilizadores con 47 grados de flecha, cabina, soportes, depositos y marcas en su sitio. Marcas del Ala 12: 12-18 / C.15-60,
colocadas como en el 12-19 (C.15-61) y el 12-14. Aproximado: secciones de la panza, interior de las tomas y detalle pequeño de paneles.
"""
import math, random
from PIL import Image, ImageDraw, ImageFont
import shipgen as sg

M, MORRO, Z0 = 18.93, -163.3, 29.5           # unidades por metro, posicion de la punta del morro y altura
FRONT, BODY, TAIL, WL, WR = "bone_FRONT", "bone_BODY", "bone_TAIL", "bone_WING_L", "bone_WING_R"
TIM = {1: "bone_WING_R03", -1: "bone_WING_R02"}      # timones de direccion (izquierdo y derecho)
EST = {1: "bone_WING_L01", -1: "bone_WING_R01"}      # estabilizadores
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
    S.faces[-1]["bone_name"] = bone or (FRONT if s < 5.9 else BODY if s < 10.1 else TAIL)

# ----------------------------------------------------------------------------- piezas basicas (las del AV-8B)
def anillo(e, N):
    """Seccion (s, cx, semiancho, techo, fondo, altura del ancho maximo, exponente): N puntos, desde el costado izquierdo hacia arriba."""
    s, cx, a, t, b, zc, n = e[:7]; lim = e[7] if len(e) > 7 and e[7] >= 0 else None; nt = e[8] if len(e) > 8 else n; out = []
    for k in range(N):
        w = 2 * math.pi * k / N; c, d = math.cos(w), math.sin(w); m = nt if d >= 0 else n; f = lambda v: math.copysign(abs(v) ** (2 / m), v); x = cx + a * f(c)
        if lim is not None: x = math.copysign(max(abs(x), lim), cx)          # costado interior plano (toma en D)
        out.append((x, s, zc + ((t - zc) if d >= 0 else (zc - b)) * f(d)))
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

TRAMO = 2.6                                   # largo de cada tramo de textura de lomo y panza, en metros
def cuerpo(S, E, N, kind, nom, bone=None, tapa0=None, tapa1=None, kinds=None, media=False, defo=None):
    """Piel entre secciones, repartida en cuatro dibujos (izquierda, arriba, derecha y abajo) para que la textura no se estire."""
    R = [[defo(p) for p in anillo(e, N)] if defo else anillo(e, N) for e in E]; q = N // 4; h = N // 8
    zona = lambda k: ("i", "s", "d", "b")[((k + h) % N) // q]
    if media: zona = lambda k: "i" if math.cos(2 * math.pi * (k + .5) / N) > 0 else "d"
    for i in range(len(E) - 1):
        c = (E[i][1], (E[i][0] + E[i + 1][0]) / 2, (E[i][3] + E[i][4]) / 2)
        for k in range(N):
            j = (k + 1) % N; z = zona(k); kk = (kinds or {}).get(z, kind); A, B, C, D = R[i][k], R[i][j], R[i + 1][j], R[i + 1][k]
            cara(S, [A, B, C, D], kk, c, "%s_%s" % (nom, z) + (":%d" % (c[1] // TRAMO) if z in "sb" else ""), bone)
    for r, e, t, g in ((R[0], E[0], tapa0, 1), (R[-1], E[-1], tapa1, -1)):
        if t: cara(S, r, t, (e[1], e[0] + g, (e[3] + e[4]) / 2), None, bone)

def ancho(E, s, h):
    """Semiancho del cuerpo en (s, h), contado desde su eje: situa las marcas sobre la chapa y no en el eje."""
    i = max(0, min(len(E) - 2, sum(e[0] <= s for e in E) - 1)); u = max(0, min(1, (s - E[i][0]) / (E[i + 1][0] - E[i][0]))); _, _, a, t, b, zc, n = [p + (q - p) * u for p, q in zip(E[i][:7], E[i + 1][:7])]
    if h > zc and len(E[i]) > 8: n = E[i][8] + (E[i + 1][8] - E[i][8]) * u                # exponente propio de la mitad de arriba
    v = min(1, abs(h - zc) / max(1e-3, (t - zc) if h > zc else (zc - b))); return a * max(0, 1 - v ** n) ** (1 / n)

PERFIL = ((0, 0), (.015, .20), (.06, .36), (.16, .48), (.34, .50), (.56, .40), (.78, .20), (1, .012))
def plano(S, E, kind, nom, nz, bone=None, tapa=True, kinds=None, perfil=PERFIL):
    """Ala, deriva o estabilizador: estaciones (borde de ataque, borde de salida, grueso); nz es la direccion del grueso."""
    for lado in (1, -1):
        L = [[tuple(a[i] + (b[i] - a[i]) * f + lado * nz[i] * g * t for i in range(3)) for f, g in perfil] for a, b, t in E]
        for A, B, (a0, b0, _), (a1, b1, _) in zip(L, L[1:], E, E[1:]):
            c = tuple((a0[i] + b0[i] + a1[i] + b1[i]) / 4 for i in range(3))
            for k in range(len(perfil) - 1): cara(S, [A[k], A[k + 1], B[k + 1], B[k]], (kinds or {}).get(lado, kind), tuple(c[i] - lado * nz[i] for i in range(3)), "%s_%d" % (nom, lado), bone)
    if tapa:
        for a, b, t in (E[-1], E[0]) if tapa == 2 else (E[-1],):
            U = [tuple(a[i] + (b[i] - a[i]) * f + nz[i] * g * t for i in range(3)) for f, g in perfil]; D = [tuple(a[i] + (b[i] - a[i]) * f - nz[i] * g * t for i in range(3)) for f, g in perfil][::-1]
            o = E[1][0] if (a, b, t) == E[0] else E[-2][0]; cara(S, U + D, kind, (o[0], (a[1] + b[1]) / 2, o[2]), None, bone)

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

# ----------------------------------------------------------------------------- formas (metros)
# Medidas de trece fotos (12-14, 12-19, 12-21, 46-16, 15-10...) con las camaras ajustadas a la vez: unos 3 cm de error. Contraste con la NASA:
# morro en la estacion 59,82 in, c.d.g. al 21,9 % de la cuerda media en la 454,33 y plano de escape a 54,4 ft del morro.
def aplana(x, a, b): return max(0.0, min(1.0, (x - a) / (b - a)))
# borde de la cabina (s, semiancho, altura) y techo del cristal (s, altura): el cristal acaba en punta por detras, a 6,65 m
CAB_BORDE = [(3.26, .02, 1.045), (3.47, .235, 1.05), (3.75, .33, 1.045), (4.05, .365, 1.055), (4.46, .39, 1.09), (4.96, .40, 1.125), (5.43, .39, 1.20), (5.90, .355, 1.30), (6.30, .27, 1.39), (6.52, .15, 1.445), (6.65, .02, 1.475)]
CAB_TECHO = [(3.26, 1.055), (3.47, 1.165), (3.75, 1.30), (4.05, 1.435), (4.46, 1.60), (4.96, 1.675), (5.43, 1.665), (5.90, 1.61), (6.30, 1.55), (6.52, 1.505), (6.65, 1.482)]
def lomo_en(a, zc, n, w, z):
    """Techo de una seccion de semiancho a para que a la altura z mida w de semiancho."""
    return zc + (z - zc) / (1 - min(.995, w / a) ** n) ** (1 / n)
NARIZ = [(0, 0, .02, .02, -.022, 0, 2, -1, 2), (.04, 0, .06, .052, -.06, 0, 2, -1, 2), (.10, 0, .099, .095, -.10, 0, 2, -1, 2), (.20, 0, .148, .16, -.143, .005, 2, -1, 2), (.40, 0, .215, .255, -.185, .02, 2, -1, 2), (.70, 0, .292, .365, -.222, .05, 2.05, -1, 2.05),
         (1.0, 0, .356, .455, -.24, .075, 2.1, -1, 2.1), (1.4, 0, .42, .57, -.252, .11, 2.15, -1, 2.1), (1.8, 0, .455, .675, -.258, .14, 2.2, -1, 2.1), (2.2, 0, .468, .775, -.26, .17, 2.2, -1, 2.1), (2.6, 0, .476, .86, -.26, .20, 2.25, -1, 2.1), (3.0, 0, .48, .95, -.258, .24, 2.25, -1, 2.15)]
CUELLO = [(3.26, .482, .27), (3.75, .497, .30), (4.05, .51, .32), (4.46, .53, .34), (4.96, .545, .35), (5.43, .557, .36), (5.90, .567, .37), (6.30, .575, .38)]     # (s, semiancho, altura del ancho maximo)
def interp(T, s, k):
    for a, b in zip(T, T[1:]):
        if s <= b[0]: return a[k] + (b[k] - a[k]) * aplana(s, a[0], b[0])
    return T[-1][k]
FUS_E = NARIZ + [(s, 0, a, max(1.05, lomo_en(a, zc, 2.3, interp(CAB_BORDE, s, 1), interp(CAB_BORDE, s, 2))), -.255 + .012 * aplana(s, 3.3, 6.3), zc, 2.25, -1, 2.3) for s, a, zc in CUELLO] + [
         (6.65, 0, .585, 1.482, -.243, .39, 2.25, -1, 2.3), (7.0, 0, .595, 1.472, -.24, .40, 2.25, -1, 2.35), (7.6, 0, .625, 1.452, -.238, .41, 2.3, -1, 2.45), (8.2, 0, .65, 1.435, -.236, .42, 2.3, -1, 2.55), (9.2, 0, .655, 1.405, -.30, .43, 3.2, -1, 2.6),
         (10.0, 0, .635, 1.365, -.35, .44, 3.8, -1, 2.6), (10.6, 0, .615, 1.332, -.35, .45, 3.8, -1, 2.55), (10.9, 0, .60, 1.315, .1, .45, 2.6, -1, 2.5), (11.5, 0, .52, 1.262, .3, .46, 2.3, -1, 2.4), (12.2, 0, .37, 1.17, .4, .52, 2.2, -1, 2.3), (12.8, 0, .27, 1.06, .45, .60, 2.2, -1, 2.2), (13.6, 0, .20, .965, .45, .62, 2.1, -1, 2.1), (14.8, 0, .16, .89, .45, .62, 2.1, -1, 2.1), (15.55, 0, .12, .80, .45, .60, 2.0, -1, 2.0)]
FUS_S = suave(FUS_E, .30)
CORTE = 7.0                                   # el fuselaje delantero se pinta como "morro" y desde aqui como "dorso"; es la misma piel
MORRO_S = [e for e in FUS_S if e[0] <= CORTE + 1e-6]; MORRO_E = MORRO_S
_d = [e for e in FUS_S if e[0] >= CORTE - 1e-6]; DORSO_S = _d[:1] + [e for k, e in enumerate(_d[1:-1]) if k % 2 or any(abs(e[0] - q[0]) < 1e-6 for q in FUS_E)] + _d[-1:]; DORSO_E = DORSO_S
CABINA = [(s, ancho(FUS_S, s, z) + .004 if 3.3 < s < 6.6 else w, interp(CAB_TECHO, s, 1), z) for s, w, z in CAB_BORDE]
# centro: nace dentro de las tomas, detras del conducto, y hace de cubierta entre las gondolas y las raices del ala
CENTRO_E = [(10.25, 0, 1.13, .76, -.38, .07, 3.2, -1, 3.4), (10.8, 0, 1.16, .83, -.395, .08, 3.3, -1, 4.4), (12.2, 0, 1.125, .82, -.37, .12, 3.2, -1, 4.2), (13.4, 0, 1.085, .81, -.27, .18, 3.0, -1, 3.8),
            (14.5, 0, 1.045, .79, -.13, .27, 2.7, -1, 3.2), (15.2, 0, 1.0, .75, .02, .35, 2.5, -1, 2.8), (15.55, 0, .955, .70, .10, .40, 2.3, -1, 2.5)]
# gondolas de los motores: dos tubos con un canal en medio; convergen hacia las toberas
GONDOLA = lambda sx: [(10.3, sx * .58, .51, .62, -.385, .04, 2.5), (10.9, sx * .575, .53, .80, -.41, .08, 2.6), (11.9, sx * .56, .515, .895, -.41, .14, 2.9), (13.1, sx * .545, .495, .935, -.36, .20, 2.8), (14.3, sx * .53, .475, .95, -.25, .31, 2.5),
                      (15.1, sx * .52, .465, .93, -.12, .38, 2.2), (15.62, sx * .505, .452, .872, -.03, .42, 2.05)]
# tomas de aire: boca ovalada en D a 8,7 m del morro, con el labio de abajo unos 25 cm mas atras
TOMA = lambda sx: [(8.66, sx * 1.005, .285, .415, -.41, .03, 2.3, .735, 2.3), (9.0, sx * .985, .30, .44, -.415, .03, 2.4, .70, 2.6), (9.5, sx * .945, .31, .50, -.415, .03, 2.6, .64, 3.0), (10.1, sx * .915, .295, .56, -.41, .03, 2.8, .60, 3.2), (10.7, sx * .89, .285, .60, -.40, .04, 3.0, .56, 3.2)]
def sesgo(p): x, s, h = p; return (x, s + .27 * aplana(.10 - h, 0, .48) * aplana(9.7 - s, 0, 1.0), h)
# placa separadora: lamina curva que sigue el costado del fuselaje, unos 12 cm por fuera: (x, h, s del borde de ataque)
PLACA = [(.752, .575, 7.98), (.768, .34, 7.86), (.757, .11, 7.81), (.69, -.07, 7.86), (.51, -.222, 7.98)]
ALA = lambda x: .475                                 # plano medio del ala
TORSION = lambda x, f: .15 * (f - .5) * max(0, x) / 5.7      # en la punta el borde de ataque cae unos 7 cm y el de salida sube otro tanto
def borde(x): return 8.10 + .499 * x, 12.855 - .0575 * x      # bordes de ataque (26,5 grados) y de salida a la distancia x del eje
PUNTA = 5.715                                                   # media envergadura sin misiles
CANT = math.radians(20)                                         # derivas inclinadas 20 grados hacia fuera
def deriva(sx, s, e, d=0.0):
    """Punto de la deriva: a 'e' metros de la raiz, medidos en su plano, y 'd' metros hacia fuera de su plano."""
    return (sx * (1.0 + e * math.sin(CANT) + d * math.cos(CANT)), s, .84 + e * math.cos(CANT) - d * math.sin(CANT))
FIN = (11.79, 14.63, 13.87, 14.97, 2.42)                       # raiz (ataque, salida), punta (ataque, salida) y envergadura de la deriva
def fin_borde(e): f = e / FIN[4]; return FIN[0] + (FIN[2] - FIN[0]) * f, FIN[1] + (FIN[3] - FIN[1]) * f
BISAGRA, TIMON = .80, .665                                      # el timon ocupa el 20 % trasero de la cuerda y los dos tercios de abajo
def estab(x):
    """Estabilizador: 47 grados de flecha en el borde de ataque, borde de salida tambien en flecha (24 grados) y esquina de atras redonda."""
    r = max(0.0, (x - 2.96) / .34) ** 2.0
    return 13.72 + 1.0877 * (x - 1.07), 16.115 + .445 * (x - 1.07) - .44 * r, .30 + .037 * (x - 1.07)
TANQUE, MISIL_P = 2.24, 3.40                                    # soportes interior (deposito) y exterior
def tanque_h(s): return -.70 + (s - 7.48) * .0651               # eje del deposito: cuelga unos 4 grados morro abajo

def gw(f, perfil=PERFIL):
    """Grueso relativo del perfil en la fraccion de cuerda f."""
    for (f0, g0), (f1, g1) in zip(perfil, perfil[1:]):
        if f <= f1: return g0 + (g1 - g0) * (f - f0) / max(1e-9, f1 - f0)
    return perfil[-1][1]
GRUESO = lambda x: .052 * (borde(x)[1] - borde(x)[0]) * (1 - .06 * x)        # grueso del ala: 5 % en la raiz, algo menos en la punta
def punto_ala(sx, x, f, lado, g=None):
    a, z = borde(x); return (sx * x, a + (z - a) * f, ALA(x) + TORSION(x, f) + lado * (gw(f) if g is None else g) * GRUESO(x))
FR = (0, .015, .06, .16, .26, .36, .46, .56, .66, .73, .785)
def tira(S, sx, xs, fr, b, nom, cierre=None, tapas=(False, False), perfil=None, kinds=("ala", "ala_inf")):
    """Trozo de ala entre las estaciones xs y las fracciones de cuerda fr: piel de arriba y de abajo, cierre en el borde trasero
    (hueco de la bisagra) y tapas en los extremos."""
    g = (lambda f: gw(f, perfil)) if perfil else gw
    for lado, kind in ((1, kinds[0]), (-1, kinds[1])):
        L = [[punto_ala(sx, x, f, lado, g(f)) for f in fr] for x in xs]
        for i in range(len(xs) - 1):
            xm = (xs[i] + xs[i + 1]) / 2; sm = sum(borde(xm)) / 2
            for k in range(len(fr) - 1): cara(S, [L[i][k], L[i][k + 1], L[i + 1][k + 1], L[i + 1][k]], kind, (sx * xm, sm, ALA(xm) - lado), "%s_%d" % (nom, lado), b)
    if cierre:
        f = fr[-1]; U = [punto_ala(sx, x, f, 1, g(f)) for x in xs]; D = [punto_ala(sx, x, f, -1, g(f)) for x in xs]
        for i in range(len(xs) - 1): xm = (xs[i] + xs[i + 1]) / 2; cara(S, [U[i], U[i + 1], D[i + 1], D[i]], cierre, (sx * xm, borde(xm)[0], ALA(xm)), None, b)
    for x, hay, e in ((xs[0], tapas[0], 1), (xs[-1], tapas[1], -1)):
        if hay: P = [punto_ala(sx, x, f, 1, g(f)) for f in fr] + [punto_ala(sx, x, f, -1, g(f)) for f in fr][::-1]; cara(S, P, kinds[1], (sx * (x + e), sum(borde(x)) / 2, ALA(x)), None, b)

# LEX: (s, borde exterior, altura del borde); hasta 3,5 m el borde esta en la propia chapa
LEX_E = [(3.42, 0, .715), (3.55, .505, .715), (3.70, .585, .712), (3.85, .665, .707), (4.05, .738, .700), (4.35, .81, .688), (4.75, .862, .668), (5.20, .912, .642), (5.70, .985, .608), (6.30, 1.11, .562), (6.90, 1.235, .524), (7.50, 1.328, .500), (8.05, 1.368, .472), (8.50, 1.386, .448), (8.80, 1.41, .440),
         (9.25, 1.45, .49), (10.1, 1.36, .52), (11.0, 1.21, .54), (11.8, 1.08, .55)]
def lex_raiz(s, he=.62):
    """Costado del fuselaje donde nace el LEX y alto de su raiz: hacia atras la raiz sube hasta la cubierta de las gondolas."""
    h = max(he + .012 + .40 * aplana(s, 3.7, 8.6) ** 1.25, .0) - .03 * aplana(s, 9.2, 10.2) - .32 * aplana(s, 10.3, 11.7)
    return ancho(FUS_S, s, h) - .02, h
def lex(S, sx):
    """LEX: cuchilla de borde vivo que sube hacia el fuselaje como un hombro y se funde con la cubierta de las gondolas y el lomo del ala."""
    F = (0, .2, .42, .64, .82, .94, 1); n = len(LEX_E) - 4
    E0 = [(s, ancho(FUS_S, s, he) + .004 if x == 0 else x, he) for s, x, he in LEX_E]; E = suave(E0[:n], .34) + E0[n:]
    def sec(s, xo, he, lado):
        xi, rt = lex_raiz(s, he); p = .85 - .42 * aplana(s, 4.5, 8.0); rb = he - .05 * aplana(s, 3.5, 5.0) - .004
        return [(sx * (xi + (xo - xi) * f), s, (he + (rt - he) * (1 - f) ** p) if lado > 0 else (he - (he - rb) * (1 - f) ** .9 - .004)) for f in F]
    for lado, kind in ((1, "lex"), (-1, "panza")):
        L = [sec(*e, lado) for e in E if lado > 0 or e[0] < 9.0]
        for A, B in zip(L, L[1:]):
            sm = (A[0][1] + B[0][1]) / 2
            for k in range(len(F) - 1): cara(S, [A[k], A[k + 1], B[k + 1], B[k]], kind, (0, sm, .62 - lado * .9), "lex_%d_%s" % (sx, "s" if lado > 0 else "b"))

def inclina(S, n0, s0, k):
    """Inclina las piezas creadas desde la cara n0: suben k metros por metro a partir de s0 (railes y misiles de la punta)."""
    y0 = MORRO + s0 * M
    for f in S.faces[n0:]: f["pts"] = [(x, y, z + (y - y0) * k) for x, y, z in f["pts"]]

def amraam(S, x, s0, h, b, giro=.785):
    """AIM-120 AMRAAM: 3,65 m y 178 mm; radomo claro, franjas amarilla (carga) y marron (motor), aletas medias y de cola en X."""
    r, L = .089, 3.65
    for a, c, r0, r1, k in ((0, .05, .004, .03, "amraam_p"), (.05, .18, .03, .062, "amraam_p"), (.18, .38, .062, .084, "amraam_p"), (.38, .55, .084, r, "amraam_p")):
        tubo(S, (x, s0 + a, h), (x, s0 + c, h), r0, k, 10, b, r1, False)
    V = [.55, .58, .92, .97, 1.65, 1.70, L - .05]; K = ["junta", "amraam", "banda0", "amraam", "banda1", "amraam"]
    for kk, a, c in zip(K, V, V[1:]): tubo(S, (x, s0 + a, h), (x, s0 + c, h), r, kk, 10, b, None, False)
    tubo(S, (x, s0 + L - .05, h), (x, s0 + L, h), r, "oscuro", 10, b, r * .7); tubo(S, (x, s0 + L - .01, h), (x, s0 + L, h), r * .55, "boca", 8, b, r * .5)
    aletas(S, x, h, s0 + 1.30, s0 + 1.62, r, r + .155, "aleta_m", b, giro, .22); aletas(S, x, h, s0 + L - .42, s0 + L - .03, r, r + .21, "aleta_m", b, giro, .26)
    chapa(S, [(x, s0 + 1.95, h + r - .01), (x, s0 + 1.95, h + r + .018), (x, s0 + 2.9, h + r + .018), (x, s0 + 2.9, h + r - .01)], .03, (1, 0, 0), "amraam", b)          # conducto de cables

def sidewinder(S, x, s0, h, b):
    """AIM-9 en el costado de fuera del rail de punta."""
    lar, r = 2.87, .064
    tubo(S, (x, s0, h), (x, s0 + .12, h), r * .62, "misil", 12, b, r, False); tubo(S, (x, s0 - .035, h), (x, s0, h), r * .25, "cupula", 10, b, r * .62, False)
    tubo(S, (x, s0 - .045, h), (x, s0 - .035, h), .002, "cupula", 6, b, r * .25, False)
    V = [.12, .55, .62, .90, .95, lar]; K = ["misil", "banda0", "misil", "banda1", "misil"]
    for kk, p, zz in zip(K, V, V[1:]): tubo(S, (x, s0 + p, h), (x, s0 + zz, h), r, kk, 12, b, None, False)
    tubo(S, (x, s0 + lar, h), (x, s0 + lar + .03, h), r * .9, "oscuro", 10, b, r * .6)
    aletas(S, x, h, s0 + .25, s0 + .42, r, r + .17, "aleta_m", b, .785, .12); aletas(S, x, h, s0 + lar - .55, s0 + lar - .05, r, r + .20, "aleta_m", b, .785, .28)
    for k in range(4): w = .785 + k * math.pi / 2; c, d = math.cos(w), math.sin(w); R_ = r + .195; tubo(S, (x + c * R_ - d * .012, s0 + lar - .10, h + d * R_ + c * .012), (x + c * R_ + d * .012, s0 + lar - .10, h + d * R_ - c * .012), .03, "claro", 6, b)

def soporte(S, x, F, g, b, nom):
    """Soporte subalar por tiras (altura delante, altura detras, s delante, s detras), de abajo arriba, con el canto de ataque afilado."""
    c = lambda A, B: (x, (A[2] + A[3]) / 2, (A[0] + B[0]) / 2)
    for A, B in zip(F, F[1:]):
        for e in (1, -1):
            f = lambda q, t: (q[2] + (q[3] - q[2]) * t, q[0] + (q[1] - q[0]) * t); Q = [[(x + e * w, *f(q, t)) for t, w in ((0, g * .25), (.05, g), (.90, g), (1, g * .2))] for q in (A, B)]
            for k in range(3): cara(S, [Q[0][k], Q[0][k + 1], Q[1][k + 1], Q[1][k]], "gris", c(A, B), nom + "_%d" % e, b)
        for t, w in ((0, .25), (1, .2)): P = [(x + e * g * w, q[2] + (q[3] - q[2]) * t, q[0] + (q[1] - q[0]) * t) for q, e in ((A, 1), (A, -1), (B, -1), (B, 1))]; cara(S, P, "gris", c(A, B), None, b)
    A = F[0]; cara(S, [(x + e * g * w, A[2] + (A[3] - A[2]) * t, A[0] + (A[1] - A[0]) * t) for e, L in ((1, ((0, .25), (.05, 1), (.90, 1), (1, .2))), (-1, ((1, .2), (.90, 1), (.05, 1), (0, .25)))) for t, w in L], "gris", (x, 10, A[0] + 1), None, b)

def ala(S, sx):
    b = WL if sx > 0 else WR
    # cajon del ala con el flap de borde de ataque; flaps y alerones aparte; plegado entre 3,85 y 4,05 m
    tira(S, sx, (.92, 1.6, 2.2, 2.9, 3.6, 3.85), FR, b, "ala_%d" % sx, "hueco")
    tira(S, sx, (3.85, 4.05), FR[:-1] + (.86, .93, 1), b, "ala_%d" % sx, None, (True, True))
    tira(S, sx, (4.05, 4.6, 5.1, 5.55), FR, b, "ala_%d" % sx, "hueco")
    tira(S, sx, (5.55, PUNTA), FR[:-1] + (.86, .93, 1), b, "ala_%d" % sx, None, (True, True))
    FLAP = ((.783, .13), (.795, .175), (.83, .172), (.88, .13), (.94, .075), (1, .012))      # el morro del flap toca el cajon: queda la ranura, pero no se ve el fondo
    for xs in ((1.0, 1.6, 2.2, 2.9, 3.6, 3.843), (4.057, 4.6, 5.1, 5.543)): tira(S, sx, xs, tuple(f for f, _ in FLAP), b, "ala_%d" % sx, None, (True, True), FLAP)
    # carena de la bisagra de plegado (debajo)
    x = 3.95; a, z = borde(x); h = ALA(x) - GRUESO(x) * .45
    cuerpo(S, [(a + (z - a) * .18, sx * x, .01, h, h - .01, h - .005, 2), (a + (z - a) * .25, sx * x, .09, h, h - .06, h - .02, 2.6), (a + (z - a) * .70, sx * x, .09, h, h - .06, h - .02, 2.6), (a + (z - a) * .78, sx * x, .01, h, h - .01, h - .005, 2)], 12, "ala_inf", "pliegue_%d" % sx, b)
    lex(S, sx)
    # valla del LEX
    xv = 1.10; chapa(S, [(sx * xv, 8.08, .70), (sx * xv, 8.20, .965), (sx * xv, 8.77, .965), (sx * xv, 8.88, .70)], .022, (1, 0, 0), "lex", BODY, "valla_%d" % sx)
    # soportes subalares: interior con deposito y exterior con misil
    for xx, F in ((TANQUE, [(-.215, -.14, 9.03, 11.72), (-.06, -.02, 9.11, 11.86), (.13, .13, 9.31, 11.92), (.45, .45, 9.38, 11.95)]), (MISIL_P, [(-.215, -.215, 9.21, 11.25), (-.07, -.05, 9.26, 11.48), (.10, .10, 9.44, 11.58), (.22, .22, 9.74, 11.62), (.45, .45, 9.95, 11.65)])):
        soporte(S, sx * xx, F, .055, b, "sop_%d_%d" % (sx, xx * 10))
    # deposito de 330 galones en el soporte interior
    x = sx * TANQUE; PD = [(7.48, .012), (7.58, .085), (7.82, .185), (8.20, .28), (8.65, .345), (9.2, .37), (10.6, .37), (11.1, .35), (11.5, .29), (11.85, .19), (12.10, .09), (12.24, .03)]
    cuerpo(S, suave([(s, x, r, tanque_h(s) + r, tanque_h(s) - r, tanque_h(s), 2) for s, r in PD], .5), 16, "deposito", "dep_%d" % sx, b, "deposito", "oscuro", media=True)
    tubo(S, (x, 12.23, tanque_h(12.23)), (x, 12.32, tanque_h(12.32)), .025, "oscuro", 6, b, .012)                             # purga de la cola
    for s in (9.55, 10.65):                                                                                                    # tirantes del soporte
        h = tanque_h(s)
        for e in (1, -1): chapa(S, [(x + e * .03, s, h + .43), (x + e * .045, s + .06, h + .43), (x + e * .22, s + .06, h + .31), (x + e * .22, s, h + .31)], .02, (0, 1, 0), "oscuro", b)
    # rail de punta (LAU-7) con el Sidewinder por fuera; todo inclinado como la punta del ala
    n0 = len(S.faces); xr = sx * (PUNTA + .055); hr = .345
    chapa(S, [(xr, 9.76, hr + .0), (xr, 9.95, hr + .06), (xr, 12.35, hr + .06), (xr, 12.51, hr + .02), (xr, 12.51, hr - .05), (xr, 9.95, hr - .06)], .10, (1, 0, 0), "gris", b, "rail_%d" % sx)
    xm = sx * (PUNTA + .225); sidewinder(S, xm, 9.16, hr, b)
    for s in (10.0, 10.9, 11.6): chapa(S, [(sx * (PUNTA + .10), s, hr - .02), (sx * (PUNTA + .10), s, hr + .02), (sx * (PUNTA + .17), s, hr + .02), (sx * (PUNTA + .17), s, hr - .02)], .10, (0, 1, 0), "oscuro", b)
    tubo(S, (sx * (PUNTA + .02), 11.05, hr + .06), (sx * (PUNTA + .02), 11.20, hr + .06), .03, "luz_i" if sx > 0 else "luz_d", 6, b, .02)
    inclina(S, n0, 9.76, .085)
    hp = -.215; xa = sx * MISIL_P                                                                                              # rail LAU-127 y AMRAAM
    chapa(S, [(xa, 8.98, hp + .01), (xa, 9.04, hp - .06), (xa, 11.60, hp - .06), (xa, 11.70, hp + .01)], .07, (1, 0, 0), "gris", b, "lau127_%d" % sx)
    amraam(S, xa, 8.62, hp - .06 - .089 - .004, b)
    # carenas de los actuadores bajo el borde de salida
    for xx in (1.9, 3.1, 4.75):
        a_, z_ = borde(xx); h = ALA(xx) + TORSION(xx, .95); cuerpo(S, [(z_ - .75, sx * xx, .01, h - .03, h - .05, h - .04, 2), (z_ - .55, sx * xx, .04, h - .02, h - .10, h - .06, 2.4), (z_ - .10, sx * xx, .035, h - .01, h - .07, h - .04, 2.4), (z_ + .02, sx * xx, .008, h - .01, h - .025, h - .02, 2)], 8, "ala_inf", "act_%d_%d" % (sx, xx * 10), b)

def cola(S, sx):
    # deriva fija y timon de direccion (el timon tiene su propio hueso); los dos cantos se solapan un centimetro para que no se vea el fondo
    nz = (sx * math.cos(CANT), 0, -math.sin(CANT)); E = []; ET = []; t = lambda a, z: .044 * (z - a); eT = TIMON * FIN[4]
    for e in (-.30, .5, 1.05, eT):
        a, z = fin_borde(e); hz = a + (z - a) * BISAGRA; E.append((deriva(sx, a, e), deriva(sx, hz + .006, e), t(a, z)))
        if e > 0: q = min(e, eT - .02); a, z = fin_borde(q); hz = a + (z - a) * BISAGRA; ET.append((deriva(sx, hz - .008, q), deriva(sx, z, q), t(a, z) * .42))
    a, z = fin_borde(.02); hz = a + (z - a) * BISAGRA; ET.insert(0, (deriva(sx, hz - .008, .02), deriva(sx, z, .02), t(a, z) * .42))
    for e in (eT - .016, 2.0, FIN[4] - .05, FIN[4]): a, z = fin_borde(e); E.append((deriva(sx, a + (.05 if e == FIN[4] else 0), e), deriva(sx, z, e), t(a, z)))
    P1 = ((0, 0), (.03, .30), (.10, .52), (.25, .68), (.50, .70), (.80, .54), (.975, .40), (1, 0)); P2 = ((0, 0), (.03, .30), (.09, .50), (.2, .66), (.40, .70), (.64, .55), (.82, .33), (1, .06))
    plano(S, E[:4], "deriva", "deriva_%d" % sx, nz, TAIL, kinds={1: "deriva", -1: "deriva_in"}, perfil=P1)
    plano(S, E[4:], "deriva", "deriva_%d" % sx, nz, TAIL, kinds={1: "deriva", -1: "deriva_in"}, perfil=P2)
    for e, k in ((eT - .016, -1),):                                # canto de abajo de la punta fija, sobre el timon
        a, z = fin_borde(e); U = [tuple(p + nz[i] * g * t(a, z) for i, p in enumerate(deriva(sx, a + (z - a) * f, e))) for f, g in P2 if f >= .6]; D = [tuple(p - nz[i] * g * t(a, z) for i, p in enumerate(deriva(sx, a + (z - a) * f, e))) for f, g in P2 if f >= .6][::-1]
        cara(S, U + D, "deriva", deriva(sx, (a + z) / 2, e + 1), None, TAIL)
    plano(S, ET, "deriva", "timon_%d" % sx, nz, TIM[sx], tapa=2, kinds={1: "deriva", -1: "deriva_in"}, perfil=((0, 0), (.06, .72), (.25, .85), (.6, .5), (1, .05)))
    # carenados de antenas de la punta: asoman por las dos caras y por el borde de salida
    for e, s0, s1, r in ((2.19, 14.62, 15.03, .042), (1.855, 14.08, 14.99, .057), (1.685, 14.08, 14.93, .057)):
        L = [(s0, .008), (s0 + .10, r * .85), (s0 + .22, r), (s1 - .06, r), (s1, r * .35)]; N = 8; A = []
        for s, q in L:
            c = deriva(sx, s, e); A.append([tuple(c[i] + q * (math.cos(w) * nz[i] * 1.15 + math.sin(w) * (sx * math.sin(CANT), 0, math.cos(CANT))[i]) for i in range(3)) for w in (2 * math.pi * k / N for k in range(N))])
        for (P, Q), (s, _) in zip(zip(A, A[1:]), L):
            for k in range(N): cara(S, [P[k], P[(k + 1) % N], Q[(k + 1) % N], Q[k]], "deriva", deriva(sx, s, e), None, TAIL)
        cara(S, A[-1], "claro", deriva(sx, s0, e), None, TAIL)
    for lado in (1, -1): c = [deriva(sx, s, e, lado * .043) for s, e in ((13.87, 1.815), (14.06, 1.815), (14.06, 1.87), (13.87, 1.87))]; chapa(S, c, .03, nz, "rojo", TAIL)          # luz anticolision
    # estabilizador
    E = [((sx * x, estab(x)[0], estab(x)[2]), (sx * x, estab(x)[1], estab(x)[2]), .040 * (estab(x)[1] - estab(x)[0])) for x in (.95, 1.6, 2.3, 2.9, 3.05, 3.15, 3.22, 3.27, 3.30)]
    plano(S, E, "estab", "estab_%d" % sx, (0, 0, 1), EST[sx], kinds={1: "estab", -1: "ala_inf"})
    tubo(S, (sx * 1.03, 15.05, .30), (sx * .95, 15.05, .30), .10, "oscuro", 10, EST[sx])          # pivote

def tobera(S, sx):
    """Tobera del F404: collar del color del fuselaje, anillo de titanio, petalos con sus juntas que se estrechan y acaban en dientes,
    labio oscuro y, dentro, el quemador pardo con el estabilizador de llama al fondo. Converge hacia el eje del avion."""
    N = 24; X = lambda s: sx * (.505 - .060 * aplana(s, 15.62, 16.56)); H = lambda s: .42 + .02 * aplana(s, 15.62, 16.56)
    def ring(s, r, alt=0.0, ds=0.0):
        return [(X(s) + r * (1 - alt * (j % 2)) * math.cos(2 * math.pi * j / N), s + (ds if j % 2 == 0 else 0), H(s) + r * (1 - alt * (j % 2)) * math.sin(2 * math.pi * j / N)) for j in range(N)]
    capas = [(ring(15.58, .452), None), (ring(15.655, .448), "gris"), (ring(15.658, .434), "oscuro"), (ring(15.865, .424), "tobera0"), (ring(15.88, .420, .014), "tobera0"),
             (ring(16.22, .372, .014), "petalo"), (ring(16.525, .312, .016, .032), "petalo"), (ring(16.525, .290, 0, .032), "tobera3"), (ring(16.25, .305), "tobera2"), (ring(15.95, .320), "quemador")]
    for i in range(len(capas) - 1):
        A, B, kind = capas[i][0], capas[i + 1][0], capas[i + 1][1]; dentro = i >= 6
        for j in range(N):
            k = (j + 1) % N; P = [A[j], A[k], B[k], B[j]]; m = [sum(v) / 4 for v in zip(*P)]; x, h = X(m[1]), H(m[1])
            o = (x + (m[0] - x) * (2 if dentro else 0), m[1], h + (m[2] - h) * (2 if dentro else 0))
            kk = kind if kind != "petalo" else ("tobera1" if (j // 2) % 2 == 0 else "tobera1b")
            cara(S, P, kk, o, None, TAIL)
    F = capas[-1][0]; s = 15.96; x, h = X(s), H(s); cara(S, F[N // 4:] + F[:N // 4], "motor", (x, 15.5, h), None, TAIL)
    tubo(S, (x, s, h), (x, s + .042, h), .18, "oscuro", 12, TAIL, .155); tubo(S, (x, s, h), (x, s + .07, h), .06, "tobera2", 10, TAIL, .03)     # estabilizador de llama y cono

def build():
    S = sg.Ship()
    cuerpo(S, MORRO_S, 28, "gris", "morro", None, "amraam_p", kinds={"b": "panza", "s": "lomo"})
    cuerpo(S, DORSO_S, 28, "gris", "dorso", kinds={"b": "panza", "s": "lomo"})
    cuerpo(S, suave(CENTRO_E, .6), 28, "gris", "centro", None, None, "gris", kinds={"b": "panza", "s": "lomo"})
    for sx in (1, -1):
        cuerpo(S, suave(TOMA(sx), .30), 20, "gris", "toma_%d" % sx, BODY, None, None, kinds={"b": "panza", "s": "lomo"}, defo=sesgo)
        # labio grueso y redondeado; el conducto se estrecha, se curva hacia dentro (hacia el motor) y se oscurece
        e0 = TOMA(sx)[0]; NB = 20; s0 = e0[0]
        f = lambda s, d, dx=0, dz=0: (s, e0[1] - sx * dx, e0[2] - d, e0[3] - d + dz, e0[4] + d + dz, e0[5] + dz, e0[6], e0[7] + d - dx, e0[8])
        A0 = [f(s0 + .005, -.004), f(s0 - .022, .010), f(s0 - .028, .026), f(s0 - .008, .042), f(s0 + .06, .052), f(s0 + .40, .056, .0), f(s0 + .95, .062, .01, .02), f(s0 + 1.55, .070, .03, .04)]
        K = ["labio", "labio", "labio", "labio", "labio", "conducto", "conducto2"]
        L = [[sesgo(p) for p in anillo(e, NB)] for e in A0]
        for i, (A, B) in enumerate(zip(L, L[1:])):
            cx_, zc_ = A0[i][1], A0[i][5]
            for k in range(NB):
                j = (k + 1) % NB; m = [sum(v) / 4 for v in zip(A[k], A[j], B[j], B[k])]
                fuera = (cx_ + (m[0] - cx_) * .9, m[1] + .3, zc_ + (m[2] - zc_) * .9) if i < 2 else (cx_ + (m[0] - cx_) * 2, m[1] + .01, zc_ + (m[2] - zc_) * 2)      # punto por dentro de la chapa
                cara(S, [A[k], A[j], B[j], B[k]], K[i], fuera, "boca%d_%d_%d" % (sx, i, k // 7), BODY)
        ef = A0[-1]; sf = ef[0]
        cara(S, L[-1][NB // 4:] + L[-1][:NB // 4], "motor", (ef[1], sf + .5, ef[5]), "fan_%d" % sx, BODY)                                                 # cara del compresor (pintada)
        tubo(S, (ef[1], sf - .01, ef[5]), (ef[1], sf - .15, ef[5]), .09, "oscuro", 10, BODY, .015)                                  # cono del compresor
        # placa separadora de la capa limite: lamina curva, con el hueco oscuro entre ella y el fuselaje
        n = (1, 0, 0)
        for (x0, h0, a0), (x1, h1, a1) in zip(PLACA, PLACA[1:]):
            for g, kind, z in ((.014, "separador", "a"), (-.014, "oscuro", "b")):
                P = [(sx * (x0 + g), a0, h0), (sx * (x1 + g), a1, h1), (sx * (x1 + g), 8.80 + .27 * aplana(.10 - h1, 0, .48), h1), (sx * (x0 + g), 8.80 + .27 * aplana(.10 - h0, 0, .48), h0)]
                cara(S, P, kind, (sx * ((x0 + x1) / 2 - g * 40), 8.3, (h0 + h1) / 2 + (.3 if g < 0 else -.0)), "sep_%d_%s" % (sx, z), BODY)
            cara(S, [(sx * (x0 + .014), a0, h0), (sx * (x1 + .014), a1, h1), (sx * (x1 - .014), a1, h1), (sx * (x0 - .014), a0, h0)], "claro", (sx * x0, 8.6, h0), None, BODY)      # canto de ataque
        for s in (8.35,): cara(S, [(sx * .55, s, .62), (sx * .75, s, .60), (sx * .765, s, .34), (sx * .752, s, .11), (sx * .685, s, -.06), (sx * .51, s, -.20), (sx * .46, s, -.08)], "negro", (sx * .6, s + 1, .2), None, BODY)     # fondo del hueco
        x = .52; cara(S, [(sx * .30, 7.98, -.236), (sx * .51, 7.98, -.222), (sx * .72, 9.07, -.40), (sx * .30, 9.07, -.32)], "panza", (0, 8.4, .3), None, BODY); cara(S, [(sx * .30, 9.07, -.32), (sx * .72, 9.07, -.40), (sx * .74, 10.5, -.40), (sx * .28, 10.5, -.36)], "panza", (0, 9.8, .3), None, BODY)      # union de la placa con la panza
        for g, kind in ((1, "gris"), (-1, "negro")): cara(S, [(sx * (.505 + .010 * g), 7.98, -.217 - .005 * g), (sx * (.505 + .010 * g), 9.05, -.217 - .005 * g), (sx * (.72 + .010 * g), 9.07, -.395 - .005 * g)], kind, (sx * (.6 - g), 8.7, -.28 + g * .3), None, BODY)      # cierre entre el pie de la placa y la panza
        for P in ([(.30, 7.98, -.226), (.51, 7.98, -.212), (.72, 9.07, -.39), (.30, 9.07, -.31)], [(.30, 9.07, -.31), (.72, 9.07, -.39), (.74, 10.5, -.39), (.28, 10.5, -.35)]): cara(S, [(sx * a, b, c) for a, b, c in P], "negro", (sx * .5, 9, -3), None, BODY)      # y su cara de dentro
        # gondola del motor
        cuerpo(S, suave(GONDOLA(sx), .65), 20, "panza", "gond_%d" % sx, None, None, None, kinds={"s": "lomo", "i": "gris", "d": "gris"})
        tobera(S, sx); ala(S, sx); cola(S, sx)
    # AMRAAM en la esquina de la gondola derecha; en la izquierda va la Litening, como en el 12-19
    x, h = -1.05, -.43
    for s in (10.75, 12.65): chapa(S, [(x, s, -.12), (x, s + .04, h + .07), (x, s + .24, h + .07), (x, s + .28, -.12)], .05, (1, 0, 0), "oscuro", None)
    amraam(S, x, 9.85, h, BODY)
    # cabina: cristal de una pieza que asienta en el borde medido, con el arco del parabrisas en relieve
    C = suave(CABINA, .18); K = 18
    def anillo_c(e, g=0.0): s, a, t, z = e; return [((a + g) * math.copysign(abs(math.cos(w)) ** .85, math.cos(w)), s, z + (t - z + g) * math.sin(w) ** .85) for w in (math.pi * k / K for k in range(K + 1))]
    R = [anillo_c(e) for e in C]
    for A, B, e in zip(R, R[1:], C):
        for k in range(K): cara(S, [A[k], A[k + 1], B[k + 1], B[k]], "cristal", (0, e[0], .85), "cabina_" + ("i" if k < 6 else "s:0" if k < 12 else "d"), FRONT)
    def corte(s): i = max(0, min(len(C) - 2, sum(c[0] <= s for c in C) - 1)); v = (s - C[i][0]) / (C[i + 1][0] - C[i][0]); return (s,) + tuple(p + (q - p) * v for p, q in zip(C[i][1:], C[i + 1][1:]))
    A, B, A0, B0 = anillo_c(corte(4.42), .02), anillo_c(corte(4.51), .02), anillo_c(corte(4.42)), anillo_c(corte(4.51))
    for k in range(K):
        for P, o in (([A[k], A[k + 1], B[k + 1], B[k]], (0, 4.46, .9)), ([A0[k], A0[k + 1], A[k + 1], A[k]], (0, 5.4, .9)), ([B0[k], B0[k + 1], B[k + 1], B[k]], (0, 3.5, .9))): cara(S, P, "marco", o, "arco%d" % (k // 6), FRONT)
    for sx in (1, -1):                                                 # junta del cristal con la chapa
        L = [(sx * (a + .004), s, z + .004) for s, a, t, z in C]
        for p, q in zip(L, L[1:]): tubo(S, p, q, .013, "marco", 4, FRONT, None, False)
    # sondas, antenas y luces
    for sx in (1, -1):
        c = ancho(MORRO_E, 1.89, .18); cuerpo(S, [(1.73, sx * (c - .02), .01, .185, .175, .18, 2), (1.80, sx * (c - .005), .045, .225, .135, .18, 2), (1.92, sx * (c - .005), .05, .23, .13, .18, 2), (2.06, sx * (c - .02), .01, .185, .175, .18, 2)], 8, "gris", "bulto_%d" % sx, FRONT, media=True)     # carenado de la sonda de angulo de ataque
        x = sx * (ancho(MORRO_E, 2.66, .10) - .004); tubo(S, (x, 2.68, .10), (x + sx * .06, 2.66, .09), .018, "oscuro", 6, FRONT); tubo(S, (x + sx * .06, 2.70, .09), (x + sx * .06, 2.48, .09), .013, "claro", 6, FRONT, .008)     # tubos pitot
    chapa(S, [(0, 9.63, 1.35), (0, 9.60, 1.59), (0, 9.73, 1.59), (0, 9.77, 1.35)], .03, (1, 0, 0), "claro", BODY)                     # antenas del lomo
    chapa(S, [(0, 8.60, 1.40), (0, 8.62, 1.49), (0, 8.68, 1.49), (0, 8.70, 1.40)], .025, (1, 0, 0), "claro", BODY)
    tubo(S, (0, 7.30, 1.44), (0, 7.30, 1.485), .08, "claro", 10, BODY, .05)                                                              # antena GPS
    for s0, s1, h in ((2.61, 2.77, -.48), (5.74, 5.85, -.40)): chapa(S, [(0, s0, -.24), (0, s0, h), (0, s1, h), (0, s1, -.24)], .025, (1, 0, 0), "claro", FRONT)      # antenas de la panza
    chapa(S, [(0, 12.0, -.33), (0, 12.06, -.49), (0, 12.16, -.49), (0, 12.22, -.33)], .025, (1, 0, 0), "claro", TAIL)
    # cola de castor entre las toberas y descarga de combustible
    cuerpo(S, suave([(15.2, 0, .24, .70, .02, .36, 2.4), (15.7, 0, .17, .60, .16, .38, 2.2), (16.05, 0, .09, .50, .26, .38, 2), (16.2, 0, .03, .43, .33, .38, 2)], .25), 12, "gris", "castor", TAIL, None, None, media=True)
    tubo(S, (0, 16.1, .40), (0, 16.42, .40), .028, "oscuro", 8, TAIL, .024)
    # gancho de apontaje recogido en el canal, entre los motores
    tubo(S, (0, 12.95, -.36), (0, 14.95, -.24), .045, "gancho", 8, TAIL, .04); tubo(S, (0, 14.95, -.24), (0, 15.12, -.25), .055, "oscuro", 8, TAIL, .045)
    # Litening en la esquina de la gondola izquierda (estacion 4), como en el 12-19
    x, h, s = 1.10, -.57, 10.50
    chapa(S, [(x - .05, s + .75, -.12), (x, s + .80, h + .16), (x, s + 1.75, h + .16), (x - .05, s + 1.85, -.12)], .08, (1, 0, 0), "gris", BODY, "sop_pod")
    cuerpo(S, suave([(s, x, .015, h + .015, h - .015, h, 2), (s + .06, x, .10, h + .10, h - .10, h, 2), (s + .16, x, .165, h + .165, h - .165, h, 2), (s + .30, x, .197, h + .197, h - .197, h, 2), (s + .48, x, .197, h + .197, h - .197, h, 2), (s + .55, x, .17, h + .17, h - .17, h, 2)], .08), 14, "pod_cab", "pod_cab", BODY, None, None, media=True)
    cuerpo(S, [(s + .57, x, .17, h + .17, h - .17, h, 2), (s + .64, x, .203, h + .203, h - .203, h, 2), (s + 1.95, x, .203, h + .203, h - .203, h, 2), (s + 2.15, x, .17, h + .17, h - .17, h, 2), (s + 2.28, x, .10, h + .10, h - .10, h, 2)], 14, "pod", "pod", BODY, None, "oscuro", media=True)
    tubo(S, (x, s + .54, h), (x, s + .58, h), .172, "oscuro", 14, BODY, .172)                                                          # cuello de la cabeza giratoria
    P = [(s + .10, h - .11), (s + .12, h - .16), (s + .34, h - .19), (s + .34, h - .11)]                                             # ventana de los sensores
    for e in (.175, -.175): chapa(S, [(x + e, a, b) for a, b in P], .02, (1, 0, 0), "optica", BODY)
    tubo(S, (x, s + .03, h - .03), (x, s + .055, h - .035), .055, "cupula", 10, BODY, .06)
    return S

# ----------------------------------------------------------------------------- luz suave
def normales(verts, corte=.72):
    """En cada punto se promedian las normales de las caras vecinas que forman poco angulo; los cantos quedan vivos."""
    G = {}
    for v in verts: G.setdefault(tuple(round(c, 2) for c in v["pos"]), []).append(v)
    for g in G.values():
        N = list({tuple(round(c, 4) for c in v["normal"]) for v in g})
        for v in g: n = v["normal"]; v["_n"] = sg.norm(tuple(map(sum, zip(*[m for m in N if sg.dot(m, n) > corte])))) if len(N) > 1 else n
    for v in verts: v["normal"] = v.pop("_n")

# ----------------------------------------------------------------------------- pintura
G1, G2, G3 = (146, 151, 155), (134, 140, 145), (156, 160, 163)     # gris de los costados, del lomo y de la panza (FS 36375 / 36320)
tono = lambda k, c=G1: tuple(int(min(255, v * k)) for v in c)
COLOURS = {"gris": G1, "lomo": G2, "panza": G3, "lex": G2, "ala": G2, "ala_inf": G3, "deriva": G1, "deriva_in": tono(.97), "estab": G2, "deposito": tono(1.04, G3), "labio": tono(.99), "conducto": (66, 69, 72), "conducto2": (32, 33, 35),
           "motor": (28, 29, 31), "cristal": (70, 84, 96), "hueco": (30, 31, 33), "separador": tono(.97), "optica": (30, 34, 40), "oscuro": (52, 54, 56), "claro": (176, 179, 178), "rojo": (170, 28, 26), "tobera0": (150, 147, 138), "tobera1": (80, 72, 62), "tobera1b": (70, 63, 55), "tobera2": (62, 52, 44), "tobera3": (40, 36, 32), "quemador": (108, 76, 50),
           "misil": (176, 180, 180), "banda0": (196, 156, 44), "banda1": (112, 66, 42), "aleta_m": (164, 168, 168), "luz_i": (176, 30, 28), "luz_d": (34, 128, 70), "marco": (112, 117, 121), "pod": (50, 52, 54), "pod_cab": (128, 134, 136), "amraam": (186, 189, 188), "amraam_p": (212, 212, 206), "junta": (110, 112, 112), "cupula": (60, 74, 86), "gancho": (150, 152, 150), "negro": (24, 25, 27)}
COLOURS.update({k + "_top": v for k, v in list(COLOURS.items())})
PLAIN, GRIME = set(COLOURS), 0.3

def extra(img, d, charts, density, to_px):
    """Detalle pintado a tres veces el tamaño y reducido: paneles, remaches, desgaste y marcas."""
    import numpy as np
    K = 3; A = np.asarray(img.convert("RGB")).astype(np.float32); rng = np.random.default_rng(9); g = np.zeros(A.shape[:2], np.float32)
    for n, p in ((40, .03), (130, .03), (420, .02)): g += p * (np.asarray(Image.fromarray(rng.random((n, n)).astype(np.float32)).resize(img.size, Image.BICUBIC)) * 2 - 1)
    lona = Image.fromarray(np.clip(A * (1 + g[..., None]), 0, 255).astype(np.uint8)).resize((img.width * K, img.height * K), Image.NEAREST)
    pinta(lona, charts, density * K, lambda c, p: tuple(v * K for v in to_px(c, p)))
    img.paste(lona.resize(img.size, Image.BOX))

def pinta(lona, charts, density, to_px):
    from PIL import ImageFilter
    D = ImageDraw.Draw(lona); u = density * M; ch = {c["key"]: c for c in charts if isinstance(c["key"], str)}; lw = max(2, round(.010 * u)); JU, RE = tono(.72), tono(.82); NE = (24, 25, 27); rnd = random.Random(4)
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
        cierra(); lado = {"_i": 1, "_d": -1}.get(c[-2:], 0); base = c.split("_")[0]
        E = {"morro": MORRO_E, "centro": CENTRO_E, "dorso": DORSO_E, "toma": TOMA(1 if c.startswith("toma_1") else -1), "dep": None}.get(base)
        c = ch[c]; estado.update(c=c, antes=lona.copy())
        if lado and E: return lambda x, s, h: to_px(c, Q(E[0][1] + lado * ancho(E, s, h), s, h))
        return lambda x, s, h: to_px(c, Q(x, s, h))
    def tramos(c):
        for k in [k for k in ch if k.startswith(c + ":")]: yield en(k)
    def mancha(poligonos, color, alfa, radio):
        """Suciedad difuminada: se dibuja aparte y se funde con la pintura."""
        m = Image.new("L", (lona.width // 6, lona.height // 6), 0); e = ImageDraw.Draw(m)
        for P in poligonos: e.polygon([(a / 6, b / 6) for a, b in P], fill=alfa)
        m = m.filter(ImageFilter.GaussianBlur(max(.5, radio * u / 6))).resize(lona.size, Image.BILINEAR); lona.paste(Image.new("RGB", lona.size, color), (0, 0), m)
    def escarapela(q, r, sy=1.0):
        for k, col in ((1, (168, 32, 38)), (.70, (230, 176, 40)), (.34, (168, 32, 38))): g = r * k * u; D.ellipse((q[0] - g, q[1] - g * sy, q[0] + g, q[1] + g * sy), fill=col)
    def texto(q, t, h, col): D.text(q, t, fill=col, font=font(h), anchor="mm")
    def remaches(P, col=None, paso=.06, g=.0075):
        col = col or tono(.80)
        for a, b in zip(P, P[1:]):
            m = max(1, int(math.dist(a, b) / (paso * u)))
            for k in range(m + 1): x, y = a[0] + (b[0] - a[0]) * k / m, a[1] + (b[1] - a[1]) * k / m; D.ellipse((x - g * u, y - g * u, x + g * u, y + g * u), fill=col)
    def linea(P, col=JU, w=1): D.line(P, fill=col, width=max(1, int(lw * w)))
    def caja(q, s0, s1, h0, h1, col=JU, w=1, rem=False):
        P = [q(0, s0, h0), q(0, s1, h0), q(0, s1, h1), q(0, s0, h1)]; linea(P + P[:1], col, w)
        if rem: P = [q(0, s0 + .03, h0 + .03), q(0, s1 - .03, h0 + .03), q(0, s1 - .03, h1 - .03), q(0, s0 + .03, h1 - .03)]; remaches(P + P[:1])
    def tornillos(q, L, col=None):
        for s, h in L: a = q(0, s, h); g = .016 * u; D.ellipse((a[0] - g, a[1] - g, a[0] + g, a[1] + g), outline=col or tono(.6), width=lw)
    def cifras(q, s0, h0, alto, txt, lado, ancho_=.89, hueco=.24, grueso=.14, col=NE):
        """Numeros y matricula de trazo recto con las esquinas cortadas, como los del avion. s0 = extremo delantero; lado 1 lee de proa a popa."""
        T = {"2": [[(0, .78), (0, .9), (.1, 1), (.9, 1), (1, .9), (1, .6), (.9, .5), (.1, .5), (0, .4), (0, 0), (1, 0)]], "5": [[(1, 1), (0, 1), (0, .54), (.9, .54), (1, .44), (1, .1), (.9, 0), (.1, 0), (0, .1), (0, .2)]],
             "8": [[(.1, .5), (0, .6), (0, .9), (.1, 1), (.9, 1), (1, .9), (1, .6), (.9, .5), (.1, .5), (0, .4), (0, .1), (.1, 0), (.9, 0), (1, .1), (1, .4), (.9, .5)]], "0": [[(.1, 0), (0, .1), (0, .9), (.1, 1), (.9, 1), (1, .9), (1, .1), (.9, 0), (.1, 0)]],
             "6": [[(1, .84), (1, .9), (.9, 1), (.1, 1), (0, .9), (0, .1), (.1, 0), (.9, 0), (1, .1), (1, .45), (.9, .55), (0, .55)]], "C": [[(1, .8), (1, .9), (.9, 1), (.1, 1), (0, .9), (0, .1), (.1, 0), (.9, 0), (1, .1), (1, .2)]],
             "1": [[(.5, 0), (.5, 1)]], "-": [[(0, .5), (1, .5)]], ".": [[(.5, 0), (.5, .15)]]}
        W = {"1": grueso, ".": grueso, "-": .38}; total = sum(W.get(c, ancho_) for c in txt) + hueco * (len(txt) - 1); u0 = 0; w = max(2, int(grueso * alto * u))
        for c in txt:
            a = W.get(c, ancho_); m = grueso / 2 if c not in "1.-" else 0
            for L in T[c]:
                P = []
                for x, y in L:
                    e = (u0 + m + x * (a - 2 * m)) * alto; e = e if lado > 0 else total * alto - e
                    P.append(q(s0 + e, h0 + (grueso / 2 + y * (1 - grueso)) * alto if c not in "1" else h0 + y * alto))
                D.line(P, fill=col, width=w, joint="curve")
            u0 += a + hueco
    def emblema(q, s, e, r, lado):
        """Emblema del Ala 12 (simplificado): aro fino y cabeza de felino en gris oscuro."""
        F = lambda a, b: q(s + lado * a * r, e + b * r); osc = (62, 65, 70); cla = tono(1.04)
        c = F(0, 0); g = r * u; D.ellipse((c[0] - g, c[1] - g, c[0] + g, c[1] + g), outline=osc, width=max(2, int(g * .11)))
        D.polygon([F(*p) for p in ((-.52, .62), (-.30, .44), (0, .48), (.30, .44), (.52, .62), (.54, .26), (.68, .06), (.54, -.14), (.32, -.40), (.12, -.62), (-.12, -.62), (-.32, -.40), (-.54, -.14), (-.68, .06), (-.54, .26))], fill=osc)
        for k in (1, -1): D.line([F(k * .34, .22), F(k * .12, .10)], fill=cla, width=max(2, int(g * .09)))
        D.polygon([F(-.17, -.26), F(.17, -.26), F(.09, -.52), F(-.09, -.52)], fill=cla); D.polygon([F(-.08, -.12), F(.08, -.12), F(0, -.34)], fill=(40, 42, 45))
    def aspa(P):
        """Cruz de San Andres: aspa negra sobre blanco; P = esquinas (arriba-delante, arriba-atras, abajo-atras, abajo-delante)."""
        D.polygon(P, fill=(224, 226, 222)); t = max(2, int(.04 * u)); D.line([P[0], P[2]], fill=NE, width=t); D.line([P[1], P[3]], fill=NE, width=t)
    def banda(q, a, b, n=(0, -.024)):
        """Luz de formacion: tira oscura con un filo amarillento a un lado (n = hacia donde queda el filo)."""
        D.line([q(a[0] + n[0], a[1] + n[1]), q(b[0] + n[0], b[1] + n[1])], fill=(184, 190, 128), width=max(2, int(.022 * u))); D.line([q(*a), q(*b)], fill=(52, 54, 54), width=max(2, int(.030 * u)))
    # --- morro y cabina
    for sx, z in ((1, "i"), (-1, "d")):
        q = en("morro_" + z)
        D.polygon([q(0, -.1, .7), q(0, 1.72, .7), q(0, 1.72, -.6), q(0, -.1, -.6)], fill=tono(.93))                           # radomo, algo mas oscuro
        D.polygon([q(0, -.1, .3), q(0, .38, .3), q(0, .38, -.3), q(0, -.1, -.3)], fill=(206, 204, 196))                       # punta clara
        linea([q(0, .38, .3), q(0, .38, -.3)], tono(.8), .8); linea([q(0, 1.72, .66), q(0, 1.72, -.4)], NE, 1.1)
        banda(lambda s, h: q(0, s, h), (1.84, .41), (2.66, .42))                                                              # luz de formacion
        for s in (2.98, 3.62, 4.32, 5.32, 6.40): linea([q(0, s, 1.1), q(0, s, -.55)])
        linea([q(0, 3.3, 1.0), q(0, 3.75, .98), q(0, 4.57, 1.03), q(0, 5.51, 1.09), q(0, 6.45, 1.18), q(0, 6.62, 1.32), q(0, 6.70, 1.45)], tono(.66), 1.4)          # junta de la cubierta
        linea([q(0, 1.8, .0), q(0, 7.0, .04)], RE)
        caja(q, 3.05, 3.55, -.22, .05, rem=True); caja(q, 3.70, 4.20, -.30, .22, rem=True); caja(q, 4.45, 5.20, .05, .45, rem=True); caja(q, 5.45, 6.30, -.30, .02, rem=True)
        for s in (1.80, 2.64, 3.44, 4.34, 5.34): remaches([q(0, s + .03, h / 20) for h in range(-9, 16)], paso=.05)
        cifras(lambda s, h: q(0, s, h), 2.03, .015, .325, "12-18", sx)                                                                             # numeral
        D.polygon([q(0, 4.56, .98), q(0, 4.76, .98), q(0, 4.66, .84)], outline=NE, width=int(lw * 1.4))                         # flecha de rescate
        D.rectangle(sorted_box(q(0, 5.32, 1.01), q(0, 5.70, .87)), fill=NE); [linea([q(0, 5.35, .98 - .03 * j), q(0, 5.67, .98 - .03 * j)], (150, 154, 156), .7) for j in range(3)]
        D.rectangle(sorted_box(q(0, 6.05, 1.29), q(0, 6.22, 1.23)), fill=NE)
        caja(q, 3.70, 4.15, .30, .62, rem=True)
        for s, h in ((2.1, .32), (3.0, -.2), (3.7, .45), (5.0, -.15), (6.0, .4)): a = q(0, s, h); g = .02 * u; D.ellipse((a[0] - g, a[1] - g, a[0] + g, a[1] + g), outline=tono(.6), width=lw)
        D.text(q(0, 4.09, .28), "E", fill=NE, font=font(.12), anchor="mm")
        for j in range(3): linea([q(0, 5.6, -.06 - .035 * j), q(0, 5.95, -.06 - .035 * j)], (110, 114, 116), .8)
        mancha([[q(0, 2.0, -.12), q(0, 7.0, -.12), q(0, 7.0, -.3), q(0, 2.0, -.3)]], (92, 92, 90), 70, .06)
        mancha([[q(0, 3.6, .68), q(0, 5.2, .62), q(0, 7.1, .50), q(0, 7.1, .22), q(0, 5.2, .34), q(0, 3.9, .54)]], (62, 65, 68), 165, .09)                      # sombra bajo el LEX
    for q in tramos("morro_s"):
        D.polygon([q(-.6, -.1, 0), q(.6, -.1, 0), q(.6, 1.72, 0), q(-.6, 1.72, 0)], fill=tono(.93, G2)); D.polygon([q(-.3, -.1, 0), q(.3, -.1, 0), q(.3, .38, 0), q(-.3, .38, 0)], fill=(206, 204, 196)); linea([q(-.6, 1.72, 0), q(.6, 1.72, 0)], NE, 1.1)
        for x, g, s0, s1 in ((-.13, .03, 1.60, 1.76), (0, .05, 1.56, 1.80), (.13, .03, 1.60, 1.76)): D.ellipse(sorted_box(q(x - g, s0, 0), q(x + g, s1, 0)), fill=(40, 40, 42))      # salidas de gases del cañon
        D.polygon([q(-.18, 3.0, 0), q(.18, 3.0, 0), q(.22, 3.36, 0), q(-.22, 3.36, 0)], fill=tono(.80, G2))                     # antirreflejos ante el parabrisas
        linea([q(-.25, 1.9, 0), q(.25, 1.9, 0), q(.25, 2.8, 0), q(-.25, 2.8, 0), q(-.25, 1.9, 0)], JU, 1.2)
        mancha([[q(-.15, 2.25, 0), q(.15, 2.25, 0), q(.2, 3.3, 0), q(-.2, 3.3, 0)]], (70, 70, 68), 90, .08)
        for s in (2.62, 3.42): linea([q(-.6, s, 0), q(.6, s, 0)])
    for q in tramos("morro_b"):
        D.polygon([q(-.6, -.1, 0), q(.6, -.1, 0), q(.6, 1.72, 0), q(-.6, 1.72, 0)], fill=tono(.93, G3)); D.polygon([q(-.3, -.1, 0), q(.3, -.1, 0), q(.3, .38, 0), q(-.3, .38, 0)], fill=(206, 204, 196))
        linea([q(-.19, 3.7, 0), q(.19, 3.7, 0), q(.19, 5.4, 0), q(-.19, 5.4, 0), q(-.19, 3.7, 0)], JU, 1.4); linea([q(0, 3.7, 0), q(0, 5.4, 0)])
        for s in (1.78, 2.62, 3.42, 5.6, 6.4): linea([q(-.6, s, 0), q(.6, s, 0)])
    # --- compresor al fondo de la toma
    for sx in (1, -1):
        q0 = en("fan_%d" % sx); e0 = TOMA(sx)[0]; c = q0(e0[1] - sx * .03, e0[0] + 1.55, e0[5] + .04); g = .20 * u
        D.ellipse((c[0] - g, c[1] - g * 1.4, c[0] + g, c[1] + g * 1.4), fill=(26, 27, 29))
        for k in range(18): w = 2 * math.pi * k / 18; D.line([(c[0] + .3 * g * math.cos(w), c[1] + .42 * g * math.sin(w)), (c[0] + g * math.cos(w + .25), c[1] + 1.4 * g * math.sin(w + .25))], fill=(52, 54, 58), width=max(1, lw))
        D.ellipse((c[0] - .3 * g, c[1] - .42 * g, c[0] + .3 * g, c[1] + .42 * g), fill=(78, 80, 82))
        q0 = en("sep_%d_a" % sx)                                                                                            # placa: bandas perforadas junto a la boca
        for k in range(4):
            a = 8.22 + .10 * k; linea([q0(sx * x, a + s - 7.81, h) for x, h, s in PLACA], (112, 116, 120), 2.2)
    # --- tomas de aire: aviso de peligro en punta de flecha y juntas
    for sx, z in ((1, "i"), (-1, "d")):
        q = en("toma_%d_%s" % (sx, z)); v = lambda s, h: q(0, s, h)
        for s in (9.45,): linea([q(0, s, .5), q(0, s, -.42)])
        for a, b in (((8.98, .33), (9.66, .05)), ((9.66, .05), (9.10, -.27))): D.line([v(*a), v(*b)], fill=NE, width=max(2, int(.035 * u)))
        D.polygon([v(9.02, .12), v(9.36, .12), v(9.36, -.01), v(9.02, -.01)], fill=(48, 50, 52)); D.text(v(9.19, .055), "DANGER", fill=(196, 198, 196), font=font(.07), anchor="mm")
        mancha([[v(8.7, .50), v(10.1, .50), v(10.1, .30), v(8.7, .28)]], (72, 75, 78), 100, .08)
    # --- centro: costados con la escarapela, puertas de motor y hollin
    for sx, z in ((1, "i"), (-1, "d")):
        q = en("centro_" + z)
        for s in (10.1, 11.4, 12.6, 13.9, 15.1): linea([q(0, s, .75), q(0, s, -.6)])
        linea([q(0, 9.6, .30), q(0, 15.5, .36)], RE); remaches([q(0, 9.6, .27), q(0, 15.5, .33)])
        caja(q, 10.3, 11.2, -.32, .10, rem=True); caja(q, 11.6, 12.4, -.25, .20, rem=True); caja(q, 12.55, 13.72, .27, .44); caja(q, 14.1, 14.95, .0, .62, rem=True)
        for a0, a1 in ((9.9, 11.3), (12.0, 13.4)):                                                                       # pozos de los AMRAAM
            D.polygon([q(0, a0, -.26), q(0, a1, -.24), q(0, a1, -.40), q(0, a0, -.40)], fill=tono(.72)); linea([q(0, a0, -.26), q(0, a1, -.24)], tono(.55), 1.2)
        P = [q(0, 9.95, -.22), q(0, 11.35, -.22), q(0, 11.35, -.52), q(0, 9.95, -.52)]; linea(P + P[:1], NE, 1.2); remaches(P + P[:1], tono(.66))      # compuerta del tren principal
        for s in (10.2, 11.1): D.rectangle(sorted_box(q(0, s, -.24), q(0, s + .08, -.28)), fill=(60, 62, 64))
        for s, h in ((9.9, .30), (11.0, .52), (13.0, .60), (14.1, .10)): P = [q(0, s, h), q(0, s + .35, h), q(0, s + .35, h - .14), q(0, s, h - .14)]; D.polygon(P, fill=tono(.88)); linea(P + P[:1], tono(.6), .9)
        tornillos(q, ((9.3, .45), (10.6, .5), (12.1, .5), (13.0, .62), (14.4, .7), (15.4, .2)))
        escarapela(q(0, 13.47, .11), .17); banda(lambda s, h: q(0, s, h), (12.68, .355), (13.59, .355))
        texto(q(0, 11.8, -.1), "NO STEP", .06, NE)
        mancha([[q(0, 14.6, .85), q(0, 15.6, .85), q(0, 15.6, -.1), q(0, 14.9, -.2)]], (70, 64, 58), 120, .14)                   # hollin del motor
        pass
    for q in tramos("centro_s"):
        for sx in (1, -1):
            linea([q(sx * .95, 12.0, 0), q(sx * .90, 15.3, 0)], JU, 1.2); remaches([q(sx * .9, 12.0, 0), q(sx * .85, 15.3, 0)])
        for s in (8.6, 10.1, 11.4, 12.6, 13.9, 15.1): linea([q(-1.3, s, 0), q(1.3, s, 0)])
        mancha([[q(-1.2, 14.8, 0), q(1.2, 14.8, 0), q(1.1, 15.6, 0), q(-1.1, 15.6, 0)]], (78, 72, 66), 120, .15)
    for q in tramos("centro_b"):
        for s in (8.6, 10.1, 11.4, 12.6, 13.9, 15.1): linea([q(-1.3, s, 0), q(1.3, s, 0)])
        linea([q(0, 8.8, 0), q(0, 15.5, 0)], RE)
        for sx in (1, -1):
            linea([q(sx * .25, 10.2, 0), q(sx * .55, 10.2, 0), q(sx * .55, 12.0, 0), q(sx * .25, 12.0, 0), q(sx * .25, 10.2, 0)], JU, 1.2)
            caja(lambda x, s, h, sx=sx: q(sx * .9 + h, s, 0), 10.2, 12.2, -.20, .20, rem=True)
            for j in range(8): linea([q(sx * .7, 13.2 + .1 * j, 0), q(sx * 1.0, 13.2 + .1 * j, 0)], NE, .7)
        D.polygon([q(-.12, 13.0, 0), q(.12, 13.0, 0), q(.12, 15.5, 0), q(-.12, 15.5, 0)], fill=tono(.7, G3))
        mancha([[q(-1, 13.0, 0), q(1, 13.0, 0), q(1, 15.6, 0), q(-1, 15.6, 0)]], (80, 76, 70), 100, .18)
    # --- gondolas de los motores: paneles, dispensadores de bengalas y suciedad
    for sx in (1, -1):
        for q in tramos("gond_%d_b" % sx):
            x = sx * .56
            for s in (10.1, 11.4, 12.6, 13.9, 15.1): linea([q(x - .45, s, 0), q(x + .45, s, 0)])
            linea([q(x, 9.8, 0), q(x, 15.5, 0)], RE); remaches([q(x + .05, 9.8, 0), q(x + .05, 15.5, 0)])
            for k in range(2):
                a0 = 13.05 + .32 * k; P = [q(x - .16, a0, 0), q(x + .16, a0, 0), q(x + .16, a0 + .26, 0), q(x - .16, a0 + .26, 0)]; D.polygon(P, fill=(44, 46, 48))
                for i in range(1, 6): linea([q(x - .16 + .053 * i, a0, 0), q(x - .16 + .053 * i, a0 + .26, 0)], (90, 92, 94), .6)
            caja(lambda xx, s, h: q(x + h, s, 0), 10.3, 11.2, -.18, .18, rem=True)
            mancha([[q(x - .4, 11.0, 0), q(x + .4, 11.0, 0), q(x + .4, 15.6, 0), q(x - .4, 15.6, 0)]], (84, 80, 74), 110, .15)
    # --- lomos de los motores (arriba) y panza
    rp = random.Random(11)
    def parches(q, x0, x1, s0, s1, n, h=0):
        """Paneles algo mas claros u oscuros, como las chapas cambiadas del avion real."""
        for _ in range(n):
            x = rp.uniform(x0, x1); s = rp.uniform(s0, s1); w = rp.uniform(.12, .32); l = rp.uniform(.25, .7); k = rp.choice((.94, .96, 1.04, 1.06))
            P = [q(x - w, s, h), q(x + w, s, h), q(x + w, s + l, h), q(x - w, s + l, h)]; D.polygon(P, fill=tono(k, G2)); linea(P + P[:1], tono(.72), .8)
    for sx in (1, -1):
        for q in tramos("gond_%d_s" % sx):
            x = sx * .55
            for s in (11.4, 12.6, 13.9, 15.1): linea([q(x - .45, s, 0), q(x + .45, s, 0)])
            linea([q(x - sx * .18, 11.0, 0), q(x - sx * .18, 15.5, 0)], RE); remaches([q(x - sx * .14, 11.0, 0), q(x - sx * .14, 15.5, 0)])
            parches(q, x - .3, x + .3, 11.2, 15.2, 4)
            P = [q(x - .18, 12.75, 0), q(x + .18, 12.75, 0), q(x + .18, 13.6, 0), q(x - .18, 13.6, 0)]; linea(P + P[:1], NE, 1.1); remaches(P + P[:1])      # puerta del motor
            for j in range(5): D.rectangle(sorted_box(q(x + sx * .22, 14.0 + .1 * j, 0), q(x + sx * .30, 14.05 + .1 * j, 0)), fill=NE)              # rejilla
            texto(q(x, 13.25, 0), "NO STEP", .05, NE)
            mancha([[q(x - .4, 14.6, 0), q(x + .4, 14.6, 0), q(x + .4, 15.6, 0), q(x - .4, 15.6, 0)]], (74, 68, 62), 130, .12)
    for q in tramos("morro_b"):
        parches(q, -.10, .10, 2.4, 5.8, 2)
        for s in (4.3, 5.0): linea([q(-.30, s, 0), q(.30, s, 0)], JU, 1)
        remaches([q(-.21, 3.7, 0), q(-.21, 5.4, 0)]); remaches([q(.21, 3.7, 0), q(.21, 5.4, 0)])
        for s in (5.95, 6.5): P = [q(-.12, s, 0), q(.12, s, 0), q(.12, s + .4, 0), q(-.12, s + .4, 0)]; linea(P + P[:1], JU, 1); remaches(P + P[:1])
        texto(q(0, 6.3, 0), "DANGER", .045, (150, 40, 36))
        mancha([[q(-.3, 3.0, 0), q(.3, 3.0, 0), q(.3, 7.0, 0), q(-.3, 7.0, 0)]], (110, 108, 104), 70, .12)
    for q in tramos("centro_b"):
        parches(q, -.9, .9, 9.4, 12.5, 7)
        for x in (-.35, .35): linea([q(x, 9.2, 0), q(x, 12.4, 0)], JU, 1.1); remaches([q(x * .9, 9.2, 0), q(x * .9, 12.4, 0)])
        P = [q(-.2, 9.6, 0), q(.2, 9.6, 0), q(.2, 10.1, 0), q(-.2, 10.1, 0)]; linea(P + P[:1], NE, 1.1); remaches(P + P[:1])                  # estacion central (sin soporte)
        for x in (-.12, .12): D.ellipse(sorted_box(q(x - .03, 9.8, 0), q(x + .03, 9.9, 0)), fill=NE)
        mancha([[q(-.6, 9.2, 0), q(.6, 9.2, 0), q(.4, 12.5, 0), q(-.4, 12.5, 0)]], (96, 92, 86), 90, .15)
    for sx in (1, -1):
        for q in tramos("gond_%d_b" % sx): parches(q, sx * .56 - .3, sx * .56 + .3, 10.2, 14.5, 5)
    for q in tramos("dorso_s"): parches(q, -.36, .36, 7.1, 10.6, 5)
    for sx in (1, -1):                                                                                                      # ranura de sangrado junto al lomo y paneles
        q0 = en("lex_%d_s" % sx); q = lambda x, s: q0(sx * x, s, .8)
        D.polygon([q(.68, 8.78), q(.77, 8.78), q(.78, 9.72), q(.70, 9.72)], fill=NE); P = [q(.66, 8.72), q(.80, 8.72), q(.81, 9.78), q(.68, 9.78)]; linea(P + P[:1], JU, 1)
        parches(lambda x, s, h: q(x, s), .75, 1.15, 5.6, 8.6, 4)
    # --- dorso: aerofreno, paneles y antenas
    for q in tramos("dorso_s"):
        for s in (7.0, 8.0, 9.2, 10.4, 11.4): linea([q(-.8, s, 0), q(.8, s, 0)])
        linea([q(0, 7.0, 0), q(0, 11.4, 0)], RE)
        P = [q(-.30, 11.55, 0), q(.30, 11.55, 0), q(.17, 12.9, 0), q(-.17, 12.9, 0)]; D.polygon(P, fill=tono(.92, G2)); linea(P + P[:1], NE, 1.3); remaches([q(-.25, 11.62, 0), q(.25, 11.62, 0), q(.13, 12.83, 0), q(-.13, 12.83, 0), q(-.25, 11.62, 0)])   # aerofreno
        for x, s in ((-.3, 7.5), (.3, 7.5), (-.35, 9.8), (.35, 9.8), (0, 10.9)): caja(lambda xx, ss, hh, x=x: q(x + hh, ss, 0), s - .2, s + .2, -.15, .15, rem=True)
        mancha([[q(-.7, 8, 0), q(.7, 8, 0), q(.7, 11, 0), q(-.7, 11, 0)]], (150, 154, 156), 60, .25)
    for sx, z in ((1, "i"), (-1, "d")):
        q = en("dorso_" + z)
        for s in (7.0, 8.0, 9.2, 10.4): linea([q(0, s, 1.5), q(0, s, -.3)])
        caja(q, 7.15, 7.9, .92, 1.2, rem=True); caja(q, 8.3, 9.0, .98, 1.22, rem=True); caja(q, 7.1, 7.7, -.12, .25, rem=True)
        texto(q(0, 8.0, 1.25), "2", .1, NE); mancha([[q(0, 6.9, .52), q(0, 8.6, .48), q(0, 8.6, -.24), q(0, 7.9, -.24), q(0, 7.5, .1), q(0, 6.9, .26)]], (58, 61, 64), 165, .10)
    # --- LEX
    for sx in (1, -1):
        q0 = en("lex_%d_b" % sx); q = lambda x, s: q0(sx * x, s, .5)
        mancha([[q(.5, 5.6), q(.95, 5.6), q(1.35, 8.6), q(.5, 8.6)]], (88, 92, 96), 120, .12)
        q0 = en("lex_%d_s" % sx); q = lambda x, s: q0(sx * x, s, .7)
        for s, x1 in ((4.75, .85), (6.3, 1.09), (7.5, 1.31), (8.6, 1.37)): linea([q(.55, s), q(x1, s)], JU)
        remaches([q(x - .07, s) for s, x, h in LEX_E[4:14]], tono(.74)); linea([q(x - .13, s) for s, x, h in LEX_E[5:14]], RE)
        for k in range(6): D.line([q(1.11 + .012 * k, 6.45 + .05 * k), q(1.02 + .012 * k, 6.55 + .05 * k)], fill=NE, width=max(1, int(lw * .9)))       # rayado de no pisar
        P = [q(1.18, 8.66), q(1.24, 8.70), q(1.22, 8.84), q(1.17, 8.80)]; D.polygon(P, fill=NE); texto(q(1.0, 7.75), "NO STEP", .05, NE)
        mancha([[q(.55, 4.6), q(.75, 4.6), q(1.2, 8.8), q(.6, 9.8)]], (112, 114, 114), 60, .10)
    # --- alas
    for sx in (1, -1):
        for lado in (1, -1):
            q0 = en("ala_%d_%d" % (sx, lado)); q = lambda x, s: q0(sx * x, s, ALA(x)); bs = lambda x, f: borde(x)[0] + (borde(x)[1] - borde(x)[0]) * f
            rnd.seed(5 + lado + sx); tiras = []
            for k in range(30): x = rnd.uniform(1.4, 5.4); f0 = rnd.uniform(.1, .5); f1 = f0 + rnd.uniform(.12, .4); w = rnd.uniform(.01, .05); tiras.append(([q(x - w, bs(x, f0)), q(x + w, bs(x, f0)), q(x + w * .6, bs(x, min(.98, f1))), q(x - w * .6, bs(x, min(.98, f1)))], k % 2))
            mancha([P for P, k in tiras if k], (100, 102, 104), 55, .035); mancha([P for P, k in tiras if not k], (178, 180, 180), 60, .035)
            linea([q(x, bs(x, .16)) for x in (1.45, 5.7)], JU, 1.2)                                                                # flap de borde de ataque
            for x in (2.4, 3.95, 4.9): linea([q(x, bs(x, 0)), q(x, bs(x, .16))], JU, 1)
            remaches([q(x, bs(x, .19)) for x in (1.45, 5.7)])
            for f in (.35, .55): linea([q(1.4, bs(1.4, f)), q(5.6, bs(5.6, f))], RE, 1); remaches([q(1.3, bs(1.3, f + .015)), q(5.6, bs(5.6, f + .015))])
            for x in (1.9, 2.6, 3.3, 4.6, 5.2): linea([q(x, bs(x, .17)), q(x, bs(x, .77))], tono(.85), 1); remaches([q(x + .03, bs(x, .18)), q(x + .03, bs(x, .76))], tono(.82))
            for x in (3.85, 4.05): linea([q(x, bs(x, 0)), q(x, bs(x, 1))], JU, 1.2)                                              # bisagra de plegado
            remaches([q(3.95, bs(3.95, .02)), q(3.95, bs(3.95, .98))], tono(.66), .045)
            for x0, x1 in ((1.2, 3.843), (4.057, 5.543)):                                                                     # flap y aleron
                linea([q(x0, bs(x0, .80)), q(x1, bs(x1, .80))], tono(.62), 1.1); linea([q(x0, bs(x0, .77)), q(x1, bs(x1, .77))], JU, .9)
                for k in range(1, 5): x = x0 + (x1 - x0) * k / 5; linea([q(x, bs(x, .82)), q(x, bs(x, .99))], tono(.86), .8); remaches([q(x + .025, bs(x, .82)), q(x + .025, bs(x, .99))], tono(.82))
                mancha([[q(x0, bs(x0, .80)), q(x1, bs(x1, .80)), q(x1, bs(x1, .86)), q(x0, bs(x0, .86))]], (104, 104, 102), 70, .03)
            escarapela(q(3.80, 10.83), .17)
            if lado > 0:
                for x in (2.0, 3.0): texto(q(x, bs(x, .62)), "NO STEP", .055, NE)
                linea([q(1.25, bs(1.25, .2)), q(2.4, bs(2.4, .2)), q(2.4, bs(2.4, .6)), q(1.25, bs(1.25, .6)), q(1.25, bs(1.25, .2))], tono(.66), 1)
            else:
                for x in (2.5, 3.3, 4.7): caja(lambda xx, s, h, x=x: q(x + h, s), bs(x, .3), bs(x, .45), -.12, .12, rem=True)
                mancha([[q(1.3, bs(1.3, .2)), q(2.8, bs(2.8, .2)), q(2.8, bs(2.8, .9)), q(1.3, bs(1.3, .9))]], (96, 94, 90), 80, .15)
    # --- derivas y timones
    for sx in (1, -1):
        for lado in (1, -1):
            q0 = en("deriva_%d_%d" % (sx, lado)); q = lambda s, e: q0(*deriva(sx, s, e))
            fb = fin_borde
            linea([q(fb(e)[0] + .12, e) for e in (0, FIN[4])], RE)                                                            # borde de ataque
            D.polygon([q(fb(0)[0], 0), q(fb(FIN[4])[0], FIN[4]), q(fb(FIN[4])[0] + .07, FIN[4]), q(fb(0)[0] + .10, 0)], fill=tono(.86))
            for e in (.12, 1.05, 2.05): linea([q(fb(e)[0] + .1, e), q(fb(e)[0] + (fb(e)[1] - fb(e)[0]) * BISAGRA, e)], tono(.85), .9)
            remaches([q(fb(e)[0] + .16, e) for e in (0, FIN[4])])
            e1 = TIMON * FIN[4]; linea([q(fb(e1)[0] + (fb(e1)[1] - fb(e1)[0]) * BISAGRA, e1), q(fb(e1)[1], e1)], NE, 1.2)
            banda(q, (13.62, .65), (14.01, 1.45), (.024, -.010))                                                                             # luz de formacion
            for s in (13.0, 13.25, 13.5): a = q(s, .13); g = .03 * u; D.ellipse((a[0] - g, a[1] - g, a[0] + g, a[1] + g), outline=tono(.7), width=lw)
            if lado > 0:
                cifras(q, 13.29, 1.165, .115, "C.15-60", sx, .72, .20, .15); emblema(q, 13.28, .78, .235, sx)
            mancha([[q(fb(0)[0], 0), q(fb(0)[1], 0), q(fb(.5)[1], .5), q(fb(.5)[0], .5)]], (100, 98, 96), 70, .08)
            q0 = en("timon_%d_%d" % (sx, lado)); q = lambda s, e: q0(*deriva(sx, s, e))
            linea([q(fb(e)[0] + (fb(e)[1] - fb(e)[0]) * BISAGRA + .03, e) for e in (.05, 1.55)], tono(.80), 1)
            if lado > 0: aspa([q(14.50, 1.605), q(14.835, 1.605), q(14.80, 1.345), q(14.42, 1.345)])
            texto(q(14.42, .74), "NO PUSH", .035, NE)
    # --- estabilizadores
    for sx in (1, -1):
        for lado in (1, -1):
            q0 = en("estab_%d_%d" % (sx, lado)); q = lambda x, s: q0(sx * x, s, estab(x)[2])
            linea([q(1.1, estab(1.1)[0] + .20), q(3.1, estab(3.1)[0] + .14)], RE); remaches([q(1.1, estab(1.1)[0] + .24), q(3.1, estab(3.1)[0] + .18)])
            D.polygon([q(x / 20, estab(x / 20)[0] - .02) for x in range(20, 66)] + [q(x / 20, estab(x / 20)[0] + .10) for x in range(65, 19, -1)], fill=tono(.86, G2))     # borde de ataque
            linea([q(1.15, estab(1.15)[1] - .25), q(3.0, estab(3.0)[1] - .25)], JU, 1); remaches([q(1.15, estab(1.15)[1] - .29), q(3.0, estab(3.0)[1] - .29)])
            for x in (1.6, 2.3, 2.9): linea([q(x, estab(x)[0] + .2), q(x, estab(x)[1] - .1)], tono(.85), .9)
            if lado > 0: texto(q(2.0, 15.7), "NO STEP", .05, NE)
            mancha([[q(1.0, 14.0), q(1.5, 14.5), q(1.5, 16.3), q(1.0, 16.1)]], (90, 86, 80), 90, .1)
    # --- depositos y Litening
    for sx in (1, -1):
        for z in "id":
            q0 = en("dep_%d_%s" % (sx, z)); x = sx * TANQUE + (.37 if z == "i" else -.37); q = lambda s, v: q0(x, s, tanque_h(s) + v)
            for s in (8.05, 9.0, 10.2, 11.2): linea([q(s, .4), q(s, -.4)], JU, 1.2); remaches([q(s + .04, .35), q(s + .04, -.35)], paso=.045)
            linea([q(8.1, .0), q(11.2, .0)], RE); a = q(9.4, .12); g = .05 * u; D.ellipse((a[0] - g, a[1] - g, a[0] + g, a[1] + g), outline=tono(.6), width=lw)
            mancha([[q(8.4, -.1), q(11.5, -.1), q(11.5, -.4), q(8.4, -.4)]], (100, 100, 98), 80, .05)
    for z in "id":
        q0 = en("pod_" + z); q = lambda s, v: q0(1.10 + (.2 if z == "i" else -.2), s + 4.0, -.57 + v)
        for s in (7.2, 8.0, 8.65): linea([q(s, .25), q(s, -.25)], NE, 1)
        texto(q(7.6, .05), "LITENING", .05, (150, 152, 150))
    # --- cabina: reflejos
    for z in ("cabina_i", "cabina_d", "cabina_s:0"):
        q = en(z); lado = 1 if z.endswith("i") else -1 if z.endswith("d") else 0
        if lado:
            X = lambda s, h: q(lado * .5, s, h)
            for j in range(12): h = .95 + .063 * j; D.polygon([X(3.2, h), X(6.7, h), X(6.7, h + .07), X(3.2, h + .07)], fill=tuple(int(a + (b - a) * min(1, j / 10)) for a, b in zip((44, 50, 56), (132, 148, 160))))   # interior abajo, cielo arriba
            D.polygon([X(3.70, 1.0), X(4.35, 1.22), X(4.55, 1.24), X(4.60, 1.0)], fill=(30, 32, 34))                          # visera del tablero
            P = [X(4.22, 1.22), X(4.28, 1.44), X(4.42, 1.44), X(4.40, 1.22)]; linea(P + P[:1], (150, 156, 150), 1.2)         # HUD
            D.polygon([X(5.05, 1.05), X(5.16, 1.44), X(5.30, 1.58), X(5.52, 1.58), X(5.62, 1.40), X(5.64, 1.05)], fill=(36, 36, 38))         # asiento
            D.polygon([X(5.20, 1.46), X(5.28, 1.58), X(5.50, 1.58), X(5.54, 1.46)], fill=(58, 50, 44))
            D.polygon([X(5.7, 1.1), X(6.6, 1.38), X(6.6, 1.48), X(5.7, 1.30)], fill=(46, 48, 50))
            mancha([[X(4.4, 1.55), X(5.8, 1.60), X(5.8, 1.54), X(4.4, 1.48)]], (220, 228, 232), 110, .03)                     # brillo
            mancha([[X(3.6, 1.12), X(4.2, 1.42), X(4.2, 1.37), X(3.6, 1.07)]], (200, 210, 216), 80, .02)
        else:
            for j in range(10): x = -.55 + .11 * j; D.polygon([q(x, 3.3, 0), q(x + .11, 3.3, 0), q(x + .11, 6.6, 0), q(x, 6.6, 0)], fill=tuple(int(a + (b - a) * (1 - abs(x + .055) / .55)) for a, b in zip((70, 82, 92), (120, 136, 148))))
            D.polygon([q(-.17, 3.85, 0), q(.17, 3.85, 0), q(.24, 4.40, 0), q(-.24, 4.40, 0)], fill=(66, 76, 85))                 # visera del tablero
            P = [q(-.09, 4.28, 0), q(.09, 4.28, 0), q(.09, 4.46, 0), q(-.09, 4.46, 0)]; linea(P + P[:1], (150, 156, 150), 1.2)
            D.rounded_rectangle(sorted_box(q(-.20, 5.12, 0), q(.20, 5.58, 0)), radius=int(.06 * u), fill=(38, 38, 40)); D.rectangle(sorted_box(q(-.13, 5.28, 0), q(.13, 5.52, 0)), fill=(56, 54, 48))    # asiento
            mancha([[q(.05, 4.6, 0), q(.16, 4.6, 0), q(.2, 6.0, 0), q(.1, 6.0, 0)]], (226, 232, 236), 120, .03)
    cierra()

def sorted_box(a, b): return (min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1]))
