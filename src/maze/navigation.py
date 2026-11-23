from src.maze.adapter import is_traversable, Position

DIRECTIONS = {
    "up": (0, -1, 1, 4),
    "right": (1, 0, 2, 8),
    "down": (0, 1, 4, 1),
    "left": (-1, 0, 8, 2)
}
# check if the pacman can move in the given direction from the current position.
# checks if the current position and the next position are traversable
# and if there is no wall in the way.
def can_move(grid: list[list[int]], pos: Position, direction: str) -> bool:
    dx, dy, wall, opposite = DIRECTIONS[direction]
    x, y = pos
    nx, ny = x + dx, y + dy

    return (
        is_traversable(grid, x, y)
        and is_traversable(grid, nx, ny)
        and not grid[y][x] & wall
        and not grid[ny][nx] & opposite
    )
# returns the new position after moving in the given direction.
# if can't move in the given direction, returns the current position.
def step(
    grid: list[list[int]], pos: Position, direction: str
) -> Position:
    if not can_move(grid, pos, direction):
        return pos

    dx, dy, _, _ = DIRECTIONS[direction]
    return (pos[0] + dx, pos[1] + dy)

