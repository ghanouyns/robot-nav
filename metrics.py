
import time
import csv
import os

def mesurer_recherche(fonction, grille, depart, arrivee):
    debut = time.perf_counter()

    chemin, nb_explores = fonction(grille, depart, arrivee)

    temps_ecoule = time.perf_counter() - debut

    if chemin is None:
        longueur = 0
    else:
        longueur = len(chemin) - 1

    return {
        "temps": temps_ecoule,
        "explores": nb_explores,
        "longueur": longueur,
        "chemin": chemin
    }


def mesurer_recherche_limitee(fonction, grille, depart, arrivee,
                              limite_temps=1.0):

    chemin, nb_explores, temps_ecoule, statut = fonction(
        grille, depart, arrivee, limite_temps
    )

    if chemin is None:
        longueur = 0
    else:
        longueur = len(chemin) - 1

    return {
        "temps": temps_ecoule,
        "explores": nb_explores,
        "longueur": longueur,
        "chemin": chemin,
        "statut": statut
    }

def comparer_algorithmes_limites(grille, depart, arrivee,
                                 limite_temps=1.0):

    from search import bfs_limite_temps, astar_limite_temps

    resultat_bfs = mesurer_recherche_limitee(
        bfs_limite_temps,
        grille,
        depart,
        arrivee,
        limite_temps
    )

    resultat_astar = mesurer_recherche_limitee(
        astar_limite_temps,
        grille,
        depart,
        arrivee,
        limite_temps
    )

    return {
        "BFS": resultat_bfs,
        "A*": resultat_astar
    }
def enregistrer_resultats_csv(resultats, numero_grille,
                              fichier="mesures.csv"):

    existe = os.path.exists(fichier)

    with open(fichier, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)

        if not existe:
            writer.writerow([
                "Grille",
                "Algorithme",
                "Temps",
                "Cases_explorees",
                "Longueur",
                "Statut"
            ])

        for algorithme, resultat in resultats.items():

            if resultat["chemin"] is None:
                statut = "introuvable"
            else:
                statut = "trouve"

            writer.writerow([
                numero_grille,
                algorithme,
                resultat["temps"],
                resultat["explores"],
                resultat["longueur"],
                statut
            ])