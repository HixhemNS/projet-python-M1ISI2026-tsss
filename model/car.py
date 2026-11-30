import math
import pygame

from constants import (
    TILE_SIZE,
    CAR_ACCELERATION,
    CAR_BRAKE,
    CAR_TURN_SPEED,
    CAR_WIDTH,
    CAR_HEIGHT,
    AIR_FRICTION,
    TERRAINS,
)


class Car:
    """Représente une voiture, sa physique de déplacement, son dérapage et sa progression."""

    def __init__(self, start_col: int, start_row: int, color: tuple[int, int, int]):
        """Positionne la voiture au centre de sa case de départ et initialise son état physique."""
        # Ajoute une demi-case pour centrer le véhicule sur la tuile plutôt que sur son coin haut-gauche
        self.x: float = start_col * TILE_SIZE + TILE_SIZE // 2
        self.y: float = start_row * TILE_SIZE + TILE_SIZE // 2
        self.respawn: tuple[float, float] = (self.x, self.y)
        self.speed: float = 0.0
        self.throttle: float = 0.0
        # Oriente initialement la voiture vers la droite (90° par rapport au nord)
        self.angle: float = 90.0
        self.move_angle: float = self.angle  # Direction dans laquelle la voiture se déplace vraiment
        self.drifting: bool = False
        self.checkpoints: set[tuple[int, int]] = set()
        self.laps: int = 0
        self.color = color
        self.sprite = self.build_sprite()

    def accelerate(self) -> None:
        """Applique une poussée vers l'avant pour la frame courante."""
        self.throttle = CAR_ACCELERATION  # Ajoute un peu de vitesse à chaque frame où la touche est enfoncée

    def brake(self) -> None:
        """Applique une poussée de freinage ou de marche arrière pour la frame courante."""
        self.throttle = -CAR_BRAKE  # Diminue la vitesse : freine d'abord, puis passe en négatif = marche arrière

    def turn_left(self) -> None:
        """Fait pivoter le châssis vers la gauche proportionnellement à la vitesse."""
        # Empêche de tourner sur place à l'arrêt et inverse le braquage en marche arrière
        self.angle -= CAR_TURN_SPEED * max(-1.0, min(1.0, self.speed / 2))  # Diminue l'angle = rotation anti-horaire à l'écran

    def turn_right(self) -> None:
        """Fait pivoter le châssis vers la droite proportionnellement à la vitesse."""
        # Empêche de tourner sur place à l'arrêt et inverse le braquage en marche arrière
        self.angle += CAR_TURN_SPEED * max(-1.0, min(1.0, self.speed / 2))  # Augmente l'angle = rotation horaire à l'écran

    def reset_to_respawn(self) -> None:
        """Replace la voiture à son dernier point de passage avec une vitesse nulle après une sortie."""
        self.x, self.y = self.respawn
        self.speed = 0.0
        self.throttle = 0.0
        self.drifting = False
        self.move_angle = self.angle

    def update_position(self, terrain: str) -> None:
        """Calcule la vitesse, le dérapage et la nouvelle position selon le terrain sous la voiture."""
        traction, adherence, frottement = TERRAINS[terrain]
        self.speed += self.throttle * traction
        # Réinitialise l'accélération pour que la voiture ralentisse dès que la touche est relâchée
        self.throttle = 0.0

        # Le dérapage apparaît quand la direction réelle (move_angle) diverge trop du cap (angle)
        ecart = self.angle - self.move_angle
        # Réduit le seuil d'adhérence à haute vitesse ; max(..., 1.0) évite la division par zéro
        limite = adherence / max(abs(self.speed), 1.0)
        self.drifting = abs(ecart) > limite
        # Fait converger progressivement la trajectoire vers l'orientation du véhicule
        self.move_angle += max(-limite, min(limite, ecart))

        if self.drifting:
            self.speed *= 1 - frottement
        self.speed *= 1 - AIR_FRICTION

        # Dans Pygame, 0° pointe vers le haut et l'axe Y est inversé vers le bas
        rad = math.radians(self.move_angle)
        self.x += self.speed * math.sin(rad)
        self.y -= self.speed * math.cos(rad)

    def build_sprite(self) -> pygame.Surface:
        """Génère la surface graphique rectangulaire de la voiture dans sa couleur."""
        # Surface de 30x50 px, transparente grâce à SRCALPHA (utile pour les coins arrondis et la rotation)
        surf = pygame.Surface((CAR_WIDTH, CAR_HEIGHT), pygame.SRCALPHA)
        # Dessine sur la surface un rectangle qui la remplit entièrement, avec des coins arrondis de 5 px
        pygame.draw.rect(surf, self.color, (0, 0, CAR_WIDTH, CAR_HEIGHT), border_radius=5)
        return surf  # Renvoie l'image terminée, que la vue pourra faire tourner et afficher à la position de la voiture

    def get_rotated_sprite(self) -> tuple[pygame.Surface, pygame.Rect]:
        """Retourne l'image de la voiture pivotée selon son angle et centrée sur sa position."""
        # Crée une copie tournée du sprite d'origine. Le signe "-" inverse le sens car pygame tourne dans le sens anti-horaire
        rotated = pygame.transform.rotate(self.sprite, -self.angle)
        # Recentre le rectangle englobant dont la taille varie lors de la rotation
        rect = rotated.get_rect(center=(int(self.x), int(self.y)))
        return rotated, rect