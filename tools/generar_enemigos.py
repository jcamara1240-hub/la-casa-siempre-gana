"""Los enemigos sin cara de persona (fichas, dados, naipes, cubiletes...) y los jefes de la partida.

Con las herramientas de los retratos (generar_retratos.py), pero a su tamaño: aquí cada píxel cuenta.
Los jefes son los mismos que en su presentación. Todos van en tiras de fotogramas en horizontal.

Uso:  python tools/generar_enemigos.py
"""
import math

from PIL import Image

from generar_personajes import MADERA, contorno, guardar, hoja, pega, v
from generar_retratos import (AZUL, BLANCO, CIELO, CREMA, FIELTRO, GRANA, GRIS, LATON, LILA, MENTA, METAL, MORADO,
                              NARANJA, NEGRO, NOCHE, ORO, PAPEL, PIEL, ROJO, SANGRE, TINTA, TRAJE, VERDE, VINO, Retrato,
                              engorda, gira)

COLOR_CIELO = ("2e6fb0", "6fc3e8", "c8f0ff")
MARINO = ("1c3c70", "2e6fb0", "6fc3e8")


def sale(cuadros, nombre, borde=False):
    imgs = [Image.fromarray(r.a) for r in cuadros]
    guardar(hoja([contorno(i) for i in imgs] if borde else imgs, len(imgs)), nombre)


def punto(r, x, y, c, an=1, al=1):
    r.tinta(r.caja(x, y, an, al), c)


def ojillos(r, x, y, sep=3, iris=ROJO, blanco=BLANCO, al=2, enfado=True, mira=0):
    """Dos ojos de 3 de ancho con la ceja en diagonal: a este tamaño, eso ya es una cara."""
    for s in (-1, 1):
        cx = x + s * sep
        punto(r, cx - 1, y, blanco, 3, al)
        punto(r, cx + mira, y + al - 2, iris, 1, 2)
        if enfado:
            punto(r, cx - s, y - 1, NEGRO, 1, 2)
            punto(r, cx, y - 1, NEGRO)
            punto(r, cx + s, y - 2, NEGRO, 1, 1)


def dentadura(r, x, y, an, al, picos=True, color=BLANCO):
    punto(r, x - 1, y - 1, NEGRO, an + 2, al + 2)
    punto(r, x, y, "3a0a1c", an, al)
    for i in range(0, an, 2):
        punto(r, x + i, y, color)
        if al > 2:
            punto(r, x + i + (1 if picos else 0), y + al - 1, color)


# ================================================================ la horda
def ficha(tam, tonos, franja, f, grande=False):
    c = tam / 2 - 0.5
    R = tam / 2 - 2
    r = Retrato(tam, tam)
    v(r, r.elipse(c, c, R, R), tonos, (-1, -2), (1, 1))
    disco = r.elipse(c, c, R, R)
    dentro = R * 0.66
    aro = disco & ~r.elipse(c, c, dentro + 0.6, dentro + 0.6)
    n = 6
    for i in range(n):  # las marcas del canto, que giran
        a = (i + f / 4) * math.tau / n
        ancho = 0.24
        cuna = r.poli((c, c), (c + math.cos(a - ancho) * 40, c + math.sin(a - ancho) * 40), (c + math.cos(a + ancho) * 40, c + math.sin(a + ancho) * 40))
        r.tinta(aro & cuna, franja[1] if math.sin(a) < 0.5 else franja[0])
    r.tinta(r.elipse(c, c, dentro + 0.6, dentro + 0.6) & ~r.elipse(c, c, dentro - 0.4, dentro - 0.4), tonos[0])
    m = r.elipse(c, c, dentro - 0.4, dentro - 0.4)
    r.tinta(m, tonos[1])
    r.tinta(m & ~r.elipse(c + 1, c + 1, dentro - 0.4, dentro - 0.4), tonos[2])
    y = round(c) + (1 if f % 2 else 0)
    x = round(c)
    if grande:
        ojillos(r, x, y - 3, 4, NEGRO, CREMA, 3)
        dentadura(r, x - 4, y + 3, 9, 3 if f != 3 else 4)
    else:
        for s in (-1, 1):
            punto(r, x + (s if s > 0 else -2), y - 2, CREMA, 2, 2)
            punto(r, x + (s if s > 0 else -1), y - 1, NEGRO)
            punto(r, x + s * 2 - (0 if s > 0 else 0), y - 3, NEGRO, 1, 1)
            punto(r, x + (1 if s > 0 else -1), y - 2, NEGRO)
        punto(r, x - 2, y + 2, NEGRO, 5, 2)
        punto(r, x - 2, y + 2, BLANCO)
        punto(r, x, y + 2, BLANCO)
        punto(r, x + 2, y + 2, BLANCO)
    return r


def fichas():
    sale([ficha(18, SANGRE, ("c8b498", CREMA), f) for f in range(4)], "ficha")
    sale([ficha(28, FIELTRO, ("c8b498", CREMA), f, True) for f in range(4)], "ficha_grande")
    oro = []
    for f in range(4):
        r = ficha(18, LATON, ("d63d4f", ROJO), f)
        x, y = ((4, 3), (13, 4), (12, 13), (3, 12))[f]
        for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
            punto(r, x + dx, y + dy, BLANCO)
        oro.append(r)
    sale(oro, "ficha_oro")


def cubo(r, x, y, t, tonos, pipas=ROJO):
    """Un dado de frente con su tapa: x, y es la esquina de arriba de la cara; t, el lado."""
    v(r, r.poli((x, y), (x + 3, y - 3), (x + t + 2, y - 3), (x + t - 1, y)), (tonos[1], tonos[2], tonos[2]), None, None)
    v(r, r.poli((x + t - 1, y), (x + t + 2, y - 3), (x + t + 2, y + t - 4), (x + t - 1, y + t - 1)), (tonos[0], tonos[0], tonos[0]), None, None)
    v(r, r.caja(x, y, t, t), tonos, (-1, -1), (1, 1))
    punto(r, x + 4, y - 2, pipas, 2, 1)
    punto(r, x + t - 2, y - 2, pipas, 2, 1)


def dado():
    cuadros = []
    for f in range(4):
        r = Retrato(26, 20)
        b = (0, 1, 2, 1)[f]
        # Alas de paloma, que baten
        sube = (-5, -1, 4, 0)[f]
        for s in (-1, 1):
            x = 13 + s * 6
            for k, (l, dy) in enumerate(((7, 0), (6, 2), (4, 4))):
                p = (x + s * l, 9 + b + sube * (1 - k * 0.25) + dy)
                v(r, r.capsula((x, 9 + b + dy * 0.6), p, 1.2, 0.8), PAPEL, (0, -1), None)
        cubo(r, 8, 6 + b, 10, PAPEL)
        for x, y in ((9, 7), (16, 7), (9, 14), (16, 14)):
            punto(r, x, y + b, VINO)
        ojillos(r, 13, 9 + b, 2, ROJO, NEGRO, 2)
        punto(r, 11, 13 + b, NEGRO, 4, 1 if f % 2 else 2)
        punto(r, 11, 13 + b, BLANCO)
        punto(r, 14, 13 + b, BLANCO)
        cuadros.append(r)
    sale(cuadros, "dado")


def dado_bomba():
    cuadros = []
    for f in range(4):
        r = Retrato(20, 22)
        b = f % 2
        arde = f in (1, 3)
        cubo(r, 3, 9 + b, 11, SANGRE if arde else ("3a0a1c", VINO, ROJO), ORO)
        for x, y in ((4, 10), (12, 10), (4, 18), (12, 18)):
            punto(r, x, y + b, CREMA)
        ojillos(r, 8, 13 + b, 3, NEGRO, ORO if arde else CREMA, 2)
        dentadura(r, 5, 16 + b, 7, 2)
        r.linea((10, 6 + b), (12, 3 + b), MADERA[2], 1)
        x, y = 13, 2 + b
        for dx, dy, c in ((0, 0, BLANCO), (1, 0, ORO), (-1, 0, ORO), (0, 1, ORO), (0, -1, ORO), (2 if arde else -1, -1, NARANJA), (1, 2, NARANJA), (-1 if arde else 2, 1, ROJO)):
            punto(r, x + dx, y + dy, c)
        cuadros.append(r)
    sale(cuadros, "dado_bomba")


def patas(r, x1, x2, y, f, color=NEGRO, an=3):
    alza = {0: (0, 1), 1: (0, 0), 2: (1, 0), 3: (0, 0)}[f]
    for x, s in ((x1, alza[0]), (x2, alza[1])):
        punto(r, x + 1, y - s, NEGRO, 1, 2)
        punto(r, x, y + 2 - s, NEGRO, an, 1)
        if color != NEGRO:
            punto(r, x, y + 2 - s, color, an, 1)


def sota():
    cuadros = []
    for f in range(4):
        r = Retrato(22, 22)
        b = 0 if f in (0, 2) else 1
        aviso = f == 3
        patas(r, 6, 11, 18, f, ROJO)
        v(r, r.caja(4, 2 + b, 13, 17, 2), PAPEL if not aviso else ("f7c64a", "ffe9a0", BLANCO), (-1, -1), (1, 1))
        punto(r, 5, 4 + b, ROJO, 2, 2)
        punto(r, 14, 15 + b, ROJO, 2, 2)
        # El paje: gorra con pluma, melena y cara de pocos amigos
        v(r, r.poli((6, 7 + b), (7, 4 + b), (13, 4 + b), (15, 7 + b)), MARINO, None, (1, 1))
        for i, (x, y) in enumerate(((14, 4), (15, 3), (16, 2), (17, 2), (17, 3))):
            punto(r, x, y + b, ROJO if i % 2 else ORO)
        punto(r, 6, 8 + b, "a8642c", 9, 5)
        punto(r, 7, 8 + b, PIEL[1], 7, 6)
        punto(r, 7, 8 + b, PIEL[2], 2, 4)
        for x in (8, 12):
            punto(r, x, 10 + b, NEGRO if not aviso else ROJO, 1, 2)
            punto(r, x - (0 if x == 12 else 1), 9 + b, NEGRO, 2, 1)
        punto(r, 9, 13 + b, NEGRO, 3, 1)
        punto(r, 6, 14 + b, ROJO, 9, 2)
        punto(r, 6, 16 + b, AZUL, 9, 1)
        punto(r, 10, 14 + b, ORO, 1, 3)
        # Los brazos y la daga
        v(r, r.elipse(3, 13 + b, 1, 1), PAPEL, None, None)
        v(r, r.elipse(18, 12 + b, 1, 1), PAPEL, None, None)
        v(r, r.poli((18, 10 + b), (19, 10 + b), (19, 5 + b), (18, 6 + b)), METAL if not aviso else LATON, None, (1, 0))
        cuadros.append(r)
    sale(cuadros, "sota")


def reina():
    cuadros = []
    for f in range(4):
        r = Retrato(22, 24)
        b = 0 if f in (0, 2) else 1
        patas(r, 6, 11, 20, f, VINO)
        v(r, r.caja(4, 5 + b, 13, 16, 2), PAPEL, (-1, -1), (1, 1))
        punto(r, 5, 18 + b, ROJO, 2, 2)
        # Melena, cara y vestido
        punto(r, 6, 8 + b, VINO, 9, 8)
        punto(r, 6, 8 + b, ROJO, 1, 7)
        punto(r, 8, 9 + b, PIEL[1], 5, 5)
        punto(r, 8, 9 + b, PIEL[2], 2, 3)
        for x in (8, 12):
            punto(r, x, 10 + b, NEGRO, 1, 2)
        punto(r, 9, 13 + b, ROJO, 3, 1)
        punto(r, 7, 15 + b, SANGRE[1], 7, 4)
        punto(r, 9, 15 + b, PAPEL[1], 3, 1)
        punto(r, 10, 16 + b, ORO, 1, 3)
        # Corona, por encima del naipe
        v(r, r.poli((5, 7 + b), (4, 2 + b), (7, 5 + b), (10, 1 + b), (13, 5 + b), (16, 2 + b), (15, 7 + b)), LATON, (-1, -1), (1, 1))
        for x in (6, 10, 14):
            punto(r, x, 6 + b, ROJO if x == 10 else AZUL)
        # El cetro, que late: es el que cura
        y = 9 + b
        r.linea((19, y + 3), (19, y + 9), ORO, 1)
        g = 3 if f in (1, 2) else 2.4
        m = r.elipse(19 - g * 0.45, y, g * 0.6, g * 0.6) | r.elipse(19 + g * 0.45, y, g * 0.6, g * 0.6) | r.poli((19 - g, y + 0.4), (19 + g, y + 0.4), (19, y + g * 1.2))
        r.pieza(m, SANGRE, 1, None, (1, 1))
        v(r, r.elipse(18, 15 + b, 1, 1), PAPEL, None, None)
        v(r, r.elipse(3, 15 + b, 1, 1), PAPEL, None, None)
        cuadros.append(r)
    sale(cuadros, "reina")


def naipe():
    cuadros = []
    for f in range(4):
        r = Retrato(20, 20)
        b = 0 if f in (0, 2) else 1
        aviso = f == 3
        tonos = MARINO if not aviso else LATON
        patas(r, 5, 11, 16, f)
        dx = 1 if f == 0 else -1 if f == 2 else 0
        m = r.poli((4 + dx, 1 + b), (15 + dx, 1 + b), (15, 17 + b), (4, 17 + b))
        v(r, m, PAPEL, (-1, -1), None)
        dentro = r.poli((6 + dx, 3 + b), (13 + dx, 3 + b), (13, 15 + b), (6, 15 + b))
        r.tinta(dentro, tonos[1])
        for y in range(3, 16):  # el dibujo del dorso
            for x in range(6, 14):
                if (x + y) % 4 == 0 or (x - y) % 4 == 0:
                    r.tinta(r.caja(x, y + b, 1, 1) & dentro, tonos[0])
        punto(r, 5, 7 + b, tonos[0], 10, 7)
        ojillos(r, 10, 8 + b, 2 if not aviso else 3, ROJO if aviso else NEGRO, BLANCO, 3)
        dentadura(r, 7, 13 + b, 6, 1 if not aviso else 2)
        cuadros.append(r)
    sale(cuadros, "naipe")


def joker():
    cuadros = []
    for f in range(4):
        r = Retrato(24, 24)
        b = 0 if f in (0, 2) else 1
        g = (0, 1, 0, -1)[f]
        # Gorguera
        for i in range(5):
            v(r, r.elipse((4, 19, 8, 15, 11.5)[i], 20.5, 1.8, 1.8), (SANGRE, MARINO, PAPEL, PAPEL, LATON)[i], None, (1, 1))
        # Gorro de tres puntas, con cascabeles
        for tonos, pts, (cx, cy) in (
                (SANGRE, ((5, 11), (9, 5), (4, 4), (1, 9 + g)), (1, 10 + g)),
                (MARINO, ((18, 11), (14, 5), (19, 4), (22, 9 - g)), (22, 10 - g)),
                (LATON, ((7, 10), (11 + g, 1), (16, 10)), (11 + g, 1))):
            v(r, r.poli(*[(x, y + b) for x, y in pts]), tonos, (-1, -1), (1, 1))
            v(r, r.elipse(cx, cy + b, 1, 1), LATON, None, (1, 1))
        v(r, r.elipse(11.5, 14 + b, 6.5, 5.5), ("c8c0d4", BLANCO, BLANCO), (-1, -2), None)
        punto(r, 5, 9 + b, NEGRO, 14, 1)
        for i in range(5):
            punto(r, 6 + i * 3, 10 + b, (ROJO, ORO, AZUL)[i % 3], 2, 1)
        for x, c in ((8, ROJO), (15, AZUL)):  # rombos en los ojos
            punto(r, x, 11 + b, c, 1, 5)
            punto(r, x - 1, 12 + b, c, 3, 3)
            punto(r, x - 1, 13 + b, NEGRO, 3, 1)
            punto(r, x, 13 + b, ORO, 1, 1)
        punto(r, 11, 14 + b, ROJO, 2, 2)
        punto(r, 7, 16 + b, NEGRO, 10, 1)
        punto(r, 8, 17 + b, NEGRO, 8, 2 if f == 3 else 1)
        for x in range(8, 16, 2):
            punto(r, x, 17 + b, BLANCO)
        punto(r, 6, 15 + b, NEGRO)
        punto(r, 17, 15 + b, NEGRO)
        cuadros.append(r)
    sale(cuadros, "joker")


def cubilete():
    cuadros = []
    for f in range(4):
        r = Retrato(22, 26)
        alza = (0, 1, 2, 1)[f]
        gx = (0, 1, 0, -1)[f]
        # Debajo, a oscuras, los que lo llevan: ojos y patitas
        r.tinta(engorda(r.caja(3, 18, 16, 6, 2), 1), NEGRO)
        for x in (6, 13):
            punto(r, x, 22, ORO, 2, 1)
            punto(r, x + (0 if x < 9 else 1), 22, ROJO)
        for x in (4, 9, 15):
            punto(r, x + (f % 2), 24, MADERA[2], 2, 1)
        y = -alza
        v(r, r.poli((6 + gx, 4 + y), (15 + gx, 4 + y), (18, 20 + y), (3, 20 + y)), GRANA, (-2, -1), (1, 1))
        v(r, r.elipse(10.5 + gx, 4 + y, 5, 1.6), SANGRE, None, (1, 1))
        punto(r, 6 + gx, 7 + y, ORO, 10, 1)
        punto(r, 6 + gx, 8 + y, "a8642c", 10, 1)
        v(r, r.caja(2, 18 + y, 18, 3, 1), LATON, (-1, -1), (1, 1))
        for x in (4, 7, 10, 13, 16):
            punto(r, x, 19 + y, "a8642c")
        ojillos(r, 11, 12 + y, 3, NEGRO, ORO, 2)
        dentadura(r, 8, 15 + y, 6, 1)
        cuadros.append(r)
    sale(cuadros, "cubilete")


def camara():
    cuadros = []
    for f in range(4):
        r = Retrato(22, 22)
        luz = f >= 2
        v(r, r.caja(6, 0, 10, 3, 1), METAL, (-1, -1), (1, 1))
        v(r, r.caja(9, 3, 4, 4), TINTA, None, (1, 0))
        v(r, r.poli((3, 7), (18, 7), (20, 10), (20, 16), (18, 19), (3, 19), (1, 16), (1, 10)), METAL, (-2, -2), (1, 1))
        punto(r, 3, 17, "5c5468", 15, 1)
        v(r, r.elipse(10.5, 13, 5, 5), TINTA, (-1, -1), (1, 1))
        r.tinta(r.elipse(10.5, 13, 3, 3), VINO if not luz else ROJO)
        r.tinta(r.elipse(10.5, 13, 1.5, 1.5), ROJO if not luz else ORO)
        punto(r, 8, 10, BLANCO, 2, 1)
        punto(r, 8, 11, BLANCO)
        punto(r, 17, 9, ROJO if luz else "3a0a1c", 2, 2)
        r.tinta(r.poli((3, 7), (18, 7), (17, 9), (4, 9)), "5c5468")
        for x in (3, 17):
            punto(r, x, 16, NEGRO)
        cuadros.append(r)
    sale(cuadros, "camara")


# ================================================================ los jefes (48x48)
def ojazo(r, x, y, rx, ry, iris=ROJO, mira=0.0, ceja=1, blanco=CREMA, g=2):
    """Ojo grande cortado por la ceja. ceja: 1 si cae hacia la derecha, -1 hacia la izquierda."""
    m = r.elipse(x, y, rx, ry) & r.poli((x - rx - 2, y - ry * 0.5 - ceja * 2), (x + rx + 2, y - ry * 0.5 + ceja * 2), (x + rx + 2, 60), (x - rx - 2, 60))
    r.tinta(engorda(m, 1), NEGRO)
    r.tinta(m, blanco)
    r.tinta(r.elipse(x + mira, y + 0.6, rx * 0.5, ry * 0.62) & m, iris)
    r.tinta(r.caja(round(x + mira), round(y), 1, 2) & m, NEGRO)
    r.linea((x - rx - 1, y - ry * 0.5 - ceja * 2 - 1), (x + rx + 1, y - ry * 0.5 + ceja * 2 - 1), NEGRO, g)


def colmillos(r, m, n, alto, picos=True):
    r.boca(m, n, alto, picos=picos, color=BLANCO, borde=1, sombra=0)


def jefe_pez():
    cuadros = []
    for f in range(3):
        r = Retrato(48, 48)
        c = (0, 3, 1)[f]
        nar = ("a8501c", NARANJA, "ffb070")
        v(r, r.poli((11, 24), (1, 12 + c), (4, 24), (1, 37 - c)), nar)
        r.linea((8, 23), (3, 17 + c), "a8501c", 1)
        r.linea((8, 26), (3, 32 - c), "a8501c", 1)
        v(r, r.poli((14, 14), (20, 4), (28, 6), (33, 13)), nar)
        for x in (20, 24, 28):
            r.linea((x, 12), (x + 1, 8), "a8501c", 1)
        cuerpo = r.elipse(26, 25, 18, 15)
        v(r, cuerpo, SANGRE, (-2, -3), (1, 2))
        r.tinta(cuerpo & r.elipse(26, 38, 17, 9), NARANJA)
        r.tinta(cuerpo & r.elipse(25, 40, 15, 8), "ffb070")
        for j in range(4):
            for i in range(5):
                x, y = 12 + i * 4 + (j % 2) * 2, 17 + j * 4
                r.tinta(r.caja(x, y, 1, 2) & cuerpo, VINO)
                r.tinta(r.caja(x - 1, y + 2, 1, 1) & cuerpo, VINO)
        ab = 11 if f == 2 else 3
        m = r.poli((47, 25 - ab * 0.4), (33, 27), (30, 29), (34, 30 + ab * 0.5), (46, 29 + ab)) & r.elipse(27, 25, 18, 15.5)
        r.boca(m, 5, 4 if f == 2 else 2, color=BLANCO, borde=1, sombra=0)
        r.trazo([(43, 25 - ab * 0.4), (34, 26), (30, 29), (34, 31 + ab * 0.5)], "ffb070", 1)
        v(r, r.elipse(33, 17, 7, 6), PAPEL, (-1, -1), None)
        r.tinta(r.elipse(35, 18, 3.5, 3.5), ORO)
        r.tinta(r.elipse(35.5, 18, 1.5 if f == 2 else 2.2, 2.4), NEGRO)
        punto(r, 34, 16, BLANCO, 2, 2)
        v(r, r.poli((25, 9), (41, 14), (41, 17), (25, 13)), GRANA, None, (0, 1))
        v(r, r.poli((15, 27), (22, 26), (17, 35 - c), (10, 33 - c)), nar)
        cuadros.append(r)
    sale(cuadros, "pez_rojo")


def jefe_tragaperras():
    cuadros = []
    for f in range(3):
        r = Retrato(48, 48)
        for x in (9, 29):
            v(r, r.caja(x, 43, 8, 4, 1), TINTA, (-1, -1), (1, 1))
        # La palanca baja con la tirada
        y = 8 + f * 5
        r.tinta(engorda(r.capsula((41, 27), (44, y + 2), 1), 1), NEGRO)
        r.tinta(r.capsula((41, 27), (44, y + 2), 1), METAL[2])
        v(r, r.elipse(44, y, 2.6, 2.6), SANGRE, (-1, -1), (1, 1))
        v(r, r.caja(38, 24, 4, 7, 1), METAL, (-1, -1), None)
        v(r, r.poli((8, 11), (37, 11), (39, 44), (6, 44)), GRANA, (-2, 0), (1, 1))
        v(r, r.caja(10, 2, 26, 9, 3), LATON, (-1, -1), (1, 1))
        punto(r, 13, 5, NEGRO, 20, 4)
        for i in range(5):
            r.palo(15 + i * 4, 6.6, 2.2, "d", (ORO if (i + f) % 2 else ROJO))
        for i in range(7):
            for x in (8, 37):
                punto(r, x, 14 + i * 4, ORO if (i + f) % 2 else CREMA)
        # La ventana; los símbolos van aparte (rodillos.png)
        v(r, r.caja(10, 15, 26, 14, 1), LATON, None, None)
        punto(r, 11, 16, NOCHE, 24, 12)
        punto(r, 11, 16, NEGRO, 24, 1)
        for x in (20, 28):
            punto(r, x, 16, NEGRO, 1, 12)
        v(r, r.poli((8, 13), (23, 17), (38, 13), (38, 15), (23, 19), (8, 15)), SANGRE, None, (0, 1))
        alto = 9 if f == 2 else 6
        m = r.poli((12, 33), (34, 33), (32, 33 + alto), (14, 33 + alto))
        colmillos(r, m, 7, 3, False)
        if f == 2:
            for x, yy in ((16, 38), (21, 39), (26, 38), (30, 40)):
                r.tinta(r.elipse(x, yy, 1.5, 1.5), ORO)
                punto(r, x, yy, "a8642c")
        cuadros.append(r)
    sale(cuadros, "jefe")


def jefe_ruleta():
    cuadros = []
    for f in range(4):
        r = Retrato(48, 48)
        c = 23.5
        v(r, r.elipse(c, c, 22, 22), ("8a4a1c", "c8823c", "ffd070"), (-2, -2), (1, 1))
        for i in range(12):
            a = i * math.tau / 12 + f * 0.13
            r.tinta(r.elipse(c + math.cos(a) * 20.2, c + math.sin(a) * 20.2, 0.6, 0.6), CREMA if i % 2 else ORO)
        r.tinta(r.elipse(c, c, 18.4, 18.4), NEGRO)
        rueda = r.elipse(c, c, 17.6, 17.6)
        n = 14
        giro = f * math.tau / n / 2
        for i in range(n):
            a0, a1 = giro + i * math.tau / n, giro + (i + 1) * math.tau / n
            q = r.poli((c, c), (c + math.cos(a0) * 30, c + math.sin(a0) * 30), (c + math.cos(a1) * 30, c + math.sin(a1) * 30)) & rueda
            claro = math.cos((a0 + a1) / 2 + 2.3) > 0
            r.tinta(q, VERDE if i == 0 else ((ROJO if claro else "b02a44") if i % 2 else ("342848" if claro else "1c1628")))
        for i in range(n):
            a0 = giro + i * math.tau / n
            r.tinta(r.forma(lambda d: d.line([(c, c), (c + math.cos(a0) * 17, c + math.sin(a0) * 17)], fill=1)), "a8642c")
        v(r, r.elipse(c, c, 10.5, 10.5), LATON, (-2, -2), (1, 1))
        for s in (-1, 1):
            ojazo(r, c + s * 4.5, c - 2, 3, 3, ROJO, -0.3, -s)
        colmillos(r, r.poli((c - 6, c + 3), (c + 6, c + 3), (c + 4, c + 6 + f % 2), (c - 4, c + 6 + f % 2)), 5, 2)
        a = -f * math.tau / 4 - 0.7
        for k in (2, 1, 0):
            q = a + k * 0.16
            r.tinta(r.elipse(c + math.cos(q) * 15, c + math.sin(q) * 15, 2.2 - k * 0.5, 2.2 - k * 0.5), BLANCO, 255 - k * 70)
        cuadros.append(r)
    sale(cuadros, "ruleta")


def jefe_mosca():
    cuadros = []
    for f in range(3):
        r = Retrato(48, 48)
        sube = (-9, 5, -2)[f]
        for s in (-1, 1):
            for (l, dy, g) in ((19, 0, 5), (15, 7, 4)):
                m = r.capsula((24 + s * 6, 19 + dy * 0.4), (24 + s * l, 17 + sube * (1 - dy * 0.05) + dy), 2, g)
                r.tinta(engorda(m, 1), NEGRO)
                r.tinta(m, "4c8cc0")
                r.tinta(m & ~r.capsula((24 + s * 6 + 1, 21 + dy * 0.4), (24 + s * l + 1, 19 + sube * (1 - dy * 0.05) + dy), 2, g), "c8f0ff")
                r.linea((24 + s * 7, 19 + dy * 0.4), (24 + s * (l + 1), 17 + sube + dy), AZUL, 1)
        for s in (-1, 1):  # patas
            for yy, x in ((33, 13), (38, 15)):
                r.trazo([(24 + s * 6, yy - 3), (24 + s * x, yy), (24 + s * (x + 1), yy + 6)], NEGRO, 2)
        v(r, r.poli((15, 26), (33, 26), (31, 40), (24, 46), (17, 40)), TINTA, (-2, -1), (1, 1))
        for y in (38, 41):
            punto(r, 19, y, MORADO, 11, 1)
        v(r, r.poli((20, 26), (28, 26), (24, 38)), PAPEL, (-1, 0), None)
        punto(r, 24, 32, NEGRO)
        punto(r, 24, 35, NEGRO)
        v(r, r.elipse(24, 20, 9, 8), TINTA, None, (1, 1))
        for s in (-1, 1):
            m = r.elipse(24 + s * 7.5, 15, 7, 8)
            v(r, m, SANGRE, (-2, -2), (1, 1))
            for j in range(8):
                for i in range(7):
                    r.tinta(r.caja(round(24 + s * 7.5) - 7 + i * 2 + j % 2, 8 + j * 2, 1, 1) & m, VINO)
            punto(r, round(24 + s * 7.5) - 4, 10, BLANCO, 2, 2)
            r.linea((24 + s * 2, 13), (24 + s * 14, 7), NEGRO, 2)
        for s in (-1, 1):
            r.tinta(engorda(r.poli((24 + s, 22), (24 + s * 4, 23), (24 + s * (3 if f == 2 else 2), 27)), 1), NEGRO)
            r.tinta(r.poli((24 + s, 22), (24 + s * 4, 23), (24 + s * (3 if f == 2 else 2), 27)), METAL[2])
        v(r, r.poli((24, 28), (18, 25), (18, 31)), SANGRE, None, (1, 1))
        v(r, r.poli((24, 28), (30, 25), (30, 31)), SANGRE, None, (1, 1))
        punto(r, 23, 27, ORO, 3, 3)
        if f == 2:
            for i in range(4):
                a = (i - 1) * 0.32
                x, y = 38 + math.sin(a) * 9, 39 - math.cos(a) * 9
                v(r, r.girada(x, y, 7, 10, a), PAPEL, (-1, -1), None)
                r.palo(x, y, 2, "pcdt"[i], ROJO if i in (1, 2) else NEGRO)
            v(r, r.elipse(38, 38, 2, 2), PAPEL, (-1, -1), None)
        cuadros.append(r)
    sale(cuadros, "mosca")


def jefe_rey():
    cuadros = []
    for f in range(3):
        r = Retrato(48, 48)
        pasado = f == 2  # se ha pasado de 21: sin color y con los ojos en cruz
        pelo = ("8c8494", "d8d0c8", BLANCO)
        v(r, r.caja(6, 1, 35, 46, 3), PAPEL if not pasado else CANAS_REY, (-2, -2), (1, 1))
        r.tinta(r.caja(8, 3, 31, 42, 2) & ~r.caja(9, 4, 29, 40, 1), ROJO if not pasado else GRIS)
        for x, y in ((12, 8), (35, 8)):
            r.palo(x, y, 2.4, "c", ROJO if not pasado else "6c6474")
        manto = GRANA if not pasado else ("4a3466", "6c6474", GRIS)
        v(r, r.poli((13, 36), (34, 36), (38, 44), (9, 44)), manto)
        v(r, r.poli((14, 35), (33, 35), (36, 39), (11, 39)), PAPEL, (-1, -1), None)
        for x in (14, 19, 28, 33):
            punto(r, x, 37, NEGRO)
        v(r, r.poli((12, 17), (35, 17), (36, 33), (11, 33)), ("6c6474", GRIS, CREMA), (-2, 0), None)
        v(r, r.poli((14, 15), (33, 15), (33, 28), (29, 34), (18, 34), (14, 28)), PIEL)
        v(r, r.poli((13, 26), (19, 28), (24, 26), (29, 28), (34, 26), (32, 35), (24, 43), (15, 35)), pelo, (-1, -2), (1, 1))
        for x in (19, 23, 27):
            r.linea((x, 34), (22 + (x - 19) * 0.4, 39), "8c8494", 1)
        ab = (2, 4, 2)[f]
        m = r.poli((20, 30), (28, 30), (27, 30 + ab), (21, 30 + ab))
        colmillos(r, m, 4, 2)
        v(r, r.poli((23, 21), (25, 21), (27, 27), (21, 27)), PIEL, (-1, -1), (1, 1))
        for s in (-1, 1):
            x = 24 + s * 6
            if pasado:
                r.linea((x - 2, 20), (x + 2, 24), NEGRO, 1)
                r.linea((x + 2, 20), (x - 2, 24), NEGRO, 1)
            else:
                ojazo(r, x, 22, 3.4, 3, ORO if f == 0 else ROJO, 0, -s, BLANCO)
                r.linea((x - s * 4, 20), (x + s * 5, 17), pelo[1], 2)
        v(r, r.poli((13, 17), (11, 5), (17, 11), (20, 3), (24, 10), (28, 3), (31, 11), (37, 5), (34, 17)), LATON if not pasado else METAL, (-1, -2), (1, 1))
        for x, y in ((11, 4), (20, 2), (28, 2), (36, 4)):
            r.tinta(r.elipse(x, y, 1.2, 1.2), ROJO)
        for i, x in enumerate((17, 21, 24, 27, 31)):
            punto(r, x, 14, (ROJO, AZUL)[i % 2], 1, 2)
        cuadros.append(r)
    sale(cuadros, "rey_blackjack")


CANAS_REY = ("8c8494", "c8c0c0", "e4dccb")


def jefe_dados():
    cuadros = []
    for f in range(4):
        r = Retrato(48, 48)
        a = (0.0, 0.07, 0.0, -0.07)[f]
        b = (0, -2, -3, -1)[f]
        cx, cy, t = 21, 28 + b, 15.5

        def p(u, w):
            return gira((cx + u * t, cy + w * t), (cx, cy), a)
        k = 0.42
        v(r, r.poli(p(-1, -1), p(-1 + k, -1 - k), p(1 + k, -1 - k), p(1, -1)), (BLANCO, BLANCO, BLANCO), None, None)
        v(r, r.poli(p(1, -1), p(1 + k, -1 - k), p(1 + k, 1 - k), p(1, 1)), ("8c7c6c", "b8a88c", "c8b498"), None, None)
        for u in (-0.4, 0.2, 0.8):
            r.tinta(r.elipse(*p(u, -1.2), 1.8, 1), ROJO)
        for w in (-0.7, 0.35):
            r.tinta(r.elipse(*p(1.2, w), 1, 2), VINO)
        v(r, r.poli(p(-1, -1), p(1, -1), p(1, 1), p(-1, 1)), PAPEL, (-2, -2), (1, 1))
        for u, w in ((-0.74, -0.74), (0.74, -0.74), (-0.76, 0.76), (0.76, 0.76)):
            r.tinta(r.elipse(*p(u, w), 2.6, 2.6), ROJO)
            r.tinta(r.elipse(*p(u + 0.03, w + 0.04), 1.6, 1.6), VINO)
        for s in (-1, 1):
            ojazo(r, *p(s * 0.36, -0.18), 4.4, 4.2, ROJO, -0.4, -s, ORO)
        ab = 0.14 + 0.1 * (f % 2)
        colmillos(r, r.poli(p(-0.55, 0.36), p(0.55, 0.36), p(0.42, 0.42 + ab), p(-0.42, 0.42 + ab)), 7, 3)
        r.trazo([p(-0.98, 0.05), p(-0.8, 0.12), p(-0.86, 0.3)], "8c7c6c", 1)
        r.trazo([p(0.15, -0.98), p(0.08, -0.76), p(0.2, -0.64)], "8c7c6c", 1)
        cuadros.append(r)
    sale(cuadros, "dados")


def jefe_revolver():
    cuadros = []
    for f in range(6):
        r = Retrato(48, 48)
        c = 23.5
        v(r, r.elipse(c, c, 22, 22), METAL, (-2, -3), (1, 2))
        for i in range(6):  # las muescas del tambor
            a = (i + 0.5) * math.tau / 6 + f * math.tau / 36
            r.tinta(r.elipse(c + math.cos(a) * 22, c + math.sin(a) * 22, 2.4, 2.4) & r.elipse(c, c, 23, 23), NEGRO)
        v(r, r.elipse(c, c, 18, 18), TRAJE, (-2, -2), (1, 1))
        for i in range(6):
            a = i * math.tau / 6 + f * math.tau / 36 - math.pi / 2
            x, y = c + math.cos(a) * 13, c + math.sin(a) * 13
            r.tinta(r.elipse(x, y, 4.8, 4.8), METAL[1])
            r.tinta(r.elipse(x, y, 4, 4), NEGRO)
            r.tinta(r.elipse(x, y, 3, 3), LATON[1])
            r.tinta(r.elipse(x - 0.8, y - 0.8, 1.6, 1.6), LATON[2])
            r.tinta(r.elipse(x, y, 1, 1), LATON[0])
        v(r, r.elipse(c, c, 7.6, 7.6), LATON, (-1, -2), (1, 1))
        for s in (-1, 1):
            ojazo(r, c + s * 3.4, c - 1, 2.6, 2.4, ROJO, 0, -s, BLANCO)
        punto(r, 20, 27, NEGRO, 8, 3)
        for x in (20, 22, 24, 26):
            punto(r, x, 27, BLANCO)
            punto(r, x + 1, 29, BLANCO)
        cuadros.append(r)
    sale(cuadros, "revolver")


def jefe_bingo():
    cuadros = []
    for f in range(4):
        r = Retrato(48, 48)
        v(r, r.poli((11, 36), (36, 36), (42, 47), (5, 47)), GRANA, (-2, -1), (1, 1))
        c, cy = 23.5, 20
        v(r, r.elipse(c, cy, 19.5, 19), LATON, (-1, -2), (1, 1))
        m = r.elipse(c, cy, 17.5, 17)
        r.tinta(m, "2a5c94")
        r.tinta(m & ~r.elipse(c + 2, cy + 2, 17.5, 17), CIELO)
        for i in range(9):
            a = i * 2.4 + f * math.tau / 4 * (1 if i % 2 else -1)
            d = 6 + (i * 5) % 9
            x, y = c + math.cos(a) * d, cy + 5 + math.sin(a) * d * 0.7
            q = r.elipse(x, y, 3.6, 3.6) & m
            r.tinta(engorda(q, 1) & m, NEGRO)
            r.tinta(q, (ROJO, NARANJA, ORO, VERDE, LILA)[i % 5])
            r.tinta(r.elipse(x, y, 1.6, 1.6) & m, CREMA)
        for s in (-1, 1):
            x, y = c + s * 7, cy - 3 + (1 if (f + (s > 0)) % 2 else 0)
            v(r, r.elipse(x, y, 5.6, 5.6), ("b04c8c", "ff82c8", "ffc0e4"), (-1, -1), (1, 1))
            ojazo(r, x, y + 0.5, 3.6, 3.4, NEGRO, -0.3, -s, BLANCO, 2)
        punto(r, 23, 2, "f7c64a", 2, 36)
        r.tinta((r.elipse(c, cy, 15, 14.6) & ~r.elipse(c + 1.6, cy + 1.6, 15, 14.6)) & r.caja(0, 0, 19, 17), BLANCO, 200)
        v(r, r.elipse(c, 1.5, 3, 2), LATON, None, (1, 1))
        colmillos(r, r.poli((11, 39), (36, 39), (37, 43 + f % 2), (10, 43 + f % 2)), 8, 2)
        cuadros.append(r)
    sale(cuadros, "bingo")


def jefe_cajero():
    cuadros = []
    for f in range(3):
        r = Retrato(48, 48)
        ira = f == 2
        b = 1 if f == 1 else 0
        for x, dy in ((11, b), (31, 1 - b)):
            v(r, r.caja(x + 1, 40, 4, 5), METAL, (-1, 0), None)
            v(r, r.caja(x - 2, 44 - dy, 9, 3, 1), TINTA, None, (1, 1))
        v(r, r.poli((13, 1 + b), (35, 1 + b), (37, 17 + b), (11, 17 + b)), METAL, (-2, -2), (1, 1))
        punto(r, 14, 4 + b, NEGRO, 20, 11)
        punto(r, 15, 5 + b, "3a0a1c" if ira else "0e3a34", 18, 9)
        col, luz = (ROJO, "ffb0b0") if ira else (MENTA, "d8ffe8")
        for s in (-1, 1):
            x = 24 + s * 5
            r.tinta(r.poli((x - s * 3, 9 + b), (x + s * 4, 6 + b), (x + s * 4, 10 + b), (x - s, 12 + b)), col)
            punto(r, x + (1 if s > 0 else -2), 8 + b, luz, 2, 2)
        for i in range(6):
            punto(r, 18 + i * 2, 12 + b + (i % 2), col, 2, 1)
        y = 12 + f * 4
        r.tinta(engorda(r.capsula((41, 27), (44, y + 2), 1), 1), NEGRO)
        r.tinta(r.capsula((41, 27), (44, y + 2), 1), METAL[2])
        v(r, r.elipse(44, y, 2.4, 2.4), SANGRE, None, (1, 1))
        v(r, r.poli((7, 17 + b), (40, 17 + b), (43, 33 + b), (4, 33 + b)), TRAJE, (-2, -1), (1, 1))
        for j in range(3):
            for i in range(6):
                x = 9 + i * 5 - j + 1
                pul = (i + j * 2 + f * 3) % 7 == 0
                punto(r, x, 19 + j * 5 + b, NEGRO, 4, 4)
                punto(r, x, 19 + j * 5 + b + (1 if pul else 0), ORO if (i + j) % 3 == 0 else CREMA, 4, 3 - (1 if pul else 0))
                punto(r, x, 21 + j * 5 + b, "a8642c" if (i + j) % 3 == 0 else GRIS, 4, 1)
        saca = 7 if ira else 0
        if ira:
            m = r.poli((5, 35), (42, 35), (43, 36 + saca), (4, 36 + saca))
            colmillos(r, m, 10, 3)
            for i in range(6):
                r.tinta(r.elipse(9 + i * 6, 40 + i % 2, 1.6, 1.6), ORO)
        v(r, r.caja(3, 34 + b + saca, 41, 6 if not ira else 5, 1), GRANA, (-1, -1), (1, 1))
        v(r, r.caja(19, 36 + b + saca, 10, 2, 1), LATON, None, (0, 1))
        cuadros.append(r)
    sale(cuadros, "cajero")


def jefe_coctelero():
    cuadros = []
    for f in range(4):
        r = Retrato(48, 48)
        agita = f >= 2
        b = 1 if f == 1 else 0
        for x in (15, 25):
            v(r, r.caja(x, 40, 7, 5), TRAJE, (-1, 0), (1, 0))
            v(r, r.caja(x - 1, 44, 9, 3, 1), TINTA, None, (1, 1))
        # El brazo del paño
        v(r, r.capsula((13, 25 + b), (8, 33 + b), 3.4), PAPEL, (-1, -1), (1, 1))
        punto(r, 6, 28 + b, ROJO, 5, 1)
        v(r, r.elipse(8, 37 + b, 2.4, 2.4), PIEL, None, (1, 1))
        v(r, r.caja(3, 35 + b, 5, 10, 1), PAPEL, (-1, -1), None)
        punto(r, 3, 42 + b, ROJO, 5, 1)
        # Chaleco, camisa y mandil
        v(r, r.poli((12, 22 + b), (35, 22 + b), (34, 38 + b), (13, 38 + b)), TINTA, (-2, 0), (1, 1))
        v(r, r.poli((19, 21 + b), (28, 21 + b), (24, 32 + b)), PAPEL, (-1, 0), None)
        for y in (33, 35):
            punto(r, 23, y + b, ORO)
        v(r, r.poli((13, 36 + b), (34, 36 + b), (35, 45), (12, 45)), PAPEL, (-2, -1), (1, 1))
        for x in (18, 24, 30):
            punto(r, x, 39, "c8b498", 1, 6)
        # Cabeza
        v(r, r.caja(20, 18 + b, 8, 5), PIEL, None, None)
        v(r, r.poli((14, 7 + b), (33, 7 + b), (33, 16 + b), (29, 21 + b), (18, 21 + b), (14, 16 + b)), PIEL, (-2, -2), (1, 1))
        for x in (13, 34):
            v(r, r.elipse(x, 13 + b, 1, 2), PIEL, None, None)
        v(r, r.poli((13, 10 + b), (13, 4 + b), (18, 1 + b), (31, 1 + b), (35, 5 + b), (34, 10 + b), (31, 6 + b), (17, 7 + b)), TINTA, (-1, -1), (1, 1))
        r.trazo([(18, 4 + b), (23, 2 + b), (30, 3 + b)], LILA, 1)
        for s in (-1, 1):
            ojazo(r, 24 + s * 5, 12 + b, 2.8, 2.4, VERDE if not agita else ROJO, 0, -s, BLANCO)
        punto(r, 23, 13 + b, PIEL[0], 3, 3)
        if agita:
            punto(r, 19, 18 + b, NEGRO, 10, 3)
            punto(r, 20, 18 + b, BLANCO, 8, 1)
        r.trazo([(14, 13 + b), (15, 17 + b), (19, 17 + b), (24, 16 + b), (29, 17 + b), (33, 17 + b), (34, 13 + b)], NEGRO, 2)
        v(r, r.poli((24, 23 + b), (19, 21 + b), (19, 26 + b)), SANGRE, None, (1, 1))
        v(r, r.poli((24, 23 + b), (29, 21 + b), (29, 26 + b)), SANGRE, None, (1, 1))
        # La coctelera
        if agita:
            x, y, a = (40, 9, 0.25) if f == 2 else (39, 12, -0.3)
            v(r, r.capsula((34, 25), (x, y + 9), 3.2), PAPEL, (-1, -1), (1, 1))
        else:
            x, y, a = 40, 22 + b, 0.0
            v(r, r.capsula((34, 25 + b), (39, 31 + b), 3.2), PAPEL, (-1, -1), (1, 1))

        def en(u, w):
            return gira((x + u, y + w), (x, y), a)
        v(r, r.poli(en(-4, 7), en(-5, -2), en(5, -2), en(4, 7)), METAL, (-2, -1), (1, 1))
        v(r, r.poli(en(-5, -2), en(-2, -7), en(2, -7), en(5, -2)), METAL, (-1, -1), (1, 1))
        v(r, r.elipse(*en(0, -8), 1.2, 1.2), LATON, None, None)
        v(r, r.elipse(*en(0, 5), 3, 2.4), PIEL, (-1, -1), (1, 1))
        if agita:
            for q in range(6):
                t = q * 1.05 + f
                r.tinta(r.elipse(x + math.cos(t) * 7, y - 4 + math.sin(t) * 5, 0.8, 0.8), CIELO if q % 2 else BLANCO)
        cuadros.append(r)
    sale(cuadros, "coctelero")


def jefe_poker():
    """0 cara de póker, 1 enseñando la mano, 2 respira y le da una calada, 3 lanzándote las cartas."""
    cuadros = []
    for n in range(4):
        r = Retrato(48, 48)
        f = n % 2
        lanza = n == 3
        alza = (0, 2, -1, 2)[n]
        v(r, r.poli((9, 31), (38, 31), (46, 38), (46, 47), (1, 47), (1, 38)), TRAJE, (-2, -2), (1, 1))
        v(r, r.poli((19, 30), (29, 30), (24, 40)), PAPEL, (-1, 0), None)
        v(r, r.poli((13, 12 - alza), (35, 12 - alza), (35, 25 - alza), (30, 34 - alza), (18, 34 - alza), (13, 25 - alza)), PIEL, (-2, -2), (1, 1))
        r.tinta(r.poli((14, 13 - alza), (34, 13 - alza), (34, 18 - alza), (14, 18 - alza)), PIEL[0])
        for s in (-1, 1):
            if f:
                ojazo(r, 24 + s * 5.5, 19 - alza, 3.4, 2.8, ROJO, 0, -s, ORO)
            else:
                punto(r, 24 + s * 5 - 3, 18 - alza, NEGRO, 7, 2)
                if n == 0:
                    punto(r, 24 + s * 5 - 1, 19, CREMA, 2, 1)
        v(r, r.poli((23, 19 - alza), (25, 19 - alza), (27, 25 - alza), (21, 25 - alza)), PIEL, (-1, -1), (1, 1))
        if f:
            colmillos(r, r.poli((17, 26 - alza), (31, 26 - alza), (29, 30 - alza), (19, 30 - alza)), 6, 2, False)
        else:
            punto(r, 19, 28 - alza, NEGRO, 10, 1)
        v(r, r.capsula((29, 28 - alza), (38, 30 - alza), 1.2), MADERA, None, None)
        punto(r, 39, 29 - alza, ORO if n else ROJO, 2, 3)
        if n == 2:  # el humo de la calada
            for x, y, g in ((41, 26, 2), (43, 22, 3), (41, 18, 2), (44, 15, 1)):
                r.tinta(r.elipse(x, y, g * 0.7, g * 0.7), "a89a8e")
        v(r, r.poli((14, 11 - alza), (15, 5 - alza), (19, 2), (29, 2), (33, 5 - alza), (34, 11 - alza)), TINTA, (-1, -1), (1, 1))
        v(r, r.poli((9, 10 - alza), (38, 10 - alza), (42, 14 - alza), (24, 16 - alza), (5, 14 - alza)), FIELTRO, (-1, -2), (1, 1))
        r.tinta(r.poli((10, 11 - alza), (22, 11 - alza), (17, 13 - alza), (8, 13 - alza)), MENTA)
        for i in range(5):
            a = (i - 2) * (0.2 + 0.06 * f + 0.1 * lanza)
            x, y = 23.5 + math.sin(a) * 24, 63 - math.cos(a) * 24 - 2 * f - 5 * lanza
            v(r, r.girada(x, y, 9, 13, a), PAPEL if f else GRANA, (-1, -1), (1, 1))
            if f:
                r.palo(x, y, 2.6, "c", ROJO)
            else:
                r.palo(x, y, 2.6, "d", ORO)
        for x in (10, 37):
            v(r, r.elipse(x + (0 if not lanza else (-4 if x < 24 else 4)), 43 - 3 * lanza, 3, 3), PIEL, (-1, -1), (1, 1))
        cuadros.append(r)
    sale(cuadros, "poker")


def jefe_trilero():
    """Los tres cubiletes son iguales a la fuerza: hay que seguir con la vista al bueno.

    40x56, con sitio arriba para levantarse: 0 quieto, 1 respira y parpadea, 2 levantado, con la bolita
    debajo (solo lo hace el bueno, al enseñarse) y 3 pillado, viendo las estrellas."""
    cuadros = []
    for n in range(4):
        r = Retrato(40, 56)
        y = 12 + (0, 1, -9, -4)[n]
        if n >= 2:
            r.tinta(r.elipse(19.5, 50, 16, 4), "14101e")
            v(r, r.elipse(19.5, 48, 4.5, 4.5), SANGRE, (-1, -1), (1, 1))
            punto(r, 18, 45, BLANCO, 2, 1)
        lado = 2 if n == 3 else 0  # pillado se ladea
        v(r, r.poli((10 + lado, 6 + y), (29 + lado, 6 + y), (35, 36 + y), (4, 36 + y)), GRANA, (-3, -2), (1, 1))
        v(r, r.elipse(19.5 + lado, 6 + y, 9.5, 3), SANGRE, (-1, -1), (1, 1))
        v(r, r.poli((9 + lado, 9 + y), (30 + lado, 9 + y), (31 + lado, 13 + y), (8 + lado, 13 + y)), LATON, (-1, -1), (1, 1))
        base = 12 if n == 1 else y
        v(r, r.caja(2, 36 + base, 35, 6, 2), LATON, (-1, -2), (1, 1))
        for x in range(6, 36, 5):
            punto(r, x, 38 + base, "a8642c", 2, 2)
        for s in (-1, 1):
            x = round(19.5 + lado * 0.5 + s * 6)
            if n == 3:
                r.tinta(r.elipse(x, 22 + y, 4.4, 4), CREMA)
                for i in range(-2, 3):
                    punto(r, x + i, 22 + y + i, NEGRO)
                    punto(r, x + i, 22 + y - i, NEGRO)
            elif n == 1:
                punto(r, x - 4, 22 + y, NEGRO, 8, 2)
                punto(r, x - 3, 24 + y, ORO, 6, 1)
            else:
                ojazo(r, 19.5 + s * 6, 22 + y, 4.4, 4, NEGRO, 0, -s, ORO)
        if n == 3:
            r.tinta(r.elipse(20, 31 + y, 4, 3), NEGRO)
            r.tinta(r.elipse(20, 32 + y, 2.4, 1.4), ROJO)
            for x, yy in ((5, 9), (33, 7), (20, 3)):
                punto(r, x, yy, ORO, 1, 3)
                punto(r, x - 1, yy + 1, ORO, 3, 1)
        else:
            colmillos(r, r.poli((12, 29 + y), (27, 29 + y), (25, 32 + y), (14, 32 + y)), 6, 2)
        cuadros.append(r)
    sale(cuadros, "trilero")


if __name__ == "__main__":
    for f in (fichas, dado, dado_bomba, sota, reina, naipe, joker, cubilete, camara, jefe_pez, jefe_tragaperras, jefe_ruleta,
              jefe_mosca, jefe_rey, jefe_dados, jefe_revolver, jefe_bingo, jefe_cajero, jefe_coctelero, jefe_poker,
              jefe_trilero):
        f()
