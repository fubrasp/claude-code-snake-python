"""Rendu visuel : grille, serpent, nourriture, HUD et overlays."""

import pygame

from constants import CELL_SIZE

_BG = (10, 20, 10)
_GRID = (18, 35, 18)
_SNAKE_HEAD = (0, 230, 70)
_SNAKE_BODY = (0, 165, 45)
_FOOD = (220, 55, 55)
_FOOD_SHINE = (255, 150, 150)
_HUD_TEXT = (190, 225, 190)
_HUD_DIM = (130, 175, 130)
_WHITE = (255, 255, 255)
_TITLE = (0, 220, 60)
_MENU_BG = (5, 15, 5)
_MENU_SEL = (0, 220, 60)
_MENU_UNSEL = (100, 145, 100)
_GAMEOVER = (215, 50, 50)
_RECORD = (255, 215, 0)
_HINT = (110, 130, 110)


class Renderer:
    """Centralise tous les appels de dessin pygame.

    Args:
        surface: Surface principale de la fenêtre.
        font_large: Police 64 px (titre, PAUSE, GAME OVER).
        font_medium: Police 32 px (scores, menu).
        font_small: Police 20 px (HUD, hints).
    """

    def __init__(
        self,
        surface: pygame.Surface,
        font_large: pygame.font.Font,
        font_medium: pygame.font.Font,
        font_small: pygame.font.Font,
    ) -> None:
        self.surface = surface
        self.font_large = font_large
        self.font_medium = font_medium
        self.font_small = font_small
        self.w = surface.get_width()
        self.h = surface.get_height()

    # --- helpers internes ---

    def _blit_centered(self, surf: pygame.Surface, y: int) -> None:
        self.surface.blit(surf, (self.w // 2 - surf.get_width() // 2, y))

    def _semi_overlay(self, alpha: int) -> None:
        o = pygame.Surface((self.w, self.h), pygame.SRCALPHA)
        o.fill((0, 0, 0, alpha))
        self.surface.blit(o, (0, 0))

    # --- écran de jeu ---

    def draw_grid(self) -> None:
        """Efface la surface et trace la grille de fond."""
        self.surface.fill(_BG)
        for x in range(0, self.w, CELL_SIZE):
            pygame.draw.line(self.surface, _GRID, (x, 0), (x, self.h))
        for y in range(0, self.h, CELL_SIZE):
            pygame.draw.line(self.surface, _GRID, (0, y), (self.w, y))

    def draw_snake(self, snake) -> None:
        """Dessine chaque segment du serpent (tête plus claire)."""
        for i, (x, y) in enumerate(snake.body):
            color = _SNAKE_HEAD if i == 0 else _SNAKE_BODY
            radius = 4 if i == 0 else 2
            rect = pygame.Rect(
                x * CELL_SIZE + 1, y * CELL_SIZE + 1, CELL_SIZE - 2, CELL_SIZE - 2
            )
            pygame.draw.rect(self.surface, color, rect, border_radius=radius)

    def draw_food(self, food) -> None:
        """Dessine la nourriture avec un reflet lumineux."""
        x, y = food.pos
        rect = pygame.Rect(x * CELL_SIZE + 2, y * CELL_SIZE + 2, CELL_SIZE - 4, CELL_SIZE - 4)
        pygame.draw.rect(self.surface, _FOOD, rect, border_radius=5)
        shine = pygame.Rect(x * CELL_SIZE + 5, y * CELL_SIZE + 5, 4, 4)
        pygame.draw.rect(self.surface, _FOOD_SHINE, shine, border_radius=2)

    def draw_hud(self, score_manager, difficulty_name: str) -> None:
        """Affiche la barre de statut : score, meilleur score, difficulté."""
        bar = pygame.Surface((self.w, 28), pygame.SRCALPHA)
        bar.fill((0, 0, 0, 130))
        self.surface.blit(bar, (0, 0))

        score_s = self.font_small.render(f"Score: {score_manager.current}", True, _HUD_TEXT)
        best_s = self.font_small.render(f"Best: {score_manager.high}", True, _HUD_TEXT)
        diff_s = self.font_small.render(difficulty_name, True, _HUD_DIM)

        self.surface.blit(score_s, (10, 6))
        self._blit_centered(best_s, 6)
        self.surface.blit(diff_s, (self.w - diff_s.get_width() - 10, 6))

    # --- overlays ---

    def draw_pause_overlay(self) -> None:
        """Overlay semi-transparent avec le texte PAUSE."""
        self._semi_overlay(145)
        title = self.font_large.render("PAUSE", True, _WHITE)
        ty = self.h // 2 - title.get_height() // 2 - 20
        self._blit_centered(title, ty)
        hint = self.font_small.render("P — reprendre     ESC — menu", True, _HINT)
        self._blit_centered(hint, ty + title.get_height() + 18)

    def draw_game_over(self, score_manager, is_new_record: bool) -> None:
        """Overlay de fin de partie avec score et indication de record."""
        self._semi_overlay(160)
        title = self.font_large.render("GAME OVER", True, _GAMEOVER)
        self._blit_centered(title, 175)

        score_s = self.font_medium.render(f"Score : {score_manager.current}", True, _WHITE)
        self._blit_centered(score_s, 265)

        if is_new_record:
            rec = self.font_medium.render("Nouveau record !", True, _RECORD)
            self._blit_centered(rec, 315)
        else:
            best = self.font_small.render(f"Meilleur score : {score_manager.high}", True, _HUD_DIM)
            self._blit_centered(best, 320)

        hint = self.font_small.render("R — rejouer     ESC — menu", True, _HINT)
        self._blit_centered(hint, 395)

    # --- menu principal ---

    def draw_menu(self, high_score: int, selected: int) -> None:
        """Dessine le menu principal avec sélection de difficulté."""
        self.surface.fill(_MENU_BG)

        title = self.font_large.render("SNAKE", True, _TITLE)
        self._blit_centered(title, 95)

        sub = self.font_small.render("Choisissez un niveau de difficulté", True, _HUD_DIM)
        self._blit_centered(sub, 185)

        labels = ["Facile  —  6 c/s", "Normal  —  10 c/s", "Difficile  —  16 c/s"]
        for i, label in enumerate(labels):
            color = _MENU_SEL if i == selected else _MENU_UNSEL
            prefix = "> " if i == selected else "  "
            text = self.font_medium.render(prefix + label, True, color)
            self._blit_centered(text, 245 + i * 52)

        hint = self.font_small.render("Haut/Bas — choisir     Entrée/Espace — jouer", True, _HINT)
        self._blit_centered(hint, 420)

        mute_hint = self.font_small.render("M — son on/off", True, _HINT)
        self._blit_centered(mute_hint, 450)

        if high_score > 0:
            hs = self.font_small.render(f"Meilleur score : {high_score}", True, _HUD_DIM)
            self._blit_centered(hs, 510)
