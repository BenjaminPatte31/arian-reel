"""Voix françaises pour les Reels : synth(texte, voix, out_wav).
Voix : kokoro (ff_siwis), tom, jessica, pierre (Piper).
Traitement « studio » commun : coupe des silences, chaleur, de-esser, compression douce, petite pièce."""
import subprocess, sys, pathlib, tempfile
import numpy as np, soundfile as sf

D = pathlib.Path(__file__).resolve().parent
_k = None

def _kokoro(text, speed):
    global _k
    from kokoro_onnx import Kokoro
    if _k is None:
        _k = Kokoro(str(D / "kokoro-v1.0.onnx"), str(D / "voices-v1.0.bin"))
    return _k.create(text, voice="ff_siwis", speed=speed, lang="fr-fr")

PIPER_NOISE = (0.75, 0.9)  # variation de timbre / de rythme : un peu plus vivant que le réglage d'usine

def _piper(text, model, speaker, speed):
    from piper import PiperVoice, SynthesisConfig
    v = PiperVoice.load(str(model))
    cfg = SynthesisConfig(speaker_id=speaker, length_scale=1 / speed, noise_scale=PIPER_NOISE[0], noise_w_scale=PIPER_NOISE[1])
    chunks = list(v.synthesize(text, syn_config=cfg))
    a = np.concatenate([c.audio_float_array for c in chunks])
    return a, v.config.sample_rate

VOICES = {
    "kokoro": lambda t, s: _kokoro(t, s),
    "tom": lambda t, s: _piper(t, D / "vits-piper-fr_FR-tom-medium/fr_FR-tom-medium.onnx", None, s),
    "jessica": lambda t, s: _piper(t, D / "vits-piper-fr_FR-upmc-medium/fr_FR-upmc-medium.onnx", 0, s),
    "pierre": lambda t, s: _piper(t, D / "vits-piper-fr_FR-upmc-medium/fr_FR-upmc-medium.onnx", 1, s),
}

# Prononciations corrigées pour la voix (les sous-titres gardent l'orthographe normale)
SAY = {"Arian Studio": "Ariane Studio", "arianstudio.fr": "Ariane Studio point F R", "…": ",", "SITE": "site"}

def say(text):
    for a, b in SAY.items():
        text = text.replace(a, b)
    return text

def synth(text, voice, out_wav, speed=1.0):
    a, sr = VOICES[voice](say(text), speed)
    a = np.asarray(a, dtype=np.float32)
    idx = np.where(np.abs(a) > 0.01)[0]
    a = a[max(0, idx[0] - int(0.01 * sr)): idx[-1] + int(0.05 * sr)]
    with tempfile.NamedTemporaryFile(suffix=".wav") as tmp:
        sf.write(tmp.name, a, sr)
        chain = ("highpass=f=75,"
                 "equalizer=f=180:t=q:w=1:g=2.5,"      # chaleur
                 "equalizer=f=3200:t=q:w=1.5:g=-1.5,"  # moins métallique
                 "equalizer=f=9000:t=h:w=2000:g=1.5,"  # air
                 "deesser=i=0.4,"
                 "acompressor=threshold=0.12:ratio=3:attack=8:release=120:makeup=1.6,"
                 "aecho=0.9:0.6:22|37:0.10|0.06")      # petite pièce
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", tmp.name, "-af", chain, "-ar", "48000", "-ac", "1", str(out_wav)], check=True)
    return len(sf.read(out_wav)[0]) / 48000

if __name__ == "__main__":
    print(synth(sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4]) if len(sys.argv) > 4 else 1.0))
