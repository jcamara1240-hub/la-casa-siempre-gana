"""Los decorados de las pantallas (el telón de los menús, el final de la partida, las máquinas de la
sala de apuestas) y los retratos pequeños (elegir
personaje y quién te ha ganado).

Con las herramientas de generar_retratos.py y generar_encuentros.py.

Uso:  python tools/generar_pantallas.py
"""
import math
import random

import numpy as np

import generar_retratos as gr
from generar_encuentros import _lienzo, _luz, guardar, imagen
from generar_personajes import MADERA
from generar_retratos import CREMA, GRANA, LATON, METAL, NEGRO, ORO, RAIZ, ROJO, SANGRE, VERDE, VINO, Retrato

SALIDA = RAIZ / "assets/pantallas"
RUEDA = [0, 32, 15, 19, 4, 21, 2, 25, 17, 34, 6, 27, 13, 36, 11, 30, 8, 23, 10, 5, 24, 16, 33, 1, 20, 14, 31, 9, 22, 18,
         29, 7, 28, 12, 35, 3, 26]
ROJOS = {1, 3, 5, 7, 9, 12, 14, 16, 18, 19, 21, 23, 25, 27, 30, 32, 34, 36}


def _telon(r, x0, x1, al, tonos, hacia=0):
    """Una cortina de terciopelo: pliegues verticales que se recogen hacia un lado."""
    an = x1 - x0
    n = max(an // 12, 1)
    for i in range(n):
        a, b = x0 + i * an / n, x0 + (i + 1) * an / n
        baja = hacia * 26
        for k, (d, c) in enumerate(((0, tonos[0]), (0.28, tonos[1]), (0.55, tonos[2]), (0.7, tonos[1]))):
            p = a + (b - a) * d
            r.tinta(r.poli((p, 0), (b, 0), (b + baja, al), (p + baja, al)), c)
    r.tinta(r.caja(x0, 0, an, 2), NEGRO)


def _guirnalda(r, y, tonos, an=640, n=8):
    """El bambalinón de arriba, con su fleco dorado."""
    paso = an / n
    for i in range(n):
        m = r.elipse((i + 0.5) * paso, y - 14, paso * 0.56, 30) & r.caja(0, 0, an, 360)
        r.pieza(m, tonos, 1, (-4, -5), (2, 3))
        filo = r.elipse((i + 0.5) * paso, y - 14, paso * 0.56, 30) & ~r.elipse((i + 0.5) * paso, y - 18, paso * 0.56, 30)
        r.tinta(filo, "a8642c")
        for x in range(int(i * paso) + 4, int((i + 1) * paso) - 2, 4):
            col = np.where(m[:, min(x, an - 1)])[0]
            if len(col):
                r.tinta(r.caja(x, col.max() + 1, 2, 3), ORO)
    r.tinta(r.caja(0, 0, an, 3), ORO)


def _rombos(r, color, paso=40, t=7, y0=0):
    for f in range(r.al // paso + 2):
        for c in range(r.an // paso + 2):
            r.palo(c * paso + (f % 2) * paso / 2, y0 + f * paso, t, "dcpt"[(c + f) % 4], color)


def telon():
    """El fondo de los menús: oscuro en el centro, que ahí va el texto."""
    r = _lienzo(640, 360)
    r.tinta(r.caja(0, 0, 640, 360), "17111f")
    _rombos(r, "1d1629")
    _luz(r, 320, 120, 420, "5a3a78", 0.22)
    morado = ("1e1230", "2c1a44", "3a2458")
    _telon(r, -14, 26, 360, morado, -0.4)
    _telon(r, 614, 654, 360, morado, 0.4)
    r.tinta(r.caja(0, 352, 640, 8), "0e0a16")
    r.tinta(r.caja(0, 352, 640, 1), "7a5426")
    return r


def derrota():
    r = _lienzo(640, 360)
    r.tinta(r.caja(0, 0, 640, 360), "1a0c18")
    for i in range(20):
        a, b = i * math.tau / 20, (i + 0.5) * math.tau / 20
        r.tinta(r.poli((320, 190), (320 + math.cos(a) * 700, 190 + math.sin(a) * 700),
                       (320 + math.cos(b) * 700, 190 + math.sin(b) * 700)), "220f1e")
    _luz(r, 320, 150, 330, "8f2340", 0.3)
    grana = ("260a18", "3c1024", "561830")
    _telon(r, -14, 20, 360, grana, -0.3)
    _telon(r, 620, 654, 360, grana, 0.3)
    return r


def victoria():
    r = _lienzo(640, 360)
    r.tinta(r.caja(0, 0, 640, 360), "1c1226")
    for i in range(24):
        a, b = i * math.tau / 24, (i + 0.5) * math.tau / 24
        r.tinta(r.poli((320, 150), (320 + math.cos(a) * 700, 150 + math.sin(a) * 700),
                       (320 + math.cos(b) * 700, 150 + math.sin(b) * 700)), "2a1a2e")
    _luz(r, 320, 120, 360, "f7c64a", 0.24)
    oro = ("4a2a14", "6c4018", "8c5a20")
    _telon(r, -14, 20, 360, oro, -0.3)
    _telon(r, 620, 654, 360, oro, 0.3)
    return r


def apuestas():
    """La sala de las máquinas: cortinas granas, papel de rombos y la moqueta."""
    r = _lienzo(640, 304)
    r.tinta(r.caja(0, 0, 640, 304), "241026")
    _rombos(r, "2e1530", 34, 6, 6)
    azar = random.Random(4)
    for x in list(range(20, 200, 44)) + list(range(452, 640, 44)):  # las máquinas del fondo, borrosas
        c = azar.choice(("3a1a3c", "3c1a2c", "2a1e46"))
        r.tinta(r.caja(x, 118, 32, 100, 4), c)
        r.tinta(r.caja(x + 5, 128, 22, 16), azar.choice(("6a3a5a", "6a4a3a", "3a4a6a")))
        r.tinta(r.caja(x + 5, 152, 22, 3), "7a5426")
    r.tinta(r.caja(0, 206, 640, 98), "1c0c20")
    for x in range(-300, 900, 46):
        r.linea((320 + (x - 320) * 0.5, 206), (320 + (x - 320) * 1.3, 304), "2a1230", 1)
    r.tinta(r.caja(0, 205, 640, 2), "a8642c")
    _luz(r, 320, 90, 300, "f0813c", 0.24)
    _luz(r, 150, 120, 190, "f7c64a", 0.1)
    _guirnalda(r, 6, ("4a1024", "6c1a34", "8f2340"))
    return r


def mueble():
    """La tragaperras: 200x156. Los rodillos se pintan encima, en (26, 38), (78, 38) y (130, 38), de 44x84."""
    r = _lienzo(200, 156)
    r.pieza(r.poli((14, 30), (186, 30), (192, 154), (8, 154)), GRANA, 2, (-6, -4), (3, 3))
    r.pieza(r.caja(16, 4, 168, 28, 9), LATON, 2, (-4, -5), (3, 3))
    r.tinta(r.caja(24, 10, 152, 16, 5), VINO)
    for x in (36, 164):
        r.palo(x, 18, 6, "d", ORO)
    r.pieza(r.caja(19, 31, 162, 98, 5), LATON, 2, (-3, -3), (2, 2))
    r.tinta(r.caja(23, 35, 154, 90, 3), NEGRO)
    for x in (74, 126):
        r.tinta(r.caja(x - 1, 36, 2, 88), "7a5426")
    r.pieza(r.caja(40, 133, 120, 16, 4), METAL, 2, (-3, -3), (2, 2))
    r.tinta(r.caja(46, 137, 108, 8, 2), NEGRO)
    for i, x in enumerate((56, 70, 88, 104, 122, 138)):
        r.moneda(x, 143 - i % 2, 4, 0.4 * (i % 3))
    for x, c in ((24, ROJO), (176, VERDE)):
        r.pieza(r.elipse(x, 141, 7, 7), (c, c, CREMA), 2, None, (2, 2))
    for y in range(44, 126, 12):
        for x in (15, 185):
            r.tinta(r.elipse(x, y, 2, 2), ORO)
    return r


def aro():
    """El aro de madera de la ruleta, que no gira: 160x160."""
    r = _lienzo(160, 160)
    r.pieza(r.elipse(80, 80, 76, 76), MADERA, 3, (-7, -8), (5, 6))
    r.tinta(r.elipse(80, 80, 69, 69), "7a4418")
    r.pieza(r.elipse(80, 80, 67, 67), LATON, 1, (-3, -4), (2, 3))
    r.tinta(r.elipse(80, 80, 64, 64), "2a1410")
    r.tinta(r.elipse(80, 80, 64, 64) & ~r.elipse(82, 83, 63, 63), "140808")
    for i in range(8):  # los rombos donde bota la bola
        a = i * math.tau / 8 + 0.2
        r.palo(80 + math.cos(a) * 72.5, 80 + math.sin(a) * 72.5, 3.4, "d", ORO)
    return r


def disco():
    """El plato que gira, con sus 37 casillas y el cero arriba: 160x160."""
    r = _lienzo(160, 160)
    paso = math.tau / len(RUEDA)
    fuera, dentro = r.elipse(80, 80, 60, 60), r.elipse(80, 80, 43, 43)
    for i, n in enumerate(RUEDA):
        a0, a1 = (i - 0.5) * paso - math.pi / 2, (i + 0.5) * paso - math.pi / 2
        cuna = r.poli((80, 80), (80 + math.cos(a0) * 90, 80 + math.sin(a0) * 90), (80 + math.cos(a1) * 90, 80 + math.sin(a1) * 90))
        c = (VERDE, "2f8a6b") if n == 0 else (ROJO, "a82c44") if n in ROJOS else ("2a2038", "1a1426")
        r.tinta(cuna & fuera, c[1])
        r.tinta(cuna & r.elipse(80, 80, 53, 53), c[0])
    for i in range(len(RUEDA)):
        a = (i - 0.5) * paso - math.pi / 2
        r.linea((80 + math.cos(a) * 43, 80 + math.sin(a) * 43), (80 + math.cos(a) * 60, 80 + math.sin(a) * 60), "d89a38", 1)
    r.tinta(fuera & ~r.elipse(80, 80, 58.6, 58.6), ORO)
    r.pieza(dentro, MADERA, 1, None, None)
    for i in range(16):
        a, b = i * math.tau / 16, (i + 0.5) * math.tau / 16
        r.tinta(r.poli((80, 80), (80 + math.cos(a) * 60, 80 + math.sin(a) * 60), (80 + math.cos(b) * 60, 80 + math.sin(b) * 60)) & dentro, "a86440")
    r.tinta(dentro & ~r.elipse(80, 80, 41, 41), ORO)
    for i in range(4):
        a = i * math.pi / 2
        x, y = 80 + math.cos(a) * 26, 80 + math.sin(a) * 26
        r.pieza(r.capsula((80, 80), (x, y), 3.5, 2.5), LATON, 1, (-1, -1), (1, 1))
        r.pieza(r.elipse(x, y, 5, 5), LATON, 1, (-2, -2), (1, 1))
    r.pieza(r.elipse(80, 80, 13, 13), LATON, 1, (-3, -4), (2, 3))
    r.pieza(r.elipse(80, 80, 6, 6), SANGRE, 1, (-2, -2), (1, 1))
    return r


if __name__ == "__main__":
    for nombre, f in (("telon", telon), ("derrota", derrota), ("victoria", victoria), ("apuestas", apuestas)):
        guardar(imagen(f()).convert("RGB"), SALIDA / f"{nombre}.png")
    for nombre, f in (("tragaperras", mueble), ("ruleta_aro", aro), ("ruleta_disco", disco)):
        guardar(imagen(f()), SALIDA / f"{nombre}.png")
    Retrato.escala = 0.3
    gr.SALIDA = SALIDA
    for nombre, f in list(gr.PERSONAJES.items()) + list(gr.JEFES.items()):
        gr.tira(f, "mini_" + nombre, 5)
