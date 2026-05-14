"""Entité serpent : position, direction, croissance et détection de collision."""

from collections import deque
from enum import Enum

from constants import GRID_COLS, GRID_ROWS


class Direction(Enum):
    """Direction cardinale exprimée comme un vecteur (dx, dy)."""

    UP = (0, -1)
    DOWN = (0, 1)
    LEFT = (-1, 0)
    RIGHT = (1, 0)

    def opposite(self) -> "Direction":
        """Retourne la direction opposée."""
        return {
            Direction.UP: Direction.DOWN,
            Direction.DOWN: Direction.UP,
            Direction.LEFT: Direction.RIGHT,
            Direction.RIGHT: Direction.LEFT,
        }[self]


class Snake:
    """Serpent contrôlé par le joueur.

    Le corps est stocké dans une ``deque`` : index 0 = tête, dernier = queue.
    """

    def __init__(self) -> None:
        self.body: deque[tuple[int, int]]
        self.direction: Direction
        self._next_direction: Direction
        self._grow: bool
        self.reset()

    def reset(self) -> None:
        """Replace le serpent au centre de la grille, longueur 3, cap à droite."""
        cx, cy = GRID_COLS // 2, GRID_ROWS // 2
        self.body = deque([(cx, cy), (cx - 1, cy), (cx - 2, cy)])
        self.direction = Direction.RIGHT
        self._next_direction = Direction.RIGHT
        self._grow = False

    def change_direction(self, new_dir: Direction) -> None:
        """Demande un changement de direction (ignoré si direction opposée)."""
        if new_dir != self.direction.opposite():
            self._next_direction = new_dir

    def move(self) -> None:
        """Avance le serpent d'une case dans la direction courante."""
        self.direction = self._next_direction
        dx, dy = self.direction.value
        hx, hy = self.body[0]
        self.body.appendleft((hx + dx, hy + dy))
        if self._grow:
            self._grow = False
        else:
            self.body.pop()

    def grow(self) -> None:
        """Allonge le serpent d'une cellule au prochain déplacement."""
        self._grow = True

    def check_wall_collision(self) -> bool:
        """Retourne ``True`` si la tête est hors des limites de la grille."""
        x, y = self.body[0]
        return x < 0 or x >= GRID_COLS or y < 0 or y >= GRID_ROWS

    def check_self_collision(self) -> bool:
        """Retourne ``True`` si la tête chevauche le reste du corps."""
        head = self.body[0]
        return head in list(self.body)[1:]

    @property
    def head(self) -> tuple[int, int]:
        """Position (x, y) de la tête."""
        return self.body[0]

    @property
    def positions(self) -> set[tuple[int, int]]:
        """Ensemble de toutes les cellules occupées par le serpent."""
        return set(self.body)
