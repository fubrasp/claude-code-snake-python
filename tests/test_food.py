"""Tests unitaires pour Food.

Conventions :
    # Arrange  — mise en place des préconditions
    # Act      — appel de la méthode testée
    # Assert   — vérification du résultat
"""

import pytest

from constants import GRID_COLS, GRID_ROWS
from food import Food


@pytest.fixture
def food() -> Food:
    """Instance de Food à position initiale (5, 5)."""
    return Food()


def test_spawn_within_grid_bounds(food: Food) -> None:
    """spawn() place la nourriture à l'intérieur des limites de la grille."""
    # Arrange — grille vide

    # Act
    food.spawn(set())

    # Assert
    x, y = food.pos
    assert 0 <= x < GRID_COLS
    assert 0 <= y < GRID_ROWS


def test_spawn_not_on_occupied_cell(food: Food) -> None:
    """spawn() choisit la seule cellule libre disponible."""
    # Arrange : une seule cellule libre (5, 5)
    occupied = {
        (x, y)
        for x in range(GRID_COLS)
        for y in range(GRID_ROWS)
        if not (x == 5 and y == 5)
    }

    # Act
    food.spawn(occupied)

    # Assert
    assert food.pos == (5, 5)


def test_spawn_avoids_occupied_cells(food: Food) -> None:
    """spawn() ne place jamais la nourriture sur une cellule occupée."""
    # Arrange
    occupied = {(x, y) for x in range(10) for y in range(10)}

    # Act + Assert (30 appels pour couvrir le caractère aléatoire)
    for _ in range(30):
        food.spawn(occupied)
        assert food.pos not in occupied


def test_spawn_no_free_cells_position_unchanged(food: Food) -> None:
    """spawn() ne modifie pas la position si aucune cellule n'est libre."""
    # Arrange
    all_cells = {(x, y) for x in range(GRID_COLS) for y in range(GRID_ROWS)}
    original = food.pos

    # Act
    food.spawn(all_cells)

    # Assert
    assert food.pos == original


def test_spawn_single_free_cell(food: Food) -> None:
    """spawn() place la nourriture exactement sur la seule cellule libre."""
    # Arrange
    target = (20, 15)
    occupied = {
        (x, y)
        for x in range(GRID_COLS)
        for y in range(GRID_ROWS)
        if (x, y) != target
    }

    # Act
    food.spawn(occupied)

    # Assert
    assert food.pos == target
