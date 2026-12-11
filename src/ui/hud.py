from src.ui.renderer import Canvas, HUD_HEIGHT, Color
from src.ui.renderer import PATH_IMAGES, Image
import math

BACKGROUND_COLOR = (12, 12, 20)
SEPARATOR_COLOR = (60, 60, 90)
TEXT_COLOR = (249, 160, 3)
VALUE_COLOR = (255, 255, 255)
WARNING_COLOR = (255, 0, 19)

COLUMNS = 4
MARGIN = 40
KEY_Y = 30
VALUE_Y = 66
TIME_TO_WARNING = 10

LINE_THICKNESS = 2

SCORE = 0
LIVES = 1
LEVEL = 2
TIME = 3

CHEAT_MODE_COLORE: Color = (255, 200, 0)
ICON_SIZE = 36
ICON_GAP = 12
ICON_Y = 58
CHEAT_Y = 92
MAX_ICONS = 8


class Hud:
    """
    Lay out four columns in the strip the renderer reserves above the maze.
    """

    def __init__(self, canvas: Canvas) -> None:
        self.canvas: Canvas = canvas
        self.width: int = canvas.width
        self.height: int = HUD_HEIGHT
        self.column_width: int = canvas.width // COLUMNS

        self.icon: Image = canvas.load_image(
            str(PATH_IMAGES / "pacman_right.png"), ICON_SIZE, ICON_SIZE
        )

    def _draw_state(
        self,
        column: int,
        key: str,
        value: str,
        color: Color = VALUE_COLOR,
    ) -> None:
        """Align labels and values using the same margin in every column."""
        x = column * self.column_width + MARGIN
        self.canvas.draw_text(key, x, KEY_Y, TEXT_COLOR)
        self.canvas.draw_text(value, x, VALUE_Y, color)

    def _draw_lives(self, lives: int) -> None:
        """Switch to one icon and a count when the row would get too wide."""
        x = LIVES * self.column_width + MARGIN
        self.canvas.draw_text("LIVES", x, KEY_Y, TEXT_COLOR)

        if lives > MAX_ICONS:
            self.canvas.draw_image(self.icon, x, ICON_Y)
            self.canvas.draw_text(
                f"X {lives}",
                x + ICON_SIZE + ICON_GAP,
                VALUE_Y + 4,
                VALUE_COLOR,
            )
            return

        for a in range(lives):
            icon_x = x + a * (ICON_SIZE + ICON_GAP)
            self.canvas.draw_image(self.icon, icon_x, ICON_Y)

    def _draw_cheats(self, cheats: list[str]) -> None:
        """Leave the area under the timer blank while cheats are off."""
        if not cheats:
            return

        x = TIME * self.column_width + MARGIN
        text = "CHEAT: " + ", ".join(cheats)
        self.canvas.draw_text(text, x, CHEAT_Y, CHEAT_MODE_COLORE)

    def draw_all(
        self,
        score: int,
        lives: int,
        level: int,
        total_level: int,
        time_left: float,
        cheats: list[str],
    ) -> None:
        """Show the current engine values without changing the game clock."""
        self._draw_state(SCORE, "SCORE", str(score))
        self._draw_state(LEVEL, "LEVEL", f"{level} / {total_level}")

        # Round up so the last fraction of a second still shows as one.
        seconds = max(0, math.ceil(time_left))
        # Use the actual time for the warning even if the display rounds up.
        if time_left < TIME_TO_WARNING:
            color = WARNING_COLOR
        else:
            color = VALUE_COLOR

        self._draw_state(TIME, "TIME", f"{seconds} s", color)
        self._draw_lives(lives)
        self._draw_cheats(cheats)
