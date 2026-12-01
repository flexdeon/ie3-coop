# IE3 Coop

Version modifiée de l'émulateur [Azahar](https://github.com/azahar-emu/azahar) (2127.1) pour jouer à **Inazuma Eleven 3 : Les Ogres Attaquent ! (EUR, 3DS)** à deux en ligne.

Aucune ROM n'est fournie : chaque joueur utilise sa propre copie du jeu.

## Fonctions

- **Coop histoire** (menu *Coop IE3*) : chacun lance le jeu chez soi, les touches des deux joueurs sont synchronisées image par image.
  - *Mode libre* : chacun joue sa propre partie.
  - **Ctrl+J** : faire venir son ami dans sa partie (téléportation), puis vous jouez ensemble.
  - **Ctrl+K** : revenir en mode libre.
  - Écran tactile partagé : le premier qui touche garde la main, le geste de l'autre est joué juste après.
- **Match 1v1** : le mode match en communication locale du jeu, passé par Internet, avec une **sauvegarde 1v1 séparée** (100 joueurs niveau 99, techniques au max, objets ×99). La sauvegarde normale n'est jamais modifiée.
- **Mises à jour automatiques** : `Lancer IE3 Coop.bat` installe la dernière version publiée avant de lancer le jeu (le dossier `user` n'est jamais touché).

## Installation

1. Télécharger `IE3_Coop_App.zip` dans la [dernière release](https://github.com/flexdeon/ie3-coop/releases/latest) et le décompresser.
2. Lancer `Lancer IE3 Coop.bat` (autoriser le pare-feu Windows au premier lancement).
3. Tout est expliqué dans `LISEZ-MOI.txt`.

Pour jouer à distance, le plus simple est [Tailscale](https://tailscale.com) chez les deux joueurs.

## Code source

- `ie3_coop.patch` : toutes les modifications, à appliquer sur les sources *azahar-unified-source-2127.1* (release officielle d'Azahar).
- `tools/gen_save_1v1.py` : générateur de la sauvegarde 1v1. Il s'appuie sur les données joueurs d'[Inazuma Eleven Toolbox](https://github.com/SwareJonge/Inazuma-Eleven-Toolbox).
- `tools/publier_mise_a_jour.ps1` : script de publication d'une nouvelle version.

## Licence

GPLv3 ou ultérieure, comme Azahar.
