"""F-75 Extremadura (clase Baleares), para tools/shipgen.py.

Unidades del modelo plantilla (Type 45, la misma de la F-110): unos 3,1 por metro, proa en -Y y flotacion en z = 0.
Medidas reales: 133,6 m de eslora, 14,3 m de manga y 4,7 m de calado. Casco de cubierta corrida con mucho arrufo y proa
muy lanzada (la de la clase Knox), superestructura continua desde el puente hasta el lanzador de popa y un solo
"mack" (chimenea y mastil en una pieza) con el radar 3D SPS-52.
Armas y sensores: cañon Mk42 de 127/54 a proa, lanzador ASROC de 8 celdas delante del puente, dos lanzadores
cuadruples de Harpoon, lanzador Mk22 de misiles Standard SM-1 a popa con sus dos directores SPG-51 y el director Mk68
del cañon sobre el puente.
Ronda 1: tamaño y proporcion, con barandillas, balsas, mastil de celosia, ventanas y marcas.
"""
import math, os
from PIL import Image, ImageDraw, ImageFont
import numpy as np
import shipgen as sg

NUMERAL = "F75"
K = 3.1                                   # unidades del modelo por metro
L, MANGA, CALADO = 133.6, 14.3, 4.7
Y_BOW = -247.0; Y_STERN = Y_BOW + L * K
HB = MANGA / 2 * K
Y = lambda s: Y_BOW + s * K               # s: metros desde la proa
Z = lambda h: h * K                       # h: metros sobre la flotacion

def francobordo(s):
    """Altura de la cubierta sobre la flotacion: proa alta (10 m) que baja con arrufo hasta 6 m en el centro y 5,9 m en popa."""
    if s < 48: return 6.1 + 4.0 * (1 - s / 48) ** 1.7
    return 6.1 - 0.2 * (s - 48) / (L - 48)
def deck(y): return Z(francobordo((y - Y_BOW) / K))

# alturas de la superestructura (m sobre la flotacion)
N01, N02, N03, PUENTE = 9.4, 12.2, 14.8, 18.0

def caja(s, s0, s1, b, h0, h1, kind="super", inset=0.0):
    """Bloque de la superestructura entre s0 y s1 (m), semimanga b (m), de h0 a h1 (m sobre la flotacion)."""
    s.prism(-b * K, b * K, Y(s0), Y(s1), Z(h0), Z(h1), kind, inset=inset)

def mk42(s, sg_, zg):
    """Cañon Mk42 de 127/54 como en tus fotos: anillo de base, torre de casco redondeado con la parte de atras en cupula,
    frente partido por una ranura vertical profunda entre dos mejillas redondeadas, cuna y manguito oscuros en la ranura,
    caña larga elevada, dos capuchas de punteria arriba (la de estribor mas alta, con visor), faja, escotillas y puerta."""
    y = Y(sg_); zd = francobordo(sg_)
    revolucion(s, [(zd - .3, 2.9, 2.9), (zd + .45, 2.9, 2.9), (zd + .45, 2.6, 2.6), (zd + .7, 2.6, 2.6)], y, "super", seg=18)
    revolucion(s, [(zd + .62, 2.45, 2.85), (zd + .78, 2.45, 2.85)], y + Z(.4), "dark", seg=24, n=2.4)          # junta oscura de giro
    z0 = zd + .7; yb = y + Z(.4)
    # cuerpo: casco redondeado (planta de esquinas redondas) que se cierra en cupula por arriba
    revolucion(s, [(z0, 2.2, 2.6), (z0 + 2.9, 2.25, 2.65), (z0 + 3.8, 2.05, 2.4), (z0 + 4.4, 1.55, 1.85), (z0 + 4.7, .8, 1.0)], yb, "gun", seg=24, n=2.4)
    revolucion(s, [(z0 + .55, 2.27, 2.67), (z0 + .75, 2.27, 2.67)], yb, "gun", seg=24, n=2.4)                  # faja
    # mejillas delanteras: dos medios cilindros a los lados de la ranura, la de babor mas baja
    for sx, alto in ((1, 4.5), (-1, 3.6)):
        xc = sx * 1.2
        s.cylinder((Z(xc), y - Z(1.9), Z(z0)), (Z(xc), y - Z(1.9), Z(z0 + alto - .55)), Z(1.0), "gun", seg=14)
        s.dome((Z(xc), y - Z(1.9), Z(z0 + alto - .55)), Z(1.0), "gun", seg=14, rings=3)
    # ranura central profunda, con la cuna y el manguito de la caña
    s.obox((0, y - Z(2.25), Z(z0 + 2.0)), (Z(.4), Z(.45), Z(1.9)), "black")
    s.obox((0, y - Z(2.75), Z(z0 + 1.45)), (Z(.48), Z(.4), Z(.6)), "dark")                                        # cuna
    e = math.radians(15); L0, L1 = 3.0, 9.9
    P = lambda d: (0, y - Z(d * math.cos(e)), Z(z0 + 1.45 + (d - 3.0) * math.sin(e)))
    s.cylinder(P(L0), P(4.0), Z(.34), "dark", seg=10)                                                            # manguito
    s.cylinder(P(4.0), P(L1), Z(.16), "barrel", seg=8)
    s.cylinder(P(L1 - .45), P(L1), Z(.2), "barrel", seg=8)                                                        # boca
    # capuchas de punteria: la de estribor alta y cuadrada con cupula y visor; la de babor baja y redonda
    s.obox((Z(1.2), y - Z(1.2), Z(z0 + 4.35)), (Z(.6), Z(.7), Z(.5)), "gun")
    s.dome((Z(1.2), y - Z(1.2), Z(z0 + 4.85)), Z(.6), "gun", seg=10, rings=3)
    s.obox((Z(1.2), y - Z(1.92), Z(z0 + 4.8)), (Z(.42), Z(.04), Z(.16)), "black")                               # visor
    s.dome((-Z(1.2), y - Z(.9), Z(z0 + 3.9)), Z(.6), "gun", seg=10, rings=3)
    s.obox((-Z(1.2), y - Z(1.45), Z(z0 + 4.05)), (Z(.3), Z(.04), Z(.12)), "black")
    # escotillas en el techo, respiraderos y registros oscuros en los costados, puerta trasera y asideros
    for x, yy in ((-.6, .9), (.6, 1.5)): s.obox((Z(x), yb + Z(yy), Z(z0 + 4.35)), (Z(.35), Z(.35), Z(.05)), "dark", pitch=-20)
    for sx in (-1, 1):
        for zz in (1.6, 2.7): s.obox((sx * Z(2.25), yb + Z(1.0), Z(z0 + zz)), (Z(.06), Z(.18), Z(.18)), "black")
        s.obox((sx * Z(2.2), yb + Z(1.8), Z(z0 + 1.2)), (Z(.06), Z(.45), Z(.35)), "dark")
    s.obox((0, yb + Z(2.65), Z(z0 + 1.1)), (Z(.7), Z(.06), Z(1.0)), "door")
    for sx in (-1, 1): s.cylinder((sx * Z(.9), yb + Z(2.7), Z(z0 + .4)), (sx * Z(.9), yb + Z(2.7), Z(z0 + 2.0)), Z(.04), "rail", seg=3)

def asroc(s, sa, za):
    """Lanzador ASROC Mk16 delante del puente, como en tus fotos: caseta de recarga con rejillas, puertas y paneles;
    base de giro oscura y ancha; caja de dos mitades con 8 puertas cuadradas a proa (4 x 2), cada una con su agujero,
    juntas oscuras entre puertas, costados con paneles y bisagras, techo con registros."""
    y = Y(sa); zd = francobordo(sa)
    # caseta de recarga
    s.prism(-Z(2.9), Z(2.9), y - Z(2.3), Y(45.0), Z(zd - .2), Z(zd + 1.9), "super")
    for x in (-1.75, 1.75):                                                                                     # rejillas oscuras del frente
        s.obox((Z(x), y - Z(2.34), Z(zd + .85)), (Z(.4), Z(.05), Z(.75)), "black")
        for k in range(4): s.obox((Z(x), y - Z(2.4), Z(zd + .3 + k * .35)), (Z(.37), Z(.03), Z(.04)), "tower2")
    s.obox((0, y - Z(2.34), Z(zd + .8)), (Z(.5), Z(.05), Z(.8)), "door")                                        # puerta
    for x in (-.95, .95): s.obox((Z(x), y - Z(2.34), Z(zd + 1.35)), (Z(.25), Z(.04), Z(.25)), "tower2")        # cajetines
    for sx in (-1, 1):
        s.obox((sx * Z(2.92), y + Z(.6), Z(zd + .8)), (Z(.06), Z(.5), Z(.8)), "door")
        s.obox((sx * Z(2.92), y + Z(2.6), Z(zd + 1.2)), (Z(.06), Z(.4), Z(.28)), "black")
        for v in (-1.4, 1.8, 4.2): s.obox((sx * Z(2.92), y + Z(v), Z(zd + .85)), (Z(.03), Z(.03), Z(1.0)), "tower2")   # juntas
    zp = zd + 1.9
    # base de giro: repisa oscura mas ancha que la caja, y anillo
    revolucion(s, [(zp, 1.6, 1.6), (zp + .35, 1.6, 1.6)], y + Z(.2), "dark", seg=16)
    s.prism(-Z(2.65), Z(2.65), y - Z(2.55), y + Z(2.5), Z(zp + .35), Z(zp + .6), "black")
    # caja del lanzador: dos mitades, elevada A grados (la boca de las celdas mira arriba, como al disparar)
    z1 = zp + .6; H = 2.8; A = 15.0; a = math.radians(A)
    yc, zc0, oy, oz = 1.0, z1 + 1.3, -.95, .45                                                                  # eje de elevacion (m), mas bajo y a popa
    def T(x, dy, dz):                                                                                           # gira (dy, dz) del centro de la caja alrededor del eje
        dy, dz = dy + oy, dz + oz
        return (Z(x), y + Z(yc + dy * math.cos(a) + dz * math.sin(a)), Z(zc0 + dz * math.cos(a) - dy * math.sin(a)))
    def caja_(x, dy, dz, hx, hy, hz, kind): s.obox(T(x, dy, dz), (Z(hx), Z(hy), Z(hz)), kind, pitch=-A)
    for sx in (-1, 1): caja_(sx * 1.2, 0, 0, 1.15, 2.25, H / 2, "asroc")
    caja_(0, 0, 0, .06, 2.24, H / 2 - .02, "black")                                                             # junta entre mitades
    # frente: placa oscura y 8 puertas con su agujero y bisagra
    caja_(0, -2.27, 0, 2.3, .03, H / 2 - .05, "black")
    for c in range(4):
        xc = -1.73 + c * 1.12 + (.08 if c > 1 else -.08)
        for r in range(2):
            dz = -H / 2 + .74 + r * 1.32
            caja_(xc, -2.32, dz, .5, .05, .6, "asroc")
            s.cylinder(T(xc, -2.4, dz + .12), T(xc, -2.33, dz + .12), Z(.09), "black", seg=6)
            caja_(xc + .44, -2.38, dz, .04, .03, .14, "dark")
    # costados: dos paneles grandes con juntas, cierres y asas
    for sx in (-1, 1):
        for v in (-1.1, 1.2):
            caja_(sx * 2.37, v, 0, .03, 1.05, H / 2 - .12, "asroc")
            caja_(sx * 2.4, v - .9, 0, .03, .06, .25, "dark")
        caja_(sx * 2.4, 0, 0, .02, .05, H / 2 - .1, "black")
        s.cylinder(T(sx * 2.45, 1.6, H / 2 - .4), T(sx * 2.45, 2.0, H / 2 - .4), Z(.04), "rail", seg=3)
    # techo y trasera
    for sx in (-1, 1):
        for v in (-1.2, .8): caja_(sx * 1.2, v, H / 2 + .03, .6, .6, .03, "asroc")
    caja_(0, 1.9, H / 2 + .08, 1.8, .12, .08, "dark")
    for sx in (-1, 1): caja_(sx * 1.0, 2.3, -H / 2 + .9, .4, .08, .35, "tower2")
    # cuna: dos brazos laterales con los munones del eje, y el cilindro de elevacion bajo la caja
    for sx in (-1, 1):
        s.obox((sx * Z(2.55), y + Z(yc), Z((zp + .6 + zc0) / 2)), (Z(.12), Z(.35), Z((zc0 - zp - .6) / 2 + .1)), "tower2")   # brazos grises, mas cortos
        s.cylinder((sx * Z(2.4), y + Z(yc), Z(zc0)), (sx * Z(2.72), y + Z(yc), Z(zc0)), Z(.32), "tower2", seg=10)
    s.cylinder((0, y + Z(1.2), Z(zp + .6)), T(0, -.8, -H / 2), Z(.18), "dark", seg=8)

def harpoon(s, sh, zh, sx):
    """Lanzador cuadruple de Harpoon como en tus fotos: cuatro tubos redondos de 4,6 m en dos filas, con la boca hacia
    proa y arriba (unos 28 grados), sobre un soporte alto, algo abiertos hacia la banda; soporte en A y aros de sujecion."""
    e, g = math.radians(28), math.radians(sx * 12)
    d = (math.sin(g), -math.cos(g) * math.cos(e), math.sin(e))                                                   # eje del tubo (hacia proa y arriba)
    c0 = (sx * Z(1.3), Y(sh), zh + Z(2.9))
    for a in (-.33, .33):
        for b in (-.33, .33):
            o = (c0[0] + Z(a) * math.cos(g), c0[1] + Z(a) * math.sin(g), c0[2] + Z(b))
            s.cylinder((o[0] - Z(2.3) * d[0], o[1] - Z(2.3) * d[1], o[2] - Z(2.3) * d[2]), (o[0] + Z(2.3) * d[0], o[1] + Z(2.3) * d[1], o[2] + Z(2.3) * d[2]), Z(.34), "launcher", seg=4)
    for f in (-1.5, 1.2):                                                                                           # aros y patas del soporte
        q = (c0[0] + Z(f) * d[0], c0[1] + Z(f) * d[1], c0[2] + Z(f) * d[2])
        s.obox(q, (Z(.82), Z(.12), Z(.82)), "launcher", yaw=math.degrees(g), pitch=-28)
        s.cylinder((q[0], q[1], q[2] - Z(.6)), (q[0], q[1], zh), Z(.1), "launcher", seg=3)

def casetas_popa(s):
    """Lo que hay encima del bloque que va de la torre a popa (02 de 76 a 92 m, 03 de 76 a 86 m y plataforma 02 de
    92 a 104 m), segun tus fotos de popa en 3/4, en la mar y de Malaga: barandillas en los bordes, escalas entre
    niveles, lanzadores de señuelos de seis tubos junto a la torre, respiraderos, escotillas, taquillas y balsas."""
    # barandillas: techo 03, techo 02 (por fuera del 03) y plataforma 02 de popa
    for sx in (-1, 1):
        baranda(s, [(sx * Z(3.6), Y(76.3), Z(N03)), (sx * Z(3.6), Y(85.8), Z(N03))], .9, 2.0)
        baranda(s, [(sx * Z(4.8), Y(76.6), Z(N02)), (sx * Z(4.8), Y(91.8), Z(N02))], 1.0, 2.0)
        baranda(s, [(sx * Z(2.8), Y(92.2), Z(N02)), (sx * Z(2.8), Y(103.8), Z(N02))], 1.0, 2.0)
    baranda(s, [(-Z(3.6), Y(85.8), Z(N03)), (Z(3.6), Y(85.8), Z(N03))], .9, 2.0)
    baranda(s, [(-Z(2.8), Y(103.8), Z(N02)), (-Z(.8), Y(103.8), Z(N02))], 1.0, 2.0); baranda(s, [(Z(.8), Y(103.8), Z(N02)), (Z(2.8), Y(103.8), Z(N02))], 1.0, 2.0)
    # escalas: del 01 al 02 (mamparo de popa de la plataforma), del 02 al 03 y del pasillo del 02 a la plataforma
    def escala(x, v0, z0, v1, z1):
        for dx in (-.35, .35): s.cylinder((Z(x + dx), Y(v0), Z(z0)), (Z(x + dx), Y(v1), Z(z1)), Z(.04), "rail", seg=3)
        for f in range(1, int((z1 - z0) / .3)):
            q = f * .3 / (z1 - z0); yy, zz = Y(v0 + (v1 - v0) * q), Z(z0 + (z1 - z0) * q)
            s.cylinder((Z(x - .35), yy, zz), (Z(x + .35), yy, zz), Z(.025), "rail", seg=3)
    escala(0.0, 105.4, N01, 104.05, N02)
    escala(2.4, 87.4, N02, 86.05, N03)
    # lanzadores de señuelos de seis tubos junto a la torre (tambores con las bocas oscuras en tu foto de popa en 3/4)
    for sx in (-1, 1):
        for v in (78.5,):
            xs, yy = sx * Z(4.1), Y(v)
            s.obox((xs, yy, Z(N02 + .35)), (Z(.45), Z(.45), Z(.35)), "launcher")
            for a in range(4):
                cx, cy = (a % 2 - .5) * .3, (a // 2 - .5) * .3
                p0 = (xs + Z(cx), yy + Z(cy), Z(N02 + .7)); p1 = (p0[0] + sx * Z(.35), p0[1], p0[2] + Z(.75))
                s.cylinder(p0, p1, Z(.1), "dark", seg=3)                                                    # tubos (oscuros, como las bocas en la foto)
    # respiraderos, escotillas y taquillas en el techo 02 y en la plataforma de popa
    for sx in (-1, 1):
        for v in (88.0, 90.6):
            s.obox((sx * Z(3.7), Y(v), Z(N02 + .35)), (Z(.4), Z(.6), Z(.35)), "tower2")                          # respiradero de caja
            s.obox((sx * Z(4.12), Y(v), Z(N02 + .35)), (Z(.02), Z(.45), Z(.22)), "black")                         # rejilla
        s.cylinder((sx * Z(2.2), Y(99.0), Z(N02)), (sx * Z(2.2), Y(99.0), Z(N02 + .6)), Z(.16), "tower2", seg=5)   # seta
        s.cylinder((sx * Z(2.2), Y(99.0), Z(N02 + .6)), (sx * Z(2.2), Y(99.0), Z(N02 + .75)), Z(.32), "tower2", seg=6)
        s.obox((sx * Z(2.1), Y(102.6), Z(N02 + .45)), (Z(.4), Z(.55), Z(.45)), "tower2")                         # taquilla
        s.cylinder((sx * Z(4.2), Y(82.5) - Z(.75), Z(N02 + .45)), (sx * Z(4.2), Y(82.5) + Z(.75), Z(N02 + .45)), Z(.42), "raft", seg=6)   # balsa
    for v, x in ((81.0, 0.0), (89.6, -1.2), (97.8, 0.0)):
        s.obox((Z(x), Y(v), Z(N02 + .04) if v > 86 else Z(N03 + .04)), (Z(.45), Z(.45), Z(.04)), "dark")          # escotillas

def costados_casetas(s):
    """Fase 5: las caras grandes que quedaban lisas en los costados de las casetas de popa de la torre (02 de 76 a 92 m,
    03 de 76 a 86 m y plataforma de 92 a 104 m). En tus fotos de Malaga y Venecia tienen puertas, ventanillos cuadrados,
    rejillas y una caja de manguera."""
    for sx in (-1, 1):
        x2, x3, xp = sx * Z(5.0 + .03), sx * Z(3.8 + .03), sx * Z(3.0 + .03)
        for v in (78.6, 89.2): s.obox((x2, Y(v), Z(N01 + .95)), (Z(.05), Z(.45), Z(.95)), "door")                 # puertas del 02
        for v in (80.8, 82.4, 84.0): s.obox((x2, Y(v), Z(N01 + 1.85)), (Z(.04), Z(.22), Z(.22)), "black")        # ventanillos del 02
        s.obox((x2, Y(86.8), Z(N01 + 1.5)), (Z(.04), Z(.35), Z(.25)), "black")                                    # rejilla
        s.obox((x2, Y(91.0), Z(N01 + 1.2)), (Z(.08), Z(.3), Z(.4)), "flag")                                       # caja de manguera
        for v in (79.2, 81.2): s.obox((x3, Y(v), Z(N02 + 1.6)), (Z(.04), Z(.22), Z(.22)), "black")               # ventanillos del 03
        s.obox((x3, Y(84.6), Z(N02 + .95)), (Z(.05), Z(.42), Z(.95)), "door")                                     # puerta del 03
        s.obox((xp, Y(95.2), Z(N01 + .95)), (Z(.05), Z(.42), Z(.95)), "door")                                     # puerta de la plataforma
        for v in (97.6, 99.2): s.obox((xp, Y(v), Z(N01 + 1.85)), (Z(.04), Z(.22), Z(.22)), "black")
        s.obox((xp, Y(101.8), Z(N01 + 1.5)), (Z(.04), Z(.35), Z(.25)), "black")

def techo_popa(s):
    """Techo 01 de la caseta de popa (de 104 a 124 m) alrededor del Mk22, como en tus fotos de Malaga, en la mar y desde
    atras: taquillas a proa del lanzador, respiraderos de seta, escotilla y caja de equipos a popa."""
    z = Z(N01)
    for sx in (-1, 1):
        s.obox((sx * Z(1.5), Y(113.8), z + Z(.55)), (Z(.55), Z(.4), Z(.55)), "tower2")                              # taquillas
        s.cylinder((sx * Z(1.4), Y(109.5), z), (sx * Z(1.4), Y(109.5), z + Z(.6)), Z(.15), "tower2", seg=5)          # setas
        s.cylinder((sx * Z(1.4), Y(109.5), z + Z(.6)), (sx * Z(1.4), Y(109.5), z + Z(.75)), Z(.32), "tower2", seg=6)
    s.obox((0, Y(107.0), z + Z(.04)), (Z(.5), Z(.5), Z(.04)), "dark")                                                 # escotilla
    s.obox((0, Y(122.4), z + Z(.45)), (Z(.9), Z(.4), Z(.45)), "tower2", inset=0)                                      # caja de equipos

def mk22(s, sl, zl):
    """Lanzador Mk22 de un brazo (Standard SM-1) al final de la caseta de popa, en posicion de carga como en tus fotos:
    pañol redondo elevado con su tapa de carga de dos hojas, base giratoria con faldon y pernos, pedestal con las dos
    mejillas de los muñones, cilindro de elevacion, brazo con carril, zapata delantera y retén trasero, cable umbilical
    y el misil colgado debajo, con aletas largas, aletas de cola, anillo y ojiva azul."""
    y = Y(sl)
    s.cylinder((0, y, zl), (0, y, zl + Z(.5)), Z(2.1), "super", seg=12)                                           # pañol redondo elevado
    s.cylinder((0, y, zl + Z(.5)), (0, y, zl + Z(.56)), Z(2.2), "super", seg=12)                                  # reborde
    for h in (-1, 1):                                                                                               # tapa de carga de dos hojas, a proa
        s.obox((Z(h * .42), y - Z(1.35), zl + Z(.6)), (Z(.38), Z(.5), Z(.04)), "launcher")
    s.obox((0, y - Z(1.35), zl + Z(.57)), (Z(.03), Z(.52), Z(.03)), "black")                                       # junta entre hojas
    zb = zl + Z(.56)
    s.cylinder((0, y, zb), (0, y, zb + Z(.18)), Z(1.55), "launcher", seg=12)                                       # faldon de la base giratoria
    s.cylinder((0, y, zb + Z(.18)), (0, y, zb + Z(.5)), Z(1.3), "launcher", seg=12)                                # base giratoria
    for k in range(4):                                                                                              # pernos del faldon
        a = 2 * math.pi * (k + .5) / 4; s.obox((Z(1.45) * math.cos(a), y + Z(1.45) * math.sin(a), zb + Z(.22)), (Z(.06), Z(.06), Z(.05)), "dark")
    s.obox((0, y + Z(.15), zb + Z(.95)), (Z(.7), Z(.75), Z(.45)), "launcher")                                       # caja del pedestal
    s.cylinder((0, y + Z(.15), zb + Z(1.4)), (0, y + Z(.15), zb + Z(1.6)), Z(.6), "launcher", seg=10)
    for sx in (-1, 1):                                                                                              # mejillas grandes de los muñones (tu foto en la mar)
        s.obox((sx * Z(.68), y, zb + Z(1.35)), (Z(.07), Z(.72), Z(.95)), "launcher")                              # placa alta
        s.cylinder((sx * Z(.42), y, zb + Z(1.95)), (sx * Z(.68), y, zb + Z(1.95)), Z(.26), "dark", seg=8)          # tapa del muñon
    e = math.radians(75); d = (0, -math.cos(e), math.sin(e)); n = (0, math.sin(e), math.cos(e))              # brazo casi vertical, como en tus fotos
    P = lambda a, b, x=0.0: (Z(x), y + Z(a * d[1] + b * n[1]), zb + Z(1.95 + a * d[2] + b * n[2]))
    s.obox(P(.6, .1), (Z(.3), Z(1.9), Z(.22)), "launcher", pitch=-75)                                             # brazo (signo de obox al reves que P)
    s.obox(P(.6, -.16), (Z(.14), Z(1.95), Z(.05)), "dark", pitch=-75)                                              # carril bajo el brazo
    s.obox(P(2.35, -.2), (Z(.22), Z(.15), Z(.14)), "launcher", pitch=-75)                                          # zapata delantera
    s.obox(P(-1.15, -.2), (Z(.24), Z(.18), Z(.18)), "launcher", pitch=-75)                                         # reten trasero
    s.obox(P(-1.0, .2), (Z(.38), Z(.45), Z(.32)), "launcher", pitch=-75)                                           # contrapeso
    s.cylinder((0, y + Z(.75), zb + Z(.9)), P(.7, .25), Z(.09), "dark", seg=5)                                      # cilindro de elevacion
    s.cylinder(P(-1.6, -.42), P(2.9, -.42), Z(.17), "missile", seg=6)                                              # SM-1
    s.cylinder(P(1.6, -.42), P(1.72, -.42), Z(.18), "dark", seg=6)                                                 # anillo
    s.cylinder(P(2.9, -.42), P(3.3, -.42), Z(.09), "badge", seg=6)                                                 # ojiva azul
    for a in (45, 135, 225, 315):
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        for p0, p1, r in ((-.6, 1.4, .3), (-1.6, -1.05, .42)):                                                     # aletas largas y de cola
            q0, q1 = P(p0, -.42 + sa * .17, ca * .17), P(p1, -.42 + sa * (.17 + r * .4), ca * (.17 + r))
            s.face([q0, P(p1, -.42 + sa * .17, ca * .17), q1], "missile", P(p0, -.42 - sa, -ca))

def popa(s):
    """Alcazar y espejo, como en tus fotos de popa: gateras redondas del espejo, barandilla del espejo, bitas, cabirones,
    guias de amarre en la regala, escotillas, taquillas y armarios del mamparo de popa, puertas del costado alto,
    pluma de carga, aros salvavidas, farol de alcance y luces de popa."""
    zd = lambda v: deck(Y(v))
    for sx in (-1, 1):
        x = sx * Z(4.7)                                                                                           # gateras del espejo
        s.cylinder((x, Y_STERN - Z(.35), Z(2.9)), (x, Y_STERN + Z(.04), Z(2.9)), Z(.5), "black", seg=8)
        s.cylinder((x, Y_STERN - Z(.05), Z(2.9)), (x, Y_STERN + Z(.06), Z(2.9)), Z(.62), "super", seg=8)
        for v in (126.0, 130.4):                                                                                  # bitas dobles
            xb = sx * Z(semimanga(v) - 1.1)
            for dy in (-.45, .45): s.cylinder((xb, Y(v + dy), zd(v)), (xb, Y(v + dy), zd(v) + Z(.6)), Z(.22), "dark", seg=6)
            s.obox((xb, Y(v), zd(v) + Z(.08)), (Z(.3), Z(.75), Z(.08)), "dark")
        for v in (125.0, 128.4, 132.6):                                                                           # guias de amarre en la regala
            xg = sx * Z(semimanga(v) - .25)
            for dy in (-.25, .25): s.obox((xg, Y(v + dy), zd(v) + Z(.35)), (Z(.12), Z(.08), Z(.35)), "dark")
        s.cylinder((sx * Z(2.6), Y(128.2), zd(128.2)), (sx * Z(2.6), Y(128.2), zd(128.2) + Z(.3)), Z(.6), "dark", seg=8)   # cabirones
        s.cylinder((sx * Z(2.6), Y(128.2), zd(128.2) + Z(.3)), (sx * Z(2.6), Y(128.2), zd(128.2) + Z(.95)), Z(.38), "launcher", seg=8)
        s.cylinder((sx * Z(2.6), Y(128.2), zd(128.2) + Z(.95)), (sx * Z(2.6), Y(128.2), zd(128.2) + Z(1.05)), Z(.48), "launcher", seg=8)
        s.obox((sx * Z(3.4), Y(S1 + .45), zd(S1 + .5) + Z(.7)), (Z(.6), Z(.35), Z(.7)), "flag")                  # armarios rojos del mamparo
        s.obox((sx * Z(1.9), Y(S1 + .3), zd(S1 + .5) + Z(1.2)), (Z(.45), Z(.25), Z(.5)), "tower2")               # taquillas
        s.obox((sx * Z(1.2), Y(S1 + .05), Z(N01 - .9)), (Z(.35), Z(.04), Z(.3)), "black")                          # rejillas
        for v in (110.0, 119.5): s.obox((sx * Z(semimanga(v) - METE + .03), Y(v), Z(N01 - 1.9)), (Z(.05), Z(.45), Z(1.0)), "door")   # puertas del costado
        xa = sx * Z(semimanga(129.6) - .3)                                                                        # aros salvavidas en la barandilla
        s.cylinder((xa, Y(129.6), zd(129.6) + Z(.55)), (xa + sx * Z(.08), Y(129.6), zd(129.6) + Z(.55)), Z(.35), "ring", seg=6)
    for v in (126.4,): s.obox((0, Y(v), zd(v) + Z(.03)), (Z(.6), Z(.6), Z(.04)), "dark")                          # escotilla
    s.obox((0, Y(131.4), zd(131.4) + Z(.4)), (Z(.85), Z(.7), Z(.4)), "launcher")                                  # caseta baja del sonar remolcado (aproximada)
    s.obox((0, Y(131.4), zd(131.4) + Z(.82)), (Z(.6), Z(.5), Z(.04)), "dark")
    baranda(s, [(-Z(semimanga(L) - .3), Y(L - .35), zd(L)), (Z(semimanga(L) - .3), Y(L - .35), zd(L))], 1.0)       # barandilla del espejo
    s.obox((0, Y_STERN - Z(.06), Z(5.2)), (Z(.15), Z(.05), Z(.15)), "dish")                                       # luz de popa
    # pluma de carga en la 01, a popa de estribor
    xp, vp = -Z(4.2), 121.5
    s.cylinder((xp, Y(vp), Z(N01)), (xp, Y(vp), Z(N01 + 2.6)), Z(.18), "tower2", seg=6)
    s.cylinder((xp, Y(vp), Z(N01 + 1.0)), (xp + Z(1.2), Y(vp - 5.0), Z(N01 + 4.4)), Z(.1), "tower2", seg=5)

def plato(s, c, r, mira=-1):
    """Director de tiro con antena de plato (SPG-51 o Mk68) que mira a proa (mira = -1) o a popa."""
    x, y, z = c
    s.cylinder((x, y, z - Z(1.2)), (x, y, z), Z(.7), "super", seg=8)
    s.obox((x, y, z + Z(.5)), (Z(.8), Z(.8), Z(.5)), "super")
    n = 10; R = [(x + r * math.cos(2 * math.pi * k / n), y + mira * Z(.9), z + Z(1.2) + r * math.sin(2 * math.pi * k / n)) for k in range(n)]
    for k in range(n): s.face([R[k], R[(k + 1) % n], (x, y + mira * Z(1.5), z + Z(1.2))], "dish", (x, y - mira * Z(2), z + Z(1.2)))

def interp(perfil, z):
    """Semiejes (m) del perfil de revolucion a la altura z (m)."""
    for (z0, a0, b0), (z1, a1, b1) in zip(perfil, perfil[1:]):
        if z0 <= z <= z1 and z1 > z0: f = (z - z0) / (z1 - z0); return a0 + (a1 - a0) * f, b0 + (b1 - b0) * f
    return perfil[-1][1], perfil[-1][2]

def revolucion(s, perfil, yc, kind, seg=20, n=2.0):
    """Cuerpo vertical de planta eliptica (n = 2) o de rectangulo con esquinas redondeadas (n > 2):
    perfil = [(z, semieje x, semieje y), ...] en metros, de abajo arriba; con tapa."""
    sp = lambda c: math.copysign(abs(c) ** (2 / n), c)
    ring = lambda z, a, b: [(Z(a) * sp(math.cos(2 * math.pi * (k + .5) / seg)), yc + Z(b) * sp(math.sin(2 * math.pi * (k + .5) / seg)), Z(z)) for k in range(seg)]
    R = [ring(*p) for p in perfil]
    for (z0, _, _), (z1, _, _), r0, r1 in zip(perfil, perfil[1:], R, R[1:]):
        c = (0, yc, Z((z0 + z1) / 2))
        for k in range(seg):
            q = [r0[k], r0[(k + 1) % seg], r1[(k + 1) % seg], r1[k]]
            if math.dist(q[0], q[3]) > 1e-6 or math.dist(q[1], q[2]) > 1e-6: s.face(q, kind, c)
    top = R[-1]; zt = perfil[-1][0]; ct = (0, yc, Z(zt))
    for k in range(seg): s.face([top[k], top[(k + 1) % seg], ct], kind, (0, yc, Z(zt) - Z(1)))

def mack(s):
    """Torre central (mack) como en las fotos: tronco redondo, bloque alto de esquinas achaflanadas con puertas y escala,
    remate negro con la verga grande, celosia negra con plataforma y barandilla, radar SPS-52 inclinado y mastelero."""
    yc = Y(70.0)
    oval = lambda a, b, n=16: [(Z(a) * math.cos(2 * math.pi * k / n), yc + Z(b) * math.sin(2 * math.pi * k / n)) for k in range(n)]
    ocho = lambda a, b, c: [(Z(x), yc + Z(y)) for x, y in ((a - c, -b), (a, -b + c), (a, b - c), (a - c, b), (-a + c, b), (-a, b - c), (-a, -b + c), (-a + c, -b))]
    # tronco de la torre: mas estrecho, casi recto (se estrecha un poco hacia arriba); nace de la caseta que lo rodea
    perfil = [(N02 + .9, 2.6, 2.8), (15.5, 2.35, 2.55), (19.1, 2.05, 2.25)]                                  # conico: se estrecha hacia arriba (tus fotos de cerca)
    R = lambda z: interp(perfil, z)[0]
    revolucion(s, perfil, yc, "tower", seg=16)
    for k in range(6):                                                                                          # nervios verticales
        a = 2 * math.pi * (k + .5) / 6; f = lambda z: interp(perfil, z)
        s.cylinder((Z(f(N02 + 1)[0] + .05) * math.cos(a), yc + Z(f(N02 + 1)[1] + .05) * math.sin(a), Z(N02 + 1)),
                   (Z(f(19.0)[0] + .05) * math.cos(a), yc + Z(f(19.0)[1] + .05) * math.sin(a), Z(19)), Z(.06), "tower", seg=3)
    for sx in (-1, 1):                                                                                          # puertas, ventanillos, rejillas y escala del tronco
        s.obox((sx * Z(R(N02 + 2.0) + .02), yc + Z(.3), Z(N02 + 2.0)), (Z(.08), Z(.45), Z(.95)), "door")
        for dy in (-1.1, -.7, -.3): s.obox((sx * Z(R(15.0) - .02), yc + Z(dy), Z(15.0)), (Z(.07), Z(.13), Z(.55)), "black")   # tres ventanillos altos (tus fotos de Malaga y de frente)
        xe = sx * Z(R(16.6) - .05); s.cylinder((xe, yc - Z(1.5), Z(16.6)), (xe + sx * Z(.6), yc - Z(1.5), Z(16.6)), Z(.14), "dish", seg=5)   # tubo blanco con codo
        s.cylinder((xe + sx * Z(.6), yc - Z(1.5), Z(16.6)), (xe + sx * Z(.6), yc - Z(1.5), Z(16.0)), Z(.14), "dish", seg=5)
        for f in range(int((18.9 - N02 - 1.2) / .6)):
            z = N02 + 1.2 + f * .6; r = Z(.22) + Z(interp(perfil, z)[0])
            s.cylinder((sx * r, yc - Z(1.4), Z(z)), (sx * r, yc - Z(.9), Z(z)), Z(.03), "rail", seg=3)
        for dy in (-1.4, -.9): s.cylinder((sx * Z(R(N02 + 1.0) + .22), yc + Z(dy), Z(N02 + 1.0)), (sx * Z(R(19.1) + .22), yc + Z(dy), Z(19.1)), Z(.035), "rail", seg=3)
    # bloque alto: rectangulo con esquinas redondeadas, mas ancho que el tronco; reborde estrecho abajo, sin barandilla
    revolucion(s, [(18.9, 2.1, 2.3), (19.3, 3.9, 4.0), (19.5, 4.05, 4.15), (19.65, 3.85, 3.95)], yc, "tower2", seg=20, n=3.2)
    revolucion(s, [(19.6, 3.85, 3.95), (23.0, 3.85, 3.95)], yc, "tower2", seg=20, n=3.2)
    # pasillo plano en la base del bloque, medio metro mas ancho, con cartelas en diagonal debajo (sin barandilla, como en tus fotos)
    revolucion(s, [(19.42, 3.9, 4.0), (19.44, 4.5, 4.6), (19.56, 4.5, 4.6)], yc, "tower2", seg=12, n=3.2)
    for k in range(8):
        a = 2 * math.pi * (k + .5) / 8; ca, sa = math.cos(a), math.sin(a)
        s.cylinder((Z(R(18.2)) * ca, yc + Z(R(18.2) + .2) * sa, Z(18.2)), (Z(4.3) * ca, yc + Z(4.4) * sa, Z(19.42)), Z(.06), "tower2", seg=3)
    for x in (-2.4, -1.2, 0, 1.2, 2.4):                                                                         # paneles verticales de proa y popa
        for sy in (-1, 1): s.obox((Z(x), yc + sy * Z(3.97), Z(21.3)), (Z(.06), Z(.06), Z(1.7)), "tower2")
    for sx in (-1, 1):
        for y in (-2.0, 0.6, 2.2): s.obox((sx * Z(3.87), yc + Z(y), Z(21.3)), (Z(.06), Z(.06), Z(1.7)), "tower2")
        s.obox((sx * Z(3.9), yc - Z(.7), Z(20.43)), (Z(.07), Z(.45), Z(.95)), "door")
        s.obox((sx * Z(4.15), yc + Z(1.5), Z(22.02)), (Z(.3), Z(.5), Z(.6)), "tower2")                      # cajas de equipos
        s.obox((sx * Z(4.1), yc - Z(2.6), Z(22.32)), (Z(.25), Z(.35), Z(.4)), "tower2")
        s.cylinder((sx * Z(4.3), yc - Z(1.8), Z(22.55)), (sx * Z(4.3), yc - Z(1.8), Z(22.85)), Z(.16), "dish", seg=6)
    for dx in (-.3, .3): s.cylinder((Z(dx), yc - Z(4.1), Z(19.68)), (Z(dx), yc - Z(4.1), Z(23)), Z(.04), "rail", seg=3)
    for f in range(5): s.cylinder((-Z(.3), yc - Z(4.1), Z(19.85 + f * .6)), (Z(.3), yc - Z(4.1), Z(19.85 + f * .6)), Z(.03), "rail", seg=3)
    # remate del bloque (tus fotos de cerca del mastil): el bloque sigue gris hasta arriba, con una banda de hollin;
    # los humos salen por dos campanas negras grandes a babor y estribor, inclinadas hacia fuera
    revolucion(s, [(23.0, 3.85, 3.95), (23.3, 3.85, 3.95)], yc, "black", seg=20, n=3.2)
    for sx in (-1, 1):
        s.obox((sx * Z(3.8), yc + Z(.4), Z(24.0)), (Z(1.6), Z(1.15), Z(.7)), "black", yaw=90, pitch=sx * 45)   # campana de humos
        for dy in (-1.2, 1.2): s.obox((sx * Z(3.98), yc + Z(dy), Z(19.95)), (Z(.1), Z(.32), Z(.3)), "dark")      # tomas de aire bajo el bloque
    # barandilla ligera en el pasillo de la base del bloque (se ve en tu foto de la Baleares)
    baranda(s, [(Z(4.45) * math.cos(2 * math.pi * k / 8), yc + Z(4.55) * math.sin(2 * math.pi * k / 8), Z(19.56)) for k in range(9)], .9, 2.5)
    # celosia negra pesada de cuatro patas desde el techo del bloque (23,3 m) hasta la plataforma del radar (28,2 m),
    # con dos pisos de riostras en aspa
    pat = lambda f, sx, sy: (sx * Z(2.1 - .55 * f), yc + Z(.4) + sy * Z(2.1 - .5 * f), Z(23.3 + 5.5 * f))          # estrecha, como en tus fotos de cerca
    for sx in (-1, 1):
        for sy in (-1, 1): s.cylinder(pat(0, sx, sy), pat(1, sx, sy), Z(.15), "black", seg=4)
    for f0, f1 in ((0, .5), (.5, 1)):
        for a_, b_ in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))):
            s.cylinder(pat(f0, *a_), pat(f1, *b_), Z(.06), "black", seg=3); s.cylinder(pat(f0, *b_), pat(f1, *a_), Z(.06), "black", seg=3)
    # brazo largo hacia proa: sale de la celosia a media altura (unos 25,9 m), cae un poco hacia proa hasta unos 8 m
    # de la torre y acaba en gancho; tirante desde arriba y puntal desde abajo (tus fotos de cerca)
    yb0, yb1 = yc - Z(1.6), yc - Z(8.3)
    s.cylinder((0, yb0, Z(25.9)), (0, yb1, Z(24.7)), Z(.14), "black", seg=4)
    s.cylinder((0, yb1, Z(24.7)), (0, yb1, Z(24.1)), Z(.07), "black", seg=4)
    s.cylinder((0, yc - Z(1.2), Z(28.2)), (0, yc - Z(6.0), Z(25.05)), Z(.06), "black", seg=3)                         # tirante
    s.cylinder((0, yc - Z(1.8), Z(23.35)), (0, yc - Z(4.4), Z(25.5)), Z(.08), "black", seg=3)                         # puntal
    s.cylinder((0, yc + Z(2.6), Z(23.6)), (0, yc + Z(6.8), Z(23.4)), Z(.1), "black", seg=4)                           # brazo de popa, mas bajo
    s.cylinder((0, yc + Z(6.8), Z(23.4)), (0, yc + Z(6.8), Z(22.9)), Z(.06), "black", seg=3)
    s.prism(-Z(3.0), Z(3.0), yc + Z(2.0), yc + Z(2.3), Z(25.7), Z(25.9), "black")                          # verga corta de popa
    # cables de las antenas de HF (plano lateral y maqueta): abanico desde el gancho del brazo de proa hasta la popa del
    # techo del puente, y desde la verga corta y el brazo de popa hasta la plataforma del palo de celosia (88,6 m)
    gancho = (0, yb1, Z(24.1))
    for x in (-4.6, -2.4, 2.4, 4.6):
        s.cylinder(gancho, (Z(x), Y(54.3), Z(PUENTE + .95)), Z(.035), "black", seg=3)
    for x in (-1, 1):
        s.cylinder((x * Z(2.9), yc + Z(2.15), Z(25.8)), (x * Z(1.2), Y(88.6) - Z(1.25), Z(N02 + 6.5 + .9)), Z(.035), "black", seg=3)
        s.cylinder((0, yc + Z(6.8), Z(23.0)), (x * Z(1.2), Y(88.6) - Z(1.25), Z(N02 + 6.5 + .9)), Z(.035), "black", seg=3)
    # plataforma rectangular bajo el radar, con barandilla, rejilla y cajas de equipos
    zp = 28.8
    s.prism(-Z(2.4), Z(2.4), yc - Z(2.0), yc + Z(2.9), Z(zp - .15), Z(zp), "black")
    baranda(s, [(Z(x), yc + Z(y), Z(zp)) for x, y in ((-2.3, -1.9), (2.3, -1.9), (2.3, 2.8), (-2.3, 2.8), (-2.3, -1.9))], .9, 1.8)
    for x, y in ((-1.7, 2.2), (1.7, 2.2), (1.7, -1.3)):
        s.obox((Z(x), yc + Z(y), Z(zp + .4)), (Z(.3), Z(.3), Z(.4)), "tower2")
    s.cylinder((-Z(2.3), yc - Z(1.7), Z(zp)), (-Z(2.3), yc - Z(1.7), Z(zp + 2.0)), Z(.04), "black", seg=3)           # anemometro de babor
    s.cylinder((-Z(2.8), yc - Z(1.7), Z(zp + 2.0)), (-Z(1.8), yc - Z(1.7), Z(zp + 2.0)), Z(.04), "black", seg=3)
    # radar de superficie SPS-10 en su balcon a proa de la celosia: rejilla curva clara de unos 3 m
    s.prism(-Z(1.3), Z(1.3), yc - Z(2.9), yc - Z(1.6), Z(26.75), Z(26.9), "black")
    for k, g in enumerate((-22, 0, 22)):
        s.obox((Z((k - 1) * 1.0), yc - Z(2.7) - Z(abs(k - 1) * .2), Z(27.5)), (Z(.52), Z(.06), Z(.3)), "rail", yaw=g)
    s.cylinder((0, yc - Z(2.3), Z(26.9)), (0, yc - Z(2.5), Z(27.3)), Z(.08), "black", seg=4)
    for sx in (-1, 1):
        s.cylinder((sx * Z(1.9), yc + Z(1.6), Z(zp)), (sx * Z(1.9), yc + Z(1.6), Z(zp + .75)), Z(.22), "tower2", seg=6)
    # SPS-52: antena plana grande inclinada hacia atras, con marco, pedestal y bocina (de unos 30,5 a 34,5 m)
    s.cylinder((0, yc + Z(.6), Z(29.00)), (0, yc + Z(.6), Z(29.90)), Z(.5), "black", seg=8)
    s.obox((0, yc + Z(.6), Z(30.10)), (Z(.8), Z(.8), Z(.25)), "black")
    s.obox((0, yc + Z(1), Z(32.20)), (Z(3.1), Z(.5), Z(2.2)), "rad3d", pitch=-22, inset=0.06)
    s.obox((0, yc + Z(.48), Z(32.00)), (Z(3.25), Z(.12), Z(2.35)), "black", pitch=-22)
    s.cylinder((0, yc + Z(.4), Z(30.30)), (0, yc - Z(1.2), Z(30.90)), Z(.12), "black", seg=4)
    s.obox((0, yc - Z(1.3), Z(31.00)), (Z(.45), Z(.3), Z(.3)), "black")
    # mastelero detras del radar hasta unos 40,6 m, con dos vergas pequeñas, caja de guerra electronica y luz de tope
    s.cylinder((0, yc + Z(2.3), Z(29.00)), (0, yc + Z(2.3), Z(40.60)), Z(.13), "black", seg=6)
    s.cylinder((0, yc + Z(2.3), Z(35.10)), (0, yc + Z(1.6), Z(29.20)), Z(.06), "black", seg=3)
    s.cylinder((-Z(1.6), yc + Z(2.3), Z(35.80)), (Z(1.6), yc + Z(2.3), Z(35.80)), Z(.07), "black", seg=4)
    s.cylinder((-Z(.9), yc + Z(2.3), Z(36.80)), (Z(.9), yc + Z(2.3), Z(36.80)), Z(.05), "black", seg=4)
    s.obox((0, yc + Z(2.3), Z(38.20)), (Z(.35), Z(.35), Z(.35)), "black")                                             # caja de tope
    s.cylinder((0, yc + Z(2.3), Z(40.20)), (0, yc + Z(2.3), Z(40.70)), Z(.45), "black", seg=8)                        # cupula negra de tope (tu foto de la Baleares)
    s.dome((0, yc + Z(2.3), Z(40.70)), Z(.45), "black", seg=8, rings=2)

S0, S1, HUECO, METE, S2 = 44.0, 124.0, (80.5, 91.0), 1.3, 96.0    # HUECO: botes justo a popa de la torre (tu plano de costado y la maqueta); S2: empieza la caseta metida con pasillo; METE: la caseta de popa va 1,3 m adentro, con pasillo; S1: llega a 9,6 m del espejo (tus fotos de popa en 3/4 y desde atras)                  # casco alto (caseta de costado a costado) y hueco de los botes

def casco_alto(s):
    """Costado alto: de 44 a 114,6 m el costado del casco sube sin escalon hasta la cubierta 01 (en el mismo dibujo de
    textura que el casco), como en las fotos; a proa queda el castillo y a popa el alcazar. Entre 87,4 y 100 m se abre el
    hueco de los botes: el costado baja a la cubierta principal, la pared del fondo queda 2 m adentro y la cubierta 01
    sigue por encima como techo. Mamparos de proa, del hueco y de popa, cubierta 01, portillos, puertas y escalas."""
    def tramo(a, b, mete=0.0):
        vs = [v for v in EST if a < v < b]; vs = [a] + vs + [b]; W = lambda w: semimanga(w) - mete
        for sx, k in ((1, "hull_s"), (-1, "hull_p")):
            for u, v in zip(vs, vs[1:]):
                P = [(sx * Z(W(w)), Y(w), z) for w, z in ((u, deck(Y(u))), (v, deck(Y(v))), (v, Z(N01)), (u, Z(N01)))]
                if mete: s.face(P, "super", (0, (Y(u) + Y(v)) / 2, Z(N01 - 1)))
                else: s.face(P, k, (0, (Y(u) + Y(v)) / 2, Z(N01 - 1)), chart=k)
        for u, v in zip(vs, vs[1:]):
            s.face([(Z(W(u)), Y(u), Z(N01)), (Z(W(v)), Y(v), Z(N01)), (-Z(W(v)), Y(v), Z(N01)), (-Z(W(u)), Y(u), Z(N01))],
                   "cub01", (0, (Y(u) + Y(v)) / 2, -100), chart="cub01")
        for w, d in ((a, -1), (b, 1)):                                                                       # mamparos
            P = [(Z(W(w)), Y(w), deck(Y(w))), (Z(W(w)), Y(w), Z(N01)), (-Z(W(w)), Y(w), Z(N01)), (-Z(W(w)), Y(w), deck(Y(w)))]
            s.face(P, "super", (0, Y(w) - d * 20, Z(N01 - 1)))
    tramo(S0, HUECO[0]); tramo(HUECO[1], S2); tramo(S2, S1, METE)
    # hueco de los botes: pared del fondo metida 2 m, techo de la 01 por encima y vigas de los pescantes
    a, b = HUECO
    for sx in (1, -1):
        x = sx * Z(semimanga(a) - 2.0)
        s.face([(x, Y(a), deck(Y(a))), (x, Y(b), deck(Y(b))), (x, Y(b), Z(N01 - .3)), (x, Y(a), Z(N01 - .3))], "pocket", (0, Y((a + b) / 2), Z(8)))
    s.prism(-Z(semimanga(a)), Z(semimanga(a)), Y(a), Y(b), Z(N01 - .3), Z(N01), "super", faces_kind={"top": "cub01"})
    for sx in (1, -1):
        for v in (a + .3, b - .3): s.cylinder((sx * Z(semimanga(v) - .15), Y(v), deck(Y(v))), (sx * Z(semimanga(v) - .15), Y(v), Z(N01 - .3)), Z(.15), "super", seg=6)
    for sx in (-1, 1):
        for v in [63.0, 64.5] + list(range(103, 122, 3)):                                                          # portillos (en la parte corrida solo los dos de tu foto en la mar)
            x = sx * Z(semimanga(v) - (METE if v > S2 else 0))
            s.cylinder((x - sx * Z(.1), Y(v), Z(N01 - 1.3)), (x + sx * Z(.06), Y(v), Z(N01 - 1.3)), Z(.2), "black", seg=8)
        for v in (66.0, 105.0):                                                                                    # puertas
            s.obox((sx * Z(semimanga(v) - (METE if v > S2 else 0) + .03), Y(v), Z(N01 - 1.9)), (Z(.05), Z(.45), Z(1.0)), "door")
        # escala del alcazar a la 01 en el mamparo de popa
        xe = sx * Z(5.0)
        for d in (-.35, .35):
            s.cylinder((xe + Z(d), Y(S1 + 2.4), deck(Y(S1 + 2.4))), (xe + Z(d), Y(S1 + .05), Z(N01)), Z(.04), "rail", seg=3)
        for k in range(1, 9):
            f = k / 9; yy = Y(S1 + 2.4) + (Y(S1 + .05) - Y(S1 + 2.4)) * f; zz = deck(Y(S1 + 2.4)) + (Z(N01) - deck(Y(S1 + 2.4))) * f
            s.cylinder((xe - Z(.35), yy, zz), (xe + Z(.35), yy, zz), Z(.03), "rail", seg=3)
    s.obox((0, Y(S1) + Z(.03), Z(N01 - 1.9)), (Z(.5), Z(.05), Z(1.0)), "door")                                  # puerta de popa

def puente(s):
    """Puente y estructura de detras, como en tu foto de costado (Malaga): torre del puente alta y de caras rectas
    (44,5 a 54,6 m, techo a 18 m) con la fila de ventanas arriba, visera, alerones cerrados y puertas; en el techo,
    barandilla, director Mk68 con su cupula sobre bastidor, radar de navegacion, palo con verga y antena de cuadro;
    detras, caseta 02 mas estrecha (54,6 a 61,6 m) con el escudo, ventanillos y pasillo con barandilla en la 01,
    y la cupula de comunicaciones sobre su pedestal (63,4 m)."""
    y0, y1, b = Y(44.5), Y(54.6), Z(5.0)
    s.prism(-b, b, y0, y1, Z(N01 - .1), Z(PUENTE), "bridge", faces_kind={"front": "bridge_front", "left": "bridge_side", "right": "bridge_side"})
    s.prism(-b - Z(.12), b + Z(.12), y0 - Z(.12), y1, Z(PUENTE - 1.7), Z(PUENTE - 1.55), "super")                  # visera sobre las ventanas
    s.prism(-b - Z(.08), b + Z(.08), y0 - Z(.08), y1 + Z(.08), Z(PUENTE - .15), Z(PUENTE + .05), "super")           # remate del techo
    for sx in (-1, 1):
        # saliente del costado, como en tus fotos de frente y de proa: bloque macizo sin ventanas que empieza justo
        # bajo la fila de ventanas y baja unos 2 m; por detras sigue la terraza con su amurada a la misma altura
        lo, hi = sorted((sx * b, sx * Z(6.4)))
        s.prism(lo, hi, Y(44.8), Y(46.6), Z(PUENTE - 4.7), Z(PUENTE - 2.6), "super")
        s.prism(lo - Z(.06), hi + Z(.06), Y(44.74), Y(46.66), Z(PUENTE - 2.67), Z(PUENTE - 2.6), "super")            # remate
        s.obox((sx * Z(5.9), Y(45.4), Z(PUENTE - 4.85)), (Z(.2), Z(.2), Z(.15)), "dark")                              # foco bajo el saliente
        for v, z in ((49.5, N01 + 1.05), (53.0, N01 + 1.05)):                                                      # puertas a la cubierta 01
            s.obox((sx * (b + Z(.04)), Y(v), Z(z)), (Z(.05), Z(.45), Z(1.0)), "door")
        for v in (46.5, 48.0, 49.5, 51.0, 52.5): s.cylinder((sx * (b - Z(.05)), Y(v), Z(N01 + 3.2)), (sx * (b + Z(.06)), Y(v), Z(N01 + 3.2)), Z(.22), "black", seg=8)   # portillos
        s.obox((sx * (b + Z(.05)), Y(54.3), Z((N01 + PUENTE) / 2)), (Z(.05), Z(.04), Z((PUENTE - N01) / 2 - .2)), "tower2")   # bajante
    # terraza saliente a la altura del suelo del puente: vuela sobre la planta de abajo a las dos bandas
    zt = PUENTE - 3.6
    s.prism(-Z(6.4), Z(6.4), Y(46.6), Y(54.4), Z(zt - .25), Z(zt), "super")                                     # suelo de la terraza, desde el aleron
    for sx in (-1, 1):
        lo, hi = sorted((sx * Z(6.22), sx * Z(6.4)))
        s.prism(lo, hi, Y(46.6), Y(54.4), Z(zt), Z(zt + 1.0), "super")                                           # amurada maciza del costado
        lo, hi = sorted((sx * b, sx * Z(6.4)))
        s.prism(lo, hi, Y(54.22), Y(54.4), Z(zt), Z(zt + 1.0), "super")                                           # amurada de popa
        lo, hi = sorted((sx * Z(6.18), sx * Z(6.46)))
        s.prism(lo, hi, Y(46.55), Y(54.45), Z(zt + .93), Z(zt + 1.0), "super")                                     # remate de la amurada
        for v in (49.0, 52.5): s.obox((sx * Z(5.9), Y(v), Z(zt - .6)), (Z(.4), Z(.06), Z(.35)), "super")             # cartelas
    # techo del puente
    baranda(s, [(Z(x), Y(v), Z(PUENTE + .05)) for x, v in ((4.85, 44.7), (4.85, 54.4), (-4.85, 54.4), (-4.85, 44.7), (4.85, 44.7))], .9)
    for x in (-2.0, 2.0): s.obox((Z(x), Y(46.0), Z(PUENTE + .35)), (Z(.6), Z(.4), Z(.3)), "tower2")                   # cajas de equipos
    s.cylinder((0, Y(47.4), Z(PUENTE)), (0, Y(47.4), Z(PUENTE + .9)), Z(.07), "mast", seg=4)                          # antena de cuadro
    for k in range(8):
        a0, a1 = 2 * math.pi * k / 8, 2 * math.pi * (k + 1) / 8
        s.cylinder((0, Y(47.4) + Z(.45 * math.cos(a0)), Z(PUENTE + 1.4 + .45 * math.sin(a0))), (0, Y(47.4) + Z(.45 * math.cos(a1)), Z(PUENTE + 1.4 + .45 * math.sin(a1))), Z(.05), "mast", seg=3)
    s.cylinder((0, Y(50.4), Z(PUENTE)), (0, Y(50.4), Z(23.5)), Z(.1), "mast", seg=6)                                   # palo con verga
    s.cylinder((-Z(2.0), Y(50.4), Z(21.8)), (Z(2.0), Y(50.4), Z(21.8)), Z(.06), "mast", seg=4)
    xr, yr = -Z(3.9), Y(45.4)                                                                                         # radar de navegacion en la esquina de babor (tu foto)
    s.cylinder((xr, yr, Z(PUENTE)), (xr, yr, Z(PUENTE + 2.4)), Z(.1), "mast", seg=6)
    s.obox((xr, yr, Z(PUENTE + 2.55)), (Z(1.3), Z(.13), Z(.13)), "dish")
    s.obox((xr, yr, Z(PUENTE + 2.3)), (Z(.3), Z(.3), Z(.15)), "tower2")
    s.cylinder((xr, yr - Z(.1), Z(PUENTE + 1.0)), (xr, yr - Z(.7), Z(PUENTE + 1.0)), Z(.3), "dark", seg=6)             # proyector o altavoz bajo el radar
    # director Mk68: bastidor de cuatro patas, plataforma, cuerpo y cupula blanca
    yc = Y(53.0)                                                                                     # entero sobre el techo (antes las patas de popa quedaban fuera del borde, en el aire)
    for sx in (-1, 1):
        for sy in (-1, 1): s.cylinder((sx * Z(1.0), yc + sy * Z(.8), Z(PUENTE)), (sx * Z(.7), yc + sy * Z(.6), Z(20.0)), Z(.08), "tower2", seg=4)
    s.prism(-Z(1.1), Z(1.1), yc - Z(.9), yc + Z(.9), Z(20.0), Z(20.2), "super")
    s.obox((0, yc, Z(20.55)), (Z(.75), Z(.75), Z(.35)), "tower2")
    s.cylinder((0, yc, Z(20.9)), (0, yc, Z(21.6)), Z(1.25), "dish", seg=12)                                           # radomo del Mk68, grande y blanco como en tu foto
    s.dome((0, yc, Z(21.6)), Z(1.25), "dish", seg=12, rings=3)
    # detras del puente, como en tu foto: caseta 02 metida hacia dentro (en sombra), cubierta 02 abierta con
    # barandilla y escalas, y encima la caseta 03 mas ancha que vuela sobre ella, con el escudo en el costado
    b2, b3 = Z(3.6), Z(4.6)
    s.prism(-b2, b2, y1 - Z(.1), Y(66.2), Z(N01 - .1), Z(12.5), "super")
    s.prism(-b3, b3, y1 - Z(.1), Y(66.2), Z(12.4), Z(14.6), "super")
    s.prism(-b3 - Z(.1), b3 + Z(.1), y1 - Z(.1), Y(66.2), Z(14.5), Z(14.7), "super")
    for sx in (-1, 1):
        for v in (56.0, 57.4, 60.2, 63.0): s.obox((sx * (b2 + Z(.04)), Y(v), Z(11.2)), (Z(.04), Z(.3), Z(.3)), "black")   # ventanillos de la 02
        s.obox((sx * (b2 + Z(.04)), Y(58.8), Z(N01 + 1.05)), (Z(.05), Z(.45), Z(1.0)), "door")
        for v, k in ((56.4, "dark"), (58.0, "badge")):                                                                     # dos distintivos, como en tus fotos
            s.cylinder((sx * (b3 - Z(.02)), Y(v), Z(13.5)), (sx * (b3 + Z(.06)), Y(v), Z(13.5)), Z(.62), "dish", seg=10)
            s.cylinder((sx * (b3 + Z(.02)), Y(v), Z(13.5)), (sx * (b3 + Z(.08)), Y(v), Z(13.5)), Z(.44), k, seg=10)
        for v in (60.4, 62.0, 63.6): s.obox((sx * (b3 + Z(.04)), Y(v), Z(13.6)), (Z(.04), Z(.3), Z(.3)), "black")
        baranda(s, [(sx * (b3 - Z(.05)), Y(54.8), Z(14.7)), (sx * (b3 - Z(.05)), Y(65.0), Z(14.7))], .9)                # techo de la 03
        x = sx * (b2 + Z(.45))                                                                                              # escala de la 01 a la 02
        for d in (-.35, .35):
            s.cylinder((x + sx * Z(d), Y(59.6), Z(N01)), (x + sx * Z(d), Y(57.4), Z(12.4)), Z(.04), "rail", seg=3)
        for k in range(1, 8):
            f = k / 8; yy, zz = Y(59.6) + (Y(57.4) - Y(59.6)) * f, Z(N01) + (Z(12.4) - Z(N01)) * f
            s.cylinder((x - Z(.35), yy, zz), (x + Z(.35), yy, zz), Z(.03), "rail", seg=3)
    # cupula de comunicaciones sobre su pedestal, a popa de la caseta
    s.cylinder((0, Y(62.6), Z(14.6)), (0, Y(62.6), Z(15.65)), Z(.35), "tower2", seg=8)                     # hasta tocar la cupula
    s.prism(-Z(.9), Z(.9), Y(61.7), Y(63.5), Z(15.4), Z(15.6), "super")
    s.dome((0, Y(62.6), Z(16.0)), Z(.95), "dish", seg=10, rings=3)
    s.cylinder((0, Y(62.6), Z(16.0)), (0, Y(62.6), Z(15.6)), Z(.95), "dish", seg=10)

# ----------------------------------------------------------------------------- casco por secciones (tecnica del r11)
# Medidas de la hoja de la fase 0. Las posiciones van en metros desde la roda (s); la tabla da tambien su valor desde la popa.
ROD_F = 6.5                                  # la roda en la flotacion queda 6,5 m a popa de su punta en cubierta (foto de Malaga)
WL, WD = 6.8, 7.15                           # semimanga en la flotacion y en la cubierta (manga maxima publicada: 14,3 m)

def roda(z):
    """Posicion de la roda (m desde su punta) a la altura z (m): recta lanzada hasta el agua y algo menos lanzada debajo."""
    return ROD_F * (1 - z / francobordo(0)) if z >= 0 else ROD_F + (-z) * 0.55

def calado(s):
    """Profundidad de la quilla: 4,7 m; sube en la popa hasta el canto bajo del espejo (1 m bajo el agua)."""
    return CALADO - (CALADO - 1.0) * max(0.0, (s - 108.0) / (L - 108.0)) ** 1.6

def manga(s, z):
    """Semimanga (m) en la posicion s y la altura z: abierta arriba (abanico de proa), fina abajo en la proa, algo
    mas estrecha en la popa; bajo el agua se cierra hacia la quilla."""
    fb = francobordo(s)
    if z >= 0:
        h = min(1.0, z / fb); W = WL + (WD - WL) * h ** 1.4
        pop = 1 - (0.10 + 0.12 * (1 - h)) * max(0.0, (s - 98.0) / (L - 98.0)) ** 1.5
        t = (s - roda(z)) / (40.0 + 14.0 * h)
        return W * pop * (0.0 if t <= 0 else 1.0 if t >= 1 else math.sin(t * math.pi / 2) ** (0.85 + 0.45 * (1 - h)))
    D = calado(s)
    if z <= -D: return 0.0
    pop = 1 - 0.22 * max(0.0, (s - 98.0) / (L - 98.0)) ** 1.5
    t = (s - roda(z)) / 40.0; f = 0.0 if t <= 0 else 1.0 if t >= 1 else math.sin(t * math.pi / 2) ** 1.3
    return WL * pop * f * (0.06 + 0.94 * math.sin((z + D) / D * math.pi / 2) ** 0.45)

def semimanga(s, h=None):
    """Semimanga del casco (m) en el canto de la cubierta."""
    return manga(s, francobordo(s))

ALT = (0.0, 0.18, 0.36, 0.54, 0.7, 0.84, 0.94, 1.0)       # niveles de la obra muerta (fraccion del francobordo)
BAJO = (1.0, 0.96, 0.86, 0.7, 0.5, 0.3, 0.12, 0.0)          # niveles de la obra viva (fraccion del calado), de la quilla arriba

def seccion(sx, s0):
    """Media seccion de la quilla a la cubierta principal. s0 es la posicion en cubierta; cada nivel arranca en su punto
    de la roda, asi la proa sale lanzada y lisa."""
    P = []
    for f in BAJO:
        D = calado(s0); z = -D * f
        s = roda(z) + s0 * (L - roda(z)) / L if s0 < L else L
        P.append((sx * Z(manga(s, z)), Y(s), Z(z)))
    for h in ALT[1:]:
        z = h * francobordo(s0); s = roda(z) + s0 * (L - roda(z)) / L if s0 < L else L
        P.append((sx * Z(manga(s, z)), Y(s), Z(z)))
    return P

EST = sorted(set([0.0, .6, 1.3, 2.1, 3.0, 4.0, 5.2, 6.5, 8.0, 9.6, 11.4, 13.4, 15.6, 18.0, 21.0, 24.5, 28.5, 33.0, 38.0, 44.0, 50.0,
                  58.0, 66.0, 74.0, 82.0, 87.4, 94.0, 100.0, 106.0, 110.0, 114.6, 118.0, 122.0, 126.0, 129.0, 131.5, L]))

def casco(s):
    """Casco por secciones: costados (un solo dibujo de textura por banda), cubierta principal, espejo y domo del sonar."""
    G = {sx: [seccion(sx, m) for m in EST] for sx in (1, -1)}
    for sx, k in ((1, "hull_s"), (-1, "hull_p")):
        for A, B in zip(G[sx], G[sx][1:]):
            for j in range(len(A) - 1):
                Q = [A[j], A[j + 1], B[j + 1], B[j]]
                if max(abs(q[0]) for q in Q) < 1e-4: continue
                Q = [q for i, q in enumerate(Q) if math.dist(q, Q[i - 1]) > 1e-4]
                if len(Q) < 3: continue
                c = (0, (A[j][1] + B[j][1]) / 2 + 20, (A[j][2] + A[j + 1][2]) / 2)
                for tri in ([Q] if len(Q) == 3 else [[Q[0], Q[1], Q[2]], [Q[0], Q[2], Q[3]]]):
                    s.face(tri, k, c, chart=k)
    for A, B, C, D in zip(G[1], G[1][1:], G[-1], G[-1][1:]):                                       # cubierta principal
        Q = [A[-1], B[-1], D[-1], C[-1]]; Q = [q for i, q in enumerate(Q) if math.dist(q, Q[i - 1]) > 1e-4]
        if len(Q) >= 3: s.face(Q, "deck", (0, (A[-1][1] + B[-1][1]) / 2, -100), chart="deck")
    A, C = G[1][-1], G[-1][-1]                                                                        # espejo
    for j in range(len(A) - 1):
        Q = [A[j], A[j + 1], C[j + 1], C[j]]; Q = [q for i, q in enumerate(Q) if math.dist(q, Q[i - 1]) > 1e-4]
        if len(Q) >= 3: s.face(Q, "transom", (0, Y_STERN - 30, Z(2)), chart="transom")
    # domo del sonar bajo el antepie: gota que asoma bajo la quilla y se funde con ella
    for sx, k in ((1, "hull_s"), (-1, "hull_p")):
        R = []
        for v in (8.0, 9.2, 11.0, 13.5, 16.5, 20.0, 24.0, 28.0):
            u = (v - 8.0) / 20.0; r = 1.55 * math.sin(math.pi * min(1.0, u * 1.25) ** .8) if u < .8 else 1.55 * (1 - (u - .8) / .2) ** .7 * .55 + .2
            zc, zr = -4.6, 1.9 * (0.3 + 0.7 * math.sin(math.pi * min(1.0, u * 1.15) ** .7))
            R.append([(sx * Z(r * math.cos(a)), Y(v), Z(zc - zr * math.sin(a) * 1.05)) for a in (math.pi / 2 * q / 4 for q in range(5))] +
                     [(sx * Z(r * math.cos(a) * .7), Y(v), Z(zc + zr * .9 * math.sin(a))) for a in (math.pi / 2 * q / 3 for q in range(1, 4))])
        for A, B in zip(R, R[1:]):
            for j in range(len(A) - 1):
                Q = [A[j], A[j + 1], B[j + 1], B[j]]; c = (0, (A[j][1] + B[j][1]) / 2, Z(-4.4))
                s.face([Q[0], Q[1], Q[2]], k, c, chart=k); s.face([Q[0], Q[2], Q[3]], k, c, chart=k)
        tip = (0, Y(7.2), Z(-4.6)); A = R[0]
        for a, b in zip(A, A[1:]): s.face([tip, a, b], k, (0, Y(12), Z(-4.6)), chart=k)

def baranda(s, P, alto=1.0, paso=1.25):
    """Barandilla sobre la polilinea P (puntos en unidades del modelo): candeleros y dos pasamanos."""
    for p0, p1 in zip(P, P[1:]):
        n = max(1, int(math.dist(p0, p1) / Z(paso)))
        for k in range(n):                                                                                         # candeleros
            a = [p0[i] + (p1[i] - p0[i]) * k / n for i in range(3)]
            s.cylinder(tuple(a), (a[0], a[1], a[2] + Z(alto)), Z(.04), "rail", seg=3)
        for f in (.5, 1.0):                                                                                        # pasamanos de una pieza por tramo
            s.cylinder((p0[0], p0[1], p0[2] + Z(alto * f)), (p1[0], p1[1], p1[2] + Z(alto * f)), Z(.03), "rail", seg=3)

def build():
    s = sg.Ship()
    casco(s)
    # --- castillo: cabrestantes y regala de la proa
    for x in (-1, 1):
        s.cylinder((x * Z(1.6), Y(9), deck(Y(9))), (x * Z(1.6), Y(9), deck(Y(9)) + Z(.6)), Z(.7), "dark", seg=8)
    # --- bitas de amarre por las dos bandas y anclas en la amura
    for sx in (1, -1):
        for v in (6.0, 15.0):
            x = sx * (semimanga(v) * K - Z(1.2)); z = deck(Y(v))
            for dy in (-.5, .5): s.cylinder((x, Y(v + dy), z), (x, Y(v + dy), z + Z(.55)), Z(.22), "dark", seg=6)

    # --- escobenes redondos con el ancla en la amura (como en tus fotos), cadenas hasta los molinetes
    for sx in (1, -1):
        v = 5.8; zc = francobordo(5.8) - 1.8; xs = sx * Z(manga(v, zc) + .02); f = 1.45                              # f: escala del ancla
        # ancla sin cepo estibada contra el casco, gris como el casco: bloque grande de las unas con esquinas redondeadas,
        # ranura en L entre una y caña, lobulo de la corona abajo a proa y boca del escoben arriba
        xa = xs + sx * Z(.08); r = 20
        def P(dy, dz):
            a = math.radians(r); return Y(v) + Z(dy * math.cos(a) - dz * math.sin(a)), Z(zc + dy * math.sin(a) + dz * math.cos(a))
        yy, zz = P(.15, 0); s.cylinder((xs - sx * Z(.1), yy, zz), (xs + sx * Z(.04), yy, zz), Z(1.65), "nicho", seg=10)   # nicho del ancla, algo mas oscuro
        yy, zz = P(.3 * f, 0); s.obox((xa, yy, zz), (Z(.22), Z(1.35 * f), Z(.85 * f)), "anchor", pitch=r, inset=0.12)
        yy, zz = P(1.55 * f, .5 * f); s.cylinder((xa - sx * Z(.2), yy, zz), (xa + sx * Z(.2), yy, zz), Z(.36 * f), "anchor", seg=10)   # esquina redondeada
        yy, zz = P(.5 * f, .3 * f); s.obox((xa + sx * Z(.24), yy, zz), (Z(.04), Z(.95 * f), Z(.045)), "dark", pitch=r)         # ranura larga
        yy, zz = P(-.42 * f, .05 * f); s.obox((xa + sx * Z(.24), yy, zz), (Z(.04), Z(.045), Z(.28 * f)), "dark", pitch=r)       # codo de la L
        yy, zz = P(-1.2 * f, -.95 * f); s.cylinder((xa - sx * Z(.15), yy, zz), (xa + sx * Z(.2), yy, zz), Z(.55 * f), "anchor", seg=12)   # lobulo
        a1 = P(1.6 * f, 1.0 * f); s.cylinder((xs - sx * Z(.2), a1[0], a1[1]), (xs + sx * Z(.2), a1[0], a1[1]), Z(.4), "black", seg=10)   # boca del escoben
        x1 = sx * Z(1.6); z1 = deck(Y(9.0)) + Z(.35)
        s.cylinder((sx * (semimanga(6.5) * K - Z(.6)), Y(6.5), deck(Y(6.5)) + Z(.05)), (x1, Y(9.0) - Z(.6), z1), Z(.12), "black", seg=4)   # cadena
        s.cylinder((sx * (semimanga(6.5) * K - Z(.6)), Y(6.5), deck(Y(6.5))), (sx * (semimanga(6.5) * K - Z(.6)), Y(6.5), deck(Y(6.5)) + Z(.25)), Z(.35), "dark", seg=8)   # gateras
        s.obox((sx * Z(1.6), Y(11.0), deck(Y(11.0)) + Z(.35)), (Z(.45), Z(.9), Z(.35)), "dark")                 # motor del molinete
        # rompeolas bajo de la roda: amurada maciza de unos 8 m a cada banda
        for v0, v1 in ((.4, 2.5), (2.5, 5.0), (5.0, 8.0)):
            a0 = (sx * semimanga(v0) * K, Y(v0), deck(Y(v0))); a1 = (sx * semimanga(v1) * K, Y(v1), deck(Y(v1)))
            s.face([a0, a1, (a1[0], a1[1], a1[2] + Z(1.0)), (a0[0], a0[1], a0[2] + Z(1.0))], "hull_s" if sx > 0 else "hull_p", (0, (a0[1] + a1[1]) / 2, a0[2]))
    s.cylinder((0, Y(.6), deck(Y(.6))), (0, Y(.6), deck(Y(.6)) + Z(.6)), Z(.12), "dark", seg=6)                    # pie del asta (asta abatida en la mar)
    for sx in (1, -1):
        P0 = [(sx * (semimanga(v) * K - Z(.25)), Y(v), deck(Y(v)) + Z(h)) for v, h in ((.5, .8), (2.0, .45), (4.0, .1), (6.0, 0))]
        baranda(s, [(0, Y(.35), deck(Y(.35)) + Z(.9))] + P0, 1.0)                                             # pulpito de proa, mas alto
        xg = sx * Z(semimanga(1.6) - .3)                                                                        # guias de amarre de la roda
        for dy in (-.25, .25): s.obox((xg, Y(1.6 + dy), deck(Y(1.6)) + Z(.3)), (Z(.12), Z(.08), Z(.3)), "dark")
        xa = sx * Z(semimanga(3.2) - .28)                                                                       # aro salvavidas en la proa
        s.cylinder((xa, Y(3.2), deck(Y(3.2)) + Z(.6)), (xa + sx * Z(.08), Y(3.2), deck(Y(3.2)) + Z(.6)), Z(.35), "ring", seg=6)
        for v in (19.0, 34.5):                                                                                  # respiraderos de seta
            xv = sx * Z(semimanga(v) - 1.6); zv = deck(Y(v))
            s.cylinder((xv, Y(v), zv), (xv, Y(v), zv + Z(.7)), Z(.15), "tower2", seg=4)
            s.cylinder((xv, Y(v), zv + Z(.7)), (xv, Y(v), zv + Z(.9)), Z(.35), "tower2", seg=6)
        s.obox((sx * Z(2.3), Y(35.5), deck(Y(35.5)) + Z(.5)), (Z(.6), Z(.45), Z(.5)), "tower2")               # taquillas de municion de servicio
    s.obox((0, Y(2.5), deck(Y(2.5)) + Z(.25)), (Z(.3), Z(.3), Z(.25)), "dark")                                    # guia
    # --- cañon Mk42 y ASROC
    mk42(s, 25.5, deck(Y(25.5)))                                                                         # 25,5 m: tu plano da 23,6 y la foto de Venecia 25,2
    asroc(s, 41.0, deck(Y(41.0)))
    # --- superestructura: cubierta 01 continua, puente, bloques a proa y a popa del mack, caseta del Mk22
    d = deck(Y(60))
    casco_alto(s)
    puente(s)
    caja(s, 76.0, 92.0, 5.0, N01 - .1, N02)
    s.prism(-Z(5.0), Z(5.0), Y(63.5), Y(76.5), Z(N01 - .1), Z(N02), "super")                                # caseta bajo la torre
    s.poly_prism([(Z(x), Y(70.0) + Z(y)) for x, y in ((3.6, -4.2), (3.9, -3.4), (3.9, 3.6), (3.4, 4.4), (-3.4, 4.4), (-3.9, 3.6), (-3.9, -3.4), (-3.6, -4.2))], Z(N02 - .1), Z(N02 + 1.0), "super", shrink=0.06)   # zocalo del tronco
    caja(s, 76.0, 86.0, 3.8, N02 - .1, N03)
    mack(s)
    plato(s, (0, Y(84.0), Z(N03 + 1.2)), Z(1.4), mira=-1)                                                   # SPG-51 de proa, apoyado en el techo (antes flotaba)
    casetas_popa(s)
    costados_casetas(s)
    # plataforma de la cubierta 02 de popa (de 92 a 104 m, mas estrecha que el casco), con los Harpoon y el SPG-51 de popa
    # encima, como en tus fotos de Malaga, en la mar y de popa en 3/4
    caja(s, 92.0, 104.0, 3.0, N01 - .1, N02)
    s.cylinder((0, Y(101.0), Z(N02)), (0, Y(101.0), Z(N02 + 3.2)), Z(1.0), "super", seg=10)                    # tambor alto del SPG-51 (grueso, como en tu foto de popa en 3/4)
    plato(s, (0, Y(101.0), Z(N02 + 4.4)), Z(1.35), mira=1)                                                   # SPG-51 de popa, mas alto
    harpoon(s, 94.0, Z(N02), 1); harpoon(s, 96.8, Z(N02), -1)                                               # dos cuadruples escalonados
    # palo de celosia a popa de la torre (88,6 m): caseta de equipos, cuatro patas, plataforma con barandilla y antena plana
    yl = Y(88.6)
    s.prism(-Z(1.1), Z(1.1), yl - Z(1.1), yl + Z(1.1), Z(N02 - .05), Z(N02 + 1.5), "super")
    pl = lambda f, sx, sy: (sx * Z(.9 - .4 * f), yl + sy * Z(.9 - .4 * f), Z(N02 + 1.5 + 5.0 * f))
    for sx in (-1, 1):
        for sy in (-1, 1): s.cylinder(pl(0, sx, sy), pl(1, sx, sy), Z(.08), "tower2", seg=3)
    for a_, b_ in (((-1, -1), (1, -1)), ((1, 1), (-1, 1)), ((1, -1), (1, 1)), ((-1, 1), (-1, -1))):
        s.cylinder(pl(0, *a_), pl(1, *b_), Z(.04), "tower2", seg=3)
    zt = N02 + 6.5
    s.prism(-Z(1.3), Z(1.3), yl - Z(1.3), yl + Z(1.3), Z(zt - .12), Z(zt), "tower2")
    baranda(s, [(Z(x), yl + Z(y), Z(zt)) for x, y in ((-1.25, -1.25), (1.25, -1.25), (1.25, 1.25), (-1.25, 1.25), (-1.25, -1.25))], .9)
    s.cylinder((0, yl, Z(zt)), (0, yl, Z(zt + 1.0)), Z(.15), "tower2", seg=5)
    s.obox((0, yl, Z(zt + 1.25)), (Z(1.0), Z(.2), Z(.25)), "dish")                                            # antena plana blanca
    mk22(s, 118.0, Z(N01))
    techo_popa(s)
    popa(s)
    # --- botes y bandera de popa
    for sx in (1, -1):                                                                                          # botes en sus pescantes sobre el hueco del costado
        s.boat((sx * Z(semimanga(85.8) - 1.0), Y(85.8), deck(Y(85.8)) + Z(1.2)), Z(6.5), Z(2.2), Z(1.0))
        for v in (83.1, 88.5):
            s.cylinder((sx * Z(semimanga(v) - 2.0), Y(v), Z(N01 - .3)), (sx * Z(semimanga(v) - .9), Y(v), Z(N01 - 1.2)), Z(.1), "tower2", seg=4)
    ys = Y_STERN - Z(1.0); zs = deck(ys)
    s.cylinder((0, ys, zs), (0, ys, zs + Z(4.5)), Z(.08), "antenna", seg=4)
    s.face([(0, ys + Z(.2), zs + Z(4.4)), (0, ys + Z(3.2), zs + Z(4.4)), (0, ys + Z(3.2), zs + Z(2.4)), (0, ys + Z(.2), zs + Z(2.4))], "flag", (1, ys, zs), chart="flag_s")
    s.face([(0, ys + Z(.2), zs + Z(4.4)), (0, ys + Z(3.2), zs + Z(4.4)), (0, ys + Z(3.2), zs + Z(2.4)), (0, ys + Z(.2), zs + Z(2.4))], "flag", (-1, ys, zs), chart="flag_p")
    # --- balsas salvavidas en sus soportes, lanzacohetes de señuelos y antenas de latigo
    for sx in (1, -1):
        for v in (57.5, 59.5, 61.5, 104.0, 106.0, 108.0, 110.0, 112.0, 121.0, 123.0):
            x = sx * (semimanga(v) * K - Z(.7 + (METE if v > S2 else 0))); s.cylinder((x, Y(v) - Z(.75), Z(N01 + .45)), (x, Y(v) + Z(.75), Z(N01 + .45)), Z(.42), "raft", seg=6)   # las de proa, en el borde de su caseta
        s.obox((sx * Z(4.7), Y(62.8), Z(N01 + .5)), (Z(.5), Z(.6), Z(.45)), "launcher", pitch=25)
        for v, h in ((47.0, 6.0), (94.0, 8.0)): z0 = Z(N01) if v < S1 else deck(Y(v)); s.cylinder((sx * (semimanga(v) * K - Z(.4)), Y(v), z0), (sx * (semimanga(v) * K - Z(.2)), Y(v), z0 + Z(h)), Z(.06), "antenna", seg=3)
    # --- barandillas: borda de proa a popa (a las dos bandas), cubierta 01 y techo del puente
    for sx in (1, -1):
        ss = [6.0 + k * 2.0 for k in range(20)] + [44.2]                                                        # borda del castillo
        baranda(s, [(sx * (semimanga(v) * K - Z(.25)), Y(v), deck(Y(v))) for v in ss], 1.0)
        ss = [S1 + .2 + k * 2.0 for k in range(int((L - S1 - 1) / 2.0))] + [L - .6]                             # borda del alcazar
        baranda(s, [(sx * (semimanga(v) * K - Z(.25)), Y(v), deck(Y(v))) for v in ss], 1.0)
        ss = [44.6 + k * 2.0 for k in range(26)] + [S2 - .2]                                                 # borde de la cubierta 01
        baranda(s, [(sx * (semimanga(v) * K - Z(.2)), Y(v), Z(N01)) for v in ss], 1.0)
        baranda(s, [(sx * (semimanga(v) * K - Z(METE + .2)), Y(v), Z(N01)) for v in (S2 + .1, 100.0, 104.0, 108.0, 112.0, 116.0, 120.0, S1 - .2)], 1.0)   # techo de la caseta de popa
        baranda(s, [(sx * (semimanga(v) * K - Z(.25)), Y(v), deck(Y(v))) for v in (S2 + .1, 100.0, 104.0, 108.0, 112.0, 116.0, 120.0, S1)], 1.0)   # pasillo
    baranda(s, [(-(semimanga(S1) - METE) * K + Z(.2), Y(S1 - .2), Z(N01)), ((semimanga(S1) - METE) * K - Z(.2), Y(S1 - .2), Z(N01))], 1.0)
    return s

# ----------------------------------------------------------------------------- pintura
GRIS = (160, 168, 157)                                     # gris verdoso de la Armada (medido en tus fotos)
COLOURS = {"super": GRIS, "bridge": GRIS, "tower": GRIS, "gun": GRIS, "asroc": (166, 173, 163), "launcher": (120, 124, 122), "launcher_top": (120, 124, 122),
           "hull_s": GRIS, "hull_p": GRIS, "transom": GRIS, "dish": (196, 198, 196), "rad3d": (40, 42, 44), "rad3d_top": (40, 42, 44), "missile": (226, 228, 226),
           "flag": (190, 30, 34), "rail": (170, 172, 170), "mast": (58, 60, 62), "bridge_front": GRIS, "bridge_side": GRIS, "ventanas": GRIS, "raft": (170, 172, 168),
           "tower2": GRIS, "door": (128, 135, 126), "black": (34, 35, 37), "dark": (44, 46, 48), "anchor": GRIS, "nicho": (140, 147, 138), "badge": (52, 92, 150), "pocket": (70, 74, 71), "barrel": (138, 145, 136), "deck01": (128, 133, 128), "cub01": (110, 114, 112), "ring": (214, 96, 40), "boat": (196, 200, 194), "boat_top": (150, 156, 150)}
PLAIN = set()

def rotulo(img, c, to_px, P0, du, txt, alto, col, fuente=None):
    """Texto apoyado en la pieza c: P0 es el centro y du el sentido de lectura (vector unitario en el modelo); arriba es +z."""
    f = ImageFont.truetype(fuente or sg.FONT, 96); x0, y0, x1, y1 = f.getbbox(txt)
    im = Image.new("L", (x1 - x0 + 8, y1 - y0 + 8), 0); ImageDraw.Draw(im).text((4 - x0, 4 - y0), txt, fill=255, font=f)
    k = alto / (y1 - y0); p0 = np.array(to_px(c, P0)); U = np.array(to_px(c, tuple(a + b for a, b in zip(P0, du)))) - p0; V = np.array(to_px(c, (P0[0], P0[1], P0[2] + 1))) - p0
    A = np.stack([U * k, -V * k], 1); c0 = np.array(im.size) / 2; Ai = np.linalg.inv(A)
    C = [p0 + A @ (np.array(p) - c0) for p in ((0, 0), (im.width, 0), (0, im.height), (im.width, im.height))]
    X0, Y0 = np.floor(np.min(C, 0)).astype(int); X1, Y1 = np.ceil(np.max(C, 0)).astype(int)
    o = Ai @ (np.array([X0, Y0]) - p0) + c0
    m = im.transform((int(X1 - X0), int(Y1 - Y0)), Image.AFFINE, (Ai[0, 0], Ai[0, 1], o[0], Ai[1, 0], Ai[1, 1], o[1]), Image.BICUBIC)
    img.paste(Image.new("RGBA", m.size, col), (int(X0), int(Y0)), m)

def recorta(img, c, to_px, capa):
    """Pega 'capa' solo dentro de las caras de la pieza c (lo pintado no sale a las piezas vecinas del atlas)."""
    m = Image.new("L", img.size, 0); e = ImageDraw.Draw(m)
    for f in c["faces"]: e.polygon([to_px(c, p) for p in f["pts"]], fill=255)
    img.paste(capa, (0, 0), Image.composite(capa.getchannel("A"), Image.new("L", img.size, 0), m))

def extra(img, d0, charts, density, to_px):
    OSC = (82, 88, 84, 255)
    for key, sx in (("hull_s", 1), ("hull_p", -1)):
        c = sg.chart(charts, key); p = lambda y, z: to_px(c, (sx * HB, y, z))
        capa = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(capa)
        # obra viva roja hasta 0,45 m sobre la flotacion: en tu foto en la mar la franja que asoma es roja, no negra
        d.polygon([p(Y_BOW - 20, -Z(CALADO) - 5), p(Y_STERN + 20, -Z(CALADO) - 5), p(Y_STERN + 20, Z(.45)), p(Y_BOW - 20, Z(.45))], fill=(122, 50, 44, 255))
        d.line([p(Y_BOW - 20, Z(.45)), p(Y_STERN + 20, Z(.45))], fill=(88, 40, 36, 255), width=2)                                                             # filo de la franja
        # numeral: debajo de la parte de popa del puente (unos 56 m), alto (2,8 m) y estrecho, gris oscuro con filete claro (tus fotos)
        NAR = "/usr/share/fonts/truetype/liberation/LiberationSansNarrow-Bold.ttf"
        if not os.path.exists(NAR): NAR = sg.FONT.replace("Sans-Bold", "SansCondensed-Bold")          # si no esta instalada, la estrecha de DejaVu
        P0 = (sx * HB, Y(56.0), Z(3.0))
        for off in ((-.06, 0), (.06, 0), (0, -.06), (0, .06)):                                                                                              # filete claro
            rotulo(capa, c, to_px, (P0[0], P0[1] + sx * Z(off[0]), P0[2] + Z(off[1])), (0, sx, 0), NUMERAL, Z(2.8), (190, 194, 190, 255), NAR)
        rotulo(capa, c, to_px, P0, (0, sx, 0), NUMERAL, Z(2.8), OSC, NAR)
        # nombre del barco en letras pequeñas junto a la cubierta, a popa (la marca rojiza de tu foto en la mar)
        rotulo(capa, c, to_px, (sx * HB, Y(117.0), Z(francobordo(117.0) - .8)), (0, sx, 0), "EXTREMADURA", Z(.42), (128, 52, 44, 255), NAR)
        # churretes suaves (fase 4): bajo las gateras del ancla y bajo los imbornales de la cubierta, como en tu foto de Malaga
        sucio = Image.new("RGBA", img.size, (0, 0, 0, 0)); ds = ImageDraw.Draw(sucio)
        for v, z0, largo in [(5.8, francobordo(5.8) - 3.4, 2.6)] + [(w, francobordo(w) - .25, 1.6 + .6 * ((w * 7) % 3)) for w in range(14, 130, 9)]:
            for k in range(6):                                                                                         # degradado: mas oscuro arriba
                za = z0 - largo * k / 6; zb = z0 - largo * (k + 1) / 6; a = int(46 * (1 - k / 6))
                q0, q1 = p(Y(v) - sx * Z(.12), Z(za)), p(Y(v) + sx * Z(.12), Z(zb))
                ds.rectangle([min(q0[0], q1[0]), min(q0[1], q1[1]), max(q0[0], q1[0]), max(q0[1], q1[1])], fill=(96, 74, 58, a))
        capa.alpha_composite(sucio)
        # salida de agua oscura en la flotacion, cerca de la popa (mancha negra de tus fotos de Malaga y en la mar)
        yb = Y(121.5); d.ellipse([min(p(yb - Z(.5), Z(1.7))[0], p(yb + Z(.5), Z(.2))[0]), min(p(yb - Z(.5), Z(1.7))[1], p(yb + Z(.5), Z(.2))[1]),
                                  max(p(yb - Z(.5), Z(1.7))[0], p(yb + Z(.5), Z(.2))[0]), max(p(yb - Z(.5), Z(1.7))[1], p(yb + Z(.5), Z(.2))[1])], fill=(30, 32, 33, 255))
        recorta(img, c, to_px, capa)
    for c in charts:                                                                                                    # ventanas del puente y de la cubierta 02
        for f in c["faces"]:
            if f["kind"] not in ("bridge_front", "bridge_side", "ventanas"): continue
            P = f["pts"]; zs = [p[2] for p in P]; z0, z1 = min(zs), max(zs)
            if f["kind"] == "bridge_front": x0, x1 = min(p[0] for p in P), max(p[0] for p in P); n = 11; ya = sum(p[1] for p in P) / len(P)
            else: y0, y1 = min(p[1] for p in P), max(p[1] for p in P); n = 4; xa = sum(p[0] for p in P) / len(P); y0, y1 = y0 + (y1 - y0) * .31, y0 + (y1 - y0) * .66   # solo detras del aleron, en la parte de proa
            for k in range(n):
                f0, f1 = (k + .17) / n, (k + .83) / n; za, zb = z1 - Z(2.45), z1 - Z(1.9)                             # fila de ventanas apaisadas bajo la visera (tus fotos)
                if f["kind"] == "bridge_front": Q = [(x0 + (x1 - x0) * f0, ya, zb), (x0 + (x1 - x0) * f1, ya, zb), (x0 + (x1 - x0) * f1, ya, za), (x0 + (x1 - x0) * f0, ya, za)]
                else: Q = [(xa, y0 + (y1 - y0) * f0, zb), (xa, y0 + (y1 - y0) * f1, zb), (xa, y0 + (y1 - y0) * f1, za), (xa, y0 + (y1 - y0) * f0, za)]
                d0.polygon([to_px(c, q) for q in Q], fill=(44, 50, 56, 255))
    c = sg.chart(charts, "transom"); capa = Image.new("RGBA", img.size, (0, 0, 0, 0))
    for off in ((-.06, 0), (.06, 0), (0, -.06), (0, .06)):                                                              # filete claro, como en tus fotos de popa
        rotulo(capa, c, to_px, (Z(off[0]), Y_STERN, Z(3.1 + off[1])), (-1, 0, 0), "F 75", Z(2.5), (190, 194, 190, 255))
    rotulo(capa, c, to_px, (0, Y_STERN, Z(3.1)), (-1, 0, 0), "F 75", Z(2.5), OSC); recorta(img, c, to_px, capa)
    for key in ("flag_s", "flag_p"):                                                                                    # bandera de España
        c = sg.chart(charts, key); P = lambda y, z: to_px(c, (0, y, z)); ys = Y_STERN - Z(1.0); zs = deck(ys)
        d0.polygon([P(ys + Z(.2), zs + Z(3.9)), P(ys + Z(3.2), zs + Z(3.9)), P(ys + Z(3.2), zs + Z(2.9)), P(ys + Z(.2), zs + Z(2.9))], fill=(240, 190, 20, 255))
