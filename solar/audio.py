"""Generic soundtrack: ambient pad + pulse + SFX at section starts + CTA chimes + ducking.
python audio.py MODE   (reads tl/MODE.json, ../output/long/MODE/narration.mp3 -> MODE_mix.wav)"""
import json, subprocess, sys, wave, numpy as np
mode = sys.argv[1]; SR = 44100; short = mode.startswith('short')
tl = json.load(open(f'tl/{mode}.json')); S = tl['sections']; SI = {s['id']: s for s in S}
DUR = S[-1]['end'] + (1.4 if short else 8); N = int(DUR * SR); t = np.arange(N) / SR; rng = np.random.default_rng(11)
def hz(n): return 440 * 2 ** ((n - 69) / 12)
def add(b, x, at):
    i = int(at * SR)
    if i < 0: x = x[-i:]; i = 0
    if i >= len(b): return
    j = min(len(b), i + len(x)); b[i:j] += x[:j - i]
def lpf(x, c):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); X /= np.sqrt(1 + (f / c) ** 4); return np.fft.irfft(X, len(x))
ch = [[45, 52, 57, 60, 64, 71], [41, 48, 53, 57, 64, 69], [48, 55, 60, 64, 67, 74], [43, 50, 55, 59, 62, 69]]
L = 6.0 if not short else 4.0
mus = np.zeros(N)
for k in range(int(DUR / L) + 1):
    m = int((L + 1.5) * SR); tt = np.arange(m) / SR
    x = sum(np.sin(2 * np.pi * hz(n) * tt + rng.random() * 6) + .45 * np.sin(2 * np.pi * hz(n) * 1.004 * tt) for n in ch[k % 4])
    add(mus, x * np.minimum(1, tt / 1.2) * np.minimum(1, (L + 1.5 - tt) / 1.5) * .03, k * L)
mus = lpf(mus, 1500)
mus += (np.sin(2 * np.pi * hz(33) * t) * (.6 + .4 * np.sin(2 * np.pi * t / 12))) * .05
bells = np.zeros(N); pent = [69, 72, 74, 76, 79, 81, 84]
for at in np.arange(2, DUR - 2, 1.3 if short else 1.8):
    if rng.random() < .5:
        f = hz(pent[rng.integers(7)]); m = int(2.2 * SR); tt = np.arange(m) / SR
        add(bells, (np.sin(2 * np.pi * f * tt) + .3 * np.sin(2 * np.pi * f * 2.76 * tt)) * np.exp(-tt * 2.4) * .018, at)
mus += bells
# soft pulse (8ths) for energy
b = .5
for i in range(int(DUR / (b / 2))):
    at = i * b / 2
    if at < (2.5 if short else 14): continue
    k = int(at / L) % 4; n = ch[k][1 + i % 4] + 12; m = int(.14 * SR); tt = np.arange(m) / SR
    add(mus, np.sin(2 * np.pi * hz(n) * tt) * np.exp(-tt * 20) * (.035 if short else .022), at)
sfx = np.zeros(N)
def sweep(at, d, f0, f1, g):
    m = int(d * SR); x = rng.standard_normal(m); y = np.zeros(m); seg = max(1, m // 20)
    for s in range(20):
        c = f0 + (f1 - f0) * s / 19; xs = x[s * seg:(s + 1) * seg]
        if len(xs) == 0: break
        Xs = np.fft.rfft(xs); fs = np.fft.rfftfreq(len(xs), 1 / SR); Xs /= np.sqrt(1 + (fs / c) ** 4); y[s * seg:s * seg + len(xs)] = np.fft.irfft(Xs, len(xs))
    add(sfx, y * np.sin(np.linspace(0, np.pi, m)) ** 2 * g, at)
def impact(at, g=.7):
    m = int(2.4 * SR); tt = np.arange(m) / SR
    add(sfx, np.sin(2 * np.pi * np.cumsum(28 + 80 * np.exp(-tt * 5)) / SR) * np.exp(-tt * 1.9) * g, at); sweep(at, .5, 6000, 300, .2)
def chime(at, g=.11):
    for i, n in enumerate([76, 81, 88]):
        m = int(1.4 * SR); tt = np.arange(m) / SR; add(sfx, np.sin(2 * np.pi * hz(n) * tt) * np.exp(-tt * 3) * g, at + i * .09)
def click(at):
    m = int(.05 * SR); tt = np.arange(m) / SR; add(sfx, np.sin(2 * np.pi * 1900 * tt) * np.exp(-tt * 100) * .22, at)
impact(.02, .85)
for s in S[1:]: sweep(s['start'] - .9, 1.2, 300, 6000, .16)
if short:
    mid = SI['main']['start'] + (SI['main']['end'] - SI['main']['start']) * .45; ctas = [(mid, 3.6), (SI['end']['start'] + .2, DUR - SI['end']['start'] - .2)]
else:
    for sid in ('parker', 'sun', 'edge'): impact(SI[sid]['start'], .5)
    ctas = [(SI['earth']['start'] + 2, 6.5), (SI['sun']['start'] - .2, 6.2), (S[-1]['end'] + .4, 6)]
for a, Lc in ctas:
    chime(a + .1); click(a + Lc * .35); click(a + Lc * .5); click(a + Lc * .65)
v = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', f'../output/long/{mode}/narration.mp3', '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True).stdout
voice = np.frombuffer(v, np.float32).astype(float); voice = np.pad(voice, (0, max(0, N - len(voice))))[:N]
env = np.sqrt(np.convolve(voice ** 2, np.ones(2205) / 2205, 'same')); duck = 1 - .5 * np.clip(env / (env.max() * .25 + 1e-9), 0, 1)
duck = np.convolve(duck, np.ones(4410) / 4410, 'same')
mix = (mus * duck + sfx) * np.clip(t / 1.5, 0, 1) * np.clip((DUR - t) / 2.5, 0, 1) + voice * 1.1
mix = np.tanh(mix * 1.15) / np.tanh(1.15); st = np.stack([mix, np.roll(mix, 260) * .97], 1); st /= np.abs(st).max() / .95
with wave.open(f'{mode}_mix.wav', 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st * 32767).astype('<i2').tobytes())
print('ok', mode, round(DUR, 2))
