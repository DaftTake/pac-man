from collections.abc import Callable

from src.ui.renderer import BACKGROUND, PATH_IMAGES, Canvas, Color, Image

TITLE_SIZE = (700, 140)
SCREEN_TITLE_SIZE = (700, 90)
BUTTON_SIZE = (500, 80)
CURSOR_SIZE = 56

TITLE_GAP = 50
BUTTON_GAP = 20
CURSOR_GAP = 20
SUBTITLE_SPACE = 40

SUBTITLE_COLOR: Color = (255, 255, 255)

TITLE_TOP = 60
LINES_GAP = 10
LINE_HEIGHT = 36
TEXT_MARGIN = 60
TEXT_FOR_BACK = "Press Enter, Space or P to go back"
TEXT_BACK_COLOR = (150, 150, 180)


FIRST_COLOR: Color = (255, 255, 0)
TEXT_COLOR: Color = (255, 255, 255)
EMPTY_MESSAGE = "No scores yet. Be the first!"

BACK_KEYS = ("enter", "space", "pause")
Line = tuple[str, Color]

MIN_NAME_LENGTH = 3
MAX_NAME_LENGTH = 10
NAME_COLOR: Color = FIRST_COLOR
HINT_TEXT = (
    f"{MIN_NAME_LENGTH}-{MAX_NAME_LENGTH} characters: "
    "letters, numbers and spaces only"
)

SAVE_TEXT = "Press Enter to save"
WAIT_TEXT = f"Type at least {MIN_NAME_LENGTH} characters!"

SPACE_FOR_BACK_MESSAGE = 120
INSTRUCTIONS_IMAGE = "ui_instructions"
INSTRUCTIONS_SIZE = (1300, 780)


def load_asset(canvas: Canvas, name: str, size: tuple[int, int]) -> Image:
    """Share the menu image folder and the canvas cache across screens."""
    path = str(PATH_IMAGES / "menu_assets" / f"{name}.png")
    return canvas.load_image(path, size[0], size[1])


def draw_guide_text(canvas: Canvas) -> None:
    """Center the same return hint below both scores and instructions."""
    width = canvas.text_width(TEXT_FOR_BACK)
    canvas.draw_text(
        TEXT_FOR_BACK,
        (canvas.width - width) // 2,
        canvas.height - TEXT_MARGIN,
        TEXT_BACK_COLOR,
    )


def build_highscore_lines(scores: list[tuple[str, int]]) -> list[Line]:
    """Keep the manager's ranking and highlight first place."""
    if not scores:
        return [(EMPTY_MESSAGE, TEXT_COLOR)]

    lines: list[Line] = []
    for rank, (name, score) in enumerate(scores[:10], start=1):
        if rank == 1:
            color = FIRST_COLOR
        else:
            color = TEXT_COLOR
        lines.append((f"{rank}. {name} - {score} pts", color))
    return lines


class ButtonMenu:
    """Pair each button image with an action that App can handle."""

    def __init__(
        self,
        canvas: Canvas,
        title: str,
        buttons: list[tuple[str, str]],
        title_size: tuple[int, int] = TITLE_SIZE,
        escape_action: str | None = None,
    ) -> None:
        """Load the menu images and select the first action."""
        self.canvas: Canvas = canvas
        self.title_size: tuple[int, int] = title_size
        # Keep actions in image order so one index selects both.
        self.actions: list[str] = [action for _, action in buttons]
        self.escape_action: str | None = escape_action
        self.selected: int = 0

        self.subtitle: str = ""

        self.title_image: Image = self._load(title, title_size)

        self.button_images: list[Image] = []
        for name, _ in buttons:
            image = self._load(name, BUTTON_SIZE)
            self.button_images.append(image)

        self.cursor: Image = self._load(
            "pacman_right", (CURSOR_SIZE, CURSOR_SIZE)
        )

    def _load(self, name: str, size: tuple[int, int]) -> Image:
        """Load a menu image at the requested size on this canvas."""
        return load_asset(self.canvas, name, size)

    def reset(self) -> None:
        """Select Start or Resume each time the menu opens."""
        self.selected = 0

    def handle_key(self, key: str) -> str | None:
        """Move the cursor or return the chosen action to the app."""
        # Modulo lets the cursor wrap from either end of the list.
        count = len(self.actions)
        if key == "up":
            self.selected = (self.selected - 1) % count
        elif key == "down":
            self.selected = (self.selected + 1) % count

        elif key in ("enter", "space"):
            return self.actions[self.selected]
        elif key == "pause":
            # Pause resumes a paused game and has no action on the main menu.
            return self.escape_action
        return None

    def draw(self) -> None:
        """
        Center the title and buttons together, allowing for an optional
        score.
        """
        canvas = self.canvas
        title_w, title_h = self.title_size
        button_w, button_h = BUTTON_SIZE
        count = len(self.button_images)

        if self.subtitle:
            subtitle_space = SUBTITLE_SPACE
        else:
            subtitle_space = 0

        # There is one fewer gap than there are buttons.
        buttons_h = count * button_h + (count - 1) * BUTTON_GAP
        block_h = title_h + subtitle_space + TITLE_GAP + buttons_h
        top = (canvas.height - block_h) // 2

        canvas.clear(BACKGROUND)
        canvas.draw_image(self.title_image, (canvas.width - title_w) // 2, top)

        if self.subtitle:
            width = canvas.text_width(self.subtitle)
            canvas.draw_text(
                self.subtitle,
                (canvas.width - width) // 2,
                top + title_h + 10,
                SUBTITLE_COLOR,
            )

        x = (canvas.width - button_w) // 2
        y = top + title_h + subtitle_space + TITLE_GAP
        for index, image in enumerate(self.button_images):
            canvas.draw_image(image, x, y)
            if index == self.selected:
                cursor_y = y + (button_h - CURSOR_SIZE) // 2
                canvas.draw_image(
                    self.cursor, x - CURSOR_GAP - CURSOR_SIZE, cursor_y
                )
            y += button_h + BUTTON_GAP


class TextScreen:
    """Draw ranked lines using the color chosen for each entry."""

    def __init__(
        self,
        canvas: Canvas,
        title: str,
    ) -> None:
        """Load the title before the app supplies the score list."""
        self.canvas: Canvas = canvas
        self.lines: list[Line] = []
        self.title_image: Image = load_asset(canvas, title, SCREEN_TITLE_SIZE)

    def set_lines(self, lines: list[Line]) -> None:
        """
        Copy the list so later edits by the caller cannot change this
        screen.
        """
        self.lines = list(lines)

    def handle_key(self, key: str) -> str | None:
        """Return the back action if the player closes the scores."""
        if key in BACK_KEYS:
            return "back"
        return None

    def draw(self) -> None:
        """Center the score list between the title and the return hint."""
        canvas = self.canvas
        title_w, title_h = SCREEN_TITLE_SIZE

        canvas.clear(BACKGROUND)
        canvas.draw_image(
            self.title_image, (canvas.width - title_w) // 2, TITLE_TOP
        )

        y = TITLE_TOP + title_h + LINES_GAP
        for text, color in self.lines:
            if text:
                width = canvas.text_width(text)
                canvas.draw_text(text, (canvas.width - width) // 2, y, color)
            # Even an empty line takes up a row.
            y += LINE_HEIGHT

        draw_guide_text(canvas)


class NameEntryScreen:
    """
    Collect a name after either outcome using the score manager's validator.
    """

    def __init__(
        self, canvas: Canvas, is_valid: Callable[[str], bool]
    ) -> None:
        """Keep the name validator and load both end screens."""
        self.canvas: Canvas = canvas
        self.is_valid = is_valid
        self.text: str = ""
        self.score: int = 0
        self.victory: bool = False
        self.titles: dict[bool, Image] = {
            False: load_asset(canvas, "ui_title_game_over", SCREEN_TITLE_SIZE),
            True: load_asset(canvas, "ui_title_victory", SCREEN_TITLE_SIZE),
        }

    @property
    def name(self) -> str:
        """Trim the submitted name without moving the cursor while typing."""
        return self.text.strip()

    @property
    def can_submit(self) -> bool:
        """
        Require three characters here even though the file accepts shorter
        names.
        """
        return len(self.name) >= MIN_NAME_LENGTH and self.is_valid(self.name)

    def start(self, victory: bool, score: int) -> None:
        """Clear the last player's input before collecting a new name."""
        self.victory = victory
        self.score = score
        self.text = ""
        self.canvas.start_text()

    def handle_text(self, text: str) -> None:
        """
        Check each new character so one invalid key does not erase the name.
        """
        for c in text:
            if self.is_valid(self.text + c):
                self.text += c

    def handle_key(self, key: str) -> str | None:
        """
        Handle editing keys separately and stop collecting text on
        submission.
        """
        if key == "backspace":
            self.text = self.text[:-1]
        elif key == "enter" and self.can_submit:
            self.canvas.stop_text()
            return "submit"
        return None

    def draw(self) -> None:
        """Show the result, typed name and when the player can save."""
        canvas = self.canvas
        title_w, title_h = SCREEN_TITLE_SIZE

        canvas.clear(BACKGROUND)
        canvas.draw_image(
            self.titles[self.victory], (canvas.width - title_w) // 2, TITLE_TOP
        )
        y = TITLE_TOP + title_h + LINES_GAP
        self._draw_centered(f"Score: {self.score}", y, TEXT_COLOR)
        self._draw_centered(
            "Enter your name", y + 2 * LINE_HEIGHT, TEXT_COLOR
        )
        self._draw_centered(f"{self.text}_", y + 3 * LINE_HEIGHT, NAME_COLOR)
        self._draw_centered(HINT_TEXT, y + 5 * LINE_HEIGHT, TEXT_COLOR)

        if self.can_submit:
            tmp = SAVE_TEXT
        else:
            tmp = WAIT_TEXT
        self._draw_centered(tmp, canvas.height - TEXT_MARGIN, TEXT_COLOR)

    def _draw_centered(self, text: str, y: int, color: Color) -> None:
        """
        Measure the rendered width because letters can have different
        widths.
        """
        width = self.canvas.text_width(text)
        self.canvas.draw_text(text, (self.canvas.width - width) // 2, y, color)


class ImageScreen:
    """Show the instructions as one image with the same back keys as scores."""

    def __init__(
        self, canvas: Canvas, name: str, size: tuple[int, int]
    ) -> None:
        """Load the instructions once at the requested size."""
        self.canvas: Canvas = canvas
        self.size: tuple[int, int] = size
        self.image: Image = load_asset(canvas, name, size)

    def handle_key(self, key: str) -> str | None:
        """Return the back action if the player closes the guide."""
        if key in BACK_KEYS:
            return "back"
        return None

    def draw(self) -> None:
        """Show the instructions and the keys that return to the menu."""
        canvas = self.canvas
        width, height = self.size
        top = (canvas.height - height) // 2
        canvas.clear(BACKGROUND)

        canvas.draw_image(
            self.image,
            (canvas.width - SPACE_FOR_BACK_MESSAGE - width) // 2,
            max(top, 0),
        )
        draw_guide_text(canvas)
