"""La música del tráiler: 37 compases a 144 pulsos por minuto (un pulso son 25 fotogramas a 60).

Sintetizada como la del juego (generar_sonidos.py), pero en estéreo y con principio y final: sigue el
guion de montar_trailer.py. La melodía es la del Dueño.

Uso:  python tools/musica_trailer.py salida.wav
"""
import sys
import wave

import numpy as np
from scipy.signal import butter, sosfilt

FS = 44100
PULSO = 60 / 144
COMPASES = 37
azar = np.random.default_rng(1240)
N = int(FS * PULSO * 4 * COMPASES) + FS * 2


def tiempo(d):
    return np.arange(int(FS * d)) / FS


def fase(f, d):
    f = np.full(int(FS * d), float(f)) if np.isscalar(f) else f
    return np.cumsum(f) / FS


def cuad(f, d, w=0.5):
    return np.where(fase(f, d) % 1 < w, 1.0, -1.0)


def sierra(f, d):
    return (fase(f, d) % 1) * 2 - 1


def tri(f, d):
    return 4 * np.abs(fase(f, d) % 1 - 0.5) - 1


def seno(f, d):
    return np.sin(2 * np.pi * fase(f, d))


def ruido(d):
    return azar.uniform(-1, 1, int(FS * d))


def cae(d, v):
    return np.exp(-tiempo(d) * v)


def filtro(x, f, tipo="low", orden=2):
    return sosfilt(butter(orden, f, tipo, fs=FS, output="sos"), x)


def borde(x, ms=4):
    n = min(int(FS * ms / 1000), len(x) // 2)
    x = x.copy()
    x[:n] *= np.linspace(0, 1, n)
    x[-n:] *= np.linspace(1, 0, n)
    return x


def hz(s):
    return 220 * 2 ** (s / 12)


class Mesa:
    def __init__(self):
        self.pistas = {}

    def pon(self, pista, pulso, x, vol=1.0, pan=0.0):
        p = self.pistas.setdefault(pista, np.zeros((N, 2)))
        i = int(round(pulso * PULSO * FS))
        x = x[: max(N - i, 0)]
        p[i:i + len(x), 0] += x * vol * min(1, 1 - pan)
        p[i:i + len(x), 1] += x * vol * min(1, 1 + pan)


M = Mesa()
BOMBOS = []


# ---------------------------------------------------------------- batería
def bombo(b, v=1.0):
    d = 0.32
    f = 42 + 150 * np.exp(-tiempo(d) * 38)
    x = np.tanh(seno(f, d) * cae(d, 9) * 2.6)
    x[:200] += ruido(200 / FS)[:200] * 0.3 * np.linspace(1, 0, 200)
    M.pon("golpes", b, borde(x, 2), 0.62 * v)
    BOMBOS.append((b, v))


def caja(b, v=1.0):
    d = 0.24
    x = filtro(ruido(d), 900, "high") * cae(d, 19) + 0.6 * tri(190 + 90 * np.exp(-tiempo(d) * 40), d) * cae(d, 26)
    M.pon("golpes", b, borde(np.tanh(x * 1.5), 1), 0.34 * v)


def palma(b, v=1.0):
    d = 0.2
    x = np.zeros(int(FS * d))
    for r in (0, 0.011, 0.021):
        i = int(FS * r)
        x[i:] += (filtro(ruido(d), [900, 4200], "band") * cae(d, 30))[: len(x) - i]
    M.pon("golpes", b, borde(x, 1), 0.33 * v, 0.1)


def plato(b, v=1.0, abierto=False, pan=0.25):
    d = 0.16 if abierto else 0.045
    M.pon("golpes", b, borde(filtro(ruido(d), 7500, "high") * cae(d, 20 if abierto else 75), 1), 0.17 * v, pan)


def crash(b, v=1.0):
    d = 2.2
    x = filtro(ruido(d), 3800, "high") * cae(d, 2.4)
    M.pon("golpes", b, borde(x), 0.2 * v, -0.2)
    M.pon("golpes", b, borde(filtro(ruido(d), 4600, "high") * cae(d, 2.1)), 0.16 * v, 0.3)


def tom(b, f, v=1.0, pan=0):
    d = 0.3
    M.pon("golpes", b, borde(np.tanh(seno(f * (0.55 + 0.45 * np.exp(-tiempo(d) * 16)), d) * cae(d, 9) * 2), 2), 0.4 * v, pan)


def golpazo(b, v=1.0):
    d = 1.9
    x = np.tanh(seno(30 + 90 * np.exp(-tiempo(d) * 9), d) * cae(d, 2.4) * 3) + filtro(ruido(d), 500) * cae(d, 6) * 1.6
    M.pon("golpes", b, borde(x, 2), 0.36 * v)


def sube(b0, pulsos, v=1.0):
    d = pulsos * PULSO
    k = tiempo(d) / d
    x = np.zeros(len(k))
    r = ruido(d)
    trozo = 2048
    for i in range(0, len(k), trozo):
        c = 300 * (30 ** k[i])
        x[i:i + trozo] = filtro(r[max(i - 2048, 0):i + trozo], [c, min(c * 2.2, 18000)], "band")[-len(r[i:i + trozo]):]
    x = x * k ** 2 * 2.4 + 0.25 * sierra(110 * 2 ** (k * 2), d) * k ** 2 * 0.5
    M.pon("aire", b0, borde(x), 0.32 * v)


def redoble(b0, pulsos, v=1.0):
    n = int(pulsos * 4)
    for i in range(n):
        caja(b0 + i / 4, v * (0.25 + 0.75 * i / n))


# ---------------------------------------------------------------- notas
def bajo(b, s, largo, v=1.0, corte=900):
    d = largo * PULSO
    f = hz(s - 24)
    x = 0.6 * sierra(f, d) + 0.5 * cuad(f, d, 0.4) + 0.5 * seno(f / 1, d)
    M.pon("bajo", b, borde(np.tanh(filtro(x, corte) * 1.6) * cae(d, 3)), 0.3 * v)


def lead(b, s, largo, v=1.0, pan=0.0):
    d = largo * PULSO
    vib = 1 + 0.006 * np.sin(2 * np.pi * 5.6 * tiempo(d)) * np.clip(tiempo(d) * 5 - 0.6, 0, 1)
    x = np.zeros(int(FS * d))
    for det in (0.996, 1.004):
        x += cuad(hz(s) * det * vib, d, 0.28) * 0.5
    x += 0.5 * sierra(hz(s) * vib, d)
    x = filtro(x, 5200) * np.exp(-tiempo(d) * 0.9)
    M.pon("lead", b, borde(x, 6), 0.13 * v, pan)


def pulsada(b, s, v=1.0, pan=0.0, vel=9, onda=cuad):
    d = 0.42
    M.pon("arpa", b, borde(filtro(onda(hz(s), d), 6000) * cae(d, vel)), 0.1 * v, pan)


def cajita(b, s, v=1.0, pan=0.0):
    d = 1.6
    x = seno(hz(s + 12), d) * cae(d, 3.2) + 0.4 * seno(hz(s + 12) * 3.01, d) * cae(d, 7) + 0.15 * seno(hz(s + 12) * 6.2, d) * cae(d, 16)
    M.pon("cajita", b, borde(x, 2), 0.16 * v, pan)


def metales(b, acorde, largo=0.35, v=1.0):
    """El golpe de orquesta de casino."""
    d = largo * PULSO + 0.05
    for i, s in enumerate(acorde):
        x = sierra(hz(s) * 1.003, d) + sierra(hz(s) * 0.997, d)
        brillo = 900 + 4200 * np.exp(-tiempo(d) * 7).mean()
        M.pon("metal", b, borde(filtro(x, brillo) * cae(d, 4), 5), 0.055 * v, (-0.5, 0.5, -0.2, 0.3, 0)[i % 5])


def colchon(b, acorde, pulsos, v=1.0, corte=1400):
    d = pulsos * PULSO
    env = np.clip(tiempo(d) * 3, 0, 1)
    for i, s in enumerate(acorde):
        x = sierra(hz(s) * 1.004, d) + sierra(hz(s) * 0.996, d)
        M.pon("aire", b, borde(filtro(x, corte) * env, 60), 0.03 * v, (-0.6, 0.6, -0.3, 0.3)[i % 4])


AC = {"Am": [0, 3, 7, 12], "F": [-4, 0, 3, 8], "Dm": [5, 8, 12, 17], "E7": [-5, -1, 2, 7], "G": [-2, 2, 5, 10],
      "C": [3, 7, 10, 15]}
RAIZ = {"Am": 0, "F": -4, "Dm": 5, "E7": -5, "G": -2, "C": 3}
# La melodía del Dueño (la de musica_dueno), por frases de ocho pulsos
TEMA = [[(0, 12, 1.5), (1.5, 15, .5), (2, 19, 2), (4, 17, 1.5), (5.5, 15, .5), (6, 12, 2)],
        [(0, 15, 1.5), (1.5, 19, .5), (2, 24, 2), (4, 22, 1), (5, 19, 1), (6, 15, 2)],
        [(0, 17, 1.5), (1.5, 20, .5), (2, 24, 2), (4, 22, 1), (5, 20, 1), (6, 17, 2)],
        [(0, 16, 1.5), (1.5, 19, .5), (2, 23, 2), (4, 26, 1), (5, 23, 1), (6, 19, 2)]]
TEMA_AC = ["Am", "F", "Dm", "E7"]


def ritmo(c, nivel=1, sin_bombo=False):
    b = c * 4
    for i in range(4):
        if not sin_bombo:
            bombo(b + i, 1)
        plato(b + i + 0.5, 1.1, True)
    for i in (1, 3):
        caja(b + i, 1)
        palma(b + i, 0.8)
    for i in range(16):
        plato(b + i / 4, 0.9 if i % 2 else 0.5, pan=0.3 if i % 4 else -0.3)
    if nivel > 1:
        for i in (1.75, 3.75):
            bombo(b + i, 0.6)


def bajada(c, ac, v=1.0):
    r = RAIZ[ac]
    for i in range(16):
        if i % 4 or True:
            bajo(c * 4 + i / 4, r + (12 if i % 4 == 2 else 0), 0.24, v * (1 if i % 2 == 0 else 0.7), 1300)


def arpegio(c, ac, v=1.0, oct=12):
    a = AC[ac]
    for i in range(16):
        pulsada(c * 4 + i / 4, a[(i * 3) % 4] + oct + (12 if i % 8 > 5 else 0), v, 0.55 if i % 2 else -0.55)


# ================================================================ el guion
# 0-1 · de noche, delante del casino
for b in (0, 2, 4):
    bombo(b, 0.8)
    bombo(b + 0.35, 0.45)
colchon(0, [-12, 0, 7], 7, 1.6, 700)
for b, s in ((0, 12), (0.75, 15), (1, 19), (2, 17), (2.75, 15), (3, 12), (4, 15), (4.75, 19), (5, 24), (6, 23)):
    cajita(b, s, 1.1, 0.2 if int(b * 4) % 2 else -0.2)
sube(3, 4.0, 1.1)
golpazo(4, 0.7)
crash(4, 0.5)
# 2-5 · arranca: el tema entero
golpazo(8, 1)
for i in range(4):
    c = 2 + i
    ac = ("Am", "F", "Dm", "E7")[i]
    ritmo(c, 1 + (i > 1))
    bajada(c, ac)
    arpegio(c, ac, 0.8)
    metales(c * 4, AC[ac] + [AC[ac][0] + 12], 0.7, 1.5)
    metales(c * 4 + 2.5, AC[ac], 0.3, 1.0)
for f in (0, 1):
    for b, s, d in TEMA[f if f == 0 else 3]:
        lead(8 + f * 8 + b, s, d)
crash(8)
crash(16)
# 6 · se para para que se vea el orden de las cartas
for i, b in enumerate((24, 25, 26, 27)):
    bombo(b, 0.9)
    palma(b + 0.5, 0.5)
for i in range(16):
    pulsada(24 + i / 4, (0, 3, 7, 12, 15, 19, 24, 27)[i // 2], 1.0 + i / 16, 0.4 if i % 2 else -0.4)
golpazo(26.16, 0.6)
sube(24, 4, 1)
redoble(27, 1, 0.9)
# 7-8 · la mano gorda
golpazo(28, 1.1)
crash(28, 1.2)
for i, ac in enumerate(("Am", "E7")):
    ritmo(7 + i, 2)
    bajada(7 + i, ac)
    arpegio(7 + i, ac, 1)
    metales((7 + i) * 4, AC[ac] + [AC[ac][0] + 12], 0.9, 1.7)
for b, s, d in TEMA[1]:
    lead(28 + b, s, d, 1.0)
redoble(34, 2, 0.8)
# 9-10 · la casa hace trampas: de puntillas
golpazo(36, 0.8)
for c in (9, 10):
    for i, s in enumerate((0, 1, 3, 1, 0, -2, -1, 0) if c == 9 else (0, 1, 3, 4, 5, 6, 7, 8)):
        bajo(c * 4 + i / 2, s, 0.22, 1.15, 700)
        pulsada(c * 4 + i / 2, s + 12, 0.7, 0.3, 16, tri)
    for b in (1, 3):
        palma(c * 4 + b, 0.55)
    for i in range(8):
        plato(c * 4 + i / 2 + 0.33, 0.6)
sube(42, 2, 1)
# 11 · ¡trampa!
golpazo(44, 1.3)
crash(44, 1.2)
metales(44, AC["Am"] + [12, 19], 1.6, 2)
for b, f, p in ((46, 180, -.4), (46.5, 150, -.1), (47, 120, .2), (47.5, 95, .4), (47.75, 95, .4)):
    tom(b, f, 1, p)
# 12-16 · los encuentros: orquesta de casino con contratiempo
crash(48)
for i, ac in enumerate(("Am", "Dm", "G", "C", "E7")):
    c = 12 + i
    b = c * 4
    for k in (0, 1.66, 2, 3.66):
        bombo(b + k, 0.95)
    for k in (1, 3):
        caja(b + k, 0.9)
        palma(b + k, 0.8)
    for k in range(4):
        plato(b + k, 0.9)
        plato(b + k + 0.66, 1.1, True)
    r = RAIZ[ac]
    for k, s in ((0, 0), (0.66, 7), (1, 10), (1.66, 12), (2, 10), (2.66, 7), (3, 4 if ac == "E7" else 3), (3.66, 2)):
        bajo(b + k, r + s - (12 if r + s > 9 else 0), 0.3, 1.1, 1100)
    metales(b, AC[ac] + [AC[ac][1] + 12], 0.4, 1.7)
    metales(b + 1.66, AC[ac] + [AC[ac][2] + 12], 0.25, 1.5)
    metales(b + 2.66, AC[ac] + [AC[ac][1] + 12], 0.25, 1.3)
for b, s, d in ((48, 12, .6), (48.66, 15, .3), (49, 19, .6), (49.66, 24, 1.2), (52, 20, .6), (52.66, 17, .3), (53, 20, .6),
                (53.66, 24, 1.2), (56, 22, .6), (56.66, 19, .3), (57, 22, .6), (57.66, 26, 1.2), (60, 27, .6), (60.66, 24, .3),
                (61, 22, .6), (61.66, 19, 1.2), (64, 16, .6), (64.66, 19, .3), (65, 23, .6), (65.66, 28, 2)):
    lead(b, s, d, 0.95)
# 17 · el ascensor
colchon(68, [-12, -5, 0, 7], 4, 1.8, 1000)
for i in range(8):
    bombo(68 + i / 2, 0.5 + i * 0.05)
sube(68, 4, 1.4)
redoble(70, 2, 0.9)
# 18-20 · los rivales: golpe y silencio
for i, ac in enumerate(("Am", "F", "E7")):
    b = (18 + i) * 4
    golpazo(b, 1.0)
    crash(b, 0.9)
    metales(b, AC[ac] + [AC[ac][0] - 12, AC[ac][0] + 12], 0.9, 2)
    golpazo(b + 1, 1.2)
    metales(b + 1, [x + 12 for x in AC[ac]] + AC[ac], 1.2, 2)
    for k, f in ((2, 170), (2.5, 140), (2.75, 140), (3, 110), (3.5, 90), (3.75, 90)):
        tom(b + k, f, 1, (f - 130) / 100)
    colchon(b, AC[ac], 4, 1.2)
redoble(82, 2, 1)
sube(80, 4, 1.2)
# 21-29 · a por todos
crash(84, 1.3)
golpazo(84, 1.2)
for i, ac in enumerate(("Am", "F", "Dm", "E7", "Am", "F", "G", "Dm", "E7")):
    c = 21 + i
    ritmo(c, 2)
    bajada(c, ac, 1.05)
    arpegio(c, ac, 1.15, 12 if i < 4 else 24)
    metales(c * 4, AC[ac] + [AC[ac][0] + 12], 0.6, 1.6)
    metales(c * 4 + 1.5, AC[ac], 0.3, 1.2)
    metales(c * 4 + 3, AC[ac], 0.3, 1.2)
    if i in (4, 8):
        crash(c * 4, 1.1)
for f, frase in enumerate((TEMA[0], TEMA[3], TEMA[1], TEMA[2])):
    for b, s, d in frase:
        lead(84 + f * 8 + b, s, d, 1.0, -0.15)
        lead(84 + f * 8 + b, s + 12, d, 0.45, 0.25)
for b, s, d in ((116, 28, 1), (117, 26, 1), (118, 23, 1), (119, 20, 1)):
    lead(b, s, d, 1.1)
redoble(118, 2, 0.9)
# 30-32 · la última apuesta: solo el corazón
golpazo(120, 1.0)
for k in range(6):
    b = 120 + k * 2 - (0 if k < 4 else 0)
    bombo(b, 0.9)
    bombo(b + 0.4, 0.5)
for k in range(24):
    plato(120 + k / 2, 0.55, pan=0.5 if k % 2 else -0.5)
colchon(120, [-24, -12, -5], 12, 1.6, 420)
for b, s in ((121, 12), (123, 11), (125, 12), (127, 8), (129, 7), (130, 11)):
    cajita(b, s, 0.8)
sube(128, 4, 1.5)
# 33-36 · el título
golpazo(132, 1.5)
crash(132, 1.4)
metales(132, [-12, 0, 7, 12, 15, 19, 24], 2.6, 2.4)
colchon(132, [-12, 0, 3, 7, 12], 14, 2, 1800)
for b, s, d in ((132, 12, 1.5), (133.5, 15, .5), (134, 19, 2), (136, 17, 1.5), (137.5, 15, .5), (138, 12, 2)):
    lead(b, s, d, 1.05)
    lead(b, s + 12, d, 0.4, 0.3)
for c in (33, 34):
    ritmo(c, 1)
    bajada(c, "Am" if c == 33 else "F", 0.95)
    arpegio(c, "Am" if c == 33 else "F", 0.9)
golpazo(140, 1.2)
crash(140, 1.1)
metales(140, [-12, 0, 7, 12, 15, 19], 2.4, 2)
for i, s in enumerate((12, 15, 19, 24, 27, 31, 36)):
    cajita(140 + i * 0.5, s, 1, 0.3 if i % 2 else -0.3)

# ================================================================ la mezcla
hunde = np.ones(N)
for b, v in BOMBOS:
    i = int(b * PULSO * FS)
    n = int(FS * 0.17)
    hunde[i:i + n] = np.minimum(hunde[i:i + n], 1 - 0.6 * v * (1 - np.linspace(0, 1, n) ** 1.5)[: len(hunde[i:i + n])])
total = np.zeros((N, 2))
NIVEL = {"golpes": 0.55, "lead": 1.45, "metal": 1.6, "arpa": 1.7, "cajita": 1.4, "bajo": 0.85}
for nombre, x in M.pistas.items():
    x = x * NIVEL.get(nombre, 1.0)
    if nombre != "golpes":
        x = x * hunde[:, None]
    if nombre in ("lead", "cajita", "arpa"):  # eco a corchea con puntillo, cruzado
        d = int(PULSO * 0.75 * FS)
        for k, g in ((1, 0.3), (2, 0.15)):
            y = np.zeros_like(x)
            y[d * k:] = x[: N - d * k, ::-1] * g
            x = x + y
    if nombre != "bajo":  # sala
        cola = ruido(0.9) * cae(0.9, 6.5)
        n = 1 << int(np.ceil(np.log2(N + len(cola))))
        F = np.fft.rfft(cola, n)
        for ch in (0, 1):
            sala = np.fft.irfft(np.fft.rfft(filtro(x[:, ch], 400, "high"), n) * F, n)[:N]
            x[:, ch] = x[:, ch] + sala * (0.02 if nombre != "golpes" else 0.008)
    total += x
total = filtro(total.T, 28, "high").T
# Los sitios callados, callados: así los golpes pegan
curva = np.ones(N)
for c0, c1, g in ((0, 1.9, 0.62), (9, 11, 0.72), (17, 17.6, 0.7), (30, 32.4, 0.5)):
    curva[int(c0 * 4 * PULSO * FS):int(c1 * 4 * PULSO * FS)] = g
k = int(FS * 0.02)
curva = np.convolve(curva, np.ones(k) / k, "same")
total *= curva[:, None]
total = np.tanh(total / np.percentile(np.abs(total), 99.7) * 0.95)
total /= np.abs(total).max() / 0.95
with wave.open(sys.argv[1], "wb") as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(FS)
    w.writeframes((total * 32767).astype("<i2").tobytes())
