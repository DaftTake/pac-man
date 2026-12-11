from src.maze.adapter import Position
from src.maze.navigation import DIRECTIONS, can_move, step


class Player:
    """Keep the requested turn separate from the direction we can move now."""

    def __init__(self, spawn: Position, lives: int) -> None:
        # Keep the starting cell even after position changes.
        self.spawn: Position = spawn
        self.position: Position = spawn
        self.direction: str | None = None
        self.next_direction: str | None = None
        self.lives: int = lives

    def set_direction(self, direction: str) -> None:
        """Remember the latest request even if the turn is still blocked."""
        if direction not in DIRECTIONS:
            raise ValueError(f"Unknown direction: {direction}")

        self.next_direction = direction

    def update(self, grid: list[list[int]]) -> None:
        """
        Try the queued turn first. If it is too early, keep moving straight
        and retry at the next cell.
        """
        if self.next_direction is not None and can_move(
            grid, self.position, self.next_direction
        ):
            self.direction = self.next_direction
            # Consume the turn only once the path opens.
            self.next_direction = None
        if self.direction is None:
            return
        if can_move(grid, self.position, self.direction):
            self.position = step(grid, self.position, self.direction)
        else:
            # Stop at the wall without discarding a pending turn.
            self.direction = None

    def lose_life(self) -> None:
        """
        Keep lives at zero or above. The engine decides whether to respawn.
        """
        if self.lives > 0:
            self.lives -= 1

    def respawn(self) -> None:
        """
        Clear both directions so an old turn cannot move us after a reset.
        """
        self.position = self.spawn
        self.direction = None
        self.next_direction = None

    @property
    def is_alive(self) -> bool:
        """Read the current life count instead of tracking another flag."""
        return self.lives > 0
