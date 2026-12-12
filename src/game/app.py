from collections.abc import Callable

from src.config.defaults import DEFAULT_HIGHSCORE_FILENAME
from src.config.loader import GameConfig
from src.game.cheat import CheatMode
from src.game.engine import GameEngine
from src.game.highscores import HighscoreManager
from src.maze.adapter import create_maze
from src.ui.hud import Hud
from src.ui.menu import (
    INSTRUCTIONS_IMAGE,
    INSTRUCTIONS_SIZE,
    SCREEN_TITLE_SIZE,
    ButtonMenu,
    ImageScreen,
    NameEntryScreen,
    TextScreen,
    build_highscore_lines,
)
from src.ui.renderer import Canvas, Renderer

WINDOW_WIDTH = 1800
WINDOW_HEIGHT = 960
DIRECTIONS = ("up", "down", "left", "right")


class App:
    """Keep one window for the whole game and one engine per level."""

    def __init__(self, config: GameConfig, config_path: str) -> None:
        """Set up the shared window, saved scores and menu screens."""
        self.config: GameConfig = config
        self.canvas: Canvas = Canvas(WINDOW_WIDTH, WINDOW_HEIGHT, "Pac-Man")
        self.renderer: Renderer = Renderer(self.canvas)
        self.hud: Hud = Hud(self.canvas)
        self.manager: HighscoreManager = self._load_highscores(config_path)
        self.cheats: CheatMode = CheatMode()

        self.main_menu: ButtonMenu = ButtonMenu(
            self.canvas,
            "ui_title",
            [
                ("ui_btn_start", "start"),
                ("ui_btn_highscores", "highscores"),
                ("ui_btn_instructions", "instructions"),
                ("ui_btn_exit", "exit"),
            ],
        )
        self.pause_menu: ButtonMenu = ButtonMenu(
            self.canvas,
            "ui_title_paused",
            [
                ("ui_btn_resume", "resume"),
                ("ui_btn_main_menu", "main_menu"),
            ],
            SCREEN_TITLE_SIZE,
            "resume",
        )
        self.highscores_screen: TextScreen = TextScreen(
            self.canvas, "ui_title_highscores"
        )
        self.instructions_screen: ImageScreen = ImageScreen(
            self.canvas, INSTRUCTIONS_IMAGE, INSTRUCTIONS_SIZE
        )
        self.name_screen: NameEntryScreen = NameEntryScreen(
            self.canvas, self.manager.valid_name
        )

        self.state: str = "menu"
        self.running: bool = True
        self.engine: GameEngine | None = None
        self.level_index: int = 0
        self.score: int = 0
        self.lives: int = config.lives

        # Each screen handles one frame. A state change takes effect next
        # frame.
        self.steps: dict[str, Callable[[float, list[str]], None]] = {
            "menu": self._step_menu,
            "playing": self._step_playing,
            "paused": self._step_paused,
            "highscores": self._step_highscores,
            "instructions": self._step_instructions,
            "name_entry": self._step_name_entry,
        }
        self._update_best_score()

    def run(self) -> None:
        """Read input once per frame and pass it to the current screen."""
        dt = 0.0
        while self.running and not self.canvas.should_close():
            keys = self.canvas.poll_keys()
            self.steps[self.state](dt, keys)
            dt = self.canvas.present()
        self.canvas.close()

    def _step_menu(self, dt: float, keys: list[str]) -> None:
        """
        Act on the first selection so later keys cannot start another
        screen.
        """
        for key in keys:
            action = self.main_menu.handle_key(key)
            if action == "start":
                self._start_game()
                return
            if action == "highscores":
                # Rebuild the list on entry so a new score shows up.
                self.highscores_screen.set_lines(
                    build_highscore_lines(self.manager.scores)
                )
                self.state = "highscores"
                return
            if action == "instructions":
                self.state = "instructions"
                return
            if action == "exit":
                self.running = False
                return
        self.main_menu.draw()

    def _step_playing(self, dt: float, keys: list[str]) -> None:
        """Apply input before updating, then decide whether play continues."""
        engine = self.engine
        if engine is None:
            self._go_to_menu()
            return

        for key in keys:
            if key in DIRECTIONS:
                engine.request_direction(key)
            elif key == "pause":
                # Return before update so the pause key freezes this frame too.
                engine.pause()
                self.pause_menu.reset()
                self.state = "paused"
                return
            elif key == "cheat":
                self.cheats.toggle_enabled()
            elif key == "invincible":
                self.cheats.toggle_invincible()
            elif key == "skip":
                self.cheats.request_skip_level()

        engine.update(dt)
        if engine.game_over:
            self.score = engine.score
            self._finish_game(victory=False)
        elif engine.level_complete:
            self._next_level(engine)
        else:
            self._draw_game(engine, dt)

    def _step_paused(self, dt: float, keys: list[str]) -> None:
        """Handle the pause menu without advancing the level clock."""
        for key in keys:
            action = self.pause_menu.handle_key(key)
            if action == "resume":
                if self.engine is not None:
                    self.engine.resume()
                self.state = "playing"
                return
            if action == "main_menu":
                self._go_to_menu()
                return
        self.pause_menu.draw()

    def _step_highscores(self, dt: float, keys: list[str]) -> None:
        """Show the rankings until the player returns to the menu."""
        for key in keys:
            if self.highscores_screen.handle_key(key) == "back":
                self._go_to_menu()
                return
        self.highscores_screen.draw()

    def _step_instructions(self, dt: float, keys: list[str]) -> None:
        """Show the controls until the player returns to the menu."""
        for key in keys:
            if self.instructions_screen.handle_key(key) == "back":
                self._go_to_menu()
                return
        self.instructions_screen.draw()

    def _step_name_entry(self, dt: float, keys: list[str]) -> None:
        """Keep editing until the screen accepts a name, then save once."""
        for key in keys:
            if self.name_screen.handle_key(key) == "submit":
                self._save_score()
                self._go_to_menu()
                return
        # Commands and typed characters arrive in separate input queues.
        self.name_screen.handle_text(self.canvas.poll_text())
        self.name_screen.draw()

    def _start_game(self) -> None:
        """
        Clear the previous run's score, lives and cheats before level one.
        """
        self.level_index = 0
        self.score = 0
        self.lives = self.config.lives
        self.cheats = CheatMode()
        self._start_level()

    def _start_level(self) -> None:
        """
        Build a fresh maze and engine while keeping progress from this run.
        """
        level = self.config.levels[self.level_index]
        # Only level one uses the configured seed. Zero asks for a random maze.
        seed = self.config.seed if self.level_index == 0 else 0
        try:
            maze = create_maze(level, seed)
        except ValueError as exc:
            print(f"[ERROR] Level {self.level_index + 1}: {exc}")
            self._go_to_menu()
            return

        engine = GameEngine(self.config, maze)
        # Reuse the same switches so changing levels keeps active cheats.
        engine.cheats = self.cheats
        engine.score = self.score
        engine.player.lives = self.lives
        self.engine = engine
        self.renderer.set_level(maze)
        self.state = "playing"

    def _next_level(self, engine: GameEngine) -> None:
        """
        Save the old engine's totals before replacing it or declaring
        victory.
        """
        self.score = engine.score
        self.lives = engine.player.lives
        self.level_index += 1
        if self.level_index >= len(self.config.levels):
            self._finish_game(victory=True)
        else:
            self._start_level()

    def _finish_game(self, victory: bool) -> None:
        """Use the same score entry screen for a win and a loss."""
        self.engine = None
        self.name_screen.start(victory, self.score)
        self.state = "name_entry"

    def _go_to_menu(self) -> None:
        """
        Release the level and refresh the best score after a possible save.
        """
        self.engine = None
        self._update_best_score()
        self.main_menu.reset()
        self.state = "menu"

    def _draw_game(self, engine: GameEngine, dt: float) -> None:
        """Pass the engine's movement endpoints and timing to the renderer."""
        player = (engine.previous_player_position, engine.player.position)
        ghosts = [
            (
                (engine.previous_ghost_positions[ghost], ghost.position),
                ghost.state.name.lower(),
            )
            for ghost in engine.ghosts
            ]
        self.renderer.tick(dt)
        self.renderer.draw_frame(
            engine.pellets.pacgums,
            engine.pellets.super_pacgums,
            player,
            ghosts,
            engine.get_movement_progress(),
            engine.power_remaining,
            engine.get_player_movement_progress(),
        )
        self.hud.draw_all(
            engine.score,
            engine.player.lives,
            # The list starts at zero, but the HUD counts from one.
            self.level_index + 1,
            len(self.config.levels),
            engine.time_remaining,
            self.cheats.active_labels(),
        )

    def _load_highscores(self, config_path: str) -> HighscoreManager:
        """Try the default filename if the configured one is unsafe."""
        try:
            manager = HighscoreManager(
                self.config.highscore_filename, config_path
            )
        except ValueError as exc:
            print(f"[WARNING] {exc}. Using {DEFAULT_HIGHSCORE_FILENAME}.")
            manager = HighscoreManager(DEFAULT_HIGHSCORE_FILENAME, config_path)
        manager.load()
        for warning in manager.warnings:
            print(f"[WARNING] {warning}")
        return manager

    def _save_score(self) -> None:
        """
        Validate before writing and report failures without closing the
        menu.
        """
        try:
            self.manager.add(self.name_screen.name, self.score)
        except ValueError as exc:
            print(f"[WARNING] {exc}")
            return
        if not self.manager.save():
            print(f"[WARNING] {self.manager.warnings[-1]}")

    def _update_best_score(self) -> None:
        """The manager sorts highest first, so the first entry is the best."""
        if self.manager.scores:
            name, score = self.manager.scores[0]
            self.main_menu.subtitle = f"BEST: {name} - {score}"
        else:
            self.main_menu.subtitle = ""
