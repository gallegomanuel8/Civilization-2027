"""MQ-9A Predator B (NR.05) del 233 Escuadron, Ala 23 del Ejercito del Aire y del Espacio, para tools/shipgen.py.

Modelo nuevo, hecho de cero. La plantilla (WAW_CW_Predator) no es este avion: es el MQ-1 Predator, mas pequeño, con la cola en V hacia abajo y misiles. Se
conservan su esqueleto, sus animaciones, su altura de vuelo y su envergadura en pantalla (210 unidades); el avion se amolda a esa medida.

Todo se da en metros: x (+ = izquierda del avion), d = distancia hacia popa desde la punta del morro y h = altura sobre la punta del morro, con el avion en el
suelo. Medidas sacadas de trece fotos resueltas a la vez (nueve de los NR.05-01, 02 y 04 españoles y cuatro de otros MQ-9A: desde arriba, desde abajo, de frente
y en vuelo con el tren recogido), con un error medio de 1 cm. Escala: 66 pies de envergadura y 36 de largo (datos del fabricante).
"""
import math
from PIL import Image, ImageDraw, ImageFont
import shipgen as sg

M, MORRO, Z0, TH = 10.40, -44.0, 116.4, math.radians(1.2)       # unidades por metro, y del morro, z de la punta del morro y giro que pone el lomo horizontal
CT, ST = math.cos(TH), math.sin(TH); FLEX = .45                 # flexion del ala en vuelo: lo que sube la punta (en las fotos, de 0,32 a 0,56 m)
def Q(x, d, h): a, b = d - 5.5, h - .2; return (x * M, MORRO + (5.5 + a * CT + b * ST) * M, Z0 + (.2 + b * CT - a * ST) * M)
def m3(p): a, b = (p[1] - MORRO) / M - 5.5, (p[2] - Z0) / M - .2; return (p[0] / M, 5.5 + a * CT - b * ST, .2 + b * CT + a * ST)
DUROS = set()                                   # vertices de la arista del costado: canto vivo, la luz no se funde de un lado al otro
def clave(p): return tuple(round(c, 2) for c in Q(*p))

def cara(S, P, kind, c, chart=None):
    """Poligono plano en metros. c: punto interior (para orientar la cara hacia fuera)."""
    P = [Q(*p) for p in P]; L = []
    for p in P:
        if not L or math.dist(p, L[-1]) > 1e-4: L.append(p)
    if len(L) > 2 and math.dist(L[0], L[-1]) < 1e-4: L.pop()
    if len(L) < 3: return
    n = sg.cross(sg.sub(L[1], L[0]), sg.sub(L[2], L[0]))
    if sg.dot(n, n) < 1e-10: return
    S.face(L, kind, Q(*c), chart=chart); S.faces[-1]["bone_name"] = "bone_BODY"
def med(P): return tuple(sum(p[i] for p in P) / len(P) for i in range(3))
def interp(T, d):
    if d <= T[0][0]: return T[0][1]
    for a, b in zip(T, T[1:]):
        if d <= b[0]: t = (d - a[0]) / (b[0] - a[0]); return a[1] + (b[1] - a[1]) * t
    return T[-1][1]
def curva(T, d):
    """Interpolacion suave (Hermite monotona) de una tabla."""
    if d <= T[0][0]: return T[0][1]
    if d >= T[-1][0]: return T[-1][1]
    k = next(i for i in range(len(T) - 1) if d <= T[i + 1][0]); s = [(b[1] - a[1]) / (b[0] - a[0]) for a, b in zip(T, T[1:])]
    m = lambda i: s[0] if i == 0 else s[-1] if i == len(T) - 1 else 0 if s[i - 1] * s[i] <= 0 else 2 * s[i - 1] * s[i] / (s[i - 1] + s[i])
    H = T[k + 1][0] - T[k][0]; t = (d - T[k][0]) / H; return T[k][1] * (2 * t ** 3 - 3 * t * t + 1) + m(k) * H * (t ** 3 - 2 * t * t + t) + T[k + 1][1] * (3 * t * t - 2 * t ** 3) + m(k + 1) * H * (t ** 3 - t * t)
def loft(S, R, kind, zona, fin=(False, False), nom=None):
    """Piel entre anillos cerrados de igual numero de puntos."""
    ce = [med(r) for r in R]; z = zona if callable(zona) else lambda n: zona
    for (A, B), (a, b) in zip(zip(R, R[1:]), zip(ce, ce[1:])):
        c = med([a, b])
        for k in range(len(A)):
            j = (k + 1) % len(A)
            for P in ([A[k], A[j], B[j]], [A[k], B[j], B[k]]):
                n = sg.cross(sg.sub(P[1], P[0]), sg.sub(P[2], P[0])); n = n if sg.dot(n, sg.sub(med(P), c)) >= 0 else sg.mul(n, -1); cara(S, P, kind, c, z(sg.norm(n) if sg.dot(n, n) > 1e-16 else (0, 0, 1)))
    for q, r, c, o in ((0, R[0], ce[0], ce[1]), (1, R[-1], ce[-1], ce[-2])):
        if fin[q]:
            for a, b in zip(r, r[1:] + r[:1]): cara(S, [a, b, c], kind, o, (nom or str(zona)) + "_t%d" % q)
def lados(nom, up=.72): return lambda n: nom + ("_s" if n[2] > up else "_b" if n[2] < -up else "_i" if n[0] > 0 else "_d")
def disco(c, eje, r, n=16):
    a, b = [k for k in range(3) if k != eje]; r = r if isinstance(r, tuple) else (r, r); out = []
    for k in range(n): w = 2 * math.pi * k / n; p = list(c); p[a] += r[0] * math.cos(w); p[b] += r[1] * math.sin(w); out.append(tuple(p))
    return out
def tubo(S, a, b, r, kind, seg=8, r1=None, chart=None, tapas=True):
    ax = sg.norm(sg.sub(b, a)); u = sg.norm(sg.cross(ax, (0, 0, 1) if abs(ax[2]) < .9 else (1, 0, 0))); v = sg.cross(ax, u); r1 = r if r1 is None else r1
    A, B = [[tuple(p[i] + g * (math.cos(w) * u[i] + math.sin(w) * v[i]) for i in range(3)) for w in (2 * math.pi * k / seg for k in range(seg))] for p, g in ((a, r), (b, r1))]; c = med([a, b])
    for k in range(seg): cara(S, [A[k], A[(k + 1) % seg], B[(k + 1) % seg], B[k]], kind, c, chart)
    if tapas: r > .004 and cara(S, A, kind, c, chart and chart + "_t"); r1 > .004 and cara(S, B, kind, c, chart and chart + "_t")

# ----------------------------------------------------------------------------- fuselaje
TECHO = [(0, .008), (.04, .055), (.1, .122), (.17, .191), (.25, .263), (.32, .333), (.40, .403), (.47, .470), (.55, .537), (.63, .598), (.71, .660), (.79, .717), (.87, .766), (.96, .812), (1.06, .850), (1.16, .880), (1.26, .899),
         (1.36, .909), (1.50, .914), (1.62, .910), (1.74, .898), (1.86, .880), (1.98, .856), (2.10, .827), (2.22, .799), (2.34, .771), (2.46, .743), (2.58, .717), (2.70, .693), (2.82, .672), (2.94, .658), (3.10, .649), (3.30, .645),
         (3.70, .648), (4.20, .657), (4.80, .671), (5.50, .685), (6.20, .700), (7.0, .721), (7.40, .732), (7.66, .738)]
ANCHO = [(0, .030), (.02, .090), (.05, .137), (.10, .195), (.15, .240), (.20, .278), (.30, .335), (.40, .380), (.50, .420), (.60, .452), (.80, .503), (1.0, .531), (1.2, .543), (1.5, .546), (1.8, .542), (2.1, .537), (2.4, .532), (2.8, .524),
         (3.2, .516), (3.6, .509), (4.0, .506), (4.36, .517), (4.6, .537), (4.86, .565), (5.3, .572), (6.2, .572), (6.5, .553), (6.65, .530), (6.8, .517), (7.0, .509), (8.1, .509), (8.5, .500), (9.0, .485), (9.45, .461), (9.6, .456), (9.7, .448),
         (9.8, .435), (9.9, .415), (10.0, .387), (10.1, .359), (10.2, .333), (10.25, .320)]
ARISTA = [(0, 0), (.5, .020), (1.1, .032), (1.9, .054), (2.65, .075), (3.5, .092), (4.36, .112), (4.6, .165), (4.86, .258), (5.3, .250), (6.0, .200), (6.5, .158), (6.8, .164), (7.2, .173), (7.6, .180), (8.0, .188), (8.3, .193), (8.56, .200),
          (8.87, .222), (9.18, .257), (9.48, .307), (9.74, .357), (9.95, .408), (10.13, .474), (10.25, .560)]
PANZA = [(0, -.008), (.02, -.045), (.06, -.084), (.10, -.125), (.14, -.168), (.18, -.206), (.23, -.245), (.29, -.281), (.35, -.305), (.41, -.325), (.47, -.339), (.54, -.350), (.61, -.355), (.72, -.357), (.85, -.355), (1.3, -.340), (1.75, -.322),
         (2.3, -.306), (2.9, -.289), (3.5, -.272), (4.1, -.258), (4.8, -.243), (5.5, -.232), (6.3, -.216), (6.9, -.193), (7.4, -.156), (7.9, -.093), (8.2, -.050), (8.6, -.008), (9.05, .020), (9.4, .058), (9.55, .086), (9.71, .122), (9.86, .168), (10.02, .222), (10.15, .262), (10.25, .298)]
# perfiles normalizados: (altura entre la arista y el techo, x/ancho); cupula del morro, cuerpo de lomo plano y capo del motor
CUPULA = [(0, 1), (.07, .985), (.19, .958), (.30, .928), (.42, .886), (.535, .835), (.65, .765), (.765, .655), (.88, .475), (.945, .32), (.985, .165), (1, 0)]
CUERPO = [(0, 1), (.07, .995), (.20, .968), (.31, .940), (.41, .905), (.545, .832), (.68, .755), (.80, .682), (.885, .605), (.95, .475), (.985, .29), (1, 0)]
BAJO = [(0, 1), (.10, .965), (.257, .90), (.48, .745), (.69, .592), (.86, .455), (.96, .335), (1, .19), (1, 0)]       # de la arista a la panza
# gondola de la toma de aire y capo: (d, x y h del pliegue con el lomo, semiancho, altura del ancho mayor, techo)
GONDOLA = [(7.70, .100, .778, .180, .885, 1.018), (7.73, .108, .755, .196, .887, 1.032), (7.76, .118, .728, .210, .890, 1.050), (7.80, .150, .690, .228, .893, 1.070), (7.90, .225, .690, .255, .895, 1.108), (8.05, .285, .690, .300, .885, 1.148), (8.22, .335, .655, .350, .850, 1.188),
           (8.40, .380, .600, .398, .790, 1.212), (8.55, .412, .540, .425, .700, 1.222), (8.80, .440, .480, .443, .640, 1.226), (9.10, .450, .460, .452, .600, 1.227), (9.40, .450, .460, .451, .600, 1.223), (9.45, .449, .465, .449, .600, 1.180),
           (9.52, .446, .47, .447, .60, 1.118), (9.60, .440, .475, .443, .600, 1.056), (9.80, .420, .490, .425, .600, 1.020), (10.0, .374, .510, .380, .610, .975), (10.15, .338, .530, .343, .615, .944), (10.25, .314, .550, .318, .620, .925)]
NG = 9
def alto(d, solo=False):
    """Mitad superior (x >= 0) de la seccion, de la arista al eje: 10 puntos del cuerpo y NG de la gondola (antes de ella, lomo plano)."""
    W, C = curva(ANCHO, d), curva(ARISTA, d)
    if d < 8.05 or solo:
        T = curva(TECHO, d); f = max(0, min(1, (d - 1.5) / 1.6)); f = f * f * (3 - 2 * f); P = [((a[1] * (1 - f) + b[1] * f) * W, C + (a[0] * (1 - f) + b[0] * f) * (T - C)) for a, b in zip(CUPULA, CUERPO)]
        base, x0, h0 = P[:10], P[10][0], P[10][1]
        return base + [(x0 * (1 - k / (NG - 1)), h0 + (T - h0) * (1 - (1 - k / (NG - 1)) ** 2)) for k in range(NG)]
    xc, hc, a, hm, T = [curva([(g[0], g[i]) for g in GONDOLA], d) for i in range(1, 6)]
    L = [(b * W, C + t * (.738 - C)) for t, b in CUERPO]; K = [p for p in L if p[1] < hc - .004 and p[0] > xc]; K.append((xc, hc))        # cuerpo hasta el pliegue
    s = [0]
    for p, q in zip(K, K[1:]): s.append(s[-1] + math.dist(p, q))
    base = [(interp(list(zip(s, [p[0] for p in K])), s[-1] * k / 10), interp(list(zip(s, [p[1] for p in K])), s[-1] * k / 10)) for k in range(10)]
    n = 2.0 + .35 * max(0, min(1, (d - 7.9) / .7)); g = []
    a0 = -math.acos(max(-1, min(1, max(xc, .001) / a)) ** (n / 2)); 
    for k in range(NG):
        w = a0 + (math.pi / 2 - a0) * k / (NG - 1); c, q = math.cos(w), math.sin(w); x = a * abs(c) ** (2 / n)
        g.append((x, hm + (T - hm) * q ** (2 / n) if q >= 0 else hm - (hm - hc) * (abs(q) / max(1e-6, abs(math.sin(a0)))) ** (2 / n) if a0 < 0 else hc))
    g[0] = (xc, hc); g[-1] = (0, T); P = base + g; k = .5 * max(0, min(1, (d - 8.05) / .3))
    for _ in range(3): P = [P[i] if i < 7 or i > 12 else tuple(P[i][q] * (1 - k) + (P[i - 1][q] + P[i + 1][q]) * k / 2 for q in (0, 1)) for i in range(len(P))]        # el pliegue con el lomo va suavizado
    return P
def alto_g(d):
    """Contorno de la gondola (x >= 0) del pliegue al techo, sin el cuerpo."""
    xc, hc, a, hm, T = [curva([(g[0], g[i]) for g in GONDOLA], d) for i in range(1, 6)]; n = 2.0 + .35 * max(0, min(1, (d - 7.9) / .7)); a0 = -math.acos(max(-1, min(1, xc / a)) ** (n / 2)); o = []
    for k in range(NG):
        w = a0 + (math.pi / 2 - a0) * k / (NG - 1); c, q = math.cos(w), math.sin(w); o.append((a * abs(c) ** (2 / n), hm + (T - hm) * q ** (2 / n) if q >= 0 else hm - (hm - hc) * (abs(q) / max(1e-6, abs(math.sin(a0)))) ** (2 / n)))
    o[0] = (xc, hc); o[-1] = (0, T); return o
def zona_alta_g(t, c):
    n = sg.cross(sg.sub(t[1], t[0]), sg.sub(t[2], t[0])); n = sg.norm(n) if sg.dot(n, n) > 1e-14 else (0, 0, 1); n = n if sg.dot(n, sg.sub(med(t), c)) >= 0 else sg.mul(n, -1)
    return "labio_b" if n[2] < -.5 else "capo" + zona_alta(n)[3:]
HUECO = (5.52, 8.00)                          # tramo abierto de los costados bajos: ahi se recoge el tren principal, sin puertas
CANOA = [(5.52, -.170), (5.62, -.164), (5.90, -.134), (6.24, -.088), (6.62, -.066), (6.95, -.050), (7.30, -.066), (7.61, -.090), (7.90, -.066), (8.0, -.045)]
def bajo(d):
    """Mitad inferior de la seccion, de la arista al eje de la panza (9 puntos)."""
    W, C, B = curva(ANCHO, d), curva(ARISTA, d), curva(PANZA, d); k = max(0, min(1, (d - 8.6) / 1.5))        # hacia la helice se hace redonda
    return [(W * (b * (1 - k) + math.sqrt(max(0, 1 - min(1, t) ** 2.0)) * k if j < 7 else W * b * (1 - .55 * k)) if j < 7 else W * b * (1 - .45 * k), C + (B - C) * t) for j, (t, b) in enumerate(BAJO)]
LABIO_F = [(5.52, .392), (6.48, .384), (6.75, .370), (7.09, .333), (7.36, .302), (7.46, .330), (7.52, .440), (7.63, .478), (7.74, .443), (7.84, .330), (7.90, .230), (8.0, .222)]       # borde de fuera del hueco, visto desde abajo
LABIO_D = [(5.52, .287), (5.9, .285), (6.15, .300), (6.48, .310), (6.75, .280), (7.16, .230), (7.40, .182), (7.46, .125), (7.55, .112), (7.66, .175), (7.80, .140), (7.90, .218), (8.0, .216)]       # borde de dentro: la rueda recorta la panza
def abierto(d):
    """La misma mitad inferior en el hueco del tren: techo claro junto al costado, hueco oscuro y borde de la canoa. Los tres ultimos puntos son la panza."""
    W, C, B = curva(ANCHO, d), curva(ARISTA, d), curva(PANZA, d); e = curva(CANOA, d); xo, xi = interp(LABIO_F, d), interp(LABIO_D, d); N = bajo(d); tq = min(.07, .4 * xi); q = max(-.3, min(1, (xi - .2) / .06))
    fo = lambda x: interp(sorted((a, b) for a, b in N), x); e = max(e, fo(xi) + .002) if xi > .2 else fo(xi) + .012              # la canoa no baja de la piel de la panza
    return [(W, C), (xo, C - .035), (xo - .02, C + .07), (tq, C + .07), (tq, e - .02 * q), (xi - .02, e - .015 * q), (xi, e), (min(N[6][0], xi - .02), min(N[6][1], e - .008)), (min(N[7][0], xi * .55), min(N[7][1], e - .012)), N[8]]
def media(P, d, f=None): return [(x, d if f is None else f(x, h), h) for x, h in P]
def zona_alta(n): return "fus_s" if n[2] > .80 else "fus_i" if n[0] > 0 else "fus_d"
def estaciones():
    L = [0, .02, .05, .09, .13, .17, .21, .26, .32, .38, .45, .53, .61, .70, .79, .88, .98, 1.08, 1.18, 1.30, 1.43, 1.57, 1.72, 1.87, 2.02, 2.18, 2.34, 2.50, 2.66, 2.82, 3.0, 3.2, 3.5, 3.9, 4.2, 4.36, 4.48, 4.6, 4.72, 4.86, 5.1, 5.3, 5.52, 5.8, 6.1, 6.35, 6.5, 6.6, 6.7, 6.8, 7.0, 7.25, 7.45, 7.6599, 7.76, 7.9, 8.0499, 8.13]
    return L, [8.05, 8.13, 8.22, 8.31, 8.40, 8.48, 8.55, 8.68, 8.8, 8.95, 9.1, 9.25, 9.4, 9.45, 9.52, 9.6, 9.7, 9.8, 9.9, 10.0, 10.08, 10.15, 10.2, 10.25]
def fuselaje(S):
    A, B = estaciones(); DUROS.clear(); DUROS.update(clave((sx * curva(ANCHO, d), d, curva(ARISTA, d))) for d in set(A + B + [5.62, 5.75, 5.9, 7.16, 7.36, 7.46, 7.52, 7.58, 7.6, 7.66, 7.74, 7.75, 7.80, 7.86, 7.90, 8.0]) if d < 9.95 for sx in (1, -1))
    for L in (A, B):                          # mitad de arriba
        for a, b in zip(L, L[1:]):
            P, R = media(alto(a, L is A), a), media(alto(b, L is A), b); c = (0, b + .15, .03) if a < .1 else (0, (a + b) / 2, curva(ARISTA, (a + b) / 2) + .1)
            for sx in (1, -1):
                for k in range(len(P) - 1):
                    q = [(sx * p[0], p[1], p[2]) for p in (P[k], P[k + 1], R[k + 1], R[k])]; ci = c if k < 9 or L is A else (0, c[1], (P[-1][2] + P[9][2]) / 2)
                    for t in ([q[0], q[1], q[2]], [q[0], q[2], q[3]]):
                        n = sg.cross(sg.sub(t[1], t[0]), sg.sub(t[2], t[0])); g = sg.dot(n, n); n = sg.norm(n) if g > 1e-14 else (0, 0, 1); n = n if sg.dot(n, sg.sub(med(t), ci)) >= 0 else sg.mul(n, -1)
                        if g > 1e-14: cara(S, t, "gris", ci, ("capo" + zona_alta(n)[3:]) if L is B and k >= 9 else zona_alta(n))
    ds = sorted(set(A[:-2] + [5.52, 7.6, 7.75, 7.9, 8.0] + B)); ds = [d for d in ds if d <= 5.52 or d >= 8.0]; hu = [5.52, 5.62, 5.75, 5.9, 6.1, 6.35, 6.5, 6.6, 6.7, 6.8, 7.0, 7.16, 7.36, 7.46, 7.52, 7.58, 7.66, 7.74, 7.80, 7.86, 7.90, 8.0]
    pop = lambda d: (lambda x, h: d - .19 * max(0, min(1, (h + .03) / .21)) if d == 8.0 else d)        # el borde de popa del hueco va en diagonal
    def tira(P, R, c, kinds, nom):
        for sx in (1, -1):
            for k in range(len(P) - 1):
                q = [(sx * p[0], p[1], p[2]) for p in (P[k], P[k + 1], R[k + 1], R[k])]; ki = kinds(k); cc = c if ki != "hueco" else None
                for t in ([q[0], q[1], q[2]], [q[0], q[2], q[3]]):
                    if cc: cara(S, t, ki, cc, nom + ("_i" if sx > 0 else "_d"))
                    else:                     # dentro del hueco se ve la cara de dentro: mira al centro del hueco
                        m = med(t); o = (sx * .33, m[1], .06); cara(S, t, "hueco", tuple(2 * u - v for u, v in zip(m, o)), None); S.faces and S.faces[-1].__setitem__("liso", True)
    for a, b in zip(ds, ds[1:]):
        if a == 5.52 and b == 8.0: continue
        P, R = media(bajo(a), a, pop(a) if a == 8.0 else None), media(bajo(b), b); tira(P, R, (0, b + .15, -.02) if a < .1 else (0, (a + b) / 2, curva(ARISTA, (a + b) / 2) + .05), lambda k: "gris", "baj")
    for a, b in zip(hu, hu[1:]): tira(media(abierto(a), a), media(abierto(b), b, pop(b) if b == 8.0 else None), (0, (a + b) / 2, .3), lambda k: "hueco" if k in (1, 2, 3, 4, 5) else "gris", "baj")
    for d, lado in ((5.52, -1), (8.0, 1)):    # paredes de proa y popa del hueco
        f = pop(d) if d == 8.0 else None; N, O = media([p for p in bajo(d)] + [bajo(d)[-1]], d, f), media(abierto(d), d, f)
        for sx in (1, -1):
            for k in range(len(N) - 1):
                q = [(sx * p[0], p[1], p[2]) for p in (N[k], N[k + 1], O[k + 1], O[k])]
                for t in ([q[0], q[1], q[2]], [q[0], q[2], q[3]]): cara(S, t, "hueco", (0, d + lado, 0)); S.faces[-1]["liso"] = True
    P = media(alto(0) + bajo(0)[1:], 0)
    for sx in (1, -1):
        for a, b in zip(P, P[1:]): cara(S, [(0, 0, 0), (sx * a[0], 0, a[2]), (sx * b[0], 0, b[2])], "gris", (0, 1, 0), None); S.faces[-1]["kind"] == "gris" and S.faces[-1].update(liso=True) if S.faces and S.faces[-1]["chart"] is None else None
    # gondola de la toma: pieza cerrada que nace separada del lomo, con el labio redondeado, el conducto y el tabique
    def anillo(d):
        P = [(p[0], p[1]) for p in alto_g(d)]; b = [(P[0][0] * k, P[0][1]) for k in (.66, .33)]
        return [(x, d, h) for x, h in P] + [(-x, d, h) for x, h in P[::-1][1:]] + [(-x, d, h) for x, h in b] + [(0, d, P[0][1])] + [(x, d, h) for x, h in b[::-1]]
    R = [anillo(d) for d in (7.70, 7.715, 7.73, 7.745, 7.76, 7.78, 7.80, 7.84, 7.90, 7.97, 8.05)]; R.append([(p[0] * .985, 8.12, .885 + (p[2] - .885) * .985) for p in R[-1]]); n = len(R[0]); cx = (0, 7.69, .885)
    for A_, B_ in zip(R, R[1:]):
        for k in range(n):
            j = (k + 1) % n
            for t in ([A_[k], A_[j], B_[j]], [A_[k], B_[j], B_[k]]): m = med(t); cara(S, t, "gris", (0, m[1] + (.1 if m[1] < 7.77 else 0), .885), zona_alta_g(t, (0, m[1], .885)))
    def boca(p, k, d):                        # contorno interior: medio punto arriba y casi plano abajo
        a = math.atan2((p[2] - cx[2]) / .10, p[0] / .16); c, q = math.cos(a), math.sin(a); x = .142 * abs(c) ** .85 * (1 if c >= 0 else -1); h = .885 + (.107 * abs(q) ** .92 if q >= 0 else -.078 * abs(q) ** .55); return (x * k, d, .885 + (h - .885) * k)
    I = [[boca(p, k, d) for p in R[0]] for k, d in ((1.09, 7.688), (1.0, 7.692), (.97, 7.74), (.90, 7.95))]
    for A_, B_, k_ in ((R[0], I[0], "gris"), (I[0], I[1], "gris"), (I[1], I[2], "negro"), (I[2], I[3], "negro")):
        for k in range(n):
            j = (k + 1) % n
            for t in ([A_[k], A_[j], B_[j]], [A_[k], B_[j], B_[k]]):
                m = med(t); cara(S, t, k_, (m[0], m[1] + 1, m[2]) if k_ == "gris" else (2 * m[0], m[1], 2 * m[2] - .885), "labio" if k_ == "gris" else None); S.faces[-1].update(liso=k_ == "negro")
    cara(S, I[3], "negro", (0, 9, .885)); S.faces[-1]["liso"] = True
    for sx in (1, -1): cara(S, [(sx * .010, 7.695, .808), (sx * .010, 7.695, .992), (sx * .010, 7.85, .98), (sx * .010, 7.85, .812)], "goma", (0, 7.75, .89), None); S.faces[-1]["liso"] = True
    cara(S, [(-.010, 7.694, .808), (.010, 7.694, .808), (.010, 7.694, .992), (-.010, 7.694, .992)], "claro", (0, 7.8, .89), None); S.faces[-1]["liso"] = True

# ----------------------------------------------------------------------------- ala
SUP = [(0, 0), (.008, .024), (.03, .052), (.07, .080), (.15, .114), (.25, .135), (.35, .142), (.48, .135), (.62, .110), (.75, .077), (.88, .038), (1, .003)]
INF = [(0, 0), (.008, -.012), (.03, -.018), (.08, -.021), (.20, -.021), (.38, -.018), (.60, -.010), (.80, -.004), (1, -.001)]
RAIZ = [(0, 0), (.03, -.034), (.08, -.031), (.17, -.031), (.28, -.015), (.39, .004), (.47, .017), (.56, .033), (.67, .043), (.82, .059), (1, .045)]        # linea de union con el costado, medida en la foto
def ala_d(x): return 4.840 + .0409 * (x - .56), 6.505 - .0588 * (x - .56)
def ala_h(x): f = FLEX * (x / 10.06) ** 2; return curva([(.3, .258), (2.5, .243), (5, .236), (7, .229), (9, .212), (10.1, .203)], x) + f, curva([(.3, .150), (3, .160), (6, .172), (10.1, .185)], x) + f
def ala_p(x, f, lado, k=1.0):
    a, b = ala_d(x); ha, hb = ala_h(x); t = interp(SUP if lado > 0 else INF, f); r = max(0, min(1, (1.25 - x) / .70)) ** 1.6 * interp(RAIZ, f) if lado > 0 else 0
    return (x, a + (b - a) * f, ha + (hb - ha) * f + t * (b - a) * k + r)
def ala(S, sx):
    X = [.44, .56, .70, .85, 1.05, 1.25, 1.7, 2.5, 3.6, 4.8, 6.0, 7.2, 8.2, 9.0, 9.6, 9.9, 10.0, 10.045, 10.075]; K = [1] * 15 + [.98, .90, .70, .34]; n = "_i" if sx > 0 else "_d"; BS = {}
    for lado, pf, nom in ((1, SUP, "alas"), (-1, INF, "alab")):
        G = [[(sx * p[0], p[1], p[2]) for p in (ala_p(x, f, lado, k) for f, _ in pf)] for x, k in zip(X, K)]
        for q, r in ((15, .0), (16, .012), (17, .035), (18, .075)):        # la punta se redondea tambien en planta
            G[q] = [(p[0], p[1] + r * (1 - 2 * f), p[2]) for p, (f, _) in zip(G[q], pf)]
        BS[lado] = [g[-1] for g in G]
        for A, B in zip(G, G[1:]):
            for k in range(len(A) - 1):
                c = med([A[k], B[k + 1]]); c = (c[0], c[1], c[2] - lado)
                for t in ([A[k], A[k + 1], B[k + 1]], [A[k], B[k + 1], B[k]]): cara(S, t, "gris", c, nom + n)
        P = G[-1]; m = (sx * 10.08, P[len(P) // 2][1], ala_h(10.075)[0] - .012); [cara(S, [a, b, m], "gris", (0, 5.6, .5), "punta" + n) for a, b in zip(P, P[1:])]
    for l0, l1 in zip(BS[1], BS[1][1:]):
        i = BS[1].index(l0); a, b = BS[-1][i], BS[-1][i + 1]; cara(S, [l0, l1, b, a], "gris", (l0[0], l0[1] - 1, l0[2]), None); S.faces and S.faces[-1].update(liso=True)
    b = ala_d(6.06)[1]; h = ala_h(6.06)[1]; tubo(S, (sx * 6.06, b - .06, h + .012), (sx * 6.06, b + .055, h + .008), .012, "gris", 6, .008, "perno" + n)
    # aletas de punta (de canto en la foto de costado) con sus descargadores de estatica
    hp = ala_h(10.0)[0] - .203; g = 2 * FLEX / 10.06; al = lambda d, h, e: (sx * (10.068 + e - (h - .2) * g + .035 * abs(h - .2)), d, h + hp)
    for nm, L in (("sup", [(5.53, .262), (5.80, .573), (6.248, .553), (6.055, .186)]), ("inf", [(5.478, .200), (5.746, -.172), (6.20, -.197), (6.055, .186)])):
        for e, f in ((.016, 1), (-.016, -1)):
            I = [L[0], L[1], L[2], L[3]]; mz = lambda a, b, t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
            A, B, C, D = L; F = [[mz(A, D, .0), mz(A, D, .18), mz(A, D, .7), D], [mz(B, C, .0), mz(B, C, .18), mz(B, C, .7), C]]; E = [0, e, e, 0]
            for k in range(3): cara(S, [al(*F[0][k], E[k]), al(*F[0][k + 1], E[k + 1]), al(*F[1][k + 1], E[k + 1]), al(*F[1][k], E[k])], "gris", al(5.9, .2, -f), "winglet_" + nm + n + ("e" if f * 1 > 0 else "d"))
        if nm == "sup": [cara(S, [al(5.50, .235, 0), al(5.62, .27, e), al(6.055, .200, 0), al(6.055, .172, 0), al(5.60, .19, e)], "gris", al(5.9, .2, -f), "ray" + n + ("e" if f > 0 else "d")) for e, f in ((.024, 1), (-.024, -1))]
        A, B, C, D = L; cara(S, [al(*B, 0), al(B[0] + .08, B[1], .016), al(C[0] - .13, (B[1] + C[1]) / 2, .016), al(*C, 0), al(C[0] - .13, (B[1] + C[1]) / 2, -.016), al(B[0] + .08, B[1], -.016)], "gris", al(5.9, .2, 0))
        h0 = .512 if nm == "sup" else -.140; tubo(S, al(6.02, h0, 0), al(6.17, h0 - .003, 0), .010, "gris", 6, .016, "desc" + n, False); tubo(S, al(6.17, h0 - .003, 0), al(6.37, h0 - .010, 0), .016, "gris", 6, .002, "desc" + n, False)
    # bulto de la luz de navegacion en la punta
    c = (sx * 10.066, 5.66, ala_h(10.06)[0] + .045); R = [[(c[0] + sx * .034 * r * math.cos(w), c[1] + dd, c[2] + .036 * r * math.sin(w)) for w in (2 * math.pi * k / 10 for k in range(10))] for dd, r in ((-.125, .05), (-.09, .6), (-.03, 1), (.05, .9), (.12, .45), (.16, .05))]; loft(S, R, "gris", "luz" + n)
    # carenados: dos bajo el ala (mandos de los alerones) y dos encima (flaps)
    for x, L in ((8.6, [(5.59, .215), (5.62, .110), (5.72, .052), (5.86, .023), (6.00, .023), (6.08, .205)]), (6.8, [(5.67, .215), (5.71, .113), (5.79, .059), (5.91, .041), (6.09, .046), (6.15, .200)])):
        dz = FLEX * (x / 10.06) ** 2; P = [(d, h + dz) for d, h in L]; c = (sx * x, sum(p[0] for p in P) / 6, sum(p[1] for p in P) / 6); nm = "pod%d" % x + n
        for s in (1, -1): cara(S, [(sx * x + s * .036, d, h) for d, h in P], "gris", c, nm + ("a" if s > 0 else "b"))
        for (d0, h0), (d1, h1) in zip(P, P[1:] + P[:1]): cara(S, [(sx * x - .036, d0, h0), (sx * x + .036, d0, h0), (sx * x + .036, d1, h1), (sx * x - .036, d1, h1)], "gris", c, nm + "c")
    for x, d0, d1 in ((1.533, 5.72, 6.36), (4.40, 5.68, 6.30)):
        a, b = ala_d(x); R = []
        for k, (t, al_, an) in enumerate(((0, 0, .02), (.10, .022, .040), (.30, .042, .048), (.60, .050, .048), (.88, .046, .044), (1, .012, .030))):
            d = d0 + (d1 - d0) * t; h = ala_p(x, (d - a) / (b - a), 1)[2]; R.append([(sx * x + an * u, d, h - .01 + (al_ + .01) * v) for u, v in ((-1, 0), (-.85, .7), (-.4, 1), (.4, 1), (.85, .7), (1, 0))])
        loft(S, R, "gris", "flap%d" % x + n, (False, True))
    # carenado bajo la raiz (de frente baja hasta h 0,08 y llega a x 0,82)
    R = []
    for d, r in ((4.98, .02), (5.06, .5), (5.2, .82), (5.45, 1), (5.8, 1), (6.05, .8), (6.22, .45), (6.32, .02)):
        a, b = ala_d(.7); h = ala_p(.7, max(0, min(1, (d - a) / (b - a))), -1)[2] + .012; R.append([(sx * (.50 + .36 * r * u), d, h - .10 * r * v) for u, v in ((0, 0), (0, 1), (.55, 1), (.82, .75), (.95, .4), (1, 0))])
    loft(S, R, "gris", "raiz" + n)

# ----------------------------------------------------------------------------- cola
def deriva_l(x): return (x, 8.176 + .2444 * (x - .469), .441 + .7068 * (x - .469)), (x, 9.466 - .0086 * (x - .55), .561 + .689 * (x - .55))
SIM = [(0, 0), (.01, .20), (.04, .42), (.10, .70), (.20, .93), (.32, 1), (.48, .92), (.65, .68), (.80, .41), (.92, .17), (1, 0)]
NV = sg.norm((-.5736, 0, .8192))              # normal de la cara de arriba (y de dentro) de la deriva izquierda
def cola(S, sx):
    X = [.30, .56, 1.0, 1.6, 2.2, 2.8, 3.124]; n = "_i" if sx > 0 else "_d"; G = {}
    for lado, nom in ((1, "vsup"), (-1, "vinf")):
        F = []
        for x in X:
            a, b = deriva_l(x); c = b[1] - a[1]; F.append([(sx * (a[0] + NV[0] * lado * g), a[1] + c * f, a[2] + (b[2] - a[2]) * f + NV[2] * lado * g) for f, g in ((f, t * .044 * c) for f, t in SIM)])
        G[lado] = F
        for A, B in zip(F, F[1:]):
            for k in range(len(A) - 1): m = med([A[k], B[k + 1]]); c = (m[0] - sx * NV[0] * lado, m[1], m[2] - NV[2] * lado); [cara(S, t, "gris", c, nom + n) for t in ([A[k], A[k + 1], B[k + 1]], [A[k], B[k + 1], B[k]])]
    u, v = G[1][-1], G[-1][-1]; [cara(S, [u[k], u[k + 1], v[k + 1], v[k]], "gris", (0, 9, 0), "vpunta" + n) for k in range(len(u) - 1)]
    for x, d0, d1 in ((2.125, 8.845, 9.395), (.880, 8.765, 9.325)):        # mandos del timon, en la cara de abajo
        a, b = deriva_l(x); R = []; e = (NV[2], 0, -NV[0])
        for t, g1 in ((0, .064), (.03, .086), (.10, .104), (.32, .120), (.60, .131), (.80, .135), (.94, .135), (1, .128)):         # g1: lo que sobresale desde el plano medio
            d = d0 + (d1 - d0) * t; f = (d - a[1]) / (b[1] - a[1]); h = a[2] + (b[2] - a[2]) * min(1, f); g = max(0, interp(SIM, min(1, f)) * .044 * (b[1] - a[1]) - .012); q = .034 * (.45 if t == 0 else .80 if t < .05 else .95 if t < .2 else 1)
            R.append([(sx * (x - NV[0] * u + e[0] * v * q), d, h - NV[2] * u + e[2] * v * q) for v, u in ((-1, g), (-1, g + (g1 - g) * .72), (-.6, g1), (.6, g1), (1, g + (g1 - g) * .72), (1, g))])
        loft(S, R, "gris", "mando%d" % (x * 10) + n, (True, True))
    R = [[(sx * x, d, h) for x, h in ((.38, h0), (.465, h0), (.497, h0 + .012), (.512, h0 + .045), (.512, max(h0 + .05, .425)), (.38, .455))] for d, h0 in ((8.76, .400), (8.80, .380), (8.88, .354), (8.98, .333), (9.10, .328), (9.237, .332), (9.29, .352), (9.312, .385), (9.33, .44))]       # carena que cierra la raiz por debajo
    loft(S, R, "gris", "repisa" + n, (False, True), "repisa" + n)
def aleta(S):
    H = [.12, -.07, -.40, -.75, -.985, -1.045]; le = [(.12, 8.10), (-.07, 8.21), (-1.0, 8.725), (-1.045, 8.79)]; te = [(.12, 9.43), (.0, 9.43), (-.94, 9.449), (-.985, 9.43), (-1.045, 9.30)]; F = {}
    for lado in (1, -1):
        F[lado] = []
        for h in H:
            a, b = interp(sorted((-p, q) for p, q in le), -h), interp(sorted((-p, q) for p, q in te), -h); c = b - a; e = .045 * (.35 if h < -1.04 else .8 if h < -.98 else 1); F[lado].append([(lado * t * e * c, a + c * f, h - (.075 * (f * -1 + .5) if h < -.98 else 0)) for f, t in SIM])
        for A, B in zip(F[lado], F[lado][1:]):
            for k in range(len(A) - 1): [cara(S, t, "gris", (0, 9, -.5), "aleta" + ("_i" if lado > 0 else "_d")) for t in ([A[k], A[k + 1], B[k + 1]], [A[k], B[k + 1], B[k]])]
        if lado > 0: continue                 # el mando del timon de abajo solo esta en el costado derecho
        R = [[(-(.022 + g * w), 8.80 + .54 * t, -.457 + .040 * t + .040 * r * q) for q, w in ((-1, 0), (-1, .7), (-.55, 1), (.55, 1), (1, .7), (1, 0))] for t, r, g in ((0, .5, .035), (.05, .85, .060), (.14, 1, .078), (.35, 1, .088), (.65, .95, .092), (.9, .8, .088), (1, .55, .070))]; loft(S, R, "gris", "mandoa_d", (True, True))
    A, B = F[1][-1], F[-1][-1]; [cara(S, [A[k], A[k + 1], B[k + 1], B[k]], "gris", (0, 9, 0), "aleta_b") for k in range(len(A) - 1)]
    loft(S, [disco((0, 9.045, h), 2, r, 8) for h, r in ((-1.02, .036), (-1.045, .035), (-1.066, .024), (-1.076, .008))], "negro", None, (False, True), "faro"); [f.update(liso=True) for f in S.faces[-24:] if f["kind"] == "negro"]

# ----------------------------------------------------------------------------- helice
def helice(S):
    P = [(x, 10.249, h) for x, h in alto(10.25) + bajo(10.25)[1:]]; P += [(-p[0], p[1], p[2]) for p in P[::-1][1:-1]]
    for a, b in zip(P, P[1:] + P[:1]): cara(S, [a, b, (0, 10.249, .61)], "negro", (0, 9, .61)); S.faces[-1]["liso"] = True
    c = .622; P = [(10.262, .306), (10.38, .280), (10.49, .253), (10.61, .222), (10.70, .197), (10.735, .183), (10.80, .125), (10.87, .058), (10.915, .008)]
    loft(S, [disco((0, d, c), 1, r, 24) for d, r in P], "metal", lados("cono")); cara(S, disco((0, 10.262, c), 1, .306, 24), "negro", (0, 11, c)); S.faces[-1]["liso"] = True
    loft(S, [disco((0, 10.235, .611), 1, (.30, .30), 24), disco((0, 10.268, c), 1, .295, 24)], "negro", None); [f.update(liso=True) for f in S.faces[-48:]]; pass
    for q in range(3):
        w = math.radians(90 + 120 * q); u, v = (math.cos(w), 0, math.sin(w)), (-math.sin(w), 0, math.cos(w))          # u: a lo largo de la pala; v: giro
        loft(S, [[tuple((0, 10.375, c)[i] + u[i] * r + v[i] * a * math.cos(t) + (0, 1, 0)[i] * b * math.sin(t) for i in range(3)) for t in (2 * math.pi * k / 10 for k in range(10))] for r, a, b in ((.245, .060, .060), (.292, .062, .062))], "negro", "ojal%d" % q, (False, True)); [f.update(liso=True) for f in S.faces if str(f["chart"]).startswith("ojal")]
        R = []
        for r, a, e, g in ((.24, .040, .040, 44), (.34, .052, .036, 40), (.45, .085, .026, 35), (.60, .112, .020, 30), (.78, .120, .016, 25), (.98, .112, .013, 21), (1.18, .096, .010, 18), (1.32, .076, .008, 16), (1.39, .048, .006, 15), (1.42, .014, .004, 15)):
            g = math.radians(g); e1 = [v[i] * math.cos(g) + (0, 1, 0)[i] * math.sin(g) for i in range(3)]; e2 = [-v[i] * math.sin(g) + (0, 1, 0)[i] * math.cos(g) for i in range(3)]
            R.append([tuple((0, 10.375, c)[i] + u[i] * r + e1[i] * a * p + e2[i] * e * z for i in range(3)) for p, z in ((-1, 0), (-.55, .8), (.25, 1), (1, 0), (.25, -.6), (-.55, -.6))])
        loft(S, R, "pala", lambda n, q=q: "pala%d" % q + ("a" if n[1] > 0 else "b"), (False, True), "pala%d" % q)

# ----------------------------------------------------------------------------- torreta, antenas y sonda
def torreta(S):
    d0, h0 = 1.112, -.488
    loft(S, [disco((0, d0, h), 2, r, 20) for h, r in ((-.30, .262), (-.375, .268), (-.405, .250))], "claro", "aro")
    R, n, F = .286, 22, .228                   # esfera cortada por delante: ahi va la ventana grande, un poco metida
    def an(y, g): return [(g * math.sin(w), d0 + y, h0 + g * math.cos(w) * (.90 if math.cos(w) < 0 else 1)) for w in (2 * math.pi * i / n for i in range(n))]
    P = [(R * math.cos(math.radians(a)), max(.004, R * math.sin(math.radians(a)))) for a in (0, 14, 30, 48, 66, 84, 102, 116, 128)] + [(-F, .172)]
    loft(S, [an(*q) for q in P], "torreta", lambda q: "ball_f" if q[1] < -.62 else lados("ball", .72)(q)); A, B, C = an(-F, .172), an(-F, .160), an(-F + .022, .154)
    for k in range(n): j = (k + 1) % n; cara(S, [A[k], A[j], B[j], B[k]], "torreta", (0, d0, h0), "ball_f"); m = med([B[k], C[j]]); cara(S, [B[k], B[j], C[j], C[k]], "torreta", (2 * m[0], m[1], 2 * m[2] - h0), None); S.faces[-1]["liso"] = True
    cara(S, C, "torreta", (0, d0, h0), "ventana")
def capsula(S):
    x = .283                                  # antena de enlace, colgada a la izquierda
    loft(S, [[(x + a * u, d, h) for u, d in ((-1, 2.80), (-.7, 2.74), (0, 2.715), (.7, 2.74), (1, 2.80), (.8, 2.90), (0, 2.945), (-.8, 2.90))] for h, a in ((-.12, .085), (-.24, .062), (-.36, .056), (-.50, .058))], "gris", lados("cuello"))
    G = []
    for h, k, dp in ((-.480, .35, 2.92), (-.497, .70, 3.02), (-.525, 1, 3.194), (-.70, 1, 3.194), (-.752, .97, 3.03), (-.790, .75, 2.92), (-.803, .35, 2.86)):
        c = 2.76; G.append([(x + .099 * k * math.sin(w), c - .118 * k * math.cos(w), h) for w in (math.radians(g) for g in (-105, -80, -50, -25, 0, 25, 50, 80, 105))] + [(x + .035 * k, dp, h + (.02 if h == -.70 else 0)), (x - .035 * k, dp, h + (.02 if h == -.70 else 0))])
    loft(S, G, "gris", lados("capsula"), (True, True), "capsula"); loft(S, [disco((.290, 2.807, h), 2, r, 6) for h, r in ((-.795, .012), (-.830, .010))], "claro", "remate", (False, True))
def satcom(S):
    loft(S, [[(a * u, 3.325 + b * v, h) for u, v in ((1, 0), (.75, .7), (0, 1), (-.75, .7), (-1, 0), (-.75, -.75), (0, -1), (.75, -.75))] for h, a, b in ((.62, .062, .095), (.665, .052, .080), (.715, .050, .080), (.75, .065, .105))], "gris", lados("cuello2"))
    R = []
    for d, r, z in ((3.088, .02, 0), (3.10, .25, 0), (3.13, .52, 0), (3.18, .78, 0), (3.24, .95, 0), (3.30, 1, 0), (3.36, .95, 0), (3.42, .78, 0), (3.47, .55, 0), (3.51, .30, 0), (3.549, .02, 0)): R.append(disco((0, d, .812), 1, (.117 * r, .073 * r), 16))
    loft(S, R, "gris", lados("bola")); loft(S, [disco((0, 3.30, h), 2, r, 8) for h, r in ((.875, .014), (.925, .014), (.935, .008))], "claro", "remate2", (False, True))
    loft(S, [disco((0, 3.115, h), 2, r, 10) for h, r in ((.64, .038), (.690, .038), (.698, .030))], "gris", "botecillo", (False, True))
def hoja(S, d0, d1, d2, d3, h0, h1, nom, e=.012, x=0.0):
    """Antena de hoja: base de d0 a d1 y punta de d2 a d3."""
    A, B = [[(x, a, h), (x + e * k, a + (b - a) * .35, h), (x + e * k * .7, a + (b - a) * .75, h), (x, b, h), (x - e * k * .7, a + (b - a) * .75, h), (x - e * k, a + (b - a) * .35, h)] for a, b, h, k in ((d0, d1, h0, 1), (d2, d3, h1, .7))]; loft(S, [A, B], "gris", lados(nom, .9), (False, True), nom)
def antenas(S):
    T = lambda d: curva(TECHO, d) if d < 7.6 else 1.22
    hoja(S, 3.795, 3.885, 3.815, 3.860, T(3.8) - .01, .765, "hoja1"); hoja(S, 5.20, 5.32, 5.255, 5.31, T(5.2) - .01, .745, "hoja2", .008); hoja(S, 2.47, 2.60, 2.50, 2.57, -.29, -.425, "hoja3"); hoja(S, 5.14, 5.27, 5.215, 5.30, -.23, -.292, "hoja4", .01); hoja(S, 1.50, 1.66, 1.56, 1.655, -.32, -.352, "hoja5", .010)
    for k, (x, d, r) in enumerate(((0, 4.35, .050), (.10, 4.74, .052), (-.10, 4.86, .052), (0, 5.42, .052), (0, 5.86, .055), (0, 6.51, .055), (0, 8.62, .060))):
        h = T(d) - (.012 if x else .002); loft(S, [disco((x, d, h + z), 2, q, 12) for z, q in ((-.01, r), (.010, r * .95), (.018, r * .6), (.020, .003))], "blanco", None); [f.update(liso=True) for f in S.faces[-12 * 6:] if f["kind"] == "blanco"]
    for x, d in ((.10, 4.92), (-.10, 4.70), (0, 6.98)): loft(S, [disco((x, d, T(d) - .012 + z), 2, q, 8) for z, q in ((-.01, .022), (.022, .020), (.026, .003))], "negro", None); [f.update(liso=True) for f in S.faces[-24 * 2:] if f["kind"] == "negro"]
    a, b = (-.052, .055, .100), (-.035, -.30, .098); tubo(S, (-.052, .085, .10), (-.050, .02, .104), .026, "gris", 8, .014, "sonda", False); tubo(S, (-.050, .02, .104), (-.030, -.42, .096), .014, "gris", 8, .010, "sonda", False); tubo(S, (-.030, -.42, .096), (-.020, -.61, .092), .008, "gris", 6, .004, "sonda", True)
    for d, u, v in ((-.33, (.020, 0, .055), None), (-.47, (-.035, 0, -.006), (.03, 0, .006))):       # veletas de la sonda
        p = (-.034 - .02 * (d + .33), d, .098); [cara(S, [p, (p[0], d + .055, p[2] + (.055 if v is None else 0)), (p[0] + .001, d + .015, p[2] + (.05 if v is None else 0)), (p[0] + .002, d - .03, p[2])], "gris", (p[0] + e, d, p[2]), "veleta") for e in (-1, 1)] if v is None else [cara(S, [p, (p[0] + s * .045, d + .03, p[2]), (p[0] + s * .045, d - .01, p[2]), (p[0], d - .03, p[2])], "gris", (p[0], d, p[2] + e), "veleta2") for s in (1, -1) for e in (-1, 1)]
    R = [[(.088 * r * math.sin(w), d, -.20 + .022 - (.062 * r * math.cos(w)) + .03 * (d - 6.4)) for w in (math.radians(g) for g in (-90, -60, -30, 0, 30, 60, 90))] for d, r in ((6.39, .05), (6.43, .5), (6.52, .85), (6.68, 1), (6.86, .92), (7.04, .66), (7.18, .32), (7.26, .04))]; loft(S, R, "pardo", "ovalo")
def tren(S):
    """Tren principal recogido: sin puertas, la pata y la rueda quedan a la vista en su hueco."""
    for sx in (1, -1):
        n0 = len(S.faces); tubo(S, (sx * .34, 5.60, -.02), (sx * .335, 6.4, .02), .050, "pata", 8, .045); tubo(S, (sx * .335, 6.4, .02), (sx * .30, 7.36, .02), .045, "pata", 8, .038); tubo(S, (sx * .37, 5.85, .06), (sx * .355, 6.55, .06), .022, "negro", 6)
        c = (sx * .30, 7.655, .045); ax = sg.norm((sx * .35, .10, -.93)); u = sg.norm(sg.cross(ax, (0, 1, 0))); v = sg.cross(ax, u)
        def an(r, z): return [tuple(c[i] + ax[i] * z + r * (math.cos(w) * u[i] + math.sin(w) * v[i]) for i in range(3)) for w in (2 * math.pi * k / 16 for k in range(16))]
        loft(S, [an(.12, -.075), an(.185, -.07), an(.21, -.03), an(.21, .03), an(.185, .07), an(.115, .075)], "goma", None); loft(S, [an(.115, .06), an(.05, .066), an(.005, .068)], "pata", None); tubo(S, (sx * .30, 7.36, .02), (sx * .30, 7.60, .0), .045, "pata", 8, .040)
        for f in S.faces[n0:]: f["liso"] = True

# Puntos de efectos de la plantilla, que quedaban 80 unidades por debajo del avion: estelas a las puntas de ala, disparos bajo las alas (en los puntos de
# anclaje) y fuego del motor a su capo. Si las animaciones del juego los mandan a otro sitio, esto no cambia nada
PUNTOS = {"fx_WingTrail_L": (10.05, 5.95, .65), "fx_WingTrail_R": (-10.05, 5.95, .65), "bone_MG_L": (2.10, 4.95, .13), "bone_MG_R": (-2.10, 4.95, .13), "fx_PROJECTILE_01": (-3.35, 5.10, .15), "fx_PROJECTILE_02": (3.35, 5.10, .15), "fx_PROJECTILE_03": (0, 6.0, -.30),
          "fx_EngineFire_L": (.25, 9.60, .85), "fx_EngineFire_R": (-.25, 9.60, .85), "Top_EngineFire_L": (.25, 8.80, 1.0), "Top_EngineFire_R": (-.25, 8.80, 1.0)}
def build():
    S = sg.Ship(); fuselaje(S); [ala(S, s) for s in (1, -1)]; [cola(S, s) for s in (1, -1)]; aleta(S); helice(S); torreta(S); capsula(S); satcom(S); antenas(S); tren(S)
    for f in S.faces: k = str(f["chart"]); f["esc"] = .50 if k[:3] in ("ala", "pod", "fla", "rai") else .62 if k[:4] in ("vsup", "wing", "mand", "desc", "rayo") or k[:3] in ("ray", "cue", "cap", "aro", "bol") and not k.startswith("capo") else 1.0
    for f in S.faces:                         # las piezas largas, tumbadas en el atlas
        k = str(f["chart"])
        if k in ("fus_s", "capo_s"): f["axes"] = ((0, 1, 0), (-1, 0, 0))
        elif k[:4] == "baj_": q = .62 if k == "baj_i" else -.62; f["axes"] = ((0, 1, 0), (math.sqrt(1 - q * q), 0, q))
    return S
def normales(verts, corte=.72):
    """Luz suave: cada vertice promedia las caras vecinas que forman poco angulo con la suya."""
    G = {}
    for v in verts: G.setdefault(tuple(round(c, 2) for c in v["pos"]), []).append(v)
    G = [q for k, g in G.items() for q in (([v for v in g if v["normal"][2] >= -.22], [v for v in g if v["normal"][2] < -.22]) if k in DUROS else (g,)) if q]
    for g in G:
        N = list({tuple(round(c, 4) for c in v["normal"]) for v in g})
        for v in g: n = v["normal"]; v["_n"] = sg.norm(tuple(map(sum, zip(*[m for m in N if sg.dot(m, n) > corte])))) if len(N) > 1 else n
    for v in verts: v["normal"] = v.pop("_n")

# ----------------------------------------------------------------------------- pintura
GRIS = (150, 158, 163); NEGRO = (30, 31, 34); ROJO, AMARILLO = (186, 44, 42), (232, 186, 44); JUNTA = (56, 62, 68, 125)
COLOURS = {"gris": GRIS, "claro": (170, 177, 180), "blanco": (214, 216, 212), "negro": (22, 23, 25), "hueco": (30, 31, 33), "metal": (158, 158, 156), "pala": (32, 33, 35), "torreta": (128, 131, 128), "luz": (120, 46, 40), "pardo": (62, 52, 46), "pata": (66, 60, 56), "goma": (28, 28, 29)}
PLAIN = set(COLOURS); GRIME = .3
# letras de trazo recto con las esquinas cortadas, como las del avion: caja de 1 x 1, eje del trazo
OCT = [(.26, 0), (.74, 0), (1, .2), (1, .8), (.74, 1), (.26, 1), (0, .8), (0, .2), (.26, 0), (.4, 0)]
TRAZOS = {"E": [[(1, 1), (0, 1), (0, 0), (1, 0)], [(0, .5), (.8, .5)]], "J": [[(1, 1), (1, .2), (.74, 0), (.26, 0), (0, .2), (0, .28)]], "R": [[(0, 0), (0, 1), (.76, 1), (1, .85), (1, .58), (.76, .44), (0, .44)], [(.56, .44), (1, 0)]],
          "C": [[(1, .76), (1, .8), (.74, 1), (.26, 1), (0, .8), (0, .2), (.26, 0), (.74, 0), (1, .2), (1, .24)]], "I": [[(.5, 0), (.5, 1)]], "T": [[(0, 1), (1, 1)], [(.5, 1), (.5, 0)]], "O": [OCT], "D": [[(0, .5), (0, 0), (.74, 0), (1, .2), (1, .8), (.74, 1), (0, 1), (0, .45)]],
          "L": [[(0, 1), (0, 0), (1, 0)]], "A": [[(0, 0), (.42, 1), (.58, 1), (1, 0)], [(.2, .32), (.8, .32)]], "N": [[(0, 0), (0, 1), (1, 0), (1, 1)]], "0": [OCT], "1": [[(.5, 0), (.5, 1)]], "5": [[(1, 1), (.06, 1), (.06, .58), (.74, .58), (1, .42), (1, .2), (.74, 0), (.26, 0), (0, .2)]],
          "2": [[(0, .76), (0, .8), (.26, 1), (.74, 1), (1, .8), (1, .6), (.9, .5), (0, .2), (0, 0), (1, 0)]], "3": [[(0, .78), (.26, 1), (.74, 1), (1, .82), (1, .64), (.82, .52), (.42, .52)], [(.82, .52), (1, .38), (1, .18), (.74, 0), (.26, 0), (0, .2)]],
          "-": [[(0, .46), (1, .46)]], ".": [[(.5, 0), (.5, .03)]], " ": []}
ANCHOS = {"I": 0, "1": 0, "-": .14, ".": 0, " ": .66}
class Capa:
    """Dibujo plano en metros (a hacia la derecha, b hacia abajo si inv es falso) que luego se proyecta sobre la piel."""
    E, R = 600, 2
    def __init__(self, a0, a1, b0, b1): self.o = (a0, b0); self.im = Image.new("RGBA", (int((a1 - a0) * self.E), int((b1 - b0) * self.E)), (0, 0, 0, 0)); self.d = ImageDraw.Draw(self.im); self.np = None
    def q(self, p): return ((p[0] - self.o[0]) * self.E, (p[1] - self.o[1]) * self.E)
    def linea(self, P, ancho=.011, col=JUNTA, cerrada=False): P = [self.q(p) for p in (list(P) + [P[0]] if cerrada else P)]; self.d.line(P, fill=col, width=max(1, round(ancho * self.E)), joint="curve")
    def poli(self, P, col): self.d.polygon([self.q(p) for p in P], fill=tuple(col) if len(col) == 4 else tuple(col) + (255,))
    def disco(self, c, r, col, rb=None): self.poli([(c[0] + r * math.cos(w), c[1] + (rb or r) * math.sin(w)) for w in (2 * math.pi * k / 48 for k in range(48))], col)
    def remaches(self, P, paso=.10, r=.0075, col=(60, 66, 72, 125)):
        s = 0
        for a, b in zip(P, P[1:]):
            L = math.dist(a, b); t = -s % paso
            while t < L: self.disco((a[0] + (b[0] - a[0]) * t / L, a[1] + (b[1] - a[1]) * t / L), r, col); t += paso
            s += L
    def difusa(self, P, col, radio):
        from PIL import ImageFilter
        m = Image.new("L", self.im.size, 0); ImageDraw.Draw(m).polygon([self.q(p) for p in P], fill=col[3]); m = m.filter(ImageFilter.GaussianBlur(radio * self.E)); c = Image.new("RGBA", self.im.size, tuple(col[:3]) + (255,)); c.putalpha(m); self.im.alpha_composite(c); self.d = ImageDraw.Draw(self.im)
    def escarapela(self, c, r): self.disco(c, r, ROJO); self.disco(c, r * .69, AMARILLO); self.disco(c, r * .34, ROJO)
    def texto(self, t, org, u, v, alto, largo, trazo, col=NEGRO, w=.80, hueco=.22):
        """org: pie izquierdo; u: sentido de lectura y v: hacia arriba (vectores unitarios); largo: longitud total medida."""
        t = t.replace("É", "e"); L = 0; X = []
        for c in t: k = ANCHOS.get(c.upper(), w); X.append((L, k)); L += k * alto + (trazo + hueco * alto if c != " " else 0)
        L -= hueco * alto; f = largo / L; g = trazo
        for c, (x, k) in zip(t, X):
            P = lambda a, b: (org[0] + u[0] * (x * f + g / 2 + a * k * alto * f) + v[0] * (g / 2 + b * (alto - g)), org[1] + u[1] * (x * f + g / 2 + a * k * alto * f) + v[1] * (g / 2 + b * (alto - g)))
            for T in TRAZOS[c.upper()]:
                L = [P(*q) for q in T]
                for i, j in ((0, 1), (-1, -2)): m = math.dist(L[i], L[j]) or 1; L[i] = tuple(p + (p - o) / m * g / 2 for p, o in zip(L[i], L[j]))        # remate cuadrado
                self.linea(L, g, tuple(col) + (255,))
            if c == "e": self.linea([P(.42, 1.22), P(.66, 1.42)], g * .9, tuple(col) + (255,))
    def lista(self):
        import numpy as np
        a = np.asarray(self.im).astype(np.float32) / 255; a[..., :3] *= a[..., 3:]; h, w = (a.shape[0] // 2) * 2, (a.shape[1] // 2) * 2; self.np = a[:h, :w].reshape(h // 2, 2, w // 2, 2, 4).mean((1, 3)); return self
    def muestra(self, a, b):
        import numpy as np
        e = self.E / 2; x, y = (a - self.o[0]) * e - .5, (b - self.o[1]) * e - .5; H, W = self.np.shape[:2]; x0, y0 = np.floor(x).astype(int), np.floor(y).astype(int); fx, fy = (x - x0)[..., None], (y - y0)[..., None]; o = 0
        for i, j, f in ((0, 0, (1 - fx) * (1 - fy)), (1, 0, fx * (1 - fy)), (0, 1, (1 - fx) * fy), (1, 1, fx * fy)): X, Y = x0 + i, y0 + j; ok = (X >= 0) & (X < W) & (Y >= 0) & (Y < H); o = o + f * np.where(ok[..., None], self.np[np.clip(Y, 0, H - 1), np.clip(X, 0, W - 1)], 0)
        return o
def span(x): return (abs(x) - .469) * 1.2246              # distancia a lo largo de la cola en V
def escudo(C, org, u, v, an, al):
    """Escudo del 233 Escuadron, solo a trazos negros: ave de perfil, horizonte con avion y cinco puntos."""
    P = lambda a, b: (org[0] + u[0] * a * an + v[0] * b * al, org[1] + u[1] * a * an + v[1] * b * al); K = tuple(NEGRO) + (255,)
    C.linea([P(*q) for q in ((0, 1), (1, 1), (1, .46), (.95, .28), (.84, .13), (.68, .03), (.5, 0), (.32, .03), (.16, .13), (.05, .28), (0, .46), (0, 1), (.2, 1))], .016, K)
    for L, w in (([(.17, .84), (.34, .88), (.56, .84)], .013), ([(.13, .74), (.32, .78), (.54, .76)], .015), ([(.17, .63), (.34, .70), (.52, .70)], .015), ([(.48, .82), (.56, .68), (.66, .84), (.80, .90), (.90, .84)], .015), ([(.52, .72), (.60, .66), (.70, .66)], .010), ([(.10, .46), (.90, .53)], .006), ([(.47, .53), (.53, .46)], .012)): C.linea([P(*q) for q in L], w, K)
    for q in ((.24, .37), (.52, .40), (.78, .43), (.46, .22), (.72, .27)): C.disco(P(*q), .012, NEGRO)
def capas():
    """Los dibujos planos: costados (d, h), planta y panza (x, d), cola en V por dentro y por fuera (d, distancia a lo largo), aleta y frente del morro."""
    C = {}; G = lambda T, k=1: T
    for sx in (1, -1):
        L = C["lado", sx] = Capa(-.2, 10.4, -.45, 1.35); u = (sx, 0)                    # se lee de proa a popa a la izquierda y al reves a la derecha
        J = [(3.05, .62), (3.05, .374), (2.89, .358), (2.74, .321), (2.59, .287), (2.45, .254), (2.29, .221), (2.14, .191), (1.98, .167), (1.83, .151), (1.67, .138), (1.52, .131), (1.36, .149), (1.21, .166), (1.06, .187), (.34, .185), (.12, .185)]; L.linea(J, .008); L.remaches([(d + (.018 if d == 3.05 else 0), h + .018) for d, h in J], .13)
        J = [(.03, -.070), (.34, -.066), (.84, -.048), (.97, -.078), (1.09, -.104), (1.24, -.128)]; L.linea(J, .007); L.remaches([(d, h - .016) for d, h in J], .13); L.linea([(1.24, -.128), (1.236, -.34)], .007)
        for P, k in ((((3.14, .334), (3.456, .334), (3.456, .137), (3.14, .137)), 1), (((5.987, .550), (6.272, .550), (6.268, .375), (5.990, .385)), 0), (((9.555, .478), (9.953, .494), (9.952, .341), (9.565, .298)), 0), (((2.36, -.135), (2.62, -.133), (2.62, -.245), (2.36, -.250)), 0), (((4.79, .055), (5.10, .068), (5.07, -.02), (4.80, -.03)), 0)): L.linea(P, .008, cerrada=True); L.remaches([(p[0] + (.02 if p[0] < sum(q[0] for q in P) / 4 else -.02), p[1] + (.02 if p[1] < sum(q[1] for q in P) / 4 else -.02)) for p in P] + [], .09 if k else .14, .006)
        L.poli(((3.27, .245), (3.33, .245), (3.33, .235), (3.27, .235)), (70, 74, 78, 160))
        for P in (((2.651, -.020), (2.795, .018), (2.787, -.050)), ((9.771, .396), (9.915, .433), (9.908, .368))): L.poli(P, NEGRO)
        L.linea([(9.43, .543), (10.24, .553)], .008); L.linea([(8.54, 1.12), (8.515, .895), (8.50, .62), (8.53, .38), (8.54, .18), (8.54, -.02)], .009); L.remaches([(8.515, 1.12), (8.49, .895), (8.475, .62), (8.505, .38), (8.515, .18)], .14)
        J = [(7.73, .700), (7.89, .622), (8.04, .573), (8.20, .562), (8.50, .575)]; L.linea(J, .008); L.remaches([(d, h - .016) for d, h in J], .12)
        L.escarapela((7.366, .417), .146); [L.disco(q, .021, (112, 104, 98)) for q in ((7.639, .423), (7.708, .462), (7.705, .387))]
        L.poli(((3.235, -.150), (3.365, -.150), (3.365, -.192), (3.235, -.192)), (226, 196, 40)); L.linea([(3.25, -.166), (3.35, -.166)], .006, (60, 56, 30, 200)); L.linea([(3.25, -.180), (3.33, -.180)], .006, (60, 56, 30, 200)); L.disco((3.365, -.218), .014, NEGRO); L.disco((3.23, -.222), .014, NEGRO)
        L.disco((8.13, .0), .045, (44, 24, 26)); L.disco((8.13, .0), .032, (84, 38, 40)); L.linea([(6.98, .02), (7.02, .02)], .02, (60, 60, 60, 200)); L.poli(((2.13, -.190), (2.20, -.188), (2.18, -.235), (2.14, -.235)), (48, 46, 46)) if sx > 0 else None
        if sx > 0: L.texto("EJÉRCITO DEL AIRE", (3.108, .456), (1, .026), (0, 1), .110, 1.850, .020, w=.76, hueco=.24); L.texto("233-01", (1.330, -.247), (1, .012), (.10, 1), .160, .690, .031, w=.577, hueco=.137)
        else: L.texto("EJÉRCITO DEL AIRE", (5.022, .509), (-1, -.021), (0, 1), .110, 1.905, .020, w=.76, hueco=.24); L.texto("233-01", (2.0, -.243), (-1, 0), (0, 1), .162, .710, .031, w=.577, hueco=.137)
        # cola en V, cara de fuera: matricula, serie, escudo y aspa
        V = C["fuera", sx] = Capa(7.9, 9.7, -.3, 3.4); W = C.get(("dentro", 1)) or Capa(7.9, 9.7, -.3, 3.4); C["dentro", sx] = W; bis = [(9.082, -.25), (9.098, span(.416)), (9.273, span(3.13))]; BR = lambda s: interp([(b, a) for a, b in bis], s)
        for c in (V, W):
            if c is V or sx > 0: c.linea(bis, .013, (24, 25, 27, 235)); [c.linea([(BR(span(x)), span(x)), (BR(span(x)) + .055, span(x)), (BR(span(x)) + .062, span(x) - .018)], .012, (24, 25, 27, 235)) for x in (3.06, 2.16, 1.50, 1.41)]
        a = 9.155 if sx < 0 else 8.627; V.texto("NR.05-01", (a, 1.748), (sx, 0), (0, 1), .113, .528, .0165, w=.56, hueco=.13); a = 8.997 if sx < 0 else 8.792; V.texto("10211", (a, 1.640), (sx, 0), (0, 1), .076, .205, .0115, w=.46, hueco=.185); a = 9.014 if sx < 0 else 8.732; escudo(V, (a + sx * .01, 1.140), (sx, 0), (0, 1), .262, .345)
        t = span(3.17); b = span(2.905); T = lambda s: 9.443 + .0 * s; V.poli([(BR(b), b), (T(b) + .03, b), (T(t) + .03, t), (BR(t), t)], (206, 190, 150)); t = span(3.13); V.linea([(BR(b) + .01, b + .02), (T(t) - .01, t - .01)], .044, tuple(NEGRO) + (255,)); V.linea([(T(b) - .01, b + .02), (BR(t) + .015, t - .01)], .044, tuple(NEGRO) + (255,)); V.linea([(BR(b), b), (BR(t), t)], .013, (24, 25, 27, 235))
        A = C["aleta", sx] = Capa(7.9, 9.7, -1.15, .2); A.linea([(9.090, .05), (9.097, .006), (9.225, -.905), (9.245, -.930), (9.42, -.935)], .012, (24, 25, 27, 230)); [A.poli(((d0 - .05, h - .014), (d0 + .02, h - .014), (d0 + .02, h + .014), (d0 - .05, h + .014)), (34, 32, 30)) for d0, h in ((9.13, -.045), (9.21, -.80))]
        if sx < 0: A.linea([(8.76, -.36), (9.08, -.36), (9.08, -.55), (8.76, -.55)], .007, cerrada=True); A.remaches([(8.78, -.375), (9.06, -.375), (9.06, -.535), (8.78, -.535), (8.78, -.375)], .08, .006)
        else: A.poli(((9.10, -.365), (9.19, -.365), (9.19, -.395), (9.10, -.395)), (34, 32, 30))
    P, B = C["planta"], C["panza"] = Capa(-10.2, 10.2, -.2, 10.4), Capa(-10.2, 10.2, -.2, 10.4)
    P.linea([(-.40, 3.05), (.40, 3.05)], .008); P.remaches([(-.4, 3.07), (.4, 3.07)], .13)
    P.linea([(-.34, 8.54), (.34, 8.54)], .009); P.remaches([(-.34, 8.515), (.34, 8.515)], .14)
    P.poli([(0, 7.845), (.082, 8.015), (-.082, 8.015)], NEGRO)
    P.difusa([(-.19, 9.55), (.19, 9.55), (.15, 9.9), (.12, 10.3), (-.12, 10.3), (-.15, 9.9)], (26, 24, 24, 235), .028); P.poli([(-.125, 9.40), (.125, 9.40), (.20, 9.465), (.215, 9.57), (.11, 9.615), (-.11, 9.615), (-.215, 9.57), (-.20, 9.465)], (178, 182, 184)); P.poli([(-.11, 9.415), (.11, 9.415), (.185, 9.472), (.198, 9.565), (.10, 9.603), (-.10, 9.603), (-.198, 9.565), (-.185, 9.472)], (12, 12, 13))
    for sx in (1, -1):
        for c in (P, B):
            bi = lambda x: ala_d(x)[0] + .805 * (ala_d(x)[1] - ala_d(x)[0]); X = [.62, 1.5, 2.83, 4.4, 6.10, 7.6, 9.05]; c.linea([(sx * x, bi(x)) for x in X], .012); c.remaches([(sx * x, bi(x) - .03) for x in X], .24, .012)
            for x in (2.83, 6.10, 9.05): c.linea([(sx * x, bi(x)), (sx * x, ala_d(x)[1] + .02)], .012, (40, 44, 48, 190))
            c.escarapela((sx * 6.56, ala_d(6.56)[0] + .38 * (ala_d(6.56)[1] - ala_d(6.56)[0])), .150); a = ala_d(1.6)[0]; c.poli([(sx * 1.545, a - .1), (sx * 1.665, a - .1), (sx * 1.665, a + (.115 if c is P else .115)), (sx * 1.545, a + (.115 if c is P else .115))], NEGRO)
        for x in (2.1, 3.35, 4.9): [B.disco((sx * (x + e), ala_d(x)[0] + f * 1.4), .014, (46, 46, 48, 210)) for e in (-.09, .09) for f in (.28, .62)]
    B.poli([(-.045, 2.50), (.10, 2.49), (.10, 2.75), (.115, 3.10), (.125, 3.45), (.10, 3.8), (.105, 4.5), (.09, 4.95), (0, 5.07), (-.09, 5.03), (-.09, 4.65), (-.11, 4.3), (-.10, 3.4), (-.10, 3.1), (-.05, 2.72)], (24, 24, 26))      # hueco del tren de morro, con la pata recogida
    B.linea([(0, 2.62), (.01, 3.5), (0, 4.55)], .075, (66, 60, 56, 255)); B.linea([(0, 2.95), (0, 3.4)], .10, (92, 84, 74, 255)); B.disco((0, 4.72), .085, (40, 40, 41), .20); B.disco((0, 4.72), .040, (92, 92, 90), .10)
    for q in ((0, 5.45), (0, 5.68), (.06, 6.02), (0, 6.28), (-.14, 8.23)): B.disco(q, .017, (40, 38, 38))
    F = C["frente"] = Capa(-.6, .6, -.45, 1.0); F.linea([(-.13, .185), (.13, .185)], .008); F.linea([(-.13, -.070), (.13, -.070)], .007); [F.disco((-.030, h), .036, (178, 184, 188), .027) or F.disco((-.030, h), .030, (18, 22, 30), .021) or F.disco((-.024, h - .003), .013, (58, 78, 104) if h > 0 else (60, 48, 50), .009) for h in (.040, -.040)]; F.poli([(-.075, .095), (-.030, .095), (-.030, .125), (-.055, .120)], (70, 72, 74))
    O = C["ventana"] = Capa(-.3, .3, -.80, -.15); c = (0, -.488 + .0); r_ = lambda k: [(c[0] + k * .160 * math.cos(w), c[1] + k * .152 * max(-.86, min(.86, math.sin(w)))) for w in (2 * math.pi * q / 48 for q in range(48))]
    O.poli([(-.2, -.7), (.2, -.7), (.2, -.28), (-.2, -.28)], (18, 27, 32)); [O.linea([(c[0] + .045 * math.cos(w), c[1] + .045 * math.sin(w)), (c[0] + .16 * math.cos(w), c[1] + .16 * math.sin(w))], .012, (10, 11, 12, 255)) for w in (.78, 2.36, 3.93, 5.5)]; O.poli([(-.10, -.41), (.02, -.40), (.05, -.43), (-.05, -.445)], (52, 82, 92)); O.poli([(.03, -.56), (.11, -.52), (.10, -.55), (.05, -.59)], (40, 60, 68)); O.disco(c, .046, (70, 72, 70)); O.disco(c, .030, (44, 46, 46))
    U = C["cejas"] = Capa(-.3, .3, -.80, -.15); U.disco((-.055, -.292), .034, (14, 15, 17)); U.disco((-.055, -.292), .020, (44, 50, 56)); U.disco((.055, -.300), .040, (16, 14, 22)); U.disco((.055, -.300), .030, (112, 74, 160)); U.disco((.055, -.290), .012, (176, 140, 206)); U.disco((.122, -.345), .012, (30, 30, 30))
    return {k: c.lista() if c.np is None else c for k, c in C.items()}
def extra(img, d, charts, density, to_px):
    """Cada punto de la textura se lleva a su sitio en el avion y recoge alli el color base, un moteado muy suave y lo que diga el dibujo plano que le toca."""
    import numpy as np
    K = 2; C = capas(); rng = np.random.default_rng(23); u = density * M
    ruido = [np.asarray(Image.fromarray(rng.random((n, n)).astype(np.float32)).resize((1024, 1024), Image.BICUBIC)) * 2 - 1 for n in (24, 90, 300)]
    for c in charts:
        if c.get("liso"): continue
        k = str(c["key"]); e = density * c["k"] * K; w, h = int(math.ceil(c["w"])) * K + 4, int(math.ceil(c["h"])) * K + 4; P = np.zeros((h, w, 3), np.float32); N = np.zeros((h, w, 3), np.float32); T = np.zeros((h, w, 3), np.float32); T[:] = COLOURS[c["faces"][0]["kind"]]; hay = np.zeros((h, w), bool); R, U = np.array(c["R"]), np.array(c["U"])
        for f in c["faces"]:
            X = np.array(f["pts"], float); q = np.stack([(X @ R - c["x0"]) * e + 2, (c["y1"] - X @ U) * e + 2], 1); x0, y0 = np.maximum(np.floor(q.min(0)).astype(int) - 1, 0); x1, y1 = np.ceil(q.max(0)).astype(int) + 2; x1, y1 = min(x1, w), min(y1, h)
            if x1 <= x0 or y1 <= y0: continue
            m = Image.new("L", (int(x1 - x0), int(y1 - y0)), 0); ImageDraw.Draw(m).polygon([(a - x0, b - y0) for a, b in q], fill=255, outline=255); m = np.asarray(m) > 0; yy, xx = np.nonzero(m)
            A = np.c_[q, np.ones(len(q))]; S_, *_ = np.linalg.lstsq(A, X, rcond=None); P[yy + y0, xx + x0] = np.c_[xx + x0 + .5, yy + y0 + .5, np.ones(len(xx))] @ S_; N[yy + y0, xx + x0] = f["n"]; T[yy + y0, xx + x0] = COLOURS[f["kind"]]; hay[yy + y0, xx + x0] = True
        a, b = (P[..., 1] - MORRO) / M - 5.5, (P[..., 2] - Z0) / M - .2; x, dd, hh = P[..., 0] / M, 5.5 + a * CT - b * ST, .2 + b * CT + a * ST; nx, ny, nz = N[..., 0], N[..., 1], N[..., 2]
        g = sum(p * ruido[i][(dd * 97 + hh * 41 * (i + 1)).astype(int) % 1024, (x * 97 + hh * 59).astype(int) % 1024] for i, p in enumerate((.010, .012, .010))); T = T * (1 + g[..., None])
        def pon(cap, a, b, donde):
            nonlocal T
            s = cap.muestra(a, b) * donde[..., None]; T = T * (1 - s[..., 3:]) + s[..., :3] * 255
        sx = 1 if k.endswith("_i") else -1; todo = np.ones(x.shape, bool)
        if k[:4] in ("fus_", "capo", "baj_"):
            for s in (1, -1): pon(C["lado", s], dd, hh, (nx * s > .12) & ((nz < .97) | (dd < 7)))
            pon(C["planta"], x, dd, nz > .30); pon(C["panza"], x, dd, (nz < -.30) & (np.abs(x) < .4)); pon(C["frente"], x, hh, (ny < -.25) & (dd < .30))
        elif k[:4] == "alas": pon(C["planta"], x, dd, np.abs(x) > .5)
        elif k[:4] == "alab": pon(C["panza"], x, dd, np.abs(x) > .5)
        elif k[:4] in ("vinf", "vsup"): pon(C["fuera" if k[1] == "i" else "dentro", sx], dd, (np.abs(x) - .469) * 1.2246, todo)
        elif k[:6] in ("aleta_",) and k != "aleta_b": pon(C["aleta", sx], dd, hh, todo)
        elif k == "ventana": pon(C["ventana"], x, hh, todo)
        elif k == "ball_f": pon(C["cejas"], x, hh, todo)
        elif k[:4] == "cono":                 # metal pulido: bandas de brillo segun el giro
            t = np.degrees(np.arctan2(hh - .622, np.abs(x))); T = T * (.78 + .42 * np.exp(-((t - 38) / 16) ** 2) + .16 * np.exp(-((t + 20) / 22) ** 2))[..., None]; T = np.where(((dd < 10.275) | (np.abs(dd - 10.70) < .006))[..., None], T * .6, T)
        elif k[:4] == "pala":
            r_ = np.hypot(x, hh - .622); T = np.where((((r_ > 1.325) & (r_ < 1.43)) | ((r_ > 1.195) & (r_ < 1.262)))[..., None], np.array([214., 150, 34]), T)
        elif k[:5] == "luz_i" or k[:5] == "luz_d": T = np.where(((dd < 5.70) & (np.abs(hh - ala_h(10.066)[0] - .045) < .03))[..., None], np.array([170., 40, 36]) if sx > 0 else np.array([40., 140, 84]), T); T = np.where(((dd >= 5.70) & (dd < 5.75))[..., None], np.array([224., 214, 180]), T)
        lleno = np.clip(T, 0, 255) * hay[..., None]; W2, H2 = w // 2, h // 2; s = lleno[:H2 * 2, :W2 * 2].reshape(H2, 2, W2, 2, 3).sum((1, 3)); n = hay[:H2 * 2, :W2 * 2].reshape(H2, 2, W2, 2).sum((1, 3)); o = np.asarray(img).copy(); X0, Y0 = int(c["px"]) - 1, int(c["py"]) - 1; z = n > 0; reg = o[Y0:Y0 + H2, X0:X0 + W2]; z = z[:reg.shape[0], :reg.shape[1]]; reg[z, :3] = (s[:reg.shape[0], :reg.shape[1]][z] / n[:reg.shape[0], :reg.shape[1]][z][:, None]); img.paste(Image.fromarray(o))
