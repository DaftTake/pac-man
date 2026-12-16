import pygame
from src.maze.adapter import MazeData, Position
from collections.abc import Iterable
import time
from pathlib import Path

Color = tuple[int, int, int]
# The two cells mark the start and destination of one move.
Actor = tuple[Position, Position]


HUD_HEIGHT = 120

BACKGROUND: Color = (20, 20, 30)
WALL: Color = (0, 255, 255)
WALL_THICKNESS = 1
BLOCKED: Color = (50, 80, 210)

# Map arrows and common keyboard layouts to the same game actions.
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
FRAME_TIME = 1 / FPS
MAX_DT = 0.1

# Find assets relative to this file even when launched elsewhere.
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
# One setting controls how often the color changes, the other when it starts.
BLINK_INTERVAL = 0.2
BLINK_TIME = 2.0
ANIM_INTERVAL = 0.1

Image = pygame.Surface
MISSING_COLOR: Color = (255, 0, 255)

STEP_NAMES: dict[tuple[int, int], str] = {
    (0, -1): "up",
    (1, 0): "right",
    (0, 1): "down",
    (-1, 0): "left",
}


class Canvas:
    """Keep window events, frame timing and pixel operations in one place."""

    def __init__(self, width: int, height: int, title: str) -> None:
        """Open the window and start timing the first frame."""
        pygame.init()
        self.width: int = width
        self.height: int = height

        self._closed: bool = False
        self._keys: list[str] = []

        self._text_mode: bool = False
        self._chars: list[str] = []

        self._images: dict[tuple[str, int, int], Image] = {}

        self._screen = pygame.display.set_mode((width, height))

        self._font = pygame.font.Font(None, 24)

        pygame.display.set_caption(title)

        self._last_frame: float = time.perf_counter()

    def text_width(self, text: str) -> int:
        """
        Measure text in pixels so callers can center it with the current
        font.
        """
        return self._font.size(text)[0]

    def clear(self, color: Color) -> None:
        """Fill the window with the background color for a new frame."""
        self._screen.fill(color)

    def new_image(self, width: int, height: int) -> Image:
        """
        Start with transparent pixels so empty areas show the layer below.
        """
        return pygame.Surface((width, height), pygame.SRCALPHA)

    @staticmethod
    def fill_rect(
        image: Image, x: int, y: int, w: int, h: int, color: Color
    ) -> None:
        """Clip the rectangle to the image before writing individual pixels."""
        image_w, image_h = image.get_size()
        for py in range(max(0, y), min(image_h, y + h)):
            for px in range(max(0, x), min(image_w, x + w)):
                image.set_at((px, py), color)

    def draw_text(self, text: str, x: int, y: int, color: Color) -> None:
        """Draw text with its top left corner at pixel (x, y)."""
        image = self._font.render(text, True, color)
        self._screen.blit(image, (x, y))

    def present(self) -> float:
        """Show the frame and return elapsed seconds for the next update."""
        pygame.display.flip()
        # Sleep only for the time left after drawing this frame.
        remaining = self._last_frame + FRAME_TIME - time.perf_counter()
        if remaining > 0:
            time.sleep(remaining)
        now = time.perf_counter()
        dt = now - self._last_frame
        self._last_frame = now
        # Cap long delays so a stalled window cannot jump far ahead.
        return min(dt, MAX_DT)

    def _touch(self) -> None:
        """
        Drain window events into queues so checking for quit also preserves
        input.
        """
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self._closed = True
            elif event.type == pygame.KEYDOWN:
                name = KEY_NAMES.get(event.key)
                if name is not None:
                    self._keys.append(name)

                # Keep printable name input separate from commands like
                # Backspace.
                if (
                    self._text_mode
                    and len(event.unicode) == 1
                    and event.unicode.isprintable()
                ):
                    self._chars.append(event.unicode)

    def should_close(self) -> bool:
        """Read pending events and report a request to close the window."""
        self._touch()
        return self._closed

    def poll_keys(self) -> list[str]:
        """
        Hand over the pending actions once so a key press cannot repeat next
        frame.
        """
        self._touch()
        keys = self._keys
        self._keys = []
        return keys

    def close(self) -> None:
        """Close the window and release Pygame resources."""
        pygame.quit()

    def start_text(self) -> None:
        """Start a fresh character buffer for the name entry screen."""
        self._text_mode = True
        self._chars = []

    def stop_text(self) -> None:
        """Discard pending characters when leaving name entry."""
        self._text_mode = False
        self._chars = []

    def poll_text(self) -> str:
        """
        Return typed characters in order and clear them for the next frame.
        """
        self._touch()
        text = "".join(self._chars)
        self._chars = []
        return text

    def load_image(self, path: str, width: int, height: int) -> Image:
        """
        Cache by path and size because the same sprite can appear at several
        scales.
        """
        key = (path, width, height)
        cached = self._images.get(key)
        if cached is not None:
            return cached

        try:
            # Keep the transparent pixels around each sprite.
            source = pygame.image.load(path).convert_alpha()
            image = self._scale(source, width, height)
        except (pygame.error, OSError):
            # A bright placeholder makes a missing asset easy to locate.
            image = pygame.Surface((width, height))
            image.fill(MISSING_COLOR)
        self._images[key] = image
        return image

    @staticmethod
    def _scale(source: Image, width: int, height: int) -> Image:
        """
        Map each output pixel back to a source pixel using integer division.
        This keeps sprite edges sharp and preserves transparency.
        """
        src_w, src_h = source.get_size()
        if (src_w, src_h) == (width, height):
            return source

        target = pygame.Surface((width, height), pygame.SRCALPHA)
        for y in range(height):
            # All pixels on this output row use the same source row.
            sy = y * src_h // height
            for x in range(width):
                s_x_y = source.get_at((x * src_w // width, sy))
                target.set_at((x, y), s_x_y)
        return target

    def draw_image(self, image: Image, x: int, y: int) -> None:
        """Place the image with its top left corner at pixel (x, y)."""
        self._screen.blit(image, (x, y))


class Renderer:
    """Translate engine cells into pixels and choose sprites for each frame."""

    def __init__(self, canvas: Canvas) -> None:
        """Set up the canvas and leave cell sizes for the first level."""
        self.canvas: Canvas = canvas

        self.cell_size: int = 0
        self.offset_x: int = 0
        self.offset_y: int = 0

        self.sprite_size: int = 0
        self.images: dict[str, Image] = {}

        self.directions: dict[str, str] = {}
        self.anim: float = 0.0

        self.maze_layer: Image | None = None
        self.pacgum_image: Image | None = None
        self.super_image: Image | None = None

    def set_level(self, maze: MazeData) -> None:
        """
        Fit the maze below the HUD and rebuild images that depend on cell
        size.
        """
        rows = len(maze.grid)
        columns = len(maze.grid[0])
        area_height = self.canvas.height - HUD_HEIGHT

        # The tighter dimension sets the square size so both axes fit.
        self.cell_size = max(
            1,
            min(self.canvas.width // columns, area_height // rows),
        )
        # Split spare space evenly and leave the HUD above the maze.
        self.offset_x = (self.canvas.width - columns * self.cell_size) // 2
        self.offset_y = HUD_HEIGHT + (area_height - rows * self.cell_size) // 2

        # Use 80 percent of the cell to leave a gap beside the walls.
        self.sprite_size = max(3, self.cell_size * 80 // 100)

        for name in NAMES_OF_GHOSTS_PACMAN:
            path = PATH_IMAGES / f"{name}.png"

            image = self.canvas.load_image(
                str(path), self.sprite_size, self.sprite_size
            )
            self.images[name] = image
        self.directions = {}

        self._build_maze_layer(maze)
        self._build_pellet_images()

    def cell_to_pixel(self, position: Position) -> tuple[int, int]:
        """
        Return the top left of a cell, including the margins around the
        maze.
        """
        x, y = position
        return (
            self.offset_x + x * self.cell_size,
            self.offset_y + y * self.cell_size,
        )

    def _build_maze_layer(self, maze: MazeData) -> None:
        """
        Draw walls once per level so the frame loop can reuse one image
        instead of setting each wall pixel again.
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

                # Four closed sides mean a solid block.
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
        """
        Reuse two images across the maze. Power pellets are larger so
        players can spot them quickly.
        """
        small = max(2, self.cell_size // 5)
        big = max(4, self.cell_size // 2)
        self.pacgum_image = self._make_dot(small, PACGUM_COLOR)
        self.super_image = self._make_dot(big, SUPER_PACGUM_COLOR)

    def _make_dot(self, size: int, color: Color) -> Image:
        """Fill a small square for one pellet type."""
        image = self.canvas.new_image(size, size)
        self.canvas.fill_rect(image, 0, 0, size, size, color)
        return image

    def draw_maze(self) -> None:
        """Place the cached wall image at the maze origin."""
        if self.maze_layer is None:
            return
        self.canvas.draw_image(self.maze_layer, self.offset_x, self.offset_y)

    def draw_pellets(
        self,
        pacgums: Iterable[Position],
        super_pacgums: Iterable[Position],
    ) -> None:
        """
        Draw only the positions still present in the engine's pellet sets.
        """
        if self.pacgum_image is None or self.super_image is None:
            return
        for position in pacgums:
            self._draw_centered(self.pacgum_image, position)
        for position in super_pacgums:
            self._draw_centered(self.super_image, position)

    def _draw_centered(self, image: Image, position: Position) -> None:
        """
        Split unused space on both sides to center a pellet inside its cell.
        """
        px, py = self.cell_to_pixel(position)
        width, height = image.get_size()
        margin_x = (self.cell_size - width) // 2
        margin_y = (self.cell_size - height) // 2
        self.canvas.draw_image(image, px + margin_x, py + margin_y)

    def _actor_pixel(self, actor: Actor, progress: float) -> tuple[int, int]:
        """
        Follow the same fraction of the move as collision detection. Round
        only the final position because the screen needs whole pixels.
        """
        x0, y0 = self.cell_to_pixel(actor[0])
        x1, y1 = self.cell_to_pixel(actor[1])
        # Clamp progress so the sprite cannot overshoot its destination.
        t = max(0.0, min(1.0, progress))
        return round(x0 + (x1 - x0) * t), round(y0 + (y1 - y0) * t)

    def tick(self, dt: float) -> None:
        """
        Advance the sprite animation clock independently of cell movement.
        """
        self.anim += dt

    def _face(self, key: str, actor: Actor, default: str) -> str:
        """
        Remember the last one-cell move so a stopped sprite keeps facing the
        same way.
        """
        previous, current = actor
        delta = (current[0] - previous[0], current[1] - previous[1])
        name = STEP_NAMES.get(delta)
        if name is not None:
            self.directions[key] = name
        return self.directions.get(key, default)

    def _player_close_open(self, actor: Actor) -> str:
        """
        Alternate mouth frames while moving and leave the mouth open at
        rest.
        """
        facing = self._face("player", actor, "right")
        moving = actor[0] != actor[1]
        if moving and int(self.anim / ANIM_INTERVAL) % 2 == 1:
            return "pacman_closed"
        return f"pacman_{facing}"

    def _ghost_layers(
        self, index: int, actor: Actor, state: str, power_left: float
    ) -> list[str]:
        """Choose images in drawing order so eyes appear on top of the body."""
        facing = self._face(f"ghost{index}", actor, "left")

        if int(self.anim / LEG_INTERVAL) % 2 == 0:
            leg = "a"
        else:
            leg = "b"

        # Waiting ghosts show only eyes while the respawn timer runs.
        if state == "waiting":
            return [f"eyes_{facing}"]

        if state == "frightened":
            # Flash blue and white to warn that the power effect is ending.
            blink = (
                power_left < BLINK_TIME
                and int(self.anim / BLINK_INTERVAL) % 2 == 1
            )
            if blink:
                color = "white"
            else:
                color = "blue"
            return [f"edible_{color}_{leg}"]

        color = GHOST_COLOR_NAMES[index % len(GHOST_COLOR_NAMES)]
        return [f"ghost_{color}_{leg}", f"eyes_{facing}"]

    def _draw_images(
        self, name: str, px: int, py: int
    ) -> None:
        """Center the smaller sprite inside the moving cell outline."""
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
        """
        Use separate progress values so frightened ghosts can slow down
        while the player keeps moving at full speed.
        """
        for index, (actor, state) in enumerate(ghosts):
            px, py = self._actor_pixel(actor, progress)
            for name in self._ghost_layers(index, actor, state, power_left):
                self._draw_images(name, px, py)
        px, py = self._actor_pixel(player, player_progress)
        name = self._player_close_open(player)
        self._draw_images(name, px, py)
        self._draw_images(name, px, py)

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
        """Draw actors last so pellets and walls cannot cover the sprites."""
        self.canvas.clear(BACKGROUND)
        self.draw_maze()
        self.draw_pellets(pacgums, super_pacgums)
        self.draw_actors(player, ghosts, progress, power_left, player_progress)
