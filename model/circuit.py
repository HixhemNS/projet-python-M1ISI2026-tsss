from constants import TILE_SIZE
from model.road_tile import RoadTile

class Circuit:
    """Représente le circuit complet sous forme d'une grille 2D de cases."""

    def __init__(self, grid: list[list[RoadTile]]):
        """Stocke la grille de tuiles, ses dimensions et le nombre total de checkpoints."""
        self.grid = grid  # Stocke la grille. On y accède avec grid[ligne][colonne]
        self.rows = len(grid)  # Nombre de lignes = nombre de listes dans la grille
        self.cols = len(grid[0]) if grid else 0  # Nombre de colonnes = longueur de la première ligne (0 si la grille est vide, pour éviter une erreur avec grid[0])
        self.total_checkpoints = sum(
            1 for row in grid for tile in row if tile.block == "checkpoint"
        )

    def get_tile_at_pixel(self, px: float, py: float) -> RoadTile | None:
        """Retourne la case située sous les coordonnées pixels données, ou None hors de la grille."""
        # Convertit les coordonnées continues en pixels en indices entiers de ligne et colonne
        col = int(px // TILE_SIZE)  # Convertit la position x en numéro de colonne (division entière par 64)
        row = int(py // TILE_SIZE)  # Convertit la position y en numéro de ligne
        if 0 <= row < self.rows and 0 <= col < self.cols:
            return self.grid[row][col]  # Renvoie la case. Attention à l'ordre : la ligne d'abord, puis la colonne
        return None  # Hors de la grille : aucune case, ce qui correspondra au vide d'après le sujet

    def find_block(self, block_name: str) -> tuple[int, int]:
        """Recherche la première case contenant le bloc demandé et renvoie ses coordonnées (col, row)."""
        for row_idx, row in enumerate(self.grid):
            for col_idx, tile in enumerate(row):
                if tile.block == block_name:
                    return col_idx, row_idx
        # Position de repli sécurisée à l'intérieur de la carte si le bloc est absent
        return 1, 1