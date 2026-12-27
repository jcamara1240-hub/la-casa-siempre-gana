"""El suelo de cada jefe: una arena por cada uno (assets/pisos/arena_<jefe>.png, 608x256).

Como los demás suelos, oscuros y de poco contraste: encima van las balas. El dibujo grande se lee
por la forma, no por el brillo. El anillo de bombillas que corre alrededor lo pinta decorado.gd.

Uso:  python tools/generar_arenas.py
"""
import math
import random

import numpy as np
from PIL import Image, ImageDraw

from generar_pisos import AL, AN, Lienzo, _cenefa, _luz_de_sala, _palo, rejilla, ruido, tramado

CX, CY = AN // 2, AL // 2
TAU = math.tau

CIFRAS = {
    "0": "01110 10001 10011 10101 11001 10001 01110", "1": "00100 01100 00100 00100 00100 00100 01110",
    "2": "01110 10001 00001 00110 01000 10000 11111", "3": "01110 10001 00001 00110 00001 10001 01110",
    "4": "00010 00110 01010 10010 11111 00010 00010", "5": "11111 10000 11110 00001 00001 10001 01110",
    "6": "01110 10000 11110 10001 10001 10001 01110", "7": "11111 00001 00010 00100 01000 01000 01000",
    "8": "01110 10001 10001 01110 10001 10001 01110", "9": "01110 10001 10001 01111 00001 00001 01110",
    "A": "01110 10001 10001 11111 10001 10001 10001", "$": "00100 01111 10100 01110 00101 11110 00100",
}


def cifras(s, cx, cy, texto, color, k=1, alfa=255):
    x = cx - (len(texto) * 6 - 1) * k // 2
    for letra in texto:
        for j, fila in enumerate(CIFRAS[letra].split()):
            for i, bit in enumerate(fila):
                if bit == "1":
                    s.rect(x + i * k, cy - 7 * k // 2 + j * k, k, k, color, alfa)
        x += 6 * k


def forma(s, color, dibuja, alfa=255):
    """Rellena de un color lo que pinte dibuja(d) en una máscara de un bit."""
    m = Image.new("1", (AN, AL))
    dibuja(ImageDraw.Draw(m))
    s.mascara(np.array(m), color, alfa)


def poli(s, puntos, color, alfa=255):
    forma(s, color, lambda d: d.polygon([tuple(p) for p in puntos], fill=1), alfa)


def trazo(s, puntos, color, ancho=1, alfa=255):
    forma(s, color, lambda d: d.line([tuple(p) for p in puntos], fill=1, width=ancho), alfa)


def polar(cx=CX, cy=CY, ky=1.0):
    y, x = rejilla()
    dx, dy = x - cx, (y - cy) * ky
    return np.hypot(dx, dy), np.arctan2(dy, dx) % TAU


def aro(s, d, r, color, medio=0.8, alfa=255):
    s.mascara(np.abs(d - r) < medio, color, alfa)


def caja(s, x, y, an, al, fondo, borde, radio=4, alfa=255):
    zona = (x, y, x + an - 1, y + al - 1)
    forma(s, fondo, lambda d: d.rounded_rectangle(zona, radio, fill=1), alfa)
    forma(s, borde, lambda d: d.rounded_rectangle(zona, radio, outline=1), alfa)


def corazon(cx, cy, r):
    return [(cx + r * 0.062 * 16 * math.sin(a) ** 3,
             cy - r * 0.062 * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)))
            for a in np.linspace(0, TAU, 60)]


def corona(s, cx, cy, r, oro, sombra, joya):
    """Una corona de cinco puntas, de frente."""
    puntas = [(cx - r, cy + r * 0.55), (cx - r * 1.1, cy - r * 0.45), (cx - r * 0.55, cy + r * 0.02), (cx - r * 0.42, cy - r * 0.62),
              (cx, cy - r * 0.05), (cx, cy - r * 0.05), (cx + r * 0.42, cy - r * 0.62), (cx + r * 0.55, cy + r * 0.02),
              (cx + r * 1.1, cy - r * 0.45), (cx + r, cy + r * 0.55)]
    puntas[4:6] = [(cx - r * 0.2, cy), (cx, cy - r * 0.8), (cx + r * 0.2, cy)]
    poli(s, puntas, oro)
    trazo(s, puntas + [puntas[0]], sombra, 2)
    forma(s, sombra, lambda d: d.rectangle((cx - r * 0.94, cy + r * 0.24, cx + r * 0.94, cy + r * 0.32), fill=1))
    for dx in (-0.6, -0.2, 0.2, 0.6):
        poli(s, [(cx + dx * r, cy + r * 0.06), (cx + dx * r + 3, cy + r * 0.12 + 1), (cx + dx * r, cy + r * 0.2 + 2),
                 (cx + dx * r - 3, cy + r * 0.12 + 1)], joya)


# ================================================================ las trece
def pez():
    """El estanque: mosaico de escamas y dos carpas persiguiéndose alrededor de un nenúfar."""
    s = Lienzo(AN, AL, "10304a")
    y, x = rejilla()
    az = random.Random(20)
    for j in range(AL // 8 + 2, -2, -1):  # escamas: de abajo arriba, cada fila tapa a la siguiente
        for i in range(-1, AN // 16 + 2):
            cx, cy = i * 16 + (8 if j % 2 else 0), j * 8
            q = np.hypot(x - cx, y - cy)
            s.mascara(q < 9, az.choice(["123650", "0f2c45", "143c56", "113248"])); s.mascara((q < 9) & (q > 7.8), "1b4a66")
    d, _ = polar()
    s.mascara(d < 118, "0c2238"); aro(s, d, 118, "8a6a34", 1.2); aro(s, d, 113, "3a5a6a")
    for r in (30, 52, 74, 96):
        aro(s, d, r, "143a54")
    for giro, claro, oscuro, parche in ((0, "80402c", "54241f", "a8683c"), (math.pi, "8a7a68", "5c5048", "8a3a2c")):
        def en(t, fuera, giro=giro):
            """Un punto de la carpa: t de la cola (0) al morro (1) y cuánto se aparta de la espina."""
            g = giro + 0.2 + t * 1.9 + math.sin(t * 5.0) * 0.03
            r = 76 + math.sin(t * 5.5) * 3 + fuera
            return CX + math.cos(g) * r, CY + math.sin(g) * r

        def ancho(t):
            return 3.0 + 17.0 * math.sin(math.pi * t ** 0.8) ** 0.8 if t < 0.72 else 18.6 * math.sqrt(max(1 - ((t - 0.66) / 0.34) ** 2, 0))
        pasos = np.linspace(0, 1, 44)
        for lado in (-1, 1):  # aletas y cola
            poli(s, [en(0.62, lado * 14), en(0.5, lado * 33), en(0.42, lado * 30), en(0.47, lado * 14)], oscuro)
            poli(s, [en(0.03, 0), en(-0.14, lado * 6), en(-0.27, lado * 21), en(-0.17, lado * 16), en(-0.02, lado * 4)], oscuro)
            trazo(s, [en(0.6, lado * 16), en(0.45, lado * 30)], claro); trazo(s, [en(0.0, 0), en(-0.22, lado * 17)], claro)
        cuerpo = [en(t, ancho(t)) for t in pasos] + [en(t, -ancho(t)) for t in pasos[::-1]]
        poli(s, cuerpo, claro)
        m = Image.new("1", (AN, AL)); ImageDraw.Draw(m).polygon(cuerpo, fill=1); m = np.array(m)
        for t, f, r in ((0.2, 4, 9), (0.42, -5, 13), (0.66, 5, 12), (0.86, -2, 8)):
            px, py = en(t, f)
            s.mascara(m & (np.hypot(x - px, y - py) < r), parche)
        for t in np.linspace(0.08, 0.66, 13):
            trazo(s, [en(t, -ancho(t) * 0.8), en(t + 0.03, 0), en(t, ancho(t) * 0.8)], oscuro, 1, 150)
        trazo(s, [en(t, 0) for t in np.linspace(0.12, 0.66, 20)], oscuro, 2)
        trazo(s, cuerpo + [cuerpo[0]], "1a2230")
        for lado in (-1, 1):
            px, py = en(0.88, lado * 10)
            s.rect(px - 2, py - 2, 4, 4, "c8b890"); s.rect(px - 1, py - 1, 2, 2, "0a1018")
            trazo(s, [en(0.985, lado * 3), en(1.05, lado * 9)], oscuro)
    s.mascara(d < 17, "1f4a3a"); aro(s, d, 17, "2f6a4c")
    for i in range(8):
        trazo(s, [(CX, CY), (CX + math.cos(i * TAU / 8) * 15, CY + math.sin(i * TAU / 8) * 15)], "2a5c46")
    s.mascara(d < 5, "8a4a64")
    _luz_de_sala(s, "3a86a8", "061420"); _cenefa(s, "7a6a3c", "0a2034")
    s.guardar("arena_pez.png")


def tragaperras():
    """Tres rodillos enormes con el premio a medio caer."""
    s = Lienzo(AN, AL, "2c1430")
    y, x = rejilla()
    s.mascara((x + y) % 16 < 8, "301736"); s.mascara((x - y) % 16 == 0, "3a1c40")
    caja(s, 68, 22, 472, 212, "4c2034", "9a7434", 10); caja(s, 74, 28, 460, 200, "1c0c1e", "5c3a30", 8)
    for k, simbolo in enumerate("7c7"):
        x0 = 84 + k * 150
        caja(s, x0, 36, 140, 184, "2a1a30", "6a4a3a", 5)
        cx = x0 + 70
        for j, yy in enumerate((40, 212)):  # lo que asoma por arriba y por abajo
            caja(s, cx - 26, yy - 3, 52, 7, "3c2a3e", "3c2a3e", 2)
        s.rect(x0 + 1, 84, 138, 1, "45303e"); s.rect(x0 + 1, 172, 138, 1, "45303e")
        if simbolo == "7":
            siete = [(cx - 34, 90), (cx + 36, 90), (cx + 36, 104), (cx + 4, 166), (cx - 20, 166), (cx + 10, 110), (cx - 20, 110), (cx - 20, 118), (cx - 34, 118)]
            poli(s, [(a + 3, b + 3) for a, b in siete], "160a18"); poli(s, siete, "7c2234"); trazo(s, siete + [siete[0]], "b08438", 2)
        else:
            trazo(s, [(cx + 14, 92), (cx - 14, 128)], "3c6a3c", 3); trazo(s, [(cx + 14, 92), (cx + 22, 132)], "3c6a3c", 3)
            for a, b in ((cx - 18, 142), (cx + 24, 146)):
                forma(s, "160a18", lambda d, a=a, b=b: d.ellipse((a - 17, b - 17, a + 21, b + 21), fill=1))
                forma(s, "7c2234", lambda d, a=a, b=b: d.ellipse((a - 18, b - 18, a + 18, b + 18), fill=1))
                forma(s, "a84a50", lambda d, a=a, b=b: d.ellipse((a - 11, b - 12, a - 4, b - 5), fill=1))
            poli(s, [(cx + 14, 92), (cx + 34, 86), (cx + 42, 98), (cx + 26, 102)], "3c6a3c")
        for i in range(12):  # la curva del rodillo
            s.rect(x0 + 1, 37 + i, 138, 1, "0c0610", 150 - i * 12); s.rect(x0 + 1, 218 - i, 138, 1, "0c0610", 150 - i * 12)
    trazo(s, [(62, 128), (82, 128)], "c0923c", 3); trazo(s, [(526, 128), (546, 128)], "c0923c", 3)
    _luz_de_sala(s, "c05a88", "10060f"); _cenefa(s, "a08038", "1c0c1e")
    s.guardar("arena_tragaperras.png")


def ruleta():
    """La sala entera es una ruleta."""
    orden = [0, 32, 15, 19, 4, 21, 2, 25, 17, 34, 6, 27, 13, 36, 11, 30, 8, 23, 10, 5, 24, 16, 33, 1, 20, 14, 31, 9, 22, 18, 29, 7, 28, 12, 35, 3, 26]
    s = Lienzo(AN, AL, "3a2218")
    y, x = rejilla()
    veta = ruido(AN, AL, 40, 5)
    s.mascara((np.floor(veta * 22) % 2) == 0, "42281c")
    d, a = polar()
    s.mascara(d < 262, "2a1812"); aro(s, d, 262, "8a6430", 1.4)
    n = np.floor(a / TAU * 37).astype(int) % 37
    zona = (d < 254) & (d > 96)
    s.mascara(zona & (n % 2 == 1), "541a26"); s.mascara(zona & (n % 2 == 0), "1a121c"); s.mascara(zona & (n == 0), "1c4a38")
    linde = np.abs(((a / TAU * 37) + 0.5) % 1 - 0.5) * TAU / 37 * d
    s.mascara(zona & (linde < 0.7), "7a5a30")
    aro(s, d, 254, "a07c38", 1.0); aro(s, d, 96, "a07c38", 1.2)
    for i, numero in enumerate(orden):
        t = (i + 0.5) / 37 * TAU
        for r in (112, 198):
            px, py = CX + math.cos(t) * r, CY + math.sin(t) * r
            if r == 112 or 20 < py < AL - 20:
                cifras(s, round(px), round(py), str(numero), "a08a78", 1)
    aro(s, d, 128, "5a4028")
    s.mascara(d < 95, "2c1a14")
    s.mascara((d < 88) & (np.floor(a * 16 / TAU).astype(int) % 2 == 0), "38221a")
    aro(s, d, 88, "6a4a28"); aro(s, d, 44, "8a6430", 1.2); s.mascara(d < 43, "3e281a")
    for i in range(4):
        t = i * TAU / 4 + TAU / 8
        trazo(s, [(CX + math.cos(t) * 12, CY + math.sin(t) * 12), (CX + math.cos(t) * 62, CY + math.sin(t) * 62)], "a07c38", 4)
        px, py = CX + math.cos(t) * 64, CY + math.sin(t) * 64
        forma(s, "b8903e", lambda q, px=px, py=py: q.ellipse((px - 6, py - 6, px + 6, py + 6), fill=1))
    s.mascara(d < 14, "a07c38"); s.mascara(d < 8, "6a4a28")
    _luz_de_sala(s, "c07850", "0c0608")
    s.guardar("arena_ruleta.png")


def baccarat():
    """La mesa de la Mosca: tapete en ojo de insecto y las casillas de las dos manos."""
    s = Lienzo(AN, AL, "1a2234")
    y, x = rejilla()
    lado = 12.0
    fila = np.round(y / (lado * 0.86)).astype(int)
    mejor = np.full((AL, AN), 1e9); cual = np.zeros((AL, AN), int)
    for df in (-1, 0, 1):
        f = fila + df
        base = np.where(f % 2, lado / 2, 0)
        col = np.round((x - base) / lado)
        dist = np.hypot(x - (col * lado + base), y - f * lado * 0.86)
        m = dist < mejor
        cual = np.where(m, (col * 7 + f * 13).astype(int), cual); mejor = np.where(m, dist, mejor)
    s.mascara(cual % 5 < 2, "1d273c"); s.mascara(cual % 5 == 4, "222a46"); s.mascara(mejor > 5.7, "121828")
    d, _ = polar(ky=1.75)
    s.mascara(d < 214, "3a1424"); aro(s, d, 214, "9a7838", 1.6); aro(s, d, 206, "5a2c34"); aro(s, d, 150, "6a3a38")
    for lado_x, palo_ in ((-1, "d"), (1, "p")):
        cx = CX + lado_x * 92
        for i in (-1, 0, 1):
            px, py = cx + i * 38 - 15, CY - 24 - abs(i) * 0
            caja(s, px, py, 30, 44, "2a0e1a", "8a6a3a", 3); caja(s, px + 3, py + 3, 24, 38, "32121f", "4c2430", 2)
            _palo(s, px + 15, py + 22, palo_, "7a3a40" if palo_ == "d" else "50405a")
        caja(s, cx - 57, CY + 28, 114, 5, "6a4a30", "8a6a3a", 2)
    ojo = [(CX + math.cos(t) * 20, CY + math.sin(t) * 30) for t in np.linspace(0, TAU, 40)]
    poli(s, ojo, "5a1a2a"); trazo(s, ojo, "9a7838", 2)
    for j in range(-28, 29, 5):
        for i in range(-18, 19, 5):
            if (i / 18) ** 2 + (j / 28) ** 2 < 0.8:
                s.rect(CX + i + (2 if j // 5 % 2 else 0), CY + j, 2, 2, "8a3444")
    for sx in (-1, 1):  # las alas, bordadas a los lados
        for k, (al_, inc) in enumerate(((58, -0.55), (44, 0.5))):
            base = (CX + sx * 214, CY + inc * 20)
            ala = []
            for t in np.linspace(0, TAU, 40):
                u, v = al_ * (0.5 - 0.5 * math.cos(t)), al_ * 0.26 * math.sin(t)
                ala.append((base[0] + sx * (u * math.cos(inc) - v * math.sin(inc)), base[1] + u * math.sin(inc) + v * math.cos(inc)))
            poli(s, ala, "24405c"); trazo(s, ala, "4a7a98")
            trazo(s, [base, ala[20]], "38607c")
    _luz_de_sala(s, "8a5a9a", "080a14"); _cenefa(s, "8a7440", "101624")
    s.guardar("arena_baccarat.png")


def blackjack():
    """El salón del trono: manto de rombos, la corona en medio y las siete casillas en arco."""
    s = Lienzo(AN, AL, "3a1020")
    y, x = rejilla()
    u, v = np.abs((x % 32) - 16), np.abs((y % 32) - 16)
    s.mascara(u + v < 16, "431426"); s.mascara(np.abs(u + v - 16) < 0.6, "5a2430")
    for j in range(AL // 32 + 1):
        for i in range(AN // 32 + 1):
            _palo(s, i * 32 + 16, j * 32 + 16, "c" if (i + j) % 2 else "d", "5c1c2e")
    d, a = polar(CX, 8, 1.0)
    s.mascara((d < 236) & (d > 172), "1c0a14", 200)
    for r in (172, 236):
        aro(s, d, r, "a07c38", 1.2)
    aro(s, d, 177, "5a3828"); aro(s, d, 231, "5a3828")
    for i in range(7):
        t = math.pi * (0.5 + (i - 3) * 0.108)
        px, py = CX + math.cos(t) * 204, 8 + math.sin(t) * 204
        esquinas = []
        for dx, dy in ((-15, -21), (15, -21), (15, 21), (-15, 21)):
            g = t - math.pi / 2
            esquinas.append((px + dx * math.cos(g) - dy * math.sin(g), py + dx * math.sin(g) + dy * math.cos(g)))
        poli(s, esquinas, "2c101c"); trazo(s, esquinas + [esquinas[0]], "8a6a3a")
        cifras(s, round(px), round(py), "A" if i % 2 == 0 else "10", "7a5a44", 1)
    d, a = polar(CX, 92)
    s.mascara(d < 66, "240a16"); s.mascara((d < 64) & (np.floor(a * 24 / TAU).astype(int) % 2 == 0), "300e1c")
    aro(s, d, 66, "a07c38", 1.6); aro(s, d, 60, "5a3828")
    corona(s, CX, 86, 38, "96702f", "2a0e18", "8a2c40")
    cifras(s, CX, 126, "21", "b08a40", 2)
    _luz_de_sala(s, "b84a58", "140409"); _cenefa(s, "a07c38", "240a16")
    s.guardar("arena_blackjack.png")


def dados():
    """Cubos que suben o bajan, según se mire, con sus puntos."""
    s = Lienzo(AN, AL, "1c1a34")
    an, al = 48, 28
    az = random.Random(66)
    puntos = {1: [(0, 0)], 2: [(-1, -1), (1, 1)], 3: [(-1, -1), (0, 0), (1, 1)], 4: [(-1, -1), (1, -1), (-1, 1), (1, 1)],
              5: [(-1, -1), (1, -1), (0, 0), (-1, 1), (1, 1)], 6: [(-1, -1), (-1, 0), (-1, 1), (1, -1), (1, 0), (1, 1)]}
    for j in range(-1, AL // 42 + 2):
        for i in range(-1, AN // an + 2):
            cx, cy = i * an + (an // 2 if j % 2 else 0), j * 42
            rojo = (i * 5 + j * 3) % 7 == 0
            tonos = ("6a2438", "4c1a2e", "381224") if rojo else ("38365a", "282646", "1e1c38")
            arriba = [(cx, cy - al // 2), (cx + an // 2, cy), (cx, cy + al // 2), (cx - an // 2, cy)]
            izq = [(cx - an // 2, cy), (cx, cy + al // 2), (cx, cy + al // 2 + 28), (cx - an // 2, cy + 28)]
            der = [(cx + an // 2, cy), (cx, cy + al // 2), (cx, cy + al // 2 + 28), (cx + an // 2, cy + 28)]
            for cara, tono in ((arriba, tonos[0]), (izq, tonos[1]), (der, tonos[2])):
                poli(s, cara, tono)
            trazo(s, arriba + [arriba[0]], "4a4870" if not rojo else "843248"); trazo(s, [(cx, cy + 14), (cx, cy + 42)], "15132a")
            pip = "7a76a0" if not rojo else "b07a80"
            for u, v in puntos[az.randint(1, 6)]:
                px, py = cx + (u - v) * 7, cy + (u + v) * 4
                s.rect(px - 2, py - 1, 4, 2, pip); s.rect(px - 1, py - 1, 2, 3, pip)
            for u, v in puntos[az.randint(1, 6)]:
                s.rect(cx - 13 + u * 6, cy + 21 + v * 7 + u * 3, 2, 3, "55527c" if not rojo else "844050")
            for u, v in puntos[az.randint(1, 6)]:
                s.rect(cx + 11 + u * 6, cy + 21 + v * 7 - u * 3, 2, 3, "45426a" if not rojo else "6a3040")
    d, _ = polar()
    s.mascara(d < 60, "14122a", 150); aro(s, d, 60, "a07c38", 1.4); aro(s, d, 55, "5a5040")
    _luz_de_sala(s, "7a78c0", "080716"); _cenefa(s, "8a7440", "100e22")
    s.guardar("arena_dados.png")


def revolver():
    """Tablas de saloon y, en medio, el tambor de seis tiros."""
    s = Lienzo(AN, AL, "33211a")
    y, x = rejilla()
    az = random.Random(6)
    veta = ruido(AN, AL, 26, 9)
    for j in range(AL // 16):
        tono = az.choice(["33211a", "38251c", "2e1d18", "3c281e"])
        s.rect(0, j * 16, AN, 16, tono)
        zona = (y // 16 == j) & ((np.floor((veta + (y % 16) * 0.035) * 14) % 3) == 0)
        s.mascara(zona, "2a1a15", 130)
        s.rect(0, j * 16 + 15, AN, 1, "1c110e"); s.rect(0, j * 16, AN, 1, "483022")
        corte = az.randrange(30, 140)
        while corte < AN:
            s.rect(corte, j * 16, 1, 16, "1c110e")
            for dx in (-4, 4):
                s.rect(corte + dx, j * 16 + 4, 1, 1, "8a6a4a"); s.rect(corte + dx, j * 16 + 11, 1, 1, "8a6a4a")
            corte += az.randrange(110, 220)
    d, a = polar()
    s.mascara(d < 122, "140d12", 170)
    muesca = 6.0 * np.clip(np.cos(a * 6), 0, 1) ** 3
    cuerpo = d < 114 - muesca
    s.mascara(cuerpo, "383644"); s.mascara(cuerpo & (d > 106 - muesca), "565466")
    s.mascara(cuerpo & (np.sin(a - 0.8) < -0.72) & (d < 106), "44424f")
    aro(s, d, 104, "24222e")
    for i in range(6):
        t = i * TAU / 6 + TAU / 12
        px, py = CX + math.cos(t) * 66, CY + math.sin(t) * 66
        q, _ = polar(px, py)
        s.mascara(q < 27, "1a1822"); aro(s, q, 27, "6a6878", 1.2)
        if i != 4:  # queda un hueco sin bala
            s.mascara(q < 23, "7a5c2e"); s.mascara(q < 20, "8f6e38"); aro(s, q, 14, "6a4e28"); s.mascara(q < 8, "5c4424"); s.mascara(q < 6, "a08048")
        else:
            s.mascara(q < 23, "0c0a12")
    s.mascara(d < 24, "24222e"); aro(s, d, 24, "6a6878", 1.2)
    for i in range(10):
        t = i * TAU / 10
        trazo(s, [(CX + math.cos(t) * 10, CY + math.sin(t) * 10), (CX + math.cos(t) * 20, CY + math.sin(t) * 20)], "4a4858", 2)
    s.mascara(d < 7, "7a5c2e")
    for px, py in ((60, 60), (92, 196), (528, 70), (556, 190), (488, 214), (136, 40)):  # tiros en las tablas
        s.rect(px - 1, py - 1, 3, 3, "0c070a"); s.pon(px - 2, py, "5a4030"); s.pon(px + 2, py - 2, "5a4030"); trazo(s, [(px, py), (px + 5, py + 4)], "1c110e")
    _luz_de_sala(s, "c08a5a", "0c0608")
    s.guardar("arena_revolver.png")


def bingo():
    """Un cartón gigante, con lo que ya ha salido marcado a rotulador."""
    s = Lienzo(AN, AL, "2a1a44")
    y, x = rejilla()
    for k, r in enumerate(range(400, 0, -40)):
        d, _ = polar(ky=1.4)
        s.mascara(d < r, "2a1a44" if k % 2 else "302050")
    caja(s, 38, 20, 532, 216, "1a1030", "8a5a90", 6); caja(s, 42, 24, 524, 208, "36285a", "36285a", 4)
    az = random.Random(75)
    an, al = 58, 68
    for j in range(3):
        for i in range(9):
            x0, y0 = 43 + i * an, 26 + j * al
            tapado = (i * 2 + j * 3 + i // 3) % 5 < 2
            caja(s, x0 + 1, y0 + 1, an - 3, al - 3, "2c204a" if tapado else "463868", "1a1030" if tapado else "584a7c", 3)
            if tapado:
                _palo(s, x0 + an // 2, y0 + al // 2, "cpdt"[(i + j) % 4], "4a3a70")
                continue
            numero = i * 10 + az.randint(1, 9)
            cx, cy = x0 + an // 2 - 1, y0 + al // 2 - 1
            if az.random() < 0.45:
                q, _ = polar(cx + az.randint(-2, 2), cy + az.randint(-2, 2))
                s.mascara(q < 23, "7a2a58", 190); s.mascara((q < 23) & (q > 20), "93386a", 200)
            cifras(s, cx, cy, str(numero), "a898b8", 3)
    _luz_de_sala(s, "b878c8", "0c0616"); _cenefa(s, "9a6a98", "150c26")
    s.guardar("arena_bingo.png")


def trilero():
    """El callejón: adoquines mojados, un cartón por mesa y los tres sitios de los cubiletes."""
    s = Lienzo(AN, AL, "1c1e2c")
    az = random.Random(3)
    for j in range(AL // 10 + 1):
        x0 = -az.randrange(0, 14)
        while x0 < AN:
            an = az.choice((14, 16, 18, 20))
            caja(s, x0, j * 10, an - 1, 9, az.choice(["272a3a", "2b2e40", "242636", "2f3244"]), "20222f", 2)
            s.rect(x0 + 3, j * 10 + 1, an - 8, 1, "3a3e52")
            x0 += an
    y, x = rejilla()
    charco = ruido(AN, AL, 70, 21)
    s.mascara(charco < 0.3, "1e2c44", 190); s.mascara(np.abs(charco - 0.3) < 0.006, "44587a", 160)
    cart = [(64, 34), (300, 28), (548, 36), (544, 118), (550, 170), (316, 166), (60, 172), (66, 100)]
    poli(s, [(a + 4, b + 5) for a, b in cart], "0e0f18", 190)
    poli(s, cart, "4c3828")
    m = Image.new("1", (AN, AL)); ImageDraw.Draw(m).polygon(cart, fill=1); m = np.array(m)
    s.mascara(m & (x % 6 == 0), "463325"); s.mascara(m & (np.abs(y - 100) < 1) & ((x // 7) % 2 == 0), "3a291e")
    trazo(s, cart + [cart[0]], "6a5038"); s.mascara(m & (np.abs(x - 304) < 1), "3a291e")
    for cx in (154, 304, 454):
        q, _ = polar(cx, 100, 1.5)
        s.mascara(q < 44, "3a1a22"); aro(s, q, 44, "9a7434", 1.4); aro(s, q, 38, "5c3028")
        _palo(s, cx, 100, "d", "7a3a38")
    for a, b, alto in ((154, 304, -46), (304, 454, -46), (454, 304, 44), (304, 154, 44)):  # por dónde se cruzan
        curva = [(a + (b - a) * t, 100 + math.sin(t * math.pi) * alto * 0.95) for t in np.linspace(0.16, 0.84, 30)]
        for i in range(0, 28, 4):
            trazo(s, curva[i:i + 3], "8a7050")
        px, py = curva[-1]
        sg = 1 if b > a else -1
        trazo(s, [(px - sg * 7, py - 5 * (1 if alto < 0 else -1) - 2), (px, py), (px - sg * 8, py + 3)], "8a7050")
    for px, py in ((96, 206), (430, 220), (238, 226), (520, 200)):  # naipes tirados
        caja(s, px, py, 13, 17, "6a6470", "3a3844", 2); _palo(s, px + 6, py + 8, "cpdt"[px % 4], "5a2430" if px % 2 == 0 else "24222e")
    _luz_de_sala(s, "b0905a", "07080f")
    s.guardar("arena_trilero.png")


def cajero():
    """Un billete de la casa: guilloches, el óvalo del medio y el número de serie."""
    s = Lienzo(AN, AL, "16322c")
    y, x = rejilla()
    for k in range(9):
        onda = 128 + np.sin(x / 38.0 + k * 0.7) * (26 + k * 10) + np.sin(x / 17.0 - k * 0.4) * 9
        s.mascara(np.abs(y - onda) < 0.8, "1f4438")
        s.mascara(np.abs(y - (AL - onda)) < 0.8, "1c3e36")
    caja(s, 22, 22, AN - 44, AL - 44, "16322c", "4a7a5c", 4, 0)
    for m in (24, 28, 40):
        forma(s, "3c6a50" if m != 28 else "254c3e", lambda d, m=m: d.rectangle((m, m, AN - 1 - m, AL - 1 - m), outline=1))
    for i in range(34, AN - 34, 12):
        for yy in (34, AL - 35):
            forma(s, "2c5644", lambda d, i=i, yy=yy: d.arc((i - 7, yy - 5, i + 7, yy + 5), 0, 360, fill=1))
    d, a = polar()
    s.mascara(d < 92, "12281f")
    for k in range(3):
        r = 78 + 10 * np.sin(a * (16 + k * 6) + k)
        s.mascara(np.abs(d - r) < 1.0, ("3c6a50", "2c5644", "8a7440")[k])
    aro(s, d, 94, "5a8a64", 1.4); aro(s, d, 62, "8a7440", 1.4); s.mascara(d < 60, "1a3a30")
    s.mascara((d < 58) & (np.floor(a * 40 / TAU).astype(int) % 2 == 0), "1d4034")
    cifras(s, CX + 3, CY + 3, "$", "0c1c18", 9); cifras(s, CX, CY, "$", "8a7a44", 9)
    for cx, cy in ((92, 74), (AN - 92, 74), (92, AL - 74), (AN - 92, AL - 74)):
        q, b = polar(cx, cy)
        r = 29 + 4 * np.cos(b * 12)
        s.mascara(q < r, "12281f"); s.mascara(np.abs(q - r) < 1.0, "5a8a64"); aro(s, q, 23, "2c5644")
        cifras(s, cx, cy, "50", "7aa07a", 3)
    for cx in (176, AN - 176):
        for k in range(5):
            s.rect(cx - 22, CY - 16 + k * 8, 44 - (k * 13) % 17, 1, "3c6a50")
    _luz_de_sala(s, "7ac090", "050e0c")
    s.guardar("arena_cajero.png")


def coctelero():
    """La barra: damero de baldosas y una copa de neón en el suelo."""
    s = Lienzo(AN, AL, "1a1830")
    y, x = rejilla()
    s.mascara((x // 32 + y // 32) % 2 == 0, "26234a"); s.mascara((x % 32 == 0) | (y % 32 == 0), "121024")
    s.mascara(((x % 32 == 1) | (y % 32 == 1)) & (x % 32 > 0) & (y % 32 > 0), "322e5a")
    d, _ = polar()
    s.mascara(d < 112, "141228"); aro(s, d, 112, "7a3a78", 1.6); aro(s, d, 107, "3c2450"); aro(s, d, 116, "3c2450")
    rosa, cian, verde = "a04a8a", "3c86a0", "4a8a5a"
    copa = [(CX - 62, CY - 58), (CX + 62, CY - 58), (CX + 5, CY + 10), (CX + 5, CY + 62), (CX - 5, CY + 62), (CX - 5, CY + 10)]
    poli(s, [(CX - 46, CY - 40), (CX + 46, CY - 40), (CX + 4, CY + 8), (CX - 4, CY + 8)], "4a2050")
    trazo(s, [(CX - 46, CY - 40), (CX + 46, CY - 40)], rosa, 2)
    trazo(s, copa + [copa[0]], cian, 3)
    trazo(s, [(CX - 32, CY + 66), (CX + 32, CY + 66)], cian, 3)
    trazo(s, [(CX - 24, CY - 14), (CX + 50, CY - 78)], "9a8040", 2)
    for t in (0.35, 0.52):
        px, py = CX - 24 + 74 * t, CY - 14 - 64 * t
        forma(s, verde, lambda q, px=px, py=py: q.ellipse((px - 7, py - 6, px + 7, py + 7), fill=1)); s.rect(px + 2, py - 1, 3, 3, "8a3040")
    az = random.Random(8)
    for _ in range(14):
        px, py, r = CX + az.randint(-70, 70), CY + az.randint(-90, -66), az.randint(1, 4)
        forma(s, cian if r % 2 else rosa, lambda q, px=px, py=py, r=r: q.ellipse((px - r, py - r, px + r, py + r), outline=1))
    for i, cx in enumerate((84, 524)):  # rodajas a los lados
        q, b = polar(cx, CY)
        tono = ("7a5a2c", "4a7a48")[i]
        s.mascara(q < 40, "141228"); aro(s, q, 38, tono, 2.0); aro(s, q, 33, tono)
        s.mascara((q < 30) & (q > 5) & (np.abs((b * 8 / TAU) % 1 - 0.5) < 0.4), ("4c3a24", "2c4a38")[i])
    _luz_de_sala(s, "8a6ac8", "07060f"); _cenefa(s, "7a4a80", "0e0c1c")
    s.guardar("arena_coctelero.png")


def poker():
    """La mesa de póker vista desde arriba: canto de cuero, tapete y las cinco cartas de la mesa."""
    s = Lienzo(AN, AL, "2c1a1c")
    y, x = rejilla()
    s.mascara(((x + y) % 8 < 1) | ((x - y) % 8 < 1), "36211f")

    def ovalo(m, color, alfa=255):
        forma(s, color, lambda d: d.rounded_rectangle((m, m, AN - 1 - m, AL - 1 - m), 116 - m // 2, fill=1), alfa)
    ovalo(12, "120a0e"); ovalo(14, "4a2a20"); ovalo(17, "5c3628"); ovalo(24, "3c2019"); ovalo(29, "8a6a34"); ovalo(31, "153c30")
    m = Image.new("1", (AN, AL)); ImageDraw.Draw(m).rounded_rectangle((31, 31, AN - 32, AL - 32), 100, fill=1); m = np.array(m)
    s.mascara(m & ((x * 3 + y * 5) % 7 == 0), "184234")
    forma(s, "6a6a3c", lambda d: d.rounded_rectangle((60, 54, AN - 61, AL - 55), 76, outline=1))
    forma(s, "2a5a44", lambda d: d.rounded_rectangle((64, 58, AN - 65, AL - 59), 72, outline=1))
    for i in range(5):
        px = CX - 118 + i * 48
        caja(s, px, CY - 30, 40, 58, "10302a", "7a7440", 4); caja(s, px + 3, CY - 27, 34, 52, "14382e", "245040", 3)
        grande = "pcdtp"[i]
        for j, fila in enumerate({"p": 0}.keys()):
            _palo(s, px + 8, CY - 20, grande, "6a3038" if grande in "cd" else "2c5a48"); _palo(s, px + 31, CY + 18, grande, "6a3038" if grande in "cd" else "2c5a48")
    for i, (cx, cy) in enumerate(((118, 128), (AN - 118, 128), (CX - 90, 196), (CX + 90, 196), (CX - 90, 60), (CX + 90, 60))):
        for k, r in enumerate((11, 11, 11)):
            q, b = polar(cx + k * 9 - 9, cy + (k % 2) * 7)
            tono, canto = (("6a2434", "9a6a6a"), ("24446a", "6a86a0"), ("6a5428", "a08c5a"))[(i + k) % 3]
            s.mascara(q < r + 1, "0c1c18"); s.mascara(q < r, tono); s.mascara((q < r) & (q > 8) & (np.floor(b * 12 / TAU).astype(int) % 2 == 0), canto); aro(s, q, 6, canto)
    _luz_de_sala(s, "6ab080", "08060a")
    s.guardar("arena_poker.png")


def dueno():
    """El despacho del Dueño: mármol negro, sol de oro y el ojo de la casa, que todo lo ve."""
    s = Lienzo(AN, AL, "1a1218")
    y, x = rejilla()
    for semilla, color in ((71, "2c2028"), (83, "3a2a2c")):
        veta = np.abs(ruido(AN, AL, 60, semilla) - 0.5)
        s.mascara((veta < 0.01) & (tramado(veta) < 0.8), color)
    d, a = polar()
    rayo = np.floor(a * 36 / TAU).astype(int) % 2 == 0
    s.mascara(rayo & (d > 108), "241418"); s.mascara(rayo & (d > 108) & (tramado(d) > 0.5) & (d < 230), "321a1c")
    borde = np.abs(((a * 36 / TAU) + 0.5) % 1 - 0.5) * TAU / 36 * d
    s.mascara((d > 108) & (borde < 0.6), "5a4024")
    s.mascara(d < 108, "2c0c16")
    for r, color, g in ((108, "b08a3c", 1.8), (102, "5a3a24", 0.8), (84, "8a6630", 1.0)):
        aro(s, d, r, color, g)
    for i in range(24):
        t = i * TAU / 24
        px, py = round(CX + math.cos(t) * 93), round(CY + math.sin(t) * 93)
        if i % 2 == 0:
            _palo(s, px, py, "cpdt"[(i // 2) % 4], "a88238")
        else:
            s.rect(px - 1, py - 1, 2, 2, "6a4a28")
    s.mascara(d < 82, "200912"); s.mascara((d < 80) & (np.floor(a * 60 / TAU).astype(int) % 2 == 0), "270b16")
    triangulo = [(CX, CY - 72), (CX + 64, CY + 40), (CX - 64, CY + 40)]
    poli(s, triangulo, "3a1a18"); trazo(s, triangulo + [triangulo[0]], "b08a3c", 3)
    dentro = [(CX, CY - 60), (CX + 54, CY + 34), (CX - 54, CY + 34)]
    trazo(s, dentro + [dentro[0]], "6a4a28")
    ojo = [(CX + t * 36, CY + 6 - 18 * (1 - t * t)) for t in np.linspace(-1, 1, 30)] + \
          [(CX + t * 36, CY + 6 + 16 * (1 - t * t)) for t in np.linspace(1, -1, 30)]
    poli(s, ojo, "7a6a5c"); trazo(s, ojo + [ojo[0]], "c09844", 2)
    q, b = polar(CX, CY + 5)
    s.mascara(q < 14, "7a1e2e"); s.mascara((q < 13) & (np.floor(b * 20 / TAU).astype(int) % 2 == 0), "5a1424"); aro(s, q, 14, "2a0c14"); s.mascara(q < 6, "0c0508")
    s.rect(CX - 5, CY - 3, 3, 3, "c8b8a0")
    for sx in (-1, 1):
        corona(s, CX + sx * 220, CY, 26, "7a5a2a", "1a0c10", "7a2436")
    _luz_de_sala(s, "c06a50", "060304"); _cenefa(s, "a07c38", "100a0c")
    s.guardar("arena_dueno.png")


if __name__ == "__main__":
    for arena in (pez, tragaperras, ruleta, baccarat, blackjack, dados, revolver, bingo, trilero, cajero, coctelero, poker, dueno):
        arena()
