import random
import pygame

from constants import TILE_SIZE


class RoadTile:
    """Représente une case du circuit (terrain + bloc éventuel)."""

    def __init__(self, col: int, row: int, type: str, block: str | None = None):
        """Initialise la position, le type de terrain et le bloc éventuel de la case."""
        self.col = col  # Numéro de colonne de la case dans la grille (0 à 15)
        self.row = row  # Numéro de ligne de la case dans la grille (0 à 11)
        self.type = type  # Type de la case : "route", "herbe", "terre", "glace" ou "vide"
        self.block = block
        self.sprite: pygame.Surface | None = None  # Image de la case, gardée en mémoire (cache). None au départ, car elle n'est créée qu'au premier affichage

    def get_sprite(self) -> pygame.Surface:
        """Génère et met en cache la texture procédurale de la case selon son terrain et son bloc."""
        # Réutilise la surface déjà dessinée pour éviter de recalculer les pixels à chaque frame
        if self.sprite is not None:
            return self.sprite

        s = TILE_SIZE
        # Graine déterministe liée aux coordonnées pour obtenir un rendu varié mais reproductible
        # Hasard "fixe" propre à chaque case : chaque case garde le même dessin, mais elles sont toutes un peu différentes
        rng = random.Random(self.col * 1000 + self.row)
        surface = pygame.Surface((s, s), pygame.SRCALPHA)  # Image carrée qui accepte la transparence (utile pour la case "vide")

        if self.type == "route":  # ---- ASPHALTE ----
            surface.fill((62, 63, 70))  # Gris foncé de base
            for _ in range(s * s // 4):  # Petits grains de gravier clairs et foncés
                g = rng.randint(-18, 18)
                surface.set_at((rng.randrange(s), rng.randrange(s)), (62 + g, 63 + g, 70 + g))
            if rng.random() < 0.4:  # Une fissure sur environ 40 % des cases
                x, y = rng.randrange(s), rng.randrange(s)
                for _ in range(5):  # La fissure est une suite de petits segments en zigzag
                    nx, ny = x + rng.randint(-6, 6), y + rng.randint(-6, 6)
                    pygame.draw.line(surface, (42, 42, 48), (x, y), (nx, ny), 1)
                    x, y = nx, ny

        elif self.type == "herbe":  # ---- HERBE ----
            surface.fill((58, 125, 48))  # Vert de base
            for _ in range(s * s // 3):  # Variations de teinte pour éviter un aplat uniforme
                g = rng.randint(-15, 15)
                surface.set_at((rng.randrange(s), rng.randrange(s)), (58 + g, 125 + g, 48 + g // 2))
            for _ in range(s * 2):  # Brins d'herbe (petits traits verticaux de plusieurs verts)
                x, y = rng.randrange(s), rng.randrange(s)
                couleur = rng.choice([(78, 160, 60), (45, 105, 38), (95, 178, 72)])
                pygame.draw.line(surface, couleur, (x, y), (x + rng.randint(-2, 2), y - rng.randint(3, 6)))
            for _ in range(rng.randint(0, 2)):  # Quelques petites fleurs jaunes ou blanches
                pygame.draw.circle(surface, rng.choice([(240, 225, 90), (250, 250, 250)]), (rng.randrange(s), rng.randrange(s)), 1)

        elif self.type == "terre":  # ---- TERRE ----
            surface.fill((122, 86, 54))  # Marron de base
            for _ in range(s * s // 3):  # Grain de la terre
                g = rng.randint(-20, 20)
                surface.set_at((rng.randrange(s), rng.randrange(s)), (122 + g, 86 + g, 54 + g))
            for _ in range(s // 6):  # Petits cailloux avec une ombre, pour donner du relief
                x, y, r = rng.randrange(s), rng.randrange(s), rng.randint(1, 3)
                pygame.draw.circle(surface, (90, 64, 42), (x + 1, y + 1), r)  # Ombre (décalée en bas à droite)
                pygame.draw.circle(surface, (155, 135, 110), (x, y), r)  # Caillou

        elif self.type == "glace":  # ---- GLACE ----
            surface.fill((185, 220, 240))  # Bleu très clair de base
            for _ in range(s * s // 5):  # Légères variations de bleu
                g = rng.randint(-12, 12)
                surface.set_at((rng.randrange(s), rng.randrange(s)), (185 + g, 220 + g, 240 + g // 2))
            reflets = pygame.Surface((s, s), pygame.SRCALPHA)  # Calque transparent pour les reflets
            for _ in range(3):  # Reflets diagonaux semi-transparents (effet brillant)
                x = rng.randrange(-s, s)
                pygame.draw.line(reflets, (255, 255, 255, 70), (x, s), (x + s, 0), rng.randint(2, 6))
            surface.blit(reflets, (0, 0))  # Colle les reflets sur la glace
            for _ in range(2):  # Fines fissures blanches dans la glace
                x, y = rng.randrange(s), rng.randrange(s)
                for _ in range(4):
                    nx, ny = x + rng.randint(-8, 8), y + rng.randint(-8, 8)
                    pygame.draw.line(surface, (240, 250, 255), (x, y), (nx, ny), 1)
                    x, y = nx, ny

        # ---- VIDE ---- : on ne dessine rien, la case reste transparente (on voit le fond de la fenêtre)

        # --- Dessin des blocs spéciaux ---
        if self.block == "arrivee":
            cell = s // 4
            for r in range(4):
                for c in range(4):
                    color = (245, 245, 245) if (r + c) % 2 == 0 else (25, 25, 25)
                    pygame.draw.rect(surface, color, (c * cell, r * cell, cell, cell))
        elif self.block == "checkpoint":
            pygame.draw.rect(surface, (70, 170, 255), (4, 4, s - 8, s - 8), 4)
        elif self.block == "boost":
            pygame.draw.polygon(
                surface,
                (255, 165, 0),
                [(s // 4, s // 4), (3 * s // 4, s // 2), (s // 4, 3 * s // 4)],
            )
        elif self.block in ("depart1", "depart2"):
            pygame.draw.rect(surface, (255, 255, 255), (8, 8, s - 16, s - 16), 2)

        self.sprite = surface  # Enregistre l'image dans le cache pour les prochains appels
        return self.sprite  # Renvoie l'image qu'on vient de créer