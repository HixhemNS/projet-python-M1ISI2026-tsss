import pygame  # Bibliothèque du jeu : fenêtre, horloge, clavier, événements

from controller.game_controller import GameController


def main():
    """Initialise Pygame, lance le contrôleur principal et libère les ressources à la fermeture."""
    pygame.init()
    pygame.display.set_caption("Projet Python - Jeu de course 2D")

    controller = GameController()
    controller.run()

    # Libère proprement les modules Pygame après la sortie de la boucle principale
    pygame.quit()


if __name__ == "__main__":
    main()