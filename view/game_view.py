import pygame  # Bibliothèque graphique : dessin, polices, affichage de la fenêtre
from constants import (  # Importe les constantes utiles pour l'affichage
    WINDOW_WIDTH, WINDOW_HEIGHT, TILE_SIZE,  # Taille de la fenêtre (1024x768) et taille d'une case (64 px)
    COLOR_BG, COLOR_TEXT, COLOR_ACCENT, COLOR_PANEL, COLOR_PANEL_BORDER,  # Couleurs de l'interface (fond, texte, jaune d'accent, boutons, bordures)
    GameState,  # États du jeu, pour savoir quel écran dessiner
    MENU_OPTIONS, PAUSE_OPTIONS,  # Textes des options du menu principal et du menu pause
    CIRCUIT_NAMES, CAR_NAMES, NUMBER_OF_PLAYERS,  # Noms des circuits, noms des voitures, nombre de joueurs
)
from model.game_model import GameModel  # Importé pour les annotations de type (la vue lit le modèle mais ne le modifie jamais)


class GameView:  # La vue (V) du MVC : elle dessine à l'écran l'état actuel du modèle

    def __init__(self, screen: pygame.Surface):  # Constructeur : reçoit la surface de la fenêtre créée par le contrôleur
        self.screen = screen  # Surface de la fenêtre sur laquelle tout sera dessiné
        self.font = pygame.font.SysFont("Arial", 24)  # Police Arial taille 24, chargée une seule fois pour écrire les textes (nécessite pygame.init() avant)
        self.small_font = pygame.font.SysFont("Arial", 18)  # Police plus petite pour les aides en bas de l'écran

    def draw(self, model: GameModel) -> None:  # Dessine une frame complète selon l'état du jeu (appelée par le contrôleur 60 fois par seconde)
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
            self._draw_racing(model)  # …on dessine la course figée en arrière-plan
            self._draw_pause(model)  # …puis le menu pause par-dessus
        elif model.state == GameState.FIN_COURSE:  # Si la course est terminée…
            self._draw_racing(model)  # …on dessine la course en arrière-plan
            self._draw_end(model)  # …puis l'écran de fin par-dessus
        pygame.display.flip()  # Affiche réellement à l'écran tout ce qui vient d'être dessiné (double buffering)

    # --- Outils de dessin communs ---

    def _draw_title(self, text: str, y: int) -> None:  # Dessine un titre jaune centré horizontalement
        title_surf = self.font.render(text, True, COLOR_ACCENT)  # Transforme le texte en image (True = lissage), en jaune
        self.screen.blit(title_surf, title_surf.get_rect(center=(WINDOW_WIDTH // 2, y)))  # Colle le titre centré à la hauteur y

    def _draw_button(self, label: str, y: int, selected: bool) -> None:  # Dessine un bouton centré ; l'option sélectionnée est en jaune
        rect = pygame.Rect(0, 0, 360, 50)  # Rectangle du bouton de 360x50 px
        rect.center = (WINDOW_WIDTH // 2, y)  # Centre le bouton horizontalement, à la hauteur y
        pygame.draw.rect(self.screen, COLOR_PANEL, rect, border_radius=8)  # Fond du bouton avec des coins arrondis
        border_color = COLOR_ACCENT if selected else COLOR_PANEL_BORDER  # Bordure jaune si l'option est sélectionnée
        pygame.draw.rect(self.screen, border_color, rect, 2, border_radius=8)  # Bordure de 2 px, sans remplissage
        text_color = COLOR_ACCENT if selected else COLOR_TEXT  # Texte jaune si sélectionné, blanc sinon
        text_surf = self.font.render(label, True, text_color)  # Crée l'image du texte
        self.screen.blit(text_surf, text_surf.get_rect(center=rect.center))  # Colle le texte au centre du bouton

    def _draw_hint(self, text: str) -> None:  # Dessine une ligne d'aide (touches à utiliser) en bas de l'écran
        hint_surf = self.small_font.render(text, True, COLOR_TEXT)  # Crée l'image du texte d'aide
        self.screen.blit(hint_surf, hint_surf.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT - 40)))  # Colle le texte centré, 40 px au-dessus du bas

    def _draw_overlay(self) -> None:  # Assombrit tout l'écran (utilisé pour la pause et la fin de course)
        overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)  # Calque transparent de la taille de la fenêtre
        overlay.fill((0, 0, 0, 160))  # Noir semi-transparent (160 sur 255)
        self.screen.blit(overlay, (0, 0))  # Colle le calque par-dessus la course

    # --- Écrans ---

    def draw_menu(self, model: GameModel) -> None:  # Dessine l'écran du menu principal
        self._draw_title("Jeu de course 2D", 160)  # Titre en haut de l'écran
        for i, label in enumerate(MENU_OPTIONS):  # Parcourt les options dans le même ordre que l'automate
            self._draw_button(label, 320 + i * 80, i == model.menu_index)  # Un bouton tous les 80 px ; l'option choisie est en jaune
        self._draw_hint("Haut / Bas : choisir    Entrée : valider    Échap : quitter")  # Rappel des touches

    def _draw_circuit_choice(self, model: GameModel) -> None:  # Dessine la liste des circuits
        self._draw_title("Choisir le circuit", 140)  # Titre de l'écran
        for i, name in enumerate(CIRCUIT_NAMES):  # Parcourt tous les circuits
            label = name + ("  (actuel)" if i == model.selected_circuit else "")  # Indique le circuit déjà validé
            self._draw_button(label, 240 + i * 70, i == model.circuit_index)  # Le circuit surligné est en jaune
        self._draw_hint("Haut / Bas : choisir    Entrée : valider    Échap : annuler")  # Rappel des touches

    def _draw_car_choice(self, model: GameModel) -> None:  # Dessine le choix des voitures des deux joueurs
        self._draw_title("Choisir les voitures", 160)  # Titre de l'écran
        for i in range(NUMBER_OF_PLAYERS):  # Un bouton par joueur
            label = f"Joueur {i + 1} :  < {CAR_NAMES[model.car_choice[i]]} >"  # Exemple : "Joueur 1 :  < Rouge >"
            self._draw_button(label, 320 + i * 80, i == model.player_cursor)  # Le joueur surligné est en jaune
        self._draw_hint("J1 : Gauche / Droite    J2 : Q / D    Entrée : valider    Échap : annuler")  # Rappel des touches

    def _draw_racing(self, model: GameModel) -> None:  # Dessine l'écran de course : le circuit puis les voitures

        for row_idx, row in enumerate(model.circuit.grid):  # Parcourt chaque ligne de la grille avec son numéro de ligne
            for col_idx, tile in enumerate(row):  # Parcourt chaque case de la ligne avec son numéro de colonne
                sprite = tile.get_sprite(TILE_SIZE)  # Récupère l'image de la case (créée une fois puis gardée en cache)
                self.screen.blit(
                    sprite, (col_idx * TILE_SIZE, row_idx * TILE_SIZE))  # Colle la case à sa position en pixels (numéro de case x 64)

        surf1, rect1 = model.car1.get_rotated_sprite()  # Récupère l'image de la voiture tournée selon son angle et le rectangle centré sur sa position
        self.screen.blit(surf1, rect1)  # Dessine la voiture par-dessus le circuit (l'ordre compte : ce qui est dessiné en dernier apparaît au-dessus)
        surf2, rect2 = model.car2.get_rotated_sprite()
        self.screen.blit(surf2, rect2)

    def _draw_pause(self, model: GameModel) -> None:  # Dessine le menu pause par-dessus la course
        self._draw_overlay()  # Assombrit la course
        self._draw_title("PAUSE", 240)  # Titre de l'écran
        for i, label in enumerate(PAUSE_OPTIONS):  # Parcourt les options "Continuer" et "Menu principal"
            self._draw_button(label, 340 + i * 80, i == model.pause_index)  # L'option choisie est en jaune
        self._draw_hint("Haut / Bas : choisir    Entrée : valider    Échap : reprendre")  # Rappel des touches

    def _draw_end(self, model: GameModel) -> None:  # Dessine l'écran de fin par-dessus la course
        self._draw_overlay()  # Assombrit la course
        self._draw_title("COURSE TERMINÉE", 300)  # Titre de l'écran
        self._draw_hint("Entrée : menu principal    R : rejouer")  # Rappel des touches
