
"""Prepare maze data for one Pac-Man level.

A position uses (x, y).
Use grid[y][x] to get a cell from the maze.

Each cell contains a number that describes its walls:
    1 = north wall
    2 = east wall
    4 = south wall
    8 = west wall

A value of 15 means the cell has walls on all four sides.
The player cannot move into that cell.
"""

import random
from dataclasses import dataclass

from mazegenerator import MazeGenerator
from src.config.loader import LevelConfig


# Position is a type alias.
# It gives a short name to tuple[int, int].
#
# A position has two numbers: (x, y).
# x is the column. It shows the left-to-right position.
# y is the row. It shows the top-to-bottom position.
#
# Example:
#   player_position: Position = (3, 5)
#
# This means the same thing as:
#   player_position: tuple[int, int] = (3, 5)
#
# We use Position to make the code easier to read.
# It also helps us use the same coordinate order in all functions.
#
# IMPORTANT:
# Store positions as (x, y), but read the grid as grid[y][x].
# For position (3, 5), use grid[5][3].
#
# Position does not create a new type.
# Python still uses a normal tuple.
Position = tuple[int, int] # hada ghir alias bhhal li kena kandiro f C. blast manb9a nktbo (x.y) etc. o hta 3la hsab Typehint

# hada howa li ghadi ytreturna fiha ga3 data dyal maze. fih lgrid. spawn ( (x.y blasa li ghadi ybda fiha l player) o position dyal pacgum o superpacgum
@dataclass
class MazeData:
    """Store the data that the game needs for one maze.

    The game can read this data after we generate the maze.
    It does not need to call MazeGenerator again.
    """

    grid: list[list[int]]
    entry: Position
    exit: Position
    player_spawn: Position
    pacgums: list[Position]
    super_pacgums: list[Position]

# bhhal li derna f amazing kan nchofo cell was n9dro ndkhlo liha ola mhm bayna
def is_traversable(grid: list[list[int]], x: int, y: int) -> bool:
    """Check if a cell is inside the maze and can be used.

    We must not put the player or a pellet in a blocked cell.

    A cell with value 15 has walls on all four sides.
    A cell with another value has at least one open side.
    """
    return (
        0 <= y < len(grid)
        and 0 <= x < len(grid[y])
        and grid[y][x] != 15
    )

# aykhesna ga3 cells li n9dro nhto fihom l pellets o li y9der player ydkhel lihom. za3ma cells li machi masdodin bhhal 42 ola edge dyal la map. kan nhesbohom kamlin d9a w7da safi o nb9a nst3mlo had list
def get_walkable_cells(grid: list[list[int]]) -> list[Position]:
    """Get the positions of all cells that we can use.

    We need these positions to place the player and pellets.
    This list helps us avoid blocked cells.
    """
    positions: list[Position] = []

    # Read each row in the maze.
    for y, row in enumerate(grid):

        # Read each cell in the current row.
        for x, _ in enumerate(row):

            # Add this position if the cell is not blocked.
            if is_traversable(grid, x, y):
                positions.append((x, y))

    return positions

# ila kant chi cells masdoda makhasnach ndiro fiha player ola pacgum. donc kan nst3mlo had l function bach ntla9aw a9rab cells li masmo7 lina ndiro fiha player ola pacgums
# matalan ila kant chi corner dyal la map mblockya o bghina ndiro fiha superpacgum. an7esbo distance mabin dik corner li mblockya o cell 9riba liha. had function 
# ka ts3mel list dyal cells mn get_walkable_cells o ktb9a t7seb asghar masafa mn dik cell li mblockya
def choose_nearest(
    cells: list[Position], target: Position
) -> Position:
    """Find the usable cell that is closest to a target.

    We want to put Pac-Man near the center of the maze.
    We also want to put super-pacgums near the four corners.

    But a center cell or a corner cell can be blocked.
    This function finds a usable cell near that position.

    It compares positions with Manhattan distance.

    Example:
        Target position: (2, 2)
        Cell position:   (4, 3)

        Horizontal distance: abs(4 - 2) = 2
        Vertical distance:   abs(3 - 2) = 1
        Total distance:      2 + 1 = 3

    abs() gives a positive number for the difference.

    This distance uses only the coordinates.
    It does not follow paths through the maze.
    A wall between two cells does not change this distance.
    """
    if not cells:
        raise ValueError("No free cell available for a spawn or power pellet")

    def distance(position: Position) -> int:
        """Calculate the Manhattan distance to the target."""

        # Get the difference between the x coordinates.
        horizontal = abs(position[0] - target[0])

        # Get the difference between the y coordinates.
        vertical = abs(position[1] - target[1])

        # Add the two distances.
        return horizontal + vertical

    # min() checks each cell in the list.
    # key=distance tells min() to use our distance function.
    # min() returns the cell with the smallest distance.
    return min(cells, key=distance)


def choose_super_pacgums(
    cells: list[Position], width: int, height: int
) -> list[Position]:
    """Put one super-pacgum near each corner of the maze.

    The project needs four super-pacgums.
    Each one must be near a different corner.

    A corner cell can be blocked.
    We use choose_nearest() to find a usable cell near it.

    We remove each selected cell from the list of free cells.
    This makes sure that two super-pacgums do not use the same cell.
    """
    corners: list[Position] = [
        (0, 0),
        (width - 1, 0),
        (0, height - 1),
        (width - 1, height - 1),
    ]

    # .copy() makes a new list with the same items.
    #
    # Example:
    #   original = [1, 2, 3]
    #   copied = original.copy()
    #   copied.remove(2)
    #
    # The result is:
    #   original = [1, 2, 3]
    #   copied = [1, 3]
    #
    # We will remove cells from "available".
    # We do not want to remove them from the original "cells" list.
    available = cells.copy()

    super_pacgums: list[Position] = []

    # Check each corner.
    for corner in corners:

        # Find a free cell near this corner.
        position = choose_nearest(available, corner)

        # Add a super-pacgum at this position.
        super_pacgums.append(position)

        # Do not use this cell for another super-pacgum.
        available.remove(position)

    return super_pacgums


def create_maze(level: LevelConfig, seed: int) -> MazeData:
    """Create the maze and place the player and pellets.

    Args:
        level: The width, height, and number of regular pacgums.
        seed: A positive seed gives the same result each time.
              A seed of 0 gives a random result.

    Returns:
        MazeData with the maze and the selected positions.

    Raises:
        ValueError: If the maze data is not valid.
    """
    # The config loader has already read the JSON file.
    # It gives us the level settings in a LevelConfig object.
    #
    # Send the maze size and seed to MazeGenerator.
    # Keep perfect=False as the project requires.
    generator = MazeGenerator(
        size=(level.width, level.height),
        perfect=False,
        seed=seed,
    )

    # The maze is a list of rows.
    # Each row is a list of numbers that describe the walls.
    #
    # We want our own copy of the maze.
    # This helps us avoid changes to the generator's original lists.
    grid: list[list[int]] = []

    # Copy one row at a time.
    for row in generator.maze:
        copied_row = row.copy()
        grid.append(copied_row)

    # Check that the maze has at least one row and one cell.
    if not grid or not grid[0]:
        raise ValueError("Maze generator returned an empty grid")

    # Check that all rows have the same number of cells.
    if any(len(row) != len(grid[0]) for row in grid):
        raise ValueError("Maze generator returned uneven grid rows")

    # Valid wall values are numbers from 0 to 15.
    if any(value < 0 or value > 15 for row in grid for value in row):
        raise ValueError("Maze generator returned an invalid wall mask")

    # Get the maze size from the grid.
    width = len(grid[0])
    height = len(grid)

    # Get the entry and exit positions from MazeGenerator.
    entry = generator.maze_entry
    exit_cell = generator.maze_exit

    # Check that the entry and exit are not blocked.
    if not is_traversable(grid, *entry):
        raise ValueError("Maze entry is not traversable")

    if not is_traversable(grid, *exit_cell):
        raise ValueError("Maze exit is not traversable")

    # Get all cells that we can use.
    # We will select positions from this list.
    walkable = get_walkable_cells(grid)

    # Place four super-pacgums near the corners first.
    # We must reserve these cells before we place regular pacgums.
    super_pacgums = choose_super_pacgums(walkable, width, height)

    # Do not place the player on a super-pacgum.
    # Create a list without the super-pacgum positions.
    free_for_spawn = [
        position
        for position in walkable
        if position not in super_pacgums
    ]

    # The player must start near the center of the maze.
    # The // operator gives an integer result.
    # For example, 21 // 2 gives 10.
    center = (width // 2, height // 2)

    # The center cell can be blocked.
    # Find the nearest free cell for the player.
    player_spawn = choose_nearest(free_for_spawn, center)

    # We must not place regular pacgums on the player spawn.
    # We must also keep the super-pacgum cells free.
    available = [
        position
        for position in free_for_spawn
        if position != player_spawn
    ]

    # The config tells us how many regular pacgums to place.
    # We cannot place more pacgums than the number of free cells.
    #
    # min() selects the smaller of these two numbers.
    # max() makes sure that the final number is not negative.
    pacgum_count = max(0, min(level.pacgum, len(available)))

    # Create a random number generator for the pellets.
    # A positive seed gives the same pellet positions each time.
    # A seed of 0 gives random pellet positions.
    rng = random.Random(seed if seed > 0 else None)

    # sample() selects random cells from the available list.
    # It does not select the same cell two times.
    pacgums = rng.sample(available, pacgum_count)

    # Put all the maze data in one MazeData object.
    # The game can use this object to draw the maze
    # and place the player and pellets.
    return MazeData(
        grid=grid,
        entry=entry,
        exit=exit_cell,
        player_spawn=player_spawn,
        pacgums=pacgums,
        super_pacgums=super_pacgums,
    )
