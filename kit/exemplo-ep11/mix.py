# Trilha original + efeitos sincronizados + narração -> audio_final.wav
import json, re, numpy as np, soundfile as sf
import os
D = os.environ.get("EP", os.getcwd()); SR = 44100
TL = json.load(open(f"{D}/timeline.json")); total = TL["total"]; N = int(total * SR)
rng = np.random.default_rng(5)
L = np.zeros(N); R = np.zeros(N)
SEG = {s["id"]: s for s in TL["segs"]}
def wt(seg, w):
    for x in TL["words"]:
        if x["seg"] == seg and re.sub(r"[^a-zà-ú0-9]", "", x["w"].lower()).startswith(w): return x["s"]
    return None
def add(sig, t0, g=1.0, pan=0.0):
    i = int(t0 * SR)
    if i >= N or i < 0: return
    sig = sig[:N - i]; L[i:i+len(sig)] += sig * g * (1 - max(0, pan)); R[i:i+len(sig)] += sig * g * (1 + min(0, pan))
def env(n, a, d): t = np.arange(n) / SR; return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d)
def lp(x, w): return np.convolve(x, np.ones(w) / w, "same")
def tone(f, dur, kind="sin", a=0.01, d=0.3):
    n = int(dur * SR); t = np.arange(n) / SR; ph = f * t
    return (np.sin(2*np.pi*ph) if kind == "sin" else 2*(ph % 1) - 1) * env(n, a, d)
note = lambda m: 440 * 2 ** ((m - 69) / 12)

# ---- música de fundo: pad + baixo + batida (Em C G D), 128 bpm
BEAT = 0.469; CH = [[52, 55, 59], [48, 52, 55], [55, 59, 62], [50, 54, 57]]; ROOT = [28, 24, 31, 26]
bar = BEAT * 4
for b in range(int(total / bar) + 1):
    t0 = b * bar; ch = CH[b % 4]
    pad = sum(tone(note(m), bar + 0.1, "saw", 0.3, 4.0) for m in ch); add(lp(pad, 30) * 0.035, t0)
    for k in range(4): add(lp(tone(note(ROOT[b % 4]), BEAT * 0.9, "saw", 0.005, 0.25), 40) * 0.12, t0 + k * BEAT)
    for k in range(8):
        m = ch[k % 3] + 12 + (12 if k in (3, 7) else 0)
        add(lp(tone(note(m), 0.25, "saw", 0.002, 0.08), 8) * 0.025, t0 + k * BEAT / 2, pan=0.3 if k % 2 else -0.3)
def kick():
    n = int(0.35 * SR); t = np.arange(n) / SR; f = 48 + 90 * np.exp(-t * 30)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9)
def hat():
    n = int(0.08 * SR); x = np.diff(np.concatenate([[0], rng.standard_normal(n)])); return x * env(n, 0.001, 0.02) * 0.4
for k in range(int(total / BEAT)):
    t0 = k * BEAT
    if t0 > total - 1.5: break
    add(kick(), t0, 0.35 if k % 2 == 0 else 0.0); add(hat(), t0 + BEAT / 2, 0.18)
# ---- efeitos
def whoosh(dur=0.5):
    n = int(dur * SR); x = rng.standard_normal(n); x = x - lp(x, 40); t = np.arange(n) / n; return lp(x, 6) * (t ** 2) * 0.8
def impact():
    n = int(1.2 * SR); t = np.arange(n) / SR; f = 40 + 60 * np.exp(-t * 12)
    boom = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 4)
    crunch = lp(rng.standard_normal(n), 3) * np.exp(-t * 7) * 0.6
    return boom + crunch
def crackle(dur):
    n = int(dur * SR); x = np.zeros(n)
    for _ in range(int(dur * 25)):
        i = rng.integers(0, n - 2000); x[i:i+2000] += lp(rng.standard_normal(2000), 2) * np.exp(-np.arange(2000) / 200) * rng.uniform(0.3, 1)
    return x
def rumble(dur):
    n = int(dur * SR); t = np.arange(n) / SR; x = lp(rng.standard_normal(n), 120) * 6
    return x * np.minimum(1, t / 0.4) * np.minimum(1, (dur - t) / 0.4)
def ding(f=1320): return tone(f, 0.6, "sin", 0.002, 0.18) + 0.5 * tone(f * 1.5, 0.6, "sin", 0.002, 0.12)
def honk(f=420, dur=0.5):
    n = int(dur * SR); t = np.arange(n) / SR
    x = (np.sign(np.sin(2*np.pi*f*t)) + np.sign(np.sin(2*np.pi*f*1.26*t))) * 0.5
    return lp(x, 6) * np.minimum(1, t / 0.02) * np.minimum(1, (dur - t) / 0.05) * 0.5
def clink(f=2600): return tone(f, 0.25, "sin", 0.001, 0.05) + 0.6 * tone(f * 1.37, 0.25, "sin", 0.001, 0.04)
def burp(dur=0.7):
    n = int(dur * SR); t = np.arange(n) / SR; f = 70 + 25 * np.sin(t * 9)
    x = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * (1 + 0.5 * lp(rng.standard_normal(n), 20))
    return lp(x, 10) * np.minimum(1, t / 0.03) * np.minimum(1, (dur - t) / 0.15) * 0.6
def splat():
    n = int(0.5 * SR); t = np.arange(n) / SR; return lp(rng.standard_normal(n), 25) * np.exp(-t * 9) * 3
def siren(dur):
    n = int(dur * SR); t = np.arange(n) / SR; f = np.where((t % 0.9) < 0.45, 960, 770)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.35 * np.minimum(1, t / 0.2) * np.minimum(1, (dur - t) / 0.3)
for s in TL["segs"][1:]: add(whoosh(), s["start"] - 0.45, 0.35)
def pop():
    n = int(0.12 * SR); t = np.arange(n) / SR; f = 900 * np.exp(-t * 30) + 300
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 40)
def chomp():
    n = int(0.18 * SR); t = np.arange(n) / SR; return lp(rng.standard_normal(n), 6) * np.exp(-t * 25) * 1.5
def gulp():
    n = int(0.25 * SR); t = np.arange(n) / SR; f = 180 + 260 * t / 0.25
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / 0.25) * 0.6
def pour(dur):
    n = int(dur * SR); t = np.arange(n) / SR; x = rng.standard_normal(n); x = x - lp(x, 8)
    return lp(x, 3) * 0.25 * np.minimum(1, t / 0.1) * np.minimum(1, (dur - t) / 0.2)
for s in TL["segs"][1:]: add(whoosh(), s["start"] - 0.45, 0.35)
def thump(): return kick() * 0.9
# latas chegando na pirâmide (começo)
for k in range(20): add(clink(2200 + 300 * rng.random()), 0.1 + 0.045 * k + 0.02 * rng.random(), 0.08, pan=rng.uniform(-.6, .6))
x = wt("hook", "são")
if x: add(ding(), x, 0.2)
# goles no "erro" até tremer; tremedeira; tique do olho
s = SEG["erro"]; x = wt("erro", "tremer") or s["start"] + 2
for k in range(int((x - s["start"]) / 0.5)): add(gulp(), s["start"] + 0.2 + k * 0.5, 0.35)
if x:
    for k in range(14): add(clink(3000 + 200 * (k % 3)), x + k * 0.07, 0.06)
x = wt("erro", "olho")
if x:
    for k in range(4): add(tone(1800, 0.06, "sin", 0.001, 0.02), x + 0.1 + k * 0.32, 0.15)
x = wt("conta", "quarenta")
if x:
    for k in range(12): add(tone(900 + 40 * k, 0.05, "sin", 0.001, 0.02), x + k * 0.1, 0.12)
x = wt("conta", "oito")
if x: add(impact() * 0.35, x, 0.3)
a = wt("acucar", "quilo"); b = wt("acucar", "duzentos")
if a and b:
    for k in range(int((b + 0.4 - a) / 0.06)): add(clink(4000 + 800 * rng.random()), a + k * 0.06, 0.03, pan=rng.uniform(-.4, .4))
x = wt("acucar", "dez")
if x: add(gulp(), x, 0.4); add(gulp(), x + 0.35, 0.4)
# coração disparando
s = SEG["minutos"]; a = wt("minutos", "dispara") or s["start"] + 3; b = wt("minutos", "bate") or s["end"] - 3
t = s["start"] + 0.3
while t < b:
    bpm = 80 if t < a else min(155, 80 + (t - a) * 40); add(thump(), t, 0.5); add(thump(), t + 0.18, 0.3); t += 60 / bpm
x = wt("minutos", "vômito")
if x: add(splat(), x + 0.1, 0.6)
s = SEG["horas"]; b = wt("horas", "pode") or s["start"] + 3; t = s["start"] + 0.3; k = 0
while t < b:
    add(thump(), t, 0.5); t += 0.4 * (0.6 + 0.9 * rng.random()); k += 1
x = wt("horas", "convulsão")
if x: add(rumble(1.2), x, 0.5)
x = wt("horas", "ambulância")
if x: tc = x - 0.3; add(siren(SEG["horas"]["end"] - tc + 0.3), tc, 0.5)
s = SEG["dias"]
for k in range(int((s["end"] - s["start"]) / 0.48)): add(tone(1000, 0.1, "sin", 0.002, 0.04), s["start"] + 0.3 + k * 0.48, 0.10)
x = wt("semana", "coração")
if x:
    for k in range(5): add(thump(), x + k * 0.83, 0.35)
x = wt("virada", "fatal")
if x:
    for k in range(40): add(clink(2000 + 600 * rng.random()), x - 0.6 + k * 0.036, 0.06, pan=rng.uniform(-.6, .6))
x = wt("virada", "barriga")
if x: add(impact() * 0.3, x + 0.3, 0.3)
x = wt("cta", "qual")
if x: add(ding(1320), x, 0.18)
# ---- abaixa a música durante a fala (ducking simples) e soma a voz
voz, vsr = sf.read(f"{D}/voz_total.wav", dtype="float32")
vi = np.interp(np.arange(N) / SR, np.arange(len(voz)) / vsr, voz)
envv = lp(np.abs(vi), 4000); duck = 1 - 0.45 * np.clip(envv / (envv.max() * 0.25 + 1e-9), 0, 1)
mus = np.stack([L, R], 1); mus /= (np.abs(mus).max() + 1e-9)
mix = mus * 0.32 * duck[:, None] + np.stack([vi, vi], 1) * (0.92 / (np.abs(vi).max() + 1e-9))
fade = np.ones(N); nf = int(1.0 * SR); fade[-nf:] = np.linspace(1, 0, nf); mix *= fade[:, None]
mix /= max(1.0, np.abs(mix).max() / 0.97)
sf.write(f"{D}/audio_final.wav", mix.astype(np.float32), SR)
print("ok", round(total, 2))
