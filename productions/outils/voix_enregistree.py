"""Prépare une voix enregistrée (dictaphone) pour un Reel.

Usage : python3 voix_enregistree.py <enregistrement.(m4a|mp3|wav|ogg)> <dossier_reel> [nb_phrases]
- découpe l'enregistrement sur les silences (une phrase = un morceau), en vo/s1.wav … vo/sN.wav ;
- nettoie chaque morceau : réduction du bruit, coupe des basses parasites, voix plus chaude et plus nette,
  sifflantes adoucies, compression douce ;
- écrit vo/durations.json et timeline.json (scène = voix + 0,25 s avant + 0,5 s après).
Si le nombre de morceaux trouvé ne correspond pas au nombre de phrases, le script le dit et liste les morceaux,
pour ajuster SIL_DB / SIL_MIN ou fusionner à la main.
"""
import json, re, subprocess, sys, pathlib
import soundfile as sf

import os
SIL_MIN = float(os.environ.get("SIL_MIN", 0.5))  # durée minimale d'un blanc candidat (s) ; avec nb_phrases, on garde les plus longs
CLEAN = ("highpass=f=80,afftdn=nr=14:nf=-42:tn=1,"
         "equalizer=f=200:t=q:w=1:g=2,equalizer=f=3500:t=q:w=1.4:g=2,equalizer=f=9500:t=h:w=2500:g=1.5,"
         "deesser=i=0.5,acompressor=threshold=0.1:ratio=3:attack=6:release=150:makeup=2")

def main(src, out_dir, n_expected=None):
    out = pathlib.Path(out_dir); (out / "vo").mkdir(parents=True, exist_ok=True)
    full = out / "vo" / "_brut.wav"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", src, "-ac", "1", "-ar", "48000", str(full)], check=True)
    dur = len(sf.read(full)[0]) / 48000
    # détection de la parole par énergie (seuil relatif au bruit de fond de l'enregistrement)
    import numpy as np
    y = sf.read(full)[0]
    hop = int(0.02 * 48000)
    rms = np.array([np.sqrt(np.mean(y[i:i + hop] ** 2)) + 1e-9 for i in range(0, len(y) - hop, hop)])
    sm = np.convolve(rms, np.ones(10) / 10, mode="same")          # lissage 200 ms
    floor, peak = np.percentile(sm, 10), np.percentile(sm, 98)
    thr = max(floor * 3.5, peak * 0.06)
    speech = sm > thr
    # blancs = suites de trames sans parole d'au moins SIL_MIN
    gaps, i = [], 0
    while i < len(speech):
        if not speech[i]:
            j = i
            while j < len(speech) and not speech[j]: j += 1
            gaps.append((i * 0.02, j * 0.02)); i = j
        else: i += 1
    lead = gaps[0][1] if gaps and gaps[0][0] == 0 else 0.0
    tail = gaps[-1][0] if gaps and gaps[-1][1] >= (len(speech) - 1) * 0.02 else dur
    gaps = [g for g in gaps if g[1] - g[0] >= SIL_MIN and g[0] > lead and g[1] < tail]
    if n_expected and len(gaps) >= n_expected - 1:
        gaps = sorted(sorted(gaps, key=lambda g: g[1] - g[0], reverse=True)[: n_expected - 1])  # les N-1 plus longs blancs
    cuts = [lead] + [x for g in gaps for x in g] + [tail]
    segs = [(max(0, cuts[i] - 0.1), min(dur, cuts[i + 1] + 0.15)) for i in range(0, len(cuts), 2)]
    print(f"{len(segs)} phrases trouvées :", [(round(a, 2), round(b, 2)) for a, b in segs])
    if n_expected and len(segs) != n_expected:
        print(f"ATTENTION : {n_expected} phrases attendues. Ajuster SIL_DB / SIL_MIN.")
    d = {}
    for i, (a, b) in enumerate(segs, 1):
        f = out / "vo" / f"s{i}.wav"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", str(a), "-to", str(b), "-i", str(full),
                        "-af", CLEAN + ",afade=t=in:d=0.02,areverse,afade=t=in:d=0.06,areverse", "-ar", "48000", str(f)], check=True)
        d[f"s{i}"] = round(len(sf.read(f)[0]) / 48000, 3)
    json.dump(d, open(out / "vo" / "durations.json", "w"))
    t, T = 0.0, {}
    for k, v in d.items():
        T[k] = [round(t, 3), round(max(v + 0.75, 1.8), 3)]; t += T[k][1]
    T["_end"] = round(t + 0.8, 3)
    json.dump(T, open(out / "timeline.json", "w"))
    print(d, "durée totale", T["_end"])

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else None)
