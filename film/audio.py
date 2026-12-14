"""Ambient kosmik musiqa + SFX + diktor ovozi miksi.  python audio.py timeline.json narration.mp3 out.wav"""
import json, subprocess, sys, numpy as np
SR = 44100
tl = json.load(open(sys.argv[1])); secs = tl["sections"]
LAST_END = secs[-1]["end"]; DUR = LAST_END + 7.5; N = int(DUR * SR)
rng = np.random.default_rng(3)
t = np.arange(N) / SR

def lpf(x, cut):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); X /= np.sqrt(1 + (f / cut) ** 4); return np.fft.irfft(X, len(x))
def hz(n): return 440 * 2 ** ((n - 69) / 12)
def add(buf, x, at):
    i = int(at * SR)
    if i >= len(buf): return
    j = min(len(buf), i + len(x)); buf[i:j] += x[:j - i]

# ---- pads: Am9 - Fmaj7 - Cmaj7 - G6, 8 s each, crossfaded
chords = [[57, 64, 67, 71, 76], [53, 60, 64, 69, 72], [48, 55, 59, 64, 67], [55, 59, 62, 64, 71]]
pad = np.zeros(N); L = 8.0; fade = 2.5
k = 0; st = 0.0
while st < DUR:
    seg = int((L + fade) * SR); tt = np.arange(seg) / SR
    x = np.zeros(seg)
    for n in chords[k % 4]:
        f = hz(n)
        for det in (-0.35, 0.0, 0.4):
            x += np.sin(2 * np.pi * (f + det) * tt + rng.random() * 6.28) * (0.55 if det == 0 else 0.3)
    env = np.minimum(1, tt / fade) * np.minimum(1, (L + fade - tt) / fade)
    add(pad, x * env, st); st += L; k += 1
pad = lpf(pad, 1400) * 0.035
# sub drone with slow swell
drone = (np.sin(2 * np.pi * hz(33) * t) + 0.4 * np.sin(2 * np.pi * hz(45) * t)) * (0.6 + 0.4 * np.sin(2 * np.pi * t / 16)) * 0.05
# shimmer bells (A minor pentatonic, sparse)
bells = np.zeros(N); pent = [69, 72, 74, 76, 79, 81, 84]
for at in np.arange(3, DUR - 3, 1.7):
    if rng.random() < .55:
        f = hz(pent[rng.integers(len(pent))]); m = int(2.5 * SR); tt = np.arange(m) / SR
        add(bells, (np.sin(2 * np.pi * f * tt) + .3 * np.sin(2 * np.pi * f * 2.76 * tt)) * np.exp(-tt * 2.2) * .02, at + rng.random() * .4)
# slow heartbeat pulse during the core section
core = next(s for s in secs if s["id"] == "core")
pulse = np.zeros(N)
for at in np.arange(core["start"], core["end"], 1.2):
    m = int(.5 * SR); tt = np.arange(m) / SR
    add(pulse, np.sin(2 * np.pi * (45 + 40 * np.exp(-tt * 18)) * tt) * np.exp(-tt * 7) * .18, at)
music = pad + drone + bells + pulse

# ---- SFX
sfx = np.zeros(N)
def whoosh(at, d=1.4, g=.14, up=True):
    m = int(d * SR); x = rng.standard_normal(m); sweep = np.linspace(200, 5000, m) if up else np.linspace(5000, 200, m)
    y = np.zeros(m); s = 0.; k = 1 - np.exp(-2 * np.pi * sweep / SR)
    for i in range(0, m, 64):  # block one-pole
        kk = k[i]; seg = x[i:i + 64]; out = np.empty_like(seg)
        for j, v in enumerate(seg): s += kk * (v - s); out[j] = s
        y[i:i + 64] = out
    add(sfx, y * np.sin(np.linspace(0, np.pi, m)) ** 2 * g, at - d * .6)
def boom(at, g=.45):
    m = int(2.2 * SR); tt = np.arange(m) / SR
    add(sfx, np.sin(2 * np.pi * np.cumsum(30 + 70 * np.exp(-tt * 6)) / SR) * np.exp(-tt * 2.2) * g, at)
def click(at, g=.25):
    m = int(.06 * SR); tt = np.arange(m) / SR; add(sfx, np.sin(2 * np.pi * 1800 * tt) * np.exp(-tt * 90) * g, at)
def chime(at, g=.12):
    for i, n in enumerate([76, 81, 88]):
        m = int(1.5 * SR); tt = np.arange(m) / SR; add(sfx, np.sin(2 * np.pi * hz(n) * tt) * np.exp(-tt * 3) * g, at + i * .09)
boom(0.3, .5)
for s in secs[1:]:
    whoosh(s["start"] - .2)
for sid in ("convection", "core"):
    boom(next(s for s in secs if s["id"] == sid)["start"] + .3, .35)
ctas = [next(s for s in secs if s["id"] == "scale")["start"] + 1.5, next(s for s in secs if s["id"] == "tachocline")["start"]]
for a in ctas:
    chime(a + .1); click(a + 2.0); click(a + 3.4)
chime(LAST_END + .4, .16); click(LAST_END + 3.5)

# ---- voice + ducking
v = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", sys.argv[2], "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True).stdout
voice = np.frombuffer(v, np.float32).astype(np.float64)
voice = np.pad(voice, (0, max(0, N - len(voice))))[:N]
env = np.sqrt(np.convolve(voice ** 2, np.ones(4410) / 4410, "same"))
duck = 1 - .55 * np.clip(env / (env.max() * .25 + 1e-9), 0, 1)
duck = np.convolve(duck, np.ones(8820) / 8820, "same")
music *= duck
fade_out = np.clip((DUR - t) / 3, 0, 1); fade_in = np.clip(t / 2, 0, 1)
mix = (music + sfx) * fade_in * fade_out + voice * 1.0
mix = np.tanh(mix * 1.1) / np.tanh(1.1)
st = np.stack([mix + np.roll(mix, 300) * .05, mix + np.roll(mix, 520) * .05], 1)
st /= np.abs(st).max() / .95
import wave
with wave.open(sys.argv[3], "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st * 32767).astype("<i2").tobytes())
print("ok", round(DUR, 1), "s")
