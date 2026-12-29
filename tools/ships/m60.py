"""Carro de combate M60A3 TTS de la Infanteria de Marina, para tools/shipgen.py.

Modelo nuevo, hecho de cero: sustituye la malla de la plantilla y conserva su esqueleto y sus animaciones.
Todo se da en metros: x (+ = izquierda del carro), d = distancia a la primera rueda (negativo hacia el frente) y h = altura (el suelo esta en .03).

Escala: 40,556 unidades por metro con el Scale 0,09 de la plantilla, que equivale a las 36,5 con 0,1 de los demas blindados.
Medidas: seis fotos resueltas a la vez (error medio de .4 a 1,3 cm): dos del M60A3 710 del Ejercito, en El Goloso (tres cuartos delantero y trasero),
  dos de M60A3 TTS taiwaneses (costado y frente desde arriba) y dos de uno estadounidense, en Chillicothe (costado y popa). La escala es la distancia
  entre la primera rueda y la ultima (4,235 m) y el ancho publicado (3,63 m). La planta de la torre sale del dibujo del manual.
Detalle espanol, visto en fotos de los M60A3 de la Infanteria de Marina: lanzahumos de cuatro tubos en fila, ruedas de repuesto en la cesta, bidones de agua,
  eslabon de cadena de repuesto, letrero INFANTERIA DE MARINA en los cofres delanteros y emblema en la torre. La bandera de la antena es la misma de los
  demas blindados."""
import math, random
from PIL import Image, ImageDraw
import shipgen as sg
from centauro import LETRAS
from pizarro import bandera_pinta

M, EJET = 40.556, (0.0, 1.550)                           # unidades por metro y eje de la torre (x, d)
XC, Y1, Z0 = 0.0, -17.42 - EJET[1] * M, 3.0 - .03 * M
BODY, TURRET, GUN, REACH = "tank_bone_body", "tank_bone_turret", "tank_bone_gun", "tank_bone_reach"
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
    for x in (x0, x1): lado is not False and (lado or kind) and cara(s, [f(x, *p) for p in prof], lado or kind, c, (charts or {}).get("l%d" % (x > (x0 + x1) / 2)))
def caja(s, x0, x1, d0, d1, h0, h1, kind, f=None, **k): extr(s, [(d0, h0), (d1, h0), (d1, h1), (d0, h1)], x0, x1, kind, f=f, **k)
def prisma(s, P, e, kind, canto=None, chart=None, fondo=False):
    """Placa: poligono plano P y grueso e (vector hacia dentro)."""
    R = [sg.add(p, e) for p in P]; c = med(P + R); cara(s, P, kind, c, chart); fondo and cara(s, R, fondo if isinstance(fondo, str) else "bajo", c)
    for a, b, a1, b1 in zip(P, P[1:] + P[:1], R, R[1:] + R[:1]): cara(s, [a, b, b1, a1], canto or kind, c)
def tubo(s, a, b, r, kind, seg=8, r1=None, tapas=True, chart=None, tapa=None):
    ax = sg.norm(sg.sub(b, a)); u = sg.norm(sg.cross(ax, (0, 0, 1) if abs(ax[2]) < .9 else (1, 0, 0))); v = sg.cross(ax, u); r1 = r if r1 is None else r1; c = med([a, b])
    A, B = [[tuple(p[i] + g * (math.cos(w) * u[i] + math.sin(w) * v[i]) for i in range(3)) for w in (2 * math.pi * k / seg for k in range(seg))] for p, g in ((a, r), (b, r1))]
    for k in range(seg): cuad(s, A[k], A[(k + 1) % seg], B[(k + 1) % seg], B[k], kind, c, chart)
    if tapas: r > .004 and cara(s, A, tapa or kind, c); r1 > .004 and cara(s, B, tapa or kind, c)
def tubos(s, L, r, kind, seg=6, chart=None):
    for a, b in zip(L, L[1:]): tubo(s, a, b, r, kind, seg, None, False, chart)
def asa(s, a, b, v, g=.010, kind="verde2"): A, B = sg.add(a, v), sg.add(b, v); tubos(s, [a, A, B, b], g, kind, 5)
def interp(L, x):
    for a, b in zip(L, L[1:]):
        if x <= b[0]: return a[1] + (b[1] - a[1]) * max(0, x - a[0]) / (b[0] - a[0])
    return L[-1][1]

def mez(A, B, t): return tuple(a + (b - a) * t for a, b in zip(A, B))
def anillo(s, C, eje, R, r, e, kind, seg=14, borde=None):
    """Argolla plana: centro, eje, radio de fuera, radio del agujero y grueso."""
    ax = sg.norm(eje); u = sg.norm(sg.cross(ax, (0, 0, 1) if abs(ax[2]) < .9 else (1, 0, 0))); v = sg.cross(ax, u); f = lambda g, w, k: tuple(C[i] + g * (math.cos(w) * u[i] + math.sin(w) * v[i]) + k * ax[i] for i in range(3))
    for k in range(seg):
        a, b = 2 * math.pi * k / seg, 2 * math.pi * (k + 1) / seg; w = (a + b) / 2; m = f((R + r) / 2, w, 0)
        for z in (e / 2, -e / 2): cara(s, [f(r, a, z), f(R, a, z), f(R, b, z), f(r, b, z)], kind, m)
        cara(s, [f(R, a, -e / 2), f(R, b, -e / 2), f(R, b, e / 2), f(R, a, e / 2)], borde or kind, m); cara(s, [f(r, a, -e / 2), f(r, b, -e / 2), f(r, b, e / 2), f(r, a, e / 2)], borde or kind, m)
def rom(P0, P1, P2, P3, t):
    """Curva suave (Catmull-Rom) entre P1 y P2."""
    return tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3) for a, b, c, d in zip(P0, P1, P2, P3))
def suave(L, n):
    """Pasa por todos los puntos de L con n tramos entre cada dos."""
    o = []
    for i in range(len(L) - 1):
        a, b, c, d = L[max(0, i - 1)], L[i], L[i + 1], L[min(len(L) - 1, i + 2)]; o += [rom(a, b, c, d, k / n) for k in range(n)]
    return o + [tuple(L[-1])]

# ----------------------------------------------------------------------------- casco
def SEC(d, *P): return [(x, d, h) for x, h in P]
# Media seccion, del eje de arriba al de abajo: techo (0), canto del techo, hombro sobre el guardabarros, costado, costado bajo, canto de la panza y panza
SECC = [SEC(-1.360, (0, 1.070), (.60, 1.071), (1.045, 1.078), (1.045, 1.066), (1.020, 1.052), (.60, 1.045), (0, 1.044)),
        SEC(-1.000, (0, 1.236), (.60, 1.232), (1.055, 1.215), (1.050, 1.020), (.955, .830), (.60, .800), (0, .795)),
        SEC(-.600, (0, 1.422), (.62, 1.416), (1.075, 1.385), (1.055, 1.060), (.880, .650), (.560, .545), (0, .530)),
        SEC(-.330, (0, 1.545), (.66, 1.538), (1.085, 1.480), (1.055, 1.080), (.840, .590), (.550, .440), (0, .420)),
        SEC(-.040, (0, 1.665), (.74, 1.655), (1.105, 1.520), (1.055, 1.100), (.830, .580), (.540, .430), (0, .410)),
        SEC(.300, (0, 1.672), (1.02, 1.668), (1.240, 1.520), (1.055, 1.110), (.830, .580), (.540, .430), (0, .410)),
        SEC(.900, (0, 1.672), (1.20, 1.668), (1.330, 1.520), (1.055, 1.115), (.830, .580), (.540, .430), (0, .410)),
        SEC(1.600, (0, 1.672), (1.24, 1.668), (1.335, 1.520), (1.055, 1.115), (.830, .580), (.540, .430), (0, .410)),
        SEC(2.450, (0, 1.672), (1.14, 1.668), (1.310, 1.520), (1.055, 1.115), (.830, .580), (.540, .430), (0, .410)),
        SEC(2.900, (0, 1.672), (.98, 1.665), (1.150, 1.520), (1.055, 1.110), (.830, .580), (.540, .430), (0, .410)),
        SEC(4.300, (0, 1.660), (.98, 1.650), (1.130, 1.520), (1.040, 1.110), (.830, .600), (.540, .440), (0, .420)),
        SEC(5.000, (0, 1.660), (.94, 1.650), (1.040, 1.520), (.960, 1.100), (.820, .700), (.520, .520), (0, .505)),
        SEC(5.215, (0, 1.640), (.88, 1.630), (.900, 1.520), (.880, 1.100), (.800, .760), (.480, .575), (0, .565))]
def GLA(d): return 1.070 + .461 * (d + 1.360)            # altura del glacis en el eje
def casco(s):
    c = (0, 2, 1.1); L = SECC
    for sx in (1, -1):
        for A, B in zip(L, L[1:]):
            for i in range(6):
                P, S, R, T = [(sx * p[0], p[1], p[2]) for p in (A[i], A[i + 1], B[i + 1], B[i])]; dm = (A[0][1] + B[0][1]) / 2; k = "glacis" if i < 2 and dm < 0 else "cubierta" if i < 2 else "costado" if i < 4 else "bajo"
                ci = (0, dm, 1.1 if dm > -.9 else 1.06); ch = {"glacis": "glacis", "cubierta": "cub%d" % (dm > 2.6)}.get(k) or ("lat_%d_%d" % (sx, 0 if dm < 1.2 else 1 if dm < 3 else 2) if i in (2, 3) else "pro" if dm < -.3 else "panza_%d" % (dm > 2.6))
                if i > 3 and dm < -.3: k = "proa"
                cuad(s, P, S, R, T, k, ci, ch)
    for sx in (1, -1): A = SECC[0]; q = lambda i, sx=sx, A=A: (sx * A[i][0], A[i][1], A[i][2]); cuad(s, q(0), q(1), q(5), q(6), "glacis", (0, 0, 1.06)); cara(s, [q(1), q(2), q(3), q(4), q(5)], "glacis", (0, 0, 1.06))
    morro(s); conductor(s); [(faros(s, sx), guardabarros(s, sx), cofres(s, sx)) for sx in (1, -1)]; motor(s); popa(s); calefactor(s); telefono(s)
def morro(s):
    """Ganchos de remolque de la proa: oreja soldada y gancho."""
    for sx in (1, -1):
        X = sx * .815; extr(s, [(-1.330, .985), (-1.245, .985), (-1.100, .860), (-1.215, .850), (-1.345, .905)], X - .020, X + .020, "verde2"); tubos(s, [(X, -1.300, .915), (X, -1.335, .840), (X, -1.330, .760), (X, -1.280, .715), (X, -1.215, .735)], .026, "verde2", 7); tubo(s, (X - .055, -1.295, .905), (X + .055, -1.295, .905), .024, "verde2", 8)
def conductor(s):
    """Escotilla del conductor, sus tres periscopios, la campana de ventilacion y el tapon del otro lado."""
    C = (0, -.045); n = 20
    for r0, h0, r1, h1 in ((.315, 1.640, .310, 1.672), (.310, 1.672, .245, 1.692), (.245, 1.692, .110, 1.706)):
        for k in range(n): a, b = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n; g = lambda r, w, h: (C[0] + r * math.sin(w), C[1] + r * math.cos(w), h); cuad(s, g(r0, a, h0), g(r0, b, h0), g(r1, b, h1), g(r1, a, h1), "tapa", (0, C[1], 1.5), "tapa")
    cara(s, [(C[0] + .110 * math.sin(2 * math.pi * k / n), C[1] + .110 * math.cos(2 * math.pi * k / n), 1.706) for k in range(n)], "tapa", (0, 0, 1), "tapa")
    for x, w in ((-.385, .52), (0, 0), (.385, -.52)):
        o = (x, -.395 + .30 * abs(x)); g = GLA(o[1]); f = lambda u, v, h, o=o, w=w: (o[0] + u * math.cos(w) + v * math.sin(w), o[1] - u * math.sin(w) + v * math.cos(w), h)
        extr(s, [(-.055, g - .05), (-.055, g + .046), (.070, g + .066), (.095, g + .010)], -.135, .135, "verde2", kinds={0: "cristal"}, f=f)
    for a, b in (((.755, -.640), (.755, -.500)),):
        n = 8; W = [math.pi * i / n for i in range(n + 1)]; g = lambda w, d: (a[0] + .080 * math.cos(w), d, GLA(d) - .02 + (.095 if d < -.6 else .070) * math.sin(w))
        for u, v in zip(W, W[1:]): cuad(s, g(u, a[1]), g(v, a[1]), g(v, b[1]), g(u, b[1]), "verde2", (a[0], -.57, GLA(-.57) - .05))
        cara(s, [g(w, a[1] + .02) for w in W], "hondo", (a[0], 0, 1.5)); cara(s, [g(w, b[1]) for w in W], "verde2", (a[0], -1, 1.4))
    tubo(s, (-.800, -.200, 1.56), (-.800, -.215, 1.665), .032, "verde2", 8); tubo(s, (-.800, -.215, 1.665), (-.800, -.215, 1.700), .045, "verde2", 8)
def faros(s, sx):
    """Pie con dos faros, el arco que los protege y el refuerzo de delante del guardabarros."""
    p = lambda x, d, h: (sx * x, d, h); F = (.820, -1.110); tubo(s, p(F[0], F[1], 1.16), p(F[0], F[1], 1.245), .060, "verde2", 10); tubo(s, p(F[0], F[1], 1.245), p(F[0], F[1], 1.330), .030, "verde2", 8)
    for x, k in ((F[0] - .078, "faro"), (F[0] + .078, "faro_n")): tubo(s, p(x, F[1] + .070, 1.395), p(x, F[1] - .055, 1.395), .062, "verde2", 14, .070, chart=None, tapa="verde2"); cara(s, [p(x + .058 * math.cos(w), F[1] - .058, 1.395 + .058 * math.sin(w)) for w in (2 * math.pi * i / 14 for i in range(14))], k, p(x, 0, 1.395), "far_%d_%s" % (sx, k))
    A = [(.585, -1.115, 1.180), (.588, -1.215, 1.390), (.600, -1.225, 1.450), (.640, -1.225, 1.490), (.710, -1.220, 1.508), (.800, -1.210, 1.498), (.950, -1.195, 1.455), (1.060, -1.190, 1.408), (1.220, -1.190, 1.385)]
    cinta(s, [p(*a) for a in A], (0, .055, 0), (0, 0, .012), "verde2"); cinta(s, [p(.600, -1.150, 1.270), p(.600, -.985, 1.290)], (sx * .012, 0, 0), (0, 0, .045), "verde2")
    B = [(.985, -1.160, 1.160), (.985, -1.120, 1.300), (1.010, -1.100, 1.370), (1.060, -1.090, 1.405), (1.120, -1.090, 1.405)]; fleje(s, [p(*b) for b in B], (0, .075, .02), "verde2", p(1.10, -1.10, 1.20)); caja(s, sx * .905, sx * 1.045, -1.215, -1.085, 1.120, 1.190, "verde2")
def fleje(s, L, e, kind, dentro):
    """Chapa fina curvada, con sus dos caras. dentro: punto del lado concavo."""
    for a, b in zip(L, L[1:]): P = [a, b, sg.add(b, e), sg.add(a, e)]; m = med(P); cuad(s, *P, kind, dentro); cuad(s, *P, kind, sg.add(m, sg.sub(m, dentro)))
def cinta(s, L, e, g, kind, chart=None):
    """Pletina que sigue la linea L: e es el vector de su ancho y g el de su grueso."""
    for a, b in zip(L, L[1:]):
        P = [a, b, sg.add(b, e), sg.add(a, e)]; c = med(P + [sg.add(p, g) for p in P]); R = [sg.add(p, g) for p in P]; cuad(s, *P, kind, c, chart); cuad(s, *R, kind, c, chart); cuad(s, a, b, R[1], R[0], kind, c); cuad(s, P[3], P[2], R[2], R[3], kind, c)
    for a, k in ((L[0], -1), (L[-1], 1)): P = [a, sg.add(a, e), sg.add(sg.add(a, e), g), sg.add(a, g)]; q = L[1] if k < 0 else L[-2]; cara(s, P, kind, sg.add(med(P), sg.sub(q, a)))
GUA = [(-1.265, 1.335), (-1.100, 1.392), (-.900, 1.428), (-.620, 1.458), (-.250, 1.482), (.500, 1.496), (2.60, 1.504), (4.950, 1.520), (5.130, 1.520), (5.290, 1.492), (5.420, 1.437), (5.545, 1.352)]
def XI(d): return interp([(-1.265, 1.045), (-.60, 1.060), (.0, 1.080), (.30, 1.20), (2.45, 1.29), (2.90, 1.13), (4.30, 1.11), (5.08, 1.02), (5.545, 1.02)], d)       # canto de dentro del guardabarros
XF = 1.816
def guardabarros(s, sx):
    p = lambda x, d, h: (sx * x, d, h - (.095 * min(1, max(0, (d - 5.10) / .40)) * (XF - x) / .80 if 1.0 < x < XF else 0)); G = GUA
    for (a, h), (b, g) in zip(G, G[1:]):
        c = p(1.4, (a + b) / 2, .5); cuad(s, p(XI(a), a, h), p(XF - .025, a, h), p(XF - .025, b, g), p(XI(b), b, g), "guarda", c, "gua_%d" % sx); cuad(s, p(XF - .025, a, h), p(XF, a, h - .018), p(XF, b, g - .018), p(XF - .025, b, g), "guarda", c, "gua_%d" % sx)
        cuad(s, p(XF, a, h - .018), p(XF, a, h - .060), p(XF, b, g - .060), p(XF, b, g - .018), "guarda", p(1, (a + b) / 2, h), "gul_%d" % sx); cuad(s, p(XI(a), a, h - .020), p(XF, a, h - .060), p(XF, b, g - .060), p(XI(b), b, g - .020), "bajo2", p(1.4, (a + b) / 2, 3))
    a, h = G[-1]; cara(s, [p(XI(a), a, h), p(XF - .025, a, h), p(XF, a, h - .018), p(XF, a, h - .060), p(XI(a), a, h - .020)], "guarda", p(1.4, 0, h))
    N_ = [(d, h) for d, h in G if d < .1] + [(.10, 1.488)]                            # pared de dentro, del guardabarros al glacis
    for (a, h), (b, g) in zip(N_, N_[1:]): cuad(s, p(XI(a) + .004, a, h - .004), p(XI(b) + .004, b, g - .004), p(1.050, b, min(g - .02, GLA(b) - .10)), p(1.040, a, min(h - .02, GLA(a) - .10)), "guarda", p(1.5, (a + b) / 2, 1.3))
    # faldilla de goma de delante y su pletina
    T = [(-1.258, 1.348), (-1.330, 1.322), (-1.400, 1.245), (-1.425, 1.130)]
    for (a, h), (b, g) in zip(T, T[1:]):
        c = p(1.45, -1.0, 1.1); cuad(s, p(1.085, a, h), p(XF + .008, a, h), p(XF + .012, b, g), p(1.080, b, g), "goma", c, "fal_%d" % sx); cuad(s, p(1.085, a + .012, h - .012), p(XF + .008, a + .012, h - .012), p(XF + .012, b + .012, g), p(1.080, b + .012, g), "bajo", p(1.45, -2, 1.5))
        for x in (1.082, XF + .010): cara(s, [p(x, a, h), p(x, b, g), p(x, -1.262, g), p(x, -1.262, h)], "goma", p(1.45, a, 1.2))
    caja(s, sx * 1.085, sx * 1.80, -1.275, -1.235, 1.345, 1.362, "verde2")
    # pared de dentro del guardabarros trasero
    I = [(5.10, 1.522, 1.02), (5.30, 1.490, 1.02), (5.44, 1.428, 1.02), (5.545, 1.354, 1.02)]; J = [(5.10, .98, .84), (5.26, .92, .80), (5.40, .89, .775), (5.46, .92, .79)]
    for (a, b, c1, d1) in zip(I, I[1:], J, J[1:]): P = [p(q[2], q[0], q[1]) for q in (a, b, d1, c1)]; cuad(s, *P, "guarda", p(1.6, 5.3, 1.2), "gui_%d" % sx); cuad(s, *[sg.add(q, (sx * .015, 0, 0)) for q in P], "bajo2", p(.3, 5.3, 1.2))
def cofres(s, sx):
    """Cofre delantero, filtro de aire y cofre trasero de cada guardabarros, con las cartelas agujereadas."""
    p = lambda x, d, h: (sx * x, d, h); f = lambda x, d, h: (sx * x, d, h)
    def cofre(n, x0, x1, d0, d1, h0, h1):
        extr(s, [(d0, h0), (d1, h0), (d1, h1 - .028), (d0, h1 - .028)], x0, x1, "cofre", f=f, charts={0: None, "l1": "cof%d_%d" % (n, sx), "l0": "coi%d_%d" % (n, sx), 1: "cot%d_%d" % (n, sx), 3: "cod%d_%d" % (n, sx)})
        extr(s, [(d0 - .010, h1 - .028), (d1 + .010, h1 - .028), (d1 + .010, h1 - .006), (d1 - .004, h1), (d0 + .004, h1), (d0 - .010, h1 - .006)], x0 - .010, x1 + .008, "cofre", f=f, charts={k: "cov%d_%d" % (n, sx) for k in (3,)})
        for d in ((d0 * .72 + d1 * .28), (d0 * .28 + d1 * .72)): asa(s, p(x0 + .10, d - .055, h1), p(x0 + .10, d + .055, h1), (0, 0, .032), .009)
    cofre(0, 1.345, 1.816, .555, 2.470, 1.485, 1.690); cofre(1, 1.275, 1.816, 3.930, 4.690, 1.500, 1.676)
    P = [(2.595, 1.500), (3.672, 1.500), (3.672, 1.779), (2.800, 1.779), (2.595, 1.712)]; extr(s, P, 1.080, 1.656, "cofre", f=f, charts={"l1": "fil_%d" % sx, "l0": None, 3: "fis_%d" % sx, 2: "fit_%d" % sx, 1: "fir_%d" % sx, 4: "fis_%d" % sx})
    caja(s, 1.656, 1.800, 2.490, 3.880, 1.500, 1.522, "cofre", f=f)
    for d in (3.700, 3.760, 3.820): tubo(s, p(1.16, d, 1.660), p(1.56, d, 1.660), .035 if d != 3.760 else .052, "verde2", 8)
    caja(s, 1.10, 1.62, 3.672, 3.885, 1.500, 1.640, "cofre", f=f); [caja(s, x, x + .10, 3.70, 3.80, 1.640, 1.700, "verde2", f=f) for x in (1.14, 1.32, 1.50)]
    asa(s, p(1.656, 3.40, 1.735), p(1.656, 3.52, 1.735), (sx * .010, 0, -.075), .008)
    # cartelas con agujeros aligerados: delante del cofre, junto al filtro y a popa
    for ch, X, L in (("crt0", 1.330, [(-.150, 1.492), (.555, 1.492), (.555, 1.672), (.420, 1.672)]), ("crt1", 1.690, [(2.480, 1.500), (2.590, 1.660), (2.480, 1.660)]), ("crt2", 1.050, [(4.690, 1.515), (5.090, 1.515), (5.090, 1.660), (5.010, 1.660), (4.690, 1.550)])):
        extr(s, L, X, X + .014, "cofre", f=f, charts={"l0": "%si_%d" % (ch, sx), "l1": "%s_%d" % (ch, sx)})
def motor(s):
    """Lomo del motor, las rejillas de los lados y las puertas de la rejilla de popa."""
    D = [(3.02, 1.672, .52), (3.35, 1.775, .62), (3.62, 1.868, .68), (3.90, 1.898, .70), (4.60, 1.895, .70), (5.00, 1.862, .70), (5.205, 1.803, .70)]
    for (a, h, w), (b, g, v) in zip(D, D[1:]):
        cuad(s, (-w, a, h), (w, a, h), (v, b, g), (-v, b, g), "cubierta", (0, a, 1), "lomo")
        for sx in (1, -1): cuad(s, (sx * w, a, h), (sx * (w + .20), a, 1.650), (sx * (v + .20 - (.03 if b > 5.1 else 0)), b, 1.650 if b < 5.1 else 1.700), (sx * v, b, g), "cubierta", (0, a, 1), "loa_%d" % sx)
    for sx in (1, -1):
        p = lambda x, d, h, sx=sx: (sx * x, d, h); extr(s, [(3.92, 1.640), (4.72, 1.640), (4.68, 1.700), (3.96, 1.700)], sx * .905, sx * 1.110, "cubierta", charts={2: "rel_%d" % sx}, kinds={2: "rejilla"})
        caja(s, sx * .780, sx * .905, 4.820, 5.140, 1.600, 1.797, "cubierta"); cara(s, [p(.900, 5.000, 1.650), p(.870, 5.205, 1.700), p(.880, 5.215, 1.560), p(.900, 5.000, 1.560)], "cubierta", (0, 5, 1.6))
        for d in (3.34, 3.60, 3.84): caja(s, sx * .84, sx * .98, d, d + .09, 1.660, 1.715, "verde2")
        tubos(s, [p(.83, 5.06, 1.79), p(.91, 5.05, 1.81), p(.93, 5.17, 1.79), p(.86, 5.19, 1.76)], .012, "verde2", 6)
    # cierre de marcha del canon, plegado sobre el lomo
    Y = 5.010; H = 1.862
    for sx in (1, -1): cinta(s, [(sx * .130, Y - .230, H + .040), (sx * .055, Y + .090, H + .030)], (sx * .030, .008, 0), (0, 0, .036), "verde2"); tubo(s, (sx * .085, Y - .245, H + .030), (sx * .195, Y - .245, H + .030), .036, "verde2", 9)
    tubo(s, (-.20, Y - .245, H + .030), (.20, Y - .245, H + .030), .018, "metal", 7); n = 9; W = [math.pi * (.95 + 1.10 * k / n) for k in range(n + 1)]; fleje(s, [(.095 * math.cos(w), Y + .185 + .075 * math.sin(w), H + .012) for w in W], (0, 0, .055), "verde2", (0, Y + .200, H + .04)); caja(s, -.13, .13, Y + .085, Y + .115, H, H + .060, "verde2")
def popa(s):
    y = 5.215; c = (0, 4.5, 1.2); X = lambda x, h, d=y: (x, d, h)
    # marco: chapa alrededor de las dos puertas
    F = [(-.880, 1.105), (.880, 1.105), (.880, 1.700), (.765, 1.800), (-.765, 1.800), (-.880, 1.700)]; cara(s, [X(*p) for p in F], "popa", c, "marcop"); [cara(s, [X(*a), X(*b), X(*b, y - .10), X(*a, y - .10)], "popa", c) for a, b in zip(F, F[1:] + F[:1])]
    # dos puertas en angulo, con las lamas en espiga
    for sx in (1, -1):
        B = [(.030, 1.135), (.855, 1.135), (.855, 1.665), (.735, 1.772), (.030, 1.772)]; f = lambda x, h, o=0.0, sx=sx: (sx * x, y + .090 - .070 * x + o, h); cara(s, [f(*p) for p in B], "rejilla", (0, 4, 1.4), "rej_%d" % sx)
        for a, b in zip(B, B[1:] + B[:1]): cara(s, [f(*a), f(*b), f(*b, -.05), f(*a, -.05)], "popa", (sx * .4, y, 1.4))
        E = [(.862, 1.128), (.862, 1.668), (.738, 1.780), (.022, 1.780), (.022, 1.128)]
        for a, b, w in zip(E, E[1:] + E[:1], (.050, .050, .045, .045, .045)):
            t = (b[0] - a[0], b[1] - a[1]); l = math.hypot(*t); m = (-t[1] / l * w, t[0] / l * w); m = m if ((.44 - a[0]) * m[0] + (1.45 - a[1]) * m[1]) > 0 else (-m[0], -m[1]); P = [f(*a, .035), f(*b, .035), f(b[0] + m[0], b[1] + m[1], .035), f(a[0] + m[0], a[1] + m[1], .035)]; cara(s, P, "popa", (sx * .4, y - 1, 1.4), "mar_%d" % sx); cara(s, [P[0], P[1], f(*b), f(*a)], "popa", (sx * .4, y, 1.4)); cara(s, [P[3], P[2], f(b[0] + m[0], b[1] + m[1]), f(a[0] + m[0], a[1] + m[1])], "popa", f((a[0] + b[0]) / 2, (a[1] + b[1]) / 2))
        top = lambda x: 1.732 if x < .720 else 1.732 - (x - .720) * .80
        for k in range(21):                                   # lamas en espiga: suben hacia el centro; se recortan con el marco
            z = lambda x, k=k: 1.180 + .044 * (k + .5) - (x - .070) * .42; X_ = [.070 + .745 * i / 60 for i in range(61)]; V = [x for x in X_ if 1.182 < z(x) < top(x) - .004]
            if len(V) < 6: continue
            a, b = V[0], V[-1]; P = [f(a, z(a), .002), f(b, z(b), .002), f(b, z(b) - .007, .044), f(a, z(a) - .007, .044)]; cara(s, P, "lama", (sx * .4, y + .02, z(a) - 1)); cara(s, P, "lama", (sx * .4, y + .02, z(a) + 1))
        P = [f(.300, 1.185, .050), f(.322, 1.185, .050), f(.508, 1.732, .050), f(.486, 1.732, .050)]; cara(s, P, "popa", (sx * .4, y - 1, 1.4))
        for h in (1.215, 1.610): tubo(s, (sx * .895, y + .012, h - .045), (sx * .895, y + .012, h + .045), .024, "verde2", 7); caja(s, sx * .86, sx * .93, y - .03, y + .02, h - .03, h + .03, "verde2")
    # popa baja
    L = [(.880, 1.105), (.830, .885), (.800, .770), (.690, .650), (.450, .588), (0, .575)]; R = [(-x, h) for x, h in L[:-1]][::-1]; cara(s, [X(x, h, y + .070) for x, h in L + R], "popa", (0, 4, .9), "popab"); T = L + R
    for a, b in zip(T, T[1:] + T[:1]): cara(s, [X(*a, y + .070), X(*b, y + .070), X(*b, y - .02), X(*a, y - .02)], "popa", (0, y, .9))
    for sx in (1, -1):
        Y = y + .070; W = [math.pi * k / 8 for k in range(9)]; g = lambda w, d, r=.076: (sx * .663 + r * math.cos(w), d, .985 + r * math.sin(w)); L = [(sx * .663 + .076, Y, .930)] + [g(w, Y) for w in W] + [(sx * .663 - .076, Y, .930)]; fleje(s, L, (0, .085, 0), "verde2", (sx * .663, Y + .04, .970))
        tubo(s, (sx * .663, Y, .975), (sx * .663, Y + .055, .975), .052, "verde2", 12, chart=None, tapa="verde2"); cara(s, [(sx * .663 + .046 * math.cos(a), Y + .057, .975 + .046 * math.sin(a)) for a in (2 * math.pi * k / 12 for k in range(12))], "piloto", (0, 0, .975), "pil_%d" % sx)
        caja(s, sx * .235, sx * .510, Y - .005, Y + .014, .835, 1.045, "popa", charts={1: "reg_%d" % sx})
        X_ = sx * .480; extr(s, [(Y, .820), (Y + .030, .820), (Y + .030, .705), (Y, .685)], X_ - .020, X_ + .020, "verde2"); tubos(s, [(X_, Y + .020, .760), (X_, Y + .065, .700), (X_, Y + .060, .645), (X_, Y + .010, .625)], .020, "verde2", 6)
        p = lambda x, d, h, sx=sx: (sx * x, d, h); tubo(s, p(.80, 4.97, 1.045), p(1.108, 4.97, 1.045), .215, "costado", 18, .200)       # mando final
        n = 12
        for k in range(n): w = 2 * math.pi * k / n; tubo(s, p(1.108, 4.97 + .165 * math.sin(w), 1.045 + .165 * math.cos(w)), p(1.124, 4.97 + .165 * math.sin(w), 1.045 + .165 * math.cos(w)), .014, "verde2", 5)
    Y = y + .070; caja(s, -.165, .165, Y, Y + .040, .752, .938, "verde2"); caja(s, -.055, .055, Y, Y + .095, .800, .905, "verde2"); tubo(s, (-.075, Y + .110, .855), (.075, Y + .110, .855), .050, "verde2", 10); n = 10; W = [math.pi * (-.55 + 1.35 * k / n) for k in range(n + 1)]; tubos(s, [(0, Y + .165 + .062 * math.cos(w), .820 + .062 * math.sin(w)) for w in W], .034, "verde2", 7)
def calefactor(s):
    """Escape del calefactor, delante del cofre de la derecha."""
    L = [(-.900, -.130, 1.560), (-.905, -.110, 1.640), (-.960, .000, 1.655), (-1.100, .260, 1.640), (-1.220, .430, 1.620), (-1.330, .480, 1.600), (-1.500, .490, 1.590)]; tubos(s, suave(L, 2), .034, "verde2", 8); tubo(s, (-1.480, .490, 1.590), (-1.790, .490, 1.590), .044, "verde2", 12, tapa="hondo"); [caja(s, -x - .012, -x + .012, .440, .555, 1.545, 1.650, "verde2") for x in (1.52, 1.70)]
def telefono(s):
    """Caja del telefono de infanteria, sobre el guardabarros trasero derecho, con su chapa de proteccion."""
    caja(s, -1.085, -.920, 4.690, 5.060, 1.660, 1.845, "cofre", charts={"l0": "tel", 2: "telt"}); extr(s, [(4.350, 1.660), (4.690, 1.660), (4.690, 1.850)], -1.100, -1.088, "cofre"); extr(s, [(4.350, 1.660), (4.690, 1.660), (4.690, 1.850)], -.935, -.925, "cofre")

# ----------------------------------------------------------------------------- rodaje
EJES = tuple(.847 * k for k in range(6)); HR, RR = .430, .330; TEN, MOT = (-.850, .920), (4.970, 1.045); ROD = ((.165, 1.148), (1.890, 1.152), (3.405, 1.152)); PASO = .1763
def lazo():
    """Linea de la cara de dentro de la cadena, en eslabones iguales: tangentes a la tensora, a las ruedas, a la motriz y a los rodillos."""
    C = [(*TEN, RR), (EJES[0], HR, RR), (EJES[-1], HR, RR), (*MOT, .285), (*ROD[2], .160), (*ROD[1], .160), (*ROD[0], .160)]; L = []; n = len(C); T = []
    for i in range(n):                                       # tangente exterior de cada rueda a la siguiente, con el lazo a la izquierda (d hacia popa, por abajo)
        (x0, y0, r0), (x1, y1, r1) = C[i], C[(i + 1) % n]; dx, dy = x1 - x0, y1 - y0; l = math.hypot(dx, dy); a = math.atan2(dy, dx); b = math.asin((r0 - r1) / l); w = a - math.pi / 2 + b; u = (math.cos(w), math.sin(w)); T.append(((x0 + r0 * u[0], y0 + r0 * u[1]), (x1 + r1 * u[0], y1 + r1 * u[1]), w))
    for i in range(n):
        a, b, w = T[i]; x, y, r = C[(i + 1) % n]; w1 = T[(i + 1) % n][2]; dw = (w1 - w) % (2 * math.pi); dw = dw if dw < math.pi * 1.5 else 0; m = 8
        for k in range(m): t = k / m; hund = (.018 if i in (4, 5) else .010 if i in (3, 6) else 0) * 4 * t * (1 - t); L.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t - hund))
        k_ = max(1, int(dw / .12)); L += [(x + r * math.cos(w + dw * k / k_), y + r * math.sin(w + dw * k / k_)) for k in range(k_)]
    P = [L[0]]
    for q in L[1:]: math.dist(q, P[-1]) > 1e-4 and P.append(q)
    S = [0.0]
    for a, b in zip(P, P[1:] + P[:1]): S.append(S[-1] + math.dist(a, b))
    N = round(S[-1] / PASO); o = []; j = 0; P.append(P[0])
    for k in range(N):
        t = S[-1] * k / N
        while S[j + 1] < t: j += 1
        u = (t - S[j]) / (S[j + 1] - S[j]); o.append(tuple(a + (b - a) * u for a, b in zip(P[j], P[j + 1])))
    return o
def torno(s, sx, C, P, kind, seg, chart=None, fase=0.0):
    """Perfil (x, radio) girado alrededor de un eje horizontal que pasa por C (d, h)."""
    f = lambda x, r, a: (sx * x, C[0] + r * math.sin(a), C[1] + r * math.cos(a))
    for (x0, r0), (x1, r1) in zip(P, P[1:]):
        m = (x1 - x0, r1 - r0); l = math.hypot(*m)
        if l < 1e-6: continue
        nx, nr = m[1] / l, -m[0] / l
        if nx < -1e-6 or (abs(nx) < 1e-6 and nr < 0): nx, nr = -nx, -nr
        for k in range(seg): a, b = fase + 2 * math.pi * k / seg, fase + 2 * math.pi * (k + 1) / seg; w = (a + b) / 2; g = f((x0 + x1) / 2 - nx * .02, (r0 + r1) / 2 - nr * .02, w); cuad(s, f(x0, r0, a), f(x0, r0, b), f(x1, r1, b), f(x1, r1, a), kind, g, chart if chart is None or "%d" not in chart else chart % (k * 4 // seg))
def disco(s, sx, C, x, r, kind, seg, chart=None, dentro=1): cara(s, [(sx * x, C[0] + r * math.sin(2 * math.pi * k / seg), C[1] + r * math.cos(2 * math.pi * k / seg)) for k in range(seg)], kind, (sx * (x - dentro), *C), chart)
def tuerca(s, a, b, r, kind):
    """Cabeza de tornillo: cuatro lados y la cara de fuera."""
    e = [(0, r * math.cos(w), r * math.sin(w)) for w in (.785 + math.pi / 2 * k for k in range(4))]; A, B = [[sg.add(p, q) for q in e] for p in (a, b)]; c = med([a, b]); cara(s, B, kind, a); [cara(s, [A[k], A[(k + 1) % 4], B[(k + 1) % 4], B[k]], kind, c) for k in range(4)]
def rueda(s, sx, ch, C, R, x1=1.645, seg=20, doble=True, tuercas=10):
    """Rueda doble del M60: goma, llanta honda y cubo que sobresale. x1: cara de fuera."""
    k = R / .33; torno(s, sx, C, [(x1 - .004, R - .042 * k), (x1, R - .008), (x1 - .008, R)], "goma", seg, ch); torno(s, sx, C, [(x1 - .008, R), (x1 - .158 * min(1, k * 1.3), R)], "goma", seg, ch + "g%d")
    torno(s, sx, C, [(x1 - .150 * k, .068 * k), (x1 - .150 * k, .150 * k), (x1 - .120 * k, .215 * k), (x1 - .060 * k, .252 * k), (x1 - .010, .268 * k), (x1 - .002, R - .042 * k)], "plato", seg, ch); torno(s, sx, C, [(x1 - .020 * k, .026 * k), (x1 - .034 * k, .046 * k), (x1 - .070 * k, .056 * k), (x1 - .150 * k, .068 * k)], "cubo", 14, ch); disco(s, sx, C, x1 - .018 * k, .027 * k, "cubo", 14, ch)
    for i in range(tuercas): w = 2 * math.pi * (i + .5) / tuercas; a = (C[0] + .112 * k * math.sin(w), C[1] + .112 * k * math.cos(w)); tuerca(s, (sx * (x1 - .150 * k), *a), (sx * (x1 - .124 * k), *a), .014 * k, "cubo")
    disco(s, sx, C, x1 - .158 * min(1, k * 1.3), R, "bajo", seg, None, -1)
    if doble: x = 2.921 - x1; disco(s, sx, C, x + .158 * min(1, k * 1.3), R, "bajo", seg); torno(s, sx, C, [(x + .158 * min(1, k * 1.3), R), (x, R)], "goma", max(12, seg - 6), ch + "h%d"); disco(s, sx, C, x, R, "bajo", max(12, seg - 6), None, -1)
def motriz(s, sx):
    """Corona de once dientes con el hueco del tambor."""
    D, H = MOT; Z = 11; ch = "mot_%d" % sx; pt = lambda x, r, a: (sx * x, D + r * math.sin(a), H + r * math.cos(a))
    for x0, x1, fuera in ((1.768, 1.806, 1), (1.115, 1.153, 0)):
        for k in range(Z):
            w = 2 * math.pi * (k + .3) / Z; A = [w + 2 * math.pi / Z * u for u in (-.5, -.33, -.13, .13, .33, .5)]; R = (.262, .272, .338, .338, .272, .262)
            for i in range(5):
                m = (A[i] + A[i + 1]) / 2; X = x1 if fuera else x0; cara(s, [pt(X, .190, A[i]), pt(X, .190, A[i + 1]), pt(X, R[i + 1], A[i + 1]), pt(X, R[i], A[i])], "motriz", (sx * (X - (1 if fuera else -1)), D, H), ch if fuera else None); cara(s, [pt(x0, R[i], A[i]), pt(x1, R[i], A[i]), pt(x1, R[i + 1], A[i + 1]), pt(x0, R[i + 1], A[i + 1])], "motriz", pt((x0 + x1) / 2, .15, m))
                fuera or cara(s, [pt(x1, .215, A[i]), pt(x1, .215, A[i + 1]), pt(x1, R[i + 1], A[i + 1]), pt(x1, R[i], A[i])], "bajo2", (0, D, H))
                fuera and cara(s, [pt(x0, .19, A[i]), pt(x0, .19, A[i + 1]), pt(x0, R[i + 1], A[i + 1]), pt(x0, R[i], A[i])], "bajo", (sx * 3, D, H))
    C = (D, H); torno(s, sx, C, [(1.806, .190), (1.800, .178), (1.520, .170), (1.500, .135)], "motriz", 24, ch + "t"); disco(s, sx, C, 1.500, .135, "motriz", 20, ch + "f"); torno(s, sx, C, [(1.768, .215), (1.153, .215)], "bajo2", 18)
    for k in range(8): w = 2 * math.pi * k / 8; tuerca(s, pt(1.500, .098, w), pt(1.518, .098, w), .015, "motriz")
    for k in range(Z): w = 2 * math.pi * (k + .3) / Z; tuerca(s, pt(1.806, .222, w), pt(1.818, .222, w), .017, "motriz")
def rodaje(s, sx):
    p = lambda x, d, h: (sx * x, d, h); cadena(s, sx); motriz(s, sx); [rueda(s, sx, "rue_%d_%d" % (sx, j), (d, HR), RR) for j, d in enumerate(EJES)]; rueda(s, sx, "rue_%d_6" % sx, TEN, .318); [rueda(s, sx, "rod_%d_%d" % (sx, j), C, .160, 1.600, 14, True, 0) for j, C in enumerate(ROD)]
    for j, d in enumerate(EJES):                              # brazo, alojamiento de la barra y tope de cada rueda
        a = -.330 if j else .330; a = -.330; tubo(s, p(.70, d + a, .560), p(1.100, d + a, .560), .100, "bajo2", 12); P = [p(1.10, d + a, .640), p(1.10, d + a, .480), p(1.10, d, HR - .070), p(1.10, d, HR + .070)]; cara(s, P, "bajo2", p(.5, d, .5)); [cara(s, [P[u], P[v], sg.add(P[v], (-sx * .07, 0, 0)), sg.add(P[u], (-sx * .07, 0, 0))], "bajo2", p(1.06, d + a / 2, .5)) for u, v in ((0, 3), (1, 2))]; tubo(s, p(1.08, *(d, HR)), p(1.285, *(d, HR)), .060, "bajo2", 9)
        extr(s, [(d - .020, .780), (d + .000, .780), (d + .000, 1.010), (d - .020, 1.010)], sx * .93, sx * 1.050, "costado"); j in (0, 5) and extr(s, [(d + .100, .780), (d + .120, .780), (d + .120, .990), (d + .100, .990)], sx * .93, sx * 1.050, "costado")
    for d in (EJES[0] - .27, EJES[1] - .26, EJES[5] - .52): e = 1 if d < 3 else 1; u, v = p(1.150, d, 1.090), p(1.170, d + .30, .690); m = mez(u, v, .52); tubo(s, u, m, .058, "costado", 10); tubo(s, m, v, .044, "costado", 9); tubo(s, p(1.04, d, 1.100), p(1.215, d, 1.100), .034, "verde2", 8)
    tubo(s, p(.95, -.850, .920), p(1.27, -.850, .920), .075, "bajo2", 10); tubo(s, p(1.10, -.80, .90), p(1.12, -.20, .56), .045, "bajo2", 8); [tubo(s, p(1.0, *C), p(1.31, *C), .050, "bajo2", 8) for C in ROD]
def cadena(s, sx):
    """Cadena T142: cuerpo de acero, dos tacos octogonales de goma por eslabon, conectores en los bordes y diente guia."""
    N = lazo(); n = len(N); A0, A1 = 1.135, 1.786; xm = 1.4605
    def marco(i): a, b = N[i % n], N[(i + 1) % n]; L = math.dist(a, b); T_ = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); return a, T_, (T_[1], -T_[0]), L
    ext = []
    for i in range(n): n0, n1 = marco(i - 1)[2], marco(i)[2]; m = (n0[0] + n1[0], n0[1] + n1[1]); l = math.hypot(*m); ext.append((m[0] / l, m[1] / l))
    E = lambda i, k: (N[i % n][0] + ext[i % n][0] * k, N[i % n][1] + ext[i % n][1] * k)
    for i in range(n):
        a, b, p, q = E(i, .036), E(i + 1, .036), E(i, 0), E(i + 1, 0); cm = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2); cx = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        cara(s, [(sx * A0, *a), (sx * A1, *a), (sx * A1, *b), (sx * A0, *b)], "cadena", (sx * xm, *cm)); cara(s, [(sx * A0, *p), (sx * A1, *p), (sx * A1, *q), (sx * A0, *q)], "cadena_int", (sx * xm, *cx)); [cara(s, [(sx * z, *a), (sx * z, *b), (sx * z, *q), (sx * z, *p)], "cadena", (sx * xm, *cm)) for z in (A0, A1)]
        o, T_, V, L = marco(i); g = lambda x, u, v: (sx * x, o[0] + T_[0] * u * L + V[0] * v, o[1] + T_[1] * u * L + V[1] * v); suelo = cm[1] < .14 and -.02 < cm[0] < 4.25; lomo = cm[1] > 1.2 and -.55 < cm[0] < 4.7
        def bloque(xa, xb, u0, u1, v0, v1, kind, k=0.0, caras=(0, 1, 2, 3, 4), ch=None):
            e = k / L; B, C = [g(xa, u0, v0), g(xb, u0, v0), g(xb, u1, v0), g(xa, u1, v0)], [g(xa + k, u0 + e, v1), g(xb - k, u0 + e, v1), g(xb - k, u1 - e, v1), g(xa + k, u1 - e, v1)]; c = g((xa + xb) / 2, (u0 + u1) / 2, (v0 + v1) / 2); F = [C] + [[B[z], B[(z + 1) % 4], C[(z + 1) % 4], C[z]] for z in range(4)]
            for z in caras: cara(s, F[z], kind, c, ch if z == 2 else None)
        bloque(1.775, 1.818, -.27, .27, -.012, .044, "conector", .008, (1, 2, 3) if suelo else (0, 1, 2, 3), "con_%d" % sx); lomo or suelo or bloque(1.103, 1.146, -.27, .27, -.012, .044, "conector", .008, (0, 1, 3, 4))
        if not suelo:
            for xa, xb in ((1.165, 1.435), (1.486, 1.756)):   # taco octogonal
                O = lambda z, v: [g(xa + z + .060, .15 + z / L, v), g(xb - z - .060, .15 + z / L, v), g(xb - z, .37, v), g(xb - z, .63, v), g(xb - z - .060, .85 - z / L, v), g(xa + z + .060, .85 - z / L, v), g(xa + z, .63, v), g(xa + z, .37, v)]
                P0, P1 = O(0, .034), O(.010, .070); c = g((xa + xb) / 2, .5, .04); cara(s, P1, "zapata", c); [cara(s, [P0[z], P0[(z + 1) % 8], P1[(z + 1) % 8], P1[z]], "zapata", c) for z in range(8)]
            c = g(xm, .5, -.03)
            for v0, v1 in ((.22, .36), (.64, .78)):           # dos punas por eslabon
                for x in (xm - .026, xm + .026): cara(s, [g(x, v0, 0), g(x, v1, 0), g(x, (v0 + v1) / 2 + .02, -.085), g(x, (v0 + v1) / 2 - .02, -.085)], "guia", g(xm, (v0 + v1) / 2, -.04))
                for u, w in ((v0, (v0 + v1) / 2 - .02), (v1, (v0 + v1) / 2 + .02)): cara(s, [g(xm - .026, u, 0), g(xm + .026, u, 0), g(xm + .026, w, -.085), g(xm - .026, w, -.085)], "guia", g(xm, (v0 + v1) / 2, -.04))
        else: [bloque(xa, xb, .10, .90, .034, .066, "zapata", .010, (1, 2, 3, 4)) for xa, xb in ((1.165, 1.435), (1.486, 1.756))]

# ----------------------------------------------------------------------------- torre
# Fundicion de la torre: cada fila es un nivel, de la base al techo, y cada columna un punto clave (d, x, h) del marco del canon (0) al eje de atras (8).
# Columnas: marco, mejilla, 1,0 m, ancho maximo, 2,3 m, 3,0 m, 3,5 m, esquina de atras y eje de atras. La derecha se abomba bajo la cupula (DER).
IZQ = [[(.140, .550, 1.700), (.420, .720, 1.700), (.850, .980, 1.700), (1.55, 1.140, 1.700), (2.20, 1.020, 1.700), (2.50, .800, 1.700), (2.62, .550, 1.700), (2.68, .280, 1.700), (2.70, 0, 1.700)],
       [(.135, .575, 1.780), (.370, .820, 1.780), (.850, 1.100, 1.780), (1.55, 1.245, 1.780), (2.30, 1.170, 1.780), (2.68, 1.010, 1.800), (2.88, .760, 1.870), (2.97, .400, 1.920), (3.00, 0, 1.930)],
       [(.135, .600, 1.870), (.380, .890, 1.870), (.900, 1.150, 1.870), (1.58, 1.290, 1.870), (2.32, 1.225, 1.870), (2.82, 1.090, 1.870), (3.26, .840, 1.940), (3.53, .620, 2.010), (3.68, 0, 2.030)],
       [(.150, .620, 1.970), (.430, .930, 1.970), (.950, 1.160, 1.970), (1.60, 1.290, 1.980), (2.32, 1.240, 1.980), (2.86, 1.140, 1.990), (3.30, .900, 2.030), (3.59, .680, 2.090), (3.78, 0, 2.100)],
       [(.240, .650, 2.200), (.560, .880, 2.190), (1.05, 1.000, 2.200), (1.60, 1.095, 2.200), (2.30, 1.065, 2.200), (2.90, 1.045, 2.210), (3.30, .880, 2.230), (3.59, .670, 2.250), (3.78, 0, 2.250)],
       [(.345, .675, 2.340), (.670, .815, 2.340), (1.10, .880, 2.390), (1.60, .945, 2.430), (2.30, .960, 2.435), (2.90, .955, 2.435), (3.26, .810, 2.440), (3.54, .620, 2.450), (3.74, 0, 2.450)],
       [(.455, .705, 2.440), (.740, .735, 2.450), (1.10, .775, 2.520), (1.55, .815, 2.605), (2.30, .835, 2.630), (2.88, .860, 2.620), (3.18, .730, 2.600), (3.44, .550, 2.595), (3.62, 0, 2.600)],
       [(.480, .600, 2.470), (.760, .610, 2.490), (1.10, .625, 2.590), (1.55, .650, 2.695), (2.30, .690, 2.725), (2.82, .700, 2.700), (3.06, .560, 2.685), (3.26, .420, 2.670), (3.45, 0, 2.660)],
       [(.480, 0, 2.480), (.760, 0, 2.510), (1.10, 0, 2.650), (1.55, 0, 2.770), (2.30, 0, 2.785), (2.82, 0, 2.775), (3.06, 0, 2.745), (3.26, 0, 2.700), (3.45, 0, 2.660)]]
DER = {4: {2: (1.05, 1.050, 2.200), 3: (1.65, 1.300, 2.220), 4: (2.30, 1.285, 2.220), 5: (2.86, 1.070, 2.200)}, 5: {2: (1.12, .930, 2.390), 3: (1.70, 1.205, 2.430), 4: (2.30, 1.205, 2.435), 5: (2.90, .980, 2.430)},
       6: {2: (1.12, .800, 2.500), 3: (1.70, 1.140, 2.620), 4: (2.30, 1.145, 2.630), 5: (2.90, .890, 2.610)}, 7: {2: (1.12, .670, 2.555), 3: (1.70, 1.060, 2.690), 4: (2.30, 1.070, 2.700), 5: (2.90, .740, 2.690)}}
NU, NV = 3, 2                                            # tramos entre columnas y entre niveles
def malla(sx):
    T = [[(DER.get(j, {}).get(i, p) if sx < 0 else p) for i, p in enumerate(F)] for j, F in enumerate(IZQ)]; T = [suave(F, NU) for F in T]; C = [suave([F[i] for F in T], NV) for i in range(len(T[0]))]; return [[(sx * max(0, C[i][j][1]), C[i][j][0], C[i][j][2]) for i in range(len(C))] for j in range(len(C[0]))]
MALLA = {}
def piel_t(sx, d, h):
    """x de la fundicion a la altura h y la distancia d (lado sx), para apoyar encima los accesorios."""
    F = MALLA.setdefault(sx, malla(sx)); L = []
    for f in F[1:]:
        for a, b in zip(f, f[1:]):
            if a[1] <= d <= b[1] and b[1] > a[1]: t = (d - a[1]) / (b[1] - a[1]); L.append((a[2] + (b[2] - a[2]) * t, abs(a[0] + (b[0] - a[0]) * t))); break
    for (h0, x0), (h1, x1) in zip(L, L[1:]):
        if h0 <= h <= h1: return x0 + (x1 - x0) * (h - h0) / max(1e-6, h1 - h0)
    return (L[-1][1] if h > L[-1][0] else L[0][1]) if L else 0.0
def fundicion(s):
    for sx in (1, -1):
        F = MALLA.setdefault(sx, malla(sx)); nv, nu = len(F), len(F[0])
        for j in range(nv - 1):
            for i in range(nu - 1):
                P = [F[j][i], F[j][i + 1], F[j + 1][i + 1], F[j + 1][i]]; m = med(P); c = (0, max(.9, min(3.0, m[1])), 2.10 if m[2] < 2.5 else 2.0); z = "tab" if j < 4 and m[2] < 2.06 and (m[1] > 2.4 or j < 1) else "tet" if j >= 13 else "tlt" if m[1] > 3.62 else "tl%d" % (0 if m[1] < 1.0 else 1 if m[1] < 2.3 else 2)
                k = "bajo" if j < 1 or (j < 4 and m[1] > 2.75) else "torre"; cuad(s, *P, k, c, z if z == "tet" else "%s_%d" % (z, sx))
    # base: del borde de la fundicion al anillo del casco
    B = [F_ for F_ in MALLA[1][0]] + [F_ for F_ in MALLA[-1][0][::-1]][1:]; n = len(B)
    for a, b in zip(B, B[1:]): cuad(s, a, b, (b[0] * .93, 1.55 + (b[1] - 1.55) * .93, 1.655), (a[0] * .93, 1.55 + (a[1] - 1.55) * .93, 1.655), "bajo2", (0, 1.4, 2.0))
    M0 = [MALLA[1][j][0] for j in range(len(MALLA[1]))]; M1 = [MALLA[-1][j][0] for j in range(len(MALLA[-1]))]; return M0, M1
def lona(s, M0, M1):
    """Funda de lona entre el marco de la torre y el canon, con el fuelle, el agujero del telescopio y el de la ametralladora coaxial."""
    A = M0 + M1[::-1][1:]; A = A + [(A[-1][0] + (A[0][0] - A[-1][0]) * t, .140 - .16 * t * (1 - t), 1.700) for t in (.2, .4, .6, .8)]; n = len(A); K_ = []      # de la base izquierda, por arriba, a la base derecha
    FR = lambda h: interp([(1.80, -.150), (1.86, -.170), (2.07, -.175), (2.20, -.115), (2.35, .030), (2.50, .205), (2.61, .360)], h)                       # frente del panel de lona
    for p in A:
        x, d, h = p; g = max(1.835, min(2.61, 1.835 + (h - 1.70) * 1.02)); y = x * (.80 + .06 * math.sin(math.pi * min(1, max(0, (g - 1.835) / .775)))); g -= .035 * max(0, abs(y) / .56 - .55) if g > 2.5 else 0; w = math.atan2(y / .62, (g - 2.12) / .48); dentro = 1.700 + 1e-6 < h
        K_.append((p, (x * .985, min(d, FR(g) + .13 + .5 * y * y) - (.020 if dentro else .060), h + (.050 if h > 2.42 else 0 if dentro else -.010)), (y, min(FR(g) + .90 * y * y, d - .055), g), (.300 * math.sin(w), FR(2.12 + .280 * math.cos(w)) - .012, 2.12 + .280 * math.cos(w)), (.212 * math.sin(w), FR(2.10 + .212 * math.cos(w)) - .004, 2.10 + .212 * math.cos(w))))
    for i in range(n):
        a, b = K_[i], K_[(i + 1) % n]
        for j in range(4): m = med([a[j], b[j], b[j + 1], a[j + 1]]); cuad(s, a[j], b[j], b[j + 1], a[j + 1], "lona", (m[0] * .55, m[1] - .2, 2.30) if j < 2 and m[2] > 2.44 else (m[0] * .55, m[1] + .5, 2.10 + (m[2] - 2.10) * .55), "lona%d" % (0 if j else 1 if m[2] > 2.45 else 2))
    for i, (p, q) in enumerate(zip(A[:-4], A[1:-4])): i % 1 == 0 and cinta(s, [sg.add(p, (0, -.010, .004)), sg.add(q, (0, -.010, .004))], sg.mul(sg.norm((p[0] * .2 if abs(p[0]) > .3 else 0, .10, .02)), .030), (0, -.010, .010), "torre2")
    for x, h, r in ((-.290, 2.330, .050), (.330, 2.300, .044)): f = FR(h); tubo(s, (x, f + .10, h - .004), (x, f - .105, h), r, "lona", 14, tapa="hondo"); tubo(s, (x, f - .045, h), (x, f - .070, h), r + .012, "lona", 14)
    for x in (.250, -.250): tubo(s, (x, .260, 2.520), (x, .150, 2.540), .044, "lona", 8, .026)
    for x in (.075, -.075): tubo(s, (x, .125, 2.420), (x, .060, 2.485), .022, "torre2", 7)
MU, EL = (.450, 2.100), math.radians(1.5)                # munon (d, h) y elevacion con la que se dibuja
def K(x, t, o): a = t - MU[0]; return (x, MU[0] + a * math.cos(EL) + o * math.sin(EL), MU[1] - a * math.sin(EL) + o * math.cos(EL))      # t a lo largo del canon (negativo hacia la boca), o hacia arriba
def giro(s, P, kind, seg=18, chart=None, cx=0.0, co=0.0):
    """Perfil (t, radio), de delante atras, girado alrededor de un eje paralelo al canon."""
    f = lambda t, r, a: K(cx + r * math.sin(a), t, co + r * math.cos(a))
    for (t0, r0), (t1, r1) in zip(P, P[1:]):
        m = (t1 - t0, r1 - r0); l = math.hypot(*m); nt, nr = -m[1] / l, m[0] / l
        for k in range(seg): a, b = 2 * math.pi * k / seg, 2 * math.pi * (k + 1) / seg; w = (a + b) / 2; cara(s, [f(t0, r0, a), f(t0, r0, b), f(t1, r1, b), f(t1, r1, a)], kind, f((t0 + t1) / 2 - nt * .03, (r0 + r1) / 2 - nr * .03, w), chart if chart is None or "%d" not in chart else chart % (k * 3 // seg))
BOCA = -3.860
def canon(s):
    """Canon M68 de 105 mm con funda termica; el extractor de humos va a media cana."""
    HUESO[0] = REACH; b = BOCA
    giro(s, [(b, .052), (b, .086), (b + .012, .090), (b + .230, .090), (b + .235, .104), (b + .262, .104), (b + .266, .097), (b + .30, .097)], "tubo", 20, "bo%d"); n = 20
    P = [(.052 * math.sin(2 * math.pi * k / n), .052 * math.cos(2 * math.pi * k / n)) for k in range(n)]; [cara(s, [K(p[0], b, p[1]), K(q[0], b, q[1]), K(q[0], b + .16, q[1]), K(p[0], b + .16, p[1])], "hueco", K(p[0] * 2, b + .08, p[1] * 2)) for p, q in zip(P, P[1:] + P[:1])]; cara(s, [K(p[0], b + .16, p[1]) for p in P], "hueco", K(0, b + 1, 0))
    giro(s, [(b + .30, .099), (-1.985, .105)], "tubo", 20, "ca%d"); giro(s, [(-1.985, .105), (-1.980, .113), (-1.955, .113), (-1.950, .098), (-1.900, .098), (-1.895, .110), (-1.870, .110), (-1.865, .100), (-1.815, .102), (-1.795, .128), (-1.775, .137), (-1.300, .137), (-1.285, .128), (-1.275, .112)], "tubo", 22, "ev%d"); giro(s, [(-1.275, .112), (-.300, .122)], "tubo", 20, "cb%d")
    giro(s, [(-.400, .122), (-.396, .135), (-.372, .135), (-.368, .122)], "tubo", 18); HUESO[0] = GUN
    F = [(-.360, .122)] + [(-.360 + .0175 * k, .140 + .0050 * k + (.013 if k % 2 else 0)) for k in range(13)] + [(-.090, .212), (.040, .236), (.170, .300)]; giro(s, F, "lona", 22, "fue%d")
    c = (0, *MU); m = 7; R = .575; W = [math.radians(-46 + 48 * k / m) for k in range(m + 1)]; g = lambda x, w: (x, MU[0] - R * math.cos(w), MU[1] + R * math.sin(w)); [cara(s, [g(-.300, a), g(.300, a), g(.300, b), g(-.300, b)], "lona", c, "rotula") for a, b in zip(W, W[1:])]      # lona de detras del fuelle: tapa el hueco al subir el canon; HUESO[0] = TURRET
VENT = [math.radians(a) for a in (-118, -76, -36, 42, 80, 118, 156, 204)]     # rumbo de los visores de la cupula: 0 mira al frente
def cupula(s):
    """Cupula M19 del jefe de carro con su ametralladora M85, el periscopio y la escotilla cerrada."""
    O = (-.545, 2.160); n = 28; f = lambda r, w, h, a=0.0: (O[0] + r * .665 * math.sin(w), O[1] - a - r * .735 * math.cos(w), h); L = [(.90, 2.680), (.90, 2.735), (.955, 2.735), (1.0, 2.775), (.985, 2.815), (.86, 2.925), (.70, 3.000), (.52, 3.050), (.36, 3.070)]
    for (r0, h0), (r1, h1) in zip(L, L[1:]):
        for k in range(n): a, b = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n; cuad(s, f(r0, a, h0), f(r0, b, h0), f(r1, b, h1), f(r1, a, h1), "torre2" if r1 == .90 else "cupula", (O[0], O[1], 2.735 if h1 > 2.745 else 2.6 if r0 == r1 else 3.2), "cup%d" % (k * 4 // n) if h1 > 2.745 else None)
    cara(s, [f(.36, 2 * math.pi * k / n, 3.070) for k in range(n)], "cupula", (O[0], O[1], 2), "cupt")
    # ocho visores: marco ovalado y cristal, pegados al talud de la cupula
    for w in VENT:
        E = lambda a, t, o: (lambda r, h: f(r + o, w + a / r, h))(1.0 - .160 * t * 1.0, 2.775 + .165 * t); m = 10; F = lambda ka, kt, o: [E(ka * math.copysign(abs(math.cos(z)) ** .55, math.cos(z)), .52 + kt * math.copysign(abs(math.sin(z)) ** .7, math.sin(z)), o) for z in (2 * math.pi * k / m for k in range(m))]
        A0, A1, A2 = F(.165, .34, .000), F(.155, .30, .046), F(.115, .18, .036); c = E(0, .5, -.15); [(cuad(s, A0[k], A0[(k + 1) % m], A1[(k + 1) % m], A1[k], "torre2", c), cuad(s, A1[k], A1[(k + 1) % m], A2[(k + 1) % m], A2[k], "torre2", c)) for k in range(m)]; q = med(A2); [cara(s, [A2[k], A2[(k + 1) % m], q], "cristal", c) for k in range(m)]
    # escotilla abombada y sus bisagras
    H = (O[0], 2.330); m = 22; g = lambda r, w, h: (H[0] + r * math.sin(w), H[1] + r * 1.08 * math.cos(w), h); E = [(.262, 3.015), (.262, 3.063), (.235, 3.083), (.140, 3.100)]
    for (r0, h0), (r1, h1) in zip(E, E[1:]):
        for k in range(m): a, b = 2 * math.pi * k / m, 2 * math.pi * (k + 1) / m; cuad(s, g(r0, a, h0), g(r0, b, h0), g(r1, b, h1), g(r1, a, h1), "tapa", (H[0], H[1], 2.9), "esc")
    cara(s, [g(.140, 2 * math.pi * k / m, 3.100) for k in range(m)], "tapa", (H[0], H[1], 2), "esc"); [caja(s, O[0] + x - .022, O[0] + x + .022, 2.56, 2.76, 2.955, 3.055, "verde2") for x in (-.09, .09)]; tubo(s, (O[0] - .14, 2.640, 3.045), (O[0] + .14, 2.640, 3.045), .026, "verde2", 9)
    # periscopio
    extr(s, [(1.775, 2.995), (2.020, 2.995), (2.020, 3.207), (1.990, 3.235), (1.800, 3.235), (1.775, 3.202)], -.790, -.420, "torre2", charts={5: "per"}); cara(s, [(-.765, 1.771, 3.050), (-.445, 1.771, 3.050), (-.445, 1.771, 3.190), (-.765, 1.771, 3.190)], "cristal", (-.6, 3, 3.17), "perc")
    # caja de la ametralladora con su funda de lona
    G = [(1.250, 2.785), (1.225, 2.865), (1.270, 2.965), (1.400, 3.030), (1.640, 3.065), (1.750, 3.035), (1.750, 2.785)]; X = (-.800, -.720, -.560, -.420, -.330); W = (.30, .86, 1.0, .9, .35)
    for i in range(4):
        for (a, h), (b, g_) in zip(G, G[1:]): e = lambda x, w, d, z: (x, 1.60 + (d - 1.60) * (.72 + .28 * w), 2.785 + (z - 2.785) * (.60 + .40 * w)); cuad(s, e(X[i], W[i], a, h), e(X[i + 1], W[i + 1], a, h), e(X[i + 1], W[i + 1], b, g_), e(X[i], W[i], b, g_), "lona", (-.55, 1.55, 2.90), "lonam")
    for i, x in ((0, -.4), (4, -1)): e = lambda d, z, w=W[i]: (X[i], 1.60 + (d - 1.60) * (.72 + .28 * w), 2.785 + (z - 2.785) * (.60 + .40 * w)); cara(s, [e(*p) for p in G], "lona", (-.55, 1.55, 2.95))
    A = (-.480, 1.250, 2.900); T = [(1.260, .040), (1.100, .040), (1.095, .030), (.420, .026)]; [tubo(s, (A[0], a, A[2] + (1.25 - a) * .035), (A[0], b, A[2] + (1.25 - b) * .035), r, "arma", 9, None, True) for (a, r), (b, _) in zip(T, T[1:])]; tubo(s, (A[0], .420, 2.929), (A[0], .300, 2.933), .026, "arma", 9, .046); tubo(s, (A[0], .300, 2.933), (A[0], .285, 2.934), .046, "arma", 9, .030)
    for w in (.70, 2.30, 3.9, 5.5): p = f(.80, w, 2.955); u = (math.cos(w) * .05, math.sin(w) * .05, 0); asa(s, sg.sub(p, u), sg.add(p, u), (math.sin(w) * .02, -math.cos(w) * .02, .060), .011, "torre2")
def torre(s):
    HUESO[0] = TURRET; MALLA.clear(); M0, M1 = fundicion(s); lona(s, M0, M1); cupula(s); tejado(s); costados(s); cesta(s); antenas(s)
def tejado(s):
    # visor del tirador (TTS)
    extr(s, [(1.235, 2.600), (1.235, 2.700), (1.255, 2.762), (1.300, 2.790), (1.500, 2.790), (1.560, 2.700), (1.560, 2.600)], -.795, -.365, "torre2", charts={0: "vis"}); caja(s, -.740, -.420, 1.226, 1.240, 2.625, 2.745, "hondo", charts={3: "visc"}); tubos(s, [(-.330, 1.420, 2.780), (-.270, 1.340, 2.800), (-.240, 1.180, 2.790), (-.330, 1.080, 2.755), (-.420, 1.090, 2.745)], .012, "torre2", 6)
    # escotilla del cargador
    C = (.465, 2.180); n = 22; f = lambda r, w, h: (C[0] + r * math.sin(w) * (1.0 if math.sin(w) > 0 else .80), C[1] - r * 1.12 * math.cos(w), h)
    for r0, h0, r1, h1 in ((.300, 2.700, .300, 2.780), (.300, 2.780, .270, 2.797)):
        for k in range(n): a, b = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n; cuad(s, f(r0, a, h0), f(r0, b, h0), f(r1, b, h1), f(r1, a, h1), "tapa", (C[0], C[1], 2.6), "esl")
    cara(s, [f(.270, 2 * math.pi * k / n, 2.797) for k in range(n)], "tapa", (C[0], C[1], 2), "esl"); tubo(s, (.50, 2.13, 2.795), (.50, 2.13, 2.817), .110, "torre2", 14); tubo(s, (.33, 2.54, 2.794), (.60, 2.54, 2.794), .024, "torre2", 8); [caja(s, x - .02, x + .02, 2.44, 2.55, 2.72, 2.807, "torre2") for x in (.37, .56)]
    # ventilador, bases de antena y argolla de atras
    tubo(s, (-.740, 3.260, 2.480), (-.740, 3.260, 2.610), .150, "torre2", 16); tubo(s, (-.740, 3.260, 2.600), (-.740, 3.260, 2.655), .235, "torre2", 22, .232, tapa="torre2"); tubo(s, (-.740, 3.260, 2.655), (-.740, 3.260, 2.680), .225, "torre2", 22, .150, tapa="torre2")
    tubo(s, (.390, 1.450, 2.700), (.390, 1.450, 2.790), .060, "torre2", 12); anillo(s, (0, 3.02, 2.785), (1, 0, 0), .070, .044, .028, "torre2", 14)
    tubo(s, (.110, 1.270, 2.660), (.110, 1.270, 2.790), .072, "torre2", 14, .060); tubo(s, (.110, 1.270, 2.790), (.110, 1.270, 2.820), .060, "torre2", 14, .030)
def costados(s):
    esf = lambda C, R, k: [tubo(s, tuple(C[i] + R * math.sin(a) * v[i] for i in range(3)), tuple(C[i] + R * math.sin(b) * v[i] for i in range(3)), R * math.cos(a), k, 16, max(.0041, R * math.cos(b)), False, "bli_%d" % (C[0] > 0)) for a, b in zip(W5, W5[1:])]; W5 = [math.radians(a) for a in (-20, 0, 18, 36, 54, 72, 88)]
    for C, R, v in (((.955, 1.770, 2.535), .125, (1, -.12, .10)), ((-1.165, 1.725, 2.540), .135, (-1, -.12, .06))): v = sg.norm(v); esf(C, R, "torre2"); tubo(s, tuple(C[i] - .20 * v[i] for i in range(3)), tuple(C[i] - .03 * v[i] for i in range(3)), R, "torre2", 16, None, False)
    for sx in (1, -1):
        X = lambda d, h, o=0.0, sx=sx: (sx * (piel_t(sx, d, h) + o), d, h)
        # argollas de izado de delante
        q = (sx * .845, .690, 2.320); anillo(s, q, (-.30 * sx, -.95, 0), .102, .062, .040, "torre2", 14)
        # pasamanos
        H = (lambda d: 2.305 + (d - .90) * .010) if sx > 0 else (lambda d: 2.340 - (d - .653) * .0215); a, b = (.900, 2.820) if sx > 0 else (.700, 2.900); D = [a + (b - a) * k / 10 for k in range(11)]; tubos(s, [X(d, H(d), .055) for d in D], .011, "torre2", 6)
        for d in (D[0], D[2], D[4], D[6], D[8], D[10]): tubo(s, X(d, H(d) - .004, -.02), X(d, H(d), .055), .009, "torre2", 5)
        # cajas de granadas de humo
        g0, g1, h0 = (2.315, 2.845, 2.425) if sx > 0 else (2.320, 2.905, 2.335); x0 = piel_t(sx, (g0 + g1) / 2 - .1, h0 + .12); f = lambda x, d, h, sx=sx, x0=x0: (sx * (x0 + x - (h - h0) * (.32 if sx > 0 else .16)), d, h); caja(s, .030, .185, g0, g1, h0, h0 + .245, "cofre", f=f, charts={"l1": "gra_%d" % sx, 2: "grt_%d" % sx}); caja(s, .020, .195, g0 - .008, g1 + .008, h0 + .245, h0 + .262, "cofre", f=f, charts={2: "grt_%d" % sx})
        for d in (g0 + .08, g1 - .08): caja(s, .185, .197, d - .012, d + .012, h0 + .170, h0 + .262, "verde2", f=f); caja(s, -.12, .04, d - .015, d + .015, h0 + .03, h0 + .07, "verde2", f=f)
        # soporte del bidon
        D0 = 2.930 if sx > 0 else 2.870; x1 = piel_t(sx, D0 + .19, 2.20); caja(s, sx * (x1 + .010), sx * (x1 + .215), D0, D0 + .400, 2.150, 2.166, "torre2"); [caja(s, sx * (x1 + u), sx * (x1 + u + .010), D0, D0 + .400, 2.166, 2.225, "torre2") for u in (.010, .205)]; caja(s, sx * (x1 - .10), sx * (x1 + .02), D0 + .10, D0 + .30, 2.130, 2.200, "torre2")
        g = lambda x, d, h, sx=sx, x1=x1: (sx * (x1 + .018 + x), d, h); W = [(.012, 0), (.164, 0), (.176, .025), (.176, .305), (.164, .330), (.012, .330), (0, .305), (0, .025)]; P = [g(x, D0 + .052 + d, 2.168) for x, d in W]; n = len(P)
        for h0, h1, r0, r1 in ((2.168, 2.215, 1, 1), (2.215, 2.560, 1, 1), (2.560, 2.590, 1, .88)):
            z = lambda i, h, r: g(.088 + (W[i % n][0] - .088) * r, D0 + .052 + .165 + (W[i % n][1] - .165) * r, h); [cuad(s, z(i, h0, r0), z(i + 1, h0, r0), z(i + 1, h1, r1), z(i, h1, r1), "negro" if h0 < 2.2 else "bidon", g(.088, D0 + .217, (h0 + h1) / 2), "bid_%d_%d" % (sx, 0 if i == 2 else 1 if i in (1, 3) else 2 if i == 6 else 3) if 2.2 < h0 < 2.5 and i in (2,) else None) for i in range(n)]
        cara(s, [z(i, 2.590, .88) for i in range(n)], "bidon", g(.088, D0 + .217, 2)); caja(s, .050, .126, D0 + .237, D0 + .312, 2.590, 2.625, "bidon", f=lambda x, d, h, g=g: g(x, d, h)); tubos(s, [g(.088, D0 + .070, 2.585), g(.088, D0 + .075, 2.630), g(.088, D0 + .185, 2.630), g(.088, D0 + .190, 2.585)], .011, "bidon", 5)
        # lanzahumos espanol: cuatro tubos en fila sobre una repisa
        R0, R1 = (1.125, .600, 1.940), (1.385, 1.400, 1.955); u = sg.norm(sg.sub(R1, R0)); w = sg.norm((u[1], -u[0], 0)); p = lambda P, sx=sx: (sx * P[0], P[1], P[2]); at = lambda t, o, h: tuple(R0[i] + (R1[i] - R0[i]) * t + w[i] * o + (0, 0, h)[i] for i in range(3))
        prisma(s, [p(at(0, -.045, 0)), p(at(1, -.045, 0)), p(at(1, .085, 0)), p(at(0, .085, 0))], (0, 0, -.016), "torre2", fondo="torre2"); prisma(s, [p(at(0, .085, .0)), p(at(1, .085, .0)), p(at(1, .085, -.050)), p(at(0, .085, -.050))], p(tuple(-.012 * v for v in w)), "torre2", fondo="torre2")
        for t in (.06, .94): tubo(s, p(at(t, .02, -.03)), p(at(t, -.24, -.05)), .024, "torre2", 7)
        for k in range(4):
            t = .255 + .235 * k; e = sg.norm((w[0] * .34 - u[0] * .58, w[1] * .34 - u[1] * .58, .74)); b_ = at(t, .005, .070); q0, q1 = [tuple(b_[i] + e[i] * z for i in range(3)) for z in (-.030, .225)]; tubo(s, p(q0), p(q1), .046, "torre2", 14, tapa="verde2"); tubo(s, p(q1), p(tuple(q1[i] + e[i] * .018 for i in range(3))), .050, "goma", 14); tubo(s, p(q0), p(tuple(q0[i] - e[i] * .022 for i in range(3))), .036, "torre2", 10)
            prisma(s, [p(at(t + a, .062, h)) for a, h in ((-.060, 0), (.085, 0), (.085, .050), (-.030, .150), (-.115, .085))], p(tuple(-.105 * v for v in w)), "torre2", fondo="torre2")
        m = [p(at(1.06, .0, .06)), X(1.75, 2.020, .055), X(2.05, 1.940, .035), X(2.45, 1.920, .030), X(2.80, 1.945, .035), X(3.05, 2.030, .030)]; sx > 0 and tubos(s, suave(m, 3), .016, "goma", 6)
    # cable de remolque, solo en el costado derecho
    L = [(1.560, 2.022), (1.78, 2.022), (2.03, 2.018), (2.35, 1.990), (2.70, 1.945), (3.05, 1.935), (3.30, 1.955), (3.50, 1.985)]; P = suave([(-(piel_t(-1, d, h) + .030), d, h) for d, h in L] + [(-.42, 3.72, 2.045), (-.20, 3.80, 2.050)], 3); tubos(s, P, .018, "cable", 7, "cable")
    tubo(s, P[0], tuple(P[0][i] + (P[0][i] - P[1][i]) * 2.0 for i in range(3)), .032, "cable", 9, .026); q = tuple(P[0][i] + (P[0][i] - P[1][i]) * 2.7 for i in range(3)); anillo(s, q, (1, .2, 0), .055, .028, .030, "cable", 12); [caja(s, -piel_t(-1, d, 1.99) - .055, -piel_t(-1, d, 1.99), d - .015, d + .015, 1.965, 2.055, "torre2") for d in (1.85, 2.95)]
    # eslabon de cadena de repuesto, colgado a lo largo delante del cable
    f = lambda a, b, o: (lambda d, h: (-(piel_t(-1, d, h) + o), d, h))(1.030 + a, 2.150 - .020 * a + b)
    def pieza(P, o0, o1, kind): A_, B_ = [f(a, b, o0) for a, b in P], [f(a, b, o1) for a, b in P]; c_ = med(A_ + B_); cara(s, B_, kind, A_[0] if False else med(A_)); [cara(s, [A_[k], A_[(k + 1) % len(P)], B_[(k + 1) % len(P)], B_[k]], kind, c_) for k in range(len(P))]
    pieza([(0, -.085), (.64, -.085), (.64, .085), (0, .085)], -.02, .045, "cadena"); [pieza([(a + .05, -.066), (a + .22, -.066), (a + .27, -.026), (a + .27, .026), (a + .22, .066), (a + .05, .066), (a, .026), (a, -.026)], .045, .085, "zapata") for a in (.03, .34)]; [pieza([(a, -.115), (a + .035, -.115), (a + .035, .115), (a, .115)], -.01, .050, "conector") for a in (-.03, .635)]
def cesta(s):
    """Cesta de atras: tubos, malla y, colgadas en las esquinas, las dos ruedas de repuesto."""
    C = [(1.165, 3.420), (1.170, 3.560), (1.110, 3.705), (.980, 3.825), (.770, 3.945), (.500, 4.030), (.250, 4.068), (0, 4.075)]; R = suave(C + [(-x, d) for x, d in C[:-1]][::-1], 2); r = lambda k, h: [(x * k, 3.42 + (d - 3.42) * k, h) for x, d in R]
    for k, h, g in ((1.03, 2.580, .013), (1.0, 2.420, .012), (1.0, 2.235, .012), (.97, 2.135, .010)): tubos(s, r(k, h), g, "torre2", 6)
    A, B, Z = r(.997, 2.415), r(.997, 2.145), r(.80, 2.145)
    for i in range(len(R) - 1): z = "" if abs(A[i][0] - A[i + 1][0]) > abs(A[i][1] - A[i + 1][1]) * .8 else "_1" if A[i][0] > 0 else "_-1"; cuad(s, A[i], A[i + 1], B[i + 1], B[i], "malla", (0, 3.2, 2.2), "mal" + z); cuad(s, *[(p[0] * .99, 3.42 + (p[1] - 3.42) * .99, p[2]) for p in (A[i], A[i + 1], B[i + 1], B[i])], "malla", (A[i][0] * 2, 9, 2.2) if not z else (A[i][0] * 2, 3.2, 2.2), "mali" + z); cuad(s, B[i], B[i + 1], Z[i + 1], Z[i], "malla", (0, 3.6, 3), "malb"); cuad(s, *[sg.add(p, (0, 0, .010)) for p in (B[i], B[i + 1], Z[i + 1], Z[i])], "malla", (0, 3.6, 1), "malc")
    for x, sx in ((1.045, 1), (.530, 1), (.530, -1), (1.045, -1)):                      # montantes de chapa
        d = interp(sorted([(p[0], p[1]) for p in R]), sx * x); n = sg.norm((sx * x * .9, d - 3.0, 0)); o = (sx * x, d, 0); e = lambda k, h, o=o, n=n: (o[0] + n[0] * k, o[1] + n[1] * k, h); t = (-n[1] * .022, n[0] * .022, 0)
        prisma(s, [e(.012, 2.615), e(.050, 2.585), e(.050, 2.130), e(.012, 2.110)], t, "torre2", fondo="torre2"); prisma(s, [e(.050, 2.130), e(.010, 2.065), e(-.200, 2.065), e(-.200, 2.095), e(.012, 2.110)], t, "torre2", fondo="torre2"); x < .6 and tubo(s, e(.02, 2.545), (o[0] * .85, 3.66, 2.540), .012, "torre2", 6)
    for sx in (1, -1):
        c = (sx * .800, 4.085, 2.420); n = sg.norm((sx * .60, .80, 0)); repuesto(s, sx, c, n)
def repuesto(s, sx, c, n):
    """Rueda de repuesto (disco sencillo) con el eje en la direccion n."""
    u = (-n[1], n[0], 0); f = lambda r, w, z: tuple(c[i] + r * (math.cos(w) * u[i] + (math.sin(w) if i == 2 else 0)) + z * n[i] for i in range(3)); m = 24; ch = "res_%d" % sx
    for (r0, z0), (r1, z1), k, q, cc in (((.330, 0), (.330, .135), "goma", 0, None), ((.330, .135), (.290, .139), "goma", 1, ch), ((.290, .139), (.270, .130), "plato", 1, ch), ((.270, .130), (.245, .060), "plato", 1, ch), ((.245, .060), (.150, .010), "plato", 1, ch)):
        for i in range(m): a, b = 2 * math.pi * i / m, 2 * math.pi * (i + 1) / m; w = (a + b) / 2; cuad(s, f(r0, a, z0), f(r0, b, z0), f(r1, b, z1), f(r1, a, z1), k, f((r0 + r1) / 2, w, -3) if q else f(0, 0, .07), cc)
    cara(s, [f(.150, 2 * math.pi * i / m, .010) for i in range(m)], "plato", f(0, 0, -1), ch); cara(s, [f(.330, 2 * math.pi * i / m, 0) for i in range(m)], "goma", f(0, 0, 1), ch + "b")
    tubo(s, f(0, 0, .0), f(0, 0, .075), .030, "torre2", 8); tubos(s, [f(.10, 0, .02), f(.10, math.pi, .02)], .018, "torre2", 6)
AS = (-.180, 3.330)                                      # antena de la bandera (x, d)
def tela(u, v):
    """Punto de la bandera: u del asta a la punta, v de abajo arriba. Mide 1,30 x 0,85 m, como la de los demas blindados."""
    h = 4.300 + .85 * v; w = 2 * math.pi * (1.15 * u - .12 * v); return (AS[0] + .060 * math.sqrt(u) * math.sin(w), AS[1] + .030 * (h - 3) + 1.255 * u, h - .20 * u ** 1.5 + .018 * u * math.cos(w))
def antenas(s):
    x, d = AS; tubo(s, (x, d, 2.620), (x, d, 2.760), .060, "torre2", 12); tubo(s, (x, d, 2.760), (x, d, 2.990), .034, "muelle", 9, .020); tubo(s, (x, d, 2.990), (x, d + .066, 5.180), .012, "antena", 5, .009); n, m = 14, 2
    for lado in (1, -1):
        for i in range(n):
            for j in range(m): L = [tela((i + a) / n, (j + b) / m) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))]; c = med(L); cuad(s, *L, "bandera", (c[0] - lado, c[1], c[2]), "band_%d" % lado)
    tubo(s, (.390, 1.450, 2.790), (.390, 1.450, 2.980), .030, "muelle", 9, .018); tubo(s, (.390, 1.450, 2.980), (.390, 1.510, 4.450), .010, "antena", 5, .006)
    tubo(s, (.560, 3.300, 2.560), (.560, 3.300, 2.690), .052, "torre2", 12); tubo(s, (.560, 3.300, 2.690), (.560, 3.300, 2.880), .024, "muelle", 8); tubo(s, (.560, 3.300, 2.880), (.560, 3.300, 3.330), .015, "antena", 6); tubo(s, (.560, 3.300, 3.040), (.560, 3.300, 3.060), .024, "antena", 7)        # mastil del sensor de viento, sin la bola

# Resolucion de cada pieza en la textura
ESCALA = {**{k: .20 for k in ("bajo", "bajo2", "hondo", "hueco", "antena", "muelle", "metal", "cadena_int", "guia", "lama")}, **{k: .40 for k in ("goma", "verde2", "arma", "conector", "zapata", "cadena", "torre2", "cable", "bidon")}, **{k: .60 for k in ("tubo", "cubierta", "tapa", "lona", "costado", "proa")}, "malla": .85, "guarda": .42, "cofre": .85, "popa": .72, "torre": .85, "cupula": .80, "glacis": .80, "rejilla": .60, "bandera": .55}
PROPIA = {"cof0_1": 1.35, "cof0_-1": 1.35, "tl0_1": 1.25, "tl1_-1": 1.10, "gra_1": 1.20, "coi0_1": .3, "coi0_-1": .3, "coi1_1": .3, "coi1_-1": .3}
LISAS = {"bajo", "bajo2", "hondo", "hueco", "antena", "muelle", "metal", "cadena_int", "guia", "lama", "goma", "verde2", "arma", "conector", "zapata", "cadena", "torre2", "cable", "cubo", "plato", "motriz", "negro", "bidon", "tubo", "lona", "cofre", "popa", "cubierta", "costado", "tapa", "glacis", "malla", "guarda"}      # sin dibujo: comparten una muestra de color
TONOS = {"cadena": 4, "conector": 4, "zapata": 3, "guia": 2}           # piezas de la cadena: varios tonos de oxido y barro, repartidos por eslabones
CURVAS, SUAVES = {"goma", "plato", "cubo", "torre", "tubo", "lona", "costado", "guarda", "cupula", "glacis", "bajo", "tapa"}, set()          # piezas redondas: su luz se suaviza
def normales(verts, tope=.80):
    """En las piezas redondas se promedian las normales de las caras vecinas a menos de unos 37 grados, para que no se vean las facetas."""
    G = {}
    for v in verts:
        if v["pos"] in SUAVES: G.setdefault(v["pos"], []).append(v)
    for L in G.values():
        N = list({tuple(round(c, 4) for c in v["normal"]) for v in L}); R = [sg.norm(tuple(map(sum, zip(*[m for m in N if sg.dot(m, v["normal"]) > tope])))) for v in L]
        for v, n in zip(L, R): v["normal"] = n
def build():
    s = sg.Ship(); HUESO[0] = BODY; casco(s); [rodaje(s, sx) for sx in (1, -1)]; torre(s); canon(s); HUESO[0] = BODY; SUAVES.clear(); SUAVES.update(tuple(p) for f in s.faces if f["kind"] in CURVAS for p in f["pts"]); rnd = random.Random(12)
    for f in s.faces:
        k = str(f["chart"]); f["esc"] = PROPIA.get(k, .80 if k[:3] in ("rue", "mot") else ESCALA.get(f["kind"], .8))
        if f["chart"] is None and f["kind"] in LISAS: f["liso"] = True; f["kind"] += "_%d" % rnd.randrange(TONOS[f["kind"]]) if f["kind"] in TONOS else ""
    return s

# ----------------------------------------------------------------------------- pintura
VERDE = (76, 84, 70)                                     # verde de la Infanteria de Marina: en las fotos es mas oscuro y mas gris que el del Ejercito
def tono(k, c=VERDE): return tuple(max(0, min(255, int(v * k))) for v in c)
LISOS = ("cubierta", "costado", "glacis", "proa", "guarda", "cofre", "popa", "torre", "tubo", "cupula", "tapa", "plato", "cubo", "motriz")
COLOURS = {k: VERDE for k in LISOS}
COLOURS.update({"verde2": tono(.90), "torre2": tono(.92), "bajo": tono(.34), "bajo2": tono(.46), "hondo": (24, 26, 23), "hueco": (16, 17, 16), "rejilla": (20, 21, 20), "lama": (42, 45, 40), "goma": (38, 38, 39), "cadena": (88, 68, 52), "cadena_int": (58, 48, 40), "zapata": (46, 45, 45), "conector": (100, 76, 58), "metal": (112, 112, 106), "muelle": (52, 56, 50), "cristal": (34, 44, 46),
                "faro": (206, 206, 196), "faro_n": (34, 38, 44), "piloto": (70, 34, 32), "arma": (40, 42, 45), "antena": (44, 46, 42), "bandera": (172, 26, 32), "lona": (68, 73, 57), "malla": tono(.34), "cable": (78, 66, 52), "bidon": (152, 130, 102), "negro": (34, 36, 38)})
COLOURS.update({"cadena_0": (88, 71, 57), "cadena_1": (79, 65, 54), "cadena_2": (95, 79, 64), "cadena_3": (84, 65, 50), "conector_0": (103, 80, 63), "conector_1": (90, 73, 60), "conector_2": (110, 89, 71), "conector_3": (97, 74, 56), "zapata_0": (46, 45, 45), "zapata_1": (54, 52, 50), "zapata_2": (62, 58, 53), "guia_0": (104, 80, 60), "guia_1": (118, 96, 76)})
PLAIN, GRIME = set(COLOURS), 0.3
NEGRO, ROJO, GUALDA = (26, 28, 28), (178, 28, 32), (236, 188, 30)
LETRAS_ = {**LETRAS, "I": [[(.12, 0), (.12, 1)]], "N": [[(0, 0), (0, 1), (.52, 0), (.52, 1)]], "F": [[(0, 0), (0, 1), (.48, 1)], [(0, .52), (.40, .52)]], "D": [[(0, 0), (0, 1), (.32, 1), (.52, .80), (.52, .20), (.32, 0), (0, 0)]], "M": [[(0, 0), (0, 1), (.32, .40), (.64, 1), (.64, 0)]]}
ANCHO = {" ": .34, "I": .24, "M": .64, "1": .34}
def rotulo(D, q, t, alto, ancho, col, w, u, corte=None, sep=.24):
    """Letra de plantilla encajada en su ancho. q(a, b): metros a lo largo y hacia arriba. corte: color de los puentes de la plantilla."""
    n = sum(ANCHO.get(c, .54) for c in t) + sep * (len(t) - 1); e = (ancho - w) / n; x = 0; g = max(1, int(w * u))
    for c in t:
        for L in LETRAS_[c]: P = [q(w / 2 + (x + a) * e, w / 2 + b * (alto - w)) for a, b in L]; D.line(P, fill=col, width=g, joint="curve"); [D.ellipse((p[0] - g / 2, p[1] - g / 2, p[0] + g / 2, p[1] + g / 2), fill=col) for p in P]
        if corte and c in "AFTERD": m = w / 2 + (x + (.27 if c in "AT" else .30)) * e; D.line([q(m, -.003), q(m, alto + .003)], fill=corte, width=max(1, int(w * .42 * u)))
        x += ANCHO.get(c, .54) + sep
def extra(img, d, charts, density, to_px):
    """Detalle pintado a tres veces el tamano y reducido: soldaduras, pernos, rejillas, malla, ruedas, cadena y marcas."""
    import numpy as np
    K_ = 3; A = np.asarray(img.convert("RGB")).astype(np.float32); rng = np.random.default_rng(21); g = np.zeros(A.shape[:2], np.float32)
    for n, p in ((90, .045), (340, .035)): g += p * (np.asarray(Image.fromarray(rng.random((n, n)).astype(np.float32)).resize(img.size, Image.BICUBIC)) * 2 - 1)
    r = np.asarray(Image.fromarray(rng.random((900, 900)).astype(np.float32)).resize(img.size, Image.BICUBIC)) * 2 - 1
    for c in charts:                                         # grano de fundicion en la torre y la cupula
        if c["faces"][0]["kind"] in ("torre", "cupula", "glacis", "proa") and not c.get("liso"): a, b, w, h = int(c["px"]), int(c["py"]), int(c["w"]) + 2, int(c["h"]) + 2; g[b:b + h, a:a + w] += .050 * r[b:b + h, a:a + w]
        if c.get("liso"): g[int(c["py"]):int(c["py"]) + int(c["h"]), int(c["px"]):int(c["px"]) + int(c["w"])] = 0
    lona_ = Image.fromarray(np.clip(A * (1 + g[..., None]), 0, 255).astype(np.uint8)).resize((img.width * K_, img.height * K_), Image.NEAREST)
    pinta(lona_, charts, density * K_, lambda c, p: tuple(v * K_ for v in to_px(c, p))); img.paste(lona_.resize(img.size, Image.BOX))
BORDES = {"cofre", "popa", "costado", "tapa"}
def emblema(D, q, u, col=NEGRO):
    """Emblema de la Infanteria de Marina: ancla entre dos fusiles cruzados, con la corona encima. q(a, b): metros desde el centro."""
    g = lambda w: max(1, int(w * u)); L = lambda P, w: D.line([q(*p) for p in P], fill=col, width=g(w), joint="curve"); po = lambda P: D.polygon([q(*p) for p in P], fill=col)
    for z in (1, -1):                                        # fusiles, con la culata abajo
        a = (z * -.170, -.130); b = (z * .150, .085); L([a, b], .012); L([(z * -.060, -.056), (z * .110, .058)], .017); po([(z * -.185, -.158), (z * -.150, -.150), (z * -.075, -.078), (z * -.098, -.066), (z * -.190, -.120)]); L([(z * -.075, -.066), (z * -.058, -.092)], .010); L([(z * .150, .085), (z * .180, .106)], .006)
    L([(0, .062), (0, -.150)], .020); L([(-.062, .030), (.062, .030)], .015); L([(.024 * math.sin(w), .084 + .024 * math.cos(w)) for w in (math.pi * k / 8 for k in range(17))], .010)
    L([(.098 * math.sin(w), -.058 - .098 * math.cos(w)) for w in (math.radians(-66 + 132 * k / 14) for k in range(15))], .018); [po([(z * .112, -.062), (z * .070, -.092), (z * .106, -.122)]) for z in (1, -1)]
    po([(-.062, .122), (.062, .122), (.068, .144), (-.068, .144)]); [L([(z * .056, .144), (z * .078, .176), (z * .050, .200), (0, .192)], .010) for z in (1, -1)]; [L([(z * .024, .144), (z * .032, .172), (0, .196)], .008) for z in (1, -1)]; L([(0, .192), (0, .224)], .009); L([(-.014, .212), (.014, .212)], .008)
def pinta(hoja, charts, density, to_px_):
    """Cada pieza se pinta en su propio recorte, para que ninguna linea invada a las vecinas."""
    JU, TO, LU = tono(.46), tono(.64), tono(1.20); rnd = random.Random(8); ch = {}
    for c in charts:
        if c.get("liso"): continue
        x0_, y0_ = int(3 * c["px"] - 6), int(3 * c["py"] - 6); hueco = hoja.crop((x0_, y0_, x0_ + int(3 * c["w"]) + 12, y0_ + int(3 * c["h"]) + 12)); D = ImageDraw.Draw(hueco); to_px = lambda c, p, x0_=x0_, y0_=y0_: (lambda v: (v[0] - x0_, v[1] - y0_))(to_px_(c, p))
        key = str(c["key"]); ch[key] = c; u = density * M * c["k"]; lw = max(2, round(.009 * u)); q = lambda x, d, h, c=c: to_px(c, Q(x, d, h)); sx = -1 if "-1" in key else 1; kind = c["faces"][0]["kind"]
        def linea(a, b, col=JU, w=1.0): D.line([q(*a), q(*b)], fill=col, width=max(1, int(lw * w)))
        def raya(L, col=JU, w=1.0): D.line([q(*p) for p in L], fill=col, width=max(1, int(lw * w)), joint="curve")
        def poli(L, col): D.polygon([q(*p) for p in L], fill=col)
        def punto(p, r=.010, col=TO): a = q(*p); g = r * u; D.ellipse((a[0] - g, a[1] - g, a[0] + g, a[1] + g), fill=col)
        def perno(p, r=.013): a = q(*p); g = r * u; D.ellipse((a[0] - g * 1.25, a[1] - g * .85, a[0] + g * 1.25, a[1] + g * 1.6), fill=tono(.55)); D.ellipse((a[0] - g, a[1] - g, a[0] + g, a[1] + g), fill=tono(.92)); D.ellipse((a[0] - g * .7, a[1] - g * .8, a[0] + g * .5, a[1] + g * .3), fill=tono(1.26))
        def soldadura(L, w=1.0): raya(L, tono(.72), 2.2 * w); raya([sg.add(p, (0, .004, .004)) for p in L], tono(1.12), .7 * w)
        if kind in BORDES:                                                                          # cantos: filo gastado por fuera y sombra por dentro
            E = {}
            for f in c["faces"]:
                P = f["pts"]
                for a, b in zip(P, P[1:] + P[:1]): k = tuple(sorted((tuple(round(v, 2) for v in a), tuple(round(v, 2) for v in b)))); E[k] = E.get(k, 0) + 1
            for (a, b), n in E.items():
                if n == 1: D.line([to_px(c, a), to_px(c, b)], fill=tono(.80), width=int(lw * 2.4)); D.line([to_px(c, a), to_px(c, b)], fill=tono(1.12), width=max(1, int(lw * .9)))
        if key == "glacis":
            G = lambda x, d: (x, d, GLA(d)); soldadura([G(-.60, -1.34), G(-.50, -.36)]); soldadura([G(.62, -1.34), G(.60, -.36)]); raya([G(-1.05, -1.345), G(1.05, -1.345)], tono(1.16), 1.6)
            for w, t in ((9, .78), (5, .62)): raya([(.345 * math.sin(a), -.045 + .345 * math.cos(a), 1.66) for a in (2 * math.pi * k / 30 for k in range(31))], tono(t), w)
            for _ in range(420): x, d = rnd.uniform(-1.05, 1.05), rnd.uniform(-1.33, .1); punto(G(x, d), rnd.uniform(.003, .013), tono(rnd.choice((.88, .93, 1.07, 1.12))))
            for _ in range(26): x, d = rnd.uniform(-1.0, 1.0), rnd.uniform(-1.30, -.45); raya([G(x, d), G(x + rnd.uniform(-.05, .05), d - rnd.uniform(.02, .10))], tono(rnd.uniform(1.10, 1.22)), rnd.uniform(.4, .9))
        elif key == "pro":
            for _ in range(500): x = rnd.uniform(-1.0, 1.0); d = rnd.uniform(-1.33, -.40); punto((x, d, .8), rnd.uniform(.004, .014), rnd.choice(((92, 88, 72), (86, 86, 70), tono(.86), tono(.92))))
        elif key == "cub0":
            for w, t in ((14, .84), (9, .70), (5, .54)): raya([(1.12 * math.sin(a), 1.55 + 1.10 * math.cos(a), 1.67) for a in (2 * math.pi * k / 40 for k in range(41))], tono(t), w)
            for w, t in ((9, .78), (5, .62)): raya([(.345 * math.sin(a), -.045 + .345 * math.cos(a), 1.67) for a in (2 * math.pi * k / 30 for k in range(31))], tono(t), w)
            [soldadura([(z * .70, -.04, 1.66), (z * 1.02, .35, 1.66), (z * 1.18, .90, 1.66)]) for z in (1, -1)]
        elif key[:4] == "loa_":                                                                      # rejillas de entrada de aire del motor
            for d0, d1 in ((3.10, 3.60), (3.66, 4.14), (4.20, 4.74)):
                g = lambda d, t: (sx * (interp([(3.02, .52), (3.35, .62), (3.62, .68), (3.90, .70), (5.2, .70)], d) + .20 * t), d, interp([(3.02, 1.672), (3.35, 1.775), (3.62, 1.868), (3.90, 1.898), (4.60, 1.895), (5.0, 1.862)], d) * (1 - t) + 1.65 * t)
                n = int((d1 - d0) / .034); poli([g(d0, .10), g(d1, .10), g(d1, .94), g(d0, .94)], tono(.40)); [raya([g(d0 + (d1 - d0) * (k + .5) / n, .12), g(d0 + (d1 - d0) * (k + .5) / n, .92)], tono(.98), 1.5) for k in range(n)]; raya([g(d0, .10), g(d1, .10), g(d1, .94), g(d0, .94), g(d0, .10)], tono(.94), 2.0)
        elif key == "lomo":
            for d in (3.62, 4.30, 4.98): raya([(-.66, d, 1.88), (.66, d, 1.88)], JU, 1.2)
            raya([(0, 3.62, 1.9), (0, 4.98, 1.9)], JU, 1.2); [perno((x, d, 1.89), .012) for x in (-.60, -.08, .08, .60) for d in (3.70, 4.22, 4.38, 4.90)]
        elif key[:4] == "cof0":
            X = sx * 1.816; q2 = (lambda a, b: q(X, 2.400 - a, 1.520 + b)) if sx < 0 else (lambda a, b: q(X, .625 + a, 1.520 + b))
            for _ in range(60): d = rnd.uniform(.58, 2.44); l = rnd.uniform(.02, .12); linea((X, d, 1.655), (X, d + rnd.uniform(-.004, .004), 1.655 - l), tono(rnd.uniform(.88, .97)), rnd.uniform(.6, 1.8))
            rotulo(D, q2, "INFANTERIA DE MARINA", .104, 1.775, NEGRO, .0215, u, VERDE); [perno((X, d, 1.645), .009) for d in (.575, 2.45)]
        elif key[:4] in ("cov0", "cov1"):
            d0, d1, x0, x1 = (.555, 2.470, 1.345, 1.816) if key[3] == "0" else (3.930, 4.690, 1.275, 1.816); H_ = 1.69 if key[3] == "0" else 1.676
            if key[3] == "0": linea((sx * x0, (d0 + d1) / 2, H_), (sx * x1, (d0 + d1) / 2, H_), JU, 1.4)
            for _ in range(60): punto((sx * rnd.uniform(x0, x1), rnd.uniform(d0, d1), H_), rnd.uniform(.004, .014), tono(rnd.choice((.90, 1.07, 1.12))))
        elif key[:4] == "cof1": [perno((sx * 1.816, d, h), .010) for d in (3.97, 4.65) for h in (1.525, 1.635)]
        elif key[:4] == "fil_":
            X = sx * 1.656; [perno((X, d, h), .012) for d, h in ((2.64, 1.53), (2.64, 1.69), (2.86, 1.53), (3.12, 1.53), (3.38, 1.53), (3.62, 1.53), (3.62, 1.74), (3.12, 1.75), (2.86, 1.75))]
            for _ in range(34): d = rnd.uniform(2.65, 3.64); l = rnd.uniform(.03, .18); linea((X, d, 1.77), (X, d + rnd.uniform(-.004, .004), 1.77 - l), tono(rnd.uniform(.88, .97)), rnd.uniform(.6, 1.8))
        elif key[:4] in ("fis_", "fit_"): [perno((sx * x, d, 1.779), .010) for x in (1.11, 1.62) for d in ((2.84, 3.05, 3.24, 3.45, 3.64) if key[2] == "s" else (2.64, 2.76))]
        elif key[:3] == "crt":
            n = int(key[3]); X = {0: 1.337, 1: 1.697, 2: 1.057}[n]
            for d, h, r in {0: ((.480, 1.583, .058), (.340, 1.570, .046), (.205, 1.555, .034), (.090, 1.540, .024)), 1: ((2.510, 1.625, .020),), 2: ((4.965, 1.588, .050), (4.860, 1.580, .040), (4.775, 1.568, .032))}[n]: punto((sx * X, d, h), r * 1.22, tono(1.08)); punto((sx * X, d, h), r, (24, 26, 23))
        elif key[:4] == "lat_":
            F = lambda d, h: (sx * 1.05, d, h)
            for _ in range(700): d = rnd.uniform(-1.2, 5.1); punto(F(d, .56 + abs(rnd.gauss(0, .13))), rnd.uniform(.005, .018), rnd.choice(((92, 88, 72), (84, 84, 70), (98, 92, 76))))
            soldadura([F(-.9, 1.05), F(5.0, 1.05)], .8); raya([F(-1.0, 1.42), F(5.0, 1.42)], tono(.60), 6)
        elif key[:4] == "gua_":
            p = lambda x, d: (sx * x, d, interp(GUA, d)); [perno(p(1.76, d), .011) for d in (-1.0, -.45, .15, 2.55, 3.95, 4.80, 5.35)]; [perno(p(1.16, d), .011) for d in (-1.0, -.45, .15, 4.95, 5.35)]
            for _ in range(420): x, d = rnd.uniform(1.12, 1.80), rnd.uniform(-1.2, 5.5); punto(p(x, d), rnd.uniform(.004, .016), rnd.choice((tono(.90), tono(1.08), (92, 90, 74))))
            [raya([p(1.80, d), p(1.795, d + rnd.uniform(.03, .12))], tono(1.25), rnd.uniform(.5, 1.1)) for d in (rnd.uniform(-1.2, 5.4) for _ in range(40))]
        elif key[:4] == "fal_":
            for _ in range(60): x = rnd.uniform(1.10, 1.80); punto((sx * x, -1.36, rnd.uniform(1.14, 1.33)), rnd.uniform(.004, .013), rnd.choice(((44, 44, 44), (48, 47, 45), (42, 42, 42))))
        elif key[:3] in ("tl0", "tl1", "tl2", "tlt"):
            p = lambda d, h: (sx * piel_t(sx, max(.45, min(3.7, d)), h), d, h); a, b = {"0": (.10, 1.0), "1": (1.0, 2.3), "2": (2.3, 3.6), "t": (3.5, 3.78)}[key[2]]
            for _ in range(int(150 * (b - a))): d = rnd.uniform(a, b); h = rnd.uniform(1.95, 2.55); l = rnd.uniform(.04, .26); raya([p(d, h), p(d + rnd.uniform(-.006, .006), h - l)], tono(rnd.uniform(.93, .985) if rnd.random() < .75 else rnd.uniform(1.02, 1.06)), rnd.uniform(.8, 3.0))
            if key[2] != "t": N_ = 14; soldadura([p(a + (b - a) * k / N_, 1.815 + .012 * math.sin(7 * k + a * 9) + (.05 * max(0, a + (b - a) * k / N_ - 2.6))) for k in range(N_ + 1)], .9)
            for _ in range(int(90 * (b - a))): punto(p(rnd.uniform(a, b), 1.72 + abs(rnd.gauss(0, .10))), rnd.uniform(.004, .013), rnd.choice(((90, 88, 74), (84, 84, 70))))
            if key == "tl0_1": e = lambda a_, b_: q(*p(.480 + a_ * 1.0, 1.990 + b_)); emblema(D, e, u)
            if key == "tl1_-1": e = lambda a_, b_: q(*p(2.222 - a_, 2.392 + b_)); rotulo(D, e, "313", .185, .318, NEGRO, .030, u, None, .30)
            if key[2] == "1" and sx > 0 or key[2] == "2": [perno(p(d, h), .012) for d, h in ((1.35, 2.42), (1.95, 2.10), (2.75, 2.12), (3.05, 2.33)) if a < d < b]
        elif key == "tet":
            def T_(x, d): return (x, d, 2.7)
            soldadura([T_(.62 * math.cos(a) + .05, 2.18 + .75 * math.sin(a)) for a in (math.pi * (-.55 + 1.1 * k / 20) for k in range(21))], .8)
            for (X, Y, R) in ((.440, 2.18, .335), (-.740, 3.26, .19), (-.545, 2.16, .70)):
                for w, t in ((8, .80), (4, .62)): raya([T_(X + R * math.cos(a), Y + R * math.sin(a)) for a in (2 * math.pi * k / 30 for k in range(31))], tono(t), w)
            for _ in range(500): punto(T_(rnd.uniform(-1.0, .85), rnd.uniform(.5, 3.6)), rnd.uniform(.004, .016), tono(rnd.choice((.88, .93, 1.07, 1.10))))
            [punto(T_(x, d), .040, tono(.70)) for x, d in ((.62, 1.40), (.18, 3.18), (-.20, 1.25))]; [raya([T_(x - .055, d), T_(x + .055, d)], tono(1.12), 2.0) for x, d in ((.05, 3.42), (.40, 3.40), (-.35, 3.44))]
        elif key[:3] == "cup" and key[3] in "0123":
            for _ in range(90): a = rnd.uniform(0, 6.28); r = rnd.uniform(.4, .98); punto((-.545 + .665 * r * math.sin(a), 2.16 - .735 * r * math.cos(a), interp([(.52, 3.05), (.70, 3.0), (.86, 2.925), (.985, 2.815)], r)), rnd.uniform(.004, .012), tono(rnd.choice((.88, .93, 1.08))))
        elif key in ("esc", "esl", "tapa"):
            X, Y, H_, R = {"esc": (-.545, 2.33, 3.09, .19), "esl": (.45, 2.18, 2.797, .24), "tapa": (0, -.045, 1.70, .20)}[key]; raya([(X + R * math.cos(a), Y + R * math.sin(a), H_) for a in (2 * math.pi * k / 26 for k in range(27))], TO, 1.4); [perno((X + (R + .035) * math.cos(a), Y + (R + .035) * math.sin(a), H_), .008) for a in (math.pi * k / 4 for k in range(8))]
        elif key[:4] == "gra_":
            x0 = 1.05; g0, g1, h0 = (2.315, 2.845, 2.425) if sx > 0 else (2.320, 2.905, 2.335); [linea((sx * x0, d, h0 + .02), (sx * x0, d, h0 + .225), tono(1.10), 1.2) for d in (g0 + .012, g1 - .012)]
            if sx > 0: rotulo(D, lambda a_, b_: q(x0 - .03 * b_, 2.485 + a_, h0 + .052 + b_), "313", .100, .190, NEGRO, .019, u, None, .30)
            for _ in range(22): d = rnd.uniform(g0, g1); linea((sx * x0, d, h0 + .23), (sx * x0, d, h0 + .23 - rnd.uniform(.03, .15)), tono(rnd.uniform(.88, .97)), rnd.uniform(.6, 1.6))
        elif key[:4] == "lona":
            if key == "lona0":
                for k in range(20): a = rnd.uniform(-1, 1); x, h = .50 * a, rnd.uniform(1.88, 2.50); l = rnd.uniform(.10, .30); w = math.atan2(x, h - 2.10) + rnd.uniform(-.35, .35); P = [(x + l * t * math.sin(w), -.1, h + l * t * math.cos(w) + .015 * math.sin(3 * t)) for t in (0, .35, .7, 1)]; [raya(P, tono(t, COLOURS["lona"]), w_) for t, w_ in ((.93, 7), (.86, 3.6), (.80, 1.6))]; [raya([(a_ + .016, b_, c_ + .012) for a_, b_, c_ in P], tono(t, COLOURS["lona"]), w_) for t, w_ in ((1.05, 5), (1.12, 2.0))]
            elif key == "lona2":
                for k in range(5): raya([(-.62 + .124 * i, -.05, 1.715 + .024 * k + .004 * math.sin(i * 2.1 + k)) for i in range(11)], tono(.62, COLOURS["lona"]), 2.0); raya([(-.62 + .124 * i, -.05, 1.725 + .024 * k + .004 * math.sin(i * 2.1 + k)) for i in range(11)], tono(1.18, COLOURS["lona"]), 1.2)
        elif key == "lonam":
            for a_, b_ in (((-.76, 3.00), (-.60, 2.86)), ((-.68, 3.04), (-.52, 2.94)), ((-.40, 3.02), (-.50, 2.90)), ((-.36, 2.92), (-.46, 2.82)), ((-.70, 2.84), (-.56, 2.80))): [linea((a_[0], 1.25, a_[1]), (b_[0], 1.25, b_[1]), tono(t, COLOURS["lona"]), w_) for t, w_ in ((.90, 6), (.80, 2.4))]
        elif key[:3] == "mal":                                                                       # malla de la cesta: alambre en rombos sobre el hueco
            if key not in ("malb", "malc"):
                P_ = [(1.170, 3.560), (1.110, 3.705), (.980, 3.825), (.770, 3.935), (.500, 4.015), (.250, 4.050), (0, 4.055)]; P_ = [(1.165, 3.420)] + P_ + [(-x, d) for x, d in P_[:-1]][::-1] + [(-1.165, 3.420)]; S = [0]
                for a, b in zip(P_, P_[1:]): S.append(S[-1] + math.dist(a, b))
                f = lambda t, h: (interp(list(zip(S, [p[0] for p in P_])), t), interp(list(zip(S, [p[1] for p in P_])), t), h); n = int(S[-1] / .062)
                for k in range(-4, n + 1):
                    for z in (1, -1): L = [(k * .062 + (.27 * v if z > 0 else .27 * (1 - v)), 2.145 + .27 * v) for v in (0, .25, .5, .75, 1)]; raya([f(t, h) for t, h in L if 0 <= t <= S[-1]] or [f(0, 2.2)] * 2, tono(1.02), 1.15)
            else:
                for k in range(80): x = -1.2 + .062 * k; [linea((x, 3.40, 2.14), (x + z * .40, 4.08, 2.14), tono(.98), 1.1) for z in (1, -1)]
        elif key[:4] == "rel_": [raya([(sx * .915, d, 1.70), (sx * 1.10, d, 1.70)], tono(.92), 1.7) for d in (3.975 + .034 * k for k in range(21))]
        elif key == "popab":
            y = 5.285; [perno((x, y, .93), .012) for x in (-.72, .72)]
            for _ in range(420): x = rnd.uniform(-.8, .8); punto((x, y, .58 + abs(rnd.gauss(0, .10))), rnd.uniform(.004, .014), rnd.choice(((94, 90, 74), (86, 86, 70), (100, 94, 78))))
        elif key[:4] == "reg_": y = 5.30; [perno((sx * x, y, h), .010) for x in (.258, .372, .487) for h in (.858, 1.022)]
        elif key[:4] == "tel": [perno((-1.085, d, h), .009) for d in (4.71, 5.04) for h in (1.68, 1.825)]
        elif key[:4] == "bid_":
            X = sx * 1.09; w = .017 if sx > 0 else -.043; L = [(3.000 + w, 2.24), (3.265 + w, 2.24), (3.265 + w, 2.54), (3.000 + w, 2.54)]; m_ = (3.132 + w, 2.39); C_ = COLOURS["bidon"]
            [(linea((X, *mez(a, m_, .10)), (X, *mez(a, m_, .74)), tono(.80, C_), 2.6), linea((X, *[v + .007 for v in mez(a, m_, .10)]), (X, *[v + .007 for v in mez(a, m_, .74)]), tono(1.10, C_), 1.0)) for a in L]; poli([(X, 3.112 + w, 2.20), (X, 3.152 + w, 2.20), (X, 3.152 + w, 2.57), (X, 3.112 + w, 2.57)], (96, 88, 58)); poli([(X, 3.106 + w, 2.33), (X, 3.158 + w, 2.33), (X, 3.158 + w, 2.37), (X, 3.106 + w, 2.37)], (58, 56, 50))
        elif key[:3] == "far":
            m = [m3(p) for f in c["faces"] for p in f["pts"]]; o = tuple(sum(p[i] for p in m) / len(m) for i in range(3)); a = q(*o); claro = kind == "faro"
            for g, col in ((.058, tono(.70)), (.050, (214, 212, 202) if claro else (30, 33, 40)), (.020, (238, 238, 232) if claro else (62, 68, 80))): g *= u; D.ellipse((a[0] - g, a[1] - g, a[0] + g, a[1] + g), fill=col)
        elif key[:3] == "pil":
            m = [m3(p) for f in c["faces"] for p in f["pts"]]; o = tuple(sum(p[i] for p in m) / len(m) for i in range(3)); a = q(*o)
            for g, col in ((.046, tono(.50)), (.036, (118, 34, 32)), (.014, (168, 70, 60))): g *= u; D.ellipse((a[0] - g, a[1] - g, a[0] + g, a[1] + g), fill=col)
        elif key[:2] in ("ca", "cb", "ev") and key[2:].isdigit():
            t0, t1 = {"ca": (-3.55, -2.0), "cb": (-1.25, -.42), "ev": (-1.97, -1.30)}[key[:2]]
            for _ in range(16): a = rnd.uniform(-.09, .09); t = rnd.uniform(t0, t1 - .2); raya([K(a, t, .1), K(a, t + rnd.uniform(.05, .22), .1)], tono(rnd.choice((.88, 1.08, 1.14))), rnd.uniform(.5, 1.4))
        elif key == "con_%d" % sx:
            for f in c["faces"]:
                W = [m3(p) for p in f["pts"]]
                if len(W) == 4: m = med(W); [punto(mez(m, mez(W[a], W[b], .5), .52), .0105, (34, 28, 24)) for a, b in ((0, 3), (1, 2))]
        hoja.paste(hueco, (x0_, y0_))
    D = ImageDraw.Draw(hoja); ruedas_pinta(D, ch, to_px_, density * M); bandera_pinta(D, ch, to_px_, lambda u, v: Q(*tela(u, v)))
def ruedas_pinta(D, ch, to_px, u0):
    """Cara de fuera de las ruedas, la tensora, los rodillos y la motriz: goma con polvo, aro, escalones de la llanta, tornillos y cubo."""
    rnd = random.Random(5)
    for sx in (1, -1):
        L = [("rue_%d_%d" % (sx, j), (d, HR), RR, 1) for j, d in enumerate(EJES)] + [("rue_%d_6" % sx, TEN, .318, 1)] + [("rod_%d_%d" % (sx, j), C, .160, 0) for j, C in enumerate(ROD)]
        for key, C, R, gr in L:
            c = ch[key]; u = u0 * c["k"]; k_ = R / .33; lw = max(2, round(.009 * u * (1 if gr else .7))); q = lambda r, w: to_px(c, Q(sx * 1.6, C[0] + r * math.sin(w), C[1] + r * math.cos(w))); o = q(0, 0); aro = lambda r, col, w: D.ellipse((o[0] - r * k_ * u, o[1] - r * k_ * u, o[0] + r * k_ * u, o[1] + r * k_ * u), outline=col, width=max(1, int(lw * w)))
            for _ in range(170 if gr else 50): r, w = rnd.uniform(R - .040 * k_, R - .003), rnd.uniform(0, 2 * math.pi); P = [q(r, w + .03 * i) for i in range(rnd.randint(2, 6))]; D.line(P, fill=rnd.choice(((60, 57, 53), (70, 65, 58), (46, 46, 46))), width=max(1, int(lw * rnd.uniform(.4, 1.2))))
            aro(.292, (28, 30, 27), 1.0); aro(.284, tono(1.16), 1.6); aro(.266, tono(.62), 2.0); aro(.250, tono(1.08), 1.2); aro(.216, tono(.58), 2.6); aro(.198, tono(1.06), 1.0); aro(.152, tono(.52), 2.6); aro(.142, tono(1.10), 1.2); aro(.074, tono(.42), 2.6); aro(.048, tono(.60), 1.2)
            for _ in range(60 if gr else 14): r, w = rnd.uniform(.08, .26) * k_, rnd.uniform(0, 6.28); a = q(r, w); g = rnd.uniform(.003, .009) * u; D.ellipse((a[0] - g, a[1] - g, a[0] + g, a[1] + g), fill=rnd.choice(((90, 86, 72), tono(.88), (84, 82, 68))))
            for k in range(10 if gr else 0): w = 2 * math.pi * (k + .5) / 10; a = q(.112 * k_, w); g = .017 * u; D.ellipse((a[0] - g, a[1] - g, a[0] + g, a[1] + g), fill=tono(.52))
            g = .014 * k_ * u; D.ellipse((o[0] - g, o[1] - g, o[0] + g, o[1] + g), fill=tono(1.24))
        c = ch["mot_%d" % sx]; u = u0 * c["k"]; lw = max(2, round(.009 * u)); o = to_px(c, Q(sx * 1.8, *MOT)); [D.ellipse((o[0] - r * u, o[1] - r * u, o[0] + r * u, o[1] + r * u), outline=col, width=max(1, int(lw * w))) for r, col, w in ((.200, tono(1.16), 1.4), (.188, tono(.56), 1.6), (.262, tono(.86), 1.2))]
        for k in range(11): w = 2 * math.pi * (k + .3) / 11; [(lambda a, g: D.ellipse((a[0] - g, a[1] - g, a[0] + g, a[1] + g), fill=col))(to_px(c, Q(sx * 1.8, MOT[0] + r * math.sin(w + dw), MOT[1] + r * math.cos(w + dw))), z * u) for r, dw, z, col in ((.222, 0, .024, tono(.60)), (.318, 0, .012, tono(1.18)))]
