# Base originale costruita da zero: 120 battiti, 15 secondi, colpi sui cambi di scena.
import array, math, random, wave
SR, TOT = 44100, 15.0
N = int(SR * TOT); a = [0.0] * N; random.seed(3)
def agg(t, d, f):
    s = int(t * SR)
    for j in range(max(0, -s), min(int(d * SR), N - s)): a[s + j] += f(j / SR)
sin, exp, pi = math.sin, math.exp, math.pi
R = lambda: random.random() * 2 - 1
CAMBI = [0, 2, 5.5, 9, 12.5]
BASSO = [55.0, 55.0, 65.41, 49.0]
for b in range(30):
    t = b * .5; m = (b // 4) % 4
    if b < 28:
        agg(t, .3, lambda x: .85 * exp(-x * 12) * sin(2 * pi * (46 * x + 10 * (1 - exp(-x * 30)))))
        if b % 2: agg(t, .18, lambda x: .3 * exp(-x * 24) * R())
        for k in range(4): agg(t + k * .125, .04, lambda x, k=k: (.1 if k == 2 else .045) * exp(-x * 95) * R())
        f = BASSO[m]
        for o, g in ((0, 1), (.1875, .6), (.375, .85)):
            agg(t + o, .16, lambda x, g=g: .3 * g * min(1, x * 200) * exp(-x * 9) * (1 if sin(2 * pi * f * x) > 0 else -1) * .6 + .2 * g * exp(-x * 8) * sin(2 * pi * f * x))
        if b >= 4:
            h = [440, 523.25, 659.25, 783.99][(b * 3) % 4] * (1 if m < 2 else 1.189 if m == 2 else .891)
            agg(t + .25, .2, lambda x: .1 * exp(-x * 16) * (sin(2 * pi * h * x) + .5 * sin(4 * pi * h * x)))
for c in CAMBI:
    agg(c, .9, lambda x: .5 * exp(-x * 5) * sin(2 * pi * (38 * x + 14 * (1 - exp(-x * 12)))) + .22 * exp(-x * 7) * R())
    if c: agg(c - .45, .45, lambda x: .16 * (x / .45) ** 2 * R())
pk = max(map(abs, a))
out = array.array('h')
for j, v in enumerate(a):
    t = j / SR; g = min(1, t / .01) * min(1, (TOT - t) / .5); s = int(32767 * .74 * math.tanh(v / pk * 1.7) * g)
    out.append(s); out.append(s)
with wave.open('musica.wav', 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(out.tobytes())
