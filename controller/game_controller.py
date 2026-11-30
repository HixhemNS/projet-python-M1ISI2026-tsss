import pygame

from constants import WINDOW_WIDTH, WINDOW_HEIGHT, FPS, GameState
from controller.input_handler import InputHandler
from controller.state_machine import StateMachine
from model.game_model import GameModel
from view.game_view import GameView


class GameController:
    """Contrôleur (C) du MVC : gère la boucle de jeu et les entrées."""

    def __init__(self):
        """Initialise la fenêtre, l'horloge et les composants Modèle, Vue et entrées."""
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))  # Ouvre la fenêtre du jeu (1024x768) et garde la surface sur laquelle on dessinera
        self.clock = pygame.time.Clock()  # Horloge qui sert à limiter la vitesse de la boucle à FPS images par seconde
        self.model = GameModel()  # Crée le modèle du jeu (au départ dans l'état MENU, sans circuit ni voiture)
        self.view = GameView(self.screen)  # Crée la vue en lui donnant l'écran sur lequel dessiner
        self.input_handler = InputHandler()  # Crée le gestionnaire des touches du clavier
        self.state_machine = StateMachine(self.model, self.quit)
        self.running = True  # Indique si le jeu doit continuer à tourner. Passer à False arrête la boucle principale

    def run(self) -> None:
        """Exécute la boucle principale du jeu jusqu'à la demande d'arrêt."""
        while self.running:  # Chaque tour de boucle correspond à une frame (une image)
            self.handle_events()  # 1. Traite les événements ponctuels (fermeture de la fenêtre, appui sur une touche)
            self.update()  # 2. Met à jour la logique du jeu (entrées continues, déplacement de la voiture)
            self.render()  # 3. Dessine le nouvel état du jeu à l'écran
            # Cadence la boucle à FPS images/seconde pour garder une physique constante sur tout PC
            self.clock.tick(FPS)  # 4. Attend le temps qu'il faut pour ne pas dépasser 60 frames par seconde

    def handle_events(self) -> None:
        """Traite les événements ponctuels de la file Pygame (fermeture et appuis de touches)."""
        for event in pygame.event.get():  # Récupère et vide la file d'événements de pygame (clics, touches, fermeture…)
            if event.type == pygame.QUIT:  # Si le joueur a cliqué sur la croix de la fenêtre…
                self.quit()  # …on quitte le jeu
            elif event.type == pygame.KEYDOWN:  # Si une touche vient d'être enfoncée (une seule fois par appui, contrairement à get_pressed)…
                # Les appuis uniques pilotent les menus et transitions plutôt que la conduite continue
                self.state_machine.handle_key(event.key)  # …on traite cette touche selon l'état du jeu

    def update(self) -> None:
        """Met à jour la simulation pendant la course et vérifie les transitions automatiques."""
        if self.model.state == GameState.RACING:  # Les voitures ne bougent que pendant la course
            inputs = self.input_handler.get_inputs()  # Lit les touches actuellement enfoncées
            self.apply_input(inputs)
            self.model.update()
        self.state_machine.check_automatic()  # Vérifie les transitions automatiques de l'automate (ex. fin de course)

    def apply_input(self, player_input: dict) -> None:
        """Traduit l'état des touches maintenues en commandes sur les voitures des joueurs."""
        for i, car in enumerate(self.model.cars):
            # Les clés du dictionnaire d'actions sont numérotées à partir de 1 (joueur 1, joueur 2)
            num = i + 1
            if player_input[f"accelerate_{num}"]:  # Si la touche pour avancer est enfoncée…
                car.accelerate()  # …la voiture accélère vers l'avant
            if player_input[f"brake_{num}"]:  # Si la touche pour reculer est enfoncée…
                car.brake()  # …la voiture freine, puis recule une fois arrêtée
            if player_input[f"turn_left_{num}"]:  # Si la touche pour tourner à gauche est enfoncée…
                car.turn_left()  # …la voiture tourne à gauche
            if player_input[f"turn_right_{num}"]:  # Si la touche pour tourner à droite est enfoncée…
                car.turn_right()  # …la voiture tourne à droite

    def render(self) -> None:
        """Délègue l'affichage de l'état courant du modèle à la vue."""
        self.view.draw(self.model)  # Demande à la vue de dessiner le modèle (le contrôleur ne dessine rien lui-même)

    def quit(self) -> None:
        """Signale l'arrêt de la boucle de jeu pour fermer le programme proprement."""
        self.running = False  # Arrête la boucle principale