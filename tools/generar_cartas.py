"""Las cartas de la fila, ilustradas: cada una en dos tamaños. En assets/cartas, la de 32x44 (la fila de
abajo, la tienda, la colección); en assets/cartas/grandes, la de 64x88 (al elegir carta).

Cada dibujo es una función que pinta en un cuadro de 192x192; aquí se reduce a 48x48 y a 24x24.
El color, la rareza y la cifra salen de CARTAS_VISUAL (generar_sprites.py).

Uso:  python tools/generar_cartas.py
"""
import math

import numpy as np
from PIL import Image

import generar_sprites as gs
from generar_encuentros import guardar
from generar_retratos import (BLANCO, CREMA, FIELTRO, GRANA, LATON, METAL, NARANJA, NEGRO, ORO, PAPEL, PIEL, RAIZ, ROJO,
                              SANGRE, SEDA, TINTA, VERDE, VINO, Retrato, _cubo, engorda, gira, rgb)

SALIDA = RAIZ / "assets/cartas"
AZUL = ("1c3c70", "2e6fb0", "6fc3e8")
FUEGO = ("d63d4f", "f0813c", "f7c64a")
MADERA = ("4a2a20", "7c4a30", "b0784c")
ROSA = ("a83a5c", "e8708c", "ffb0c0")
HUESO = ("a89a8e", "f7ecd2", "ffffff")
MORADO = ("2a1f3d", "4a3466", "7f5aa6")
COBRE = ("8c4820", "d8783c", "ffb070")
FONDOS = {"ataque": ("2c1226", "4a1a34", "6a2440"), "mod": ("141c3c", "1e3058", "2c4a7c"),
          "mult": ("33180f", "57301a", "7c4a20")}
PEPITAS = ("a89a8e", "6fc3e8", "f7c64a")
C = 96

CARTAS = {}


def carta(f):
    CARTAS[f.__name__] = f
    return f


# ================================================================ piezas que se repiten
def letra(r, x, y, texto, color, t=8, sombra=None):
    """Con la letra del juego, a bloques de t: en el tamaño pequeño, 8 es un píxel. (x, y): el centro."""
    an = gs.ancho_texto(texto)
    im = Image.new("RGBA", (an + 2, 8))
    gs.texto(im, 0, 0, texto, "k")
    m = np.array(im)[..., 3] > 0
    filas = np.where(m.any(1))[0]
    alto = filas.max() + 1
    x0, y0 = x - an * t / 2, y - alto * t / 2
    x0, y0 = round(x0 / 8) * 8, round(y0 / 8) * 8
    for d, c in (((t * 0.5, t * 0.5), sombra), ((0, 0), color)):
        if c is None:
            continue
        for j, i in zip(*np.where(m)):
            r.tinta(r.caja(x0 + i * t + d[0], y0 + j * t + d[1], t, t), c)


def ficha(r, x, y, t, tonos=SANGRE, a=0.0, muescas=CREMA, plana=1.0):
    r.pieza(r.elipse(x, y, t, t * plana), tonos, 5, (-7, -8), (5, 5))
    aro = r.elipse(x, y, t, t * plana) & ~r.elipse(x, y, t * 0.72, t * 0.72 * plana)
    for i in range(6):
        b = a + math.tau * i / 6
        q = [(x + math.cos(b + d) * t * 1.2, y + math.sin(b + d) * t * 1.2 * plana) for d in (-0.2, 0.2)]
        r.tinta(aro & r.poli((x, y), *q), muescas)
    r.tinta(r.elipse(x, y, t * 0.56, t * 0.56 * plana) & ~r.elipse(x, y, t * 0.44, t * 0.44 * plana), tonos[2])


def monton(r, x, y, n, t=30, tonos=SANGRE, alto=13):
    for i in range(n):
        yy = y - i * alto
        r.pieza(r.elipse(x, yy, t, t * 0.42) | r.caja(x - t, yy, t * 2, alto - 2) | r.elipse(x, yy + alto - 2, t, t * 0.42),
                tonos, 4, (-6, 0), (4, 0))
        for dx in (-0.55, 0.0, 0.55):
            r.tinta(r.caja(x + dx * t - 5, yy + t * 0.42 * math.sqrt(1 - dx * dx) - 1, 10, alto - 3), CREMA)
    r.pieza(r.elipse(x, y - (n - 1) * alto, t, t * 0.42), (tonos[1], tonos[2], BLANCO), 0, None, None)
    r.tinta(r.elipse(x, y - (n - 1) * alto, t * 0.6, t * 0.24), tonos[1])


def moneda(r, x, y, t, signo=None, giro=0.0):
    rx = max(t * abs(math.cos(giro)), 7)
    r.pieza(r.elipse(x, y, rx, t), LATON, 5, (-6, -7), (4, 5))
    if rx > t * 0.45:
        r.tinta(r.elipse(x, y, rx * 0.72, t * 0.72) & ~r.elipse(x, y, rx * 0.58, t * 0.6), "a8642c")
    if signo:
        letra(r, x + 4, y + 4, signo, "a8642c", 8 if t < 50 else 16)


def naipe(r, x, y, an=74, a=0.0, cual="p", figura=None, dorso=False):
    """El palo grande en el centro; con figura, la letra encima y el palo debajo."""
    al = an * 1.4
    r.pieza(r.girada(x, y, an, al, a), GRANA if dorso else PAPEL, 5, (-6, -6), (4, 4))
    if dorso:
        r.tinta(r.girada(x, y, an - 18, al - 18, a), ORO)
        r.tinta(r.girada(x, y, an - 28, al - 28, a), VINO)
        r.palo(x, y, an * 0.24, "d", ORO)
        return
    color = ROJO if cual in "cd" else NEGRO
    if figura is None:
        r.palo(x, y, an * 0.34, cual, color)
        return
    p = gira((x, y - al * 0.2), (x, y), a)
    letra(r, p[0], p[1], figura, color, 8)
    p = gira((x, y + al * 0.22), (x, y), a)
    r.palo(p[0], p[1], an * 0.26, cual, color)


def llama(r, x, y, t, tonos=FUEGO, borde=5):
    m = (r.elipse(x, y - t * 0.35, t * 0.5, t * 0.42)
         | r.poli((x - t * 0.5, y - t * 0.35), (x - t * 0.42, y - t * 1.0), (x - t * 0.16, y - t * 0.74), (x + t * 0.06, y - t * 1.5),
                  (x + t * 0.26, y - t * 0.84), (x + t * 0.46, y - t * 1.06), (x + t * 0.5, y - t * 0.35)))
    r.tinta(r_engorda(r, m, borde), NEGRO)
    r.tinta(m, tonos[0])
    for k, c in ((0.72, tonos[1]), (0.44, tonos[2]), (0.2, BLANCO)):
        r.tinta(r.elipse(x, y - t * 0.26 * k - t * 0.06, t * 0.5 * k, t * 0.4 * k)
                | r.poli((x - t * 0.5 * k, y - t * 0.3 * k - t * 0.06), (x + t * 0.04, y - t * 1.4 * k), (x + t * 0.5 * k, y - t * 0.3 * k - t * 0.06)), c)


def r_engorda(r, m, n):
    return engorda(m, r.px(n))


def estrella(r, x, y, t, puntas, hueco, tonos, borde=5, a=0.0):
    q = []
    for i in range(puntas * 2):
        d = t if i % 2 == 0 else t * hueco
        b = a + math.pi * i / puntas - math.pi / 2
        q.append((x + math.cos(b) * d, y + math.sin(b) * d))
    r.pieza(r.poli(*q), tonos, borde, (-6, -7), (3, 4))


def destello(r, x, y, t, color=BLANCO):
    r.tinta(r.poli((x, y - t), (x + t * 0.25, y - t * 0.25), (x + t, y), (x + t * 0.25, y + t * 0.25), (x, y + t),
                   (x - t * 0.25, y + t * 0.25), (x - t, y), (x - t * 0.25, y - t * 0.25)), color)


def estela(r, x, y, largo, color, g=8, a=math.pi):
    r.linea((x, y), (x + math.cos(a) * largo, y + math.sin(a) * largo), color, g)


def flecha(r, x, y, t, tonos, a=0.0):
    """Hacia arriba con a = 0."""
    q = [(x, y - t), (x + t * 0.8, y - t * 0.1), (x + t * 0.34, y - t * 0.1), (x + t * 0.34, y + t), (x - t * 0.34, y + t),
         (x - t * 0.34, y - t * 0.1), (x - t * 0.8, y - t * 0.1)]
    r.pieza(r.poli(*[gira(p, (x, y), a) for p in q]), tonos, 5, (-5, -5), (3, 3))


def bala_grande(r, x, y, t, a=0.0, punta=COBRE, casquillo=LATON):
    """De pie con a = 0. t: el alto."""
    def en(u, v):
        return gira((x + u * t, y + v * t), (x, y), a)
    curva = [en(-0.22 * math.cos(k), -0.08 - 0.42 * math.sin(k)) for k in [math.pi * i / 10 for i in range(11)]]
    r.pieza(r.poli(*curva), punta, 5, (-6, 0), (5, 0))
    r.pieza(r.poli(en(-0.24, -0.1), en(0.24, -0.1), en(0.24, 0.42), en(-0.24, 0.42)), casquillo, 5, (-8, 0), (6, 0))
    r.pieza(r.poli(en(-0.29, 0.4), en(0.29, 0.4), en(0.29, 0.5), en(-0.29, 0.5)), casquillo, 5, (-6, 0), (4, 0))


def vidrio(r, x, y, t, a, tonos, etiqueta=PAPEL):
    def en(u, v):
        return gira((x + u * t, y + v * t), (x, y), a)
    r.pieza(r.poli(en(-0.1, -0.5), en(0.1, -0.5), en(0.1, -0.2), en(0.25, -0.04), en(0.25, 0.5), en(-0.25, 0.5), en(-0.25, -0.04),
                   en(-0.1, -0.2)), tonos, 5, (-9, -4), (6, 5))
    r.pieza(r.poli(en(-0.13, -0.5), en(0.13, -0.5), en(0.13, -0.4), en(-0.13, -0.4)), LATON, 4, (-4, 0), (3, 0))
    if etiqueta:
        r.tinta(r.poli(en(-0.25, 0.08), en(0.25, 0.08), en(0.25, 0.34), en(-0.25, 0.34)), etiqueta[1])
        r.palo(*en(0, 0.21), t * 0.09, "d", ROJO)


def rueda(r, x, y, t, colores, a=0.0, bola=True):
    r.pieza(r.elipse(x, y, t, t), MADERA, 5, (-7, -8), (5, 5))
    r.tinta(r.elipse(x, y, t * 0.84, t * 0.84), ORO)
    disco = r.elipse(x, y, t * 0.78, t * 0.78)
    r.tinta(disco, NEGRO)
    n = 12
    for i in range(n):
        q = [(x + math.cos(a + math.tau * (i + d) / n) * t * 1.2, y + math.sin(a + math.tau * (i + d) / n) * t * 1.2) for d in (0.0, 1.0)]
        r.tinta(disco & r.poli((x, y), *q), colores[i % 2] if i else VERDE)
    r.pieza(r.elipse(x, y, t * 0.42, t * 0.42), MADERA, 3, (-5, -5), (3, 3))
    r.pieza(r.elipse(x, y, t * 0.16, t * 0.16), LATON, 3, (-2, -2), (2, 2))
    if bola:
        r.pieza(r.elipse(x + math.cos(a - 0.8) * t * 0.6, y + math.sin(a - 0.8) * t * 0.6, t * 0.12, t * 0.12), HUESO, 3, None, None)


def giro(r, x, y, t, color, desde, hasta, g=9):
    pts = [(x + math.cos(desde + (hasta - desde) * i / 14) * t, y + math.sin(desde + (hasta - desde) * i / 14) * t) for i in range(15)]
    r.trazo(pts, color, g)


# ================================================================ ataques
@carta
def bala(r):
    for y, l in ((60, 46), (92, 66), (124, 50)):
        estela(r, 76, y, l, ORO if y == 92 else NARANJA)
    moneda(r, 124, 94, 52, "1")
    destello(r, 156, 48, 18)


@carta
def abanico(r):
    for x, y, a, p in ((52, 108, -0.5, "d"), (140, 108, 0.5, "c")):
        naipe(r, x, y, 66, a, p)
    naipe(r, 96, 88, 72, 0.0, "p")


@carta
def reparto(r):
    for i, (x, y) in enumerate(((44, 146), (92, 100), (140, 54))):
        estela(r, x - 26, y + 26, 40, (VINO, ROJO, NARANJA)[i], 9, math.pi * 0.75)
        naipe(r, x, y, 48, 0.7, "dpc"[i], dorso=i == 0)


@carta
def bola(r):
    giro(r, 38, 156, 36, ORO, -math.pi, -0.1, 7)
    giro(r, 104, 160, 42, ORO, -math.pi * 0.95, -0.5, 7)
    r.pieza(r.elipse(124, 76, 50, 50), HUESO, 5, (-12, -13), None)
    r.tinta(r.elipse(106, 56, 13, 10), BLANCO)
    r.tinta(r.elipse(142, 94, 8, 8), "e4d8c0")


@carta
def dados(r):
    def cinco(p):
        for u, v in ((-0.5, -0.5), (0.5, -0.5), (0, 0), (-0.5, 0.5), (0.5, 0.5)):
            r.tinta(r.elipse(*p(u, v), 7, 7), NEGRO)

    def dos(p):
        for u, v in ((-0.42, -0.42), (0.42, 0.42)):
            r.tinta(r.elipse(*p(u, v), 8, 8), ROJO)
    _cubo(r, 58, 74, 38, -0.2, cinco)
    _cubo(r, 122, 132, 40, 0.18, dos)


@carta
def molotov(r):
    llama(r, 132, 66, 50)
    r.trazo([(116, 58), (126, 44)], CREMA, 14)
    vidrio(r, 82, 114, 138, 0.42, AZUL)


@carta
def rayo(r):
    q = ((112, 10), (52, 104), (90, 104), (70, 182), (144, 80), (102, 80), (134, 10))
    m = r.poli(*q)
    r.tinta(r_engorda(r, m, 18), "6a4a1a")
    r.tinta(r_engorda(r, m, 9), NARANJA)
    r.tinta(m, ORO)
    r.trazo([(118, 22), (74, 92), (106, 92), (84, 152)], BLANCO, 9)
    for x, y in ((30, 50), (160, 130), (164, 36)):
        destello(r, x, y, 14, ORO)


@carta
def cuchilla(r):
    giro(r, 96, 96, 84, CREMA, 0.5, 1.5, 6)
    giro(r, 96, 96, 84, CREMA, 3.6, 4.6, 6)
    r.pieza(r.poli((86, 92), (152, 20), (170, 22), (166, 46), (106, 116)), METAL, 5, (-8, -8), (5, 5))
    r.pieza(r.capsula((88, 104), (40, 156), 17), GRANA, 5, (-6, -8), (4, 5))
    r.pieza(r.girada(96, 104, 46, 14, 0.82), LATON, 5, (-3, -4), (2, 3))
    for x, y in ((74, 120), (54, 142)):
        r.tinta(r.elipse(x, y, 5, 5), ORO)


@carta
def explosion(r):
    estrella(r, C, 90, 88, 11, 0.62, (SANGRE[0], SANGRE[1], NARANJA))
    estrella(r, C, 90, 62, 9, 0.62, (NARANJA, ORO, "ffe9a0"), 0, 0.3)
    r.pieza(r.poli((56, 108), (136, 108), (128, 164), (64, 164)), TINTA, 5, (-9, -6), (6, 0))
    r.pieza(r.caja(48, 98, 96, 17, 6), TINTA, 5, (-5, -5), (3, 4))
    for x, y, t in ((66, 80, 17), (98, 62, 19), (130, 80, 17)):
        moneda(r, x, y, t)
    r.palo(C, 138, 18, "d", ORO)


@carta
def nova(r):
    for i in range(8):
        a = math.tau * i / 8
        x, y = C + math.cos(a) * 68, C + math.sin(a) * 68
        r.linea((C + math.cos(a) * 24, C + math.sin(a) * 24), (x, y), NARANJA, 8)
        moneda(r, x, y, 17)
    estrella(r, C, C, 34, 8, 0.6, (NARANJA, ORO, "ffe9a0"))


@carta
def boomerang(r):
    giro(r, C, C, 72, AZUL[2], -2.4, 2.1, 15)
    r.pieza(r.poli((44, 126), (92, 142), (52, 176)), (AZUL[1], AZUL[2], BLANCO), 5, (-3, -4), (2, 3))
    naipe(r, 96, 88, 62, -0.35, "d")


@carta
def lluvia(r):
    for x, y, t, c in ((48, 54, 24, AZUL), (136, 44, 26, SANGRE), (60, 134, 28, FIELTRO), (138, 128, 32, SANGRE)):
        for dx in (-12, 12):
            estela(r, x + dx, y - t * 0.7, 26, ORO, 6, -math.pi / 2)
        ficha(r, x, y, t, c, 0.3)


@carta
def as_picas(r):
    for i in range(8):
        a = math.tau * i / 8 + 0.2
        r.tinta(r.poli((C, C), (C + math.cos(a) * 140, C + math.sin(a) * 140), (C + math.cos(a + 0.3) * 140, C + math.sin(a + 0.3) * 140)),
                "8f2340", 150)
    r.pieza(r.caja(40, 12, 112, 168, 10), PAPEL, 5, (-7, -7), (5, 5))
    r.palo(98, 104, 52, "p", NEGRO)
    r.tinta(r.elipse(82, 98, 7, 9), "4a3466")
    letra(r, 60, 40, "A", NEGRO, 8)
    r.palo(134, 156, 14, "p", NEGRO)


@carta
def jackpot(r):
    r.pieza(r.caja(12, 38, 168, 116, 16), LATON, 5, (-8, -9), (6, 6))
    r.pieza(r.caja(26, 54, 140, 84, 6), PAPEL, 4, None, (0, -10))
    for i in range(3):
        letra(r, 52 + i * 48, 98, "7", ROJO, 12, VINO)
    for x in (74, 118):
        r.tinta(r.caja(x, 54, 5, 84), NEGRO)
    for i in range(7):
        r.tinta(r.elipse(28 + i * 23, 46, 5, 5), BLANCO if i % 2 else ROJO)
    for x, y in ((24, 20), (168, 20), (96, 172)):
        destello(r, x, y, 18, ORO)


@carta
def billete(r):
    for i, (x, y, a) in enumerate(((58, 134, -0.35), (92, 98, -0.25), (124, 62, -0.15))):
        r.pieza(r.girada(x, y, 104, 56, a), FIELTRO, 5, (-6, -7), (4, 5))
        r.tinta(r.elipse(x, y, 17, 17), CREMA)
        r.tinta(r.elipse(x, y, 10, 10), VERDE)
        for s in (-1, 1):
            r.tinta(r.elipse(*gira((x + s * 38, y), (x, y), a), 6, 6), "6ccf94")
    for y in (30, 48):
        estela(r, 60, y, 34, CREMA, 6)


@carta
def taco(r):
    r.pieza(r.poli((8, 176), (22, 188), (126, 80), (118, 72)), MADERA, 5, (-4, -5), (3, 3))
    r.tinta(r.poli((8, 176), (22, 188), (60, 148), (48, 136)), VINO)
    r.pieza(r.poli((118, 72), (126, 80), (136, 70), (128, 62)), AZUL, 4, None, (2, 2))
    r.pieza(r.elipse(150, 46, 30, 30), HUESO, 5, (-8, -9), None)
    r.tinta(r.elipse(140, 34, 8, 6), BLANCO)
    for a in (0.6, 1.2, -1.9):
        r.linea((150 + math.cos(a) * 40, 46 + math.sin(a) * 40), (150 + math.cos(a) * 56, 46 + math.sin(a) * 56), ORO, 7)


@carta
def bola8(r):
    r.pieza(r.elipse(C, C, 76, 76), ("0c0812", "2a2438", "5c4a80"), 5, (-14, -16), (7, 8))
    r.tinta(r.elipse(C, 92, 40, 40), CREMA)
    letra(r, C + 4, 96, "8", NEGRO, 12)
    r.tinta(r.elipse(58, 50, 14, 9), BLANCO)


@carta
def dardo(r):
    for t, c in ((78, TINTA), (66, PAPEL), (50, SANGRE), (34, PAPEL), (18, SANGRE)):
        r.pieza(r.elipse(82, 108, t, t), c, 4 if t == 78 else 0, (-4, -5) if t > 40 else None, None)
    r.linea((84, 106), (134, 56), NEGRO, 18)
    r.linea((84, 106), (134, 56), METAL[2], 9)
    r.pieza(r.poli((122, 68), (134, 28), (168, 12), (180, 24), (164, 58)), LATON, 5, (-6, -7), (4, 4))
    r.linea((130, 62), (170, 22), "a8642c", 6)


@carta
def ruleta_gira(r):
    rueda(r, C, C, 62, (ROJO, NEGRO), 0.2)
    giro(r, C, C, 82, ORO, -0.9, 0.5, 9)
    giro(r, C, C, 82, ORO, 2.24, 3.64, 9)


@carta
def recortada(r):
    r.pieza(r.poli((10, 128), (46, 92), (78, 98), (70, 122), (42, 134), (28, 160)), MADERA, 5, (-6, -8), (4, 5))
    r.pieza(r.poli((66, 78), (152, 52), (158, 72), (80, 108)), METAL, 5, (-4, -8), (3, 5))
    r.linea((72, 92), (154, 62), "5c5468", 5)
    r.pieza(r.poli((88, 92), (124, 82), (126, 96), (92, 108)), MADERA, 4, (-3, -4), (2, 3))
    r.trazo([(70, 118), (78, 132), (92, 126), (90, 108)], NEGRO, 6)
    estrella(r, 168, 56, 24, 7, 0.5, (NARANJA, ORO, BLANCO), 4)
    for x, y in ((176, 92), (150, 100), (180, 20)):
        r.tinta(r.elipse(x, y, 6, 6), ORO)


@carta
def tommy(r):
    r.pieza(r.poli((6, 96), (46, 84), (50, 102), (18, 130)), MADERA, 5, (-5, -6), (3, 4))
    r.pieza(r.caja(42, 72, 84, 30, 4), METAL, 5, (-6, -9), (4, 5))
    r.pieza(r.caja(122, 78, 52, 13), METAL, 5, (0, -5), (0, 3))
    r.pieza(r.caja(166, 72, 14, 25, 3), TINTA, 4, None, (2, 2))
    r.pieza(r.poli((52, 102), (72, 102), (66, 140), (48, 138)), MADERA, 5, (-4, -4), (3, 3))
    r.pieza(r.poli((132, 92), (148, 92), (146, 122), (130, 122)), MADERA, 5, (-4, -4), (3, 3))
    r.pieza(r.elipse(100, 126, 31, 31), METAL, 5, (-7, -8), (5, 5))
    r.tinta(r.elipse(100, 126, 17, 17), "5c5468")
    r.tinta(r.elipse(100, 126, 6, 6), CREMA)
    for x in (88, 118, 148):
        r.pieza(r.capsula((x, 40), (x + 14, 40), 5), LATON, 3, None, None)


@carta
def ruleta_rusa(r):
    for i in range(6):
        b = math.tau * (i + 0.5) / 6 - math.pi / 2
        r.pieza(r.elipse(C + math.cos(b) * 40, C + math.sin(b) * 40, 45, 45), METAL, 5, None, None)
    r.pieza(r.elipse(C, C, 74, 74), METAL, 0, (-10, -12), (8, 9))
    for i in range(6):
        a = math.tau * i / 6 - math.pi / 2
        x, y = C + math.cos(a) * 47, C + math.sin(a) * 47
        if i == 1:
            r.pieza(r.elipse(x, y, 19, 19), LATON, 5, (-4, -5), (3, 3))
            r.tinta(r.elipse(x, y, 8, 8), ROJO)
        else:
            r.tinta(r.elipse(x, y, 16, 16), NEGRO)
    r.pieza(r.elipse(C, C, 13, 13), LATON, 4, None, (3, 3))


@carta
def dinamita(r):
    for x in (62, 98, 134):
        r.pieza(r.caja(x - 19, 66, 38, 112, 6), SANGRE, 5, (-9, 0), (6, 0))
        r.tinta(r.elipse(x, 68, 13, 5), "ff9a8a")
    r.pieza(r.caja(36, 104, 124, 32, 3), PAPEL, 5, (0, -6), (0, 4))
    letra(r, 100, 120, "TNT", ROJO, 8)
    r.trazo([(98, 66), (102, 44), (122, 34), (140, 38)], CREMA, 8)
    estrella(r, 150, 32, 27, 7, 0.45, (NARANJA, ORO, BLANCO), 4)


@carta
def laser(r):
    r.linea((92, 82), (184, 178), VINO, 34)
    r.linea((92, 82), (184, 178), ROJO, 20)
    r.linea((92, 82), (184, 178), BLANCO, 7)
    r.pieza(r.caja(16, 8, 28, 30, 4), METAL, 5, (-4, -5), (3, 3))
    r.linea((32, 36), (44, 52), METAL[1], 14)
    r.pieza(r.girada(68, 60, 92, 48, 0.8), METAL, 5, (-7, -9), (5, 6))
    r.pieza(r.elipse(94, 86, 22, 22), TINTA, 4, None, (3, 3))
    r.tinta(r.elipse(94, 86, 12, 12), ROJO)
    r.tinta(r.elipse(90, 82, 5, 5), BLANCO)


@carta
def corcho(r):
    vidrio(r, 62, 126, 128, 0.62, FIELTRO)
    for x, y, t in ((104, 66, 13), (122, 82, 9), (116, 44, 10), (136, 60, 12), (92, 48, 8), (148, 84, 7)):
        r.tinta(r.elipse(x, y, t + 3, t + 3), AZUL[1])
        r.tinta(r.elipse(x, y, t, t), BLANCO)
    r.pieza(r.girada(156, 28, 28, 36, 0.8), MADERA, 5, (-5, -6), (4, 4))
    r.pieza(r.elipse(164, 20, 17, 13), MADERA, 4, (-4, -5), (3, 3))


@carta
def mina(r):
    for i in range(8):
        a = math.tau * i / 8
        r.linea((C + math.cos(a) * 50, 110 + math.sin(a) * 44), (C + math.cos(a) * 82, 110 + math.sin(a) * 68), NEGRO, 20)
        r.linea((C + math.cos(a) * 50, 110 + math.sin(a) * 44), (C + math.cos(a) * 78, 110 + math.sin(a) * 65), METAL[1], 10)
    ficha(r, C, 110, 60, GRANA, 0.2, CREMA, 0.84)
    r.pieza(r.elipse(C, 100, 22, 20), SANGRE, 5, (-6, -7), (5, 5))
    r.tinta(r.elipse(90, 92, 6, 5), BLANCO)
    for a in (-2.4, -1.57, -0.74):
        r.linea((C + math.cos(a) * 34, 92 + math.sin(a) * 34), (C + math.cos(a) * 60, 92 + math.sin(a) * 60), ORO, 8)


@carta
def botella(r):
    # Cogida por el cuello, con la boca de cristales hacia arriba
    giro(r, 96, 150, 128, CREMA, -2.25, -1.75, 8)
    giro(r, 96, 150, 128, CREMA, -1.35, -0.85, 8)
    r.pieza(r.poli((82, 184), (110, 184), (110, 146), (144, 120), (148, 52), (130, 82), (116, 34), (98, 78), (78, 40), (64, 82), (44, 56),
                   (48, 120), (82, 146)), ("1c5a4a", "2e8b6b", "9ff0c0"), 5, (-10, -5), (6, 5))
    r.pieza(r.poli((50, 104), (142, 104), (140, 124), (114, 138), (78, 138), (52, 124)), PAPEL, 0, (-6, -4), None)
    r.palo(96, 121, 13, "d", ROJO)
    r.pieza(r.caja(74, 174, 44, 14, 4), LATON, 5, (-5, 0), (3, 0))
    for x, y in ((28, 34), (164, 30), (172, 78)):
        r.pieza(r.poli((x, y - 14), (x + 12, y + 8), (x - 10, y + 10)), ("1c5a4a", "2e8b6b", "9ff0c0"), 4, None, (3, 3))


# ================================================================ modificadores
@carta
def ciega_peq(r):
    ficha(r, C, C, 70, AZUL, 0.25)
    letra(r, C + 4, C, "2", BLANCO, 16, AZUL[0])


@carta
def ciega_grande(r):
    ficha(r, 116, 112, 52, GRANA, 0.6)
    ficha(r, 82, 84, 66, SANGRE, 0.25)
    letra(r, 84, 84, "5", BLANCO, 16, VINO)


@carta
def afilar(r):
    monton(r, 48, 160, 3, 34, AZUL)
    monton(r, 144, 160, 4, 34, FIELTRO)
    monton(r, 96, 168, 8, 38, SANGRE)
    destello(r, 150, 44, 20, ORO)
    destello(r, 40, 74, 14, ORO)


@carta
def subir(r):
    ficha(r, 80, 122, 58, FIELTRO, 0.3)
    flecha(r, 128, 74, 64, LATON)


@carta
def doble(r):
    ficha(r, 62, 66, 46, AZUL, 0.2)
    ficha(r, 124, 122, 52, SANGRE, 0.5)
    for m in (r.caja(136, 14, 16, 54), r.caja(117, 33, 54, 16)):
        r.tinta(r_engorda(r, m, 5), NEGRO)
    for m in (r.caja(136, 14, 16, 54), r.caja(117, 33, 54, 16)):
        r.tinta(m, BLANCO)


@carta
def perforar(r):
    naipe(r, 112, 96, 84, 0.12, "p", dorso=True)
    r.linea((8, 118), (92, 100), NEGRO, 22)
    r.linea((8, 118), (92, 100), LATON[1], 11)
    r.linea((130, 92), (160, 85), NEGRO, 22)
    r.linea((130, 92), (160, 85), LATON[1], 11)
    r.pieza(r.poli((154, 60), (190, 78), (162, 110)), METAL, 5, (-5, -6), (3, 4))
    r.pieza(r.poli((4, 98), (28, 112), (34, 134), (4, 142), (14, 120)), SANGRE, 4, (-3, -4), (2, 3))


@carta
def quemar(r):
    llama(r, 48, 128, 64)
    llama(r, 146, 128, 60)
    llama(r, 96, 132, 92)
    r.pieza(r.poli((22, 122), (170, 122), (188, 164), (4, 164)), FIELTRO, 5, (0, -9), (0, 5))
    r.pieza(r.caja(4, 162, 184, 14, 4), MADERA, 5, (0, -5), (0, 3))


@carta
def rebote(r):
    r.pieza(r.caja(4, 150, 184, 26, 4), FIELTRO, 5, (0, -8), (0, 5))
    r.trazo([(34, 62), (92, 138), (142, 66)], CREMA, 6)
    for x, y, t, c in ((34, 58, 26, LATON), (92, 128, 21, HUESO), (146, 58, 32, SANGRE)):
        r.pieza(r.elipse(x, y, t, t), c, 5, (-7, -8), None)
        r.tinta(r.elipse(x - t * 0.35, y - t * 0.4, t * 0.26, t * 0.2), BLANCO)


@carta
def hielo(r):
    for i in range(3):
        a = math.pi * i / 3 + math.pi / 6
        for c, g in ((NEGRO, 26), (AZUL[2], 15)):
            r.linea((C - math.cos(a) * 80, C - math.sin(a) * 80), (C + math.cos(a) * 80, C + math.sin(a) * 80), c, g)
    for i in range(6):
        a = math.pi * i / 3 + math.pi / 6
        p = (C + math.cos(a) * 50, C + math.sin(a) * 50)
        for s in (-0.75, 0.75):
            r.linea(p, (p[0] + math.cos(a + s) * 28, p[1] + math.sin(a + s) * 28), AZUL[2], 10)
    estrella(r, C, C, 34, 6, 0.75, (AZUL[1], AZUL[2], BLANCO), 5)
    r.tinta(r.elipse(C, C, 12, 12), BLANCO)


@carta
def marcada(r):
    naipe(r, C, C, 108, -0.12, "d")
    r.pieza(r.poli((132, 14), (160, 42), (126, 48)), ("a89a8e", "c8b498", CREMA), 4, None, None)
    for c, g in ((NEGRO, 18), (AZUL[2], 9)):
        giro(r, 98, 98, 44, c, 0, math.tau, g)
    r.linea((132, 134), (160, 164), NEGRO, 26)
    r.linea((132, 134), (158, 162), MADERA[1], 14)


@carta
def ficha_oro(r):
    for i in range(10):
        a = math.tau * i / 10
        r.tinta(r.poli((C, C), (C + math.cos(a) * 130, C + math.sin(a) * 130), (C + math.cos(a + 0.3) * 130, C + math.sin(a + 0.3) * 130)), "2e6fb0", 110)
    ficha(r, C, C, 66, LATON, 0.25)
    r.palo(C, C, 26, "d", "a8642c")
    destello(r, 142, 44, 22)


@carta
def resto(r):
    monton(r, 46, 162, 5, 34, SANGRE)
    monton(r, 146, 162, 6, 34, FIELTRO)
    monton(r, 96, 170, 9, 40, LATON)
    destello(r, 96, 32, 20)


@carta
def comodin(r):
    for x, y, c in ((26, 60, SANGRE), (166, 60, AZUL)):
        s = 1 if x > C else -1
        r.pieza(r.poli((C, 24), (C + s * 46, 22), (C + s * 80, 72), (C + s * 52, 58), (C + s * 34, 92), (C, 92)), c, 5, (-6, -7), (4, 5))
        moneda(r, C + s * 78, 78, 11)
    r.pieza(r.poli((68, 82), (78, 26), (C, 6), (114, 26), (124, 82)), LATON, 5, (-7, 0), (5, 4))
    moneda(r, C, 12, 11)
    r.pieza(r.elipse(C, 116, 50, 52), PAPEL, 5, (-9, -10), (6, 6))
    for s in (-1, 1):
        r.tinta(r.poli((C + s * 20, 86), (C + s * 30, 104), (C + s * 20, 122), (C + s * 10, 104)), AZUL[1])
        r.tinta(r.elipse(C + s * 20, 104, 6, 8), NEGRO)
        r.tinta(r.elipse(C + s * 34, 124, 9, 7), ROSA[1])
    r.boca(r.poli((66, 130), (126, 130), (112, 152), (80, 152)), 5, 8, abajo=False, picos=False)
    r.pieza(r.elipse(C, 120, 10, 10), SANGRE, 3, (-2, -2), (2, 2))


@carta
def tapete(r):
    r.pieza(r.elipse(C, 104, 88, 60), MADERA, 5, (-8, -10), (5, 6))
    r.pieza(r.elipse(C, 100, 74, 47), FIELTRO, 4, None, (0, 5))
    r.tinta(r.elipse(C, 100, 58, 35) & ~r.elipse(C, 100, 53, 31), "6ccf94")
    naipe(r, 76, 96, 30, -0.2, "c")
    naipe(r, 112, 98, 30, 0.2, "p")
    ficha(r, 146, 116, 13, SANGRE, 0, CREMA, 0.7)
    ficha(r, 48, 122, 13, AZUL, 0, CREMA, 0.7)


@carta
def alfombra(r):
    r.pieza(r.poli((64, 20), (128, 20), (180, 178), (12, 178)), SANGRE, 5, None, None)
    for i in range(4):
        y = 40 + i * i * 9 + i * 14
        k = (y - 20) / 158
        r.tinta(r.caja(64 - 52 * k, y, 64 + 104 * k, 7), VINO)
    r.tinta(r.poli((64, 20), (72, 20), (30, 178), (12, 178)), ORO)
    r.tinta(r.poli((120, 20), (128, 20), (180, 178), (162, 178)), ORO)
    r.trazo([(26, 74), (6, 100), (0, 120)], GRANA[2], 12)
    r.trazo([(166, 74), (186, 100), (192, 120)], GRANA[2], 12)
    for x in (28, 164):
        r.pieza(r.caja(x - 7, 62, 14, 84, 3), LATON, 5, (-4, 0), (3, 0))
        r.pieza(r.elipse(x, 56, 13, 13), LATON, 5, (-3, -4), (3, 3))
        r.pieza(r.caja(x - 17, 140, 34, 12, 4), LATON, 5, (-4, 0), (3, 0))


@carta
def cortar(r):
    for i in range(4):
        naipe(r, 66 + i * 3, 124 - i * 7, 76, -0.16, "p", dorso=True)
    for i in range(3):
        naipe(r, 124 + i * 3, 74 - i * 7, 76, 0.2, "c", dorso=i < 2)


@carta
def sobre(r):
    for i, x in enumerate((60, 96, 132)):
        r.pieza(r.girada(x, 62 - (i == 1) * 10, 44, 84, (i - 1) * 0.12), FIELTRO, 5, (-5, -5), (4, 4))
        r.tinta(r.elipse(x, 52 - (i == 1) * 10, 11, 11), "6ccf94")
    r.pieza(r.caja(16, 76, 160, 98, 5), PAPEL, 5, (-8, -9), (5, 5))
    r.trazo([(18, 172), (78, 122), (114, 122), (174, 172)], "c8b498", 6)
    r.trazo([(18, 80), (96, 140), (174, 80)], "a89a8e", 8)
    r.pieza(r.elipse(96, 136, 19, 19), SANGRE, 5, (-5, -5), (4, 4))
    r.palo(96, 136, 10, "d", ORO)


@carta
def mano(r):
    llama(r, 60, 98, 60)
    llama(r, 132, 98, 60)
    llama(r, 96, 84, 62)
    r.mano(98, 128, -math.pi / 2, 1.75, HUESO, 1.0, -1)
    r.pieza(r.caja(64, 160, 68, 40, 3), AZUL, 5, (-7, 0), (5, 0))


@carta
def trucada(r):
    giro(r, 60, 142, 64, AZUL[2], -math.pi * 0.95, -0.95, 9)
    r.tinta(r.elipse(148, 146, 34, 34) & ~r.elipse(148, 146, 25, 25), ROJO)
    for d in ((0, 1), (1, 0)):
        r.linea((148 - d[0] * 42, 146 - d[1] * 42), (148 + d[0] * 42, 146 + d[1] * 42), ROJO, 7)
    bala_grande(r, 110, 70, 100, 2.3)


@carta
def empujon(r):
    for y, l in ((66, 30), (98, 44), (130, 30)):
        estela(r, 46, y, l, CREMA, 9)
    r.pieza(r.caja(50, 72, 38, 60, 6), PAPEL, 5, (-6, -7), (4, 5))
    r.pieza(r.elipse(126, 96, 50, 46) | r.caja(86, 62, 50, 70, 8), SANGRE, 5, (-10, -12), (6, 7))
    r.pieza(r.capsula((102, 68), (134, 60), 17), SANGRE, 5, (-5, -6), (4, 5))
    r.tinta(r.elipse(150, 78, 10, 7), "ffb0a8")


@carta
def metralla(r):
    estrella(r, 78, C, 58, 9, 0.6, (SANGRE[1], NARANJA, ORO))
    r.tinta(r.elipse(78, C, 22, 22), "ffe9a0")
    for a, d in ((-0.75, 82), (0.0, 88), (0.75, 82), (-2.2, 66), (2.2, 66)):
        x, y = 84 + math.cos(a) * d, C + math.sin(a) * d
        r.linea((x - math.cos(a) * 30, y - math.sin(a) * 30), (x, y), ORO, 7)
        q = [gira((x + u, y + v), (x, y), a) for u, v in ((22, 0), (-6, -15), (-12, 4), (-2, 14))]
        r.pieza(r.poli(*q), METAL, 5, (-4, -5), (3, 3))


@carta
def calibre(r):
    bala_grande(r, 96, 98, 164)
    r.tinta(r.caja(60, 104, 72, 7), "a8642c")
    destello(r, 150, 44, 20)


# ================================================================ multiplicadores
@carta
def propina(r):
    for x, y, t in ((70, 92, 25), (122, 92, 25), (96, 62, 27)):
        moneda(r, x, y, t)
    r.pieza(r.elipse(C, 128, 82, 27), METAL, 5, (-8, -7), (5, 5))
    r.tinta(r.elipse(C, 122, 62, 16), "5c5468")
    for x, y, t in ((66, 110, 21), (126, 110, 21), (96, 114, 23)):
        moneda(r, x, y, t)
    r.pieza(r.poli((18, 128), (174, 128), (142, 156), (50, 156)) & ~r.elipse(C, 124, 82, 24), METAL, 5, (-7, -6), (5, 4))


@carta
def eco(r):
    for i, c in enumerate(("7c4a20", "a8642c", ORO)):
        t = 88 - i * 20
        giro(r, 76, C, t, c, -0.85, 0.85, 10)
    ficha(r, 66, C, 48, SANGRE, 0.3)


@carta
def doble_nada(r):
    r.pieza(r.elipse(C, C, 78, 78), LATON, 5, (-9, -10), (6, 7))
    r.tinta(r.elipse(C, C, 60, 60), "a8642c")
    r.tinta(r.elipse(C, C, 54, 54), ORO)
    oscuro = r.poli((150, 4), (192, 4), (192, 192), (42, 192))
    r.tinta(r.elipse(C, C, 78, 78) & oscuro, "1c1628", 215)
    r.linea((150, 14), (46, 184), NEGRO, 8)
    letra(r, 66, 74, "X2", VINO, 8)
    letra(r, 124, 124, "0", CREMA, 12)


def _mano_de(r, lista, an=58, y=100, abre=0.24, paso=26):
    n = len(lista)
    for i, (p, fig) in enumerate(lista):
        d = i - (n - 1) / 2
        naipe(r, C + d * paso, y + d * d * 5, an, d * abre, p, fig)


@carta
def pareja(r):
    naipe(r, 62, 100, 76, -0.14, "c", "K")
    naipe(r, 130, 96, 76, 0.14, "p", "K")


@carta
def trio(r):
    _mano_de(r, (("c", "J"), ("p", "J"), ("d", "J")), 66, 98, 0.24, 44)


@carta
def poker(r):
    _mano_de(r, (("p", None), ("c", None), ("t", None), ("d", None)), 58, 92, 0.24, 35)
    letra(r, C, 164, "AAAA", ORO, 8, NEGRO)


@carta
def full(r):
    for i, x in enumerate((38, 80, 122)):
        naipe(r, x + 8, 62, 54, (i - 1) * 0.08, "c")
    for i, x in enumerate((70, 122)):
        naipe(r, x, 134, 60, (i - 0.5) * 0.14, "p")


@carta
def color(r):
    _mano_de(r, (("d", None),) * 5, 52, 96, 0.26, 28)
    r.pieza(r.poli((52, 158), (140, 158), (128, 184), (64, 184)), LATON, 5, (-5, -5), (3, 4))


@carta
def escalera(r):
    for i in range(5):
        x, y = 30 + i * 33, 134 - i * 21
        naipe(r, x, y, 42, 0.0, "pcpdp"[i])
    flecha(r, 44, 50, 34, LATON, 1.0)


@carta
def cara_cruz(r):
    moneda(r, 66, 84, 54)
    r.tinta(r.elipse(66, 84, 34, 34), ORO)
    for x in (54, 78):
        r.tinta(r.elipse(x, 78, 5, 8), "7c3a14")
    r.trazo([(46, 94), (58, 104), (74, 104), (86, 94)], "7c3a14", 7)
    r.pieza(r.elipse(130, 122, 50, 50), METAL, 5, (-7, -8), (5, 6))
    r.tinta(r.elipse(130, 122, 35, 35), "c8bcb4")
    for s in (-1, 1):
        r.linea((114, 122 - s * 17), (146, 122 + s * 17), VINO, 11)


@carta
def all_in(r):
    for x, y, c in ((96, 56, SANGRE), (62, 78, AZUL), (130, 78, FIELTRO), (96, 86, LATON), (44, 108, SANGRE), (78, 112, FIELTRO),
                    (114, 112, AZUL), (148, 108, SANGRE), (96, 132, SANGRE)):
        ficha(r, x, y, 25, c, x * 0.1, CREMA, 0.7)
    for s in (-1, 1):
        x = C + s * 74
        r.pieza(r.capsula((x + s * 14, 192), (x, 150), 21), MORADO, 5, (-6, 0), (5, 0))
        r.pieza(r.capsula((x, 140), (C + s * 48, 124), 17), PIEL, 5, (-4, -6), (3, 4))
        for i in range(3):
            r.pieza(r.capsula((C + s * (56 - i * 4), 116 + i * 13), (C + s * (36 - i * 3), 112 + i * 14), 7), PIEL, 3, None, (2, 2))


@carta
def racha(r):
    llama(r, 40, 150, 70)
    llama(r, 152, 150, 74)
    llama(r, 96, 136, 88)
    puntos = [(50, 74), (44, 112), (60, 150), (96, 168), (132, 150), (148, 112), (142, 74)]
    r.trazo(puntos, NEGRO, 44)
    r.trazo(puntos, "a89a8e", 32)
    r.trazo([(p[0] - 5, p[1]) for p in puntos[:4]], BLANCO, 9)
    for x, y in ((49, 88), (48, 120), (70, 156), (122, 156), (144, 120), (143, 88)):
        r.tinta(r.elipse(x, y, 5, 5), NEGRO)


@carta
def hucha(r):
    for x in (66, 86, 116, 136):
        r.pieza(r.caja(x - 9, 136, 20, 32, 4), ROSA, 5, (-5, 0), (3, 0))
    r.trazo([(158, 96), (176, 88), (170, 74), (182, 68)], ROSA[1], 9)
    r.pieza(r.elipse(98, 110, 66, 46), ROSA, 5, (-10, -12), (7, 8))
    r.pieza(r.poli((58, 76), (66, 46), (90, 66)), ROSA, 5, (-4, -4), (3, 3))
    r.pieza(r.elipse(32, 112, 16, 19), ROSA, 5, (-4, -5), (3, 4))
    for y in (106, 118):
        r.tinta(r.elipse(30, y, 4, 4), GRANA[0])
    r.tinta(r.elipse(62, 98, 7, 8), NEGRO)
    r.tinta(r.elipse(60, 95, 3, 3), BLANCO)
    r.tinta(r.caja(92, 66, 38, 8, 3), NEGRO)
    moneda(r, 112, 38, 27)


@carta
def mano_muerta(r):
    naipe(r, 40, 118, 56, -0.45, "p")
    naipe(r, 152, 118, 56, 0.45, "t")
    r.pieza(r.elipse(C, 78, 56, 54), HUESO, 5, (-9, -10), (6, 7))
    r.pieza(r.caja(66, 114, 60, 40, 9), HUESO, 5, (-6, -7), (4, 0))
    r.tinta(r.elipse(C, 100, 44, 30), HUESO[1])
    for s in (-1, 1):
        r.tinta(r.elipse(C + s * 23, 82, 16, 18), NEGRO)
        r.tinta(r.elipse(C + s * 23, 84, 6, 6), ROJO)
    r.tinta(r.poli((C, 100), (C + 9, 118), (C - 9, 118)), NEGRO)
    for x in (80, 96, 112):
        r.tinta(r.caja(x - 3, 130, 6, 24), NEGRO)


@carta
def solitario(r):
    r.tinta(r.poli((80, 30), (112, 30), (176, 176), (16, 176)), "a8642c", 150)
    r.tinta(r.elipse(C, 172, 80, 18), "c88a3c")
    r.linea((C, 0), (C, 14), NEGRO, 8)
    r.pieza(r.poli((78, 10), (114, 10), (134, 36), (58, 36)), FIELTRO, 5, (-6, -5), (4, 4))
    r.tinta(r.elipse(C, 38, 14, 8), "ffe9a0")
    naipe(r, C, 112, 76, 0.0, "p")


@carta
def doble_pareja(r):
    for x, y, a, p in ((44, 62, -0.12, "c"), (84, 58, 0.1, "c"), (108, 132, -0.12, "p"), (148, 128, 0.1, "p")):
        naipe(r, x, y, 58, a, p)


@carta
def carta_alta(r):
    naipe(r, C, 116, 92, 0.0, "p", "K")
    r.pieza(r.poli((52, 60), (44, 14), (72, 34), (96, 6), (120, 34), (148, 14), (140, 60)), LATON, 5, (-6, -7), (4, 5))
    for x, c in ((70, ROJO), (96, AZUL[2]), (122, ROJO)):
        r.tinta(r.elipse(x, 48, 6, 6), c)


@carta
def siete(r):
    for i in range(4):
        a = math.tau * i / 4 + math.pi / 4
        r.pieza(r.elipse(C + math.cos(a) * 46, C + math.sin(a) * 46, 38, 38), FIELTRO, 5, (-7, -8), (5, 6))
    r.tinta(r.elipse(C, C, 44, 44), FIELTRO[1])
    letra(r, C + 4, C, "7", ORO, 24, NEGRO)
    destello(r, 164, 28, 18)


@carta
def tres_ataques(r):
    for x, y in ((46, 104), (96, 92), (146, 104)):
        bala_grande(r, x, y, 116)
    for i in range(3):
        r.tinta(r.elipse(46 + i * 50, 176, 8, 8), ORO)


@carta
def bancarrota(r):
    r.pieza(r.poli((14, 64), (178, 64), (170, 172), (22, 172)), MADERA, 5, (-9, -10), (6, 7))
    r.pieza(r.poli((24, 46), (168, 46), (178, 78), (14, 78)), MADERA, 5, (-6, -7), (4, 5))
    r.tinta(r.poli((34, 60), (158, 60), (150, 76), (42, 76)), NEGRO)
    r.trazo([(28, 158), (164, 158)], "b0784c", 5)
    letra(r, 100, 124, "0", CREMA, 16, MADERA[0])
    for s in (-1, 1):  # la polilla que sale volando
        r.pieza(r.poli((124, 32), (124 + s * 26, 12), (124 + s * 28, 34), (124 + s * 10, 44)), METAL, 4, (-3, -3), (2, 2))
    r.linea((124, 24), (124, 46), NEGRO, 9)
    for x, y in ((106, 60), (92, 48)):
        r.tinta(r.elipse(x, y, 4, 4), CREMA)


@carta
def mesa_llena(r):
    r.pieza(r.elipse(C, C, 84, 78), MADERA, 5, (-8, -9), (5, 6))
    r.pieza(r.elipse(C, C, 70, 64), FIELTRO, 4, None, (0, 5))
    for i in range(6):
        a = math.tau * i / 6 - math.pi / 2
        naipe(r, C + math.cos(a) * 46, C + math.sin(a) * 42, 25, a + math.pi / 2, "pdtcpd"[i])
    ficha(r, C, C, 18, SANGRE)


@carta
def rojo_negro(r):
    r.pieza(r.poli((C, 8), (180, C), (C, 184), (12, C)), LATON, 5, (-6, -7), (5, 5))
    m = r.poli((C, 28), (162, C), (C, 164), (30, C))
    r.tinta(m, ROJO)
    r.tinta(m & r.caja(C, 0, 100, 192), "1c1628")
    r.palo(62, C, 24, "c", CREMA)
    r.palo(130, C, 24, "p", CREMA)


@carta
def casa(r):
    r.tinta(r.elipse(C, 96, 88, 78), "7c4a20", 150)
    r.pieza(r.caja(30, 74, 132, 98), GRANA, 5, (-9, 0), (6, 0))
    r.pieza(r.poli((16, 78), (C, 22), (176, 78)), LATON, 5, (-7, -8), (5, 6))
    r.palo(C, 58, 14, "d", ROJO)
    for x in (44, 72, 120, 148):
        r.pieza(r.caja(x - 7, 84, 14, 80), PAPEL, 4, (-4, 0), (3, 0))
    r.pieza(r.caja(82, 108, 28, 60, 10), TINTA, 4, None, None)
    r.tinta(r.caja(88, 118, 16, 50, 6), ORO)
    r.pieza(r.caja(18, 164, 156, 14, 2), PAPEL, 5, (0, -5), (0, 3))
    for x in (40, 62, 130, 152):
        r.tinta(r.elipse(x, 72, 5, 5), BLANCO)


@carta
def fiebre(r):
    llama(r, 60, 178, 86)
    llama(r, 134, 178, 78)
    r.pieza(r.capsula((C, 28), (C, 132), 20) | r.elipse(C, 146, 34, 34), PAPEL, 5, (-7, 0), (5, 0))
    r.tinta(r.elipse(C, 146, 24, 24) | r.capsula((C, 44), (C, 140), 9), ROJO)
    r.tinta(r.elipse(86, 138, 7, 6), "ffb0a8")
    for i in range(5):
        r.tinta(r.caja(122, 34 + i * 18, 16 if i % 2 else 26, 6), CREMA)


@carta
def pelos(r):
    r.pieza(r.elipse(92, 158, 82, 18), MORADO, 5, (-7, -6), (5, 5))
    r.pieza(r.poli((46, 154), (40, 92), (64, 82), (92, 92), (120, 82), (144, 92), (138, 154)), MORADO, 5, (-12, 0), (8, 6))
    r.pieza(r.poli((44, 128), (140, 128), (139, 150), (46, 150)), SANGRE, 0, (-7, 0), (5, 0))
    for y, l in ((30, 40), (48, 74), (66, 48)):
        estela(r, 88, y, l, ORO, 8)
    bala_grande(r, 134, 48, 88, math.pi / 2)
    for x, y in ((74, 78), (98, 84), (116, 74)):
        r.linea((x, y), (x - 8, y - 11), CREMA, 6)


@carta
def ordago(r):
    estrella(r, C, C, 90, 12, 0.66, (SANGRE[0], SANGRE[1], NARANJA))
    estrella(r, C, C, 66, 10, 0.7, (NARANJA, ORO, "ffe9a0"), 0, 0.2)
    r.pieza(r.poli((80, 38), (112, 38), (106, 114), (86, 114)), PAPEL, 6, (-6, 0), (4, 0))
    r.pieza(r.elipse(C, 138, 15, 15), PAPEL, 6, (-4, -5), (3, 3))


# ================================================================ las robadas a los jefes
@carta
def jefe_pez(r):
    r.pieza(r.poli((120, 96), (182, 48), (168, 98), (184, 146)), SANGRE, 5, (-7, -8), (5, 6))
    r.pieza(r.poli((66, 60), (92, 22), (128, 64)), SANGRE, 5, (-5, -6), (4, 5))
    r.pieza(r.elipse(78, 98, 68, 48), SANGRE, 5, (-10, -12), (6, 8))
    for x, y in ((84, 82), (108, 82), (72, 104), (96, 104), (120, 104), (84, 126), (108, 126)):
        giro(r, x, y, 11, NARANJA, -1.3, 1.3, 6)
    r.pieza(r.elipse(40, 86, 15, 15), PAPEL, 4, None, None)
    r.tinta(r.elipse(37, 87, 7, 8), NEGRO)
    r.trazo([(14, 112), (30, 118), (44, 112)], NEGRO, 7)


@carta
def jefe_tragaperras(r):
    r.pieza(r.caja(20, 132, 116, 44, 8), LATON, 5, (-7, -9), (5, 6))
    r.pieza(r.elipse(78, 134, 34, 14), TINTA, 4, None, None)
    r.linea((78, 136), (138, 52), NEGRO, 32)
    r.linea((78, 136), (138, 52), METAL[1], 21)
    r.linea((72, 132), (132, 48), METAL[2], 7)
    r.pieza(r.elipse(142, 44, 32, 32), SANGRE, 5, (-8, -9), (6, 7))
    r.tinta(r.elipse(132, 32, 9, 7), BLANCO)
    for a in (3.4, 4.2, 5.0):
        r.linea((142 + math.cos(a) * 42, 44 + math.sin(a) * 42), (142 + math.cos(a) * 60, 44 + math.sin(a) * 60), ORO, 7)


@carta
def jefe_ruleta(r):
    rueda(r, C, C, 82, (VERDE, "1c1628"), 0.5)
    for i in range(4):
        a = math.tau * i / 4 + 0.4
        r.linea((C, C), (C + math.cos(a) * 32, C + math.sin(a) * 32), ORO, 9)
    r.pieza(r.elipse(C, C, 13, 13), LATON, 4, (-3, -3), (3, 3))


@carta
def jefe_baccarat(r):
    for a in (-0.35, 0.35):
        q = []
        for i in range(17):
            b = math.tau * i / 16
            q.append(gira((C + math.sin(b) * (30 + 12 * math.cos(b)), 100 - math.cos(b) * 82), (C, 176), a))
        r.pieza(r.poli(*q), ("2e6fb0", "6fc3e8", "c8f0ff"), 5, (-7, -8), (5, 6))
        for u, v in ((-16, 34), (0, 24), (16, 34)):
            r.linea((C, 172), gira((C + u, v + 10), (C, 176), a), "2e6fb0", 5)
        r.linea(gira((C - 28, 76), (C, 176), a), gira((C + 28, 76), (C, 176), a), "2e6fb0", 5)
    r.pieza(r.elipse(C, 172, 15, 12), TINTA, 4, None, (3, 3))


@carta
def jefe_blackjack(r):
    naipe(r, 62, 86, 78, -0.16, "p", "A")
    naipe(r, 130, 82, 78, 0.16, "c", "K")
    r.pieza(r.caja(56, 136, 80, 46, 9), LATON, 5, (-6, -7), (4, 5))
    letra(r, 100, 160, "21", VINO, 8)


@carta
def jefe_dados(r):
    def seis(p):
        for u in (-0.45, 0.45):
            for v in (-0.55, 0, 0.55):
                r.tinta(r.elipse(*p(u, v), 6, 6), CREMA)

    def uno(p):
        r.tinta(r.elipse(*p(0, 0), 10, 10), CREMA)
    _cubo(r, 92, 52, 32, 0.0, uno, SANGRE)
    _cubo(r, 48, 132, 36, -0.12, seis, SANGRE)
    _cubo(r, 132, 134, 36, 0.12, seis, SANGRE)


@carta
def jefe_revolver(r):
    llama(r, 40, 176, 72)
    llama(r, 152, 176, 72)
    bala_grande(r, 96, 96, 168, 0.0, SANGRE)
    r.tinta(r.elipse(96, 124, 25, 28), "7c3a14")
    letra(r, 100, 124, "6", BLANCO, 8)


@carta
def jefe_bingo(r):
    for x, y, c in ((44, 136, AZUL), (148, 136, FIELTRO)):
        r.pieza(r.elipse(x, y, 36, 36), c, 5, (-7, -8), (5, 6))
        r.tinta(r.elipse(x, y, 17, 17), CREMA)
    r.pieza(r.elipse(C, 82, 62, 62), SANGRE, 5, (-11, -13), (6, 8))
    r.tinta(r.elipse(C, 80, 36, 36), CREMA)
    letra(r, C + 4, 80, "9", NEGRO, 12)
    r.tinta(r.elipse(64, 46, 11, 8), BLANCO)


@carta
def jefe_trilero(r):
    r.tinta(r.elipse(C, 164, 84, 18), NEGRO, 150)
    r.pieza(r.poli((62, 32), (130, 32), (154, 152), (38, 152)), GRANA, 5, (-14, 0), (9, 0))
    r.pieza(r.elipse(C, 34, 34, 13), LATON, 5, (-5, -4), (4, 3))
    r.pieza(r.poli((52, 84), (140, 84), (144, 102), (48, 102)), LATON, 3, (-8, 0), (6, 0))
    r.pieza(r.caja(30, 142, 132, 19, 8), LATON, 5, (-7, -6), (5, 5))
    destello(r, 150, 40, 18)


@carta
def jefe_cajero(r):
    r.pieza(r.caja(8, 34, 176, 60, 6), METAL, 5, (-7, -8), (5, 6))
    r.pieza(r.caja(78, 52, 36, 13, 4), LATON, 4, (-3, -4), (2, 3))
    r.pieza(r.poli((20, 94), (172, 94), (186, 164), (6, 164)), TINTA, 5, None, None)
    for x in (68, 124):
        r.linea((x, 96), (x + (x - C) * 0.1, 160), METAL[0], 7)
    for x, y in ((34, 126), (46, 146), (30, 150)):
        moneda(r, x, y, 15)
    for i in range(3):
        r.pieza(r.caja(76 - i * 2, 138 - i * 13, 40, 22, 2), FIELTRO, 4, (-4, -4), (3, 3))
    for x, y in ((150, 126), (160, 146), (142, 150)):
        moneda(r, x, y, 15)
    r.pieza(r.caja(2, 160, 188, 20, 4), METAL, 5, (0, -6), (0, 4))


@carta
def jefe_coctelero(r):
    llama(r, 118, 52, 44)
    r.linea((C, 106), (C, 166), NEGRO, 20)
    r.linea((C, 106), (C, 166), "c8f0ff", 9)
    r.pieza(r.elipse(C, 172, 42, 11), SEDA, 5, (-5, -4), (4, 3))
    r.pieza(r.poli((22, 50), (170, 50), (C, 116)), SEDA, 5, (-6, -5), (5, 4))
    r.tinta(r.poli((42, 60), (150, 60), (C, 108)), ROJO)
    r.tinta(r.poli((42, 60), (150, 60), (136, 68), (56, 68)), "ff9a8a")
    r.linea((58, 28), (104, 92), CREMA, 7)
    r.pieza(r.elipse(62, 34, 15, 15), FIELTRO, 5, (-4, -5), (3, 4))


@carta
def jefe_poker(r):
    r.pieza(r.poli((26, 34), (C, 18), (166, 34), (158, 122), (C, 182), (34, 122)), PAPEL, 5, (-10, -11), (7, 7))
    for s in (-1, 1):
        r.tinta(r.poli((C + s * 14, 84), (C + s * 52, 74), (C + s * 48, 94), (C + s * 18, 96)), NEGRO)
        r.tinta(r.poli((C + s * 12, 64), (C + s * 54, 52), (C + s * 54, 62), (C + s * 14, 74)), NEGRO)
    r.linea((72, 134), (120, 134), NEGRO, 9)
    r.palo(C, 42, 14, "p", NEGRO)
    r.tinta(r.poli((C, 92), (C + 9, 114), (C - 9, 114)), "c8b498")


@carta
def jefe_dueno(r):
    r.pieza(r.poli((30, 16), (158, 10), (166, 160), (38, 168)), PAPEL, 5, (-8, -9), (5, 5))
    for i in range(4):
        r.linea((50, 38 + i * 17), (142 - i % 2 * 24, 34 + i * 17), "a89a8e", 6)
    r.trazo([(52, 134), (66, 112), (74, 138), (88, 116), (98, 138), (116, 120), (142, 126)], ROJO, 9)
    r.pieza(r.capsula((108, 158), (172, 94), 12), MADERA, 5, (-4, -5), (3, 4))
    r.tinta(r.girada(150, 116, 13, 27, 0.78), ORO)
    r.pieza(r.elipse(176, 90, 11, 11), FUEGO, 4, None, (3, 3))


# ================================================================ la carta
def dibuja(ident, escala):
    Retrato.escala = escala
    r = Retrato(192, 192)
    CARTAS[ident](r)
    Retrato.escala = 1.0
    return Image.fromarray(r.a)


def fondo(tipo, lado):
    """Oscuro en las esquinas y con luz detrás del dibujo."""
    tonos = [np.array(rgb(c)) for c in FONDOS[tipo]]
    j, i = np.mgrid[0:lado, 0:lado]
    d = np.hypot(i - (lado - 1) / 2, j - (lado - 1) / 2) / lado
    a = np.zeros((lado, lado, 4), np.uint8)
    a[..., 3] = 255
    a[..., :3] = tonos[0]
    if lado > 30:
        a[(d < 0.56) & (((i + j) % 2 == 0) | (d < 0.5))] = (*tonos[1], 255)
        a[(d < 0.34) & (((i + j) % 2 == 0) | (d < 0.28))] = (*tonos[2], 255)
    else:
        a[d < 0.46] = (*tonos[1], 255)
    return Image.fromarray(a)


def monta(ident, k):
    """k = 1: 32x44; k = 2: 64x88."""
    tipo, rareza, cifra = gs.CARTAS_VISUAL[ident]
    claro, oscuro = gs.ESTILO_CARTA[tipo]
    img = gs.lienzo(32 * k, 44 * k)
    an, al = 32 * k, 44 * k
    gs.rect(img, 1, 0, an - 2, al, "k")
    gs.rect(img, 0, 1, an, al - 2, "k")
    gs.rect(img, 1, 1, an - 2, al - 2, claro)
    gs.rect(img, 1 + k, 1 + k, an - 2 - 2 * k, al - 2 - 2 * k, oscuro)
    gs.rect(img, 3 * k, 3 * k, 26 * k, 26 * k, "k")
    img.alpha_composite(fondo(tipo, 24 * k), (4 * k, 4 * k))
    img.alpha_composite(dibuja(ident, 0.125 * k), (4 * k, 4 * k))
    if cifra:
        t = gs.lienzo(gs.ancho_texto(cifra) + 2, 8)
        gs.texto(t, 0, 0, cifra, "c")
        s = gs.lienzo(t.width, t.height)
        gs.texto(s, 0, 0, cifra, "k")
        x = an // 2 - gs.ancho_texto(cifra) * k // 2
        t, s = (q.resize((q.width * k, q.height * k), Image.NEAREST) for q in (t, s))
        if k > 1:
            img.alpha_composite(s, (x + 1, 32 * k + 1))
        img.alpha_composite(t, (x, 32 * k - (k > 1)))
    else:
        gs.rect(img, 13 * k, 34 * k, 6 * k, 2 * k, claro)
    # La rareza, debajo de la cifra: el dibujo se queda entero
    n = rareza + 1
    ancho = (n * 4 + 2) * k
    gs.rect(img, an // 2 - ancho // 2, 38 * k, ancho, 4 * k, "k")
    for i in range(n):
        x = an // 2 - (n * 4 - 2) * k // 2 + i * 4 * k
        caja = Image.new("RGBA", (2 * k, 2 * k), (*rgb(PEPITAS[rareza]), 255))
        img.alpha_composite(caja, (x, 39 * k))
    return img


def generar():
    for ident in gs.CARTAS_VISUAL:
        guardar(monta(ident, 1), SALIDA / f"{ident}.png")
        guardar(monta(ident, 2), SALIDA / "grandes" / f"{ident}.png")


if __name__ == "__main__":
    generar()
