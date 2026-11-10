from src.maze.adapter import MazeData, Position

PACGUM = "pacgum"
SUPER_PACGUM = "super_pacgum"


class Pellets:

    def __init__(
        self,
        pacgums: list[Position],
        super_pacgums: list[Position],
    ) -> None:
        self.pacgums: set[Position] = set(pacgums)
        self.super_pacgums: set[Position] = set(super_pacgums)
    
    @classmethod
    def from_maze(cls, maze: MazeData) -> "Pellets":
        return cls(maze.pacgums, maze.super_pacgums)

    def eat(self, position: Position) -> str | None:
        if position in self.pacgums:
            self.pacgums.remove(position)
            return PACGUM

        if position in self.super_pacgums:
            self.super_pacgums.remove(position)
            return SUPER_PACGUM

        return None
    
    @property
    def remaining(self) -> int:
        return len(self.pacgums) + len(self.super_pacgums)
    
    @property
    def is_empty(self) -> bool:
        return self.remaining == 0