"""Machine d'états du jeu : MENU · PLAYING · PAUSED · GAME_OVER."""

import math
import struct
from enum import Enum, auto

import pygame

from food import Food
from renderer import Renderer
from score import ScoreManager
from snake import Direction, Snake

DIFFICULTIES: list[tuple[str, int]] = [
    ("Facile", 6),
    ("Normal", 10),
    ("Difficile", 16),
]

_DIR_KEYS: dict[int, Direction] = {
    pygame.K_UP: Direction.UP,
    pygame.K_w: Direction.UP,
    pygame.K_DOWN: Direction.DOWN,
    pygame.K_s: Direction.DOWN,
    pygame.K_LEFT: Direction.LEFT,
    pygame.K_a: Direction.LEFT,
    pygame.K_RIGHT: Direction.RIGHT,
    pygame.K_d: Direction.RIGHT,
}


class GameState(Enum):
    """États possibles de la machine d'états du jeu."""

    MENU = auto()
    PLAYING = auto()
    PAUSED = auto()
    GAME_OVER = auto()


class Game:
    """Orchestre la logique de jeu et délègue le rendu au ``Renderer``.

    Args:
        surface: Surface pygame principale (utilisée uniquement pour
                 transmettre au renderer).
        renderer: Instance chargée de tout le dessin.
    """

    def __init__(self, surface: pygame.Surface, renderer: Renderer) -> None:
        self.surface = surface
        self.renderer = renderer
        self.score = ScoreManager()
        self.snake = Snake()
        self.food = Food()
        self.state = GameState.MENU
        self.selected_difficulty: int = 1
        self.sound_enabled: bool = True
        self._sounds: dict = {}
        self._sounds_available: bool = False
        self._move_timer: float = 0.0
        self._prev_high: int = 0
        self._is_new_record: bool = False
        self._init_sounds()

    # --- propriétés publiques observables ---

    @property
    def speed(self) -> float:
        """Vitesse courante du serpent en cellules/seconde."""
        base = DIFFICULTIES[self.selected_difficulty][1]
        bonus = self.score.current // 5
        return min(base + bonus, base * 1.5)

    @property
    def is_new_record(self) -> bool:
        """``True`` si la partie courante a battu le record précédent."""
        return self._is_new_record

    # --- initialisation audio (privée) ---

    def _init_sounds(self) -> None:
        try:
            pygame.mixer.init(frequency=44100, size=-16, channels=1, buffer=512)
            self._sounds["eat"] = self._make_tone(880, 75, 0.28)
            self._sounds["die"] = self._make_sweep(440, 110, 450, 0.38)
            self._sounds_available = True
        except Exception:
            pass

    def _make_tone(self, freq: float, dur_ms: int, vol: float) -> pygame.mixer.Sound:
        rate = 44100
        n = int(rate * dur_ms / 1000)
        buf = bytearray(n * 2)
        for i in range(n):
            fade = 1.0 - (i / n) ** 0.4
            val = int(32767 * vol * fade * math.sin(2 * math.pi * freq * i / rate))
            struct.pack_into("<h", buf, i * 2, max(-32768, min(32767, val)))
        return pygame.mixer.Sound(buffer=bytes(buf))

    def _make_sweep(self, f0: float, f1: float, dur_ms: int, vol: float) -> pygame.mixer.Sound:
        rate = 44100
        n = int(rate * dur_ms / 1000)
        buf = bytearray(n * 2)
        for i in range(n):
            p = i / n
            freq = f0 + (f1 - f0) * p
            val = int(32767 * vol * (1.0 - p) * math.sin(2 * math.pi * freq * i / rate))
            struct.pack_into("<h", buf, i * 2, max(-32768, min(32767, val)))
        return pygame.mixer.Sound(buffer=bytes(buf))

    def _play(self, name: str) -> None:
        if self.sound_enabled and self._sounds_available and name in self._sounds:
            self._sounds[name].play()

    # --- flux de jeu (privé) ---

    def _start_game(self) -> None:
        self._prev_high = self.score.high
        self.snake.reset()
        self.score.reset()
        self.food.spawn(self.snake.positions)
        self._move_timer = 0.0
        self._is_new_record = False
        self.state = GameState.PLAYING

    def _step(self) -> None:
        """Avance le jeu d'un tick : déplacement, collisions, collecte."""
        self.snake.move()

        if self.snake.check_wall_collision() or self.snake.check_self_collision():
            self._play("die")
            self._is_new_record = self.score.current > self._prev_high
            self.state = GameState.GAME_OVER
            return

        if self.snake.head == self.food.pos:
            self.snake.grow()
            self.score.add()
            self._play("eat")
            self.food.spawn(self.snake.positions)

    # --- interface publique ---

    def handle_event(self, event: pygame.event.Event) -> None:
        """Traite un événement pygame selon l'état courant."""
        if event.type != pygame.KEYDOWN:
            return
        key = event.key

        if self.state == GameState.MENU:
            if key in (pygame.K_UP, pygame.K_w):
                self.selected_difficulty = (self.selected_difficulty - 1) % 3
            elif key in (pygame.K_DOWN, pygame.K_s):
                self.selected_difficulty = (self.selected_difficulty + 1) % 3
            elif key in (pygame.K_RETURN, pygame.K_SPACE):
                self._start_game()
            elif key == pygame.K_m:
                self.sound_enabled = not self.sound_enabled

        elif self.state == GameState.PLAYING:
            if key in _DIR_KEYS:
                self.snake.change_direction(_DIR_KEYS[key])
            elif key == pygame.K_p:
                self.state = GameState.PAUSED
            elif key == pygame.K_ESCAPE:
                self.state = GameState.MENU
            elif key == pygame.K_m:
                self.sound_enabled = not self.sound_enabled

        elif self.state == GameState.PAUSED:
            if key == pygame.K_p:
                self.state = GameState.PLAYING
            elif key == pygame.K_ESCAPE:
                self.state = GameState.MENU

        elif self.state == GameState.GAME_OVER:
            if key == pygame.K_r:
                self._start_game()
            elif key == pygame.K_ESCAPE:
                self.state = GameState.MENU

    def update(self, dt: float) -> None:
        """Fait avancer la logique de jeu selon le temps écoulé ``dt`` (secondes)."""
        if self.state != GameState.PLAYING:
            return
        self._move_timer += dt
        interval = 1.0 / self.speed
        if self._move_timer >= interval:
            self._move_timer -= interval
            self._step()

    def draw(self) -> None:
        """Délègue le rendu complet au ``Renderer`` selon l'état courant."""
        if self.state == GameState.MENU:
            self.renderer.draw_menu(self.score.high, self.selected_difficulty)
            return

        self.renderer.draw_grid()
        self.renderer.draw_food(self.food)
        self.renderer.draw_snake(self.snake)
        self.renderer.draw_hud(self.score, DIFFICULTIES[self.selected_difficulty][0])

        if self.state == GameState.PAUSED:
            self.renderer.draw_pause_overlay()
        elif self.state == GameState.GAME_OVER:
            self.renderer.draw_game_over(self.score, self.is_new_record)
