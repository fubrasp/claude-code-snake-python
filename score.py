"""Gestion du score courant et du meilleur score avec persistance JSON."""

import json
from pathlib import Path

_DEFAULT_PATH = Path.home() / ".snake" / "scores.json"


class ScoreManager:
    """Score courant et high-score persisté entre les sessions.

    Args:
        path: Emplacement du fichier JSON. Utilise ``~/.snake/scores.json``
              par défaut ; passer un chemin différent facilite les tests.
    """

    def __init__(self, path: Path = _DEFAULT_PATH) -> None:
        self._path = path
        self.current: int = 0
        self.high: int = self._load()

    def _load(self) -> int:
        try:
            with open(self._path) as f:
                return int(json.load(f).get("high_score", 0))
        except (FileNotFoundError, json.JSONDecodeError, KeyError, ValueError):
            return 0

    def save(self) -> None:
        """Persiste le meilleur score sur disque."""
        self._path.parent.mkdir(parents=True, exist_ok=True)
        with open(self._path, "w") as f:
            json.dump({"high_score": self.high}, f)

    def add(self, points: int = 1) -> None:
        """Incrémente le score et met à jour le high-score si nécessaire."""
        self.current += points
        if self.current > self.high:
            self.high = self.current
            self.save()

    def reset(self) -> None:
        """Remet le score courant à zéro (le high-score est conservé)."""
        self.current = 0
