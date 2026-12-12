from src.maze.adapter import MazeData, Position

PACGUM = "pacgum"
SUPER_PACGUM = "super_pacgum"


class Pellets:
    """Use sets for quick lookups and keep each pellet type separate."""

    def __init__(
        self,
        pacgums: list[Position],
        super_pacgums: list[Position],
    ) -> None:
        """Copy both lists into sets so each cell counts only once."""
        self.pacgums: set[Position] = set(pacgums)
        self.super_pacgums: set[Position] = set(super_pacgums)

    @classmethod
    def from_maze(cls, maze: MazeData) -> "Pellets":
        """
        Copy the starting positions into sets so eating leaves the maze data
        intact.
        """
        return cls(maze.pacgums, maze.super_pacgums)

    def eat(self, position: Position) -> str | None:
        """
        Remove a pellet once and return its type for scoring, or None on an
        empty cell.
        """
        if position in self.pacgums:
            self.pacgums.remove(position)
            return PACGUM

        if position in self.super_pacgums:
            self.super_pacgums.remove(position)
            return SUPER_PACGUM

        return None

    @property
    def remaining(self) -> int:
        """Count both types because clearing a level requires eating both."""
        return len(self.pacgums) + len(self.super_pacgums)

    @property
    def is_empty(self) -> bool:
        """
        Derive completion from the sets so a separate counter cannot drift.
        """
        return self.remaining == 0
