
import tkinter as tk
import config

from grid import Grille

from search import bfs_limite_temps, astar_limite_temps
from metrics import mesurer_recherche_limitee

import random


class Application:

    def __init__(self):

        self.grille = Grille()

        self.chemin = None
        self.chemin_bfs = None
        self.chemin_astar = None

        self.nb_explores = 0
        self.longueur_chemin = 0

        self.robot = None
        self.tick = 0

        self.robot_demarre = False
        self.niveau2_actif = False

        self.niveau3_prepare = False
        self.niveau3_actif = False
        self.niveau3_comparaison_active = False

        self.id_after = None
        self.temps = 0

        self.fenetre = tk.Tk()
        self.fenetre.title(config.TITRE_FENETRE)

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

        bouton_lancer = tk.Button(
            self.panneau,
            text="Lancer",
            command=self.lancer
        )

        bouton_lancer.pack(fill=tk.X, pady=5)

        bouton_reset = tk.Button(
            self.panneau,
            text="Réinitialiser",
            command=self.reinitialiser
        )

        bouton_reset.pack(fill=tk.X, pady=5)

        bouton_aleatoire = tk.Button(
            self.panneau,
            text="Générer obstacles",
            command=self.generer_obstacles
        )

        bouton_aleatoire.pack(fill=tk.X, pady=5)

        bouton_niveau2 = tk.Button(
            self.panneau,
            text="Niveau 2 : obstacles mobiles",
            command=self.lancer_niveau2
        )

        bouton_niveau2.pack(fill=tk.X, pady=5)

        bouton_niveau3 = tk.Button(
            self.panneau,
            text="Niveau 3 : comparer BFS et A*",
            command=self.comparer
        )

        bouton_niveau3.pack(fill=tk.X, pady=5)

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

        self.canvas.bind(
            "<Button-1>",
            self.au_clic
        )

        self.dessiner()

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

    def au_clic(self, event):

        case = self.case_depuis_pixels(event.x, event.y)

        if case is None:
            return

        if case == self.grille.depart or case == self.grille.arrivee:
            return

        if case == self.robot:
            return

        if case in self.grille.obstacles:
            self.grille.retirer_obstacle(case)
        else:
            self.grille.ajouter_obstacle(case)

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

    def lancer(self):
        
        if self.niveau3_actif:
            return

        if self.robot == self.grille.arrivee:
            self.label_resultat.config(
                text="Robot arrivé"
            )
            return

        if self.niveau3_prepare:

            if self.id_after is not None:
                self.fenetre.after_cancel(self.id_after)
                self.id_after = None

            self.niveau3_comparaison_active = False
            self.niveau3_prepare = False
            self.niveau3_actif = True

            self.niveau2_actif = False
            self.robot_demarre = True

            self.chemin_bfs = None

            self.robot = self.grille.depart
            self.tick = 0

            self.chemin = None

            self.label_resultat.config(
                text="Robot en route avec A*..."
            )

            self.dessiner()

            self.pas_niveau3()
            return

        if self.niveau2_actif:
            self.robot_demarre = True
            self.label_resultat.config(text="Robot en route...")
            return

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
            self.label_resultat.config(text="Chemin trouvé")

        elif resultat["statut"] == "temps_depasse":
            self.label_resultat.config(text="Limite de temps dépassée")

        else:
            self.label_resultat.config(text="Aucun chemin trouvé")

        self.mettre_a_jour_mesures()
        self.dessiner()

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

    def lancer_niveau2(self):

        if self.niveau2_actif:
            return

        if self.id_after is not None:
            self.fenetre.after_cancel(self.id_after)
            self.id_after = None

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

    def comparer(self):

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

        self.niveau3_comparaison_active = True

        self.label_resultat.config(
            text="Comparaison dynamique BFS / A*..."
        )

        self.pas_comparaison()

    def pas_comparaison(self):

        if not self.niveau3_comparaison_active:
            self.id_after = None
            return

        self.deplacer_obstacles()

        resultat_bfs = mesurer_recherche_limitee(
            bfs_limite_temps,
            self.grille,
            self.grille.depart,
            self.grille.arrivee,
            config.LIMITE_TEMPS
        )

        resultat_astar = mesurer_recherche_limitee(
            astar_limite_temps,
            self.grille,
            self.grille.depart,
            self.grille.arrivee,
            config.LIMITE_TEMPS
        )
        
        self.chemin_bfs = resultat_bfs["chemin"]
        self.chemin_astar = resultat_astar["chemin"]

        self.nb_explores = resultat_astar["explores"]
        self.longueur_chemin = resultat_astar["longueur"]
        self.temps = resultat_astar["temps"]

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

        self.mettre_a_jour_mesures()
        self.dessiner()

        self.id_after = self.fenetre.after(
            config.DELAI_ANIMATION_MS,
            self.pas_comparaison
        )

    def pas_niveau3(self):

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

        self.deplacer_obstacles()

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

        self.longueur_chemin = len(self.chemin_astar) - 1

        if len(self.chemin_astar) >= 2:

            prochaine_case = self.chemin_astar[1]

            if self.grille.est_libre(prochaine_case):
                self.robot = prochaine_case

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
        
        self.id_after = self.fenetre.after(
            config.DELAI_ANIMATION_MS,
            self.pas_niveau3
        )

    def reinitialiser(self):

        self.grille.obstacles.clear()

        self.chemin = None
        self.chemin_bfs = None
        self.chemin_astar = None

        self.nb_explores = 0
        self.longueur_chemin = 0

        if self.id_after is not None:
            self.fenetre.after_cancel(self.id_after)
            self.id_after = None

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

    def dessiner(self):

        self.canvas.delete("all")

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

        self.dessiner_chemin(
            self.chemin_bfs,
            "#F59E0B"
        )

        self.dessiner_chemin(
            self.chemin_astar,
            "#9370DB"
        )

        self.dessiner_chemin(
            self.chemin,
            config.COULEUR_CHEMIN
        )

        self.dessiner_point(
            self.grille.arrivee,
            config.COULEUR_ARRIVEE
        )

        position = (
            self.robot
            if self.robot is not None
            else self.grille.depart
        )

        self.dessiner_emoji(position, "🤖")

    def generer_obstacles(self):

        if self.id_after is not None:
            self.fenetre.after_cancel(self.id_after)
            self.id_after = None

        self.niveau2_actif = False
        self.niveau3_actif = False
        self.niveau3_prepare = False
        self.niveau3_comparaison_active = False
        self.robot_demarre = False

        self.robot = None

        self.grille.generer_obstacles_aleatoires()

        self.chemin = None
        self.chemin_bfs = None
        self.chemin_astar = None

        self.nb_explores = 0
        self.longueur_chemin = 0
        self.temps = 0

        self.label_resultat.config(
            text="Obstacles générés !"
        )

        self.mettre_a_jour_mesures()
        self.dessiner()

    def pas(self):

        if self.robot == self.grille.arrivee:

            self.label_resultat.config(text="Arrivé !")

            self.niveau2_actif = False
            self.robot_demarre = False

            self.mettre_a_jour_mesures()
            self.dessiner()

            self.id_after = None
            return

        self.deplacer_obstacles()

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

        self.longueur_chemin = len(self.chemin) - 1

        if self.robot_demarre:

            if len(self.chemin) >= 2:
                prochaine_case = self.chemin[1]

                if self.grille.est_libre(prochaine_case):
                    self.robot = prochaine_case

            if self.robot == self.grille.arrivee:

                self.label_resultat.config(text="Arrivé")

                self.robot_demarre = False
                self.niveau2_actif = False

                self.mettre_a_jour_mesures()
                self.dessiner()

                self.id_after = None
                return

            self.label_resultat.config(text="Robot en route...")

        else:
            self.label_resultat.config(text="Clique sur Lancer")

        self.mettre_a_jour_mesures()
        self.dessiner()

        self.id_after = self.fenetre.after(
            config.DELAI_ANIMATION_MS,
            self.pas
        )

    def lancer_interface(self):
        self.fenetre.mainloop()
