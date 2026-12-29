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
Ronda 8 (revision contra fotos): camaras de diez fotos de F-35B reales resueltas a la vez; donde los planos de Lockheed y las fotos no
  coinciden, mandan las fotos. Esta ronda sustituye lo que dicen las anteriores de las piezas que nombra:
  panza: quilla redonda entre dos bodegas mas altas, con su valle (tres puntos mas por estacion en FUSELAJE); antes, honda y plana.
  cola: las carenas son la continuacion del costado (CARENA, RAIZ), no dos tubos; zocalo de la deriva (ZOCALO); derivas 14 cm mas bajas
  y 13 cm mas estrechas en la punta; ala con sus quiebros y la punta cortada; tobera gris parda con dientes pequenos y huecos en triangulo.
  cabina: la cubierta y su marco son la propia piel (BOVEDA, JUNTA_M), a ras y con esquinas vivas; el cristal lleva pintado lo que se ve
  dentro (arco, asiento y piloto), calculado con un rayo por pixel (cabina_pintada). Civilization V no dibuja cristal transparente.
  lomo: en vez de los carenados largos, tres reflectores de radar (los dos de arriba en s 10,86; el de la panza en
  s 10,30, a 27 cm del eje); la toma del hombro derecho es un bulto suave con sus dos rejillas detras. EOTS mas estrecho, con marcos.
  hombro: entre el lomo y el ala, hasta 11 cm mas alto que antes (HOMBRO): una repisa que rueda hacia la arista sobre la toma y baja casi recta
  hasta dentro del ala. Medido con parejas de fotos; de frente la silueta queda a menos de 6 cm. El lomo, algo mas redondo.
  pintura: bandas en zigzag del lomo, bordes claros de alas y colas, doble junta del timon y letreros rehechos; soportes sin dientes de sierra.
  Aproximado: ancho de la cubierta (las fotos difieren 3 a 5 cm), alto de la toma del hombro, colores del interior y ancho de los reflectores.
"""
import math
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
        if nom[:6] == "carena": return nom + ("_s:0" if n[2] > .62 else "_b:0" if n[2] < -.90 else "_i" if n[0] > 0 else "_d")     # el costado de la carena, entero
        if n[2] > .62: return "%s_s:%d" % (nom, 2 if 4.5 < m[1] < 5.2 else m[1] // TRAMO)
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
DELANTE = [morro(0.0, 0, 0, 0, 0), morro(.12, .066, -.058, .064, .005), morro(.25, .122, -.112, .126, .011), morro(.5, .224, -.234, .259, .022), morro(.75, .315, -.325, .367, .034),
           morro(1.0, .396, -.396, .452, .045), morro(1.25, .457, -.44, .488, .056), morro(1.5, .508, -.47, .524, .068), morro(1.75, .575, -.50, .554, .079),
           morro(2.0, .60, -.53, .584, .09), morro(2.5, .60, -.559, .644, .11), morro(3.0, .62, -.579, .705, .13),
           morro(3.5, .70, -.61, .765, .15), morro(4.0, .90, -.63, .831, .17)]
# Detras de la cabina. Las cuatro ultimas parejas son la panza, de fuera al eje: fondo de la bodega (P1), valle (P2) y canto de la quilla (P3).
# Medidas en ocho fotos con la camara resuelta (de costado, de frente, desde detras y desde abajo): dos bodegas de fondo casi plano (-0,76 en
# s 7; -0,70 en s 9) que se cierran hacia s 11, y en medio la quilla redonda, que baja hasta -0,82 (s 8) y sube a -0,41 en la tobera. En las
# vistas de Lockheed la panza sale de 5 a 10 cm mas honda por la perspectiva; mandan las fotos.
# (s, T, Ux, Uh, Sx, Sh, Kx, Kh, Lx, Lh, Bx, Bh, Bc, vivo de S, vivo de K, P1x, P1h, P2x, P2h, P3x, P3h)
DETRAS = [
            (4.24, 1.338, 0.50, 1.09, 0.79, 0.59, 0.86, 0.19, 0.82, -0.24, 0.66, -0.585, -0.645, 0.2, 1, .50, -.622, .34, -.638, .17, -.645),
            (4.75, 1.31, 0.53, 1.155, 1, 0.43, 0.99, 0.3, 0.97, -0.12, 0.93, -0.55, -0.655, 0.8, 0.4, .73, -.60, .51, -.635, .25, -.652),
            (5.25, 1.282, 0.60, 1.14, 1, 0.53, 0.99, 0.4, 0.97, -0.05, 0.93, -0.60, -0.68, 0.8, 0.4, .76, -.625, .52, -.645, .26, -.672),
            (6, 1.235, 0.62, 1.115, 0.97, 0.69, 0.97, 0.52, 0.95, 0, 0.92, -0.735, -0.755, 0.8, 0.4, .84, -.71, .76, -.685, .60, -.735),
            # la toma se funde con el fuselaje: desde aqui la arista es la de fuera
            (6.52, 1.19, 0.61, 1.065, 0.97, 0.735, 1.685, 0.18, 1.47, -0.37, 1.24, -0.715, -0.79, 0.3, 1, 1.03, -.76, .78, -.675, .60, -.755),
            (6.6, 1.19, 0.61, 1.065, 0.97, 0.735, 1.685, 0.18, 1.47, -0.37, 1.24, -0.715, -0.79, 0.3, 1, 1.03, -.76, .78, -.675, .60, -.755),
            (7, 1.17, 0.60, 1.015, 0.96, 0.745, 1.71, 0.18, 1.49, -0.37, 1.27, -0.715, -0.81, 0.3, 1, 1.05, -.765, .79, -.665, .60, -.765),
            (8, 1.14, 0.60, 0.975, 0.95, 0.74, 1.74, 0.18, 1.54, -0.37, 1.35, -0.69, -0.82, 0.3, 1, 1.08, -.745, .81, -.665, .60, -.765),
            (9, 1.115, 0.60, 0.945, 0.93, 0.72, 1.76, 0.18, 1.65, -0.38, 1.46, -0.655, -0.808, 0.3, 1, 1.12, -.70, .83, -.665, .60, -.765),
            (10, 1.092, 0.59, 0.93, 0.92, 0.70, 1.78, 0.21, 1.63, -0.34, 1.42, -0.59, -0.785, 0.3, 1, 1.10, -.645, .82, -.63, .59, -.745),
            (11, 1.072, 0.58, 0.91, 0.90, 0.69, 1.80, 0.25, 1.56, -0.23, 1.28, -0.45, -0.777, 0.3, 1, 1.02, -.50, .80, -.53, .56, -.70),
            (11.8, 1.055, 0.55, 0.88, 0.86, 0.63, 1.77, 0.21, 1.46, -0.12, 1.14, -0.32, -0.745, 0.3, 1, .95, -.37, .77, -.42, .52, -.63),
            # cola: el fuselaje se cierra alrededor de la tobera; por fuera siguen las carenas del estabilizador (carenas)
            (12.4, 1.032, 0.52, 0.89, 0.80, 0.565, 1.72, 0.20, 1.35, -0.05, 1.04, -0.23, -0.675, 0.2, 0.8, .87, -.27, .72, -.33, .48, -.545),
            (12.9, 0.985, 0.47, 0.84, 0.72, 0.525, 1.30, 0.30, 1.10, 0.02, 0.90, -0.13, -0.57, 0.15, 0.7, .77, -.15, .63, -.21, .41, -.45),
            (13.15, 0.945, 0.42, 0.81, 0.67, 0.50, 0.95, 0.35, 0.90, 0.04, 0.80, -0.07, -0.49, 0.08, 0.35, .70, -.09, .57, -.17, .36, -.385),
            (13.35, 0.885, 0.37, 0.76, 0.605, 0.47, 0.68, 0.33, 0.73, 0.06, 0.70, -0.02, -0.40, 0, 0, .62, -.05, .50, -.145, .30, -.31)]
PASOS = (8, 4, 3, 3, 3, 3, 2, 2, 2, 2)        # tramos entre puntos clave: 33 puntos por media seccion
IU, IS, IK, IL, IB = 8, 12, 15, 18, 21        # indice de los puntos clave U, S, K, L y B en la media seccion
def redonda(e):
    """Completa una estacion de delante con los tres puntos de la panza, sobre la curva redonda que va de B al eje."""
    Lx, Lh, Bx, Bh, Bc = e[8:13]; m0 = tuple(a * .7 + b * .3 for a, b in zip((-Lx / 2, (Bc - Lh) / 2), (-Bx, Bc - Bh)))
    return e + tuple(v for u in (.25, .5, .75) for v in hermite((Bx, Bh), (0, Bc), m0, (-Bx, 0.0), u))
FUSELAJE = [redonda(e) for e in DELANTE] + DETRAS

def liso(u): u = max(0.0, min(1.0, u)); return u * u * (3 - 2 * u)
def seccion(e):
    s, T, Ux, Uh, Sx, Sh, Kx, Kh, Lx, Lh, Bx, Bh, Bc, vs, vk, P1x, P1h, P2x, P2h, P3x, P3h = e
    w = liso((s - 6.3) / .3); vl, vb = .2 + VIVO_L * w, max(.3 + VIVO_B * w, liso((s - 4.0) / .25) * (1 - liso((s - 6.0) / .8)))        # bajo el ala, el costado bajo es casi plano (cantos en L y B)
    return hombro_ala(s, cupula(s, joroba_dsi(s, media([(0, T), (Ux, Uh), (Sx, Sh), (Kx, Kh), (Lx, Lh), (Bx, Bh), (P1x, P1h), (P2x, P2h), (P3x, P3h), (0, Bc)], (0, 0, vs, vk, vl, vb, 0, 0, 0, 0), PASOS))))
VIVO_L, VIVO_B = .5, .1

# Joroba DSI (toma sin desviador): la pared del fuselaje dentro de cada toma. Vista de frente de Lockheed (borde oscuro de la boca, medido a
# los dos lados): la joroba sale hasta x 1,10 entre h 0,1 y 0,25 y por abajo se mete hasta x 0,68 en h -0,43, donde empieza el suelo de la
# toma. En planta, por delante del labio, la piel se ensancha de 0,88 (s 4,25) a 0,97 (s 4,5) y 1,03 (s 4,65). Puntos 13 a 20 de la media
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
        ox, oh = P[IS + 1 + k]; w = wu if (k < 4 or x > ox) else wl * r              # hacia fuera, con la cresta; hacia dentro, antes
        P[IS + 1 + k] = (ox + (x - ox) * w, oh + (h - oh) * w)
    wb = wl * (1 - liso((s - 4.9) / .35)); x0 = P[IB][0]; x1 = x0 + (DSI_B - x0) * wb; P[IB:] = [(x * x1 / x0, h) for x, h in P[IB:]]
    return P

# Hombro entre el lomo y el ala (s, xa, ha, xb, hb): dos puntos entre S y K, medidos con parejas de fotos (bandas del revestimiento, reflectores de
# radar y contorno de frente). Sobre la toma es una repisa que rueda hacia la arista; sobre el ala baja casi recto hasta x 2,05, dentro del ala.
HOMBRO = [(5.0, 1.20, .41, 1.41, .295), (5.6, 1.20, .56, 1.43, .41), (6.1, 1.20, .665, 1.45, .49), (7.4, 1.20, .665, 1.47, .495), (8.0, 1.20, .635, 1.50, .48), (8.75, 1.20, .60, 1.55, .47),
          (9.8, 1.20, .585, 1.57, .462), (10.9, 1.18, .565, 1.56, .445), (11.4, 1.16, .555, 1.56, .43), (12.0, 1.13, .52, 1.52, .40), (12.7, 1.10, .45, 1.45, .33)]
def hombro_ala(s, P):
    """Pone los dos puntos del hombro y, desde s 7,5, lleva la arista dentro del ala, justo bajo su cara de arriba."""
    if not 5.0 < s < 12.7: return P
    w = liso((s - 5.0) / .6) * (1 - liso((s - 11.9) / .8)); P = list(P); _, xa, ha, xb, hb = tabla(HOMBRO, s)
    u = liso((s - 7.5) / .9) * (1 - liso((s - 11.9) / .8)); xk = P[IK][0] + (2.05 - P[IK][0]) * u
    if s > 7.2: v = liso((s - 7.2) / .3) * (1 - liso((s - 11.9) / .8)); P[IK] = (xk, P[IK][1] + (max(P[IK][1], ala_alto(xk, s) - .003) - P[IK][1]) * v)
    for k, (x, h) in ((IS + 1, (xa, ha)), (IS + 2, (xb, hb))): P[k] = (P[k][0] + (x - P[k][0]) * w, P[k][1] + (h - P[k][1]) * w)
    return P
def estaciones():
    """Estaciones del fuselaje: muy juntas en la punta, cada 10 cm bajo la cubierta y hasta el labio de la toma en 4,75 y cada 25 cm detras;
    ademas, anillos justo en los quiebros del marco y del cristal."""
    F = FUSELAJE; j, i, l = (next(k for k, e in enumerate(F) if e[0] >= v) for v in (1.5, 4.24, 4.75))
    E = suave(F[:2], .06)[:-1] + suave(F[1:j + 1], .25)[:-1] + suave(F[j:i + 1], .10)[:-1] + suave(F[i:l + 1], .10)[:-1] + suave(F[l:], .25)
    G = suave(F[j:i + 1], .01)
    for v in (1.80, 1.84, 1.92, 3.03, 3.08, 3.86, 3.91):
        e = min(G, key=lambda q: abs(q[0] - v)); k = min(range(len(E)), key=lambda q: abs(E[q][0] - v))
        if abs(E[k][0] - v) < .03 and 1.55 < E[k][0] < 4.2: E[k] = e
        else: E = sorted(E + [e])
    return E
def fuselaje(S):
    E = estaciones()
    R = [anillo(seccion(e), e[0]) for e in E]
    n = len(R[0]); h = len(seccion(E[0]))                                          # puntos de la media seccion
    def kinds(i, k):                                                               # pared de la toma, dentro del conducto
        j = k if k < h else n - k - 1                                              # cara entre los puntos j y j+1 de la media seccion
        if not (IS <= j < IB and 4.74 < E[i][0] < FIN_TOMA - .01): return None
        if E[i][0] > 5.7: return "tapada"                                          # detras del fondo del conducto
        if j == IB - 1: return None                                                    # bajo el suelo del conducto (y fuera, bajo el labio)
        return "toma_dentro" if E[i][0] < 4.9 else "pared"                         # pared de la joroba, dentro de la boca
    n0 = len(S.faces); piel(S, R, "gris", "fus", zona_fus("fus"), kinds=kinds)
    for f in S.faces[n0:]:                                                         # cubierta y marco: su propio dibujo de textura, a mas resolucion
        c = [sum(p[q] for p in f["pts"]) / len(f["pts"]) for q in range(3)]; sc, hc = (c[1] - MORRO) / M, (c[2] - Z0) / M
        if ZONA_CAB[0] < sc < ZONA_CAB[1] and hc > (.11 + (sc - 1.75) * .0405 if sc < 4.2 else .30): f["chart"] = "fus_cab_" + ("s" if f["n"][2] > .80 else "i" if c[0] > 0 else "d"); f["esc"] = 1.5
    for f in S.faces[n0:]:                                                         # la pared de dentro, en su propio dibujo de textura
        if f["kind"] in ("pared", "toma_dentro"): f["chart"] = "pared_" + ("i" if f["pts"][0][0] > 0 else "d")
    S.faces[:] = [f for f in S.faces if f["kind"] != "tapada"]
    return E

# ----------------------------------------------------------------------------- tomas de aire
# Media seccion de la toma (lado izquierdo, x > 0): I1 hombro (pegado al fuselaje), Kt arista, Lt costado, Bt canto bajo e I2 panza (pegado al
# fuselaje). El primer anillo es el labio, en punta: cada punto lleva su s. En s 6,6 la toma acaba con los mismos puntos que el fuselaje.
LABIO = [(1.0, .43, 4.75), (1.455, .20, 4.32), (1.335, -.14, 4.54), (1.20, -.46, 4.80), (.68, -.43, 4.75)]       # I1 e I2: puntos 8 (S) y 16 (pie de la joroba) del fuselaje en s 4,75
VIVO_T, PASOS_T = (.5, 1, .2, .4, .6), (3, 3, 3, 2)
TOMA = [(4.9, 1.60, .18, 1.37, -.20, 1.19, -.48), (5.25, 1.615, .18, 1.40, -.25, 1.19, -.545), (5.75, 1.64, .18, 1.43, -.31, 1.195, -.645),
        (6.2, 1.662, .18, 1.45, -.35, 1.21, -.70), (6.6, 1.685, .18, 1.47, -.37, 1.24, -.715)]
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
    m = seccion(next(e for e in E if e[0] > FIN_TOMA - 1e-6)); fin = m[IS:IB + 1] + [m[IB], m[IB]]
    for sx in (1, -1):
        Rg = [[(sx * x, s, h) for x, h, s in labio()]]
        for e in [e for e in E if 4.85 < e[0] <= FIN_TOMA + 1e-6]:
            s = e[0]; m = seccion(e)
            if s > FIN_TOMA - 1e-6: P = m[IS:IB + 1] + [m[IB], m[IB]]                    # fin: los puntos del fuselaje, de S a B
            else:
                _, Kx, Kh, Lx, Lh, Bx, Bh = interp(TOMA, s); P = media([m[IS], (Kx, Kh), (Lx, Lh), (Bx, Bh), m[IB]], VIVO_T, PASOS_T)
                u = liso((s - 5.0) / .6); _, *ab = tabla(HOMBRO, s)
                for k in (1, 2): P[k] = tuple(p + (q - p) * u for p, q in zip(P[k], ab[2 * k - 2:2 * k]))      # el mismo hombro que el fuselaje
            if 5.7 < s < FIN_TOMA - 1e-6:                                               # se acerca poco a poco a la seccion del fuselaje en la que acaba
                w = liso((s - 5.7) / .82); P = [(a[0] + (b[0] - a[0]) * w, a[1] + (b[1] - a[1]) * w) for a, b in zip(P, fin)]; P[0], P[-1] = m[IS], m[IB]
            if len(Rg) == 1:                                                            # segundo anillo, en punta como el labio
                P = media([m[IS], (1.585, .182), (1.38, -.20), (1.20, -.50), m[IB]], VIVO_T, PASOS_T); D = (0, -.25, -.16, -.05, 0)
                Rg.append(en_punta(P, s, D, sx)); continue
            Rg.append([(sx * x, s, h) for x, h in P])
        pie = [(sx * seccion(e)[IB][0], e[0], seccion(e)[IB][1]) for e in E if 4.74 < e[0] < 5.0]; lab = Rg[0][-1]    # cierra el hueco entre el pie del labio y la panza
        for a, b in zip(pie, pie[1:2]): cara(S, [lab, a, b], "gris", (sx * .4, 4.95, -.45), None)
        if sx > 0: Rg = [r[::-1] for r in Rg]
        piel(S, Rg, "gris", "toma", zona_fus("toma"), cerrado=False)          # dibujo propio: de costado tapa la joroba de la toma
        # conducto: del labio hacia dentro con la forma de la garganta; arriba y abajo se apoya en la joroba (puntos 9 y 16 del fuselaje)
        D = [[(sx * x, s, h) for x, h, s in labio()]]
        for e in [e for e in E if 4.9 < e[0] <= GARGANTA[-1][0] + 1e-6]:
            m = seccion(e); _, Cx, Ch, Ox, Oh, Fx, Fh = interp(GARGANTA, e[0])
            D.append([(sx * x, e[0], h) for x, h in media([m[IS + 1], (Cx, Ch), (Ox, Oh), (Fx, Fh), m[IB - 1]], VIVO_T, PASOS_T)])
        if sx < 0: D = [r[::-1] for r in D]
        piel(S, D, "conducto", "conducto_%d" % sx, cerrado=False, kinds=lambda i, k: ("toma_dentro", "conducto")[i] if i < 2 else "conducto_fondo")
        f = D[-1]; c = tuple(sum(p[q] for p in f) / len(f) for q in range(3))
        for a, b in zip(f, f[1:] + f[:1]): cara(S, [a, b, c], "motor", (c[0], c[1] + .5, c[2]), "fondo_%d" % sx)

# ----------------------------------------------------------------------------- cabina
# La cubierta y su marco van a ras: son la misma piel del fuselaje, sin escalon, como en el avion. El cristal, la junta y lo que se ve dentro
# se pintan punto a punto (cabina_pintada). Medido en las fotos de costado en vuelo, de frente y de frente a la izquierda, y en las vistas de Lockheed.
# BOVEDA: s, semiancho al pie del cristal, techo y altura del pie. El pie baja recto hasta el pico del arco (s 3,03) y sube recto hasta la
# esquina de popa (s 3,86). De frente la cubierta es una elipse algo estrecha arriba.
BOVEDA = [(1.84, .001, .672, .672), (1.90, .075, .705, .668), (2.0, .17, .765, .655), (2.12, .245, .825, .650), (2.25, .31, .895, .645), (2.5, .405, 1.055, .636),
          (2.75, .47, 1.195, .626), (3.03, .525, 1.298, .615), (3.25, .541, 1.33, .664), (3.5, .555, 1.345, .720), (3.75, .567, 1.349, .776), (3.86, .573, 1.349, .80),
          (4.0, .58, 1.348, .86), (4.24, .55, 1.338, 1.01), (4.45, .52, 1.33, 1.08)]
# Junta del marco con el fuselaje: recta desde la punta de delante hasta el pico (x 0,571, s 3,08, h 0,494), recta hasta la esquina (0,752, 3,91, 0,665).
JUNTA_M = [(1.80, .225, .548), (2.12, .300, .540), (2.43, .385, .527), (2.73, .476, .510), (3.08, .571, .494), (3.91, .752, .665), (4.24, .785, .60), (4.45, .83, .56)]
def tabla(T, s):
    """Valores de una tabla de estaciones en s (recta entre estaciones)."""
    if s <= T[0][0]: return T[0]
    for a, b in zip(T, T[1:]):
        if s <= b[0]: u = (s - a[0]) / (b[0] - a[0]); return tuple(p + (q - p) * u for p, q in zip(a, b))
    return T[-1]
def arco(a, t, z, n=8):
    """Media seccion de la cubierta, del techo al pie del cristal."""
    return [(a * math.sin(math.pi / 2 * k / n) ** 1.12, z + (t - z) * math.cos(math.pi / 2 * k / n)) for k in range(n + 1)]
def cupula(s, P):
    """Pone la cubierta sobre la media seccion P del fuselaje entre s 1,80 y 4,45, con el marco como faldon hasta la junta."""
    if not 1.80 < s < 4.45: return P
    P = list(P); _, a, t, z = tabla(BOVEDA, max(s, 1.84)); _, jx, jh = tabla(JUNTA_M, s)
    def perfil(x):                                                                  # altura de la cubierta y su marco en x
        if a > .002 and x < a: return z + (t - z) * math.sqrt(max(0.0, 1 - (x / a) ** (2 / 1.12)))
        return z - (z - jh) / max(.05, jx - a) * (x - a) if x < jx else jh - 3 * (x - jx)
    A = [(x, max(h, perfil(x) if s > 1.84 else h)) for x, h in P[:IK + 1]]        # delante: la cubierta asoma de la piel redonda del morro
    kx, kh = P[IK]; n = math.hypot(kx - jx, kh - jh); bulto = .10 - .08 * liso((s - 1.9) / 1.15)
    B = arco(a, t, z) + [(a + (jx - a) * u, z + (jh - z) * u) for u in (.25, .5, .75, 1)]
    B += [(jx + (kx - jx) * u + (jh - kh) / n * bulto * 4 * u * (1 - u), jh + (kh - jh) * u + (kx - jx) / n * bulto * 4 * u * (1 - u)) for u in (1 / 3, 2 / 3, 1)]
    w = liso((s - 1.85) / .17)
    if 0 < w < 1:                                                                   # para mezclar sin hundir la piel: los puntos de A, a la misma fraccion del contorno que los de B
        lon = lambda L: [0.0] + [sum(math.dist(L[i], L[i + 1]) for i in range(k)) for k in range(1, len(L))]
        a0, b0 = lon(A), lon(B); fr = [(1 - w) * p / a0[-1] + w * q / b0[-1] for p, q in zip(a0, b0)]; Z = []
        for v in fr:
            i = next((k for k in range(len(A) - 1) if a0[k + 1] >= v * a0[-1] - 1e-9), len(A) - 2); u = (v * a0[-1] - a0[i]) / max(1e-9, a0[i + 1] - a0[i])
            Z.append((A[i][0] + (A[i + 1][0] - A[i][0]) * u, A[i][1] + (A[i + 1][1] - A[i][1]) * u))
        A = Z
    C = [(p[0] + (q[0] - p[0]) * w, p[1] + (q[1] - p[1]) * w) for p, q in zip(A, B)]
    w = liso((s - 4.24) / .21); P[:IK + 1] = [(p[0] + (q[0] - p[0]) * w, p[1] + (q[1] - p[1]) * w) for p, q in zip(C, P[:IK + 1])]
    return P
ZONA_CAB = (1.62, 4.62)                                                            # tramo del lomo que lleva el dibujo de la cabina

# ----------------------------------------------------------------------------- morro: arista, joroba delante del parabrisas y EOTS
# Arista del morro: en todas las fotos es un canto vivo desde la punta (arriba claro, abajo en sombra). Sus puntos se guardan para
# que normales() no mezcle la luz de un lado con la del otro.
DUROS = set()
def clave(p): return tuple(round(c, 2) for c in Q(*p))
def aristas(E):
    DUROS.clear()
    for e in E:
        if not .05 < e[0] < 4.3: continue
        P = seccion(e)
        for i in [IK] + ([IU, IS] if 2.0 < e[0] < 3.93 else []):                      # arista del morro, pie del cristal y junta del marco
            x, h = P[i]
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
    P = [(p[0] + (q[0] - p[0]) * u, p[1] + (q[1] - p[1]) * u) for p, q in zip(seccion(a)[IK:], seccion(b)[IK:])][::-1]   # del eje a la arista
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
JOROBA = [(1.48, .16, -.006), (1.52, .23, 0), (1.555, .265, .02), (1.59, .28, .03), (1.70, .285, .032), (1.79, .285, .033), (1.835, .27, .012), (1.86, .25, -.004)]  # s, semiancho, altura sobre la piel
def joroba(S):
    R = []
    for s, w, A in suave(JOROBA, .02):
        fila = []
        for k in range(15):
            tt = math.cos(math.pi * k / 14); x = w * tt; f = 1 - abs(tt) ** 4
            fila.append((x, s, techo(s, x) + A * f - .004 * (1 - f)))
        R.append(fila)
    piel(S, R, "gris", "joroba", zona_fus("joroba"), cerrado=False)
    ult = R[-1]; s = ult[0][1]; base = [(p[0], s, techo(s, p[0]) - .02) for p in ult]           # tapa de popa, a tiras
    for k in range(len(ult) - 1): cara(S, [ult[k], ult[k + 1], base[k + 1], base[k]], "gris", (ult[k][0], s - .2, ult[k][2] - .01), "joroba_popa")

# EOTS: caja de cristal facetada bajo la barbilla (fotos del 169164 "AN/AAQ-40 EOTS" de frente y de frente a la derecha, y la de frente con la camara
# resuelta): 0,32 m de ancho arriba y 0,22 abajo. De costado el frente baja de (1,18; -0,39) a (1,30; -0,49) y el fondo sigue hasta (1,70; -0,56); la
# popa sube hasta la panza en s 1,96. La arista del centro queda mas alta y mas adelantada que las dos esquinas. Cada cristal lleva su marco gris.
def eots(S):
    C = (0, 1.5, -.42); FB, SB, AB, AB0 = (0, 1.30, -.487), (.112, 1.385, -.525), (.110, 1.66, -.555), (0, 1.70, -.562)     # canto de abajo: centro, esquina, popa
    DF, DS, DA, DA0 = (0, -.12, .098), (.048, -.105, .106), (.048, .22, .075), (0, .24, .075)                              # hacia donde sube cada canto hasta la piel
    lerp = lambda a, b, u: tuple(p + (q - p) * u for p, q in zip(a, b)); esp = lambda p, sx: (sx * p[0], p[1], p[2])
    def cristal(A, B, da, db, n, sx):
        """Cristal del canto de abajo A-B a la piel, subiendo por da (en A) y db (en B), con marco de chapa alrededor."""
        us = [0, .07] + [.07 + .86 * k / n for k in range(1, n)] + [.93, 1]; cols = []
        for u in us:
            b = lerp(A, B, u); t = hasta_piel(b, lerp(da, db, u)); cols.append([lerp(b, t, v) for v in (0, .09, .93, 1)])
        for a, b, u0, u1 in zip(cols, cols[1:], us, us[1:]):
            for k in range(3): cara(S, [esp(p, sx) for p in (a[k], b[k], b[k + 1], a[k + 1])], "eots" if k == 1 and .06 < u0 and u1 < .94 else "eots_marco", C, "eots%d_%d" % (sx, n))
    for sx in (1, -1):
        cristal(FB, SB, DF, DS, 4, sx); cristal(SB, AB, DS, DA, 6, sx); cristal(AB, AB0, DA, DA0, 3, sx)
        cara(S, [esp(p, sx) for p in (FB, SB, AB, AB0)], "eots_fondo", C, "eots_fondo")
    for f in S.faces:
        if str(f.get("chart")).startswith("eots"): f["esc"] = 2.5                       # pieza pequena con marcos finos: mas resolucion

# ----------------------------------------------------------------------------- cola: carenas del estabilizador y tobera
# Carenas del estabilizador, medidas en las fotos de detras, de los dos cuartos traseros y desde abajo: no son dos tubos, sino la continuacion
# del costado del fuselaje bajo el estabilizador. Cubierta casi plana (h 0,43 a 0,39), pared interior plana junto a la tobera (su canto alto
# va de x 0,69 en s 13,3 a 0,76 en 14,24), fondo que sube hacia atras y costado inclinado hacia fuera. En s 14,24 esta la junta con la raiz
# gruesa del estabilizador, que se afila hasta el borde de salida (x 1,01, s 15,6) y gira con el.
# Cada seccion: puntos (x, h) desde el canto alto de dentro, por la cubierta, el costado, el fondo y la pared interior.
CARENA = [(12.05, ((.78, .40), (1.10, .395), (1.42, .265), (1.64, .215), (1.73, .185), (1.57, .04), (1.35, -.14), (1.10, -.24), (.92, -.25), (.86, .0))),
          (12.4, ((.74, .45), (1.05, .46), (1.42, .405), (1.65, .295), (1.75, .19), (1.59, .04), (1.36, -.13), (1.10, -.27), (.90, -.25), (.82, .05))),
          (12.9, ((.69, .47), (1.02, .45), (1.42, .41), (1.64, .32), (1.715, .235), (1.56, .06), (1.34, -.09), (1.08, -.205), (.87, -.165), (.78, .06))),
          (13.35, ((.685, .44), (1.00, .435), (1.42, .405), (1.62, .325), (1.665, .255), (1.52, .09), (1.31, -.07), (1.06, -.155), (.85, -.10), (.755, .05))),
          (13.8, ((.72, .36), (.97, .41), (1.40, .39), (1.62, .31), (1.67, .245), (1.50, .11), (1.29, -.04), (1.05, -.10), (.88, -.085), (.80, .05))),
          (14.24, ((.765, .29), (.95, .375), (1.38, .375), (1.63, .30), (1.70, .25), (1.50, .14), (1.28, .01), (1.06, -.045), (.92, -.04), (.86, .06)))]
RAIZ = [(14.24, CARENA[-1][1]), (14.6, ((.83, .262), (.98, .325), (1.36, .33), (1.62, .285), (1.70, .25), (1.50, .175), (1.28, .09), (1.08, .035), (.96, .03), (.90, .10))),
        (15.0, ((.90, .235), (1.02, .27), (1.32, .285), (1.58, .27), (1.68, .25), (1.48, .20), (1.27, .15), (1.10, .11), (1.00, .105), (.95, .14))),
        (15.35, ((.97, .216), (1.04, .226), (1.20, .238), (1.36, .243), (1.44, .239), (1.32, .218), (1.20, .197), (1.09, .180), (1.03, .176), (.985, .188))),
        (15.59, ((1.008, .197), (1.03, .199), (1.05, .200), (1.07, .201), (1.09, .200), (1.07, .197), (1.05, .195), (1.03, .194), (1.015, .194), (1.008, .195)))]
def carenas(S):
    for sx in (1, -1):
        for T, bone, nom in ((CARENA, None, "carena%d" % sx), (RAIZ, ESTAB_L if sx > 0 else ESTAB_R, "raiz%d" % sx)):
            E = suave([(s,) + tuple(v for p in P for v in p) for s, P in T], .16)
            R = [[(sx * e[1 + 2 * k], e[0], e[2 + 2 * k]) for k in range(10)] for e in E]
            if sx > 0: R = [r[::-1] for r in R]
            piel(S, R, "gris", nom, zona_fus(nom), bone=bone)
            for r, d in ((R[0], -.2), (R[-1], .2)): cara(S, r, "gris", (sx * 1.15, r[0][1] - d, .2), None, bone)          # tapas

# Tobera 3BSD del F-35B en vuelo normal (fotos del 169164 de los Marines, Iwakuni 2018): unos 20 petalos facetados que se solapan, con
# una arista en medio y la punta en pico; dentro, un aro claro de segmentos y el fondo oscuro con el estabilizador de llama.
# Eje algo inclinado hacia arriba (de costado, el borde bajo sube de -0,41 a -0,23 entre s 13,35 y 13,83).
TOBERA = ((13.35, .24, .64, .60), (13.83, .22, .447))   # entrada (s, h del eje, radio del fuselaje, radio) y salida (s, h, radio)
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
    # funda oscura bajo las aletas y, delante, la banda parda que asoma entre los dientes del forro y las aletas
    piel(S, [ring(-.03, r0 - .04, 45), ring(.45, rad(.45) - .045, 45), ring(1.0, rad(1.0) - .03, 45)], "boca", "tobera_funda")
    piel(S, [ring(-.02, r0 - .02, 45), ring(.24, rad(.24) - .012, 45)], "tobera", "tobera_banda")
    # aletas (fotos de detras y de cerca por la izquierda): 15 chapas pardas que se solapan, con la arista en medio y el final en pico hacia dentro;
    # bajo cada una sale otra mas estrecha que llega al borde de salida, y entre las dos queda un hueco triangular oscuro
    da = 2 * math.pi / PETALOS; c = (0, eje(.5)[0], eje(.5)[1])
    Q = lambda u, ang, r: (r * math.cos(ang), eje(u)[0], eje(u)[1] + r * math.sin(ang))
    for k in range(PETALOS):
        a = k * da + da / 2; g = .007 * (k % 2); w = da * .53                         # .53: se solapan un 6 % con las de al lado
        rr = lambda u: rad(u) + g
        base = [Q(.17, a - w, rr(.17)), Q(.17, a, rr(.17) + .022), Q(.17, a + w, rr(.17))]
        medio = [Q(.62, a - w * .98, rr(.62) + .012), Q(.55, a, rr(.55) + .046), Q(.62, a + w * .98, rr(.62) + .012)]
        fin = [Q(.80, a - w * .60, rr(.80) + .014), Q(.80, a + w * .60, rr(.80) + .014)]
        for q in ([base[0], base[1], medio[1], medio[0]], [base[1], base[2], medio[2], medio[1]]): cara(S, q, "petalo", c, "petalo%d" % k)
        cara(S, [medio[0], medio[1], fin[0]], "petalo", c, "petalo%d" % k); cara(S, [medio[1], medio[2], fin[1]], "petalo", c, "petalo%d" % k)
        # chapa de dentro, del hueco al borde de salida, con las dos esquinas adelantadas como dientes
        d0 = [Q(.60, a - w * .94, rad(.60) - .012), Q(.60, a, rad(.60) - .002), Q(.60, a + w * .94, rad(.60) - .012)]
        d1 = [Q(.97, a - w * .94, rad(.97)), Q(1.03, a - w * .45, rad(1.0) + .012), Q(.99, a, rad(1.0) + .012), Q(1.03, a + w * .45, rad(1.0) + .012), Q(.97, a + w * .94, rad(.97))]
        for q in ([d0[0], d0[1], d1[1], d1[0]], [d0[1], d1[2], d1[1]], [d0[1], d1[3], d1[2]], [d0[1], d0[2], d1[4], d1[3]]): cara(S, q, "petalo2", c, "petaloi%d" % k)
        # hueco triangular oscuro entre las dos chapas
        cara(S, [Q(.57, a, rad(.57) + .012), Q(.74, a - w * .36, rad(.74) + .012), Q(.74, a + w * .36, rad(.74) + .012)], "sierra", c, None)
    # por dentro: aro claro del borde de salida (de segmentos en las fotos), paredes oscuras y fondo
    piel(S, [ring(1.0, rad(1.0) + .004, PETALOS * 3), ring(.985, r1 * .90, PETALOS * 3)], "claro", "tobera_aro")
    piel(S, [ring(.985, r1 * .90, PETALOS * 3), ring(.25, r1 * .84, PETALOS * 3)], "boca", "tobera_dentro")
    f = ring(.25, r1 * .84, PETALOS * 3); c = (0,) + eje(.25)
    for a_, b_ in zip(f, f[1:] + f[:1]): cara(S, [a_, b_, c], "motor", (0, c[1] - .8, c[2]), "tobera_fondo")
    piel(S, [ring(.27, r1 * .55, 16), ring(.27, r1 * .47, 16)], "llama", "tobera_llama")          # estabilizador de llama, apenas visible

# Carenado de la raiz de la deriva (fotos de detras, desde arriba y de los dos cuartos traseros): zocalo redondeado a lo largo de toda la raiz,
# que se ensancha sobre todo hacia dentro (hasta x 1,17) y acaba en una cola corta detras del borde de salida, en s 14,12.
ZOCALO = [(1.50, .34), (1.495, .46), (1.465, .54), (1.39, .582), (1.30, .585), (1.235, .54), (1.20, .46), (1.165, .34)]
ZOCALO_S = [(11.7, .05, .30), (12.2, .35, .72), (12.7, .70, .92), (13.2, .95, 1), (13.6, 1, 1), (13.88, .92, .98), (13.98, .72, .86), (14.06, .45, .55), (14.12, .15, .20)]   # s, ancho y alto relativos
def carenado_deriva(S, sx):
    R = [[(sx * (1.455 + (x - 1.455) * w), s, .34 + (h - .34) * v) for x, h in ZOCALO] for s, w, v in ZOCALO_S]
    if sx < 0: R = [r[::-1] for r in R]
    piel(S, R, "gris", "carenado_der_%d" % sx, zona_fus("carder%d" % sx), bone=TAIL, cerrado=False)
    cara(S, R[-1], "gris", (sx * 1.45, 14.0, .37), None, TAIL)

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

# Ala: x, borde de ataque, borde de salida, altura de la cuerda y grueso. La raiz sigue recta desde la arista de la toma y tiene dos quiebros
# (x 1,72 y 2,02) antes del borde de ataque, a 33,8 grados; en x 2,28 empieza el flap de borde de ataque (planta de Lockheed y foto desde arriba,
# a menos de 5 cm una de otra). Borde de salida a -13,8 grados; punta en x 5,335 con la esquina de atras
# recortada (de s 11,15 a 11,66). El grueso, de las fotos de frente y de costado: 8 cm en la punta.
ALA = [(1.40, 7.65, 12.50, .19, .32), (1.55, 7.45, 12.46, .185, .32), (1.66, 7.27, 12.43, .182, .32), (1.72, 7.13, 12.42, .182, .315), (1.87, 7.50, 12.38, .187, .30), (2.02, 7.88, 12.35, .192, .285),
       (2.28, 8.02, 12.28, .20, .265), (2.6, 8.22, 12.21, .22, .24), (3.0, 8.47, 12.11, .245, .215), (4.0, 9.13, 11.90, .25, .155), (5.0, 9.80, 11.69, .245, .10), (5.16, 9.905, 11.655, .24, .09), (5.335, 10.02, 11.15, .235, .08)]
def ala(S, sx):
    E = [((sx * x, a, h), (sx * x, z, h), t) for x, a, z, h, t in ALA]
    plano(S, E, "ala", "ala_%d" % sx, (0, 0, 1), ALA_L if sx > 0 else ALA_R, kinds={1: "ala", -1: "ala_inf"})

# Estabilizador: la forma de Lockheed (bordes a 34 y -14,6 grados) cortada en los 6,65 m de envergadura que publica el F-35B;
# raiz dentro de su carena a h 0,195 (borde de salida de costado) y 5 grados de diedro (punta a h 0,39, medida de frente y de costado).
ESTAB = [(1.03, 12.32, 15.612, .195, .09), (1.9, 12.89, 15.39, .255, .09), (2.5, 13.31, 15.23, .30, .08), (3.325, 13.87, 15.01, .39, .055)]
def estabilizador(S, sx):
    E = [((sx * x, a, h), (sx * x, z, h), t) for x, a, z, h, t in ESTAB]
    plano(S, E, "ala", "estab_%d" % sx, (sx * -.07, 0, .998), ESTAB_L if sx > 0 else ESTAB_R, kinds={1: "ala", -1: "ala_inf"})

# Deriva: inclinada 20,35 grados hacia fuera, medida en siete fotos con la camara resuelta: raiz en x 1,46 a h 0,54 y punta en x 2,17 a h 2,45;
# borde de ataque de (11,69; 0,58) a (13,60; 2,45) y de salida de (13,90; 0,54) a (14,90; 2,45). En las vistas de Lockheed salia 15 cm mas
# alta y con la punta 11 cm mas ancha por la perspectiva. La raiz entra en el fuselaje hasta h 0,30.
CANT = math.radians(20.35)
def x_deriva(h): return 1.458 + (h - .536) * math.tan(CANT)
DERIVA = [(.30, 11.40, 13.78, .085), (1.0, 12.12, 14.145, .07), (2.0, 13.14, 14.665, .05), (2.45, 13.60, 14.90, .035)]       # h, borde de ataque, de salida, grueso
def deriva(S, sx):
    x = x_deriva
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

# ----------------------------------------------------------------------------- lomo: carenados y tomas sobre la piel
class Piel:
    """Altura de la piel ya construida (fuselaje y tomas, dibujos "fus...") en (x, s): rayo vertical desde arriba contra sus caras."""
    def __init__(self, S):
        self.T = {}
        for f in S.faces:
            if not (f.get("chart") or "").startswith(("fus", "toma")): continue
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

# Carenado del DAS de popa (fotos del 169164 "EO-DAS upper aft", del USS Wasp desde arriba y de costado): joroba de 3 cm entre s 6,19 y 6,67 y
# 0,30 m de ancho; en su cara de popa, la ventana del sensor. Delante de la ventana, una piramide pequena con la boca oscura hacia atras: su
# punta esta en s 6,52, h 1,26 (medida en cuatro fotos; en las vistas de Lockheed la joroba sale 22 cm mas adelante).
def das_popa(S, P):
    W, A, D = .15, .03, .22
    perfil = lambda s: liso((s - 5.97 - D) / .10) * (1 - liso((s - 6.30 - D) / .15))
    alto = lambda s, x: A * perfil(s) * max(0.0, 1 - abs(x / W) ** 4)
    ss = [v + D for v in (5.97, 6.0, 6.03, 6.07, 6.12, 6.18, 6.24, 6.30, 6.33, 6.375, 6.42, 6.45)]
    xs = [-.15, -.12, -.08, -.05, -.025, 0, .025, .05, .08, .12, .15]
    rejilla(S, P, ss, xs, alto, "gris", "das_popa", lambda s, x: "das" if 6.33 + D < s < 6.42 + D and abs(x) < .05 else None)
    cima = lambda x, s: P.h(x, s) + alto(s, x)
    F = [(x, 6.10 + D, cima(x, 6.10 + D) - .003) for x in (.09, -.09)]; T = [(x, 6.29 + D, cima(x, 6.29 + D) - .003) for x in (.08, -.08)]
    V = (0, 6.28 + D, cima(0, 6.28 + D) + .04); c = (0, 6.2 + D, cima(0, 6.2 + D) - .02)
    cara(S, [F[0], F[1], V], "gris", c, "das_popa"); cara(S, [F[1], T[1], V], "gris", c, "das_popa"); cara(S, [T[0], F[0], V], "gris", c, "das_popa")
    m = [sum(q) / 3 for q in zip(T[0], T[1], V)]; I = [tuple(m[k] + (q[k] - m[k]) * .8 for k in range(3)) for q in (T[0], T[1], V)]
    for a, b, ia, ib in ((T[0], T[1], I[0], I[1]), (T[1], V, I[1], I[2]), (V, T[0], I[2], I[0])): cara(S, [a, b, ib, ia], "gris", c, "das_popa")
    cara(S, I, "boca", c, "das_popa")                                              # boca oscura, de cara a popa

# Toma del hombro derecho (fotos desde arriba, de frente y de frente a la derecha): bulto suave con la boca hacia delante en s 5,62, junto a la
# arista, que se apaga hacia atras en s 7,1. Detras van dos rejillas oscuras pintadas. Altura aproximada, 6,5 cm.
def toma_hombro(S, P):
    fr = lambda x: 5.62 + max(0.0, -x - 1.44) * 1.1 + max(0.0, x + 1.40) * 1.2        # borde de la boca, sesgado
    def alto(s, x):
        u = liso((x + 1.60) / .06) * (1 - liso((x + 1.42) / .34)); return .065 * u * (1 - liso((s - 5.72) / .55))
    xs = [-1.60, -1.575, -1.55, -1.49, -1.42, -1.34, -1.26, -1.17, -1.08]; us = [0, .04, .10, .18, .27, .37, .48, .60, .72, .85, 1.0]
    G = []
    for u in us:
        fila = []
        for x in xs:
            sk = fr(x) + u * .62; fila.append(P.p(x, sk, alto(sk, x) - .005))
        G.append(fila)
    for A, B in zip(G, G[1:]):
        for k in range(len(xs) - 1):
            q = [A[k], A[k + 1], B[k + 1], B[k]]; m = [sum(c) / 4 for c in zip(*q)]
            if max(p[2] - P.h(p[0], p[1]) for p in q) < 0: continue                    # fuera del bulto no hace falta chapa
            for t in ([q[0], q[1], q[2]], [q[0], q[2], q[3]]): cara(S, t, "gris", (m[0], m[1], m[2] - .3), "toma_hombro")
    b = [P.p(p[0], p[1], -.02) for p in G[0]]                                        # boca, de cara a proa
    for k in range(len(xs) - 1): cara(S, [G[0][k], G[0][k + 1], b[k + 1], b[k]], "boca" if 0 < k < 5 else "gris", (xs[k], G[0][k][1] + .3, G[0][k][2] - .02), "toma_hombro_boca")

# Reflectores de radar (los llevan casi todos los F-35 en tiempo de paz): tres piezas con forma de lingote de 0,45 m, dos sobre los hombros (x 1,53,
# s 10,86, cima a h 0,56) y una bajo la panza, a la izquierda del eje (x 0,27, s 10,3). Posicion medida en cuatro fotos; ancho aproximado.
def lingote(S, base, nz, kind="reflector", L=.225, W=.085, A=.10, nom="lingote"):
    """Tronco de piramide alargado: base(x, s) da el punto de la piel; nz = +1 hacia arriba, -1 hacia abajo."""
    b = [base(x, s) for x, s in ((-W, -L), (W, -L), (W, L), (-W, L))]; t = [base(x, s) for x, s in ((-W * .55, -L * .55), (W * .55, -L * .55), (W * .55, L * .55), (-W * .55, L * .55))]
    b = [(p[0], p[1], p[2] - nz * .01) for p in b]; h = sum(p[2] for p in t) / 4 + nz * A; t = [(p[0], p[1], h) for p in t]
    c = tuple(sum(p[q] for p in b + t) / 8 for q in range(3)); cara(S, t, kind, c, nom)
    for k in range(4): cara(S, [b[k], b[(k + 1) % 4], t[(k + 1) % 4], t[k]], kind, c, nom)
def reflectores(S, P):
    for sx in (1, -1): lingote(S, lambda x, s: P.p(sx * 1.527 + x, 10.86 + s), 1)
    lingote(S, lambda x, s: (.27 + x, 10.30 + s, panza(10.30 + s, .27 + x)), -1, A=.085)

# Respiradero sobre el hombro izquierdo (vista en planta de Lockheed): bulto suave de s 11,35 a 12,3 entre x 0,78 y 1,22 con una rejilla
# hexagonal encima (s 11,82 a 12,15; va pintada). Su altura no se ve en ninguna vista: 2,5 cm, aproximada.
def respiradero(S, P):
    alto = lambda s, x: .025 * liso((s - 11.35) / .3) * (1 - liso((s - 12.05) / .25)) * max(0.0, 1 - abs((x - 1.0) / .22) ** 4)
    ss = [11.35, 11.45, 11.55, 11.65, 11.8, 11.95, 12.05, 12.15, 12.25, 12.3]; xs = [.78, .84, .9, .96, 1.0, 1.04, 1.1, 1.16, 1.22]
    rejilla(S, P, ss, xs, alto, "gris", "respiradero")

def lomo(S):
    P = Piel(S); das_popa(S, P); toma_hombro(S, P); reflectores(S, P); respiradero(S, P)

# ----------------------------------------------------------------------------- armas bajo las alas
# Configuracion elegida: bodegas cerradas (a ras: solo pintura) y, bajo cada ala, un AIM-9X en el soporte de fuera y dos GBU-12 en los
# del medio y de dentro (la carga externa documentada del F-35: dos AIM-9X y cuatro GBU-12). Posicion y forma de los soportes: foto del
# F-35B con los seis soportes y la gondola (Lockheed, vista desde abajo) y primer plano de un AIM-9X en su soporte de fuera.
# Datos publicados: AIM-9X 3,02 m de largo, 0,127 de diametro, aletas de cola de 0,447 y delanteras de 0,353 de envergadura;
# GBU-12 3,27 m de largo, cuerpo de 0,273 de diametro y alas de cola plegadas en 0,457 (18 pulgadas).
def ala_alto(x, s): return ala_bajo(x, s, -1)
def ala_bajo(x, s, lado=1):
    """Altura de la cara de abajo del ala en (x, s); con lado = -1, la de arriba."""
    x = abs(x)
    for r0, r1 in zip(ALA, ALA[1:]):
        if r0[0] <= x <= r1[0]: u = (x - r0[0]) / (r1[0] - r0[0]); break
    else: r0 = r1 = ALA[-1]; u = 0
    a, z, h, th = [p + (q - p) * u for p, q in zip(r0[1:], r1[1:])]
    f = max(0.0, min(1.0, (s - a) / (z - a)))
    for (f0, g0), (f1, g1) in zip(PERFIL, PERFIL[1:]):
        if f0 <= f <= f1: g = g0 + (g1 - g0) * (f - f0) / (f1 - f0); break
    return h - lado * g * th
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
        cant = 0.0; top0, top1, prof, bot0, bot1, W = le + .10, le + 1.30, .56, le - .33, le + 2.67, .10
    ez = (sx * math.sin(cant), 0, -math.cos(cant)); ey = (sx * math.cos(cant), 0, math.sin(cant))      # abajo (inclinado) y hacia fuera
    H0 = ala_bajo(x, min(max((bot0 + bot1) / 2, le), le + 3)) + .03              # referencia: la cara de abajo del ala a mitad del soporte
    def P(s, d, w):
        # la raiz (d <= 0, dentro del ala) sigue la forma del ala; lo de abajo es recto y paralelo al avion, como en los soportes reales
        h0 = ala_bajo(x, min(max(s, le), le + 3)) + .03 if d <= 0 else H0; return (sx * x + ez[0] * d + ey[0] * w, s, h0 + ez[2] * d + ey[2] * w)
    def anillo_s(d, s0, s1, w, c=.14):                                             # seccion horizontal: lados rectos y puntas en cuna
        return [P(s0, d, 0), P(s0 + c, d, w), P(s1 - c, d, w), P(s1, d, 0), P(s1 - c, d, -w), P(s0 + c, d, -w)]
    gira = (lambda R: [r[::-1] for r in R]) if sx < 0 else (lambda R: R)          # que las normales miren hacia fuera en los dos lados
    zona = lambda n, m: nom + ("_a" if n[0] > .4 else "_b" if n[0] < -.4 else "_c" if n[1] > 0 else "_d")      # cada costado en su dibujo: juntos, la pintura de uno pisaba la del otro
    R = gira([anillo_s(-.05, top0, top1, W)] + ([anillo_s(prof - .17, bot0 + .03, bot1 - .05, W)] if tipo != "fuera" else []) + [anillo_s(prof - .06, bot0 + .04, bot1 - .02, W), anillo_s(prof, bot0 + .08, bot1 - .06, W * .8)])
    piel(S, R, "soporte", nom, zona, bone=bone)
    b = R[-1]; cara(S, b, "rack" if tipo != "fuera" else "soporte", P((bot0 + bot1) / 2, prof - .3, 0), nom + "_e", bone)
    if tipo == "fuera":
        # Lanzador LAU-151 con su adaptador: una caja oscura casi tan larga como el misil (del buscador a las aletas de cola), un poco mas
        # ancha que la pala, con la punta delantera en cuna. 13 cm de hondo (en el primer plano, 0,9 veces el diametro del misil).
        n0 = le - 1.09; r0, r1 = n0 + .12, n0 + 2.62; ex = (0, 1, 0)
        caja = gira([anillo_s(prof - .01, r0, r1, .075, .10), anillo_s(prof + .10, r0 + .03, r1 - .01, .075, .10), anillo_s(prof + .13, r0 + .10, r1 - .04, .055, .10)])
        piel(S, caja, "rail", nom, lambda n, m: zona(n, m) + "r", bone=bone)
        cara(S, caja[-1], "rail", P((r0 + r1) / 2, prof - .3, 0), nom + "_f", bone); cara(S, caja[0], "rail", P((r0 + r1) / 2, prof + .4, 0), nom + "_g", bone)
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
    E = fuselaje(S); aristas(E); tomas(S, E); lomo(S); joroba(S); eots(S); carenas(S); tobera(S)
    for sx in (1, -1): ala(S, sx); estabilizador(S, sx); deriva(S, sx); carena_tren(S, sx); carenado_deriva(S, sx)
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
           "cristal": (118, 104, 74), "tobera": (92, 80, 71), "petalo2": (124, 117, 110), "boca": (40, 38, 37), "petalo": (104, 98, 93), "claro": (168, 164, 155), "llama": (46, 44, 43),
           "sierra": (36, 36, 37), "reflector": (84, 88, 93), "eots": (128, 146, 164), "eots_marco": (96, 97, 98), "eots_fondo": (62, 72, 88), "marco": (92, 96, 97), "marco_canto": (70, 72, 75), "das": (40, 44, 58), "toma_dentro": (96, 100, 101),
           "conducto_fondo": (30, 31, 33), "soporte": (128, 132, 133), "rack": (82, 85, 87), "rail": (60, 62, 64), "misil": (196, 198, 196),
           "bomba": (104, 110, 88), "cupula": (40, 60, 75), "banda_amarilla": (206, 170, 48), "banda_marron": (122, 84, 52)}
COLOURS.update({k + "_top": v for k, v in list(COLOURS.items())})
PLAIN, GRIME = set(COLOURS), 0.3

JUNTAS_COSTADO = [
    [(13.77, 2.59), (14.42, 2.59)], [(14.44, 2.59), (14.83, 2.59), (14.84, 2.56)], [(14.43, 2.58), (13.38, 0.51)],
    [(5.97, 1.14), (5.86, 1.09), (5.79, 0.98), (5.75, 0.96)], [(6.69, 1.13), (6.79, 1.07)], [(7.98, 1.04), (7.89, 0.98)],
    [(5.49, 1), (5.09, 1), (4.8, 0.92), (4.53, 0.92), (4.39, 0.96)], [(5.51, 0.99), (5.61, 0.99)], [(5.63, 0.98), (5.73, 0.98)],
    [(9.82, 0.86), (9.72, 0.77), (9.8, 0.68)], [(10.08, 0.85), (10.17, 0.75), (10.17, 0.73), (10.1, 0.66)], 
    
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
         puerta(.80, 1.36, 5.75, 9.40, 4, .07, 1.09) + puerta(-1.36, -.80, 5.75, 9.40, 4, .07, -1.09) +   # bodegas (dos puertas cada una), sobre los dos bultos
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

# Bandas del revestimiento (cinta que tapa las juntas de los paneles grandes): algo mas oscuras que la chapa y con los bordes en zigzag. Las del
# lomo, medidas sobre la piel ya corregida en tres fotos que coinciden a menos de 8 cm: de lado a lado en s 9,17, 9,69, 10,32, 10,87 y 11,33, y a lo
# largo en x 0,63 y 1,41. Las del morro y las de los bordes de los planos son aproximadas.
def revestimiento(Lz):
    Z, ZI = (0, 0, -1), (0, 0, 1); O, C = .885, 1.085
    def zz(a, b, n, alto):                                                          # linea en zigzag centrada en a-b
        P = sierra(a, b, n, alto); L = math.dist(a, b); nx, ny = -(b[1] - a[1]) / L, (b[0] - a[0]) / L; return [(x - nx * alto / 2, y - ny * alto / 2) for x, y in P]
    def banda(T, ancho, eje=Z, k=O, borde=True):
        Lz.linea([(x, s, 0) for x, s in T], eje, None, ancho, k=k)
        if borde: Lz.linea([(x, s - ancho / 2, 0) for x, s in T], eje, None, .012, k=1.2); Lz.linea([(x, s + ancho / 2, 0) for x, s in T], eje, None, .012, k=1.2)
    for s0 in (9.17, 11.33): banda(zz((-1.43, s0), (1.43, s0), 7, .10), .13)
    for s0 in (9.69, 10.87): banda([(-1.40, s0), (1.40, s0)], .055, borde=False)
    banda(zz((-1.40, 10.32), (1.40, 10.32), 7, .05), .055, borde=False); banda(zz((-.62, 12.91), (.62, 12.91), 4, .09), .11)
    for sx in (1, -1):
        for T, w in (([(.63, 9.22), (.63, 11.28)], .07), ([(1.41, 9.17), (1.41, 11.30)], .08), ([(.63, 11.38), (.64, 12.86)], .05),
                     ([(.93, 7.43), (1.66, 7.42)], .09), ([(.92, 7.92), (1.68, 7.92)], .09), ([(.925, 7.43), (.925, 7.92)], .03), ([(1.67, 7.43), (1.69, 7.92)], .03)): banda([(sx * x, s) for x, s in T], w, borde=False)
        # morro: banda en sierra que baja del marco a la arista, y anillo del radomo
        Lz.linea([(0, s, h) for s, h in ((2.52, .50), (2.45, .43), (2.52, .36), (2.45, .29), (2.52, .22), (2.47, .13))], (-sx, 0, 0), None, .13, solo="fus", k=O)
        Lz.linea([(0, 1.52, h) for h in (.44, .30, .16, .06)], (-sx, 0, 0), None, .05, solo="fus", k=1.12)
        # ala y estabilizador: bordes de ataque y de salida mas claros, por arriba y por abajo
        for e in (Z, ZI):
            for A, B, solo in (([(x, borde_ataque(x) + .02) for x in (2.35, 3.0, 4.0, 5.0, 5.30)], [(x, borde_ataque(x) + .24) for x in (5.30, 5.0, 4.0, 3.0, 2.35)], "ala"),
                               ([(2.1, 12.29), (3.0, 12.10), (4.0, 11.88), (5.12, 11.64)], [(5.12, 11.45), (4.0, 11.69), (3.0, 11.91), (2.1, 12.10)], "ala"),
                               ([(1.95, 12.94), (2.5, 13.33), (3.30, 13.87)], [(3.30, 14.03), (2.5, 13.50), (1.95, 13.12)], "estab"),
                               ([(1.2, 15.54), (1.9, 15.37), (2.5, 15.21), (3.30, 15.0)], [(3.30, 14.86), (2.5, 15.06), (1.9, 15.21), (1.2, 15.38)], "estab")):
                Lz.poligono([(sx * x, s, .2) for x, s in A + B], e, tuple(int(v * C) for v in G1), solo=solo)
        # deriva, por las dos caras: borde de ataque claro y doble junta del timon
        for cara_ in (1, -1):
            e = Lz.en_deriva(sx, 13, 1)[1]; e = tuple(cara_ * v for v in e); P = lambda s, h: Lz.en_deriva(sx, s, h)[0]
            Lz.poligono([P(s, h) for s, h in ((11.86, .72), (13.56, 2.40), (13.70, 2.40), (12.00, .72))], e, tuple(int(v * C) for v in G1), solo="deriva_%d_" % sx)
            for ds, w, k in ((0, .10, O), (-.055, .014, 1.2), (.055, .014, 1.2)): Lz.linea([P(13.45 + ds, .66), P(14.40 + ds, 2.40)], e, None, w, solo="deriva_%d_" % sx, k=k)
    # rejillas oscuras detras de la toma del hombro derecho
    # (situadas en la foto desde arriba: x 1,265 a 1,537 y 1,353 a 1,53). Van a rayas para que pasen de un dibujo de textura a otro sin corte.
    for x0, x1, a, b in ((-1.537, -1.265, 6.565, 6.925), (-1.53, -1.353, 6.20, 6.47)):
        n = round((b - a) / .03)
        for k in range(n + 1): Lz.linea([(x0, a + (b - a) * k / n, 0), (x1, a + (b - a) * k / n, 0)], Z, (62, 62, 61), .034, solo=("fus", "toma"))
        for k in range(1, int((b - a) / .05)): Lz.linea([(x0 + .02, a + .05 * k, 0), (x1 - .02, a + .05 * k, 0)], Z, (44, 44, 44), .018, solo=("fus", "toma"))

# Cabina pintada punto a punto sobre la piel: junta y marco (del mismo gris que el fuselaje, a ras), cristal ahumado violeta con su sello oscuro y, a
# traves de el, el arco, el salpicadero, el piloto y el asiento, calculados con un rayo desde cada punto del cristal hacia dentro. El juego no
# dibuja cristales transparentes en las unidades, asi que lo de dentro es dibujo: se ve bien desde arriba y desde los lados y no cambia al girar.
# Posiciones de costado: arco en s 2,83, casco en (3,34; 1,13), respaldo de 3,55 a 4,0 (foto en vuelo). El color del casco y del traje es aproximado.
def cabina_pintada(Lz):
    import numpy as np
    K = Lz.K; bs = np.array(BOVEDA); jm = np.array([(1.70, 0, .60)] + JUNTA_M); L = np.array([-.30, -.40, .86]); L /= np.linalg.norm(L)
    def dentro(P, d):
        """Color de lo que ve el rayo que entra por P con direccion d."""
        col = np.full(P.shape, 30.0); col[:] = (30, 30, 33); best = np.full(len(P), 9.0)
        def pinta(t, ok, n, c):
            m = ok & (t > .005) & (t < best); best[m] = t[m]; sh = .50 + .50 * np.clip((n[m] * L).sum(1), 0, 1); col[m] = np.asarray(c(P[m] + d[m] * t[m, None]) if callable(c) else np.broadcast_to(c, (m.sum(), 3))) * sh[:, None]
        def elip(c, r, color):
            c, r = np.array(c), np.array(r); o = (P - c) / r; q = d / r; a = (q * q).sum(1); b = (o * q).sum(1); cc = (o * o).sum(1) - 1; D = b * b - a * cc; t = (-b - np.sqrt(np.maximum(D, 0))) / a
            n = (o + q * t[:, None]) / r; n /= np.linalg.norm(n, axis=1)[:, None] + 1e-9; pinta(t, D > 0, n, color)
        def caja(c, r, color):
            c, r = np.array(c), np.array(r); q = np.where(np.abs(d) < 1e-6, 1e-6, d); t0, t1 = (c - r - P) / q, (c + r - P) / q; a, b = np.minimum(t0, t1), np.maximum(t0, t1); te, ts = a.max(1), b.min(1)
            n = np.zeros(P.shape); k = a.argmax(1); n[np.arange(len(P)), k] = -np.sign(q[np.arange(len(P)), k]); pinta(te, te < ts, n, color)
        for sx in (1, -1): caja((sx * .42, 3.05, .40), (.13, .85, .20), (66, 66, 68))                    # consolas
        caja((0, 3.15, .20), (.30, .9, .05), (34, 34, 36))                                              # suelo
        elip((0, 2.50, .62), (.42, .42, .27), (38, 38, 40)); caja((0, 2.80, .70), (.30, .03, .13), lambda q: np.where((np.abs(q[:, :1]) < .26) & (np.abs(q[:, 2:] - .72) < .09), (40, 66, 74), (30, 30, 32)))   # salpicadero y pantalla
        caja((0, 3.78, .80), (.23, .14, .42), (58, 57, 52)); caja((0, 3.72, 1.17), (.16, .12, .10), (70, 72, 58))             # asiento y reposacabezas
        caja((0, 4.10, .70), (.60, .12, .42), (72, 74, 76))                                             # mamparo
        elip((0, 3.44, .80), (.22, .16, .30), (90, 104, 82))                                           # piloto: torso
        for sx in (1, -1): elip((sx * .25, 3.40, .82), (.065, .09, .19), (86, 100, 78)); elip((sx * .27, 3.20, .67), (.05, .20, .055), (86, 100, 78)); elip((sx * .13, 3.08, .56), (.08, .32, .085), (80, 94, 74))   # brazos y piernas
        elip((0, 3.34, 1.115), (.135, .15, .15), lambda q: np.where((q[:, 1:2] < 3.29) & (np.abs(q[:, 2:] - 1.10) < .075), (30, 27, 36), (112, 120, 108)))        # casco y visera
        return col
    duena = Image.new("I", Lz.lona.size, 0); Du = ImageDraw.Draw(duena)                                  # de que cara es cada pixel, para no manchar las vecinas
    nc = {}; fondo = Lz.lona.copy()
    for i, c in enumerate(Lz.charts):
        for j, f in enumerate(c["faces"]): nc[i, j] = len(nc) + 1; Du.polygon([tuple(Lz.px(i, (p[0] / M, (p[1] - MORRO) / M, (p[2] - Z0) / M))) for p in f["pts"]], fill=nc[i, j])
    duena = np.asarray(duena)
    for i, c in enumerate(Lz.charts):
        if not str(c["key"]).startswith("fus_cab"): continue
        for j, f in enumerate(c["faces"]):
            P3 = np.array([(p[0] / M, (p[1] - MORRO) / M, (p[2] - Z0) / M) for p in f["pts"]]); px = np.array([Lz.px(i, p) for p in P3])
            A = np.c_[px, np.ones(len(px))]; aff, *_ = np.linalg.lstsq(A, P3, rcond=None)                       # del dibujo a la piel (cara plana)
            x0, y0 = np.maximum(np.floor(px.min(0)).astype(int) - 9, 0); x1, y1 = np.minimum(np.ceil(px.max(0)).astype(int) + 10, Lz.lona.size); m = Image.new("L", (int(x1 - x0), int(y1 - y0)), 0)
            q = [tuple(v) for v in px - (x0, y0)]; Dm = ImageDraw.Draw(m); Dm.polygon(q, fill=255); Dm.line(q + q[:2], fill=255, width=13, joint="curve"); u = duena[y0:y1, x0:x1]; yy, xx = np.nonzero((np.asarray(m) > 0) & ((u == 0) | (u == nc[i, j])))
            if not len(xx): continue
            P = np.c_[xx + x0, yy + y0, np.ones(len(xx))] @ aff; x, s, h = np.abs(P[:, 0]), P[:, 1], P[:, 2]
            a, t, z = (np.interp(s, bs[:, 0], bs[:, k]) for k in (1, 2, 3)); jx, jh = np.interp(s, jm[:, 0], jm[:, 1]), np.interp(s, jm[:, 0], jm[:, 2])
            sj = np.interp(h, (.665, 1.14, 1.33), (3.91, 4.17, 4.42)); sg_ = np.interp(h, (.80, 1.35), (3.86, 4.22))
            dj = np.minimum((sj - s) * .85, np.where(s < 2.0, jx - x, np.where(s < 3.91, h - jh, 9)))             # distancia a la junta del marco (+ dentro)
            dj = np.where(s < 1.70, s - 1.70, np.where(s < 1.80, np.minimum(dj, (s - 1.70) * .5 + .0), dj))
            dg = np.minimum((sg_ - s) * .85, np.where(s < 2.02, np.minimum(h - np.interp(x, (0, .19), (.688, .658)), s - 1.82), np.where(s < 2.25, a - x, h - z)))    # distancia al borde del cristal
            col = np.asarray(fondo.crop((int(x0), int(y0), int(x1), int(y1)))).astype(np.float32)[yy, xx]; M_ = dj > 0
            col[M_] *= 1.03; col[np.abs(dj) < .007] = (62, 62, 62); V = dg > 0
            if V.any():
                xv, sv, hv = P[V, 0], s[V], h[V]; aa, tt, zz = np.maximum(a[V], .05), t[V], z[V]; dt = np.interp(sv + .05, bs[:, 0], bs[:, 2]) - np.interp(sv - .05, bs[:, 0], bs[:, 2])
                N = np.c_[xv / aa ** 2, -dt / .1 * (hv - zz) / (tt - zz + .02) ** 2, (hv - zz + .02) / (tt - zz + .02) ** 2]; N /= np.linalg.norm(N, axis=1)[:, None]
                e = N + (0, 0, .55); e /= np.linalg.norm(e, axis=1)[:, None]; D = dentro(P[V], -e) * (.86, .78, .90)
                D = np.where((np.abs(sv - 2.83) < .05)[:, None], (62, 60, 66), D)                              # arco del parabrisas
                fr = .10 + .16 * np.clip(1 - (N * (0, 0, 1)).sum(1), 0, 1); D = D * (1 - fr[:, None]) + np.array((116, 112, 132)) * fr[:, None]       # reflejo del cielo
                br = np.exp(-((N @ np.array([.50, -.18, .85]) - 1) / .012) ** 2)[:, None]; D = D * (1 - .38 * br) + 205 * .38 * br                    # brillo a lo largo
                D[dg[V] < .016] = (44, 43, 45); col[V] = D
            Lz.lona.paste(Image.fromarray(pega_puntos(np.asarray(Lz.lona.crop((int(x0), int(y0), int(x1), int(y1)))), yy, xx, col)), (int(x0), int(y0)))
def pega_puntos(a, y, x, col):
    import numpy as np
    a = a.copy(); a[y, x] = np.clip(col, 0, 255); return a

def extra(img, d, charts, density, to_px):
    """Pintura a tres veces el tamano y reducida: color base, juntas, puertas, marcas, letreros, ventanas, luces y suciedad."""
    import numpy as np
    from PIL import ImageFilter
    K = 3; W, H = img.size; rng = np.random.default_rng(11)
    # --- color base, cara a cara (sin las juntas de barco del pintor comun) y moteado suave del revestimiento
    base = Image.new("RGB", img.size, G1); B = ImageDraw.Draw(base); L = sg.norm((-.30, -.40, .86))
    for c in charts:
        for f in c["faces"]:
            col = COLOURS.get(f["kind"], G1); v = .965 + .035 * sg.dot(f["n"], L)
            if sum(p[1] for p in f["pts"]) / len(f["pts"]) < MORRO + 1.5 * M and f["kind"] == "gris": v *= .88     # radomo
            B.polygon([to_px(c, p) for p in f["pts"]], fill=tuple(int(min(255, k * v)) for k in col))
    A = np.asarray(base).astype(np.float32); g = np.zeros(A.shape[:2], np.float32)
    for n, p in ((24, .012), (90, .016), (360, .014)): g += p * (np.asarray(Image.fromarray(rng.random((n, n)).astype(np.float32)).resize(img.size, Image.BICUBIC)) * 2 - 1)
    lona = Image.fromarray(np.clip(A * (1 + g[..., None]), 0, 255).astype(np.uint8)).resize((W * K, H * K), Image.NEAREST)
    Lz = Lienzo(lona, charts, density, to_px, K)
    oscuro = lambda col, k=JUNTA: tuple(int(v * k) for v in col)
    # --- juntas: costado y planta de Lockheed, panza aproximada, charnelas de las alas
    for sx in (1, -1):
        for t in JUNTAS_COSTADO:
            if max(h for s, h in t) > 2.55: continue                                # borde de la punta de la deriva
            Lz.linea([(0, s, h) for s, h in t], (-sx, 0, 0), None, .02)
    # (las juntas del marco de la cabina las pone cabina_pintada)
    for t in JUNTAS_PLANTA: Lz.linea([(x, s, 0) for s, x in t], (0, 0, -1), None, .02)
    revestimiento(Lz)
    for t in PANZA: Lz.linea([(x, s, 0) for x, s in t], (0, 0, 1), None, .02)
    for t in bisagras():
        for e in ((0, 0, -1), (0, 0, 1)): Lz.linea([(x, s, .2) for x, s in t], e, None, .02)
    # --- ventanas del DAS (de frente arriba y de los costados bajos) y del EOTS
    Lz.poligono([(-.05, 1.50, 0), (.05, 1.50, 0), (.06, 1.62, 0), (-.06, 1.62, 0)], (0, 0, -1), COLOURS["das"])
    for sx in (1, -1): Lz.poligono([(0, 2.14, -.14), (0, 2.38, -.14), (0, 2.42, -.03), (0, 2.18, -.03)], (-sx, 0, 0), COLOURS["das"], solo="fus")
    cabina_pintada(Lz)
    # --- marcas: ARMADA y numeral en el morro, escarapelas, bandera y numeral en las derivas, matricula
    for sx in (1, -1):
        e = (-sx, 0, 0)
        Lz.texto("ARMADA", [(0, 2.50, .03), (0, 3.80, .03), (0, 3.80, -.17), (0, 2.50, -.17)], e, FS36375, solo="fus")
        Lz.texto("01-901", [(0, 2.77, -.205), (0, 3.53, -.205), (0, 3.53, -.335), (0, 2.77, -.335)], e, FS36375, solo="fus")
        Lz.escarapela((0, 5.95, -.165), .34, e, plano="sh", solo="toma")
        Lz.escarapela((sx * 3.9, 10.25, 0), .34, (0, 0, -1), plano="xs")       # 0,68 m (antes 0,84)
        Lz.escarapela((sx * 3.35, 10.55, 0), .31, (0, 0, 1), plano="xs")       # 0,62 m (antes 0,76)
        Lz.bandera(sx, 14.08, 2.22, .40, .27)
        Lz.texto("01-901", [(13.20, 1.96), (14.20, 1.96), (14.20, 1.70), (13.20, 1.70)], None, FS36375, deriva=sx)   # encima de la tira de formacion
        Lz.texto("VA.2-1", [(0, 12.95, .16), (0, 13.70, .16), (0, 13.70, .02), (0, 12.95, .02)], e, FS36375, solo="carena")
        # --- letreros (en ingles): rescate, peligro en la toma, puerta del ventilador
        if sx > 0: Lz.texto("RESCUE", [(0, 3.26, .41), (0, 3.80, .41), (0, 3.80, .30), (0, 3.26, .30)], e, FS36375, solo="fus")
        Lz.linea([(0, 4.50, .07), (0, 5.42, -.14), (0, 4.90, -.44)], e, FS36375, .06, solo="toma")                         # cheurón de peligro de la toma (Lockheed)
        Lz.texto("DANGER", [(0, 4.66, -.10), (0, 5.14, -.10), (0, 5.14, -.21), (0, 4.66, -.21)], e, FS36375, solo="toma")
        xi, xo, s0, s1 = sx * .40, sx * .53, 4.70, 5.95                                                     # junto a la puerta del ventilador, por arriba
        Lz.texto("DANGER FAN INTAKE", [(xi, s0, 0), (xi, s1, 0), (xo, s1, 0), (xo, s0, 0)] if sx > 0 else [(xi, s1, 0), (xi, s0, 0), (xo, s0, 0), (xo, s1, 0)], (0, 0, -1), FS36375)
        # --- luces: formacion (tiras claras), navegacion (roja a la izquierda, verde a la derecha) y anticolision
        Lz.linea([(0, 4.76, .02), (0, 5.57, .02)], e, (196, 204, 160), .035, solo="toma")
        Lz.linea([(sx * 3.02, 9.41, 0), (sx * 3.67, 9.87, 0)], (0, 0, -1), (196, 204, 160), .05)
        Lz.linea_deriva(sx, [(12.60, 1.05), (13.14, 1.64)], (196, 204, 160), .05)
        luz = (176, 52, 46) if sx > 0 else (60, 156, 84)
        for ee in ((0, 0, -1), (0, 0, 1)): Lz.poligono([(sx * 5.22, 10.42, 0), (sx * 5.33, 10.42, 0), (sx * 5.33, 10.72, 0), (sx * 5.22, 10.72, 0)], ee, luz)
        # --- escape de la IPP (solo a la izquierda): boca oscura con su rejilla
        if sx > 0:                                                                    # medido desde detras y desde abajo: centro en x 1,11, s 12,03, h -0,33
            Lz.poligono([(1.03, 11.80, 0), (1.17, 11.80, 0), (1.26, 11.98, 0), (1.17, 12.22, 0), (1.03, 12.22, 0), (.95, 11.98, 0)], (0, 0, 1), (90, 88, 85))
            Lz.elipse((1.105, 12.0, 0), .13, .20, (0, 0, 1), (42, 33, 29), plano="xs")
        else:                                                                         # recuadro de aviso, a la derecha de la tobera (foto de detras)
            b = [(-.31, 12.22, 0), (-.31, 12.78, 0), (-.575, 12.78, 0), (-.575, 12.22, 0)]; Lz.linea(b + b[:1], (0, 0, 1), FS36375, .014)
            Lz.texto("BEWARE", [(-.33, 12.27, 0), (-.33, 12.73, 0), (-.435, 12.73, 0), (-.435, 12.27, 0)], (0, 0, 1), FS36375)
            Lz.texto("OF BLAST", [(-.45, 12.27, 0), (-.45, 12.73, 0), (-.555, 12.73, 0), (-.555, 12.27, 0)], (0, 0, 1), FS36375)
    Lz.elipse((0, 10.78, 0), .06, .06, (0, 0, 1), (200, 200, 196), plano="xs")                                # luz anticolision de abajo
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
        # solo las piezas de ese nombre; sin nombre, todas menos las armas y sus soportes, que no tapan las juntas ni las marcas
        sel &= np.array([str(self.charts[c]["key"]).startswith(solo) if solo else not str(self.charts[c]["key"]).startswith(("soporte", "aim9x", "gbu12")) for c in self.C])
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
    def linea(self, P, eje, col, ancho, solo=None, k=None):
        Q3, C = self.piel(self.denso(P), eje, solo=solo)
        w = max(1, int(round(ancho * self.u))); n = len(C); a = 0
        while a < n:                                                                    # tramo a tramo, segun el dibujo de textura que toca
            b = a + 1
            while b < n and C[b] == C[a]: b += 1
            if C[a] >= 0:
                a0, b0 = a, b                                                           # cuatro puntos mas por cada lado, para llegar al borde del dibujo (pega recorta)
                while a0 > 0 and a - a0 < 4 and C[a0 - 1] >= 0: a0 -= 1
                while b0 < n and b0 - b < 4 and C[b0] >= 0: b0 += 1
                i = int(C[a]); pts = [self.px(i, p) for p in Q3[a0:b0]]; c = col or sorted((self.tono(self.px(i, Q3[a + (b - a) * q // 9]), k) for q in range(9)), key=sum)[4]   # tono del medio de nueve puntos
                if len(pts) > 1:
                    x0, y0 = (int(min(p[q] for p in pts)) - w - 1 for q in (0, 1)); x1, y1 = (int(max(p[q] for p in pts)) + w + 2 for q in (0, 1))
                    m = Image.new("L", (x1 - x0, y1 - y0), 0); ImageDraw.Draw(m).line([(p[0] - x0, p[1] - y0) for p in pts], fill=255, width=w, joint="curve"); self.pega(i, m, x0, y0, c)
            a = b
    def tono(self, q, k=None):
        x, y = int(q[0]), int(q[1]); x = min(max(x, 0), self.lona.width - 1); y = min(max(y, 0), self.lona.height - 1)
        return tuple(int(v * (k or JUNTA)) for v in self.lona.getpixel((x, y)))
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
        x = x_deriva(h); return (sx * x, s, h), (-sx * math.cos(CANT), 0, math.sin(CANT))
    def bandera(self, sx, s, h, ancho, alto):
        e = self.en_deriva(sx, s, h)[1]; P = lambda a, b: self.en_deriva(sx, a, b)[0]
        for h0, h1, col in ((h + alto / 2, h + alto / 4, ROJO), (h + alto / 4, h - alto / 4, AMARILLO), (h - alto / 4, h - alto / 2, ROJO)):
            self.poligono([P(s - ancho / 2, h0), P(s + ancho / 2, h0), P(s + ancho / 2, h1), P(s - ancho / 2, h1)], e, col)
    def linea_deriva(self, sx, T, col, ancho, k=None):
        e = self.en_deriva(sx, *T[0])[1]; self.linea([self.en_deriva(sx, s, h)[0] for s, h in T], e, col, ancho, k=k)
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
