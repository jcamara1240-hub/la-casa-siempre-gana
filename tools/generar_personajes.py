"""Los personajes humanos de la partida: los seis protagonistas (y su traje de gala) y los enemigos
con cara. Dibujos en texto por piezas (cabeza, cuerpo, piernas, brazos) que se montan en cada
fotograma, con el contorno puesto al final.

Protagonistas: hoja de 6x3 cuadros de 24x24. Filas: de frente, de espaldas y de lado (mirando a la
derecha). Columnas: 0-1 quieto (respira), 2-5 andando. Los pies caen siempre en la misma línea.

Uso:  python tools/generar_personajes.py
"""
from pathlib import Path

from PIL import Image

from generar_retratos import (CREMA, FIELTRO, GRANA, GRIS, LATON, METAL, NEGRO, NOCHE, ORO, PAPEL, PIEL, ROJO, SANGRE, TINTA,
                              TRAJE, VINO, Retrato)

SALIDA = Path(__file__).resolve().parent.parent / "assets/personajes"
CUADRO = 24
X0, Y0 = 5, 1  # dónde empieza el dibujo dentro del cuadro

PALETA = {
    "k": "14101e", "d": "2a1f3d", "h": "3c3054", "p": "4a3466", "v": "7a5aa0", "V": "b48cdc",
    "g": "1f5c50", "G": "2f8a6b", "m": "6ccf94", "r": "8f2340", "R": "d63d4f", "P": "ff7a78",
    "o": "f0813c", "O": "ffb070", "e": "b0502c", "y": "f7c64a", "Y": "ffe9a0", "q": "a8642c",
    "c": "f7ecd2", "w": "ffffff", "s": "a89a8e", "a": "6c6474", "b": "2e6fb0", "B": "6fc3e8", "n": "1c3c70",
    "t": "c8794a", "u": "7d4630", "x": "5a3020",
}


def color(ch):
    h = PALETA[ch]
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def pega(img, filas, x, y, mapa=None):
    for j, fila in enumerate(filas):
        for i, ch in enumerate(fila):
            if ch in ". ":
                continue
            ch = (mapa or {}).get(ch, ch)
            if 0 <= x + i < img.width and 0 <= y + j < img.height:
                img.putpixel((x + i, y + j), color(ch))


def contorno(img):
    out = img.copy()
    for y in range(img.height):
        for x in range(img.width):
            if img.getpixel((x, y))[3]:
                continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if 0 <= x + dx < img.width and 0 <= y + dy < img.height and img.getpixel((x + dx, y + dy))[3]:
                    out.putpixel((x, y), color("k"))
                    break
    return out


def hoja(cuadros, columnas):
    an, al = cuadros[0].size
    img = Image.new("RGBA", (an * columnas, al * -(-len(cuadros) // columnas)))
    for i, c in enumerate(cuadros):
        img.paste(c, ((i % columnas) * an, (i // columnas) * al))
    return img


def guardar(img, nombre):
    destino = SALIDA / f"{nombre}.png"
    if destino.exists():
        with Image.open(destino) as viejo:
            if viejo.size == img.size and viejo.convert("RGBA").tobytes() == img.tobytes():
                return
    img.save(destino)


# ================================================================ protagonistas
# Cada cabeza y cada cuerpo: frente, espalda y lado. 14 de ancho. El cuerpo va debajo de la cabeza.
TAHUR = {
    "cabeza": [[
        ".....vvvv.....",
        "...vvVVvvvp...",
        "..vVVvvvvvpp..",
        "..vVvpppppvp..",
        ".vVvpdddddpvp.",
        ".vVpdddddddpp.",
        ".vvpyyddyydpp.",
        ".vvpdyddyddpp.",
        "..vpdddddddp..",
        "..pvpdddddpp..",
        "...ppvvvvpp...",
    ], [
        ".....vvvv.....",
        "...vvVVvvvp...",
        "..vVVvvvvvpp..",
        "..vVvvvvvvpp..",
        ".vVvvvvvvvppp.",
        ".vVvvvvvvvppp.",
        ".vvvvvvvvpppp.",
        ".vvvvvvvppppp.",
        "..vvvvvppppp..",
        "..pvvvpppppp..",
        "...ppppppppp..",
    ], [
        "....vvvv......",
        "..vvVVvvvv....",
        ".vVVvvvvvvvp..",
        ".vVvvvvppppp..",
        ".vVvvvpdddddp.",
        ".vvvvpddddddp.",
        ".vvvvpdddyyd..",
        ".vvvvpddddyd..",
        ".pvvvvpddddp..",
        "..pvvvvpppp...",
        "...ppvvvvp....",
    ]],
    "cuerpo": [[
        "..vrRRyyRRrv..",
        "..vRPRccRRrp..",
        "..pRRRRRRRrp..",
        "..prRRyRRrrp..",
        "...rrrrrrrr...",
    ], [
        "..vvvvvvvvpp..",
        "..vVvvvvvppp..",
        "..vvvvvvpppp..",
        "..vvvvvppppp..",
        "...vvvppppp...",
    ], [
        "...vvvRRRr....",
        "..vVvpRPRR....",
        "..vvvprRRR....",
        "..vvpprRRr....",
        "..vpp.rrrr....",
    ]],
    "manga": "vp", "guante": "c", "pantalon": "dk", "zapato": "u", "cosa": "naipe",
}
CRUPIER = {
    "cabeza": [[
        "....gGGGGg....",
        "...GmmGGGGg...",
        "..GmGGGGGGGg..",
        ".yyyyyyyyyyyy.",
        ".mmmmmmmmmmmm.",
        "..gGGGGGGGGg..",
        "..GOOooooogG..",
        ".GGOkOookoeGg.",
        ".GGOPOoooPegg.",
        ".GggOoRRoeggg.",
        "..gg.oooe.gg..",
    ], [
        "....gGGGGg....",
        "...GmmGGGGg...",
        "..GmGGGGGGGg..",
        ".yyyyyyyyyyyy.",
        "..GmGGGGGGGg..",
        "..GGGGGGGGGg..",
        "..GmGGGGGGgg..",
        ".GGGGGGGGGGgg.",
        ".GGGGGGGGgggg.",
        ".GgGGgGGggggg.",
        "..gg.gggg.gg..",
    ], [
        "...gGGGGg.....",
        "..GmmGGGGg....",
        ".GmGGGGGGGg...",
        ".yyyyyyyyyyyy.",
        ".gGGGGGmmmmmm.",
        ".GmGGGOooogggg",
        ".GGGGGOoooo...",
        ".GGGGGOookoo..",
        ".GGGGgoPoooo..",
        ".gGGgg.oooR...",
        "..ggg..ooo....",
    ]],
    "cuerpo": [[
        "...cwcRRcccs..",
        "..cckcyrckcs..",
        "..cskkcckkss..",
        "...dkkyckkd...",
        "...dkkkkkkd...",
    ], [
        "...cccccccs...",
        "..ckkkkkkkks..",
        "..ckhkkkkkks..",
        "...dkkkkkkd...",
        "...dkkkkkkd...",
    ], [
        "....ccccR.....",
        "...ckkkcRr....",
        "...ckhkkcc....",
        "...dkkkkyc....",
        "...dkkkkk.....",
    ]],
    "manga": "cs", "guante": "O", "pantalon": "pd", "zapato": "r", "cosa": "fichas", "liga": "R",
}
HEREDERA = {
    "cabeza": [[
        "....y.cBc.y...",
        "....yyyyyyy...",
        "...yYYyyyyyq..",
        "..yYYyyyyyyyq.",
        "..yYyOOooyyyq.",
        "..yyOOOoooyyq.",
        "..yyObOoobyyq.",
        "..yyObOoobeyq.",
        "..yyPOOooPeyq.",
        "..yYyOoRReyyq.",
        "..yYyyooeyyqq.",
        "..yYy.oe.yyq..",
        "..yy......yq..",
    ], [
        "....y.cBc.y...",
        "....yyyyyyy...",
        "...yYYyyyyyq..",
        "..yYYyyyyyyyq.",
        "..yYyyyyyyyyq.",
        "..yYyyyyyyyqq.",
        "..yYyyyyyyyqq.",
        "..yyyyyyyyyqq.",
        "..yyYyyyyyqqq.",
        "..yyYyyyyyqqq.",
        "..yyyyyyyqqqq.",
        "..yyyYyyyqqq..",
        "...yyyyyyqq...",
        "....yyyyqq....",
    ], [
        "...y.yBy......",
        "...yyyyyy.....",
        "..yYYyyyyyq...",
        ".yYYyyyyyyyq..",
        ".yYyyyyOOoyy..",
        ".yYyyyOOoooy..",
        ".yYyyyOOobo...",
        ".yYyyyOoobo...",
        ".yyyyyoPoooo..",
        ".yYyyyyOooR...",
        ".yYyyyyqoo....",
        ".yyyyyyq......",
        "..yyyyq.......",
        "...yyq........",
    ]],
    "cuerpo": [[
        "....OoccoO....",
        "...bBwBBBBb...",
        "...bBBBBBbn...",
        "....yyyyyy....",
        "...bBBBBBbn...",
        "..bBwBBBbBbn..",
        "..bBBbBBbBbn..",
    ], [
        "....bBBBBn....",
        "...bBBBBBbn...",
        "...bBBBBBbn...",
        "....yyyyyy....",
        "...bBBBBBbn...",
        "..bBBbBBbBbn..",
        "..bBBbBBbBbn..",
    ], [
        "....bOoc......",
        "....bBBBb.....",
        "....bBBBb.....",
        "....yyyyy.....",
        "...bBBBBBn....",
        "..bBwBBbBbn...",
        "..bBBbBBbBn...",
    ]],
    "manga": "Oo", "guante": "O", "pantalon": "oe", "zapato": "y", "cosa": "abanico",
}
BORRACHO = {
    "cabeza": [[
        "...s..ss..s...",
        "..scsccssss.s.",
        ".scccsssssssa.",
        "..scOOOoosssa.",
        ".ssOOOooooeaa.",
        ".sOaaOooaaea..",
        ".OOckOoockeo..",
        ".oOOPRRooPeo..",
        "..PPRRPRoPe...",
        "..assssssaa...",
        "...asskksa....",
        "....asssa.....",
    ], [
        "...s..ss..s...",
        "..scsccssss.s.",
        ".scccsssssssa.",
        ".sccssssssssa.",
        ".scsssssssaaa.",
        ".sssssssssaa..",
        ".osscsssssaao.",
        ".ossssssaaaao.",
        "..ssssssaaa...",
        "..aesssaaea...",
        "...eeaaaee....",
        "....eeeee.....",
    ], [
        "..s..ss.s.....",
        ".scsccsssss...",
        ".sccssssssss..",
        ".scsssOOooos..",
        ".sssssOOoooo..",
        ".ssssaOoaaoo..",
        ".sssOoooockoR.",
        ".asseoooooPRR.",
        "..aaessPoooR..",
        "...asssssss...",
        "...aassskk....",
        "....assss.....",
    ]],
    "cuerpo": [[
        "..oOOceRcooe..",
        "..oOoccRcooe..",
        "..ooocRccoee..",
        "...eocRcooe...",
        "...xxxyyxxx...",
    ], [
        "..oOOoooooee..",
        "..oOooooooee..",
        "..ooooooooee..",
        "...eoooooee...",
        "...xxxxxxxx...",
    ], [
        "....oOooRc....",
        "...oOoooRc....",
        "...ooooocRc...",
        "...eooooRcc...",
        "...xxxxxxy....",
    ]],
    "manga": "oe", "guante": "O", "pantalon": "bn", "zapato": "u", "cosa": "botella",
}
MAGO = {
    "cabeza": [[
        "...bBbbbbbn...",
        "...bBbbbbbn...",
        "...bBbbbbbn...",
        "...yYyyyyyq...",
        ".nbBbbbbbbbnn.",
        "..nnnnnnnnnn..",
        "..kOOOooooek..",
        "..kOkOookoek..",
        "..OOkOookoeo..",
        "..kOOOoooee...",
        "..hkkkookkkh..",
        "...hOoeooh....",
        ".....kkk......",
    ], [
        "...bBbbbbbn...",
        "...bBbbbbbn...",
        "...bBbbbbbn...",
        "...yYyyyyyq...",
        ".nbBbbbbbbbnn.",
        "..nnnnnnnnnn..",
        "..khhkkkkkkk..",
        "..khkkkkkkkk..",
        "..okkkkkkkko..",
        "..kkkkkkkkkk..",
        "...eekkkkee...",
        "....eeeeee....",
    ], [
        "...bBbbbbn....",
        "...bBbbbbn....",
        "...bBbbbbn....",
        "...yYyyyyq....",
        ".nbBbbbbbbbbn.",
        "..nnnnnnnnnn..",
        "..kkkkOOooo...",
        "..khkkOookoo..",
        "..kkoeOookooo.",
        "...kkOooooo...",
        "...ekoooookkh.",
        "....eooooo.h..",
        "......kkk.....",
    ]],
    "cuerpo": [[
        "..bvcwyycvvn..",
        ".bbVvccccvpnn.",
        ".bbvvpycpvpnn.",
        ".bn.vvyvvp.nn.",
        ".bn.pvvvpp.nn.",
    ], [
        "..bbBbbbbbnn..",
        ".bbBbbbbbbnnn.",
        ".bbBbbbbbbnnn.",
        ".bBbbbbbbbnnn.",
        ".bbbbbbbbnnnn.",
        "..bbbbnnnnnn..",
    ], [
        "...bbbvcy.....",
        "..bBbbvVcv....",
        "..bbbnvvyv....",
        ".bbbn.vvvp....",
        ".bbnn.pvvp....",
        ".nnn..........",
    ]],
    "manga": "vp", "guante": "w", "pantalon": "dk", "zapato": "n", "cosa": "varita",
}
GORILA = {
    "cabeza": [[
        "....OOoooo....",
        "...OOOOoooo...",
        "..OOOOooooee..",
        "..OOooooooee..",
        "..hkkkkkkkkk..",
        ".okhhkkkhhkkeB",
        ".ookkkookkkoeB",
        "..oOOoeoooee..",
        "..dhooooooed..",
        "..dhhkkkkhdd..",
        "...dhhhhhdd...",
    ], [
        "....OOoooo....",
        "...OOOOoooo...",
        "..OOOOooooee..",
        "..OOoooooeee..",
        "..OOoooooeee..",
        "Boooooooooeeo.",
        "Booooooooeeeo.",
        "..ooooooeeee..",
        "..eoeeeeeeee..",
        "..eeooooooee..",
        "...eeeeeeee...",
    ], [
        "...OOoooo.....",
        "..OOOoooooo...",
        ".OOOooooooee..",
        ".OOoooooooee..",
        ".Oookkkkkkkkk.",
        ".OooeBookhhkk.",
        ".oooeBoookkke.",
        ".eoooooooooooo"[:13] + ".",
        ".eeooohoooee..",
        "..eeohhhkkh...",
        "....hhhhhd....",
    ]],
    "cuerpo": [[
        "phphcwRRcchhpd",
        "phhhdcRRcdhhhd",
        "hhhhhdrRdhhhhd",
        ".dhhhdrrdhhhd.",
        "..dhhhhhhhhd..",
    ], [
        "phhhhhhhhhhhhd",
        "phhhhhhhhhhhdd",
        "hhhhhhhhhhhhdd",
        ".dhhhhhhhhdd..",
        "..dhhhhhhhd...",
    ], [
        "..phhhhhcR....",
        ".phhhhhhhcR...",
        ".hhhhhhhhdr...",
        ".dhhhhhhhd....",
        "..dhhhhhhd....",
    ]],
    "manga": "hd", "guante": "o", "pantalon": "hd", "zapato": "a", "cosa": "", "ancho": 1,
}
PROTAGONISTAS = {"tahur": TAHUR, "crupier": CRUPIER, "heredera": HEREDERA, "borracho": BORRACHO, "mago": MAGO,
                 "guarda": GORILA}

# El traje de gala: esmoquin con solapa de raso y pajarita de oro. Quien ya va de negro, de blanco.
ESMOQUIN = [[
    "...hdcyyccdd..",
    "..hhvcwwcvdd..",
    "..hhdvccvddd..",
    "...hddycddd...",
    "...ddddddddd..",
], [
    "...hhddddddd..",
    "..hhdddddddd..",
    "..hhdddddddd..",
    "...hdddddddd..",
    "...dddd.ddd...",
], [
    "....hhdcy.....",
    "...hhdddvc....",
    "...hhddddy....",
    "...hdddddd....",
    "...ddddddd....",
]]
VESTIDO_GALA = {"b": "k", "B": "d", "n": "k", "w": "V"}
DE_BLANCO = {"p": "w", "h": "c", "d": "s", "R": "k", "r": "h"}


def piernas(img, cfg, fila, paso, y):
    """paso: 0 quieto, 1 zancada, 2 de paso, 3 la otra zancada."""
    tela, sombra = cfg["pantalon"]
    z = cfg["zapato"]
    an = cfg.get("ancho", 0)
    if fila == 2:
        # De lado: abre y cierra el compás.
        pies = {0: ((5, 3), (8, 3)), 1: ((3, 2), (9, 3)), 2: ((6, 3), (7, 2)), 3: ((9, 2), (3, 3))}[paso]
        for i, (x, largo) in enumerate(pies):
            t = sombra if i == 0 else tela
            pega(img, [t * 2] * (largo - 1), X0 + min(max(x, 4), 8), y)
            pega(img, [z * 3], X0 + x, y + largo - 1)
        return
    izq, der = {0: (3, 3), 1: (3, 2), 2: (3, 3), 3: (2, 3)}[paso]
    for x, largo, t in ((3 - an, izq, tela), (8, der, sombra)):
        pega(img, [t * (3 + an)] * (largo - 1), X0 + x, y)
        pega(img, [z * (3 + an)], X0 + x, y + largo - 1)


COSAS = {
    "naipe": ["ccc", "cRc", "crc", "ccc"],
    "fichas": ["RcR", "GcG", "ycy"],
    "abanico": ["PRP", "RPR", ".y."],
    "botella": [".m.", ".G.", "mGg", "ccc", "Ggg"],
    "varita": [".Y.", "YwY", ".Y.", ".c.", ".s."],
}


def brazos(img, cfg, fila, paso, y, delante):
    luz, sombra = cfg["manga"]
    mano = cfg["guante"]
    an = cfg.get("ancho", 0)
    largo = 4
    cosa = COSAS.get(cfg["cosa"], [])

    def brazo(x, dy, t, ancho=2):
        filas = [t * ancho] * (largo - 1) + [mano * ancho]
        if cfg.get("liga"):
            filas[1] = cfg["liga"] * ancho
        pega(img, filas, X0 + x, y + 1 + dy)
    if fila == 2:
        mueve = {0: 0, 1: -2, 2: 0, 3: 2}[paso]
        if delante:
            pega(img, [luz * 2, luz * 2], X0 + 5 + an, y + 1)
            pega(img, [luz * 2, mano * 2], X0 + 5 + an + (1 if mueve >= 0 else -1) + mueve // 2, y + 3)
            if cosa and mueve >= 0:
                pega(img, cosa, X0 + 7 + mueve // 2, y + 5 - len(cosa))
        else:
            pega(img, [sombra * 2, mano * 2], X0 + 6 - mueve, y + 3)
        return
    if delante:
        return
    sube = {0: (0, 0), 1: (-1, 0), 2: (0, 0), 3: (0, -1)}[paso]
    brazo(1 - an * 2, sube[0], luz, 2 + an)
    brazo(11, sube[1], sombra, 2 + an)
    if cosa and fila == 0:
        pega(img, cosa, X0 + 12, y + 4 + sube[1] - len(cosa) + 1)


def cuadro(cfg, fila, col, gala):
    paso = (0, 0, 1, 2, 3, 2)[col]
    baja = (0, 1, 0, 1, 0, 1)[col]  # el cuerpo sube y baja; los pies, en su sitio
    img = Image.new("RGBA", (CUADRO, CUADRO))
    cuerpo = cfg["cuerpo"][fila]
    y = Y0 + 10 + baja
    mapa = {}
    if gala:
        if cfg is GORILA:
            mapa = DE_BLANCO
        elif cfg is HEREDERA:
            mapa = VESTIDO_GALA
        else:
            cuerpo = ESMOQUIN[fila]
            cfg = {**cfg, "manga": "hd", "pantalon": "dk", "zapato": "h", "liga": None}
    if gala and cfg is GORILA:
        cfg = {**cfg, "manga": "cs"}
    piernas(img, cfg, fila, paso, Y0 + 15)
    if fila != 0 or cfg["cosa"] == "":
        brazos(img, cfg, fila, paso, y, False)
    pega(img, cuerpo, X0, y, mapa)
    if fila == 0 and cfg["cosa"] != "":
        brazos(img, cfg, fila, paso, y, False)
    pega(img, cfg["cabeza"][fila], X0, Y0 + baja)
    brazos(img, cfg, fila, paso, y, True)
    return contorno(img)


def protagonistas():
    for nombre, cfg in PROTAGONISTAS.items():
        for gala in (False, True):
            img = hoja([cuadro(cfg, f, c, gala) for f in range(3) for c in range(6)], 6)
            guardar(img, f"pj_{nombre}" + ("_gala" if gala else ""))
            if nombre == "tahur" and not gala:
                guardar(img, "protagonista")


# ================================================================ enemigos con cara
# Cuatro fotogramas: 0-2 andando y 3 el aviso (algo se enciende). Los pies, en la última fila.
MATON = {
    "cabeza": [
        "....ppvvpp....",
        "...pvVvvvpp...",
        "...rRRRRRrr...",
        ".vvvvvvppppppp",
        "..eeeeeeeeee..",
        "..OwkoowkoeE..".replace("E", "e"),
        "..OOoOooooee..",
        "..aooeeeeoaa..",
        "..aaawcwcaaa..",
        "...aaaaaaaa...",
    ],
    "cuerpo": [
        ".savscRRcsvas.",
        "ssavsacRasvasa",
        "ssavsacrasvasa",
        "ssavsaasasvasa",
        "..avsaasasva..",
        "..avsaasasva..",
    ],
    "pantalon": "sa", "zapato": "k",
}
RATERO = {
    "cabeza": [
        "....hhhhhh....",
        "...hphhhhhd...",
        "..hphhhhhhhd..",
        "..hhhhhhhhdd..",
        "..kkkkkkkkkk..",
        "..kwwkkkwwkk..",
        "..kwRkkkwRkk..",
        "..OOooooooee..",
        "..OowwwwwoeE..".replace("E", "e"),
        "...oooooeee...",
    ],
    "cuerpo": [
        "...ccccccs....",
        "..ockkkkkkso..",
        "..occcccccso..",
        "..ookkkkkkoo..",
        "...ccccccs....",
        "...hhhhhhd....",
    ],
    "pantalon": "hd", "zapato": "a",
}
CRUPIER_E = {
    "cabeza": [
        "....hhkkkk....",
        "...hhkkkkkk...",
        ".mmmGGGGGGGgg.",
        "GmmGGGGGGGGggg",
        "..eeeeeeeeee..",
        "..OwkooowkeE..".replace("E", "e"),
        "..OOooOoooee..",
        "..Ohkkkkkkhe..",
        "..OkeRRRRekE..".replace("E", "e"),
        "...ooooooee...",
    ],
    "cuerpo": [
        "..ckcRrRckcs..",
        ".cckhcyckkcss.",
        ".RRkhcckkkrr..",
        ".cckkkykkkcs..",
        ".Oo.kkkkkk....",
        "....kkkkkk....",
    ],
    "pantalon": "hd", "zapato": "a",
}
PORTERO = {
    "cabeza": [
        "....hhdddddd....",
        "...hhddddddddd..",
        "...ddddyyydddd..",
        "..kkkkkkkkkkkkk.",
        "...eeeeeeeeeee..",
        "..OhhkkohhkkoeB.",
        "..OhkkkokkkkoeB.",
        "..OOooOOoooooe..",
        "...oohhhhhhooe..",
        "...ohheeeehhe...",
        "....hhhhhhhd....",
    ],
    "cuerpo": [
        "..hhhcwRRcwdddd...",
        ".hhhhhcRRcddddddd.",
        "hhphhhdRrdddddyddd",
        "hhhdhhhrrddddddddd",
        "hhd.hhhdyddddd.ddd",
        "hhd.hhhddddddd.ddd",
        "ccc.hhhdyddddd.ccs",
        "Occ.hddddddddd.cso",
    ],
    "pantalon": "hd", "zapato": "a",
}


def pasos(img, cfg, f, x1, x2, an, y):
    """Las piernas de un enemigo de frente: en cada zancada se levanta una."""
    tela, sombra = cfg["pantalon"]
    alza = {0: (0, 1), 1: (0, 0), 2: (1, 0), 3: (0, 0)}[f]
    for x, t, sube in ((x1, tela, alza[0]), (x2, sombra, alza[1])):
        pega(img, [t * an] * (2 - sube), x, y)
        pega(img, [cfg["zapato"] * an], x, y + 2 - sube)


def enemigo(cfg, f, tam=22):
    img = Image.new("RGBA", (tam, tam))
    b = 0 if f in (0, 2) else 1
    pasos(img, cfg, f, 7, 12, 3, tam - 4)
    pega(img, cfg["cuerpo"], 4, tam - 10 + b)
    pega(img, cfg["cabeza"], 4, tam - 20 + b)
    return img, b


def enemigos():
    maton, ratero, crupier, portero = [], [], [], []
    for f in range(4):
        aviso = f == 3
        # El matón y su metralleta: en el aviso, la boca echa fuego.
        img, b = enemigo(MATON, f)
        pega(img, ["....kkkkkkkkkkkk..", "xxxxkaakkkaakkkkkk", "xxx..oo.sss..oo...", "xx......aaa......."], 2, 15 + b)
        if aviso:
            pega(img, ["Y..", "wYy", "Y.."], 19, 14 + b)
        maton.append(contorno(img))
        # El ratero, con el saco al hombro.
        img, b = enemigo(RATERO, f)
        pega(img, [".xx..", "qyyq.", "yYyyq", "yyqyq", "yqyyq", "qyyqq", ".qqq."] if not aviso
             else [".xx..", "yYYy.", "YwYYy", "YYyYy", "YyYYy", "yYYyy", ".yyy."], 16, 11 + b)
        ratero.append(contorno(img))
        # El crupier y su abanico, que brilla cuando va a tirar.
        img, b = enemigo(CRUPIER_E, f)
        n = "Y" if aviso else "c"
        pega(img, [f"..{n}{n}...", f"{n}{n}{n}R{n}{n}.", f"{n}k{n}{n}{n}R{n}", f".{n}{n}{n}{n}{n}{n}", f"..{n}{n}{n}{n}.", "...Oo.."], 14, 9 + b)
        crupier.append(contorno(img))
        # El portero: dos metros de traje.
        img = Image.new("RGBA", (26, 26))
        b = 0 if f in (0, 2) else 1
        pasos(img, PORTERO, f, 8, 14, 4, 22)
        pega(img, PORTERO["cuerpo"], 4, 14 + b)
        pega(img, PORTERO["cabeza"], 5, 3 + b)
        if aviso:
            pega(img, ["RRR"], 8, 9 + b)
            pega(img, ["RRR"], 13, 9 + b)
        portero.append(contorno(img))
    for nombre, cuadros in (("maton", maton), ("ratero", ratero), ("crupier", crupier), ("portero", portero)):
        guardar(hoja(cuadros, 4), nombre)


# Los camareros (en el código, el "botones"): tres personas con el mismo uniforme en otro color.
CAMARERO = {
    "cabeza": [
        "...HhHHHH...",
        "..HhHHHHHH..",
        "..HHHHHHHH..",
        "..H1122233..",
        ".12wk22wk23.",
        ".1122122233.",
        "..12222233..",
        "..1244442...",
        "...12223....",
    ],
    "cuerpo": [
        "..cLcTtTcS..",
        ".ccLLccLSSs.",
        ".ccLLcyLSSs.",
        ".ccLLLLLSS..",
        ".2..LLyLS...",
        "....LLLLS...",
    ],
}
CAMAREROS = [
    {"L": "R", "S": "r", "T": "k", "t": "h", "1": "O", "2": "o", "3": "e", "H": "k", "h": "h", "4": "k"},
    {"L": "G", "S": "g", "T": "R", "t": "r", "1": "O", "2": "t", "3": "u", "H": "x", "h": "u", "4": "R"},
    {"L": "v", "S": "p", "T": "y", "t": "q", "1": "t", "2": "u", "3": "x", "H": "k", "h": "h", "4": "k"},
]


def camareros():
    for n, mapa in enumerate(CAMAREROS):
        cuadros = []
        for f in range(4):
            img = Image.new("RGBA", (22, 23))
            b = 0 if f in (0, 2) else 1
            pasos(img, {"pantalon": "pd", "zapato": "a"}, f, 5, 9, 3, 19)
            pega(img, CAMARERO["cuerpo"], 2, 13 + b, mapa)
            pega(img, CAMARERO["cabeza"], 2, 4 + b, mapa)
            # El paño en el brazo y la bandeja en alto, con la copa o con la bomba.
            pega(img, ["cc", "RR", "cc", "cs"], 2, 16 + b)
            pega(img, ["cs", "cs", "cs"], 14, 11 + b)
            pega(img, ["2"], 15, 10 + b, mapa)
            pega(img, ["wsssssa"], 13, 9 + b)
            if f == 3:
                pega(img, ["....Y.", "...qw.", ".PRR..", "PwRRr.", "RRRRr.", ".Rrr.."], 14, 3 + b)
                pega(img, ["YYYYYYY"], 13, 9 + b)
            else:
                pega(img, ["....R", "BwBBB", ".BPB.", "..c..", ".ccc."], 14, 4 + b)
            cuadros.append(contorno(img))
        guardar(hoja(cuadros, 4), "botones" + (f"_{n + 1}" if n else ""))


# ================================================================ los clientes de las salas de encuentro
# 32x48 y a tamaño real, en el orden de PanelEvento.TIPOS. Con las herramientas de los retratos.
ABRIGO = ("1c1628", "2a1f3d", "4a3466")
MADERA = ("5a3020", "7d4630", "c8794a")
CANAS = ("6c6474", "a89a8e", "f7ecd2")


def v(r, m, tonos, sombra=(-2, -2), luz=(1, 1)):
    r.pieza(m, tonos, 1, sombra, luz)


def cara(r, x, y, an=7, al=8, tonos=PIEL):
    v(r, r.poli((x - an, y - al), (x + an, y - al), (x + an, y + al - 4), (x + an - 3, y + al), (x - an + 3, y + al), (x - an, y + al - 4)), tonos)
    for s in (-1, 1):
        r.tinta(r.caja(x + s * (an + 1) - (0 if s > 0 else 1), y - 1, 2, 4), tonos[1 if s < 0 else 0])


def ojos(r, x, y, sep=3, iris=NEGRO):
    for s in (-1, 1):
        r.tinta(r.caja(x + s * sep - 1, y, 3, 2), "ffffff")
        r.tinta(r.caja(x + s * sep, y, 1, 2), iris)
        r.tinta(r.caja(x + s * sep - 1, y - 2, 3, 1), NEGRO)


def zapatos(r, x1, x2, y=45, an=7, color=TINTA):
    for x in (x1, x2):
        v(r, r.caja(x, y - 2, an, 4, 1), color, (-1, -1), (1, 1))


def trilero():
    r = Retrato(32, 48)
    for x in (9, 17):
        v(r, r.caja(x, 34, 6, 10), ("1c3c70", "2e6fb0", "6fc3e8"))
    zapatos(r, 8, 17)
    v(r, r.poli((6, 21), (25, 21), (26, 36), (5, 36)), PAPEL)
    for y in (23, 27, 31):
        r.tinta(r.caja(6, y, 20, 2), ROJO)
        r.tinta(r.caja(22, y, 4, 2), VINO)
    v(r, r.capsula((6, 24), (4, 32), 3), PAPEL)
    v(r, r.capsula((25, 24), (27, 31), 3), PAPEL)
    for x, y in ((4, 26), (27, 26)):
        r.tinta(r.caja(x - 2, y, 5, 2), ROJO)
    v(r, r.elipse(4, 35, 2, 2), PIEL, None)
    cara(r, 15, 13)
    ojos(r, 15, 12)
    r.tinta(r.caja(14, 14, 3, 3), "b0502c")
    r.tinta(r.caja(10, 17, 11, 2), NEGRO)  # bigotito y sonrisa
    r.tinta(r.caja(12, 19, 7, 1), "ffffff")
    v(r, r.poli((7, 7), (10, 1), (20, 1), (23, 7)), TINTA)  # la boina
    r.tinta(r.caja(6, 6, 20, 2), NEGRO)
    r.tinta(r.caja(10, 3, 5, 1), "4a3466")
    # Un cubilete en la mano, con la bola asomando
    v(r, r.poli((23, 34), (30, 34), (31, 26), (22, 26)), GRANA)
    r.tinta(r.caja(22, 32, 9, 2), ORO)
    r.tinta(r.elipse(27, 24, 2, 2), ROJO)
    return r


def maquina():
    r = Retrato(32, 48)
    v(r, r.caja(3, 8, 26, 39, 2), GRANA, (-3, -2), (1, 1))
    v(r, r.caja(5, 1, 22, 8, 3), LATON)
    for i in range(4):
        r.tinta(r.caja(8 + i * 5, 4, 2, 2), ROJO if i % 2 else NEGRO)
    v(r, r.caja(6, 12, 20, 14), ("0c0812", "1c1628", "3c3054"))
    r.tinta(r.poli((16, 13), (22, 19), (16, 25), (10, 19)), ORO)
    r.tinta(r.poli((16, 13), (16, 25), (10, 19)), "ffe9a0")
    r.tinta(r.caja(15, 18, 3, 3), NEGRO)
    for i in range(6):
        r.tinta(r.caja(4, 12 + i * 5, 1, 2), ORO if i % 2 else CREMA)
        r.tinta(r.caja(27, 12 + i * 5, 1, 2), CREMA if i % 2 else ORO)
    v(r, r.caja(8, 29, 6, 3, 1), SANGRE, (-1, -1), (1, 1))
    v(r, r.caja(18, 29, 6, 3, 1), FIELTRO, (-1, -1), (1, 1))
    r.tinta(r.caja(8, 36, 16, 5), NEGRO)
    r.tinta(r.caja(9, 39, 14, 2), GRIS)
    r.tinta(r.caja(12, 38, 3, 2), ORO)
    r.tinta(r.caja(17, 38, 3, 2), ORO)
    return r


def prestamista():
    r = Retrato(32, 48)
    zapatos(r, 7, 17)
    v(r, r.poli((5, 22), (26, 22), (29, 43), (2, 43)), ABRIGO)
    v(r, r.poli((11, 21), (20, 21), (16, 36)), PAPEL, (-1, 0), None)
    v(r, r.poli((14, 22), (17, 22), (18, 31), (15, 34), (13, 31)), LATON, (-1, 0), None)
    # Cuello de piel
    v(r, r.poli((3, 25), (8, 19), (13, 22), (10, 31), (5, 32)), CANAS)
    v(r, r.poli((28, 25), (23, 19), (18, 22), (21, 31), (26, 32)), CANAS)
    for x, y in ((6, 27), (9, 23), (24, 27), (21, 24)):
        r.tinta(r.caja(x, y, 1, 2), "6c6474")
    cara(r, 15, 13)
    r.tinta(r.caja(8, 11, 7, 4) | r.caja(17, 11, 6, 4), NEGRO)
    r.tinta(r.caja(8, 11, 15, 1), NEGRO)
    r.tinta(r.caja(9, 12, 2, 1) | r.caja(18, 12, 2, 1), "7a5aa0")
    r.tinta(r.caja(14, 14, 3, 3), "b0502c")
    r.tinta(r.caja(11, 18, 8, 1), NEGRO)
    r.tinta(r.caja(17, 18, 2, 1), ORO)
    v(r, r.poli((8, 7), (9, 1), (22, 1), (23, 7)), ABRIGO)
    v(r, r.elipse(15.5, 7, 13, 2), ABRIGO, (-1, -1), (1, 1))
    r.tinta(r.caja(8, 4, 15, 2), "7a5aa0")
    # El fajo
    v(r, r.capsula((26, 29), (22, 36), 3), ABRIGO)
    v(r, r.caja(14, 34, 9, 6), FIELTRO, (-1, -1), (1, 1))
    r.tinta(r.caja(17, 34, 2, 6), CREMA)
    v(r, r.elipse(23, 37, 2, 2), PIEL, None)
    return r


def camarera():
    r = Retrato(32, 48)
    for x in (10, 16):
        v(r, r.caja(x, 36, 4, 9), PIEL)
    zapatos(r, 8, 16, 46, 6, SANGRE)
    # Melena negra
    v(r, r.poli((4, 9), (9, 3), (20, 3), (24, 9), (25, 25), (4, 25)), TINTA)
    v(r, r.poli((7, 22), (21, 22), (20, 30), (25, 39), (3, 39), (8, 30)), TINTA)
    v(r, r.poli((10, 21), (18, 21), (17, 31), (11, 31)), PAPEL, (-1, 0), None)
    v(r, r.poli((7, 22), (11, 22), (13, 32), (8, 31)), GRANA, (-1, 0), (1, 0))
    v(r, r.poli((21, 22), (17, 22), (15, 32), (20, 31)), GRANA, (-1, 0), (1, 0))
    v(r, r.poli((9, 32), (19, 32), (21, 37), (7, 37)), PAPEL, (-1, -1), None)
    cara(r, 14, 14, 6, 7)
    ojos(r, 14, 13, 3, "2f8a6b")
    r.tinta(r.caja(8, 16, 2, 1) | r.caja(18, 16, 2, 1), "ff7a78")
    r.tinta(r.caja(13, 18, 4, 2), ROJO)
    v(r, r.poli((7, 12), (8, 5), (20, 4), (22, 11), (15, 8)), TINTA)
    v(r, r.caja(9, 1, 11, 3, 1), PAPEL, (-1, -1), None)
    r.tinta(r.caja(12, 21, 6, 2), ROJO)
    # Paño a un lado, bandeja al otro
    v(r, r.capsula((7, 24), (4, 32), 2), PAPEL, (-1, -1), (1, 1))
    v(r, r.capsula((21, 24), (26, 22), 2), PAPEL, (-1, -1), (1, 1))
    v(r, r.caja(20, 18, 12, 2), METAL, (0, -1), (0, 1))
    r.tinta(r.poli((22, 9), (29, 9), (25.5, 13)), "6fc3e8")
    r.tinta(r.caja(22, 9, 8, 1), "ffffff")
    r.tinta(r.caja(25, 13, 1, 4) | r.caja(23, 17, 5, 1), CREMA)
    r.tinta(r.elipse(29, 7, 1, 1), ROJO)
    return r


def mendigo():
    r = Retrato(32, 48)
    for x in (8, 17):
        v(r, r.caja(x, 36, 6, 8), ("4a3466", "6c6474", "a89a8e"))
    zapatos(r, 7, 17, 45, 7, MADERA)
    r.tinta(r.caja(19, 39, 3, 3), "c8794a")  # el parche del pantalón
    v(r, r.poli((5, 23), (26, 23), (28, 40), (3, 40)), TRAJE)
    r.tinta(r.caja(7, 31, 5, 5), "2e6fb0")
    r.tinta(r.caja(7, 31, 5, 1) | r.caja(11, 31, 1, 5), "6fc3e8")
    for y in (28, 34):
        r.tinta(r.caja(15, y, 2, 2), ORO)
    v(r, r.poli((8, 20), (23, 20), (25, 25), (16, 28), (6, 25)), SANGRE)  # bufanda
    cara(r, 15, 13)
    ojos(r, 15, 11, 3, "2e6fb0")
    r.tinta(r.caja(14, 13, 3, 3), "ff7a78")
    v(r, r.poli((8, 15), (12, 16), (19, 16), (23, 15), (22, 21), (16, 25), (9, 21)), CANAS)
    r.tinta(r.caja(13, 18, 5, 1), NEGRO)
    v(r, r.poli((7, 8), (8, 2), (21, 2), (24, 8)), CANAS)  # gorro de lana
    r.tinta(r.caja(7, 7, 18, 2), "6c6474")
    for x in range(8, 24, 3):
        r.tinta(r.caja(x, 7, 1, 2), GRIS)
    v(r, r.elipse(15, 1, 2, 2), SANGRE, None)
    # El bote de las monedas
    v(r, r.capsula((25, 27), (23, 34), 3), TRAJE)
    v(r, r.caja(17, 33, 9, 8, 1), METAL)
    r.tinta(r.caja(17, 36, 9, 2), ROJO)
    r.tinta(r.caja(19, 31, 2, 2) | r.caja(22, 32, 2, 1), ORO)
    v(r, r.elipse(17, 38, 2, 2), PIEL, None)
    return r


def caja_fuerte():
    r = Retrato(32, 48)
    for x in (4, 22):
        v(r, r.caja(x, 42, 6, 4), TINTA, (-1, -1), (1, 1))
    v(r, r.caja(2, 9, 28, 34, 2), METAL, (-3, -3), (1, 1))
    v(r, r.caja(5, 12, 22, 28, 1), TRAJE)
    r.tinta(r.caja(7, 14, 18, 24) & ~r.caja(8, 15, 16, 22), NOCHE)
    v(r, r.elipse(16, 24, 7, 7), LATON)
    r.tinta(r.elipse(16, 24, 5, 5), NEGRO)
    for i in range(8):
        x, y = 16 + round(4 * __import__("math").cos(i * 0.785)), 24 + round(4 * __import__("math").sin(i * 0.785))
        r.tinta(r.caja(x, y, 1, 1), CREMA)
    r.tinta(r.elipse(16, 24, 2, 2), ORO)
    v(r, r.caja(10, 33, 12, 2), LATON, (0, -1), (0, 1))
    for y in (15, 33):
        v(r, r.caja(2, y, 3, 5), METAL, (-1, -1), None)
    for x, y in ((4, 11), (27, 11), (4, 40), (27, 40)):
        r.tinta(r.caja(x, y, 1, 1), NEGRO)
    return r


def coleccionista(f=0):
    """Cuatro fotogramas: sopesa la carta de oro, que brilla, y le reluce el monóculo."""
    r = Retrato(32, 48)
    sube = (0, 1, 2, 1)[f]
    zapatos(r, 8, 17)
    v(r, r.poli((7, 22), (25, 22), (28, 44), (4, 44)), TRAJE)
    r.linea((16, 30), (16, 43), NOCHE, 1)
    v(r, r.poli((12, 21), (20, 21), (16, 31)), PAPEL, (-1, 0), None)
    v(r, r.poli((13, 22), (19, 22), (16, 26)), SANGRE, None, None)
    for y in (33, 37):
        r.tinta(r.caja(13, y, 1, 2) | r.caja(18, y, 1, 2), ORO)
    palido = ("a89a8e", "d8ccc0", "f7ecd2")
    cara(r, 16, 14, 6, 8, palido)
    ojos(r, 16, 13, 3, VINO)
    if f == 3:
        r.tinta(r.caja(12, 13, 3, 1), NEGRO)  # guiña
    aro = r.elipse(19, 13.5, 3, 3)
    r.tinta(aro & ~r.elipse(19, 13.5, 2, 2), ORO)
    if f == 2:
        r.tinta(r.caja(18, 12, 2, 2), "ffffff")
    r.linea((22, 15), (23, 23), ORO, 1)
    r.tinta(r.caja(12, 17, 4, 1) | r.caja(17, 17, 4, 1), NEGRO)
    r.tinta(r.caja(14, 19, 5, 1), VINO)
    v(r, r.poli((10, 8), (9, -3), (23, -3), (22, 8)), TRAJE)
    r.tinta(r.caja(10, 4, 13, 2), ORO)
    v(r, r.elipse(16, 8, 11, 2), TRAJE, (-1, -1), (1, 1))
    v(r, r.capsula((8, 25), (6, 34), 3), TRAJE)
    v(r, r.elipse(6, 37, 2, 2), PAPEL, None)
    v(r, r.capsula((24, 25), (25, 31), 3), TRAJE)
    m = r.poli((21, 23 - sube), (30, 21 - sube), (31, 33 - sube), (23, 35 - sube))  # la carta de oro
    v(r, m, LATON)
    r.tinta(r.poli((26, 25 - sube), (28, 28 - sube), (26.5, 31 - sube), (24.5, 28 - sube)), ROJO)
    v(r, r.elipse(23, 34 - sube, 2, 2), PAPEL, None)
    for x, y in (((30, 18), (20, 20)), ((29, 17), (21, 32)), ((31, 19), (30, 34)), ((20, 21), (31, 31)))[f]:
        r.tinta(r.caja(x, y, 1, 1), "ffffff")
    return r


def clientes():
    guardar(hoja([Image.fromarray(coleccionista(f).a) for f in range(4)], 1), "coleccionista")


# ================================================================ el Dueño
def dueno_cuerpo(f):
    """El jefe final, 48x48. 0-1 andando, 2 riéndose."""
    r = Retrato(48, 48)
    b = 1 if f == 1 else 0
    for x, y in ((11, 42 + b), (28, 43 - b)):
        v(r, r.caja(x, y, 10, 5, 2), TINTA, (-1, -2), (1, 1))
        r.tinta(r.caja(x + 2, y + 1, 3, 1), GRIS)
    v(r, r.poli((13, 24), (35, 24), (43, 30), (44, 41), (38, 45), (10, 45), (4, 41), (5, 30)), TRAJE, (-4, -3), (1, 2))
    v(r, r.poli((17, 23), (31, 23), (28, 44), (20, 44)), PAPEL, (-2, 0), None)
    v(r, r.poli((22, 25), (26, 25), (28, 38), (24, 42), (20, 38)), SANGRE, (-1, 0), (1, 0))
    for s in (((17, 23), (10, 27), (16, 33), (14, 35), (20, 44)), ((31, 23), (38, 27), (32, 33), (34, 35), (28, 44))):
        v(r, r.poli(*s), ("3a2852", "5c4280", "8c68b4"), (-1, -1), (1, 1))
    r.tinta(r.caja(36, 32, 4, 1), CREMA)
    for x, y in ((5, 37 - b), (43, 36 + b)):
        v(r, r.elipse(x, y, 4, 4), PAPEL, (-1, -2), (1, 1))
    y = b
    v(r, r.elipse(24, 18 + y, 13, 11), PIEL, (-3, -3), (1, 1))
    for x in (10, 38):
        v(r, r.elipse(x, 18 + y, 2, 3), PIEL, (-1, -1), None)
    for x in (18, 29):
        v(r, r.poli((x - 5, 14 + y), (x + 5, 13 + y), (x + 4, 18 + y), (x, 19 + y), (x - 4, 18 + y)), TINTA, None, (1, 1))
        if f == 2:
            r.tinta(r.caja(x - 1, 15 + y, 3, 2), ROJO)
        else:
            r.tinta(r.caja(x - 3, 15 + y, 2, 1), "c8c0d4")
    r.tinta(r.caja(22, 14 + y, 4, 1), NEGRO)
    v(r, r.poli((22, 17 + y), (26, 17 + y), (28, 21 + y), (21, 21 + y)), PIEL, (-1, -1), (1, 1))
    ab = 4 if f == 2 else 2
    m = r.poli((15, 22 + y), (31, 22 + y), (29, 23 + ab + y), (18, 23 + ab + y))
    r.tinta(m | r.poli((14, 21 + y), (32, 21 + y), (30, 24 + ab + y), (17, 24 + ab + y)), NEGRO)
    r.tinta(m, "ffffff")
    if f == 2:
        r.tinta(r.caja(18, 25 + y, 11, 1), "3a0a1c")
    for x in range(17, 31, 3):
        r.tinta(r.caja(x, 22 + y, 1, ab + 1) & m, GRIS)
    r.tinta(r.caja(18, 22 + y, 2, 2), ORO)
    v(r, r.capsula((30, 24 + y), (40, 26 + y), 1.5), MADERA, None, None)
    r.tinta(r.caja(40, 25 + y, 2, 3), ROJO if f == 1 else ORO)
    v(r, r.poli((15, 9 + y), (13, -1), (35, -1), (33, 9 + y)), TINTA, (-2, 0), (2, 0))
    r.tinta(r.poli((14, 5 + y), (34, 5 + y), (33, 8 + y), (15, 8 + y)), ROJO)
    v(r, r.elipse(24, 10 + y, 17, 2), TINTA, (-1, -1), (1, 1))
    return r


def dueno_cara():
    """Su cara en 32x32, para cuando habla."""
    r = Retrato(32, 32)
    v(r, r.poli((8, 25), (24, 25), (31, 28), (31, 33), (0, 33), (0, 28)), TRAJE)
    v(r, r.poli((12, 25), (20, 25), (18, 33), (14, 33)), PAPEL, None, None)
    v(r, r.poli((15, 26), (17, 26), (18, 33), (14, 33)), SANGRE, None, None)
    v(r, r.elipse(15.5, 17, 10, 9), PIEL, (-3, -3), (1, 1))
    for x in (4, 27):
        v(r, r.elipse(x, 17, 1, 3), PIEL, None, None)
    for x in (11, 21):
        v(r, r.poli((x - 4, 13), (x + 4, 12), (x + 3, 17), (x, 18), (x - 3, 17)), TINTA, None, (1, 1))
        r.tinta(r.caja(x - 2, 14, 2, 1), "c8c0d4")
    r.tinta(r.caja(14, 13, 4, 1), NEGRO)
    v(r, r.poli((14, 16), (17, 16), (19, 20), (13, 20)), PIEL, (-1, -1), (1, 1))
    m = r.poli((9, 21), (22, 21), (20, 24), (12, 24))
    r.tinta(r.poli((8, 20), (23, 20), (21, 25), (11, 25)), NEGRO)
    r.tinta(m, "ffffff")
    for x in range(11, 22, 3):
        r.tinta(r.caja(x, 21, 1, 4) & m, GRIS)
    r.tinta(r.caja(12, 21, 2, 2), ORO)
    v(r, r.capsula((21, 23), (28, 25), 1.5), MADERA, None, None)
    r.tinta(r.caja(28, 24, 2, 3), ROJO)
    v(r, r.poli((7, 9), (6, -1), (25, -1), (24, 9)), TINTA, (-2, 0), (2, 0))
    r.tinta(r.poli((7, 5), (24, 5), (24, 8), (7, 8)), ROJO)
    v(r, r.elipse(15.5, 9, 14, 2), TINTA, (-1, -1), (1, 1))
    return r


if __name__ == "__main__":
    protagonistas()
    enemigos()
    camareros()
    clientes()
    guardar(hoja([Image.fromarray(dueno_cuerpo(f).a) for f in range(3)], 3), "dueno")
    guardar(Image.fromarray(dueno_cara().a), "dueno_retrato")
