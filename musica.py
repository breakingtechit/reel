# Basi originali costruite da zero, una per formato, con i colpi sui cambi di scena.
# python3 musica.py [numeri|vero|classifica] [variante 0-2]: la variante cambia la tonalita'.
import array, math, random, sys, wave
FORMATO = sys.argv[1] if len(sys.argv) > 1 else "numeri"
TONO = 2 ** ([0, 3, -2][int(sys.argv[2]) % 3 if len(sys.argv) > 2 else 0] / 12)
SR, TOT = 44100, {"numeri": 15.0, "vero": 19.8, "classifica": 46 * 60 / 128}[FORMATO]
N = int(SR * TOT); a = [0.0] * N; random.seed(3)
def agg(t, d, f):
    s = int(t * SR)
    for j in range(max(0, -s), min(int(d * SR), N - s)): a[s + j] += f(j / SR)
sin, exp, pi = math.sin, math.exp, math.pi
R = lambda: random.random() * 2 - 1
def numeri():
    CAMBI = [0, 2, 5.5, 9, 12.5]
    BASSO = [55.0, 55.0, 65.41, 49.0]
    for b in range(30):
        t = b * .5; m = (b // 4) % 4
        if b < 28:
            agg(t, .3, lambda x: .85 * exp(-x * 12) * sin(2 * pi * (46 * x + 10 * (1 - exp(-x * 30)))))
            if b % 2: agg(t, .18, lambda x: .3 * exp(-x * 24) * R())
            for k in range(4): agg(t + k * .125, .04, lambda x, k=k: (.1 if k == 2 else .045) * exp(-x * 95) * R())
            f = BASSO[m] * TONO
            for o, g in ((0, 1), (.1875, .6), (.375, .85)):
                agg(t + o, .16, lambda x, g=g: .3 * g * min(1, x * 200) * exp(-x * 9) * (1 if sin(2 * pi * f * x) > 0 else -1) * .6 + .2 * g * exp(-x * 8) * sin(2 * pi * f * x))
            if b >= 4:
                h = [440, 523.25, 659.25, 783.99][(b * 3) % 4] * (1 if m < 2 else 1.189 if m == 2 else .891) * TONO
                agg(t + .25, .2, lambda x: .1 * exp(-x * 16) * (sin(2 * pi * h * x) + .5 * sin(4 * pi * h * x)))
    for c in CAMBI:
        agg(c, .9, lambda x: .5 * exp(-x * 5) * sin(2 * pi * (38 * x + 14 * (1 - exp(-x * 12)))) + .22 * exp(-x * 7) * R())
        if c: agg(c - .45, .45, lambda x: .16 * (x / .45) ** 2 * R())

NOTA = lambda n: 440 * 2 ** ((n - 69) / 12) * TONO  # numero MIDI
def cassa(t, g=.85): agg(t, .3, lambda x: g * exp(-x * 12) * sin(2 * pi * (46 * x + 10 * (1 - exp(-x * 30)))))
def botto(t): agg(t, .9, lambda x: .5 * exp(-x * 5) * sin(2 * pi * (38 * x + 14 * (1 - exp(-x * 12)))) + .2 * exp(-x * 7) * R())

def vero():  # quiz: orologio, pizzicato sospeso, campanello sulla risposta
    B = .6
    def pizz(t, n, g=.3):
        f = NOTA(n); agg(t, .4, lambda x: g * exp(-x * 11) * (sin(2 * pi * f * x) + .45 * sin(4 * pi * f * x) + .2 * sin(6 * pi * f * x)))
    def tic(t, f, g): agg(t, .05, lambda x: g * exp(-x * 90) * sin(2 * pi * f * x))
    def bene(t):
        botto(t)
        for k, n in enumerate((72, 76, 79, 84)):
            f = NOTA(n); agg(t + k * .07, 1.0, lambda x: .17 * exp(-x * 4) * (sin(2 * pi * f * x) + .3 * sin(6 * pi * f * x)))
    for k in range(4):
        cassa(k * B); pizz(k * B, 45 if k % 2 == 0 else 51); pizz(k * B + B / 2, 57 if k % 2 == 0 else 63)
    for z in range(3):
        i = (4 + 8 * z) * B; botto(i)
        for k in range(6):
            t = i + k * B
            tic(t, 2100, .32); tic(t + B / 2, 1500, .22)
            for h, n in enumerate(((45, 52, 57, 60), (45, 52, 56, 59))[k % 2]): pizz(t + h * B / 4, n + z, .24)
            if k >= 3:  # tre, due, uno
                f = NOTA(69 + z); agg(t, .22, lambda x: .24 * exp(-x * 9) * (1 if sin(2 * pi * f * x) > 0 else -1) * .5)
                for q in range(4): agg(t + q * B / 4, .06, lambda x, q=q: (.04 + .03 * (k - 3)) * exp(-x * 60) * R())
        bene(i + 6 * B)
    t = 28 * B; bene(t)
    for k in range(4):
        cassa(t + k * B)
        for n in ((48, 64, 67), (53, 65, 69), (55, 67, 71), (48, 64, 72))[k]: pizz(t + k * B, n, .22); pizz(t + k * B + B / 2, n, .14)

def classifica():  # house a 128, sale di un tono a ogni posto
    Q = 60 / 128; CAMBI = [0, 4, 10, 16, 22, 28, 36]; SALE = [0, 0, 1, 2, 3, 5, 5]
    for b in range(45):
        t = b * Q; s = max(i for i, c in enumerate(CAMBI) if c <= b); k = SALE[s]
        if b not in (26, 27): cassa(t)
        if b % 2: agg(t, .16, lambda x: .26 * exp(-x * 26) * R())
        agg(t + Q / 2, .09, lambda x: .13 * exp(-x * 38) * R())
        g = NOTA(33 + k + (0, 0, 3, -2)[b % 4])
        for o in (Q / 4, Q / 2, 3 * Q / 4): agg(t + o, .12, lambda x: .34 * min(1, x * 300) * exp(-x * 10) * (sin(2 * pi * g * x) + .5 * sin(4 * pi * g * x)))
        for o in ((0, .75) if b % 2 == 0 else (.5,)):
            for n in (57, 60, 64, 67):
                f = NOTA(n + k); agg(t + o * Q, .2, lambda x: .055 * exp(-x * 13) * (2 * ((f * x) % 1) - 1))
    for c in CAMBI: botto(c * Q)
    agg(26 * Q, 2 * Q, lambda x: .3 * (x / (2 * Q)) ** 2 * R())  # rullata prima del primo posto
    for r in range(16): agg((26 + r / 8) * Q, .06, lambda x: (.08 + .015 * r) * exp(-x * 40) * R())
    for h, n in enumerate((69, 72, 76, 81)):
        f = NOTA(n + 5); agg(28 * Q + h * Q / 4, .9, lambda x: .13 * exp(-x * 4) * sin(2 * pi * f * x))

{"numeri": numeri, "vero": vero, "classifica": classifica}[FORMATO]()
pk = max(map(abs, a))
out = array.array('h')
for j, v in enumerate(a):
    t = j / SR; g = min(1, t / .01) * min(1, (TOT - t) / .5); s = int(32767 * .74 * math.tanh(v / pk * 1.7) * g)
    out.append(s); out.append(s)
with wave.open('musica.wav', 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(out.tobytes())
