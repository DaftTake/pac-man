import pygame
from src.maze.adapter import MazeData, Position
from collections.abc import Iterable # anything that can be looped about him.
import time
from pathlib import Path


Color = tuple[int, int, int]
Actor = tuple[Position, Position]  # (previous cell, current cell)

GHOST_COLORS: tuple[Color, ...] = (
    (255, 0, 0),
    (255, 184, 255),
    (0, 255, 255),
    (255, 184, 82),
)

HUD_HEIGHT = 120

BACKGROUND: Color = (20, 20, 30)
WALL: Color = (0,255,255) # (255, 255, 0) (0, 0, 255)
WALL_THICKNESS = 1
BLOCKED: Color = (50, 80, 210)

PLAYER_COLOR: Color = (255, 230, 0)

KEY_NAMES: dict[int, str] = {
    pygame.K_UP: "up",
    pygame.K_w: "up",
    pygame.K_z: "up",
    pygame.K_DOWN: "down",
    pygame.K_s: "down",
    pygame.K_LEFT: "left",
    pygame.K_a: "left",
    pygame.K_q: "left",
    pygame.K_RIGHT: "right",
    pygame.K_d: "right",
    pygame.K_p: "pause",
    pygame.K_ESCAPE: "pause",

    pygame.K_c: "cheat",
    pygame.K_i: "invincible",
    pygame.K_n: "skip",

    pygame.K_RETURN: "enter",
    pygame.K_KP_ENTER: "enter",
    pygame.K_SPACE: "space",
    pygame.K_BACKSPACE: "backspace",
}


NORTH = 1
EAST = 2
SOUTH = 4
WEST = 8

PACGUM_COLOR: Color = (255, 220, 180)
SUPER_PACGUM_COLOR: Color = (255, 255, 255)

FPS = 60
FRAME_TIME = 1 / FPS # how may seconds each frame should take. 1/60 = 0.0166666666666667 seconds per frame.
MAX_DT = 0.1

PATH_IMAGES = Path(__file__).parents[2] / "assets"
GHOST_COLOR_NAMES = ("red", "pink", "cyan", "orange")

NAMES_OF_GHOSTS_PACMAN: tuple[str, ...] = (
    "pacman_closed",
    "pacman_up",
    "pacman_down",
    "pacman_left",
    "pacman_right",

    "ghost_red_a",
    "ghost_red_b",
    "ghost_pink_a",
    "ghost_pink_b",
    "ghost_cyan_a",
    "ghost_cyan_b",
    "ghost_orange_a",
    "ghost_orange_b",

    "edible_blue_a",
    "edible_blue_b",
    "edible_white_a",
    "edible_white_b",

    "eyes_up",
    "eyes_down",
    "eyes_left",
    "eyes_right",
)

LEG_INTERVAL = 0.15
BLINK_INTERVAL = 0.2 # xhal dail lwa9et li kayb9a ybdel bin blue ou white 2s before power effect end. 
BLINK_TIME = 2.0 # xhal dail lwa9et li kayb9a ybdel bin blue ou white 2s before power effect end.
#---
ANIM_INTERVAL = 0.1

Image = pygame.Surface # image buffer we can draw on it and then draw it on the screen.
MISSING_COLOR: Color = (255, 0, 255) # magenta

STEP_NAMES: dict[tuple[int, int], str] = {
    (0, -1): "up",
    (1, 0): "right",
    (0, 1): "down",
    (-1, 0): "left",
}


class Canvas:
    def __init__(self, width: int, height: int, title: str) -> None:
        pygame.init()
        self.width: int = width
        self.height: int = height

        self._closed: bool = False
        self._keys: list[str] = []

        self._text_mode: bool = False
        self._chars: list[str] = []

        self._images: dict[tuple[str, int, int], Image] = {} # -- 

        self._screen = pygame.display.set_mode((width, height))

        self._font = pygame.font.Font(None, 24)

        pygame.display.set_caption(title) # Set the window title

        # 3la hseb system katrje3 wahed l value like hio lwa9et.
        # katrje3 wahed l value li hia time mkihmnach mnin kiabda meis kiahmna vules dail 3 called.
        self._last_frame: float = time.perf_counter()

    # in MLX len(text) * CHAR_WIDTH.
    def text_width(self, text: str) -> int:
        return (self._font.size(text)[0]) # w and h we take w

    def clear(self, color: Color) -> None: # mlx_clear_window
        self._screen.fill(color) # fill the entire screen with the specified color

    def new_image(self, width: int, height: int) -> Image:
        return pygame.Surface((width, height), pygame.SRCALPHA)

    @staticmethod
    def fill_rect(
        image: Image, x: int, y: int, w: int, h: int, color: Color
    ) -> None:
        image_w, image_h = image.get_size()
        for py in range(max(0, y), min(image_h, y + h)):
            for px in range(max(0, x), min(image_w, x + w)):
                image.set_at((px, py), color)

    def draw_text(self, text: str, x: int, y: int, color: Color) -> None:
        image = self._font.render(text, True, color)
        self._screen.blit(image, (x, y))
    
    # update the window and return the time bte 2 frames.
    def present(self) -> float:
        pygame.display.flip()
        # xhal ba9i dial lwa9et l time dial one frame.
        # objctif: 1 frame = 1/60 seconds = 0.0166666666666667 seconds
        remaining = self._last_frame + FRAME_TIME - time.perf_counter()
        if remaining > 0:
            time.sleep(remaining)
        now = time.perf_counter()
        dt = now - self._last_frame # how much time has passed since the last frame.
        self._last_frame = now
        return min(dt, MAX_DT)

    def _touch(self) -> None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self._closed = True
            elif event.type == pygame.KEYDOWN:
                name = KEY_NAMES.get(event.key)
                if name is not None:
                    self._keys.append(name)

                if (
                    self._text_mode
                    and len(event.unicode) == 1 # handel bottom like Esc empty str...
                    and event.unicode.isprintable() # like entry or backspace
                ):
                    self._chars.append(event.unicode)

    def should_close(self) -> bool:
        self._touch()
        return self._closed

    def poll_keys(self) -> list[str]:
        self._touch()
        keys = self._keys
        self._keys = []
        return keys

    def close(self) -> None: # close the pygame window and quit pygame
        pygame.quit()

    # i will call this method when i want to start typing text for highscore.
    def start_text(self) -> None:
        self._text_mode = True
        self._chars = []

    def stop_text(self) -> None:
        self._text_mode = False
        self._chars = []

    def poll_text(self) -> str:
        self._touch()
        text = "".join(self._chars)
        self._chars = []
        return text

# ----------------------

    def load_image(self, path: str, width: int, height: int) -> Image:
        key = (path, width, height)
        cached = self._images.get(key)
        if cached is not None:
            return cached
        
        try:
            # load the image and convert it to a format (surface) that can be used by pygame.
            # convert_alpha() make the image support transparency (alpha channel).( chafafiya)
            source = pygame.image.load(path).convert_alpha()
            image = self._scale(source, width, height)
        except (pygame.error, OSError):
            # If the image fails to load, create a placeholder image.
            image = pygame.Surface((width, height))
            image.fill(MISSING_COLOR)
        self._images[key] = image
        return image

    @staticmethod
    def _scale(source: Image, width: int, height: int) -> Image:
        # get the originale width & height of the source image
        # this get_size() method in pygame.surface returns a tuple (width, height).
        src_w, src_h = source.get_size()
        if (src_w, src_h) == (width, height):
            return source
        
        target = pygame.Surface((width, height), pygame.SRCALPHA)
        # pygame.Surface((width, height)) make a new surface (image buffer) with the specified width and height.
        # pygame.SRCALPHA means the surface will support transparency (alpha channel).
        for y in range(height):
            # get new line of pixels from the source.
            sy = y * src_h // height
            # hna kanfix y ou kanmchiw f L to R kantab3o l pixels f source b set ou kanjibihom men l2asliaye b get_at.
            for x in range(width):
                s_x_y = source.get_at((x * src_w // width, sy))
                target.set_at((x, y), s_x_y)
        return target


    def draw_image(self, image: Image, x: int, y: int) -> None:
        self._screen.blit(image, (x, y)) # draw the image on the screen at (x, y)
        # mlx_put_image_to_window(self._mlx, self._window, image, x, y).

class Renderer:
    def __init__(self, canvas: Canvas) -> None: # canvas is an instance of the Canvas class that will be used for rendering
        self.canvas: Canvas = canvas
        self.maze: MazeData | None = None

        self.cell_size: int = 0 # It will store the size of each cell in pixels.
        self.offset_x: int = 0
        self.offset_y: int = 0

        self.sprite_size: int = 0
        self.images: dict[str, Image] = {}

        self.directions: dict[str, str] = {}
        self.anim: float = 0.0 # animation time for player and ghosts.


        self.maze_layer: Image | None = None
        self.pacgum_image: Image | None = None
        self.super_image: Image | None = None

    # The method calculates:
    # 1. How many rows the maze has.
    # 2. How many columns it has.
    # 3. The size of each cell.
    # 4. The position of the maze inside the window.

    def set_level(self, maze: MazeData) -> None:
        rows = len(maze.grid)
        columns = len(maze.grid[0])
        area_height = self.canvas.height - HUD_HEIGHT

        # the calculates the maximum cell width and height that can fit in the canvas.
        # like deja kiakon 3andna height ou width dalil windows b pixels
        # so mli kandiro height // rows wla width // columns,
        # (800 // 10) -> 800 pixels f height ou 10 cells f height, donc cell_size = 80 pixels.
        # ya3ni kola sell fiha 80 pixel hadchi kamel hitach bghina ->

        # We want every cell to have the same size.
        # We also want the whole maze to fit inside the window.

        self.cell_size = max(1, min(self.canvas.width // columns, area_height // rows),)
        # columns * self.cell_size Means the total width of maze in pixels.
        # 800 - 550 = 250 we have 250 pixels  of free spqce:
        # we divide by 2 we want the same free space on the left and right.
        self.offset_x = (self.canvas.width - columns * self.cell_size) // 2
        self.offset_y = HUD_HEIGHT + (area_height - rows * self.cell_size) // 2
        self.maze = maze
        
        self.sprite_size = max(3, self.cell_size * 80 // 100) # 75% from cell sice

        for name in NAMES_OF_GHOSTS_PACMAN:
            path = (PATH_IMAGES / f"{name}.png")

            image = self.canvas.load_image(
                str(path),
                self.sprite_size,
                self.sprite_size
            )
            self.images[name] = image
        self.directions = {}

        self._build_maze_layer(maze)
        self._build_pellet_images()

    # It converts a maze position into a screen pixel position.
    # Why do we need this?
    # Because the maze works with cells, but Pygame draws using pixels.

    # For example:
        # Position(3, 2) this means Column 3 and Row 2
        # But Pygame needs somthing like (165, 110). These are pixel coordinates.

    def cell_to_pixel(self, position: Position) -> tuple[int, int]:
        x, y = position
        return (
            self.offset_x + x * self.cell_size,
            self.offset_y + y * self.cell_size,
        )

    def _build_maze_layer(self, maze: MazeData) -> None:
        """Draw the walls once, in a transparent image.

        This uses set_at (slow), so it runs once per level and never
        inside the frame loop.
        """
        size = self.cell_size
        thick = WALL_THICKNESS
        fill = self.canvas.fill_rect
        layer = self.canvas.new_image(
            len(maze.grid[0]) * size, len(maze.grid) * size
        )

        for y, row in enumerate(maze.grid):
            for x, value in enumerate(row):
                px, py = x * size, y * size

                if value == 15:
                    fill(layer, px, py, size, size, BLOCKED)
                    continue

                if value & NORTH:
                    fill(layer, px, py, size, thick, WALL)
                if value & EAST:
                    fill(layer, px + size - thick, py, thick, size, WALL)
                if value & SOUTH:
                    fill(layer, px, py + size - thick, size, thick, WALL)
                if value & WEST:
                    fill(layer, px, py, thick, size, WALL)
        self.maze_layer = layer

    def _build_pellet_images(self) -> None:
        """Build the two small images used for every pellet."""
        small = max(2, self.cell_size // 5)  # pacgum: 20% of a cell
        big = max(4, self.cell_size // 2)  # super-pacgum: 50% of a cell
        self.pacgum_image = self._make_dot(small, PACGUM_COLOR)
        self.super_image = self._make_dot(big, SUPER_PACGUM_COLOR)

    def _make_dot(self, size: int, color: Color) -> Image:
        """Create a square image filled with one color."""
        image = self.canvas.new_image(size, size)
        self.canvas.fill_rect(image, 0, 0, size, size, color)
        return image

    def draw_maze(self) -> None:
        """Draw the prebuilt maze image (one draw_image per frame)."""
        if self.maze_layer is None:
            return
        self.canvas.draw_image(self.maze_layer, self.offset_x, self.offset_y)

    def draw_pellets(
        self,
        pacgums: Iterable[Position],
        super_pacgums: Iterable[Position],
    ) -> None:
        """Draw the pellets that are not eaten yet."""
        if self.pacgum_image is None or self.super_image is None:
            return
        for position in pacgums:
            self._draw_centered(self.pacgum_image, position)
        for position in super_pacgums:
            self._draw_centered(self.super_image, position)

    def _draw_centered(self, image: Image, position: Position) -> None:
        """Draw an image in the middle of a cell."""
        px, py = self.cell_to_pixel(position)
        width, height = image.get_size()
        margin_x = (self.cell_size - width) // 2
        margin_y = (self.cell_size - height) // 2
        self.canvas.draw_image(image, px + margin_x, py + margin_y)

    def _adress(self, actor: Actor, progress: float) -> tuple[int, int]:
        x0, y0 = self.cell_to_pixel(actor[0])
        x1, y1 = self.cell_to_pixel(actor[1])
        t = max(0.0, min(1.0, progress)) # progress is a value between 0 and 1 chhal daz dail lwa9et ma bin movement dail player ou ghots.
        return round(x0 + (x1 - x0) * t), round(y0 + (y1 - y0) * t)

    def tick(self, dt: float) -> None:
        self.anim += dt

    # this method kadir checking 3la direction dial (P^G) and save last direction if not moving.
    # had l method kandiroha ghir bach na9der ndir managment l rasem dail player ou ghots.
    # bach na3ref f kola mra ax ghadu natbe3 wach eays kiachouf up.down y player wach fem left/r
    def _face(self, key: str, actor: Actor, default: str) -> str:
        previous, current = actor
        delta = (current[0] - previous[0], current[1] - previous[1])
        name = STEP_NAMES.get(delta)
        if name is not None:
            self.directions[key] = name
        return self.directions.get(key, default)

    # if player is moving, we switch between open and closed if not we still do last direction and open mouth.
    def _player_close_open(self, actor: Actor) -> str:
        facing = self._face("player", actor, "right")
        moving = actor[0] != actor[1]
        if moving and int(self.anim / ANIM_INTERVAL) % 2 == 1:
            return "pacman_closed" 
        return f"pacman_{facing}"

    def _ghost_layers(
        self, index: int, actor: Actor, state: str, power_left: float
    ) -> list[str]:
        facing = self._face(f"ghost{index}", actor, "left")

        if int(self.anim / LEG_INTERVAL) % 2 == 0:
            leg = "a" 
        else:
            leg = "b"

        # if i eat the ghost, we only draw the eyes of last moment.
        if state in ("waiting"): # eaten
            return [f"eyes_{facing}"]

        if state == "frightened":
            blink = (
                power_left < BLINK_TIME # time li b9a men power effect dial super pacgum 2s 9reb ysali.
                and int(self.anim / BLINK_INTERVAL) % 2 == 1 # 0.2s kiwali byed ou blue. like rah 9rib yssali
            )
            if blink:
                color = "white"
            else:
                color = "blue"
            return [f"edible_{color}_{leg}"]

        color = GHOST_COLOR_NAMES[index % len(GHOST_COLOR_NAMES)]
        return [f"ghost_{color}_{leg}", f"eyes_{facing}"]

    def _draw_images(
        self, name: str, px: int, py: int, fallback: Color
    ) -> None:
        sprite = self.images[name]
        margin = (self.cell_size - self.sprite_size) // 2
        self.canvas.draw_image(sprite, px + margin, py + margin)

    def draw_actors(
        self,
        player: Actor,
        ghosts: list[tuple[Actor, str]],
        progress: float,
        power_left: float,
        player_progress: float,
    ) -> None:
        for index, (actor, state) in enumerate(ghosts):
            px, py = self._adress(actor, progress) #--
            color = GHOST_COLORS[index % len(GHOST_COLORS)]
            for name in self._ghost_layers(index, actor, state, power_left):
                # continue
                self._draw_images(name, px, py, color)
        px, py = self._adress(player, player_progress)
        name = self._player_close_open(player)
        self._draw_images(name, px, py, PLAYER_COLOR)

    def draw_frame(
        self,
        pacgums: Iterable[Position],
        super_pacgums: Iterable[Position],
        player: Actor,
        ghosts: list[tuple[Actor, str]],
        progress: float,
        power_left: float,
        player_progress: float,
    ) -> None:

        self.canvas.clear(BACKGROUND)
        self.draw_maze()
        self.draw_pellets(pacgums, super_pacgums)
        self.draw_actors(player, ghosts, progress, power_left, player_progress)