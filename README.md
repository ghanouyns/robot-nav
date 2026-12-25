# Robot navigateur

## 1. Présentation du projet

**Robot navigateur** est un projet développé en Python dont l'objectif est de simuler la navigation d'un robot dans une grille de dimensions 60 × 60. Le robot doit trouver un chemin entre une position de départ et une position d'arrivée tout en évitant les obstacles présents dans son environnement.

Le projet permet d'étudier et de comparer plusieurs algorithmes de recherche de chemin, notamment BFS et A*, ainsi que leurs versions limitées dans le temps.

## 2. Objectifs

Les principaux objectifs du projet sont :

- Implémenter des algorithmes de recherche de chemin.
- Permettre au robot de se déplacer dans une grille contenant des obstacles.
- Comparer les performances des algorithmes BFS et A*.
- Étudier l'influence des obstacles sur la navigation.
- Mesurer le temps d'exécution et les performances des algorithmes.
- Proposer une interface graphique simple pour visualiser la navigation du robot.

## 3. Fonctionnalités principales

Le programme propose les fonctionnalités suivantes :

- Création d'une grille de navigation de 60 × 60 cases.
- Définition d'une position initiale et d'une position finale.
- Gestion des obstacles dans l'environnement.
- Recherche d'un chemin avec l'algorithme BFS.
- Recherche d'un chemin avec l'algorithme A*.
- Exécution de versions limitées dans le temps des algorithmes.
- Visualisation du déplacement du robot à travers une interface graphique.
- Évaluation et comparaison des performances des algorithmes.

## 4. Algorithmes utilisés

### 4.1. BFS (Breadth-First Search)

BFS est un algorithme de recherche en largeur. Il explore les cases voisines progressivement, niveau par niveau, jusqu'à atteindre la destination.

Dans une grille où les déplacements ont tous le même coût, BFS permet de trouver un chemin optimal, c'est-à-dire un chemin contenant le nombre minimal de déplacements.

### 4.2. A* (A-Star)

A* est un algorithme de recherche informée qui utilise une fonction d'évaluation composée de deux éléments :

- Le coût réel du chemin parcouru.
- Une estimation de la distance restante jusqu'à la destination.

Dans ce projet, l'heuristique utilisée est la distance de Manhattan.

A* permet généralement d'explorer moins de cases que BFS grâce à son orientation vers la destination.

### 4.3. Versions limitées dans le temps

Le projet comprend également des versions de BFS et A* qui disposent d'une limite de temps d'exécution.

Cette fonctionnalité permet d'observer le comportement des algorithmes lorsque le temps disponible pour la recherche est limité.

## 5. Environnement technique

Le projet utilise les technologies suivantes :

| Technologie | Utilisation |
|---|---|
| Python | Langage de programmation |
| Tkinter | Création de l'interface graphique |
| PyInstaller | Génération du fichier exécutable |
| Git | Gestion des versions |
| GitHub | Hébergement du projet |

## 6. Structure du projet

```text
robot-nav/
│
├── main.py
├── grid.py
├── search.py
├── ui.py
├── config.py
├── metrics.py
│
├── tests/
│   └── test_search.py
│
├── dist/
│   └── Robot navigateur.exe
│
├── Robot navigateur.spec
├── README.md
└── .gitignore
```

### Description des fichiers

- `main.py` : point d'entrée principal du programme.
- `grid.py` : gestion de la grille de navigation.
- `search.py` : implémentation des algorithmes de recherche.
- `ui.py` : gestion de l'interface graphique.
- `config.py` : configuration générale du projet.
- `metrics.py` : gestion des mesures et des performances.
- `tests/test_search.py` : tests unitaires des algorithmes.
- `dist/` : contient le programme exécutable.
- `Robot navigateur.spec` : configuration de PyInstaller.

## 7. Installation et exécution

### Prérequis

Avant de lancer le projet, il faut disposer de Python installé sur son ordinateur.

### Lancer le programme

1. Cloner le dépôt GitHub :

```bash
git clone https://github.com/ghanouyns/robot-nav.git
```

2. Accéder au dossier du projet :

```bash
cd robot-nav
```

3. Exécuter le programme :

```bash
python main.py
```

## 8. Exécution des tests

Pour vérifier le fonctionnement des algorithmes, exécuter la commande suivante depuis le dossier principal :

```bash
python -m unittest discover -s tests
```

Le projet contient 17 tests unitaires permettant de vérifier différents comportements des algorithmes de recherche.

## 9. Version exécutable

Une version exécutable du programme est disponible dans le dossier `dist`.

Fichier :

```text
dist/Robot navigateur.exe
```

Cette version permet de lancer l'application sans exécuter directement le code Python.

## 10. Conclusion

Ce projet nous a permis de mettre en pratique les notions de recherche de chemin et d'algorithmique à travers la navigation d'un robot dans une grille.

L'implémentation de BFS et A* permet de comprendre les différences entre la recherche non informée et la recherche informée. La comparaison de leurs performances permet également de mieux comprendre leur comportement dans un environnement contenant des obstacles.

Enfin, la réalisation de l'interface graphique facilite la visualisation des résultats et rend le fonctionnement du système plus compréhensible.

## 11. Dépôt GitHub

Le code source du projet est disponible sur GitHub :

[https://github.com/ghanouyns/robot-nav](https://github.com/ghanouyns/robot-nav)

**Branche principale :** `main`  
**Autre branche :** `final-final`
