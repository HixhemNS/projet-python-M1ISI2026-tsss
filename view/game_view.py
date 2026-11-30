from email.mime import message
from xml.parsers.expat import model

import pygame

from constants import (
    WINDOW_WIDTH,
    WINDOW_HEIGHT,
    COLOR_BG,
    COLOR_TEXT,
    COLOR_ACCENT,
    COLOR_PANEL,
    COLOR_PANEL_BORDER,
    GameState,
    MENU_OPTIONS,
    CIRCUIT_NAMES,
    NUMBER_OF_PLAYERS,
    CAR_NAMES,
    TILE_SIZE,
    NB_TOURS,
    PAUSE_OPTIONS,
)
from model.game_model import GameModel


class GameView:
    """Vue (V) du MVC."""

    def __init__(self, screen: pygame.Surface):
        """Initialise la vue avec la surface d'affichage principale et les polices."""
        self.screen = screen  # Surface de la fenêtre sur laquelle tout sera dessiné
        self.font = pygame.font.SysFont("Arial", 24)  # Police Arial taille 24, chargée une seule fois pour écrire les textes (nécessite pygame.init() avant)
        self.small_font = pygame.font.SysFont("Arial", 18)  # Police plus petite pour les aides en bas de l'écran

    def draw(self, model: GameModel) -> None:
        """Dessine l'écran correspondant à l'état courant du modèle et rafraîchit la fenêtre."""
        self.screen.fill(COLOR_BG)  # Efface l'image précédente en remplissant tout l'écran avec la couleur de fond
        if model.state == GameState.MENU:  # Si on est dans le menu…
            self.draw_menu(model)  # …on dessine le menu
        elif model.state == GameState.CHOIX_CIRCUIT:  # Si on choisit le circuit…
            self._draw_circuit_choice(model)  # …on dessine la liste des circuits
        elif model.state == GameState.CHOIX_VOITURES:  # Si on choisit les voitures…
            self._draw_car_choice(model)  # …on dessine le choix des voitures des deux joueurs
        elif model.state == GameState.RACING:  # Si on est en course…
            self._draw_racing(model)  # …on dessine le circuit et les voitures
        elif model.state == GameState.PAUSE:  # Si la course est en pause…
            # Dessine d'abord la course figée pour afficher le menu de pause en transparence par-dessus
            self._draw_racing(model)  # …on dessine la course figée en arrière-plan
            self._draw_pause(model)  # …puis le menu pause par-dessus
        elif model.state == GameState.FIN_COURSE:  # Si la course est terminée…
            # Conserve l'aperçu de l'arrivée en arrière-plan sous l'écran des résultats
            self._draw_racing(model)  # …on dessine la course en arrière-plan
            self._draw_end(model)  # …puis l'écran de fin par-dessus
        # Met à jour tout l'écran d'un seul bloc (double buffering) pour éviter le scintillement
        pygame.display.flip()  # Affiche réellement à l'écran tout ce qui vient d'être dessiné (double buffering)

    # --- Outils de dessin communs ---

    def _draw_title(self, text: str, y: int) -> None:
        """Affiche un titre centré horizontalement à la hauteur spécifiée."""
        title_surf = self.font.render(text, True, COLOR_ACCENT)  # Transforme le texte en image (True = lissage), en jaune
        self.screen.blit(title_surf, title_surf.get_rect(center=(WINDOW_WIDTH // 2, y)))  # Colle le titre centré à la hauteur y

    def _draw_button(self, label: str, y: int, selected: bool) -> None:
        """Dessine un bouton centré avec mise en évidence visuelle s'il est sélectionné."""
        rect = pygame.Rect(0, 0, 360, 50)  # Rectangle du bouton de 360x50 px
        rect.center = (WINDOW_WIDTH // 2, y)  # Centre le bouton horizontalement, à la hauteur y
        pygame.draw.rect(self.screen, COLOR_PANEL, rect, border_radius=8)  # Fond du bouton avec des coins arrondis
        border_color = COLOR_ACCENT if selected else COLOR_PANEL_BORDER  # Bordure jaune si l'option est sélectionnée
        pygame.draw.rect(self.screen, border_color, rect, 2, border_radius=8)  # Bordure de 2 px, sans remplissage
        text_color = COLOR_ACCENT if selected else COLOR_TEXT  # Texte jaune si sélectionné, blanc sinon
        text_surf = self.font.render(label, True, text_color)  # Crée l'image du texte
        self.screen.blit(text_surf, text_surf.get_rect(center=rect.center))  # Colle le texte au centre du bouton

    def _draw_hint(self, text: str) -> None:
        """Affiche une ligne d'aide sur les touches en bas de l'écran."""
        hint_surf = self.small_font.render(text, True, COLOR_TEXT)  # Crée l'image du texte d'aide
        self.screen.blit(hint_surf, hint_surf.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT - 40)))  # Colle le texte centré, 40 px au-dessus du bas

    def _draw_overlay(self) -> None:
        """Assombrit l'arrière-plan pour améliorer la lisibilité des menus superposés."""
        # SRCALPHA est requis pour que la quatrième composante (160) gère la semi-transparence
        overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)  # Calque transparent de la taille de la fenêtre
        overlay.fill((0, 0, 0, 160))  # Noir semi-transparent (160 sur 255)
        self.screen.blit(overlay, (0, 0))  # Colle le calque par-dessus la course

    # --- Écrans ---

    def draw_menu(self, model: GameModel) -> None:
        """Affiche le titre du jeu et les boutons de navigation du menu principal."""
        self._draw_title("Jeu de course 2D", 160)  # Titre en haut de l'écran
        for i, label in enumerate(MENU_OPTIONS):  # Parcourt les options dans le même ordre que l'automate
            self._draw_button(label, 320 + i * 80, i == model.menu_index)  # Un bouton tous les 80 px ; l'option choisie est en jaune
        self._draw_hint("Haut / Bas : choisir    Entrée : valider    Échap : quitter")  # Rappel des touches

    def _draw_circuit_choice(self, model: GameModel) -> None:
        """Affiche la liste des circuits en distinguant le circuit actif de celui survolé."""
        self._draw_title("Choisir le circuit", 140)  # Titre de l'écran
        for i, name in enumerate(CIRCUIT_NAMES):  # Parcourt tous les circuits
            label = name + ("  (actuel)" if i == model.selected_circuit else "")  # Indique le circuit déjà validé
            self._draw_button(label, 240 + i * 70, i == model.circuit_index)  # Le circuit surligné est en jaune
        self._draw_hint("Haut / Bas : choisir    Entrée : valider    Échap : annuler")  # Rappel des touches

    def _draw_car_choice(self, model: GameModel) -> None:
        """Affiche les sélecteurs de couleur de voiture pour chacun des deux joueurs."""
        self._draw_title("Choisir les voitures", 160)  # Titre de l'écran
        for i in range(NUMBER_OF_PLAYERS):  # Un bouton par joueur
            label = f"Joueur {i + 1} :  < {CAR_NAMES[model.car_choice[i]]} >"  # Exemple : "Joueur 1 :  < Rouge >"
            self._draw_button(label, 320 + i * 80, True)
        self._draw_hint("J1 : Q / D    J2 : Gauche / Droite    Entrée : valider    Échap : annuler")  # Rappel des touches

    def _draw_racing(self, model: GameModel) -> None:
        """Dessine la grille du circuit, les voitures orientées et le compteur de tours."""
        for row_idx, row in enumerate(model.circuit.grid):  # Parcourt chaque ligne de la grille avec son numéro de ligne
            for col_idx, tile in enumerate(row):  # Parcourt chaque case de la ligne avec son numéro de colonne
                # Récupère l'image de la case (créée une fois puis gardée en cache)
                self.screen.blit(tile.get_sprite(), (col_idx * TILE_SIZE, row_idx * TILE_SIZE))

        for i, car in enumerate(model.cars):
            # Récupère l'image de la voiture tournée selon son angle et le rectangle centré sur sa position
            surf, rect = car.get_rotated_sprite()
            # Dessine la voiture par-dessus le circuit (l'ordre compte : ce qui est dessiné en dernier apparaît au-dessus)
            self.screen.blit(surf, rect)
            hud = self.small_font.render(f"J{i + 1} : Tour {car.laps}/{NB_TOURS}", True, COLOR_TEXT)
            # Place le score du joueur 1 à gauche et celui du joueur 2 à droite de l'écran
            x = 24 if i == 0 else WINDOW_WIDTH - hud.get_width() - 24
            rect = hud.get_rect(topleft=(x, 24))
            pygame.draw.rect(self.screen, COLOR_PANEL, rect.inflate(16, 8), border_radius=6)
            self.screen.blit(hud, rect)

    def _draw_pause(self, model: GameModel) -> None:
        """Affiche le menu de pause superposé à la course."""
        self._draw_overlay()  # Assombrit la course
        self._draw_title("PAUSE", 240)  # Titre de l'écran
        for i, label in enumerate(PAUSE_OPTIONS):  # Parcourt les options "Continuer" et "Menu principal"
            self._draw_button(label, 340 + i * 80, i == model.pause_index)  # L'option choisie est en jaune
        self._draw_hint("Haut / Bas : choisir    Entrée : valider    Échap : reprendre")  # Rappel des touches

    def _draw_end(self, model: GameModel) -> None:
        """Affiche l'écran de fin de course avec l'annonce du joueur gagnant."""
        self._draw_overlay()  # Assombrit la course
        self._draw_title("COURSE TERMINÉE", 270)  # Titre de l'écran
        if model.winner is not None:
            message = f"Joueur {model.winner} gagne la course !"
        else:
            message = "Égalité !"
        winner_surf = self.font.render(message, True, COLOR_TEXT)
        self.screen.blit(winner_surf, winner_surf.get_rect(center=(WINDOW_WIDTH // 2, 330)))
        self._draw_hint("Entrée : menu principal    R : rejouer")  # Rappel des touches