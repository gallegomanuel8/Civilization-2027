"""FCAS / NGF (caza de sexta generacion) como avion de serie español, imaginado, para tools/shipgen.py.

La planta general, las tomas y la cola en V salen de la maqueta a tamaño real del NGF (Le Bourget 2019), medida en nueve fotos. Encima lleva lo que tienen los aviones
de verdad de 5a y 6a generacion, sacado de fotos: cabina transparente y toberas planas del F-22 y del J-50, puntas de ala giratorias del J-50, morro ancho del J-50 y del
F-47, ventana de sensores bajo el morro del F-35 y del J-50, ventanas laterales del J-36, superficies moviles sueltas, bordes claros y manchas del F-22.
Usa el esqueleto y las animaciones del F-35 de la plantilla (todo el avion va a bone_BODY).

Todo se da en metros: x (+ = izquierda del avion), s = distancia desde la punta del morro y h = altura sobre la punta del morro.
Escala: 15,70 unidades por metro, la misma que el Eurofighter. Con ella las dos toberas y las puntas de las alas quedan donde la plantilla pone el fuego de los motores y
las estelas.
El avion no existe: todo lo que no es la forma general de la maqueta es imaginado.
"""
import math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import shipgen as sg

M, MORRO, Z0 = 15.70, -141.0, 37.7
def Q(x, s, h): return (x * M, MORRO + s * M, Z0 + h * M)
def m3(p): return (p[0] / M, (p[1] - MORRO) / M, (p[2] - Z0) / M)
def cara(S, P, kind, c, chart=None, liso=False, esc=None):
    """Poligono plano en metros. c: punto interior (para orientar la cara hacia fuera)."""
    P = [Q(*p) for p in P]; L = []
    for p in P:
        if not L or math.dist(p, L[-1]) > 1e-3: L.append(p)
    if len(L) > 2 and math.dist(L[0], L[-1]) < 1e-3: L.pop()
    if len(L) < 3: return
    n = sg.cross(sg.sub(L[1], L[0]), sg.sub(L[2], L[0]))
    if sg.dot(n, n) < 1e-9 and len(L) > 3: n = sg.cross(sg.sub(L[2], L[0]), sg.sub(L[3], L[0]))
    if sg.dot(n, n) < 1e-9: return
    S.face(L, kind, Q(*c), chart=chart); S.faces[-1]["bone_name"] = "bone_BODY"
    if liso: S.faces[-1]["liso"] = True
    if esc: S.faces[-1]["esc"] = esc
def med(P): return tuple(sum(p[i] for p in P) / len(P) for i in range(3))
def curva(T, d, k=1):
    """Interpolacion suave (Hermite monotona) de la columna k de una tabla ordenada por la columna 0."""
    if d <= T[0][0]: return T[0][k]
    if d >= T[-1][0]: return T[-1][k]
    i = next(i for i in range(len(T) - 1) if d <= T[i + 1][0]); p = [(b[k] - a[k]) / (b[0] - a[0]) for a, b in zip(T, T[1:])]
    m = lambda j: p[0] if j == 0 else p[-1] if j == len(T) - 1 else 0 if p[j - 1] * p[j] <= 0 else 2 * p[j - 1] * p[j] / (p[j - 1] + p[j])
    H = T[i + 1][0] - T[i][0]; t = (d - T[i][0]) / H
    return T[i][k] * (2 * t ** 3 - 3 * t * t + 1) + m(i) * H * (t ** 3 - 2 * t * t + t) + T[i + 1][k] * (3 * t * t - 2 * t ** 3) + m(i + 1) * H * (t ** 3 - t * t)
def lin(T, d, k=1):
    if d <= T[0][0]: return T[0][k]
    for a, b in zip(T, T[1:]):
        if d <= b[0]: return a[k] + (b[k] - a[k]) * (d - a[0]) / (b[0] - a[0])
    return T[-1][k]
lerp = lambda a, b, t: tuple(p + (q - p) * t for p, q in zip(a, b))

# ----------------------------------------------------------------------------- lineas medidas en las fotos
LOMO = [(0, 0), (.3, .088), (.8, .198), (1.5, .33), (2.0, .41), (2.45, .478), (2.7, .595), (3.0, .725), (3.4, .865), (3.8, .955), (4.2, 1.0), (4.6, 1.005), (5.0, .975), (5.33, .925), (6, .835), (7, .755), (8, .71), (9.2, .67), (10.3, .635), (11.3, .605), (12.5, .56), (13.7, .50), (14.8, .44), (15.7, .395), (16.3, .38)]
ARISTA = [(0, 0, 0), (.3, .11, .016), (.7, .25, .038), (1.0, .35, .054), (1.35, .455, .072), (1.65, .53, .084), (1.95, .585, .090), (2.5, .665, .093), (3.3, .77, .098), (4.2, .87, .100), (4.9, .94, .099), (5.357, .985, .088), (7, .985, .088)]       # canto del morro: s, x, h
QUILLA = [(0, 0), (.3, -.095), (.8, -.235), (1.5, -.375), (2.2, -.480), (3, -.558), (4, -.650), (5, -.74), (5.5, -.80), (7, -.80)]
CABINA = [(2.45, 0, .478), (2.6, .15, .497), (2.85, .285, .485), (3.2, .41, .458), (3.6, .50, .438), (4.1, .55, .430), (4.6, .55, .443), (5.0, .51, .468), (5.33, .445, .500)]        # borde del cristal
CAB0, CAB1, FUS1 = 2.45, 5.33, 5.357
ABAJO = [(0, ((1, 0), (.905, .11), (.805, .22), (.70, .34), (.585, .465), (.465, .595), (.345, .72), (.23, .84), (.115, .945), (0, 1))),             # mitad de abajo del fuselaje: (x / arista, fraccion hasta la quilla)
         (3.0, ((1, 0), (.965, .15), (.905, .29), (.82, .43), (.705, .565), (.575, .69), (.435, .805), (.295, .905), (.15, .975), (0, 1))),
         (5.357, ((1, 0), (1.0, .20), (.965, .33), (.875, .49), (.735, .60), (.595, .69), (.45, .78), (.315, .89), (.16, .97), (0, 1)))]
def bulto(s):
    """Joroba del costado delante de la toma (DSI), como en el F-35 y el J-50: desvia la capa de aire lenta."""
    return .085 * max(0, math.sin(math.pi * max(0, min(1, (s - 4.45) / 1.75)))) ** 1.3
def abajo(s):
    (a, A), (b, B) = (ABAJO[0], ABAJO[1]) if s < ABAJO[1][0] else (ABAJO[1], ABAJO[2]); t = max(0, min(1, (s - a) / (b - a))); xc, hc, q = curva(ARISTA, s), curva(ARISTA, s, 2), curva(QUILLA, s)
    return [(x * xc + bulto(s) * math.sin(math.pi * min(1, f / .80)) ** 1.2 * (f < .80), hc + (q - hc) * f) for x, f in (lerp(p, r, t) for p, r in zip(A, B))]
V = (0, .17, .34, .51, .68, .84, .965, 1)                                                       # puntos dentro del cristal
NF = 6                                                                                    # puntos entre el cristal y la arista
def xcab(s): return curva(CABINA, s) if s >= CAB0 else .30 * curva(ARISTA, s) * max(0.0, 1 - s / CAB0) ** .5
ANCHO_MARCO = .070
def marco(s):
    """Donde acaba el cristal y empieza el marco, en fraccion de media cabina: el marco mide ANCHO_MARCO sobre la superficie."""
    xe, he, T = curva(CABINA, s), curva(CABINA, s, 2), curva(LOMO, s); a, b = .30, 1.0
    for _ in range(40):
        v = (a + b) / 2
        if math.hypot(xe * (1 - v), (T - he) * (1 - v ** 2.1) ** .88) > ANCHO_MARCO: a = v
        else: b = v
    return b
def arriba(s):
    """Mitad de arriba del fuselaje, del centro a la arista: cupula de cristal y hombro."""
    xc, hc, T = curva(ARISTA, s), curva(ARISTA, s, 2), curva(LOMO, s); xe = xcab(s); d = lambda x: max(0.0, 1 - (x / max(xc, 1e-6)) ** 2.3)
    he = curva(CABINA, s, 2) if s >= CAB0 else hc + (T - hc) * d(xe)
    L = [(xe * v, he + (T - he) * (1 - v ** 2.1) ** .88) for v in ([v * marco(s) / V[-2] for v in V[:-1]] + [1])] if s >= CAB0 else [(xe * v, hc + (T - hc) * d(xe * v)) for v in V]
    return L + [(x, hc + (he - hc) * d(x) / max(1e-6, d(xe))) for x in (xe + (xc - xe) * k / NF for k in range(1, NF + 1))]

# ----------------------------------------------------------------------------- ala
ATAQUE = [(1.56, 4.92, -.14), (1.57, 5.50, -.145), (2.58, 7.0, -.156), (3.92, 8.95, -.157), (4.18, 9.27, -.157), (5.06, 10.335, -.17), (6.03, 11.52, -.202), (7.0, 12.71, -.24)]        # x, s, h: dos tramos casi rectos, a 55 y 51 grados
SALIDA = [(1.5, 13.28, -.165), (1.97, 13.20, -.172), (5.01, 12.68, -.245), (7.0, 12.93, -.244)]
GRUESO = [(1.5, .25), (2.2, .235), (3.5, .175), (5.0, .115), (6.2, .072), (7.0, .04)]
PERFIL = ((0, 0), (.012, .17), (.05, .33), (.12, .44), (.26, .50), (.45, .48), (.68, .33), (.86, .16), (1, .018))
def perfil(f):
    return lin(PERFIL, max(0, min(1, f)))
def ala_h(x, s, lado):
    """Altura de la cara de arriba (1) o de abajo (-1) del ala en (x, s)."""
    x = max(1.57, x); a, b = max(5.3, lin(ATAQUE, x)), lin(SALIDA, x); ha, hb = lin(ATAQUE, x, 2), lin(SALIDA, x, 2); f = max(0, min(1, (s - a) / (b - a))); return ha + (hb - ha) * f + lado * perfil(f) * lin(GRUESO, x)
def x_ataque(s): return lin([(b, a, h) for a, b, h in ATAQUE], s)

# ----------------------------------------------------------------------------- cuerpo de atras: lomo, gondolas y panza
IR, IU, IL, FI = (.985, FUS1, .088), (1.56, 4.92, -.14), (1.19, 5.20, -.615), (.35, 5.50, -.640)             # esquinas de la toma
BORDE = [(5.5, 1.57), (6.05, 1.94), (6.45, 2.215), (6.9, 2.36), (7.6, 2.40), (11.0, 2.40), (12.3, 2.18), (13.2, 1.97), (16.25, 1.47)]             # semiancho del cuerpo, donde empieza el ala o la deriva
BORDE_H = [(13.2, -.185), (14.7, -.125), (16.25, -.06)]
FORMA = [(5.36, 1.25, 1.9), (7, 1.3, 1.8), (9, 1.45, 1.7), (12, 1.8, 1.55), (14, 2.4, 1.3), (15.7, 3.2, 1.1)]                             # perfil del lomo: (1 - u^p)^q
F0 = [x / IU[0] for x, _ in arriba(FUS1)]; F1 = F0 + [F0[-1] + (1 - F0[-1]) * k / 6 for k in range(1, 7)]
def fracc(s): t = suave(8.5, 13.5, s); return [a + (b / 1.47 - a) * t for a, b in zip(F1, XFIN)]
JOROBA = [(5.4, 1.565), (6.0, 1.62), (7.0, 1.60), (8.5, 1.74), (10.0, 1.88), (11.5, 1.98), (12.3, 2.0), (13.2, 1.97), (16.25, 1.47)]            # semiancho de la joroba del lomo
XFIN = (0, .08, .145, .180, .28, .36, .44, .52, .60, .68, .76, .84, .92, 1.00, 1.08, 1.16, 1.22, 1.33, 1.47, 1.47)                     # puntos de la ultima fila del lomo: tres dientes sobre cada tobera
def borde(s): return min(x_ataque(s), curva(BORDE, s)) if s < 6.9 else curva(BORDE, s)
def suave(a, b, v): t = max(0, min(1, (v - a) / (b - a))); return t * t * (3 - 2 * t)
def lomo_h(s, x):
    x = abs(x); w = curva(JOROBA, s); u = min(1, x / w); b = (1 - u ** curva(FORMA, s)) ** curva(FORMA, s, 2); g = lambda x: curva(BORDE_H, s) if s >= 13.2 else ala_h(x, s, 1)
    m = suave(9.0, 13.6, s); dos = m * (.085 * math.exp(-((x - .68) / .30) ** 2) - .11 * math.exp(-(x / .20) ** 2))                     # los dos motores se marcan en el lomo, con un valle en medio
    h = g(x) + (curva(LOMO, s) - g(0)) * b + dos; t = suave(13.3, 15.45, s)
    return h if t <= 0 else h + (capota(x, s) - h) * t
def capota(x, s):
    """Forma del lomo al final: una capota sobre cada tobera, el valle de en medio y el larguero de la deriva por fuera."""
    x *= 1.47 / borde(s); a = techo_tobera(max(.20, min(1.16, x))) + .022; e = curva(BORDE_H, s); return .13 + (a - .13) * suave(.14, .183, x) if x < .68 else a + (e + .012 - a) * suave(1.14, 1.235, x)
def toma_borde(k):
    """Punto k (0 a 12) del canto de la toma y de la panza: de la esquina de fuera a la de abajo, al fuselaje y al centro."""
    return lerp(IU, IL, k / 4) if k <= 4 else lerp(IL, FI, (k - 4) / 4)
q0 = abajo(5.5)
PANZA = [(6.05, ((1.90, -.16), (1.78, -.275), (1.62, -.40), (1.43, -.53), (1.235, -.665), (1.12, -.765), (.97, -.845), (.78, -.875), (.58, -.882), (.43, -.885), (.28, -.887), (.14, -.889), (0, -.89))),
         (6.6, ((2.25, -.19), (2.05, -.28), (1.82, -.39), (1.57, -.51), (1.33, -.625), (1.16, -.745), (1.01, -.855), (.82, -.90), (.62, -.908), (.46, -.91), (.30, -.912), (.15, -.914), (0, -.915))),
         (7.6, ((2.40, -.235), (2.20, -.305), (1.97, -.395), (1.70, -.485), (1.43, -.57), (1.22, -.705), (1.04, -.845), (.84, -.905), (.63, -.915), (.47, -.918), (.31, -.92), (.15, -.922), (0, -.922))),
         (9.0, ((2.40, -.262), (2.23, -.325), (2.04, -.39), (1.78, -.462), (1.50, -.548), (1.27, -.69), (1.08, -.845), (.86, -.912), (.64, -.925), (.48, -.928), (.32, -.93), (.16, -.932), (0, -.932))),
         (11.0, ((2.40, -.25), (2.26, -.275), (2.06, -.345), (1.81, -.425), (1.55, -.535), (1.32, -.69), (1.10, -.855), (.88, -.922), (.66, -.94), (.49, -.943), (.33, -.945), (.16, -.947), (0, -.948))),
         (12.3, ((2.18, -.215), (2.09, -.275), (1.95, -.35), (1.76, -.455), (1.54, -.595), (1.31, -.735), (1.10, -.862), (.88, -.93), (.66, -.95), (.49, -.955), (.33, -.957), (.16, -.96), (0, -.96))),
         (13.2, ((1.97, -.19), (1.92, -.28), (1.81, -.385), (1.66, -.50), (1.48, -.62), (1.28, -.75), (1.08, -.86), (.87, -.925), (.66, -.95), (.49, -.956), (.33, -.96), (.16, -.962), (0, -.963))),
         (14.5, ((1.757, -.133), (1.735, -.25), (1.66, -.38), (1.54, -.505), (1.38, -.61), (1.20, -.70), (1.01, -.775), (.82, -.825), (.62, -.845), (.46, -.853), (.31, -.858), (.15, -.861), (0, -.863))),
         (15.72, ((1.557, -.08), (1.53, -.165), (1.455, -.265), (1.345, -.365), (1.21, -.455), (1.06, -.53), (.90, -.58), (.74, -.60), (.57, -.60), (.42, -.585), (.28, -.565), (.14, -.55), (0, -.545)))]
def panza(s):
    return [tuple(curva([(t[0], t[1][k][j]) for t in PANZA], s) for j in (0, 1)) for k in range(13)]
DIENTE = {.20: 15.80, .36: 15.98, .52: 15.82, .68: 15.98, .84: 15.82, 1.00: 15.98, 1.16: 15.80, 0: 15.75, .155: 15.75, 1.22: 16.18, 1.47: 16.25}
def fin(x):
    """Final del lomo: en dientes de sierra sobre las toberas (F-22, J-50) y en punta hacia las esquinas."""
    return lin(sorted(DIENTE.items()), abs(x))
ZONA = 2.9
def zona(nom, s, n): return "%s_%s:%d" % (nom, "s" if n[2] > .55 else "b" if n[2] < -.55 else "i" if n[0] > 0 else "d", s // ZONA)
def piel(S, R, kind, nom, c, tipos=None, sx=1):
    """Piel entre filas de puntos (x, s, h). c(fila, punto): punto interior."""
    for i, (A, B) in enumerate(zip(R, R[1:])):
        for k in range(len(A) - 1):
            P = [A[k], A[k + 1], B[k + 1], B[k]]; m = med(P); ci = c(m); n = sg.norm(sg.cross(sg.sub(P[2], P[0]), sg.sub(P[3], P[1]))) if math.dist(P[0], P[2]) > 1e-6 and math.dist(P[1], P[3]) > 1e-6 else (0, 0, 1)
            if sg.dot(n, sg.sub(m, ci)) < 0: n = tuple(-v for v in n)
            kk = tipos(i, k, m) if tipos else kind
            if kk: cara(S, [tuple((sx * p[0], p[1], p[2])) for p in P], kk, (sx * ci[0], ci[1], ci[2]), zona(nom + {"cristal": "c", "marco": "m"}.get(kk, ""), m[1], (sx * n[0], n[1], n[2])), esc=(1.9 if kk == "cristal" else 1.45) if nom.startswith("fus") else None)
ESTAC = sorted(set([0, .06, .15, .3, .5, .7, .9, 1.1, 1.3, 1.5, 1.7, 1.9, 2.1, 2.3, 2.45, 2.52, 2.6, 2.7, 2.82, 2.95, 3.1, 3.25, 3.42, 3.6, 3.8, 4.0, 4.2, 4.42, 4.65, 4.85, 5.02, 5.15, 5.262, 5.33, FUS1]))                     # estaciones del morro
def fuselaje(S):
    SS = ESTAC; c = lambda m: (0, m[1], curva(ARISTA, m[1], 2) - .002)
    for sx in (1, -1):
        piel(S, [[(x, s, h) for x, h in arriba(s)] for s in SS], "lomo", "fus", c, lambda i, k, m: "lomo" if k >= len(V) - 1 or not CAB0 <= SS[i] < CAB1 else "marco" if k == len(V) - 2 or SS[i] < 2.5 or SS[i] > 5.2 else "cristal", sx)
        piel(S, [[(x, s, h) for x, h in abajo(s)] for s in SS + [5.47, 5.60]], "gris", "fusb", c, None, sx)
        # pared de dentro de la toma: el fuselaje sigue hacia atras, cada vez mas oscuro
        R = [[(x * g, s, h) for x, h in abajo(s)[:7]] for s, g in ((5.60, 1), (5.85, 1), (6.2, .99), (7.0, .95))]; piel(S, R, "conducto", "pared", lambda m: (0, m[1], -.1), lambda i, k, m: ("conducto0", "conducto", "negro")[i], sx)
def techo_tobera(x): q = (x - .68) / .48; return .345 - .045 * q * q
def cuerpo(S):
    SS = [5.50, 5.66, 5.85, 6.05, 6.3, 6.6, 6.85, 7.2, 7.6, 8.1, 8.6, 9.1, 9.6, 10.1, 10.6, 11.1, 11.6, 12.0, 12.4, 12.8, 13.2, 13.5, 13.8, 14.1, 14.4, 14.7, 15.0, 15.25, 15.5]; A0 = arriba(FUS1); n0 = len(A0)
    A = [[(x, FUS1, h) for x, h in A0] + [lerp(IR, IU, k / 6) for k in range(1, 7)]]
    for s in SS: w = borde(s); A.append([(w * f, s, lomo_h(s, w * f)) for f in fracc(s)])
    A[1][-1] = lerp(IU, A[2][-1], (5.50 - IU[1]) / (5.66 - IU[1]))                     # el canto de arriba y el de abajo coinciden detras de la toma
    L = []
    for x in XFIN[:len(F1)]: s = fin(x); L.append((x, s, -.048 if 1.16 < x else .13 if x < .17 else techo_tobera(x) + .022))
    A.append(L); w = borde
    B = [[toma_borde(k) if k <= 8 else None for k in range(13)]]
    for k, (x, h) in zip(range(8, 13), ((.35, -.640), (.27, -.690), (.18, -.740), (.09, -.772), (0, -.780))): B[0][k] = (x, 5.5, h)
    for s in SS[1:]:
        if s < 6.05: t = (s - 5.5) / .55; P = [lerp((p[0], p[2]), q, max(0, (s - p[1]) / (6.05 - p[1]))) for p, q in zip(B[0], PANZA[0][1])]; P[0] = (w(s), ala_h(w(s), s, -1))
        else: P = panza(s)
        P[0] = (w(s), lomo_h(s, w(s))) if s < 6.9 else (w(s), ala_h(w(s), s, -1) + .012) if s < 12.9 else P[0]
        B.append([(x, s, h) for x, h in P])
    P = panza(15.72); L = []
    for (x, h), s in zip(P, (16.25, 16.17, 16.08, 16.0, 15.94, 15.89, 15.87, 15.86, 15.86, 15.86, 15.86, 15.86, 15.86)): L.append((x - .087 * min(1, (s - 15.70) / .55) if x < 1.55 else 1.47, s, h if x < 1.55 else -.06))
    B.append(L)
    for sx in (1, -1):
        piel(S, A, "lomo", "atr", lambda m: (m[0] * .6, m[1], -.45), None, sx); piel(S, B, "gris", "atrb", lambda m: (m[0] * .5, m[1], -.30), None, sx)
        # pared oscura detras de las toberas y cantos del final
        k0 = (0, 15.44, -.07); en = lambda x, g: x + .035 if .175 < x < .5 else x * g; E_ = [(en(p[0], .985), 15.45, p[2] - .03) for p in A[-2]] + [(p[0] * .985, 15.45, p[2] + .012) for p in B[-2]]
        k1 = (.5, 15.44, -.12); J_ = [max((p for p in E_ if p[0] < .2 and p[2] * l > 0), key=lambda p: p[0]) for l in (1, -1)]
        for P in [(a, b, k0 if max(a[0], b[0]) < .2 else k1) for a, b in zip(E_, E_[1:])] + [(k0, k1, J_[0]), (k0, k1, J_[1])]: cara(S, [(sx * p[0], p[1], p[2]) for p in P], "oscuro", (0, 14, 0), None, True)
        for R, z, o in ((A[-1], -.05, 2.5), (B[-1], .05, -2.5)):
            for a, b in zip(R, R[1:]):
                if .17 < min(a[0], b[0]) < 1.13: cara(S, [(sx * a[0], a[1], a[2]), (sx * b[0], b[1], b[2]), (sx * en(b[0], .97), b[1] - .30, b[2] + z), (sx * en(a[0], .97), a[1] - .30, a[2] + z)], "oscuro", (sx * .66, 14.6, o), None, True)
        Z = [p for p in A[-1] if 1.2 < p[0] < 1.46] + [A[-1][-1]] + [p for p in B[-1][1:] if p[0] > 1.12]; z0 = (1.30, 16.17, -.19)                     # remate del larguero de la deriva
        for a, b in zip(Z, Z[1:] + Z[:1]): cara(S, [(sx * p[0], p[1], p[2]) for p in (a, b, z0)], "gris", (sx * 1.3, 14, -.2), "larguero_%d" % sx)
    # popa en cuña entre las dos toberas (como el F-22)
    R = [[(0, s, t), (w, s, m + .07), (w, s, m - .07), (0, s, b), (-w, s, m - .07), (-w, s, m + .07), (0, s, t)] for s, w, t, m, b in ((15.45, .185, .16, -.16, -.55), (15.85, .175, .125, -.16, -.50), (16.25, .125, .06, -.14, -.36), (16.60, .07, -.01, -.12, -.24), (16.88, .012, -.085, -.11, -.14))]
    for A_, B_ in zip(R, R[1:]):
        for k in range(6): cara(S, [A_[k], A_[k + 1], B_[k + 1], B_[k]], "gris", (0, A_[0][1], -.15), "popa_%d" % k)
def tomas(S):
    """Labio y conducto de cada toma: canto claro y fino, y por dentro tres tramos cada vez mas oscuros."""
    L = [lerp(IR, IU, k / 6) for k in range(7)] + [lerp(IU, IL, k / 4) for k in range(1, 5)] + [lerp(IL, FI, k / 4) for k in range(1, 5)]; c = (1.05, 5.3, -.25); n = len(L)
    def dentro(g, ds, dx, e=1.0): return [((p[0] - c[0]) * (1 - g / .55) * e + c[0] + dx, p[1] + ds, (p[2] - c[2]) * (1 - g / .40) * e + c[2]) for p in L]
    R = [L, dentro(.022, .012, 0), dentro(.03, .42, -.03), dentro(.06, .95, -.12), dentro(.10, 1.5, -.26)]
    for sx in (1, -1):
        m = lambda P: [(sx * p[0], p[1], p[2]) for p in P]
        for i, (A, B, kind) in enumerate(zip(R, R[1:], ("labio", "conducto0", "conducto", "negro"))):
            for k in range(n - 1):
                P = [A[k], A[k + 1], B[k + 1], B[k]]; q = med(P); ci = (q[0], q[1] + 1, q[2]) if i == 0 else tuple(2 * a - b for a, b in zip(q, (c[0] + (R[i][0][0] - L[0][0]), q[1], c[2])))
                cara(S, m(P), kind, (sx * ci[0], ci[1], ci[2]), None if i != 1 else "cond_%d_%d" % (sx, 0 if k < 6 else 1 if k < 10 else 2), i != 1)
        K = R[-1] + [(.25, R[-1][-1][1], -.60), (.25, R[-1][0][1], .05)]; z = (.9, 6.8, -.28)                                  # fondo del conducto
        for a, b in zip(K, K[1:] + K[:1]): cara(S, m([a, b, z]), "negro", (sx * .9, 9, -.3), None, True)

def pieza(S, sx, xs, f0, f1, nf, nom, giro=0.0, bisagra=0, kinds=("ala", "ala_inf"), tapas=(1, 1, 1, 1)):
    """Trozo de ala entre las fracciones de cuerda f0(x) y f1(x), girado 'giro' grados alrededor de su borde de delante (bisagra 0) o de atras (1); + = borde de atras hacia abajo.
    tapas: cierra dentro, fuera, delante y detras."""
    c_, s_ = math.cos(math.radians(giro)), math.sin(math.radians(giro))
    def P(x, f, lado, fb):
        a, b = lin(ATAQUE, x), lin(SALIDA, x); S_ = lambda f: a + (b - a) * f; H = lambda f: lin(ATAQUE, x, 2) + (lin(SALIDA, x, 2) - lin(ATAQUE, x, 2)) * f
        s, h = S_(f), H(f) + lado * max(.006, perfil(f) * lin(GRUESO, x)); sb, hb = S_(fb), H(fb); ds, dh = s - sb, h - hb; return (sx * x, sb + ds * c_ + dh * s_, hb - ds * s_ + dh * c_)
    F = lambda x: [f0(x) + (f1(x) - f0(x)) * (t ** 1.7 if f0(x) < .001 else t) for t in (k / nf for k in range(nf + 1))]; fb = f1 if bisagra else f0
    R = {l: [[P(x, f, l, fb(x)) for f in F(x)] for x in xs] for l in (1, -1)}
    for l, kind in zip((1, -1), kinds):
        for A, B in zip(R[l], R[l][1:]):
            for k in range(nf): q = med([A[k], B[k + 1]]); cara(S, [A[k], A[k + 1], B[k + 1], B[k]], kind, (q[0], q[1], q[2] - l), "%s_%d_%d" % (nom, sx, l))
    for si, j, o in ((tapas[0], 0, 1), (tapas[1], -1, -2)):
        if si:
            for k in range(nf): q = med(R[1][o]); cara(S, [R[1][j][k], R[1][j][k + 1], R[-1][j][k + 1], R[-1][j][k]], "hueco" if si == 1 else kinds[0], q, None, True)
    for si, k, d in ((tapas[2], 0, 1), (tapas[3], -1, -1)):
        if si:
            for j in range(len(xs) - 1): q = R[1][j][k]; cara(S, [R[1][j][k], R[1][j + 1][k], R[-1][j + 1][k], R[-1][j][k]], "hueco" if si == 1 else "borde", (q[0], q[1] + d, q[2]), None, True)
cuerda = lambda x: lin(SALIDA, x) - lin(ATAQUE, x)
FL = lambda x: .40 / cuerda(x); FT = lambda x: 1 - lin([(2.4, .86), (4.05, .74), (5.70, .56)], x) / cuerda(x)          # bisagras del borde de ataque y de los alerones
CERO, UNO = (lambda x: 0.0), (lambda x: 1.0)
ALERON, PUNTA = ((2.50, 4.05), (4.10, 5.68)), 5.74                                       # alerones y arranque de la punta giratoria
def tramo(a, b, n): return [a + (b - a) * k / n for k in range(n + 1)]
def ala(S, sx):
    e = .012; mas = lambda f, d: (lambda x: f(x) + d / cuerda(x))
    pieza(S, sx, [1.95, 2.2, 2.50 - e], CERO, UNO, 12, "ala0", tapas=(0, 1, 0, 2)); pieza(S, sx, tramo(2.50 - e, 5.72, 7), mas(FL, e), mas(FT, -e), 8, "ala1")
    pieza(S, sx, tramo(2.50 + e, 5.70, 7), CERO, mas(FL, -e), 5, "ataque", 3.0 * -1, 1)                                # borde de ataque movil, algo caido
    for k, (a, b) in enumerate(ALERON): pieza(S, sx, tramo(a + e, b - e, 4), mas(FT, e), UNO, 3, "aleron%d" % k, (3.5, 2.0)[k], tapas=(1, 1, 1, 2))
    pieza(S, sx, [PUNTA + e, 6.1, 6.5, 6.8, 7.0], CERO, UNO, 9, "punta", -4.0, tapas=(1, 2, 0, 2))                        # punta giratoria, como la del J-50
    # carenas de los mandos de los alerones, bajo el ala (F-22)
    for x, r, d, s0, s1 in ((3.28, .135, .105, 11.15, 12.86), (4.90, .105, .080, 11.35, 12.62)):
        R = []
        for t, g in ((0, .02), (.08, .38), (.22, .78), (.42, 1), (.62, .97), (.80, .70), (.93, .34), (1, .03)):
            s = s0 + (s1 - s0) * t; R.append([(sx * (x + r * g * math.cos(a)), s, ala_h(x, min(s, lin(SALIDA, x) - .05), -1) + .03 - .065 * max(0, (t - .55) / .45) - (d + .03) * g * math.sin(a)) for a in (math.pi * k / 8 for k in range(9))])
        for A, B in zip(R, R[1:]):
            for k in range(8): cara(S, [A[k], A[k + 1], B[k + 1], B[k]], "ala_inf", (sx * x, med([A[k], B[k]])[1], .1), "carena_%d_%d" % (sx, int(x)))

def plano(S, E, kind, nom, tipos=None, prf=PERFIL, tapas=(0, 2)):
    """Plano de cola: estaciones (borde de ataque, borde de salida, grueso, direccion del grueso) con el perfil dado."""
    for lado in (1, -1):
        L = [[tuple(a[i] + (b[i] - a[i]) * f + lado * nz[i] * g * t for i in range(3)) for f, g in prf] for a, b, t, nz in E]
        for A, B, e0, e1 in zip(L, L[1:], E, E[1:]):
            c = med([e0[0], e0[1], e1[0], e1[1]]); nz = e0[3]
            for k in range(len(prf) - 1): cara(S, [A[k], A[k + 1], B[k + 1], B[k]], (tipos or {}).get(lado, kind), tuple(c[i] - lado * nz[i] for i in range(3)), "%s_%d" % (nom, lado))
    for si, e, o in ((tapas[0], E[0], E[1]), (tapas[1], E[-1], E[-2])):
        if si: a, b, t, nz = e; U, D = [[tuple(a[i] + (b[i] - a[i]) * f + l * nz[i] * g * t for i in range(3)) for f, g in prf] for l in (1, -1)]; cara(S, U + D[::-1], "hueco" if si == 1 else kind, med([o[0], o[1]]), None, True)
    a, b, t, nz = zip(*E)
    for p, q, u, v, m, w in zip(b, b[1:], t, t[1:], nz, nz[1:]):                            # canto de salida
        g = prf[-1][1]; cara(S, [tuple(p[i] + m[i] * g * u for i in range(3)), tuple(q[i] + w[i] * g * v for i in range(3)), tuple(q[i] - w[i] * g * v for i in range(3)), tuple(p[i] - m[i] * g * u for i in range(3))], "borde", tuple(v - (0, 1, 0)[i] for i, v in enumerate(p)), None, True)
# Deriva: la cara exterior sigue el costado del cuerpo. Estaciones: borde de ataque, borde de salida y grueso. El pie es fijo y el resto gira entero, con una rendija en medio.
DERIVA = [((1.62, 12.75, -.30), (1.38, 16.17, -.085), .26), ((1.97, 13.20, -.165), (1.50, 16.28, -.05), .24), ((2.13, 13.39, -.085), (1.69, 16.43, .005), .215), ((2.35, 13.66, .03), (1.95, 16.64, .085), .19), ((2.85, 14.27, .29), (2.58, 17.14, .27), .15), ((3.36, 14.88, .57), (3.16, 17.60, .44), .11), ((3.985, 15.641, .868), (4.102, 17.115, .939), .05)]
def deriva(S, sx):
    n = sg.norm((-.47, 0, .883)); M_ = lambda D: [((sx * a[0], a[1], a[2]), (sx * b[0], b[1], b[2]), t, (sx * n[0], n[1], n[2])) for a, b, t in D]
    k = tuple(lerp(p, q, .085) if i < 2 else p + (q - p) * .085 for i, (p, q) in enumerate(zip(DERIVA[2], DERIVA[3]))); T = {1: "deriva", -1: "deriva_ext"}
    plano(S, M_(DERIVA[:3]), "deriva", "pie_%d" % sx, T, tapas=(0, 1)); plano(S, M_([k] + DERIVA[3:]), "deriva", "der_%d" % sx, T, tapas=(1, 2))

# Toberas planas orientables (F-22, J-50): dos aletas en punta, arriba y abajo, en dos tramos, y paredes a los lados
def tobera(S, sx):
    Xs = (-1, -.75, -.5, -.25, 0, .25, .5, .75, 1); X = lambda q, s: sx * (.68 + .48 * q * (1 - .07 * (s - 15.62))); fin_ = lambda q: 16.40 + .46 * (1 - abs(q)); S1 = 16.10
    def H(q, s, l):                                                                        # altura de la chapa de fuera: l = 1 arriba, -1 abajo
        a, b, c = (.345 - .045 * q * q, .270 - .035 * q * q, -.255) if l > 0 else (-.560 + .02 * q * q, -.480 + .02 * q * q, .285)
        return a + (b - a) * (s - 15.62) / (S1 - 15.62) if s <= S1 else b + c * (s - S1) * (1 + .12 * (s - S1))
    for l in (1, -1):
        for A, B, k0 in zip(Xs, Xs[1:], range(8)):
            o = lambda P: tuple(v - (0, 0, l * 5)[i] for i, v in enumerate(med(P)))
            P = [(X(q, s), s, H(q, s, l)) for q, s in ((A, 15.62), (B, 15.62), (B, S1), (A, S1))]; cara(S, P, "metal0", o(P), "tobA_%d_%d" % (sx, l))
            for t0, t1 in ((0, .34), (.34, .67), (.67, 1)):
                f = lambda q, t: S1 + .018 + (fin_(q) - S1 - .018) * t; P = [(X(q, f(q, t)) , f(q, t), H(q, f(q, t), l) - l * .014) for q, t in ((A, t0), (B, t0), (B, t1), (A, t1))]; cara(S, P, "metal1", o(P), "tobB_%d_%d" % (sx, l))
                P = [(p[0], p[1], p[2] - l * .055) for p in P]; cara(S, P, "forro", tuple(v + (0, 0, l * 5)[i] for i, v in enumerate(med(P))), "tobC_%d_%d" % (sx, l))
            P = [(X(q, fin_(q)), fin_(q), H(q, fin_(q), l) - l * d) for q, d in ((A, .014), (B, .014), (B, .069), (A, .069))]; cara(S, P, "borde_metal", (sx * .68, 15, med(P)[2]), None, True)
            P = [(X(q, S1), S1, H(q, S1, l) - l * d) for q, d in ((A, 0), (B, 0), (B, .03), (A, .03))]; cara(S, P, "negro", (sx * .68, 15, med(P)[2]), None, True)
            P = [(X(q, s) if s > 15.5 else sx * (.68 + .36 * q), s, H(q, s, l) - l * d if s > 15.5 else -.10 + l * .30) for q, s, d in ((A, S1 + .018, .069), (B, S1 + .018, .069), (B, 15.2, 0), (A, 15.2, 0))]; cara(S, P, "garganta", tuple(v + (0, 0, l * 5)[i] for i, v in enumerate(med(P))), "tobD_%d" % sx)
    for e in (1, -1):                                                                      # paredes de los lados
        C = ((15.62, .30), (16.10, .235), (16.45, .10), (16.72, -.06), (16.72, -.13), (16.45, -.30), (16.10, -.46), (15.62, -.54)); x = lambda s, d: X(e * (1 - d), s)
        for d, k_, o in ((0, "metal2", -e), (.11, "forro", e)):
            P = [(x(s, d), s, h) for s, h in C]; c = (med(P)[0] + sx * o, 16.1, -.1)
            for a, b in ((0, 7), (1, 6), (2, 5)): cara(S, [P[a], P[a + 1], P[b - 1], P[b]], k_, c, "tobE_%d_%d_%d" % (sx, e, d > 0))
        for (s0, h0), (s1, h1) in zip(C, C[1:]): cara(S, [(x(s0, 0), s0, h0), (x(s1, 0), s1, h1), (x(s1, .11), s1, h1), (x(s0, .11), s0, h0)], "borde_metal", (x(s0, .05), 15.9, -.1), None, True)
        P = [(x(15.62, .11), 15.62, .27), (sx * (.68 + .36 * e), 15.2, .20), (sx * (.68 + .36 * e), 15.2, -.40), (x(15.62, .11), 15.62, -.50)]; cara(S, P, "garganta", (sx * (.68 + 3 * e), 15.4, -.1), "tobD_%d" % sx)
        P = [(x(15.62, .11), 15.62, .27), (x(16.12, .11), 16.12, .22), (x(16.12, .11), 16.12, -.44), (x(15.62, .11), 15.62, -.50)]; cara(S, P, "garganta", (sx * (.68 + 3 * e), 15.4, -.1), "tobD_%d" % sx)
    cara(S, [(sx * (.68 + a), 15.21, -.10 + b) for a, b in ((-.37, .31), (.37, .31), (.37, -.31), (-.37, -.31))], "quemador", (sx * .68, 14, -.1), "tobF_%d" % sx)

def suelo(s, x):
    """Altura de la piel de abajo del morro en (x, s)."""
    return lin(sorted(abajo(s)), abs(x))
def sensores(S):
    """Ventana facetada de sensores bajo el morro (F-35, J-50), dos bultos de antenas detras de la cabina (J-50) y las sondas de aire del morro."""
    T = [(0, 1.50), (.17, 1.74), (.155, 2.24), (0, 2.44)]; F = [(0, 1.70), (.105, 1.83), (.095, 2.12), (0, 2.22)]; hf = curva(QUILLA, 1.95) - .085
    for sx in (1, -1):
        for k in range(3):
            A, B, C, D = T[k], T[k + 1], F[k + 1], F[k]; P = [(sx * A[0], A[1], suelo(*A[::-1]) + .012), (sx * B[0], B[1], suelo(*B[::-1]) + .012), (sx * C[0], C[1], hf), (sx * D[0], D[1], hf)]
            c = (0, 1.95, hf + .12); cara(S, P, "gris", c, "eots%d_%d" % (sx, k), esc=1.45)
            if k < 2:
                m = med(P); G = [tuple(m[i] + (p[i] - m[i]) * .74 for i in range(3)) for p in P]; n = sg.norm(sg.cross(sg.sub(P[1], P[0]), sg.sub(P[2], P[0]))); n = n if sg.dot(n, sg.sub(m, c)) > 0 else sg.mul(n, -1); cara(S, [sg.add(p, sg.mul(n, .004)) for p in G], "optica", c, "eotsv%d_%d" % (sx, k), esc=1.45)
        cara(S, [(sx * a, s, hf) for a, s in F], "gris", (0, 1.95, 0), "eotsf", esc=1.45)
        R = []
        for t, g in ((0, .02), (.15, .55), (.35, .95), (.6, 1), (.8, .6), (1, .02)):
            s = 5.72 + .85 * t; R.append([(sx * (.34 + .10 * g * math.cos(a)), s, lomo_h(s, .34 + .10 * g * math.cos(a)) - .006 + .055 * g * math.sin(a)) for a in (math.pi * k / 6 for k in range(7))])
        for i, (A, B) in enumerate(zip(R, R[1:])):
            for k in range(6): cara(S, [A[k], A[k + 1], B[k + 1], B[k]], "lomo", (sx * .34, med([A[k], B[k]])[1], .3), "bulto_%d" % sx, esc=1.45)
        for s, f in ((1.62, .16), (1.98, .30)):
            p = [q for q in abajo(s)]; x, h = lerp(p[1], p[2], f); a, b, c_ = (sx * x, s, h), (sx * (x + .05), s - .01, h - .02), (sx * (x + .055), s - .17, h - .02)
            for P0, P1, r0, r1 in ((a, b, .012, .010), (b, c_, .010, .003)):
                ax = sg.norm(sg.sub(P1, P0)); u = sg.norm(sg.cross(ax, (0, 0, 1))); v = sg.cross(ax, u); A, B = [[tuple(P[i] + r * (math.cos(w) * u[i] + math.sin(w) * v[i]) for i in range(3)) for w in (2 * math.pi * k / 5 for k in range(5))] for P, r in ((P0, r0), (P1, r1))]
                for k in range(5): cara(S, [A[k], A[(k + 1) % 5], B[(k + 1) % 5], B[k]], "oscuro", med([P0, P1]), None, True)

def build():
    S = sg.Ship(); fuselaje(S); cuerpo(S); tomas(S); sensores(S)
    for sx in (1, -1): ala(S, sx); deriva(S, sx); tobera(S, sx)
    return S

def normales(verts, corte=.80):
    """En cada punto se promedian las normales de las caras vecinas que forman poco angulo; los cantos quedan vivos."""
    G = {}; base = corte
    for v in verts: G.setdefault(tuple(round(c, 1) for c in v["pos"]), []).append(v)
    for pos, g in G.items():
        x, s, h = m3(pos); x = abs(x); corte = base
        if s < FUS1 + .01 and abs(x - curva(ARISTA, s)) < .012 and abs(h - curva(ARISTA, s, 2)) < .012: corte = .995                      # la arista del morro queda viva hasta la toma
        elif 5.0 < s < 9.5 and h < -.16: corte = .55                                     # debajo de la toma y del arranque del ala, redondeado
        N = list({tuple(round(c, 4) for c in v["normal"]) for v in g})
        for v in g: n = v["normal"]; v["_n"] = sg.norm(tuple(map(sum, zip(*[m for m in N if sg.dot(m, n) > corte])))) if len(N) > 1 else n
    for v in verts: v["normal"] = v.pop("_n")

# ----------------------------------------------------------------------------- pintura
# Como los aviones furtivos de verdad: gris medio con manchas mas oscuras de borde difuso, bordes de ataque y de salida claros (material absorbente), cintas claras en
# diente de sierra alrededor de los paneles, chapas con tonos algo distintos, regueros, hollin y oclusion de la luz calculada sobre el propio modelo.
# El FCAS no existe todavia: numeral 14-01 (Ala 14, Albacete), matricula C.17-01, paneles, bodegas y puertas del tren son inventados.
G1, OSC, CLARA, RADOMO, CLARO = (121, 122, 119), (95, 97, 97), (164, 166, 163), (113, 114, 112), (194, 196, 193)
ROJO, AMARILLO = (150, 56, 52), (196, 160, 74)
COLOURS = {"gris": G1, "lomo": G1, "cristal": (60, 56, 48), "marco": (154, 156, 153), "ala": G1, "ala_inf": G1, "deriva": G1, "deriva_ext": G1, "labio": (140, 144, 147), "conducto0": (92, 95, 98), "conducto": (44, 46, 49), "negro": (16, 17, 19), "oscuro": (30, 31, 34),
           "borde": (128, 132, 135), "hueco": (46, 48, 52), "optica": (70, 84, 104), "metal0": (128, 112, 96), "metal1": (168, 163, 152), "metal2": (118, 112, 104), "borde_metal": (150, 144, 134), "forro": (110, 100, 88), "garganta": (46, 42, 39), "quemador": (26, 24, 24)}
COLOURS.update({k + "_top": v for k, v in list(COLOURS.items())})
PLAIN, GRIME = set(COLOURS), 0.3
BRILLOS = {"cristal": 150, "optica": 140, "metal0": 50, "metal1": 62, "metal2": 50, "forro": 26, "garganta": 10, "quemador": 8, "conducto0": 18, "conducto": 8}         # brillo de cada pieza (0 a 255); el resto, PIEL
PIEL, GLOSS = 30, None
FUENTE = next((f for f in ("/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf", "/usr/share/fonts/TTF/DejaVuSansCondensed-Bold.ttf", sg.FONT) if os.path.exists(f)), sg.FONT)
K = 2                                                                                     # se pinta al doble de tamaño y se reduce

def brillo(size):
    """Mapa de brillo (SREF) que acompaña a la ultima textura pintada."""
    g = GLOSS.resize(size, Image.BOX) if GLOSS else Image.new("L", size, PIEL); return Image.merge("RGBA", (g, g, g, Image.new("L", size, 255)))

class Pintor:
    """Pinta punto a punto: cada pixel del atlas conoce su sitio en el avion (x, s, h), la cara a la que pertenece y su tipo."""
    def __init__(self, size, charts, density):
        W = size * K; d = density * K; self.W = W; self.X = np.zeros((W, W, 3), np.float32); self.F = np.zeros((W, W), np.int32); nor, kin = [(0, 0, 0)], [""]; caras = []
        for c in charts:
            if c.get("liso"): continue
            R, U = np.array(c["R"], float), np.array(c["U"], float); w = np.cross(R, U); kd = d * c["k"]
            for f in c["faces"]:
                nor.append(f["n"]); kin.append(f["kind"]); P = np.array(f["pts"], float); px = np.stack([(c["px"] * K + (P @ R - c["x0"]) * kd), c["py"] * K + (c["y1"] - P @ U) * kd], 1); caras.append((c, f, px, len(nor) - 1, R, U, w, kd))
        for g in (9, 0):                                                                  # primero con margen y despues cada cara en su sitio
            for c, f, px, n, R, U, w, kd in caras:
                x0, y0 = np.maximum(np.floor(px.min(0)).astype(int) - g - 1, 0); x1, y1 = np.minimum(np.ceil(px.max(0)).astype(int) + g + 2, W)
                if x1 <= x0 or y1 <= y0: continue
                m = Image.new("L", (int(x1 - x0), int(y1 - y0)), 0); D = ImageDraw.Draw(m); q = [tuple(v) for v in px - (x0, y0)]; D.polygon(q, fill=1)
                if g: D.line(q + q[:2], fill=1, width=g)
                yy, xx = np.nonzero(np.asarray(m)); gx, gy = xx + x0, yy + y0; r, u = (gx + .5 - c["px"] * K) / kd + c["x0"], c["y1"] - (gy + .5 - c["py"] * K) / kd
                N = np.array(f["n"], float); p0 = np.array(f["pts"][0], float); nw = N @ w; B = r[:, None] * R + u[:, None] * U
                if abs(nw) > .05: B = B + (((N @ p0) - B @ N) / nw)[:, None] * w
                self.X[gy, gx] = B; self.F[gy, gx] = n
        self.ok = self.F > 0; self.iy, self.ix = np.nonzero(self.ok); X = self.X[self.ok]; self.x, self.s, self.h = X[:, 0] / M, (X[:, 1] - MORRO) / M, (X[:, 2] - Z0) / M; f = self.F[self.ok]; del self.X, self.F
        self.n = np.array(nor, np.float32)[f]; kk = sorted(set(kin)); self.k = np.array([kk.index(v) for v in kin], np.int16)[f]; self.kk = kk
        self.col = np.array([COLOURS.get(v, G1) for v in kk], np.float32)[self.k]
    def es(self, *kinds): return np.isin(self.k, [self.kk.index(v) for v in kinds if v in self.kk])
    def mezcla(self, i, col, a):
        a = np.clip(a, 0, 1)[:, None]; self.col[i] = self.col[i] * (1 - a) + np.asarray(col, np.float32) * a
    def linea(self, sel, u, v, P, ancho, col=None, k=.80, a=1.0):
        """Linea quebrada P en las coordenadas (u, v) de los puntos sel; sin color, oscurece lo que hay (k)."""
        g = ancho / 2 + .008; best = None; U, V_ = u[sel], v[sel]
        for (a0, b0), (a1, b1) in zip(P, P[1:]):
            i = np.nonzero((U > min(a0, a1) - g) & (U < max(a0, a1) + g) & (V_ > min(b0, b1) - g) & (V_ < max(b0, b1) + g))[0]
            if not len(i): continue
            du, dv = a1 - a0, b1 - b0; t = np.clip(((U[i] - a0) * du + (V_[i] - b0) * dv) / max(1e-9, du * du + dv * dv), 0, 1); d = np.hypot(U[i] - a0 - t * du, V_[i] - b0 - t * dv)
            al = np.clip((ancho / 2 - d) / .008 + .5, 0, 1) * a; j = al > 0; q = sel[i[j]]; self.mezcla(q, self.col[q] * k if col is None else col, al[j])
    def poli(self, sel, u, v, P, col, a=1.0):
        """Poligono convexo relleno."""
        U, V_ = u[sel], v[sel]; c = np.mean(P, 0); d = np.full(len(sel), 9.0)
        for (a0, b0), (a1, b1) in zip(P, P[1:] + P[:1]):
            nx, ny = -(b1 - b0), a1 - a0; l = math.hypot(nx, ny); nx, ny = nx / l, ny / l
            if (c[0] - a0) * nx + (c[1] - b0) * ny < 0: nx, ny = -nx, -ny
            d = np.minimum(d, (U - a0) * nx + (V_ - b0) * ny)
        al = np.clip(d / .008 + .5, 0, 1) * a; j = al > 0; self.mezcla(sel[j], col, al[j])
    def disco(self, sel, u, v, c, r, col, a=1.0):
        al = np.clip((r - np.hypot(u[sel] - c[0], v[sel] - c[1])) / .008 + .5, 0, 1) * a; j = al > 0; self.mezcla(sel[j], col, al[j])
    def escarapela(self, sel, u, v, c, r):
        for q, col in ((1, ROJO), (.70, AMARILLO), (.36, ROJO)): self.disco(sel, u, v, c, r * q, col)
    def texto(self, sel, u, v, t, c, alto, eu, ev, col=CLARO, a=1.0):
        """Texto centrado en c; eu y ev: direcciones de lectura y de arriba en el plano (u, v)."""
        f = ImageFont.truetype(FUENTE, 120); b = f.getbbox(t); m = Image.new("L", (b[2] - b[0] + 8, b[3] - b[1] + 8), 0); ImageDraw.Draw(m).text((4 - b[0], 4 - b[1]), t, fill=255, font=f); A = np.asarray(m, np.float32) / 255; e = alto / (b[3] - b[1])
        du, dv = u[sel] - c[0], v[sel] - c[1]; X = (du * eu[0] + dv * eu[1]) / e + m.width / 2; Y = m.height / 2 - (du * ev[0] + dv * ev[1]) / e; i = np.nonzero((X >= 0) & (X < m.width - 1) & (Y >= 0) & (Y < m.height - 1))[0]
        if not len(i): return
        r = max(1, int(.5 / (self.ppm * e)))                                              # se promedia lo que ocupa un pixel
        if r > 1:
            from PIL import ImageFilter
            A = np.asarray(m.filter(ImageFilter.BoxBlur(r)), np.float32) / 255
        al = A[Y[i].astype(int), X[i].astype(int)] * a; self.mezcla(sel[i], col, al)

def sierra(a, b, n, alto):
    """Linea en dientes de sierra de a a b (n dientes de la altura dada), como los bordes de las puertas de un avion furtivo."""
    L = [a]; dx, dy = b[0] - a[0], b[1] - a[1]; l = math.hypot(dx, dy); nx, ny = -dy / l, dx / l
    for k in range(n): t0, t1 = (k + .5) / n, (k + 1) / n; L += [(a[0] + dx * t0 + nx * alto, a[1] + dy * t0 + ny * alto), (a[0] + dx * t1, a[1] + dy * t1)]
    return L
def puerta(x0, x1, s0, s1, n=2, alto=.10): return sierra((x0, s0), (x1, s0), n, -alto) + sierra((x1, s1), (x0, s1), n, -alto) + [(x0, s0)]
def dist_borde(u, v, P):
    """Distancia de cada punto (u, v) a la linea quebrada P."""
    d = np.full(len(u), 9.0, np.float32)
    for (a0, b0), (a1, b1) in zip(P, P[1:]): du, dv = a1 - a0, b1 - b0; t = np.clip(((u - a0) * du + (v - b0) * dv) / max(1e-9, du * du + dv * dv), 0, 1); d = np.minimum(d, np.hypot(u - a0 - t * du, v - b0 - t * dv))
    return d

class Ruido:
    """Ruido suave en el espacio: la misma mancha cae en el mismo sitio del avion aunque la textura este partida."""
    def __init__(self, semilla): self.g = np.random.default_rng(semilla).random((32, 32, 32)).astype(np.float32) * 2 - 1
    def __call__(self, x, y, z):
        q = [np.asarray(v, np.float32) for v in (x, y, z)]; i = [np.floor(v).astype(np.int32) for v in q]; f = [v - j for v, j in zip(q, i)]; f = [t * t * (3 - 2 * t) for t in f]; o = 0
        for a in (0, 1):
            for b in (0, 1):
                for c in (0, 1): o = o + self.g[(i[0] + a) & 31, (i[1] + b) & 31, (i[2] + c) & 31] * (f[0] if a else 1 - f[0]) * (f[1] if b else 1 - f[1]) * (f[2] if c else 1 - f[2])
        return o

def oclusion(T, n=110, paso=4, celda=.045):
    """Cuanta luz del cielo llega a cada punto: se mira el avion desde n direcciones y se cuenta desde cuantas se ve."""
    W = T.W; ok = np.zeros((W, W), bool); ok[T.iy, T.ix] = True; idx = np.full((W, W), -1, np.int32); idx[T.iy, T.ix] = np.arange(len(T.iy)); j = idx[::paso, ::paso]; m = j >= 0; q = j[m]
    P = np.stack([T.x[q], T.s[q], T.h[q]], 1).astype(np.float32); N = T.n[q]; P0 = P + N * .02; num, den = np.zeros(len(q), np.float32), np.zeros(len(q), np.float32); G = int(26 / celda)
    for k in range(n):
        z = 1 - 2 * (k + .5) / n; r = math.sqrt(1 - z * z); a = math.pi * (1 + 5 ** .5) * k; d = np.array((r * math.cos(a), r * math.sin(a), z), np.float32); u = np.cross(d, (0, 0, 1) if abs(z) < .9 else (1, 0, 0)); u /= np.linalg.norm(u); v = np.cross(d, u)
        C = lambda X: np.clip(((X @ u.astype(np.float32)) / celda + G / 2).astype(np.int32), 1, G - 2) * G + np.clip(((X @ v.astype(np.float32) - 8 * v[1]) / celda + G / 2).astype(np.int32), 1, G - 2)
        c = C(P); dp = P @ d; Z = np.full(G * G, -99, np.float32); np.maximum.at(Z, c, dp); w = np.maximum(N @ d, 0); ve = (P0 @ d) > Z[C(P0)] - .07; num += w * ve; den += w
    ao = num / np.maximum(den, 1e-6); A = np.zeros(m.shape, np.float32); A[m] = ao; M_ = m.astype(np.float32)
    for _ in range(3):                                                                    # rellena alrededor de cada pieza antes de ampliar
        S_, C_ = np.zeros_like(A), np.zeros_like(A)
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1): S_ += np.roll(A * M_, (dy, dx), (0, 1)); C_ += np.roll(M_, (dy, dx), (0, 1))
        nuevo = (M_ == 0) & (C_ > 0); A[nuevo] = S_[nuevo] / C_[nuevo]; M_[nuevo] = 1
    return np.asarray(Image.fromarray(A).resize((W, W), Image.BILINEAR))[T.iy, T.ix]

def cabina(T, q):
    """Lo que se ve a traves del cristal: consolas, pantalla, asiento y piloto (el interior del F-35B del mod), con el tinte dorado y el reflejo del cielo."""
    ss = np.linspace(CAB0, CAB1, 240); tb = [np.array([curva(CABINA, v) for v in ss]), np.array([curva(CABINA, v, 2) for v in ss]), np.array([curva(LOMO, v) for v in ss])]
    def alto(x, s): xe, he, t = [np.interp(s, ss, b) for b in tb]; v = np.clip(np.abs(x) / np.maximum(xe, 1e-3), 0, .999); return he + (t - he) * (1 - v ** 2.1) ** .88
    x, s, h = T.x[q].astype(np.float64), T.s[q].astype(np.float64), T.h[q].astype(np.float64); e = .012; N = np.stack([-(alto(x + e, s) - alto(x - e, s)) / (2 * e), -(alto(x, s + e) - alto(x, s - e)) / (2 * e), np.ones(len(x))], 1); N /= np.linalg.norm(N, axis=1)[:, None]
    L = np.array([.35, -.40, .84]); L /= np.linalg.norm(L); V = N + (0, -.12, .75); V /= np.linalg.norm(V, axis=1)[:, None]; d = -V; P = np.stack([x, s - .52, h + .30], 1)           # al sistema del F-35B
    col = np.empty(P.shape); col[:] = (26, 26, 29); best = np.full(len(P), 9.0)
    def pinta(t, ok, n, c):
        m = ok & (t > .005) & (t < best); best[m] = t[m]; sh = .45 + .75 * np.clip((n[m] * L).sum(1), 0, 1); col[m] = np.asarray(c(P[m] + d[m] * t[m, None]) if callable(c) else np.broadcast_to(c, (m.sum(), 3))) * sh[:, None]
    def elip(c, r, color):
        c, r = np.array(c), np.array(r); o = (P - c) / r; k = d / r; a = (k * k).sum(1); b = (o * k).sum(1); cc = (o * o).sum(1) - 1; D = b * b - a * cc; t = (-b - np.sqrt(np.maximum(D, 0))) / a; n = (o + k * t[:, None]) / r; n /= np.linalg.norm(n, axis=1)[:, None] + 1e-9; pinta(t, D > 0, n, color)
    def caja(c, r, color):
        c, r = np.array(c), np.array(r); k = np.where(np.abs(d) < 1e-6, 1e-6, d); t0, t1 = (c - r - P) / k, (c + r - P) / k; a, b = np.minimum(t0, t1), np.maximum(t0, t1); te, ts = a.max(1), b.min(1); n = np.zeros(P.shape); j = a.argmax(1); n[np.arange(len(P)), j] = -np.sign(k[np.arange(len(P)), j]); pinta(te, te < ts, n, color)
    for sx in (1, -1): caja((sx * .42, 3.05, .42), (.13, .95, .20), (64, 65, 68)); caja((sx * .42, 3.02, .625), (.09, .30, .008), (40, 41, 44))
    caja((0, 3.15, .20), (.30, .95, .05), (30, 30, 33)); elip((0, 2.46, .66), (.44, .46, .25), (34, 34, 37))
    caja((0, 2.84, .72), (.33, .03, .14), lambda p: np.where((np.abs(p[:, :1]) < .29) & (np.abs(p[:, 2:] - .73) < .095), np.where((np.abs(p[:, :1]) % .145 < .008), (24, 30, 34), (52, 108, 112)), (28, 28, 30)))
    caja((0, 3.80, .78), (.24, .14, .44), (52, 52, 50)); caja((0, 3.74, 1.16), (.17, .11, .11), (64, 66, 58)); caja((0, 4.18, .72), (.60, .14, .40), (54, 55, 58)); caja((0, 4.34, .90), (.50, .10, .24), (62, 64, 67))
    elip((0, 3.46, .80), (.23, .17, .31), (88, 100, 80)); elip((0, 3.33, .84), (.15, .10, .20), (112, 104, 72))
    for sx in (1, -1): elip((sx * .26, 3.42, .82), (.07, .10, .20), (84, 98, 76)); elip((sx * .28, 3.21, .67), (.05, .20, .055), (84, 98, 76)); elip((sx * .13, 3.08, .55), (.08, .32, .085), (78, 92, 72))
    elip((0, 3.35, 1.12), (.142, .158, .158), lambda p: np.where((p[:, 1:2] < 3.31) & (np.abs(p[:, 2:] - 1.10) < .085), (26, 24, 34), (150, 156, 150)))
    R = 2 * (N * V).sum(1)[:, None] * N - V; ciel = np.clip(R[:, 2:] * .5 + .5, 0, 1); cielo = np.array((126, 142, 158)) * (1 - ciel) + np.array((74, 98, 134)) * ciel
    fr = (.13 + .60 * (1 - np.clip((N * V).sum(1), 0, 1)) ** 2 + .10 * np.clip(1 - u_(N[:, 2]), 0, 1))[:, None]; c = (col * .42 + col.mean(1)[:, None] * .20) * np.array((1.0, .84, .56)) * (1 - fr) + cielo * fr * .85 + np.array((46, 27, 6)) * np.clip((N * V).sum(1), 0, 1)[:, None] ** 2        # capa dorada, como la del F-22
    b1 = np.exp(-((N @ (np.array((.42, -.16, .89)) / 1.0) - 1) / .010) ** 2)[:, None]; b2 = np.exp(-((N @ np.array((-.62, .10, .775)) - 1) / .020) ** 2)[:, None]; c = c * (1 - .50 * b1 - .16 * b2) + np.array((246, 236, 206)) * .50 * b1 + np.array((170, 186, 204)) * .16 * b2
    T.col[q] = c
def u_(v): return np.clip(v, 0, 1)

def extra(img, d, charts, density, to_px):
    global GLOSS
    size = img.size[0]; T = Pintor(size, charts, density); T.ppm = density * M * K; x, s, h = T.x, T.s, T.h; ax = np.abs(x); W = T.W; I = lambda m: np.nonzero(m)[0]; R1, R2, R3 = Ruido(3), Ruido(8), Ruido(21)
    piel_ = T.es("gris", "lomo", "marco", "ala", "ala_inf", "deriva", "deriva_ext"); sube, baja = T.n[:, 2] > .02, T.n[:, 2] < -.02
    arr, aba = I(T.es("lomo", "ala") & sube), I(T.es("gris", "ala_inf") & baja); lado = I(T.es("gris") & (np.abs(T.n[:, 0]) > .3) & (s < 5.4) & (ax < 1.15)); der_i, der_e = I(T.es("deriva")), I(T.es("deriva_ext")); cub, ala_a, ala_b = I(T.es("lomo") & sube), I(T.es("ala")), I(T.es("ala_inf"))
    esc = lambda i, k: T.col.__setitem__(i, T.col[i] * (k[:, None] if hasattr(k, "shape") else k))
    gl = np.full(len(x), PIEL, np.float32)
    for k_, v in BRILLOS.items(): gl[T.es(k_)] = v
    sm = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))
    # --- manchas oscuras de borde difuso, por arriba y en las derivas (como el F-22)
    def manchas(i, B, a=1.0, u=ax, v=s):
        f = np.full(len(i), -9, np.float32); wob = .42 * R1(x[i] * 1.3 + 5, s[i] * 1.0, h[i] * 1.3) + .13 * R2(x[i] * 4.5, s[i] * 3.5, h[i] * 4)
        for cx, cs, rx, rs, g in B: du, dv = u[i] - cx, v[i] - cs; p, q = du * math.cos(g) + dv * math.sin(g), dv * math.cos(g) - du * math.sin(g); f = np.maximum(f, 1 - np.hypot(p / rx, q / rs) + wob)
        T.mezcla(i, OSC, sm(-.10, .34, f) * a * .92); return f
    BA = [(1.56, 4.92)] + [(a, b) for a, b, _ in ATAQUE[1:]]; BS = [(a, b) for a, b, _ in SALIDA[1:]]; DA, DS = [(a[0], a[1]) for a, b, t in DERIVA[1:]], [(b[0], b[1]) for a, b, t in DERIVA[1:]]
    f = manchas(arr, [(1.05, 13.2, .62, 1.7, .05), (1.25, 7.6, .60, 1.05, -.55), (0, 9.9, .55, 1.25, 0), (.25, 11.9, .8, .5, .4), (.85, 4.7, .28, .85, 0)]); gl[arr] -= 7 * sm(0, .2, f)
    def contorno(q, borde_, dentro_, ancho):
        w_ = .30 * R1(x[q] * 1.25 + 3, s[q] * 1.15, h[q]) + .07 * R2(x[q] * 5, s[q] * 4, h[q] * 4); d_ = np.minimum(dist_borde(ax[q], s[q], borde_) - ancho, dentro_(ax[q], s[q])) + w_; T.mezcla(q, OSC, sm(-.07, .11, d_) * .92)
    j = arr[ax[arr] > 2.3]; contorno(j, BA + [BS[-1]] + BS[::-1], lambda a, b: np.minimum((a - 2.85) * .8, 1.9 - np.abs(b - 11.1)), .62)
    for q in (der_i, der_e): contorno(q, DA + DS[::-1], lambda a, b: (a - 2.25) * .9, .44)
    # --- chapas: cada una con su tono, separadas por juntas finas; en el ala siguen los largueros
    LEv = lambda a: np.interp(a, [v[0] for v in ATAQUE], [v[1] for v in ATAQUE]); TEv = lambda a: np.interp(a, [v[0] for v in SALIDA], [v[1] for v in SALIDA])
    def chapas(i, semilla, junta=.24, tono=.030):
        rg = np.random.default_rng(semilla); CX = np.array([0, .34, .62, 1.14, 1.70, 2.49, 3.28, 4.07, 4.90, 5.71, 7.3]); c = np.clip(np.searchsorted(CX, ax[i], "right") - 1, 0, 9); dx = np.minimum(ax[i] - CX[c], CX[c + 1] - ax[i]); dx[c == 0] = np.maximum(CX[1] - ax[i][c == 0], 0)
        en = ax[i] > 2.49; cu = np.maximum(TEv(ax[i]) - LEv(ax[i]), .2); v = np.where(en, (s[i] - LEv(ax[i])) / cu, s[i]); tn, dy = np.zeros(len(i), np.float32), np.full(len(i), 9, np.float32)
        for k_ in range(10):
            j = np.nonzero(c == k_)[0]
            if not len(j): continue
            E_ = np.array([0, .30, .52, .74, 1.01]) if k_ >= 5 else np.cumsum(np.r_[0, rg.uniform(.55, 1.35, 40)]); r_ = np.clip(np.searchsorted(E_, v[j], "right") - 1, 0, len(E_) - 2); ve = rg.random(len(E_) + 1) < .62; gr = np.cumsum(ve)[r_]; tn[j] = rg.uniform(-1, 1, len(E_) + 2)[gr]; e_ = cu[j] if k_ >= 5 else 1; dy[j] = np.minimum(np.where(ve[r_], v[j] - E_[r_], 9) * e_, np.where(ve[r_ + 1], E_[r_ + 1] - v[j], 9) * e_); dx[j] = np.where(rg.random(len(E_) + 2)[gr] < .30, 9, dx[j])
        esc(i, 1 + tono * tn); gl[i] += 3 * tn; al = np.clip((.007 - np.minimum(dx, dy)) / .008 + .5, 0, 1) * junta; T.mezcla(i, T.col[i] * .55, al)
    chapas(arr[s[arr] > 5.6], 5); chapas(aba[s[aba] > 6.3], 9); chapas(der_i, 12, .0, .02); chapas(der_e, 13, .0, .02); chapas(arr[s[arr] <= 5.6], 15, .0, .015)
    # --- veladura: nubes, vetas a lo largo del avion y grano
    i = I(piel_); v = .030 * R1(x[i] * 1.1, s[i] * .9, h[i] * 1.1) + .024 * R2(x[i] * 4, s[i] * 2.6, h[i] * 4) + .030 * R3(x[i] * 16, s[i] * .8, h[i] * 16) * sm(-.2, .6, R1(x[i] * .9 + 7, s[i] * .7, h[i])) + .016 * R2(x[i] * 42, s[i] * 42, h[i] * 42); esc(i, 1 + v); gl[i] += 90 * v
    # --- bordes claros de material absorbente
    def banda(i, dd, w, a=.92): T.mezcla(i, np.array(CLARA) * (1 + .04 * R2(x[i] * 6, s[i] * 6, h[i] * 6))[:, None], np.clip((w - dd) / .012 + .5, 0, 1) * a); T.mezcla(i, (70, 74, 79), np.clip((.008 - np.abs(dd - w)) / .008 + .5, 0, 1) * .55)
    for q in (arr, aba):
        j = q[(ax[q] > 1.2) & (s[q] < 13.4)]; hb = np.interp(s[j], [v[1] for v in ATAQUE], [v[2] for v in ATAQUE]); banda(j, np.hypot(dist_borde(ax[j], s[j], BA), h[j] - hb), .19); j = j[(ax[j] > 2.45)]; banda(j, dist_borde(ax[j], s[j], BS + [(7.0, 12.71)]), .15)
    for q in (der_i, der_e): banda(q, dist_borde(ax[q], s[q], DA), .17); banda(q, dist_borde(ax[q], s[q], [DA[-1]] + DS[::-1]), .15)
    j = cub[(s[cub] < 6.2) & (ax[cub] > .97) & (s[cub] > np.interp(ax[cub], (.985, 1.56), (FUS1, 4.92)) - .01)]; banda(j, dist_borde(ax[j], s[j], [IR[:2], IU[:2]]), .15)
    tras_ = s > np.interp(ax, (.35, 1.19, 1.56), (5.5, 5.20, 4.92)) - .01; j = aba[(s[aba] < 7.0) & (ax[aba] > .2) & tras_[aba]]; banda(j, dist_borde(ax[j], s[j], [IU[:2], IL[:2], FI[:2]]), .13)
    l = lambda q, P, w=.016, k=.70, col=None, a=1.0, u=ax, v=s: T.linea(q, u, v, P, w, col, k, a)
    cinta = lambda q, P, w=.055, a=.55, u=ax, v=s: T.linea(q, u, v, P, w, CLARA, 1, a)                       # cinta absorbente, clara
    # --- radomo, con su franja clara en diente de sierra
    for q in (arr, aba, lado):
        j = q[s[q] < 1.6]; P = sierra((0, 1.34), (.46, 1.34), 2, -.13); bo = np.interp(ax[j], [p[0] for p in P], [p[1] for p in P]); T.mezcla(j, RADOMO, np.clip((bo - s[j]) / .01 + .5, 0, 1) * .85); gl[j] = np.where(s[j] < bo, 40, gl[j]); cinta(j, [(a, b + .028) for a, b in P], .05, .8); l(j, P, .010, .55)
    # --- lomo: escalera de cintas en sierra (F-35), registro central, tomas auxiliares, rejillas y venteos (F-22)
    for c0 in (.13, .64, 1.16): cinta(cub, [(c0, 9.7), (c0, 15.1)])
    for k_ in range(9): s0 = 9.95 + .58 * k_; P = sierra((.13, s0), (.64, s0), 2, .07); cinta(cub, P, .045, .5); l(cub, P, .008, .72); P = sierra((.64, s0 + .22), (1.16, s0 + .22), 2, .07); cinta(cub, P, .045, .5); l(cub, P, .008, .72)
    P = sierra((0, 6.75), (.34, 6.75), 1, .10) + [(.34, 9.3)] + sierra((.34, 9.3), (0, 9.3), 1, -.10); cinta(cub, P, .05, .55); l(cub, P, .012, .62)
    hoyo = lambda q, P, c=(46, 48, 51), u=ax, v=s: (T.poli(q, u, v, [(a + (a - np.mean([p[0] for p in P])) * .16, b + (b - np.mean([p[1] for p in P])) * .16) for a, b in P], CLARA, .7), T.poli(q, u, v, P, c, .95))
    hoyo(cub, [(1.06, 6.15), (1.18, 6.10), (1.44, 6.62), (1.32, 6.67)]); hoyo(cub, [(.72, 6.35), (.86, 6.35), (.86, 6.62), (.72, 6.62)], (72, 75, 78)); hoyo(cub, [(1.80, 8.55), (1.92, 8.42), (2.04, 8.55), (2.04, 8.80), (1.92, 8.93), (1.80, 8.80)], (70, 74, 78)); T.poli(cub, ax, s, [(1.865, 8.67), (1.92, 8.60), (1.975, 8.67), (1.92, 8.75)], (20, 21, 23))
    for a0, b0 in ((.82, 13.30), (.30, 12.35)):
        P = [(a0, b0), (a0 + .26, b0 - .10), (a0 + .26, b0 + .34), (a0, b0 + .44)]; hoyo(cub, P, (38, 39, 42)); [l(cub, [(a0 + .01, b0 + .05 + .062 * i), (a0 + .25, b0 - .05 + .062 * i)], .018, 1, (92, 96, 100)) for i in range(7)]
    # sonda de repostaje plegada, solo a la derecha del morro (como el Eurofighter y el Rafale, sin tubo fijo)
    j = cub[x[cub] < 0]; P = [(.50, 2.05), (.62, 2.02), (.78, 3.55), (.68, 3.60), (.50, 2.05)]; cinta(j, P, .04, .5); l(j, P, .012, .5)
    # --- alas: refuerzos junto a los mandos y registros
    for q in (ala_a, ala_b):
        cu = lambda a, f: (a, float(LEv(a) + (TEv(a) - LEv(a)) * f))
        for a in (2.75, 3.85, 4.30, 5.45): cinta(q, [cu(a, .72), cu(a, 1 - .62 / cuerda(a) - .04)], .05, .45)
        cinta(q, [cu(a, 1 - lin([(2.4, .86), (4.05, .74), (5.70, .56)], a) / cuerda(a) - .016) for a in (2.52, 4.05, 5.68)], .045, .55); cinta(q, [cu(a, .44 / cuerda(a) + .012) for a in (2.52, 3.92, 4.18, 5.68)], .04, .45)
        P = [(5.98, 12.02), (6.10, 11.93), (6.22, 12.02), (6.22, 12.18), (6.10, 12.27), (5.98, 12.18), (5.98, 12.02)]; l(q, P, .012, .5); T.poli(q, ax, s, [(6.06, 12.05), (6.14, 12.05), (6.14, 12.15), (6.06, 12.15)], (60, 63, 67))      # eje de la punta giratoria
    # --- por abajo: bodega central y laterales, trenes, venteos de los motores
    def pta(q, x0, x1, s0, s1, n, al): P = puerta(x0, x1, s0, s1, n, al); cinta(q, P, .085, .62); l(q, P, .020, 1, (34, 35, 38))
    pta(aba, .025, .72, 7.15, 11.35, 3, .13); pta(aba, 1.00, 1.44, 7.5, 10.0, 2, .11); pta(aba, .02, .26, 3.30, 5.05, 1, .09); pta(aba, 1.30, 2.10, 10.55, 12.30, 3, .10); l(aba, [(0, 7.10), (0, 11.40)], .022, 1, (34, 35, 38)); l(aba, [(0, 3.3), (0, 5.05)], .018, 1, (34, 35, 38))
    for a0, b0 in ((.40, 12.5), (.92, 12.7), (.66, 13.5), (1.10, 13.7)): hoyo(aba, [(a0, b0), (a0 + .10, b0 - .13), (a0 + .20, b0), (a0 + .10, b0 + .13)], (36, 37, 40))
    for s0, w0 in ((6.55, .95), (14.55, .95)): P = sierra((0, s0), (w0, s0), 3, .10); cinta(aba, P, .05, .5); l(aba, P, .010, .6)
    # --- costados del morro: ventana grande de sensores (J-36), registros y panel de la electronica
    P = [(1.92, -.075), (2.52, -.085), (2.62, -.15), (2.50, -.225), (1.98, -.20), (1.86, -.135)]; c0 = (2.24, -.145); T.poli(lado, s, h, [(c0[0] + (a - c0[0]) * 1.16, c0[1] + (b - c0[1]) * 1.34) for a, b in P], CLARA, .8); T.poli(lado, s, h, P, (36, 42, 54)); j = lado[(s[lado] > 1.84) & (s[lado] < 2.64) & (h[lado] < -.07) & (h[lado] > -.23)]
    T.mezcla(j, (120, 140, 168), .40 * sm(-.16, -.09, h[j]) * (np.abs(T.col[j] - (36, 42, 54)).sum(1) < 30)); gl[j] = np.where(np.abs(T.col[j, 2] - T.col[j, 0]) > 12, 130, gl[j])
    P = [(2.95, -.24), (4.30, -.33), (4.95, -.30), (4.95, -.52), (4.2, -.50), (2.95, -.37), (2.95, -.24)]; cinta(lado, P, .05, .5, s, h); l(lado, P, .010, .55, None, 1, s, h); l(lado, [(1.45, -.20), (1.80, -.26)], .010, .7, None, 1, s, h)
    # --- cabina y sensor
    q = I(T.es("cristal")); cabina(T, q); q = I(T.es("optica")); t = sm(-.56, -.44, h[q]); T.col[q] = np.array((26, 28, 44)) * (1 - t[:, None]) + np.array((62, 52, 44)) * t[:, None]
    # --- toberas: calor pardo, petalos claros manchados, puntas quemadas
    q = I(T.es("metal0", "metal1", "metal2", "forro")); t = np.clip((s[q] - 15.6) / 1.25, 0, 1); esc(q, (1.06 - .20 * t) * (1 + .10 * R2(x[q] * 7, s[q] * 2.2, h[q] * 7) + .07 * R3(x[q] * 24, s[q] * 2, h[q] * 24))); T.mezcla(q, (72, 66, 66), .55 * sm(.25, .75, R1(x[q] * 3.2, s[q] * 4.2, h[q] * 3) * .5 + .5) * T.es("metal1")[q]); T.mezcla(q, (96, 74, 54), .35 * sm(.35, 0, t)); T.mezcla(q, (58, 62, 78), .35 * sm(.55, .9, t) * T.es("metal1")[q])
    for w in (.20, .44, .68, .92, 1.16): l(q, [(w, 15.6), (w + (.68 - w) * .05, 16.8)], .014, .5, None, .8)
    # --- oclusion de la luz
    ao = oclusion(T); k_ = np.where(piel_, .50 + .50 * np.clip((ao - .12) / .80, 0, 1) ** .8, .30 + .70 * np.clip(ao / .85, 0, 1)); k_[T.es("cristal")] = 1; esc(np.arange(len(x)), k_.astype(np.float32))
    # --- uso: regueros hacia atras, hollin, calor
    rg = np.random.default_rng(6)
    def reguero(q, a0, s0, L_, w, al, col=(66, 66, 67)):
        j = q[(np.abs(ax[q] - a0) < w * 2) & (s[q] > s0) & (s[q] < s0 + L_)]; t = (s[j] - s0) / L_; T.mezcla(j, col, al * (1 - t) ** 1.3 * np.exp(-((ax[j] - a0 - .03 * R1(s[j] * 2, ax[j] * 0 + a0 * 9, 0 * t)) / (w * (.35 + .65 * t))) ** 2))
    for a0, s0, L_ in ((1.38, 6.65, 1.5), (1.25, 6.5, 1.1), (1.92, 8.93, 1.6), (.95, 13.72, 1.6), (.43, 12.8, 1.5), (.79, 6.62, .9)): reguero(cub, a0, s0, L_, .07, .42)
    for _ in range(46): reguero(cub if rg.random() < .5 else ala_a, rg.uniform(.05, 5.6), rg.uniform(6.2, 12.6), rg.uniform(.3, 1.0), rg.uniform(.012, .035), rg.uniform(.10, .30))
    for _ in range(70): reguero(aba, rg.uniform(.05, 5.0), rg.uniform(6.4, 14), rg.uniform(.3, 1.6), rg.uniform(.012, .05), rg.uniform(.12, .38), (62, 58, 54))
    def mancha(i, cx, cs, rx, rs, col, a): dd = np.hypot((ax[i] - cx) / rx, (s[i] - cs) / rs); T.mezcla(i, col, a * np.clip(1 - dd, 0, 1) ** .8 * (.75 + .5 * R2(x[i] * 5, s[i] * 1.5, h[i] * 5)))
    mancha(cub, .68, 15.95, .62, 1.0, (92, 78, 66), .62); mancha(aba, .68, 15.95, .66, 1.9, (70, 62, 56), .70); mancha(aba, 0, 15.6, .25, 1.2, (60, 56, 54), .5); mancha(aba, 1.7, 11.4, .6, 1.7, (78, 77, 76), .35)
    j = cub[(s[cub] > 5.35) & (s[cub] < 7.2)]; T.mezcla(j, (146, 149, 150), .20 * sm(.25, .7, R3(x[j] * 9, s[j] * 9, h[j] * 9)) * sm(7.2, 6.0, s[j]))                                          # roces al subir y bajar
    for q in (arr, aba): j = q[(ax[q] > 1.5)]; dd = dist_borde(ax[j], s[j], BA); T.mezcla(j, (88, 90, 92), .55 * np.clip((.045 - dd) / .03, 0, 1) * sm(.1, .5, R2(x[j] * 9, s[j] * 9, h[j] * 2)))             # desconchones del borde de ataque
    # --- marcas: numeral y escarapela en el morro, escarapelas en el ala (arriba izquierda y abajo derecha), bandera, cruz de San Andres y matricula en las derivas
    for sx in (1, -1):
        q = lado[x[lado] * sx > 0]; lee = (1, 0) if sx > 0 else (-1, 0)                       # el costado izquierdo se lee del morro a la cola y el derecho, al reves
        T.texto(q, s, h, "14-01", (3.15, -.13), .17, lee, (0, 1)); T.escarapela(q, s, h, (3.92, -.165), .165)
        T.texto(q, s, h, "RESCATE", (4.62, -.035), .045, lee, (0, 1)); T.poli(q, s, h, [(4.50, -.075), (4.74, -.075), (4.62, -.13)], (168, 120, 60)); T.texto(q, s, h, "PELIGRO", (4.62, -.165), .045, lee, (0, 1), (176, 92, 84))
        a = arr[(x[arr] * sx > 0)]; b = aba[(x[aba] * sx > 0)]
        if sx > 0: T.escarapela(a, x, s, (4.62, 11.22), .30); T.texto(b, x, s, "14-01", (4.62, 11.15), .28, (1, 0), (0, -1), (70, 74, 79))
        else: T.escarapela(b, x, s, (-4.62, 11.22), .30); T.texto(a, x, s, "14-01", (-4.62, 11.15), .28, (-1, 0), (0, -1))
        for i, e in ((der_i, 1), (der_e, -1)):
            q = i[x[i] * sx > 0]; r_ = np.hypot(ax[q] - 1.5, h[q] + .05); R_ = np.zeros(len(x), np.float32); R_[q] = r_                                        # distancia desde la raiz por la deriva
            T.poli(q, s, R_, [(16.02, 2.38), (16.42, 2.38), (16.42, 2.12), (16.02, 2.12)], ROJO); T.poli(q, s, R_, [(16.02, 2.315), (16.42, 2.315), (16.42, 2.185), (16.02, 2.185)], AMARILLO)
            c0, w = (16.42, 1.60), .20; T.poli(q, s, R_, [(c0[0] - w, c0[1] - w), (c0[0] + w, c0[1] - w), (c0[0] + w, c0[1] + w), (c0[0] - w, c0[1] + w)], (150, 154, 156))
            for z in (1, -1): T.linea(q, s, R_, [(c0[0] - w * .86, c0[1] - z * w * .86), (c0[0] + w * .86, c0[1] + z * w * .86)], .06, (40, 42, 45))
            T.texto(q, s, R_, "C.17-01", (15.78, 1.12), .115, (1, 0) if sx * e < 0 else (-1, 0), (0, 1)); T.linea(q, s, R_, [(14.62, .98), (15.08, 1.35)], .045, (186, 192, 150)); T.linea(q, s, R_, [(14.35, .62), (16.45, .50)], .012, None, .66)
        T.linea(lado[x[lado] * sx > 0], s, h, [(4.15, -.045), (4.42, -.05)], .04, (186, 192, 150)); T.linea(a, ax, s, [(5.10, 12.0), (5.42, 12.06)], .035, (186, 192, 150))
        luz = (176, 52, 46) if sx > 0 else (60, 156, 84)
        for i in (arr, aba): j = i[x[i] * sx > 6.0]; T.poli(j, x, s, [(sx * 6.74, 12.52), (sx * 6.84, 12.64), (sx * 6.84, 12.80), (sx * 6.74, 12.72)], luz)
        T.texto(a, x, s, "NO PISAR", (sx * 3.45, 9.42), .075, (-1, 0), (0, -1)); T.texto(a, x, s, "NO PISAR", (sx * 5.0, 12.48), .065, (-1, 0), (0, -1))
    # --- al atlas, reducido y sin mezclar con el fondo
    red = lambda a: a.reshape(size, K, size, K, -1).sum((1, 3)); O = T.ok.astype(np.float32); den = red(O)[..., 0]; m = den > 0
    A = np.zeros((W, W, 3), np.float32); A[T.ok] = np.clip(T.col, 0, 255); B = np.asarray(img.convert("RGB")).astype(np.float32).copy(); B[m] = (red(A)[m] / den[m][:, None]); img.paste(Image.fromarray(B.astype(np.uint8)))
    A = np.zeros((W, W), np.float32); A[T.ok] = np.clip(gl, 4, 255); G = np.full((size, size), PIEL, np.float32); G[m] = red(A)[..., 0][m] / den[m]; GLOSS = Image.fromarray(G.astype(np.uint8))
