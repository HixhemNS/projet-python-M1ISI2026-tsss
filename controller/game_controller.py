import pygame  # Bibliothèque du jeu : fenêtre, horloge, clavier, événements
import sys  # Module système, utilisé ici pour arrêter complètement le programme avec sys.exit()
from constants import WINDOW_WIDTH, WINDOW_HEIGHT, FPS, GameState # Importe plusieurs constantes depuis constants.py (les parenthèses permettent d'écrire l'import sur plusieurs lignes)
      # Taille de la fenêtre (1024x768) et nombre d'images par seconde (60)
      # États possibles du jeu (MENU, RACING)

from model.game_model import GameModel  # Le modèle (M) : contient l'état de la partie (circuit, voiture…)
from view.game_view import GameView  # La vue (V) : dessine le modèle à l'écran
from controller.input_handler import InputHandler  # Traduit les touches du clavier en actions ("accelerate", "brake"…)
from controller.state_machine import StateMachine


class GameController:  # Le contrôleur (C) du MVC : il fait tourner le jeu, lit les entrées du joueur et fait le lien entre le modèle et la vue

    def __init__(self):  # Constructeur : prépare tout ce qu'il faut pour lancer le jeu
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))  # Ouvre la fenêtre du jeu (1024x768) et garde la surface sur laquelle on dessinera
        self.clock = pygame.time.Clock()  # Horloge qui sert à limiter la vitesse de la boucle à FPS images par seconde
        self.model = GameModel()  # Crée le modèle du jeu (au départ dans l'état MENU, sans circuit ni voiture)
        self.view = GameView(self.screen)  # Crée la vue en lui donnant l'écran sur lequel dessiner
        self.input_handler = InputHandler()  # Crée le gestionnaire des touches du clavier
        self.state_machine = StateMachine(self.model, self._build_actions())
        self.running = True  # Indique si le jeu doit continuer à tourner. Passer à False arrête la boucle principale

    def _build_actions(self) -> dict:
        """Relie le nom de chaque action de l'automate à une méthode du modèle."""
        m = self.model
        return {
            # MENU
            "menu_up": lambda: m.move_menu(-1),
            "menu_down": lambda: m.move_menu(1),
            "menu_start": m.start_race,
            "open_circuit_choice": m.open_circuit_choice,
            "open_car_choice": m.open_car_choice,
            "quit": self.quit,
            # CHOIX_CIRCUIT
            "circuit_up": lambda: m.move_circuit_choice(-1),
            "circuit_down": lambda: m.move_circuit_choice(1),
            "confirm_circuit": m.confirm_circuit_choice,
            "cancel_circuit": m.cancel_circuit_choice,
            # CHOIX_VOITURES
            "player_up": lambda: m.move_player_cursor(-1),
            "player_down": lambda: m.move_player_cursor(1),
            "car_prev_1": lambda: m.change_car(0, -1),
            "car_next_1": lambda: m.change_car(0, 1),
            "car_prev_2": lambda: m.change_car(1, -1),
            "car_next_2": lambda: m.change_car(1, 1),
            "confirm_cars": m.confirm_car_choice,
            "cancel_cars": m.cancel_car_choice,
            # RACING
            "use_object_1": lambda: m.use_object(0),
            "use_object_2": lambda: m.use_object(1),
            "open_pause": m.reset_pause,
            "end_race": m.end_race,
            # PAUSE
            "pause_up": lambda: m.move_pause(-1),
            "pause_down": lambda: m.move_pause(1),
            "resume": m.reset_pause,
            "back_to_menu": m.reset_pause,
            # FIN_COURSE
            "replay": m.start_race,
        }

    def run(self) -> None:  # Boucle principale du jeu : tourne tant que self.running vaut True
        while self.running:  # Chaque tour de boucle correspond à une frame (une image)
            self.handle_events()  # 1. Traite les événements ponctuels (fermeture de la fenêtre, appui sur une touche)
            self.update()  # 2. Met à jour la logique du jeu (entrées continues, déplacement de la voiture)
            self.render()  # 3. Dessine le nouvel état du jeu à l'écran
            self.clock.tick(FPS)  # 4. Attend le temps qu'il faut pour ne pas dépasser 60 frames par seconde

    def handle_events(self) -> None:  # Parcourt tous les événements reçus depuis la frame précédente
        for event in pygame.event.get():  # Récupère et vide la file d'événements de pygame (clics, touches, fermeture…)
            if event.type == pygame.QUIT:  # Si le joueur a cliqué sur la croix de la fenêtre…
                self.quit()  # …on quitte le jeu

            elif event.type == pygame.KEYDOWN:  # Si une touche vient d'être enfoncée (une seule fois par appui, contrairement à get_pressed)…
                self.handle_keydown(event.key)  # …on traite cette touche selon l'état du jeu

    def handle_keydown(self, key: int) -> None:  # Transmet chaque appui de touche à l'automate, quel que soit l'état du jeu
        self.state_machine.handle_key(key)  # L'automate (state_machine.py) décide quoi faire selon l'état actuel



    def update(self) -> None:  # Met à jour la partie d'une frame
        if self.model.state == GameState.RACING:  # Les voitures ne bougent que pendant la course
            p12_input = self.input_handler.get_inputs()  # Lit les touches actuellement enfoncées
            car1 = self.model.car1  # Récupère la voiture du joueur 1
            car2 = self.model.car2  # Récupère la voiture du joueur 2
            self.apply_input(car1, car2, p12_input)  # Applique les actions des joueurs aux voitures
            le_circuit = self.model.circuit
            la_case1 = le_circuit.get_tile_at_pixel(px=car1.x, py=car1.y)
            la_case2 = le_circuit.get_tile_at_pixel(px=car2.x, py=car2.y)
            self.model.update(la_case1.type if la_case1 is not None else "route", la_case2.type if la_case2 is not None else "route")  # Fait avancer les voitures selon le terrain
        self.state_machine.check_automatic()  # Vérifie les transitions automatiques de l'automate (ex. fin de course)


    def apply_input(self, car1, car2, player_input) -> None:  # Traduit les actions demandées par le joueur en appels de méthodes sur sa voiture
        if player_input['accelerate_1']:  # Si la touche pour avancer est enfoncée…
            car1.accelerate()  # …la voiture accélère vers l'avant
        if player_input['brake_1']:  # Si la touche pour reculer est enfoncée…
            car1.brake()  # …la voiture freine, puis recule une fois arrêtée
        if player_input['turn_left_1']:  # Si la touche pour tourner à gauche est enfoncée…
            car1.turn_left()  # …la voiture tourne à gauche
        if player_input['turn_right_1']:  # Si la touche pour tourner à droite est enfoncée…
            car1.turn_right()  # …la voiture tourne à droite
        if player_input['accelerate_2']:
            car2.accelerate()
        if player_input['brake_2']:
            car2.brake()
        if player_input['turn_left_2']:
            car2.turn_left()
        if player_input['turn_right_2']:
            car2.turn_right()

    def render(self) -> None:  # Affiche l'état actuel du jeu
        self.view.draw(self.model)  # Demande à la vue de dessiner le modèle (le contrôleur ne dessine rien lui-même)

    def quit(self) -> None:  # Arrête proprement le jeu
        self.running = False  # Arrête la boucle principale
        pygame.quit()  # Ferme la fenêtre et libère les ressources de pygame
        sys.exit()  # Termine immédiatement le programme Python
