"""El decorado de cada piso y la portada, en pixel art y con el azar fijo (sale siempre igual).

Cada piso son dos imágenes en assets/pisos/: el suelo (608x256) y el marco con los muros (640x304, con
el centro transparente); las columnas, en generar_mobiliario.py. Los suelos son oscuros y de poco
contraste a propósito: encima van enemigos y balas. Las salas especiales tienen el suyo (sala_*.png). Lo que se mueve (peces, agua, lava, luciérnagas) lo pinta scripts/decorado.gd.

Uso:  python tools/generar_pisos.py
"""
import math
import random
from pathlib import Path

import numpy as np
from PIL import Image

RAIZ = Path(__file__).resolve().parent.parent
SALIDA = RAIZ / "assets/pisos"
AN, AL = 608, 256


def c(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


class Lienzo:
    def __init__(self, an, al, fondo=None):
        self.a = np.zeros((al, an, 4), np.uint8)
        if fondo:
            self.rect(0, 0, an, al, fondo)

    def rect(self, x, y, an, al, color, alfa=255):
        h, w = self.a.shape[:2]
        x0, y0, x1, y1 = max(int(x), 0), max(int(y), 0), min(int(x + an), w), min(int(y + al), h)
        if x0 >= x1 or y0 >= y1:
            return
        zona = self.a[y0:y1, x0:x1]
        if alfa == 255:
            zona[...] = (*c(color), 255)
        else:
            k = alfa / 255.0
            zona[..., :3] = (zona[..., :3] * (1 - k) + np.array(c(color)) * k).astype(np.uint8)
            zona[..., 3] = np.maximum(zona[..., 3], alfa)

    def pon(self, x, y, color, alfa=255):
        self.rect(x, y, 1, 1, color, alfa)

    def mascara(self, m, color, alfa=255):
        k = alfa / 255.0
        self.a[m, :3] = (self.a[m, :3] * (1 - k) + np.array(c(color)) * k).astype(np.uint8)
        self.a[m, 3] = 255

    def linea(self, x0, y0, x1, y1, color, alfa=255):
        n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
        for i in range(n):
            t = i / max(n - 1, 1)
            self.pon(round(x0 + (x1 - x0) * t), round(y0 + (y1 - y0) * t), color, alfa)

    def guardar(self, nombre):
        SALIDA.mkdir(parents=True, exist_ok=True)
        ruta = SALIDA / nombre
        img = Image.fromarray(self.a)
        if ruta.exists():
            with Image.open(ruta) as viejo:
                if viejo.size == img.size and viejo.convert("RGBA").tobytes() == img.tobytes():
                    return
        img.save(ruta)


def rejilla(an=AN, al=AL):
    return np.mgrid[0:al, 0:an]


def ruido(an, al, paso, semilla):
    """Ruido suave de 0 a 1. Se suman tres capas, cada una girada: así no se le ven los bloques."""
    y, x = np.mgrid[0:al, 0:an].astype(float)
    total = np.zeros((al, an))
    for k, (giro, peso) in enumerate(((0.5, 0.55), (1.3, 0.3), (2.2, 0.15))):
        u = (x * math.cos(giro) + y * math.sin(giro)) + 2000
        v = (y * math.cos(giro) - x * math.sin(giro)) + 2000
        total += _ruido_en(u, v, paso / (1.0 + k * 0.8), semilla + k) * peso
    total -= total.min()
    return total / total.max()


def _ruido_en(x, y, paso, semilla):
    g = np.random.default_rng(semilla).random((512, 512))
    x, y = x / paso, y / paso
    i, j = np.floor(y).astype(int), np.floor(x).astype(int)
    fy, fx = y - i, x - j
    fy, fx = fy * fy * (3 - 2 * fy), fx * fx * (3 - 2 * fx)
    en = lambda a, b: g[a % 512, b % 512]
    return (en(i, j) * (1 - fx) + en(i, j + 1) * fx) * (1 - fy) + (en(i + 1, j) * (1 - fx) + en(i + 1, j + 1) * fx) * fy


BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0


def tramado(valor):
    """El umbral del tramado de 4x4: valor > tramado(valor) mezcla dos colores a lo pixel art."""
    y, x = np.mgrid[0:valor.shape[0], 0:valor.shape[1]]
    return BAYER[y % 4, x % 4]


def marco(cara, borde, tapa, pintar=None):
    """Los muros: la cara de arriba ocupa las 32 filas; los lados y el de abajo son la tapa."""
    m = Lienzo(640, 304)
    for x, y, an, al in ((0, 0, 640, 32), (0, 0, 16, 304), (624, 0, 16, 304), (0, 288, 640, 16)):
        m.rect(x, y, an, al, tapa)
    m.rect(16, 4, 608, 28, cara)
    m.rect(0, 0, 640, 3, borde)
    m.rect(0, 301, 640, 3, borde)
    m.rect(0, 0, 3, 304, borde)
    m.rect(637, 0, 3, 304, borde)
    if pintar:
        pintar(m)
    m.rect(16, 31, 608, 1, "0b0812")
    m.rect(15, 32, 1, 256, "0b0812")
    m.rect(624, 32, 1, 256, "0b0812")
    m.rect(16, 288, 608, 1, "0b0812")
    return m


# ---------------------------------------------------------------- 1: el gran salón
def piso1():
    s = Lienzo(AN, AL, "3a1836")
    y, x = rejilla()
    # Moqueta de casino: abanicos dorados al tresbolillo sobre granate, con estrellas dentro.
    fila = y // 32
    cx = ((x + (fila % 2) * 32) % 64) - 32
    cy = (y % 32) - 31
    d = np.hypot(cx, cy)
    for r, color, alfa in ((30, "5c2444", 255), (25, "3a1836", 255), (22, "481a40", 255), (13, "643038", 255), (10, "3a1836", 255)):
        s.mascara(d <= r, color, alfa)
    ang = np.arctan2(cy, cx)
    rayos = (np.abs(np.sin(ang * 6)) < 0.16) & (d > 13) & (d < 22)
    s.mascara(rayos, "643038", 200)
    s.mascara((np.abs(d - 27.5) < 0.6), "84492f", 170)
    s.mascara((np.abs(cx) + np.abs(cy + 4)) <= 3, "c08a46", 200)
    n = ruido(AN, AL, 48, 1)
    s.mascara((n < 0.42) & (tramado(n) > n * 1.6), "2a1230", 150)
    s.guardar("1_suelo.png")

    def muro(m):
        for k in range(38):  # paneles de madera con molduras de latón
            px = 16 + k * 16
            m.rect(px, 14, 15, 17, "5a2c2a"); m.rect(px + 2, 17, 11, 11, "3f1d24"); m.rect(px + 2, 17, 11, 1, "7a4030")
        m.rect(16, 4, 608, 9, "4a1c44")
        for k in range(76):
            m.rect(16 + k * 8, 4 + (k % 2) * 4, 4, 4, "5c2852")
        m.rect(16, 13, 608, 1, "c08a46"); m.rect(16, 30, 608, 1, "2a1018")
        for px in (68, 100, 164, 196, 228, 396, 428, 460, 524, 556):  # tragaperras contra la pared
            m.rect(px, 5, 20, 26, "14101e"); m.rect(px + 1, 6, 18, 24, "8f2340"); m.rect(px + 2, 6, 16, 5, "f7c64a")
            m.rect(px + 3, 12, 14, 8, "14101e")
            for r in range(3):
                m.rect(px + 4 + r * 4, 13, 3, 6, "f7ecd2")
            m.rect(px + 3, 22, 14, 3, "d63d4f"); m.rect(px + 19, 10, 2, 7, "a89a8e"); m.rect(px + 18, 8, 4, 3, "d63d4f")
    marco("4a1c44", "f0813c", "2c1230", muro).guardar("1_marco.png")


def borde_negro(k):
    op = k.a[..., 3] > 0
    v = np.zeros_like(op)
    v[1:] |= op[:-1]; v[:-1] |= op[1:]; v[:, 1:] |= op[:, :-1]; v[:, :-1] |= op[:, 1:]
    k.mascara(v & ~op, "14101e")
    return k


# ---------------------------------------------------------------- 2: el acuario
def piso2():
    s = Lienzo(AN, AL, "0f2b40")
    y, x = rejilla()
    s.mascara(((x // 32 + y // 32) % 2) == 0, "123349")
    s.mascara(((x % 32) == 0) | ((y % 32) == 0), "0a2032")
    s.mascara(((x % 32) == 1) & ((y % 32) > 1) & ((y % 32) < 8) | ((y % 32) == 1) & ((x % 32) > 1) & ((x % 32) < 8), "2a5a70")
    azar = random.Random(2)
    for _ in range(26):  # azulejos con una concha, un pez o una estrella grabados
        px, py = azar.randrange(19) * 32 + 16, azar.randrange(8) * 32 + 16
        d = np.hypot(x - px, y - py)
        a = np.arctan2(y - py, x - px)
        if azar.random() < 0.5:
            s.mascara(d < 6 + 4 * np.cos(a * 5 + 1.57), "1d4a60")
        else:
            s.mascara((np.abs(d - 9) < 0.7) | (np.abs(d - 5) < 0.7), "1d4a60")
    n = ruido(AN, AL, 40, 5)  # charcos: reflejos claros a trazos
    s.mascara((n > 0.7), "0d2638"); s.mascara((np.abs(n - 0.7) < 0.008), "3a7a90", 150)
    s.mascara((n > 0.74) & ((x + y * 2) % 23 < 5) & (y % 5 == 0), "2f6a80", 170)
    s.guardar("2_suelo.png")

    def muro(m):
        m.rect(16, 6, 608, 23, "0e4a6a")
        ny, nx = np.mgrid[0:23, 0:608]
        agua = ruido(608, 23, 9, 8) + (22 - ny) * 0.018
        zona = m.a[6:29, 16:624]
        zona[(agua > 0.62)] = (*c("16688a"), 255); zona[(agua > 0.84)] = (*c("2a8fae"), 255)
        az = random.Random(4)
        for _ in range(70):  # algas y corales
            px, alto = az.randrange(18, 620), az.randrange(4, 14)
            col = az.choice(["1f8a6b", "2fae7a", "d6587a", "f0813c", "1a6a5a"])
            for h in range(alto):
                m.rect(px + round(math.sin(h * 0.7 + px) * 1.2), 28 - h, 2 if h < 3 else 1, 1, col)
        for _ in range(60):
            m.rect(az.randrange(18, 618), 27, az.randrange(3, 9), 2, az.choice(["c8a26a", "a8804e", "e0c088"]))
        for px in range(16, 625, 76):  # los marcos de cada pecera
            m.rect(px - 3, 3, 6, 28, "1c2c44"); m.rect(px - 3, 3, 1, 28, "4a7a9a")
        m.rect(16, 3, 608, 3, "2a4a68"); m.rect(16, 3, 608, 1, "6fc3e8"); m.rect(16, 29, 608, 2, "1c2c44")
    marco("0e4a6a", "6fc3e8", "13263c", muro).guardar("2_marco.png")


# ---------------------------------------------------------------- 3: el invernadero
def piso3():
    s = Lienzo(AN, AL, "1c3a2a")
    y, x = rejilla()
    u, v = (x + 2 * y) // 32, (x - 2 * y) // 32  # losas en rombo
    s.mascara(((u + v) % 2) == 0, "234632")
    s.mascara((((x + 2 * y) % 32) < 1) | (((x - 2 * y) % 32) < 1), "132a20")
    n = ruido(AN, AL, 26, 11)
    s.mascara((n > 0.66) & (tramado(n) < (n - 0.6) * 4), "2f6a3c")  # musgo
    s.mascara((n > 0.8) & (tramado(n) < 0.4), "4a8a44")
    azar = random.Random(9)
    for _ in range(85):  # hojas caídas y florecillas
        px, py = azar.randrange(6, AN - 8), azar.randrange(6, AL - 6)
        if azar.random() < 0.7:
            col = azar.choice(["4a7a34", "6a7a30", "7a5a2a"])
            s.rect(px, py, 3, 1, col); s.rect(px + 1, py - 1, 2, 1, col); s.pon(px + 3, py - 1, "2a4a20")
        else:
            col = azar.choice(["b8587a", "c0a040", "a8a8c0"])
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                s.pon(px + dx, py + dy, col, 200)
            s.pon(px, py, "e0c860")
    s.guardar("3_suelo.png")

    def muro(m):
        m.rect(16, 4, 608, 27, "16323a")  # cristalera con noche y luna detrás
        for k in range(608 // 19 + 1):
            m.rect(16 + k * 19, 4, 1, 27, "4a6a5a")
        m.rect(16, 14, 608, 1, "4a6a5a")
        ny, nx = np.mgrid[0:304, 0:640]
        luna = (np.hypot(nx - 470, ny - 13) < 8)
        m.mascara(luna, "f7ecd2"); m.mascara(np.hypot(nx - 473, ny - 11) < 6, "cfd8c8")
        az = random.Random(3)
        for _ in range(520):  # enredaderas: densas abajo, colgando arriba
            px = az.randrange(16, 622)
            abajo = az.random() < 0.6
            py = 30 - int(abs(az.gauss(0, 4))) if abajo else 4 + int(abs(az.gauss(0, 4)))
            if 455 < px < 485 and 5 < py < 22:
                continue
            m.rect(px, min(py, 29), az.choice([2, 3]), 2, az.choice(["1f5c3a", "2f8a4b", "256a40", "4aa050", "1a4a34"]))
        for _ in range(34):
            px, py = az.randrange(20, 618), az.choice([az.randrange(5, 11), az.randrange(24, 29)])
            m.rect(px, py, 2, 2, az.choice(["d6587a", "f7c64a", "f7ecd2", "b070d0"]))
    m = marco("16323a", "4aa050", "1a3424", muro)
    az = random.Random(6)
    for _ in range(420):  # hiedra por los lados y abajo
        lado = az.randrange(3)
        px, py = [(az.randrange(3, 14), az.randrange(32, 300)), (az.randrange(625, 636), az.randrange(32, 300)),
                  (az.randrange(3, 636), az.randrange(290, 300))][lado]
        m.rect(px, py, 2, 2, az.choice(["2f8a4b", "256a40", "1f5c3a", "4aa050"]))
    m.guardar("3_marco.png")


# ---------------------------------------------------------------- 4: la cámara del oro
def piso4():
    s = Lienzo(AN, AL, "2e2418")
    y, x = rejilla()
    s.mascara(((x // 48 + y // 48) % 2) == 0, "382c1c")
    # Art déco: rombos concéntricos de latón en cada losa.
    r = np.abs((x % 48) - 24) + np.abs((y % 48) - 24)
    s.mascara(np.isin(r, (22, 18)), "6a4e22"); s.mascara(r == 10, "7a5a26"); s.mascara(r < 4, "8a6a2c")
    s.mascara(((x % 48) == 0) | ((y % 48) == 0), "1c140e")
    azar = random.Random(12)
    for _ in range(110):  # monedas sueltas, apagadas: no se confunden con las que valen
        px, py = azar.randrange(4, AN - 6), azar.randrange(4, AL - 5)
        s.rect(px, py, 3, 2, "8a6426"); s.rect(px, py, 2, 1, "a87e34")
    n = ruido(AN, AL, 50, 14)
    s.mascara((n < 0.4) & (tramado(n) > n * 1.8), "1e160e", 170)
    s.guardar("4_suelo.png")

    def muro(m):
        for k in range(38):  # planchas de acero remachadas
            px = 16 + k * 16
            m.rect(px, 4, 15, 27, "4a4650" if k % 2 else "524e58")
            for ry in (6, 28):
                m.pon(px + 2, ry, "8a8690"); m.pon(px + 12, ry, "8a8690")
        ny, nx = np.mgrid[0:304, 0:640]
        for px in (92, 220, 420, 548):  # puertas de caja fuerte
            d = np.hypot(nx - px, (ny - 17) * 1.0)
            m.mascara(d < 14, "14101e"); m.mascara(d < 13, "a8804e"); m.mascara(d < 11, "f7c64a"); m.mascara(d < 9, "8a6426")
            for k in range(6):
                a = math.tau * k / 6
                m.linea(px, 17, px + math.cos(a) * 7, 17 + math.sin(a) * 7, "f7ecd2")
            m.mascara(d < 3, "f7c64a")
        az = random.Random(8)
        for px in (40, 150, 280, 356, 484, 596):  # montones de lingotes y monedas
            for fila in range(5):
                for k in range(5 - fila):
                    lx = px - (5 - fila) * 5 + k * 10
                    m.rect(lx, 27 - fila * 4, 9, 4, "14101e"); m.rect(lx + 1, 28 - fila * 4 - 1, 7, 3, "f7c64a")
                    m.rect(lx + 1, 27 - fila * 4, 7, 1, "fff0b0"); m.rect(lx + 6, 28 - fila * 4, 2, 2, "f0813c")
        for _ in range(170):
            m.rect(az.randrange(18, 620), 29 - int(abs(az.gauss(0, 1.2))), 3, 2, az.choice(["f7c64a", "f0a83c", "c88a2c"]))
        m.rect(16, 3, 608, 2, "f7c64a")
    marco("4a4650", "f7c64a", "2c2830", muro).guardar("4_marco.png")


# ---------------------------------------------------------------- 5: el sótano del Dueño
def piso5():
    s = Lienzo(AN, AL, "1a1016")
    # Losas de basalto irregulares (Voronoi) con las juntas al rojo.
    azar = np.random.default_rng(21)
    pts = np.array([(gx * 44 + azar.uniform(4, 40), gy * 40 + azar.uniform(4, 36)) for gy in range(-1, 8) for gx in range(-1, 15)])
    y, x = rejilla()
    d = np.sqrt((x[..., None] - pts[:, 0]) ** 2 + (y[..., None] - pts[:, 1]) ** 2)
    orden = np.sort(d, axis=2)
    cual = d.argmin(axis=2)
    junta = orden[..., 1] - orden[..., 0]
    for k, col in enumerate(("1e1218", "231519", "1a0f15")):
        s.mascara(cual % 3 == k, col)
    s.mascara(junta < 5, "140b10")
    n = ruido(AN, AL, 64, 3)
    borde = np.minimum(np.minimum(x, AN - 1 - x), np.minimum(y, AL - 1 - y))
    calor = np.clip(n * 1.3 - 0.35 + np.clip(1 - borde / 70, 0, 1) * 0.6, 0, 1)
    s.mascara((junta < 1.6) & (calor > 0.25), "5a1a18"); s.mascara((junta < 1.3) & (calor > 0.5), "96301c")
    s.mascara((junta < 0.8) & (calor > 0.75), "d8602a")
    # En el centro, el sello de la casa: un círculo con los cuatro palos.
    r = np.hypot(x - 304, (y - 128))
    a = np.arctan2(y - 128, x - 304)
    for radio in (74, 70, 48):
        s.mascara(np.abs(r - radio) < 0.8, "5a2024")
    s.mascara((np.abs(np.sin(a * 4)) < 0.03) & (r > 48) & (r < 70), "5a2024")
    palo(s, 304, 69, "corazon"); palo(s, 304, 187, "picas"); palo(s, 245, 128, "trebol"); palo(s, 363, 128, "diamante")
    s.guardar("5_suelo.png")
    # Dónde va la lava viva (la hace latir el juego): solo las juntas calientes.
    lava = Lienzo(AN, AL)
    lava.mascara((junta < 1.8) & (calor > 0.42), "ff6a2a")
    lava.guardar("5_lava.png")

    def muro(m):
        m.rect(16, 4, 608, 27, "2a1218")
        ny, nx = np.mgrid[0:27, 0:608]
        fuego = ruido(608, 27, 12, 31) * 0.55 + ny / 27.0 * 0.75
        zona = m.a[4:31, 16:624]
        for u, col in ((0.55, "4a1a1c"), (0.72, "8a2a1c"), (0.88, "d8502a"), (1.02, "f7a63c")):
            zona[fuego > u] = (*c(col), 255)
        for px in range(16, 625, 38):  # pilares negros y, entre ellos, rejas
            m.rect(px - 5, 3, 10, 28, "14080c"); m.rect(px - 4, 3, 1, 28, "3a2024")
            for b in range(1, 5):
                m.rect(px + 5 + b * 6, 4, 1, 27, "1a0c10")
        for px in (54, 130, 206, 434, 510, 586):  # calaveras
            m.rect(px - 5, 9, 11, 9, "e0d0b8"); m.rect(px - 3, 18, 7, 3, "c8b498"); m.rect(px - 3, 12, 3, 3, "14080c")
            m.rect(px + 1, 12, 3, 3, "14080c"); m.pon(px, 16, "14080c")
            for t in (-2, 0, 2):
                m.pon(px + t, 19, "14080c")
    marco("2a1218", "d63d4f", "180a10", muro).guardar("5_marco.png")


def palo(s, cx, cy, cual):
    y, x = rejilla()
    u, v = (x - cx) / 8.0, (y - cy) / 8.0
    if cual == "diamante":
        m = np.abs(u) * 1.3 + np.abs(v) < 1.1
    elif cual == "corazon":
        m = (u * u + (-v * 1.0 + 0.1 - np.sqrt(np.abs(u)) * 0.6) ** 2) < 0.8
    elif cual == "picas":
        m = ((u * u + (v - 0.1 - np.sqrt(np.abs(u)) * 0.6) ** 2) < 0.7) | ((np.abs(u) < 0.16) & (v > 0) & (v < 1.3))
    else:
        m = (np.hypot(u, v + 0.5) < 0.48) | (np.hypot(u - 0.5, v - 0.2) < 0.48) | (np.hypot(u + 0.5, v - 0.2) < 0.48) \
            | ((np.abs(u) < 0.16) & (v > 0) & (v < 1.2))
    s.mascara(m, "6a2428")


# ---------------------------------------------------------------- el agua y las hojas que se mueven
def causticas():
    """La luz del agua: una red clara que encaja consigo misma, para pasar dos capas cruzadas."""
    n = 128
    azar = np.random.default_rng(5)
    pts = azar.uniform(0, n, (26, 2))
    todas = np.concatenate([pts + (dx * n, dy * n) for dx in (-1, 0, 1) for dy in (-1, 0, 1)])
    y, x = np.mgrid[0:n, 0:n]
    d = np.sort(np.sqrt((x[..., None] - todas[:, 0]) ** 2 + (y[..., None] - todas[:, 1]) ** 2), axis=2)
    k = d[..., 1] - d[..., 0]
    a = np.zeros((n, n, 4), np.uint8)
    a[..., :3] = 255
    a[..., 3] = np.where(k < 1.6, 255, np.where(k < 3.2, 110, 0))
    l = Lienzo(n, n); l.a = a
    l.guardar("causticas.png")


def pez():
    """Un pez de lado (dos fotogramas): el color se lo pone el juego."""
    l = Lienzo(28, 8)
    for f, cola in ((0, (1, 6)), (1, (2, 5))):
        x = f * 14
        l.rect(x + 4, 2, 7, 4, "ffffff"); l.rect(x + 5, 1, 5, 6, "ffffff"); l.rect(x + 11, 3, 1, 2, "ffffff")
        l.rect(x + 1, cola[0], 2, cola[1] - cola[0] + 1, "d0d0d0"); l.rect(x + 3, 3, 1, 2, "d0d0d0")
        l.pon(x + 9, 3, "14101e")
    l.guardar("pez.png")


# ---------------------------------------------------------------- la portada
def portada():
    """El casino de noche, desde la calle: cielo, ciudad, el edificio y el asfalto mojado."""
    f = Lienzo(640, 360, "0c0a1e")
    y, x = rejilla(640, 360)
    grad = y / 300.0
    for u, col in ((0.18, "140f2c"), (0.38, "1f1440"), (0.56, "331a52"), (0.72, "56225c"), (0.86, "86305c")):
        s = np.clip((grad - u) * 9 + 0.5, 0, 1)
        f.mascara((s > tramado(s)) & (y < 300), col)
    az = random.Random(1)
    for _ in range(170):
        px, py = az.randrange(640), int(az.random() ** 1.6 * 170)
        f.pon(px, py, az.choice(["f7ecd2", "a89ac0", "6f5a90"]))
    for capa, (col, luz, base, minimo, maximo) in enumerate((("2a1648", "8a4a70", 292, 50, 150), ("1a0e32", "c08a56", 300, 30, 112))):
        px = -10
        while px < 650:  # dos filas de rascacielos con ventanas
            an, al = az.randrange(22, 46), az.randrange(minimo, maximo)
            if capa == 1 and 150 < px < 470:
                al = int(al * 0.5)
            f.rect(px, base - al, an, al, col)
            if az.random() < 0.4:
                f.rect(px + an // 2, base - al - 12, 1, 12, col); f.pon(px + an // 2, base - al - 13, "d63d4f")
            for wy in range(base - al + 4, base - 4, 6):
                for wx in range(px + 3, px + an - 4, 5):
                    if az.random() < 0.3:
                        f.rect(wx, wy, 2, 3, luz)
            px += an + az.randrange(0, 5)
    # El casino: cuerpo central, dos alas, cúpula y marquesina.
    for bx, by, an, al, col in ((112, 128, 416, 172, "2c1238"), (152, 96, 336, 204, "3a1648"), (232, 60, 176, 240, "481c56")):
        f.rect(bx - 2, by - 2, an + 4, al, "14081e"); f.rect(bx, by, an, al, col); f.rect(bx, by, an, 3, "8f2f6a"); f.rect(bx, by + 5, an, 1, "f7c64a")
        for wx in range(bx + 8, bx + an - 10, 16):
            f.rect(wx, by + 10, 2, al, "22102e")
    for wy in range(140, 286, 22):  # las ventanas de las alas
        for wx in list(range(122, 150, 12)) + list(range(494, 524, 12)):
            f.rect(wx, wy, 7, 12, "f7a63c" if az.random() < 0.6 else "6a2a4c"); f.rect(wx, wy, 7, 2, "14081e")
    d = np.hypot(x - 320, (y - 62) * 1.15)
    cup = (d < 58) & (y < 60)
    f.mascara(cup, "6a2a6c"); f.mascara(cup & (((x - 320) // 9) % 2 == 0), "7e347a"); f.mascara(cup & (d > 55), "f7c64a")
    f.rect(318, -4, 4, 10, "f7c64a")
    # La calle mojada: reflejos rotos de todo lo de arriba.
    f.rect(0, 298, 640, 62, "120a1e"); f.rect(0, 298, 640, 2, "3a2048")
    for py in range(302, 360):
        origen = 300 - int((py - 300) * 2.6)
        if origen < 0:
            continue
        desvio = int(round(math.sin(py * 1.7) * 2 + math.sin(py * 0.6) * 2))
        fila = np.roll(f.a[max(origen, 0)].copy(), desvio, axis=0)
        k = 0.42 * (1 - (py - 300) / 75.0)
        if py % 3 == 0:
            k *= 0.4
        f.a[py, :, :3] = (f.a[py, :, :3] * (1 - k) + fila[:, :3] * k).astype(np.uint8)
    for px in range(20, 640, 92):
        f.rect(px, 344, 44, 3, "4a3a5c", 130)
    f.guardar("portada.png")


def guante():
    """La mano de la casa: guante blanco con gemelo de oro. Tres posturas: abierta, cerrada y pillada."""
    l = Lienzo(96, 40)
    for f in range(3):
        x = f * 32
        l.rect(x + 11, 24, 11, 16, "2a1f3d"); l.rect(x + 10, 21, 13, 4, "f7ecd2"); l.rect(x + 20, 22, 2, 2, "f7c64a")
        l.rect(x + 10, 11, 13, 11, "ffffff"); l.rect(x + 21, 12, 2, 9, "cfc4d8")
        dedos = {0: ((10, 3), (13, 1), (17, 1), (20, 3)), 1: ((10, 7), (13, 6), (17, 6), (20, 7)), 2: ((9, 2), (13, 0), (18, 0), (22, 2))}[f]
        for dx, dy in dedos:
            l.rect(x + dx, dy, 3, 12 - dy, "ffffff"); l.rect(x + dx + 2, dy + 1, 1, 11 - dy, "cfc4d8")
        l.rect(x + (6 if f != 1 else 8), 12 if f != 1 else 14, 5, 3, "ffffff")
        for dx in (13, 16, 19):
            l.rect(x + dx, 14, 1, 4, "cfc4d8")
        if f == 2:
            l.rect(x + 13, 13, 8, 5, "d63d4f")
    borde_negro(l).guardar("guante.png")


# ---------------------------------------------------------------- las salas especiales
def _luz_de_sala(s, claro, oscuro):
    """Un poco más vivo en medio y más apagado hacia las paredes, a tramas."""
    y, x = rejilla()
    d = np.hypot((x - AN / 2) / (AN / 2), (y - AL / 2) / (AL / 2))
    t = tramado(d)
    for base, tono in ((claro, 0), (oscuro, 1)):
        zona = (np.clip(0.62 - d, 0, 1) * 0.9 if tono == 0 else np.clip(d - 0.72, 0, 1) * 1.1) > t
        s.mascara(zona, base, 46 if tono == 0 else 96)


def _cenefa(s, oro, sombra):
    """El borde tejido de la moqueta: dos hilos de oro y rombos."""
    for m, color in ((7, sombra), (8, oro), (15, sombra), (16, oro)):
        s.rect(m, m, AN - 2 * m, 1, color); s.rect(m, AL - 1 - m, AN - 2 * m, 1, color)
        s.rect(m, m, 1, AL - 2 * m, color); s.rect(AN - 1 - m, m, 1, AL - 2 * m, color)
    for x in range(20, AN - 16, 12):
        for y in (12, AL - 13):
            s.pon(x, y, oro); s.pon(x - 1, y, sombra); s.pon(x + 1, y, sombra); s.pon(x, y - 1, sombra); s.pon(x, y + 1, sombra)
    for y in range(24, AL - 20, 12):
        for x in (12, AN - 13):
            s.pon(x, y, oro); s.pon(x - 1, y, sombra); s.pon(x + 1, y, sombra); s.pon(x, y - 1, sombra); s.pon(x, y + 1, sombra)


PALOS = {
    "p": ["...#...", "..###..", ".#####.", "#######", "#######", ".#.#.#.", "...#...", "..###.."],
    "c": [".##.##.", "#######", "#######", "#######", ".#####.", "..###..", "...#..."],
    "d": ["...#...", "..###..", ".#####.", "#######", ".#####.", "..###..", "...#..."],
    "t": ["..###..", "..###..", "##.#.##", "#######", "##.#.##", "...#...", "..###.."],
}


def _palo(s, x, y, cual, color, alfa=255):
    for j, fila in enumerate(PALOS[cual]):
        for i, ch in enumerate(fila):
            if ch == "#":
                s.pon(x + i - 3, y + j - 3, color, alfa)


def sala_tienda():
    """Moqueta de tienda buena: ojivas trenzadas en dos verdes y una flor de oro en cada cruce."""
    s = Lienzo(AN, AL, "173f38")
    y, x = rejilla()
    onda = np.sin(y * math.tau / 48.0) * 10.0
    for signo in (1, -1):
        d = np.abs(((x + signo * onda + 16) % 32) - 16)
        s.mascara(d < 2.6, "1f5448"); s.mascara(d < 1.0, "2a6a58")
    celda = ((x // 32 + (y + 12) // 24) % 2) == 0
    s.mascara(celda & ((x + y) % 4 == 0), "1b4940")
    for j in range(0, AL // 24 + 2):
        for i in range(0, AN // 32 + 2):
            if (i + j) % 2 == 0:
                px, py = i * 32, j * 24
                for dx, dy in ((0, -3), (0, 3), (-3, 0), (3, 0)):
                    s.pon(px + dx, py + dy, "8a7a3c"); s.pon(px + dx // 3 * 2, py + dy // 3 * 2, "6a6a3c")
                s.pon(px, py, "c8a048")
    _luz_de_sala(s, "4a9a7c", "0c2422")
    _cenefa(s, "a08840", "0f2e2a")
    s.guardar("sala_tienda.png")


def sala_evento():
    """El reservado: noche azul con rayos déco que salen del centro y los cuatro palos bordados."""
    s = Lienzo(AN, AL, "18294a")
    y, x = rejilla()
    dx, dy = x - AN / 2, (y - AL / 2) * 1.25
    d, ang = np.hypot(dx, dy), np.arctan2(dy, dx)
    s.mascara((np.floor(ang * 24 / math.pi).astype(int) % 2 == 0) & (d > 74), "1d3156")
    for r, color in ((74, "2c4a7a"), (78, "14223e"), (124, "24406c"), (170, "24406c"), (216, "24406c"), (262, "24406c")):
        s.mascara(np.abs(d - r) < 1.0, color)
    s.mascara(d < 73, "152542")
    for i in range(16):
        a = i * math.tau / 16
        for r, cual in ((101, "pcdt"[i % 4]), (193, "dtpc"[i % 4])):
            _palo(s, round(AN / 2 + math.cos(a) * r), round(AL / 2 + math.sin(a) * r / 1.25), cual, "35588c")
    az = random.Random(15)
    for _ in range(90):
        px, py = az.randrange(20, AN - 20), az.randrange(20, AL - 20)
        s.pon(px, py, az.choice(["5a7ab0", "8a9ac0", "c8a048"]), 170)
    _luz_de_sala(s, "4a78b8", "0a1022")
    _cenefa(s, "6a86b8", "0e1830")
    s.guardar("sala_evento.png")


def sala_tesoro():
    """Mármol morado en damero, con vetas y taraceas de oro en las esquinas de cada losa."""
    s = Lienzo(AN, AL, "33234f")
    y, x = rejilla()
    s.mascara(((x // 32 + y // 32) % 2) == 0, "2b1d44")
    for semilla, color in ((41, "44306a"), (57, "3c2a5e")):
        veta = np.abs(ruido(AN, AL, 34, semilla) - 0.5)
        s.mascara((veta < 0.012) & (tramado(veta) < 0.8), color)
    s.mascara((x % 32 == 0) | (y % 32 == 0), "20153a")
    s.mascara(((x % 32 == 1) & (y % 32 > 0)) | ((y % 32 == 1) & (x % 32 > 0)), "42305f")
    for j in range(AL // 32 + 1):
        for i in range(AN // 32 + 1):
            if (i + j) % 2:
                for a in range(-3, 4):
                    k = 3 - abs(a)
                    s.rect(i * 32 + a, j * 32 - k, 1, 2 * k + 1, "7a5a34" if k else "5a4030")
                s.pon(i * 32, j * 32, "e0b050"); s.pon(i * 32 - 1, j * 32 - 1, "b08840")
    _luz_de_sala(s, "8a68c0", "150c28")
    _cenefa(s, "b08840", "20153a")
    s.guardar("sala_tesoro.png")


def sala_apuestas():
    """La sala de juego: granate con ruletas tejidas y un palo en cada hueco."""
    s = Lienzo(AN, AL, "431427")
    y, x = rejilla()
    cx, cy = (x % 64) - 32, (y % 64) - 32
    d, ang = np.hypot(cx, cy), np.arctan2(cy, cx)
    s.mascara(d < 28, "4f1a2e")
    s.mascara((d < 26) & (d > 17) & (np.floor(ang * 8 / math.pi).astype(int) % 2 == 0), "34101f")
    for r, color in ((28, "7a4030"), (17, "6a3430"), (6, "7a4030")):
        s.mascara(np.abs(d - r) < 0.8, color)
    s.mascara(d < 2.4, "b88038")
    for j in range(AL // 64 + 1):
        for i in range(AN // 64 + 1):
            _palo(s, i * 64, j * 64, "cpdt"[(i + 2 * j) % 4], "8a2c40" if (i + 2 * j) % 2 == 0 else "240a18")
    _luz_de_sala(s, "b84858", "1c0812")
    _cenefa(s, "a87838", "2a0c1a")
    s.guardar("sala_apuestas.png")


if __name__ == "__main__":
    piso1(); piso2(); piso3(); piso4(); piso5()
    sala_tienda(); sala_evento(); sala_tesoro(); sala_apuestas()
    causticas(); pez(); portada(); guante()
