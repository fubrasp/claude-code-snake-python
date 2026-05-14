"""Configuration pytest : ajoute la racine du projet au chemin d'import."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
