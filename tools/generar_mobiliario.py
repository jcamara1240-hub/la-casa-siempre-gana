"""Lo que se ve en todas las salas y no es de ningún piso: puertas, mesas, columnas y los efectos gordos.

La luz viene de arriba a la izquierda, como en los personajes, y el borde es siempre el mismo negro.

Uso:  python tools/generar_mobiliario.py
"""
import math
import random
from pathlib import Path

import numpy as np
from PIL import Image

SALIDA = Path(__file__).resolve().parent.parent / "assets"
NEGRO = "14101e"


def c(h, alfa=255):
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), alfa)


class Lienzo:
    def __init__(self, an, al):
        self.an, self.al = an, al
        self.a = np.zeros((al, an, 4), np.uint8)

    def pon(self, x, y, color, alfa=255):
        if 0 <= x < self.an and 0 <= y < self.al:
            self.a[int(y), int(x)] = c(color, alfa)

    def rect(self, x, y, an, al, color):
        self.a[max(y, 0):max(y + al, 0), max(x, 0):max(x + an, 0)] = c(color)

    def degradado(self, x, y, an, al, tonos):
        """Un cilindro o un panel: los tonos, de izquierda a derecha."""
        for i in range(an):
            self.rect(x + i, y, 1, al, tonos[min(i * len(tonos) // an, len(tonos) - 1)])

    def dibujo(self, x, y, filas, colores):
        for j, fila in enumerate(filas):
            for i, letra in enumerate(fila):
                if letra in colores:
                    self.pon(x + i, y + j, colores[letra])

    def linea(self, x0, y0, x1, y1, color):
        n = max(abs(x1 - x0), abs(y1 - y0), 1)
        for i in range(n + 1):
            self.pon(round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n), color)

    def borde(self, color=NEGRO):
        op = self.a[..., 3] > 0
        v = np.zeros_like(op)
        v[1:] |= op[:-1]
        v[:-1] |= op[1:]
        v[:, 1:] |= op[:, :-1]
        v[:, :-1] |= op[:, 1:]
        self.a[v & ~op] = c(color)
        return self


def guardar(cuadros, ruta, columnas=None):
    columnas = columnas or len(cuadros)
    an, al = cuadros[0].an, cuadros[0].al
    hoja = np.zeros((al * -(-len(cuadros) // columnas), an * columnas, 4), np.uint8)
    for i, q in enumerate(cuadros):
        y, x = i // columnas * al, i % columnas * an
        hoja[y:y + al, x:x + an] = q.a
    img = Image.fromarray(hoja)
    destino = SALIDA / ruta
    if destino.exists():
        with Image.open(destino) as viejo:
            if viejo.size == img.size and viejo.convert("RGBA").tobytes() == img.tobytes():
                return
    img.save(destino)


# ================================================================ puertas
# Por tipo: brillo, claro, medio, oscuro del marco y color de las bombillas.
MARCOS = {
    "normal": ("d8ccd8", "a89aae", "74688a", "473c60", "ffe6a0"),
    "tesoro": ("fff0b0", "f7c64a", "d08a30", "8a5220", "fffbe0"),
    "tienda": ("c0f5d0", "6ccf94", "2f8a6b", "1b5244", "fff0b0"),
    "jefe": ("ff9a94", "d63d4f", "8f2340", "4f1530", "ffd070"),
}
TELA = ("4a1024", "6e1a34", "8f2340", "b8304a", "d63d4f", "b8304a", "8f2340", "6e1a34")
TELA_JEFE = ("120a18", "1e1226", "2e1a38", "40244c", "4e2c5c", "40244c", "2e1a38", "1e1226")


def puerta(tipo, cerrada):
    """32x32. De las puertas de los lados y de la de abajo solo se ven las 16 filas de arriba."""
    brillo, claro, medio, oscuro, luz = MARCOS[tipo]
    q = Lienzo(32, 32)
    q.rect(0, 0, 32, 32, NEGRO)
    # El pasillo de detrás: negro arriba y un suelo que se pierde al fondo.
    for j in range(6, 32):
        q.rect(5, j, 22, 1, ["0c0914", "100c1a", "151022", "1b152b", "231b36", "2c2243"][min(max(j - 12, 0) // 4, 5)])
    q.linea(5, 31, 11, 13, "0c0914")
    q.linea(26, 31, 20, 13, "0c0914")
    if cerrada:
        tela = TELA_JEFE if tipo == "jefe" else TELA
        for i in range(22):
            q.rect(5 + i, 6, 1, 26, tela[i % 8])
        q.rect(5, 6, 22, 2, tela[0])
        # La reja: barrotes dorados con su luz y su sombra, dos travesaños y el cierre.
        for x in (8, 15, 22):
            q.rect(x - 1, 6, 4, 26, tela[0])
            q.rect(x, 6, 1, 26, "fff0b0")
            q.rect(x + 1, 6, 1, 26, "d08a30")
        for y in (10, 25):
            q.rect(5, y, 22, 1, "fff0b0")
            q.rect(5, y + 1, 22, 1, "f7c64a")
            q.rect(5, y + 2, 22, 1, "8a5220")
        q.dibujo(12, 15, [".kkkkkk.", "kyyyyyok", "kyyyyyok", "kyykkyok", "kyykkyok", "kyyyyyok", "koooooOk", ".kkkkkk."],
                 {"k": NEGRO, "y": "f7c64a", "o": "d08a30", "O": "8a5220"})
    else:
        # La cortina, recogida a los dos lados con su cordón.
        tela = TELA_JEFE if tipo == "jefe" else TELA
        for j in range(6, 32):
            ancho = 6 - min((j - 6) // 3, 3) if j < 20 else 3 + (j - 20) // 5
            for i in range(ancho):
                q.pon(5 + i, j, tela[(i + 2) % 8])
                q.pon(26 - i, j, tela[(i + 1) % 8])
        for x in (5, 24):
            q.rect(x, 18, 3, 1, "fff0b0")
            q.rect(x, 19, 3, 1, "d08a30")
    # El marco: jambas con moldura, dintel y bombillas.
    for x, tonos in ((0, (medio, brillo, claro, medio, oscuro)), (27, (oscuro, medio, claro, medio, oscuro))):
        q.degradado(x, 0, 5, 32, tonos)
    q.rect(0, 0, 32, 1, claro)
    q.rect(1, 1, 30, 1, brillo)
    q.rect(1, 2, 30, 2, claro)
    q.rect(1, 4, 30, 1, medio)
    q.rect(5, 5, 22, 1, oscuro)
    q.rect(5, 6, 22, 1, NEGRO)
    for x in (4, 10, 16, 21, 27):
        q.pon(x, 2, luz)
        q.pon(x, 3, oscuro)
    for y in (9, 15, 21, 27):
        q.pon(2, y, luz)
        q.pon(29, y, luz)
        q.pon(2, y + 1, oscuro)
        q.pon(29, y + 1, oscuro)
    # La clave del arco: un rombo, que manda en el dintel.
    q.dibujo(13, 0, [".kkkk.", "kbccmk", "kcccmk", "kccmok", ".kmok.", "..kk.."],
             {"k": NEGRO, "b": "ffffff", "c": luz, "m": claro, "o": medio})
    return q


# ================================================================ columnas de cada piso (16x24)
def columna(piso):
    q = Lienzo(16, 24)
    if piso == 1:  # mármol granate con capitel de latón
        q.degradado(3, 5, 10, 15, ["b8304a", "e0566a", "b8304a", "8f2340", "7a1c38", "5a1430", "42102a"])
        for x, y in ((5, 8), (6, 9), (6, 10), (7, 11), (9, 7), (8, 15), (9, 16), (5, 17)):
            q.pon(x, y, "f0a0a0" if x < 7 else "b8304a")
        _tapa(q, 0, ("fff0b0", "f7c64a", "d08a30", "8a5220"), "8f2340")
        _pie(q, ("fff0b0", "f7c64a", "d08a30", "8a5220"))
    elif piso == 2:  # acuario de pie, con su pez
        q.degradado(3, 4, 10, 16, ["d8f6ff", "6fc3e8", "2e86b0", "1f6c96", "185a82", "124868", "2e86b0"])
        for x, y in ((6, 7), (9, 9), (7, 12), (10, 6)):
            q.pon(x, y, "e8fbff")
        q.dibujo(6, 13, ["o.oo.", ".oooy", "o.oo."], {"o": "f0813c", "y": NEGRO})
        q.dibujo(4, 16, ["..g..", "g.g.g", "ggggg", "sssss"], {"g": "2fae7a", "s": "e0c088"})
        q.rect(9, 19, 3, 1, "c8a26a")
        _tapa(q, 0, ("d8ecf4", "8fb8cc", "4a7a9a", "2a4a68"), "6fc3e8")
        _pie(q, ("d8ecf4", "8fb8cc", "4a7a9a", "2a4a68"))
    elif piso == 3:  # palmera en su macetón
        q.rect(7, 9, 2, 7, "a8723c")
        q.rect(8, 9, 1, 7, "6e4626")
        for y in (10, 12, 14):
            q.pon(7, y, "6e4626")
        for x0, y0, x1, y1 in ((7, 8, 1, 5), (7, 8, 2, 11), (8, 8, 14, 5), (8, 8, 13, 11), (7, 7, 4, 1), (8, 7, 11, 1)):
            q.linea(x0, y0 + 1, x1, y1 + 1, "1f5c3a")
            q.linea(x0, y0, x1, y1, "4aa050")
        for x, y in ((2, 5), (4, 6), (4, 2), (5, 4), (10, 4), (11, 2), (12, 6), (7, 7), (8, 6)):
            q.pon(x, y, "9ae070")
        q.dibujo(2, 15, ["bccccccccmmo", ".kkkkkkkkkk.", ".bccccccmmo.", ".bccccccmmo.", ".yyyyyyyyyo.", "..cccccmmo..",
                         "..cccccmmo..", "...ccccmo..."],
                 {"b": "f0a878", "c": "c8683c", "m": "9a4a2c", "o": "6e321f", "k": "5a2618", "y": "f7c64a"})
    elif piso == 4:  # oro estriado
        q.degradado(3, 4, 10, 16, ["d08a30", "fff0b0", "f7c64a", "a8702c", "fff0b0", "f7c64a", "a8702c", "f0a83c", "d08a30", "7a4a1c"])
        _tapa(q, 0, ("fffbe0", "f7c64a", "d08a30", "8a5220"), "fff0b0")
        _pie(q, ("fffbe0", "f7c64a", "d08a30", "8a5220"))
    else:  # basalto con la lava por dentro
        q.degradado(3, 5, 10, 15, ["d0a098", "a87470", "84545a", "6a4048", "52303a", "3c222c"])
        for y in (9, 14):
            q.rect(3, y, 10, 1, "3c222c")
        for x, y in ((5, 6), (6, 7), (6, 8), (7, 9), (8, 10), (7, 11), (7, 12), (8, 13), (9, 14), (9, 15), (8, 16), (9, 17), (5, 12), (6, 12)):
            q.pon(x + 1, y, "d8502a")
            q.pon(x, y, "ffd070" if y % 3 else "ff9a3c")
        _tapa(q, 0, ("f0c0b0", "b07c78", "7a4a4e", "3c222c"), "ff9a3c")
        _pie(q, ("e0b0a4", "a87470", "7a4a4e", "3c222c"))
    return q.borde()


def _tapa(q, y, tonos, centro):
    """El capitel, visto un poco desde arriba: la tapa ovalada y su canto."""
    q.rect(3, y + 1, 10, 1, tonos[0])
    q.rect(2, y + 2, 12, 2, tonos[1])
    q.rect(4, y + 2, 8, 1, centro)
    q.rect(1, y + 4, 14, 1, tonos[1])
    q.pon(1, y + 4, tonos[0])
    q.pon(2, y + 4, tonos[0])
    q.rect(2, y + 5, 12, 1, tonos[3])
    q.rect(3, y + 6, 10, 1, tonos[3])


def _pie(q, tonos):
    q.rect(3, 18, 10, 1, tonos[3])
    q.rect(2, 19, 12, 1, tonos[0])
    q.rect(2, 20, 12, 1, tonos[1])
    q.rect(1, 21, 14, 1, tonos[1])
    q.rect(1, 22, 14, 1, tonos[2])
    q.pon(1, 21, tonos[0])
    q.pon(14, 21, tonos[2])


# ================================================================ mesas (32x24; de pie, volcada y rota)
MADERA = ("e8a060", "b8683a", "8a4628", "5a2a1c")
# Tapete: brillo, claro, medio, sombra.
TAPETES = {"poker": ("58b488", "2f8a6b", "247058", "174c40"), "dados": ("e87080", "b8304a", "96223e", "621430"),
           "ruleta": ("78a8e8", "3a68b8", "2c5096", "1c3468")}


def ovalo(q, x, y, an, al, color):
    """Un rectángulo con las esquinas comidas: el tablero de una mesa de casino."""
    for j in range(al):
        quita = max(0, 3 - j, 3 - (al - 1 - j))
        quita = (0, 1, 2, 4)[min(quita, 3)]
        q.rect(x + quita, y + j, an - 2 * quita, 1, color)


def mini_carta(q, x, y, color):
    q.rect(x, y, 3, 4, "f7ecd2")
    q.rect(x, y + 3, 3, 1, "c8b8a0")
    q.pon(x + 1, y + 1, color)


def pila(q, x, y, claro, oscuro, alto=2):
    for i in range(alto):
        q.rect(x, y - i, 3, 1, oscuro)
        q.pon(x + 1, y - i, "f7ecd2")
    q.rect(x, y - alto, 3, 1, claro)


def mesa_de_pie(cual):
    brillo, claro, medio, sombra = TAPETES[cual]
    q = Lienzo(32, 24)
    for x in (5, 23):  # dos pies torneados
        q.rect(x, 17, 4, 5, MADERA[2])
        q.rect(x, 17, 1, 5, MADERA[1])
        q.rect(x - 1, 21, 6, 1, "d08a30")
    ovalo(q, 1, 5, 30, 14, MADERA[3])  # el canto
    ovalo(q, 1, 4, 30, 14, MADERA[2])
    ovalo(q, 1, 2, 30, 14, MADERA[1])
    ovalo(q, 2, 2, 28, 12, MADERA[0])
    ovalo(q, 2, 3, 29, 13, MADERA[1])
    ovalo(q, 3, 3, 26, 11, sombra)
    ovalo(q, 3, 4, 26, 10, medio)
    ovalo(q, 4, 4, 23, 8, claro)
    q.rect(8, 4, 10, 1, brillo)
    if cual == "poker":
        for x in (10, 14, 18):
            mini_carta(q, x, 7, "d63d4f" if x != 14 else NEGRO)
        pila(q, 6, 9, "ff8a94", "d63d4f")
        pila(q, 23, 11, "9ad8f4", "2e6fb0", 3)
        q.pon(24, 6, "f7c64a")
        q.pon(25, 7, "f7c64a")
    elif cual == "dados":
        q.rect(6, 6, 20, 1, "f7c64a")
        q.rect(6, 11, 20, 1, "f7c64a")
        for x, y, puntos in ((11, 7, ((0, 0), (2, 2))), (17, 8, ((1, 1),))):
            q.rect(x, y, 3, 3, "f7ecd2")
            q.rect(x + 3, y + 1, 1, 3, "a89a8e")
            q.rect(x + 1, y + 3, 3, 1, "a89a8e")
            for px, py in puntos:
                q.pon(x + px, y + py, "d63d4f")
        pila(q, 6, 10, "ffe6a0", "f7c64a")
        pila(q, 24, 10, "8fe0b0", "2f8a6b")
    else:
        for i in range(6):  # el paño de la ruleta: casillas rojas y negras
            for j in range(3):
                q.rect(13 + i * 2, 6 + j * 2, 2, 2, ("d63d4f", NEGRO)[(i + j) % 2])
        q.rect(12, 5, 14, 1, "f7ecd2")
        q.rect(12, 12, 14, 1, "f7ecd2")
        q.dibujo(5, 6, [".yyyy.", "yRkRky", "ykccRy", "yRcckY", "ykRkRY", ".yYYY."],
                 {"y": "f7c64a", "Y": "a8642c", "R": "d63d4f", "k": NEGRO, "c": "fff0b0"})
        pila(q, 18, 9, "ffe6a0", "f7c64a", 1)
    return q.borde()


def mesa_volcada(cual):
    """De canto, como un parapeto: la madera de abajo mira hacia ti y el tapete asoma por detrás."""
    _brillo, claro, _medio, sombra = TAPETES[cual]
    q = Lienzo(32, 24)
    q.rect(3, 4, 26, 1, claro)
    q.rect(2, 5, 28, 1, sombra)
    q.rect(1, 6, 30, 12, MADERA[2])
    q.rect(1, 6, 30, 1, MADERA[0])
    q.rect(1, 7, 30, 1, MADERA[1])
    for i, x in enumerate(range(1, 31, 5)):  # tablas, cada una con su veta
        q.rect(x, 8, 5, 9, (MADERA[1], "a45a32")[i % 2])
        q.rect(x, 8, 1, 9, MADERA[0])
        q.rect(x + 4, 8, 1, 9, MADERA[3])
        q.rect(x + 2, 9 + i % 3 * 2, 1, 3, MADERA[2])
    q.rect(1, 17, 30, 1, MADERA[3])
    q.rect(3, 11, 26, 2, "d08a30")  # el fleje
    q.rect(3, 11, 26, 1, "ffe6a0")
    for x in (4, 15, 27):
        q.pon(x, 12, "5a2a1c")
    for x in (5, 23):  # las patas, hacia ti
        q.rect(x, 13, 4, 8, MADERA[2])
        q.rect(x, 13, 1, 8, MADERA[0])
        q.rect(x + 3, 13, 1, 8, MADERA[3])
        q.rect(x, 21, 4, 1, "f7c64a")
    return q.borde()


def mesa_rota(cual):
    _brillo, claro, medio, sombra = TAPETES[cual]
    q = Lienzo(32, 24)
    # Las dos mitades, vencidas hacia dentro, con el corte en astillas.
    for i in range(12):
        y = 9 + i // 3
        largo = 7 if i < 9 else 7 - (i % 2) * 3
        q.rect(1 + i, y, 1, 2, claro if i > 1 else MADERA[1])
        q.rect(1 + i, y + 1, 1, 2, medio)
        q.rect(1 + i, y + 3, 1, max(largo - 3, 1), MADERA[1] if i % 4 else MADERA[2])
        q.rect(1 + i, y + largo - 1, 1, 1, MADERA[3])
    for i in range(12):
        y = 10 + i // 4
        largo = 7 if i < 9 else 7 - (i % 2) * 3
        q.rect(30 - i, y, 1, 2, medio if i > 1 else MADERA[1])
        q.rect(30 - i, y + 1, 1, 2, sombra)
        q.rect(30 - i, y + 3, 1, max(largo - 3, 1), MADERA[2] if i % 4 else MADERA[3])
        q.rect(30 - i, y + largo - 1, 1, 1, MADERA[3])
    q.linea(3, 17, 2, 21, MADERA[1])
    q.linea(4, 17, 3, 21, MADERA[2])
    q.linea(27, 17, 29, 20, MADERA[2])
    q.borde()
    # Astillas, una carta y fichas por el suelo.
    for x0, y0, x1, y1 in ((14, 11, 16, 9), (15, 15, 18, 14), (13, 19, 16, 20), (19, 18, 21, 20)):
        q.linea(x0, y0, x1, y1, MADERA[0])
        q.linea(x0, y0 + 1, x1, y1 + 1, MADERA[3])
    q.rect(9, 19, 4, 3, NEGRO)
    q.rect(9, 19, 3, 2, "f7ecd2")
    q.pon(10, 20, "d63d4f")
    for x, y, col in ((18, 22, "d63d4f"), (23, 20, "f7c64a"), (6, 22, "6fc3e8")):
        q.rect(x, y, 3, 1, col)
        q.pon(x + 1, y, "f7ecd2")
    return q


# ================================================================ efectos
FUEGO = ("fffbe8", "ffe27a", "f7a63c", "e8602c", "b02a34")
HUMO = ("6a5a70", "4a3e58", "332a44")


def explosion():
    """Seis fotogramas de 48x48: fogonazo, bola de fuego que se hincha, se rompe y queda el humo."""
    azar = random.Random(12)
    lobulos = [(i * math.tau / 11 * 2 + azar.uniform(-0.25, 0.25), azar.uniform(0.62, 1.0), azar.uniform(0.8, 1.2))
               for i in range(11)]
    # Por fotograma: hasta dónde llegan los lóbulos, su tamaño, cuánto calor queda y el agujero del centro.
    pasos = [(2.0, 6.0, 1.0, 0.0), (8.0, 8.5, 0.74, 0.0), (12.5, 9.0, 0.5, 0.0), (15.0, 7.6, 0.32, 6.0),
             (16.8, 6.4, 0.12, 11.0), (18.0, 4.6, 0.0, 14.5)]
    cuadros = []
    for n, (lejos, tam, calor, hueco) in enumerate(pasos):
        q = Lienzo(48, 48)
        for y in range(48):
            for x in range(48):
                dx, dy = x - 23.5, y - 23.5
                mejor = 0.0
                for ang, dist, k in lobulos:
                    r = tam * k
                    ox, oy = math.cos(ang) * lejos * dist, math.sin(ang) * lejos * dist
                    d = math.hypot(dx - ox, dy - oy)
                    if d < r:  # más vivo hacia el centro de cada lóbulo y hacia arriba a la izquierda
                        luz = 1.0 - d / r - (dx - ox + dy - oy) / r * 0.16
                        mejor = max(mejor, 0.25 + 0.75 * luz)
                centro = math.hypot(dx, dy)
                if n < 3 and centro < lejos + tam * 0.4:
                    mejor = max(mejor, 0.4 + 0.6 * (1.0 - centro / (lejos + tam * 0.4)))
                if mejor <= 0.0 or hueco > 0.0 and centro < hueco + math.sin(math.atan2(dy, dx) * 5 + n) * 1.6:
                    continue
                t = mejor * 0.55 + calor * 0.75
                if n >= 3 and mejor * 0.7 + calor < 0.72:
                    if n == 5 and (x + y) % 2:
                        continue  # el humo se deshace a cuadros
                    q.pon(x, y, HUMO[0] if mejor > 0.75 else (HUMO[1] if mejor > 0.45 else HUMO[2]), 230 if n < 5 else 150)
                else:
                    q.pon(x, y, FUEGO[min(max(int((1.12 - t) * 6.0), 0), 4)])
        for i in range(9 if 1 <= n <= 4 else 0):  # pavesas
            ang = i * math.tau / 9 + 0.3
            r = 13 + n * 2.4 + (i % 3) * 1.4
            x, y = 23.5 + math.cos(ang) * r, 23.5 + math.sin(ang) * r
            q.pon(x, y, "ffe27a" if i % 2 else "f7a63c")
            if n < 3:
                q.pon(x - math.cos(ang) * 1.4, y - math.sin(ang) * 1.4, "e8602c")
        cuadros.append(q)
    return cuadros


def muerte():
    """Un enemigo que cae: estrella blanca, nube que se abre en bolas y polvo. Dos variantes, 40x40."""
    cuadros = []
    for variante in (0, 1):
        az = random.Random(50 + variante)
        bolas = [(i * math.tau / 9 + az.uniform(-0.25, 0.25), az.uniform(0.8, 1.15), az.uniform(3.4, 5.4)) for i in range(9)]
        for f in range(6):
            q = Lienzo(40, 40)
            if f == 0:
                for y in range(40):
                    for x in range(40):
                        u, v = abs(x - 19.5), abs(y - 19.5)
                        if variante:
                            u, v = abs(u - v) * 0.71, (u + v) * 0.71
                        m = min(u, v) * 4.2 + max(u, v)
                        if m < 14:
                            q.pon(x, y, "ffffff" if m < 8 else "ffe9a8")
                cuadros.append(q)
                continue
            lejos = (0, 4.5, 8.0, 10.5, 12.5, 14.0)[f]
            mengua = (0, 1.05, 0.85, 0.62, 0.38, 0.2)[f]
            capas = []
            for a, k, r in bolas:
                capas.append((19.5 + math.cos(a) * lejos * k, 19.5 + math.sin(a) * lejos * k - f * 0.5, r * mengua))
            if f == 1:
                capas.append((19.5, 19.5, 6.0))
            for paso, tono in enumerate(("5c3f5e", "9c6a6c", "d8a27c")):
                for x0, y0, r in capas:
                    r2 = r * (1.0, 0.8, 0.45)[paso]
                    x1, y1 = x0 - paso * r * 0.12, y0 - paso * r * 0.16
                    for y in range(int(y1 - r2) - 1, int(y1 + r2) + 2):
                        for x in range(int(x1 - r2) - 1, int(x1 + r2) + 2):
                            if (x - x1) ** 2 + (y - y1) ** 2 <= r2 * r2 and not (f >= 4 and (x + y) % 2):
                                q.pon(x, y, tono if f < 3 else ("4c3a56", "6e5268", "8a6a74")[paso])
            if f < 4:
                q.borde("2a1c36")
            for a, k, _ in bolas[::2]:  # las chispas, por delante de la nube
                d = lejos * k + 4
                x, y = round(19.5 + math.cos(a + 0.35) * d), round(19.5 + math.sin(a + 0.35) * d)
                if f < 5:
                    q.rect(x, y, 2 if f < 3 else 1, 2 if f < 3 else 1, "f7c64a" if f < 3 else "f0813c")
            cuadros.append(q)
    return cuadros


def barrido():
    """El tajo, hacia +X y de arriba abajo: filo blanco por fuera, oro por dentro y la cola en punta."""
    cuadros = []
    for desde, hasta, grueso in ((-80, -20, 5.0), (-80, 62, 8.0), (-34, 80, 6.0), (30, 82, 2.6)):
        q = Lienzo(32, 32)
        for y in range(32):
            for x in range(32):
                dx, dy = x - 15.5, y - 15.5
                r, a = math.hypot(dx, dy), math.degrees(math.atan2(dy, dx))
                if not desde <= a <= hasta or r > 15.2:
                    continue
                t = (a - desde) / (hasta - desde)
                aqui = grueso * math.sin(min(t * 1.25, 1.0) * math.pi * 0.5) * min(1.0, (1.0 - t) * 5.0 + 0.3)
                hondo = (15.2 - r) / max(aqui, 0.8)
                if hondo > 1.0:
                    continue
                if hondo < 0.3:
                    q.pon(x, y, "ffffff")
                elif hondo < 0.55:
                    q.pon(x, y, "ffe9a8")
                elif hondo < 0.78:
                    q.pon(x, y, "f7c64a", 235)
                elif (x + y) % 2 or t > 0.7:
                    q.pon(x, y, "f0813c", 190)
        cuadros.append(q)
    return cuadros


def onda():
    """El aro: filo claro por fuera y estela hacia dentro. A 128 para que al crecer no salga a bloques."""
    q = Lienzo(128, 128)
    for y in range(128):
        for x in range(128):
            r = 63.5 - math.hypot(x - 63.5, y - 63.5)
            if 0.0 <= r < 4.6:
                q.pon(x, y, "f7ecd2")
            elif 4.6 <= r < 14.0:
                q.pon(x, y, "f7ecd2", int(120 * (1.0 - (r - 4.6) / 9.4) ** 1.6))
    return q


if __name__ == "__main__":
    guardar([puerta(t, z) for t in ("normal", "tesoro", "tienda", "jefe") for z in (False, True)], "baldosas/puertas.png", 2)
    for p in range(1, 6):
        guardar([columna(p)], f"pisos/{p}_columna.png")
    guardar([f(t) for t in TAPETES for f in (mesa_de_pie, mesa_volcada, mesa_rota)], "objetos/mesa.png", 3)
    guardar(explosion(), "efectos/explosion.png")
    guardar(muerte(), "efectos/muerte.png", 6)
    guardar(barrido(), "efectos/barrido.png")
    guardar([onda()], "efectos/onda.png")
