"""F-100 clase Alvaro de Bazan (F-101), para tools/shipgen.py.

Modelo propio, hecho a partir de fotos de la F-101 y de la F-105: casco con la proa de la serie F-100 (amurada alta
corrida, anclas en la roda y a estribor) y espejo de popa inclinado; costado de una sola plancha que sube por el canto de
la torre; frontal plano bajo el puente; mastil de palo macizo con dos patas; chimenea de popa, torre del iluminador y hangar.
De tools/ships/f110.py solo usa piezas sueltas (bulbo, antena parabolica, lanzador, Sentinel, bandera) y make_extra.

Unidades: ~3,1 por metro, proa en -Y, flotacion z = 0, babor = +X.
"""
import math
from PIL import Image, ImageDraw, ImageFont
import shipgen as sg
import f110
from f110 import Y_BOW, Y_STERN, HB, DRAFT, D

NUMERAL = "F 101"

# ----------------------------------------------------------------------------- casco
def deck(y):                                                # cubierta de la F-100: sube poco y casi recta hacia proa
    return D + 11.5 * ((-45 - y) / 220) ** 1.08 if y < -45 else D

# (altura relativa, retraso de la roda, exponente de la proa, longitud de la proa); -1 = quilla, 0 = flotacion, 1 = cubierta
NIVELES = [(-1, 85.3, .95, 165), (-.55, 66.0, .95, 165), (0, 42.7, .95, 165), (.33, 28.6, .82, 150), (.66, 14.5, .68, 136), (1, 0.0, .55, 125)]
LANZ = 10.0                                                 # lo que la cubierta sobresale a popa de la flotacion

def popa(z): return Y_STERN - LANZ * (D - z) / D            # plano inclinado del espejo

def semimanga(j,y):                                        # semimanga del casco en el nivel j
    f,off,p,L=NIVELES[j]; t=(y-(Y_BOW+off))/L
    fb=1.0 if t>=1 else max(0.0,math.sin(max(0.0,t)*math.pi/2))**p
    sec=.05+.95*math.sin((1+f)*math.pi/2)**.55 if f<0 else 1+.10*f
    e=Y_STERN-Y_BOW; return HB*fb*sec*(1-.12*max(0.0,(y-(Y_STERN-.25*e))/(.25*e)))

def casco(s,n=34):
    g=[]
    for k in range(n+1):
        t=(k/n)**1.7; fila=[]
        for j,(f,off,p,L) in enumerate(NIVELES):
            y=Y_BOW+off+t*(popa(f*DRAFT if f<0 else f*D)-Y_BOW-off); fila.append((semimanga(j,y),y,f*DRAFT if f<0 else f*deck(y)))
        g.append(fila)
    for sx,kd in((1,'hull_s'),(-1,'hull_p')):
        for i in range(n):
            for j in range(5):
                a,b,c,d=[(sx*x,y,z) for x,y,z in(g[i][j],g[i][j+1],g[i+1][j+1],g[i+1][j])]
                for tr in((a,b,c),(a,c,d)): s.face(list(tr),kd,(0,(a[1]+c[1])/2+3,(a[2]+b[2])/2),chart=kd)
    for i in range(n):
        a,b=g[i][-1],g[i+1][-1]; P=[a,b,(-b[0],b[1],b[2]),(-a[0],a[1],a[2])]
        s.face(P[:3] if a[0]<1e-6 else P,'deck',(0,a[1],-100),chart='deck')
    for a,b in zip(g[-1],g[-1][1:]): s.face([a,b,(-b[0],b[1],b[2]),(-a[0],a[1],a[2])],'transom',(0,Y_STERN-60,0),chart='transom')

def plataforma(s):
    dk=deck; casco(s); f110.bulb(s)
    for sx in(-1,1):
        for y in(-236,-204):                                # bitas dobles junto a la amurada
            for dy in(-1.6,1.6): s.cylinder((sx*(semimanga(5,y)-4.5),y+dy,dk(y)),(sx*(semimanga(5,y)-4.5),y+dy,dk(y)+2),.8,'dark',seg=6)
        for y in(130,172): s.cylinder((sx*20,y,D),(sx*20,y,D+1.4),.9,'dark',seg=6)
        s.cylinder((sx*5,-206,dk(-206)),(sx*5,-206,dk(-206)+2.4),1.9,'super',seg=10)       # cabrestantes
    s.obox((0,-246.5,16.5),(4.0,3.0,2.4),'super')           # ancla de la roda
    y,z=-232,16.0; x=-(semimanga(4,y)*.62+semimanga(3,y)*.38)             # ancla de estribor, en su escoben
    s.obox((x-.7,y,z),(1.1,3.4,2.6),'ancla',yaw=-24); s.obox((x-1.9,y+.3,z-1.2),(.9,4.2,.8),'ancla',yaw=-24)

YA, YB, HA = -158.0, -146.0, 4.3                            # fin de la amurada alta, fin de su escalon y altura

def amurada(s):
    dk=deck; e=lambda y:semimanga(5,y)
    h=lambda y:HA if y<=YA else HA+(0.5-HA)*(y-YA)/(YB-YA)
    ys=[Y_BOW+(YA-Y_BOW)*(k/20)**1.7 for k in range(21)]+[YB]
    for ya,yb in zip(ys,ys[1:]):
        for sx,kd in((1,'hull_s'),(-1,'hull_p')):
            sup=lambda p,y:(p[0]+sx*.55,p[1]-(1.1 if y<-257 else 0),p[2]+h(y)); den=lambda p:(p[0]*.975,p[1]+.7,p[2])
            a,b=(sx*e(ya),ya,dk(ya)),(sx*e(yb),yb,dk(yb)); ta,tb=sup(a,ya),sup(b,yb); m=(ya+yb)/2
            s.face([a,b,tb,ta],kd,(0,m+4,a[2]+1),chart=kd)
            s.face([den(a),den(b),den(tb),den(ta)],'amurada',(sx*200,m,a[2]+1)); s.face([ta,tb,den(tb),den(ta)],'amurada_top',(0,ya,0))
    y=YB; paso=7.0
    while y<=-118+.1:                                       # barandilla corta, solo hasta el puente
        for sx in(1,-1):
            x=sx*(e(y)-.6); s.cylinder((x,y,dk(y)),(x,y,dk(y)+3.4),.16,'rail',seg=4)
            if y+paso<=-118+.1:
                y2=y+paso
                for q in(1.8,3.4): s.cylinder((x,y,dk(y)+q),(sx*(e(y2)-.6),y2,dk(y2)+q),.12,'rail',seg=4)
        y+=paso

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
    z=zg+6.4; cyl((0,yg-2.6,z),(0,yg-6.6,z+.1),1.05,'canon',seg=10); cyl((0,yg-6.6,z+.1),(0,yg-9.2,z+.2),.72,'dark',seg=8)
    cyl((0,yg-9.2,z+.2),(0,yg-25.5,z+.8),.6,'canon',seg=8)

# ----------------------------------------------------------------------------- superestructura
X = lambda z: 27.6 - .17 * (z - D)                          # plano del costado: semimanga a la altura z (unos 10 grados)

def caras(s,bot,top,kinds,tk):
    n=len(bot); c=tuple(sum(p[q] for p in bot+top)/(2*n) for q in range(3))
    for i in range(n):
        j=(i+1)%n; s.face([bot[i],bot[j],top[j],top[i]],kinds[i],c)
    s.face(top,tk,c)

def lado(s,yz):
    """Pieza del costado (y, z) en el plano comun, en las dos bandas y en el mismo trozo de textura."""
    c=sum(p[0] for p in yz)/len(yz)
    for sx,k in((1,'lado_s'),(-1,'lado_p')): s.face([(sx*X(D+z),y,D+z) for y,z in yz],'lado',(0,c,D+8),chart=k)

def lerp(a,b,t): return tuple(p+(q-p)*t for p,q in zip(a,b))

def baranda(s,P,h=3.2):
    for a in P: s.cylinder(a,(a[0],a[1],a[2]+h),.15,'rail',seg=4)
    for a,b in zip(P,P[1:]):
        for q in(h*.52,h): s.cylinder((a[0],a[1],a[2]+q),(b[0],b[1],b[2]+q),.11,'rail',seg=3)

def puente_y_torre(s):
    # costado: una sola plancha, del frontal al hangar, que sube por el canto de la torre
    F=lambda z:-118+4*z/23                                  # arista del frontal, algo tumbado a popa
    cf=lambda z:-71+(z-21)*6/33; ca=lambda z:-57-(z-21)*2/33   # cantos de proa y de popa de la franja de la torre
    lado(s,[(F(0),0),(-108,0),(-108,23),(F(23),23)])
    lado(s,[(-108,0),(cf(21),0),(cf(21),21),(-108,21)])
    lado(s,[(cf(21),0),(ca(18),0),(ca(18),18),(ca(21),21),(cf(21),21)])
    lado(s,[(cf(21),21),(ca(21),21),(ca(54),54),(cf(54),54)])
    lado(s,[(ca(18),0),(-17,0),(-20,18),(ca(18),18)])
    lado(s,[(-17,0),(46,0),(46,10),(-18.7,10)])             # zona de los botes, un escalon mas abajo
    lado(s,[(46,0),(112,0),(108,18),(46,18)])
    H=lambda y0,y1,z,k='super_top': s.face([(-X(D+z),y0,D+z),(X(D+z),y0,D+z),(X(D+z),y1,D+z),(-X(D+z),y1,D+z)],k,(0,(y0+y1)/2,D))
    M=lambda y,z0,z1,k,o: s.face([(-X(D+z0),y,D+z0),(X(D+z0),y,D+z0),(X(D+z1),y,D+z1),(-X(D+z1),y,D+z1)],k,(0,y-o,D+(z0+z1)/2))
    s.face([(-X(D),F(0),D),(X(D),F(0),D),(X(D+23),F(23),D+23),(-X(D+23),F(23),D+23)],'frontal',(0,-100,D+10)); detalles_frontal(s)  # frontal plano
    H(F(23),-108,23); M(-108,18,23,'super',1); H(-108,-20,18); H(-18.7,46,10); H(46,108,18)
    s.face([(-X(D+10),-18.7,D+10),(X(D+10),-18.7,D+10),(X(D+18),-20,D+18),(-X(D+18),-20,D+18)],'super',(0,-40,D+14))
    M(46,10,18,'super',-1)
    s.face([(-X(D),112,D),(X(D),112,D),(X(D+18),108,D+18),(-X(D+18),108,D+18)],'popa_hangar',(0,60,D+9)); hangar(s)
    for sx in(-1,1):                                        # antepecho del aleron: cara interior y remate
        q=[(sx*(X(D+z)-.8),y,D+z) for y,z in((-108,18),(-70,18),(-71,21),(-108,21))]; s.face(q,'super',(sx*60,-90,D+19))
        s.face([(sx*X(D+21),-108,D+21),(sx*X(D+21),-71,D+21),(sx*(X(D+21)-.8),-71,D+21),(sx*(X(D+21)-.8),-108,D+21)],'super_top',(0,-90,D))
    # puente
    p=[(-15.5,-114.2),(15.5,-114.2),(21.5,-108.2),(21.5,-80),(-21.5,-80),(-21.5,-108.2)]
    s.poly_prism(p,D+23,D+31,'super',shrink=.05,edge_kinds={0:'bridge_front',1:'bridge_front',5:'bridge_front'})
    s.prism(-20,20,-108,-80,D+18,D+23,'super')
    for sx in(-1,1):
        for x,y in((10,-107),(14,-103)): s.cylinder((sx*x,y,D+31),(sx*x*1.05,y,D+53),.25,'antenna',seg=4)
    s.prism(-11,11,-104,-76,D+31,D+37,'super',inset=.12,inset_y=.1)
    s.cylinder((0,-93,D+37),(0,-93,D+39),2.6,'super',seg=10); s.dome((0,-93,D+39),4.2,'radome',seg=12,rings=4)
    # torre: las caras de los radares cierran contra la franja del costado
    T=[(4.5,-77,D+54),(X(D+54),cf(54),D+54),(X(D+54),ca(54),D+54),(8,-47,D+54)]
    B=[(5,-87.4,D+21),(X(D+21),cf(21),D+21),(X(D+21),ca(21),D+21),(9,-39.7,D+21)]
    B=[lerp(t,b,36/33) for t,b in zip(T,B)]                 # prolongadas hasta la cubierta (D+18)
    esp=lambda p:(-p[0],p[1],p[2]); c=(0,-62,D+30)
    for m in(lambda p:p,esp):
        s.face([m(B[0]),m(B[1]),m(T[1]),m(T[0])],'spy1',c); s.face([m(B[2]),m(B[3]),m(T[3]),m(T[2])],'spy1',c)
    s.face([esp(B[0]),B[0],T[0],esp(T[0])],'tower',c); s.face([esp(B[3]),B[3],T[3],esp(T[3])],'tower',c)
    s.face(T+[esp(p) for p in T[::-1]],'super_top',c)
    zt=D+54
    s.prism(-4.6,4.6,-78,-65,zt-.5,D+59,'super',inset=.1,inset_y=.08)
    s.cylinder((0,-73,D+59),(0,-73,D+62),1.2,'super',seg=8); f110.dish(s,(0,-75,D+65),(0,-.85,.5),3.2,depth=1.2)
    for sx in(-1,1):                                        # repisa en cuña con su cupula, en lo alto de la franja
        x0=X(D+41)-1; A=[(sx*x0,-64,D+41),(sx*(x0+6),-63,D+41),(sx*(x0+6),-56,D+41),(sx*x0,-55,D+41)]; k=(sx*(x0+2),-59.5,D+40)
        b=[(sx*(x0+.6),-62,D+36.5),(sx*(x0+.6),-57,D+36.5)]
        s.face(A,'super_top',k); s.face([A[1],A[2],b[1],b[0]],'super',k); s.face([A[0],A[1],b[0]],'super',k); s.face([A[2],A[3],b[1]],'super',k)
        s.cylinder((sx*(x0+3.2),-59.5,D+41),(sx*(x0+3.2),-59.5,D+43.5),2.3,'radome',seg=10); s.dome((sx*(x0+3.2),-59.5,D+43.5),2.3,'radome',seg=10)
        s.obox((sx*13,-54,D+56.5),(2.4,2.4,2.5),'dark')
    L=[(-47,D+51),(-27,D+41),(-23,D+18),(-40,D+18)]; c=(0,-34,D+34)
    for sx in(-1,1): s.face([(sx*9.5,y,z) for y,z in L],'uptake',c)
    s.face([(-9.5,*L[0]),(9.5,*L[0]),(9.5,*L[1]),(-9.5,*L[1])],'funnel_top',c); s.face([(-9.5,*L[1]),(9.5,*L[1]),(9.5,*L[2]),(-9.5,*L[2])],'super',c)
    # lanzadores Harpoon delante de la chimenea de popa
    for sx,yaw in((-1,28),(1,-28)): f110.launcher(s,(sx*8.5,-8,D+14),yaw,14)
    mastil(s)

def detalles_frontal(s):
    """Plataformas plegables con tirantes, escala, cajas y taquillas del frontal, colocadas como en la foto (+X = babor)."""
    yy=lambda z:-118+4*z/23; p=lambda x,z,o=.9:(x,yy(z)-o,D+z); bar=lambda a,b,r=.34,k='herraje':s.cylinder(a,b,r,k,seg=5)
    box=lambda x,z,hx,hz,hy=.8,k='caja':s.obox((x,yy(z)-hy*.6,D+z),(hx,hy,hz),k)
    # plataforma de estribor, la central y la de babor
    for x0,x1,z0,z1 in((-22.8,-14.0,16.0,19.8),(11.0,20.6,15.0,19.2)): s.obox(((x0+x1)/2,yy(17.5)-.35,D+(z0+z1)/2),((x1-x0)/2,.3,(z1-z0)/2),'plat')
    bar(p(-23.2,20.3,1.5),p(-13.8,20.1,1.5),.42); bar(p(-22.6,20.1,1.5),p(-14,15,.8)); bar(p(-22,16.0,1.2),p(-15.5,16.0,1.2))
    bar(p(-17.5,20.1,1.8),p(-1.8,19.8,1.5),.42); bar(p(-10.5,19.9,1.5),p(-1.9,16.6,.8)); bar(p(-1.7,20,.8),p(-1.7,16.2,.8))
    bar(p(10.6,19.6,1.5),p(20.9,19.3,1.5),.42); bar(p(11,14.2,.8),p(20.2,19.0,1.5)); bar(p(12.5,15.0,1.2),p(20.4,15.0,1.2)); bar(p(20.6,19.3,1.2),p(20.6,14.8,1.2))
    # escala y tuberias
    for x in(-14.9,-13.7): bar(p(x,4,.6),p(x,12.2,.6),.16)
    for q in range(8): bar(p(-14.9,4.6+q,.6),p(-13.7,4.6+q,.6),.12)
    for z in(7.2,9.6): bar(p(-18.0,z,.5),p(-9.8,z,.5),.18)
    bar(p(-10.9,4,.5),p(-10.9,11.2,.5),.18); bar(p(21.6,17,.8),p(21.6,22,.8),.2)
    # cajas de equipos y taquillas de cubierta
    for x,z,hx,hz in((-17.2,10.6,.8,1.2),(-12.6,10.6,.7,1.2),(-8.9,10.4,1.4,1.6),(-3.6,10.6,.9,.9),(2.6,10.3,1.0,1.1),(6.2,9.0,1.4,1.6),(17.9,6.6,1.2,.7)): box(x,z,hx,hz)
    for x,z,hx,hz in((-2.1,8.4,1.3,1.1),(15.2,7.0,1.2,1.6),(13.4,9.6,1.6,.35)): box(x,z,hx,hz,.7,'equipo')
    box(4.0,7.0,.9,.5,.8,'canon'); box(10.3,8.2,.45,1.3,.7,'canon')
    for x in(-9.6,5.4): s.obox((x,yy(4)-2.0,deck(-119)+1.5),(2.3,1.6,1.5),'caja')

def hangar(s):
    """Chimenea de popa, torre del iluminador y techo del hangar, como en la F-105."""
    cyl=s.cylinder; R=D+18
    s.prism(-12.5,12.5,4,46,D+10,R,'super')                 # caseta central entre los dos botes
    s.prism(-11,11,10.5,43,R,D+30.5,'chimenea',inset=.10,inset_y=.10,faces_kind={'top':'funnel_top'})
    for x in(-4.5,4.5):
        for y in(21,32): cyl((x,y,D+29.5),(x,y,D+31.6),2.2,'dark',seg=8)
    s.prism(-8.5,8.5,48,65,R,D+29,'super',inset=.10,inset_y=.10)                                # torre del iluminador
    cyl((0,57,D+29),(0,57,D+33),1.6,'super',seg=8); f110.dish(s,(0,58.8,D+36),(0,.80,.60),3.7,depth=1.4)
    for x,y,a,q in((-5.5,73,3.4,3.0),(5.0,78,2.6,2.2),(0,84,1.2,1.5)): cyl((x,y,R),(x,y,R+a),q*.62,'super',seg=8); cyl((x,y,R+a),(x,y,R+a+q*.7),q,'radome',seg=12); s.dome((x,y,R+a+q*.7),q,'radome',seg=12)
    for sx in(-1,1):
        s.prism(min(sx*15.2,sx*16.8),max(sx*15.2,sx*16.8),-7,-2.5,D+10,D+28,'super',inset_y=.45) # pilar alto junto al hueco de los botes
        for x,y,h in((9,13,24),(7.5,66.5,20),(20,52,19)): cyl((sx*x,y,R+(12 if y<20 else 0)),(sx*x*1.03,y+1,R+(12 if y<20 else 0)+h),.24,'antenna',seg=4)
        for q in range(4): cyl((sx*21.2,82+q*4.6,R+2),(sx*21.2,85.8+q*4.6,R+2),1.7,'balsa',seg=8)                # balsas
        f110.sentinel(s,sx*15.5,103.5,R)                                                         # cañon ligero de cada banda
        cyl((sx*14,70,R),(sx*14,70,R+5.5),1.1,'herraje',seg=6); cyl((sx*14,70,R+5),(sx*15.5,97,R+6.3),.6,'herraje',seg=5); cyl((sx*15.3,94,R),(sx*15.3,94,R+6),.35,'herraje',seg=4)   # grua plegada
        for y in(13,25): cyl((sx*13.5,y,D+10),(sx*13.5,y,D+19),.5,'herraje',seg=5); cyl((sx*13.5,y,D+19),(sx*21,y,D+20.5),.5,'herraje',seg=5); cyl((sx*20.5,y,D+20.4),(sx*20.5,y,D+15.5),.14,'rail',seg=4)   # pescantes
        baranda(s,[(sx*(X(D+10)-.6),y,D+10) for y in range(-14,46,7)]); baranda(s,[(sx*(X(D+18)-.6),y,R) for y in range(49,108,8)])
        e=lambda y:sx*(semimanga(5,y)-.4); baranda(s,[(e(y),y,D) for y in range(115,184,8)])
    baranda(s,[(x,108,R) for x in(-22,-11,0,11,22)]); w=semimanga(5,183)-.4; baranda(s,[(-w+k*w/3,183,D) for k in range(7)])

def mastil(s):
    K='lattice'; y0=-61.0; cyl=s.cylinder
    def hexa(z0,z1,r0,r1,yy0,yy1):
        r=lambda z,q,yy:[(q*math.cos(a*math.pi/4+math.pi/8),yy+q*math.sin(a*math.pi/4+math.pi/8),z) for a in range(8)]
        caras(s,r(z0,r0,yy0),r(z1,r1,yy1),[K]*8,K+'_top')
    hexa(D+54,D+97,3.3,2.0,y0,y0+2)                                   # palo macizo
    for sx in(-1,1): cyl((sx*6,-48,D+54),(sx*.8,-58.5,D+84),.9,K,seg=6) # dos patas a popa
    cyl((-2.6,-54.5,D+67),(2.6,-54.5,D+67),.5,K,seg=4)
    yy=y0+1
    for z,h,pl in((72,19.5,5.0),(86,26.0,5.5)):                       # vergas con plataforma y tirantes
        s.obox((0,yy,D+z),(h,1.0,.6),K); s.obox((0,yy-.5,D+z-.2),(pl,pl*.9,.4),K)
        for sx in(-1,1):
            cyl((sx*2,yy,D+z-8),(sx*h*.6,yy,D+z-.5),.5,K,seg=5)
            s.obox((sx*h*.62,yy,D+z+1.7),(h*.36,.12,.12),K)
    for sx in(-1,1):
        cyl((sx*18.5,yy,D+86),(sx*18.5,yy,D+95),.6,K,seg=6); cyl((sx*18.8,yy,D+72),(sx*18.8,yy,D+68),.4,'antenna',seg=5)
    s.obox((0,y0-5,D+78),(2.8,3.6,.6),K); cyl((0,y0-5.5,D+78.6),(0,y0-5.5,D+80.5),2.3,'radome',seg=10); s.dome((0,y0-5.5,D+80.5),2.3,'radome',seg=10)
    s.obox((0,y0-4,D+74.5),(3.6,.5,.6),'dark')                        # radar de navegacion
    y1=y0+2; cyl((0,y1,D+95.5),(0,y1,D+98),6.4,K,seg=16)              # plataforma circular
    for a in range(6): cyl((1.5*math.cos(a*math.pi/3),y1+1.5*math.sin(a*math.pi/3),D+91),(5.6*math.cos(a*math.pi/3),y1+5.6*math.sin(a*math.pi/3),D+95.6),.35,K,seg=4)
    cyl((0,y1,D+98),(0,y1,D+118),1.2,K,seg=8)
    for sx in(-1,1): s.obox((sx*3.2,y1,D+102),(2.0,.4,.4),K); cyl((sx*4,y1,D+101),(sx*4,y1,D+104.5),1.5,'radome',seg=8)
    s.obox((0,y1,D+107),(8,.5,.5),K)
    cyl((0,y1,D+113),(0,y1,D+115),1.9,K,seg=10); cyl((0,y1,D+118),(0,y1,D+120),1.7,'radome',seg=10); s.dome((0,y1,D+120),1.7,'radome',seg=10)
    cyl((0,y1,D+121),(0,y1,D+131),.4,'antenna',seg=5); cyl((0,y1,D+130.2),(0,y1,D+131.2),2.1,'antenna',seg=10); s.obox((0,y1,D+126),(2.6,.2,.2),'antenna')
    f110.flag(s,(0,y0+3,D+77))

def build():
    s = sg.Ship()
    plataforma(s)
    canon(s, -173.0, deck(-173.0))                          # Mk 45 Mod 2
    s.prism(-13, 13, -156, -124, deck(-140) - 1, deck(-140) + 2.0, "vls", inset=0.0, faces_kind={"top": "vls_top"})   # VLS de 48 celdas
    for sx in (-1, 1): s.boat((sx * 20.21, 18.107, D + 13.5), 17.851, 6.58, 3.0)
    amurada(s)
    puente_y_torre(s)
    return s

# ----------------------------------------------------------------------------- pintura
_base_extra = f110.make_extra(" ", "101", vls_grid=(6, 8), no_ports=(-135, -76))   # el numeral se pinta aqui, no alli

class SinAncla:
    """Lapiz que se salta el ancla que make_extra pinta en los dos costados (aqui las anclas van modeladas)."""
    def __init__(self, d): self.d = d
    def __getattr__(self, n):
        g = getattr(self.d, n)
        if n not in ("ellipse", "line"): return g
        return lambda *a, **k: None if k.get("fill") == (46, 48, 50, 255) else g(*a, **k)

def lineas(d,charts,density,to_px):
    """Lineas blancas de la cubierta, delante del cañon: recuadro y linea discontinua de banda a banda."""
    t=sg.chart(charts,'deck'); B=(228,228,222,255); L=.42
    q=lambda x0,y0,x1,y1:d.polygon([to_px(t,(x,y,deck(y))) for x,y in((x0,y0),(x1,y0),(x1,y1),(x0,y1))],fill=B)
    X0,Ya,Yb,Yc=12.0,-182.5,-201.5,-192.0
    for y in(Ya,Yb): q(-X0-L,y-L,X0+L,y+L)
    for x in(-X0,X0): q(x-L,Yb,x+L,Ya)
    w=semimanga(5,Yc)-1.2; n=10; paso=2*w/n
    for k in range(n): q(-w+k*paso+paso*.07,Yc-L,-w+(k+1)*paso-paso*.07,Yc+L)

def pinta_popa(d,charts,density,to_px):
    OS=(30,35,40,255)
    for c in charts:
        for f in c['faces']:
            k=f['kind']
            if k=='popa_hangar':
                e=lambda x,z:to_px(c,(x,112-4*z/18,D+z)); q=lambda x0,x1,z0,z1,fi,o=None:d.polygon([e(x0,z0),e(x1,z0),e(x1,z1),e(x0,z1)],fill=fi,outline=o)
                q(-4.5,12,0,16.4,(122,126,126,255),(66,69,71,255))
                for i in range(1,11): d.line([e(-4.5,i*1.5),e(12,i*1.5)],fill=(98,102,102,255))
                for x in(-.9,1.3): q(x-.45,x+.45,0,17.6,(216,217,212,255))
                for x in(-7.2,-10): q(x-.95,x+.95,12.2,14.8,OS)
                q(-23,-21.6,13.2,15,OS); q(17.6,19.8,.3,6,(116,119,118,255),(64,67,68,255))
                for x in(-14.6,-18.2): q(x-1.4,x+1.4,8.5,15.2,(128,131,129,255),(94,98,97,255))
            elif k=='chimenea' and abs(f['n'][0])>.8:
                sx=1 if f['n'][0]>0 else -1; e=lambda y,z:to_px(c,(sx*(11-1.1*(z-18)/12.5),y,D+z))
                for y0,y1,z0,z1 in((19,22.6,25,28),(23.8,27.4,25,28),(31,33,25.6,28),(19,22.6,19.6,22.6),(23.8,27.4,19.6,22.6)):
                    P=[e(y0,z0),e(y1,z0),e(y1,z1),e(y0,z1)]; d.polygon(P,fill=(92,96,96,255),outline=(70,73,74,255))
            elif k=='lado' and min(p[1] for p in f['pts'])>45:
                sx=1 if f['n'][0]>0 else -1
                for y,w in((95,.5),(97.4,.5),(99.8,.8)):
                    P=[to_px(c,(sx*X(D+z),y+o,D+z)) for o,z in((-w,12.2),(w,12.2),(w,14.2),(-w,14.2))]; d.polygon(P,fill=OS)

def radares(d, c, f, to_px):
    """SPY-1D: octogono liso algo tostado, en lo alto de cada cara en diagonal de la torre."""
    P = sorted(f["pts"], key=lambda p: p[2]); b, t = P[:2], P[2:]
    m = lambda a: [(a[0][q] + a[1][q]) / 2 for q in range(3)]; lo, hi = m(b), m(t)
    C = [lo[q] + (hi[q] - lo[q]) * .70 for q in range(3)]; R = sg.norm(sg.sub(b[1], b[0])); U = sg.norm(sg.sub(hi, lo)); r = 6.6
    pt = lambda k, q: to_px(c, tuple(C[i] + q * r * (math.cos(math.pi / 8 + k * math.pi / 4) * R[i] + math.sin(math.pi / 8 + k * math.pi / 4) * U[i]) for i in range(3)))
    d.polygon([pt(k, 1.07) for k in range(8)], fill=(104, 106, 104, 255)); d.polygon([pt(k, 1) for k in range(8)], fill=(152, 146, 134, 255))

def ventanas(d, c, f, to_px, density):
    """Ventanas del puente, todas del mismo ancho."""
    q = [to_px(c, p) for p in f["pts"]]; x0, x1 = min(p[0] for p in q), max(p[0] for p in q); y0, y1 = min(p[1] for p in q), max(p[1] for p in q); w, h = x1 - x0, y1 - y0
    n = max(2, round(w / (3.5 * density))); paso = int(w * .9 / n); d.rectangle((x0 + w * .05, y0 + h * .15, x1 - w * .05, y0 + h * .53), fill=(128, 131, 129, 255))
    for i in range(n):
        a = round((x0 + x1) / 2 - paso * n / 2) + i * paso; d.rectangle((a + 1, round(y0 + h * .18), a + paso - 2, round(y0 + h * .51)), fill=(26, 32, 38, 255))

def extra(img, d, charts, density, to_px0):
    def to_px(c, p):                                        # lo pintado en el espejo y junto a el sigue su inclinacion
        if c["key"] == "transom": p = (p[0], popa(p[2]), p[2])
        elif c["key"] in ("hull_s", "hull_p") and abs(p[1] - (Y_STERN - 6)) < .01 and 1 < p[2] < D - 1: p = (p[0], p[1] - Y_STERN + popa(p[2]), p[2])
        return to_px0(c, p)
    _base_extra(img, SinAncla(d), charts, density, to_px)
    # cubierta de proa mas oscura, sin salirse de su trozo del atlas
    t = sg.chart(charts, "deck"); ys = range(-264, -104, 5)
    pts = [to_px(t, (semimanga(5, y), y, deck(y))) for y in ys] + [to_px(t, (-semimanga(5, y), y, deck(y))) for y in reversed(ys)]
    m = Image.new("L", img.size, 0); ImageDraw.Draw(m).polygon(pts, fill=255)
    img.paste(Image.composite(img.point(lambda v: int(v * 0.62)), img, m))
    for c in charts:
        for f in c["faces"]:
            k = f["kind"]
            if k == "spy1": radares(d, c, f, to_px)
            elif k == "bridge_front": ventanas(d, c, f, to_px, density)
            elif k == "uptake":                             # rejillas de la chimenea de proa
                x = f["pts"][0][0]
                for z0, z1 in ((D + 37, D + 42), (D + 30, D + 35)):
                    d.polygon([to_px(c, (x, y, z)) for y, z in ((-36, z0), (-30, z0), (-30, z1), (-36, z1))], fill=(58, 60, 62, 255), outline=(40, 42, 44, 255))
            elif k == "plat" and f["n"][1] < -.8:           # rejilla suave de las plataformas plegadas
                xs = [p[0] for p in f["pts"]]; zs = [p[2] for p in f["pts"]]; y = f["pts"][0][1]; G = (106, 110, 109, 255)
                for q in range(1, 8): x = min(xs) + (max(xs) - min(xs)) * q / 8; d.line([to_px(c, (x, y, min(zs))), to_px(c, (x, y, max(zs)))], fill=G)
                for q in (1, 2): z = min(zs) + (max(zs) - min(zs)) * q / 3; d.line([to_px(c, (min(xs), y, z)), to_px(c, (max(xs), y, z))], fill=G)
    # numeral, mismo criterio que en la F-111
    GRIS = (178, 182, 182, 255); font = lambda h: ImageFont.truetype(sg.FONT, int(h * density))
    for key, sx in (("hull_s", 1), ("hull_p", -1)): d.text(to_px(sg.chart(charts, key), (sx * HB, -106, 9.6)), NUMERAL, fill=GRIS, font=font(8.5), anchor="mm")
    d.text(to_px(sg.chart(charts, "transom"), (0, Y_STERN, 9.5)), NUMERAL, fill=GRIS, font=font(7.5), anchor="mm")
    lineas(d, charts, density, to_px); pinta_popa(d, charts, density, to_px)

COLOURS = {"launcher": (92, 96, 90), "launcher_top": (92, 96, 90), "boat": (168, 170, 166), "boat_top": (84, 86, 88), "dish": (196, 198, 196),
           "tower": sg.NAVY, "spy1": sg.NAVY, "uptake": sg.NAVY, "frontal": sg.NAVY, "popa_hangar": sg.NAVY, "chimenea": sg.NAVY,
           "lado": (151, 154, 151), "lattice": (150, 153, 150), "lattice_top": (150, 153, 150), "rail": (140, 143, 141), "balsa": (214, 216, 212),
           "amurada": (206, 208, 204), "amurada_top": (190, 193, 190), "ancla": (74, 78, 80), "ancla_top": (74, 78, 80),
           "canon": (228, 229, 226), "canon_top": (228, 229, 226), "rej": (70, 73, 75), "rej_top": (70, 73, 75),
           "herraje": (168, 171, 168), "herraje_top": (176, 179, 176), "caja": (150, 153, 151), "caja_top": (166, 169, 166),
           "plat": (122, 126, 125), "plat_top": (140, 143, 141), "equipo": (124, 127, 126), "equipo_top": (146, 149, 147)}
PLAIN = {"canon", "canon_top", "plat", "equipo", "caja"}    # piezas lisas, sin chapas ni chorretones
