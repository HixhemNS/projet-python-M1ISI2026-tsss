from constants import (
    GameState, GRID_ROWS, GRID_COLS, LEGENDE, CIRCUITS,  # Importe les états du jeu (MENU, RACING) et la taille de la grille (12 lignes, 16 colonnes)
    MENU_OPTIONS, MENU_JOUER,
    PAUSE_OPTIONS, PAUSE_CONTINUER,
    CIRCUIT_NAMES, CAR_NAMES, NUMBER_OF_PLAYERS,
)
from model.car import Car  # Classe de la voiture
from model.circuit import Circuit  # Classe du circuit (la grille de cases)
from model.road_tile import RoadTile  # Classe d'une case de route


class GameModel:  # Modèle principal du jeu (le "M" du MVC) : il contient tout l'état de la partie (état, circuit, voiture)

    def __init__(self):  # Constructeur : crée un modèle vide, au départ dans le menu
        self.state: str = GameState.MENU  # État actuel du jeu. On commence dans le menu
        self.menu_index: int = MENU_JOUER      # Option surlignée dans MENU
        self.pause_index: int = PAUSE_CONTINUER  # Option surlignée dans PAUSE
        self.circuit_index: int = 0            # Circuit surligné dans CHOIX_CIRCUIT
        self.selected_circuit: int = 0         # Circuit validé, utilisé par la course
        self.car_choice: list[int] = [0] * NUMBER_OF_PLAYERS   # Voiture choisie par J1 et J2
        self.player_cursor: int = 0            # Joueur surligné dans CHOIX_VOITURES
        self._car_backup: list[int] = list(self.car_choice)    # Copie pour annuler avec Échap
        self.circuit: Circuit | None = None  # Le circuit n'existe pas encore (None) : il sera créé quand on lance une course
        self.car1: Car | None = None
        self.car2: Car | None = None

    # --- Menu principal ---

    def move_menu(self, delta: int) -> None:
        """Change l'option surlignée dans MENU. delta vaut -1 ou +1."""
        self.menu_index = (self.menu_index + delta) % len(MENU_OPTIONS)

    # --- Choix du circuit ---

    def open_circuit_choice(self) -> None:
        """Surligne le circuit validé quand on entre dans CHOIX_CIRCUIT."""
        self.circuit_index = self.selected_circuit

    def move_circuit_choice(self, delta: int) -> None:
        """Change le circuit surligné. delta vaut -1 ou +1."""
        self.circuit_index = (self.circuit_index + delta) % len(CIRCUIT_NAMES)

    def confirm_circuit_choice(self) -> None:
        """Valide le circuit surligné."""
        self.selected_circuit = self.circuit_index

    def cancel_circuit_choice(self) -> None:
        """Annule le surlignage : le circuit surligné revient au circuit validé."""
        self.circuit_index = self.selected_circuit

    # --- Choix des voitures ---

    def open_car_choice(self) -> None:
        """Sauvegarde les voitures actuelles pour pouvoir les restaurer avec Échap."""
        self._car_backup = list(self.car_choice)
        self.player_cursor = 0

    def move_player_cursor(self, delta: int) -> None:
        """Change le joueur surligné. delta vaut -1 ou +1."""
        self.player_cursor = (self.player_cursor + delta) % NUMBER_OF_PLAYERS

    def change_car(self, player: int, delta: int) -> None:
        """Change la voiture du joueur donné (0 = J1, 1 = J2). delta vaut -1 ou +1."""
        self.car_choice[player] = (self.car_choice[player] + delta) % len(CAR_NAMES)

    def confirm_car_choice(self) -> None:
        """Valide les voitures choisies."""
        self._car_backup = list(self.car_choice)

    def cancel_car_choice(self) -> None:
        """Restaure les voitures sauvegardées à l'ouverture de CHOIX_VOITURES."""
        self.car_choice = list(self._car_backup)

    # --- Course ---

    def start_race(self) -> None:
        """Charge le circuit validé et place les voitures. Sert à JOUER et à REJOUER."""
        self.load_circuit(CIRCUIT_NAMES[self.selected_circuit])
        self.pause_index = PAUSE_CONTINUER

    def load_circuit(self, CIRCUIT: str) -> None:  # Construit le circuit à partir de son nom, puis place les voitures

        if CIRCUIT == "circuit 1":
            circuit = CIRCUITS[0]
        elif CIRCUIT == "circuit 2":
            circuit = CIRCUITS[1]
        elif CIRCUIT == "circuit 3":
            circuit = CIRCUITS[2]
        elif CIRCUIT == "circuit 4":
            circuit = CIRCUITS[3]
        else:
            circuit = CIRCUITS[4]

        grid = [[RoadTile(col=col_idx, row=row_idx, type=LEGENDE[circuit[row_idx][col_idx]])
                 for col_idx in range(GRID_COLS)] for row_idx in range(GRID_ROWS)]
        self.circuit = Circuit(grid=grid)  # Crée l'objet Circuit à partir de cette grille
        self.spawn_car()  # Fait apparaître les voitures sur le circuit

    def spawn_car(self) -> None:  # Crée les voitures à leur position de départ
        self.car1 = Car(1, 1)  # Nouvelle voiture placée en (1, 1). Vérifie dans car.py s'il s'agit de pixels ou de cases
        self.car2 = Car(1, 2)

    def is_race_finished(self) -> bool:
        """Garde de la transition RACING vers FIN_COURSE.

        Renvoie toujours False : les points de passage et les tours ne sont pas encore codés.
        """
        return False

    def use_object(self, player: int) -> None:
        """Utilise l'objet du joueur donné. Les objets ne sont pas encore codés."""
        pass

    def end_race(self) -> None:
        """Action de la transition vers FIN_COURSE. Rien à faire pour l'instant."""
        pass

    # --- Pause ---

    def move_pause(self, delta: int) -> None:
        """Change l'option surlignée dans PAUSE. delta vaut -1 ou +1."""
        self.pause_index = (self.pause_index + delta) % len(PAUSE_OPTIONS)

    def reset_pause(self) -> None:
        """Remet l'option surlignée de PAUSE sur Continuer."""
        self.pause_index = PAUSE_CONTINUER

    # --- Mise à jour d'une frame ---

    def update(self, type_de_la_case1, type_de_la_case2) -> None:  # Met à jour le jeu d'une frame (appelée 60 fois par seconde par le contrôleur)
        if self.state != GameState.RACING or self.circuit is None:  # Si on n'est pas en course, ou si aucun circuit n'est chargé…
            return  # …on ne fait rien (par exemple, les voitures ne bougent pas pendant le menu)
        self.car1.update_position(type_de_la_case1)  # Sinon, on fait avancer la voiture selon sa vitesse et sa direction
        self.car2.update_position(type_de_la_case2)
