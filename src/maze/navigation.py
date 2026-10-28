from src.maze.adapter import is_traversable 

DIRECTIONS = {
    "up": (0, -1, 1, 4),
    "right": (1, 0, 2, 8),
    "down": (0, 1, 4, 1),
    "left": (-1, 0, 8, 2)
}

def can_move(grid, pos, direction) -> bool:
    dx, dy, wall, apposite = DIRECTIONS[direction]
    x, y = pos
    nx, ny = x + dx, y + dy

    return (
        is_traversable(grid, x, y)
        and is_traversable(grid, nx, ny)
        and not grid[y][x] & wall
        and not grid[ny][nx] & apposite
    )