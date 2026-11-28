# Playbook — Instagram automatique @arianstudioo

Ce fichier est la mémoire de l'automatisation. Chaque passage hebdomadaire le lit en premier.

## Identité
- Arian Studio, agence web (siège à Cazères), clients partout en France : TPE, PME et artisans. Le BTP est le premier secteur, pas une spécialisation.
- Angle (refonte du site, 27/11/2026) : on ne vend pas un site, on vend des clients. Un site rapide qui fait appeler, trouvé sur Google, suivi chaque mois. **Aucun prix** dans les Reels ni les légendes ; à la place « prix fixe annoncé avant de commencer ». Offre d'entrée : **audit gratuit de votre site et de votre fiche Google, rendu sous 48 h**.
- Charte : encre #101418, crème #F2EFE8, citron #D4FF3F. Titres Bricolage Grotesque, texte Manrope, logo Montserrat (« ARIAN *STUDIO* », STUDIO en italique).
- **DA « planche » (depuis le 28/11/2026, alignée sur arianstudio.fr)** : thèmes `plan` (fond crème) et `plan-ink` (fond encre), à alterner. Grille de plan, cadre et repères de coupe, étiquette « Planche 0X · Sujet » en haut à droite (`"planche"`), cartouche en bas (`"num"` = n° du Reel), cotes sous les titres (`"cote"`: texte, ou `false`), mot clé en italique surligné citron avec `*mot*`, avant/après en croquis au trait. Les anciens thèmes `ink` / `paper` ne servent plus.
- Contact : arianstudio31@gmail.com · arianstudio.fr
- Hashtags : niveau large (#siteweb #creationsiteweb #agenceweb), cible (#tpe #pme #artisan #petiteentreprise), sujet (#referencementlocal #fichegoogle…), et 1 ou 2 locaux au plus (#hautegaronne #toulouse).
- Légendes au vouvoiement. Mot-clé d'appel à l'action : **SITE** (maquette / audit gratuit).
- Preuves réelles uniquement : Horizon Journal (site animé), PA Nuisibles (site vitrine), le site Arian Studio. Ne jamais inventer de client, de chiffre ni de témoignage. Une maquette n'est jamais présentée comme un client livré.

## Outils
- Metricool : marque `blogId 7888196` (Instagram arianstudioo), fuseau Europe/Paris. Plafond offre gratuite : **20 posts / mois**.
- Hébergement des vidéos : ce dépôt. URL publique d'une vidéo :
  `https://raw.githubusercontent.com/BenjaminPatte31/arian-reel/main/reels/<fichier>.mp4` (Metricool la récupère et la copie chez lui).
- Rendu : `cd engine && npm install` puis `python3 engine/render.py engine/specs/<id>.json` → `reels/<id>.mp4` + `reels/<id>-check.jpg`.
  Le rendu ajoute automatiquement une bande-son originale (engine/audio.py : beat 126 BPM avec mélodie « pluck », impact à 0 s et à chaque carte, whoosh montant, drop avant la carte finale, ~-13 LUFS). Libre de droits, rien à faire. Option : `"music_seed": n` dans la spec pour changer la grille d'accords.
  Types de cartes : `hook`, `lines` (liste ou `num`), `big`, `beforeafter`, `demo` (vidéo dans un faux navigateur : `video`, `url`, `start`), `cta`.

## Rythme (depuis le 29/11/2026)
- **1 Reel par semaine**, préparé chaque samedi pour la semaine suivante, format « voix + sons d'animation, sans musique » (voir `productions/README.md`).
- Benjamin ajoute la musique lui-même dans Instagram et publie à la main : la tâche du samedi ne programme rien dans Metricool, elle livre la vidéo et la légende.
- Mix sur le mois : 40 % démos / avant-après, 30 % conseils, 20 % coulisses, 10 % offre. 20 à 30 s, hook dès la 1re seconde, une idée par Reel.

## Routine hebdomadaire (samedi)
1. Lire `journal.md`, `plan.json` et les stats Metricool des derniers Reels (vues, portée, enregistrements, partages, commentaires) ; noter ce qui marche dans `journal.md`.
2. Choisir UN sujet pour la semaine suivante (varier les piliers, s'appuyer sur ce qui marche), écrire le script : 6 à 9 phrases courtes, au vouvoiement, une par scène.
3. Produire dans `productions/<reel>/` selon `productions/README.md` : voix Kokoro, animation `reel.html` (design nouveau à chaque fois, charte Arian), sons d'animation, **pas de musique**.
4. Contrôler une planche d'images clés avant le rendu complet, puis la vidéo finie (texte, orthographe, cadrage, synchro voix/sous-titres).
5. Copier la vidéo dans `reels/`, commit + push. Ne rien programmer dans Metricool.
6. Livrer à Benjamin : la vidéo, la légende prête à coller (vouvoiement, « Commentez SITE », 8 à 15 hashtags), le jour et l'heure conseillés, et le rappel d'ajouter la musique dans Instagram.

## Historique
- 29/11/2026 : passage à 1 Reel/semaine (samedi), format voix + sons sans musique, publié à la main par Benjamin. Post Metricool du 03/12 passé en brouillon.
- 28/11/2026 : bande-son plus énergique (126 BPM, impact d'ouverture, drop avant le CTA).
- 28/11/2026 : nouvelle DA « planche » (thèmes plan / plan-ink) alignée sur la refonte d'arianstudio.fr ; Reels 11 et 12 refaits.
- 22/11/2026 : ajout de la bande-son automatique ; Reels 07 et 08 refaits avec son.
- 10/11/2026 : lancement. 7 Reels programmés du 10/11 au 24/11.
- 16/11/2026 : Reel 08 (fiche Google) programmé le 26/11. 8 posts en novembre.
