import pygame  # Bibliothèque utilisée ici pour lire l'état du clavier


MAPPING = {
    # Voiture 1 : flèches
    pygame.K_UP:     "accelerate_1",  # Flèche du haut : avancer / accélérer
    pygame.K_DOWN:   "brake_1",       # Flèche du bas : reculer / freiner
    pygame.K_LEFT:   "turn_left_1",   # Flèche de gauche : tourner à gauche
    pygame.K_RIGHT:  "turn_right_1",  # Flèche de droite : tourner à droite

    # Voiture 2 : ZQSD (AZERTY) ou WASD (QWERTY)
    pygame.K_z:      "accelerate_2",  # Z : avancer / accélérer
    pygame.K_w:      "accelerate_2",  # W : avancer / accélérer (clavier QWERTY)
    pygame.K_s:      "brake_2",       # S : reculer / freiner
    pygame.K_q:      "turn_left_2",   # Q : tourner à gauche
    pygame.K_a:      "turn_left_2",   # A : tourner à gauche (clavier QWERTY)
    pygame.K_d:      "turn_right_2",  # D : tourner à droite
}




class InputHandler:  # Fait partie du contrôleur : il traduit les touches pressées en actions compréhensibles par le jeu

    def __init__(self):  # Constructeur
        self.mapping = MAPPING  # Garde le dictionnaire des touches dans un attribut, ce qui permettrait plus tard d'avoir des touches différentes selon le joueur

    def get_inputs(self) -> dict:  # Renvoie un dictionnaire {action: True/False} qui indique quelles actions sont demandées à cette frame
        keys = pygame.key.get_pressed()  # Récupère l'état de TOUTES les touches du clavier : keys[touche] vaut True si la touche est enfoncée en ce moment
        p = {action: False for action in self.mapping.values()}  # Crée un dictionnaire où chaque action vaut False au départ (rien n'est demandé), ici {"accelerate": False}

        for key, action in self.mapping.items():  # Parcourt chaque couple (touche, action) du dictionnaire
            if keys[key]:  # Si cette touche est enfoncée…
                p[action] = True  # …on marque l'action correspondante comme demandée

        return p  # Renvoie le résultat, par exemple {"accelerate": True} si la flèche du haut est enfoncée
