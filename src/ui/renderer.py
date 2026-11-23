import pygame
from src.maze.adapter import MazeData, Position
from collections.abc import Iterable # anything that can be looped about him.
import time

Color = tuple[int, int, int]
HUD_HEIGHT = 40

BACKGROUND: Color = (20, 20, 30)
WALL: Color = (0,255,255) # (255, 255, 0) (0, 0, 255)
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

Image = pygame.Surface # image buffer we can draw on it and then draw it on the screen.
MISSING_COLOR: Color = (255, 0, 255) # magenta

#----
GHOST_COLOR: Color = (255, 80, 80)
STEP_NAMES: dict[tuple[int, int], str] = {
    (0, -1): "up",
    (1, 0): "right",
    (0, 1): "down",
    (-1, 0): "left",
}
#----

class Canvas:
    def __init__(self, width: int, height: int, title: str) -> None:
        pygame.init()
        self.width: int = width
        self.height: int = height

        self._closed: bool = False
        self._keys: list[str] = []

        self._images: dict[tuple[str, int, int], Image] = {} # -- 

        self._screen = pygame.display.set_mode((width, height))

        pygame.display.set_caption(title) # Set the window title

        # 3la hseb system katrje3 wahed l value like hio lwa9et.
        # katrje3 wahed l value li hia time mkihmnach mnin kiabda meis kiahmna vules dail 3 called.
        self._last_frame: float = time.perf_counter()

    def clear(self, color: Color) -> None:
        self._screen.fill(color) # fill the entire screen with the specified color

    def fill_rect(
        self, x: int, y: int, w: int, h: int, color: Color
    ) -> None:
        self._screen.fill(color, (x, y, w, h)) # fill a rectangle with the specified color at (x, y) with width w and height h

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

    def _pump(self) -> None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self._closed = True
            elif event.type == pygame.KEYDOWN:
                name = KEY_NAMES.get(event.key)
                if name is not None:
                    self._keys.append(name)

    def should_close(self) -> bool:
        self._pump()
        return self._closed

    def poll_keys(self) -> list[str]:
        self._pump()
        keys = self._keys
        self._keys = []
        return keys

    def close(self) -> None: # close the pygame window and quit pygame
        pygame.quit()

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
                target.set_at((x, y), source.get_at((x * src_w // width, sy)))
        return target


    def draw_image(self, image: Image, x: int, y: int) -> None:
        self._screen.blit(image, (x, y)) # draw the image on the screen at (x, y)
        # mlx_put_image_to_window(self._mlx, self._window, image, x, y).

#---------------------------------------------------
# the task for this class is calculate the position player or ghost between 2 cells and draw them smoothly.
# Engine its moving the player and ghosts from one cell to another, but the renderer is drawing them in pixels.
# but this class will handle the smooth movement between cells.
# had class kiahseb w kiattbe3 l movement w dair calculations fin ghadi yban player f kola frame. so the player and ghosts will move smoothly from one cell to another.
class Mover:
    def __init__(self, position: Position) -> None:
        self.previous: Position = position
        self.current: Position = position
        self.elapsed: float = 0.0 # how much time has passed during current movement.
        self.interval: float = 0.15 # time it takes to move from one cell to another.
        self.direction: str | None = None # save the last direction of the movement.

    # this method is called every frame to update the position of the player or ghost.
    # position: the new cell of the player or ghost.
    # interval: the time it takes to move from one cell to another.
    # dt: the time that has passed since the last frame.
    def update(self, position: Position, interval: float, dt: float) -> None:
        self.interval = max(interval, 0.001)
        if position == self.current:
            self.elapsed += dt
            return

        delta = (position[0] - self.current[0], position[1] - self.current[1])
        name = STEP_NAMES.get(delta)
        if name is None:
            self.previous = position
            self.elapsed = self.interval
        else:
            self.previous = self.current
            self.direction = name
            self.elapsed = 0.0
        self.current = position

    @property
    def progress(self) -> float:
        return min(1.0, self.elapsed / self.interval)
#---------------------------------------------------

class Renderer:
    def __init__(self, canvas: Canvas) -> None: # canvas is an instance of the Canvas class that will be used for rendering
        self.canvas: Canvas = canvas
        self.maze: MazeData | None = None

        self.cell_size: int = 0 # It will store the size of each cell in pixels.
        self.offset_x: int = 0
        self.offset_y: int = 0
#----
        self.movers: dict[str, Mover] = {}
#----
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
        self.offset_y = (area_height - rows * self.cell_size) // 2
        self.maze = maze
#----
        self.movers = {}
#----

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

    def draw_maze(self) -> None:
        if self.maze is None:
            return

        canvas = self.canvas
        size = self.cell_size
        thick = max(1, 0) # the thickness of the walls in pixels. (1)

        for y, row in enumerate(self.maze.grid):
            for x, value in enumerate(row):
                px, py = self.cell_to_pixel((x, y))

                if value == 15:
                    canvas.fill_rect(px, py, size, size, BLOCKED)
                    continue

                if value & NORTH: # here we chech if the north wall is present in the cell. binary.
                    canvas.fill_rect(px, py, size, thick, WALL)
                if value & EAST: # kandiro haka bac hndiro izaha l wall f limen dail cell hitach les condoni kikaonof lawel dail cell so kanzido 3lih size bach yemchi to right walakin ila darna px + size ghir nixan l wall ghadi ytarsem 3la bra dial cell dakchi 3lech kan9aso thck bach lhit yrje3 l lor w ytasem f dakhel dail cel
                    canvas.fill_rect(px + size - thick, py, thick, size, WALL)
                if value & SOUTH:
                    canvas.fill_rect(px, py + size - thick, size, thick, WALL)
                if value & WEST:
                    canvas.fill_rect(px, py, thick, size, WALL)
        
    def draw_pellets(
        self,
        pacgums: Iterable[Position], # this pacgum is somthing that can be looped over them and Position is type of the elements in the iterable.
        super_pacgums: Iterable[Position],
    ) -> None:

        small = max(2, self.cell_size // 5) # how many pixels the pacgum will be drawn on the screen.so pacgum is just 20% of the cell size. 
        big = max(4, self.cell_size // 2) # how many pixels the super pacgum ... 50% of the cell size.

        for position in pacgums:
            self._draw_dot(position, small, PACGUM_COLOR)
        for position in super_pacgums:
            self._draw_dot(position, big, SUPER_PACGUM_COLOR)

# -------------------------------------------
    def _draw_square_at(
        self, px: int, py: int, dot: int, color: Color
    ) -> None:
        """Draw a square of side "dot", centered in the cell at (px, py)."""
        margin = (self.cell_size - dot) // 2
        self.canvas.fill_rect(px + margin, py + margin, dot, dot, color)

    def _draw_dot(self, position: Position, dot: int, color: Color) -> None:
        """Draw a square of side "dot" in the middle of a cell."""
        px, py = self.cell_to_pixel(position)
        self._draw_square_at(px, py, dot, color)

    def update_actor(
        self, name: str, position: Position, interval: float, dt: float
    ) -> None:
        """Give the engine cell of a moving entity for this frame.

        Args:
            name: "player", "ghost0", "ghost1"...
            position: Its cell now.
            interval: Seconds the engine needs for one cell.
            dt: Seconds since the previous frame.
        """
        mover = self.movers.get(name)
        if mover is None:
            mover = Mover(position)
            self.movers[name] = mover
        mover.update(position, interval, dt)

    def actor_pixel(self, name: str) -> tuple[int, int] | None:
        mover = self.movers.get(name)
        if mover is None:
            return None
        x0, y0 = self.cell_to_pixel(mover.previous)
        x1, y1 = self.cell_to_pixel(mover.current)
        t = mover.progress
        return round(x0 + (x1 - x0) * t), round(y0 + (y1 - y0) * t)

    def draw_actors(self) -> None:
        dot = max(3, self.cell_size * 3 // 4)
        for name in self.movers:
            if name != "player":
                self._draw_actor(name, dot, GHOST_COLOR)
        self._draw_actor("player", dot, PLAYER_COLOR)

    def _draw_actor(self, name: str, dot: int, color: Color) -> None:
        pixel = self.actor_pixel(name)
        if pixel is not None:
            self._draw_square_at(pixel[0], pixel[1], dot, color)

    def draw_frame(
        self,
        pacgums: Iterable[Position],
        super_pacgums: Iterable[Position],
    ) -> None:
        self.canvas.clear(BACKGROUND)
        self.draw_maze()
        self.draw_pellets(pacgums, super_pacgums)
        self.draw_actors()
        