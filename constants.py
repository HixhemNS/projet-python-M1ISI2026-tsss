"""
Regroupe toutes les valeurs fixes du jeu au même endroit.
Convention Python (PEP 8) : les constantes s'écrivent en MAJUSCULES.
"""


# --- Fenêtre et affichage ---

WINDOW_WIDTH = 1024   # Largeur de la fenêtre pygame, en pixels (= GRID_COLS * TILE_SIZE)
WINDOW_HEIGHT = 768   # Hauteur de la fenêtre pygame, en pixels (= GRID_ROWS * TILE_SIZE)
FPS = 60              # Images par seconde : la boucle de jeu s'exécute 60 fois par seconde


# --- Grille du circuit ---

TILE_SIZE = 64        # Côté d'une case du circuit, en pixels (une case = 64 x 64 px)
GRID_COLS = 16        # Nombre de colonnes de la grille (16 * 64 = 1024 px de large)
GRID_ROWS = 12        # Nombre de lignes de la grille (12 * 64 = 768 px de haut)


# --- Voiture et physique ---

CAR_ACCELERATION = 0.05   # Accélération ajoutée à chaque frame quand on avance
CAR_BRAKE = 0.05          # Décélération ajoutée à chaque frame quand on freine
CAR_TURN_SPEED = 3        # Variation de l'angle à chaque frame quand on tourne (en degrés)
CAR_WIDTH = 30            # Largeur de la voiture, en pixels
CAR_HEIGHT = 50           # Longueur de la voiture, en pixels

AIR_FRICTION = 0.01       # Frottement de l'air appliqué à chaque frame (limite la vitesse maximale)
BOOST = 0.25              # Bonus de vitesse ajouté sur un bloc de boost
NB_TOURS = 3              # Nombre de tours nécessaires pour gagner la course

# Chaque terrain associe : (traction, adhérence = seuil de dérapage, frottement en dérapage)
TERRAINS = {
    "route": (1.0, 15.0, 0.05),
    "herbe": (0.6, 6.0, 0.04),
    "terre": (0.6, 4.0, 0.02),
    "glace": (0.2, 0.5, 0.002),
    "vide": (0.0, 1.0, 0.0),
}


# --- États du jeu ---

class GameState:
    """Regroupe les identifiants des différents écrans de l'automate du jeu."""

    MENU = "menu"                    # État : le joueur est dans le menu de navigation
    CHOIX_CIRCUIT = "choix_circuit"  # Liste des circuits
    CHOIX_VOITURES = "choix_voitures"  # Choix des voitures des deux joueurs
    RACING = "racing"                # État : une course est en cours
    PAUSE = "pause"                  # Course suspendue
    FIN_COURSE = "fin_course"        # Course terminée


# --- Couleurs de l'interface (format RGB : rouge, vert, bleu, chaque valeur de 0 à 255) ---

COLOR_BG = (15, 15, 25)              # Couleur de fond : presque noir, légèrement bleuté
COLOR_TEXT = (240, 240, 240)         # Couleur du texte : presque blanc
COLOR_ACCENT = (255, 200, 0)         # Couleur de mise en valeur : jaune doré (titres, option sélectionnée)
COLOR_PANEL = (30, 30, 50)           # Couleur de fond des panneaux (boutons, encadrés)
COLOR_PANEL_BORDER = (60, 60, 100)   # Couleur de la bordure des panneaux, un peu plus claire que le fond


# Lettre -> (type de terrain, type de bloc ou None)
LEGENDE = {
    "R": ("route", None),
    "H": ("herbe", None),
    "T": ("terre", None),
    "G": ("glace", None),
    "V": ("vide", None),
    "C": ("route", "checkpoint"),
    "L": ("route", "arrivee"),
    "B": ("route", "boost"),
    "1": ("route", "depart1"),
    "2": ("route", "depart2"),
}

# Représentation textuelle des cartes (12 lignes x 16 colonnes) pour faciliter l'édition visuelle
CIRCUITS = [
    [
        "HHHHHHHHHHHHHHHH",
        "HH12LRRRTTTTTRHH",
        "HHRHHHHHHHHHHRHH",
        "HHRHHHHHHHHHHRHH",
        "HHRHVVVVHHHHCRHH",
        "HHRHVVVVHRRRRRHH",
        "HHRHVVVVHRHHHHHH",
        "HHRHVVVVHRHHHHHH",
        "HHRHHHHHHRBBRRHH",
        "HHRHHHHHHHHHHRHH",
        "HHCRRGGGGGGRRRHH",
        "HHHHHHHHHHHHHHHH",
    ],
    [
        "HHHHHHHHHHHHHHHH",
        "HHHHHHHHHHHHHHHH",
        "HHH12LRRRRRBRHHH",
        "HHRRHHHHHHHHRRHH",
        "HHRHHHHHHHHHHRHH",
        "HHGHHVVVVVVHHCHH",
        "HHGHHVVVVVVHHGHH",
        "HHRHHHHHHHHHHRHH",
        "HHRRHHHHHHHHRRHH",
        "HHHRCRRGGGGRRHHH",
        "HHHHHHHHHHHHHHHH",
        "HHHHHHHHHHHHHHHH",
    ],
    [
        "HHHHHHHHHHHHHHHH",
        "HTTTTR12LRRTTTTH",
        "HTHHHHHHHHHHHHTH",
        "HTHHHHHHHHHHHHTH",
        "HTHHHHHHHHHHHHTH",
        "HTHHTTTTTTTTHBTH",
        "HTHHTHHHHHHTHHTH",
        "HTHHTVVVVVVTHCTH",
        "HTHHTVVVVVVTHHTH",
        "HTHHTHHHHHHTHHTH",
        "HTTTTHHHHHHTCTTH",
        "HHHHHHHHHHHHHHHH",
    ],
    [
        "VVVVVVVVVVVVVVVV",
        "VR12LRRVVVVVVVVV",
        "VRVVVVRVVVVVVVVV",
        "VRVVVVRRRRBBRRVV",
        "VRVVVVVVVVVVVRVV",
        "VRVVVVVVVVVVVCVV",
        "VRVVVVVVVVVVVRVV",
        "VRRRRVVVVVVVVRVV",
        "VVVVRVVVVVVVVRVV",
        "VVVVRVVVVVVVVRVV",
        "VVVVCRRRGGGRRRVV",
        "VVVVVVVVVVVVVVVV",
    ],
    [
        "HHHHHHHHHHHHHHHH",
        "HR12LRRRRRRRRRRH",
        "HRHHHHHHHHHHHHRH",
        "HRHHVVVHHHHHHHGH",
        "HRHHVVVHHHHHHHGH",
        "HRHHHHHHHHHHHHCH",
        "HRHHHHTTTTTHHHRH",
        "HRHHHHTHHHTHHHRH",
        "HRHHHHTHHHTHHHRH",
        "HRHHHHTHHHTHHHRH",
        "HRRRRRTHHHTBCRRH",
        "HHHHHHHHHHHHHHHH",
    ],
]


# --- Options des menus ---

MENU_OPTIONS = ["JOUER", "CHOISIR LE CIRCUIT", "CHOISIR LES VOITURES", "QUITTER"]
MENU_JOUER = 0              # Index de l'option JOUER
MENU_CHOISIR_CIRCUIT = 1    # Index de l'option CHOISIR LE CIRCUIT
MENU_CHOISIR_VOITURES = 2   # Index de l'option CHOISIR LES VOITURES
MENU_QUITTER = 3            # Index de l'option QUITTER

PAUSE_OPTIONS = ["Continuer", "Menu principal"]
PAUSE_CONTINUER = 0         # Index de l'option Continuer
PAUSE_MENU_PRINCIPAL = 1    # Index de l'option Menu principal


# --- Contenu des choix ---

NUMBER_OF_PLAYERS = 2
CAR_NAMES = ["Rouge", "Bleue", "Jaune"]
CAR_COLORS = [(220, 40, 40), (40, 100, 220), (255, 220, 0)]
CIRCUIT_NAMES = ["circuit 1", "circuit 2", "circuit 3", "circuit 4", "circuit 5"]