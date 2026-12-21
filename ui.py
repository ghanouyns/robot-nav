
import tkinter as tk
import config

from grid import Grille

from search import bfs_limite_temps, astar_limite_temps
from metrics import mesurer_recherche_limitee

import random


class Application:

    def __init__(self):

        # ==============================
        # 1. Créer la grille
        # ==============================

        self.grille = Grille()

        # Variables pour stocker le chemin et les mesures
        self.chemin = None
        self.chemin_bfs = None
        self.chemin_astar = None

        self.nb_explores = 0
        self.longueur_chemin = 0

        self.robot = None
        self.tick = 0

        self.robot_demarre = False
        self.niveau2_actif = False

        # Variables du niveau 3
        self.niveau3_prepare = False
        self.niveau3_actif = False
        self.niveau3_comparaison_active = False

        self.id_after = None
        self.temps = 0

        # ==============================
        # 2. Créer la fenêtre
        # ==============================

        self.fenetre = tk.Tk()
        self.fenetre.title(config.TITRE_FENETRE)

        # ==============================
        # 3. Créer le Canvas
        # ==============================

        largeur = (
            config.NB_COLONNES * config.TAILLE_CASE
            + 2 * config.MARGE
        )

        hauteur = (
            config.NB_LIGNES * config.TAILLE_CASE
            + 2 * config.MARGE
        )

        self.canvas = tk.Canvas(
            self.fenetre,
            width=largeur,
            height=hauteur,
            bg=config.COULEUR_FOND
        )

        self.canvas.pack(side=tk.LEFT, padx=10, pady=10)

        # ==============================
        # 4. Créer le panneau de boutons
        # ==============================

        self.panneau = tk.Frame(
            self.fenetre,
            width=config.LARGEUR_PANNEAU
        )

        self.panneau.pack(
            side=tk.RIGHT,
            fill=tk.Y,
            padx=10,
            pady=10
        )

        self.panneau.pack_propagate(False)

        # Bouton Lancer
        bouton_lancer = tk.Button(
            self.panneau,
            text="Lancer",
            command=self.lancer
        )

        bouton_lancer.pack(fill=tk.X, pady=5)

        # Bouton Réinitialiser
        bouton_reset = tk.Button(
            self.panneau,
            text="Réinitialiser",
            command=self.reinitialiser
        )

        bouton_reset.pack(fill=tk.X, pady=5)

        # Bouton Générer des obstacles
        bouton_aleatoire = tk.Button(
            self.panneau,
            text="Générer obstacles",
            command=self.generer_obstacles
        )

        bouton_aleatoire.pack(fill=tk.X, pady=5)

        # Bouton niveau 2
        bouton_niveau2 = tk.Button(
            self.panneau,
            text="Niveau 2 : obstacles mobiles",
            command=self.lancer_niveau2
        )

        bouton_niveau2.pack(fill=tk.X, pady=5)

        # Bouton niveau 3
        bouton_niveau3 = tk.Button(
            self.panneau,
            text="Niveau 3 : comparer BFS et A*",
            command=self.comparer
        )

        bouton_niveau3.pack(fill=tk.X, pady=5)

        # ==============================
        # 5. Affichage des mesures
        # ==============================

        self.label_explores = tk.Label(
            self.panneau,
            text="Cases explorées : 0"
        )

        self.label_explores.pack(pady=10)

        self.label_longueur = tk.Label(
            self.panneau,
            text="Longueur du chemin : 0"
        )

        self.label_longueur.pack(pady=5)

        self.label_resultat = tk.Label(
            self.panneau,
            text="En attente...",
            font=("Arial", 9),
            wraplength=config.LARGEUR_PANNEAU - 20,
            justify="left",
            anchor="w"
        )

        self.label_resultat.pack(pady=10, fill=tk.X)

        self.label_temps = tk.Label(
            self.panneau,
            text="Temps : 0.000 s"
        )

        self.label_temps.pack(pady=5)

        # ==============================
        # 6. Gérer les clics de souris
        # ==============================

        self.canvas.bind(
            "<Button-1>",
            self.au_clic
        )

        # Premier dessin
        self.dessiner()

    # ==========================================
    # Convertir les pixels en coordonnées de case
    # ==========================================

    def case_depuis_pixels(self, x, y):

        if x < config.MARGE or y < config.MARGE:
            return None

        if x >= config.MARGE + self.grille.colonnes * config.TAILLE_CASE:
            return None

        if y >= config.MARGE + self.grille.lignes * config.TAILLE_CASE:
            return None

        colonne = (x - config.MARGE) // config.TAILLE_CASE
        ligne = (y - config.MARGE) // config.TAILLE_CASE

        return (ligne, colonne)

    # ==========================================
    # Gérer le clic de souris
    # ==========================================

    def au_clic(self, event):

        case = self.case_depuis_pixels(event.x, event.y)

        if case is None:
            return

        if case == self.grille.depart or case == self.grille.arrivee:
            return

        if case == self.robot:
            return

        # Retirer ou ajouter un obstacle
        if case in self.grille.obstacles:
            self.grille.retirer_obstacle(case)
        else:
            self.grille.ajouter_obstacle(case)

        # Pendant une comparaison ou une navigation dynamique,
        # les chemins seront recalculés au prochain cycle.
        if not self.niveau3_comparaison_active and not self.niveau3_actif:

            self.chemin = None
            self.chemin_bfs = None
            self.chemin_astar = None

            self.niveau3_prepare = False

        self.nb_explores = 0
        self.longueur_chemin = 0
        self.temps = 0

        self.label_resultat.config(
            text="Environnement modifié !"
        )

        self.mettre_a_jour_mesures()
        self.dessiner()

    # ==========================================
    # Lancer l'algorithme
    # ==========================================

    def lancer(self):

        # Éviter de lancer plusieurs animations
        if self.niveau3_actif:
            return

        # Vérifier si le robot est déjà arrivé
        if self.robot == self.grille.arrivee:
            self.label_resultat.config(
                text="Robot arrivé ! Cliquez sur Réinitialiser pour recommencer."
            )
            return

        # Niveau 3 : démarrer le robot avec A*
        if self.niveau3_prepare:

            # Arrêter la comparaison dynamique
            if self.id_after is not None:
                self.fenetre.after_cancel(self.id_after)
                self.id_after = None

            self.niveau3_comparaison_active = False
            self.niveau3_prepare = False
            self.niveau3_actif = True

            self.niveau2_actif = False
            self.robot_demarre = True

            # Faire disparaître le chemin BFS
            self.chemin_bfs = None

            # Le robot commence au départ
            self.robot = self.grille.depart
            self.tick = 0

            self.chemin = None

            self.label_resultat.config(
                text="Robot en route avec A*..."
            )

            self.dessiner()

            # Démarrer la navigation dynamique A*
            self.pas_niveau3()
            return

        # Niveau 2
        if self.niveau2_actif:
            self.robot_demarre = True
            self.label_resultat.config(text="Robot en route...")
            return

        # Niveau 1 : recherche BFS
        resultat = mesurer_recherche_limitee(
            bfs_limite_temps,
            self.grille,
            self.grille.depart,
            self.grille.arrivee,
            config.LIMITE_TEMPS
        )

        self.chemin = resultat["chemin"]
        self.nb_explores = resultat["explores"]
        self.longueur_chemin = resultat["longueur"]
        self.temps = resultat["temps"]

        if resultat["statut"] == "trouve":
            self.label_resultat.config(text="Chemin trouvé !")

        elif resultat["statut"] == "temps_depasse":
            self.label_resultat.config(text="Limite de temps dépassée !")

        else:
            self.label_resultat.config(text="Aucun chemin trouvé !")

        self.mettre_a_jour_mesures()
        self.dessiner()

    # ==========================================
    # Déplacer les obstacles
    # ==========================================

    def deplacer_obstacles(self):

        self.tick += 1

        intervalle = max(
            1,
            config.INTERVALLE_OBSTACLES_MS // config.DELAI_ANIMATION_MS
        )

        if self.tick % intervalle == 0:

            for obs in list(self.grille.obstacles):

                if random.random() < config.PROBA_DEPLACEMENT:

                    dl, dc = random.choice([
                        (-1, 0), (1, 0), (0, -1), (0, 1)
                    ])

                    nouvelle = (
                        obs[0] + dl,
                        obs[1] + dc
                    )

                    if (
                        self.grille.est_libre(nouvelle)
                        and nouvelle not in (
                            self.robot,
                            self.grille.depart,
                            self.grille.arrivee
                        )
                    ):

                        self.grille.retirer_obstacle(obs)
                        self.grille.ajouter_obstacle(nouvelle)

    # ==========================================
    # Lancer le niveau 2
    # ==========================================

    def lancer_niveau2(self):

        if self.niveau2_actif:
            return

        # Arrêter une ancienne animation
        if self.id_after is not None:
            self.fenetre.after_cancel(self.id_after)
            self.id_after = None

        # Désactiver le niveau 3
        self.niveau3_prepare = False
        self.niveau3_actif = False
        self.niveau3_comparaison_active = False

        self.chemin_bfs = None
        self.chemin_astar = None
        self.chemin = None

        self.robot = self.grille.depart
        self.robot_demarre = False
        self.niveau2_actif = True

        self.tick = 0
        self.nb_explores = 0
        self.temps = 0
        self.longueur_chemin = 0

        self.label_resultat.config(text="Clique sur Lancer")

        self.pas()

    # ==========================================
    # Comparer BFS et A* dynamiquement
    # ==========================================

    def comparer(self):

        # Arrêter une animation précédente
        if self.id_after is not None:
            self.fenetre.after_cancel(self.id_after)
            self.id_after = None

        self.niveau2_actif = False
        self.niveau3_actif = False
        self.niveau3_prepare = True

        self.robot_demarre = False
        self.robot = None

        self.chemin = None
        self.chemin_bfs = None
        self.chemin_astar = None

        self.nb_explores = 0
        self.longueur_chemin = 0
        self.temps = 0

        self.tick = 0

        # Activer la comparaison dynamique
        self.niveau3_comparaison_active = True

        self.label_resultat.config(
            text="Comparaison dynamique BFS / A*..."
        )

        # Démarrer la comparaison sans déplacer le robot
        self.pas_comparaison()

    # ==========================================
    # NIVEAU 3 : comparaison dynamique
    # ==========================================

    def pas_comparaison(self):

        if not self.niveau3_comparaison_active:
            self.id_after = None
            return

        # 1. Déplacer les obstacles
        self.deplacer_obstacles()

        # 2. Rechercher avec BFS
        resultat_bfs = mesurer_recherche_limitee(
            bfs_limite_temps,
            self.grille,
            self.grille.depart,
            self.grille.arrivee,
            config.LIMITE_TEMPS
        )

        # 3. Rechercher avec A*
        resultat_astar = mesurer_recherche_limitee(
            astar_limite_temps,
            self.grille,
            self.grille.depart,
            self.grille.arrivee,
            config.LIMITE_TEMPS
        )

        # 4. Actualiser les deux chemins
        self.chemin_bfs = resultat_bfs["chemin"]
        self.chemin_astar = resultat_astar["chemin"]

        # 5. Actualiser les mesures de A*
        self.nb_explores = resultat_astar["explores"]
        self.longueur_chemin = resultat_astar["longueur"]
        self.temps = resultat_astar["temps"]

        # 6. Afficher les résultats
        message = (
            f"BFS : {resultat_bfs['temps']:.6f} s | "
            f"{resultat_bfs['explores']} cases | "
            f"Longueur : {resultat_bfs['longueur']} | "
            f"{resultat_bfs['statut']}\n"
            f"A* : {resultat_astar['temps']:.6f} s | "
            f"{resultat_astar['explores']} cases | "
            f"Longueur : {resultat_astar['longueur']} | "
            f"{resultat_astar['statut']}\n"
            f"Comparaison en cours...\n"
            f"Cliquez sur Lancer pour démarrer A*."
        )

        self.label_resultat.config(text=message)

        # 7. Actualiser l'affichage
        self.mettre_a_jour_mesures()
        self.dessiner()

        # 8. Programmer le prochain cycle
        self.id_after = self.fenetre.after(
            config.DELAI_ANIMATION_MS,
            self.pas_comparaison
        )

    # ==========================================
    # NIVEAU 3 : navigation dynamique avec A*
    # ==========================================

    def pas_niveau3(self):

        # Vérifier si le robot est arrivé
        if self.robot == self.grille.arrivee:

            self.label_resultat.config(
                text="Robot arrivé avec A* !"
            )

            self.niveau3_actif = False
            self.robot_demarre = False

            self.mettre_a_jour_mesures()
            self.dessiner()

            self.id_after = None
            return

        # Déplacer les obstacles
        self.deplacer_obstacles()

        # Recalculer le chemin avec A*
        resultat = mesurer_recherche_limitee(
            astar_limite_temps,
            self.grille,
            self.robot,
            self.grille.arrivee,
            config.LIMITE_TEMPS
        )

        self.chemin_astar = resultat["chemin"]
        self.chemin = None
        self.chemin_bfs = None

        self.nb_explores += resultat["explores"]
        self.temps = resultat["temps"]

        # Gérer le dépassement du temps
        if resultat["statut"] == "temps_depasse":

            self.longueur_chemin = 0

            self.label_resultat.config(
                text="Limite de temps dépassée, nouvelle recherche A*..."
            )

            self.mettre_a_jour_mesures()
            self.dessiner()

            self.id_after = self.fenetre.after(
                config.DELAI_ANIMATION_MS,
                self.pas_niveau3
            )
            return

        # Gérer l'absence temporaire de chemin
        if self.chemin_astar is None:

            self.longueur_chemin = 0

            self.label_resultat.config(
                text="Bloqué temporairement, recherche A*..."
            )

            self.mettre_a_jour_mesures()
            self.dessiner()

            self.id_after = self.fenetre.after(
                config.DELAI_ANIMATION_MS,
                self.pas_niveau3
            )
            return

        # Mettre à jour la longueur du chemin
        self.longueur_chemin = len(self.chemin_astar) - 1

        # Avancer le robot sur le chemin A*
        if len(self.chemin_astar) >= 2:

            prochaine_case = self.chemin_astar[1]

            # Vérifier que la prochaine case est toujours libre
            if self.grille.est_libre(prochaine_case):
                self.robot = prochaine_case

        # Vérifier l'arrivée
        if self.robot == self.grille.arrivee:

            self.label_resultat.config(
                text="Robot arrivé avec A* !"
            )

            self.niveau3_actif = False
            self.robot_demarre = False

            self.mettre_a_jour_mesures()
            self.dessiner()

            self.id_after = None
            return

        self.label_resultat.config(
            text="Robot en route avec A*..."
        )

        self.mettre_a_jour_mesures()
        self.dessiner()

        # Programmer le prochain cycle
        self.id_after = self.fenetre.after(
            config.DELAI_ANIMATION_MS,
            self.pas_niveau3
        )

    # ==========================================
    # Réinitialiser la grille
    # ==========================================

    def reinitialiser(self):

        # Supprimer tous les obstacles
        self.grille.obstacles.clear()

        # Supprimer les chemins
        self.chemin = None
        self.chemin_bfs = None
        self.chemin_astar = None

        # Réinitialiser les mesures
        self.nb_explores = 0
        self.longueur_chemin = 0

        # Arrêter les animations
        if self.id_after is not None:
            self.fenetre.after_cancel(self.id_after)
            self.id_after = None

        # Réinitialiser le robot et les niveaux
        self.robot = None

        self.niveau2_actif = False
        self.niveau3_actif = False
        self.niveau3_prepare = False
        self.niveau3_comparaison_active = False

        self.robot_demarre = False

        self.tick = 0

        self.label_resultat.config(
            text="En attente..."
        )

        self.temps = 0

        self.mettre_a_jour_mesures()
        self.dessiner()

    # ==========================================
    # Actualiser les mesures
    # ==========================================

    def mettre_a_jour_mesures(self):

        self.label_explores.config(
            text=f"Cases explorées : {self.nb_explores}"
        )

        self.label_longueur.config(
            text=f"Longueur du chemin : {self.longueur_chemin}"
        )

        self.label_temps.config(
            text=f"Temps : {self.temps:.6f} s"
        )

    # ==========================================
    # Dessiner un point (départ ou arrivée)
    # ==========================================

    def dessiner_point(self, case, couleur):

        ligne, colonne = case

        x1 = config.MARGE + colonne * config.TAILLE_CASE
        y1 = config.MARGE + ligne * config.TAILLE_CASE

        x2 = x1 + config.TAILLE_CASE
        y2 = y1 + config.TAILLE_CASE

        self.canvas.create_oval(
            x1 + 5,
            y1 + 5,
            x2 - 5,
            y2 - 5,
            fill=couleur,
            outline=couleur
        )

    # ==========================================
    # Dessiner un emoji dans une case
    # ==========================================

    def dessiner_emoji(self, case, emoji):

        ligne, colonne = case

        x = config.MARGE + colonne * config.TAILLE_CASE + config.TAILLE_CASE // 2
        y = config.MARGE + ligne * config.TAILLE_CASE + config.TAILLE_CASE // 2

        self.canvas.create_text(
            x,
            y,
            text=emoji,
            font=("Segoe UI Emoji", 9)
        )

    # ==========================================
    # Dessiner un chemin avec une couleur
    # ==========================================

    def dessiner_chemin(self, chemin, couleur):

        if chemin is None or len(chemin) <= 1:
            return

        points = []

        for ligne, colonne in chemin:

            x = (
                config.MARGE
                + colonne * config.TAILLE_CASE
                + config.TAILLE_CASE // 2
            )

            y = (
                config.MARGE
                + ligne * config.TAILLE_CASE
                + config.TAILLE_CASE // 2
            )

            points.extend([x, y])

        self.canvas.create_line(
            *points,
            fill=couleur,
            width=config.EPAISSEUR_CHEMIN
        )

    # ==========================================
    # Dessiner toute la grille
    # ==========================================

    def dessiner(self):

        # Effacer tout le Canvas
        self.canvas.delete("all")

        # Dessiner les cases
        for ligne in range(self.grille.lignes):

            for colonne in range(self.grille.colonnes):

                x1 = config.MARGE + colonne * config.TAILLE_CASE
                y1 = config.MARGE + ligne * config.TAILLE_CASE

                x2 = x1 + config.TAILLE_CASE
                y2 = y1 + config.TAILLE_CASE

                self.canvas.create_rectangle(
                    x1,
                    y1,
                    x2,
                    y2,
                    outline=config.COULEUR_LIGNES
                )

        # Dessiner les obstacles
        for ligne, colonne in self.grille.obstacles:

            x1 = config.MARGE + colonne * config.TAILLE_CASE
            y1 = config.MARGE + ligne * config.TAILLE_CASE

            x2 = x1 + config.TAILLE_CASE
            y2 = y1 + config.TAILLE_CASE

            self.canvas.create_rectangle(
                x1,
                y1,
                x2,
                y2,
                fill=config.COULEUR_OBSTACLE,
                outline=config.COULEUR_OBSTACLE
            )

        # Niveau 3 : chemin BFS en orange
        self.dessiner_chemin(
            self.chemin_bfs,
            "#F59E0B"
        )

        # Niveau 3 : chemin A* en violet
        self.dessiner_chemin(
            self.chemin_astar,
            "#9370DB"
        )

        # Niveau 1 et niveau 2 : chemin normal
        self.dessiner_chemin(
            self.chemin,
            config.COULEUR_CHEMIN
        )

        # Dessiner l'arrivée
        self.dessiner_point(
            self.grille.arrivee,
            config.COULEUR_ARRIVEE
        )

        # Dessiner le robot
        position = (
            self.robot
            if self.robot is not None
            else self.grille.depart
        )

        self.dessiner_emoji(position, "🤖")

    # ==========================================
    # Générer des obstacles aléatoires
    # ==========================================

    def generer_obstacles(self):

        # Arrêter une ancienne animation
        if self.id_after is not None:
            self.fenetre.after_cancel(self.id_after)
            self.id_after = None

        self.niveau2_actif = False
        self.niveau3_actif = False
        self.niveau3_prepare = False
        self.niveau3_comparaison_active = False
        self.robot_demarre = False

        self.robot = None

        # Générer les obstacles dans la grille
        self.grille.generer_obstacles_aleatoires()

        # Supprimer les anciens chemins
        self.chemin = None
        self.chemin_bfs = None
        self.chemin_astar = None

        # Réinitialiser les mesures
        self.nb_explores = 0
        self.longueur_chemin = 0
        self.temps = 0

        self.label_resultat.config(
            text="Obstacles générés !"
        )

        self.mettre_a_jour_mesures()
        self.dessiner()

    # ==========================================
    # NIVEAU 2 : un pas (se rappelle lui-même)
    # ==========================================

    def pas(self):

        # Vérifier si le robot est arrivé
        if self.robot == self.grille.arrivee:

            self.label_resultat.config(text="Arrivé !")

            self.niveau2_actif = False
            self.robot_demarre = False

            self.mettre_a_jour_mesures()
            self.dessiner()

            self.id_after = None
            return

        # Déplacer les obstacles
        self.deplacer_obstacles()

        # Recalculer le chemin avec BFS
        resultat = mesurer_recherche_limitee(
            bfs_limite_temps,
            self.grille,
            self.robot,
            self.grille.arrivee,
            config.LIMITE_TEMPS
        )

        self.chemin = resultat["chemin"]

        self.nb_explores += resultat["explores"]
        self.temps = resultat["temps"]

        # Gérer le dépassement du temps
        if resultat["statut"] == "temps_depasse":

            self.label_resultat.config(
                text="Limite de temps dépassée, nouvelle recherche..."
            )

            self.mettre_a_jour_mesures()
            self.dessiner()

            self.id_after = self.fenetre.after(
                config.DELAI_ANIMATION_MS,
                self.pas
            )

            return

        # Gérer l'absence temporaire de chemin
        if self.chemin is None:

            self.longueur_chemin = 0

            self.label_resultat.config(
                text="Bloqué temporairement, recherche..."
            )

            self.mettre_a_jour_mesures()
            self.dessiner()

            self.id_after = self.fenetre.after(
                config.DELAI_ANIMATION_MS,
                self.pas
            )

            return

        # Avancer le robot si Lancer a été cliqué
        self.longueur_chemin = len(self.chemin) - 1

        if self.robot_demarre:

            if len(self.chemin) >= 2:
                prochaine_case = self.chemin[1]

                if self.grille.est_libre(prochaine_case):
                    self.robot = prochaine_case

            if self.robot == self.grille.arrivee:

                self.label_resultat.config(text="Arrivé !")

                self.robot_demarre = False
                self.niveau2_actif = False

                self.mettre_a_jour_mesures()
                self.dessiner()

                self.id_after = None
                return

            self.label_resultat.config(text="Robot en route...")

        else:
            self.label_resultat.config(text="Clique sur Lancer")

        # Actualiser l'affichage
        self.mettre_a_jour_mesures()
        self.dessiner()

        # Programmer le prochain cycle
        self.id_after = self.fenetre.after(
            config.DELAI_ANIMATION_MS,
            self.pas
        )

    # ==========================================
    # Lancer l'interface
    # ==========================================

    def lancer_interface(self):
        self.fenetre.mainloop()
