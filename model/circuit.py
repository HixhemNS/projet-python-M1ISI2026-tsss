from model.road_tile import RoadTile  # Importe la classe RoadTile (une case de route) pour l'utiliser dans les annotations de type
from constants import TILE_SIZE  # Taille d'une case en pixels (64), utilisée pour convertir pixels <-> cases


class Circuit:  # Représente le circuit complet : une grille 2D de cases

    def __init__(self,  grid: list[list[RoadTile]]):  # Constructeur : reçoit la grille déjà construite (une liste de lignes, chaque ligne étant une liste de cases)
        self.grid = grid  # Stocke la grille. On y accède avec grid[ligne][colonne]
        self.rows = len(grid)  # Nombre de lignes = nombre de listes dans la grille
        self.cols = len(grid[0]) if grid else 0  # Nombre de colonnes = longueur de la première ligne (0 si la grille est vide, pour éviter une erreur avec grid[0])

    def get_tile(self, col: int, row: int) -> RoadTile | None:  # Renvoie la case située à (colonne, ligne), ou None si cette position est hors du circuit
        if 0 <= row < self.rows and 0 <= col < self.cols:  # Vérifie que la ligne et la colonne sont bien dans les limites de la grille
            return self.grid[row][col]  # Renvoie la case. Attention à l'ordre : la ligne d'abord, puis la colonne
        return None  # Hors de la grille : aucune case, ce qui correspondra au vide d'après le sujet

    def get_tile_at_pixel(self, px: float, py: float) -> RoadTile | None:  # Renvoie la case qui se trouve sous un point de l'écran (en pixels), par exemple le centre d'une voiture
        col = int(px // TILE_SIZE)  # Convertit la position x en numéro de colonne (division entière par 64)
        row = int(py // TILE_SIZE)  # Convertit la position y en numéro de ligne
        return self.get_tile(col, row)  # Réutilise get_tile, qui gère déjà le cas où la position est hors du circuit

    def pixel_width(self) -> int:  # Renvoie la largeur totale du circuit en pixels
        return self.cols * TILE_SIZE  # Nombre de colonnes x taille d'une case (16 x 64 = 1024)

    def pixel_height(self) -> int:  # Renvoie la hauteur totale du circuit en pixels
        return self.rows * TILE_SIZE  # Nombre de lignes x taille d'une case (12 x 64 = 768)
