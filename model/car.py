import pygame
import math
from constants import (
    CAR_ACCELERATION, CAR_WIDTH, CAR_HEIGHT, TILE_SIZE , CAR_BRAKE , CAR_TURN_SPEED,CAR_GRIP , TERRAIN_GRIP
)


class Car:

    def __init__(self, start_col: int, start_row: int):
        self.x = start_col * TILE_SIZE + TILE_SIZE // 2
        self.y = start_row * TILE_SIZE + TILE_SIZE // 2
        self.speed: float = 0.0
        self.angle: float = 90
        self.move_angle = self.angle  # Direction dans laquelle la voiture se déplace vraiment
        self.sprite = self.build_sprite()

    

    def accelerate(self) -> None:
        """Augmente la vitesse vers l'avant (touche avancer)."""
        self.speed += CAR_ACCELERATION  # Ajoute un peu de vitesse à chaque frame où la touche est enfoncée

    def brake(self) -> None:
        """Freine si la voiture avance, puis recule une fois arrêtée (touche reculer)."""
        self.speed -= CAR_BRAKE  # Diminue la vitesse : freine d'abord, puis passe en négatif = marche arrière

    def turn_left(self) -> None:
        """Fait tourner la voiture vers la gauche (de son point de vue)."""
        self.angle -= CAR_TURN_SPEED  # Diminue l'angle = rotation anti-horaire à l'écran

    def turn_right(self) -> None:
        """Fait tourner la voiture vers la droite (de son point de vue)."""
        self.angle += CAR_TURN_SPEED  # Augmente l'angle = rotation horaire à l'écran


    def update_position(self,type_de_case) -> None:  # Déplace la voiture d'une frame en gérant le dérapage
    # La direction du déplacement rattrape petit à petit la direction du nez : c'est le dérapage
        self.move_angle += (self.angle - self.move_angle) * CAR_GRIP *TERRAIN_GRIP[type_de_case] if type_de_case is not None else 1
        rad = math.radians(self.move_angle)
        self.x += self.speed * math.sin(rad)
        self.y -= self.speed * math.cos(rad)



    def build_sprite(self) -> pygame.Surface:  # Crée et renvoie l'image (sprite) de la voiture, dessinée une seule fois puis réutilisée à chaque frame
        surf = pygame.Surface((CAR_WIDTH, CAR_HEIGHT), pygame.SRCALPHA)  # Surface vide de 30x50 px, transparente grâce à SRCALPHA (utile pour les coins arrondis et la rotation)
        pygame.draw.rect(surf, (255, 255, 0), (0, 0, CAR_WIDTH,CAR_HEIGHT), border_radius=5)  # Dessine sur la surface un rectangle rouge (RGB) qui la remplit entièrement, avec des coins arrondis de 5 px
        return surf  # Renvoie l'image terminée, que la vue pourra faire tourner et afficher à la position de la voiture


    def get_rotated_sprite(self) -> tuple[pygame.Surface, pygame.Rect]:  # Renvoie l'image de la voiture tournée selon son angle, et le rectangle qui indique où l'afficher
        rotated = pygame.transform.rotate(self.sprite, -self.angle)  # Crée une copie tournée du sprite d'origine (angle en degrés). Le signe "-" inverse le sens car pygame tourne dans le sens anti-horaire
        rect = rotated.get_rect(center=(int(self.x), int(self.y)))  # Crée un rectangle de la taille de l'image tournée, centré sur la position de la voiture (int car pygame veut des pixels entiers)
        return rotated, rect  # Renvoie les deux, pour que la vue fasse : screen.blit(rotated, rect)

