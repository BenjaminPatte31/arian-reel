"""Transcrit un enregistrement français et donne l'heure de chaque mot (pour caler scènes et sous-titres).

Usage : python3 aligner.py <voix.wav> <sortie.json>
Modèles (GitHub, à mettre dans le dossier MODELES, par défaut /home/claude/tts) :
  https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/sherpa-onnx-whisper-turbo.tar.bz2  (texte fiable)
  https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/sherpa-onnx-streaming-zipformer-fr-2023-04-14.tar.bz2  (heure des mots)
  pip install --break-system-packages sherpa-onnx
Sortie : {"texte": phrase Whisper, "mots": [[mot, seconde], ...]} (mots du zipformer, orthographe parfois fausse :
c'est l'heure qui compte ; le texte juste vient de Whisper, à réécouter pour les sous-titres).
Méthode du Reel 13 : début de chaque phrase = heure de son premier mot ; scène = de 0,2 s avant ce mot jusqu'à la phrase suivante ;
mots des sous-titres calés sur le mot reconnu le plus proche en position dans la phrase.
"""
import json, os, subprocess, sys, tempfile
import numpy as np, soundfile as sf

M = os.environ.get("MODELES", "/home/claude/tts")

def main(src, out):
    import sherpa_onnx
    with tempfile.NamedTemporaryFile(suffix=".wav") as tmp:
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", src, "-ar", "16000", "-ac", "1", tmp.name], check=True)
        a, sr = sf.read(tmp.name, dtype="float32")
    w = sherpa_onnx.OfflineRecognizer.from_whisper(
        encoder=f"{M}/sherpa-onnx-whisper-turbo/turbo-encoder.int8.onnx", decoder=f"{M}/sherpa-onnx-whisper-turbo/turbo-decoder.int8.onnx",
        tokens=f"{M}/sherpa-onnx-whisper-turbo/turbo-tokens.txt", language="fr", task="transcribe", num_threads=4)
    s = w.create_stream(); s.accept_waveform(sr, a); w.decode_stream(s)
    zd = f"{M}/sherpa-onnx-streaming-zipformer-fr-2023-04-14"
    z = sherpa_onnx.OnlineRecognizer.from_transducer(
        tokens=f"{zd}/tokens.txt", encoder=f"{zd}/encoder-epoch-29-avg-9-with-averaged-model.onnx",
        decoder=f"{zd}/decoder-epoch-29-avg-9-with-averaged-model.onnx", joiner=f"{zd}/joiner-epoch-29-avg-9-with-averaged-model.onnx",
        num_threads=4, decoding_method="greedy_search")
    st = z.create_stream(); st.accept_waveform(sr, a); st.accept_waveform(sr, np.zeros(int(sr * 1.5), dtype="float32")); st.input_finished()
    while z.is_ready(st): z.decode_stream(st)
    r = z.get_result_all(st)
    mots = []
    for t, ts in zip(r.tokens, r.timestamps):
        if t.startswith(" ") or not mots: mots.append([t.strip(), round(ts, 2)])
        else: mots[-1][0] += t
    json.dump({"texte": s.result.text, "mots": [m for m in mots if m[0]]}, open(out, "w"), ensure_ascii=False, indent=1)
    print(s.result.text)

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
