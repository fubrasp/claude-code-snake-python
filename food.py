"""Génération et repositionnement aléatoire de la nourriture."""

import random

from constants import GRID_COLS, GRID_ROWS


class Food:
    """Nourriture apparaissant sur une cellule libre de la grille."""

    def __init__(self) -> None:
        self.pos: tuple[int, int] = (5, 5)

    def spawn(self, occupied: set[tuple[int, int]]) -> None:
        """Place la nourriture sur une cellule aléatoire non occupée.

        Ne fait rien si toutes les cellules sont occupées.
        """
        free = [
            (x, y)
            for x in range(GRID_COLS)
            for y in range(GRID_ROWS)
            if (x, y) not in occupied
        ]
        if free:
            self.pos = random.choice(free)
