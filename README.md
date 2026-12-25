\# Robot navigateur — Navigation dans une grille



\## Présentation du projet



Ce projet consiste à développer une simulation d'un robot capable de naviguer dans une grille de 60 × 60 cases afin d'atteindre une destination en évitant les obstacles.



Le projet est développé en \*\*Python\*\* avec une interface graphique \*\*Tkinter\*\*.



\## Objectifs



\- Simuler le déplacement d'un robot dans une grille.

\- Trouver un chemin entre une position de départ et une destination.

\- Éviter les obstacles fixes et mobiles.

\- Comparer les performances de plusieurs algorithmes de recherche.

\- Mesurer le temps d'exécution et le nombre de cases explorées.



\## Fonctionnalités



\- Grille de navigation de 60 × 60.

\- Départ par défaut : `(0, 0)`.

\- Arrivée par défaut : `(59, 59)`.

\- Génération et déplacement des obstacles.

\- Animation du déplacement du robot.

\- Recherche de chemin avec BFS et A\*.

\- Versions limitées dans le temps des algorithmes.

\- Mesure et comparaison des performances.



\## Algorithmes utilisés



\### 1. BFS (Breadth-First Search)



Parcours en largeur permettant de trouver un chemin optimal dans une grille non pondérée.



\### 2. A\* (A-Star)



Algorithme de recherche utilisant une heuristique de Manhattan pour guider la recherche vers la destination.



\### 3. Comparaison des performances



Les algorithmes sont comparés selon :

\- Le temps d'exécution.

\- Le nombre de cases explorées.

\- La longueur du chemin trouvé.



Une limite de temps de 0,5 seconde est utilisée pour les versions limitées.



\## Organisation du projet



```text

robot-nav/

│

├── main.py

├── config.py

├── grid.py

├── search.py

├── ui.py

├── metrics.py

├── tests/

│   └── test\_search.py

│

├── dist/

│   └── Robot navigateur.exe

│

├── Robot navigateur.spec

└── README.md

```



\## Installation et exécution



\### Prérequis



\- Python installé.

\- Tkinter disponible avec Python.



\### Lancer le projet



```bash

python main.py

```



\### Exécuter les tests



```bash

python -m unittest discover -s tests

```



\## Exécutable Windows



Une version exécutable du projet est disponible dans :



```text

dist/Robot navigateur.exe

```



Il est possible de lancer cette version directement sous Windows sans exécuter manuellement le code Python.



\## Tests



Le projet comporte \*\*17 tests unitaires\*\* permettant de vérifier le fonctionnement des algorithmes de recherche et les différents cas de navigation.



\## Technologies utilisées



\- Python

\- Tkinter

\- Git

\- GitHub

\- PyInstaller



\## Auteur



Projet universitaire — Navigation d'un robot avec des algorithmes de recherche.



\---



\*\*Version finale du projet :\*\* `final-final`  

\*\*Branche principale :\*\* `main`

