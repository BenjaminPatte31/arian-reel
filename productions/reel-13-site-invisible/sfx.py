"""Voix + sons d'animation (sans musique) pour le Reel 10."""
import json, sys, wave, pathlib
import numpy as np
import soundfile as sf
from scipy.signal import resample_poly, butter, lfilter

D = pathlib.Path(__file__).resolve().parent
SR = 48000
TL = json.load(open(D / "timeline.json"))
LEAD = 0.25
rng = np.random.default_rng(7)

def lp(x, f): b, a = butter(2, min(f / (SR / 2), .99), "low"); return lfilter(b, a, x)
def hp(x, f): b, a = butter(2, f / (SR / 2), "high"); return lfilter(b, a, x)
def env(n, at, dc):
    t = np.arange(n) / SR
    return np.minimum(t / max(at, 1e-4), 1) * np.exp(-t / dc)
def tone(f, dur, at=0.002, dc=0.1):
    n = int(dur * SR); t = np.arange(n) / SR
    return np.sin(2 * np.pi * f * t) * env(n, at, dc)

def whoosh(dur=0.5, g=0.5):
    n = int(dur * SR); t = np.arange(n) / SR; x = rng.standard_normal(n)
    k = (t / dur) ** 1.6
    y = hp(lp(x, 700) * (1 - k) + lp(x, 7000) * k, 150)
    return y * np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 2 * g
def pop(f=900, g=0.35):
    n = int(0.09 * SR); t = np.arange(n) / SR
    fr = f * (1 + 1.2 * np.exp(-t * 60))
    return np.sin(2 * np.pi * np.cumsum(fr) / SR) * env(n, 0.001, 0.03) * g
def click(g=0.12):
    n = int(0.025 * SR); return hp(rng.standard_normal(n), 2500) * env(n, 0.0005, 0.004) * g
def thump(g=0.7):
    n = int(0.4 * SR); t = np.arange(n) / SR
    f = 50 + 110 * np.exp(-t * 25)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.002, 0.11) * g
def chime(g=0.22):
    return (tone(1318.5, 0.9, dc=0.35) + 0.6 * tone(1975.5, 0.9, dc=0.25) + 0.3 * tone(2637, 0.9, dc=0.15)) * g
def bonk(g=0.3):
    a = tone(330, 0.16, dc=0.06); b = tone(247, 0.22, dc=0.08)
    out = np.zeros(int(0.4 * SR)); out[:len(a)] += a; out[int(0.12 * SR):int(0.12 * SR) + len(b)] += b
    return lp(out, 2500) * g
def ring(dur, g=0.09):
    n = int(dur * SR); t = np.arange(n) / SR
    burst = ((t % 1.2) < 0.45).astype(float)
    x = (np.sin(2 * np.pi * 440 * t) + np.sin(2 * np.pi * 480 * t)) * (np.sin(2 * np.pi * 20 * t) > 0)
    return lp(x * burst, 3000) * g
def riser(dur=0.9, g=0.25):
    n = int(dur * SR); t = np.arange(n) / SR; x = rng.standard_normal(n)
    k = t / dur
    y = hp(lp(x, 400) * (1 - k) + lp(x, 9000) * k, 300) * k ** 2
    return y * g

def build(out):
    total = TL["_end"]
    n = int(total * SR) + SR
    fx = np.zeros(n); vo = np.zeros(n)
    def add(buf, sig, at):
        i = int(at * SR)
        if i < 0: sig, i = sig[-i:], 0
        j = min(n, i + len(sig)); buf[i:j] += sig[:j - i]
    S = {k: v[0] for k, v in TL.items() if k != "_end"}
    # voix (24 kHz -> 48 kHz)
    for k, s in S.items():
        v, sr = sf.read(D / f"vo/{k}.wav")
        v = resample_poly(v, SR, sr)
        add(vo, v, s + LEAD)
    # transitions : volet citron sur chaque coupe
    for k, s in S.items():
        if s > 0: add(fx, whoosh(0.5, 0.45), s - 0.32)
    s = S["s1"]
    for i in range(3): add(fx, pop(700 + 120 * i, 0.32), s + 0.1 + i * 0.3)
    add(fx, click(0.14), s + 0.9); add(fx, click(0.14), s + 1.5)
    s = S["s2"]
    for c in range(24): add(fx, click(0.10), s + 0.3 + c * 0.85 / 24 + rng.uniform(-0.01, 0.01))
    for i in range(3): add(fx, pop(1000 + 150 * i, 0.22), s + 1.15 + i * 0.18)
    add(fx, bonk(0.26), s + 1.9)
    s = S["s3"]
    add(fx, ring(2.0, 0.07), s + 0.45)
    add(fx, thump(0.45), s + 1.15); add(fx, pop(1500, 0.2), s + 1.15)
    for k in ("s4", "s5", "s6"):
        s = S[k]
        add(fx, thump(0.55), s + 0.08); add(fx, pop(800, 0.22), s + 0.1)
        add(fx, pop(1200, 0.16), s + 0.55)
    add(fx, bonk(0.18), S["s4"] + 1.9)
    add(fx, pop(1700, 0.22), S["s6"] + 1.0)
    s = S["s7"]
    add(fx, riser(1.0, 0.2), s - 1.0)
    add(fx, thump(0.6), s + 0.05)
    add(fx, pop(1100, 0.2), s + 0.65)
    add(fx, chime(0.15), s + 1.3)
    s = S["s8"]
    add(fx, pop(900, 0.3), s + 0.3); add(fx, chime(0.2), s + 0.35)
    fx = lp(fx, 12000)
    # voix au premier plan : les sons baissent un peu quand elle parle
    venv = np.convolve(np.abs(vo), np.ones(int(0.05 * SR)) / int(0.05 * SR), mode="same")
    duck = 1 - 0.35 * np.clip(venv / (venv.max() * 0.3 + 1e-9), 0, 1)
    mix = vo * 1.0 + fx * duck * 0.55
    mix = mix[: int(total * SR)]
    fo = int(0.3 * SR); mix[-fo:] *= np.linspace(1, 0, fo)
    st = np.stack([mix, mix], 1)
    st = st / (np.max(np.abs(st)) + 1e-9) * 0.89
    sf.write(out, st, SR, subtype="PCM_16")

if __name__ == "__main__":
    build(sys.argv[1])
