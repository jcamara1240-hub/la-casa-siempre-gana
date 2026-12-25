"""Los objetos que se recogen, ilustrados: en assets/pasivos/medianos a 24x24 (pedestales, tienda y
colección) y en assets/pasivos/grandes a 48x48 (cuando te lo dan en un encuentro). Los de 12 píxeles de
la fila de arriba los sigue haciendo generar_sprites.py.

También lo que la tienda vende además de cartas, los símbolos grandes de la tragaperras y las puertas
del ascensor. Cada dibujo pinta en un cuadro de 192x192, como las cartas.

Uso:  python tools/generar_objetos.py
"""
import math

import numpy as np
from PIL import Image

import generar_cartas as gc
from generar_cartas import (AZUL, C, COBRE, HUESO, MADERA, MORADO, bala_grande, destello, estrella, ficha, giro, letra, llama,
                            moneda, naipe)
from generar_encuentros import guardar
from generar_retratos import (BLANCO, CREMA, FIELTRO, GRANA, LATON, METAL, NARANJA, NEGRO, ORO, PAPEL, RAIZ, ROJO, SANGRE,
                              TINTA, VERDE, VINO, Retrato, _cubo, engorda, gira)

PASIVOS = RAIZ / "assets/pasivos"
OBJ = RAIZ / "assets/objetos"
CUERO = ("3a1c1c", "7c3a2a", "b0603c")
CRISTAL = ("2e6fb0", "6fc3e8", "c8f0ff")
AMBAR = ("a8642c", "f0913c", "ffd070")
LILA = ("4a3466", "7f5aa6", "c0a0e0")
CARBON = ("2a2040", "54467c", "9484bc")

OBJETOS = {}


def objeto(f):
    OBJETOS[f.__name__] = f
    return f


@objeto
def trebol(r):
    r.trazo([(C, 104), (106, 150), (132, 180)], NEGRO, 24)
    r.trazo([(C, 104), (106, 150), (132, 180)], VERDE, 13)
    for i in range(4):
        a = math.tau * i / 4
        x, y = C + math.cos(a) * 44, 82 + math.sin(a) * 44
        p, q = (math.cos(a + 1.2) * 19, math.sin(a + 1.2) * 19), (math.cos(a - 1.2) * 19, math.sin(a - 1.2) * 19)
        r.pieza(r.elipse(x + p[0], y + p[1], 25, 25) | r.elipse(x + q[0], y + q[1], 25, 25) | r.poli((C, 82), (x + p[0] * 2, y + p[1] * 2),
                (x + q[0] * 2, y + q[1] * 2)), FIELTRO, 5, (-6, -7), (5, 5))
        r.linea((C, 82), (C + math.cos(a) * 40, 82 + math.sin(a) * 40), FIELTRO[2], 6)


@objeto
def herradura(r):
    q = [(56, 34), (38, 82), (48, 134), (C, 162), (144, 134), (154, 82), (136, 34)]
    r.trazo(q, NEGRO, 48)
    r.trazo(q, "a8642c", 36)
    r.trazo([(x - 3, y - 3) for x, y in q], ORO, 28)
    r.trazo([(50, 40), (33, 82), (42, 130)], "ffe9a0", 7)
    for x, y in ((49, 54), (42, 92), (62, 138), (130, 138), (150, 92), (143, 54)):
        r.tinta(r.elipse(x, y, 6, 6), "7c3a14")


@objeto
def dado_cargado(r):
    def cara(p):
        for u, v in ((-0.45, -0.55), (0.45, -0.55), (-0.45, 0), (0.45, 0), (-0.45, 0.55), (0.45, 0.55)):
            r.tinta(r.elipse(*p(u, v), 9, 9), CREMA)
    _cubo(r, 82, 106, 60, 0.0, cara, SANGRE)


def _zapato(r, tonos, suela, x=0, y=0):
    r.pieza(r.poli((24 + x, 58 + y), (78 + x, 54 + y), (92 + x, 92 + y), (150 + x, 104 + y), (176 + x, 128 + y), (176 + x, 146 + y),
                   (22 + x, 146 + y)), tonos, 5, (-9, -10), (6, 7))
    r.pieza(r.caja(18 + x, 142 + y, 162, 13, 4), suela, 5, (0, -4), (0, 3))
    r.pieza(r.caja(20 + x, 142 + y, 42, 26, 3), suela, 5, (-4, -4), (3, 3))


@objeto
def zapatos(r):
    _zapato(r, CARBON, TINTA)
    r.tinta(r.poli((108, 104), (146, 110), (160, 122), (120, 114)), "b8a8d8")
    for i in range(3):
        r.linea((74 + i * 10, 70 + i * 11), (90 + i * 12, 64 + i * 13), CREMA, 6)


@objeto
def traje(r):
    r.pieza(r.poli((58, 22), (134, 22), (178, 54), (186, 150), (156, 156), (150, 92), (150, 180), (42, 180), (42, 92), (36, 156), (6, 150),
                   (14, 54)), CARBON, 5, (-10, -8), (6, 6))
    r.pieza(r.poli((72, 22), (120, 22), (C, 118)), PAPEL, 4, (-5, 0), None)
    r.pieza(r.poli((90, 40), (102, 40), (108, 92), (C, 108), (84, 92)), SANGRE, 3, (-4, 0), (3, 0))
    for s in (-1, 1):
        r.pieza(r.poli((C + s * 40, 20), (C + s * 20, 22), (C + s * 2, 120), (C + s * 44, 78), (C + s * 34, 60)), MORADO, 4, (-4, -4), (3, 3))
    for y in (136, 160):
        r.tinta(r.elipse(C, y, 6, 6), ORO)
    r.tinta(r.poli((122, 98), (144, 94), (140, 108)), SANGRE[1])


@objeto
def gafas(r):
    r.trazo([(8, 74), (24, 66), (168, 66), (184, 74)], NEGRO, 24)
    r.trazo([(8, 74), (24, 66), (168, 66), (184, 74)], ORO, 10)
    for s in (-1, 1):
        x = C + s * 46
        m = r.poli((x - 38, 68), (x + 38, 68), (x + 32, 116), (x + s * 6, 132), (x - 32, 116))
        r.tinta(engorda(m, r.px(10)), NEGRO)
        r.tinta(engorda(m, r.px(5)), ORO)
        r.tinta(m, "1c1628")
        r.tinta(r.poli((x - 26, 76), (x - 6, 76), (x - 22, 104)), "6fc3e8")
        r.tinta(r.poli((x + 6, 76), (x + 14, 76), (x - 6, 112), (x - 12, 108)), "2e6fb0")


@objeto
def puro(r):
    for i, (x, y, t) in enumerate(((158, 66, 15), (144, 44, 18), (162, 22, 13))):
        r.tinta(r.elipse(x, y, t, t * 0.85), "a89a8e", 210 - i * 30)
    r.pieza(r.capsula((28, 150), (142, 96), 24), MADERA, 5, (-6, -10), (5, 6))
    r.pieza(r.girada(74, 128, 26, 50, -0.44), SANGRE, 4, (-3, -5), (3, 3))
    r.tinta(r.girada(74, 128, 9, 50, -0.44), ORO)
    r.pieza(r.elipse(152, 91, 21, 23), ("a89a8e", "e4d8c0", BLANCO), 5, None, None)
    r.tinta(r.elipse(156, 89, 13, 15), NARANJA)
    r.tinta(r.elipse(158, 87, 7, 8), ORO)


@objeto
def whisky(r):
    r.pieza(r.poli((26, 40), (166, 40), (150, 168), (42, 168)), CRISTAL, 5, (-10, 0), (7, 0))
    r.tinta(r.poli((37, 82), (155, 82), (146, 156), (46, 156)), AMBAR[1])
    r.tinta(r.poli((37, 82), (155, 82), (154, 92), (38, 92)), AMBAR[2])
    r.tinta(r.poli((130, 92), (154, 92), (146, 156), (124, 156)), AMBAR[0])
    for x, y, a in ((76, 104, 0.3), (118, 92, -0.25)):
        r.pieza(r.girada(x, y, 40, 40, a), ("6fc3e8", "c8f0ff", BLANCO), 3, (-5, -6), (4, 4))
    r.tinta(r.poli((44, 48), (54, 48), (60, 150), (54, 150)), BLANCO)


@objeto
def reloj(r):
    for i in range(4):
        r.pieza(r.elipse(138 + i * 13, 34 - i * 7, 11, 9), LATON, 4, None, (2, 2))
    r.pieza(r.elipse(C, 26, 17, 17), LATON, 5, (-4, -4), (3, 3))
    r.tinta(r.elipse(C, 26, 7, 7), NEGRO)
    r.pieza(r.elipse(C, 110, 72, 72), LATON, 5, (-10, -11), (7, 8))
    r.pieza(r.elipse(C, 110, 54, 54), PAPEL, 4, None, (4, 4))
    for i in range(12):
        a = math.tau * i / 12
        r.tinta(r.elipse(C + math.cos(a) * 43, 110 + math.sin(a) * 43, 5, 5), NEGRO if i % 3 == 0 else "a89a8e")
    r.linea((C, 110), (C, 76), NEGRO, 9)
    r.linea((C, 110), (120, 122), ROJO, 9)
    r.tinta(r.elipse(C, 110, 7, 7), NEGRO)


@objeto
def tarjeta(r):
    r.pieza(r.girada(C, C, 164, 104, -0.16), LATON, 5, (-8, -9), (6, 6))
    r.tinta(r.girada(90, 74, 164, 20, -0.16) & r.girada(C, C, 164, 104, -0.16), NEGRO)
    letra(r, 108, 116, "VIP", VINO, 8)
    r.pieza(r.girada(48, 116, 30, 24, -0.16), METAL, 3, (-3, -4), (2, 2))


@objeto
def saco(r):
    r.pieza(r.poli((64, 62), (52, 18), (78, 32), (C, 16), (114, 32), (140, 18), (128, 62)), MADERA, 5, (-6, -5), (4, 5))
    r.pieza(r.elipse(C, 122, 72, 58), MADERA, 5, (-12, -12), (8, 9))
    r.pieza(r.caja(58, 56, 76, 15, 6), SANGRE, 5, (-4, -4), (3, 3))
    moneda(r, C, 124, 33, "1")
    moneda(r, 164, 170, 17)


@objeto
def iman(r):
    q = [(50, 34), (50, 98), (68, 134), (C, 146), (124, 134), (142, 98), (142, 34)]
    r.trazo(q, NEGRO, 56)
    r.trazo(q, SANGRE[0], 44)
    r.trazo([(x - 3, y - 3) for x, y in q], SANGRE[1], 35)
    r.trazo([(38, 60), (38, 100), (54, 136)], SANGRE[2], 7)
    for x in (50, 142):
        r.pieza(r.caja(x - 23, 18, 46, 32), METAL, 5, (-6, -5), (5, 4))
    for x, y in ((C, 24), (C, 60)):
        destello(r, x, y, 15, "6fc3e8")


@objeto
def cartera(r):
    r.pieza(r.girada(104, 62, 118, 60, -0.08), FIELTRO, 5, (-4, -5), (4, 4))
    r.tinta(r.elipse(104, 52, 12, 12), "6ccf94")
    r.pieza(r.caja(14, 58, 164, 110, 12), CUERO, 5, (-9, -10), (6, 7))
    for x in range(28, 168, 16):
        r.tinta(r.caja(x, 72, 8, 4), "d8a878")
        r.tinta(r.caja(x, 154, 8, 4), "d8a878")
    r.pieza(r.poli((128, 96), (182, 96), (182, 132), (128, 132), (118, 114)), CUERO, 5, (-5, -6), (4, 4))
    r.pieza(r.elipse(140, 114, 10, 10), LATON, 4, (-2, -2), (2, 2))


@objeto
def ficha_vip(r):
    ficha(r, C, C, 78, MORADO, 0.25)
    letra(r, C + 4, C, "VIP", ORO, 8, NEGRO)


@objeto
def baraja_doble(r):
    for i in range(4):
        naipe(r, 60 + i * 3, 118 - i * 6, 72, -0.18, dorso=True)
    for i in range(4):
        naipe(r, 122 + i * 3, 104 - i * 6, 72, 0.14, "p", dorso=i < 3)


@objeto
def anillo_sello(r):
    r.tinta(r.elipse(C, 118, 66, 62) & ~r.elipse(C, 118, 34, 32), NEGRO)
    m = r.elipse(C, 118, 60, 56) & ~r.elipse(C, 118, 40, 37)
    r.pieza(m, LATON, 0, (-6, -7), (5, 6))
    r.pieza(r.poli((58, 26), (134, 26), (150, 50), (124, 82), (68, 82), (42, 50)), LATON, 5, (-6, -6), (5, 5))
    r.pieza(r.poli((68, 36), (124, 36), (134, 50), (116, 70), (76, 70), (58, 50)), SANGRE, 4, (-6, -7), (5, 5))
    r.tinta(r.poli((74, 42), (94, 42), (80, 54)), BLANCO)


@objeto
def baston(r):
    r.linea((64, 60), (138, 180), NEGRO, 28)
    r.linea((64, 60), (138, 180), CARBON[1], 17)
    r.linea((60, 62), (132, 178), CARBON[2], 5)
    r.pieza(r.capsula((130, 166), (140, 182), 11), LATON, 4, None, (3, 3))
    r.pieza(r.elipse(54, 44, 32, 32), LATON, 5, (-8, -9), (6, 7))
    r.pieza(r.girada(72, 74, 42, 15, -0.55), LATON, 5, (-3, -3), (2, 2))
    r.palo(52, 44, 15, "d", ROJO)


@objeto
def pajarita(r):
    for s in (-1, 1):
        r.pieza(r.poli((C, C), (C + s * 84, 42), (C + s * 88, C), (C + s * 84, 150)), SANGRE, 5, (-8, -10), (6, 7))
        r.linea((C + s * 24, C), (C + s * 66, 76), SANGRE[0], 7)
        r.linea((C + s * 24, C), (C + s * 66, 116), SANGRE[0], 7)
    r.pieza(r.caja(74, 72, 44, 48, 12), SANGRE, 5, (-6, -7), (5, 5))


@objeto
def cerveza(r):
    r.trazo([(132, 78), (166, 78), (170, 132), (132, 138)], NEGRO, 30)
    r.trazo([(132, 78), (166, 78), (170, 132), (132, 138)], CRISTAL[1], 17)
    r.pieza(r.caja(30, 58, 108, 120, 8), AMBAR, 5, (-12, 0), (8, 0))
    for x in (58, 84, 110):
        r.tinta(r.caja(x, 78, 9, 88, 4), AMBAR[2])
    for x, y, t in ((42, 52, 21), (74, 40, 26), (108, 42, 24), (132, 56, 17), (88, 58, 24), (54, 64, 14)):
        r.tinta(r.elipse(x, y, t + 5, t + 5), NEGRO)
    for x, y, t in ((42, 52, 21), (74, 40, 26), (108, 42, 24), (132, 56, 17), (88, 58, 24), (54, 64, 14)):
        r.tinta(r.elipse(x, y, t, t), CREMA)
        r.tinta(r.elipse(x - 4, y - 5, t * 0.6, t * 0.5), BLANCO)


@objeto
def pata_conejo(r):
    r.linea((C, 8), (C, 40), NEGRO, 14)
    r.linea((C, 8), (C, 40), ORO, 7)
    r.pieza(r.capsula((C, 74), (92, 148), 30, 35), HUESO, 5, (-10, -8), (7, 7))
    for x in (74, 95, 114):
        r.pieza(r.elipse(x, 166, 13, 17), HUESO, 4, (-3, -4), (2, 3))
    r.pieza(r.caja(64, 34, 64, 34, 8), LATON, 5, (-7, -5), (5, 4))
    for x, y in ((80, 100), (104, 116), (84, 130)):
        r.linea((x, y), (x + 3, y + 12), "c8b498", 6)


@objeto
def fajo(r):
    for i in range(4):
        y = 134 - i * 17
        r.pieza(r.poli((12, y), (56, y - 30), (182, y - 14), (140, y + 24)), FIELTRO, 5, (-4, -6), (4, 4))
    r.tinta(r.elipse(98, 77, 20, 12), CREMA)
    r.tinta(r.elipse(98, 77, 11, 6), VERDE)
    r.pieza(r.poli((58, 88), (82, 94), (120, 62), (98, 58)), PAPEL, 0, (-3, -3), None)
    r.pieza(r.poli((58, 88), (82, 94), (82, 150), (58, 144)), PAPEL, 4, (-4, 0), (3, 0))


@objeto
def manga(r):
    naipe(r, 128, 54, 58, 0.35, "p")
    naipe(r, 92, 48, 58, 0.05, "c")
    r.pieza(r.poli((44, 74), (152, 92), (134, 192), (10, 192)), MORADO, 5, (-12, -8), (8, 7))
    r.pieza(r.poli((44, 70), (152, 88), (148, 112), (38, 94)), PAPEL, 5, (-6, -5), (5, 4))
    r.pieza(r.elipse(126, 96, 8, 8), LATON, 3, None, (2, 2))


@objeto
def corbata(r):
    r.pieza(r.poli((76, 12), (116, 12), (122, 40), (C, 54), (70, 40)), SANGRE, 5, (-6, -5), (5, 5))
    m = r.poli((80, 50), (112, 50), (136, 142), (C, 184), (56, 142))
    r.pieza(m, SANGRE, 5, (-9, 0), (7, 0))
    for y in (74, 108, 142):
        r.tinta(m & r.poli((40, y + 18), (150, y - 22), (150, y - 8), (40, y + 32)), ORO)


@objeto
def antifaz(r):
    r.trazo([(12, 80), (2, 130)], LILA[1], 10)
    r.trazo([(180, 80), (190, 130)], LILA[1], 10)
    r.pieza(r.poli((8, 58), (54, 52), (C, 72), (138, 52), (184, 58), (172, 120), (124, 134), (C, 106), (68, 134), (20, 120)), LILA, 5, (-9, -10),
            (6, 7))
    for s in (-1, 1):
        r.tinta(engorda(r.elipse(C + s * 44, 92, 24, 16), r.px(5)), ORO)
        r.tinta(r.elipse(C + s * 44, 92, 24, 16), NEGRO)
    r.palo(C, 78, 13, "d", ORO)


@objeto
def guantes(r):
    r.mano(74, 104, -math.pi / 2 - 0.12, 1.65, PAPEL, 0.75, -1)
    r.pieza(r.girada(80, 160, 74, 34, -0.12), PAPEL, 5, (-6, -6), (5, 5))
    r.pieza(r.elipse(80, 160, 9, 9), LATON, 4, None, (2, 2))
    for x in (60, 74, 88):
        r.linea((x, 96), (x + 2, 122), "a89a8e", 6)


@objeto
def chapa(r):
    estrella(r, C, 98, 86, 7, 0.76, LATON)
    r.pieza(r.elipse(C, 98, 47, 47), AZUL, 5, (-7, -8), (5, 6))
    estrella(r, C, 96, 34, 5, 0.42, ("a8642c", ORO, "ffe9a0"), 0)


@objeto
def mechero(r):
    llama(r, 76, 74, 50)
    r.pieza(r.caja(54, 68, 46, 28), METAL, 5, (-6, -4), (4, 3))
    r.pieza(r.poli((106, 88), (150, 16), (182, 34), (134, 98)), LATON, 5, (-7, -7), (5, 6))
    r.pieza(r.caja(42, 92, 94, 90, 7), LATON, 5, (-12, -8), (8, 7))
    r.palo(88, 136, 20, "d", VINO)


@objeto
def seguro(r):
    r.pieza(r.poli((C, 10), (172, 36), (164, 118), (C, 184), (28, 118), (20, 36)), FIELTRO, 5, (-11, -12), (8, 8))
    r.tinta(r.poli((C, 32), (152, 52), (146, 108), (C, 160)), FIELTRO[0])
    r.trazo([(58, 92), (86, 122), (138, 64)], NEGRO, 28)
    r.trazo([(58, 92), (86, 122), (138, 64)], CREMA, 17)


@objeto
def tirantes(r):
    for q in (((52, 8), (126, 176)), ((140, 8), (66, 176))):
        r.linea(q[0], q[1], NEGRO, 35)
        r.linea(q[0], q[1], SANGRE[0], 24)
        r.linea((q[0][0] - 3, q[0][1]), (q[1][0] - 3, q[1][1]), SANGRE[1], 17)
    for x, y in ((56, 22), (136, 22), (120, 164), (72, 164)):
        r.pieza(r.caja(x - 19, y - 14, 38, 28, 4), LATON, 5, (-5, -5), (4, 4))
    r.pieza(r.poli((C, 72), (116, 94), (C, 116), (76, 94)), CUERO, 5, (-5, -5), (4, 4))


@objeto
def petaca(r):
    r.pieza(r.caja(76, 8, 40, 30, 5), METAL, 5, (-6, -4), (5, 3))
    r.pieza(r.caja(82, 34, 28, 18), METAL, 5, (-4, 0), (3, 0))
    r.pieza(r.caja(30, 48, 132, 134, 30), METAL, 5, (-14, -10), (9, 9))
    r.pieza(r.caja(44, 86, 104, 66, 6), CUERO, 4, (-6, -7), (5, 5))
    r.palo(C, 119, 23, "p", ORO)


@objeto
def pitillera(r):
    for i in range(4):
        r.pieza(r.caja(46 + i * 26, 10, 18, 74), PAPEL, 4, (-4, 0), (3, 0))
        r.tinta(r.caja(46 + i * 26, 10, 18, 22), NARANJA)
    r.pieza(r.caja(20, 58, 152, 122, 10), METAL, 5, (-11, -11), (8, 8))
    r.pieza(r.caja(36, 76, 120, 88, 5), ("a89a8e", "c8bcb4", BLANCO), 3, (-4, -5), (3, 4))
    r.palo(C, 120, 28, "t", CARBON[1])


@objeto
def zapatos_claque(r):
    _zapato(r, ("a89a8e", CREMA, BLANCO), METAL)
    r.pieza(r.poli((128, 100), (150, 104), (176, 128), (176, 143), (126, 143)), CARBON, 4, (-5, -6), (4, 4))
    r.pieza(r.poli((24, 60), (52, 57), (56, 143), (22, 143)), CARBON, 4, (-5, 0), (4, 4))
    for x, y in ((150, 176), (176, 170), (40, 182)):
        destello(r, x, y, 12, ORO)


@objeto
def casquillo(r):
    r.pieza(r.poli((60, 42), (132, 42), (132, 160), (60, 160)), LATON, 5, (-16, 0), (11, 0))
    r.pieza(r.elipse(C, 42, 36, 15), COBRE, 5, None, None)
    r.tinta(r.elipse(C, 44, 25, 9), NEGRO)
    r.pieza(r.caja(50, 154, 92, 22, 4), LATON, 5, (-10, -4), (7, 3))
    r.tinta(r.caja(62, 142, 68, 6), "a8642c")
    for i, (x, y) in enumerate(((84, 28), (108, 12))):
        r.tinta(r.elipse(x, y, 12, 9), "c8c0d4", 190 - i * 50)


@objeto
def naipe_manga(r):
    naipe(r, 112, 72, 92, 0.22, "p", "A")
    r.pieza(r.poli((2, 104), (118, 138), (100, 192), (2, 192)), CARBON, 5, (-8, -8), (6, 7))
    r.pieza(r.poli((26, 104), (134, 134), (126, 160), (18, 130)), PAPEL, 5, (-5, -5), (4, 4))


@objeto
def tapete_reforzado(r):
    r.pieza(r.caja(14, 26, 164, 140, 10), MADERA, 5, (-8, -9), (6, 7))
    r.pieza(r.caja(34, 46, 124, 100, 4), FIELTRO, 5, None, (4, 5))
    r.palo(C, C, 32, "d", FIELTRO[2])
    for x in (28, 164):
        for y in (40, 152):
            r.pieza(r.elipse(x, y, 13, 13), METAL, 4, (-3, -4), (3, 3))


@objeto
def chaleco(r):
    r.pieza(r.poli((40, 14), (70, 14), (80, 52), (112, 52), (122, 14), (152, 14), (156, 60), (176, 84), (170, 178), (22, 178), (16, 84), (36, 60)),
            AZUL, 5, (-11, -10), (7, 8))
    r.linea((C, 54), (C, 176), AZUL[0], 7)
    for x in (34, 108):
        for y in (92, 134):
            r.pieza(r.caja(x, y, 50, 31, 5), AZUL, 4, (-5, -6), (4, 4))
    r.tinta(r.elipse(128, 78, 10, 10), NEGRO)
    r.tinta(r.elipse(127, 77, 6, 6), "a89a8e")


@objeto
def espuelas(r):
    q = [(24, 44), (18, 92), (48, 126), (88, 118)]
    r.trazo(q, NEGRO, 34)
    r.trazo(q, METAL[1], 22)
    r.trazo([(18, 48), (12, 92), (40, 124)], METAL[2], 6)
    r.linea((62, 116), (118, 100), NEGRO, 32)
    r.linea((62, 116), (118, 100), METAL[1], 20)
    estrella(r, 138, 92, 47, 8, 0.52, LATON)
    r.pieza(r.elipse(138, 92, 10, 10), TINTA, 0, None, None)
    r.pieza(r.caja(10, 26, 30, 28, 5), CUERO, 5, (-4, -5), (3, 4))


@objeto
def cronometro(r):
    r.pieza(r.caja(82, 8, 28, 30, 4), METAL, 5, (-5, 0), (4, 0))
    r.pieza(r.girada(152, 46, 22, 30, 0.8), METAL, 5, (-4, -4), (3, 3))
    r.pieza(r.elipse(C, 108, 74, 74), METAL, 5, (-10, -11), (8, 8))
    r.pieza(r.elipse(C, 108, 56, 56), PAPEL, 4, None, (4, 4))
    r.tinta(r.elipse(C, 108, 48, 48) & r.poli((C, 108), (C, 40), (170, 40), (170, 124)), ORO)
    r.linea((C, 108), (134, 118), ROJO, 10)
    r.linea((C, 108), (C, 66), NEGRO, 8)
    r.tinta(r.elipse(C, 108, 8, 8), NEGRO)


@objeto
def trofeo_caza(r):
    r.pieza(r.poli((C, 186), (44, 140), (44, 76), (148, 76), (148, 140)), MADERA, 5, (-9, -9), (6, 7))
    for s in (-1, 1):
        for q in (((C + s * 22, 74), (C + s * 50, 46), (C + s * 58, 8)), ((C + s * 48, 48), (C + s * 82, 34), (C + s * 86, 12)),
                  ((C + s * 40, 58), (C + s * 34, 24))):
            r.trazo(q, NEGRO, 22)
            r.trazo(q, HUESO[1], 11)
    for s in (-1, 1):
        r.pieza(r.elipse(C + s * 44, 86, 20, 11), COBRE, 5, None, (3, 3))
    r.pieza(r.poli((68, 70), (124, 70), (118, 124), (110, 156), (82, 156), (74, 124)), COBRE, 5, (-8, -6), (6, 5))
    for s in (-1, 1):
        r.tinta(r.elipse(C + s * 16, 98, 7, 8), NEGRO)
    r.pieza(r.elipse(C, 146, 15, 11), TINTA, 0, None, (3, 3))


@objeto
def bala_plata(r):
    bala_grande(r, C, 98, 172, 0.45, METAL, METAL)
    destello(r, 156, 40, 24)
    destello(r, 34, 60, 15)


@objeto
def navaja(r):
    r.pieza(r.poli((78, 104), (84, 74), (170, 14), (186, 44), (100, 116)), METAL, 5, (-9, -9), (6, 7))
    r.linea((92, 82), (172, 26), BLANCO, 6)
    r.pieza(r.capsula((82, 106), (26, 168), 15, 18), GRANA, 5, (-6, -7), (5, 5))
    r.pieza(r.elipse(86, 102, 11, 11), LATON, 4, None, (3, 3))
    r.tinta(r.elipse(40, 152, 6, 6), ORO)


@objeto
def campana(r):
    r.pieza(r.caja(22, 142, 148, 28, 8), MADERA, 5, (-6, -7), (5, 5))
    r.pieza((r.elipse(C, 122, 70, 74) & r.caja(0, 0, 192, 128)) | r.caja(26, 122, 140, 13), LATON, 5, (-13, -3), (9, 10))
    r.pieza(r.caja(84, 24, 24, 26, 4), LATON, 5, (-4, 0), (3, 0))
    r.pieza(r.elipse(C, 26, 19, 11), LATON, 5, (-4, -4), (3, 3))
    r.tinta(r.elipse(66, 88, 9, 19), BLANCO)
    giro(r, C, 80, 92, CREMA, -0.75, -0.3, 8)
    giro(r, C, 80, 92, CREMA, -2.84, -2.39, 8)


@objeto
def espejo(r):
    r.pieza(r.capsula((112, 128), (150, 178), 14), LATON, 5, (-5, -5), (4, 4))
    r.pieza(r.elipse(80, 78, 66, 68), LATON, 5, (-10, -11), (7, 8))
    r.pieza(r.elipse(80, 78, 48, 50), CRISTAL, 4, (-8, -9), None)
    m = r.elipse(80, 78, 46, 48)
    r.tinta(m & r.poli((52, 120), (28, 96), (100, 22), (118, 44)), "a4dcf4")
    r.tinta(m & r.poli((82, 130), (74, 122), (130, 62), (134, 74)), BLANCO)


@objeto
def gatillo(r):
    r.pieza(r.poli((8, 48), (170, 40), (182, 54), (180, 82), (88, 92), (8, 88)), METAL, 5, (-6, -13), (5, 8))
    r.linea((22, 66), (166, 58), METAL[0], 6)
    r.pieza(r.poli((10, 86), (68, 90), (60, 172), (14, 172)), MADERA, 5, (-7, -6), (5, 5))
    r.trazo([(70, 94), (74, 128), (108, 126), (114, 92)], NEGRO, 20)
    r.trazo([(70, 94), (74, 128), (108, 126), (114, 92)], METAL[1], 9)
    r.trazo([(90, 92), (98, 116)], ORO, 12)
    r.pieza(r.poli((8, 50), (4, 24), (28, 34), (30, 50)), METAL, 5, (-3, -3), (3, 3))


# ================================================================ lo demás que vende la tienda
def tienda_corazon(r):
    m = r.elipse(60, 74, 47, 46) | r.elipse(132, 74, 47, 46) | r.poli((18, 90), (174, 90), (C, 178))
    r.pieza(m, SANGRE, 6, (-12, -13), (8, 8))
    r.tinta(r.elipse(54, 60, 17, 13), BLANCO)


def tienda_ranura(r):
    r.pieza(r.caja(30, 8, 118, 162, 10), TINTA, 6, None, None)
    for i in range(6):
        for q in (r.caja(42 + i * 17, 18, 10, 6), r.caja(42 + i * 17, 154, 10, 6), r.caja(38, 24 + i * 23, 6, 12), r.caja(134, 24 + i * 23, 6, 12)):
            r.tinta(q, "6fc3e8")
    for x, y, an, al in ((104, 84, 28, 92), (72, 116, 92, 28)):
        r.tinta(engorda(r.caja(x, y, an, al), r.px(8)), NEGRO)
    for x, y, an, al in ((104, 84, 28, 92), (72, 116, 92, 28)):
        r.tinta(r.caja(x, y, an, al), VERDE)
        r.tinta(r.caja(x, y, an, 8), FIELTRO[2])


def tienda_ordago(r):
    gc.ordago(r)


def tienda_rebarajar(r):
    naipe(r, C, C, 62, 0.12, dorso=True)
    for d in (0, math.pi):
        for c, g in ((NEGRO, 30), (AZUL[2], 17)):
            giro(r, C, C, 76, c, d - 0.25, d + 1.75, g)
        a = d - 0.42
        x, y = C + math.cos(a) * 76, C + math.sin(a) * 76
        q = [gira((x + u, y + v), (x, y), a) for u, v in ((-31, 14), (31, 14), (0, -26))]
        r.pieza(r.poli(*q), AZUL[1:] + (BLANCO,), 6, None, None)


# ================================================================ los símbolos de la tragaperras
def simbolo_siete(r):
    q = ((26, 18), (168, 18), (168, 54), (112, 178), (62, 178), (116, 60), (70, 60), (66, 80), (26, 80))
    r.pieza(r.poli(*q), SANGRE, 7, (-9, -10), (7, 8))


def simbolo_moneda(r):
    moneda(r, C, C, 80, "1")


def simbolo_carta(r):
    r.pieza(r.caja(32, 6, 128, 180, 12), PAPEL, 7, (-9, -9), (7, 7))
    r.palo(C, 110, 56, "p", NEGRO)
    letra(r, 58, 40, "A", NEGRO, 8)


def simbolo_diamante(r):
    m = r.poli((44, 32), (148, 32), (186, 82), (C, 180), (6, 82))
    r.pieza(m, CRISTAL, 7, (-10, -11), (7, 7))
    r.tinta(r.poli((44, 34), (74, 80), (14, 80)), "c8f0ff")
    r.tinta(r.poli((C, 34), (124, 80), (68, 80)), BLANCO)
    r.tinta(r.poli((148, 34), (178, 80), (122, 80)), "2e6fb0")
    r.tinta(r.poli((72, 84), (120, 84), (C, 172)), "a4dcf4")
    r.tinta(r.poli((122, 84), (176, 84), (100, 170)), "2e6fb0")
    r.linea((10, 82), (182, 82), "1c3c70", 6)


def simbolo_calavera(r):
    r.pieza(r.elipse(C, 82, 76, 70), HUESO, 7, (-11, -12), (8, 8))
    r.pieza(r.caja(54, 124, 84, 54, 10), HUESO, 7, (-8, -7), (5, 0))
    r.tinta(r.elipse(C, 110, 58, 38), HUESO[1])
    for s in (-1, 1):
        r.tinta(r.elipse(C + s * 32, 88, 23, 25), NEGRO)
        r.tinta(r.elipse(C + s * 32, 90, 8, 8), ROJO)
    r.tinta(r.poli((C, 112), (C + 12, 134), (C - 12, 134)), NEGRO)
    for x in (74, C, 118):
        r.tinta(r.caja(x - 4, 146, 8, 32), NEGRO)


def simbolo_gato(r):
    for s in (-1, 1):
        r.pieza(r.poli((C + s * 18, 60), (C + s * 72, 8), (C + s * 74, 92)), CARBON, 7, (-6, -6), (5, 6))
        r.tinta(r.poli((C + s * 38, 58), (C + s * 62, 30), (C + s * 62, 72)), "a83a5c")
    r.pieza(r.elipse(C, 108, 76, 68), CARBON, 7, (-11, -12), (8, 8))
    for s in (-1, 1):
        r.tinta(r.elipse(C + s * 32, 98, 21, 23), ORO)
        r.tinta(r.elipse(C + s * 32, 98, 7, 20), NEGRO)
        for v in (-6, 10):
            r.linea((C + s * 40, 134 + v * 0.4), (C + s * 90, 130 + v), CREMA, 6)
    r.tinta(r.poli((C - 11, 124), (C + 11, 124), (C, 137)), "e8708c")
    r.trazo([(74, 148), (86, 154), (C, 142), (106, 154), (118, 148)], CREMA, 6)


SIMBOLOS = [simbolo_siete, simbolo_moneda, tienda_corazon, simbolo_carta, simbolo_diamante, gc.ordago, simbolo_calavera, simbolo_gato, gatillo,
            antifaz]


# ================================================================ las puertas del ascensor
def puerta():
    """La hoja izquierda (320x360); la derecha es la misma del revés. Latón y nogal, con un sol art déco."""
    Retrato.escala = 1.0
    r = Retrato(320, 360)
    r.tinta(r.caja(0, 0, 320, 360), "3a2018")
    y = np.arange(360)
    veta = np.sin(y * 0.21 + 2.0 * np.sin(y * 0.043)) + 0.6 * np.sin(y * 0.77)
    for x in range(0, 320, 40):
        r.tinta(r.caja(x, 0, 40, 360), ("4a2a20", "543022")[x // 40 % 2])
        for j in np.where(veta > 1.05)[0]:
            r.tinta(r.caja(x + 3, (j + x) % 360, 34, 1), "5e3828")
        r.tinta(r.caja(x, 0, 2, 360), "241210")
        r.tinta(r.caja(x + 2, 0, 1, 360), "7c4a30")
    # El sol que sale de la rendija
    centro = (320, 200)
    for i in range(13):
        a = math.pi / 2 + math.pi * i / 13
        b = a + math.pi / 26
        q = [(centro[0] + math.cos(c) * d, centro[1] + math.sin(c) * d) for c, d in ((a, 86), (a, 236), (b, 236), (b, 86))]
        r.pieza(r.poli(*q), ("6a3c1c", "a8642c", "d89a44"), 2, (-3, -3), (2, 2))
    for t, tonos in ((252, LATON), (92, LATON), (60, GRANA)):
        fuera, dentro = r.elipse(*centro, t, t), r.elipse(*centro, t - 11, t - 11)
        r.pieza(fuera & ~dentro if t > 60 else fuera, tonos, 3, (-3, -4), (3, 3))
    r.tinta(r.elipse(*centro, 48, 48), VINO)
    # El marco: listones de latón con remaches
    for q in ((0, 0, 320, 22), (0, 338, 320, 22), (0, 0, 20, 360)):
        r.pieza(r.caja(*q), LATON, 3, (-3, -5), (3, 4))
    for x in range(34, 312, 28):
        for yy in (11, 349):
            r.pieza(r.elipse(x, yy, 4, 4), ("7c3a14", "a8642c", "ffe9a0"), 1, None, (1, 1))
    for yy in range(38, 336, 28):
        r.pieza(r.elipse(10, yy, 4, 4), ("7c3a14", "a8642c", "ffe9a0"), 1, None, (1, 1))
    for x, yy, c in ((50, 58, "p"), (50, 312, "d")):
        r.palo(x + 1, yy + 2, 13, c, "241210")
        r.palo(x, yy, 13, c, ORO)
    r.pieza(r.caja(306, 0, 14, 360), LATON, 3, (-4, 0), (3, 0))
    return Image.fromarray(r.a)


# ================================================================
# A 12 píxeles, los que se leen mejor con este dibujo que con el de generar_sprites.py: los de la primera
# lista, pintados a ese tamaño; los de la segunda, reducidos del grande.
FINOS = ("antifaz", "gafas", "cartera", "cerveza", "espejo", "chapa", "mechero", "saco", "seguro", "baston", "puro", "campana")
SUAVES = ("dado_cargado", "traje", "manga", "gatillo", "chaleco")


def pequeno(ident):
    if ident in FINOS:
        return dibuja(OBJETOS[ident], 12)
    chico = dibuja(OBJETOS[ident], 48).resize((12, 12), Image.BOX)
    chico.putalpha(chico.getchannel("A").point(lambda v: 255 if v > 110 else 0))
    return chico


def dibuja(f, lado):
    Retrato.escala = lado / 192
    r = Retrato(192, 192)
    f(r)
    Retrato.escala = 1.0
    return Image.fromarray(r.a)


def generar():
    for ident, f in OBJETOS.items():
        guardar(dibuja(f, 24), PASIVOS / "medianos" / f"{ident}.png")
        guardar(dibuja(f, 48), PASIVOS / "grandes" / f"{ident}.png")
    for ident in FINOS + SUAVES:
        guardar(pequeno(ident), PASIVOS / f"{ident}.png")
    for f in (tienda_corazon, tienda_ranura, tienda_ordago, tienda_rebarajar):
        guardar(dibuja(f, 24), OBJ / f"{f.__name__}.png")
    tira = Image.new("RGBA", (32 * len(SIMBOLOS), 32))
    for i, f in enumerate(SIMBOLOS):
        tira.alpha_composite(dibuja(f, 32), (32 * i, 0))
    guardar(tira, OBJ / "simbolos_grandes.png")
    guardar(puerta(), RAIZ / "assets/pantallas/ascensor.png")


if __name__ == "__main__":
    generar()
