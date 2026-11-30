from constants import (
    GameState,
    MENU_JOUER,
    MENU_OPTIONS,
    PAUSE_CONTINUER,
    PAUSE_OPTIONS,
    CIRCUIT_NAMES,
    NUMBER_OF_PLAYERS,
    CAR_NAMES,
    CAR_COLORS,
    CIRCUITS,
    GRID_ROWS,
    GRID_COLS,
    LEGENDE,
    NB_TOURS,
    TILE_SIZE,
    BOOST,
)
from model.car import Car
from model.circuit import Circuit
from model.road_tile import RoadTile


class GameModel:
    """Modèle principal du jeu (M du MVC)."""

    def __init__(self):
        """Initialise l'état global du jeu, les sélections de menus et les entités de course."""
        self.state: str = GameState.MENU  # État actuel du jeu. On commence dans le menu
        self.menu_index: int = MENU_JOUER  # Option surlignée dans MENU
        self.pause_index: int = PAUSE_CONTINUER  # Option surlignée dans PAUSE
        self.circuit_index: int = 0  # Circuit surligné dans CHOIX_CIRCUIT
        self.selected_circuit: int = 0  # Circuit validé, utilisé par la course
        self.car_choice: list[int] = [0] * NUMBER_OF_PLAYERS  # Voiture choisie par J1 et J2
        # Copie indépendante pour pouvoir restaurer les voitures en cas d'annulation
        self._car_backup: list[int] = list(self.car_choice)  # Copie pour annuler avec Échap
        self.circuit: Circuit | None = None  # Le circuit n'existe pas encore (None) : il sera créé quand on lance une course
        self.cars: list[Car] = []
        self.winner: int | None = None

    # --- Menu principal ---

    def move_menu(self, delta: int) -> None:
        """Déplace le curseur du menu principal de façon circulaire."""
        # Le modulo permet de boucler du bas de la liste vers le haut et inversement
        self.menu_index = (self.menu_index + delta) % len(MENU_OPTIONS)

    # --- Choix du circuit ---

    def open_circuit_choice(self) -> None:
        """Aligne le curseur de sélection sur le circuit actuellement actif."""
        self.circuit_index = self.selected_circuit

    def move_circuit_choice(self, delta: int) -> None:
        """Déplace le curseur dans la liste des circuits disponibles."""
        self.circuit_index = (self.circuit_index + delta) % len(CIRCUIT_NAMES)

    def confirm_circuit_choice(self) -> None:
        """Enregistre définitivement le circuit choisi par le joueur."""
        self.selected_circuit = self.circuit_index

    def cancel_circuit_choice(self) -> None:
        """Annule la navigation en cours en replaçant le curseur sur le circuit validé."""
        self.circuit_index = self.selected_circuit

    # --- Choix des voitures ---

    def open_car_choice(self) -> None:
        """Sauvegarde les choix actuels avant d'ouvrir l'écran de personnalisation."""
        # Duplique la liste pour éviter qu'elle ne soit modifiée par référence
        self._car_backup = list(self.car_choice)

    def change_car(self, player: int, delta: int) -> None:
        """Fait défiler la couleur de voiture sélectionnée pour un joueur donné."""
        self.car_choice[player] = (self.car_choice[player] + delta) % len(CAR_NAMES)

    def confirm_car_choice(self) -> None:
        """Valide les nouvelles voitures choisies en mettant à jour la sauvegarde."""
        self._car_backup = list(self.car_choice)

    def cancel_car_choice(self) -> None:
        """Restaure les voitures sauvegardées avant l'ouverture du menu."""
        self.car_choice = list(self._car_backup)

    # --- Course ---

    def start_race(self) -> None:
        """Prépare une nouvelle course en réinitialisant le vainqueur et en chargeant le circuit."""
        self.winner = None
        self.load_circuit()
        self.pause_index = PAUSE_CONTINUER

    def load_circuit(self) -> None:
        """Construit la grille d'objets RoadTile à partir du plan textuel du circuit sélectionné."""
        circuit_data = CIRCUITS[self.selected_circuit]
        grid = []
        for row_idx in range(GRID_ROWS):
            row = []
            for col_idx in range(GRID_COLS):
                terrain, block = LEGENDE[circuit_data[row_idx][col_idx]]
                row.append(RoadTile(col=col_idx, row=row_idx, type=terrain, block=block))
            grid.append(row)
        self.circuit = Circuit(grid=grid)  # Crée l'objet Circuit à partir de cette grille
        self.spawn_cars()  # Fait apparaître les voitures sur le circuit

    def spawn_cars(self) -> None:
        """Instancie les voitures des joueurs sur leurs cases de départ respectives."""
        self.cars = []
        for i in range(NUMBER_OF_PLAYERS):
            col, row = self.circuit.find_block(f"depart{i + 1}")
            self.cars.append(Car(col, row, CAR_COLORS[self.car_choice[i]]))

    def is_race_finished(self) -> bool:
        """Vérifie si un joueur a accompli le nombre de tours requis et enregistre le vainqueur.
        Si les deux joueurs franchissent la ligne d'arrivée en même temps, une égalité est déclarée."""
        finishers = [i + 1 for i, car in enumerate(self.cars) if car.laps >= NB_TOURS]
        if not finishers:
            return False
        # Plusieurs arrivées pendant la même frame : égalité, pas de vainqueur
        self.winner = finishers[0] if len(finishers) == 1 else None
        return True

    # --- Pause ---

    def move_pause(self, delta: int) -> None:
        """Déplace le curseur de sélection dans le menu de pause."""
        self.pause_index = (self.pause_index + delta) % len(PAUSE_OPTIONS)

    def reset_pause(self) -> None:
        """Replace le curseur de pause sur l'option par défaut (Continuer)."""
        self.pause_index = PAUSE_CONTINUER

    # --- Mise à jour d'une frame ---

    def _update_car(self, car: Car) -> None:
        """Applique les effets de la case sous la voiture puis met à jour sa physique."""
        tile = self.circuit.get_tile_at_pixel(car.x, car.y)
        # Traite la sortie hors des limites de l'écran exactement comme une chute dans le vide
        if tile is None or tile.type == "vide":
            car.reset_to_respawn()
            return

        if tile.block == "checkpoint":
            # L'utilisation d'un ensemble (set) évite de valider deux fois le même point de passage
            car.checkpoints.add((tile.col, tile.row))
            car.respawn = (
                tile.col * TILE_SIZE + TILE_SIZE // 2,
                tile.row * TILE_SIZE + TILE_SIZE // 2,
            )
        elif tile.block == "arrivee":
            # Exige d'avoir franchi tous les checkpoints pour empêcher de boucler sur la ligne
            if len(car.checkpoints) == self.circuit.total_checkpoints:
                car.laps += 1
                car.checkpoints.clear()
        elif tile.block == "boost":
            car.speed += BOOST

        car.update_position(tile.type)

    def update(self) -> None:
        """Fait avancer la simulation de toutes les voitures d'une frame si la course est active."""
        if self.state != GameState.RACING or self.circuit is None:  # Si on n'est pas en course, ou si aucun circuit n'est chargé…
            return  # …on ne fait rien (par exemple, les voitures ne bougent pas pendant le menu)
        for car in self.cars:  # Sinon, on fait avancer chaque voiture selon sa vitesse et sa direction
            self._update_car(car)