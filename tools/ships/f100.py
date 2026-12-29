"""F-100 clase Alvaro de Bazan (F-101), para tools/shipgen.py.

Modelo propio. Medidas sacadas de seis fotos de la F-101 de julio de 2026 (Marina de EE. UU., RIMPAC 2026) ajustadas a la vez,
con unos 30 cm de error: casco con la borda corrida de la roda al cañon y la linea de la plancha que baja del puente a los botes;
costado de una sola plancha hasta lo alto de la torre; frontal plano bajo el puente; palo macizo con dos patas; chimenea de popa,
torre del iluminador y hangar.
De tools/ships/f110.py solo usa piezas sueltas (bulbo, antena parabolica, lanzador, bandera) y make_extra.

Unidades: ~3,1 por metro, proa en -Y, flotacion z = 0, babor = +X.
"""
import math
from PIL import Image, ImageDraw
import shipgen as sg
import f110
from f110 import Y_BOW, Y_STERN, HB, DRAFT

# ----------------------------------------------------------------------------- alturas y lineas del casco
ZV, ZF, ZB = 13.6, 23.3, 31.8                               # cubierta de vuelo, hueco de los botes, techo del bloque y del hangar
CANTO = [(-265, 26.9), (-174.7, 22.7), (-162.8, 18.7), (-152, 18.1), (-143, 17.7), (-133.5, 17.4), (-127.5, 20.4), (-119.5, 19.7), (-111, 18.8), (-102, 18.2), (-92, 17.6),
         (-83.7, 16.8), (-75, 16.2), (-64.4, 15.7), (-52, 15.2), (-42, 14.9), (-32.6, 14.7), (-15, 14.6), (5, 14.7), (29.5, 15.0), (46, 15.3), (62, 15.6), (77, 16.1), (92.1, 16.4), (92.6, 13.6), (184, 13.6)]

def lin(T, y):
    for (a, p), (b, q) in zip(T, T[1:]):
        if y <= b: return p + (q - p) * (max(y, a) - a) / (b - a)
    return T[-1][1]

def canto(y): return lin(CANTO, y)                          # lo alto del casco: borda a proa y arista con la plancha del costado
def cub(y): return 17.0 + .046 * (-133 - y)                 # cubierta de proa
def liso(y): return max(14.2, cub(y))                       # la misma linea, sin escalones, para los niveles del casco
def X(z): return 28.4 - .139 * (z - 16)                     # plano del costado: semimanga a la altura z, hasta lo alto de la torre

def roda(z): return -238.6 - .985 * z if z >= 0 else -238.6 + 14 * (z / -8.8) ** 1.6
def popa(z): return Y_STERN - 10.0 * (ZV - z) / ZV          # plano inclinado del espejo

def manga(y, z):
    """Semimanga del casco a la altura z."""
    q = max(0.0, z) / 25; t = min(1.0, max(0.0, (y - roda(z)) / 165)); fb = math.sin(t * math.pi / 2) ** (.95 - .54 * min(q, 1.08))
    sec = .05 + .95 * math.sin((1 + z / DRAFT) * math.pi / 2) ** .55 if z < 0 else 1 + .0063 * z
    return HB * fb * sec * (1 - (.22 - .08 * min(1, max(0, z / ZV))) * (max(0.0, y - 92) / 92) ** 1.25)

NIV = (-1, -.55, 0, .35, .70, .93, 2)                       # niveles: -1 quilla, 0 flotacion, 2 el canto
YS = [-265, -264.2, -262.6, -260, -256, -250.5, -243.5, -235, -225, -214, -202, -189, -174.7, -162.8, -152, -143, -133.5] + [y for y, _ in CANTO if y >= -127.5 and y < 184] + [110, 128, 146, 160, 172, 184]
YS = sorted(set(YS))
CASCO = set()                                               # puntos del casco y de la amurada, para suavizar solo sus normales
AMURADA = {}                                                # caras interiores de la amurada, por bandas: se pintan con una sola luz

def punto(y0, f):
    """Punto del casco en la seccion y0 (medida en el canto) y el nivel f; la seccion sigue la roda a proa y el espejo a popa."""
    z = f * DRAFT if f < 0 else canto(y0) if f == 2 else f * liso(y0)
    y = y0 + (roda(z) - Y_BOW if f != 2 else 0) * max(0.0, 1 - (y0 - Y_BOW) / 90) ** 1.5
    if y0 > 110: y = y0 + (popa(z) - Y_STERN) * ((y0 - 110) / 74) ** 1.5
    x = 0.0 if y0 == Y_BOW else manga(y, z)
    if f == 2 and -127.5 <= y0 <= 92.1: x = X(z)            # a paño con la plancha del costado
    return (x, y, z)

def casco(s):
    g = [[punto(y, f) for f in NIV] for y in YS]; n = len(YS) - 1
    CASCO.clear(); CASCO.update((sx * p[0], p[1], p[2]) for fila in g for p in fila for sx in (1, -1))
    for sx, kd in ((1, 'hull_s'), (-1, 'hull_p')):
        for i in range(n):
            for j in range(len(NIV) - 1):
                a, b, c, d = [(sx * x, y, z) for x, y, z in (g[i][j], g[i][j + 1], g[i + 1][j + 1], g[i + 1][j])]
                for tr in ((a, b, c), (a, c, d)):
                    if len(set(tr)) == 3: s.face(list(tr), kd, (0, (a[1] + c[1]) / 2 + 3, (a[2] + b[2]) / 2), chart=kd)
    for a, b in zip(g[-1], g[-1][1:]): s.face([a, b, (-b[0], b[1], b[2]), (-a[0], a[1], a[2])], 'transom', (0, Y_STERN - 60, 0), chart='transom')
    V = [(-p[0], p[1], p[2]) for p in (g[k][-1] for k in range(n + 1)) if p[1] >= 92.6]         # cubierta de vuelo
    for a, b in zip(V, V[1:]): s.face([a, b, (-b[0], b[1], b[2]), (-a[0], a[1], a[2])], 'deck', (0, a[1], -100), chart='deck')

def F(z): return -127.5 + .27 * (z - 20.4) if z <= 32.4 else -124.26 - .09 * (z - 32.4)      # frente bajo el puente y antepecho
YC = -261.2                                                 # punta de la cubierta de proa, detras de la roda

def proa(s):
    """Cubierta de proa, cara interior de la amurada y su remate, hasta el puente."""
    ys = [y for y in YS if y <= -127.5]; w = lambda y: max(0.0, manga(max(y, YC), cub(max(y, YC))) - .35)
    pie = lambda y: (w(y), max(y, YC), cub(max(y, YC)))
    AMURADA.clear(); fu = lambda y: punto(y, 2); de = lambda y: (max(0.0, fu(y)[0] - .55), y + (.9 if y < -255 else 0), fu(y)[2])
    for a, b in zip(ys, ys[1:]):
        for sx in (1, -1):
            m = lambda p: (sx * p[0], p[1], p[2]); am = 'amur_s' if sx > 0 else 'amur_p'
            for P in ([de(a), de(b), pie(b)], [de(a), pie(b), pie(a)]):
                if len(set(P)) == 3: s.face([m(p) for p in P], 'amurada', (sx * 300, (a + b) / 2 - 40, 30), chart=am); AMURADA.setdefault(am, []).append(s.faces[-1]); CASCO.update(m(p) for p in P)
            P = [p for k, p in enumerate((fu(a), fu(b), de(b), de(a))) if k == 0 or p != fu(a)]; s.face([m(p) for p in P], 'amurada_top', (0, a, 0))
    Q = [pie(y) for y in ys if y > YC] + [(X(17.0) - .5, F(cub(-128.4)), cub(-128.4))]; Q = [(0, YC, cub(YC))] + Q
    for a, b in zip(Q, Q[1:]):
        P = [a, b, (-b[0], b[1], b[2]), (-a[0], a[1], a[2])]; s.face(P[:3] if a[0] < 1e-6 else P, 'deck', (0, a[1], -100), chart='cub_proa')

def ancla(s, c, r, u, k=1.0):
    """Ancla recogida contra el casco: caña corta, cruz y las dos uñas. c = centro, r = hacia fuera, u = hacia arriba de la uña."""
    r = sg.norm(r); u = sg.norm(sg.sub(u, sg.mul(r, sg.dot(u, r)))); v = sg.cross(r, u)
    p = lambda a, b, o: tuple(c[i] + k * (a * v[i] + b * u[i] + o * r[i]) for i in range(3))
    def caja(a0, a1, b0, b1, o0, o1, e=1.0):                # bloque; e estrecha la cara de fuera
        am, bm = (a0 + a1) / 2, (b0 + b1) / 2; I = [p(a, b, o0) for a, b in ((a0, b0), (a1, b0), (a1, b1), (a0, b1))]; E = [p(am + (a - am) * e, bm + (b - bm) * e, o1) for a, b in ((a0, b0), (a1, b0), (a1, b1), (a0, b1))]; m = p(am, bm, (o0 + o1) / 2)
        for i in range(4): s.face([I[i], I[(i + 1) % 4], E[(i + 1) % 4], E[i]], 'ancla', m)
        s.face(E, 'ancla', m); s.face(I, 'ancla', m)
    caja(-3.4, 3.4, -3.3, -1.0, -.6, 2.2, .8); caja(-.7, .7, -1.2, 3.2, -.6, 1.3, .8)
    for q in (-1, 1): caja(q * 2.4 - .9, q * 2.4 + .9, -1.6, 3.3, .3, 1.9, .55)

def plataforma(s):
    casco(s); f110.bulb(s, y0=-176.0, y1=-218.0, tip=-233.0, z=-8.5, r=6.0); proa(s); cyl = s.cylinder
    for sx in (-1, 1):
        for y in (-241, -198, -160):                        # bitas dobles junto a la amurada
            x = manga(y, cub(y)) - 4.0
            for dy in (-1.6, 1.6): cyl((sx * x, y + dy, cub(y) - .1), (sx * x, y + dy, cub(y) + 2), .8, 'dark', seg=6)
        for y in (112, 178): cyl((sx * 20, y, ZV), (sx * 20, y, ZV + 1.4), .9, 'dark', seg=6)
        cyl((sx * 4, -229, cub(-229) - .1), (sx * 4, -229, cub(-229) + 2.4), 1.8, 'super', seg=10)   # cabrestantes
        s.obox((sx * 15.5, -207.5, cub(-207.5) + 1.6), (1.7, 3.8, 1.8), 'super', inset=.25)           # casetas de ventilacion
    s.prism(-2.6, 2.6, -239.5, -234.5, cub(-237) - .2, cub(-237) + 3.0, 'super', inset=.25, inset_y=.25)
    ancla(s, (-8.7, -238.6, 14.4), (-.86, -.40, -.30), (0, .62, -.78), 1.1)                          # ancla de estribor, en su escoben
    for sx in (-1, 1):                                      # pescante del ancla de la roda, que nace en los dos costados
        q = lambda y, z: (sx * (manga(y, z) + .2), y, z); a, b = q(-247.6, 17.0), q(-250.4, 14.0); P = [a, (sx * .8, -255.6, 17.5), (sx * .8, -255.6, 15.2), b]
        s.face(P[:3], 'ancla', (0, -248, 16)); s.face([P[0], P[2], P[3]], 'ancla', (0, -248, 16)); s.face([a, P[1], (0, -254, 17.2)], 'ancla', (0, -250, 0)); s.face([b, P[2], (0, -252.5, 14.6)], 'ancla', (0, -250, 30))
    s.obox((0, -255.8, 16.3), (.7, 1.7, 1.5), 'ancla')                                                # ancla de la roda, en su pescante: cruz y dos uñas en forma de caja
    for sx in (-1, 1): s.obox((sx * 2.2, -256.0, 16.3), (1.4, 1.5, 1.4), 'ancla', yaw=sx * 12, inset=.12)
    y = -159.5
    while y <= -133.5:                                      # barandilla corta, solo hasta el puente
        for sx in (1, -1):
            e = lambda y: (sx * (punto(y, 2)[0] - .5), y, canto(y)); a = e(y); cyl(a, (a[0], a[1], a[2] + 3.4), .16, 'rail', seg=4)
            if y + 6.5 <= -133.4:
                b = e(y + 6.5)
                for q in (1.8, 3.4): cyl((a[0], a[1], a[2] + q), (b[0], b[1], b[2] + q), .12, 'rail', seg=4)
        y += 6.5

def canon(s,yg,zg,k=1.0):
    """Mk 45 de la foto: escudo alto y blanco, frente redondeado con ranura vertical oscura y tubo claro."""
    cyl=s.cylinder; cyl((0,yg+.3,zg-.5),(0,yg+.3,zg+.5),7.0,'dark',seg=18); cyl((0,yg+.3,zg+.5),(0,yg+.3,zg+1.5),5.4,'canon',seg=16)
    P=[(-6.0,1.5),(-6.5,4.2),(-6.2,6.6),(-5.0,8.9),(-2.9,10.6),(-.2,11.5),(4.4,12.1),(6.5,9.4),(7.0,4.8),(5.2,1.5)]   # perfil (y, z)
    cy,cz=.4,5.6; n=len(P)
    an=lambda x,e:[(x,yg+cy+(y-cy)*e,zg+(cz+(z-cz)*e if z>1.6 else z)) for y,z in P]
    for sx in(-1,1):
        A=[an(sx*x,e) for x,e in((1.4,1.0),(3.0,.98),(4.1,.92),(4.7,.80))]
        for a,b in zip(A,A[1:]):
            for i in range(n-1): s.face([a[i],a[i+1],b[i+1],b[i]],'canon',(0,yg+cy,zg+cz))
        s.face(A[-1],'canon',(0,yg+cy,zg+cz))
    a,b=an(-1.4,1.0),an(1.4,1.0)                            # franja central: cerrada abajo y por detras, abierta delante
    for i in(0,5,6,7,8): s.face([a[i],a[i+1],b[i+1],b[i]],'canon',(0,yg+cy,zg+cz))
    R=[(-2.6,4.2),(-2.4,8.0),(-.2,11.4)]                    # fondo de la ranura
    for p,q in zip(R,R[1:]): s.face([(-1.4,yg+p[0],zg+p[1]),(1.4,yg+p[0],zg+p[1]),(1.4,yg+q[0],zg+q[1]),(-1.4,yg+q[0],zg+q[1])],'rej',(0,yg+6,zg+5))
    s.face([(-1.4,yg-6.5,zg+4.2),(1.4,yg-6.5,zg+4.2),(1.4,yg-2.6,zg+4.2),(-1.4,yg-2.6,zg+4.2)],'rej',(0,yg-4,zg))
    for sx in(-1,1):                                        # paredes de la ranura
        for u in(((-6.5,4.2),(-6.2,6.6),(-2.4,8.0),(-2.6,4.2)),((-6.2,6.6),(-5.0,8.9),(-2.4,8.0)),((-5.0,8.9),(-2.9,10.6),(-2.4,8.0)),((-2.9,10.6),(-.2,11.4),(-2.4,8.0))):
            s.face([(sx*1.39,yg+y,zg+z) for y,z in u],'rej',(sx*5,yg-4,zg+7))
    z=zg+7.6; cyl((0,yg-2.6,z),(0,yg-6.6,z+.1),1.05,'canon',seg=10); cyl((0,yg-6.6,z+.1),(0,yg-9.2,z+.2),.72,'dark',seg=8)
    cyl((0,yg-9.2,z+.2),(0,yg-22.5,z+.5),.6,'canon',seg=8)

# ----------------------------------------------------------------------------- superestructura
def fuera(s, P, kind, c, chart=None): s.face([p for i, p in enumerate(P) if p != P[i - 1]], kind, c, chart=chart)
def esp(p): return (-p[0], p[1], p[2])
def lerp(a, b, t): return tuple(p + (q - p) * t for p, q in zip(a, b))

def bloque(s, bot, top, kinds, tk):
    """Pieza de caras planas entre dos poligonos con el mismo numero de puntos."""
    n = len(bot); c = tuple(sum(p[q] for p in bot + top) / (2 * n) for q in range(3))
    for i in range(n):
        j = (i + 1) % n; k = kinds[i] if isinstance(kinds, (list, tuple)) else kinds
        if k: s.face([bot[i], bot[j], top[j], top[i]], k, c)
    if tk: s.face(top, tk, c)

def baranda(s, P, h=3.2):
    for a in P: s.cylinder(a, (a[0], a[1], a[2] + h), .15, 'rail', seg=4)
    for a, b in zip(P, P[1:]):
        for q in (h * .52, h): s.cylinder((a[0], a[1], a[2] + q), (b[0], b[1], b[2] + q), .11, 'rail', seg=3)

def yh(z): return 92.6 - .181 * (z - ZV)                    # pared de popa del hangar
def yb(z): return -32.6 - .118 * (z - ZF)                   # pared de popa del bloque de proa, sobre el hueco de los botes
def ye(z): return 29.5 + .176 * (z - ZF)                    # pared de proa del hangar
ZT = 67.2                                                   # techo de la torre
def t1(z): return (6.4 + .125 * (ZT - z), -91.6 - .19 * (ZT - z), z)          # aristas de la torre (babor), de proa a popa
def t2(z): return (X(z), -77.4 - .1766 * (ZT - z), z)
def t3(z): return (X(z), -73.2 + .246 * (ZT - z), z)
def t4(z): return (4.8 + .139 * (ZT - z), -57.1 + .246 * (ZT - z), z)

def costado(s):
    """La plancha del costado: del canto del casco al techo del bloque, con la franja que sube por la torre."""
    ys = [y for y in YS if -127.5 <= y <= 92.1]
    for sx, k in ((1, 'lado_s'), (-1, 'lado_p')):
        p = lambda y, z: (sx * X(z), y, z); f = lambda P: s.face([q for i, q in enumerate(P) if q != P[i - 1]], 'lado', (0, sum(q[1] for q in P) / len(P), 25), chart=k)
        for i, (a, b) in enumerate(zip(ys, ys[1:])):
            ab, bb = (F(ZF) if i == 0 else a), (yh(ZF) if b == ys[-1] else b); f([p(a, canto(a)), p(b, canto(b)), p(bb, ZF), p(ab, ZF)])
            if b <= -32.6: f([p(ab, ZF), p(bb, ZF), p(yb(ZB) if b == -32.6 else b, ZB), p(F(ZB) if i == 0 else a, ZB)])
            elif a >= 29.5: f([p(ab, ZF), p(bb, ZF), p(yh(ZB) if b == ys[-1] else b, ZB), p(ye(ZB) if a == 29.5 else a, ZB)])
        zs = (ZB, 44, 56, ZT)
        for a, b in zip(zs, zs[1:]): f([(sx * t2(a)[0], *t2(a)[1:]), (sx * t3(a)[0], *t3(a)[1:]), (sx * t3(b)[0], *t3(b)[1:]), (sx * t2(b)[0], *t2(b)[1:])])

def tabique(s, yf, z0, z1, kind, dentro, x0=X):
    """Pared de banda a banda en el plano y = yf(z)."""
    s.face([(-x0(z0), yf(z0), z0), (x0(z0), yf(z0), z0), (X(z1), yf(z1), z1), (-X(z1), yf(z1), z1)], kind, (0, yf(z0) + dentro, (z0 + z1) / 2))

def suelo(s, y0, y1, z, kind='super_top'):
    s.face([(-X(z), y0, z), (X(z), y0, z), (X(z), y1, z), (-X(z), y1, z)], kind, (0, (y0 + y1) / 2, z - 20))

ZP = 37.4                                                   # antepecho del puente
def puente(s):
    c = (0, -110, 25); w = lambda z: X(z) if z >= 20.4 else X(20.4) - .1
    s.face([(-w(16.6), F(16.6), 16.6), (w(16.6), F(16.6), 16.6), (X(20.4), F(20.4), 20.4), (X(32.4), F(32.4), 32.4), (-X(32.4), F(32.4), 32.4), (-X(20.4), F(20.4), 20.4)], 'frontal', c); detalles_frontal(s)
    # antepecho corrido: por delante bajo las ventanas y por las dos bandas como aleron, volado sobre el costado
    fo = lambda z: 27.7 + .18 * (z - 32.4); L = [(F(ZP), ZP), (-111.5, ZP), (-109.5, 35.6), (-87.0, 35.4)]   # canto alto del aleron (y, z)
    s.face([(-fo(32.4), F(32.4), 32.4), (fo(32.4), F(32.4), 32.4), (fo(ZP), F(ZP), ZP), (-fo(ZP), F(ZP), ZP)], 'frontal', c)
    s.face([(-fo(ZP), F(ZP), ZP), (fo(ZP), F(ZP), ZP), (fo(ZP), F(ZP) + .8, ZP), (-fo(ZP), F(ZP) + .8, ZP)], 'super_top', (0, -110, 20))
    s.face([(-fo(ZP), F(ZP) + .8, ZP), (fo(ZP), F(ZP) + .8, ZP), (fo(32.4), F(ZP) + .8, 32.4), (-fo(32.4), F(ZP) + .8, 32.4)], 'super', (0, -130, 34))
    for sx in (1, -1):
        q = lambda x, y, z: (sx * x, y, z); pf = -84.0
        s.face([q(fo(32.4), F(32.4), 32.4)] + [q(fo(z), y, z) for y, z in L] + [q(fo(32.4), pf, 32.4)], 'lado', q(0, -105, 34), chart='alero_s' if sx > 0 else 'alero_p')
        s.face([q(fo(32.4), F(32.4), 32.4), q(fo(32.4), pf, 32.4), q(X(30.6), pf - .4, 30.6), q(X(30.6), F(30.6), 30.6)], 'super', q(20, -105, 36))     # bisel de debajo
        s.face([q(fo(32.4), F(32.4), 32.4), q(X(30.6), F(30.6), 30.6), q(X(32.4), F(32.4), 32.4)], 'frontal', q(20, -100, 32))
        s.face([q(fo(32.4), pf, 32.4), q(fo(35.4), -87.0, 35.4), q(fo(35.4) - .8, -87.0, 35.4), q(X(32.4) - 1, pf, 32.4)], 'super', q(26, -110, 33)); s.face([q(fo(32.4), pf, 32.4), q(X(30.6), pf - .4, 30.6), q(24, pf - .4, 30.6), q(24, pf, 32.4)], 'super', q(26, -110, 33))
        for (a, za), (b, zb) in zip(L, L[1:]):
            s.face([q(fo(za), a, za), q(fo(zb), b, zb), q(fo(zb) - .8, b, zb), q(fo(za) - .8, a, za)], 'super_top', q(27, (a + b) / 2, 20))
        s.face([q(fo(z) - .8, y, z) for y, z in L] + [q(fo(32.4) - .8, -87, 32.4), q(fo(32.4) - .8, F(ZP), 32.4)], 'super', q(60, -100, 34))
    s.face([(-fo(32.4), F(32.4), 32.4), (fo(32.4), F(32.4), 32.4), (fo(32.4), -84, 32.4), (-fo(32.4), -84, 32.4)], 'super_top', (0, -100, 10))
    # caseta: frente con las ventanas, chaflanes y costados metidos
    P = [(15.3, -124.4), (20.0, -121.9), (20.0, -113.2), (14.7, -107.6), (14.7, -92.5)]; pl = P + [(-x, y) for x, y in P[::-1]]
    K = ['bridge_front', 'bridge_front', 'super', 'super', 'super', 'super', 'super', 'bridge_front', 'bridge_front', 'bridge_front']
    bloque(s, [(x, y, ZP) for x, y in pl], [(x, y, 41.4) for x, y in pl], K, None); bloque(s, [(x, y, 32.4) for x, y in pl], [(x, y, ZP) for x, y in pl], ['super'] * 9 + [None], None)
    m = lambda e: [(x + (e if x > 0 else -e) * (.6 if abs(x) < 16 else 1), y - (e if y < -112 else 0)) for x, y in pl]     # visera
    bloque(s, [(x, y, 41.4) for x, y in pl], [(x, y, 41.7) for x, y in m(.7)], 'super', None); bloque(s, [(x, y, 41.7) for x, y in m(.7)], [(x, y, 42.4) for x, y in m(.6)], 'super', 'super_top')
    baranda(s, [(x, y, 42.4) for x, y in ((-14.3, -94), (-14.3, -100), (-14.3, -107), (-19.5, -113), (-19.5, -121.5), (-15, -124), (-7.5, -124), (0, -124), (7.5, -124), (15, -124), (19.5, -121.5), (19.5, -113), (14.3, -107), (14.3, -100), (14.3, -94))])
    # caseta alta del puente, con el radomo grande y la antena pequeña delante
    b = [(4.3, -112.8), (10.2, -95.5), (-10.2, -95.5), (-4.3, -112.8)]; t = [(4.1, -112.3), (9.3, -95), (-9.3, -95), (-4.1, -112.3)]
    bloque(s, [(x, y, 42.4) for x, y in b], [(x, y, 49.1) for x, y in t], 'super', 'super_top')
    s.cylinder((0, -102, 49.1), (0, -102, 53), 1.9, 'super', seg=10); radomo(s, (0, -102, 52.6), 4.25, 7.6)
    s.cylinder((0, -109.6, 49.1), (0, -109.6, 51.2), .5, 'herraje', seg=6); s.cylinder((0, -109.8, 51.7), (0, -111.2, 51.9), 1.6, 'radome', seg=12)
    for x in (-3.4, 4.2): s.cylinder((x, -123.6, 42.4), (x, -124.4, 74), .25, 'antenna', seg=4)

def radomo(s, c, r, h, seg=14):
    """Radomo de bola: estrecho abajo, mas ancho a media altura; c = centro de la base."""
    A = [(0, .72), (.22, .93), (.48, 1.0), (.70, .90), (.88, .62), (.97, .28)]
    R = [[(c[0] + r * e * math.cos(2 * math.pi * k / seg), c[1] + r * e * math.sin(2 * math.pi * k / seg), c[2] + h * q) for k in range(seg)] for q, e in A]; i = (c[0], c[1], c[2] + h * .5)
    for a, b in zip(R, R[1:]):
        for k in range(seg): j = (k + 1) % seg; s.face([a[k], a[j], b[j], b[k]], 'radome', i)
    s.face(R[-1], 'radome', i); s.face(R[0], 'radome', i)

def cupula(s, c, r, h, seg=12):
    """Cupula corriente: cilindro y media bola."""
    s.cylinder(c, (c[0], c[1], c[2] + h - r * .8), r, 'radome', seg=seg); b = c[2] + h - r * .8
    R = [[(c[0] + r * e * math.cos(2 * math.pi * k / seg), c[1] + r * e * math.sin(2 * math.pi * k / seg), b + r * .8 * q) for k in range(seg)] for q, e in ((0, 1), (.5, .87), (.87, .5))]
    for a, d in zip(R, R[1:]):
        for k in range(seg): j = (k + 1) % seg; s.face([a[k], a[j], d[j], d[k]], 'radome', (c[0], c[1], b))
    for k in range(seg): s.face([R[-1][k], R[-1][(k + 1) % seg], (c[0], c[1], b + r * .8)], 'radome', (c[0], c[1], b))

def torre(s):
    c = (0, -72, 45); zb = ZB
    for m, k in ((lambda p: p, 's'), (esp, 'p')):
        s.face([m(t1(zb)), m(t2(zb)), m(t2(ZT)), m(t1(ZT))], 'spy1', c); s.face([m(t3(zb)), m(t4(zb)), m(t4(ZT)), m(t3(ZT))], 'spy1', c)
    s.face([esp(t1(zb)), t1(zb), t1(ZT), esp(t1(ZT))], 'tower', c)
    s.face([f(ZT) for f in (t1, t2, t3, t4)] + [esp(f(ZT)) for f in (t4, t3, t2, t1)], 'super_top', c)
    # caseta alta de la torre: sigue la cara de proa
    A = [(6.2, -91.45), (8.7, -83.4), (8.7, -74.5), (-8.7, -74.5), (-8.7, -83.4), (-6.2, -91.45)]; B = [(5.6, -90.9), (8.4, -83.2), (8.4, -74.8), (-8.4, -74.8), (-8.4, -83.2), (-5.6, -90.9)]
    bloque(s, [(x, y, ZT - .1) for x, y in A], [(x, y, 73.4) for x, y in B], ['super'] * 5 + ['tower'], 'super_top')
    s.cylinder((0, -86.0, 73.4), (0, -86.0, 77.8), 1.6, 'super', seg=8); f110.dish(s, (0, -87.2, 80.2), (0, -.80, .60), 3.4, depth=1.2)
    baranda(s, [(x, y, 73.4) for x, y in ((-8, -76), (-8, -83), (-5.2, -90.4), (0, -90.4), (5.2, -90.4), (8, -83), (8, -76))])
    for sx in (-1, 1):
        a = lambda x, y, z: (sx * x, y, z)                  # repisa en cuña con su cupula, en la franja del costado
        T = [a(X(52) - .3, -81.0, 52), a(28.8, -79.4, 52), a(28.8, -71.6, 52), a(X(52) - .3, -70.0, 52)]; U = [a(X(48.6) - .2, -80.6, 48.6), a(X(48.6) - .2, -71.6, 48.6)]; k = a(26, -75, 51); z = lambda p: (p[0], p[1], 51.2)
        s.face(T, 'super_top', k); s.face([T[1], T[2], z(T[2]), z(T[1])], 'super', k); s.face([T[0], T[1], z(T[1]), U[0]], 'super', k); s.face([T[2], T[3], U[1], z(T[2])], 'super', k); s.face([z(T[1]), z(T[2]), U[1], U[0]], 'super', k)
        cupula(s, a(26.4, -75.3, 52), 2.5, 5.3)
        s.obox(a(16.6, -75.4, ZT + 3.0), (2.9, 2.9, 3.1), 'dark', yaw=sx * 45, inset=.12)                # equipos del techo de la torre
        s.obox(a(10.6, -68.4, ZT + 1.5), (1.4, 1.4, 1.6), 'super', inset=.3); s.cylinder(a(10.6, -68.4, ZT + 3), a(11.2, -68, ZT + 31), .22, 'antenna', seg=4)
        baranda(s, [a(*q, ZT) for q in ((7.6, -89.6), (13.5, -84.2), (20.6, -77.4), (20.4, -73.6), (13.5, -66.8), (6.4, -59.8))], 2.8)

def chimenea_proa(s):
    c = (0, -46, 45); L0 = (4.9, -35.8, 57.3); K0, K1 = (5.9, -36.8, 53.4), (7.8, -34.0, ZB)
    for m in (lambda p: p, esp):
        for P in ([t4(ZT), t4(54), K0, L0], [t4(54), t4(ZB), K1, K0]):
            for q in range(1, len(P) - 1): s.face([m(P[0]), m(P[q]), m(P[q + 1])], 'uptake', c, chart='chim_s' if m(L0)[0] > 0 else 'chim_p')
    for a, b in ((L0, K0), (K0, K1)): s.face([esp(a), a, b, esp(b)], 'super', c)
    # boca: hueco negro con dos travesaños
    A, B = t4(ZT), L0; e = lambda t, x, h: ((A[0] + (B[0] - A[0]) * t) * x, A[1] + (B[1] - A[1]) * t - .42 * h, A[2] + (B[2] - A[2]) * t - .91 * h)
    o = [e(0, -1, 0), e(0, 1, 0), e(1, 1, 0), e(1, -1, 0)]; i = [e(.03, -.88, 0), e(.03, .88, 0), e(.97, .88, 0), e(.97, -.88, 0)]; f = [e(.05, -.84, 3.2), e(.05, .84, 3.2), e(.95, .84, 3.2), e(.95, -.84, 3.2)]
    for k in range(4): j = (k + 1) % 4; s.face([o[k], o[j], i[j], i[k]], 'uptake', c); s.face([i[k], i[j], f[j], f[k]], 'funnel_top', ((0, -90, 62), (60, -46, 60), (0, 10, 55), (-60, -46, 60))[k])
    s.face(f, 'funnel_top', c)
    for t in (.36, .70): s.cylinder(e(t, -.86, .8), e(t, .86, .8), .35, 'rej', seg=5)

def detalles_frontal(s):
    """Plataformas plegables con tirantes, escala, cajas y taquillas del frontal, colocadas como en la foto (+X = babor)."""
    H = lambda z: 15.2 + .92 * z; yy = lambda z: F(H(z)); p = lambda x, z, o=.9: (x, yy(z) - o, H(z)); bar = lambda a, b, r=.34, k='herraje': s.cylinder(a, b, r, k, seg=5)
    box = lambda x, z, hx, hz, hy=.8, k='caja': s.obox((x, yy(z) - hy * .6, H(z)), (hx, hy, hz), k)
    for x0, x1, z0, z1 in ((-22.8, -14.0, 15.4, 19.6), (13.0, 22.4, 15.0, 19.2)): s.obox(((x0 + x1) / 2, yy(17.5) - .35, H((z0 + z1) / 2)), ((x1 - x0) / 2, .3, (z1 - z0) / 2), 'plat')
    bar(p(-23.2, 20.3, 1.5), p(-13.8, 20.1, 1.5), .42); bar(p(-22.6, 20.1, 1.5), p(-14, 15, .8)); bar(p(-22, 16.0, 1.2), p(-15.5, 16.0, 1.2))
    bar(p(-13.8, 20.1, 1.8), p(-1.8, 19.8, 1.5), .42); bar(p(-10.5, 19.9, 1.5), p(-1.9, 16.6, .8)); bar(p(-1.7, 20, .8), p(-1.7, 16.2, .8))
    bar(p(12.6, 19.6, 1.5), p(24.4, 19.3, 1.5), .42); bar(p(13, 14.2, .8), p(23.2, 19.0, 1.5)); bar(p(14.5, 15.0, 1.2), p(22.4, 15.0, 1.2)); bar(p(23.6, 19.3, 1.2), p(23.6, 15.8, 1.2))
    for x in (-14.9, -13.7): bar(p(x, 3, .6), p(x, 12.2, .6), .16)
    for q in range(8): bar(p(-14.9, 4 + q, .6), p(-13.7, 4 + q, .6), .12)
    for z in (7.2, 9.6): bar(p(-18.0, z, .5), p(-9.8, z, .5), .18)
    bar(p(-10.9, 3, .5), p(-10.9, 11.2, .5), .18)
    for x, z, hx, hz in ((-17.2, 10.6, .8, 1.2), (-12.6, 10.6, .7, 1.2), (-8.9, 10.4, 1.4, 1.6), (-3.6, 10.6, .9, .9), (2.6, 10.3, 1.0, 1.1), (6.2, 9.0, 1.4, 1.6), (17.9, 6.6, 1.2, .7)): box(x, z, hx, hz)
    for x, z, hx, hz in ((-2.1, 8.4, 1.3, 1.1), (15.2, 7.0, 1.2, 1.6), (13.4, 9.6, 1.6, .35)): box(x, z, hx, hz, .7, 'equipo')
    box(4.0, 7.0, .9, .5, .8, 'canon'); box(10.3, 8.2, .45, 1.3, .7, 'canon')
    for x in (-9.6, 5.4): s.obox((x, F(17) - 1.9, cub(-130) + 1.5), (2.3, 1.6, 1.6), 'caja')

def interp(T, z):
    for a, b in zip(T, T[1:]):
        if z <= b[0]: k = (z - a[0]) / (b[0] - a[0]); return tuple(p + (q - p) * k for p, q in zip(a[1:], b[1:]))
    return T[-1][1:]
PALO = [(ZT, -75.6, 3.4), (75, -74.3, 3.05), (87.7, -72.1, 2.75), (103.4, -69.9, 2.1), (112, -68.9, 1.75), (115.5, -68.3, 1.7), (130, -66.6, 1.25), (137, -66.3, .9)]   # (z, y del eje, radio)

def mastil(s):
    K = 'lattice'; cyl = s.cylinder; Y = lambda z: interp(PALO, z)[0]; an = lambda z, y, r: [(r * math.cos((k + .5) * math.pi / 4), y + r * math.sin((k + .5) * math.pi / 4), z) for k in range(8)]
    for a, b in zip(PALO, PALO[1:]): bloque(s, an(*a), an(*b), K, None)
    s.face(an(*PALO[-1]), K + '_top', (0, -66, 100))
    pata = lambda sx, z: (sx * (8.0 - 6.4 * (z - ZT) / 33.3), -65.2 - 2.6 * (z - ZT) / 33.3, z)
    for sx in (-1, 1): cyl(pata(sx, ZT - .2), pata(sx, 100.5), .85, K, seg=6)
    for z in (78, 89.5): cyl(pata(-1, z), pata(1, z), .5, K, seg=5); [cyl(pata(sx, z), (sx * 1.5, Y(z), z), .4, K, seg=4) for sx in (-1, 1)]
    # vergas, con sus tirantes y las antenas de los extremos
    for z, h, g in ((86.4, 18.7, .55), (101.7, 25.2, .95)):
        y = Y(z); s.obox((0, y - .4, z), (h, .9, g), K); s.obox((0, y - 3.4, z + .5), (3.9 if z < 90 else 4.4, 5.2, .35), K)
        for sx in (-1, 1):
            cyl((sx * 2.2, y, z - 8), (sx * h * .60, y - .4, z - .4), .55, K, seg=5); s.obox((sx * h * .60, y - .4, z - 1.9), (h * .34, .1, .1), K)
            for q in (.32, .6, .9): s.obox((sx * h * q, y - .4, z - 1.2), (.1, .1, .8), K)
        baranda(s, [(-3.8, y + 1, z + .85), (-3.8, y - 4, z + .85), (-3.8, y - 8.3, z + .85), (3.8, y - 8.3, z + .85), (3.8, y - 4, z + .85), (3.8, y + 1, z + .85)], 2.6)
    for sx in (-1, 1):
        cyl((sx * 17.4, Y(101.7) - .4, 102.3), (sx * 17.4, Y(101.7) - .4, 110.5), .5, K, seg=6); cyl((sx * 18.3, Y(86.4) - .4, 86), (sx * 18.3, Y(86.4) - .4, 82.4), .45, 'antenna', seg=5); cyl((sx * 18.3, Y(86.4) - .4, 86.8), (sx * 18.3, Y(86.4) - .4, 89), .2, 'antenna', seg=4)
    # plataforma del radomo, y radar de navegacion en la de arriba
    s.obox((0, -77.6, 94.2), (3.0, 4.9, .4), K); cyl((0, -80.8, 93.8), (0, Y(88) - 2, 88.5), .5, K, seg=5); cupula(s, (0, -79.8, 94.6), 2.7, 5.2)
    cyl((0, -78.4, 102.6), (0, -78.4, 106.4), 1.1, K, seg=8); s.obox((0, -78.7, 106.9), (.55, 4.3, .45), 'dark'); cyl((0, -80.6, 101.3), (0, Y(95) - 1.8, 95.6), .5, K, seg=5)
    # plataforma circular y brazos
    y = -70.2; cyl((0, y, 112.6), (0, y, 115.2), 5.9, K, seg=18); s.obox((0, y, 111), (7.6, .45, .45), K); s.obox((0, y - .3, 111), (.45, 7.0, .45), K)
    for a in range(8): cyl((1.4 * math.cos(a * math.pi / 4), y + 1.2 + 1.4 * math.sin(a * math.pi / 4), 107), (5.0 * math.cos(a * math.pi / 4), y + 5.0 * math.sin(a * math.pi / 4), 112.7), .3, K, seg=4)
    for sx in (-1, 1):
        cyl((sx * 7.5, y, 111.4), (sx * 7.5, y, 106.6), .25, 'antenna', seg=4)
        s.obox((sx * 3.8, -68.0, 119.9), (1.1, 1.3, 2.3), K); s.obox((sx * 2.0, -67.6, 119.9), (1.2, .4, .4), K); cyl((sx * 7.5, Y(123.6), 123), (sx * 7.5, Y(123.6), 126.4), .35, K, seg=5)
    s.obox((0, Y(123.6), 123.6), (7.7, .45, .45), K); cyl((3.4, Y(123.6), 124), (3.4, Y(123.6), 128), .3, 'antenna', seg=5)
    cyl((0, Y(117), 116.2), (0, Y(117), 117.6), 2.5, K, seg=10); cyl((0, Y(131), 129.6), (0, Y(131), 132.6), 1.7, K, seg=10); s.obox((0, -65.6, 135.6), (1.0, 2.6, .35), K)
    cupula(s, (0, -67.3, 136), 1.5, 4.8, 10); cyl((0, -64.5, 135.6), (0, -64.5, 149.4), .42, 'antenna', seg=5); cyl((0, -64.5, 149), (0, -64.5, 150.3), 2.2, 'antenna', seg=12); s.obox((0, -64.5, 142.4), (3.2, .18, .18), 'antenna'); s.obox((0, -64.5, 142.4), (.18, 3.2, .18), 'antenna')
    f110.flag(s, (0, -67, 100))

def botes(s):
    """Hueco de los botes: caseta central, lanzadores Harpoon cruzados, bote y pluma en cada banda."""
    cyl = s.cylinder; tabique(s, yb, ZF, ZB, 'super', -20); tabique(s, ye, ZF, ZB, 'super', 20); suelo(s, -32.6, 29.5, ZF); suelo(s, ye(ZB), yh(ZB), ZB); suelo(s, -85, yb(ZB), ZB)
    s.prism(-12, 12, -10, 30.5, ZF, ZB, 'super')
    for sx in (-1, 1):
        f110.launcher(s, (sx * 20.2, -22.0, 29.8), -sx * 90, -33, 14.0, 1.35, 3.1); s.obox((sx * 20.2, -22.0, 25.4), (3.4, 2.6, 2.1), 'dark', inset=.2)
        s.boat((sx * 21.3, 3.8, 26.3), 22.5, 6.4, 3.0)
        for y in (-3, 10): s.obox((sx * 21.3, y, 24.5), (2.4, .5, 1.3), 'dark')
        a = lambda x, y, z: (sx * x, y, z)
        cyl(a(22.8, 21.5, ZF), a(22.8, 21.5, 30.6), 1.2, 'herraje', seg=8); cyl(a(22.8, 22.5, 30.2), a(21.2, 5.4, 38.6), .75, 'herraje', seg=6); cyl(a(22.8, 21.5, 26.5), a(22.2, 14.5, 33.8), .4, 'herraje', seg=5); cyl(a(21.2, 5.4, 38.4), a(21.2, 5.4, 30), .12, 'rail', seg=4)
        s.obox(a(12.4, -45.5, ZB + 2.2), (1.7, 1.9, 2.3), 'caja'); s.obox(a(12.6, -37.2, ZB + 2.2), (1.7, 1.9, 2.3), 'caja'); s.obox(a(20.6, -36.0, ZB + 1.7), (3.2, 1.5, 1.8), 'super', inset=.15)
        baranda(s, [a(X(ZF) - .5, y, ZF) for y in (-15, -9, -3, 3, 9, 15)]); baranda(s, [a(X(ZB) - .5, y, ZB) for y in (-62, -55, -48, -41, -34.5)]); baranda(s, [a(X(ZB) - .6, y, ZB) for y in (76, 82, 88.5)])
    s.obox((0, -7.6, ZB + 1.8), (1.4, 1.4, 1.9), 'super', inset=.3); cyl((0, -7.6, 35.4), (0, -9.2, 67), .25, 'antenna', seg=4)

def hangar(s):
    """Chimenea de popa, torre del iluminador, techo del hangar y su pared de popa."""
    cyl = s.cylinder; R = ZB
    w = lambda z: X(z) if z >= 16.4 else manga(yh(z), z)
    s.face([(-w(ZV), yh(ZV), ZV), (w(ZV), yh(ZV), ZV), (X(16.4), yh(16.4), 16.4), (X(R), yh(R), R), (-X(R), yh(R), R), (-X(16.4), yh(16.4), 16.4)], 'popa_hangar', (0, 60, 25))
    b = [(-7.8, 4.3), (7.8, 4.3), (9.6, 32.8), (-9.6, 32.8)]; t = [(-5.7, 7.6), (5.7, 7.6), (7.1, 33.4), (-7.1, 33.4)]; q = [(-5.7, 7.6), (5.7, 7.6), (7.0, 36.4), (-7.0, 36.4)]
    bloque(s, [(x, y, R) for x, y in b], [(x, y, 44.0) for x, y in t], 'chimenea', None)
    bloque(s, [(x, y, 44.0) for x, y in t], [(x, y, 44.6) for x, y in q], 'chimenea', None); bloque(s, [(x, y, 44.6) for x, y in q], [(x, y, 45.8) for x, y in q], 'funnel_top', 'funnel_top')
    for x in (-3, 3):
        for y in (15, 26): cyl((x, y, 45.6), (x, y, 46.3), 2.4, 'dark', seg=12)
    bloque(s, [(x, y, R) for x, y in ((-7.9, 45.5), (7.9, 45.5), (7.9, 60.4), (-7.9, 60.4))], [(x, y, 43.8) for x, y in ((-6.2, 47.8), (6.2, 47.8), (6.2, 58.5), (-6.2, 58.5))], 'super', 'super_top')   # torre del iluminador
    cyl((0, 54.6, 43.8), (0, 54.6, 48.4), 1.6, 'super', seg=8); f110.dish(s, (0, 56.3, 50.3), (0, .80, .60), 3.6, depth=1.4)
    baranda(s, [(x, y, 43.8) for x, y in ((-5.8, 48.2), (-5.8, 58.1), (0, 58.1), (5.8, 58.1), (5.8, 48.2))])
    cyl((0, 48.4, 43.8), (0, 47.0, 53), .45, 'herraje', seg=6); cupula(s, (0, 46.9, 52.6), 1.2, 2.0, 8)
    cyl((-4.8, 80.9, R), (-4.8, 80.9, 36), 2.0, 'super', seg=10); radomo(s, (-4.8, 80.9, 35.2), 4.4, 8.0)
    cyl((4.6, 77.6, R), (4.6, 77.6, 36.4), .9, 'super', seg=8); cupula(s, (4.6, 77.6, 36.2), 2.2, 4.2); cyl((18.6, 75.8, R), (18.6, 75.8, 37.6), .8, 'super', seg=8); cupula(s, (18.6, 75.8, 37.4), 2.1, 4.2)
    s.prism(-1.7, 1.7, 68.3, 71.7, R, 41.4, 'super', inset=.55, inset_y=.55); cupula(s, (0, 70, 41.3), 1.1, 2.2, 8)
    for sx in (-1, 1):
        a = lambda x, y, z: (sx * x, y, z)
        cyl(a(5.3, 34.4, 45.8), a(5.3, 39.5, 76), .3, 'antenna', seg=4); cyl(a(4.8, 8.2, 45.8), a(7.4, 4.6, 55), .16, 'antenna', seg=4)
        s.prism(*sorted((sx * 23.2, sx * 26.0)), 33.4, 36.2, R - .1, 35.4, 'super', inset=.35, inset_y=.35); cyl(a(24.6, 34.8, 35.4), a(24.8, 34.6, 67.6), .25, 'antenna', seg=4)
        for k in range(4): cyl(a(23.7, 54.2 + k * 5.1, R + 1.7), a(23.7, 58.2 + k * 5.1, R + 1.7), 1.6, 'balsa', seg=8)     # balsas
        cyl(a(21.5, 70.5, R), a(21.5, 70.5, R + 3), .9, 'herraje', seg=6)
        e = lambda y: a(manga(y, ZV) - .4, y, ZV); baranda(s, [e(y) for y in (96, 104, 112, 120, 128, 136, 144, 152, 160, 168, 176, 183)])
    cyl((-21.5, 70.5, 34.4), (1.5, 87.6, 33.4), .6, 'herraje', seg=5); cyl((21.5, 70.5, 34.4), (22.6, 88, 33.8), .6, 'herraje', seg=5)                          # pluma plegada y su pareja
    baranda(s, [(x, yh(R) - .5, R) for x in (-25, -17, -8.5, 0, 8.5, 17, 25)]); w = manga(183, ZV) - .4; baranda(s, [(-w + k * w / 3, 183, ZV) for k in range(7)])

def build():
    s = sg.Ship()
    plataforma(s)
    canon(s, -182.5, cub(-182.5))                           # Mk 45 Mod 2
    s.prism(-12.5, 12.5, -165.3, -145.0, cub(-145) - .5, 20.6, "vls", inset=0.0, faces_kind={"top": "vls_top"})   # VLS de 48 celdas
    costado(s); puente(s); torre(s); chimenea_proa(s); mastil(s); botes(s); hangar(s)
    for f in s.faces:
        if f["kind"] == "bridge_front": f["esc"] = 2.0
        ys = [p[1] for p in f["pts"]]; xs = [p[0] for p in f["pts"]]     # cubiertas largas tumbadas en el atlas
        if f["chart"] in ("deck", "cub_proa") or (f["n"][2] > .8 and not f["chart"] and max(ys) - min(ys) > max(12, max(xs) - min(xs))): f["axes"] = ((0, -1, 0), (1, 0, 0))
    return s

def normales(verts, tope=.82):
    """Suaviza las normales del casco (caras vecinas a menos de unos 35 grados), para que no se vean los triangulos."""
    G = {}
    for v in verts:
        if v["pos"] in CASCO: G.setdefault(v["pos"], []).append(v)
    for L in G.values():
        N = [v["normal"] for v in L]
        for v, n in zip(L, N): m = [q for q in N if sg.dot(q, n) > tope]; v["normal"] = sg.norm(tuple(sum(q[i] for q in m) for i in range(3)))
    for L in AMURADA.values():
        n = sg.norm(tuple(sum(f["n"][i] for f in L if abs(f["n"][0]) > .6) for i in range(3)))
        for f in L: f["n"] = n

# ----------------------------------------------------------------------------- pintura
_base_extra = f110.make_extra(" ", " ", vls_grid=(8, 6), liso=True)     # el numeral y las marcas de la cubierta de vuelo se pintan aqui

class SinCubierta:
    """Lapiz que se salta el circulo y las lineas que make_extra pinta en la cubierta de vuelo (aqui van las de la F-100)."""
    def __init__(self, d): self.d = d
    def __getattr__(self, n):
        g = getattr(self.d, n)
        if n not in ("ellipse", "line"): return g
        return lambda *a, **k: None if (k.get("outline") or k.get("fill")) in ((226, 226, 222, 255), (200, 200, 196, 255)) else g(*a, **k)

BLANCO = (228, 228, 222, 255)
def raya(d, t, to_px, x0, y0, x1, y1, z, g=.42):
    """Linea blanca de cubierta entre dos puntos, de semiancho g."""
    l = math.hypot(x1 - x0, y1 - y0); nx, ny = -(y1 - y0) / l * g, (x1 - x0) / l * g
    d.polygon([to_px(t, (x, y, z)) for x, y in ((x0 + nx, y0 + ny), (x1 + nx, y1 + ny), (x1 - nx, y1 - ny), (x0 - nx, y0 - ny))], fill=BLANCO)

def lineas(d, charts, to_px):
    """Lineas blancas: delante del cañon, recuadro y linea discontinua de banda a banda; a popa, la cubierta de vuelo."""
    t = sg.chart(charts, 'cub_proa'); X0, Ya, Yb, Yc = 12.0, -192.5, -211.0, -201.8; L = .42
    for y in (Ya, Yb): raya(d, t, to_px, -X0 - L, y, X0 + L, y, 20)
    for x in (-X0, X0): raya(d, t, to_px, x, Yb, x, Ya, 20)
    w = manga(Yc, cub(Yc)) - 1.4; paso = 2 * w / 10
    for k in range(10): raya(d, t, to_px, -w + (k + .07) * paso, Yc, -w + (k + .93) * paso, Yc, 20)
    t = sg.chart(charts, 'deck'); r = lambda *a, g=.5: raya(d, t, to_px, *a, ZV, g)
    A, B, xa, xb = 104.5, 170.0, 23.8, 22.4
    r(-xa, A, xa, A); r(-xb, B, xb, B); r(0, 93.5, 0, B)
    for sx in (-1, 1): r(sx * xa, A, sx * xb, B); r(sx * 18.5, 126.6, sx * 23.4, 126.6)
    for y in (133.5, 148.0):                                # dos lineas de banda a banda, con las trincas marcadas a trazos
        r(-23, y, 23, y, g=.35)
        for k in range(12): r(-22 + k * 4, y + .9, -20 + k * 4, y + .9, g=.55)
    for k in range(36):
        a, b = 2 * math.pi * k / 36, 2 * math.pi * (k + 1.08) / 36; r(10.8 * math.cos(a), 135.5 + 10.8 * math.sin(a), 10.8 * math.cos(b), 135.5 + 10.8 * math.sin(b))

def pinta_popa(d, charts, density, to_px):
    OS = (30, 35, 40, 255)
    for c in charts:
        for f in c['faces']:
            k = f['kind']
            if k == 'popa_hangar':
                e = lambda x, z: to_px(c, (x, yh(ZV + z), ZV + z)); q = lambda x0, x1, z0, z1, fi, o=None: d.polygon([e(x0, z0), e(x1, z0), e(x1, z1), e(x0, z1)], fill=fi, outline=o)
                q(-2.5, 11.7, 0, 16.9, (122, 126, 126, 255), (66, 69, 71, 255))
                for i in range(1, 11): d.line([e(-2.5, i * 1.54), e(11.7, i * 1.54)], fill=(98, 102, 102, 255))
                for x in (-1.0, 1.4): q(x - .45, x + .45, 0, 17.8, (216, 217, 212, 255))
                for x in (-6.4, -9.2): q(x - .95, x + .95, 12.0, 14.6, OS)
                q(-23, -21.6, 13.2, 15, OS); q(-7.4, -5.2, .3, 6, (116, 119, 118, 255), (64, 67, 68, 255))
                for x in (-14.6, -18.2): q(x - 1.4, x + 1.4, 8.5, 15.2, (128, 131, 129, 255), (94, 98, 97, 255))
            elif k == 'chimenea' and abs(f['n'][0]) > .8 and min(p[2] for p in f['pts']) < 40:
                sx = 1 if f['n'][0] > 0 else -1; e = lambda y, z: to_px(c, (sx * 8.5, y, z))
                for y0, y1, z0, z1 in ((13.2, 17.8, 40, 42.8), (19, 23.6, 40, 42.8), (26.7, 28.8, 40.6, 42.8), (13.2, 17.8, 34, 36.9), (19, 23.6, 34, 36.9)):
                    d.polygon([e(y0, z0), e(y1, z0), e(y1, z1), e(y0, z1)], fill=(92, 96, 96, 255), outline=(70, 73, 74, 255))
        if c['key'] in ('lado_s', 'lado_p'):                # tres aberturas del costado, a popa del hangar
            sx = 1 if c['key'] == 'lado_s' else -1
            for y, w in ((77.4, .8), (79.7, .5), (81.8, .5)): d.polygon([to_px(c, (sx * X(z), y + o, z)) for o, z in ((-w, 26.4), (w, 26.4), (w, 28.2), (-w, 28.2))], fill=OS)

def radares(d, c, f, to_px):
    """SPY-1D: octogono liso algo tostado, de lados verticales largos, en lo alto de cada cara en diagonal de la torre."""
    proa = f["n"][1] < 0; sx = 1 if sum(p[0] for p in f["pts"]) > 0 else -1; A, B = ((t1, t2) if proa else (t4, t3)); z = 57.8
    a, b = [(sx * q(z)[0], *q(z)[1:]) for q in (A, B)]; R = sg.norm(sg.sub(b, a)); n = f["n"]; U = sg.cross(n, R); U = sg.mul(U, 1 if U[2] > 0 else -1); m = lerp(a, b, .465 if proa else .60)
    O = ((-1.8, 5.7), (1.8, 5.7), (5.8, 3.8), (5.8, -3.8), (1.8, -5.7), (-1.8, -5.7), (-5.8, -3.8), (-5.8, 3.8))
    pt = lambda p, e: to_px(c, tuple(m[i] + (p[0] + (e if p[0] > 0 else -e) * (1 if abs(p[0]) > 3 else .5)) * R[i] + (p[1] + (e if p[1] > 0 else -e)) * U[i] for i in range(3)))
    d.polygon([pt(p, .5) for p in O], fill=(104, 106, 104, 255)); d.polygon([pt(p, 0) for p in O], fill=(152, 146, 134, 255))

def ventanas(d, c, f, to_px, density):
    """Ventanas del puente, todas del mismo ancho."""
    q = [to_px(c, p) for p in f["pts"]]; x0, x1 = min(p[0] for p in q), max(p[0] for p in q); y0, y1 = min(p[1] for p in q), max(p[1] for p in q); w, h = x1 - x0, y1 - y0
    n = max(1, round(w / (3.9 * density * c["k"]))); paso = w * .96 / n; d.rectangle((x0 + w * .02, y0 + h * .10, x1 - w * .02, y0 + h * .86), fill=(128, 131, 129, 255))
    for i in range(n):
        a = x0 + w * .02 + i * paso; d.rectangle((a + paso * .10, y0 + h * .17, a + paso * .90, y0 + h * .80), fill=(26, 32, 38, 255))

GRIS = (178, 182, 182, 255)                                 # numerales, mismo criterio que en la F-111
def numeral(img, q):
    """«F101» alto y estrecho, como el del costado: trazo recto y ceros achaflanados. q = recuadro en la textura."""
    k = 8; w, h = int((q[2] - q[0]) * k), int((q[3] - q[1]) * k); t = Image.new("L", (w, h), 0); d = ImageDraw.Draw(t); u = w / 21.0; g = 1.25 * u; b = .13 * h
    P = lambda *a: d.polygon(a, fill=255)
    P((0, 0), (g, 0), (g, h), (0, h)); P((0, 0), (4.6 * u, 0), (4.6 * u, b), (0, b)); P((0, .43 * h), (3.9 * u, .43 * h), (3.9 * u, .43 * h + b), (0, .43 * h + b))
    for x in (7.6 * u, 18.9 * u): P((x, 0), (x + g, 0), (x + g, h), (x, h)); P((x, 0), (x, .30 * h), (x - 1.25 * u, .30 * h), (x - 1.25 * u, .15 * h))
    x0, x1, e = 11.0 * u, 15.7 * u, 1.3 * u
    P((x0 + e, 0), (x1 - e, 0), (x1, .11 * h), (x1, .89 * h), (x1 - e, h), (x0 + e, h), (x0, .89 * h), (x0, .11 * h))
    d.polygon([(x0 + g + .25 * u, b), (x1 - g - .25 * u, b), (x1 - g, .18 * h), (x1 - g, .82 * h), (x1 - g - .25 * u, h - b), (x0 + g + .25 * u, h - b), (x0 + g, .82 * h), (x0 + g, .18 * h)], fill=0)
    t = t.resize((max(1, round(w / k)), max(1, round(h / k))), Image.LANCZOS); img.paste(Image.new("RGBA", t.size, GRIS), (round(q[0]), round(q[1])), t)

def extra(img, d, charts, density, to_px0):
    def to_px(c, p):                                        # lo pintado en el espejo sigue su inclinacion
        if c["key"] == "transom": p = (p[0], popa(p[2]), p[2])
        return to_px0(c, p)
    _base_extra(img, SinCubierta(d), charts, density, to_px)
    # cubierta de proa mas oscura
    t = sg.chart(charts, "cub_proa"); m = Image.new("L", img.size, 0); md = ImageDraw.Draw(m)
    for f in t["faces"]: P = [to_px(t, p) for p in f["pts"]]; md.polygon(P, fill=255); md.line(P + P[:1], fill=255, width=3)
    img.paste(Image.composite(img.point(lambda v: int(v * 0.62)), img, m))
    for c in charts:
        for f in c["faces"]:
            k = f["kind"]
            if k == "spy1": radares(d, c, f, to_px)
            elif k == "bridge_front": ventanas(d, c, f, to_px, density)
            elif k == "plat" and f["n"][1] < -.8:           # rejilla suave de las plataformas plegadas
                xs = [p[0] for p in f["pts"]]; zs = [p[2] for p in f["pts"]]; y = f["pts"][0][1]; G = (106, 110, 109, 255)
                for q in range(1, 8): x = min(xs) + (max(xs) - min(xs)) * q / 8; d.line([to_px(c, (x, y, min(zs))), to_px(c, (x, y, max(zs)))], fill=G)
                for q in (1, 2): z = min(zs) + (max(zs) - min(zs)) * q / 3; d.line([to_px(c, (min(xs), y, z)), to_px(c, (max(xs), y, z))], fill=G)
        if c["key"] in ("chim_s", "chim_p"):                # rejillas de la chimenea de proa
            x = 7.0 if c["key"] == "chim_s" else -7.0
            for y0, y1, z0, z1 in ((-47.0, -41.8, 47.2, 51.4), (-47.6, -42.4, 41.9, 45.9)):
                d.polygon([to_px(c, (x, y, z)) for y, z in ((y0, z0), (y1, z0), (y1, z1), (y0, z1))], fill=(58, 60, 62, 255), outline=(40, 42, 44, 255))
        if c["key"] in ("hull_s", "hull_p"):                # marcas de calado, a proa y a popa
            for y in (-226, 170):
                for z in range(3, 12, 3): a, b = to_px(c, (0, y, z)); d.line((a - density, b, a + density, b), fill=(226, 226, 222, 255), width=max(1, int(density * .5)))
    for key, sx in (("hull_s", 1), ("hull_p", -1)):         # numeral del costado
        c = sg.chart(charts, key); P = [to_px(c, (sx * 27, y, z)) for y, z in ((-140.8, 13.1), (-119.8, 5.6))]; numeral(img, (min(p[0] for p in P), P[0][1], max(p[0] for p in P), P[1][1]))
    c = sg.chart(charts, "transom"); P = [to_px(c, (x, Y_STERN, z)) for x, z in ((8.6, 10.6), (-8.6, 5.0))]; numeral(img, (min(p[0] for p in P), P[0][1], max(p[0] for p in P), P[1][1]))
    lineas(d, charts, to_px); pinta_popa(d, charts, density, to_px)

COLOURS = {"launcher": (92, 96, 90), "launcher_top": (92, 96, 90), "boat": (168, 170, 166), "boat_top": (84, 86, 88), "dish": (196, 198, 196),
           "tower": sg.NAVY, "spy1": sg.NAVY, "uptake": sg.NAVY, "frontal": sg.NAVY, "popa_hangar": sg.NAVY, "chimenea": sg.NAVY,
           "lado": (151, 154, 151), "lattice": (150, 153, 150), "lattice_top": (150, 153, 150), "rail": (140, 143, 141), "balsa": (214, 216, 212),
           "amurada": (206, 208, 204), "amurada_top": (190, 193, 190), "ancla": (74, 78, 80), "ancla_top": (74, 78, 80),
           "canon": (228, 229, 226), "canon_top": (228, 229, 226), "rej": (70, 73, 75), "rej_top": (70, 73, 75),
           "herraje": (168, 171, 168), "herraje_top": (176, 179, 176), "caja": (150, 153, 151), "caja_top": (166, 169, 166),
           "plat": (122, 126, 125), "plat_top": (140, 143, 141), "equipo": (124, 127, 126), "equipo_top": (146, 149, 147)}
PLAIN = {"canon", "canon_top", "plat", "equipo", "caja"}    # piezas lisas, sin chapas ni chorretones
