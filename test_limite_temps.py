from grid import Grille
from metrics import comparer_algorithmes_limites

grille = Grille(5, 5)

# Bloquer toute la ligne centrale
for colonne in range(5):
    grille.ajouter_obstacle((2, colonne))

depart = (0, 0)
arrivee = (4, 4)

resultats = comparer_algorithmes_limites(
    grille, depart, arrivee, 1.0
)

for algorithme, resultat in resultats.items():

    print("\n", algorithme)
    print("Statut :", resultat["statut"])
    print("Temps :", resultat["temps"], "s")
    print("Cases explorées :", resultat["explores"])
    print("Longueur :", resultat["longueur"])