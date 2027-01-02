"""S-81 Isaac Peral (clase S-80 Plus), para tools/shipgen.py.

Sistema del generador: Z arriba, proa hacia -Y, babor = +X, estribor = -X. La plantilla (Scorpene) tiene Y arriba, la eslora
en Z y la proa hacia +Z; el eje del casco esta a 72 de altura y la helice gira con el hueso Bone_Prop. El paso a la
plantilla lo hace tools/repaint_units.py.

Todo se da en metros: x (+ = babor), m desde el extremo de popa (0 = cubo de la helice, 80,81 = proa) y z desde el eje del casco.
Medidas sacadas de nueve fotos del S-81 resueltas a la vez (proa, amura, popa en seco, salida del taller, costado, vela, dos en puerto y
una aerea); el contorno del modelo cae a 4-20 cm del de las fotos cercanas (mediana). Escala: 80,81 m de eslora, 7,3 m de diametro y 11,68 m de envergadura de timones.
La helice no es real: Navantia la tapa en las fotos.
"""
import collections, math
import numpy as np
from PIL import Image, ImageDraw
import shipgen as sg

AXIS = 72.0                       # altura del eje del casco (la de la plantilla)
U = 419.0 / 80.81                 # unidades por metro
Y0 = 212.0
def Y(m): return Y0 - m * U
def Q(x, m, z): return (x * U, Y(m), AXIS + z * U)
PROP = 0.6                        # plano de la helice (m)

def med(P): return tuple(sum(p[i] for p in P) / len(P) for i in range(3))
def curva(T, d, k=1):
    """Interpolacion suave (Hermite monotona) de una tabla."""
    if d <= T[0][0]: return T[0][k]
    if d >= T[-1][0]: return T[-1][k]
    i = next(i for i in range(len(T) - 1) if d <= T[i + 1][0]); s = [(b[k] - a[k]) / (b[0] - a[0]) for a, b in zip(T, T[1:])]
    p = lambda j: s[0] if j == 0 else s[-1] if j == len(T) - 1 else 0 if s[j - 1] * s[j] <= 0 else 2 * s[j - 1] * s[j] / (s[j - 1] + s[j])
    H = T[i + 1][0] - T[i][0]; t = (d - T[i][0]) / H; return T[i][k] * (2 * t ** 3 - 3 * t * t + 1) + p(i) * H * (t ** 3 - 2 * t * t + t) + T[i + 1][k] * (3 * t * t - 2 * t ** 3) + p(i + 1) * H * (t ** 3 - t * t)
def suave(a, b, v): k = min(1.0, max(0.0, (v - a) / (b - a))); return k * k * (3 - 2 * k)

ESC = {"fondo": .5, "vela": 1.15, "mast": 1.2, "bandera": 1.6}
def cara(S, P, kind, c, chart=None):
    """Poligono plano en metros. c: punto interior (orienta la cara hacia fuera)."""
    L = []
    for p in (Q(*p) for p in P):
        if not L or math.dist(p, L[-1]) > 1e-3: L.append(p)
    if len(L) > 2 and math.dist(L[0], L[-1]) < 1e-3: L.pop()
    if len(L) < 3: return
    n = sg.cross(sg.sub(L[1], L[0]), sg.sub(L[2], L[0]))
    if sg.dot(n, n) < 1e-9 and len(L) > 3: L = L[1:] + L[:1]; n = sg.cross(sg.sub(L[1], L[0]), sg.sub(L[2], L[0]))
    if sg.dot(n, n) < 1e-9: return
    S.face(L, kind, Q(*c), chart=chart); f = S.faces[-1]; f["liso"] = chart in ("tapas", "cantos"); f["esc"] = next((v for k, v in ESC.items() if chart and chart.startswith(k)), 1.0)
def loft(S, R, kind, zona, fin=(False, False)):
    """Piel entre anillos cerrados de igual numero de puntos. zona(normal) da el nombre de la pieza de textura."""
    ce = [med(r) for r in R]; z = zona if callable(zona) else lambda n: zona
    for (A, B), (a, b) in zip(zip(R, R[1:]), zip(ce, ce[1:])):
        c = med([a, b])
        for k in range(len(A)):
            j = (k + 1) % len(A)
            for P in ([A[k], A[j], B[j]], [A[k], B[j], B[k]]):
                q = [Q(*p) for p in P]; n = sg.cross(sg.sub(q[1], q[0]), sg.sub(q[2], q[0])); n = n if sg.dot(n, sg.sub(med(q), Q(*c))) >= 0 else sg.mul(n, -1); L = math.sqrt(sg.dot(n, n))
                if L > 1e-6: cara(S, P, kind, c, z(sg.mul(n, 1 / L)))
    for q, r, c, o in ((0, R[0], ce[0], ce[1]), (1, R[-1], ce[-1], ce[-2])):
        if fin[q]:
            for a, b in zip(r, r[1:] + r[:1]): cara(S, [a, b, c], kind, o, "tapas")

# ------------------------------------------------------------------------------------------------------------------ casco
# (m, altura del lomo, fondo). La cubierta va a 4,2 m sobre el eje, y desde m = 20 cae hacia el timon
PERFIL = ((1.0, .45, -.47), (2.6, .95, -.97), (4.5, 1.45, -1.55), (7.0, 2.15, -2.29), (8.5, 2.58, -2.65), (9.6, 2.87, -2.89), (10.5, 3.11, -3.05), (11.6, 3.43, -3.22), (12.6, 3.69, -3.33), (14.0, 3.91, -3.46), (16.0, 4.05, -3.58), (20.0, 4.17, -3.65), (30.0, 4.19, -3.65), (64.6, 4.20, -3.65),
          (69.0, 4.16, -3.65), (71.6, 4.03, -3.65), (73.7, 3.80, -3.65), (75.5, 3.46, -3.62), (77.0, 3.02, -3.51), (78.3, 2.46, -3.22), (79.3, 1.87, -2.67), (80.0, 1.33, -2.0), (80.46, .78, -1.22), (80.72, .37, -.58), (80.81, 0, 0))
MM = (1.0, 1.7, 2.6, 3.5, 4.5, 5.7, 7.0, 8.0, 9.0, 10.0, 11.0, 12.0, 13.2, 14.6, 16.0, 18.0, 21.0, 25.0, 30.0, 35.0, 40.0, 44.0, 49.0, 54.0, 59.0, 63.0, 66.5, 69.0, 71.0, 72.6, 73.9, 75.1, 76.2, 77.2, 78.0, 78.7, 79.3, 79.8, 80.2, 80.5, 80.72, 80.81)
# mitad alta de la seccion en la parte recta (altura / lomo, semimanga / 3,65): cubierta plana de 3,3 m y hombros anchos
ALTO = ((.12, .994), (.25, .972), (.40, .928), (.55, .864), (.68, .797), (.79, .716), (.875, .626), (.938, .545), (.978, .465), (.993, .37), (1, 0))
def anillo(m):
    """Medio contorno de la seccion a m metros, de la quilla al lomo: lista de (semimanga, z)."""
    t, f = curva(PERFIL, m, 1), -curva(PERFIL, m, 2); w = min(3.65, f); P = [(w * math.sin(math.pi / 2 * k / 7), -f * math.cos(math.pi / 2 * k / 7)) for k in range(8)]
    s = suave(6, 17, m) * (1 - suave(72.4, 80.3, m))             # en las puntas, la seccion vuelve a ser redonda
    for h, q in ALTO: P.append((w * (q * s + math.sqrt(max(0, 1 - h * h)) * (1 - s)), t * h))
    return P
def casco(S):
    R = [(m, anillo(m)) for m in MM]
    for (ma, A), (mb, B) in zip(R, R[1:]):
        mitad = "p" if mb <= 44.01 else "a"
        for sx in (1, -1):
            for i in range(len(A) - 1):
                P = [(sx * A[i][0], ma, A[i][1]), (sx * A[i + 1][0], ma, A[i + 1][1]), (sx * B[i + 1][0], mb, B[i + 1][1]), (sx * B[i][0], mb, B[i][1])]
                key = "lomo_" + mitad if i >= 13 else "fondo_" + mitad if i < 3 else "costado_%s%s" % ("b" if sx > 0 else "e", mitad)
                kind = "collar" if mb < 2.61 else "casco"
                for T in ([P[0], P[1], P[2]], [P[0], P[2], P[3]]): cara(S, T, kind, (0, (ma + mb) / 2, 0), "collar_%d" % (i // 5 * sx) if mb < 2.61 else "nariz" if ma > 79.2 else key)
    a = R[0][1]; r = [(x, 1.0, z) for x, z in a] + [(-x, 1.0, z) for x, z in a[::-1][1:-1]]
    for p, q in zip(r, r[1:] + r[:1]): cara(S, [p, q, (0, 1.0, 0)], "collar", (0, 5, 0), "tapas")

# ------------------------------------------------------------------------------------------------------------------ vela
# altura, canto de popa, semiancho y canto de proa: abajo se alarga y hace el carenado
VELA = ((3.50, 44.60, 2.12, 59.5), (4.08, 44.75, 1.88, 58.65), (4.32, 44.84, 1.71, 57.95), (4.65, 44.90, 1.58, 57.13), (5.12, 44.93, 1.48, 56.27), (5.75, 44.98, 1.40, 55.68), (6.60, 45.02, 1.34, 55.40), (7.65, 45.08, 1.25, 55.30), (8.50, 45.17, 1.18, 55.22), (9.06, 45.25, 1.11, 55.14))
TECHO = ((45.23, 9.41), (45.99, 9.54), (47.36, 9.84), (48.68, 10.02), (50.30, 10.15), (51.61, 10.18), (53.64, 10.14), (54.55, 10.05), (55.16, 9.89))
def planta(m0, w, mp, n=9):
    """Contorno de la vela: proa redonda y popa afinada."""
    c = 53.74 if mp < 55.76 else 53.74 + (mp - 55.76) * .25; av = mp - c; e = 1.0 if mp < 55.76 else 1 + .10 * (mp - 55.76)
    P = [(w * math.sin(a), c + av * math.cos(a) ** e) for a in (math.pi / 2 * k / n for k in range(n + 1))] + [(w * .985, 52.02), (w * .93, 50.30), (w * .82, 48.68), (w * .68, 47.26), (w * .53, 46.15), (w * .40, m0 + .35), (w * .26, m0)]
    return P + [(-x, m) for x, m in P[::-1][:-1]]
def vela(S):
    C = [[(x, m, z) for x, m in planta(a, w, mp)] for z, a, w, mp in VELA]; n = len(C[0]); hom = planta(*VELA[-1][1:]); lado = lambda q: "vela_b" if q[0] > 0 else "vela_e"
    for baja, piso, kx, km in ((.66, 9.11, .955, .998), (.40, 9.18, .86, .994), (.20, 9.25, .72, .985), (.07, 9.31, .52, .972), (.01, 9.36, .27, .955)):
        C.append([(x * kx, 51 + (m - 51) * km, max(piso, curva(TECHO, 51 + (m - 51) * km) - baja)) for x, m in hom])
    k0 = len(VELA) - 1
    for q, (A, B) in enumerate(zip(C, C[1:])):
        for i in range(n):
            j = (i + 1) % n; z = "vela_t" if q >= k0 + 2 else "vela_b" if A[i][0] + A[j][0] > 0 else "vela_e"
            for P in ([A[i], A[j], B[j]], [A[i], B[j], B[i]]): cara(S, P, "vela", (0, min(54, max(46.5, (A[i][1] + A[j][1]) / 2)), 2.0 if q < k0 else 8.9), z)
    T = C[-1]; k = n // 2
    for i in range(k):
        for P in (([T[i], T[i + 1], T[(n - i - 1) % n]], [T[i], T[(n - i - 1) % n], T[(n - i) % n]]) if i else ([T[0], T[1], T[n - 1]],)): cara(S, P, "vela", (0, 51, 5), "vela_t")
    # aleta horizontal en el canto alto de popa
    P = [(-.62, 47.95), (.62, 47.95), (.98, 46.85), (.74, 44.78), (-.74, 44.78), (-.98, 46.85)]
    for z, d in ((9.47, -3), (9.36, 3)): cara(S, [(x, m, z) for x, m in P], "vela", (0, 46.4, 9.4 + d), "aleta%d" % (d > 0))
    for a, b in zip(P, P[1:] + P[:1]): cara(S, [(*a, 9.36), (*b, 9.36), (*b, 9.47), (*a, 9.47)], "canto", (0, 46.4, 9.41), "cantos")
    A = [(-.40, 50.1, 10.0), (-.40, 50.1, 10.28), (-.40, 50.95, 10.46), (-.40, 50.95, 10.0)]                                     # deflector junto a los mastiles
    for x in (-.36, -.44): cara(S, [(x, m, z) for _, m, z in A], "canto", (-.40 - (x + .40), 50.5, 10.2), "cantos")

def tubo(S, p0, p1, r, kind, zona, n=10, tapa=True):
    """Cilindro entre dos puntos; r: radio o (radio0, radio1)."""
    r = r if isinstance(r, tuple) else (r, r); a = sg.norm(sg.sub(p1, p0)); e = sg.norm(sg.cross(a, (0, 0, 1) if abs(a[2]) < .9 else (1, 0, 0))); f = sg.cross(a, e)
    an = lambda p, r: [sg.add(p, sg.add(sg.mul(e, r * math.cos(2 * math.pi * k / n)), sg.mul(f, r * math.sin(2 * math.pi * k / n)))) for k in range(n)]
    A, B = an(p0, r[0]), an(p1, r[1]); c = sg.mul(sg.add(p0, p1), .5)
    for k in range(n): j = (k + 1) % n; cara(S, [A[k], A[j], B[j], B[k]], kind, c, "%s_%d" % (zona, 4 * k // n))
    if tapa:
        for k in range(n): cara(S, [B[k], B[(k + 1) % n], p1], kind, p0, "tapas")
def cupula(S, p, r, h, kind, zona, n=10, q=3):
    R = [[(p[0] + r * math.cos(w) * math.cos(2 * math.pi * k / n), p[1] + r * math.cos(w) * math.sin(2 * math.pi * k / n), p[2] + h * math.sin(w)) for k in range(n)] for w in (math.pi / 2 * i / q for i in range(q))]
    for A, B in zip(R, R[1:]):
        for k in range(n): j = (k + 1) % n; cara(S, [A[k], A[j], B[j], B[k]], kind, p, "%s_%d" % (zona, 4 * k // n))
    for k in range(n): cara(S, [R[-1][k], R[-1][(k + 1) % n], (p[0], p[1], p[2] + h)], kind, p, "tapas")
def caja(S, c, h, kind="cabeza", yaw=0): S.obox(Q(*c), tuple(v * U for v in h), kind, yaw=yaw)
MASTILES = dict(snorkel=48.45, radar=49.65, comunicaciones=50.85, optronico=52.0)
def mastiles(S):
    """Mastiles izados, de camuflaje claro, y la bandera en su asta sobre el puente. El de comunicaciones esta medido en una foto de 2026."""
    m = MASTILES["snorkel"]; tubo(S, (0, m, 9.7), (0, m, 13.1), .40, "mast", "mast1", 12); caja(S, (0, m + .03, 13.27), (.42, .58, .17))
    m = MASTILES["radar"]; tubo(S, (.24, m, 9.8), (.24, m, 12.7), .25, "mast", "mast2", 10); tubo(S, (.24, m, 12.7), (.24, m, 13.55), .15, "cabeza", "cabeza1", 8); caja(S, (.24, m, 13.78), (.15, .62, .16), yaw=20)
    m = MASTILES["comunicaciones"]; x = -.10; tubo(S, (x, m, 9.8), (x, m, 11.33), .25, "cabeza", "cabeza2", 12, False); tubo(S, (x, m, 11.33), (x, m, 13.30), .25, "mast", "mast3", 12, False); tubo(S, (x, m, 13.30), (x, m, 13.62), .275, "cabeza", "cabeza3", 12); tubo(S, (x, m, 13.62), (x, m, 14.05), .25, "domo", "domo", 12, False); cupula(S, (x, m, 14.05), .25, .24, "domo", "domo", 12)
    m = MASTILES["optronico"]; tubo(S, (.14, m, 9.9), (.14, m, 13.7), .28, "mast", "mast4", 10); caja(S, (.14, m, 13.84), (.32, .38, .14)); tubo(S, (.14, m - .05, 13.98), (.14, m - .05, 15.6), (.13, .10), "cabeza", "cabeza4", 8)
    m = 53.0; tubo(S, (0, m, 9.9), (0, m, 13.05), .045, "cabeza", "asta", 6)
    for s in (1, -1): cara(S, [(s * .015, m - .05, 11.95), (s * .015, m - 1.55, 11.95), (s * .015, m - 1.55, 12.95), (s * .015, m - .05, 12.95)], "bandera", (-s, m - .8, 12.4), "bandera%d" % s)

# ------------------------------------------------------------------------------------------------------------------ timones
ALA = ((0, 0), (.025, .36), (.09, .70), (.20, .94), (.34, 1.0), (.55, .80), (.78, .44), (1, .035))      # (fraccion de la cuerda desde la proa, grueso)
def ala(S, T, dir, zona, kind="timon"):
    """T = [(distancia, canto de popa, canto de proa, semigrueso)]; dir(d, g) -> (x, z), con g el grueso hacia un lado."""
    R = []
    for d, m0, m1, g in T:
        r = [(m1 - f * (m1 - m0), k * g) for f, k in ALA] + [(m1 - f * (m1 - m0), -k * g) for f, k in ALA[::-1][:-1]]; R.append([(lambda p, m: (p[0], m, p[1]))(dir(d(m) if callable(d) else d, h), m) for m, h in r])
    loft(S, R, kind, zona, (False, True))
def timones(S):
    for s in (1, -1):
        cara_ = lambda n, s=s: ("aleta_t%d" if n[2] > 0 else "aleta_f%d") % s
        # popa: punta redondeada y borde de salida recto
        ala(S, ((.9, 2.45, 9.0, .52), (2.15, 2.42, 8.55, .46), (2.45, 2.42, 7.95, .40), (2.75, 2.41, 7.62, .34), (3.6, 2.40, 7.32, .30), (4.6, 2.38, 6.84, .25), (5.30, 2.36, 6.47, .20), (5.48, 2.36, 6.36, .18), (5.62, 3.15, 6.23, .14), (5.74, 3.95, 6.08, .10), (5.81, 4.55, 5.85, .06), (5.84, 5.0, 5.55, .02)), lambda d, g, s=s: (s * d, g), cara_)
        # vela: arranque carenado
        ala(S, ((.40, 52.9, 54.95, .22), (.90, 52.50, 55.12, .29), (1.25, 52.50, 55.33, .32), (1.72, 52.66, 55.31, .30), (1.98, 52.79, 55.23, .22), (2.10, 52.81, 55.22, .19), (3.2, 52.96, 55.13, .155), (4.17, 53.09, 55.05, .115), (4.35, 53.26, 54.93, .085), (4.45, 53.66, 54.6, .03)), lambda d, g, s=s: (s * d, 7.50 + g), lambda n, s=s: ("plano_t%d" if n[2] > 0 else "plano_f%d") % s)
    lado = lambda t: lambda n: t + ("b" if n[0] > 0 else "e")
    alto = lambda m: 5.84 + .36 * min(1, max(0, (m - 3.4) / 2.2))
    ala(S, ((.8, 3.47, 9.6, .40), (2.15, 3.45, 9.1, .38), (2.60, 3.44, 8.2, .35), (2.90, 3.43, 7.62, .32), (3.40, 3.42, 7.26, .30), (4.4, 3.40, 6.90, .285), (5.4, 3.38, 6.70, .27), (alto, 3.36, 6.60, .26)), lambda d, g: (g, d), lado("timon_a"))
    ala(S, ((.8, 3.50, 9.0, .40), (2.0, 3.50, 8.2, .36), (2.4, 3.51, 7.55, .32), (3.3, 3.53, 7.18, .28), (3.52, 3.55, 6.98, .24), (3.66, 3.60, 6.75, .15)), lambda d, g: (g, -d), lado("timon_f"))
    # sonar remolcado: carenado sobre el timon, tubo a popa, cable y cuña de salida en el lomo
    G = [(7.0, .03, 6.35), (6.92, .14, 6.37), (6.7, .24, 6.42), (6.3, .32, 6.48), (5.8, .345, 6.51), (5.3, .33, 6.52), (4.95, .24, 6.56), (4.7, .14, 6.62), (4.55, .085, 6.65), (2.85, .075, 6.65)]
    loft(S, [[(.92 * g * math.cos(w), m, z + g * math.sin(w)) for w in (2 * math.pi * k / 10 for k in range(10))] for m, g, z in G], "sonar", lambda n: "sonar_b" if n[0] > 0 else "sonar_e", (True, True)); tubo(S, (0, 2.95, 6.65), (0, 2.55, 6.65), .115, "sonar", "sonar_c", 8)
    tubo(S, (0, 11.65, 4.05), (0, 6.75, 6.38), .075, "cabeza", "cable", 6)
    A, B = [(.30, 11.5, 3.1), (.17, 11.5, 4.16), (-.17, 11.5, 4.16), (-.30, 11.5, 3.1)], [(.36, 13.6, 3.5), (.30, 13.6, 3.93), (-.30, 13.6, 3.93), (-.36, 13.6, 3.5)]; c = (0, 12.5, 3.5)
    for i in range(3): cara(S, [A[i], A[i + 1], B[i + 1], B[i]], "sonar", c, "cuna%d" % i)
    cara(S, A, "sonar", c, "cuna4")

FLANCO = ((40.6, .15), (40.8, .60), (41.4, .90), (42.4, 1.0), (55, 1.0), (67.8, 1.0), (68.5, .94), (68.95, .74), (69.15, .20))      # (m, tamaño)
def flanco(S):
    """Sonar de costado: carenado largo a cada banda, por debajo del eje; la punta de proa cae hacia delante."""
    for s in (1, -1):
        def sec(m, k): return [(s * x, m + (.75 * max(0, min(1, (-.45 - z) / 2.0)) if m > 60 else 0), z) for x, z in ((3.59, -1.50 + 1.08 * k), (3.57 + .28 * k, -1.50 + 1.0 * k), (3.50 + .54 * k, -1.50 + .76 * k), (3.40 + .72 * k, -1.50 + .28 * k), (3.28 + .74 * k, -1.50 - .35 * k), (3.05 + .66 * k, -1.50 - .88 * k), (2.75 + .44 * k, -1.50 - 1.2 * k), (2.60, -1.50 - 1.28 * k))]
        for (a, ka), (b, kb) in zip(FLANCO, FLANCO[1:]):
            A, B = sec(a, ka), sec(b, kb)
            for i in range(7):
                for P in ([A[i], A[i + 1], B[i + 1]], [A[i], B[i + 1], B[i]]): cara(S, P, "flanco", (s * 2.0, (a + b) / 2, -1.4), "flanco_%s" % ("b" if s > 0 else "e"))
        for (m, k), d in ((FLANCO[0], 1), (FLANCO[-1], -1)): cara(S, sec(m, k), "flanco", (s * 3, m + d * 3, -1.3), "tapas")

def helice(s):
    """Helice de siete palas en cimitarra, sobre el hueso de la helice. Es supuesta: la real va tapada en las fotos."""
    y = Y(PROP); s.cylinder(Q(0, 1.1, 0), Q(0, .0, 0), .42 * U, "prop", seg=10); r0, r1, NS = 2.0, 1.8 * U, 6
    for k in range(7):
        st = []
        for i in range(NS + 1):
            u = i / NS; r = r0 + (r1 - r0) * u; phi = 2 * math.pi * k / 7 + .75 * u ** 1.6; w = 4.9 * math.sin(math.pi * (.18 + .72 * u)) * (1 - .55 * u) + .3; c, sn = math.cos(phi), math.sin(phi)
            p = lambda o: (r * c - o * math.cos(.65) * sn, y + o * math.sin(.65), AXIS + r * sn + o * math.cos(.65) * c); st.append((p(-w / 2), p(w / 2)))
        for (a1, b1), (a2, b2) in zip(st, st[1:]):
            for g, P in ((1, [a1, b1, b2, a2]), (-1, [a1, a2, b2, b1])): s.face(P, "prop", (0, y - 4 * g, AXIS)); s.faces[-1].update(bone_name="Bone_Prop", esc=.6)

def build():
    S = sg.Ship(); casco(S); vela(S); mastiles(S); timones(S); flanco(S)
    for m in (23.5, 26.9, 61.7): z = curva(PERFIL, m); tubo(S, (0, m, z - .1), (0, m, z + .34), .15, "cabeza", "hidro%d" % m, 8, False); cupula(S, (0, m, z + .34), .15, .13, "cabeza", "hidro%d" % m, 8, 2)      # hidrofonos del lomo
    helice(S)
    for f in S.faces: f["bone_name"] = f.get("bone_name") or "Bone_Root"      # por su nombre: en la malla sin daños el primer hueso de la lista es el de la helice
    return S

def normales(verts):
    """Luz suave en las superficies curvas; las aristas de mas de 40 grados se quedan vivas."""
    G = collections.defaultdict(list)
    for v in verts: G[tuple(round(c, 2) for c in v["pos"])].append(v)
    for L in G.values():
        N = np.array([v["normal"] for v in L]); W = (N @ N.T) > .766; M = W.astype(float) @ N; M /= np.linalg.norm(M, axis=1)[:, None]
        for v, n in zip(L, M): v["normal"] = tuple(map(float, n))

GRIME = 0.8
COLOURS = {"casco": (50, 51, 54), "vela": (46, 49, 53), "flanco": (62, 60, 57), "timon": (50, 50, 51), "collar": (108, 111, 114), "sonar": (36, 37, 39), "canto": (40, 41, 43), "canto_top": (40, 41, 43), "mast": (184, 181, 172), "domo": (112, 117, 120),
           "cabeza": (34, 35, 37), "cabeza_top": (34, 35, 37), "bandera": (170, 30, 36), "prop": (150, 122, 70)}
CUBIERTA, JUNTA, BLANCO, CRISTAL, NEGRO, CLARO, CAMU = (46, 44, 43), (22, 22, 23), (204, 205, 200), (86, 99, 112), (13, 13, 14), (92, 95, 98), (88, 92, 94)
PLAIN = set(COLOURS)

# junta larga entre la cubierta y el casco (m, altura) y su remate a popa; cierre de la cubierta en el lomo (m, semiancho)
LARGA = ((6.60, 2.12), (6.93, 1.92), (7.25, 1.70), (7.60, 1.54), (8.0, 1.43), (8.45, 1.37), (9.60, 1.36), (11.0, 1.42), (12.6, 1.46), (14.5, 1.53), (17.0, 1.65), (21.6, 1.75), (24.0, 1.80), (50.0, 1.78), (60.0, 1.62), (68.55, 1.58))
BORDE = ((10.6, .10), (11.0, .80), (12.6, 1.28), (14.3, 1.42), (18.0, 1.60), (22.0, 1.62), (75.7, 1.66))
CUADERNAS = (17.0, 21.6, 25.4, 29.3, 33.2, 37.0, 41.0, 45.0, 49.0, 52.8, 56.4, 60.4, 64.5, 68.55, 72.4)

def ruido(P, esc, semilla, oct=2):
    """Ruido suave en tres dimensiones, entre -1 y 1."""
    red = np.random.default_rng(semilla).random((32, 32, 32)).astype(np.float32); o = 0; a = 1.0; s = 0
    for k in range(oct):
        q = P / np.asarray(esc) * 2 ** k + 100 + 7 * k; i = np.floor(q).astype(int); t = q - i; t = t * t * (3 - 2 * t); v = 0
        for dx in (0, 1):
            for dy in (0, 1):
                for dz in (0, 1): v = v + red[(i[..., 0] + dx) % 32, (i[..., 1] + dy) % 32, (i[..., 2] + dz) % 32] * np.where(dx, t[..., 0], 1 - t[..., 0]) * np.where(dy, t[..., 1], 1 - t[..., 1]) * np.where(dz, t[..., 2], 1 - t[..., 2])
        o = o + a * v; s += a; a *= .5
    return o / s * 2 - 1
def raya(v, c, e, aa=.025): return np.clip((e - np.abs(v - c)) / aa + .5, 0, 1)
def tramo(v, a, b, aa=.025): return np.clip((v - a) / aa + .5, 0, 1) * np.clip((b - v) / aa + .5, 0, 1)
def mezcla(T, c, m): m = np.clip(m, 0, 1)[..., None]; return T * (1 - m) + np.array(c, float) * m
def oscurece(T, m, f): return T * (1 - np.clip(m, 0, 1) * f)[..., None]
def cifra(u, v, k=0):
    """Marca de calado: numero romano entre dos rayas, de 0,33 x 0,16 m. u hacia popa, v hacia arriba."""
    r = tramo(np.abs(u), 0, .165) * raya(np.abs(v), .066, .016); p = sum(raya(u, c, .018) for c in ((-.14, -.03, .08, .15), (-.15, -.05, .05, .15), (-.13, 0, .13))[k % 3]); return np.clip(r + p * tramo(np.abs(v), 0, .078), 0, 1)
def letra_c(u, v, r=.24, g=.045):
    """C abierta hacia popa, para los remolcadores."""
    a = np.hypot(u / .72, v); return raya(a, r, g) * np.clip((.42 * r - u) / .03, 0, 1)

def pinta_casco(x, m, z, N, P):
    ax = np.abs(x); alto = np.interp(m, [p[0] for p in PERFIL], [p[1] for p in PERFIL]); T = np.empty(x.shape + (3,)); T[:] = COLOURS["casco"]
    ci = np.searchsorted(np.array(CUADERNAS), m); arr = np.interp(m, [p[0] for p in LARGA], [p[1] for p in LARGA]); arriba = z > arr; tono = np.array([.97, 1.03, 1.0, .95, 1.04, .98, 1.02])
    T = T * (tono[(ci * 3 + arriba * 2) % 7] * (1 + .045 * ruido(P, (2.2, 5.0, 1.3), 5) + .02 * ruido(P, (.10, .10, .10), 6, 1)))[..., None]      # chapas de tono algo distinto
    T = T * np.where(arriba, 1.03, .97)[..., None]
    T = mezcla(T, (66, 67, 66), .30 * np.exp(-((z - 1.0 - .25 * ruido(P, (3, 1.6, 3), 8)) / .45) ** 2) * (m < 78) * (m > 9)); T = mezcla(T, (58, 55, 47), .35 * np.clip((.2 - z) / 1.5, 0, 1))      # cerco de la flotacion y obra viva
    bo = np.interp(m, [p[0] for p in BORDE], [p[1] for p in BORDE]); cu = tramo(ax, -1, bo - .02) * tramo(m, 10.7, 75.7) * (z > 1.9); T = T * (1 - .9 * cu[..., None]) + np.array(CUBIERTA) * (1 + .07 * ruido(P, (.09, .09, .09), 9, 1) + .06 * ruido(P, (1.2, 2.5, 1), 10))[..., None] * .9 * cu[..., None]      # antideslizante
    T = oscurece(T, raya(ax, bo, .035) * tramo(m, 10.7, 75.7) * (z > 1.9) + raya(m, 75.7, .04) * (ax < 1.66) * (z > 1.9), .55)
    for f in CUADERNAS: T = oscurece(T, raya(m, f, .022) * (z > -2.4), .34)
    for f in (15.0, 19.2, 27.3, 35.0, 43.0, 47.0, 54.6, 58.4, 62.4, 66.5, 70.5): T = oscurece(T, raya(m, f, .02) * (z < arr), .24)
    T = oscurece(T, raya((z - arr) / np.sqrt(1 + (np.gradient(np.interp(np.linspace(0, 80, 1601), [p[0] for p in LARGA], [p[1] for p in LARGA]), .05)[np.clip((m * 20).astype(int), 0, 1600)]) ** 2), 0, .05, .03) * tramo(m, 6.65, 68.55), .72); T = mezcla(T, (74, 75, 77), .5 * raya(z, arr - .10, .025) * tramo(m, 9, 68.5)); T = oscurece(T, raya(m, 68.55, .035) * tramo(z, 1.0, 1.95), .6); T = oscurece(T, raya(z, 1.95, .03) * tramo(m, 67.3, 68.55), .5)
    # proa: juntas de la caperuza, tubos lanzatorpedos y portas
    for zz, m0, f in ((2.0, 76.6, .55), (1.32, 77.6, .25)): T = oscurece(T, raya(z, zz, .03) * (m > m0), f)
    T = oscurece(T, raya(m, 76.6 + .35 * np.clip(z - 2.0, 0, 2), .03) * (z > 2.0) * (ax > .6), .4); T = oscurece(T, raya(m, 73.5, .025) * tramo(z, -2.4, 1.5), .4)
    for cx, cz in ((1.90, .46), (.65, .50), (1.28, -.88)): r = np.hypot(ax - cx, z - cz); T = mezcla(T, (43, 43, 45), (r < .34) * (m > 78.5) * .7); T = oscurece(T, raya(r, .35, .025) * (m > 78.5), .6); T = mezcla(T, (92, 93, 95), raya(r, .385, .016) * (m > 78.5) * (z > cz) * .35)
    u, v = m - 71.45 - .35 * (z + 2.1), z + 2.12; T = mezcla(T, (88, 89, 90), tramo(np.abs(u), 0, .50) * tramo(np.abs(v), 0, .32) * (ax > 1)); T = mezcla(T, NEGRO, tramo(np.abs(u), 0, .40) * tramo(np.abs(v), 0, .24) * (ax > 1))      # toma de agua de proa
    # marcas blancas: calados a proa y en el centro, C para los remolcadores
    for f, z0, z1 in ((75.2, 3.12, 1.42), (38.75, 2.62, 1.36)):
        for k in range(8): zz = z0 + (z1 - z0) * k / 7; T = mezcla(T, BLANCO, .92 * cifra(f - m, (z - zz) * 1.2, k) * (ax > 1))
    for f, zz in ((69.3, 3.22), (37.85, 3.06)): T = mezcla(T, BLANCO, letra_c(f - m, (z - zz) * 1.25, .28, .062) * (ax > 1.7))
    # cubierta: rejilla y guiones claros a proa, escotillas y bitas escamoteables
    T = mezcla(T, (142, 142, 136), .8 * tramo(np.abs(m - 68.6), 0, .13) * tramo(np.abs((ax * 10) % 1 - .5), 0, .28, .1) * (ax < .6) * (z > 3))
    for f in (73.0, 74.2): T = mezcla(T, (150, 150, 144), .85 * tramo(np.abs(ax - .52), 0, .16) * (raya(m, f, .035) + raya(m, f + .22, .035)) * (z > 3))
    for f, r in ((16.6, .42), (33.6, .50), (41.6, .42), (65.6, .50)): d = np.hypot(x, m - f); T = oscurece(T, raya(d, r, .03) * (z > 3), .6); T = oscurece(T, raya(d, r * .72, .018) * (z > 3), .3)
    for f in (20.0, 30.0, 40.0, 61.0, 70.6): T = oscurece(T, tramo(np.abs(ax - .95), 0, .11) * tramo(np.abs(m - f), 0, .28) * (z > 3), .5)
    return oscurece(T, raya(x, 0, .018) * (z > 3) * tramo(m, 14, 75.7), .25)

def pinta_vela(x, m, z, N, P):
    ax = np.abs(x); T = np.empty(x.shape + (3,)); T[:] = COLOURS["vela"]; T = T * (1 + .05 * ruido(P, (2, 1.8, 1.2), 15) + .02 * ruido(P, (.1, .1, .1), 16, 1))[..., None]
    T = T * np.where((m > 47.3) & (m < 50.3), 1.05, 1.0)[..., None]; de = -N[..., 1]              # cuanto mira a proa
    for f in (47.35, 50.3, 52.75): T = oscurece(T, raya(m, f, .02) * tramo(z, 4.4, 9.2), .38)
    for zz in (6.62, 9.22): T = oscurece(T, raya(z, zz, .02) * (m < 54.5), .38); T = mezcla(T, (112, 114, 116), .45 * raya(z, zz + .035, .012) * (m < 53) * np.clip(ruido(P, (.5, .5, .5), 17, 1) * 3, 0, 1))
    T = oscurece(T, raya(z, 4.55 + .55 * np.clip((m - 54.5) / 3, 0, 1), .03), .45)                 # arranque del carenado
    # rejilla alta de popa
    re = tramo(m, 45.75, 47.32) * tramo(z, 8.27, 9.30) * (ax < 1.2); T = mezcla(T, NEGRO, re); T = mezcla(T, (66, 69, 72), re * np.clip(sum(raya(m, 45.75 + .314 * k, .028) for k in range(1, 5)) + sum(raya(z, 8.27 + .206 * k, .026) for k in range(1, 5)), 0, 1))
    # cristales del puente: dos tiras que dan la vuelta a la proa y una ventana a cada banda
    for a, b, w in ((8.94, 9.18, .58), (8.48, 8.72, .68)):
        t = tramo(z, a, b) * (ax < w) * (m > 54.2) * (de > .2); T = mezcla(T, CRISTAL, t); T = mezcla(T, (58, 62, 66), t * np.clip(sum(raya(ax, c, .018) for c in (0, .24, .46)), 0, 1))
    v = tramo(ax, .60, .92) * tramo(z, 8.46, 8.90) * (m > 54.3); T = mezcla(T, (70, 74, 78), v); T = mezcla(T, (82, 95, 107), tramo(ax, .635, .885) * tramo(z, 8.50, 8.86) * (m > 54.3))
    # C, portillo, marcas de altura, barandilla y puertas
    T = mezcla(T, BLANCO, letra_c(52.92 - m, (z - 8.66) * 1.35, .20) * (ax > .5) * (m < 54)); T = mezcla(T, NEGRO, tramo(m, 52.72, 53.12) * tramo(z, 7.03, 7.28)); T = mezcla(T, (120, 122, 122), tramo(m, 53.0, 53.08) * tramo(z, 7.05, 7.2))
    for zz in (9.68, 9.38, 8.94, 8.42, 7.96, 7.66, 7.55, 7.42): T = mezcla(T, BLANCO, .85 * (raya(z, zz, .02) * tramo(m, 48.98, 49.28) + raya(m, 49.26, .02) * tramo(z, zz - .09, zz) * (zz > 7.7)))
    T = oscurece(T, raya(z, 5.44, .03) * tramo(m, 45.1, 55.2), .4); T = mezcla(T, (168, 169, 166), raya(z, 5.55, .032) * tramo(m, 45.1, 55.2)); T = mezcla(T, (190, 191, 187), sum(raya(m, 45.4 + 1.18 * k, .045) for k in range(9)) * raya(z, 5.55, .07))
    T = oscurece(T, (raya(m, 52.45, .035) * tramo(z, 9.22, 10.4) + raya(m, 54.45, .035) * tramo(z, 9.25, 10.4) + raya(z, 9.24, .03) * tramo(m, 52.45, 54.45)) * (ax > .12) + raya(x, 0, .02) * (z > 9.9) * tramo(m, 52.45, 54.6), .6)      # compuertas del puente, cerradas
    T = oscurece(T, (raya(m, 53.55, .025) + raya(m, 54.35, .025)) * tramo(z, 4.75, 6.4) + (raya(z, 4.75, .025) + raya(z, 6.4, .025)) * tramo(m, 53.55, 54.35), .45)
    for c in MASTILES.values(): T = oscurece(T, raya(np.hypot(x, m - c), .52, .03) * (z > 9.6) * (N[..., 2] > .5), .5)
    return T

def extra(img, d, charts, density, to_px):
    """Cada punto de la textura se lleva a su sitio en el submarino y alli se decide su color."""
    K = 2
    for c in charts:
        if c.get("liso"): continue
        e = density * c["k"] * K; w, h = int(math.ceil(c["w"])) * K + 4, int(math.ceil(c["h"])) * K + 4; P = np.zeros((h, w, 3)); N = np.zeros((h, w, 3)); hay = np.zeros((h, w), bool); R, V = np.array(c["R"]), np.array(c["U"]); k = c["faces"][0]["kind"]; key = str(c["key"])
        for f in c["faces"]:
            X = np.array(f["pts"], float); q = np.stack([(X @ R - c["x0"]) * e + 2, (c["y1"] - X @ V) * e + 2], 1); x0, y0 = np.maximum(np.floor(q.min(0)).astype(int) - 1, 0); x1, y1 = np.ceil(q.max(0)).astype(int) + 2; x1, y1 = min(x1, w), min(y1, h)
            if x1 <= x0 or y1 <= y0: continue
            m = Image.new("L", (int(x1 - x0), int(y1 - y0)), 0); ImageDraw.Draw(m).polygon([(a - x0, b - y0) for a, b in q], fill=255, outline=255); yy, xx = np.nonzero(np.asarray(m))
            P[yy + y0, xx + x0] = np.c_[xx + x0 + .5, yy + y0 + .5, np.ones(len(xx))] @ np.linalg.lstsq(np.c_[q, np.ones(len(q))], X, rcond=None)[0]; N[yy + y0, xx + x0] = f["n"]; hay[yy + y0, xx + x0] = True
        x, m, z = P[..., 0] / U, (Y0 - P[..., 1]) / U, (P[..., 2] - AXIS) / U; G = np.stack([x, m, z], -1); ax = np.abs(x); T = np.empty(P.shape); T[:] = COLOURS[k]; T = T * (1 + .035 * ruido(G, (.8, .8, .8), 31) + .02 * ruido(G, (.1, .1, .1), 32, 1))[..., None]
        if k == "casco": T = pinta_casco(x, m, z, N, G)
        elif k == "vela": T = pinta_vela(x, m, z, N, G) if key.startswith("vela") else np.where((np.abs(m - 46.0) < .03)[..., None], T * .6, T)
        elif k == "flanco":
            for f in np.arange(45.0, 69, 4.0): T = oscurece(T, raya(m, f, .025), .4)
            T = oscurece(T, raya(z, -.98, .02), .3); T = mezcla(T, (52, 48, 42), .5 * np.clip((-1.4 - z) / 1.2, 0, 1))
        elif k == "collar":
            a = np.degrees(np.arctan2(z, ax)); T = oscurece(T, raya(m, 2.55, .04), .5); T = mezcla(T, (196, 198, 198), raya(np.abs(a), 45, 7, 1.5) * tramo(m, 1.55, 2.35)); T = oscurece(T, np.clip((1.45 - m) * 3, 0, 1), .75)
        elif k == "timon" and key.startswith("aleta"):
            b = np.interp(ax, (1.45, 2.3, 3.6, 4.56, 5.25, 5.75, 5.9), (3.50, 3.38, 3.32, 3.35, 3.72, 3.90, 3.86)); T = mezcla(T, (56, 53, 51), .7 * (m > b)); T = mezcla(T, np.array(CLARO) * 1.0, tramo(b - m, .02, 9)); T = oscurece(T, raya(m, b, .035), .75); T = mezcla(T, (70, 72, 74), .5 * raya(ax, 2.55, .02) * (m > b)); T = oscurece(T, raya(ax, 5.05, .02) * (m < b), .4)      # parte movil, mas clara
        elif k == "timon" and key.startswith("plano"):
            T = oscurece(T, raya(ax, 2.05, .025), .6); T = oscurece(T, raya(m, 53.75, .02) * (ax > 2.1), .25)
        elif k == "timon":
            T = T * .82; T = oscurece(T, raya(m, 5.68, .025) * tramo(np.abs(z), 2.2, 5.7), .45)
            if key.startswith("timon_a"):
                for q in range(8): T = mezcla(T, BLANCO, .92 * cifra((4.97 - m) * 1.1, (z - (1.88 + 1.42 * q / 7)) * 1.35, q))
                u, v = m - 3.68, z - 5.60; a = np.arctan2(v, u); r = np.hypot(u, v); T = mezcla(T, BLANCO, (r < .13) * (np.cos(3 * (a - math.pi / 2)) > .35) * (m > 3.4)); T = mezcla(T, BLANCO, .8 * (tramo(m, 3.92, 4.22) * raya(z, 5.62, .05) * tramo(np.abs((m * 9) % 1 - .5), 0, .3, .1) + tramo(m, 3.92, 4.22) * raya(z, 5.52, .015)))      # aspas de aviso de helice
        elif k == "mast":                                         # camuflaje claro con manchas alargadas
            n = ruido(G, (.15, .15, .30), 41, 1); T = mezcla(T, CAMU, np.clip((n - .20) * 12, 0, 1)); T = mezcla(T, (148, 150, 146), np.clip((-.34 - n) * 14, 0, 1) * .7)
        elif k == "domo": T = oscurece(T, raya(z, 13.64, .03), .4)
        elif k == "bandera":
            s = 1 if key.endswith("1") else -1; a = (z - 11.95); T[:] = (170, 30, 36); T = mezcla(T, (232, 182, 34), tramo(a, .25, .75, .01)); u, v = 52.47 - m, a - .5; T = mezcla(T, (158, 36, 40), tramo(np.abs(u), 0, .09, .01) * tramo(v, -.13, .10, .01)); T = mezcla(T, (210, 200, 188), tramo(np.abs(np.abs(u) - .135), 0, .02, .01) * tramo(v, -.12, .10, .01)); T = mezcla(T, (176, 116, 30), tramo(np.abs(u), 0, .07, .01) * tramo(v, .11, .17, .01))
        lleno = np.clip(T, 0, 255) * hay[..., None]; W2, H2 = w // 2, h // 2; s = lleno[:H2 * 2, :W2 * 2].reshape(H2, 2, W2, 2, 3).sum((1, 3)); n = hay[:H2 * 2, :W2 * 2].reshape(H2, 2, W2, 2).sum((1, 3)); o = np.asarray(img).copy(); X0, Y0_ = int(c["px"]) - 1, int(c["py"]) - 1; zz = n > 0; reg = o[Y0_:Y0_ + H2, X0:X0 + W2]; zz = zz[:reg.shape[0], :reg.shape[1]]; reg[zz, :3] = s[:reg.shape[0], :reg.shape[1]][zz] / n[:reg.shape[0], :reg.shape[1]][zz][:, None]; img.paste(Image.fromarray(o))
