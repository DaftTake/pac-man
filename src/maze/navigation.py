from src.maze.adapter import is_traversable, Position

# Each move gives dx, dy, the wall we leave through and the opposite wall.
DIRECTIONS = {
    "up": (0, -1, 1, 4),
    "right": (1, 0, 2, 8),
    "down": (0, 1, 4, 1),
    "left": (-1, 0, 8, 2),
}


def can_move(grid: list[list[int]], pos: Position, direction: str) -> bool:
    """
    Check both cells before indexing them. Either side of the shared edge
    can block the move.
    """
    dx, dy, wall, opposite = DIRECTIONS[direction]
    x, y = pos
    nx, ny = x + dx, y + dy

    # A bitwise AND isolates one wall even when the cell has several.
    return (
        is_traversable(grid, x, y)
        and is_traversable(grid, nx, ny)
        and not grid[y][x] & wall
        and not grid[ny][nx] & opposite
    )


def step(grid: list[list[int]], pos: Position, direction: str) -> Position:
    """Return the starting cell on a blocked move so callers stay in bounds."""
    if not can_move(grid, pos, direction):
        return pos

    dx, dy, _, _ = DIRECTIONS[direction]
    return (pos[0] + dx, pos[1] + dy)
