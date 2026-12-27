
from collections import deque
import heapq
import time

def reconstruct(parent, arrivee):

    chemin = []
    courant = arrivee

    while courant is not None:
        chemin.append(courant)
        courant = parent[courant]

    chemin.reverse()

    return chemin

def bfs(grille, depart, arrivee):

    if not grille.est_libre(depart) or not grille.est_libre(arrivee):
        return None, 0
    
    file = deque([depart])

    visites = {depart}

    parent = {depart: None}

    nb_explores = 0

    while file:

        courant = file.popleft()

        nb_explores += 1

        if courant == arrivee:
            chemin = reconstruct(parent, arrivee)
            return chemin, nb_explores

        for voisin in grille.voisins(courant):

            if voisin not in visites:

                visites.add(voisin)

                parent[voisin] = courant
                
                file.append(voisin)

    return None, nb_explores

def bfs_limite_temps(grille, depart, arrivee, limite_temps=0.06):

    debut = time.perf_counter()

    if not grille.est_libre(depart) or not grille.est_libre(arrivee):
        return None, 0, 0, "introuvable"

    file = deque([depart])

    visites = {depart}

    parent = {depart: None}

    nb_explores = 0

    while file:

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

            chemin = reconstruct(parent, arrivee)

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

def heuristique(a, b):
    
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def astar(grille, depart, arrivee):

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
            chemin = reconstruct(parent, arrivee)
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

def astar_limite_temps(grille, depart, arrivee, limite_temps=0.06):

    debut = time.perf_counter()

    if not grille.est_libre(depart) or not grille.est_libre(arrivee):
        return None, 0, 0, "introuvable"

    file = []

    heapq.heappush(
        file,
        (heuristique(depart, arrivee), 0, depart)
    )

    parent = {depart: None}
    cout = {depart: 0}

    nb_explores = 0

    while file:

        temps_ecoule = time.perf_counter() - debut

        if temps_ecoule >= limite_temps:
            return None, nb_explores, temps_ecoule, "temps_depasse"

        _, _, courant = heapq.heappop(file)

        nb_explores += 1

        if courant == arrivee:
            chemin = reconstruct(parent, arrivee)

            temps_ecoule = time.perf_counter() - debut

            return chemin, nb_explores, temps_ecoule, "trouve"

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