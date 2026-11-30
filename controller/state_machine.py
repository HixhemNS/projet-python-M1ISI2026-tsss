import pygame

from constants import (
    GameState,
    MENU_JOUER,
    MENU_CHOISIR_CIRCUIT,
    MENU_CHOISIR_VOITURES,
    MENU_QUITTER,
    PAUSE_CONTINUER,
    PAUSE_MENU_PRINCIPAL,
)


class StateMachine:
    """Automate à états finis gérant les écrans du jeu et les touches."""

    def __init__(self, model, quit_callback):
        """Initialise l'automate avec le modèle à piloter et la fonction d'arrêt du jeu."""
        self.model = model
        self.quit_callback = quit_callback

    def handle_key(self, key: int) -> None:
        """Redirige l'appui d'une touche vers le gestionnaire correspondant à l'état courant."""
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

    def touche_menu(self, key: int) -> None:
        """Gère la navigation et la validation des options dans le menu principal."""
        if key == pygame.K_UP:
            self.model.move_menu(-1)
        elif key == pygame.K_DOWN:
            self.model.move_menu(1)
        elif key == pygame.K_ESCAPE:
            self.quit_callback()
        elif key == pygame.K_RETURN:
            choix = self.model.menu_index
            if choix == MENU_JOUER:
                self.model.state = GameState.RACING
                self.model.start_race()
            elif choix == MENU_CHOISIR_CIRCUIT:
                self.model.state = GameState.CHOIX_CIRCUIT
                self.model.open_circuit_choice()
            elif choix == MENU_CHOISIR_VOITURES:
                self.model.state = GameState.CHOIX_VOITURES
                self.model.open_car_choice()
            elif choix == MENU_QUITTER:
                self.quit_callback()

    # ---------- Choix du circuit ----------

    def touche_choix_circuit(self, key: int) -> None:
        """Gère la sélection, la confirmation ou l'annulation du circuit."""
        if key == pygame.K_UP:
            self.model.move_circuit_choice(-1)
        elif key == pygame.K_DOWN:
            self.model.move_circuit_choice(1)
        elif key == pygame.K_RETURN:
            self.model.confirm_circuit_choice()
            self.model.state = GameState.MENU
        elif key == pygame.K_ESCAPE:
            # Restaure le circuit précédemment validé si le joueur annule sa sélection
            self.model.cancel_circuit_choice()
            self.model.state = GameState.MENU

    # ---------- Choix des voitures ----------

    def touche_choix_voitures(self, key: int) -> None:
        """Gère le changement de couleur de voiture pour chaque joueur et la validation."""
        if key == pygame.K_q:
            self.model.change_car(0, -1)
        elif key == pygame.K_d:
            self.model.change_car(0, 1)
        elif key == pygame.K_LEFT:
            self.model.change_car(1, -1)
        elif key == pygame.K_RIGHT:
            self.model.change_car(1, 1)
        elif key == pygame.K_RETURN:
            self.model.confirm_car_choice()
            self.model.state = GameState.MENU
        elif key == pygame.K_ESCAPE:
            # Restaure les choix initiaux pour ignorer les modifications non validées
            self.model.cancel_car_choice()
            self.model.state = GameState.MENU

    # ---------- Pendant la course ----------
    # La conduite (Z/S/Q/D, flèches...) n'est pas gérée ici, mais dans InputHandler.

    def touche_course(self, key: int) -> None:
        """Met la course en pause lorsque le joueur appuie sur Échap."""
        if key == pygame.K_ESCAPE:
            self.model.reset_pause()
            self.model.state = GameState.PAUSE

    # ---------- Menu pause ----------

    def touche_pause(self, key: int) -> None:
        """Gère la navigation dans le menu de pause et la reprise ou le retour au menu."""
        if key == pygame.K_UP:
            self.model.move_pause(-1)
        elif key == pygame.K_DOWN:
            self.model.move_pause(1)
        elif key == pygame.K_ESCAPE:
            self.model.reset_pause()
            self.model.state = GameState.RACING
        elif key == pygame.K_RETURN:
            choix = self.model.pause_index
            self.model.reset_pause()
            if choix == PAUSE_CONTINUER:
                self.model.state = GameState.RACING
            elif choix == PAUSE_MENU_PRINCIPAL:
                self.model.state = GameState.MENU

    # ---------- Fin de course ----------

    def touche_fin_course(self, key: int) -> None:
        """Permet de revenir au menu principal ou de relancer immédiatement la course."""
        if key == pygame.K_RETURN:
            self.model.reset_pause()
            self.model.state = GameState.MENU
        elif key == pygame.K_r:
            self.model.state = GameState.RACING
            self.model.start_race()

    # ---------- Vérifié à chaque image (sans touche) ----------

    def check_automatic(self) -> None:
        """Déclenche automatiquement l'écran de fin dès qu'un joueur atteint le nombre de tours requis."""
        if self.model.state == GameState.RACING and self.model.is_race_finished():
            self.model.state = GameState.FIN_COURSE