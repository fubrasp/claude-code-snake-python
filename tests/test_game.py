"""Tests unitaires pour la machine d'états Game.

Tous les accès passent par l'API publique (handle_event, update, propriétés).
Le Renderer est mocké : aucun affichage pygame n'est produit.

Conventions :
    # Arrange  — mise en place des préconditions
    # Act      — appel de la méthode testée
    # Assert   — vérification du résultat
"""

from collections import deque
from unittest.mock import MagicMock, patch

import pygame
import pytest

from constants import GRID_COLS
from game import DIFFICULTIES, Game, GameState
from snake import Direction


@pytest.fixture
def game() -> Game:
    """Instance de Game avec surface/renderer mockés et mixer désactivé."""
    # Arrange
    surface = MagicMock()
    surface.get_width.return_value = 800
    surface.get_height.return_value = 600
    renderer = MagicMock()
    with patch("pygame.mixer.init"), patch("pygame.mixer.Sound", return_value=MagicMock()):
        return Game(surface, renderer)


def _key(k: int) -> MagicMock:
    """Crée un événement KEYDOWN minimal pour la touche ``k``."""
    return MagicMock(type=pygame.KEYDOWN, key=k)


# --- état initial ---


def test_initial_state(game: Game) -> None:
    """Le jeu démarre en état MENU."""
    # Arrange — fixture game

    # Act — aucune action

    # Assert
    assert game.state == GameState.MENU


def test_initial_difficulty_is_normal(game: Game) -> None:
    """La difficulté par défaut est Normal (index 1)."""
    # Arrange — fixture game

    # Act — aucune action

    # Assert
    assert game.selected_difficulty == 1


# --- navigation dans le menu ---


def test_menu_difficulty_down(game: Game) -> None:
    """La touche BAS avance d'un cran dans la liste des difficultés."""
    # Arrange — difficulté initiale = 1 (Normal)

    # Act
    game.handle_event(_key(pygame.K_DOWN))

    # Assert
    assert game.selected_difficulty == 2


def test_menu_difficulty_up_wraps(game: Game) -> None:
    """La touche HAUT boucle vers le dernier élément depuis le premier."""
    # Arrange
    game.handle_event(_key(pygame.K_UP))  # 1 → 0

    # Act
    game.handle_event(_key(pygame.K_UP))  # 0 → 2 (wrap)

    # Assert
    assert game.selected_difficulty == 2


def test_menu_difficulty_down_wraps(game: Game) -> None:
    """La touche BAS boucle vers le premier élément depuis le dernier."""
    # Arrange
    game.handle_event(_key(pygame.K_DOWN))  # 1 → 2

    # Act
    game.handle_event(_key(pygame.K_DOWN))  # 2 → 0 (wrap)

    # Assert
    assert game.selected_difficulty == 0


# --- transitions d'état ---


def test_enter_starts_game(game: Game) -> None:
    """Entrée depuis le MENU démarre une partie (état PLAYING)."""
    # Arrange — état MENU

    # Act
    game.handle_event(_key(pygame.K_RETURN))

    # Assert
    assert game.state == GameState.PLAYING


def test_space_starts_game(game: Game) -> None:
    """Espace depuis le MENU démarre une partie (état PLAYING)."""
    # Arrange — état MENU

    # Act
    game.handle_event(_key(pygame.K_SPACE))

    # Assert
    assert game.state == GameState.PLAYING


def test_p_pauses_game(game: Game) -> None:
    """La touche P suspend la partie (état PAUSED)."""
    # Arrange
    game.handle_event(_key(pygame.K_RETURN))

    # Act
    game.handle_event(_key(pygame.K_p))

    # Assert
    assert game.state == GameState.PAUSED


def test_p_resumes_from_pause(game: Game) -> None:
    """La touche P depuis PAUSED reprend la partie (état PLAYING)."""
    # Arrange
    game.handle_event(_key(pygame.K_RETURN))
    game.handle_event(_key(pygame.K_p))

    # Act
    game.handle_event(_key(pygame.K_p))

    # Assert
    assert game.state == GameState.PLAYING


def test_escape_playing_to_menu(game: Game) -> None:
    """ESC depuis PLAYING retourne au MENU."""
    # Arrange
    game.handle_event(_key(pygame.K_RETURN))

    # Act
    game.handle_event(_key(pygame.K_ESCAPE))

    # Assert
    assert game.state == GameState.MENU


def test_escape_paused_to_menu(game: Game) -> None:
    """ESC depuis PAUSED retourne au MENU."""
    # Arrange
    game.handle_event(_key(pygame.K_RETURN))
    game.handle_event(_key(pygame.K_p))

    # Act
    game.handle_event(_key(pygame.K_ESCAPE))

    # Assert
    assert game.state == GameState.MENU


def test_r_restarts_from_game_over(game: Game) -> None:
    """R depuis GAME_OVER relance une partie (état PLAYING)."""
    # Arrange
    game.handle_event(_key(pygame.K_RETURN))
    game.state = GameState.GAME_OVER

    # Act
    game.handle_event(_key(pygame.K_r))

    # Assert
    assert game.state == GameState.PLAYING


def test_escape_game_over_to_menu(game: Game) -> None:
    """ESC depuis GAME_OVER retourne au MENU."""
    # Arrange
    game.handle_event(_key(pygame.K_RETURN))
    game.state = GameState.GAME_OVER

    # Act
    game.handle_event(_key(pygame.K_ESCAPE))

    # Assert
    assert game.state == GameState.MENU


# --- direction ---


def test_direction_key_queued(game: Game) -> None:
    """Une touche directionnelle valide est mise en file d'attente."""
    # Arrange
    game.handle_event(_key(pygame.K_RETURN))

    # Act
    game.handle_event(_key(pygame.K_UP))

    # Assert
    assert game.snake._next_direction == Direction.UP


def test_non_keydown_event_ignored(game: Game) -> None:
    """Un événement non-KEYDOWN ne provoque pas de changement d'état."""
    # Arrange — état MENU

    # Act
    game.handle_event(MagicMock(type=pygame.MOUSEBUTTONDOWN))

    # Assert
    assert game.state == GameState.MENU


# --- mise à jour ---


def test_update_ignored_when_paused(game: Game) -> None:
    """update() ne déplace pas le serpent lorsque la partie est en pause."""
    # Arrange
    game.handle_event(_key(pygame.K_RETURN))
    head_before = game.snake.head
    game.handle_event(_key(pygame.K_p))

    # Act
    game.update(10.0)  # grand dt qui déclencherait normalement un tick

    # Assert
    assert game.snake.head == head_before


def test_update_ignored_in_menu(game: Game) -> None:
    """update() ne fait rien en état MENU."""
    # Arrange — état MENU

    # Act
    game.update(10.0)

    # Assert
    assert game.state == GameState.MENU


def test_wall_collision_triggers_game_over(game: Game) -> None:
    """Un tick avec la tête hors grille déclenche GAME_OVER."""
    # Arrange : serpent cap à droite, tête sur la dernière colonne
    game.handle_event(_key(pygame.K_RETURN))
    game.snake.body = deque(
        [(GRID_COLS - 1, 15), (GRID_COLS - 2, 15), (GRID_COLS - 3, 15)]
    )

    # Act
    game.update(1.0)

    # Assert
    assert game.state == GameState.GAME_OVER


def test_self_collision_triggers_game_over(game: Game) -> None:
    """Un tick avec la tête sur le corps déclenche GAME_OVER."""
    # Arrange : serpent en U, mouvement vers le bas → collision
    game.handle_event(_key(pygame.K_RETURN))
    game.snake.body = deque([(5, 5), (6, 5), (6, 6), (5, 6), (4, 6)])
    game.snake.change_direction(Direction.DOWN)

    # Act
    game.update(1.0)

    # Assert
    assert game.state == GameState.GAME_OVER


# --- score et record ---


def test_score_resets_on_new_game(game: Game) -> None:
    """Relancer une partie remet le score courant à zéro."""
    # Arrange
    game.handle_event(_key(pygame.K_RETURN))
    game.score.current = 10
    game.state = GameState.GAME_OVER

    # Act
    game.handle_event(_key(pygame.K_r))

    # Assert
    assert game.score.current == 0


def test_new_record_detected(game: Game) -> None:
    """is_new_record vaut True quand le score dépasse le record précédent."""
    # Arrange : record précédent = 0, score courant = 5
    game.handle_event(_key(pygame.K_RETURN))
    game.score.current = 5
    game.score.high = 5
    game.snake.body = deque(
        [(GRID_COLS - 1, 15), (GRID_COLS - 2, 15), (GRID_COLS - 3, 15)]
    )

    # Act
    game.update(1.0)

    # Assert
    assert game.state == GameState.GAME_OVER
    assert game.is_new_record


def test_no_new_record_when_score_lower(game: Game) -> None:
    """is_new_record vaut False quand le score ne bat pas le record."""
    # Arrange : record précédent = 10, score courant = 0
    game.score.high = 10
    game.handle_event(_key(pygame.K_RETURN))  # _prev_high = 10
    game.snake.body = deque(
        [(GRID_COLS - 1, 15), (GRID_COLS - 2, 15), (GRID_COLS - 3, 15)]
    )

    # Act
    game.update(1.0)

    # Assert
    assert game.state == GameState.GAME_OVER
    assert not game.is_new_record


# --- vitesse ---


def test_speed_equals_base_at_zero_score(game: Game) -> None:
    """La vitesse initiale est égale à la vitesse de base de la difficulté."""
    # Arrange
    game.handle_event(_key(pygame.K_RETURN))
    base = DIFFICULTIES[game.selected_difficulty][1]

    # Act
    current_speed = game.speed

    # Assert
    assert current_speed == float(base)


def test_speed_increases_every_5_apples(game: Game) -> None:
    """La vitesse augmente de 1 c/s toutes les 5 pommes collectées."""
    # Arrange
    game.handle_event(_key(pygame.K_RETURN))
    base = DIFFICULTIES[game.selected_difficulty][1]
    game.score.current = 5

    # Act
    current_speed = game.speed

    # Assert
    assert current_speed == base + 1


def test_speed_capped_at_1_5x_base(game: Game) -> None:
    """La vitesse ne dépasse pas 1.5× la vitesse de base."""
    # Arrange
    game.handle_event(_key(pygame.K_RETURN))
    base = DIFFICULTIES[game.selected_difficulty][1]
    game.score.current = 999

    # Act
    current_speed = game.speed

    # Assert
    assert current_speed <= base * 1.5


# --- son ---


def test_sound_toggle(game: Game) -> None:
    """La touche M bascule l'activation du son."""
    # Arrange
    assert game.sound_enabled

    # Act
    game.handle_event(_key(pygame.K_m))

    # Assert
    assert not game.sound_enabled

    # Act (retour)
    game.handle_event(_key(pygame.K_m))

    # Assert
    assert game.sound_enabled
