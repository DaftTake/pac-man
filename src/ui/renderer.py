import pygame
from src.maze.adapter import MazeData, Position
from collections.abc import Iterable # anything that can be looped about him.


Color = tuple[int, int, int]
HUD_HEIGHT = 40

BACKGROUND: Color = (20, 20, 30)
WALL: Color = (0,255,255) # (255, 255, 0) (0, 0, 255)
BLOCKED: Color = (50, 80, 210)
#--
PLAYER_COLOR: Color = (255, 230, 0)

#--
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
#--

NORTH = 1
EAST = 2
SOUTH = 4
WEST = 8

PACGUM_COLOR: Color = (255, 220, 180)
SUPER_PACGUM_COLOR: Color = (255, 255, 255)


class Canvas:
    def __init__(self, width: int, height: int, title: str) -> None:
        pygame.init()
        self.width: int = width
        self.height: int = height
#---
        self._closed: bool = False
        self._keys: list[str] = []
#---
        self._screen = pygame.display.set_mode((width, height))

        pygame.display.set_caption(title) # Set the window title

        self._font = pygame.font.Font(None, 24)

        self._clock = pygame.time.Clock()

    def clear(self, color: Color) -> None:
        self._screen.fill(color) # fill the entire screen with the specified color

    def fill_rect(
        self, x: int, y: int, w: int, h: int, color: Color
    ) -> None:
        self._screen.fill(color, (x, y, w, h)) # fill a rectangle with the specified color at (x, y) with width w and height h

    def draw_text(self, text: str, x: int, y: int, color: Color) -> None:
        image = self._font.render(text, True, color)
        self._screen.blit(image, (x, y))

    def present(self) -> float:
        pygame.display.flip() # update the full display surface to the screen.
        return float(self._clock.tick(60)) / 1000

    # def should_close(self) -> bool:
    #     for event in pygame.event.get():
    #         if event.type == pygame.QUIT:
    #             return True
    #     return False
#---
    def _pump(self) -> None:
        """Read the window events once and keep the useful ones."""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self._closed = True
            elif event.type == pygame.KEYDOWN:
                name = KEY_NAMES.get(event.key)
                if name is not None:
                    self._keys.append(name)

    def should_close(self) -> bool:
        """Return True if the user closed the window."""
        self._pump()
        return self._closed

    def poll_keys(self) -> list[str]:
        """Return the keys pressed since the last call.

        Returns:
            Names like "up", "down", "left", "right" or "pause".
        """
        self._pump()
        keys = self._keys
        self._keys = []
        return keys
#--
    def close(self) -> None: # close the pygame window and quit pygame
        pygame.quit()

class Renderer:
    def __init__(self, canvas: Canvas) -> None: # canvas is an instance of the Canvas class that will be used for rendering
        self.canvas: Canvas = canvas
        self.maze: MazeData | None = None

        self.cell_size: int = 0 # It will store the size of each cell in pixels.
        self.offset_x: int = 0
        self.offset_y: int = 0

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

    def _draw_dot(self, position: Position, dot: int, color: Color) -> None:
        px, py = self.cell_to_pixel(position)
        margin = (self.cell_size - dot) // 2 # for sontring the dot in the middle of the cell. so we add margin to px and py to center the dot in the cell.
        self.canvas.fill_rect(px + margin, py + margin, dot, dot, color)
#---
    def draw_player(self, position: Position) -> None:
        dot = max(3, self.cell_size * 3 // 4)
        self._draw_dot(position, dot, PLAYER_COLOR)

    def draw_frame(
        self,
        pacgums: Iterable[Position],
        super_pacgums: Iterable[Position],
        player_position: Position,
    ) -> None:

        self.canvas.clear(BACKGROUND)
        self.draw_maze()
        self.draw_pellets(pacgums, super_pacgums)
        self.draw_player(player_position)
        