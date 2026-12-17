"""Eurofighter Typhoon C.16 del Ejercito del Aire, para tools/shipgen.py.

Sustituye la malla de la plantilla Eurofighter (EurofighterGermany33.gr2) y conserva su esqueleto: la deriva y el timon van a bone_TAIL,
como en la plantilla, y todo lo demas a bone_BODY.

Todo se da en metros: x (+ = izquierda del avion), s = distancia desde la punta del morro y h = altura sobre la punta del morro.
Medidas reales: 15,96 m de largo, 10,95 m de envergadura (con las barquillas de punta de ala), 5,28 m de alto (en tierra),
51,2 m2 de ala con 53 grados de flecha en el borde de ataque y 2,4 m2 de canards.
Marcas del Ala 11 (Moron): C.16-41 en la deriva y 11-41 en el morro.
Ronda 11 (fases 0 a 5 con el metodo por fases): fuselaje central mas ancho (2,17 m, foto t6) y de panza mas plana; lomo ancho que se funde con el fuselaje;
  gondolas y toberas mas juntas y un 6,5 % mas pequeñas (pareja de 1,77 m); barquillas de punta de ala de 2,4 m (antes 3,9); radomo en ojiva mas llena;
  labio de abajo de la toma en curva (sonrisa); radomo menos blanco.
Ronda 10: gris algo mas oscuro, medido en las fotos; marcas revisadas con el C.16-41: matricula y numeral en letra fina y mas pequeños, emblema redondo del Ala 11 abajo
  y delante en la deriva, emblema pequeño junto a la cruz, tira clara en la charnela del timon y escarapelas de las alas mas hacia la punta.
Ronda 9: armamento de defensa aerea: tres depositos de 1.000 litros, cuatro Meteor semiencastrados y dos IRIS-T en los soportes exteriores; gris mas claro,
  radomo claro, paneles de tono distinto en fuselaje y alas, puertas de servicio en los costados y huecos de los Meteor; menos divisiones en fuselaje, toma y gondolas.
Ronda 8: carena del paracaidas fina y corta (0,20 m de diametro, acaba en 15,6 m) y el remate entre los motores, corto, acaba junto al collar de las toberas.
Ronda 7: gondolas de los motores que salen del fuselaje trasero y se estrechan hasta las toberas; toberas largas en cono con 20 petalos en punta sobre juntas oscuras;
  fuselaje y cola conica mas estrechos entre los motores.
Ronda 6: cola: toberas del EJ200 con collar, 18 petalos solapados en punta, divergente, quemador y estabilizador de llama; cola que se estrecha entre las toberas;
  deriva con timon separado por la charnela, punta de antenas mas oscura, antena trasera y descargadores; pedestal de la toma del intercambiador; carena del paracaidas con tapa redondeada.
Ronda 5: alas: perfil con curvatura, borde de ataque caido hacia fuera y torsion de 3 grados; slats, cajon y dos flaperones por ala con ranuras oscuras,
  carenas de los actuadores y largueros pintados; barquillas de punta con radomos, bultos de antenas, ventanas de aviso de misiles y lanzador del señuelo (derecha).
Ronda 4: estructura central: lomo estrecho que nace del carenado de la cupula y llega a la raiz de la deriva, sobre un fuselaje mas plano arriba; costados rectos que siguen
  a las tomas sin escalon; toma del intercambiador sobre el lomo, delante de la deriva.
Ronda 3: morro, canards y toma: toma ancha de techo recto separada del fuselaje por la rendija del desviador, dos conductos con placa central, labio grueso
  y rampa variable; morro con la parte baja mas estrecha, bultos de antenas, tiras del radomo y anillo del eje de los canards; canards con anhedro, punta recortada y carenas de los actuadores.
Ronda 2: fuselaje y cabina: cupula con arco del parabrisas, marco trasero del cristal, carriles del borde y carenado metalico detras; interior pintado (borde, panel, HUD y asiento);
  sensor PIRATE, carenado de la pertiga de repostaje, pitots, veletas, carenas de los canards, antenas de pala, cañon, labio de la toma, aerofreno dorsal, huecos de los misiles, puertas, luces y paneles.
Ronda 1: tamano y proporcion: fuselaje, cabina, toma de aire bajo el morro, canards, ala en delta, deriva, barquillas de punta de ala y toberas.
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

def aletas(S, x, h, s0, s1, r0, r1, kind, bone, giro=.785, flecha=.12):
    """Cuatro aletas en cruz alrededor de un misil."""
    for k in range(4):
        w = giro + k * math.pi / 2; c, d = math.cos(w), math.sin(w); n = (-d, 0, c); P = [(x + r0 * c, s0, h + r0 * d), (x + r1 * c, s0 + flecha, h + r1 * d), (x + r1 * c, s1, h + r1 * d), (x + r0 * c, s1, h + r0 * d)]
        for e in (1, -1): cara(S, [tuple(p[i] + e * .007 * n[i] for i in range(3)) for p in P], kind, tuple(sum(p[i] for p in P) / 4 - e * n[i] for i in range(3)), None, bone)

def piel(S, R, E, kind, nom, bone=None, kinds=None):
    """Como cuerpo(), pero con los anillos ya hechos (para la boca inclinada de la toma)."""
    N = len(R[0]); q = N // 4; h = N // 8; zona = lambda k: ("i", "s", "d", "b")[((k + h) % N) // q]
    for i in range(len(R) - 1):
        c = (E[i][1], (E[i][0] + E[i + 1][0]) / 2, (E[i][3] + E[i][4]) / 2)
        for k in range(N):
            j = (k + 1) % N; z = zona(k); cara(S, [R[i][k], R[i][j], R[i + 1][j], R[i + 1][k]], (kinds or {}).get(z, kind), c, "%s_%s" % (nom, z) + (":%d" % (c[1] // TRAMO) if z in "sb" else ""), bone)

# ----------------------------------------------------------------------------- formas (metros)
# fuselaje: radomo conico, morro que se ensancha bajo la cabina (hombros casi planos donde asienta la cupula) y cuerpo de los motores
# (s, centro, semiancho, techo, fondo, altura del ancho maximo, exponente de abajo, -1, exponente de arriba)
FUS_E = [(0.00, 0, .015, .015, -.015, 0, 2, -1, 2), (0.15, 0, .07, .07, -.07, 0, 2, -1, 2), (0.50, 0, .17, .17, -.17, 0, 2, -1, 2), (1.00, 0, .29, .29, -.285, 0, 2, -1, 2),
         (1.60, 0, .39, .385, -.375, .005, 2, -1, 2), (2.30, 0, .47, .46, -.45, .01, 2.05, -1, 2.05),   # radomo en ojiva, mas lleno (foto t5) (2.90, 0, .55, .52, -.49, .02, 2.3, -1, 2.4), (3.40, 0, .62, .59, -.50, .04, 2.0, -1, 3.0),
         (4.00, 0, .68, .65, -.50, .05, 2.0, -1, 3.4), (5.00, 0, .74, .70, -.52, .05, 2.2, -1, 3.6), (6.00, 0, .95, .76, -.80, .0, 3.8, -1, 3.5), (7.00, 0, 1.02, .77, -1.04, -.10, 4.4, -1, 3.0),
         (8.50, 0, 1.08, .76, -1.13, -.14, 4.6, -1, 2.6), (10.0, 0, 1.09, .76, -1.13, -.14, 4.6, -1, 2.6), (11.5, 0, 1.07, .72, -1.08, -.15, 4.3, -1, 2.6), (13.0, 0, .99, .66, -.96, -.16, 3.6, -1, 2.8),
         (13.8, 0, .84, .60, -.72, -.10, 2.9, -1, 2.6), (14.4, 0, .56, .55, -.42, .06, 2.4, -1, 2.4)]   # detras se estrecha: asoman las dos gondolas de los motores
FUS_S = suave(FUS_E, .26)
RADOMO = 2.55                                   # junta del radomo
# cupula: parabrisas en 3,0 m, techo a 1,22 m sobre la punta del morro y final que se funde con el lomo en 7,3 m
CAB_P = [(3.02, .55, .50), (3.30, .70, .55), (3.70, .90, .59), (4.20, 1.10, .62), (4.80, 1.21, .645), (5.40, 1.22, .67), (5.90, 1.13, .70), (6.40, .99, .74), (6.90, .875, .72), (7.30, .855, .70)]
ANCHO_CAB = .47                                 # semiancho maximo de la cupula; a los lados queda el hombro plano del fuselaje
CAB_E = [(s, 0, max(.05, min(ANCHO_CAB - .09 * max(0, s - 5.2), max(ancho(FUS_S, s, z) - .008, .30 if s > 6.2 else 0)) * min(1, .5 + .5 * (s - 3.02) / 1.0)), t, z - .22, z, 2.2, -1, 2.0) for s, t, z in CAB_P]     # parabrisas en punta delante y estrechamiento detras de 5,2 m
# lomo: la protuberancia estrecha que nace del carenado de la cupula y llega hasta la raiz de la deriva, sobre el fuselaje mas plano
DORSO_E = [(s, 0, a, t, t - .45, t - .30, 1.8, -1, 1.6) for s, a, t in ((7.10, .34, .86), (7.60, .38, .875), (8.50, .42, .89), (9.60, .42, .885), (10.6, .40, .865), (11.8, .35, .825),
           (13.0, .29, .77), (14.2, .22, .70), (14.9, .17, .64))]   # lomo ancho que se funde con el fuselaje (fotos t1 y t8)
DORSO_S = suave(DORSO_E, .3)
PARABRISAS = 3.60                               # arco del parabrisas
VIDRIO = 6.35                                   # final del cristal; detras, la cubierta sigue en metal hasta fundirse con el lomo
def corte(E, s):
    """Seccion interpolada en s (lineal entre las dadas)."""
    i = max(0, min(len(E) - 2, sum(e[0] <= s for e in E) - 1)); u = max(0, min(1, (s - E[i][0]) / (E[i + 1][0] - E[i][0]))); return tuple(p + (q - p) * u for p, q in zip(E[i], E[i + 1]))
CAB_S = sorted(set([e for e in suave(CAB_E, .22) if abs(e[0] - VIDRIO) > .08] + [corte(suave(CAB_E, .22), VIDRIO)]))
def arco(E, s, g, a0=0.0):
    """Puntos de la mitad de arriba de la seccion en s, separados g de la chapa (para marcos y juntas)."""
    e = corte(E, s); e = (e[0], e[1], e[2] + g, e[3] + g, e[4], e[5]) + e[6:]; P = anillo(e, 32); return [p for p in P[:17] if p[2] >= e[5] + a0]
# toma de aire bajo el morro, en "sonrisa": labio de abajo mas adelantado que el techo; luego el canal ancho de los motores
# toma de aire bajo el morro: boca ancha de techo recto, separada del fuselaje por una rendija (desviador de la capa limite),
# partida en dos conductos por la placa central y con el labio de abajo (rampa variable) mas adelantado que el techo
TOMA_E = [(4.45, 0, .80, -.58, -1.08, -.84, 2.3, -1, 6.0), (5.20, 0, .86, -.58, -1.12, -.84, 2.6, -1, 6.0),   # labio de abajo en curva: la sonrisa de la foto t5
          (6.20, 0, .91, -.56, -1.13, -.82, 3.4, -1, 5.0), (7.40, 0, .93, -.48, -1.12, -.78, 3.4, -1, 4.0),
          (8.20, 0, .92, -.40, -1.08, -.72, 3.2, -1, 3.4)]
INCLINA = .40                                   # el techo de la boca va 0,40 m por detras del labio de abajo
# ala en delta: 53 grados en el borde de ataque, borde de salida casi recto, 51 m2 con la parte del fuselaje
def borde(x): return 6.80 + (x - .9) * 1.327, 14.15 - (x - .9) * .06
ALA = lambda x: -.38 - .025 * (x - .9)          # plano medio del ala: algo de anhedro
PUNTA = 5.25                                    # media envergadura del ala sin barquilla
POD = 5.36                                      # eje de la barquilla de punta de ala (10,95 m por fuera)
# canards: eje de giro hacia 3,8 m, 4,2 m de envergadura; borde de salida casi recto, como en la foto desde abajo
CANARD = ((.50, 2.90, 4.55, .02), (1.00, 3.48, 4.68, -.01), (1.60, 4.18, 4.83, -.05), (2.10, 4.72, 4.98, -.085))   # (x, ataque, salida, h): anhedro y punta recortada      # (x, ataque, salida, h)
# deriva: 52 grados de flecha en el borde de ataque, borde de salida tambien en flecha y punta recortada a 3,3 m sobre la punta del morro
FIN = ((.62, 10.60, 14.45, .22), (3.32, 14.05, 15.35, .07))    # (h, ataque, salida, grueso) en la raiz y en la punta
def fin_at(h):
    f = (h - FIN[0][0]) / (FIN[1][0] - FIN[0][0]); return tuple(a + (b - a) * f for a, b in zip(FIN[0], FIN[1]))
CHARNELA = .76                                  # charnela del timon, en fraccion de cuerda de la deriva
PUNTA_FIN = 2.88                                # por encima, la punta de antenas de la deriva
TOBERA = (.445, -.33)                            # eje de cada tobera (x, h)
GONDOLA = lambda sx: [(12.4, sx * TOBERA[0], .52, .30, -.95, TOBERA[1], 2.4, -1, 2.4), (13.4, sx * TOBERA[0], .49, .18, -.87, TOBERA[1], 2.3, -1, 2.3),
                      (14.0, sx * TOBERA[0], .465, .16, -.83, TOBERA[1], 2.1, -1, 2.1), (14.58, sx * TOBERA[0], .445, .145, -.805, TOBERA[1], 2.0, -1, 2.0)]
def tobera(S, sx):
    """Ronda 11: toberas un 6,5 % mas pequeñas y mas juntas (pareja de 1,77 m, fotos t6 y t7).
    Gondola del motor que sale del fuselaje y tobera del EJ200: collar de titanio, 20 petalos que se cierran en cono y acaban en punta
    sobre un fondo oscuro (las juntas), divergente por dentro y, al fondo, el quemador y el estabilizador de llama."""
    x, h = sx * TOBERA[0], TOBERA[1]; N = 20
    cuerpo(S, suave(GONDOLA(sx), .3), 20, "gris", "gond_%d" % sx, BODY, kinds={"b": "panza"})
    tubo(S, (x, 14.56, h), (x, 14.82, h), .443, "tobera0", 20, BODY, .434, tapas=False)
    tubo(S, (x, 14.82, h), (x, 15.56, h), .425, "tobera3", 20, BODY, .337, tapas=False)                     # fondo de las juntas
    P = lambda s, r, w: (x + r * math.cos(w), s, h + r * math.sin(w))
    for k in range(N):
        w0, w1 = 2 * math.pi * (k + .10) / N, 2 * math.pi * (k + .90) / N; wm = (w0 + w1) / 2; e = .006 * (k % 2)
        cara(S, [P(14.82, .436 + e, w0), P(14.82, .436 + e, w1), P(15.50, .348 + e, w1), P(15.62, .342 + e, wm), P(15.50, .348 + e, w0)], "tobera1" if k % 2 else "tobera1b", (x, 15.1, h), None, BODY)
    tubo(S, (x, 15.58, h), (x, 15.18, h), .335, "tobera2", 20, BODY, .313, tapas=False)                   # divergente, por dentro
    tubo(S, (x, 15.18, h), (x, 14.96, h), .313, "quemador", 20, BODY, .304, tapas=False)                  # camisa del quemador
    tubo(S, (x, 14.96, h), (x, 14.94, h), .304, "tobera3", 20, BODY, .04, tapas=False)                    # estabilizador de llama
    for k in range(3): w = 2 * math.pi * k / 3 + .5; tubo(S, (x, 14.98, h), (x + .252 * math.cos(w), 15.0, h + .252 * math.sin(w)), .016, "tobera3", 6, BODY)
# ala: perfil con curvatura (2 % de la cuerda), borde de ataque caido hacia fuera y torsion de 3 grados (la punta, con el morro mas bajo);
# se construye por piezas, con ranuras: slats en el borde de ataque, cajon y dos flaperones en el borde de salida
def gw(f, perfil=PERFIL):
    """Grueso relativo del perfil en la fraccion de cuerda f."""
    for (f0, g0), (f1, g1) in zip(perfil, perfil[1:]):
        if f <= f1: return g0 + (g1 - g0) * (f - f0) / max(1e-9, f1 - f0)
    return perfil[-1][1]
CURVA, TORSION, CAIDA = .020, math.radians(3.0), .035
def media(x, f):
    """Altura de la linea media del perfil en la cuerda f a x metros del eje."""
    a, b = borde(x); c = b - a; u = (x - .9) / (PUNTA - .9)
    return ALA(x) + CURVA * c * 4 * f * (1 - f) - math.tan(TORSION) * u * c * (.3 - f) - CAIDA * u * c * max(0, 1 - f / .15) ** 2
def punto(sx, x, f, lado):
    a, b = borde(x); c = b - a; t = (.050 - .014 * (x - .9) / (PUNTA - .9)) * c
    return (sx * x, a + c * f, media(x, f) + lado * gw(f) * t)
FALA = (0, .015, .05, .10, .16, .26, .36, .46, .56, .66, .74, .78, .86, .93, 1.0)
def pieza(S, sx, x0, x1, f0, f1, nom, nx=3, tapa=(True, True), cierre=(True, True), kinds=("ala", "ala_inf")):
    """Trozo de ala entre x0 y x1 y entre las cuerdas f0 y f1, con la piel de arriba y la de abajo; las ranuras se cierran en oscuro."""
    fr = [f0] + [f for f in FALA if f0 < f < f1] + [f1]; xs = [x0 + (x1 - x0) * k / nx for k in range(nx + 1)]
    for lado, kind in ((1, kinds[0]), (-1, kinds[1])):
        L = [[punto(sx, x, f, lado) for f in fr] for x in xs]
        for i in range(nx):
            xm = (xs[i] + xs[i + 1]) / 2
            for k in range(len(fr) - 1): cara(S, [L[i][k], L[i][k + 1], L[i + 1][k + 1], L[i + 1][k]], kind, (sx * xm, sum(borde(xm)) / 2, ALA(xm) - lado), "%s_%d_%d" % (nom, sx, lado), BODY)
    for f, hay in ((f0, cierre[0]), (f1, cierre[1])):
        if hay and gw(f) > .01:
            for i in range(nx): xm = (xs[i] + xs[i + 1]) / 2; cara(S, [punto(sx, xs[i], f, 1), punto(sx, xs[i + 1], f, 1), punto(sx, xs[i + 1], f, -1), punto(sx, xs[i], f, -1)], "hueco", (sx * xm, borde(xm)[0] + .5, ALA(xm)), None, BODY)
    for x, hay, e in ((x0, tapa[0], 1), (x1, tapa[1], -1)):
        if hay: P = [punto(sx, x, f, 1) for f in fr] + [punto(sx, x, f, -1) for f in fr][::-1]; cara(S, P, "hueco" if e > 0 and x > .8 else "ala_inf", (sx * (x + e), sum(borde(x)) / 2, ALA(x)), None, BODY)
SLAT = ((1.80, 3.40), (3.46, 5.10))            # slats interior y exterior
FLAP = ((1.05, 3.00), (3.06, 4.95))            # flaperones interior y exterior
def ala(S, sx):
    R = .0045                                   # media ranura, en fraccion de cuerda
    pieza(S, sx, .75, PUNTA, .12 + R, .76 - R, "ala", 8, tapa=(False, True))                                  # cajon
    pieza(S, sx, .75, SLAT[0][0], 0, .12 + R, "bora", 2, tapa=(False, False), cierre=(False, False))           # borde de ataque fijo junto al fuselaje
    for x0, x1 in SLAT: pieza(S, sx, x0, x1, 0, .12 - R, "slat", 4)
    pieza(S, sx, SLAT[1][1], PUNTA, 0, .12 + R, "bora", 1, tapa=(True, True), cierre=(False, False))
    pieza(S, sx, .75, FLAP[0][0], .76 - R, 1.0, "bors", 1, tapa=(False, True), cierre=(False, False))           # borde de salida fijo junto al fuselaje
    for x0, x1 in FLAP: pieza(S, sx, x0, x1, .76 + R, 1.0, "flap", 4)
    pieza(S, sx, FLAP[1][1], PUNTA, .76 - R, 1.0, "bors", 1, cierre=(False, False))
    for x0, x1 in ((SLAT[0][1], SLAT[1][0]), (.75, SLAT[0][0])):                                                 # relleno entre slats
        if x0 < x1 and x0 > 1: pieza(S, sx, x0, x1, 0, .12 + R, "bora", 1, tapa=(False, False), cierre=(False, False))
    pieza(S, sx, FLAP[0][1], FLAP[1][0], .76 - R, 1.0, "bors", 1, tapa=(False, False), cierre=(False, False))
    pieza(S, sx, SLAT[0][0], SLAT[1][1], .12 - R, .12 + R, "ranura", 4, tapa=(False, False), cierre=(False, False), kinds=("hueco", "hueco"))   # fondo oscuro de las ranuras
    pieza(S, sx, FLAP[0][0], FLAP[1][1], .76 - R, .76 + R, "ranura", 4, tapa=(False, False), cierre=(False, False), kinds=("hueco", "hueco"))
    # carenas de los actuadores de los flaperones, bajo el borde de salida
    for x in (2.05, 3.95):
        a, b = borde(x); z = media(x, .8) - gw(.8) * (.05 - .014 * (x - .9) / (PUNTA - .9)) * (b - a) - .02
        tubo(S, (sx * x, b - 1.10, z + .03), (sx * x, b - .80, z - .05), .01, "ala_inf", 8, BODY, .07); tubo(S, (sx * x, b - .80, z - .05), (sx * x, b + .12, z - .03), .07, "ala_inf", 8, BODY, .03)

def barquilla(S, sx):
    """Barquilla de guerra electronica de la punta del ala: radomo delantero, cuerpo, bultos de antenas, ventanas de los sensores
    de aviso de misiles y, detras, radomo (izquierda) o lanzador del señuelo remolcado (derecha)."""
    y = media(PUNTA, .6); x = sx * POD; r = .15
    d = .76                                                                                                   # 2,4 m de largo (fotos t1 y t7), centrada donde estaba
    P = [(10.92 + d, .015), (10.98 + d, .07), (11.10 + d, .112), (11.28 + d, .138), (11.50 + d, r), (14.25 - d, r), (14.45 - d, .142), (14.62 - d, .118)] + ([(14.76 - d, .08), (14.84 - d, .03)] if sx > 0 else [(14.74 - d, .125)])
    for (s0, r0), (s1, r1) in zip(P, P[1:]): tubo(S, (x, s0, y), (x, s1, y), r0, "radomo" if s1 <= 11.5 + d or (sx > 0 and s0 >= 14.45 - d) else "gris", 16, BODY, r1, tapas=False)
    if sx < 0: tubo(S, (x, 14.74 - d, y), (x, 14.75 - d, y), .125, "motor", 16, BODY, .03)                                     # boca del señuelo remolcado
    for s in (12.45, 13.25):                                                                                                  # bultos de las antenas
        for e in (1, -1): tubo(S, (x + sx * e * .06, s, y + r - .03), (x + sx * e * .06, s + .22, y + r - .03), .05, "gris", 10, BODY, .05)
    tubo(S, (x + sx * (r - .035), 12.75, y - .01), (x + sx * (r - .035), 12.98, y - .01), .062, "optica", 12, BODY, .045)   # ventana del aviso de misiles, por fuera
    tubo(S, (x, 12.06, y - r + .03), (x, 12.21, y - r + .03), .045, "optica", 10, BODY, .045); tubo(S, (x, 13.44, y - r + .03), (x, 13.59, y - r + .03), .045, "optica", 10, BODY, .045)
    chapa(S, [(sx * (PUNTA - .02), 12.6, y), (sx * (POD - .05), 12.6, y), (sx * (POD - .05), 13.85, y), (sx * (PUNTA - .02), 13.85, y)], .07, (0, 0, 1), "gris", BODY)   # union con el ala

# ----------------------------------------------------------------------------- armamento y depositos
# configuracion de defensa aerea del Ejercito del Aire: tres depositos de 1.000 litros (dos bajo las alas y uno en el centro),
# cuatro Meteor semiencastrados bajo el fuselaje y dos IRIS-T en los soportes exteriores de las alas
def bajo_ala(x, s):
    a, b = borde(abs(x)); return punto(1, abs(x), max(0, min(1, (s - a) / (b - a))), -1)[2]
def soporte(S, x, s0, s1, h_top, h_bot, g=.07):
    """Soporte de ala o de fuselaje: chapa vertical con el borde de ataque en flecha."""
    chapa(S, [(x, s0 + .30, h_top + .03), (x, s1, h_top + .03), (x, s1 - .12, h_bot), (x, s0, h_bot), (x, s0 - .02, h_bot + .06)], g, (1, 0, 0), "gris", BODY)
PERFIL_DEP = ((0, .03), (.05, .42), (.13, .74), (.26, .95), (.38, 1), (.70, 1), (.83, .87), (.94, .52), (1, .14))
def deposito(S, x, s0, L, R, h):
    """Deposito de 1.000 litros: morro ojival, cuerpo cilindrico y cola en cono, sin aletas."""
    for (f0, r0), (f1, r1) in zip(PERFIL_DEP, PERFIL_DEP[1:]): tubo(S, (x, s0 + f0 * L, h), (x, s0 + f1 * L, h), R * r0, "deposito", 16, BODY, R * r1, tapas=False)
    tubo(S, (x, s0 + L, h), (x, s0 + L + .002, h), R * .14, "oscuro", 8, BODY, .002, tapas=False)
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
    for sx in (1, -1):
        x = sx * 2.05; hb = bajo_ala(x, 10.6); hc = hb - .26 - .31                 # deposito bajo el ala
        soporte(S, x, 9.30, 11.70, hb + .05, hc + .25); deposito(S, x, 8.05, 4.70, .31, hc)
        x = sx * 4.08; hb = bajo_ala(x, 12.0)                                       # IRIS-T en el soporte exterior, con su rail
        soporte(S, x, 11.35, 12.95, hb + .04, hb - .17, .06); chapa(S, [(x, 10.95, hb - .17), (x, 13.05, hb - .17), (x, 13.05, hb - .23), (x, 11.05, hb - .23)], .05, (1, 0, 0), "oscuro", BODY)
        iris_t(S, x, 10.40, hb - .23 - .065)
        meteor(S, sx * .52, 7.40, -1.20); meteor(S, sx * .52, 11.20, -1.00)          # Meteor semiencastrados bajo el fuselaje
    hb = corte(FUS_S, 10.4)[4]; soporte(S, 0, 9.30, 11.50, hb + .05, hb - .18, .08); deposito(S, 0, 8.05, 4.70, .31, hb - .18 - .31)   # deposito central

def build():
    S = sg.Ship()
    cuerpo(S, FUS_S, 32, "gris", "fus", BODY, None, "gris", kinds={"s": "lomo", "b": "panza"})
    # cupula: cristal hasta VIDRIO y carenado metalico detras; arco del parabrisas, marco trasero del cristal y carriles del borde
    cuerpo(S, [e for e in CAB_S if e[0] <= VIDRIO + 1e-6], 24, "cristal", "cab", BODY)
    cuerpo(S, [e for e in CAB_S if e[0] >= VIDRIO - 1e-6], 24, "lomo", "carena", BODY)
    cuerpo(S, DORSO_S, 20, "lomo", "dorso", BODY)
    for s, r in ((PARABRISAS, .028), (VIDRIO, .022)):
        P = arco(CAB_S, s, .006)
        for a_, b_ in zip(P, P[1:]): tubo(S, a_, b_, r, "marco", 6, BODY, tapas=False)
    for sx in (1, -1):
        L = [(sx * (corte(CAB_E, s)[2] + .004), s, z + .012) for s, t_, z in CAB_P if s <= VIDRIO + .1]
        for a_, b_ in zip(L, L[1:]): tubo(S, a_, b_, .022, "marco", 6, BODY, tapas=False)
    # dentro: asiento eyectable (respaldo y reposacabezas) y visor del HUD, que se ven a traves del cristal pintado
    # --- fuselaje: sensor infrarrojo PIRATE a la izquierda del parabrisas, carenado de la pertiga de repostaje a la derecha,
    # tubos pitot y veletas en el morro, carenas de los canards, antenas de pala y cañon en la raiz del ala derecha
    hz = corte(FUS_S, 2.95)[3]
    tubo(S, (.30, 2.62, hz - .10), (.30, 2.82, hz - .03), .03, "gris", 12, BODY, .115); tubo(S, (.30, 2.82, hz - .03), (.30, 3.15, hz - .06), .115, "gris", 12, BODY, .06)
    tubo(S, (.30, 2.80, hz + .02), (.30, 2.81, hz + .02), .085, "optica", 12, BODY, .085)
    L = [(s, -(ancho(FUS_S, s, .58) - .03), .58) for s in (3.0, 3.35, 4.0, 4.8, 5.5, 5.9)]
    for (s0, x0, z0), (s1, x1, z1), (r0, r1) in zip(L, L[1:], ((.02, .075), (.075, .095), (.095, .095), (.095, .08), (.08, .02))): tubo(S, (x0, s0, z0), (x1, s1, z1), r0, "gris", 12, BODY, r1)
    for sx in (1, -1):
        x = sx * (ancho(FUS_S, 1.85, .02) - .01)
        tubo(S, (x, 1.85, .02), (x + sx * .035, 1.85, .02), .018, "oscuro", 6, BODY); tubo(S, (x + sx * .035, 1.86, .02), (x + sx * .035, 1.45, .02), .011, "claro", 6, BODY, .006)
        x = sx * (ancho(FUS_S, 2.45, -.18) - .005); chapa(S, [(x, 2.40, -.18), (x + sx * .07, 2.36, -.18), (x + sx * .07, 2.30, -.18), (x, 2.48, -.18)], .012, (0, 0, 1), "oscuro", BODY)
        r0 = CANARD[0]; tubo(S, (sx * .55, 2.85, .03), (sx * .58, 3.20, .03), .02, "gris", 10, BODY, .07); tubo(S, (sx * .58, 3.20, .03), (sx * .58, 4.65, .03), .07, "gris", 10, BODY, .05)
    for s, h, alto in ((8.65, corte(DORSO_E, 8.75)[3], .20), (11.6, corte(DORSO_E, 11.7)[3], .14)):
        chapa(S, [(0, s, h - .03), (0, s + .06, h + alto), (0, s + .16, h + alto), (0, s + .26, h - .03)], .02, (1, 0, 0), "oscuro", BODY)
    for s, alto in ((6.4, .16), (9.6, .18)):
        h = corte(FUS_S, s)[4]; chapa(S, [(0, s, h + .03), (0, s + .06, h - alto), (0, s + .15, h - alto), (0, s + .24, h + .03)], .02, (1, 0, 0), "oscuro", BODY)
    x = -(ancho(FUS_S, 7.4, -.38) + .02); tubo(S, (x, 7.05, -.38), (x, 7.35, -.38), .02, "gris", 10, BODY, .085); tubo(S, (x, 7.35, -.38), (x, 8.3, -.38), .085, "gris", 10, BODY, .07)
    tubo(S, (x, 7.18, -.38), (x, 7.19, -.38), .05, "motor", 10, BODY, .05)
    # toma de aire: piel exterior con la boca inclinada, labio grueso, dos conductos que se oscurecen hacia el motor y placa central
    E = suave(TOMA_E, .3); R = [anillo(e, 24) for e in E]; e0 = E[0]
    inclina = lambda P, g=0: [(x, s + INCLINA * (z - e0[4]) / (e0[3] - e0[4]) + g, z) for x, s, z in P]
    R[0] = inclina(R[0])
    piel(S, R, E, "panza", "toma", BODY, kinds={"s": "gris", "i": "gris", "d": "gris"})
    dentro = lambda k, g: [(x * k, s, e0[5] + (z - e0[5]) * k) for x, s, z in inclina(anillo(e0, 24), g)]
    A, B, C = dentro(.93, .045), dentro(.90, .40), dentro(.84, .80)
    for k in range(24):
        j = (k + 1) % 24
        cara(S, [R[0][k], R[0][j], A[j], A[k]], "labio", (0, 6.0, e0[5]), None, BODY)
        cara(S, [A[k], A[j], B[j], B[k]], "conducto", (0, 6.0, e0[5]), "conducto_%d" % (k // 6), BODY)
        cara(S, [B[k], B[j], C[j], C[k]], "conducto2", (0, 6.0, e0[5]), "conducto2_%d" % (k // 6), BODY)
    cara(S, C, "motor", (0, 7.5, e0[5]), "boca", BODY)
    zb, zt = e0[4] + .03, e0[3] - .03
    chapa(S, [(0, 4.47 + .02, zb), (0, 4.47 + INCLINA + .02, zt), (0, 5.60, zt), (0, 5.60, zb)], .035, (1, 0, 0), "separador", BODY)
    for k in range(12, 24): j = (k + 1) % 24; tubo(S, (R[0][k][0] * 1.01, R[0][k][1] - .012, R[0][k][2] - .008), (R[0][j][0] * 1.01, R[0][j][1] - .012, R[0][j][2] - .008), .032, "labio", 6, BODY, tapas=False)   # rampa variable
    # rendija entre el fuselaje y el techo de la toma: placa oscura del desviador y sus dos tabiques
    chapa(S, [(-.66, 4.80, -.545), (.66, 4.80, -.545), (.70, 6.30, -.545), (-.70, 6.30, -.545)], .03, (0, 0, 1), "oscuro", BODY)
    for x in (-.40, .40): chapa(S, [(x, 4.85, -.52), (x, 6.2, -.52), (x, 6.2, -.58), (x, 4.95, -.58)], .03, (1, 0, 0), "oscuro", BODY)
    # carenas de los actuadores de los canards, junto al techo de la toma, y bultos de antenas bajo el morro
    for sx in (1, -1): chapa(S, [(sx * .66, 4.55, -.30), (sx * .66, 5.40, -.30), (sx * .66, 5.40, -.53), (sx * .66, 4.85, -.53)], .07, (1, 0, 0), "gris", BODY)
    for s0, s1 in ((2.55, 2.85), (3.30, 3.55)): hb = corte(FUS_S, (s0 + s1) / 2)[4]; tubo(S, (0, s0, hb + .02), (0, s1, hb + .02), .045, "oscuro", 8, BODY, .045)
    for sx in (1, -1):
        ala(S, sx); barquilla(S, sx)
        # canard
        plano(S, [((sx * x, a, h), (sx * x, b, h), .045 * (b - a)) for x, a, b, h in CANARD], "ala", "canard_%d" % sx, (0, 0, 1), BODY, kinds={1: "ala", -1: "ala_inf"})
        tobera(S, sx)
    # deriva (al hueso de la cola): parte fija, timon separado por la charnela, punta de antenas mas oscura, y luces y descargadores arriba
    hs = (FIN[0][0], .9, 1.4, 2.0, 2.5, PUNTA_FIN)
    fij = [(f / CHARNELA, g) for f, g in PERFIL if f < CHARNELA] + [(1, gw(CHARNELA))]
    tim = [(0, gw(CHARNELA) * .9)] + [((f - CHARNELA + .03) / (1 - CHARNELA + .03), g) for f, g in PERFIL if f > CHARNELA]
    corda = lambda h, f: fin_at(h)[1] + f * (fin_at(h)[2] - fin_at(h)[1])
    plano(S, [((0, fin_at(h)[1], h), (0, corda(h, CHARNELA), h), fin_at(h)[3]) for h in hs], "deriva", "deriva", (1, 0, 0), TAIL, perfil=fij)
    plano(S, [((0, corda(h, CHARNELA) - .03, h), (0, fin_at(h)[2], h), fin_at(h)[3]) for h in (.9, 1.4, 2.0, 2.5, PUNTA_FIN)], "deriva", "timon", (1, 0, 0), TAIL, tapa=2, perfil=tim)
    plano(S, [((0, corda(h, CHARNELA) - .03, h), (0, fin_at(h)[2], h), fin_at(h)[3]) for h in (FIN[0][0], .91)], "deriva", "raiz_timon", (1, 0, 0), TAIL, tapa=2, perfil=tim)
    plano(S, [((0, fin_at(h)[1] - (.0 if h < 3.2 else .04), h), (0, fin_at(h)[2] + .03, h), fin_at(h)[3] * 1.05) for h in (PUNTA_FIN, 3.05, 3.2, FIN[1][0])], "punta_der", "punta_der", (1, 0, 0), TAIL, tapa=2)
    hl = 3.12; tubo(S, (0, fin_at(hl)[2], hl), (0, fin_at(hl)[2] + .28, hl), .016, "oscuro", 6, TAIL)                       # antena de la punta, hacia atras
    for h in (2.35, 2.75): tubo(S, (0, fin_at(h)[2] - .02, h), (0, fin_at(h)[2] + .10, h - .02), .006, "oscuro", 4, TAIL)  # descargadores
    # toma de aire del intercambiador sobre su pedestal, delante de la deriva
    tubo(S, (0, 9.55, .93), (0, 9.60, .93), .10, "oscuro", 12, BODY, .125); tubo(S, (0, 9.60, .93), (0, 11.0, .88), .125, "gris", 12, BODY, .10)
    chapa(S, [(0, 9.75, .80), (0, 9.75, .88), (0, 11.0, .84), (0, 11.0, .76)], .10, (1, 0, 0), "gris", BODY)
    # carena del paracaidas de frenado: tubo fino al pie del borde de salida de la deriva, con la tapa trasera redondeada, y carena entre las toberas
    tubo(S, (0, 14.00, .60), (0, 14.40, .61), .02, "gris", 14, TAIL, .10); tubo(S, (0, 14.40, .61), (0, 15.42, .61), .10, "gris", 14, TAIL, .095)
    for (s0, r0), (s1, r1) in (((15.42, .095), (15.52, .085)), ((15.52, .085), (15.58, .06)), ((15.58, .06), (15.61, .02))): tubo(S, (0, s0, .61), (0, s1, .61), r0, "tapa_par", 14, TAIL, r1, tapas=False)
    tubo(S, (0, 13.80, -.40), (0, 14.95, -.30), .10, "gris", 12, BODY, .03)
    cuerpo(S, suave([(14.30, 0, .40, .48, .05, .26, 2.2, -1, 2.3), (14.62, 0, .24, .38, .12, .24, 2.1, -1, 2.1), (14.85, 0, .08, .29, .18, .23, 2.0, -1, 2.0)], .12), 20, "gris", "cono", BODY, None, "gris")   # remate corto entre las toberas, bajo el paracaidas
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
PLAIN, GRIME = set(COLOURS), 0.3

def extra(img, d, charts, density, to_px):
    """Detalle pintado a tres veces el tamaño y reducido: marcas, juntas y desgaste."""
    K = 3; A = np.asarray(img.convert("RGB")).astype(np.float32); rng = np.random.default_rng(9); g = np.zeros(A.shape[:2], np.float32)
    for n, p in ((40, .025), (130, .025), (420, .015)): g += p * (np.asarray(Image.fromarray(rng.random((n, n)).astype(np.float32)).resize(img.size, Image.BICUBIC)) * 2 - 1)
    lona = Image.fromarray(np.clip(A * (1 + g[..., None]), 0, 255).astype(np.uint8)).resize((img.width * K, img.height * K), Image.NEAREST)
    pinta(lona, charts, density * K, lambda c, p: tuple(v * K for v in to_px(c, p)))
    img.paste(lona.resize(img.size, Image.BOX))

def pinta(lona, charts, density, to_px):
    D = ImageDraw.Draw(lona); u = density * M; ch = {c["key"]: c for c in charts if isinstance(c["key"], str)}; lw = max(2, round(.010 * u)); JU = tono(.80); NE = (24, 25, 27)
    estado = {}
    def cierra():
        """Lo pintado en una pieza no sale de ella: fuera de su contorno se recupera lo que habia."""
        if not estado: return
        c, antes = estado.pop("c"), estado.pop("antes"); X = [[to_px(c, p) for p in f["pts"]] for f in c["faces"]]; x0, y0 = [int(min(p[i] for P in X for p in P)) - 4 for i in (0, 1)]; x1, y1 = [int(max(p[i] for P in X for p in P)) + 5 for i in (0, 1)]
        m = Image.new("L", (x1 - x0, y1 - y0), 0); e = ImageDraw.Draw(m)
        for P in X: P = [(a - x0, b - y0) for a, b in P]; e.polygon(P, fill=255); e.line(P + P[:1], fill=255, width=5)
        antes.paste(lona.crop((x0, y0, x1, y1)), (x0, y0), m); lona.paste(antes)
    def en(key, sobre):
        """Pinta en la pieza key; sobre(s, h) o sobre(x, s) da el punto en metros."""
        cierra(); c = ch[key]; estado.update(c=c, antes=lona.copy()); return lambda *a: to_px(c, Q(*sobre(*a)))
    def costado(lado): return lambda s, h: (lado * ancho(FUS_S, s, h), s, h)
    def rotulo(q, a, b, txt, alto, col, lado, fina=False):
        """Texto que se lee bien en los dos costados: en el izquierdo avanza hacia la cola y en el derecho hacia el morro."""
        f = ImageFont.truetype(FINA if fina and os.path.exists(FINA) else sg.FONT, 96); x0, y0, x1, y1 = f.getbbox(txt); im = Image.new("L", (x1 - x0 + 8, y1 - y0 + 8), 0); ImageDraw.Draw(im).text((4 - x0, 4 - y0), txt, fill=255, font=f)
        k = alto / (y1 - y0); P0 = np.array(q(a, b)); U = (np.array(q(a + lado, b)) - P0); V = (np.array(q(a, b + 1)) - P0)
        A = np.stack([U * k, -V * k], 1); c0 = np.array(im.size) / 2; Ai = np.linalg.inv(A)
        C = [P0 + A @ (np.array(p) - c0) for p in ((0, 0), (im.width, 0), (0, im.height), (im.width, im.height))]; X0, Y0 = np.floor(np.min(C, 0)).astype(int); X1, Y1 = np.ceil(np.max(C, 0)).astype(int)
        o = Ai @ (np.array([X0, Y0]) - P0) + c0; m = im.transform((X1 - X0, Y1 - Y0), Image.AFFINE, (Ai[0, 0], Ai[0, 1], o[0], Ai[1, 0], Ai[1, 1], o[1]), Image.BICUBIC)
        lona.paste(Image.new("RGB", m.size, col), (int(X0), int(Y0)), m)
    def disco(q, a, b, r, col):
        D.polygon([q(a + r * math.cos(t), b + r * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 48)], fill=col)
    def escarapela(q, a, b, r):
        for k, col in ((1, (168, 32, 38)), (.70, (230, 176, 40)), (.34, (168, 32, 38))): disco(q, a, b, r * k, col)
    def linea(P, col=JU, w=1): D.line(P, fill=col, width=max(1, int(lw * w)))
    # --- costados del fuselaje: radomo, junta del radomo, numeral del Ala 11 y escarapela de la cola
    for lado, z in ((1, "i"), (-1, "d")):
        q = en("fus_" + z, costado(lado))
        D.polygon([q(-.1, .6), q(RADOMO, .6), q(RADOMO, -.6), q(-.1, -.6)], fill=(166, 170, 172)); linea([q(RADOMO, .5), q(RADOMO, -.5)], NE, 1.2)
        for s in (3.0, 4.4, 6.1, 8.0, 10.2, 12.4): linea([q(s, .75), q(s, -.55)])
        rotulo(q, 5.05, .30, "11-41", .22, NE, lado, fina=True)
        escarapela(q, 12.9, .10, .24)
    for z in ("s", "b"):
        for k in [k for k in ch if k.startswith("fus_" + z + ":")]:
            q = en(k, lambda x, s: (x, s, ancho(FUS_S, s, 0) * 0 + (FUS_S[min(len(FUS_S) - 1, sum(e[0] <= s for e in FUS_S))][3 if z == "s" else 4])))
            D.polygon([q(-.7, -.1), q(.7, -.1), q(.7, RADOMO), q(-.7, RADOMO)], fill=(166, 170, 172)); linea([q(-.6, RADOMO), q(.6, RADOMO)], NE, 1.2)
    # --- cupula: cristal con reflejos; dentro, el borde de la cabina, el panel, el HUD y el asiento eyectable
    alto = lambda E, s, k=3: corte(E, s)[k]
    for lado, z in ((1, "i"), (-1, "d")):
        q = en("cab_" + z, lambda s, h: (lado * ancho(CAB_S, s, h), s, h))
        for s0 in np.arange(3.0, VIDRIO, .05):
            zb = alto(CAB_S, s0, 5); D.polygon([q(s0, zb - .2), q(s0 + .06, zb - .2), q(s0 + .06, zb + .13), q(s0, zb + .13)], fill=(30, 34, 40))      # borde interior de la cabina
        D.polygon([q(3.62, .70), q(4.30, .74), q(4.30, .80), q(3.95, .82), q(3.66, .76)], fill=(34, 37, 42))                                 # visera del panel
        D.polygon([q(3.88, .80), q(3.98, .80), q(3.95, .92), q(3.86, .91)], fill=(84, 108, 96))                                             # cristal del HUD
        D.polygon([q(5.55, .76), q(5.92, .76), q(6.00, .98), q(5.90, 1.04), q(5.72, 1.03), q(5.66, .88)], fill=(58, 62, 68))              # asiento: respaldo y reposacabezas
        for k in range(3): D.line([q(4.5 + .4 * k, 1.12), q(4.2 + .4 * k, .86)], fill=(118, 132, 142), width=max(1, int(.02 * u)))         # reflejo
    for k in [k for k in ch if k.startswith("cab_s:")]:
        q = en(k, lambda x, s: (x, s, alto(CAB_S, s)))
        D.polygon([q(-.38, 3.62), q(.38, 3.62), q(.38, 4.25), q(-.38, 4.25)], fill=(34, 37, 42)); D.polygon([q(-.10, 3.88), q(.10, 3.88), q(.10, 3.98), q(-.10, 3.98)], fill=(84, 108, 96))
        D.polygon([q(-.24, 5.55), q(.24, 5.55), q(.22, 6.02), q(-.22, 6.02)], fill=(58, 62, 68))
        for k2 in range(3): D.line([q(-.35, 4.5 + .4 * k2), q(.35, 4.8 + .4 * k2)], fill=(118, 132, 142), width=max(1, int(.02 * u)))
    # --- fuselaje: paneles, luces de formacion, triangulo de rescate, puertas y huecos de los misiles semiencastrados
    VE = (196, 214, 150)
    for lado, z in ((1, "i"), (-1, "d")):
        q = en("fus_" + z, costado(lado))
        for s, h0, h1 in ((3.25, .55, -.45), (4.95, .60, -.52), (7.30, .78, -.70), (9.6, .78, -.30), (11.7, .74, -.30)): linea([q(s, h0), q(s, h1)])
        linea([q(2.4, .02), q(4.8, .05), q(7.2, .10)], tono(.82)); linea([q(5.0, .58), q(9.0, .62), q(13.5, .50)])                            # chaflan del morro y linea del lomo
        for s0, s1, h0, h1, k in ((7.2, 8.4, .05, .45, .97), (9.8, 11.2, -.25, .20, 1.03), (11.6, 12.6, .20, .55, .96), (3.6, 4.6, -.35, -.05, 1.03)):     # paneles de tono distinto
            D.polygon([q(s0, h0), q(s1, h0), q(s1, h1), q(s0, h1)], fill=tono(k))
        for s0 in (8.3, 9.05, 9.8, 10.55):                                                                                    # puertas de servicio del costado
            P = [q(s0, -.58), q(s0 + .48, -.58), q(s0 + .48, -.30), q(s0, -.30)]; linea(P + P[:1], tono(.72), 1.1); remaches_ = None
        for s0, s1, h0, h1 in ((3.40, 4.80, .14, .48), (5.10, 6.15, -.20, .36), (7.5, 9.2, .18, .55), (10.0, 11.5, .10, .52), (12.0, 13.4, -.25, .02)):
            P = [q(s0, h0), q(s1, h0), q(s1, h1), q(s0, h1)]; linea(P + P[:1], tono(.82))
        D.polygon([q(4.55, -.30), q(5.15, -.30), q(5.15, -.24), q(4.55, -.24)], fill=VE); D.polygon([q(10.4, .58), q(11.0, .58), q(11.0, .64), q(10.4, .64)], fill=VE)   # luces de formacion
        a_, b_ = 6.55, .42; D.polygon([q(a_ - .12, b_ + .10), q(a_ + .12, b_ + .10), q(a_, b_ - .10)], fill=(186, 36, 34)); D.polygon([q(a_ - .06, b_ + .06), q(a_ + .06, b_ + .06), q(a_, b_ - .04)], fill=(230, 230, 226))
    for k in [k for k in ch if k.startswith("fus_s:")]:
        q = en(k, lambda x, s: (x, s, alto(FUS_S, s)))
        for s in (9.6, 11.7, 13.2): linea([q(-.9, s), q(-.32, s)]); linea([q(.32, s), q(.9, s)])
    for k in [k for k in ch if k.startswith("dorso_s:")]:
        q = en(k, lambda x, s: (x, s, alto(DORSO_S, s)))
        P = [q(-.21, 7.65), q(.21, 7.65), q(.23, 8.55), q(-.23, 8.55)]; D.polygon(P, fill=tono(.97, G2)); linea(P + P[:1], tono(.70), 1.2)      # aerofreno dorsal
        for s in (9.3, 10.4, 12.0, 13.4): linea([q(-.25, s), q(.25, s)])
    for k in [k for k in ch if k.startswith("fus_b:") or k.startswith("toma_b:")]:
        E = FUS_S if k.startswith("fus") else suave(TOMA_E, .3); q = en(k, lambda x, s, E=E: (x, s, corte(E, s)[4]))
        for sx in (1, -1):
            for s0 in (7.35, 11.15):                                                                                                     # huecos de los misiles del fuselaje
                P = [q(sx * .40, s0), q(sx * .64, s0), q(sx * .64, s0 + 3.75), q(sx * .40, s0 + 3.75)]; D.polygon(P, fill=tono(.86, G3)); linea(P + P[:1], tono(.70), 1.2)
        P = [q(-.22, 5.55), q(.22, 5.55), q(.22, 7.45), q(-.22, 7.45)]; linea(P + P[:1], tono(.70), 1.2); linea([q(0, 5.55), q(0, 7.45)], tono(.70))     # puertas del tren de morro
        D.polygon([q(.08 * math.cos(w), 9.7 + .08 * math.sin(w)) for w in np.linspace(0, 6.28, 16)], fill=(150, 40, 36))                                                                       # luz anticolision
    # --- morro: tiras pararrayos del radomo y anillo del eje de los canards
    for lado, z in ((1, "i"), (-1, "d")):
        q = en("fus_" + z, costado(lado))
        for h in (.18, -.18): linea([q(.35, h * .3), q(RADOMO - .05, h)], tono(.86), .8)
        disco(q, 3.80, .03, .16, tono(.86)); disco(q, 3.80, .03, .13, tono(1.0, G1)); disco(q, 3.80, .03, .03, tono(.75))
    # --- canards: borde de ataque y eje de giro
    for sx in (1, -1):
        for lado in (1, -1):
            q = en("canard_%d_%d" % (sx, lado), lambda x, s: (x, s, 0))
            r, p_ = CANARD[0], CANARD[-1]
            linea([q(sx * r[0], r[1] + .10), q(sx * p_[0], p_[1] + .06)], tono(.84), 1.0)
            linea([q(sx * (r[0] + .02), 3.80), q(sx * (p_[0] - .05), 4.85)], tono(.86), .8)
    # --- toma: junta de la rampa variable y paneles del canal
    for lado, z in ((1, "i"), (-1, "d")):
        q = en("toma_" + z, lambda s, h, lado=lado: (lado * ancho(suave(TOMA_E, .3), s, h), s, h))
        linea([q(5.05, -.62), q(4.70, -1.05)], tono(.78), 1.0); linea([q(6.6, -.6), q(6.6, -1.1)]); linea([q(5.2, -.95), q(8.0, -.95)], tono(.84))
    # --- gondolas de los motores: paneles y chapa de titanio recalentada hacia las toberas
    for sx in (1, -1):
        E = suave(GONDOLA(sx), .3)
        for z in ("i", "d", "b:5"):
            if "gond_%d_%s" % (sx, z) not in ch: continue
            lado = 1 if z == "i" else -1
            q = en("gond_%d_%s" % (sx, z), (lambda s, hh, E=E, lado=lado: (E[0][1] + lado * ancho(E, s, hh), s, hh)) if z != "b:5" else (lambda xx, s, E=E: (xx, s, corte(E, s)[4])))
            if z == "b:5":
                for s0, col in ((13.6, tono(.92, G3)), (14.1, (128, 124, 116))): D.polygon([q(sx * .0, s0), q(sx * 1.0, s0), q(sx * 1.0, 14.6), q(sx * .0, 14.6)], fill=col)
                continue
            for s0, col in ((13.6, tono(.92)), (14.1, (128, 124, 116))): D.polygon([q(s0, .3), q(14.6, .3), q(14.6, -.9), q(s0, -.9)], fill=col)
            for s in (13.6, 14.1): linea([q(s, .3), q(s, -.9)], tono(.68))
            linea([q(14.1, -.33), q(14.58, -.33)], tono(.75))
    # --- alas: largueros y costillas del cajon
    def sup(x, s, lado):
        xa = abs(x); a_, b_ = borde(xa); f = (s - a_) / (b_ - a_); return (x, s, media(xa, f) + lado * gw(min(1, max(0, f))) * (.050 - .014 * (xa - .9) / (PUNTA - .9)) * (b_ - a_))
    for sx in (1, -1):
        for lado in (1, -1):
            q = en("ala_%d_%d" % (sx, lado), lambda x, s, lado=lado: sup(x, s, lado))
            pf = lambda x, f: q(sx * x, borde(x)[0] + f * (borde(x)[1] - borde(x)[0]))
            for f in (.30, .55): linea([pf(1.0, f), pf(5.1, f)], tono(.84))
            for x in (2.4, 3.46, 4.4): linea([pf(x, .14), pf(x, .74)], tono(.84))
            if lado > 0: linea([pf(1.2, .65), pf(2.8, .65)], tono(.9, G2), 2.5)
            for x0, x1, f0, f1, k in ((1.2, 2.2, .20, .45, .97), (2.6, 3.4, .45, .70, 1.03), (4.5, 5.0, .20, .55, .97)):
                D.polygon([pf(x0, f0), pf(x1, f0), pf(x1, f1), pf(x0, f1)], fill=tono(k, G2 if lado > 0 else G3))                                                   # banda de paso junto al fuselaje
    # --- alas: escarapelas arriba y abajo
    for sx in (1, -1):
        for lado in (1, -1):
            x = 4.00; q = en("ala_%d_%d" % (sx, lado), lambda x, s: (x, s, ALA(abs(x))))
            escarapela(q, sx * x, 11.85, .30)
    # --- deriva: Cruz de San Andres en la punta, emblema y matricula C.16-41
    for lado in (1, -1):
        q = en("timon_%d" % lado, lambda s, h: (lado * .02, s, h))
        g = .17; a, b = 14.86, 2.60
        D.polygon([q(a - g, b - g), q(a + g, b - g), q(a + g, b + g), q(a - g, b + g)], fill=(228, 228, 224))
        for e in (1, -1): D.polygon([q(a - g * .85, b - e * g * .85 - .03), q(a - g * .85, b - e * g * .85 + .03), q(a + g * .85, b + e * g * .85 + .03), q(a + g * .85, b + e * g * .85 - .03)], fill=NE)
        q = en("deriva_%d" % lado, lambda s, h: (lado * .02, s, h))
        hb = lambda h: (fin_at(h)[1] + CHARNELA * (fin_at(h)[2] - fin_at(h)[1]), h)
        linea([q(*hb(.9)), q(*hb(PUNTA_FIN))], (40, 42, 45), 1.6); linea([q(hb(.9)[0] - .04, .9), q(hb(PUNTA_FIN)[0] - .04, PUNTA_FIN)], (206, 208, 204), 1.8)   # charnela del timon con su tira clara
        # emblema del Ala 11 (simplificado): circulo de linea fina con tres aves en negro, abajo y delante
        a, b, r = 12.55, 1.30, .30
        disco(q, a, b, r, NE); disco(q, a, b, r - .025, tono(1.0))
        for da, db, e in ((-.10, .08, .9), (.04, -.02, 1.0), (-.04, -.12, .8)):
            k = .11 * e; D.polygon([q(a + da - k, b + db + k * .35), q(a + da, b + db - k * .15), q(a + da + k, b + db + k * .45), q(a + da + k * .15, b + db - k * .45), q(a + da - k * .2, b + db - k * .4)], fill=NE)
        D.polygon([q(14.02, 2.47), q(14.10, 2.62), q(14.13, 2.55), q(14.20, 2.66), q(14.22, 2.47)], fill=NE)              # emblema pequeño junto a la cruz
        rotulo(q, 13.55, 2.12, "C.16-41", .17, NE, lado, fina=True)
    cierra()
