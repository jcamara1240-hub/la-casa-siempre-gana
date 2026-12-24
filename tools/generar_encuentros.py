"""Las salas de encuentro y todo lo que se toca: los puestos de la sala, los personajes en grande y
los fondos del panel (scripts/panel_evento.gd), las cajas fuertes, la moneda que se lanza, el tendero,
el cofre, el pedestal, las mesas...

Con las herramientas de generar_retratos.py. Los bustos miran a la derecha, hacia lo que te dicen.

Uso:  python tools/generar_encuentros.py
"""
import math
import random

import numpy as np
from PIL import Image

import generar_personajes as gp
from generar_personajes import ABRIGO, CANAS, MADERA, hoja, v
from generar_retratos import (AZUL, BLANCO, CIELO, CREMA, FIELTRO, GRANA, GRIS, LATON, MENTA, METAL, NARANJA, NEGRO,
                              ORO, PAPEL, PIEL, RAIZ, ROJO, SANGRE, SEDA, TINTA, TRAJE, UNIFORME, VERDE, VINO,
                              Retrato, _cabeza, _mirada, _nariz, engorda, mezcla, rgb, suave, tira)

ENC = RAIZ / "assets/encuentros"
OBJ = RAIZ / "assets/objetos"


def guardar(img, ruta):
    ruta.parent.mkdir(parents=True, exist_ok=True)
    if ruta.exists():
        with Image.open(ruta) as viejo:
            if viejo.size == img.size and viejo.convert("RGBA").tobytes() == img.convert("RGBA").tobytes():
                return
    img.save(ruta, optimize=True)


def imagen(r):
    return Image.fromarray(r.a)


def punto(r, x, y, c, an=1, al=1):
    r.tinta(r.caja(x, y, an, al), c)


# ================================================================ los bustos (320x300, 10 fotogramas)
def trilero(g):
    r = Retrato()
    t = suave(g)
    r.pieza(r.poli((96, 210), (224, 210), (292, 246), (306, 300), (10, 300), (26, 246)), PAPEL, 3, (-9, -6), (4, 4))
    cuerpo = r.poli((96, 210), (224, 210), (292, 246), (306, 300), (10, 300), (26, 246))
    for y in range(222, 300, 24):
        r.tinta(cuerpo & r.caja(0, y, 320, 12), ROJO)
        r.tinta(cuerpo & r.caja(210, y, 110, 12), VINO)
    r.pieza(r.poli((112, 206), (210, 206), (196, 236), (162, 250), (126, 236)), SANGRE, 3, (-4, -5), (3, 3))
    r.pieza(r.poli((150, 236), (174, 236), (190, 276), (160, 262), (136, 280)), SANGRE, 2, (-3, -4), (2, 2))
    _cabeza(r)
    # Un ojo guiñado cuando se ríe
    if g < 0.55:
        _mirada(r, 130, VERDE, 17, 14, 4)
    else:
        r.ojo(146, 130, 17, 14, 4, VERDE, (0.25, 0.08), r=8, cierre=0.3)
        r.ceja(146, 108, 23, 4, 9)
        r.trazo([(182, 132), (198, 126), (214, 132)], NEGRO, 5)
        r.ceja(198, 112, 21, -3, 9)
    _nariz(r)
    r.boca(r.poli((146, 178), (206, 172 - 6 * t), (198, 184 + 12 * t), (156, 190 + 10 * t)), 7, 8, picos=False)
    r.tinta(r.caja(176, 176, 8, 9), ORO)
    for s in ((178, 168, 146, 176, 130, 164), (184, 168, 212, 172, 226, 158)):
        r.trazo([s[:2], s[2:4], s[4:]], NEGRO, 7)
    # Boina
    r.pieza(r.poli((84, 104), (64, 74), (96, 34), (168, 20), (232, 40), (246, 72), (226, 88), (150, 84)), TINTA, 3, (-9, -9), (5, 5))
    r.pieza(r.poli((88, 108), (100, 82), (226, 76), (228, 92), (150, 94)), TINTA, 3, (-3, -5), (2, 3))
    r.pieza(r.caja(152, 12, 8, 14, 3), TINTA, 3, None, (2, 2))
    # El cubilete: lo levanta y ahí está la moneda
    y = mezcla(236, 176, t)
    if t > 0.1:
        r.pieza(r.elipse(262, 276, 24, 9), LATON, 3, (-4, -3), (2, 2))
        r.tinta(r.elipse(262, 275, 14, 5), "a8642c")
    r.pieza(r.poli((242, y - 6), (284, y - 6), (298, y + 50), (228, y + 50)), GRANA, 3, (-7, -4), (4, 3))
    r.pieza(r.caja(224, y + 44, 78, 13, 3), LATON, 3, (-3, -4), (2, 2))
    r.palo(263, y + 22, 9, "d", ORO)
    r.mano(262, y - 14, math.pi / 2, 1.05, PIEL, 0.35)
    r.contraluz(ORO)
    return r


def maquina(g):
    r = Retrato()
    t = suave(g)
    n = int(g * 9)
    r.pieza(r.poli((60, 60), (260, 60), (272, 300), (48, 300)), TRAJE, 3, (-12, 0), (6, 4))
    r.pieza(r.caja(74, 6, 172, 60, 18), LATON, 3, (-7, -8), (4, 4))
    r.tinta(r.caja(88, 18, 144, 36, 8), NEGRO)
    for i in range(5):
        r.palo(106 + i * 27, 36, 11, "d", (ORO if (i + n) % 2 else ROJO))
    for i in range(10):
        for x in (68, 252):
            r.tinta(r.elipse(x + (0 if x < 100 else i * 0.6), 80 + i * 22, 5, 5), ORO if (i + n) % 2 else CREMA)
    # La pantalla es la cara
    r.pieza(r.caja(84, 76, 152, 92, 12), METAL, 3, (-5, -6), (3, 3))
    r.tinta(r.caja(92, 84, 136, 76, 8), "0e2a3a")
    r.tinta(r.caja(92, 84, 136, 76, 8) & ~r.caja(96, 90, 140, 80, 8), "1c4a5c")
    for s in (-1, 1):
        x = 160 + s * 32
        if g > 0.6:
            r.tinta(r.elipse(x, 114, 17, 17), ORO)
            r.tinta(r.elipse(x, 114, 11, 11), "a8642c")
            r.tinta(r.caja(x - 3, 106, 6, 17), ORO)
        else:
            m = r.elipse(x, 116, 17, 15) & r.poli((x - 26, 104 - s * -6), (x + 26, 104 + s * -6), (x + 26, 160), (x - 26, 160))
            r.tinta(m, MENTA)
            r.tinta(r.elipse(x + 5, 119, 6, 7) & m, "0e2a3a")
    r.trazo([(130, 142), (146, 150 + 3 * t), (174, 150 + 3 * t), (192, 140)], MENTA, 5)
    for y in range(86, 160, 5):
        r.tinta(r.caja(92, y, 136, 1), NEGRO, 80)
    # La ranura y la bandeja
    r.pieza(r.caja(118, 180, 84, 26, 6), METAL, 3, (-4, -5), (3, 3))
    r.tinta(r.caja(128, 190, 64, 7, 3), NEGRO)
    for x, c in ((96, SANGRE), (222, FIELTRO)):
        r.pieza(r.elipse(x, 194, 13, 13 - (3 if n % 3 == 0 else 0)), c, 3, (-4, -5), (3, 3))
    r.pieza(r.caja(82, 226, 156, 50, 8), LATON, 3, (-5, -6), (3, 3))
    r.tinta(r.caja(92, 234, 136, 36, 5), NEGRO)
    for i in range(int(4 + 12 * t)):
        r.moneda(102 + (i * 53) % 118, 264 - (i // 6) * 9, 10, 0.3 * (i % 3))
    # La moneda gigante que lanza
    y = mezcla(196, 118, math.sin(min(g, 1.0) * math.pi))
    r.moneda(280, y, 26, g * 9)
    r.contraluz(MENTA)
    return r


def prestamista(g):
    r = Retrato()
    t = suave(g)
    r.pieza(r.poli((84, 206), (232, 206), (306, 244), (320, 300), (0, 300), (14, 244)), ABRIGO, 3, (-10, -7), (5, 5))
    r.pieza(r.poli((134, 206), (200, 206), (182, 300), (150, 300)), PAPEL, 2, (-5, 0), (2, 0))
    r.pieza(r.poli((156, 226), (176, 226), (186, 300), (148, 300)), LATON, 2, (-4, 0), (2, 0))
    # Cuello de pieles
    for q in (((112, 196), (58, 222), (70, 276), (112, 300), (146, 262)), ((214, 196), (268, 220), (260, 276), (222, 300), (184, 262))):
        r.pieza(r.poli(*q), CANAS, 3, (-7, -8), (4, 4))
    for x, y in ((84, 232), (100, 258), (116, 226), (92, 282), (236, 232), (222, 258), (208, 226), (232, 282)):
        r.trazo([(x, y), (x + 4, y + 10)], "6c6474", 3)
    _cabeza(r)
    # Papada, perilla y sonrisa de tiburón
    r.pieza(r.poli((126, 186), (206, 180), (198, 214), (162, 222), (130, 212)), PIEL, 0, (-6, -8), None)
    r.boca(r.poli((140, 174), (212, 164 - 6 * t), (204, 180 + 10 * t), (152, 188 + 8 * t)), 8, 9, picos=False)
    r.tinta(r.caja(166, 172, 9, 10) | r.caja(184, 170, 9, 9), ORO)
    _nariz(r)
    r.pieza(r.poli((168, 196), (190, 194), (180, 214)), TINTA, 2, (-2, -3), (2, 2))
    # Gafas redondas, oscuras
    r.linea((98, 126), (126, 126), NEGRO, 6)
    for x, an in ((146, 25), (202, 21)):
        m = r.elipse(x, 128, an, 23)
        r.pieza(m, TINTA, 4, (-5, -5), (3, 3))
        z = -34 + 80 * g
        r.tinta(r.poli((x + z - 5, 100), (x + z + 7, 100), (x + z - 9, 156), (x + z - 21, 156)) & m, "c8c0d4")
    r.linea((170, 124), (182, 124), NEGRO, 6)
    r.ceja(146, 98, 26, 6, 9)
    r.ceja(200, 98, 22, -6, 9)
    # Sombrero
    r.pieza(r.poli((96, 80), (92, 22), (126, 6), (160, 16), (196, 4), (226, 20), (222, 78)), ABRIGO, 3, (-9, -6), (5, 5))
    r.tinta(r.poli((95, 58), (223, 56), (222, 74), (96, 76)), "7a5aa0")
    r.pieza(r.poli((54, 72), (100, 82), (164, 86), (226, 80), (270, 66), (244, 96), (164, 102), (80, 98)), ABRIGO, 3, (-4, -7), (3, 4))
    # El fajo, que abre en abanico
    x, y = 262, mezcla(268, 236, t)
    r.pieza(r.capsula((236, 320), (x, y + 20), 24, 18), ABRIGO, 3, (-6, -4), (3, 3))
    for i in range(5):
        a = -0.2 + (i - 2) * mezcla(0.05, 0.3, t)
        cx, cy = x + math.sin(a) * 50, y - math.cos(a) * 46
        r.pieza(r.girada(cx, cy, 34, 62, a), FIELTRO, 2, (-3, -3), (2, 2))
        r.tinta(r.elipse(cx, cy, 9, 9), MENTA)
        r.tinta(r.elipse(cx, cy, 4, 5), VERDE)
    r.mano(x, y, -1.5, 1.0, PIEL, 0.1)
    r.pieza(r.elipse(x + 9, y - 2, 6, 6), LATON, 2, (-2, -2), (1, 1))
    r.contraluz("b48cdc")
    return r


def camarera(g):
    r = Retrato()
    t = suave(g)
    r.pieza(r.poli((90, 50), (222, 44), (252, 120), (256, 236), (222, 262), (100, 266), (62, 240), (66, 120)), TINTA, 3, (-10, -10), (6, 6))
    r.pieza(r.poli((112, 218), (208, 218), (276, 250), (294, 300), (22, 300), (44, 250)), PAPEL, 3, (-9, -6), (4, 4))
    r.pieza(r.poli((108, 224), (146, 234), (162, 300), (80, 300)), GRANA, 3, (-5, 0), (3, 2))
    r.pieza(r.poli((212, 224), (178, 234), (162, 300), (242, 300)), GRANA, 3, (-5, 0), (3, 2))
    for y in (262, 284):
        r.pieza(r.elipse(148, y, 4, 4), LATON, 1, None, (1, 1))
    _cabeza(r, 0, 0, 0.93)
    if g < 0.6:
        _mirada(r, 131, VERDE, 18, 15, 3, g=6)
    else:
        r.ojo(146, 131, 18, 15, 3, VERDE, (0.25, 0.08), r=9, cierre=0.3)
        r.trazo([(182, 130), (198, 138), (214, 130)], NEGRO, 5)
    for x, s in ((146, -1), (198, 1)):
        r.linea((x + s * 17, 126), (x + s * 27, 118), NEGRO, 4)
    _nariz(r, 1, 0)
    r.tinta(r.elipse(128, 160, 14, 8), "ff7a78", 140)
    r.pieza(r.poli((156, 178), (178, 172), (186, 175), (194, 171), (214, 172 - 5 * t), (196, 189 + 3 * t), (172, 191 + 3 * t)), SANGRE, 2, (-3, -4), (2, 2))
    r.trazo([(160, 179), (186, 180), (209, 174 - 4 * t)], CREMA, 3)
    # Flequillo recto y cofia
    r.pieza(r.poli((82, 176), (76, 92), (108, 48), (170, 34), (226, 52), (242, 104), (236, 150), (222, 108), (112, 110), (104, 180)), TINTA, 3, (-8, -9), (5, 5))
    r.trazo([(94, 104), (108, 72), (142, 54)], "7a5aa0", 5)
    r.pieza(r.poli((100, 56), (112, 28), (134, 40), (154, 18), (176, 36), (200, 22), (216, 52), (160, 42)), PAPEL, 3, (-4, -5), (3, 3))
    r.pieza(r.poli((160, 236), (126, 222), (128, 252)), TINTA, 2, (-3, -4), (2, 2))
    r.pieza(r.poli((162, 236), (196, 222), (194, 252)), TINTA, 2, (-3, -4), (2, 2))
    r.pieza(r.elipse(102, 166, 6, 9), LATON, 2, (-2, -2), (1, 1))
    # Sirve: la botella se inclina y la copa se llena
    gx, gy = 272, 246
    lleno = suave((g - 0.3) / 0.7)
    r.pieza(r.caja(gx - 5, gy, 10, 40), PAPEL, 2, (-2, 0), (1, 0))
    copa = r.poli((gx - 28, gy - 52), (gx + 28, gy - 52), (gx + 18, gy - 8), (gx, gy + 6), (gx - 18, gy - 8))
    r.tinta(engorda(copa, 3), NEGRO)
    r.tinta(copa, "c8dce8")
    r.tinta(copa & r.caja(0, gy + 6 - 50 * lleno, 320, 100), ROJO)
    r.tinta(copa & r.caja(0, gy + 6 - 50 * lleno, 320, 4), "ff7a78")
    r.tinta(copa & r.caja(gx - 22, gy - 50, 5, 34), BLANCO)
    bx, by = mezcla(214, 226, suave(g / 0.4)), mezcla(232, 176, suave(g / 0.4))
    a = mezcla(-1.1, 0.3, suave(g / 0.4))

    def en(u, w):
        return (bx + u * math.cos(a) - w * math.sin(a), by + u * math.sin(a) + w * math.cos(a))

    if 0.35 < g:
        r.trazo([(gx - 2, by + 12), (gx, gy - 6)], ROJO, 5)
    r.pieza(r.poli(en(-34, -15), en(18, -15), en(32, -6), en(32, 6), en(18, 15), en(-34, 15)), FIELTRO, 3, (-4, -5), (3, 3))
    r.pieza(r.poli(en(32, -6), en(56, -5), en(56, 5), en(32, 6)), FIELTRO, 3, (-2, -3), (1, 2))
    r.tinta(r.poli(en(-24, -14), en(4, -14), en(4, 14), en(-24, 14)), CREMA)
    r.pieza(r.capsula((222, 316), (bx - 12, by + 26), 22, 15), PAPEL, 3, (-6, -4), (3, 3))
    r.mano(*en(-10, 6), a - 1.2, 0.95, PIEL, 0.1)
    r.contraluz(CIELO)
    return r


def mendigo(g):
    r = Retrato()
    t = suave(g)
    r.pieza(r.poli((92, 214), (226, 214), (294, 250), (306, 300), (10, 300), (26, 250)), TRAJE, 3, (-10, -7), (5, 5))
    r.pieza(r.poli((60, 262), (102, 256), (106, 296), (64, 300)), COLOR_PARCHE, 2, (-3, -4), (2, 2))
    for q in ((60, 262, 56, 270), (80, 258, 79, 266), (102, 256, 106, 264)):
        r.linea(q[:2], q[2:], CREMA, 2)
    _cabeza(r)
    # Barbaza
    r.pieza(r.poli((98, 146), (122, 162), (168, 168), (220, 154), (228, 186), (216, 232), (184, 264), (146, 266), (112, 236), (96, 190)), CANAS, 3, (-9, -10), (5, 5))
    for i in range(7):
        r.trazo([(116 + i * 15, 190), (120 + i * 13, 216), (130 + i * 10, 240)], "8c8494" if i % 2 else "d8d0c8", 3)
    r.boca(r.poli((148, 178), (204, 174 - 4 * t), (194, 186 + 12 * t), (158, 188 + 12 * t)), 6, 7, abajo=False, picos=False)
    # Ojos de pena, que se alegran
    for x, s in ((146, 1), (198, -1)):
        if g < 0.6:
            r.ojo(x, 130, 17, 15, -5 * s, AZUL, (0.2, -0.05), r=9, cierre=0.12)
            r.ceja(x, 108, 22, -7 * s, 10, "d8d0c8")
        else:
            r.trazo([(x - 16, 134), (x, 124), (x + 16, 134)], NEGRO, 6)
            r.ceja(x, 106, 22, -4 * s, 10, "d8d0c8")
    r.pieza(r.elipse(190, 154, 17, 14), ("d63d4f", "ff7a78", "ffb0a8"), 3, (-4, -5), (3, 3))
    # Gorro de lana y bufanda
    r.pieza(r.poli((86, 98), (92, 44), (130, 16), (190, 14), (226, 40), (234, 90)), CANAS, 3, (-9, -9), (5, 5))
    r.pieza(r.poli((78, 88), (242, 80), (244, 106), (80, 116)), ("4a4456", "6c6474", "a89a8e"), 3, (-3, -6), (2, 3))
    for x in range(92, 240, 15):
        r.linea((x, 88), (x + 1, 110), "4a4456", 3)
    r.pieza(r.elipse(158, 12, 17, 14), SANGRE, 3, (-4, -5), (3, 3))
    r.pieza(r.poli((90, 226), (120, 250), (164, 264), (210, 248), (234, 222), (240, 246), (208, 276), (160, 288), (112, 274), (84, 248)), SANGRE, 3, (-5, -7), (4, 4))
    # El perro, que asoma
    y = 246 - 10 * t
    r.pieza(r.poli((34, y - 22), (24, y - 50), (46, y - 38), (72, y - 38), (94, y - 50), (86, y - 20), (92, y + 24), (76, y + 60), (40, y + 60), (28, y + 24)), MADERA, 3, (-6, -7), (4, 4))
    r.tinta(r.elipse(60, y + 14, 18, 15), CREMA)
    for x in (46, 74):
        r.tinta(r.elipse(x, y - 8, 5, 6), NEGRO)
        r.tinta(r.elipse(x - 1, y - 10, 2, 2), BLANCO)
    r.tinta(r.elipse(60, y + 6, 7, 5), NEGRO)
    r.trazo([(50, y + 16), (60, y + 20), (70, y + 16)], NEGRO, 3)
    if t > 0.2:
        r.pieza(r.elipse(62, y + 26, 6, 9 * t), SANGRE, 2, (-1, -2), (1, 1))
    # El bote
    x, yy = 258, 262 - 10 * t
    r.pieza(r.capsula((230, 322), (x - 6, yy + 22), 22, 16), TRAJE, 3, (-6, -4), (3, 3))
    for i in range(int(1 + 5 * t)):
        r.moneda(x - 12 + i * 7, yy - 44 - (i % 3) * 13 * t, 8, i + g * 7)
    r.pieza(r.poli((x - 26, yy - 40), (x + 26, yy - 40), (x + 22, yy + 14), (x - 22, yy + 14)), METAL, 3, (-6, -5), (4, 4))
    r.tinta(r.poli((x - 25, yy - 24), (x + 25, yy - 24), (x + 24, yy - 6), (x - 24, yy - 6)), ROJO)
    r.mano(x - 4, yy + 8, -1.3, 0.95, PIEL, 0.0)
    r.contraluz(NARANJA)
    return r


COLOR_PARCHE = ("1c3c70", "2e6fb0", "6fc3e8")
PALIDO = ("9c8c94", "d8ccc8", "f7f0e4")


def coleccionista(g):
    r = Retrato()
    t = suave(g)
    r.pieza(r.poli((92, 214), (228, 214), (290, 238), (312, 300), (6, 300), (30, 238)), TRAJE, 3, (-10, -7), (5, 5))
    r.pieza(r.poli((130, 214), (200, 214), (166, 296)), PAPEL, 2, (-5, 0), (2, 0))
    r.pieza(r.poli((138, 210), (196, 210), (188, 238), (166, 250), (146, 238)), SANGRE, 3, (-4, -5), (3, 3))
    for q in (((106, 210), (58, 232), (96, 268), (150, 300)), ((222, 210), (264, 230), (232, 268), (184, 300))):
        r.pieza(r.poli(*q), UNIFORME, 3, (-5, -5), (3, 3))
    r.pieza(r.poli((108, 72), (212, 66), (226, 122), (216, 172), (190, 216), (160, 220), (124, 190), (104, 134)), PALIDO, 3, (-9, -9), (4, 4))
    r.pieza(r.elipse(104, 136, 11, 18), PALIDO, 2, (-3, -4), (2, 2))
    r.tinta(r.poli((120, 164), (138, 176), (134, 196), (124, 186)), PALIDO[0])
    r.ojo(146, 130, 16, 13, 5, VINO, (0.25, 0.08), r=7, cierre=0.34)
    r.ceja(146, 108, 24, 8, 7)
    r.ojo(198, 130, 15, 14, -3, VINO, (0.2, 0.05), r=7, cierre=0.22)
    r.ceja(200, 102, 21, -9, 7)
    # El monóculo
    aro = r.elipse(198, 130, 24, 24) & ~r.elipse(198, 130, 19, 19)
    r.tinta(engorda(aro, 2), NEGRO)
    r.tinta(aro, ORO)
    r.trazo([(218, 144), (232, 176), (226, 220), (238, 250)], ORO, 3)
    if 0.3 < g:
        z = -20 + 44 * (g - 0.3) / 0.7
        r.tinta(r.poli((198 + z - 4, 104), (198 + z + 5, 104), (198 + z - 7, 158), (198 + z - 16, 158)) & r.elipse(198, 130, 19, 19), BLANCO, 190)
    r.pieza(r.poli((172, 124), (182, 124), (200, 164), (168, 164)), PALIDO, 2, (-3, -3), (2, 1))
    r.trazo([(182, 172), (160, 176), (140, 166 - 4 * t)], NEGRO, 5)
    r.trazo([(186, 172), (206, 174), (222, 162 - 4 * t)], NEGRO, 5)
    r.trazo([(158, 190), (180, 194), (202, 186 - 6 * t)], NEGRO, 4)
    r.pieza(r.poli((174, 204), (192, 202), (184, 226)), TINTA, 2, (-2, -3), (2, 2))
    r.pieza(r.poli((104, 74), (94, 4), (222, 4), (212, 72)), TRAJE, 3, (-10, 0), (6, 0))
    r.tinta(r.poli((101, 50), (216, 46), (213, 64), (103, 68)), ORO)
    r.pieza(r.elipse(158, 76, 96, 13), TRAJE, 3, (-5, -7), (3, 4))
    # La carta de oro, que enseña y gira
    x, y = 262, mezcla(250, 214, t)
    r.pieza(r.capsula((236, 318), (x, y + 24), 22, 16), TRAJE, 3, (-6, -4), (3, 3))
    a = 0.12
    r.pieza(r.girada(x + 4, y - 48, 54, 78, a), LATON, 3, (-4, -5), (3, 3))
    r.tinta(r.girada(x + 4, y - 48, 42, 66, a), VINO)
    r.palo(x + 4, y - 48, 17, "d", ORO)
    for i in range(4):
        q = i * math.pi / 2 + g * 3
        r.palo(x + 4 + math.cos(q) * 40, y - 48 + math.sin(q) * 48, 3 + 4 * t, "d", BLANCO)
    r.mano(x, y, -1.4, 0.95, PAPEL, 0.1)
    r.contraluz(ORO)
    return r


# ================================================================ los fondos del panel (640x304)
def _lienzo(an=640, al=304):
    Retrato.escala = 1.0
    return Retrato(an, al)


def _luz(r, x, y, radio, color, fuerza):
    """Un foco con los bordes a saltos, como el resto del juego."""
    al, an = r.a.shape[:2]
    yy, xx = np.mgrid[0:al, 0:an]
    d = np.sqrt((xx - x) ** 2 + ((yy - y) * 1.25) ** 2) / radio
    k = np.clip(1 - d, 0, 1)
    k = np.floor(k * 7 + ((xx + yy) % 2) * 0.5) / 7 * fuerza
    r.a[..., :3] = np.clip(r.a[..., :3] + np.array(rgb(color)) * k[..., None], 0, 255).astype(np.uint8)


def _sombrea(r, desde=300, k=0.42):
    """La parte de la derecha, donde van el texto y los botones, más oscura."""
    an = r.a.shape[1]
    f = np.ones(an)
    f[desde:] = k
    f[desde - 40:desde] = np.floor(np.linspace(1, k, 40) * 8) / 8
    r.a[..., :3] = (r.a[..., :3] * f[None, :, None]).astype(np.uint8)


def fondo_trileros():
    r = _lienzo()
    r.tinta(r.caja(0, 0, 640, 304), "2a1f3d")
    azar = random.Random(3)
    for f in range(20):  # ladrillo
        for c in range(17):
            x, y = c * 40 - (f % 2) * 20, f * 15
            r.tinta(r.caja(x + 1, y + 1, 38, 13), azar.choice(("5a2c3c", "64303f", "522838", "6c3444")))
            r.tinta(r.caja(x + 1, y + 1, 38, 1), "7c4250")
    for x, y, c in ((36, 40, ORO), (230, 26, MENTA), (560, 40, ROJO)):  # carteles
        r.pieza(r.caja(x, y, 46, 62), PAPEL, 1, (-2, -2), None)
        r.tinta(r.caja(x + 6, y + 8, 34, 26), c)
        for k in range(3):
            r.tinta(r.caja(x + 8, y + 40 + k * 6, 30 - k * 6, 2), "6c6474")
    r.tinta(r.caja(0, 252, 640, 52), "1c1628")
    r.tinta(r.caja(0, 252, 640, 3), "4a3466")
    _luz(r, 170, 60, 300, "f0a040", 0.34)
    _sombrea(r)
    return r


def fondo_doble_nada():
    r = _lienzo()
    r.tinta(r.caja(0, 0, 640, 304), "3a1230")
    for i in range(24):
        a, b = i * math.tau / 24, (i + 0.5) * math.tau / 24
        r.tinta(r.poli((160, 170), (160 + math.cos(a) * 700, 170 + math.sin(a) * 700), (160 + math.cos(b) * 700, 170 + math.sin(b) * 700)), "5a1a3e")
    for f in range(6):
        for c in range(13):
            r.palo(c * 54 + (f % 2) * 27, 20 + f * 54, 7, "d", "742448")
    r.tinta(r.caja(0, 262, 640, 42), "1c1024")
    r.tinta(r.caja(0, 262, 640, 3), ORO)
    _luz(r, 160, 120, 260, "f7c64a", 0.3)
    _sombrea(r)
    return r


def fondo_prestamista():
    r = _lienzo()
    r.tinta(r.caja(0, 0, 640, 304), "241a30")
    azar = random.Random(8)
    for f in range(4):  # estanterías con lo empeñado
        y = 66 + f * 66
        for c in range(9):
            x = 14 + c * 72 + azar.randrange(12)
            q = azar.randrange(5)
            if q == 0:  # reloj
                r.pieza(r.caja(x, y - 40, 26, 38, 4), MADERA, 1, (-2, -2), (1, 1))
                r.pieza(r.elipse(x + 13, y - 24, 9, 9), PAPEL, 1, None, None)
                r.linea((x + 13, y - 24), (x + 13, y - 30), NEGRO, 1)
                r.linea((x + 13, y - 24), (x + 17, y - 22), NEGRO, 1)
            elif q == 1:  # jarrón
                r.pieza(r.elipse(x + 14, y - 16, 12, 14) | r.caja(x + 9, y - 40, 10, 16), SEDA, 1, (-3, -3), (1, 1))
            elif q == 2:  # guitarra
                r.pieza(r.capsula((x + 14, y - 16), (x + 14, y - 28), 11, 8), NARANJA_, 1, (-3, -3), (1, 1))
                r.pieza(r.caja(x + 12, y - 58, 5, 28), MADERA, 1, None, None)
                r.tinta(r.elipse(x + 14, y - 22, 3, 3), NEGRO)
            elif q == 3:  # copa
                r.pieza(r.poli((x + 2, y - 36), (x + 26, y - 36), (x + 18, y - 16), (x + 10, y - 16)) | r.caja(x + 12, y - 16, 4, 8) | r.caja(x + 6, y - 8, 16, 6), LATON, 1, (-3, -2), (1, 1))
            else:  # libros
                for k in range(4):
                    r.pieza(r.caja(x + k * 8, y - 30 - (k * 7) % 9, 7, 28 + (k * 7) % 9), (GRANA, FIELTRO, COLOR_PARCHE, LATON)[k], 1, (-1, 0), None)
        r.pieza(r.caja(0, y - 2, 640, 7), MADERA, 1, (0, -3), (0, 1))
    r.a[..., :3] = (r.a[..., :3] * 0.6).astype(np.uint8)
    for x, y in ((40, 20), (28, 40), (52, 40)):  # las tres bolas de las casas de empeño
        r.pieza(r.elipse(x, y, 11, 11), LATON, 2, (-3, -3), (2, 2))
    r.linea((40, 0), (40, 12), ORO, 2)
    _luz(r, 170, 90, 250, "8a5ad0", 0.3)
    _sombrea(r)
    return r


NARANJA_ = ("a8501c", NARANJA, "ffb070")


def fondo_barra():
    r = _lienzo()
    r.tinta(r.caja(0, 0, 640, 304), "2e1a26")
    for x in range(0, 640, 32):
        r.tinta(r.caja(x, 0, 1, 304), "42263a")
    azar = random.Random(5)
    for f in range(3):
        y = 72 + f * 70
        r.tinta(r.caja(0, y - 58, 640, 56), "3c2434")
        for c in range(26):
            x = 6 + c * 25 + azar.randrange(5)
            al = azar.randrange(24, 40)
            tonos = azar.choice((FIELTRO, GRANA, LATON, SEDA, COLOR_PARCHE, NARANJA_, PAPEL))
            r.pieza(r.caja(x, y - 2 - al, 13, al, 3) | r.caja(x + 4, y - 14 - al, 5, 16), tonos, 1, (-3, 0), (1, 1))
            r.tinta(r.caja(x + 1, y - al * 0.55, 11, 8), CREMA)
        r.pieza(r.caja(0, y - 2, 640, 7), MADERA, 1, (0, -3), (0, 1))
    r.a[..., :3] = (r.a[..., :3] * 0.72).astype(np.uint8)
    _luz(r, 160, 80, 280, "f0813c", 0.34)
    _sombrea(r, k=0.36)
    return r


def fondo_mendigo():
    r = _lienzo()
    r.tinta(r.caja(0, 0, 640, 304), "141a34")
    azar = random.Random(11)
    for _ in range(90):
        r.tinta(r.caja(azar.randrange(640), azar.randrange(120), 1, 1), azar.choice(("6c6474", CREMA)))
    for c in range(12):  # la calle de detrás del casino
        x, al = c * 58 - 10, azar.randrange(110, 200)
        r.tinta(r.caja(x, 252 - al, 54, al), azar.choice(("1e2244", "241f42", "1a1c38")))
        for q in range(al // 18):
            for k in range(4):
                if azar.random() < 0.3:
                    r.tinta(r.caja(x + 7 + k * 12, 260 - al + q * 18, 6, 9), azar.choice(("c89040", "7a5a40")))
    r.tinta(r.caja(0, 246, 640, 58), "221e34")
    r.tinta(r.caja(0, 246, 640, 4), "4a4456")
    for x in range(0, 640, 64):
        r.tinta(r.caja(x, 250, 2, 54), "16121f")
    r.pieza(r.caja(262, 40, 7, 210), TINTA, 2, None, (2, 0))  # farola
    r.pieza(r.poli((250, 42), (282, 42), (276, 14), (256, 14)), LATON, 3, (-4, -3), (2, 2))
    _luz(r, 266, 40, 240, "f7c64a", 0.42)
    for _ in range(130):  # llueve
        x, y = azar.randrange(640), azar.randrange(300)
        r.linea((x, y), (x - 3, y + 9), "3c5480", 1)
    _sombrea(r)
    return r


def fondo_caja_fuerte():
    r = _lienzo()
    r.tinta(r.caja(0, 0, 640, 304), "2c2838")
    for f in range(8):  # la pared de cajas de seguridad
        for c in range(16):
            x, y = c * 40, f * 34 - 6
            r.pieza(r.caja(x + 2, y + 2, 36, 30, 2), ("38334a", "4c465c", "6c6680"), 1, (-2, -2), (1, 1))
            r.tinta(r.elipse(x + 28, y + 17, 3, 3), "1c1628")
            r.tinta(r.caja(x + 8, y + 9, 12, 5), "8a8098")
    r.a[..., :3] = (r.a[..., :3] * 0.62).astype(np.uint8)
    r.tinta(r.caja(0, 214, 640, 90), "16121f")
    for x in range(-200, 640, 52):
        r.linea((x + 200, 214), (x, 304), "2a2438", 1)
    r.tinta(r.caja(0, 214, 640, 3), "6c6680")
    for x in (160, 320, 480):
        _luz(r, x, 120, 150, "f7d890", 0.36)
    return r


def fondo_coleccionista():
    r = _lienzo()
    r.tinta(r.caja(0, 0, 640, 304), "2e1430")
    for x in range(0, 640, 40):
        r.tinta(r.caja(x, 0, 20, 304), "36183a")
    tonos = ((ROJO, "d"), (AZUL, "p"), (VERDE, "t"), (ORO, "c"), (ROJO, "c"), (CIELO, "d"))
    for i, (x, y) in enumerate(((24, 18), (238, 26), (24, 128), (400, 20), (520, 26), (330, 26))):  # cartas enmarcadas
        r.pieza(r.caja(x, y, 58, 78), LATON, 2, (-3, -3), (2, 2))
        r.tinta(r.caja(x + 6, y + 6, 46, 66), CREMA)
        r.palo(x + 29, y + 39, 15, tonos[i][1], tonos[i][0])
    r.a[..., :3] = (r.a[..., :3] * 0.7).astype(np.uint8)
    r.tinta(r.caja(0, 250, 640, 54), "1a0c20")
    r.tinta(r.caja(0, 250, 640, 3), "a8642c")
    _luz(r, 165, 90, 260, "c86ad0", 0.3)
    _sombrea(r)
    return r


def fondo_tablon():
    r = _lienzo()
    r.tinta(r.caja(0, 0, 640, 304), "5a3020")
    for f in range(9):
        r.tinta(r.caja(0, f * 34, 640, 32), ("643624", "5c3020")[f % 2])
        for k in range(8):
            r.tinta(r.caja((k * 97 + f * 41) % 640, f * 34 + 8 + (k * 7) % 18, 40, 1), "4a2618")
    r.pieza(r.caja(110, 52, 420, 236, 4), ("8a5434", "c8794a", "e0986a"), 3, (-5, -5), (3, 3))
    r.tinta(r.caja(120, 62, 400, 216), "a86440")
    azar = random.Random(2)
    for _ in range(500):
        r.tinta(r.caja(120 + azar.randrange(398), 62 + azar.randrange(214), 2, 1), azar.choice(("9a5838", "b8724c")))
    r.a[..., :3] = (r.a[..., :3] * 0.62).astype(np.uint8)
    _luz(r, 320, 60, 330, "f0a040", 0.25)
    return r


def fondo_fantasma():
    r = _lienzo()
    r.tinta(r.caja(0, 0, 640, 304), "0e1a30")
    azar = random.Random(21)
    for _ in range(70):
        r.tinta(r.caja(azar.randrange(640), azar.randrange(130), 1, 1), "6fc3e8")
    r.tinta(r.elipse(60, 50, 26, 26), "c8dce8")
    r.tinta(r.elipse(70, 44, 24, 24), "0e1a30")
    for i, (x, al) in enumerate(((10, 84), (96, 66), (228, 92), (326, 70), (430, 90), (540, 74))):  # lápidas de naipe
        r.pieza(r.caja(x, 246 - al, 62, al + 10, 16), ("1c2c4c", "2c4468", "4a6c94"), 2, (-3, -3), (2, 2))
        r.palo(x + 31, 246 - al * 0.55, 13, "pctd"[i % 4], "14203a")
    for f in range(4):  # niebla
        for c in range(16):
            r.tinta(r.elipse(c * 46 + (f % 2) * 20, 262 + f * 14, 44, 13), ("1e3456", "284468", "1e3456", "182a48")[f])
    _luz(r, 165, 150, 250, "4aa0e0", 0.3)
    _sombrea(r, k=0.5)
    return r


# ================================================================ las piezas del panel
def moneda_mesa():
    """Una moneda tumbada, para la mesa y los montones."""
    r = _lienzo(32, 18)
    r.tinta(r.elipse(16, 10, 15, 7) | r.elipse(16, 7, 15, 7), NEGRO)
    r.tinta(r.elipse(16, 10, 14, 6), "a8642c")
    r.tinta(r.elipse(16, 7, 14, 6), ORO)
    r.tinta(r.elipse(16, 7, 11, 4.4), "e0a038")
    r.tinta(r.elipse(16, 7, 10, 3.6), ORO)
    r.tinta(r.poli((16, 4), (21, 7), (16, 10), (11, 7)), "a8642c")
    r.tinta(r.caja(6, 3, 6, 1), "ffe9a0")
    guardar(imagen(r), ENC / "moneda_mesa.png")


def caja_fuerte():
    """5 fotogramas de 112x112: cerrada, dos de la rueda girando, entreabierta y abierta."""
    cuadros = []
    for f in range(5):
        r = _lienzo(112, 112)
        for x in (18, 76):
            r.pieza(r.caja(x, 100, 18, 9, 2), TINTA, 2, (-1, -2), (1, 1))
        r.pieza(r.caja(8, 6, 96, 96, 6), METAL, 2, (-5, -5), (3, 3))
        r.tinta(r.caja(17, 15, 78, 78, 3), "1c1628")
        if f < 3:
            r.pieza(r.caja(19, 17, 74, 74, 3), UNIFORME, 1, (-4, -4), (2, 2))
            r.tinta(r.caja(25, 23, 62, 62, 2) & ~r.caja(27, 25, 58, 58, 2), "1c1628")
            for x, y in ((29, 27), (81, 27), (29, 79), (81, 79)):
                r.tinta(r.elipse(x, y, 2, 2), GRIS)
            r.pieza(r.elipse(50, 48, 18, 18), LATON, 2, (-3, -4), (2, 2))
            r.tinta(r.elipse(50, 48, 12, 12), NEGRO)
            for i in range(12):
                a = i * math.tau / 12 + f * 0.9
                r.linea((50 + math.cos(a) * 8, 48 + math.sin(a) * 8), (50 + math.cos(a) * 11, 48 + math.sin(a) * 11), CREMA if i else ROJO, 1 if i else 2)
            r.pieza(r.elipse(50, 48, 4, 4), LATON, 1, (-1, -1), (1, 1))
            a = f * 1.1
            for k in range(3):  # el volante
                b = a + k * math.tau / 3
                r.pieza(r.capsula((76, 62), (76 + math.cos(b) * 13, 62 + math.sin(b) * 13), 2, 2), LATON, 1, None, (1, 1))
                r.pieza(r.elipse(76 + math.cos(b) * 13, 62 + math.sin(b) * 13, 3, 3), SANGRE, 1, (-1, -1), (1, 1))
        else:
            r.tinta(r.caja(19, 17, 74, 74, 3), "0c0812")
            r.tinta(r.caja(19, 78, 74, 13), "2a1f3d")
            r.tinta(r.caja(19, 78, 74, 2), "4a3466")
            an = 34 if f == 3 else 16  # la puerta, abierta hacia la izquierda
            r.pieza(r.poli((19, 17), (19 - an * 0.2, 11), (19 - an * 0.2, 97), (19, 91)) if f == 4 else r.poli((19, 17), (19 + an, 23), (19 + an, 85), (19, 91)), UNIFORME, 2, (-2, -2), (2, 2))
            if f == 3:
                r.pieza(r.elipse(38, 50, 7, 13), LATON, 1, (-2, -2), (1, 1))
        for y in (24, 72):
            r.pieza(r.caja(10, y, 7, 14, 1), METAL, 1, (-1, -2), (1, 1))
        cuadros.append(imagen(r))
    guardar(hoja(cuadros, 5), ENC / "caja_fuerte.png")


def moneda_grande():
    """Ocho fotogramas de 72x72 de la vuelta: 0 es cara (el Dueño), 4 es cruz (la calavera)."""
    cuadros = []
    for f in range(8):
        r = _lienzo(72, 72)
        k = math.cos(f * math.tau / 8)
        rx = max(abs(k) * 32, 5)
        if abs(k) < 0.9:
            r.pieza(r.elipse(36 + 3, 36, rx, 32), ("7a4418", "a8642c", "c8842c"), 2, None, None)
        r.pieza(r.elipse(36, 36, rx, 32), LATON, 2, (-3, -4), (2, 3))
        if rx > 10:
            q = rx / 32

            def e(x, y, a, b):
                return r.elipse(36 + (x - 36) * q, y, a * q, b)

            def p(*pts):
                return r.poli(*[(36 + (x - 36) * q, y) for x, y in pts])
            r.tinta(e(36, 36, 27, 27) & ~e(36, 36, 25, 25), "a8642c")
            o = "a8642c"
            if k > 0:
                r.tinta(p((25, 30), (24, 12), (48, 12), (47, 30)) | e(36, 30, 17, 4), o)
                r.tinta(p((24, 24), (48, 24), (48, 27), (24, 27)), ORO)
                r.tinta(p((23, 36), (35, 36), (34, 44), (25, 44)) | p((37, 36), (49, 36), (47, 44), (38, 44)), o)
                r.tinta(p((24, 48), (48, 48), (43, 56), (29, 56)), o)
                r.tinta(p((27, 50), (45, 50), (42, 53), (30, 53)), "ffe9a0")
            else:
                r.tinta(e(36, 31, 17, 15) | p((27, 40), (45, 40), (44, 55), (28, 55)), o)
                for x in (29, 43):
                    r.tinta(e(x, 32, 5, 6), ORO)
                r.tinta(p((36, 37), (39, 43), (33, 43)), ORO)
                for x in (31, 36, 41):
                    r.tinta(p((x - 1, 48), (x + 1, 48), (x + 1, 55), (x - 1, 55)), ORO)
        cuadros.append(imagen(r))
    guardar(hoja(cuadros, 8), ENC / "moneda_grande.png")


def cubilete_grande():
    r = _lienzo(48, 54)
    r.pieza(r.poli((13, 6), (34, 6), (42, 44), (5, 44)), GRANA, 2, (-4, -3), (2, 2))
    r.pieza(r.elipse(23.5, 7, 11, 3.4), SANGRE, 2, (-1, -1), (1, 1))
    r.pieza(r.poli((11, 12), (36, 12), (37, 17), (10, 17)), LATON, 1, (-2, -2), (1, 1))
    r.palo(23.5, 30, 7, "d", ORO)
    r.pieza(r.caja(2, 43, 43, 8, 2), LATON, 2, (-2, -3), (1, 1))
    for x in range(6, 42, 6):
        r.tinta(r.caja(x, 46, 2, 2), "a8642c")
    guardar(imagen(r), ENC / "cubilete.png")


# ================================================================ los puestos de la sala (96x64)
def _puesto(persona, detras, delante, x=32, y=10):
    cuadros = []
    for f in range(4):
        img = Image.new("RGBA", (96, 64))
        r = _lienzo(96, 64)
        detras(r, f)
        img.alpha_composite(imagen(r))
        if persona is not None:
            p = imagen(persona())
            img.alpha_composite(p, (x, y + (1 if f in (1, 2) else 0)))
        r = _lienzo(96, 64)
        delante(r, f)
        img.alpha_composite(imagen(r))
        cuadros.append(img)
    return cuadros


def _nada(r, f):
    pass


def puestos():
    def mesa_trile(r, f):
        for x in (14, 78):
            v(r, r.caja(x, 50, 4, 12), MADERA)
        v(r, r.caja(8, 42, 80, 12, 2), FIELTRO, (-2, -3), (1, 1))
        v(r, r.caja(8, 51, 80, 4), MADERA, None, (0, 1))
        for i in range(3):
            dx = (0, 3, 0, -3)[f] if i != 1 else (0, -3, 0, 3)[f]
            cx = 24 + i * 24 + dx
            v(r, r.poli((cx - 4, 33), (cx + 4, 33), (cx + 6, 44), (cx - 6, 44)), GRANA, (-2, -1), (1, 1))
            v(r, r.caja(cx - 7, 43, 15, 3, 1), LATON, None, (0, 1))

    def cajas(r, f):
        v(r, r.caja(2, 26, 22, 20), MADERA, (-2, -2), (1, 1))
        r.linea((3, 27), (23, 45), "5a3020", 1)
        v(r, r.caja(70, 22, 22, 24), MADERA, (-2, -2), (1, 1))
        r.linea((71, 45), (91, 23), "5a3020", 1)

    def aparato(r, f):
        v(r, r.caja(24, 18, 48, 44, 4), TRAJE, (-4, -3), (1, 1))
        v(r, r.caja(28, 23, 40, 20, 2), METAL, (-2, -2), (1, 1))
        punto(r, 30, 25, "0e2a3a", 36, 16)
        for x in (38, 54):
            r.tinta(r.elipse(x, 32, 3, 3) if f != 3 else r.caja(x - 3, 32, 7, 2), MENTA)
        punto(r, 42, 37, MENTA, 13, 2)
        v(r, r.caja(32, 47, 32, 10, 2), LATON, (-1, -2), (1, 1))
        punto(r, 34, 49, NEGRO, 28, 6)
        for i in range(5):
            r.tinta(r.elipse(38 + i * 5, 53, 2, 1.5), ORO)
        for i in range(8):
            for x in (25, 70):
                punto(r, x, 21 + i * 5, ORO if (i + f) % 2 else "a8642c", 2, 2)
        rx = (8, 5, 1.5, 5)[f]  # encima, la moneda dando vueltas
        v(r, r.elipse(48, 9, rx, 8), LATON, (-1, -2), (1, 1))
        if rx > 4:
            r.tinta(r.elipse(48, 9, rx * 0.4, 4), "a8642c")

    def mostrador(r, f):
        v(r, r.caja(6, 44, 84, 18, 2), MADERA, (-2, -4), (1, 1))
        for x in range(12, 88, 13):
            r.tinta(r.caja(x, 49, 1, 12), "5a3020")
        v(r, r.caja(3, 41, 90, 5, 1), LATON, (0, -2), (0, 1))
        for i, x in enumerate((14, 20, 26)):  # torres de monedas
            for k in range(2 + i):
                v(r, r.elipse(x, 39 - k * 3, 3.5, 1.6), LATON, None, (0, 1))
        r.palo(20, 54, 4, "d", ORO)
        v(r, r.caja(72, 30, 3, 11), LATON, None, None)
        v(r, r.poli((66, 31), (82, 31), (78, 23), (70, 23)), FIELTRO, None, (1, 1))
        if f != 3:
            r.tinta(r.poli((66, 32), (82, 32), (86, 41), (62, 41)), ORO, 60)

    def estante(r, f):
        v(r, r.caja(4, 2, 88, 40, 2), ("2e1a26", "42263a", "5c3850"), (-2, -2), (1, 1))
        for k in range(2):
            y = 20 + k * 19
            for i in range(11):
                if 3 < i < 7:
                    continue
                t = (FIELTRO, GRANA, LATON, SEDA, NARANJA_)[(i * 3 + k) % 5]
                v(r, r.caja(8 + i * 7, y - 10, 5, 9, 1) | r.caja(10 + i * 7, y - 14, 2, 4), t, (-1, 0), (1, 0))
            r.tinta(r.caja(5, y, 86, 2), "7d4630")

    def barra(r, f):
        v(r, r.caja(2, 44, 92, 18, 2), MADERA, (-2, -4), (1, 1))
        for x in range(10, 92, 14):
            v(r, r.caja(x, 49, 10, 10), ("5a3020", "6c3c28", "7d4630"), None, (1, 1))
        v(r, r.caja(0, 41, 96, 5, 2), ("a8642c", "c8794a", "ffb070"), (0, -2), (0, 1))
        for x, c in ((14, ROJO), (80, CIELO)):
            r.tinta(r.poli((x - 4, 32), (x + 4, 32), (x, 37)), c)
            r.tinta(r.caja(x, 36, 1, 4) | r.caja(x - 2, 40, 5, 1), CREMA)

    def calle(r, f):
        r.tinta(r.poli((12, 60), (20, 50), (82, 50), (88, 60)), "8a5434")
        r.tinta(r.poli((14, 59), (21, 51), (81, 51), (86, 59)), "c8794a")
        r.linea((50, 51), (52, 59), "8a5434", 1)
        v(r, r.caja(70, 28, 16, 24, 2), METAL, (-2, -2), (1, 1))
        v(r, r.caja(68, 25, 20, 4, 1), METAL, None, (1, 1))
        for y in (34, 40, 46):
            punto(r, 71, y, "5c5468", 14, 1)

    def perro(r, f):
        y = 1 if f in (1, 2) else 0
        v(r, r.elipse(20, 53, 8, 6), MADERA, (-2, -2), (1, 1))
        v(r, r.elipse(14, 46 + y, 6, 5), MADERA, (-1, -1), (1, 1))
        for x in (9, 18):
            v(r, r.poli((x, 42 + y), (x + 1, 38 + y), (x + 3, 42 + y)), MADERA, None, None)
        punto(r, 11, 45 + y, NEGRO, 1, 2)
        punto(r, 16, 45 + y, NEGRO, 1, 2)
        punto(r, 12, 48 + y, NEGRO, 3, 2)
        r.linea((28, 52), (32, 46 + (f % 2) * 3), MADERA[1], 2)

    def cajas_fuertes(r, f):
        for i, (x, t) in enumerate(((4, METAL), (66, METAL), (32, METAL))):
            al = 36 if i == 2 else 28
            an = 32 if i == 2 else 27
            y = 60 - al
            v(r, r.caja(x, y, an, al, 2), t, (-2, -2), (1, 1))
            v(r, r.caja(x + 3, y + 3, an - 6, al - 7, 1), UNIFORME, (-2, -2), (1, 1))
            cx, cy = x + an / 2, y + al / 2 - 1
            v(r, r.elipse(cx, cy, 5 + (i == 2), 5 + (i == 2)), LATON, (-1, -1), (1, 1))
            r.tinta(r.elipse(cx, cy, 2.6, 2.6), NEGRO)
            a = f * 0.8 + i
            r.linea((cx, cy), (cx + math.cos(a) * 3, cy + math.sin(a) * 3), ROJO, 1)
            for q in (x + 2, x + an - 6):
                punto(r, q, 60, NEGRO, 4, 2)
        k = (f * 0.5)
        r.tinta(r.elipse(48, 12 + k, 3, 3) & ~r.elipse(48, 12 + k, 1.4, 1.4), ORO)  # la llave
        punto(r, 47, 15 + int(k), ORO, 2, 7)
        punto(r, 49, 19 + int(k), ORO, 2, 1)
        punto(r, 49, 21 + int(k), ORO, 2, 1)

    filas = [_puesto(gp.trilero, cajas, mesa_trile, 32, 2), _puesto(None, _nada, aparato), _puesto(gp.prestamista, _nada, mostrador, 32, 2),
             _puesto(gp.camarera, estante, barra, 32, 4), _puesto(gp.mendigo, calle, perro, 36, 12), _puesto(None, _nada, cajas_fuertes)]
    img = Image.new("RGBA", (96 * 6, 64 * 4))
    for c, fila in enumerate(filas):
        for f, cuadro in enumerate(fila):
            img.paste(cuadro, (c * 96, f * 64))
    guardar(img, ENC / "puestos.png")


def tendero():
    """El de la tienda: tras el mostrador, con su visera y su delantal."""
    cuadros = []
    for f in range(4):
        r = _lienzo(96, 60)
        b = 1 if f in (1, 2) else 0
        v(r, r.poli((34, 28 + b), (62, 28 + b), (66, 48), (30, 48)), PAPEL, (-2, -2), (1, 1))
        v(r, r.poli((38, 30 + b), (58, 30 + b), (59, 48), (37, 48)), FIELTRO, (-2, -1), (1, 1))
        v(r, r.capsula((34, 31 + b), (27, 40), 3), PAPEL, (-1, -1), (1, 1))
        v(r, r.capsula((62, 31 + b), (69, 40), 3), PAPEL, (-1, -1), (1, 1))
        gp.cara(r, 48, 19 + b, 9, 10)
        gp.ojos(r, 48, 17 + b, 4, "2f8a6b" if f != 3 else NEGRO)
        if f == 3:
            r.tinta(r.caja(42, 17 + b, 4, 1) | r.caja(50, 17 + b, 5, 1), NEGRO)
        r.tinta(r.caja(47, 19 + b, 3, 4), "b0502c")
        v(r, r.poli((39, 24 + b), (44, 22 + b), (48, 24 + b), (53, 22 + b), (57, 24 + b), (53, 26 + b), (48, 25 + b), (43, 26 + b)), CANAS, None, (0, 1))
        r.tinta(r.caja(45, 27 + b, 7, 1), NEGRO)
        v(r, r.poli((39, 11 + b), (41, 5 + b), (55, 5 + b), (57, 11 + b)), CANAS, (-1, -1), (1, 1))
        v(r, r.poli((36, 10 + b), (60, 10 + b), (64, 14 + b), (32, 14 + b)), FIELTRO, None, (0, 1))
        v(r, r.caja(6, 42, 84, 16, 2), MADERA, (-2, -4), (1, 1))
        for x in range(14, 88, 14):
            r.tinta(r.caja(x, 47, 1, 10), "5a3020")
        v(r, r.caja(2, 39, 92, 5, 1), LATON, (0, -2), (0, 1))
        for x in (28, 68):
            v(r, r.elipse(x, 39, 3, 2), PIEL, None, (1, 1))
        v(r, r.caja(74, 27, 15, 12, 1), GRANA, (-1, -2), (1, 1))  # la caja registradora
        punto(r, 76, 29, "0e3a34", 11, 4)
        punto(r, 78, 30, MENTA, 6, 1)
        for i in range(4):
            punto(r, 76 + i * 3, 35, CREMA, 2, 2)
        v(r, r.elipse(14, 37, 4, 3), LATON, None, (1, 1))  # el timbre
        punto(r, 14, 32, ORO, 1, 2)
        cuadros.append(imagen(r))
    guardar(hoja(cuadros, 4), ENC / "tendero.png")


# ================================================================ los objetos
def objetos():
    # Moneda: 8x8 y cuatro fotogramas, como siempre, pero redonda.
    dibujos = [["..kkkk..", ".kYYyyk.", "kYyqqyyk", "kYyqyyyk", "kyyqyyqk", "kyyqqyqk", ".kyyqqk.", "..kkkk.."],
               ["..kkkk..", "..kYyk..", ".kYyyqk.", ".kYqyqk.", ".kyqyqk.", ".kyyyqk.", "..kyqk..", "..kkkk.."],
               ["...kk...", "..kYqk..", "..kYqk..", "..kYqk..", "..kyqk..", "..kyqk..", "..kyqk..", "...kk..."],
               ["..kkkk..", "..kqyk..", ".kqyyYk.", ".kqyqYk.", ".kqyqyk.", ".kqyyyk.", "..kqyk..", "..kkkk.."]]
    cuadros = []
    for d in dibujos:
        img = Image.new("RGBA", (8, 8))
        gp.pega(img, d, 0, 0)
        cuadros.append(img)
    guardar(hoja(cuadros, 4), OBJ / "moneda.png")
    # Cofre: cerrado y abierto, con lo de dentro brillando
    cuadros = []
    for f in range(2):
        r = _lienzo(32, 28)
        if f:
            v(r, r.poli((4, 13), (6, 3), (25, 3), (27, 13)), ("5a3020", "7d4630", "a8642c"), (-2, -2), (1, 1))
            r.tinta(r.poli((7, 12), (8, 5), (23, 5), (24, 12)), "2a1410")
            for x, y, q in ((10, 13, 3), (15, 12, 4), (21, 13, 3), (13, 10, 3), (18, 10, 3)):
                v(r, r.elipse(x, y, q, q * 0.8), LATON, None, (1, 1))
            v(r, r.poli((17, 7), (20, 10), (17, 13), (14, 10)), SEDA, None, (1, 1))
        else:
            v(r, r.poli((3, 13), (4, 6), (8, 3), (23, 3), (27, 6), (28, 13)), MADERA, (-2, -2), (1, 1))
        v(r, r.caja(3, 13, 26, 13, 1), MADERA, (-2, -2), (1, 1))
        for x in (6, 22):
            r.tinta(r.caja(x, 13, 4, 13), ORO)
            r.tinta(r.caja(x + 3, 13, 1, 13), "a8642c")
            if not f:
                r.tinta(r.caja(x, 4, 4, 9), ORO)
                r.tinta(r.caja(x + 3, 4, 1, 9), "a8642c")
        v(r, r.caja(3, 12, 26, 3), LATON, None, (0, 1))
        v(r, r.caja(12, 11, 8, 8, 1), LATON, (-1, -1), (1, 1))
        r.tinta(r.caja(15, 14, 2, 3), NEGRO)
        cuadros.append(imagen(r))
    guardar(hoja(cuadros, 2), OBJ / "cofre.png")
    # Pedestal
    r = _lienzo(32, 20)
    v(r, r.caja(4, 15, 24, 4, 1), TRAJE, (-1, -1), (1, 1))
    v(r, r.poli((9, 9), (22, 9), (24, 15), (7, 15)), TRAJE, (-3, 0), (1, 0))
    v(r, r.elipse(15.5, 8, 13, 4), ("a8642c", "f7c64a", "ffe9a0"), (0, -2), None)
    r.tinta(r.elipse(15.5, 7, 11, 3), "5c4280")
    r.tinta(r.elipse(14, 6.4, 7, 1.6), "8c68b4")
    guardar(imagen(r), OBJ / "pedestal.png")
    # Trampilla: escalera de caracol hacia lo oscuro
    r = _lienzo(36, 36)
    v(r, r.caja(1, 1, 34, 34, 3), LATON, (-2, -2), (1, 1))
    r.tinta(r.caja(5, 5, 26, 26, 1), "0c0812")
    for i, c in enumerate(("7a5aa0", "5c4280", "4a3466", "352650", "241a38", "180f28")):
        y = 6 + i * 4
        x = 6 + i * 1.6
        r.tinta(r.caja(x, y, 24 - i * 3.2, 3), c)
        r.tinta(r.caja(x, y, 24 - i * 3.2, 1), "b48cdc" if i == 0 else c)
    for x, y in ((3, 3), (32, 3), (3, 32), (32, 32)):
        r.tinta(r.elipse(x, y, 0.8, 0.8), "a8642c")
    guardar(imagen(r), OBJ / "trampilla.png")
    # Los montones del Bote: seis tamaños
    cuadros = []
    torres = [[(12, 2, 0)], [(8, 3, 0), (17, 2, 2)], [(7, 4, 0), (17, 3, 2), (12, 2, 1)], [(6, 4, 0), (18, 5, 2), (12, 3, 1)],
              [(6, 6, 0), (18, 5, 2), (12, 4, 1)], [(6, 6, 9), (18, 6, 9), (12, 5, 9)]]
    for t in torres:
        r = _lienzo(26, 26)
        for x, n, c in t:
            for k in range(n):
                tono = LATON if c == 9 else (SANGRE, FIELTRO, COLOR_PARCHE)[(c + k) % 3]
                y = 21 - k * 3 + (2 if x == 12 else 0)
                v(r, r.elipse(x, y, 5, 2.4), tono, None, (0, 1))
                punto(r, x - 4, y, CREMA, 2, 1)
                punto(r, x + 3, y, CREMA, 2, 1)
                punto(r, x - 1, y + 1, CREMA, 2, 1)
        cuadros.append(imagen(r))
    guardar(hoja(cuadros, 6), OBJ / "bote.png")


def maquinas():
    # La tragaperras de la sala de apuestas
    r = _lienzo(36, 50)
    v(r, r.capsula((31, 26), (33, 13), 1), METAL, None, None)
    v(r, r.elipse(33, 11, 2, 2), SANGRE, None, (1, 1))
    v(r, r.caja(2, 8, 28, 40, 2), GRANA, (-2, -2), (1, 1))
    v(r, r.caja(3, 1, 26, 9, 3), LATON, (-1, -1), (1, 1))
    for i in range(5):
        r.palo(7 + i * 4.4, 5, 2, "d", ROJO if i % 2 else VINO)
    v(r, r.caja(5, 13, 22, 13, 1), LATON, None, None)
    for i in range(3):
        punto(r, 6 + i * 7, 14, CREMA, 6, 11)
        punto(r, 6 + i * 7, 14, GRIS, 6, 2)
        punto(r, 6 + i * 7, 23, GRIS, 6, 2)
        punto(r, 7 + i * 7, 17, ROJO, 4, 1)
        punto(r, 10 + i * 7, 18, ROJO, 1, 1)
        punto(r, 9 + i * 7, 19, ROJO, 1, 3)
    for x, c in ((6, ROJO), (13, ORO), (20, MENTA)):
        v(r, r.caja(x, 30, 5, 3, 1), (c, c, BLANCO), None, (0, 1))
    v(r, r.caja(5, 37, 22, 8, 1), METAL, (-1, -1), (1, 1))
    punto(r, 7, 39, NEGRO, 18, 5)
    for x in (9, 13, 18, 21):
        punto(r, x, 42, ORO, 3, 2)
    for i in range(7):
        for x in (3, 28):
            punto(r, x, 11 + i * 5, ORO if i % 2 else CREMA)
    guardar(imagen(r), OBJ / "tragaperras.png")
    # La mesa de la ruleta
    r = _lienzo(76, 48)
    for x in (6, 64):
        v(r, r.caja(x, 40, 6, 7), MADERA)
    v(r, r.caja(1, 2, 74, 40, 5), MADERA, (-2, -4), (1, 1))
    v(r, r.caja(5, 5, 66, 32, 3), FIELTRO, (-2, -2), (1, 1))
    v(r, r.elipse(21, 21, 15, 15), ("8a4a1c", "c8823c", "ffd070"), (-2, -2), (1, 1))
    disco = r.elipse(21, 21, 12, 12)
    for i in range(12):
        a0, a1 = i * math.tau / 12, (i + 1) * math.tau / 12
        r.tinta(disco & r.poli((21, 21), (21 + math.cos(a0) * 30, 21 + math.sin(a0) * 30), (21 + math.cos(a1) * 30, 21 + math.sin(a1) * 30)), VERDE if i == 0 else (ROJO if i % 2 else "1c1628"))
    v(r, r.elipse(21, 21, 5, 5), LATON, (-1, -1), (1, 1))
    r.tinta(r.elipse(28, 14, 1.4, 1.4), BLANCO)
    punto(r, 40, 9, CREMA, 28, 24)
    punto(r, 41, 10, MENTA, 3, 22)
    for f in range(3):
        for c in range(6):
            punto(r, 45 + c * 4 - (c // 6), 10 + f * 8, ROJO if (f + c) % 2 else "1c1628", 3, 6)
    for x, y, c in ((52, 20, ORO), (60, 12, CIELO), (49, 28, ORO)):
        v(r, r.elipse(x, y, 2, 1.6), (c, c, BLANCO), None, (0, 1))
    guardar(imagen(r), OBJ / "mesa_ruleta.png")
    # El tablón de los tratos
    r = _lienzo(52, 44)
    for x in (7, 41):
        v(r, r.caja(x, 30, 5, 13), MADERA, (-1, 0), (1, 0))
    v(r, r.caja(1, 5, 50, 29, 2), MADERA, (-2, -2), (1, 1))
    punto(r, 4, 8, "a86440", 44, 23)
    v(r, r.poli((0, 6), (26, 0), (51, 6), (51, 8), (0, 8)), GRANA, None, (0, 1))
    for x, y, a, c in ((12, 19, -0.08, ROJO), (26, 20, 0.05, ORO), (40, 19, 0.1, CIELO)):
        v(r, r.girada(x, y, 11, 17, a), PAPEL, (-1, -1), None)
        for k in range(3):
            punto(r, x - 3, y - 4 + k * 3, "6c6474", 7 - k, 1)
        r.palo(x, y + 6, 2, "d", c)
        r.tinta(r.elipse(x, y - 7, 1, 1), ROJO)
    guardar(imagen(r), OBJ / "tablon.png")


if __name__ == "__main__":
    import generar_retratos as gr
    for nombre, f in (("trileros", trilero), ("doble_nada", maquina), ("prestamista", prestamista), ("barra", camarera),
                      ("mendigo", mendigo), ("coleccionista", coleccionista)):
        gr.SALIDA = ENC
        tira(f, "busto_" + nombre)
    for nombre, f in (("trileros", fondo_trileros), ("doble_nada", fondo_doble_nada), ("prestamista", fondo_prestamista),
                      ("barra", fondo_barra), ("mendigo", fondo_mendigo), ("caja_fuerte", fondo_caja_fuerte),
                      ("coleccionista", fondo_coleccionista), ("tablon", fondo_tablon),
                      ("fantasma", fondo_fantasma)):
        guardar(imagen(f()).convert("RGB"), ENC / f"fondo_{nombre}.png")
    caja_fuerte()
    moneda_grande()
    moneda_mesa()
    cubilete_grande()
    puestos()
    tendero()
    objetos()
    maquinas()
