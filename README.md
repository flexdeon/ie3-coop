# IE3 Coop

Version modifiée de l'émulateur [Azahar](https://github.com/azahar-emu/azahar) (2127.1) pour jouer à deux en ligne à **Inazuma Eleven 3 : Les Ogres Attaquent ! (EUR, 3DS)** et à **Inazuma Eleven GO Chrono Stones Thunderflash (EUR, 3DS)**. Au lancement, une fenêtre permet de choisir le jeu.

Aucune ROM n'est fournie : chaque joueur utilise sa propre copie du jeu.

## Fonctions

- **Coop histoire** (menu *Coop IE3*) : chacun lance le jeu chez soi, les touches des deux joueurs sont synchronisées image par image.
  - *Mode libre* : chacun joue sa propre partie.
  - **Ctrl+J** : faire venir son ami dans sa partie (téléportation), puis vous jouez ensemble.
  - **Ctrl+K** : revenir en mode libre.
  - **Deux doigts en même temps pendant les matchs** (mode ensemble) : chacun trace le chemin de son joueur ou fait sa passe en même temps que l'autre. Le contrôleur tactile du match est exécuté une fois par joueur, avec un état de geste séparé ; les champs partagés (minuterie de la caméra…) restent communs (petite routine ARM ajoutée en mémoire par l'émulateur, aucune ROM modifiée).
  - **Vitesse du jeu partagée** : menu *Coop IE3 > Vitesse du jeu* (100 % à Maximum, Ctrl+Haut / Ctrl+Bas), appliquée chez les deux joueurs en même temps.
  - Ailleurs (menus, boutons des duels) : écran tactile partagé, le premier qui touche garde la main, le geste de l'autre est joué juste après.
- **Match 1v1** : le mode match en communication locale du jeu, passé par Internet, avec une **sauvegarde 1v1 séparée** : partie terminée (après-jeu débloqué), 100 joueurs niveau 99, techniques au max, objets ×99. La sauvegarde normale n'est jamais modifiée.
  - **Choisir ses joueurs** : menu *Coop IE3 > Match 1v1 : choisir mes 100 joueurs…* — les 2355 joueurs du jeu, recherche par nom, 100 maximum (limite de la sauvegarde du jeu). Les joueurs ajoutés sont niveau 99 avec leurs techniques au max.
- **Mises à jour automatiques** : `Lancer IE3 Coop.bat` installe la dernière version publiée avant de lancer le jeu (le dossier `user` n'est jamais touché).

## Chrono Stones

- Match 1v1 avec une sauvegarde séparée de partie terminée : 336 joueurs niveau 99 (le maximum), choix parmi les 1567 joueurs du jeu.
- Règle du jeu : l'« index » d'un joueur vaut (compteur << 16) | case ; la case (12 bits bas) doit être inférieure à la capacité de l'effectif (112 au chapitre 1, 336 en fin de jeu), sinon le joueur est ignoré.
- Sauvegarde `game.ie` chiffrée (XORShift Level-5 + CRC32 des données chiffrées) : `tools/cs_save.py`, et `tools/gen_cs_1v1.py` pour la sauvegarde 1v1 et la liste des joueurs (données d'[InazumaElevenSaveEditor](https://github.com/Tiniifan/InazumaElevenSaveEditor)).
- Les deux doigts simultanés en match ne concernent qu'IE3.

## Installation

1. Télécharger `IE3_Coop_App.zip` dans la [dernière release](https://github.com/flexdeon/ie3-coop/releases/latest) et le décompresser.
2. Lancer `Lancer IE3 Coop.bat` (autoriser le pare-feu Windows au premier lancement).
3. Tout est expliqué dans `LISEZ-MOI.txt`.

Pour jouer à distance : l'hôte reçoit un **code** (ex. `K7M2QX`) et son ami le tape, rien à installer (STUN + perçage NAT, adresses échangées chiffrées via ntfy.sh). En secours (4G/5G, réseau très fermé) : [Tailscale](https://tailscale.com) et l'adresse IP.

## Code source

- `ie3_coop.patch` : toutes les modifications, à appliquer sur les sources *azahar-unified-source-2127.1* (release officielle d'Azahar).
- `tools/gen_save_1v1_v2.py` : générateur de la sauvegarde 1v1 (à partir d'une sauvegarde de partie terminée) et de la liste des joueurs du sélecteur. Il s'appuie sur les données joueurs d'[Inazuma Eleven Toolbox](https://github.com/SwareJonge/Inazuma-Eleven-Toolbox). (`gen_save_1v1.py` : ancien générateur.)
- `tools/ie3_two_touch_tramp.py` : source de la routine ARM des deux points tactiles (assemblée avec Keystone).
- `tools/publier_mise_a_jour.ps1` : script de publication d'une nouvelle version.

## Licence

GPLv3 ou ultérieure, comme Azahar.
