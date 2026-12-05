"""Voix provisoire Jessica (débit 1.0) + timeline.json."""
import json, sys, pathlib
D = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(D.parent / "outils"))
from voice import synth
L = json.load(open(D / "lines.json")); dur = {}; tl = {}; t = 0.0
for k, txt in L:
    dur[k] = round(synth(txt, "jessica", D / f"vo/{k}.wav", 1.0), 3)
    d = round(dur[k] + 0.25 + 0.45, 3); tl[k] = [round(t, 3), d]; t += d
tl["s8"][1] += 0.8; tl["_end"] = round(t + 0.8, 3)
json.dump(dur, open(D / "vo/durations.json", "w")); json.dump(tl, open(D / "timeline.json", "w"))
print(dur); print(tl)
