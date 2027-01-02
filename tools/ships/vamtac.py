"""VAMTAC ST5 con lanzador de misiles contracarro Spike LR (Ejercito de Tierra), para tools/shipgen.py.

Modelo nuevo, hecho de cero: sustituye la malla del Centauro de la plantilla y conserva su esqueleto y sus animaciones (es el esqueleto de los
  vehiculos de ruedas del juego, el unico que trae un hueso para hacer girar cada eje).
Todo se da en metros: x (+ = izquierda del vehiculo), d = distancia al primer eje (negativo hacia el frente) y h = altura sobre el suelo.
  El lanzador va en sus ejes: lx (a la izquierda del mastil), lu (hacia la boca) y h.

Escala: 38,93 unidades por metro. Con ella los dos ejes (a 3,55 m) caen sobre la primera y la ultima rueda del esqueleto, que las hacen girar.
  CustomArt.xml reduce la unidad (Scale .0938) para que quede a la escala de los demas vehiculos.
Medidas: nueve fotos de VAMTAC ST5 resueltas a la vez (error medio de 1 a 2 cm; en el morro, hasta 10). La escala es la batalla publicada, 3,55 m.
Lanzador: en las fotos va montado a la derecha del aro del techo; aqui va en el borde de atras del aro, que es donde el esqueleto tiene el eje de
  giro. Tubo, tapas, mastil y visor, medidos en la foto de la BRIPAC; lo ancho del visor sale de una sola foto mas y es aproximado.
Pintura: verde liso, distintivo y rotulo de la Brigada «Guadarrama» XII y rotulos del VAMTAC Spike de la foto. La bandera de la antena es la que
  llevan los demas vehiculos del mod; la pegatina del morro si sale en las fotos."""
import math, random
from PIL import Image, ImageDraw
import shipgen as sg
from centauro import LETRAS
from pizarro import bandera_pinta

M, BAT, RC = 38.93, 3.55, .455                            # unidades por metro, batalla y altura del centro de las ruedas
XC, Y1, Z0 = 0.0, -69.1, 20.5 - RC * 38.93
BODY, TURRET = "tank_bone_body", "tank_bone_turret"
H_RUEDA = ("tank_bone_Fwheel", "tank_bone_MBwheel")
def Q(x, d, h): return (XC + x * M, Y1 + d * M, Z0 + h * M)
def m3(p): return ((p[0] - XC) / M, (p[1] - Y1) / M, (p[2] - Z0) / M)
HUESO = [BODY]
def cara(s, P, kind, c, chart=None):
    """Poligono plano en metros. c: punto interior, para orientar la cara hacia fuera."""
    P = [Q(*p) for p in P]; L = []
    for p in P:
        if not L or math.dist(p, L[-1]) > 1e-3: L.append(p)
    if len(L) > 2 and math.dist(L[0], L[-1]) < 1e-3: L.pop()
    if len(L) < 3: return
    n = sg.cross(sg.sub(L[1], L[0]), sg.sub(L[2], L[0]))
    if sg.dot(n, n) < 1e-9: return
    s.face(L, kind, Q(*c), chart=chart); s.faces[-1]["bone_name"] = HUESO[0]
def med(P): return tuple(sum(p[i] for p in P) / len(P) for i in range(3))
def cuad(s, A, B, C, D, kind, c, chart=None):
    """Cuatro puntos: una cara si son coplanarios y dos triangulos si no."""
    n = sg.cross(sg.sub(B, A), sg.sub(C, A)); l = math.sqrt(sg.dot(n, n))
    if l > 1e-9 and abs(sg.dot(sg.sub(D, A), n)) / l > .004: cara(s, [A, B, C], kind, c, chart); cara(s, [A, C, D], kind, c, chart)
    else: cara(s, [A, B, C, D], kind, c, chart)
def extr(s, prof, x0, x1, kind, lado=None, kinds=None, charts=None, f=None):
    """Perfil convexo (d, h) extruido a lo ancho. lado: tipo de las tapas; kinds y charts: por cara. f: cambio de coordenadas."""
    f = f or (lambda *p: p); n = len(prof); c = f((x0 + x1) / 2, sum(p[0] for p in prof) / n, sum(p[1] for p in prof) / n)
    for i in range(n):
        k = (kinds or {}).get(i, kind)
        if k: a, b = prof[i], prof[(i + 1) % n]; cara(s, [f(x0, *a), f(x1, *a), f(x1, *b), f(x0, *b)], k, c, (charts or {}).get(i))
    for x in (x0, x1):
        k = "l%d" % (x > (x0 + x1) / 2); q = (kinds or {}).get(k, lado if lado is not None else kind)
        if q: cara(s, [f(x, *p) for p in prof], q, c, (charts or {}).get(k))
def caja(s, x0, x1, d0, d1, h0, h1, kind, f=None, **k): extr(s, [(d0, h0), (d1, h0), (d1, h1), (d0, h1)], x0, x1, kind, f=f, **k)      # caras: 0 abajo, 1 atras, 2 arriba, 3 delante
def prisma(s, P, e, kind, canto=None, chart=None, fondo=False):
    """Placa: poligono plano P y grueso e (vector hacia dentro)."""
    R = [sg.add(p, e) for p in P]; c = med(P + R); cara(s, P, kind, c, chart); fondo and cara(s, R, fondo if isinstance(fondo, str) else "bajo", c)
    for a, b, a1, b1 in zip(P, P[1:] + P[:1], R, R[1:] + R[:1]): cara(s, [a, b, b1, a1], canto or kind, c)
def tubo(s, a, b, r, kind, seg=8, r1=None, tapas=True, chart=None, tapa=None, fase=0.0):
    ax = sg.norm(sg.sub(b, a)); u = sg.norm(sg.cross(ax, (0, 0, 1) if abs(ax[2]) < .9 else (1, 0, 0))); v = sg.cross(ax, u); r1 = r if r1 is None else r1; c = med([a, b])
    A, B = [[tuple(p[i] + g * (math.cos(w) * u[i] + math.sin(w) * v[i]) for i in range(3)) for w in (2 * math.pi * (k + fase) / seg for k in range(seg))] for p, g in ((a, r), (b, r1))]
    for k in range(seg): cuad(s, A[k], A[(k + 1) % seg], B[(k + 1) % seg], B[k], kind, c, chart)
    if tapas: r > .004 and cara(s, A, tapa or kind, c); r1 > .004 and cara(s, B, tapa or kind, c)
def tubos(s, L, r, kind, seg=6, chart=None):
    for i, (a, b) in enumerate(zip(L, L[1:])): tubo(s, a, b, r, kind(i) if callable(kind) else kind, seg, None, False, chart)
def asa(s, a, b, v, g=.012, kind="verde2"): A, B = sg.add(a, v), sg.add(b, v); tubos(s, [a, A, B, b], g, kind, 5)
def mez(A, B, t): return tuple(a + (b - a) * t for a, b in zip(A, B))
def interp(L, x):
    for a, b in zip(L, L[1:]):
        if x <= b[0]: return a[1] + (b[1] - a[1]) * max(0, x - a[0]) / (b[0] - a[0])
    return L[-1][1]
def argolla(s, C, eje, R, r, kind="verde2", seg=12):
    """Argolla de barra redonda (seccion cuadrada): centro, eje, radio y media barra."""
    ax = sg.norm(eje); u = sg.norm(sg.cross(ax, (0, 0, 1) if abs(ax[2]) < .9 else (1, 0, 0))); v = sg.cross(ax, u); P = [tuple(C[i] + R * (math.cos(w) * u[i] + math.sin(w) * v[i]) for i in range(3)) for w in (2 * math.pi * k / seg for k in range(seg + 1))]; tubos(s, P, r, kind, 4)
def disco(s, C, eje, r, kind, seg=12, chart=None, atras=.1):
    ax = sg.norm(eje); u = sg.norm(sg.cross(ax, (0, 0, 1) if abs(ax[2]) < .9 else (1, 0, 0))); v = sg.cross(ax, u); cara(s, [tuple(C[i] + r * (math.cos(w) * u[i] + math.sin(w) * v[i]) for i in range(3)) for w in (2 * math.pi * k / seg for k in range(seg))], kind, sg.sub(C, sg.mul(ax, atras)), chart)

def torno(s, a, b, P, kind, seg=12, chart=None, tapas=(None, None)):
    """Pieza de revolucion entre a y b. P: (distancia desde a en metros, radio)."""
    ax = sg.norm(sg.sub(b, a)); u = sg.norm(sg.cross(ax, (0, 0, 1) if abs(ax[2]) < .9 else (1, 0, 0))); v = sg.cross(ax, u)
    R = [[tuple(a[i] + z * ax[i] + r * (math.cos(w) * u[i] + math.sin(w) * v[i]) for i in range(3)) for w in (2 * math.pi * k / seg for k in range(seg))] for z, r in P]
    for (z0, r0), (z1, r1), A, B in zip(P, P[1:], R, R[1:]):
        c = tuple(a[i] + ((z0 + z1) / 2 - (r1 - r0) * 3) * ax[i] for i in range(3)) if abs(z1 - z0) < abs(r1 - r0) * .2 and False else None
        for k in range(seg):
            q = [A[k], A[(k + 1) % seg], B[(k + 1) % seg], B[k]]; m = med(q); w = 2 * math.pi * (k + .5) / seg; n = (z1 - z0, r1 - r0); l = math.hypot(*n) or 1; fuera = tuple(-n[1] / l * ax[i] + n[0] / l * (math.cos(w) * u[i] + math.sin(w) * v[i]) for i in range(3)); cara(s, q, kind, sg.sub(m, sg.mul(fuera, .05)), chart)
    for z, r, L, tp, e in ((P[0][0], P[0][1], R[0], tapas[0], 1), (P[-1][0], P[-1][1], R[-1], tapas[1], -1)):
        if tp and r > .003: cara(s, L, tp, sg.add(med(L), sg.mul(ax, .05 * e)), None)

def trozos(P2):
    """Triangulos de un poligono plano cualquiera (por orejas). P2: puntos en dos coordenadas."""
    I = list(range(len(P2))); cr = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]); s_ = 1 if sum(P2[i - 1][0] * P2[i][1] - P2[i][0] * P2[i - 1][1] for i in I) > 0 else -1; T = []
    while len(I) > 3:
        for k in range(len(I)):
            i, j, l = I[k - 1], I[k], I[(k + 1) % len(I)]; A, B, C = P2[i], P2[j], P2[l]
            if cr(A, B, C) * s_ > 1e-9 and not any(cr(A, B, P2[m]) * s_ >= 0 and cr(B, C, P2[m]) * s_ >= 0 and cr(C, A, P2[m]) * s_ >= 0 for m in I if m not in (i, j, l)): T.append((i, j, l)); I.pop(k); break
        else: I.pop(0)
    return T + [tuple(I)]
def pieza(s, P2, f, kind, c, chart=None, canto=None, e=None):
    """Chapa de contorno cualquiera. f: de dos coordenadas a metros; e: vector del grueso, hacia dentro (con canto)."""
    P = [f(*p) for p in P2]; chart = chart or "pz%d" % len(s.faces); [cara(s, [P[i] for i in t], kind, c, chart) for t in trozos(P2)]
    if e:
        m = (sum(p[0] for p in P2) / len(P2), sum(p[1] for p in P2) / len(P2)); g = 1 if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(P2, P2[1:] + P2[:1])) > 0 else -1
        for a, b in zip(P2, P2[1:] + P2[:1]):
            A, B = f(*a), f(*b); l = math.hypot(b[0] - a[0], b[1] - a[1]) or 1; k = ((a[0] + b[0]) / 2 - g * (b[1] - a[1]) / l * .02, (a[1] + b[1]) / 2 + g * (b[0] - a[0]) / l * .02); cara(s, [A, B, sg.add(B, e), sg.add(A, e)], canto or kind, sg.add(f(*k), sg.mul(e, .5)))

def codos(s, L, r, kind, seg=8, tapas=False):
    """Tubo doblado de una pieza: los anillos van a inglete en los codos."""
    D_ = [sg.norm(sg.sub(b, a)) for a, b in zip(L, L[1:])]; t = D_[0]; u = sg.norm(sg.cross(t, (0, 0, 1) if abs(t[2]) < .9 else (1, 0, 0))); R = []
    for i, p in enumerate(L):
        a, b = D_[max(0, i - 1)], D_[min(i, len(D_) - 1)]; n = sg.norm(sg.add(a, b)); k = 1 / max(.5, sg.dot(n, b)); u = sg.norm(sg.sub(u, sg.mul(b, sg.dot(u, b)))); v = sg.cross(b, u); A = []
        for j in range(seg): w = 2 * math.pi * j / seg; q = sg.add(sg.mul(u, r * math.cos(w)), sg.mul(v, r * math.sin(w))); z = sg.dot(q, n) / sg.dot(b, n); A.append(sg.add(p, sg.sub(q, sg.mul(b, z))))
        R.append(A)
    for i, (A, B) in enumerate(zip(R, R[1:])): c = med([L[i], L[i + 1]]); [cuad(s, A[k], A[(k + 1) % seg], B[(k + 1) % seg], B[k], kind, c) for k in range(seg)]
    if tapas: cara(s, R[0], kind, med(R[1])); cara(s, R[-1], kind, med(R[-2]))

# ----------------------------------------------------------------------------- ruedas 335/80 R20
XR, RR = .955, .500                                       # plano medio del neumatico y radio
def rueda(s, f, ch, seg=24, tacos=30):
    """f(o, r, a): o hacia fuera desde el plano medio, r radio, a angulo desde arriba."""
    def vuelta(P, kind, chart=None, n=seg):
        for (o0, r0), (o1, r1) in zip(P, P[1:]):
            m = (o1 - o0, r1 - r0); l = math.hypot(*m); nx, nr = -m[1] / l, m[0] / l
            for k in range(n): a, b = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n; cara(s, [f(o0, r0, a), f(o0, r0, b), f(o1, r1, b), f(o1, r1, a)], kind, f((o0 + o1) / 2 - nx * .05, (r0 + r1) / 2 - nr * .05, (a + b) / 2), chart)
    vuelta([(.115, RR - .016), (.150, RR - .050), (.166, .400), (.163, .340), (.146, .285)], "flanco", ch); vuelta([(-.115, RR - .016), (.115, RR - .016)], "banda")
    vuelta([(-.146, .29), (-.166, .40), (-.150, RR - .050), (-.115, RR - .016)], "goma_i", None, 16); cara(s, [f(-.146, .29, 2 * math.pi * k / 16) for k in range(16)], "bajo", f(1, 0, 0))
    n = tacos; q = 2 * math.pi / n
    for lado in (1, -1):                                  # dos filas de tacos por lado, al tresbolillo; la de fuera dobla por el hombro
        for k in range(n):
            w = q * (k + (.5 if lado < 0 else 0))
            for A, top, base in (([(.010, w - q * .06), (.022, w + q * .34), (.080, w + q * .50), (.074, w + q * .04)], (.004, .004, .002, .002), .020), ([(.090, w - q * .34), (.090, w + q * .22), (.158, w + q * .28), (.158, w - q * .28)], (.0, .0, -.034, -.034), .030)):
                T = [f(lado * o, RR + z, a) for (o, a), z in zip(A, top)]; B = [f(lado * (o + (.008 if o > .1 else 0)), RR + z - base - (.045 if o > .1 else 0), a) for (o, a), z in zip(A, top)]; c = f(lado * (A[0][0] + A[2][0]) / 2, RR - .04, w); cuad(s, *T, "taco", c); [cuad(s, T[i], T[(i + 1) % 4], B[(i + 1) % 4], B[i], "taco_l", c) for i in range(4)]
    # llanta: aro hundido y disco verde de borde ondulado con cuatro ventanas
    vuelta([(.146, .285), (.150, .276), (.118, .268)], "llanta_o", ch); D = 24; ro = lambda k: .256 if k % 3 else .243; an = lambda k: 2 * math.pi * k / D; cara(s, [f(.118, .268, an(k)) for k in range(D)], "bajo2", f(-1, 0, 0))
    for k in range(D):
        a, b = an(k), an(k + 1); m = (a + b) / 2; ven = k % 6 in (1, 2, 3, 4); cara(s, [f(.136, ro(k), a), f(.136, ro(k + 1), b), f(.118, ro(k + 1), b), f(.118, ro(k), a)], "llanta_o", f(.127, .20, m)); cara(s, [f(.136, ro(k), a), f(.136, ro(k + 1), b), f(.154, .185, b), f(.154, .185, a)], "llanta", f(0, .15, m), ch); cara(s, [f(.154, .185, a), f(.154, .185, b), f(.158, .148, b), f(.158, .148, a)], "llanta", f(0, .15, m), ch)
        if ven: R_ = lambda i: .066 if (i % 6) in (2, 3, 4) else .084; e, g = R_(k), R_(k + 1); cara(s, [f(.158, .148, a), f(.158, .148, b), f(.122, .140, b), f(.122, .140, a)], "bajo2", f(.14, .30, m)); cara(s, [f(.158, e, a), f(.158, g, b), f(.122, g, b), f(.122, e, a)], "bajo2", f(.14, .02, m)); cara(s, [f(.122, .140, a), f(.122, .140, b), f(.122, g, b), f(.122, e, a)], "hondo", f(0, .1, m)); cara(s, [f(.158, e, a), f(.158, g, b), f(.158, 0, 0)], "llanta", f(0, .1, m), ch)
        else: cara(s, [f(.158, .148, a), f(.158, .148, b), f(.158, 0, 0)], "llanta", f(0, .1, m), ch)
        if k % 6 in (1, 5): z = a; cara(s, [f(.158, .148, z), f(.158, .084, z), f(.122, .084, z), f(.122, .140, z)], "bajo2", f(.14, .11, z + (.2 if k % 6 == 5 else -.2)))
    tubo(s, f(.158, 0, 0), f(.172, 0, 0), .030, "llanta", 10, .024); w = an(4.5); tubo(s, f(.138, .212, w), f(.158, .212, w), .018, "bajo2", 8); [tubo(s, f(.122, .112, an(3 + 6 * i)), f(.146, .112, an(3 + 6 * i)), .014, "verde2", 6) for i in range(4)]
def ruedas(s):
    for j, d in enumerate((0.0, BAT)):
        HUESO[0] = H_RUEDA[j]
        for sx in (1, -1): rueda(s, lambda o, r, a, sx=sx, d=d, j=j: (sx * (XR + o), d + r * math.sin(a + j * .7), RC + r * math.cos(a + j * .7)), "rue%d_%d" % (j, sx))
    HUESO[0] = BODY

# ----------------------------------------------------------------------------- bastidor y bajos
def bastidor(s):
    [caja(s, sx * .36, sx * .46, -.45, 4.20, .52, .68, "bajo") for sx in (1, -1)]; [caja(s, -.38, .38, d, d + .10, .54, .66, "bajo") for d in (-.30, .9, 2.0, 2.9, 4.1)]
    extr(s, [(.86, .42), (2.92, .42), (2.92, .62), (.86, .62)], -.50, .50, "bajo"); caja(s, -.30, .30, -.35, .62, .44, .95, "bajo2"); tubo(s, (.05, .6, .50), (.05, 1.4, .46), .05, "bajo2", 8); tubo(s, (.05, 2.6, .46), (.05, 3.4, .46), .045, "bajo2", 8)
    for sx in (1, -1):                                    # vientre en V, de los estribos al centro
        p = lambda x, d, h: (sx * x, d, h); cara(s, [p(1.08, .86, .690), p(1.08, 2.93, .690), p(.60, 2.93, .455), p(.60, .86, .455)], "bajo2", (0, 1.9, 1.2), "vie_%d" % sx); cara(s, [p(.60, .86, .455), p(.60, 2.93, .455), p(0, 2.93, .415), p(0, .86, .415)], "bajo", (0, 1.9, 1.2)); [cara(s, [p(1.08, d, .690), p(.60, d, .455), p(0, d, .415), p(0, d, .690)], "bajo2", (0, 1.9, .6)) for d in (.86, 2.93)]
        for d in (0.0, BAT):                              # puente, trapecio, muelle y amortiguador
            g = 1 if d else -1; tubo(s, p(.20, d, RC), p(.80, d, RC), .045, "bajo2", 8); prisma(s, [p(.30, d - .20, .40), p(.30, d + .20, .40), p(.78, d + .06, .37), p(.78, d - .06, .37)], (0, 0, .05), "bajo2", "bajo2", None, "bajo2"); tubo(s, p(.76, d, .30), p(.76, d, .62), .07, "bajo2", 8); tubo(s, p(.60, d - g * .14, .44), p(.60, d - g * .10, 1.06), .024, "bajo2", 6)
            H_ = [(.64 + .070 * math.cos(2.3 * k), d + .070 * math.sin(2.3 * k), .46 + .0095 * k) for k in range(40)]; tubos(s, [p(*q_) for q_ in H_[::1]], .014, "verde2", 3)
    for d in (0.0, BAT): torno(s, (.0, d - .17, RC), (.0, d + .17, RC), [(0, .05), (.05, .13), (.17, .17), (.29, .13), (.34, .05)], "bajo2", 10)
    tubo(s, (-.25, -.05, .52), (.60, -.10, .48), .025, "bajo2", 6)
    for sx in (1, -1):
        # huecos de las ruedas: pared de dentro, techo y fondos
        p = lambda x, d, h: (sx * x, d, h); z = p(0, 0, .7); cara(s, [p(.56, -.52, .50), p(.56, .83, .50), p(.56, .83, 1.17), p(.56, -.52, 1.17)], "pozo", z, "poz0_%d" % sx); cara(s, [p(.56, -.50, 1.17), p(1.06, -.47, 1.125), p(1.085, .15, 1.185), p(.56, .15, 1.20)], "bajo", p(.8, 0, 3)); cara(s, [p(.56, .15, 1.20), p(1.085, .15, 1.185), p(1.095, .50, 1.012), p(.56, .50, 1.03)], "bajo2", p(.8, .2, 3)); cara(s, [p(.56, .50, 1.03), p(1.095, .50, 1.012), p(1.095, .83, .720), p(.56, .83, .720)], "pozo", p(.8, .8, 3), "poz2_%d" % sx); cara(s, [p(.56, .83, .72), p(1.095, .83, .72), p(1.08, .86, .69), p(.56, .86, .50)], "bajo2", p(.8, 2, .6))
        z = p(0, 3.5, .7); cara(s, [p(.58, 2.93, .50), p(.58, 4.10, .50), p(.58, 4.10, 1.14), p(.58, 2.93, 1.14)], "pozo", z, "poz1_%d" % sx); L = [(2.95, .69), (3.02, .72), (3.17, 1.11), (3.88, 1.13), (4.07, .90)]; [cara(s, [p(1.09, *a), p(1.09, *b), p(.58, *b), p(.58, *a)], "bajo2", p(.8, 3.5, 3)) for a, b in zip(L, L[1:])]; cara(s, [p(1.09, 4.07, .90), p(1.09, 4.25, .90), p(.58, 4.25, .90), p(.58, 4.07, .90)], "bajo2", p(.8, 4, 2))
    cara(s, [(-.60, 4.05, .90), (.60, 4.05, .90), (.60, 4.25, .90), (-.60, 4.25, .90)], "bajo", (0, 4, 2)); caja(s, -.56, .56, 2.93, 4.20, .68, .92, "bajo"); caja(s, -.55, .55, -.55, .86, .95, 1.17, "bajo")

# ----------------------------------------------------------------------------- caja: costados, techo y trasera
HC, XL = 1.435, 1.100                                     # altura del quiebro de los costados y semiancho
def sem(h): return XL if h <= HC else XL - (h - HC) * .2437
LAT_B = [(.50, 1.016), (.83, .720), (.86, .690), (2.93, .690), (2.99, .870), (3.12, 1.190), (3.92, 1.205), (4.14, .900), (4.25, .900), (4.25, HC), (.715, HC)]
LAT_A = [(.715, HC), (4.25, HC), (4.235, 1.460), (4.14, 1.680), (3.00, 2.030), (.992, 2.030), (.885, 1.530), (.746, 1.526)]
P_BAJA = {0: [(.920, .810), (.950, .742), (1.870, .750), (1.915, .810), (1.905, HC), (.998, HC)], 1: [(2.030, .810), (2.060, .760), (2.800, .770), (2.850, .880), (2.900, HC), (2.030, HC)]}
P_ALTA = {0: [(.998, HC), (1.905, HC), (1.895, 1.920), (1.870, 1.945), (1.130, 1.960), (1.100, 1.930), (1.010, 1.530)], 1: [(2.030, HC), (2.900, HC), (2.900, 1.890), (2.870, 1.935), (2.065, 1.930), (2.035, 1.900)]}
MARCO = {0: [(1.110, 1.895), (1.735, 1.910), (1.740, 1.675), (1.640, 1.555), (1.130, 1.510)], 1: [(2.140, 1.905), (2.770, 1.905), (2.770, 1.720), (2.300, 1.630), (2.130, 1.700)]}
LUNA = {0: [(1.155, 1.860), (1.690, 1.860), (1.690, 1.690), (1.600, 1.590), (1.130, 1.535)], 1: [(2.180, 1.860), (2.720, 1.860), (2.720, 1.750), (2.310, 1.690), (2.175, 1.740)]}
ARCO_F, ARCO_D = [(2.925, .690), (2.985, .870), (3.115, 1.195), (3.925, 1.212), (4.145, .900)], [(3.020, .690), (3.065, .840), (3.170, 1.115), (3.880, 1.132), (4.070, .900)]
def caja_(s):
    c = (0, 2.4, 1.3)
    for sx in (1, -1):
        L = lambda o=0, sx=sx: (lambda d, h: (sx * (sem(h) + o), d, h)); e = (-sx * .022, 0, 0)
        pieza(s, LAT_B, L(), "lado", c, "lab_%d" % sx); pieza(s, LAT_A, L(), "lado", c, "laa_%d" % sx)
        for i in (0, 1):
            pieza(s, P_BAJA[i], L(.022), "puerta", c, "pub%d_%d" % (i, sx), "verde2", e); pieza(s, P_ALTA[i], L(.022), "puerta", c, "pua%d_%d" % (i, sx), "verde2", e); pieza(s, MARCO[i], L(.062), "puerta", c, "mar%d_%d" % (i, sx), "verde2", (-sx * .042, 0, 0))
            g = (sum(p[0] for p in LUNA[i]) / 5, sum(p[1] for p in LUNA[i]) / 5); pieza(s, [(g[0] + (a - g[0]) * 1.03, g[1] + (b - g[1]) * 1.07) for a, b in LUNA[i]], L(.064), "junta", c); pieza(s, LUNA[i], L(.066), "cristal", c, "cri%d_%d" % (i, sx))
            # bisagras con su capuchon en cuña, y tirador
            for h0, h1 in ((1.235, 1.405), (.800, .980)):
                d0 = (.930 if h0 < 1 else .985) if i == 0 else 2.010; X = lambda o, d, h: (sx * (XL + o), d, h); T = [(.022, d0 + .030, h1), (.022, d0 + .165, h1), (.022, d0 + .165, h0), (.022, d0 + .030, h0)]; R = [(.085, d0 + .030, h1 - .030), (.085, d0 + .105, h1 - .045), (.085, d0 + .105, h0 + .045), (.085, d0 + .030, h0 + .030)]; z = X(.03, d0 + .09, (h0 + h1) / 2)
                cara(s, [X(*p) for p in R], "puerta", z, "bis"); [cara(s, [X(*T[k]), X(*T[(k + 1) % 4]), X(*R[(k + 1) % 4]), X(*R[k])], "puerta", z, "bis") for k in range(4)]; tubo(s, X(.045, d0, h0 - .005), X(.045, d0, h1 + .005), .024, "verde2", 7); caja(s, sx * XL, sx * (XL + .040), d0 - .060, d0 + .030, h0 + .02, h0 + .05, "verde2"); caja(s, sx * XL, sx * (XL + .040), d0 - .060, d0 + .030, h1 - .05, h1 - .02, "verde2")
            d0 = (1.690, 2.660)[i]; tubo(s, L(.024)(d0 + .115, 1.315), L(.070)(d0 + .115, 1.315), .024, "arma", 8); caja(s, sx * (XL + .045), sx * (XL + .070), d0 - .065, d0 + .125, 1.293, 1.330, "arma")
        # arco de la rueda trasera: chapa en relieve
        for (a, b), (a1, b1) in zip(zip(ARCO_F, ARCO_F[1:]), zip(ARCO_D, ARCO_D[1:])): f = L(.060); cara(s, [f(*a), f(*b), f(*b1), f(*a1)], "arco", c, "arc_%d" % sx); k = sg.add(med([f(*a), f(*b), f(*b1), f(*a1)]), (-sx * .05, 0, 0)); cara(s, [f(*a), f(*b), L()(*b), L()(*a)], "arco", k); cara(s, [f(*a1), f(*b1), L(-.01)(*b1), L(-.01)(*a1)], "arco", k)
        for a, b in ((ARCO_F[0], ARCO_D[0]), (ARCO_F[-1], ARCO_D[-1])): f = L(.060); cara(s, [f(*a), f(*b), L()(*b), L()(*a)], "arco", (sx * 1.1, a[0], a[1] + .3))
        # canto del techo, montante del parabrisas y remate de la trasera
        x = lambda v, d, h: (sx * v, d, h); cuad(s, x(.955, .992, 2.030), x(.955, 3.0, 2.030), x(.900, 3.0, 2.085), x(.900, 1.012, 2.085), "techo", c, "can_%d" % sx); cuad(s, x(.955, 3.0, 2.030), x(1.040, 4.14, 1.680), x(.985, 4.125, 1.735), x(.900, 3.0, 2.085), "techo", c, "cat_%d" % sx)
        cuad(s, x(1.077, .885, 1.530), x(1.030, .885, 1.530), x(.920, .998, 2.040), x(.955, .992, 2.030), "techo", c, "mon_%d" % sx); cara(s, [x(.920, .998, 2.040), x(.955, .992, 2.030), x(.900, 1.012, 2.085)], "techo", c)
        # estribo de tubo, con chapa de rejilla entre los dos tramos
        X = 1.165; E_ = [(.905, .745), (.912, .610), (.985, .530), (1.080, .492), (1.970, .500), (2.560, .515), (2.690, .570), (2.835, .690), (2.850, .770)]; codos(s, [x(X, *q) for q in E_], .024, "tubo", 7); codos(s, [x(1.11, 1.930, .745), x(X, 1.930, .690), x(X, 2.000, .505)], .022, "tubo", 7); caja(s, sx * 1.085, sx * 1.155, 1.14, 1.80, .500, .520, "verde2"); caja(s, sx * 1.085, sx * 1.155, 2.06, 2.50, .508, .528, "verde2"); [caja(s, sx * XL, sx * 1.15, d - .035, d + .035, .715, .800, "verde2") for d in (.905, 1.930, 2.850)]
        # argollas de las correas a lo largo del canto de atras y de izado en las esquinas
        for k in range(7): t = .06 + .145 * k; a = mez((.905, 3.0, 2.085), (.985, 4.125, 1.735), t); asa(s, x(*a), x(*mez((.905, 3.0, 2.085), (.985, 4.125, 1.735), t + .035)), (sx * .006, 0, .024), .005)
        for d in (1.13, 2.90): prisma(s, [x(.80, d + a, h) for a, h in ((-.075, 2.085), (.075, 2.085), (.034, 2.130), (.028, 2.160), (0, 2.172), (-.028, 2.160), (-.034, 2.130))], (-sx * .022, 0, 0), "verde2", "verde2", None, "verde2"); tubo(s, x(.802, d, 2.140), x(.776, d, 2.140), .016, "hondo", 8)
        a0, a1 = x(.90, 3.86, 1.80), x(.95, 4.08, 1.735); prisma(s, [sg.add(a0, (0, 0, .02)), sg.add(a1, (0, 0, .02)), sg.add(a1, (0, .0, .115)), sg.add(a0, (0, .0, .13))], (-sx * .03, 0, 0), "verde2", "verde2", "asi_%d" % sx, "verde2")
        caja(s, sx * 1.095, sx * 1.112, 4.035, 4.125, 1.300, 1.362, "ambar2")
    # techo, capota inclinada y trasera
    cara(s, [(-.90, 1.012, 2.085), (.90, 1.012, 2.085), (.90, 3.0, 2.085), (-.90, 3.0, 2.085)], "techo", c, "techo"); cara(s, [(-.90, 3.0, 2.085), (.90, 3.0, 2.085), (.985, 4.125, 1.735), (-.985, 4.125, 1.735)], "techo", c, "capota"); W = lambda x, t: mez((x, 3.0, 2.085), (x, 4.125, 1.735), t)
    for sx in (1, -1): prisma(s, [sg.add(W(sx * a, b), (0, .006, .020)) for a, b in ((.05, .10), (.78, .10), (.80, .86), (.05, .86))], (0, -.006, -.022), "techo", "verde2", "tapa_%d" % sx)
    cara(s, [(-.985, 4.125, 1.735), (.985, 4.125, 1.735), (1.040, 4.14, 1.680), (-1.040, 4.14, 1.680)], "lado", c); cara(s, [(-1.040, 4.14, 1.680), (1.040, 4.14, 1.680), (1.094, 4.235, 1.460), (-1.094, 4.235, 1.460)], "lado", c, "tra_a"); cara(s, [(-1.094, 4.235, 1.460), (1.094, 4.235, 1.460), (XL, 4.25, HC), (-XL, 4.25, HC)], "lado", c); cara(s, [(-XL, 4.25, .90), (XL, 4.25, .90), (XL, 4.25, HC), (-XL, 4.25, HC)], "lado", c, "tra_b")
    prisma(s, [(x, 4.268, h) for x, h in ((-.735, .925), (.735, .925), (.735, 1.415), (-.735, 1.415))], (0, -.020, 0), "lado", "verde2", "porton"); [caja(s, x - .05, x + .05, 4.26, 4.30, 1.40, 1.46, "verde2") for x in (-.55, .55)]; asa(s, (-.10, 4.268, 1.02), (.10, 4.268, 1.02), (0, .045, 0), .010, "arma")
    for sx in (1, -1):
        caja(s, sx * .775, sx * .985, 4.25, 4.256, 1.050, 1.345, "hondo"); [tubo(s, (sx * .880, 4.25, h), (sx * .880, 4.275, h), .038, k, 10) for h, k in ((1.300, "ambar2"), (1.210, "piloto"), (1.110, "piloto"))]; caja(s, sx * .775, sx * .985, 4.25, 4.285, 1.340, 1.352, "verde2")
    prisma(s, [(x, 4.256, h) for x, h in ((.905, .920), (1.045, .920), (1.045, 1.010), (.905, 1.010))], (0, -.004, 0), "pegatina", "pegatina", "peg_1")
    # parachoques de atras, matricula, gancho, argollas y escape
    caja(s, -1.02, 1.02, 4.20, 4.33, .735, .845, "bajo2", charts={1: "pat"}); [caja(s, sx * .55, sx * .65, 4.00, 4.22, .68, .90, "bajo2") for sx in (1, -1)]; prisma(s, [(x, 4.345, h) for x, h in ((.43, .655), (.95, .655), (.95, .765), (.43, .765))], (0, -.012, 0), "matricula", "verde2", "mata"); caja(s, -.13, .13, 4.18, 4.36, .62, .86, "verde2"); tubo(s, (0, 4.34, .72), (0, 4.47, .72), .030, "arma", 8); argolla(s, (0, 4.50, .72), (1, 0, 0), .050, .014, "arma", 9)
    for sx in (1, -1): argolla(s, (sx * .36, 4.37, .755), (1, 0, 0), .046, .014, "verde2", 9); caja(s, sx * .33, sx * .39, 4.30, 4.36, .78, .83, "verde2")
    codos(s, [(.80, 3.86, .80), (.96, 4.02, .78), (1.00, 4.10, .775), (1.00, 4.32, .775)], .050, "escape", 9); disco(s, (1.00, 4.321, .775), (0, 1, 0), .044, "hondo", 9)
    caja(s, -1.02, -.66, 4.33, 4.55, .690, .715, "verde2"); [tubo(s, (-x, 4.30, .735), (-x, 4.52, .712), .012, "verde2", 5) for x in (.69, .99)]
    # portabidones con dos bidones, en la esquina izquierda
    a, b = .640, 1.085; caja(s, a, b, 4.245, 4.610, 1.428, 1.442, "verde2"); caja(s, a, b, 4.600, 4.614, 1.428, 1.485, "verde2")
    for x in (a, b): prisma(s, [(x, d, h) for d, h in ((4.20, 1.785), (4.275, 1.785), (4.614, 1.485), (4.614, 1.428), (4.245, 1.428))], ((.010 if x < .8 else -.010), 0, 0), "lado", "verde2", "por_%d" % (x > .8), "lado")
    for k in (0, 1):
        x0 = .665 + .205 * k; P = [(4.285, 1.445), (4.590, 1.445), (4.590, 1.840), (4.540, 1.900), (4.335, 1.900), (4.285, 1.840)]; extr(s, P, x0, x0 + .170, "bidon", charts={"l0": "bid0_%d" % k, "l1": "bid1_%d" % k, 1: "bidt_%d" % k}); [asa(s, (x0 + z, 4.355, 1.900), (x0 + z, 4.480, 1.900), (0, 0, .040), .009, "bidon") for z in (.040, .085, .130)]; tubo(s, (x0 + .085, 4.505, 1.885), (x0 + .085, 4.560, 1.925), .030, "verde2", 8); caja(s, x0 - .004, x0 + .174, 4.415, 4.450, 1.446, 1.906, "correa", kinds={0: None})

# ----------------------------------------------------------------------------- parabrisas, capo y aletas
N1, N2 = (.590, -.585, 1.262), (.615, -.469, 1.343)
G1, G2, G3, G4, OO = (.729, -.605, 1.281), (.981, -.457, 1.265), (1.030, -.473, 1.132), (.675, -.652, 1.135), (1.078, .746, 1.524)
CAPO = [(-.469, 1.343, .615), (.100, 1.470, .612), (.600, 1.518, .625), (.885, 1.532, .640)]      # lomo del capo: d, altura y semiancho
AB = [(.930, .800, 1.521), (.980, .885, 1.530)]           # final de la arista que separa el escalon del capo del techo de la aleta
def capo_h(d): return interp([p[:2] for p in CAPO], max(-.469, d))
def FR(h): return -.600 - (1.262 - h) * .28               # plano de la parrilla
def delante(s):
    c = (0, .3, .9); pb = lambda x, h, o=0: (x, .885 + (h - 1.530) * .2212 - o * .976, h + o * .216)
    cara(s, [pb(-1.030, 1.530), pb(1.030, 1.530), pb(.920, 2.040), pb(-.920, 2.040)], "techo", (0, 2, 1.5), "parab"); cara(s, [(-.920, .998, 2.040), (.920, .998, 2.040), (.900, 1.012, 2.085), (-.900, 1.012, 2.085)], "techo", (0, 2, 1.5))
    for sx in (1, -1):
        x = lambda v, sx=sx: (sx * v[0], v[1], v[2]); g = .035; V = [(.068 + g, 1.575), (.955 - g, 1.575), (.955, 1.575 + g), (.917, 1.965 - g), (.915 - g, 1.965), (.068 + g, 1.965), (.068, 1.965 - g), (.068, 1.575 + g)]; m = (.5, 1.77); prisma(s, [pb(sx * (m[0] + (a - m[0]) * 1.055), m[1] + (b - m[1]) * 1.12, .014) for a, b in V], (0, .014, 0), "junta", "junta"); cara(s, [pb(sx * a, b, .016) for a, b in V], "cristal", (0, 2, 1.5), "lun_%d" % sx)
        a = (.486 if sx > 0 else -.592); A, B = pb(a, 2.010, .035), pb(a - .250, 1.755, .030); tubo(s, pb(a, 2.010), pb(a, 2.010, .045), .018, "arma", 7); tubo(s, A, B, .008, "arma", 4); w = sg.sub(B, A); tubo(s, sg.add(B, sg.mul(w, -.62)), sg.add(B, sg.mul(w, .10)), .011, "junta", 4); tubos(s, [pb(a + .01, 2.010, .03), pb(a - .10, 1.950, .03), pb(a - .20, 1.850, .03)], .006, "junta", 4)
        caja(s, sx * .860, sx * .930, .985, 1.015, 2.040, 2.085, "faro")
        # aleta: techo, costado, frente con la luz y labio del arco
        LO = [x((p[2], p[0], p[1])) for p in CAPO]; AR = [x(mez(G1, AB[0], (p[0] - G1[1]) / (AB[0][1] - G1[1]))) for p in CAPO[:3]] + [x(AB[1])]; AR[0] = x(G1)
        for i in range(3): cuad(s, LO[i], LO[i + 1], AR[i + 1], AR[i], "escalon", c, "esc_%d" % sx)
        cara(s, [x(N2), x(N1), x(G1)], "escalon", c, "esc_%d" % sx); cuad(s, x(G1), x(G2), x(OO), x(AB[0]), "techo", c, "ala_%d" % sx); cara(s, [x(AB[0]), x(OO), (sx * 1.077, .885, 1.530), x(AB[1])], "techo", c)
        B1, C1 = (1.100, .500, 1.016), (1.092, .150, 1.189); [cara(s, [x(p) for p in T], "lado", c, "ale_%d" % sx) for T in ((G2, OO, (1.1, .715, HC)), (G2, (1.1, .715, HC), B1), (G2, B1, C1), (G2, C1, G3))]; cara(s, [x(G1), x(G2), x(G3), x(G4)], "lado", c, "fre_%d" % sx); cara(s, [x(N1), x(G1), x(G4)], "lado", c)
        for P in ([(1.000, -.478, 1.160), (1.088, .145, 1.236), (1.096, .152, 1.184), (1.034, -.478, 1.124)], [(1.088, .145, 1.236), (1.100, .520, 1.055), (1.104, .505, 1.008), (1.096, .152, 1.184)]): prisma(s, [x((a + .016, b, h_)) for a, b, h_ in P], (-sx * .030, 0, 0), "lado", "lado", "lab2_%d" % sx, "lado")
        f = lambda t, h, o=0: x((mez(G4, G3, t)[0] + (h - 1.136) * (-.10 + .10 * t), mez(G4, G3, t)[1] + (h - 1.136) * .25 - o * .9, h)); cuad(s, f(.20, 1.158, .003), f(.84, 1.158, .003), f(.84, 1.222, .003), f(.18, 1.222, .003), "verde3", c); cuad(s, f(.29, 1.170, .008), f(.75, 1.172, .008), f(.75, 1.204, .008), f(.29, 1.202, .008), "faro", c, "led_%d" % sx)
        caja(s, sx * 1.085, sx * 1.112, .44, .55, 1.298, 1.345, "ambar2"); caja(s, sx * 1.080, sx * 1.106, .42, .57, 1.345, 1.356, "verde2")
        # capo por los lados del bulto de las rejillas
        W_ = [(.50 - .075 * t_, .06 + .20 * t_, .5 * math.sin(math.pi * t_) ** .6) for t_ in (0, .08, .25, .5, .75, .92, 1)]; codos(s, [(sx * v, d, capo_h(d) + .135 * z - .005) for v, d, z in W_], .015, "verde2", 7); [asa(s, (sx * v, d, capo_h(d)), (sx * (v + .05), d, capo_h(d)), (0, 0, .022), .005) for v, d in ((.14, -.43), (.46, -.43))]; caja(s, sx * .47, sx * .54, -.560, -.515, 1.285, 1.322, "verde2")
        for d in (-.20,): asa(s, (sx * .86, d, 1.330), (sx * .91, d, 1.326), (0, 0, .024), .005)
    [cara(s, [(-p[2], p[0], p[1]), (p[2], p[0], p[1]), (q_[2], q_[0], q_[1]), (-q_[2], q_[0], q_[1])], "techo", c, "capo") for p, q_ in zip(CAPO, CAPO[1:])]; cara(s, [(-N1[0], *N1[1:]), N1, N2, (-N2[0], *N2[1:])], "techo", c, "rotcapo")
    # bulto de las rejillas, con sus lamas
    D0, D1, D2 = -.445, -.050, .130; A = [(.300, D0, capo_h(D0) + .012), (.345, D1, capo_h(D1) + .040), (.400, D2, capo_h(D2))]; B = [(.345, D0, capo_h(D0)), (.420, D1, capo_h(D1)), (.440, D2, capo_h(D2))]
    for sx in (1, -1):
        x = lambda v: (sx * v[0], v[1], v[2]); [cuad(s, x(A[i]), x(A[i + 1]), x(B[i + 1]), x(B[i]), "techo", (0, 0, 1), "bul_%d" % sx) for i in (0, 1)]
    nx = lambda v: (-v[0], v[1], v[2]); cara(s, [nx(A[0]), A[0], A[1], nx(A[1])], "techo", (0, 0, 1), "bulto"); cuad(s, nx(A[1]), A[1], A[2], nx(A[2]), "techo", (0, 0, 1)); cuad(s, nx(A[0]), A[0], B[0], nx(B[0]), "techo", (0, 0, 1))
    for sx in (1, -1):
        w0, w1 = mez(A[0], A[1], .05), mez(A[0], A[1], .97); cara(s, [(sx * (w0[0] - .025), w0[1], w0[2] + .003), (sx * (w1[0] - .028), w1[1], w1[2] + .003), (sx * .020, w1[1], w1[2] + .003), (sx * .020, w0[1], w0[2] + .003)], "hondo", (0, 0, 1))
        for k in range(8):
            p = mez(w0, w1, (k + .05) / 8); q_ = mez(w0, w1, (k + .48) / 8); prisma(s, [(sx * (p[0] - .022), p[1], p[2] + .020), (sx * (q_[0] - .022), q_[1], q_[2] + .008), (sx * .018, q_[1], q_[2] + .008), (sx * .018, p[1], p[2] + .020)], (0, 0, -.006), "verde2", "verde2", None, "bajo")
    # entrada de aire por la derecha
    P = [(-1.115, .600, 1.215), (-1.105, .640, 1.330), (-1.070, .720, 1.470), (-1.030, .795, 1.610), (-1.005, .850, 1.780), (-1.000, .866, 2.030)]; codos(s, P, .060, "tubo", 10); tubo(s, (-1.050, .575, 1.210), (-1.125, .575, 1.210), .078, "verde2", 10); torno(s, (-1.0, .866, 2.010), (-1.0, .866, 2.130), [(0, .062), (.012, .118), (.050, .122), (.085, .112), (.115, .075), (.128, .030)], "tubo", 16, None, ("bajo2", "tubo")); caja(s, -1.05, -.92, .88, .96, 1.94, 1.98, "verde2")
    for sx in (1, -1):                                    # espejos
        p = lambda x, d, h: (sx * x, d, h); caja(s, sx * 1.095, sx * 1.165, .955, 1.060, 1.455, 1.545, "arma"); codos(s, [p(1.150, 1.000, 1.490), p(1.230, 1.060, 1.478), p(1.290, 1.085, 1.540), p(1.290, 1.090, 1.830), p(1.220, 1.090, 1.850)], .012, "arma", 5); g = .030; R = [(1.155 + g, 1.560), (1.345 - g, 1.560), (1.345, 1.560 + g), (1.345, 1.900 - g), (1.345 - g, 1.900), (1.155 + g, 1.900), (1.155, 1.900 - g), (1.155, 1.560 + g)]; prisma(s, [p(a, 1.035 + (a - 1.155) * .22, h) for a, h in R], (0, .052, 0), "goma", "goma", "esp_%d" % sx, "espejo")
def parrilla(s):
    c = (0, .3, .9); F = lambda x, h, o=0: (x, FR(h) - o, h)
    cara(s, [F(x, h, -.022) for x, h in ((-.69, 1.255), (.69, 1.255), (.53, .905), (-.53, .905))], "malla", c, "mallac"); U = (0, .030, 0)
    prisma(s, [F(x, h) for x, h in ((-.700, 1.265), (.700, 1.265), (.690, 1.234), (-.690, 1.234))], U, "frente", "frente", "pga0"); prisma(s, [F(x, h) for x, h in ((-.400, .985), (.400, .985), (.520, .900), (-.520, .900))], U, "frente", "frente", "pga1", "bajo2")
    for sx in (1, -1):
        prisma(s, [F(sx * x, h, .004) for x, h in ((.420, 1.236), (.470, 1.236), (.390, .970), (.325, .970))], U, "frente", "frente", "barra_%d" % sx); prisma(s, [F(sx * x, h, .003) for x, h in ((.578, 1.236), (.700, 1.270), (.672, 1.130), (.535, .893), (.440, .893), (.445, .940))], U, "frente", "frente", "barre_%d" % sx)
        cara(s, [x_ for x_ in ((sx * .729, -.605, 1.281), (sx * .700, FR(1.265), 1.265), (sx * .590, -.585, 1.262))], "techo", c); cuad(s, (sx * .729, -.605, 1.281), (sx * .675, -.652, 1.135), F(sx * .672, 1.130), F(sx * .700, 1.265), "frente", (0, 0, 1.2))
    prisma(s, [F(x, h, .006) for x, h in ((-.072, 1.222), (.072, 1.222), (.066, 1.150), (.044, 1.088), (-.044, 1.088), (-.066, 1.150))], (0, .030, 0), "frente", "frente", "toro")
    # marco del faro, con su hueco, rejilla y bombillas, y ala de abajo
    for sx in (1, -1):
        x = lambda v: (sx * v[0], v[1], v[2]); H = [(.655, -.650, 1.062), (1.011, -.500, 1.072), (1.011, -.535, .893), (.540, -.705, .868)]; W = [(.540, -.705, .868), (1.011, -.535, .893), (1.010, -.497, .800), (.535, -.711, .640)]; k = (sx * .80, -.35, .95)
        I = [(.672, -.640, 1.046), (.975, -.512, 1.055), (.975, -.544, .912), (.586, -.685, .886)]; J = [(a * .995, b + .055, h) for a, b, h in I]
        [cuad(s, x(H[i]), x(H[(i + 1) % 4]), x(I[(i + 1) % 4]), x(I[i]), "frente", k, "far_%d" % sx) for i in range(4)]; [cuad(s, x(I[i]), x(I[(i + 1) % 4]), x(J[(i + 1) % 4]), x(J[i]), "bajo2", sg.add(med([x(I[i]), x(I[(i + 1) % 4])]), sg.sub(med([x(I[i]), x(I[(i + 1) % 4])]), med([x(p) for p in I])))) for i in range(4)]; cuad(s, *[x(p) for p in J], "hondo", k)
        for v, h, kk, r in ((.668, .956, "faro", .046), (.772, .968, "faro", .046), (.848, .975, "faro", .018), (.905, .982, "ambar", .028)):
            z = -.648 + (v - .668) * .40; tubo(s, x((v, z + .040, h)), x((v, z + .006, h)), r, "verde2", 12, tapas=False); disco(s, x((v, z + .008, h)), (sx * .37, -.93, 0), r * .95, kk, 12, "bom%d_%d" % (int(v * 100), sx))
        for i in range(1, 11): a, b = mez(I[3], I[2], i / 11), mez(I[0], I[1], i / 11); tubo(s, x(a), x(b), .0028, "verde2", 3, tapas=False)
        for i in range(1, 6): a, b = mez(I[3], I[0], i / 6), mez(I[2], I[1], i / 6); tubo(s, x(a), x(b), .0028, "verde2", 3, tapas=False)
        cara(s, [x(H[0]), x(H[1]), (sx * 1.021, -.408, 1.064), (sx * .70, -.45, 1.062)], "frente", (sx * .8, -.5, .5)); cuad(s, x(H[1]), x(H[2]), (sx * 1.021, -.420, .890), (sx * 1.021, -.408, 1.064), "frente", k, "lfa_%d" % sx)
        cuad(s, *[x(p) for p in W], "frente", k, "wal_%d" % sx); cuad(s, x(W[1]), x(W[2]), (sx * 1.014, -.420, .805), (sx * 1.021, -.420, .890), "frente", k); cuad(s, x(W[3]), x(W[2]), (sx * 1.014, -.420, .805), (sx * .56, -.50, .600), "bajo2", (sx * .8, -.5, 2)); cara(s, [(sx * .56, -.42, 1.13), (sx * 1.02, -.40, 1.13), (sx * 1.02, -.40, .80), (sx * .56, -.42, .60)], "bajo", (sx * .8, -.9, .9)); cara(s, [(sx * .56, -.42, 1.13), (sx * 1.02, -.40, 1.13), (sx * 1.02, -.40, .80), (sx * .56, -.42, .60)], "bajo2", (sx * .8, .3, .9)); cuad(s, x(G4), x(G3), (sx * 1.02, -.40, 1.12), (sx * .60, -.45, 1.12), "bajo", (sx * .8, -.5, 2))
        cara(s, [(sx * .545, -.705, .885), (sx * .535, -.711, .640), (sx * .535, -.50, .600), (sx * .545, -.50, .885)], "bajo2", (sx * .8, -.6, .8))
        # argollas de remolque
        a = sx * .400; caja(s, a - .045, a + .045, -.735, -.60, .770, .850, "verde2"); argolla(s, (a, -.775, .775), (1, .15, 0), .052, .015, "verde2", 10); tubo(s, (a - .065, -.745, .815), (a + .065, -.745, .815), .022, "verde2", 8)
    # travesaño con el cabrestante, chapa de la matricula y vientre de rejilla
    caja(s, -.535, .535, -.640, -.50, .770, .895, "bajo2"); prisma(s, [(x, -.700, h) for x, h in ((-.535, .760), (.535, .760), (.535, .585), (-.535, .585))], (0, .06, 0), "frente", "frente", "pla"); cuad(s, (-.535, -.700, .585), (.535, -.700, .585), (.430, -.571, .386), (-.430, -.571, .386), "frente", (0, 0, .8), "vientre"); [cara(s, [(-.43, -.571, .386), (.43, -.571, .386), (.43, .30, .43), (-.43, .30, .43)], "bajo2", (0, 0, z)) for z in (2, -2)]
    for sx in (1, -1): cara(s, [(sx * .535, -.700, .585), (sx * .535, -.50, .585), (sx * .43, -.45, .39), (sx * .43, -.571, .386)], "frente", (0, 0, .6))
    caja(s, -.150, .150, -.720, -.64, .775, .860, "verde2"); [tubo(s, (-.11, -.728, h), (.11, -.728, h), .012, "metal", 7) for h in (.800, .835)]; tubos(s, [(0, -.735, .818), (.060, -.760, .790), (.160, -.765, .745), (.300, -.755, .740), (.380, -.760, .765)], .009, "correa", 5)
    prisma(s, [(x, -.716, h) for x, h in ((-.225, .592), (.295, .592), (.295, .702), (-.225, .702))], (0, .014, 0), "matricula", "verde2", "matf")
    # defensa de tubo
    P = [(.520, -.690, .690), (.512, -.800, .830), (.497, -.843, .936), (.420, -.845, 1.085), (.350, -.845, 1.205), (.318, -.845, 1.235), (.270, -.845, 1.248)]; L = P + [(-a, b, h) for a, b, h in P[::-1]]; codos(s, L, .032, "tubo", 8); tubo(s, (-.492, -.843, .955), (.492, -.843, .955), .028, "tubo", 8); [tubo(s, (sx * .470, -.835, .955), (sx * .455, FR(.95), .945), .022, "tubo", 7) for sx in (1, -1)]; prisma(s, [(x, -.878, h) for x, h in ((-.370, .928), (-.205, .928), (-.205, .982), (-.370, .982))], (0, .012, 0), "frente", "verde2", "uro"); [(caja(s, a_ - .014, a_ + .014, -.850, -.815, .800, .990, "arma"), caja(s, a_ - .022, a_ + .022, -.845, -.800, .745, .815, "arma")) for a_ in (-.255, .300)]

# ----------------------------------------------------------------------------- techo y lanzador
RX, RD, RI = 0.0, 1.980, .570                             # aro del techo
def aro_techo(s):
    an = lambda r, h, k, n=28: (RX + r * math.cos(2 * math.pi * k / n), RD + r * math.sin(2 * math.pi * k / n), h); n = 28; c = (RX, RD, 2.10)
    for k in range(n):
        m = (RX + .5 * (RI + .46) * math.cos(2 * math.pi * (k + .5) / n), RD + .5 * (RI + .46) * math.sin(2 * math.pi * (k + .5) / n), 2.10); cara(s, [an(RI, 2.085, k), an(RI, 2.085, k + 1), an(RI, 2.140, k + 1), an(RI, 2.140, k)], "verde", c); cara(s, [an(RI, 2.140, k), an(RI, 2.140, k + 1), an(.465, 2.140, k + 1), an(.465, 2.140, k)], "techo", m, "aro"); cara(s, [an(.465, 2.140, k), an(.465, 2.140, k + 1), an(.465, 2.118, k + 1), an(.465, 2.118, k)], "verde2", an(.60, 2.12, k + .5))
    cara(s, [an(.465, 2.120, k) for k in range(n)], "techo", c, "escot")
    for sx in (1, -1):                                    # las dos hojas de la escotilla, cerradas
        L = [(RX + sx * .012, RD - .43)] + [(RX + sx * .435 * math.sin(w), RD - .435 * math.cos(w)) for w in (math.pi * k / 10 for k in range(1, 10))] + [(RX + sx * .012, RD + .43)]; prisma(s, [(a, b, 2.158) for a, b in L], (0, 0, -.040), "techo", "verde2", "hoja_%d" % sx); [caja(s, RX + sx * .425, RX + sx * .50, RD + z - .04, RD + z + .04, 2.140, 2.170, "verde2") for z in (-.20, .20)]; asa(s, (RX + sx * .20, RD - .08, 2.158), (RX + sx * .20, RD + .08, 2.158), (0, 0, .035), .009)
    for k in range(4): w = math.pi / 4 + math.pi / 2 * k; a, b = RX + .518 * math.cos(w), RD + .518 * math.sin(w); caja(s, a - .03, a + .03, b - .03, b + .03, 2.140, 2.165, "verde2")
    tubo(s, (PX, PD, 2.085), (PX, PD, 2.150), .165, "verde", 18, tapa="verde2"); caja(s, -.62, -.42, 1.20, 1.34, 2.085, 2.125, "verde2"); caja(s, .48, .74, 2.62, 2.80, 2.085, 2.130, "verde2")
PX, PD = 4.7 / 38.93, (30.8 + 69.1) / 38.93               # eje de giro: el del hueso de la torre
def TU(u): return 2.733 + .129 * u                        # altura del eje del tubo
TX, BOCA = -.150, .235                                    # tubo: lado y boca
def L_(lx, lu, h): return (PX + lx, PD - lu, h)
# Salida del misil. Los efectos del juego traen su propio desfase (el cohete y el humo de atras salen 5 unidades por detras del punto) y se descuenta aqui:
# 1 unidad del juego son 0,274 m. fireS: cohete; fireH: humo de atras, que asi sale por la culata, y el de delante
UJ = 1 / (.0938 * M)
HUESOS = {"fireS": ("fire1", "tank_bone_gun", TURRET, L_(TX, BOCA + 4 * UJ, TU(BOCA + 4 * UJ)), False), "fireH": ("fire1h", "tank_bone_gun", TURRET, L_(TX, -1.0 + 5 * UJ, TU(-1.0 + 5 * UJ)), False)}
def efectos(t):
    """Disparadores de la infanteria mecanizada con misil en vez de cañon: fuera el fogonazo, el cañonazo y los casquillos; dentro, un cohete por
    disparo, que se suelta a las 3 centesimas (Transfer) y vuela al blanco, con su humo y su sonido."""
    import re
    fin = "\r\n" if "\r\n" in t else "\n"; L = t.splitlines(); val = lambda l, k: re.search(r'\b%s="([^"]*)"' % k, l)[1]; tiros = {val(l, "ec"): float(val(l, "time")) for l in L if "MUZBLAST" in l}; n = max(int(val(l, "id")) for l in L if "<trigger " in l); R = []
    for l in L:
        if "CASING" in l: continue
        if "MECH_INF_CANNON" in l: l = re.sub(r'time="[^"]*"', 'time="%.6f"' % tiros[val(l, "ec")], l).replace("AS3D_UNIT_MECHANIZED_INFANTRY_MECH_INF_CANNON", "AS3D_UNIT_HELICOPTER_GUNSHIP_MECH_ROCKET")
        if "MUZBLAST" in l:
            ec, t0 = val(l, "ec"), tiros[val(l, "ec")]; f = '    <trigger type="FTimedTrigger%s" id="%d" time="%.6f" duration="%s" repeat="0" ec="' + ec + '" track="%d" tier="0" %s/>'
            R += [f % ("Effect", n + 1, t0, "0.03", 2, 'event="ART_DEF_VEFFECT_GUNSHIP_ROCKET_PROJECTILE" bone="fire1"'), f % ("Transfer", n + 2, t0 + .03, "0", 3, 'refid="%d" speed="14" tangent.x="0" tangent.y="-0.99" tangent.z="0.13"' % (n + 1)),
                  f % ("Effect", n + 3, t0, "0", 2, 'event="ART_DEF_VEFFECT_GUNSHIP_LAUNCH_SMOKE" bone="fire1h"'), f % ("Effect", n + 4, t0 + .01, "0", 2, 'event="ART_DEF_VEFFECT_MECH_LAUNCH_SMOKE_FRONT" bone="fire1h"')]; n += 4; continue
        R.append(l)
    return fin.join(R) + fin
def lanzador(s):
    HUESO[0] = TURRET; f = L_; T = lambda u, x=0, z=0: f(TX + x, u, TU(u) + z)
    # mastil sobre su placa, cabeza y cuna
    tubo(s, f(0, 0, 2.150), f(0, 0, 2.172), .150, "verde2", 16); [tubo(s, f(.118 * math.cos(w), .118 * math.sin(w), 2.172), f(.118 * math.cos(w), .118 * math.sin(w), 2.186), .014, "metal2", 6) for w in (math.pi / 4 + math.pi / 3 * k for k in range(6))]; torno(s, f(0, 0, 2.170), f(0, 0, 2.480), [(0, .096), (.20, .084), (.205, .090), (.255, .090), (.26, .080), (.31, .080)], "mastil", 16); tubo(s, f(.06, 0, 2.36), f(.155, .01, 2.375), .016, "metal2", 7); tubo(s, f(-.07, -.03, 2.42), f(-.13, -.10, 2.29), .013, "arma", 6)
    caja(s, -.085, .085, -.10, .12, 2.480, 2.560, "arma", f=f); caja(s, -.110, .055, -.16, .20, 2.560, 2.630, "arma", f=f); prisma(s, [f(.060, u, h) for u, h in ((-.17, 2.575), (.16, 2.500), (.30, 2.560), (.30, 2.800), (.16, 2.870), (-.02, 2.860), (-.17, 2.700))], (-.022, 0, 0), "arma", "arma", None, "arma"); [tubo(s, f(.060, u, h), f(.092, u, h), .024, "metal2", 9) for u, h in ((-.06, 2.775), (.13, 2.560))]; tubos(s, [f(.085, -.06, 2.775), f(.110, -.085, 2.700), f(.105, -.12, 2.610)], .009, "metal2", 5)
    for u in (-.14, .10): caja(s, -.235, -.065, u - .018, u + .018, 2.615, 2.690, "arma", f=f)
    # tubo del misil: abrazaderas, boca y tapon trasero de espuma
    torno(s, T(-.86), T(BOCA), [(0, .080), (.86 + BOCA, .080)], "misil", 16, None, (None, "hondo")); [torno(s, T(u), T(u + .035), [(0, .080), (.002, .090), (.033, .090), (.035, .080)], "arma", 16) for u in (-.64, -.16)]; torno(s, T(BOCA - .045), T(BOCA + .012), [(0, .081), (.004, .092), (.053, .092), (.057, .068), (.040, .066)], "arma", 16); torno(s, T(-.84), T(-1.005), [(0, .086), (.030, .132), (.110, .132), (.165, .096)], "espuma", 8, None, (None, "espuma")); torno(s, T(-.76), T(-.855), [(0, .080), (.045, .088), (.095, .088)], "misil", 16)
    extr(s, [(-.60, -.155), (-.12, -.155), (-.12, -.085), (-.60, -.085)], -.040, .040, "arma", f=lambda x, u, z: T(u, x, z)); tubos(s, [T(-.60, .05, .05), T(-.42, .04, .100), T(-.20, .05, .085)], .008, "junta", 5); caja(s, -.018, .018, -.55, -.35, .078, .094, "ambar3", f=lambda x, u, z: T(u, x, z)); prisma(s, [T(u, x, .0815) for x, u in ((-.012, -.10), (.012, -.10), (.012, .05), (-.012, .05))], (0, 0, -.004), "espuma", "espuma")
    # unidad de mando y vision: cuerpo, dos objetivos, visor, asas y bateria
    caja(s, .060, .225, .02, .330, 2.540, 2.800, "visor", f=f, charts={"l1": "vis_l", 2: "vis_t"}); caja(s, .070, .215, -.10, .020, 2.590, 2.730, "arma", f=f); caja(s, .075, .205, .03, .27, 2.800, 2.845, "visor", f=f); [caja(s, .078, .202, .045 + .026 * k, .058 + .026 * k, 2.845, 2.856, "arma", f=f) for k in range(8)]
    for (lx, h, u, r) in ((.125, 2.650, .330, .080), (.015, 2.462, .310, .068)): torno(s, f(lx, u - .04, h), f(lx, u + .085, h), [(0, r * .70), (.045, r * .74), (.055, r), (.120, r), (.125, r * .66), (.105, r * .62)], "goma", 16); disco(s, f(lx, u + .062, h), (0, -1, 0), r * .66, "lente", 16, "len%d" % (lx > .1))
    caja(s, -.050, .080, .02, .290, 2.395, 2.540, "visor", f=f, charts={"l0": "vis_b"}); caja(s, .100, .230, .10, .300, 2.370, 2.530, "goma", f=f); codos(s, [f(.235, .28, 2.520), f(.290, .29, 2.500), f(.290, .29, 2.390), f(.235, .28, 2.372)], .013, "goma", 6)
    codos(s, [f(.150, .300, 2.800), f(.150, .345, 2.915), f(.140, .325, 2.938), f(.120, .150, 2.938), f(.115, .125, 2.910), f(.110, .130, 2.845)], .014, "goma", 7); tubo(s, f(.165, .300, 2.815), f(.165, .352, 2.815), .038, "goma", 12, tapa="lente2"); tubo(s, f(.205, .25, 2.770), f(.255, .29, 2.820), .010, "arma", 5); torno(s, f(.262, .30, 2.815), f(.262, .312, 2.815), [(0, .062), (.012, .062)], "verde", 16, None, ("verde", "verde"))
    tubo(s, f(.14, -.10, 2.660), f(.14, -.165, 2.655), .034, "goma", 12, .042, tapa="hondo"); [tubo(s, f(x, -.03, 2.470), f(x * 1.9, -.20, 2.440), .014, "goma", 7) for x in (.075, -.060)]
    for a, b, h in ((.05, .30, 2.455), (-.10, .22, 2.450)): tubo(s, f(a * .5, .02, 2.49), f(a + (.12 if a > 0 else -.10), b * .5, h), .010, "arma", 5); torno(s, f(a + (.12 if a > 0 else -.10), b * .5 - .02, h), f(a + (.12 if a > 0 else -.10), b * .5 + .02, h), [(0, .006), (.01, .016), (.03, .016), (.04, .006)], "arma", 7)
    HUESO[0] = BODY

# ----------------------------------------------------------------------------- antena con la bandera
AN = (.550, 3.900)
def tela(u, v):
    """Punto de la bandera: u del asta a la punta, v de abajo arriba. Mide 1,05 x 0,69 m y va en lo alto de la antena de atras."""
    w = 2 * math.pi * (1.15 * u - .12 * v); h = 3.150 + .69 * v; return (AN[0] + .052 * math.sqrt(u) * math.sin(w), AN[1] + .010 + .05 * (h - 2) + 1.010 * u, h - .16 * u ** 1.5 + .016 * u * math.cos(w))
def antena(s):
    x, d = AN; h = 2.085 - (d - 3.0) * .311; caja(s, x - .09, x + .09, d - .10, d + .10, h - .04, h + .045, "verde2"); torno(s, (x, d, h + .045), (x, d + .008, h + .235), [(0, .050), (.03, .050), (.05, .030), (.14, .036), (.16, .018), (.19, .012)], "arma", 10); tubo(s, (x, d + .008, h + .235), (x, d + .10, 3.900), .012, "arma", 6, .009)
    nu, nv = 10, 5
    for lado in (1, -1):
        for i in range(nu):
            for j in range(nv): P = [tela(a / nu, b / nv) for a, b in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))]; m = med(P); cuad(s, *P, "bandera", (m[0] - lado, m[1], m[2]), "band_%d" % lado)

CHICAS = ("goma", "verde2", "arma", "metal", "metal2", "taco", "taco_l", "banda", "junta", "ambar2", "ambar3", "piloto", "correa", "espuma", "bidon", "verde3", "mastil", "llanta_o")
ESCALA = {**{k: .14 for k in ("bajo", "bajo2", "hondo", "goma_i")}, **{k: .22 for k in ("pozo",)}, **{k: .28 for k in CHICAS}, **{k: .42 for k in ("misil", "espejo", "tubo", "escape", "visor")}, **{k: 1.0 for k in ("matricula", "pegatina", "faro", "lente", "ambar")}, **{k: .80 for k in ("lado", "puerta", "frente", "malla", "bandera")}}
CURVAS, SUAVES = {"flanco", "banda", "misil", "mastil", "tubo", "escape", "goma"}, set()
LISAS = {"bajo", "bajo2", "hondo", "goma_i", "taco_l", "taco", "banda", "junta", "metal2", "arma", "ambar2", "ambar3", "misil", "mastil", "tubo", "escape", "goma", "metal", "correa", "espuma", "llanta_o", "piloto", "verde3"}          # un solo color: comparten sitio en el atlas
def normales(verts, tope=.80):
    """En las piezas redondas se promedian las normales de las caras vecinas, para que no se vean las facetas."""
    G_ = {}
    for v in verts:
        if v["pos"] in SUAVES: G_.setdefault(v["pos"], []).append(v)
    for L in G_.values():
        N = list({tuple(round(c, 4) for c in v["normal"]) for v in L}); R = [sg.norm(tuple(map(sum, zip(*[m for m in N if sg.dot(m, v["normal"]) > tope])))) for v in L]
        for v, n in zip(L, R): v["normal"] = n
def _area(P): n = (0, 0, 0); [n := sg.add(n, sg.cross(sg.sub(a, P[0]), sg.sub(b, P[0]))) for a, b in zip(P[1:], P[2:])]; return .5 * math.sqrt(sg.dot(n, n))
def build():
    s = sg.Ship(); HUESO[0] = BODY
    for f in (ruedas, bastidor, caja_, delante, parrilla, aro_techo, lanzador, antena): f(s)
    SUAVES.clear(); SUAVES.update(tuple(p) for f in s.faces if f["kind"] in CURVAS for p in f["pts"])
    for f in s.faces:
        f["esc"] = .80 if str(f["chart"])[:3] == "rue" else ESCALA.get(f["kind"], .56)
        if not f["chart"] and (f["kind"] in LISAS or _area(f["pts"]) < .010 * M * M and f["kind"] not in ("bandera", "faro", "matricula", "pegatina", "lente")): f["liso"] = True
    return s

# ----------------------------------------------------------------------------- pintura
VERDE = (84, 94, 66)                                       # el verde de los demas vehiculos del mod, tomado de fotos en sombra media
def tono(k, c=VERDE): return tuple(max(0, min(255, int(v * k))) for v in c)
LISOS = ("verde", "techo", "lado", "puerta", "frente", "llanta", "arco", "bidon", "tubo")
COLOURS = {k: VERDE for k in LISOS}
COLOURS.update({"verde2": tono(.88), "verde3": tono(.60), "escalon": tono(.84), "arco": tono(1.06), "llanta": tono(1.08), "llanta_o": tono(.62), "bidon": tono(.90), "tubo": tono(.96), "bajo": tono(.28), "bajo2": tono(.44), "pozo": tono(.40), "hondo": (20, 22, 19), "junta": (30, 31, 31), "cristal": (44, 54, 60), "goma": (34, 35, 36), "goma_i": (28, 28, 29), "flanco": (44, 44, 44), "banda": (30, 30, 30), "taco": (45, 44, 43), "taco_l": (32, 32, 32),
                "metal": (150, 152, 148), "metal2": (104, 108, 106), "arma": (40, 42, 42), "visor": (48, 54, 46), "mastil": (52, 57, 50), "misil": tono(.86), "espuma": (116, 118, 116), "malla": (40, 44, 34), "espejo": (150, 164, 172), "escape": (74, 66, 58), "faro": (208, 208, 200), "ambar": (206, 112, 40), "ambar2": (206, 96, 30), "ambar3": (150, 130, 60), "piloto": (158, 30, 28), "correa": (168, 162, 138),
                "matricula": (226, 225, 218), "pegatina": (196, 34, 36), "lente": (36, 34, 52), "lente2": (30, 32, 40), "bandera": (172, 26, 32)})
PLAIN, GRIME = set(COLOURS), 0.3
ROJO, GUALDA, NEGRO = (196, 34, 36), (236, 188, 30), (30, 33, 28)
LETRAS_ = {**LETRAS, "I": [[(.06, 0), (.06, 1)]], "O": LETRAS["0"], "N": [[(0, 0), (0, 1), (.50, 0), (.50, 1)]], "M": [[(0, 0), (0, 1), (.28, .35), (.56, 1), (.56, 0)]], "V": [[(0, 1), (.27, 0), (.54, 1)]], "A": [[(0, 0), (.27, 1), (.54, 0)], [(.11, .32), (.43, .32)]], "T": [[(0, 1), (.54, 1)], [(.27, 1), (.27, 0)]], "C": [[(.52, .84), (.40, 1), (.12, 1), (0, .84), (0, .16), (.12, 0), (.40, 0), (.52, .16)]],
           "B": [[(0, 0), (0, 1), (.38, 1), (.50, .88), (.50, .62), (.38, .52), (0, .52)], [(.38, .52), (.54, .40), (.54, .12), (.40, 0), (0, 0)]], "G": [[(.52, .84), (.40, 1), (.12, 1), (0, .84), (0, .16), (.12, 0), (.40, 0), (.52, .16), (.52, .46), (.30, .46)]], "R": [[(0, 0), (0, 1), (.40, 1), (.52, .88), (.52, .60), (.40, .48), (0, .48)], [(.26, .48), (.54, 0)]], "X": [[(0, 0), (.54, 1)], [(0, 1), (.54, 0)]], "U": [[(0, 1), (0, .14), (.12, 0), (.42, 0), (.54, .14), (.54, 1)]],
           "S": [[(.52, .84), (.40, 1), (.12, 1), (0, .86), (0, .64), (.12, .53), (.42, .47), (.54, .36), (.54, .14), (.42, 0), (.12, 0), (0, .16)]], "5": [[(.52, 1), (.04, 1), (.02, .56), (.38, .60), (.54, .44), (.54, .16), (.40, 0), (.12, 0), (0, .14)]], "2": [[(0, .84), (.12, 1), (.40, 1), (.52, .86), (.52, .64), (0, 0), (.54, 0)]], "4": [[(.38, 0), (.38, 1), (0, .26), (.56, .26)]]}
ANCHO = {" ": .28, "I": .14, "1": .34, "-": .24}
def rotulo(D, q, t, alto, ancho, col, w, u):
    """Letra encajada en su ancho. q(a, b): metros a lo largo y hacia arriba."""
    n = sum(ANCHO.get(c, .54) for c in t) + .24 * (len(t) - 1); e = (ancho - w) / n; x = 0; g = max(1, int(w * u))
    for c in t:
        for L in LETRAS_.get(c, []): P = [q(w / 2 + (x + a) * e, w / 2 + b * (alto - w)) for a, b in L]; D.line(P, fill=col, width=g, joint="curve"); [D.ellipse((p[0] - g / 2, p[1] - g / 2, p[0] + g / 2, p[1] + g / 2), fill=col) for p in P]
        x += ANCHO.get(c, .54) + .24
def extra(img, d, charts, density, to_px):
    """Detalle pintado a tres veces el tamano y reducido: juntas, tornillos, rejillas, marcas y desgaste."""
    import numpy as np
    K_ = 3; A = np.asarray(img.convert("RGB")).astype(np.float32); rng = np.random.default_rng(31); g = np.zeros(A.shape[:2], np.float32)
    for n, p in ((90, .035), (340, .028)): g += p * (np.asarray(Image.fromarray(rng.random((n, n)).astype(np.float32)).resize(img.size, Image.BICUBIC)) * 2 - 1)
    lona_ = Image.fromarray(np.clip(A * (1 + g[..., None]), 0, 255).astype(np.uint8)).resize((img.width * K_, img.height * K_), Image.NEAREST); pinta(ImageDraw.Draw(lona_), charts, density * K_, lambda c, p: tuple(v * K_ for v in to_px(c, p))); img.paste(lona_.resize(img.size, Image.BOX))
BORDES = {"lado", "puerta", "frente", "techo", "escalon", "arco", "bidon", "espejo"}
def distintivo(D, q, u):
    """Escudo de la Brigada «Guadarrama» XII en negro sobre verde: un carro entre dos ramas de laurel, y el rotulo de la unidad. q(a, b): metros a la derecha y hacia arriba."""
    poli = lambda L, c: D.polygon([q(*p) for p in L], fill=c); lin = lambda L, w, c=NEGRO: D.line([q(*p) for p in L], fill=c, width=max(1, int(w * u)), joint="curve"); arc = [(.083 * math.cos(w), -.045 + .100 * math.sin(w)) for w in (-math.pi * k / 14 for k in range(15))]; poli([(-.088, .128), (.088, .128)] + arc, tono(1.16)); lin([(-.083, .123), (.083, .123)] + arc + [(-.083, .123), (.083, .123)], .012)
    def hoja(a, b, w, l=.024, g=.0062): dx, dy = math.cos(w), math.sin(w); poli([(a, b), (a + l * .45 * dx - g * dy, b + l * .45 * dy + g * dx), (a + l * dx, b + l * dy), (a + l * .45 * dx + g * dy, b + l * .45 * dy - g * dx)], NEGRO)
    for sx in (1, -1):                                    # dos ramas de laurel: hojas por pares a lo largo de un arco
        for k in range(6):
            w = -1.15 + .42 * k; a, b = .052 * math.cos(w), -.004 + .066 * math.sin(w); z = w + math.pi / 2
            for g in (-.55, .55): v = z + g; hoja(sx * a, b, v if sx > 0 else math.pi - v)
    lin([(-.024, -.070), (.024, -.070)], .006); poli([(-.030, -.022), (.030, -.022), (.035, -.010), (.028, .002), (-.027, .002), (-.035, -.010)], NEGRO); poli([(-.015, .002), (.014, .002), (.009, .014), (-.011, .014)], NEGRO); lin([(.009, .009), (.038, .014)], .0045)
    lin([(-.096, -.255), (.096, -.255), (.096, -.178), (-.096, -.178), (-.096, -.255), (.096, -.255)], .007); rotulo(D, lambda a, b: q(-.082 + a, -.240 + b), "BCG BRI XII", .046, .164, NEGRO, .0075, u)
def pinta(D, charts, density, to_px):
    JU, rnd = tono(.46), random.Random(8); ch = {}
    for c in charts:
        key = str(c["key"]); ch[key] = c
        if c.get("liso"): continue
        u = density * M * c["k"]; lw = max(2, round(.008 * u)); q = lambda x, d, h, c=c: to_px(c, Q(x, d, h)); sx = -1 if key.endswith("-1") else 1; kind = c["faces"][0]["kind"]
        def linea(a, b, col=JU, w=1.0): D.line([q(*a), q(*b)], fill=col, width=max(1, int(lw * w)))
        def raya(L, col=JU, w=1.0): D.line([q(*p) for p in L], fill=col, width=max(1, int(lw * w)), joint="curve")
        def poli(L, col): D.polygon([q(*p) for p in L], fill=col)
        def punto(p, r=.010, col=tono(.66)): a = q(*p); g = r * u; D.ellipse((a[0] - g, a[1] - g, a[0] + g, a[1] + g), fill=col)
        def perno(p, r=.010): a = q(*p); g = r * u; D.ellipse((a[0] - g * 1.2, a[1] - g * .9, a[0] + g * 1.2, a[1] + g * 1.5), fill=tono(.58)); D.ellipse((a[0] - g, a[1] - g, a[0] + g, a[1] + g), fill=tono(.94)); D.ellipse((a[0] - g * .7, a[1] - g * .8, a[0] + g * .4, a[1] + g * .3), fill=tono(1.22))
        def presilla(f, a, b): raya([f(a - .020, b), f(a + .020, b)], tono(.50), 1.6); raya([f(a - .016, b - .010), f(a + .016, b - .010)], tono(1.14), .7)
        if kind in BORDES:                                                                          # cantos: filo gastado por fuera y sombra por dentro
            E = {}
            for f in c["faces"]:
                P = f["pts"]
                for a, b in zip(P, P[1:] + P[:1]): k = tuple(sorted((tuple(round(v, 2) for v in a), tuple(round(v, 2) for v in b)))); E[k] = E.get(k, 0) + 1
            for (a, b), n in E.items():
                if n == 1: D.line([to_px(c, a), to_px(c, b)], fill=tono(.80), width=int(lw * 2.0)); D.line([to_px(c, a), to_px(c, b)], fill=tono(1.14), width=max(1, int(lw * .8)))
        L = lambda d, h: (sx * sem(h), d, h)
        if key[:4] == "lab_":
            for P in P_BAJA.values(): raya([L(d + (-.010 if d < (P[0][0] + P[3][0]) / 2 else .010), h - (.010 if h < 1 else 0)) for d, h in [P[-1]] + P[:-1]], tono(.26), 2.6)
            raya([L(.497, 1.012), L(.718, HC)], tono(.20), 2.4); linea(L(2.94, HC - .004), L(4.24, HC - .004), tono(.66), 1.4); [presilla(L, 3.10 + .145 * k, 1.245) for k in range(8)]; [perno(L(2.955, .95 + .11 * k), .009) for k in range(5)]; [perno(L(4.215, .95 + .09 * k), .008) for k in range(6)]; [perno(L(d, .715), .009) for d in (1.15, 1.45, 1.72, 2.25, 2.55)]; linea(L(.86, .738), L(2.92, .738), tono(.70), 1.1)
            f = lambda a, b: q(*L((.760 if sx > 0 else .905) + sx * a, b)); rotulo(D, lambda a, b: f(a, 1.150 + b), "VAMTAC", .028, .145, NEGRO, .007, u); rotulo(D, lambda a, b: f(.030 + a, 1.095 + b), "ST5", .034, .085, NEGRO, .008, u)
            for _ in range(70): d, h = rnd.uniform(.9, 2.9) if rnd.random() < .5 else rnd.uniform(4.15, 4.24), .70 + abs(rnd.gauss(0, .07)); punto(L(d, h), rnd.uniform(.003, .009), tono(rnd.choice((.92, .98, 1.04)), (88, 90, 68)))
        elif key[:4] == "laa_":
            for P in P_ALTA.values(): raya([L(d + (-.010 if d < 1.9 and P[0][0] < 1.5 and d < 1.5 or P[0][0] > 1.5 and d < 2.4 else .010), h + (.010 if h > 1.88 else 0)) for d, h in P[1:] + P[:1]], tono(.26), 2.6)
            linea(L(2.94, HC + .004), L(4.23, HC + .004), tono(1.12), 1.0); [perno(L(2.955, 1.50 + .085 * k), .008) for k in range(6)]; [perno(L(4.215 - .0285 * k, 1.475 + .066 * k), .008) for k in range(3)]; linea(L(3.02, 1.560), L(4.16, 1.560), tono(.72), 1.0)
            for d, h in ((3.20, 1.800), (3.82, 1.625)): poli([L(d - .05, h - .045), L(d + .05, h - .055), L(d + .05, h + .045), L(d - .05, h + .055)], tono(.62)); raya([L(d - .03, h - .025), L(d + .03, h - .03), L(d + .03, h + .025), L(d - .03, h + .03), L(d - .03, h - .025)], tono(1.20), 1.2)
            [presilla(L, 1.15 + .30 * k, 2.000) for k in range(6)]
        elif key[:3] == "pub":
            i = int(key[3]); X = lambda d, h: (sx * (XL + .022), d, h); [presilla(X, d, 1.385) for d in ((1.16, 1.42, 1.78) if i == 0 else (2.24, 2.48, 2.78))]; P = [(a + (.045 if a < (1.4 if i == 0 else 2.4) else -.045), b + .045) for a, b in P_BAJA[i][:-2]]
            if i == 0: f = lambda a, b: q(*X(1.440 + sx * a, 1.130 + b)); distintivo(D, f, u)
            for _ in range(40): punto(X(rnd.uniform(*((.98, 1.86) if i == 0 else (2.07, 2.82))), .77 + abs(rnd.gauss(0, .045))), rnd.uniform(.003, .008), tono(rnd.choice((.92, .98, 1.04)), (88, 90, 68)))
        elif key[:3] == "pua":
            i = int(key[3]); d0, h0 = ((1.50, 1.475), (2.52, 1.545))[i]; raya([L(d0 + .052 * math.cos(w), h0 + .052 * math.sin(w)) for w in (2 * math.pi * k / 20 for k in range(21))], tono(.58), 1.2)
        elif key[:3] == "mar":
            i = int(key[3]); P = MARCO[i]; m = (sum(a for a, b in P) / 5, sum(b for a, b in P) / 5)
            for a, b in zip(P, P[1:] + P[:1]): [perno(L(m[0] + (z[0] - m[0]) * .945, m[1] + (z[1] - m[1]) * .90), .008) for z in ((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for t in (.04, .5))]
        elif kind == "cristal":
            W = [m3(p) for f in c["faces"] for p in f["pts"]]; a, b = [min(p[1] for p in W), max(p[1] for p in W)], [min(p[2] for p in W), max(p[2] for p in W)]
            if key[:3] == "cri": mm = lambda t, h: (sx * XL, a[0] + (a[1] - a[0]) * t, b[0] + (b[1] - b[0]) * h); raya([mm(.10, .92), mm(.90, .92)], (64, 78, 86), 2.4); [linea(mm(.30 + .09 * k, .62), mm(.16 + .09 * k, .30), (58, 70, 78), 2.0) for k in range(3)]
            else: xx = [min(p[0] for p in W), max(p[0] for p in W)]; mm = lambda t, h: (xx[0] + (xx[1] - xx[0]) * t, a[0] + (a[1] - a[0]) * h, b[0] + (b[1] - b[0]) * h); raya([mm(.06, .94), mm(.94, .94)], (66, 82, 92), 2.6); [linea(mm(.34 + .06 * k, .75), mm(.22 + .06 * k, .28), (60, 74, 84), 2.4) for k in range(4)]; raya([mm(.10, .08), mm(.90, .08)], (30, 38, 42), 3.0)
        elif key == "parab": pb = lambda x, h: (x, .885 + (h - 1.530) * .2212, h); [perno(pb(-.90 + .15 * k, 2.008), .008) for k in range(13)]; [perno(pb(-.98 + .14 * k, 1.552), .008) for k in range(15)]; [perno(pb(0, 1.62 + .08 * k), .008) for k in range(5)]; [perno(pb(s_ * (.985 - .24 * (h - 1.6) * .9), h), .008) for s_ in (1, -1) for h in (1.63, 1.73, 1.83, 1.93)]
        elif key == "capo":
            T = lambda x, d: (x, d, capo_h(d)); [(linea(T(s_ * .606, d0), T(s_ * .606, d1), tono(1.14), 1.2), linea(T(s_ * .598, d0), T(s_ * .598, d1), tono(.76), 1.0)) for s_ in (1, -1) for d0, d1 in ((-.46, .10), (.10, .60))]; linea(T(-.62, .80), T(.62, .80), tono(.56), 1.8); [perno(T(-.60 + .15 * k, .845), .008) for k in range(9)]
            for _ in range(60): punto(T(rnd.uniform(-.6, .6), rnd.uniform(-.4, .8)), rnd.uniform(.003, .010), tono(rnd.choice((.90, 1.08))))
        elif key == "rotcapo": f = lambda a, b: q(*mez((-.290 + a, N1[1], N1[2]), (-.290 + a, N2[1], N2[2]), .18 + b / .135)); rotulo(D, f, "VAMTAC", .078, .580, tono(.34), .016, u)
        elif key[:4] == "ale_": S_ = lambda d, h: (sx * 1.08, d, h); [presilla(S_, d, h) for d, h in ((-.10, 1.285), (.25, 1.33))]; linea(S_(-.44, 1.262), S_(.72, 1.512), tono(1.18), 1.2)
        elif key == "techo": T = lambda x, d: (x, d, 2.085); [perno(T(s_ * .87, 1.10 + .19 * k), .008) for s_ in (1, -1) for k in range(10)]; linea(T(-.88, 1.10), T(.88, 1.10), tono(.74), 1.2); linea(T(-.88, 2.92), T(.88, 2.92), tono(.74), 1.2); raya([T(-.80, 2.62), T(-.50, 2.62), T(-.50, 2.86), T(-.80, 2.86), T(-.80, 2.62)], tono(.60), 1.6)
        elif key[:5] == "tapa_": W = lambda x, t: sg.add(mez((x, 3.0, 2.085), (x, 4.125, 1.735), t), (0, 0, .02)); raya([W(sx * a, b) for a, b in ((.09, .14), (.74, .14), (.76, .82), (.09, .82), (.09, .14))], tono(.74), 1.2); [perno(W(sx * a, b), .010) for a in (.12, .42, .71) for b in (.17, .79)]
        elif key == "aro": [perno((RX + .540 * math.cos(w), RD + .540 * math.sin(w), 2.14), .009) for w in (2 * math.pi * k / 20 for k in range(20))]
        elif key == "porton": Y = lambda x, h: (x, 4.268, h); linea(Y(0, .93), Y(0, 1.41), tono(.34), 2.0); [perno(Y(s_ * a, h), .009) for s_ in (1, -1) for a in (.70, .05) for h in (.96, 1.16, 1.38)]
        elif key == "tra_b": Y = lambda x, h: (x, 4.25, h); [perno(Y(s_ * 1.065, h), .009) for s_ in (1, -1) for h in (.94, 1.06, 1.18, 1.30, 1.41)]
        elif key == "mallac":                                                                       # rejilla de la parrilla
            P = lambda x, h: (x, FR(h) + .022, h); [linea(P(-.72 + .020 * k, .90), P(-.72 + .020 * k, 1.26), tono(.78), .5) for k in range(73)]; [linea(P(-.72, .90 + .020 * k), P(.72, .90 + .020 * k), tono(.78), .5) for k in range(19)]
        elif key == "vientre": P = lambda x, t: mez((x, -.700, .585), (x, -.571, .386), t); R = [P(-.36, .22), P(.36, .22), P(.31, .80), P(-.31, .80)]; poli(R, tono(.32)); [linea(P(-.35 + .022 * k, .22), P(-.31 + .0195 * k, .80), tono(.66), .5) for k in range(33)]; [linea(P(-.35, .22 + .072 * k), P(.35, .22 + .072 * k), tono(.66), .5) for k in range(9)]; raya(R + R[:1], tono(.60), 1.4)
        elif key[:4] == "wal_":
            W = [(.540, -.705, .868), (1.011, -.535, .893), (1.010, -.497, .800), (.535, -.711, .640)]; P = lambda a, b: (lambda p: (sx * p[0], p[1], p[2]))(mez(mez(W[3], W[2], a), mez(W[0], W[1], a), b)); R = [P(.10, .44), P(.44, .32), P(.47, .74), P(.10, .78)]; poli(R, tono(.30)); [linea(P(.10 + .034 * k, .42 - .010 * k), P(.10 + .037 * k, .78), tono(.74), .6) for k in range(11)]; [linea(P(.10, .44 + .068 * k), P(.45, .33 + .082 * k), tono(.74), .6) for k in range(6)]; raya(R + R[:1], tono(.62), 1.2); [perno(P(a, b), .010) for a, b in ((.04, .15), (.04, .88), (.50, .20), (.95, .80), (.95, .25), (.49, .88))]
            if sx > 0: poli([P(.55, .42), P(.79, .36), P(.79, .96), P(.55, .96)], ROJO); poli([P(.55, .57), P(.79, .52), P(.79, .80), P(.55, .82)], GUALDA)
        elif key == "toro":                                                                         # cabeza de toro del fabricante
            P = lambda x, h: (x, FR(h) - .006, h); col = tono(.34); poli([P(-.016, 1.172), P(.016, 1.172), P(.011, 1.112), P(-.011, 1.112)], col)
            for s_ in (1, -1): raya([P(s_ * .012, 1.166), P(s_ * .036, 1.164), P(s_ * .046, 1.184), P(s_ * .040, 1.206)], col, 2.2)
        elif key[:4] == "asi_": P = lambda t, z: (sx * (.90 + .05 * t), 3.86 + .22 * t, 1.80 - .065 * t + z); [poli([P(a, .045), P(a + .30, .045), P(a + .30, .100), P(a, .100)], tono(.30)) for a in (.14, .56)]
        elif key == "pla": Y = lambda x, h: (x, -.700, h); [perno(Y(x, h), .010) for x in (-.50, -.32, .50) for h in (.61, .735)]
        elif key[:4] in ("far_",): pass
        elif key == "uro": P = lambda a, b: q(-.356 + a, -.878, .936 + b); rotulo(D, P, "URO", .036, .130, NEGRO, .010, u)
        elif key in ("matf", "mata"):
            y, a, h, e = (-.716, -.225, .592, 1) if key == "matf" else (4.345, .95, .655, -1); P = lambda x, b: (a + e * x, y, h + b); poli([P(0, 0), P(.044, 0), P(.044, .11), P(0, .11)], (34, 62, 150)); rotulo(D, lambda a_, b_: q(*P(.064 + a_, .017 + b_)), "ET 121488", .076, .440, (26, 26, 28), .0125, u); rotulo(D, lambda a_, b_: q(*P(.013 + a_, .012 + b_)), "E", .026, .018, (230, 230, 230), .004, u)
        elif key[:4] == "peg_": A, B, y = ((0, 0, 0), (.905, 1.045, 4.256))[int(key[4])]; h0, h1 = ((0, 0), (.920, 1.010))[int(key[4])]; poli([(A, y, h0 + (h1 - h0) * .27), (B, y, h0 + (h1 - h0) * .27), (B, y, h0 + (h1 - h0) * .73), (A, y, h0 + (h1 - h0) * .73)], GUALDA)
        elif key[:4] == "bid0" or key[:4] == "bid1":
            x0 = .665 + .205 * int(key[-1]) + (.170 if key[3] == "1" else 0); X = lambda d, h: (x0, d, h); raya([X(4.33, 1.50), X(4.55, 1.80)], tono(.64), 2.2); raya([X(4.55, 1.50), X(4.33, 1.80)], tono(.64), 2.2); raya([X(4.33, 1.50), X(4.55, 1.50), X(4.55, 1.80), X(4.33, 1.80), X(4.33, 1.50)], tono(.70), 1.4)
        elif key[:3] == "bom": W = [m3(p) for f in c["faces"] for p in f["pts"]]; m = med(W); amb = kind == "ambar"; r = max(math.dist(m, p) for p in W); punto(m, r * .98, (120, 122, 114) if not amb else (150, 78, 30)); punto(m, r * .80, (196, 197, 188) if not amb else (212, 122, 48)); punto((m[0], m[1], m[2] + r * .2), r * .34, (238, 238, 226) if not amb else (236, 166, 90))
        elif key[:4] == "led_": [punto(mez(med([m3(p) for p in c["faces"][0]["pts"][:2]]), med([m3(p) for p in c["faces"][0]["pts"][2:]]), t), .012, (150, 154, 150)) for t in (.5,)]
        elif key[:3] == "len": W = [m3(p) for f in c["faces"] for p in f["pts"]]; m = med(W); r = max(math.dist(m, p) for p in W); cols = ((58, 46, 78), (66, 78, 96), (92, 64, 70)) if key == "lenTrue" else ((40, 46, 54), (70, 78, 84), (104, 112, 116)); punto(m, r * .92, cols[0]); punto((m[0] + r * .1, m[1], m[2] + r * .1), r * .66, cols[1]); punto((m[0] + r * .22, m[1], m[2] + r * .25), r * .30, cols[2])
        elif key[:4] == "vis_":
            for f in c["faces"]: W = [m3(p) for p in f["pts"]]; [punto(mez(med(W), p, .84), .007, (104, 108, 104)) for p in W]
    ruedas_pinta(D, ch, to_px, density * M); bandera_pinta(D, ch, to_px, lambda u, v: Q(*tela(u, v)))
def ruedas_pinta(D, ch, to_px, u0):
    """Cara de fuera: flanco con aros y polvo, y disco verde con el desgaste de sus radios."""
    rnd = random.Random(5)
    for key, c in ch.items():
        if key[:3] != "rue": continue
        sx = -1 if "-1" in key else 1; j = int(key[3]); d = j * BAT; u = u0 * c["k"]; lw = max(2, round(.008 * u)); q = lambda r, w: to_px(c, Q(sx * 1.12, d + r * math.sin(w), RC + r * math.cos(w))); o = q(0, 0); fase = j * .7
        aro_ = lambda r, col, w: D.ellipse((o[0] - r * u, o[1] - r * u, o[0] + r * u, o[1] + r * u), outline=col, width=max(1, int(lw * w))); bola = lambda r, w, g, col: (lambda p: D.ellipse((p[0] - g * u, p[1] - g * u, p[0] + g * u, p[1] + g * u), fill=col))(q(r, w))
        for _ in range(360): r, w = rnd.uniform(.30, .45), rnd.uniform(0, 2 * math.pi); k = rnd.choice(((62, 59, 53), (70, 65, 57), (48, 48, 47))); D.line([q(r, w + .02 * i) for i in range(rnd.randint(3, 9))], fill=k, width=max(1, int(lw * rnd.uniform(.5, 1.6))))
        for r, col, w in ((.440, (68, 66, 62), 1.0), (.385, (66, 64, 61), .9), (.318, (64, 62, 60), 1.0), (.286, (26, 26, 26), 1.6)): aro_(r, col, w)
        aro_(.186, tono(.86), .8); aro_(.150, tono(1.20), .8); aro_(.046, tono(.60), 1.2)
        for k in range(4): w = fase + 2 * math.pi * (6 * k) / 24; bola(.200, w, .0095, tono(.56)); bola(.200, w + .60, .0095, tono(.56)); D.line([q(.055, w), q(.140, w)], fill=tono(1.20), width=max(1, int(lw * .7)))
