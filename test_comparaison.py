
from grid import Grille
from metrics import comparer_algorithmes, enregistrer_resultats_csv

nb_tests = 5

total_bfs_temps = 0
total_astar_temps = 0

total_bfs_explores = 0
total_astar_explores = 0

for i in range(nb_tests):

    grille = Grille(20, 20)
    grille.generer_obstacles_aleatoires()
    print("Départ libre :", grille.est_libre((0, 0)))
    print("Arrivée libre :", grille.est_libre((19, 19)))

    depart = (0, 0)
    arrivee = (19, 19)

    resultats = comparer_algorithmes(
        grille, depart, arrivee
    )
    enregistrer_resultats_csv(resultats, i + 1)

    bfs = resultats["BFS"]
    astar = resultats["A*"]

    print("\n===== GRILLE", i + 1, "=====")

    print("BFS :", bfs["temps"], "s",
          "| Cases :", bfs["explores"],
          "| Longueur :", bfs["longueur"])

    print("A* :", astar["temps"], "s",
          "| Cases :", astar["explores"],
          "| Longueur :", astar["longueur"])

    total_bfs_temps += bfs["temps"]
    total_astar_temps += astar["temps"]

    total_bfs_explores += bfs["explores"]
    total_astar_explores += astar["explores"]


print("\n===== MOYENNES =====")

print("BFS :")
print("Temps moyen :", total_bfs_temps / nb_tests)
print("Cases explorées :", total_bfs_explores / nb_tests)

print("\nA* :")
print("Temps moyen :", total_astar_temps / nb_tests)
print("Cases explorées :", total_astar_explores / nb_tests)
