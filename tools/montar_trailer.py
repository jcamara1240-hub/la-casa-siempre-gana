"""Monta el tráiler: corta las tomas de tests/trailer.gd al compás de musica_trailer.py, mueve la
cámara, pone los rótulos con la letra del juego y mezcla el sonido.

Un compás son 100 fotogramas a 60 por segundo; un pulso, 25. Todo el guion va en compases.

Las tomas en español van en una carpeta con el mismo nombre acabado en "es" (tomas y tomases).

Uso:  python tools/montar_trailer.py TOMAS musica.wav salida.mp4 es|en [fotograma...]
Con fotogramas al final, solo los dibuja a PNG junto a la salida, para mirarlos antes de montar.
"""
import math
import re
import subprocess
import sys
import wave
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

RAIZ = Path(__file__).resolve().parent.parent
FPS, COMPAS, PULSO = 60, 100, 25
AN, AL, K = 1920, 1080, 3
FS = 44100
CREMA, ORO, ROSA, NEGRO = (247, 236, 210), (247, 198, 74), (255, 92, 104), (20, 16, 30)
TOTAL = 37 * COMPAS

TOMAS, MUSICA, SALIDA, IDIOMA = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3]), sys.argv[4]
REGISTRO = (TOMAS / "log.txt").read_text()
MARCAS = {a: int(b) for a, b in re.findall(r"MARCA (\S+) (\d+)", REGISTRO)}
# Dónde estaban el jugador y su rival (o su compañero) en cada fotograma
SITIOS = {int(a): tuple(map(int, b)) for a, *b in re.findall(r"^P (\d+) (-?\d+) (-?\d+) (-?\d+) (-?\d+)", REGISTRO, re.M)}
TOMAS_ES = TOMAS if IDIOMA == "es" else TOMAS.with_name(TOMAS.name + "es")


def di(es, en):
    return es if IDIOMA == "es" else en


# ---------------------------------------------------------------- el guion
# (compás, marca, desde, cámara): la cámara es (x, y, aumento al empezar, aumento al acabar) en 640x360,
# o (None, peso, aumento, aumento) para seguir la pelea: con peso 0 al jugador, con 1 a su rival
GUION = [
    (0, "calle", 40, (320, 200, 1.0, 1.35)),
    (1, "vs_dueno", 128, (320, 170, 1.05, 1.22)),
    (1.5, None, 0, None),
    (2, "piso_1", 45, (None, 0, 1.55, 1.45)),
    (3, "piso_2", 60, (None, 0, 1.4, 1.5)),
    (4, "piso_3", 60, (190, 360, 1.28, 1.34)),
    (5, "piso_4", 60, (190, 360, 1.34, 1.28)),
    (6, "orden", 6, (218, 296, 1.7, 1.8)),
    (7, "piso_5", 60, (None, 0, 1.5, 1.2)),
    (8, "piso_5", 200, (None, 0, 1.2, 1.0)),
    (9, "vs_dueno", 98, (250, 190, 1.35, 1.6)),
    (10, "trampa_entra", 5, (130, 270, 1.9, 2.1)),
    (11, "trampa_pillada", 0, (320, 180, 1.25, 1.0)),
    (12, "caja_gira", 22, (320, 160, 1.0, 1.14)),
    (13, "trile_mezcla", 75, (320, 180, 1.0, 1.0)),
    (13.5, "trile_gana", 0, (320, 180, 1.0, 1.0)),
    (14, "doble_1", 14, (320, 180, 1.0, 1.08)),
    (15, "presta_da", 2, (320, 180, 1.0, 1.05)),
    (15.5, "barra_da", 6, (320, 180, 1.0, 1.05)),
    (16, "colec_da", 0, (320, 180, 1.0, 1.05)),
    (16.5, "panel_tablon", 18, (320, 170, 1.0, 1.08)),
    (17, "ascensor_2", 26, (320, 180, 1.0, 1.0)),
    (18, "vs_poker", 54, (320, 180, 1.0, 1.0)),
    (19, "vs_revolver", 54, (320, 180, 1.0, 1.0)),
    (20, "vs_dueno", 54, (320, 180, 1.0, 1.0)),
    (21, "jefe_pez", 70, (None, 0.62, 1.38, 1.46)),
    (21.5, "jefe_ruleta", 145, (None, 0.62, 1.38, 1.46)),
    (22, "jefe_tragaperras", 100, (None, 0.62, 1.38, 1.46)),
    (22.5, "jefe_dados", 112, (None, 0.62, 1.38, 1.46)),
    (23, "jefe_bingo", 78, (None, 0.62, 1.38, 1.46)),
    (23.5, "jefe_poker", 122, (None, 0.62, 1.38, 1.46)),
    (24, "jefe_coctelero", 118, (None, 0.62, 1.38, 1.46)),
    (24.5, "jefe_revolver", 122, (None, 0.62, 1.38, 1.46)),
    (25, "jefe_baccarat", 100, (None, 0.62, 1.38, 1.46)),
    (25.5, "jefe_dueno", 118, (None, 0.62, 1.38, 1.46)),
    (26, "coop", 20, (None, 0.5, 1.4, 1.35)),
    (27, "coop", 150, (None, 0.5, 1.35, 1.1)),
    (28, "seleccion", 0, (320, 100, 1.0, 1.03)),
    (28.5, "panel_coleccionista", 26, (430, 150, 1.25, 1.35)),
    (29, "piso_4", 160, (None, 0, 1.4, 1.45)),
    (29.5, "piso_5", 330, (None, 0, 1.35, 1.45)),
    (30, "apuesta_vuelta", -221, (320, 176, 1.0, 1.3)),
    (33, "final", 16, (320, 180, 1.0, 1.0)),
]
# (compás, cuánto dura en compases, texto, color, tamaño, altura)
ABAJO, MEDIO = 262, 180
ROTULOS = [
    (0.3, 0.69, di("LA CASA", "THE HOUSE"), CREMA, 9, MEDIO),
    (1.0, 0.49, di("SIEMPRE GANA", "ALWAYS WINS"), ROSA, 8, 296),
    (1.5, 0.25, di("HASTA", "UNTIL"), CREMA, 9, MEDIO),
    (1.75, 0.25, di("ESTA NOCHE", "TONIGHT"), ORO, 11, MEDIO),
    (2.0, 1.85, di("UN ROGUELIKE DE CASINO", "A CASINO ROGUELIKE"), ORO, 6, ABAJO),
    (4.0, 1.85, di("DISPARAN TUS CARTAS", "YOUR CARDS DO THE SHOOTING"), CREMA, 5, 52),
    (6.0, 0.95, di("EL ORDEN LO ES TODO", "ORDER IS EVERYTHING"), ORO, 6, 96),
    (7.0, 1.9, di("REVIENTA LA BANCA", "BREAK THE BANK"), ORO, 7, ABAJO),
    (9.0, 0.96, di("LA CASA HACE TRAMPAS", "THE HOUSE CHEATS"), ROSA, 7, 306),
    (10.25, 0.73, di("PÍLLALA", "CATCH IT"), CREMA, 7, 74),
    (12.0, 0.92, di("ÁBRELA", "CRACK IT"), ORO, 7, ABAJO + 6),
    (13.0, 0.92, di("SÍGUELA", "FOLLOW IT"), ORO, 7, ABAJO + 6),
    (14.0, 0.92, di("DÓBLALO", "DOUBLE IT"), ORO, 7, ABAJO + 6),
    (15.0, 0.46, di("PÍDELO", "BORROW IT"), ORO, 7, ABAJO + 6),
    (15.5, 0.46, di("BÉBETELO", "DRINK IT"), ORO, 7, ABAJO + 6),
    (16.0, 0.46, di("CÁMBIALA", "TRADE IT"), ORO, 7, ABAJO + 6),
    (16.5, 0.46, di("FÍRMALO", "SIGN IT"), ORO, 7, ABAJO + 6),
    (17.0, 0.95, di("5 PISOS", "5 FLOORS"), CREMA, 8, 300),
    (18.72, 0.27, "13", ROSA, 22, MEDIO),
    (19.72, 0.27, di("JEFES", "BOSSES"), ROSA, 16, MEDIO),
    (26.0, 0.95, di("TRAE A ALGUIEN", "BRING A FRIEND"), ORO, 7, ABAJO),
    (27.0, 0.95, di("EN EL SOFÁ O EN LÍNEA", "ON THE COUCH OR ONLINE"), CREMA, 6, ABAJO),
    (28.0, 0.49, di("6 PERSONAJES", "6 GAMBLERS"), CREMA, 8, 300),
    (28.5, 0.49, di("88 CARTAS", "88 CARDS"), ORO, 8, 300),
    (29.0, 0.49, di("44 OBJETOS", "44 ITEMS"), ORO, 8, ABAJO),
    (29.5, 0.49, di("0 PIEDAD", "0 MERCY"), ROSA, 8, ABAJO),
    (30.4, 1.1, di("¿HAS CAÍDO?", "DEAD?"), CREMA, 6, 322),
    (31.6, 1.05, di("TE QUEDA UNA CARTA", "ONE CARD LEFT"), ORO, 6, 322),
    (34.0, 2.7, di("UN ROGUELIKE DONDE LA CASA HACE TRAMPAS", "A CASINO ROGUELIKE WHERE THE HOUSE CHEATS"),
     CREMA, 3, 236),
]
SIN_BANDA = {MEDIO}
# Golpes de cámara: (compás, fuerza, destello)
GOLPES = [(1, 9, .5), (1.5, 6, 0), (1.75, 6, 0), (2, 16, .9), (3, 7, .35), (4, 9, .45), (5, 7, .35), (7, 18, .9), (8, 9, .5),
          (9, 8, .3), (11, 20, .8), (12, 6, .3), (13, 5, .3), (14, 5, .3), (15, 5, .3), (16, 5, .3), (18, 8, .4), (19, 8, .4),
          (20, 8, .4), (18.75, 8, 0), (19.75, 8, 0), (21, 18, .9), (26, 14, .7), (27, 7, .4), (28, 7, .4), (28.5, 5, .2), (29, 7, .4),
          (29.5, 5, .2), (33, 22, 1.0)] + [(21.5 + i / 2, 6, .3) for i in range(9)]
# Sonidos del juego puestos a mano: (compás, archivo, volumen)
SONIDOS = [(1.5, "impacto_fuerte", .5), (1.75, "impacto_fuerte", .6), (2, "explosion", .5), (6.54, "mult", .7), (7, "premio_gordo", .55),
           (7, "explosion", .6), (11, "impacto_fuerte", .8), (17.9, "comprar", .5), (18.75, "impacto_fuerte", .7),
           (19.75, "impacto_fuerte", .7), (21, "explosion", .6), (26, "victoria", .3), (30, "derrota", .35), (33, "premio_gordo", .6),
           (33, "explosion", .6)]
CLIPS = [(int(c * COMPAS), m, d, cam) for c, m, d, cam in GUION]


# ---------------------------------------------------------------- la letra del juego
def fuente():
    hoja = np.array(Image.open(RAIZ / "assets/fuente/pixel2.png").convert("RGBA"))[..., 3] > 100
    letras = {}
    for linea in (RAIZ / "assets/fuente/pixel2.fnt").read_text().splitlines():
        if linea.startswith("char "):
            d = {k: int(v) for k, v in re.findall(r"(\w+)=(-?\d+)", linea)}
            letras[chr(d["id"])] = (hoja[d["y"]:d["y"] + d["height"], d["x"]:d["x"] + d["width"]], d["xadvance"], d["yoffset"])
    return letras


LETRAS = fuente()
GUARDADO = {}


def rotulo(texto, color, tam):
    """El texto con su borde y su sombra, en RGBA a tamaño de salida."""
    if (texto, color, tam) in GUARDADO:
        return GUARDADO[texto, color, tam]
    an = sum(LETRAS.get(c, LETRAS[" "] if " " in LETRAS else (None, 6, 0))[1] if c != " " else 7 for c in texto)
    m = np.zeros((28, an + 2), np.uint8)  # con sitio para las tildes
    x = 1
    for c in texto:
        if c == " ":
            x += 7
            continue
        g, avance, dy = LETRAS[c]
        m[7 + dy:7 + dy + g.shape[0], x:x + g.shape[1]] |= g.astype(np.uint8)
        x += avance
    e = max(int(round(tam * K / 2)), 1)  # los dibujos de la letra ya van a doble tamaño
    m = cv2.resize(m * 255, None, fx=e, fy=e, interpolation=cv2.INTER_NEAREST)
    b = max(int(tam * 1.15), 4)
    m = cv2.copyMakeBorder(m, b * 3, b * 3, b * 3, b * 3, cv2.BORDER_CONSTANT)
    borde = cv2.dilate(m, np.ones((b * 2 + 1, b * 2 + 1), np.uint8))
    sombra = np.roll(borde, (b, 0), (0, 1))
    rgba = np.zeros(m.shape + (4,), np.uint8)
    rgba[np.maximum(borde, sombra) > 0] = NEGRO + (255,)
    alto = m.shape[0]
    oscuro = tuple(int(v * 0.72) for v in color)
    llena = np.zeros(m.shape + (3,), np.uint8)
    llena[: alto // 2 + e] = color
    llena[alto // 2 + e:] = oscuro
    rgba[m > 0, :3] = llena[m > 0]
    if rgba.shape[1] > AN - 60:
        f = (AN - 60) / rgba.shape[1]
        rgba = cv2.resize(rgba, None, fx=f, fy=f, interpolation=cv2.INTER_AREA)
    GUARDADO[texto, color, tam] = rgba
    return rgba


def pega(img, rgba, cx, cy, escala=1.0, alfa=1.0, blanco=0.0):
    if abs(escala - 1) > 0.01:
        rgba = cv2.resize(rgba, None, fx=escala, fy=escala, interpolation=cv2.INTER_LINEAR)
    h, w = rgba.shape[:2]
    x, y = int(cx - w / 2), int(cy - h / 2)
    x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + w, AN), min(y + h, AL)
    if x1 <= x0 or y1 <= y0:
        return
    t = rgba[y0 - y:y1 - y, x0 - x:x1 - x]
    zona = img[y0:y1, x0:x1]
    color = t[..., :3]
    if blanco > 0:
        color = cv2.addWeighted(color, 1 - blanco, np.full_like(color, 255), blanco, 0)
    if alfa >= 1 and abs(escala - 1) <= 0.01:
        cv2.copyTo(color, t[..., 3], zona)
        return
    a = cv2.merge([cv2.convertScaleAbs(t[..., 3], alpha=alfa)] * 3)
    zona[:] = cv2.add(cv2.multiply(color, a, scale=1 / 255), cv2.multiply(zona, cv2.bitwise_not(a), scale=1 / 255))


# ---------------------------------------------------------------- cada fotograma
MONEDA = np.array(Image.open(RAIZ / "assets/encuentros/moneda_grande.png").convert("RGBA"))


def toma(marca, n):
    f = max(MARCAS[marca] + n, 0)
    # El cartel del final, siempre con el nombre con el que se busca el juego: el de la toma en español
    carpeta = TOMAS_ES if marca == "final" else TOMAS
    img = cv2.imread(str(carpeta / f"f{f:08d}.png"))
    return cv2.cvtColor(img, cv2.COLOR_BGR2RGB)


def suave(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def clip_en(f):
    i = max(k for k, c in enumerate(CLIPS) if c[0] <= f)
    return CLIPS[i], (CLIPS[i + 1][0] if i + 1 < len(CLIPS) else TOTAL)


def sigue(marca, n, peso, z0, z1):
    """La cámara va detrás de la pelea sin dar tirones: la media de medio segundo alrededor."""
    m = MARCAS[marca] + n
    xs, ys, total = 0.0, 0.0, 0.0
    for d in range(-24, 25, 3):
        if m + d not in SITIOS:
            continue
        a, b, c, e = SITIOS[m + d]
        v = 1 - abs(d) / 27
        xs += (a + (c - a) * peso) * v
        ys += (b + (e - b) * peso) * v
        total += v
    if total == 0:
        return 320, 180, z0, z1
    return xs / total, ys / total + 30, z0, z1  # un poco por debajo, para que el rótulo no lo tape


def banda(img, y, alto, entra, sale):
    """La franja inclinada de detrás del rótulo, con su filo dorado."""
    w = int(AN * 1.06 * entra)
    x1, x0 = w, int(AN * 1.06 * (1 - sale))
    if x1 - x0 < 4:
        return
    h = alto // 2
    q = np.array([[x0 - 20, y - h + 10], [x1, y - h - 10], [x1, y + h - 10], [x0 - 20, y + h + 10]], np.int32)
    a, b = max(y - h - 24, 0), min(y + h + 24, AL)
    zona = img[a:b]
    capa = zona.copy()
    cv2.fillPoly(capa, [q - [0, a]], (18, 10, 28), cv2.LINE_AA)
    zona[:] = cv2.addWeighted(capa, 0.86, zona, 0.14, 0)
    for k in (0, 3):
        cv2.line(img, tuple(map(int, q[k])), tuple(map(int, q[(k + 1) if k == 0 else 2])), ORO, 6, cv2.LINE_AA)


def dibuja(f):
    (ini, marca, desde, cam), fin = clip_en(f)
    if marca is None:  # la moneda en el aire, en negro
        img = np.zeros((AL, AN, 3), np.uint8)
        img[:] = (12, 8, 18)
        c = MONEDA[:, (f // 2 % 8) * 72:(f // 2 % 8) * 72 + 72]
        c = cv2.resize(c, None, fx=11, fy=11, interpolation=cv2.INTER_NEAREST)
        c[..., :3] = c[..., :3] // 3
        pega(img, c, AN / 2, AL / 2)
    else:
        img = cv2.resize(toma(marca, desde + f - ini), (AN, AL), interpolation=cv2.INTER_NEAREST)
        x, y, z0, z1 = sigue(marca, desde + f - ini, *cam[1:]) if cam[0] is None else cam
        k = (f - ini) / max(fin - ini, 1)
        z = z0 + (z1 - z0) * (suave(k) if ini == 30 * COMPAS else k)
        if 2 * COMPAS <= ini < 30 * COMPAS:
            z *= 1 + 0.10 * (1 - min((f - ini) / 9, 1)) ** 2  # entra de golpe
            if not (900 <= f < 1100):
                z *= 1 + 0.014 * max(0, 1 - (f % PULSO) / 9)  # y late con el bombo
        dx = dy = 0.0
        for c, fuerza, _ in GOLPES:
            q = f - c * COMPAS
            if 0 <= q < 22:
                v = fuerza * (1 - q / 22) ** 2
                dx += math.sin(q * 2.3 + c) * v
                dy += math.cos(q * 2.9 + c * 2) * v
                z = max(z, 1 + v / 700)
        if z > 1.002 or dx or dy:
            cx, cy = x * K, y * K
            w, h = AN / z, AL / z
            x0 = min(max(cx - w / 2 + dx / z, 0), AN - w)
            y0 = min(max(cy - h / 2 + dy / z, 0), AL - h)
            img = cv2.warpAffine(img, np.float32([[z, 0, -x0 * z], [0, z, -y0 * z]]), (AN, AL), flags=cv2.INTER_LINEAR)
    for c, dur, texto, color, tam, y in ROTULOS:
        q = f - round(c * COMPAS)
        n = round(dur * COMPAS)
        if not 0 <= q < n:
            continue
        entra = min(q / 6, 1)
        sale = min((n - q) / 5, 1)
        r = rotulo(texto, color, tam)
        if y in SIN_BANDA and c > 18:  # encima de un retrato: se apaga lo de detrás
            img = cv2.convertScaleAbs(img, alpha=0.3)
        if y not in SIN_BANDA:
            banda(img, y * K, int(r.shape[0] * 0.62), suave(q / 7), suave((n - q) / 6))
        pega(img, rotulo(texto, color, tam), AN / 2, y * K, 1 + 0.9 * (1 - entra) ** 2, min(entra * 2 + 0.2, 1, sale),
             max(0, 1 - q / 7))
    for c, _, luz in GOLPES:
        q = f - c * COMPAS
        if luz and 0 <= q < 9:
            img = cv2.addWeighted(img, 1, np.full_like(img, 255), luz * 0.75 * (1 - q / 9) ** 1.5, 0)
    if f < 25:
        img = cv2.convertScaleAbs(img, alpha=f / 25)
    if f > TOTAL - 45:
        img = cv2.convertScaleAbs(img, alpha=max(TOTAL - 1 - f, 0) / 45)
    return img


# ---------------------------------------------------------------- el sonido
def lee(ruta):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(ruta), "-f", "f32le", "-ac", "2", "-ar", str(FS), "-"],
                       capture_output=True, check=True).stdout
    return np.frombuffer(r, "<f4").reshape(-1, 2).copy()


def sonido(destino):
    n = int(TOTAL / FPS * FS)
    mus = lee(MUSICA)[:n]
    mus = np.pad(mus, ((0, n - len(mus)), (0, 0)))
    juego = lee(TOMAS / "f.wav")
    efectos = np.zeros((n, 2))
    m = int(FS * 0.012)
    for i, (ini, marca, desde, _) in enumerate(CLIPS):
        if marca is None:
            continue
        fin = CLIPS[i + 1][0] if i + 1 < len(CLIPS) else TOTAL
        a, b = int(ini / FPS * FS), min(int(fin / FPS * FS), n)
        o = int((MARCAS[marca] + desde) / FPS * FS)
        x = juego[o:o + b - a].copy()
        if len(x) < 2 * m:
            continue
        x[:m] *= np.linspace(0, 1, m)[:, None]
        x[-m:] *= np.linspace(1, 0, m)[:, None]
        nivel = np.sqrt((x ** 2).mean()) + 1e-4
        # Cada toma a su sitio: un tiroteo no tapa la música y una carta que se gira se oye
        x *= min(0.075 / nivel, 1.6) * (1.5 if ini >= 3000 else 1.0)
        efectos[a:a + len(x)] += x * min(1, 0.4 / max(np.abs(x).max(), 1e-4))
    for c, nombre, v in SONIDOS:
        x = lee(RAIZ / f"assets/sonido/{nombre}.wav")
        a = int(c * COMPAS / FPS * FS)
        x = x[: n - a]
        efectos[a:a + len(x)] += x * v * 0.6
    # Con mucho ruido en la sala, la música cede un poco
    env = np.convolve(np.abs(efectos).max(1), np.ones(4410) / 4410, "same")
    mezcla = mus * 0.8 * (1 - np.clip(env * 1.4, 0, 0.3))[:, None] + efectos
    mezcla = np.tanh(mezcla * 1.05) * 0.96
    with wave.open(str(destino), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(FS)
        w.writeframes((mezcla * 32767).astype("<i2").tobytes())


def main():
    if len(sys.argv) > 5:
        for f in map(int, sys.argv[5:]):
            Image.fromarray(dibuja(f)).save(SALIDA.parent / f"m{f:05d}.png")
        return
    wav = SALIDA.with_suffix(".wav")
    sonido(wav)
    orden = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{AN}x{AL}", "-r", str(FPS), "-i", "-",
             "-i", str(wav), "-af", "loudnorm=I=-14:TP=-1.2:LRA=11", "-ar", "48000", "-c:v", "libx264", "-preset", "veryfast",
             "-crf", "21", "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
             "-vf", "scale=out_color_matrix=bt709", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", "-shortest",
             str(SALIDA.with_suffix(".tmp.mp4"))]
    p = subprocess.Popen(orden, stdin=subprocess.PIPE)
    for f in range(TOTAL):
        p.stdin.write(dibuja(f).tobytes())
    p.stdin.close()
    if p.wait() == 0:
        SALIDA.with_suffix(".tmp.mp4").rename(SALIDA)
        wav.unlink()


main()
