import pygame

from constants import (
    GameState,
    MENU_JOUER, MENU_CHOISIR_CIRCUIT, MENU_CHOISIR_VOITURES, MENU_QUITTER,
    PAUSE_CONTINUER, PAUSE_MENU_PRINCIPAL,
)


class StateMachine:
    """Gère les écrans du jeu (menu, course, pause...) et les touches du clavier."""

    def __init__(self, model, actions):
        self.model = model      # Contient l'état actuel du jeu (model.state)
        self.actions = actions  # Dictionnaire : nom de l'action -> fonction à appeler

    # ---------- Petites fonctions utiles ----------

    def faire(self, action):
        """Lance une action sans changer d'écran."""
        self.actions[action]()

    def aller_a(self, nouvel_etat, action):
        """Change d'écran, puis lance l'action."""
        self.model.state = nouvel_etat
        self.actions[action]()

    # ---------- Quand on appuie sur une touche ----------

    def handle_key(self, key):
        """Appelle la bonne fonction selon l'écran actuel."""
        etat = self.model.state

        if etat == GameState.MENU:
            self.touche_menu(key)
        elif etat == GameState.CHOIX_CIRCUIT:
            self.touche_choix_circuit(key)
        elif etat == GameState.CHOIX_VOITURES:
            self.touche_choix_voitures(key)
        elif etat == GameState.RACING:
            self.touche_course(key)
        elif etat == GameState.PAUSE:
            self.touche_pause(key)
        elif etat == GameState.FIN_COURSE:
            self.touche_fin_course(key)

    # ---------- Menu principal ----------

    def touche_menu(self, key):
        if key == pygame.K_UP:
            self.faire("menu_up")
        elif key == pygame.K_DOWN:
            self.faire("menu_down")
        elif key == pygame.K_ESCAPE:
            self.faire("quit")
        elif key == pygame.K_RETURN:
            choix = self.model.menu_index
            if choix == MENU_JOUER:
                self.aller_a(GameState.RACING, "menu_start")
            elif choix == MENU_CHOISIR_CIRCUIT:
                self.aller_a(GameState.CHOIX_CIRCUIT, "open_circuit_choice")
            elif choix == MENU_CHOISIR_VOITURES:
                self.aller_a(GameState.CHOIX_VOITURES, "open_car_choice")
            elif choix == MENU_QUITTER:
                self.faire("quit")

    # ---------- Choix du circuit ----------

    def touche_choix_circuit(self, key):
        if key == pygame.K_UP:
            self.faire("circuit_up")
        elif key == pygame.K_DOWN:
            self.faire("circuit_down")
        elif key == pygame.K_RETURN:
            self.aller_a(GameState.MENU, "confirm_circuit")
        elif key == pygame.K_ESCAPE:
            self.aller_a(GameState.MENU, "cancel_circuit")

    # ---------- Choix des voitures ----------

    def touche_choix_voitures(self, key):
        if key == pygame.K_q:
            self.faire("car_prev_1")
        elif key == pygame.K_d:
            self.faire("car_next_1")
        elif key == pygame.K_LEFT:
            self.faire("car_prev_2")
        elif key == pygame.K_RIGHT:
            self.faire("car_next_2")
        elif key == pygame.K_RETURN:
            self.aller_a(GameState.MENU, "confirm_cars")
        elif key == pygame.K_ESCAPE:
            self.aller_a(GameState.MENU, "cancel_cars")

    # ---------- Pendant la course ----------
    # La conduite (Z/S/Q/D, flèches...) n'est pas gérée ici, mais dans InputHandler.

    def touche_course(self, key):
        if key == pygame.K_SPACE:
            self.faire("use_object_1")
        elif key == pygame.K_RETURN:
            self.faire("use_object_2")
        elif key == pygame.K_ESCAPE:
            self.aller_a(GameState.PAUSE, "open_pause")

    # ---------- Menu pause ----------

    def touche_pause(self, key):
        if key == pygame.K_UP:
            self.faire("pause_up")
        elif key == pygame.K_DOWN:
            self.faire("pause_down")
        elif key == pygame.K_ESCAPE:
            self.aller_a(GameState.RACING, "resume")
        elif key == pygame.K_RETURN:
            choix = self.model.pause_index
            if choix == PAUSE_CONTINUER:
                self.aller_a(GameState.RACING, "resume")
            elif choix == PAUSE_MENU_PRINCIPAL:
                self.aller_a(GameState.MENU, "back_to_menu")

    # ---------- Fin de course ----------

    def touche_fin_course(self, key):
        if key == pygame.K_RETURN:
            self.aller_a(GameState.MENU, "back_to_menu")
        elif key == pygame.K_r:
            self.aller_a(GameState.RACING, "replay")

    # ---------- Vérifié à chaque image (sans touche) ----------

    def check_automatic(self):
        """Si la course est finie, on passe à l'écran de fin."""
        if self.model.state == GameState.RACING and self.model.is_race_finished():
            self.aller_a(GameState.FIN_COURSE, "end_race")
