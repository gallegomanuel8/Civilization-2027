"""Eurofighter Typhoon C.16 del Ejercito del Aire, para tools/shipgen.py.

Sustituye la malla de la plantilla Eurofighter (EurofighterGermany33.gr2) y conserva su esqueleto: la deriva y el timon van a bone_TAIL,
como en la plantilla, y todo lo demas a bone_BODY.

Todo se da en metros: x (+ = izquierda del avion), s = distancia desde la punta del morro y h = altura sobre la punta del morro.
Rehecho en diciembre de 2026 a partir de nueve fotos con las camaras ajustadas a la vez (unos 3 cm de error): 11-14 y 14-03 de costado, 11-27 y otro avion del Ala 11 de frente,
11-20 y 14-03 desde abajo, 11-20 desde arriba, y dos Typhoon de otros paises para la planta y el morro. El largo sale 16,09 m sin imponerlo (oficial, 15,96).
Marcas del Ala 11 (Moron) como en el 11-14 y el 11-20: 11-41 en el costado, C.16-41, toro, emblema y Cruz de San Andres en la deriva; escarapelas de 37 cm en los
costados, encima del ala izquierda y debajo de la derecha.
Armamento: tres depositos de 1.000 litros, cuatro Meteor en las esquinas del fuselaje y dos IRIS-T.
Aproximado: secciones de la panza, interior de la toma y de las toberas, posicion de los Meteor traseros, deposito central, emblemas simplificados y paneles pequeños.
"""
import math, os, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import shipgen as sg

M, MORRO, Z0 = 15.70, -105.1, 52.0            # unidades por metro, posicion de la punta del morro y altura
BODY, TAIL = "bone_BODY", "bone_TAIL"
FINA = sg.FONT.replace("-Bold", "")              # letra normal para matriculas (si no esta, se usa la negrita)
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
    S.faces[-1]["bone_name"] = bone or BODY

# ----------------------------------------------------------------------------- piezas basicas (las mismas que en el EF-18)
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
def cuerpo(S, E, N, kind, nom, bone=None, tapa0=None, tapa1=None, kinds=None, media=False):
    """Piel entre secciones, repartida en cuatro dibujos (izquierda, arriba, derecha y abajo) para que la textura no se estire."""
    R = [anillo(e, N) for e in E]; q = N // 4; h = N // 8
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

# ----------------------------------------------------------------------------- formas (metros)
# Medidas de nueve fotos (11-14, 14-03, 11-20, 11-08, 11-27... y dos Typhoon de otros paises) con las camaras ajustadas a la vez: unos 3 cm de error.
# Contraste: el largo sale 16,09 m sin imponerlo (oficial 15,96) y la plantilla del juego tiene las toberas y las barquillas en los mismos sitios.
def aplana(x, a, b): return max(0.0, min(1.0, (x - a) / (b - a)))
def interp(T, s, k):
    for a, b in zip(T, T[1:]):
        if s <= b[0]: return a[k] + (b[k] - a[k]) * aplana(s, a[0], b[0])
    return T[-1][k]
def lomo_en(a, zc, n, w, z):
    """Techo de una seccion de semiancho a para que a la altura z mida w de semiancho."""
    return zc + (z - zc) / (1 - min(.995, w / a) ** n) ** (1 / n)
# borde de la cabina (s, semiancho, altura) y techo del cristal (s, altura): parabrisas en punta delante; el cristal acaba a 6,04 m
CAB_BORDE = [(2.26, .02, .755), (2.42, .19, .775), (2.62, .31, .79), (2.90, .40, .808), (3.30, .455, .82), (3.62, .478, .825), (4.10, .485, .835), (4.60, .47, .865), (5.10, .405, .94), (5.50, .30, 1.01), (5.85, .155, 1.085), (6.04, .02, 1.15)]
CAB_TECHO = [(2.26, .765), (2.42, .85), (2.62, .95), (2.90, 1.085), (3.30, 1.27), (3.54, 1.375), (3.87, 1.45), (4.20, 1.478), (4.60, 1.455), (5.10, 1.375), (5.50, 1.295), (5.85, 1.21), (6.04, 1.16)]
PARABRISAS, VIDRIO = 3.54, 6.04                  # arco del parabrisas y final del cristal
RADOMO = 2.11                                    # junta del radomo
# morro: la punta queda baja; a 2,11 m el fuselaje va de -0,31 a +0,69 y es casi redondo
NARIZ = [(0, 0, .014, .014, -.014, 0, 2, -1, 2), (.05, 0, .036, .040, -.030, .004, 2, -1, 2), (.18, 0, .085, .098, -.068, .014, 2, -1, 2), (.35, 0, .137, .166, -.107, .03, 2, -1, 2), (.60, 0, .206, .250, -.160, .046, 2, -1, 2), (.85, 0, .268, .336, -.197, .07, 2, -1, 2),
         (1.2, 0, .342, .44, -.242, .10, 2, -1, 2), (1.6, 0, .422, .56, -.282, .14, 2, -1, 2), (2.11, 0, .490, .690, -.298, .195, 2, -1, 2)]
CUELLO = [(2.26, .507, .20), (2.42, .52, .205), (2.62, .538, .21), (2.90, .567, .22), (3.30, .602, .225), (3.62, .628, .225), (4.10, .668, .215), (4.60, .715, .19), (5.10, .775, .11), (5.50, .845, 0), (5.85, .915, -.13), (6.04, .95, -.18)]   # (s, semiancho, altura del ancho maximo)
PANZA = [(2.26, -.302), (2.9, -.297), (3.3, -.29), (3.62, -.28), (4.1, -.268), (4.6, -.262), (5.1, -.268), (5.5, -.285), (5.85, -.30), (6.04, -.32)]
FUS_E = NARIZ + [(s, 0, a, max(.72, lomo_en(a, zc, 2.1, interp(CAB_BORDE, s, 1), interp(CAB_BORDE, s, 2))), interp(PANZA, s, 1), zc, 2.1 + 1.0 * aplana(s, 4.6, 6.04), -1, 2.1 - .1 * aplana(s, 5, 6)) for s, a, zc in CUELLO] + [
         (6.5, 0, 1.025, 1.112, -.82, -.24, 3.6, -1, 2.0), (7.0, 0, 1.085, 1.058, -.94, -.25, 4.4, -1, 2.05), (7.6, 0, 1.13, 1.01, -.965, -.24, 4.8, -1, 2.15), (8.4, 0, 1.165, .955, -.965, -.20, 4.8, -1, 2.3), (9.4, 0, 1.19, .892, -.955, -.14, 4.6, -1, 2.5), (10.4, 0, 1.19, .835, -.93, -.10, 4.2, -1, 2.6),
         (11.2, 0, 1.175, .80, -.75, -.06, 3.4, -1, 2.6), (11.9, 0, 1.13, .768, -.50, 0, 2.8, -1, 2.6), (12.4, 0, .99, .748, -.30, .06, 2.5, -1, 2.5), (12.9, 0, .73, .732, -.15, .12, 2.3, -1, 2.3), (13.4, 0, .48, .715, -.03, .19, 2.2, -1, 2.1), (13.9, 0, .33, .70, .07, .28, 2.1, -1, 2.1), (14.4, 0, .25, .68, .15, .37, 2, -1, 2.3), (14.74, 0, .20, .64, .24, .43, 2, -1, 2.4)]
FUS_S = suave(FUS_E, .30)
CABINA = [(s, ancho(FUS_S, s, z) + .004 if 2.3 < s < 6.0 else w, interp(CAB_TECHO, s, 1), z) for s, w, z in CAB_BORDE]
# gondolas de los motores: dos tubos muy juntos que asoman por abajo y por detras
GONDOLA = lambda sx: [(10.2, sx * .56, .50, .25, -.945, -.35, 4.0, -1, 2.6), (11.2, sx * .54, .60, .55, -.91, -.22, 3.2, -1, 2.5), (11.9, sx * .53, .605, .59, -.83, -.14, 2.8, -1, 2.4), (12.5, sx * .532, .57, .535, -.75, -.12, 2.5, -1, 2.3), (13.0, sx * .535, .525, .455, -.675, -.11, 2.25, -1, 2.15), (13.47, sx * .535, .487, .395, -.607, -.105, 2.05, -1, 2.05)]
TOBERA = (.53, -.095)                            # eje de cada tobera (x, h)
# toma de aire: caja bajo el morro; la placa de arriba sale en punta hacia delante y el labio de abajo queda atras, curvado en "sonrisa"
# (s, semiancho arriba, semiancho abajo, altura de la esquina de arriba, idem abajo, cuanto baja el centro del fondo)
CAJA = [(4.83, .808, .842, -.215, -.780, .205), (5.3, .85, .872, -.22, -.79, .195), (5.8, .905, .90, -.25, -.80, .18), (6.4, .97, .93, -.29, -.805, .165), (7.2, 1.0, .95, -.29, -.80, .16)]
ARCO_T = .10                                     # la placa de arriba tambien va curvada: el centro queda 10 cm mas bajo
PLACA = ((4.105, .71, -.205, -.232), (4.83, .808, -.215, -.300))     # placa separadora en cuña: (s, semiancho, esquina por arriba, esquina por abajo)
def caja_anillo(s, g=0.0, ds=0.0, n=8, techo=None):
    """Contorno de la caja de la toma en s, desde la esquina de arriba a la izquierda, bajando por el costado y por el fondo hasta la derecha, y vuelta por el techo; g = cuanto se mete hacia dentro."""
    at, ab, ht, hb, c = [interp(CAJA, s, k) for k in range(1, 6)]; at -= g; ab -= g; ht = ht - g if techo is None else techo; hb += g; r = .05
    L = [(at, ht), (at + (ab - at) * .5, (ht + hb) / 2), (ab, hb + r)]
    L += [(ab * x, hb - c * (1 - x * x)) for x in [.965 - 1.93 * k / n for k in range(n + 1)]]
    L += [(-ab, hb + r), (-(at + (ab - at) * .5), (ht + hb) / 2), (-at, ht)] + [(at * x, ht - ARCO_T * (1 - x * x)) for x in (-.66, -.33, 0, .33, .66)]
    return [(x, s + ds + (-.075 * (1 - (x / ab) ** 2) if h < hb + r * .5 and s < 4.9 else 0), h) for x, h in L]
# ala en delta con 53 grados de flecha; junto al fuselaje el borde de ataque va 12 cm mas adelante que el slat
SLAT0 = 1.88
def borde(x): return (5.905 + 1.33 * (x - 1.04) if x < SLAT0 else 7.145 + 1.322 * (x - SLAT0)), 13.105 - .063 * (x - 1.2)
def charnela(x): return 12.33 - .045 * (x - 1.2)          # charnela de los flaperones, casi recta
ALA = lambda x: -.455 + .020 * (x - 1.04)        # plano medio del ala
PUNTA = 5.18                                     # media envergadura del ala sin barquilla
POD = ((5.305, 10.935, -.362), (5.345, 13.363, -.222), .145)      # barquilla: punta, cola y radio
CANARD = ((.44, 2.33, 3.77, .15), (.98, 2.86, 3.90, .05), (1.44, 3.29, 4.005, -.06), (1.895, 3.72, 4.11, -.165))     # (x, ataque, salida, h)
# deriva: borde de ataque a 54 grados, borde de salida tambien en flecha y remate curvo
FIN_A = lambda h: 11.77 + (h - 1.09) * 1.405        # borde de ataque
FIN_S = lambda h: 14.62 + (h - .685) * .4845        # borde de salida del timon
FIN_C = lambda h: 13.86 + (h - .75) * .6228         # charnela del timon
FIN_T = 3.04                                     # final del timon
REMATE = [(3.04, 14.51, 15.84, .085), (3.17, 14.675, 15.88, .08), (3.28, 14.80, 15.92, .075), (3.38, 14.93, 15.955, .07), (3.44, 15.04, 15.965, .06), (3.50, 15.20, 15.73, .045), (3.532, 15.40, 15.60, .02)]     # (h, ataque, salida, grueso)
GRUESO_FIN = lambda h: .22 - .135 * aplana(h, .7, 3.04)
CARENAS = ((2.15, 9.40, 12.55, .11, .30), (3.71, 10.73, 12.62, .085, .22))       # carenas de los flaperones bajo el ala: (x, s0, s1, semiancho, cuanto cuelgan)
TANQUE = (2.50, 6.66, 5.05, .285, -1.045)         # deposito bajo el ala: (x, punta, largo, radio, altura)

def gw(f, perfil=PERFIL):
    """Grueso relativo del perfil en la fraccion de cuerda f."""
    for (f0, g0), (f1, g1) in zip(perfil, perfil[1:]):
        if f <= f1: return g0 + (g1 - g0) * (f - f0) / max(1e-9, f1 - f0)
    return perfil[-1][1]
def corte(E, s):
    """Seccion interpolada en s (lineal entre las dadas)."""
    i = max(0, min(len(E) - 2, sum(e[0] <= s for e in E) - 1)); u = max(0, min(1, (s - E[i][0]) / (E[i + 1][0] - E[i][0]))); return tuple(p + (q - p) * u for p, q in zip(E[i], E[i + 1]))
# ----------------------------------------------------------------------------- ala: perfil con curvatura, borde de ataque algo caido y torsion de 2 grados hacia la punta
CURVA, TORSION, CAIDA = .016, math.radians(2.2), .022
def media(x, s):
    a, b = borde(x); c = b - a; f = max(0, min(1, (s - a) / c)); u = max(0, (x - 1.04) / (PUNTA - 1.04))
    return ALA(x) + CURVA * c * 4 * f * (1 - f) * (1 - .4 * u) - math.tan(TORSION) * u * c * (.5 - f) - CAIDA * u * c * max(0, 1 - f / .15) ** 2
def grueso(x): a, b = borde(x); return (.050 - .012 * (x - 1.04) / (PUNTA - 1.04)) * (b - a)
def piel_ala(x, s, lado):
    """Altura de la piel del ala (lado 1 arriba, -1 abajo) a x metros del eje."""
    a, b = borde(x); return media(x, s) + lado * gw(max(0, min(1, (s - a) / (b - a)))) * grueso(x)
FALA = (0, .012, .04, .09, .16, .26, .38, .50, .62, .74, .84, .93, 1.0)
def ala(S, sx):
    """Una sola piel, sin rendijas: slats y flaperones van con su junta pintada. El escalon del borde de ataque esta en SLAT0."""
    for nom, xs in (("raiz", (.80, 1.04, 1.45, SLAT0 - 1e-6)), ("ala", (SLAT0, 2.5, 3.2, 3.9, 4.6, PUNTA))):
        for lado, kind in ((1, "ala"), (-1, "ala_inf")):
            L = []
            for x in xs: a, b = borde(x); L.append([(sx * x, a + (b - a) * f, piel_ala(x, a + (b - a) * f, lado)) for f in FALA])
            for i in range(len(xs) - 1):
                xm = (xs[i] + xs[i + 1]) / 2
                for k in range(len(FALA) - 1): cara(S, [L[i][k], L[i][k + 1], L[i + 1][k + 1], L[i + 1][k]], kind, (sx * xm, sum(borde(xm)) / 2, ALA(xm) - lado), "%s_%d_%d" % (nom, sx, lado), BODY)
        for x, e in ((xs[-1], -1),) if nom == "raiz" else ((xs[0], 1), (xs[-1], -1)):
            a, b = borde(x); P = [(sx * x, a + (b - a) * f, piel_ala(x, a + (b - a) * f, 1)) for f in FALA] + [(sx * x, a + (b - a) * f, piel_ala(x, a + (b - a) * f, -1)) for f in FALA][::-1]
            cara(S, P, "ala_inf", (sx * (x + e), (a + b) / 2, ALA(x)), None, BODY)
        x0, x1 = xs[0], xs[-1]
        for a, b in zip(xs, xs[1:]): P = [(sx * a, borde(a)[1], piel_ala(a, 99, 1)), (sx * b, borde(b)[1], piel_ala(b, 99, 1)), (sx * b, borde(b)[1], piel_ala(b, 99, -1)), (sx * a, borde(a)[1], piel_ala(a, 99, -1))]; cara(S, P, "ala_inf", (sx * a, 9, ALA(a)), None, BODY)
    # carenado de la raiz: morro redondeado delante del borde de ataque y cola que acaba junto a la tobera
    cuerpo(S, suave([(5.60, sx * .885, .012, -.345, -.375, -.36, 2, -1, 2), (5.72, sx * .915, .062, -.295, -.43, -.36, 2, -1, 2), (5.95, sx * .955, .115, -.235, -.50, -.367, 2, -1, 2), (6.4, sx * .99, .165, -.205, -.565, -.385, 2, -1, 2), (7.1, sx * 1.04, .175, -.205, -.585, -.395, 2, -1, 2), (8.2, sx * 1.07, .14, -.26, -.57, -.41, 2, -1, 2), (9.2, sx * 1.08, .06, -.33, -.50, -.41, 2, -1, 2)], .35), 14, "gris", "delantal_%d" % sx, BODY, media=True)
    cuerpo(S, suave([(11.6, sx * 1.05, .06, -.36, -.46, -.41, 2, -1, 2), (12.3, sx * 1.07, .155, -.25, -.52, -.39, 2.2, -1, 2.2), (13.0, sx * 1.06, .165, -.21, -.52, -.36, 2.2, -1, 2.2), (13.45, sx * 1.045, .12, -.215, -.45, -.33, 2, -1, 2), (13.70, sx * 1.035, .06, -.25, -.375, -.31, 2, -1, 2), (13.77, sx * 1.03, .012, -.29, -.31, -.30, 2, -1, 2)], .3), 12, "gris", "coda_%d" % sx, BODY, media=True)
    # carenas de los flaperones: husos con la frente plana
    for x, s0, s1, a, d in CARENAS:
        z = lambda s: piel_ala(x, s, -1); T = [(s0, .25, .35), (s0 + .10, .8, .75), (s0 + .45, 1, 1), (s0 + (s1 - s0) * .62, .95, .95), (s1 - .45, .62, .62), (s1, .10, .22)]
        cuerpo(S, [(s, sx * x, a * k, z(s) + .008, min(z(s) - .03, z(s) - d * q + .10 * (1 - q)), z(s) - .02, 2.6, -1, 2.6) for s, k, q in T], 10, "ala_inf", "carena_%d_%d" % (sx, int(x)), BODY, "oscuro", None, media=True)

def barquilla(S, sx):
    """Barquilla de guerra electronica de la punta: radomo delantero, cuerpo, bultos de antenas, ventana del aviso de misiles y cola
    redondeada (izquierda) o lanzador del señuelo remolcado (derecha)."""
    A, B, r = POD; L = B[1] - A[1]; P = lambda s, dx=0, dh=0: (sx * (A[0] + (B[0] - A[0]) * s / L + dx), A[1] + s, A[2] + (B[2] - A[2]) * s / L + dh)
    T = [(0, .012), (.05, .05), (.13, .088), (.26, .122), (.42, r), (L - .30, r), (L - .16, .135)] + ([(L - .05, .10), (L, .04)] if sx > 0 else [(L, .125)])
    for (s0, r0), (s1, r1) in zip(T, T[1:]): tubo(S, P(s0), P(s1), r0, "radomo" if s1 <= .43 or (sx > 0 and s0 > L - .2) else "gris", 14, BODY, r1, tapas=False, chart="pod_%d_%d" % (sx, s0 > 1) if s0 == .42 else None)
    if sx > 0: cara(S, [P(L, .04 * math.cos(w), .04 * math.sin(w)) for w in np.linspace(0, 2 * math.pi, 14, endpoint=False)], "radomo", P(1), None, BODY)
    else: cara(S, [P(L, .125 * math.cos(w), .125 * math.sin(w)) for w in np.linspace(0, 2 * math.pi, 14, endpoint=False)], "motor", P(1), None, BODY)
    for s in (.62, 1.98): tubo(S, P(s, .06, .115), P(s + .22, .06, .115), .045, "claro", 8, BODY, .045)
    tubo(S, P(1.18, .115, .01), P(1.42, .115, .01), .055, "optica", 10, BODY, .04)
    s0, s1 = borde(PUNTA)[0] + .06, borde(PUNTA)[1]
    chapa(S, [(sx * (PUNTA - .03), s0, media(PUNTA, s0)), (sx * (A[0] - .05), s0 + .1, media(PUNTA, s0) + .01), (sx * (A[0] - .05), s1, media(PUNTA, s1)), (sx * (PUNTA - .03), s1, media(PUNTA, s1))], .06, (0, 0, 1), "gris", BODY)

# ----------------------------------------------------------------------------- armamento y depositos: tres depositos, cuatro Meteor y dos IRIS-T
def soporte(S, x, P, g, kind="gris"):
    """Soporte de perfil afilado: P = contorno (s, h) con el borde de ataque primero y el de salida al final, de arriba abajo."""
    (a0, h0), (a1, h1), (b1, k1), (b0, k0) = P; F = ((0, 0), (.10, .8), (.35, 1), (.75, .8), (1, .1))
    for e in (1, -1):
        L = [[(x + e * g / 2 * q, a + (b - a) * f, h + (k - h) * f) for f, q in F] for a, h, b, k in ((a0, h0, b0, k0), (a1, h1, b1, k1))]
        for i in range(len(F) - 1): cara(S, [L[0][i], L[0][i + 1], L[1][i + 1], L[1][i]], kind, (x - e, (a0 + b0) / 2, h0), None, BODY)
PERFIL_DEP = ((0, .02), (.03, .27), (.08, .52), (.16, .78), (.27, .96), (.38, 1), (.66, 1), (.80, .90), (.92, .66), (1, .40))
def deposito(S, x, s0, L, R, h, nom):
    """Deposito de 1.000 litros: morro ojival, cuerpo cilindrico, cola en cono y dos aletas horizontales."""
    cuerpo(S, [(s0 + f * L, x, R * r, h + R * r, h - R * r, h, 2) for f, r in PERFIL_DEP], 20, "deposito", nom, BODY, media=True)
    cara(S, [(x + R * .40 * math.cos(w), s0 + L, h + R * .40 * math.sin(w)) for w in np.linspace(0, 2 * math.pi, 20, endpoint=False)], "oscuro", (x, s0, h), None, BODY)
    for e in (1, -1): chapa(S, [(x + e * R * .5, s0 + L - .95, h), (x + e * (R + .23), s0 + L - .28, h - .03), (x + e * (R + .23), s0 + L + .10, h - .03), (x + e * R * .3, s0 + L - .02, h)], .025, (0, 0, 1), "deposito", BODY)
def aletas4(S, x, s0, cuerda, envergadura, r, h, kind, giro=math.pi / 4, flecha=.6):
    for k in range(4):
        w = giro + k * math.pi / 2; c, d = math.cos(w), math.sin(w); n = (-d, 0, c)
        P = [(x + r * c, s0, h + r * d), (x + (r + envergadura) * c, s0 + cuerda * flecha, h + (r + envergadura) * d), (x + (r + envergadura) * c, s0 + cuerda, h + (r + envergadura) * d), (x + r * c, s0 + cuerda, h + r * d)]
        chapa(S, P, .008, n, kind, BODY)
def iris_t(S, x, s0, h):
    """IRIS-T: 2,94 m y 127 mm; cupula de cristal, aletas largas y estrechas detras y pequeñas guias delante."""
    r = .0635; P = [(0, .005, "cupula"), (.07, .055, "misil"), (.16, r, "misil"), (.55, r, "banda0"), (.62, r, "misil"), (1.30, r, "banda1"), (1.37, r, "misil"), (2.94, r, "oscuro")]
    for (a, r0, k), (b, r1, _) in zip(P, P[1:]): tubo(S, (x, s0 + a, h), (x, s0 + b, h), r0, k, 10, BODY, r1, tapas=False)
    tubo(S, (x, s0 + 2.94, h), (x, s0 + 2.942, h), r, "oscuro", 10, BODY, .01, tapas=False)
    aletas4(S, x, s0 + 2.45, .45, .165, r, h, "misil", flecha=.75); aletas4(S, x, s0 + .30, .35, .035, r, h, "misil", flecha=.9)
def meteor(S, x, s0, h):
    """Meteor: 3,65 m y 178 mm; radomo ojival, cuerpo con dos tomas del estatorreactor debajo, cuatro aletas pequeñas detras."""
    r = .089; P = [(0, .006, "misil"), (.18, .05, "misil"), (.45, .082, "misil"), (.70, r, "misil"), (1.0, r, "banda0"), (1.06, r, "misil"), (3.55, r, "misil"), (3.65, .07, "oscuro")]
    for (a, r0, k), (b, r1, _) in zip(P, P[1:]): tubo(S, (x, s0 + a, h), (x, s0 + b, h), r0, k, 10, BODY, r1, tapas=False)
    tubo(S, (x, s0 + 3.65, h), (x, s0 + 3.652, h), .07, "oscuro", 10, BODY, .01, tapas=False)
    for e in (1, -1):                                                                     # tomas del estatorreactor, abajo a los lados
        c, d = math.cos(-math.pi / 2 + e * .75), math.sin(-math.pi / 2 + e * .75)
        p0 = (x + (r + .02) * c, s0 + 2.05, h + (r + .02) * d); p1 = (x + (r + .04) * c, s0 + 2.55, h + (r + .04) * d)
        tubo(S, p0, (p0[0], p0[1] + .01, p0[2]), .035, "motor", 8, BODY, .045); tubo(S, (p0[0], p0[1] + .01, p0[2]), p1, .045, "misil", 8, BODY, .045); tubo(S, p1, (x + r * .5 * c, s0 + 2.95, h + r * .5 * d), .045, "misil", 8, BODY, .02)
    aletas4(S, x, s0 + 3.28, .30, .085, r, h, "misil", flecha=.6)
def armas(S):
    X, s0, L, R, h = TANQUE
    for sx in (1, -1):
        z = lambda s, x: piel_ala(x, s, -1) + .03
        soporte(S, sx * X, [(8.45, z(8.6, X)), (8.05, h + R * .93), (11.0, h + R * .9), (11.55, z(11.5, X))], .13); deposito(S, sx * X, s0, L, R, h, "dep_%d" % sx)
        x = 4.47; hm = -.72                                                         # IRIS-T en el soporte exterior, con su rail
        soporte(S, sx * x, [(10.95, z(11.0, x)), (10.55, hm + .15), (12.30, hm + .15), (12.55, z(12.5, x))], .10)
        cuerpo(S, [(9.98, sx * x, .02, hm + .15, hm + .09, hm + .12, 3), (10.12, sx * x, .04, hm + .175, hm + .068, hm + .12, 3), (12.45, sx * x, .04, hm + .175, hm + .068, hm + .12, 3), (12.62, sx * x, .02, hm + .15, hm + .09, hm + .12, 3)], 8, "gris", "rail_%d" % sx, BODY, "gris", "gris", media=True)
        iris_t(S, sx * x, 9.45, hm)
        meteor(S, sx * .93, 4.56, -.865); meteor(S, sx * .93, 9.92, -.86)            # Meteor semiencastrados en las esquinas del fuselaje
    hb = corte(FUS_S, 9)[4]; hc = hb - .10 - R
    soporte(S, 0, [(8.35, hb + .04), (8.15, hc + R * .93), (10.9, hc + R * .93), (11.1, hb + .04)], .14); deposito(S, 0, 6.95, L, R, hc, "dep_0")   # deposito central

# ----------------------------------------------------------------------------- toberas del EJ200
def tobera(S, sx):
    """Anillo de losetas claras, carcasa de titanio, aro y doce petalos anchos que se estrechan hacia la salida, con los huecos oscuros entre ellos."""
    x, h = sx * TOBERA[0], TOBERA[1]; N = 12; T = lambda s0, r0, s1, r1, k, ch=None, n=24: tubo(S, (x, s0, h), (x, s1, h), r0, k, n, BODY, r1, tapas=False, chart=ch)
    cuerpo(S, suave(GONDOLA(sx), .45), 20, "gris", "gond_%d" % sx, BODY, kinds={"b": "panza", "s": "lomo"})
    T(13.46, .497, 13.68, .488, "loseta", "loseta_%d" % sx); T(13.68, .480, 14.19, .463, "tobera0", "casco_%d" % sx); T(14.19, .470, 14.275, .462, "aro"); T(14.275, .462, 14.28, .43, "tobera3")
    T(14.27, .436, 14.81, .362, "tobera3")                                            # fondo de los huecos
    P = lambda s, r, w: (x + r * math.cos(w), s, h + r * math.sin(w))
    for k in range(N):
        w = 2 * math.pi * (k + .5) / N; a, b = .47 * 2 * math.pi / N, .30 * 2 * math.pi / N
        for d0, d1 in ((-1, 0), (0, 1)):                                              # cada petalo, doblado por el centro para que siga el circulo
            cara(S, [P(14.285, .456, w + a * d0), P(14.285, .456, w + a * d1), P(14.79, .388, w + b * d1), P(14.79, .388, w + b * d0)], "tobera1", (x, 14.5, h), "pet%d_%d" % (sx, k), BODY)
        cara(S, [P(14.79, .388, w - b), P(14.79, .388, w + b), P(14.81, .372, w + b), P(14.81, .372, w - b)], "tobera3", (x, 14.5, h), None, BODY)
        for e in (1, -1): cara(S, [P(14.285, .456, w + e * a), P(14.79, .388, w + e * b), P(14.79, .364, w + e * b), P(14.285, .434, w + e * a)], "tobera3", P(14.5, .40, w), None, BODY)
    R = [(14.84, .385), (14.81, .362), (14.50, .315), (14.20, .345), (13.95, .345)]
    T(14.79, .372, 14.84, .385, "tobera3")
    for (s0, r0), (s1, r1), k in zip(R, R[1:], ("tobera3", "tobera2", "tobera2", "quemador")):         # interior: se ve desde dentro
        for q in range(24):
            w0, w1 = 2 * math.pi * q / 24, 2 * math.pi * (q + 1) / 24; m = (w0 + w1) / 2
            cara(S, [P(s0, r0, w0), P(s0, r0, w1), P(s1, r1, w1), P(s1, r1, w0)], k, P((s0 + s1) / 2, 1.2, m), "tob%d_%s" % (sx, k), BODY)
    cara(S, [P(13.95, .345, 2 * math.pi * q / 24) for q in range(24)], "tobera3", (x, 13, h), None, BODY)
    T(13.95, .10, 14.08, .10, "quemador", None, 10); T(14.08, .10, 14.16, .02, "quemador", None, 10)
    for k in range(3): w = 2 * math.pi * k / 3 + .5; tubo(S, (x, 14.0, h), P(14.02, .33, w), .02, "quemador", 5, BODY)

def toma(S):
    """Toma de aire: caja con la placa separadora en punta, labio fino, tabique central y dos conductos que se oscurecen hacia dentro."""
    N = 8; SS = (4.83, 5.1, 5.45, 5.9, 6.4, 7.0); R = [caja_anillo(s, n=N) for s in SS]; m = len(R[0]); nl = 3 + N + 1 + 3      # nl = puntos de costado, fondo y costado; el resto es el techo
    for A, B, s0, s1 in zip(R, R[1:], SS, SS[1:]):
        for k in range(m):
            j = (k + 1) % m
            z = "i" if k < 2 else "b" if k < 2 + N + 2 else "d" if k < nl - 1 else "t"
            if z == "t" and s0 > 5.6: continue                                            # el techo queda dentro del fuselaje
            cara(S, [A[k], A[j], B[j], B[k]], {"b": "panza", "t": "oscuro"}.get(z, "gris"), (0, (s0 + s1) / 2, -.6), "toma_" + z, BODY)
    # labio: canto claro y vuelta hacia dentro; la boca por dentro
    g = .03; A = R[0]; B = caja_anillo(4.83, g, n=N, techo=-.302); C = [caja_anillo(s, g + d, n=N, techo=-.31 - d) for s, d in ((5.25, .01), (5.65, .07), (6.1, .12))]
    B = [(x, s - .012, h) for x, s, h in B]; C[0] = [(x, s, h) for x, s, h in C[0]]
    for k in range(m):
        j = (k + 1) % m
        if k < nl - 1: cara(S, [A[k], A[j], B[j], B[k]], "labio", (0, 6, -.6), None, BODY)
        for P, Q_, kk, q in ((B, C[0], "conducto", 0), (C[0], C[1], "conducto2", 1), (C[1], C[2], "negro", 2)):
            M_ = [sum(v) / 4 for v in zip(P[k], P[j], Q_[j], Q_[k])]; cara(S, [P[k], P[j], Q_[j], Q_[k]], kk, (M_[0] * 3, M_[1], -.6 + (M_[2] + .6) * 4), "boca%d_%d" % (q, 0 if k < 2 else 1 if k < 2 + N + 2 else 2 if k < nl - 1 else 3), BODY)
    cara(S, C[2], "negro", (0, 9, -.6), None, BODY)
    # placa separadora: sigue el arco del techo; por debajo es el techo de la boca y por encima queda el hueco del desviador
    X = (-1, -.66, -.33, 0, .33, .66, 1); (s0, a0, h0, g0), (s1, a1, h1, g1) = PLACA
    F = lambda x, s, a, h, d=0: (x * a, s, h - ARCO_T * (1 - x * x) + d)
    for x0, x1 in zip(X, X[1:]):
        for sa, sb in ((0, .5), (.5, 1)):
            for ha, hb, kind, zz in ((h0, h1, "gris", "a"), (g0, g1, "labio", "b")):
                p = [(s0 + (s1 - s0) * v, a0 + (a1 - a0) * v, ha + (hb - ha) * v) for v in (sa, sb)]
                cara(S, [F(x0, *p[0]), F(x1, *p[0]), F(x1, *p[1]), F(x0, *p[1])], kind, ((x0 + x1) / 2 * a0, 4.4, -.31 + (-9 if zz == "a" else 9)), "placa_" + zz, BODY)
        cara(S, [F(x0, s0, a0, h0), F(x1, s0, a0, h0), F(x1, s0, a0, g0), F(x0, s0, a0, g0)], "claro", ((x0 + x1) / 2 * a0, 5, -.3), None, BODY)
    for sx in (1, -1): cara(S, [(sx * a0, s0, h0), (sx * a1, s1, h1), (sx * a1, s1, g1), (sx * a0, s0, g0)], "gris", (0, 4.4, -.3), "placa_c%d" % sx, BODY)
    # desviador: cuña oscura entre la placa y el fuselaje, y codos que suben desde la esquina de la caja hasta el costado
    for sx in (1, -1): cara(S, [(0, 4.55, -.24), (sx * .50, 5.0, -.16), (sx * .50, 5.0, -.36), (0, 4.55, -.36)], "oscuro", (0, 6, -.3), None, BODY)
    for sx in (1, -1):
        P = lambda s: (sx * interp(CAJA, s, 1), s, interp(CAJA, s, 3)); f = lambda s, h: (sx * (ancho(FUS_S, s, h) - .02), s, h)
        T = [(P(4.80), P(4.80)), (P(4.97), tuple((a + b) / 2 for a, b in zip(P(4.80), f(5.14, -.13)))), (P(5.14), f(5.14, -.13)), (P(5.35), f(5.35, -.02)), (P(5.6), f(5.6, .05)), (P(5.85), f(5.85, .03)), (P(6.1), f(6.1, -.08))]
        for (a, b), (c, d) in zip(T, T[1:]):
            curva = lambda p, q: tuple((v + w) / 2 - (sx * .03, 0, .03)[k] * min(1, math.dist(p, q) / .15) for k, (v, w) in enumerate(zip(p, q))); m, n = curva(a, b), curva(c, d)      # algo concavo
            for A_, B_, C_, D_ in ((a, c, n, m), (m, n, d, b)): cara(S, [A_, B_, C_, D_], "gris", (0, 5.4, -1.2), "codo_%d" % sx, BODY)
        b0, b1 = T[0][1], T[2][1]; cara(S, [b0, b1, (b1[0], b1[1], -.34), (b0[0], b0[1], -.24)], "oscuro", (sx * 3, 6, -.2), None, BODY); cara(S, [b1, (sx * .50, 5.0, -.12), (sx * .50, 5.0, -.36), (b1[0], b1[1], -.34)], "oscuro", (0, 7, -.3), None, BODY)
    # tabique central: cuña vertical, con el canto de ataque muy inclinado
    for e in (1, -1):
        L = [(0, 4.42, -.335), (0, 4.74, -.955)]; M_ = [(e * .055, 4.75, -.37), (e * .055, 4.95, -.965)]; K = [(e * .06, 6.05, -.37), (e * .06, 6.05, -.95)]
        cara(S, [L[0], M_[0], M_[1], L[1]], "separador", (-e, 5, -.6), None, BODY); cara(S, [M_[0], K[0], K[1], M_[1]], "conducto2", (-e, 5.5, -.6), None, BODY)

def cupula(S):
    C = suave(CABINA, .17); K = 18
    def anillo_c(e, g=0.0): s, a, t, z = e; return [((a + g) * math.copysign(abs(math.cos(w)) ** .86, math.cos(w)), s, z + (t - z + g) * math.sin(w) ** .90) for w in (math.pi * k / K for k in range(K + 1))]
    R = [anillo_c(e) for e in C]
    for A, B, e in zip(R, R[1:], C):
        for k in range(K): cara(S, [A[k], A[k + 1], B[k + 1], B[k]], "cristal", (0, e[0], .75), "cab_" + ("i" if k < 6 else "s:0" if k < 12 else "d"), BODY)
    def inclinado(d, g):
        """Arco del parabrisas: arriba esta en 3,54 m y por los lados baja hacia atras, hasta 3,72."""
        return [anillo_c(corte(C, PARABRISAS + d + .18 * (1 - math.sin(math.pi * k / K))), g)[k] for k in range(K + 1)]
    A, B, A0, B0 = [inclinado(d, g) for d, g in ((-.04, .016), (.04, .016), (-.04, 0), (.04, 0))]
    for k in range(K):
        for P, o in (([A[k], A[k + 1], B[k + 1], B[k]], (0, PARABRISAS, .8)), ([A0[k], A0[k + 1], A[k + 1], A[k]], (0, 5, .8)), ([B0[k], B0[k + 1], B[k + 1], B[k]], (0, 2.5, .8))): cara(S, P, "marco", o, "arco%d" % (k // 6), BODY)
    for sx in (1, -1):                                                                 # junta del cristal con la chapa
        L = [(sx * (a + .004), s, z + .004) for s, a, t, z in C]
        for p, q in zip(L, L[1:]): tubo(S, p, q, .014, "marco", 4, BODY, None, False)

def build():
    S = sg.Ship()
    cuerpo(S, FUS_S, 32, "gris", "fus", BODY, None, "gris", kinds={"s": "lomo", "b": "panza"})
    cupula(S); toma(S)
    # sensor infrarrojo PIRATE a la izquierda del parabrisas y carenado de la pertiga de repostaje a la derecha
    x, h = .20, .695; tubo(S, (x, 2.04, h), (x, 2.055, h + .003), .03, "optica", 12, BODY, .05); tubo(S, (x, 2.055, h + .003), (x, 2.12, h + .012), .05, "optica", 12, BODY, .066, tapas=False)
    tubo(S, (x, 2.12, h + .012), (x, 2.14, h + .012), .078, "marco", 12, BODY, .078); tubo(S, (x, 2.14, h + .012), (x + .02, 2.60, h + .08), .076, "gris", 12, BODY, .03)
    L = [(s, -(ancho(FUS_S, s, .56) - .035), .56) for s in (2.36, 2.6, 2.95, 3.25, 3.45)]
    for (s0, x0, z0), (s1, x1, z1), (r0, r1) in zip(L, L[1:], ((.01, .06), (.06, .078), (.078, .07), (.07, .01))): tubo(S, (x0, s0, z0), (x1, s1, z1), r0, "gris", 12, BODY, r1, tapas=False)
    for sx in (1, -1):
        # sondas de datos de aire alrededor de la junta del radomo
        for w, s in ((-38, 2.20), (-66, 2.30)):
            w = math.radians(w); e = corte(FUS_S, s); x, z = e[2] * math.cos(w), e[5] + (e[5] - e[4]) * math.sin(w); n = (sx * math.cos(w), 0, math.sin(w))
            chapa(S, [(sx * x + n[0] * d, a, z + n[2] * d) for a, d in ((s, -.02), (s - .10, .10), (s - .02, .10), (s + .10, -.02))], .018, (-n[2], 0, n[0]), "oscuro", BODY)
        # aletas de los costados, bajo la cabina
        h = .325; r = lambda s: ancho(FUS_S, s, h) - .03
        chapa(S, [(sx * r(4.41), 4.41, h - .01), (sx * (r(4.60) + .28), 4.60, h + .06), (sx * (r(5.22) + .26), 5.22, h + .06), (sx * r(5.50), 5.50, h - .01)], .026, (0, 0, 1), "gris", BODY, "aleta_%d" % sx)
        # canard: anhedro, punta recortada y carenado del eje
        plano(S, [((sx * x, a, z), (sx * x, b, z), .052 * (b - a)) for x, a, b, z in CANARD], "ala", "canard_%d" % sx, (0, 0, 1), BODY, kinds={1: "ala", -1: "ala_inf"})
        x = sx * ancho(FUS_S, 3.05, .16); tubo(S, (x - sx * .06, 3.05, .165), (x + sx * .022, 3.05, .165), .15, "gris", 14, BODY, .05)
        ala(S, sx); barquilla(S, sx); tobera(S, sx)
    # luz anticolision del lomo y antena de la panza
    h = corte(FUS_S, 9.28)[3]; tubo(S, (0, 9.28, h - .02), (0, 9.28, h + .03), .075, "gris", 10, BODY, .06); tubo(S, (0, 9.28, h + .03), (0, 9.28, h + .075), .055, "rojo", 10, BODY, .02)
    chapa(S, [(0, 5.17, -.93), (0, 5.19, -1.31), (0, 5.35, -1.31), (0, 5.39, -.93)], .03, (1, 0, 0), "marco", BODY)
    # toma del intercambiador: tubo sobre el lomo que se mete en la base de la deriva
    E = [(11.20, 0, .122, 1.088, .846, .967, 2, -1, 2), (11.45, 0, .128, 1.09, .80, .955, 2.2, -1, 2), (11.9, 0, .132, 1.082, .74, .94, 2.4, -1, 2), (12.5, 0, .128, 1.062, .70, .92, 2.4, -1, 2), (12.98, 0, .10, 1.035, .69, .90, 2.4, -1, 2)]
    cuerpo(S, E, 16, "gris", "inter", BODY, None, "gris", media=True); A, B = anillo(E[0], 16), anillo((11.24, 0, .10, 1.064, .868, .967, 2, -1, 2), 16)
    for k in range(16): j = (k + 1) % 16; cara(S, [A[k], A[j], B[j], B[k]], "claro", (0, 12, .967), None, BODY)
    cara(S, B, "negro", (0, 12, .967), None, BODY)
    # deriva (al hueso de la cola): parte fija, timon con su junta y remate curvo
    hs = (.60, 1.09, 1.6, 2.1, 2.6, FIN_T); Fr = .74
    fij = [(f / Fr, g) for f, g in PERFIL if f < Fr] + [(1, gw(Fr))]; tim = [(0, gw(Fr) * .92)] + [((f - Fr) / (1 - Fr), g) for f, g in PERFIL if f > Fr + .01]
    plano(S, [((0, FIN_A(h), h), (0, FIN_C(h), h), GRUESO_FIN(h)) for h in hs], "deriva", "deriva", (1, 0, 0), TAIL, tapa=2, perfil=fij)
    plano(S, [((0, FIN_C(h) - .02, h), (0, FIN_S(h), h), GRUESO_FIN(h)) for h in (.70, 1.09, 1.6, 2.1, 2.6, FIN_T)], "deriva", "timon", (1, 0, 0), TAIL, tapa=2, perfil=tim)
    plano(S, [((0, a, h), (0, b, h), g) for h, a, b, g in REMATE], "remate", "remate", (1, 0, 0), TAIL, tapa=2)
    tubo(S, (0, 15.80, 3.12), (0, 15.95, 3.13), .02, "oscuro", 6, TAIL, .02)                       # luz de cola
    # carena del paracaidas: es el final del fuselaje; detras sobresale la antena de guerra electronica y, entre las toberas, la aleta de cierre
    tubo(S, (0, 14.70, .575), (0, 15.03, .582), .048, "claro", 10, BODY, .048); tubo(S, (0, 15.03, .582), (0, 15.10, .583), .048, "claro", 10, BODY, .015)
    chapa(S, [(0, 14.70, .42), (0, 14.78, .40), (0, 14.80, .02), (0, 14.70, -.12), (0, 14.30, -.12), (0, 14.30, .3)], .05, (1, 0, 0), "claro", BODY)
    armas(S)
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
G1, G2, G3 = (143, 149, 154), (135, 141, 147), (153, 157, 160)     # gris de los costados, del lomo y de la panza
tono = lambda k, c=G1: tuple(int(min(255, v * k)) for v in c)
COLOURS = {"gris": G1, "lomo": G2, "panza": G3, "ala": G2, "ala_inf": G3, "deriva": G1, "cristal": (96, 112, 124), "motor": (26, 27, 29), "labio": tono(1.05, G3), "conducto": (78, 82, 86), "conducto2": (40, 42, 45), "separador": tono(.85),
           "oscuro": (52, 54, 56), "hueco": (40, 42, 45), "radomo": tono(.93, G3), "marco": (98, 103, 108), "optica": (34, 40, 48), "claro": (176, 179, 178), "pod": tono(.88), "tobera0": (142, 138, 128), "tobera1": (80, 78, 76), "tobera2": (60, 54, 48), "quemador": (96, 70, 50), "deposito": tono(1.02, G3), "misil": (184, 188, 188), "banda0": (200, 160, 40), "banda1": (120, 76, 44), "cupula": (70, 84, 94), "tobera1b": (68, 66, 65), "tobera3": (44, 40, 36), "punta_der": tono(.86), "tapa_par": tono(.80)}
COLOURS.update({k + "_top": v for k, v in list(COLOURS.items())})
COLOURS.update({"rojo": (150, 40, 36), "loseta": (190, 190, 184), "aro": (150, 146, 136), "negro": (18, 19, 20), "remate": (172, 175, 166)})
PLAIN, GRIME = set(COLOURS), 0.3

def extra(img, d, charts, density, to_px):
    """Detalle pintado a tres veces el tamaño y reducido: marcas, juntas y desgaste."""
    K = 3; A = np.asarray(img.convert("RGB")).astype(np.float32); rng = np.random.default_rng(9); g = np.zeros(A.shape[:2], np.float32)
    for n, p in ((40, .025), (130, .025), (420, .015)): g += p * (np.asarray(Image.fromarray(rng.random((n, n)).astype(np.float32)).resize(img.size, Image.BICUBIC)) * 2 - 1)
    lona = Image.fromarray(np.clip(A * (1 + g[..., None]), 0, 255).astype(np.uint8)).resize((img.width * K, img.height * K), Image.NEAREST)
    pinta(lona, charts, density * K, lambda c, p: tuple(v * K for v in to_px(c, p)))
    img.paste(lona.resize(img.size, Image.BOX))

def pinta(lona, charts, density, to_px):
    D = ImageDraw.Draw(lona); u = density * M; ch = {c["key"]: c for c in charts if isinstance(c["key"], str)}; lw = max(2, round(.010 * u)); JU = tono(.80); NE = (24, 25, 27); CR = (212, 208, 178)
    estado = {}
    def cierra():
        """Lo pintado en una pieza no sale de ella: fuera de su contorno se recupera lo que habia."""
        if not estado: return
        c, antes = estado.pop("c"), estado.pop("antes"); X = [[to_px(c, p) for p in f["pts"]] for f in c["faces"]]; x0, y0 = [int(min(p[i] for P in X for p in P)) - 4 for i in (0, 1)]; x1, y1 = [int(max(p[i] for P in X for p in P)) + 5 for i in (0, 1)]
        m = Image.new("L", (x1 - x0, y1 - y0), 0); e = ImageDraw.Draw(m)
        for P in X: P = [(a - x0, b - y0) for a, b in P]; e.polygon(P, fill=255); e.line(P + P[:1], fill=255, width=5)
        antes.paste(lona.crop((x0, y0, x1, y1)), (x0, y0), m); lona.paste(antes)
    def en(key, sobre):
        """Pinta en la pieza key; sobre(a, b) da el punto en metros."""
        cierra(); c = ch[key]; estado.update(c=c, antes=lona.copy()); return lambda *a: to_px(c, Q(*sobre(*a)))
    def varias(pre, sobre):
        for k in [k for k in ch if k == pre or k.startswith(pre + ":")]: yield en(k, sobre)
    def poli(q, P, col): D.polygon([q(*p) for p in P], fill=col)
    def linea(q, P, col=JU, w=1): D.line([q(*p) for p in P], fill=col, width=max(1, int(lw * w)), joint="curve")
    def marco(q, s0, s1, h0, h1, col=JU, w=1): linea(q, [(s0, h0), (s1, h0), (s1, h1), (s0, h1), (s0, h0)], col, w)
    def disco(q, a, b, r, col): poli(q, [(a + r * math.cos(t), b + r * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 48)], col)
    def escarapela(q, a, b, r):
        for k, col in ((1, (168, 32, 38)), (.70, (230, 176, 40)), (.34, (168, 32, 38))): disco(q, a, b, r * k, col)
    def cifras(q, s0, h0, alto, txt, lado, an=.80, hueco=.24, grueso=.15, col=NE):
        """Numeral y matricula de trazo recto con las esquinas cortadas. s0 = extremo delantero; lado 1 lee de proa a popa y -1 al reves."""
        T = {"4": [[(.76, 0), (.76, 1), (0, .30), (0, .26), (1, .26)]], "1": [[(0, .80), (.72, 1), (.72, 0)]], "6": [[(1, .84), (1, .9), (.88, 1), (.12, 1), (0, .9), (0, .1), (.12, 0), (.88, 0), (1, .1), (1, .45), (.88, .55), (0, .55)]],
             "C": [[(1, .8), (1, .9), (.88, 1), (.12, 1), (0, .9), (0, .1), (.12, 0), (.88, 0), (1, .1), (1, .2)]], "-": [[(0, .5), (1, .5)]], ".": [[(.5, 0), (.5, .12)]]}
        W = {"1": .36 * an / .8, ".": grueso, "-": .38 * an / .8}; tot = sum(W.get(c, an) for c in txt) + hueco * (len(txt) - 1); x0 = 0; w = max(2, int(grueso * alto * u))
        for c in txt:
            a = W.get(c, an); m = grueso / 2 if c not in ".-" else 0
            for L in T[c]:
                P = [];
                for x, y in L: e = (x0 + m + x * (a - 2 * m)) * alto; P.append((s0 + (e if lado > 0 else tot * alto - e), h0 + (grueso / 2 + y * (1 - grueso)) * alto))
                D.line([q(*p) for p in P], fill=col, width=w, joint="curve")
            x0 += a + hueco
    LADOS = ((1, "i"), (-1, "d")); piel_f = lambda lado: lambda s, h: (lado * ancho(FUS_S, s, h), s, h)
    def piel_g(sx):
        E = suave(GONDOLA(sx), .45); return lambda s, h: (E[0][1] * 0 + corte(E, s)[1] + sx * ancho(E, s, h), s, h)
    # --- costados del fuselaje
    for lado, z in LADOS:
        q = en("fus_" + z, piel_f(lado))
        poli(q, [(-.1, .7), (RADOMO, .7), (RADOMO, -.5), (-.1, -.5)], (168, 172, 172)); linea(q, [(RADOMO, .62), (RADOMO + .05, .2), (RADOMO, -.28)], NE, 1.1)      # radomo, algo mas claro, y su junta
        poli(q, [(-.1, .1), (.06, .1), (.06, -.1), (-.1, -.1)], (190, 176, 120)); linea(q, [(1.10, .06), (1.95, .11)], tono(.95), .8)                         # punta metalica y tira pararrayos
        disco(q, 2.17, .36, .035, (120, 124, 126))                                                                                                                # sonda de temperatura
        for s, a, b in ((2.95, .74, -.22), (4.05, .78, -.2), (5.62, .95, -.2), (7.3, .92, -.45), (9.0, .85, -.4), (10.4, .8, -.4)): linea(q, [(s, a), (s, b)])
        for h0, h1, s0, s1 in ((.20, .24, 2.2, 4.3), (.70, .66, 5.7, 11.6), (.16, .12, 6.6, 11.8)): linea(q, [(s0, h0), (s1, h1)], tono(.84))
        for s0, s1, h0, h1, k in ((6.7, 7.9, .20, .60, .97), (8.1, 8.9, -.05, .55, 1.03), (9.2, 10.3, .20, .62, .97), (10.5, 11.5, -.20, .10, 1.03), (2.4, 2.9, -.12, .15, 1.03)): poli(q, [(s0, h0), (s1, h0), (s1, h1), (s0, h1)], tono(k)); marco(q, s0, s1, h0, h1, tono(.86))
        poli(q, [(4.44, .485), (5.46, .485), (5.46, .575), (4.44, .575)], tono(.84))
        for k in range(3): poli(q, [(4.465 + .33 * k, .505), (4.775 + .33 * k, .505), (4.775 + .33 * k, .555), (4.465 + .33 * k, .555)], CR)                  # luces de formacion
        for r_, col in ((.075, (176, 40, 38)), (.035, (226, 224, 218))): poli(q, [(4.18 - r_, .64 + r_ * .8), (4.18 + r_, .64 + r_ * .8), (4.18, .64 - r_)], col)      # triangulo del asiento
        for k in range(10):                                                                                                                                          # rejilla de ventilacion
            for j in range(3): a, b = 5.83 + .052 * k, -.19 + .062 * j; poli(q, [(a, b), (a + .024, b), (a + .030, b + .042), (a + .006, b + .042)], (52, 55, 58))
        cifras(q, 5.51, .305, .285, "11-41", lado)
    for pre in ("fus_i", "gond_1_i", "gond_1_s", "fus_d", "gond_-1_d", "gond_-1_s"):                                                                                 # junta oscura detras del ala y escarapela de la cola
        sx = 1 if pre in ("fus_i",) or "_1_" in pre else -1
        for q in varias(pre, piel_f(sx) if pre.startswith("fus") else piel_g(sx)):
            linea(q, [(11.80, .60), (11.86, .45), (11.93, .24), (11.98, .02), (12.0, -.14)], NE, 1.6)
            if pre.startswith("gond"): escarapela(q, 12.86, .19, .185)
    # --- lomo: radomo, aerofreno y juntas
    for q in varias("fus_s", lambda x, s: (x, s, corte(FUS_S, s)[3])):
        poli(q, [(-.7, -.1), (.7, -.1), (.7, RADOMO), (-.7, RADOMO)], (168, 172, 172)); linea(q, [(-.6, RADOMO), (.6, RADOMO)], NE, 1.1); poli(q, [(-.1, -.1), (.1, -.1), (.1, .06), (-.1, .06)], (190, 176, 120))
        linea(q, [(-.30, 6.75), (-.36, 8.35), (.36, 8.35), (.30, 6.75), (-.30, 6.75)], tono(.72), 1.2)                                                       # aerofreno
        linea(q, [(-.16, 6.12), (-.30, 6.45), (.30, 6.45), (.16, 6.12)], tono(.80))
        for s in (9.05, 10.5): linea(q, [(-.9, s), (.9, s)], tono(.82))
    # --- panza y toma
    for q in varias("fus_b", lambda x, s: (x, s, corte(FUS_S, s)[4])):
        poli(q, [(-.7, -.1), (.7, -.1), (.7, RADOMO), (-.7, RADOMO)], (168, 172, 172)); linea(q, [(-.6, RADOMO), (.6, RADOMO)], NE, 1.1)
        for sx in (1, -1): marco(q, *(sorted((sx * .12, sx * .62))), 8.6, 10.6, tono(.76))
        for s in (7.6, 11.0): linea(q, [(-.9, s), (.9, s)], tono(.80))
    for q in varias("toma_b", lambda x, s: (x, s, -.95)):
        marco(q, -.20, .20, 5.65, 6.95, tono(.72), 1.2); linea(q, [(0, 5.65), (0, 6.95)], tono(.72)); linea(q, [(-.85, 5.0), (.85, 5.0)], tono(.74), 1.2)            # puertas del tren y charnela del labio movil
        for sx in (1, -1): poli(q, [(sx * .35, 5.9), (sx * .42, 5.9), (sx * .42, 6.1), (sx * .35, 6.1)], (60, 63, 66))
    for lado, z in LADOS:
        q = en("toma_" + z, lambda s, h, lado=lado: (lado * .87, s, h))
        poli(q, [(4.93, -.43), (5.46, -.37), (5.46, -.33), (4.93, -.39)], (196, 170, 84)); poli(q, [(4.95, -.425), (5.18, -.40), (5.18, -.365), (4.95, -.385)], (170, 70, 56))            # aviso de la toma
        linea(q, [(5.62, -.24), (5.62, -.78)], tono(.80)); marco(q, 5.75, 6.35, -.70, -.45, tono(.84))
        linea(q, [(4.875, -.24), (4.875, -.78)], (176, 178, 176), 2.0)                                                                                             # canto claro del labio
    # --- cabina: borde interior, panel, visor y asiento eyectable, que se ven a traves del cristal pintado
    for lado, z in LADOS:
        q = en("cab_" + z, lambda s, h, lado=lado: (lado * .46, s, h)); sill = lambda s: interp(CAB_BORDE, s, 2)
        poli(q, [(2.3, .70)] + [(s, sill(s) + (.05 if s < 3.0 else .10)) for s in np.arange(2.3, 6.05, .1)] + [(6.04, .7)], (34, 38, 43))
        poli(q, [(2.72, .80), (3.40, .80), (3.40, 1.00), (3.20, 1.05), (2.85, .93)], (30, 33, 38)); poli(q, [(3.22, 1.04), (3.34, 1.04), (3.22, 1.22), (3.12, 1.20)], (84, 108, 96))
        poli(q, [(4.10, .84), (4.46, .84), (4.74, 1.36), (4.66, 1.42), (4.42, 1.40), (4.36, 1.18)], (52, 56, 62)); poli(q, [(4.46, 1.24), (4.62, 1.22), (4.70, 1.36), (4.52, 1.38)], (36, 39, 44))
        poli(q, [(5.0, .9), (5.0, 1.02), (5.3, 1.05), (5.6, 1.10), (5.6, .95)], (44, 48, 54))
        for k in range(2): linea(q, [(3.85 - .5 * k, 1.36 - .16 * k), (4.35 - .5 * k, 1.02 - .1 * k)], (122, 136, 146), 2)
    for q in varias("cab_s", lambda x, s: (x, s, interp(CAB_TECHO, s, 1))):
        poli(q, [(-.34, 2.75), (.34, 2.75), (.38, 3.38), (-.38, 3.38)], (34, 38, 43)); poli(q, [(-.11, 3.14), (.11, 3.14), (.11, 3.24), (-.11, 3.24)], (84, 108, 96)); poli(q, [(-.23, 4.36), (.23, 4.36), (.21, 4.74), (-.21, 4.74)], (52, 56, 62)); poli(q, [(-.13, 4.5), (.13, 4.5), (.13, 4.72), (-.13, 4.72)], (34, 38, 43))
        for k in range(2): linea(q, [(-.30, 3.8 + .8 * k), (.05, 4.0 + .8 * k)], (122, 136, 146), 2)
    # --- gondolas y carcasa de los motores
    for sx in (1, -1):
        z = "i" if sx > 0 else "d"
        for q in varias("gond_%d_%s" % (sx, z), piel_g(sx)):
            linea(q, [(12.35, .5), (12.35, -.6)], tono(.80)); disco(q, 13.13, -.15, .045, (170, 60, 52)); disco(q, 13.13, -.15, .028, tono(1.0))
        q = en("loseta_%d" % sx, lambda a, s: (sx * TOBERA[0] + .49 * math.cos(a), s, TOBERA[1] + .49 * math.sin(a)))
        for k in range(24): linea(q, [(2 * math.pi * k / 24, 13.44), (2 * math.pi * k / 24, 13.7)], (150, 152, 148), .8)
        q = en("casco_%d" % sx, lambda a, s: (sx * TOBERA[0] + .47 * math.cos(a), s, TOBERA[1] + .47 * math.sin(a)))
        for a in np.linspace(0, 2 * math.pi, 9)[:-1]: linea(q, [(a, 13.7), (a, 14.19)], (112, 106, 96), .8)
        for k in range(12):
            if "pet%d_%d" % (sx, k) in ch:
                w = 2 * math.pi * (k + .5) / 12; q = en("pet%d_%d" % (sx, k), lambda a, s, w=w: (sx * TOBERA[0] + .42 * math.cos(w + a), s, TOBERA[1] + .42 * math.sin(w + a)))
                poli(q, [(-.3, 14.25), (.3, 14.25), (.3, 14.42), (-.3, 14.42)], (92, 88, 82)); poli(q, [(-.3, 14.68), (.3, 14.68), (.3, 14.82), (-.3, 14.82)], (62, 59, 56))
    # --- alas: slats, flaperones, largueros y escarapelas (arriba solo en la izquierda y abajo solo en la derecha, como en las fotos)
    OSC = (58, 61, 64)
    for sx in (1, -1):
        for lado in (1, -1):
            C_ = G2 if lado > 0 else G3; sobre = lambda x, s, sx=sx, lado=lado: (sx * x, s, piel_ala(x, s, lado))
            for pre in ("raiz_%d_%d" % (sx, lado), "ala_%d_%d" % (sx, lado)):
                if pre not in ch: continue
                q = en(pre, sobre); a = lambda x: borde(x)[0]; t = lambda x: borde(x)[1]
                for x0, x1, f0, f1, k in ((2.1, 2.9, .22, .48, .97), (3.1, 3.8, .45, .75, 1.03), (4.1, 4.9, .25, .55, .97), (1.3, 1.85, .40, .60, 1.03)):
                    g = lambda x, f: (x, a(x) + .3 + f * (charnela(x) - a(x) - .3)); poli(q, [g(x0, f0), g(x1, f0), g(x1, f1), g(x0, f1)], tono(k, C_))
                for f in (.30, .62): linea(q, [(x, a(x) + .3 + f * (charnela(x) - a(x) - .3)) for x in (1.2, SLAT0 - .01, SLAT0 + .01, 5.1)], tono(.86, C_))
                for x in (2.45, 3.3, 4.2): linea(q, [(x, a(x) + .34), (x, charnela(x) - .04)], tono(.86, C_))
                linea(q, [(x, a(x) + .31) for x in (SLAT0, 3.4, 5.02)], OSC, 1.3); linea(q, [(3.40, a(3.40)), (3.40, a(3.40) + .31)], OSC); linea(q, [(5.02, a(5.02)), (5.02, a(5.02) + .31)], OSC)       # slats
                linea(q, [(x, charnela(x)) for x in (1.38, 5.02)], OSC, 1.5)                                                                                       # flaperones
                for x in (1.38, 3.22, 5.02): linea(q, [(x, charnela(x)), (x, t(x))], OSC, 1.2)
                if (sx, lado) in ((1, 1), (-1, -1)): escarapela(q, 4.12, 11.50, .185)
        for lado in (1, -1):                                                                                                                                      # canards
            q = en("canard_%d_%d" % (sx, lado), lambda x, s, sx=sx: (sx * x, s, 0)); A_, B_ = CANARD[0], CANARD[-1]
            linea(q, [(A_[0], A_[1] + .14), (B_[0], B_[1] + .05)], tono(.86)); linea(q, [(A_[0], A_[2] - .16), (B_[0], B_[2] - .06)], tono(.86)); linea(q, [(1.80, 3.55), (1.80, 4.2)], tono(.86))
        for k in ("pod_%d_0" % sx,):
            if k in ch:
                q = en(k, lambda s, h, sx=sx: (sx * 5.45, s, h))
                for s in (12.05, 12.32): poli(q, [(s, -.24), (s + .18, -.23), (s + .18, -.18), (s, -.19)], CR)
                disco(q, 11.75, -.30, .035, (170, 50, 46))
    # --- toma del intercambiador: junta con su filo claro
    for lado, z in LADOS:
        q = en("inter_" + z, lambda s, h, lado=lado: (lado * .12, s, h)); linea(q, [(12.44, 1.06), (12.42, .74)], CR, 1.6); linea(q, [(12.475, 1.06), (12.455, .70)], NE, 2.2)
    # --- deriva: junta del timon, tiras de luz del borde de ataque, toro, matricula, emblema del Ala 11 y Cruz de San Andres
    for lado in (1, -1):
        q = en("timon_%d" % lado, lambda s, h, lado=lado: (lado * .02, s, h)); K = lambda h, d=0: (FIN_C(h) + d, h)
        linea(q, [K(.70, -.02), K(FIN_T, -.02)], (58, 60, 62), 2.4)
        P = [(FIN_C(3.03) + .015, 3.03), (FIN_S(3.03) + .02, 3.03), (FIN_S(2.77) + .02, 2.77), (FIN_C(2.77) + .015, 2.77)]; poli(q, P, (226, 228, 224)); w = max(2, int(.045 * u))
        D.line([q(*P[0]), q(*P[2])], fill=NE, width=w); D.line([q(*P[1]), q(*P[3])], fill=NE, width=w)
        q = en("deriva_%d" % lado, lambda s, h, lado=lado: (lado * .02, s, h))
        linea(q, [K(.70, -.045), K(FIN_T, -.045)], (204, 200, 184), 2.6); linea(q, [K(.75, -.12), K(3.0, -.12)], tono(.88), .8); linea(q, [(14.46, 3.00), (15.1, 3.03)], tono(.80))
        for k in range(4):
            a, b = 1.45 + .195 * k + .01, 1.45 + .195 * (k + 1) - .01; poli(q, [(FIN_A(a) - .03, a), (FIN_A(b) - .03, b), (FIN_A(b) + .055, b), (FIN_A(a) + .055, a)], CR)
        linea(q, [(11.6, 1.09), (13.05, 1.07), (12.85, .72)], tono(.76), 1.1)
        cifras(q, 13.88, 2.075, .13, "C.16-41", lado, an=.60, hueco=.17, grueso=.17)
        F = lambda s0, h0, k: (lambda a, b: (s0 + lado * a * k, h0 + b * k))                                                                                         # el dibujo se ve igual por los dos lados
        T = F(14.47, 2.505, .16)                                                                                                                                      # toro, mirando a la izquierda del que lo ve
        poli(q, [T(*p) for p in ((-.95, .62), (-.78, .74), (-.52, .70), (-.36, .50), (-.10, .34), (.30, .20), (.62, .12), (.84, -.02), (.88, -.30), (.98, -.62), (.86, -.80), (.74, -.62), (.66, -.40), (.44, -.36), (.52, -.66), (.42, -.90), (.28, -.88), (.30, -.62), (.14, -.38), (-.22, -.42), (-.34, -.66), (-.62, -.92), (-.72, -.82), (-.52, -.58), (-.52, -.20), (-.66, .12), (-.86, .28), (-1.0, .40))], NE)
        for a, b, c in (((-.86, .70), (-1.02, .92), (-.94, 1.04)), ((-.56, .70), (-.40, .92), (-.46, 1.04))): linea(q, [T(*a), T(*b), T(*c)], NE, 1.6)
        linea(q, [T(.80, .0), T(1.02, .10), T(1.10, -.10)], NE, 1.2)
        s0, h0, r = 13.58, 1.55, .262; disco(q, s0, h0, r, NE); disco(q, s0, h0, r - .022, tono(1.0)); E_ = F(s0, h0, r)                                           # emblema (simplificado): aro fino y tres aves en picado
        for a, b, k in ((.12, .34, .52), (-.16, -.14, .50), (.34, -.42, .36)): poli(q, [E_(a + x * k, b + y * k) for x, y in ((-1.0, -.55), (-.35, -.10), (-.30, .30), (.35, .75), (.95, .80), (.50, .35), (1.05, .20), (.35, -.02), (.15, -.45), (-.15, -.28))], NE)
        for w0, w1, n in ((60, 120, 6), (212, 328, 12)):
            for w in np.linspace(math.radians(w0), math.radians(w1), n): linea(q, [E_(.70 * math.cos(w), .70 * math.sin(w)), E_(.82 * math.cos(w), .82 * math.sin(w))], (70, 73, 76), .9)
        q = en("remate_%d" % lado, lambda s, h, lado=lado: (lado * .02, s, h)); poli(q, [(14.3, 2.9), (16.1, 2.9), (16.1, 3.165), (14.3, 3.20)], G1); linea(q, [(14.4, 3.20), (16.1, 3.165)], tono(.78), 1.2)
    cierra()
