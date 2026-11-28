# Productions « voix + sons » (Reels faits main, sans musique)

Depuis le 29/11/2026 : 1 Reel par semaine, préparé le samedi pour la semaine suivante.
Benjamin ajoute lui-même la musique dans Instagram et publie à la main.

Chaque dossier `productions/<reel>/` contient :
- `lines.json` : le texte dit par la voix = les sous-titres, une ligne par scène ;
- `reel.html` : l'animation (scènes `s1`…`sN`, rendu image par image via `renderFrame(t)`) ;
- `frames.py` : `python3 frames.py stills 1.5 4.6 …` (images de contrôle) puis `python3 frames.py video` ;
- `sfx.py` : voix + sons d'animation (whoosh, pops, clics, chimes) → `python3 sfx.py mix.wav`.

## Voix (Kokoro, français « ff_siwis »)
```
pip install --break-system-packages kokoro-onnx soundfile
curl -L -o kokoro-v1.0.onnx https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx
curl -L -o voices-v1.0.bin https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin
```
Génération : `Kokoro(onnx, bin).create(texte, voice="ff_siwis", speed=1.08, lang="fr-fr")`, une ligne par fichier `vo/<scène>.wav`,
silences coupés, puis `timeline.json` = durée de chaque scène = voix + 0,25 s avant + 0,45 s après.

## Assemblage
```
python3 sfx.py mix.wav
ffmpeg -i mix.wav -af loudnorm=I=-14:TP=-1.5:LRA=11 -ar 48000 mix_n.wav
ffmpeg -framerate 30 -i frames/f%05d.jpg -i mix_n.wav -c:v libx264 -preset veryfast -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k -shortest -movflags +faststart out.mp4
```
Toujours regarder une planche d'images clés avant le rendu complet. Chaque Reel a son propre design (ne pas recopier le précédent).
