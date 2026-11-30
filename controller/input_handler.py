import pygame  # Bibliothèque utilisée ici pour lire l'état du clavier


MAPPING = {
    # Joueur 2 : flèches
    pygame.K_UP: "accelerate_2",     # Flèche du haut : avancer / accélérer
    pygame.K_DOWN: "brake_2",        # Flèche du bas : reculer / freiner
    pygame.K_LEFT: "turn_left_2",    # Flèche de gauche : tourner à gauche
    pygame.K_RIGHT: "turn_right_2",  # Flèche de droite : tourner à droite

    # Joueur 1 : ZQSD (AZERTY) ou WASD (QWERTY)
    pygame.K_z: "accelerate_1",      # Z : avancer / accélérer
    pygame.K_w: "accelerate_1",      # W : avancer / accélérer (clavier QWERTY)
    pygame.K_s: "brake_1",           # S : reculer / freiner
    pygame.K_q: "turn_left_1",       # Q : tourner à gauche
    pygame.K_a: "turn_left_1",       # A : tourner à gauche (clavier QWERTY)
    pygame.K_d: "turn_right_1",      # D : tourner à droite
}


class InputHandler:
    """Lit l'état continu du clavier et le convertit en actions abstraites par joueur."""

    def __init__(self):
        """Associe la table de correspondance clavier au gestionnaire d'entrées."""
        self.mapping = MAPPING  # Garde le dictionnaire des touches dans un attribut, ce qui permettrait plus tard d'avoir des touches différentes selon le joueur

    def get_inputs(self) -> dict:
        """Retourne un dictionnaire indiquant pour chaque action si une touche associée est maintenue."""
        # get_pressed() permet de détecter un maintien continu, contrairement aux événements KEYDOWN
        keys = pygame.key.get_pressed()  # Récupère l'état de TOUTES les touches du clavier : keys[touche] vaut True si la touche est enfoncée en ce moment
        # Regroupe plusieurs touches physiques (ex. Z et W) sous une même action logique
        pressed = {action: False for action in self.mapping.values()}  # Crée un dictionnaire où chaque action vaut False au départ (rien n'est demandé), ici {"accelerate": False}
        for key, action in self.mapping.items():  # Parcourt chaque couple (touche, action) du dictionnaire
            if keys[key]:  # Si cette touche est enfoncée…
                pressed[action] = True  # …on marque l'action correspondante comme demandée
        return pressed  # Renvoie le résultat, par exemple {"accelerate": True} si la flèche du haut est enfoncée