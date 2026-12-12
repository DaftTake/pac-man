"""
Turn the generator output into the positions needed by the game.

Positions use (x, y), but rows are accessed with grid[y][x]. Wall bits are 1
north, 2 east, 4 south and 8 west. A mask of 15 closes all sides. Keep this
conversion here so game code does not depend on the generator.
"""

import random
from dataclasses import dataclass

from mazegenerator import MazeGenerator
from src.config.loader import LevelConfig

Position = tuple[int, int]


@dataclass
class MazeData:
    """
    Carry the maze and spawn/pellet positions without keeping the generator.
    """

    grid: list[list[int]]
    entry: Position
    exit: Position
    player_spawn: Position
    pacgums: list[Position]
    super_pacgums: list[Position]
    ghost_spawns: list[Position]


def is_traversable(grid: list[list[int]], x: int, y: int) -> bool:
    """
    Check bounds and reject cells closed on all four sides.

    This checks whether a cell can be used, not whether a particular move into
    it is allowed. Movement checks the walls between neighboring cells.
    """
    return (
        0 <= y < len(grid)
        and 0 <= x < len(grid[y])
        and grid[y][x] != 15
    )


def get_walkable_cells(grid: list[list[int]]) -> list[Position]:
    """Collect usable cells once so placement can reuse the same list."""
    positions: list[Position] = []

    for y, row in enumerate(grid):
        for x, _ in enumerate(row):
            if is_traversable(grid, x, y):
                positions.append((x, y))

    return positions


def choose_nearest(
    cells: list[Position], target: Position
) -> Position:
    """
    Pick a usable cell near the requested center or corner.

    Manhattan distance adds horizontal and vertical separation. It is a simple
    placement rule, not a path length: intervening walls are ignored. If
    distances tie, min keeps the first cell in the list.
    """
    if not cells:
        raise ValueError("No free cell available for a spawn or power pellet")

    def distance(position: Position) -> int:
        """Measure coordinate separation without needing a maze path search."""

        horizontal = abs(position[0] - target[0])

        vertical = abs(position[1] - target[1])

        return horizontal + vertical

    # Compare by distance, but return the chosen cell rather than its distance.
    return min(cells, key=distance)


def choose_super_pacgums(
    cells: list[Position], width: int, height: int
) -> list[Position]:
    """
    Reserve four different cells near the four corners.

    Corners can be blocked, so use the nearest available cell each time.
    """
    corners: list[Position] = [
        (0, 0),
        (width - 1, 0),
        (0, height - 1),
        (width - 1, height - 1),
    ]

    # Reserve cells locally without changing the caller's walkable list.
    available = cells.copy()

    super_pacgums: list[Position] = []

    for corner in corners:
        position = choose_nearest(available, corner)

        super_pacgums.append(position)

        # A later corner must pick a different cell, even on a small maze.
        available.remove(position)

    return super_pacgums


def create_maze(level: LevelConfig, seed: int) -> MazeData:
    """
    Generate a maze, validate its data and choose actor/pellet positions.

    Positive seeds repeat the layout; non-positive seeds get a random seed.
    Return MazeData on success or raise ValueError for unusable output.
    """

    # Pick one real seed before generation so this run has a definite layout.
    if seed <= 0:
        seed = random.SystemRandom().randrange(1, 2**30)
    try:
        generator = MazeGenerator(
            size=(level.width, level.height),
            # Allow loops, as required, instead of a single-route maze.
            perfect=False,
            seed=seed,
        )
        # Own the rows so game changes cannot modify the generator's lists.
        grid = [row.copy() for row in generator.maze]
        entry = generator.maze_entry
        exit_cell = generator.maze_exit
    except Exception as exc:
        # Give the caller one error type for failures inside the package.
        raise ValueError(f"Maze generation failed: {exc}") from exc

    # Validate before indexing or placing actors, so bad output fails clearly.
    if not grid or not grid[0]:
        raise ValueError("Maze generator returned an empty grid")

    # Movement expects a rectangle, not rows of different lengths.
    if any(len(row) != len(grid[0]) for row in grid):
        raise ValueError("Maze generator returned uneven grid rows")

    # Four wall bits allow 0-15; exact int also rejects True and False.
    for row in grid:
        for value in row:
            if type(value) is not int or value < 0 or value > 15:
                raise ValueError(
                    "Maze generator returned an invalid wall mask"
                )

    width = len(grid[0])
    height = len(grid)

    # Check coordinate shape and types before using them as grid indices.
    for position in (entry, exit_cell):
        if type(position) is not tuple or len(position) != 2:
            raise ValueError("Maze generator returned invalid entry or exit")
        for value in position:
            if type(value) is not int:
                raise ValueError(
                    "Maze generator returned invalid entry or exit"
                )

    # Coordinates can be valid integers but outside the grid or blocked.
    if not is_traversable(grid, *entry):
        raise ValueError("Maze entry is not traversable")

    if not is_traversable(grid, *exit_cell):
        raise ValueError("Maze exit is not traversable")

    walkable = get_walkable_cells(grid)

    # Reserve power pellets before choosing the player and regular pellets.
    super_pacgums = choose_super_pacgums(walkable, width, height)

    # Ghosts share the four corner cells but need their own position list.
    ghost_spawns = super_pacgums.copy()

    # Keep Pac-Man away from the corner ghosts and power pellets at spawn.
    free_for_spawn = [
        position
        for position in walkable
        if position not in super_pacgums
    ]

    # The exact center may be blocked; choose_nearest finds a usable neighbor.
    center = (width // 2, height // 2)

    player_spawn = choose_nearest(free_for_spawn, center)

    # Leave the player spawn empty; all remaining cells get regular pellets.
    available = [
        position
        for position in free_for_spawn
        if position != player_spawn
    ]

    pacgums = available

    return MazeData(
        grid=grid,
        entry=entry,
        exit=exit_cell,
        player_spawn=player_spawn,
        pacgums=pacgums,
        super_pacgums=super_pacgums,
        ghost_spawns=ghost_spawns,
    )
