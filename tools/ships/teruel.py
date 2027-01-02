"""Lanzacohetes multiple Teruel (LCM 40) sobre camion Pegaso 3055 de cabina doble (Ejercito de Tierra, 1987-2011), para tools/shipgen.py.

Modelo nuevo, hecho de cero: sustituye la malla de la plantilla (un BM-13 Katiusha) y conserva su esqueleto y sus animaciones; solo cambian de
  sitio y de inclinacion los puntos de disparo, que se llevan a las bocas y a las culatas de tres tubos.
Todo se da en metros: x (+ = izquierda del vehiculo), d = distancia al primer eje (negativo hacia el frente) y h = altura sobre el eje de las ruedas
  (el suelo queda a -0,533). El lanzador va en sus propios ejes: x, u (de la culata a la boca) y t (hacia arriba de los tubos).

Escala: 30,42 unidades por metro con el Scale 0,12 de la plantilla, que equivale a las 36,5 con 0,1 de los demas blindados.
Medidas: seis fotos resueltas a la vez (error medio de 0,1 a 1,3 cm): el lanzador del Museo de Artilleria de Cartagena por cuatro lados, otro en una
  exposicion y el del Museo Militar de Canarias. La escala es la distancia entre los dos ejes de atras, 1,484 m; con ella sale la plataforma de 2,5 m.
Postura: la de tiro, con los cuatro gatos en el suelo, el lanzador mirando hacia la cabina y a 30 grados (el real llega a 55)."""
import math, random
from PIL import Image, ImageDraw
import shipgen as sg
from centauro import LETRAS
from pizarro import bandera_pinta

M, D0, SUELO = 30.42, 2.35, .533                         # unidades por metro, d que cae en el centro de la casilla y altura del origen sobre el suelo
XC, Y1, Z0 = 0.0, -D0 * 30.42, .7
BODY = "tank_bone_body"
def Q(x, d, h): return (XC + x * M, Y1 + d * M, Z0 + (h + SUELO) * M)
def m3(p): return ((p[0] - XC) / M, (p[1] - Y1) / M, (p[2] - Z0) / M - SUELO)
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

# ----------------------------------------------------------------------------- ruedas 13 R20
EJES = (0.0, 3.430, 4.914)
XR, RR, HR = .980, .555, .022                            # plano medio del neumatico, radio (medido en cuatro fotos) y altura de los ejes
def rueda(s, f, ch, seg=24, tacos=20, buje=True):
    """f(o, r, a): o hacia fuera desde el plano medio, r radio, a angulo desde arriba."""
    def vuelta(P, kind, chart=None, n=seg):
        for (o0, r0), (o1, r1) in zip(P, P[1:]):
            m = (o1 - o0, r1 - r0); l = math.hypot(*m); nx, nr = -m[1] / l, m[0] / l
            for k in range(n):
                a, b = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n; w = (a + b) / 2; mo, mr = (o0 + o1) / 2, (r0 + r1) / 2; cara(s, [f(o0, r0, a), f(o0, r0, b), f(o1, r1, b), f(o1, r1, a)], kind, f(mo - nx * .05, mr - nr * .05, w), chart)
    vuelta([(.112, RR - .018), (.142, RR - .052), (.172, .435), (.168, .365), (.146, .306)], "flanco", ch); vuelta([(-.112, RR - .018), (.112, RR - .018)], "banda")
    vuelta([(-.146, .32), (-.172, .43), (-.145, RR - .050), (-.112, RR - .018)], "goma_i", None, 16); cara(s, [f(-.146, .32, 2 * math.pi * k / 16) for k in range(16)], "bajo", f(1, 0, 0))
    vuelta([(.146, .306), (.158, .296), (.138, .278)], "llanta", ch); vuelta([(.138, .278), (.030, .255), (.022, .190)], "llanta", ch); cara(s, [f(.022, .190, 2 * math.pi * k / seg) for k in range(seg)], "bajo2", f(-1, 0, 0))
    n = tacos; q = 2 * math.pi / n
    for lado in (1, -1):
        for k in range(n):
            w = q * (k + (.5 if lado < 0 else 0)); A = [(.010, w - q * .04), (.010, w + q * .42), (.155, w + q * .22), (.155, w - q * .40)]; T = [f(lado * o, RR + (-.028 if o > .1 else .002), a) for o, a in A]; B = [f(lado * (o + (.012 if o > .1 else 0)), RR - (.090 if o > .1 else .022), a) for o, a in A]; c = f(lado * .09, RR - .03, w)
            cara(s, T, "taco", c); [cara(s, [T[i], T[(i + 1) % 4], B[(i + 1) % 4], B[i]], "taco_l", c) for i in range(4)]
    if buje:                                              # tambor del reductor: dientes por fuera y ocho taladros en la tapa
        D = 20
        for k in range(D):
            a, b = 2 * math.pi * k / D, 2 * math.pi * (k + .55) / D; e = 2 * math.pi * (k + 1) / D; r0, r1 = .176, .194
            for p, g, r in ((a, b, r1), (b, e, r0)): cara(s, [f(.030, r, p), f(.030, r, g), f(.205, r, g), f(.205, r, p)], "buje", f(.1, r - .05, (p + g) / 2))
            [cara(s, [f(.030, r0, p), f(.030, r1, p), f(.205, r1, p), f(.205, r0, p)], "buje", f(.1, .185, p + g)) for p, g in ((a, .05), (b, -.05))]
        cara(s, [f(.205, r, 2 * math.pi * (k + z) / D) for k in range(D) for z, r in ((0, .194), (.55, .194), (.56, .176), (.99, .176))], "buje", f(0, 0, 0), ch + "b")
        tubo(s, f(.205, 0, 0), f(.216, 0, 0), .068, "buje", 14, .064, chart=None)
REP = (.640, 2.330, .375, math.radians(14))               # rueda de repuesto: centro e inclinacion; va tumbada bajo la plataforma, por la izquierda
def ruedas(s):
    for sx in (1, -1):
        for j, d in enumerate(EJES): rueda(s, lambda o, r, a, sx=sx, d=d, j=j: (sx * (XR + o), d + r * math.sin(a + j * .7), HR + r * math.cos(a + j * .7)), "rue%d_%d" % (j, sx))
    x, d, h, g = REP; c, e = math.cos(g), math.sin(g); rueda(s, lambda o, r, a: (x + r * math.cos(a) * c + o * e, d + r * math.sin(a), h - r * math.cos(a) * e + o * c), "rue9_1", 20, 20, False)

# ----------------------------------------------------------------------------- bastidor y bajos
def bastidor(s):
    [caja(s, sx * .36, sx * .46, -1.20, 5.90, .28, .54, "bajo") for sx in (1, -1)]; [caja(s, -.38, .38, d, d + .12, .32, .50, "bajo") for d in (-.9, 1.2, 2.3, 3.1, 4.1, 5.2)]
    caja(s, -.42, .42, -1.00, .80, .02, .40, "bajo"); caja(s, -.30, .30, .80, 1.35, -.02, .34, "bajo2"); caja(s, -.22, .30, 1.75, 2.45, -.05, .30, "bajo2"); caja(s, -1.00, 1.00, 1.80, 5.20, .54, .688, "bajo2")
    for a, b in ((1.35, 1.75), (2.45, 3.20), (3.65, 4.70)): tubo(s, (.05, a, .12), (.05, b, .06), .055, "bajo2", 8)
    tubo(s, (.25, 1.9, .05), (.20, .15, .02), .045, "bajo2", 7)
    for j, d in enumerate(EJES):
        tubo(s, (-.86, d, 0), (.86, d, 0), .085, "bajo2", 9); torno(s, (.10, d - .20, 0), (.10, d + .20, 0), [(0, .05), (.06, .17), (.20, .22), (.34, .17), (.40, .05)], "bajo2", 10)
        for sx in (1, -1):
            if j == 0: [caja(s, sx * .50, sx * .60, d - .55 + .09 * k, d + .55 - .09 * k, .10 + .020 * k, .118 + .020 * k, "bajo2") for k in range(5)]
            tubo(s, (sx * .70, d, .05), (sx * .70, d, .05001 + .12), .10, "bajo", 8)
    for sx in (1, -1): [caja(s, sx * .50, sx * .60, 4.17 - .72 + .07 * k, 4.17 + .72 - .07 * k, .13 + .020 * k, .148 + .020 * k, "bajo2") for k in range(6)]
    caja(s, -1.10, 1.10, -.74, 1.40, .68, .755, "bajo2"); caja(s, -1.18, 1.18, -1.36, -.75, .40, .70, "bajo")

# ----------------------------------------------------------------------------- parachoques, morro y visera
def delante(s):
    c = (0, -1.0, .6); A = [(-1.27, -.752), (-1.262, -1.085), (-1.186, -1.402), (1.186, -1.402), (1.262, -1.085), (1.27, -.752)]; top, baj, fon = .742, .463, .398
    for i, (a, b) in enumerate(zip(A, A[1:])):
        cara(s, [(*a, top), (*b, top), (*b, baj), (*a, baj)], "paragolpes", c, "parag" if i == 2 else "parl_%d" % (-1 if i < 2 else 1)); k = lambda p: (p[0] * .965, p[1] + .055 if p[1] < -1 else p[1] + .02, fon)
        cuad(s, (*a, baj), (*b, baj), k(b), k(a), "paragolpes", c)
    cara(s, [(*a, top) for a in A], "techo", c, "parag_t"); cara(s, [(a[0] * .965, a[1] + (.055 if a[1] < -1 else .02), fon) for a in A], "bajo", c)
    # chapa central, cabrestante y grilletes de remolque
    prisma(s, [(x, -1.412, h) for x, h in ((-.346, .700), (.356, .700), (.356, .385), (-.346, .385))], (0, .07, 0), "paragolpes", "verde2", "parc"); prisma(s, [(x, -1.34, h) for x, h in ((-.285, .395), (.315, .395), (.315, .175), (-.285, .175))], (0, .22, 0), "verde", "verde2")
    for x in (-.245, .255): prisma(s, [(x - .015, d, h) for d, h in ((-1.34, .285), (-1.43, .265), (-1.45, .190), (-1.43, .100), (-1.34, .095))], (.030, 0, 0), "verde2", "verde2", None, "verde2")
    for h in (.225, .135): tubo(s, (-.25, -1.410, h), (.26, -1.410, h), .030, "metal2", 10)
    for x in (-.415, .470):
        caja(s, x - .040, x + .040, -1.42, -1.15, .300, .380, "verde2"); argolla(s, (x, -1.440, .275), (1, 0, 0), .050, .014); tubo(s, (x - .060, -1.425, .338), (x + .060, -1.425, .338), .024, "verde2", 9)
    for k in range(11): a = -.415 + .885 * k / 10; h = .22 - .15 * (1 - ((k - 5) / 5) ** 2); argolla(s, (a, -1.445, h), (0, 1, 0) if k % 2 else (.3, .2, 1), .044, .012, "verde2", 6)
    [tubo(s, (x, -1.402, h), (x, -1.412, h), .013, "verde2", 6) for x in (-.43, -.50, .44, .51) for h in (.66, .50)]
    prisma(s, [(x, -1.415, h) for x, h in ((-1.045, .530), (-.547, .530), (-.547, .635), (-1.045, .635))], (0, .012, 0), "matricula", "verde2", "matf")
    for sx in (1, -1):
        # varillas de galibo y grilletes del costado
        X = 1.262; n = lambda x, d, h: (sx * x, d, h); V = [n(1.214, -1.345, .695), n(1.262, -1.160, .695), n(1.262, -1.160, .548), n(1.214, -1.345, .548)]; prisma(s, V, (-sx * .012, 0, 0), "verde2", "verde2"); [tubo(s, sg.add(mez(mez(V[0], V[1], a), mez(V[3], V[2], a), b), (-sx * .002, 0, 0)), sg.add(mez(mez(V[0], V[1], a), mez(V[3], V[2], a), b), (sx * .012, 0, 0)), .013, "verde2", 6) for a in (.12, .88) for b in (.14, .86)]
        tubo(s, n(1.248, -1.275, .560), n(1.260, -1.285, 1.650), .011, "varilla", 6, tapas=False); torno(s, n(1.260, -1.285, 1.645), n(1.260, -1.285, 1.715), [(0, .010), (.010, .026), (.035, .036), (.060, .026), (.070, .004)], "varilla", 9)
        prisma(s, [n(1.276, d, h) for d, h in ((-.974, .521), (-.852, .521), (-.852, .664), (-.974, .664))], (-sx * .016, 0, 0), "verde2", "verde2"); tubo(s, n(1.272, -.94, .610), n(1.325, -.94, .610), .026, "verde2", 9); tubo(s, n(1.312, -.955, .612), n(1.312, -.865, .612), .020, "verde2", 8); argolla(s, n(1.312, -.895, .565), (1, .1, 0), .042, .013)
        # faro lateral de guerra
        torno(s, n(1.05, -1.03, .92), n(1.145, -1.215, .92), [(0, .035), (.05, .062), (.19, .064), (.205, .070), (.222, .062)], "verde2", 14, None, (None, "faro_g")); prisma(s, [n(1.12, -1.06, .86), n(1.19, -1.16, .86), n(1.20, -1.17, 1.01), n(1.13, -1.07, 1.02)], (-sx * .01, 0, 0), "verde2", "verde2", None, "verde2"); prisma(s, [n(1.100, -1.215, 1.012), n(1.192, -1.166, 1.012), n(1.205, -1.225, 1.004), n(1.116, -1.275, 1.004)], (0, 0, -.008), "verde2", "verde2", None, "bajo2")
        # intermitente en su brazo de goma
        tubo(s, n(1.11, -1.075, 1.20), n(1.255, -1.145, 1.345), .016, "goma", 6); torno(s, n(1.255, -1.200, 1.360), n(1.255, -1.100, 1.360), [(0, .030), (.012, .036), (.062, .037), (.100, .034)], "goma", 10); tubo(s, n(1.255, -1.222, 1.360), n(1.255, -1.180, 1.360), .024, "ambar2", 10, .034); tubo(s, n(1.255, -1.125, 1.360), n(1.255, -1.085, 1.360), .036, "piloto", 10, .026)
MZ = [(1.030, .755, 1.315), (1.030, 1.315, 1.315)]
def morro(s):
    """Morro: frente con rejilla y huecos de los faros, costados en cuña, tejadillo y la visera blindada abatida hacia delante."""
    c = (0, -1.0, 1.1); Y = -1.212; F = lambda x, h, o=0: (x, Y - o, h); R = lambda x0, x1, h0, h1, k, ch=None: cara(s, [F(x0, h0), F(x1, h0), F(x1, h1), F(x0, h1)], k, c, ch)
    R(-1.030, 1.030, .745, .800, "frente", "morro"); R(-.700, .700, .800, .850, "frente", "morro"); R(-.700, .700, 1.250, 1.315, "frente", "morro"); cara(s, [F(-1.03, 1.315), F(1.03, 1.315), F(.52, 1.435), F(-.52, 1.435)], "frente", c, "morro"); cara(s, [F(x, h, .004) for x, h in ((-.40, 1.335), (.40, 1.335), (.40, 1.420), (-.40, 1.420))], "malla", c, "malla_s")
    for sx in (1, -1):
        p = lambda x, h, o=0: F(sx * x, h, o); cara(s, [p(.668, .850), p(.700, .850), p(.700, 1.250), p(.640, 1.250)], "frente", c, "morro")
        # hueco de los faros
        for a, b, z0, z1 in ((.700, .745, .800, 1.315), (.988, 1.030, .800, 1.315), (.745, .988, .800, .890), (.745, .988, 1.255, 1.315)): cara(s, [p(a, z0), p(b, z0), p(b, z1), p(a, z1)], "frente", c, "morro")
        I = [(.745, .890), (.988, .890), (.988, 1.255), (.745, 1.255)]; J = [(.775, .915), (.960, .915), (.960, 1.230), (.775, 1.230)]; cara(s, [p(x, h, -.09) for x, h in J], "hondo_v", c)
        for i in range(4): a, b = I[i], I[(i + 1) % 4]; e, g = J[i], J[(i + 1) % 4]; q = [p(*a), p(*b), p(*g, -.09), p(*e, -.09)]; cara(s, q, "verde2", sg.add(med(q), sg.sub(med(q), p(.866, 1.07, -.045))))
        f = lambda o: p(.866, .973, o); torno(s, f(-.09), f(.03), [(0, .060), (.05, .074), (.085, .080), (.100, .076), (.104, .056)], "verde2", 16); disco(s, f(.008), (0, -1, 0), .058, "faro", 16, "faro_%d" % sx)
        if sx < 0: g = lambda o: p(.833, 1.172, o); torno(s, g(-.09), g(.02), [(0, .050), (.06, .064), (.095, .064), (.100, .048)], "verde2", 14); disco(s, g(.004), (0, -1, 0), .050, "lente_n", 14, "faro_n")
        else: tubo(s, p(.866, 1.060, -.03), p(.866, 1.150, -.03), .016, "verde2", 6); caja(s, .800, .945, Y + .02, Y - .040 + .08, 1.140, 1.195, "verde2"); tubo(s, p(.872, 1.168, -.05), p(.872, 1.168, .020), .030, "verde2", 9, tapa="hondo")
        # rejilla en dos paños, con travesaño
        for z0, z1, n in ((.858, 1.040, 0), (1.075, 1.245, 1)): cara(s, [F(sx * x, h, -.035) for x, h in ((.035, z0), (.655 - .03 * n, z0), (.645 - .03 * n, z1), (.035, z1))], "malla", c, "malla_%d_%d" % (n, sx))
        caja(s, sx * .030, sx * .665, Y - .012, Y + .05, 1.040, 1.075, "verde2")
        # costado en cuña y su tejadillo
        L = [(sx * 1.030, Y, .745), (sx * 1.190, -.747, .745), (sx * 1.215, -.747, 1.511), (sx * 1.150, -.988, 1.452), (sx * 1.085, Y + .03, 1.318), (sx * 1.030, Y, 1.315)]; cuad(s, L[0], L[1], L[2], (sx * 1.030, Y, 1.315), "morro_l", c, "mol_%d" % sx)
        cuad(s, (sx * 1.030, Y, 1.315), (sx * 1.215, -.747, 1.511), (sx * .52, -.747, 1.530), (sx * .52, Y, 1.435), "techo", (0, -1, 1), "mot_%d" % sx)
        caja(s, sx * 1.005, sx * 1.045, -1.20, -1.13, 1.25, 1.450, "verde2")
        # visera: bisagras del lado de la cabina
        [tubo(s, (sx * x - .05, -.800, 1.548), (sx * x + .05, -.800, 1.548), .016, "verde2", 6) for x in (.35, 1.02)]
    caja(s, -.030, .030, Y - .022, Y + .05, .850, 1.255, "verde2"); cara(s, [(-.52, Y, 1.435), (.52, Y, 1.435), (.52, -.747, 1.530), (-.52, -.747, 1.530)], "techo", c, "mot_c"); cara(s, [F(x, h, -.10) for x, h in ((-.69, .80), (.69, .80), (.69, 1.28), (-.69, 1.28))], "hondo", c)
    V = [(-1.160, -1.385, 1.452), (1.160, -1.385, 1.452), (1.205, -.795, 1.556), (-1.205, -.795, 1.556)]; prisma(s, V, (0, .004, -.026), "techo", "verde2", "visera", "bajo2"); caja(s, -1.155, 1.155, -1.392, -1.372, 1.395, 1.455, "verde2")
    # defensa de tubo delante de los faros
    P = [(-1.030, .905), (-1.030, 1.245), (-.990, 1.265), (-.665, 1.345), (.665, 1.345), (.990, 1.265), (1.030, 1.245), (1.030, .905), (1.000, .878), (-1.000, .878), (-1.030, .905)]; z = -1.345; tubos(s, [(x, z if abs(x) < 1.02 else z + .03, h) for x, h in P], .015, "verde2", 6)
    [caja(s, x - .011, x + .011, z - .022, z + .022, .880, 1.340, "verde2", kinds={0: None, 2: None}) for x in (-.665, -.443, -.222, 0, .222, .443, .665)]
    for sx in (1, -1):
        for h in (1.235, 1.060): tubo(s, (sx * .665, z, h), (sx * 1.030, z + .02, h), .007, "verde2", 4, tapas=False)
        for x in (.785, .905): tubo(s, (sx * x, z + .01, .880), (sx * x, z + .01, 1.30 - (x - .785) * .2), .007, "verde2", 4, tapas=False)
        tubo(s, (sx * .70, z, 1.335), (sx * .70, Y, 1.335), .012, "verde2", 5)
    for x in (-.920, .015, .950): [tubo(s, (x + a * .065, z + .015, .880), (x + a * .040, z + .03, .815), .012, "verde2", 5) or tubo(s, (x + a * .040, z + .03, .815), (x + a * .065, z + .045, .745), .014, "verde2", 5) for a in (1, -1)]; tubo(s, (x - .045, z + .03, .815), (x + .045, z + .03, .815), .012, "verde2", 5)

# ----------------------------------------------------------------------------- cabina doble
XK, DF, DA, HB, HE = 1.220, -.747, 1.500, .750, 2.125     # semiancho, pared delantera y trasera, bajo y alero
PUERTAS = {1: ((-.690, .237, (-.575, .045), 1), (.462, 1.440, (.588, 1.110), 1)), -1: ((-.684, .244, (-.600, .050), 0), (.500, 1.325, (.640, 1.140), 1))}        # por lado: bordes, hueco de la ventana
def cabina(s):
    c = (0, .4, 1.4)
    for sx in (1, -1):
        X = lambda d, h, o=0, sx=sx: (sx * (XK + o), d, h); cara(s, [X(DF, HB), X(DA, HB), X(DA, HE + .012), X(DF, HE + .012)], "lado", c, "lado_%d" % sx)
        for i, (a, b, (v0, v1), _) in enumerate(PUERTAS[sx]):
            k = "pta%d_%d" % (i, sx); prisma(s, [X(d, h, .014) for d, h in ((a, .845), (b, .845), (b, 2.045), (a, 2.045))], (-sx * .016, 0, 0), "lado", "verde2", k); g = .055; z0, z1 = 1.480, 1.945
            V = lambda m, o: [X(d, h, o) for d, h in ((v0 + g - m * .4, z0 - m), (v1 - g + m * .4, z0 - m), (v1 + m, z0 + g - m * .4), (v1 + m, z1 - g + m * .4), (v1 - g + m * .4, z1 + m), (v0 + g - m * .4, z1 + m), (v0 - m, z1 - g + m * .4), (v0 - m, z0 + g - m * .4))]
            prisma(s, V(.035, .026), (-sx * .014, 0, 0), "junta", "junta", None); cara(s, V(0, .029), "cristal", c, "cri%d_%d" % (i, sx)); m = (v0 + v1) / 2; caja(s, sx * (XK + .029), sx * (XK + .034), m - .008, m + .008, z0, z1, "junta")
            # bisagras: liston con sus pernios, delante en las puertas de la izquierda y detras en las de la derecha; al otro lado, el asidero
            p, q = (a + .012, a + .085) if sx > 0 else (b - .085, b - .012); caja(s, sx * (XK + .010), sx * (XK + .036), p, q, .860, 2.035, "lado", charts={"l%d" % (sx > 0): "bis%d_%d" % (i, sx)}); e = q if sx > 0 else p
            [tubo(s, X(e, .925 + .172 * j, .040), X(e, .985 + .172 * j, .040), .020, "verde2", 6) for j in range(7)]
            y = b + .028 if sx > 0 else b + (.060 if i else .055); tubos(s, [X(y, 1.455, .005), X(y, 1.445, .060), X(y, 1.235, .060), X(y, 1.220, .005)], .012, "verde2", 6); caja(s, sx * XK, sx * (XK + .030), b - .030 if sx > 0 else y - .02, b + .004 if sx > 0 else y + .02, 1.300, 1.390, "verde2")
            tubos(s, [X(a + .10, .838, .030), X((a + b) / 2, .832, .034), X(b - .04, .842, .030)], .014, "verde2", 5)
        # estribo de chapa lagrimada sobre el guardabarros, canalon y gancho
        cuad(s, X(DF, .824), X(.600, .818), X(.672, .722, .046), X(DF, .722, .050), "rombo", c, "est_%d" % sx)
        caja(s, sx * XK, sx * (XK + .024), DF - .02, DA, HE, HE + .012, "verde2"); A, B = X(DF - .030, HE + .010, .018), X(DA, HE + .010, .018); C, D = X(DA, HE + .050, .016), X(DF - .030, HE + .050, .016); cara(s, [A, B, C, D], "techo", c, "ale_%d" % sx); E_, F_ = (sx * 1.135, DA - .03, 2.262), (sx * 1.135, -.655, 2.262); cara(s, [D, C, E_, F_], "techo", c, "alt_%d" % sx)
        cara(s, [D, F_, (0, -.655, 2.262), (0, DF - .030, HE + .050)], "techo", c, "tef_%d" % sx); [caja(s, sx * (XK + .002), sx * (XK + .045), d - .02, d + .02, 2.070, 2.095, "verde2") for d in (-.66,)]
        espejo(s, sx)
    cara(s, [(-1.238, DF - .030, HE + .010), (1.238, DF - .030, HE + .010), (1.236, DF - .030, HE + .050), (-1.236, DF - .030, HE + .050)], "techo", c, "tef"); cara(s, [(-1.238, DF - .030, HE + .010), (1.238, DF - .030, HE + .010), (1.238, DF + .02, HE + .010), (-1.238, DF + .02, HE + .010)], "bajo2", (0, 0, 2.3))
    cara(s, [(-1.135, -.655, 2.262), (1.135, -.655, 2.262), (1.135, DA - .03, 2.262), (-1.135, DA - .03, 2.262)], "techo", c, "techo_c"); cara(s, [(-1.236, DA, HE + .050), (1.236, DA, HE + .050), (1.135, DA - .03, 2.262), (-1.135, DA - .03, 2.262)], "techo", c, "techo_c2"); cara(s, [(-1.238, DA, HE), (1.238, DA, HE), (1.236, DA, HE + .05), (-1.236, DA, HE + .05)], "techo", c)
    # frente: luna de una pieza con su junta y dos limpias colgados de arriba
    cara(s, [(-XK, DF, HB), (XK, DF, HB), (XK, DF, HE + .012), (-XK, DF, HE + .012)], "frente", c, "frente"); g = .070
    V = lambda m, o: [(x, DF - o, h) for x, h in ((-1.065 + g - m * .4, 1.500 - m), (1.065 - g + m * .4, 1.500 - m), (1.065 + m, 1.500 + g - m * .4), (1.065 + m, 2.055 - g + m * .4), (1.065 - g + m * .4, 2.055 + m), (-1.065 + g - m * .4, 2.055 + m), (-1.065 - m, 2.055 - g + m * .4), (-1.065 - m, 1.500 + g - m * .4))]
    prisma(s, V(.030, .012), (0, .012, 0), "junta", "junta"); cara(s, V(0, .015), "cristal", c, "luna")
    for a, b in (((.700, 2.125), (.985, 1.755)), ((-.705, 2.125), (-.945, 1.700))): A, B = (a[0], DF - .035, a[1]), (b[0], DF - .045, b[1]); tubo(s, (a[0], DF, a[1]), (a[0], DF - .045, a[1]), .018, "metal2", 7); tubo(s, A, B, .008, "metal2", 4); z = (B[0] - A[0]) * .12; tubo(s, (B[0] - z * 2.2, DF - .030, B[2] + .20), (B[0] + z * 1.2, DF - .030, B[2] - .14), .009, "junta", 4)
    # pared de atras, con el marco de la trampilla, y conducto de aire de la esquina derecha
    cara(s, [(-XK, DA, HB), (XK, DA, HB), (XK, DA, HE + .012), (-XK, DA, HE + .012)], "verde", c, "tras"); prisma(s, [(x, DA + .035, h) for x, h in ((-.535, 1.800), (.435, 1.800), (.435, 2.108), (-.535, 2.108))], (0, -.035, 0), "verde", "verde2", "tramp"); [caja(s, a, b, DA + .035, DA + .060, h0, h1, "verde2") for a, b, h0, h1 in ((-.535, .435, 2.085, 2.108), (-.535, .435, 1.800, 1.823), (-.535, -.505, 1.80, 2.108), (.405, .435, 1.80, 2.108))]
    tubo(s, (-.02, DA + .05, 2.09), (.16, DA + .05, 1.83), .014, "verde2", 5); caja(s, .25, .42, DA + .05, DA + .10, 1.90, 2.06, "verde2"); tubo(s, (-.28, DA + .03, 1.845), (-.28, DA + .09, 1.845), .030, "verde2", 9)
    caja(s, -1.235, -1.080, 1.510, 1.700, .640, 2.420, "verde", charts={"l0": "con_l", 1: "con_t"}); caja(s, -1.225, -1.090, 1.300, 1.510, 2.300, 2.405, "verde", kinds={0: "malla", 3: "verde2"}); [tubo(s, (-1.238, 1.512, h), (-1.248, 1.512, h), .014, "verde2", 6) for h in (.95, 1.45, 1.95)]
    # aro de la ametralladora, a la derecha, con la MG3
    Y, X, R = -.10, -.700, .375; P = [(X + R * math.cos(w), Y + R * math.sin(w), 2.345) for w in (2 * math.pi * k / 22 for k in range(23))]
    tubo(s, (X, Y, 2.262), (X, Y, 2.295), R - .03, "verde2", 22, tapa="techo"); [caja(s, X + (R - .02) * math.cos(w) - .025, X + (R - .02) * math.cos(w) + .025, Y + (R - .02) * math.sin(w) - .025, Y + (R - .02) * math.sin(w) + .025, 2.262, 2.335, "verde2") for w in (.5, 2.1, 3.7, 5.3)]
    for a, b in zip(P, P[1:]): mix = lambda p, k, z: (X + (p[0] - X) * k, Y + (p[1] - Y) * k, p[2] + z); cc = mez(a, b, .5); [cara(s, L, "verde2", mix(cc, .97, .012)) for L in ([mix(a, 1.04, 0), mix(b, 1.04, 0), mix(b, 1.04, .03), mix(a, 1.04, .03)], [mix(a, 1.04, .03), mix(b, 1.04, .03), mix(b, .90, .03), mix(a, .90, .03)], [mix(a, .90, 0), mix(b, .90, 0), mix(b, .90, .03), mix(a, .90, .03)])]
    G_ = lambda x, d, h: (X + .02 + x, Y - .42 + d, 2.50 + h + d * -.10); tubo(s, (X + .02, Y - .36, 2.37), G_(0, -.02, -.02), .045, "verde2", 9, .030); caja(s, -.045, .045, -.06, .30, -.035, .045, "arma", f=G_); tubo(s, G_(0, -.05, .01), G_(0, -.62, .01), .026, "arma", 8); tubo(s, G_(0, -.62, .01), G_(0, -.70, .01), .016, "arma", 7, .024); caja(s, -.022, .022, .30, .56, -.05, .03, "arma", f=G_); caja(s, .05, .20, -.02, .16, -.10, .05, "verde2", f=G_); caja(s, -.012, .012, .14, .20, -.13, -.03, "arma", f=G_); caja(s, -.035, .035, -.03, .22, .045, .060, "arma", f=G_)
def espejo(s, sx):
    p = lambda x, d, h: (sx * x, d, h); tubos(s, [p(1.235, -.715, 2.035), p(1.330, -.690, 2.040), p(1.430, -.650, 1.985), p(1.432, -.645, 1.600), p(1.270, -.700, 1.400)], .010, "verde2", 5); caja(s, sx * XK, sx * (XK + .040), -.735, -.665, 1.365, 1.430, "verde2")
    w = (.94, .34) if sx > 0 else (.90, .44); q = lambda u, z, o: p(1.428 + w[0] * u - w[1] * o, -.625 + w[1] * u + w[0] * o, 1.762 + z); g = .020; A, B = .064, .112; R = [(-A + g, -B), (A - g, -B), (A, -B + g), (A, B - g), (A - g, B), (-A + g, B), (-A, B - g), (-A, -B + g)]; prisma(s, [q(u, z, 0) for u, z in R], sg.sub(q(0, 0, .045), q(0, 0, 0)), "verde", "verde2", "esp_%d" % sx, "espejo")

# ----------------------------------------------------------------------------- guardabarros, estribos y costados
def costados(s):
    for sx in (1, -1):
        p = lambda x, d, h, sx=sx: (sx * x, d, h); c = p(1.1, 0, .9); X = 1.248
        # guardabarros delantero: aleta con el arco de la rueda
        for L in ([(-.752, .722), (-.752, .308), (-.632, .308), (-.425, .616)], [(-.752, .722), (-.425, .616), (.395, .616), (.672, .722)], [(.672, .722), (.395, .616), (.601, .315), (.680, .315)]): cara(s, [p(X, *a) for a in L], "aleta", c, "ale%d" % sx)
        for a, b in (((-.632, .308), (-.425, .616)), ((-.425, .616), (.395, .616)), ((.395, .616), (.601, .315))): cuad(s, p(X, *a), p(X, *b), p(.80, *b), p(.80, *a), "bajo2", p(1, 0, 3))
        cara(s, [p(X, -.752, .722), p(X, .672, .722), p(1.268, .672, .722), p(1.268, -.752, .722)], "verde2", c); cara(s, [p(X, .680, .315), p(X, .672, .722), p(.85, .672, .722), p(.85, .680, .315)], "bajo2", p(1, 0, .5)); cara(s, [p(X, -.752, .308), p(X, -.632, .308), p(1.0, -.632, .308), p(1.0, -.752, .308)], "verde2", p(1.1, -.7, .5)); cara(s, [p(X, .601, .315), p(X, .680, .315), p(.85, .680, .315), p(.85, .601, .315)], "verde2", p(1, .64, .5))
        prisma(s, [p(x, .660, h) for x, h in ((.835, .330), (1.205, .330), (1.205, -.300), (1.170, -.345), (.835, -.345))], (0, .012, 0), "goma", "goma", "faldon_%d" % sx, "goma"); caja(s, sx * XK, sx * 1.08, .672, DA, .700, .752, "verde2")
        # escalera
        a, b = (.905, 1.245); [tubos(s, [p(1.205, d, .765), p(1.243, d, .735), p(1.243, d, .060)], .016, "verde2", 6) for d in (a, b)]; [caja(s, sx * 1.205, sx * 1.262, a, b, h, h + .020, "verde2") for h in (.425, .070)]; caja(s, sx * 1.20, sx * 1.235, a - .03, b + .03, .740, .800, "verde2")
        # calderin de aire
        d, h, r = (.78, .540, .155) if sx < 0 else (1.12, .525, .145); torno(s, p(.55, d, h), p(1.13, d, h), [(0, .02), (.03, r * .8), (.07, r), (.52, r), (.560, r * .86), (.580, r * .3)], "deposito", 14, None, (None, "deposito"))
        # aletas de delante de la segunda rueda
        L = [(3.115, .688), (2.800, .380), (2.800, .130)]; [cuad(s, p(1.205, *i), p(1.205, *j), p(.76, *j), p(.76, *i), "aleta", p(1, 3.4, .3), "ald_%d" % sx) for i, j in zip(L, L[1:])]; [cuad(s, p(1.205, *i), p(1.205, *j), p(.76, *j), p(.76, *i), "bajo2", p(1, 2.4, .8)) for i, j in zip(L, L[1:])]; prisma(s, [p(1.208, *i) for i in ((3.115, .688), (3.045, .688), (2.758, .400), (2.758, .130), (2.812, .130), (2.812, .380))], (-sx * .016, 0, 0), "verde2", "verde2", None, "verde2")
        tubo(s, p(1.245, 1.735, .640), p(1.262, 1.735, .640), .045, "ambar", 12)
        # aletas de detras de la tercera
        L = [(5.262, .702), (5.262, .640), (5.552, .165), (5.560, .145)]; q = [p(1.245, *i) for i in L]; r = [p(.760, *i) for i in L]
        [(cuad(s, q[i], q[i + 1], r[i + 1], r[i], "aleta", p(1, 5.0, .2), "alt%d" % sx), cuad(s, q[i], q[i + 1], r[i + 1], r[i], "bajo2", p(1, 6.2, .9))) for i in range(2)]; prisma(s, [p(1.246, *i) for i in ((5.262, .700), (5.300, .700), (5.615, .410), (5.615, .150), (5.552, .150), (5.552, .300), (5.262, .640))], (-sx * .014, 0, 0), "aleta", "verde2", "aln%d" % sx, "verde2"); tubo(s, p(1.248, 5.235, .662), p(1.264, 5.235, .662), .045, "ambar", 12); tubo(s, p(1.20, 5.62, .285), p(1.20, 5.66, .285), .036, "piloto", 10)
    # deposito de combustible, con sus dos flejes, por la derecha
    X0, X1, h0, h1, r = -1.225, -.760, .165, .665, .085; P = [(X1, h0)] + [(X0 + r - r * math.sin(w), h0 + r - r * math.cos(w)) for w in (math.pi / 2 * k / 3 for k in range(4))] + [(X0 + r - r * math.cos(w), h1 - r + r * math.sin(w)) for w in (math.pi / 2 * k / 3 for k in range(4))] + [(X1, h1)]; c = (-1, 2.35, .4)
    [cara(s, [(a[0], 1.905, a[1]), (a[0], 2.745, a[1]), (b[0], 2.745, b[1]), (b[0], 1.905, b[1])], "deposito", c, "dep") for a, b in zip(P, P[1:])]; [cara(s, [(x, d, h) for x, h in P], "deposito", c, "dep%d" % (d > 2)) for d in (1.905, 2.745)]
    for d in (2.135, 2.440):
        for a, b in zip(P[:-1], P[1:-1]): f = lambda z: (z[0] + (z[0] - X1) * .018, z[1] + (z[1] - .415) * .035); a, b = f(a), f(b); cara(s, [(a[0], d - .016, a[1]), (a[0], d + .016, a[1]), (b[0], d + .016, b[1]), (b[0], d - .016, b[1])], "verde2", c)
        caja(s, -1.18, -.76, d - .03, d + .03, .095, .150, "verde2")
    tubo(s, (-1.13, 2.60, .655), (-1.13, 2.60, .705), .050, "verde2", 12); [tubo(s, (-1.13, d, .70), (-1.215, d + .05, .600), .011, "verde2", 5) or tubo(s, (-1.215, d + .05, .600), (-1.235, d + .09, .545), .017, "goma", 6) for d in (2.66, 2.72)]
    caja(s, .42, .80, 2.05, 2.62, .56, .68, "bajo2")

# ----------------------------------------------------------------------------- plataforma y cajas
def plataforma(s):
    c = (0, 3.5, .7); D0_, D1, X = 1.753, 5.279, 1.245
    cara(s, [(-X, D0_, .750), (X, D0_, .750), (X, D1, .750), (-X, D1, .750)], "piso", c, "piso"); [cara(s, [(sx * X, D0_, .750), (sx * X, D1, .750), (sx * X, D1, .690), (sx * X, D0_, .690)], "canto", c, "can_%d" % sx) for sx in (1, -1)]; [cara(s, [(-X, d, .750), (X, d, .750), (X, d, .690), (-X, d, .690)], "canto", c) for d in (D0_, D1)]; cara(s, [(-X, D0_, .690), (X, D0_, .690), (X, D1, .690), (-X, D1, .690)], "bajo", c)
    for sx in (1, -1):
        a, b = sorted((sx * .575, sx * 1.240)); caja(s, a, b, 1.895, 2.785, .750, 1.300, "caja", kinds={0: None}, charts={"l%d" % (sx > 0): "caj_%d" % sx, 1: "cajt_%d" % sx, 3: "cajd_%d" % sx}); caja(s, a - .010, b + .010, 1.885, 2.797, 1.292, 1.335, "caja", charts={2: "cajs_%d" % sx}); tubo(s, (sx * 1.255, 2.20, 1.300), (sx * 1.255, 2.48, 1.300), .012, "verde2", 5); caja(s, sx * 1.24, sx * 1.262, 2.33, 2.36, 1.20, 1.30, "verde2")
        prisma(s, [(sx * 1.2465, d, h) for d, h in ((3.000, .700), (2.820, .700), (2.820, .742), (3.000, .742))], (-sx * .002, 0, 0), "rotulo", "rotulo", "rot_%d" % sx)
        # cestas portabidones
        for x, d in ((1.085, 3.215), (.800, 2.995)):
            [argolla(s, (sx * x, d, h), (0, 0, 1), .135, .009, "verde2", 14) for h in (.762, .905)]; [tubo(s, (sx * x + .135 * math.cos(w), d + .135 * math.sin(w), .755), (sx * x + .135 * math.cos(w), d + .135 * math.sin(w), .905), .008, "verde2", 5) for w in (.3, 1.57, 2.8, 4.0, 5.4)]; f = lambda w: (sx * x + .07 * math.cos(w), d, .905 + .075 * math.sin(w)); tubos(s, [f(math.pi * k / 6) for k in range(7)], .010, "verde2", 4)
    caja(s, -.500, .540, 1.895, 2.600, .750, .965, "caja", kinds={0: None}, charts={1: "cam_0"}); caja(s, -.380, .660 - .12, 1.895, 2.600, .975, 1.335, "caja", charts={1: "cam_1", 2: "cam_2"})
    # barra de remolque, apoyada en dos montantes sobre las cajas
    caja(s, -1.137, 1.054, 1.800, 1.895, 1.455, 1.575, "verde", charts={1: "bar_a", 2: "bar_s"}); [caja(s, x - .05, x + .05, 1.795, 1.900, 1.445, 1.590, "verde2") for x in (-.93, .85)]; [caja(s, x - .03, x + .03, 1.83, 1.89, 1.335, 1.455, "verde2") for x in (-.80, .76)]
    for e in (1, -1): X1 = 1.054 if e > 0 else -1.137; tubos(s, [(X1 - e * .16, 1.85, 1.590), (X1 + e * .06, 1.85, 1.598), (X1 + e * .165, 1.85, 1.560), (X1 + e * .195, 1.85, 1.515), (X1 + e * .165, 1.85, 1.470), (X1 + e * .06, 1.85, 1.432), (X1 - e * .16, 1.85, 1.440)], .018, "verde2", 7)
def gato(s, A, B, Z, h1, r=.125):
    """Gato: tubo de A hacia abajo, fuelle de goma y zapata nervada. B: fin del tubo; Z: centro de la zapata."""
    torno(s, A, B, [(0, r), (math.dist(A, B), r)], "gato", 14, None, ("gato", None)); L = math.dist(B, h1); n = 11; P = [(-.03, r + .006)]
    for k in range(n): P += [(L * (k + .15) / n, r + .002), (L * (k + .60) / n, r + .040)]
    torno(s, B, h1, P + [(L, r + .004)], "fuelle", 14); tubo(s, h1, (Z[0], Z[1], -.480), .075, "verde2", 10)
    x, d = Z; R = .200; g = -SUELO; tubo(s, (x, d, g), (x, d, g + .030), R, "verde2", 18); tubo(s, (x, d, g + .03), (x, d, g + .185), .085, "verde2", 10)
    for k in range(8): w = 2 * math.pi * k / 8; u = (math.cos(w), math.sin(w)); v = (-u[1] * .010, u[0] * .010); P = [(x + u[0] * a + v[0], d + u[1] * a + v[1], h) for a, h in ((.08, g + .03), (R - .005, g + .03), (R - .005, g + .150), (.15, g + .190), (.08, g + .190))]; prisma(s, P, (-2 * v[0], -2 * v[1], 0), "gato", "gato", None, "gato")
def trasera(s):
    c = (0, 5.8, .5)
    for sx in (1, -1):
        p = lambda x, d, h: (sx * x, d, h); gato(s, p(.665, 5.765, .800), p(.985, 5.775, .330), (sx * 1.215, 5.785), p(1.190, 5.785, -.265)); gato(s, p(1.010, 1.500, .690), p(1.060, 1.505, .320), (sx * 1.145, 1.530), p(1.130, 1.525, -.265), .105)
        caja(s, sx * .93, sx * 1.11, 1.40, 1.60, .55, .70, "verde2"); tubos(s, [p(.52, 5.60, .78), p(.50, 5.52, .74), p(.50, 5.45, .62)], .022, "verde2", 6)
    # travesaño: cajon con los cantos en bisel
    A = [(-1.280, 5.632), (-1.305, 5.782), (-1.146, 5.932), (1.146, 5.932), (1.305, 5.782), (1.280, 5.632)]; I = [(-1.240, 5.632), (-1.262, 5.765), (-1.130, 5.890), (1.130, 5.890), (1.262, 5.765), (1.240, 5.632)]; t, b = .687, .412
    for i in range(5):
        cara(s, [(*A[i], t), (*A[i + 1], t), (*A[i + 1], b), (*A[i], b)], "cola", c, "cola%d" % i); cara(s, [(*A[i], t), (*A[i + 1], t), (*I[i + 1], t), (*I[i], t)], "verde2", c); cara(s, [(*I[i], t), (*I[i + 1], t), (*I[i + 1], b), (*I[i], b)], "verde2", sg.add((sum(A[i + j][0] for j in (0, 1)) / 2, sum(A[i + j][1] for j in (0, 1)) / 2, .5), (0, .2, 0))); cara(s, [(*A[i], b), (*A[i + 1], b), (*I[i + 1], b), (*I[i], b)], "bajo", c)
    caja(s, -1.13, 1.13, 5.60, 5.89, .42, .47, "bajo2"); caja(s, -1.20, 1.20, 5.30, 5.36, .42, .70, "bajo2")
    # escalon de chapa lagrimada
    extr(s, [(5.480, .795), (5.790, .776), (5.832, .680), (5.832, .60), (5.480, .60)], -.470, .470, "rombo", lado="verde2", kinds={2: None, 3: "bajo", 4: "bajo2"}, charts={0: "esc_a", 1: "esc_b"})
    # pasarela plegada hacia arriba: chapa con dos rejillas por lado
    y0, y1 = 5.945, 6.005; h0, h1 = .335, .662; caja(s, -.760, .760, y0, y1, h0, h1, "rombo", kinds={0: "verde2", 2: "verde2", 3: "bajo2", "l0": None, "l1": None}, charts={1: "pasa"})
    for sx in (1, -1):
        xs = [.760, .880, .995, 1.110]; hs = [h0, .445, .555, h1]; cara(s, [(sx * x, y0 + .006, h) for x, h in ((.76, h0), (1.11, h0), (1.11, h1), (.76, h1))], "hondo", (sx * .9, 5.5, .5))
        [caja(s, sx * (x - .010), sx * (x + .010), y0, y1, h0, h1, "verde2") for x in xs]; [caja(s, sx * .76, sx * 1.11, y0, y1, h - .009, h + .009, "verde2") for h in hs]; tubo(s, (sx * 1.045, y1 - .005, .405), (sx * 1.045, y1 + .022, .405), .036, "piloto", 12); caja(s, sx * .78, sx * .99, y1 - .002, y1 + .004, .338, .362, "rayas", charts={1: "ray_%d" % sx})
        caja(s, sx * 1.11, sx * 1.16, 5.94, 5.99, .600, .640, "verde2"); tubos(s, [(sx * 1.150, 5.965, .610), (sx * 1.155, 5.975, .30), (sx * 1.145, 5.985, .120), (sx * 1.085, 6.000, .100), (sx * 1.070, 6.000, .300)], .014, "goma", 6); caja(s, sx * .84, sx * .88, 5.93, 5.98, .16, .42, "verde2")
    prisma(s, [(x, 5.935, h) for x, h in ((.260, .245), (.760, .245), (.760, .340), (.260, .340))], (0, -.012, 0), "matricula", "verde2", "mata"); tubo(s, (0, 5.90, .18), (0, 6.08, .18), .045, "verde2", 9); argolla(s, (0, 6.10, .18), (1, 0, 0), .055, .018, "verde2", 9); caja(s, -.16, .16, 5.80, 5.92, .05, .33, "verde2")

# ----------------------------------------------------------------------------- base giratoria y lanzador
EL = math.radians(30)                                     # elevacion
DP, HP, UP, TP = 5.533, 1.086, .251, -.481                # eje de elevacion: en el camion (d, h) y en el lanzador (u, t)
DT = 4.567                                                # eje de giro
def G(x, u, t):
    a, b = u - UP, t - TP; return (x, DP - a * math.cos(EL) + b * math.sin(EL), HP + a * math.sin(EL) + b * math.cos(EL))
PX, X0, PT, LT = .200, .188, .221, 3.629                  # tubos: paso a lo ancho, primera columna, paso a lo alto y boca
OCT = [(.149, .814), (1.019, .814), (1.146, .692), (1.146, -.034), (1.019, -.159), (.149, -.159), (.026, -.034), (.026, .692)]       # seccion del contenedor: x hacia fuera, t
UF, UR, UC = 3.149, .147, -.092                           # placa de bocas, final de la chapa y borde del cajon de culatas
def base(s):
    c = (0, DT, 1.0); ar = lambda r, h, w: (r * math.cos(w), DT + r * math.sin(w), h); tubo(s, (0, DT, .750), (0, DT, .800), 1.04, "verde", 32, chart=None, tapa="verde2"); tubo(s, (0, DT, .800), (0, DT, .875), .86, "bajo2", 32); tubo(s, (0, DT, .875), (0, DT, .950), .92, "verde", 32, tapa="verde2")
    L = [math.radians(57 + 71 * k / 10) for k in range(11)]                                        # pletina que protege la corona por detras
    for a, b in zip(L, L[1:]):
        for r, k, q in ((1.066, "verde2", 0), (1.052, "bajo2", 9)): cara(s, [ar(r, .850, a), ar(r, .850, b), ar(r, .915, b), ar(r, .915, a)], k, ar(q, .88, (a + b) / 2))
        cara(s, [ar(1.052, .915, a), ar(1.052, .915, b), ar(1.066, .915, b), ar(1.066, .915, a)], "verde2", ar(1.1, .5, a))
    for w in (L[0], L[-1]): tubo(s, ar(1.00, .880, w), ar(1.085, .880, w), .048, "verde2", 10)
    for k in (1, 4, 7, 9): a = L[k]; tubo(s, ar(1.03, .790, a), ar(1.03, .912, a), .022, "verde2", 6)
    for x, d in ((.62, 3.42), (-.62, 3.42), (1.08, 3.66), (-1.08, 3.66), (.0, 3.36)): caja(s, x - .09, x + .09, d - .09, d + .09, .750, .785, "verde2"); tubo(s, (x, d, .785), (x, d, .850), .055, "verde2", 10); tubo(s, (x, d, .850), (x, d, .885), .030, "verde2", 6)
    for sx in (1, -1): tubo(s, (sx * .86, 3.50, .82), (sx * .86, 3.80, .82), .055, "verde2", 10); caja(s, sx * .78, sx * .94, 3.58, 3.72, .75, .80, "verde2")
    # bastidor: viga delantera, brazos en cuña con la articulacion de los cilindros, vigas laterales y orejetas de atras
    caja(s, -1.370, 1.370, 3.737, 3.905, .939, 1.117, "viga", charts={3: "vid_0", 2: "vid_2"}); caja(s, -1.02, 1.02, 3.905, 5.05, .945, .985, "bajo2"); caja(s, -1.02, 1.02, 4.94, 5.08, .955, 1.100, "viga")
    for sx in (1, -1):
        P = [(3.737, 1.117), (3.737, .939), (3.850, .800), (3.960, .775), (4.110, .775), (4.150, .860), (4.085, .985), (4.010, 1.117)]; [prisma(s, [(sx * x, d, h) for d, h in P], (-sx * .022, 0, 0), "viga", "verde2", "bra_%d" % sx if x > 1.3 else None, "viga") for x in (1.372, 1.212)]; caja(s, sx * 1.19, sx * 1.35, 3.76, 4.00, .82, .94, "bajo2")
        tubo(s, (sx * 1.180, 4.040, .848), (sx * 1.392, 4.040, .848), .074, "viga", 14); [tubo(s, (sx * 1.392, 4.040 + .045 * math.cos(w), .848 + .045 * math.sin(w)), (sx * 1.398, 4.040 + .045 * math.cos(w), .848 + .045 * math.sin(w)), .010, "verde2", 5) for w in (.5, 2.6, 4.7)]
        Q_ = [(3.905, 1.117), (3.905, .945), (4.95, .945), (5.20, .985), (5.20, 1.105)]; extr(s, Q_, sx * .965, sx * 1.120, "viga", charts={"l%d" % (sx > 0): "vil_%d" % sx}); extr(s, [(5.16, 1.110), (5.16, .985), (5.47, 1.005), (5.56, 1.012), (5.60, 1.050), (5.607, 1.100), (5.57, 1.150), (5.50, 1.160)], sx * 1.005, sx * 1.085, "viga"); tubo(s, (sx * .99, DP, HP), (sx * 1.215, DP, HP), .062, "verde2", 14)
    # cilindro equilibrador, de la base a la travesaña de delante
    A, B = (0, 4.70, 1.120), G(0, 1.90, -.34); torno(s, A, B, [(0, .06), (.05, .135), (.78, .135), (.82, .100), (.84, .062), (math.dist(A, B), .062)], "gato", 14, None, ("verde2", None)); caja(s, -.19, .19, 4.58, 4.80, .985, 1.16, "verde2")
    # motor de giro y caja de mandos, volante de punteria
    caja(s, 1.00, 1.215, 4.60, 5.02, .955, 1.060, "caja", charts={"l1": "mandos"}); caja(s, 1.02, 1.20, 4.62, 5.00, 1.060, 1.075, "verde2"); argolla(s, (1.335, 5.290, .955), (1, 0, 0), .128, .013, "verde2", 16); [tubo(s, (1.335, 5.290, .955), (1.335, 5.290 + .125 * math.cos(w), .955 + .125 * math.sin(w)), .010, "verde2", 5) for w in (1.57, 3.67, 5.76)]; tubo(s, (1.10, 5.290, .955), (1.360, 5.290, .955), .026, "verde2", 9); tubo(s, (1.335, 5.40, 1.010), (1.385, 5.40, 1.010), .016, "verde2", 7); caja(s, 1.02, 1.12, 5.20, 5.38, .87, 1.03, "verde2")
def armazon(s):
    """Bastidor que se levanta, con las placas donde basculan los cilindros."""
    g = lambda x, a, b: G(x, a, b)
    for sx in (1, -1):
        P = [(.150, -.215), (2.110, -.170), (2.125, -.355), (1.300, -.420), (.700, -.470), (.375, -.560), (.200, -.560), (.140, -.470)]
        n = len(P); c = g(sx * 1.11, 1.1, -.33); [cara(s, [g(sx * x, *p) for p in P], "viga", c, "lar_%d" % sx if x > 1.1 else None) for x in (1.170, 1.060)]; [cara(s, [g(sx * 1.170, *P[i]), g(sx * 1.060, *P[i]), g(sx * 1.060, *P[(i + 1) % n]), g(sx * 1.170, *P[(i + 1) % n])], "viga" if i else "techo", c) for i in range(n)]
        tubo(s, g(sx * 1.165, UP, TP), g(sx * 1.200, UP, TP), .070, "viga", 14); caja(s, sx * 1.170, sx * 1.215, 1.24, 1.37, -.330, -.235, "verde2", f=g); tubos(s, [g(sx * 1.182, a, b) for a, b in ((1.24, -.29), (1.05, -.27), (.80, -.315), (.45, -.300), (.24, -.335))], .009, "verde2", 5)
        V = [(1.499, -.197), (1.985, -.197), (1.960, -.330), (1.770, -.590), (1.690, -.590), (1.600, -.430)]; [prisma(s, [g(sx * x, a, b) for a, b in V], sg.sub(g(0, 0, 0), g(sx * .020, 0, 0)), "viga", "verde2", "gir_%d" % sx if x > 1.3 else None, "viga") for x in (1.345, 1.195)]
        for a, b in ((1.545, -.230), (1.930, -.230), (1.925, -.320), (1.870, -.400)): tubo(s, g(sx * 1.17, a, b), g(sx * 1.352, a, b), .016, "verde2", 7)
        tubo(s, g(sx * 1.170, 1.705, -.505), g(sx * 1.362, 1.705, -.505), .050, "verde2", 12)
        # cilindro de elevacion: vastago articulado en la base y tubo que sube con el bastidor
        F, Z = (sx * 1.272, 4.030, .848), g(sx * 1.272, 1.705, -.505); e = sg.norm(sg.sub(Z, F)); p = lambda k: sg.add(Z, sg.mul(e, k)); tubo(s, F, p(-.10), .043, "vastago", 14, tapas=False); torno(s, p(-.16), p(1.35), [(0, .056), (.02, .070), (.24, .070), (.26, .056), (1.51, .056)], "gato", 14, None, ("verde2", "gato")); tubo(s, sg.add(p(-.05), (0, .04, 0)), sg.add(p(-.05), (0, .20, -.03)), .055, "verde2", 12); tubo(s, sg.add(p(1.29), (0, .05, .02)), sg.add(p(1.29), (0, .10, .05)), .008, "verde2", 5)
        # anclajes de los contenedores
        for x in (.105, 1.030):
            for a, b in ((2.09, 2.24), (.20, .36)): caja(s, sx * (x - .075), sx * (x + .075), a, b, -.205 if a > 1 else -.215, -.170, "verde2", f=g); prisma(s, [g(sx * (x + .01), a + .02, -.170), g(sx * (x + .01), b - .02, -.170), g(sx * (x + .01), b - .05, -.070), g(sx * (x + .01), a + .05, -.070)], (-sx * .02, 0, 0), "verde2", "verde2", None, "verde2")
    caja(s, -1.185, 1.185, 1.985, 2.125, -.365, -.168, "viga", f=g, charts={1: "tra_f", 2: "tra_t", 0: "tra_b"}); caja(s, -1.06, 1.06, .190, .330, -.420, -.215, "viga", f=g); caja(s, -1.06, 1.06, 1.10, 1.20, -.390, -.240, "verde2", f=g); [caja(s, sx * .18, sx * .28, .33, 1.985, -.370, -.250, "verde2", f=g) for sx in (1, -1)]
    tubo(s, g(-1.06, .060, -.400), g(1.06, .060, -.400), .062, "verde2", 12); torno(s, g(-1.00, .060, -.400), g(-.50, .060, -.400), [(0, .062), (.02, .125), (.40, .125), (.43, .09), (.50, .062)], "gato", 14); torno(s, g(.30, .060, -.400), g(.72, .060, -.400), [(0, .062), (.02, .095), (.38, .095), (.42, .062)], "gato", 14); [caja(s, a, b, -.06, .06, -.345, -.215, "verde2", f=g, charts={3: "cx%d" % i}) for i, (a, b) in enumerate(((-.43, -.17), (.58, .84)))]
    # visor y palancas del apuntador, atras a la izquierda
    caja(s, 1.180, 1.300, .075, .250, -.325, -.190, "verde2", f=g); caja(s, 1.300, 1.306, .100, .225, -.305, -.210, "mandos", f=g); tubo(s, g(1.24, -.02, -.42), g(1.24, .24, -.42), .038, "arma", 10, tapa="lente_n"); tubo(s, g(1.24, .16, -.42), g(1.24, .16, -.33), .030, "arma", 8); tubo(s, g(1.315, .02, -.505), g(1.315, .22, -.505), .030, "metal2", 9); caja(s, 1.20, 1.33, .06, .18, -.56, -.45, "arma", f=g)
    for A, B in (((1.24, .36, -.28), (1.33, .48, -.42)), ((1.22, .05, -.245), (1.30, -.14, -.235)), ((1.20, -.02, -.33), (1.27, -.16, -.47))): tubo(s, g(*A), g(*B), .010, "verde2", 6); q = g(*B); torno(s, (q[0], q[1], q[2] - .035), (q[0], q[1], q[2] + .035), [(0, .008), (.015, .026), (.035, .032), (.055, .026), (.070, .008)], "arma", 8)
def contenedor(s, sx):
    """Un contenedor: cajon de 20 tubos (cinco columnas por cuatro filas), con las culatas al aire y las bocas asomando."""
    g = lambda x, u, t: G(sx * x, u, t); n = 8; cx = .586; ct = .33; nom = {0: "pot", 1: "poc", 2: "pol", 3: "poh", 4: "pob", 5: "poi", 6: "poj", 7: "pok"}; c = g(cx, 1.6, ct); I = [(cx + (x - cx) * .965, ct + (t - ct) * .962) for x, t in OCT]
    for i in range(n):
        a, b = OCT[i], OCT[(i + 1) % n]; kind = {2: "pod", 0: "pod_t"}.get(i, "pod_b" if i in (3, 4, 5) else "pod"); cara(s, [g(a[0], UR, a[1]), g(a[0], UF, a[1]), g(b[0], UF, b[1]), g(b[0], UR, b[1])], kind, c, "%s_%d" % (nom[i], sx)); cara(s, [g(a[0], UC, a[1]), g(a[0], UR, a[1]), g(b[0], UR, b[1]), g(b[0], UC, b[1])], kind, c, "r%s_%d" % (nom[i], sx))
        e, f = I[i], I[(i + 1) % n]; cara(s, [g(a[0], UC, a[1]), g(b[0], UC, b[1]), g(f[0], UC, f[1]), g(e[0], UC, e[1])], "borde", c); m = g((e[0] + f[0]) / 2, 0, (e[1] + f[1]) / 2); cara(s, [g(e[0], UC, e[1]), g(f[0], UC, f[1]), g(f[0], .045, f[1]), g(e[0], .045, e[1])], "verde2", sg.add(m, sg.sub(m, g(cx, 0, ct))))
    cara(s, [g(x, .045, t) for x, t in I], "placa_c", c, "plc_%d" % sx); cara(s, [g(x, UF, t) for x, t in OCT], "placa_b", c, "plb_%d" % sx)
    # nervios de la placa de bocas y faldillas de abajo
    for k in range(5): t = -.110 + PT * k; e = .085 if k in (0, 4) else 0; caja(s, sx * (.040 + e), sx * (1.132 - e), UF, UF + .018, t - .004, t + .004, "verde2", f=G)
    for k in range(6): x = X0 - PX / 2 + PX * k; e = .066 if k in (0, 5) else 0; caja(s, sx * (x - .004), sx * (x + .004), UF, UF + .018, -.150 + e, .805 - e, "verde2", f=G)
    [caja(s, sx * a, sx * b, UF - .09, UF + .012, -.200, -.155, "verde2", f=G) for a, b in ((.09, .20), (.94, 1.07))]
    S = 14
    for i in range(5):
        for j in range(4):
            x, t = X0 + PX * i, PT * j; an = lambda u, r, f0=0: [g(x + r * math.cos(w), u, t + r * math.sin(w)) for w in (2 * math.pi * (k + f0) / S for k in range(S))]
            def aro(A, B, kind, c_, ch=None): [cara(s, [A[k], A[(k + 1) % S], B[(k + 1) % S], B[k]], kind, c_(k), ch) for k in range(S)]
            ce = lambda u: (lambda k: g(x, u, t)); fu = lambda u: (lambda k: g(x + .5 * math.cos(2 * math.pi * (k + .5) / S), u, t + .5 * math.sin(2 * math.pi * (k + .5) / S)))
            # culata: aro claro, anima y cierre
            aro(an(.045, .083), an(0, .083), "aro_c", ce(.02)); aro(an(0, .083), an(0, .072), "aro_f", ce(.5)); aro(an(0, .072), an(.022, .072), "aro_i", fu(.01)); aro(an(.022, .072), an(.022, .062), "junta", ce(.5)); cara(s, an(.040, .063), "anima", g(x, .5, t))
            ult = i == (4 if sx < 0 else 0); gx, gt = (.062, -.088) if ult else (-.036, -.096); w = math.radians(-35 if ult else 28); k = lambda a, u, b: G(sx * x + gx + a * math.cos(w) - b * math.sin(w), u, t + gt + a * math.sin(w) + b * math.cos(w)); caja(s, -.030, .030, -.030, .045, -.020, .022, "cierre", f=k, kinds={1: None}); tubo(s, k(-.014, -.030, .004), k(-.014, -.056, -.012), .007, "metal2", 3, tapas=False)
            # boca: tubo, collarin y anima
            aro(an(UF, .077), an(3.230, .077), "tubo_b", ce(3.2)); aro(an(3.230, .077), an(3.565, .077), "tubo", ce(3.4)); aro(an(3.565, .077), an(3.570, .087), "tubo", ce(3.9)); aro(an(3.570, .087), an(LT, .087), "collar", ce(3.6)); aro(an(LT, .087), an(LT, .071), "collar", ce(3.0)); aro(an(LT, .071), an(3.420, .071), "boca_i", fu(3.5)); cara(s, an(3.420, .071), "tapon", g(x, 3.0, t))
    # caja lateral de los cohetes de instruccion y brazo de la tapa, con su engranaje
    X1, X2 = 1.120, 1.278; caja(s, sx * X1, sx * X2, .345, 1.332, .399, .941, "pod", f=G, charts={"l%d" % (sx > 0): "cjl_%d" % sx, 2: "cjt_%d" % sx, 1: "cjf_%d" % sx}); [caja(s, sx * 1.146, sx * 1.200, a, b, .378, .399, "verde2", f=G) for a, b in ((.36, 1.18),)]
    prisma(s, [G(sx * 1.290, u, t) for u, t in ((.442, .752), (.775, .752), (.775, .852), (.442, .852))], sg.sub(G(0, 0, 0), G(sx * .012, 0, 0)), "pod", "verde2", "trp_%d" % sx); tubo(s, G(sx * 1.290, .618, .800), G(sx * 1.312, .618, .800), .016, "verde2", 9); [caja(s, sx * 1.278, sx * 1.300, u - .035, u + .035, .850, .870, "verde2", f=G) for u in (.52, .71)]
    T = [(.342, .898), (-.060, .898), (-.118, .880), (-.145, .835), (-.140, .795), (-.092, .670), (-.092, .480), (-.075, .458), (.342, .452)]; prisma(s, [G(sx * X2, u, t) for u, t in T], sg.sub(G(0, 0, 0), G(sx * .135, 0, 0)), "pod", "pod", "tap_%d" % sx, "verde2"); torno(s, G(sx * 1.26, -.080, .838), G(sx * 1.292, -.080, .838), [(0, .045), (.022, .045), (.022, .030), (.010, .028)], "verde2", 14); disco(s, G(sx * 1.279, -.080, .838), (sx, 0, 0), .030, "hondo", 12, atras=.05); disco(s, G(sx * 1.281, .035, .745), (sx, 0, 0), .040, "verde2", 14, atras=.05)
    for t in (.690, .570): tubo(s, G(sx * 1.276, .300, t), G(sx * 1.294, .300, t), .036, "verde2", 12); [tubo(s, G(sx * 1.292, .300 + .022 * math.cos(w), t + .022 * math.sin(w)), G(sx * 1.299, .300 + .022 * math.cos(w), t + .022 * math.sin(w)), .007, "metal2", 5) for w in (.5, 2.6, 4.7)]
    tubo(s, G(0, -.030, .885), G(sx * 1.20, -.030, .885), .021, "verde2", 9); [tubo(s, G(sx * (x - .030), -.030, .880), G(sx * (x + .030), -.030, .880), .042, "verde2", 11) or caja(s, sx * (x - .028), sx * (x + .028), -.065, .010, .810, .870, "verde2", f=G) for x in (.16, .97)]
    # colector de abajo y mangueras de la culata
    extr(s, [(-.155, -.150), (-.040, -.150), (-.040, -.260), (-.155, -.235)], sx * .600, sx * .840, "verde2", f=G); tubo(s, G(sx * .70, -.10, -.250), G(sx * .70, -.10, -.330), .035, "verde2", 9)
    for k, a in enumerate((0, .030, .060)): tubos(s, suave([G(sx * (1.165 + .010 * k), .215 + a, .440), G(sx * (1.180 + .012 * k), .190 + a * .9, .300), G(sx * (1.172 + .010 * k), .120 + a, .100), G(sx * 1.160, .100 + a * .6, -.060), G(sx * 1.140, .080 + a * .4, -.240)], 2), .011, "verde2", 5)
    caja(s, sx * 1.146, sx * 1.172, .050, .100, -.060, .460, "verde2", f=G)
    if sx < 0:                                                                                      # escala plegada sobre el costado derecho
        h = lambda u, t, o=0: G(-1.212 - o, u, t)
        for u in (2.480, 2.795): tubo(s, h(u, -.030), h(u, .842), .014, "verde2", 7); [prisma(s, [G(-1.146, u - .018, t - .11), G(-1.212, u - .010, t - .05), G(-1.212, u - .010, t + .05), G(-1.146, u - .018, t + .09)], sg.sub(G(0, .02, 0), G(0, 0, 0)), "verde2", "verde2", None, "verde2") for t in (.070, .660)]
        [tubo(s, h(2.480, t), h(2.795, t), .012, "verde2", 6) for t in (.010, .405, .800)]; [caja(s, -1.160, -1.146, 2.43, 2.85, t - .012, t + .012, "verde2", f=G) for t in (-.020, .480)]
def suave(P, n=3):
    """Curva que pasa por los puntos (Catmull-Rom)."""
    P = [P[0]] + P + [P[-1]]; L = []
    for a, b, c, d in zip(P, P[1:], P[2:], P[3:]):
        for k in range(n): t = k / n; L.append(tuple(.5 * (2 * b[i] + (c[i] - a[i]) * t + (2 * a[i] - 5 * b[i] + 4 * c[i] - d[i]) * t * t + (3 * b[i] - a[i] - 3 * c[i] + d[i]) * t ** 3) for i in range(3)))
    return L + [P[-1]]
def mangueras(s):
    for L, r in (([G(.60, -.10, -.33), G(.45, -.16, -.46), G(.20, -.12, -.52), G(-.05, -.08, -.40)], .016), ([G(-.70, -.10, -.33), G(-.82, -.17, -.47), G(-.62, -.16, -.56), G(-.35, -.10, -.42)], .016), ([G(-.30, -.07, -.28), G(-.10, -.13, -.36), G(.15, -.13, -.33), G(.58, -.07, -.28)], .012), ([G(-.84, -.05, -.24), G(-1.02, -.10, -.34), G(-1.10, -.04, -.50), G(-1.05, .10, -.56)], .012), ([G(.84, -.05, -.24), G(1.00, -.10, -.30), G(1.13, -.06, -.46), G(1.18, .10, -.40)], .012)): tubos(s, suave(L, 3), r, "verde2", 6)

# ----------------------------------------------------------------------------- antena con la bandera
AN = (-1.262, -.900)
def tela(u, v):
    """Punto de la bandera: u del asta a la punta, v de abajo arriba. Mide 1,30 x 0,85 m, como la de los demas blindados; va en lo alto de la antena."""
    w = 2 * math.pi * (1.15 * u - .12 * v); return (AN[0] + .060 * math.sqrt(u) * math.sin(w), AN[1] + .012 + 1.255 * u, 3.130 + .85 * v - .16 * u ** 1.5 + .018 * u * math.cos(w))
def antena(s):
    x, d = AN; caja(s, x - .055, x + .060, d - .07, d + .07, .742, .960, "verde"); torno(s, (x, d, .960), (x, d, 1.190), [(0, .045), (.05, .045), (.06, .028), (.14, .036), (.16, .020), (.23, .014)], "arma", 10); tubo(s, (x, d, 1.19), (x, d, 4.020), .013, "arma", 6, .010)
    nu, nv = 10, 5
    for lado in (1, -1):
        for i in range(nu):
            for j in range(nv): P = [tela(a / nu, b / nv) for a, b in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))]; m = med(P); cuad(s, *P, "bandera", (m[0] - lado, m[1], m[2]), "band_%d" % lado)


# Salida de los cohetes. Los efectos de la plantilla traen su propio desfase en el juego (el humo de atras sale 9 unidades por detras del punto, el de
# delante 5 por delante y el cohete 10 por detras), y se descuenta aqui: 1 unidad del juego son 0,274 m. fire1, 4 y 7: cohete; 2, 5 y 8: humo de
# delante; 3 y 6: humo de atras (repaint_units.py reparte los efectos entre ellos).
UJ = 1 / (.12 * M)
def _sale(x, j, u, k): p = G(x, u, PT * j); return (p[0], p[1] + k * UJ, p[2])
PUNTOS = {}
for _n, (_x, _j) in zip((1, 4, 7), ((-.788, 3), (.388, 3), (.988, 2))): PUNTOS["fire%d" % _n] = _sale(_x, _j, LT, -10); PUNTOS["fire%d" % (_n + 1)] = _sale(_x, _j, LT, 5)
PUNTOS["fire3"], PUNTOS["fire6"] = _sale(-.588, 2, UC, -9), _sale(.588, 2, UC, -9)

CHICAS = ("goma", "verde2", "arma", "metal", "metal2", "taco", "taco_l", "banda", "junta", "varilla", "ambar", "ambar2", "aro_c", "aro_f", "aro_i", "cierre", "boca_i", "borde", "fuelle", "buje")
ESCALA = {**{k: .14 for k in ("bajo", "bajo2", "hondo", "hondo_v", "goma_i")}, **{k: .28 for k in CHICAS}, **{k: .42 for k in ("tubo", "collar", "anima", "tapon", "gato", "vastago", "espejo", "faro_g")}, **{k: 1.0 for k in ("matricula", "rotulo")}, **{k: .70 for k in ("lado", "frente", "pod", "placa_b", "placa_c", "malla", "paragolpes", "cola", "faro", "mandos", "bandera")}}
CURVAS, SUAVES = {"flanco", "banda", "llanta", "gato", "vastago", "tubo", "tubo_b", "collar", "fuelle", "deposito", "aro_c", "aro_i", "boca_i"}, set()
LISAS = {"bajo", "bajo2", "hondo", "hondo_v", "goma_i", "taco_l", "junta", "cierre", "metal2", "aro_c", "aro_f", "arma", "borde", "ambar2", "aro_i", "anima", "tubo", "tubo_b", "collar", "boca_i", "fuelle", "fuelle2", "buje", "goma", "varilla", "metal"}          # un solo color: comparten sitio en el atlas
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
    for f in (ruedas, bastidor, delante, morro, cabina, costados, plataforma, trasera, base, armazon): f(s)
    [contenedor(s, sx) for sx in (1, -1)]; mangueras(s); antena(s)
    SUAVES.clear(); SUAVES.update(tuple(p) for f in s.faces if f["kind"] in CURVAS for p in f["pts"])
    for f in s.faces:
        f["esc"] = .80 if str(f["chart"])[:3] == "rue" else ESCALA.get(f["kind"], .52)
        if not f["chart"] and (f["kind"] in LISAS or f["kind"] == "verde2" and _area(f["pts"]) < .012 * M * M): f["liso"] = True
    return s

# ----------------------------------------------------------------------------- pintura
VERDE = (100, 105, 76)                                      # verde de las fotos (LCM 40 y Cartagena), en sombra media
def tono(k, c=VERDE): return tuple(max(0, min(255, int(v * k))) for v in c)
LISOS = ("verde", "techo", "morro_l", "frente", "lado", "aleta", "paragolpes", "caja", "canto", "piso", "rombo", "deposito", "gato", "viga", "cola", "pod", "pod_t", "llanta", "espejo")
COLOURS = {k: VERDE for k in LISOS}
COLOURS.update({"verde2": tono(.93), "buje": tono(1.02), "pod_t": tono(1.06), "pod_b": tono(.66), "placa_b": tono(.80), "placa_c": tono(.74), "borde": tono(1.30), "bajo": tono(.30), "bajo2": tono(.46), "hondo": (22, 24, 20), "hondo_v": tono(.34), "tubo": tono(.86), "tubo_b": tono(.62), "collar": tono(.97), "fuelle2": (24, 25, 27), "boca_i": (92, 97, 108), "tapon": (70, 75, 86),
                "aro_c": tono(.92), "aro_f": (148, 150, 138), "aro_i": (104, 108, 108), "anima": (74, 80, 92), "cierre": (116, 126, 130), "junta": (28, 29, 29), "cristal": (38, 48, 52), "goma": (34, 34, 35), "goma_i": (28, 28, 29), "flanco": (42, 42, 42), "banda": (30, 30, 30), "taco": (50, 49, 47), "taco_l": (33, 33, 33), "fuelle": (38, 39, 42),
                "metal": (150, 152, 148), "metal2": (98, 102, 100), "vastago": (150, 156, 164), "arma": (40, 42, 42), "varilla": tono(.95), "malla": (30, 31, 26), "faro": (206, 206, 196), "faro_g": (58, 62, 58), "lente_n": (24, 26, 30), "ambar": (212, 108, 28), "ambar2": (196, 190, 176), "piloto": (160, 30, 28), "matricula": (226, 225, 218), "rotulo": (222, 216, 208), "rayas": (196, 60, 44), "mandos": (44, 48, 42), "bandera": (172, 26, 32)})
PLAIN, GRIME = set(COLOURS), 0.3
ROJO, GUALDA = (196, 34, 36), (236, 188, 30)
LETRAS_ = {**LETRAS, "2": [[(0, .84), (.12, 1), (.40, 1), (.52, .86), (.52, .64), (0, 0), (.54, 0)]], "4": [[(.38, 0), (.38, 1), (0, .26), (.56, .26)]], "N": [[(0, 0), (0, 1), (.50, 0), (.50, 1)]], "I": [[(.06, 0), (.06, 1)]], "O": LETRAS["0"]}
ANCHO = {" ": .28, "I": .14, "1": .34, "-": .24}
def rotulo(D, q, t, alto, ancho, col, w, u):
    """Letra encajada en su ancho. q(a, b): metros a lo largo y hacia arriba."""
    n = sum(ANCHO.get(c, .54) for c in t) + .24 * (len(t) - 1); e = (ancho - w) / n; x = 0; g = max(1, int(w * u))
    for c in t:
        for L in LETRAS_.get(c, [[(.06, .46), (.14, .46)]]): P = [q(w / 2 + (x + a) * e, w / 2 + b * (alto - w)) for a, b in L]; D.line(P, fill=col, width=g, joint="curve"); [D.ellipse((p[0] - g / 2, p[1] - g / 2, p[0] + g / 2, p[1] + g / 2), fill=col) for p in P]
        x += ANCHO.get(c, .54) + .24
def extra(img, d, charts, density, to_px):
    """Detalle pintado a tres veces el tamano y reducido: juntas, tornillos, rejillas, marcas y desgaste."""
    import numpy as np
    K_ = 3; A = np.asarray(img.convert("RGB")).astype(np.float32); rng = np.random.default_rng(31); g = np.zeros(A.shape[:2], np.float32)
    for n, p in ((90, .035), (340, .028)): g += p * (np.asarray(Image.fromarray(rng.random((n, n)).astype(np.float32)).resize(img.size, Image.BICUBIC)) * 2 - 1)
    lona_ = Image.fromarray(np.clip(A * (1 + g[..., None]), 0, 255).astype(np.uint8)).resize((img.width * K_, img.height * K_), Image.NEAREST); pinta(ImageDraw.Draw(lona_), charts, density * K_, lambda c, p: tuple(v * K_ for v in to_px(c, p))); img.paste(lona_.resize(img.size, Image.BOX))
BORDES = {"lado", "morro_l", "frente", "techo", "caja", "viga", "pod", "pod_t", "pod_b", "paragolpes", "cola", "aleta", "canto", "placa_b", "verde", "espejo", "placa_c"}
def emblema(D, q, u):
    """Escudo de la puerta: partido en rojo y azul oscuro, aspa de Borgoña en oro y un lanzador en gris. q(a, b): metros a la derecha y hacia arriba."""
    C_ = lambda e: [(-.100 * e, .130 - .012 * (1 - e) * 8), (.100 * e, .130 - .012 * (1 - e) * 8), (.100 * e, -.030), (.086 * e, -.085 * e), (.050 * e, -.118 * e), (0, -.132 * e), (-.050 * e, -.118 * e), (-.086 * e, -.085 * e), (-.100 * e, -.030)]
    poli = lambda L, c: D.polygon([q(*p) for p in L], fill=c); poli(C_(1), (232, 204, 34)); I = C_(.88); poli(I, (200, 52, 52)); poli([I[0], (.078, -.078)] + I[4:], (44, 42, 62))
    for sx in (1, -1):
        a, b = (-.072 * sx, .100), (.072 * sx, -.085); D.line([q(*a), q(*b)], fill=(236, 206, 40), width=max(1, int(.016 * u)))
        for k in range(7): t = k / 6; x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t; D.line([q(x - .012 * sx, y - .004), q(x + .012 * sx, y + .010)], fill=(236, 206, 40), width=max(1, int(.009 * u)))
    poli([(-.066, .030), (.052, .030), (.052, .008), (.020, -.004), (.066, -.042), (.052, -.056), (.004, -.012), (-.030, -.006), (-.036, .010), (-.066, .010)], (150, 146, 118))
def pinta(D, charts, density, to_px):
    JU, rnd = tono(.46), random.Random(8); ch = {}
    for c in charts:
        key = str(c["key"]); ch[key] = c
        if c.get("liso"): continue
        u = density * M * c["k"]; lw = max(2, round(.009 * u)); q = lambda x, d, h, c=c: to_px(c, Q(x, d, h)); sx = -1 if key.endswith("-1") else 1; kind = c["faces"][0]["kind"]
        def linea(a, b, col=JU, w=1.0): D.line([q(*a), q(*b)], fill=col, width=max(1, int(lw * w)))
        def raya(L, col=JU, w=1.0): D.line([q(*p) for p in L], fill=col, width=max(1, int(lw * w)), joint="curve")
        def poli(L, col): D.polygon([q(*p) for p in L], fill=col)
        def punto(p, r=.010, col=tono(.66)): a = q(*p); g = r * u; D.ellipse((a[0] - g, a[1] - g, a[0] + g, a[1] + g), fill=col)
        def perno(p, r=.011): a = q(*p); g = r * u; D.ellipse((a[0] - g * 1.2, a[1] - g * .9, a[0] + g * 1.2, a[1] + g * 1.5), fill=tono(.58)); D.ellipse((a[0] - g, a[1] - g, a[0] + g, a[1] + g), fill=tono(.94)); D.ellipse((a[0] - g * .7, a[1] - g * .8, a[0] + g * .4, a[1] + g * .3), fill=tono(1.2))
        def marco(f, a0, a1, b0, b1, r=.05, w=2.0): L = [f(a0 + r, b0), f(a1 - r, b0), f(a1, b0 + r), f(a1, b1 - r), f(a1 - r, b1), f(a0 + r, b1), f(a0, b1 - r), f(a0, b0 + r), f(a0 + r, b0)]; raya(L, tono(.62), w); raya([(p[0], p[1], p[2] - .008) for p in L], tono(1.16), w * .6)
        if kind in BORDES:                                                                          # cantos: filo gastado por fuera y sombra por dentro
            E = {}
            for f in c["faces"]:
                P = f["pts"]
                for a, b in zip(P, P[1:] + P[:1]): k = tuple(sorted((tuple(round(v, 2) for v in a), tuple(round(v, 2) for v in b)))); E[k] = E.get(k, 0) + 1
            for (a, b), n in E.items():
                if n == 1: D.line([to_px(c, a), to_px(c, b)], fill=tono(.78), width=int(lw * 2.2)); D.line([to_px(c, a), to_px(c, b)], fill=tono(1.14), width=max(1, int(lw * .8)))
        if kind in ("piso", "rombo"):                                                               # chapa lagrimada: rayitas cruzadas en damero
            for f in c["faces"]:
                W = [m3(p) for p in f["pts"]]; A_, e1, e2 = W[0], sg.sub(W[1], W[0]), sg.sub(W[-1], W[0]); l1, l2 = math.hypot(*e1), math.hypot(*e2); paso = .075 if kind == "piso" else .055
                for i in range(int(l1 / paso)):
                    for j in range(int(l2 / paso)):
                        a, b = (i + .5) * paso / l1, (j + .5) * paso / l2; z = .30 * paso * (1 if (i + j) % 2 else -1); P = lambda z_: tuple(A_[k] + e1[k] * (a + z_ / l1) + e2[k] * (b + abs(z) * (1 if z_ > 0 else -1) / l2) for k in range(3)); linea(P(-z), P(z), tono(1.24), .9); linea(tuple(v - (.004 if k == 2 else 0) for k, v in enumerate(P(-z))), tuple(v - (.004 if k == 2 else 0) for k, v in enumerate(P(z))), tono(.72), .5)
            if key == "piso":
                T = lambda x, d: (x, d, .75); [linea(T(-1.24, d), T(1.24, d), tono(.60), 1.6) for d in (2.84, 4.05)]; [punto(T(rnd.uniform(-1.2, 1.2), rnd.uniform(2.8, 5.2)), rnd.uniform(.006, .020), tono(rnd.choice((.84, .90, 1.08, 1.14)))) for _ in range(320)]
        if key[:5] == "lado_":
            X = lambda d, h: (sx * XK, d, h); [raya([X(a - .010, .835), X(b + .010, .835), X(b + .010, 2.055), X(a - .010, 2.055), X(a - .010, .835)], tono(.34), 2.2) for a, b, *_ in PUERTAS[sx]]; [perno(X(d, h), .008) for d in (.355,) for h in (1.0, 1.25, 1.5, 1.75, 2.0)]; [perno(X(1.47, .80 + .21 * k), .008) for k in range(7)]
        elif key[:3] == "pta":
            i = int(key[3]); a, b, (v0, v1), _ = PUERTAS[sx][i]; X = lambda d, h: (sx * (XK + .014), d, h); m0, m1 = (a + .13, b - .05) if sx > 0 else (a + .05, b - .13); marco(X, m0, m1, .895, 1.345); linea(X(a, 1.430), X(b, 1.430), tono(.60), 1.6)
            if i == 0: f = lambda a_, b_: q(*X((-.210 if sx > 0 else -.225) + sx * a_ * .85, (1.165 if sx > 0 else 1.200) + b_ * .80)); emblema(D, f, u)
        elif key == "frente": Y = lambda x, h: (x, DF, h); [perno(Y(x, 2.095), .009) for x in (-1.15, -.6, 0, .6, 1.15)]
        elif key == "techo_c": T = lambda x, d: (x, d, 2.262); [linea(T(x, -.62), T(x, 1.42), tono(.74), 1.4) for x in (-.18, .55)]; linea(T(-1.1, .46), T(1.1, .46), tono(.74), 1.4); raya([T(.14, .70), T(.90, .70), T(.90, 1.25), T(.14, 1.25), T(.14, .70)], tono(.60), 2.0); [punto(T(rnd.uniform(-1.1, 1.1), rnd.uniform(-.6, 1.4)), rnd.uniform(.004, .014), tono(rnd.choice((.86, .92, 1.08)))) for _ in range(160)]
        elif key == "visera": T = lambda x, t: mez((x, -1.385, 1.452), (x, -.795, 1.556), t); [linea(T(x, .03), T(x, .97), tono(.74), 1.4) for x in (-.40, .40)]; [perno(T(x, .92), .010) for x in (-1.1, -.9, -.45, -.25, .25, .45, .9, 1.1)]
        elif key == "morro":
            F = lambda x, h: (x, -1.212, h); [perno(F(x * k, h), .010) for x in (.725, 1.008) for k in (1, -1) for h in (.840, 1.275)]; linea(F(-1.03, .790), F(1.03, .790), tono(.60), 1.6); [linea(F(k * .715, .80), F(k * .715, 1.31), tono(.56), 1.6) for k in (1, -1)]; linea(F(-.70, 1.305), F(.70, 1.305), tono(.60), 1.4); [perno(F(x, 1.282), .009) for x in (-.55, -.2, .2, .55)]
        elif kind == "malla":                                                                       # rejilla de metal desplegado, con el rotulo del fabricante
            for f in c["faces"]:
                W = [m3(p) for p in f["pts"]]; x0, x1 = min(p[0] for p in W), max(p[0] for p in W); h0, h1 = min(p[2] for p in W), max(p[2] for p in W); y = W[0][1]; a, b = .026, .034
                for i in range(int((x1 - x0) / a) + 1):
                    for j in range(int((h1 - h0) / b) + 1): X_, H_ = x0 + a * (i + .5 * (j % 2)), h0 + b * j; raya([(X_, y, H_), (X_ + a / 2, y, H_ + b), (X_ + a, y, H_)], tono(.92), .55)
            if key == "malla_1_1":
                P = lambda a, b: (.490 + a, -1.177, 1.082 + b); col, w = tono(1.30), 1.6
                raya([P(0, 0), P(0, .045)], col, w); punto(P(0, .064), .007, col); raya([P(.062, .040), P(.046, .048), P(.030, .036), P(.030, .012), P(.046, 0), P(.062, .010)], col, w); raya([P(.064, .048), P(.064, 0)], col, w); raya([P(.108, .042), P(.094, .048), P(.084, .036), P(.106, .016), P(.096, 0), P(.082, .006)], col, w); raya([P(.156, .040), P(.142, .048), P(.128, .036), P(.128, .012), P(.142, 0), P(.156, .010)], col, w); raya([P(.158, .048), P(.158, 0)], col, w)
        elif key == "parag":
            Y = lambda x, h: (x, -1.402, h); poli([Y(.807, .612), Y(.939, .612), Y(.939, .698), Y(.807, .698)], ROJO); poli([Y(.807, .634), Y(.939, .634), Y(.939, .676), Y(.807, .676)], GUALDA)
        elif key == "matf" or key == "mata":
            y, a, h, e = (-1.415, -1.045, .530, 1) if key == "matf" else (5.935, .760, .245, -1); l = .498 if e > 0 else .500; z = .105 if e > 0 else .095; P = lambda x, b: (a + e * x, y, h + b); poli([P(0, 0), P(.046, 0), P(.046, z), P(0, z)], (34, 62, 150)); rotulo(D, lambda a_, b_: q(*P(.064 + a_, .016 + b_)), "ET-082992", z - .032, l - .090, (26, 26, 28), .0115, u); rotulo(D, lambda a_, b_: q(*P(.014 + a_, .012 + b_)), "E", .024, .018, (230, 230, 230), .004, u)
        elif key[:7] == "faldon_":
            P = lambda a, b: (sx * (1.170 - a), .660, -.300 + b) if sx < 0 else (1.170 - a, .660, -.300 + b)
        elif key[:4] == "dep" and False: pass
        elif key[:4] == "caj_": X = lambda d, h: (sx * 1.24, d, h); marco(X, 1.94, 2.74, .79, 1.25, .03, 1.2); [punto(X(rnd.uniform(1.9, 2.78), .76 + abs(rnd.gauss(0, .10))), rnd.uniform(.003, .008), tono(rnd.choice((.90, 1.07)))) for _ in range(40)]
        elif key[:4] == "rot_":
            P = lambda d, h: (sx * 1.2465, d, h); [poli([P(a, .702), P(a + .034, .702), P(a + .034, .740), P(a, .740)], (34, 34, 36)) for a in (2.826, 2.960)]; [raya([P(d + .008, .712), P(d - .008, .712), P(d - .008, .730), P(d + .008, .730)], ROJO, .8) for d in (2.890, 2.930)]
        elif key[:4] == "bar_": Y = lambda x, h: (x, 1.895, h); linea(Y(-1.12, 1.478), Y(1.04, 1.478), tono(.70), 1.2); linea(Y(-1.12, 1.552), Y(1.04, 1.552), tono(.72), 1.2)
        elif key == "tramp": Y = lambda x, h: (x, 1.535, h); raya([Y(-.49, 1.84), Y(.39, 1.84), Y(.39, 2.07), Y(-.49, 2.07), Y(-.49, 1.84)], tono(.55), 2.0)
        elif key[:4] == "pol_" or key[:5] == "rpol_":
            p = lambda u_, t: G(sx * 1.146, u_, t)
            if key[0] == "p":
                linea(p(UR, .202), p(UF, .202), tono(.60), 1.5); linea(p(UR, .194), p(UF, .194), tono(1.14), 1.0); [perno(p(UR + .08 + .1385 * k, .214), .008) for k in range(22)]; linea(p(2.02, .202), p(2.02, .690), tono(.74), 1.0); [perno(p(a, b), .007) for a in (.22, 1.55, 2.28, 3.07) for b in (.02, .46, .64)]
                poli([p(.285, -.005), p(.535, -.005), p(.535, .075), p(.285, .075)] if sx < 0 else [p(.285, .005), p(.540, .005), p(.540, .085), p(.285, .085)], (218, 214, 206)); y = -.005 if sx < 0 else .005; e = (lambda a: .535 - a) if sx > 0 else (lambda a: .285 + a); rotulo(D, lambda a, b: q(*p(e(.065 + a), y + .055 + b)), "ATENCION", .016, .125, ROJO, .003, u); [linea(p(e(.02), y + .012 + .013 * k), p(e(.22 - .04 * (k % 2)), y + .012 + .013 * k), (110, 108, 104), .5) for k in range(3)]
            else:
                poli([p(.120, .165), p(-.040, .165), p(-.040, .245), p(.120, .245)], (206, 206, 198)); poli([p(.114, .171), p(-.034, .171), p(-.034, .239), p(.114, .239)], (36, 38, 42)); poli([p(.120, -.020), p(-.030, -.020), p(-.030, .150), p(.120, .150)], (206, 206, 198)); poli([p(.114, -.014), p(-.024, -.014), p(-.024, .144), p(.114, .144)], (36, 38, 42)); [linea(p(.100, .126 - .014 * k), p(-.010 + .02 * (k % 3), .126 - .014 * k), (176, 176, 170), .6) for k in range(10)]; [linea(p(.06, .222 - .02 * k), p(-.02, .222 - .02 * k), (206, 206, 200), 1.0) for k in range(3)]
        elif key[:4] in ("pot_", "pob_"): i = .814 if key[2] == "t" else -.159; p = lambda x, u_: G(sx * x, u_, i); k = tono(.72) if key[2] == "t" else tono(.48); linea(p(.586, UR), p(.586, UF), k, 1.4); [linea(p(.16, u_), p(1.01, u_), k, 1.2) for u_ in (1.15, 2.15)]; [perno(p(x, UR + .10 + .20 * j), .007) for x in (.185, .985) for j in range(15)] if key[2] == "t" else None
        elif kind == "placa_c":
            p = lambda x, t: G(sx * x, .045, t)
            for i in range(5):
                for j in range(4): a = (X0 + PX * i, PT * j); punto(p(*a), .100, tono(.52)); rotulo(D, lambda m_, n_, a=a: q(*p(a[0] + (-1 if sx > 0 else 1) * 0 + (.052 - m_ if sx > 0 else .052 + m_), a[1] + .082 + n_)), str(1 + (i + 5 * (3 - j)) % 9), .026, .018, ROJO, .005, u)
            [linea(p(X0 - PX / 2 + PX * k, -.14), p(X0 - PX / 2 + PX * k, .79), tono(.94), 1.2) for k in range(1, 5)]; [perno(p(x, t), .014) for x in (.10, 1.075) for t in (.11, .55)]; [perno(p(x, .775), .014) for x in (.30, .89)]
        elif kind == "placa_b":
            p = lambda x, t: G(sx * x, UF, t)
            for i in range(5):
                for j in range(4): punto(p(X0 + PX * i, PT * j), .098, tono(.56)); punto(p(X0 + PX * i, PT * j), .088, tono(.40))
            [perno(p(.085, t), .014) for t in (.11, .33, .55)]
        elif key[:4] == "cjl_": p = lambda u_, t: G(sx * 1.278, u_, t); raya([p(.36, .415), p(1.317, .415), p(1.317, .926), p(.36, .926), p(.36, .415)], tono(.78), 1.0); [punto(p(rnd.uniform(.4, 1.3), rnd.uniform(.42, .92)), rnd.uniform(.003, .010), tono(rnd.choice((.88, 1.12)))) for _ in range(70)]
        elif key[:4] == "trp_": p = lambda u_, t: G(sx * 1.290, u_, t); marco(p, .456, .761, .764, .840, .012, 1.0)
        elif key[:4] == "tap_": p = lambda u_, t: G(sx * 1.278, u_, t); raya([p(.342, .745), p(.205, .745), p(.205, .895)], tono(.66), 1.5); raya([p(.225, .455), p(.225, .715), p(.200, .735), p(-.055, .735), p(-.085, .700)], tono(.62), 1.6); [perno(p(.245, .55 + .025 * k), .005) for k in range(4)]
        elif key[:4] == "gir_": p = lambda u_, t: G(sx * 1.345, u_, t); [perno(p(a, b), .014) for a, b in ((1.535, -.230), (1.935, -.230), (1.930, -.300), (1.900, -.365), (1.560, -.285), (1.575, -.345))]
        elif key[:4] == "lar_": p = lambda u_, t: G(sx * 1.170, u_, t); linea(p(.20, -.232), p(2.10, -.188), tono(1.12), 1.0); raya([p(.38, -.545), p(.70, -.455), p(1.30, -.405), p(2.12, -.345)], tono(.72), 1.2)
        elif kind == "viga" and key[:3] in ("vil", "vid", "bra"): [punto(mez(m3(c["faces"][0]["pts"][0]), m3(c["faces"][0]["pts"][2]), rnd.random()), rnd.uniform(.004, .010), tono(rnd.choice((.84, 1.12)))) for _ in range(24)]
        elif key == "mandos": p = lambda d, h: (1.215, d, h); poli([p(4.62, .965), p(5.00, .965), p(5.00, 1.052), p(4.62, 1.052)], tono(.90)); [punto(p(4.68 + .06 * k, 1.010), .013, (176, 176, 168) if k % 2 else (170, 50, 44)) for k in range(5)]
        elif key[:4] == "faro" and kind == "faro": x = sx * .866; p = lambda a, b: (x + a, -1.220, .973 + b); punto(p(0, 0), .058, (96, 98, 90)); punto(p(0, 0), .050, (176, 176, 166)); [linea(p(-.045 + .009 * k, -.02 - .02 * math.sin(math.pi * k / 10)), p(-.045 + .009 * k, .02 + .02 * math.sin(math.pi * k / 10)), (140, 142, 134), .6) for k in range(11)]; punto(p(0, .006), .014, (222, 220, 206))
        elif key[:4] == "ray_": p = lambda x, h: (sx * x, 6.009, h); [poli([p(.78 + .07 * k, .338), p(.815 + .07 * k, .338), p(.815 + .07 * k, .362), p(.78 + .07 * k, .362)], (214, 208, 198)) for k in range(3)]
    ruedas_pinta(D, ch, to_px, density * M); bandera_pinta(D, ch, to_px, lambda u, v: Q(*tela(u, v)))
def ruedas_pinta(D, ch, to_px, u0):
    """Cara de fuera: flanco con aros y polvo, llanta verde con sus ventanas, y tapa del reductor con ocho taladros."""
    rnd = random.Random(5)
    for key, c in ch.items():
        if key[:3] != "rue" or key[3] == "9": continue
        sx = -1 if "-1" in key else 1; d = EJES[int(key[3])]; u = u0 * c["k"]; lw = max(2, round(.009 * u)); q = lambda r, w: to_px(c, Q(sx * 1.15, d + r * math.sin(w), HR + r * math.cos(w))); o = q(0, 0); fase = int(key[3]) * .7
        aro_ = lambda r, col, w: D.ellipse((o[0] - r * u, o[1] - r * u, o[0] + r * u, o[1] + r * u), outline=col, width=max(1, int(lw * w))); bola = lambda r, w, g, col: (lambda p: D.ellipse((p[0] - g * u, p[1] - g * u, p[0] + g * u, p[1] + g * u), fill=col))(q(r, w))
        if key[-1] == "b":
            aro_(.190, tono(.66), 1.0); aro_(.172, tono(.80), 1.0); [bola(.126, fase + 2 * math.pi * k / 8, .024, tono(.32)) or bola(.126, fase + 2 * math.pi * k / 8, .017, tono(.50)) for k in range(8)]; aro_(.074, tono(.60), 1.6); continue
        for _ in range(380): r, w = rnd.uniform(.33, .51), rnd.uniform(0, 2 * math.pi); k = rnd.choice(((60, 57, 52), (68, 63, 56), (46, 46, 46))); D.line([q(r, w + .02 * i) for i in range(rnd.randint(3, 9))], fill=k, width=max(1, int(lw * rnd.uniform(.5, 1.6))))
        for r, col, w in ((.500, (66, 64, 61), 1.0), (.425, (64, 62, 60), .9), (.345, (62, 60, 58), 1.0), (.312, (26, 26, 26), 1.6), (.298, tono(1.16), 1.6), (.284, tono(.60), 1.4), (.208, tono(.52), 2.0)): aro_(r, col, w)
        for k in range(4): w = fase + math.pi * k / 2; D.line([q(.240, w + .22 * (i / 6 - .5)) for i in range(7)], fill=tono(.26), width=max(1, int(.036 * u)), joint="curve"); bola(.246, w + math.pi / 4, .012, tono(.30)); bola(.252, w + .42, .009, tono(.50)); bola(.252, w - .42, .009, tono(.50))
