
from collections import deque
import heapq
import time

# ==================================================
# Reconstruction du chemin
# ==================================================

def reconstruct(parent, depart, arrivee):
    """
    Reconstruit le chemin entre le départ et l'arrivée
    en utilisant le dictionnaire parent.
    """

    chemin = []
    courant = arrivee

    while courant is not None:
        chemin.append(courant)
        courant = parent[courant]

    chemin.reverse()

    return chemin


# ==================================================
# BFS : Breadth-First Search
# ==================================================

def bfs(grille, depart, arrivee):
    """
    Recherche un chemin avec l'algorithme BFS.

    Paramètres :
        grille  : objet Grille
        depart  : tuple (ligne, colonne)
        arrivee : tuple (ligne, colonne)

    Retour :
        (chemin, nb_explores) si un chemin existe.
        (None, nb_explores) sinon.
    """

    # Vérifier que le départ et l'arrivée sont libres
    if not grille.est_libre(depart) or not grille.est_libre(arrivee):
        return None, 0

    # Initialiser la file FIFO
    file = deque([depart])

    # Ensemble des cases déjà visitées
    visites = {depart}

    # Dictionnaire pour mémoriser les parents
    parent = {depart: None}

    # Compteur des cases explorées
    nb_explores = 0

    # Parcours de la grille
    while file:

        # Récupérer la première case de la file
        courant = file.popleft()

        # Incrémenter le nombre de cases explorées
        nb_explores += 1

        # Vérifier si on a atteint l'arrivée
        if courant == arrivee:
            chemin = reconstruct(parent, depart, arrivee)
            return chemin, nb_explores

        # Parcourir les voisins de la case actuelle
        for voisin in grille.voisins(courant):

            # Vérifier si le voisin n'a pas déjà été visité
            if voisin not in visites:

                # Marquer le voisin comme visité
                visites.add(voisin)

                # Mémoriser son parent
                parent[voisin] = courant

                # Ajouter le voisin à la fin de la file
                file.append(voisin)

    # Aucun chemin trouvé
    return None, nb_explores


# ==================================================
# BFS avec limite de temps
# ==================================================

def bfs_limite_temps(grille, depart, arrivee, limite_temps=1.0):

    debut = time.perf_counter()

    # Vérifier le départ et l'arrivée
    if not grille.est_libre(depart) or not grille.est_libre(arrivee):
        return None, 0, 0, "introuvable"

    # Initialisation
    file = deque([depart])

    visites = {depart}

    parent = {depart: None}

    nb_explores = 0

    while file:

        # Vérifier la limite de temps
        temps_ecoule = time.perf_counter() - debut

        if temps_ecoule >= limite_temps:

            return (
                None,
                nb_explores,
                temps_ecoule,
                "temps_depasse"
            )

        courant = file.popleft()

        nb_explores += 1

        # Arrivée trouvée
        if courant == arrivee:

            chemin = reconstruct(parent, depart, arrivee)

            temps_ecoule = time.perf_counter() - debut

            return (
                chemin,
                nb_explores,
                temps_ecoule,
                "trouve"
            )

        # Explorer les voisins
        for voisin in grille.voisins(courant):

            if voisin not in visites:

                visites.add(voisin)

                parent[voisin] = courant

                file.append(voisin)

    temps_ecoule = time.perf_counter() - debut

    return None, nb_explores, temps_ecoule, "introuvable"



# ==================================================
# A* : A-Star Search
# ==================================================

def heuristique(a, b):
    """
    Distance de Manhattan entre deux cases.
    """
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def astar(grille, depart, arrivee):
    """
    Recherche le chemin avec l'algorithme A*.

    Retour :
        (chemin, nb_explores) si un chemin existe.
        (None, nb_explores) sinon.
    """

    if not grille.est_libre(depart) or not grille.est_libre(arrivee):
        return None, 0

    file = []
    heapq.heappush(file, (heuristique(depart, arrivee), 0, depart))

    parent = {depart: None}
    cout = {depart: 0}

    nb_explores = 0

    while file:

        _, _, courant = heapq.heappop(file)

        nb_explores += 1

        if courant == arrivee:
            chemin = reconstruct(parent, depart, arrivee)
            return chemin, nb_explores

        for voisin in grille.voisins(courant):

            nouveau_cout = cout[courant] + 1

            if voisin not in cout or nouveau_cout < cout[voisin]:

                cout[voisin] = nouveau_cout
                parent[voisin] = courant

                priorite = nouveau_cout + heuristique(voisin, arrivee)

                heapq.heappush(
                    file,
                    (priorite, heuristique(voisin, arrivee), voisin)
                )

    return None, nb_explores
# ==================================================
# A* avec limite de temps
# ==================================================

def astar_limite_temps(grille, depart, arrivee, limite_temps=1.0):

    debut = time.perf_counter()

    # Vérifier le départ et l'arrivée
    if not grille.est_libre(depart) or not grille.est_libre(arrivee):
        return None, 0, 0, "introuvable"

    # Initialisation
    file = []

    heapq.heappush(
        file,
        (heuristique(depart, arrivee), 0, depart)
    )

    parent = {depart: None}
    cout = {depart: 0}

    nb_explores = 0

    while file:

        # Vérifier la limite de temps
        temps_ecoule = time.perf_counter() - debut

        if temps_ecoule >= limite_temps:
            return None, nb_explores, temps_ecoule, "temps_depasse"

        _, _, courant = heapq.heappop(file)

        nb_explores += 1

        # Arrivée trouvée
        if courant == arrivee:
            chemin = reconstruct(parent, depart, arrivee)

            temps_ecoule = time.perf_counter() - debut

            return chemin, nb_explores, temps_ecoule, "trouve"

        # Explorer les voisins
        for voisin in grille.voisins(courant):

            nouveau_cout = cout[courant] + 1

            if voisin not in cout or nouveau_cout < cout[voisin]:

                cout[voisin] = nouveau_cout
                parent[voisin] = courant

                priorite = nouveau_cout + heuristique(voisin, arrivee)

                heapq.heappush(
                    file,
                    (priorite, heuristique(voisin, arrivee), voisin)
                )

    temps_ecoule = time.perf_counter() - debut

    return None, nb_explores, temps_ecoule, "introuvable"