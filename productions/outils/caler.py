"""Cale un Reel sur une voix enregistrée en continu (dictaphone).

Usage : python3 caler.py <enregistrement> <lines.json> <align.json> <dossier_reel>
- lines.json : [["s1", "texte des sous-titres"], ...] (une phrase = une scène), écrit comme la personne l'a dit ;
- align.json : sortie de aligner.py (heure de chaque mot reconnu).
Produit dans <dossier_reel> : vo/enzo.wav (voix nettoyée, calée pour démarrer à 0,35 s), timeline.json, words.json.
"""
import difflib, json, subprocess, sys, unicodedata, pathlib

CLEAN = ("highpass=f=80,afftdn=nr=14:nf=-48:tn=1,equalizer=f=200:t=q:w=1:g=2,equalizer=f=3500:t=q:w=1.4:g=2,"
         "equalizer=f=9500:t=h:w=2500:g=1.5,deesser=i=0.5,acompressor=threshold=0.1:ratio=3:attack=6:release=150:makeup=2")
EARLY = 0.12  # le mot reconnu est daté un peu après son début réel

def norm(s):
    s = unicodedata.normalize("NFD", s.upper())
    return "".join(c for c in s if c.isalnum() or c == "'")

def frac(words):
    tot = sum(len(w) + 1 for w in words); acc = 0; out = []
    for w in words: out.append(acc / tot); acc += len(w) + 1
    return out

def main(rec, lines_p, align_p, out_dir):
    out = pathlib.Path(out_dir); (out / "vo").mkdir(parents=True, exist_ok=True)
    lines = json.load(open(lines_p)); zw = json.load(open(align_p))["mots"]
    zn = [norm(w) for w, _ in zw]
    # 1) début de chaque phrase : position qui ressemble le plus aux 3 premiers mots (tolérant aux erreurs de reconnaissance)
    R = lambda x, y: difflib.SequenceMatcher(None, x, y).ratio()
    def score(sw, j):
        tot = 0.0
        for k, w in enumerate(sw[:3]):
            near = [(zn[i], 1.0 if i == j + k else 0.85) for i in range(j + k - 1, j + k + 2) if 0 <= i < len(zn)]
            tot += max((R(w, z) * f for z, f in near), default=0)
        return tot / min(3, len(sw))
    idx, pos, prev_last = [], 0, None
    for n, (sid, txt) in enumerate(lines):
        sw = [norm(w) for w in txt.split() if norm(w)]
        last = len(zn) - (len(lines) - n - 1)  # garder au moins un mot par phrase restante
        cands = range(pos, max(pos + 1, last))
        bonus = lambda j: (R(prev_last, zn[j - 1]) * 0.5 if prev_last and j > 0 else 0)  # la phrase d'avant finit juste avant
        best = max(cands, key=lambda j: score(sw, j) + bonus(j) - 0.004 * (j - pos))
        idx.append(best); pos = best + 1; prev_last = sw[-1]
    starts = [zw[i][1] - EARLY for i in idx]
    end_speech = zw[-1][1] + 0.35
    trim = max(0.0, starts[0] - 0.35)
    # 2) voix nettoyée et recadrée
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{trim:.3f}", "-to", f"{end_speech + 0.6:.3f}", "-i", rec, "-af",
                    CLEAN + ",afade=t=in:d=0.05,areverse,afade=t=in:d=0.3,areverse", "-ar", "48000", "-ac", "1",
                    str(out / "vo" / "enzo.wav")], check=True)
    # 3) scènes et mots des sous-titres
    TL, W = {}, {}
    for i, (sid, txt) in enumerate(lines):
        s0 = 0.0 if i == 0 else starts[i] - 0.2 - trim
        s1 = (starts[i + 1] - 0.2 - trim) if i + 1 < len(lines) else end_speech - trim + 1.4
        TL[sid] = [round(s0, 3), round(s1 - s0, 3)]
        a, b = idx[i], (idx[i + 1] if i + 1 < len(lines) else len(zw))
        seg = zw[a:b]
        sw = txt.split()
        fz, fs = frac([w for w, _ in seg]), frac(sw)
        times = []
        for f in fs:
            j = min(range(len(seg)), key=lambda k: abs(fz[k] - f))
            times.append(seg[j][1] - EARLY - trim)
        times[0] = starts[i] - trim
        for k in range(1, len(times)): times[k] = max(times[k], times[k - 1] + 0.06)
        words = []
        for w, t in zip(sw, times):
            if w in (":", ";", "?", "!") and words: words[-1]["w"] += " " + w
            else: words.append({"w": w, "s": round(t - s0, 3)})
        endw = ((zw[b][1] - 0.3) if b < len(zw) else end_speech) - trim
        W[sid] = {"words": words, "end": round(endw - s0, 3)}
    TL["_end"] = round(sum(v[1] for k, v in TL.items()) + TL["s1"][0], 3)
    json.dump(TL, open(out / "timeline.json", "w")); json.dump(W, open(out / "words.json", "w"), ensure_ascii=False)
    print("débuts de phrase :", [round(s - trim, 2) for s in starts])
    print("scènes :", {k: v for k, v in TL.items()})

if __name__ == "__main__":
    main(*sys.argv[1:5])
