
import time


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
