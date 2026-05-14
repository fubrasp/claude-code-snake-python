# Snake 2D — Product Requirements Document

**Version** : 1.0  
**Statut** : Draft  
**Stack** : Python / Desktop  / uv / pygame / pytest / Windows / Git
**Date** : 2026-05-14

---

## 01 — Contexte

Implémentation standalone du jeu Snake classique en Python. Le joueur contrôle un serpent se déplaçant sur une grille fermée, collecte des fruits pour grandir et accumule des points. Le jeu se termine dès que le serpent percute un mur ou son propre corps.

---

## 02 — Objectifs produit

- Offrir une expérience de jeu fluide (≥ 60 fps) sans dépendances externes lourdes
- Couvrir la boucle de jeu complète : démarrage, pause, game over, replay
- Persister le meilleur score entre les sessions
- Code maintenable, structuré en modules distincts

---

## 03 — Périmètre

### Dans le scope

- Fenêtre de jeu avec grille 2D, HUD scores, écrans de menu et game over
- Contrôles clavier (flèches ou WASD)
- Niveaux de difficulté avec vitesses variables
- Effets sonores optionnels via pygame
- Sauvegarde du high score (fichier JSON local)

### Hors scope

- Multijoueur réseau
- Interface web ou mobile
- Classement en ligne / leaderboard distant
- Éditeur de niveaux

---

## 04 — Spécifications techniques

| Paramètre | Valeur |
|---|---|
| Langage | `Python 3.11+` |
| Bibliothèque graphique | `pygame 2.x` |
| Résolution par défaut | `800 × 600 px` |
| Taille d'une cellule | `20 × 20 px` → grille 40 × 30 |
| Framerate cible | `60 fps` |
| Vitesse initiale du serpent | `10 cellules/s` |
| Persistance | JSON local (`~/.snake/scores.json`) |
| Entrée principale | Touches directionnelles + `P` pause, `R` restart, `ESC` menu |

---

## 05 — Exigences fonctionnelles

### REQ-01 `P1` — Boucle de jeu

La boucle de jeu tourne à 60 fps et la vitesse du serpent est indépendante du framerate (tick rate configurable séparément).

### REQ-02 `P1` — Déplacement et direction

Le serpent se déplace case par case. Le changement de direction immédiatement opposée (ex. gauche → droite) est ignoré.

### REQ-03 `P1` — Collision et game over

La collision avec un mur ou avec le corps du serpent déclenche l'état Game Over et stoppe la partie.

### REQ-04 `P1` — Nourriture

La nourriture apparaît sur une cellule aléatoire non occupée par le serpent. Sa collecte incrémente le score et allonge le serpent d'une cellule.

### REQ-05 `P2` — Niveaux de difficulté

Trois niveaux de difficulté modifient la vitesse du serpent :

| Niveau | Vitesse |
|---|---|
| Facile | 6 cellules/s |
| Normal | 10 cellules/s |
| Difficile | 16 cellules/s |

### REQ-06 `P2` — Score et persistance

Le score courant et le meilleur score sont affichés en permanence dans le HUD. Le high score est persisté et rechargé au démarrage.

### REQ-07 `P2` — Pause

La touche `P` bascule l'état pause. Un overlay semi-transparent avec le texte « PAUSE » est affiché. Les inputs sont ignorés pendant la pause sauf `P` et `ESC`.

### REQ-08 `P3` — Effets sonores

Des effets sonores (collecte de nourriture, collision) sont joués si `pygame.mixer` est disponible. Le son peut être désactivé avec `M`.

### REQ-09 `P3` — Accélération progressive

La vitesse augmente progressivement toutes les 5 pommes collectées, plafonnant à la vitesse maximale de la difficulté choisie.

---

## 06 — Architecture modulaire

| Fichier | Responsabilité |
|---|---|
| `main.py` | Point d'entrée, initialisation pygame, boucle principale |
| `game.py` | State machine : `MENU · PLAYING · PAUSED · GAME_OVER` |
| `snake.py` | Entité serpent : position, direction, croissance, collision |
| `food.py` | Génération aléatoire de nourriture, rendu |
| `renderer.py` | Dessin grille, serpent, nourriture, HUD, overlays |
| `score.py` | Gestion score courant, high score, persistance JSON |

---

## 07 — Critères d'acceptation

- Lancement sans erreur avec `python main.py` après `pip install pygame`
- Toutes les collisions (mur + corps) terminent bien la partie
- Aucune perte de frame mesurée à framerate cible sur machine de référence (i5, 8 Go RAM)
- Le high score survit à un redémarrage complet du processus
- La pause gèle effectivement la logique de jeu (position serpent inchangée)

---

## 08 — Non-exigences explicites

La palette graphique, les assets sonores et la police du HUD sont laissés à la discrétion de l'implémentation. Aucune charte visuelle stricte n'est imposée pour cette version.