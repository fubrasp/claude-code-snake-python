"""Tests unitaires pour ScoreManager.

Conventions :
    # Arrange  — mise en place des préconditions
    # Act      — appel de la méthode testée
    # Assert   — vérification du résultat
"""

import json
from pathlib import Path

import pytest

from score import ScoreManager


@pytest.fixture
def score(tmp_path: Path) -> ScoreManager:
    """ScoreManager isolé dans un répertoire temporaire."""
    return ScoreManager(path=tmp_path / "scores.json")


def test_initial_values(score: ScoreManager) -> None:
    """Un ScoreManager neuf démarre à zéro."""
    # Arrange — fixture score créée sans données existantes

    # Act — aucune action

    # Assert
    assert score.current == 0
    assert score.high == 0


def test_add_increments_current(score: ScoreManager) -> None:
    """add() incrémente le score courant du nombre de points passé."""
    # Arrange
    score.add()

    # Act
    score.add(3)

    # Assert
    assert score.current == 4


def test_add_updates_high_when_exceeded(score: ScoreManager) -> None:
    """Le meilleur score est mis à jour quand le score courant le dépasse."""
    # Arrange — score.high initial = 0

    # Act
    score.add()
    score.add()

    # Assert
    assert score.high == 2


def test_high_not_lowered_by_small_score(score: ScoreManager) -> None:
    """Un score inférieur au record ne modifie pas le meilleur score."""
    # Arrange
    score.add()
    score.add()
    score.add()  # high = 3
    score.reset()

    # Act
    score.add()  # current = 1 < high = 3

    # Assert
    assert score.high == 3


def test_reset_zeroes_current_keeps_high(score: ScoreManager) -> None:
    """reset() remet current à zéro sans toucher au meilleur score."""
    # Arrange
    score.add()
    score.add()

    # Act
    score.reset()

    # Assert
    assert score.current == 0
    assert score.high == 2


def test_high_score_persisted_across_instances(tmp_path: Path) -> None:
    """Le meilleur score est rechargé depuis le fichier JSON à la création."""
    # Arrange
    path = tmp_path / "scores.json"
    sm1 = ScoreManager(path=path)
    sm1.add()
    sm1.add()
    sm1.add()

    # Act
    sm2 = ScoreManager(path=path)

    # Assert
    assert sm2.high == 3


def test_load_tolerates_missing_file(tmp_path: Path) -> None:
    """Aucune exception si le fichier de scores n'existe pas encore."""
    # Arrange — fichier absent

    # Act
    sm = ScoreManager(path=tmp_path / "nonexistent.json")

    # Assert
    assert sm.high == 0


def test_load_tolerates_corrupt_json(tmp_path: Path) -> None:
    """Un fichier JSON corrompu est ignoré silencieusement (high = 0)."""
    # Arrange
    path = tmp_path / "scores.json"
    path.write_text("not valid json {{")

    # Act
    sm = ScoreManager(path=path)

    # Assert
    assert sm.high == 0


def test_save_creates_parent_directories(tmp_path: Path) -> None:
    """save() crée les répertoires parents manquants."""
    # Arrange
    nested = tmp_path / "a" / "b" / "scores.json"
    sm = ScoreManager(path=nested)

    # Act
    sm.add()

    # Assert
    assert nested.exists()
    assert json.loads(nested.read_text())["high_score"] == 1
