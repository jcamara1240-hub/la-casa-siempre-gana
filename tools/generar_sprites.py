"""Genera todos los gráficos del juego a partir de texto y unas pocas reglas.

Uso:  python tools/generar_sprites.py
Los personajes salen de generar_personajes.py y generar_enemigos.py; los retratos, de generar_retratos.py.
Necesita Pillow. Escribe en assets/ y se puede relanzar siempre que cambie algo.
"""
import math
import random
from pathlib import Path
from PIL import Image, ImageColor

RAIZ = Path(__file__).resolve().parent.parent
SALIDA = RAIZ / "assets"

# La paleta "Tapete": morados de sótano, verde de mesa de juego y oro de casino.
PALETA = {
    "k": "#14101e", "d": "#2a1f3d", "p": "#4a3466", "v": "#7a5aa0",
    "g": "#1f5c50", "G": "#2f8a6b", "m": "#6ccf94",
    "r": "#8f2340", "R": "#d63d4f", "o": "#f0813c", "y": "#f7c64a",
    "c": "#f7ecd2", "s": "#a89a8e", "b": "#2e6fb0", "B": "#6fc3e8",
    # Dos tonos de piel más para el personal del casino (las variantes de los camareros).
    "t": "#c8794a", "u": "#7d4630",
}


def rgba(letra):
    h = PALETA[letra].lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def sprite(filas, ancho=None):
    ancho = ancho or max(len(f) for f in filas)
    img = Image.new("RGBA", (ancho, len(filas)), (0, 0, 0, 0))
    for y, fila in enumerate(filas):
        for x, ch in enumerate(fila):
            if ch not in ". ":
                img.putpixel((x, y), rgba(ch))
    return img


def lienzo(an, al):
    return Image.new("RGBA", (an, al), (0, 0, 0, 0))


def rect(img, x, y, an, al, letra):
    for j in range(y, y + al):
        for i in range(x, x + an):
            if 0 <= i < img.width and 0 <= j < img.height:
                img.putpixel((i, j), rgba(letra))


def pon(img, x, y, letra):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), rgba(letra))


def mismos_pixeles(img, destino):
    """True si el archivo ya tiene esos píxeles: otra versión de Pillow comprime distinto
    y reescribirlo ensuciaría git sin cambiar nada."""
    if not destino.exists():
        return False
    with Image.open(destino) as viejo:
        return viejo.size == img.size and viejo.convert("RGBA").tobytes() == img.convert("RGBA").tobytes()


def guardar(img, ruta):
    destino = SALIDA / ruta
    destino.parent.mkdir(parents=True, exist_ok=True)
    if not mismos_pixeles(img, destino):
        img.save(destino)


def hoja(frames, columnas=None):
    columnas = columnas or len(frames)
    an, al = frames[0].size
    filas = math.ceil(len(frames) / columnas)
    img = lienzo(an * columnas, al * filas)
    for i, f in enumerate(frames):
        img.alpha_composite(f, ((i % columnas) * an, (i // columnas) * al))
    return img


# ---------------------------------------------------------------- fuente
GLIFOS = {
    "A": ".#./#.#/###/#.#/#.#", "B": "##./#.#/##./#.#/##.", "C": ".##/#../#../#../.##",
    "D": "##./#.#/#.#/#.#/##.", "E": "###/#../##./#../###", "F": "###/#../##./#../#..",
    "G": ".##/#../#.#/#.#/.##", "H": "#.#/#.#/###/#.#/#.#", "I": "###/.#./.#./.#./###",
    "J": "..#/..#/..#/#.#/.#.", "K": "#.#/#.#/##./#.#/#.#", "L": "#../#../#../#../###",
    "M": "#...#/##.##/#.#.#/#...#/#...#", "N": "#..#/##.#/#.##/#..#/#..#",
    "O": ".#./#.#/#.#/#.#/.#.", "P": "##./#.#/##./#../#..", "Q": ".#./#.#/#.#/##./.##",
    "R": "##./#.#/##./#.#/#.#", "S": ".##/#../.#./..#/##.", "T": "###/.#./.#./.#./.#.",
    "U": "#.#/#.#/#.#/#.#/###", "V": "#.#/#.#/#.#/#.#/.#.",
    "W": "#...#/#...#/#.#.#/##.##/#...#", "X": "#.#/#.#/.#./#.#/#.#",
    "Y": "#.#/#.#/.#./.#./.#.", "Z": "###/..#/.#./#../###",
    "0": "###/#.#/#.#/#.#/###", "1": ".#./##./.#./.#./###", "2": "##./..#/.#./#../###",
    "3": "##./..#/.#./..#/##.", "4": "#.#/#.#/###/..#/..#", "5": "###/#../##./..#/##.",
    "6": ".##/#../###/#.#/###", "7": "###/..#/.#./.#./.#.", "8": "###/#.#/###/#.#/###",
    "9": "###/#.#/###/..#/##.",
    ".": "./././.#".replace("#", "#")[:7] + "", ",": "../../../.#/#.",
    ":": "./#/./#/.", ";": "../.#/../.#/#.", "!": "#/#/#/./#", "¡": "#/./#/#/#",
    "?": "##./..#/.#./.../.#.", "¿": ".#./.../.#./#../.##", "+": ".../.#./###/.#./...",
    "-": ".../.../###/.../...", "=": ".../###/.../###/...", "/": "..#/..#/.#./#../#..",
    "%": "#.#/..#/.#./#../#.#", "(": ".#/#./#./#./.#", ")": "#./.#/.#/.#/#.",
    "'": "#/#/././/".rstrip("/"), "*": ".../#.#/.#./#.#/...",
}
GLIFOS["<"] = "..#/.#./#../.#./..#"
GLIFOS[">"] = "#../.#./..#/.#./#.."
GLIFOS["."] = "./././#"
GLIFOS["'"] = "#/#/./././"[:9]
ACENTOS = {"Á": "A", "É": "E", "Í": "I", "Ó": "O", "Ú": "U", "Ñ": "N"}
# Portugués, francés, alemán e italiano: letras sueltas, comillas y las vocales con su marca.
GLIFOS["ß"] = ".##./#..#/#.#./#..#/#.#."
GLIFOS["ẞ"] = GLIFOS["ß"]
GLIFOS["Œ"] = ".####/#.#../#.##./#.#../.####"
GLIFOS["Æ"] = ".####/#.#../####./#.#../#.###"
GLIFOS["«"] = "..../.#.#/#.#./.#.#/...."
GLIFOS["»"] = "..../#.#./.#.#/#.#./...."
GLIFOS['"'] = "#.#/#.#/.../.../..."
GLIFOS["’"] = GLIFOS["'"]
# La marca de cada letra acentuada: aguda, grave, circunfleja, diéresis, virgulilla y cedilla.
MARCAS = {"Ñ": "virgulilla", "Ç": "cedilla", "Ý": "aguda", "Ÿ": "dieresis"}
for _base, _letras in {"A": "ÁÀÂÄÃ", "E": "ÉÈÊË", "I": "ÍÌÎÏ", "O": "ÓÒÔÖÕ", "U": "ÚÙÛÜ"}.items():
    for _letra, _marca in zip(_letras, ["aguda", "grave", "circunfleja", "dieresis", "virgulilla"]):
        MARCAS[_letra] = _marca
        ACENTOS.setdefault(_letra, _base)
ACENTOS.update({"Ç": "C", "Ý": "Y", "Ÿ": "Y"})


def pinta_marca(img, x, y, an, marca, escala):
    """La marca va en las dos filas de encima de la letra (solo la circunfleja baja a la 2ª) y la cedilla debajo, en la fila 7."""
    centro = an // 2 + (1 if an % 2 == 0 else 0)
    if marca == "aguda":
        puntos = [(centro, 0)]
    elif marca == "grave":
        puntos = [(centro - 1, 0)]
    elif marca == "circunfleja":
        puntos = [(centro - 1, 1), (centro, 0), (centro + 1, 1)]
    elif marca == "dieresis":
        puntos = [(centro - 1, 0), (centro + 1, 0)]
    elif marca == "virgulilla":
        puntos = [(i, 0) for i in range(an)]
    else:  # cedilla
        puntos = [(centro, 7)]
    for i, j in puntos:
        rect_b(img, (x + i) * escala, (y + j) * escala, escala)


def glifo_a_filas(texto):
    filas = [f for f in texto.split("/")]
    while len(filas) < 5:
        filas.append("." * len(filas[0]))
    return filas[:5]


def crear_fuente(nombre, escala):
    alto_celda = 8
    chars = list(GLIFOS.keys()) + list(ACENTOS.keys())
    ancho_hoja = 256
    x = y = 0
    img = Image.new("RGBA", (ancho_hoja * escala, 64 * escala), (0, 0, 0, 0))
    entradas = []
    for ch in chars:
        base = ACENTOS.get(ch, ch)
        filas = glifo_a_filas(GLIFOS[base])
        an = max(len(f) for f in filas)
        if x + an + 1 > ancho_hoja:
            x, y = 0, y + alto_celda
        for j, f in enumerate(filas):
            for i, c in enumerate(f):
                if c == "#":
                    rect_b(img, (x + i) * escala, (y + j + 2) * escala, escala)
        if ch in MARCAS:
            pinta_marca(img, x, y, an, MARCAS[ch], escala)
        entradas.append((ch, x, y, an))
        x += an + 1
    guardar(img, f"fuente/{nombre}.png")
    lineas = [
        f'info face="{nombre}" size={8 * escala} bold=0 italic=0 charset="" unicode=1 stretchH=100 smooth=0 aa=1 padding=0,0,0,0 spacing=0,0',
        f"common lineHeight={9 * escala} base={7 * escala} scaleW={img.width} scaleH={img.height} pages=1 packed=0",
        f'page id=0 file="{nombre}.png"',
    ]
    registros = []
    vistos = set()  # ß ya es su propia minúscula: que la mayúscula ẞ no la repita
    for ch, cx, cy, an in entradas:
        ids = {ord(ch)}
        if ch.lower() != ch:
            ids.add(ord(ch.lower()))
        for cid in sorted(ids - vistos):
            vistos.add(cid)
            registros.append(
                f"char id={cid} x={cx * escala} y={cy * escala} width={an * escala} height={alto_celda * escala} "
                f"xoffset=0 yoffset=0 xadvance={(an + 1) * escala} page=0 chnl=15"
            )
    registros.append(f"char id=32 x=0 y=0 width=0 height=0 xoffset=0 yoffset=0 xadvance={3 * escala} page=0 chnl=15")
    lineas.append(f"chars count={len(registros)}")
    lineas += registros
    (SALIDA / f"fuente/{nombre}.fnt").write_text("\n".join(lineas) + "\n", encoding="utf-8")


def rect_b(img, x, y, escala):
    for j in range(escala):
        for i in range(escala):
            img.putpixel((x + i, y + j), (255, 255, 255, 255))


def texto(img, x, y, cad, letra):
    """Escribe con la propia fuente dentro de un sprite (5 px de alto)."""
    for ch in cad.upper():
        if ch == " ":
            x += 3
            continue
        filas = glifo_a_filas(GLIFOS[ACENTOS.get(ch, ch)])
        for j, f in enumerate(filas):
            for i, c in enumerate(f):
                if c == "#":
                    pon(img, x + i, y + j, letra)
        x += max(len(f) for f in filas) + 1


def ancho_texto(cad):
    t = 0
    for ch in cad.upper():
        t += 3 if ch == " " else max(len(f) for f in glifo_a_filas(GLIFOS[ACENTOS.get(ch, ch)])) + 1
    return t - 1


# ---------------------------------------------------------------- ayudas de dibujo
PALOS = {
    "picas": ["..#..", ".###.", "#####", "#.#.#", "..#.."],
    "corazon": [".#.#.", "#####", "#####", ".###.", "..#.."],
    "diamante": ["..#..", ".###.", "#####", ".###.", "..#.."],
    "trebol": [".###.", ".###.", "#####", "#.#.#", "..#.."],
}


def contorno(img, letra="k"):
    """Añade un borde de un píxel alrededor de todo lo opaco."""
    salida = img.copy()
    for y in range(img.height):
        for x in range(img.width):
            if img.getpixel((x, y))[3]:
                continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                i, j = x + dx, y + dy
                if 0 <= i < img.width and 0 <= j < img.height and img.getpixel((i, j))[3]:
                    pon(salida, x, y, letra)
                    break
    return salida


def elipse(img, cx, cy, rx, ry, letra):
    for y in range(img.height):
        for x in range(img.width):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                pon(img, x, y, letra)


def linea(img, x0, y0, x1, y1, letra):
    """Línea de un píxel de grosor (Bresenham)."""
    dx, dy = abs(x1 - x0), -abs(y1 - y0)
    sx, sy = (1 if x0 < x1 else -1), (1 if y0 < y1 else -1)
    err = dx + dy
    while True:
        pon(img, x0, y0, letra)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def palo(img, x, y, nombre, letra):
    for j, f in enumerate(PALOS[nombre]):
        for i, c in enumerate(f):
            if c == "#":
                pon(img, x + i, y + j, letra)


def mini_naipe(letra_carta, color="k"):
    img = lienzo(7, 11)
    rect(img, 0, 0, 7, 11, "k")
    rect(img, 1, 1, 5, 9, "c")
    texto(img, 2, 3, letra_carta, color)
    return img


def varios_naipes(letras, colores=None):
    img = lienzo(12, 12)
    paso = 0 if len(letras) == 1 else (12 - 7) / (len(letras) - 1)
    for i, l in enumerate(letras):
        c = colores[i] if colores else "k"
        img.alpha_composite(mini_naipe(l, c), (round(i * paso), 1 if i % 2 else 0))
    return img


def icono_ficha(claro, oscuro):
    img = lienzo(12, 12)
    for y in range(12):
        for x in range(12):
            dx, dy = x - 5.5, y - 5.5
            r = math.hypot(dx, dy)
            if r > 6:
                continue
            if r > 5.2:
                pon(img, x, y, "k")
            elif r > 3.4:
                a = math.atan2(dy, dx) % (math.pi / 2)
                pon(img, x, y, "c" if a < math.pi / 4 else claro)
            elif r > 2.6:
                pon(img, x, y, oscuro)
            else:
                pon(img, x, y, claro)
    return img


def icono_dado(n, fondo="c", punto="k"):
    img = lienzo(12, 12)
    rect(img, 1, 1, 10, 10, "k")
    rect(img, 2, 2, 8, 8, fondo)
    posiciones = {
        1: [(5, 5)], 2: [(3, 3), (7, 7)], 3: [(3, 3), (5, 5), (7, 7)],
        4: [(3, 3), (7, 3), (3, 7), (7, 7)], 5: [(3, 3), (7, 3), (5, 5), (3, 7), (7, 7)],
        6: [(3, 3), (7, 3), (3, 5), (7, 5), (3, 7), (7, 7)],
    }
    for x, y in posiciones[n]:
        rect(img, x, y, 2, 2, punto)
    return img


def rodillos():
    """Los símbolos de la Tragaperras: van en sprites aparte porque giran."""
    simbolos = {
        "siete": [
            "..........", ".kkkkkkkk.", ".kRRRRRRk.", ".kkkkkRRk.", "....kRRk..",
            "...kRRk...", "...kRRk...", "..kRRk....", "..kRRk....", "..kkkk....",
        ],
        "campana": [
            "....kk....", "...kyyk...", "..kyycyk..", "..kyycyk..", "..kyyyyk..",
            ".kyyyyyyk.", ".kooooook.", ".kkkkkkkk.", "....kk....", "..........",
        ],
        "cereza": [
            "......kk..", ".....kGGk.", "....k.kk..", "...k...k..", "..kk...kk.",
            ".kRRk.kRRk", "kRcRRkRcRk", "kRRRRkRRRk", ".kRRk.kkk.", "..kk......",
        ],
    }
    guardar(hoja([sprite(simbolos[s], 10) for s in ("siete", "campana", "cereza")]), "personajes/rodillos.png")


# ---------------------------------------------------------------- proyectiles y efectos
def con_halo(img, cerca="#ff5a78", lejos="k"):
    """Rodea lo opaco de un aro rosa encendido y de otro oscuro: las balas enemigas se leen sobre
    cualquier suelo, también con la pantalla en rojo. Agranda el lienzo dos píxeles por cada lado."""
    base = lienzo(img.width + 4, img.height + 4)
    base.alpha_composite(img, (2, 2))
    salida = base.copy()
    for letra, alfa in ((cerca, 255), (lejos, 170)):
        siguiente = salida.copy()
        color = ImageColor.getrgb(letra) if letra.startswith("#") else rgba(letra)
        for y in range(base.height):
            for x in range(base.width):
                if salida.getpixel((x, y))[3]:
                    continue
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, 1), (1, -1), (-1, -1)):
                    i, j = x + dx, y + dy
                    if 0 <= i < base.width and 0 <= j < base.height and salida.getpixel((i, j))[3]:
                        # en diagonal, más flojo: el halo sale redondeado
                        a = alfa if dx == 0 or dy == 0 else alfa // 2
                        siguiente.putpixel((x, y), color[:3] + (a,))
                        break
        salida = siguiente
    return salida


def proyectiles():
    guardar(sprite([
        "..kkk...", ".kyyyk..", "kyccyok.", "kyccyok.", "kyyyook.", ".kyook..", "..kkk...",
    ], 8), "efectos/bala.png")
    # Las enemigas, con el centro claro y el aro rosa: las tuyas son doradas y no lo llevan.
    guardar(con_halo(sprite([
        "..kkkk..", ".kRccRk.", "kRccccRk", "kcccccck", "kcccccck", "kRccccRk", ".kRccRk.", "..kkkk..",
    ], 8)), "efectos/bala_enemiga.png")
    guardar(con_halo(sprite([
        "..kkkk..", ".kBBBBk.", "kBcBBBBk", "kBBBBBBk", "kBBBBBBk", "kBBBBcBk", ".kBBBBk.", "..kkkk..",
    ], 8)), "efectos/burbuja.png")
    guardar(con_halo(sprite([
        "kkkkkk", "kcccck", "kcRRck", "kRRRRk", "kcRRck", "kcRRck", "kcccck", "kkkkkk",
    ], 6)), "efectos/naipe_bala.png")
    guardar(con_halo(sprite([
        "kkkkkk", "kcccck", "kckkck", "kkkkkk", "kckkck", "kckkck", "kcccck", "kkkkkk",
    ], 6)), "efectos/naipe_negro.png")
    guardar(sprite([
        "......kk......", ".....kcck.....", ".....kcsk.....", "....kccsk.....", "....kccsk.....",
        "...kkccskk....", "kkkcccyysccckk", "kkkcccyysccckk", "...kkccskk....", ".....kcsk.....",
        ".....kcsk.....", ".....kcsk.....", "......kk......", "..............",
    ], 14), "efectos/cuchilla.png")

    frames = []
    for f in range(6):
        img = lienzo(48, 48)
        r_ext = 6 + f * 3.1
        r_int = max(0, r_ext - (9 - f))
        for y in range(48):
            for x in range(48):
                d = math.hypot(x - 23.5, y - 23.5)
                d2 = d + 1.4 * math.sin(math.atan2(y - 23.5, x - 23.5) * 7 + f)
                if r_int <= d2 <= r_ext:
                    t = (d2 - r_int) / max(1, r_ext - r_int)
                    pon(img, x, y, "c" if f < 2 and t < .5 else ("y" if t < .55 else ("o" if t < .8 else "R")))
        frames.append(img)
    guardar(hoja(frames), "efectos/explosion.png")

    llena = [
        ".kk..kk..", "kRRkkRRk.", "kRcRRRRk.", "kRRRRRRk.", ".kRRRRk..", "..kRRk...", "...kk....",
    ]
    vacia = [f.replace("R", "d").replace("c", "d") for f in llena]
    media = [f[:4].replace("R", "R") + f[4:].replace("R", "d") for f in llena]
    guardar(hoja([sprite(s, 9) for s in (llena, media, vacia)]), "objetos/corazon.png")


def efectos_punchy():
    """Balas de las armas nuevas y el jugo: fogonazos, chispas, casquillos, polvo y la onda del órdago."""
    guardar(sprite([".kk.", "kcyk", "kyok", ".kk."], 4), "efectos/perdigon.png")
    guardar(sprite([".kkkk.", "kcyyok", "kyoyok", "kyooRk", "kooork", ".kkkk."], 6), "efectos/corcho.png")
    guardar(sprite(["kk..", "kcsk", ".ksk", "..kk"], 4), "efectos/esquirla.png")
    guardar(sprite(["....", "cyyo", "yoor", "...."], 4), "efectos/casquillo.png")

    frames = []
    for f in range(2):
        img = lienzo(8, 8)
        rect(img, 0, 3, 6, 4, "k"); rect(img, 1, 4, 4, 2, "R"); rect(img, 1, 5, 4, 1, "r"); rect(img, 3, 4, 1, 2, "c")
        pon(img, 5, 2, "o"); pon(img, 6, 1, "o")  # la mecha
        if f == 0:
            pon(img, 7, 0, "y"); pon(img, 6, 0, "c")
        else:
            pon(img, 7, 0, "c"); pon(img, 7, 1, "y"); pon(img, 5, 0, "y")
        frames.append(img)
    guardar(hoja(frames), "efectos/dinamita.png")

    frames = []
    for f in range(2):
        img = lienzo(8, 8)
        for y in range(8):
            for x in range(8):
                r = math.hypot(x - 3.5, y - 3.5)
                if r > 3.9:
                    continue
                if r > 3.1:
                    pon(img, x, y, "k")
                elif r > 1.7:
                    a = math.atan2(y - 3.5, x - 3.5) % (math.pi / 2)
                    pon(img, x, y, "c" if a < math.pi / 4 else ("R" if f else "r"))
                else:
                    pon(img, x, y, ("y" if f else "k"))
        if f:
            pon(img, 3, 3, "c")
        frames.append(img)
    guardar(hoja(frames), "efectos/mina.png")

    # El tajo de la botella: apunta a +X y barre de arriba abajo.
    frames = []
    for f in range(4):
        img = lienzo(32, 32)
        desde, hasta, grueso = [(-75, -10, 3.5), (-75, 75, 5.5), (-20, 75, 4.0), (35, 75, 2.0)][f]
        for y in range(32):
            for x in range(32):
                dx, dy = x - 15.5, y - 15.5
                r = math.hypot(dx, dy)
                a = math.degrees(math.atan2(dy, dx))
                if desde <= a <= hasta and 14.5 - grueso <= r <= 14.5:
                    borde = r < 14.5 - grueso + 1.0 or a > hasta - 12
                    pon(img, x, y, "s" if borde and f else "c")
        frames.append(img)
    guardar(hoja(frames), "efectos/barrido.png")

    # Fogonazo: centrado en la celda y con el lóbulo largo hacia +X (se gira con el disparo).
    frames = []
    for f in range(3):
        img = lienzo(16, 16)
        escala = [1.0, 0.78, 0.5][f]
        for y in range(16):
            for x in range(16):
                dx, dy = x - 6.5, y - 7.5
                r = math.hypot(dx, dy)
                a = math.atan2(dy, dx)
                # una estrella de cinco puntas estirada hacia delante
                limite = escala * (2.6 + 6.0 * max(0.0, math.cos(a)) ** 4 + 1.6 * max(0.0, math.cos(a * 5)) ** 2)
                if r > limite:
                    continue
                t = r / max(limite, 0.01)
                if f < 2:
                    pon(img, x, y, "c" if t < 0.4 else ("y" if t < 0.75 else "o"))
                else:
                    pon(img, x, y, "y" if t < 0.5 else "s")
        frames.append(img)
    guardar(hoja(frames), "efectos/fogonazo.png")

    frames = []
    for f in range(4):
        img = lienzo(8, 8)
        if f == 0:
            rect(img, 3, 2, 2, 4, "c"); rect(img, 2, 3, 4, 2, "c"); rect(img, 3, 3, 2, 2, "y")
        else:
            d = [0, 1.6, 2.6, 3.4][f]
            for i in range(8):
                a = math.tau * i / 8 + (0.39 if i % 2 else 0)
                largo = 1 if i % 2 else (2 if f < 3 else 1)
                for k in range(largo):
                    x = round(3.5 + math.cos(a) * (d + k * 0.9))
                    y = round(3.5 + math.sin(a) * (d + k * 0.9))
                    pon(img, x, y, ["c", "y", "y", "o"][min(3, f + k)])
        frames.append(img)
    guardar(hoja(frames), "efectos/chispa.png")

    # El polvo de la voltereta: una nube que crece y se deshace.
    frames = []
    nubes = [(3.5, 4.5, 1.0), (2.5, 4.0, 0.8), (5.0, 4.2, 0.8)]
    for f in range(4):
        img = lienzo(8, 8)
        crece = [1.2, 2.0, 2.6, 2.9][f]
        for y in range(8):
            for x in range(8):
                dentro = any(math.hypot(x - cx, y - (cy - f * 0.3)) <= crece * k for cx, cy, k in nubes)
                if not dentro:
                    continue
                if f == 3 and (x + y) % 2:
                    continue
                if f == 2 and (x + y * 3) % 5 == 0:
                    continue
                arriba = y < 4 - f * 0.3
                pon(img, x, y, "c" if arriba and f < 2 else "s")
        frames.append(img)
    guardar(hoja(frames), "efectos/polvo.png")

    frames = []
    for claro, oscuro in (("R", "r"), ("G", "g"), ("B", "b"), ("y", "o")):
        frames.append(sprite([".kkk", "k" + "c" + claro + "k", "k" + claro + oscuro + "k", "kkk."], 4))
    guardar(hoja(frames), "efectos/ficha_rota.png")

    onda = lienzo(64, 64)
    for y in range(64):
        for x in range(64):
            r = math.hypot(x - 31.5, y - 31.5)
            if 28.6 <= r <= 31.6:
                pon(onda, x, y, "c")
            elif 25.8 <= r < 27.2:
                onda.putpixel((x, y), rgba("c")[:3] + (110,))
    guardar(onda, "efectos/onda.png")


def efectos_ronda2():
    """Quemaduras que se quedan en el suelo y los adornos de las paredes de cada piso."""
    # Tres manchas de hollín distintas; el centro más oscuro, el borde roto y con rayas.
    azar = random.Random(11)
    frames = []
    for v in range(3):
        img = lienzo(24, 24)
        rayos = [azar.uniform(0, math.tau) for _ in range(5 + v)]
        for y in range(24):
            for x in range(24):
                dx, dy = x - 11.5, y - 11.5
                r = math.hypot(dx, dy)
                a = math.atan2(dy, dx)
                borde = 7.5 + 2.2 * math.sin(a * (3 + v) + v) + 1.3 * math.sin(a * 7 + 2 * v)
                raya = any(abs((a - b + math.pi) % math.tau - math.pi) < 0.12 for b in rayos)
                if raya:
                    borde += 3.5
                if r > borde:
                    continue
                t = r / borde
                if t > 0.75 and azar.random() < 0.35:
                    continue  # el borde se deshace en motas
                alfa = int(200 * (1.0 - t * 0.6))
                letra = "k" if t < 0.55 else "d"
                img.putpixel((x, y), rgba(letra)[:3] + (alfa,))
        frames.append(img)
    guardar(hoja(frames), "efectos/quemado.png")

    # Adornos de pared y de esquina: celdas de 16x16, se pintan tal cual (o teñidas los neones).
    c = []
    def cuadro(fondo, motivo):
        img = lienzo(16, 16)
        rect(img, 2, 3, 12, 10, "o"); rect(img, 2, 3, 12, 1, "y"); rect(img, 3, 4, 10, 8, fondo)
        for x, y, l in motivo:
            pon(img, x, y, l)
        return contorno(img)
    ficha_m = [(x, y, "R") for x in range(6, 10) for y in range(6, 10)] + [(7, 5, "R"), (8, 5, "R"), (7, 10, "R"), (8, 10, "R"), (5, 7, "R"), (5, 8, "R"), (10, 7, "R"), (10, 8, "R"), (7, 7, "c"), (8, 8, "c"), (6, 6, "c"), (9, 9, "c")]
    c.append(cuadro("d", ficha_m))
    pica = [(7, 5, "c"), (8, 5, "c"), (6, 6, "c"), (7, 6, "c"), (8, 6, "c"), (9, 6, "c"), (5, 7, "c"), (6, 7, "c"), (7, 7, "c"), (8, 7, "c"), (9, 7, "c"), (10, 7, "c"), (5, 8, "c"), (6, 8, "c"), (7, 8, "c"), (8, 8, "c"), (9, 8, "c"), (10, 8, "c"), (7, 9, "c"), (8, 9, "c"), (6, 10, "c"), (7, 10, "c"), (8, 10, "c"), (9, 10, "c")]
    c.append(cuadro("k", pica))
    siete = [(x, 5, "R") for x in range(5, 11)] + [(10, 6, "R"), (9, 7, "R"), (9, 8, "R"), (8, 9, "R"), (8, 10, "R")] + [(4, 11, "o"), (11, 11, "o")]
    c.append(cuadro("y", siete))
    dados = [(x, y, "c") for x in range(5, 9) for y in range(6, 10)] + [(6, 7, "k"), (7, 8, "k")] + [(x, y, "R") for x in range(9, 12) for y in range(8, 11)] + [(10, 9, "c")]
    c.append(cuadro("G", dados))
    # 4: aplique de latón con su tulipa
    c.append(contorno(sprite(["", "", "......cc......", ".....cyyc.....", ".....yyyy.....", ".....oyyo.....", "......oo......", "......o.......", ".....ooo......", "....o.o.......", "....oo........"], 16)))
    # 5: neón en forma de rombo (blanco: se tiñe al pintarlo)
    c.append(sprite(["", "", ".......c........", "......c.c.......", ".....c...c......", "....c..c..c.....", "...c..c.c..c....", "....c..c..c.....", ".....c...c......", "......c.c.......", ".......c........"], 16))
    # 6: candelabro de tres velas
    c.append(contorno(sprite(["", "", "...y...y...y....", "...c...c...c....", "...c...c...c....", "...c...c...c....", "..ooo.ooo.ooo...", "...o...o...o....", "...ooooooooo....", ".......o........", "......ooo......."], 16)))
    # 7: bombilla desnuda colgando del cable
    c.append(contorno(sprite([".......k........", ".......k........", ".......k........", ".......k........", "......sss.......", "......cyy.......", ".....cyyyy......", ".....yyyyo......", "......yoo.......", ".......o........"], 16)))
    # 8: rejilla de ventilación
    rej = lienzo(16, 16); rect(rej, 3, 4, 10, 8, "s")
    for y in (5, 7, 9):
        rect(rej, 4, y, 8, 1, "k")
    c.append(contorno(rej))
    # 9: maceta con palmera, para las esquinas
    c.append(contorno(sprite(["..G.....G.......", "...G...G....G...", "G...G.GmG..G....", ".GG..GmG..GG....", "...GGmGGGG......", ".GmG.GG..GmG....", "G....G.G....G...", "....g...g.......", "......g.........", "....rrrrr.......", "....ooooo.......", ".....rrr........", ".....rrr........", "......r........."], 16)))
    # 10: poste de cordón de terciopelo
    c.append(contorno(sprite(["", "", "", "......yy........", "......oo........", "......oo........", "......oo...RR...", "......oo.RR.....", "......ooR.......", "......oo........", "......oo........", ".....oooo.......", "....oooooo......"], 16)))
    # 11: cenicero de pie
    c.append(contorno(sprite(["", "", "", "", ".....sssss......", "....s.k.k.s.....", ".....sssss......", ".......s........", ".......s........", ".......s........", ".......s........", ".....sssss......", "....sssssss....."], 16)))
    # 12-15: rótulos de neón (blancos: se tiñen): moneda, cofre, interrogación y corona.
    c.append(sprite(["", "", ".....cccccc.....", "....c......c....", "...c...cc...c...", "...c..c.....c...", "...c...cc...c...", "...c.....c..c...", "...c...cc...c...", "....c......c....", ".....cccccc....."], 16))
    c.append(sprite(["", "", "...cccccccccc...", "..c..........c..", "..c..........c..", "..cccccccccccc..", "..c....cc....c..", "..c....cc....c..", "..c..........c..", "..cccccccccccc.."], 16))
    c.append(sprite(["", "", "......cccc......", ".....c....c.....", "..........c.....", ".........c......", "........c.......", ".......c........", ".......c........", "", ".......c........"], 16))
    c.append(sprite(["", "", "", "..c...cc...c....", "..cc.c..c.cc....", "..c.c....c.c....", "..c........c....", "..c........c....", "..cccccccccc....", "", "..cccccccccc...."], 16))
    # 16: rótulo de la sala de apuestas, un siete de neón (también blanco: se tiñe).
    c.append(sprite(["", "", "...cccccccccc...", "...c........c...", "...cccccc...c...", "........c..c....", ".......c..c.....", "......c..c......", ".....c..c.......", ".....c..c.......", ".....cccc......."], 16))
    guardar(hoja(c), "baldosas/adornos.png")


def objetos_punchy():
    """La mesa de póker que se vuelca y el icono del órdago."""
    frames = []
    # De pie: el tapete visto desde arriba, con unas fichas y un naipe.
    img = lienzo(32, 24)
    rect(img, 2, 3, 28, 13, "o"); rect(img, 1, 4, 30, 11, "o")
    rect(img, 3, 4, 26, 11, "G"); rect(img, 2, 5, 28, 9, "G")
    rect(img, 3, 13, 26, 1, "g")
    for x, y in ((7, 6), (9, 7), (22, 10)):
        rect(img, x, y, 2, 2, "R" if x != 9 else "B")
    rect(img, 14, 6, 3, 4, "c"); pon(img, 15, 7, "R")
    rect(img, 1, 15, 30, 3, "r"); rect(img, 2, 15, 28, 1, "o")  # el canto
    rect(img, 4, 18, 2, 4, "r"); rect(img, 26, 18, 2, 4, "r")  # las patas
    frames.append(contorno(img))
    # Volcada: de canto, como un parapeto; se ve la madera de abajo y las patas hacia ti.
    img = lienzo(32, 24)
    rect(img, 1, 6, 30, 2, "G"); rect(img, 2, 5, 28, 1, "G")
    rect(img, 1, 8, 30, 10, "o")
    for x in range(5, 30, 6):
        rect(img, x, 8, 1, 10, "r")  # las tablas
    rect(img, 1, 17, 30, 1, "r")
    rect(img, 5, 14, 3, 7, "r"); rect(img, 5, 14, 1, 7, "o"); rect(img, 24, 14, 3, 7, "r"); rect(img, 24, 14, 1, 7, "o")
    rect(img, 5, 21, 3, 1, "y"); rect(img, 24, 21, 3, 1, "y")  # contera de latón
    frames.append(contorno(img))
    # Rota: dos trozos, astillas y fichas por el suelo.
    img = lienzo(32, 24)
    for x0, y0, ancho, alto in ((2, 11, 11, 7), (17, 12, 12, 6)):
        rect(img, x0, y0, ancho, alto, "o"); rect(img, x0, y0, ancho, 1, "G")
        rect(img, x0 + 3, y0 + 1, 1, alto - 1, "r")
    for x, y in ((13, 12), (14, 14), (16, 11), (12, 9), (29, 10)):
        pon(img, x, y, "o")
    rect(img, 6, 18, 2, 3, "r"); rect(img, 22, 18, 2, 2, "r")
    frames.append(contorno(img))
    for x, y, c in ((10, 21, "R"), (19, 21, "B"), (27, 20, "y")):
        rect(frames[2], x, y, 2, 1, c)
    guardar(hoja(frames), "objetos/mesa.png")
    guardar(icono_ordago(), "objetos/ordago.png")


def objetos():
    dorso = lienzo(16, 22)
    rect(dorso, 0, 0, 16, 22, "k"); rect(dorso, 1, 1, 14, 20, "y"); rect(dorso, 2, 2, 12, 18, "r")
    for j in range(3, 19, 4):
        for i in range(3, 13, 4):
            pon(dorso, i + 1, j + 1, "y"); pon(dorso, i, j + 2, "o"); pon(dorso, i + 2, j + 2, "o")
    guardar(dorso, "objetos/carta_suelo.png")
    # Dorsos que se ganan con el calor del Contrato de la Casa: tapete, medianoche y oro.
    for n, (borde, fondo, dibujo, punto) in enumerate((("y", "g", "G", "m"), ("B", "k", "b", "B"), ("k", "y", "o", "c")), 1):
        alt = lienzo(16, 22)
        rect(alt, 0, 0, 16, 22, "k"); rect(alt, 1, 1, 14, 20, borde); rect(alt, 2, 2, 12, 18, fondo)
        for j in range(3, 19, 4):
            for i in range(3, 13, 4):
                pon(alt, i + 1, j + 1, punto); pon(alt, i, j + 2, dibujo); pon(alt, i + 2, j + 2, dibujo)
        rect(alt, 6, 9, 4, 4, borde); rect(alt, 7, 10, 2, 2, punto)
        guardar(alt, f"objetos/carta_suelo_{n}.png")

    columna = lienzo(16, 24)
    for n, y in enumerate(range(16, -1, -4)):
        rect(columna, 1, y + 2, 14, 6, "k")
        rect(columna, 2, y + 3, 12, 3, "R" if n % 2 else "G")
        rect(columna, 2, y + 6, 12, 1, "r" if n % 2 else "g")
        for i in range(3, 14, 4):
            rect(columna, i, y + 3, 2, 3, "c")
    guardar(columna, "baldosas/columna.png")


# ---------------------------------------------------------------- baldosas
ESTILOS = {"normal": ("d", "k", "p"), "tienda": ("g", "k", "G"), "jefe": ("d", "k", "r"), "tesoro": ("p", "d", "v"),
           "apuestas": ("r", "k", "y")}


def baldosas():
    azar = random.Random(7)
    columnas = []
    for nombre, (base, sombra, luz) in ESTILOS.items():
        fila = []
        for variante in range(4):
            t = lienzo(16, 16)
            rect(t, 0, 0, 16, 16, base)
            # Solo una marca en las esquinas: una rejilla entera taparía a los enemigos.
            for x, y in ((0, 0), (1, 0), (15, 0), (0, 1), (0, 15)):
                pon(t, x, y, sombra)
            for _ in range(2 + variante * 2):
                pon(t, azar.randrange(1, 14), azar.randrange(1, 14), luz if azar.random() < .45 else sombra)
            if variante == 3:
                x, y = 4, 3
                for _ in range(8):
                    pon(t, x, y, sombra)
                    x += azar.choice((0, 1)); y += 1
            fila.append(t)
        columnas.append(hoja(fila))
    img = lienzo(64, 16 * len(columnas))
    for j, c in enumerate(columnas):
        img.alpha_composite(c, (0, j * 16))
    guardar(img, "baldosas/suelos.png")

    tapa = lienzo(16, 16)
    rect(tapa, 0, 0, 16, 16, "p")
    rect(tapa, 0, 15, 16, 1, "d")
    for x, y in ((3, 4), (11, 9), (7, 12)):
        pon(tapa, x, y, "v")
    guardar(tapa, "baldosas/muro_tapa.png")

    cara = lienzo(16, 16)
    rect(cara, 0, 0, 16, 16, "v")
    rect(cara, 0, 7, 16, 1, "p"); rect(cara, 0, 15, 16, 1, "k")
    rect(cara, 5, 0, 1, 7, "p"); rect(cara, 13, 8, 1, 7, "p")
    for x in range(0, 16):
        pon(cara, x, 0, "s" if x % 5 == 0 else "v")
    guardar(cara, "baldosas/muro_cara.png")

    colores = {"normal": ("s", "v"), "tesoro": ("y", "o"), "tienda": ("m", "G"), "jefe": ("R", "r")}
    filas = []
    for tipo in ("normal", "tesoro", "tienda", "jefe"):
        claro, oscuro = colores[tipo]
        fr = []
        for cerrada in (False, True):
            arriba = lienzo(32, 32)
            rect(arriba, 0, 0, 32, 32, "k")
            rect(arriba, 0, 0, 3, 32, claro); rect(arriba, 29, 0, 3, 32, claro)
            rect(arriba, 3, 0, 26, 3, claro)
            rect(arriba, 3, 3, 1, 29, oscuro); rect(arriba, 28, 3, 1, 29, oscuro)
            if cerrada:
                rect(arriba, 4, 3, 24, 29, "r" if tipo != "jefe" else "d")
                for x in (8, 15, 22):
                    rect(arriba, x, 3, 2, 29, "y")
                rect(arriba, 4, 15, 24, 3, "y")
            fr.append(arriba)
        filas.append(hoja(fr))
    img = lienzo(64, 32 * 4)
    for j, f in enumerate(filas):
        img.alpha_composite(f, (0, j * 32))
    guardar(img, "baldosas/puertas.png")


# ---------------------------------------------------------------- cartas


# Iconos que antes copiaban a otros (y no se distinguían en la fila).


CARTAS_VISUAL = {
    "bala": ("ataque", 0, "5"), "rayo": ("ataque", 0, "3"), "cuchilla": ("ataque", 1, "4"),
    "explosion": ("ataque", 1, "8"), "abanico": ("ataque", 0, "3"), "nova": ("ataque", 1, "2"),
    "afilar": ("mod", 0, "+3"), "doble": ("mod", 1, "+1"), "perforar": ("mod", 0, "+2"),
    "quemar": ("mod", 0, ""), "rebote": ("mod", 1, "+2"), "hielo": ("mod", 0, ""),
    "tapete": ("mod", 2, "+2"), "eco": ("mult", 1, ""), "doble_nada": ("mult", 2, "X2"),
    "propina": ("mult", 0, "X1.5"), "escalera": ("mult", 1, "X+"),
    "bola": ("ataque", 0, "4"), "dados": ("ataque", 0, "?"), "boomerang": ("ataque", 1, "4"),
    "lluvia": ("ataque", 1, "4"), "molotov": ("ataque", 0, "5"), "jackpot": ("ataque", 2, "20"),
    "as_picas": ("ataque", 2, "16"), "reparto": ("ataque", 0, "3"),
    "ciega_peq": ("mod", 0, "+2"), "ciega_grande": ("mod", 1, "+5"), "marcada": ("mod", 1, "25%"),
    "ficha_oro": ("mod", 1, ""), "subir": ("mod", 1, "+50%"), "resto": ("mod", 2, "+?"),
    "comodin": ("mod", 2, "?"), "alfombra": ("mod", 2, "+1"),
    "pareja": ("mult", 0, "X2"), "trio": ("mult", 1, "X3"), "poker": ("mult", 2, "X6"),
    "full": ("mult", 2, "X5"), "color": ("mult", 1, "X3"), "cara_cruz": ("mult", 1, "X1/3"),
    "all_in": ("mult", 1, "X3"), "racha": ("mult", 1, "X+"), "hucha": ("mult", 2, "X+"),
    "mano_muerta": ("mult", 1, "X3"), "solitario": ("mult", 1, "X3"), "casa": ("mult", 2, "X2.5"),
    "billete": ("ataque", 0, "2"), "taco": ("ataque", 0, "6"), "bola8": ("ataque", 1, "6"), "dardo": ("ataque", 1, "9"),
    "ruleta_gira": ("ataque", 1, "3"), "cortar": ("mod", 1, "+2"), "sobre": ("mod", 1, "+?"), "mano": ("mod", 0, "+2"),
    "doble_pareja": ("mult", 1, "X4"), "carta_alta": ("mult", 0, "X3"), "siete": ("mult", 2, "X7"), "tres_ataques": ("mult", 1, "X3"),
    "bancarrota": ("mult", 1, "X3"), "mesa_llena": ("mult", 1, "X+"), "rojo_negro": ("mult", 0, "X2"),
}
ESTILO_CARTA = {"ataque": ("R", "r"), "mod": ("B", "b"), "mult": ("y", "o")}


# ---------------------------------------------------------------- cartas del arsenal de los años 20
# Se dibujan sin borde y contorno() les pone el negro: así se leen sobre el fondo morado.


def icono_ordago():
    """El órdago: una ficha a punto de reventar. Sirve también de icono en la tienda y el marcador."""
    img = lienzo(12, 12)
    for y in range(12):
        for x in range(12):
            r = math.hypot(x - 5.5, y - 5.5)
            if r > 4.6:
                continue
            if r > 3.9:
                pon(img, x, y, "k")
            elif r > 2.9:
                a = math.atan2(y - 5.5, x - 5.5) % (math.pi / 2)
                pon(img, x, y, "y" if a < math.pi / 4 else "o")
            else:
                pon(img, x, y, "R")
    rect(img, 5, 3, 2, 4, "c"); rect(img, 5, 8, 2, 1, "c")  # ¡!
    for x, y in ((0, 0), (1, 1), (11, 0), (10, 1), (0, 11), (1, 10), (11, 11), (10, 10)):
        pon(img, x, y, "y")
    for x, y in ((5, 0), (6, 0), (0, 5), (0, 6), (11, 5), (11, 6), (5, 11), (6, 11)):
        pon(img, x, y, "o")
    return img


CARTAS_VISUAL.update({
    "recortada": ("ataque", 0, "2"), "tommy": ("ataque", 1, "1.5"), "ruleta_rusa": ("ataque", 1, "6"),
    "dinamita": ("ataque", 1, "14"), "laser": ("ataque", 2, "9"), "corcho": ("ataque", 0, "5"),
    "mina": ("ataque", 0, "9"), "botella": ("ataque", 0, "7"),
    "trucada": ("mod", 1, ""), "empujon": ("mod", 0, ""), "metralla": ("mod", 1, "+3"), "calibre": ("mod", 1, "+4"),
    "fiebre": ("mult", 1, "X+"), "pelos": ("mult", 1, "X3"), "ordago": ("mult", 2, "X+"),
})


# ---------------------------------------------------------------- las cartas que la Crupier roba a los jefes


CARTAS_VISUAL.update({
    "jefe_pez": ("ataque", 2, "7"), "jefe_tragaperras": ("mult", 2, "X2.5"), "jefe_ruleta": ("ataque", 2, "6"),
    "jefe_baccarat": ("mod", 2, "+2"), "jefe_blackjack": ("mult", 2, "X5"), "jefe_dados": ("ataque", 2, "8"),
    "jefe_revolver": ("ataque", 2, "12"), "jefe_bingo": ("ataque", 2, "7"), "jefe_trilero": ("mod", 2, "X2"),
    "jefe_cajero": ("mult", 2, "X+"), "jefe_coctelero": ("ataque", 2, "9"), "jefe_poker": ("mult", 2, "X4"),
    "jefe_dueno": ("mult", 2, "X4"),
})


def cartas():
    """Las ranuras vacías. Las cartas de verdad las dibuja generar_cartas.py."""
    hueco = lienzo(32, 44)
    rect(hueco, 1, 0, 30, 44, "d"); rect(hueco, 0, 1, 32, 42, "d"); rect(hueco, 2, 2, 28, 40, "k")
    guardar(hueco, "cartas/_hueco.png")
    cerrada = hueco.copy()
    rect(cerrada, 12, 20, 8, 7, "p"); rect(cerrada, 13, 16, 6, 4, "p"); rect(cerrada, 15, 18, 2, 2, "k")
    guardar(cerrada, "cartas/_cerrada.png")


# ---------------------------------------------------------------- objetos pasivos
def pasivos_punchy():
    """Los objetos de la voltereta, el órdago y las mesas. 12 de ancho, como los demás."""
    tirantes = sprite([
        "............", ".....RR.....", ".....RR.....", "....oyyo....", "...RRooRR...", "...RR..RR...",
        "..RR....RR..", "..RR....RR..", ".RR......RR.", ".ss......ss.", ".yy......yy.", "............",
    ], 12)
    petaca = sprite([
        "............", "......yy....", "......oo....", "...ssssss...", "..sccsssss..", "..scssssss..",
        "..scsyysss..", "..scsyysss..", "..sssssss...", "..ssssssss..", "...ssssss...", "............",
    ], 12)  # plana, con tapón de rosca y un sello dorado
    pitillera = lienzo(12, 10)
    rect(pitillera, 1, 1, 10, 8, "s"); rect(pitillera, 5, 1, 2, 8, "p")  # las dos tapas y la bisagra
    for x in (2, 3, 4):
        rect(pitillera, x, 2, 1, 5, "c"); pon(pitillera, x, 6, "o")  # los cigarrillos
    rect(pitillera, 2, 4, 3, 1, "R")  # la goma
    rect(pitillera, 7, 2, 3, 6, "c"); rect(pitillera, 8, 3, 1, 4, "s"); pon(pitillera, 8, 4, "y")  # el grabado
    claque = sprite([
        "............", "............", "..ooo.......", "..ocy.......", ".occcc......", ".occcccc....",
        ".occcccooo..", ".ooccccoooo.", ".kkkkkkkkkk.", ".sss....sss.", "............",
    ], 12)
    casquillo = sprite([
        "............", ".R........R.", "..R......R..", "...R....R...", "....RkkR....", "....cyyo....",
        "....cyyo....", "....cGyo....", "....cyyo....", "...oooooo...", "............",
    ], 12)  # colgado al cuello con un cordón
    manga = lienzo(12, 12)
    rect(manga, 1, 6, 3, 5, "p"); rect(manga, 1, 6, 1, 5, "v")  # la manga del traje
    rect(manga, 4, 6, 1, 5, "c"); pon(manga, 4, 8, "y")  # el puño y su gemelo
    rect(manga, 6, 2, 4, 6, "c")  # el as
    for x, y in ((8, 3), (7, 4), (8, 4), (9, 4), (8, 5)):
        pon(manga, x, y, "k")
    rect(manga, 9, 9, 2, 2, "c"); rect(manga, 2, 1, 2, 2, "c")  # naipes saliendo
    tapete = lienzo(12, 11)
    rect(tapete, 1, 1, 10, 9, "s"); rect(tapete, 2, 2, 8, 7, "G")
    palo(tapete, 4, 3, "diamante", "m")
    for x, y in ((1, 1), (9, 1), (1, 8), (9, 8)):
        rect(tapete, x, y, 2, 2, "c"); pon(tapete, x + (1 if x == 1 else 0), y + (1 if y == 1 else 0), "k")  # esquinas remachadas
    gatillo = lienzo(12, 11)
    rect(gatillo, 3, 2, 8, 2, "s"); rect(gatillo, 3, 2, 8, 1, "c")  # el cañón
    rect(gatillo, 2, 4, 5, 1, "s")
    rect(gatillo, 2, 5, 2, 3, "o"); rect(gatillo, 1, 7, 2, 2, "o"); pon(gatillo, 3, 5, "r")  # la culata
    rect(gatillo, 5, 5, 1, 2, "y")  # el gatillo, bien a la vista
    rect(gatillo, 4, 7, 3, 1, "s"); pon(gatillo, 6, 6, "s")  # el guardamonte
    return {
        "tirantes": contorno(tirantes), "petaca": contorno(petaca), "pitillera": contorno(pitillera),
        "zapatos_claque": contorno(claque), "casquillo": contorno(casquillo), "naipe_manga": contorno(manga),
        "tapete_reforzado": contorno(tapete), "gatillo": contorno(gatillo),
    }


# Los objetos de la ronda hardcore: contra élites, golpes de un corazón y oleadas.
PASIVOS_HARDCORE = {
    "chaleco": ["..bb....bb..", ".bbbb..bbbb.", ".bbbbbbbbbb.", ".bBbbbbbbBb.", ".bbbssssbbb.", ".bbbsccsbbb.",
                ".bbbssssbbb.", ".bBbbbbbbBb.", ".bbbbbbbbbb.", "..bbbbbbbb.."],
    "espuelas": ["............", "..ooo.......", "..ooo.......", "..oooo......", "..ooooss.y..", "..oooo.syyy.",
                 "..ooooss.y..", ".rrrrrr.....", "............"],
    "cronometro": [".....ss.....", "....ssss....", "...scccs....", "..sccRccs...", "..sccRccs...", "..sccRRcs...",
                   "..scccccs...", "...scccs....", "....sss....."],
    "trofeo_caza": [".c........c.", ".cc.c..c.cc.", "..cccccccc..", "...cccccc...", "..oooooooo..", "..ooccccoo..",
                    "..ookcckoo..", "...occcco...", "....oooo...."],
    "bala_plata": ["............", ".....cc.....", "....cssc....", "....cssc....", "....csss....", "....csss....",
                   "....yyyy....", "....yooy....", "....yyyy...."],
    "navaja": ["............", ".........cc.", ".......cccs.", ".....cccss..", "...cccss....", "..ccss......",
               ".rRRr.......", ".rRRRr......", "..rrr......."],
    "campana": [".....yy.....", "....yyyy....", "...yyyyyy...", "...ycyyyy...", "..yycyyyyy..", "..yyyyyyyy..",
                ".oooooooooo.", ".....rr.....", "....ssss...."],
    "espejo": ["...yyyyyy...", "..yBBBBBBy..", "..yBcBBBBy..", "..yBBcBBBy..", "..yBBBBBBy..", "...yyyyyy...",
               ".....yy.....", ".....oo.....", ".....oo.....", ".....yy....."],
}


def pasivos():
    from generar_objetos import FINOS, SUAVES  # aquí y no arriba: ese usa este módulo
    dibujos = {
        "trebol": ["...GG..GG...", "..GmGGGGmG..", "..GGGGGGGG..", "...GGGGGG...", "..GGGGGGGG..", "..GmGGGGmG..",
                   "...GG.gGG...", ".....gg.....", "......gg....", ".......g...."],
        "herradura": ["..yyyyyyyy..", ".yyoooooooy.", ".yo......oy.", ".yk......ky.", ".yo......oy.", ".yk......ky.",
                      ".yo......oy.", ".yy......yy.", ".ooo....ooo."],
        "dado_cargado": icono_dado(6, "R", "c"),
        "zapatos": ["............", "............", ".kkkk.......", ".kddk.......", ".kdddkk.....", ".kdddddkkk..",
                    ".kdpddddddk.", ".kkkkkkkkkk.", "..c.....cc.."],
        "traje": ["..kk....kk..", ".kddkkkkddk.", ".kdddcRcddk.", "kddddcRcdddk", "kdkddcRcddkd", "kdkddcRcddkd",
                  "ckkddcRcddkc", "..kddddddk..", "..kkkkkkkk.."],
        "gafas": ["............", "............", "kkkkkkkkkkkk", "kdddkkkkdddk", "kdBdk..kdBdk", "kdddk..kdddk",
                  ".kkk....kkk.", "............"],
        "puro": ["............", "........s...", ".......s....", "........s...", "............", "orrrrrrrrRRk",
                 "ororrrrrrRok", "orrrrrrrrRRk", "............"],
        "whisky": ["............", ".kkkkkkkkk..", ".k.......k..", ".k.cc....k..", ".kyycyyyyk..", ".koooyooyk..",
                   ".kyoyoyoyk..", ".kyooooyyk..", ".kkkkkkkkk.."],
        "reloj": ["...kyyyyk...", "..kyccccyk..", ".kyccRcccyk.", ".kyccRcccyk.", ".kyccRRRcyk.", ".kycccccyyk.",
                  "..kyccccyk..", "...kyyyyk...", ".....yy....."],
        "tarjeta": ["kkkkkkkkkkkk", "kyyyyyyyyyyk", "kkkkkkkkkkkk", "kyyyyyyyyyyk", "kyRRyyyyyyyk", "kyRRyyycycyk",
                    "kyyyyyyyyyyk", "kkkkkkkkkkkk"],
        "saco": ["....k..k....", ".....kk.....", "....kyyk....", "...koooyk...", "..koyyyoyk..", ".koyykyyoyk.",
                 ".koyykyyoyk.", ".kooyyyooyk.", "..kkkkkkkk.."],
        "iman": ["..RRk..kss..", "..RRk..kss..", "..RRk..kss..", "..RRk..kss..", "..RRk..kss..", "..RRRkkssk..",
                 "...RRRsss...", "....RRss...."],
        "cartera": ["............", ".kkkkkkkkk..", ".krrrrrrrrk.", ".krrrrkkkkk.", ".krrrrkyyyk.", ".krrrrkkkkk.",
                    ".krrrrrrrrk.", ".kkkkkkkkkk."],
        "ficha_vip": icono_ficha("v", "p"),
        "baraja_doble": varios_naipes(["J", "J"], ["R", "k"]),
        "anillo_sello": ["....yyyy....", "...yRRRRy...", "...yRRRRy...", "....yyyy....", "...y....y...", "..y......y..", "..y......y..", "...y....y...", "....yyyy...."],
        "baston": ["...kkkkk....", "..kyyyyyk...", "...kkkyyk...", ".....kdk....", ".....kdk....", ".....kdk....", ".....kdk....", ".....kdk....", ".....kdk....", ".....kyk...."],
        "pajarita": ["............", "kk........kk", "kRRk....kRRk", "kRRRkkkkRRRk", "kRRRkyykRRRk", "kRRRkkkkRRRk", "kRRk....kRRk", "kk........kk"],
        "cerveza": ["...cccccc...", "..cccccccc..", ".kyyyyyyyk..", ".kyoyyoyyk.k", ".kyyyoyyykkk", ".kyoyyyoyk.k", ".kyyyoyyykk.", ".kkkkkkkkk.."],
        "pata_conejo": ["....cc......", "...cccc.....", "...cccc.....", "..ccccc.....", "..cccc......", "..ccc.......", "..yy........", ".kyyk.......", ".kkkk......."],
        "fajo": ["kkkkkkkkkkkk", "kGGGGGGGGGGk", "kkkkkkkkkkkk", "kGGGGyGGGGGk", "kkkkkyykkkkk", "kGGGGyGGGGGk", "kkkkkkkkkkkk"],
        "manga": ["kkkk........", "kddk.ccc....", "kddkkcRc....", "kdddkcRc....", "kdddkccc....", ".kddk.......", ".kkkk......."],
        "corbata": ["....kkkk....", "....kRRk....", ".....kk.....", "....kRRk....", "...kRRRRk...", "...kRRRRk...", "...kRRRRk...", "....kRRk....", ".....kk....."],
        "antifaz": ["............", "kkkkkkkkkkkk", "kpppkppkpppk", "kpkkpkkpkkpk", "kpppkkkkpppk", ".kkkk..kkkk."],
        "guantes": ["..c.c.c.....", "..c.c.c.c...", "..c.c.c.c...", "..ccccccc...", "..ccccccc.c.", "..cccccccc..", "..ccccccc...", "...ccccc....", "...sssss...."],
        "chapa": ["...yyyyyy...", "..yoooooyy..", ".yoyyyyyoyy.", ".yoyRRyyoyy.", ".yoyRRyyoyy.", ".yoyyyyyoyy.", "..yoooooyy..", "...yyyyyy..."],
        "mechero": ["...o........", "..oyo.......", "..oyo.......", "...o........", ".kkkkkkk....", ".kyyyyyk....", ".kyoyoyk....", ".kyyyyyk....", ".kkkkkkk...."],
        "seguro": ["kkkkkkkkkkkk", "kGGGGGGGGGGk", "kGGGGcGGGGGk", "kGGGccGGGGGk", "kGGcGcGGcGGk", "kGGGGcGcGGGk",
                   "kGGGGccGGGGk", ".kGGGcGGGGk.", "..kkGGGGkk..", "....kkkk...."],
    }
    dibujos.update(pasivos_punchy())
    dibujos.update({nombre: contorno(sprite(filas, 12)) for nombre, filas in PASIVOS_HARDCORE.items()})
    for nombre, dibujo in dibujos.items():
        icono = dibujo if isinstance(dibujo, Image.Image) else sprite(dibujo, 12)
        if nombre not in FINOS + SUAVES:
            guardar(icono, f"pasivos/{nombre}.png")

    reparto = lienzo(16, 16)
    rect(reparto, 3, 2, 10, 13, "k"); rect(reparto, 4, 3, 8, 11, "b")
    rect(reparto, 6, 1, 8, 13, "k"); rect(reparto, 7, 2, 6, 11, "c")
    texto(reparto, 8, 5, "?", "R")
    guardar(reparto, "objetos/rebarajar.png")


def eventos():
    trofeo = lienzo(12, 12)
    rect(trofeo, 3, 0, 6, 6, "y"); rect(trofeo, 1, 1, 2, 3, "o"); rect(trofeo, 9, 1, 2, 3, "o"); rect(trofeo, 5, 6, 2, 3, "y"); rect(trofeo, 3, 9, 6, 2, "o")
    guardar(contorno(trofeo), "objetos/trofeo.png")


def icono_app():
    icono = icono_ficha("R", "r").resize((120, 120), Image.NEAREST)
    lienzo_icono = lienzo(128, 128)
    lienzo_icono.alpha_composite(icono, (4, 4))
    if not mismos_pixeles(lienzo_icono, RAIZ / "icon.png"):
        lienzo_icono.save(RAIZ / "icon.png")


# ---------------------------------------------------------------- sala de apuestas
def simbolo_siete():
    img = lienzo(16, 16)
    rect(img, 3, 2, 10, 3, "R"); rect(img, 10, 5, 3, 2, "R"); rect(img, 9, 7, 3, 2, "R")
    rect(img, 8, 9, 3, 2, "R"); rect(img, 7, 11, 3, 3, "R")
    rect(img, 3, 2, 10, 1, "o"); pon(img, 3, 3, "o")
    return contorno(img)


def simbolos_tragaperras():
    """Los rodillos: siete, moneda, corazón, carta, diamante, órdago y los cuatro malos."""
    f = [simbolo_siete()]
    moneda = lienzo(16, 16)
    elipse(moneda, 7.5, 7.5, 6.2, 6.2, "o"); elipse(moneda, 7.5, 7.5, 5.2, 5.2, "y")
    rect(moneda, 7, 4, 2, 8, "o"); rect(moneda, 5, 5, 6, 1, "o"); rect(moneda, 5, 10, 6, 1, "o")
    pon(moneda, 5, 4, "c"); pon(moneda, 4, 5, "c")
    f.append(contorno(moneda))
    corazon = lienzo(16, 16)
    for y, fila in enumerate([".RRR..RRR.", "RRcRRRRRRR", "RcRRRRRRRR", "RRRRRRRRRR", ".RRRRRRRr.", "..RRRRRr..", "...RRRr...", "....Rr...."]):
        for x, ch in enumerate(fila):
            if ch != ".":
                pon(corazon, x + 3, y + 4, ch)
    f.append(contorno(corazon))
    carta = lienzo(16, 16)
    rect(carta, 4, 2, 8, 12, "c"); texto(carta, 5, 3, "A", "k"); palo(carta, 6, 8, "picas", "k")
    f.append(contorno(carta))
    diamante = lienzo(16, 16)
    for y in range(12):
        ancho = 7 - abs(y - 4) if y <= 4 else 7 - (y - 4)
        ancho = max(ancho, 0)
        for x in range(8 - ancho, 8 + ancho):
            pon(diamante, x, y + 2, "B" if (x + y) % 4 else "c")
    rect(diamante, 2, 5, 12, 1, "b")
    f.append(contorno(diamante))
    ordago = lienzo(16, 16)
    ordago.alpha_composite(icono_ordago(), (2, 2))
    f.append(ordago)
    calavera = lienzo(16, 16)
    elipse(calavera, 7.5, 6.5, 5.5, 5.0, "c"); rect(calavera, 5, 10, 6, 3, "c")
    rect(calavera, 4, 6, 3, 3, "k"); rect(calavera, 9, 6, 3, 3, "k"); pon(calavera, 7, 9, "k"); pon(calavera, 8, 9, "k")
    for x in (6, 8, 10):
        pon(calavera, x, 12, "s")
    f.append(contorno(calavera))
    gato = sprite(["", "", "...k.......k....", "...kk.....kk....", "...kkkkkkkkk....", "..kkykkkkkykk...", "..kkkkkkkkkkk...",
                   "..kkkkkpkkkkk...", "...kkkkkkkkk....", "....kkkkkkk.....", "...kkkkkkkkk....", "...kkkkkkkkkk...", "...kkkkkkkkk.k..", "....kk...kk..k..", "............k..."], 16)
    f.append(contorno(gato, "v"))
    pistola = lienzo(16, 16)
    rect(pistola, 2, 5, 12, 3, "s"); rect(pistola, 2, 5, 12, 1, "c"); rect(pistola, 11, 8, 3, 6, "o"); rect(pistola, 12, 8, 1, 6, "r")
    rect(pistola, 9, 8, 2, 2, "s"); pon(pistola, 9, 10, "s"); rect(pistola, 1, 4, 2, 1, "s")
    f.append(contorno(pistola))
    antifaz = lienzo(16, 16)
    rect(antifaz, 1, 5, 14, 5, "k"); rect(antifaz, 2, 4, 5, 1, "k"); rect(antifaz, 9, 4, 5, 1, "k")
    rect(antifaz, 3, 6, 3, 2, "c"); rect(antifaz, 10, 6, 3, 2, "c"); rect(antifaz, 7, 9, 2, 2, "d")
    rect(antifaz, 0, 6, 1, 1, "R"); rect(antifaz, 15, 6, 1, 1, "R")
    f.append(contorno(antifaz, "s"))
    guardar(hoja(f), "objetos/simbolos_tragaperras.png")


def sala_apuestas():
    simbolos_tragaperras()


def main():
    (SALIDA / "fuente").mkdir(parents=True, exist_ok=True)
    crear_fuente("pixel", 1)
    crear_fuente("pixel2", 2)
    rodillos()
    proyectiles(); objetos(); baldosas(); cartas(); pasivos(); eventos(); icono_app()
    efectos_punchy(); objetos_punchy(); efectos_ronda2()
    sala_apuestas()


if __name__ == "__main__":
    main()
