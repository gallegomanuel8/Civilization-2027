"""EF-18M Hornet (C.15) del Ejercito del Aire, para tools/shipgen.py.

Sustituye la malla de la plantilla FA-18 del Megamod y conserva su esqueleto: morro, centro y cola van a sus huesos, cada ala al suyo,
los timones de direccion a bone_WING_R02/R03 y los estabilizadores a bone_WING_L01/R01, para que sirvan las animaciones.

Todo se da en metros: x (+ = izquierda del avion), s = distancia desde la punta del morro y h = altura sobre la punta del morro.
Medidas reales: 17,07 m de largo, 11,43 m de envergadura (12,31 con los misiles de punta) y unos 6,6 m de estabilizador.
Perfil medido en una foto del 46-01 (C.15-73); planta, frente y marcas, de fotos del Ala 12 y del Ala 15. Marcas del Ala 12: 12-18 / C.15-60.
Ronda 12 (fases 0 a 5): el perfil superpuesto a la foto del 46-01 coincide en morro, cabina, lomo, derivas y deposito; toberas 0,3 m mas cortas
  (acababan casi en la punta del estabilizador), escarapela del costado 0,37 m mas adelante y labio de las tomas del gris del avion (se veia blanco desde abajo).
Ronda 11: morro mas ancho en planta (casi de lados paralelos desde la cabina hasta el radomo) y radomo romo con la punta redondeada, como en las fotos desde arriba y de frente; el perfil no cambia.
Ronda 10: armas y sensores: cuatro AIM-120 AMRAAM (dos en las estaciones del fuselaje con LAU-116 y dos en los soportes exteriores con LAU-127), Sidewinder con cupula de cristal, depositos FPU-8 de 330 galones sin aletas con tirantes, tapon y purga, y Litening con cabeza giratoria, ventana y cono de cola. Menos divisiones en LEX, gondolas, cuerpo central, espina y tomas para no pasar de 17.000 triangulos.
Ronda 9: cola: estabilizadores con la punta ancha y redondeada y carena del actuador; toberas del F404 con collar, anillo de titanio, petalos con juntas y borde dentado, labio oscuro, quemador pardo y estabilizador de llama; cola de castor entre las toberas.
Ronda 8: final de la cabina: el cristal acaba con un borde trasero en diagonal (6,02 m en el borde, 6,70 m arriba) y la cubierta sigue como carenado metalico que se funde con la espina, que delante tiene el ancho de la cabina.
Ronda 7: lomo y panza: la espina baja hasta el aerofreno entre los dos lomos de los motores (de donde nacen las derivas); antena GPS, antenas de alerta, antenas y luz bajo el panza; paneles de tono distinto, puertas, rejillas del LEX, estacion central y suciedad arriba y abajo.
Ronda 6: tomas de aire rehechas con la foto de frente: junto al morro (costado interior a 0,5 m del eje, exterior a 1,15 m), techo recto bajo el LEX, costado interior recto, exterior y fondo en una curva, labio grueso, conducto que se curva hacia el motor y se oscurece, compresor al fondo; parte baja del morro mas estrecha, cuerpo central mas estrecho tras las tomas y LEX que cae hacia fuera.
Ronda 5: fuselaje: tomas en D (costado interior plano junto a la placa separadora perforada), mas atras y bajo la valla del LEX, conducto oscuro y compresor al fondo; gondolas de los motores por debajo con canal central; antenas IFF, descarga de combustible, lanzadores de AMRAAM y mas paneles.
Ronda 4: morro mas estilizado: lomo que sube casi recto del radomo al parabrisas (medido en el 46-01), forma estrecha y alta en planta, radomo mas redondo, cabina mas ancha y LEX que nace en el costado justo bajo el parabrisas.
Ronda 3: LEX con volumen (borde vivo, raiz que sube al fuselaje y union curva con el borde de ataque y el lomo del ala); ala por piezas: cajon, flaps y alerones con hueco de bisagra, plegado, carena de plegado y descargadores.
Ronda 2: morro y cabina rehechos; el borde de la cabina asienta en el costado del morro (alto y de costados casi planos) y el cristal deja ver el interior pintado.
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

# ----------------------------------------------------------------------------- formas (metros)
# morro y cabina: radomo, chinas suaves y costados que bajan hacia las tomas de aire
MORRO_E = [(0, 0, .02, .02, -.02, 0, 2, -1, 2), (.04, 0, .062, .062, -.055, .004, 2, -1, 2), (.12, 0, .11, .10, -.085, .01, 2, -1, 2), (.35, 0, .195, .18, -.13, .03, 2, -1, 2), (.80, 0, .30, .335, -.20, .07, 2.1, -1, 2.1),
           (1.40, 0, .42, .515, -.27, .12, 2.15, -1, 2.15), (2.10, 0, .49, .655, -.33, .17, 2.2, -1, 2.2), (2.80, 0, .53, .80, -.37, .24, 2.25, -1, 2.25), (3.40, 0, .55, .965, -.40, .32, 2.3, -1, 2.3), (4.00, 0, .57, 1.07, -.43, .40, 2.35, -1, 2.35), (4.70, 0, .585, 1.12, -.46, .47, 2.2, -1, 2.45),
           (5.50, 0, .59, 1.14, -.49, .56, 1.9, -1, 2.5), (6.40, 0, .585, 1.15, -.50, .62, 1.7, -1, 2.45), (7.60, 0, .575, 1.12, -.50, .62, 1.7, -1, 2.3)]
# perfil medido en el 46-01: el lomo del morro sube casi recto desde el radomo hasta el parabrisas (0,64 m a 2 m de la punta, 0,82 m a 3 m,
# 0,96 m en la base del parabrisas); en planta es estrecho y alto, y sus costados caen hacia dentro por encima del LEX
MORRO_S = suave(MORRO_E, .30)
# morro afilado: los costados caen hacia dentro por encima del LEX (sin paredes rectas) y la cabina asienta donde acaba esa curva
# cabina: (s, techo, altura del borde) medidos en el perfil del 46-01; el ancho del borde sale del costado del morro, asi la burbuja asienta en la chapa
CABINA_P = [(3.22, .905, .90), (3.55, 1.065, .935), (3.95, 1.275, .965), (4.30, 1.425, .98), (4.75, 1.54, .99), (5.25, 1.585, 1.0), (5.75, 1.57, 1.005), (6.15, 1.51, 1.01), (6.48, 1.445, 1.02)]
# espina: delante tiene el ancho de la cabina, para que el carenado de la cabina se funda con ella sin escalon
DORSO_E = [(6.0, 0, .38, 1.42, .45, .90, 2.4, -1, 2.4), (6.6, 0, .44, 1.41, .45, .89, 2.4, -1, 2.4), (7.1, 0, .46, 1.40, .45, .88, 2.45, -1, 2.45), (7.8, 0, .55, 1.385, .45, .86, 2.55, -1, 2.4),
           (9.0, 0, .63, 1.345, .45, .86, 2.6, -1, 1.85), (10.5, 0, .67, 1.30, .45, .86, 2.6, -1, 1.85), (11.8, 0, .61, 1.17, .45, .82, 2.5, -1, 1.95), (12.8, 0, .44, 1.02, .45, .76, 2.3, -1, 2.05),
           (13.8, 0, .30, .93, .45, .70, 2.2, -1, 2.1), (14.8, 0, .22, .86, .45, .64, 2.1, -1, 2.1), (15.6, 0, .16, .79, .45, .60, 2.0, -1, 2.0)]   # lomo redondo detras de la cabina: de frente no asoma por los lados
DORSO_S = suave(DORSO_E, .55)
# cabina: hasta 6,48 m el borde asienta en el costado del morro; detras sigue como carenado metalico que acaba con la forma de la espina
CABINA = [(s, ancho(MORRO_S, s, z) - .004, t, z) for s, t, z in CABINA_P] + [(s, ancho(DORSO_S, s, z) + g, t + g, z) for s, t, z, g in
          ((6.80, 1.405, 1.03, .008), (7.15, 1.40, 1.035, .005), (7.55, 1.392, 1.04, .002))]
VIDRIO = lambda f: 6.02 + .68 * f            # borde trasero del cristal: a la altura del borde (f = 0) en 6,02 m y arriba (f = 1) en 6,70 m
# centro: el cuerpo ancho de las tomas, el ala y los motores
CENTRO_E = [(7.0, 0, .92, .57, -.40, .08, 3.0), (7.9, 0, 1.17, .665, -.56, .06, 3.2), (9.0, 0, 1.20, .69, -.60, .05, 3.3), (10.6, 0, 1.20, .71, -.52, .07, 3.3), (12.2, 0, 1.17, .72, -.42, .12, 3.2),
            (13.6, 0, 1.12, .78, -.28, .20, 3.0), (14.8, 0, 1.08, .82, -.08, .30, 2.9), (15.6, 0, 1.06, .82, .06, .36, 2.8), (16.0, 0, 1.05, .81, .12, .38, 2.7)]
# gondolas de los motores: por debajo asoman como dos tubos con un canal en medio, donde va el gancho
GONDOLA = lambda sx: [(9.2, sx * .58, .44, .30, -.50, -.04, 2.2), (10.6, sx * .58, .52, .50, -.58, -.03, 2.2), (11.4, sx * .58, .53, .74, -.56, .0, 2.2), (12.4, sx * .58, .53, .82, -.51, .05, 2.3), (13.6, sx * .585, .51, .87, -.42, .12, 2.4),
                      (14.8, sx * .59, .485, .86, -.23, .25, 2.3), (15.88, sx * .60, .465, .80, -.085, .38, 2.1)]          # por arriba forman los dos lomos de los motores
# tomas de aire en D: el costado interior casi plano junto a la placa separadora, el exterior redondo; el techo pegado bajo el LEX
# boca como en la foto de frente: techo recto bajo el LEX, costado interior recto junto a la placa separadora y el exterior y el fondo en una curva
# (secciones: s, centro, semiancho, techo, fondo, altura media, exponente de abajo, costado interior y exponente de arriba)
TOMA = lambda sx: [(6.50, sx * .83, .33, .52, -.36, .12, 2.1, .50, 5.0), (6.85, sx * .84, .34, .545, -.42, .10, 2.2, .50, 4.5), (7.4, sx * .85, .35, .575, -.48, .08, 2.4, .51, 3.8),
                   (8.1, sx * .87, .34, .60, -.55, .05, 2.7, .53, 3.0), (8.8, sx * .88, .32, .60, -.55, .05, 2.8, .56, 2.8)]
ALA = lambda x: .52 - .012 * (x - 1.2)               # plano medio del ala: casi sin diedro
def borde(x): return 7.20 + .503 * x, 12.02 - .0446 * x       # bordes de ataque (26,7 grados) y de salida a la distancia x del eje
PUNTA = 5.715                                                   # media envergadura sin misiles
CANT = math.radians(20)                                         # derivas inclinadas 20 grados hacia fuera
def deriva(sx, s, e, d=0.0):
    """Punto de la deriva: a 'e' metros de la raiz, medidos en su plano, y 'd' metros hacia fuera de su plano."""
    return (sx * (1.0 + e * math.sin(CANT) + d * math.cos(CANT)), s, .72 + e * math.cos(CANT) - d * math.sin(CANT))
FIN = (11.65, 14.60, 13.75, 14.88, 2.62)                       # raiz (ataque, salida), punta (ataque, salida) y envergadura de la deriva
def fin_borde(e): f = e / FIN[4]; return FIN[0] + (FIN[2] - FIN[0]) * f, FIN[1] + (FIN[3] - FIN[1]) * f
BISAGRA, TIMON = .70, .58                                       # el timon ocupa el 30 % trasero de la cuerda y el 58 % bajo de la deriva
def estab(x):
    """Estabilizador: borde de ataque a 41 grados, salida casi recta y punta redondeada (como en las fotos del Ala 15 y del 12-18)."""
    f = (x - 1.12) / (3.29 - 1.12); r = max(0.0, (x - 3.08) / .24) ** 2.2
    return 14.35 + 1.77 * f + .42 * r, 16.95 + .09 * f - .34 * r, .36 - .03 * (x - 1.12)
TANQUE, MISIL_P = 2.35, 3.40                                    # soportes interior (deposito) y exterior

def gw(f, perfil=PERFIL):
    """Grueso relativo del perfil en la fraccion de cuerda f."""
    for (f0, g0), (f1, g1) in zip(perfil, perfil[1:]):
        if f <= f1: return g0 + (g1 - g0) * (f - f0) / max(1e-9, f1 - f0)
    return perfil[-1][1]
GRUESO = lambda x: .052 * (borde(x)[1] - borde(x)[0]) * (1 - .06 * x)        # grueso del ala: 5 % en la raiz, algo menos en la punta
def punto_ala(sx, x, f, lado, g=None):
    a, z = borde(x); return (sx * x, a + (z - a) * f, ALA(x) - .01 * f + lado * (gw(f) if g is None else g) * GRUESO(x))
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

LEX_E = [(3.00, 0, .600), (3.30, .05, .605), (3.70, .70, .600), (4.20, .93, .590), (5.00, 1.18, .585), (5.80, 1.43, .580), (6.60, 1.68, .578), (7.30, 1.92, .575), (7.90, 2.14, .570),
         (8.25, 2.32, .582), (8.50, 2.56, .560), (8.68, 2.86, .540), (9.05, 2.25, .630), (9.60, 1.45, .655)]          # (s, borde exterior, altura del borde)
def lex_raiz(s, he=.62):
    """Costado del fuselaje donde nace el LEX y alto de su raiz: la raiz sube unos 12 cm sobre el borde y se pega a la chapa."""
    h = he + (.12 if s < 8.6 else max(.07, .12 - .06 * (s - 8.6)))
    x = ancho(MORRO_S, s, h) if s < 7.4 else ancho(DORSO_E, s, h)
    return x - .015, h
def lex(S, sx):
    """LEX: cuchilla de borde vivo que engorda hacia el fuselaje, se curva hacia arriba en la raiz y se funde con el borde de ataque y el lomo del ala."""
    F = (0, .25, .5, .75, .93, 1); n = len(LEX_E) - 2
    E0 = [(s, ancho(MORRO_S, s, he) + x if s < 3.6 else x, he) for s, x, he in LEX_E]; E = suave(E0[:n], .32) + E0[n:]
    def sec(s, xo, he, lado):
        xi, rt = lex_raiz(s, he); rb = he - .06
        if s < 3.6: rb = he - .03 - .03 * max(0, (s - 2.0) / 1.6)        # arista del morro: sale de la chapa
        return [(sx * (xi + (xo - xi) * f), s, (he + (rt - he) * (1 - f) ** .65) if lado > 0 else (he - (he - rb) * (1 - f) ** .9 - .004)) for f in F]
    for lado, kind in ((1, "lex"), (-1, "panza")):
        L = [sec(*e, lado) for e in E]
        for i in range(len(E) - 1):
            sm = (E[i][0] + E[i + 1][0]) / 2
            for k in range(len(F) - 1): cara(S, [L[i][k], L[i][k + 1], L[i + 1][k + 1], L[i + 1][k]], kind, (0, sm, .62 - lado * .5), "lex_%d_%s" % (sx, "s" if lado > 0 else "b"))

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

def ala(S, sx):
    b = WL if sx > 0 else WR
    # cajon del ala con el flap de borde de ataque; flaps y alerones aparte, con el hueco de la bisagra; plegado entre 3,85 y 4,05 m
    tira(S, sx, (.92, 1.6, 2.2, 2.9, 3.6, 3.85), FR, b, "ala_%d" % sx, "hueco")
    tira(S, sx, (3.85, 4.05), FR[:-1] + (.86, .93, 1), b, "ala_%d" % sx, None, (True, True))
    tira(S, sx, (4.05, 4.6, 5.1, 5.55), FR, b, "ala_%d" % sx, "hueco")
    tira(S, sx, (5.55, PUNTA), FR[:-1] + (.86, .93, 1), b, "ala_%d" % sx, None, (True, True))
    FLAP = ((.795, 0), (.805, .13), (.83, .17), (.88, .13), (.94, .075), (1, .012))
    for xs in ((1.07, 1.6, 2.2, 2.9, 3.6, 3.835), (4.065, 4.6, 5.1, 5.535)): tira(S, sx, xs, tuple(f for f, _ in FLAP), b, "ala_%d" % sx, None, (True, True), FLAP)
    # carena de la bisagra de plegado (debajo) y descargadores estaticos del aleron
    x = 3.95; a, z = borde(x); h = ALA(x) - GRUESO(x) * .45
    cuerpo(S, [(a + (z - a) * .18, sx * x, .01, h, h - .01, h - .005, 2), (a + (z - a) * .25, sx * x, .09, h, h - .06, h - .02, 2.6), (a + (z - a) * .70, sx * x, .09, h, h - .06, h - .02, 2.6), (a + (z - a) * .78, sx * x, .01, h, h - .01, h - .005, 2)], 12, "ala_inf", "pliegue_%d" % sx, b)
    for x in (4.7, 5.3):
        p = punto_ala(sx, x, 1, 0, 0); tubo(S, p, (p[0], p[1] + .14, p[2]), .006, "oscuro", 4, b, .004, False)
    lex(S, sx)
    # valla del LEX, cerca del fuselaje
    xv = 1.32; hv = lambda s: .575 + (lex_raiz(s, .575)[1] - .575) * (1 - (xv - lex_raiz(s, .575)[0]) / (1.95 - lex_raiz(s, .575)[0])) ** .65
    chapa(S, [(sx * xv, 7.05, hv(7.05) - .01), (sx * xv, 7.30, hv(7.30) + .22), (sx * xv, 7.80, hv(7.80) + .22), (sx * xv, 7.95, hv(7.95) - .01)], .022, (1, 0, 0), "lex", BODY, "valla_%d" % sx)
    # soportes subalares: interior con deposito, exterior vacio
    for xx, s0, s1, baja in ((TANQUE, 8.70, 10.85, .42), (MISIL_P, 9.55, 11.30, .30)):
        h = ALA(xx) - .06; x = sx * xx
        chapa(S, [(x, s0, h), (x, s0 + .25, h - baja * .8), (x, s0 + .45, h - baja), (x, s1 - .35, h - baja), (x, s1, h - baja * .5), (x, s1 + .05, h)], .09, (1, 0, 0), "gris", b, "sop_%d_%d" % (sx, xx * 10))
    # deposito de 330 galones en el soporte interior
    x = sx * TANQUE; h = ALA(TANQUE) - .06 - .42 - .33; hp = ALA(TANQUE) - .06 - .42
    PD = [(7.10, .012), (7.22, .085), (7.50, .185), (7.95, .27), (8.55, .318), (9.2, .33), (10.5, .33), (11.1, .315), (11.6, .26), (11.95, .18), (12.18, .085), (12.28, .03)]
    cuerpo(S, suave([(s, x, r, h + r, h - r, h, 2) for s, r in PD], .45), 16, "deposito", "dep_%d" % sx, b, None, "oscuro", media=True)
    tubo(S, (x, 12.27, h), (x, 12.36, h), .025, "oscuro", 6, b, .012)                                                            # purga de la cola
    tubo(S, (x + sx * .08, 8.70, h + .315), (x + sx * .085, 8.70, h + .345), .045, "claro", 8, b, .04)                           # tapon de llenado
    for s in (9.25, 10.35):                                                                                                    # tirantes del soporte
        for e in (1, -1): chapa(S, [(x + e * .03, s, hp + .02), (x + e * .045, s + .06, hp + .02), (x + e * .20, s + .06, h + .29), (x + e * .20, s, h + .29)], .02, (0, 1, 0), "oscuro", b)
    # rail de punta (LAU-7) y Sidewinder
    xr = sx * (PUNTA + .03); hr = ALA(PUNTA); a, z = borde(PUNTA)
    chapa(S, [(xr, a - .25, hr + .02), (xr, a - .10, hr + .05), (xr, z - .05, hr + .05), (xr, z + .05, hr + .02), (xr, z + .05, hr - .07), (xr, a - .25, hr - .07)], .09, (1, 0, 0), "gris", b, "rail_%d" % sx)
    xm = sx * (PUNTA + .03); hm = hr - .07 - .07; s0, lar, r = a - 1.10, 2.87, .064
    tubo(S, (xm, s0, hm), (xm, s0 + .12, hm), r * .62, "misil", 12, b, r, False); tubo(S, (xm, s0 - .035, hm), (xm, s0, hm), r * .25, "cupula", 10, b, r * .62, False)
    tubo(S, (xm, s0 - .045, hm), (xm, s0 - .035, hm), .002, "cupula", 6, b, r * .25, False)
    V = [.12, .55, .62, .90, .95, lar]; K = ["misil", "banda0", "misil", "banda1", "misil"]
    for kk, p, zz in zip(K, V, V[1:]): tubo(S, (xm, s0 + p, hm), (xm, s0 + zz, hm), r, kk, 12, b, None, False)
    tubo(S, (xm, s0 + lar, hm), (xm, s0 + lar + .03, hm), r * .9, "oscuro", 10, b, r * .6)
    aletas(S, xm, hm, s0 + .25, s0 + .42, r, r + .17, "aleta_m", b, .785, .12); aletas(S, xm, hm, s0 + lar - .55, s0 + lar - .05, r, r + .20, "aleta_m", b, .785, .28)
    for k in range(4): w = .785 + k * math.pi / 2; c, d = math.cos(w), math.sin(w); R_ = r + .195; tubo(S, (xm + c * R_ - d * .012, s0 + lar - .10, hm + d * R_ + c * .012), (xm + c * R_ + d * .012, s0 + lar - .10, hm + d * R_ - c * .012), .03, "claro", 8, b)
    for s in (s0 + .7, s0 + 1.6, s0 + 2.4): chapa(S, [(xm, s, hm + r - .01), (xm, s, hm + .14), (xm, s + .08, hm + .14), (xm, s + .08, hm + r - .01)], .05, (1, 0, 0), "oscuro", b)
    hp = ALA(MISIL_P) - .06 - .30; xa = sx * MISIL_P
    chapa(S, [(xa, 9.30, hp + .01), (xa, 9.36, hp - .07), (xa, 11.50, hp - .07), (xa, 11.60, hp + .01)], .07, (1, 0, 0), "gris", b, "lau127_%d" % sx)      # rail LAU-127
    amraam(S, xa, 8.85, hp - .07 - .089 - .004, b)
    # luces de navegacion en la raiz de la punta y carenas de los actuadores bajo el borde de salida
    tubo(S, (sx * (PUNTA - .05), a + .30, hr), (sx * (PUNTA - .05), a + .45, hr), .03, "luz_i" if sx > 0 else "luz_d", 6, b, .02)
    for xx in (1.9, 3.1, 4.55):
        a_, z_ = borde(xx); h = ALA(xx); cuerpo(S, [(z_ - .55, sx * xx, .01, h - .03, h - .05, h - .04, 2), (z_ - .40, sx * xx, .04, h - .02, h - .10, h - .06, 2.4), (z_ - .05, sx * xx, .035, h - .02, h - .08, h - .05, 2.4), (z_ + .06, sx * xx, .008, h - .03, h - .045, h - .04, 2)], 8, "ala_inf", "act_%d_%d" % (sx, xx * 10), b)

def cola(S, sx):
    # deriva fija y timon de direccion (el timon tiene su propio hueso)
    nz = (sx * math.cos(CANT), 0, -math.sin(CANT)); E = []; ET = []; t = lambda a, z: .045 * (z - a)
    for e in (0, .5, 1.0, TIMON * FIN[4]):
        a, z = fin_borde(e); hz = a + (z - a) * BISAGRA; E.append((deriva(sx, a, e), deriva(sx, hz - .008, e), t(a, z) * BISAGRA)); ET.append((deriva(sx, hz + .004, e), deriva(sx, z, e), t(a, z) * .32))
    for e in (TIMON * FIN[4] + .001, 1.9, 2.3, FIN[4]): a, z = fin_borde(e); E.append((deriva(sx, a, e), deriva(sx, z, e), t(a, z)))
    plano(S, E, "deriva", "deriva_%d" % sx, nz, TAIL, kinds={1: "deriva", -1: "deriva_in"}, perfil=((0, 0), (.02, .25), (.08, .45), (.2, .62), (.4, .70), (.6, .62), (.82, .38), (1, .10)))
    plano(S, ET, "deriva", "timon_%d" % sx, nz, TIM[sx], tapa=2, kinds={1: "deriva", -1: "deriva_in"}, perfil=((0, 0), (.05, .70), (.25, .85), (.6, .5), (1, .05)))
    # carena del pie de la deriva y antenas de la punta
    a, z = fin_borde(FIN[4]); tubo(S, deriva(sx, z - .25, FIN[4] - .02), deriva(sx, z + .08, FIN[4] - .02), .035, "claro", 6, TAIL, .02)
    for e, L in ((1.62, .30), (2.05, .26)): a, z = fin_borde(e); P = [deriva(sx, z - .25, e, .01), deriva(sx, z - .25 + L, e, .01)]; tubo(S, P[0], P[1], .022, "oscuro", 6, TAIL, .016)
    # estabilizador
    E = [((sx * x, estab(x)[0], estab(x)[2]), (sx * x, estab(x)[1], estab(x)[2]), .042 * (estab(x)[1] - estab(x)[0])) for x in (1.0, 1.6, 2.3, 2.9, 3.08, 3.18, 3.25, 3.30, 3.32)]
    plano(S, E, "estab", "estab_%d" % sx, (0, 0, 1), EST[sx], kinds={1: "estab", -1: "ala_inf"})
    tubo(S, (sx * 1.05, 15.05, .36), (sx * .98, 15.05, .36), .09, "oscuro", 10, EST[sx])          # pivote
    # carena del actuador del estabilizador en el costado, bajo la raiz
    cuerpo(S, suave([(14.05, sx * 1.04, .01, .21, .19, .20, 2), (14.35, sx * 1.06, .075, .27, .11, .19, 2.4), (15.2, sx * 1.07, .085, .28, .10, .19, 2.6), (15.75, sx * 1.06, .05, .25, .13, .19, 2.4), (15.95, sx * 1.05, .01, .21, .17, .19, 2)], .4), 8, "gris", "act_est_%d" % sx, TAIL, media=True)

def tobera(S, sx):
    """Ronda 12: tobera 0,3 m mas corta; acababa casi en la punta del estabilizador y en la foto del 46-01 acaba unos 0,5 m antes.
    Tobera del F404: collar del color del fuselaje, anillo de titanio, petalos con sus juntas que se estrechan y acaban en dientes,
    labio oscuro y, dentro, el quemador pardo con el estabilizador de llama al fondo."""
    x, h, N = sx * .60, .38, 24
    def ring(s, r, alt=0.0, ds=0.0):
        return [(x + r * (1 - alt * (j % 2)) * math.cos(2 * math.pi * j / N), s + (ds if j % 2 == 0 else 0), h + r * (1 - alt * (j % 2)) * math.sin(2 * math.pi * j / N)) for j in range(N)]
    capas = [(ring(15.86, .470), None), (ring(15.944, .468), "gris"), (ring(15.947, .452), "oscuro"), (ring(16.049, .450), "tobera0"), (ring(16.063, .446, .014), "tobera0"),
             (ring(16.308, .425, .014), "petalo"), (ring(16.560, .396, .016, .032), "petalo"), (ring(16.560, .372, 0, .032), "tobera3"), (ring(16.308, .356), "tobera2"), (ring(15.993, .350), "quemador")]
    for i in range(len(capas) - 1):
        A, B, kind = capas[i][0], capas[i + 1][0], capas[i + 1][1]; dentro = i >= 6
        for j in range(N):
            k = (j + 1) % N; P = [A[j], A[k], B[k], B[j]]; m = [sum(v) / 4 for v in zip(*P)]
            o = (x + (m[0] - x) * (2 if dentro else 0), m[1], h + (m[2] - h) * (2 if dentro else 0))
            kk = kind if kind != "petalo" else ("tobera1" if (j // 2) % 2 == 0 else "tobera1b")
            cara(S, P, kk, o, None, TAIL)
    F = capas[-1][0]; cara(S, F[N // 4:] + F[:N // 4], "motor", (x, 16.378, h), None, TAIL)
    tubo(S, (x, 16.000, h), (x, 16.042, h), .20, "oscuro", 12, TAIL, .17); tubo(S, (x, 16.000, h), (x, 16.070, h), .07, "tobera2", 10, TAIL, .03)     # estabilizador de llama y cono

def build():
    S = sg.Ship()
    cuerpo(S, suave(MORRO_E, .30), 24, "gris", "morro", kinds={"b": "panza", "s": "lomo"})
    cuerpo(S, DORSO_S, 24, "lomo", "dorso", kinds={"b": "oscuro"})
    cuerpo(S, suave(CENTRO_E, .55), 28, "gris", "centro", None, None, "gris", kinds={"b": "panza", "s": "lomo"})
    for sx in (1, -1):
        cuerpo(S, suave(TOMA(sx), .35), 20, "gris", "toma_%d" % sx, BODY, None, None, kinds={"b": "panza", "s": "lomo"})
        # labio y conducto de la toma, con el motor al fondo
        # labio grueso y redondeado; el conducto se estrecha, se curva hacia dentro (hacia el motor) y se oscurece
        e0 = TOMA(sx)[0]; NB = 20
        f = lambda s, d, dx=0, dz=0: (s, e0[1] - sx * dx, e0[2] - d, e0[3] - d + dz, e0[4] + d + dz, e0[5] + dz, e0[6], e0[7] + d - dx, e0[8])
        A0 = [f(6.505, -.012), f(6.475, .010), f(6.468, .030), f(6.49, .052), f(6.56, .064), f(6.95, .072, .02), f(7.5, .085, .08, .02), f(8.2, .10, .20, .03)]
        K = ["labio", "labio", "labio", "labio", "labio", "conducto", "conducto2"]
        L = [anillo(e, NB) for e in A0]
        for i, (A, B) in enumerate(zip(L, L[1:])):
            cx_, zc_ = A0[i][1], A0[i][5]
            for k in range(NB):
                j = (k + 1) % NB; m = [sum(v) / 4 for v in zip(A[k], A[j], B[j], B[k])]
                fuera = (cx_ + (m[0] - cx_) * 2, m[1] + (.4 if i < 2 else 0), zc_ + (m[2] - zc_) * 2) if i < 2 else (cx_ + (m[0] - cx_) * .3, m[1], zc_ + (m[2] - zc_) * .3)
                cara(S, [A[k], A[j], B[j], B[k]], K[i], fuera, "boca%d_%d_%d" % (sx, i, k // 7), FRONT if i < 5 else BODY)
        ef = A0[-1]
        cara(S, L[-1][NB // 4:] + L[-1][:NB // 4], "motor", (ef[1], 8.7, ef[5]), "fan_%d" % sx, BODY)                                                 # cara del compresor (pintada)
        tubo(S, (ef[1], 8.19, ef[5]), (ef[1], 8.05, ef[5]), .10, "oscuro", 12, BODY, .015)                                  # cono del compresor
        # placa separadora de la capa limite
        chapa(S, [(sx * .475, 6.10, .52), (sx * .475, 6.45, .54), (sx * .475, 7.7, .57), (sx * .475, 7.7, -.48), (sx * .475, 6.45, -.40), (sx * .475, 6.23, -.25)], .022, (1, 0, 0), "separador", FRONT, "sep_%d" % sx)
        for s in (6.95, 7.45): chapa(S, [(sx * .455, s, .40), (sx * .455, s + .08, .40), (sx * .455, s + .08, -.28), (sx * .455, s, -.28)], .03, (1, 0, 0), "oscuro", BODY)       # soportes de la placa
        # gondola del motor y lanzadores de AMRAAM (vacios) en la esquina de la toma
        cuerpo(S, suave(GONDOLA(sx), .65), 20, "panza", "gond_%d" % sx, None, None, None, kinds={"s": "lomo", "i": "gris", "d": "gris"})
        for s0 in (9.85, 11.75): chapa(S, [(sx * .93, s0, -.38), (sx * .93, s0 + .04, -.50), (sx * .93, s0 + .22, -.50), (sx * .93, s0 + .26, -.38)], .05, (1, 0, 0), "oscuro", None)      # ganchos LAU-116
        amraam(S, sx * .93, 9.25, -.50 - .089 - .002, BODY)
        # antenas IFF ante el parabrisas
        x = sx * .17; chapa(S, [(x, 2.95, .83), (x, 2.99, .93), (x, 3.03, .93), (x, 3.06, .83)], .012, (1, 0, 0), "claro", FRONT)
        tobera(S, sx)
        ala(S, sx); cola(S, sx)
    # cabina: parabrisas y cubierta de una pieza, con el arco del parabrisas en relieve
    C = suave(CABINA, .20); K = 14; R = [[(a * math.copysign(abs(math.cos(w)) ** .85, math.cos(w)), s, z + (t - z) * math.sin(w) ** .85) for w in (math.pi * k / K for k in range(K + 1))] for s, a, t, z in C]
    for i, (s, a, t_, z) in enumerate(C):                              # atras, el carenado toma la seccion exacta de la espina (un poco por fuera)
        if s < 6.79: continue
        j = max(0, min(len(DORSO_S) - 2, sum(e[0] <= s for e in DORSO_S) - 1)); u = (s - DORSO_S[j][0]) / (DORSO_S[j + 1][0] - DORSO_S[j][0])
        e = [p + (q - p) * u for p, q in zip(DORSO_S[j], DORSO_S[j + 1])]; g = .006 if s < 7.0 else .004 if s < 7.4 else .002
        R[i] = anillo((s, 0, e[2] + g, e[3] + g, e[4], e[5], e[6]), 2 * K)[:K + 1]
    for (A, B, e, e1) in zip(R, R[1:], C, C[1:]):
        for k in range(K):
            f = math.sin(math.pi * (k + .5) / K) ** .85; vidrio = (e[0] + e1[0]) / 2 < VIDRIO(f); z = "i" if k < 5 else "s:0" if k < 9 else "d"
            cara(S, [A[k], A[k + 1], B[k + 1], B[k]], "cristal" if vidrio else "lomo", (0, e[0], .85), ("cabina_" if vidrio else "carena_") + z, FRONT)
    def perfil(s, e):
        i = max(0, min(len(C) - 2, sum(c[0] <= s for c in C) - 1)); v = (s - C[i][0]) / (C[i + 1][0] - C[i][0]); _, a, t, z = [p + (q - p) * v for p, q in zip(C[i], C[i + 1])]
        return [((a + e) * math.copysign(abs(math.cos(w)) ** .85, math.cos(w)), s, z + (t - z + e) * math.sin(w) ** .85) for w in (math.pi * k / 14 for k in range(15))]
    for s0, s1, g, n in ((4.26, 4.38, .024, "arco"),):
        A, B, A0, B0 = perfil(s0, g), perfil(s1, g), perfil(s0, 0), perfil(s1, 0)
        for k in range(14):
            for P, o in (([A[k], A[k + 1], B[k + 1], B[k]], (0, s0, .9)), ([A0[k], A0[k + 1], A[k + 1], A[k]], (0, s0 + 1, .9)), ([B0[k], B0[k + 1], B[k + 1], B[k]], (0, s1 - 1, .9))): cara(S, P, "marco", o, n + "%d" % (k // 5), FRONT)
    for sx in (1, -1):                                                 # railes de la cubierta, hasta el borde trasero del cristal
        L = [(sx * (a + .006), s, z + .008) for s, a, t, z in C[1:] if s <= VIDRIO(0) + .05]
        for p, q in zip(L, L[1:]): tubo(S, p, q, .016, "marco", 5, FRONT, None, False)
    # junta del borde trasero del cristal: una linea en diagonal sobre el carenado
    B = [perfil(VIDRIO(math.sin(math.pi * k / 14) ** .85), .006)[k] for k in range(15)]
    for p, q in zip(B, B[1:]): tubo(S, p, q, .011, "marco", 5, FRONT, None, False)
    # sondas, antenas y luces
    for sx in (1, -1):
        x = sx * (ancho(MORRO_E, 1.80, .08) - .004); tubo(S, (x, 1.80, .08), (x + sx * .05, 1.80, .08), .02, "oscuro", 6, FRONT); tubo(S, (x + sx * .05, 1.82, .08), (x + sx * .05, 1.62, .08), .013, "claro", 6, FRONT, .008)     # tubos pitot
        x = sx * (ancho(MORRO_E, 2.92, .52) - .004); chapa(S, [(x + sx * .03, 2.90, .53), (x + sx * .03, 3.06, .66), (x + sx * .03, 3.10, .64), (x + sx * .03, 2.97, .515)], .012, (1, 0, 0), "oscuro", FRONT)    # veleta de angulo de ataque
        tubo(S, (x, 2.94, .53), (x + sx * .035, 2.94, .53), .02, "oscuro", 6, FRONT)
    chapa(S, [(0, 7.35, 1.38), (0, 7.42, 1.60), (0, 7.55, 1.60), (0, 7.62, 1.38)], .025, (1, 0, 0), "oscuro", BODY)                # antenas de la espina
    chapa(S, [(0, 9.70, 1.33), (0, 9.76, 1.50), (0, 9.86, 1.50), (0, 9.92, 1.33)], .025, (1, 0, 0), "oscuro", BODY)
    tubo(S, (0, 8.55, 1.35), (0, 8.55, 1.385), .06, "rojo", 8, BODY, .045)                                                           # luz anticolision
    chapa(S, [(0, 3.2, -.38), (0, 3.26, -.52), (0, 3.36, -.52), (0, 3.42, -.38)], .025, (1, 0, 0), "oscuro", FRONT)                # antena ventral
    chapa(S, [(0, 12.0, -.38), (0, 12.06, -.52), (0, 12.16, -.52), (0, 12.22, -.38)], .025, (1, 0, 0), "oscuro", TAIL)
    tubo(S, (0, 15.55, .66), (0, 16.25, .64), .03, "oscuro", 8, TAIL, .025)
    for s, h, L in ((4.4, -.44, .12), (5.3, -.48, .10)): chapa(S, [(0, s, h + .02), (0, s + .04, h - L), (0, s + .10, h - L), (0, s + .16, h + .02)], .02, (1, 0, 0), "oscuro", FRONT)      # antenas bajo el morro
    tubo(S, (0, 9.6, -.58), (0, 9.6, -.62), .055, "rojo", 8, BODY, .04)                                                                  # luz anticolision inferior
    tubo(S, (0, 6.95, 1.35), (0, 6.95, 1.385), .08, "claro", 10, BODY, .05)                                                              # antena GPS
    for sx in (1, -1): tubo(S, (sx * .58, 15.3, .935), (sx * .58, 15.3, .97), .05, "oscuro", 8, TAIL, .035)                             # antenas de alerta sobre los lomos                                                         # descarga de combustible entre las toberas
    cuerpo(S, suave([(15.40, 0, .20, .46, .06, .28, 2.2), (15.95, 0, .16, .42, .08, .26, 2.2), (16.35, 0, .10, .34, .12, .23, 2.1), (16.48, 0, .03, .27, .17, .22, 2)], .2), 12, "gris", "castor", TAIL, None, None, media=True)
    # gancho de apontaje recogido entre los motores
    tubo(S, (0, 14.10, -.16), (0, 15.95, .17), .05, "gancho", 8, TAIL, .045); tubo(S, (0, 15.95, .17), (0, 16.12, .15), .06, "oscuro", 8, TAIL, .05)
    # Litening bajo la toma izquierda (estacion 5L)
    x, h = .86, -.88
    chapa(S, [(x, 7.0, -.46), (x, 7.15, h + .16), (x, 8.7, h + .16), (x, 8.9, -.53)], .07, (1, 0, 0), "gris", BODY, "sop_pod")
    cuerpo(S, suave([(6.50, x, .015, h + .015, h - .015, h, 2), (6.56, x, .10, h + .10, h - .10, h, 2), (6.66, x, .165, h + .165, h - .165, h, 2), (6.80, x, .197, h + .197, h - .197, h, 2), (6.98, x, .197, h + .197, h - .197, h, 2), (7.05, x, .17, h + .17, h - .17, h, 2)], .06), 16, "pod_cab", "pod_cab", BODY, None, None, media=True)
    cuerpo(S, [(7.07, x, .17, h + .17, h - .17, h, 2), (7.14, x, .203, h + .203, h - .203, h, 2), (8.55, x, .203, h + .203, h - .203, h, 2), (8.80, x, .19, h + .19, h - .19, h, 2), (9.0, x, .15, h + .15, h - .15, h, 2), (9.12, x, .09, h + .09, h - .09, h, 2)], 16, "pod", "pod", BODY, None, "oscuro", media=True)
    tubo(S, (x, 7.04, h), (x, 7.08, h), .172, "oscuro", 16, BODY, .172)                                                          # cuello de la cabeza giratoria
    for P in ([(x - .04, 6.60, h - .11), (x - .04, 6.62, h - .16), (x - .04, 6.84, h - .19), (x - .04, 6.84, h - .11)],):          # ventana de los sensores
        chapa(S, [(x + .175, s, z) for _, s, z in P], .02, (1, 0, 0), "optica", BODY); chapa(S, [(x - .175, s, z) for _, s, z in P], .02, (1, 0, 0), "optica", BODY)
    tubo(S, (x, 6.53, h - .03), (x, 6.555, h - .035), .055, "cupula", 10, BODY, .06)
    for sx in (1, -1):                                                 # lumbreras y aletas de refrigeracion del dorso
        chapa(S, [(sx * .48, 10.9, 1.24), (sx * .48, 10.95, 1.32), (sx * .48, 11.45, 1.26), (sx * .48, 11.50, 1.20)], .02, (1, 0, 0), "lomo", BODY)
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
           "motor": (28, 29, 31), "cristal": (70, 84, 96), "hueco": (30, 31, 33), "separador": tono(.78), "optica": (30, 34, 40), "oscuro": (52, 54, 56), "claro": (176, 179, 178), "rojo": (170, 28, 26), "tobera0": (150, 147, 138), "tobera1": (80, 72, 62), "tobera1b": (70, 63, 55), "tobera2": (62, 52, 44), "tobera3": (40, 36, 32), "quemador": (108, 76, 50),
           "misil": (176, 180, 180), "banda0": (196, 156, 44), "banda1": (112, 66, 42), "aleta_m": (164, 168, 168), "luz_i": (176, 30, 28), "luz_d": (34, 128, 70), "marco": (112, 117, 121), "pod": (50, 52, 54), "pod_cab": (128, 134, 136), "amraam": (186, 189, 188), "amraam_p": (212, 212, 206), "junta": (110, 112, 112), "cupula": (60, 74, 86), "gancho": (150, 152, 150)}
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
    def emblema(a, r):
        """Emblema del Ala 12 simplificado: disco claro con orla oscura y una cabeza de felino estilizada."""
        g = r * u; D.ellipse((a[0] - g, a[1] - g, a[0] + g, a[1] + g), fill=(188, 190, 188), outline=(40, 42, 46), width=max(2, int(g * .12)))
        k = g * .55; D.polygon([(a[0] - k, a[1] - k * .2), (a[0] - k * .75, a[1] - k * 1.0), (a[0] - k * .35, a[1] - k * .55), (a[0] + k * .35, a[1] - k * .55), (a[0] + k * .75, a[1] - k * 1.0), (a[0] + k, a[1] - k * .2), (a[0] + k * .55, a[1] + k * .75), (a[0], a[1] + k * .95), (a[0] - k * .55, a[1] + k * .75)], fill=(44, 46, 50))
        for e in (1, -1): D.ellipse((a[0] + e * k * .38 - k * .13, a[1] - k * .2, a[0] + e * k * .38 + k * .13, a[1] + k * .02), fill=(220, 190, 60))
    def aspa(a, w):
        """Cruz de San Andres: aspa negra sobre cuadro blanco."""
        g = w * u / 2; D.rectangle((a[0] - g, a[1] - g, a[0] + g, a[1] + g), fill=(228, 228, 224)); t = max(2, int(g * .28))
        D.line([(a[0] - g * .9, a[1] - g * .9), (a[0] + g * .9, a[1] + g * .9)], fill=NE, width=t); D.line([(a[0] - g * .9, a[1] + g * .9), (a[0] + g * .9, a[1] - g * .9)], fill=NE, width=t)
    # --- morro y cabina
    for sx, z in ((1, "i"), (-1, "d")):
        q = en("morro_" + z)
        D.polygon([q(0, -.1, .6), q(0, 1.55, .6), q(0, 1.55, -.6), q(0, -.1, -.6)], fill=tono(.93))                           # radomo, algo mas oscuro
        D.polygon([q(0, -.1, .3), q(0, .30, .3), q(0, .30, -.3), q(0, -.1, -.3)], fill=(206, 204, 196))                       # punta clara
        linea([q(0, .30, .3), q(0, .30, -.3)], tono(.8), .8); linea([q(0, 1.55, .5), q(0, 1.55, -.4)], NE, 1.3)
        for j in range(3): D.line([q(0, 1.62 + .28 * j, .43), q(0, 1.86 + .28 * j, .43)], fill=(178, 190, 128), width=int(.04 * u))   # luces de formacion
        for s in (2.98, 3.62, 4.32, 5.32, 6.40): linea([q(0, s, 1.1), q(0, s, -.55)])
        linea([q(0, 3.25, .90), q(0, 3.6, .94), q(0, 4.0, .965), q(0, 4.7, .99), q(0, 5.5, 1.0), q(0, 6.5, 1.02)], tono(.66), 1.4)          # junta del borde de la cabina
        linea([q(0, 1.8, .02), q(0, 7.6, .06)], RE); linea([q(0, 3.42, .52), q(0, 7.6, .62)], JU)
        caja(q, 3.05, 3.55, -.22, .05, rem=True); caja(q, 3.70, 4.20, -.30, .22, rem=True); caja(q, 4.45, 5.20, .05, .45, rem=True); caja(q, 5.45, 6.30, -.30, .02, rem=True)
        for s in (1.80, 2.64, 3.44, 4.34, 5.34): remaches([q(0, s + .03, h / 20) for h in range(-9, 16)], paso=.05)
        texto(q(0, 2.40, .12), "12-18", .32, NE)                                                                             # numeral
        D.polygon([q(0, 4.36, .90), q(0, 4.54, .90), q(0, 4.45, .78)], outline=NE, width=int(lw * 1.4))                         # flecha de rescate
        D.rectangle(sorted_box(q(0, 5.22, .93), q(0, 5.70, .80)), fill=NE); [linea([q(0, 5.25, .90 - .03 * j), q(0, 5.67, .90 - .03 * j)], (150, 154, 156), .7) for j in range(3)]
        D.rectangle(sorted_box(q(0, 6.10, 1.06), q(0, 6.30, 1.0)), fill=NE)
        caja(q, 3.70, 4.15, .30, .62, rem=True)
        for s, h in ((2.1, .32), (3.0, -.2), (3.7, .45), (5.0, -.15), (6.0, .4)): a = q(0, s, h); g = .02 * u; D.ellipse((a[0] - g, a[1] - g, a[0] + g, a[1] + g), outline=tono(.6), width=lw)
        D.text(q(0, 3.75, .05), "F", fill=NE, font=font(.07), anchor="mm")
        for j in range(3): linea([q(0, 5.6, -.06 - .035 * j), q(0, 5.95, -.06 - .035 * j)], (110, 114, 116), .8)
        mancha([[q(0, 2.0, -.25), q(0, 6.6, -.3), q(0, 6.6, -.5), q(0, 2.0, -.45)]], (92, 92, 90), 70, .06)
        mancha([[q(0, 6.5, .8), q(0, 7.5, .8), q(0, 7.5, .2), q(0, 6.5, .2)]], (110, 112, 112), 50, .1)
        mancha([[q(0, 3.4, .60), q(0, 7.6, .62), q(0, 7.6, .30), q(0, 3.6, .46)]], (72, 75, 78), 120, .10)                      # sombra bajo el LEX
    for q in tramos("morro_s"):
        D.polygon([q(-.6, -.1, 0), q(.6, -.1, 0), q(.6, 1.55, 0), q(-.6, 1.55, 0)], fill=tono(.93, G2)); D.polygon([q(-.3, -.1, 0), q(.3, -.1, 0), q(.3, .3, 0), q(-.3, .3, 0)], fill=(206, 204, 196)); linea([q(-.6, 1.55, 0), q(.6, 1.55, 0)], NE, 1.3)
        for j, x in enumerate((-.075, 0, .075)): D.ellipse(sorted_box(q(x - .022, 1.72, 0), q(x + .022, 1.86, 0)), fill=(40, 40, 42))      # salidas de gases del cañon
        D.polygon([q(-.18, 3.0, 0), q(.18, 3.0, 0), q(.22, 3.36, 0), q(-.22, 3.36, 0)], fill=tono(.80, G2))                     # antirreflejos ante el parabrisas
        linea([q(-.25, 1.9, 0), q(.25, 1.9, 0), q(.25, 2.8, 0), q(-.25, 2.8, 0), q(-.25, 1.9, 0)], JU, 1.2)
        mancha([[q(-.15, 2.25, 0), q(.15, 2.25, 0), q(.2, 3.3, 0), q(-.2, 3.3, 0)]], (70, 70, 68), 90, .08)
        for s in (2.62, 3.42): linea([q(-.6, s, 0), q(.6, s, 0)])
    for q in tramos("morro_b"):
        D.polygon([q(-.6, -.1, 0), q(.6, -.1, 0), q(.6, 1.55, 0), q(-.6, 1.55, 0)], fill=tono(.93, G3)); D.polygon([q(-.3, -.1, 0), q(.3, -.1, 0), q(.3, .3, 0), q(-.3, .3, 0)], fill=(206, 204, 196))
        linea([q(-.19, 3.7, 0), q(.19, 3.7, 0), q(.19, 5.4, 0), q(-.19, 5.4, 0), q(-.19, 3.7, 0)], JU, 1.4); linea([q(0, 3.7, 0), q(0, 5.4, 0)])
        for s in (1.78, 2.62, 3.42, 5.6, 6.4): linea([q(-.6, s, 0), q(.6, s, 0)])
    # --- compresor al fondo de la toma
    for sx in (1, -1):
        q0 = en("fan_%d" % sx); e0 = TOMA(sx)[0]; c = q0(e0[1] - sx * .20, 8.2, e0[5] + .03); g = .22 * u
        D.ellipse((c[0] - g, c[1] - g * 1.4, c[0] + g, c[1] + g * 1.4), fill=(26, 27, 29))
        for k in range(18): w = 2 * math.pi * k / 18; D.line([(c[0] + .3 * g * math.cos(w), c[1] + .42 * g * math.sin(w)), (c[0] + g * math.cos(w + .25), c[1] + 1.4 * g * math.sin(w + .25))], fill=(52, 54, 58), width=max(1, lw))
        D.ellipse((c[0] - .3 * g, c[1] - .42 * g, c[0] + .3 * g, c[1] + .42 * g), fill=(78, 80, 82))
        for z in "ab":
            q0 = en("sep_%d_%s" % (sx, z))
            for i in range(7):
                for j in range(9): a = q0(sx * .475, 6.6 + .14 * i, -.30 + .09 * j); D.ellipse((a[0] - .012 * u, a[1] - .012 * u, a[0] + .012 * u, a[1] + .012 * u), fill=(70, 72, 74))
            linea([q0(sx * .475, 6.15, .52), q0(sx * .475, 7.7, .57)], JU, 1); linea([q0(sx * .475, 6.25, -.40), q0(sx * .475, 7.7, -.48)], JU, 1)
    # --- tomas de aire
    for sx in (1, -1):
        for z in "ids":
            for q in ([en("toma_%d_%s" % (sx, z))] if z != "s" else tramos("toma_%d_s" % sx)):
                for s in (6.7, 7.4, 8.2): linea([q(sx * .97, s, .6), q(sx * .97, s, -.6)] if z == "s" else [q(0, s, .6), q(0, s, -.6)])
                if z in "id":
                    caja(q, 7.0, 7.8, -.3, .2, rem=True); mancha([[q(0, 6.5, .58), q(0, 8.8, .60), q(0, 8.8, .30), q(0, 6.5, .30)]], (72, 75, 78), 110, .10)
                    linea([q(0, 6.6, .5), q(0, 6.6, -.40)], tono(.75), 1.2); remaches([q(0, 6.65, .48), q(0, 6.65, -.38)])
    # --- centro: costados con la escarapela, puertas de motor y hollin
    for sx, z in ((1, "i"), (-1, "d")):
        q = en("centro_" + z)
        for s in (8.6, 10.1, 11.4, 12.6, 13.9, 15.1): linea([q(0, s, .75), q(0, s, -.6)])
        linea([q(0, 7.0, .30), q(0, 15.9, .36)], RE); remaches([q(0, 7.0, .27), q(0, 15.9, .33)])
        caja(q, 8.8, 9.9, -.45, .05, rem=True); caja(q, 10.3, 11.2, -.40, .10, rem=True); caja(q, 12.8, 13.8, -.30, .55); caja(q, 14.1, 14.95, -.15, .65, rem=True)
        for a0, a1 in ((8.95, 10.95), (12.1, 13.9)):                                                                       # pozos de los AMRAAM
            D.polygon([q(0, a0, -.42), q(0, a1, -.36), q(0, a1, -.50), q(0, a0, -.52)], fill=tono(.72)); linea([q(0, a0, -.42), q(0, a1, -.36)], tono(.55), 1.2)
        P = [q(0, 9.95, -.22), q(0, 11.35, -.22), q(0, 11.35, -.52), q(0, 9.95, -.52)]; linea(P + P[:1], NE, 1.2); remaches(P + P[:1], tono(.66))      # compuerta del tren principal
        for s in (10.2, 11.1): D.rectangle(sorted_box(q(0, s, -.24), q(0, s + .08, -.28)), fill=(60, 62, 64))
        for s, h in ((8.0, .25), (9.4, .55), (11.9, .45), (13.2, .35)): P = [q(0, s, h), q(0, s + .35, h), q(0, s + .35, h - .14), q(0, s, h - .14)]; D.polygon(P, fill=tono(.88)); linea(P + P[:1], tono(.6), .9)
        tornillos(q, ((9.3, .45), (10.6, .5), (12.1, .5), (13.0, .62), (14.4, .7), (15.4, .2)))
        escarapela(q(0, 13.03, .08), .22)                         # 0,37 m mas adelante (foto del 46-01)
        texto(q(0, 11.8, -.2), "NO STEP", .06, NE)
        D.line([q(0, 15.0, .55), q(0, 15.55, .55)], fill=(176, 186, 120), width=int(.035 * u))
        mancha([[q(0, 14.6, .85), q(0, 16.1, .85), q(0, 16.1, -.1), q(0, 14.9, -.2)]], (70, 64, 58), 150, .14)                   # hollin del motor
        mancha([[q(0, 15.3, .7), q(0, 16.05, .7), q(0, 16.05, 0), q(0, 15.3, 0)]], (46, 42, 38), 120, .08)
        for j in range(18): s = 15.25 + .045 * j; linea([q(0, s, .72), q(0, s, -.05)], (90, 84, 78), .5)
    for q in tramos("centro_s"):
        for sx in (1, -1):
            linea([q(sx * .95, 12.0, 0), q(sx * .95, 15.8, 0)], JU, 1.2); remaches([q(sx * .9, 12.0, 0), q(sx * .9, 15.8, 0)])
            D.polygon([q(sx * .78, 14.4, 0), q(sx * 1.05, 14.4, 0), q(sx * 1.05, 15.6, 0), q(sx * .78, 15.6, 0)], fill=tono(.86, G2))
            for j in range(6): linea([q(sx * .80, 14.5 + .18 * j, 0), q(sx * 1.03, 14.5 + .18 * j, 0)], NE, .8)
        for s in (8.6, 10.1, 11.4, 12.6, 13.9, 15.1): linea([q(-1.3, s, 0), q(1.3, s, 0)])
        mancha([[q(-1.2, 14.8, 0), q(1.2, 14.8, 0), q(1.1, 16.1, 0), q(-1.1, 16.1, 0)]], (78, 72, 66), 120, .15)
    for q in tramos("centro_b"):
        for s in (8.6, 10.1, 11.4, 12.6, 13.9, 15.1): linea([q(-1.3, s, 0), q(1.3, s, 0)])
        linea([q(0, 7.0, 0), q(0, 15.9, 0)], RE)
        for sx in (1, -1):
            D.polygon([q(sx * .25, 9.0, 0), q(sx * .55, 9.0, 0), q(sx * .55, 11.0, 0), q(sx * .25, 11.0, 0)], fill=tono(.86, G3)); linea([q(sx * .25, 9.0, 0), q(sx * .55, 9.0, 0), q(sx * .55, 11.0, 0), q(sx * .25, 11.0, 0), q(sx * .25, 9.0, 0)], JU, 1.2)
            escarapela(q(sx * .85, 12.4, 0), .2)
            caja(lambda x, s, h, sx=sx: q(sx * .9 + h, s, 0), 9.4, 11.6, -.25, .25, rem=True)
            for j in range(8): linea([q(sx * .7, 13.2 + .1 * j, 0), q(sx * 1.0, 13.2 + .1 * j, 0)], NE, .7)
        D.polygon([q(-.12, 14.2, 0), q(.12, 14.2, 0), q(.12, 16.0, 0), q(-.12, 16.0, 0)], fill=tono(.7, G3))
        mancha([[q(-1, 13.0, 0), q(1, 13.0, 0), q(1, 16.1, 0), q(-1, 16.1, 0)]], (80, 76, 70), 110, .18)
    # --- gondolas de los motores: paneles, dispensadores de bengalas y suciedad
    for sx in (1, -1):
        for q in tramos("gond_%d_b" % sx):
            x = sx * .58
            for s in (10.1, 11.4, 12.6, 13.9, 15.1): linea([q(x - .45, s, 0), q(x + .45, s, 0)])
            linea([q(x, 9.4, 0), q(x, 15.8, 0)], RE); remaches([q(x + .05, 9.4, 0), q(x + .05, 15.8, 0)])
            for k in range(2):
                a0 = 13.05 + .32 * k; P = [q(x - .16, a0, 0), q(x + .16, a0, 0), q(x + .16, a0 + .26, 0), q(x - .16, a0 + .26, 0)]; D.polygon(P, fill=(44, 46, 48))
                for i in range(1, 6): linea([q(x - .16 + .053 * i, a0, 0), q(x - .16 + .053 * i, a0 + .26, 0)], (90, 92, 94), .6)
            caja(lambda xx, s, h: q(x + h, s, 0), 10.3, 11.2, -.18, .18, rem=True)
            mancha([[q(x - .4, 11.0, 0), q(x + .4, 11.0, 0), q(x + .4, 15.9, 0), q(x - .4, 15.9, 0)]], (84, 80, 74), 110, .15)
    # --- lomos de los motores (arriba) y panza
    rp = random.Random(11)
    def parches(q, x0, x1, s0, s1, n, h=0):
        """Paneles algo mas claros u oscuros, como las chapas cambiadas del avion real."""
        for _ in range(n):
            x = rp.uniform(x0, x1); s = rp.uniform(s0, s1); w = rp.uniform(.12, .32); l = rp.uniform(.25, .7); k = rp.choice((.94, .96, 1.04, 1.06))
            P = [q(x - w, s, h), q(x + w, s, h), q(x + w, s + l, h), q(x - w, s + l, h)]; D.polygon(P, fill=tono(k, G2)); linea(P + P[:1], tono(.72), .8)
    for sx in (1, -1):
        for q in tramos("gond_%d_s" % sx):
            x = sx * .58
            for s in (11.4, 12.6, 13.9, 15.1): linea([q(x - .45, s, 0), q(x + .45, s, 0)])
            linea([q(x - sx * .18, 11.0, 0), q(x - sx * .18, 15.8, 0)], RE); remaches([q(x - sx * .14, 11.0, 0), q(x - sx * .14, 15.8, 0)])
            parches(q, x - .3, x + .3, 11.2, 15.2, 4)
            P = [q(x - .18, 12.75, 0), q(x + .18, 12.75, 0), q(x + .18, 13.6, 0), q(x - .18, 13.6, 0)]; linea(P + P[:1], NE, 1.1); remaches(P + P[:1])      # puerta del motor
            for j in range(5): D.rectangle(sorted_box(q(x + sx * .22, 14.0 + .1 * j, 0), q(x + sx * .30, 14.05 + .1 * j, 0)), fill=NE)              # rejilla
            texto(q(x, 13.25, 0), "NO STEP", .05, NE)
            mancha([[q(x - .4, 14.6, 0), q(x + .4, 14.6, 0), q(x + .4, 15.9, 0), q(x - .4, 15.9, 0)]], (74, 68, 62), 130, .12)
    for q in tramos("morro_b"):
        parches(q, -.25, .25, 1.9, 7.0, 6)
        for s in (4.3, 5.0): linea([q(-.30, s, 0), q(.30, s, 0)], JU, 1)
        remaches([q(-.21, 3.7, 0), q(-.21, 5.4, 0)]); remaches([q(.21, 3.7, 0), q(.21, 5.4, 0)])
        for s in (5.9, 6.6): P = [q(-.12, s, 0), q(.12, s, 0), q(.12, s + .4, 0), q(-.12, s + .4, 0)]; linea(P + P[:1], JU, 1); remaches(P + P[:1])
        texto(q(0, 6.3, 0), "DANGER", .045, (150, 40, 36))
        mancha([[q(-.3, 3.0, 0), q(.3, 3.0, 0), q(.3, 7.5, 0), q(-.3, 7.5, 0)]], (110, 108, 104), 70, .12)
    for q in tramos("centro_b"):
        parches(q, -.9, .9, 7.5, 11.5, 8)
        for x in (-.35, .35): linea([q(x, 7.5, 0), q(x, 10.6, 0)], JU, 1.1); remaches([q(x * .9, 7.5, 0), q(x * .9, 10.6, 0)])
        P = [q(-.3, 8.0, 0), q(.3, 8.0, 0), q(.3, 8.6, 0), q(-.3, 8.6, 0)]; linea(P + P[:1], NE, 1.1); remaches(P + P[:1])                  # estacion central (sin soporte)
        for x in (-.2, .2): D.ellipse(sorted_box(q(x - .03, 8.25, 0), q(x + .03, 8.35, 0)), fill=NE)
        mancha([[q(-.6, 7.5, 0), q(.6, 7.5, 0), q(.4, 11.5, 0), q(-.4, 11.5, 0)]], (96, 92, 86), 90, .15)
    for sx in (1, -1):
        for q in tramos("gond_%d_b" % sx): parches(q, sx * .58 - .3, sx * .58 + .3, 9.5, 14.5, 5)
    for q in tramos("dorso_s"): parches(q, -.4, .4, 6.8, 11.5, 5)
    for sx in (1, -1):                                                                                                      # rejillas del LEX junto al lomo
        q0 = en("lex_%d_s" % sx); q = lambda x, s: q0(sx * x, s, .7)
        for k in range(2):
            a0 = 7.95 + .42 * k; D.polygon([q(.78, a0), q(1.0, a0), q(1.0, a0 + .32), q(.78, a0 + .32)], fill=tono(.8, G2))
            for j in range(7): D.line([q(.80, a0 + .02 + .043 * j), q(.98, a0 + .02 + .043 * j)], fill=NE, width=max(1, int(lw * 1.2)))
        parches(lambda x, s, h: q(x, s), .8, 1.6, 4.5, 8.0, 4)
    # --- dorso: aerofreno, paneles y antenas
    for q in tramos("dorso_s"):
        for s in (7.0, 8.0, 9.2, 10.4, 11.6, 13.8): linea([q(-.8, s, 0), q(.8, s, 0)])
        linea([q(0, 6.5, 0), q(0, 11.6, 0)], RE)
        P = [q(-.42, 11.9, 0), q(.42, 11.9, 0), q(.40, 13.5, 0), q(-.40, 13.5, 0)]; D.polygon(P, fill=tono(.92, G2)); linea(P + P[:1], NE, 1.3); remaches([q(-.36, 12.0, 0), q(.36, 12.0, 0), q(.34, 13.4, 0), q(-.34, 13.4, 0), q(-.36, 12.0, 0)])   # aerofreno
        for x, s in ((-.3, 7.5), (.3, 7.5), (-.35, 9.8), (.35, 9.8), (0, 10.9)): caja(lambda xx, ss, hh, x=x: q(x + hh, ss, 0), s - .2, s + .2, -.15, .15, rem=True)
        for sx in (1, -1): D.polygon([q(sx * .55, 10.9, 0), q(sx * .62, 10.9, 0), q(sx * .62, 11.5, 0), q(sx * .55, 11.5, 0)], fill=NE)
        mancha([[q(-.7, 8, 0), q(.7, 8, 0), q(.7, 11, 0), q(-.7, 11, 0)]], (150, 154, 156), 60, .25)
    for sx, z in ((1, "i"), (-1, "d")):
        q = en("dorso_" + z)
        for s in (7.0, 8.0, 9.2, 10.4, 11.6, 13.8): linea([q(0, s, 1.5), q(0, s, .45)])
        caja(q, 8.1, 9.1, .78, 1.15, rem=True); caja(q, 10.5, 11.5, .75, 1.10, rem=True)
        texto(q(0, 7.4, .95), "2", .1, NE)
    # --- LEX
    for sx in (1, -1):
        q0 = en("lex_%d_b" % sx); q = lambda x, s: q0(sx * x, s, .5)
        mancha([[q(.5, 5.6), q(1.45, 5.6), q(1.6, 8.6), q(.5, 8.6)]], (88, 92, 96), 120, .15)
        q0 = en("lex_%d_s" % sx); q = lambda x, s: q0(sx * x, s, .7)
        linea([q(.62, 5.0, ), q(1.18, 5.0)], JU); linea([q(.62, 6.4), q(1.62, 6.4)], JU); linea([q(.68, 7.6), q(2.0, 7.6)], JU); linea([q(.80, 4.0), q(1.25, 8.6)], RE); remaches([q(.75, 4.0), q(1.20, 8.6)])
        remaches([q(x - .10, s) for s, x, h in LEX_E[1:10]], tono(.74))
        D.line([q(1.0, 4.6), q(1.35, 5.6)], fill=(176, 186, 120), width=int(.035 * u))
        texto(q(1.3, 7.4), "NO STEP", .05, NE)
        mancha([[q(.6, 4.0), q(1.0, 4.0), q(1.5, 8.5), q(.6, 8.5)]], (112, 114, 114), 60, .12)
    # --- alas
    for sx in (1, -1):
        for lado in (1, -1):
            q0 = en("ala_%d_%d" % (sx, lado)); q = lambda x, s: q0(sx * x, s, ALA(x)); bs = lambda x, f: borde(x)[0] + (borde(x)[1] - borde(x)[0]) * f
            rnd.seed(5 + lado + sx); tiras = []
            for k in range(30): x = rnd.uniform(1.4, 5.4); f0 = rnd.uniform(.1, .5); f1 = f0 + rnd.uniform(.12, .4); w = rnd.uniform(.01, .05); tiras.append(([q(x - w, bs(x, f0)), q(x + w, bs(x, f0)), q(x + w * .6, bs(x, min(.98, f1))), q(x - w * .6, bs(x, min(.98, f1)))], k % 2))
            mancha([P for P, k in tiras if k], (100, 102, 104), 55, .035); mancha([P for P, k in tiras if not k], (178, 180, 180), 60, .035)
            linea([q(x, bs(x, .16)) for x in (1.2, 5.7)], JU, 1.2)                                                                # flap de borde de ataque
            for x in (2.4, 3.95, 4.9): linea([q(x, bs(x, 0)), q(x, bs(x, .16))], JU, 1)
            remaches([q(x, bs(x, .19)) for x in (1.2, 5.7)])
            for f in (.35, .55): linea([q(1.3, bs(1.3, f)), q(5.6, bs(5.6, f))], RE, 1); remaches([q(1.3, bs(1.3, f + .015)), q(5.6, bs(5.6, f + .015))])
            for x in (1.9, 2.6, 3.3, 4.6, 5.2): linea([q(x, bs(x, .17)), q(x, bs(x, .77))], tono(.85), 1); remaches([q(x + .03, bs(x, .18)), q(x + .03, bs(x, .76))], tono(.82))
            for x in (3.85, 4.05): linea([q(x, bs(x, 0)), q(x, bs(x, 1))], JU, 1.2)                                              # bisagra de plegado
            remaches([q(3.95, bs(3.95, .02)), q(3.95, bs(3.95, .98))], tono(.66), .045)
            for x0, x1 in ((1.07, 3.835), (4.065, 5.535)):                                                                     # flap y aleron
                linea([q(x0, bs(x0, .80)), q(x1, bs(x1, .80))], tono(.62), 1.1); linea([q(x0, bs(x0, .77)), q(x1, bs(x1, .77))], JU, .9)
                for k in range(1, 5): x = x0 + (x1 - x0) * k / 5; linea([q(x, bs(x, .82)), q(x, bs(x, .99))], tono(.86), .8); remaches([q(x + .025, bs(x, .82)), q(x + .025, bs(x, .99))], tono(.82))
                mancha([[q(x0, bs(x0, .80)), q(x1, bs(x1, .80)), q(x1, bs(x1, .86)), q(x0, bs(x0, .86))]], (104, 104, 102), 70, .03)
            D.line([q(5.30, bs(5.30, .05)), q(5.62, bs(5.62, .05))], fill=(178, 190, 128), width=int(.035 * u))               # luz de formacion
            escarapela(q(3.7, bs(3.7, .42)), .27)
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
            for e in (.5, 1.0, 1.5, 2.0): linea([q(fb(e)[0] + .1, e), q(fb(e)[0] + (fb(e)[1] - fb(e)[0]) * BISAGRA, e)], tono(.85), .9)
            remaches([q(fb(e)[0] + .16, e) for e in (0, FIN[4])])
            e1 = TIMON * FIN[4]; linea([q(fb(e1)[0] + (fb(e1)[1] - fb(e1)[0]) * BISAGRA, e1), q(fb(e1)[1], e1)], NE, 1.2)
            D.line([q(fb(.3)[0] + .35, .3), q(fb(1.2)[0] + .35, 1.2)], fill=(176, 186, 120), width=int(.035 * u))           # luz de formacion
            if lado > 0:
                texto(q(13.95, 1.95), "C.15-60", .12, NE)
                emblema(q(13.55, 1.25), .19)
                a, z = fb(2.05); aspa(q(z - .30, 2.05), .26)
            mancha([[q(fb(0)[0], 0), q(fb(0)[1], 0), q(fb(.5)[1], .5), q(fb(.5)[0], .5)]], (100, 98, 96), 70, .08)
            q0 = en("timon_%d_%d" % (sx, lado)); q = lambda s, e: q0(*deriva(sx, s, e))
            for e in (.4, .8, 1.2): linea([q(fb(e)[0] + (fb(e)[1] - fb(e)[0]) * BISAGRA, e), q(fb(e)[1], e)], tono(.85), .8)
    # --- estabilizadores
    for sx in (1, -1):
        for lado in (1, -1):
            q0 = en("estab_%d_%d" % (sx, lado)); q = lambda x, s: q0(sx * x, s, estab(x)[2])
            linea([q(1.0, estab(1.0)[0] + .18), q(3.08, estab(3.08)[0] + .12)], RE); remaches([q(1.0, estab(1.0)[0] + .22), q(3.08, estab(3.08)[0] + .16)])
            D.polygon([q(x / 20, estab(x / 20)[0] - .02) for x in range(20, 66)] + [q(x / 20, estab(x / 20)[0] + .10) for x in range(65, 19, -1)], fill=tono(.86, G2))     # borde de ataque
            linea([q(1.15, estab(1.15)[1] - .25), q(3.0, estab(3.0)[1] - .25)], JU, 1); remaches([q(1.15, estab(1.15)[1] - .29), q(3.0, estab(3.0)[1] - .29)])
            D.line([q(3.0, estab(3.0)[0] + .30), q(3.0, estab(3.0)[1] - .3)], fill=(178, 190, 128), width=int(.03 * u)) if lado > 0 else None
            for x in (1.6, 2.3, 2.9): linea([q(x, estab(x)[0] + .2), q(x, estab(x)[1] - .1)], tono(.85), .9)
            if lado > 0: texto(q(2.0, 16.1), "NO STEP", .05, NE)
            mancha([[q(1.0, 14.6), q(1.6, 14.9), q(1.6, 16.9), q(1.0, 16.9)]], (90, 86, 80), 90, .1)
    # --- depositos y Litening
    for sx in (1, -1):
        for z in "id":
            q0 = en("dep_%d_%s" % (sx, z)); x = sx * TANQUE + (.33 if z == "i" else -.33); h = ALA(TANQUE) - .81; q = lambda s, v: q0(x, s, h + v)
            for s in (8.4, 9.6, 10.6, 11.4): linea([q(s, .4), q(s, -.4)], JU, 1.2); remaches([q(s + .04, .35), q(s + .04, -.35)], paso=.045)
            linea([q(8.4, .0), q(11.4, .0)], RE); a = q(9.0, .12); g = .05 * u; D.ellipse((a[0] - g, a[1] - g, a[0] + g, a[1] + g), outline=tono(.6), width=lw)
            mancha([[q(8.4, -.1), q(11.5, -.1), q(11.5, -.4), q(8.4, -.4)]], (100, 100, 98), 80, .05)
    for z in "id":
        q0 = en("pod_" + z); q = lambda s, v: q0(.86 + (.2 if z == "i" else -.2), s, -.88 + v)
        for s in (7.2, 8.0, 8.65): linea([q(s, .25), q(s, -.25)], NE, 1)
        texto(q(7.6, .05), "LITENING", .05, (150, 152, 150))
    # --- carenado tras la cabina: mismo tono que la espina y junta del carenado
    for z in ("carena_i", "carena_d", "carena_s:0"):
        if z not in ch: continue
        q = en(z); lado = 1 if z.endswith("i") else -1 if z.endswith("d") else 0
        X = (lambda s, h: q(lado * .5, s, h)) if lado else (lambda s, h: q(h, s, 0))
        mancha([[X(5.9, -.6 if not lado else .9), X(7.7, -.6 if not lado else .9), X(7.7, .6 if not lado else 1.5), X(5.9, .6 if not lado else 1.5)]], (104, 110, 116), 45, .02)
        linea([X(7.05, .9 if lado else -.6), X(7.05, 1.5 if lado else .6)], JU, 1); remaches([X(7.1, .95 if lado else -.5), X(7.1, 1.45 if lado else .5)])
    # --- cabina: reflejos
    for z in ("cabina_i", "cabina_d", "cabina_s:0"):
        q = en(z); lado = 1 if z.endswith("i") else -1 if z.endswith("d") else 0
        if lado:
            X = lambda s, h: q(lado * .5, s, h)
            for j in range(12): h = .70 + .07 * j; D.polygon([X(3.2, h), X(6.6, h), X(6.6, h + .075), X(3.2, h + .075)], fill=tuple(int(a + (b - a) * min(1, j / 10)) for a, b in zip((44, 50, 56), (132, 148, 160))))   # interior abajo, cielo arriba
            D.polygon([X(3.75, .80), X(4.45, 1.02), X(4.55, 1.02), X(4.55, .80)], fill=(30, 32, 34))                          # visera del tablero
            P = [X(4.30, 1.02), X(4.36, 1.24), X(4.48, 1.24), X(4.46, 1.02)]; linea(P + P[:1], (150, 156, 150), 1.2)         # HUD
            D.polygon([X(5.25, .95), X(5.40, 1.30), X(5.62, 1.38), X(5.78, 1.30), X(5.80, .95)], fill=(36, 36, 38))         # asiento
            D.polygon([X(5.45, 1.30), X(5.52, 1.42), X(5.72, 1.42), X(5.76, 1.30)], fill=(52, 50, 46))
            D.polygon([X(5.9, .98), X(6.4, 1.02), X(6.4, 1.08), X(5.9, 1.06)], fill=(40, 42, 44))
            mancha([[X(4.6, 1.40), X(5.9, 1.48), X(5.9, 1.42), X(4.6, 1.33)]], (220, 228, 232), 110, .03)                     # brillo
            mancha([[X(3.6, .90), X(4.1, 1.15), X(4.1, 1.10), X(3.6, .85)]], (200, 210, 216), 80, .02)
        else:
            for j in range(10): x = -.55 + .11 * j; D.polygon([q(x, 3.3, 0), q(x + .11, 3.3, 0), q(x + .11, 6.6, 0), q(x, 6.6, 0)], fill=tuple(int(a + (b - a) * (1 - abs(x + .055) / .55)) for a, b in zip((70, 82, 92), (120, 136, 148))))
            D.polygon([q(-.30, 3.6, 0), q(.30, 3.6, 0), q(.33, 4.45, 0), q(-.33, 4.45, 0)], fill=(34, 36, 38))                 # visera del tablero
            P = [q(-.09, 4.28, 0), q(.09, 4.28, 0), q(.09, 4.46, 0), q(-.09, 4.46, 0)]; linea(P + P[:1], (150, 156, 150), 1.2)
            D.rounded_rectangle(sorted_box(q(-.22, 5.35, 0), q(.22, 5.85, 0)), radius=int(.06 * u), fill=(38, 38, 40)); D.rectangle(sorted_box(q(-.14, 5.55, 0), q(.14, 5.80, 0)), fill=(56, 54, 48))    # asiento
            mancha([[q(.05, 4.6, 0), q(.16, 4.6, 0), q(.2, 6.0, 0), q(.1, 6.0, 0)]], (226, 232, 236), 120, .03)
    cierra()

def sorted_box(a, b): return (min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1]))
