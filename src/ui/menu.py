from src.ui.renderer import BACKGROUND, PATH_IMAGES, Canvas, Color, Image
# from Collections.abc import Callable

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
LINES_GAP = 10 # first line and the title.
LINE_HEIGHT = 36 # height of each line of text.
TEXT_MARGIN = 60 # space between the text and the screen bottom.
TEXT_FOR_BACK = "Press Enter, Space or P to go back"
TEXT_BACK_COLOR = (150, 150, 180)


FIRST_COLOR: Color = (255, 255, 0)
TEXT_COLOR: Color = (255, 255, 255)
EMPTY_MESSAGE = "NO Scores yet, kon nta hio lawel!!"

BACK_KEYS = ("enter", "space", "pause")  # keys that will return an action.
Line = tuple[str, Color] # for type hint.

MIN_NAME_LENGTH = 3
MAX_NAME_LENGTH = 10
NAME_COLOR: Color = FIRST_COLOR
HINT_TEXT = (
    f"{MIN_NAME_LENGTH}-{MAX_NAME_LENGTH} characters: "
    "letters, numbers and spaces only"
)

SAVE_TEXT = "Press Enter to save"
WAIT_TEXT = "Type at leadt 3 characters!"

SPACE_FOR_BACK_MESSAGE = 120
INSTRUCTIONS_IMAGE = "ui_instructions"
INSTRUCTIONS_SIZE = (1300, 780)

# i do this function outside cuase it's not need anything.
def load_asset(canvas: Canvas, name: str, size: tuple[int, int]) -> Image:
    path = str(PATH_IMAGES / "menu_assets" / f"{name}.png")
    return canvas.load_image(path, size[0], size[1])

def draw_guid_text(canvas: Canvas) -> None:
    width = canvas.text_width(TEXT_FOR_BACK)
    canvas.draw_text(
        TEXT_FOR_BACK,
        (canvas.width - width) // 2,
        canvas.height - TEXT_MARGIN,
        TEXT_BACK_COLOR,
    )

def build_highscore_lines(scores: list[tuple[str, int]]) -> list[Line]:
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
    def __init__(
        self,
        canvas: Canvas,
        title: str,
        buttons: list[tuple[str, str]], # (image name, action)
        title_size: tuple[int, int] = TITLE_SIZE,
        escape_action: str | None = None, # esc and p just work if i be in the game.
    ) -> None:
        # if not buttons:
        #     raise ValueError("A menu needs at least one button")

        self.canvas: Canvas = canvas
        self.title_size: tuple[int, int] = title_size
        self.actions: list[str] = [action for _, action in buttons]
        self.escape_action: str | None = escape_action # what i do if i press escape or pause.
        self.selected: int = 0 # selected button index started by 0 (START).

        self.subtitle: str = "" # who best score in the game, i will pet it in app.

        self.title_image: Image = self._load(title, title_size)

        self.button_images: list[Image] = []
        for name, _ in buttons:
            image = self._load(name, BUTTON_SIZE)
            self.button_images.append(image)
        
        self.cursor: Image = self._load(
            "pacman_right", (CURSOR_SIZE, CURSOR_SIZE)
        )

    def _load(self, name: str, size: tuple[int, int]) -> Image:
        return load_asset(self.canvas, name, size)

    # reset the selected button to the first one (resume if we puased game, start if we are in the main menu).
    def reset(self) -> None:
        self.selected = 0

    def handle_key(self, key: str) -> str | None:
        count = len(self.actions)
        if key == "up":
            self.selected = (self.selected - 1) % count # to up.
        elif key == "down":
            self.selected = (self.selected + 1) % count # to down.

        elif key in ("enter", "space"): # if i press enter or space, i will return the action of the selected button.
            return self.actions[self.selected]
        elif key == "pause": # if i press p or Esc and im in menu nothing will happen, but if i press it in the game, it will return the escape action.
            return self.escape_action
        return None

    def draw(self) -> None:
        canvas = self.canvas
        title_w, title_h = self.title_size
        button_w, button_h = BUTTON_SIZE
        count = len(self.button_images)

        if self.subtitle: 
            subtitle_space = SUBTITLE_SPACE
        else:
            subtitle_space = 0

        buttons_h = count * button_h + (count - 1) * BUTTON_GAP # hight of all buttons + gaps between them.
        block_h = title_h + subtitle_space + TITLE_GAP + buttons_h
        top = (canvas.height - block_h) // 2 # vertical center of the menu.

        canvas.clear(BACKGROUND)
        canvas.draw_image(
            self.title_image, (canvas.width - title_w) // 2, top
        )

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
    def __init__(
            self, canvas: Canvas, title: str,
    ) -> None:
        self.cavas: Canvas = canvas
        self.lines: list[Line] = []
        self.title_image: Image = load_asset(canvas, title, SCREEN_TITLE_SIZE)

    def set_lines(self, lines: list[Line]) -> None:
        self.lines = list(lines)

    def handle_key(self, key: str) -> None:
        if key in BACK_KEYS:
            return "back"
        return None

    def draw(self) -> None:
        canvas = self.cavas
        title_w, title_h = SCREEN_TITLE_SIZE

        canvas.clear(BACKGROUND)
        canvas.draw_image(
            self.title_image, (canvas.width - title_w) // 2, TITLE_TOP
        )

        y = TITLE_TOP + title_h + LINES_GAP # start drawing the lines after the title and the gap.
        for text, color in self.lines:
            if text:
                width = canvas.text_width(text)
                canvas.draw_text(text, (canvas.width - width) // 2, y, color)
            y += LINE_HEIGHT

        # Draw the guidance text
        draw_guid_text(canvas)


    
class NameEntryScreen:
    def __init__(self, canvas: Canvas, is_valid) -> None:
        self.canvas: Canvas = canvas
        self.is_valid = is_valid
        self.text: str = ""
        self.score: int = 0
        self.victory: bool = False
        self.titles: dict[bool, Image] = {
            False: load_asset(canvas, "ui_title_game_over", SCREEN_TITLE_SIZE),
            True: load_asset(canvas, "ui_title_victory", SCREEN_TITLE_SIZE)
        }

    @property
    def name(self) -> str:
        return self.text.strip() # remove the spaces from the name.

    # this if botton Enter is enable or not.
    @property
    def can_submit(self) -> bool:
        return len(self.name) >= MIN_NAME_LENGTH and self.is_valid(self.name)

    # when the name entry screen is started, i will set the victory and score, and reset the text.
    def start(self, victory: bool, score: int) -> None:
        self.victory = victory
        self.score = score
        self.text = ""
        self.canvas.start_text()

    def handle_text(self, text: str) -> None:
        for c in text:
            if self.is_valid(self.text + c):
                self.text += c

    def handle_key(self, key: str) -> str | None:
        if key == "backspace":
            self.text = self.text[:-1] # nothing if the text is empty.
        elif key == "enter" and self.can_submit:
            self.canvas.stop_text()
            return "submit"
        return None

    def draw(self) -> None:
        canvas = self.canvas
        title_w, title_h = SCREEN_TITLE_SIZE

        canvas.clear(BACKGROUND)
        canvas.draw_image(
            self.titles[self.victory],
            (canvas.width - title_w) // 2,
            TITLE_TOP
        )
        y = TITLE_TOP + title_h + LINES_GAP
        self._draw_centered(f"Score: {self.score}", y, TEXT_COLOR)
        self._draw_centered(
            f"Enter your name", y + 2 * LINE_HEIGHT, TEXT_COLOR
        )
        self._draw_centered(f"{self.text}_", y + 3 * LINE_HEIGHT, NAME_COLOR)
        self._draw_centered(HINT_TEXT, y + 5 * LINE_HEIGHT, TEXT_COLOR)

        if self.can_submit:
            tmp = SAVE_TEXT
        else:
            tmp = WAIT_TEXT
        self._draw_centered(tmp, canvas.height - TEXT_MARGIN, TEXT_COLOR)     



    def _draw_centered(self, text: str, y: int, color: Color) -> None:
        wodth = self.canvas.text_width(text)
        self.canvas.draw_text(
            text, (self.canvas.width - wodth) // 2, y, color
        )

class ImageScreen:
    def __init__(self, canvas: Canvas, name: str, size: tuple[int, int]) -> None:
        self.canvas: Canvas = canvas
        self.size: tuple[int, int] = size
        self.image: Image = load_asset(canvas, name, size)

    def handle_key(self, key: str) -> str | None:
        if key in BACK_KEYS:
            return "back"
        return None

    def draw(self) -> None:
        canvas = self.canvas
        width, height = self.size
        top = (canvas.height - height) // 2
        canvas.clear(BACKGROUND)

        canvas.draw_image(
            self.image, (canvas.width -SPACE_FOR_BACK_MESSAGE - width) // 2, max(top, 0)
        )
        draw_guid_text(canvas)
