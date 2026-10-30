from src.maze.adapter import Position
from src.maze.navigation import DIRECTIONS, can_move, step
class Player:
    def __init__(self, spawn: Position, lives: int) -> None:
        self.spawn: Position = spawn # the pacman spawned.
        self.position: Position = spawn # currrent position of the pacman.
        self.direction: str | None = None # movement direction of the pacman.
        self.next_direction: str | None = None # next direction the pacman will take.
        self.lives: int = lives # the number of lives the pacman has.

    def set_direction(self, direction: str) -> None:
        if direction not in DIRECTIONS:
            raise ValueError(f"Unknown direction: {direction}")

        self.next_direction = direction

    def update(self, grid: list[list[int]]) -> None:
        # try moving in the next_direction.
        if self.next_direction is not None and can_move(
            grid, self.position, self.next_direction
        ):
            self.direction = self.next_direction
            self.next_direction = None
        # if pacman stopped moving.
        if self.direction is None:
            return
        # try continuing in the current direction if possible.
        if can_move(grid, self.position, self.direction):
            self.position = step(grid, self.position, self.direction)
        # if pacman can't continue in the current direction, stop moving.
        else:
            self.direction = None
    
    # lose a life.
    # the backed player to the his spawn position in Engine.
    # hio fin ghadi n9arer wax yarje l plasto wla Game over...
    def lose_life(self) -> None:
        if self.lives > 0:
            self.lives -= 1
    
    # respawn the player at the spawn position.
    # reset the direction and next_direction to None.
    # cuase hold still and wait for the next direction to be set.
    def respawn(self) -> None:
        self.position = self.spawn
        self.direction = None
        self.next_direction = None
    
    # we use this like variable without '()'
    @property
    def is_alive(self) -> bool:
        return self.lives > 0