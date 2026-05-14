"""Tests unitaires pour Snake et Direction.

Conventions :
    # Arrange  — mise en place des préconditions
    # Act      — appel de la méthode testée
    # Assert   — vérification du résultat
"""

from collections import deque

import pytest

from constants import GRID_COLS, GRID_ROWS
from snake import Direction, Snake


@pytest.fixture
def snake() -> Snake:
    """Serpent dans son état initial (centre de grille, cap à droite)."""
    return Snake()


# --- Direction ---


def test_direction_opposites() -> None:
    """Chaque direction connaît sa direction opposée."""
    # Arrange / Act / Assert (valeurs constantes)
    assert Direction.UP.opposite() == Direction.DOWN
    assert Direction.DOWN.opposite() == Direction.UP
    assert Direction.LEFT.opposite() == Direction.RIGHT
    assert Direction.RIGHT.opposite() == Direction.LEFT


# --- État initial ---


def test_initial_length(snake: Snake) -> None:
    """Le serpent initial a une longueur de 3 segments."""
    # Arrange — fixture snake

    # Act — aucune action

    # Assert
    assert len(snake.body) == 3


def test_initial_direction(snake: Snake) -> None:
    """Le serpent démarre cap à droite."""
    # Arrange — fixture snake

    # Act — aucune action

    # Assert
    assert snake.direction == Direction.RIGHT


def test_head_is_first_body_segment(snake: Snake) -> None:
    """La propriété head pointe sur le premier élément du corps."""
    # Arrange — fixture snake

    # Act
    head = snake.head

    # Assert
    assert head == snake.body[0]


def test_positions_contains_all_segments(snake: Snake) -> None:
    """positions retourne l'ensemble de tous les segments."""
    # Arrange — fixture snake

    # Act
    positions = snake.positions

    # Assert
    assert positions == set(snake.body)


# --- Déplacement ---


def test_move_right_advances_head(snake: Snake) -> None:
    """move() déplace la tête d'une case vers la droite."""
    # Arrange
    hx, hy = snake.head

    # Act
    snake.move()

    # Assert
    assert snake.head == (hx + 1, hy)


def test_move_up(snake: Snake) -> None:
    """Après change_direction(UP), move() déplace la tête vers le haut."""
    # Arrange
    snake.change_direction(Direction.UP)
    hx, hy = snake.head

    # Act
    snake.move()

    # Assert
    assert snake.head == (hx, hy - 1)


def test_move_down(snake: Snake) -> None:
    """Après change_direction(DOWN), move() déplace la tête vers le bas."""
    # Arrange
    snake.change_direction(Direction.DOWN)
    hx, hy = snake.head

    # Act
    snake.move()

    # Assert
    assert snake.head == (hx, hy + 1)


def test_move_left_after_up(snake: Snake) -> None:
    """move() vers la gauche après un virage UP."""
    # Arrange : virage UP d'abord pour éviter l'opposé RIGHT
    snake.change_direction(Direction.UP)
    snake.move()
    snake.change_direction(Direction.LEFT)
    hx, hy = snake.head

    # Act
    snake.move()

    # Assert
    assert snake.head == (hx - 1, hy)


def test_move_preserves_length(snake: Snake) -> None:
    """move() sans grow() conserve la longueur du serpent."""
    # Arrange — fixture snake (longueur 3)

    # Act
    snake.move()

    # Assert
    assert len(snake.body) == 3


# --- Croissance ---


def test_grow_increases_length_after_move(snake: Snake) -> None:
    """grow() suivi de move() allonge le serpent d'un segment."""
    # Arrange
    snake.grow()

    # Act
    snake.move()

    # Assert
    assert len(snake.body) == 4


def test_grow_applied_once_only(snake: Snake) -> None:
    """grow() n'alloue qu'un seul segment supplémentaire, même après plusieurs moves."""
    # Arrange
    snake.grow()
    snake.move()

    # Act
    snake.move()

    # Assert
    assert len(snake.body) == 4


# --- Changement de direction ---


def test_opposite_direction_ignored(snake: Snake) -> None:
    """change_direction vers la direction opposée est ignoré."""
    # Arrange
    hx, _ = snake.head

    # Act : LEFT est opposé à RIGHT → ignoré
    snake.change_direction(Direction.LEFT)
    snake.move()

    # Assert : la tête avance toujours à droite
    assert snake.head[0] == hx + 1


def test_valid_direction_accepted(snake: Snake) -> None:
    """Une direction non-opposée est prise en compte au prochain move()."""
    # Arrange
    snake.change_direction(Direction.UP)

    # Act
    snake.move()

    # Assert
    assert snake.direction == Direction.UP


# --- Collisions murales ---


@pytest.mark.parametrize(
    "body, direction",
    [
        ([(GRID_COLS - 1, 5), (GRID_COLS - 2, 5), (GRID_COLS - 3, 5)], Direction.RIGHT),
        ([(0, 5), (1, 5), (2, 5)], Direction.LEFT),
        ([(10, 0), (10, 1), (10, 2)], Direction.UP),
        ([(10, GRID_ROWS - 1), (10, GRID_ROWS - 2), (10, GRID_ROWS - 3)], Direction.DOWN),
    ],
)
def test_wall_collision(body: list, direction: Direction) -> None:
    """La tête hors des limites de la grille déclenche une collision murale."""
    # Arrange
    s = Snake()
    s.body = deque(body)
    s.change_direction(direction)

    # Act
    s.move()

    # Assert
    assert s.check_wall_collision()


def test_no_wall_collision_on_valid_position(snake: Snake) -> None:
    """Pas de collision murale sur une position interne valide."""
    # Arrange — serpent au centre

    # Act
    snake.move()

    # Assert
    assert not snake.check_wall_collision()


# --- Collision avec soi-même ---


def test_self_collision_detected() -> None:
    """La tête sur un segment du corps déclenche une auto-collision."""
    # Arrange : serpent en U, tête va tomber sur (5, 6) déjà occupé
    s = Snake()
    s.body = deque([(5, 5), (6, 5), (6, 6), (5, 6), (4, 6)])
    s.change_direction(Direction.DOWN)

    # Act
    s.move()

    # Assert
    assert s.check_self_collision()


def test_no_self_collision_initially(snake: Snake) -> None:
    """Pas d'auto-collision sur un serpent initial droit."""
    # Arrange — fixture snake

    # Act — aucune action

    # Assert
    assert not snake.check_self_collision()


# --- Reset ---


def test_reset_restores_initial_state(snake: Snake) -> None:
    """reset() ramène le serpent à son état initial quel que soit l'état courant."""
    # Arrange : serpent déplacé et allongé
    for _ in range(10):
        snake.move()

    # Act
    snake.reset()

    # Assert
    assert len(snake.body) == 3
    assert snake.direction == Direction.RIGHT
