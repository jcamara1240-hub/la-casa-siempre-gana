"""Los retratos grandes de la presentación de los jefes (scripts/cinematica_jefe.gd).

Cada jefe es una tira de FOTOGRAMAS dibujados con el mismo código y un parámetro "g" que va de 0 (te
mira) a 1 (hace lo suyo: muerde, dispara, saca el póker...). Los personajes son un busto con otros
colores. Pixel art a tamaño real, colores planos, luz desde la izquierda y contraluz por la derecha.

Uso:  python tools/generar_retratos.py [id ...]
"""
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

RAIZ = Path(__file__).resolve().parent.parent
SALIDA = RAIZ / "assets/retratos"
AN, AL = 320, 300
FOTOGRAMAS = 10
COLUMNAS = 5

NEGRO, NOCHE, MORADO, LILA = "14101e", "2a1f3d", "4a3466", "7f5aa6"
VINO, ROJO, NARANJA, ORO, CREMA = "8f2340", "d63d4f", "f0813c", "f7c64a", "f7ecd2"
VERDE, MENTA, AZUL, CIELO, GRIS, BLANCO = "2e8b6b", "6ccf94", "2e6fb0", "6fc3e8", "a89a8e", "ffffff"
# (sombra, base, luz) de cada material
PIEL = ("b0502c", "f0813c", "ffb070")
TRAJE = ("2a1f3d", "4a3466", "7f5aa6")
METAL = ("5c5468", "a89a8e", "e4dccb")
LATON = ("a8642c", "f7c64a", "ffe9a0")
GRANA = ("5a1430", "8f2340", "d63d4f")
SANGRE = ("8f2340", "d63d4f", "ff7a78")
PAPEL = ("c8b498", "f7ecd2", "ffffff")
TINTA = ("0c0812", "1c1628", "3c3054")
FIELTRO = ("1c5a4a", "2e8b6b", "6ccf94")


def rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def mueve(m, dx, dy):
    dx, dy = int(round(dx)), int(round(dy))
    s = np.zeros_like(m)
    h, w = m.shape
    s[max(dy, 0):h + min(dy, 0), max(dx, 0):w + min(dx, 0)] = \
        m[max(-dy, 0):h + min(-dy, 0), max(-dx, 0):w + min(-dx, 0)]
    return s


def engorda(m, n):
    for i in range(n):
        o = m.copy()
        o[1:] |= m[:-1]
        o[:-1] |= m[1:]
        o[:, 1:] |= m[:, :-1]
        o[:, :-1] |= m[:, 1:]
        if i % 2:
            o[1:, 1:] |= m[:-1, :-1]
            o[:-1, :-1] |= m[1:, 1:]
            o[1:, :-1] |= m[:-1, 1:]
            o[:-1, 1:] |= m[1:, :-1]
        m = o
    return m


def gira(p, c, a):
    s, k = math.sin(a), math.cos(a)
    x, y = p[0] - c[0], p[1] - c[1]
    return (c[0] + x * k - y * s, c[1] + x * s + y * k)


def mezcla(a, b, t):
    return a + (b - a) * t


def suave(t):
    t = min(max(t, 0.0), 1.0)
    return t * t * (3 - 2 * t)


class Retrato:
    def __init__(self):
        self.a = np.zeros((AL, AN, 4), np.uint8)

    # -------------------------------------------------- formas (máscaras)
    @staticmethod
    def forma(pinta):
        im = Image.new("1", (AN, AL))
        pinta(ImageDraw.Draw(im))
        return np.array(im)

    def elipse(self, x, y, rx, ry):
        return self.forma(lambda d: d.ellipse([x - rx, y - ry, x + rx, y + ry], fill=1))

    def poli(self, *p):
        return self.forma(lambda d: d.polygon([tuple(q) for q in p], fill=1))

    def caja(self, x, y, an, al, r=0):
        if r:
            return self.forma(lambda d: d.rounded_rectangle([x, y, x + an - 1, y + al - 1], r, fill=1))
        return self.forma(lambda d: d.rectangle([x, y, x + an - 1, y + al - 1], fill=1))

    def capsula(self, p, q, r, r2=None):
        r2 = r if r2 is None else r2
        a = math.atan2(q[1] - p[1], q[0] - p[0]) + math.pi / 2
        c, s = math.cos(a), math.sin(a)
        return (self.elipse(*p, r, r) | self.elipse(*q, r2, r2)
                | self.poli((p[0] + c * r, p[1] + s * r), (q[0] + c * r2, q[1] + s * r2),
                            (q[0] - c * r2, q[1] - s * r2), (p[0] - c * r, p[1] - s * r)))

    def girada(self, x, y, an, al, a):
        """Un rectángulo centrado en (x, y) y girado."""
        return self.poli(*[gira((x + i * an / 2, y + j * al / 2), (x, y), a)
                           for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))])

    # -------------------------------------------------- color
    def tinta(self, m, color, alfa=255):
        k = alfa / 255.0
        self.a[m, :3] = (self.a[m, :3] * (1 - k) + np.array(rgb(color)) * k).astype(np.uint8)
        self.a[m, 3] = np.maximum(self.a[m, 3], alfa)

    def pieza(self, m, tonos, borde=2, sombra=(-7, -8), luz=(3, 4)):
        """Un volumen: contorno, base, sombra abajo a la derecha y luz arriba a la izquierda."""
        if borde:
            self.tinta(engorda(m, borde), NEGRO)
        self.tinta(m, tonos[1])
        if sombra:
            self.tinta(m & ~mueve(m, *sombra), tonos[0])
        if luz:
            self.tinta(m & ~mueve(m, *luz), tonos[2])

    def linea(self, p, q, color, g=2):
        self.tinta(self.forma(lambda d: d.line([tuple(p), tuple(q)], fill=1, width=g)), color)

    def trazo(self, puntos, color, g=2):
        self.tinta(self.forma(lambda d: d.line([tuple(p) for p in puntos], fill=1, width=g, joint="curve")), color)

    # -------------------------------------------------- caras
    def ojo(self, x, y, rx, ry, ceja, iris=ROJO, mira=(-0.3, 0.15), blanco=CREMA, r=None, cierre=0.35):
        """Ojo enfadado: la ceja lo corta en diagonal. ceja > 0: cae hacia la derecha (ojo izquierdo)."""
        r = r or ry * 0.55
        m = self.elipse(x, y, rx, ry)
        alto = y - ry * (1 - 2 * cierre)
        bajo = self.poli((x - rx - 9, alto - ceja), (x + rx + 9, alto + ceja), (x + rx + 9, AL), (x - rx - 9, AL))
        m &= bajo
        self.tinta(engorda(m, 2), NEGRO)
        self.tinta(m, blanco)
        self.tinta(m & ~mueve(m, 0, 4), GRIS)
        ix, iy = x + mira[0] * rx, y + ry * (mira[1] + 0.12)
        self.tinta(self.elipse(ix, iy, r, r) & m, iris)
        self.tinta(self.elipse(ix, iy, r * 0.5, r * 0.62) & m, NEGRO)
        self.tinta(self.elipse(ix - r * 0.4, iy - r * 0.35, max(r * 0.2, 1), max(r * 0.2, 1)) & m, BLANCO)

    def ceja(self, x, y, an, inclina, g=8, color=NEGRO):
        self.tinta(self.poli((x - an, y - inclina - g / 2), (x + an, y + inclina - g / 2),
                             (x + an * 0.9, y + inclina + g / 2), (x - an * 0.8, y - inclina + g / 2)), color)

    def boca(self, m, dientes=8, alto=10, abajo=True, color=CREMA, fondo="3a0a1c", picos=True):
        """Boca abierta con dientes: m es el hueco."""
        self.tinta(engorda(m, 3), NEGRO)
        self.tinta(m, fondo)
        ys, xs = np.where(m)
        if len(xs) == 0:
            return
        x0, x1 = xs.min(), xs.max()
        paso = (x1 - x0 + 1) / dientes
        for i in range(dientes):
            for arriba in ((True, False) if abajo else (True,)):
                col = m[:, int(min(x0 + (i + 0.5) * paso, x1))]
                fila = np.where(col)[0]
                if len(fila) == 0:
                    continue
                y = fila.min() if arriba else fila.max()
                s = 1 if arriba else -1
                largo = min(alto, len(fila) * 0.55)
                a, b = x0 + i * paso, x0 + (i + 1) * paso
                if picos:
                    d = self.poli((a, y - s * 12), (b, y - s * 12), (b, y), ((a + b) / 2, y + s * largo), (a, y))
                else:
                    d = self.poli((a + 1, y - s * 12), (b - 1, y - s * 12), (b - 1, y + s * largo), (a + 1, y + s * largo))
                self.tinta(d & m, color)
                self.tinta(d & ~mueve(d, -2, 0) & m, GRIS)

    # -------------------------------------------------- cosas
    def palo(self, x, y, t, cual, color):
        if cual == "d":
            m = self.poli((x, y - t), (x + t * 0.75, y), (x, y + t), (x - t * 0.75, y))
        elif cual == "c":
            m = (self.elipse(x - t * 0.45, y - t * 0.3, t * 0.52, t * 0.52) | self.elipse(x + t * 0.45, y - t * 0.3, t * 0.52, t * 0.52)
                 | self.poli((x - t * 0.92, y - t * 0.05), (x + t * 0.92, y - t * 0.05), (x, y + t)))
        elif cual == "p":
            m = (self.elipse(x - t * 0.45, y + t * 0.25, t * 0.5, t * 0.5) | self.elipse(x + t * 0.45, y + t * 0.25, t * 0.5, t * 0.5)
                 | self.poli((x - t * 0.9, y + t * 0.05), (x + t * 0.9, y + t * 0.05), (x, y - t))
                 | self.poli((x, y), (x + t * 0.4, y + t), (x - t * 0.4, y + t)))
        else:
            m = (self.elipse(x - t * 0.5, y + t * 0.2, t * 0.48, t * 0.48) | self.elipse(x + t * 0.5, y + t * 0.2, t * 0.48, t * 0.48)
                 | self.elipse(x, y - t * 0.45, t * 0.48, t * 0.48) | self.poli((x, y), (x + t * 0.4, y + t), (x - t * 0.4, y + t)))
        self.tinta(m, color)

    def naipe(self, x, y, an, al, a, cual="p", letra=None, dorso=False):
        m = self.girada(x, y, an, al, a)
        self.pieza(m, GRANA if dorso else PAPEL, 2, (-3, -3), (1, 1))
        if dorso:
            self.tinta(self.girada(x, y, an - 9, al - 9, a), ORO)
            self.tinta(self.girada(x, y, an - 12, al - 12, a), VINO)
            self.palo(x, y, an * 0.22, "d", ORO)
            return
        color = ROJO if cual in "cd" else NEGRO
        self.palo(x, y, an * 0.26, cual, color)
        for s in (-1, 1):
            e = gira((x + s * an * 0.34, y + s * al * 0.36), (x, y), a)
            self.palo(*e, an * 0.1, cual, color)

    def moneda(self, x, y, r, giro=0.0):
        rx = max(r * abs(math.cos(giro)), 1.5)
        self.pieza(self.elipse(x, y, rx, r), LATON, 2, (-2, -2), (1, 1))
        if rx > r * 0.5:
            self.tinta(self.elipse(x, y, rx * 0.6, r * 0.6) & ~self.elipse(x, y, rx * 0.4, r * 0.42), "a8642c")

    def mano(self, x, y, a, t=1.0, tonos=PAPEL, abierta=1.0, lado=1):
        """Mano de dibujos: a es hacia donde apuntan los dedos."""
        def en(u, v):
            return gira((x + u * t, y + v * t * lado), (x, y), a)
        for i, v in enumerate((-13, -4.5, 4.5, 13)):
            largo = mezcla(14, 34 - abs(i - 1.4) * 4, abierta)
            self.pieza(self.capsula(en(8, v), en(8 + largo, v * mezcla(1.0, 1.5, abierta)), 5.5 * t), tonos, 2, (-2, -3), (1, 1))
        self.pieza(self.capsula(en(-8, 0), en(6, 0), 18 * t), tonos, 2, (-4, -5), (2, 2))
        self.pieza(self.capsula(en(-4, -12), en(mezcla(10, 14, abierta), mezcla(-14, -30, abierta)), 6 * t), tonos, 2, (-2, -3), (1, 1))

    def humo(self, x, y, t, n=5):
        for i in range(n):
            k = (i / n + t) % 1.0
            r = 3 + 9 * k
            self.tinta(self.elipse(x + math.sin(k * 7 + i) * 7 + k * 14, y - k * 62, r, r * 0.8), "c8c0d4", int(120 * (1 - k)))

    def contraluz(self, color, an=3):
        """El filo de color por la derecha y por arriba: despega la figura del fondo."""
        m = self.a[..., 3] > 200
        dentro = m & ~engorda(~m, 2)
        filo = dentro & ~mueve(dentro, -an, 2)
        self.tinta(filo, color, 150)


# ================================================================ los jefes
def pez(g):
    r = Retrato()
    abre = suave(g)
    b = -6 * math.sin(g * math.pi)
    # Cola y aletas de atrás
    r.pieza(r.poli((250, 150), (318, 70 - 20 * abre), (300, 150), (318, 236 + 14 * abre)), ("a8501c", NARANJA, "ffb070"))
    for i in range(4):
        r.linea((262, 142 + i * 7), (308, 100 + i * 32), "a8501c", 2)
    r.pieza(r.poli((110, 62), (150, 6), (196, 22), (236, 74)), ("a8501c", NARANJA, "ffb070"))
    for x in (140, 164, 188, 210):
        r.linea((x, 62), (x + 6, 26), "a8501c", 2)
    # Cuerpo, con la boca recortada
    cuerpo = r.elipse(160 + 4 * abre, 152 + b, 118, 100 + 6 * abre)
    cx, cy = 62, 176 + b
    hueco = r.poli((-20, cy - 12 - 60 * abre), (cx + 34, cy - 18 - 30 * abre), (cx + 66, cy), (cx + 34, cy + 10 + 46 * abre), (-20, cy + 14 + 84 * abre))
    r.pieza(cuerpo, SANGRE, 3, (-12, -14), (4, 5))
    r.tinta(cuerpo & r.elipse(176, 236 + b, 110, 62), NARANJA)
    r.tinta(cuerpo & r.elipse(176, 246 + b, 100, 52), "ffb070")
    for f in range(6):
        for k in range(6):
            x, y = 140 + k * 21 + (f % 2) * 10, 84 + f * 18 + b
            m = (r.elipse(x, y, 9, 9) & ~r.elipse(x - 3, y, 9, 9)) & cuerpo & ~r.elipse(110, 110, 52, 50)
            r.tinta(m, VINO)
    r.boca(hueco & cuerpo, 7, 14 + 16 * abre, fondo="2a0616")
    if abre > 0.25:
        r.tinta(r.elipse(cx + 26, cy + 22 * abre, 26, 9 * abre) & hueco & cuerpo, ROJO)
    # Labios
    for s, d in ((-1, 18 + 30 * abre), (1, 10 + 46 * abre)):
        r.trazo([(cx + 66, cy), (cx + 34, cy + s * d), (cx - 12 + 34 * abre * (s > 0), cy + s * (d + 6 * abre))], NEGRO, 10)
        r.trazo([(cx + 64, cy), (cx + 34, cy + s * d), (cx - 11 + 34 * abre * (s > 0), cy + s * (d + 6 * abre))], NARANJA, 6)
    # Ojo enorme
    r.tinta(r.elipse(118, 104 + b, 42, 40), NEGRO)
    r.tinta(r.elipse(118, 104 + b, 39, 37), CREMA)
    r.tinta(r.elipse(118, 104 + b, 39, 37) & ~r.elipse(114, 100 + b, 39, 37), GRIS)
    p = mezcla(17, 9, abre)
    r.tinta(r.elipse(104, 108 + b, p + 5, p + 5), ORO)
    r.tinta(r.elipse(104, 108 + b, p * 0.7, p), NEGRO)
    r.tinta(r.elipse(98, 100 + b, 4, 4), BLANCO)
    r.pieza(r.poli((66, 74 + b + 8 * abre), (156, 52 + b), (164, 72 + b), (74, 98 + b + 8 * abre)), GRANA, 3, (-2, -4), (1, 2))
    # Aleta
    a = 0.5 + 0.5 * math.sin(g * math.pi * 3)
    r.pieza(r.poli((172, 188 + b), (206, 170 + b), (258, 178 + b - 30 * a), (246, 204 + b - 26 * a), (254, 232 + b - 24 * a), (200, 218 + b)), ("a8501c", NARANJA, "ffb070"))
    r.contraluz(CIELO)
    return r


def _rodillo(r, x, y, an, al, fase, fijo):
    m = r.caja(x, y, an, al)
    r.tinta(engorda(m, 2), NEGRO)
    r.tinta(m, CREMA)
    if fijo:
        cy = y + al / 2
        r.tinta(r.poli((x + 6, cy - 21), (x + an - 6, cy - 21), (x + an - 6, cy - 11), (x + an / 2 + 2, cy + 21), (x + an / 2 - 9, cy + 21), (x + an - 18, cy - 10), (x + 6, cy - 10)) & m, ROJO)
    else:
        for k in range(-1, 3):
            yy = y + ((k * 30 + fase * 90) % 90) - 14
            r.tinta(r.caja(x + 6, yy, an - 12, 13) & m, (ROJO, ORO, VERDE)[k % 3])
            r.tinta(r.caja(x + 10, yy - 5, an - 20, 3) & m, GRIS)
    r.tinta(m & ~mueve(m, 0, 7), "8c7c6c")
    r.tinta(m & ~mueve(m, 0, -7), "8c7c6c")


def tragaperras(g):
    r = Retrato()
    t = suave((g - 0.35) / 0.65)
    # Palanca
    py = mezcla(66, 176, suave(g / 0.45)) if g < 0.6 else mezcla(176, 90, suave((g - 0.6) / 0.4))
    r.pieza(r.capsula((272, 186), (296, py + 8), 6), METAL)
    r.pieza(r.elipse(297, py, 15, 15), SANGRE, 3, (-4, -5), (3, 3))
    r.pieza(r.caja(252, 172, 28, 34, 5), METAL)
    # Mueble
    r.pieza(r.poli((44, 70), (256, 70), (266, 300), (34, 300)), GRANA, 3, (-12, 0), (5, 3))
    r.pieza(r.caja(58, 10, 184, 60, 16), LATON, 3, (-6, -8), (3, 4))
    r.tinta(r.caja(70, 22, 160, 36, 8), NEGRO)
    n = int(g * 9)
    for i in range(7):
        r.palo(88 + i * 21, 40, 9, "dcdpdcd"[i], ORO if (i + n) % 2 else ROJO)
    for i in range(10):
        for x in (50, 250):
            r.tinta(r.elipse(x, 86 + i * 21, 4, 4), ORO if (i + n) % 2 else CREMA)
    # Los rodillos son los ojos; la ceja es el propio mueble
    r.tinta(r.caja(68, 88, 164, 72, 6), NEGRO)
    for i in range(3):
        _rodillo(r, 76 + i * 51, 96, 46, 56, g * 3 + i * 0.3, g > 0.35 + i * 0.18)
    r.pieza(r.poli((60, 78), (150, 108), (240, 78), (240, 94), (150, 126), (60, 94)), GRANA, 2, (-2, -4), (0, 2))
    # Bocaza
    alto = 20 + 52 * t
    m = r.poli((66, 186), (234, 186), (222, 190 + alto), (78, 190 + alto))
    r.boca(m, 9, 17, color=CREMA, picos=False)
    if t > 0.1:
        for i in range(14):
            k = (i * 0.618 + t) % 1.0
            r.moneda(86 + (i * i * 31) % 132, 200 + k * (alto + 34), 9, i * 1.7 + g * 9)
    r.contraluz(ORO)
    return r


def ruleta(g):
    r = Retrato()
    cx, cy, R = 160, 152, 140
    giro = g * g * 5.2
    r.pieza(r.elipse(cx, cy, R, R), ("8a4a1c", "c8823c", "ffd070"), 3, (-9, -11), (5, 6))
    for i in range(16):
        a = giro * 0.3 + i * math.tau / 16
        r.tinta(r.elipse(cx + math.cos(a) * 131, cy + math.sin(a) * 131, 4, 4), CREMA if i % 2 else ORO)
    r.tinta(r.elipse(cx, cy, 122, 122), NEGRO)
    n = 18
    for i in range(n):
        a0, a1 = giro + i * math.tau / n, giro + (i + 1) * math.tau / n
        am = (a0 + a1) / 2
        q = r.poli((cx, cy), *[(cx + math.cos(a0 + (a1 - a0) * k / 4) * 119, cy + math.sin(a0 + (a1 - a0) * k / 4) * 119) for k in range(5)])
        claro = math.cos(am + 2.3) > 0.2
        r.tinta(q, VERDE if i == 0 else ((ROJO if claro else "b02a44") if i % 2 else ("342848" if claro else "1c1628")))
        r.linea((cx, cy), (cx + math.cos(a0) * 119, cy + math.sin(a0) * 119), ORO, 2)
    r.tinta(r.elipse(cx, cy, 86, 86) & ~r.elipse(cx, cy, 83, 83), ORO)
    # Cara de oro en el centro
    r.pieza(r.elipse(cx, cy, 70, 70), LATON, 3, (-9, -10), (5, 6))
    for s in (-1, 1):
        r.ojo(cx + s * 27, cy - 14, 18, 17, -s * -9, ROJO, (-0.25, 0.1), r=7 - 2 * g, cierre=0.32)
        r.ceja(cx + s * 27, cy - 34, 23, 11 * (1 if s < 0 else -1), 9, "8a4a1c")
    ab = 6 + 26 * suave(g * 1.2)
    r.boca(r.poli((cx - 38, cy + 18), (cx, cy + 26 - ab * 0.1), (cx + 38, cy + 18), (cx + 26, cy + 24 + ab), (cx - 26, cy + 24 + ab)), 8, 11)
    # La bola
    a = -g * 9.0 - 2.2
    for k in range(5, -1, -1):
        q = a + k * 0.09
        r.tinta(r.elipse(cx + math.cos(q) * 104, cy + math.sin(q) * 104, 10 - k, 10 - k), BLANCO, 255 - k * 45)
    r.pieza(r.elipse(cx + math.cos(a) * 104, cy + math.sin(a) * 104, 10, 10), PAPEL, 2, (-3, -3), (1, 1))
    r.contraluz(ROJO)
    return r


def baccarat(g):
    r = Retrato()
    al = math.sin(g * math.pi * 5)
    # Alas
    for s in (-1, 1):
        for k, (dx, dy) in enumerate(((148, -34), (128, 34))):
            punta = (160 + s * dx, 128 + dy - 40 * al * (1 - k * 0.5))
            m = r.capsula((160 + s * 40, 134 + k * 14), punta, 14, 34 - k * 8)
            r.tinta(engorda(m, 2), NEGRO)
            r.tinta(m, "4c8cc0")
            r.tinta(m & ~mueve(m, 5, 6), CIELO)
            for q in (-14, 2, 16):
                r.linea((160 + s * 44, 136 + k * 14), (punta[0], punta[1] + q), "2e6fb0", 2)
    # Cuerpo de esmoquin
    r.pieza(r.poli((96, 196), (224, 196), (262, 300), (58, 300)), TINTA, 3)
    r.pieza(r.poli((134, 196), (186, 196), (160, 292)), PAPEL, 2, (-4, 0), (2, 0))
    for y in (238, 260):
        r.tinta(r.elipse(160, y, 3, 3), NEGRO)
    # Cabeza y ojos compuestos
    r.pieza(r.elipse(160, 140, 60, 62), TINTA, 3, (-6, -8), (4, 5))
    for i in range(5):
        r.linea((144 + i * 8, 84), (138 + i * 11, 62 - (i % 2) * 6), NEGRO, 3)
    for s in (-1, 1):
        m = r.elipse(160 + s * 47, 112, 46, 54)
        r.pieza(m, SANGRE, 3, (-9, -10), (4, 5))
        for f in range(12):
            for k in range(9):
                x, y = 160 + s * 47 - 44 + k * 11 + (f % 2) * 5, 62 + f * 9.5
                r.tinta(r.elipse(x, y, 5, 5) & ~r.elipse(x, y, 3.6, 3.6) & m, VINO)
        r.tinta(r.elipse(160 + s * 47 - 17, 86, 11, 13) & m, "ff9a98")
        r.tinta(r.elipse(160 + s * 47 - 19, 83, 6, 7) & m, BLANCO)
        r.pieza(r.poli((160 + s * 8, 104), (160 + s * 96, 62), (160 + s * 98, 78), (160 + s * 12, 118)), TINTA, 1, None, (0, 2))
    # Trompa y pinzas
    ab = 9 * suave(g)
    for s in (-1, 1):
        r.pieza(r.poli((160 + s * 5, 164), (160 + s * (22 + ab), 172), (160 + s * (10 + ab), 200), (160 + s * (2 + ab * 0.4), 186)), METAL, 2, (-2, -2), (1, 1))
    for s in (-1, 1):
        r.pieza(r.poli((160, 208), (160 + s * 38, 192), (160 + s * 38, 226)), SANGRE, 2, (-3, -4), (2, 2))
    r.pieza(r.caja(152, 200, 17, 17, 4), LATON, 2, (-2, -2), (1, 1))
    # El abanico que abre
    n = 6
    ap = suave(g * 1.3)
    for i in range(n):
        a = (i - (n - 1) / 2) * 0.26 * ap - 0.35
        x, y = 74 + math.sin(a) * 58, 262 - math.cos(a) * 58
        r.naipe(x, y, 42, 60, a, "pcdt"[i % 4], dorso=g < 0.25)
    r.mano(72, 272, -1.3, 0.95, PAPEL, 0.15)
    r.contraluz(LILA)
    return r


def blackjack(g):
    r = Retrato()
    t = suave(g)
    # La espada, por detrás; sube y cae
    a = mezcla(-0.5, -1.25, suave(g / 0.6)) if g < 0.6 else mezcla(-1.25, 0.35, suave((g - 0.6) / 0.4))
    mx, my = 262, 214 - 30 * math.sin(g * math.pi)
    def en(u, v):
        return gira((mx + v, my - u), (mx, my), a)
    # El naipe del que sale
    r.pieza(r.caja(26, 16, 268, 330, 14), PAPEL, 3, (-6, 0), (3, 3))
    r.tinta(r.caja(36, 26, 248, 330, 9) & ~r.caja(40, 30, 240, 330, 7), ROJO)
    for x, y in ((56, 52), (264, 52)):
        r.palo(x, y, 14, "c", ROJO)
    # Manto
    r.pieza(r.poli((66, 226), (254, 226), (312, 300), (8, 300)), GRANA, 3, (-8, -6), (4, 4))
    r.pieza(r.poli((82, 222), (238, 222), (276, 262), (44, 262)), PAPEL, 2, (-4, -6), (2, 2))
    for i in range(9):
        r.tinta(r.poli((62 + i * 24, 236 + (i % 2) * 9), (66 + i * 24, 250 + (i % 2) * 9), (58 + i * 24, 250 + (i % 2) * 9)), NEGRO)
    # Pelo y cara
    r.pieza(r.poli((74, 110), (246, 110), (256, 214), (64, 214)), ("6c6474", GRIS, CREMA), 3)
    r.pieza(r.poli((92, 92), (228, 92), (226, 184), (196, 222), (124, 222), (94, 184)), PIEL, 3)
    # Barba
    r.pieza(r.poli((88, 168), (120, 176), (160, 168), (200, 176), (232, 168), (222, 226), (190, 262), (160, 284 + 6 * t), (130, 262), (98, 226)), ("8c8494", "d8d0c8", BLANCO), 3, (-6, -8), (2, 3))
    for i in range(7):
        r.linea((112 + i * 16, 206), (130 + i * 10, 256), "8c8494", 2)
    r.boca(r.poli((132, 196), (188, 196), (182, 204 + 24 * t), (138, 204 + 24 * t)), 6, 9)
    r.pieza(r.poli((160, 178), (112, 184), (100, 200), (150, 196)), PAPEL, 2, (-2, -3), (1, 1))
    r.pieza(r.poli((160, 178), (208, 184), (220, 200), (170, 196)), PAPEL, 2, (-2, -3), (1, 1))
    r.pieza(r.poli((152, 136), (168, 136), (178, 178), (144, 178)), PIEL, 2, (-4, -3), (2, 1))
    for s in (-1, 1):
        r.ojo(160 + s * 33, 138, 21, 16, 8 * -s, ORO if t < 0.7 else ROJO, (-0.2, 0.05), r=8, cierre=0.36)
        r.ceja(160 + s * 34, 121, 29, 10 * -s, 12, "d8d0c8")
    # Corona
    r.pieza(r.poli((82, 98), (72, 34), (108, 66), (124, 18), (160, 58), (196, 18), (212, 66), (248, 34), (238, 98)), LATON, 3, (-7, -8), (3, 4))
    for x, y in ((72, 32), (124, 16), (196, 16), (248, 32)):
        r.pieza(r.elipse(x, y, 8, 8), SANGRE, 2, (-2, -2), (1, 1))
    for i, x in enumerate((104, 132, 160, 188, 216)):
        r.palo(x, 84, 8, "d", (ROJO, AZUL)[i % 2])
    # La hoja
    r.pieza(r.poli(en(24, -11), en(168, -8), en(192, 0), en(168, 8), en(24, 11)), METAL, 3, (-3, -3), (2, 2))
    r.linea(en(28, 0), en(176, 0), "e4dccb", 3)
    r.pieza(r.capsula(en(20, -30), en(20, 30), 7), LATON, 2, (-3, -3), (1, 2))
    r.pieza(r.capsula(en(14, 0), en(-22, 0), 7), GRANA, 2, (-2, -2), (1, 1))
    r.mano(*en(-3, 0), a - 0.2, 0.9, PIEL, 0.0)
    r.contraluz(MENTA)
    return r


def _cubo(r, cx, cy, t, a, cara, tonos=PAPEL):
    """Un dado en perspectiva: cara de frente, tapa y costado."""
    def p(u, v):
        return gira((cx + u * t, cy + v * t), (cx, cy), a)
    f = 0.38
    r.pieza(r.poli(p(-1, -1), p(-1 + f, -1 - f), p(1 + f, -1 - f), p(1, -1)), ("e4d8c0", BLANCO, BLANCO), 3, None, None)
    r.pieza(r.poli(p(1, -1), p(1 + f, -1 - f), p(1 + f, 1 - f), p(1, 1)), ("8c7c6c", "b8a88c", "c8b498"), 3, None, None)
    r.pieza(r.poli(p(-1, -1), p(1, -1), p(1, 1), p(-1, 1)), tonos, 3, (-7, -8), (3, 4))
    for u, v in ((-0.35, -1.2), (0.2, -1.2), (0.75, -1.2)):
        r.tinta(r.elipse(*p(u, v), t * 0.12, t * 0.07), ROJO)
    for v in (-0.65, 0.4):
        r.tinta(r.elipse(*p(1.19, v), t * 0.07, t * 0.13), VINO)
    cara(p)


def dados(g):
    r = Retrato()
    golpe = suave((g - 0.55) / 0.25) if g > 0.55 else 0.0
    sube = math.sin(min(g / 0.7, 1.0) * math.pi) * 46

    def pequeno(p):
        for u, v in ((-0.5, -0.5), (0.5, 0.5), (0, 0), (0.5, -0.5), (-0.5, 0.5)):
            r.tinta(r.elipse(*p(u, v), 9, 9), ROJO)
    _cubo(r, 234, 78 - sube * 0.4, 40, 0.35 + g * 3.0, pequeno)

    def cara(p):
        t = 92
        for u, v in ((-0.7, -0.7), (0.7, -0.7), (-0.76, 0.72), (0.76, 0.72)):
            m = r.elipse(*p(u, v), 14, 14)
            r.tinta(m, ROJO)
            r.tinta(m & ~mueve(m, 3, 3), VINO)
        for s in (-1, 1):
            x, y = p(s * 0.36, -0.2)
            r.ojo(x, y, 25, 22, 11 * -s, ROJO, (-0.25, 0.1), r=11 - 4 * g, blanco=ORO, cierre=0.36)
            r.ceja(*p(s * 0.37, -0.5), 33, 13 * -s, 12)
        ab = 0.06 + 0.42 * suave(g)
        r.boca(r.poli(p(-0.56, 0.3), p(-0.2, 0.36), p(0.2, 0.36), p(0.56, 0.3), p(0.42, 0.36 + ab), p(-0.42, 0.36 + ab)), 8, 15)
        if golpe:  # las grietas
            for q in (((-0.95, -0.1), (-0.72, 0.0), (-0.8, 0.2), (-0.62, 0.3)), ((0.2, -0.98), (0.1, -0.74), (0.26, -0.6)), ((0.96, 0.1), (0.78, 0.22), (0.84, 0.44))):
                r.trazo([p(*x) for x in q], NEGRO, 3)
    _cubo(r, 142, 190 - sube + 8 * golpe, 88, -0.1 + 0.16 * math.sin(g * math.pi * 2), cara)
    r.contraluz(NARANJA)
    return r


def revolver(g):
    r = Retrato()
    cx, cy = 160, 146
    giro = suave(min(g / 0.6, 1.0)) * math.tau / 6 * 2
    tira = suave(g / 0.6) if g < 0.8 else 0.0
    # Percutor y empuñadura
    r.pieza(r.poli((140, 40 - 22 * tira), (184, 30 - 26 * tira), (190, 70), (134, 70)), METAL, 3)
    r.pieza(r.poli((104, 236), (216, 236), (250, 300), (70, 300)), ("5a2c1c", "8a4a28", "c8783c"), 3)
    for i in range(6):
        r.linea((92 + i * 26, 300), (118 + i * 20, 250), "5a2c1c", 2)
    # Tambor
    r.pieza(r.elipse(cx, cy, 124, 116), METAL, 3, (-10, -12), (5, 6))
    r.pieza(r.elipse(cx, cy, 104, 97), TRAJE, 3, (-8, -9), (4, 4))
    for i in range(6):
        a = giro + i * math.tau / 6 - math.pi / 2
        x, y = cx + math.cos(a) * 72, cy + math.sin(a) * 67
        r.pieza(r.elipse(x, y, 23, 22), METAL, 2, (-3, -3), (2, 2))
        r.tinta(r.elipse(x, y, 19, 18), NEGRO)
        if i != 2:
            r.pieza(r.elipse(x, y, 15, 14), LATON, 0, (-3, -4), (2, 2))
            r.tinta(r.elipse(x, y, 6, 6), "a8642c")
        elif 0.62 < g:
            r.tinta(r.elipse(x, y, 15, 14), NARANJA)
            r.tinta(r.elipse(x, y, 9, 8), ORO)
    # La cara, en el eje
    r.pieza(r.elipse(cx, cy, 45, 44), LATON, 3, (-6, -7), (3, 4))
    for s in (-1, 1):
        r.ojo(cx + s * 18, cy - 6, 14, 13, 7 * -s, ROJO, (-0.15, 0.1), r=6, cierre=0.36)
    r.ceja(cx - 20, cy - 21, 19, 9, 8)
    r.ceja(cx + 20, cy - 21, 19, -9, 8)
    r.boca(r.poli((cx - 22, cy + 15), (cx + 22, cy + 15), (cx + 16, cy + 19 + 13 * tira), (cx - 16, cy + 19 + 13 * tira)), 6, 7)
    # Sombrero de vaquero
    s = 6 * math.sin(g * math.pi) - 12
    r.pieza(r.poli((96, 56 - s), (108, 10 - s), (138, 2 - s), (160, 12 - s), (182, 2 - s), (212, 10 - s), (224, 56 - s)), ("4a2418", "7a4428", "b06c3c"), 3)
    r.tinta(r.poli((97, 50 - s), (223, 50 - s), (221, 40 - s), (99, 40 - s)), ROJO)
    r.pieza(r.poli((34, 46 - s), (76, 58 - s), (160, 64 - s), (244, 58 - s), (286, 46 - s), (254, 78 - s), (160, 86 - s), (66, 78 - s)), ("4a2418", "7a4428", "b06c3c"), 3, (-3, -7), (2, 3))
    # Cañón apuntándote, y el fogonazo
    r.pieza(r.elipse(68, 236, 48, 46), METAL, 3, (-7, -8), (4, 5))
    r.pieza(r.elipse(68, 236, 31, 30), ("0c0812", "2a1f3d", "4a3466"), 2, (4, 5), None)
    r.tinta(r.elipse(68, 236, 22, 21), "0c0812")
    if 0.62 < g < 0.95:
        k = 1.0 - (g - 0.62) / 0.4
        for R, col in ((78, ROJO), (60, NARANJA), (42, ORO), (24, BLANCO)):
            q = []
            for i in range(20):
                a = i * math.tau / 20 + g * 3
                q.append((68 + math.cos(a) * R * k * (1.0 if i % 2 else 0.55), 236 + math.sin(a) * R * k * (1.0 if i % 2 else 0.55)))
            r.tinta(r.poli(*q), col)
    elif g >= 0.95:
        r.humo(66, 216, 0.3)
    r.contraluz(NARANJA)
    return r


def bingo(g):
    r = Retrato()
    cx, cy, R = 160, 122, 112
    m = r.elipse(cx, cy, R, R)
    # Peana con la boca
    t = suave(g)
    r.pieza(r.poli((78, 214), (242, 214), (276, 300), (44, 300)), GRANA, 3, (-8, -6), (4, 4))
    r.pieza(r.elipse(cx, cy, R + 7, R + 7), LATON, 3, (-6, -7), (3, 4))
    r.tinta(m, "2a5c94")
    r.tinta(m & ~r.elipse(cx + 14, cy + 16, R, R), CIELO)
    colores = (ROJO, NARANJA, ORO, VERDE, LILA, "ff82c8")
    for i in range(13):
        a = i * 2.4 + g * (5 if i % 2 else -4)
        d = 30 + (i * 37) % 62
        x, y = cx + math.cos(a) * d, cy + 18 + math.sin(a * 1.3) * d * 0.8
        b = r.elipse(x, y, 17, 17) & m
        col = colores[i % 6]
        r.tinta(engorda(b, 1), NEGRO)
        r.tinta(b, col)
        r.tinta(r.elipse(x, y, 9, 9) & b, CREMA)
        r.tinta(r.caja(x - 3 + (i % 3), y - 5, 3, 10) & b, NEGRO)
    # Los ojos: dos bolas pegadas al cristal
    for s in (-1, 1):
        x, y = cx + s * 40, cy - 10
        r.tinta(r.elipse(x, y, 33, 33), NEGRO)
        r.pieza(r.elipse(x, y, 31, 31), ("b04c8c", "ff82c8", "ffc0e4"), 0, (-6, -7), (3, 3))
        r.ojo(x, y + 1, 21, 20, 9 * -s, NEGRO, (-0.2, 0.05), r=9 - 4 * t, cierre=0.32)
    # Barrotes y reflejo
    for k in (-0.86, 0.86, 0.0):
        r.tinta((r.elipse(cx, cy, R * abs(k) + 2, R) & ~r.elipse(cx, cy, max(R * abs(k) - 3, 0), R)) & (r.poli((0, 0), (cx, 0), (cx, 300), (0, 300)) if k < 0 else r.poli((cx, 0), (320, 0), (320, 300), (cx, 300))) if k else r.caja(cx - 2, cy - R, 5, 2 * R), LATON[1])
    r.tinta((r.elipse(cx, cy, 98, 98) & ~r.elipse(cx + 8, cy + 9, 98, 98)) & r.caja(0, 0, 130, 110), BLANCO, 190)
    r.pieza(r.elipse(cx, 12, 15, 11), LATON, 2, (-3, -3), (1, 1))
    ab = 16 + 38 * t
    r.boca(r.poli((86, 238), (234, 238), (226, 242 + ab), (94, 242 + ab)), 9, 13)
    if g > 0.45:  # escupe una bola
        k = (g - 0.45) / 0.55
        x, y, q = mezcla(160, 58, k), 262 - 40 * math.sin(k * 2.2), 14 + 26 * k
        r.pieza(r.elipse(x, y, q, q), LATON, 3, (-5, -6), (3, 3))
        r.tinta(r.elipse(x, y, q * 0.56, q * 0.56), CREMA)
        r.palo(x, y, q * 0.36, "d", ROJO)
    r.contraluz("ff82c8")
    return r


def trilero(g):
    r = Retrato()
    t = suave(g)

    def cubilete(x, y, k, giro, ojos, sube=0.0):
        def p(u, v):
            return gira((x + u * k, y + (v - sube) * k), (x, y), giro)
        if sube > 2:  # lo que hay debajo: oscuridad con ojos
            r.tinta(r.poli(p(-50, 70), p(50, 70), p(58, 74 + sube), p(-58, 74 + sube)), NEGRO)
        r.pieza(r.poli(p(-40, -70), p(40, -70), p(58, 62), p(-58, 62)), GRANA, 3, (-9 * k, -7 * k), (4, 4))
        r.pieza(r.poli(p(-63, 56), p(63, 56), p(66, 78), p(-66, 78)), LATON, 3, (-4, -5), (2, 3))
        r.pieza(r.poli(p(-41, -56), p(41, -56), p(43, -42), p(-43, -42)), LATON, 2, (-3, -3), (2, 2))
        r.pieza(r.elipse(*p(0, -70), 40 * k, 10 * k), SANGRE, 3, (-3, -4), (2, 2))
        r.palo(*p(0, -20), 13 * k, "d", ORO)
        if ojos:
            for s in (-1, 1):
                r.ojo(*p(s * 21, 16), 17 * k, 15 * k, 8 * -s, ORO, (-0.25, 0.1), r=7 * k, cierre=0.34)
                r.ceja(*p(s * 22, -1), 22 * k, 9 * -s, 8 * k)
            r.boca(r.poli(p(-26, 38), p(26, 38), p(20, 43 + 6 * t), p(-20, 43 + 6 * t)), 6, 7)
    fase = g * math.pi * 2
    cubilete(62 + 24 * math.sin(fase), 104, 0.8, -0.12, False)
    cubilete(258 - 24 * math.sin(fase), 104, 0.8, 0.12, False)
    # Debajo del cubilete grande hay una bola... con ojos
    sube = 40 * suave((g - 0.4) / 0.5)
    y = 208
    if sube > 1:
        r.tinta(r.elipse(160, 292, 104, 24), NEGRO)
    cubilete(160, y - 10, 1.18, 0.06 * math.sin(fase), True, sube)
    if sube > 6:
        alto = min(sube * 0.62, 24)
        r.pieza(r.elipse(160, 292, 38, alto), SANGRE, 2, (-5, -5), (3, 3))
        for s in (-1, 1):
            r.tinta(r.elipse(160 + s * 14, 286, 8, min(alto * 0.4, 8)), ORO)
            r.tinta(r.elipse(158 + s * 14, 287, 3, min(alto * 0.3, 6)), NEGRO)
    # Las manos que los mueven
    r.mano(44 - 6 * t, 212 - 50 * suave((g - 0.4) / 0.5), -0.35, 1.05, PAPEL, 0.6)
    r.mano(278 + 6 * t, 212 - 50 * suave((g - 0.4) / 0.5), math.pi + 0.35, 1.05, PAPEL, 0.6, -1)
    r.contraluz(ORO)
    return r


def cajero(g):
    r = Retrato()
    t = suave(g)
    ira = g > 0.45
    # Cabeza-pantalla
    d = -6 * math.sin(g * math.pi)
    r.pieza(r.poli((74, 14 + d), (246, 14 + d), (256, 112 + d), (64, 112 + d)), METAL, 3, (-7, -8), (4, 4))
    r.tinta(r.poli((86, 26 + d), (234, 26 + d), (242, 100 + d), (78, 100 + d)), NEGRO)
    r.tinta(r.poli((90, 30 + d), (230, 30 + d), (237, 96 + d), (83, 96 + d)), "3a0a1c" if ira else "0e3a34")
    col, luz = (ROJO, "ff9a98") if ira else (MENTA, "c8ffe0")
    for s in (-1, 1):
        x = 160 + s * 36
        r.tinta(r.poli((x - s * 26, 62 + d), (x + s * 26, 40 + d), (x + s * 26, 68 + d), (x - s * 10, 80 + d)), col)
        r.tinta(r.poli((x - s * 14, 66 + d), (x + s * 18, 52 + d), (x + s * 18, 62 + d), (x - s * 6, 72 + d)), luz)
    r.trazo([(128 + i * 9, 88 + d + (4 if i % 2 else -3) * (0.4 + t)) for i in range(8)], col, 3)
    for y in range(32, 96, 4):
        r.tinta(r.caja(84, y + d, 152, 1), NEGRO, 90)
    # Palanca
    py = mezcla(96, 190, suave(g / 0.4)) if g < 0.5 else mezcla(190, 96, suave((g - 0.5) / 0.4))
    r.pieza(r.capsula((272, 176), (300, py), 6), METAL)
    r.pieza(r.elipse(301, py - 4, 14, 14), SANGRE, 3, (-4, -4), (2, 3))
    # Teclado
    r.pieza(r.poli((46, 112), (274, 112), (290, 206), (30, 206)), TRAJE, 3, (-7, -8), (4, 4))
    n = int(g * 9.9)
    for f in range(3):
        for k in range(7):
            pul = (f * 7 + k * 3 + n * 5) % 11 == 0
            m = r.caja(56 + k * 30 - f * 3, 122 + f * 26 + (3 if pul else 0), 23, 17, 3)
            r.pieza(m, LATON if (k + f) % 3 == 0 else PAPEL, 2, (-2, -4), (1, 2))
    # El cajón es la boca
    saca = 70 * suave((g - 0.3) / 0.5)
    r.pieza(r.poli((22, 206), (298, 206), (302, 240), (18, 240)), GRANA, 3, (-6, -6), (3, 3))
    if saca > 3:
        m = r.poli((34, 226), (286, 226), (296, 230 + saca), (24, 230 + saca))
        r.boca(m, 13, 16)
        for i in range(12):
            r.moneda(44 + i * 21, 262 + (i * 7) % 11 + 12 * math.sin(i + g * 9), 10, i * 0.7 + g * 6)
    r.pieza(r.poli((14, 230 + saca), (306, 230 + saca), (310, 262 + saca), (10, 262 + saca)), GRANA, 3, (-5, -6), (3, 3))
    r.pieza(r.caja(130, 238 + saca, 60, 12, 5), LATON, 2, (-2, -3), (1, 2))
    r.contraluz(ORO)
    return r


def coctelero(g):
    r = Retrato()
    t = suave(g)
    s0 = math.sin(g * math.pi * 6) * (1 if g < 0.75 else 0.2)
    # Cuerpo
    r.pieza(r.poli((66, 222), (254, 222), (304, 300), (16, 300)), PAPEL, 3, (-8, -5), (4, 4))
    r.pieza(r.poli((92, 218), (136, 224), (160, 296), (68, 300)), TINTA, 3, (-5, 0), (3, 2))
    r.pieza(r.poli((228, 218), (184, 224), (160, 296), (252, 300)), TINTA, 3, (-5, 0), (3, 2))
    r.pieza(r.poli((132, 190), (188, 190), (184, 236), (160, 250), (136, 236)), PIEL, 2, (0, -14), None)
    # Cabeza
    r.pieza(r.poli((96, 70), (224, 70), (228, 150), (204, 202), (160, 218), (116, 202), (92, 150)), PIEL, 3, (-9, -9), (4, 4))
    for s in (-1, 1):
        r.pieza(r.elipse(160 + s * 68, 140, 11, 17), PIEL, 2, (-3, -4), (2, 2))
    # Pelo engominado
    r.pieza(r.poli((88, 118), (84, 54), (122, 14), (206, 10), (240, 50), (232, 118), (220, 82), (166, 64), (112, 78), (102, 112)), TINTA, 3, (-5, -6), (4, 5))
    r.trazo([(118, 50), (156, 30), (206, 32)], LILA, 4)
    r.trazo([(130, 62), (170, 46), (214, 54)], "3c3054", 3)
    r.pieza(r.poli((154, 124), (168, 124), (178, 162), (142, 162)), PIEL, 2, (-4, -3), (2, 1))
    for s in (-1, 1):
        r.ojo(160 + s * 32, 126, 19, 15, 7 * -s, VERDE, (-0.25, 0.1), r=8, cierre=0.34)
        r.ceja(160 + s * 33, 108, 25, 9 * -s, 10)
    ab = 5 + 22 * t
    r.boca(r.poli((132, 182), (188, 182), (178, 186 + ab), (142, 186 + ab)), 7, 9, picos=False, color=BLANCO)
    # Bigotazo
    for s in (-1, 1):
        r.pieza(r.poli((160, 166), (160 + s * 34, 166), (160 + s * 58, 148 - 5 * t), (160 + s * 50, 178), (160 + s * 22, 186), (160, 180)), TINTA, 2, (-2, -4), (1, 3))
    for s in (-1, 1):
        r.pieza(r.poli((160, 232), (160 + s * 34, 218), (160 + s * 34, 248)), SANGRE, 2, (-3, -4), (2, 2))
    r.pieza(r.caja(152, 224, 17, 16, 4), SANGRE, 2, (-2, -2), (1, 1))
    # La coctelera
    x, y = 58 + 10 * s0, mezcla(206, 104, suave(g * 1.6)) + 16 * s0
    a = -0.35 + 0.35 * s0
    r.pieza(r.capsula((40, 300), (x + 4, y + 26), 20, 15), PAPEL, 3, (-6, -4), (3, 3))
    def en(u, v):
        return gira((x + u, y + v), (x, y), a)
    r.pieza(r.poli(en(-22, 34), en(-27, -20), en(27, -20), en(22, 34)), METAL, 3, (-9, -3), (5, 3))
    r.pieza(r.poli(en(-27, -20), en(-16, -48), en(16, -48), en(27, -20)), METAL, 3, (-7, -4), (4, 3))
    r.pieza(r.poli(en(-10, -48), en(-8, -64), en(8, -64), en(10, -48)), METAL, 3, (-3, -3), (2, 2))
    r.mano(*en(16, 14), a + math.pi, 0.9, PIEL, 0.1)
    for i in range(int(16 * t)):  # salpica
        q = i * 2.39 + g * 4
        d = 48 + (i * 29) % 50
        r.pieza(r.elipse(x + math.cos(q) * d, y - 40 + math.sin(q) * d * 0.7, 3 + i % 4, 3 + i % 4), ("2e6fb0", CIELO, BLANCO), 1, (-1, -1), (1, 1))
    r.contraluz(CIELO)
    return r


def poker(g):
    r = Retrato()
    t = suave(g)
    alza = 16 * t
    # Hombros
    r.pieza(r.poli((70, 214), (250, 214), (312, 300), (8, 300)), TRAJE, 3, (-9, -7), (4, 4))
    r.pieza(r.poli((130, 206), (190, 206), (160, 280)), PAPEL, 2, (-4, 0), (2, 0))
    # Cara de póker
    r.pieza(r.poli((84, 84 - alza), (236, 84 - alza), (234, 166 - alza), (202, 224 - alza), (118, 224 - alza), (86, 166 - alza)), PIEL, 3, (-10, -10), (4, 4))
    r.tinta(r.poli((88, 88 - alza), (232, 88 - alza), (232, 126 - alza * 1.8), (88, 126 - alza * 1.8)), PIEL[0])
    for s in (-1, 1):
        x = 160 + s * 36
        if g < 0.4:
            r.tinta(r.poli((x - 24, 124 - alza), (x + 24, 124 - alza), (x + 20, 136 - alza), (x - 20, 136 - alza)), NEGRO)
            r.tinta(r.caja(x - 10, 128 - alza, 9, 4), CREMA)
        else:
            k = (g - 0.4) / 0.6
            r.ojo(x, 130 - alza, 23, 8 + 9 * k, 6 * -s, ROJO, (-0.2, 0), blanco=ORO, r=6 + 2 * k, cierre=0.3)
    r.pieza(r.poli((152, 128 - alza), (168, 128 - alza), (180, 172 - alza), (142, 172 - alza)), PIEL, 2, (-4, -3), (2, 1))
    r.tinta(r.poli((112, 176 - alza), (130, 206 - alza), (190, 206 - alza), (208, 176 - alza), (206, 206 - alza), (186, 220 - alza), (134, 220 - alza), (114, 206 - alza)), PIEL[0], 150)
    if g < 0.5:
        r.tinta(r.caja(128, 190 - alza, 64, 6), NEGRO)
    else:
        k = (g - 0.5) / 0.5
        r.boca(r.poli((116, 186 - alza - 6 * k), (160, 194 - alza), (204, 186 - alza - 6 * k), (186, 198 - alza + 12 * k), (134, 198 - alza + 12 * k)), 8, 10, picos=False)
    # Puro
    r.pieza(r.capsula((186, 192 - alza), (240, 204 - alza), 7), ("5a2c1c", "8a4a28", "c8783c"), 2, (-2, -3), (1, 2))
    r.tinta(r.elipse(244, 205 - alza, 7, 7), ORO if int(g * 9) % 2 else NARANJA)
    r.humo(248, 196 - alza, g * 2)
    # Visera
    r.pieza(r.poli((82, 88 - alza), (86, 42 - alza), (122, 18 - alza), (198, 18 - alza), (234, 42 - alza), (238, 88 - alza)), TINTA, 3, (-6, -6), (4, 4))
    r.pieza(r.poli((58, 78 - alza), (262, 78 - alza), (288, 108 - alza), (160, 118 - alza), (32, 108 - alza)), FIELTRO, 3, (-6, -8), (3, 4))
    r.tinta(r.poli((62, 82 - alza), (150, 82 - alza), (120, 98 - alza), (48, 100 - alza)), MENTA, 130)
    # La mano: las gira una a una y es escalera real
    for i in range(5):
        a = (i - 2) * mezcla(0.2, 0.3, t)
        x, y = 146 + math.sin(a) * 160, 402 - math.cos(a) * 156 - 10 * t
        vuelta = g * 6.0 - i * 0.9 - 0.6
        an = 54 * max(abs(math.cos(min(max(vuelta, 0), 1) * math.pi)), 0.08)
        r.naipe(x, y, an, 78, a, "c", dorso=vuelta < 0.5)
    r.mano(44, 290, -0.6, 0.95, PIEL, 0.1)
    r.mano(252, 292, math.pi + 0.6, 0.95, PIEL, 0.1, -1)
    r.contraluz(MENTA)
    return r


def dueno(g):
    r = Retrato()
    t = suave(g)
    k = 1.0 + 0.08 * t
    y0 = 6 * t
    # Traje
    r.pieza(r.poli((44, 226), (276, 226), (320, 262), (320, 300), (0, 300), (0, 262)), TRAJE, 3, (-10, -7), (4, 5))
    r.pieza(r.poli((126, 214), (194, 214), (184, 300), (136, 300)), PAPEL, 2, (-5, 0), (2, 0))
    r.pieza(r.poli((150, 222), (170, 222), (178, 300), (142, 300)), SANGRE, 2, (-4, 0), (2, 0))
    for s in (-1, 1):
        r.pieza(r.poli((160 + s * 30, 212), (160 + s * 68, 224), (160 + s * 50, 262), (160 + s * 62, 268), (160 + s * 20, 300)), ("3a2852", "5c4280", "8c68b4"), 3, (-5, -3), (2, 2))
    # Cabezón
    r.pieza(r.elipse(160, 152 + y0, 82 * k, 78 * k), PIEL, 3, (-11, -12), (5, 5))
    r.pieza(r.elipse(160, 206 + y0, 58 * k, 30), PIEL, 0, (-7, -8), None)
    for s in (-1, 1):
        r.pieza(r.elipse(160 + s * 84 * k, 152 + y0, 11, 18), PIEL, 2, (-3, -4), (2, 2))
    # Gafas; al final se le ven los ojos encendidos detrás
    for s in (-1, 1):
        x = 160 + s * 34 * k
        m = r.poli((x - s * 27, 128 + y0), (x + s * 36, 116 + y0), (x + s * 34, 150 + y0), (x + s * 4, 162 + y0), (x - s * 24, 150 + y0))
        r.pieza(m, TINTA, 3, (-4, -4), (3, 3))
        if g > 0.5:
            q = (g - 0.5) / 0.5
            r.tinta(r.elipse(x + 2, 140 + y0, 13, 9 * q) & m, VINO)
            r.tinta(r.elipse(x + 2, 140 + y0, 9, 6 * q) & m, ROJO)
            r.tinta(r.elipse(x, 140 + y0, 4, 3 * q) & m, ORO)
        else:
            z = -30 + 130 * g
            r.tinta(r.poli((x + z - 8, 112 + y0), (x + z + 4, 112 + y0), (x + z - 10, 164 + y0), (x + z - 22, 164 + y0)) & m, "c8c0d4")
    r.linea((146, 134 + y0), (174, 134 + y0), NEGRO, 6)
    r.pieza(r.poli((150, 142 + y0), (170, 142 + y0), (186, 172 + y0), (136, 172 + y0)), PIEL, 2, (-5, -4), (2, 2))
    # Sonrisa que se abre, con el diente de oro
    ab = 4 + 26 * t
    m = r.poli((106, 184 + y0 - 8 * t), (160, 194 + y0), (214, 184 + y0 - 8 * t), (196, 192 + y0 + ab), (160, 196 + y0 + ab * 1.2), (124, 192 + y0 + ab))
    r.boca(m, 10, 13 if g > 0.2 else 6, picos=False)
    if g > 0.25:
        r.tinta(m & r.caja(134, 180 + y0, 9, 24) & ~r.caja(134, 206 + y0, 9, 30), ORO)
    # Puro
    r.pieza(r.capsula((196, 200 + y0), (260, 214 + y0), 9), ("5a2c1c", "8a4a28", "c8783c"), 2, (-3, -4), (1, 3))
    r.tinta(r.caja(214, 194 + y0, 9, 24) & r.capsula((196, 200 + y0), (260, 214 + y0), 9), ORO)
    r.tinta(r.elipse(265, 215 + y0, 9, 9), ORO if int(g * 9) % 2 else NARANJA)
    r.humo(270, 204 + y0, g * 2, 6)
    # Chistera
    r.pieza(r.poli((92, 88 + y0), (82, 5), (238, 5), (228, 88 + y0)), TINTA, 3, (-9, 0), (6, 0))
    r.tinta(r.poli((89, 60 + y0), (231, 60 + y0), (229, 82 + y0), (91, 82 + y0)), ROJO)
    r.tinta(r.poli((89, 76 + y0), (231, 76 + y0), (229, 82 + y0), (91, 82 + y0)), VINO)
    r.pieza(r.elipse(160, 92 + y0, 112, 15), TINTA, 3, (-5, -7), (3, 4))
    # El guante blanco, con la carta que no debería tener
    sube = suave(g * 1.5)
    x, y = 52, mezcla(330, 214, sube)
    r.pieza(r.capsula((26, 330), (x, y + 22), 24, 18), TRAJE, 3, (-6, -4), (3, 3))
    if g > 0.35:
        q = suave((g - 0.35) / 0.4)
        r.naipe(x + 12, y - 38 - 22 * q, 46, 66, -0.2 + 0.2 * q, "p")
    r.mano(x, y, -math.pi / 2 - 0.1, 1.15, PAPEL, 0.35 + 0.4 * sube)
    r.contraluz(ORO)
    return r


JEFES = {"pez": pez, "tragaperras": tragaperras, "ruleta": ruleta, "baccarat": baccarat, "blackjack": blackjack,
         "dados": dados, "revolver": revolver, "bingo": bingo, "trilero": trilero, "cajero": cajero,
         "coctelero": coctelero, "poker": poker, "dueno": dueno}

# Los personajes: capucha, ropa, ojos y qué les distingue
PERSONAJES = {
    "tahur": (("3a2852", "7f5aa6", "b48cdc"), SANGRE, ORO, "cartas"),
    "borracho": (("6c6474", GRIS, CREMA), ("a8501c", NARANJA, "ffb070"), ROJO, "botella"),
    "crupier": (FIELTRO, PAPEL, ROJO, "fichas"),
    "guarda": (("0c0812", "2a1f3d", "4a3466"), TINTA, ROJO, "porra"),
    "heredera": (("a8642c", ORO, "ffe9a0"), ("2e6fb0", CIELO, "c8f0ff"), CIELO, "joya"),
    "mago": (("1c3c70", AZUL, CIELO), TRAJE, CIELO, "chispa"),
}


def personaje(pid, g):
    capucha, ropa, ojos, cosa = PERSONAJES[pid]
    r = Retrato()
    t = suave(g)
    v = 6 * math.sin(g * math.pi * 2)  # el vuelo de la capa
    r.pieza(r.poli((96, 150), (40, 196), (4 - v, 300), (304 + v, 300), (268, 200), (222, 150)), capucha, 3, (-10, -7), (5, 5))
    r.pieza(r.poli((112, 206), (208, 206), (236, 300), (84, 300)), ropa, 3, (-8, -4), (4, 4))
    r.pieza(r.poli((150, 214), (170, 214), (176, 300), (144, 300)), PAPEL, 2, (-4, 0), (2, 0))
    # Capucha y cara en sombra, mirando a la derecha: hacia el jefe
    r.pieza(r.poli((72, 160), (66, 86), (100, 32), (156, 10), (214, 28), (250, 82), (252, 158), (216, 216), (112, 218)), capucha, 3, (-12, -12), (6, 6))
    r.pieza(r.poli((108, 150), (106, 96), (136, 62), (186, 54), (228, 80), (236, 146), (210, 200), (142, 202)), ("0c0812", "1c1424", None), 2, None, None)
    cara = r.poli((122, 146), (120, 112), (146, 90), (192, 84), (222, 104), (226, 146), (204, 188), (150, 190))
    r.tinta(cara, "5a2a24")
    r.tinta(cara & r.poli((168, 100), (240, 80), (240, 200), (186, 200)), "8a4428")
    for x, s in ((152, 1), (202, -1)):
        m = r.elipse(x, 136, 18, 12) & r.poli((x - 24, 130 - s * 6), (x + 24, 130 + s * 6), (x + 24, 170), (x - 24, 170))
        r.tinta(engorda(m, 2), NEGRO)
        r.tinta(m, ojos)
        r.tinta(r.elipse(x + 5, 137, 6, 6) & m, BLANCO)
    r.trazo([(160, 170), (184, 172), (202, 166 - 6 * t)], NEGRO, 4)
    r.trazo([(162, 168), (184, 170), (200, 164 - 6 * t)], CREMA, 2)
    r.pieza(r.poli((112, 200), (208, 200), (222, 222), (160, 236), (98, 222)), ropa, 3, (-4, -6), (3, 3))
    x, y = 250, mezcla(262, 232, t)
    r.pieza(r.capsula((214, 306), (x, y + 18), 22, 16), capucha, 3, (-6, -4), (3, 3))
    if cosa == "cartas":
        for i in range(4):
            a = 0.1 + (i - 1.5) * 0.3 * mezcla(0.5, 1.0, t)
            r.naipe(x + math.sin(a) * 50, y - math.cos(a) * 50, 40, 58, a, "pcdt"[i])
    elif cosa == "botella":
        r.pieza(r.caja(x - 17, y - 58, 34, 62, 7), FIELTRO, 3, (-6, -5), (3, 3))
        r.pieza(r.caja(x - 7, y - 86, 14, 32, 3), FIELTRO, 2, (-3, 0), (2, 2))
        r.tinta(r.caja(x - 15, y - 42, 30, 24), CREMA)
        r.palo(x, y - 30, 9, "d", ROJO)
    elif cosa == "fichas":
        for i in range(5):
            r.pieza(r.elipse(x + math.sin(i * 1.3 + g * 3) * 4, y - 22 - i * 11, 25, 9), (SANGRE, PAPEL, LATON, FIELTRO, SANGRE)[i], 2, (-3, -4), (2, 2))
    elif cosa == "porra":
        r.pieza(r.capsula((x - 4, y + 6), (x + 24 - 14 * t, y - 92), 9), TINTA, 3, (-3, -3), (2, 2))
    elif cosa == "joya":
        q = 32 + 3 * math.sin(g * math.tau)
        r.pieza(r.poli((x - q, y - 48), (x - q / 2, y - 70), (x + q / 2, y - 70), (x + q, y - 48), (x, y - 8)), ("2e6fb0", CIELO, "c8f0ff"), 3, (-7, -6), (3, 3))
        r.linea((x - q, y - 48), (x + q, y - 48), BLANCO, 2)
        r.linea((x - q / 2, y - 48), (x, y - 8), BLANCO, 2)
    else:
        for k, col in ((34, AZUL), (24, CIELO), (13, BLANCO)):
            q = [(x + math.cos(i * math.tau / 16 + g * 2) * k * (1 if i % 2 else 0.5), y - 48 + math.sin(i * math.tau / 16 + g * 2) * k * (1 if i % 2 else 0.5)) for i in range(16)]
            r.tinta(r.poli(*q), col)
    r.mano(x, y, -1.4, 0.95, PAPEL, 0.1)
    r.contraluz(ojos)
    return r


def tira(dibuja, nombre, n=FOTOGRAMAS):
    filas = -(-n // COLUMNAS)
    img = Image.new("RGBA", (AN * min(n, COLUMNAS), AL * filas))
    for i in range(n):
        img.paste(Image.fromarray(dibuja(i / (n - 1)).a), ((i % COLUMNAS) * AN, (i // COLUMNAS) * AL))
    SALIDA.mkdir(parents=True, exist_ok=True)
    img.save(SALIDA / f"{nombre}.png", optimize=True)


if __name__ == "__main__":
    pedidos = sys.argv[1:]
    for nombre, f in JEFES.items():
        if not pedidos or nombre in pedidos:
            tira(f, nombre)
    for nombre in PERSONAJES:
        if not pedidos or nombre in pedidos:
            tira(lambda g, n=nombre: personaje(n, g), "pj_" + nombre, 5)
