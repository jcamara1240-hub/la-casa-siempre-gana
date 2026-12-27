"""Lo que da vida a las salas y no estorba: decoración animada, cortinas de teatro y el montacargas.

objetos/decoracion.png   una fila por cosa (ver COSAS en scripts/decorado.gd) y cuatro fotogramas de 32x44
objetos/cortina.png      la cortina recogida de las salas especiales, en grises: el juego la tiñe
objetos/montacargas.png  la salida de cada piso, cuatro fotogramas de 40x40

Uso:  python tools/generar_decoracion.py
"""
import math
import random

import numpy as np
from PIL import Image, ImageDraw

from generar_mobiliario import NEGRO, Lienzo, guardar

AN, AL, CUADROS = 32, 44, 4
ORO = ("fff0b0", "f7c64a", "c98a30", "7c4a24")
MADERA = ("a8683c", "7c4630", "542c28", "381c20")


def zona(q, dibuja):
    m = Image.new("1", (q.an, q.al))
    dibuja(ImageDraw.Draw(m))
    return np.array(m)


def pinta(q, m, color):
    for y, x in zip(*np.nonzero(m)):
        q.pon(int(x), int(y), color)


def poli(q, puntos, color):
    pinta(q, zona(q, lambda d: d.polygon([(round(a), round(b)) for a, b in puntos], fill=1)), color)


def bola(q, cx, cy, rx, ry, tonos, corte=(0.45, 0.8, 1.05)):
    """Una elipse con volumen: la luz, arriba a la izquierda."""
    for y in range(int(cy - ry), int(cy + ry) + 2):
        for x in range(int(cx - rx), int(cx + rx) + 2):
            u, v = (x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry
            if u * u + v * v > 1:
                continue
            t = math.hypot(u + 0.4, v + 0.45)
            i = sum(t > k for k in corte)
            q.pon(x, y, tonos[min(i, len(tonos) - 1)])


def torneado(q, cx, filas, tonos):
    """Una pieza de torno: por fila, su medio ancho."""
    for y, r in filas:
        for x in range(-r, r + 1):
            t = (x + r) / max(2 * r, 1)
            q.pon(cx + x, y, tonos[0 if 0.12 < t < 0.3 else 1 if t <= 0.55 else 2 if t < 0.85 else 3])


def llama(q, cx, y, alto, ancho, f, tonos=("fff6d0", "ffd860", "f0813c", "b83a2c")):
    """La base en y; se dobla y crece distinto en cada fotograma."""
    dobla = (0, 1, 0, -1)[f % 4]
    alto += (0, 1, 2, 0)[f % 4]
    for capa, k in ((3, 1.0), (2, 0.8), (1, 0.55), (0, 0.3)):
        h, w = alto * k, max(ancho * (0.35 + 0.65 * k), 0.5)
        for j in range(int(h) + 1):
            t = j / max(h, 1)
            medio = w * math.sin(math.pi * min(0.28 + 0.72 * t, 1.0)) ** 0.9
            cxj = cx + dobla * t * t * (alto / 7)
            for x in range(math.floor(cxj - medio + 0.5), math.ceil(cxj + medio - 0.5) + 1):
                if abs(x - cxj) <= medio:
                    q.pon(x, y - j, tonos[capa])


def maceta(q, cx, y, tonos=ORO, r=7):
    torneado(q, cx, [(y - 9, r), (y - 8, r), (y - 7, r - 1), (y - 6, r - 1), (y - 5, r - 1), (y - 4, r - 2), (y - 3, r - 2),
                     (y - 2, r - 3), (y - 1, r - 2)], tonos)
    q.rect(cx - r + 1, y - 7, 2 * r - 1, 1, tonos[3])


# ================================================================ las cosas
def palmera(f):
    q = Lienzo(AN, AL)
    vaiven = (0, 0.6, 0, -0.6)[f]
    cx, y0 = 16, 20
    for y in range(18, 34):
        x = cx + round(math.sin((34 - y) / 16 * 1.2) * 1.4 - 1)
        q.rect(x - 1, y, 3, 1, "7c4630" if y % 3 else "542c28"); q.pon(x - 1, y, "a8683c")
    hojas = [(-1.0, 15, 9), (-0.55, 15, -2), (-0.15, 12, -9), (0.25, 13, -8), (0.6, 15, -1), (1.0, 14, 9), (-0.75, 11, 12), (0.75, 11, 12)]
    for orden, (dx, largo, cae) in enumerate(hojas):
        oscura = orden >= 6 or orden in (0, 5)
        tonos = ("1c5a48", "123c38") if oscura else ("4cb074", "2a7c58")
        for i in range(largo + 1):
            t = i / largo
            x = cx + dx * largo * t * 1.0 + vaiven * t * 2
            y = y0 - math.sin(t * math.pi * 0.62) * 9 + cae * t * t
            ancho = 2.4 * math.sin(math.pi * min(t * 0.85 + 0.12, 1))
            for k in range(-round(ancho), round(ancho) + 1):
                q.pon(round(x), round(y + k), tonos[0] if k < 0 else tonos[1])
            if not oscura and i % 3 == 1:
                q.pon(round(x), round(y - ancho), "8ee0a0")
    bola(q, cx + 0.5, y0 - 1, 2.5, 2.5, MADERA)
    q.borde()
    maceta(q, 16, 43)
    return q.borde()


def candelabro(f):
    q = Lienzo(AN, AL)
    torneado(q, 16, [(y, 1) for y in range(18, 38)] + [(24, 2), (25, 3), (26, 2), (33, 2), (38, 2), (39, 3), (40, 5), (41, 7), (42, 7)], ORO)
    for dx, alto in ((-10, 17), (10, 17), (-5, 13), (5, 13)):
        for i in range(0, 13):
            t = i / 12
            q.pon(round(16 + dx * math.sin(t * math.pi / 2)), round(24 - (24 - alto - 2) * (1 - math.cos(t * math.pi / 2)) + math.sin(t * math.pi) * 3), ORO[1 if dx < 0 else 2])
    for i, (dx, y) in enumerate(((-10, 18), (-5, 14), (0, 11), (5, 14), (10, 18))):
        q.rect(16 + dx - 2, y + 1, 5, 1, ORO[1]); q.rect(16 + dx - 1, y + 2, 3, 1, ORO[2])
        if dx == 0:
            q.rect(15, 13, 3, 6, ORO[2]); q.rect(15, 13, 1, 6, ORO[0])
        q.rect(16 + dx - 1, y - 4, 3, 5, "e8d8c0"); q.rect(16 + dx + 1, y - 4, 1, 5, "a89a9a")
        llama(q, 16 + dx, y - 5, 3, 1.4, f + i)
    return q.borde()


def cordon(f):
    q = Lienzo(AN, AL)
    caida = (9, 9, 10, 9)[f]
    for i in range(23):
        t = i / 22
        y = round(26 + math.sin(t * math.pi) * caida)
        q.rect(5 + i, y, 1, 3, "8f2340"); q.pon(5 + i, y, "d63d4f" if i % 4 < 2 else "b02c48"); q.pon(5 + i, y + 3, "4c1428")
    for x in (4, 27):
        torneado(q, x, [(y, 1) for y in range(23, 40)] + [(26, 2), (39, 2), (40, 3), (41, 3)], ORO)
        q.rect(x - 3, 42, 7, 1, ORO[3])
        bola(q, x + 0.5, 21, 2.6, 2.6, ORO)
    return q.borde()


def lampara(f):
    """Piso 1: una lámpara déco de pie, con flecos."""
    q = Lienzo(AN, AL)
    torneado(q, 16, [(y, 1) for y in range(20, 38)] + [(28, 2), (29, 3), (30, 2), (38, 2), (39, 4), (40, 6), (41, 7), (42, 7)], ORO)
    for y in range(6, 19):
        r = round(4 + (y - 6) * 0.62)
        for x in range(-r, r + 1):
            franja = (x + r) * 6 // (2 * r + 1)
            claro = abs(x) < r * 0.45
            q.pon(16 + x, y, ("ffe0a0" if claro else "f0a050") if franja % 2 else ("d63d4f" if claro else "8f2340"))
    q.rect(12, 5, 9, 1, ORO[1]); q.rect(4, 19, 25, 1, ORO[1]); q.rect(15, 3, 3, 2, ORO[2])
    for i, x in enumerate(range(5, 28, 2)):
        q.rect(x, 20, 1, 2 + (i + f) % 2, ORO[2])
    q.pon(22, 23 + (0, 1, 0, 0)[f], ORO[1]); q.rect(22, 20, 1, 3, ORO[3])
    return q.borde()


def escafandra(f):
    """Piso 2: un casco de buzo que todavía respira, con su coral."""
    q = Lienzo(AN, AL)
    bronce = ("ffe0a0", "d89a48", "9a5c34", "5c3428")
    bola(q, 16, 31, 11, 11, bronce)
    torneado(q, 16, [(39, 12), (40, 13), (41, 13), (42, 12)], bronce)
    for x in range(5, 29, 4):
        q.pon(x, 41, "ffe0a0")
    bola(q, 15.5, 30.5, 6.5, 6.5, ("9a5c34", "9a5c34", "5c3428", "5c3428")); bola(q, 15.5, 30.5, 5, 5, ("8fd8f0", "3c8ab8", "1f4a78", "142c50"))
    q.rect(13, 27, 2, 2, "ffffff")
    for y in (26, 30, 34):
        q.rect(11, y, 9, 1, "9a5c34")
    bola(q, 26, 30, 2.4, 3, bronce); torneado(q, 16, [(18, 3), (19, 4), (20, 3)], bronce)
    for x0, puntos in ((3, [(0, 0), (-1, -4), (1, -8), (-1, -11)]), (28, [(0, 0), (1, -3), (0, -7), (2, -9)])):
        for (a, b), (d, e) in zip(puntos, puntos[1:]):
            for w in (0, 1):
                q.linea(x0 + a + w, 41 + b, x0 + d + w, 41 + e, "e07898" if w == 0 else "a03c68")
        q.pon(x0 + puntos[-1][0], 41 + puntos[-1][1] - 1, "ffc0d0")
    q.borde()
    for i in range(3):  # las burbujas salen después del borde: son aire
        y = 15 - ((f + i * 1.4) % 4) * 3.4
        x = 16 + (i - 1) * 4 + (f + i) % 2
        r = 1 + i % 2
        pinta(q, zona(q, lambda d, x=x, y=y, r=r: d.ellipse((x - r, y - r, x + r, y + r), outline=1)), "8fd8f0")
        q.pon(round(x - r), round(y - r), "ffffff")
    return q


def topiario(f):
    """Piso 3: un seto podado en forma de pica, con flores que se abren."""
    q = Lienzo(AN, AL)
    q.rect(15, 27, 3, 8, "7c4630"); q.rect(17, 27, 1, 8, "542c28")
    az = random.Random(4)
    m = zona(q, lambda d: (d.polygon([(16, 2), (27, 16), (5, 16)], fill=1), d.ellipse((4, 11, 17, 25), fill=1), d.ellipse((15, 11, 28, 25), fill=1),
                           d.polygon([(16, 18), (22, 30), (10, 30)], fill=1)))
    for y, x in zip(*np.nonzero(m)):
        t = math.hypot((x - 11) / 16, (y - 9) / 20) + az.uniform(-0.16, 0.16)
        q.pon(int(x), int(y), "7cd070" if t < 0.22 else "46a058" if t < 0.6 else "2a7048" if t < 0.95 else "1a4a3a")
    q.borde()
    for i, (x, y) in enumerate(((10, 17), (20, 13), (15, 8), (23, 20), (15, 22))):
        abierta = (f + i) % 4 != 0
        color = ("ff9ab8", "ffe070", "ffffff")[i % 3]
        q.pon(x, y, "ffe070" if color != "ffe070" else "ffffff")
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)) if abierta else ((0, -1),):
            q.pon(x + dx, y + dy, color)
    maceta(q, 16, 43, ("f0a070", "c86c44", "8c4030", "582830"), 8)
    return q.borde()


def tesoro(f):
    """Piso 4: lingotes en pirámide sobre un montón de monedas."""
    q = Lienzo(AN, AL)
    az = random.Random(12)
    for _ in range(46):
        x = az.gauss(16, 6.4)
        y = 41 - abs(az.gauss(0, 1)) * 2.4 * max(0.2, 1 - abs(x - 16) / 15)
        if 3 < x < 29:
            bola(q, x, y, 2.6, 1.6, ORO)
    for fila, n in ((0, 3), (1, 2), (2, 1)):
        for i in range(n):
            x = 16 - n * 5 + i * 10
            y = 33 - fila * 6
            poli(q, [(x + 1, y - 5), (x + 8, y - 5), (x + 9, y), (x, y)], ORO[1]); q.rect(x + 2, y - 5, 6, 1, ORO[0]); q.rect(x, y, 10, 1, ORO[3])
            q.rect(x + 3, y - 3, 4, 1, ORO[2]); q.rect(x + 8, y - 4, 1, 4, ORO[2]); q.rect(x, y - 5, 1, 4, NEGRO); q.rect(x + 9, y - 5, 1, 4, NEGRO)
    bola(q, 16, 12, 3, 3, ("ffffff", "ff8a98", "d63d4f", "8f2340")); q.borde()
    x, y = ((15, 11), (24, 27), (8, 31), (20, 20))[f]  # el destello va saltando
    for k in range(-3, 4):
        q.pon(x + k, y, "ffffff" if abs(k) < 2 else "fff0b0"); q.pon(x, y + k, "ffffff" if abs(k) < 2 else "fff0b0")
    return q


def brasero(f):
    """Piso 5: un brasero de hierro con patas de garra y calavera."""
    q = Lienzo(AN, AL)
    hierro = ("8a7a8c", "574a60", "382e44", "221a2c")
    for x0, x1 in ((9, 5), (23, 27), (16, 16)):
        for w in (0, 1):
            q.linea(x0 + w, 30, x1 + w, 42, hierro[1 + w])
        q.rect(x1 - 1, 42, 4, 1, hierro[2])
    torneado(q, 16, [(22, 12), (23, 12), (24, 11), (25, 11), (26, 10), (27, 9), (28, 8), (29, 7), (30, 5), (31, 3)], hierro)
    q.rect(4, 21, 25, 1, hierro[0]); q.rect(5, 23, 23, 1, hierro[3])
    bola(q, 16, 26.5, 3.4, 3, ("f7ecd2", "d8ccb8", "a89aae", "74688a")); q.rect(14, 26, 2, 2, "14101e"); q.rect(17, 26, 2, 2, "14101e"); q.rect(15, 29, 3, 1, "a89aae")
    q.borde()
    for i, (x, alto, ancho) in enumerate(((9, 8, 3), (23, 9, 3), (16, 15, 5))):
        llama(q, x, 20, alto, ancho, f + i)
    az = random.Random(30 + f)
    for _ in range(4):
        q.pon(az.randrange(7, 26), az.randrange(0, 8), "f0813c")
    for x in range(6, 27, 3):
        q.rect(x, 20, 2, 1, "ffd860" if (x + f) % 2 else "f0813c")
    return q


def cortina():
    """En grises: media cortina recogida con su alzapaño; el juego la tiñe y la voltea."""
    q = Lienzo(28, 32)
    for y in range(3, 32):
        if y < 20:
            ancho = 27 - (y / 19) ** 2.2 * 14
        else:
            ancho = 13 + (y - 20) * 0.35
        for x in range(28):
            if x > ancho:
                continue
            pliegue = math.sin((x / max(ancho, 1)) * math.pi * 6.0 + 0.6)
            q.pon(x, y, "ffffff" if pliegue > 0.55 else "c8c8c8" if pliegue > -0.1 else "888888" if pliegue > -0.7 else "585858")
    q.rect(0, 0, 28, 3, "a0a0a0"); q.rect(0, 2, 28, 1, "505050")
    for x in range(1, 28, 5):
        q.pon(x, 0, "ffffff")
    q.borde()
    return q


def alzapano():
    """El oro de la cortina, aparte para que no se tiña: barra, cordón y borlas."""
    q = Lienzo(28, 32)
    q.rect(0, 0, 28, 1, ORO[1])
    for x in range(0, 28, 4):
        q.rect(x, 3, 3, 1, ORO[2]); q.pon(x + 1, 4, ORO[1])
    q.rect(0, 19, 14, 2, ORO[1]); q.rect(0, 21, 14, 1, ORO[3])
    q.rect(12, 21, 2, 3, ORO[2]); q.rect(11, 24, 4, 3, ORO[1]); q.rect(11, 27, 1, 2, ORO[2]); q.rect(13, 27, 1, 2, ORO[2])
    return q


def montacargas(f):
    """La salida: un foso con marco de oro; las luces del hueco bajan sin parar."""
    q = Lienzo(40, 40)
    for y in range(1, 39):
        for x in range(1, 39):
            m = min(x - 1, y - 1, 38 - x, 38 - y)
            if m + max(0, 3 - min(x - 1, 38 - x)) * 0 < 5:
                luz = x < y if x + y < 39 else x < y
                arriba = y - 1 == m or x - 1 == m
                q.pon(x, y, ORO[3] if m in (0, 4) else ((ORO[0] if m == 1 else ORO[1]) if arriba else (ORO[2] if m < 3 else ORO[3])))
    for x, y in ((1, 1), (38, 1), (1, 38), (38, 38)):
        q.a[y, x] = 0
    tonos = ("8a5ac8", "6a42a0", "4c307a", "342258", "221740", "150f2c", "0c0a1c")
    for y in range(6, 34):
        for x in range(6, 34):
            hondo = min(x - 6, 33 - x, (y - 6) * 0.8, (33 - y) * 1.25)
            i = min(int(hondo / 2), 6)
            anillo = (hondo - f) % 4 < 1.0 and hondo < 13
            q.pon(x, y, tonos[max(i - 2, 0)] if anillo else tonos[min(i + 1, 6)])
    for i in range(12):  # bombillas del marco
        t = i / 12 * 4
        lado, u = int(t), (t % 1) * 33 + 3
        x, y = ((u, 3), (36, u), (39 - u, 36), (3, 39 - u))[lado]
        q.rect(round(x), round(y), 2, 2, "ffffff" if (i + f) % 4 == 0 else "ffd860" if (i + f) % 2 == 0 else "8a5a28")
    for k in range(2):  # las flechas que caen
        y0 = 12 + k * 9 + f * 9 // 4
        if y0 < 27:
            for d in range(6):
                for g in range(3):
                    q.pon(19 - d, y0 + 5 - d + g, "ffe9a8" if g == 0 else "f7c64a"); q.pon(20 + d, y0 + 5 - d + g, "ffe9a8" if g == 0 else "c98a30")
    return q.borde()


if __name__ == "__main__":
    cosas = (palmera, candelabro, cordon, lampara, escafandra, topiario, tesoro, brasero)
    guardar([cosa(f) for cosa in cosas for f in range(CUADROS)], "objetos/decoracion.png", CUADROS)
    guardar([cortina(), alzapano()], "objetos/cortina.png")
    guardar([montacargas(f) for f in range(4)], "objetos/montacargas.png")
