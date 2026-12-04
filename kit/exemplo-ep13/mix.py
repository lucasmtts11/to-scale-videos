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
def lp(x, w):
    if w <= 1: return x
    c = np.cumsum(np.concatenate([np.zeros(1), x])); y = (c[w:] - c[:-w]) / w
    pad = len(x) - len(y); return np.concatenate([np.full(pad // 2, y[0]), y, np.full(pad - pad // 2, y[-1])])
def tone(f, dur, kind="sin", a=0.01, d=0.3):
    n = int(dur * SR); t = np.arange(n) / SR; ph = f * t
    return (np.sin(2*np.pi*ph) if kind == "sin" else 2*(ph % 1) - 1) * env(n, a, d)
note = lambda m: 440 * 2 ** ((m - 69) / 12)


# ---- música de fundo: festa leve (C G Am F), 120 bpm, pluck tipo marimba
BEAT = 0.536; CH = [[57, 60, 64], [53, 57, 60], [60, 64, 67], [55, 59, 62]]; ROOT = [33, 29, 36, 31]
barl = BEAT * 4
def pluck(f, dur=0.3):
    n = int(dur * SR); t = np.arange(n) / SR
    return (np.sin(2*np.pi*f*t) + 0.35*np.sin(2*np.pi*f*4*t)*np.exp(-t*30)) * env(n, 0.002, 0.12)
for b in range(int(total / barl) + 1):
    t0 = b * barl; ch = CH[b % 4]
    pad = sum(tone(note(m), barl + 0.1, "saw", 0.3, 4.0) for m in ch); add(lp(pad, 40) * 0.025, t0)
    for k in range(4): add(lp(tone(note(ROOT[b % 4]), BEAT * 0.8, "saw", 0.005, 0.2), 40) * 0.11, t0 + k * BEAT)
    for k in range(8):
        m = ch[[0, 1, 2, 1, 2, 0, 1, 2][k]] + 12
        add(pluck(note(m)) * 0.06, t0 + k * BEAT / 2, pan=0.35 if k % 2 else -0.35)
def kick():
    n = int(0.3 * SR); t = np.arange(n) / SR; f = 50 + 90 * np.exp(-t * 30)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 10)
def clap():
    n = int(0.15 * SR); return lp(rng.standard_normal(n), 2) * env(n, 0.001, 0.04) * 0.5
for k in range(int(total / BEAT)):
    t0 = k * BEAT
    if t0 > total - 1.5: break
    add(kick(), t0, 0.3 if k % 2 == 0 else 0.0); add(clap(), t0, 0.12 if k % 2 == 1 else 0.0)
# ---- efeitos
def whoosh(dur=0.5):
    n = int(dur * SR); x = rng.standard_normal(n); x = x - lp(x, 40); t = np.arange(n) / n; return lp(x, 6) * (t ** 2) * 0.8
def bang(g=1.0):
    n = int(0.6 * SR); t = np.arange(n) / SR
    crack = rng.standard_normal(n) * np.exp(-t * 45)
    thud = np.sin(2 * np.pi * np.cumsum(60 + 120 * np.exp(-t * 25)) / SR) * np.exp(-t * 9)
    return (crack + 0.8 * thud) * g
def smallpop():
    n = int(0.08 * SR); t = np.arange(n) / SR; return lp(rng.standard_normal(n), 2) * np.exp(-t * 70)
def squeak(f=900, dur=0.25):
    n = int(dur * SR); t = np.arange(n) / SR; ff = f * (1 + 0.25 * np.sin(2*np.pi*14*t)) * (1 + 0.4 * t / dur)
    return np.sin(2*np.pi*np.cumsum(ff)/SR) * np.sin(np.pi * t / dur) * 0.35
def puff(dur=0.35):
    n = int(dur * SR); t = np.arange(n) / SR; x = lp(rng.standard_normal(n), 30) * 4
    return x * np.sin(np.pi * t / dur) ** 2 * 0.5
def hiss(dur):
    n = int(dur * SR); t = np.arange(n) / SR; x = rng.standard_normal(n); x = x - lp(x, 4)
    return x * 0.18 * np.minimum(1, t / 0.2) * np.minimum(1, (dur - t) / 0.3)
def zap(dur=0.4):
    n = int(dur * SR); x = np.zeros(n)
    for _ in range(int(dur * 60)):
        i = rng.integers(0, n - 600); x[i:i+600] += (rng.standard_normal(600) - lp(rng.standard_normal(600), 3)) * np.exp(-np.arange(600) / 80)
    return x * 0.5
def ring(dur, f=4200):
    n = int(dur * SR); t = np.arange(n) / SR; return np.sin(2*np.pi*f*t) * 0.12 * np.minimum(1, t / 0.3) * np.minimum(1, (dur - t) / 0.5)
def rumble(dur):
    n = int(dur * SR); t = np.arange(n) / SR; x = lp(rng.standard_normal(n), 120) * 6
    return x * np.minimum(1, t / 0.2) * np.minimum(1, (dur - t) / 0.4)
def ding(f=1320): return tone(f, 0.6, "sin", 0.002, 0.18) + 0.5 * tone(f * 1.5, 0.6, "sin", 0.002, 0.12)
def tick(): return tone(2500, 0.04, "sin", 0.001, 0.01)
def splash(dur=1.5, g=1.0):
    n = int(dur * SR); t = np.arange(n) / SR; x = rng.standard_normal(n); x = lp(x, 3) - lp(x, 60)
    return x * np.minimum(1, t / 0.03) * np.exp(-t / (dur * 0.45)) * 1.6 * g
def drip():
    n = int(0.12 * SR); t = np.arange(n) / SR; f = 1400 - 6000 * t
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 35) * 0.6
def creak(dur=0.8, f=110):
    n = int(dur * SR); t = np.arange(n) / SR; ff = f * (1 + 0.3 * np.sin(2*np.pi*3*t))
    return np.sign(np.sin(2*np.pi*np.cumsum(ff)/SR)) * lp(np.abs(rng.standard_normal(n)), 20) * np.sin(np.pi * t / dur) * 0.25
for s in TL["segs"][1:]: add(whoosh(), s["start"] - 0.45, 0.35)
# gancho: pulo do mascote, estalo e esguicho
add(puff(0.25), 0.62, 0.4)
x = wt("hook", "estalo")
if x: add(bang(0.8), x, 0.9); add(splash(1.6, 0.5), x + 0.2, 0.6)
# peso: contador e carro caindo
x = wt("peso", "mil")
if x:
    for k in range(10): add(tick(), x + 0.1 * k, 0.25)
x = wt("peso", "carro")
if x: add(whoosh(0.5), x - 0.6, 0.5); add(bang(1.0), x + 0.1, 1.0); add(rumble(0.8), x + 0.1, 0.5)
# laje: barras e "6x"
x = wt("laje", "seis")
if x: add(ding(1568), x, 0.18)
x = wt("laje", "parede")
if x: add(ding(1047), x + 0.2, 0.15)
# base: plástico esticando e rachando
x = wt("base", "estica")
if x: add(creak(1.0, 90), x - 0.2, 0.6)
x = wt("base", "racha")
if x: add(bang(0.5), x, 0.7)
# estouro: BUUUSH
x = wt("estouro", "estoura")
if x: add(bang(1.0), x + 0.25, 1.0); add(splash(3.5, 1.0), x + 0.25, 0.9); add(rumble(1.2), x + 0.25, 0.4)
# tempo: onda, gotas, curto, forro despencando, tique-taque
s = SEG["tempo"]; add(splash(1.2, 0.6), s["start"] + 0.6, 0.6)
x1 = wt("tempo", "em")
for w in ("lâmpadas",):
    x = wt("tempo", w)
    if x:
        for k in range(5): add(zap(0.3), x + k * 0.45, 0.45, pan=rng.uniform(-.4, .4))
for k in range(int(s["start"] / 0.75) + 2, int(s["end"] / 0.75)): add(drip(), k * 0.75, 0.25, pan=-0.2)
x = wt("tempo", "despenca")
if x: add(bang(0.9), x + 0.35, 0.9); add(rumble(0.8), x + 0.4, 0.5)
# colapso
x = wt("colapso", "racha")
if x: add(bang(1.0), x, 1.0); add(creak(1.2, 70), x - 0.6, 0.6)
x = wt("colapso", "desce")
if x: add(bang(1.0), x + 0.4, 1.0); add(rumble(2.0), x + 0.4, 0.8); add(splash(2.0, 0.8), x + 0.3, 0.6)
# virada: água escorrendo da caixa
x = wt("virada", "família")
if x: add(splash(2.5, 0.3), x, 0.3)
x = wt("virada", "dois")
if x: add(ding(1568), x + 0.3, 0.18)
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
