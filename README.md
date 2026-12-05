# 10984 Releases — Site statique hors-ligne

<!-- bloc-github:debut -->
> 📦 **Dépôt GitHub de la collection « 10984_Releases »** — fichiers texte uniquement ; les médias restent sur le site.

- 🌐 **Site en ligne** : <https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/10984_Releases/index.html>
- 💾 **En local** : copiez le dossier complet (avec les médias) et double-cliquez sur `index.html`.

## 📁 Contenu du dossier

| Dossier | Contenu (premier niveau) |
|---|---|
| racine | HTML : 1 · sous-dossiers (non versionnés) : 3 |
| `_build/` | code : 2 |
| `image/` | HTML : 1 · sous-dossiers (non versionnés) : 12 |
| `musique/` | HTML : 1 · audio : 7 |

## 🚫 Ce que ce dépôt GitHub contient (et ne contient pas)

- Seuls les **fichiers texte** (HTML, CSS, JS, JSON, Markdown, TXT, scripts) de la racine et des sous-dossiers directs sont versionnés, 10 Mo maximum par fichier.
- **Ne sont pas versionnés** : images, audio, vidéos, polices, curseurs, PDF et ebooks, archives, exécutables, ainsi que tous les sous-dossiers de 2e niveau et plus.
- Un clone du dépôt ne contient donc pas les médias : la consultation complète se fait en ligne ou avec une copie locale du dossier.
<!-- bloc-github:fin -->


Site statique généré automatiquement. Tout est navigable hors-ligne depuis le système de fichiers.

## Ouverture locale

Double-cliquez sur `index.html` à la racine du dossier.

## Structure

```
/index.html                    — accueil racine
/image/index.html              — hub des années
/image/<année>/index.html      — hub de l'année (240 / 96 + stray)
/image/<année>/240/            — galerie paginée (icônes 240×240)
/image/<année>/96/             — galerie paginée (icônes 96×96)
/image/2024_Releases766/       — galerie paginée plate
/musique/index.html            — lecteur audio
```

## Fonctionnalités

- **Trois menus centrés** : menu principal (11 entrées vers le site Pascal Delfosse), menu social (5 réseaux), barre d’outils (4 boutons).
- **Lightbox** : clic sur une image, navigation ←/→, fermeture Échap.
- **Lecteur musical** persistant : ouvre `/musique/index.html` dans une fenêtre 480×380.
- **Mode clair / sombre** persisté dans `localStorage`.
- **Cycle 5 polices** (Calligraphie, Courier, Georgia, Trebuchet, Verdana) persisté dans `localStorage`.
- **Pagination** : 50 médias par page, navigation Précédent / numéros / Suivant.

## Ressources externes

Les CSS/JS distants de `filedn.eu` enrichissent le rendu, mais leur échec est silencieux (`onerror="this.remove()"`). Le site reste fonctionnel hors-ligne.

## Table de mapping du menu principal

Vérification HTTP effectuée au moment de la génération.

| Label | URL retenue | Statut HTTP | Source |
|-------|-------------|-------------|--------|
| Accueil | <https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/index.html> | 200 | racine |
| Menu Rapide | <https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/index.html> | 200 | fallback racine (aucun match index_links.js) |
| Aleatoire | <https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/sitealeatoire/index.html> | 200 | match index_links.js |
| Mes Bannieres | <https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/Les_Bannieres_De_Pascal/index.html> | 200 | match index_links.js |
| Musique Pascal | <https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/La_Musique_Libre/index.html> | 200 | match index_links.js |
| Menu Sociaux | <https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/menusociaux/index.html> | 200 | match index_links.js |
| Mon Arts | <https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/Les_Toiles_De_Pascal/index.html> | 200 | match index_links.js |
| Video en ligne | <https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/Video_En_Ligne/index.html> | 200 | match index_links.js |
| Clips Video | <https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/clipenligne/index.html> | 200 | match index_links.js |
| Folie De Pascal | <https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/Index_De_Folie_De_Pascal/index.html> | 200 | match index_links.js |
| Illution Optique | <https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/300_illusions_Optiques/index.html> | 200 | match index_links.js |

## Curseurs Windows

Pour les fichiers `.cur` et `.ani` : clic droit → *Enregistrer la cible sous…* puis installation via Paramètres Windows → Périphériques → Souris → Options supplémentaires → Pointeurs → Parcourir.

## Récapitulatif chiffré

- Pages HTML produites : **247**
- Médias indexés : **10996**
- Collections (dossiers indexés) : **37**
