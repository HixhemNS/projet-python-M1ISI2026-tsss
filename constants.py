# =============================================================================
# constants.py
# Regroupe toutes les valeurs fixes du jeu au même endroit.
# Convention Python (PEP 8) : les constantes s'écrivent en MAJUSCULES.
# =============================================================================


# --- Fenêtre et affichage ---

WINDOW_WIDTH = 1024   # Largeur de la fenêtre pygame, en pixels (= GRID_COLS * TILE_SIZE)
WINDOW_HEIGHT = 768   # Hauteur de la fenêtre pygame, en pixels (= GRID_ROWS * TILE_SIZE)
FPS = 60# Images par seconde : la boucle de jeu s'exécute 60 fois par seconde


# --- Grille du circuit ---

TILE_SIZE = 64        # Côté d'une case du circuit, en pixels (une case = 64 x 64 px)
GRID_COLS = 16        # Nombre de colonnes de la grille (16 * 64 = 1024 px de large)
GRID_ROWS = 12 # Nombre de lignes de la grille (12 * 64 = 768 px de haut)


# --- Voiture ---

CAR_ACCELERATION = 0.05   # Vitesse ajoutée à chaque frame quand on accélère (px/frame par frame)
CAR_BRAKE = 0.05   # Vitesse retirée à chaque frame quand on freine
CAR_TURN_SPEED = 3        # Variation de l'angle à chaque frame quand on tourne
CAR_WIDTH = 30     # Largeur de la voiture, en pixels
CAR_HEIGHT = 50    # Longueur de la voiture, en pixels (plus long que large : dessinée verticalement)


# --- États du jeu ---

class GameState:   # Classe servant uniquement à nommer les différents états du jeu
    MENU = "menu"  # État : le joueur est dans le menu de navigation
    CHOIX_CIRCUIT = "choix_circuit"  # Liste des circuits
    CHOIX_VOITURES = "choix_voitures"  # Choix des voitures des deux joueurs
    RACING = "racing"     # État : une course est en cours
    PAUSE = "pause"    # Course suspendue
    FIN_COURSE = "fin_course" # Course terminée


# --- Couleurs de l'interface (format RGB : rouge, vert, bleu, chaque valeur de 0 à 255) ---

COLOR_BG = (15, 15, 25)# Couleur de fond : presque noir, légèrement bleuté
COLOR_TEXT = (240, 240, 240)  # Couleur du texte : presque blanc
COLOR_ACCENT = (255, 200, 0)  # Couleur de mise en valeur : jaune doré (titres, option sélectionnée)
COLOR_PANEL = (30, 30, 50)    # Couleur de fond des panneaux (boutons, encadrés)
COLOR_PANEL_BORDER = (60, 60, 100)   # Couleur de la bordure des panneaux, un peu plus claire que le fond


CAR_GRIP = 1     # Adhérence des pneus (0 = glisse totale, 1 = aucun dérapage)

TERRAIN_GRIP = {  # Adhérence de chaque terrain (1 = asphalte parfait, plus bas = plus glissant)
    "route": 1.0,   # Asphalte : adhérence maximale
    "terre": 0.6,   # Terre : la voiture glisse un peu dans les virages
    "herbe": 0.45,  # Herbe : glissant et ralentit la voiture
    "glace": 0.01,  # Glace : très glissant, la voiture dérape facilement
    "vide": 0.0,    # Vide : aucune adhérence (la voiture tombe ou perd le contrôle)
}

LEGENDE = {"R": "route", "H": "herbe", "T": "terre", "G": "glace", "V": "vide"}  # Lettre -> type de case
CIRCUITS = [
        [
     "HHHHHHHHHHHHHHHH",
     "HHRRRRRRTTTTTRHH",
     "HHRHHHHHHHHHHRHH",
     "HHRHHHHHHHHHHRHH",
     "HHRHVVVVHHHHHRHH",
     "HHRHVVVVHRRRRRHH",
     "HHRHVVVVHRHHHHHH",
     "HHRHVVVVHRHHHHHH",
     "HHRHHHHHHRRRRRHH",
     "HHRHHHHHHHHHHRHH",
     "HHRRRGGGGGGRRRHH",
     "HHHHHHHHHHHHHHHH",
 ] ,

        [
     "HHHHHHHHHHHHHHHH",
     "HHHHHHHHHHHHHHHH",
     "HHHRRRRRRRRRRHHH",
     "HHRRHHHHHHHHRRHH",
     "HHRHHHHHHHHHHRHH",
     "HHGHHVVVVVVHHGHH",
     "HHGHHVVVVVVHHGHH",
     "HHRHHHHHHHHHHRHH",
     "HHRRHHHHHHHHRRHH",
     "HHHRRRRGGGGRRHHH",
     "HHHHHHHHHHHHHHHH",
     "HHHHHHHHHHHHHHHH",
        ],

        [
     "HHHHHHHHHHHHHHHH",
     "HTTTTRRRRRRTTTTH",
     "HTHHHHHHHHHHHHTH",
     "HTHHHHHHHHHHHHTH",
     "HTHHHHHHHHHHHHTH",
     "HTHHTTTTTTTTHHTH",
     "HTHHTHHHHHHTHHTH",
     "HTHHTVVVVVVTHHTH",
     "HTHHTVVVVVVTHHTH",
     "HTHHTHHHHHHTHHTH",
     "HTTTTHHHHHHTTTTH",
     "HHHHHHHHHHHHHHHH",
        ],

        [
     "VVVVVVVVVVVVVVVV",
     "VRRRRRRVVVVVVVVV",
     "VRVVVVRVVVVVVVVV",
     "VRVVVVRRRRRRRRVV",
     "VRVVVVVVVVVVVRVV",
     "VRVVVVVVVVVVVRVV",
     "VRVVVVVVVVVVVRVV",
     "VRRRRVVVVVVVVRVV",
     "VVVVRVVVVVVVVRVV",
     "VVVVRVVVVVVVVRVV",
     "VVVVRRRRGGGRRRVV",
     "VVVVVVVVVVVVVVVV",
 ],

 [
     "HHHHHHHHHHHHHHHH",
     "HRRRRRRRRRRRRRRH",
     "HRHHHHHHHHHHHHRH",
     "HRHHVVVHHHHHHHGH",
     "HRHHVVVHHHHHHHGH",
     "HRHHHHHHHHHHHHGH",
     "HRHHHHTTTTTHHHRH",
     "HRHHHHTHHHTHHHRH",
     "HRHHHHTHHHTHHHRH",
     "HRHHHHTHHHTHHHRH",
     "HRRRRRTHHHTRRRRH",
     "HHHHHHHHHHHHHHHH",
        ]
]


# --- Options des menus ---
MENU_OPTIONS = ["JOUER", "CHOISIR LE CIRCUIT", "CHOISIR LES VOITURES", "QUITTER"]
MENU_JOUER = 0           # Index de l'option JOUER
MENU_CHOISIR_CIRCUIT = 1 # Index de l'option CHOISIR LE CIRCUIT
MENU_CHOISIR_VOITURES = 2       # Index de l'option CHOISIR LES VOITURES
MENU_QUITTER = 3  # Index de l'option QUITTER

PAUSE_OPTIONS = ["Continuer", "Menu principal"]
PAUSE_CONTINUER = 0      # Index de l'option Continuer
PAUSE_MENU_PRINCIPAL = 1        # Index de l'option Menu principal


# --- Contenu des choix ---
NUMBER_OF_PLAYERS = 2
CAR_NAMES = ["Rouge", "Bleue", "Jaune"]
CIRCUIT_NAMES = ["circuit 1", "circuit 2", "circuit 3", "circuit 4", "circuit 5"]
