
# ==================== Grille ====================
NB_LIGNES = 60
NB_COLONNES = 60

# ==================== Affichage ====================
TAILLE_CASE = 12
MARGE = 20

# ==================== Couleurs ====================
COULEUR_FOND = "#FFFFFF"
COULEUR_LIGNES = "#888780"
COULEUR_OBSTACLE = "#222222"
COULEUR_ROBOT = "#FF8C00"
COULEUR_ARRIVEE = "#20B2AA"
COULEUR_CHEMIN = "#9370DB"
COULEUR_EXPLOREES = "#90EE90"

# ==================== Dessin ====================
EPAISSEUR_CHEMIN = 3
RAYON_ROBOT = 5

# ==================== Animation ====================
DELAI_ANIMATION_MS = 100

# ==================== Positions par défaut ====================
DEPART_DEFAUT = (0, 0)
ARRIVEE_DEFAUT = (59, 59)

# ==================== Fenêtre ====================
TITRE_FENETRE = "Navigation du robot - Algorithme BFS"
LARGEUR_PANNEAU = 250

# ==================== Niveau 1 : Obstacles aléatoires ====================
PROBA_OBSTACLE_ALEATOIRE = 0.15

# ==================== Niveau 2 : Obstacles mobiles ====================
DELAI_ANIMATION_MS = 100          # vitesse d'un pas (robot + horloge)
INTERVALLE_OBSTACLES_MS = 100     # temps entre deux déplacements d'obstacles
PROBA_DEPLACEMENT = 0.3           # part des obstacles qui bougent à chaque fois

#niveau 3
LIMITE_TEMPS = 0.5