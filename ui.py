
import tkinter as tk
import config

from grid import Grille

from search import bfs, bfs_limite_temps, astar_limite_temps
from metrics import mesurer_recherche_limitee, comparer_algorithmes_limites

import random

class Application:

    def __init__(self):

        # ==============================
        # 1. Créer la grille
        # ==============================

        self.grille = Grille()

        # Variables pour stocker le chemin et les mesures
        self.chemin = None
        self.nb_explores = 0
        self.longueur_chemin = 0
        
        self.robot = None        # position du robot pendant le niveau 2
        self.tick = 0            # compteur de pas
        
        self.robot_demarre = False
        self.niveau2_actif = False
        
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

        # Empêcher le panneau de changer automatiquement de largeur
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
            text="En attente..."
        )

        self.label_resultat.pack(pady=10)
        
        #niveau 3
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

        # Vérifier si le clic est dans la grille
        if x < config.MARGE or y < config.MARGE:
            return None

        if x >= config.MARGE + self.grille.colonnes * config.TAILLE_CASE:
            return None

        if y >= config.MARGE + self.grille.lignes * config.TAILLE_CASE:
            return None

        # Convertir les pixels en ligne et colonne
        colonne = (x - config.MARGE) // config.TAILLE_CASE
        ligne = (y - config.MARGE) // config.TAILLE_CASE

        return (ligne, colonne)

    # ==========================================
    # Gérer le clic de souris
    # ==========================================

    def au_clic(self, event):

        case = self.case_depuis_pixels(event.x, event.y)

        # Ignorer les clics hors de la grille
        if case is None:
            return

        # Ne pas modifier le départ ou l'arrivée
        if case == self.grille.depart or case == self.grille.arrivee:
            return

        # Si la case contient déjà un obstacle, le retirer
        if case in self.grille.obstacles:
            self.grille.retirer_obstacle(case)

        # Sinon, ajouter un obstacle
        else:
            self.grille.ajouter_obstacle(case)

        # Effacer l'ancien chemin
        self.chemin = None
        self.nb_explores = 0
        self.longueur_chemin = 0

        # Réinitialiser le message
        self.label_resultat.config(
            text="En attente..."
        )

        #niveau 3
        self.temps = 0

        # Mettre à jour les mesures
        self.mettre_a_jour_mesures()

        # Redessiner la grille
        self.dessiner()

    # ==========================================
    # Lancer l'algorithme BFS
    # ==========================================

    def lancer(self):

        # Vérifier si le robot est déjà arrivé
        if self.robot == self.grille.arrivee:
            self.label_resultat.config(
                text="Robot arrivé ! Cliquez sur Réinitialiser pour recommencer."
            )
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

    def lancer_niveau2(self):

        # Éviter de lancer deux boucles en parallèle
        if self.niveau2_actif:
            return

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

        # Arrêter le niveau 2 s'il est actif
        if self.id_after is not None:
            self.fenetre.after_cancel(self.id_after)
            self.id_after = None

        self.niveau2_actif = False
        self.robot_demarre = False
        self.robot = None

        # Comparer BFS et A*
        resultats = comparer_algorithmes_limites(
            self.grille,
            self.grille.depart,
            self.grille.arrivee,
            config.LIMITE_TEMPS
        )

        bfs = resultats["BFS"]
        astar = resultats["A*"]

        # Afficher les résultats
        message = (
            f"BFS : {bfs['temps']:.6f} s | "
            f"{bfs['explores']} cases | "
            f"{bfs['statut']}\n"
            f"A* : {astar['temps']:.6f} s | "
            f"{astar['explores']} cases | "
            f"{astar['statut']}"
        )

        self.label_resultat.config(text=message)

        # Afficher le chemin de A* s'il existe
        self.chemin = astar["chemin"]
        self.nb_explores = astar["explores"]
        self.longueur_chemin = astar["longueur"]
        self.temps = astar["temps"]

        self.mettre_a_jour_mesures()
        self.dessiner()

    # ==========================================
    # Réinitialiser la grille
    # ==========================================

    def reinitialiser(self):

        # Supprimer tous les obstacles
        self.grille.obstacles.clear()

        # Supprimer le chemin
        self.chemin = None

        # Réinitialiser les mesures
        self.nb_explores = 0
        self.longueur_chemin = 0
        
        # Arrêter la boucle du niveau 2
        if self.id_after is not None:
            self.fenetre.after_cancel(self.id_after)
            self.id_after = None

        # Remettre le robot au départ
        self.robot = None
        self.niveau2_actif = False
        self.robot_demarre = False

        self.label_resultat.config(
            text="En attente..."
        )
        
        #niveau 3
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
        
        #niveau 3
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

        # Dessiner le chemin
        if self.chemin is not None and len(self.chemin) > 1:

            points = []

            for ligne, colonne in self.chemin:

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
                fill=config.COULEUR_CHEMIN,
                width=config.EPAISSEUR_CHEMIN
            )

        # Dessiner l'arrivée
        self.dessiner_point(
            self.grille.arrivee,
            config.COULEUR_ARRIVEE
        )
        
        # Dessiner le robot (au départ s'il n'a pas bougé)
        position = self.robot if self.robot is not None else self.grille.depart
        self.dessiner_emoji(position, "🤖")

    # ==========================================
    # Générer des obstacles aléatoires
    # ==========================================

    def generer_obstacles(self):

        # Générer les obstacles dans la grille
        self.grille.generer_obstacles_aleatoires()

        # Supprimer l'ancien chemin
        self.chemin = None

        # Réinitialiser les mesures
        self.nb_explores = 0
        self.longueur_chemin = 0
        self.temps = 0

        # Réinitialiser le message
        self.label_resultat.config(
            text="Obstacles générés !"
        )

        # Actualiser les mesures
        self.mettre_a_jour_mesures()

        # Redessiner la grille
        self.dessiner()

    # ==========================================
    # NIVEAU 2 : un pas (se rappelle lui-même)
    # ==========================================

    def pas(self):

        # 1. Vérifier si le robot est arrivé
        if self.robot == self.grille.arrivee:
            self.label_resultat.config(text="Arrivé !")
            self.niveau2_actif = False
            self.robot_demarre = False
            self.mettre_a_jour_mesures()
            self.dessiner()
            self.id_after = None
            return

        # 2. Déplacer les obstacles périodiquement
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

                    nouvelle = (obs[0] + dl, obs[1] + dc)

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

        # 3. Recalculer le chemin avec BFS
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

        # 4. Gérer le dépassement du temps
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

        # 5. Gérer l'absence temporaire de chemin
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

        # 6. Avancer le robot si le bouton Lancer a été cliqué
        self.longueur_chemin = len(self.chemin) - 1

        if self.robot_demarre:

            if len(self.chemin) >= 2:
                self.robot = self.chemin[1]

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

        # 7. Actualiser l'affichage
        self.mettre_a_jour_mesures()
        self.dessiner()

        # 8. Programmer le prochain cycle
        self.id_after = self.fenetre.after(
            config.DELAI_ANIMATION_MS,
            self.pas
        )

    # ==========================================
    # Lancer l'interface
    # ==========================================

    def lancer_interface(self):
        self.fenetre.mainloop()
