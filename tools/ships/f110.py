"""F-110 clase Bonifaz (F-111), para tools/shipgen.py.

Unidades del modelo plantilla (Type 45): eslora 450 (~3,1 por metro, 145 m), proa en -Y, flotacion z = 0.
Perfil de la F-110: cañón de 127 mm a proa, VLS Mk41 delante del puente, puente con el mastil integrado
(radar SPY-7 de cuatro caras) encima, lanzadores NSM en el centro, chimenea, botes en bandas laterales,
hangar con sistema de armas en el techo y cubierta de vuelo a popa.
"""
import math, random
from PIL import ImageFont
import shipgen as sg

NUMERAL = "F-111"
Y_BOW, Y_STERN, HB, DRAFT = -265.0, 184.0, 29.0, 16.0
W = 31.6                              # semimanga a paño con el costado del casco (sin pasillos laterales)
D = 17.0                              # cubierta principal: a ras de la cubierta de vuelo desde la popa hasta el mastil

def deck(y):                          # plana a la altura de la cubierta de vuelo hasta el mastil; desde ahi sube hacia la proa
    if y < -45: return D + 19.0 * ((-45 - y) / 220) ** 1.25
    return D

def bulb(s, y0=-168.0, y1=-212.0, tip=-228.0, z=-7.0, r=7.0, seg=10):
    """Bulbo de proa: cilindro horizontal que nace dentro del casco y acaba en punta redondeada."""
    ring = lambda y, rr: [(rr * math.cos(2 * math.pi * k / seg), y, z + rr * math.sin(2 * math.pi * k / seg)) for k in range(seg)]
    a, b, c = ring(y0, r), ring(y1, r), ring((y1 + tip) / 2 + 2, r * 0.75)
    ins = (0, (y0 + y1) / 2, z)
    for k in range(seg):
        j = (k + 1) % seg
        s.face([a[k], a[j], b[j], b[k]], "bulb", ins)
        s.face([b[k], b[j], c[j], c[k]], "bulb", ins)
        s.face([c[k], c[j], (0, tip, z)], "bulb", ins)

def platform(s):
    """Plataforma comun (F-110 y F-100): casco, bulbo, cabrestantes y bolardos."""
    s.hull(Y_BOW, Y_STERN, HB, deck, DRAFT, bow_len=165, stem_rake=0.19, flare=0.10, bow_fine=0.95)
    bulb(s)
    for x in (-12, 12):
        for y in (-215, -195):
            s.cylinder((x, y, deck(y)), (x, y, deck(y) + 1.6), 0.9, "dark", seg=6)
    for x in (-6, 6):
        s.cylinder((x, -200, deck(-200)), (x, -200, deck(-200) + 2.2), 2.0, "super", seg=8)
    for x in (-20, 20):
        for y in (130, 172):
            s.cylinder((x, y, 17), (x, y, 18.4), 0.9, "dark", seg=6)

def flag(s, base, length=8.0, height=5.4):
    """Bandera de España pequeña colgada de un pico que sale hacia popa desde 'base' (dos caras, una por banda)."""
    x0, y, z = base
    s.cylinder((0, y + 0.5, z), (0, y + length + 1, z + 0.8), 0.35, "antenna", seg=4)
    fy0, fy1, fz0, fz1 = y + length + 1, y + 2 * length + 1, z + 0.8, z + 0.8 - height
    for sx, key in ((1, "flag_s"), (-1, "flag_p")):
        x = sx * 0.15
        s.face([(x, fy0, fz1), (x, fy1, fz1), (x, fy1, fz0), (x, fy0, fz0)], "flag", (-sx, (fy0 + fy1) / 2, (fz0 + fz1) / 2), chart=key)

def build():
    s = sg.Ship()
    platform(s)
    # --- cañon de 127 mm: pequeño y adelantado. Va atado al casco (hueso 0): los huesos del cañon de la plantilla
    #     estan mas a popa y al animarse lo harian girar alrededor de otro punto
    yg = -155.0; zg = deck(yg)
    s.cylinder((0, yg, zg - 1), (0, yg, zg + 1.8), 6.5, "super", seg=10)                        # pedestal
    s.obox((0, yg + 0.5, zg + 4.6), (5.4, 8.2, 2.9), "gun", inset=0.3)                          # torre facetada
    s.cylinder((0, yg - 8, zg + 4.3), (0, yg - 22, zg + 4.8), 0.9, "gun", seg=6)                 # tubo (corto)
    s.cylinder((0, yg - 12, zg + 4.4), (0, yg - 16, zg + 4.5), 1.3, "gun", seg=6)                # freno de boca
    # --- VLS Mk41 (16 celdas) con su brazola, separado del puente
    s.prism(-11, 11, -134, -113, deck(-123) - 1, deck(-123) + 2.0, "vls", inset=0.0, faces_kind={"top": "vls_top"})
    # --- bloque del puente: dos cubiertas, alerones y ventanas
    s.prism(-W, W, -82, -22, D, D + 12, "super", inset=0.06, inset_y=0.02, faces_kind={"left": "flush", "right": "flush"})
    s.prism(-22, 22, -80, -26, D + 12, D + 22, "super", inset=0.10, inset_y=0.04, faces_kind={"front": "bridge_front"})
    for sx in (-1, 1):                                                                           # alerones del puente
        s.prism(min(sx * 22, sx * 29), max(sx * 22, sx * 29), -80, -72, D + 17, D + 21, "super", top=True)
    # --- mastil integrado (como en la F-111): la aguja arranca de abajo y su cara de popa sube de un tiron hasta el
    #     remate; por delante, un bloque mas bajo y ancho con las caras del SPY-7 forma el escalon
    s.prism(-11, 11, -60, -32, D + 22, D + 100, "spire", inset=0.84, inset_y=0.86, faces_kind={"top": "dark_top"})
    s.prism(-15.5, 15.5, -75, -41, D + 22, D + 57, "mast", inset=0.22, inset_y=0.20, faces_kind={"top": "super_top", "back": "spire"})
    s.prism(-2.2, 2.2, -48.5, -43.5, D + 100, D + 102, "dark", inset=0.0, inset_y=0.0)            # remate
    s.prism(-4.9, 4.9, -51.9, -40.1, D + 76, D + 77.5, "dark", inset=0.0, inset_y=0.0)           # franja oscura de la aguja (a ras)
    # --- bandera de España: pequeña, en un pico a popa de la aguja (dos caras, una por banda)
    zf_ = D + 80; yr = -32 - 12.04 * (zf_ - (D + 22)) / 78                                   # cara de popa de la aguja
    flag(s, (0, yr, zf_))
    # --- superestructura central (dos niveles) y bandas de botes
    s.prism(-W, W, -22, -8, D, D + 10, "super", inset=0.04, inset_y=0.0, faces_kind={"left": "flush", "right": "flush"})
    s.prism(-24, 24, -8, 16, D, D + 10, "super", inset=0.0, inset_y=0.0)                     # nicho de los botes
    s.prism(-W, W, 16, 92, D, D + 10, "super", inset=0.04, inset_y=0.0, faces_kind={"left": "flush", "right": "flush"})
    s.prism(-22, 22, -20, 88, D + 10, D + 18, "super", inset=0.08, inset_y=0.02)
    for sx in (-1, 1):
        s.boat((sx * 27.8, 4, D + 3.5), 20, 6.5, 3.2)                                            # semirrigidos en su nicho
        s.obox((sx * 29.5, -4, D + 9), (0.6, 0.6, 4), "dark"); s.obox((sx * 29.5, 12, D + 9), (0.6, 0.6, 4), "dark")   # pescantes
        for k in range(3):                                                                       # balsas salvavidas
            y = 54 + k * 8
            s.cylinder((sx * 26.5, y - 2.5, D + 13), (sx * 26.5, y + 2.5, D + 13), 2.0, "raft", seg=6)
    # --- lanzadores NSM: dos bloques de cuatro tubos cruzados, inclinados
    for sx, yaw in ((-1, 25), (1, -25)):
        s.obox((sx * 9, 2, D + 22), (6.5, 9, 2.6), "dark", yaw=yaw, pitch=12)
    # --- chimenea con escapes
    s.prism(-11, 11, 18, 50, D + 18, D + 38, "funnel", inset=0.25, inset_y=0.15, faces_kind={"top": "funnel_top"})
    for y in (28, 40):
        s.cylinder((0, y, D + 37), (0, y, D + 42), 2.4, "dark", seg=8)
    # --- mastil de popa con radar y cupula
    s.prism(-7, 7, 60, 74, D + 18, D + 34, "mast", inset=0.4, inset_y=0.4, faces_kind={"top": "mast_top"})
    s.obox((0, 67, D + 37), (6, 1.2, 2.5), "dark")
    s.dome((0, 67, D + 40), 2.8, "radome", seg=8)
    # --- hangar con sistema de armas en el techo
    s.prism(-W, W, 92, 124, 17.0, D + 18, "hangar", inset=0.06, inset_y=0.0, faces_kind={"back": "hangar_door", "left": "flush", "right": "flush"})
    s.cylinder((0, 108, D + 18), (0, 108, D + 21), 3.6, "super", seg=8)
    s.obox((0, 108, D + 24), (3.2, 4, 3), "gun", inset=0.2)
    s.cylinder((0, 104, D + 24), (0, 94, D + 24.5), 0.6, "dark", seg=4)
    return s

def make_extra(numeral, deck_number, vls_grid=(4, 4)):
  def extra(img, d, charts, density, to_px):
      font = lambda h: ImageFont.truetype(sg.FONT, max(6, int(h)))
      rnd = random.Random(111)
      DARK, WIN, WHITE = (34, 38, 42, 255), (26, 32, 38, 255), (226, 226, 222, 255)
      for c in charts:
          for f in c["faces"]:
              k = f["kind"]; poly = [to_px(c, p) for p in f["pts"]]
              xs = [p[0] for p in poly]; ys = [p[1] for p in poly]
              x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys); w, h = x1 - x0, y1 - y0
              vert = abs(f["n"][2]) < 0.6
              if k == "bridge_front":                       # ventanas del puente
                  n = max(3, int(w / (3.2 * density)))
                  for i in range(n):
                      a = x0 + w * (0.06 + 0.88 * i / n); b = a + w * 0.88 / n * 0.8
                      d.polygon([(a, y0 + h * 0.18), (b, y0 + h * 0.18), (b, y0 + h * 0.5), (a, y0 + h * 0.5)], fill=WIN)
              elif k == "mast" and vert:                    # caras del radar SPY-7: panel octogonal con rejilla
                  cx, cy = (x0 + x1) / 2, y0 + h * 0.45; r = min(w, h) * 0.3
                  oct_ = [(cx + r * math.cos(math.pi / 8 + i * math.pi / 4), cy + r * math.sin(math.pi / 8 + i * math.pi / 4)) for i in range(8)]
                  d.polygon(oct_, fill=(78, 82, 86, 255), outline=(52, 54, 58, 255))
                  for i in range(1, 5):
                      d.line((cx - r * 0.8, cy - r + i * r * 0.4, cx + r * 0.8, cy - r + i * r * 0.4), fill=(66, 70, 74, 255))
              elif k == "vls_top":                           # 16 celdas
                  for i in range(4):
                      for j in range(4):
                          cx = x0 + (i + 0.5) * w / 4; cy = y0 + (j + 0.5) * h / 4; rr = min(w, h) / 10
                          d.rectangle((cx - rr, cy - rr, cx + rr, cy + rr), fill=(92, 95, 98, 255), outline=(48, 50, 52, 255))
              elif k == "hangar_door":                       # puerta de persiana
                  a, b = x0 + w * 0.14, x1 - w * 0.14
                  d.rectangle((a, y0 + h * 0.12, b, y1 - 1), fill=(118, 121, 121, 255), outline=(70, 72, 74, 255))
                  for i in range(1, 9):
                      yy = y0 + h * 0.12 + (h * 0.88) * i / 9; d.line((a, yy, b, yy), fill=(98, 101, 101, 255))
              elif k == "dark_top" or k == "funnel_top":
                  d.polygon(poly, fill=(32, 32, 34, 255))
              elif k in ("super", "hangar", "funnel") and vert and w > 14 * density / 2 and h > 6 * density / 2:
                  # puertas estancas y portillos repartidos por los mamparos
                  nd = int(w / (24 * density))
                  for i in range(nd):
                      if rnd.random() < 0.55:
                          cx = x0 + w * (i + 0.5) / max(1, nd); dw, dh = 2.4 * density, min(h * 0.8, 5.5 * density)
                          d.rounded_rectangle((cx - dw / 2, y1 - dh - 1, cx + dw / 2, y1 - 1), radius=max(1, int(density * 0.6)), fill=(116, 119, 118, 255), outline=(60, 62, 64, 255))
                  if h > 9 * density:
                      for i in range(int(w / (6 * density))):
                          if rnd.random() < 0.35:
                              cx = x0 + (i + 0.5) * 6 * density; cy = y0 + h * 0.3; r = 0.6 * density
                              d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=WIN)
              elif k == "bulb":
                  d.polygon(poly, fill=(148, 46, 40, 255))
              elif k == "spy":                               # panel octogonal del SPY-1D
                  cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; r = min(w, h) * 0.45
                  oct_ = [(cx + r * math.cos(math.pi / 8 + i * math.pi / 4), cy + r * math.sin(math.pi / 8 + i * math.pi / 4)) for i in range(8)]
                  d.polygon(oct_, fill=(84, 88, 92, 255), outline=(52, 54, 58, 255))
              elif k == "raft":
                  d.line((x0, (y0 + y1) / 2, x1, (y0 + y1) / 2), fill=(170, 170, 165, 255))
      # --- casco: flotacion, numeral, ancla, marcas de calado, portillos
      for key, side in (("hull_s", 1), ("hull_p", -1)):
          c = sg.chart(charts, key)
          for f in c["faces"]:                              # obra viva roja (antiincrustante)
              if max(p[2] for p in f["pts"]) <= 0.01:
                  d.polygon([to_px(c, p) for p in f["pts"]], fill=(148, 46, 40, 255))
          xa = c["px"]; xb = c["px"] + c["w"]
          d.rectangle((xa, to_px(c, (0, 0, 2.2))[1], xb, to_px(c, (0, 0, 0))[1]), fill=(30, 30, 32, 255))   # franja negra de flotacion
          X = side * HB
          cx, cy = to_px(c, (X, Y_BOW + 0.17 * (Y_STERN - Y_BOW), 14.5))
          d.text((cx, cy), numeral, fill=(28, 28, 30, 255), font=font(10.5 * density), anchor="mm")
          # ancla en su escoben, delante del numeral
          ax, ay = to_px(c, (X, Y_BOW + 0.07 * (Y_STERN - Y_BOW), 19))
          r = 2.2 * density; d.ellipse((ax - r, ay - r * 0.8, ax + r, ay + r * 0.8), fill=(46, 48, 50, 255))
          d.line((ax, ay + r * 0.6, ax, ay + r * 2.2), fill=(46, 48, 50, 255), width=max(1, int(density * 0.7)))
          # marcas de calado (proa y popa)
          for yk in (Y_BOW + 0.045 * (Y_STERN - Y_BOW), Y_STERN - 6):
              for zk in range(2, 12, 3):
                  px, py = to_px(c, (X, yk, zk))
                  d.line((px - density, py, px + density, py), fill=WHITE, width=max(1, int(density * 0.5)))
          # junta de la cubierta y fila de portillos a media altura
          for yk in range(int(Y_BOW + 150), int(Y_STERN - 110), 12):
              if rnd.random() < 0.4:
                  px, py = to_px(c, (X, yk, 11.0)); r = 0.55 * density
                  d.ellipse((px - r, py - r, px + r, py + r), fill=(40, 44, 48, 255))
      # --- cubierta: pasillos, cubierta de vuelo con circulo, linea, trincas y nombre
      t = sg.chart(charts, "deck")
      cx, cy = to_px(t, (0, 150, 17)); r = 20 * density
      d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=WHITE, width=max(2, int(density * 1.1)))
      d.line((*to_px(t, (0, 124, 17)), *to_px(t, (0, 182, 17))), fill=WHITE, width=max(2, int(density)))
      d.line((*to_px(t, (-12, 177, 17)), *to_px(t, (12, 177, 17))), fill=WHITE, width=max(2, int(density)))
      for gx in range(-18, 19, 6):
          for gy in range(130, 176, 6):
              px, py = to_px(t, (gx, gy, 17)); d.point((px, py), fill=(60, 62, 64, 255))
      for sx in (-1, 1):                                  # franjas de seguridad en los bordes
          d.line((*to_px(t, (sx * 26.5, 125, 17)), *to_px(t, (sx * 26.5, 182, 17))), fill=(200, 200, 196, 255), width=max(1, int(density * 0.6)))
      d.text(to_px(t, (0, 178.5, 17)), deck_number, fill=WHITE, font=font(4.5 * density), anchor="mm")
      c = sg.chart(charts, "transom")                     # numero en el espejo de popa
      tx, ty = to_px(c, (0, Y_STERN, 9.0))
      d.text((tx, ty), numeral, fill=(28, 28, 30, 255), font=font(7.5 * density), anchor="mm")
      for key in ("flag_s", "flag_p"):                    # rojo - amarillo (doble) - rojo
          c = next((c for c in charts if c["key"] == key), None)
          if c is None: continue
          x0, y0, w, h = c["px"], c["py"], c["w"], c["h"]
          d.rectangle((x0 - 1, y0 - 1, x0 + w + 1, y0 + h + 1), fill=(198, 11, 30, 255))
          d.rectangle((x0 - 1, y0 + h * 0.25, x0 + w + 1, y0 + h * 0.75), fill=(255, 196, 0, 255))
  return extra

extra = make_extra(NUMERAL, "111")
