# Productions « voix + sons » (Reels faits main, sans musique)

Depuis le 29/11/2026 : 1 Reel par semaine, préparé le samedi pour la semaine suivante.
Benjamin ajoute lui-même la musique dans Instagram et publie à la main.

Chaque dossier `productions/<reel>/` contient :
- `lines.json` : le texte dit par la voix = les sous-titres, une ligne par scène ;
- `reel.html` : l'animation (scènes `s1`…`sN`, rendu image par image via `renderFrame(t)`) ;
- `frames.py` : `python3 frames.py stills 1.5 4.6 …` (images de contrôle) puis `python3 frames.py video` ;
- `sfx.py` : voix + sons d'animation (whoosh, pops, clics, chimes) → `python3 sfx.py mix.wav`.

## Direction artistique (obligatoire)
- **Uniquement noir #101418, blanc crème #F2EFE8 et jaune citron #D4FF3F** (DA « planche » d'arianstudio.fr). Aucune autre couleur (pas de rouge, vert ou bleu).
- Habillage planche : grille de plan, cadre et repères de coupe, « ARIAN *STUDIO* », étiquette « Planche 0X · Sujet » en haut à droite, cartouche en bas (arianstudio.fr · Audit gratuit · 48 h · Réel n° X), étiquettes carrées à bordure, croquis au trait (pointillés pour le « mauvais »), mot clé en italique surligné citron, cotes.
- Fond qui alterne noir / crème d'une scène à l'autre, volet citron sur chaque coupe.
- Sous-titres = texte exact de la voix, dans une boîte inversée (crème sur fond noir, noire sur fond crème), mots qui apparaissent au fil de la voix, mot en cours surligné citron.
- Modèle complet : `productions/reel-13-site-invisible/`.

## Voix
**Priorité : la vraie voix d'Enzo** (dictaphone). Lui envoyer le texte (`texte-voix-enzo.md` : une phrase, 2 s de silence, la suivante),
puis `python3 productions/outils/voix_enregistree.py <enregistrement> productions/<reel> <nb_phrases>` : découpe, nettoyage, `vo/`, `timeline.json`.
Les sous-titres doivent reprendre ce qu'il dit vraiment.
Méthode validée sur le Reel 13 (`productions/reel-13-site-invisible/version-enzo/`) : Enzo lit d'une traite (il ne marque pas toujours les 2 s de silence),
donc on garde l'enregistrement **en continu** (plus naturel) : nettoyage (`voix_enregistree.py` ou la chaîne ffmpeg de `version-enzo`),
`productions/outils/aligner.py` pour le texte réellement dit + l'heure de chaque mot, puis `productions/outils/caler.py <enregistrement> lines.json align.json <dossier>`
qui produit `vo/enzo.wav` (voix nettoyée), `timeline.json` (une scène par phrase) et `words.json` (heure de chaque mot des sous-titres). Vérifier les débuts de phrase affichés. L'animation accélère toute seule une scène plus courte que prévu (`DES` dans `reel.html`).
Ne jamais mettre l'enregistrement brut d'Enzo dans ce dépôt (il est public) : seulement la vidéo finale.
À défaut : voix de synthèse **Jessica** (choix de Benjamin, 29/11) via `voice.py` → `synth(texte, "jessica", ..., 1.0)`.

## Voix de synthèse (Kokoro « ff_siwis » et Piper)
```
pip install --break-system-packages kokoro-onnx soundfile
curl -L -o kokoro-v1.0.onnx https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx
curl -L -o voices-v1.0.bin https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin
```
Génération : `productions/outils/voice.py` → `synth(texte, "kokoro", "vo/<scène>.wav", 1.0)` (débit naturel 1.0, traitement « studio » : chaleur, de-esser, compression, petite pièce). Écrire le texte comme on le dit (« Premier problème : », « Résultat ? », points de suspension).
Autres voix possibles avec le même outil : `pierre`, `jessica` (Piper UPMC) et `tom` (Piper) — modèles sur https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/vits-piper-fr_FR-upmc-medium.tar.bz2 (et …-tom-medium), `pip install piper-tts`.
Puis puis `timeline.json` = durée de chaque scène = voix + 0,25 s avant + 0,45 s après.

## Assemblage
```
python3 sfx.py mix.wav
ffmpeg -i mix.wav -af loudnorm=I=-14:TP=-1.5:LRA=11 -ar 48000 mix_n.wav
ffmpeg -framerate 30 -i frames/f%05d.jpg -i mix_n.wav -c:v libx264 -preset veryfast -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k -shortest -movflags +faststart out.mp4
```
Toujours regarder une planche d'images clés avant le rendu complet. Chaque Reel a son propre design (ne pas recopier le précédent).

## HyperFrames (installé le 29/11/2026)
- Skills officielles HeyGen (Apache 2.0, usage commercial libre) dans `.agents/skills/` (liens dans `.claude/skills/`) : `hyperframes`, `hyperframes-cli`, `hyperframes-registry` (effets prêts : titres, transitions, cartes), `media-use`, etc.
- Même principe que nos Reels (HTML → vidéo image par image) mais avec GSAP et une bibliothèque d'effets : à utiliser pour des animations plus riches. Testé dans le bac à sable : rendu OK.
- CLI : `node .agents/skills/hyperframes/scripts/plugin-cli.mjs <init|check|render>`. Format Reel : 1080×1920, 30 fps. Garder la DA planche (3 couleurs) et nos outils voix (Enzo / Jessica).
- La skill envoie une « note d'usage » anonyme à HeyGen au démarrage : la sauter (ne pas lancer `events`).
