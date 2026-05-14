"""Point d'entrée : initialisation pygame et boucle principale à 60 fps."""

import sys

import pygame

from constants import FPS, WINDOW_HEIGHT, WINDOW_WIDTH
from game import Game
from renderer import Renderer


def main() -> None:
    """Initialise pygame, crée la fenêtre et lance la boucle de jeu."""
    pygame.init()
    pygame.display.set_caption("Snake 2D")
    surface = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))

    font_large = pygame.font.SysFont("consolas", 64, bold=True)
    font_medium = pygame.font.SysFont("consolas", 32)
    font_small = pygame.font.SysFont("consolas", 20)

    renderer = Renderer(surface, font_large, font_medium, font_small)
    game = Game(surface, renderer)

    clock = pygame.time.Clock()

    while True:
        dt = clock.tick(FPS) / 1000.0

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            game.handle_event(event)

        game.update(dt)
        game.draw()
        pygame.display.flip()


if __name__ == "__main__":
    main()
