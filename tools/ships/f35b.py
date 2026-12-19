"""F-35B Lightning II de la Armada, para tools/shipgen.py.

Modelo nuevo, hecho de cero: sustituye la malla de la plantilla F-35 de Earth 2022 y conserva su esqueleto y sus animaciones.
La plantilla mide 15,6 m a 18,77 unidades por metro y tiene la punta del morro en y = -141, z = 36: el modelo usa esa misma escala y ese origen.

Todo se da en metros: x (+ = izquierda del avion), s = distancia desde la punta del morro y h = altura sobre la punta del morro.
Medidas reales: 15,60 m de largo, 10,67 m de envergadura y 4,36 m de alto (con el tren). Perfil, planta y frente medidos en las tres vistas
oficiales de Lockheed del F-35B (98,4, 83,0 y 141,3 px/m; la envergadura medida da 10,69 m) y comprobados con fotos.

Ronda 1 (fase 1, fuselaje): secciones transversales con arista viva (morro, arista lateral y hombro de las tomas), cabina, tomas de aire
  en punta con su conducto oscuro y el fondo, carenado del EOTS, carenas del estabilizador y tobera algo inclinada hacia arriba.
  Contra las vistas de Lockheed: perfil de costado (techo y panza) a menos de 2 cm del morro a s 12, planta a menos de 2 cm salvo la boca
  de las tomas y el frente a menos de 4 cm. Pendiente: la puerta auxiliar del lomo (s 6,25, 4 cm) y la cola con el estabilizador
  (en las vistas de Lockheed abarca 7,24 m y Lockheed publica 6,65 m).
Ronda 2 (fase 2, alas y colas): ala con su empalme con la arista, estabilizadores con 5 grados de diedro y derivas inclinadas 20,7 grados,
  cada pieza en su hueso de la plantilla (alas, derivas en R02/R03 y estabilizadores en L01/R01; fuselaje en morro, centro y cola).
  Estabilizador: la forma de Lockheed cortada en los 6,65 m publicados (la foto cenital del F-35I da 6,8 m, como los 6,86 publicados del A).
  Carena del tren bajo la raiz del ala (alto y ancho medidos de frente; largo aproximado). Contra Lockheed: planta del ala y del estabilizador
  a menos de 2 cm, deriva de costado a menos de 2 cm y ala de frente a menos de 1 cm. Sin rendijas: faldon de la cubierta y raiz del ala tapada.
Ronda 3 (fase 3, por zonas, con fotos del F-35B 169164 de los Marines, Iwakuni 2018):
  cola: tobera de 20 petalos facetados con rendijas oscuras, aro claro y fondo; borde del forro en sierra; carenado de la raiz de la deriva.
  morro: arista viva desde la punta, joroba delante del parabrisas y EOTS de cristal facetado que acaba justo en la piel.
  cabina: cristal con la planta de Lockheed (V delante y detras), borde de popa inclinado, marco de chapa levantado 1,5 cm con su V delantera
  y el pico de costado (s 3,07), marco de popa y carenado que se mete en el lomo; bajo el marco, el fuselaje lleva su chaflan.
  lomo: joroba del DAS de popa con su ventana y la piramide de boca oscura, toma pequena del hombro derecho, carenados de los dos hombros
  (s 8,62 a 10,5) y respiradero del hombro izquierdo, todos apoyados en la piel con un rayo vertical (clase Piel); el carenado de popa de
  la cubierta baja ahora con suavidad hasta el lomo (sin pliegue).
  tomas: joroba DSI en la pared del fuselaje (vista de frente de Lockheed: hasta x 1,10, con el pie en x 0,68 y h -0,43), estaciones cada
  12,5 cm hasta el labio, labio con el pie en la joroba y conducto con la forma de la garganta hasta el fondo oscuro (s 5,75); la pared de
  dentro lleva su propio dibujo de textura.
  armas: bodegas cerradas (a ras, solo pintura) y carga externa de "beast mode" documentada: AIM-9X en el soporte de fuera y GBU-12 en
  los del medio y de dentro, en los dos lados. Soportes en x 2,79, 3,99 y 4,84, encajados en la foto de los seis soportes (5 px); el de
  fuera con el lanzador LAU-151 y 10 grados de inclinacion (aproximado). CARGA = False deja solo los soportes.
  costados y panza (tren arriba y puertas cerradas, a ras: solo pintura): costado bajo el ala casi plano y con cantos (de frente, a menos
  de 3 cm de Lockheed entre h -0,25 y -0,75; antes, hasta 8 cm de mas), carena del tren con la forma de frente de Lockheed (sale hasta
  x 2,30 y baja en diagonal al fuselaje; se metia 13 % de mas por la curva suave) y metida en el ala, y antena bajo la panza en s 10,0 a
  10,3 (foto de la Marina Militare; lado a lado aproximado).
Ronda 4 (fase 4, pintura; esquema hipotetico, Espana no tiene F-35): gris FS 36170 en todo el avion con moteado suave; juntas de las
  vistas de costado y planta de Lockheed (pasadas a la piel con un rayo en la direccion de cada vista), mas claras como la cinta del
  revestimiento en las fotos; puertas de la panza (tren, ventilador, bodegas, tobera orientable, toberas de alabeo) aproximadas, con los
  bordes en sierra. Marcas al estilo de los Harrier de la 9a Escuadrilla: ARMADA y 01-901 en el morro, escarapela en las tomas y en las
  alas (arriba y abajo), bandera pequena y 01-901 en las derivas, VA.2-1 (inventada) en las carenas de cola; rojo y amarillo apagados y
  rotulos en gris claro FS 36375. Letreros en ingles (RESCUE, DANGER con el cheuron de la toma, DANGER FAN INTAKE, BEWARE OF BLAST),
  ventanas del DAS, cubierta dorada con su reflejo, luces de navegacion, formacion y anticolision, escape de la IPP, hollin en la cola y
  bandas de las armas (AIM-9X: amarilla y marron; GBU-12: amarilla de carga real).
Ronda 5 (fase 5, revision final): fondo de los soportes recto y paralelo al avion (antes seguia la curva del ala y las GBU-12 se metian
  8 cm en el bastidor); las GBU-12 cuelgan 3,5 cm por debajo, de sus dos orejetas. Comparado con seis fotos: se reconoce, sin piezas
  sueltas ni cruzadas a la vista. 17.462 triangulos y 34.344 vertices. Montado en tools/repaint_units.py (ES_F35B, hueso bone_BODY y
  brillo mate) y en tools/previews.py (F-35B).
Ronda 6 (tobera, a peticion): con las fotos de detras y de lado, 15 aletas angulosas que se solapan y acaban en punta, con muescas en V
  oscuras entre ellas (antes, 20 petalos claros con rendijas iguales, como una pantalla de lampara); el forro acaba en 50 dientes de 13 cm
  (antes 96 pequenos) sobre la banda oscura; aro claro en el borde de salida. 17.461 triangulos.
Ronda 7 (a peticion): escarapelas de las alas mas pequenas: 0,68 m arriba y 0,62 m abajo (antes 0,84 y 0,76).
"""
import math, random
from PIL import Image, ImageDraw, ImageFont
import shipgen as sg

M, MORRO, Z0 = 18.77, -141.0, 36.0           # unidades por metro, posicion de la punta del morro y altura
FRONT, BODY, TAIL = "bone_FRONT", "bone_BODY", "bone_TAIL"
ALA_L, ALA_R, DERIVA_L, DERIVA_R, ESTAB_L, ESTAB_R = "bone_WING_L", "bone_WING_R", "bone_WING_R03", "bone_WING_R02", "bone_WING_L01", "bone_WING_R01"
def Q(x, s, h): return (x * M, MORRO + s * M, Z0 + h * M)

def cara(S, P, kind, c, chart=None, bone=None):
    """Poligono plano en metros. c: punto interior (para orientar la cara hacia fuera)."""
    P = [Q(*p) for p in P]; L = []
    for p in P:
        if not L or math.dist(p, L[-1]) > 1e-4: L.append(p)
    if len(L) > 2 and math.dist(L[0], L[-1]) < 1e-4: L.pop()
    if len(L) < 3: return
    n = sg.cross(sg.sub(L[1], L[0]), sg.sub(L[2], L[0]))
    if sg.dot(n, n) < 1e-10: return
    S.face(L, kind, Q(*c), chart=chart); s = (sum(p[1] for p in L) / len(L) - MORRO) / M
    S.faces[-1]["bone_name"] = bone or (FRONT if s < 4.5 else BODY if s < 7.3 else TAIL)

def tubo(S, a, b, r, kind, seg=8, bone=None, r1=None, tapas=True, chart=None):
    ax = sg.norm(tuple(q - p for p, q in zip(a, b))); u = sg.norm(sg.cross(ax, (0, 0, 1) if abs(ax[2]) < .9 else (1, 0, 0))); v = sg.cross(ax, u); r1 = r if r1 is None else r1
    A, B = [[tuple(p[i] + g * (math.cos(w) * u[i] + math.sin(w) * v[i]) for i in range(3)) for w in (2 * math.pi * k / seg for k in range(seg))] for p, g in ((a, r), (b, r1))]; c = tuple((p + q) / 2 for p, q in zip(a, b))
    for k in range(seg): cara(S, [A[k], A[(k + 1) % seg], B[(k + 1) % seg], B[k]], kind, c, chart, bone)
    if tapas: r > .004 and cara(S, A, kind, c, None, bone); r1 > .004 and cara(S, B, kind, c, None, bone)

# ----------------------------------------------------------------------------- curvas
def hermite(p0, p1, m0, m1, u):
    a, b, c, d = 2 * u ** 3 - 3 * u ** 2 + 1, u ** 3 - 2 * u ** 2 + u, 3 * u ** 2 - 2 * u ** 3, u ** 3 - u ** 2
    return tuple(a * p + b * t + c * q + d * w for p, t, q, w in zip(p0, m0, p1, m1))

def suave(E, paso):
    """Intercala estaciones (s, v1, v2, ...) con Catmull-Rom: cada valor sigue una curva suave a lo largo de s."""
    out = []
    for i in range(len(E) - 1):
        p0, p1, p2, p3 = E[max(0, i - 1)], E[i], E[i + 1], E[min(len(E) - 1, i + 2)]; m = max(1, round((p2[0] - p1[0]) / paso))
        for j in range(m):
            u = j / m; v = [p1[0] + (p2[0] - p1[0]) * u]
            for q in range(1, len(p1)):
                d = p2[0] - p1[0]; t1 = (p2[q] - p0[q]) / max(1e-6, p2[0] - p0[0]) * d; t2 = (p3[q] - p1[q]) / max(1e-6, p3[0] - p1[0]) * d
                v.append(hermite((p1[q],), (p2[q],), (t1,), (t2,), u)[0])
            out.append(tuple(v))
    return out + [E[-1]]

def media(K, vivo, pasos):
    """Media seccion (x >= 0) por los puntos clave K = [(x, h), ...] de arriba (eje) a abajo (eje). vivo[i] (0 a 1) hace arista en
    el punto i; pasos[i] = tramos entre el punto i y el siguiente. En los dos extremos la curva cruza el eje en horizontal."""
    n = len(K); ext = [(-K[1][0], K[1][1])] + list(K) + [(-K[-2][0], K[-2][1])]
    def tang(i, lado):                                  # lado -1: llegando al punto i; +1: saliendo
        c = tuple((ext[i + 2][j] - ext[i][j]) / 2 for j in range(2)); w = vivo[i]
        o = tuple(K[i][j] - K[i - 1][j] for j in range(2)) if lado < 0 else tuple(K[i + 1][j] - K[i][j] for j in range(2))
        return tuple(c[j] * (1 - w) + o[j] * w for j in range(2))
    P = [K[0]]
    for i in range(n - 1):
        m0, m1 = tang(i, 1), tang(i + 1, -1)
        for k in range(1, pasos[i] + 1): P.append(hermite(K[i], K[i + 1], m0, m1, k / pasos[i]))
    return P

def piel(S, R, kind, nom, zona=None, bone=None, cerrado=True, kinds=None):
    """Piel entre anillos de puntos (x, s, h). La normal sale del orden de los puntos (anillos en el mismo sentido); zona(n, p)
    da el dibujo de textura de cada cara; kinds(i, k) cambia el tipo de cara por tramo y punto."""
    for i, (A, B) in enumerate(zip(R, R[1:])):
        N = len(A)
        for k in range(N if cerrado else N - 1):
            j = (k + 1) % N; P = [A[k], A[j], B[j], B[k]]
            m = tuple(sum(p[q] for p in P) / 4 for q in range(3))
            n = sg.cross(tuple(B[k][q] - A[k][q] + B[j][q] - A[j][q] for q in range(3)), tuple(A[j][q] - A[k][q] + B[j][q] - B[k][q] for q in range(3)))
            l = math.sqrt(sg.dot(n, n))
            if l < 1e-9: continue
            n = tuple(v / l for v in n); c = tuple(m[q] - n[q] * .05 for q in range(3))
            cara(S, P, (kinds or (lambda i, k: None))(i, k) or kind, c, zona(n, m) if zona else nom, bone)

TRAMO = 2.6                                   # largo de cada tramo de textura de lomo y panza, en metros
def zona_fus(nom):
    """Dibujo de textura segun hacia donde mira la cara: lomo y panza por tramos, cada costado entero."""
    def z(n, m):
        if n[2] > .62: return "%s_s:%d" % (nom, m[1] // TRAMO)
        if n[2] < -.62: return "%s_b:%d" % (nom, m[1] // TRAMO)
        return nom + ("_i" if n[0] > 0 else "_d")
    return z

def anillo(P, s, partes=None):
    """Anillo completo (de arriba hacia el costado derecho, abajo y el costado izquierdo) a partir de la media seccion derecha.
    Cada punto puede llevar su propia s (punto (x, h, s))."""
    D = [(-p[0], p[2] if len(p) > 2 else s, p[1]) for p in P]                       # costado derecho: x negativa
    I = [(p[0], p[2] if len(p) > 2 else s, p[1]) for p in P[::-1]][1:-1]           # costado izquierdo, de abajo arriba
    return D + I

# ----------------------------------------------------------------------------- fuselaje
# Puntos clave de la media seccion: T techo (eje), U canto del lomo, S hombro, K arista, L costado bajo, B canto de la panza, Bc panza (eje).
# Cada estacion: (s, T, Ux, Uh, Sx, Sh, Kx, Kh, Lx, Lh, Bx, Bh, Bc, vivo de S, vivo de K)
def morro(s, T, Bc, Kx, Kh):
    """Radomo y morro: arriba una ojiva redonda hasta la arista; abajo, costados que se cierran hacia una panza estrecha."""
    return (s, T, .55 * Kx, Kh + .90 * (T - Kh), .86 * Kx, Kh + .58 * (T - Kh), Kx, Kh, .84 * Kx, Kh - .52 * (Kh - Bc), .52 * Kx, Bc + .08 * (Kh - Bc), Bc, 0, 1)
def cabina2(s, T, Bc, Kx, Kh, Ux, Uh, Sx, Sh):
    """Bajo la cubierta, con el marco: U al pie del cristal (dentro), de U a S el chaflan del marco y S su canto bajo (vivo), luego el costado."""
    return (s, T, Ux, Uh, Sx, Sh, Kx, Kh, .86 * Kx, Kh - .52 * (Kh - Bc), .54 * Kx, Bc + .08 * (Kh - Bc), Bc, .8, 1)
def cabina(s, T, Bc, Kx, Kh, Sx, Sh):
    """Bajo la cabina: piso a la altura del alfeizar, costado casi vertical hasta la arista."""
    return (s, T, .45 * Sx, T, Sx, Sh, Kx, Kh, .86 * Kx, Kh - .52 * (Kh - Bc), .54 * Kx, Bc + .08 * (Kh - Bc), Bc, .6, 1)

FUSELAJE = [morro(0.0, 0, 0, 0, 0), morro(.12, .066, -.058, .064, .005), morro(.25, .122, -.112, .126, .011), morro(.5, .224, -.234, .259, .022), morro(.75, .315, -.325, .367, .034),
            morro(1.0, .396, -.396, .452, .045), morro(1.25, .457, -.44, .488, .056), morro(1.5, .508, -.47, .524, .068), morro(1.75, .575, -.50, .554, .079),
            cabina2(2.0, .62, -.53, .584, .09, .16, .625, .345, .54), cabina2(2.5, .59, -.559, .644, .11, .40, .60, .595, .49), cabina2(3.0, .58, -.579, .705, .13, .49, .58, .65, .47),
            cabina2(3.5, .60, -.61, .765, .15, .54, .68, .655, .56),
            cabina2(4.0, .76, -.63, .831, .17, .58, .80, .665, .715), cabina2(4.12, 1.0, -.637, .845, .18, .62, .85, .72, .69),
            # detras de la cabina: lomo alto; bajo el hombro, la pared interior de las tomas (dentro del conducto)
            (4.24, 1.22, 0.52, 1.1, 0.84, 0.6, 0.86, 0.19, 0.82, -0.24, 0.66, -0.585, -0.645, 0.2, 1),
            (4.75, 1.28, 0.64, 1.15, 1, 0.43, 0.99, 0.3, 0.97, -0.12, 0.93, -0.56, -0.66, 0.8, 0.4),
            (5.25, 1.25, 0.64, 1.14, 1, 0.53, 0.99, 0.4, 0.97, -0.05, 0.93, -0.625, -0.69, 0.8, 0.4),
            (6, 1.22, 0.63, 1.11, 0.97, 0.65, 0.97, 0.52, 0.95, 0, 0.92, -0.75, -0.79, 0.8, 0.4),
            # la toma se funde con el fuselaje: desde aqui la arista es la de fuera
            (6.6, 1.18, 0.62, 1.08, 0.96, 0.69, 1.75, 0.2, 1.55, -0.37, 1.31, -0.77, -0.835, 0.3, 1),
            (7, 1.148, 0.61, 1.04, 0.94, 0.71, 1.78, 0.2, 1.59, -0.37, 1.31, -0.77, -0.833, 0.3, 1),
            (8, 1.108, 0.62, 1.03, 0.93, 0.74, 1.8, 0.2, 1.59, -0.37, 1.31, -0.77, -0.83, 0.3, 1),
            (9, 1.077, 0.6, 1, 0.93, 0.75, 1.82, 0.2, 1.59, -0.37, 1.31, -0.775, -0.864, 0.3, 1),
            (10, 1.057, 0.58, 0.98, 0.92, 0.74, 1.83, 0.2, 1.59, -0.37, 1.31, -0.775, -0.854, 0.3, 1),
            (11, 1.026, 0.56, 0.95, 0.89, 0.72, 1.84, 0.2, 1.57, -0.36, 1.26, -0.78, -0.854, 0.3, 1),
            (11.8, 1.005, 0.54, 0.93, 0.86, 0.68, 1.86, 0.21, 1.53, -0.33, 1.14, -0.74, -0.815, 0.3, 1),
            # cola: el fuselaje se cierra alrededor de la tobera
            (12.4, 0.96, 0.5, 0.9, 0.8, 0.62, 1.86, 0.22, 1.3, -0.17, 0.84, -0.64, -0.725, 0.2, 0.8),
            (12.9, 0.84, 0.42, 0.8, 0.7, 0.54, 1.52, 0.2, 1.0, -0.25, 0.55, -0.56, -0.635, 0.15, 0.7),
            (13.12, 0.81, 0.39, 0.74, 0.63, 0.51, 1.15, 0.17, 0.75, -0.24, 0.42, -0.52, -0.61, 0.08, 0.35),
            (13.3, 0.78, 0.36, 0.68, 0.56, 0.48, 0.68, 0.14, 0.57, -0.25, 0.33, -0.48, -0.58, 0, 0)]
PASOS = (4, 4, 3, 3, 3, 3)                    # tramos entre puntos clave: 21 puntos por media seccion

def liso(u): u = max(0.0, min(1.0, u)); return u * u * (3 - 2 * u)
def seccion(e):
    s, T, Ux, Uh, Sx, Sh, Kx, Kh, Lx, Lh, Bx, Bh, Bc, vs, vk = e
    w = liso((s - 6.3) / .3); vl, vb = .2 + VIVO_L * w, .3 + VIVO_B * w        # bajo el ala, el costado bajo es casi plano (cantos en L y B)
    return joroba_dsi(s, media([(0, T), (Ux, Uh), (Sx, Sh), (Kx, Kh), (Lx, Lh), (Bx, Bh), (0, Bc)], (0, 0, vs, vk, vl, vb, 0), PASOS))
VIVO_L, VIVO_B = .75, .75

# Joroba DSI (toma sin desviador): la pared del fuselaje dentro de cada toma. Vista de frente de Lockheed (borde oscuro de la boca, medido a
# los dos lados): la joroba sale hasta x 1,10 entre h 0,1 y 0,25 y por abajo se mete hasta x 0,68 en h -0,43, donde empieza el suelo de la
# toma. En planta, por delante del labio, la piel se ensancha de 0,88 (s 4,25) a 0,97 (s 4,5) y 1,03 (s 4,65). Puntos 9 a 16 de la media
# seccion (entre la arista S y el canto B); la parte de arriba sigue PESO_DSI y la de abajo se mete antes (de s 3,9 a 4,4), para no tapar
# la boca de frente. Dentro de la toma vuelve a la pared normal entre s 5,6 y 5,9 (alli ya no se ve: el conducto acaba en 5,75).
DSI = [(1.07, .33), (1.10, .22), (1.105, .10), (1.075, -.02), (1.01, -.135), (.915, -.25), (.79, -.345), (.68, -.43)]
DSI_B = .66                                                                         # el canto B se mete hasta x 0,66 bajo el labio
# Peso de la parte de arriba a lo largo de s: en planta, por delante del labio, la piel no pasa de 0,98 en s 4,5 ni de 1,03 en 4,65; la
# cresta (1,10) esta en el labio (s 4,75) y dentro del conducto vuelve a la pared. Con la cresta mas atras, la boca se cerraria vista de
# frente a la izquierda desde arriba (foto del F-35A), y en la foto se ve el hueco oscuro entre la joroba y el labio.
PESO_DSI = [(4.1, 0), (4.37, .14), (4.5, .26), (4.62, .43), (4.75, .95), (5.0, .75), (5.25, .4), (5.5, .15), (5.75, 0)]
def tramo(T, s):
    if s <= T[0][0]: return T[0][1]
    for (a, u), (b, v) in zip(T, T[1:]):
        if s <= b: return u + (v - u) * (s - a) / (b - a)
    return T[-1][1]
def joroba_dsi(s, P):
    if not 3.9 < s < 5.9: return P
    wu, wl = tramo(PESO_DSI, s), liso((s - 3.9) / .5); r = 1 - liso((s - 5.6) / .3)
    P = list(P)
    for k, (x, h) in enumerate(DSI):
        ox, oh = P[9 + k]; w = wu if (k < 4 or x > ox) else wl * r              # hacia fuera, con la cresta; hacia dentro, antes
        P[9 + k] = (ox + (x - ox) * w, oh + (h - oh) * w)
    wb = wl * (1 - liso((s - 4.9) / .35)); P[17] = (P[17][0] + (DSI_B - P[17][0]) * wb, P[17][1])
    return P

def estaciones():
    """Estaciones del fuselaje: muy juntas en la punta, cada 12,5 cm de s 1,5 al labio de la toma en 4,75 (la seccion cambia mucho
    bajo el marco y en la joroba DSI) y cada 25 cm detras."""
    F = FUSELAJE; i = next(k for k, e in enumerate(F) if e[0] >= 4.24)
    j = next(k for k, e in enumerate(F) if e[0] >= 1.5); l = next(k for k, e in enumerate(F) if e[0] >= 4.75)     # l: labio de la toma (joroba DSI)
    return suave(F[:2], .06)[:-1] + suave(F[1:j + 1], .25)[:-1] + suave(F[j:i + 1], .125)[:-1] + suave(F[i:l + 1], .125)[:-1] + suave(F[l:], .25)
def fuselaje(S):
    E = estaciones()
    R = [anillo(seccion(e), e[0]) for e in E]
    n = len(R[0]); h = len(seccion(E[0]))                                          # puntos de la media seccion
    def kinds(i, k):                                                               # pared de la toma, dentro del conducto
        j = k if k < h else n - k - 1                                              # cara entre los puntos j y j+1 de la media seccion
        if not (8 <= j <= 16 and 4.74 < E[i][0] < FIN_TOMA - .01): return None
        if E[i][0] > 5.7: return "tapada"                                          # detras del fondo del conducto
        if j == 16: return None                                                    # bajo el suelo del conducto (y fuera, bajo el labio)
        return "toma_dentro" if E[i][0] < 4.9 else "pared"                         # pared de la joroba, dentro de la boca
    n0 = len(S.faces); piel(S, R, "gris", "fus", zona_fus("fus"), kinds=kinds)
    for f in S.faces[n0:]:                                                         # la pared de dentro, en su propio dibujo de textura
        if f["kind"] in ("pared", "toma_dentro"): f["chart"] = "pared_" + ("i" if f["pts"][0][0] > 0 else "d")
    S.faces[:] = [f for f in S.faces if f["kind"] != "tapada"]
    return E

# ----------------------------------------------------------------------------- tomas de aire
# Media seccion de la toma (lado izquierdo, x > 0): I1 hombro (pegado al fuselaje), Kt arista, Lt costado, Bt canto bajo e I2 panza (pegado al
# fuselaje). El primer anillo es el labio, en punta: cada punto lleva su s. En s 6,6 la toma acaba con los mismos puntos que el fuselaje.
LABIO = [(1.0, .43, 4.75), (1.47, .19, 4.24), (1.34, -.14, 4.52), (1.20, -.46, 4.80), (.68, -.43, 4.75)]       # I1 e I2: puntos 8 (S) y 16 (pie de la joroba) del fuselaje en s 4,75
VIVO_T, PASOS_T = (.5, 1, .2, .4, .6), (3, 3, 3, 2)
TOMA = [(4.9, 1.62, .20, 1.40, -.20, 1.21, -.50), (5.25, 1.68, .20, 1.46, -.26, 1.24, -.58), (5.75, 1.71, .20, 1.56, -.29, 1.28, -.66),
        (6.2, 1.745, .20, 1.60, -.35, 1.30, -.73), (6.6, 1.765, .20, 1.62, -.37, 1.31, -.77)]
FIN_TOMA = 6.6
# Garganta del conducto (s, techo por fuera, costado, suelo por fuera): borde oscuro de la boca en la vista de frente de Lockheed (techo de
# (1,09, 0,31) a (1,476, 0,13), costado por (1,38, 0); suelo en -0,43). Mas adentro el conducto (en S, hacia el motor) se estrecha; no se ve.
GARGANTA = [(5.0, 1.47, .13, 1.34, -.14, 1.21, -.43), (5.25, 1.46, .13, 1.33, -.14, 1.20, -.42), (5.5, 1.38, .11, 1.27, -.13, 1.15, -.39), (5.75, 1.27, .09, 1.18, -.12, 1.07, -.35)]

def interp(T, s):
    """Valores de una tabla de estaciones en s (lineal entre las estaciones de la curva suave)."""
    F = suave(T, .05)
    for a, b in zip(F, F[1:]):
        if a[0] <= s <= b[0]: u = (s - a[0]) / max(1e-9, b[0] - a[0]); return tuple(p + (q - p) * u for p, q in zip(a, b))
    return F[0] if s < F[0][0] else F[-1]

def labio():
    K = [(x, h) for x, h, s in LABIO]; P = media(K, VIVO_T, PASOS_T); out = []; i0 = 0
    for i, n in enumerate(PASOS_T):
        for k in range(n + (i == len(PASOS_T) - 1)): u = k / n; out.append((P[i0 + k][0], P[i0 + k][1], LABIO[i][2] + (LABIO[min(i + 1, 4)][2] - LABIO[i][2]) * u))
        i0 += n
    return out

def en_punta(P, s, D, sx):
    """Anillo con la s de cada punto clave desplazada D (interpolada entre puntos clave)."""
    out = []; i0 = 0
    for i, n in enumerate(PASOS_T):
        for k in range(n + (i == len(PASOS_T) - 1)): u = k / n; out.append((sx * P[i0 + k][0], s + D[i] + (D[min(i + 1, 4)] - D[i]) * u, P[i0 + k][1]))
        i0 += n
    return out

def tomas(S, E):
    for sx in (1, -1):
        Rg = [[(sx * x, s, h) for x, h, s in labio()]]
        for e in [e for e in E if 4.85 < e[0] <= FIN_TOMA + 1e-6]:
            s = e[0]; m = seccion(e)
            if s > FIN_TOMA - 1e-6: P = m[8:18] + [m[17], m[17]]                    # fin: los puntos del fuselaje, de S a B
            else:
                _, Kx, Kh, Lx, Lh, Bx, Bh = interp(TOMA, s); P = media([m[8], (Kx, Kh), (Lx, Lh), (Bx, Bh), m[17]], VIVO_T, PASOS_T)
            if len(Rg) == 1:                                                            # segundo anillo, en punta como el labio
                P = media([m[8], (1.66, .20), (1.42, -.20), (1.22, -.52), m[17]], VIVO_T, PASOS_T); D = (0, -.42, -.20, -.05, 0)
                Rg.append(en_punta(P, s, D, sx)); continue
            Rg.append([(sx * x, s, h) for x, h in P])
        if sx > 0: Rg = [r[::-1] for r in Rg]
        piel(S, Rg, "gris", "toma", zona_fus("fus"), cerrado=False)
        # conducto: del labio hacia dentro con la forma de la garganta; arriba y abajo se apoya en la joroba (puntos 9 y 16 del fuselaje)
        D = [[(sx * x, s, h) for x, h, s in labio()]]
        for e in [e for e in E if 4.9 < e[0] <= GARGANTA[-1][0] + 1e-6]:
            m = seccion(e); _, Cx, Ch, Ox, Oh, Fx, Fh = interp(GARGANTA, e[0])
            D.append([(sx * x, e[0], h) for x, h in media([m[9], (Cx, Ch), (Ox, Oh), (Fx, Fh), m[16]], VIVO_T, PASOS_T)])
        if sx < 0: D = [r[::-1] for r in D]
        piel(S, D, "conducto", "conducto_%d" % sx, cerrado=False, kinds=lambda i, k: ("toma_dentro", "conducto")[i] if i < 2 else "conducto_fondo")
        f = D[-1]; c = tuple(sum(p[q] for p in f) / len(f) for q in range(3))
        for a, b in zip(f, f[1:] + f[:1]): cara(S, [a, b, c], "motor", (c[0], c[1] + .5, c[2]), "fondo_%d" % sx)

# ----------------------------------------------------------------------------- cabina
# (s, semiancho en el alfeizar, techo, alfeizar)
# ----------------------------------------------------------------------------- cubierta: cristal, marco y carenado de popa
# Vistas de Lockheed y fotos del 169164 (cubierta de frente y de detras, a los dos lados). En planta el cristal es un hexagono alargado
# con punta delante (s 1,84) y detras (s 4,26); el marco lo rodea con otra V delante (s 1,72) y detras (s 4,36). De costado el borde
# bajo del cristal va de 0,64 (s 2,0) a 0,60 (s 2,5 a 3,1) y sube a 0,75 en s 3,85; el borde de popa del cristal sube inclinado hasta
# el techo en s 4,2. El marco baja por el costado hasta una linea con pico en s 3,07 (0,47). El arco de dentro (s 2,93) va pintado.
BOVEDA = [(1.84, 0, .68, .68), (1.90, .07, .70, .672), (1.95, .12, .73, .655), (2.0, .175, .76, .64), (2.1, .27, .81, .63), (2.25, .32, .89, .625),
          (2.5, .42, 1.05, .62), (2.75, .48, 1.20, .61), (3.0, .51, 1.31, .60), (3.25, .54, 1.345, .635), (3.5, .56, 1.36, .70), (3.75, .565, 1.355, .755),
          (3.85, .56, 1.35, .80), (4.0, .56, 1.34, .82), (4.12, .59, 1.32, .86), (4.24, .62, 1.31, .95), (4.40, .60, 1.30, 1.06), (4.52, .50, 1.295, 1.10),
          (4.64, .36, 1.28, 1.13)]                    # s, semiancho abajo, techo, borde bajo (planta y costado de Lockheed medidos por el color del cristal)
BOVEDA_K = 16
def boveda(e, K=BOVEDA_K, g=0.0):
    """Seccion de la cubierta: arco del borde bajo al techo; los extremos bajan un poco mas (faldon dentro del fuselaje, sin rendija)."""
    s, a, t, z = e
    P = [((a + g) * math.copysign(abs(math.cos(w)) ** .92, math.cos(w)), s, z + (t - z + g) * math.sin(w) ** .88) for w in (math.pi * k / K for k in range(K + 1))]
    return [(P[0][0], s, z - .10)] + P + [(P[-1][0], s, z - .10)]
def arco(fs, K=BOVEDA_K):
    """Anillo de la cubierta en el que cada punto k lleva su propia s = fs(w): sirve para el borde de popa del cristal y del marco."""
    out = []
    for k in range(K + 1):
        w = math.pi * k / K; s = fs(w); _, a, tt, z = interp(BOVEDA, s)
        out.append((a * math.copysign(abs(math.cos(w)) ** .92, math.cos(w)), s, z + (tt - z) * math.sin(w) ** .88))
    _, a0, _, z0 = interp(BOVEDA, fs(0)); _, a1, _, z1 = interp(BOVEDA, fs(math.pi))
    return [(out[0][0], fs(0), z0 - .10)] + out + [(out[-1][0], fs(math.pi), z1 - .10)]
def por_seno(T):
    """Curva s(w) sobre la cubierta dada por una tabla (seno de w, s)."""
    def f(w):
        v = math.sin(w)
        for (a0, s0), (a1, s1) in zip(T, T[1:]):
            if a0 <= v <= a1: return s0 + (s1 - s0) * (v - a0) / (a1 - a0)
        return T[-1][1]
    return f
POPA_VIDRIO = por_seno([(0, 3.85), (.287, 3.94), (.507, 4.0), (.69, 4.05), (.82, 4.10), (.95, 4.17), (1.0, 4.21)])    # borde de popa del cristal (costado de Lockheed)
POPA_MARCO = por_seno([(0, 3.90), (.287, 4.02), (.507, 4.09), (.69, 4.15), (.82, 4.21), (.95, 4.29), (1.0, 4.34)])     # fin del marco de popa (en planta, V con punta en s 4,34)
def cubierta(S):
    zon = lambda nom: (lambda n, m: nom + ("_s" if n[2] > .7 else "_i" if n[0] > 0 else "_d"))
    R = [boveda(e) for e in suave([e for e in BOVEDA if e[0] <= 3.85], .1) if e[0] < 3.80] + [arco(POPA_VIDRIO)]
    piel(S, R, "cristal", "cabina", zon("cabina"), cerrado=False)
    piel(S, [arco(POPA_VIDRIO), arco(POPA_MARCO)], "marco", "marco_popa", zon("marco_popa"), cerrado=False)
    capo(S, Piel(S), zon("cabina_popa"))
    marco(S)

def capo(S, P, zon, N=8):
    """Carenado de popa de la cubierta: desde el fin del marco de popa cada punto baja con una curva suave hasta la piel del lomo, sin pliegue.
    Por arriba llega hasta s 4,77 (de costado, 1,30 en s 4,5 y 1,29 en 4,62, como Lockheed); por los lados, mas corto."""
    A = arco(POPA_MARCO); K = len(A) - 3; filas = []
    for k, (x, s, h) in enumerate(A):
        w = math.pi * min(K, max(0, k - 1)) / K; L = .18 + .25 * math.sin(w) ** 1.5; fila = []
        for j in range(N + 1):
            u = j / N; sj = s + L * u; hp = P.h(x, sj); he = P.h(x, s + L)
            if not 0 < k < len(A) - 1: hj = hp - .01                                # faldon: por dentro de la piel
            elif j == N: hj = hp - .004
            else: hj = max(h + (he - h) * liso(u), hp + .002)                       # baja (o sube) con suavidad hasta la piel, nunca por debajo
            fila.append((x, sj, hj))
        filas.append(fila)
    piel(S, [[f[j] for f in filas] for j in range(N + 1)], "gris", "cabina_popa", zon, cerrado=False)

def mitad(s):
    """Media seccion de arriba del fuselaje en s (del eje a la arista), con la joroba de delante del parabrisas sumada."""
    techo(0, 0)
    for a, b in zip(_EST, _EST[1:]):
        if a[0] <= s <= b[0]: u = (s - a[0]) / (b[0] - a[0]); break
    P = [(p[0] + (q[0] - p[0]) * u, p[1] + (q[1] - p[1]) * u) for p, q in zip(seccion(a)[:12], seccion(b)[:12])]
    if JOROBA[0][0] <= s <= JOROBA[-1][0]:
        _, w, A = interp(JOROBA, s)
        P = [(x, h + (A * (1 - min(1, x / w) ** 4) - .004 * min(1, x / w) ** 4 if x < w else 0)) for x, h in P]
    return P
def sobre(P, q):
    """Punto de la polilinea P mas cercano a q: (longitud de arco, punto, normal hacia fuera)."""
    best, acc = None, 0.0
    for (x0, h0), (x1, h1) in zip(P, P[1:]):
        dx, dh = x1 - x0, h1 - h0; L = math.hypot(dx, dh)
        if L < 1e-9: continue
        u = max(0, min(1, ((q[0] - x0) * dx + (q[1] - h0) * dh) / (L * L))); pt = (x0 + dx * u, h0 + dh * u)
        d = math.dist(pt, q)
        if best is None or d < best[0]: best = (d, acc + L * u, pt, (-dh / L, dx / L))
        acc += L
    return best[1:]
def en_arco(P, l):
    """Punto y normal de la polilinea P a la longitud de arco l."""
    acc = 0.0
    for (x0, h0), (x1, h1) in zip(P, P[1:]):
        dx, dh = x1 - x0, h1 - h0; L = math.hypot(dx, dh)
        if L < 1e-9: continue
        if acc + L >= l or (x1, h1) == P[-1]: u = max(0, min(1, (l - acc) / L)); return (x0 + dx * u, h0 + dh * u), (-dh / L, dx / L)
        acc += L

# Marco de la cubierta: banda de chapa algo levantada (1,5 cm) entre el borde bajo del cristal y su borde de fuera. Delante es una V sobre
# la joroba (punta en s 1,72); por los costados baja hasta la linea con pico de las fotos; detras se une al marco de popa.
BORDE = [(1.72, 0, None), (1.78, .08, None), (1.84, .17, None), (1.90, .25, None), (1.96, .32, None), (2.02, None, .535), (2.5, None, .49),
         (3.07, None, .47), (3.5, None, .56), (3.87, None, .66), (3.90, None, .70)]       # s y, o la x sobre el lomo, o la altura en el costado
ALTO = .015
def marco(S):
    def borde(s, P):
        for (s0, x0, h0), (s1, x1, h1) in zip(BORDE, BORDE[1:]):
            if s0 <= s <= s1: break
        def nodo(sn, x, h):
            Q = mitad(sn)
            if h is None: return (x, sobre(Q, (x, 9))[1][1]) if x > 0 else (0, Q[0][1])
            for (xa, ha), (xb, hb) in zip(Q, Q[1:]):                        # en el costado, a la altura h
                if hb <= h <= ha and xb > .2: return (xa + (xb - xa) * (h - ha) / (hb - ha), h)
            return Q[-1]
        A, B = nodo(s0, x0, h0), nodo(s1, x1, h1); u = (s - s0) / (s1 - s0)
        return sobre(P, (A[0] + (B[0] - A[0]) * u, A[1] + (B[1] - A[1]) * u))
    est = [1.72, 1.75, 1.78, 1.80, 1.82, 1.84, 1.87, 1.90, 1.93, 1.96, 1.98, 2.02, 2.1, 2.2] + [2.3 + .1 * k for k in range(16)] + [3.85, 3.87, 3.90]
    filas = []
    for s in est:
        P = mitad(s); lo, po, no = borde(s, P)
        if s < 1.84:
            u1, u2 = min(1, (s - 1.72) / .08), max(0, (s - 1.80) / .04)                 # de costado: delgado hasta s 1,80, luego sube al cristal
            hc = P[0][1] + ALTO * u1 + (.68 - P[0][1] - ALTO) * u2; li = 0.0; ini = (0, hc)
        else:
            _, a, tt, z = interp(BOVEDA, s); li, _, _ = sobre(P, (a, z)); ini = (a, z)
        fila = [ini]; al = ALTO * min(1, (s - 1.72) / .06, (3.90 - s) / .05)        # en las dos puntas el marco baja a la piel
        for k in (1, 2, 3):
            (x, h), n = en_arco(P, li + (lo - li) * k / 3); fila.append((x + n[0] * al, h + n[1] * al))
        fila.append((po[0] - no[0] * .012, po[1] - no[1] * .012))                   # canto: baja hasta dentro de la piel
        filas.append((s, fila))
    for sx in (1, -1):
        for (s0, A), (s1, B) in zip(filas, filas[1:]):
            for k in range(4):
                q = [(sx * A[k][0], s0, A[k][1]), (sx * A[k + 1][0], s0, A[k + 1][1]), (sx * B[k + 1][0], s1, B[k + 1][1]), (sx * B[k][0], s1, B[k][1])]
                m = [sum(c) / 4 for c in zip(*q)]
                if k < 3: c = (m[0] * .9, m[1], m[2] - .08)                        # banda: por dentro, hacia el eje y abajo
                else:                                                               # canto: por dentro, hacia la banda (punto de mas arriba)
                    c = (sx * (A[2][0] + B[2][0]) / 2 * .97, (s0 + s1) / 2 + (.02 if s0 < 2.0 else 0), (A[2][1] + B[2][1]) / 2 - .01)
                cara(S, q, "marco" if k < 3 else "marco_canto", c, "marco%d" % sx)

# ----------------------------------------------------------------------------- morro: arista, joroba delante del parabrisas y EOTS
# Arista del morro: en todas las fotos es un canto vivo desde la punta (arriba claro, abajo en sombra). Sus puntos se guardan para
# que normales() no mezcle la luz de un lado con la del otro.
DUROS = set()
def clave(p): return tuple(round(c, 2) for c in Q(*p))
def aristas(E):
    DUROS.clear()
    for e in E:
        if not .05 < e[0] < 4.3: continue
        x, h = seccion(e)[11]                                                      # punto K de la media seccion (PASOS 4, 4, 3)
        for sx in (1, -1): DUROS.add(clave((sx * x, e[0], h)))

_EST = []
def techo(s, x):
    """Altura de la piel del fuselaje en (x, s), por la parte de arriba (entre el eje y la arista)."""
    if not _EST: _EST.extend(estaciones())
    for a, b in zip(_EST, _EST[1:]):
        if a[0] <= s <= b[0]: u = (s - a[0]) / (b[0] - a[0]); break
    P = [(p[0] + (q[0] - p[0]) * u, p[1] + (q[1] - p[1]) * u) for p, q in zip(seccion(a)[:12], seccion(b)[:12])]
    x = abs(x)
    for (x0, h0), (x1, h1) in zip(P, P[1:]):
        if x0 <= x <= x1: return h0 + (h1 - h0) * (x - x0) / max(1e-9, x1 - x0)
    return P[-1][1]

def panza(s, x):
    """Altura de la piel del fuselaje en (x, s), por la parte de abajo (entre la arista y el eje)."""
    techo(0, 0)
    for a, b in zip(_EST, _EST[1:]):
        if a[0] <= s <= b[0]: u = (s - a[0]) / (b[0] - a[0]); break
    P = [(p[0] + (q[0] - p[0]) * u, p[1] + (q[1] - p[1]) * u) for p, q in zip(seccion(a)[11:], seccion(b)[11:])][::-1]   # del eje a la arista
    x = abs(x)
    for (x0, h0), (x1, h1) in zip(P, P[1:]):
        if x0 <= x <= x1: return h0 + (h1 - h0) * (x - x0) / max(1e-9, x1 - x0)
    return P[-1][1]

def hasta_piel(p, d, dentro=.004):
    """Desde p (bajo la panza) sube por la direccion d hasta la piel de abajo del fuselaje; devuelve el punto un poco por dentro."""
    f = lambda t: p[2] + d[2] * t - panza(p[1] + d[1] * t, p[0] + d[0] * t)
    lo, hi = 0.0, 1.0
    while f(hi) < 0: hi *= 1.5
    for _ in range(40):
        m = (lo + hi) / 2; lo, hi = (m, hi) if f(m) < 0 else (lo, m)
    l = math.sqrt(sum(c * c for c in d)); t = hi + dentro / max(1e-9, l)
    return tuple(p[q] + d[q] * t for q in range(3))

# Joroba delante del parabrisas (fotos del 169164 "EO-DAS upper forward" y vistas de Lockheed): panel elevado entre el radomo y el marco
# de la cubierta. De costado sube de 0,51 en s 1,50 a 0,59 en s 1,70 y 0,62 en s 1,80; en planta es un rectangulo de esquinas
# redondas de 0,48 m de ancho entre s 1,52 y 1,76 (de frente, la joroba abarca unos 0,6 m). Sus dos ventanas (hexagono claro a la derecha, trapecio oscuro a la izquierda)
# van pintadas: estan a ras.
JOROBA = [(1.48, .16, -.006), (1.52, .23, 0), (1.555, .265, .02), (1.59, .28, .03), (1.70, .285, .032), (1.80, .285, .035), (1.86, .28, .03), (1.94, .25, -.004)]  # s, semiancho, altura sobre la piel
def joroba(S):
    R = []
    for s, w, A in suave(JOROBA, .02):
        fila = []
        for k in range(15):
            tt = math.cos(math.pi * k / 14); x = w * tt; f = 1 - abs(tt) ** 4
            fila.append((x, s, techo(s, x) + A * f - .004 * (1 - f)))
        R.append(fila)
    piel(S, R, "gris", "joroba", zona_fus("joroba"), cerrado=False)
    ult = R[-1]; s = ult[0][1]; base = [(p[0], s, techo(s, p[0]) - .01) for p in ult[::-1]]
    cara(S, ult + base, "gris", (0, s - .2, techo(s, 0) - .05))

# EOTS: caja de cristal facetada bajo la barbilla (fotos del 169164 "AN/AAQ-40 EOTS" de frente y de frente a la derecha; vistas de Lockheed).
# De costado: frente inclinado de (1,17, -0,45) a (1,33, -0,57), fondo hasta (1,80, -0,62) y popa inclinada hasta la panza en s 2,0.
# De frente: 0,40 m de ancho arriba y 0,28 abajo, con la arista del centro (los dos cristales delanteros forman una V poco marcada).
def eots(S):
    fs = lambda h: 1.17 + (-.45 - h) * (.16 / .12)                                # arista delantera del centro
    ps = lambda h: 1.80 + (h + .62) * (.17 / .06)                                 # arista de popa del centro
    ww = lambda h: .14 + (h + .61) * (.06 / .145)                                 # semiancho segun la altura (costados inclinados)
    V, ht, hp = .035, -.40, -.50                                                   # fondo de la V; arriba (dentro del fuselaje), delante y en la popa
    lerp = lambda a, b, u: tuple(p + (q - p) * u for p, q in zip(a, b))
    resta = lambda a, b: tuple(p - q for p, q in zip(a, b))
    def cristal(A, B, DA, DB, n, kind, c, chart):
        """Cristal desde el borde de abajo A-B hasta la piel del fuselaje, subiendo por DA (en A) y DB (en B), en n tiras."""
        bajo = [lerp(A, B, k / n) for k in range(n + 1)]; alto = [hasta_piel(q, lerp(DA, DB, k / n)) for k, q in enumerate(bajo)]
        for k in range(n): cara(S, [bajo[k], bajo[k + 1], alto[k + 1], alto[k]], kind, c, chart)
    for sx in (1, -1):
        FT, FB = (0, fs(ht), ht), (0, 1.33, -.57)
        ST, SB = (sx * ww(ht), fs(ht) + V, ht), (sx * ww(-.57), 1.33 + V, -.57)
        AB, AT = (sx * ww(-.62), 1.80 - V, -.62), (sx * ww(hp), ps(hp) - V, hp)
        AB0, AT0 = (0, 1.80, -.62), (0, ps(hp), hp)
        c = (0, 1.5, -.45)
        cristal(FB, SB, resta(FT, FB), resta(ST, SB), 4, "eots", c, "eots%d" % sx)               # cristal delantero
        cristal(SB, AB, resta(ST, SB), resta(AT, AB), 8, "eots", c, "eots%d" % sx)               # costado
        cristal(AB, AB0, resta(AT, AB), resta(AT0, AB0), 4, "eots", c, "eots%d" % sx)            # popa
        cara(S, [FB, SB, AB, AB0], "gris", c, "eots_fondo")


# ----------------------------------------------------------------------------- cola: carenas del estabilizador y tobera
CARENA = [(12.3, 1.10, .18, .03, .02), (12.6, 1.15, .17, .30, .16), (12.95, 1.12, .16, .42, .22), (13.3, 1.09, .15, .46, .25), (13.9, 1.12, .15, .40, .25), (14.25, 1.15, .15, .35, .25), (14.55, 1.15, .13, .25, .14), (14.8, 1.12, .15, .15, .08), (15.0, 1.10, .17, .05, .04), (15.06, 1.10, .17, .01, .01)]
def carenas(S):
    for sx in (1, -1):
        R = []
        for s, xc, hc, a, b in suave(CARENA, .15):
            R.append([(sx * (xc + a * math.copysign(abs(math.cos(w)) ** .7, math.cos(w))), s, hc + b * math.copysign(abs(math.sin(w)) ** .9, math.sin(w))) for w in (2 * math.pi * k / 16 for k in range(16))])
        if sx < 0: R = [r[::-1] for r in R]
        piel(S, R, "gris", "carena_%d" % sx, zona_fus("carena%d" % sx))
        for r, d in ((R[0], -.2), (R[-1], .2)): cara(S, r, "gris", (sx * 1.1, r[0][1] - d, .18))          # tapas

# Tobera 3BSD del F-35B en vuelo normal (fotos del 169164 de los Marines, Iwakuni 2018): unos 20 petalos facetados que se solapan, con
# una arista en medio y la punta en pico; dentro, un aro claro de segmentos y el fondo oscuro con el estabilizador de llama.
# Eje algo inclinado hacia arriba (de costado, el borde bajo sube de -0,52 a -0,25 entre s 13,3 y 13,85).
TOBERA = ((13.30, .10, .66, .63), (13.85, .25, .47))   # entrada (s, h del eje, radio del fuselaje, radio) y salida (s, h, radio)
PETALOS = 15                                                                     # aletas de fuera de la tobera (fotos de detras y de lado: unas 15)
DIENTES = 50                                                                     # dientes del borde del forro (unos 50 en las fotos)
def tobera(S):
    """Tobera del F135 (fotos de detras y de lado del F-35B 169164): el forro acaba en unos 50 dientes grandes sobre una banda oscura;
    detras, 15 aletas angulosas de chapa que se solapan como tejas, cada una con su arista en medio y acabada en una punta grande; entre
    punta y punta, una muesca en V honda y oscura. Por dentro, el aro claro del borde de salida y el fondo oscuro."""
    (s0, h0, rf, r0), (s1, h1, r1) = TOBERA; N = 24
    eje = lambda u: (s0 + (s1 - s0) * u, h0 + (h1 - h0) * u)                     # u = 0 en la entrada, 1 en la salida
    ring = lambda u, r, n=N, a0=0.0: [(r * math.cos(a0 + 2 * math.pi * k / n), eje(u)[0], eje(u)[1] + r * math.sin(a0 + 2 * math.pi * k / n)) for k in range(n)]
    rad = lambda u: r0 + (r1 - r0) * u                                            # radio de las aletas
    piel(S, [ring(-.18, r0 + .02), ring(.05, r0)], "tobera", "tobera_cuello")   # cuello, dentro del fuselaje
    # falda oscura: cierra el hueco entre el final del fuselaje (s 13,3) y la tobera, mirando hacia atras, hasta debajo de las aletas
    Rf = anillo(seccion(FUSELAJE[-1]), s0); ri = r0 - .05
    def al_aro(p, r):
        ang = math.atan2(p[2] - h0, p[0]); return (r * math.cos(ang), s0 + .005, h0 + r * math.sin(ang))
    for p, q in zip(Rf, Rf[1:] + Rf[:1]): cara(S, [p, q, al_aro(q, ri), al_aro(p, ri)], "sierra", ((p[0] + q[0]) / 2, s0 - .3, (p[2] + q[2]) / 2), "tobera_falda")
    # borde del forro en sierra: 50 dientes de chapa de 13 cm que salen del final del fuselaje hacia atras y hacia dentro; entre ellos se ve
    # la banda oscura (falda y funda), porque las aletas empiezan detras de las puntas de los dientes
    A = sorted(((math.atan2(p[2] - h0, p[0]) % (2 * math.pi), math.hypot(p[0], p[2] - h0)) for p in Rf))
    A = [(a - 2 * math.pi, d) for a, d in A[-2:]] + A + [(a + 2 * math.pi, d) for a, d in A[:2]]
    def borde(ang):
        ang %= 2 * math.pi
        for (a, d), (b, e) in zip(A, A[1:]):
            if a <= ang <= b: return d + (e - d) * (ang - a) / max(1e-9, b - a)
    P = lambda s, ang, r: (r * math.cos(ang), s, h0 + (s - s0) / (s1 - s0) * (h1 - h0) + r * math.sin(ang))
    for k in range(DIENTES):
        a0, a1, am = 2 * math.pi * k / DIENTES, 2 * math.pi * (k + 1) / DIENTES, 2 * math.pi * (k + .5) / DIENTES
        cara(S, [P(s0, a0, borde(a0) - .004), P(s0, a1, borde(a1) - .004), P(s0 + .13, am, max(r0 + .03, borde(am) - .09))], "gris", (0, s0 + .05, h0), "tobera_dientes")
    # funda oscura bajo las aletas, hasta la salida: es lo que se ve por las muescas
    piel(S, [ring(-.03, r0 - .04, 45), ring(.45, rad(.45) - .035, 45), ring(1.0, rad(1.0) - .045, 45)], "boca", "tobera_funda")
    # aletas: de u 0,20 (detras de los dientes) a u 0,66 enteras y solapadas, y de ahi a la punta en u 1,0; arista en medio
    da = 2 * math.pi / PETALOS
    for k in range(PETALOS):
        a = k * da + da / 2; g = .008 * (k % 2); w = da * .53                         # .53: se solapan un 6 % con las de al lado
        Q = lambda u, ang, r: (r * math.cos(ang), eje(u)[0], eje(u)[1] + r * math.sin(ang))
        rr = lambda u: rad(u) + g
        base = [Q(.20, a - w, rr(.20)), Q(.20, a, rr(.20) + .035), Q(.20, a + w, rr(.20))]
        hombro = [Q(.66, a - w * .97, rr(.66)), Q(.66, a, rr(.66) + .03), Q(.66, a + w * .97, rr(.66))]
        punta = Q(1.0, a, rr(1.0) + .022)
        c = (0, eje(.5)[0], eje(.5)[1])
        for q in ([base[0], base[1], hombro[1], hombro[0]], [base[1], base[2], hombro[2], hombro[1]],
                  [hombro[0], hombro[1], punta], [hombro[1], hombro[2], punta]): cara(S, q, "petalo", c, "petalo%d" % k)
        # cara de dentro de la punta (se ve por la muesca de al lado)
        for q in ([hombro[0], punta, Q(.66, a - w * .9, rr(.66) - .03)], [punta, hombro[2], Q(.66, a + w * .9, rr(.66) - .03)]):
            cara(S, q, "boca", (punta[0] * 1.6, punta[1] - .2, h1 + (punta[2] - h1) * 1.6), None)
    # por dentro: aro claro del borde de salida (de segmentos en las fotos), paredes oscuras y fondo
    piel(S, [ring(1.0, rad(1.0) - .045, PETALOS * 3), ring(1.0, r1 * .86, PETALOS * 3)], "claro", "tobera_aro")
    piel(S, [ring(1.0, r1 * .86, PETALOS * 3), ring(.25, r1 * .80, PETALOS * 3)], "boca", "tobera_dentro")
    f = ring(.25, r1 * .80, PETALOS * 3); c = (0,) + eje(.25)
    for a_, b_ in zip(f, f[1:] + f[:1]): cara(S, [a_, b_, c], "motor", (0, c[1] - .8, c[2]), "tobera_fondo")
    piel(S, [ring(.27, r1 * .55, 16), ring(.27, r1 * .47, 16)], "llama", "tobera_llama")          # estabilizador de llama, apenas visible

# Carenado de la raiz de la deriva por detras (de costado, el bulto bajo el borde de salida de la raiz en s 13,85, h 0,52).
def carenado_deriva(S, sx):
    R = []
    for s, w, ht in ((13.35, .02, .38), (13.6, .08, .48), (13.88, .09, .53), (14.05, .07, .48), (14.22, .03, .40), (14.3, .005, .37)):
        R.append([(sx * (1.40 + w * math.cos(a) * (1 - .35 * max(0.0, math.sin(a)) ** 2)), s, .30 + (ht - .30) * max(0.0, math.sin(a)) ** .8 - .02 * max(0.0, -math.sin(a))) for a in (2 * math.pi * k / 12 for k in range(12))])
    if sx < 0: R = [r[::-1] for r in R]
    piel(S, R, "gris", "carenado_der_%d" % sx, zona_fus("carder%d" % sx), bone=TAIL)
    cara(S, R[-1], "gris", (sx * 1.40, 14.2, .37), None, TAIL)

# ----------------------------------------------------------------------------- planos: ala, estabilizador y deriva
PERFIL = ((0, 0), (.015, .20), (.06, .36), (.16, .48), (.34, .50), (.56, .40), (.78, .20), (1, .012))
def plano(S, E, kind, nom, nz, bone, tapa=True, kinds=None):
    """Plano sustentador: estaciones (borde de ataque, borde de salida, grueso) en metros; nz es la direccion del grueso.
    Cara de arriba (lado 1) y de abajo (lado -1) con el perfil PERFIL, y la punta cerrada."""
    for lado in (1, -1):
        L = [[tuple(a[i] + (b[i] - a[i]) * f + lado * nz[i] * g * t for i in range(3)) for f, g in PERFIL] for a, b, t in E]
        for A, B, (a0, b0, _), (a1, b1, _) in zip(L, L[1:], E, E[1:]):
            c = tuple((a0[i] + b0[i] + a1[i] + b1[i]) / 4 for i in range(3))
            for k in range(len(PERFIL) - 1): cara(S, [A[k], A[k + 1], B[k + 1], B[k]], (kinds or {}).get(lado, kind), tuple(c[i] - lado * nz[i] for i in range(3)), "%s_%d" % (nom, lado), bone)
    for (a, b, t), q in (((E[-1]), E[-2][0]), ((E[0]), E[1][0])) if tapa else ():        # punta y raiz cerradas
        U = [tuple(a[i] + (b[i] - a[i]) * f + nz[i] * g * t for i in range(3)) for f, g in PERFIL]; D = [tuple(a[i] + (b[i] - a[i]) * f - nz[i] * g * t for i in range(3)) for f, g in PERFIL][::-1]
        cara(S, U + D, kind, (q[0], (a[1] + b[1]) / 2, q[2]), None, bone)

# Ala (medida en la planta y el frente de Lockheed): x, borde de ataque, borde de salida, altura de la cuerda y grueso.
# Borde de ataque a 33,9 grados con su empalme con la arista (s 7,0 a 7,75); borde de salida a -13,8 grados; punta de 1,57 m en x 5,335.
ALA = [(1.40, 6.95, 12.50, .20, .36), (1.55, 6.95, 12.46, .20, .36), (1.80, 7.05, 12.40, .20, .36), (1.90, 7.30, 12.38, .203, .355), (2.0, 7.52, 12.35, .206, .35), (2.18, 7.75, 12.31, .21, .34),
       (2.5, 8.06, 12.23, .215, .31), (3.0, 8.40, 12.11, .255, .25), (4.0, 9.07, 11.86, .26, .18), (5.0, 9.74, 11.61, .255, .165), (5.335, 9.96, 11.53, .24, .155)]
def ala(S, sx):
    E = [((sx * x, a, h), (sx * x, z, h), t) for x, a, z, h, t in ALA]
    plano(S, E, "ala", "ala_%d" % sx, (0, 0, 1), ALA_L if sx > 0 else ALA_R, kinds={1: "ala", -1: "ala_inf"})

# Estabilizador: la forma de Lockheed (bordes a 34 y -14,6 grados) cortada en los 6,65 m de envergadura que publica el F-35B;
# raiz dentro de su carena a h 0,195 (borde de salida de costado) y 5 grados de diedro (punta a h 0,39, medida de frente y de costado).
ESTAB = [(1.05, 12.32, 15.61, .195, .10), (1.9, 12.89, 15.39, .255, .09), (2.5, 13.31, 15.23, .30, .08), (3.325, 13.87, 15.01, .39, .055)]
def estabilizador(S, sx):
    E = [((sx * x, a, h), (sx * x, z, h), t) for x, a, z, h, t in ESTAB]
    plano(S, E, "ala", "estab_%d" % sx, (sx * -.07, 0, .998), ESTAB_L if sx > 0 else ESTAB_R, kinds={1: "ala", -1: "ala_inf"})

# Deriva: inclinada 20,7 grados hacia fuera (de frente: raiz en x 1,44 a h 0,46 y punta en x 2,25 a h 2,60); de costado, borde de ataque
# de (11,51; 0,42) a (13,42; 2,60) y de salida de (13,83; 0,52) a (14,83; 2,60). La raiz entra en el fuselaje hasta h 0,30.
CANT = math.radians(20.7)
DERIVA = [(.30, 11.40, 13.72, .11), (1.0, 12.03, 14.07, .095), (2.0, 12.90, 14.55, .07), (2.60, 13.42, 14.83, .05)]       # h, borde de ataque, de salida, grueso
def deriva(S, sx):
    x = lambda h: 1.44 + (h - .46) * math.tan(CANT)
    E = [((sx * x(h), a, h), (sx * x(h), z, h), t) for h, a, z, t in DERIVA]
    plano(S, E, "deriva", "deriva_%d" % sx, (sx * math.cos(CANT), 0, -math.sin(CANT)), DERIVA_L if sx > 0 else DERIVA_R)

# Carena del tren principal bajo la raiz del ala. De frente (Lockheed): sale de la cara de abajo del ala hasta x 2,30 (2,23 a h -0,10), su
# fondo baja en diagonal hacia el fuselaje (2,15 a h -0,15; 1,84 a -0,20; 1,74 a -0,25) y se funde con el costado bajo en x 1,67, h -0,30;
# por arriba se mete en el ala (sin rendija). Su largo no se ve en ninguna vista y es aproximado: s 8,2 a 11,8, alrededor de las patas del tren (foto del despegue).
TREN = [(8.2, .30), (8.8, 1.0), (11.0, 1.0), (11.7, .35), (11.85, .05)]
TREN_SEC = [(2.30, .25), (2.30, -.01), (2.27, -.06), (2.22, -.11), (2.14, -.155), (2.0, -.185), (1.85, -.205), (1.74, -.25), (1.67, -.30),
            (1.55, -.34), (1.46, -.20), (1.46, .25)]                                       # de la cara de abajo del ala, por fuera y por el fondo, hasta dentro
TREN_C = (1.55, .15)                                                         # hacia donde se encoge en los extremos (dentro del fuselaje)
def carena_tren(S, sx):
    R = []
    for s, k in suave(TREN, .3):
        k = min(k, 1.0)                                                          # sin pasarse (la curva suave se sale un 13 %)
        R.append([(sx * (TREN_C[0] + (x - TREN_C[0]) * k), s, TREN_C[1] + (h - TREN_C[1]) * k) for x, h in TREN_SEC])
    if sx > 0: R = [r[::-1] for r in R]
    piel(S, R, "gris", "tren_%d" % sx, zona_fus("tren%d" % sx), bone=TAIL)
    for r, d in ((R[0], -.2), (R[-1], .2)): cara(S, r, "gris", (sx * 1.75, r[0][1] - d, -.05), None, TAIL)

# Antena bajo la panza (foto de costado en vuelo del primer F-35B de la Marina Militare): bulto de unos 0,33 m de largo y 7 cm de alto que
# asoma bajo la panza en s 10,0 a 10,3, con el fondo plano y los extremos en cuna. La foto es de costado: su posicion de lado a lado no se ve
# y se pone en el eje (aproximado), con 12 cm de ancho (aproximado).
ANTENA = [(9.98, 0.0), (10.06, 1.0), (10.24, 1.0), (10.32, 0.0)]                   # s y altura relativa
def antena_panza(S):
    w, alto = .06, .07; R = []
    for s, k in suave(ANTENA, .03):
        k = max(0.0, min(1.0, k)); fila = []
        for j in range(9):
            u = -1 + 2 * j / 8; x = w * u; f = (1 - abs(u) ** 3)
            fila.append((x, s, panza(s, x) - alto * k * f + .004 * (1 - f)))
        R.append(fila)
    piel(S, R, "gris", "antena_panza", zona_fus("antena"), cerrado=False, bone=TAIL)

# ----------------------------------------------------------------------------- lomo: carenados y tomas sobre la piel
class Piel:
    """Altura de la piel ya construida (fuselaje y tomas, dibujos "fus...") en (x, s): rayo vertical desde arriba contra sus caras."""
    def __init__(self, S):
        self.T = {}
        for f in S.faces:
            if not (f.get("chart") or "").startswith("fus"): continue
            P = [(p[0] / M, (p[1] - MORRO) / M, (p[2] - Z0) / M) for p in f["pts"]]
            for i in range(1, len(P) - 1):
                tri = (P[0], P[i], P[i + 1]); lo, hi = min(q[1] for q in tri), max(q[1] for q in tri)
                for b in range(int(lo // .25), int(hi // .25) + 1): self.T.setdefault(b, []).append(tri)
    def h(self, x, s):
        best = None
        for a, b, c in self.T.get(int(s // .25), []):
            d = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
            if abs(d) < 1e-12: continue
            l0 = ((b[1] - c[1]) * (x - c[0]) + (c[0] - b[0]) * (s - c[1])) / d; l1 = ((c[1] - a[1]) * (x - c[0]) + (a[0] - c[0]) * (s - c[1])) / d
            if min(l0, l1, 1 - l0 - l1) < -1e-6: continue
            z = l0 * a[2] + l1 * b[2] + (1 - l0 - l1) * c[2]
            if best is None or z > best: best = z
        return best
    def p(self, x, s, dz=0.0): return (x, s, self.h(x, s) + dz)

def rejilla(S, P, ss, xs, alto, kind, nom, kinds=None):
    """Bulto sobre la piel en una rejilla (s, x): altura alto(s, x) sobre la piel; donde es 0 baja 4 mm por dentro (sin rendijas)."""
    G = [[P.p(x, s, alto(s, x) if alto(s, x) > 1e-4 else -.004) for x in xs] for s in ss]
    for i in range(len(ss) - 1):
        for j in range(len(xs) - 1):
            q = [G[i][j], G[i][j + 1], G[i + 1][j + 1], G[i + 1][j]]; m = [sum(c) / 4 for c in zip(*q)]
            k = (kinds or (lambda s, x: None))(m[1], m[0]) or kind
            for tri in ([q[0], q[1], q[2]], [q[0], q[2], q[3]]): cara(S, tri, k, (m[0], m[1], m[2] - .3), nom)

# Carenado del DAS de popa (fotos del 169164 "EO-DAS upper aft" y del USS Wasp desde arriba; vistas de Lockheed): joroba de 4,5 cm entre
# s 5,97 y 6,45 (de costado, la cima a 1,24-1,245 entre s 6,05 y 6,30), 0,30 m de ancho; en su cara de popa, la ventana del sensor (8 cm
# de ancho en planta, s 6,33 a 6,42). Delante de la ventana, una piramide pequena con una boca oscura hacia atras (solo en las fotos,
# las vistas de Lockheed no la dibujan: 18 cm de base y 5 cm sobre la joroba, medida con la ventana).
def das_popa(S, P):
    W, A = .15, .045
    perfil = lambda s: liso((s - 5.97) / .10) * (1 - liso((s - 6.30) / .15))
    alto = lambda s, x: A * perfil(s) * max(0.0, 1 - abs(x / W) ** 4)
    ss = [5.97, 6.0, 6.03, 6.07, 6.12, 6.18, 6.24, 6.30, 6.33, 6.375, 6.42, 6.45]
    xs = [-.15, -.12, -.08, -.05, -.025, 0, .025, .05, .08, .12, .15]
    rejilla(S, P, ss, xs, alto, "gris", "das_popa", lambda s, x: "das" if 6.33 < s < 6.42 and abs(x) < .05 else None)
    cima = lambda x, s: P.h(x, s) + alto(s, x)
    F = [(x, 6.10, cima(x, 6.10) - .003) for x in (.09, -.09)]; T = [(x, 6.29, cima(x, 6.29) - .003) for x in (.08, -.08)]
    V = (0, 6.28, cima(0, 6.28) + .05); c = (0, 6.2, cima(0, 6.2) - .02)
    cara(S, [F[0], F[1], V], "gris", c, "das_popa"); cara(S, [F[1], T[1], V], "gris", c, "das_popa"); cara(S, [T[0], F[0], V], "gris", c, "das_popa")
    m = [sum(q) / 3 for q in zip(T[0], T[1], V)]; I = [tuple(m[k] + (q[k] - m[k]) * .8 for k in range(3)) for q in (T[0], T[1], V)]
    for a, b, ia, ib in ((T[0], T[1], I[0], I[1]), (T[1], V, I[1], I[2]), (V, T[0], I[2], I[0])): cara(S, [a, b, ib, ia], "gris", c, "das_popa")
    cara(S, I, "boca", c, "das_popa")                                              # boca oscura, de cara a popa

# Toma pequena sobre el hombro derecho de la toma de aire (vista en planta de Lockheed: paralelogramo de s 5,40 a 5,76; fotos de frente
# a la derecha y desde arriba: chapa levantada por su borde de delante, sesgado, con la boca oscura hacia delante). Altura aproximada, 6 cm.
def toma_hombro(S, P):
    A, B, C, D = (-1.61, 5.40), (-1.57, 5.66), (-1.45, 5.76), (-1.33, 5.70)    # A-D: borde de delante, levantado; B-C: bisagra
    a, b, c, d = P.p(*A, -.005), P.p(*B, -.004), P.p(*C, -.004), P.p(*D, -.005)
    a2, d2 = P.p(*A, .06), P.p(*D, .06); m = (-1.49, 5.62, P.h(-1.49, 5.62) - .1)
    cara(S, [a2, b, c], "gris", m, "toma_hombro"); cara(S, [a2, c, d2], "gris", m, "toma_hombro")
    cara(S, [a, d, d2, a2], "boca", m, "toma_hombro"); cara(S, [a, a2, b], "boca", m, "toma_hombro"); cara(S, [d, c, d2], "boca", m, "toma_hombro")

# Carenados de los hombros, a los dos lados (vistas de Lockheed): de s 8,62 a 10,5, entre x 1,08 y 1,27; delante, un frente sesgado (por
# fuera empieza en s 8,62 y por dentro en 8,73) e inclinado; arriba casi plano, a 0,70 (s 8,67), 0,755 (s 9,2) y 0,66 (s 10,0), y se
# funde con la piel hacia s 10,5 (en planta las sombras de sus costados se apagan hacia s 9,75).
TECHO_CARENA = [(8.67, .705), (8.8, .725), (9.0, .745), (9.2, .755), (9.4, .745), (9.6, .72), (9.8, .69), (10.0, .66), (10.2, .63), (10.5, .60)]
def carenas_hombro(S, P):
    for sx in (1, -1):
        X = [1.08, 1.11, 1.20, 1.27]
        def anillo_c(s, frente=False, base=False):
            f = 0.0 if s < 9.7 else min(1.0, (s - 9.7) / .8)                       # se ensancha y se funde
            xs = [1.08 - .06 * f, 1.11 - .02 * f, 1.20 + .02 * f, 1.27 + .07 * f]
            out = []
            for k, x in enumerate(xs):
                sk = s + (frente and (1.27 - X[k]) / .19 * .11 or 0)               # frente sesgado en planta
                hs = P.h(sx * x, sk)
                if base or k in (0, 3): h = hs - .004
                else: h = max(hs + .004, interp(TECHO_CARENA, sk)[1] * (1 - f) + (hs + .004) * f)
                out.append((sx * x, sk, h))
            return out
        R = [anillo_c(8.62, True, True), anillo_c(8.67, True)] + [anillo_c(s) for s in (8.8, 9.0, 9.2, 9.4, 9.6, 9.7, 9.8, 10.0, 10.2, 10.35, 10.5)]
        if sx > 0: R = [r[::-1] for r in R]                                      # anillos de arriba hacia fuera, como el fuselaje
        piel(S, R, "gris", "carena_hombro%d" % sx, cerrado=False)

# Respiradero sobre el hombro izquierdo (vista en planta de Lockheed): bulto suave de s 11,35 a 12,3 entre x 0,78 y 1,22 con una rejilla
# hexagonal encima (s 11,82 a 12,15; va pintada). Su altura no se ve en ninguna vista: 2,5 cm, aproximada.
def respiradero(S, P):
    alto = lambda s, x: .025 * liso((s - 11.35) / .3) * (1 - liso((s - 12.05) / .25)) * max(0.0, 1 - abs((x - 1.0) / .22) ** 4)
    ss = [11.35, 11.45, 11.55, 11.65, 11.8, 11.95, 12.05, 12.15, 12.25, 12.3]; xs = [.78, .84, .9, .96, 1.0, 1.04, 1.1, 1.16, 1.22]
    rejilla(S, P, ss, xs, alto, "gris", "respiradero")

def lomo(S):
    P = Piel(S); das_popa(S, P); toma_hombro(S, P); carenas_hombro(S, P); respiradero(S, P)

# ----------------------------------------------------------------------------- armas bajo las alas
# Configuracion elegida: bodegas cerradas (a ras: solo pintura) y, bajo cada ala, un AIM-9X en el soporte de fuera y dos GBU-12 en los
# del medio y de dentro (la carga externa documentada del F-35: dos AIM-9X y cuatro GBU-12). Posicion y forma de los soportes: foto del
# F-35B con los seis soportes y la gondola (Lockheed, vista desde abajo) y primer plano de un AIM-9X en su soporte de fuera.
# Datos publicados: AIM-9X 3,02 m de largo, 0,127 de diametro, aletas de cola de 0,447 y delanteras de 0,353 de envergadura;
# GBU-12 3,27 m de largo, cuerpo de 0,273 de diametro y alas de cola plegadas en 0,457 (18 pulgadas).
def ala_bajo(x, s):
    """Altura de la cara de abajo del ala en (x, s)."""
    x = abs(x)
    for r0, r1 in zip(ALA, ALA[1:]):
        if r0[0] <= x <= r1[0]: u = (x - r0[0]) / (r1[0] - r0[0]); break
    else: r0 = r1 = ALA[-1]; u = 0
    a, z, h, th = [p + (q - p) * u for p, q in zip(r0[1:], r1[1:])]
    f = max(0.0, min(1.0, (s - a) / (z - a)))
    for (f0, g0), (f1, g1) in zip(PERFIL, PERFIL[1:]):
        if f0 <= f <= f1: g = g0 + (g1 - g0) * (f - f0) / (f1 - f0); break
    return h - g * th
def borde_ataque(x):
    x = abs(x)
    for r0, r1 in zip(ALA, ALA[1:]):
        if r0[0] <= x <= r1[0]: return r0[1] + (r1[1] - r0[1]) * (x - r0[0]) / (r1[0] - r0[0])
    return ALA[-1][1]

def revolucion(S, c0, ex, ey, ez, perfil, kind, nom, bone, n=12, bandas=()):
    """Cuerpo de revolucion: perfil [(distancia desde la punta, radio)] a lo largo de ex desde c0; ey y ez cierran la base.
    bandas: [(desde, hasta, tipo)] tramos pintados de otro color (bandas de identificacion)."""
    for d0, d1, _ in bandas:                                                       # anillos justo en los bordes de cada banda
        for dd in (d0, d1):
            if all(abs(dd - d) > 1e-6 for d, _ in perfil):
                k = next(j for j in range(len(perfil) - 1) if perfil[j][0] < dd < perfil[j + 1][0]); (a0, r0), (a1, r1) = perfil[k], perfil[k + 1]
                perfil = perfil[:k + 1] + [(dd, r0 + (r1 - r0) * (dd - a0) / (a1 - a0))] + perfil[k + 1:]
    R = []
    for d, r in perfil:
        c = [c0[i] + ex[i] * d for i in range(3)]
        R.append([tuple(c[i] + r * (math.cos(w) * ey[i] + math.sin(w) * ez[i]) for i in range(3)) for w in (2 * math.pi * k / n for k in range(n))])
    for (da, _), (db, _), A, B in zip(perfil, perfil[1:], R, R[1:]):
        kd = next((kb for d0, d1, kb in bandas if d0 - 1e-6 <= (da + db) / 2 <= d1 + 1e-6), kind)
        for k in range(n):
            j = (k + 1) % n; q = [A[k], A[j], B[j], B[k]]
            if math.dist(q[0], q[1]) + math.dist(q[2], q[3]) < 1e-6: continue
            m = [sum(v[i] for v in q) / 4 for i in range(3)]; d = sum((m[i] - c0[i]) * ex[i] for i in range(3))
            cara(S, q, kd, tuple(c0[i] + ex[i] * d for i in range(3)), nom if kd == kind else "%s_%s" % (nom, kd), bone)   # cada banda en su dibujo (si no, el cuerpo la tapa)
    if perfil[-1][1] > .003:                                                       # base cerrada
        d = perfil[-1][0]; c = tuple(c0[i] + ex[i] * d for i in range(3)); cara(S, R[-1][::-1], kind, tuple(c[i] - ex[i] * .1 for i in range(3)), nom, bone)

def aletas(S, c0, ex, ey, ez, d0, d1, r0, r1, barrido, kind, nom, bone, ang=(45, 135, 225, 315), grueso=.008):
    """Cuatro aletas planas: raiz de d0 a d1 en el radio r0, punta en el radio r1 con el borde de ataque retrasado 'barrido'."""
    for a in ang:
        w = math.radians(a); dv = [math.cos(w) * ey[i] + math.sin(w) * ez[i] for i in range(3)]; nz = sg.cross(tuple(ex), tuple(dv))
        P = lambda d, r: tuple(c0[i] + ex[i] * d + dv[i] * r for i in range(3))
        E = [(P(d0, r0), P(d1, r0), grueso), (P(d0 + barrido, r1), P(d1, r1), grueso * .6)]
        plano(S, E, kind, nom, nz, bone)

GBU12 = [(0, 0), (.025, .055), (.06, .075), (.12, .085), (.42, .085), (.47, .105), (.80, .105), (.86, .125), (1.05, .1365), (2.55, .1365),
         (2.85, .112), (2.95, .098), (3.27, .098)]                                    # distancia desde la punta, radio
AIM9X = [(0, 0), (.02, .038), (.05, .055), (.09, .0635), (3.02, .0635)]

# Soportes, medidos en la foto de Lockheed del F-35B con los seis soportes (vista desde detras, abajo y a la izquierda; encaje con la punta
# del morro, la tobera y la punta del ala, 5 px de error): el de dentro en x 2,79, el del medio en 3,99 y el de fuera en 4,84. Los de
# dentro y del medio sobresalen por delante del borde de ataque (abajo, 0,55 m) y su bastidor llega a 2,85 m detras de el; 0,56 de hondo.
# El de fuera es mas corto (0,9 m de apoyo, 1,45 abajo); el lanzador sobresale por delante y la punta del AIM-9X queda 1,1 m por delante
# del borde de ataque (foto). Va inclinado hacia fuera (10 grados,
# aproximado). La profundidad sale de encajar la foto en la que se ven a la vez de lado y de abajo; es aproximada (unos 5 cm).
SOPORTES = [(2.79, "dentro"), (3.99, "medio"), (4.84, "fuera")]
CARGA = True                                                                        # False: solo soportes (para comparar con la foto)
def soporte(S, sx, x, tipo):
    bone = ALA_L if sx > 0 else ALA_R; nom = "soporte_%d" % sx; le = borde_ataque(x)
    if tipo == "fuera":
        cant = math.radians(10); top0, top1, prof, bot0, bot1, W = le + .02, le + .85, .44, le - .35, le + 1.10, .085
    else:
        cant = 0.0; top0, top1, prof, bot0, bot1, W = le + .10, le + 2.55, .56, le - .55, le + 2.85, .10
    ez = (sx * math.sin(cant), 0, -math.cos(cant)); ey = (sx * math.cos(cant), 0, math.sin(cant))      # abajo (inclinado) y hacia fuera
    H0 = ala_bajo(x, min(max((bot0 + bot1) / 2, le), le + 3)) + .03              # referencia: la cara de abajo del ala a mitad del soporte
    def P(s, d, w):
        # la raiz (d <= 0, dentro del ala) sigue la forma del ala; lo de abajo es recto y paralelo al avion, como en los soportes reales
        h0 = ala_bajo(x, min(max(s, le), le + 3)) + .03 if d <= 0 else H0; return (sx * x + ez[0] * d + ey[0] * w, s, h0 + ez[2] * d + ey[2] * w)
    def anillo_s(d, s0, s1, w, c=.14):                                             # seccion horizontal: lados rectos y puntas en cuna
        return [P(s0, d, 0), P(s0 + c, d, w), P(s1 - c, d, w), P(s1, d, 0), P(s1 - c, d, -w), P(s0 + c, d, -w)]
    gira = (lambda R: [r[::-1] for r in R]) if sx < 0 else (lambda R: R)          # que las normales miren hacia fuera en los dos lados
    R = gira([anillo_s(-.05, top0, top1, W), anillo_s(prof - .06, bot0 + .04, bot1 - .02, W), anillo_s(prof, bot0 + .08, bot1 - .06, W * .8)])
    piel(S, R, "soporte", nom, bone=bone)
    b = R[-1]; cara(S, b, "rack" if tipo != "fuera" else "soporte", P((bot0 + bot1) / 2, prof - .3, 0), nom, bone)
    if tipo == "fuera":
        # Lanzador LAU-151 con su adaptador: una caja oscura casi tan larga como el misil (del buscador a las aletas de cola), un poco mas
        # ancha que la pala, con la punta delantera en cuna. 13 cm de hondo (en el primer plano, 0,9 veces el diametro del misil).
        n0 = le - 1.09; r0, r1 = n0 + .12, n0 + 2.62; ex = (0, 1, 0)
        caja = gira([anillo_s(prof - .01, r0, r1, .075, .10), anillo_s(prof + .10, r0 + .03, r1 - .01, .075, .10), anillo_s(prof + .13, r0 + .10, r1 - .04, .055, .10)])
        piel(S, caja, "rail", nom, bone=bone)
        cara(S, caja[-1], "rail", P((r0 + r1) / 2, prof - .3, 0), nom, bone); cara(S, caja[0], "rail", P((r0 + r1) / 2, prof + .4, 0), nom, bone)
        c0 = P(n0, prof + .13 + .0635 - .004, 0)                              # colgado de los ganchos del rail, sin rendija
        if not CARGA: return
        revolucion(S, c0, ex, ey, ez, AIM9X, "misil", "aim9x_%d" % sx, bone, 10, bandas=((1.30, 1.37, "banda_amarilla"), (1.68, 1.74, "banda_marron")))   # cabeza de guerra y motor
        aletas(S, c0, ex, ey, ez, .40, .72, .0635, .176, .26, "misil", "aim9x_%d" % sx, bone)
        aletas(S, c0, ex, ey, ez, 2.68, 3.00, .0635, .2235, .14, "misil", "aim9x_%d" % sx, bone)
        revolucion(S, c0, ex, ey, ez, [(0, 0), (.015, .03), (.045, .046), (.05, .0)], "cupula", "aim9x_%d" % sx, bone, 10)   # cupula del buscador
    else:                                                                          # GBU-12 colgada del bastidor (orejetas a 14 pulgadas)
        mid = (bot0 + bot1) / 2; c0 = P(mid - 1.55, prof + .035 + .1365, 0)         # 3,5 cm bajo el bastidor (los canards no lo tocan), colgada de las orejetas
        for o in (-.178, .178): tubo(S, P(mid + o, prof - .01, 0), P(mid + o, prof + .045, 0), .018, "rack", 6, bone)         # orejetas
        if not CARGA: return
        revolucion(S, c0, (0, 1, 0), ey, ez, GBU12, "bomba", "gbu12_%d" % sx, bone, 12, bandas=((1.12, 1.20, "banda_amarilla"),))   # carga real
        revolucion(S, c0, (0, 1, 0), ey, ez, [(0, 0), (.012, .04), (.025, .06), (.03, 0)], "cupula", "gbu12_%d" % sx, bone, 10)  # ventana del buscador
        aletas(S, c0, (0, 1, 0), ey, ez, .47, .74, .105, .24, .16, "bomba", "gbu12_%d" % sx, bone)                         # canards
        aletas(S, c0, (0, 1, 0), ey, ez, 2.80, 3.25, .098, .2285, .30, "bomba", "gbu12_%d" % sx, bone)                     # alas de cola plegadas

def armas(S):
    for sx in (1, -1):
        for x, tipo in SOPORTES: soporte(S, sx, x, tipo)

def build():
    S = sg.Ship()
    E = fuselaje(S); aristas(E); tomas(S, E); lomo(S); cubierta(S); joroba(S); eots(S); carenas(S); tobera(S)
    for sx in (1, -1): ala(S, sx); estabilizador(S, sx); deriva(S, sx); carena_tren(S, sx); carenado_deriva(S, sx)
    antena_panza(S)
    armas(S)
    return S

def normales(verts, corte=.72):
    """Luz suave: en cada punto se promedian las normales de las caras vecinas que forman poco angulo; los cantos quedan vivos.
    En la arista del morro (DUROS) solo se juntan las de caras casi paralelas, para que el canto se vea."""
    G = {}
    for v in verts: G.setdefault(tuple(round(c, 2) for c in v["pos"]), []).append(v)
    for key, g in G.items():
        N = list({tuple(round(c, 4) for c in v["normal"]) for v in g}); cc = .97 if key in DUROS else corte
        for v in g: n = v["normal"]; v["_n"] = sg.norm(tuple(map(sum, zip(*[m for m in N if sg.dot(m, n) > cc])))) if len(N) > 1 else n
    for v in verts: v["normal"] = v.pop("_n")

# ----------------------------------------------------------------------------- pintura (fase 4)
# F-35B de la Armada, hipotetico (Espana no tiene F-35): gris FS 36170 de todos los F-35; marcas al estilo de los Harrier de la
# 9a Escuadrilla (ARMADA y el numeral en el morro, escarapela en las tomas y en las alas, bandera pequena en las derivas), con la
# escarapela y la bandera en rojo y amarillo apagados y los rotulos en gris claro FS 36375 en vez de blanco (como los F-35 daneses).
# Numeral 01-901 y matricula VA.2-1 inventados (VA.2 no existe). Letreros en ingles, como en el avion real.
# Juntas de paneles: las de las vistas de costado y planta de Lockheed, pasadas a la piel con un rayo en la direccion de cada vista;
# las de la panza (sin vista de Lockheed) son aproximadas, de las fotos.
FS36170 = (108, 107, 106)                 # gris Have Glass (FS 36170, #6D6C6B)
FS36375 = (176, 180, 181)                 # gris claro de rotulos
ROJO, AMARILLO = (150, 56, 52), (196, 160, 74)
JUNTA = 1.13                              # las juntas (cinta del revestimiento), un 13 % mas claras, como en las fotos
G1 = FS36170
COLOURS = {"gris": G1, "ala": G1, "ala_inf": (110, 109, 108), "deriva": G1, "pared": (46, 48, 51), "conducto": (40, 42, 44), "motor": (24, 25, 26),
           "cristal": (118, 104, 74), "tobera": (96, 92, 88), "boca": (40, 38, 37), "petalo": (172, 170, 165), "claro": (204, 200, 190), "llama": (46, 44, 43),
           "sierra": (36, 36, 37), "eots": (70, 78, 92), "marco": (92, 96, 97), "marco_canto": (70, 72, 75), "das": (40, 44, 58), "toma_dentro": (96, 100, 101),
           "conducto_fondo": (30, 31, 33), "soporte": (128, 132, 133), "rack": (82, 85, 87), "rail": (60, 62, 64), "misil": (196, 198, 196),
           "bomba": (104, 110, 88), "cupula": (40, 60, 75), "banda_amarilla": (206, 170, 48), "banda_marron": (122, 84, 52)}
COLOURS.update({k + "_top": v for k, v in list(COLOURS.items())})
PLAIN, GRIME = set(COLOURS), 0.3

JUNTAS_COSTADO = [
    [(13.77, 2.59), (14.42, 2.59)], [(14.44, 2.59), (14.83, 2.59), (14.84, 2.56)], [(14.43, 2.58), (13.38, 0.51)],
    [(5.97, 1.14), (5.86, 1.09), (5.79, 0.98), (5.75, 0.96)], [(6.69, 1.13), (6.79, 1.07)], [(7.98, 1.04), (7.89, 0.98)],
    [(5.49, 1), (5.09, 1), (4.8, 0.92), (4.53, 0.92), (4.39, 0.96)], [(5.51, 0.99), (5.61, 0.99)], [(5.63, 0.98), (5.73, 0.98)],
    [(9.82, 0.86), (9.72, 0.77), (9.8, 0.68)], [(10.08, 0.85), (10.17, 0.75), (10.17, 0.73), (10.1, 0.66)], [(1.92, 0.52), (2.32, 0.5)],
    [(3.31, 0.52), (3.09, 0.47), (2.95, 0.47)], [(2.35, 0.49), (2.58, 0.49)], [(2.63, 0.48), (2.91, 0.48)],
    [(2.66, 0.36), (2.64, 0.34), (2.66, 0.33), (2.67, 0.35)], [(4.3, 0.2), (4.26, 0.17), (4.26, 0.15), (4.32, 0.08)],
    [(3.23, 0.09), (3.36, 0.21), (3.54, 0.23), (3.73, 0), (3.73, -0.03), (3.63, -0.14), (3.75, -0.29), (3.75, -0.33), (3.62, -0.45), (3.55, -0.48)],
    [(0.2, 0.07), (0.04, -0.01)], [(5.12, 0.02), (4.78, 0.02), (4.78, -0.01)], [(5.14, 0.02), (5.59, 0.01), (5.58, -0.01), (5.29, -0.01)],
    [(9.63, 0), (9.66, -0.05), (9.71, -0.07)], [(10.31, 0), (10.28, -0.11), (10.23, -0.14), (10.2, -0.13)],
    [(11.59, 0), (11.64, -0.07), (11.72, -0.07)],
    [(7.43, -0.03), (6.49, -0.04), (6.39, -0.13), (6.4, -0.19), (6.54, -0.42), (6.71, -0.42), (6.77, -0.38), (7.17, -0.37)],
    [(8.84, -0.03), (8.94, -0.04), (9.01, -0.09)], [(0.08, -0.04), (0.24, -0.11)], [(7.82, -0.06), (7.92, -0.14), (7.96, -0.22)],
    [(9.39, -0.1), (9.32, -0.12)], [(11.39, -0.11), (11.32, -0.13)], [(11.47, -0.11), (11.53, -0.11), (11.6, -0.16), (11.59, -0.19), (11.54, -0.21)],
    [(5.62, -0.12), (5.49, -0.25), (5.49, -0.28), (5.58, -0.44), (5.78, -0.45)],
    [(5.68, -0.13), (5.95, -0.13), (5.98, -0.16), (6.1, -0.41), (6.05, -0.45), (5.87, -0.46)], [(9.04, -0.16), (9.19, -0.22)],
    [(10.29, -0.16), (10.4, -0.17)], [(10.38, -0.22), (10.35, -0.22), (10.34, -0.24), (10.39, -0.29)],
    [(7.97, -0.23), (8, -0.26), (8.05, -0.39), (8.11, -0.4)], [(9.21, -0.23), (9.3, -0.32), (9.32, -0.37)], [(4.98, -0.24), (4.79, -0.25)],
    [(7.96, -0.24), (7.83, -0.38), (7.63, -0.39), (7.57, -0.36)], [(3.23, -0.3), (3.34, -0.44), (3.53, -0.47)], [(10.34, -0.34), (10.26, -0.36)],
    [(7.23, -0.36), (7.52, -0.36)], [(9.44, -0.37), (9.59, -0.37)], [(9.27, -0.38), (9.14, -0.39)], [(9.33, -0.38), (9.4, -0.38)],
    [(2.28, -0.4), (2.11, -0.37), (2.07, -0.41), (1.97, -0.46)], [(8.98, -0.4), (9.12, -0.4)], [(8.13, -0.41), (8.21, -0.41)],
    [(8.8, -0.41), (8.95, -0.41)], [(9.83, -0.41), (9.89, -0.42), (9.83, -0.5)], [(8.23, -0.42), (8.41, -0.43)], [(8.47, -0.42), (8.75, -0.42)],
    [(9.57, -0.42), (9.79, -0.42)], [(2.41, -0.43), (2.54, -0.45)], [(9.53, -0.43), (9.03, -0.45)],
    [(4.53, -0.44), (4.48, -0.46), (4.39, -0.54), (4.46, -0.63)], [(4.56, -0.45), (4.68, -0.46)], [(8.88, -0.46), (9, -0.46)],
    [(11.8, -0.46), (11.73, -0.47)], [(8.71, -0.47), (8.85, -0.47)], [(2.69, -0.48), (2.77, -0.49)], [(8.5, -0.48), (8.67, -0.48)],
    [(8.46, -0.49), (8.14, -0.5)], [(9.83, -0.5), (10.11, -0.5), (10.2, -0.6), (10.28, -0.63)], [(7.89, -0.51), (8.09, -0.51)],
    [(8.13, -0.51), (8.22, -0.6), (8.21, -0.62)], [(11.72, -0.51), (11.69, -0.54), (11.75, -0.63)], [(7.64, -0.52), (7.85, -0.52)],
    [(7.4, -0.53), (7.6, -0.53)], [(7.35, -0.54), (7.12, -0.55)], [(11.26, -0.54), (11.2, -0.54), (11.14, -0.57)], [(7.1, -0.55), (6.73, -0.56)],
    [(7.11, -0.56), (7.02, -0.64), (7.1, -0.71), (7.18, -0.72)], [(6.46, -0.57), (6.68, -0.57)],
    [(1.94, -0.58), (1.89, -0.58), (1.87, -0.56), (1.75, -0.61), (1.7, -0.61)], [(6.27, -0.58), (6.42, -0.58)], [(2.93, -0.59), (3.03, -0.59)],
    [(6.22, -0.6), (6.36, -0.74)], [(11.02, -0.6), (10.94, -0.62)], [(8.19, -0.63), (8.12, -0.66)], [(10.31, -0.69), (10.24, -0.71)],
    [(11.68, -0.7), (11.73, -0.72), (11.75, -0.75), (11.79, -0.75)], [(10.19, -0.73), (10.12, -0.77)], [(6.36, -0.75), (6.29, -0.78)],
    [(6.22, -0.8), (6.08, -0.81)], [(11.72, -0.8), (11.79, -0.8)], [(10.1, -0.83), (10.17, -0.83)], [(10.82, -0.83), (10.89, -0.84)],
    [(9.72, -0.84), (9.63, -0.85)], [(13.12, 1.65), (13.15, 1.63), (12.68, 1.09), (12.64, 1.05), (12.61, 1.05), (12.61, 1.08), (12.66, 1.14)],
    [(1.91, -0.07), (1.95, -0.08), (1.98, -0.13), (1.98, -0.16), (1.94, -0.19), (1.89, -0.16)]]
JUNTAS_PLANTA = [
    [(10.37, -5.33), (10.3, -5.21)], [(11.11, -5.32), (10.69, -5.32), (10.52, -5.29)], [(10.3, -5.2), (8.38, -2.37)], [(10.85, -4.69), (10.96, -4.68)],
    [(10.97, -4.68), (11.07, -4.68)], [(10.96, -4.67), (11.29, -3.37)], [(8.99, -3.83), (8, -2.37)],
    [(9.48, -3.15), (9.81, -3.66), (9.85, -3.69), (9.85, -3.64), (9.51, -3.14)],
    [(9.47, -3.14), (9.37, -3.02), (9.38, -2.98), (9.43, -3.02), (9.49, -3.13)], [(8.36, -2.37), (8.12, -2.32), (8, -2.33)],
    [(7.85, -2.15), (7.72, -2.08)], [(5.45, -1.6), (5.54, -1.6), (5.65, -1.56), (5.77, -1.45), (5.71, -1.35), (5.67, -1.35), (5.43, -1.58)],
    [(14.13, -1.32), (14.24, -0.89), (14.23, -0.8)], [(14.18, -0.79), (13.88, -0.74)], [(5.37, -0.75), (5.47, -0.75)],
    [(5.79, -0.75), (5.99, -0.48), (5.99, -0.39), (5.95, -0.28), (5.96, -0.16), (5.92, -0.01), (5.96, 0.19), (5.95, 0.31), (5.99, 0.42), (5.99, 0.5), (5.79, 0.78)],
    [(7.88, -0.5), (7.99, -0.34), (7.99, -0.31), (7.93, -0.22), (7.99, -0.08), (7.93, 0.01)],
    [(6.78, -0.49), (6.67, -0.34), (6.72, -0.22), (6.65, -0.1), (6.72, -0.01)], [(1.48, -0.48), (1.6, -0.37)], [(0.28, -0.11), (0.1, -0.02)],
    [(6.41, -0.03), (6.36, -0.01), (6.36, 0.03)], [(6.73, 0.01), (7.93, 0.01)],
    [(7.93, 0.01), (7.99, 0.1), (7.93, 0.22), (7.99, 0.37), (7.88, 0.52), (6.79, 0.52), (6.67, 0.35), (6.71, 0.22), (6.65, 0.13), (6.72, 0.02)],
    [(0.08, 0.04), (0.27, 0.13)], [(13.96, 0.78), (14.2, 0.81)], [(3.77, 0.8), (3.99, 0.82)], [(14.24, 0.82), (14.24, 0.91), (14.14, 1.29)],
    [(11.9, 0.95), (11.87, 0.99), (11.9, 1.08)], [(12.03, 0.96), (12.02, 0.92), (12.05, 0.9), (12.1, 0.92), (12.14, 1.01), (12.11, 1.04)],
    [(7.72, 2.1), (7.84, 2.16)], [(8, 2.33), (8.36, 2.38)], [(8.37, 2.38), (10.08, 4.87), (10.3, 5.22)], [(8, 2.39), (8.91, 3.74)],
    [(11.29, 3.39), (10.99, 4.62), (10.95, 4.7), (10.87, 4.7)],
    [(9.85, 3.69), (9.81, 3.58), (9.48, 3.1), (9.4, 3.02), (9.38, 3.04), (9.81, 3.68), (9.84, 3.7)], [(8.93, 3.76), (9.08, 3.99)],
    [(9.1, 4.02), (9.18, 4.14)], [(10.3, 5.23), (10.36, 5.34)], [(10.5, 5.32), (11.15, 5.34)],
    [(9.83, -0.92), (10.07, -0.92), (10.11, -0.89), (10.18, -0.75), (10.07, -0.61), (9.83, -0.61), (9.79, -0.64), (9.72, -0.78)],
    [(9.82, 0.63), (10.08, 0.63), (10.18, 0.79), (10.08, 0.93), (9.81, 0.92), (9.72, 0.77)]]

def sierra(a, b, dientes, alto):
    """Borde en sierra de a a b (puntos 2D) con 'dientes' dientes de 'alto' metros hacia la izquierda del avance."""
    (x0, y0), (x1, y1) = a, b; L = math.dist(a, b); nx, ny = -(y1 - y0) / L, (x1 - x0) / L; P = []
    for k in range(2 * dientes + 1):
        u = k / (2 * dientes); d = alto if k % 2 else 0
        P.append((x0 + (x1 - x0) * u + nx * d, y0 + (y1 - y0) * u + ny * d))
    return P
def puerta(x0, x1, s0, s1, dientes=3, alto=.06, partida=None):
    """Contorno de una puerta en planta (x, s) con los bordes de delante y de detras en sierra; 'partida': x de la junta del medio."""
    T = [sierra((x0, s0), (x1, s0), dientes, -alto) + [(x1, s1)] + sierra((x1, s1), (x0, s1), dientes, -alto)[1:] + [(x0, s0)]]
    if partida is not None: T.append([(partida, s0), (partida, s1)])
    return T
# Puertas de la panza en planta (x, s), vistas desde abajo; posiciones aproximadas (fotos desde abajo y en vuelo, tren arriba).
PANZA = (puerta(-.26, .26, 2.30, 3.75, 3, .06, 0.0) +                                     # tren de morro
         puerta(-.42, .42, 4.55, 5.85, 4, .07, 0.0) +                                     # puertas de abajo del ventilador
         puerta(.18, 1.12, 6.10, 9.50, 5, .08, .62) + puerta(-1.12, -.18, 6.10, 9.50, 5, .08, -.62) +   # bodegas (dos puertas cada una)
         puerta(1.48, 2.18, 8.70, 10.90, 3, .07) + puerta(-2.18, -1.48, 8.70, 10.90, 3, .07) +       # tren principal
         puerta(-.42, .42, 12.00, 13.05, 3, .06, 0.0) +                                   # tobera orientable (3BSM)
         puerta(2.45, 2.75, 9.55, 10.15, 2, .04) + puerta(-2.75, -2.45, 9.55, 10.15, 2, .04))     # toberas de alabeo
# Alas (planta de Lockheed): charnela del flaperon de x 1,84 (s 11,67) a x 4,70 (s 10,91) y su borde de fuera; flap de borde de ataque.
def bisagras():
    T = []
    for sx in (1, -1):
        T.append([(sx * 1.84, 11.67), (sx * 4.70, 10.91), (sx * 4.70, 11.64)])
        T.append([(sx * x, borde_ataque(x) + .30) for x in (2.3, 3.0, 4.0, 5.0, 5.25)])
    return T

def extra(img, d, charts, density, to_px):
    """Pintura a tres veces el tamano y reducida: color base, juntas, puertas, marcas, letreros, ventanas, luces y suciedad."""
    import numpy as np
    from PIL import ImageFilter
    K = 3; W, H = img.size; rng = np.random.default_rng(11)
    # --- color base, cara a cara (sin las juntas de barco del pintor comun) y moteado suave del revestimiento
    base = Image.new("RGB", img.size, G1); B = ImageDraw.Draw(base); L = sg.norm((-.30, -.40, .86))
    for c in charts:
        for f in c["faces"]:
            col = COLOURS.get(f["kind"], G1); v = .93 + .07 * sg.dot(f["n"], L)
            B.polygon([to_px(c, p) for p in f["pts"]], fill=tuple(int(min(255, k * v)) for k in col))
    A = np.asarray(base).astype(np.float32); g = np.zeros(A.shape[:2], np.float32)
    for n, p in ((24, .030), (90, .022), (360, .014)): g += p * (np.asarray(Image.fromarray(rng.random((n, n)).astype(np.float32)).resize(img.size, Image.BICUBIC)) * 2 - 1)
    lona = Image.fromarray(np.clip(A * (1 + g[..., None]), 0, 255).astype(np.uint8)).resize((W * K, H * K), Image.NEAREST)
    Lz = Lienzo(lona, charts, density, to_px, K)
    oscuro = lambda col, k=JUNTA: tuple(int(v * k) for v in col)
    # --- juntas: costado y planta de Lockheed, panza aproximada, charnelas de las alas
    for sx in (1, -1):
        for t in JUNTAS_COSTADO:
            if max(h for s, h in t) > 2.55: continue                                # borde de la punta de la deriva
            Lz.linea([(0, s, h) for s, h in t], (-sx, 0, 0), None, .02)
    for t in JUNTAS_PLANTA: Lz.linea([(x, s, 0) for s, x in t], (0, 0, -1), None, .02)
    for t in PANZA: Lz.linea([(x, s, 0) for x, s in t], (0, 0, 1), None, .02)
    for t in bisagras():
        for e in ((0, 0, -1), (0, 0, 1)): Lz.linea([(x, s, .2) for x, s in t], e, None, .02)
    # --- ventanas del DAS (de frente arriba y de los costados bajos) y del EOTS
    Lz.poligono([(-.05, 1.50, 0), (.05, 1.50, 0), (.06, 1.62, 0), (-.06, 1.62, 0)], (0, 0, -1), COLOURS["das"])
    for sx in (1, -1): Lz.poligono([(0, 2.14, -.14), (0, 2.38, -.14), (0, 2.42, -.03), (0, 2.18, -.03)], (-sx, 0, 0), COLOURS["das"], solo="fus")
    Lz.poligono([(-.07, 2.35, 0), (.05, 2.35, 0), (.10, 3.70, 0), (-.02, 3.70, 0)], (0, 0, -1), (150, 136, 100), solo="cabina")   # reflejo en la cubierta
    # --- marcas: ARMADA y numeral en el morro, escarapelas, bandera y numeral en las derivas, matricula
    for sx in (1, -1):
        e = (-sx, 0, 0)
        Lz.texto("ARMADA", [(0, 2.45, -.04), (0, 3.78, -.04), (0, 3.78, -.25), (0, 2.45, -.25)], e, FS36375, solo="fus")
        Lz.texto("01-901", [(0, 2.72, -.29), (0, 3.52, -.29), (0, 3.52, -.43), (0, 2.72, -.43)], e, FS36375, solo="fus")
        Lz.escarapela((0, 5.95, -.10), .34, e, plano="sh", solo="fus")
        Lz.escarapela((sx * 3.9, 10.25, 0), .34, (0, 0, -1), plano="xs")       # 0,68 m (antes 0,84)
        Lz.escarapela((sx * 3.35, 10.55, 0), .31, (0, 0, 1), plano="xs")       # 0,62 m (antes 0,76)
        Lz.bandera(sx, 13.95, 2.25, .40, .27)
        Lz.texto("01-901", [(13.42 - .50, 1.98), (13.42 + .50, 1.98), (13.42 + .50, 1.72), (13.42 - .50, 1.72)], None, FS36375, deriva=sx)   # encima de la tira de formacion
        Lz.texto("VA.2-1", [(0, 13.30, .21), (0, 13.92, .21), (0, 13.92, .11), (0, 13.30, .11)], e, FS36375, solo="carena")
        # --- letreros (en ingles): rescate, peligro en la toma, puerta del ventilador
        if sx > 0: Lz.texto("RESCUE", [(0, 3.42, .36), (0, 3.92, .36), (0, 3.92, .30), (0, 3.42, .30)], e, FS36375, solo="fus")
        Lz.linea([(0, 4.30, .15), (0, 5.39, -.19), (0, 4.80, -.47)], e, FS36375, .045, solo="fus")                         # cheurón de peligro de la toma (Lockheed)
        Lz.texto("\u2190 DANGER" if sx > 0 else "DANGER \u2192", [(0, 4.62, -.17), (0, 5.14, -.17), (0, 5.14, -.255), (0, 4.62, -.255)], e, FS36375, solo="fus")
        xi, xo, s0, s1 = sx * .50, sx * .57, 4.70, 5.22                                                     # junto a la puerta del ventilador, por arriba
        Lz.texto("DANGER FAN INTAKE DANGER", [(xi, s0, 0), (xi, s1, 0), (xo, s1, 0), (xo, s0, 0)] if sx > 0 else [(xi, s1, 0), (xi, s0, 0), (xo, s0, 0), (xo, s1, 0)], (0, 0, -1), FS36375)
        # --- luces: formacion (tiras claras), navegacion (roja a la izquierda, verde a la derecha) y anticolision
        Lz.linea([(0, 4.76, .02), (0, 5.57, .02)], e, (196, 204, 160), .035, solo="fus")
        Lz.linea([(sx * 3.02, 9.41, 0), (sx * 3.67, 9.87, 0)], (0, 0, -1), (196, 204, 160), .05)
        Lz.linea_deriva(sx, [(12.60, 1.05), (13.14, 1.64)], (196, 204, 160), .05)
        luz = (176, 52, 46) if sx > 0 else (60, 156, 84)
        for ee in ((0, 0, -1), (0, 0, 1)): Lz.poligono([(sx * 5.22, 10.42, 0), (sx * 5.33, 10.42, 0), (sx * 5.33, 10.72, 0), (sx * 5.22, 10.72, 0)], ee, luz)
        Lz.elipse((0, 10.60, .24), .12, .06, e, (168, 60, 56), plano="sh", solo="fus")
        # --- escape de la IPP (solo a la izquierda): boca oscura con su rejilla
        if sx > 0:
            Lz.elipse((0, 12.58, -.36), .18, .10, e, (70, 68, 66), plano="sh", solo="fus")
            Lz.elipse((0, 12.58, -.36), .14, .07, e, (58, 44, 36), plano="sh", solo="fus")
            Lz.texto("BEWARE OF BLAST", [(0, 12.30, -.20), (0, 12.86, -.20), (0, 12.86, -.24), (0, 12.30, -.24)], e, FS36375, solo="fus")
    Lz.elipse((0, 10.50, 0), .07, .07, (0, 0, 1), (200, 200, 196), plano="xs")                                # luz anticolision de abajo
    # --- suciedad: hollin alrededor de la tobera y bajo la cola
    Lz.mancha([(x, s, 0) for x, s in ((-.75, 12.6), (.75, 12.6), (.9, 13.4), (-.9, 13.4))], (0, 0, 1), (48, 46, 44), 120, .25)
    Lz.mancha([(x, s, 0) for x, s in ((-.7, 12.9), (.7, 12.9), (.8, 13.4), (-.8, 13.4))], (0, 0, -1), (52, 50, 48), 90, .20)
    img.paste(lona.resize(img.size, Image.BOX)); global FALLOS; FALLOS = Lz.fallos

class Lienzo:
    """Pinta en el atlas como si se mirara el avion desde una vista: cada punto (x, s, h) se lleva a la piel con un rayo en la
    direccion de la vista (eje: de fuera hacia la piel) y se pasa al pixel del dibujo de textura de la cara que toca."""
    def __init__(self, lona, charts, density, to_px, K):
        import numpy as np
        self.np, self.lona, self.K, self.charts, self.D = np, lona, K, charts, ImageDraw.Draw(lona)
        self.px = lambda i, p: tuple(v * K for v in to_px(charts[i], Q(*p)))
        tri, nor, cid = [], [], []
        for i, c in enumerate(charts):
            for f in c["faces"]:
                P = [(p[0] / M, (p[1] - MORRO) / M, (p[2] - Z0) / M) for p in f["pts"]]
                for k in range(1, len(P) - 1): tri.append((P[0], P[k], P[k + 1])); nor.append(f["n"]); cid.append(i)
        self.T, self.N, self.C = np.array(tri), np.array(nor), np.array(cid); self.mascaras = {}; self.fallos = []
        self.u = density * M * K                                                    # pixeles de la lona por metro
    def piel(self, P, eje, minimo=.30, solo=None):
        np = self.np; P = np.asarray(P, float); e = np.asarray(eje, float); e /= np.linalg.norm(e)
        sel = (self.N @ -e) > minimo
        if solo: sel &= np.array([str(self.charts[c]["key"]).startswith(solo) for c in self.C])   # solo las piezas de ese nombre
        T, C = self.T[sel], self.C[sel]
        v0, e1, e2 = T[:, 0], T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]; hh = np.cross(e, e2); a = (e1 * hh).sum(1)
        ok = np.abs(a) > 1e-12; f = 1 / np.where(ok, a, 1); O = P - e * 8.0
        out, cc = np.full(P.shape, np.nan), np.full(len(P), -1)
        for i in range(0, len(P), 48):
            o = O[i:i + 48]; s = o[:, None, :] - v0[None]; u = f[None] * (s * hh[None]).sum(2); q = np.cross(s, e1[None])
            v = f[None] * (q @ e); t = f[None] * (q * e2[None]).sum(2)
            hit = ok[None] & (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6) & (t > 0); t = np.where(hit, t, np.inf)
            j = t.argmin(1); tt = t[np.arange(len(j)), j]; g = np.isfinite(tt)
            out[i:i + 48][g] = o[g] + e * tt[g, None]; cc[i:i + 48][g] = C[j[g]]
        return out, cc
    def denso(self, P, paso=.02, cerrado=False):
        P = list(P) + ([P[0]] if cerrado else []); out = [P[0]]
        for a, b in zip(P, P[1:]):
            n = max(1, int(math.dist(a, b) / paso)); out += [tuple(a[i] + (b[i] - a[i]) * k / n for i in range(3)) for k in range(1, n + 1)]
        return out
    def linea(self, P, eje, col, ancho, solo=None):
        Q3, C = self.piel(self.denso(P), eje, solo=solo)
        w = max(1, int(round(ancho * self.u))); tramo = []
        def suelta():
            if len(tramo) > 1:
                i = tramo[0][0]; pts = [self.px(i, p) for _, p in tramo]
                c = col or self.tono(pts[len(pts) // 2])
                self.D.line(pts, fill=c, width=w)
        for p, c in zip(Q3, C):
            if c < 0 or (tramo and tramo[-1][0] != c): suelta(); tramo = []
            if c >= 0: tramo.append((c, p))
        suelta()
    def tono(self, q):
        x, y = int(q[0]), int(q[1]); x = min(max(x, 0), self.lona.width - 1); y = min(max(y, 0), self.lona.height - 1)
        return tuple(int(v * JUNTA) for v in self.lona.getpixel((x, y)))
    def mascara(self, i):
        """Mascara de las caras de un dibujo de textura (para que lo pintado no se salga de su pieza en el atlas)."""
        if i not in self.mascaras:
            c = self.charts[i]; X = [[self.px(i, ((p[0]) / M, (p[1] - MORRO) / M, (p[2] - Z0) / M)) for p in f["pts"]] for f in c["faces"]]
            x0, y0 = [int(min(p[k] for P in X for p in P)) - 2 for k in (0, 1)]; x1, y1 = [int(max(p[k] for P in X for p in P)) + 3 for k in (0, 1)]
            m = Image.new("L", (x1 - x0, y1 - y0), 0); e = ImageDraw.Draw(m)
            for P in X: e.polygon([(a - x0, b - y0) for a, b in P], fill=255)
            self.mascaras[i] = (x0, y0, m)
        return self.mascaras[i]
    def pega(self, i, capa, x0, y0, col):
        """Pega 'capa' (mascara L, esquina x0, y0) con el color 'col', recortada a las caras del dibujo i."""
        mx, my, m = self.mascara(i); np = self.np
        a = np.asarray(capa).astype(np.float32); b = np.zeros_like(a)
        X0, Y0, X1, Y1 = max(x0, mx), max(y0, my), min(x0 + capa.width, mx + m.width), min(y0 + capa.height, my + m.height)
        if X1 <= X0 or Y1 <= Y0: return
        b[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0] = np.asarray(m)[Y0 - my:Y1 - my, X0 - mx:X1 - mx]
        k = Image.fromarray((a * b / 255).astype(np.uint8)); self.lona.paste(Image.new("RGB", capa.size, col), (x0, y0), k)
    def relleno(self, i, pts, col):
        x0, y0 = int(min(p[0] for p in pts)) - 2, int(min(p[1] for p in pts)) - 2; x1, y1 = int(max(p[0] for p in pts)) + 3, int(max(p[1] for p in pts)) + 3
        m = Image.new("L", (x1 - x0, y1 - y0), 0); ImageDraw.Draw(m).polygon([(a - x0, b - y0) for a, b in pts], fill=255); self.pega(i, m, x0, y0, col)
    def poligono(self, P, eje, col, nombre="", solo=None):
        Q3, C = self.piel(self.denso(P, .015, True), eje, solo=solo); bien = [int(c) for c in C if c >= 0]
        if len(bien) < .9 * len(C): self.fallos.append(nombre or str(P[0]))
        if not bien: return
        i = max(set(bien), key=bien.count); pts = [self.px(i, p) for p, c in zip(Q3, C) if c == i]
        if len(pts) > 2: self.relleno(i, pts, col)
    def circulo(self, c, r, plano, n=48):
        a, b = {"sh": (1, 2), "xs": (0, 1)}[plano]
        return [tuple(c[k] + (r[0] * math.cos(2 * math.pi * j / n) if k == a else r[1] * math.sin(2 * math.pi * j / n) if k == b else 0) for k in range(3)) for j in range(n)]
    def elipse(self, c, ra, rb, eje, col, plano="sh", solo=None): self.poligono(self.circulo(c, (ra, rb), plano), eje, col, solo=solo)
    def escarapela(self, c, r, eje, plano="sh", solo=None):
        for k, col in ((1, ROJO), (.70, AMARILLO), (.36, ROJO)): self.elipse(c, r * k, r * k, eje, col, plano, solo)
    def en_deriva(self, sx, s, h):
        """Punto (s, h) de la cara de fuera de la deriva sx: su plano y la direccion de la vista."""
        x = 1.44 + (h - .46) * math.tan(CANT); return (sx * x, s, h), (-sx * math.cos(CANT), 0, math.sin(CANT))
    def bandera(self, sx, s, h, ancho, alto):
        e = self.en_deriva(sx, s, h)[1]; P = lambda a, b: self.en_deriva(sx, a, b)[0]
        for h0, h1, col in ((h + alto / 2, h + alto / 4, ROJO), (h + alto / 4, h - alto / 4, AMARILLO), (h - alto / 4, h - alto / 2, ROJO)):
            self.poligono([P(s - ancho / 2, h0), P(s + ancho / 2, h0), P(s + ancho / 2, h1), P(s - ancho / 2, h1)], e, col)
    def linea_deriva(self, sx, T, col, ancho):
        e = self.en_deriva(sx, *T[0])[1]; self.linea([self.en_deriva(sx, s, h)[0] for s, h in T], e, col, ancho)
    def texto(self, t, esquinas, eje, col, deriva=None, solo=None):
        """Texto en el cuadrilatero 'esquinas' (arriba izquierda, arriba derecha, abajo derecha, abajo izquierda, vistas desde fuera)."""
        np = self.np
        if deriva is not None:
            sx = deriva; eje = self.en_deriva(sx, *esquinas[0])[1]; esquinas = [self.en_deriva(sx, s, h)[0] for s, h in esquinas]
            if sx < 0: esquinas = [esquinas[1], esquinas[0], esquinas[3], esquinas[2]]
        elif eje[0] > 0:                                                               # costado derecho: se lee de la cola al morro
            esquinas = [esquinas[1], esquinas[0], esquinas[3], esquinas[2]]
        Q3, C = self.piel(esquinas, eje, solo=solo)
        if (C < 0).any() or len(set(C.tolist())) > 1: self.fallos.append(t); return
        i = int(C[0])
        dst = np.array([self.px(i, p) for p in Q3], np.float32)
        hpx = 160; font = ImageFont.truetype(FUENTE, hpx); bb = font.getbbox(t)
        m = Image.new("L", (bb[2] - bb[0] + 8, bb[3] - bb[1] + 8), 0); ImageDraw.Draw(m).text((4 - bb[0], 4 - bb[1]), t, fill=255, font=font)
        src = np.array([[0, 0], [m.width, 0], [m.width, m.height], [0, m.height]], np.float32)
        x0, y0 = np.floor(dst.min(0)).astype(int) - 2; x1, y1 = np.ceil(dst.max(0)).astype(int) + 3
        Mt = persp(src, (dst - np.array([x0, y0], np.float32)).astype(np.float32)); w = deforma(np.asarray(m), Mt, (int(x1 - x0), int(y1 - y0)))
        self.pega(i, Image.fromarray(w), int(x0), int(y0), col)
    def mancha(self, P, eje, col, alfa, radio):
        Q3, C = self.piel(self.denso(P, .05, True), eje)
        for i in set(int(c) for c in C if c >= 0):
            pts = [self.px(i, p) for p, c in zip(Q3, C) if c == i]
            if len(pts) < 3: continue
            r = int(radio * self.u); x0, y0 = int(min(p[0] for p in pts)) - 2 * r, int(min(p[1] for p in pts)) - 2 * r
            x1, y1 = int(max(p[0] for p in pts)) + 2 * r, int(max(p[1] for p in pts)) + 2 * r
            m = Image.new("L", (x1 - x0, y1 - y0), 0); ImageDraw.Draw(m).polygon([(a - x0, b - y0) for a, b in pts], fill=alfa)
            from PIL import ImageFilter
            self.pega(i, m.filter(ImageFilter.GaussianBlur(r)), x0, y0, col)

FUENTE = next((f for f in ("/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf", "/usr/share/fonts/TTF/DejaVuSansCondensed-Bold.ttf", sg.FONT) if __import__("os").path.exists(f)), sg.FONT)
def persp(src, dst):
    """Matriz 3x3 que lleva los cuatro puntos src a dst (como getPerspectiveTransform de OpenCV)."""
    import numpy as np
    A, b = [], []
    for (x, y), (u, v) in zip(src.astype(float), dst.astype(float)):
        A += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]; b += [u, v]
    return np.append(np.linalg.solve(np.array(A), np.array(b)), 1).reshape(3, 3)
def deforma(a, Mt, size):
    """Aplica la matriz Mt a la imagen a con Pillow (como warpPerspective de OpenCV; Pillow cuenta desde el borde del pixel, no desde el centro)."""
    import numpy as np
    T = lambda k: np.array([[1, 0, k], [0, 1, k], [0, 0, 1.0]])
    C = T(.5) @ np.linalg.inv(Mt) @ T(-.5); C /= C[2, 2]
    return np.asarray(Image.fromarray(a).transform(size, Image.PERSPECTIVE, tuple(C.ravel()[:8]), Image.BILINEAR))
