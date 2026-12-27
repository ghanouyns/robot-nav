import tracemalloc
def mesurer_recherche_limitee(fonction, grille, depart, arrivee,limite_temps=0.06):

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

def mesurer_memoire(fonction, grille, depart, arrivee):
    tracemalloc.start()

    resultat = fonction(grille, depart, arrivee)

    courant, maximum = tracemalloc.get_traced_memory()

    tracemalloc.stop()

    return resultat, maximum / 1024